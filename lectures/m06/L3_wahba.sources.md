# m06.L3 Static attitude determination: claims table (v8)

Lecture: `L3_wahba.py`, script: `L3_wahba.script.md` (73 passages, 51 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014. Printed page numbers.
**SciPy documentation** = SciPy 1.18, docstring of `scipy.spatial.transform.Rotation.align_vectors`.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Static methods use measurements of one time and typically need no a priori estimate. | M&C Ch. 5, pp. 183–184 |
| pairs.1 | Unit vectors in the body frame and in a reference frame; the length has no information. | M&C §5.1, p. 184 |
| pairs.3 | A r_i = b_i. | M&C §5.1, pp. 184–185, Eq. (5.1) |
| pairs.4 | Two independent pieces of information per unit vector, three parameters needed; rotation about the vector remains. | M&C §5.1, p. 184 |
| pairs.5 | Two vectors overdetermine the attitude; both equations hold only if b1·b2 = r1·r2. | M&C §5.1, pp. 184–185, Eq. (5.2) |
| pairs.6 | Not unique for parallel or antiparallel pairs. | M&C §5.1, p. 184 |
| pairs.7 | Repeats pairs.1, pairs.4 and pairs.6. | M&C §5.1, p. 184 |
| triad.1 | Black 1964, first published method, two measurements; widely used on the ground and on board. | M&C Ch. 5, pp. 183–184 |
| triad.2 | v1 = r1, v2 = r1×r2 / |r1×r2|, v3 = v1×v2. | M&C §5.1, p. 185, Eq. (5.5) |
| triad.3 | The same construction for body and reference vectors. | M&C §5.1, p. 185, Eqs. (5.3)–(5.5) |
| triad.4 | A v_i = w_i for i = 1, 2, 3. The solution isn't shown. | M&C §5.1, p. 185, Eq. (5.4) |
| triad.6 | Three of the four pieces of information are used. | M&C Ch. 5, p. 184 |
| triad.7 | Repeats triad.2 and triad.4. | M&C §5.1, p. 185, Eqs. (5.4)–(5.5) |
| acc.1 | A r1 = b1 exactly, A r2 = b2 only approximately. | M&C §5.1, p. 185 |
| acc.2 | b1 is much more accurately determined than b2. | M&C §5.1, p. 185 |
| acc.5 | Exactly two vectors, no weights; star trackers track many stars. The factor of the simulation is computed. | M&C §5.1–§5.2, pp. 185–186 |
| acc.7 | Repeats acc.1, acc.2 and acc.5. | M&C §5.1, p. 185 |
| wahba.1 | Problem posed by Grace Wahba in 1965; basis of almost all improvements of TRIAD. | M&C §5.2, p. 186 |
| wahba.2 | Loss function; A orthogonal with determinant +1. | M&C §5.2, p. 186, Eq. (5.7) |
| wahba.3 | Weights inversely proportional to the variances. Numbers computed. | M&C §5.5.2, pp. 206–207, Eq. (5.112) |
| wahba.4 | Equivalent to maximum likelihood estimation with these weights. | M&C §5.6, pp. 209–210 |
| wahba.5 | |b − A r|² = 2 − 2 tr(A r bᵀ). | M&C §5.2, p. 186, Eqs. (5.8)–(5.9) |
| wahba.6 | B = Σ a b rᵀ, the loss is smallest for the largest tr(A Bᵀ). | M&C §5.2, p. 186, Eqs. (5.9), (5.11) |
| wahba.7 | Orthogonal matrix closest to B in the Frobenius norm (Procrustes problem). | M&C §5.2, pp. 186–187, Eqs. (5.12)–(5.13) |
| wahba.9 | Repeats wahba.2, wahba.3 and wahba.6. | M&C §5.2, p. 186, Eqs. (5.7), (5.11) |
| dav.1 | Davenport provided the first useful solution. | M&C §5.3.1, p. 187 |
| dav.2 | Loss function as a quadratic form of the quaternion. | M&C §5.3.1, p. 187, Eqs. (5.16)–(5.17) |
| dav.3 | Block form of K; z from the antisymmetric part of B. The signs aren't shown. | M&C §5.3.1, pp. 187–188, Eqs. (5.17)–(5.18) |
| dav.5 | Eigenvalue decomposition, optimal quaternion for the largest eigenvalue. | M&C §5.3.1, p. 188, Eqs. (5.19)–(5.23) |
| dav.6 | Same solution; needs no a priori estimate. | M&C §5.3.1, pp. 188–189 |
| dav.7 | No unique solution if the two largest eigenvalues are equal: the data aren't sufficient. Numbers computed. | M&C §5.3.1, p. 189 |
| dav.8 | Repeats dav.5 and dav.7. | M&C §5.3.1, p. 188, Eq. (5.23) |
| impl.1 | HEAO-B 1978, MAGSAT one year later, QUEST the most widely used algorithm. | M&C §5.3.2, p. 189 |
| impl.2 | Newton-Raphson iteration for the largest eigenvalue; one iteration generally sufficient. | M&C §5.3.2, pp. 190–191 |
| impl.3 | In principle less robust; singular for 180° rotations; method of sequential rotations. | M&C §5.3.2–§5.3.4, pp. 191–192 |
| impl.4 | All algorithms give the same attitude; Davenport's method is the best with a robust eigenvalue routine; SVD method. | M&C §5.2, p. 187; M&C §5.3.1, p. 189; M&C §5.4.1, pp. 196–197 |
| impl.5 | Definition of the function; C with a ≈ C b. The conjugate quaternion was checked with a program. | SciPy documentation, Rotation.align_vectors |
| impl.8 | Repeats impl.2 to impl.4. | M&C §5.3.1–§5.3.2, pp. 189–191 |
| cov.1 | QUEST measurement model: axially symmetric errors in the plane tangent to the unit sphere. | M&C §5.5.2, pp. 205–206, Eq. (5.107) |
| cov.2 | F = Σ σ⁻²(I − b bᵀ), P = F⁻¹. | M&C §5.5.2, pp. 206–207, Eqs. (5.113)–(5.114) |
| cov.3 | Each term is the information of one vector. | M&C §5.5.2, pp. 206–207, Eq. (5.114) |
| cov.6 | Covariance of two observations with |b1 × b2|² in the denominator. | M&C §5.5.3, pp. 207–208, Eq. (5.120) |
| cov.7 | Same formula for many stars. Numbers computed. | M&C §5.5.2, p. 207, Eq. (5.114) |
| cov.8 | σ² = σ_r² + σ_b². | M&C §5.5.2, p. 206, Eq. (5.109) |
| cov.9 | Repeats cov.2 and cov.3. | M&C §5.5.2, pp. 206–207, Eqs. (5.113)–(5.114) |
| ver.1 | TASTE follows a chi-square distribution with 2N − 3 degrees of freedom to a very good approximation; data quality check. | M&C §5.3.1, p. 189 |
| ver.5 | Measurements of the same time, or close enough in time. Numbers computed. | M&C Ch. 5, p. 183 |
| ver.8 | Repeats ver.1. | M&C §5.3.1, p. 189 |
| recap.1 | Repeats pairs.4, pairs.6 and acc.1. | M&C §5.1, pp. 184–185 |
| recap.2 | Repeats wahba.2, dav.5 and impl.1. | M&C §5.2, p. 186, Eqs. (5.7), (5.11); M&C §5.3.1, p. 188, Eq. (5.23) |
| recap.3 | Repeats cov.2. | M&C §5.5.2, p. 207, Eq. (5.114) |

## Computed numbers

- Example (free choice): Sun sensor 0.5°, magnetometer 2° per axis, 60° apart. TRIAD, 200,000 random measurements: total error 2.43° with the Sun first, 3.10° with the magnetometer first (28 % more). Covariance: 2.33° about the Sun direction, 0.5° about the other two axes, total 2.43°; 40,000 simulated measurements agree within 1 %.
- Total error over the angle: 2.12° at 90°, 4.15° at 30°, 11.9° at 10°.
- Two sensors with equal errors at 60°: Wahba 7 % better than TRIAD.
- Second eigenvalue divided by the largest one, weights 16 : 1: 0.913 at 60°, 0.997 at 10°, 1 for one direction.
- Star tracker 12°, 2048 pixels, 0.1 pixel: 2.1″ per star, weight 9.6·10⁹ rad⁻². Nine stars: 0.7″ and about 8.5″ (median). Two random stars instead of nine: 3 times the median error about the boresight.
- Chi-square with 15 degrees of freedom: mean 15, 95 % 25.0, 99.9 % 37.7.
- One of nine stars shifted by 20″: median of the test value 88, more than 98.5 % above 38, RMS error about the boresight 2.4 times larger.
- Two directions: σ of the difference of the angles √(0.5² + 2²) = 2.06°, three times: 6.2°.
- Dipole field, circular polar orbit at 550 km: rotation of the direction in 10 s between 0.94° (magnetic pole) and 1.88° (magnetic equator).

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L3_wahba.verification.md`.
