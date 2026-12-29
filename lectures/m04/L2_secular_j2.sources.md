# m04.L2 Secular J2 effects and Sun-synchronous orbits: claims table (v8)

Lecture: `L2_secular_j2.py`, script: `L2_secular_j2.script.md` (80 passages, 56 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013.
Pages are printed page numbers.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | J2 changes the node, the argument of perigee and the mean anomaly secularly. | Vallado §9.6.1, p. 647 |
| osc.1 | Definition of the osculating elements. | Vallado §9.2, p. 616 |
| osc.3 | Short-periodic, long-periodic and secular changes. The curves are a sketch. | Vallado §9.2, pp. 614–615, Fig. 9-1 |
| osc.4 | Series of an element. The slide shows ω, ν and typical terms instead of the letters of the book. | Vallado §9.2, p. 616, Eq. (9-1) |
| osc.5 | Definition and use of mean elements. | Vallado §9.2, p. 616 |
| osc.6 | Many kinds of mean elements; consistency of theory and elements. | Vallado §9.2, p. 616; §9.9, p. 708 |
| osc.7 | A mean a replaced by an osculating a gives a drift along the track (formula 3n/(2a) Δa Δt). The numbers are computed. | Vallado §9.9, p. 708 |
| osc.8 | Numerical methods use osculating values, analytical theories their own mean elements. | Vallado §9.9, p. 708 |
| osc.9 | Summary of the section. | Vallado §9.2, pp. 614–616 |
| avg.1 | Disturbing function R = U minus the two-body part. | Vallado §9.6.1, p. 647 |
| avg.2 | sin(latitude) = sin i sin(ω + ν). | Vallado §9.6.1, p. 648 |
| avg.3 | Average over the mean anomaly. | Vallado §9.6.1, pp. 648–649 |
| avg.4 | Averaged disturbing function; the form (2 − 3 sin² i)/4 is equal to the form of the book with n²a³ = μ. | Vallado §9.6.1, p. 649, Eq. (9-36) |
| avg.5 | Lagrange planetary equations. | Vallado §9.3.1, p. 626, Eq. (9-12) |
| avg.6 | No secular change of a, e, i. | Vallado §9.6.1, p. 656 |
| avg.7 | Secular change of node, perigee and mean anomaly. | Vallado §9.3.1, p. 626, Eq. (9-12); §9.6.1, p. 647 |
| avg.8 | First-order theory: mean or osculating values give a difference of the order J2². Singular for e = 0 and i = 0. | Vallado §9.6.1, pp. 649–650; §9.3.1, p. 626 |
| avg.9 | Summary of the section. | Vallado §9.6.1, pp. 649 and 656 |
| node.1 | Force component toward the equator, torque about the line of nodes. | Vallado §9.6.1, pp. 658–659, Fig. 9-3 |
| node.2 | Gyroscopic reaction of the orbit. | Vallado §9.6.1, p. 659 |
| node.3 | Regression for direct orbits, zero at 90°. | Vallado §9.6.1, pp. 659–660 |
| node.4 | Lagrange equation of the node. The result is NOT shown (derivation D3). | Vallado §9.6.1, p. 649 |
| node.5 | Shape of the curves. Own altitudes, computed numerically. | Vallado §9.6.1, p. 660, Fig. 9-4 |
| node.9 | Summary of the section. | Vallado §9.6.1, pp. 658–660 |
| sun.1 | Purpose: constant orientation to the Sun, power, viewing conditions. | Vallado §11.4.1, p. 862 |
| sun.2 | 360° in 365.242 189 7 days = 0.985 647° per day; line of nodes and Sun keep a constant angle. | Vallado §11.4.1, p. 863 |
| sun.3 | Local time of the ascending node as the name of the orbit. | Vallado §11.4.1, p. 864, Fig. 11-11 |
| sun.4 | Mean time of the node; equation of time up to +16 minutes. | Vallado §3.5, p. 178; §11.4.1, p. 864 |
| sun.5 | 0600 and 1800 orbits: panels perpendicular to the Sun. | Vallado §11.4.1, p. 864 |
| sun.8 | Summary of the section. | Vallado §11.4.1, p. 863 |
| dsg.1 | The condition is usually solved for the inclination; the initial node sets the angle to the Sun. | Vallado §11.4.1, pp. 863–864 |
| dsg.2 | Retrograde orbits. The values are computed. The formula is NOT shown (derivation D4). | Vallado §11.4.1, p. 863; §9.6.1, p. 660 |
| dsg.4 | Sensitivity of the node rate to the inclination; larger than to a and e. The numbers are computed. | Vallado §11.4.1, pp. 865–866, Eq. (11-17) |
| dsg.5 | The Sun changes the inclination because of the constant geometry. | Vallado §11.4.1, p. 866 |
| dsg.6 | Linear change of the rate, quadratic change of the node. The numbers are computed. | Vallado §11.4.1, pp. 867–868, Eq. (11-21) |
| dsg.7 | Correction of the inclination beyond the nominal value, drift through the window. Own window and own numbers. | Vallado §11.4.1, pp. 866–868, Fig. 11-13 |
| dsg.8 | Velocity change perpendicular to the plane, best at the equator. | Vallado §11.4.1, pp. 866–867, Eq. (11-18) |
| dsg.9 | Summary of the section. | Vallado §11.4.1, pp. 863 and 865–867 |
| per.1 | Lagrange equation of the argument of perigee. | Vallado §9.6.1, p. 650 |
| per.2 | Rate of the argument of perigee; 5 cos² i − 1 = 4 − 5 sin² i. | Vallado §9.6.1, p. 651, Eq. (9-39) |
| per.3 | Zero at 63.4° and 116.6°. The curve is computed. | Vallado §9.6.1, p. 660 |
| per.4 | Critical inclination. | Vallado §9.6.1, p. 660 |
| per.5 | Molniya orbits: apogee over northern latitudes for long periods. | Vallado §9.9.2, pp. 714–715 |
| per.7 | Molniya inclination near the critical value; third-body forces act on these orbits. | Vallado §9.9.2, p. 714 |
| per.8 | Rate of the mean anomaly. | Vallado §9.6.1, pp. 651–652, Eq. (9-41) |
| per.10 | Summary of the section. | Vallado §9.6.1, pp. 651–652 and 660 |
| frz.1 | Most missions don't fly at the critical inclination. | Vallado §11.4.4, p. 886 |
| frz.2 | J3 and the asymmetry north to south; 1/e in the rate of the perigee. | Vallado §8.6.1, p. 548, Fig. 8-4; §11.4.4, p. 886 |
| frz.3 | Closed circles of (e cos ω, e sin ω) about the frozen values. | Vallado §11.4.4, p. 886 |
| frz.4 | ω = 90° and the eccentricity from J2 and J3. The formula is NOT shown (drill); the value is computed numerically. | Vallado §11.4.4, pp. 886–887 |
| frz.5 | Oscillation about the frozen values; its size depends on the displacement. | Vallado §11.4.4, pp. 886–887 |
| frz.6 | Passive control of the altitude. | Vallado §11.4.4, p. 886 |
| frz.7 | Mean elements plus short-periodic part; Landsat 6: 0.00105 with J2 and J3, 0.00115 with harmonics up to 21 (10 %). | Vallado §11.4.4, pp. 886–887 |
| frz.8 | Summary of the section. | Vallado §11.4.4, p. 886 |
| recap.1 | Repeats osc.5, avg.6 and avg.7. | Vallado §9.2, p. 616; §9.6.1, pp. 649 and 656 |
| recap.2 | Repeats sun.2, per.4 and frz.8. | Vallado §11.4.1, p. 863; §9.6.1, p. 660 |

## Computed numbers

- Reference orbit: 550 km, e = 0.001, i = 97.6°, Ω = 30°, ω = 40°, period 95.65 min.
- Node rate in ° per day: 53° −4.49 (550 km), −3.28 (1200 km); 97.6° +0.987 and +0.721. 350 km against 550 km at 53°: 0.485, 60° in 124 days.
- Hohmann transfer 350 to 550 km 112 m/s; rotation of the node by 60° at 53°: 47.1° between the planes, 6058 m/s.
- Osculating minus mean semi-major axis at the start 1.62 km: 230 km after one day.
- Eclipse at 550 km (cylinder): node 10:30 34.1 to 35.1 min; node 6:00 up to 21.7 min on 99 days.
- Sun-synchronous inclination: 96.7° (300 km), 97.6° (550 km), 100.4° (1200 km). +0.1°: 4.7° per year; −10 km: 1.8° per year.
- Solar effect on the inclination, node 22:30: −0.032° per year, 4.2 m/s per year; node 0.75°, 3.0°, 6.7° after 1, 2, 3 years; window ±1.5°: 4.0 years.
- Perigee: 14.9° per day at 0°, −3.7° at 90°, −3.40° at 97.6° (one turn in 106 days); mean anomaly −3.53°; together 839 km per day, nodal period +7.4 s.
- 26 560 km, e = 0.72: 34.3° per year at 55°, 0.13° at 63.4°; latitude of the apogee 42.6° and 17.4°.
- Frozen eccentricity 0.00107 (J2 and J3, numerical average).
- Fit of the node over 15 revolutions 0.98674, formula 0.98656 ° per day. The reason of the difference is NOT given (question 3 of the lesson).

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L2_secular_j2.verification.md`.
