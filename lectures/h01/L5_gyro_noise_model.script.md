# h01.L5 Gyro noise model

## open | Scope of the lab

[open.1 | normal | labs, Module 5, "Why this lab"]
This video accompanies the drone lab in Module five. In the previous lab, you recorded your gyroscope at rest and computed its Allan deviation. Now you build a simulation model from these data, and you verify that the model reproduces the statistics of the real sensor.

[open.2 | normal | labs, Module 5, "Why this lab"]
There are two users of this model. The first one is the simulation, in which you test your filter and your controller. The second one is the Kalman filter itself. It contains the same noise parameters in its process noise matrix.

[open.3 | normal | labs, Module 5, "Safety" and "Data" | pause]
The lab is an analysis at the computer, and it needs no new hardware. In this video, we look at the structure of the model, the discretisation of the noise, the comparison with the measurement, the interpretation of deviations, the limits of the model, and the transfer to the filter.

[open.4 | key | labs, Module 5, "Acceptance criteria"]
After this video, you can state the equations of a gyroscope model and the meaning of each term. You can plan a Monte Carlo comparison that is statistically sound. You can assign a deviation to a cause. And you know which quantities the filter needs, and how to verify them.

## why | Purpose of a sensor model

[why.1 | question | -]
You have a record of three hours from the real sensor. Why not use it directly in the simulation?

[why.2 | normal | -]
Because one record is one realisation of a random process. If you test the filter one hundred times with the same record, you've tested it against one case. The result has no statistical significance, and a tuning on this record adapts the filter to its particular noise.

[why.3 | normal | -]
A model generates any number of independent realisations with the same statistics. That's the basis for a Monte Carlo analysis. You can also vary the parameters, for example increase the noise by a factor of two, and determine the margin of the design. The real sensor doesn't offer this.

[why.4 | normal | -]
The second reason is more fundamental. The covariance matrix of a Kalman filter is propagated with the assumed noise, and not with the measured one. The filter computes how accurate it is, based on the model. If the model is wrong, the reported accuracy is wrong as well.

[why.5 | normal | Chen et al. 2018, §II.B, p. 3]
If the assumed process noise is too small, the filter becomes overconfident. It trusts its prediction too much and ignores valid measurements. If it's too large, the filter is pessimistic, and it passes the measurement noise into the estimate. In both cases, the output looks smooth and plausible.

[why.6 | key | -]
The model describes the statistics of the sensor, and not one record. The simulation uses it for independent test cases, and the filter uses the same parameters for its covariance.

## mod | Structure of the model

[mod.1 | normal | M&C §4.7.1, p. 143, Eq. (4.31a)]
The standard model has two equations per axis. The first one is the output equation. The measured rate is the true rate, plus the bias, plus white noise. In the record at rest, the true rate is practically zero, so only the two error terms remain.

[mod.2 | normal | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32)]
The white noise has no memory. Its value at one instant contains no information about any other instant. Its strength is described by a spectral density, and the square root of this density is N, the angle random walk of the last video.

[mod.3 | normal | M&C §4.7.1, p. 143, Eq. (4.31b)]
The second equation describes the bias. Its time derivative is also white noise, with the density K squared. So the bias is an integrated white noise, a random walk. It has no preferred value, and its variance increases without limit.

[mod.4 | normal | -]
A number shows what this means. In our simulated example, K is two times ten to the minus five degrees per second, per square root second. After one hour, the standard deviation of the bias change is sixty times larger, so about one thousandth of a degree per second. If this bias isn't tracked, it alone turns the attitude by four degrees in the next hour.

[mod.5 | question | -]
The Allan deviation gave three parameters. Where does the third one, the bias instability, appear in the model?

[mod.6 | normal | labs, Module 5, "Model"; Hu et al. 2026, §3, pp. 5–6, Eqs. (16)–(17)]
Not in these two equations. With N and K only, the curve has a narrow minimum. If your measured curve has a wide flat region, the model underestimates the errors there. For this case, the lab offers an optional third term.

[mod.7 | normal | Hu et al. 2026, §3, pp. 5–6, Eqs. (17)–(20)]
The exact process behind a flat region is flicker noise, and it can't be written as a state equation of finite order. The usual approximation is a first order Gauss Markov process. It's a random walk with a restoring term, so its variance remains finite. It has a correlation time and a driving noise.

