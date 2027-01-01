"""Module 7 (control) against python-control, MuJoCo, Basilisk and CVXPY.  SPOILER WARNING: see core.py."""

import functools
import re

import numpy as np
from scipy.optimize import brentq

from validation.core import REG
from validation.tools import ep, mj_model, mj_moment, mj_quad, mujoco, rbk

CT, MJ, BS = "python-control", "MuJoCo", "Basilisk"


@functools.cache
def ct():
    import control
    return control


def column(p, name):
    return p.vec(name + " =")


@REG.drill("m07", "g_pendulum_jacobian", "CasADi (automatic differentiation)")
def _(p):
    import casadi as ca
    g, L, c = p.nums(r"g = #, L = #, c = #")
    x = ca.SX.sym("x", 2)
    f = -(g / L) * ca.sin(x[0]) - c * x[1]
    return float(ca.Function("f", [x], [ca.jacobian(f, x)])([np.pi if "upright" in p else 0.0, 0])[0])


def cartpole(M, m, L, g):
    """A and B of a cart-pole in MuJoCo about the upright position, by finite differences."""
    mj = mujoco()
    mod, d = mj_model(f"""<mujoco><option gravity="0 0 {-g}"/><worldbody><body>
        <joint type="slide" axis="1 0 0"/><inertial pos="0 0 0" mass="{M}" diaginertia="1 1 1"/>
        <body><joint type="hinge" axis="0 1 0"/>
        <inertial pos="0 0 {L}" mass="{m}" diaginertia="1e-12 1e-12 1e-12"/></body></body></worldbody></mujoco>""")

    def acc(x, u):
        d.qpos[:], d.qvel[:], d.qfrc_applied[:] = x[:2], x[2:], [u, 0]
        mj.mj_forward(mod, d)
        return d.qacc.copy()
    h, E = 1e-5, np.eye(4)
    A = np.array([(acc(h * e, 0) - acc(-h * e, 0)) / 2 / h for e in E]).T
    return np.vstack([np.eye(2, 4, k=2), A]), np.r_[0, 0, (acc(0 * E[0], h) - acc(0 * E[0], -h)) / 2 / h]


@REG.drill("m07", "g_cartpole_entry", MJ, rtol=1e-6)
def _(p):
    M, m, L, g = p.nums(r"cart M = # kg, point mass m = # kg .*?L = # m, g = #,")
    A, B = cartpole(M, m, L, g)
    i = [int(s) - 1 for s in re.search(r"Give [AB]\[([\d,]+)\]", p.text).group(1).split(",")]
    return A[tuple(i)] if len(i) == 2 else B[i[0]]


def eigs(A):
    import mpmath
    with mpmath.workdps(30):
        return np.array([complex(x) for x in mpmath.eig(mpmath.matrix(np.asarray(A).tolist()), left=False,
                                                        right=False)])


@REG.drill("m07", "g_eig_max_real", "mpmath (30 digits)")
def _(p):
    return eigs(p.mat(0)).real.max()


@REG.drill("m07", "g_spectral_radius", "mpmath (30 digits)")
def _(p):
    return np.abs(eigs(p.mat(0))).max()


@REG.drill("m07", "g_char_poly", CT)
def _(p):
    return ct().ss2tf(p.mat(0), [[1.0], [0.3]], [[1.0, 0.7]], [[0.0]]).den[0][0][1:]


@REG.drill("m07", "g_dc_gain", CT)
def _(p):
    return ct().dcgain(ct().ss(p.mat(0), column(p, "B").reshape(2, 1), column(p, "C").reshape(1, 2),
                               p.num("D = #")))


def peak(zeta, wn=1.0):
    """(time, height) of the first peak of the simulated step response."""
    wd = wn * np.sqrt(1 - zeta ** 2)
    t = np.linspace(0, 1.5 * np.pi / wd, 3001)
    _, y = ct().step_response(ct().tf([wn ** 2], [1, 2 * zeta * wn, wn ** 2]), t)
    i = int(np.argmax(y))
    a, b, _ = np.polyfit(t[i - 1:i + 2] - t[i], y[i - 1:i + 2] - y[i], 2)
    return t[i] - b / 2 / a, y[i] - b * b / 4 / a


