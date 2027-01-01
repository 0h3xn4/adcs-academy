"""Module 8 (manoeuvres, orbit determination, relative motion) against Orekit, lamberthub, SPICE and R.
SPOILER WARNING: see core.py."""

import functools
import re

import numpy as np
from scipy.optimize import brentq, minimize_scalar

from validation.core import REG
from validation.tools import V, arr, ok_kepler, ok_rv, orekit, r_eval, spice

D2R = np.pi / 180
MU, RE = 3.986004418e14, 6378137.0
MUK, REK = MU / 1e9, RE / 1e3
OK, SP = "Orekit", "NASA SPICE"


def mass_after(m0, dv, isp):
    """Mass after an impulsive burn in Orekit."""
    o = orekit()
    import jpype
    imp = jpype.JClass("org.orekit.forces.maneuvers.ImpulseManeuver")
    det = jpype.JClass("org.orekit.propagation.events.DateDetector")
    prop = o.KeplerianPropagator(ok_kepler(8e6, 0.01, 0.5, 0, 0, 0, MU))
    prop.resetInitialState(prop.getInitialState().withMass(float(m0)))
    prop.addEventDetector(imp(det(o.epoch.shiftedBy(10.0)), V([0, 0, dv]), float(isp)))
    return float(prop.propagate(o.epoch.shiftedBy(20.0)).getMass())


@REG.drill("m08", "g_rocket_dv", OK, n=8)
def _(p):
    isp, m0, mf = p.nums(r"Isp = # s\. It burns from # kg down to # kg")
    return brentq(lambda dv: mass_after(m0, dv, isp) - mf, 1, 12000, xtol=1e-6)


@REG.drill("m08", "g_prop_mass", OK)
def _(p):
    m0, isp, dv = p.nums(r"of # kg \(wet\) with Isp = # s needs a\s+# m/s")
    return m0 - mass_after(m0, dv, isp)


def speeds(r1, r2, mu=MU):
    """Orekit: speeds at the two ends of the transfer ellipse, circular speeds, half period."""
    a, e = (r1 + r2) / 2, abs(r2 - r1) / (r1 + r2)
    t = ok_kepler(a, e, 0.3, 0, 0, 0, mu)

    def s(o, dt=0.0):
        return np.linalg.norm(ok_rv(o, dt)[1])
    T = float(t.getKeplerianPeriod())
    return s(t), s(t, T / 2), *(s(ok_kepler(r, 0, 0.3, 0, 0, 0, mu)) for r in (r1, r2)), T / 2


@REG.drill("m08", "g_hohmann_total", OK)
def _(p):
    h1, h2 = p.nums("orbits at # km and\\s+# km")
    vp, va, c1, c2, _ = speeds(RE + h1 * 1e3, RE + h2 * 1e3)
    return vp - c1 + c2 - va


@REG.drill("m08", "g_hohmann_tof", OK)
def _(p):
    h1, h2 = p.nums("from # km to # km")
    return speeds(RE + h1 * 1e3, RE + h2 * 1e3)[4] / 60


@REG.drill("m08", "g_pure_plane_change", OK, rtol=1e-6)
def _(p):
    """The same point on two circular orbits with different inclination."""
    h, di = p.num("orbit at # km"), p.num("change of # deg")
    v = [ok_rv(ok_kepler(RE + h * 1e3, 0, i * D2R, 0.4, 0, 0, MU))[1] for i in (40, 40 + di)]
    return np.linalg.norm(v[1] - v[0])


@REG.drill("m08", "g_combined_burn", SP)
def _(p):
    v1, v2, di = p.nums(r"apogee speed # km/s, GEO speed # km/s, inclination to\s+remove # deg")
    R = spice().axisar([1, 0, 0], di * D2R)
    return spice().vdist(spice().mxv(R, [0, v1, 0]), [0, v2, 0])


@REG.drill("m08", "g_transfer_angle", SP, atol=1e-9)
def _(p):
    a = [spice().recrad(list(p.vec(f"r{i} =")))[1] / D2R for i in (1, 2)]
    return (a[1] - a[0] if "PROGRADE" in p else a[0] - a[1]) % 360


def least_energy(r1, r2, dth):
    """Smallest semi-major axis of all Lambert solutions (lamberthub) over the flight time."""
    from lamberthub import izzo2015
    x1, x2 = np.array([r1, 0, 0]), np.array([r2 * np.cos(dth), r2 * np.sin(dth), 0])

    def a(logt):
        t = np.exp(logt)
        v = izzo2015(1.0, x1, x2, t, prograde=True, rtol=1e-13, atol=1e-13)[0]
        alpha = 2 / r1 - v @ v                     # 1/a, no pole at the parabola
        return -alpha
    T = np.log((r1 + r2) ** 1.5)
    grid = np.linspace(T - 3, T + 3, 61)
    i = int(np.argmin([a(t) for t in grid]))
    return -1 / minimize_scalar(a, bracket=(grid[i - 1], grid[i], grid[i + 1]), tol=1e-9).fun


