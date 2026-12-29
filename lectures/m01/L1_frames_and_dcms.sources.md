# m01.L1 Frames and direction cosine matrices: claims table (v8)

Lecture: `L1_frames_and_dcms.py`, script: `L1_frames_and_dcms.script.md` (74 passages, 43 with a source).
v8 (28 December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
Pages are printed page numbers. M&C writes `D` for a direction cosine matrix in §2.4 and `A` from §2.8 on.
The lecture uses `A` everywhere, with N for the reference frame and B for the body frame. M&C writes the Euler angle ϑ,
the course writes φ.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.2 | A star tracker is basically a digital camera that reports star directions. The attitude follows from the comparison with known directions in a catalog. | M&C §4.2.1, p. 125; Ch. 5, p. 184 |
| open.3 | Attitude determination is the estimation of the proper orthogonal matrix from a frame fixed in space to a frame fixed in the body. | M&C §2.8, p. 40 |
| frames.1 | Orthonormal, right-handed basis. A frame has an origin and an orientation; the orientation matters more for attitude. | M&C §2.4, p. 24; §2.5, pp. 30–31; §2.6, p. 31 |
| frames.2 | The ICRF axes are fixed with respect to several hundred extragalactic radio sources. The geocentric inertial frame has its origin at the centre of mass of the Earth. | M&C §2.6.2, p. 32 |
| frames.3 | The Earth-fixed frame shares axis 3 with the inertial frame (simplified model), axis 1 points to the prime meridian, and it rotates with the Earth. That coordinates of ground points are constant there follows from the definition. | M&C §2.6.3, p. 32 |
| frames.4 | LVLH: axis 3 nadir, axis 2 negative orbit normal, axis 1 completes the set and is along the velocity for a circular orbit. | M&C §2.6.4, p. 36, Eqs. (2.78)–(2.79) |
| frames.5 | The body frame is often defined by a navigation base (optical bench) with the critical sensors and payload. Components shift at launch and with temperature. | M&C §2.6.1, p. 31 |
| frames.6 | Star tracker alignment matrix B (p. 254). Misalignment is inevitable; strict pointing requirements need its estimation (p. 246). | M&C §6.2.2, p. 246; §6.2.3, p. 254 |
| frames.8 | r_B = A_BN r_N (the book: A_GF x_F = x_G). | M&C §2.8, p. 40, Eq. (2.99) |
| dcm.1 | A vector exists independently of any frame; its components are the dot products with the axes. | M&C §2.4, p. 25, Eq. (2.41) |
| dcm.2 | Components in the new basis: sum of (new axis · old axis) times old component. | M&C §2.4, p. 24, Eq. (2.38b) |
| dcm.3 | The elements are the cosines of the angles between the axes: direction cosine matrix. | M&C §2.4, pp. 25–26, Eq. (2.43) |
| dcm.4 | Rows = body axes in N, columns = reference axes in B. | M&C §2.4, pp. 26–27, Eq. (2.45) |
| dcm.7 | The norm is the same in both frames. | M&C §2.4, pp. 27–28, Eq. (2.50) |
| dcm.9 | Summary of the section. | M&C §2.4, pp. 25–27, Eqs. (2.43) and (2.45) |
| passive.1 | Passive (alias) and active (alibi) interpretation. | M&C §2.4, p. 26 |
| passive.2 | Equal magnitude, opposite sense; A(e, −φ) = Aᵀ(e, φ). | M&C §2.4, p. 26; §2.9.1, p. 43, Eq. (2.111b) |
| passive.4 | Stellar aberration, first order; about 20 arcsec from the motion of the Earth, corrected with a small rotation. | M&C §4.2.5, pp. 130–133, Eqs. (4.13)–(4.16) |
| passive.5 | The velocity aberration correction of WMAP had an incorrect sign and was easily corrected. | M&C §2.4, p. 26, footnote 1 |
| passive.7 | The book and this course use the passive interpretation. | M&C §2.4, p. 26 |
| orth.1 | A Aᵀ = I. | M&C §2.4, p. 27, Eq. (2.48) |
| orth.2 | The transpose is the inverse and reverses the direction. | M&C §2.4, pp. 26–27, Eqs. (2.44) and (2.48) |
| orth.3 | det A = ±1; −1 turns a right-handed frame into a left-handed one. | M&C §2.5, p. 31; §2.4, p. 28 |
| orth.4 | Six scalar constraints on nine elements, because A Aᵀ is symmetric; three independent parameters. | M&C §2.9.1, p. 42 |
| orth.6 | The quaternion is the lowest-dimensional parameterisation without singularities and the representation of choice for attitude estimation; it has one norm constraint. | M&C §6.1.2, p. 237 |
| elem.1 | Positive rotation about axis 3: counterclockwise when axis 3 points towards the observer. | M&C §2.9.1, p. 42 |
| elem.2 | Direction cosines of the rotated axes. | M&C §2.4, p. 25, Eq. (2.43b) |
| elem.3 | The body axes are the rows. | M&C §2.4, pp. 26–27, Eq. (2.45) |
| elem.4 | Form of R1, R2 and R3 in the 3-2-1 example. The cyclic rule is an own observation, asserted in the lecture file. | M&C §2.9.6, p. 55, Eq. (2.164) |
| elem.5 | r_E = R3(GMST) r_I. | M&C §2.6.3, p. 32, Eq. (2.67) |
| comp.1 | A_HF = A_HG A_GF. | M&C §2.4, p. 27, Eqs. (2.46)–(2.47) |
| comp.7 | A0 A(e, φ) A0ᵀ = A(A0 e, φ). The rule for the left and the right factor follows from it (asserted in the lecture file). | M&C §2.9.1, p. 44, Eq. (2.119) |
| comp.8 | Summary of the section. | M&C §2.4, p. 27, Eq. (2.47) |
| euler.1 | Euler's theorem: any rotation is a rotation about a fixed axis. | M&C §2.8, p. 40 |
| euler.2 | A e = e; the characteristic equation has the root one. | M&C §2.8, pp. 40–41, Eqs. (2.100)–(2.104) |
| euler.3 | Parallel and perpendicular part, rotated vector. | M&C §2.9.1, pp. 41–42, Eqs. (2.105)–(2.107) |
| euler.4 | Axis angle form with the minus sign of the passive interpretation. | M&C §2.9.1, p. 42, Eq. (2.108) |
| euler.7 | Summary of the section. | M&C §2.8, p. 40 |
| error.1 | Attitude error as a small rotation between two body frames, A_BR = A_BB̂ A_B̂R. The lecture applies the same form to the commanded frame. | M&C §2.10, p. 59, Eq. (2.179) |
| error.2 | The trace depends on the angle only; the angle follows from an inverse cosine. The formula is NOT shown (derivation D1). | M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113) |
| error.5 | The off diagonal differences contain the sine of the angle and the axis. | M&C §2.9.1, p. 43, Eq. (2.114) |
| error.6 | The axis is undefined at 0°; at 180° another part of the matrix is used. The part is NOT shown (lesson and drill). | M&C §2.9.1, p. 43, Eqs. (2.114)–(2.115) |
| error.7 | First-order error matrix I − [φ×]. | M&C §2.10, p. 59, Eq. (2.180) |

