# h01.L8 Altitude control and landing

## open | Introduction

[open.1 | normal | labs, Module 9, "Goal"]
This video describes the altitude control of the vehicle, and a guided descent that ends with a landing. It's the subject of the lab in Module nine. The altitude loop is closed on a range sensor, and the reference of the descent comes from the guidance law that you've implemented in the module.

[open.2 | normal | Kraft et al. 1970, pp. 2–3]
The same sequence was flown by the Apollo lunar module. The guidance computed the approach with a polynomial law. Ten seconds before the end of this phase, the computer changed to a vertical descent with a constant rate of three feet per second, which is about ninety centimetres per second. The final phase used the simpler control, because it's insensitive to a small remaining time.

[open.3 | normal | labs, Module 9, "Stage 5"]
The requirement of the lab is a touchdown speed below thirty centimetres per second. If only the guidance law acts, and the thrust is five percent lower than commanded, our simulation reaches the floor after less than three seconds instead of six. The speed is more than fifty centimetres per second. This video explains the elements that reduce it to about ten.

[open.4 | normal | labs, Module 9, "Prerequisite" and "Goal"]
We assume that the attitude controller has passed its tests on the stand and on the tether, and that the guidance law has passed its test in the module. Only the vertical channel is guided in this lab. The attitude controller keeps the vehicle level, and the tether limits the lateral drift. The guidance law itself isn't derived here.

[open.5 | normal | - | pause]
The video has seven sections. They cover the range sensor, the correction for the tilt, the estimation of altitude and vertical speed, the simulation campaign, the altitude hold with its fault reactions, the guided descent, and the touchdown.

[open.6 | key | labs, Module 9, "Stages"]
After this video, you can state the limits of an optical range sensor, compute the influence of the tilt, and justify the fusion of range and acceleration. You can also plan a simulation campaign with a pass criterion, and design the hand over from the guidance law to the touchdown.

## rng | 1 · Range sensor

[rng.1 | normal | labs, Module 9, "Stage 1"; Matek 3901-L0X product page]
The sensor is a small board with a mass of two grams, mounted on the lower side of the vehicle. It contains a camera for the optical flow and a range sensor. This lab uses only the range sensor. The camera follows in the next video.

[rng.2 | normal | ST VL53L0X datasheet, DS11555, p. 1]
The range sensor measures the time of flight of light. It emits a short flash of infrared light, and a detector receives the part that the floor reflects. The range is the speed of light multiplied by the time, divided by two, because the light travels the distance twice.

[rng.3 | normal | -]
The required time resolution follows from this relation. For a range of one metre, the light needs six point seven nanoseconds. A resolution of one centimetre corresponds to sixty seven picoseconds. A single pulse doesn't provide this accuracy, so the sensor averages a large number of pulses within one measurement.

