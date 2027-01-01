"""Numbers that the lessons state in their text against the trusted tools.  SPOILER WARNING: see core.py."""

import functools
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize_scalar

from validation.core import REG
from validation.tools import ASEC, arr, ok_kepler, ok_mean_rates, ok_rv, orekit, r_eval, spice

ROOT = Path(__file__).resolve().parent.parent
D2R, MU, RE, J2, J3 = np.pi / 180, 3.986004418e14, 6378137.0, 1.08262668e-3, -2.5327e-6


@functools.cache
def lesson(lid):
    m, n = lid.split(".")
    return " ".join(next((ROOT / "lessons" / m).glob(f"{n}_*.md")).read_text(encoding="utf-8").split())


def says(lid, text):
    assert text in lesson(lid), f"lesson {lid} no longer says: {text}"


def check(lid, title, tool, **kw):
    return REG.check("Lessons", lid.split(".")[0], f"{lid} text", title, tool, **kw)


def circular(r):
    return np.linalg.norm(ok_rv(ok_kepler(r, 0, 0.5, 0, 0, 0, MU))[1])


@check("m02.L4", "Gravity gradient at low altitude", "Orekit")
def _():
    says("m02.L4", r"altitude this is about $3.7\times10^{-6}$ s⁻²")
    n = 2 * np.pi / ok_kepler(RE + 500e3, 0, 0.5, 0, 0, 0, MU).getKeplerianPeriod()
    yield 3.7e-6, 3 * n * n, 0.05e-6, 0


@check("m03.L1", "Circular speed of a low orbit", "Orekit")
def _():
    says("m03.L1", r"about 7.7 km/s at")
    yield 7.7, circular(RE + 400e3) / 1e3, 0.05, 0


@check("m03.L4", "Time scales, sidereal time, precession, nutation, polar motion, latitudes", "ERFA (IAU SOFA), NASA SPICE")
def _():
    import erfa
    L = "m03.L4"
    says(L, r"$\theta_{GMST} = 152.578\,787\,810°$")
    jd = sum(erfa.cal2jd(1992, 8, 20)) + (12 + 14 / 60) / 24
    yield 152.578787810, erfa.gmst82(np.floor(jd), jd % 1) / D2R, 1e-6, 0
    says(L, "23 h 56 min 4 s")
    day = brentq(lambda s: (erfa.era00(2451545.0, s / 86400) - erfa.era00(2451545.0, 0.0) + np.pi) % (2 * np.pi) - np.pi, 86000, 86300)
    yield 23 * 3600 + 56 * 60 + 4, day, 0.5, 0
    says(L, "below 0.9 s, which is at most about 0.4 km")
    yield 0.4, 0.9 * 2 * np.pi / day * RE / 1e3, 0.05, 0
    says(L, "about 50 arcsec per year in longitude")
    psi = [erfa.pfw06(2451545.0, 36525.0 * t)[2] for t in (0, 0.25)]       # general precession in longitude
    yield 50, abs(psi[1] - psi[0]) / 25 / ASEC, 0.5, 0
    says(L, "about 0.35° after 25 years")
    yield 0.35, abs(psi[1] - psi[0]) / D2R, 0.005, 0
    says(L, "about 40 km at LEO radius")
    yield 40, abs(psi[1] - psi[0]) * (RE + 500e3) / 1e3, 3, 0
    says(L, "about 17 arcsec in longitude and 9 arcsec in obliquity")
    nut = np.array([erfa.nut80(2451545.0, d) for d in np.arange(0, 6800, 1.0)])
    t = np.arange(0, 6800, 1.0) / 6798.4 * 2 * np.pi                        # the 18.6-year term
    amp = [np.hypot(*np.linalg.lstsq(np.c_[np.sin(t), np.cos(t), np.ones_like(t)], x, rcond=None)[0][:2]) / ASEC for x in nut.T]
    yield [17, 9], amp, 0.5, 0
    says(L, "0.1 arcsec is about 3 m on the surface")
    yield 3, 0.1 * ASEC * RE, 0.1, 0
    says(L, "They differ by up to about 0.19°")

    def gap(lat):
        return spice().reclat(spice().georec(0.0, lat, 0.0, RE, 1 / 298.257223563))[2] - lat
    yield 0.19, -minimize_scalar(gap, bounds=(0.1, 1.4), method="bounded").fun / D2R, 0.005, 0


