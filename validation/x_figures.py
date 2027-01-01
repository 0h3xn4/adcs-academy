"""The interactive figures and explorers against the trusted tools.

Each figure is drawn as the learner sees it (``plt.show`` and the sliders are caught). The checks read
the printed text and the plotted lines. Explorers run at the ends of every slider and at random settings.
SPOILER WARNING: see core.py."""

import contextlib
import functools
import io
import re
from unittest import mock

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import quad

from adcs_academy import viz, viz_m02, viz_m03, viz_m04, viz_m05, viz_m06, viz_m07, viz_m08, viz_m09, viz_m10
from validation.core import NUM, REG, SIMULATION
from validation.m02 import joint_inertia
from validation.m04 import J2, MU, RE, j2_model, j2_potential
from validation.m05 import kf
from validation.m08 import relative, speeds
from validation.m09 import least_effort
from validation.m10 import fly
from validation.tools import (arr, bsk_spin, cvode, ep, ok_kepler, ok_mean_rates, ok_numerical, ok_rv, ok_tle, orekit, r_eval,
                              rbk, spice)

D2R, DAY, WE, G0 = np.pi / 180, 86400.0, 7.292115e-5, 9.80665
BK, SP, OK, CT, SU, MJ = ("Basilisk", "NASA SPICE", "Orekit", "python-control", "SUNDIALS (CVODE)", "MuJoCo")


def figure_check(module, item, title, tool, **kw):
    kw.setdefault("rtol", 1e-6)
    return REG.check("Figures and explorers", module, item, title, tool, **kw)


class Shot:
    """One drawn figure: its printed text and its lines."""

    def __init__(self, text, fig):
        self.text, self.fig, self.ax = text, fig, fig.axes

    def num(self, pattern):
        m = re.search(pattern.replace("#", f"({NUM})"), self.text.replace(",", ""))
        return float(m.group(1))

    def rows(self, after, n=3):
        lines = self.text.split(after)[1].strip("\n").split("\n")[:n]
        return np.array([[float(x) for x in re.findall(NUM, line)] for line in lines])

    def line(self, k=0, i=0):
        """x and y (and z) of line i in the axes k."""
        a = self.ax[k].get_lines()[i]
        d = a.get_data_3d() if hasattr(a, "get_data_3d") else a.get_data()
        return np.array([np.ma.filled(np.ma.asarray(v, float), np.nan) for v in d])

    def texts(self, k):
        return "\n".join([self.ax[k].get_title()] + [t.get_text() for t in self.ax[k].texts])


def draw(f, *args, **kw):
    out = io.StringIO()
    plt.close("all")
    with mock.patch.object(plt, "show", lambda *a, **k: None), contextlib.redirect_stdout(out):
        f(*args, **kw)
    return Shot(out.getvalue(), plt.gcf())


def explorer(f, n=4, fixed=None):
    """Yield (settings, drawing) at the start values, at every slider end and at n random settings."""
    import ipywidgets
    got = {}

    def interact(show, **controls):
        got.update(show=show, controls=controls)
    with mock.patch.object(ipywidgets, "interact", interact):
        f()
    c = got["controls"]
    start = {k: w.value for k, w in c.items()}

    def ends(w):
        if not hasattr(w, "min"):
            return [True, False]
        return [w.base ** w.min, w.base ** w.max] if hasattr(w, "base") else [w.min, w.max]
    rng = np.random.default_rng(1)
    cases = [start] + [{**start, k: v} for k, w in c.items() for v in ends(w)]
    for _ in range(n):
        x = {}
        for k, w in c.items():
            if not hasattr(w, "min"):
                x[k] = w.value
                continue
            u = w.min + w.step * rng.integers(0, int(round((w.max - w.min) / w.step)) + 1)
            x[k] = float(w.base ** u if hasattr(w, "base") else u)
        cases.append(x)
    for s in cases:
        s = {**s, **(fixed or {})}
        yield s, draw(got["show"], **s)


# ---- Module 1 ----------------------------------------------------------------

@figure_check("m01", "axis_angle_explorer", "Axis and angle explorer", BK, atol=6e-4, note="printed with 3 or 4 decimals")
def _():
    for s, d in explorer(viz.axis_angle_explorer):
        az, el = s["azimuth"] * D2R, s["elevation"] * D2R
        e = np.array(spice().radrec(1.0, az, el))
        A = rbk().PRV2C(e * s["angle"] * D2R)
        yield d.rows("A_BN =\n"), A
        yield d.num(r"trace\(A\) = #"), np.trace(A), 6e-5, 0
        yield d.num(r"det\(A\) = #"), 1.0, 6e-5, 0


