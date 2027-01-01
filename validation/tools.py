"""The reference tools, loaded at their first use, and thin helpers around them.

The helpers only translate conventions (frames, units, scalar first or last).
The numbers come from the tools.
"""

from __future__ import annotations

import functools
import os
import subprocess

import numpy as np

SECONDS_PER_DAY = 86400.0
ASEC = np.pi / 180 / 3600


# --------------------------------------------------------------------------- NASA SPICE
@functools.cache
def spice():
    import spiceypy
    return spiceypy


# --------------------------------------------------------------------------- Basilisk
@functools.cache
def rbk():
    """Basilisk's RigidBodyKinematics: DCM [BN] as in the course, Euler parameters scalar first."""
    from Basilisk.utilities import RigidBodyKinematics
    return RigidBodyKinematics


def ep(q):
    """Course quaternion (scalar last) -> Basilisk Euler parameters (scalar first)."""
    return np.r_[q[3], q[:3]]


def qv(b):
    """Basilisk Euler parameters -> course quaternion."""
    return np.r_[b[1:4], b[0]]


def bsk_spin(I, omega0, t_end, dt=0.01, *, q0=(0, 0, 0, 1), torque=None, wheels=None, slosh=None,
             every=1, integrator="rk4"):
    """Fly a rigid spacecraft in Basilisk (no gravity). Returns a dict of numpy logs.

    wheels: momentum (3,) of three body-fixed rotors, N m s. torque: constant in B, N m.
    slosh: list of (mass, k, c, position, direction) of spring-mass-damper particles.
    """
    from Basilisk.architecture import messaging
    from Basilisk.simulation import (extForceTorque, linearSpringMassDamper,
                                     reactionWheelStateEffector, spacecraft, svIntegrators)
    from Basilisk.utilities import SimulationBaseClass, macros
    sim = SimulationBaseClass.SimBaseClass()
    proc = sim.CreateNewProcess("p")
    proc.addTask(sim.CreateNewTask("t", macros.sec2nano(dt)))
    sc = spacecraft.Spacecraft()
    sc.ModelTag = "sc"
    I = np.asarray(I, float)
    sc.hub.mHub = 100.0
    sc.hub.r_BcB_B = [[0.0], [0.0], [0.0]]
    sc.hub.IHubPntBc_B = I.tolist()
    sc.hub.r_CN_NInit = [[0.0], [0.0], [0.0]]
    sc.hub.v_CN_NInit = [[0.0], [0.0], [0.0]]
    sc.hub.sigma_BNInit = [[x] for x in rbk().EP2MRP(ep(np.asarray(q0, float)))]
    sc.hub.omega_BN_BInit = [[float(x)] for x in omega0]
    keep = []
    if integrator == "euler":
        keep.append(svIntegrators.svIntegratorEuler(sc))
        sc.setIntegrator(keep[-1])
    if wheels is not None and np.any(wheels):
        eff = reactionWheelStateEffector.ReactionWheelStateEffector()
        Js = 1e-7
        for k in range(3):
            from Basilisk.simulation import RWConfigPayload
            rw = RWConfigPayload.RWConfigPayload()
            rw.rWB_B = [[0.0], [0.0], [0.0]]
            rw.gsHat_B = [[float(i == k)] for i in range(3)]
            rw.w2Hat0_B = [[float(i == (k + 1) % 3)] for i in range(3)]
            rw.w3Hat0_B = [[float(i == (k + 2) % 3)] for i in range(3)]
            rw.mass = 1e-6
            rw.Js, rw.Jt, rw.Jg = Js, Js, Js
            rw.Omega = float(wheels[k]) / Js
            rw.RWModel = reactionWheelStateEffector.BalancedWheels
            rw.u_max, rw.Omega_max, rw.fCoulomb, rw.fStatic, rw.cViscous = -1, -1, 0, 0, 0
            eff.addReactionWheel(rw)
        sc.addStateEffector(eff)
        sim.AddModelToTask("t", eff, 5)
        keep.append(eff)
    for m, k, c, pos, direction in slosh or ():
        p = linearSpringMassDamper.LinearSpringMassDamper()
        p.k, p.c, p.massInit, p.rhoInit, p.rhoDotInit = k, c, m, 0.0, 0.0
        p.r_PB_B = [[float(x)] for x in pos]
        p.pHat_B = [[float(x)] for x in direction]
        sc.addStateEffector(p)
        sim.AddModelToTask("t", p, 5)
        keep.append(p)
    if torque is not None and np.any(torque):
        ext = extForceTorque.ExtForceTorque()
        ext.extTorquePntB_B = [[float(x)] for x in torque]
        sc.addDynamicEffector(ext)
        sim.AddModelToTask("t", ext, 6)
        keep.append(ext)
    sim.AddModelToTask("t", sc, 1)
    rec = sc.scStateOutMsg.recorder(macros.sec2nano(dt * every))
    log = sc.logger(["totRotEnergy", "totRotAngMomPntC_N"], macros.sec2nano(dt * every))
    sim.AddModelToTask("t", rec)
    sim.AddModelToTask("t", log)
    sim.InitializeSimulation()
    sim.ConfigureStopTime(macros.sec2nano(t_end))
    sim.ExecuteSimulation()
    return {"t": np.array(rec.times()) * 1e-9, "sigma": np.array(rec.sigma_BN),
            "w": np.array(rec.omega_BN_B), "wdot": np.array(rec.omegaDot_BN_B),
            "T": np.array(log.totRotEnergy), "H_N": np.array(log.totRotAngMomPntC_N)}


