"""Module 6 (EKF, sensors, attitude estimation) against CasADi, FilterPy, allantools, MuJoCo and others.
SPOILER WARNING: see core.py."""

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation

from validation.core import REG
from validation.m05 import FP, kf, random_walk_std, van_loan
from validation.tools import ep, mj_model, r_eval, rbk

D2R = np.pi / 180
CA = "CasADi (automatic differentiation)"


def casadi_row(kind, d):
    import casadi as ca
    x = ca.SX.sym("x", 2)
    y = ca.norm_2(x) if kind == "range" else ca.atan2(x[1], x[0])
    return np.array(ca.Function("f", [x], [ca.jacobian(y, x)])(d)).ravel()


@REG.drill("m06", "g_range_row", CA)
def _(p):
    return casadi_row("range", p.vec("p =") - p.vec("at s ="))


@REG.drill("m06", "g_bearing_row", CA)
def _(p):
    return 1000 * casadi_row("bearing", p.vec("p =") - p.vec("at s ="))


@REG.drill("m06", "g_scalar_update", FP)
def _(p):
    x, s, z, r = p.nums(r"prior x = #, prior std #\. Direct .*? z = # with noise std #")
    f = kf(x, s ** 2, R=r ** 2)
    f.update(z)
    return np.sqrt(f.P[0, 0]) if "updated standard" in p else f.x[0, 0]


@REG.drill("m06", "g_bearing_innovation", "Astropy (Angle.wrap_at)")
def _(p):
    import astropy.units as u
    from astropy.coordinates import Angle
    z, h = p.nums(r"Measured bearing # deg, predicted bearing # deg")
    return Angle((z - h) * u.deg).wrap_at(180 * u.deg).deg


def normal_mean(f, s):
    return quad(lambda t: f(t) * np.exp(-t * t / 2 / s / s) / s / np.sqrt(2 * np.pi), -12 * s, 12 * s,
                epsabs=1e-11, epsrel=1e-11, limit=200)[0]


@REG.drill("m06", "g_polar_mean_bias", "QUADPACK (integral over the distribution)", rtol=1e-8, atol=1e-8)
def _(p):
    r, s = p.nums(r"r = # m\..*?N\(0, \(#")
    return r * normal_mean(np.cos, s * D2R) - r


@REG.drill("m06", "g_polar_y_std", "QUADPACK, CasADi", rtol=1e-8, atol=1e-8)
def _(p):
    import casadi as ca
    r, s = p.nums(r"r = # m, .*?N\(0, \(#")
    s *= D2R
    if "LINEARISED" in p:
        t = ca.SX.sym("t")
        return float(ca.Function("f", [t], [ca.jacobian(r * ca.sin(t), t)])(0)) * s
    return r * np.sqrt(normal_mean(lambda t: np.sin(t) ** 2, s) - normal_mean(np.sin, s) ** 2)


@REG.drill("m06", "g_cv_q", FP)
def _(p):
    from filterpy.common import Q_continuous_white_noise
    Q = Q_continuous_white_noise(2, p.num("dt = #"), p.num("q = #"))
    return Q[{"Q[px, px]": (0, 0), "Q[px, vx]": (0, 1), "Q[vx, vx]": (1, 1)}[p.text.split("element ")[1][:9]]]


@REG.drill("m06", "g_arw_convert", "Astropy units")
def _(p):
    import astropy.units as u
    return (p.num("random walk #") * u.deg / u.h ** 0.5).to_value(u.urad / u.s ** 0.5)


@REG.drill("m06", "g_sample_std", FP)
def _(p):
    dt = 1 / p.num("sampled at # Hz")
    return random_walk_std(p.num("sigma_v = #"), dt) / dt


@REG.drill("m06", "g_angle_rw", FP)
def _(p):
    return random_walk_std(p.num("ARW #"), p.num("for # h"))