@figure_check("m01", "euler_explorer", "Euler angle explorer (3-2-1)", BK, atol=6e-4, note="printed with 3 decimals")
def _():
    for s, d in explorer(viz.euler_explorer, 8):
        A = rbk().euler3212C(np.array([s["yaw"], s["pitch"], s["roll"]]) * D2R)
        yield d.rows("A_BN =\n"), A
        back = np.array([d.num(rf"{k} #") for k in ("yaw", "pitch", "roll")])
        yield rbk().euler3212C(back * D2R), A, 3e-4, 0
        assert ("Gimbal lock" in d.text) == (abs(s["pitch"]) == 90)


@figure_check("m01", "gimbal_lock_rates", "Euler rates near 90 deg pitch", BK, rtol=1e-4)
def _():
    d = draw(viz.gimbal_lock_rates)
    x, y = d.line()
    w = np.array([0, 0.05, 0.05])
    yield y, [np.abs(rbk().BmatEuler321(np.array([0, t, 30]) * D2R) @ w).max() / D2R for t in x]


@figure_check("m01", "double_cover", "Quaternion over two turns", BK, atol=1e-12)
def _():
    d = draw(viz.double_cover)
    for i in range(4):
        x, y = d.line(0, i)
        yield y, [np.roll(rbk().PRV2EP(np.array([1, 2, 2]) / 3 * a * D2R), -1)[i] for a in x]


# ---- Module 2 ----------------------------------------------------------------

def satellite(panel, boom):
    """The same satellite from MuJoCo: inertia about the centre of mass, position of the centre of mass."""
    def box(m, a, b, c):
        return m, (m / 12 * (b * b + c * c), m / 12 * (a * a + c * c), m / 12 * (a * a + b * b))

    def parts(shift):
        out = []
        for (m, I), y, aa in ((box(300, 1.2, 1, .8), 0, 0), (box(25, 2, 1, .03), .5 + boom, panel * D2R),
                              (box(5, .05, boom, .05), .5 + boom / 2, 0)):
            out.append((m, (0, y - shift, 0), I, (0, 1, 0, aa)))
        return out
    c = joint_inertia(parts(0.0))[1][1]
    return joint_inertia(parts(c))[0], c


@figure_check("m02", "inertia_explorer", "Inertia of a satellite with a panel", MJ, atol=6e-3, rtol=1e-6,
              note="printed with 2 decimals")
def _():
    for s, d in explorer(viz_m02.inertia_explorer, 3):
        I, c = satellite(s["panel_deg"], s["boom"])
        yield d.rows("kg m^2) =\n"), I
        yield d.rows("CM (in B) =", 1)[0][1], c, 6e-4, 0
        for i in range(3):
            x, y = d.line(0, 2 * i)
            for k in (0, 30, 77):
                yield y[k], np.linalg.eigvalsh(satellite(x[k], s["boom"])[0])[i], 1e-5, 1e-6


@figure_check("m02", "polhode_explorer", "Polhodes on the momentum sphere", "Basilisk spacecraft simulation",
              kind=SIMULATION, atol=1e-5)
def _():
    for I2 in (4.2, 6.0, 7.8):
        I = np.array([4.0, I2, 8.0])
        H, major = viz_m02._polhode_paths(I2)
        for k in (0, 5, 9):
            s = bsk_spin(np.diag(I), H[k, :, 0] / I, 60.0, 0.05, every=100)
            yield H[k, :, -1], I * s["w"][-1]
            # the colour: the axis that the path keeps its sign on
            w = bsk_spin(np.diag(I), H[k, :, 0] / I, 400.0, 0.05, every=10)["w"]
            yield float(major[k]), float(np.ptp(np.sign(w[:, 2])) == 0)


@figure_check("m02", "intermediate_axis_demo", "Spin about each principal axis", "Basilisk spacecraft simulation",
              kind=SIMULATION, atol=1e-4)
def _():
    I = np.array([4.0, 6.0, 8.0])
    for axis in range(3):
        d = draw(viz_m02.intermediate_axis_demo, axis=axis)
        w0 = np.full(3, 1e-3)
        w0[axis] = 1.0
        s = bsk_spin(np.diag(I), w0, 120.0, 0.01, every=1000)
        for i in range(3):
            x, y = d.line(0, i)
            yield np.interp(s["t"], x, y), s["w"][:, i]


@figure_check("m02", "nutation_cones", "Cones of a spinning symmetric body", "Basilisk spacecraft simulation",
              kind=SIMULATION, atol=1e-6)
def _():
    for Ia in (14.0, 6.0):
        d = draw(viz_m02.nutation_cones, Ia=Ia)
        s = bsk_spin(np.diag([10.0, 10.0, Ia]), [0.15, 0, 0.5], 40.0, 0.02, every=100)
        A = rbk().MRP2C(s["sigma"][-1])
        w = A.T @ s["w"][-1]
        yield d.line(0, 0)[:, -1], A[2]
        yield d.line(0, 1)[:, -1], w / np.linalg.norm(w)


# ---- Module 3 ----------------------------------------------------------------

