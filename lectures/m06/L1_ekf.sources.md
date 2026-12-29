# m06.L1 Extended Kalman filter: claims table (v8)

Lecture: `L1_ekf.py`, script: `L1_ekf.script.md` (70 passages, 40 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014. Printed page numbers.
**NFBP** = J. R. Carpenter and C. N. D'Souza, *Navigation Filter Best Practices*, NASA/TP-2018-219822, 2018. Printed page numbers.
**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th edition, Microcosm Press 2013. Printed page numbers.
**Chen et al. 2023** = Z. Chen et al., "Kalman Filter Auto-tuning through Enforcing Chi-Squared Normalized Error Distributions with Bayesian Optimization", arXiv:2306.07225, 2023. Pages of the PDF.
**Wang & Bao 2020** = S. Wang and Q. Bao, "Decorrelated Unbiased Converted Measurement for Bistatic Radar Tracking", arXiv:2004.00793, 2020.
**NumPy arctan2** = NumPy reference, function `numpy.arctan2`: result in the correct quadrant, range from −π to π.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Many orbit and attitude problems are nonlinear; the extended filter uses linearisation with the equations of the linear filter. | M&C §12.3.7.2, pp. 466–467 |
| open.2 | EKF in Gemini and Apollo missions, well over one hundred Shuttle missions and numerous robotic missions. | NFBP Editor's Preface, p. v |
| model.1 | Dynamics function f and measurement function h. | NFBP §1.1.1–§1.1.2, pp. 1–2, Eqs. (1.1), (1.7) |
| model.3 | The state can't be assumed to remain Gaussian, because f may be nonlinear; the same for the measurement and h. | NFBP §1.1.1, p. 2 |
| model.5 | f(E[X]) ≠ E[f(X)]. | NFBP §1.1.4, p. 5, Eq. (1.34) |
| model.6 | The EKF doesn't possess the guaranteed convergence of the linear filter; threat of divergence. | M&C Ch. 1, p. 2 |
| model.7 | Repeats model.1, model.3 and model.5. | NFBP §1.1.1–§1.1.4, pp. 1–5 |
| lin.1 | First-order Taylor series around the estimate. | M&C §12.3.7.2, p. 467 |
| lin.2 | Definitions of F and H. | M&C §12.3.7.2, p. 467, Table 12.3 |
| lin.3 | Nominal values are replaced by the current estimates. | M&C §12.3.7.2, p. 467 |
| lin.4 | The gain is computed online, not in advance. | M&C §12.3.7.2, p. 467 |
| lin.5 | A strongly nonlinear function with a precise prior is unproblematic; a large covariance makes higher-order terms relevant. | NFBP §4.3, p. 38 |
| lin.7 | Repeats lin.1 to lin.3. | M&C §12.3.7.2, p. 467 |
| eqs.1 | Propagation with the full nonlinear equation. | M&C §12.3.7.2, p. 467, Table 12.3; NFBP §1.1.4, p. 5, Eq. (1.26) |
| eqs.2 | Discrete covariance propagation; Φ integrated along the trajectory with A. | M&C §12.3.7.1, p. 466, Eq. (12.131); NFBP §1.1.4, p. 5, Eq. (1.30) |
| eqs.3 | Residual y − h(x̂⁻). | M&C §12.3.7.2, p. 467, Table 12.3; NFBP §1.1.4, p. 5, Eq. (1.32) |
| eqs.4 | Gain and update; same equations as the linear filter. | M&C §12.3.7.2, p. 467, Table 12.3 |
| eqs.5 | Joseph's formula for any gain; the short form holds only approximately and can lead to a covariance that isn't positive definite. | NFBP §1.1.4, pp. 6–7, Eqs. (1.41), (1.52) |
| eqs.6 | Title and content of Table 12.3. | M&C §12.3.7.2, p. 467, Table 12.3 |
| eqs.7 | Repeats eqs.1 to eqs.5. | M&C §12.3.7.2, p. 467, Table 12.3; NFBP §1.1.4, p. 7 |
| fly.4 | Conversion of a spectral density into a discrete covariance. | M&C §6.2.4, p. 258 |
| fly.6 | Quadrant and range of arctan2. | NumPy arctan2 |
| jac.3 | Central differencing. | Vallado §10.4.1, p. 764, Eq. (10-17) |
| jac.4 | Central differencing is more accurate and needs more evaluations. Numbers computed. | Vallado §10.4.1, p. 764 |
| jac.6 | The step should be adapted to the size of the state components. | Vallado §10.4.1, p. 763 |
| jac.8 | Repeats jac.3. | Vallado §10.4.1, p. 764, Eq. (10-17) |
| ang.1 | Range of arctan2. | NumPy arctan2 |
| ang.6 | Editing with the squared residual. The value of the NIS is computed. | NFBP §9.1, p. 93 |
| err.1 | Second-order terms: bias of the expected measurement and additional covariance. | NFBP §4.2.3, p. 37 |
| err.2 | The converted position is no longer Gaussian; the error volume has the shape of a contact lens. | Wang & Bao 2020, §II, p. 2 |
| err.5 | Underestimation of the covariance if the prior uncertainty is much larger than the measurement noise. Numbers computed. | NFBP §4.2.3, pp. 37–38 |
| err.6 | Large state errors with very precise measurements; covariance decreases faster than the errors (Shuttle). | NFBP §4.1, p. 34 |
| err.8 | Repeats err.1 and err.5. | NFBP §4.2.3–§4.3, pp. 37–38 |
| ver.1 | Average over the runs and limits. Numbers computed. | Chen et al. 2023, §III.B, p. 7, Eqs. (12)–(14) |
| ver.2 | Lear's method, U = β H P Hᵀ; Shuttle: β = 0.2 above 1000 m. | NFBP §4.3.3, p. 39, Eq. (4.36) |
| ver.4 | Nonlinear least squares with a new linearisation in every iteration. | M&C §12.3.5, p. 458 |
| ver.7 | The covariance of the innovation holds only approximately; no failure attributed to an EKF. | NFBP §1.1.4, p. 5, Eq. (1.36), and Editor's Preface, p. v |
| ver.8 | Repeats ver.1 and ver.2. | NFBP §4.3.3, p. 39; Chen et al. 2023, §III.B, p. 7 |
| recap.1 | Repeats eqs.1 to eqs.4 and lin.3. | M&C §12.3.7.2, p. 467, Table 12.3 |
| recap.2 | Repeats jac.3 and err.5. | Vallado §10.4.1, p. 764, Eq. (10-17); NFBP §4.2.3, pp. 37–38 |

## Computed numbers

- Flyby: position (−1000, 1500) m, velocity (0, −5) m/s, 60 measurements every 10 s, σ 2 m and 0.1°, initial σ 100 m and 0.5 m/s per axis, spectral density of the acceleration 10⁻⁷ m²/s³. Gravity of a body of 100 m with 2500 kg/m³ at 1000 m: 0.09 µm/s².
- Lateral offset σ = 100 m at 1800 m: mean increase of the distance 2.8 m.
- Central difference of the distance with a step of 10 m: relative error 1·10⁻⁵; one-sided 3·10⁻³.
- Without the correction of the angle: jump in 38 % of 6000 flybys (first step above 900 m, maximum 2.9 km, NIS 1.1·10⁷).
- NEES of a position from distance (1800 m, σ 2 m) and direction with σ 1°, 3°, 5°: 2.1, 6.6, 37 (numerical integration).
- After the first update: calculated 2.0 m, real 5.1 m along the line of sight; NEES 13 (range σ 0.5 m: about 100). Underweighting with β = 0.2 above 10 m: 4.1, σ 17 m. Three iterations: 4.0, σ and error 2.6 m.
- Average NEES of 200 runs, 95 %: 3.62 to 4.40; reached after about 5 minutes.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L1_ekf.verification.md`.
