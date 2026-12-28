# m01.L4 Attitude kinematics and integration

## open | Introduction
[open.1 | normal | M&C Ch. 3, p. 67]
This lecture covers attitude kinematics, the relation between the angular velocity of a spacecraft and the change of its attitude. The kinematic equation contains no forces or torques. It is purely geometric, and it applies to every rotating body in the same form.
[open.2 | normal | M&C §6.2.2, p. 251]
The equation is used in two places. On board, the attitude filter propagates the attitude with gyro rates between two star tracker measurements. On the ground, every attitude simulation integrates the same equation together with the dynamics. An error in its implementation affects both the flight software and the tool that is meant to verify it.
[open.3 | normal | -]
The requirements follow from the time without measurements. Suppose that the star tracker is blinded by the Sun for ten minutes, and the gyro has an uncorrected bias of one degree per hour. The attitude error then grows to ten arc minutes. From an altitude of five hundred and fifty kilometres this displaces an image by one point six kilometres. The integration algorithm should add nothing of similar size.
[open.4 | normal | - | pause]
From the previous lectures you need the small angle form of the attitude matrix, the quaternion product, and the rule that the newest rotation stands on the left. The dynamics, which explain how torques change the angular velocity, are the subject of module two.
[open.5 | normal | - | pause]
The lecture has seven sections. We define the angular velocity and its measurement, derive the kinematic equation of the matrix and that of the quaternion, and solve it for a constant rate. Then we treat numerical integration for variable rates, the effect of vibrations that is known as coning, and the verification of a propagation function.
[open.6 | key | -]
After this lecture you can derive the quaternion kinematic equation, propagate an attitude with gyro data, choose an integration method and a step size from an error requirement, and test the implementation independently.

## rate | 1 · Angular velocity and gyro measurements
[rate.1 | normal | M&C §3.1.1, pp. 68–69, Eq. (3.4)]
The angular velocity is a vector. Its direction is the instantaneous rotation axis, and its magnitude is the rotation rate in radians per second. It is defined as the limit of a small rotation vector divided by the time in which this rotation takes place.
[rate.2 | normal | M&C §3.1.1, p. 69, Eq. (3.8); §3.2, p. 71]
As always, two frames and one coordinate system have to be named. In this course omega is the rate of the body frame relative to the inertial frame, given in body components. If the two frames are exchanged, the vector changes its sign. If the components are given in the inertial frame, the kinematic equation has a different form.
[rate.3 | normal | M&C §4.7, p. 140]
Body components are the natural choice, because gyros on spacecraft are almost always mounted rigidly to the structure. Two types of output exist. A rate gyro reports the angular rate at an instant. A rate integrating gyro reports the angle that has accumulated since the last sample.
[rate.4 | normal | M&C §4.7.1, pp. 143–144, Eqs. (4.31) and (4.34)]
The measured rate isn't the true rate. The usual model adds a slowly varying bias and white noise, and in a more detailed form also scale factor errors and misalignments. The estimation of these errors belongs to module six. Here we assume a corrected rate and concentrate on the integration.
[rate.5 | normal | M&C §3.1.2, p. 70, Eq. (3.12)]
Angular velocities of successive frames add as vectors, if all of them are expressed in the same components. A controller that points to the Earth uses this rule. It subtracts the rotation of the orbit frame, transformed into the body frame, from the gyro rate, and obtains the rate of the body relative to the orbit frame.
[rate.6 | normal | -]
Can the three rates simply be integrated separately? For a rotation about one fixed axis this is correct, and the angle is the time integral of the rate. If the axis changes its direction, the result is wrong, because finite rotations don't commute. The integral of the angular velocity vector has no geometric meaning in this case.
[rate.7 | key | M&C §3.1.1, pp. 68–69]
The angular velocity relates two frames and is given in the components of one of them. In this course it is the rate of the body relative to the inertial frame, in body components.