@figure_check("m03", "conic_explorer", "Conic from a start state", SP, atol=0, rtol=1e-6)
def _():
    r0 = 7000.0
    mu = MU / 1e9
    for s, d in explorer(viz_m03.conic_explorer, 8):
        g, v = s["fpa_deg"] * D2R, s["speed_ratio"] * np.sqrt(mu / r0)
        st = [r0, 0, 0, v * np.sin(g), v * np.cos(g), 0]
        el = spice().oscltx(st, 0.0, mu)
        t = Shot(d.texts(1), d.fig)
        yield t.num("e            = #"), el[1], 6e-5, 0
        yield t.num(r"\|h\|          = #"), np.sqrt(mu * el[0] * (1 + el[1])), 0.06, 0
        if el[1] < 0.999 or el[1] > 1.001:
            yield t.num("a            = #"), el[0] / (1 - el[1]), 0.06, 1e-6
            yield t.num(r"energy eps   = #"), -mu * (1 - el[1]) / 2 / el[0], 6e-5, 0
            kind = "ellipse" if 1e-3 <= el[1] < 1 else "circle" if el[1] < 1 else "hyperbola"
            assert d.texts(0).startswith(kind)
        assert ("impacts" in d.texts(0)) == (el[0] < RE / 1e3)
        xy = d.line(0, 0)
        if xy.shape[1] == 800:
            T = el[10] if el[1] < 1 else 6 * 3600.0
            for k in (200, 500, 799):
                yield xy[:, k], spice().prop2b(mu, st, T * k / 799)[:2], 1e-2, 1e-5


@figure_check("m03", "elements_explorer", "Classical elements in 3-D", OK, atol=1e-9)
def _():
    for s, d in explorer(viz_m03.elements_explorer, 6):
        def pos(nu):
            return ok_rv(ok_kepler(2e7, s["e"], s["i_deg"] * D2R, s["raan_deg"] * D2R, s["argp_deg"] * D2R, nu, MU))[0] / 1e6
        o = d.line(0, 0)
        for k in (0, 77, 200):
            yield o[:, k], pos(2 * np.pi * k / 299)
        yield d.line(0, 4)[:, 1], pos(s["nu_deg"] * D2R)
        yield d.line(0, 3)[:, 1], pos(0.0)


@figure_check("m03", "kepler_equation_plot", "Kepler's equation", OK)
def _():
    d = draw(viz_m03.kepler_equation_plot)
    K = orekit().KeplerianAnomalyUtility
    for i, e in enumerate((0.0, 0.5, 0.9, 0.99)):
        x, y = d.line(0, i)
        m = np.array([float(K.ellipticEccentricToMean(e, float(t))) for t in x])
        yield y, m
        h = 1e-5
        yield d.line(1, i)[1], [(float(K.ellipticEccentricToMean(e, float(t + h)))
                                 - float(K.ellipticEccentricToMean(e, float(t - h)))) / 2 / h for t in x], 1e-8, 1e-6


@figure_check("m03", "eci_vs_ecef", "One orbit in two frames", SP, atol=1e-2, rtol=1e-6)
def _():
    d = draw(viz_m03.eci_vs_ecef)
    a, i = RE / 1e3 + 420, 51.6 * D2R
    v = np.sqrt(MU / 1e9 / a)
    t = np.linspace(0, 6 * 3600, 1500)
    for k in (100, 700, 1499):
        r = np.array(spice().prop2b(MU / 1e9, [a, 0, 0, 0, v * np.cos(i), v * np.sin(i)], t[k])[:3])
        f = spice().mxv(spice().rotate(WE * t[k], 3), r)
        yield d.line(0, 0)[:, k], r[:2]
        yield d.line(1, 0)[:, k], f[:2]
        _, lon, lat = spice().reclat(f)
        yield d.line(2, 0)[:, k], np.array([lon, lat]) / D2R, 1e-5, 0


# ---- Module 4 ----------------------------------------------------------------

def ok_path(r0, v0, t):
    o = orekit()
    p = ok_numerical(r0, v0, MU, [j2_model()], tol=1e-6)
    out = []
    for x in t:
        pv = p.propagate(o.epoch.shiftedBy(float(x))).getPVCoordinates()
        out.append(np.r_[arr(pv.getPosition()), arr(pv.getVelocity())])
    return np.array(out)


@figure_check("m04", "j2_osculating_elements", "Osculating elements with J2", "Orekit (numerical orbit)",
              kind=SIMULATION)
def _():
    d = draw(viz_m04.j2_osculating_elements)
    t = d.line(0, 0)[0] * 3600
    a0 = RE + 700e3
    k = np.linspace(1, len(t) - 1, 12).astype(int)
    Y = ok_path(*ok_rv(ok_kepler(a0, 0.01, 50 * D2R, 0, 0, 0, MU)), t[k])
    for j, y in zip(k, Y):
        el = orekit().KeplerianOrbit(orekit().CartesianOrbit(orekit().PVCoordinates(
            orekit().Vector3D(*map(float, y[:3])), orekit().Vector3D(*map(float, y[3:]))), orekit().inertial,
            orekit().epoch, MU))
        yield d.line(0, 0)[1][j], (float(el.getA()) - a0) / 1e3, 1e-5, 0
        for ax, val in ((1, el.getRightAscensionOfAscendingNode()), (2, el.getPerigeeArgument())):
            x = d.line(ax, 0)[1][j]
            b = float(val) / D2R
            yield x, b + 360 * round((x - b) / 360), 1e-4, 0


