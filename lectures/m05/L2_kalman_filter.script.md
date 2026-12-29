# m05.L2 Recursive least squares and the Kalman filter

## open | Introduction
[open.1 | normal | M&C §12.3.7, pp. 462–463]
This lecture develops the Kalman filter for linear systems. It estimates quantities that change with time, for example position and velocity or attitude and gyro bias, from measurements that arrive one after the other. Nearly every satellite uses such a filter for attitude determination or navigation, because the control needs a current estimate and not the evaluation of a completed test.
[open.2 | normal | -]
The previous lecture treated constant unknowns and a complete set of measurements. Two restrictions have to be removed. The processing of all data at once isn't practical on board, so we first make least squares recursive. Then we add a model for the motion of the system between the measurements. The result is the Kalman filter.
[open.3 | normal | -]
The example is the approach of a servicing satellite to a target along a straight line. Two hundred metres remain, and the approach velocity is about ten centimetres per second. A range finder measures the distance every ten seconds with a standard deviation of one metre. The velocity isn't measured. The filter has to estimate distance and velocity together with their uncertainties.
[open.4 | normal | - | pause]
We assume the results of the previous lecture, the covariance of a linear transformation and weighted least squares. The matrices of the model are given. The calculation of these matrices from the differential equation is the topic of the next lecture. The derivation of the optimal gain and of the covariance for an arbitrary gain are your tasks on paper.
[open.5 | normal | - | pause]
The lecture has eight sections. We start with recursive least squares and the model of the system. Then follow the prediction, the correction with a measurement, and the optimal gain. Section six shows the complete filter with numbers. The last two sections treat the numerical form of the covariance update and the verification of a filter.
[open.6 | key | -]
After this lecture you can derive recursive least squares, state the model and the assumptions of the Kalman filter, explain prediction and update with their covariances, and interpret the results of a filter. You can also select a robust covariance update and verify an implementation against a batch solution and with the innovations.

## rls | 1 · Recursive least squares
[rls.1 | normal | M&C §12.3.6, p. 462]
A batch estimator processes all measurements together. With one measurement per second, the matrix H has more than eighty-six thousand rows after one day. The memory and the calculation time increase with every measurement, and a new result requires the complete solution again. An on-board computer needs an algorithm with constant memory and constant calculation time per step.
[rls.2 | normal | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86)]
The solution uses a simple idea. The previous estimate with its covariance is treated like a measurement of the complete vector x. Together with the new measurement it forms a small least squares problem. The previous estimate contains all information of the old data, so the old data themselves aren't needed any more.
[rls.3 | normal | M&C §12.3.3, p. 453, Eq. (12.86)]
We apply the normal equations to these two measurements. The first has the measurement matrix identity and the covariance P minus. The second has the matrix H and the covariance R. Both terms are added. The new information matrix is the old one plus H transposed times R inverse times H. The superscripts minus and plus mean before and after the measurement.
[rls.4 | normal | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86)]
The right-hand side is formed in the same way. The information matrix times the estimate is the weighted sum of the old estimate and the new measurement. Each contribution has the weight of its own inverse covariance. This is the information form of recursive least squares. It requires the inverse of a matrix with the size of the state.
[rls.5 | normal | M&C §12.3.3, p. 453, Eqs. (12.87)–(12.90); §12.3.6, p. 462]
The matrix inversion lemma transforms the equations into the covariance form. In this form, the matrix to be inverted has only the size of the measurement. A filter with fifteen states and a single distance measurement needs only a division. This is the reason why the covariance form is the usual one in on-board software.
[rls.6 | normal | M&C §12.3.3, p. 453]
Both forms are only rearrangements of the batch solution. No information is lost and no approximation is made. After the last measurement, the recursive result is identical to the batch result from all data, except for rounding errors. We will use this property at the end of the lecture as a test for the software.
[rls.7 | key | M&C §12.3.3, p. 453, Eqs. (12.86)–(12.90)]
Recursive least squares treats the previous estimate as a measurement. The information of the new measurement is added to the existing information. The covariance form needs only the inverse of a matrix with the size of the measurement.

