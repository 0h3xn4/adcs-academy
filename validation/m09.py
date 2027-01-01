"""Module 9 (ascent and landing guidance) against SPICE, SUNDIALS, CasADi, CVXPY and Orekit.
SPOILER WARNING: see core.py."""

import functools

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar

from validation.core import REG, SIMULATION
from validation.m06 import resting
from validation.m08 import OK, mass_after
from validation.tools import cvode, spice

D2R = np.pi / 180
G0 = 9.80665
SP, SU, CP = "NASA SPICE", "SUNDIALS (CVODE)", "CVXPY (Clarabel)"


@REG.drill("m09", "g_gt_rates", SP)
def _(p):
    """Rates of the length and the direction of the velocity vector."""
    V, gam, a, g = p.nums(r"V = # m/s, gamma = # deg, thrust acceleration # m/s\^2, g = #")
    u = np.array([np.cos(gam * D2R), 0, np.sin(gam * D2R)])
    s = [*(V * u), *(a * u - [0, 0, g])]
    return [spice().dvnorm(s), spice().dvsep(s, [1, 0, 0, 0, 0, 0]) / D2R]


def round_rate(g, V, r, gam):
    """Rate of the angle between the position and the velocity over a round planet."""
    v = V * np.array([np.sin(gam), np.cos(gam), 0])
    return -spice().dvsep([r, 0, 0, *v], [*v, *(3.0 * v / V - [g, 0, 0])])


@REG.drill("m09", "g_gt_round", SP)
def _(p):
    R, g, V, h, gam = p.nums(r"R = # m, g = # m/s\^2 at that\s+altitude\)\. V = # m/s, h = # km, gamma = #")
    return round_rate(g, V, R + h * 1e3, gam * D2R) / D2R


@functools.cache
def hamiltonian():
    import casadi as ca
    x, lam, th, a, g = ca.SX.sym("x", 4), ca.SX.sym("l", 4), ca.SX.sym("th"), ca.SX.sym("a"), ca.SX.sym("g")
    f = ca.vertcat(x[2], x[3], a * ca.cos(th), a * ca.sin(th) - g)
    H = ca.dot(lam, f)
    return (ca.Function("ldot", [x, lam, th, a, g], [-ca.gradient(H, x)]),
            ca.Function("H", [x, lam, th, a, g], [H]))


def steer(p, q, r, t):
    """Pitch that makes the Hamiltonian largest at t; the costates run with CasADi's derivatives."""
    ldot, H = hamiltonian()
    x = np.zeros(4)
    lam = np.array([0.0, p, q, r])
    if t > 0:
        lam = cvode(lambda tt, y: np.array(ldot(x, y, 0.3, 5.0, 1.6)).ravel(), [0, t / 2, t], lam)[-1]
    grid = np.linspace(-np.pi, np.pi, 73)
    c = grid[int(np.argmin([-float(H(x, lam, th, 5.0, 1.6)) for th in grid]))]
    th = minimize_scalar(lambda th: -float(H(x, lam, th, 5.0, 1.6)), bounds=(c - 0.1, c + 0.1), method="bounded",
                         options={"xatol": 1e-10}).x
    return th


CO = "CasADi (costates, largest Hamiltonian)"


@REG.drill("m09", "g_lts_angle", CO, n=10, atol=2e-5)
def _(p):
    th0, c, t = p.nums(r"theta0 = # deg, c = # 1/s\.\s+Give theta \(deg\) at t = #")
    return steer(c, 1.0, np.tan(th0 * D2R), t) / D2R


@REG.drill("m09", "g_lts_linear", CO, n=6, atol=1e-4)
def _(p):
    th1, th2, t2, t3 = p.nums(r"pitch # deg at t = 0 s and # deg at t = # s\.\s+Give the pitch \(deg\) at t = #")
    r = brentq(lambda r: steer(0, 1, r, 0) / D2R - th1, 0, 10, xtol=1e-9)
    c = brentq(lambda c: steer(c, 1, r, t2) / D2R - th2, 0, r / t2, xtol=1e-12)
    return steer(c, 1, r, t3) / D2R


