"""The graders' own reference functions against the trusted tools.  SPOILER WARNING: see core.py."""

import numpy as np

from validation.core import REG
from validation.tools import (SECONDS_PER_DAY, arr, cvode, ep, mj_moment, mj_quad, mujoco, ok_kepler, ok_numerical, ok_orbit,
                              ok_rv, orekit, qv, rbk, spice)

AREA = "Graders"
OK, SP, BS, MJ, SU = "Orekit", "NASA SPICE", "Basilisk RigidBodyKinematics", "MuJoCo", "SUNDIALS CVODE"


def check(module, item, title, tool, **kw):
    return REG.check(AREA, module, item, title, tool, **kw)


def quats(n, seed=5):
    q = np.random.default_rng(seed).normal(size=(n, 4))
    return q / np.linalg.norm(q, axis=1, keepdims=True)


@check("m01", "grader-attitude", "Attitude references: quaternion, rotation vector, Euler angles", BS + ", " + SP, atol=1e-12)
def _():
    from graders.m01 import _support as g
    for q in quats(40):
        yield g.ref_A_q(q), rbk().EP2C(ep(q))
        yield g.ref_A_q(g.ref_q_A(g.ref_A_q(q))), spice().q2m(ep(q)).T
        y, p, r = 3 * q[0], 1.5 * q[1], 3 * q[2]
        yield g.ref_A_321(y, p, r), rbk().euler3212C(np.array([y, p, r]))
        yield g.ref_A_rotvec(q[:3]), rbk().PRV2C(q[:3])


@check("m02", "grader-rigid-body", "Rigid-body references: angular acceleration, kinematics, long motion", MJ + ", " + BS + ", " + SU,
       rtol=1e-8, atol=1e-8)
def _():
    from graders.m02 import _support as g
    from validation.tools import mj_model
    rng = np.random.default_rng(3)
    for q in quats(6):
        I, w, tau = g.rand_inertia(rng), rng.normal(size=3), rng.normal(size=3)
        full = " ".join(repr(float(I[i, j])) for i, j in ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)))
        m, d = mj_model('<mujoco><option gravity="0 0 0"/><worldbody><body><joint type="ball"/>'
                        f'<inertial mass="1" pos="0 0 0" fullinertia="{full}"/></body></worldbody></mujoco>')

        def acc(w, tau):
            d.qpos[:], d.qvel[:], d.qfrc_applied[:] = [1, 0, 0, 0], w, tau
            mujoco().mj_forward(m, d)
            return d.qacc.copy()
        yield g.ref_omega_dot(I, w, tau), acc(w, tau)
        yield g.ref_qdot(q, w), qv(rbk().dEP(ep(q), w))
        yield (np.ravel(g.ref_solve(I, q, w, 20.0).y[:, -1]),
               cvode(lambda t, y: np.r_[qv(rbk().dEP(ep(y[:4]), y[4:])), acc(y[4:], 0)], [0, 10, 20], np.r_[q, w], 1e-12, 1e-13)[-1])


@check("m03", "grader-orbits", "Orbit references: elements, propagation, perifocal frame", OK + ", " + SP, rtol=1e-8)
def _():
    from graders.m03 import _support as g
    rng = np.random.default_rng(1)
    for _ in range(25):
        el = g.rand_elements(rng)
        r, v = g.ref_coe2rv(*el)
        R, W = ok_rv(ok_kepler(*el, g.MU))
        yield r, R
        yield v, W
        yield g.ref_A_pn(el[3], el[2], el[4]), spice().eul2m(el[4], el[2], el[3], 3, 1, 3)
        dt = rng.uniform(-3e4, 3e4)
        x = spice().prop2b(g.MU, [*r, *v], dt)
        yield np.concatenate(g.ref_propagate(r, v, dt)), x, 1e-4, 1e-8


