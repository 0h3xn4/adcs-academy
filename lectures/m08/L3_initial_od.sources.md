# m08.L3 Initial orbit determination: claims table (v8)

Lecture: `L3_initial_od.py`, script: `L3_initial_od.script.md` (70 passages, 42 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013. Printed page numbers.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Sensor sites produce raw data that must be processed into position and velocity vectors before the orbit is determined. | Vallado §7.1, p. 426 |
| open.2 | The initial nominal value must be near the global minimum, otherwise the iteration may diverge or converge on an incorrect value (p. 756); the nominal orbit comes from the techniques of Chapter 7 (p. 766). | Vallado §10.3, p. 756; Vallado §10.4, p. 766 |
| task.1 | The state vector requires six independent quantities. | Vallado §7.3, p. 433 |
| task.2 | Range, azimuth and elevation; angle rates are usually noisy (p. 426). Methods for three positions (p. 454). | Vallado §7.2, p. 426; Vallado §7.5, p. 454 |
| task.3 | Optical sensors take pictures; the comparison with known stars gives angles without range. | Vallado §7.3, p. 433 |
| task.6 | Repeats task.1 to task.3. | Vallado §7.3, p. 433; Vallado §7.5, p. 454 |
| gib.1 | Three nonzero, coplanar, time-sequential position vectors; the Gibbs solution is geometrical. | Vallado §7.5.1, p. 454 |
| gib.2 | Eq. (7-27); define the tolerance first; real data vary by as much as 2° or 3°. | Vallado §7.5.1, pp. 455 and 460, Eq. (7-27) |
| gib.3 | N, D and S of Algorithm 54. | Vallado §7.5.1, p. 460 |
| gib.4 | Middle velocity vector of Algorithm 54. | Vallado §7.5.1, pp. 459–460 |
| gib.6 | A wrong order gives erroneous results. The two cases are computed. | Vallado §7.5.1, p. 454 |
| gib.8 | Repeats gib.1 to gib.6. | Vallado §7.5.1, pp. 454–460 |
| hg.1 | Small angles cause numerical instability (p. 459); a pass gives hundreds of observations very close together (p. 461). | Vallado §7.5.1, p. 459; Vallado §7.5.2, p. 461 |
| hg.4 | Taylor series about the middle time, two-body motion for the accelerations (p. 465). | Vallado §7.5.2, pp. 461–465 |
| hg.5 | Algorithm 55. | Vallado §7.5.2, p. 466 |
| hg.7 | 3° may be acceptable, 70° gives erroneous results. The number of the example is computed. | Vallado §7.5.2, p. 462 |
| hg.8 | Repeats hg.1 to hg.7. | Vallado §7.5.2, pp. 461–466 |
| sel.1 | Crossover between 1° and 5°; below 1° Herrick-Gibbs, above 5° Gibbs. | Vallado §7.5.2, p. 467 |
| sel.7 | Repeats sel.1. | Vallado §7.5.2, p. 467 |
| look.1 | Topocentric right ascension and declination; large difference to geocentric values for low orbits. | Vallado §7.3, p. 434 |
| look.2 | Eq. (7-4). | Vallado §7.3, p. 434, Eq. (7-4) |
| look.3 | Eq. (7-5). | Vallado §7.3, p. 434, Eq. (7-5) |
| look.4 | Common reference frame (p. 434), site vectors in the ECI frame (p. 442). The distance is computed. | Vallado §7.3, p. 434; Vallado §7.3.2, p. 442 |
| look.6 | Three sets of angles give the six independent quantities. | Vallado §7.3.1, p. 435 |
| look.7 | Repeats look.2 and look.3. | Vallado §7.3, p. 434 |
| gau.1 | Ceres: Piazzi, 1 January 1801, about 9° of the orbit, the Sun; found again on 7 December 1801 near the prediction of Gauss. | Vallado §7.1, p. 425 |
| gau.2 | Eq. (7-14) with c₂ = −1. | Vallado §7.3.2, p. 439, Eq. (7-14) |
| gau.3 | r_i = f_i r₂ + g_i v₂ and the expressions for c₁ and c₃. The values are computed. | Vallado §7.3.2, p. 439 |
| gau.4 | Substitution of Eq. (7-5) into Eq. (7-14), linear system. | Vallado §7.3.2, pp. 439–441 |
| gau.5 | The matrix of the unit vectors can be inverted if it isn't singular. The angle is computed. | Vallado §7.3.2, p. 440 |
| gau.7 | Repeats gau.2 to gau.4. | Vallado §7.3.2, pp. 439–441 |
| iter.1 | Series form of f and g with u = μ/r₂³. | Vallado §7.3.2, p. 440 |
| iter.2 | ρ₂ = d₁ + d₂u and Eq. (7-6). | Vallado §7.3.2, p. 441 |
| iter.3 | Eq. (7-16), degree eight, powers 8, 6, 3 and 0. The root is computed. | Vallado §7.3.2, p. 441, Eq. (7-16) |
| iter.4 | Difficulty of the choice between the positive real roots. The example is computed. | Vallado §7.3.2, p. 441 |
| iter.6 | f and g functions instead of the series (after Prussing and Conway), repeat until the slant ranges converge. | Vallado §7.3.2, pp. 441–442 |
| iter.8 | Works best below about 60°, remarkably well at 10° or less (p. 439). The double-r iteration handles observations that are days apart (p. 443). | Vallado §7.3.2, p. 439 |
| iter.9 | Repeats iter.1 to iter.6. | Vallado §7.3.2, pp. 440–442 |
| qual.6 | Algorithm 66: initial vectors at several times, moved to a common epoch (p. 766); best suited for use with differential correction (p. 442). | Vallado §10.4, p. 766; Vallado §7.3.2, p. 442 |
| qual.8 | Seldom an exact answer, use with differential correction. | Vallado §7.3.2, p. 442 |
| recap.1 | Repeats gib.1 to hg.8. | Vallado §7.5.1, pp. 454–460; Vallado §7.5.2, pp. 461–467 |
| recap.2 | Repeats gau.2 to iter.6. | Vallado §7.3.2, pp. 439–442 |

## Computed numbers

- μ = 398 600.4418 km³/s². Radar example (chosen): a = 6945 km, e = 0.0025, i = 97.6°, positions with 20 m (1σ) in each axis.
- Gibbs, root mean square of the velocity error: 15 s 100 m/s, 60 s 6.2 m/s, 480 s 0.12 m/s. Herrick-Gibbs: 60 s 0.40 m/s, 480 s 11.3 m/s (also without noise). Without the gravity terms, 60 s: 5.46 m/s, with them 2.8 mm/s.
- Flattening (J₂), 60 s: Gibbs 10.2 m/s (1 to 10 m/s for other points of the orbit), Herrick-Gibbs 0.026 m/s. One time tag wrong by 0.1 s: 6.3 m/s. Herrick-Gibbs with 60 s: 62 km after one day.
- Exchanged positions: 3, 2, 1 gives −v₂; 2, 1, 3 gives −v₁.
- Telescope example (chosen): a = 7750 km, e = 0.008, i = 66°, telescope at 28.3° latitude on a sphere, images at −180, 0, 180 s: altitude 1310 km, arc 19.4°, movement of the telescope 73.7 km, c₁ = c₃ = 0.507, middle line of sight 0.84° from the plane of the others.
- First estimate: r₂ = 7677.6 km (true 7688.2), slant range −12.6 km, velocity 54 m/s; factor −0.56 per pass, 35 passes to 0.1 mm. a = 26 560 km, e = 0.7, images ±900 s: the loop diverges.
- Three roots: a = 42 164 km, i = 66°, images ±180 s: 24 531, 41 837 and 45 859 km.
- 2 arcseconds: ±180 s 0.9 km, 4.2 m/s, 100 km after one revolution, 36 arcseconds six minutes later; ±60 s 8 km, 35 m/s, 850 km.
- NOT in the lecture: the series of f and g, the result of the scalar products, the coefficients of the polynomial, the formula of the coplanarity angle, error curves over the angle, the choice of the root.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L3_initial_od.verification.md`.
