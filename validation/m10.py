"""Module 10 (drone simulation, flight code, test statistics) against MuJoCo, Basilisk, python-control and R.
SPOILER WARNING: see core.py."""

import ctypes
import ctypes.util

import numpy as np
from scipy.optimize import brentq, fsolve

from validation.core import REG, REIMPLEMENTED, SIMULATION
from validation.m07 import MJ, ct, mj_allocate, poles2
from validation.m08 import R1, r_runs
from validation.tools import ep, mj_moment, mj_quad, mujoco, qv, r_eval, rbk

D2R = np.pi / 180
CT = "python-control"
J = [0.01, 0.01, 0.02]


@REG.drill("m10", "g_rotor_torque", MJ, atol=1e-9)
def _(p):
    arm, c = p.nums(r"arm = # m \(centre to rotor\), c_tau = #")
    tau = (mj_moment(*mj_quad(1.0, J, arm, c)) @ p.vec("f ="))[3:]
    return tau[["roll", "pitch", "yaw"].index(p.text.split("Give the ")[1].split()[0])]


@REG.drill("m10", "g_allocation", MJ)
def _(p):
    arm, c, T = p.nums(r"arm = # m, c_tau = # m\.\s+Wanted: T = # N")
    return mj_allocate(T, p.vec(r"\[L, M, N\] ="), arm, c)[int(p.num("of rotor #")) - 1]


def fly(m, thrust, quat=(1, 0, 0, 0), g=9.81):
    """Acceleration (world) and accelerometer reading of a quadrotor with the total thrust ``thrust``."""
    mod, d = mj_quad(m, J, 0.2, 0.01, g=g)
    d.qpos[3:7] = quat
    d.ctrl[:] = thrust / 4
    mujoco().mj_forward(mod, d)
    return d.qacc[:3].copy(), d.sensordata.copy()


@REG.drill("m10", "g_hover_thrust", MJ)
def _(p):
    m = p.num("mass # kg")
    if "thrust-to-weight" in p:
        up = -fly(m, 4 * p.num("maximum thrust # N"))[0][2]
        return 1 + up / 9.81
    return brentq(lambda T: fly(m, T)[0][2], 0, 100 * m, xtol=1e-12) / 4


def pitched(th):
    """MuJoCo attitude (body to world) for the course's pitch angle th, nose up positive."""
    return [np.cos(th / 2), 0, np.sin(th / 2), 0]


@REG.drill("m10", "g_tilt_for_accel", MJ)
def _(p):
    """Thrust and tilt for which the simulated drone holds its height and has this acceleration."""
    a = p.num("horizontally at # m/s")
    m = p.num("A # kg") if "total thrust" in p else 1.0

    def miss(x):
        acc = fly(m, x[0] * m, pitched(-x[1]))[0]
        return [acc[0] - a, acc[2]]
    T, th = fsolve(miss, [12.0, 0.3], xtol=1e-13)
    return T * m if "total thrust" in p else th / D2R


@REG.drill("m10", "g_euler_equation", MJ)
def _(p):
    m, d = mj_quad(1.0, p.vec(r"J = diag") * 1e-3, 0.1, 0.01)
    d.qvel[3:] = p.vec("omega =")
    d.qfrc_applied[3:] = p.vec("tau =")
    mujoco().mj_forward(m, d)
    return d.qacc[3:]


@REG.drill("m10", "g_pd_gains", CT)
def _(p):
    wn, z = p.nums(r"omega_n = # rad/s and zeta = #\.")
    K = np.asarray(ct().place_acker(np.array([[0.0, 1], [0, 0]]), np.array([[0.0], [1]]), poles2(wn, z))).ravel()
    return K[0 if "Give kp" in p else 1]


@REG.drill("m10", "g_cf_time_constant", CT)
def _(p):
    rate, k = p.nums(r"at # Hz with correction gain k = #")
    wn, zeta, _ = ct().damp(ct().ss([[1 - k]], [[k]], [[1]], [[0]], 1 / rate), doprint=False)
    return 1 / (wn[0] * zeta[0])


