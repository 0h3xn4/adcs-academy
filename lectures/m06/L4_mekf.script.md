# m06.L4 Multiplicative EKF for attitude

## open | Introduction
[open.1 | normal | M&C §6.1.3, p. 239]
This lecture covers the multiplicative extended Kalman filter. It combines a gyro with absolute attitude sensors, and it estimates the attitude and the bias of the gyro at the same time. The filter was first applied in nineteen sixty-nine, and it has been used in a great number of space missions since then.
[open.2 | normal | -]
Each of the two sources is insufficient alone. The integral of the gyro is smooth, but its bias makes the error grow without limit. The static solution of the last lecture doesn't drift, but it is noisy, and it needs two directions at every moment. A filter uses the gyro for the short term and the other sensors for the long term.
[open.3 | normal | -]
We continue with the satellite after its restart. The static solution has a total error of two point four degrees. The micromechanical gyro has an unknown bias with a standard deviation of one tenth of a degree per second. For ten minutes only the Sun sensor and the magnetometer are available, then the star tracker starts.
[open.4 | normal | - | pause]
We assume the extended Kalman filter, the gyro model and the quaternion product. Two results are your derivations on paper, the process noise of the attitude over one step, and the derivative of a measured direction with respect to the attitude error. These formulas aren't given here.
[open.5 | normal | - | pause]
The lecture has eight sections. The first explains why the quaternion isn't a suitable error state, and the second introduces the multiplicative error. Then follow the propagation with the gyro, the propagation of the covariance, the measurement update and the reset. The last two sections treat the behaviour in the example and the monitoring in operation.
[open.6 | key | -]
After this lecture you can define the error state of an attitude filter, propagate it with gyro data, update it with vector sensors and a star tracker, apply the reset correctly, predict the accuracy, and check whether the filter is consistent.

## state | 1 · Choice of the state
[state.1 | normal | M&C §6.1.2, p. 237, Eq. (6.1)]
The obvious state vector contains the four components of the quaternion and the three components of the bias. In the update, a Kalman filter adds a correction to the state. The correction is the gain times the innovation. This addition is the origin of the problem, because attitudes don't form a vector space.
[state.2 | normal | M&C §6.1.2, pp. 237–238, Eq. (6.9)]
A quaternion must have the length one, and the sum generally violates this condition. A correction of length one tenth, perpendicular to the quaternion, gives a length of one point zero zero five. The result can be normalised afterwards. According to Markley and Crassidis, this is consistent with the filter if the correction is perpendicular to the quaternion, but otherwise difficult to justify.
[state.3 | normal | M&C §6.1.2, p. 237, Eqs. (6.2)–(6.5)]
There is also a contradiction in the statistics. The Kalman filter is based on an estimate without bias, so the mean of the estimated quaternions should be the true one. The mean squared length is then one plus the trace of the covariance. An unbiased estimate therefore can't have the length one, except when it has no error.
[state.4 | normal | M&C §6.1.2, p. 238, Eq. (6.8)]
The covariance has a problem too. The quaternion has four components but only three degrees of freedom, so it hardly scatters in the direction of its own length. For an attitude error of one degree per axis, the largest standard deviation is ninety-four times the smallest. For a tenth of a degree, the ratio is more than nine hundred.
[state.5 | normal | M&C §6.1.2, p. 238, footnote 2]
The matrix isn't exactly singular, but it becomes ill conditioned as the estimate improves. The covariance contains the squares of these values. For single precision numbers, the ratio of the variances exceeds the resolution when the attitude error falls below about zero point zero three degrees. A filter with a star tracker works far below this value.
[state.6 | normal | M&C §6.1.2, pp. 238–239]
The textbook lists four methods to rescue the additive form. The quaternion is normalised after each update, or the constraint is included in the update, or the attitude matrix is defined so that the length doesn't matter, or the length is simply not enforced. None of them is completely satisfactory.
[state.7 | key | M&C §6.1.2, pp. 237–238, Eqs. (6.5), (6.8)]
An additive correction violates the unit length of the quaternion, and the covariance of the four components is ill conditioned for small errors. The state of the filter must have as many components as the attitude has degrees of freedom, and that is three.

