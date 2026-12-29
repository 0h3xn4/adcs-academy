# m02.L1 The inertia tensor: claims table (v8)

Lecture: `L1_inertia.py`, script: `L1_inertia.script.md` (79 passages, 52 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Yu, Wang & Samworth 2014** = *A useful variant of the Davis–Kahan theorem for statisticians*, arXiv:1405.0680.
Pages are printed page numbers. The book writes J for the inertia and I for the identity (p. 82, footnote 6). The course and
this lecture write I for the inertia and **1** for the identity.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The inertia tensor relates ω and H; dynamics is the motion under torques. | M&C Ch. 3, p. 67; §3.3.2, p. 80 |
| open.2 | The energy and Euler's equation contain the inertia; the gravity-gradient torque n × (J n) vanishes along principal axes. Gains and feedforward are own statements (module 7). | M&C §3.3.2, pp. 83–84, Eqs. (3.75) and (3.81); §3.3.6.1, p. 104 |
| mom.1 | H about the centre of mass is the sum of ρ × m v, separate from the motion of the centre. | M&C §3.3.1, p. 77, Eq. (3.51); p. 79, Eq. (3.56) |
| mom.2 | v = ω × ρ in a rigid body. | M&C §3.3.2, p. 80, Eq. (3.62) |
| mom.3 | H = −Σ m [ρ×]² ω defines the inertia tensor. | M&C §3.3.2, p. 80, Eqs. (3.63) and (3.64) |
| mom.4 | H = I ω. | M&C §3.3.2, p. 81, Eq. (3.66) |
| mom.6 | H of a point is perpendicular to its position vector. | M&C §3.3.1, p. 77, Eq. (3.51) |
| mom.7 | The columns of I are the angular momenta for unit rates (from H = I ω). | M&C §3.3.2, p. 81, Eq. (3.66) |
| mom.8 | Summary of the section. | M&C §3.3.2, p. 81, Eq. (3.66) |
| def.1 | I = Σ m (‖ρ‖² 1 − ρ ρᵀ). | M&C §3.3.2, p. 80, Eq. (3.64) |
| def.2 | Moments of inertia, the elements on the diagonal. | M&C §3.3.2, p. 81, Eqs. (3.69a)–(3.69c) |
| def.3 | Elements beside the diagonal with a negative sign; zero for a symmetric distribution of the mass. | M&C §3.3.2, pp. 81–82, Eq. (3.69d) |
| def.4 | The definition is about the centre of mass; another point gives another value. | M&C §3.3.2, pp. 80–81, Eqs. (3.64) and (3.67) |
| def.5 | The tensor is given in a specific frame. | M&C §3.3.2, pp. 80–81 |
| def.6 | The elements or their negatives are called products of inertia; the book warns of the notation. | M&C §3.3.2, p. 82, footnote 6 |
| def.9 | Summary of the section. | M&C §3.3.2, pp. 80–82 |
| shift.1 | H about a point is H about the centre of mass plus that of the total mass in the centre. | M&C §3.3.1, p. 79, Eq. (3.56) |
| shift.2 | Parallel axis theorem. | M&C §3.3.2, p. 81, Eq. (3.67) |
| shift.3 | The term has the form of the definition. The proof is NOT shown (exercise of the lesson). | M&C §3.3.2, p. 81, Eq. (3.67) |
| shift.4 | The matrix form changes the elements beside the diagonal. | M&C §3.3.2, p. 81, Eq. (3.67) |
| shift.7 | The diagonal of the additional term is never negative. | M&C §3.3.2, p. 81, Eq. (3.67) |
| shift.8 | The theorem starts from the centre of mass, so other points need two steps. | M&C §3.3.2, p. 81, Eq. (3.67) |
| shift.9 | Summary of the section. | M&C §3.3.2, p. 81, Eq. (3.67) |
| comp.1 | The inertia is computed in practice from subassemblies such as electronics boxes and reaction wheels. | M&C §3.3.2, p. 81, Eq. (3.68) |
| comp.3 | Centre of mass of the composite body. | M&C §3.3.1, p. 78, Eq. (3.54) |
| comp.4 | Every component is shifted to the common centre of mass. | M&C §3.3.2, p. 81, Eq. (3.68) |
| comp.7 | Euler's equation from rest: T = I dω/dt. | M&C §3.3.2, p. 84, Eq. (3.81) |
| comp.10 | Summary of the section. | M&C §3.3.1, p. 78, Eq. (3.54); §3.3.2, p. 81, Eq. (3.68) |
| frame.2 | H = I ω in both frames. | M&C §3.3.2, p. 81, Eq. (3.66) |
| frame.3 | I_B = A_BN I_N A_BNᵀ. | M&C §3.3.2, p. 81, Eq. (3.66) |
| frame.5 | tr(AB) = tr(BA), so the trace is preserved. | M&C §2.1, pp. 19–20, Eq. (2.11c) |
| frame.7 | Summary of the section. | M&C §3.3.2, p. 81, Eq. (3.66) |
| axes.1 | I e = λ e. | M&C §3.3.2, p. 82, Eq. (3.70) |
| axes.2 | Three orthogonal eigenvectors and three real eigenvalues. | M&C §3.3.2, p. 82, Eq. (3.70) |
| axes.5 | The inertia is diagonal in the principal frame. The book writes the axes as columns of A_BP, the course as rows of A_PB. | M&C §3.3.2, p. 82, Eq. (3.71) |
| axes.7 | A steady spin needs a principal axis; a misaligned pointing axis cones at the spin rate; balance weights before launch. | M&C §3.3.3.1, p. 85 |
| axes.8 | Principal axes have no particular advantage for numerical integration, but are used for analysis. | M&C §3.3.2, p. 84 |
| axes.9 | Summary of the section. | M&C §3.3.2, pp. 82–83, Eq. (3.70) |
| num.2 | A_BP has the principal axes as columns. | M&C §3.3.2, p. 82, Eq. (3.71) |
| num.3 | An eigenvector is determined only up to a factor; a left-handed triad is not a rotation. | M&C §2.8, p. 40; §2.4, p. 28 |
| num.4 | A proper rotation has the determinant +1. The correction is NOT shown (exercise of the lesson). | M&C §2.4, p. 28 |
| num.5 | A symmetry axis is a principal axis; the two others can be any orthogonal pair across it. | M&C §3.3.2, p. 82; §3.3.3.1, p. 87 |
| num.6 | The bound on the rotation of the eigenvectors is inversely proportional to the gap of the eigenvalues. The slide shows its form without the constant. | Yu, Wang & Samworth 2014, Theorem 2 |
| num.8 | Summary of the section. | M&C §2.4, p. 28; §2.8, p. 40 |
| valid.2 | Principal moments as sums of two squared coordinates. | M&C §3.3.2, p. 82, Eqs. (3.72a)–(3.72c) |
| valid.3 | Triangle inequality. | M&C §3.3.2, p. 82, Eqs. (3.72a)–(3.72c) and (3.73) |
| valid.6 | Equality only if all mass lies in one plane. | M&C §3.3.2, p. 82, Eq. (3.73) |
| valid.7 | Inertias are measured or computed from subassemblies. The rest are own statements. | M&C §3.3.2, p. 81 |
| valid.8 | Summary of the section. Why the test needs the principal moments is NOT answered (question of the lesson). | M&C §3.3.2, p. 82, Eq. (3.73) |
| recap.1 | Summary. | M&C §3.3.2, pp. 80–81, Eqs. (3.64) and (3.66) |
| recap.2 | Summary. | M&C §3.3.2, p. 81, Eqs. (3.66)–(3.68) |
| recap.3 | Summary. | M&C §3.3.2, p. 82, Eqs. (3.70)–(3.73) |

## Computed numbers

- Satellite: bus 100 kg, (40, 30, 35) kg m²; panel 20 kg, (1.6, 0.2, 1.8) at (0, 2.4, 0.6) m. Centre of mass (0, 0.4, 0.1) m,
  I = [[143.6, 0, 0], [0, 36.2, −24], [0, −24, 132.8]], principal moments 30.6, 138.4 and 143.6, minor axis at 13.2° in the plane 2-3.
- Folded panel: (1.6, 1.8, 0.2) at (0, 0.85, 0) m, largest moment 53.6. Relative natural frequency 0.61.
- Boom with 2 kg at ±(1, 0.5, 0) m: I = [[1, −2, 0], [−2, 4, 0], [0, 0, 5]], angle between H and ω 63°.
- def.4: moment about axis 2 in the centre of mass 36, about a plane 1 m below it 156. def.7: wrong sign: principal axis off by 26°.
- shift.6: 20 · 6.12 = 122, with the own inertia 124. comp.5: 40 + 17 + 1.6 + 85 = 143.6, share of the panel 60 %.
- comp.7: 0.02 °/s² about axis 2 needs (0, 12.6, −8.4) mN m.
- frame.4: diag(10, 20, 30) rotated by 30° about axis 1: 10, 22.5, 27.5 and 4.3. One factor missing: 15 and −10.
- num.7: error 0.5 in a product of inertia: 22.5° for the moments 100 and 101, 0.24° for our satellite.
- valid.5: 143.6 < 169.0. valid.7: ±10 % of the inertia changes the natural frequency by about ∓5 %.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L1_inertia.verification.md`.
