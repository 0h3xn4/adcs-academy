# m06.L1 Extended Kalman filter

## open | Introduction
[open.1 | normal | M&C §12.3.7.2, pp. 466–467]
This lecture introduces the extended Kalman filter. The filter of module five is limited to linear models, but the motion of a satellite and most of its sensors are described by nonlinear equations. The extended filter linearises these equations at the current estimate and keeps the structure of prediction and update.
[open.2 | normal | NFBP Editor's Preface, p. v]
It is the standard method for navigation on board. NASA has used it since the time of Gemini and Apollo, in more than one hundred missions of the Space Shuttle and in many robotic missions. The approximation has limits, however. An engineer must know when the linearisation is valid and how an invalid one is recognised.
[open.3 | normal | -]
The example is the flyby of a small asteroid. A spacecraft passes it with a relative speed of five metres per second. A laser range finder measures the distance, and a camera together with a star tracker measures the direction. The filter estimates the relative position and the relative velocity in the plane of motion.
[open.4 | normal | - | pause]
We assume the linear Kalman filter, the process noise of a discrete model, and the test values NEES and NIS from module five. The partial derivatives of the direction and the process noise of the motion model are your derivations on paper, so these formulas aren't shown here.
[open.5 | normal | - | pause]
The lecture has eight sections. We start with nonlinear models and with the linearisation. Then follow the equations of the filter and the model of the flyby. Section five treats the calculation and the test of the partial derivatives, section six the innovation of an angle. The last two sections cover the linearisation error and the verification of the filter.
[open.6 | key | -]
After this lecture you can write a nonlinear model for a filter, state the equations of the extended Kalman filter, verify partial derivatives numerically, process angles correctly, estimate the size of the linearisation error, and select a measure against an overconfident filter.

## model | 1 · Nonlinear models
[model.1 | normal | NFBP §1.1.1–§1.1.2, pp. 1–2, Eqs. (1.1), (1.7)]
The general model has two functions. The function f describes how the state changes with time. The function h calculates the measurement from the state. In the linear filter both functions are matrices. Now they can be arbitrary differentiable functions. The noise is still added to the result.
[model.2 | normal | -]
Both functions are nonlinear in most navigation problems. The gravity of the Earth decreases with the square of the distance. A distance is the square root of a sum of squares, and a direction is an inverse tangent. The equations of the attitude contain products of rates and attitude parameters.
[model.3 | normal | NFBP §1.1.1, p. 2]
A nonlinear function changes the shape of a probability distribution. If the state has a normal distribution before the function, the result in general doesn't have one. The mean and the covariance then no longer describe the distribution completely, and the derivation of the linear Kalman filter isn't valid any more.
[model.4 | normal | -]
We calculate an example. The asteroid is one thousand eight hundred metres ahead, and its position across the line of sight is uncertain by one hundred metres. Every offset to the side increases the distance, to the left as well as to the right. The distribution of the distance is therefore one-sided, with a mean increase of two point eight metres.
[model.5 | normal | NFBP §1.1.4, p. 5, Eq. (1.34)]
In general, the mean value of the function isn't the function of the mean value. An exact filter would have to transform the complete probability distribution in every step. For a real-time system with ten or twenty states, this is not possible. A practical filter needs an approximation.
[model.6 | normal | M&C Ch. 1, p. 2]
The extended Kalman filter approximates the functions and keeps only the mean and the covariance. The price is the loss of a guarantee. The linear filter converges under known conditions. For the extended filter there is no such proof, and with poor initial values it can diverge.
[model.7 | key | NFBP §1.1.1–§1.1.4, pp. 1–5]
Navigation models consist of two nonlinear functions, f for the motion and h for the measurement. After a nonlinear function, a normal distribution is generally no longer normal. The filter can therefore only be an approximation.

## lin | 2 · Linearisation at the current estimate
[lin.1 | normal | M&C §12.3.7.2, p. 467]
The approximation is a Taylor series that ends after the linear term. The function at the true state is replaced by the function at the estimate, plus the matrix of the partial derivatives times the estimation error. This matrix is called the Jacobian matrix. All terms of second and higher order are neglected.
[lin.2 | normal | M&C §12.3.7.2, p. 467, Table 12.3]
Two Jacobian matrices are necessary. F contains the derivatives of the motion f with respect to the state, H the derivatives of the measurement h. Each row belongs to one component of the function, each column to one component of the state. They have the same position in the equations as the matrices of the linear filter.
[lin.3 | normal | M&C §12.3.7.2, p. 467]
The point of the linearisation is the current estimate. This is the essential idea of the extended filter. A reference trajectory that is calculated in advance would become inaccurate if the real motion differs from the plan. The estimate is updated continuously, so the linearisation always uses the best available information.
[lin.4 | normal | M&C §12.3.7.2, p. 467]
This choice has a consequence. In the linear filter, covariance and gain can be calculated before the flight, because they don't depend on the measured values. In the extended filter, the matrices depend on the estimate and the estimate depends on the measurements. The gain must be calculated on board, and every flight has a different covariance.
[lin.5 | normal | NFBP §4.3, p. 38]
The approximation is good if the curvature of the function is small over the range of the uncertainty. Both quantities are important. A strongly curved function is harmless if the estimate is accurate. A weakly curved function can cause problems if the initial uncertainty is large and the measurement is precise.
[lin.6 | normal | -]
In the example, the linear model for the distance contains only the offset along the line of sight. For an offset of one hundred metres across it, the linear model gives no change, but the real change is two point eight metres. This error is larger than the noise of the range finder with two metres. We will see its effect in section seven.
[lin.7 | key | M&C §12.3.7.2, p. 467]
The functions are replaced by a first-order Taylor series at the current estimate. The Jacobian matrices F and H contain the partial derivatives. The approximation requires that the curvature is small over the range of the uncertainty.

## eqs | 3 · Equations of the filter
[eqs.1 | normal | M&C §12.3.7.2, p. 467, Table 12.3; NFBP §1.1.4, p. 5, Eq. (1.26)]
The prediction of the state uses the complete nonlinear function. The new estimate is f of the old estimate. For an orbit this means a numerical integration of the equations of motion with all relevant accelerations. The linear matrix F is not used here, because the nonlinear function is more accurate.
[eqs.2 | normal | M&C §12.3.7.1, p. 466, Eq. (12.131); NFBP §1.1.4, p. 5, Eq. (1.30)]
The covariance is transformed with the Jacobian matrix. The new covariance is F P F transposed plus Q, as in the linear filter. The derivatives are evaluated at the estimate after the previous measurement. If the step is long, F must be integrated along the trajectory together with the state.
[eqs.3 | normal | M&C §12.3.7.2, p. 467, Table 12.3; NFBP §1.1.4, p. 5, Eq. (1.32)]
The innovation is the measurement minus the expected measurement. The expected measurement is h of the predicted state, again with the complete nonlinear function. A frequent error in first implementations is the use of H times the state. This product has no physical meaning, because H describes only small changes.
[eqs.4 | normal | M&C §12.3.7.2, p. 467, Table 12.3]
The Jacobian matrix H is evaluated at the predicted state. With it, the covariance of the innovation and the gain are calculated with the same formulas as before. The state is corrected with the gain times the innovation. If f and h are linear, all equations reduce to the linear Kalman filter.
[eqs.5 | normal | NFBP §1.1.4, pp. 6–7, Eqs. (1.41), (1.52)]
For the covariance after the update, the Joseph form is recommended. The short form is only valid for the exactly optimal gain. In an extended filter the covariance is approximate, so the gain can't be optimal. The short form may then produce a covariance matrix with negative eigenvalues.
[eqs.6 | normal | M&C §12.3.7.2, p. 467, Table 12.3]
Many implementations combine continuous and discrete time. The motion is given as a differential equation, and state and covariance are integrated between the measurements. The measurements arrive at discrete times and need not be regular. The textbooks call this the continuous-discrete extended Kalman filter.
[eqs.7 | key | M&C §12.3.7.2, p. 467, Table 12.3; NFBP §1.1.4, p. 7]
The estimate is transformed with the nonlinear functions f and h. The covariance and the gain use the Jacobian matrices F and H. Everything else remains as in the linear filter, with the Joseph form for the covariance.

## fly | 4 · Model of the flyby
[fly.1 | normal | -]
We now set up the model for the flyby. The coordinate system has its origin at the spacecraft and its axes are fixed in inertial space. The state has four components, the position of the asteroid in x and y, and the two components of its velocity relative to the spacecraft.
[fly.2 | normal | -]
At the beginning, the asteroid is one thousand eight hundred metres away. After five minutes it has reached the smallest distance of one thousand metres, and after ten minutes the distance is one thousand eight hundred metres again. The initial position is uncertain by one hundred metres and the velocity by half a metre per second in each axis.
[fly.3 | normal | -]
The motion is almost uniform. An asteroid with a diameter of one hundred metres has a very weak gravity, and at this distance its acceleration is below one micrometre per second squared. The relative acceleration of the two orbits around the Sun is even smaller. The motion model is therefore linear, and F is known from the previous module.
[fly.4 | normal | M&C §6.2.4, p. 258]
The remaining accelerations, for example the solar pressure on the solar arrays, are treated as white noise. The process noise is specified as a spectral density and converted into the matrix Q for one step. Noise that acts on the velocity also changes the position in the same step. The method was described in lecture five point three.
[fly.5 | normal | -]
The measurement model has two components. The distance is the length of the position vector. The direction is the angle between the x axis and the position vector, counted counter-clockwise. The range finder has a standard deviation of two metres. The direction from camera and star tracker has zero point one degrees, which is three metres at the initial distance.
[fly.6 | normal | NumPy arctan2]
The direction must be calculated with the function arctangent two. It uses both components separately and returns the angle in the correct quadrant between minus and plus one hundred and eighty degrees. The simple arctangent of a quotient can't distinguish opposite directions, and it fails if x is zero.
[fly.7 | normal | -]
The figure shows the result for one simulated flyby. After the first measurement, the uncertainty of the position decreases from one hundred to three metres per axis. The velocity isn't measured, and it is determined by the change of the position. At the end the standard deviations per axis are zero point seven metres and five millimetres per second.
[fly.8 | key | -]
The motion is linear in this example, the measurement is nonlinear. Distance and direction together determine the position in the plane, and a sequence of measurements determines the velocity. Use the arctangent with two arguments for every direction.

## jac | 5 · Jacobian matrix and its test
[jac.1 | normal | -]
For the update we need the matrix H with two rows and four columns. The first row contains the derivatives of the distance, the second row the derivatives of the direction. Two columns are zero, because neither measurement depends directly on the velocity. You derive the other elements on paper.
[jac.2 | normal | -]
There are three ways to obtain a Jacobian matrix. An analytical derivation is fast and exact, but errors in the sign occur easily. Automatic differentiation calculates the derivatives from the program code. And numerical differences need only the function itself. In flight software the analytical form is common, and the other methods are used to test it.
[jac.3 | normal | Vallado §10.4.1, p. 764, Eq. (10-17)]
The test uses central differences. One component of the state is increased by a small step and then decreased by the same step. The difference of the two function values is divided by twice the step. The result is one column of the Jacobian matrix. This is repeated for each component of the state.
[jac.4 | normal | Vallado §10.4.1, p. 764]
A one-sided difference needs fewer evaluations of the function, but it is less accurate. In our example with a step of ten metres, the one-sided difference has a relative error of three times ten to the minus three. The central difference reaches better than two times ten to the minus five.
[jac.5 | normal | -]
The size of the step is a compromise. If the step is large, the curvature causes an error. If it is very small, rounding errors dominate, because two almost equal numbers are subtracted. The figure shows both effects. For the central difference, the error decreases with the square of the step until rounding errors take over.
[jac.6 | normal | Vallado §10.4.1, p. 763]
States with different units need different steps. A step of zero point zero zero one is small for a position in metres and large for a component of a quaternion. A practical test calculates the difference for several steps. If the analytical derivative is correct, the difference decreases as expected over a wide range. A wrong sign gives an error that doesn't change with the step.
[jac.7 | normal | -]
The test should use many random states and not only one convenient point. At special points, for example on an axis, wrong terms can be zero by chance. It belongs in the automatic tests of the software, because a filter with a wrong Jacobian matrix often still converges, only more slowly and with a wrong covariance.
[jac.8 | key | Vallado §10.4.1, p. 764, Eq. (10-17)]
Derive the Jacobian matrix analytically and test it with central differences. Use several steps, suitable units and many random states. The error must decrease with the square of the step until rounding errors dominate.

## ang | 6 · Innovation of an angle
[ang.1 | normal | NumPy arctan2]
Angles need special attention in a filter. The function arctangent two returns values between minus and plus one hundred and eighty degrees. At this limit the value jumps by a full turn, although the direction changes only slightly. During the flyby, the asteroid crosses exactly this limit after five minutes.
[ang.2 | normal | -]
Assume that the predicted direction is just below plus one hundred and eighty degrees and the measured direction just above minus one hundred and eighty degrees. The real difference is a small fraction of a degree. A simple subtraction gives almost minus three hundred and sixty degrees, and the filter interprets this as a gigantic error.
[ang.3 | normal | -]
This is the result in the simulation without a correction. In one step, the error of the position increases from half a metre to more than nine hundred metres. The next measurements make it worse, and the maximum is almost three kilometres. The calculated standard deviation remains below one metre during the whole time.
[ang.4 | normal | -]
The solution is a single additional operation. After the subtraction, the difference is reduced to the range between minus and plus one hundred and eighty degrees by adding or subtracting full turns. It must be applied to the innovation, not to the measurement or to the prediction. With this correction the filter crosses the limit without any effect.
[ang.5 | normal | -]
The fault is dangerous because it occurs irregularly. In two hundred simulated flybys without the correction, it appears in only about four of ten cases. In the others, prediction and measurement happened to be on the same side of the limit. A single successful test therefore proves nothing. The test case has to cross the limit in both directions.
[ang.6 | normal | NFBP §9.1, p. 93]
The NIS detects the fault immediately. Its value is more than ten million instead of two. With the gating from the previous module, the measurement would be rejected and the damage would be limited. But this only hides the programming error. The same rule applies to longitudes, right ascensions and all other periodic quantities.
[ang.7 | key | -]
Angles jump at the limit of their range. Reduce the difference between a measured and a predicted angle to plus or minus half a turn before the update. Test the filter with trajectories that cross the limit.

## err | 7 · Linearisation error
[err.1 | normal | NFBP §4.2.3, p. 37]
We now examine the neglected terms of the Taylor series. In the extended filter they have two effects. The expected value of the measurement is slightly wrong, so the update has a systematic error. And the additional scatter isn't contained in the covariance, so the filter considers itself more accurate than it is.
[err.2 | normal | Wang & Bao 2020, §II, p. 2]
The figure shows the second effect. The position is calculated from a distance with a small error and a direction with a large error. The possible positions lie on a curved arc and have no normal distribution. The linearised covariance describes a straight ellipse that touches this arc in the centre.
[err.3 | normal | -]
We test this with the NEES. The distance is one thousand eight hundred metres with a standard deviation of two metres. If the direction has a standard deviation of one degree, the average NEES is two point one, almost the expected value of two. For three degrees it is six point six, and for five degrees it is thirty-seven.
[err.4 | normal | -]
The decisive quantity is the distance between the arc and its tangent. It is approximately the square of the lateral uncertainty, divided by twice the distance. This estimate is easy to calculate for every sensor. If it is small compared with the noise of the precise measurement, the linearisation is acceptable.
[err.5 | normal | NFBP §4.2.3, pp. 37–38]
The flyby violates this condition at the beginning. The lateral uncertainty is one hundred metres, so the arc and the tangent differ by two point eight metres, and the range finder has a noise of only two metres. After the first update, the filter calculates two metres along the line of sight. The real error is five metres.
[err.6 | normal | NFBP §4.1, p. 34]
The filter is overconfident at the moment when it knows least. It gives too little weight to the following measurements and corrects the error only slowly. This combination of a large initial uncertainty and a precise sensor is the classical case in which extended filters diverge. It was also the problem during the development of the Shuttle navigation.
[err.7 | normal | -]
A more accurate sensor makes the problem worse. If the range finder had a standard deviation of half a metre, the average NEES after the first update would be about one hundred, with an expected value of four. A better sensor doesn't automatically give a better filter. The model and the initial uncertainty must match its accuracy.
[err.8 | key | NFBP §4.2.3–§4.3, pp. 37–38]
Neglected second-order terms cause a systematic error and a covariance that is too small. Compare the square of the lateral uncertainty divided by twice the distance with the measurement noise. Large initial uncertainty and precise sensors are the critical combination.

## ver | 8 · Verification and measures
[ver.1 | normal | Chen et al. 2023, §III.B, p. 7, Eqs. (12)–(14)]
The complete filter is verified with a Monte Carlo simulation. For two hundred flybys and four states, the average NEES has to be between three point six and four point four. The simulated value starts at thirteen and needs about five minutes to reach this range. From then on the filter is consistent.
[ver.2 | normal | NFBP §4.3.3, p. 39, Eq. (4.36)]
The first measure against the initial error is underweighting, which was mentioned in module five. A fraction of H P H transposed is added to the covariance of the innovation, as long as the position is uncertain. For the Space Shuttle the fraction was twenty percent, and it was used above an uncertainty of one thousand metres.
[ver.3 | normal | -]
In our example the same fraction is used above an uncertainty of ten metres. The average NEES after the first measurement decreases from thirteen to four point one, and it remains near four afterwards. The price is a slower start. After the first measurement, the calculated standard deviation is seventeen metres per axis instead of three.
[ver.4 | normal | M&C §12.3.5, p. 458]
The second measure is a repetition of the update. After the first update the estimate is better, so the measurement is linearised again at this new point and the update is calculated once more from the original prediction. It is the same principle as in nonlinear least squares. This version is called the iterated extended Kalman filter.
[ver.5 | normal | -]
With three iterations, the average NEES after the first measurement is four, and the accuracy is better than with underweighting. The calculated standard deviation of three metres per axis is now correct. The iteration is useful for nonlinear measurements. It doesn't help if the prediction is the nonlinear part, because the error is then already contained in the prediction.
[ver.6 | normal | -]
Other measures don't need a new algorithm. The filter can be initialised with a position that is calculated directly from the first measurements. The accurate sensor can be switched on later. Or the state can be described in coordinates in which the measurement is linear. Lecture five of this module presents a filter without Jacobian matrices.
[ver.7 | normal | NFBP §1.1.4, p. 5, Eq. (1.36), and Editor's Preface, p. v]
In flight, the innovations are monitored as described for the linear filter. Their calculated covariance is only approximately valid, so small deviations are normal. With careful analysis and testing the method is very reliable. According to NASA, no failure of a mission was ever attributed to an extended Kalman filter.
[ver.8 | key | NFBP §4.3.3, p. 39; Chen et al. 2023, §III.B, p. 7]
Verify the filter with the average NEES, starting with the largest initial uncertainty. Underweighting and iterated updates reduce the effect of nonlinear measurements. A good initial estimate avoids the problem.

## recap | Summary
[recap.1 | normal | M&C §12.3.7.2, p. 467, Table 12.3]
The extended Kalman filter uses the nonlinear functions for the estimate and their Jacobian matrices for the covariance and the gain. The linearisation point is the current estimate. The covariance therefore depends on the measurements, and convergence isn't guaranteed.
[recap.2 | normal | Vallado §10.4.1, p. 764, Eq. (10-17); NFBP §4.2.3, pp. 37–38]
Three points need special attention in an implementation. Jacobian matrices are tested with central differences. Differences between angles are reduced to half a turn. And the linearisation error is compared with the noise of the sensor, especially at the start of the filter.
[recap.3 | normal | -]
In the lesson you build an extended filter that tracks an object with distance and direction. You derive the Jacobian matrix and the process noise on paper, test the derivatives numerically, and check the finished filter with the NEES over many runs.
[recap.4 | normal | -]
The next lecture turns to the sensors of attitude determination. It describes the measurement models of Sun sensors, magnetometers, star trackers and gyros, their typical errors, and the method that determines the noise parameters of a gyro from a long recording. These models are the input for all attitude filters of this module.
