# m06.L5 Unscented Kalman filter

## open | Introduction
[open.1 | normal | Vedvik and Karlgaard 2024, §1, p. 3]
This lecture covers the unscented Kalman filter. Like the extended filter, it estimates the state of a nonlinear system with a mean and a covariance. But it doesn't linearise the functions. Instead, it evaluates them at a small number of selected points and calculates the mean and the covariance from the results.
[open.2 | normal | -]
In the last lectures, the linearisation caused problems at the start. In the flyby of the asteroid, the extended filter was overconfident for almost five minutes. In the attitude filter, more than a quarter of the runs hadn't converged after ten minutes, if the initial error was thirty degrees per axis. In both cases, the uncertainty was large compared with the range in which the linear model is valid.
[open.3 | normal | Vedvik and Karlgaard 2024, §1, pp. 3–4]
Filters of this type have been used since the late nineties, for example for orbit determination, attitude estimation, relative navigation, and the reconstruction of trajectories after a flight. We use the two known examples again, the flyby with distance and direction, and the attitude of the satellite after its restart.
[open.4 | normal | - | pause]
We assume the extended Kalman filter, the consistency test, and the multiplicative attitude error. Two things are your own work and aren't given here. You write the weighted sums of the transform as formulas, and you derive the variance that the method gives for the square of a random variable.
[open.5 | normal | - | pause]
The lecture has eight sections. The first explains the basic idea. Then follow the sigma points, their weights, and the unscented transform. Section five treats its accuracy, section six the equations of the filter. The last two sections compare it with the extended filter and discuss the implementation and the limits.
[open.6 | key | -]
After this lecture you can construct sigma points, select the parameters, transform a mean and a covariance through a nonlinear function, state when the result is exact, write the equations of the filter, and decide whether it has an advantage for your application.

## idea | 1 · Approximating the distribution
[idea.1 | normal | M&C §12.3.7.2, p. 467]
The extended filter keeps the distribution and approximates the function. At the estimate, the function is replaced by its tangent. The quality of this approximation depends on the curvature over the range of the uncertainty. If the estimate is far from the true state, the tangent is taken at the wrong place and has the wrong slope.
[idea.2 | normal | Markley et al. 2005, §VI, p. 17]
The unscented filter exchanges the roles. With a fixed number of parameters, it should be easier to approximate a normal distribution than an arbitrary nonlinear function. A normal distribution is completely described by its mean and its covariance. For four states these are fourteen numbers, no matter how complicated the function is.
[idea.3 | normal | Markley et al. 2005, §VI, pp. 17–18]
The distribution is therefore represented by a few points that have the same mean and the same covariance. Each point is transformed with the exact nonlinear function. The mean and the covariance of the transformed points are the result. The function itself isn't changed or simplified.
[idea.4 | normal | -]
We compare this with random numbers. A target is one thousand eight hundred metres away, with an uncertainty of one hundred metres on each axis. The mean of the distance is two point seven eight metres larger than one thousand eight hundred. Random samples need one million points to determine it to a tenth of a metre. Five selected points give two point seven seven metres.
[idea.5 | normal | Markley et al. 2005, §I, p. 2]
No derivatives are necessary. The function can be a table of an atmosphere model, an existing simulation program or a branch in the software. It only has to deliver a value for each point. The function doesn't even have to be differentiable. This removes the derivation and the test of the Jacobian matrices.
[idea.6 | normal | -]
The assumption of the Kalman filter remains, however. The filter still works only with a mean and a covariance, and the correction is still linear in the innovation. The method improves the calculation of these two quantities. It doesn't turn the Kalman filter into an exact solution of the nonlinear problem.
[idea.7 | key | Markley et al. 2005, §VI, p. 17]
The extended filter approximates the function, the unscented filter approximates the distribution. Selected points represent the mean and the covariance, and they are transformed with the exact function. Derivatives aren't necessary.

