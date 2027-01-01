"""Module 2 (rigid body) against Basilisk, MuJoCo and others.  SPOILER WARNING: see core.py."""

import functools

import numpy as np

from validation.core import REG, SIMULATION
from validation.tools import bsk_spin, mj_model, mujoco

D2R = np.pi / 180
RE, MU = 6378137.0, 3.986004418e14
BK, BS, MJ = "Basilisk", "Basilisk spacecraft simulation", "MuJoCo"


def joint_inertia(bodies):
    """Inertia about the joint (the origin) that MuJoCo uses for welded bodies on a ball joint.

    bodies: list of (mass, position of the CM, principal moments, axis-angle of the principal frame).
    """
    inner = ""
    for m, r, I, aa in bodies:
        inner += (f'<body><inertial mass="{m}" pos="{r[0]} {r[1]} {r[2]}" diaginertia="{I[0]} {I[1]} {I[2]}" '
                  f'axisangle="{aa[0]} {aa[1]} {aa[2]} {aa[3]}"/></body>')
    m, d = mj_model(f"""<mujoco><compiler angle="radian" balanceinertia="false"/><option gravity="0 0 0"/>
      <worldbody><body><joint type="ball"/><geom size="0.001" mass="0.0000001"/>{inner}</body>
      </worldbody></mujoco>""")
    M = full_mass(m, d)
    return M, d.subtree_com[1].copy()


NOROT = (0, 0, 1, 0)


@REG.drill("m02", "g_parallel_axis", MJ, rtol=1e-6, atol=1e-5)
def _(p):
    m = p.num("mass # kg")
    i, j = p.nums(r"row #, column #")
    M, _c = joint_inertia([(m, p.vec("is at r ="), p.vec("I_cm = diag"), NOROT)])
    return M[int(i) - 1, int(j) - 1]


@REG.drill("m02", "g_composite_cm", MJ, rtol=1e-6, atol=1e-5)
def _(p):
    m1, I1 = p.nums(r"Part 1: # kg, I22 about its own CM = #")
    m2, I2 = p.nums(r"Part 2: # kg, I22 about its own CM = #")
    d = p.num(r"axis 1, # m apart")
    parts = lambda x: [(m1, (x, 0, 0), (I1, I1, I1), NOROT), (m2, (x + d, 0, 0), (I2, I2, I2), NOROT)]  # noqa: E731
    _m, com = joint_inertia(parts(0.0))
    return joint_inertia(parts(-com[0]))[0][1, 1]


@REG.drill("m02", "g_rotate_inertia", MJ, rtol=1e-6, atol=1e-5)
def _(p):
    ang = p.num("rotated by # deg")
    i, j = p.nums(r"row #, column #")
    # the principal frame N of the body is turned by -ang about axis 3, seen from B
    M, _c = joint_inertia([(1.0, (0, 0, 0), p.vec("I_N = diag"), (0, 0, 1, -ang * D2R))])
    return M[int(i) - 1, int(j) - 1]


@REG.drill("m02", "g_principal_moment", MJ)
def _(p):
    a, c, _c, b, d = p.nums(r"I = \[\[#, #, 0\], \[#, #, 0\], \[0, 0, #\]\]")
    m, _d = mj_model(f"""<mujoco><worldbody><body><freejoint/><inertial mass="1" pos="0 0 0"
        fullinertia="{a} {b} {d} {c} 0 0"/></body></worldbody></mujoco>""")
    both = sorted(m.body_inertia[1])
    both.pop(int(np.argmin(np.abs(np.array(both) - d))))
    return both[1] if "larger" in p else both[0]


@REG.drill("m02", "g_triangle", MJ, n=8, rtol=1e-6, note="largest third moment that MuJoCo accepts for a body")
def _(p):
    a, b = p.nums(r"body are # and # kg")

    def accepted(c):
        try:
            mj_model(f"""<mujoco><worldbody><body><freejoint/><inertial mass="1" pos="0 0 0"
                diaginertia="{a} {b} {c!r}"/></body></worldbody></mujoco>""")
            return True
        except ValueError:
            return False
    lo, hi = max(a, b), 4 * (a + b)
    for _k in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if accepted(mid) else (lo, mid)
    return lo


