# m01.L3 Quaternions

## open | Introduction
[open.1 | normal | M&C §6.1.2, p. 237]
This lecture introduces the unit quaternion, a description of attitude by four numbers. It is the representation of choice for attitude estimation, and it is found in star tracker outputs, in on-board attitude filters, in controllers and in most simulation tools.
[open.2 | normal | M&C §2.9.2, p. 45; §2.9.3, p. 46]
The reason lies in the limits of the other two representations. The attitude matrix has nine elements and six constraints, which makes it expensive to store and to keep consistent. Euler angles need three numbers only, but they have singular points. The quaternion uses four numbers with one constraint and has no singular point.
[open.3 | normal | M&C §2.7, p. 38]
In exchange, quaternions require care in two respects. Every attitude is described by two quaternions with opposite signs, and two different definitions of the product are in use. Both facts are harmless when they are known, and both have consequences in interfaces and control laws when they are ignored.
[open.4 | normal | - | pause]
We assume the results of the first two lectures. You need the axis angle form of the attitude matrix, the composition rule with the first rotation on the right, and the passive convention. Kinematics, that is the derivative of the quaternion, follows in the next lecture.
[open.5 | normal | - | pause]
The lecture has seven sections. We define the quaternion, derive the attitude matrix from it, and discuss the two signs. After that we extract the quaternion from a matrix, and compare the product conventions. The last two sections apply the results to the attitude error of a control loop and to the implementation in flight software.
[open.6 | key | -]
After this lecture you can convert between quaternions, axis and angle, and the attitude matrix. You can compose rotations in a stated convention, compute an attitude error that doesn't depend on the sign, and review a quaternion interface for the typical errors.

## def | 1 · Definition and interpretation
[def.1 | normal | M&C §2.9.3, p. 45, Eq. (2.124)]
The starting point is Euler's theorem. Any attitude is a single rotation by an angle phi about a unit vector e. The quaternion contains the vector e multiplied by the sine of half the angle, and as the fourth element the cosine of half the angle.
[def.2 | normal | M&C §2.7, p. 37, Eq. (2.81)]
The first three elements are called the vector part and the last one the scalar part. In this course the scalar part is the fourth element, as in Markley and Crassidis. Other sources place it first and call it q zero, so the order of the elements belongs to every interface definition.
[def.3 | normal | M&C §2.9.3, p. 46]
The sum of the squares is one, because e has unit length and sine and cosine squared add up to one. Four numbers with one constraint leave three degrees of freedom, which is exactly what a rotation needs. Attitude quaternions are therefore always unit quaternions.
[def.4 | normal | -]
We take the imaging attitude of the previous lecture, with roll thirty, pitch ten and yaw four degrees. As a single rotation it has an angle of thirty-one point five degrees, and an axis close to the first body axis. The quaternion is zero point two five five, zero point zero nine three, zero point zero one one, and zero point nine six two.
[def.5 | normal | -]
The numbers can be interpreted directly. The scalar part gives the size of the rotation. If it is close to one, the rotation is small, and if it is zero, the rotation is one hundred and eighty degrees. The vector part gives the axis. Here the first element dominates, so the attitude is mainly a rotation in roll.
[def.6 | normal | M&C §2.10, p. 59, Eq. (2.184)]
For small rotations the vector part is half of the rotation vector. An element of zero point zero zero one corresponds to two milliradians, or about zero point one one degrees. This rule is useful when you read raw telemetry, and it is the basis of the error state in attitude filters.
[def.7 | key | M&C §2.9.3, p. 45, Eq. (2.124)]
The unit quaternion contains the axis multiplied by the sine of half the angle, and the cosine of half the angle. In this course the scalar part is the last element.

