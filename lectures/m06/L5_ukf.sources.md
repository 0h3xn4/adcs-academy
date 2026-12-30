# m06.L5 Unscented Kalman filter: claims table (v8)

Lecture: `L5_ukf.py`, script: `L5_ukf.script.md` (75 passages, 44 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014. Printed page numbers.
**Vedvik and Karlgaard 2024** = S. Vedvik and C. D. Karlgaard, *Iterated Sigma-Point Kalman Filtering for Trajectory Reconstruction*, NASA/TM-20240001235, 2024. Printed page numbers.
**Markley et al. 2005** = F. L. Markley, J. L. Crassidis and Y. Cheng, "Nonlinear Attitude Filtering Methods", 2005. Pages of the PDF.
**Luo et al. 2010** = X. Luo, I. M. Moroz and I. Hoteit, "Scaled unscented transform Gaussian sum filter: theory and application", arXiv:1005.2665, 2010. Pages of the PDF.
**Ebeigbe et al. 2021** = D. Ebeigbe et al., "A Generalized Unscented Transformation for Probability Distributions", arXiv:2104.01958, 2021. Pages of the PDF.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Sigma points instead of a linearisation, no derivatives. | Vedvik and Karlgaard 2024, §1, p. 3 |
| open.3 | Fields of application and the period of use. | Vedvik and Karlgaard 2024, §1, pp. 3–4 |
| idea.1 | The extended filter linearises about the current estimate. | M&C §12.3.7.2, p. 467 |
| idea.2 | A Gaussian with a given number of parameters is easier to approximate than a general nonlinear function (own words in the script). | Markley et al. 2005, §VI, p. 17 |
| idea.3 | Points with the same mean and covariance; the nonlinear function is applied to each point. | Markley et al. 2005, §VI, pp. 17–18 |
| idea.5 | No derivatives of the models are necessary, the functions can have discontinuities. | Markley et al. 2005, §I, p. 2 |
| idea.7 | Repeats idea.2. | Markley et al. 2005, §VI, p. 17 |
| points.1 | 2n + 1 points for n states. | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (4) |
| points.2 | Points at the mean and at √(n + λ) times the square root of the covariance. | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (4) |
| points.3 | Mean, plus and minus the columns of the matrix square root of (n + λ) P. | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (4); Luo et al. 2010, §3.1, p. 6, Eq. (3) |
| points.4 | Cholesky factor as the matrix square root. The set from the eigenvectors is checked by calculation. | Vedvik and Karlgaard 2024, §2.1, p. 5 |
| points.8 | Repeats points.1 and points.3. | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (4) |
| weights.1 | W_i = 1/(2(n + λ)), W₀ᵐ = λ/(n + λ), W₀ᶜ = W₀ᵐ + 1 − α² + β. | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (7) |
| weights.2 | The weighted points have the mean and the covariance of the distribution. Checked for three sets of parameters. | Luo et al. 2010, §3.1, p. 6, Eq. (5) |
| weights.3 | λ = α² (n + κ) − n; all settings of Table 1 have κ = 0. | Vedvik and Karlgaard 2024, §2.1, pp. 5–6 and Table 1 |
| weights.4 | α = 0.001 is one of the settings in Table 1. Weight of the centre computed. | Vedvik and Karlgaard 2024, §2.1, p. 6, Table 1 |
| weights.6 | Modified form of the covariance around the central point. | Vedvik and Karlgaard 2024, §2.1, p. 6 |
| weights.7 | β influences only the covariance weight of the centre; β = 2 for a Gaussian distribution. | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (7); Luo et al. 2010, §3.1, p. 7 |
| weights.9 | Repeats weights.1 to weights.7. | Vedvik and Karlgaard 2024, §2.1, pp. 5–6, Eq. (7) and Table 1 |
| trans.1 | Points, function, weighted sums. | Vedvik and Karlgaard 2024, §2.1, p. 6, Eqs. (8)–(9) |
| trans.2 | Weighted sums for mean and covariance. Not shown as formulas. | Vedvik and Karlgaard 2024, §2.1, p. 6, Eq. (9) |
| trans.3 | Cross covariance; in the extended filter P Hᵀ has this role. | Vedvik and Karlgaard 2024, §2.1, p. 6, Eqs. (9)–(10) |
| trans.8 | Repeats trans.1 and trans.3. | Vedvik and Karlgaard 2024, §2.1, p. 6, Eqs. (8)–(9) |
| exact.1 | Exact for linear functions. Checked by calculation. | Luo et al. 2010, §3.1, p. 6, Eq. (5) |
| exact.2 | Taylor series of the mean of a nonlinear function. | Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10) |
| exact.4 | The mean is exact for quadratic functions. Checked for two sets of parameters. | Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10) |
| exact.5 | Symmetric points have no odd moments; skewed distributions aren't represented. | Ebeigbe et al. 2021, §II.A–B, pp. 3–4 |
| exact.8 | Repeats exact.1, exact.2 and exact.5. | Luo et al. 2010, §3.1, p. 6, Eq. (5); Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10) |
| filter.1 | Every point is propagated; the process noise is added to the covariance. | Luo et al. 2010, §3.2.1, p. 9, Eq. (11) |
| filter.3 | New points from the predicted mean and covariance. | Vedvik and Karlgaard 2024, §2.1, p. 6, Eqs. (8)–(9) |
| filter.4 | Innovation covariance, gain and correction of the state. | Markley et al. 2005, §VI, pp. 17–18, Eq. (88) |
| filter.5 | P⁺ = P⁻ − K S Kᵀ. | Markley et al. 2005, §VI, p. 17, Eq. (88) |
| filter.7 | Iterated update, used together with a smoother. | Vedvik and Karlgaard 2024, §2.1, p. 6, Eq. (10) |
| filter.8 | Repeats filter.1 and filter.4. | Markley et al. 2005, §VI, pp. 17–18, Eq. (88); Luo et al. 2010, §3.2.1, p. 9, Eq. (11) |
| comp.5 | Unscented quaternion estimator of Crassidis and Markley: three-component error, multiplicative points. | Markley et al. 2005, §VI, pp. 18–19, Eqs. (94)–(96) |
| comp.7 | Magnetometer and gyro, initial errors up to 160°: almost 8 h against less than 30 min to 0.1°; agreement to a microradian with good initial values. | Markley et al. 2005, §VI, p. 19 |
| comp.8 | The survey recommends the multiplicative extended filter for most applications (own words in the script). | Markley et al. 2005, §XII, p. 27 |
| comp.9 | Repeats comp.7 and comp.8. | Markley et al. 2005, §VI, p. 19 |
| impl.4 | The average of unit quaternions isn't a unit quaternion; error vectors avoid this. Length computed. | Markley et al. 2005, §I, p. 2; Markley et al. 2005, §VI, p. 18 |
| impl.6 | Particle filters represent the distribution with many random samples. | Markley et al. 2005, §I, p. 2 |
| impl.8 | Repeats impl.4 and impl.6. | Markley et al. 2005, §I, p. 2 |
| recap.1 | Repeats points.3, weights.1 and weights.4. | Vedvik and Karlgaard 2024, §2.1, pp. 5–6, Eqs. (4), (7) |
| recap.2 | Repeats exact.1 and exact.2. | Luo et al. 2010, §3.1, p. 6, Eq. (5); Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10) |
| recap.3 | Repeats comp.7. | Markley et al. 2005, §VI, p. 19 |

