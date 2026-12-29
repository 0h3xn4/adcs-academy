# m07.L2 PID and loop shaping: claims table (v8)

Lecture: `L2_pid_loop_shaping.py`, script: `L2_pid_loop_shaping.script.md` (74 passages, 44 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**FBS** = K. J. Åström and R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition v3.1.5, 2020. Page numbers are chapter-page.
**Chen et al. 2026** = S. Chen, C. Liu, W. Yao, J. Wang, S. Guo, Z. Liu and J. Liu, "A Novel αβ-Approximation Method Based on Numerical Integration for Discretizing Continuous Systems", arXiv:2601.09549, 2026. Pages of the PDF.
**Parrish et al. 1976** = E. A. Parrish, G. Cook and E. S. McVey, *Real Time Flight Simulation Methodology*, NTRS 19760023114, 1976. Printed page numbers.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | PID control is by far the most common form of feedback in engineering systems. | FBS §11, p. 11-1 |
| loop.1 | Feedback loop with controller, plant, load disturbance and measurement noise. | FBS §10.1, p. 10-2; FBS §12.1, p. 12-2 |
| loop.2 | L = PC. A signal in the opened loop is multiplied by L. | FBS §10.1, p. 10-2 |
| loop.3 | S = 1/(1 + L). Disturbances are attenuated where |S| < 1 and amplified where |S| > 1. | FBS §12.1, p. 12-3, Eq. (12.2); FBS §12.2, p. 12-9 |
| loop.4 | T = L/(1 + L), S + T = 1. | FBS §12.1, p. 12-3, Table 12.1 and Eq. (12.2) |
| loop.5 | L large at low frequencies, small at high frequencies. | FBS §12.3, p. 12-13, Fig. 12.8 |
| loop.7 | Repeats loop.3 to loop.5. | FBS §12.1, p. 12-3; FBS §12.3, p. 12-13 |
| pid.1 | u = k_p e + k_i ∫e dt + k_d de/dt; transfer function k_p + k_i/s + k_d s. | FBS §11.1, p. 11-2, Eq. (11.1) |
| pid.4 | With integral action the error is zero if a steady state exists. Holds also for nonlinear systems. | FBS §11.1, p. 11-4 |
| pid.5 | The integrated error is inversely proportional to k_i. The numbers are computed. | FBS §11.1, p. 11-5 |
| pid.8 | Repeats pid.1 to pid.5. | FBS §11.1, pp. 11-1 to 11-5 |
| prac.1 | Derivative with a filter, T_f = (k_d/k_p)/N with N from 5 to 20. | FBS §11.5, p. 11-19 |
| prac.3 | Noise in the control signal causes wear of the actuator; fluctuations of the command should be a small part of its range. | FBS §12.2, pp. 12-10 to 12-11 |
| prac.4 | Error feedback of the derivative reacts to a step of the reference. The numbers are computed. | FBS §11.5, p. 11-20, Eq. (11.15) |
| prac.5 | Setpoint weighting: the response to disturbances and noise is unchanged. The number is computed. | FBS §11.5, p. 11-20 |
| prac.7 | Repeats prac.1 and prac.5. | FBS §11.5, pp. 11-19 to 11-20 |
| wind.1 | A saturated actuator is independent of the process output: the loop runs open. | FBS §11.4, p. 11-15 |
| wind.2 | Integrator windup. | FBS §11.4, p. 11-15 |
| wind.5 | Anti-windup with back-calculation, extra feedback path through k_aw. | FBS §11.4, pp. 11-16 to 11-17, Fig. 11.11 |
| wind.8 | Repeats wind.1 and wind.2. | FBS §11.4, pp. 11-15 to 11-16 |
| disc.1 | Read, calculate, send, then update the states, so that the delay is small. | FBS §11.5, p. 11-22 |
| disc.2 | Forward Euler, backward Euler and Tustin as substitutions of s. | Chen et al. 2026, §II-A, p. 2, Eq. (7); Table I, p. 4 |
| disc.3 | Images of the left half plane: half plane Re z < 1, disc with centre 1/2, unit disc. | Chen et al. 2026, §II-B, pp. 3–4, Eqs. (14)–(15) |
| disc.5 | Integral with a forward difference, derivative with a backward difference that is stable for every sampling time. | FBS §11.5, pp. 11-22 to 11-23, Eqs. (11.17)–(11.18) |
| disc.6 | Tustin distorts the frequency axis, pre-warping at one frequency. The number is computed. | Chen et al. 2026, §II-C, p. 4 |
| disc.7 | Exact sampling of a linear system with a piecewise constant input. | FBS §6.3, p. 6-27, Eq. (6.28) |
| disc.8 | The phase lag of the hold is more important than the discretisation method; it depends on the sampling rate. | Parrish et al. 1976, §1.0, p. 2 |
| disc.9 | Repeats disc.1, disc.3 and disc.5. | FBS §11.5, pp. 11-22 to 11-23; Chen et al. 2026, §II-B, pp. 3–4 |
| marg.1 | Oscillation if L(iω) = −1. Critical point of the Nyquist plot. | FBS §10.1, p. 10-2, Eq. (10.1); FBS §10.3, p. 10-15, Fig. 10.11 |
| marg.2 | Gain margin 1/|L(iω_pc)|. The number is computed. | FBS §10.3, p. 10-15, Eq. (10.5) |
| marg.3 | Phase margin 180° + arg L(iω_gc). The numbers are computed. | FBS §10.3, p. 10-15, Eq. (10.6) |
| marg.5 | Stability margin = shortest distance to −1 = 1/M_s. | FBS §10.3, p. 10-16; FBS §12.2, p. 12-10 |
| marg.6 | Reasonable values: phase margin 30° to 60°, gain margin 2 to 5, stability margin 0.5 to 0.8. The values of the example are computed. | FBS §10.3, p. 10-17 |
| marg.7 | Delay: gain 1, phase −ωτ. Delay margin: smallest delay that makes the system unstable. The formula is NOT shown (exam). | FBS §9.6, p. 9-35; FBS §10.3, p. 10-17 |
| marg.8 | Simplified Nyquist criterion for L without poles in the right half plane (except at the origin); general criterion with encirclements. | FBS §10.2, pp. 10-6 and 10-12, Theorems 10.1 and 10.3 |
| marg.9 | Repeats marg.2 to marg.6. | FBS §10.3, pp. 10-15 to 10-17 |
| shape.1 | Typical shape of the loop transfer function. | FBS §12.3, p. 12-13, Fig. 12.8 |
| shape.2 | The gain crossover frequency determines the attenuation of disturbances, the bandwidth and the response time. | FBS §12.3, p. 12-13, Fig. 12.8 |
| shape.8 | Repeats shape.1 and shape.2. | FBS §12.3, p. 12-13 |
| flex.2 | A system can have good gain and phase margins and a small stability margin. The numbers are computed. | FBS §10.3, p. 10-16 |
| flex.8 | Repeats flex.2 and marg.5. | FBS §10.3, p. 10-16; FBS §12.2, p. 12-10 |
| recap.1 | Repeats pid.1, prac.5 and wind.5. | FBS §11.1, p. 11-2; FBS §11.5, pp. 11-19 to 11-20; FBS §11.4, p. 11-16 |
| recap.2 | Repeats disc.3 and disc.8. | Chen et al. 2026, §II-B, pp. 3–4; Parrish et al. 1976, §1.0, p. 2 |
| recap.3 | Repeats marg.2 to marg.5 and shape.1. | FBS §10.3, pp. 10-15 to 10-17; FBS §12.3, p. 12-13 |

## Computed numbers

- Pitch axis of the satellite of lecture 7.1: 30 kg·m², wheel lag 1.5 s, k_p 0.3 N·m/rad, k_i 0.006, k_d 5 N·m·s/rad, filter 0.5 s, wheel limit 20 mN·m (chosen).
- |S| 0.005 at 0.01 rad/s, 1.35 at 0.3 rad/s; |T| 0.02 at 2 rad/s. Crossover 0.169 rad/s, phase margin 51°, gain margin 13.7, lower gain limit 0.131, M_s 1.35.
- Torque 100 µN·m: 69″ without integral, 57″ peak and < 0.1″ after 300 s with integral. Overshoot 24 % with and 0 without integral.
- Star tracker 5″ at 10 Hz: 1.72 and 0.22 mN·m (1σ). Step 1°: 150 mN·m with the derivative on the error (cycle 0.1 s), 5 mN·m on the measurement.
- Limit 20 mN·m: 30° step to 53°, 97 to 100 s saturated depending on the cycle; 60° step grows; with back-calculation (0.1 1/s) no overshoot.
- Discrete loop: cycle 1 s 42° and M_s 1.67, one cycle later 32° and 2.2, cycle 2 s with delay 13°, 1.4 and 5.7.
- Phase budget at the crossover: +70°, −1°, −4°, −14°, −19° = 32°.
- Solar array mode 1 rad/s, damping 0.005, coupling 0.4 (chosen): 51°, gain margin 5.0, last crossing 18°, M_s 3.6; with a notch at 1 rad/s 1.4.
- Tustin with 1 s: 1 rad/s appears at 0.927 rad/s.
- NOT in the lecture: gain crossover of the standard second-order loop, the pole mapped with Tustin or the hold, zero of a PI controller, equation of the discrete filter, formulas of the delay margin and of the pre-warping.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L2_pid_loop_shaping.verification.md`.