@REG.drill("m02", "g_omega_dot", BS, kind=SIMULATION, rtol=1e-5, atol=1e-6)
def _(p):
    h = p.vec("h =") if "Wheel momentum" in p else None
    s = bsk_spin(np.diag(p.vec("I = diag")), p.vec("omega ="), 1e-6, 1e-6, wheels=h,
                 torque=p.vec("External torque"))
    return s["wdot"][1][int(p.num(r"d\(omega_#\)")) - 1]


@REG.drill("m02", "g_energy", BS, kind=SIMULATION)
def _(p):
    s = bsk_spin(np.diag(p.vec("I = diag")), p.vec("omega ="), 0.01, 0.01)
    return s["T"][1] if "kinetic energy" in p else np.linalg.norm(s["H_N"][1])


def encircled(I, w0):
    """The body axis whose momentum component keeps its sign during the whole flight."""
    t_end = 60 * 2 * np.pi / max(np.linalg.norm(w0), 0.05)
    s = bsk_spin(np.diag(I), w0, t_end, t_end / 30000, every=10)
    keep = [k for k in range(3) if s["w"][:, k].min() * s["w"][:, k].max() > 0]
    assert len(keep) == 1, keep
    return float(keep[0] + 1)


@REG.drill("m02", "g_polhode", BS, kind=SIMULATION, n=10)
def _(p):
    return encircled(p.vec("I = diag"), p.vec("omega ="))


@functools.cache
def growth(I):
    """Spin about each axis with an error of 1e-4: how much does the error grow in 60 turns?"""
    out = []
    for k in range(3):
        w = np.full(3, 1e-4)
        w[k] = 1.0
        s = bsk_spin(np.diag(I), w, 400.0, 0.02, every=20)
        out.append(np.max(np.linalg.norm(np.delete(s["w"], k, axis=1), axis=1)) / 1.4e-4)
    return np.array(out)


@REG.drill("m02", "g_unstable_axis", BS, kind=SIMULATION, n=8, note="a rate error of 1e-4 grows more than 30 times")
def _(p):
    g = growth(tuple(p.vec("moments diag")))
    unstable = np.flatnonzero(g > 30)
    assert len(unstable) == 1, g
    return float(unstable[0] + 1)


@functools.cache
def after_slosh(I):
    """Spin with fuel slosh (damped masses): the axis along the momentum at the end."""
    I = np.array(I)
    w0 = np.array([0.5, 0.5, 0.5])
    m = 0.03 * I.min()
    slosh = [(m, 0.5 * m, 0.7 * m, np.roll([0.0, 0.0, 1.0], s), np.roll([1.0, 0.0, 0.0], s)) for s in range(3)]
    s = bsk_spin(np.diag(I), w0, 8000.0, 0.05, every=400, slosh=slosh)
    w = np.mean(np.abs(s["w"][-20:]), axis=0)
    assert s["T"][-1] < s["T"][0] and abs(np.linalg.norm(s["H_N"][-1]) / np.linalg.norm(s["H_N"][0]) - 1) < 1e-4
    assert np.sort(w)[1] < 0.3 * w.max(), w          # it still coned a little, and less and less
    return float(np.argmax(w) + 1)


@REG.drill("m02", "g_dissipation_axis", "Basilisk simulation with damped slosh masses", kind=SIMULATION, n=5)
def _(p):
    return after_slosh(tuple(p.vec("moments diag")))


def frequency(t, x):
    """Angular frequency of a clean oscillation, from its zero crossings (cubic interpolation)."""
    from scipy.interpolate import CubicSpline
    z = CubicSpline(t, x).roots(extrapolate=False)
    return np.pi * (len(z) - 1) / (z[-1] - z[0])


@REG.drill("m02", "g_spin_frequency", BS, kind=SIMULATION, n=8, rtol=1e-5)
def _(p):
    Om, k = p.nums(r"Steady spin # rad/s about axis #")
    k = int(k) - 1
    w = np.full(3, 1e-6)
    w[k] = Om
    s = bsk_spin(np.diag(p.vec("moments diag")), w, 200.0 / Om, 0.01 / Om, every=5)
    return frequency(s["t"], s["w"][:, (k + 1) % 3])