@REG.drill("m08", "g_amin", "lamberthub (Izzo) over all flight times", n=8)
def _(p):
    r1, r2, d = p.nums(r"\|r1\| = #, \|r2\| = # \(1000 km\), transfer angle #")
    return least_energy(r1, r2, d * D2R)


@REG.drill("m08", "g_c3", SP)
def _(p):
    r, c3 = REK + p.num("orbit at # km"), p.num("C3 = #")
    vc = np.sqrt(MUK / r)

    def energy(dv):
        rp, e = spice().oscltx([r, 0, 0, 0, vc + dv, 0], 0.0, MUK)[:2]
        return MUK * (e - 1) / rp                  # v_inf^2 from SPICE's elements
    return brentq(lambda dv: energy(dv) - c3, 0.5, 12, xtol=1e-12)


@REG.drill("m08", "g_radec", SP)
def _(p):
    ra, dec = p.nums(r"ascension # deg, declination # deg")
    return spice().radrec(1.0, ra * D2R, dec * D2R)


def series(r, mu):
    """Coefficients c, d of f = 1 - c tau^2, g = tau - d tau^3, from SPICE propagation with small steps."""
    n = np.sqrt(mu / r ** 3)
    r0, v0 = np.array([r, 0, 0]), np.array([0, n * r, 0])

    def cd(x):
        t = x / n
        s = spice().prop2b(mu, [*r0, *v0], t)
        return np.array([(1 - s[0] / r) / t ** 2, (t - s[1] / (n * r)) / t ** 3])
    return (4 * cd(0.01) - cd(0.02)) / 3           # removes the next order of the series


@REG.drill("m08", "g_lagrange_g", SP)
def _(p):
    r, tau = p.nums(r"\|r2\| = # km, tau = # s")
    return tau - series(r, MUK)[1] * tau ** 3


@REG.drill("m08", "g_coplanar", SP, atol=1e-9)
def _(p):
    a, b, c = (list(p.vec(f"r{i} =")) for i in (1, 2, 3))
    return 90 - spice().vsep(a, spice().vcrss(b, c)) / D2R


@REG.drill("m08", "g_weighted_mean", "statsmodels")
def _(p):
    import statsmodels.api as sm
    n, s1, s2 = p.nums(r"gives # independent .*?sigma = # m each.*?sigma = # m\. Give")
    w = np.r_[np.full(int(n), s1 ** -2), s2 ** -2]
    return np.sqrt(sm.WLS(np.zeros(len(w)), np.ones(len(w)), weights=w).fit().normalized_cov_params[0, 0])


@REG.drill("m08", "g_range_rate", SP)
def _(p):
    return spice().dvnorm([*p.vec("position"), *p.vec("velocity")])


@REG.drill("m08", "g_stm_compose", "python-control (series connection)")
def _(p):
    import control
    A, B = (np.array(eval(re.search(k + r" = (\[\[.*?\]\])", p.text).group(1)))  # noqa: S307 - our own text
            for k in (r"Phi\(t1, t0\)", r"Phi\(t2, t1\)"))
    i, j = p.nums("row #, column #")
    return control.series(control.ss([], [], [], A), control.ss([], [], [], B)).D[int(i) - 1, int(j) - 1]


def relative(n, x0, v0, t, scale):
    """Relative motion of two SPICE two-body orbits. x0, v0 in the turning frame (radial, in-track, normal).

    The offset is made very small (scale) and the result scaled up: that is the linear model.
    """
    r = (1 / n ** 2) ** (1 / 3)                    # mu = 1
    w = np.array([0, 0, n])
    x0, v0 = scale * np.asarray(x0, float), scale * np.asarray(v0, float)
    s0 = np.array([r, 0, 0, 0, n * r, 0])
    out = []
    for sign in (1, -1):
        d = np.r_[x0, v0 + np.cross(w, x0)] * sign
        s = np.array(spice().prop2b(1.0, s0 + d, t))
        q = np.array(spice().prop2b(1.0, s0, t))
        R = np.array(spice().rotate(n * t, 3))
        out.append(R @ (s[:3] - q[:3]) * sign)
    return (out[0] + out[1]) / 2 / scale


@REG.drill("m08", "g_phasing_drift", SP + " (two orbits)", rtol=1e-6)
def _(p):
    """Two circular orbits with a small difference in height, after one period of the target."""
    dh = p.num("orbit # km") * (-1 if "BELOW" in p else 1)
    r, eps = 7000.0, 1e-5
    T = 2 * np.pi * np.sqrt(r ** 3 / MUK)
    y = []
    for s in (1, -1):
        rc = r + s * eps * dh
        x = spice().prop2b(MUK, [rc, 0, 0, 0, np.sqrt(MUK / rc), 0], T)
        y.append(r * np.arctan2(x[1], x[0]) / eps * s)
    return np.mean(y)


