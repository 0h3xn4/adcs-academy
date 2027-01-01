"""Module 1 (attitude) against NASA SPICE and Basilisk.  SPOILER WARNING: see core.py."""

import re

import numpy as np

from validation.core import REG, SIMULATION
from validation.tools import bsk_spin, ep, qv, rbk, spice

D2R = np.pi / 180
SP, BK = "NASA SPICE", "Basilisk"


@REG.drill("m01", "g_elem_entry", SP)
def _(p):
    k, ang = p.nums(r"rotation R#\(# deg")
    i, j = p.nums(r"row #, column #")
    return spice().rotate(ang * D2R, int(k))[int(i) - 1, int(j) - 1]


@REG.drill("m01", "g_transform_vector", SP)
def _(p):
    ang, k = p.nums(r"rotated by # deg about axis #")
    return spice().mxv(spice().rotate(ang * D2R, int(k)), p.vec("r_N ="))


@REG.drill("m01", "g_compose", SP)
def _(p):
    a1, t1, a2, t2 = p.nums(r"A_BN = R#\(# deg\), A_CB = R#\(# deg")
    i, j = p.nums(r"row #, column #")
    A = spice().rotmat(spice().rotate(t1 * D2R, int(a1)), t2 * D2R, int(a2))
    return A[int(i) - 1, int(j) - 1]


@REG.drill("m01", "g_principal_angle", BK, accept=True, note="printed matrix has 4 decimals")
def _(p):
    return np.linalg.norm(rbk().C2PRV(p.mat())) / D2R


@REG.drill("m01", "g_principal_axis", BK, accept=True, note="printed matrix has 4 decimals")
def _(p):
    v = rbk().C2PRV(p.mat())
    return v / np.linalg.norm(v)


@REG.drill("m01", "g_euler_pitch", SP, accept=True, note="printed matrix has 4 decimals")
def _(p):
    return spice().m2eul(_proper(p.mat()), 1, 2, 3)[1] / D2R


@REG.drill("m01", "g_euler_yaw", SP, accept=True, note="printed matrix has 4 decimals")
def _(p):
    return spice().m2eul(_proper(p.mat()), 1, 2, 3)[2] / D2R


def _proper(A):
    """SPICE wants a rotation matrix to 1e-4 or better; Basilisk removes the rounding."""
    return rbk().EP2C(rbk().C2EP(A))


@REG.drill("m01", "g_singularity", BK, n=12)
def _(p):
    """The smallest middle angle where the matrix 'body rate from Euler rates' has no inverse."""
    seq = re.search(r"sequence (\d)-(\d)-(\d)", p.text).groups()
    B = getattr(rbk(), "BinvEuler" + "".join(seq))
    th = np.arange(0, 181) * D2R
    det = [abs(np.linalg.det(B(np.array([0.3, t, -0.7])))) for t in th]
    return float(np.flatnonzero(np.array(det) < 1e-12)[0])


@REG.drill("m01", "g_quat_from_axis_angle", BK)
def _(p):
    return qv(rbk().PRV2EP(p.num(r"Rotation of # deg") * D2R * p.vec("e =")))


@REG.drill("m01", "g_quat_product", BK)
def _(p):
    q, r = p.vec("q ="), p.vec(r"\np =")
    return qv(rbk().addEP(ep(r), ep(q)))          # first p, then q: C(q) C(p)


@REG.drill("m01", "g_error_angle", BK, rtol=1e-4)
def _(p):
    a = np.linalg.norm(rbk().EP2PRV(rbk().subEP(ep(p.vec("q     =")), ep(p.vec("q_ref =")))))
    return min(a, 2 * np.pi - a) / D2R


@REG.drill("m01", "g_small_angle", BK, accept=True, note="exact rotation vector against the small-angle form")
def _(p):
    return rbk().EP2PRV(ep(p.vec("dq =")))


@REG.drill("m01", "g_quat_dot", BK, accept=True, note="printed quaternion has 4 decimals")
def _(p):
    return qv(rbk().dEP(ep(p.vec("q =")), p.vec("omega_B =")))


@REG.drill("m01", "g_constant_spin", "Basilisk spacecraft simulation", kind=SIMULATION, n=6, rtol=1e-7)
def _(p):
    rate, k, t = p.nums(r"constant # deg/s about body axis # for # s")
    w = np.zeros(3)
    w[int(k) - 1] = rate * D2R
    s = bsk_spin(np.diag([20.0, 20, 20]), w, t, 0.02, every=50)["sigma"][-1]
    return qv(rbk().MRP2EP(s))


def order_ratio(name, k):
    """Error ratio of a Basilisk integrator when the step is divided by k."""
    integ = "euler" if "Euler" in name else "rk4"
    dt, T = (0.03, 2.4) if integ == "euler" else (0.3, 2.4)

    def final(h, kind=integ):
        return bsk_spin(np.diag([10.0, 20, 25]), [0.4, 0.3, -0.5], T, h, every=int(round(T / h)),
                        integrator=kind)["w"][-1]
    ref = final(0.005, "rk4")
    return np.linalg.norm(final(dt) - ref) / np.linalg.norm(final(dt / k) - ref)


@REG.drill("m01", "g_integrator_order", "Basilisk integrators (Euler, RK4)", kind=SIMULATION, n=10, rtol=0.25,
           note="measured error ratio; the exact power holds for a small step")
def _(p):
    name = "Euler" if "Euler" in p else "RK4"
    return order_ratio(name, int(p.num("step size by #")))


# ---- derivations -------------------------------------------------------------

@REG.deriv("m01.D1", SP)
def _(phi):
    return spice().trace(spice().axisar([2 / 3, -1 / 3, 2 / 3], -phi))       # minus: passive


@REG.deriv("m01.D2", SP)
def _(psi, theta, phi):
    return spice().eul2m(phi, theta, psi, 1, 2, 3)[1, 0]


@REG.deriv("m01.D3", BK)
def _(theta, phi, w1, w2, w3):
    return (rbk().BmatEuler321([0.4, theta, phi]) @ np.array([w1, w2, w3]))[0]


@REG.deriv("m01.D4", BK)
def _(q1, q2, q3, q4):
    return rbk().EP2C([q4, q1, q2, q3])[0, 1]


@REG.deriv("m01.D5", "SymEngine (series) and Basilisk", rtol=1e-12)
def _(dth):
    """Second-order Taylor polynomial of the scalar part: exact derivatives with SymEngine."""
    import symengine as se
    x = se.Symbol("x")
    f = se.cos(x / 2)
    assert abs(float(f.subs(x, dth)) - rbk().PRV2EP([0, 0, dth])[0]) < 1e-14
    return sum(float(se.diff(f, x, k).subs(x, 0)) * dth ** k / [1, 1, 2][k] if k else 1.0 for k in range(3))


@REG.deriv("m01.D6", BK)
def _(q1, q2, q3, q4, w1, w2, w3):
    return rbk().dEP([q4, q1, q2, q3], [w1, w2, w3])[0]
