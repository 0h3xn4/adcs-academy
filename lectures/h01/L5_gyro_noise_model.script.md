# h01.L5 Gyro noise model

## open | Introduction

[open.1 | normal | labs, Module 5, "Why this lab"]
This video derives a simulation model of a gyroscope from its Allan deviation, and it verifies that the model reproduces the statistics of the real sensor. It's the subject of the lab in Module five, and it uses the static record of the previous lab.

[open.2 | normal | labs, Module 5, "Why this lab"]
The model has two users. The first one is the simulation, in which the filter and the controller are tested. The second one is the Kalman filter itself. It contains the same noise parameters in its process noise matrix, so a wrong parameter leads to a wrong statement about the accuracy.

[open.3 | normal | labs, Module 5, "Safety" and "Data"]
We assume that you know the three slopes of the Allan deviation from the previous video, and the state equation of a Kalman filter. The lab is an analysis at the computer, and it needs no new hardware. The curves in this video are simulated. The derivation of the discrete noise isn't shown, because it's part of your report.

[open.4 | normal | - | pause]
The video has seven sections. They cover the purpose of the model, its structure, the discretisation of the noise, the Monte Carlo comparison with the measurement, the interpretation of deviations, the limits of validity, and the transfer to the Kalman filter.

[open.5 | key | labs, Module 5, "Acceptance criteria"]
After this video, you can state the equations of a gyroscope model and the meaning of each term, plan a Monte Carlo comparison that is statistically sound, assign a deviation to a cause, and list the quantities that the filter needs, together with their verification.

## why | 1 · Purpose of a sensor model

[why.1 | normal | -]
A static record of three hours could be used directly in the simulation. However, one record is one realisation of a random process. If the filter is tested one hundred times with the same record, it's tested against one case. The result has no statistical significance, and a tuning on this record adapts the filter to its particular noise.

[why.2 | normal | -]
A model generates any number of independent realisations with the same statistics. That's the basis for a Monte Carlo analysis. The parameters can also be varied, for example with twice the noise, to determine the margin of the design. The real sensor doesn't offer this.

[why.3 | normal | -]
The second reason is more fundamental. The covariance matrix of a Kalman filter is propagated with the assumed noise, and not with the measured one. The filter computes how accurate it is, based on the model. If the model is wrong, the reported accuracy is wrong as well.

[why.4 | normal | Chen et al. 2018, §II.B, p. 3]
If the assumed process noise is too small, the filter becomes overconfident. It trusts its prediction too much and ignores valid measurements. If it's too large, the filter is pessimistic, and it passes the measurement noise into the estimate. In both cases, the output looks smooth and plausible.

[why.5 | normal | -]
The effect can be computed for a filter with one axis. The example uses the noise of our gyroscope, and an angle measurement of one hundredth of a degree in every second. With correct parameters, the standard deviation of the angle is five thousandths of a degree, and the filter reports the same value.

[why.6 | normal | -]
If N is ten times too small, the filter reports half of this value, and the actual error is fifty percent larger. The filter is then three times worse than its own statement. If K is ten times too small, the bias error is seven times larger than reported. No measured signal shows this difference directly.

[why.7 | key | -]
The model describes the statistics of the sensor, and not one record. The simulation uses it for independent test cases, and the filter uses the same parameters for its covariance.

## mod | 2 · Structure of the model

[mod.1 | normal | M&C §4.7.1, p. 143, Eq. (4.31a)]
The standard model has two equations per axis. The first one is the output equation. The measured rate is the true rate, plus the bias, plus white noise. In the record at rest, the true rate is practically zero, so only the two error terms remain.

[mod.2 | normal | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32)]
The white noise has no memory. Its value at one instant contains no information about any other instant. Its strength is described by a spectral density, and the square root of this density is N, the angle random walk of the last video.

[mod.3 | normal | M&C §4.7.1, p. 143, Eq. (4.31b)]
The second equation describes the bias. Its time derivative is also white noise, with the density K squared. The bias is therefore an integrated white noise, a random walk. It has no preferred value, and its variance increases without limit.

[mod.4 | normal | -]
The effect of K is shown with numbers. In our simulated example, K is two times ten to the minus five degrees per second, per square root second. After one hour, the standard deviation of the bias change is sixty times larger, so it's about one thousandth of a degree per second. If this bias isn't tracked, it alone turns the attitude by four degrees in the next hour.

