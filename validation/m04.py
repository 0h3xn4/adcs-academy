"""Module 4 (perturbed orbits, TLE) against Orekit, Basilisk and others.  SPOILER WARNING: see core.py."""

import functools
import re

import numpy as np
from scipy.optimize import brentq

from validation.core import REG, SIMULATION
from validation.tools import V, arr, cvode, ok_kepler, ok_mean_rates, ok_numerical, ok_rv, ok_zonal, orekit, spice

D2R = np.pi / 180
MU, RE, J2, J3 = 3.986004418e14, 6378137.0, 1.08262668e-3, -2.5327e-6
DAY = 86400.0
OK, DSST = "Orekit", "Orekit (DSST mean elements)"


@functools.cache
def j2_model(mu=MU, ae=RE, j2=J2):
    """Orekit's Holmes-Featherstone gravity model with the J2 term only, in an inertial frame."""
    o = orekit()
    return o.HolmesFeatherstoneAttractionModel(o.inertial, ok_zonal(mu, ae, {2: j2}, True))


def j2_accel(r, mu=MU, ae=RE, j2=J2):
    o = orekit()
    g = j2_model(mu, ae, j2).gradient(o.epoch, V(r), float(mu))
    return np.array(list(g))


def j2_potential(r, mu=MU, ae=RE, j2=J2):
    o = orekit()
    return float(j2_model(mu, ae, j2).nonCentralPart(o.epoch, V(r), float(mu)))


def at(h_km, lat_deg):
    r = RE + h_km * 1e3
    return np.array(spice().latrec(r, 0.7, lat_deg * D2R))


@REG.drill("m04", "g_j2_equator", OK)
def _(p):
    return np.linalg.norm(j2_accel(at(p.num("satellite is # km"), 0))) * 1e3


@REG.drill("m04", "g_j2_radial", OK, atol=1e-8)
def _(p):
    r = at(*p.nums(r"R_E \+ # km, geocentric latitude # deg"))
    return j2_accel(r) @ r / np.linalg.norm(r) * 1e3


@REG.drill("m04", "g_j2_energy_term", OK, atol=1e-8)
def _(p):
    return -j2_potential(at(*p.nums(r"R_E \+ # km, geocentric latitude # deg"))) / 1e3


@functools.cache
def drifts():
    """One day of two-body + J2 in Orekit: how much does each quantity of the list change?"""
    o = orekit()
    r0, v0 = ok_rv(ok_kepler(7.0e6, 0.02, 1.0, 0.5, 1.0, 0.3, MU))
    pr = ok_numerical(r0, v0, MU, [j2_model()])
    rows = []
    for t in np.linspace(0, DAY, 60):
        pv = pr.propagate(o.epoch.shiftedBy(float(t))).getPVCoordinates()
        r, v = arr(pv.getPosition()), arr(pv.getVelocity())
        E = v @ v / 2 - MU / np.linalg.norm(r)
        rows.append([*np.cross(r, v), E, -MU / 2 / E])
    x = np.array(rows)
    h = np.linalg.norm(x[0, :3])
    return np.ptp(x, axis=0) / np.array([h, h, h, abs(x[0, 3]), x[0, 4]])


@REG.drill("m04", "g_conserved", "Orekit (one day with J2)", kind=SIMULATION, n=8)
def _(p):
    names = ["h_x", "h_y", "h_z", "v^2/2", "osculating"]
    d = drifts()
    assert np.sum(d < 1e-9) == 1 and np.sum(d > 1e-4) == 4, d
    good = names[int(np.argmin(d))]
    return float(next(line.strip()[0] for line in p.text.split("\n") if re.match(r"\s*\d: ", line) and good in line))


@REG.drill("m04", "g_raan_rate", DSST, n=12, rtol=1e-4, atol=1e-5, note="first order in J2")
def _(p):
    h, e, i = p.nums(r"a = R_E \+ # km, e = #, i = # deg")
    return ok_mean_rates(RE + h * 1e3, e, i * D2R, MU, RE, {2: J2})[0] * DAY / D2R


@REG.drill("m04", "g_argp_rate", DSST, n=12, rtol=1e-4, atol=1e-4, note="first order in J2")
def _(p):
    h, e, i = p.nums(r"a = R_E \+ # km, e = #, i = # deg")
    return ok_mean_rates(RE + h * 1e3, e, i * D2R, MU, RE, {2: J2})[1] * DAY / D2R


