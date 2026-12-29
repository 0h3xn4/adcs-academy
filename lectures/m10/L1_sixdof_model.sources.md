# m10.L1 Quadrotor model with six degrees of freedom: claims table (v8)

Lecture: `L1_sixdof_model.py`, script: `L1_sixdof_model.script.md` (71 passages, 20 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley, J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer, 2014.
**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013.
**Faessler et al. 2018** = M. Faessler, A. Franchi, D. Scaramuzza, "Differential Flatness of Quadrotor Dynamics Subject to Rotor Drag for Accurate Tracking of High-Speed Trajectories", arXiv:1712.02402v3.
**PX4 airframe 4001_quad_x** = PX4-Autopilot, ROMFS/px4fmu_common/init.d/airframes/4001_quad_x (main branch, December 2026).
**Gundy-Burlet 2013** = K. Gundy-Burlet, "Validation and Verification of LADEE Models and Software", AIAA 2013, NTRS 20130011682.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| frames.3 | Roll about the axis closest to the direction of motion, yaw about the one closest to gravity, pitch about the third. Forward, right, down is the definition of the lesson. | M&C §2.9.6, p. 55 |
| frames.5 | World frame with z up, gravity −g z_W, thrust +c z_B. Forward, left, up in robotics programs: ROS REP 103, as in the lesson. | Faessler et al. 2018, §§II–III, p. 2 |
| frames.6 | The reader consulting any source should be careful to understand its conventions. | M&C §2.9.6, p. 55 |
| state.2 | The attitude rate belonging to A_GF is ω^{GF}_G: body relative to world, in body components. | M&C §3.2, p. 71 |
| trans.2 | F = M v̇ holds in an inertial frame. | M&C §3.3.1, p. 79 |
| trans.3 | Centripetal and Coriolis terms of a rotating frame (3.15). The size is computed. | M&C §3.1.3, Eq. (3.15), p. 70 |
| trans.4 | Gravity and collective thrust along the body axis z_B; here with the opposite sign of the third axis. | Faessler et al. 2018, Eq. (2), p. 2 |
| rot.1 | The inertia tensor is expressed in the body frame, because it is constant in that frame. | M&C §3.3.2, pp. 80–81 |
| rot.2 | Euler's rotational equation (3.81). | M&C §3.3.2, Eq. (3.81), p. 84 |
| rot.5 | Quaternion kinematics (3.18). | M&C §3.2.1, Eq. (3.18), p. 71 |
| rot.6 | Euler's equation and a kinematic equation describe the motion of a rigid body completely (rotation). | M&C §3.3.2, p. 84 |
| couple.6 | A more general model contains rotor drag (D, A, B) and gyroscopic torques of the propellers. | Faessler et al. 2018, Eqs. (2) and (4), p. 2 |
| rotor.1 | CA_ROTOR0 (+1, +1), CA_ROTOR1 (−1, −1), CA_ROTOR2 (+1, −1), CA_ROTOR3 (−1, +1), x forward, y right. PX4 counts from 0 here. | PX4 airframe 4001_quad_x |
| rotor.2 | Rotors 2 and 3 (counted from 0) have KM = −0.05, the others the default with the opposite sign. | PX4 airframe 4001_quad_x |
| integ.2 | Runge-Kutta method (8-6), weights 1, 2, 2, 1. | Vallado §8.5, Eq. (8-6), p. 529 |
| integ.4 | Fourth-order global error. | Vallado §8.5, p. 529 |
| verif.1 | Verification: how well the model reflects the governing equations. Validation: how well it reflects reality. | Gundy-Burlet 2013, §III, p. 3 |
| verif.4 | Without torque, the angular momentum in the inertial frame (3.58) and the rotational energy are constant. | M&C §3.3.1–3.3.2, pp. 79–84 |
| verif.5 | Fourth-order global error. The errors are computed. | Vallado §8.5, p. 529 |
| recap.1 | Repeats rot.6 and trans.7. | M&C §3.3.2, p. 84 |

## Computed numbers

- Vehicle (chosen): 1.6 kg, arm 0.20 m (0.141 m in each axis), reaction torque 0.016 m · f, J = diag(0.014, 0.016, 0.026) kg m².
- Coriolis acceleration at 15 m/s: 2.19 mm/s² = g/4480.
- Rotation about the intermediate axis: 8 rad/s, 0.2 rad/s in the other axes; two reversals of the pitch rate in 10 s; angular momentum constant to 1e-9 with 4 ms.
- Without control, thrust = weight, 2° of roll: 0.17, 1.54, 4.28 m after 1, 3, 5 s; 7.5 cm lower after 5 s.
- Manoeuvre of 2 s with unequal thrusts: position error 13.7 µm (Runge-Kutta) and 14.6 cm (Euler) with 20 ms; factors 15.6 to 15.9 and 1.99 for each halving. Magnitude of q after 30 s without normalisation (10 ms): 1.9e-8.
- Inserted errors: table of verif.8 from own runs. Difference to the independent model after 2 s: 15.1 m (thrust transformation), 6.2 m (gyroscopic term), 6.9 m (order of the product), 5 cm (rate with first order), 14.3 cm (sign of the reaction torque).
- NOT in the lecture: the direction of the thrust transformation, the rows of the mixer matrix (D1), the relation between inclination and acceleration at constant altitude (D2), reasons for a simulator that falls upwards, the sign of the potential energy.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L1_sixdof_model.verification.md`.