[mod.5 | normal | labs, Module 5, "Model"; Hu et al. 2026, §3, pp. 5–6, Eqs. (16)–(17)]
The bias instability, which is the third parameter of the Allan deviation, doesn't appear in these two equations. With N and K only, the curve has a narrow minimum. If the measured curve has a wide flat region, the model underestimates the errors there. For this case, the lab offers an optional third term.

[mod.6 | normal | -]
The two parameters also fix the position of the minimum, which is the square root of three, multiplied by N, and divided by K. This gives a first check of the fit. If the computed position and the minimum of the measured curve differ clearly, either a parameter is wrong, or a third process is present.

[mod.7 | normal | Hu et al. 2026, §3, pp. 5–6, Eqs. (17)–(20)]
The exact process behind a flat region is flicker noise, and it can't be written as a state equation of finite order. The usual approximation is a first order Gauss Markov process. It's a random walk with a restoring term, so its variance remains finite. It has a correlation time and a driving noise.

[mod.8 | normal | Hu et al. 2026, §3, p. 6]
A published example is an industrial inertial unit, the A D I S one six four six five. For two axes of its gyroscope, the authors read a bias instability of three degrees per hour, and they chose a correlation time of one hundred and six seconds. They also point out that this choice is uncertain, and that it needs tuning.

[mod.9 | normal | -]
The model isn't extended until it follows every detail of the measured curve, because a part of the detail is random. It belongs to this record, and it won't appear in the next one. Every additional term adds parameters that have to be identified, and every state in the filter costs computing time. The right choice is the smallest model that explains the data within their confidence interval.

[mod.10 | key | labs, Module 5, "Model"]
White noise and a bias random walk are the standard model. A Gauss Markov process is added if the measured curve has a wide flat region. The complexity is limited by what the data can support.

## disc | 3 · Discretisation of the noise

[disc.1 | normal | -]
The two equations are continuous in time, and the simulation works with discrete steps. For the deterministic part, this is a routine task. For the noise, it's the most frequent source of errors in this lab.

[disc.2 | normal | -]
The parameters N and K are densities. They're properties of the sensor, and they don't depend on your program. A random number generator requires a standard deviation per sample, and this quantity does depend on the step size.

[disc.3 | normal | -]
Consider the same standard deviation at one thousand hertz and at one hundred hertz. In one second, the first simulation averages one thousand independent samples, and the second one only one hundred. The average over one second is noisier in the second case, by the square root of ten. That's a factor of three point two in N, although no parameter was changed.

[disc.4 | normal | labs, Module 5, task 5]
The standard deviation of a sample therefore has to be scaled with the step size, so that the density remains constant. The increments of the bias need a scaling as well, and it goes in the opposite direction. Both rules are given in the text of the lab.

[disc.5 | normal | labs, Module 5, "Review"]
How they follow from the continuous model is a question in the review, so the derivation stays with you. Section four point seven of Markley and Crassidis is the reference. A useful check is the limit. The derivation has to state what happens to each quantity if the step size approaches zero.

[disc.6 | normal | labs, Module 5, "Rules" and task 3]
The units support this check. In SI units, N has the unit radians per square root second, and K has radians per second to the power of three halves. If you multiply by the correct power of the step size, the result is a rate in radians per second. Every other combination fails this test.

[disc.7 | normal | -]
The magnitudes provide a second check. The datasheet value of our gyroscope is four point nine times ten to the minus five radians per square root second. A value around one thousandth indicates that the conversion from degrees to radians is missing.

[disc.8 | normal | -]
The third check compares the simulation with a closed form solution. Simulate only the white noise, and integrate it for one minute. Over many runs, the standard deviation of the angle must be N, multiplied by the square root of sixty seconds. With the datasheet value, that's two hundredths of a degree.

[disc.9 | key | labs, Module 5, "Rules" and task 5]
N and K are independent of the step size, but the standard deviation per sample isn't. The implementation is verified with the units, with the magnitudes, and with the integrated angle after a fixed time.

## mc | 4 · Monte Carlo comparison

[mc.1 | normal | -]
The model now generates a record of three hours. Its Allan deviation is drawn over the measured one. On the left side, the curves agree. On the right side, they differ by a factor of two point five.

[mc.2 | normal | -]
This comparison can't show whether the model is wrong. At long cluster times, only a few independent clusters exist, so each curve has a large random error there. The comparison is made between one realisation and another one. Even two records of the same real sensor would differ.