def cone(It, Ia, w, turns=3):
    """Measured in the simulation: body rate of the transverse rate, inertial rate of b3 about H, angle."""
    from validation.tools import rbk
    w = np.asarray(w, float)
    T = turns * 2 * np.pi / np.linalg.norm(w)
    s = bsk_spin(np.diag([It, It, Ia]), w, T, T / 6000, every=10)
    lam = np.polyfit(s["t"], np.unwrap(np.arctan2(s["w"][:, 1], s["w"][:, 0])), 1)[0]
    h = s["H_N"][-1] / np.linalg.norm(s["H_N"][-1])
    b3 = np.array([rbk().MRP2C(x)[2] for x in s["sigma"]])
    u = np.cross(h, [0.3, 0.5, -0.8])
    u /= np.linalg.norm(u)
    v = np.cross(h, u)
    psi = np.polyfit(s["t"], np.unwrap(np.arctan2(b3 @ v, b3 @ u)), 1)[0]
    return lam, psi, np.degrees(np.mean(np.arctan2(np.linalg.norm(np.cross(b3, h), axis=1), b3 @ h)))


@REG.drill("m02", "g_nutation_rate", BS, kind=SIMULATION, n=8, rtol=1e-6)
def _(p):
    It, Ia, w3 = p.nums(r"It = #, Ia = # kg.*?omega3 = # rad/s")
    return cone(It, Ia, [0.05, 0, w3])[0]


@REG.drill("m02", "g_nutation_period", BS, kind=SIMULATION, n=8, rtol=1e-6)
def _(p):
    It, Ia, w3 = p.nums(r"It = #, Ia = # kg.*?omega3 = # rad/s")
    return 2 * np.pi / abs(cone(It, Ia, [0.05, 0, w3])[0])


@REG.drill("m02", "g_precession_rate", BS, kind=SIMULATION, n=8, rtol=1e-6)
def _(p):
    It, Ia = p.nums(r"It = #, Ia = # kg")
    return cone(It, Ia, p.vec("omega ="))[1]


@REG.drill("m02", "g_nutation_angle", BS, kind=SIMULATION, n=8, rtol=1e-5, atol=1e-5)
def _(p):
    It, Ia = p.nums(r"It = #, Ia = # kg")
    return cone(It, Ia, p.vec("omega ="))[2]


@REG.drill("m02", "g_gyro_stiffness", BS, kind=SIMULATION, n=8, rtol=1e-5,
           note="turn rate of the momentum just after the torque starts")
def _(p):
    Ia, rpm, tau = p.nums(r"Ia = # kg m\^2\) spins at # rpm. A constant torque of # N m")
    dt = 1e-5
    s = bsk_spin(np.diag([0.6 * Ia, 0.6 * Ia, Ia]), [0, 0, rpm * 2 * np.pi / 60], dt, dt, torque=[tau, 0, 0])
    a, b = s["H_N"][0], s["H_N"][-1]
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b)), a @ b)) / dt


@functools.cache
def measured_order(integ):
    """Global order of a Basilisk integrator, from three step sizes."""
    hs = np.array([0.01, 0.005, 0.0025]) if integ == "euler" else np.array([0.15, 0.1, 0.05])

    def final(h, kind=integ):
        return bsk_spin(np.diag([10.0, 20, 25]), [0.4, 0.3, -0.5], 2.4, h, every=int(round(2.4 / h)),
                        integrator=kind)["w"][-1]
    ref = final(0.005, "rk4")
    e = [np.linalg.norm(final(h) - ref) for h in hs]
    return np.polyfit(np.log(hs), np.log(e), 1)[0]


@REG.drill("m02", "g_step_tol", "Basilisk integrators (Euler, RK4)", kind=SIMULATION, n=10, rtol=0.1,
           note="uses the order that we measure in Basilisk, not 1 or 4")
def _(p):
    dt, err, tol = p.nums(r"with dt = # s gives a final error of #.\nWhich dt \(s\) gives an error of #\?")
    return dt * (tol / err) ** (1 / measured_order("euler" if "Euler" in p else "rk4"))


