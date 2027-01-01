"""Module 5 (least squares, Kalman filter) against FilterPy, python-control and others.  SPOILER WARNING: see core.py."""

import re

import numpy as np

from validation.core import REG
from validation.tools import r_eval

FP, CT, UN, SM = "FilterPy", "python-control", "uncertainties", "statsmodels"


def kf(x, P, F=None, H=None, R=None, Q=None):
    """A FilterPy Kalman filter with the given matrices."""
    from filterpy.kalman import KalmanFilter
    x, P = np.atleast_1d(np.asarray(x, float)), np.atleast_2d(np.asarray(P, float))
    n = len(x)
    H = np.eye(1, n) if H is None else np.atleast_2d(H)
    f = KalmanFilter(dim_x=n, dim_z=len(H))
    f.x, f.P, f.H = x.reshape(-1, 1), P, H
    f.F = np.eye(n) if F is None else np.atleast_2d(F)
    f.Q = np.zeros((n, n)) if Q is None else np.atleast_2d(Q)
    f.R = np.eye(len(H)) if R is None else np.atleast_2d(R)
    return f


def van_loan(A, G, dt):
    """FilterPy's Van Loan discretisation: Phi, Q_d for dx/dt = A x + G w (unit white noise)."""
    from filterpy.common import van_loan_discretization
    return van_loan_discretization(np.atleast_2d(np.asarray(A, float)), np.atleast_2d(np.asarray(G, float)), dt)


def correlated(P, mean=None):
    import uncertainties as un
    P = np.atleast_2d(P)
    return np.array(un.correlated_values(np.zeros(len(P)) if mean is None else mean, P))


@REG.drill("m05", "g_lin_var", UN)
def _(p):
    import uncertainties as un
    s1, s2 = p.nums("s1 = #, s2 = #")
    rho = p.num("rho = #")
    x1, x2 = un.correlated_values_norm([(0, s1), (0, s2)], [[1, rho], [rho, 1]])
    lhs = re.search(r"y = (.*)\. Give", p.text).group(1)
    a, b = re.match(r"(-?\d* ?)x1 ([+-] \d* ?)x2", lhs).groups()
    a, b = (float({"": "1", "-": "-1", "+": "1"}.get(s.replace(" ", ""), s.replace(" ", ""))) for s in (a, b))
    return (a * x1 + b * x2).s ** 2


def element(p):
    i, j = p.nums(r"row #, column #")
    return int(i) - 1, int(j) - 1


@REG.drill("m05", "g_transform_elem", UN)
def _(p):
    import uncertainties as un
    y = p.mat(1) @ correlated(p.mat(0)) + np.array([0.3, -0.7])
    return un.covariance_matrix(list(y))[element(p)[0]][element(p)[1]]


@REG.drill("m05", "g_chol_entry", "mpmath (30 digits)")
def _(p):
    import mpmath
    L = mpmath.cholesky(mpmath.matrix(p.mat(0).tolist()))
    return float(L[1, 0] if "Give L21" in p else L[1, 1])


@REG.drill("m05", "g_sample", "SciPy (Covariance.from_cholesky)")
def _(p):
    from scipy.stats import Covariance
    return p.vec("m =") + Covariance.from_cholesky(p.mat(0)).colorize(p.vec("draw z ="))


@REG.drill("m05", "g_fuse_two", SM)
def _(p):
    import statsmodels.api as sm
    y1, s1, y2, s2 = p.nums(r"y1 = # \(sigma #\), y2 = # \(sigma #\)")
    return sm.WLS([y1, y2], np.ones(2), weights=[s1 ** -2, s2 ** -2]).fit().params[0]


@REG.drill("m05", "g_mean_std", UN)
def _(p):
    import uncertainties as un
    n, s = p.nums(r"average # independent .*?standard deviation #")
    return (sum(un.ufloat(0, s) for _ in range(int(n))) / n).s


@REG.drill("m05", "g_line_slope_var", SM)
def _(p):
    import statsmodels.api as sm
    t, s = p.vec("at t ="), p.num("standard deviation #")
    return s ** 2 * sm.OLS(t, sm.add_constant(t)).fit().normalized_cov_params[1, 1]