@REG.drill("m09", "g_rocket_eq", OK, n=8)
def _(p):
    isp, m0, mf = p.nums(r"Isp = # s, initial mass # kg, final mass # kg")
    return brentq(lambda dv: mass_after(m0, dv, isp) - mf, 1, 12000, xtol=1e-6)


@REG.drill("m09", "g_gravity_loss", SU, rtol=1e-7)
def _(p):
    F, isp, m0, tb, vx = p.nums(r"thrust # N, Isp = # s, m0 = # kg, burn # s\..*?vx = # m/s")
    return cvode(lambda t, y: [-F / isp / G0, F / y[0]], [0, tb / 2, tb], [m0, 0.0])[-1][1] - vx


def coast(p):
    h, vh, hf, vf, g, T = p.nums(r"h = # m, vh = # m/s, target h_f = # m, vh_f = # m/s, gravity acceleration "
                                 r"# m/s\^2, t_go = # s")
    end = cvode(lambda t, y: [y[1], g], [0, T / 2, T], [h, vh])[-1]
    return np.array([hf, vf]) - end, T


@REG.drill("m09", "g_zem", SU, rtol=1e-8)
def _(p):
    return coast(p)[0]


def least_effort(zem, zev, T):
    """Start and end value of the thrust acceleration of the minimum-energy transfer (a quadratic program)."""
    import cvxpy as cp

    def ends(N):
        dt = 1.0 / N
        a = cp.Variable(N)
        tau = 1 - (np.arange(N) + 0.5) * dt
        s = np.array([zem / T ** 2, zev / T])
        cp.Problem(cp.Minimize(cp.sum_squares(a)), [dt * tau @ a == s[0], dt * cp.sum(a) == s[1]]).solve(
            solver="CLARABEL", tol_gap_abs=1e-12, tol_gap_rel=1e-12, tol_feas=1e-12)
        x = a.value
        return np.array([1.5 * x[0] - 0.5 * x[1], 1.5 * x[-1] - 0.5 * x[-2]])
    return (4 * ends(80) - ends(40)) / 3


@REG.drill("m09", "g_eguid_cmd", CP, rtol=1e-5, atol=1e-6)
def _(p):
    z, T = coast(p)
    return least_effort(*z, T)[0]


@REG.drill("m09", "g_eguid_end", CP, rtol=1e-5, atol=1e-6)
def _(p):
    return least_effort(*p.nums(r"ZEM = # m, ZEV = # m/s \(vertical\), t_f = # s"))[1]


@REG.drill("m09", "g_dv_affine", "QUADPACK")
def _(p):
    a0, a1, T = p.nums(r"from # m/s\^2 at t = 0 to # m/s\^2 at t = # s")
    c = a0 / (a0 - a1) * T if a0 * a1 < 0 else T / 2
    return quad(lambda t: abs(a0 + (a1 - a0) * t / T), 0, T, points=[c], epsabs=1e-10)[0]


@REG.drill("m09", "g_hover_dv", "MuJoCo (accelerometer)")
def _(p):
    T, g = p.nums(r"for # s in gravity # m/s")
    return np.linalg.norm(resting(0, 0, 0, g)) * T


@REG.drill("m09", "g_sigma_bounds", "Astropy units")
def _(p):
    import astropy.units as u
    r1, r2, m = p.nums(r"bounds # N <= Gamma <= # N, current mass # kg")
    return ([r1, r2] * u.N / (m * u.kg)).to_value(u.m / u.s ** 2)


def taylor2(rho, z0, z):
    import mpmath
    with mpmath.workdps(40):
        return float(mpmath.polyval(mpmath.taylor(lambda x: rho * mpmath.exp(-x), z0, 2)[::-1], mpmath.mpf(z) - z0))


@REG.drill("m09", "g_taylor_lower", "mpmath (Taylor series)")
def _(p):
    r1, mr, m = p.nums(r"rho1 = # N\. Reference mass exp\(z0\) = # kg, actual mass\s+exp\(z\) = #")
    return taylor2(r1, float(np.log(mr)), float(np.log(m)))


@REG.drill("m09", "g_zoh_pos", "python-control")
def _(p):
    import control
    r, v, u, dt, g = p.nums(r"r_k = # m, v_k = # m/s, thrust acceleration\s+u_k = # m/s\^2 held for dt = # s, "
                            r"gravity # m/s")
    d = control.sample_system(control.ss([[0, 1], [0, 0]], [[0], [1]], np.eye(2), 0), dt, "zoh")
    return d.A @ [r, v] + d.B[:, 0] * (u + g)