@REG.drill("m08", "g_cross_track", SP + " (two orbits)", atol=1e-3)
def _(p):
    z0, zd, frac = p.nums(r"z0 = # m, zdot0 = # m/s\.\s+Give z \(m\) after # of")
    n = 0.0011
    return relative(n, [0, 0, z0], [0, 0, zd], frac * 2 * np.pi / n, 1e-7)[2]


R1 = "R (exact binomial test)"


@REG.drill("m08", "g_zero_fail", R1, n=12, atol=1e-9)
def _(p):
    f, c = p.nums(r"P\(failure\) < # with # %")
    return r_runs(f, c / 100)


@functools.cache
def r_runs(f, c):
    """Smallest number of runs without failure for which binom.test puts the failure rate below f."""
    return r_eval(f"{{u <- function(n) binom.test(0, n, alternative='less', conf.level={c})$conf.int[2]; "
                  f"a <- 1; b <- 1e5; while (b - a > 1) {{m <- (a + b) %/% 2; if (u(m) > {f}) a <- m else b <- m}}; b}}")[0]


@REG.drill("m08", "g_mc_std_err", "R (glm, binomial)", n=10)
def _(p):
    k, n = p.nums("# of # Monte Carlo runs fail")
    return r_eval(f"summary(glm(cbind({k}, {n - k}) ~ 1, family=binomial(link='identity')))$coefficients[2]")[0]


@REG.drill("m08", "g_exec_sigma", "uncertainties")
def _(p):
    import uncertainties as un
    from uncertainties import umath
    dv, sm, sa = p.nums(r"\|dv\| = # m/s\. Magnitude error 1-sigma # %, pointing error 1-sigma\s+# deg")
    m, a, b = un.ufloat(1, sm / 100), un.ufloat(0, sa * D2R), un.ufloat(0, sa * D2R)
    vec = [dv * m * umath.cos(a) * umath.cos(b), dv * m * umath.sin(a), dv * m * umath.sin(b)]
    return np.sqrt(sum(v.s ** 2 for v in vec))


# ---- derivations -------------------------------------------------------------

@REG.deriv("m08.D1", OK)
def _(mu, r1, r2):
    vp, _, c1, _, _ = speeds(r1, r2, mu)
    return vp - c1


@REG.deriv("m08.D2", "lamberthub (Izzo) over all flight times", n=6)
def _(r1, r2, dth):
    return least_energy(r1, r2, dth)


@REG.deriv("m08.D3", "mpmath (Taylor series)")
def _(z):
    """C(z) from its definition with cos / cosh in 50 digits."""
    import mpmath
    with mpmath.workdps(50):
        def C(x):
            return mpmath.mpf(1) / 2 if x == 0 else (1 - mpmath.cos(mpmath.sqrt(x))) / x
        return float(mpmath.re(mpmath.polyval(mpmath.taylor(C, 0, 2, singular=True)[::-1], z)))


@REG.deriv("m08.D4", SP)
def _(mu, r, tau):
    return 1 - series(r, mu)[0] * tau ** 2


@REG.deriv("m08.D5", "CasADi (automatic differentiation)")
def _(mu, x, y, z):
    import casadi as ca
    r = ca.SX.sym("r", 3)
    return float(ca.Function("f", [r], [ca.hessian(mu / ca.norm_2(r), r)[0]])([x, y, z])[0, 0])


@REG.deriv("m08.D6", SP, rtol=1e-6, atol=1e-7)
def _(dx, dy, dz, dvx, dvy, dvz):
    h = 1e-5
    return (spice().dvnorm([dx + h, dy, dz, dvx, dvy, dvz]) - spice().dvnorm([dx - h, dy, dz, dvx, dvy, dvz])) / 2 / h


@REG.deriv("m08.D7", SP + " (two orbits)", rtol=1e-5, atol=1e-5)
def _(n, t, x0, vx0, vy0):
    return relative(n, [x0, 0, 0], [vx0, vy0, 0], t, 1e-6)[0]


@REG.deriv("m08.D8", SP + " (two orbits)", rtol=1e-5, atol=1e-8)
def _(n, x0):
    """The rate that gives both orbits the same semi-major axis."""
    r, eps = (1 / n ** 2) ** (1 / 3), 1e-6
    x0 *= 1e-3 * r / 1e3

    def period(vy):
        el = [spice().oscltx([r + s * eps * x0, 0, 0, 0, n * r + s * eps * (vy + n * x0), 0], 0.0, 1.0)
              for s in (1, -1)]
        return (el[0][9] - el[1][9]) / eps
    return brentq(period, -10 * abs(n * x0), 10 * abs(n * x0), xtol=1e-18, rtol=1e-12) * 1e6 / r


_ = arr
