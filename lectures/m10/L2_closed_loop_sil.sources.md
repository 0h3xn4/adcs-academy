# m10.L2 Closed-loop software-in-the-loop: claims table (v8)

Lecture: `L2_closed_loop_sil.py`, script: `L2_closed_loop_sil.script.md` (76 passages, 26 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley, J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer, 2014.
**FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition v3.1.5, printed pages (chapter-page).
**NASA Tech Briefs NPO-30689, 2004** = M. Shahabuddin, W. Reinholtz, "Simulation Testing of Embedded Flight Software", NASA Tech Briefs, February 2004, p. 5, NTRS 20110016745.
**Martin & Sarras 2016** = P. Martin, I. Sarras, "A semi-global model-based state observer for the quadrotor using only inertial measurements", arXiv:1510.03249v2.
**NASA, H. Grip, 27 May 2021** = H. Grip, "Surviving an In-Flight Anomaly: What Happened on Ingenuity's Sixth Flight", NASA Science blog, 27 May 2021.
**PX4 Parameter Reference** = PX4 documentation, `advanced_config/parameter_reference.md`; CA_METHOD also in PX4-Autopilot, src/modules/control_allocator/module.yaml (main branch, December 2026).

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Testing embedded flight software by computational simulation in a workstation, in contradistinction to its target CPU, with closed-loop simulation software. | NASA Tech Briefs NPO-30689, 2004 |
| sil.2 | Target CPU: expensive test bed, taking turns, lack of debugging tools. Most of the flight software of this type is amenable to testing on workstations. | NASA Tech Briefs NPO-30689, 2004 |
| sil.3 | The timing of a workstation differs from that of a target CPU in a test bed. The conclusion is the lesson's. | NASA Tech Briefs NPO-30689, 2004 |
| casc.3 | Cascade control: one actuator, two or more sensors; the primary controller manipulates the reference of the secondary controller. | FBS §15.4, p. 15-18 |
| casc.4 | A tight inner loop reduces effects of disturbances and uncertainties and simplifies the design of the outer loop. Design loop by loop, starting with the inner loop. | FBS §15.4, p. 15-19 |
| casc.5 | Outer bandwidth about 1 rad/s, inner loop 10 rad/s (10 times); assumption that the inner loop is fast and the angle can be commanded directly. | FBS Example 12.9, pp. 12-27–12-28 |
| casc.8 | Repeats casc.4. | FBS §15.4, p. 15-19 |
| pos.5 | If a steady state exists, integral action gives zero error; no precise knowledge of process parameters. | FBS §11.1, p. 11-4 |
| pos.7 | Repeats pos.5. | FBS §11.1, p. 11-4 |
| att.1 | F = M v̇ in an inertial frame; the total force is the rotor force plus gravity. | M&C §3.3.1, p. 79 |
| att.2 | The rows of the attitude matrix are the axes of the body frame in the components of the other frame. | M&C §2.4, p. 27 |
| att.4 | Error quaternion (7.2): q ⊗ q_c⁻¹. | M&C §7.2, Eq. (7.2), p. 289 |
| att.5 | The factor sign(δq₄) (7.12) provides the shorter path. | M&C §7.2, Eq. (7.12), p. 291 |
| att.7 | CA_METHOD: pseudo-inverse with output clipping; pseudo-inverse with sequential desaturation. | PX4 Parameter Reference, CA_METHOD |
| att.8 | Yaw is deprioritised: much less control authority, not critical for stable hovering. | PX4 Parameter Reference, MC_YAW_WEIGHT |
| spec.1 | The accelerometer measures the specific acceleration, i.e. all external forces except gravity. | Martin & Sarras 2016, §II, p. 2 |
| spec.4 | Usual assumption: it measures the gravity vector in body coordinates; 'a rather poor dynamic approximation'. | Martin & Sarras 2016, §I, p. 1 |
| spec.5 | Reading (−cu, −cv, −T/m); without rotor drag (c = 0) only −T/m is left. | Martin & Sarras 2016, §II, p. 2 |
| spec.7 | Rotor drag is small, but dominant in the (first two) accelerometer measurements, and it carries the in-plane velocity. | Martin & Sarras 2016, §§I–II, pp. 1–2 |
| filt.2 | Discrete-time quaternion propagation (6.60), (6.61). | M&C §6.2.2, Eqs. (6.60)–(6.61), p. 251 |
| filt.4 | G1 = 1/(s+1), G2 = s/(s+1), sum 1. The drifting signal goes through the high-pass. | FBS §15.4, pp. 15-23–15-24 |
| filt.8 | The Kalman filter requires a model of the complete system dynamics. Heading: computed, 11.9° after 60 s. | FBS §15.4, p. 15-24 |
| time.3 | One image lost, all later images with inaccurate time stamps; roll and pitch excursions of more than 20 degrees. | NASA, H. Grip, 27 May 2021 |
| time.4 | Landed safely about 5 m from the intended place; stability margin named as one reason. | NASA, H. Grip, 27 May 2021 |
| recap.1 | Repeats casc.4. | FBS §15.4, p. 15-19 |
| recap.2 | Repeats spec.5. | Martin & Sarras 2016, §II, p. 2 |

## Computed numbers

- Vehicle of lecture 10.1 (1.6 kg), 4 ms, own gains (not in the lecture). Gyro: noise 0.005 rad/s, bias (0.004, −0.003, 0.0035) rad/s. Accelerometer: 0.15 m/s², bias (0.05, −0.04, 0.03) m/s². Position 5 mm, velocity 2 cm/s.
- Ratio of attitude and position bandwidth 4, 2, 1 (true attitude, no noise): overshoot 23.7, 23.6, 39.9 cm of 2 m; 1/2: growing oscillation.
- Mass ±12 %: ∓24.3 cm without the integral part; with it 21.1 cm at most, below 10 cm after 6.5 s.
- Gyro alone: 17.2° after 60 s, position error above 10 cm only after 133 s. Accelerometer alone: 50° passed at 5.6 s, ground at 7.5 s. Both: 0.79°, heading 11.9° after 60 s.
- Delay from 4 s on: 80 ms 0.72° instead of 0.34°; 150 ms ground after 4.1 s; 100 ms after 42 s (36 s with other noise). Rotors at a limit for 12 ms at the start of the step.
- Nominal: hover 1.6 cm, step within 25 cm after 1.24 s, overshoot 18.5 cm. Monte Carlo ±12 %: 45 of 100 pass, change between 6.2 and 6.3 %; ±5 %: 100 of 100, 8.1 cm.
- Surface and flight with 20°: 3.35, 9.22, 10.44 m/s².
- NOT in the lecture: the gains, the altitude error as a function of the mass (D3), the attitude error as a function of the gyro bias (D4), the exact heading, the behaviour of the estimate during the acceleration, the effect of a larger filter gain.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L2_closed_loop_sil.verification.md`.