# --------------------------------------------------------------------------- Orekit
@functools.cache
def orekit():
    """Start the Java machine with Orekit and return a namespace of its classes."""
    for k in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS"):
        os.environ.pop(k, None)
    import orekit_jpype
    import jpype
    orekit_jpype.initVM()
    import types
    ns = types.SimpleNamespace()
    names = """
    org.orekit.time.AbsoluteDate org.orekit.time.TimeScalesFactory
    org.orekit.frames.FramesFactory org.orekit.frames.Frame org.orekit.frames.Transform
    org.orekit.frames.LOFType org.orekit.frames.TopocentricFrame org.orekit.frames.TransformProvider
    org.orekit.orbits.KeplerianOrbit org.orekit.orbits.CartesianOrbit org.orekit.orbits.CircularOrbit
    org.orekit.orbits.PositionAngleType org.orekit.orbits.KeplerianAnomalyUtility
    org.orekit.orbits.OrbitType
    org.orekit.utils.PVCoordinates org.orekit.utils.TimeStampedPVCoordinates org.orekit.utils.Constants
    org.orekit.utils.AngularCoordinates
    org.orekit.propagation.SpacecraftState org.orekit.propagation.PropagationType
    org.orekit.propagation.analytical.KeplerianPropagator
    org.orekit.propagation.analytical.tle.TLE org.orekit.propagation.analytical.tle.TLEPropagator
    org.orekit.propagation.numerical.NumericalPropagator
    org.orekit.propagation.semianalytical.dsst.DSSTPropagator
    org.orekit.propagation.semianalytical.dsst.forces.DSSTZonal
    org.orekit.forces.gravity.J2OnlyPerturbation org.orekit.forces.gravity.NewtonianAttraction
    org.orekit.forces.gravity.HolmesFeatherstoneAttractionModel
    org.orekit.forces.gravity.potential.GravityFieldFactory org.orekit.forces.gravity.potential.TideSystem
    org.orekit.forces.drag.DragForce org.orekit.forces.drag.IsotropicDrag
    org.orekit.forces.maneuvers.ImpulseManeuver
    org.orekit.models.earth.atmosphere.SimpleExponentialAtmosphere
    org.orekit.bodies.OneAxisEllipsoid org.orekit.bodies.GeodeticPoint
    org.orekit.attitudes.FrameAlignedProvider
    org.orekit.estimation.iod.IodLambert org.orekit.estimation.iod.IodGibbs
    org.orekit.estimation.iod.IodHerrickGibbs org.orekit.estimation.iod.IodGauss
    org.hipparchus.geometry.euclidean.threed.Vector3D org.hipparchus.geometry.euclidean.threed.Rotation
    org.hipparchus.ode.nonstiff.DormandPrince853Integrator
    """.split()
    for n in names:
        setattr(ns, n.rsplit(".", 1)[1], jpype.JClass(n))
    ns.jpype = jpype
    ns.epoch = ns.AbsoluteDate(2026, 3, 20, 0, 0, 0.0, ns.TimeScalesFactory.getTT())
    ns.inertial = ns.FramesFactory.getGCRF()
    return ns


def V(x):
    return orekit().Vector3D(float(x[0]), float(x[1]), float(x[2]))


def arr(v):
    return np.array([v.getX(), v.getY(), v.getZ()])


def ok_orbit(r, v, mu, t=0.0):
    o = orekit()
    return o.CartesianOrbit(o.PVCoordinates(V(r), V(v)), o.inertial, o.epoch.shiftedBy(float(t)),
                            float(mu))