## Computed numbers

- Altitude 550 km, nadir: 1 arcmin = 160 m, 0.1° = 960 m, 1 arcsec = 2.7 m on the ground.
- Example attitude: rotation by 60° about axis 3. Sun at ecliptic longitude 40° (end of April), obliquity 23.4393°:
  s_N = (0.766, 0.590, 0.256), s_B = (0.894, −0.369, 0.256), angle of incidence 26.7°, projected area 89 %.
- Aberration: 29.78 km/s divided by the speed of light = 20.5 arcsec, twice that = 41.0 arcsec.
- SciPy 1.18.1: `Rotation.from_euler('z', 90, degrees=True).as_matrix()` maps (1, 0, 0) to (0, 1, 0).
- Loss of orthogonality: 864,000 multiplications (10 per second for one day, 0.62 °/s about the axis (2, 5, −3)):
  largest element of A Aᵀ − I is 0.023 in single precision and 4e−11 in double precision.
- Earth rotation 7.2921159e−5 rad/s = 15.04 arcsec per second, 465 m per second on the equator (radius 6378.137 km).
- Two rotations of 90° about axes 1 and 3 in both orders: 120° apart. Two rotations of 1°: 62.8 arcsec apart.
- 60° about axis 3, then 25° about axis 1: single rotation 64.55° about (0.35, 0.20, 0.91). At 0.5 °/s 170 s and 129 s.
- Smallest non-zero result of the inverse cosine: 1.49e−8 rad (double), 3.45e−4 rad = 71.2 arcsec (single precision).
- Error of I − [φ×]: 31.4 arcsec at 1°, 0.31 arcsec at 0.1° (spectral norm).

The lecture file asserts these numbers. An independent script checks them again, see
`L1_frames_and_dcms.verification.md`.
