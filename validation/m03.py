"""Module 3 (two-body orbits, frames, time) against Orekit, NASA SPICE, ERFA, PROJ.  SPOILER WARNING: see core.py."""

import re

import numpy as np
from scipy.optimize import brentq

from validation.core import REG
from validation.tools import arr, ok_kepler, ok_orbit, ok_rv, orekit, spice

D2R = np.pi / 180
MU, RE = 398600.4418, 6378.137              # km
OK, SP = "Orekit", "NASA SPICE"


def conic(r, v):
    """SPICE oscltx: rp, e, i, node, argp, M, t, mu, nu, a, period."""
    return spice().oscltx([*map(float, r), *map(float, v)], 0.0, MU)


def prop(r, v, dt):
    s = spice().prop2b(MU, [*map(float, r), *map(float, v)], float(dt))
    return s[:3], s[3:]


@REG.drill("m03", "g_sma_from_rv", SP)
def _(p):
    r, v = p.nums("r = # km with speed v = # km/s")
    return conic([r, 0, 0], [0, v * 0.8, v * 0.6])[9]


def speed(r, a):
    """Speed at the radius r on an Orekit orbit with the semi-major axis a."""
    e = min(0.95, abs(1 - r / a) + 0.02)
    nu = brentq(lambda x: np.linalg.norm(ok_rv(ok_kepler(a, e, 0.5, 0, 0, x, MU))[0]) - r, 0, np.pi, xtol=1e-14)
    return np.linalg.norm(ok_rv(ok_kepler(a, e, 0.5, 0, 0, nu, MU))[1])


@REG.drill("m03", "g_visviva_speed", OK)
def _(p):
    a, r = p.nums("a = # km. The satellite is at r = # km")
    return speed(r, a)


@REG.drill("m03", "g_vinf", SP, rtol=1e-4, note="speed after a flight of 300 years")
def _(p):
    r, v = p.nums("At r = # km a probe moves at v = # km/s")
    return np.linalg.norm(prop([r, 0, 0], [0.3 * v, np.sqrt(1 - 0.09) * v, 0], 1e10)[1])


@REG.drill("m03", "g_period_circular", OK)
def _(p):
    return ok_kepler(RE + p.num("altitude # km"), 0, 0.5, 0, 0, 0, MU).getKeplerianPeriod() / 60


@REG.drill("m03", "g_sma_from_period", OK)
def _(p):
    T = p.num("T = # h") * 3600
    return brentq(lambda a: ok_kepler(a, 0.01, 0.5, 0, 0, 0, MU).getKeplerianPeriod() - T, 6000, 90000, xtol=1e-8)


@REG.drill("m03", "g_ecc_from_radii", SP)
def _(p):
    """Fly the orbit: perigee speed so that the opposite side has the given height; read e."""
    zp, za = p.nums("Perigee altitude # km, apogee altitude # km")
    rp, ra = RE + zp, RE + za

    def apogee(v):
        a = conic([rp, 0, 0], [0, v, 0])[9]
        return np.linalg.norm(prop([rp, 0, 0], [0, v, 0], np.pi * np.sqrt(a ** 3 / MU))[0]) - ra
    vc = np.sqrt(MU / rp)
    return conic([rp, 0, 0], [0, brentq(apogee, vc * 1.00001, vc * 1.4, xtol=1e-14), 0])[1]


@REG.drill("m03", "g_conic_radius", OK)
def _(p):
    pp, e, nu = p.nums(r"p = # km and e = #\..*?nu = # deg") if False else (
        p.num("p = # km"), p.num("e = #"), p.num("nu = # deg"))
    a = pp / (1 - e * e)
    return np.linalg.norm(ok_rv(ok_kepler(a, e, 0.5, 0, 0, nu * D2R, MU))[0])


def from_h(h):
    """A circular-like state with the angular momentum h."""
    w = h / np.linalg.norm(h)
    x = np.cross(w, [0.3, -0.8, 0.5])
    x /= np.linalg.norm(x)
    r = 1.02 * (h @ h) / MU
    return r * x, np.cross(w, x) * np.linalg.norm(h) / r + 0.2 * x


@REG.drill("m03", "g_inclination", SP)
def _(p):
    return conic(*from_h(p.vec("h =")))[2] / D2R


@REG.drill("m03", "g_raan", SP)
def _(p):
    return conic(*from_h(p.vec("h =")))[3] / D2R


@REG.drill("m03", "g_true_anomaly", SP, rtol=1e-6, atol=1e-5)
def _(p):
    pp, e, r = p.nums("p = # km, e = #, r = # km")
    h = np.sqrt(MU * pp)
    vt = h / r
    energy = -MU * (1 - e * e) / (2 * pp)
    vr = np.sqrt(max(0.0, 2 * (energy + MU / r) - vt ** 2)) * (1 if "positive" in p else -1)
    return conic([r, 0, 0], [vr, vt, 0])[8] / D2R