## points | 2 · Sigma points
[points.1 | normal | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (4)]
The points are called sigma points. For n states, there are two n plus one of them, one at the mean and two for every dimension. The flyby with four states needs nine points, the attitude filter with six states needs thirteen. A navigation filter with fifteen states needs thirty-one.
[points.2 | normal | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (4)]
For a single variable, the two outer points lie symmetrically around the mean. Their distance is the standard deviation times a factor. The factor is the square root of n plus lambda, and lambda is a parameter that we will discuss in the next section. A larger factor moves the points outwards.
[points.3 | normal | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (4); Luo et al. 2010, §3.1, p. 6, Eq. (3)]
For several variables, the standard deviation is replaced by a square root of the covariance matrix. We need a matrix L whose product with its own transpose gives the scaled covariance. Every column of L is added to the mean once and subtracted once. This gives two points per column.
[points.4 | normal | Vedvik and Karlgaard 2024, §2.1, p. 5]
The square root of a matrix isn't unique. Usually the Cholesky factor is selected, because it is a triangular matrix and quick to calculate. Another possibility uses the eigenvectors. The figure shows both for the same covariance. The points are different, but both sets have the same mean and the same covariance.
[points.5 | normal | -]
After a nonlinear function, the two sets give slightly different results. The order of the states also has an influence on the Cholesky factor. If you compare your program with a reference, both must use the same square root. In our course, this is the lower Cholesky factor.
[points.6 | normal | -]
The distance of the points grows with the number of states, if the scaling is one. For fifteen states, the points are almost four standard deviations away from the mean. There, the function may behave quite differently from the vicinity of the estimate. This is the reason for a parameter that controls the distance.
[points.7 | normal | -]
The Cholesky factor exists only if the covariance is positive definite. If rounding errors violate this condition, the calculation stops with an error. This is a useful warning, but flight software must react to it. Typical measures are a symmetric matrix after each step, and filters that propagate the square root directly.
[points.8 | key | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (4)]
The mean and two points for each state represent the distribution. The offsets are the columns of a square root of the scaled covariance, usually the lower Cholesky factor. The calculation requires a positive definite covariance.

## weights | 3 · Weights and parameters
[weights.1 | normal | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (7)]
Each point has a weight for the mean and a weight for the covariance. All outer points have the same weight, one divided by two times n plus lambda. The centre has the weight lambda divided by n plus lambda for the mean. For the covariance, a correction with the parameters alpha and beta is added.
[weights.2 | normal | Luo et al. 2010, §3.1, p. 6, Eq. (5)]
The weights are chosen such that the points reproduce the distribution. The weights for the mean have the sum one. The weighted mean of the points is the original mean, and their weighted covariance is the original covariance. This is valid for every choice of the parameters, and it is the first test of a program.
[weights.3 | normal | Vedvik and Karlgaard 2024, §2.1, pp. 5–6 and Table 1]
Lambda is calculated from two parameters. It is alpha squared times the sum of n and kappa, minus n. Alpha determines the distance of the points from the mean. Kappa is a second scaling parameter. The common settings in the report of Vedvik and Karlgaard all use a kappa of zero.
[weights.4 | normal | Vedvik and Karlgaard 2024, §2.1, p. 6, Table 1]
One of these settings uses an alpha of one thousandth. The points then lie very close to the mean, and the method behaves like a numerical differentiation. The centre has a weight of about minus one million, and the outer points have large positive weights. The sum is still one, but it is a difference between very large numbers.
[weights.5 | normal | -]
This has consequences for the arithmetic. We calculate the expected distance of the asteroid with single precision numbers. The correct value is one thousand eight hundred and six metres. The program gives one thousand eight hundred and twenty-four. With double precision, the error is less than a millionth of a metre. On a processor with single precision, alpha must be larger.
[weights.6 | normal | Vedvik and Karlgaard 2024, §2.1, p. 6]
A negative weight of the centre has a second disadvantage. The covariance is a weighted sum of squares, and with a negative weight, rounding errors can give a matrix that isn't positive definite. The next Cholesky factor then doesn't exist. The report describes a modified form that calculates the covariance around the central point.
[weights.7 | normal | Vedvik and Karlgaard 2024, §2.1, p. 5, Eq. (7); Luo et al. 2010, §3.1, p. 7]
Beta appears only in the covariance weight of the centre. It allows the use of additional knowledge about the distribution. For a normal distribution, a beta of two is suggested. In your derivation you calculate the variance of a squared variable, and you find out how it depends on alpha, beta and kappa.
[weights.8 | normal | -]
The parameters influence the result of the flyby. With a beta of two and a kappa of zero, we calculate the average NEES after the first measurement, with an expected value of four. It is three and a half for an alpha of one, four point nine for one half, and seven point eight for one thousandth. The choice therefore belongs in the documentation and in the tests.
[weights.9 | key | Vedvik and Karlgaard 2024, §2.1, pp. 5–6, Eq. (7) and Table 1]
Mean and covariance of the points are correct for all parameters. Alpha controls the distance, beta contains knowledge about the distribution, and kappa is usually zero. A very small alpha gives large weights of opposite sign, and this requires double precision.

