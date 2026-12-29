# m02.L2 Euler's equations and spin stability: claims table (v8)

Lecture: `L2_euler_equations.py`, script: `L2_euler_equations.script.md` (69 passages, 51 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Mardešić et al. 2020** = P. Mardešić et al., *Geometric Origin of the Tennis Racket Effect*, Phys. Rev. Lett. 125, 064301, arXiv:2003.13539v2.
Pages are printed page numbers (PDF pages for the arXiv file). The book writes J, L and E_k, the course I, **τ** and T.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Euler's rotational equation. | M&C §3.3.2, p. 84, Eq. (3.81) |
| open.3 | Explorer 1 was intended to spin about its longitudinal axis and entered a flat spin. | M&C §3.3.3.2, p. 88 |
| mom.1 | dH/dt = τ about the centre of mass in an inertial frame. | M&C §3.3.1, pp. 78–79, Eqs. (3.53) and (3.58) |
| mom.2 | Internal forces give no net torque (strong law of action and reaction). | M&C §3.3.1, p. 78, Eq. (3.53) |
| mom.3 | Valid for an accelerated centre of mass, only in a frame that does not rotate. | M&C §3.3.1, p. 79 |
| mom.4 | The inertia is constant in the body frame. | M&C §3.3.2, p. 80 |
| mom.5 | Summary of the section. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 80 |
| trans.1 | v_B = A v_N, differentiated. | M&C §3.1.3, p. 70, Eqs. (3.13) and (3.14) |
| trans.2 | dA/dt = −[ω×] A inserted. | M&C §3.1.1, p. 68, Eq. (3.3); §3.1.3, p. 70, Eq. (3.14) |
| trans.3 | Transport theorem, valid for any vector. | M&C §3.1.3, p. 70, Eq. (3.14) |
| trans.6 | Summary of the section. | M&C §3.1.3, p. 70, Eq. (3.14) |
| euler.1 | τ = (dH/dt)_B + ω × H. | M&C §3.3.2, p. 84, Eq. (3.80) |
| euler.2 | Euler's equation. | M&C §3.3.2, p. 84, Eqs. (3.80) and (3.81) |
| euler.3 | The book calls the terms ω × H gyroscopic torques. | M&C §3.3.7, p. 112 |
| euler.4 | H and ω are parallel only for a rotation about a principal axis; a steady rate without torque needs one. | M&C §3.3.2, p. 83; §3.3.3.1, p. 85 |
| euler.7 | Solved for the angular acceleration; principal axes give no advantage in a computer. | M&C §3.3.2, p. 84, Eq. (3.81) |
| euler.9 | Summary of the section. | M&C §3.3.2, p. 84, Eq. (3.81) |
| wheel.1 | H = I ω + h with the inertia of the entire spacecraft with locked wheels. | M&C Problem 3.8, p. 120 |
| wheel.2 | Equation of motion with wheels in this form. | M&C Problem 3.8, p. 120 |
| wheel.3 | Newton's third law: the body feels the negative motor torque. | M&C Problem 3.8, p. 120; §3.3.5.1, p. 102, Eq. (3.147) |
| wheel.4 | The term ω × h. The component form is NOT shown (derivation D4). | M&C Problem 3.8, p. 120 |
| wheel.6 | The main text of the book uses the axial wheel momentum relative to inertial space. | M&C §3.3.5.1, pp. 100–102, Eqs. (3.139)–(3.147); Problem 3.8, p. 120 |
| wheel.7 | Total momentum test of the Hubble Space Telescope for gyro and tachometer failures. | M&C §3.3.7, pp. 111–112, Eq. (3.173) |
| wheel.8 | Summary of the section. | M&C Problem 3.8, p. 120 |
| inv.1 | H in the inertial frame and the kinetic energy are constant. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eqs. (3.75)–(3.77) |
| inv.2 | H moves on a sphere in the body frame. | M&C §3.3.3.1, p. 85 |
| inv.5 | H_N = Aᵀ H_B is constant as a vector. The proof that a wrong sign keeps the scalars is NOT shown (question of the lesson). | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.79b) |
| inv.6 | Summary of the section. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.77) |
| pol.1 | Intersection of the momentum sphere and the energy ellipsoid. | M&C §3.3.3.1, pp. 85–86, Eq. (3.85) |
| pol.2 | Closed curves around the minor and the major axis (own moments 10, 14 and 18). | M&C §3.3.3.1, pp. 86–87 and Fig. 3.2 |
| pol.3 | Separatrices through the intermediate axis. | M&C §3.3.3.1, p. 87, Eq. (3.89) |
| pol.4 | Polhode: the path of ω on the inertia ellipsoid. | M&C §3.3.3.3, p. 89 |
| pol.5 | H²/(2T) lies between the smallest and the largest moment. The value it is compared with is NOT said (question of the lesson). | M&C §3.3.3.1, p. 87, Eq. (3.86) |
| pol.6 | Summary of the section. | M&C §3.3.3.1, pp. 85–87 |
| stab.1 | Rotation of the momentum by a transverse torque: τ Δt / H. | M&C §3.3.3.1, pp. 84–85, Eq. (3.82) |
| stab.2 | Linearisation near a principal axis. | M&C §3.3.3.1, p. 86 |
| stab.3 | Second derivative = −k × disturbance. The constant is NOT shown (derivation D3). | M&C §3.3.3.1, p. 86 |
| stab.4 | Periodic near the major and minor axis, exponential growth near the intermediate axis. | M&C §3.3.3.1, p. 86 |
| stab.6 | The free motion of a triaxial body is periodic. The numbers are computed. | M&C §3.3.4.2, pp. 95–96 |
| stab.8 | Observation of Dzhanibekov in 1985. | Mardešić et al. 2020, p. 1 |
| stab.9 | Summary of the section. | M&C §3.3.3.1, pp. 85–87 |
| diss.1 | Flexible parts and moving liquids dissipate energy, H stays constant. | M&C §3.3.5, p. 99; §3.3.3.2, p. 88 |
| diss.2 | T = H²/(2I): highest for the minor axis, lowest for the major axis. | M&C §3.3.3.1, pp. 86–87, Eqs. (3.85) and (3.86) |
| diss.5 | Flat spin of Explorer 1, attributed to its four wire antennas. | M&C §3.3.3.2, p. 88 |
| diss.6 | The sign of the final spin depends on the crossing of the separatrix. | M&C §3.3.3.2, p. 88 |
| diss.7 | Spin-stabilised spacecraft are designed more disc-shaped; slosh destabilises a spin about the minor axis. The advice is an own conclusion. | M&C §3.3.3.2, p. 88; §3.3.5.2, p. 102 |
| diss.8 | Passive nutation dampers. | M&C §3.3.3.2, p. 88 |
| diss.9 | Summary of the section. | M&C §3.3.3.2, p. 88 |
| recap.1 | Summary. | M&C §3.3.1, p. 79, Eq. (3.58); §3.1.3, p. 70, Eq. (3.14); §3.3.2, p. 84, Eq. (3.81) |
| recap.2 | Summary. | M&C Problem 3.8, p. 120; §3.3.1, p. 79, Eq. (3.58) |
| recap.3 | Summary. | M&C §3.3.3.1, pp. 85–87; §3.3.3.2, p. 88 |

