# m01.L3 Quaternions: claims table (v8)

Lecture: `L3_quaternions.py`, script: `L3_quaternions.script.md` (63 passages, 38 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Solà 2017** = J. Solà, *Quaternion kinematics for the error-state Kalman filter*, arXiv:1711.02508.
Pages are printed page numbers. The lecture writes the angle φ and the vector part q_v, M&C writes ϑ and q_1:3.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The quaternion is the representation of choice for attitude estimation. | M&C §6.1.2, p. 237 |
| open.2 | No three-parameter set without singular points; quaternion: four components, one constraint, matrix: nine and six. | M&C §2.9.2, p. 45; §2.9.3, p. 46 |
| open.3 | Two product definitions; the conventions of every equation have to be checked. | M&C §2.7, p. 38 |
| def.1 | q = (e sin(φ/2), cos(φ/2)). | M&C §2.9.3, p. 45, Eq. (2.124) |
| def.2 | Vector part q_1:3 and scalar part q4 as the last element. Other authors put it first as q0 (p. 38). | M&C §2.7, p. 37, Eq. (2.81) |
| def.3 | Rotations are described by unit quaternions; one norm constraint. | M&C §2.9.3, p. 46 |
| def.6 | Small angles: rotation vector = 2 q_v. | M&C §2.10, p. 59, Eq. (2.184) |
| def.7 | Summary of the section. | M&C §2.9.3, p. 45, Eq. (2.124) |
| mat.1 | Matrix from axis and angle. | M&C §2.9.1, p. 42, Eq. (2.108) |
| mat.2 | Half angle identities lead from Eq. (2.108) to Eq. (2.125). | M&C §2.9.3, p. 45, Eqs. (2.124)–(2.125) |
| mat.3 | A(q) = (q4² − |q_v|²) I − 2 q4 [q_v×] + 2 q_v q_vᵀ. The multiplied-out matrix is NOT shown (derivation D4). | M&C §2.9.3, p. 45, Eq. (2.125) |
| mat.4 | Homogeneous quadratic function, no trigonometric functions. | M&C §2.9.3, p. 46 |
| mat.5 | q ⊗ x ⊗ q* transforms a vector. | M&C §2.9.3, pp. 46–47, Eqs. (2.128)–(2.130) |
| mat.7 | Summary of the section. | M&C §2.9.3, pp. 45–46 |
| sign.1 | q and −q give the same matrix (2:1 mapping). | M&C §2.9.3, p. 47 |
| sign.2 | 360° changes the sign, 720° gives the identity. | M&C §2.9.3, p. 47 |
| sign.3 | Restriction to q4 ≥ 0 leads to jumps of a smoothly varying quaternion. | M&C §2.9.3, pp. 47–48 |
| sign.7 | Summary of the section. | M&C §2.9.3, p. 47 |
| ext.1 | Extraction of a quaternion from the matrix. | M&C §2.9.3, p. 48 |
| ext.2 | Diagonal and other elements give the products of the elements. The formulas are NOT shown (graded function). | M&C §2.9.3, p. 48, Eq. (2.135) |
| ext.5 | Numerical errors are smallest with the largest |q_i|. That it is at least 1/2 follows from the norm. | M&C §2.9.3, p. 48 |
| ext.6 | The overall sign is not determined. | M&C §2.9.3, p. 48 |
| prod.1 | A(q ⊗ p) = A(q) A(p). | M&C §2.9.3, p. 47, Eq. (2.133) |
| prod.2 | Product of two quaternions; the numbers of multiplications are counted. | M&C §2.7, p. 37, Eq. (2.82a) |
| prod.3 | Composition rule for successive transformations, applied to a sensor alignment. | M&C §2.9.3, p. 47, Eq. (2.133) |
| prod.4 | Hamilton 1844; q ⊙ p = p ⊗ q; the definitions differ in one sign of one term. Which one is NOT said (exercise). | M&C §2.7, pp. 37–38 |
| prod.5 | Hamilton convention: Eigen, ROS, Ceres. JPL convention: mainly aerospace. | Solà 2017, §3.1, pp. 34–36 |
| prod.8 | Conjugate and inverse. | M&C §2.7, p. 39, Eqs. (2.91) and (2.95); §2.9.3, p. 46 |
| prod.9 | The conventions of every quaternion equation must be understood before use. | M&C §2.7, p. 38 |
| err.1 | δq = q ⊗ q_c⁻¹. | M&C §7.2, p. 289, Eq. (7.2) |
| err.2 | Small errors: δφ = 2 δq_v. The second-order form of the scalar part is NOT shown (derivation D5). | M&C §2.10, p. 59, Eq. (2.184) |
| err.3 | Estimation error between true and estimated body frame; the error state has three attitude components. | M&C §2.10, p. 59, Eq. (2.179); §6.2.2, p. 247, Eq. (6.37) |
| err.4 | L = −k_p δq_v − k_d ω. | M&C §7.2, p. 290, Eq. (7.7) |
| err.5 | The law converges, but it does not guarantee the shortest path if δq4 is negative. | M&C §7.2, pp. 290–291 |
| err.7 | Unwinding (p. 313); the factor sign(δq4) gives the shorter path. | M&C §7.2, p. 291, Eq. (7.12); §7.6, p. 313 |
| err.8 | Noise can keep the state near 180° (chattering); hysteresis as the remedy. | M&C §7.6, p. 314 |
| err.9 | Summary of the section. | M&C §7.2, pp. 289–291 |
| impl.1 | One constraint instead of six. | M&C §2.9.3, p. 46 |

## Computed numbers

- def.4, sign.1, sign.6: roll 30°, pitch 10°, yaw 4° (3-2-1): q = (0.255, 0.093, 0.011, 0.962), 31.5° about (0.94, 0.34, 0.04).
  Largest difference between the elements of q and −q: 1.9.
- def.6: 0.001 in an element: 0.002 rad = 0.11°. err.2: 0.0002: 0.4 mrad = 83 arcsec.
- mat.6: |q| = 1.001: transformed vectors are longer by the factor 1.002.
- ext.4, ext.5: 179.9° about (2, −1, 2)/3, matrix rounded to six decimal places. Shortcut over the scalar part: norm 0.87, error
  126 arcsec after normalisation. Start with the largest element: 0.15 arcsec.
- prod.6: 40° about axis 3, then 20° about axis 1, against the reversed order: 13.6°.
- err.6: one axis, J = 10 kg m², k_p = 0.2 N m, k_d = 2 N m s, error −10° written as 350°: peak rate 5.6 °/s, 154 s until the
  error stays below 1°. With the sign factor: 39 s.
- impl.3: 20,000 random attitudes, elements rounded to 1/32767: mean 6, maximum 12 arcsec. Single precision: maximum 0.02 arcsec.
- impl.4: linear interpolation with normalisation, fixed axis: maximum error 4.4 arcsec for 10°, 0.27° for 60°.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L3_quaternions.verification.md`.