[mc.3 | normal | labs, Module 5, tasks 5 and 6]
For this reason, the lab requires twenty independent realisations with identical parameters. Each one has the same length and the same sampling rate as the measurement. The result is a set of twenty curves, and its spread shows the statistical uncertainty.

[mc.4 | normal | -]
In our simulation, the values at one second range from two point seven seven to two point eight four thousandths of a degree per second. That's a spread below three percent. At eighteen minutes, the largest value is more than twice the smallest. The parameters are the same in all runs.

[mc.5 | normal | labs, Module 5, task 6]
From these curves, an envelope is computed. For each cluster time, it's the range between the fifth and the ninety fifth percentile, and the measured curve is drawn over it. The question then becomes precise. It's whether the measured curve is compatible with a realisation of this model.

[mc.6 | normal | -]
The number of twenty can be justified. For independent values, the probability that a new value lies between the smallest and the largest of twenty is nineteen divided by twenty one, so ninety percent. The number is just large enough for an envelope of ninety percent. A narrower error probability needs more runs.

[mc.7 | normal | labs, Module 5, task 6]
One condition is essential. The measured and the simulated records are processed with the same function and the same cluster times. If the function has a small bias, for example at long cluster times, then it affects both sides equally, and the comparison remains valid.

[mc.8 | key | labs, Module 5, tasks 5 and 6]
The measurement is compared with the distribution of the model, and not with a single run. The comparison uses twenty realisations, an envelope from the fifth to the ninety fifth percentile, and the same processing for both.

## diag | 5 · Interpretation of deviations

[diag.1 | normal | -]
The comparison has four typical results. In the first one, the measured curve lies inside the envelope, and a few points are outside.

[diag.2 | normal | -]
This is the expected result for a correct model. An envelope of ninety percent excludes one point in ten on average. Neighbouring points are correlated, so the excursions occur in groups. A curve that is always in the centre would be suspicious.

[diag.3 | normal | -]
In the second case, the measured curve rises at long cluster times, and the envelope continues to fall. The rate random walk is responsible. K is too small, or it's missing. Without this term, our simulated gyroscope at eighteen minutes is better than the reference by more than a factor of two. A filter with this model would trust an old bias estimate for too long.

[diag.4 | normal | -]
In the third case, the measured curve runs parallel to the envelope, but below it, over the complete left side. Then N is too large. With a factor of two in N, almost ninety percent of the points are outside. So the test detects a wrong N very reliably.

[diag.5 | normal | labs, Module 5, task 4]
In the fourth case, the deviation is limited to very short cluster times. The lab asks you to relate this range to a setting of the sensor from Module three. Your configuration record contains the necessary value, and the explanation belongs in your report.

[diag.6 | normal | labs, Module 5, "Acceptance criteria"]
If a deviation remains without an obvious explanation, the parameters may not be adjusted until the curve fits. The acceptance criterion is clear. Either the curve is inside the envelope, or the report names the cause of the excursion. An adjustment without a cause is a curve fit, and it hides an effect that will appear again in the operation.

[diag.7 | normal | -]
A deviation of a single axis is a further indication. The three axes of the sensor share the temperature, the supply and the software, but not the mechanical element. An excursion in all axes at the same cluster time points to the environment or to the processing. An excursion in one axis points to the sensor itself.

[diag.8 | normal | -]
A cause must be testable. If the temperature is suspected, check the temperature channel for this period, or repeat the measurement in a stable environment. If the deviation disappears, the hypothesis is supported. This is the same procedure as for an anomaly in a satellite test.

[diag.9 | key | labs, Module 5, "Acceptance criteria"]
A deviation at long cluster times points to K, a parallel shift on the left points to N, and short cluster times point to the configuration of the sensor. Every remaining excursion needs a testable cause.

## lim | 6 · Limits of validity

[lim.1 | normal | -]
The model is now verified for a sensor at rest, at a constant temperature. Before it's used for a vehicle in flight, the missing effects have to be listed.

[lim.2 | normal | -]
Three effects are missing. Scale factor errors and misalignment produce an error that is proportional to the rate, so they're invisible at rest. The vibration of the motors increases the noise, and it can shift the bias. And the temperature changes in flight, while it was constant in the test.

[lim.3 | normal | -]
The effect of the scale factor can be estimated. Assume an error of half a percent. During a slew of ninety degrees, it produces an attitude error of almost half a degree. The white noise contributes only a few hundredths of a degree in the same minute. For an agile vehicle, the static noise parameters are therefore not the dominant term.

