# m02.L4 Numerics and the gravity-gradient torque: claims table (v8)

Lecture: `L4_numerics.py`, script: `L4_numerics.script.md` (69 passages, 41 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press 2013.
**Fehlberg 1969** = E. Fehlberg, NASA TR R-315. **Doehring et al. 2024** = arXiv:2408.05470.
Pages are printed page numbers. The book writes J, L and r, the course I, **τ** and R.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The kinematic and the rate equation describe the motion completely. | M&C §3.3.2, p. 84 |
| open.2 | Landsat 4 and 6: about 47 m with a step of 1 min, 936 m on average with 3 min. | Vallado §8.5.1, p. 536 |
| state.1 | The two differential equations. | M&C §3.3.2, p. 84, Eqs. (3.79d) and (3.81) |
| state.2 | The gravity-gradient torque depends on the attitude, so the equations are coupled. | M&C §3.3.2, p. 84; §3.3.6.1, p. 104, Eq. (3.155) |
| state.3 | State of quaternion and rate. | M&C §3.3.2, p. 84, Eqs. (3.79d) and (3.81) |
| state.6 | Summary of the section. | M&C §3.3.2, p. 84 |
| rk.1 | Euler integrator; classical Runge-Kutta method with four derivatives. | Vallado §8.5, pp. 528–529, Eqs. (8-5) and (8-6) |
| rk.2 | Weighted average; single-step method. | Vallado §8.5, p. 529, Eq. (8-6) |
| rk.3 | Fifth-order local, fourth-order global error. | Vallado §8.5, p. 529 |
| rk.4 | Each stage has its own time and state. | Vallado §8.5, p. 529, Eq. (8-6) |
| rk.7 | Summary of the section. | Vallado §8.5, p. 529, Eq. (8-6) |
| step.1 | The step depends on the most rapidly varying component and on the accuracy. | Vallado §8.5.1, p. 536 |
| step.2 | One tenth of the smallest period as a rule of thumb. | Vallado §8.5.1, p. 536 |
| step.4 | Fourth-order global error. | Vallado §8.5, p. 529 |
| step.7 | Summary of the section. | Vallado §8.5, p. 529; §8.5.1, p. 536 |
| stab.1 | Stability of a one-step method: magnitude of the factor at most one. The factor is NOT shown (derivation D8). | Doehring et al. 2024, §2.2, p. 4, Eq. (2.7) |
| stab.5 | One tenth of the period as the usual starting value. The amplitudes are computed. | Vallado §8.5.1, p. 536 |
| stab.7 | Stability condition. The rest is computed. | Doehring et al. 2024, §2.2, p. 4, Eq. (2.7) |
| err.2 | Step doubling, Richardson's method. The factor between difference and error is NOT shown (exercise). | Fehlberg 1969, p. 16 |
| err.5 | Runge-Kutta-Fehlberg: two results of different order, step adjusted; advantage for eccentric orbits. | Vallado §8.5, pp. 530–531 |
| err.6 | Choice of a fixed step for a class of problems. | Vallado §8.5.1, pp. 536–537 |
| err.7 | Summary of the section. | Fehlberg 1969, p. 16 |
| cons.1 | Constant H in the inertial frame and constant kinetic energy. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eqs. (3.77) and (3.79b) |
| cons.5 | T contains only ω, H_N = Aᵀ H_B contains the attitude. | M&C §3.3.2, p. 83, Eqs. (3.77) and (3.79b) |
| cons.7 | Summary of the section. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.77) |
| grav.1 | Gravity decreases with the square of the distance. | M&C §3.3.6.1, pp. 103–104, Eqs. (3.150) and (3.153) |
| grav.3 | First-order expansion; the constant term vanishes for the centre of mass. | M&C §3.3.6.1, pp. 103–104, Eqs. (3.150)–(3.155) |
| grav.4 | τ = 3μ/R³ n × (I n). The component form is NOT shown (derivation D7). | M&C §3.3.6.1, p. 104, Eq. (3.155) |
| grav.5 | 1/R³, perpendicular to the radius vector, zero for a principal axis. | M&C §3.3.6.1, p. 104 |
| grav.6 | 3μ/R³ = 3n² for a circular orbit. | M&C §3.3.8, p. 114, Eqs. (3.180) and (3.181) |
| grav.9 | Summary of the section. | M&C §3.3.6.1, p. 104, Eq. (3.155) |
| lib.1 | Stable if the axis of the smallest moment points to the nadir. | M&C §3.3.6.1, p. 105 |
| lib.3 | Libration frequency in pitch. | M&C §3.3.8, p. 115, Eqs. (3.183) and (3.184) |
| lib.4 | Forced libration in an eccentric orbit, resonance at the mean motion. | M&C §3.3.8, p. 115, Eq. (3.183) |
| lib.5 | Amplitude 2en²/(n² − ω²). The numbers are own. | M&C §3.3.8, p. 115, Eq. (3.183) |
| lib.6 | Booms with a tip mass, time of the deployment, libration dampers. | M&C §3.3.6.1, p. 105 |
| lib.7 | No stability about the nadir vector, momentum wheel; order of the moments J3 < J1 < J2 for almost all designs. | M&C §3.3.6.1, pp. 105–106; §3.3.8, pp. 114–118 |
| lib.8 | Summary of the section. | M&C §3.3.6.1, p. 105 |
| recap.1 | Summary. | M&C §3.3.2, p. 84; Vallado §8.5, p. 529 |
| recap.2 | Summary. | Vallado §8.5.1, p. 536; Fehlberg 1969, p. 16 |
| recap.3 | Summary. | M&C §3.3.6.1, pp. 104–105, Eq. (3.155) |

## Computed numbers

- Satellite with the moments 24, 30, 12 kg m², rates (4, 2, 6) °/s = 7.5 °/s, one revolution 48 s.
- rk.5: one orbit (5,760 s), rates (0.02, 0.03, 0.08) °/s, step 10 s: error below 1e-6° with the torque at every stage, 0.75° with a constant torque.
- step.3 to step.5: attitude error after 1,000 s: 3° (5 s), 1.1° (4 s), 0.05° (2 s), 0.003° (1 s). Reference: step 0.1 s. Single precision: between
  0.001° and 0.01° for 1, 0.5 and 0.25 s.
- stab.3 to stab.5: oscillation with 1 Hz: factor 17 in 2 s (0.5 s), 4 % after 10 s (0.25 s), 96 % after 10 s and 78 % after 1 min (0.1 s), above
  99 % after 1 min (0.05 s).
- cons.2, cons.3: drift of H in 300 s: 21, 1.3, 0.08 parts per million (2, 1, 0.5 s). With 1 µN m about axis 3: about 70 for all steps.
- R = 6,928 km (550 km), 3μ/R³ = 3.6e-6 1/s². grav.2: 29 µN. grav.7: 7.4 µN m at 10°, 22 µN m at 45°. grav.8: 0.64 N m s per day.
- lib.2: nonlinear pitch equation, 3 orbits. lib.3: 87 min and 96 min. lib.5: e = 0.001: 0.57°, and 0.06° for a nadir moment close to zero.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L4_numerics.verification.md`.
