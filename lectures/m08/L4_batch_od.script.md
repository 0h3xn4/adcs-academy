# m08.L4 Batch orbit determination

## open | Introduction
[open.1 | normal | Vallado §10.3, p. 756; Vallado §10.4, p. 766]
This lecture is about batch orbit determination. A ground station has tracked a satellite during several passes, and a first estimate of the orbit exists. The task is to calculate the orbit that fits all measurements as well as possible. The method is nonlinear least squares, and in astrodynamics it is called differential correction.
[open.2 | normal | Vallado §10.3, p. 757]
Every satellite operator needs this result. It is used to point the antennas, to plan manoeuvres, and to assess close approaches. For these tasks, the orbit alone isn't sufficient. We also need its uncertainty, and the method supplies it in the form of a covariance matrix. A large part of this lecture is about the question whether this matrix can be trusted.
[open.3 | normal | -]
The difficulty is the time. The measurements are spread over many hours, but the unknown is one state at one epoch. We therefore need the effect of a small change of the initial state on every later measurement. This connection is the state transition matrix, and it is the central tool of the lecture.
[open.4 | normal | - | pause]
We assume that you know linear least squares and the consistency test from module five, the state transition matrix of a linear system from module seven, and the initial orbit from the last lecture. Two results are your own work. You derive an element of the gravity gradient, and a partial derivative of the range rate.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one describes the task and the example. Section two contains the measurement model. Section three explains the linearisation, and section four the calculation of the transition matrix. Section five derives the normal equations, and section six the iteration. Section seven interprets the covariance, and section eight compares it with reality.
[open.6 | key | -]
After this lecture you can formulate orbit determination as a least-squares problem and explain each matrix in it. You can run the iteration and recognise when it fails. You can read the covariance of the result, and you can test whether it describes the real errors.

## task | 1 · Task and example
[task.1 | normal | Vallado §10.4, p. 766]
The unknown is the state at the epoch, so three components of the position and three of the velocity. The epoch is a fixed time, usually at the start or the end of the data. If this state is known, the equations of motion give the orbit at every other time. Six numbers therefore describe the complete tracking arc.
[task.2 | normal | Vallado §10.2, p. 734]
The data contain many more than six numbers, and every one has an error. No orbit fits all of them exactly. We search for the orbit with the smallest weighted sum of squared differences between measurement and model. These differences are called residuals.
[task.3 | normal | Vallado §10.1, p. 734]
A batch method processes all measurements together and calculates one state. A Kalman filter, as in module five, processes them one after the other and updates the state each time. Batch methods are common on the ground, where the data arrive in passes. Filters are common on board.
[task.4 | normal | -]
Our example is an Earth observation satellite in a sun-synchronous orbit at an altitude of about five hundred and fifty kilometres. One ground station at a latitude of fifty-two degrees north tracks it. The simulation includes the flattening of the Earth. The true orbit is known, so we can compare every result with it.
[task.5 | normal | -]
In the first fifteen hours, the satellite rises four times more than ten degrees above the horizon. Each pass takes only five to seven minutes. The first two passes follow each other after one orbit. Then there is a gap of eleven and a half hours, until the rotation of the Earth brings the station below the orbit again.
[task.6 | normal | -]
The station measures every thirty seconds, which gives fifty-six measurement times and one hundred and twelve numbers. The initial estimate comes from a method of the last lecture. Its position is wrong by two point four kilometres and its velocity by eleven metres per second. The epoch is the start of the first pass.
[task.7 | key | Vallado §10.3, p. 756]
Batch orbit determination estimates the state at one epoch from all measurements of a tracking arc. It minimises the weighted sum of the squared residuals. In our example, one hundred and twelve measurements determine six unknowns.

