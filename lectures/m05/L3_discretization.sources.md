# m05.L3 From continuous to discrete models: claims table (v8)

Lecture: `L3_discretization.py`, script: `L3_discretization.script.md` (69 passages, 48 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014. Printed page numbers. They write F for A and Φ for F. Ref. 40 on p. 285 is C. F. van Loan, "Computing integrals involving the matrix exponential", IEEE Trans. Autom. Control AC-23(3), 396–404, 1978.
**NFBP** = J. R. Carpenter and C. N. D'Souza, *Navigation Filter Best Practices*, NASA/TP-2018-219822, 2018. Printed page numbers. They write B for G and S for Q_d.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Digital computers process sampled data; the lecture connects the differential equation and the discrete filter. | M&C §12.1.3, p. 434 |
| open.2 | Tuning without regard for the dynamics is invalidated by a change of the time step. | NFBP §2.2.3, p. 17 |
| cont.1 | Continuous linear model with input and noise. | M&C §12.1.3, p. 435, Eq. (12.44); NFBP §5.2.2, p. 44, Eq. (5.18) |
| cont.3 | A/D and D/A converters. | M&C §12.1.3, p. 434 |
| cont.4 | Discrete state-space model with Φ and Γ. | M&C §12.1.3, pp. 435–436, Eqs. (12.46)–(12.49) |
| cont.6 | Repeats cont.1 and cont.4. | M&C §12.1.3, pp. 435–436 |
| phi.1 | x(Δt) = e^(AΔt) x(0) for u = 0. | M&C §12.1.3, p. 435, Eqs. (12.46)–(12.47) |
| phi.2 | Series of the matrix exponential. | M&C §12.1.3, p. 436, Eq. (12.50) |
| phi.3 | Φ = [1, Δt; 0, 1]. | NFBP §5.1.2, p. 42, Eq. (5.9) |
| phi.4 | First-order approximation Φ ≈ I + AΔt, a poor choice for many applications. | NFBP §2.2.2, p. 16, Table 1; M&C §6.2.2, p. 251, Eq. (6.59a) |
| phi.6 | Largest steps for 1 % relative error over one revolution of a circular orbit: first order 0.125 s, second order without the change of A 1.0 s, second order 16 s. | NFBP §2.2.2, p. 16, Table 1 |
| phi.7 | Both properties follow from the definition of the matrix exponential. | M&C §12.1.3, p. 435, Eq. (12.47) |
| phi.8 | Repeats phi.1, phi.2 and phi.7. | M&C §12.1.3, pp. 435–436, Eqs. (12.47), (12.50) |
| zoh.1 | The zero-order hold keeps the sampled value constant during the interval. | M&C §12.1.3, pp. 434–435, Fig. 12.2 |
| zoh.2 | The integral with e^(A(Δt−τ)) and Γ. | M&C §12.1.3, p. 435, Eqs. (12.44)–(12.47) |
| zoh.5 | Γ is the integral in Eq. (12.47b); the form with the inverse of A follows only for an invertible A. | M&C §12.1.3, p. 435, Eq. (12.47) |
| zoh.6 | The input is constant during the interval, so its derivative is zero. | M&C §12.1.3, p. 435 |
| zoh.7 | Repeats zoh.1, zoh.2 and zoh.6. | M&C §12.1.3, p. 435, Eqs. (12.46)–(12.47) |
| psd.1 | E[w(t)] = 0 and E[w(t)w(τ)ᵀ] = Q δ(t − τ), Q is the power spectral density. | NFBP §1.1.1, pp. 1–2, Eqs. (1.3)–(1.5) |
| psd.2 | White noise isn't physically realisable, noise with finite bandwidth is. | NFBP §5.2.1, p. 43; §5.2.4, p. 45 |
| psd.3 | The covariance of the velocity grows linearly with time; variance of the random walk p + qt. | NFBP §2.2.3.1, p. 18; §5.2.1, p. 43, Eq. (5.13) |
| psd.4 | √q in m/s^(3/2) for an acceleration; gyro noise in rad/s^(1/2) and rad/s^(3/2). | NFBP §2.2.3.1, p. 18; M&C Example 6.1, p. 252 |
| psd.6 | The gyro sample is the rate averaged over Δt, the white noise contributes σ_v²/Δt. | M&C §4.7.1, pp. 144–146, Eqs. (4.32), (4.35), (4.50) |
| psd.8 | Repeats psd.1, psd.3 and psd.6. | NFBP §1.1.1, p. 2, Eq. (1.5); §5.2.1, p. 43, Eq. (5.13) |
| qd.1 | The discrete noise is the integral of the propagated continuous noise. | NFBP §1.1.5, p. 6, Eqs. (1.42)–(1.43) |
| qd.2 | One of the two integrals disappears because of the delta function. | NFBP §1.1.5, p. 6, Eq. (1.42); §2.2.3, p. 17, Eq. (2.44) |
| qd.4 | First-order approximation Q ≈ Δt G Q Gᵀ, often adequate. | M&C §6.2.2, p. 251, Eq. (6.59b) |
| qd.5 | Increments that are constant in an interval: S = Γ W Γᵀ. | NFBP §2.2.3, p. 17, Eq. (2.46) |
| qd.7 | A change of the time step requires a new tuning of W or of a fixed matrix. The numbers are computed. | NFBP §2.2.3, p. 17 |
| qd.8 | Repeats qd.2 and qd.7. | NFBP §1.1.5, p. 6, Eq. (1.42); §2.2.3, p. 17 |
| loan.1 | One matrix exponential of size 2n for the filter with 15 states; reference to van Loan (1978). | M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58); p. 285, ref. 40 |
| loan.2 | The matrix [−A, GQGᵀ; 0, Aᵀ] Δt. | M&C §6.2.2, p. 251, Eq. (6.56) |
| loan.3 | The blocks. The lecture doesn't say which block is which (task of the lesson). | M&C §6.2.2, p. 251, Eqs. (6.57)–(6.58) |
| loan.4 | Only valid for constant matrices, a good approximation for small Δt. | M&C §6.2.2, p. 251 |
| loan.7 | Repeats loan.2 to loan.4. | M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58) |
| err.1 | Gyro model with bias and two white noise processes. | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32) |
| err.2 | Random walk of the bias, its variance and discrete simulation; the variance conditioned on the measurements remains positive and the model is used often with regular measurements. | M&C §4.7.1, pp. 144–145, Eqs. (4.39)–(4.40); NFBP §5.2.1, pp. 43–44, Eqs. (5.12)–(5.15) |
| err.3 | The unconditional variance becomes infinite; overflow in a long gap or for an unobservable bias. | NFBP §5.2.1, p. 44 |
| err.4 | First-order Gauss–Markov process; the correlation fades to 1/e in the time τ. | NFBP §5.2.4, p. 45, Eq. (5.25) |
| err.5 | The Gauss–Markov variance approaches a finite value and mimics a random walk before. The curves are simulated. | NFBP §5.2.4, p. 45 |
| err.6 | Recommended as a best practice for bias modelling. The meaning of the parameters in the datasheet is a statement of the lecture. | NFBP §5.2.4, p. 45 |
| err.7 | All three processes have the form ẋ = Ax + Bw. | NFBP §5.2, pp. 43–45; M&C §6.2.2, p. 251 |
| err.8 | Repeats err.2 and err.4. | NFBP §5.2.1, p. 43; §5.2.4, p. 45 |
| ver.2 | Recursion P(t + Δt) = Φ P Φᵀ + S(Δt). | NFBP §5.2.2, p. 44, Eq. (5.22) |
| ver.6 | Process noise and tuning. | NFBP §2.2.3, p. 17 |
| ver.7 | Repeats ver.2 and open.2. | NFBP §2.2.3, p. 17; §5.2.2, p. 44, Eq. (5.22) |
| recap.1 | Repeats phi.1 and zoh.2. | M&C §12.1.3, p. 435, Eqs. (12.46)–(12.47) |
| recap.2 | Repeats qd.2 and loan.3. | NFBP §1.1.5, p. 6, Eq. (1.42); M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58) |

## Computed numbers

- One axis, 10 kg m², 20 mN m for 1 s: 0.115 deg/s²; from 0.5 deg and −0.1 deg/s to 0.457 deg and +0.015 deg/s; 0.400 deg without the effect in the same step.
- Vibration of 0.3 Hz, first order, Δt = 0.1 s: amplitude +1.8 % per step, factor 5.7 after 10 s.
- 16 s / 0.125 s = 128.
- Root of the spectral density 0.002 (deg/s)/√s: 0.02 deg/s after 100 s.
- σ of the angle after 100 s for steps of 0.1, 1 and 10 s, all models adjusted at 1 s: fixed matrix 3.7, 1.15, 0.34 deg; constant in a step 0.37, 1.15, 3.6 deg; integral 1.15 deg.
- Van Loan against a numerical integral (0.3 Hz, damping ratio 0.005, 0.5 s): relative difference below 10⁻¹⁰.
- Statistical error of a standard deviation from 400 runs: 3.5 %.
- Simulated curves (fixed seeds): random walks of psd.5, 400 cases of qd.3, five processes of err.5 with τ = 10 min.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L3_discretization.verification.md`.