def cf_steady(k, b, dt):
    """The filter of gnc.h with Basilisk's attitude functions, level and still, gyro bias about x."""
    q = np.array([1.0, 0, 0, 0])                           # Basilisk order, scalar first
    down = np.array([0, 0, 1.0])
    last = 0.0
    for i in range(200000):
        q = rbk().addEP(q, rbk().PRV2EP(np.array([b * dt, 0, 0])))
        d = k * np.cross(down, rbk().EP2C(q) @ down)
        c = np.r_[1.0, d / 2]
        q = rbk().addEP(q, c / np.linalg.norm(c))
        if i % 50 == 0:
            roll = 2 * np.arctan2(q[1], q[0])
            if abs(roll - last) < 1e-13 * (1 + abs(roll)) and i:
                break
            last = roll
    return abs(roll)


CF = "Second implementation of gnc.h with Basilisk's attitude functions"


@REG.drill("m10", "g_cf_bias", CF, kind=SIMULATION, n=10, accept=True,
           note="full filter run; the course formula holds for small angles")
def _(p):
    rate, k, b = p.nums(r"at # Hz, k = #\..*?bias of # deg/s")
    return cf_steady(k, b * D2R, 1 / rate) / D2R


@REG.drill("m10", "g_specific_force", MJ)
def _(p):
    m, T, tilt = p.nums(r"mass # kg, total thrust # N, tilted\s+# deg")
    return fly(m, T, pitched(tilt * D2R))[1][2]


def altitude_error(g, delta, kp):
    """Rest position of the closed vertical loop (python-control's operating point search)."""
    kd, m = 3.0, 1.0

    def f(t, x, u, params):
        T = m * (g - (kp * (0 - x[0]) - kd * x[1]))
        return [x[1], fly(m * (1 + delta), T, g=g)[0][2]]
    s = ct().nlsys(f, None, inputs=1, outputs=2, states=2)
    return ct().find_operating_point(s, [0.0, 0.0], [0.0]).states[0]


@REG.drill("m10", "g_mass_error", MJ + " and " + CT, atol=1e-7)
def _(p):
    import re
    sign = -1 if re.search(r"\(1 - ", p.text) else 1
    return altitude_error(9.81, sign * p.num(r"\(1 [+-] #\)"), p.num("kp = #"))


def pid(p):
    """One step of the specification in gnc.h, written from the header text with mpmath's numbers."""
    from fractions import Fraction as Fr
    kp, ki, kd, il, ul, dt, integ, prev, w, cmd = (Fr(str(x)) for x in p.nums(
        r"kp = #, ki = #, kd = #, i_lim = #, u_lim = #, dt = # s\.\s+State: integ = #, prev_meas = # rad/s\. "
        r"Input: omega = #, omega_cmd = #"))
    err = cmd - w
    rate_term = -kd * (w - prev) / dt
    trial = sorted([-il, integ + ki * err * dt, il])[1]
    want = kp * err + trial + rate_term
    windup = err * want > 0 and abs(want) > ul
    keep = integ if windup else trial
    return float(sorted([-ul, kp * err + keep + rate_term, ul])[1]), float(keep)


SPEC = "Second implementation of gnc.h in exact fractions"


@REG.drill("m10", "g_pid_output", SPEC, kind=REIMPLEMENTED, n=200)
def _(p):
    return pid(p)[0]


@REG.drill("m10", "g_pid_integrator", SPEC, kind=REIMPLEMENTED, n=200)
def _(p):
    return pid(p)[1]


@REG.drill("m10", "g_float_spacing", "C library (nextafterf)")
def _(p):
    lib = ctypes.CDLL(ctypes.util.find_library("m"))
    lib.nextafterf.restype, lib.nextafterf.argtypes = ctypes.c_float, [ctypes.c_float] * 2
    t = p.num("After # h") * 3600
    return lib.nextafterf(t, 3e38) - t


