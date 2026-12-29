# m06.L4 Multiplicative EKF for attitude: claims table (v8)

Lecture: `L4_mekf.py`, script: `L4_mekf.script.md` (73 passages, 53 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014. Printed page numbers.
**Chen et al. 2018** = Z. Chen, C. Heckman, S. Julier, N. Ahmed, "Weak in the NEES?: Auto-tuning Kalman Filters with Bayesian Optimization", arXiv:1807.08855, 2018.
**Chen et al. 2023** = Z. Chen et al., "Kalman Filter Auto-tuning through Enforcing Chi-Squared Normalized Error Distributions with Bayesian Optimization", arXiv:2306.07225, 2023. Pages of the PDF.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Multiplicative EKF: first applied to SPARS in 1969, widely applied to a great number of space missions. | M&C §6.1.3, p. 239 |
| state.1 | Additive update of the quaternion. | M&C §6.1.2, p. 237, Eq. (6.1) |
| state.2 | The update can spoil the normalisation; brute force normalisation is consistent with the EKF if the update is orthogonal to the quaternion, otherwise difficult to justify. Number computed. | M&C §6.1.2, pp. 237–238, Eq. (6.9) |
| state.3 | An unbiased estimate violates the norm: E|q|² = 1 + tr P. | M&C §6.1.2, p. 237, Eqs. (6.2)–(6.5) |
| state.4 | The variance along the quaternion becomes very small with small attitude errors. Ratios computed. | M&C §6.1.2, p. 238, Eq. (6.8) |
| state.5 | Ill conditioned, but not singular. The limit for single precision is computed. | M&C §6.1.2, p. 238, footnote 2 |
| state.6 | Four methods for the additive form, none completely satisfactory. | M&C §6.1.2, pp. 238–239 |
| state.7 | Repeats state.3 and state.4. | M&C §6.1.2, pp. 237–238, Eqs. (6.5), (6.8) |
| mult.1 | q_true = δq(δθ) ⊗ q̂, all of them unit quaternions; global and local representation. | M&C §6.1.3, p. 239, Eq. (6.11) |
| mult.2 | First order: δq ≈ [δθ/2; 1]. | M&C §6.2.1.1, p. 241, Eq. (6.16) |
| mult.3 | δq on the left: body frame, most widely used; some authors write it on the right: reference frame. | M&C §6.1.3, p. 239 |
| mult.4 | Error state with attitude and other errors; covariance with a transparent physical interpretation; six states with the gyro bias. | M&C §6.1.3, pp. 239–240, Eq. (6.12); M&C §6.2.4, p. 257 |
| mult.5 | The reset keeps the error quaternion small and far away from any singularity. | M&C §6.1.3, pp. 239–240 |
| mult.6 | The representations are equivalent to first order. Number computed. | M&C §6.2.1.1, p. 241 |
| mult.7 | A_true = A(δθ) A(q̂); two advantages of the quaternion. | M&C §6.1.3, p. 240, Eq. (6.13) |
| mult.8 | Repeats mult.1 and mult.4. | M&C §6.1.3, p. 239, Eqs. (6.11), (6.12) |
| prop.1 | Three steps: measurement update, state vector reset, propagation. | M&C §6.2.1, p. 240 |
| prop.2 | Gyros in the dynamic model replacement mode: more accurate than the models, much less computation. | M&C §6.2.1.4, pp. 245–246 |
| prop.3 | ω̂ = ω − β̂. Rates computed from the example. | M&C §6.2.4, p. 257, Table 6.3 |
| prop.4 | Discrete propagation of the quaternion for a constant rate. | M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61) |
| prop.5 | Derivative of the product, second order terms ignored: δθ̇ = −ω̂ × δθ + δω. | M&C §6.2.1.3, pp. 244–245, Eqs. (6.32)–(6.35) |
| prop.6 | F and G for the gyro model. | M&C §6.2.4, p. 258, Eq. (6.82) |
| prop.7 | The expectation of the error remains zero through the propagation. | M&C §6.2.1.3, p. 245, Eq. (6.36) |
| prop.8 | Repeats prop.3 and prop.5. | M&C §6.2.1.3, p. 245, Eq. (6.35); M&C §6.2.4, p. 257, Table 6.3 |
| cov.1 | P⁻ = Φ P⁺ Φᵀ + Q. | M&C §12.3.7.1, p. 466, Eq. (12.131) |
| cov.2 | Closed form of Φ, its attitude part is orthogonal; first order approximation often adequate. Number computed. | M&C §6.2.4, p. 258, Eqs. (6.83); M&C §6.2.2, p. 251, Eq. (6.59) |
| cov.3 | Spectral densities of the two noises, integral for the discrete covariance. The result for one axis isn't shown. | M&C §6.2.4, p. 258, Eqs. (6.82), (6.84) |
| cov.4 | The block of Φ between bias and attitude isn't zero. The picture is a simulation. | M&C §6.2.4, p. 258, Eq. (6.83c) |
| cov.6 | The propagated covariance depends only on the total propagation time (one axis). Checked for three axes with a constant rate. | M&C §6.3, p. 265, Eqs. (6.105)–(6.106) |
| cov.7 | Repeats cov.1, cov.3 and cov.4. | M&C §6.2.4, p. 258, Eqs. (6.82)–(6.84) |
| meas.1 | Predicted vector b̂ = A(q̂⁻) r. The sensitivity matrix isn't shown. | M&C §6.2.2, p. 249, Eqs. (6.51)–(6.53) |
| meas.2 | The columns of the other states are zero. | M&C §6.2.2, p. 249, Eq. (6.53) |
| meas.3 | The QUEST measurement model gives a singular matrix; σ² I₃ leads to the same filter as the two projected components, to a very good approximation. | M&C §6.2.3, pp. 254–256, Eqs. (6.65), (6.81) |
| meas.4 | Quaternion measurement: y = 2 (q ⊗ q̂⁻¹)₁₋₃ / (q ⊗ q̂⁻¹)₄, H = [I 0], insensitive to the sign. | M&C §6.2.1.1, p. 242, Eqs. (6.21)–(6.22) |
| meas.6 | With a reset after each update, the error state is the gain times the residual. | M&C §6.2.1.2, p. 243, Eq. (6.24) |
| meas.7 | Murrell's version: one 3 × 1 vector at a time, inverse of 3 × 3 matrices N times instead of 3N × 3N. | M&C §6.2.5, p. 260 |
| meas.8 | Repeats meas.3 and meas.6. | M&C §6.2.1.2, p. 243, Eq. (6.24); M&C §6.2.3, p. 256 |
| reset.1 | The reset moves the update to the global state and doesn't change the overall estimate. | M&C §6.2.1.2, pp. 242–243, Eq. (6.23) |
| reset.2 | Reset with the Rodrigues parameters: [δθ/2; 1] ⊗ q̂⁻ and normalisation; justification of the brute force update. | M&C §6.2.1.2, pp. 243–244, Eqs. (6.26)–(6.28) |
| reset.3 | Implicit reset of the other states. | M&C §6.2.1.2, p. 243, Eq. (6.25) |
| reset.4 | Two definitions of the error are in use. | M&C §6.1.3, p. 239 |
| reset.6 | The covariance isn't affected, because the update has zero mean. Footnote: not everyone agrees. | M&C §6.2.1.2, p. 243 and footnote 4 |
| reset.7 | Delayed reset for simultaneous measurements, all terms of the update must be included; reset before the time propagation. | M&C §6.2.1.2, p. 243; M&C §6.2.5, p. 260 |
| reset.8 | Repeats reset.1 and reset.2. | M&C §6.2.1.2, pp. 242–243, Eqs. (6.23), (6.27)–(6.28) |
| res.5 | Frequent update limit: σ → Δt^¼ (σ_n σ_v)^½. Numbers computed. | M&C §6.3, p. 268, Eq. (6.119) |
| res.8 | The unscented filter provides a more robust approach to initial condition errors. | M&C §6.2.4, p. 263 |
| res.9 | Repeats res.5. The factor is computed. | M&C §6.3, p. 268, Eqs. (6.119)–(6.120) |
| cons.1 | NEES, its expected value and the interval for the average of several runs. Numbers computed. | Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (7), (11), (12), (14) |
| cons.2 | Innovations with zero mean, white; NIS with a chi-square distribution. | Chen et al. 2018, §II.A–B, Eqs. (13)–(15), (19) |
| cons.8 | Repeats cons.1 and cons.2. | Chen et al. 2018, §II.A–B, Eqs. (13)–(15), (19) |
| recap.1 | Repeats mult.1 and mult.4. | M&C §6.1.3, p. 239, Eqs. (6.11), (6.12) |
| recap.2 | Repeats prop.1 and prop.3. | M&C §6.2.1, p. 240; M&C §6.2.4, p. 257, Table 6.3 |
| recap.3 | Repeats res.5. | M&C §6.3, p. 268, Eq. (6.119) |

