"""A sample of the numbers on the lecture slides against the trusted tools.  SPOILER WARNING: see core.py.

The full check of the slides (about 1600 numbers, all 42 lectures) is a separate set of programs
in the private source repository; docs/validation.md says what it is.
"""

import functools
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

from validation.core import REG
from validation.tools import ok_kepler, ok_mean_rates, ok_rv, r_eval, spice

ROOT = Path(__file__).resolve().parent.parent
D2R, MU, RE, J2 = np.pi / 180, 3.986004418e14, 6378137.0, 1.08262668e-3


@functools.cache
def slides(lid):
    m, n = lid.split(".")
    return next((ROOT / "lectures" / m).glob(f"{n}_*.py")).read_text(encoding="utf-8")


def shows(lid, *texts):
    for t in texts:
        assert t in slides(lid), f"lecture {lid} no longer shows: {t}"


def check(lid, title, tool, **kw):
    return REG.check("Lectures", lid.split(".")[0], f"{lid} slides", title, tool, **kw)


def period(a):
    return ok_kepler(a, 0, 0.5, 0, 0, 0, MU).getKeplerianPeriod()


@check("m03.L1", "Periods, escape speed", "Orekit, NASA SPICE")
def _():
    shows("m03.L1", '"95.6 min"', '"10.6 h"', '"23.93 h"', "== 10.93")
    yield [95.6, 10.6, 23.93], [period(6928e3) / 60, period(24421e3) / 3600, period(42164e3) / 3600], [0.06, 0.06, 0.006], 0
    r = RE + 300e3
    yield 10.93, brentq(lambda v: spice().oscltx([r, 0, 0, 0, v, 0], 0.0, MU)[1] - 1, 8000, 14000) / 1e3, 0.006, 0


def node(h, i):
    return ok_mean_rates(RE + h * 1e3, 1e-3, i * D2R, MU, RE, {2: J2})[0] / D2R * 86400


@check("m04.L2", "Node rates, Sun-synchronous inclinations", "Orekit DSST, NASA SPICE")
def _():
    shows("m04.L2", "−4.5° per day", "+0.99° per day", "−3.3° per day", "+0.72° per day", '"96.7°"', '"97.6°"', '"100.4°"')
    yield [-4.5, 0.99, -3.3, 0.72], [node(550, 53), node(550, 97.6), node(1200, 53), node(1200, 97.6)], [0.06, 0.006, 0.06, 0.006], 0
    sun = 360 / spice().tyear() * 86400
    yield [96.7, 97.6, 100.4], [brentq(lambda i: node(h, i) - sun, 92, 110, xtol=1e-6) for h in (300, 550, 1200)], 0.06, 0


@check("m08.L1", "Burn at the apogee of a transfer orbit with inclination 6°", "Orekit")
def _():
    shows("m08.L1", '"1472 m/s"', '"168 m/s"', '"1640 m/s"', '"1490 m/s"')
    rp, ra = RE + 250e3, 42164e3
    a, e = (rp + ra) / 2, (ra - rp) / (ra + rp)
    v = ok_rv(ok_kepler(a, e, 6 * D2R, 0, 0, np.pi, MU))[1]
    flat = ok_rv(ok_kepler(a, e, 0, 0, 0, np.pi, MU))[1]
    geo = ok_rv(ok_kepler(ra, 0, 0, 0, 0, np.pi, MU))[1]
    c, p = np.linalg.norm(geo - flat), np.linalg.norm(v - flat)
    yield [1472, 168, 1640, 1490], [c, p, c + p, np.linalg.norm(geo - v)], 0.6, 0
