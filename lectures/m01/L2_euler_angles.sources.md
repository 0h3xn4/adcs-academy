# m01.L2 Euler angles and gimbal lock: claims table (v8)

Lecture: `L2_euler_angles.py`, script: `L2_euler_angles.script.md` (55 passages, 27 with a source).
v8 (28 December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**NASA TN D-8227** = M. D. Holley and others, *Apollo Experience Report: Guidance and Control Systems, Primary
Guidance, Navigation, and Control System Development*, May 1976 (public).
Pages are printed page numbers. N is the inertial frame, O the orbit frame (LVLH) and B the body frame.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.2 | There are twelve sequences, and the symbols differ between authors. | M&C §2.9.6, pp. 54–55 |
| open.3 | No representation of all attitudes by three parameters is free of singular points. | M&C §2.9.2, p. 45 |
| seq.1 | Euler angles: three successive rotations, each about an axis of the frame reached by the previous one. | M&C §2.9.6, p. 52, Eq. (2.152) |
| seq.2 | Roll: axis closest to the direction of motion; yaw: axis closest to the direction of gravity; pitch: the remaining axis. Indices 1, 3 and 2. | M&C §2.9.6, p. 55 |
| seq.3 | The 3-2-1 sequence is often used for Earth pointing spacecraft. | M&C §2.9.6, p. 55 |
| seq.4 | A_BN = R1(roll) R2(pitch) R3(yaw). The multiplied matrix is NOT shown (derivation D2). | M&C §2.9.6, p. 55, Eq. (2.164) |
| seq.5 | LVLH frame: axis 3 points to the nadir. | M&C §2.6.4, p. 36 |
| names.1 | Twelve sequences: the second axis differs from the first, the third from the second. | M&C §2.9.6, p. 54 |
| names.2 | Six symmetric and six asymmetric sequences. 3-1-3 is often used for spinning spacecraft and relates the orbital plane to the inertial frame. | M&C §2.9.6, pp. 54–55; Vallado §2.6, p. 119 |
| names.4 | Small angles: A ≈ I − [φ×], independent of the order. | M&C §2.10, p. 60, Eqs. (2.185)–(2.186) |
| names.5 | The book names the angles by their place in the sequence; many authors use φ, θ and ψ for roll, pitch and yaw. | M&C §2.9.6, p. 55 |
| extract.1 | One element with one angle only, pairs of elements with a common factor. The elements are NOT named (derivation D2, drills). | M&C §2.9.6, pp. 55 and 57, Eqs. (2.164) and (2.171)–(2.172) |
| extract.2 | Pitch from one element with an inverse sine; yaw and roll from two elements each with atan2. The elements are NOT named. | M&C §2.9.6, p. 57, Eqs. (2.171)–(2.172) |
| extract.3 | Two-argument arc tangent and the quadrant. | M&C §2.9.6, p. 56 |
| extract.5 | Principal value of pitch between −90° and +90°; the second set of angles is asserted in the lecture file. | M&C §2.9.6, pp. 56–57 |
| rates.1 | Gyros on spacecraft are almost always fixed to the body. The body rate is a sum of three rates along different axes. | M&C §3.2.5, p. 74, Eq. (3.34); §4.7, p. 140 |
| rates.2 | Each rate passes through the rotations that come after it. | M&C §3.2.5, pp. 74–75, Eqs. (3.34) and (3.43) |
| rates.3 | ω = M · angle rates; the inverse is needed for the angle rates. The inverse is NOT shown (derivation D3). | M&C §3.2.5, p. 74, Eqs. (3.35) and (3.38) |
| rates.5 | LVLH frame: axis 2 along the negative orbit normal, axis 3 to the nadir. The rate is computed. | M&C §2.6.4, p. 36 |
| lock.1 | |det M| = |cos θ| for 3-2-1. | M&C §3.2.5, p. 74, Eqs. (3.36)–(3.37) |
| lock.2 | At ±90° the first and the third rotation axis are collinear. | M&C §2.9.6, pp. 56–58 |
| lock.3 | Only one combination of yaw and roll is determined at the singularity. Which one is NOT said (notebook question). | M&C §2.9.6, pp. 57–58, Eq. (2.173) |
| lock.4 | The yaw rate grows without limit near ±90° for a constant body rate. | M&C §3.2.5, p. 75 |
| lock.8 | On a platform with gimbals the angles are physical. Apollo: three gimbals instead of four because of complexity, weight and cost; procedures and a warning handled gimbal lock. | M&C §3.2.5, p. 75; NASA TN D-8227, p. 5 |
| use.1 | All twelve sequences are singular at values of the middle angle; the values for the symmetric group are NOT named (drill). No three-parameter set is free of singular points. | M&C §2.9.6, pp. 56–57; §2.9.2, p. 45 |
| use.2 | The quaternion is the representation of choice for attitude estimation and control, because it has no singularity. | M&C §7.6, p. 313; §6.1.2, p. 237 |
| use.3 | 3-2-1 for Earth pointing spacecraft; small angle form of the matrix. | M&C §2.9.6, p. 55; §2.10, p. 60, Eq. (2.185) |

## Computed numbers

- open.4, seq.6, names.3: roll 30°, pitch 10°, yaw 4°, altitude 550 km, flat ground. 3-2-1 against 1-2-3: 5.6° between the
  attitudes, 7.7 km between the points on the ground (2.7 km across and 7.2 km along the track), so the target is outside of
  an image of 10 km × 10 km around the received point. Line of sight 31.5° from the vertical.
- names.4: 1° in each angle: 109 arcsec between the two sequences; 0.1°: 1.1 arcsec.
- rates.4: pitch 30°, roll 20°, yaw rate 1 °/s: gyros show (−0.50, 0.30, 0.81) °/s.
- rates.5, rates.6: circular orbit at 550 km (μ = 398600.4418 km³/s², R = 6378.137 km): 95.6 min, 0.063 °/s. Yaw error 5°:
  0.0055 °/s on the roll axis.
- lock.4: body rate (0.1, 0.1, 0.1) °/s, roll 20°: yaw rate 0.26, 7.3 and 73 °/s at 60°, 89° and 89.9° pitch.
- lock.5: condition number of M (2-norm): 11 at 80°, 115 at 89°.
- lock.6: 10 arcsec about each axis at 89.9° pitch: 10 arcsec / cos 89.9° = 1.6° in yaw (first order).
- lock.7: start at 60° pitch, body rate (0, 0.5, 0.0016) °/s, Runge-Kutta of order 4 with a step of 1 s for ψ, θ, φ: closest
  approach 0.1°, permanent attitude error 0.65° against the exact rotation.
- use.4: 0.1° at 550 km: 960 m; 0.1° over 20 km (half of the swath): 35 m.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L2_euler_angles.verification.md`.