@check("m04.L1", "Size of the perturbations", "Orekit, Astropy")
def _():
    from astropy import constants as ac

    from validation.m04 import j2_accel
    L = "m04.L1"
    says(L, "J2 is about 400 times larger than J3")
    K = orekit().Constants
    yield 400, K.EIGEN5C_EARTH_C20 / K.EIGEN5C_EARTH_C30 * -1, 30, 0
    says(L, "radii differ by about 21 km")
    yield 21, RE * K.WGS84_EARTH_FLATTENING / 1e3, 0.5, 0
    says(L, "J2 gives 8.3e-6 m/s²")
    geo = 42164e3
    yield 8.3, np.linalg.norm(j2_accel([geo, 0, 0])) * 1e6, 0.05, 0
    says(L, "the Moon (at its mean distance) up to about 9e-6 m/s² and the Sun about 3e-6 m/s²")
    for stated, mu, d in ((9, K.JPL_SSD_MOON_GM, 384400e3), (3, ac.GM_sun.value, ac.au.value)):
        yield stated, mu * (1 / (d - geo) ** 2 - 1 / d ** 2) * 1e6, 0.5, 0
    says(L, "about 1e-7 m/s² at 1 au for 0.01 to 0.02 m² per kg")
    p = (ac.L_sun / (4 * np.pi * ac.au ** 2 * ac.c)).si.value
    yield 1, p * 0.015 * 1.3 * 1e7, 0.5, 0                                    # a mean of area and reflection
    says(L, "500 km the J2 acceleration is about 1.4e-3 of point-mass gravity")
    r = RE + 500e3
    yield 1.4, np.linalg.norm(j2_accel([r, 0, 0])) / (MU / r ** 2) * 1e3, 0.05, 0


def node_rate(h, i):
    return ok_mean_rates(RE + h * 1e3, 1e-4, i * D2R, MU, RE, {2: J2})[0]


@check("m04.L2", "ISS node, Sun-synchronous and critical inclination, frozen orbit", "Orekit DSST, NASA SPICE")
def _():
    L = "m04.L2"
    says(L, "(400 km, 51.6°) turns once in about 70 days")
    yield 70, 2 * np.pi / abs(node_rate(400, 51.6)) / 86400, 3, 0
    says(L, r"$\dot\Omega_\odot = 1.991\times10^{-7}$ rad/s = 0.9856°/day")
    sun = 2 * np.pi / spice().tyear()
    yield [1.991, 0.9856], [sun * 1e7, sun / D2R * 86400], 6e-4, 0

    def sync(h):
        return brentq(lambda i: (node_rate(h, i) - sun) * 1e7, 92, 110, xtol=1e-5)
    says(L, "about 97–100° between 300 and 1200 km")
    yield [97, 100], [sync(300), sync(1200)], 0.5, 0
    says(L, "98.6° at 800 km")
    yield 98.6, sync(800), 0.05, 0
    says(L, r"at $i = 63.43°$ and $116.57°$")

    def perigee(i):
        return ok_mean_rates(26.6e6, 0.7, i * D2R, MU, RE, {2: J2})[1] * 1e9
    yield [63.43, 116.57], [brentq(perigee, 60, 67, xtol=1e-6), brentq(perigee, 113, 120, xtol=1e-6)], 0.006, 0


