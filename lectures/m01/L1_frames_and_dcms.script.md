# m01.L1 Frames and direction cosine matrices

## open | Introduction
[open.1 | normal | -]
This lecture introduces reference frames and direction cosine matrices. They are the basis of everything that follows in attitude determination and control, because every measurement, every command and every pointing requirement on a spacecraft is stated in some reference frame, and the flight software has to convert it into another one.
[open.2 | normal | M&C §4.2.1, p. 125; Ch. 5, p. 184]
Consider the data that meet in an attitude control system. A star tracker observes star directions in its own sensor axes and compares them with a catalog that is given in inertial axes. Gyros measure in their own mounting axes. The payload target is a point on the rotating Earth, and the reaction wheels produce torque along axes that are fixed in the spacecraft body.
[open.3 | normal | M&C §2.8, p. 40]
Rotation matrices connect all of these quantities. The attitude of the spacecraft is itself such a matrix. It converts components in an inertial frame into components in the body frame, and the task of attitude determination is to estimate it from measurements. Its definition and its properties are the subject of this lecture.
[open.4 | normal | -]
The accuracy at stake is easy to quantify. For a satellite at an altitude of five hundred and fifty kilometres that looks straight down, a pointing error of one arc minute moves the image centre by one hundred and sixty metres on the ground. A transposed matrix or a wrong sign is not a small error of this kind. It typically commands the spacecraft to a completely different direction.
[open.5 | normal | - | pause]
We assume that you know linear algebra at the level of an engineering degree. No experience with spacecraft is needed. Euler angles, quaternions and the kinematic equations have their own lectures later in this module, and all three of them build on the conventions that we fix here.
[open.6 | normal | - | pause]
The lecture has eight sections. We define the reference frames and the notation, derive the direction cosine matrix, and separate passive from active rotations. Then we cover consistency checks, elementary rotations and the composition of rotations with a sensor mounting as the example. The last two sections treat Euler's theorem and the numerical computation of an attitude error.
[open.7 | key | -]
After this lecture you can state what an attitude matrix does to vector components, build it from elementary rotations in the correct order, verify it in software, and extract the rotation angle and axis without losing precision.

## frames | 1 · Reference frames and notation
[frames.1 | normal | M&C §2.4, p. 24; §2.5, pp. 30–31; §2.6, p. 31]
A reference frame consists of an origin and three orthogonal unit vectors. By convention these vectors form a right-handed set, so the cross product of the first and the second axis gives the third. For attitude work only the orientation of the axes matters. The origin becomes important when positions are involved, for instance the position of a ground target relative to the satellite.
[frames.2 | normal | M&C §2.6.2, p. 32]
The outermost reference is an inertial frame. The current standard is the International Celestial Reference Frame. Its axes are fixed with respect to several hundred distant radio sources outside our galaxy. For a satellite in Earth orbit we usually move the origin to the centre of the Earth and call the result an Earth centred inertial frame.
[frames.3 | normal | M&C §2.6.3, p. 32]
The Earth fixed frame shares the polar axis with that inertial frame, in the simplified model that we use here, but it rotates with the planet. Its first axis lies in the plane of the prime meridian. The coordinates of ground stations and imaging targets are given in this frame, because they are constant there.
[frames.4 | normal | M&C §2.6.4, p. 36, Eqs. (2.78)–(2.79)]
Earth pointing satellites also need a frame that moves with the orbit. In the local vertical, local horizontal frame the third axis points to the centre of the Earth, the second axis points opposite to the orbit normal, and the first axis completes the set. For a circular orbit the first axis coincides with the direction of flight.
[frames.5 | normal | M&C §2.6.1, p. 31]
The body frame is fixed in the spacecraft. The structure is not perfectly rigid, since components shift under launch loads and deform with temperature. The body frame is therefore often defined by a navigation base, which is a stiff structure such as an optical bench that carries the most critical attitude sensors and the payload.
[frames.6 | normal | M&C §6.2.2, p. 246; §6.2.3, p. 254]
Finally, every sensor and every actuator has its own unit frame, defined by the supplier with respect to the mounting surface or an alignment cube. The orientation of the unit frame in the body frame is a mounting matrix. It is measured during integration and stored as a parameter in the flight software. Because some misalignment always remains, missions with strict pointing requirements also estimate it in orbit.
[frames.7 | normal | -]
An interface document must therefore define each frame completely. It needs the origin, the physical feature that realises each axis, the handedness, and for celestial frames the standard and the epoch. For each matrix it needs the direction of the transformation, because a matrix without the names of its two frames is ambiguous.
[frames.8 | key | M&C §2.8, p. 40, Eq. (2.99)]
Our notation carries this information in the subscripts. N is the inertial reference frame and B is the body frame. The attitude matrix A B N multiplies components in N and returns components in B. The subscripts are read from right to left.

