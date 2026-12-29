# m08.L5 Relative motion and Monte Carlo: claims table (v8)

Lecture: `L5_relative_motion_mc.py`, script: `L5_relative_motion_mc.script.md` (69 passages, 41 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013. Printed page numbers.
**Hanson & Beard 2010** = J. M. Hanson, B. B. Beard, "Applying Monte Carlo Simulation to Launch Vehicle Design and Requirements Analysis", NASA/TP-2010-216447.
**NASA TM-78668** = W. I. Hall, "An Introduction to Shuttle/LDEF Retrieval Operations: The R-bar Approach Option", 1978.
**NASA SP-4203** = B. C. Hacker, J. M. Grimwood, "On the Shoulders of Titans: A History of Project Gemini", 1977.
**Vazquez et al. 2015** = R. Vazquez, F. Gavilan, E. F. Camacho, "Pulse-Width Predictive Control for LTV Systems with Application to Spacecraft Rendezvous", arXiv:1511.00869.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.2 | Hill's equations: motion of the interceptor relative to the target. | Vallado §6.8, pp. 388–389 |
| open.3 | The thrust profile is never ideal. | Vallado §8.6.5, p. 591 |
| frame.1 | Target and interceptor. The names chief and deputy are from the lesson. | Vallado §6.8, pp. 388–389 |
| frame.2 | R along the position vector, S in the local horizontal, W normal to the plane. The lesson names them R, I, C. | Vallado §6.8, Fig. 6-25, p. 389 |
| frame.3 | Clohessy and Wiltshire: R and S switched, S opposite to the motion (p. 389). Shuttle LVLH: +Z to the centre of the Earth, +X along the travel (p. 12). | Vallado §6.8, footnote, p. 389; NASA TM-78668, p. 12 |
| frame.4 | Eq. (3-25), v_I = v_Rot + ω × r_Rot, written for the relative vector. | Vallado §3.4.2, Eq. (3-25), p. 167 |
| frame.7 | Repeats frame.2 and frame.4. | Vallado §3.4.2, p. 167; Vallado §6.8, p. 389 |
| cw.1 | Derivation of Hill's or the Clohessy-Wiltshire equations for near-circular orbits. | Vallado §6.8, pp. 389–393 |
| cw.2 | Eq. (6-61); 2ω terms are Coriolis accelerations. | Vallado §6.8, Eq. (6-61), p. 393 |
| cw.3 | 3ω²x term in the radial equation. The value is computed. | Vallado §6.8, Eq. (6-61), p. 393 |
| cw.4 | The z equation is a harmonic oscillation, not coupled with x and y. | Vallado §6.8.1, p. 393 |
| cw.6 | Assumptions 1, 4 and 5. | Vallado §6.8.2, p. 411 |
| cw.7 | Repeats cw.2 to cw.4. | Vallado §6.8, Eq. (6-61), p. 393 |
| sol.1 | The higher satellite moves backward, the lower one forward; straight lines for circular orbits. | Vallado §6.8.2, p. 401 |
| sol.4 | Larger semi-major axis, longer period (p. 401). Gemini IV: the attempts to reach the booster failed, one must first go lower (p. 248). | Vallado §6.8.2, p. 401; NASA SP-4203, p. 248 |
| sol.5 | Eq. (6-64): semi-axes C (radial) and 2C (in-track). | Vallado §6.8.2, Eq. (6-64), p. 400 |
| sol.6 | Station keeping below the target isn't natural and needs thrust; on V-bar the acceleration is zero (p. 37). | NASA TM-78668, pp. 37 and 41 |
| sol.7 | Repeats sol.1 to sol.5. | Vallado §6.8.2, pp. 400–401 |
| aim.2 | Required velocity for a rendezvous, Eq. (6-66). The lesson solves it with blocks of the matrix. | Vallado §6.8.2, pp. 408–410 |
| aim.3 | First burn to the required velocity, second burn cancels the arrival velocity. | Vallado §6.8.2, pp. 408–410 |
| aim.7 | Repeats aim.2 and aim.3. | Vallado §6.8.2, pp. 408–410 |
| safe.4 | Orbital mechanics forces brake the final closing velocity, no plume towards the target (pp. 3–4); the forces drive the Orbiter away (p. 5). | NASA TM-78668, pp. 3–5 |
| safe.7 | Tschauner-Hempel equations with explicit transition matrix for eccentric orbits (pp. 1 and 3); comparison with complete force models (p. 411). | Vazquez et al. 2015, pp. 1–3; Vallado §6.8.3, p. 411 |
| safe.8 | Assumptions of the linear model. | Vallado §6.8.2, p. 411 |
| exe.1 | The thrust profile is never ideal. The two kinds of errors are the model of the lesson. | Vallado §8.6.5, p. 591 |
| exe.3 | P = ΦPΦᵀ + Q (p. 781), propagation of the covariance (p. 825). Here only the block from velocity to position, Q = 0. | Vallado §10.6, p. 781, Eq. (10-29); Vallado §10.8.4, p. 825 |
| exe.6 | Repeats exe.3. | Vallado §10.8.4, p. 825 |
| mc.1 | Monte Carlo: random numbers for a process that is too complicated to evaluate directly. | Hanson & Beard 2010, §1, p. 1 |
| mc.6 | Two small trajectory adjustments 12 and 24 minutes after the terminal phase initiation. | NASA TM-78668, p. 10 |
| mc.8 | All effects important to the outcome must be included, otherwise the results are wrong (p. 9); no trajectory is free of errors because burns use navigated states (TM, p. 9). | Hanson & Beard 2010, §2, p. 9; NASA TM-78668, p. 9 |
| mc.9 | Repeats mc.1 and mc.8. | Hanson & Beard 2010, §1, p. 1; Hanson & Beard 2010, §2, p. 9 |
| runs.1 | The uncertainty goes as 1/√N, four times the samples for double accuracy. | Hanson & Beard 2010, §1, p. 2; Hanson & Beard 2010, §4.1, p. 21 |
| runs.2 | Percentiles from a sample underestimate the population value and carry a risk; order statistics. | Hanson & Beard 2010, App. B.3, pp. 66–68 |
| runs.4 | Eq. (26), probability of zero events in N trials. The numbers are computed. | Hanson & Beard 2010, App. A.4.1, p. 54, Eq. (26) |
| runs.5 | Upper bound of the probability for zero events and an accepted risk. The rule itself isn't said. | Hanson & Beard 2010, App. A.4.1, p. 54, Eq. (26) |
| runs.6 | N = 2000 samples is a typical practice for launch vehicles, connected with the 99.865 % success rate and the consumer risk. | Hanson & Beard 2010, §4.1, p. 24 |
| runs.7 | The sequence can be repeated with the same seed. | Hanson & Beard 2010, §4.5, pp. 29–30 |
| runs.8 | Repeats runs.1 and runs.5. | Hanson & Beard 2010, §4.1, p. 21 |
| recap.1 | Repeats cw.1 and sol.1. | Vallado §6.8, pp. 389–393 |
| recap.2 | Repeats aim.2 and safe.8. | Vallado §6.8.2, pp. 408–411 |
| recap.3 | Repeats mc.8. | Hanson & Beard 2010, §2, p. 9 |

## Computed numbers

- μ = 398 600.4418 km³/s², R = 6378.137 km. Chief (chosen): circular, 520 km, period 95.03 min, n = 1.10197·10⁻³ rad/s.
- 1 km apart on the same orbit: 1.102 m/s. 3n² · 1 km = 3.64 mm/s². Release 200 m above at rest: −7.54 km after one revolution. 4 km behind, +0.5 m/s: +217 m, then −8.55 km.
- Transfer from −4000 m to −300 m: 19.0 min 7.04 m/s, 42 min 2.53 m/s (first manoeuvre −1.2615 radial, +0.1163 in-track, 1.267 m/s), 47.5 min 2.04 m/s, 76 min 0.689 m/s; lowest point −953 m. Without the second manoeuvre: 47.5 min closed; 76 min +3.34 km per revolution, 618 m below the chief after 1.25 revolutions.
- Nonlinear two-body motion of both satellites: error 13.9 m from 4 km, 342 m from 20 km; eccentricity 0.001: up to 39.7 m, 0.01: up to 273 m (13 positions in the orbit); J₂ 8.1 m.
- Execution errors 1 % and 0.5° per axis: 12.7 and 11.1 mm/s; linear covariance 38.98 m radial, 81.43 m in-track, correlation −0.891.
- Monte Carlo, 1000 runs (seed 85), nonlinear: 37.9 m, 78.9 m, mean −316.0 m in-track, 70 runs closer than 200 m, none closer than 117 m. Two million linear runs: 0.021 % closer than 100 m.
- Correction after 21 min: mean about 4.8 cm/s with perfect navigation (0.9 and 0.8 m remain), 5.0 cm/s with 5 m and 5 mm/s per axis (19.3 and 15.1 m).
- Deviation from the mean, 99 %: 229 m; 5 to 95 % of 1000 campaigns (linear): about 180–260 m (100 runs), 213–245 m (1000), 224–234 m (10 000).
- NOT in the lecture: the solution x(t), the condition without drift, the drift for a given height, the cross-track solution, the covariance of the execution errors, the standard error of a probability, the number of runs for zero failures.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L5_relative_motion_mc.verification.md`.