@REG.drill("m03", "g_argp", SP, accept=True, note="printed vector has 4 decimals")
def _(p):
    raan, i = p.nums("RAAN = # deg, i = # deg")
    ev = p.vec("eccentricity vector e =")
    e = np.linalg.norm(ev)
    w = spice().mtxv(spice().eul2m(0, i * D2R, raan * D2R, 3, 1, 3), [0, 0, 1])
    u = ev / e - (ev @ w) * w / e                           # remove the rounding out of the plane
    u /= np.linalg.norm(u)
    rp = 7000.0
    return conic(rp * u, np.sqrt(MU * (1 + e) / rp) * np.cross(w, u))[4] / D2R


@REG.drill("m03", "g_arg_latitude", SP, accept=True, note="printed position has 1 decimal")
def _(p):
    raan, i = p.nums("RAAN = # deg, i = # deg")
    r = p.vec(r"\nr =")
    w = spice().mtxv(spice().eul2m(0, i * D2R, raan * D2R, 3, 1, 3), [0, 0, 1])
    v = np.cross(w, r / np.linalg.norm(r)) * np.sqrt(MU / np.linalg.norm(r))
    el = conic(r, v)
    return (el[4] + el[8]) / D2R % 360


@REG.drill("m03", "g_true_longitude", SP, accept=True, note="printed position has 1 decimal")
def _(p):
    r = p.vec("r =")
    w = np.array([0, 0, -1.0 if "retrograde" in p else 1.0])
    v = np.cross(w, r / np.linalg.norm(r)) * np.sqrt(MU / np.linalg.norm(r))
    el = conic(r, v)
    return (el[3] + el[4] + el[8]) / D2R % 360


def kau():
    return orekit().KeplerianAnomalyUtility


@REG.drill("m03", "g_mean_from_E", OK)
def _(p):
    e, E = p.nums("e = #, eccentric anomaly E = # deg")
    return float(kau().ellipticEccentricToMean(e, E * D2R)) / D2R


@REG.drill("m03", "g_newton_step", "SciPy (optimize.newton, one iteration)")
def _(p):
    from scipy.optimize import newton
    M, e = p.num("M = # rad"), p.num("e = #")
    return newton(lambda E: E - e * np.sin(E) - M, M, fprime=lambda E: 1 - e * np.cos(E), maxiter=1, disp=False)


@REG.drill("m03", "g_mean_hyp", OK)
def _(p):
    e, H = p.nums("e = #, hyperbolic anomaly H = #")
    return float(kau().hyperbolicEccentricToMean(e, H))


@REG.drill("m03", "g_E_from_nu", OK)
def _(p):
    e, nu = p.nums("e = #, true anomaly nu = # deg")
    return float(kau().ellipticTrueToEccentric(e, nu * D2R)) / D2R % 360


@REG.drill("m03", "g_nu_from_E", OK)
def _(p):
    e, E = p.nums("e = #, eccentric anomaly E = # deg")
    return float(kau().ellipticEccentricToTrue(e, E * D2R)) / D2R % 360


@REG.drill("m03", "g_tof", SP)
def _(p):
    a, e = p.nums("a = # km, e = #")
    nu = p.num("nu = # deg") * D2R
    rp = a * (1 - e)
    r, v = [rp, 0, 0], [0, np.sqrt(MU * (1 + e) / rp), 0]
    T = 2 * np.pi * np.sqrt(a ** 3 / MU)

    def miss(t):
        x = prop(r, v, t)[0]
        return (np.arctan2(x[1], x[0]) % (2 * np.pi)) - nu
    return brentq(miss, 1e-6, T - 1e-6, xtol=1e-9) / 60


def fg(p):
    """r0, r, dnu, p -> f and g, solved from two states that SPICE propagates."""
    pp, r0, r, dnu = p.nums("p = # km, r0 = # km, r = # km, the true anomaly grows by # deg")
    dnu *= D2R
    # the conic through both points: e cos(nu0), e sin(nu0)
    c0 = pp / r0 - 1
    s0 = (c0 * np.cos(dnu) - (pp / r - 1)) / np.sin(dnu)
    h = np.sqrt(MU * pp)
    x0, v0 = np.array([r0, 0, 0]), np.array([MU / h * s0, h / r0, 0])
    a = pp / (1 - c0 ** 2 - s0 ** 2)
    T = 2 * np.pi * np.sqrt(a ** 3 / MU)
    dt = brentq(lambda t: np.arctan2(prop(x0, v0, t)[0][1], prop(x0, v0, t)[0][0]) % (2 * np.pi) - dnu,
                1e-3, T - 1e-3, xtol=1e-9)
    return np.linalg.solve(np.array([x0[:2], v0[:2]]).T, prop(x0, v0, dt)[0][:2])


@REG.drill("m03", "g_f_coefficient", SP)
def _(p):
    return fg(p)[0]


@REG.drill("m03", "g_g_coefficient", SP)
def _(p):
    return fg(p)[1]


@REG.drill("m03", "g_julian_date", "ERFA (IAU SOFA)", rtol=0, atol=1e-8)
def _(p):
    import erfa
    y, mo, d, hh, mm = map(int, re.search(r"(\d+)-(\d+)-(\d+) (\d+):(\d+)", p.text).groups())
    a, b = erfa.cal2jd(y, mo, d)
    return a + b + erfa.tf2d(b"+", hh, mm, 0.0)


