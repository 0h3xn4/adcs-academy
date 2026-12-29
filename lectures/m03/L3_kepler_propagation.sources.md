# m03.L3 Kepler's equation and propagation: claims table (v8)

Lecture: `L3_kepler_propagation.py`, script: `L3_kepler_propagation.script.md` (67 passages, 44 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013.
Pages are printed page numbers. Vallado writes T for the time of the periapsis passage and P for the period.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Kepler's equation and Kepler's problem. | Vallado §2.2, p. 43; §2.3, p. 79 |
| open.2 | Kepler's problem: position at a given time. | Vallado §2.3, p. 79 |
| mot.1 | h = r² times the rate of the true anomaly. | Vallado §1.3.2, p. 24, Eq. (1-18) |
| mot.5 | Second law as the start of the time problem. | Vallado §2.2, p. 43 |
| mot.6 | Summary of the section, second law. | Vallado §2.2, p. 43, Eq. (2-2) |
| mean.1 | Definition of the mean anomaly and the mean motion. | Vallado §2.2, pp. 45–46, Eqs. (2-5) and (2-6) |
| mean.2 | Uniform motion on a circle with the same period, no direct geometric meaning in the orbit. | Vallado §2.2, p. 46 |
| mean.3 | The anomalies agree at periapsis and apoapsis and lie in the same half of the orbit. | Vallado §2.2, p. 46 |
| mean.5 | Two-line element sets give the mean anomaly. | Vallado §2.4.2, p. 106 |
| mean.6 | Summary of the section. | Vallado §2.2, pp. 45–46, Eqs. (2-5) and (2-6) |
| ecc.1 | Auxiliary circle. | Vallado §2.2, p. 44, Fig. 2-2 |
| ecc.2 | Eccentric anomaly at the centre, true anomaly at the focus. | Vallado §2.2, p. 44, Fig. 2-2 |
| ecc.3 | Coordinates from the focus. | Vallado §2.2, pp. 44–48, Eqs. (2-8) and (2-11) |
| ecc.4 | Distance r = a(1 − e cos E). | Vallado §2.2, p. 48, Eq. (2-11) |
| ecc.5 | Relation of E and ν. The half-angle formula is NOT shown (derivation D5). | Vallado §2.2, pp. 47–48 |
| ecc.7 | Summary of the section. | Vallado §2.2, pp. 44–48 |
| kep.1 | Area since periapsis, ratio b/a. | Vallado §2.2, pp. 43–45, Eqs. (2-2) and (2-3) |
| kep.2 | Sector minus triangle. | Vallado §2.2, pp. 44–45 |
| kep.3 | Area of the triangle. | Vallado §2.2, pp. 44–45 |
| kep.4 | Kepler's equation from the second law. | Vallado §2.2, p. 45, Eqs. (2-2) and (2-4) |
| kep.5 | Transcendental equation, no exact algebraic solution for E. | Vallado §2.2.5, p. 63 |
| kep.7 | Mixing degrees and radians is a common error. | Vallado §2.2.5, p. 66 |
| kep.8 | Summary of the section. | Vallado §2.2, pp. 45–46, Eqs. (2-4) and (2-6) |
| newt.1 | Newton's method for Kepler's equation. The combined step is NOT shown (derivation D6). | Vallado §2.2.5, pp. 64–65, Eq. (2-51) |
| newt.3 | Convergence trouble for small M and e close to 1. | Vallado §2.2.5, p. 65; p. 74, Fig. 2-10 |
| newt.5 | Start value; the choice itself is NOT shown (exercise). | Vallado §2.2.5, p. 65 and pp. 74–77 |
| newt.6 | Tolerance 10⁻⁸; complete revolutions in M and E. | Vallado §2.2.5, p. 65; §2.2, p. 46, Eq. (2-7) |
| newt.9 | Summary of the section. | Vallado §2.2.5, p. 65 and p. 74 |
| hyp.1 | Hyperbolic anomaly from an equilateral hyperbola, an area instead of an angle. | Vallado §2.2.3, pp. 53–54 |
| hyp.2 | Hyperbolic form of Kepler's equation and distance. | Vallado §2.2.3, p. 55, Eq. (2-33); p. 57, Eqs. (2-38) and (2-39) |
| hyp.3 | Mean motion with −a. | Vallado §2.2.3, p. 57, Eq. (2-39) |
| hyp.5 | Separate start values. The values themselves are NOT shown (exercise). | Vallado §2.2.5, p. 71 and pp. 74–77 |
| hyp.6 | Summary of the section. | Vallado §2.2.3, p. 55, Eq. (2-33); p. 57, Eqs. (2-38) and (2-39) |
| prop.1 | Kepler's problem by orbital elements. | Vallado §2.3.1, pp. 80–81, Algorithm 7 |
| prop.2 | f and g functions. | Vallado §2.3.1, pp. 82–83, Eq. (2-58) |
| prop.3 | f and g with the change of the true anomaly. | Vallado §2.3.1, p. 84, Eq. (2-64) |
| prop.5 | Form with the change of the eccentric anomaly. The formula for f is NOT shown (derivation D7). | Vallado §2.3.1, p. 85, Eq. (2-65) |
| prop.6 | Steps of the algorithm. | Vallado §2.3.1, p. 81; pp. 83–85 |
| prop.7 | Universal formulation for many satellites of all orbit types. | Vallado §2.2.4, p. 58 |
| prop.8 | Summary of the section. | Vallado §2.3.1, pp. 82–84, Eqs. (2-58) and (2-63) |
| ver.1 | Identity of the four coefficients. Its reason is NOT shown (check question of the lesson). | Vallado §2.3.1, pp. 83–84, Eq. (2-63) |
| ver.7 | Summary of the section. | Vallado §2.3.1, pp. 83–84, Eq. (2-63) |
| recap.1 | Repeats mean.6, ecc.7 and kep.8. | Vallado §2.2, pp. 43–48 |
| recap.2 | Repeats newt.9 and prop.8. | Vallado §2.2.5, pp. 63–65; §2.3.1, pp. 82–84 |

## Computed numbers

- Example orbit a = 26 560 km, e = 0.72: period 11.97 h, mean motion 30.1°/h, rate of the true anomaly 4.44°/min at the
  periapsis and 0.118°/min at the apoapsis (factor 38), 73 % of the time above 20 000 km.
- True anomaly after 1, 2, 3 h: 118.7°, 143.0°, 155.9°. E = 90°: M = 0.851 rad = 48.7°, t = 1.62 h, ν = 136°.
- Newton's method from E = M = 60°: 115.8°, 101.6°, 100.6°; error 3·10⁻⁹ rad after four steps.
- Steps with E = M as start, M = 0.5° … 179.5° in steps of 0.5°: at most 5 (e = 0.5), 8 (e = 0.9), 397 (e = 0.99; 11 % above 10).
- Hyperbola, 200 km, 3 km/s: e = 1.149; after one day M = 5.85, H = 2.71, r = 338 158 km.
- Lagrange coefficients from the periapsis: 600 s: f = 0.840, g = 569 s; 3600 s: f = −1.26.
- Runge-Kutta integration over one day against the analytical solution: 981 m (60 s), 0.55 m (10 s).
- Effect of J2 on a 550 km orbit (i = 97.6°): 42 km after one revolution, 626 km after one day.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L3_kepler_propagation.verification.md`.
