# m05.L4 Tuning, consistency and smoothing

## open | Introduction
[open.1 | normal | Chen et al. 2018, §II.A, p. 2]
This lecture treats the verification and the tuning of a Kalman filter. A filter always supplies an estimate and a covariance, even if its model is wrong. We therefore need tests that compare the covariance with the real errors, a systematic way to select the noise parameters, and a method that uses all data after a test or a flight.
[open.2 | normal | NFBP §9.1, p. 93]
Other functions of the spacecraft depend on this covariance. A collision avoidance function calculates safety distances from it. The filter itself uses it to reject measurements with a large error. If the covariance is too small, both functions make wrong decisions, although every single value of the estimate looks plausible.
[open.3 | normal | -]
The example is the approach of a servicing satellite from lecture two. The state consists of the distance and the velocity. The approach starts at two hundred metres, and a range finder with a standard deviation of one metre measures every ten seconds. Unknown accelerations change the velocity by five millimetres per second in each step.
[open.4 | normal | - | pause]
We assume the equations of the Kalman filter and the calculation of the process noise from the previous lecture. The steady-state variance of a random walk is your derivation on paper. The lecture explains the balance behind it and shows numerical results, but not this formula.
[open.5 | normal | - | pause]
The lecture has eight sections. We define consistency and then two test values, one for the estimation error and one for the innovation. Section four shows how wrong noise parameters appear in these tests, and section five describes the tuning. Then follow divergence and observability. The last two sections cover the steady state and smoothing.
[open.6 | key | -]
After this lecture you can define the consistency of a filter, evaluate a Monte Carlo simulation with statistical limits, monitor a filter with its innovations in flight, and tune the noise covariances in a systematic order. You can also recognise divergence and unobservable states, and decide when a smoother is useful.

## cons | 1 · Consistency
[cons.1 | normal | Chen et al. 2018, §II.A, p. 2, Eqs. (11)–(12)]
A filter is called consistent if its statistics agree with reality. There are two conditions for the estimation error. Its mean is zero, so the filter has no systematic error. And the covariance of the real errors is equal to the covariance P that the filter calculates.
[cons.2 | normal | Chen et al. 2018, §II.A, p. 2, Eqs. (13)–(15)]
The third condition concerns the innovations, the differences between the measured and the predicted values. They have a mean of zero, the calculated covariance S, and they are white. The filter has then used all the information in the measurements, and the next innovation can't be predicted from the previous ones.
[cons.3 | normal | -]
Consistency isn't the same as accuracy. A filter with a poor sensor can have large errors and still be consistent, because its covariance is also large. A second filter can have small errors and a covariance that is far too small. For the system, the first filter is the safer one, because its error budget is valid.
[cons.4 | normal | Chen et al. 2018, §II.A, p. 2]
If the structure of the system and all four matrices, F, H, Q and R, are known exactly, the Kalman filter is automatically consistent. In a real project this is never the case. Accelerations are unknown, sensors have offsets, and nonlinear models are linearised. Consistency therefore has to be demonstrated by a test.
[cons.5 | normal | -]
A single error can't provide this evidence. An error of one metre with a standard deviation of half a metre occurs in about five percent of all cases, also in a correct filter. The conditions are statements on averages, so the test needs many errors, either from many simulated runs or from a long series of measurements.
[cons.6 | normal | -]
The state has several components with different units, in our case metres and metres per second, and their errors are correlated. Testing each component separately ignores the correlation. We need one number for the complete error, without units, whose distribution is known if the filter is correct.
[cons.7 | key | Chen et al. 2018, §II.A, p. 2, Eqs. (11)–(15)]
A filter is consistent if the errors have a mean of zero, if their covariance is equal to the calculated P, and if the innovations are white with the calculated covariance S. It is a property of the statistics and not of a single estimate.