## dcm | 2 · The direction cosine matrix
[dcm.1 | normal | M&C §2.4, p. 25, Eq. (2.41)]
We now derive the elements of the matrix. A physical vector such as the direction to the Sun or the angular momentum exists independently of any frame. A frame assigns three components to it, and each component is the projection of the vector on one axis of that frame, so it is a dot product with a unit vector.
[dcm.2 | normal | M&C §2.4, p. 24, Eq. (2.38b)]
Write the vector r as a sum over the inertial axes, each multiplied by its component. Then project this sum on the body axis b i. The dot product is linear, so the body component is a sum over j of b i dot n j, times the inertial component j. This holds for each of the three body axes.
[dcm.3 | normal | M&C §2.4, pp. 25–26, Eq. (2.43)]
The nine dot products b i dot n j are the elements of the matrix A B N. Both vectors have unit length, so each element is the cosine of the angle between a body axis and an inertial axis. This explains the name direction cosine matrix, which is usually shortened to DCM.
[dcm.4 | normal | M&C §2.4, pp. 26–27, Eq. (2.45)]
The definition gives a direct physical reading of the matrix. Row i contains the body axis b i in inertial components. Column j contains the inertial axis n j in body components. This is useful in operations. If the instrument looks along the third body axis, the third row of the telemetered matrix is the line of sight in inertial coordinates.
[dcm.5 | normal | -]
As a numerical example, take a satellite whose body frame is rotated by sixty degrees about the inertial polar axis. The first body axis then has the inertial components zero point five, zero point eight six six and zero. The second row follows in the same way, and the third axis is unchanged.
[dcm.6 | normal | -]
In late April the ecliptic longitude of the Sun is about forty degrees. In inertial axes its direction is zero point seven six six, zero point five nine zero and zero point two five six. Multiplication by the attitude matrix gives the same direction in body axes, zero point eight nine four, minus zero point three six nine and zero point two five six.
[dcm.7 | normal | M&C §2.4, pp. 27–28, Eq. (2.50)]
Two checks are immediate. The length of the vector is one before and after the transformation, as it must be, since a change of frame can't change a physical length. And the third component is unchanged, because the rotation was about the third axis.
[dcm.8 | normal | -]
The body components now answer an engineering question. Suppose that the solar array is mounted with its normal along the first body axis. The first component is the cosine of the angle of incidence, which is twenty-seven degrees here. The projected array area is eighty-nine percent of the full area, and that number goes directly into the power budget.
[dcm.9 | key | M&C §2.4, pp. 25–27, Eqs. (2.43) and (2.45)]
To summarise this section, the attitude matrix contains the direction cosines between two sets of axes. Its rows are the body axes in inertial components, and its columns are the inertial axes in body components.

## passive | 3 · Passive and active rotations
[passive.1 | normal | M&C §2.4, p. 26]
A product of a rotation matrix and a vector can be interpreted in two ways. In the passive interpretation the vector is fixed and the frame rotates, so the matrix converts components from one frame to another. In the active interpretation there is only one frame, and the matrix rotates the vector itself into a new vector.
[passive.2 | normal | M&C §2.4, p. 26; §2.9.1, p. 43, Eq. (2.111b)]
For the same axis and the same angle, both interpretations have equal magnitude but opposite sense. The active matrix is the transpose of the passive one. For a rotation about a coordinate axis, the two matrices differ only in the sign of two elements, so neither of them looks wrong on its own.
[passive.3 | normal | -]
Software libraries follow different conventions. As an example, we ask the rotation class of the Python library SciPy for a rotation by ninety degrees about the third axis. The returned matrix maps the first unit vector to the second one. That is an active rotation, so it's the transpose of the attitude matrix in our convention.
[passive.4 | normal | M&C §4.2.5, pp. 130–133, Eqs. (4.13)–(4.16)]
A documented flight case shows the consequence. A star tracker moves with the spacecraft, so the apparent direction of every star is tilted towards the velocity vector. This velocity aberration is about twenty arc seconds due to the motion of the Earth around the Sun. Flight software corrects for it with a small rotation.
[passive.5 | normal | M&C §2.4, p. 26, footnote 1]
On the WMAP spacecraft, which mapped the cosmic microwave background, this correction had the wrong sign. The authors of our main reference name it as an example of an error that comes from the two interpretations. It was fortunately easy to correct. Note that a wrong sign doesn't leave the original error of twenty arc seconds. It doubles it.
[passive.6 | normal | -]
Such errors survive testing when the test cases are too benign. With the identity matrix a transposition has no effect at all, and with very small angles the difference may look like noise. A useful unit test applies a rotation of ninety degrees about one axis and compares the result with a drawing. It should be repeated for all three axes.
[passive.7 | key | M&C §2.4, p. 26]
In this course every attitude matrix is passive. It converts components and leaves the physical vector unchanged. When you connect code from another source, establish its convention with a test before you use it.

