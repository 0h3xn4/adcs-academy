# m08.L1 Impulsive manoeuvres and delta-v budgets: claims table (v8)

Lecture: `L1_impulsive_manoeuvres.py`, script: `L1_impulsive_manoeuvres.script.md` (70 passages, 35 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013. Printed page numbers.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Manoeuvres place satellites in the orbit of their mission. | Vallado §6.1, p. 318 |
| imp.1 | Same position immediately before and after the burn because of the instantaneous change of velocity. | Vallado §6.3, p. 321 |
| imp.2 | Real burns may last several minutes and need numerical integration; the impulsive assumption is valid if the burn is a small fraction of the period. | Vallado §6.1, p. 318; Vallado §7.7, p. 499 |
| imp.7 | Repeats imp.2. | Vallado §7.7, p. 499 |
| rocket.1 | Ideal rocket equation with g·I_sp as the factor of the logarithm. | Vallado §6.7.1, p. 373 |
| rocket.2 | Exhaust velocity g·I_sp. The three values of the specific impulse are assumptions of the lecture. | Vallado Example 6-13, p. 388 |
| rocket.7 | Repeats rocket.1. | Vallado §6.7.1, p. 373 |
| speed.1 | Vis-viva equation (1-22). | Vallado §1.3.3, p. 27, Eq. (1-22) |
| speed.2 | v = √(μ/r) for a circle. The two values are computed. | Vallado §6.3, p. 320 |
| speed.7 | Repeats speed.1. | Vallado §1.3.3, p. 27, Eq. (1-22) |
| hoh.1 | Hohmann (1925): minimum velocity change with two tangential burns; elliptical transfer between two circles. | Vallado §6.3.1, p. 322 |
| hoh.2 | a = (r_initial + r_final)/2. | Vallado §6.3.1, p. 323, Eq. (6-3) |
| hoh.3 | Both burns increase the velocity for a transfer to a higher orbit. | Vallado §6.3.1, p. 323, Fig. 6-4 |
| hoh.4 | Transfer time is half the period of the transfer orbit. | Vallado §6.3.1, p. 323, Eq. (6-3) |
| hoh.8 | The two-impulse transfer with the minimum velocity change is the Hohmann transfer. | Vallado §6.3.1, p. 323, Fig. 6-4 |
| hoh.9 | Repeats hoh.1, hoh.2 and hoh.8. | Vallado §6.3.1, pp. 322–323 |
| three.1 | Bi-elliptic transfer: three burns, the last one slows the satellite down. | Vallado §6.3.1, pp. 323–324, Fig. 6-5 |
| three.3 | Critical ratios 11.94 and 15.58 (both also computed). | Vallado §6.3.2, p. 330 |
| three.6 | Repeats three.3. | Vallado §6.3.2, p. 330 |
| plane.1 | Isosceles triangle of the velocities. | Vallado §6.4.2, p. 343 |
| plane.2 | Δv = 2 v sin(Δi/2) with a flight-path angle of zero; 60° costs the full speed. | Vallado §6.4.2, p. 343, Eq. (6-19) |
| plane.4 | The smaller the speed, the smaller the velocity change. The numbers are computed. | Vallado §6.4.2, p. 343 |
| plane.5 | An inclination-only change must occur at a node. | Vallado §6.4.2, p. 342, Fig. 6-10 |
| plane.7 | Repeats plane.4 and plane.5. | Vallado §6.4.2, pp. 342–343 |
| comb.1 | A combined manoeuvre reduces the total velocity change. | Vallado §6.5, p. 350 |
| comb.2 | Law of cosines with the angle Δi. | Vallado §6.5.1, p. 352, Eq. (6-31) |
| comb.5 | Table 6-3: 5 to 10 % of the change in the first burn; savings 4.52, 62.23 and 37.07 m/s. | Vallado §6.5.1, p. 354, Table 6-3 |
| comb.6 | Vector relation of Eq. (6-2). | Vallado §6.3, p. 321, Eq. (6-2) |
| comb.7 | Using a motor requires a direction. The angle of 12° is computed. | Vallado §6.3, p. 320 |
| comb.8 | Repeats comb.1 and comb.2. | Vallado §6.5, pp. 350–352 |
| budget.1 | A mission is designed with a fuel budget for its task and its lifetime. | Vallado §11.2, p. 851 |
| budget.9 | Repeats budget.1. | Vallado §11.2, p. 851 |
| recap.1 | Repeats imp.2 and rocket.1. | Vallado §7.7, p. 499; Vallado §6.7.1, p. 373 |
| recap.2 | Repeats hoh.8 and three.3. | Vallado §6.3.1, p. 323; Vallado §6.3.2, p. 330 |
| recap.3 | Repeats plane.4 and comb.1. | Vallado §6.4.2, p. 343; Vallado §6.5, p. 350 |

## Computed numbers

- μ = 3.986004418·10¹⁴ m³/s², R = 6378.137 km, g₀ = 9.80665 m/s². Two-body model.
- Earth observation satellite (chosen): 200 kg at launch, 180 kg dry, 10 N (220 s) or 15 mN (1500 s), 500 km to 560 km: 16.51 + 16.48 m/s, 47.6 min, burn 330 s. Speeds 7613, 7629, 7563, 7580 m/s. Spiral of 33 m/s with 15 mN: 122 h.
- 1 m/s along the velocity at 560 km: +3.66 km on the opposite side, +1.83 km semi-major axis, +2.28 s, 259 km per day.
- Navigation satellite: 300 km to a radius of 29 600 km: 2143 and 1443 m/s, 3.38 h.
- Transfer orbit 250 km to 42 164 km, 6°: speeds 10 195 and 1603 m/s; 1472 + 168 = 1640 m/s, combined 1490 m/s, direction 12.5° from the velocity; plane change at the lowest point 1067 m/s. 1800 kg dry, 320 s: 1235 and 1094 kg.
- The same burn with 400 N and a constant direction: 2.38 h, perigee 1451 km too low; in three burns 42 km.
- Ratio 20 from 500 km: 4.071 km/s and 1.12 days; over 60 times the initial radius 3.964 km/s and 13.8 days.
- Plane change at 560 km: 132.3 m/s per degree, 13.2 m/s per 0.1°.
- Budget: launcher errors 5 km and 0.1° (16), raising 33, maintenance 45 and collision avoidance 5 (assumed), perigee to 250 km 87: 186 m/s, with 10 % 205 m/s: 17.9 kg or 2.5 kg and 28 days.
- NOT in the lecture: the first burn of the Hohmann transfer as a formula, the propellant mass as a formula, the cross product for the direction of the circular velocity, 400 km to the geostationary orbit with 28.5°.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L1_impulsive_manoeuvres.verification.md`.