## meas | 2 · Measurement model
[meas.1 | normal | Vallado §4.4, Algorithm 26, p. 260]
The measurement model calculates what the station should measure for a given state. The slant-range vector is the position of the satellite minus the position of the station, both in the same inertial system. Its length is the range. Radio stations determine it from the travel time of a signal.
[meas.2 | normal | Vallado §4.4, Algorithm 26, p. 260]
The second measurement is the range rate, so the change of the range with time. It follows from the Doppler shift of the carrier frequency. In the model, it is the projection of the relative velocity on the line of sight. The component perpendicular to the line of sight isn't measured.
[meas.3 | normal | Vallado §6.4, Eq. (6-14), p. 339]
The relative velocity must include the motion of the station. It turns with the Earth, and at our latitude its speed is two hundred and eighty-six metres per second. This is more than ten thousand times the error of the range rate. If the term is missing in the program, the residuals never reach the noise level.
[meas.4 | normal | -]
The plot shows the range during the first pass. It decreases from about seventeen hundred to eight hundred kilometres and increases again to eighteen hundred. The curve is smooth, and its lowest point marks the closest approach. The other passes look similar, but their smallest range is larger.
[meas.5 | normal | -]
The range rate starts at minus six point four kilometres per second, crosses zero at the closest approach, and ends at plus six point six. The steepness of this curve at the crossing depends on the smallest distance. So the Doppler measurement alone also contains information about the geometry of the pass.
[meas.6 | normal | Vallado §10.4, p. 771]
Each measurement has a noise level. In our simulation, the standard deviation is ten metres for the range and two centimetres per second for the range rate. The two types have different units and can't be added directly. Each residual is therefore divided by its standard deviation, which makes it a pure number.
[meas.7 | normal | Vallado §4.2.1, p. 246; Vallado §10.8.5–10.8.6, pp. 827–828]
A real system needs more corrections. The ionosphere and the troposphere delay the signal. The electronics add a constant bias, and the position of the station has an error too. The orientation of the Earth is also required with high accuracy. In this lecture we leave these effects out, except for a bias in section eight.
[meas.8 | key | Vallado §4.4, Algorithm 26, p. 260]
The model calculates the range and the range rate from the relative position and the relative velocity in an inertial system. The motion of the station belongs to the model. Every residual is scaled with the standard deviation of its measurement.

## stm | 3 · Linearisation
[stm.1 | normal | Vallado §10.6, p. 779, Eqs. (10-22)–(10-23)]
The equations of motion are nonlinear, and so is the measurement model. We therefore linearise around a reference orbit, which is the orbit of the current estimate. The true orbit is the reference plus a small deviation. The task is now to find the deviation at the epoch.
[stm.2 | normal | Vallado §10.6, p. 779, Eq. (10-26)]
The state transition matrix connects the deviation at the epoch with the deviation at a later time. It has six rows and six columns. Each column describes the later effect of a change in one component of the initial state. At the epoch itself, it is the identity matrix.
[stm.3 | normal | -]
The entries can be large. In our example, we change the initial position by one kilometre with equal parts in all three directions of the orbital frame. After one orbit of ninety-six minutes, the two satellites are more than ten kilometres apart. The change of the altitude has changed the period, and this difference accumulates.
[stm.4 | normal | -]
The linear prediction of this distance is very good. Its error is only nine metres. For an initial deviation of ten kilometres it is already nine hundred metres, and for one hundred kilometres it is ninety kilometres. The error grows with the square of the deviation, as the neglected term of the Taylor series predicts.
[stm.5 | normal | Vallado §10.4.1, pp. 762–763, Eq. (10-16)]
The second part is the linearised measurement model. For each time, the matrix H with a tilde contains the partial derivatives of the range and the range rate with respect to the state at the same time. It has two rows, one for each measurement, and six columns.
[stm.6 | normal | Vallado §10.4.1, p. 763, Eq. (10-16)]
The product of the two matrices gives the matrix H for this time. It connects the deviation at the epoch directly with the residual of the measurement. This is the chain rule. The transition matrix handles the motion, and the matrix with the tilde handles the geometry of the station.
[stm.7 | key | Vallado §10.4.1, p. 763, Eq. (10-16); Vallado §10.6, p. 779]
Linearisation around a reference orbit connects every residual with the deviation at the epoch. The connection is the product of the measurement partials and the state transition matrix. It is valid only near the reference, so the estimate must be improved in several steps.

