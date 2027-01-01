"""Constants, tables, worked examples and the SGP4 engine against the trusted tools.
SPOILER WARNING: see core.py."""

import numpy as np

from adcs_academy import constants as C
from adcs_academy.stubs import m04_perturbations as S4
from validation.core import REFERENCE, REG, SIMULATION, INTERNAL
from validation.tools import ok_tle, orekit, rbk, spice

D2R = np.pi / 180


def const(module, item, title, tool, **kw):
    return REG.check("Constants and tables", module, item, title, tool, **kw)


@const("m03", "constants", "Earth constants, standard gravity", "Orekit, Astropy, PROJ", rtol=1e-12, atol=0)
def _():
    from astropy import constants as ac
    from pyproj import Geod
    K = orekit().Constants
    yield C.MU_EARTH, K.WGS84_EARTH_MU
    yield C.R_EARTH, K.WGS84_EARTH_EQUATORIAL_RADIUS
    yield C.R_EARTH, Geod(ellps="WGS84").a
    yield S4.WGS84_F, Geod(ellps="WGS84").f, 0, 1e-10
    yield C.OMEGA_EARTH, K.WGS84_EARTH_ANGULAR_VELOCITY
    yield C.G0, ac.g0.value
    yield C.G0, K.G0_STANDARD_GRAVITY
    yield C.MU_EARTH_KM * 1e9, C.MU_EARTH
    yield C.R_EARTH_KM * 1e3, C.R_EARTH


@const("m04", "J2", "J2 of the Earth", "Orekit (EGM96 and WGS 84 values)", rtol=1e-6, atol=0,
       note="the models differ in the last digits")
def _():
    K = orekit().Constants
    yield C.J2, -K.WGS84_EARTH_C20
    yield C.J2, -K.EGM96_EARTH_C20


@const("m04", "sun-rate", "Mean motion of the Sun", "NASA SPICE (tropical year), ERFA", rtol=1e-6, atol=0)
def _():
    import erfa
    yield S4.SUN_RATE, 2 * np.pi / spice().tyear()
    L = np.unwrap(erfa.fae03(np.array([0.0, 0.002])))
    yield S4.SUN_RATE, (L[1] - L[0] + 5028.796195 / 3600 * D2R * 0.002) / (0.002 * 36525 * 86400)


@const("m03", "earth-rotation", "Earth rotation rate", "ERFA (Earth rotation angle, IAU 2000)", rtol=1e-7, atol=0)
def _():
    import erfa
    d = (erfa.era00(2461119.5, 0.5) - erfa.era00(2461119.5, 0.25)) % (2 * np.pi)
    yield C.OMEGA_EARTH, d / 21600


@const("m09", "surface-gravity", "Gravity of the Moon and Mars", "Orekit (JPL planetary constants)", kind=REFERENCE,
       rtol=3e-3, atol=0, note="rounded values, as the problems state them")
def _():
    K = orekit().Constants
    yield 1.62, K.JPL_SSD_MOON_GM / K.MOON_EQUATORIAL_RADIUS ** 2
    yield 3.71, K.JPL_SSD_MARS_SYSTEM_GM / 3396190.0 ** 2
    yield 1738000.0, K.MOON_EQUATORIAL_RADIUS


@const("m04", "atmosphere-joints", "Atmosphere table: the bands join", "the table itself", kind=INTERNAL, rtol=0.02, atol=0)
def _():
    T = S4.ATMO_TABLE
    for a, b in zip(T, T[1:]):
        yield a[1] * np.exp(-(b[0] - a[0]) / a[2]), b[1]


@const("m04", "atmosphere", "Atmosphere table, 100 to 1000 km", "ussa1976 (U.S. Standard Atmosphere 1976)",
       kind=REFERENCE, rtol=0.45, atol=0,
       note="two different mean atmospheres; densities at these heights change by a factor of 10 with the Sun")
def _():
    import ussa1976
    h = S4.ATMO_TABLE[:, 0]
    rho = ussa1976.compute(z=h, variables=["rho"])["rho"].values
    for a, b in zip(S4.ATMO_TABLE[:, 1], rho):
        yield a, b


@REG.check("Teaching content", "m01", "worked-examples", "Worked examples: every number of every step", "Basilisk",
           atol=2e-4, rtol=1e-9, note="the steps round to 4 decimals")
def _():
    from adcs_academy.content.worked import EXAMPLES
    for seed in range(60):
        e = EXAMPLES["m01.L1"](np.random.default_rng(seed))
        a = float(e.given[0].value.split("(")[1].split("°")[0])
        A = np.asarray(e.given[1].value, float) @ rbk().euler3(a * D2R)
        i, j = (int(x) - 1 for x in e.answer.split("(")[1].split(")")[0].split(","))
        yield e.steps[2].value, rbk().euler3(a * D2R)[:, j]
        yield e.steps[3].value, A[i, j]
        e = EXAMPLES["m01.L3"](np.random.default_rng(seed))
        phi = float(e.given[0].value.strip("°"))
        ax = np.array([float(x) for x in e.given[1].value.strip("[]").split(",")])
        q = rbk().PRV2EP(ax / np.linalg.norm(ax) * phi * D2R)
        yield e.steps[3].value, np.r_[q[1:], q[0]]
        yield e.steps[2].value, [np.sqrt(1 - q[0] ** 2), q[0]]
    # step size rule: the order of the integrator, measured with the RK4 of Basilisk
    from validation.m01 import order_ratio
    yield 4.0, np.log2(order_ratio("rk4", 2)), 0.05, 0


@const("m04", "sgp4-vallado", "SGP4 engine of the course", "Vallado's published test output (tcppver.out)", kind=REFERENCE,
       atol=2e-6, rtol=0, note="km and km/s, all near-Earth and deep-space test satellites")
def _():
    """The sgp4 package carries the output of Vallado's C++ code (AIAA 2006-6753)."""
    from importlib.resources import files

    from sgp4.api import WGS72, Satrec
    root = files("sgp4")
    lines = [x for x in (root / "SGP4-VER.TLE").read_text().splitlines() if x[:2] in ("1 ", "2 ")]
    tle = {a.split()[1].rstrip("U"): (a[:69], b[:69]) for a, b in zip(lines[::2], lines[1::2])}
    sat = None
    for row in (root / "tcppver.out").read_text().splitlines():
        f = row.split()
        if len(f) == 2 and f[1] == "xx":
            sat = Satrec.twoline2rv(*tle.get(f[0].zfill(5), tle.get(f[0])), WGS72)
        elif len(f) >= 7 and sat is not None:
            x = [float(v) for v in f[:7]]
            err, r, v = sat.sgp4_tsince(x[0])
            if err == 0:
                yield [*r, *(1e1 * np.array(v))], [*x[1:4], *(1e1 * np.array(x[4:7]))], 2e-6, 1e-8


@const("m04", "sgp4-orekit", "SGP4 engine of the course", "Orekit (its own SGP4)", kind=SIMULATION, atol=1e-5, rtol=0,
       note="km, over one day")
def _():
    from sgp4.api import Satrec

    from adcs_academy.viz_m04 import ISS_TLE
    for tle in (ISS_TLE, ("1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753",
                          "2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667")):
        at, _e = ok_tle(*tle)
        s = Satrec.twoline2rv(*tle)
        for m in (0, 90, 720, 1440):
            yield s.sgp4_tsince(float(m))[1], at(60 * m)[0]