@REG.drill("m02", "g_richardson", "numdifftools (Richardson extrapolation)", rtol=1e-6, atol=1e-12)
def _(p):
    from numdifftools.extrapolation import Richardson
    n, a, b = p.nums(r"order # gives x = # with step dt and x = # with")
    best, _e, _h = Richardson(step_ratio=2.0, step=1, order=int(n), num_terms=1)(np.array([a, b]), np.array([1.0, 0.5]))
    return abs(b - float(np.ravel(best)[-1]))


def gg_torque(alt_km, I, n_B):
    """Basilisk's gravity-gradient effector; n_B: unit vector to the Earth in body axes. Result in N m."""
    from Basilisk.architecture import messaging  # noqa: F401
    from Basilisk.simulation import GravityGradientEffector, spacecraft
    from Basilisk.utilities import SimulationBaseClass, macros, simIncludeGravBody
    from validation.tools import rbk
    sim = SimulationBaseClass.SimBaseClass()
    sim.CreateNewProcess("p").addTask(sim.CreateNewTask("t", macros.sec2nano(0.1)))
    sc = spacecraft.Spacecraft()
    sc.hub.mHub = 500.0
    sc.hub.IHubPntBc_B = np.diag(I).tolist()
    R = RE + alt_km * 1e3
    n_B = np.asarray(n_B, float)
    n_B = n_B / np.linalg.norm(n_B)
    # the nadir direction is -x of N: turn B so that it has the components n_B
    ax = np.cross(n_B, [-1.0, 0, 0])
    ang = np.arctan2(np.linalg.norm(ax), n_B @ [-1.0, 0, 0])
    ax = ax / np.linalg.norm(ax) if np.linalg.norm(ax) > 1e-12 else np.array([0, 0, 1.0])
    C = rbk().PRV2C(-ang * ax)                      # passive
    if np.linalg.norm(C @ [-1.0, 0, 0] - n_B) > 1e-9:
        C = C.T
    sc.hub.r_CN_NInit = [[R], [0.0], [0.0]]
    sc.hub.v_CN_NInit = [[0.0], [np.sqrt(MU / R)], [0.0]]
    sc.hub.sigma_BNInit = [[x] for x in rbk().C2MRP(C)]
    sc.hub.omega_BN_BInit = [[0.0], [0.0], [0.0]]
    grav = simIncludeGravBody.gravBodyFactory()
    earth = grav.createEarth()
    earth.isCentralBody = True
    earth.mu = MU
    grav.addBodiesTo(sc)
    gg = GravityGradientEffector.GravityGradientEffector()
    gg.addPlanetName(earth.planetName)
    sc.addDynamicEffector(gg)
    sim.AddModelToTask("t", sc)
    sim.AddModelToTask("t", gg)
    rec = gg.gravityGradientOutMsg.recorder()
    sim.AddModelToTask("t", rec)
    sim.InitializeSimulation()
    sim.ConfigureStopTime(0)
    sim.ExecuteSimulation()
    return np.array(rec.gravityGradientTorque_B)[0]


@REG.drill("m02", "g_gg_vector", "Basilisk GravityGradientEffector", n=12, accept=True,
           note="printed nadir vector has 3 decimals")
def _(p):
    return gg_torque(p.num("altitude # km"), p.vec("I = diag"), p.vec("n ="))[int(p.num("component #")) - 1] * 1e6


@REG.drill("m02", "g_gg_pitch", "Basilisk GravityGradientEffector", n=12, rtol=1e-6)
def _(p):
    alt, I1, I3, th = p.nums(r"at # km altitude.*?I1 = #, I3 = # kg m\^2\.\nIt is tilted by # deg")
    n = [np.sin(th * D2R), 0, np.cos(th * D2R)]
    return np.linalg.norm(gg_torque(alt, [I1, (I1 + I3) * 0.9, I3], n)) * 1e6


# ---- derivations -------------------------------------------------------------

@REG.deriv("m02.D1", MJ, rtol=1e-9)
def _(m, r, L):
    """MuJoCo computes the inertia of a solid cylinder; the joint sits at one end face."""
    mod, d = mj_model(f"""<mujoco><option gravity="0 0 0"/><worldbody><body><joint type="ball"/>
      <geom type="cylinder" size="{r!r} {L / 2!r}" pos="0 0 {L / 2!r}" mass="{m!r}"/></body></worldbody></mujoco>""")
    return full_mass(mod, d)[0, 0]