@REG.drill("m04", "g_ss_incl", DSST + ", SPICE (tropical year)", n=6, rtol=1e-6, atol=1e-4, note="first order in J2")
def _(p):
    a = RE + p.num("altitude # km") * 1e3
    sun = 2 * np.pi / spice().tyear()
    return brentq(lambda i: ok_mean_rates(a, 1e-4, i * D2R, MU, RE, {2: J2})[0] - sun, 92, 110, xtol=1e-7)


@REG.drill("m04", "g_ltan_drift", "ERFA (mean longitude of the Sun)", rtol=1e-4, atol=5e-3)
def _(p):
    """Node angle minus the mean longitude of the Sun (IAU mean elements), as clock time."""
    import erfa
    rate, days = p.nums(r"moves at # deg/day \(eastward\). After # days")
    jc = np.array([0.26, 0.26 + days / 36525])
    L = np.unwrap(erfa.fae03(jc))                        # mean longitude of the Earth from the moving equinox of 2000
    prec = 5028.796195 / 3600 * D2R                      # general precession, rad per century (IAU 2006)
    sun = (L[1] - L[0]) / D2R + prec * days / 36525 / D2R
    turns = round((0.9856 * days - sun) / 360)
    return (rate * days - (sun + 360 * turns)) / 15 * 60


@REG.drill("m04", "g_critical", DSST, n=4, rtol=1e-6)
def _(p):
    return critical("retrograde" in p)


@functools.cache
def critical(retro):
    a, b = (110, 125) if retro else (55, 70)
    return brentq(lambda i: ok_mean_rates(7.2e6, 0.01, i * D2R, MU, RE, {2: J2})[1], a, b, xtol=1e-7)


@REG.drill("m04", "g_frozen_e", DSST, n=6, rtol=2e-3, note="first order in e, as in the textbook formula")
def _(p):
    h, i = p.nums(r"a = R_E \+ # km, i = # deg")

    def rate(e):
        return ok_mean_rates(RE + h * 1e3, e, i * D2R, MU, RE, {2: J2, 3: J3}, argp=np.pi / 2,
                             scale=1e-2, span=0.2 * DAY)[1]
    return brentq(rate, 2e-4, 3e-3, xtol=1e-9) * 1e3


def bsk_density(h, h0, rho0, H):
    """Basilisk's exponential atmosphere at the height h (all in m and kg/m^3)."""
    from Basilisk.architecture import messaging
    from Basilisk.simulation import exponentialAtmosphere
    from Basilisk.utilities import SimulationBaseClass, macros
    sim = SimulationBaseClass.SimBaseClass()
    sim.CreateNewProcess("p").addTask(sim.CreateNewTask("t", macros.sec2nano(1.0)))
    atm = exponentialAtmosphere.ExponentialAtmosphere()
    atm.planetRadius, atm.baseDensity, atm.scaleHeight = RE, rho0, H
    msg = messaging.SCStatesMsgPayload()
    msg.r_BN_N = [RE + h - h0, 0, 0]                 # its base height is the planet radius
    sc = messaging.SCStatesMsg().write(msg)
    atm.addSpacecraftToModel(sc)
    sim.AddModelToTask("t", atm)
    sim.InitializeSimulation()
    sim.ConfigureStopTime(macros.sec2nano(1.0))
    sim.ExecuteSimulation()
    return atm.envOutMsgs[0].read().neutralDensity


@REG.drill("m04", "g_density", "Basilisk exponentialAtmosphere", n=10, accept=True, note="printed density has 4 digits")
def _(p):
    h0, rho0, H = p.nums(r"h0 = # km, rho0 = # kg/m\^3, H = # km")
    h, scale = p.nums(r"rho at h = # km in units of # kg")
    return bsk_density(h * 1e3, h0 * 1e3, rho0, H * 1e3) / scale


@REG.drill("m04", "g_scale_height", "Basilisk exponentialAtmosphere", n=5, rtol=1e-6)
def _(p):
    fac, dh = p.nums("by a factor # over # km")
    return brentq(lambda H: bsk_density(4e5 + dh * 1e3, 4e5, 1e-12, H * 1e3) * fac - 1e-12, 5, 300, xtol=1e-9,
                  rtol=1e-12)


def ok_drag(rho, v, B, mass=100.0):
    """Orekit's isotropic drag for B = m / (Cd A)."""
    o = orekit()
    cd = 2.2
    d = o.IsotropicDrag(mass / (B * cd), cd)
    s = o.SpacecraftState(ok_kepler(7e6, 0, 0, 0, 0, 0, MU)).withMass(mass)
    return arr(d.dragAcceleration(s, float(rho), V([-v, 0, 0]), o.jpype.JArray(o.jpype.JDouble)([1.0, cd])))


