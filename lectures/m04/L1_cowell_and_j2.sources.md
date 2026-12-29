# m04.L1 Cowell's method and the J2 acceleration: claims table (v8)

Lecture: `L1_cowell_and_j2.py`, script: `L1_cowell_and_j2.script.md` (68 passages, 42 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013.
**SciPy** = documentation of `scipy.integrate.solve_ivp` in the installed SciPy 1.18.1.
Pages are printed page numbers. The "constants table" is on the inside of the back cover.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Real orbits deviate from the two-body motion because of a nonspherical central body and other forces. | Vallado §8.2, p. 519 |
| pert.1 | Definition and list of the usual perturbing forces. | Vallado §8.2, p. 519 |
| pert.2 | J2 and the density of the exponential model (6.967·10⁻¹³ kg/m³ at 500 km, scale height 63.822 km). The accelerations are computed. | Vallado §8.6.1, p. 547; §8.6.2, p. 567, Table 8-4 |
| pert.4 | Drag is second near the Earth, can dominate in the last revolutions; Moon and Sun farther out. Geostationary orbit, computed: Moon 8.7e-6 m/s² at most (mean distance), J2 8.3e-6 m/s². | Vallado §8.6.2, p. 551 |
| pert.6 | Numerical results are valid only for the given data. | Vallado §8.2, pp. 519–520 |
| pert.7 | Summary of the section. | Vallado §8.2, p. 519; §8.6.2, p. 551 |
| cow.1 | Perturbing accelerations are added linearly to the two-body equation. | Vallado §8.4, p. 525, Eq. (8-3) |
| cow.2 | Six equations of first order. Vallado separates Cowell's formulation and Cowell's method. | Vallado §8.4, p. 526 |
| cow.4 | Gravity in the Earth-fixed frame, integration in an inertial frame. | Vallado §8.6.1, p. 549 |
| cow.5 | Encke integrates the difference to a reference orbit; faster computers made it less necessary. | Vallado §8.1, p. 518; §8.3, p. 523 |
| cow.7 | Summary of the section. | Vallado §8.4, p. 525, Eq. (8-3) |
| num.1 | Classical fourth-order Runge-Kutta method. | Vallado §8.5, pp. 528–529, Eq. (8-6) |
| num.2 | Truncation and round-off errors build up. | Vallado §8.2, p. 520 |
| num.4 | About 100 steps per revolution for standard applications. | Vallado §8.5, p. 536 |
| num.5 | Errors build up as the propagation interval lengthens. The split into directions is computed. | Vallado §8.2, p. 520 |
| num.6 | Fixed steps for circular orbits, variable steps for eccentric orbits. | Vallado §8.5, pp. 527 and 536 |
| num.7 | Summary of the section. | Vallado §8.5, pp. 527–529 |
| tol.1 | Embedded Runge-Kutta methods. | Vallado §8.5, p. 530 |
| tol.3 | The solver keeps the local error estimate below atol + rtol·abs(y). | SciPy 1.18 documentation, solve_ivp |
| tol.4 | Default values rtol = 1e-3, atol = 1e-6. | SciPy 1.18 documentation, solve_ivp |
| tol.6 | Errors build up over the interval. Recommended tolerances are NOT given (exercise). | Vallado §8.2, p. 520 |
| tol.8 | Summary of the section. | Vallado §8.5, p. 530; SciPy 1.18 documentation, solve_ivp |
| pot.1 | Gradient of a scalar function. | Vallado §8.2, p. 522 |
| pot.2 | Potential μ/r of the point mass and its gradient. | Vallado §8.2, pp. 522–523 |
| pot.3 | Two sign conventions; Vallado takes the positive gradient. | Vallado §8.2, p. 522 |
| pot.4 | Potential of a body as the sum over its mass elements. | Vallado §8.6.1, p. 538 |
| pot.6 | Summary of the section. | Vallado §8.2, pp. 522–523 |
| jtwo.1 | Shape of the Earth; C2,0 represents the equatorial bulge. | Vallado §3.2.2, pp. 134–135; §8.6.1, p. 547 |
| jtwo.2 | The term l = 2, m = 0 with J2 = −C2,0. | Vallado §8.6.1, p. 545, Eq. (8-21) |
| jtwo.3 | J2 from the normalised coefficient. | Vallado §8.6.1, p. 547, Eq. (8-23) |
| jtwo.4 | Legendre polynomial P2. | Vallado §8.6.1, p. 540 |
| jtwo.8 | Zonal and other terms; J2/abs(J3) = 427 from the constants table (the text on p. 547 says almost 1000, the table doesn't support it). | Vallado §8.6.1, pp. 545–547; constants table |
| jtwo.9 | Summary of the section. The components of the acceleration are NOT shown (derivation D1). | Vallado §8.6.1, p. 545, Eq. (8-21) |
| sym.1 | For m = 0 the dependence on longitude vanishes. | Vallado §8.6.1, p. 547 |
| sym.3 | Precession of 50″ per year in longitude; the inclination of the axis is computed from it (50″ · sin 23.4°). | Vallado §3.7, pp. 206–207 |
| sym.5 | Sectoral and tesseral terms depend on the longitude. | Vallado §8.6.1, pp. 548–549 |
| sym.6 | Summary of the section. | Vallado §8.6.1, p. 547 |
| con.1 | Conservative forces and energy. | Vallado §8.2, pp. 521–522 |
| con.3 | ∂U/∂λ = 0 for m = 0. | Vallado §8.6.1, p. 550, Eq. (8-25) |
| con.8 | Summary of the section. The J2 part of the energy is NOT shown (derivation D2). | Vallado §8.2, pp. 521–522; §8.6.1, p. 550 |
| recap.1 | Repeats pert.7, cow.7 and tol.8. | Vallado §8.4, p. 525, Eq. (8-3); §8.6.2, p. 551 |
| recap.2 | Repeats jtwo.9 and con.8. | Vallado §8.6.1, p. 545, Eq. (8-21) |

## Computed numbers

- Orbit of the examples: altitude 550 km, e = 0.001, i = 97.6°, Ω = 30°, ω = 40°; period 95.65 min.
- Largest accelerations at 550 km relative to μ/r²: J2 2.75·10⁻³, J3 and C2,2 together 1.6·10⁻⁵, drag 2.4·10⁻⁸ (drag coefficient 2.2,
  0.01 m²/kg), Moon 1.4·10⁻⁷, Sun 6.6·10⁻⁸, solar pressure 8·10⁻⁹ (coefficient 1.5).
- Runge-Kutta, one day: 120 s 54.7 km, 60 s 1.85 km, 30 s 66 m.
- Communication orbit (26 560 km, e = 0.72), DOP853 with rtol = 1e-10: 45 steps, 3 min at the perigee, up to 71 min at the apogee.
- Default tolerances of solve_ivp: altitude zero after 141.9 min.
- J2 above the equator: 1.38·10⁻³ of the central attraction at 550 km, 3.7·10⁻⁵ in the geostationary orbit. P2 = 0 at 35.3°.
- Rotation axis 2027 against J2000: 0.152°; effect after one day 7.0 km.
- Two-body energy: variation 0.27 %; total energy 3·10⁻¹²; osculating semi-major axis 18.8 km.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L1_cowell_and_j2.verification.md`.