@REG.drill("m03", "g_centuries", "Astropy", rtol=0, atol=1e-12)
def _(p):
    from astropy.time import Time
    return (Time(p.num("JD_UT1 = #"), format="jd", scale="tt").jyear - 2000.0) / 100


@REG.drill("m03", "g_gmst_advance", "ERFA (IAU SOFA)", rtol=0, atol=1e-6)
def _(p):
    import erfa
    th0 = p.num("today is # deg")
    hh, mm = map(int, re.search(r"at (\d+):(\d+) UT1", p.text).groups())
    jd = 2461119.5
    adv = np.degrees(erfa.gmst82(jd, (hh + mm / 60) / 24) - erfa.gmst82(jd, 0.0))
    return (th0 + adv) % 360


@REG.drill("m03", "g_eci_to_ecef", SP)
def _(p):
    return spice().mxv(spice().rotate(p.num("GMST = # deg") * D2R, 3), p.vec("r_ECI ="))


@REG.drill("m03", "g_geodetic", "PROJ", rtol=1e-9, atol=1e-7)
def _(p):
    from pyproj import Transformer
    t = Transformer.from_crs(4979, 4978)
    lat, lon, h = p.nums("lat = # deg, lon = # deg, h = # km")
    return np.array(t.transform(lat, lon, h * 1e3)) / 1e3


def qsw(r, v):
    """Rotation matrix from the inertial frame to Orekit's QSW frame (radial, along track, normal)."""
    o = orekit()
    R = o.LOFType.QSW.rotationFromInertial(ok_orbit(r, v, MU).getPVCoordinates())
    return np.array([[R.applyTo(o.Vector3D(*[float(i == k) for i in range(3)])).toArray()[j] for k in range(3)]
                     for j in range(3)])


@REG.drill("m03", "g_ric_velocity", OK, atol=1e-9)
def _(p):
    r, v = p.vec("r ="), p.vec("v =")
    return qsw(r, v) @ v


# ---- derivations -------------------------------------------------------------

@REG.deriv("m03.D1", OK)
def _(mu, r, a):
    e = min(0.95, abs(1 - r / a) + 0.02)
    nu = brentq(lambda x: np.linalg.norm(ok_rv(ok_kepler(a, e, 0.5, 0, 0, x, mu))[0]) - r, 0, np.pi, xtol=1e-14)
    v = ok_rv(ok_kepler(a, e, 0.5, 0, 0, nu, mu))[1]
    return v @ v


@REG.deriv("m03.D2", SP)
def _(mu, eps, h):
    """A state with this energy and momentum; SPICE gives its eccentricity."""
    r = h * h / mu
    vr = np.sqrt(max(0.0, 2 * (eps + mu / r) - (h / r) ** 2))
    return spice().oscltx([r, 0, 0, vr, h / r, 0], 0.0, mu)[1]


@REG.deriv("m03.D3", OK, points=lambda rng: {"mu": rng.uniform(1, 5), "h": rng.uniform(0.5, 3),
                                              "e": rng.uniform(0.01, 0.9), "nu": rng.uniform(-3, 3)})
def _(mu, h, e, nu):
    r, v = ok_rv(ok_kepler(h * h / mu / (1 - e * e), e, 0.4, 0.1, 0.2, nu, mu))
    return r @ v / np.linalg.norm(r)


@REG.deriv("m03.D4", SP)
def _(e, nu):
    r, v = ok_rv(ok_kepler(1.0, e, 0.4, 0.1, 0.2, nu, 1.0))
    return np.pi / 2 - spice().vsep(r, v)


@REG.deriv("m03.D5", OK)
def _(e, nu):
    return np.tan(float(kau().ellipticTrueToEccentric(e, nu)) / 2)


@REG.deriv("m03.D6", "SciPy (optimize.newton, one iteration)")
def _(Ek, M, e):
    from scipy.optimize import newton
    return newton(lambda E: E - e * np.sin(E) - M, Ek, fprime=lambda E: 1 - e * np.cos(E), maxiter=1, disp=False)


@REG.deriv("m03.D7", SP, rtol=1e-6)
def _(a, r0, dE):
    e = min(0.95, abs(1 - r0 / a) + 0.02)
    E0 = np.arccos((1 - r0 / a) / e)
    o = orekit()
    r, v = ok_rv(o.KeplerianOrbit(a, e, 0.0, 0.0, 0.0, float(E0), o.PositionAngleType.ECCENTRIC, o.inertial,
                                  o.epoch, 1.0))
    M = [float(kau().ellipticEccentricToMean(e, x)) for x in (E0, E0 + dE)]
    x = spice().prop2b(1.0, [*r, *v], (M[1] - M[0]) * a ** 1.5)[:2]
    return np.linalg.solve(np.array([r[:2], v[:2]]).T, x)[0]


@REG.deriv("m03.D8", SP)
def _(a, e, lat, h):
    return spice().georec(0.7, lat, h, a, 1 - np.sqrt(1 - e * e))[2]


_ = arr
