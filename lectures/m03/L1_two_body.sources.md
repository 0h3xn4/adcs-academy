# m03.L1 The two-body problem: claims table (v8)

Lecture: `L1_two_body.py`, script: `L1_two_body.script.md` (68 passages, 46 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013.
Pages are printed page numbers. Vallado writes ξ for the specific energy, the lesson and the lecture write ε.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The two-body problem is the starting point of astrodynamics. | Vallado §1.3, p. 20 |
| open.4 | Assumptions: negligible satellite mass, inertial frame, spherical bodies, no other forces. | Vallado §1.3.1, p. 23 |
| eom.1 | Geometry of two bodies in an inertial frame. | Vallado §1.3, pp. 21–22, Fig. 1-12 |
| eom.2 | Second law and law of gravitation for both bodies; difference of the accelerations. | Vallado §1.3, pp. 21–23, Eqs. (1-12) and (1-13) |
| eom.3 | G(m_E + m_s), satellite mass ignored, μ. | Vallado §1.3, p. 23, Eqs. (1-13) and (1-14) |
| eom.4 | Two-body equation in the relative form. | Vallado §1.3, p. 23, Eq. (1-14) |
| eom.5 | Six first-order equations. | Vallado §8.4, p. 526 |
| eom.7 | Cowell's formulation: other accelerations are added. The value 0.011 m/s² is computed. | Vallado §8.4, p. 525, Eq. (8-3) |
| eom.8 | Summary of the section. | Vallado §1.3, p. 23, Eq. (1-14) |
| mom.1 | Cross product of r with the equation of motion. | Vallado §1.3.2, pp. 23–24 |
| mom.2 | h = r × v is constant. | Vallado §1.3.2, p. 24, Eq. (1-15) |
| mom.3 | The motion stays in the plane perpendicular to h. | Vallado §1.3.2, p. 24, Eq. (1-15) |
| mom.4 | h = r v cos(flight-path angle); h = r_p v_p = r_a v_a. | Vallado §1.3.2, p. 24, Eqs. (1-16) and (1-17) |
| mom.6 | Equal areas in equal times, dA/dt = h/2. | Vallado §1.3.5, pp. 29–30 |
| mom.8 | Summary of the section. | Vallado §1.3.2, p. 24, Eq. (1-15) |
| ene.1 | Dot product of v with the equation of motion, both terms are derivatives. | Vallado §1.3.3, pp. 25–26 |
| ene.2 | Specific mechanical energy, c = 0. | Vallado §1.3.3, p. 26, Eq. (1-20) |
| ene.3 | Choice of the constant c. | Vallado §1.3.3, p. 26, Eq. (1-20) |
| ene.4 | Energy −μ/(2a) from the periapsis. | Vallado §1.3.3, p. 27, Eq. (1-21) |
| ene.7 | Vis-viva equation from both expressions. The result is NOT shown (derivation D1). | Vallado §1.3.3, p. 27, Eqs. (1-21) and (1-22) |
| ene.9 | Summary of the section. | Vallado §1.3.3, pp. 26–27, Eqs. (1-20) and (1-21) |
| ecc.1 | Integral of the motion B, e = B/μ. | Vallado §1.3.4, pp. 27–28, Eq. (1-23) |
| ecc.2 | e points to periapsis, magnitude is the eccentricity. The proof that e is constant is NOT shown (exercise). | Vallado §2.4.1, p. 98 |
| ecc.3 | Dot product with r, true anomaly. | Vallado §1.3.4, p. 28 |
| ecc.4 | Trajectory equation. | Vallado §1.3.4, pp. 28–29, Eq. (1-24) |
| ecc.5 | p = h²/μ; conic section with the attracting body in the primary focus; Kepler's first law. | Vallado §1.3.4, p. 29, Eq. (1-24); §1.2.1, p. 13 |
| ecc.6 | r_p = a(1 − e), r_a = a(1 + e). | Vallado §2.4, p. 97, Eq. (2-75) |
| ecc.8 | The apsides turn under J2. | Vallado §1.3.3, p. 26, Eq. (1-20); §9.6.1, p. 660 |
| ecc.9 | Summary of the section. | Vallado §1.3.4, p. 29, Eq. (1-24); §2.4.1, p. 98 |
| typ.1 | Conic sections, eccentricity and energy. | Vallado §1.3, p. 20, Table 1-1; §1.3.6, p. 33 |
| typ.2 | Sign of a. | Vallado §1.2.1, p. 13; §1.3, p. 20, Table 1-1 |
| typ.3 | Circular speed. | Vallado §1.3.6, p. 33, Eq. (1-33) |
| typ.4 | Escape speed from zero energy. | Vallado §1.3.6, p. 33, Eq. (1-34) |
| typ.6 | Eccentricity of the Space Station 0.001033, Landsat 7 0.000212. | Vallado §9.10, p. 726, Table 9-4 |
| typ.7 | Summary of the section. | Vallado §1.3, p. 20, Table 1-1; §1.3.6, p. 33 |
| per.1 | Period = area / (h/2). | Vallado §1.3.5, p. 30 |
| per.2 | Kepler's third law. | Vallado §1.3.5, p. 30, Eq. (1-26) |
| per.3 | Mean motion. | Vallado §1.3.5, p. 31, Eq. (1-27) |
| per.4 | Geosynchronous orbit, one sidereal day, 42 164 km. The other values are computed. | Vallado §1.3.5, pp. 30–31, Example 1-1 |
| per.8 | Summary of the section. The linear growth is computed. | Vallado §1.3.5, p. 30, Eq. (1-26) |
| num.1 | Truncation and rounding errors grow with the propagation time. | Vallado §8.2, p. 520 |
| num.8 | Perturbing accelerations are added to the two-body equation. | Vallado §8.4, p. 525, Eq. (8-3) |
| num.9 | Errors of numerical methods. The advice is the lesson's. | Vallado §8.2, p. 520 |
| recap.1 | Repeats eom.4, mom.2 and ene.2. | Vallado §1.3, p. 23, Eq. (1-14); §1.3.2, p. 24, Eq. (1-15) |
| recap.2 | Repeats ecc.4 and per.2. | Vallado §1.3.4, p. 29, Eq. (1-24); §1.3.5, p. 30, Eq. (1-26) |
| recap.4 | State vector and element sets. | Vallado §2.4.1, p. 95 |

## Computed numbers

- Circular orbit at 550 km: 8.30 m/s² (85 % of μ/R²), 7.585 km/s, 95.65 min, 15.05 revolutions per day. J2 at the equator 0.0114 m/s², 0.14 %.
- 10 m of semi-major axis: 12.4 ms per revolution, 94 m per revolution, 1.42 km per day.
- Transfer orbit 300 km × 35 786 km: 10 151.49 m/s and 1608 m/s, a = 24 421 km, e = 0.7265, p = 11 530 km, energy −8.16 MJ/kg
  (51.53 − 59.69 and 1.29 − 9.45), 10.55 h, 69.5 % of the time above 20 000 km altitude.
- One metre per second more at injection: a + 30.4 km, highest point + 60.8 km; 10 km need 0.16 m/s, 1.6·10⁻⁵ of the speed.
- At 300 km: circular speed 7.726 km/s, escape speed 10.926 km/s, 774 m/s above the injection speed.
- RK4, two revolutions of the transfer orbit: 60 s: 2.0·10⁻⁶ energy error, 1.9 km; 10 s: 9.4·10⁻¹⁰, 1.0 m.
- Exponent 3.01: h constant to 10⁻¹¹, energy varies by 4.1 %.
- μ wrong by 10⁻⁶: 328 m along the orbit per day at 550 km.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L1_two_body.verification.md`.
