# m09.L3 Fuel-optimal landing with convex optimisation: claims table (v8)

Lecture: `L3_convex_descent.py`, script: `L3_convex_descent.script.md` (74 passages, 51 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Malyuta Tutorial** = D. Malyuta, T. P. Reynolds, M. Szmuk, T. Lew, R. Bonalli, M. Pavone, B. Açıkmeşe, "Convex Optimization for Trajectory Generation", arXiv:2106.09125, 2021. Printed pages.
**Malyuta Survey** = D. Malyuta, Y. Yu, P. Elango, B. Açıkmeşe, "Advances in Trajectory Optimization for Space Vehicle Control", arXiv:2108.02335v2, 2021. Printed pages.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Polynomial guidance can't handle many constraints and isn't fuel optimal, because its cost penalises energy. | Malyuta Survey §3.1, p. 32 |
| open.2 | Deterministic bound on the computation for convex problems, not for general nonlinear ones (p. 3); convex optimisation in the Falcon 9 landing, flight tests with Masten (p. 44). | Malyuta Tutorial, pp. 3, 44 |
| open.3 | The convex relaxation finds the globally optimal solution of the original problem. | Malyuta Tutorial, p. 6 |
| prob.1 | Eq. (63b). | Malyuta Survey §3.1, Eq. (63b), p. 33 |
| prob.2 | Cost (63a), mass flow (63c); α = 1/(Isp g) is Eq. (96) of the Tutorial. | Malyuta Survey §3.1, Eqs. (63a), (63c), pp. 32–33 |
| prob.3 | Upper bound: performance of the engine; lower bound: combustion instability at small thrust. | Malyuta Tutorial, p. 8 |
| prob.4 | Glide slope as a cone (63e): sufficient elevation, no collision with terrain. The source measures the angle from the vertical, the lecture from the horizontal like the lesson. | Malyuta Survey §3.1, Eq. (63e), p. 33; Malyuta Tutorial, p. 10 |
| prob.8 | Problem (63), complete. | Malyuta Survey §3.1, Eq. (63), pp. 32–33 |
| convex.1 | Definition (2), intersections of convex sets are convex. | Malyuta Tutorial, p. 5, Eq. (2) |
| convex.2 | Definition (3). | Malyuta Tutorial, p. 5, Eq. (3) |
| convex.3 | Problem (4); equality constraints affine, therefore linear dynamics. | Malyuta Tutorial, pp. 5–6, Eq. (4) |
| convex.4 | Every local minimum is a global minimum. That infeasibility is detected is a property of the primal-dual solvers (used in the lecture's own runs). | Malyuta Tutorial, p. 6 |
| convex.5 | A few tens of iterations (p. 6), number of operations bounded by a polynomial (p. 3). | Malyuta Tutorial, pp. 3, 6 |
| convex.6 | The input set is an annulus (Fig. S1). | Malyuta Tutorial, p. 8, Fig. S1 |
| convex.7 | T/m is the nonlinearity in (97c). | Malyuta Tutorial, p. 45 |
| convex.8 | Repeats convex.4 to convex.7. | Malyuta Tutorial, pp. 3, 6 |
| relax.2 | Eq. (38). The source calls the slack σ, lesson and lecture Γ. | Malyuta Survey §2.3, p. 20, Eq. (38) |
| relax.3 | Eqs. (97a) and (97d). | Malyuta Tutorial, p. 45, Eq. (97) |
| relax.4 | The lifted set has one more dimension and is convex. | Malyuta Tutorial, p. 8, Fig. S1; Malyuta Survey, Fig. 4, p. 20 |
| relax.5 | Inputs with |u| < ρ_min are feasible for the relaxed set only; on the boundary the input is feasible. | Malyuta Tutorial, p. 8 |
| relax.6 | Proof with the maximum principle that the optimum lies on the boundary (Açıkmeşe and Ploen, 2007). | Malyuta Survey §2.3, pp. 20–21 |
| relax.7 | Conditions checked for the example; the glide slope may be active only at isolated instants. | Malyuta Tutorial, pp. 46–47 |
| relax.9 | Repeats relax.4 to relax.6. | Malyuta Survey §2.3, pp. 20–21 |
| mass.1 | The nonlinearity T/m is treated next. | Malyuta Tutorial, p. 45, Eq. (97c) |
| mass.2 | u = T/m (98). | Malyuta Tutorial, p. 45, Eq. (98) |
| mass.3 | Scaled slack (98), called ξ in the source, σ in the lesson. | Malyuta Tutorial, p. 45, Eq. (98) |
| mass.4 | z = ln m (98), Eq. (99). | Malyuta Tutorial, p. 45, Eq. (99) |
| mass.5 | The new variables linearise the dynamics; no approximation. | Malyuta Tutorial, p. 45, Eq. (99) |
| mass.6 | Largest final mass is equivalent to the least integral of the scaled slack. | Malyuta Tutorial, p. 45 |
| mass.7 | Eq. (100). | Malyuta Tutorial, p. 45, Eq. (100) |
| mass.8 | Repeats mass.2 to mass.7. | Malyuta Tutorial, p. 45, Eqs. (98)–(100) |
| bounds.1 | The lower bound in (100) is a convex exponential cone. | Malyuta Tutorial, p. 45, Eq. (100) |
| bounds.2 | The upper bound part is the only constraint that isn't convex. | Malyuta Tutorial, p. 45 |
| bounds.3 | "To keep the optimization problem an SOCP". | Malyuta Tutorial, p. 45 |
| bounds.4 | Eqs. (101), (102). Polynomials and reference aren't shown (D5, D6). | Malyuta Tutorial, pp. 45–46 |
| bounds.5 | Eq. (103); conservative, [45, Lemma 2] = Açıkmeşe and Ploen, 2007. | Malyuta Tutorial, p. 46, Eq. (103) |
| bounds.7 | Repeats bounds.4 and bounds.5. | Malyuta Tutorial, pp. 45–46 |
| disc.2 | With interpolated input, the discrete states match the continuous states at the nodes. | Malyuta Tutorial, p. 30 |
| disc.5 | Clipping, because constraints are imposed only at the nodes. | Malyuta Tutorial, p. 52 |
| disc.6 | More nodes or a larger keep-out zone against clipping. The number is computed. | Malyuta Tutorial, p. 52 |
| disc.7 | Repeats disc.2 and disc.5. | Malyuta Tutorial, pp. 30, 52 |
| time.1 | Search for the optimal flight time around the convex problem. | Malyuta Tutorial, p. 47 |
| time.5 | Golden search, unimodal cost function. 38 % follows from the golden ratio. | Malyuta Tutorial, p. 47 |
| time.7 | Repeats time.1 and time.5. | Malyuta Tutorial, p. 47 |
| sol.1 | Max-min-max profile, proved for 3 degrees of freedom. The times are computed. | Malyuta Survey §3.1, p. 33, Fig. 11 |
| sol.5 | Tilt constraint with the slack, Eqs. (95f) and (97g). The numbers are computed. | Malyuta Tutorial, p. 8, Eq. (9d), and p. 45, Eq. (95f) |
| sol.8 | 3-year, 7-flight campaign with Xombie; 100 ms on a 1.4 GHz Pentium M. | Malyuta Survey §3.1, p. 34 |
| sol.9 | No attitude constraints other than those on the thrust vector; simulation campaign needed; 6 degrees of freedom with sequential convex programming. | Malyuta Survey §3.1, pp. 34–35 |
| sol.10 | Repeats sol.1. | Malyuta Survey §3.1, p. 33 |
| recap.1 | Repeats relax.6 and mass.5. | Malyuta Survey §2.3, pp. 20–21; Malyuta Tutorial, p. 45 |
| recap.2 | Repeats time.5 and disc.5. | Malyuta Tutorial, pp. 47, 52 |

## Computed numbers

- Lander of lecture 9.2 (4000 kg, 20 kN, 320 s) with a lower thrust limit of 8 kN; start 3200 m, 2000 m, −35 and −45 m/s; gate 25 m, −1 m/s; glide slope 30° above the horizontal (elevation of the start 32.0°). Weight 6.48 kN.
- Optimum: 63.9 s, 223.4 kg (5.6 % of the mass); 20 kN until 3.4 s, 8 kN until 51.5 s, 20 kN until the end; contact with the glide slope at 19.6 s; largest inclination 46.9°; largest difference of |T| and Γ 0.05 N.
- Without the glide slope: 222.7 kg, 47 to 50 m below the limit (flat optimum). Without the lower limit: 214.9 kg, engine off for 28.4 s.
- Minimum-energy law, 65 s (its best flight time with at most 5 m/s²): 228.6 kg, thrust between 8 and 20 kN, 117 to 118 m below the glide slope.
- Inclination limited to 35°: 228.0 kg, 70 s.
- Flight times: no solution below 48.5 s; 55 s 233.8 kg; 80 s 236.5 kg; 100 s 268.1 kg. Golden-section search from 50 to 80 s to 0.5 s: 11 solutions.
- 12 intervals: 224.2 kg (+ 0.3 %), 1.8 m below the glide slope between the nodes; 80 intervals: 0.04 m. Unknowns 8 N + 5.
- Solver runs (cvxpy, Clarabel, one core of a server): 14 to 20 iterations; 3, 10 and 28 ms for 20, 60 and 160 intervals.
- Approximation of the limits at the end of the flight: 0.13 % (upper), 0.002 % (lower).
- Thrust 2 % low: 84 m too low if the acceleration profile is stored, 86 m if the thrust profile is stored. With a new solution every 5 s (plan with 8.4 to 19 kN and 30.5°): 3.0 m from the gate, 241 kg.
- NOT in the lecture: the Taylor polynomials (D5), the reference mass (D6), the two matrices of a step, a value of σ, a height on the glide slope, reasons for "infeasible".

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L3_convex_descent.verification.md`.