## var | 4 · Calculating the transition matrix
[var.1 | normal | Vallado §10.6, pp. 779–780, Eqs. (10-25)–(10-27)]
The transition matrix follows from a differential equation, which is called the variational equation. Its derivative is the matrix A times the transition matrix. A contains the partial derivatives of the equations of motion, evaluated on the reference orbit. For an orbit, A changes with time.
[var.2 | normal | Vallado §10.7, p. 805]
For two-body motion, A has a simple structure with four blocks. The upper right block is the identity matrix, because the derivative of the position is the velocity. The lower left block is the gravity gradient, which contains the derivatives of the acceleration with respect to the position. The other two blocks are zero.
[var.3 | normal | Vallado §10.6, p. 780]
In practice, the state and the matrix are integrated numerically in one run. The state has six equations and the matrix thirty-six, so the integrator handles forty-two equations. The accuracy of the matrix is less critical than the accuracy of the orbit, because it only multiplies small deviations.
[var.4 | normal | Vallado §10.4.1, p. 763]
Every force in the equations of motion also contributes to A. Some derivatives are long, and errors in them are common. A simple alternative needs no derivatives. We change each component of the initial state by a small step, propagate the orbit again, and divide the difference by the step. This is also the standard test for the analytical version.
[var.5 | normal | -]
The step size matters. The plot shows the relative difference between both methods after one orbit. With large steps, the curvature of the problem causes an error. With very small steps, the difference disappears in the numerical error of the propagation. In our case, steps between one and one hundred metres give an agreement of eight digits.
[var.6 | normal | Cunningham et al. 2026, p. 4, Eqs. (9)–(11)]
Theory supplies another test. For motion without dissipation, the transition matrix is symplectic. One consequence is that its determinant is exactly one. A cloud of initial states can be stretched and rotated by the motion, but its volume in position and velocity stays the same.
[var.7 | normal | -]
After one orbit, the determinant in our example differs from one by two parts in ten billion. The test takes one line of code, and it detects many errors in the gravity gradient. It doesn't replace the comparison with finite differences, because a wrong matrix can also have the determinant one.
[var.8 | key | Vallado §10.4.1, p. 763; Vallado §10.6, p. 780]
The state transition matrix is integrated together with the orbit. The gravity gradient is the only nontrivial block for two-body motion. Test the matrix with finite differences over a range of step sizes and with its determinant before you use it in a fit.

## norm | 5 · Normal equations
[norm.1 | normal | Vallado §10.3, p. 757, Eq. (10-14)]
Now we combine all measurements. The residual vector y contains measurement minus model for every time. The linear model says that y equals H times the deviation at the epoch plus noise. We search for the deviation that minimises the weighted sum of the squared remaining residuals.
[norm.2 | normal | Vallado §10.4, p. 771]
The weight matrix is the inverse of the covariance of the measurement noise. For independent measurements, it is diagonal and contains one divided by the variance. A precise measurement gets a large weight. For our values, a range rate residual of two centimetres per second counts as much as a range residual of ten metres.
[norm.3 | normal | Vallado §10.3, p. 757, Eq. (10-14)]
Setting the gradient of the sum to zero gives the normal equations. On the left is the matrix lambda, the sum of H transposed times the weight times H over all measurements. On the right is the corresponding sum with the residuals. The solution is the correction of the state at the epoch.
[norm.4 | normal | Vallado §10.3, p. 757]
Lambda is called the information matrix. Every measurement adds its contribution, and no measurement reduces it. It depends on the geometry, on the times and on the accuracy of the sensors. It doesn't contain the measured values themselves, so it can be calculated before the first pass takes place.
[norm.5 | normal | -]
The solution needs care with the numbers. Positions are given in kilometres and velocities in kilometres per second, so the entries differ by several orders of magnitude. In our example with two passes, the scaled matrix H has a condition number of about two million. Its square appears in the normal equations.
[norm.6 | normal | -]
A square of about four times ten to the twelve leaves only three or four reliable digits of the sixteen in double precision. An orthogonal decomposition of H avoids the square. The Q R decomposition and the singular value decomposition are standard library functions. Scaling the unknowns to a similar size also helps.
[norm.7 | key | Vallado §10.3, p. 757, Eq. (10-14)]
The normal equations combine all measurements in one matrix with six rows and columns. The weights are the inverse variances. The information matrix is a sum over the measurements and doesn't depend on their values. Solve the system with an orthogonal decomposition when the geometry is weak.