## Computed numbers

- trans.4: 40 µT × 1 °/s = 0.7 µT/s.
- Satellite of lecture 2.1. euler.5: ω = (0, 0.5, 0) °/s: ω × Iω = (−1.8, 0, 0) mN m. euler.8: 12.6 mN m about axis 2:
  (0, 0.023, 0.004) °/s², division by the diagonal 0.020.
- wheel.3: 0.050 / 143.6 = 0.02 °/s². wheel.5: ω × h with h = (4, 0, 0) N m s: (0, 0, −35) mN m, 19 times the value of euler.5.
- Small spacecraft with the moments 10, 14, 18 kg m², spin 30 °/s, 1 % on the other axes. Runge-Kutta, step 0.1 s: relative errors of H and T
  below 1e-8 in 240 s. Minor and major axis: angle to H below 2°. Intermediate axis: factor e in 6.4 s, 90° after 44 s, then every 76 s.
  Disturbance 0.1 %: 15 s later.
- inv.4, inv.5: start (0.3, 0.2, 0.4) rad/s with the correct and with the wrong sign.
- diss.3 to diss.6: damping model dH/dt = H × ω + k H × (H × ω), start 2° from the minor axis. k = 0.006: 45° after 9 min, final state after
  17 min, energy 56 %, rate 16.7 °/s, ends at the negative major axis. k = 0.004: ends at the positive major axis.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L2_euler_equations.verification.md`.