@figure_check("m04", "energy_two_ways", "Energy with and without the J2 term", "Orekit (numerical orbit)",
              kind=SIMULATION, atol=1e-9)
def _():
    d = draw(viz_m04.energy_two_ways)
    t = d.line(0, 0)[0] * 3600
    k = np.linspace(0, len(t) - 1, 12).astype(int)
    Y = ok_path(*ok_rv(ok_kepler(RE + 500e3, 0.05, 60 * D2R, 0, 1, 0, MU)), t[k])
    E = np.array([y[3:] @ y[3:] / 2 - MU / np.linalg.norm(y[:3]) for y in Y])
    F = E - np.array([j2_potential(y[:3]) for y in Y])
    yield d.line(0, 0)[1][k], (E - E[0]) / abs(E[0])
    yield d.line(0, 1)[1][k], (F - F[0]) / abs(F[0])


@figure_check("m04", "sun_sync_curve", "Sun-synchronous inclination", "Orekit (DSST), SPICE (tropical year)", atol=6e-4)
def _():
    from scipy.optimize import brentq

    @functools.cache
    def inc(h):
        sun = 2 * np.pi / spice().tyear()
        return brentq(lambda i: ok_mean_rates(RE + h * 1e3, 1e-4, i * D2R, MU, RE, {2: J2})[0] - sun, 92, 110, xtol=1e-7)
    for s, d in explorer(viz_m04.sun_sync_curve, 2):
        yield float(d.texts(0).split("-> ")[1].split()[0]), inc(s["altitude_km"])
        x, y = d.line(0, 0)
        for k in (0, 100, 199):
            yield y[k], inc(float(x[k])), 1e-4, 0


@figure_check("m04", "ground_track_iss", "ISS ground track", "Orekit (TLE propagator), ERFA (sidereal time)", atol=1e-4)
def _():
    import erfa
    d = draw(viz_m04.ground_track_iss)
    x, y = d.line(0, 0)
    t = np.linspace(0, 3 * 3600, 600)
    tle, (jd, frac) = ok_tle(*viz_m04.ISS_TLE)
    for k in (0, 150, 333, 599):
        r = tle(t[k])[0]
        g = erfa.gmst82(jd, frac + t[k] / DAY)
        _, lon, lat = spice().reclat(spice().mxv(spice().rotate(g, 3), list(r)))
        yield [x[k], y[k]], [lon / D2R, lat / D2R]


# ---- Module 5 ----------------------------------------------------------------

@figure_check("m05", "sampling_explorer", "Gaussian samples and ellipses", "FilterPy, R (pchisq)", atol=1e-9)
def _():
    from filterpy.stats import mahalanobis
    p2 = r_eval("pchisq(4, 2)")[0]
    for s, d in explorer(viz_m05.sampling_explorer, 4, fixed={"count": True}):
        a, b, r = s["sigma1"], s["sigma2"], s["rho"]
        P = np.array([[a * a, r * a * b], [r * a * b, b * b]])
        for i in (1, 2):
            xy = d.line(0, i)
            for k in (0, 60, 133):
                yield mahalanobis(xy[:, k], np.zeros(2), P), float(i), 1e-7, 0
        frac = float(d.texts(0).split("%")[0]) / 100
        yield frac, p2, 4 * np.sqrt(p2 * (1 - p2) / 2000), 0
        X = d.line(0, 0)
        C = np.cov(X)
        yield C / np.outer([a, b], [a, b]), P / np.outer([a, b], [a, b]), 4 * np.sqrt(2 / 2000), 0


@figure_check("m05", "conditioning_demo", "Normal equations against QR", "mpmath (60 digits)", rtol=1e-4)
def _():
    import mpmath
    d = draw(viz_m05.conditioning_demo)
    c, e_ne = d.line(0, 0)
    e_qr = d.line(0, 1)[1]
    t = np.linspace(0, 1, 40)
    with mpmath.workdps(60):
        for j, deg in enumerate((2, 5, 8, 11)):
            s = mpmath.svd_r(mpmath.matrix(np.vander(t, deg + 1, increasing=True).tolist()), compute_uv=False)
            yield c[deg - 2], float(max(s) / min(s))
    # the message: the errors stay below cond^2 eps and cond eps (times 100)
    yield float(np.all(e_ne < 100 * c ** 2 * 1.1e-16)), 1.0
    yield float(np.all(e_qr < 100 * c * 1.1e-16)), 1.0