@REG.drill("m07", "g_overshoot", CT + " (step response)", atol=1e-5)
def _(p):
    return 100 * (peak(p.num("zeta = #"))[1] - 1)


@REG.drill("m07", "g_peak_time", CT + " (step response)", rtol=1e-5)
def _(p):
    return peak(*p.nums(r"zeta = #, wn = #"))[0]


@REG.drill("m07", "g_zeta_from_overshoot", CT + " (step response)", rtol=1e-5)
def _(p):
    os = p.num("overshoots by #")
    return brentq(lambda z: 100 * (peak(z)[1] - 1) - os, 0.01, 0.99, xtol=1e-10)


@REG.drill("m07", "g_pi_zero", CT)
def _(p):
    kp, ki = p.nums("kp = #, ki = #")
    return (ct().tf([kp], [1]) + ct().tf([ki], [1, 0])).zeros()[0].real


@REG.drill("m07", "g_dfilter", CT)
def _(p):
    tau = p.num("tau = #")
    if "very high" in p:
        return abs(ct().tf([p.num("kd = #"), 0], [tau, 1])(1e9j))
    return ct().sample_system(ct().tf([1.0, 0], [tau, 1]), p.num("dt = #"), "backward_diff").poles()[0].real


@REG.drill("m07", "g_gain_margin", CT)
def _(p):
    K, a, b = p.nums(r"L\(s\) = # / \(s \(s \+ #\) \(s \+ #\)\)")
    gm, _, wpc, _ = ct().margin(ct().tf([K], np.polymul([1, a, 0], [1, b])))
    return wpc if "frequency" in p else gm


@REG.drill("m07", "g_delay_margin", "mpmath (root of the characteristic equation)", atol=1e-9)
def _(p):
    """A loop with this margin; the delay that puts a closed-loop root on the imaginary axis."""
    import mpmath
    pm, w = p.nums(r"phase margin # deg at gain crossover #")
    a = brentq(lambda a: ct().margin(loop(a, w))[1] - pm, 1e-3 * w, 1e3 * w, xtol=1e-13 * w)
    L = loop(a, w)
    k, c = L.num[0][0][-1], L.den[0][0]

    def char(om, T):
        s = mpmath.mpc(0, om)
        z = c[0] * s * s + c[1] * s + k * mpmath.exp(-s * T)
        return [z.real / k, z.imag / k]
    return float(mpmath.findroot(char, (0.95 * w, 0.9 * np.radians(pm) / w))[1])


def loop(a, w):
    """K / (s (s + a)) with the gain crossover w."""
    return ct().tf([1 / abs(ct().tf([1], [1, a, 0])(1j * w))], [1, a, 0])


@REG.drill("m07", "g_tustin_pole", CT)
def _(p):
    a, T = p.nums(r"pole s = -#\..*?T = # s")
    return ct().sample_system(ct().tf([a], [1, a]), T, "tustin" if "Tustin" in p else "zoh").poles()[0].real


@REG.drill("m07", "g_prewarp", CT)
def _(p):
    """The resonance of the analogue prototype whose discrete poles lie at the angle w_d T."""
    T, wd = p.num("with T = #"), p.num("w_d = #")

    def angle(wc):
        return np.angle(ct().sample_system(ct().tf([wc ** 2], [1, 0, wc ** 2]), T, "tustin").poles()[0])
    return brentq(lambda wc: abs(angle(wc)) - wd * T, 0.1 * wd, 20 * wd, xtol=1e-10)


@REG.drill("m07", "g_ctrb_det", CT)
def _(p):
    return np.linalg.det(ct().ctrb(p.mat(0), column(p, "B").reshape(2, 1)))


def poles2(wn, z):
    return np.roots([1, 2 * z * wn, wn * wn])


@REG.drill("m07", "g_companion_K", CT, atol=1e-7)
def _(p):
    wn, z = p.nums(r"wn = # rad/s, zeta = #\.")
    return np.asarray(ct().place_acker(p.mat(0), np.array([[0.0], [1]]), poles2(wn, z))).ravel()