@REG.drill("m09", "g_mass_final", SU, rtol=1e-7)
def _(p):
    isp, m0, s, t = p.nums(r"Isp = # s, m0 = # kg\. .*?held at # m/s\^2\s+for # s")
    return m0 - cvode(lambda tt, y: [-s * y[0] / isp / G0], [0, t / 2, t], [m0])[-1][0]


@REG.drill("m09", "g_glide_slope", SP)
def _(p):
    gs, d = p.nums(r"angle # deg above .*?site # m")
    return brentq(lambda h: spice().vsep([d, 0, h], [d, 0, 0]) - gs * D2R, 0, 10 * d, xtol=1e-9)


# ---- derivations -------------------------------------------------------------

@REG.deriv("m09.D1", SP)
def _(g, V, R, h, gamma):
    return round_rate(g, V, R + h, gamma)


@REG.deriv("m09.D2", CO, rtol=1e-5, atol=1e-5)
def _(p, q, r, t):
    return np.tan(steer(p, q, r, t))


@REG.deriv("m09.D3", CP, rtol=1e-5, atol=1e-5)
def _(r, v, rf, vf, g, T):
    end = cvode(lambda t, y: [y[1], g], [0, T / 2, T], [r, v])[-1]
    return least_effort(rf - end[0], vf - end[1], T)[0]


@REG.deriv("m09.D4", "SciPy (BPoly.from_derivatives)")
def _(r, v, rf, vf, af, T):
    from scipy.interpolate import BPoly
    return BPoly.from_derivatives([0, T], [[r, v], [rf, vf, af]])(0.0, 2)


@REG.deriv("m09.D5", "mpmath (Taylor series)")
def _(rho1, z, z0):
    return taylor2(rho1, z0, z)


@REG.deriv("m09.D6", SU)
def _(m_wet, alpha, rho2, t):
    return np.log(cvode(lambda tt, y: [-alpha * rho2], [0, t / 2, t], [m_wet])[-1][0])


@REG.check("Teaching content", "m09", "linear-tangent", "Optimal ascent follows the linear tangent law",
           "CasADi and IPOPT (direct optimisation)", kind=SIMULATION, atol=2e-3, rtol=2e-3)
def _():
    """No steering law is given to the optimiser: only the dynamics, the end conditions, least time."""
    import casadi as ca
    # scaled: 100 s, 1680 m/s, 168 km
    N, a, g, h = 120, 5.0 / 16.8, 1.62 / 16.8, 15 / 168
    opti = ca.Opti()
    X, th, T = opti.variable(4, N + 1), opti.variable(N + 1), opti.variable()

    def f(x, u):
        return ca.vertcat(x[2], x[3], a * ca.cos(u), a * ca.sin(u) - g)
    dt = T / N
    for k in range(N):                              # trapezoidal collocation
        opti.subject_to(X[:, k + 1] == X[:, k] + dt / 2 * (f(X[:, k], th[k]) + f(X[:, k + 1], th[k + 1])))
    opti.subject_to(X[:, 0] == 0)
    opti.subject_to([X[1, -1] == h, X[2, -1] == 1, X[3, -1] == 0, opti.bounded(2, T, 8)])
    opti.subject_to(opti.bounded(-1.4, th, 1.4))
    opti.minimize(T)
    s = np.linspace(0, 1, N + 1)
    opti.set_initial(T, 3.7)
    opti.set_initial(th, 0.8 - 0.9 * s)
    opti.set_initial(X, np.array([1.8 * s ** 2, h * s, s, 0.1 * s * (1 - s)]))
    opti.solver("ipopt", {"print_time": 0}, {"print_level": 0, "sb": "yes", "max_iter": 300})
    s = opti.solve()
    t, tan = np.linspace(0, s.value(T), N + 1), np.tan(s.value(th))
    line = tan[20] + (tan[100] - tan[20]) * (t - t[20]) / (t[100] - t[20])
    for k in range(5, N - 4, 10):
        yield line[k], tan[k]