## mat | 2 · The attitude matrix
[mat.1 | normal | M&C §2.9.1, p. 42, Eq. (2.108)]
To transform a vector we need the attitude matrix as a function of the quaternion. In the first lecture we derived the axis angle form, with the cosine and the sine of the full angle. We now replace both functions by half angles.
[mat.2 | normal | M&C §2.9.3, p. 45, Eqs. (2.124)–(2.125)]
The cosine of phi is the difference between the squares of the cosine and the sine of the half angle. The sine of phi is twice their product. These combinations are exactly products of quaternion elements, and the trigonometric functions disappear.
[mat.3 | normal | M&C §2.9.3, p. 45, Eq. (2.125)]
The result has three terms. The first is a multiple of the identity matrix, the second is antisymmetric and contains the cross product matrix of the vector part, and the third is the outer product of the vector part with itself. Written out by element, this becomes the matrix that you find in flight code, and its first row is the first paper exercise.
[mat.4 | normal | M&C §2.9.3, p. 46]
Every element is a sum of products of two quaternion elements. No sine, cosine or square root is needed, so the function has no special cases and a constant execution time. This is a useful property in a control loop with a fixed schedule.
[mat.5 | normal | M&C §2.9.3, pp. 46–47, Eqs. (2.128)–(2.130)]
A single vector can also be transformed without the matrix, by multiplying it with the quaternion on the left and the conjugate on the right. For one vector both ways are acceptable. If many vectors are transformed with the same attitude, for example all stars of an image, compute the matrix once and use it for all of them.
[mat.6 | normal | -]
The quadratic form also shows why the norm matters. If the quaternion is multiplied by a factor k, the matrix is multiplied by k squared. A norm error of one tenth of a percent changes the length of every transformed vector by two tenths of a percent. The matrix is then no longer orthogonal, although each number looks plausible.
[mat.7 | key | M&C §2.9.3, pp. 45–46]
The attitude matrix is a quadratic function of the quaternion. It needs no trigonometric functions, and it is orthogonal only if the quaternion has unit norm.

## sign | 3 · Two quaternions for one attitude
[sign.1 | normal | M&C §2.9.3, p. 47]
Because the matrix is quadratic, it doesn't change when all four elements change their sign. The quaternions q and minus q describe the same attitude. This is called the double cover of the rotation group.
[sign.2 | normal | M&C §2.9.3, p. 47]
The half angle explains where the second quaternion comes from. Rotate the body by three hundred and sixty degrees. The attitude is the same as before, but the half angle has only advanced by one hundred and eighty degrees, so sine and cosine have changed their signs. The quaternion returns to its initial value after two full revolutions.
[sign.3 | normal | M&C §2.9.3, pp. 47–48]
Can we remove the ambiguity by a rule, for example a scalar part that is never negative? The rule is common for telemetry and for the comparison of data. But a continuous motion through one hundred and eighty degrees then produces a jump, where all four elements change their sign from one sample to the next.
[sign.4 | normal | -]
This has practical consequences for post-processing. Suppose that two consecutive samples have opposite signs, and you interpolate linearly between them. Halfway between, the elements almost cancel, and after normalisation the result is an arbitrary attitude. Before any interpolation, averaging or filtering, compare the signs of neighbouring samples.
[sign.5 | normal | -]
The test is simple. Compute the scalar product of the two four-element vectors. If it is negative, reverse the sign of the second quaternion. The sequence is then continuous, and the attitude is unchanged.
[sign.6 | normal | -]
The comparison of two attitudes follows the same principle. The magnitude of the scalar product equals the cosine of half the angle between them. For the two quaternions of our satellite, q and minus q, it is one, so the angle is zero. A comparison of the elements would report a difference of up to one point nine, although nothing has moved.
[sign.7 | key | M&C §2.9.3, p. 47]
The quaternions q and minus q represent the same attitude. Software must treat them as equal, and it must not assume that the elements are continuous unless the sign has been checked.

## ext | 4 · Extraction from the matrix
[ext.1 | normal | M&C §2.9.3, p. 48]
The conversion in the other direction is needed when an algorithm delivers a matrix, for instance a TRIAD solution or a sensor alignment. The matrix contains all information about the products of the elements, so in principle the task is simple algebra.
[ext.2 | normal | M&C §2.9.3, p. 48, Eq. (2.135)]
The diagonal of the matrix determines the squares of the four elements. The elements beside the diagonal determine their products, and with them the relative signs. One element is therefore computed from its square, and the other three follow from products divided by this first element.
[ext.3 | normal | -]
The division is the critical point. A common shortcut always starts with the scalar part. At a rotation of one hundred and eighty degrees the scalar part is zero, and the division fails. Near this angle it is a small number that results from the subtraction of nearly equal quantities, and the relative error is large.
[ext.4 | normal | -]
We test the shortcut at a rotation of one hundred and seventy-nine point nine degrees, with matrix elements that are rounded to six decimal places. The computed quaternion has a norm of zero point eight seven instead of one. After normalisation the attitude error is still one hundred and twenty-six arc seconds, which is far more than the rounding of the matrix can explain.
[ext.5 | normal | M&C §2.9.3, p. 48]
The remedy is to start with the largest of the four elements. The four squares add up to one, so the largest square is at least one quarter, and the largest element is at least one half. The division is then always well conditioned. In our test the error decreases to zero point one five arc seconds, which is the effect of the rounding alone.
[ext.6 | key | M&C §2.9.3, p. 48]
Compute the element with the largest magnitude first, and derive the others from it. The overall sign remains free, and it has to be chosen by a rule or by comparison with the previous sample.