@REG.drill("m07", "g_observer_double_int", CT)
def _(p):
    s = p.num("at s = -#")
    return np.asarray(ct().place_acker(np.array([[0.0, 0], [1, 0]]), np.array([[1.0], [0]]), [-s, -s])).ravel()


def lqr(a, b, q, r):
    K, _, E = ct().lqr(np.array([[a]]), np.array([[b]]), np.array([[q]]), np.array([[r]]))
    return K[0, 0], E[0].real


@REG.drill("m07", "g_scalar_lqr", CT, rtol=1e-7)
def _(p):
    a, b, q, r = p.nums(r"x' = # x \+ # u, cost ∫ \(# x\^2 \+ # u\^2\)")
    return lqr(a, b, q, r)[1 if "pole" in p else 0]


@REG.drill("m07", "g_separation", CT, n=12, atol=1e-2, note="repeated poles limit the numerical accuracy")
def _(p):
    """Close the loop around a random plant with an observer and a state feedback."""
    pc, po = p.vec(r"eig\(A - BK\) ="), p.vec(r"eig\(A - LC\) =")
    n = len(pc)
    rng = np.random.default_rng(n)
    A, B, C = rng.normal(size=(n, n)), rng.normal(size=(n, 1)), rng.normal(size=(1, n))
    K = np.asarray(ct().place_acker(A, B, pc)).reshape(1, n)
    L = np.asarray(ct().place_acker(A.T, C.T, po)).reshape(n, 1)
    plant = ct().ss(A, B, C, 0)
    comp = ct().ss(A - B @ K - L @ C, L, K, 0)
    return eigs(ct().feedback(plant, comp).A).real.max()


def one_axis(J):
    """Small rotation about one axis: state [angle, rate], outputs [dq_v, rate] with Basilisk's kinematics."""
    def output(t, x, u, params):
        return [rbk().PRV2EP(np.array([x[0], 0, 0]))[1], x[1]]
    s = ct().nlsys(lambda t, x, u, params: [x[1], u[0] / J], output, inputs=1, outputs=2, states=2)
    return s.linearize([1e-7, 0], [0], eps=1e-4)


def damping(J, Kp, Kd):
    s = one_axis(J)
    A = s.A - s.B @ np.array([[Kp, Kd]]) @ s.C
    e = np.linalg.eigvals(A)
    wn = np.sqrt(np.prod(e).real)
    return -np.sum(e).real / 2 / wn, wn


@REG.drill("m07", "g_pd_zeta", CT + " and " + BS, rtol=1e-6)
def _(p):
    return damping(*p.nums(r"J = # kg m\^2, .*?Kp = #, Kd = #\."))[0 if "zeta" in p else 1]


@REG.drill("m07", "g_pd_gains", CT + " and " + BS, rtol=1e-6)
def _(p):
    J, wn, z = p.num("J = #"), p.num("wn = #"), p.num("zeta = #")
    s = one_axis(J)
    return (np.asarray(ct().place_acker(s.A, s.B, poles2(wn, z))) @ np.linalg.inv(s.C)).ravel()


@REG.drill("m07", "g_pd_torque_sign", BS, accept=True, note="printed quaternion has 4 decimals")
def _(p):
    """Through the rotation matrix, which has no sign ambiguity."""
    q = p.vec(r"q =")
    dq = rbk().C2EP(rbk().EP2C(ep(q / np.linalg.norm(q))))
    return -p.num("Kp = #") * dq[1:] * np.sign(dq[0])


@REG.drill("m07", "g_hysteresis", CT + " (relay with hysteresis)", atol=1e-9)
def _(p):
    delta, h, dq4 = p.nums(r"delta = #: h_prev = #, dq4 = #\.")
    nl = ct().relay_hysteresis_nonlinearity(1.0, delta)
    nl(10 * h)
    return nl(dq4)


@REG.drill("m07", "g_gyro_term", MJ)
def _(p):
    m, d = mj_quad(1.0, p.vec(r"J = diag"), 0.1, 0.01, g=0.0)
    d.qvel[3:] = p.vec("omega =")
    mujoco().mj_forward(m, d)
    return d.qfrc_bias[3:]


