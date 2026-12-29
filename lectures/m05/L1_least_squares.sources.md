# m05.L1 Random vectors and least squares: claims table (v8)

Lecture: `L1_least_squares.py`, script: `L1_least_squares.script.md` (72 passages, 47 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014. Printed page numbers.
**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013. Printed page numbers.
**NFBP** = J. R. Carpenter and C. N. D'Souza, *Navigation Filter Best Practices*, NASA/TP-2018-219822, 2018. Printed page numbers.
**Ipsen 2025** = I. C. F. Ipsen, *Solution of Least Squares Problems with Randomized Preconditioned Normal Equations*, arXiv, 2025.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Estimation of constant quantities from measurements with errors by least squares. | M&C §12.3.1, p. 451 |
| meas.1 | True, measured and estimated value; measurement error = measured minus true. | M&C §12.3.1, p. 451 |
| meas.2 | Residual = measured minus estimated value, always computable. | M&C §12.3.1, p. 451 |
| meas.3 | Noise, bias and drift of a measurement. | Vallado §10.2.1, p. 740 |
| meas.4 | y = Hx + v, zero-mean noise with covariance R. | M&C §12.3.2, pp. 451–452, Eqs. (12.78)–(12.79) |
| meas.7 | Repeats meas.1, meas.2 and meas.4. | M&C §12.3.1–12.3.2, pp. 451–452 |
| cov.1 | Mean, covariance as the expected value of the outer product; symmetric, positive semi-definite. | M&C §12.3.2, p. 452; NFBP App. A, p. 105 |
| cov.2 | Variances on the diagonal, covariances ρσ₁σ₂ outside; ρ between −1 and +1. | NFBP App. A, p. 105; §2.1.1, p. 11, Eq. (2.5); Vallado §10.2.1, p. 747 |
| cov.3 | Units of the blocks of a covariance. | Vallado §10.2.1, p. 747 |
| cov.4 | The normal distribution is described by mean and covariance; error ellipsoid from eigenvectors and eigenvalues. The figure is computed. | NFBP App. A, p. 105; Vallado §10.2.1, pp. 747–748 |
| cov.5 | 0.6827 (one dimension) and 0.1987 (three dimensions) for 1σ, 0.9973 and 0.9707 for 3σ. | Vallado §10.2.1, p. 745, Table 10-1 |
| cov.6 | Sample mean and sample variance with the divisor N − 1. | Vallado §10.2.1, p. 743, Eq. (10-5) |
| cov.7 | Repeats cov.2 and cov.4. | NFBP App. A, p. 105; Vallado §10.2.1, p. 747 |
| map.2 | The mean of a linear function; b cancels in the deviation. | M&C Example 12.4, p. 460; NFBP §2.1.1, p. 11, Eqs. (2.13)–(2.14) |
| map.3 | P_y = A P Aᵀ. The derivation uses only the linearity of the expected value. | M&C Example 12.4, p. 460; Vallado §10.2.1, p. 746, Eq. (10-8) |
| map.6 | Correlated samples from independent ones with a matrix square root, for example the Cholesky factor. | NFBP App. A, pp. 105–106, Eqs. (A.4)–(A.8) |
| map.7 | Cholesky factor for a positive definite, eigen decomposition for a semi-definite matrix. | NFBP App. A, p. 106, Eqs. (A.7)–(A.8) |
| map.8 | Repeats map.2 and map.3. | Vallado §10.2.1, p. 746, Eq. (10-8); M&C Example 12.4, p. 460 |
| ls.1 | Least squares as the criterion; Gauss and Legendre independently, publications of 1806 and 1809, orbit of Ceres. | M&C §12.3.2, p. 451; Vallado §10.1, p. 731 |
| ls.2 | Quadratic cost function with a weight matrix; each residual is divided by the noise of its sensor. | M&C §12.3.2, p. 452, Eq. (12.80); Vallado §10.2.2, p. 750 |
| ls.3 | Necessary condition and normal equations. | M&C §12.3.2, p. 452, Eqs. (12.80)–(12.81) |
| ls.4 | Second derivative positive definite; observability. | M&C §12.3.2, p. 452, Eq. (12.82) |
| ls.8 | Repeats ls.2 to ls.4. | M&C §12.3.2, p. 452, Eq. (12.81) |
| acc.1 | Measurement model inserted into the solution. | M&C §12.3.2, p. 452, Eqs. (12.81)–(12.83) |
| acc.2 | The estimator is unbiased. It follows for every W from the zero-mean noise. | M&C §12.3.2, p. 452 |
| acc.3 | P = (HᵀR⁻¹H)⁻¹. | M&C §12.3.4, p. 456, Eqs. (12.101)–(12.102) |
| acc.4 | The covariance doesn't contain the measurements. | M&C §12.3.4, p. 456 |
| acc.6 | Information of independent groups adds (sequential least squares); Fisher information matrix. | M&C §12.3.3, p. 453, Eq. (12.86); §12.3.4, p. 456, Eq. (12.100) |
| acc.7 | Cramér–Rao inequality; least squares is efficient for Gaussian noise. | M&C §12.3.4, pp. 455–456, Eqs. (12.98)–(12.102) |
| acc.9 | Repeats acc.2 and acc.3. | M&C §12.3.4, p. 456, Eq. (12.102) |
| num.1 | cond(HᵀH) = cond(H)²; normal equations usually not recommended. | Ipsen 2025, §1, p. 1 |
| num.2 | Numerically singular in double precision for κ ≥ 10⁷; QR and SVD are the preferred direct methods. | Ipsen 2025, §1, p. 1 |
| num.5 | QR as the preferred method. The statement on the length follows from orthonormal columns. | Ipsen 2025, §1, p. 1 |
| num.6 | Scaling of the units improves the condition. The two condition numbers are computed. | NFBP §7.1, p. 64 |
| num.8 | Repeats num.1 and num.6. | Ipsen 2025, §1, p. 1; NFBP §7.1, p. 64 |
| res.1 | Residuals weighted with the noise, their mean and scatter as the check of a fit. | Vallado §10.2.1, p. 750 |
| res.5 | The seventh-order polynomial through eight points against a model with a physical reason (own polynomial: degree 8, nine points). | Vallado §10.2, p. 734; §10.2.1, p. 750 |
| res.6 | Rejection of outliers with a multiple of σ and its danger; the iteration. | Vallado §10.2.1, pp. 748–750 |
| res.7 | Repeats res.1 and res.6. | Vallado §10.2.1, pp. 748–750 |
| nonl.1 | y = h(x) + v and its cost function, in general without a closed solution. | M&C §12.3.5, p. 456, Eqs. (12.103)–(12.104) |
| nonl.2 | Taylor series of the first order, differential correction, iteration. | M&C §12.3.5, p. 457, Eqs. (12.105)–(12.111) |
| nonl.4 | The covariance with H at the last estimate, an approximation for a nonlinear problem. | M&C §12.3.5, p. 459 |
| nonl.5 | Convergence depends on the first estimate. The two solutions are computed. | M&C §12.3.5, p. 459; Example 12.4, p. 461 |
| nonl.7 | Levenberg–Marquardt between the differential correction and the gradient method, D from the diagonal of HᵀR⁻¹H. | M&C §12.3.5, pp. 461–462, Eq. (12.114) |
| nonl.8 | Repeats nonl.2 to nonl.5. | M&C §12.3.5, pp. 456–459 |
| recap.1 | Repeats ls.8, acc.3 and acc.7. | M&C §12.3.2, p. 452, Eq. (12.81); §12.3.4, p. 456, Eq. (12.102) |
| recap.2 | Repeats map.3 and num.1. | Vallado §10.2.1, p. 746, Eq. (10-8); Ipsen 2025, §1, p. 1 |

## Computed numbers

- Gyro bias at −20 to 60 °C in steps of 10 °C, σ = 0.05 deg/h, y = 0.86 0.98 1.19 1.37 1.56 1.66 1.77 1.91 2.14 deg/h (own data): bias at 0 °C 1.18 deg/h, coefficient 0.0156 deg/h per °C, largest residual 1.3 σ, sum of squares 4.9 (expected 7).
- σ of the predicted line: 0.031 deg/h at 60 °C, 0.042 deg/h at 80 °C.
- Point at 50 °C = 1.41 deg/h from a sensor with σ = 0.25: coefficient 0.0131 with equal weights, 0.0158 with the correct weights.
- Second gyro, y = 1.05 1.03 1.14 1.26 1.43 1.55 1.72 1.96 2.33: sum of squares 43 with a line, 4.2 with a quadratic term; prediction for 80 °C 2.4 and 2.95 deg/h.
- σ = 10 m and 60 m rotated by 40°: 39 m and 46 m, correlation 0.94.
- Line through 11 samples, time tags 851 731 200 s + i Δt, slope 0.002 per second, double precision: determinant 0 instead of 1210 (1 s), slope −0.0006 (2 s), 0.00185 (5 s); with orthogonal columns 0.0020000. Condition number of H above 10¹⁵, with the time from the first sample 11.
- Stations (0, 0), (10, 0), (3, 8) km, distances 7.3, 5.6, 5.1 km, first estimate (2, 1): corrections 4.1 km, 1.1 km, 34 m, 0.35 m.
- Stations (0, 0), (10, 0), (5, 1) km, distances 7.21, 5.66, 3.16 km: solutions (6.0, 4.0) with residuals below 5 m and (5.8, −2.8) with 0.6 to 0.8 km, 6.8 km apart.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L1_least_squares.verification.md`.