## nees | 2 · Normalised estimation error
[nees.1 | normal | Chen et al. 2023, §III.A, p. 6, Eq. (7)]
The first test value is the normalised estimation error squared, abbreviated NEES. The error is the true state minus the estimate. The value is the transposed error, times the inverse of P, times the error. For a single state, this is the squared error divided by the variance.
[nees.2 | normal | Chen et al. 2023, §III.A, p. 6, Eqs. (9)–(10)]
The meaning follows from a transformation. A square root of the inverse covariance converts the error into independent components, each with a variance of one. This step is called whitening. The NEES is the sum of the squares of these components. It measures the length of the error in units of the expected standard deviation.
[nees.3 | normal | Chen et al. 2023, §III.A, p. 6, Eqs. (10)–(11)]
The sum of n squared independent normal variables has a chi-square distribution with n degrees of freedom. Its mean is n. For a consistent filter, the average NEES is therefore equal to the number of states. This result doesn't depend on the units, the sensor or the mission.
[nees.4 | normal | -]
The figure shows this distribution for the two states of the approach. Small values are most frequent, but the distribution has a long tail. Five percent of all values are larger than six. A single large value is therefore no proof of an error, and we have to average.
[nees.5 | normal | Chen et al. 2018, §II.B, pp. 2–3, Eq. (20)]
The true state is only known in a simulation. In a Monte Carlo simulation, the scenario is repeated many times. Each run has new initial errors, new process noise and new measurement noise, with the covariances that the filter assumes. At every time step, the NEES is averaged over all runs.
[nees.6 | normal | Chen et al. 2023, §III.B, p. 7, Eqs. (12)–(14)]
The average of a finite number of runs is still random. The chi-square distribution gives limits for it with a chosen probability, usually ninety-five percent. For two states and two hundred runs, the limits are one point seven three and two point two nine. More runs make the interval narrower and the test more sensitive.
[nees.7 | normal | Chen et al. 2023, §III.B, p. 7, Eq. (14)]
This is the result for the approach with the correct filter. The average NEES is within the limits in fifty-seven of the sixty time steps. Three values are outside, which is five percent and corresponds to the probability that we have chosen. The covariance of this filter is confirmed.
[nees.8 | normal | -]
In the implementation, the inverse of P isn't calculated explicitly. A linear system of equations is solved instead, which is more accurate if P is badly conditioned. The random numbers are generated from a stored seed, so every run can be repeated and a conspicuous run can be examined afterwards.
[nees.9 | key | Chen et al. 2023, §III, pp. 6–7, Eqs. (7), (11)–(14)]
The NEES compares the error with the covariance P. Its mean is the number of states. Average it over many simulated runs and compare it with the limits of the chi-square distribution. It needs the true state.