## mult | 2 · Multiplicative error
[mult.1 | normal | M&C §6.1.3, p. 239, Eq. (6.11)]
The solution separates the attitude into two parts. The estimate is a complete quaternion that can describe every attitude. The deviation from it is a second quaternion for a small rotation. The true quaternion is the product of the error quaternion and the estimate. A product of two unit quaternions always has the length one.
[mult.2 | normal | M&C §6.2.1.1, p. 241, Eq. (6.16)]
A small rotation needs only three numbers, the error vector delta theta. Its components are the rotation angles about the three axes. To first order, the vector part of the error quaternion is half of this vector, and the scalar part is one. This vector is estimated by the filter, and it isn't subject to any constraint.
[mult.3 | normal | M&C §6.1.3, p. 239]
The order of the product defines the axes of the error. With the error quaternion on the left side, the components refer to the body axes. This is the most common form. Some authors write the error on the right side, and then the components refer to the reference system. An interface that contains a covariance must state which definition is used.
[mult.4 | normal | M&C §6.1.3, pp. 239–240, Eq. (6.12); M&C §6.2.4, p. 257]
The error state consists of the attitude error and the bias error, together six components. The covariance is a six by six matrix. Its first three diagonal elements are the variances of the rotation angles about the body axes. They can be compared directly with a requirement for the pointing knowledge, without any conversion.
[mult.5 | normal | M&C §6.1.3, pp. 239–240]
Every description of the attitude with three parameters has a singularity somewhere. Here it does no harm. The three parameters describe only the small deviation from the estimate, and after each update this deviation is set to zero. The filter therefore always works close to zero, far away from the singularity.
[mult.6 | normal | M&C §6.2.1.1, p. 241]
Rotation vector, twice the vector part of the quaternion, or four times the modified Rodrigues parameters are equal to first order. The choice affects only large corrections. If a rotation vector of ten degrees is inserted into the first order formula and normalised, the resulting rotation is too small by zero point zero two five degrees.
[mult.7 | normal | M&C §6.1.3, p. 240, Eq. (6.13)]
The same separation can be written with attitude matrices. The true matrix is the matrix of the error times the estimated matrix. The quaternion is preferred in software for two reasons. It has four numbers instead of nine, and rounding errors are removed by a division by its length. For a matrix, the correction is more complicated.
[mult.8 | key | M&C §6.1.3, p. 239, Eqs. (6.11), (6.12)]
The quaternion carries the complete attitude, and a vector with three components describes the error. The true attitude is the error quaternion times the estimate, so the error refers to body axes. Together with the bias error, the state of the filter has six components.

