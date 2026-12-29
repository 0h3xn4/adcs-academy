# m09.L1 Ascent guidance: claims table (v8)

Lecture: `L1_ascent_guidance.py`, script: `L1_ascent_guidance.script.md` (70 passages, 45 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Hanson et al. 1995** = J. M. Hanson, M. W. Shrader, C. A. Cruzen, "Ascent Guidance Comparisons", *J. Astronautical Sciences* 43(3), 1995, NTRS 19970022700.
**Mahajan & Condon 2025** = B. Mahajan, G. L. Condon, "Enhancements to Space Shuttle Powered Explicit Guidance for Planetary Ascent and Descent", AAS 25-844, NTRS 20250011251.
**Han et al. 2024** = S. Han, B.-U. Jo, K. Ho, "Terminal Soft Landing Guidance Law Using Analytic Gravity Turn Trajectory", arXiv:2409.01465.
**NASA TN D-6846** = F. V. Bennett, "Apollo Experience Report: Mission Planning for Lunar Module Descent and Ascent", 1972.
**Chapman 1958** = D. R. Chapman, "An Approximate Analytical Method for Studying Entry into Planetary Atmospheres", NACA TN 4276.
**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013. Printed page numbers.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Closed-loop guidance generates the attitude profile that the vehicle is to follow. The chain navigation, guidance, control is general knowledge. | Hanson et al. 1995, p. 308 |
| open.2 | Performance is the mass to orbit; load indicators are a constraint. | Hanson et al. 1995, pp. 307–308 |
| open.3 | Compute the thrust direction that minimises the propellant and achieves the target state. | Mahajan & Condon 2025, pp. 3–4 |
| phase.1 | Traditional: open-loop table of attitude commands, then closed-loop algorithm on the flight computer. | Hanson et al. 1995, p. 308 |
| phase.2 | Optimised on the ground with load constraints, winds and density (p. 308); no advantage of closed-loop atmospheric guidance (p. 324). | Hanson et al. 1995, pp. 308–309; Hanson et al. 1995, p. 324 |
| phase.3 | IGM (Saturn) and PEG (Shuttle), released after the bulk of the atmosphere. | Hanson et al. 1995, p. 310 |
| phase.4 | SLS uses PEG for core and upper stage, Orion for its powered flight in space; PEG is based on the linear tangent law. | Mahajan & Condon 2025, pp. 1–2 |
| phase.5 | Vertical rise for the terrain, ended 10 s after lift-off; the optimum takes off along the surface. | NASA TN D-6846, pp. 13–14 |
| phase.6 | Repeats phase.1 and phase.3. | Hanson et al. 1995, p. 308; Hanson et al. 1995, p. 310 |
| model.1 | γ is the flight-path angle, v the speed, x the downrange, z the height. θ is the thrust angle of the lesson. | Han et al. 2024, §II.A, p. 4 |
| model.2 | v̇ = g + (T/m) û; the flat planet has a constant gravity vector. | Mahajan & Condon 2025, Eq. (2), p. 3; Mahajan & Condon 2025, p. 5 |
| model.3 | ṁ = −T/c. The exhaust velocity is I_sp g₀. | Mahajan & Condon 2025, Eq. (3), p. 3; Vallado §6.7, p. 373 |
| model.5 | Moon: μ = 4902.799 km³/s², radius 1738.0 km. The orbit is computed. | Vallado, Table D-3, p. 1041 |
| model.6 | No throttling, because the down-range position isn't a target requirement. | NASA TN D-6846, p. 13 |
| model.7 | Repeats model.2 and model.3. | Mahajan & Condon 2025, Eqs. (2)–(3), p. 3 |
| turn.1 | Q-α is the product of dynamic pressure and angle of attack, the primary load indicator. | Hanson et al. 1995, p. 313 |
| turn.2 | With the thrust along the velocity, gravity alters the flight-path angle. | Han et al. 2024, §II.A, p. 4 |
| turn.3 | Eqs. (1a) and (1b), written for a descent with −T. For an ascent, the thrust has the other sign. | Han et al. 2024, Eqs. (1a)–(1b), p. 4 |
| turn.4 | Consequences of Eq. (1b). | Han et al. 2024, Eq. (1b), p. 4 |
| turn.5 | Exponential atmosphere of Table 8-4. The launcher is chosen. | Vallado, Table 8-4, p. 567 |
| turn.7 | Q-α that results from wind dispersions; wind-biased trajectories. The numbers are computed. | Hanson et al. 1995, pp. 313–314 |
| turn.9 | Repeats turn.2; zero angle of attack through the high dynamic pressure region. | Han et al. 2024, §II.A, p. 4; Hanson et al. 1995, p. 309 |
| best.1 | J = −m(t_f). With constant mass flow, this is the shortest time. | Mahajan & Condon 2025, Eq. (4), p. 4 |
| best.4 | Hamiltonian with costates, Eq. (5). The meaning of a costate is general knowledge. | Mahajan & Condon 2025, Eqs. (5)–(6), p. 4 |
| best.5 | Eq. (6), û opposite to λ_v. | Mahajan & Condon 2025, Eq. (6), p. 4 |
| best.6 | Constant gravity: λ_r is a constant vector. | Mahajan & Condon 2025, p. 5 |
| best.7 | Free downrange: the horizontal component of λ_r is zero. | Mahajan & Condon 2025, p. 6 |
| best.8 | Repeats best.5 to best.7. | Mahajan & Condon 2025, Eq. (6), p. 4; Mahajan & Condon 2025, pp. 5–6 |
| law.1 | Eq. (22), linear tangent law; optimal in vacuum over a flat Earth. | Mahajan & Condon 2025, Eq. (22), p. 6; Hanson et al. 1995, p. 319 |
| law.5 | Eqs. (16) and (22) don't contain the thrust. | Mahajan & Condon 2025, p. 6 |
| law.6 | Eq. (21), bilinear tangent; needed for fixed downrange, for example precise landing (p. 3) and aborts (p. 2). | Mahajan & Condon 2025, Eq. (21), p. 6; Mahajan & Condon 2025, p. 3 |
| law.7 | Repeats law.1 and law.6. | Mahajan & Condon 2025, Eqs. (21)–(22), p. 6 |
| aim.1 | Boundary value problem with as many conditions as unknowns; one less of each for a free downrange. | Mahajan & Condon 2025, pp. 6–7 |
| aim.7 | Repeats aim.1. | Mahajan & Condon 2025, pp. 6–7 |
| loop.1 | Closed-loop guidance responds to wind, thrust and navigation dispersions. | Hanson et al. 1995, p. 308 |
| loop.3 | Run repetitively, the Shuttle used 1.94 s. | Mahajan & Condon 2025, p. 2 |
| loop.8 | Repeats loop.3. | Hanson et al. 1995, p. 308; Mahajan & Condon 2025, p. 2 |
| round.1 | Vertical equation with g − u²/r. | Chapman 1958, Eq. (6), p. 11 |
| round.2 | Constants of the Moon. The percentages are computed. | Vallado, Table D-3, p. 1041 |
| round.4 | IGM and PEG run repetitively because of their simplifications. The numbers are computed. | Mahajan & Condon 2025, p. 2 |
| round.6 | PEG uses a more accurate prediction of the state at the final time. The comparison is computed. | Mahajan & Condon 2025, p. 2 |
| round.8 | Repeats round.1 and round.6. | Chapman 1958, Eq. (6), p. 11; Mahajan & Condon 2025, p. 2 |
| recap.1 | Repeats phase.1 and turn.2. | Hanson et al. 1995, pp. 308–310; Han et al. 2024, §II.A, p. 4 |
| recap.2 | Repeats law.1. | Mahajan & Condon 2025, p. 6 |
| recap.3 | Repeats loop.3. | Mahajan & Condon 2025, p. 2 |

## Computed numbers

- Lunar vehicle (chosen): 6000 kg, 20 kN, 320 s: 3.33 m/s² (2.05 lunar gravities), 6.0 m/s² after 420 s. Target 25 km × 100 km orbit at its lowest point: 1685 m/s.
- Flat Moon: angle 40.8° to 3.5°, burn 419.49 s, 2673.5 kg. Two directions (30.8° until 327.4 s, then 0°): 423.38 s, 2698.3 kg. Direct optimisation with 30 angles: 419.495 s, angles within 0.03°.
- First guess 45°, 0.001 1/s, 505.5 s: 100.4 km too high, 280 m/s too fast. One degree more at the start: +7.0 km, −16.7 m/s, +43.3 m/s; one second more: +6.0 m/s, −1.3 m/s.
- Round Moon: burn 416.60 s, 2655.1 kg; best cubic pitch programme 416.584 s (0.1 kg less). Thrust 2 % low, open loop: −4199 m, −43.7 m/s, −20.4 m/s, lowest point −97 km; repeated every 2 s, constant for the last 8 s: +0.8 m, −1.1 m/s, +0.2 m/s, 8.9 s longer, 2.7 kg.
- Flat solution over the round Moon: +17.4 km, +187 m/s; repeated: +61 m, +14.1 m/s, 25.9 kg; with gravity reduced by v²/r: +1.2 m, +0.4 m/s, 0.40 kg.
- One degree of flight-path angle at cutoff: lowest point 13.8 km. v²/r: 8.9 %, 35 %, 101 % of the lunar gravity.
- Small launcher (chosen): 30 t, 420 kN, 290 s, 2 m², drag coefficient 0.35, vertical for 10 s, burnout 140 s: 80.7 km and 53°, 61.6 km and 27°, 40.6 km and 9° for 0.5°, 1.0°, 1.5°. Highest pressure 26 kPa after 62 s at 10.56 km, 427 m/s; wind of 30 m/s: 3.6°.
- Gravity turn of the lunar vehicle at full thrust: level at 1685 m/s in 59.1 km, for a vertical rise of 2 to 30 s.
- NOT in the lecture: the rate of turn over a round planet, the tangent in terms of the costates, the history of Newton's method, constant or linear pitch with the burn time of the optimum, the difference of ideal and final velocity.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L1_ascent_guidance.verification.md`.