## nis | 3 · Normalised innovation
[nis.1 | normal | Chen et al. 2023, §III.A, p. 6, Eq. (8); NFBP §9.1, p. 93, Eqs. (9.1)–(9.2)]
The second test value uses the innovation instead of the estimation error. The normalised innovation squared, abbreviated NIS, is the transposed innovation, times the inverse of its covariance S, times the innovation. All these quantities are available in the filter. The true state isn't necessary.
[nis.2 | normal | Chen et al. 2023, §III.A, p. 6, Eq. (11); NFBP §9.1, p. 93]
For a consistent filter, the NIS also has a chi-square distribution. The number of degrees of freedom is the number of measured values, not the number of states. For our range finder it is one, so the average has to be close to one.
[nis.3 | normal | Chen et al. 2018, §II.B, p. 2, footnote 1]
In flight there is only one run. The average over many runs is replaced by the average over time. This is permitted because the innovations of a consistent filter are independent of each other. For one approach with sixty measurements, the limits for ninety-five percent are zero point six eight and one point three nine.
[nis.4 | normal | Chen et al. 2018, §II.A, p. 2, Eq. (15)]
The average says nothing about the order of the innovations. The second test is therefore their correlation in time. We calculate the correlation between neighbouring innovations. For sixty values and a correct filter, it should be between minus and plus zero point two five with a probability of ninety-five percent.
[nis.5 | normal | NFBP §9.1, p. 93]
The same quantity protects the filter against outliers. Before each update, the NIS of the new measurement is compared with a threshold, and a measurement above the threshold is rejected. This function is called measurement editing or gating. A threshold of nine for one measured value corresponds to three standard deviations.
[nis.6 | normal | NFBP §9.1, p. 93]
NASA recommends that every type of measurement has a setting that can be changed by command. Accept uses the test. Inhibit rejects the measurements in any case, for example after the failure of a sensor. Force uses them regardless of the test. We will see in section six why the third setting is necessary.
[nis.7 | normal | -]
The NIS has one important limitation. It only contains errors that are visible in the measurements. If the range finder has a constant offset, the filter estimates a distance with the same offset. The predicted and the measured values agree again, and the innovations are normal. We calculate this case in the next section.
[nis.8 | key | Chen et al. 2023, §III.A, p. 6, Eqs. (8), (11); Chen et al. 2018, §II.A, p. 2, Eq. (15)]
The NIS compares the innovation with its covariance S. Its mean is the number of measured values. It is available in flight, and together with the correlation of the innovations it monitors the filter during operation.

## err | 4 · Effect of wrong noise covariances
[err.1 | normal | -]
We now change the parameters of the filter on purpose and leave the simulated reality unchanged. Each case is simulated with two hundred runs. All averages are calculated after the first two hundred seconds, when the effect of the initial covariance has disappeared. The reference is the correct filter with a NEES of two and a NIS of one.
[err.2 | normal | Chen et al. 2023, §III.B, p. 7]
First, the filter assumes a process noise that is too small. The assumed standard deviation of the velocity change is one instead of five millimetres per second. The average NEES rises to twenty-five. The filter is overconfident, which the literature also calls optimistic. Its covariance is too small compared with the real errors.
[err.3 | normal | -]
The calculated standard deviation of the distance is zero point three six metres, and the real error is zero point eight five metres. The filter with the correct process noise reaches zero point five two metres. The wrong parameter has therefore two effects. The estimate is less accurate, and the filter reports a better accuracy than before.
[err.4 | normal | Chen et al. 2023, §III.B, p. 7]
In the opposite case, the assumed process noise is five times too large. The average NEES falls to one point zero. The filter is underconfident or pessimistic. The error of the velocity increases from thirteen to twenty-two millimetres per second, because the filter follows the noise of every measurement. The calculated standard deviation is forty-three.
[err.5 | normal | -]
The innovations show the same faults with a smaller effect. With too little process noise, the average NIS is one point seven, and neighbouring innovations have a correlation of plus zero point three. The filter corrects too slowly, so the same error appears again in the next innovation. With too much process noise, the correlation is negative.
[err.6 | normal | -]
A wrong measurement noise has a different signature. If the assumed standard deviation of the range finder is half the real one, the NIS rises to three point seven, but the correlation remains small. If it is twice the real one, the NIS falls to zero point three. The two test values together help to separate Q and R.
[err.7 | normal | -]
The last case is the range finder with a constant offset of three metres. The average NEES is fifty-nine, and the calculated standard deviation is still half a metre. But the NIS is one point zero, and the innovations are white. No test with the innovations can detect this fault. It needs an independent sensor or a calibration.
[err.8 | normal | -]
A single flight has much less statistical power than two hundred simulated runs. With sixty measurements, the two innovation tests detect the process noise that is five times too small in only six of ten flights. In-flight monitoring therefore supplements the simulation and doesn't replace it.
[err.9 | key | Chen et al. 2023, §III.B, p. 7]
A value above the limits means that the filter is overconfident, a value below the limits that it is pessimistic. The correlation of the innovations helps to separate the process noise from the measurement noise. Constant sensor offsets remain invisible in the innovations.