## orth | 4 · Orthogonality and consistency checks
[orth.1 | normal | M&C §2.4, p. 27, Eq. (2.48)]
Not every array of nine numbers is an attitude. The rows of the matrix are the axes of a frame, so each row has unit length and different rows are perpendicular. In matrix form, A times A transpose equals the identity. Matrices with this property are called orthogonal.
[orth.2 | normal | M&C §2.4, pp. 26–27, Eqs. (2.44) and (2.48)]
The most useful consequence concerns the inverse. The inverse of an attitude matrix is its transpose, so the transformation from body to inertial components, A N B, needs no matrix inversion. It costs no arithmetic operations, and it can't fail numerically.
[orth.3 | normal | M&C §2.5, p. 31; §2.4, p. 28]
Orthogonality alone permits a determinant of plus one or minus one. The value minus one means that the matrix turns a right-handed frame into a left-handed one, and no rotation can do that. In practice a determinant of minus one points to a mounting matrix with one wrong sign, or with two axes exchanged.
[orth.4 | normal | M&C §2.9.1, p. 42]
The orthogonality condition consists of six independent scalar equations, because the product is symmetric. Nine elements with six constraints leave three degrees of freedom. The matrix is therefore a redundant description of attitude, and this redundancy is both a cost in telemetry and a means of error detection.
[orth.5 | normal | -]
The constraints aren't preserved by finite precision arithmetic. In this computation we propagate an attitude matrix by multiplication with a small rotation ten times per second. After one day in single precision, the elements of A times A transpose deviate from the identity by more than two percent. In double precision the deviation stays below one part in ten billion.
[orth.6 | normal | M&C §6.1.2, p. 237]
A matrix with this defect no longer describes a rotation. It changes the length of vectors and distorts angles, so it must be orthogonalised at regular intervals. The quaternion in lecture three needs only one scalar normalisation for the same purpose. It is also the smallest set of parameters without a singularity, and therefore the usual choice for attitude estimation.
[orth.7 | normal | -]
A validity check in software therefore has two parts. The largest element of A times A transpose minus the identity must stay below a tolerance, and the determinant must be close to plus one. The tolerance has to match the precision of the data. A matrix that was typed with four decimals can't satisfy a limit of ten to the minus twelve.
[orth.8 | key | -]
A matrix that passes both checks is a valid rotation, but it isn't necessarily the correct one. The transpose of an attitude matrix passes as well. Consistency checks detect corrupted data. They don't replace a test of the convention.

## elem | 5 · Elementary rotations
[elem.1 | normal | M&C §2.9.1, p. 42]
General attitudes are built from rotations about a single coordinate axis. We call them R one, R two and R three. The angle is positive in the sense of the right-hand rule. When the rotation axis points towards the observer, a positive rotation turns the frame counterclockwise.
[elem.2 | normal | M&C §2.4, p. 25, Eq. (2.43b)]
We obtain R three from the direction cosines. After a rotation by the angle alpha about the third axis, b one has the components cosine alpha and sine alpha along n one and n two. The axis b two is ninety degrees ahead, so its components are minus sine alpha and cosine alpha. The third axis is common to both frames.
[elem.3 | normal | M&C §2.4, pp. 26–27, Eq. (2.45)]
The body axes are the rows of the matrix, which gives R three directly. In the passive convention the positive sine stands above the diagonal. An active rotation about the same axis has it below the diagonal, and this is the fastest way to recognise the convention of unfamiliar code.
[elem.4 | normal | M&C §2.9.6, p. 55, Eq. (2.164)]
The matrices R one and R two follow in the same way. In R two the positive sine appears in the lower left corner, which is often mistaken for an error. The positions follow a cyclic rule. The positive sine stands in row one, column two for the third axis, in row two, column three for the first axis, and in row three, column one for the second axis.
[elem.5 | normal | M&C §2.6.3, p. 32, Eq. (2.67)]
An immediate application is the transformation from the inertial frame to the Earth fixed frame. In the simplified model it is R three, evaluated at the Greenwich mean sidereal time angle. Precise work adds precession, nutation and polar motion, which are treated in the module on orbits.
[elem.6 | normal | -]
This transformation makes attitude knowledge depend on time. The Earth rotates by fifteen arc seconds in every second. If the on board clock is wrong by one second, a target on the equator is displaced by four hundred and sixty-five metres. The time tag therefore belongs in the pointing error budget, next to the sensor noise.
[elem.7 | key | -]
Elementary rotations are the building blocks of all attitude parameterisations in this course. Derive them once from the direction cosines, implement them once, and verify the sign of the sine with a rotation of ninety degrees.