## Computed numbers

- Quaternion: √(1 + 0.1²) = 1.005. Scatter of 100,000 random quaternions, largest σ divided by the smallest: 9.4 at 10° per axis, 94 at 1°, 938 at 0.1° (theory 4/(√6 σ)). The ratio of the variances exceeds 2²³ below 0.032°.
- First order error quaternion with normalisation: 2 arctan(10°/2) = 9.975°, so 0.025° too small.
- Orbit 550 km: 0.063°/s. Rotation of 0.5° in one step: neglected part of Φ 3.8·10⁻⁵.
- Example (free choice): Sun sensor 0.5°, magnetometer 2° per axis, constant directions 60° apart, 1 Hz; gyro 0.15 °/√h and 1 °/h per √h; star tracker 0.7″, 0.7″, 8″ at 1 Hz; bias 0.1°/s at the start. 100 simulated flights.
- Total attitude error, 1σ: 2.43° at the start, 0.61° after 1 min, 0.20° after 10 min. Bias: 360, 36 and 1.2 °/h.
- Star tracker, steady state: MEMS gyro 0.70″ and 6.5″ (9.0″ before the update), fibre optic gyro (0.01 °/√h, 0.02 °/h per √h) 0.53″ and 2.2″. Fibre optic gyro, boresight: 1.54″ at 0.25 s, 3.0″ at 4 s.
- Failure of 10 min: 0.098° per axis with the MEMS gyro, 0.02° after 58 s; 0.005° with the fibre optic gyro.
- 200 starts without a static solution: 10° per axis, all below 1° after 10 min; 30° per axis, 28 % above 1°.
- NEES of 100 runs: 95 % interval 5.34 to 6.70, 95 % of the time inside, average 5.8.
- σ_v too small by a factor of 60: real error 10″ instead of 0.7″, calculated 0.36″, NIS about 550.
- Star tracker data 0.1 s late, slew with 0.5°/s: error 180″, NIS 8 while accelerating, 3 otherwise.
- Chi-square, 3 degrees of freedom, 99.9 %: 16.27. Jump of 0.1°: NIS 1590, shift 358″ without the limit.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L4_mekf.verification.md`.
