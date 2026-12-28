# m02.L3 Axisymmetric torque-free motion: claims table (v8)

Lecture: `L3_axisymmetric.py`, script: `L3_axisymmetric.script.md` (73 passages, 44 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
Pages are printed page numbers. The book writes J_t and J_3, L and E_k, the course I_t and I_a, **τ** and T. The book calls the motion of the
axis of symmetry around H the inertial nutation, the course calls it the inertial precession.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Closed solution for two equal principal moments. | M&C §3.3.4.1, p. 90 |
| open.2 | Spin stabilisation: early use, comeback with small satellites. Dual-spin spacecraft. A reaction wheel is axisymmetric. | M&C §3.3.3.1, pp. 84–85; Ch. 1, p. 7; §3.3.5.1, p. 100 |
| axi.1 | Axial and transverse moment. | M&C §3.3.3.1, p. 87; §3.3.4.1, p. 90 |
| axi.2 | Axes 1 and 2 are any two axes of the transverse plane. | M&C §3.3.3.1, p. 87 |
| axi.3 | Oblate: axial moment larger. Prolate: smaller. | M&C §3.3.4.1, p. 94, Fig. 3.4 |
| axi.6 | Summary of the section. | M&C §3.3.4.1, pp. 90 and 94 |
| body.1 | The axial rate is exactly constant. | M&C §3.3.4.1, p. 90, Eqs. (3.93) and (3.94) |
| body.2 | Two linear equations. The value of the constant is NOT shown (derivation D5). | M&C §3.3.4.1, p. 90, Eqs. (3.94a) and (3.94b) |
| body.3 | Transverse rate with constant magnitude and constant rate of direction; the momentum turns with the same rate. | M&C §3.3.4.1, pp. 90–91, Eqs. (3.96)–(3.100) |
| body.5 | Sense of the rotation for oblate and prolate bodies (the book states it for its rate with the opposite sign). | M&C §3.3.4.1, p. 91 |
| body.6 | The book's body nutation rate has the opposite sign, ω_p = −λ. | M&C §3.3.4.1, pp. 90–91, Eq. (3.98) |
| body.7 | The rate relative to the spin rate depends only on the inertia ratio. The formula is NOT shown (derivation D5). | M&C §3.3.4.1, p. 90, Eq. (3.98) |
| body.8 | No nutation in the body frame for equal moments. | M&C §3.3.4.1, p. 91 |
| body.9 | Summary of the section. | M&C §3.3.4.1, pp. 90–91 |
| space.1 | H constant; H, ω and the axis of symmetry are coplanar. The reason is NOT given (question of the lesson). | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.4.1, p. 91, Eq. (3.101) |
| space.2 | ω is the sum of two vectors that are not perpendicular. | M&C §3.3.4.1, p. 92, Eq. (3.111) |
| space.3 | Constant inertial rate; names in course and book. The value is NOT shown (derivation D6). | M&C §3.3.4.1, p. 92, Eqs. (3.109)–(3.111) |
| space.4 | cos θ = I_a ω3 / H and sin θ = I_t ω_t / H, constant. | M&C §3.3.4.1, p. 92, Eqs. (3.105) and (3.106) |
| space.6 | The body cone angle follows from the rates: tan β = ω_t / ω3. | M&C §3.3.4.1, p. 93, Eq. (3.114) |
| space.8 | Transverse and axial component of H. The advice about the arctangent is an own conclusion. | M&C §3.3.4.1, p. 92, Eqs. (3.106) and (3.107) |
| space.9 | Summary of the section. | M&C §3.3.4.1, pp. 91–93 |
| cones.1 | Body cone. | M&C §3.3.4.1, p. 93 |
| cones.2 | Space cone, tangent along ω. | M&C §3.3.4.1, p. 93 |
| cones.3 | Rolling without slipping. | M&C §3.3.4.1, p. 93 |
| cones.4 | Prolate: the space cone is outside the body cone. The oblate case is NOT described (question of the lesson). | M&C §3.3.4.1, p. 94 and Fig. 3.4 |
| cones.6 | Summary of the section. | M&C §3.3.4.1, p. 93 |
| exact.1 | Both angles are linear in time. | M&C §3.3.4.1, pp. 91–92, Eqs. (3.108) and (3.110) |
| exact.2 | The attitude is a product of three rotations. The order is NOT given (task of the lesson). | M&C §3.3.4.1, pp. 91–92, Eq. (3.105) |
| exact.7 | Three different moments: Jacobian elliptic functions, variable nutation angle. | M&C §3.3.4.2, pp. 94–95 |
| exact.9 | Summary of the section. | M&C §3.3.4.1, pp. 91–92 |
| stiff.1 | A transverse torque changes the direction of H. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.3.1, p. 85, Eq. (3.82) |
| stiff.2 | Rate of the direction: torque / H. | M&C §3.3.3.1, p. 85, Eq. (3.82) |
| stiff.6 | The same relation for a commanded rotation. | M&C §3.3.3.1, p. 85, Eq. (3.82) |
| stiff.7 | Dual-spin and momentum-bias spacecraft. | M&C Ch. 1, pp. 7–8; §3.3.8, p. 116 |
| stiff.8 | Summary of the section. | M&C §3.3.3.1, p. 85, Eq. (3.82) |
| damp.1 | Kinetic energy with the axial and the transverse component of H. | M&C §3.3.3.1, p. 87, Eqs. (3.87) and (3.88) |
| damp.2 | Dissipation leads to the rotation about the axis of the largest moment. | M&C §3.3.3.1, p. 87, Eq. (3.87); §3.3.3.2, p. 88 |
| damp.4 | Viscous ring nutation damper; Space Technology 5. | M&C §3.3.3.2, p. 88; §4.12, pp. 170–171 |
| damp.5 | A ring that is not filled completely can lose its damping. Bellows for the thermal expansion. | M&C §4.12, p. 171 |
| damp.6 | Slosh dissipates energy and destabilises a spin about the axis of the smallest moment. | M&C §3.3.3.2, p. 88; §3.3.5.2, p. 102 |
| damp.8 | Summary of the section. | M&C §3.3.3.2, p. 88 |
| recap.1 | Summary. | M&C §3.3.4.1, pp. 90–91 |
| recap.2 | Summary. | M&C §3.3.4.1, pp. 92–93, Eq. (3.106) |
| recap.3 | Summary. | M&C §3.3.3.1, p. 85, Eq. (3.82); §3.3.3.2, p. 88 |

## Computed numbers

- Satellite: I_t = 12, I_a = 16 kg m², spin 30 °/s, transverse rate 3 °/s. H = (0.63, 8.38) N m s, θ = 4.3°, period of the gyro signals 36 s, period
  around H 9 s (Runge-Kutta, step 0.05 s).
- Kick stage: I_t = 90, I_a = 24 kg m², spin 360 °/s, transverse rate 5 °/s. θ = 3.0°, angle of ω 0.8°, half angle of the space cone 2.2°.
- body.8: moments 15.8 and 16 kg m².
- exact.4, exact.5: attitude error after 1,000 s: 1.2° (step 1 s), 0.08° (0.5 s), factor 16. Reference: the same method with 0.1 s.
- exact.6: the wrong sign in the kinematic equation gives more than 100° after 3 s.
- exact.8: moments 11.76, 12.24, 16: θ from 4.2° to 4.6°, attitude difference 2.7° after 1,000 s.
- stiff.3, stiff.4: 10 µN m for one hour: 309° without spin, 0.25° with spin, 5.9° per day. stiff.5: H = 50 N m s, 30 revolutions per minute.
  stiff.6: 90° with 10 mN m: 22 min.
- imp: impulse 7.9 N m s on the kick stage: tilt of H 3.0°, period 3.7 s, maximum 6.0°. Burn of 500 m/s: 26 m/s lateral, loss below 1 %.
  Second impulse after half a period: θ below 0.02°. Interval 10 % wrong: 0.9°.
- damp.3: energy of the nutation 4 mJ of 2.2 J. damp.6: assumed damping.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L3_axisymmetric.verification.md`.