## prop | 3 · Propagation with the gyro
[prop.1 | normal | M&C §6.2.1, p. 240]
The filter repeats three steps. The measurement update calculates the error state from the difference between measurement and prediction. The reset transfers the error state into the quaternion and the bias. The propagation moves the estimate to the time of the next measurement. We begin with the propagation, because it takes place most often.
[prop.2 | normal | M&C §6.2.1.4, pp. 245–246]
The propagation needs the angular velocity. It could come from a dynamic model with torques and inertia, but these are often less accurate than the gyro. The gyro therefore replaces the dynamic model. This also reduces the computing effort, because the angular velocity doesn't have to be a state of the filter.
[prop.3 | normal | M&C §6.2.4, p. 257, Table 6.3]
The estimated angular velocity is the measured one minus the estimated bias. The estimated bias itself remains constant during the propagation. In the example, the correction is essential. The satellite points to the Earth and rotates with zero point zero six degrees per second. The unknown bias is typically larger than this rate.
[prop.4 | normal | M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61)]
The quaternion is propagated with the exact solution for a constant angular velocity. It is evaluated for every gyro sample, for example ten times per second. The assumption of a constant rate applies only within one sample interval. The length of the quaternion is preserved, apart from rounding errors.
[prop.5 | normal | M&C §6.2.1.3, pp. 244–245, Eqs. (6.32)–(6.35)]
Now we need the behaviour of the error. We differentiate the product and use the kinematic equation for the true and for the estimated quaternion. Products of two small quantities are neglected. The result is a linear equation. The derivative of the attitude error is minus the cross product of the angular velocity and the error, plus the error of the angular velocity.
[prop.6 | normal | M&C §6.2.4, p. 258, Eq. (6.82)]
The gyro model gives the error of the angular velocity. It is minus the bias error minus the white noise eta v. The equation therefore has three terms. The first one describes the rotation of the body axes, in which the error is expressed. The second is the drift by the wrong bias, and the third is the noise.
[prop.7 | normal | M&C §6.2.1.3, p. 245, Eq. (6.36)]
The expected values of noise and bias error are zero. If the estimated error is zero at the beginning, it remains zero during the propagation. The error state therefore needs no propagation in the program. Only its covariance changes with time, and it is the subject of the next section.
[prop.8 | key | M&C §6.2.1.3, p. 245, Eq. (6.35); M&C §6.2.4, p. 257, Table 6.3]
The gyro replaces the dynamic model. The quaternion is propagated with the measured rate minus the estimated bias, and the bias remains constant. The error follows a linear equation with the rotation of the body axes, the bias error and the gyro noise.

## cov | 4 · Propagation of the covariance
[cov.1 | normal | M&C §12.3.7.1, p. 466, Eq. (12.131)]
The covariance is propagated in the same way as in every Kalman filter. The transition matrix Phi is applied from both sides, and the process noise Q is added. Both matrices follow from the linear equation of the error. They depend on the estimated angular velocity, on the time step and on the two noise densities of the gyro.
[cov.2 | normal | M&C §6.2.4, p. 258, Eqs. (6.83); M&C §6.2.2, p. 251, Eq. (6.59)]
For a constant angular velocity, the transition matrix is known in closed form. Its attitude part is a rotation matrix. Often a first order approximation in the time step is sufficient. At half a degree per second and a step of one second, the neglected part is less than one ten-thousandth. For faster rotations or longer steps, the closed form should be used.
[cov.3 | normal | M&C §6.2.4, p. 258, Eqs. (6.82), (6.84)]
The process noise is calculated from the two densities of lecture six point two. The white noise sigma v acts on the attitude, and sigma u acts on the bias. During the step, the random change of the bias also reaches the attitude through the integration. The exact expression for one axis is your derivation.
[cov.4 | normal | M&C §6.2.4, p. 258, Eq. (6.83c)]
The most important effect is the correlation. A bias error causes an attitude error that grows with time, so the two errors aren't independent after the propagation. The picture shows five hundred possible errors, at the beginning and after thirty seconds. The cloud is sheared, and the attitude error now contains information about the bias.
[cov.5 | normal | -]
This is the reason why the filter can estimate the bias. No sensor measures it. But if the star tracker repeatedly finds a deviation in the same direction, the correlation assigns a part of it to the bias. If the program neglects the coupling block of the transition matrix, the bias estimate never changes.
[cov.6 | normal | M&C §6.3, p. 265, Eqs. (6.105)–(6.106)]
The quaternion must be propagated with every gyro sample, but the covariance can be propagated less often. For a constant angular velocity, ten steps of a tenth of a second give the same matrix as one step of one second, if the process noise is calculated for the complete interval. This saves computing time on a small processor.
[cov.7 | key | M&C §6.2.4, p. 258, Eqs. (6.82)–(6.84)]
The covariance is propagated with the transition matrix and the process noise, and both follow from the error equation. The propagation creates a correlation between attitude error and bias error. Only through this correlation can the filter estimate the bias.