## iter | 6 · Differential correction
[iter.1 | normal | Vallado §10.3, p. 756]
The solution of the linear problem is only an approximation. We add the correction to the initial state, integrate the orbit and the transition matrix again, and calculate new residuals and partial derivatives. Then we solve again. This loop is the differential correction.
[iter.2 | normal | Vallado §10.3, p. 757, Eq. (10-13); Vallado §10.4, p. 768, Eq. (10-18)]
The stopping test uses the weighted root mean square of the residuals. We calculate it from the residuals divided by their standard deviations. When its relative change falls below a limit, the iteration ends. Vallado recommends this test because the corrections rarely become exactly zero.
[iter.3 | normal | -]
We begin with the first two passes. With the initial estimate, the weighted root mean square is about twelve thousand. The next values are two thousand four hundred, eighteen hundred and fifty-six, twenty-nine, one point seven and zero point nine nine. After five corrections, the residuals are as small as the noise.
[iter.4 | normal | -]
The error of the position behaves differently. It starts at two point four kilometres, and after the first correction it is thirty-two kilometres. Then it falls to three point eight kilometres, nine hundred metres, and finally one hundred and thirty-three metres. A temporary increase is possible, because the linear model isn't valid for such a large first step.
[iter.5 | normal | Vallado §10.3, pp. 756–757]
With a good initial estimate, more than six or seven iterations are seldom necessary. If the initial estimate is too far away, the iteration diverges or converges to a wrong orbit. In our example with two passes, an initial error three times as large is sufficient for divergence.
[iter.6 | normal | -]
More data can make the start more difficult. If all four passes are used at once with our initial estimate, the iteration diverges. Until the third pass after thirteen hours, the error of our initial estimate has grown to about one thousand kilometres. At this distance, the linear model is meaningless.
[iter.7 | normal | -]
The solution is to extend the arc in steps. We fit the first two passes, use the result as the initial estimate for three passes, and then for all four. Each of the two further steps converges after at most three corrections. This procedure is simple, and it also shows immediately when a new pass doesn't fit to the old ones.
[iter.8 | normal | -]
With the first pass alone, the iteration diverges even for a good initial estimate. The pass supplies thirty numbers for six unknowns, but they come from seven minutes and one station. Some combinations of the unknowns have almost no influence on them. The formal uncertainty of the position would be more than four hundred kilometres.
[iter.9 | key | Vallado §10.3, pp. 756–757]
Differential correction repeats the linear solution until the weighted residuals stop changing. It needs an initial estimate inside the region of convergence. Extend the arc step by step, and don't expect a solution from a single short pass of one station.

## cov | 7 · Covariance
[cov.1 | normal | Vallado §10.3, p. 757, Eq. (10-14)]
The inverse of the information matrix is the covariance of the estimated state. Its diagonal contains the variances of the six components, and the other entries contain their correlations. The square root of the sum of the three position variances is a useful single number. We call it the total position uncertainty.
[cov.2 | normal | -]
In our example, the total position uncertainty is one hundred and fifty-two metres after two passes. After three passes it is three point two metres, and after four passes two point five metres. The third pass is so valuable because it comes thirteen hours after the first one. The long time base determines the orbital period very precisely.
[cov.3 | normal | -]
The number of measurements is less important than their distribution. If the station measures every three seconds instead of every thirty in the first two passes, there are ten times as many data. The uncertainty decreases from one hundred and fifty-two to forty-eight metres, so roughly by the square root of ten.
[cov.4 | normal | -]
A second station has a much larger effect. We add one in the southern hemisphere, twenty degrees further east at a latitude of thirty-five degrees south. It sees the satellite once between the first two passes. With this single pass, the uncertainty after one point seven hours falls from one hundred and fifty-two to two point five metres.
[cov.5 | normal | Vallado §10.3, p. 757]
All these numbers were calculated without a single measured value. The covariance depends only on the geometry, the times and the assumed noise. Covariance analysis is therefore a planning tool. It answers how many stations and passes a mission needs before any hardware exists.
[cov.6 | normal | Vallado §10.3, p. 757; Vallado §10.4, p. 772]
The covariance also shows which directions are determined badly. Its eigenvectors give the axes of the error ellipsoid, and the square roots of the eigenvalues give their lengths. A very long axis means weak observability. In the project you examine this for a single station, so think about the expected direction before you calculate it.
[cov.7 | normal | Vallado §10.8.4, p. 825]
The state transition matrix also carries the covariance to a later time. In our example with four passes, the uncertainty of two point five metres grows to six metres after one day and twelve metres after two days. This prediction considers only the error of the initial state. All forces are assumed to be known exactly.
[cov.8 | key | Vallado §10.3, p. 757]
The covariance is the inverse of the information matrix. Long arcs and additional stations reduce it far more than a higher measurement rate. It can be calculated without data, and this is a strength for planning but a warning for its interpretation.