## mat | 2 · Kinematics of the attitude matrix
[mat.1 | normal | M&C §3.1.1, p. 68, Eqs. (3.1)–(3.2)]
We derive the equation first for the attitude matrix. During a short time delta t the body rotates by a small angle vector, which is omega multiplied by delta t. The attitude at the end of the interval is this small rotation, multiplied from the left on the attitude at its beginning.
[mat.2 | normal | M&C §2.10, p. 59, Eq. (2.180); §3.1.1, p. 68, Eq. (3.2)]
The small rotation stands on the left for two reasons. It is the latest rotation in the sequence, and its components are given in the body frame. From the first lecture we know its approximation, the identity matrix minus the cross product matrix of the angle vector.
[mat.3 | normal | M&C §3.1.1, p. 68, Eqs. (3.1)–(3.3)]
We insert the approximation, subtract the initial attitude and divide by delta t. In the limit of a vanishing time step the neglected terms disappear. The derivative of the attitude matrix is minus the cross product matrix of omega, multiplied by the attitude matrix.
[mat.4 | normal | M&C §3.1.1, p. 69, Eq. (3.9)]
The equation is linear in the attitude matrix, and it preserves orthogonality, because the cross product matrix is antisymmetric. This is a property of the exact solution. A numerical integration of the nine elements preserves it only approximately, and the errors accumulate.
[mat.5 | normal | M&C §3.1.1, p. 68, Eq. (3.3)]
The minus sign belongs to the passive interpretation. A reference direction that is fixed in inertial space rotates in the opposite sense when it is observed from the body. In a source with the active interpretation the same equation has a plus sign, or the factors are exchanged.
[mat.6 | key | M&C §3.1.1, p. 68, Eq. (3.3)]
The derivative of the attitude matrix is minus omega cross times the matrix. The sign and the position of the factor depend on the convention, and a test with a known rotation has to confirm them.

## quat | 3 · Quaternion kinematics
[quat.1 | normal | M&C §2.10, p. 59, Eq. (2.184); §3.2.1, p. 71, Eq. (3.17)]
The derivation for the quaternion follows the same steps. The small rotation is now a quaternion. Its vector part is half of the small angle vector, and its scalar part is one, apart from terms of second order.
[quat.2 | normal | M&C §3.2.1, p. 71, Eqs. (3.16)–(3.18)]
We multiply this quaternion from the left on the attitude, subtract the initial value, divide by delta t and take the limit. The result is one half of the product of omega and q, where omega is written as a quaternion with a scalar part of zero.
[quat.3 | normal | -]
A numerical value helps to check the order of magnitude. At the identity attitude, with a rate of one degree per second about the first axis, the derivative of the first element is zero point zero zero eight seven per second, and the other three derivatives are zero. After one second the first element is approximately zero point zero zero eight seven, which is half of one degree in radians.
[quat.4 | normal | M&C §3.2.1, p. 71, Eqs. (3.18) and (3.20)]
The equation is linear in the quaternion for a given rate, and linear in the rate for a given quaternion. The second form is a matrix with four rows and three columns, multiplied by omega. You write this matrix in the exercise, and its last row is the paper derivation of this lesson.
[quat.5 | normal | M&C §3.2.1, p. 71, Eq. (3.18); §3.2.5, p. 75]
Compare this with the rate equation of the Euler angles. There the matrix contains trigonometric functions and has no inverse at gimbal lock. Here the right side consists of products only, and it is valid for every attitude. This is the main reason why simulations integrate the quaternion.
[quat.6 | normal | M&C §3.2.1, p. 71, Eq. (3.19)]
The derivative is always perpendicular to the quaternion in the space of four dimensions. The exact solution therefore stays on the unit sphere. A numerical solution moves along a tangent for a finite step and leaves the sphere, so the norm is a simple indicator for the quality of the integration.
[quat.7 | normal | M&C §2.9.3, p. 45, Eq. (2.124)]
The factor one half has a direct interpretation. The quaternion contains half of the rotation angle, so for a rotation about a fixed axis it moves along a circle at half of the body rate. A missing factor of one half is a frequent implementation error, and the simulated satellite then rotates twice as fast.
[quat.8 | key | M&C §3.2.1, p. 71, Eqs. (3.18)–(3.19)]
The derivative of the quaternion is one half omega times q, in the product convention of this course. The equation has no singular point, and its exact solution preserves the norm.