## prod | 5 · Composition and product conventions
[prod.1 | normal | M&C §2.9.3, p. 47, Eq. (2.133)]
Two consecutive rotations are combined by the quaternion product. In this course the product, written with a circled cross, is defined so that the matrix of the product is the product of the matrices in the same order. The first rotation therefore stands on the right, exactly as for matrices.
[prod.2 | normal | M&C §2.7, p. 37, Eq. (2.82a)]
The product is bilinear. It combines each element of one quaternion with each element of the other one, which requires sixteen multiplications. The product of two attitude matrices needs twenty-seven. In a simulation with millions of steps this difference is measurable, and the single constraint of the result is easier to restore than the six constraints of a matrix.
[prod.3 | normal | M&C §2.9.3, p. 47, Eq. (2.133)]
The star tracker is the standard example. It delivers the attitude of its own sensor frame S with respect to the inertial frame N. The alignment of the sensor is known as the rotation from S to the body frame B. The body attitude is the product of the alignment quaternion on the left and the measured quaternion on the right, and the letters of adjacent frames match, as they do for matrices.
[prod.4 | normal | M&C §2.7, pp. 37–38]
A second definition goes back to Hamilton, who introduced quaternions in the year eighteen forty-four. The two definitions differ in a single place in the formula. As a consequence the order of the factors is reversed, so the Hamilton product of q and p equals the other product of p and q.
[prod.5 | normal | Solà 2017, §3.1, pp. 34–36]
Both conventions are in active use. According to the overview by Solà, the Hamilton convention is found in robotics libraries such as Eigen, ROS and Ceres, while the other one, often called the JPL convention, is mainly used in aerospace. A satellite project that takes its flight software from one community and its analysis tools from the other one meets both.
[prod.6 | normal | -]
What does a mistake look like? A satellite is rotated by forty degrees in yaw, and a camera is mounted with a roll angle of twenty degrees. With the correct order and with the reversed order, the camera attitudes differ by thirteen point six degrees. Both quaternions have unit norm, and neither of them looks wrong in the telemetry.
[prod.7 | normal | -]
No plausibility check on the norm finds this error. If one of the two rotations is the identity, or if both have the same axis, the results are even identical. A test must therefore use two large rotations about different axes, and compare the product with the product of the matrices.
[prod.8 | normal | M&C §2.7, p. 39, Eqs. (2.91) and (2.95); §2.9.3, p. 46]
The inverse rotation is simple. For a unit quaternion the inverse is the conjugate, which means that the vector part changes its sign. It corresponds to the transpose of the matrix, and it exchanges the two frames.
[prod.9 | key | M&C §2.7, p. 38]
Before you use a quaternion formula from another source, establish four facts. These are the position of the scalar part, the product definition, the frames that are related, and the direction of the transformation.