@check("m04.L3", "Rotation of the atmosphere, density range", "Orekit")
def _():
    from validation.tools import V
    L, o = "m04.L3", orekit()
    w = o.Constants.WGS84_EARTH_ANGULAR_VELOCITY
    spin = o.Transform(o.epoch, o.AngularCoordinates(o.Rotation.IDENTITY, V([0, 0, w])))

    def rel(h, i):
        r, v = ok_rv(ok_kepler(RE + h * 1e3, 0, i, 0, 0, 0, MU))
        return np.linalg.norm(arr(spin.transformPVCoordinates(o.PVCoordinates(V(r), V(v))).getVelocity())), np.linalg.norm(v)
    a, v = rel(300, 0.0)
    says(L, r"$\omega_E r \approx 0.5$ km/s. That is about 6 % of the orbital speed")
    yield 0.5, (v - a) / 1e3, 0.05, 0
    yield 6, (v - a) / v * 100, 0.5, 0
    says(L, "about 0.88 for an equatorial orbit at 300 km, 1 for a polar one")
    yield 0.88, (a / v) ** 2, 0.005, 0
    a, v = rel(300, np.pi / 2)
    yield 1, (a / v) ** 2, 0.005, 0
    says(L, "about six orders of magnitude from 1000 km down to 150 km")
    import ussa1976
    import xarray  # noqa: F401
    rho = np.asarray(ussa1976.compute(z=np.array([150e3, 1000e3]), variables=["rho"])["rho"])
    yield 6, np.log10(rho[0] / rho[1]), 0.5, 0


@check("m04.L4", "TLE conventions: UT1, TEME and J2000", "ERFA (IAU SOFA)")
def _():
    import erfa
    L = "m04.L4"
    says(L, "0.9 s of Earth rotation is about 400 m on the ground")
    yield 400, 0.9 * (erfa.era00(2451545.0, 1e-4) - erfa.era00(2451545.0, 0)) / 8.64 * RE, 30, 0
    says(L, "the TEME and J2000 vectors differ by about 10 km")
    jd = sum(erfa.cal2jd(2004, 4, 6))
    dpsi, deps = erfa.nut80(jd, 0.33)
    N = erfa.numat(erfa.obl80(jd, 0.33), dpsi, deps)
    teme = spice().rotate(float(erfa.eqeq94(jd, 0.33)), 3) @ N @ erfa.pmat76(jd, 0.33)
    r = np.array([5102509.0, 6123011.0, 6378137.0])                         # J2000 vector of the example, m
    yield 10, np.linalg.norm(teme @ r - r) / 1e3, 1.5, 0


@check("m05.L4", "Limits for the average NEES", "R (chi-square distribution)")
def _():
    says("m05.L4", r"$[1.63,\;2.41]$")
    yield [1.63, 2.41], r_eval("qchisq(c(0.025, 0.975), 200) / 100"), 0.005, 0


@check("m07.L2", "Margins from the sensitivity peak; phase of the integral term", "python-control")
def _():
    import control as ct
    says("m07.L2", r"$PM \ge 2\arcsin(1/4) \approx 29°$")
    # the smallest phase margin of a loop whose distance to -1 is 1/2: on the unit circle at that distance
    yield 29, np.degrees(brentq(lambda p: abs(1 - np.exp(1j * p)) - 0.5, 0.1, 1.5)), 0.5, 0
    says("m07.L5", r"about $\arctan(0.1) \approx 6°$ of phase")
    yield 6, -np.degrees(np.angle(ct.tf([1, 0.1], [1, 0])(1j))), 0.5, 0
    says("m07.L1", r"The settling time is roughly $4/(\zeta\omega_n)$")
    yield 4, np.mean([ct.step_info(ct.tf([1], [1, 2 * z, 1]))["SettlingTime"] * z for z in np.linspace(0.3, 0.8, 11)]), 0.6, 0