## comp | 6 · Composition of rotations
[comp.1 | normal | M&C §2.4, p. 27, Eqs. (2.46)–(2.47)]
Transformations are combined by matrix multiplication. Take three frames, N, B and S, where S is the frame of a star tracker. First A B N converts from inertial to body components, then A S B converts from body to sensor components. The product of both is A S N. The transformation that acts first stands on the right.
[comp.2 | normal | -]
The subscripts provide a check that works like a type system. In a valid product the adjacent inner subscripts are equal and cancel, and the outer ones remain. If you carry both frame names into the variable names in code, a reviewer can detect a wrong product without knowing the mission.
[comp.3 | normal | -]
In practice the chain is needed in the other direction. The star tracker delivers A S N, the attitude of its own frame. The mounting matrix A S B is known from alignment measurements. We multiply from the left with the transpose of the mounting matrix and obtain the body attitude, A B N equals A B S times A S N.
[comp.4 | normal | -]
This product also shows how alignment errors propagate. If the stored mounting matrix is wrong by zero point one degrees, the body attitude is wrong by the same angle in every sample. At an altitude of five hundred and fifty kilometres this corresponds to nine hundred and sixty metres on the ground. Averaging doesn't reduce it, because the error is constant and isn't noise.
[comp.5 | normal | -]
Matrix products don't commute, and neither do rotations. Compare two attitude manoeuvres. The first consists of a rotation of ninety degrees about the body axis one, followed by ninety degrees about the new body axis three. The second uses the same rotations in the opposite order. The final attitudes differ by a rotation of one hundred and twenty degrees.
[comp.6 | normal | -]
The effect decreases quickly with the angle. With one degree about each axis, the two final attitudes differ by only sixty-three arc seconds. The difference is of second order, roughly the product of the two angles in radians. This is why linearised attitude control may treat the three axes separately when the errors are small.
[comp.7 | normal | M&C §2.9.1, p. 44, Eq. (2.119)]
The position of the new factor depends on the axis that defines it. When a manoeuvre is specified about a body axis, the new rotation multiplies the attitude matrix from the left. When it is specified about an axis with known inertial components, it multiplies from the right. Mixing these two cases is a common source of error in guidance code.
[comp.8 | key | M&C §2.4, p. 27, Eq. (2.47)]
Rotations are composed by multiplication from right to left, adjacent subscripts must match, and the order may only be exchanged when the angles are so small that second order terms are negligible.

## euler | 7 · Euler's theorem and the axis angle form
[euler.1 | normal | M&C §2.8, p. 40]
The matrix has three degrees of freedom, which raises the question of a more compact description. Euler's theorem provides one. Any rotation, no matter how many steps produced it, is equal to one rotation by an angle phi about a fixed axis. We denote the unit vector along this axis by e.
[euler.2 | normal | M&C §2.8, pp. 40–41, Eqs. (2.100)–(2.104)]
In terms of linear algebra, the theorem states that every attitude matrix has the eigenvalue one. The eigenvector is the rotation axis. The condition A times e equals e says that the axis has the same components in both frames, which is plausible, since a rotation leaves its own axis in place.
[euler.3 | normal | M&C §2.9.1, pp. 41–42, Eqs. (2.105)–(2.107)]
To construct the matrix from e and phi, we split an arbitrary vector x into a part parallel to the axis and a part perpendicular to it. The parallel part is unchanged. The perpendicular part is multiplied by the cosine of phi, and a third term appears along the cross product of e and x, with the sine of phi.
[euler.4 | normal | M&C §2.9.1, p. 42, Eq. (2.108)]
Since x is arbitrary, the matrix follows. It is the cosine of phi times the identity, minus the sine of phi times the cross product matrix of e, plus one minus the cosine of phi times e e transpose. The minus sign in the second term belongs to the passive convention. References that use active rotations have a plus sign here.
[euler.5 | normal | -]
As an example, consider a satellite that has to rotate by sixty degrees about its third axis and by twenty-five degrees about its first axis. Executed in sequence, the manoeuvre covers eighty-five degrees. The equivalent single rotation has an angle of only sixty-four point five degrees, about an inclined axis with components along all three body axes.
[euler.6 | normal | -]
At a slew rate of zero point five degrees per second, the sequence takes one hundred and seventy seconds, and the single rotation takes one hundred and twenty-nine seconds, without the time for acceleration and settling. A rotation about the Euler axis is therefore a natural starting point for slew design. The inertia, the actuator limits and exclusion zones for sensors then modify it.
[euler.7 | key | M&C §2.8, p. 40]
Every attitude can be expressed as one axis and one angle. This representation is the geometric basis of the quaternion, and it defines what we mean by the size of an attitude error.

