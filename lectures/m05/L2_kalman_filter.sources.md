# m05.L2 Recursive least squares and the Kalman filter: claims table (v8)

Lecture: `L2_kalman_filter.py`, script: `L2_kalman_filter.script.md` (66 passages, 41 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014. Printed page numbers. They write Φ for F.
**NFBP** = J. R. Carpenter and C. N. D'Souza, *Navigation Filter Best Practices*, NASA/TP-2018-219822, 2018. Printed page numbers.
**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013. Printed page numbers.
**Åström and Murray** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., chapter 8 (free edition of 24 July 2020).
**Chen et al. 2018** = Z. Chen, C. Heckman, S. Julier, N. Ahmed, "Weak in the NEES?: Auto-tuning Kalman Filters with Bayesian Optimization", arXiv:1807.08855. They define the innovation with the opposite sign.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The Kalman filter is a sequential process that estimates a varying state with a dynamic model. | M&C §12.3.7, pp. 462–463 |
| rls.1 | The storage of batch estimators increases with the observations; sequential estimators keep it at a minimum. 86,400 rows: one measurement per second for one day. | M&C §12.3.6, p. 462 |
| rls.2 | The sequential estimate is based on the previous estimate and its covariance. The view as a measurement is the wording of the lesson for the same equations. | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86) |
| rls.3 | (P⁺)⁻¹ = (P⁻)⁻¹ + HᵀR⁻¹H. | M&C §12.3.3, p. 453, Eq. (12.86) |
| rls.4 | Follows from Eqs. (12.84) to (12.86). | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86) |
| rls.5 | Covariance form with the matrix inversion lemma; the inverse of an n × n matrix can be reduced to a scalar inverse. | M&C §12.3.3, p. 453, Eqs. (12.87)–(12.90); §12.3.6, p. 462 |
| rls.6 | The batch problem can be run as a sequential process. | M&C §12.3.3, p. 453 |
| rls.7 | Repeats rls.3 and rls.5. | M&C §12.3.3, p. 453, Eqs. (12.86)–(12.90) |
| model.1 | State vector; the future depends on the past only through the present value (Markov property). | NFBP §1.1.1, p. 1; §1.1.2, pp. 2–3 |
| model.2 | Discrete model x(k+1) = Φ x(k) + noise. | M&C §12.3.7.1, p. 465, Eq. (12.128); NFBP §1.1.3, p. 3, Eq. (1.13) |
| model.3 | Process noise reflects the uncertainty in the dynamics; atmosphere and gravity anomalies are incompletely known. | NFBP §1.1.1, p. 1; Vallado §10.1, p. 733 |
| model.4 | y = Hx + v with covariance R. | M&C §12.3.7.1, p. 464, Eq. (12.121) |
| model.5 | Zero mean, uncorrelated in time, with each other and with the initial state; Gaussian. | NFBP §1.1, pp. 2–3, Eqs. (1.4), (1.6), (1.8), (1.9), (1.16) |
| model.6 | The assumptions are almost never valid for real problems; magnetometer errors with orbital period. The star tracker is an example of our own (lecture 3.3). | NFBP §1.1.3, p. 3; M&C §12.3.7.4, p. 469 |
| model.7 | Repeats model.2 and model.4. | M&C §12.3.7.1, pp. 464–465, Eqs. (12.121), (12.128) |
| pred.1 | x̂⁻(k+1) = Φ x̂⁺(k). | M&C §12.3.7.1, p. 465, Eq. (12.129) |
| pred.2 | P⁻(k+1) = Φ P⁺(k) Φᵀ + Q. | M&C §12.3.7.1, p. 466, Eq. (12.131); Example 12.4, p. 460 |
| pred.6 | Repeats pred.1 and pred.2. | M&C §12.3.7.1, pp. 465–466, Eqs. (12.129), (12.131) |
| upd.1 | Innovation = measurement minus predicted measurement. | NFBP §1.1.5, p. 5; M&C §12.3.7.1, p. 464, Eq. (12.122) |
| upd.2 | S = H P⁻ Hᵀ + R; the innovations have the covariance S. | Chen et al. 2018, §II.A, p. 2, Eqs. (9), (13) |
| upd.3 | x̂⁺ = x̂⁻ + K (z − H x̂⁻). | M&C §12.3.7.1, p. 464, Eq. (12.122) |
| upd.4 | Large covariance: more weight on the residual. Small covariance: more weight on the previous estimate. | M&C §12.3.3, pp. 453–454 |
| upd.7 | Repeats upd.1 to upd.3. | M&C §12.3.7.1, p. 464, Eq. (12.122) |
| gain.1 | The optimal gain minimises the trace of the updated covariance. | M&C §12.3.7.1, p. 464, Eqs. (12.123)–(12.125) |
| gain.2 | The three steps of the derivation. The formulas aren't shown (task of the lesson). | M&C §12.3.7.1, p. 464, Eqs. (12.123)–(12.125) |
| gain.5 | The gain is identical to that of sequential least squares. That the filter is the best linear estimator for other distributions follows from the derivation, which uses only the covariances. | M&C §12.3.7.1, p. 464; §12.3.3, p. 453 |
| gain.6 | The covariance recursion doesn't depend on the measurements; linear covariance analysis and its use. | NFBP §1.1.3, pp. 3–4; M&C §12.3.8, p. 470 |
| gain.7 | Steady state of the covariance; discrete algebraic Riccati equation. | NFBP §1.1.3, p. 4; M&C §12.3.7.1, p. 466, Eq. (12.133) |
| gain.8 | Repeats gain.1 and gain.6. | M&C §12.3.7.1, p. 464, Eq. (12.125) |
| num.1 | P⁺ = (I − K H) P⁻ follows with the optimal gain. | M&C §12.3.7.1, p. 465, Eq. (12.127); NFBP §1.1.5, p. 6 |
| num.3 | The Joseph form holds for any gain; the gain of the extended filter can't be optimal. | NFBP §1.1.5, p. 6; M&C §12.3.7.1, p. 464 |
| num.5 | The Joseph form is much less likely, but not impossible, to lose positive definiteness; enforcing symmetry doesn't always ensure positive eigenvalues. | NFBP §1.1.5, p. 6; §2.2.3.6, p. 22 |
| num.6 | Square root and U-D filters; Potter square root filter in the Apollo navigation, UDU in the Orion absolute navigation. 50 to 150 % more computing time for square root filters. | M&C §12.3.7.4, p. 469; NFBP §7.1, p. 63 |
| num.7 | Repeats num.1, num.3 and num.6. | NFBP §1.1.5, p. 6; M&C §12.3.7.1, p. 464 |
| ver.1 | The Kalman update is identical to sequential least squares, which is the batch problem in sequence. | M&C §12.3.7.1, p. 464; §12.3.3, p. 453 |
| ver.3 | The innovations are white with covariance S; no remaining dynamic information in the error. | Åström and Murray §8.4, p. 8-18; Chen et al. 2018, §II.A, p. 2, Eqs. (13)–(15) |
| ver.5 | Measurement time tags aren't equal to the filter time in general; the difference must be accounted for. | NFBP §3.1, p. 29 |
| ver.6 | Initialisation and convergence; a covariance that is too small makes the filter ignore new data. The telemetry list is a recommendation of the lecture. | M&C §12.3.7.4, p. 469; Vallado §10.6.5, p. 799 |
| ver.7 | Repeats ver.1 and ver.3. | M&C §12.3.7.1, p. 464; Åström and Murray §8.4, p. 8-18 |
| recap.1 | Repeats rls.3, pred.1, pred.2 and upd.3. | M&C §12.3.3, p. 453, Eq. (12.86); §12.3.7.1, pp. 464–466 |
| recap.2 | Repeats gain.6 and num.1. | NFBP §1.1.3, pp. 3–4; §1.1.5, p. 6 |