## meas | 5 · Measurement update
[meas.1 | normal | M&C §6.2.2, p. 249, Eqs. (6.51)–(6.53)]
Two kinds of attitude sensors are used, those that measure a direction and those that measure the complete attitude. For a direction, the estimated attitude matrix transforms the reference vector into body axes. The innovation is the measured minus the predicted direction. The sensitivity matrix is the derivative of this difference with respect to the error state, and its attitude part is your second derivation.
[meas.2 | normal | M&C §6.2.2, p. 249, Eq. (6.53)]
A direction doesn't depend on the gyro bias, so the bias part of the sensitivity matrix is zero. This doesn't mean that the bias isn't corrected. The gain contains the complete covariance, including the correlation. A measured attitude deviation therefore corrects both parts of the state.
[meas.3 | normal | M&C §6.2.3, pp. 254–256, Eqs. (6.65), (6.81)]
The error of a unit vector is perpendicular to the vector, so its exact covariance is singular, and the matrix in the gain can't be inverted. Shuster showed a simple solution. If the covariance is replaced by sigma squared times the identity matrix, the filter gives the same result as with the two perpendicular components alone, to a very good approximation.
[meas.4 | normal | M&C §6.2.1.1, p. 242, Eqs. (6.21)–(6.22)]
A star tracker supplies a quaternion. The measured quaternion times the inverse of the estimated one gives a small rotation. Twice its vector part divided by its scalar part is the innovation, and it directly contains the three error angles. The division also removes the ambiguity of the sign, because a quaternion and its negative describe the same attitude.
[meas.5 | normal | -]
The covariance of the star tracker belongs to its own axes. In the example, it has seven tenths of an arcsecond perpendicular to the boresight and eight arcseconds around it. If the boresight isn't parallel to a body axis, the matrix must be rotated with the mounting matrix. Otherwise the filter trusts the wrong axis.
[meas.6 | normal | M&C §6.2.1.2, p. 243, Eq. (6.24)]
The gain is calculated as in every Kalman filter, from the covariance, the sensitivity matrix and the measurement noise. Because the error state is zero before the update, the new error state is simply the gain times the innovation. The covariance is updated in the Joseph form of lecture six point one.
[meas.7 | normal | M&C §6.2.5, p. 260]
Several directions at the same time can be processed one after the other, if their errors are independent. For ten stars, the common update needs the inverse of a thirty by thirty matrix. The sequential update needs ten inverses of three by three matrices. In flight software this is an important difference.
[meas.8 | key | M&C §6.2.1.2, p. 243, Eq. (6.24); M&C §6.2.3, p. 256]
The innovation is the measured minus the predicted direction, or the small rotation between two quaternions. The error state is the gain times the innovation. The bias part of the sensitivity matrix is zero, and the correction of the bias comes from the correlation alone.