## model | 2 · State-space model
[model.1 | normal | NFBP §1.1.1, p. 1; §1.1.2, pp. 2–3]
The state vector contains all quantities that are necessary to predict the future of the system. For the approach these are the distance and the velocity. The distance alone isn't sufficient, because the next distance depends on the velocity. If the state is complete, the past contains no further information about the future. This is the Markov property.
[model.2 | normal | M&C §12.3.7.1, p. 465, Eq. (12.128); NFBP §1.1.3, p. 3, Eq. (1.13)]
The change from one time step to the next is described by the transition matrix F. The new state is F times the old state plus the process noise w. In our example the new distance is the old distance plus ten seconds times the velocity. The velocity remains constant, except for the process noise.
[model.3 | normal | NFBP §1.1.1, p. 1; Vallado §10.1, p. 733]
The process noise represents everything that the model doesn't contain. For a satellite these are the errors of the thrusters, the variations of the atmospheric density and the simplified gravity model. Its covariance is the matrix Q. In the example, unknown forces change the velocity in every step by a random value with a standard deviation of five millimetres per second.
[model.4 | normal | M&C §12.3.7.1, p. 464, Eq. (12.121)]
The measurement model is known from the previous lecture. The measurement z is H times the state plus the measurement noise v with the covariance R. H selects the measured quantity. For the range finder it is a row with a one for the distance and a zero for the velocity. The filter obtains no direct information about the velocity.
[model.5 | normal | NFBP §1.1, pp. 2–3, Eqs. (1.4), (1.6), (1.8), (1.9), (1.16)]
The derivation makes four assumptions about the noise. Process noise and measurement noise have a mean of zero. They are white, which means that values at different times aren't correlated. They aren't correlated with each other, and they aren't correlated with the error of the initial state. For the interpretation with probabilities, normal distributions are added.
[model.6 | normal | NFBP §1.1.3, p. 3; M&C §12.3.7.4, p. 469]
Real sensors violate these assumptions. A star tracker has errors that change slowly over the field of view, and a magnetometer has errors with the orbital period. Such errors aren't white. They must be included as additional states or considered in the tuning. The assumptions are therefore a checklist for the data of every sensor.
[model.7 | key | M&C §12.3.7.1, pp. 464–465, Eqs. (12.121), (12.128)]
The linear model consists of the transition matrix F, the process noise covariance Q, the measurement matrix H and the measurement noise covariance R. The noises are assumed to be zero-mean, white and not correlated.

## pred | 3 · Prediction
[pred.1 | normal | M&C §12.3.7.1, p. 465, Eq. (12.129)]
The filter works in a cycle with two steps, prediction and update. The prediction transfers the estimate from the previous time to the time of the next measurement. The best prediction of the state is F times the previous estimate. The process noise doesn't appear, because its mean value is zero.
[pred.2 | normal | M&C §12.3.7.1, p. 466, Eq. (12.131); Example 12.4, p. 460]
The covariance follows from the rule for linear transformations. The error of the previous estimate is multiplied by F, so its covariance becomes F P F transposed. The process noise is independent of this error, and its covariance Q is added. This equation describes how the uncertainty increases while no measurement is available.
[pred.3 | normal | -]
We use numbers. The initial estimate is two hundred metres with a standard deviation of five metres, and minus zero point one metres per second with five centimetres per second. After ten seconds, the predicted distance is one hundred and ninety-nine metres. The variance of the distance increases from twenty-five to twenty-five point two five square metres.
[pred.4 | normal | -]
More important is the new element outside the diagonal. If the true velocity is higher than the estimate, then the true distance is higher as well after ten seconds. The two errors are now correlated. The prediction has created a relation between a measured and an unmeasured quantity. In the next section, the update makes use of it.
[pred.5 | normal | -]
The figure shows the predicted uncertainty of a filter that has worked for ten minutes and then loses the range finder. The standard deviation is six tenths of a metre after ten seconds, six metres after five minutes and fifteen metres after ten minutes. From this curve we read how long the approach may continue without measurements.
[pred.6 | key | M&C §12.3.7.1, pp. 465–466, Eqs. (12.129), (12.131)]
The prediction multiplies the estimate by F and transforms the covariance with F P F transposed plus Q. The uncertainty of the distance increases, and distance and velocity become correlated.

