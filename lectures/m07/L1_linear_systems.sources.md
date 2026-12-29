# m07.L1 Linear systems: claims table (v8)

Lecture: `L1_linear_systems.py`, script: `L1_linear_systems.script.md` (78 passages, 46 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**FBS** = K. J. Åström and R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition v3.1.5, 2020. Page numbers are chapter-page.
**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014. Printed page numbers.
**Shi et al. 2021** = H.-J. M. Shi, Y. Xie, M. Q. Xuan and J. Nocedal, "Adaptive Finite-Difference Interval Estimation for Noisy Derivative-Free Optimization", arXiv:2110.06380, 2021. Pages of the PDF.
**Iott et al. 1985** = J. Iott, R. T. Haftka and H. M. Adelman, *Selecting Step Sizes in Sensitivity Analysis by Finite Differences*, NASA TM-86382, 1985. Printed page numbers.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.2 | The linearised system approximates the original one near the equilibrium point. | FBS §6.4, p. 6-30 |
| model.1 | State: variables that summarise the past for the prediction of the future. Model dx/dt = f(x, u), y = h(x, u). | FBS §3.2, p. 3-14; FBS §6.4, p. 6-29, Eq. (6.33) |
| model.2 | Gravity-gradient torque 3μ/R³ n × (I n); for a rotation about the pitch axis proportional to sin 2θ (own calculation, checked numerically). | M&C §3.3.6.1, p. 104, Eq. (3.155) |
| model.5 | Equilibrium point (x_e, u_e). | FBS §6.4, p. 6-30 |
| model.7 | Repeats model.1 and model.5. | FBS §6.4, pp. 6-29 to 6-30, Eq. (6.33) |
| lin.1 | New variables for the deviations. | FBS §6.4, p. 6-30 |
| lin.2 | Terms of higher order are neglected; dz/dt = A z + B v. | FBS §6.4, p. 6-30, Eqs. (6.34)–(6.35) |
| lin.3 | A = ∂f/∂x, B = ∂f/∂u, C = ∂h/∂x, D = ∂h/∂u at the equilibrium. | FBS §6.4, p. 6-30, Eq. (6.35) |
| lin.9 | Linearisation only near a solution; about a trajectory it gives a time-varying system. | FBS §6.4, p. 6-31 |
| lin.10 | Repeats lin.1 to lin.3. | FBS §6.4, p. 6-30, Eqs. (6.34)–(6.35) |
| diff.2 | Forward and central difference. | Shi et al. 2021, §1, p. 2, Eq. (1.2); §3, p. 9, Eq. (3.11) |
| diff.3 | Truncation errors φ″h/2 and φ‴h²/6. | Shi et al. 2021, §2, p. 4, Eq. (2.1); §3, p. 9 |
| diff.4 | Condition error inversely proportional to the step. | Iott et al. 1985, pp. 1–2, Eq. (3) |
| diff.6 | h_opt = 2√(ε/|φ″|). Iterations that stop early increase the condition error (Iott et al., p. 2). | Iott et al. 1985, p. 3, Eq. (7); Shi et al. 2021, §2, p. 4, Eq. (2.2) |
| diff.9 | Repeats diff.3 and diff.4. | Iott et al. 1985, pp. 1–2; Shi et al. 2021, §2, p. 4 |
| stab.1 | Diagonal form for different eigenvalues, each solution e^{λt} x(0). | FBS §5.3, p. 5-12 |
| stab.2 | Exponential signals with a real and an imaginary part. | FBS §9.2, p. 9-4, Fig. 9.2 |
| stab.3 | Asymptotically stable if and only if all real parts are strictly negative; unstable if any is strictly positive. | FBS §5.3, p. 5-13, Theorem 5.1 |
| stab.5 | q̈ = 0 has two eigenvalues at zero and unbounded solutions; the Jordan blocks decide. | FBS §5.3, p. 5-13; FBS §6.2, p. 6-11, Proposition 6.3 |
| stab.6 | The stability of the linear approximation implies local asymptotic stability; a positive real part means an unstable equilibrium. | FBS §5.4, p. 5-26, Theorem 5.3 |
| stab.8 | Repeats stab.3 and stab.6. | FBS §5.3, p. 5-13, Theorem 5.1; FBS §5.4, p. 5-26, Theorem 5.3 |
| disc.1 | x_{k+1} = Φ x_k + Γ u_k with a zero-order hold. | M&C §12.1.3, pp. 435–436, Eqs. (12.48)–(12.49) |
| disc.2 | Stable if all eigenvalues of Φ lie within the unit circle. | M&C §12.1.3, p. 436 |
| disc.3 | Φ = e^{FΔt}. | M&C §12.1.3, p. 435, Eq. (12.47a) |
| disc.7 | Repeats disc.2 and stab.3. | M&C §12.1.3, p. 436; FBS §5.3, p. 5-13 |
| tf.1 | Response to the exponential signal e^{st}. | FBS §9.1, p. 9-2; FBS §9.2, p. 9-3 |
| tf.2 | G(s) = C(sI − A)⁻¹B + D; ratio of the Laplace transforms for a zero initial state. | FBS §9.1, p. 9-2; FBS §9.2, p. 9-4, Eq. (9.4) |
| tf.3 | Poles are the roots of a(s) and eigenvalues of A; zeros block the exponential signal. | FBS §9.5, pp. 9-23 to 9-24 |
| tf.5 | G(0) = D − CA⁻¹B, steady-state value of the step response. | FBS §6.3, p. 6-20, Eq. (6.22); FBS §9.5, p. 9-23 |
| tf.6 | Frequency response G(iω). The number is computed. | FBS §9.1, p. 9-2, Eq. (9.1) |
| tf.7 | Cancellation of a pole and a zero is related to a lack of reachability or observability. | FBS §9.2, p. 9-13, Example 9.7; FBS §9.5, p. 9-27 |
| tf.10 | Repeats tf.2, tf.3 and tf.5. | FBS §9.2, p. 9-4, Eq. (9.4); FBS §9.5, pp. 9-23 to 9-24 |
| step.1 | Step input and step response. | FBS §6.3, p. 6-20 |
| step.2 | Rise time 10 % to 90 %, overshoot in percent of the final value, settling time 2 %. | FBS §6.3, p. 6-21, Fig. 6.9 |
| step.4 | For linear systems the values are independent of the size of the step. | FBS §6.3, p. 6-21 |
| step.8 | Repeats step.2. | FBS §6.3, p. 6-21, Fig. 6.9 |
| second.1 | Canonical second-order system (ω₀ in the book is ω_n here). | FBS §7.3, pp. 7-17 to 7-18, Eq. (7.22) |
| second.2 | λ = −ζω₀ ± ω₀√(ζ² − 1), ζ = −Re λ/|λ|. | FBS §7.3, p. 7-18; p. 7-21 |
| second.3 | Underdamped, critically damped and overdamped response. | FBS §7.3, p. 7-18 |
| second.4 | The overshoot depends only on ζ. Section only, because the page prints the result of the derivation. | FBS §7.3 |
| second.5 | T_s ≈ 4/(ζω₀). Section only, as above. The comparison is computed. | FBS §7.3 |
| second.7 | Dominant eigenvalues are the ones closest to the imaginary axis. | FBS §7.3, p. 7-21 |
| second.9 | Repeats second.1 to second.7. | FBS §7.3, pp. 7-17 to 7-21 |
| recap.1 | Repeats lin.2 and lin.3. | FBS §6.4, p. 6-30, Eqs. (6.34)–(6.35) |
| recap.2 | Repeats stab.3 and disc.2. | FBS §5.3, p. 5-13, Theorem 5.1; M&C §12.1.3, p. 436 |
| recap.3 | Repeats tf.3 and step.2. | FBS §9.5, pp. 9-23 to 9-24; FBS §6.3, p. 6-21 |

## Computed numbers

- Satellite of lecture 2.4: 24, 30, 12 kg·m², circular orbit at 550 km, damper 0.01 N·m·s (chosen). Largest gravity-gradient torque 21.6 µN·m, stiffness 43.2 µN·m/rad.
- Equilibrium angles, linear and correct: 5 µN·m 6.6° and 6.7°, 10 µN·m 13.3° and 13.8°, 20 µN·m 26.6° and 34.0°. At 21.6 µN·m the linear model gives 28.6°.
- Sudden torque: the satellite starts to rotate at 18.45 µN·m, 85.5 % of the static limit (numerical integration, damping included).
- Forward difference of the stiffness at 10.9°: error about 10⁻⁸ at a step of 10⁻⁸ rad; with six decimal places about 10⁻³ at 10⁻³.
- Distance of double precision numbers at 6,928 km: 0.93 nm, so an error of a 10 nm step of up to 4.7 %.
- Eigenvalues at 0°: −1.67·10⁻⁴ ± 1.188·10⁻³ j, period 88.2 min, decay by e in 100 min; at 90°: 1.044·10⁻³ and −1.378·10⁻³, growth by e in 16.0 min.
- Euler method, step 60 s, no damper: |λ| = 1.00259, amplitude + 28 % per orbit.
- Angle per torque 1.33°/(µN·m). Amplification at the orbital frequency 3.29.
- Attitude loop: I = 30, wheel delay 1.5 s, gains chosen for the example. Rise time 16.1 s, overshoot 12.8 %, settling time 54.6 s; damping gain − 6 %: 15.4 s, 15.8 %, 75.3 s. With the zero: 33.3 %. Poles −0.060 ± 0.093j and −0.547.
- Settling time divided by 4/(ζω_n) for ζ from 0.05 to 0.9: 0.70 to 1.08. Satellite: 24,000 s = 6.7 h = 4.2 orbits.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L1_linear_systems.verification.md`.