## trans | 4 · Unscented transform
[trans.1 | normal | Vedvik and Karlgaard 2024, §2.1, p. 6, Eqs. (8)–(9)]
The complete transform has three steps. First, the sigma points are calculated from the mean and the covariance. Second, the function is evaluated at each point. Third, the results are combined with the weights. The function can change the dimension, for example from four states to two measured quantities.
[trans.2 | normal | Vedvik and Karlgaard 2024, §2.1, p. 6, Eq. (9)]
The new mean is the weighted sum of the transformed points. For the new covariance, the deviation of each point from this mean is multiplied by its own transpose, and the products are added with the covariance weights. You write these sums as formulas yourself. In the program, both are matrix products without a loop.
[trans.3 | normal | Vedvik and Karlgaard 2024, §2.1, p. 6, Eqs. (9)–(10)]
A third quantity is the cross covariance between the input and the output. It has one row per state and one column per output. In the extended filter, this role is played by the product of the covariance and the transposed Jacobian matrix. The cross covariance therefore contains the average slope of the function over the range of the points.
[trans.4 | normal | -]
We apply the transform to the example of lecture six point one. The position is calculated from a distance with an error of two metres and a direction with an error of five degrees. The distance is one thousand eight hundred metres. The figure shows two thousand possible positions. They lie on a curved arc.
[trans.5 | normal | -]
The extended filter places the mean at the end of the measured line. The true mean lies six point eight metres closer to the sensor, because all lateral deviations on the arc go in this direction. The unscented transform with five points finds it with an error of less than one centimetre.
[trans.6 | normal | -]
The difference is even more distinct for the covariance. Along the line of sight, the linear model gives a standard deviation of two metres, but the real value is ten metres. The unscented transform with an alpha of one gives twelve metres. This is a little too large, but it is on the safe side.
[trans.7 | normal | -]
In lecture six point one, the linearisation gave an average NEES of thirty-seven for this case, with an expected value of two. The unscented transform gives one point seven. The ellipse now contains the arc, although it can't describe its curved shape.
[trans.8 | key | Vedvik and Karlgaard 2024, §2.1, p. 6, Eqs. (8)–(9)]
The unscented transform calculates points, evaluates the function and forms weighted sums. It supplies the mean, the covariance and the cross covariance. In the example, it removes the systematic error of the linearisation and gives a realistic uncertainty.

## exact | 5 · Accuracy of the transform
[exact.1 | normal | Luo et al. 2010, §3.1, p. 6, Eq. (5)]
For a linear function, the result is exact. The points have the correct mean and covariance, and a linear function preserves this property. The mean, the covariance and the cross covariance are all correct, for every choice of the parameters. In this case, the method agrees with the linear Kalman filter up to rounding errors.
[exact.2 | normal | Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10)]
For a nonlinear function, we compare the Taylor series of the mean. The first term is the function at the mean. The second one contains the second derivatives and the covariance. The unscented transform reproduces both terms. The extended filter contains only the first one.
[exact.3 | normal | -]
For the distance to a target, the second term can be calculated by hand. It is the lateral variance divided by twice the distance, here two point seven eight metres. This is the systematic error of the extended filter. The terms of higher order contribute only two millimetres in this case.
[exact.4 | normal | Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10)]
A quadratic function has no terms above the second order. The mean from the unscented transform is therefore exact, for all parameters. This gives a second test for the program, with a random matrix, a random mean and a random covariance. The exact value contains the trace of the matrix times the covariance.
[exact.5 | normal | Ebeigbe et al. 2021, §II.A–B, pp. 3–4]
In general, the terms of higher order are wrong. The points are symmetric, so all odd moments are zero. For a skewed distribution, this is incorrect. The covariance is also accurate only up to the second order. Its error depends on the parameters, and your derivation shows this for the simplest case.
[exact.6 | normal | -]
The transform describes the mean and the covariance after the function, but not the shape. The positions on the arc still don't have a normal distribution. If the next step of the filter assumes one, this is again an approximation. Several strongly nonlinear steps without a measurement therefore remain a problem.
[exact.7 | normal | -]
A program should be tested in three stages. A linear function with random numbers tests the points and the weights. A quadratic function tests the mean. Finally, the real function is compared with a simulation of many random samples. Do this with the largest covariance that occurs in the application.
[exact.8 | key | Luo et al. 2010, §3.1, p. 6, Eq. (5); Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10)]
The transform is exact for linear functions. The mean is correct up to the second order, and thus exact for quadratic functions. Errors of higher order remain, and the shape of the distribution isn't transferred.