## Computed numbers

- Approach: 200 m, −0.10 m/s, σ 5 m and 0.05 m/s; one distance every 10 s with σ = 1 m; velocity noise 5 mm/s per step (own example).
- First prediction 199 m, variance 25.25 m², correlation 0.1; innovation 2 m with σ 5.1 m; estimate 200.9 m, σ 0.98 m; velocity +2 mm/s, σ 0.050 m/s.
- Steady state 0.61 m before and 0.52 m after the update; σ of the velocity 3.4 cm/s after 4 and 1.3 cm/s after 20 measurements.
- Without measurements from the steady state: 0.6 m after 10 s, 6 m after 5 min, 15 m after 10 min.
- Simulation (seed 2): 59 of 60 distance errors and 56 of 60 innovations inside 2σ, correlation of neighbours 0.08.
- Unmodelled acceleration of 0.5 mm/s²: mean error of the velocity 2.7 cm/s, mean innovation −0.8 σ, correlation 0.43.
- Gain 10 % too large in the first update: true variance 1.2 m², short form −1.5 m².
- Single precision, 10 km and 1 m: short form 0, Joseph form 1 m².
- Without process noise: 137.8 m from the filter and from batch least squares, relative difference below 10⁻¹⁰.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L2_kalman_filter.verification.md`.