## const | 4 · Propagation with a constant rate
[const.1 | normal | M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61)]
If the angular velocity is constant during a time step, the equation has a closed solution. The body rotates about a fixed axis, the direction of omega, by the angle omega times delta t. We already know the quaternion of such a rotation from its axis and angle.
[const.2 | normal | -]
As an example, a satellite performs a slew with one degree per second about the roll axis, and the software runs at ten hertz. The angle per step is zero point one degrees. The step quaternion has a first element of zero point zero zero zero eight seven, and a scalar part that differs from one by less than one millionth.
[const.3 | normal | M&C §6.2.2, p. 251, Eq. (6.60)]
The new attitude is the product of the step quaternion on the left and the old attitude on the right. Both factors have unit norm, so the result has unit norm as well, except for rounding errors. No truncation error occurs, and the step size is limited only by the assumption of a constant rate.
[const.4 | normal | -]
Two details matter in the implementation. If the rate is zero, the axis is undefined, and the division by its magnitude fails. The function has to return the identity quaternion in this case. For very small angles a series for the sine divided by the angle avoids the loss of accuracy.
[const.5 | normal | M&C §6.2.2, p. 251]
The attitude filter in Markley and Crassidis uses exactly this step. It treats the estimated rate as constant between two gyro samples. Whether this assumption is acceptable depends on the change of the rate vector within one sample interval, and this leads to the next section.
[const.6 | key | -]
For a constant rate, the attitude after a step is the product of a step quaternion, built from the axis and angle of the rotation, and the previous attitude. The solution is exact and preserves the norm.

## num | 5 · Numerical integration for variable rates
[num.1 | normal | -]
During a slew the rate vector changes continuously. We use a manoeuvre of sixty seconds as the reference case. The roll rate increases to two degrees per second and returns to zero, a yaw rate of zero point two degrees per second is constant, and the pitch rate oscillates with zero point three degrees per second. The total rotation is about sixty-one degrees.
[num.2 | normal | Vallado §8.5, p. 528, Eq. (8-5)]
The simplest method evaluates the derivative at the beginning of the step and extrapolates along the tangent. It is called the Euler method and has first order. With a step of one second, the attitude error at the end of the manoeuvre is three hundred and sixty-three arc seconds, and the norm deviates by almost four parts in a thousand.
[num.3 | normal | -]
Is the closed solution of the previous section better? With the rate from the beginning of each step it preserves the norm, but the attitude error is practically unchanged. The error now comes from the input, because the rate at the beginning isn't representative for the whole step. During an acceleration it is always too small, and during a deceleration it is always too large. With the rate from the middle of the step the error drops to one point two arc seconds.
[num.4 | normal | Vallado §8.5, pp. 528–529, Eq. (8-6)]
A general method for variable rates is the classical Runge Kutta method of fourth order. It evaluates the derivative four times, at the beginning, twice in the middle and at the end of the step. The new value uses a weighted mean of these four slopes, in which the two middle slopes count twice.
[num.5 | normal | Vallado §8.5, p. 529]
Fourth order means that the global error decreases with the fourth power of the step size. Half the step reduces the error to about one sixteenth. In our manoeuvre a step of one second leaves an error of about one thousandth of an arc second, which is far below any pointing requirement.
[num.6 | normal | -]
The comparison of all four variants at the same step size shows the structure of the problem. Both variants that use the initial rate have nearly the same error, although one of them is exact for a constant rate. The variant with the rate from the middle is better by a factor of about three hundred, and the Runge Kutta method by a factor of almost three hundred thousand.
[num.7 | normal | Solà 2017, §4.6.2, p. 52]
Runge Kutta methods don't preserve the norm exactly, since they add slopes to the quaternion. The quaternion is therefore normalised after the step. The normalisation removes the error in the length only. An error in the attitude itself is not visible in the norm, and it isn't corrected.
[num.8 | normal | -]
The choice of the method depends on the available data. The Runge Kutta method needs the rate in the middle of the step, which a simulation can compute. Gyro data exist only at the sample times, so the sampling rate determines the step, and the formula has to work with the measured increments.
[num.9 | key | Vallado §8.5, pp. 528–529]
The error of a propagation has two sources, the integration formula and the representation of the rate within the step. A higher order helps only if the rate is known at the intermediate points.