## tune | 5 · Tuning procedure
[tune.1 | normal | M&C §12.3.7.4, p. 469]
Tuning means that the parameters of the filter are adjusted until it reaches the required performance. It is necessary because the noise of real systems isn't exactly known and isn't exactly white. Without a procedure, it becomes a search with many parameters and no clear end. We describe a sequence in four steps.
[tune.2 | normal | Chen et al. 2023, §IV.A, p. 8]
Step one is the measurement noise R. It is a property of the sensor and can be measured in the laboratory, independently of the filter. It is then held fixed. Laboratory data have limits, because the conditions in space are different. For example, the offset of an inertial sensor changes with its temperature.
[tune.3 | normal | M&C §12.3.7.1, p. 463; NFBP §2.2.3, p. 17]
Step two is a first value for the process noise Q. It is derived from the physics, for example from the expected disturbance torques or the drift of a gyro, and converted with the method of the previous lecture. The process noise also has to compensate for errors of the model, so it is usually larger than the physical noise.
[tune.4 | normal | Chen et al. 2023, §IV.A, p. 8, Eq. (14)]
Step three is the Monte Carlo simulation. The process noise is adjusted until the average NEES and the average NIS are within their limits. The simulation should contain effects that the filter doesn't model, for example offsets, delays and nonlinear dynamics. If simulation and filter use identical models, the test only verifies the code.
[tune.5 | normal | Chen et al. 2018, §II.B, p. 2]
Step four uses real data from tests or from the flight. The NIS and the correlation of the innovations are calculated from recorded measurements, without any truth. If they differ from the simulation, the sensor model or the dynamics is wrong. The covariance shouldn't be scaled until the cause is known.
[tune.6 | normal | Chen et al. 2018, §II.B, p. 3]
Manual tuning needs many simulations if the filter has several noise parameters. Automatic methods use an optimiser that searches for the parameters with the best consistency. The papers behind this lecture use Bayesian optimisation for this purpose. The objective remains the same. Only the search is automated.
[tune.7 | normal | -]
It is often not sufficient to look at the average over all states. A filter can be overconfident in the velocity and pessimistic in the distance, and both effects cancel in the sum. In a review, the NEES should therefore also be given for groups of states, for example position, velocity and sensor offsets.
[tune.8 | key | Chen et al. 2023, §IV.A, p. 8; NFBP §2.2.3, p. 17]
Determine R from sensor data and a first Q from the physics. Adjust Q with Monte Carlo simulations that contain realistic model errors, and confirm the result with recorded measurements. Document the reason for every value.

## div | 6 · Divergence
[div.1 | normal | M&C §12.3.3, p. 454; NFBP §4.1, p. 34]
Divergence means that the real error grows while the calculated covariance stays small. The mechanism is a feedback. A small covariance leads to a small gain. With a small gain, the filter gives little weight to new measurements, so an error of the model isn't corrected any more.
[div.2 | normal | NFBP §4.1, pp. 33–34]
This problem was known when the navigation of the Space Shuttle was developed. Large initial errors were combined with very precise measurements, and the measurement equations were nonlinear. The covariance decreased faster than the real error, and the filter began to ignore new measurements although the residuals were large.
[div.3 | normal | NFBP §4.1, pp. 33–34]
The solution was called underweighting. The measurements get less weight than the optimal gain would give them, so the covariance decreases more slowly. The method isn't derived from an optimality criterion, but it was used successfully on the Space Shuttle and on the first test flight of the Orion spacecraft.
[div.4 | normal | -]
Our example shows a similar effect with a manoeuvre. After five minutes, a thruster changes the velocity by zero point three metres per second, and the filter isn't informed. Without gating, the error of the distance rises to five metres, and the following measurements correct it within a few minutes.
[div.5 | normal | -]
With gating, the result is completely different. The NIS of the measurements after the manoeuvre is far above the threshold of nine. The filter rejects twenty-eight of the remaining thirty measurements, although all of them are correct. At the end the error is eighty-three metres, and the calculated standard deviation is less than six metres.
[div.6 | normal | NFBP §9.1–§9.2, p. 93]
Several measures prevent this failure. Known manoeuvres are given to the filter as an input, with additional process noise for the uncertainty of the thrust. The software counts consecutive rejections and raises an alarm. And the operators can force the use of measurements or initialise the filter again. NASA recommends to plan these functions from the beginning.
[div.7 | key | NFBP §4.1, pp. 33–34; §9.1, p. 93]
A covariance that is too small leads to a small gain, to rejected measurements and to divergence. Provide sufficient process noise, report manoeuvres to the filter, count the rejected measurements, and plan a method to restart the filter.