[lim.4 | normal | -]
The static model remains useful, because it's the lower limit of the error. If the noise in flight is five times larger, the additional part comes from the vehicle, and not from the sensor. That gives a clear direction for the investigation, for example the damping of the board or the balance of the propellers.

[lim.5 | normal | labs, Module 5, "Model"]
One error was present from the beginning, and the method doesn't show it. The constant bias after power on cancels in the Allan variance. It has to be treated separately, as the initial uncertainty of the bias state in the filter. For our sensor, the datasheet allows half a degree per second.

[lim.6 | normal | labs, Module 5, task 3]
The lab also asks for a comparison with the datasheet. If the values differ, first check the units. If the units are correct, consider the conditions. The datasheet gives a typical value for the product, measured by the manufacturer. Your value describes one device on one board.

[lim.7 | normal | -]
For the filter, use the measured value of your device. In a flight project, a margin is added, because the sensor ages, and because the environment in orbit differs from the laboratory. The size of this margin is a design decision, and it's documented as one.

[lim.8 | plain | -]
A correct statement in the report contains the scope. The model is valid at rest, in the temperature range of the test, and for cluster times up to one tenth of the record.

## qd | 7 · Transfer to the Kalman filter

[qd.1 | normal | M&C §6.3, pp. 263–264; labs, Module 5, task 7]
The last step is the interface to the filter in Module six. For a single axis, the state has two elements, the angle and the bias. The angle is propagated with the measured rate, minus the estimated bias.

[qd.2 | normal | -]
Between two steps, the uncertainty of both states increases. The white noise enters the angle, and the driving noise enters the bias. These are two sources, but the process noise matrix of the discrete model has more than two entries that aren't zero.

[qd.3 | normal | -]
The errors of the angle and of the bias are correlated, although their noise sources are independent. The reason is that the bias is integrated into the angle. If the bias changes during the step, a part of this change is already contained in the angle at the end of the step. The same random contribution appears in both states, and without the correlation, the filter can't estimate the bias from the angle correctly.

[qd.4 | normal | labs, Module 5, task 7]
The continuous model and the step size determine this matrix completely. In Module five, the method of Van Loan was implemented for this purpose. The inputs are the system matrix, the noise input, the densities and the step size. The output is the discrete process noise, in the lectures called Q d.

[qd.5 | normal | labs, Module 5, task 7 and "Acceptance criteria"]
For the single axis, the integral can also be solved by hand. The lab requires both, and they must agree with a relative error of ten to the minus twelve. That's close to the resolution of double precision, so an approximation isn't accepted as a match.

[qd.6 | normal | -]
The derivation by hand is an independent verification. An error in the function, for example a wrong transposition, doesn't appear in the derivation. In addition, the closed form shows how each entry depends on the step size, and this determines which terms may be neglected on a small processor.

[qd.7 | normal | labs, Module 5, task 7]
The result is delivered as a configuration file. Per axis, it contains the parameters with their units. The filter reads this file, and the numbers aren't written into the source code. If the sensor is replaced, a new measurement updates the file, and the software remains unchanged.

[qd.8 | key | labs, Module 5, task 7]
N, K and the step size determine the discrete process noise. The matrix has correlated entries. It's verified by an independent derivation, and the parameters are transferred in a configuration file with units.

## recap | Summary

[recap.1 | normal | -]
The model consists of white noise and a bias random walk, with an optional Gauss Markov process. The parameters come from the Allan deviation of your own sensor.

[recap.2 | normal | -]
The densities are independent of the step size, and the standard deviation per sample is scaled. The model is verified with twenty realisations and an envelope. Every excursion needs a cause.

[recap.3 | normal | -]
The scope is limited to the sensor at rest. The initial bias, the scale factor, the vibration and the temperature in flight are additional items in the error budget.

[recap.4 | normal | -]
The procedure isn't limited to gyroscopes. The parameters are identified from a measurement, the model is simulated many times, and the distributions are compared. In a satellite project, the same steps apply to a magnetometer, to a reaction wheel or to a star tracker.

[recap.5 | plain | labs, Module 5]
The lab in Module five takes four to six hours. Begin with a table of the units, and complete the test with the integrated angle before you compare anything with the measurement.

[recap.6 | plain | -]
The next video moves the filter to the microcontroller. It covers the port from Python to C, the numerical verification against the reference, the processing time, and the test of the accuracy against a mechanical reference.