## coning | 6 · Coning motion
[coning.1 | normal | M&C §2.1, p. 18; §2.7, p. 38]
Rate integrating gyros deliver the exact angle increments about three body axes. Even with perfect increments the attitude can be wrong, because the order of the partial rotations within the interval is lost. Rotations don't commute, so the order matters.
[coning.2 | normal | Blaha & Gilmore 1973, §4.3.5.c, p. 4-20]
The critical case is a vibration about two axes with a phase shift of a quarter period. The third body axis then moves along the surface of a narrow cone, and the motion is called coning. It occurs in structures with rotating equipment, for example reaction wheels or cryocoolers.
[coning.3 | normal | -]
Consider an amplitude of zero point zero one degrees and a frequency of ten hertz. The spacecraft returns to its initial attitude after each period. Nevertheless the gyro about the third axis measures a constant rate of zero point two degrees per hour. This is a correct measurement of the body rate, and not a sensor error.
[coning.4 | normal | -]
An algorithm that resolves the vibration compensates this rate with the products of the other two axes. If the software only processes sums over one tenth of a second, this information is missing, and the computed attitude drifts by zero point two degrees per hour. The effect looks exactly like a gyro bias, but no calibration at rest will find it.
[coning.5 | normal | Blaha & Gilmore 1973, §5.2.2.a, pp. 5-15 and 5-21]
The remaining error depends on the ratio of the update interval to the vibration period. With one hundred updates per second instead of ten, the drift in our example falls to zero point zero one three degrees per hour. Tests of a strapdown system at the Draper Laboratory in the nineteen seventies reported that the remaining error grows with the product of the coning frequency and the step size.
[coning.6 | normal | Solà 2017, §4.6.2, p. 51, Eq. (227)]
There are two remedies. The attitude can be updated at a higher rate than the output of the filter, inside the gyro electronics or in a fast task. Or a correction term is added, which contains the cross product of consecutive angle increments and restores the lost information about the order to leading order.
[coning.7 | key | -]
Coning is a real motion with a zero mean rotation and a constant measured rate. The update rate of the attitude algorithm has to be chosen from the vibration spectrum of the spacecraft, not only from the slew rate.

## test | 7 · Error budget and verification
[test.1 | normal | -]
We can now put the error sources in relation. For the ten minutes without star tracker data, the gyro bias of one degree per hour contributes six hundred arc seconds. A random walk of zero point zero one degrees per square root of an hour contributes fifteen. The integration should stay below one arc second, and in our manoeuvre all methods except the two that use the rate at the beginning of the step achieve this with ten steps per second.
[test.2 | normal | -]
A further source is the time tag. If the gyro samples are assigned to the wrong time, the attitude is correct for another instant. During a slew with one degree per second, an error of ten milliseconds corresponds to thirty-six arc seconds. No integration formula can remove it, so the time tags belong to the interface specification.
[test.3 | normal | -]
How do you verify a propagation function? The first test uses a constant rate, where the closed solution is known. Choose an axis that is not aligned with a body axis, and more than one revolution, so that errors in the sign and in the factor one half become visible.
[test.4 | normal | Vallado §8.5, p. 529]
The second test checks the order of the method. Integrate a manoeuvre with a variable axis, reduce the step by a factor of two, and compare the errors with a reference that uses a much smaller step. If the ratio doesn't agree with the theory, the implementation is wrong, even if the result looks plausible.
[test.5 | normal | -]
The third test is a comparison with an independent implementation. Integrate the attitude matrix instead of the quaternion, and convert the result. The two implementations share neither the product convention nor the factor one half. If they agree in a general motion, a common error is unlikely.
[test.6 | key | -]
Compare the integration error with the errors of the gyro and the time tags. Verify the function with a closed solution, with a test of the order, and with an independent representation.

## recap | Summary
[recap.1 | normal | -]
Let us summarise the results. The angular velocity is the limit of a small rotation per unit of time. In this course it describes the body relative to the inertial frame, in body components, and the newest rotation stands on the left.
[recap.2 | normal | -]
The derivative of the attitude matrix is minus omega cross times the matrix. The derivative of the quaternion is one half omega times q. The quaternion equation has no singular point and preserves the norm.
[recap.3 | normal | -]
For a constant rate the step is exact. For a variable rate a method of higher order needs the rate at intermediate points. Vibrations about two axes cause a drift, if the update rate of the attitude is too low.
[recap.4 | normal | -]
In the lesson you implement the derivative, the exact step and the Runge Kutta method, and you measure the order of the methods in the notebook. The last automatic test uses a coning motion. The paper derivation treats the derivative of the scalar part.
[recap.5 | plain | -]
This lecture completes module one. In the project of this module you combine all functions into one attitude library. Module two then adds the dynamics, beginning with the inertia tensor of the spacecraft.