## upd | 4 · Innovation and update
[upd.1 | normal | NFBP §1.1.5, p. 5; M&C §12.3.7.1, p. 464, Eq. (12.122)]
Now a measurement arrives. The filter calculates which value it expects, H times the predicted state. The difference between the actual and the expected measurement is called the innovation. It contains the only new information. In the example, one hundred and ninety-nine metres are expected and two hundred and one are measured, so the innovation is two metres.
[upd.2 | normal | Chen et al. 2018, §II.A, p. 2, Eqs. (9), (13)]
Is two metres a large value? The covariance of the innovation gives the answer. It is H P H transposed plus R, the uncertainty of the prediction plus the uncertainty of the sensor. In the example, the standard deviation is five point one metres. The innovation is well within the expected range.
[upd.3 | normal | M&C §12.3.7.1, p. 464, Eq. (12.122)]
The update adds a part of the innovation to the prediction. This part is determined by the gain matrix K. It has one row for every state and one column for every measurement. So a single measurement corrects all states. The unmeasured velocity is corrected as well, provided that its error is correlated with the error of the distance.
[upd.4 | normal | M&C §12.3.3, pp. 453–454]
The size of the gain depends on the ratio of the uncertainties. If the prediction is much less accurate than the sensor, the filter follows the measurement. If the prediction is much more accurate, the measurement changes the estimate only slightly. In a system with several states, this weighting is different for every state and every direction.
[upd.5 | normal | -]
In the first update, the prediction has an uncertainty of five metres and the sensor one of one metre. The new distance is two hundred point nine metres, close to the measurement. The standard deviation decreases from five metres to zero point nine eight metres. This is slightly better than the sensor alone, because the prediction also contributes information.
[upd.6 | normal | -]
The velocity changes by only two millimetres per second, and its standard deviation remains at five centimetres per second. The correlation after one step is still small. Several distances are necessary before the filter can determine the velocity. The covariance contains this fact, and no separate logic for the start is required.
[upd.7 | key | M&C §12.3.7.1, p. 464, Eq. (12.122)]
The innovation is the measurement minus its prediction. Its covariance is H P H transposed plus R. The update adds K times the innovation, and the correlations in P also correct states that aren't measured.

## gain | 5 · The Kalman gain
[gain.1 | normal | M&C §12.3.7.1, p. 464, Eqs. (12.123)–(12.125)]
The update works with any gain, but not with the same accuracy. We need a criterion for the best gain. Kalman's criterion is the smallest mean squared error of the updated estimate. The mean squared errors of the states are the diagonal elements of the covariance after the update, and their sum is the trace.
[gain.2 | normal | M&C §12.3.7.1, p. 464, Eqs. (12.123)–(12.125)]
The derivation has three steps. First, the error after the update is written with the error before the update and the measurement noise. Second, the covariance of this expression is calculated for an arbitrary gain. Third, the trace is minimised with respect to the gain. In the lesson you do this for one state on paper.
[gain.3 | normal | -]
The figure shows the principle for a single state, with the values at the end of the approach. The horizontal axis is the gain, the vertical axis the variance after the update. With a gain of zero, the measurement is ignored and the variance is that of the prediction. With a gain of one, the prediction is ignored and the variance is that of the sensor.
[gain.4 | normal | -]
Between these values, the curve is a parabola with exactly one minimum. Near the minimum it is flat. A small error of the gain therefore costs little accuracy. This is the reason why filters with stored or simplified gains can work well. The calculation of the covariance, however, must match the gain that is actually used.
[gain.5 | normal | M&C §12.3.7.1, p. 464; §12.3.3, p. 453]
The result of the minimisation is identical to the gain of recursive least squares. Two different derivations lead to the same equations. The first one uses weights, the second one the mean squared error. For normally distributed noise, no other estimator is better. For other distributions, the Kalman filter is still the best linear estimator.
[gain.6 | normal | NFBP §1.1.3, pp. 3–4; M&C §12.3.8, p. 470]
Neither the covariance nor the gain depends on the measured values. The complete sequence can be calculated before the flight. This is called linear covariance analysis. It answers design questions, for example which sensor is required, how often it must measure, and how accurate the velocity is at a certain time. No measured data and no simulation of the noise are necessary.
[gain.7 | normal | NFBP §1.1.3, p. 4; M&C §12.3.7.1, p. 466, Eq. (12.133)]
If F, H, Q and R are constant and the system is observable, the covariance converges to a constant value. Then the gain is constant too. The steady-state value is the solution of the discrete algebraic Riccati equation. Simple systems use this constant gain and save the calculation of the covariance on board.
[gain.8 | key | M&C §12.3.7.1, p. 464, Eq. (12.125)]
The Kalman gain minimises the trace of the covariance after the update. It depends on F, H, Q, R and the initial covariance, but not on the measured values. So the accuracy of a filter can be analysed before the flight.

