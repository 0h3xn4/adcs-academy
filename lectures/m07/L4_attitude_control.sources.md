# m07.L4 Attitude control: claims table (v8)

Lecture: `L4_attitude_control.py`, script: `L4_attitude_control.script.md` (73 passages, 34 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer, 2014. Printed page numbers.
**Su and Zhang 2022** = H. Su and D. Zhang, "Attitude Control of Rigid Bodies: A Survey of Representations, Topological Obstructions, and Stabilization Techniques", arXiv:2206.15077, 2022. Pages of the PDF.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Regulation: fixed attitude, rate to zero. | M&C §7.2, p. 289 |
| open.2 | Large manoeuvres are nonlinear and the actuators limited. | M&C §7.1, p. 287 |
| error.1 | Kinematic equation and Euler's equation. | M&C §7.2, p. 289, Eq. (7.1) |
| error.3 | δq = q ⊗ q_c⁻¹, scalar part last. | M&C §7.2, p. 289, Eq. (7.2) |
| error.4 | Quaternion of a rotation: e sin(φ/2) and cos(φ/2). | M&C §2.9.3, p. 45, Eq. (2.124) |
| error.6 | Small rotation: vector part δθ/2. | M&C §6.2.1.1, p. 241, Eq. (6.16) |
| error.7 | Repeats error.3 and error.4. | M&C §7.2, p. 289, Eq. (7.2); M&C §2.9.3, p. 45, Eq. (2.124) |
| law.1 | L = −k_p δq_{1:3} − k_d ω with positive gains. | M&C §7.2, p. 290, Eq. (7.7) |
| law.8 | Repeats law.1. | M&C §7.2, p. 290, Eq. (7.7) |
| stab.2 | Lyapunov's direct method with a candidate function. | M&C §7.2, p. 290 |
| stab.3 | V = ¼ ωᵀJω + ½ k_p δqᵀδq (vector part) + ½ k_p (1 − δq₄)². | M&C §7.2, p. 290, Eq. (7.9) |
| stab.4 | The derivative is never positive. The expression itself isn't shown, because it is an exercise. | M&C §7.2, p. 290, Eqs. (7.10) and (7.11) |
| stab.5 | LaSalle's theorem gives asymptotic stability. | M&C §7.2, pp. 290–291 |
| stab.8 | Repeats stab.3 to stab.5. | M&C §7.2, pp. 290–291 |
| unwind.1 | q and −q are the same attitude. | M&C §7.6, p. 313 |
| unwind.2 | Equilibria at δq₄ = ±1, one is unstable. | M&C §7.6, p. 313 |
| unwind.3 | The shorter path isn't guaranteed; unwinding is an unnecessary full rotation. | M&C §7.2, p. 291; Su and Zhang 2022, §I, p. 1 |
| unwind.6 | Law with the sign of δq₄ for the shorter path. | M&C §7.2, p. 291, Eq. (7.12) |
| unwind.8 | Repeats unwind.1 and unwind.6. | M&C §7.2, p. 291, Eq. (7.12); M&C §7.6, p. 313 |
| hyst.1 | Discontinuity at 180° and chattering with noise. | M&C §7.6, pp. 313–314 |
| hyst.3 | Noise signals of any size can keep the system near the discontinuity. | M&C §7.6, p. 314 |
| hyst.4 | No continuous (time-invariant) state feedback stabilises one attitude globally, because the set of rotations is compact. | Su and Zhang 2022, §I, p. 2 |
| hyst.5 | Control law with a memory variable h and hysteresis width δ. | M&C §7.6, p. 315, Eq. (7.66) |
| hyst.7 | δ = 0: discontinuous law; δ ≥ 1: unwinding; compromise between path and noise. The angles are computed. | M&C §7.6, p. 315 |
| hyst.9 | Repeats hyst.1, hyst.3 and hyst.7. | M&C §7.6, pp. 313–315 |
| gyro.1 | Term ω × (Jω) in Euler's equation. | M&C §7.2, p. 289, Eq. (7.1) |
| gyro.3 | The gyroscopic term does not appear in the derivative of V for a scalar gain k_p. The deviation is computed. | M&C §7.2, p. 290 |
| gyro.4 | Compensation of the gyroscopic torque (problem 7.1 of the book uses such a law). The proof for gains proportional to J was done for this lecture and checked numerically. | M&C Problem 7.1, p. 337 |
| gyro.6 | With wheels, the momentum of the wheels is part of the cross product. | M&C §7.2, p. 291, Eqs. (7.15) and (7.16) |
| gyro.7 | Repeats gyro.1, gyro.3 and gyro.4. | M&C §7.2, pp. 289–291; M&C Problem 7.1, p. 337 |
| limit.8 | Open-loop manoeuvres are sensitive to model errors; tracking of a reference with feedback. | M&C §7.1, pp. 287–288 |
| recap.1 | Repeats error.3, law.1 and stab.5. | M&C §7.2, pp. 289–291 |
| recap.2 | Repeats unwind.6 and hyst.5. | M&C §7.2, p. 291; M&C §7.6, pp. 313–315 |
| recap.3 | Repeats gyro.3. | M&C §7.2, p. 290 |

## Computed numbers

- Satellite of lectures 7.1 to 7.3: 24, 30, 12 kg·m², limit 20 mN·m, natural frequency 0.05 rad/s, damping ratio 0.8, axis (1, 1, 1), step 0.1 s (chosen).
- 10°: below 0.1° after 127 s, 10 mN·m. 150° without a limit: 112 mN·m, 2.7 °/s, deviation from the shortest path 11.3°; with compensation below 0.1° (184 s), with inertias wrong by +5, −5, +5 %: 2.5°.
- Unwinding from 350°: 327 s, torque impulse × 22.
- Start at 180° with noise 0.01 per quaternion element (seed 0, no torque limit): 30 changes of the sign in the first 7.5 s, none with δ = 0.1 (other seeds: 44 and 32).
- δ = 0.1: longest turn 191°, shortest avoided path 169°.
- Gyroscopic torque about the diagonal: 9 µN·m at the orbital rate, 2.3 mN·m at 1 °/s, 21 mN·m at 3 °/s.
- 150° with a limit of 20 mN·m for the length of the torque: overshoot 1.7° (0.05 rad/s) and 48.6° (0.1 rad/s). Rate limit 0.5 °/s: largest torque 16 mN·m, overshoot 0.4°, 406 s to 0.1°, momentum of the pitch axis 0.16 instead of 0.79 N·m·s.
- NOT in the lecture: relation of the gains to frequency and damping, derivative of V, any gain as a number, torque for a given quaternion, update of h for given numbers, effect of a limit per axis on the path of a turn.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L4_attitude_control.verification.md`.