@REG.drill("m04", "g_drag_mag", "Orekit IsotropicDrag")
def _(p):
    rho, v, B = p.nums(r"rho = # kg/m\^3, speed relative to the air # km/s, B = m/\(C_D A\) = # kg")
    return np.linalg.norm(ok_drag(rho, v * 1e3, B)) * 1e6


@REG.drill("m04", "g_vrel", "Orekit (rotating frame)")
def _(p):
    """The speed in a frame that turns with the Earth."""
    o = orekit()
    h = p.num("orbit at # km")
    i = 0.0 if "prograde" in p else np.pi
    pv = ok_kepler(RE + h * 1e3, 0, i, 0, 0, 0.3, MU).getPVCoordinates()
    spin = o.AngularCoordinates(o.Rotation.IDENTITY, V([0, 0, p.num("omega_E = # rad/s")]))
    return float(spin.applyTo(pv).getVelocity().getNorm())


@REG.drill("m04", "g_da_per_rev", "Orekit (one revolution with drag)", kind=SIMULATION, n=6, accept=True,
           note="full orbit with constant density; the course formula is the first-order loss")
def _(p):
    o = orekit()
    h, rho, B = p.nums(r"h = # km \(R_E = 6378.137 km\), rho = # kg/m\^3, B = # kg")
    a = RE + h * 1e3
    r, v = ok_rv(ok_kepler(a, 0, 1.0, 0, 0, 0, MU))
    atm = o.SimpleExponentialAtmosphere(o.OneAxisEllipsoid(float(a), 0.0, o.inertial), float(rho), 0.0, 1e15)
    pr = ok_numerical(r, v, MU, [o.DragForce(atm, o.IsotropicDrag(100.0 / (B * 2.2), 2.2))], tol=1e-8, mass=100.0)
    s = pr.propagate(o.epoch.shiftedBy(2 * np.pi * float(np.sqrt(a ** 3 / MU))))
    return a - float(s.getOrbit().getA())


@REG.drill("m04", "g_lifetime_H", "SUNDIALS (CVODE)", kind=SIMULATION, n=10, rtol=1e-4,
           note="integrates the decay down by 25 scale heights")
def _(p):
    rho, h, H, B = p.nums(r"rho0 = # kg/m\^3 at h0 = # km, H = # km, B = # kg")
    a0 = RE + h * 1e3
    H *= 1e3
    # drag from Orekit for a circular orbit; height as the variable
    v = np.sqrt(MU / a0)
    dadt = -2 * a0 ** 2 / MU * v * np.linalg.norm(ok_drag(rho, v, B))
    t = cvode(lambda x, y: [np.exp(-x)], np.linspace(0, 25, 3), [0.0])[-1][0]        # in units of H/|da/dt|
    return t * H / abs(dadt) / DAY


@REG.drill("m04", "g_checksum", "Orekit (TLE parser)")
def _(p):
    o = orekit()
    line = re.search(r"^([12] .{66})\?$", p.text, re.M).group(1)
    other = {"1": "2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667",
             "2": "1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753"}[line[0]]
    num = line[2:7]
    other = fix(other[:2] + num + other[7:68])
    good = []
    for d in range(10):
        pair = (line + str(d), other) if line[0] == "1" else (other, line + str(d))
        try:
            if o.TLE.isFormatOK(*pair):
                good.append(d)
        except Exception:  # noqa: BLE001 - Orekit throws for a wrong checksum
            pass
    assert len(good) == 1, good
    return float(good[0])


def fix(line68):
    """Close a TLE line with the checksum that the sgp4 library computes."""
    from sgp4 import io
    return io.fix_checksum(line68 + "0")


@REG.drill("m04", "g_tle_sma", OK)
def _(p):
    n = p.num("motion of # rev/day") * 2 * np.pi / DAY
    return brentq(lambda a: float(ok_kepler(a, 0.01, 1, 0, 0, 0, MU).getKeplerianMeanMotion()) - n, 6e6, 9e6,
                  xtol=1e-4) / 1e3


@REG.drill("m04", "g_bstar", "sgp4 (reference SGP4 code)")
def _(p):
    from sgp4.api import Satrec
    field = re.search(r"reads '(.{8})'", p.text).group(1)
    l1 = fix("1 00005U 58002B   00179.78495062  .00000023  00000-0 " + field + " 0  475")
    return Satrec.twoline2rv(l1, fix("2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.8241915741366")).bstar / 1e-6


