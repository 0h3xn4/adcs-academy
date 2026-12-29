# m03.L4 Reference frames and time systems: claims table (v8)

Lecture: `L4_frames_and_time.py`, script: `L4_frames_and_time.script.md` (79 passages, 60 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013.
**M&C** = F. L. Markley, J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**IERS Bulletin C 72** = International Earth Rotation and Reference Systems Service, *Bulletin C 72*, Paris, 6 July 2026
(read in the copy on the time zone mailing list of IANA: no leap second at the end of December 2026, UTC − TAI = −37 s).
Pages are printed page numbers. M&C write latitude as λ and longitude as φ; the lesson and the lecture do it the other way round.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The inertial and the Earth-fixed frame. | Vallado §3.3.2, pp. 151–153 |
| open.2 | Time and position belong together: objects move fast. | Vallado §3.5, p. 174 |
| time.1 | SI second from caesium-133, TAI. | Vallado §3.5.3, p. 190 |
| time.2 | UT1 from the observed rotation of the Earth. | Vallado §3.5.1, pp. 179–180 |
| time.3 | UTC has atomic seconds and follows UT1 within 0.9 s. | Vallado §3.5.1, p. 180 |
| time.4 | TAI − UTC changes in whole seconds and stands in tables. 37 s at the end of 2026. | Vallado §3.5.4, pp. 190–191, Table 3-4; IERS Bulletin C 72 |
| time.5 | GPS time has no leap seconds; GPS − UTC = ΔAT − 19 s. | Vallado §3.5.1, p. 181; §3.5.4, p. 191, Table 3-4 |
| time.6 | TT = TAI + 32.184 s, ephemerides. | Vallado §3.5.4, p. 190, Eq. (3-49) |
| time.7 | Rotation rate of the Earth; UTC within 0.9 s of UT1. | Vallado §3.2, p. 132; §3.5.1, p. 180 |
| time.9 | Summary of the section. | Vallado §3.5.1, pp. 180–181 |
| jd.1 | Days since 1 January 4713 BC, 12:00. | Vallado §3.5.1, pp. 182 and 184 |
| jd.2 | Algorithm for the Julian date. | Vallado §3.5.1, p. 183, Algorithm 14; M&C §2.6.3, p. 33, Eq. (2.68) |
| jd.3 | The same algorithm with our own date. | Vallado §3.5.1, pp. 183–184, Algorithm 14 |
| jd.4 | Start at noon; MJD = JD − 2 400 000.5. | Vallado §3.5.1, pp. 182–183 |
| jd.5 | J2000 and Julian centuries. | Vallado §3.5.1, p. 184, Eq. (3-42) |
| jd.6 | Large values, limited number of digits. | Vallado §3.5.1, p. 183 |
| jd.7 | Split into day and fraction of the day. | Vallado §3.5.1, p. 183 |
| jd.8 | Summary of the section. | Vallado §3.5.1, pp. 182–184 |
| sid.1 | A little more than one revolution in a solar day. | Vallado §3.5, p. 176, Fig. 3-21 |
| sid.2 | Length of the sidereal day. | Vallado §3.5, p. 176; §3.5.1, p. 180 |
| sid.3 | GMST from the mean vernal equinox to Greenwich. | Vallado §3.5.2, p. 185; M&C §2.6.3, pp. 32–33, Fig. 2.3 |
| sid.4 | IAU 1982 model. | Vallado §3.5.2, p. 188, Eq. (3-47) |
| sid.5 | 1 s of time = 1/240 of a degree. | M&C §2.6.3, p. 34 |
| sid.8 | Published reference value. | Vallado §3.5.2, p. 188, Example 3-5 |
| sid.9 | Summary of the section. | Vallado §3.5.2, p. 188, Eq. (3-47); M&C §2.6.3, p. 34 |
| rot.1 | Axes of both frames. | Vallado §3.3.2, pp. 151–153; M&C §2.6.3, p. 32 |
| rot.2 | Rotation about the z axis by GMST. | M&C §2.6.3, p. 32, Eq. (2.67) |
| rot.5 | The inverse is the transpose of the same matrix. | M&C §2.6.3, p. 32, Eq. (2.67) |
| rot.6 | The Earth-fixed frame is used for acceleration calculations. | Vallado §3.3.2, p. 153 |
| rot.8 | Summary of the section. | M&C §2.6.3, p. 32, Eq. (2.67) |
| vel.1 | Transport theorem. | Vallado §3.4.2, p. 167, Eq. (3-25) |
| vel.2 | Rotation rate of the Earth. | Vallado §3.2, p. 132 |
| vel.6 | Transport theorem. The function in Earth-fixed components is NOT shown (exercise). | Vallado §3.4.2, p. 167, Eq. (3-25) |
| vel.8 | Summary of the section. | Vallado §3.4.2, p. 167, Eq. (3-25) |
| lim.1 | Precession, nutation, sidereal rotation, polar motion. | Vallado §3.7, p. 204, Eq. (3-57) |
| lim.2 | Cone of 23.5°, 26 000 years, 50″ per year. | Vallado §3.7, p. 206, Fig. 3-25 |
| lim.3 | 50″ per year; the products are computed. | Vallado §3.7, p. 206 |
| lim.4 | Nutation: 17″ in longitude. | Vallado §3.7, pp. 206–207 |
| lim.5 | Polar motion: up to about 9 m; published values. | Vallado §3.7, p. 209, Table 3-5 |
| lim.6 | Mean equator and equinox of date and of epoch. | Vallado §3.7, p. 207 |
| lim.8 | A proper treatment is needed for highly accurate simulations. | Vallado §3.7, pp. 204–205 |
| lim.9 | Summary of the section. | Vallado §3.7, p. 204, Eq. (3-57); p. 206 |
| geo.1 | Ellipsoid of revolution, WGS-84 values. | Vallado §3.2.2, p. 134; M&C §2.6.3, p. 34 |
| geo.2 | Geocentric and geodetic latitude. | Vallado §3.2.2, p. 134; M&C §2.6.3, p. 34, Fig. 2.4 |
| geo.3 | Difference of the latitudes: 12 arcmin at most. | M&C §2.6.3, p. 35, Eq. (2.76) |
| geo.4 | N, x and y. The z coordinate is NOT shown (derivation D8). | M&C §2.6.3, p. 35, Eqs. (2.73) and (2.74) |
| geo.5 | The same formulas with our own station. | M&C §2.6.3, p. 35, Eq. (2.74) |
| geo.6 | Iteration and closed solutions. | Vallado §3.4.4, pp. 170–172; M&C §2.6.3, p. 35, Eq. (2.77) |
| geo.7 | Special treatment at the poles. The formulas are NOT shown (exercise). | Vallado §3.4.4, pp. 170–172 |
| geo.8 | Geocentric and geodetic nadir vector. | M&C §2.6.4, p. 36 |
| geo.9 | Summary of the section. | Vallado §3.2.2, p. 134; M&C §2.6.3, p. 35 |
| loc.1 | Satellite-based frames for relative positions. | Vallado §3.3.3, pp. 155–156 |
| loc.2 | Radial, along-track and cross-track axis. | Vallado §3.3.3, pp. 156–157, Fig. 3-15 |
| loc.3 | The along-track axis isn't parallel to the velocity in general; NTW frame. | Vallado §3.3.3, pp. 156–157 |
| loc.5 | LVLH frame. | M&C §2.6.4, p. 36, Eq. (2.78) |
| loc.6 | Axes of the frame as columns of the matrix orbit to inertial, so rows of its transpose. | M&C §2.6.4, p. 36, Eq. (2.79) |
| loc.8 | Several definitions of LVLH. | Vallado §3.3.3, pp. 156–157 |
| loc.9 | Summary of the section. | Vallado §3.3.3, pp. 156–157; M&C §2.6.4, p. 36 |
| recap.1 | Repeats time.9, jd.8 and sid.9. | Vallado §3.5.1, pp. 180–184; §3.5.2, p. 188, Eq. (3-47) |
| recap.2 | Repeats rot.8 and vel.8. | M&C §2.6.3, p. 32, Eq. (2.67); Vallado §3.4.2, p. 167, Eq. (3-25) |

## Computed numbers

- 15 June 2027, 08:20: JD = 743 909 − 3549 + 183 + 15 + 1 721 013.5 + 0.347 = 2 461 571.847; T = 0.27452; GMST = 868 758 815 s =
  10 055 revolutions + 6815 s = 28.396°. The same code gives Vallado's Example 3-5 (152.578 788°).
- Estimate with the Sun: right ascension about 85°, minus 55°.
- 18 s in a 550 km orbit (7.585 km/s): 136.5 km. 0.9 s at the equator (465.1 m/s): 419 m.
- Spacing of a double at this Julian date: 40 µs, or 0.31 m of motion; of a single: 0.25 days.
- Longitude 75° − 28.4° = 46.6°; with the transposed matrix 103.4°.
- ω × r at 550 km: 505 m/s, 6.7 % of the velocity; yaw angle at the equator for i = 97.6°: 3.74°.
- Precession: 50″ × 27.45 years = 0.381°, 46.1 km at 6928 km. Nutation 17″: 571 m.
- Largest difference of the latitudes: 0.192°, 21.4 km. Nadir difference at 550 km: 0.177°, 1.70 km.
- Station 60° N, 20° E, 50 m: N = 6394.2 km, x = 3004.3 km, y = 1093.5 km. Iteration errors 31.3 m, 5.3 cm, 0.09 mm.
- Angle between the in-track axis and the velocity, e = 0.72, ν = 90°: 35.8°. Orbital rate at 550 km: 0.0627°/s.
- The curve in time.3 is a sketch ("Principle"). The land masses come from "Land, 1:110m" of Natural Earth (public domain).

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L4_frames_and_time.verification.md`.
