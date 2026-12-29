# m04.L4 TLEs, SGP4 and ground tracks: claims table (v8)

Lecture: `L4_tle_sgp4.py`, script: `L4_tle_sgp4.script.md` (76 passages, 52 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013. Printed page numbers.
**sgp4 2.27** = B. Rhodes, *sgp4*, Python package, version 2.27, documentation (METADATA of the package) and `sgp4/io.py`.
**Acciarini** = G. Acciarini et al., arXiv:2402.04830, 2024.
**Levit & Marshall** = C. Levit and W. Marshall, "Improved orbit predictions using two-line elements", arXiv:1002.2277, 2010.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The United States Space Force tracks the objects and releases their TLEs. SGP4 is the propagator that supports them. | Acciarini et al. 2024, §1, p. 2 |
| open.2 | ESA screened ERS-2 and Envisat with public TLEs. For the majority of other objects no other public source exists. | Levit & Marshall 2010, §1–2, pp. 2–3 |
| tle.1 | Two lines of 69 characters. The set of the ISS is the example of the documentation. | Acciarini et al. 2024, §1, p. 2; sgp4 2.27 documentation, Usage |
| tle.2 | Punch-card format, sensitive to the right columns. Inclination: line 2, columns 9–16. | sgp4 2.27 documentation, Double-checking your TLE lines; sgp4/io.py, twoline2rv |
| tle.3 | Fields of line 1. | Vallado §2.4.2, p. 107, Fig. 2-19 |
| tle.4 | Fields of line 2. | Vallado §2.4.2, p. 107, Fig. 2-19 |
| tle.5 | Sum of the digits of the first 68 columns, a minus sign counts as 1, modulo 10. The statements about wrong and exchanged digits follow from the rule. | sgp4/io.py, compute_checksum |
| tle.6 | Sensitive to the right number of spaces. The example with one blank less is computed. | sgp4 2.27 documentation, Double-checking your TLE lines |
| tle.8 | Six-digit catalogue numbers since 2026-07-11; Alpha-5; Orbit Mean Elements Message as CSV, JSON or XML. | CelesTrak GP data; sgp4 2.27 documentation, Using OMM elements instead of TLE |
| tle.9 | Repeats tle.2 and tle.5. | sgp4/io.py, twoline2rv and compute_checksum |
| fld.1 | Units and the implied decimal point. | Vallado §2.4.2, pp. 106–107, Fig. 2-19 |
| fld.2 | Mean motion instead of the semi-major axis; Kozai value in the published set, Brouwer value inside (footnote). | Vallado §2.4.2, p. 106, Eq. (2-97) |
| fld.3 | UTC; 57 to 99 are 19xx, 00 to 56 are 20xx; day of the year with a fraction. | Vallado §2.4.2, p. 106; sgp4/io.py, twoline2rv |
| fld.5 | B* is proportional to c_D A/m, unit 1/Earth radii, implied decimal point and exponent. | Vallado §2.4.2, pp. 106–107, Eq. (2-97), Fig. 2-19 |
| fld.6 | Free parameter in the differential correction, can be negative; absorbs force model errors. | Vallado §2.4.2, p. 106; Acciarini et al. 2024, §1, p. 2 |
| fld.8 | Repeats fld.1 to fld.6. | Vallado §2.4.2, pp. 106–107 |
| mean.1 | All values are means. | Vallado §2.4.2, p. 106 |
| mean.3 | Secular, long-periodic and short-periodic parts (Kozai's method). The curves are a sketch. | Vallado §9.7.2, pp. 692–693 |
| mean.4 | The mean elements of the theories are not interchangeable. | Vallado §9.7.4, p. 698 |
| mean.7 | No transformation to osculating elements without errors; batch least squares; ten days are typical for low orbits. | Acciarini et al. 2024, §1, p. 2; Levit & Marshall 2010, §2, p. 3 |
| mean.8 | Repeats mean.1 and mean.7. | Vallado §2.4.2, p. 106; Acciarini et al. 2024, §1, p. 2 |
| sgp.1 | Development in the 1960s, Spacetrack Report Number 3 (1980) with source code and most of the equations, code of Vallado et al. (2006) with test cases. | Vallado §9.7.4, pp. 696–697 |
| sgp.2 | The secular, long-periodic and short-periodic terms are combined; analytical theory. | Vallado §9.7.2, pp. 692–693; §9.7.4, p. 698 |
| sgp.3 | A few zonal terms, static density field with exponential decay, third-body and resonance effects partially modelled. | Vallado §9.7.4, p. 698 |
| sgp.4 | Limit of 225 minutes, automatic selection; deep-space perturbations in SDP4. The altitude is computed. | sgp4 2.27 documentation, introduction; Vallado §9.7.4, p. 697 |
| sgp.5 | WGS-72 is the default; TLEs are most likely generated with it; WGS-84 gives in general less accurate results. The differences are computed. | sgp4 2.27 documentation, Gravity |
| sgp.6 | Julian date in two numbers, resolution of a single number 20.1 µs (rounding, half of the spacing of 40.2 µs); km and km/s; error code. | sgp4 2.27 documentation, Usage |
| sgp.7 | Test cases in the publication of 2006; position of the example; implementations agree to within 0.1 mm. | Vallado §9.7.4, p. 697; sgp4 2.27 documentation, introduction |
| sgp.8 | Repeats sgp.1 to sgp.7. | Vallado §9.7.4, pp. 696–698 |
| acc.1 | The figure lists all fields, none is an accuracy. At best about 1 km total position error at the epoch. | Vallado §2.4.2, p. 107, Fig. 2-19; §9.7.2, p. 692 |
| acc.2 | 1 to 3 km/day (documentation); typical growth of 1.5 km/day for four satellites with laser data, all without manoeuvres. | sgp4 2.27 documentation, introduction; Levit & Marshall 2010, §3, p. 5 |
| acc.6 | Not accurate enough for an avoidance manoeuvre: an unacceptably large number of possible collisions, each with a very low probability. | Levit & Marshall 2010, §1, p. 2 |
| acc.7 | Useful only for a couple of weeks to either side of the epoch. The comparison of consecutive sets is a recommendation of the lecture. | sgp4 2.27 documentation, Epoch |
| acc.8 | Repeats acc.1 and acc.2. | Vallado §9.7.2, p. 692; Levit & Marshall 2010, §3, p. 5 |
| teme.1 | True equator, mean equinox; true equator implies the z axis, the x axis is not the conventional mean equinox. | Vallado §3.7.4, p. 231 |
| teme.3 | The effect of precession becomes larger with the time from 2000. The rate is computed. | Vallado §3.7.4, pp. 232–233, Table 3-6 |
| teme.4 | r_PEF = ROT3(θ_GMST1982) r_TEME. | Vallado §3.7.4, p. 233, Eq. (3-90) |
| teme.5 | Polynomial of the sidereal time; UTC follows UT1 within 0.9 s. The angle and the distance are computed. | Vallado §3.5.2, p. 188, Eq. (3-47); §3.5.1, p. 180 |
| teme.6 | Polar motion is neglected for general perturbations. 16 m is the difference between ITRF and PEF in Table 3-6 (computed from the table). | Vallado §3.7.4, pp. 232–233, Table 3-6 |
| teme.7 | No official definition; the preferred approach is to rotate to PEF and to convert from there. | Vallado §3.7.4, p. 233 |
| teme.8 | Repeats teme.1 and teme.4. | Vallado §3.7.4, pp. 231–233, Eq. (3-90) |
| trk.1 | Ellipsoid; geocentric and geodetic latitude; maps use the geodetic latitude. | Vallado §3.2.2, pp. 134–136, Fig. 3-3 |
| trk.2 | The difference between the latitudes can cause errors up to about 20 km. The numbers are computed. | Vallado §3.4.4, p. 170 |
| trk.3 | Closed formula from geodetic to Cartesian coordinates, iteration for the inverse, separate formula for the height near the poles. | Vallado §3.2.2, p. 138, Eq. (3-7); §3.4.4, pp. 170–173 |
| trk.4 | Locus of the points directly below the satellite; the inclination follows from the largest latitude. | Vallado §2.7, pp. 120–123 |
| trk.5 | The end of one revolution is shifted to the west; regression of the node. The numbers are computed. | Vallado §2.7, pp. 121–122; §9.6.1, p. 659 |
| trk.8 | Repeats trk.2, trk.4 and trk.5. | Vallado §2.7, pp. 120–123; §3.4.4, p. 170 |
| vis.1 | Slant-range vector in Earth-fixed coordinates; sin(el) = ρ_Z/ρ, Z is the normal of the ellipsoid. | Vallado §4.4.3, pp. 262–263, Eq. (4-6) |
| vis.3 | The troposphere delays the signals, an elevation mask removes most of it. The times are computed; 10° is the lecture's own example. | Vallado §4.2.1, p. 247 |
| vis.9 | Repeats vis.1. | Vallado §4.4.3, pp. 262–263 |
| recap.1 | Repeats tle.9, mean.8 and fld.6. | Vallado §2.4.2, pp. 106–107; Acciarini et al. 2024, §1, p. 2 |
| recap.2 | Repeats acc.8, teme.8 and trk.2. | Vallado §9.7.2, p. 692; §3.7.4, p. 233, Eq. (3-90) |

## Computed numbers

- Element set: ISS, epoch 9 December 2019, 16:38:29 UTC, 15.501 revolutions per day, 93 minutes. 0.0001° correspond to 12 m.
- One blank less in front of the right ascension: columns 18 to 25 read 11.2001 instead of 211.2001. One day too much or too little: position almost opposite.
- B* = 0 against the set: 0.95 km after 1 day, 8.5 km after 3, 47 km after 7, 186 km after 14 days.
- Osculating semi-major axis from the SGP4 states: 12.0 km from the lowest to the highest value, two periods per revolution.
- Mean elements in two-body formulas: 7.6 km from SGP4 at the epoch (6.8 radial, 2.5 along, 2.3 across the track).
- 225 minutes: circular orbit at 5,900 km. WGS-84 instead of WGS-72: 15 m at the epoch, 0.5 km after 14 days.
- Orbital velocity 7.66 km/s; 7 to 21 km are 0.9 to 2.7 s. 1 m/s along the velocity: 260 km along the track after one day.
- TEME used as J2000 at the epoch: rotation 0.28°, 17.0 km, up to 33 km in this orbit; 1.6 to 1.7 km more per year.
- Sidereal time 327.8°; 0.9 s of the rotation are 419 m on the equator.
- Geodetic minus geocentric latitude: at most 0.192° (45°), 21 km. Height above the ellipsoid 422 km, r − R 409 km.
- Largest latitude 51.8°; shift per revolution 23.6° (2,600 km), rotation of the Earth in 92.8 min 23.3°; 15 crossings to the north per day.
- Station 48° N, 11° E, 500 m: first pass 10.8 min, 52° and 520 km after 5.4 min, rise at 2,350 km; 6.5 min above 10°.
- 24 hours from 16:28 UTC: 7 passes, 5 above 40°, 2 below 10°, 15 hours without contact, 70 min above 0°, 33 min above 10°, 3.9 Gbit with 2 Mbit/s.
- Range rate up to 6.9 km/s, 50 kHz at 2.2 GHz. 10 km along the track: 1.3 s and 1.1° at the highest elevation.
- 1° at 500 km: 8.7 km; with 1 km + 3 km per day after 2.6 days.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L4_tle_sgp4.verification.md`.
