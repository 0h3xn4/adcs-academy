# m07.L5 Cascaded loops and allocation: claims table (v8)

Lecture: `L5_cascade_allocation.py`, script: `L5_cascade_allocation.script.md` (73 passages, 34 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**FBS** = K. J. Åström and R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition v3.1.5, 2020. Page numbers are chapter-page.
**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer, 2014. Printed page numbers.
**Lee et al. 2010** = T. Lee, M. Leok and N. H. McClamroch, "Control of Complex Maneuvers for a Quadrotor UAV using Geometric Methods on SE(3)", arXiv:1003.2005, 2010. Pages of the PDF.
**Demirbilek 2022** = B. H. Demirbilek, "QuadSim: A Quadcopter Rotational Dynamics Simulation Framework For Reinforcement Learning Algorithms", arXiv:2202.07021, 2022. Pages of the PDF.
**PX4 Guide, PX4 Parameter Reference** = PX4 documentation, main branch, files `flight_stack/controller_diagrams.md`, `config_mc/pid_tuning_guide_multicopter.md` and `advanced_config/parameter_reference.md`, read on 29 December 2026.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Cascaded loops: each controller sets the reference of the next inner loop. | FBS §1.5, pp. 1-16 to 1-17 |
| chain.1 | Fig. 1.13: the output of an outer controller is the setpoint of the inner loop. | FBS §1.5, pp. 1-16 to 1-17, Fig. 1.13 |
| chain.3 | Drive with loops for current, velocity and position; multicopter with position, velocity, attitude and rate. The wheel electronics are an own remark. | FBS §1.5, pp. 1-16 to 1-17, Fig. 1.13; PX4 Guide, "Controller Diagrams" |
| chain.4 | A finite difference of the attitude amplifies the noise. The number is computed. | M&C §12.2.1.1, p. 440 |
| chain.5 | An inner loop reduces the effect of friction and other disturbances. | FBS §1.5, p. 1-17 |
| chain.6 | Tuning one after another, starting with the inner loop; after a change of the motor only the inner controller is designed again. | FBS §1.5, p. 1-17 |
| chain.7 | Repeats chain.1, chain.5 and chain.6. | FBS §1.5, pp. 1-16 to 1-17 |
| rate.6 | Large loop gain at low frequencies: the closed loop is close to 1. The numbers are computed. | FBS §12.1, pp. 12-3 to 12-4 |
| rate.8 | Repeats rate.6. | FBS §12.1, pp. 12-3 to 12-4 |
| att.1 | With a good inner loop the outer loop sees approximately an integrator. | FBS §1.5, p. 1-17 |
| att.6 | Inner loop 10 rad/s, outer loop 1 rad/s; the approximation may not be valid and must be verified. | FBS §12.6, Example 12.9, pp. 12-27 to 12-28 |
| att.8 | Vector part of the error quaternion with the sign of the scalar part. The factor 2 for the rate command follows from δq_v ≈ δθ/2 (lecture 7.4). | M&C §7.2, p. 291, Eq. (7.12) |
| att.9 | Repeats att.6. | FBS §12.6, pp. 12-27 to 12-28 |
| limits.1 | The commanded velocity and the commanded rate are saturated in PX4. | PX4 Guide, "Controller Diagrams" |
| mixer.1 | Eq. (1): total thrust and three moments from four thrusts. | Lee et al. 2010, §II, p. 2, Eq. (1) |
| mixer.2 | Thrust perpendicular to the plane of the rotors. | Lee et al. 2010, §II, p. 2 |
| mixer.3 | Two pairs of counter-rotating rotors; torque of a rotor about the vertical axis. | Lee et al. 2010, §I and §II, pp. 1–2 |
| mixer.4 | Drag and thrust are proportional to the square of the speed; the torque of a rotor is proportional to its thrust. | Demirbilek 2022, §II, p. 1; Lee et al. 2010, §II, p. 2 |
| mixer.5 | Eq. (1) is a linear map with a 4 × 4 matrix. No entry is shown. | Lee et al. 2010, §II, p. 2, Eq. (1) |
| mixer.8 | Repeats mixer.1 to mixer.5. | Lee et al. 2010, §II, p. 2, Eq. (1) |
| wheels.1 | Distribution matrix with the spin axes as columns; torque and momentum in the body frame. | M&C §4.8.3, p. 153, Eqs. (4.64) and (4.65) |
| wheels.2 | Inverse for three wheels, no unique solution for more than three. | M&C §4.8.3, p. 153 |
| wheels.3 | Pyramid configuration with a preferred axis. The torques of the example are computed. | M&C §4.8.3, pp. 154 and 163 |
| wheels.4 | Pseudoinverse and its property. | M&C §4.8.3, p. 156, Eqs. (4.71) and (4.73) |
| wheels.5 | Minimax distribution; four-wheel pyramid 1.333 and 1.633 (also computed). | M&C §4.8.3, pp. 157 and 163, Table 4.2 |
| wheels.6 | Null space; used to avoid speeds near zero or a resonant frequency. | M&C §4.8.3, pp. 153 and 162 |
| wheels.7 | One failed wheel: 0.816 (also computed). | M&C §4.8.3, p. 163, Table 4.2 |
| wheels.8 | Repeats wheels.4 to wheels.7. | M&C §4.8.3, pp. 153–163 |
| alloc.1 | Mixer saturation: a motor command below zero or above 100 %. | PX4 Guide, "Airmode & Mixer Saturation" |
| alloc.4 | The total thrust acts along the third body axis. | Lee et al. 2010, §II, p. 2 |
| alloc.5 | Yaw is deprioritised: much less control authority, not critical for stable hovering or navigation. | PX4 Parameter Reference, MC_YAW_WEIGHT |
| alloc.7 | Airmode: reduce the torque or increase the thrust; the vehicle can ascend. | PX4 Guide, "Airmode & Mixer Saturation" |
| recap.1 | Repeats chain.1 and chain.5. | FBS §1.5, pp. 1-16 to 1-17 |
| recap.2 | Repeats mixer.5 and wheels.4. | Lee et al. 2010, §II, p. 2, Eq. (1); M&C §4.8.3, p. 156, Eq. (4.71) |

## Computed numbers

- Drone of this lecture (chosen, not the placeholder values of the project): 1.5 kg, 0.015 and 0.027 kg·m², arm 0.22 m, yaw coefficient 0.015 m, 0.2 to 9 N per rotor, lag 25 ms.
- Rate loop: crossover 25 rad/s, corner of the integral term at 2.5 rad/s: phase margin 52.3°, delay margin 36.5 ms, 5 ms cost 7.2°, closed loop 1.08 at 5 rad/s, −3 dB at 41 rad/s. With 50 ms lag: 37.2°.
- Attitude loop with ratio 5, 2, 1: phase margin 82°, 64°, 26°, overshoot 0, 6.5, 45 %; ratio 5: 0.85 s to 2 %. Torque 0.05 N·m: 0.76°, below 0.1° after 1.3 s; without the integral term 1.41°.
- Step of 60°: rate command 277 °/s, torque command 2.13 N·m of 2.16; with 220 °/s 1.69 N·m, 0.85 and 0.87 s to 2 %. Two seconds on the ground with 3° error: 10.3°.
- Hover 3.68 N per rotor; largest torque with constant thrust 2.16 N·m (roll) and 0.21 N·m (yaw).
- Pyramid with 1/√3 along pitch, 20 mN·m per wheel: 32.7, 46.2, 32.7 mN·m; least favourable direction 26.7, after one failure 16.3 mN·m.
- Command 24 N, 0.8, −0.5, 0.1 N·m: largest motor 9.76 N; limited to 9 N: 97, 85, 76, 89 %. With priority the yaw torque is reduced to about one half.
- NOT in the lecture: the closed attitude loop as a formula, its damping ratio, an entry of the mixer matrix or its inverse, the motors that speed up for yaw, the exact factor of the yaw torque.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L5_cascade_allocation.verification.md`.