## exa | 6 · Example: approach to a target
[exa.1 | normal | -]
We now apply the complete filter to a simulated approach of ten minutes with sixty measurements. The simulation knows the true distance and the true velocity, so the errors of the estimates can be calculated. The plot shows the distance. The measurements scatter around the true value by one metre, and the estimate follows with a smaller error.
[exa.2 | normal | -]
The plot shows the estimation error of the distance together with the limits of two standard deviations from the covariance. The standard deviation decreases to fifty-two centimetres and then remains constant. The filter is twice as accurate as a single measurement, because the model connects the measurements at different times.
[exa.3 | normal | -]
This plot shows the error of the velocity. The initial standard deviation is five centimetres per second. After four measurements it is three point four, and after twenty measurements one point three centimetres per second. The velocity was never measured. The filter obtains it from the change of the distance and from the model.
[exa.4 | normal | -]
In the steady state, the two steps of the cycle balance each other. The prediction increases the standard deviation of the distance from fifty-two to sixty-one centimetres, and the update decreases it again to fifty-two. A lower process noise or a better sensor would reduce both values. A longer interval between the measurements would increase them.
[exa.5 | normal | -]
In this simulation, fifty-nine of sixty distance errors are within two standard deviations. For normal distributions, about ninety-five percent are expected, which is fifty-seven. The covariance describes the real errors correctly, because the simulation uses the same model as the filter. In flight this agreement can't be assumed. It has to be tested.
[exa.6 | normal | -]
We change the reality, not the filter. A leaking valve accelerates the satellite by half a millimetre per second squared. The filter doesn't know this. The error of the velocity now has a mean value of two point seven centimetres per second, twice the calculated standard deviation. The covariance is exactly the same as before, because it doesn't depend on the measurements.
[exa.7 | key | -]
A filter estimates unmeasured states through the model and reaches a steady state between prediction and update. Its covariance is only valid if the model is correct. The filter itself doesn't notice an error of the model.

## num | 7 · Covariance update in software
[num.1 | normal | M&C §12.3.7.1, p. 465, Eq. (12.127); NFBP §1.1.5, p. 6]
For the optimal gain, the covariance update can be simplified to a short form, identity minus K H, times P. Many textbooks and programs use it because it is cheap. It has a hidden condition. It is only correct if the gain is the optimal gain for exactly this covariance.
[num.2 | normal | -]
We test the condition. In the first update we use a gain that is ten percent too large. The true variance of the distance after the update is one point two square metres. The short form gives minus one point five square metres. A negative variance is physically impossible. With this value, the next gain has the wrong sign or an arbitrary size.
[num.3 | normal | NFBP §1.1.5, p. 6; M&C §12.3.7.1, p. 464]
Such gains occur in practice, for example with a stored gain, a limited gain, or in the extended filter, whose matrices are only approximations. The alternative is the Joseph form. It is the covariance for an arbitrary gain, the second step of the derivation. It consists of two symmetric terms that can't be negative. You derive and implement it in the lesson.
[num.4 | normal | -]
The second problem is rounding. The filter starts with an uncertainty of ten kilometres, and the sensor has one metre. In single precision with about seven digits, the short form returns a variance of exactly zero after the first update. The filter then regards its estimate as perfect. The Joseph form returns the correct value of one square metre.
[num.5 | normal | NFBP §1.1.5, p. 6; §2.2.3.6, p. 22]
The Joseph form reduces this risk, but doesn't exclude it. Many programs also set the matrix to the mean of itself and its transpose after every step. This removes an asymmetry, but it doesn't guarantee positive eigenvalues. The software should therefore check the diagonal elements and report an error.
[num.6 | normal | M&C §12.3.7.4, p. 469; NFBP §7.1, p. 63]
Factorised filters solve the problem completely. They don't store P, but a triangular factor or the U D factorisation, and P is always positive by construction. The Apollo navigation used a square root filter, and the absolute navigation of Orion uses the U D form. The effort is only justified for large states or limited precision.
[num.7 | key | NFBP §1.1.5, p. 6; M&C §12.3.7.1, p. 464]
The short form is only valid for the optimal gain. The Joseph form is valid for every gain. Factorised filters guarantee a positive covariance. Independent of the form, monitor the variances in the software.