@figure_check("m05", "kf_batch_demo", "Kalman filter against batch least squares", "FilterPy, statsmodels", atol=1e-10)
def _():
    import statsmodels.api as sm
    d = draw(viz_m05.kf_batch_demo)
    z = d.line(0, 0)[1]
    f = kf(0, 4.0, R=1.0)
    for k, zk in enumerate(z):
        f.update(zk)
        yield d.line(0, 1)[1][k], f.x[0, 0]
        if k % 8 == 0:
            n = k + 1
            w = sm.WLS(np.r_[0.0, z[:n]], np.ones(n + 1), weights=np.r_[1 / 4.0, np.ones(n)]).fit()
            yield d.line(0, 2)[1][k], w.params[0]


@figure_check("m05", "discretization_demo", "Process noise over a step", "FilterPy")
def _():
    from filterpy.common import Q_continuous_white_noise, Q_discrete_white_noise
    d = draw(viz_m05.discretization_demo)
    t = d.line(0, 0)[0]
    Q = np.array([Q_continuous_white_noise(2, x, 1.0) for x in t])
    yield d.line(0, 0)[1], Q[:, 0, 0]
    yield d.line(0, 1)[1], [Q_discrete_white_noise(2, x, 1.0)[0, 0] for x in t]
    yield d.line(0, 2)[1], Q[:, 1, 1]
    yield d.line(1, 0)[1], Q[:, 0, 1] / np.sqrt(Q[:, 0, 0] * Q[:, 1, 1])


@figure_check("m05", "consistency_demo", "Filter consistency (NEES and NIS)", "FilterPy, R (qchisq)", atol=1e-9)
def _():
    from filterpy.common import Q_continuous_white_noise
    from filterpy.stats import mahalanobis
    for s, d in explorer(viz_m05.consistency_demo, 1):
        nees, nis = viz_m05._mc_nees(1.0, s["q_ratio"])
        draws = np.random.default_rng(3).standard_normal((100, 2 + 180))
        F = np.array([[1.0, 1], [0, 1]])
        L = np.linalg.cholesky(Q_continuous_white_noise(2, 1.0, 1.0))
        for run in (0, 57):
            f = kf([0, 0], np.diag([10.0, 1]), F=F, Q=Q_continuous_white_noise(2, 1.0, s["q_ratio"]), R=1.0)
            x = np.sqrt([10.0, 1]) * draws[run, :2]
            for k in range(60):
                n = draws[run, 2 + 3 * k:5 + 3 * k]
                x = F @ x + L @ n[:2]
                f.predict()
                f.update(x[0] + n[2])
                if k % 10 == 9:
                    yield nees[run, k], mahalanobis(x, f.x.ravel(), f.P) ** 2, 1e-9, 1e-7
                    yield nis[run, k], f.mahalanobis ** 2, 1e-9, 1e-7
        for ax, dof, data in ((0, 2, nees), (1, 1, nis)):
            yield d.line(ax, 0)[1], data.mean(axis=0)
            band = d.ax[ax].patches[0]
            box = band.get_extents().transformed(d.ax[ax].transData.inverted())
            yield [box.y0, box.y1], np.array(r_eval(f"qchisq(c(0.025,0.975), {100 * dof})")) / 100, 0, 1e-6


@figure_check("m05", "smoother_demo", "Filter and smoother errors", "FilterPy (RTS smoother)", atol=1e-8)
def _():
    from filterpy.common import Q_continuous_white_noise
    d = draw(viz_m05.smoother_demo)
    rng = np.random.default_rng(4)
    F, Q = np.array([[1.0, 1], [0, 1]]), Q_continuous_white_noise(2, 1.0, 0.05)
    f = kf([0, 0], np.diag([100.0, 10]), F=F, Q=Q, R=4.0)
    x, X, xs, Ps = np.array([0.0, 1.0]), [], [], []
    for _ in range(60):
        x = F @ x + np.linalg.cholesky(Q) @ rng.standard_normal(2)
        X.append(x[0])
        f.predict()
        f.update(x[0] + 2 * rng.standard_normal())
        xs.append(f.x.copy())
        Ps.append(f.P.copy())
    X, xs, Ps = np.array(X), np.array(xs), np.array(Ps)
    sm = f.rts_smoother(xs, Ps)
    yield d.line(0, 0)[1], xs[:, 0, 0] - X
    yield d.line(0, 1)[1], sm[0][:, 0, 0] - X
    for c, P in ((0, Ps), (1, sm[1])):
        y = d.ax[0].collections[c].get_paths()[0].vertices[:, 1]
        yield y.max(), 2 * np.sqrt(P[:, 0, 0]).max()


# ---- Module 6 ----------------------------------------------------------------