## error | 8 · Attitude error and numerical accuracy
[error.1 | normal | M&C §2.10, p. 59, Eq. (2.179)]
Pointing performance is measured by an error rotation. Let R be the commanded frame and B the actual body frame. The error matrix A B R is the product of the actual attitude, A B N, and the transpose of the commanded attitude, A R N. If the control is perfect, this matrix is the identity.
[error.2 | normal | M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113)]
The pointing error is the Euler angle of this matrix. It can be obtained from the trace, since the trace depends on the angle only and not on the axis. The derivation takes a few lines from the axis angle form, and it's the paper exercise of this lesson. Textbooks then apply the inverse cosine to the result.
[error.3 | normal | -]
In exact arithmetic this is correct. In floating point arithmetic it's inaccurate exactly where we need it, at small angles. The cosine is flat near zero, so a small angle changes it only in the last digits. In double precision the smallest non zero angle that an inverse cosine can return is one point five times ten to the minus eight radians.
[error.4 | normal | -]
In single precision the limit is much worse. The smallest non zero result is three point five times ten to the minus four radians, or seventy-one arc seconds. If the requirement is ten arc seconds, the telemetry shows either zero or a violation, and both values are artefacts of the arithmetic.
[error.5 | normal | M&C §2.9.1, p. 43, Eq. (2.114)]
The remedy is to use the sine as well. The differences between opposite off diagonal elements are proportional to the sine of the angle, which has full resolution near zero. The two-argument arc tangent of the sine and the cosine is then accurate over the complete range from zero to one hundred and eighty degrees.
[error.6 | normal | M&C §2.9.1, p. 43, Eqs. (2.114)–(2.115)]
The axis needs separate treatment at both ends of the range. At zero angle it is undefined, because no rotation takes place. At one hundred and eighty degrees the sine vanishes, so the off diagonal differences carry no information, and the axis must be taken from another part of the matrix. The implementation exercise of this lesson covers both cases.
[error.7 | normal | M&C §2.10, p. 59, Eq. (2.180)]
For small errors a linear approximation is sufficient. The error matrix is the identity minus the cross product matrix of a small rotation vector. The three components of this vector are the errors about the three body axes. For an angle of one degree the approximation error is thirty-one arc seconds, and for zero point one degrees it is about zero point three arc seconds.
[error.8 | key | -]
This three component error vector is the link to the rest of the course. It is the input of the attitude controller in module seven, and it's the attitude state of the Kalman filter in module six.

## recap | Summary
[recap.1 | normal | -]
Let us summarise the results. The attitude matrix A B N converts vector components from the inertial frame to the body frame. Its elements are direction cosines, its rows are the body axes in inertial components, and its inverse is its transpose.
[recap.2 | normal | -]
We use the passive convention throughout. An active rotation matrix is the transpose of a passive one, and both pass every consistency check. Only a test with a known large rotation separates them.
[recap.3 | normal | -]
Rotations are composed from right to left with matching subscripts. Every composed rotation is equivalent to one rotation about the Euler axis, and the angle of that rotation is the measure of an attitude error. It should be computed from sine and cosine together, and not from an inverse cosine alone.
[recap.4 | normal | -]
In the lesson you implement these functions yourself, and automatic tests check them, including angles close to zero and close to one hundred and eighty degrees. Complete the derivation of the trace on paper before you start, because the implementation uses its result.
[recap.5 | plain | -]
The next lecture covers Euler angles. They describe the same rotations with three numbers that are easy to interpret for an operator, and we will examine the singularities that make them unsuitable for some tasks on board.
