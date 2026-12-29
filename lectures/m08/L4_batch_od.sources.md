# m08.L4 Batch orbit determination: claims table (v8)

Lecture: `L4_batch_od.py`, script: `L4_batch_od.script.md` (73 passages, 46 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013. Printed page numbers.
**Chen et al. 2018** = Z. Chen, C. Heckman, S. Julier, N. Ahmed, "Weak in the NEES?: Auto-tuning Kalman Filters with Bayesian Optimization", arXiv:1807.08855.
**Chen et al. 2023** = Z. Chen et al., "Kalman Filter Auto-tuning through Enforcing Chi-Squared Normalized Error Distributions with Bayesian Optimization", arXiv:2306.07225.
**Cunningham et al. 2026** = D. Cunningham, B. W. L. Margolis, D. Woffinden, "Preserving Symplectic Structure in Higher Order Expansions of
Relative Flow", AAS 26-795, NTRS 20260005716.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Differential correction using least squares (p. 756); application to orbit determination (p. 766). | Vallado §10.3, p. 756; Vallado §10.4, p. 766 |
| open.2 | The covariance is accurate only if the models match reality. | Vallado §10.3, p. 757 |
| task.1 | The state is estimated at a common epoch time. | Vallado §10.4, p. 766 |
| task.2 | Residuals are the differences between observed and computed values; minimise the sum of their squares. | Vallado §10.2, p. 734 |
| task.3 | Least squares processes batches of data, Kalman filtering is sequential. Where they are used is general knowledge. | Vallado §10.1, p. 734 |
| task.7 | Minimise the sum of the squared residuals. | Vallado §10.3, p. 756 |
| meas.1 | Algorithm 26: slant-range vector = r − r_site, ρ is its length. | Vallado §4.4, Algorithm 26, p. 260 |
| meas.2 | Algorithm 26: range rate = ρ · ρ̇ / ρ with ρ̇ = v − v_site. | Vallado §4.4, Algorithm 26, p. 260 |
| meas.3 | Eq. (6-14). The speed for 52° is computed. | Vallado §6.4, Eq. (6-14), p. 339 |
| meas.6 | The weights are 1/σ² for each type of observation. The values of the example are chosen. | Vallado §10.4, p. 771 |
| meas.7 | Signal delay (p. 246), sensor bias and site location (pp. 827–828). | Vallado §4.2.1, p. 246; Vallado §10.8.5–10.8.6, pp. 827–828 |
| meas.8 | Repeats meas.1 to meas.6. | Vallado §4.4, Algorithm 26, p. 260 |
| stm.1 | Two trajectories X and Y = X + δx. | Vallado §10.6, p. 779, Eqs. (10-22)–(10-23) |
| stm.2 | δx = Φ(t, t₀) δx₀, Φ contains the partial derivatives of the state at t with respect to the state at t₀. | Vallado §10.6, p. 779, Eq. (10-26) |
| stm.5 | ∂observations/∂X, called H in the book and H with a tilde in the lesson. | Vallado §10.4.1, pp. 762–763, Eq. (10-16) |
| stm.6 | Eq. (10-16), A = HΦ, chain rule. | Vallado §10.4.1, p. 763, Eq. (10-16) |
| stm.7 | Repeats stm.2 to stm.6. | Vallado §10.4.1, p. 763, Eq. (10-16); Vallado §10.6, p. 779 |
| var.1 | Φ̇ = F Φ, Φ(t₀, t₀) = I. The lesson writes A for F. | Vallado §10.6, pp. 779–780, Eqs. (10-25)–(10-27) |
| var.2 | Matrix of the partial derivatives for two-body motion. Its elements are not shown. | Vallado §10.7, p. 805 |
| var.3 | Φ is often integrated along with the equations of motion; its fidelity is usually less important than that of the state. | Vallado §10.6, p. 780 |
| var.4 | Finite differencing with varied trajectories. The book uses one-sided differences, the lecture central ones. | Vallado §10.4.1, p. 763 |
| var.6 | MᵀJM = J, therefore det M = 1. | Cunningham et al. 2026, p. 4, Eqs. (9)–(11) |
| var.8 | Repeats var.3 and var.4. | Vallado §10.4.1, p. 763; Vallado §10.6, p. 780 |
| norm.1 | Eq. (10-14), b̃ residual matrix, weighted. | Vallado §10.3, p. 757, Eq. (10-14) |
| norm.2 | Weights 1/σ² on the diagonal. | Vallado §10.4, p. 771 |
| norm.3 | Eq. (10-14). | Vallado §10.3, p. 757, Eq. (10-14) |
| norm.4 | The covariance (AᵀWA)⁻¹ isn't dependent on actual data. The name information matrix is from the lesson. | Vallado §10.3, p. 757 |
| norm.7 | Repeats norm.2 to norm.4. | Vallado §10.3, p. 757, Eq. (10-14) |
| iter.1 | Steps 1 to 7 of differential correction. | Vallado §10.3, p. 756 |
| iter.2 | Eq. (10-13), RMS test; Eq. (10-18), weighted RMS; the changes of the state rarely become identically zero (p. 756). | Vallado §10.3, p. 757, Eq. (10-13); Vallado §10.4, p. 768, Eq. (10-18) |
| iter.5 | Seldom more than six or seven iterations (p. 757); divergence or an incorrect solution (p. 756). The factor three is computed. | Vallado §10.3, pp. 756–757 |
| iter.9 | Repeats iter.1 to iter.8. | Vallado §10.3, pp. 756–757 |
| cov.1 | P = (AᵀWA)⁻¹ contains the variances and covariances. | Vallado §10.3, p. 757, Eq. (10-14) |
| cov.5 | Covariance analysis is often done as part of mission planning. | Vallado §10.3, p. 757 |
| cov.6 | The covariance indicates observability (p. 757); eigenvalues and eigenvectors give the error ellipsoid (pp. 771–772). | Vallado §10.3, p. 757; Vallado §10.4, p. 772 |
| cov.7 | Propagation of the covariance; error growth from the initial state and from force model errors. | Vallado §10.8.4, p. 825 |
| cov.8 | Repeats cov.1 to cov.5. | Vallado §10.3, p. 757 |
| real.1 | Eq. (10-18), each residual divided by its σ. The expected value one follows from the definition of σ. | Vallado §10.4, p. 768, Eq. (10-18) |
| real.3 | NEES, chi-square distributed with n degrees of freedom if consistent. | Chen et al. 2018, §II.A, p. 2; Chen et al. 2023, §III, pp. 6–7 |
| real.5 | Force model errors degrade the propagated state. The numbers are computed. | Vallado §10.8.4, p. 825 |
| real.7 | Site error and bias are aliased into the orbit solution. The numbers are computed. | Vallado §10.8.5–10.8.6, pp. 827–828 |
| real.8 | Independent, highly accurate reference orbits (laser ranging); estimating the bias needs sufficient data. | Vallado §10.8.6, p. 828 |
| real.9 | Accurate only if the models match reality. | Vallado §10.3, p. 757 |
| recap.1 | Repeats stm.6 and var.3. | Vallado §10.4.1, p. 763; Vallado §10.6, pp. 779–780 |
| recap.2 | Repeats iter.1 to iter.7. | Vallado §10.3, pp. 756–757 |
| recap.3 | Repeats cov.1 and real.9. | Vallado §10.3, p. 757 |

## Computed numbers

- μ = 398 600.4418 km³/s², R = 6378.137 km, J₂ = 1.0826·10⁻³, ω = 7.292115·10⁻⁵ rad/s. Example (chosen): a = 6955 km (osculating), i = 97.6°, station at 52° on a sphere, elevation above 10°, every 30 s, 10 m and 2 cm/s (1σ).
- Passes: 0, 1.60, 13.17 and 14.76 h, 15 + 12 + 15 + 14 = 56 times. First pass: 1667 to 803 to 1816 km, −6.42 to +6.57 km/s. Station 286 m/s.
- Initial estimate: 1.0, −2.0, 0.8 km and 8, 6, −5 m/s in the orbital frame: 2.37 km, 11.2 m/s; after 13.2 h 997 km.
- One orbit (96.2 min) after a change of 1, 10, 100 km in equal parts: 10.44, 104.5, 1061 km; error of the linear prediction 9.0 m, 0.90 km, 90.8 km. det Φ − 1 = −1.9·10⁻¹⁰.
- Fit with two passes: weighted RMS 12 190, 2400, 1856, 29.4, 1.74, 0.991; position error 2.37, 32.2, 3.81, 0.90, 0.136, 0.133 km. Condition number 1.88·10⁶. Three times the initial error: divergence. First pass alone: divergence, formal uncertainty 439 km. Four passes at once: divergence. In steps: three passes RMS 126, 1.01, 0.932; four passes 0.9996, 0.987.
- Total position uncertainty: 151.8 m (2 passes), 3.24 m (3), 2.50 m (4); every 3 s with two passes 47.8 m (266 times). Second station 35° south, 20° east of the first, 12 times at 1.2 h: 2.53 m. Four passes, propagated: 6.3 m after 1 day, 11.7 m after 2 days.
- Without J₂ in the model, two passes: RMS 15.9, formal 76 m, error 81.7 km.
- 1000 fits with new noise: mean of the normalised error squared 6.09, 94.1 % below 12.59 (standard deviation of the mean 0.11, of the share 0.7 %).
- Drag 6.5·10⁻⁸ m/s² only in the truth: RMS 2.07, error 15.4 m, 2.00 km after 2 days. The static model of lecture 4.3 gives 9.2·10⁻⁸ m/s² for its reference satellite.
- Bias of 20 m, three passes: RMS 0.93 to 1.37, error 1.6 to 11.6 m.
- NOT in the lecture: the elements of the gravity gradient, a partial derivative of the range rate, the product of two transition matrices, the estimate from two sensors, the direction that is determined worst with one station.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L4_batch_od.verification.md`.