@REG.drill("m07", "g_torque_saturation", "CVXPY (projection on the ball)", atol=1e-5)
def _(p):
    import cvxpy as cp
    x = cp.Variable(3)
    cp.Problem(cp.Minimize(cp.norm(x - p.vec("tau ="))),          # the nearest torque inside the limit
               [cp.norm(x) <= p.num("<= #")]).solve(solver="CLARABEL")
    return x.value


def cascade(wi, k):
    """Damping ratio of the outer loop around the lagged rate loop."""
    e = ct().feedback(ct().tf([wi], [1, wi]) * ct().tf([k], [1, 0]), 1).poles()
    return -np.sum(e).real / 2 / np.sqrt(np.prod(e).real)


@REG.drill("m07", "g_cascade_zeta", CT)
def _(p):
    wi = p.num("wi = #")
    if re.search(r"k = [\d.]+", p.text):
        return cascade(wi, p.num("k = #"))
    z = p.num("zeta = #")
    return brentq(lambda k: cascade(wi, k) - z, 1e-3 * wi, 10 * wi, xtol=1e-12)


def mj_allocate(T, tau, l, k):
    """Rotor thrusts that give the force -T on body z and the torque tau in MuJoCo."""
    M = mj_moment(*mj_quad(1.0, [0.01, 0.01, 0.02], l, k))
    return np.linalg.lstsq(M, np.r_[0, 0, -T, tau], rcond=None)[0]


@REG.drill("m07", "g_hover", MJ)
def _(p):
    m, d = mj_quad(p.num("mass #"), [0.01, 0.01, 0.02], 0.1, 0.01, g=p.num("g = #"))
    mujoco().mj_forward(m, d)
    return np.linalg.lstsq(mj_moment(m, d), d.qfrc_bias, rcond=None)[0][0]


def command(p):
    return p.num("T = #"), p.vec("tau ="), p.num("\nl = #"), p.num("k = #")


@REG.drill("m07", "g_mixer_motor", MJ)
def _(p):
    return mj_allocate(*command(p))[int(p.num("of motor #")) - 1]


@REG.drill("m07", "g_yaw_scale", MJ + " and CVXPY (linear program)", atol=1e-6)
def _(p):
    import cvxpy as cp
    T, tau, l, k = command(p)
    lo, hi = p.nums(r"limits \[#, #\]")
    M = mj_moment(*mj_quad(1.0, [0.01, 0.01, 0.02], l, k))
    f, a = cp.Variable(4), cp.Variable()
    cp.Problem(cp.Maximize(a), [M[2:] @ f == np.r_[-T, tau[:2], 0] + a * np.r_[0, 0, 0, tau[2]],
                                f >= lo, f <= hi, a <= 1]).solve(solver="CLARABEL")
    return float(a.value)


# ---- derivations -------------------------------------------------------------

@REG.deriv("m07.D1", MJ, rtol=1e-6)
def _(M, m, L, g):
    return cartpole(M, m, L, g)[0][3, 1]


@REG.deriv("m07.D2", CT + " (step response)", atol=1e-6)
def _(zeta):
    return peak(zeta)[1] - 1


@REG.deriv("m07.D3", CT)
def _(wn, zeta):
    return ct().margin(ct().tf([wn ** 2], [1, 2 * zeta * wn, 0]))[3]


@REG.deriv("m07.D4", CT)
def _(a, T):
    return ct().sample_system(ct().tf([1], [1, a]), T, "tustin").poles()[0].real


@REG.deriv("m07.D5", CT, rtol=1e-7)
def _(a, b, q, r):
    return lqr(a, b, q, r)[0]


@REG.deriv("m07.D6", CT + " and " + BS, rtol=1e-6)
def _(J, Kp, Kd):
    return damping(J, Kp, Kd)[0]


@REG.deriv("m07.D7", MJ)
def _(T, tx, ty, tz, l, k):
    return mj_allocate(T, np.array([tx, ty, tz]), l, k)[0]


@REG.deriv("m07.D8", CT)
def _(wi, k):
    return cascade(wi, k)