@check("m08.L1", "Hohmann, bi-elliptic and plane change numbers", "Orekit")
def _():
    from validation.m08 import speeds
    L = "m08.L1"

    def hohmann(R):
        a, b, c1, c2, _ = speeds(RE, R * RE)
        return (a - c1 + c2 - b) / c1

    def far(R):
        """Through a point very far away: two escape burns."""
        a, _, c1, _, _ = speeds(RE, 1e7 * RE)
        b, _, c2, _, _ = speeds(R * RE, 1e7 * RE)
        return (a - c1 + b - c2) / c1
    says(L, "$R < 11.94$: Hohmann is better")
    yield 11.94, brentq(lambda R: hohmann(R) - far(R), 5, 15, xtol=1e-6), 0.005, 0
    says(L, "15.58 is also where the Hohmann")
    yield 15.58, minimize_scalar(lambda R: -hohmann(R), bounds=(10, 25), method="bounded", options={"xatol": 1e-6}).x, 0.005, 0
    says(L, "through $r_b$ = 80 Earth radii) the bi-elliptic transfer takes about 594 h")
    yield 594, (speeds(1.03 * RE, 80 * RE)[4] + speeds(60 * RE, 80 * RE)[4]) / 3600, 0.6, 0
    says(L, "takes about 119 h")
    yield 119, speeds(1.03 * RE, 60 * RE)[4] / 3600, 0.5, 0
    says(L, "(7.7 km/s) one degree costs about 134 m/s")
    a = MU / 7700.0 ** 2
    v = [ok_rv(ok_kepler(a, 0, i * D2R, 0.3, 0, 0, MU))[1] for i in (50, 51)]
    yield 134, np.linalg.norm(v[1] - v[0]), 0.5, 0


@check("m08.L5", "Frame rotation in relative motion; rule of three", "Orekit, R")
def _():
    L = "m08.L5"
    says(L, "At 1 km separation in LEO it is about 1 m/s")
    yield 1, 1000 * 2 * np.pi / ok_kepler(RE + 500e3, 0, 0.5, 0, 0, 0, MU).getKeplerianPeriod(), 0.15, 0
    says(L, r"$N \approx 3/p_{max}$")
    yield 3, 1e4 * r_eval("binom.test(0, 10000, alternative='less', conf.level=0.95)$conf.int[2]")[0], 0.01, 0


@check("m09.L1", "Gravity of the Moon and centrifugal term", "Orekit (JPL constant of the Moon)")
def _():
    L = "m09.L1"
    says(L, r"$g \approx 1.62$ m/s² at the surface")
    gm = orekit().Constants.JPL_SSD_MOON_GM
    yield 1.62, gm / 1738e3 ** 2, 0.005, 0
    says(L, r"$V^2/r \approx 1.66$ m/s², about equal to lunar gravity")
    yield 1.66, 1700.0 ** 2 / 1738e3, 0.005, 0


@check("m10.L3", "Number formats", "NumPy (IEEE 754)")
def _():
    L = "m10.L3"
    says(L, "After a day its spacing is $2^{-7}$ s ≈ 7.8 ms")
    yield 2.0 ** -7, float(np.spacing(np.float32(86400))), 0, 0
    yield float(np.float32(86400) + np.float32(0.001) == np.float32(86400)), 1.0
    says(L, r"roundoff about $6\times10^{-8}$")
    yield 6e-8, float(np.finfo(np.float32).eps) / 2, 0.05e-8, 0


@check("m10.L4", "Runs needed without and with one failure", "R (binom.test)")
def _():
    says("m10.L4", "For $R = 0.99$ and $C = 0.9$ that is 230 runs. If you allow one failure, the same claim needs 388 runs")
    need = ("{{n <- {k} + 1; while (binom.test({k}, n, alternative='less', conf.level=0.9)$conf.int[2] > 0.01) n <- n + 1; n}}")
    yield 230, r_eval(need.format(k=0))[0], 0, 0
    yield 388, r_eval(need.format(k=1))[0], 0, 0
