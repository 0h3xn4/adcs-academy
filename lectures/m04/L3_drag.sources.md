# m04.L3 Atmospheric drag and orbit lifetime: claims table (v8)

Lecture: `L3_drag.py`, script: `L3_drag.script.md` (73 passages, 44 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013. Printed page numbers.
**NRLMSIS 2.1** = J. T. Emmert et al., "NRLMSIS 2.1: An Empirical Model of Nitric Oxide Incorporated Into MSIS", *Journal of
Geophysical Research: Space Physics* 127 (10), 2022, doi 10.1029/2022JA030896; computed with the program pymsis 0.13.0.
**Fang** = T.-W. Fang et al., "Space Weather Environment During the SpaceX Starlink Satellite Loss in February 2022", *Space Weather*
20 (11), 2022, doi 10.1029/2022SW003193 (abstract).
**FCC** = Federal Communications Commission, "Space Innovation; Mitigation of Orbital Debris in the New Space Age", *Federal Register*
89 FR 65217, 9 August 2024 (47 CFR 25.283(e) on p. 65223, the earlier 25 years on p. 65218).
**Shukla and Sawant** = arXiv:2408.13562, 2024 (abstract and section 1).

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Drag is the second strongest influence near the Earth and not conservative. The ratio is computed. | Vallado §8.6.2, p. 551 |
| acc.1 | Equation of the drag acceleration. | Vallado §8.6.2, p. 551, Eq. (8-28) |
| acc.2 | Drag coefficient about 2.2 (flat plate), spheres 2.0 to 2.1, seldom more than three digits. | Vallado §8.6.2, pp. 551–552 |
| acc.3 | Area normal to the velocity; attitude for high precision. | Vallado §8.6.2, p. 552 |
| acc.4 | Ballistic coefficient m/(C_D A); many organizations use the reciprocal. | Vallado §8.6.2, p. 552 |
| acc.7 | Summary of the section. | Vallado §8.6.2, pp. 551–552, Eq. (8-28) |
| rel.1 | Velocity relative to the rotating atmosphere. | Vallado §8.6.2, p. 552 |
| rel.3 | Factor for the rotation of the atmosphere. The values are computed. | Vallado §9.6.2, p. 675 |
| rel.5 | The rotation follows a little behind the Earth; winds are superimposed. | Vallado §8.6.2, p. 552 |
| rel.6 | Summary of the section. | Vallado §8.6.2, p. 552 |
| atm.1 | Hydrostatic equation and gas law; exponential model. | Vallado §8.6.2, pp. 553 and 565, Eq. (8-33) |
| atm.2 | Meaning of the scale height in the equation. | Vallado §8.6.2, p. 565, Eq. (8-33) |
| atm.3 | Values of the scale height. The temperature and the molecular mass are in Eq. (8-29). | Vallado §8.6.2, p. 567, Table 8-4 |
| atm.4 | Bands of the exponential model. The course uses the 19 rows from 100 to 1000 km. | Vallado §8.6.2, pp. 566–567, Table 8-4 |
| atm.5 | Curve computed from the table. | Vallado §8.6.2, p. 567, Table 8-4 |
| atm.6 | Altitude above the ellipsoid in Eq. (8-33); latitudinal variation. The factor is computed. | Vallado §8.6.2, pp. 553 and 565, Eq. (8-33) |
| atm.8 | A simple approach for general studies; analytical integrals. | Vallado §8.6.2, pp. 565 and 567 |
| atm.9 | Summary of the section. | Vallado §8.6.2, p. 565, Eq. (8-33) |
| var.1 | Heating by extreme ultraviolet radiation (almost immediate) and by charged particles (delayed); higher density at higher altitudes. | Vallado §8.6.2, p. 553 |
| var.2 | F10.7: definition, unit, typical values from less than 70 to more than 300. | Vallado §8.6.2, p. 560 |
| var.3 | Densities of NRLMSIS 2.1, computed: mean over the globe, the day and four dates of 2027, Ap = 10. | NRLMSIS 2.1 (Emmert et al., 2022) |
| var.4 | Ratios computed from the same densities. | NRLMSIS 2.1 (Emmert et al., 2022) |
| var.5 | Cycle of 11 years; differs from cycle to cycle. The curve is a sketch. | Vallado §8.6.2, p. 555 |
| var.6 | Diurnal bulge at 14:00 to 14:30, minimum near 4:00. The ratio is computed with NRLMSIS 2.1. | Vallado §8.6.2, p. 554; NRLMSIS 2.1 (Emmert et al., 2022) |
| var.7 | 38 of 49 satellites lost; density increase of 50 to 125 % between 200 and 400 km in the simulations. | Fang et al. (2022), Space Weather 20 |
| var.8 | No model is best for all applications; time-varying models need accurate data; flux and geomagnetic activity are difficult to predict. | Vallado §8.6.2, pp. 553 and 565 |
| var.9 | Summary of the section. | Vallado §8.6.2, pp. 553–555 |
| ene.1 | Work of the disturbing force. | Vallado §9.6.2, p. 676, Eq. (9-51) |
| ene.2 | Energy of the orbit. The decay rate is NOT shown (derivation D6). | Vallado §9.6.2, p. 676 |
| ene.4 | Drag paradox. The velocities are computed. | Vallado §9.6.2, pp. 676–677, Table 9-3 |
| ene.5 | Changes of kinetic and potential energy: −ΔE and 2 ΔE. | Vallado §9.6.2, p. 676, Eq. (9-52) |
| ene.9 | Summary of the section. | Vallado §9.6.2, p. 676 |
| ecc.1 | Drag is strongest at the perigee. The share is computed for an own orbit. | Vallado §9.6.2, p. 676 |
| ecc.2 | Contraction of the orbit: perigee almost constant, apogee shrinks. The picture is a sketch. | Vallado §9.6.2, pp. 676–677, Fig. 9-10 |
| ecc.4 | Third-body effects change the perigee height and the lifetime. | Vallado §9.6.2, p. 678 |
| ecc.6 | Summary of the section. | Vallado §9.6.2, pp. 676–677 |
| dsg.1 | Re-entry time depends on the atmospheric model and the solar flux; area, drag coefficient, tumbling. | Vallado §10.10.2, p. 833; §9.6.2, pp. 678–679 |
| dsg.2 | Lifetime computed with NRLMSIS 2.1 and constant activity. | NRLMSIS 2.1 (Emmert et al., 2022) |
| dsg.3 | Five years after the end of the mission below 2000 km; earlier benchmark of 25 years. | FCC (2024), 89 FR 65217, §25.283(e) |
| dsg.6 | Drag sail: larger area, larger drag. The lifetimes are computed. | Shukla and Sawant (2024), arXiv:2408.13562 |
| dsg.8 | The effective drag coefficient is solved for in the orbit determination. The errors are computed. | Vallado §9.6.2, p. 679 |
| dsg.9 | Summary of the section. | Vallado §10.10.2, p. 833 |
| recap.1 | Repeats acc.7, atm.9 and var.9. | Vallado §8.6.2, pp. 551–552 and 565 |
| recap.2 | Repeats ene.9, ecc.6 and life.8. | Vallado §9.6.2, pp. 676–677 |

## Computed numbers

- Reference satellite: 110 kg, 0.5 m², drag coefficient 2.2, B = 100 kg/m², circular orbit at 550 km.
- Static model at 550 km: 3.18·10⁻¹³ kg/m³, 9.2·10⁻⁸ m/s², 2.9 m/s per year, 14.5 m per day; 450 km 14.6 m/s; 350 km 2.8·10⁻⁶ m/s², 89 m/s per year.
- Power of the drag with the rotation: 0.871 (0°), 0.922 (53°), 1.019 (97.6°); largest angle in a polar orbit 3.8°.
- NRLMSIS 2.1, flux 200 against 70: 4.4 (300 km), 8.8 (400 km), 19.7 (550 km). Over the day at 550 km, equator, flux 120: 4.8.
- Velocity 400 km against 550 km: +83.5 m/s. Along the track at 400 km: 12.3 km after 1 day, 601 km after 7 days; 20 % of it 2.5 km and 22 km (3 days).
- 250 × 1500 km: 93 % of the loss within ±30° of eccentric anomaly; 776 days until the perigee is at 150 km; half the time: 242 × 1114 km.
- Lifetime with the static model: 300 km 39 days, 400 km 309 days, 500 km 5.1 years, 550 km 11.7 years, 600 km 26 years, 700 km 115 years; from 200 km 2.0 days.
- Constant activity, NRLMSIS 2.1: 5.3 years (200), 79 years (70). Five years: 540, 499 and 459 km for B = 50, 100, 200 kg/m².
- Transfer 550 to 400 km: 83 m/s. Area 2 m²: 2.9 years, 4 m²: 1.5 years.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L3_drag.verification.md`.