[mod.8 | normal | Hu et al. 2026, §3, p. 6]
A published example is an industrial inertial unit, the A D I S one six four six five. For two axes of its gyroscope, the authors read a bias instability of three degrees per hour, and they chose a correlation time of one hundred and six seconds. They also point out that this choice is uncertain, and that it needs tuning.

[mod.9 | question | -]
Why not add more terms, until the model follows every detail of the measured curve?

[mod.10 | normal | -]
Because a part of the detail is random. It belongs to this record, and it won't appear in the next one. Every additional term adds parameters that have to be identified, and every state in the filter costs computing time. Select the smallest model that explains the data within their confidence interval.

[mod.11 | key | labs, Module 5, "Model"]
White noise and a bias random walk are the standard model. A Gauss Markov process is added if the measured curve has a wide flat region. The complexity is limited by what the data can support.

## disc | Discretisation of the noise

[disc.1 | normal | -]
The two equations are continuous in time, and the simulation works with discrete steps. For the deterministic part, this is a routine task. For the noise, it's the most frequent source of errors in this lab.

[disc.2 | normal | -]
The parameters N and K are densities. They're properties of the sensor, and they don't depend on your program. A random number generator requires a standard deviation per sample, and this quantity does depend on the step size.

[disc.3 | question | -]
Suppose that you use the same standard deviation at one thousand hertz and at one hundred hertz. Do both simulations represent the same sensor?

[disc.4 | normal | -]
No. In one second, the first one averages one thousand independent samples, and the second one only one hundred. So the average over one second is noisier in the second case, by the square root of ten. That's a factor of three point two in N, although no parameter was changed.

[disc.5 | normal | labs, Module 5, task 5]
Therefore, the standard deviation of a sample has to be scaled with the step size, so that the density remains constant. The increments of the bias need a scaling as well, and it goes in the opposite direction. Both rules are given in the text of the lab.

[disc.6 | normal | labs, Module 5, "Review"]
How they follow from the continuous model is a question in the review, so the derivation stays with you. Section four point seven of Markley and Crassidis is the reference. A useful check is the limit. Consider what has to happen to each quantity if the step size approaches zero.

[disc.7 | normal | labs, Module 5, "Rules" and task 3]
The units support this check. In SI units, N has the unit radians per square root second, and K has radians per second to the power of three halves. If you multiply by the correct power of the step size, the result is a rate in radians per second. Every other combination fails this test.

[disc.8 | normal | -]
Here's an example of the magnitudes. The datasheet value of our gyroscope is four point nine times ten to the minus five radians per square root second. If you obtain a value around one thousandth, you've probably forgotten the conversion from degrees to radians.

[disc.9 | normal | -]
In addition, test the simulation against a closed form solution. Simulate only the white noise, and integrate it for one minute. Over many runs, the standard deviation of the angle must be N, multiplied by the square root of sixty seconds. With the datasheet value, that's two hundredths of a degree.

[disc.10 | key | labs, Module 5, "Rules" and task 5]
N and K are independent of the step size. The standard deviation per sample isn't. Verify the implementation with the units, and with the integrated angle after a fixed time.

## mc | Monte Carlo comparison

[mc.1 | normal | -]
The model now generates a record of three hours. You compute its Allan deviation and draw it over the measured one. On the left side, the curves agree. On the right side, they differ by a factor of two point five.

[mc.2 | question | -]
Is the model wrong?

[mc.3 | normal | -]
This comparison can't answer the question. At long cluster times, only a few independent clusters exist, so each curve has a large random error there. You compare one realisation with another one. Even two records of the same real sensor would differ.

[mc.4 | normal | labs, Module 5, tasks 5 and 6]
That's why the lab requires twenty independent realisations with identical parameters. Each one has the same length and the same sampling rate as the measurement. The result is a set of twenty curves, and its spread shows the statistical uncertainty.

[mc.5 | normal | -]
In our simulation, the values at one second range from two point seven seven to two point eight four thousandths of a degree per second. That's a spread below three percent. At eighteen minutes, the largest value is more than twice the smallest. The parameters are the same in all runs.

