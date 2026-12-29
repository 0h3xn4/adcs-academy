# m05.L4 Tuning, consistency and smoothing: claims table (v8)

Lecture: `L4_consistency.py`, script: `L4_consistency.script.md` (76 passages, 53 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Chen et al. 2018** = Z. Chen, C. Heckman, S. Julier and N. Ahmed, "Weak in the NEES?: Auto-tuning Kalman Filters with Bayesian Optimization", arXiv:1807.08855, 2018. Pages of the PDF.
**Chen et al. 2023** = Z. Chen et al., "Kalman Filter Auto-tuning through Enforcing Chi-Squared Normalized Error Distributions with Bayesian Optimization", arXiv:2306.07225, 2023. Pages of the PDF.
**NFBP** = J. R. Carpenter and C. N. D'Souza, *Navigation Filter Best Practices*, NASA/TP-2018-219822, 2018. Printed page numbers.
**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014. Printed page numbers.
**Åström and Murray** = K. J. Åström and R. M. Murray, *Feedback Systems*, 2nd edition, Princeton University Press. Printed page numbers of Chapter 8.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Filters must be tuned and are judged by the consistency of errors and covariance. | Chen et al. 2018, §II.A, p. 2 |
| open.2 | Editing with the squared residual of the innovation. | NFBP §9.1, p. 93 |
| cons.1 | Unbiased errors, covariance equal to P. | Chen et al. 2018, §II.A, p. 2, Eqs. (11)–(12) |
| cons.2 | Innovations: mean zero, covariance S, white. | Chen et al. 2018, §II.A, p. 2, Eqs. (13)–(15) |
| cons.4 | With fully known F, H, Q, R the filter is consistent automatically; otherwise it must be tuned. | Chen et al. 2018, §II.A, p. 2 |
| cons.7 | Repeats cons.1 and cons.2. | Chen et al. 2018, §II.A, p. 2, Eqs. (11)–(15) |
| nees.1 | Definition of the NEES. | Chen et al. 2023, §III.A, p. 6, Eq. (7) |
| nees.2 | Whitening with P^(−1/2), sum of squares. | Chen et al. 2023, §III.A, p. 6, Eqs. (9)–(10) |
| nees.3 | Chi-square distribution with n degrees of freedom, mean n. | Chen et al. 2023, §III.A, p. 6, Eqs. (10)–(11) |
| nees.5 | Monte Carlo runs with a truth model, initialised with the initial state of the filter; average at every step. | Chen et al. 2018, §II.B, pp. 2–3, Eq. (20) |
| nees.6 | Two-sided limits of the average; narrower for more runs. The four pairs of limits are computed. | Chen et al. 2023, §III.B, p. 7, Eqs. (12)–(14) |
| nees.7 | The filter is declared consistent if the average is inside with probability 1 − α at each step. 57 of 60 is computed. | Chen et al. 2023, §III.B, p. 7, Eq. (14) |
| nees.9 | Repeats nees.1 to nees.6. | Chen et al. 2023, §III, pp. 6–7, Eqs. (7), (11)–(14) |
| nis.1 | Definition of the NIS; squared residual ratio. | Chen et al. 2023, §III.A, p. 6, Eq. (8); NFBP §9.1, p. 93, Eqs. (9.1)–(9.2) |
| nis.2 | Chi-square with m degrees of freedom, mean m. | Chen et al. 2023, §III.A, p. 6, Eq. (11); NFBP §9.1, p. 93 |
| nis.3 | Tests with real data use the ergodicity of the innovation sequence. | Chen et al. 2018, §II.B, p. 2, footnote 1 |
| nis.4 | White innovation sequence. The limits ±1.96/√60 are computed. | Chen et al. 2018, §II.A, p. 2, Eq. (15) |
| nis.5 | Editing of outliers with a chi-square value. The threshold 9 is an example of the lecture. | NFBP §9.1, p. 93 |
| nis.6 | Flag with the labels accept, inhibit, force. | NFBP §9.1, p. 93 |
| nis.8 | Repeats nis.1, nis.2 and nis.4. | Chen et al. 2023, §III.A, p. 6, Eqs. (8), (11); Chen et al. 2018, §II.A, p. 2, Eq. (15) |
| err.2 | Average above the limit: optimistic, overconfident, covariance too small. Numbers computed. | Chen et al. 2023, §III.B, p. 7 |
| err.4 | Average below the limit: pessimistic, underconfident. Numbers computed. | Chen et al. 2023, §III.B, p. 7 |
| err.9 | Repeats err.2 and err.4. | Chen et al. 2023, §III.B, p. 7 |
| tune.1 | Filter tuning; Gaussian noise is a limited model of real sensors. | M&C §12.3.7.4, p. 469 |
| tune.2 | First stage: measurement noise from the laboratory, then fixed; changes of the IMU bias with temperature. | Chen et al. 2023, §IV.A, p. 8 |
| tune.3 | Process noise compensates model inaccuracy; tuning of the process noise. | M&C §12.3.7.1, p. 463; NFBP §2.2.3, p. 17 |
| tune.4 | Second stage: adjust the process noise until the condition of Eq. (14) is satisfied. | Chen et al. 2023, §IV.A, p. 8, Eq. (14) |
| tune.5 | NIS tests can use real sensor logs. | Chen et al. 2018, §II.B, p. 2 |
| tune.6 | Manual tuning is cumbersome with several parameters; Bayesian optimisation is the method of the paper. | Chen et al. 2018, §II.B, p. 3 |
| tune.8 | Repeats tune.2 to tune.4. | Chen et al. 2023, §IV.A, p. 8; NFBP §2.2.3, p. 17 |
| div.1 | Small covariance, small weight of the residual; covariance decreases faster than the errors. | M&C §12.3.3, p. 454; NFBP §4.1, p. 34 |
| div.2 | Large state errors with precise measurements; the filter begins to ignore measurements with large residuals. | NFBP §4.1, pp. 33–34 |
| div.3 | Underweighting, ad hoc, flown on the Shuttle and on Exploration Flight Test 1 of Orion. | NFBP §4.1, pp. 33–34 |
| div.6 | Force flag, reinitialisation and restarts. | NFBP §9.1–§9.2, p. 93 |
| div.7 | Repeats div.2 and div.6. | NFBP §4.1, pp. 33–34; §9.1, p. 93 |
| obs.1 | Definition of observability and the rank condition. | Åström and Murray §8.1, pp. 8-2 to 8-3, Theorem 8.1 |
| obs.2 | Observability matrix for constant matrices. | NFBP §1.1.3, p. 4, Eq. (1.25); Åström and Murray §8.1, p. 8-3, Eq. (8.4) |
| obs.3 | Vector in the null space: output identical to zero. | Åström and Murray §8.1, p. 8-3, proof of Theorem 8.1 |
| obs.4 | Information matrix for one vector, eigenvalue zero along the vector. | M&C §5.6.1, p. 213, Eq. (5.140) |
| obs.5 | Information matrix for two vectors. Factor 16 for equal sensors at 5° computed: 1/√(1 − cos 5°). | M&C §5.6.1, p. 213, Eq. (5.141) |
| obs.7 | Observability may vary with time; one vector sensor can be enough for a filter. | M&C §12.3.7.4, p. 469; §12.3, p. 450 |
| obs.8 | Consider states of the Schmidt–Kalman filter; the covariance is otherwise too optimistic. | NFBP §2.3.2, p. 27 |
| obs.9 | Repeats obs.2 and obs.8. | NFBP §1.1.3, p. 4, Eq. (1.25); §2.3.2, p. 27 |
| smooth.1 | Discrete algebraic Riccati equation, constant gain. | M&C §12.3.7.1, p. 466, Eqs. (12.131)–(12.133) |
| smooth.2 | Steady state for time-invariant systems; precomputed gain. | NFBP §1.1.3, p. 4; M&C §12.3.7.1, p. 466 |
| smooth.3 | Three types of smoothers, fixed interval most common. | M&C §12.3.7.3, p. 468 |
| smooth.4 | Rauch–Tung–Striebel smoother, initialised with the last filter estimate. | M&C §12.3.7.3, p. 468, Eqs. (12.138)–(12.139) |
| smooth.5 | Gain and covariance of the smoother; measurements needn't be stored. | M&C §12.3.7.3, p. 468, Eq. (12.139) |
| smooth.7 | Trajectory reconstruction, proxy for the truth, tuning; not for real time. | NFBP Ch. 10, p. 95; M&C §12.3.7.3, p. 468 |
| smooth.8 | Only states that are controllable from the process noise are affected by smoothing; constant biases aren't improved. | NFBP Ch. 10, p. 95 |
| smooth.9 | Repeats smooth.4 and smooth.5. | M&C §12.3.7.3, p. 468, Eqs. (12.138)–(12.139) |
| recap.1 | Repeats nees.1 to nis.2. | Chen et al. 2023, §III, pp. 6–7, Eqs. (7)–(14) |
| recap.2 | Repeats div.2 and obs.8. | NFBP §4.1, pp. 33–34; §2.3.2, p. 27 |

## Computed numbers

- Simulated approach: state distance and velocity, 200 m, −0.10 m/s, initial σ 5 m and 0.05 m/s, 60 measurements every 10 s with σ = 1 m, velocity noise 5 mm/s per step, 200 runs with a fixed seed. Averages after 200 s.
- 95 % limits of the average NEES of two states for 10, 50, 200, 1000 runs: 0.96–3.42, 1.48–2.59, 1.73–2.29, 1.88–2.13. 5 % of the single values are above 6.0.
- 95 % limits for the NIS over 60 measurements 0.68–1.39; correlation ±0.25.
- NEES, NIS, correlation: correct 2.0, 1.0, 0.0 (57 of 60 steps inside); σ_w 1 mm/s 25, 1.7, +0.3 (0.36 m calculated, 0.85 m real); σ_w 25 mm/s 1.0, 0.8, −0.2 (22 and 43 mm/s); σ_r 0.5 m NIS 3.7; σ_r 2 m NIS 0.3; offset of 3 m 59, 1.0, 0.0.
- 60 measurements detect σ_w = 1 mm/s with one of the two innovation tests in 62 % of the flights.
- Unknown velocity change of 0.3 m/s after 5 min: error up to 5 m without gating; with a threshold of 9, 28 of 30 measurements rejected, 83 m at the end, σ 5.7 m (one run).
- Steady state (1 %) after 18 measurements. Smoother: 0.52 m to 0.28 m, 12.6 mm/s to 6.3 mm/s, average NEES 2.0; the offset of 3 m remains.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L4_consistency.verification.md`.