## Computed numbers

- Distance 1800 m, 100 m per axis: true mean 2.780 m larger (numerical integration), second term of the Taylor series 2.778 m, unscented transform 2.774 m; σ about 100 m, so a million samples for ±0.1 m.
- Distance 1800 m ± 2 m and direction ± 5°: mean of the position 6.84 m closer, unscented transform within 1 cm; σ along the line of sight 9.9 m, unscented 12.0 m, linear 2 m. Average NEES 37 with the linear model, 1.7 with the unscented transform.
- α = 0.001, four states: weight of the centre −10⁶. Expected distance 1805.6 m, 1824 m in single precision, error in double precision below 10⁻⁶ m.
- Flyby of lecture 6.1, 200 runs: NEES after the first measurement 12.8 (extended) and 3.5 (unscented); unscented between 3.5 and 4.2 for the whole time; extended filter in the 95 % band after 4.7 min. Noise 0.5 m: 93 and 3.5. α = 0.5: 4.9, α = 0.001: 7.8.
- Position after the first measurement, real error and calculated σ: extended 8.5 and 3.7 m, unscented 8.1 and 9.5 m, iterated extended 3.6 and 3.7 m.
- Attitude filter with 30° per axis at the start, 200 runs: 2 % above 1° after 10 min.
- Limit of 180°: weighted mean 135°, σ about 119°. Two attitudes 60° apart: length cos 15° = 0.966.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L5_ukf.verification.md`.