[mc.6 | normal | labs, Module 5, task 6]
From these curves, you compute an envelope. For each cluster time, take the range between the fifth and the ninety fifth percentile, and draw the measured curve over it. The question then becomes precise. Is the measured curve compatible with a realisation of this model?

[mc.7 | normal | -]
Is a number of twenty sufficient? For independent values, the probability that a new value lies between the smallest and the largest of twenty is nineteen divided by twenty one, so ninety percent. So this number is just large enough for an envelope of ninety percent. For a narrower error probability, you'd need more runs.

[mc.8 | normal | labs, Module 5, task 6]
One condition is essential. The measured and the simulated records are processed with the same function and the same cluster times. If the function has a small bias, for example at long cluster times, then it affects both sides equally, and the comparison remains valid.

[mc.9 | key | labs, Module 5, tasks 5 and 6]
Compare the measurement with the distribution of the model, and not with a single run. Twenty realisations, an envelope from the fifth to the ninety fifth percentile, and the same processing for both.

## diag | Interpretation of deviations

[diag.1 | normal | -]
Let's look at four typical results. In the first one, the measured curve lies inside the envelope, and a few points are outside.

[diag.2 | normal | -]
This is the expected result for a correct model. An envelope of ninety percent excludes one point in ten on average. Neighbouring points are correlated, so the excursions occur in groups. A curve that is always in the centre would be suspicious.

[diag.3 | question | -]
In the second case, the measured curve rises at long cluster times, and the envelope continues to fall. Which term of the model is responsible?

[diag.4 | normal | -]
The rate random walk. K is too small, or it's missing. Without this term, our simulated gyroscope at eighteen minutes is better than the reference by more than a factor of two. A filter with this model would trust an old bias estimate for too long.

[diag.5 | normal | -]
In the third case, the measured curve runs parallel to the envelope, but below it, over the complete left side. Then N is too large. With a factor of two in N, almost ninety percent of the points are outside. So the test detects a wrong N very reliably.

[diag.6 | normal | labs, Module 5, task 4]
In the fourth case, the deviation is limited to very short cluster times. The lab asks you to relate this range to a setting of the sensor from Module three. Your configuration record contains the necessary value, and the explanation belongs in your report.

[diag.7 | question | -]
Suppose that there's a deviation without an obvious explanation. May the parameters be adjusted until the curve fits?

[diag.8 | normal | labs, Module 5, "Acceptance criteria"]
The acceptance criterion gives the answer. Either the curve is inside the envelope, or the report names the cause of the excursion. An adjustment without a cause is a curve fit. It hides an effect that will appear again in the operation.

[diag.9 | normal | -]
A cause must be testable. If you suspect the temperature, check the temperature channel for this period, or repeat the measurement in a stable environment. If the deviation disappears, the hypothesis is confirmed. This is the same procedure as for an anomaly in a satellite test.

[diag.10 | key | labs, Module 5, "Acceptance criteria"]
A deviation at long cluster times points to K, a parallel shift on the left points to N, and short cluster times point to the configuration of the sensor. Every remaining excursion needs a testable cause.

## lim | Limits of validity

[lim.1 | normal | -]
The model is now verified for a sensor at rest, at a constant temperature. For the use in flight, you have to know what it doesn't contain.

[lim.2 | normal | -]
Three effects are missing. Scale factor errors and misalignment produce an error that is proportional to the rate, so they're invisible at rest. The vibration of the motors increases the noise, and it can shift the bias. And the temperature changes in flight, while it was constant in the test.

[lim.3 | normal | -]
The scale factor is easy to estimate. Assume an error of half a percent. During a slew of ninety degrees, it produces an attitude error of almost half a degree. The white noise contributes only a few hundredths of a degree in the same minute. So for an agile vehicle, the static noise parameters aren't the dominant term.

[lim.4 | question | -]
What's the value of the static model, if the conditions in flight are different?

[lim.5 | normal | -]
It's the lower limit of the error. If the noise in flight is five times larger, you know that the additional part comes from the vehicle, and not from the sensor. That's a clear direction for the investigation, for example the damping of the board or the balance of the propellers.