## filter | 6 · Equations of the filter
[filter.1 | normal | Luo et al. 2010, §3.2.1, p. 9, Eq. (11)]
The filter uses the transform twice per cycle. In the prediction, the sigma points of the last estimate are propagated with the function f. For an orbit, each point is integrated numerically to the next measurement time. The weighted mean is the predicted state, and the process noise Q is added to the covariance.
[filter.2 | normal | -]
If the motion model is linear, as in the flyby, the normal prediction of the Kalman filter is already exact. The transform would give the same result with more effort. The two steps are independent, so a filter can combine a linear prediction with an unscented update. This is also the variant in the lesson.
[filter.3 | normal | Vedvik and Karlgaard 2024, §2.1, p. 6, Eqs. (8)–(9)]
For the update, new sigma points are calculated from the predicted mean and covariance. This is necessary because the old points don't contain the process noise. The points are transformed with the measurement function h. The result is the expected measurement, its covariance and the cross covariance with the state.
[filter.4 | normal | Markley et al. 2005, §VI, pp. 17–18, Eq. (88)]
The covariance of the innovation is the covariance of the expected measurement plus the measurement noise R. The gain is the cross covariance times the inverse of the innovation covariance. The state is corrected with the gain times the innovation, as in every Kalman filter.
[filter.5 | normal | Markley et al. 2005, §VI, p. 17, Eq. (88)]
The covariance after the update is the predicted covariance minus K S K transposed. The Joseph form isn't used here, because there is no Jacobian matrix. The subtraction can lead to rounding errors. The result should therefore be made symmetric, and its eigenvalues should be monitored during the tests.
[filter.6 | normal | -]
The structure is the same as in the extended filter. The products with the Jacobian matrix are replaced by weighted sums over the points. For a linear measurement, all equations give the result of the linear Kalman filter. Test this first, because it detects most errors in the weights and in the order of the dimensions.
[filter.7 | normal | Vedvik and Karlgaard 2024, §2.1, p. 6, Eq. (10)]
As in the extended filter, the update can be repeated at the improved estimate. The report uses this iterated form for the reconstruction of trajectories, together with a smoother. The gain is recalculated with new points in each iteration, until the change of the state falls below a limit.
[filter.8 | key | Markley et al. 2005, §VI, pp. 17–18, Eq. (88); Luo et al. 2010, §3.2.1, p. 9, Eq. (11)]
Propagate the points and add Q. Calculate new points, transform them with h and add R. The gain is the cross covariance times the inverse of S. Prediction and update can use different methods, and for linear models the result is that of the linear Kalman filter.

## comp | 7 · Comparison with the extended filter
[comp.1 | normal | -]
We repeat the two hundred flybys of lecture six point one with the same random numbers. The motion is linear, only the update changes. After the first measurement, the average NEES of the extended filter is thirteen, with an expected value of four. The unscented filter has three and a half.
[comp.2 | normal | -]
The figure shows the complete flyby. The extended filter needs almost five minutes until its covariance is correct. The unscented filter remains between three and a half and four point two during the whole time. After six minutes there is no difference, because the uncertainty is then small and both approximations are good.
[comp.3 | normal | -]
A more accurate range finder makes the difference larger. With a noise of half a metre instead of two, the extended filter starts with a NEES of more than ninety. The unscented filter stays at three and a half. The method therefore tolerates the critical combination of a large initial uncertainty and a precise sensor.
[comp.4 | normal | -]
But consistent isn't the same as accurate. After the first measurement, both filters have a total position error of about eight metres. The unscented filter knows this, the extended filter assumes less than four. The iterated extended filter of lecture six point one really reaches four metres, because it uses the measurement twice more at the improved estimate.
[comp.5 | normal | Markley et al. 2005, §VI, pp. 18–19, Eqs. (94)–(96)]
For the attitude, the state must be the three-component error of the last lecture. Crassidis and Markley published such a filter under the name unscented quaternion estimator. The sigma points are small rotations. They are multiplied into the estimated quaternion and propagated with the gyro. After the update, the error is reset to zero.
[comp.6 | normal | -]
We test this with the satellite of the last lecture, with Sun sensor, magnetometer and gyro. The initial error is thirty degrees per axis. After ten minutes, twenty-eight percent of the runs with the extended filter had an error above one degree. With the unscented filter, two percent remain.
[comp.7 | normal | Markley et al. 2005, §VI, p. 19]
The literature shows the same behaviour. The survey of Markley, Crassidis and Cheng describes a case with initial errors of up to one hundred and sixty degrees, a magnetometer and a gyro. The extended filter needed almost eight hours to fall below a tenth of a degree, the unscented one less than thirty minutes. With good initial values, both agreed to one microradian.
[comp.8 | normal | Markley et al. 2005, §XII, p. 27]
The advantage is therefore limited to the phase with large uncertainty. In normal operation, the two filters give the same result. According to this survey, the multiplicative extended filter remains the method of choice for the great majority of attitude applications.
[comp.9 | key | Markley et al. 2005, §VI, p. 19]
The unscented filter remains consistent with a large initial uncertainty and converges more often. With small errors, there is no difference. Consistency doesn't mean a smaller error, so compare both quantities in your simulation.

