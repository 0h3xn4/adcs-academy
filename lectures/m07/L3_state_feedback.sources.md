# m07.L3 State feedback: claims table (v8)

Lecture: `L3_state_feedback.py`, script: `L3_state_feedback.script.md` (77 passages, 50 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**FBS** = K. J. Åström and R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition v3.1.5, 2020. Page numbers are chapter-page.
**Kashyap and Lessard 2023** = M. Kashyap and L. Lessard, "Guaranteed Stability Margins for Decentralized Linear Quadratic Regulators", arXiv:2304.07576, 2023. Pages of the PDF.
**Müllhaupt 2023** = P. Müllhaupt, "A quotient framework for single-input pole placement and associated algorithms", arXiv:2311.05750, 2023. Pages of the PDF.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| state.1 | u = −Kx; the negative sign is a convention. | FBS §7.2, p. 7-10, Eq. (7.10) |
| state.2 | dx/dt = (A − BK)x; the eigenvalues determine the closed loop. | FBS §7.2, pp. 7-10 to 7-11, Eq. (7.11) |
| state.6 | Feedforward gain k_f for the correct steady-state output. | FBS §7.2, pp. 7-10 to 7-11 |
| state.7 | Repeats state.1 and state.2. | FBS §7.2, pp. 7-10 to 7-11 |
| reach.1 | Definition of a reachable linear system. | FBS §7.1, p. 7-2, Definition 7.1 |
| reach.2 | Reachable if and only if [B AB … A^{n−1}B] has full rank. | FBS §7.1, p. 7-4, Eq. (7.3) and Theorem 7.1 |
| reach.4 | Two identical systems with the same input can't be made to do something different. The satellite with arrays is an own example. | FBS §7.1, p. 7-6 |
| reach.6 | Stabilizable if and only if the unreachable part is stable. | FBS §14.1, pp. 14-2 to 14-3 |
| reach.8 | The size of the input can be very large when the time is short. | FBS §7.1, p. 7-4 |
| reach.9 | Repeats reach.2 and reach.6. | FBS §7.1, p. 7-4, Theorem 7.1; FBS §14.1, p. 14-3 |
| place.1 | Eigenvalue assignment for a reachable system with one input. | FBS §7.2, p. 7-15, Theorem 7.3 |
| place.2 | Unique solution for one input; Ackermann's formula K = e_nᵀ W_c⁻¹ Φ(A). | Müllhaupt 2023, §3, p. 15, Theorem 2; Müllhaupt 2023, §1, p. 4 |
| place.3 | For systems of high order, other algorithms are better conditioned. | FBS §7.2, p. 7-15 |
| place.5 | Large eigenvalues require large control signals. The numbers are computed. | FBS §7.3, p. 7-22 |
| place.6 | It can be difficult to decide where to place the eigenvalues, especially for higher dimensions. | FBS §7.3, p. 7-24 |
| place.8 | Repeats place.1 and place.5. | FBS §7.2, p. 7-15; FBS §7.3, p. 7-22 |
| lqr.1 | Quadratic cost function, balance between convergence and cost of the control. | FBS §7.5, p. 7-28, Eq. (7.29) |
| lqr.2 | K = R⁻¹BᵀP with the algebraic Riccati equation and its stabilising solution. | FBS §7.5, pp. 7-28 to 7-29, Eqs. (7.30) and (7.33) |
| lqr.3 | Unique stabilising solution if (A, B) is stabilizable, (Q, A) detectable, Q ⪰ 0, R ≻ 0. | Kashyap and Lessard 2023, §2, p. 2, Proposition 1 |
| lqr.4 | Minimum cost x(0)ᵀ S x(0). The Lyapunov equation for other gains was checked numerically. | FBS Exercise 7.17, p. 7-36 |
| lqr.5 | Bryson's rule: inverse squares of the maxima, then modification. | FBS Exercise 7.16, p. 7-36 |
| lqr.7 | A higher weight of the input gives a more sluggish response. The numbers are computed. | FBS §7.5, p. 7-30, Fig. 7.13 |
| lqr.9 | The weights are chosen by the designer. | FBS §7.5, p. 7-29 |
| lqr.10 | Repeats lqr.1, lqr.2 and lqr.5. | FBS §7.5, pp. 7-28 to 7-29; FBS Exercise 7.16, p. 7-36 |
| robust.2 | Kalman inequality for one input: distance to −1 of at least 1. | Kashyap and Lessard 2023, §2, p. 2, Eq. (2) |
| robust.3 | Gain margin from 1/2 to infinity, phase margin at least 60°; several inputs with a (block) diagonal R. The example is computed. | Kashyap and Lessard 2023, §2, p. 2; FBS §13.4, p. 13-23 |
| robust.4 | Seemingly reasonable pole placement can give loops that aren't robust. The numbers are computed. | FBS §14.5, pp. 14-20 to 14-21 |
| robust.5 | Fast stable process poles: closed-loop poles slower than the process pole give a large sensitivity. | FBS §14.5, p. 14-21 |
| robust.7 | Repeats robust.3 to robust.5. | Kashyap and Lessard 2023, §2, p. 2; FBS §14.5, pp. 14-20 to 14-21 |
| integ.1 | State feedback needs an exact model for the correct steady state. The numbers are computed. | FBS §7.4, p. 7-24 |
| integ.2 | dz/dt = y − r as an additional state. | FBS §7.4, p. 7-25, Eq. (7.26) |
| integ.3 | u = −Kx − k_i z; dz/dt = 0 in the steady state, so y = r. | FBS §7.4, p. 7-25, Eq. (7.27) |
| integ.4 | Independent of A, B and K as long as the system is stable. The case of a wrong inertia is computed. | FBS §7.4, p. 7-25 |
| integ.7 | Repeats integ.2 to integ.4. | FBS §7.4, pp. 7-24 to 7-25 |
| obs.1 | Observer: estimate of the state from input and output. | FBS §8.2, p. 8-7 |
| obs.2 | dx̂/dt = Ax̂ + Bu + L(y − Cx̂). | FBS §8.2, p. 8-7, Eq. (8.8) |
| obs.3 | The error follows A − LC. | FBS §8.2, p. 8-7 |
| obs.4 | Duality; an observer with any poles exists for an observable system. | FBS §8.2, pp. 8-7 to 8-8, Eq. (8.9) and Theorem 8.2 |
| obs.5 | Observable if and only if the observability matrix has full rank. The example with arrays is computed. | FBS §8.1, pp. 8-2 to 8-3, Theorem 8.1 |
| obs.8 | The Kalman filter has the same structure, its gain follows from an optimisation. | FBS §13.4, p. 13-23 |
| obs.10 | Repeats obs.2 to obs.4. | FBS §8.2, pp. 8-7 to 8-8 |
| sep.1 | u = −Kx̂ with the observer, state dimension 2n. | FBS §8.3, p. 8-12, Eqs. (8.15) and (8.16) |
| sep.2 | Closed loop in the coordinates state and error; the characteristic polynomial is a product. | FBS §8.3, pp. 8-12 to 8-13, Eq. (8.18) and Theorem 8.3 |
| sep.3 | Separation principle; K depends on A and B, L on A and C. | FBS §8.3, p. 8-13 |
| sep.5 | No guaranteed margins for LQG (J. C. Doyle 1978, cited in both sources as a result; the year is from the reference list). | Kashyap and Lessard 2023, §2, p. 3; FBS §13.4, p. 13-23 |
| sep.8 | Evaluate the design with additional checks, because robustness isn't visible in the eigenvalues. | FBS §8.3, p. 8-13 |
| sep.9 | Repeats sep.2 and sep.5. | FBS §8.3, p. 8-13; Kashyap and Lessard 2023, §2, p. 3 |
| recap.1 | Repeats reach.2 and place.1. | FBS §7.1, p. 7-4, Theorem 7.1; FBS §7.2, p. 7-15 |
| recap.2 | Repeats lqr.1, robust.3 and integ.3. | FBS §7.5, p. 7-28; Kashyap and Lessard 2023, §2, p. 2; FBS §7.4, p. 7-25 |
| recap.3 | Repeats sep.3. | FBS §8.3, p. 8-13 |

## Computed numbers

- Pitch axis of the satellite of lecture 7.1: 30 kg·m², wheel lag 1.5 s, limit 20 mN·m (chosen). States: attitude, rate, torque of the wheel.
- Poles −0.1 ± 0.1j and −0.3: 45.4 s to 2 %, 5.2 mN·m, phase margin 38°. All poles × 2: 22.7 s, 37.7 mN·m. All poles / 2: phase margin 22°, gain margin 1.5.
- LQR with 1° and 20 mN·m (Bryson): 32.3 s, 20 mN·m, overshoot 4.7 %, phase margin 65°, tolerated delay 3.8 s. R × 100: 98 s, 2 mN·m. R / 100: 11.8 s, 200 mN·m, delay 1.3 s.
- Cost of the poles of section 3: 1.254 of the minimum, with factor 1.5: 1.003.
- Torque 100 µN·m: offset 25.4″; with an integral state (limit 20 °·s) peak 17.7″, below 2 % after about 92 s, overshoot 29.6 %.
- Observer with 3 and 6 times the poles of the regulator: rate error 2 % after 10.0 s and 4.6 s. Noise of a star tracker (5″, 10 Hz), factors 1, 3, 6, 10: rate 0.08 to 6.6 ″/s, command 0.006, 0.045, 0.20, 0.67 mN·m; phase margin 30°, 39°, 48°, 53°. Offset under the torque with factor 3: 34.8″.
- Body 22 kg·m² with two arrays of 4 kg·m², 1 rad/s, damping 0.005 (chosen): rank 4 of 6. Command of smallest energy that stops ± 0.1° in 60 s: 5.6 mN·m at 10 % and 25.5 mN·m at 2 % difference.
- NOT in the lecture: any gain as a number, the scalar LQR solution, the extended matrices, the matrix of the loop with an observer, the determinant of a controllability matrix.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L3_state_feedback.verification.md`.