@REG.drill("m05", "g_cond_square", "mpmath (60 digits)", n=8, atol=1e-6)
def _(p):
    """A matrix with this condition number; the condition number of the normal equations from its SVD."""
    import mpmath
    with mpmath.workdps(60):
        k = int(p.num("= 1e#"))
        rng = np.random.default_rng(k)
        U, V = (mpmath.qr(mpmath.matrix(rng.normal(size=(n, n)).tolist()))[0] for n in (4, 3))
        D = mpmath.zeros(4, 3)
        for i, e in enumerate((0, -k / 2, -k)):
            D[i, i] = mpmath.mpf(10) ** e
        H = U * D * V.T
        s = mpmath.svd_r(H.T * H, compute_uv=False)
        return float(mpmath.log10(max(s) / min(s)))


@REG.drill("m05", "g_scalar_gain", FP)
def _(p):
    f = kf(0, p.num("variance p = #"), H=p.num("h = #"), R=p.num("r = #"))
    f.update(1.0)
    return f.K[0, 0]


@REG.drill("m05", "g_scalar_update", FP)
def _(p):
    x, P, z, R = p.nums(r"x_hat = #, variance p = #\..*?z = #, variance r = #")
    f = kf(x, P, R=R)
    f.update(z)
    return [f.x[0, 0], f.P[0, 0]]


@REG.drill("m05", "g_cv_predict", FP)
def _(p):
    f = kf([0, 0], p.mat(0), F=[[1, p.num("dt = #")], [0, 1]])
    f.predict()
    return f.P[element(p)]


def any_gain(p, r, h, k):
    """Variance of the error after an update with the gain k, from independent errors."""
    import uncertainties as un
    e, v = un.ufloat(0, np.sqrt(p)), un.ufloat(0, np.sqrt(r))         # z - h x_hat = h e + v
    return (e - k * (h * e + v)).s ** 2


@REG.drill("m05", "g_joseph_scalar", UN)
def _(p):
    return any_gain(*p.nums(r"variance p = #, r = #"), 1.0, p.num("k = #"))


@REG.drill("m05", "g_random_constant", FP)
def _(p):
    P0, R = p.nums(r"P0 = #, R = #")
    f = kf(0, P0, R=R)
    for _ in range(int(p.num("after # measurements"))):
        f.predict()
        f.update(0.0)
    return f.P[0, 0]


@REG.drill("m05", "g_zoh_scalar", CT)
def _(p):
    import control
    a, b = p.nums(r"a = #, b = #")
    d = control.sample_system(control.ss(a, b, 1, 0), p.num("dt = #"), "zoh")
    return [d.A[0, 0], d.B[0, 0]]


@REG.drill("m05", "g_cv_qd", FP)
def _(p):
    from filterpy.common import Q_continuous_white_noise
    return Q_continuous_white_noise(2, p.num("dt = #"), p.num("q = #"))[element(p)]


def gm_density(tau, sigma):
    """Spectral density that gives the stationary standard deviation sigma (Lyapunov equation)."""
    import control
    return sigma ** 2 / control.lyap(np.array([[-1 / tau]]), np.array([[1.0]]))[0, 0]


@REG.drill("m05", "g_gm", FP + " and " + CT)
def _(p):
    tau, sigma, dt = p.num("tau = #"), p.num("sigma = #"), p.num("dt = #")
    phi, q = van_loan(-1 / tau, np.sqrt(gm_density(tau, sigma)), dt)
    return [phi[0, 0], q[0, 0]]


@REG.drill("m05", "g_gm_qc", CT)
def _(p):
    return gm_density(p.num("tau = #"), p.num("of x is #"))


def random_walk_std(n, T):
    """Standard deviation of the integral of white noise with the coefficient n after the time T."""
    return np.sqrt(van_loan(0, n, T)[1][0, 0])


@REG.drill("m05", "g_arw", FP + " and Astropy units")
def _(p):
    import astropy.units as u
    n = (p.num("N = #") * u.deg / u.h ** 0.5).to_value(u.deg / u.s ** 0.5)
    dt = 1 / p.num("at # Hz")
    return random_walk_std(n, dt) / dt                       # a sample is the angle increment / dt


@REG.drill("m05", "g_rrw", FP)
def _(p):
    return random_walk_std(p.num("K = #"), p.num("after # h"))