@figure_check("m06", "linearization_banana", "Polar measurement in x and y", "CasADi, QUADPACK", atol=1e-6)
def _():
    import casadi as ca
    from filterpy.stats import mahalanobis
    for s, d in explorer(viz_m06.linearization_banana, 4):
        r, sr, sb = s["range_m"], s["sigma_range_m"], s["sigma_bearing_deg"] * D2R
        x = ca.SX.sym("x", 2)
        J = np.array(ca.Function("j", [x], [ca.jacobian(ca.vertcat(x[0] * ca.cos(x[1]), x[0] * ca.sin(x[1])), x)])([r, 0]))
        C = J @ np.diag([sr ** 2, sb ** 2]) @ J.T
        red = d.line(0, 3)
        for k in (0, 50, 120):
            yield mahalanobis(red[:, k], np.array([r, 0.0]), C), 2.0, 1e-4, 0
        m = quad(lambda t: np.cos(t) * np.exp(-t * t / 2 / sb ** 2) / sb / np.sqrt(2 * np.pi), -10 * sb, 10 * sb)[0]
        c2 = quad(lambda t: np.cos(t) ** 2 * np.exp(-t * t / 2 / sb ** 2) / sb / np.sqrt(2 * np.pi), -10 * sb, 10 * sb)[0]
        std = np.sqrt((r * r + sr * sr) * c2 - (r * m) ** 2)
        yield d.num("samples #"), r * m, 4 * std / np.sqrt(4000) + 0.006, 0


@figure_check("m06", "wahba_geometry", "Attitude error of two vectors", "SciPy (covariance of align_vectors)",
              atol=0, rtol=0.06, note="simulated with 1500 samples")
def _():
    from validation.m06 import pair_covariance
    for s, d in explorer(viz_m06.wahba_geometry, 4):
        a, n = s["angle_deg"] * D2R, s["noise_deg"]
        if s["noise_deg"] / s["angle_deg"] > 0.05:
            continue                                    # the small-error theory does not hold there
        b = np.array([[1, 0, 0], [np.cos(a), np.sin(a), 0]])
        yield [p.get_height() for p in d.ax[0].patches], np.sqrt(np.diag(pair_covariance(b, [n, n])))


@figure_check("m06", "plot_nees", "NEES plot with its band", "R (qchisq)")
def _():
    rng = np.random.default_rng(0)
    nees = rng.chisquare(4, (20, 50))
    d = draw(viz_m06.plot_nees, np.arange(50), nees, 4)
    box = d.ax[0].patches[0].get_extents().transformed(d.ax[0].transData.inverted())
    lo, hi = np.array(r_eval("qchisq(c(0.005,0.995), 80)")) / 20
    yield [box.y0, box.y1], [lo, hi]
    avg = nees.mean(axis=0)
    yield float(re.search(r"(\d+)% inside", d.texts(0)).group(1)), round(100 * np.mean((avg > lo) & (avg < hi)))


@figure_check("m06", "plot_errors_with_bounds", "Errors with 3-sigma bounds", "NumPy (direct)", kind="second implementation")
def _():
    e, s = np.random.default_rng(0).normal(size=(2, 30, 2))
    d = draw(viz_m06.plot_errors_with_bounds, np.arange(30), e, abs(s), scale=2.0)
    for k in (0, 1):
        for i, y in enumerate((2 * e[:, k], 6 * abs(s[:, k]), -6 * abs(s[:, k]))):
            yield d.line(k, i)[1], y


# ---- Module 7 ----------------------------------------------------------------

@figure_check("m07", "second_order_explorer", "Second-order step response", CT, atol=1e-6)
def _():
    import control
    for s, d in explorer(viz_m07.second_order_explorer, 5):
        z, w = s["zeta"], s["wn"]
        G = control.tf([w * w], [1, 2 * z * w, w * w])
        t, y = d.line(0, 0)
        yield y, control.step_response(G, t)[1]
        p = d.line(1, 0)
        yield np.sort_complex(p[0] + 1j * p[1]).imag, np.sort_complex(G.poles()).imag, 1e-6, 0
        yield np.sort(p[0]), np.sort(G.poles().real), 1e-6, 0


@figure_check("m07", "loop_plots", "Bode and Nyquist plots with margins", "mpmath (roots of the loop equations)",
              atol=0, rtol=6e-3, note="printed with 3 digits")
def _():
    import mpmath
    L = lambda w: 4 / (1j * w * (1j * w + 1) * (1j * w + 2))  # noqa: E731
    d = draw(viz_m07.loop_plots, [4.0], [1.0, 3.0, 2.0, 0.0])
    t = d.texts(0)
    wpc = float(mpmath.findroot(lambda w: mpmath.im(L(w)), 1.3))
    wgc = float(mpmath.findroot(lambda w: abs(L(w)) - 1, 1.1))
    yield float(re.search(r"GM = ([\d.]+)", t).group(1)), 1 / abs(L(wpc))
    yield float(re.search(r"PM = ([\d.]+)", t).group(1)), 180 + np.degrees(np.angle(L(wgc))), 0.06, 0
    ms = d.ax[2].get_legend().get_texts()[0].get_text()
    w = np.linspace(0.5, 3, 200001)
    yield float(ms.split("Ms = ")[1]), np.max(1 / abs(1 + L(w)))
    x, y = d.line(0, 0)
    yield y[::500], 20 * np.log10(abs(L(x[::500]))), 1e-9, 1e-9