[rng.4 | normal | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
The number of received photons therefore limits the range. The datasheet specifies the maximum range for two targets indoors. On a white target, it's at least one hundred and twenty centimetres. On a dark grey target, it's only seventy centimetres.

[rng.5 | normal | labs, Module 9, "Stage 3" and "Stage 4"]
Both values are relevant for this lab. The vehicle hovers at eighty centimetres, and the descent begins at about one hundred and twenty. Over a dark floor, the measurement would be lost during the climb. Over a bright floor, the descent begins at the specified limit, without any margin.

[rng.6 | normal | labs, Module 9, "Stage 1"]
The floor is therefore part of the system. A bright surface with a visible pattern is selected, and the range is verified by hand at the maximum altitude before the first flight. This test takes a few minutes, and it excludes a loss of the measurement in the air.

[rng.7 | normal | Matek 3901-L0X product page; labs, Module 9, "Stage 1"]
The range also has a lower limit. The manufacturer of the board specifies a minimum of eight centimetres, and there's no valid reading below it. The last part of every landing takes place without a range measurement. The software has to be designed for this case, as described in section seven.

[rng.8 | normal | labs, Module 9, "Stage 1"]
The first test on the bench is a record of sixty seconds at a fixed height, without propellers. The standard deviation of the range is computed from it and written down. This value is used three times, in the filter, in the simulation, and in the comparison with the flight.

[rng.9 | key | labs, Module 9, "Stage 1"; ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
The maximum range depends on the reflectance of the floor, and the minimum range is about eight centimetres. The noise is measured at rest, and the range is verified over the real floor before the flight.

## tilt | 2 · Tilt correction

[tilt.1 | normal | labs, Module 9, "Stage 1"]
The sensor is fixed to the body, so it measures along the vertical axis of the body, and not along the local vertical. If the vehicle tilts, the measured distance to the floor increases, although the altitude is constant.

[tilt.2 | normal | labs, Module 9, "Stage 1"; M&C §2.9.6, p. 55]
For a flat floor, the altitude is the measured distance, multiplied by the cosine of roll and the cosine of pitch. This product is one element of the attitude matrix, because it's the projection of the body axis on the vertical. The angles come from the attitude filter of Module six.

[tilt.3 | normal | -]
The size of the error follows from the inverse of the cosine. At an altitude of one metre, a tilt of ten degrees gives an error of one and a half centimetres. A tilt of twenty degrees gives six centimetres. The lab allows an average deviation of five centimetres in hover, so the correction is necessary.

[tilt.4 | normal | -]
Without the correction, the error also has an unfavourable direction. The vehicle seems to be too high, so the controller reduces the thrust. This happens during a tilt, when the vertical component of the thrust is already reduced. Both effects act downwards.

[tilt.5 | normal | labs, Module 9, "Stage 1"]
The correction is verified on the bench. The vehicle is held at a constant height and tilted by twenty degrees. The raw distance increases, and the corrected altitude has to remain constant. If the corrected altitude changes twice as much as the raw distance, the distance was divided by the cosine, and not multiplied. A wrong sign of the angle isn't detected, because the cosine doesn't depend on it.

[tilt.6 | normal | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22; labs, Module 9, "Stage 1"]
The real sensor deviates from this simple model. It doesn't measure along a thin beam. The field of view is a cone of about twenty five degrees. If the vehicle tilts by twenty degrees, one edge of the cone is still within eight degrees of the vertical, so the raw distance can increase less than the cosine predicts.

[tilt.7 | normal | labs, Module 9, "Stage 1"]
In this case, the correction would give an altitude that is too low. The datasheet doesn't specify the behaviour, so it's measured at ten and at twenty degrees. If the measurement contradicts the model, the measured relation is used, and it's documented in the report.

[tilt.8 | key | labs, Module 9, "Stage 1"]
The distance along the body axis is converted to an altitude with the estimated attitude. The conversion is verified by a tilt at a constant height, because the wide field of view of the sensor limits the validity of the cosine.

## est | 3 · Vertical state estimation

[est.1 | normal | -]
The controller needs the altitude and the vertical speed. No sensor of this vehicle measures the vertical speed directly. It could be computed as the difference of two range measurements, divided by the time between them.

[est.2 | normal | ST VL53L0X datasheet, DS11555, §6.3.1, Table 13, p. 23]
The noise makes this solution unusable. The variance of the difference is twice the variance of one measurement. With a standard deviation of three centimetres and thirty measurements per second, the standard deviation of the speed is one point three metres per second. That's four times the permitted touchdown speed.

[est.3 | normal | -]
The accelerometer provides the complementary information. After the subtraction of gravity, its integral is the vertical speed, with little noise and a small delay. However, a constant error is integrated as well. An error of one percent of gravity gives an altitude error of five metres after ten seconds.

[est.4 | normal | labs, Module 9, "Stage 1"; m06.L2]
The two sensors have opposite properties. The range is accurate over a long time, and it's noisy over a short time. The integrated acceleration is accurate over a short time, and it diverges. The same situation exists for the gyroscope and the star tracker, and the solution is the same. It's a Kalman filter with a prediction and a correction.

[est.5 | normal | labs, Module 9, "Stage 1"]
The filter has two states, the altitude and the vertical speed. The accelerometer is the input of the prediction, and it runs at the high rate. Each new range measurement corrects both states. The measurement noise is the value from the test at rest, so it isn't a tuning parameter.

[est.6 | normal | -]
The diagram shows a simulation with a hand motion of thirty centimetres amplitude. The speed from the differences has a large scatter. The speed from the filter follows the true speed closely, although both use the same range data.

[est.7 | normal | labs, Module 9, "Stage 1"]
On the bench, the true speed isn't known. The vehicle is moved up and down by hand for sixty seconds, and the filtered speed is compared with the numerical derivative of the range. The filtered curve has to pass through the centre of the scatter, without a visible lag.

[est.8 | normal | -]
A lag indicates that the filter trusts the prediction too much, or that a delay of the sensor isn't modelled. In the closed loop, a lag of the speed reduces the phase margin, exactly like a delay in the rate loop of the previous video. The altitude then oscillates, although the controller itself is designed correctly.

[est.9 | key | labs, Module 9, "Stage 1"]
Range and acceleration are fused in a Kalman filter with two states. The measurement noise comes from a test, and the vertical speed is verified against the derivative of the range. A lag isn't acceptable.

## sil | 4 · Simulation campaign

[sil.1 | normal | labs, Module 9, "Stage 2"]
Before the flight, the complete vertical channel is tested in a simulation on the computer. The model has one degree of freedom. The acceleration is the thrust divided by the mass, minus gravity. The motor is a first order system, with the time constant that was identified on the hinge stand.

[sil.2 | normal | labs, Module 9, "Stage 2"]
The model contains the errors of the real vehicle. The range noise has the measured standard deviation, and the thrust has a constant error of up to five percent in both directions. This error represents the discharge of the battery and the uncertainty of the thrust curve.

[sil.3 | normal | -]
The effect of this error is calculated easily. If the thrust is five percent below the weight, the vehicle accelerates downwards with five percent of gravity. From one hundred and twenty centimetres, it reaches the floor after two point two seconds. A constant thrust command can't hold an altitude, even if the model is good.

[sil.4 | normal | labs, Module 9, "Stage 2"]
The campaign consists of one hundred descents with random values of the errors. The criterion is a touchdown speed below thirty centimetres per second in all one hundred runs. A single violation means that the design isn't accepted.

[sil.5 | normal | -]
The diagram shows such a campaign for our example design. More than ninety percent of the touchdown speeds lie between eight and fourteen centimetres per second, and the largest value is about half of the limit. The distribution is as important as the number of successes, because it shows the margin.

[sil.6 | normal | -]
A run that violates the criterion is valuable. Its random numbers are known, so it can be repeated exactly and examined step by step. The cause is then corrected in the design. Changing the criterion or the random numbers until all runs pass isn't a correction.

[sil.7 | normal | labs, Module 9, "Stage 2"]
The code in the simulation should be the code of the flight controller. The preferred solution is the same source file, compiled for the computer. A separate version in another language is acceptable only if a back to back test has shown that both give the same results.

[sil.8 | key | labs, Module 9, "Stage 2"]
The campaign uses a simple model with realistic errors, and the code of the flight. The criterion is defined in advance, and all one hundred runs have to meet it.

## hold | 5 · Altitude hold and fault reactions

[hold.1 | normal | labs, Module 9, "Safety rules"]
The first flight is a hover on the tether, over a soft and bright surface. An area of three by three metres is clear, and nobody is within the radius of the tether. The kill switch is tested at the start of every session. The reactions to three faults are tested on the bench before the propellers are mounted.

[hold.2 | normal | labs, Module 9, "Safety rules"]
The first one is a height limit. If the vehicle climbs above one hundred and fifty centimetres, it descends gently. The second one concerns the sensor. If there's no new range for one hundred milliseconds, or if the value is out of range, the software changes to a fixed descent thrust and lands. It's tested by covering the sensor.

[hold.3 | normal | labs, Module 9, "Safety rules"]
The third one is a limit of the descent rate. If the vehicle descends too fast, the thrust has to be increased. Switching the motors off would be the wrong reaction, because the vehicle then falls. From eighty centimetres, a free fall ends with four metres per second, which is more than ten times the permitted touchdown speed.

[hold.4 | normal | labs, Module 9, "Stage 3"]
The altitude controller has two parts. The feedforward is the hover thrust, which is known from the model or from the first hover. The feedback uses the altitude error and the vertical speed of the filter. It only has to correct the deviations, so its commands are small.

[hold.5 | normal | labs, Module 9, "Stage 3"; PX4 Guide, "Multicopter PID Tuning Guide"]
An integral part is necessary, because the hover thrust isn't constant. During the flight, the battery voltage decreases, and the same command gives less thrust. The integral part compensates this slow change. Without it, the altitude would decrease during the flight.

[hold.6 | normal | m07.L2]
The integral part causes a problem on the ground. Before the take off, the vehicle stands on the floor, and the reference is above it. The error is large and constant, so the integrator increases without any effect on the altitude. After the take off, the vehicle overshoots until the integrator has decreased again.

[hold.7 | normal | m07.L2]
This is the windup of the integrator. The diagram shows a simulated take off with and without the countermeasure. In our example, the motors run one and a half seconds after the reference has started. With the countermeasure, the reference and the integrator wait for the motors, and the overshoot decreases from thirty three to thirteen centimetres. A limit of the integrator is an additional measure.

[hold.8 | normal | labs, Module 9, "Stage 3"]
The acceptance criteria refer to a hover at eighty centimetres for thirty seconds. The root mean square of the altitude error has to be below five centimetres, and the largest error below fifteen. A step to one metre has to settle in less than three seconds, and no oscillation may grow.

[hold.9 | key | labs, Module 9, "Stage 3" and "Safety rules"]
The controller consists of the hover thrust, a feedback, and an integral part that is inactive on the ground. A fault of the sensor leads to a gentle descent. If the descent is too fast, the thrust is increased.

## desc | 6 · Guided descent

[desc.1 | normal | labs, Module 9, "Stage 4"]
The descent starts in the hover at one hundred and twenty centimetres. The target of the guidance is an altitude of five centimetres, with a remaining descent rate of ten centimetres per second. The time of flight is six seconds, and the law is evaluated about fifty times per second.

[desc.2 | normal | m09.L2]
In each cycle, the law predicts the position and the velocity at the end, assuming that no further command is given. The differences to the target are the zero effort miss and the zero effort velocity. The acceleration command is computed from these two values and the remaining time.

[desc.3 | normal | labs, Module 9, "Stage 4"]
The interface to the altitude controller needs attention. If gravity is included in the prediction, the output of the law is the complete thrust acceleration. If the hover thrust is then added as well, gravity is counted twice, and the vehicle climbs instead of descending. The interface document has to state who compensates gravity.

[desc.4 | normal | -]
The required change of the thrust is small. For a time of flight of six seconds, the thrust begins two percent below the hover thrust and ends one percent above it. The largest descent rate is twenty seven centimetres per second. The thrust command is far from its limits.

[desc.5 | normal | -]
The time of flight is the main design parameter. With two seconds instead of six, the thrust begins at eighty three percent of the hover thrust, and the descent rate is three times larger. A short time needs more control authority, and a longer time increases the sensitivity to thrust errors.

[desc.6 | normal | -]
The change of two percent has to be compared with the thrust error of five percent. The error is larger than the command. In our simulation with the law alone, the vehicle is on the floor after less than three seconds, with a speed of more than fifty centimetres per second. The law corrects the error too slowly, because the remaining time in its denominator is large.

[desc.7 | normal | labs, Module 9, "Stage 4"]
The lab therefore keeps the altitude controller active. The guidance law provides the reference trajectory and the feedforward acceleration. The controller compares the trajectory with the estimated state and corrects the deviation. The guidance plans, and the feedback suppresses the disturbances.

[desc.8 | normal | -]
The second curve shows the same thrust error with this structure. The largest deviation from the trajectory is less than five centimetres, and the touchdown speed is ten centimetres per second. The lab requires a deviation below ten centimetres in five consecutive descents.

[desc.9 | normal | labs, Module 9, "Stage 4"]
The law can't be used until the end, because it divides by the remaining time. If this time approaches zero, a small error of the estimate gives a large command. In the lab, the command is frozen when half a second remains. The vehicle then descends with a constant rate until the contact, as in the Apollo sequence.

[desc.10 | key | labs, Module 9, "Stage 4"]
The guidance law provides the trajectory and the feedforward, and the altitude controller holds the vehicle on it. Gravity is compensated exactly once. Half a second before the end, a descent with a constant rate replaces the law.

## td | 7 · Touchdown

[td.1 | normal | Matek 3901-L0X product page; labs, Module 9, "Stage 1" and "Safety rules"]
Below eight centimetres, the range measurement isn't valid. This conflicts with the fault reaction of section five, which reacts after one hundred milliseconds without a range. The software has to distinguish the two cases. The loss at one metre is a fault, and the loss close to the floor during the landing is expected.

[td.2 | normal | -]
The duration of this phase is known. With a descent rate of ten centimetres per second, the last eight centimetres take eight tenths of a second. During this time, the filter only predicts. The last part of the descent is commanded as a rate, so it doesn't need the absolute altitude.

[td.3 | normal | labs, Module 9, "Stage 5"]
The contact with the floor has to be detected without the range sensor. Several signs are available. The vehicle doesn't descend, although a descent is commanded. The thrust command is low, and the vertical speed is close to zero. The accelerometer also shows the impact.

[td.4 | normal | labs, Module 9, "Stage 5"; PX4 Guide, "Land Detector"]
The P X four autopilot combines such conditions in three stages, which are ground contact, maybe landed, and landed. Each stage has additional conditions, and each one must hold for a minimum time. A single sample can't cause a transition.

[td.5 | normal | PX4 Guide, "Land Detector"]
The reason for this effort is the asymmetry of the errors. If the detection occurs too early, the motors stop in the air, and the vehicle falls. The documentation mentions a specific cause. If the parameter for the hover thrust is wrong, the detector can report ground contact during the flight.

[td.6 | normal | -]
If the detection occurs too late, the propellers continue to run on the ground. The vehicle can bounce, slide or tip over, and the integrator accumulates an error. The thresholds are therefore determined from recorded landings, and not from an assumption.

[td.7 | normal | labs, Module 9, "Stage 5"]
The acceptance test consists of five consecutive landings. The touchdown speed is below thirty centimetres per second, there's no bounce, and the motors are off within one second after the contact. The limit corresponds to a free fall from a height of only five millimetres, so the load on the structure is small.

[td.8 | normal | labs, Module 9, "Deliverables"]
The report compares the flights with the simulation. It contains one diagram for each stage, with the altitude, the reference and the command. The remaining differences are the most useful part, because they show which effects the model doesn't contain. The ground effect is one candidate.

[td.9 | key | labs, Module 9, "Stage 5"]
The last eight centimetres are flown without a range measurement, and the software expects this. The touchdown is detected with several conditions that must hold for a minimum time. An early detection is more dangerous than a late one.

## recap | Summary

[recap.1 | normal | -]
The altitude is measured with an optical range sensor, corrected with the attitude, and fused with the acceleration. The filter provides the vertical speed that no sensor measures.

[recap.2 | normal | -]
The guidance law provides a trajectory, and the altitude controller holds the vehicle on it despite a thrust error of five percent. A constant descent rate replaces the guidance law before the touchdown.

[recap.3 | normal | -]
Each fault has a defined reaction, and the reaction depends on the phase of the flight. The same loss of the range is a fault at one metre and an expected event at the end of the landing.

[recap.4 | plain | labs, Module 9]
The lab takes three to four sessions of two to three hours. Only one parameter is changed per flight, and all data are recorded. The first flight takes place after all one hundred simulated landings have met the criterion.

[recap.5 | plain | -]
The next video is the last one of this series. It covers the horizontal position with optical flow, the test with hardware in the loop, and the autonomous take off, hover and landing.