## err | 6 · Attitude error and control
[err.1 | normal | M&C §7.2, p. 289, Eq. (7.2)]
The most frequent use of the product on board is the attitude error. The error quaternion is the current attitude multiplied by the inverse of the commanded attitude. It describes the rotation from the commanded frame to the body frame. A difference of the two quaternions, element by element, has no such meaning.
[err.2 | normal | M&C §2.10, p. 59, Eq. (2.184)]
For small errors, twice the vector part gives the three error angles about the body axes. An error quaternion with a first element of zero point zero zero zero two therefore means a roll error of zero point four milliradians, or eighty-three arc seconds. The scalar part is nearly one. How far it deviates is the second paper exercise.
[err.3 | normal | M&C §2.10, p. 59, Eq. (2.179); §6.2.2, p. 247, Eq. (6.37)]
Attitude estimation uses the same form with other roles. There the error is the true attitude multiplied by the inverse of the estimated attitude, and the filter estimates its three small components instead of the four elements. If the two factors are exchanged, the result is the inverse error, and every correction has the wrong sign.
[err.4 | normal | M&C §7.2, p. 290, Eq. (7.7)]
This makes the vector part a natural feedback signal. A standard control law commands a torque that is the negative sum of two terms, a gain times the vector part of the error quaternion and a second gain times the body rate. The first term acts as a spring, and the second one as a damper.
[err.5 | normal | M&C §7.2, pp. 290–291]
The law has a weakness that follows from the double cover. If the scalar part of the error is negative, the same attitude error is represented as a rotation the long way round. The controller still converges, but it doesn't necessarily take the shortest path.
[err.6 | normal | -]
A simulation of one axis shows the effect. The attitude error is ten degrees, but the error quaternion has a negative scalar part, so it represents three hundred and fifty degrees. The satellite rotates by almost a full revolution, reaches a rate of five point six degrees per second, and needs one hundred and fifty-four seconds instead of thirty-nine.
[err.7 | normal | M&C §7.2, p. 291, Eq. (7.12); §7.6, p. 313]
This behaviour is known as unwinding. On a real spacecraft it can point a sensitive instrument at the Sun or saturate the reaction wheels. The remedy is one factor in the control law, the sign of the scalar part. The feedback then always acts along the shorter rotation.
[err.8 | normal | M&C §7.6, p. 314]
The sign function introduces a new detail. Close to one hundred and eighty degrees both directions are equally long, and measurement noise can switch the sign back and forth. The controller then stays near this attitude without a decision. A hysteresis, which keeps the previous sign until the scalar part has clearly crossed zero, avoids the problem.
[err.9 | key | M&C §7.2, pp. 289–291]
The attitude error is the product of the current attitude and the inverse commanded attitude. A control law and a monitoring function must give the same result for the error quaternion and for its negative.

## impl | 7 · Implementation in flight software
[impl.1 | normal | M&C §2.9.3, p. 46]
The remaining points concern the implementation. The first one is the norm. Integration and rounding move the quaternion slowly away from unit length. The correction is a division by the norm, one square root and four divisions, while a drifting matrix needs a complete orthogonalisation.
[impl.2 | normal | -]
Normalisation shouldn't hide errors. A small deviation is expected and corrected in every cycle. A large deviation indicates corrupted data, a missing update or a wrong element order. The software should therefore check the norm before the correction, and reject the quaternion if the deviation exceeds a limit.
[impl.3 | normal | -]
The second point is the resolution in telemetry. If each element is transmitted as a sixteen bit integer, the rounding causes attitude errors of up to twelve arc seconds, with a mean of six. In single precision floating point the maximum is about zero point zero two arc seconds. For a precise payload the integer format alone can consume the error budget.
[impl.4 | normal | -]
The third point is interpolation. Attitude samples have to be evaluated at the exposure time of an image, which lies between two samples. If the samples are ten degrees apart, a linear interpolation of the elements with subsequent normalisation has an error below five arc seconds. If they are sixty degrees apart, the error grows to a quarter of a degree.
[impl.5 | normal | -]
For large steps the interpolation has to follow the rotation itself. Compute the relative quaternion between the two samples, scale its angle, and multiply it with the first sample. This is known as spherical linear interpolation. It is exact for a constant rotation axis and a constant rate.
[impl.6 | normal | -]
Finally, the interface document. A quaternion field needs the order of the elements, the two frames, the direction of the transformation, the sign rule and one numerical example. The example is the most effective part, because it allows the receiver to verify all conventions with a single test.
[impl.7 | key | -]
Check the norm, then normalise. Choose the number format from the pointing budget, compare signs before interpolation, and document the convention together with a numerical example.

## recap | Summary
[recap.1 | normal | -]
Let us summarise the results. A unit quaternion contains the rotation axis multiplied by the sine of half the angle, and the cosine of half the angle. The attitude matrix is a quadratic function of these four elements, without trigonometric functions and without singular points.
[recap.2 | normal | -]
The quaternions q and minus q represent the same attitude. The extraction from a matrix starts with the element of the largest magnitude, and its overall sign is free.
[recap.3 | normal | -]
In the convention of this course, the product has the same order as the product of the matrices. The Hamilton product has the reverse order. The attitude error is a product with an inverse, and a controller uses its vector part together with the sign of the scalar part.
[recap.4 | normal | -]
In the lesson you implement the conversions, the product, the inverse and the attitude error. The automatic tests include a rotation of one hundred and eighty degrees and quaternions of both signs. Two derivations on paper treat one element of the matrix and the scalar part of a small error.
[recap.5 | plain | -]
The next lecture derives the kinematic equation of the quaternion. It connects the attitude with the body rates that the gyros measure, and it shows how the equation is integrated in flight software and in simulations.