## ver | 8 · Verification and operation
[ver.1 | normal | M&C §12.3.7.1, p. 464; §12.3.3, p. 453]
An implementation is verified in two stages. The first test compares the filter with batch least squares. Without process noise, every state follows exactly from the initial state, and the complete problem is a linear least squares problem. The filter must return the same estimate and the same covariance as the batch solution, except for rounding errors.
[ver.2 | normal | -]
For the approach with sixty measurements, both solutions give a distance of one hundred and thirty-seven point eight metres, and the relative difference is below ten to the minus ten. This test finds wrong signs, transposed matrices and an incorrect order of prediction and update. It uses an independent algorithm and needs no reference data from outside.
[ver.3 | normal | Åström and Murray §8.4, p. 8-18; Chen et al. 2018, §II.A, p. 2, Eqs. (13)–(15)]
The second test works with real data, where the truth is unknown. It uses the innovations. For a correct filter they have a mean of zero, the calculated covariance S, and they are white. Whiteness means that the previous innovation says nothing about the next one. All information has been used.
[ver.4 | normal | -]
The left plot shows the normalised innovations of our approach. Fifty-six of sixty are within two standard deviations, and the correlation between neighbours is zero point zero eight. The right plot shows the case with the leaking valve. The mean is minus zero point eight, and the correlation is zero point four three. The innovations reveal the wrong model that the covariance can't show.
[ver.5 | normal | NFBP §3.1, p. 29]
In operation, the time of the measurement is a frequent source of errors. A measurement is processed later than it was made, because the sensor and the data bus need time. A satellite in a low orbit moves seven point five kilometres per second. One millisecond corresponds to seven and a half metres. The filter must use the time of the measurement, not the time of its arrival.
[ver.6 | normal | M&C §12.3.7.4, p. 469; Vallado §10.6.5, p. 799]
The start needs an initial estimate and an honest initial covariance. A value that is too small makes the filter ignore the first measurements. In operation, telemetry should contain the state, the diagonal of the covariance and the innovations with their calculated standard deviations. Without the innovations, a problem of the filter can hardly be analysed on ground.
[ver.7 | key | M&C §12.3.7.1, p. 464; Åström and Murray §8.4, p. 8-18]
Verify the implementation without process noise against batch least squares. Verify the model with the innovations, which must have a mean of zero, the calculated covariance and no correlation in time. Send them to the ground with the telemetry.

## recap | Summary
[recap.1 | normal | M&C §12.3.3, p. 453, Eq. (12.86); §12.3.7.1, pp. 464–466]
Recursive least squares treats the previous estimate as a measurement. The Kalman filter adds a model of the motion and repeats two steps. The prediction transforms the estimate and the covariance to the time of the next measurement. The update corrects the prediction with the innovation and the Kalman gain.
[recap.2 | normal | NFBP §1.1.3, pp. 3–4; §1.1.5, p. 6]
The gain minimises the trace of the covariance and doesn't depend on the measured values. The short covariance update is only valid for this gain. The covariance is only as good as the model, so the innovations have to be tested with real data.
[recap.3 | normal | -]
In the lesson you implement prediction, update and the Joseph form, combine them into a filter, and compare it with batch least squares. On paper you derive the optimal gain and the covariance for an arbitrary gain for a single state. After that, the matrix equations have the same structure.
[recap.4 | normal | -]
This lecture used given matrices F and Q. Real models are differential equations with continuous noise. The next lecture shows how the transition matrix and the process noise covariance are calculated from them, and how the units of noise densities in datasheets are converted.