def adev(density, tau, octaves=12):
    """Allan deviation at tau from a one-sided power spectral density, by allantools."""
    import allantools
    f = np.linspace(0, 2 ** octaves / tau, 2 ** 16 + 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        S = np.nan_to_num(density(f) * np.ones(f.size), posinf=0.0)
        t, a = allantools.psd2allan(S, f, kind="adev")
    return np.interp(tau, t, a)


AL = "allantools"


@REG.drill("m06", "g_allan_white_read", AL, rtol=1e-3)
def _(p):
    tau, s = p.nums(r"read sigma\(# s\) = #")
    return s / adev(lambda f: 2.0, tau)


@REG.drill("m06", "g_allan_rrw_read", AL, rtol=1e-3)
def _(p):
    tau, s = p.nums(r"read sigma\(# s\) = #")
    return s / adev(lambda f: 2.0 / (2 * np.pi * f) ** 2, tau, 5)


def resting(roll, pitch, yaw, g):
    """Accelerometer of a body that is fixed in the world, in MuJoCo (NED world, FRD body)."""
    x, y, z, w = Rotation.from_euler("ZYX", [yaw, pitch, roll], degrees=True).as_quat()
    _, d = mj_model(f"""<mujoco><option gravity="0 0 {g}"/><worldbody><body quat="{w} {x} {y} {z}">
        <site name="s"/><geom size="0.1"/></body></worldbody>
        <sensor><accelerometer site="s"/></sensor></mujoco>""")
    return d.sensordata.copy()


@REG.drill("m06", "g_accel_reading", "MuJoCo (accelerometer)")
def _(p):
    pitch, roll = p.nums(r"pitch # deg, roll # deg")
    return resting(roll, pitch, 37.0, p.num("g = #"))


@REG.drill("m06", "g_accel_tilt", "ahrs (Tilt)", rtol=1e-6)
def _(p):
    from ahrs.filters import Tilt
    q = Tilt().estimate(-p.vec("f_B ="))                       # ahrs takes the gravity direction
    yaw, pitch, roll = Rotation.from_quat(np.r_[q[1:], q[0]]).as_euler("ZYX", degrees=True)
    return roll if "Give the roll" in p else pitch


def davenport(B):
    """K from q^T K q = tr(A(q) B^T), with A(q) from Basilisk, for ten quaternions."""
    def g(q):
        q = np.asarray(q, float)
        return np.trace(rbk().EP2C(ep(q / np.linalg.norm(q))) @ B.T) * (q @ q)
    E = np.eye(4)
    return np.array([[(g(E[i] + E[j]) - g(E[i] - E[j])) / 4 if i != j else g(E[i]) for j in range(4)]
                     for i in range(4)])


@REG.drill("m06", "g_K_parts", "Basilisk (attitude matrix)")
def _(p):
    K = davenport(p.mat(0))
    return K[3, 3] if "K44" in p else K[:3, 3]


@REG.drill("m06", "g_wahba_loss", "SciPy (align_vectors) and mpmath", n=10, rtol=1e-6)
def _(p):
    """Noisy vectors whose K has the printed eigenvalue; the loss of the best fit from SciPy."""
    import mpmath
    w, lam = p.vec("w ="), p.num("K is #")
    rng = np.random.default_rng(len(w))
    r = rng.normal(size=(len(w), 3))
    r /= np.linalg.norm(r, axis=1)[:, None]
    A, noise = Rotation.from_rotvec([0.4, -0.8, 1.1]), rng.normal(size=r.shape)

    def body(s):
        b = A.apply(r) + s * noise
        return b / np.linalg.norm(b, axis=1)[:, None]

    def top(s):
        K = davenport(sum(wi * np.outer(bi, ri) for wi, bi, ri in zip(w, body(s), r)))
        with mpmath.workdps(30):
            return float(max(mpmath.eigsy(mpmath.matrix(K.tolist()), eigvals_only=True)))
    s = brentq(lambda s: top(s) - lam, 0, 0.5, xtol=1e-12)
    return Rotation.align_vectors(body(s), r, weights=w)[1] ** 2 / 2


def pair_covariance(b, s):
    """Covariance of the attitude error from SciPy's sensitivity matrix."""
    s = np.asarray(s, float)
    _, _, S = Rotation.align_vectors(b, b, weights=s ** -2, return_sensitivity=True)
    return S / np.mean(s ** -2)                                # times the harmonic mean of the variances


@REG.drill("m06", "g_two_vectors", "SciPy (align_vectors)")
def _(p):
    i, s1, j, s2 = p.nums(r"b1 = body axis # \(noise # arcsec\), b2 = body axis # \(noise # arcsec\)")
    C = pair_covariance(np.eye(3)[[int(i) - 1, int(j) - 1]], [s1, s2])
    k = int(p.num(r"\(body axis #\), in arcsec")) - 1
    return np.sqrt(C[k, k])


def mekf_axis(P, sv, su, dt):
    """Covariance of [angle error, bias error] after dt, with FilterPy."""
    F, Q = van_loan([[0, -1], [0, 0]], np.diag([sv, su]), dt)
    f = kf([0, 0], P, F=F, Q=Q)
    f.predict()
    return f.P


@REG.drill("m06", "g_1axis_prop", FP)
def _(p):
    pt, pb, ptb, dt = p.nums(r"P_theta = #, P_beta = #, P_theta_beta = #; dt = #")
    return mekf_axis([[pt, ptb], [ptb, pb]], p.num("sigma_v = #"), p.num("sigma_u = #"), dt)[0, 0]


@REG.drill("m06", "g_bias_cross", FP)
def _(p):
    return mekf_axis([[1.0, 0], [0, p.num("P_beta = #")]], 0, 0, p.num("dt = #"))[0, 1]


@REG.drill("m06", "g_reset_dq", "SciPy (Rotation)")
def _(p):
    return Rotation.from_quat(np.r_[p.vec("dtheta =") / 2, 1.0]).as_quat()


def body_change(b):
    """d b / d(dtheta) for b = A(dq) b_hat, with Basilisk's rotation matrix."""
    h = 1e-5
    return np.array([(rbk().PRV2C(h * e) - rbk().PRV2C(-h * e)) @ b / 2 / h for e in np.eye(3)]).T


@REG.drill("m06", "g_meas_jacobian", "Basilisk (finite differences)", atol=1e-8)
def _(p):
    return body_change(p.vec("r ="))[int(p.num("row #")) - 1]


@REG.drill("m06", "g_nees_value", FP)
def _(p):
    from filterpy.stats import mahalanobis
    return mahalanobis(p.vec("error e ="), np.zeros(3), np.diag(p.vec("deviations") ** 2)) ** 2


@REG.drill("m06", "g_nees_bounds", "R (qchisq)", n=10, rtol=1e-9)
def _(p):
    M, n = p.nums("# Monte Carlo runs of a #-state")
    return np.array(r_eval(f"qchisq(c(0.025, 0.975), {n * M})")) / M


def merwe(n, a, b, k):
    from filterpy.kalman import MerweScaledSigmaPoints
    return MerweScaledSigmaPoints(int(n), a, b, k)


@REG.drill("m06", "g_ut_weights", FP)
def _(p):
    s = merwe(*p.nums(r"n = #, alpha = #, beta = #, kappa = #"))
    X = s.sigma_points(np.zeros(s.n), np.eye(s.n))
    return [np.max(X) ** 2 - s.n, s.Wm[0], s.Wc[0], s.Wm[1]]


def ut_square(mu, s, a, b, k):
    from filterpy.kalman import unscented_transform
    pts = merwe(1, a, b, k)
    m, V = unscented_transform(pts.sigma_points(np.array([float(mu)]), np.array([[s * s]])) ** 2, pts.Wm, pts.Wc)
    return m[0], V[0, 0]


@REG.drill("m06", "g_ut_scalar_var", FP)
def _(p):
    mu, s, a, b, k = p.nums(r"N\(#, #\^2\).*?alpha = #, beta = #, kappa = #")
    return ut_square(mu, s, a, b, k)[1 if "UT variance" in p else 0]


# ---- derivations -------------------------------------------------------------

@REG.deriv("m06.D1", CA)
def _(dx, dy):
    return casadi_row("bearing", [dx, dy])[0]


@REG.deriv("m06.D2", FP)
def _(q, dt):
    from filterpy.common import Q_continuous_white_noise
    return Q_continuous_white_noise(2, dt, q)[0, 0]


@REG.deriv("m06.D3", AL, rtol=1e-3)
def _(N, tau):
    return adev(lambda f: 2 * N * N, tau) ** 2


@REG.deriv("m06.D4", AL, rtol=1e-3, atol=1e-15)
def _(K, tau):
    return adev(lambda f: 2 * (K / (2 * np.pi * f)) ** 2, tau, 5) ** 2


@REG.deriv("m06.D5", "SciPy (align_vectors)", atol=1e-15)
def _(s1, s2):
    return pair_covariance(np.eye(3)[:2], [s1, s2])[2, 2]


@REG.deriv("m06.D6", FP, atol=1e-16)
def _(sv, su, dt):
    return van_loan([[0, -1], [0, 0]], np.diag([sv, su]), dt)[1][0, 0]


@REG.deriv("m06.D7", "Basilisk (finite differences)", atol=1e-8)
def _(b1, b2, b3):
    return body_change(np.array([b1, b2, b3]))[0, 1]


@REG.deriv("m06.D8", FP)
def _(s, alpha, beta, kappa):
    return ut_square(0, s, alpha, beta, kappa)[1]