@figure_check("m07", "windup_demo", "Integrator windup", SU, kind=SIMULATION, atol=2e-3)
def _():
    d = draw(viz_m07.windup_demo)
    for i, kaw in enumerate((0.0, 5.0)):
        def f(r):
            def rhs(t, x):
                e = r - x[0]
                v = 2 * e + x[1]
                u = min(1.0, max(-1.0, v))
                return [-0.5 * x[0] + u, 3 * e + kaw * (u - v)]
            return rhs
        t1, t2 = np.arange(0, 15.01, 1.0), np.arange(15, 40.01, 1.0)
        a = cvode(f(3.0), t1, [0.0, 0.0], rtol=1e-9)
        b = cvode(f(1.0), t2, a[-1], rtol=1e-9)
        x, y = d.line(0, i)
        yield np.interp(t1, x, y), a[:, 0]
        yield np.interp(t2, x, y), b[:, 0]


@figure_check("m07", "unwinding_demo", "Unwinding of the quaternion law", "SUNDIALS, Basilisk (kinematics)",
              kind=SIMULATION, atol=2e-2)
def _():
    d = draw(viz_m07.unwinding_demo)
    for i, sign in enumerate((False, True)):
        def rhs(t, x):
            q = np.r_[np.cos(x[0] / 2), np.sin(x[0] / 2)] if not sign else \
                rbk().C2EP(rbk().PRV2C(np.array([x[0], 0, 0])))[:2]
            return [x[1], -q[1] - 1.5 * x[1]]
        t = np.arange(0, 25.1, 2.5)
        x, y = d.line(0, i)
        yield np.interp(t, x, y), cvode(rhs, t, [300 * D2R, 0.0], rtol=1e-8)[:, 0] / D2R


@figure_check("m07", "cascade_steps", "Cascade for several bandwidth ratios", "SciPy signal, mpmath", atol=1e-3)
def _():
    from scipy import signal
    from scipy.optimize import brentq
    d = draw(viz_m07.cascade_steps)
    for i, n in enumerate((2, 4, 8)):
        num, den = np.array([1.0, 4.0]), np.polymul([0.02, 1], [0.01, 0, 0])
        kp = 1 / abs(np.polyval(num, 40j) / np.polyval(den, 40j))
        cl = np.polyadd(den, kp * num)
        g = lambda w: np.polyval(kp * num, 1j * w) / np.polyval(cl, 1j * w) / (1j * w)  # noqa: E731
        ka = 1 / abs(g(40 / n))
        x, y = d.line(0, i)
        _, out = signal.step((ka * kp * num, np.polyadd(np.polymul(cl, [1, 0]), ka * kp * num)), T=x)
        yield y, out
        w = brentq(lambda w: abs(ka * g(w)) - 1, 30 / n, 50 / n)
        yield float(re.search(r"PM = (\d+)", d.ax[0].get_legend().get_texts()[i].get_text()).group(1)), \
            180 + np.degrees(np.angle(g(w))), 0.51, 0


# ---- Module 8 ----------------------------------------------------------------

@figure_check("m08", "transfer_compare", "Hohmann and bi-elliptic transfers", OK)
def _():
    d = draw(viz_m08.transfer_compare)
    R = d.line(0, 0)[0]
    for k in (0, 50, 200, 399):
        x = float(R[k])
        vp, va, c1, c2, _ = speeds(1.0, x, 1.0)
        yield d.line(0, 0)[1][k], vp - c1 + c2 - va
        for i, rb in enumerate((15, 40, 100, 400), 1):
            b = max(float(rb), x)
            p1, a1, c1, _, _ = speeds(1.0, b, 1.0)
            if b > x:
                p2, a2, c2, _, _ = speeds(x, b, 1.0)       # inner end first
                yield d.line(0, i)[1][k], p1 - c1 + a2 - a1 + p2 - c2


@figure_check("m08", "pass_geometry", "Passes over a ground station", SP, kind=SIMULATION, atol=1e-5)
def _():
    d = draw(viz_m08.pass_geometry)
    mu, re = MU / 1e9, RE / 1e3
    a = re + 500
    v, inc = np.sqrt(mu / a), 97.4 * D2R
    t = np.arange(0, DAY, 10.0)
    rng, rate, el = (d.line(k, 0)[1] for k in range(3))
    seen = 0
    for k in range(0, len(t), 3):
        s = np.array(spice().prop2b(mu, [a, 0, 0, 0, v * np.cos(inc), v * np.sin(inc)], float(t[k])))
        g = np.array(spice().latrec(re, 11 * D2R + WE * t[k], 48 * D2R))
        rel = np.r_[s[:3] - g, s[3:] - np.cross([0, 0, WE], g)]
        e = 90 - spice().vsep(rel[:3], g) / D2R
        if e > 10.001:
            seen += 1
            yield [rng[k], rate[k], el[k]], [np.linalg.norm(rel[:3]), spice().dvnorm(rel), e], np.array([1e-2, 5e-5, 1e-3]), 0
        elif e < 9.999:
            assert np.isnan(el[k])
    assert seen > 20