def taylor1(s):
    import mpmath
    with mpmath.workdps(40):
        return mpmath.polyval(mpmath.taylor(lambda x: 1 / mpmath.sqrt(x), 1, 1)[::-1], mpmath.mpf(s) - 1)


@REG.drill("m10", "g_norm_newton", "mpmath (Taylor series)")
def _(p):
    s = p.num("= s = #")
    q = np.sqrt(s) * np.array([0.5, 0.1, -0.7, np.sqrt(0.25)])
    return np.linalg.norm(float(taylor1(s)) * q)


@REG.drill("m10", "g_success_run", R1, n=12, atol=1e-9)
def _(p):
    r, c = p.nums(r"of at least # with #%")
    return r_runs(round(1 - r, 6), c / 100)


@REG.drill("m10", "g_zero_fail_bound", R1, n=10)
def _(p):
    n, c = p.num(r"# runs, zero"), p.num("lower #%")
    return r_eval(f"binom.test({int(n)}, {int(n)}, alternative='greater', conf.level={c / 100})$conf.int[1]")[0]


@REG.drill("m10", "g_wilson", "R (prop.test, Wilson score interval)", n=10)
def _(p):
    k, n = p.nums("# passes in # runs")
    ci = r_eval(f"suppressWarnings(prop.test({int(k)}, {int(n)}, correct=FALSE)$conf.int)")
    return ci[0 if "lower bound" in p else 1]


@REG.drill("m10", "g_uniform_std", "SciPy (stats.uniform)")
def _(p):
    from scipy.stats import uniform
    w = p.num(r"\+/- #")
    return uniform(-w, 2 * w).std()


@REG.drill("m10", "g_three_sigma", "R (pnorm)")
def _(p):
    n, k = p.num("In a #-run"), p.num(r"\+/- # sigma")
    return n * r_eval(f"2 * pnorm(-{k})")[0]


# ---- derivations -------------------------------------------------------------

@REG.deriv("m10.D1", MJ)
def _(f1, f2, f3, f4, l):
    return (mj_moment(*mj_quad(1.0, J, l, 0.01)) @ [f1, f2, f3, f4])[3]


@REG.deriv("m10.D2", MJ)
def _(g, theta):
    return fly(1.3, 1.3 * g / np.cos(theta), pitched(theta), g=g)[0][0]


@REG.deriv("m10.D3", MJ + " and " + CT, atol=1e-7)
def _(g, delta, kp):
    return altitude_error(g, delta, kp)


@REG.deriv("m10.D4", CF, kind=SIMULATION, n=6, rtol=1e-4,
           points=lambda rng: {"k": rng.uniform(0.01, 0.5), "b": rng.uniform(0.001, 0.01),
                               "dt": rng.uniform(1e-3, 0.01)})
def _(k, b, dt):
    return cf_steady(k, b, dt)


@REG.deriv("m10.D5", "mpmath (Taylor series)")
def _(s):
    return float(taylor1(s))


@REG.deriv("m10.D6", CT)
def _(ki, dt, z):
    return ct().ss([[1.0]], [[ki * dt]], [[1.0]], [[ki * dt]], dt)(z).real


@REG.deriv("m10.D7", "R (qbeta)", n=8, rtol=1e-6)
def _(C, R):
    return r_eval(f"exp(uniroot(function(x) log(qbeta({1 - C}, exp(x), 1)) / log({R}) - 1, c(-12, 14), tol=1e-13)$root)")[0]


@REG.deriv("m10.D8", "R (prop.test, Wilson score interval)", n=8)
def _(k, n, z):
    return np.mean(r_eval(f"suppressWarnings(prop.test({k!r}, {n!r}, correct=FALSE, conf.level=2*pnorm({z!r})-1)$conf.int)"))


_ = ep, qv