## reset | 6 · Reset of the error state
[reset.1 | normal | M&C §6.2.1.2, pp. 242–243, Eq. (6.23)]
After the update, the information is distributed over two places. The quaternion and the bias still have their old values, and the error state contains the correction. The reset moves the correction into the quaternion and into the bias, and sets the error state to zero. The estimate as a whole doesn't change.
[reset.2 | normal | M&C §6.2.1.2, pp. 243–244, Eqs. (6.26)–(6.28)]
For the attitude, half of the error vector and the number one form a quaternion. It is multiplied by the old estimate, and the product is normalised. This is not an improvised repair. The result is exactly the rotation described by a vector of Rodrigues parameters, so the length is correct after every update.
[reset.3 | normal | M&C §6.2.1.2, p. 243, Eq. (6.25)]
For the bias, the correction is simply added, because the bias is an ordinary vector. In many programs this happens together with the update, and only the quaternion has a separate reset. After that, the error state is zero again, and the first order formulas are valid for the next step.
[reset.4 | normal | M&C §6.1.3, p. 239]
The definition of the error appears in four places of the program, in the propagation of the covariance, in the sensitivity matrix, in the innovation of the star tracker and in the reset. All four must use the same order and the same signs. If you combine equations from two publications, check first whether both define the error in the same way.
[reset.5 | normal | -]
A simple test checks this consistency. Start the filter with a known error of one degree about one body axis, and give it perfect measurements. The error must disappear after a few updates. Repeat the test for each of the three axes, for a rotated attitude, and while the vehicle is turning.
[reset.6 | normal | M&C §6.2.1.2, p. 243 and footnote 4]
The covariance isn't changed by the reset. The textbook argues that the mean correction is zero, so the mean rotation of the axes is also zero. A footnote adds that not everyone agrees. For small corrections, the difference is negligible. After a large correction, for example at the start, the covariance is only an approximation in any case.
[reset.7 | normal | M&C §6.2.1.2, p. 243; M&C §6.2.5, p. 260]
The reset can follow each single measurement, or it can wait until all measurements of the same time are processed. In the second case, the error state isn't zero between the measurements, and the predicted innovation must include it. In both cases, the reset must be finished before the next propagation.
[reset.8 | key | M&C §6.2.1.2, pp. 242–243, Eqs. (6.23), (6.27)–(6.28)]
The reset multiplies the correction into the quaternion, adds it to the bias, and sets the error state to zero. It uses the same definition of the error as the rest of the filter. The covariance remains unchanged.

## res | 7 · Accuracy in the example
[res.1 | normal | -]
We simulate the example with one step per second. The initial attitude is the static solution, and the initial covariance is its calculated covariance. The bias estimate starts at zero, with a standard deviation of a tenth of a degree per second, or three hundred and sixty degrees per hour. To simplify, both reference directions are constant and sixty degrees apart.
[res.2 | normal | -]
With the Sun sensor and the magnetometer, the total error decreases from two point four degrees to six tenths after one minute, and to two tenths after ten minutes. The static solution would remain at two point four degrees for every new measurement. The filter is more accurate because the gyro connects all measurements.
[res.3 | normal | -]
The bias is determined at the same time. Its standard deviation decreases from three hundred and sixty degrees per hour to thirty-six after one minute, and to one point two after ten minutes. The picture shows the real error of one simulation on one axis. It remains inside the limits of three sigma that the filter calculates.
[res.4 | normal | -]
When the star tracker starts, the attitude error falls by two orders of magnitude. About the boresight, the filter reduces the noise from eight to six and a half arcseconds. Perpendicular to it, there is practically no improvement. The gyro noise between two images is nine arcseconds, much more than the noise of an image. With the fibre optic gyro, the values are half an arcsecond and two point two arcseconds.
[res.5 | normal | M&C §6.3, p. 268, Eq. (6.119)]
The textbook gives a rule for frequent measurements of one axis. The attitude error is proportional to the square root of the product of sensor noise and gyro noise, but only to the fourth root of the time between two images. For the fibre optic gyro and the boresight axis, four images per second instead of one every four seconds only halve the error.
[res.6 | normal | -]
The star tracker then fails for ten minutes. With the micromechanical gyro, the error per axis reaches one tenth of a degree. The limit of zero point zero two degrees is already exceeded after one minute. With the fibre optic gyro, the error remains at zero point zero zero five degrees. The covariance of the filter gives this prediction before the failure takes place.
[res.7 | normal | -]
The initial attitude matters, because the filter is linearised about it. We start two hundred runs with random errors. With ten degrees per axis, all runs are below one degree after ten minutes. With thirty degrees per axis, more than a quarter are still above one degree. The covariance doesn't show this, because it is based on the linear model.
[res.8 | normal | M&C §6.2.4, p. 263]
A filter for attitude should therefore start with the static solution of the last lecture and its covariance, not with an arbitrary value. If no static solution is available, a different filter is an alternative. According to the textbook, the unscented Kalman filter is more robust against errors of the initial state.
[res.9 | key | M&C §6.3, p. 268, Eqs. (6.119)–(6.120)]
The filter improves the static solution by a factor of twelve in ten minutes, and it calibrates the gyro at the same time. The final accuracy depends on both sensors, and a faster star tracker helps little. During a failure, only the quality of the gyro counts.