def ok_elevation(h_km, central_deg, R=RE):
    """Elevation in Orekit's topocentric frame on a spherical Earth."""
    o = orekit()
    f = o.TopocentricFrame(o.OneAxisEllipsoid(float(R), 0.0, o.inertial), o.GeodeticPoint(0.0, 0.0, 0.0), "gs")
    sat = V(np.array(spice().latrec(R + h_km * 1e3, central_deg * D2R, 0.0)))
    return float(f.getElevation(sat, o.inertial, o.epoch)) / D2R


@REG.drill("m04", "g_elevation", OK, atol=1e-7)
def _(p):
    return ok_elevation(*p.nums("at altitude # km, # deg of central angle"))


@REG.drill("m04", "g_coverage", OK)
def _(p):
    h, eps = p.nums("altitude # km, minimum elevation # deg")
    return brentq(lambda g: ok_elevation(h, g) - eps, 0.01, 80, xtol=1e-10)


@REG.drill("m04", "g_longitude", "NASA SPICE", atol=1e-8)
def _(p):
    gm, ra = p.num("GMST = # deg"), p.num("TEME is # deg")
    x = spice().mxv(spice().rotate(gm * D2R, 3), spice().radrec(7000, ra * D2R, 0.3))
    return spice().reclat(x)[1] / D2R


# ---- derivations -------------------------------------------------------------

@REG.deriv("m04.D1", OK, rtol=1e-9)
def _(x, y, z, mu, J2, R):
    return j2_accel([x, y, z], mu, R, J2)[2]


@REG.deriv("m04.D2", OK, rtol=1e-9)
def _(r, z, mu, J2, R):
    return -j2_potential([np.sqrt(r * r - z * z), 0, z], mu, R, J2)


def _leo(rng):
    a = RE + 1e3 * rng.uniform(600, 9000)
    return {"n": np.sqrt(MU / a ** 3), "J2": J2, "R": RE, "a": a, "e": rng.uniform(0.001, 0.05),
            "i": rng.uniform(0.2, 2.9)}


@REG.deriv("m04.D3", DSST, n=8, rtol=1e-4, atol=1e-12, points=_leo, note="first order in J2")
def _(n, J2, R, a, e, i):
    return ok_mean_rates(a, e, i, n * n * a ** 3, R, {2: J2})[0]


@REG.deriv("m04.D4", DSST, n=5, rtol=1e-4, note="first order in J2",
           points=lambda rng: {"Wdot": 1.991e-7 * rng.uniform(0.6, 1.2), "a": RE + 1e3 * rng.uniform(400, 1500),
                               "mu": MU, "J2": J2, "R": RE})
def _(Wdot, a, mu, J2, R):
    return np.cos(brentq(lambda i: ok_mean_rates(a, 1e-4, i, mu, R, {2: J2})[0] - Wdot, 1.6, 2.4, xtol=1e-10))


@REG.deriv("m04.D5", DSST, n=8, rtol=1e-4, atol=1e-4, note="first order in J2",
           points=lambda rng: {"i": rng.choice([rng.uniform(0.2, 1.4), rng.uniform(1.75, 2.9)])})
def _(i):
    w = ok_mean_rates(7.5e6, 0.02, i, MU, RE, {2: J2})
    return w[1] / w[0]


@REG.deriv("m04.D6", "Orekit (IsotropicDrag)", rtol=1e-6, atol=1e-12,
           points=lambda rng: {"rho": 10 ** rng.uniform(-13, -10), "mu": MU, "a": RE + 1e3 * rng.uniform(200, 800),
                               "B": rng.uniform(20, 200)})
def _(rho, mu, a, B):
    """Measured: semi-major axis just after a tiny velocity change by the drag."""
    r, v = ok_rv(ok_kepler(a, 0, 0.9, 0.2, 0, 0.4, mu))
    acc = np.linalg.norm(ok_drag(rho, np.linalg.norm(v), B))
    dt = 1e-3 / acc                                        # 1 mm/s
    from validation.tools import ok_orbit
    u = v / np.linalg.norm(v)
    a2 = [float(ok_orbit(r, v + s * acc * dt * u, mu).getA()) for s in (-1, 1)]
    return (a2[0] - a2[1]) / 2 / dt


@REG.deriv("m04.D7", "SUNDIALS (CVODE)", kind=SIMULATION, n=8, rtol=1e-6)
def _(rho0, mu, a0, B, H):
    rate = rho0 * np.sqrt(mu * a0) / B
    return cvode(lambda x, y: [np.exp(-x)], np.linspace(0, 30, 3), [0.0])[-1][0] * H / rate


@REG.deriv("m04.D8", OK, rtol=1e-8)
def _(r, R, g):
    return ok_elevation((r - R) / 1e3, g / D2R, R) * D2R
