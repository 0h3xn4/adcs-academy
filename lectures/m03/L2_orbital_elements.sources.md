# m03.L2 Classical orbital elements: claims table (v8)

Lecture: `L2_orbital_elements.py`, script: `L2_orbital_elements.script.md` (69 passages, 49 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013.
Pages are printed page numbers. Vallado writes I, J, K for the axes of the inertial frame, ξ for the energy and
"argument of perigee"; the lesson and the lecture write x, y, z, ε and "argument of periapsis".

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Six quantities define the state; several sets are in use. | Vallado §2.4, p. 95 |
| open.2 | RV2COE is a common problem; vectors for numerical work, elements for analysis. | Vallado §2.5, p. 112 |
| set.1 | Six quantities define the state of a satellite. | Vallado §2.4, p. 95 |
| set.2 | State vectors aren't descriptive for an analyst. | Vallado §2.5, p. 112 |
| set.3 | The six classical elements and their meaning. | Vallado §2.4.1, pp. 95–100 |
| set.4 | Only the true anomaly changes without perturbations; slow and fast variables. | Vallado §2.3.1, p. 80; §9.2, pp. 615–616 |
| set.6 | Summary of the section. | Vallado §2.4, p. 95; §2.3.1, p. 80 |
| plane.1 | Geocentric equatorial frame, vernal equinox. | Vallado §3.3.2, p. 151; §3.2.1, pp. 146–147 |
| plane.2 | Inclination from K and h, 0° to 180°. | Vallado §2.4.1, p. 99, Eq. (2-82) |
| plane.3 | Prograde, retrograde, polar. | Vallado §2.4.1, p. 99 |
| plane.5 | cos i = cos φ sin β, so i ≥ φ for a direct launch. 132 m/s for one degree is computed. | Vallado §6.4, p. 338, Eqs. (6-11) and (6-12) |
| plane.6 | Ascending and descending node. | Vallado §2.4.1, p. 99 |
| plane.7 | Node vector and right ascension of the ascending node. The quadrant check is NOT shown (exercise). | Vallado §2.4.1, p. 99, Eqs. (2-83) and (2-84) |
| plane.8 | Difference to the longitude of the ascending node. | Vallado §2.4.1, p. 99, footnote |
| plane.9 | Summary of the section. | Vallado §2.4.1, p. 99 |
| arg.1 | Argument of periapsis. The quadrant check is NOT shown (exercise). | Vallado §2.4.1, p. 100, Eq. (2-85) |
| arg.3 | Molniya orbits have their apogee over Russia. | Vallado §9.10, pp. 725–726, Fig. 9-28 and Table 9-4 |
| arg.4 | True anomaly. The quadrant check is NOT shown (exercise). | Vallado §2.4.1, p. 100, Eq. (2-86) |
| arg.5 | Argument of latitude. | Vallado §2.4.1, p. 102, Eqs. (2-89) and (2-90) |
| arg.7 | Summary of the section. | Vallado §2.4.1, p. 100 |
| rv.1 | An inertial frame is required, Earth-fixed velocities alter the elements. | Vallado §2.5, p. 112 |
| rv.2 | Intermediate vectors h, n, e. | Vallado §2.5, pp. 112–113 |
| rv.3 | Energy, a and e. | Vallado §2.5, pp. 112–114, Algorithm 9 |
| rv.4 | The four cosines. | Vallado §2.5, p. 114, Algorithm 9; §2.4.1, pp. 99–100, Eqs. (2-82)–(2-86) |
| rv.7 | Summary of the section. | Vallado §2.5, pp. 112–114 |
| acc.1 | The arc cosine returns 0° to 180°; sufficient for the inclination. | Vallado §2.4.1, pp. 99–100 |
| acc.2 | Quadrant checks; ATAN2 as an alternative. The conditions are NOT shown (exercise). | Vallado §2.4.1, pp. 99–100 and p. 100, footnote |
| acc.6 | Geostationary satellites are close to the equatorial plane. The precise formula for i is NOT shown (exercise). | Vallado §1.3.5, p. 30 |
| acc.8 | Summary of the section. | Vallado §2.4.1, pp. 99–100 |
| coe.1 | Perifocal frame. | Vallado §2.6, p. 116; §3.3.3, p. 155 |
| coe.2 | Position in PQW. | Vallado §2.6, p. 116, Eq. (2-104) |
| coe.3 | Velocity in PQW, semiparameter for all conics. | Vallado §2.6, p. 117, Eq. (2-106) |
| coe.4 | Three rotations with Ω, i, ω. The order of the matrices is NOT shown (exercise). | Vallado §2.6, pp. 118–119; §3.4.1, p. 162, Eq. (3-15) |
| coe.6 | The same reference data test both conversions; limiting cases are needed. | Vallado §2.6, p. 118 |
| coe.8 | Summary of the section. | Vallado §2.6, pp. 116–119, Eqs. (2-104) and (2-106) |
| sing.1 | Undefined angles of circular and equatorial orbits. | Vallado §2.4.1, pp. 100–103 |
| sing.2 | Argument of latitude, true longitude of periapsis, true longitude. | Vallado §2.4.1, pp. 101–103, Eqs. (2-87), (2-89) and (2-92) |
| sing.3 | Undefined angles set to zero, the combined angle takes the free place. | Vallado §2.6, pp. 117–118, Eqs. (2-105) and (2-107) |
| sing.4 | Perfectly circular orbits don't occur; angles near the boundary change rapidly. | Vallado §2.4.1, p. 98, footnote; p. 101 |
| sing.7 | Alternate sets, for example equinoctial elements. | Vallado §2.4.1, p. 98, footnote; §2.4.3, p. 108 |
| sing.8 | Summary of the section. | Vallado §2.4.1, pp. 98–103 |
| mean.1 | Osculating elements and the osculating orbit. | Vallado §9.2, p. 616 |
| mean.2 | Mean elements, averaging, several definitions. | Vallado §9.2, p. 616 |
| mean.3 | Content of a two-line element set, mean values, errors of a kilometre or more. | Vallado §2.4.2, pp. 105–108 |
| mean.4 | The standard procedures belong to the elements; mean elements only with their own theory. | Vallado §2.4.2, pp. 105–106; §9.7, pp. 690–697 |
| mean.6 | Summary of the section. | Vallado §9.2, p. 616; §2.4.2, pp. 105–106 |
| recap.1 | Repeats set.3 and set.4. | Vallado §2.4.1, pp. 95–100 |
| recap.2 | Repeats rv.7, acc.8 and coe.8. | Vallado §2.5, pp. 112–114; §2.6, pp. 116–119 |
| recap.4 | Time of flight and true anomaly (Kepler's equation). | Vallado §2.2, p. 49 |

## Computed numbers

- Example orbit: a = 26 560 km, e = 0.72, i = 63.4°, Ω = 40°, ω = 270°, ν = 100°: r = (10 298.1, 10 124.9, 2269.9) km,
  v = (0.754, 3.846, 4.916) km/s, energy −7.50 MJ/kg, highest altitude 39 305 km.
- The arc cosine alone returns 63.4°, 40°, 90° and 100°. With ω = 90° the position is wrong by 29 238 km.
- Rotation of the orbital plane by 1° at 550 km: 132 m/s.
- Highest latitude 51.6° for i = 51.6°. Stockholm 59.3°, Oslo 59.9°.
- arccos(cos i) in double precision: relative error 8·10⁻¹² at 10⁻³ rad, 4·10⁻⁵ at 10⁻⁶, 4·10⁻⁴ at 10⁻⁷, result 0 at 10⁻⁸.
- 1 cm/s in the orbital plane, 550 km: the argument of periapsis changes by up to 0.013° (e = 0.01), 1.27° (10⁻⁴), 14.1° (10⁻⁵).
  The argument of latitude doesn't change.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L2_orbital_elements.verification.md`.