## cons | 8 · Consistency and monitoring
[cons.1 | normal | Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (7), (11), (12), (14)]
In a simulation the true state is known, so the normalised error squared can be calculated for all six components. Its expected value is six. For the average of one hundred runs, ninety-five percent of the values should lie between five point three and six point seven. In the example, ninety-five percent lie inside, and the average over time is five point eight.
[cons.2 | normal | Chen et al. 2018, §II.A–B, Eqs. (13)–(15), (19)]
In operation the true state is unknown, and only the innovations are available. The normalised innovation squared of the star tracker has three degrees of freedom, so its average must be three. In addition, the mean of the innovations must be zero, and successive innovations mustn't be correlated.
[cons.3 | normal | -]
We test this with an error in the units. The noise density of the gyro is entered too small by a factor of sixty. The filter now trusts the gyro too much. The attitude error rises from seven tenths to ten arcseconds, but the calculated value falls to less than four tenths. The normalised innovation is about five hundred and fifty instead of three, so the error is obvious.
[cons.4 | normal | -]
Other errors are hidden. Assume that the time stamp of the star tracker is wrong by one tenth of a second, and that the satellite slews at half a degree per second. The attitude error is one hundred and eighty arcseconds during the whole slew. But the normalised innovation increases only while the satellite accelerates, from three to about eight.
[cons.5 | normal | -]
At a constant rate, it returns to three. The gyro only measures changes, and a constant offset between the star tracker and the true attitude doesn't contradict it. For the same reason, a mounting error of the star tracker is invisible. Such errors require a second sensor, a calibration, or a comparison with the payload image.
[cons.6 | normal | -]
Single wrong measurements are rejected with a limit for the normalised innovation. For three components, only one of one thousand correct measurements exceeds sixteen point three. We test a wrong star identification with an error of one tenth of a degree. The value is about sixteen hundred. Without the limit, this single image would shift the attitude by three hundred and fifty-eight arcseconds.
[cons.7 | normal | -]
The limit creates a new risk. If the estimate itself is wrong and the covariance is too small, the filter rejects all correct measurements, and the error never disappears. The software must therefore count the rejected measurements. After a defined number, it increases the covariance or starts again from the static solution, and it reports this in the telemetry.
[cons.8 | key | Chen et al. 2018, §II.A–B, Eqs. (13)–(15), (19)]
Check the normalised error in the simulation and the normalised innovation in operation. An innovation test detects wrong noise parameters and wrong measurements, but no constant offset between sensor and body. A limit for the innovation needs a procedure for the case that it rejects everything.

## recap | Summary
[recap.1 | normal | M&C §6.1.3, p. 239, Eqs. (6.11), (6.12)]
The multiplicative filter separates the attitude into a quaternion as the estimate and a small rotation as the error. The error state has three components for the attitude and three for the gyro bias. The covariance is well conditioned, and its elements are angles about the body axes.
[recap.2 | normal | M&C §6.2.1, p. 240; M&C §6.2.4, p. 257, Table 6.3]
The filter repeats propagation, update and reset. The gyro replaces the dynamic model. The propagation connects bias error and attitude error, so attitude measurements also correct the bias. The reset moves the correction into the quaternion with the same definition of the error.
[recap.3 | normal | M&C §6.3, p. 268, Eq. (6.119)]
The accuracy depends on the noise of the sensor and of the gyro together. The filter should start with a static solution, because it is linearised about the estimate. The innovations must be monitored continuously, but they don't detect every error.
[recap.4 | key | -]
In the lesson, you program the propagation, the sensitivity matrix, the update and the reset, and you test the consistency. The next lecture treats the unscented Kalman filter. It replaces the linearisation by a set of selected points and needs no derivatives.