def ok_kepler(a, e, i, raan, argp, anomaly, mu, kind="TRUE"):
    o = orekit()
    return o.KeplerianOrbit(float(a), float(e), float(i), float(argp), float(raan), float(anomaly),
                            getattr(o.PositionAngleType, kind), o.inertial, o.epoch, float(mu))


def ok_rv(orbit, dt=0.0):
    """Position and velocity of an Orekit orbit after dt seconds of two-body motion."""
    p = orbit.shiftedBy(float(dt)).getPVCoordinates() if dt else orbit.getPVCoordinates()
    return arr(p.getPosition()), arr(p.getVelocity())


def ok_zonal(mu, ae, zonals, normalized=False):
    """A gravity field with the given zonal terms {2: J2, 3: J3} (the usual unnormalised numbers)."""
    o = orekit()
    n = max(zonals)
    C = [[0.0] * (k + 1) for k in range(n + 1)]
    S = [[0.0] * (k + 1) for k in range(n + 1)]
    C[0][0] = 1.0
    for d, J in zonals.items():
        C[d][0] = -float(J) / (np.sqrt(2 * d + 1) if normalized else 1.0)
    if normalized:
        return o.GravityFieldFactory.getNormalizedProvider(float(ae), float(mu), o.TideSystem.UNKNOWN, C, S)
    return o.GravityFieldFactory.getUnnormalizedProvider(float(ae), float(mu),
                                                         o.TideSystem.UNKNOWN, C, S)


def ok_numerical(r, v, mu, forces=(), tol=1e-7, mass=1000.0, central=True):
    o = orekit()
    orb = ok_orbit(r, v, mu)
    integ = o.DormandPrince853Integrator(1e-6, 600.0, tol, 1e-13)
    integ.setInitialStepSize(1.0)
    p = o.NumericalPropagator(integ)
    p.setOrbitType(o.OrbitType.CARTESIAN)
    p.setMu(float(mu))
    for f in forces:
        p.addForceModel(f)
    p.setInitialState(o.SpacecraftState(orb).withMass(float(mass)))
    return p


def ok_mean_rates(a, e, i, mu, ae, zonals, argp=1.0, scale=1e-4, span=None):
    """Secular rates of the mean elements (rad/s) from Orekit's DSST theory, first order.

    The zonal terms are scaled down and the rates scaled up again. That removes the
    terms of second order, which the course (like the textbooks) neglects.
    """
    o = orekit()
    field = ok_zonal(mu, ae, {k: x * scale for k, x in zonals.items()})
    orb = o.OrbitType.EQUINOCTIAL.convertType(ok_kepler(a, e, i, 0.3, argp, 0.1, mu, "MEAN"))
    integ = o.DormandPrince853Integrator(1.0, 1e7, 1e-10, 1e-14)
    p = o.DSSTPropagator(integ, o.PropagationType.MEAN)
    p.addForceModel(o.DSSTZonal(field))
    p.setInitialState(o.SpacecraftState(orb), o.PropagationType.MEAN)
    T = span or 20 * 86400.0
    s = o.OrbitType.KEPLERIAN.convertType(p.propagate(o.epoch.shiftedBy(T)).getOrbit())
    wrap = lambda x: (x + np.pi) % (2 * np.pi) - np.pi  # noqa: E731
    return (wrap(s.getRightAscensionOfAscendingNode() - 0.3) / T / scale,
            wrap(s.getPerigeeArgument() - argp) / T / scale, s.getE(), s.getA(), s.getI())


@functools.cache
def ok_utc():
    """Give Orekit the leap seconds since 1999 (IERS Bulletin C); it then needs no data files."""
    o = orekit()
    J = o.jpype
    model, date = J.JClass("org.orekit.time.OffsetModel"), J.JClass("org.orekit.time.DateComponents")
    steps = J.JClass("java.util.ArrayList")()
    for y, m, s in ((1999, 1, 32), (2006, 1, 33), (2009, 1, 34), (2012, 7, 35), (2015, 7, 36), (2017, 1, 37)):
        steps.add(model(date(y, m, 1), s))
    o.TimeScalesFactory.addUTCTAIOffsetsLoader(
        J.JProxy("org.orekit.time.UTCTAIOffsetsLoader", dict={"loadOffsets": lambda: steps}))
    return o.TimeScalesFactory.getUTC()


def ok_tle(line1, line2):
    """Orekit's own SGP4/SDP4: a function t -> (r km, v km/s) in TEME, and the epoch as a Julian date."""
    o = orekit()
    tle = o.TLE(line1, line2, ok_utc())
    p = o.TLEPropagator.selectExtrapolator(tle, o.inertial)

    def at(t):
        pv = p.getPVCoordinates(tle.getDate().shiftedBy(float(t)))
        return arr(pv.getPosition()) / 1e3, arr(pv.getVelocity()) / 1e3
    yy, day = int(line1[18:20]), float(line1[20:32])
    import erfa
    a, b = erfa.cal2jd(yy + (1900 if yy >= 57 else 2000), 1, 1)
    return at, (a + b + int(day) - 1, day - int(day))