[lim.6 | normal | labs, Module 5, "Model"]
One error was present from the beginning, and the method doesn't show it. The constant bias after power on cancels in the Allan variance. So it has to be treated separately, as the initial uncertainty of the bias state in the filter. For our sensor, the datasheet allows half a degree per second.

[lim.7 | normal | labs, Module 5, task 3]
The lab also asks for a comparison with the datasheet. If the values differ, first check the units. If the units are correct, consider the conditions. The datasheet gives a typical value for the product, measured by the manufacturer. Your value describes one device on one board.

[lim.8 | normal | -]
For the filter, use the measured value of your device. In a flight project, a margin is added, because the sensor ages, and because the environment in orbit differs from the laboratory. The size of this margin is a decision, and it should be documented as one.

[lim.9 | plain | -]
A correct statement in the report is therefore, this model is valid at rest, in the temperature range of the test, and for cluster times up to one tenth of the record.

## qd | Transfer to the Kalman filter

[qd.1 | normal | M&C §6.3, pp. 263–264; labs, Module 5, task 7]
The last step is the interface to the filter in Module six. For a single axis, the state has two elements, the angle and the bias. The angle is propagated with the measured rate, minus the estimated bias.

[qd.2 | normal | -]
Between two steps, the uncertainty of both states increases. The white noise enters the angle, and the driving noise enters the bias. These are two sources, but the process noise matrix of the discrete model has more than two entries that aren't zero.

[qd.3 | question | -]
Why are the errors of the angle and of the bias correlated, although their noise sources are independent?

[qd.4 | normal | -]
Because the bias is integrated into the angle. If the bias changes during the step, a part of this change is already contained in the angle at the end of the step. So the same random contribution appears in both states. The matrix must contain this correlation, otherwise the filter can't estimate the bias from the angle correctly.

[qd.5 | normal | labs, Module 5, task 7]
The continuous model and the step size determine this matrix completely. In Module five, you've implemented the method of Van Loan for this purpose. The inputs are the system matrix, the noise input, the densities and the step size. The output is the discrete process noise, in the lectures called Q d.

[qd.6 | normal | labs, Module 5, task 7 and "Acceptance criteria"]
For the single axis, the integral can also be solved by hand. The lab requires both, and they must agree with a relative error of ten to the minus twelve. That's close to the resolution of double precision, so an approximation isn't accepted as a match.

[qd.7 | question | -]
What's the benefit of a derivation by hand, if the numerical function already exists?

[qd.8 | normal | -]
It's an independent verification. An error in the function, for example a wrong transposition, doesn't appear in the derivation. In addition, the closed form shows how each entry depends on the step size, and this tells you which terms may be neglected on a small processor.

[qd.9 | normal | labs, Module 5, task 7]
The result is delivered as a configuration file. Per axis, it contains the parameters with their units. The filter reads this file, and the numbers aren't written into the source code. If the sensor is replaced, a new measurement updates the file, and the software remains unchanged.

[qd.10 | key | labs, Module 5, task 7]
N, K and the step size determine the discrete process noise. The matrix has correlated entries. It's verified by an independent derivation, and the parameters are transferred in a configuration file with units.

## recap | Summary

[recap.1 | normal | -]
Let's summarise. The model consists of white noise and a bias random walk, with an optional Gauss Markov process. The parameters come from the Allan deviation of your own sensor.

[recap.2 | normal | -]
The densities are independent of the step size, and the standard deviation per sample is scaled. The model is verified with twenty realisations and an envelope. Every excursion needs a cause.

[recap.3 | normal | -]
And the scope is limited to the sensor at rest. The initial bias, the scale factor, the vibration and the temperature in flight are additional items in the error budget.

[recap.4 | normal | -]
This procedure isn't limited to gyroscopes. Identify the parameters from a measurement, simulate the model many times, and compare the distributions. In a satellite project, the same steps apply to a magnetometer, to a reaction wheel or to a star tracker.

[recap.5 | plain | labs, Module 5]
Now it's your turn. The lab takes four to six hours. Begin with a table of the units, and complete the test with the integrated angle before you compare anything with the measurement.

[recap.6 | plain | -]
In the next video, the filter moves to the microcontroller. It covers the port from Python to C, the numerical verification against the reference, the processing time, and the test of the accuracy against a mechanical reference.
