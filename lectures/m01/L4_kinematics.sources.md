# m01.L4 Attitude kinematics and integration: claims table (v8)

Lecture: `L4_kinematics.py`, script: `L4_kinematics.script.md` (60 passages, 34 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**Solà 2017** = J. Solà, *Quaternion kinematics for the error-state Kalman filter*, arXiv:1711.02508.
**Blaha & Gilmore 1973** = R. J. Blaha, J. P. Gilmore, *Strapdown System Performance Optimization Test Evaluations (SPOT)*,
Vol. I, MIT Draper Laboratory R-743 / NASA CR-135484, 1973.
Pages are printed page numbers.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Kinematics describes the motion without its causes. | M&C Ch. 3, p. 67 |
| open.2 | The filter propagates the quaternion with the estimated rate. | M&C §6.2.2, p. 251 |
| rate.1 | Definition of the angular velocity as a limit of a small rotation vector; rad/s. | M&C §3.1.1, pp. 68–69, Eq. (3.4) |
| rate.2 | ω_FG = −ω_GF (p. 69); the attitude rate that belongs to A_GF is given in G (p. 71). | M&C §3.1.1, p. 69, Eq. (3.8); §3.2, p. 71 |
| rate.3 | Gyros are almost always strapdown; rate gyros and rate-integrating gyros. | M&C §4.7, p. 140 |
| rate.4 | ω = ω_true + β + η_v; general model with scale factors and misalignments. | M&C §4.7.1, pp. 143–144, Eqs. (4.31) and (4.34) |
| rate.5 | Addition of the angular velocities of successive frames. | M&C §3.1.2, p. 70, Eq. (3.12) |
| rate.7 | Summary of the section. | M&C §3.1.1, pp. 68–69 |
| mat.1 | A(t + Δt) = δA A(t). | M&C §3.1.1, p. 68, Eqs. (3.1)–(3.2) |
| mat.2 | δA ≈ I − [Δφ×], the rotation vector is given in the body frame. | M&C §2.10, p. 59, Eq. (2.180); §3.1.1, p. 68, Eq. (3.2) |
| mat.3 | dA/dt = −[ω×] A. | M&C §3.1.1, p. 68, Eqs. (3.1)–(3.3) |
| mat.4 | The kinematic equation preserves orthogonality. | M&C §3.1.1, p. 69, Eq. (3.9) |
| mat.5 | Minus sign of the passive interpretation. The remark on the active one follows from the transpose. | M&C §3.1.1, p. 68, Eq. (3.3) |
| mat.6 | Summary of the section. | M&C §3.1.1, p. 68, Eq. (3.3) |
| quat.1 | δq ≈ (½ ω Δt, 1). | M&C §2.10, p. 59, Eq. (2.184); §3.2.1, p. 71, Eq. (3.17) |
| quat.2 | dq/dt = ½ [ω; 0] ⊗ q. | M&C §3.2.1, p. 71, Eqs. (3.16)–(3.18) |
| quat.4 | The same equation as a 4×4 matrix of ω times q and as a 4×3 matrix of q times ω. The matrices and the rate of q4 are NOT shown (exercise, derivation D6). | M&C §3.2.1, p. 71, Eqs. (3.18) and (3.20) |
| quat.5 | No singular point, in contrast to the Euler angle rates. | M&C §3.2.1, p. 71, Eq. (3.18); §3.2.5, p. 75 |
| quat.6 | The derivative keeps the norm constant. | M&C §3.2.1, p. 71, Eq. (3.19) |
| quat.7 | The quaternion contains half of the angle. | M&C §2.9.3, p. 45, Eq. (2.124) |
| quat.8 | Summary of the section. | M&C §3.2.1, p. 71, Eqs. (3.18)–(3.19) |
| const.1 | Discrete step for a constant rate over Δt. | M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61) |
| const.3 | q_{k+1} = step quaternion ⊗ q_k. | M&C §6.2.2, p. 251, Eq. (6.60) |
| const.5 | The filter of the book propagates with this step. | M&C §6.2.2, p. 251 |
| num.2 | Euler method, first order. | Vallado §8.5, p. 528, Eq. (8-5) |
| num.4 | Classical Runge-Kutta method. | Vallado §8.5, pp. 528–529, Eq. (8-6) |
| num.5 | Global error of fourth order. The measured slopes of the notebook are NOT shown. | Vallado §8.5, p. 529 |
| num.7 | Normalisation after the step if needed. | Solà 2017, §4.6.2, p. 52 |
| num.9 | Summary of the section. | Vallado §8.5, pp. 528–529 |
| coning.1 | Rotations do not commute. | M&C §2.1, p. 18; §2.7, p. 38 |
| coning.2 | Two oscillations with a phase shift of a quarter period move the third axis on a cone. The examples of equipment are own statements. | Blaha & Gilmore 1973, §4.3.5.c, p. 4-20 |
| coning.5 | Strapdown tests: the remaining coning error grows with the product of coning frequency and step size. | Blaha & Gilmore 1973, §5.2.2.a, pp. 5-15 and 5-21 |
| coning.6 | Correction term with the cross product of two rates (Solà). The form with increments, 1/12 Δθ_{k−1} × Δθ_k, is asserted in the lecture file. | Solà 2017, §4.6.2, p. 51, Eq. (227) |
| test.4 | The error of a method of order p goes with h^p. | Vallado §8.5, p. 529 |

## Computed numbers

- open.3: bias of 1 °/h over 10 min: 0.167° = 10 arcmin, 1.6 km at 550 km altitude (nadir, flat ground).
- quat.3: rate 1 °/s at the identity attitude: dq1/dt = 0.0087 1/s.
- const.2: 0.1° per step: q1 = 0.00087, q4 = 0.9999996.
- Section 5: ω = (1 − cos a, 0.3 sin a, 0.2) °/s with a = 2πt/60 s over 60 s, total rotation 61°. Step 1 s: Euler method 363 arcsec, norm
  error 0.0036; closed solution with the initial rate practically the same; with the rate from the middle 1.2 arcsec; Runge-Kutta 0.001 arcsec.
- Section 6: rotation vector 0.01° (cos, sin, 0) at 10 Hz: rate about axis 3 of 2πf(1 − cos a) = 0.2 °/h. Software with sums over
  0.1 s: drift 0.2 °/h; over 0.01 s: 0.013 °/h.
- test.1: 1 °/h over 10 min: 600 arcsec; 0.01 °/√h: 15 arcsec; step 0.1 s: middle rate and Runge-Kutta below 1 arcsec.
- test.2: 1 °/s times 10 ms: 36 arcsec.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L4_kinematics.verification.md`.