## obs | 7 · Observability
[obs.1 | normal | Åström and Murray §8.1, pp. 8-2 to 8-3, Theorem 8.1]
Tuning can't solve every problem. Some states can't be determined from the available measurements, no matter how the filter is adjusted. A linear system is observable if its state can be calculated from the inputs and outputs over a finite time. This property depends only on F and H, not on the noise.
[obs.2 | normal | NFBP §1.1.3, p. 4, Eq. (1.25); Åström and Murray §8.1, p. 8-3, Eq. (8.4)]
For constant matrices there is a simple test. The rows of H, H F, H F squared and so on, up to the power n minus one, are combined in the observability matrix. Each block describes what one of the following measurements says about the state at the beginning. The system is observable if this matrix has the full rank n.
[obs.3 | normal | Åström and Murray §8.1, p. 8-3, proof of Theorem 8.1]
If the rank is smaller, there are directions in the state space that produce no output at all. They form the null space of the matrix. Two states that differ only in such a direction give exactly the same measurements. Better accuracy or more measurements of the same kind don't change this.
[obs.4 | normal | M&C §5.6.1, p. 213, Eq. (5.140)]
A well known example from attitude determination is a single reference vector, such as the direction to the Sun. It determines two of the three angles. A rotation about this direction leaves the measurement unchanged, so it isn't observable at this moment. The information matrix has an eigenvalue of zero in this direction.
[obs.5 | normal | M&C §5.6.1, p. 213, Eq. (5.141)]
A second vector in a different direction makes the attitude observable. The separation between the two vectors is important. If they are five degrees apart, the uncertainty in the weakest direction is sixteen times larger than for ninety degrees. The rank test gives the same positive answer in both cases, although the difference is large in practice.
[obs.6 | normal | -]
For this reason, the singular values of the observability matrix are more useful than its rank. The states should be scaled first, otherwise the result depends on the units. A very small singular value marks a direction that is formally observable but practically unknown. The covariance from a simulation gives the same information in physical units.
[obs.7 | normal | M&C §12.3.7.4, p. 469; §12.3, p. 450]
Observability can change during a mission. It depends on the geometry of the sensors, on eclipses and on manoeuvres, so it must be checked along the complete orbit. For attitude filters, a gyro and the motion of the satellite connect measurements from different times, and this can replace a second sensor.
[obs.8 | normal | NFBP §2.3.2, p. 27]
There are three solutions for an unobservable state. Add a measurement that contains it. Change the motion, so that the measurements depend on it. Or treat it as a consider state. The filter then doesn't estimate this state, but its uncertainty is included in the covariance, so the filter doesn't become overconfident.
[obs.9 | key | NFBP §1.1.3, p. 4, Eq. (1.25); §2.3.2, p. 27]
Observability is a property of F and H and can't be improved by tuning. Check the rank and also the size of the singular values. Unobservable states need an additional measurement, a different motion or the treatment as consider states.