# --------------------------------------------------------------------------- MuJoCo
@functools.cache
def mujoco():
    import mujoco as mj
    return mj


def mj_model(xml):
    mj = mujoco()
    m = mj.MjModel.from_xml_string(xml)
    d = mj.MjData(m)
    mj.mj_forward(m, d)
    return m, d


def mj_quad(mass, J, arm, k, g=9.81):
    """A quadrotor X in MuJoCo, world NED (z down), body FRD, rotors numbered as in the course."""
    a = arm / np.sqrt(2)
    rot = [(a, a, 1), (-a, -a, 1), (a, -a, -1), (-a, a, -1)]
    sites = "".join(f'<site name="r{i}" pos="{x} {y} 0"/>' for i, (x, y, _) in enumerate(rot, 1))
    acts = "".join(f'<general name="r{i}" site="r{i}" gear="0 0 -1 0 0 {s * k}"/>'
                   for i, (_, _, s) in enumerate(rot, 1))
    return mj_model(f"""<mujoco><option gravity="0 0 {g}"/><worldbody><body name="q">
      <freejoint/><inertial pos="0 0 0" mass="{mass}" diaginertia="{J[0]} {J[1]} {J[2]}"/>
      <site name="imu"/>{sites}</body></worldbody><actuator>{acts}</actuator>
      <sensor><accelerometer site="imu"/></sensor></mujoco>""")


def mj_moment(m, d):
    """The actuator matrix: generalised force = M @ rotor thrusts (6 x 4, world and body axes)."""
    mj = mujoco()
    out = np.zeros((m.nv, m.nu))
    for i in range(m.nu):
        d.ctrl[:] = 0
        d.ctrl[i] = 1.0
        mj.mj_forward(m, d)
        out[:, i] = d.qfrc_actuator
    d.ctrl[:] = 0
    return out


# --------------------------------------------------------------------------- R
@functools.cache
def r_eval(expr: str) -> tuple:
    """Numbers printed by one R expression."""
    out = subprocess.run(["Rscript", "--vanilla", "-e", f"cat(format({expr}, digits=17), sep='\\n')"],
                         capture_output=True, text=True, check=True).stdout
    return tuple(float(x) for x in out.split())


# --------------------------------------------------------------------------- SUNDIALS
def cvode(f, t, y0, rtol=1e-11, atol=1e-12):
    """Integrate y' = f(t, y) with SUNDIALS CVODE. Returns the states at the times t."""
    from sksundae.cvode import CVODE

    def rhs(tt, y, yp):
        yp[:] = f(tt, y)
    sol = CVODE(rhs, rtol=rtol, atol=atol, max_num_steps=100000).solve(np.asarray(t, float),
                                                                      np.asarray(y0, float))
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y


def versions():
    from importlib.metadata import version
    pk = {"Basilisk": "bsk", "Orekit": "orekit-jpype", "SPICE (SpiceyPy)": "spiceypy",
          "ERFA (pyerfa)": "pyerfa", "Astropy": "astropy", "PROJ (pyproj)": "pyproj",
          "sgp4": "sgp4", "python-control": "control", "SLICOT (slycot)": "slycot",
          "FilterPy": "filterpy", "Stone Soup": "stonesoup", "AHRS": "ahrs",
          "AllanTools": "allantools", "MuJoCo": "mujoco", "CasADi with IPOPT": "casadi",
          "CVXPY": "cvxpy", "Clarabel": "clarabel", "ECOS": "ecos", "SUNDIALS (scikit-sundae)": "scikit-sundae",
          "statsmodels": "statsmodels", "uncertainties": "uncertainties", "mpmath": "mpmath",
          "SymEngine": "symengine", "lamberthub": "lamberthub", "numdifftools": "numdifftools",
          "FSRS": "fsrs", "crcmod-plus": "crcmod-plus", "ussa1976": "ussa1976",
          "SciPy": "scipy", "NumPy": "numpy"}
    out = {k: version(v) for k, v in pk.items()}
    try:
        out["CSPICE"] = spice().tkvrsn("TOOLKIT")
        out["R"] = subprocess.run(["Rscript", "--version"], capture_output=True, text=True).stdout.split()[3]
    except Exception:  # noqa: BLE001
        pass
    return out
