# m09.L2 Powered descent guidance: claims table (v8)

Lecture: `L2_polynomial_descent.py`, script: `L2_polynomial_descent.script.md` (70 passages, 47 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Malyuta Survey** = D. Malyuta, Y. Yu, P. Elango, B. Açıkmeşe, "Advances in Trajectory Optimization for Space Vehicle Control", arXiv:2108.02335v2, 2021. Printed pages.
**Everett & Iyer 2020** = J. M. Everett, A. R. Iyer, "Path-Adaptive Guidance Algorithm Trades for a Two-Stage Lunar Descent Vehicle", NTRS 20230009339.
**NASA TN D-6846** = F. V. Bennett, "Apollo Experience Report: Mission Planning for Lunar Module Descent and Ascent", 1972.
**Kraft et al. 1970** = C. C. Kraft et al., "Development of Guidance-Monitoring Techniques and Guidance-Monitoring Experience During the Apollo 11 Lunar Descent", NASA TM X-58038.
**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Powered descent guidance spans the last few kilometres of altitude; soft and precise touchdown with the rocket engines. | Malyuta Survey §3.1, p. 30 |
| open.3 | Laws of Apollo are near fuel-optimal, simple, with flight heritage; compared for a new two-stage lander. | Everett & Iyer 2020, pp. 1–3 |
| phase.1 | Braking for efficiency, approach for the visibility, landing. | Kraft et al. 1970, p. 2; NASA TN D-6846, pp. 8–10 |
| phase.2 | Table I: 48,814 ft at ignition, high gate 8:26 at 7515 ft with 5375 of 6775 ft/s, low gate 10:06 at 512 ft, touchdown 11:54. | NASA TN D-6846, Table I, p. 9 |
| phase.3 | Maximum thrust for most of the phase, throttled in the final 2 minutes to control dispersions. | NASA TN D-6846, p. 8 |
| phase.4 | Quadratic law in both phases; switch of the targets at a time-to-go of 60 s (Kraft); same logic with new targets (TN, p. 7). | Kraft et al. 1970, pp. 2–3; NASA TN D-6846, p. 7 |
| phase.6 | Repeats phase.1 and phase.4. | Kraft et al. 1970, pp. 2–3 |
| model.1 | Uniform gravity vector, no other force. | Malyuta Survey §3.1, Eq. (59b), p. 31 |
| model.2 | r̈ = g + a. | Malyuta Survey §3.1, Eq. (59b), p. 31 |
| model.3 | The direction of the thrust command orients the vehicle by gimbal or jets, its magnitude sets the throttle. | NASA TN D-6846, p. 7 |
| model.6 | The accumulated velocity change is the integral of the thrust acceleration. | Vallado Eq. (6-42), p. 373 |
| model.7 | Boundary values of position and velocity. | Malyuta Survey §3.1, Eq. (59), p. 31 |
| zero.1 | Zero-effort terms compare the target with the prediction without thrust. | Malyuta Survey §3.1, Eq. (61), pp. 31–32 |
| zero.2 | Eq. (61a). | Malyuta Survey §3.1, Eq. (61a), pp. 31–32 |
| zero.3 | Eq. (61b). | Malyuta Survey §3.1, Eq. (61b), p. 32 |
| zero.7 | Repeats zero.2 and zero.3. | Malyuta Survey §3.1, Eq. (61), pp. 31–32 |
| law.1 | Eq. (59a), integral of aᵀa. In (59), the time is free too; here it's fixed first, as in the lesson. | Malyuta Survey §3.1, Eq. (59), p. 31 |
| law.2 | Affine acceleration profile; polynomial guidance family. Linear profile for each axis (Everett & Iyer). | Malyuta Survey §3.1, p. 32; Everett & Iyer 2020, p. 2 |
| law.3 | The two coefficient vectors follow analytically from the states and the known time. | Everett & Iyer 2020, p. 2 |
| law.4 | Form of Eq. (60). The coefficients aren't shown (D3). | Malyuta Survey §3.1, Eq. (60), p. 31 |
| law.5 | E-guidance; gains with t_go⁻² and t_go⁻¹. | Malyuta Survey §3.1, Eq. (60), p. 31 |
| law.7 | Solution of the minimum-control problem, not of the minimum-fuel problem, but near-optimal. The numbers are computed. | Everett & Iyer 2020, p. 3; Malyuta Survey §3.1, p. 32 |
| law.8 | Repeats law.2, law.4 and law.7. | Malyuta Survey §3.1, pp. 31–32 |
| loop.1 | Explicit guidance considers the target each time a command is generated. | Malyuta Survey §3.1, p. 31 |
| loop.3 | Inertial measurement (p. 4), radar updates of altitude and velocity only below certain altitudes (p. 8). | NASA TN D-6846, pp. 4 and 8 |
| loop.6 | Infinite commands when the time-to-go reaches zero. | NASA TN D-6846, p. 6 |
| loop.7 | Targets biased so that the conditions are reached earlier (p. 6); automatic vertical descent that nulls velocity errors, no position control. | NASA TN D-6846, p. 6; Kraft et al. 1970, pp. 2–3 |
| loop.8 | Repeats loop.1 and loop.6. | Malyuta Survey §3.1, p. 31; NASA TN D-6846, p. 6 |
| final.1 | A linear profile leaves the final pointing direction unconstrained. | Everett & Iyer 2020, p. 3 |
| final.2 | Quadratic profile with one more degree of freedom, fixed by the final acceleration. | Malyuta Survey §3.1, p. 32; NASA TN D-6846, p. 6 |
| final.3 | Form of Eq. (62). Final thrust −κg with κ ≥ 1 gives a vertical attitude. The coefficients aren't shown (D4). | Malyuta Survey §3.1, p. 32; Everett & Iyer 2020, p. 3 |
| final.4 | Landing point designator (p. 6), targets for visibility, redesignation with the hand controller (pp. 7 and 10). | NASA TN D-6846, pp. 6–7 and 10 |
| final.5 | No direct optimal control analogue, slightly less payload than the linear law. The numbers are computed. | Everett & Iyer 2020, p. 3 |
| final.6 | Tunable gain k_r: one value gives the linear law, another one Apollo guidance. | Everett & Iyer 2020, p. 4 |
| final.7 | Repeats final.2 and final.5. | Malyuta Survey §3.1, p. 32; Everett & Iyer 2020, p. 3 |
| time.1 | The flight time is a free variable of the problem. | Malyuta Survey §3.1, Eq. (59), p. 31 |
| time.7 | Quartic condition solved once and stepped down; or a loadable parameter from simulations; stability for dispersed starts must be tested. | Everett & Iyer 2020, p. 4 |
| time.8 | Repeats time.7; the other statements are computed. | Everett & Iyer 2020, p. 4 |
| limits.1 | Closed-form polynomial guidance can't handle many operational constraints. | Malyuta Survey §3.1, p. 32 |
| limits.2 | Throttle between 10 and 60 % of the design thrust, or the fixed maximum. | NASA TN D-6846, p. 4 |
| limits.4 | Redesignation costs more propellant the later it comes. The numbers are computed. | Kraft et al. 1970, p. 3 |
| limits.5 | Easier to fly long than short of the target. | Kraft et al. 1970, p. 3 |
| limits.8 | Problem (63) contains thrust bounds and glide slope; real-time algorithms are available. | Malyuta Survey §3.1, pp. 32–33 |
| limits.9 | Repeats limits.1. | Malyuta Survey §3.1, p. 32 |
| recap.1 | Repeats zero.2, zero.3 and law.2. | Malyuta Survey §3.1, pp. 31–32 |
| recap.2 | Repeats loop.7 and final.5. | NASA TN D-6846, p. 6; Everett & Iyer 2020, p. 3 |
| recap.3 | Repeats time.7 and limits.1. | Everett & Iyer 2020, p. 4; Malyuta Survey §3.1, p. 32 |

## Computed numbers

- Apollo 11, planned (Table I): 48,814 ft = 14.9 km, 7515 ft = 2.29 km, 512 ft = 156 m; 5375/6775 = 79 %.
- Lander (chosen): start 3200 m and 2400 m, −80 and −55 m/s; gate 25 m, 1 m/s downwards; 4000 kg, 20 kN = 5 m/s² = 3.1 lunar gravities (1.62 m/s²).
- Without thrust: impact after 30.2 s; prediction after 57.5 s: 1400 m beyond, 3466 m below.
- Linear profile 57.5 s: 170.2 m/s, magnitude 1.20 to 4.97 m/s², below 2 m/s² for 15.1 s, inclination 37.5° at the gate. Least velocity change with at most 5 m/s²: 164.9 m/s (flight time 52 s, dual problem of a discretised profile); the minimum-energy law needs 3.2 % more.
- Flight times: 35 s 224 m/s and 14.9 m/s²; 52 s 167 m/s and 6.2 m/s²; 100 s 231 m/s and 2.7 m/s², 1.5 to 1.6 m/s for each second.
- Altitude 60 m lower than assumed: stored profile ends 60 m low; feedback every 0.5 s reaches the gate, 170.4 m/s after a correction at 20 s; correction at 50 s: command from 4.4 to 10.3 m/s².
- Quadratic profile, final thrust 1.2 g upwards, 65 s: 188.2 m/s (+ 10.6 %).
- New target 300 m further, flight time selected again: + 8.7 m/s with 25 s left, + 15.7 m/s with 15 s left; 300 m closer with 15 s left: 45.25 s, + 58.0 m/s, lowest point −17 m.
- NOT in the lecture: the coefficients of both laws, the initial acceleration as a vector, a constant error of the thrust (experiment of the lesson), the velocity change of a hover, the integral of a linear profile that changes its sign.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L2_polynomial_descent.verification.md`.