@check("m04", "grader-perturbations", "Perturbation references: J2 field, drag, one day of motion", OK, rtol=1e-9)
def _():
    from graders.m04 import _support as g
    from validation.m04 import j2_accel, j2_model, j2_potential, ok_drag
    rng = np.random.default_rng(2)
    o = orekit()
    for y in g.rand_leo_states(12, rng):
        r, v = y[:3], y[3:]
        yield g.ref_aJ2(r), j2_accel(r)
        yield g.ref_a0(r), arr(ok_orbit(r, v, g.MU).getPVCoordinates().getAcceleration())
        yield g.ref_energy(y), -g.MU / 2 / float(ok_orbit(r, v, g.MU).getA()) - j2_potential(r)
        spin = o.Transform(o.epoch, o.AngularCoordinates(o.Rotation.IDENTITY, o.Vector3D(0.0, 0.0, g.OMEGA_E)))
        rel = arr(spin.transformPVCoordinates(o.PVCoordinates(o.Vector3D(*map(float, r)), o.Vector3D(*map(float, v)))).getVelocity())
        s = np.linalg.norm(rel)
        yield g.ref_drag(r, v, 80.0), rel / s * -np.linalg.norm(ok_drag(g.ref_density(np.linalg.norm(r) - g.R_E), s, 80.0))
    sat = ok_numerical(y[:3], y[3:], g.MU, [j2_model(g.MU, g.R_E, g.J2)], tol=1e-9)
    end = arr(sat.propagate(o.epoch.shiftedBy(SECONDS_PER_DAY)).getPVCoordinates().getPosition())
    yield np.asarray(g.ref_propagate(g.ref_rhs, y, [0, SECONDS_PER_DAY]))[-1, :3], end, 0.05, 1e-9


@check("m06", "grader-navigation", "Navigation references: attitude matrix, composition, error", BS, atol=1e-12)
def _():
    from graders.m06 import _support as g
    Q = quats(40, 8)
    for q, p in zip(Q, Q[::-1]):
        yield g.ref_A_q(q), rbk().EP2C(ep(q))
        yield g.ref_A_q(g.ref_compose(q, p)), rbk().EP2C(rbk().addEP(ep(p), ep(q)))
        yield g.ref_dq_rotvec(q[:3]), qv(rbk().PRV2EP(q[:3]))


@check("m08", "grader-flight-dynamics", "Flight-dynamics references: propagation and elements", SP, rtol=1e-8)
def _():
    from graders.m08 import _support as g
    rng = np.random.default_rng(4)
    for _ in range(15):
        r, v = g.circular_state(rng.uniform(6.8e6, 4.2e7), *rng.uniform(0.1, 2.5, 3))
        v = v * rng.uniform(0.9, 1.2)
        dt = rng.uniform(100, 20000)
        yield np.ravel(np.concatenate([np.ravel(x) for x in g.propagate(r, v, dt)])), spice().prop2b(g.MU, [*r, *v], dt), 1e-4, 1e-8


@check("m10", "grader-drone", "Drone references: rotor forces, motion, attitude filter", MJ + ", " + BS, rtol=1e-7, atol=1e-7)
def _():
    from graders.m10 import _support as g
    rng = np.random.default_rng(6)
    for q in quats(8, 9):
        p = g.odd_params(rng)
        m, d = mj_quad(p["m"], np.diag(p["J"]), p["arm"], p["c_tau"], g=p["g"])
        yield g.ref_mixer(p), np.diag([-1.0, 1, 1, 1]) @ mj_moment(m, d)[2:]
        f = rng.uniform(0.5, 3, 4)
        x0 = np.r_[rng.normal(size=6), q, rng.normal(size=3)]

        def rhs(t, x):
            n = x[6:10] / np.linalg.norm(x[6:10])
            d.qpos[:3], d.qpos[3:7], d.qvel[:3], d.qvel[3:], d.ctrl[:] = x[:3], ep(n), x[3:6], x[10:], f
            mujoco().mj_forward(m, d)
            return np.r_[x[3:6], d.qacc[:3], qv(rbk().dEP(ep(x[6:10]), x[10:])), d.qacc[3:]]
        end = cvode(rhs, [0, 0.5, 1.0], x0, 1e-11, 1e-12)[-1]
        ref = np.asarray(g.ref_propagate(x0, f, 1.0, p))
        yield ref[:6], end[:6]
        yield ref[10:], end[10:]
        yield g.ref_A(ref[6:10]), rbk().EP2C(ep(end[6:10] / np.linalg.norm(end[6:10])))
        gy = rng.normal(size=3)                       # the filter far from the gate is pure gyro integration
        yield g.ref_A(g.ref_cf_step(q, gy, np.zeros(3), 0.004, 0.05)), rbk().EP2C(rbk().addEP(ep(q), rbk().PRV2EP(gy * 0.004)))