def full_mass(m, d):
    """The mass matrix, one column at a time (M v for unit vectors v)."""
    out = np.zeros((m.nv, m.nv))
    for k in range(m.nv):
        v = np.zeros(m.nv)
        v[k] = 1.0
        mujoco().mj_mulM(m, d, out[k], v)
    return out


@REG.deriv("m02.D2", "mpmath (symmetric eigenvalues, 30 digits)", rtol=1e-12)
def _(a, b, c):
    import mpmath as mp
    with mp.workdps(30):
        return float(max(mp.eigsy(mp.matrix([[a, c], [c, b]]), eigvals_only=True)))


def jac(f, x0):
    """Jacobian by automatic differentiation (CasADi)."""
    import casadi as ca
    x = ca.SX.sym("x", len(x0))
    J = ca.Function("J", [x], [ca.jacobian(f(x), x)])
    return np.array(J(x0))


@REG.deriv("m02.D3", "CasADi (automatic differentiation)", rtol=1e-9)
def _(I1, I2, I3, W):
    """Linearised Euler equations at a pure spin about axis 1: w2'' = -k w2."""
    import casadi as ca
    I = ca.DM(np.diag([I1, I2, I3]))
    A = jac(lambda w: ca.solve(I, -ca.cross(w, ca.mtimes(I, w))), [W, 0, 0])
    return -(A @ A)[1, 1]


def _body(rng, **more):
    """A body that can exist (Basilisk checks the triangle inequality)."""
    while True:
        I = rng.uniform(5, 30, 3)
        if I.sum() > 2.05 * I.max():
            break
    out = dict(zip(("I1", "I2", "I3"), I))
    out.update({k: rng.uniform(*lim) for k, lim in more.items()})
    return out


def _axisym(rng, **more):
    It = rng.uniform(5, 30)
    out = {"It": It, "Ia": It * rng.choice([rng.uniform(0.3, 0.8), rng.uniform(1.2, 1.9)])}
    out.update({k: rng.uniform(*lim) for k, lim in more.items()})
    return out


@REG.deriv("m02.D4", BS, kind=SIMULATION, n=8, rtol=1e-5, atol=1e-6, points=lambda rng: _body(
    rng, **{f"w{i}": (-0.5, 0.5) for i in (1, 2, 3)}, **{f"h{i}": (-5, 5) for i in (1, 2, 3)}))
def _(I1, I2, I3, w1, w2, w3, h1, h2, h3):
    return bsk_spin(np.diag([I1, I2, I3]), [w1, w2, w3], 1e-6, 1e-6, wheels=[h1, h2, h3])["wdot"][1][0]


@REG.deriv("m02.D5", BS, kind=SIMULATION, n=6, rtol=1e-6, points=lambda rng: _axisym(rng, w3=(0.3, 3)))
def _(It, Ia, w3):
    return cone(It, Ia, [0.03, 0.01, w3])[0]


@REG.deriv("m02.D6", BS, kind=SIMULATION, n=6, rtol=1e-6, points=lambda rng: _axisym(rng, wt=(0.1, 1), w3=(0.3, 3)))
def _(It, Ia, wt, w3):
    return cone(It, Ia, [wt, 0, w3])[1]


@REG.deriv("m02.D7", "Basilisk GravityGradientEffector", n=6, rtol=1e-6,
           points=lambda rng: dict(zip(("n1", "n2", "n3"), _unit(rng)), **_body(rng), mu=MU,
                                   R=RE + 1e3 * rng.uniform(300, 2000)))
def _(mu, R, I1, I2, I3, n1, n2, n3):
    return gg_torque((R - RE) / 1e3, [I1, I2, I3], [n1, n2, n3])[0]


def _unit(rng):
    n = rng.normal(size=3)
    return n / np.linalg.norm(n)


@REG.deriv("m02.D8", "CasADi (its classic Runge-Kutta step)", rtol=1e-12)
def _(z):
    import casadi as ca
    x, u = ca.SX.sym("x"), ca.SX.sym("u")
    return float(ca.simpleRK(ca.Function("f", [x, u], [u * x]), 1, 4)(1.0, z, 1.0))