## real | 8 · Consistency and model errors
[real.1 | normal | Vallado §10.4, p. 768, Eq. (10-18)]
The first test is the weighted root mean square after convergence. If the noise and the models are correct, it is close to one. In our example with four passes, it is zero point nine nine. A much larger value means that something in the model or in the assumed accuracy is wrong.
[real.2 | normal | -]
As an example, we leave the flattening of the Earth out of the model and fit the first two passes. The iteration converges, but the weighted root mean square is sixteen instead of one. The formal uncertainty of the position is seventy-six metres. The real error is eighty-two kilometres. The result fits badly and must be rejected.
[real.3 | normal | Chen et al. 2018, §II.A, p. 2; Chen et al. 2023, §III, pp. 6–7]
The second test needs a simulation. We repeat the fit with new noise and calculate the normalised estimation error squared each time, as in module five. The error vector is weighted with the inverse of the covariance. If the covariance is correct, the values follow a chi-square distribution with six degrees of freedom and a mean value of six.
[real.4 | normal | -]
The histogram shows one thousand simulated fits together with the theoretical curve. The mean value is six point one. With a correct covariance, ninety-five percent of the values lie below twelve point six, and we count ninety-four percent. Both deviations are within the statistical scatter. Here the truth and the fit use the same models.
[real.5 | normal | Vallado §10.8.4, p. 825]
Now we add atmospheric drag to the simulated truth, but not to the model of the fit. The deceleration is sixty-five billionths of a metre per second squared, which is less than the static atmosphere model of module four gives at this altitude. The iteration converges without any warning.
[real.6 | normal | -]
The weighted root mean square is now two point one, and the position error at the epoch is fifteen metres instead of the expected two point five. The predictions are much worse. After two days, the formal uncertainty is twelve metres, but the real error is two kilometres. The covariance is too small by a factor of more than one hundred.
[real.7 | normal | Vallado §10.8.5–10.8.6, pp. 827–828]
A bias of the sensor is less obvious. With three passes and a constant range error of twenty metres, the weighted root mean square is one point four, but the position error increases from two to twelve metres. The orbit has absorbed a part of the bias. Look at the residuals of each pass separately, because such errors leave a pattern.
[real.8 | normal | Vallado §10.8.6, p. 828]
There are several remedies. Missing forces can be added to the model. Uncertain quantities, such as a drag coefficient or a bias, can be estimated together with the state, if the data are sufficient. And an independent orbit, for example from a navigation receiver or laser ranging, shows the real accuracy.
[real.9 | key | Vallado §10.3, p. 757]
The covariance is realistic only if the noise model and the force model are realistic. Check the weighted root mean square, look for patterns in the residuals, and compare the prediction with the next pass. A small formal uncertainty isn't a proof of accuracy.

## recap | Summary
[recap.1 | normal | Vallado §10.4.1, p. 763; Vallado §10.6, pp. 779–780]
Batch orbit determination estimates the state at the epoch from all measurements of an arc. The state transition matrix and the measurement partials connect each residual with this state. The matrix is integrated together with the orbit and tested with finite differences.
[recap.2 | normal | Vallado §10.3, pp. 756–757]
The normal equations give a correction, and the iteration repeats this step until the weighted residuals stop changing. It needs a good initial estimate and an arc with sufficient geometry. A step-by-step extension of the arc makes it reliable.
[recap.3 | normal | Vallado §10.3, p. 757]
The inverse of the information matrix is the covariance. It describes the influence of the measurement noise and the geometry. Whether it is realistic depends on the models, so test it with the residuals, with simulations and with new data.
[recap.4 | normal | -]
In the lesson you program the gravity gradient, the transition matrix, the measurement partials and the batch fit. The next lecture is about relative motion between two satellites, and it uses Monte Carlo simulations to evaluate a rendezvous.