## smooth | 8 · Steady state and smoothing
[smooth.1 | normal | M&C §12.3.7.1, p. 466, Eqs. (12.131)–(12.133)]
In every step, the prediction increases the covariance and the measurement decreases it. For constant matrices, both effects reach a balance. The covariance before the update is then the solution of the discrete algebraic Riccati equation, and the gain is constant. For the approach, this state is reached after eighteen measurements, or three minutes.
[smooth.2 | normal | NFBP §1.1.3, p. 4; M&C §12.3.7.1, p. 466]
The steady state is useful in the design. It shows the accuracy that can be reached with a sensor before a filter exists. A small processor can store the constant gain and omit the covariance. This is only valid if the system doesn't change with time, and if no measurement is missing.
[smooth.3 | normal | M&C §12.3.7.3, p. 468]
A filter uses only the measurements up to the present. After a test or a flight, the later measurements are also available, and they contain information about the earlier states. A smoother uses all of them. The most common type is the fixed-interval smoother, which processes a complete recorded interval.
[smooth.4 | normal | M&C §12.3.7.3, p. 468, Eqs. (12.138)–(12.139)]
The method of Rauch, Tung and Striebel has two passes. The forward pass is the normal Kalman filter, and it stores the estimates and covariances before and after every update. The backward pass starts at the last estimate. In each step it corrects the filtered estimate with the difference between the smoothed and the predicted next state.
[smooth.5 | normal | M&C §12.3.7.3, p. 468, Eq. (12.139)]
The gain of the backward pass contains the covariances of the filter, and the measurements aren't needed again. The covariance of the smoother is never larger than the covariance of the filter. At the last time step both are equal, because there are no later measurements.
[smooth.6 | normal | -]
For the approach, the standard deviation of the distance decreases from zero point five two to zero point two eight metres. The standard deviation of the velocity is halved, from thirteen to six millimetres per second. The errors of the two hundred simulated runs confirm these values, and the average NEES of the smoother is two.
[smooth.7 | normal | NFBP Ch. 10, p. 95; M&C §12.3.7.3, p. 468]
A smoother can't be used in a control loop, because it needs future measurements. Its applications are the reconstruction of a trajectory on the ground, the calibration of sensors, and the tuning of the filter. The smoothed trajectory of a flight is often the best available substitute for the truth.
[smooth.8 | normal | NFBP Ch. 10, p. 95]
A smoother doesn't correct a wrong model. In our example, the constant offset of three metres is still three metres after smoothing. For a constant state, the smoother returns only the last estimate of the filter. Only states that are influenced by process noise benefit from the later measurements. The consistency tests are therefore also necessary for the smoother.
[smooth.9 | key | M&C §12.3.7.3, p. 468, Eqs. (12.138)–(12.139)]
With constant matrices, covariance and gain reach a steady state. The smoother combines a forward and a backward pass and uses all measurements of an interval. It is more accurate than the filter, but it is only available afterwards.

## recap | Summary
[recap.1 | normal | Chen et al. 2023, §III, pp. 6–7, Eqs. (7)–(14)]
A filter has to prove that its covariance is correct. The NEES tests the estimation error in Monte Carlo simulations, the NIS tests the innovations, also in flight. Both have a chi-square distribution, which gives the limits for the averages. The innovations must also be white.
[recap.2 | normal | NFBP §4.1, pp. 33–34; §2.3.2, p. 27]
A covariance that is too small is the more dangerous fault, because it leads to rejected measurements and divergence. R comes from sensor data, Q from the physics and from the simulation with realistic model errors. Offsets and unobservable states can't be repaired by tuning.
[recap.3 | normal | -]
In the lesson you implement both test values, the limits, the observability matrix and the smoother. You repeat the Monte Carlo test with your own filter. On paper you derive the steady-state variance for a random walk, and you compare it with the converged covariance of your code.
[recap.4 | normal | -]
This is the end of module five. You now have a complete and tested linear filter. Real navigation systems are nonlinear, because they measure ranges, angles and directions. Module six starts with the extended Kalman filter, which linearises the model at the current estimate, and with the errors that this approximation causes.