@REG.drill("m05", "g_nees_2d", FP)
def _(p):
    from filterpy.stats import mahalanobis
    return mahalanobis(p.vec("error e ="), np.zeros(2), p.mat(0)) ** 2


@REG.drill("m05", "g_nees_dof", "R (random chi-square draws)", kind="simulation", n=12)
def _(p):
    n, runs = p.nums(r"# states, # Monte Carlo runs")
    mean = r_eval(f"{{set.seed(1); mean(rchisq(4e6, {int(n)}))}}")[0]
    return round(mean * (runs if "SUM" in p else 1))


def _blocks(*A):
    return np.array(A, float)


CASES = {
    "1-D constant velocity [p, v]; you measure p.": ([[0, 1], [0, 0]], [[1, 0]]),
    "1-D constant velocity [p, v]; you measure v only.": ([[0, 1], [0, 0]], [[0, 1]]),
    "2-D constant velocity [x, y, vx, vy]; you measure x only.": (np.eye(4, k=2), [[1, 0, 0, 0]]),
    "2-D constant velocity [x, y, vx, vy]; you measure x and y.": (np.eye(4, k=2), np.eye(2, 4)),
    "Angle and gyro bias [theta, b], dtheta/dt = w_meas - b; you measure theta.": ([[0, -1], [0, 0]], [[1, 0]]),
    "Two constants [a, b]; you measure only their sum a + b.": (np.zeros((2, 2)), [[1, 1]]),
    "1-D constant acceleration [p, v, a]; you measure p.": (np.eye(3, k=1), [[1, 0, 0]]),
    "1-D constant acceleration [p, v, a]; you measure a only.": (np.eye(3, k=1), [[0, 0, 1]]),
}


@REG.drill("m05", "g_obs_rank", CT)
def _(p):
    import control
    A, C = CASES[p.text.split("\n")[0]]
    A, C = np.array(A, float), np.array(C, float)
    d = control.sample_system(control.ss(A, np.zeros((len(A), 1)), C, 0), 0.5, "zoh")
    return np.linalg.matrix_rank(control.obsv(d.A, d.C))


def steady(q, r):
    """Prior variance of the steady-state filter from python-control's Riccati solver."""
    import control
    one = np.array([[1.0]])
    return control.dare(one, one, q * one, r * one)[0][0, 0]


@REG.drill("m05", "g_riccati", CT + " and " + FP)
def _(p):
    q, r = p.num("= q = #"), p.num("= r = #")
    f = kf(0, steady(q, r), R=r)
    f.update(0.0)
    return f.K[0, 0] if "Kalman gain" in p else steady(q, r)


@REG.drill("m05", "g_rts_scalar", FP)
def _(p):
    F, Q, pk, psn = p.nums(r"F = #, Q = #\. Filtered variance at k: #\. Smoothed variance at k\+1: #")
    f = kf(0, pk, F=F, Q=Q)
    return f.rts_smoother(np.zeros((2, 1, 1)), np.array([[[pk]], [[psn]]]))[1][0, 0, 0]


# ---- derivations -------------------------------------------------------------

@REG.deriv("m05.D1", UN)
def _(a, b, s1, s2, rho):
    import uncertainties as un
    x1, x2 = un.correlated_values_norm([(0, s1), (0, s2)], [[1, rho], [rho, 1]])
    return (a * x1 + b * x2).s ** 2


@REG.deriv("m05.D2", SM)
def _(y1, y2, r1, r2):
    import statsmodels.api as sm
    return sm.WLS([y1, y2], np.ones(2), weights=[1 / r1, 1 / r2]).fit().params[0]


@REG.deriv("m05.D3", FP)
def _(p, r, h):
    f = kf(0, p, H=h, R=r)
    f.update(1.0)
    return f.K[0, 0]


REG.deriv("m05.D4", UN)(any_gain)


@REG.deriv("m05.D5", FP)
def _(q, dt):
    from filterpy.common import Q_continuous_white_noise
    return Q_continuous_white_noise(2, dt, q)[0, 0]


@REG.deriv("m05.D6", FP)
def _(qc, tau, dt):
    return van_loan(-1 / tau, np.sqrt(qc), dt)[1][0, 0]


REG.deriv("m05.D7", CT)(steady)