## impl | 8 · Implementation and limits
[impl.1 | normal | -]
The effort is determined by the number of function calls. With fifteen states, each prediction needs thirty-one integrations of the orbit, and each update needs thirty-one evaluations of the measurement function. The Cholesky factor is small in comparison. If the function is expensive, for example with a detailed gravity field, this decides about the feasibility on board.
[impl.2 | normal | -]
Angles need special attention again. Assume that the asteroid crosses the limit of one hundred and eighty degrees. Some points then have a direction of almost plus one hundred and eighty degrees, others of almost minus one hundred and eighty. The weighted sum gives a mean of one hundred and thirty-five degrees and a standard deviation of more than one hundred degrees.
[impl.3 | normal | -]
The filter then ignores the measurement, because it expects a huge uncertainty. The solution uses the direction of the central point as a reference. All other directions are expressed as differences from it, reduced to half a turn, and then averaged. The innovation must be reduced in the same way.
[impl.4 | normal | Markley et al. 2005, §I, p. 2; Markley et al. 2005, §VI, p. 18]
Quaternions can't be averaged directly either. The mean of two unit quaternions whose attitudes differ by sixty degrees has a length of only zero point nine six six. The filter should therefore calculate with error vectors, and use the quaternion only as the reference. The same applies to every state that is subject to a constraint.
[impl.5 | normal | -]
Some points can lie outside the valid range of a model. A mass can become negative, an altitude can be below the surface, or a friction coefficient can have the wrong sign. The function must handle such inputs, or the distance of the points must be reduced. An exception in one of the points must not stop the flight software.
[impl.6 | normal | Markley et al. 2005, §I, p. 2]
The filter still describes the state with a single mean and a covariance. If a distribution has two separate peaks, for example two possible attitudes after the measurement of a single direction, the mean lies between them and is wrong. Particle filters represent such distributions with many weighted random samples. They need much more computing time.
[impl.7 | normal | -]
Wrong noise parameters aren't corrected by the method. A bias that isn't in the state, a wrong time stamp or a mounting error have the same effect as in the extended filter. The normalised innovations must therefore be monitored in the same way, and the gating of wrong measurements remains necessary.
[impl.8 | key | Markley et al. 2005, §I, p. 2]
Calculate the effort from the number of function calls. Average angles relative to a reference and attitudes as error vectors. The distribution must have a single peak, and wrong models or noise parameters remain wrong.

## recap | Summary
[recap.1 | normal | Vedvik and Karlgaard 2024, §2.1, pp. 5–6, Eqs. (4), (7)]
The unscented transform replaces the Jacobian matrices. Two n plus one sigma points represent the mean and the covariance, and they pass through the exact function. Alpha controls their distance, and a very small value requires double precision.
[recap.2 | normal | Luo et al. 2010, §3.1, p. 6, Eq. (5); Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10)]
The result is exact for linear functions, and the mean is exact for quadratic ones. The filter keeps the structure of prediction and update. The cross covariance takes the place of the product with the Jacobian matrix.
[recap.3 | normal | Markley et al. 2005, §VI, p. 19]
The advantage appears with large uncertainties and precise sensors, especially at the start. With small errors, the extended filter gives the same result with less effort. Angles and quaternions need a reference for the average.
[recap.4 | key | -]
In the lesson, you program the points, the transform and the update, and you compare both filters. This completes module six. Module seven uses the estimated state to control the vehicle, and it begins with linear systems, their stability and their transfer functions.