@figure_check("m08", "cw_explorer", "Relative motion explorer", "NASA SPICE (two orbits)", kind=SIMULATION,
              atol=0.05, rtol=1e-5)
def _():
    n = np.sqrt(MU / (RE + 400e3) ** 3)
    for s, d in explorer(viz_m08.cw_explorer, 4):
        y, x = d.line(0, 0)
        for k in (150, 400, 599):
            r = relative(1.0, np.array([s["x0"], s["y0"], 0]), np.array([s["xdot0"], s["ydot0"], 0]) / n,
                         6 * np.pi * k / 599, 1e-9)
            yield [x[k], y[k]], r[:2]


# ---- Module 9 ----------------------------------------------------------------

@figure_check("m09", "gravity_turn_fan", "Gravity turns", SU, kind=SIMULATION, atol=1e-3, rtol=1e-5)
def _():
    d = draw(viz_m09.gravity_turn_fan)
    for i, g0 in enumerate((84, 86, 88, 89, 89.5)):
        def rhs(t, y):
            V, gam, m = y[2:5]
            return [V * np.cos(gam), V * np.sin(gam), 15600 / m - 1.62 * np.sin(gam), -1.62 * np.cos(gam) / V,
                    -15600 / 311 / G0]
        e = cvode(rhs, [0, 200, 420], [0, 0, 30.0, g0 * D2R, 4900.0], rtol=1e-10)[-1]
        yield d.line(0, i)[:, -1], e[:2] / 1e3
        yield d.line(1, i)[1][-1], e[3] / D2R


@figure_check("m09", "descent_tgo_explorer", "Minimum-energy landing", "CVXPY (Clarabel)", atol=2e-4, rtol=1e-3)
def _():
    r0, v0, g = np.array([2000.0, -500, 1500]), np.array([-40.0, 10, -30]), np.array([0, 0, -1.62])
    for s, d in explorer(viz_m09.descent_tgo_explorer, 2):
        T = s["t_f"]
        ends = [least_effort(-(r0[i] + v0[i] * T + g[i] * T * T / 2), -(v0[i] + g[i] * T), T) for i in range(3)]
        for i in range(3):
            y = d.line(0, 1 + i)[1]
            yield [1.5 * y[0] - 0.5 * y[1], 1.5 * y[-1] - 0.5 * y[-2]], ends[i]
        a = np.array(ends)
        dv = quad(lambda x: np.linalg.norm(a[:, 0] + (a[:, 1] - a[:, 0]) * x), 0, 1, limit=200)[0] * T
        t, c = d.line(1, 0)
        k = np.argmin(abs(t - T))
        if abs(t[k] - T) < 1e-9:
            yield c[k], dv
        yield np.interp(T, t, c), dv, 0, 3e-3


# ---- Module 10 ---------------------------------------------------------------

@figure_check("m10", "open_loop_hover", "Hover without feedback", MJ, atol=1e-6)
def _():
    d = draw(viz_m10.open_loop_hover)
    c = 0.5 * D2R
    a = fly(0.65, 0.65 * 9.81, [np.cos(c), np.sin(c), 0, 0])[0]
    t = d.line(0, 0)[0]
    yield d.line(0, 0)[1], a[1] * t ** 2 / 2
    yield d.line(0, 1)[1], -a[2] * t ** 2 / 2


@figure_check("m10", "complementary_filter_bode", "Filter frequency response", CT, atol=1e-9)
def _():
    import control
    d = draw(viz_m10.complementary_filter_bode)
    k, dt = 0.003, 1 / 250
    low = control.ss([[1 - k]], [[k]], [[1 - k]], [[k]], dt)
    f = d.line(0, 0)[0]
    H = low(np.exp(2j * np.pi * f * dt))
    yield d.line(0, 0)[1], abs(H)
    yield d.line(0, 1)[1], abs(1 - H)
    wn, z, _ = control.damp(low, doprint=False)
    yield d.line(0, 2)[0][0], wn[0] * z[0] / 2 / np.pi


@figure_check("m10", "pass_count_spread", "Scatter of the pass fraction", "R (dbinom)")
def _():
    d = draw(viz_m10.pass_count_spread)
    for i, n in enumerate((30, 100, 300)):
        yield d.line(0, i)[1], np.array(r_eval(f"dbinom(0:{n}, {n}, 0.97)")) * n


_ = ep
