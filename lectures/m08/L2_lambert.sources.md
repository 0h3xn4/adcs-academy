# m08.L2 Lambert's problem: claims table (v8)

Lecture: `L2_lambert.py`, script: `L2_lambert.script.md` (78 passages, 44 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013. Printed page numbers.

**Izzo 2015** = D. Izzo, "Revisiting Lambert's problem", *Celestial Mechanics and Dynamical Astronomy* 121, 2015, doi 10.1007/s10569-014-9587-y (open copy: arXiv:1403.2705).

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Lambert first formed the solution in 1761; two positions and the time of flight. | Vallado §7.6, p. 467 |
| open.2 | Uses: initial orbit determination, rendezvous and intercept (p. 467), interplanetary transfers (p. 948). | Vallado §7.6, p. 467; Vallado §12.2.2, p. 948 |
| prob.1 | Two position vectors and the time of flight are known, the orbit between them is unknown. | Vallado §7.6, p. 467 |
| prob.2 | Similar to the Kepler problem, but the orbit is not yet known. | Vallado §7.6, p. 467 |
| prob.6 | Assumptions of the targeting problem: two-body dynamics, impulsive burns, the transfer must not pass through the Earth. | Vallado §7.7, p. 499 |
| prob.7 | Repeats prob.1. | Vallado §7.6, p. 467 |
| geo.1 | Eq. (7-33), cosine of the transfer angle. | Vallado §7.6, p. 469, Eq. (7-33) |
| geo.2 | Fig. 7-8, short and long way; one unique solution if the transfer method is specified. | Vallado §7.6, p. 468, Fig. 7-8 |
| geo.5 | At 180° the plane is not determined and most techniques fail. | Vallado §7.6, p. 468 |
| geo.7 | Lambert's theorem in the words of Battin: a, the sum of the distances, the chord. | Vallado §7.6.1, p. 470 |
| geo.8 | Orbits with a smaller semi-major axis don't have enough energy. | Vallado §7.6.1, pp. 470 and 472 |
| geo.9 | Repeats geo.1, geo.2 and geo.5. | Vallado §7.6, pp. 468–469 |
| uni.1 | A universal approach is needed for all types of orbits. | Vallado §2.2.4, p. 58 |
| uni.2 | Sundman 1912; Eq. (2-40), the rate of χ is √μ/r. | Vallado §2.2.4, p. 58, Eq. (2-40) |
| uni.3 | χ/√a = ΔE. The number is computed. | Vallado §2.2.4, p. 62 |
| uni.4 | α is valid for all orbits; signs in Algorithm 8. | Vallado §2.3, p. 93 |
| uni.5 | ψ = χ²/a (z in the lecture). | Vallado §2.2.4, p. 62 |
| uni.6 | c₂ and c₃ (C and S in the lecture) for positive and negative ψ; ½ and ⅙ at zero. | Vallado §2.2.4, pp. 62–63, Eq. (2-49) |
| uni.7 | Smooth transition over all ranges of ψ. The figure is computed. | Vallado §2.2.4, p. 63 |
| uni.8 | Repeats uni.2 to uni.7. | Vallado §2.2.4, pp. 58–63 |
| num.4 | Algorithm 1 uses ½ and ⅙ between −10⁻⁶ and 10⁻⁶. The number of digits is computed. | Vallado §2.2.4, p. 63 |
| prop.1 | Eq. (2-50), first line, with ψ = αχ². | Vallado §2.2.4, p. 62, Eq. (2-50) |
| prop.2 | Algorithm 8: Newton step, divided by r. | Vallado §2.3, pp. 93–94 |
| prop.4 | r = f r₀ + g v₀. The numbers are computed. | Vallado §2.3, p. 94 |
| prop.5 | Rates of f and g; Eq. (2-63), f ġ − ḟ g = 1 from the angular momentum. | Vallado §2.3.1, pp. 83–84, Eq. (2-63) |
| prop.8 | Repeats prop.1 to prop.5. | Vallado §2.3, pp. 93–94 |
| sol.1 | The new variables turn the problem into a search over ψ. | Vallado §7.6.4, pp. 490–491 |
| sol.2 | Definitions of y and A. | Vallado §7.6.4, p. 490, Eq. (7-59) |
| sol.3 | Time equation and Fig. 7-13: hyperbolic for negative ψ, parabolic at zero, elliptical for positive ψ. The figure of the lecture is computed. | Vallado §7.6.4, pp. 491–492, Fig. 7-13 |
| sol.5 | Algorithm 58 moves the lower limit until y > 0 (only for A > 0). | Vallado §7.6.4, p. 493 |
| sol.6 | Bisection works for all types of orbits. The numbers of steps are computed. | Vallado §7.6.4, pp. 491–493 |
| sol.7 | Newton works on most problems and fails to converge on many difficult (hyperbolic) orbits. The example is computed. | Vallado §7.6.4, p. 491 |
| sol.8 | A very good first estimate; two iterations for the case of a single revolution (no complete revolution in the words of the lecture). | Izzo 2015, abstract |
| sol.9 | Fig. 7-9: elliptical transfers with one and more revolutions, minimum time. The numbers are computed. | Vallado §7.6, p. 469, Fig. 7-9 |
| sol.10 | f, g and ġ as functions of y. | Vallado §7.6.4, p. 491 |
| sol.11 | Repeats sol.1 to sol.7. | Vallado §7.6.4, pp. 490–493 |
| map.1 | Patched conics: positions of the planets at departure and arrival, Lambert's problem around the Sun. | Vallado §12.2.2, p. 948 |
| map.2 | v∞ at both planets; c₃ = v∞², twice the energy, target of launch vehicles. | Vallado §12.2.2, pp. 948–950 |
| map.3 | Porkchop plots: departure and arrival date, name. | Vallado §12.3, p. 954 |
| map.9 | Repeats map.2 and map.3; two local minima each for c₃ and for v∞. | Vallado §12.3, pp. 954–956 |
| ver.5 | Two-body dynamics is a considerable simplification, perturbations matter for long times of flight. The numbers are computed. | Vallado §7.7, p. 499 |
| recap.1 | Repeats geo.2 and geo.5. | Vallado §7.6, pp. 467–468 |
| recap.2 | Repeats uni.2 to uni.8 and sol.1. | Vallado §2.2.4, pp. 58–63; Vallado §7.6.4, pp. 490–493 |
| recap.3 | Repeats map.3. | Vallado §12.3, p. 954 |

## Computed numbers

- μ = 398 600.4418 km³/s², R = 6378.137 km. Example (chosen): 560 km circular to a point at 2000 km, 120° ahead in the plane.
- 20, 25, 30, 35, 60 min: sum of both burns 11.74, 6.79, 3.44, 1.287, 5.78 km/s; lowest altitude on the arc −812, −244, 270, 560, 560 km. Long way: 35 min −2930 km; 90 min 1.72 km/s.
- 179° in 45 min: target 0.5° outside the plane gives a tilt of 26.6° and 3.80 instead of 1.32 km/s.
- 35 min: χ = 166.642262, 176.921591, 176.854038, 176.854035 √km, z = 3.9312, f = −0.606, g = 901.3 s. Parabola 20.88 min; y = 0 at z = −6.99. Bisection 33 steps, Newton 4 (tolerance 1 µs). 1 min: the second Newton step reaches z = −7.06.
- 3 h: no revolution a = 11 624 km; one revolution 9345 km (perigee 285 km) and 7576 km. One revolution is possible above 145.4 min.
- C(z) in double precision: 0.499999996961 (10⁻⁸), 0.500044450291 (10⁻¹²), 0 (10⁻¹⁶); cosh overflows above 710.47.
- Flattening of the Earth, inclination 50°, start at the node: miss 18.27 km, 20.2 m, below 1 mm; 10.52 m/s. Largest sensitivity 4.86 km per m/s. Hohmann 0.681 km/s, 55.6 min.
- Earth to Mars: positions of the planets from Astropy (ERFA), table `L2_earth_mars_2028.csv`. Short way 2028-12-10 to 2029-07-20 (222 days): C₃ 9.02 km²/s², 4.88 km/s. Long way 2028-11-29 to 2029-10-10 (315 days): 8.99 and 3.16. 2028-11-20 to 2029-09-17: 9.26 and 2.97. Arrival 2029-09-21: below 10.3 from 14 November to 4 December.
- NOT in the lecture: the semi-major axis of the minimum-energy transfer, the terms of the series, the step from f and g to the velocities, the injection from a parking orbit, the reason of the ridge.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L2_lambert.verification.md`.
