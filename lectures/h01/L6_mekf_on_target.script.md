# h01.L6 MEKF on a microcontroller

## open | Scope of the lab

[open.1 | normal | labs, Module 6, "Goal"]
This video accompanies the drone lab in Module six. Your multiplicative extended Kalman filter exists as a Python program, and it has passed its simulation tests. In this lab, you port it to C, and you run it on the flight controller at the rate of the inertial sensor.

[open.2 | normal | labs, Module 6, "Goal"]
The central question isn't the port itself, but the evidence. How do you prove that the embedded filter gives the same result as the reference? And how do you prove that it meets its deadline in every single cycle?

[open.3 | normal | labs, Module 6, "Safety and setup" | pause]
The propellers stay off for the entire lab, and U S B power is sufficient. In this video, we discuss the magnetometer, the design for the target, the port and its unit tests, the back to back test, the live operation, the timing budget, and finally the scope of each piece of evidence.

[open.4 | plain | -]
Flight software for satellites follows the same sequence. The algorithm is first verified in the simulation, then as compiled code on the computer, then on the target processor, and finally with the real sensors. The common names are model, software, processor and hardware in the loop.

[open.5 | key | labs, Module 6, "Acceptance criteria"]
After this video, you can select the numeric type and the schedule of an embedded filter. You can plan a back to back test that localises a fault. You can measure the worst case execution time. And you can state which test proves which property.

## mag | The magnetometer

[mag.1 | normal | M&C §5.1, p. 184]
The gyroscope and the accelerometer are already in operation. The gyroscope propagates the attitude, and the accelerometer provides the direction of gravity. One direction determines two of the three attitude angles. The rotation about the vertical, the yaw angle, remains unobservable. For this, a second direction is necessary.

[mag.2 | normal | labs, Module 6, "Magnetometer"]
The lab offers two options. With the first one, you add a magnetometer, and all three angles are observable. With the second one, you omit it. The filter then has a yaw estimate that drifts with the gyroscope, and its reported variance has to increase accordingly.

[mag.3 | normal | -]
The second option isn't worthless. It tests an important property, namely that the filter reports its own ignorance. With a residual bias of one hundredth of a degree per second, the yaw error reaches six degrees after ten minutes. If the reported standard deviation stays far below this value, the filter is inconsistent.

[mag.4 | question | -]
If you select the magnetometer, how large are the disturbances on such a small vehicle?

[mag.5 | normal | M&C §11.1, p. 405]
Take the supply line of the battery. A straight wire with a current of five amperes produces fifty microtesla at a distance of two centimetres. The field of the Earth has a magnitude of about thirty to sixty microtesla. So the disturbance is as large as the signal.

[mag.6 | normal | -]
Two measures reduce it. The return current flows in the opposite direction, so if both wires are close together or twisted, most of their field cancels. And the field decreases with the distance. For a single wire, it decreases with the distance, and for a pair of wires, with its square.

[mag.7 | normal | labs, Module 6, "Magnetometer"; M&C §4.5, p. 136; M&C §7.5.1, pp. 309–310]
Mount the sensor on top of the frame, as far as possible from the battery line and the motors. Satellites solve the same problem with a boom, or by switching the magnetic torquers off during the measurement.

[mag.8 | normal | m06.L2; De Silva & Mann 2016, §2.1, p. 3]
The constant part of the disturbance is removed by a calibration for hard iron and soft iron, as discussed in lecture two of this module. It has to be done in the final position and with the battery installed. In a building, steel structures also distort the field, so the calibration doesn't make the heading an absolute reference.

[mag.9 | normal | buying guide, "Before you order", point 6]
A practical note on the component. Two different magnetometer chips are sold on boards that look identical, and their registers differ. So read the identification first, as you did with the inertial sensor. A driver for the wrong chip gives values, but they have no meaning.

[mag.10 | key | labs, Module 6, "Magnetometer"]
Without a magnetometer, yaw is unobservable, and the variance has to show it. With a magnetometer, the position on the vehicle and the calibration in the final configuration decide on the quality. Document which option you've chosen.

## des | Design for the target

[des.1 | normal | labs, Module 6, "Stage 1"]
The lab begins with a design on paper. Three decisions are required before the first line of code. The numeric type, the memory layout, and the schedule.

[des.2 | normal | STM32F405 datasheet, DS8626, §2]
We begin with the numeric type. Python calculates in double precision, with about sixteen decimal digits. The floating point unit of our processor supports single precision only, with about seven digits. Double precision is possible, but it's emulated in software, and each operation takes many times longer.

[des.3 | question | -]
Is single precision sufficient for an attitude filter?

[des.4 | normal | -]
For the propagation, we've tested it. A simulated motion of two minutes was integrated at one kilohertz, once in double and once in single precision. After one hundred and twenty thousand steps, the attitudes differ by one hundredth of a degree. For this application, that's negligible.

[des.5 | normal | labs, Module 6, "Stage 1"]
But the result can't be transferred to every operation. Critical are the subtraction of nearly equal numbers, and the addition of a very small number to a large one. In the filter, this concerns the normalisation of the quaternion, the symmetry of the covariance matrix, and the small terms in the process noise. The lab asks you to identify the critical quantities in your own implementation.

[des.6 | normal | -]
An example outside of the filter shows how such an error appears. Suppose that the time is stored in seconds, as a single precision number. The number has a resolution of twenty four bits. After two hours and seventeen minutes, the smallest possible step is one millisecond. That's the sampling interval itself. So a time stamp must be an integer.

[des.7 | normal | labs, Module 6, "Stage 1"]
The second decision is the memory layout. All matrices have a fixed size that is known at compile time. The covariance matrix has six rows and six columns. There's no dynamic memory allocation, so the memory can't run out or become fragmented during the operation. Coding rules for flight software typically contain the same restriction.

[des.8 | normal | labs, Module 6, "Stage 1"]
The third decision is the schedule. The propagation runs with every sample of the gyroscope, so at five hundred to one thousand hertz. The updates with the accelerometer and the magnetometer run at a lower rate, for example at fifty to one hundred hertz.

[des.9 | normal | -]
The reason is the frequency content. The attitude can change quickly, and only the gyroscope measures this. The slow error of the bias is corrected by the two vector measurements, and this doesn't need a high rate. A lower rate also reduces the computing load, but not the peak, because all the steps can coincide in one cycle.

[des.10 | key | labs, Module 6, "Stage 1"]
Select single precision and list the critical operations. Fix all sizes at compile time. And separate the fast propagation from the slow updates.

## port | Port and unit tests

[port.1 | normal | -]
Now the port. A direct step from Python to the running board changes everything at the same time. The language, the numeric type, the compiler, the processor, the sensor and the timing. If the result is wrong, the cause can be in any of these.

[port.2 | normal | labs, Module 6, "Stage 2"]
Therefore, the lab requires an intermediate step. The C code of the filter is in separate files, without any access to the hardware. It receives numbers and returns numbers. So the same source code can be compiled for the computer and for the flight controller.

[port.3 | normal | -]
This separation is an architecture decision, and not only a convenience for the test. The estimator is independent of the driver, the processor and the operating system. If the hardware changes in the next project, the verified core remains unchanged.

[port.4 | normal | labs, Module 6, "Stage 2"]
On the computer, Python calls the C functions directly. So both implementations receive identical inputs, and the outputs are compared numerically. The comparison is made for single functions first. One propagation, and then one update.

[port.5 | normal | labs, Module 6, "Stage 2"]
The inputs are random. A few thousand random states cover far more cases than a handful of examples written by hand, and each failure can be reproduced with the seed of the random number generator.

[port.6 | question | -]
Which properties should these random inputs have?

[port.7 | normal | -]
They should excite every element of every matrix. If the test uses a level vehicle with a bias of zero, many elements are zero, and a wrong sign or an exchanged index has no effect. Use large rotations about all axes, a large bias, and a covariance matrix with all correlations.

[port.8 | normal | -]
Define the tolerance before the test. For a single step in single precision, relative differences around ten to the minus six are normal, because a few rounding errors of six times ten to the minus eight add up. A difference of ten to the minus three in one step isn't rounding. It's a mistake in the port.

[port.9 | key | labs, Module 6, "Stage 2"]
Keep the filter independent of the hardware, and test it on the computer first. Compare single functions with random inputs that excite all elements, and with a tolerance that was defined in advance.

## btb | Back to back test

[btb.1 | normal | labs, Module 6, "Stage 3"]
The next step tests the complete filter with real data. You move the vehicle by hand for two to five minutes, about all three axes and with some fast rotations. The board records the raw data of all sensors with their time stamps.

[btb.2 | normal | labs, Module 6, "Stage 3"]
This record is processed by three implementations. A is the reference in Python. B is the C code, compiled for the computer. And C is the same C code on the flight controller. For this, the board runs in a replay mode, and receives the recorded samples instead of the sensor data.

[btb.3 | normal | labs, Module 6, "Stage 3"]
The initial state and the tuning parameters are identical. Then the three outputs are compared sample by sample, and not only at the end. The time at which a difference begins is the most useful information for the search.

[btb.4 | question | -]
A and B agree, and C deviates. What can you conclude?

[btb.5 | normal | -]
The source code of B and C is identical, so the port is correct. The cause is in the target. For example the compiler options, a stack overflow, a variable that is changed by an interrupt, or samples that were damaged in the transfer.

[btb.6 | normal | -]
If B and C agree and A deviates, the target is correct, and the port or the numeric type is the cause. This can be examined on the computer with a debugger. That's the reason for three implementations. With only two, a deviation is detected, but it isn't localised.

[btb.7 | normal | labs, Module 6, "Acceptance criteria"]
The lab specifies the tolerances. Between Python and C, five times ten to the minus four radians for the attitude, so about three hundredths of a degree. Between the two versions in C, the limit is five times smaller, because the source code and the numeric type are the same.

[btb.8 | normal | -]
In our test of the propagation, single precision used about a third of the first tolerance. So the limit can be met with a correct implementation, but it's not generous. If the difference increases steadily, look for a systematic term, for example a constant that was written with too few digits.

[btb.9 | key | labs, Module 6, "Stage 3"]
One record, three implementations, comparison at every sample. The pair that disagrees shows whether the port or the target is the cause.

## live | Live operation

[live.1 | normal | labs, Module 6, "Stage 4"]
After the replay, the filter receives the real sensor data. It runs in the cycle of the gyroscope, from the interrupt or from the main loop. The algorithm hasn't changed since the last test. New are the timing and the real environment.

[live.2 | normal | labs, Module 6, "Stage 4"]
The telemetry contains the attitude, the bias, the diagonal of the covariance matrix and the innovations. A rate of fifty hertz is sufficient for this. At the same time, the raw sensor data are recorded at the full rate.

[live.3 | question | -]
Why are the raw data necessary, if the estimate is already recorded?

[live.4 | normal | labs, Module 6, "Stage 4"]
Because they make every event reproducible. If the live filter shows an unexpected behaviour, the same record is processed by the reference, step by step. Without raw data, you only have the symptom. For satellites, that's the reason to downlink raw sensor data after an anomaly.

[live.5 | normal | m06.L4]
Then test specific situations. Move the vehicle sideways without a rotation. The accelerometer now measures an acceleration in addition to gravity, and its direction is wrong. If your filter rejects such measurements, as discussed in lecture four, the estimated attitude stays constant.

[live.6 | normal | labs, Module 6, "Acceptance criteria"]
The quantitative criterion is the consistency of the innovations. The normalised innovation squared compares each innovation with its predicted covariance. For a unit vector measurement, it has two degrees of freedom. So for a consistent filter, its average is close to two.

[live.7 | normal | -]
A much larger average means that the measurement noise or the disturbances are larger than assumed. A much smaller one means that the assumed noise is too large. On real hardware, some deviation is normal. The lab asks you to state the fraction inside the limits, and to explain it.

[live.8 | normal | labs, Module 6, "Acceptance criteria"]
In addition, the board monitors two health indicators. The norm of the quaternion must remain at one. And the smallest eigenvalue of the covariance matrix must remain positive. If one of them drifts, the estimate becomes invalid some time later, so these indicators give an early warning.

[live.9 | key | labs, Module 6, "Stage 4"]
Transmit the estimate at a low rate, and record the raw data at the full rate. Verify the consistency with the normalised innovations. And monitor the quaternion norm and the covariance on board.

## time | Timing budget

[time.1 | normal | -]
The filter on the target has a requirement that the Python program never had. It must finish before the next sample arrives, in every cycle.

[time.2 | normal | STM32F405 datasheet, DS8626, §2]
The processor runs at one hundred and sixty eight megahertz. With one thousand samples per second, that's one hundred and sixty eight thousand clock cycles per sample.

[time.3 | normal | labs, Module 6, "Acceptance criteria"]
The filter may use at most thirty percent of the period in the worst case. That's about fifty thousand cycles, or three hundred microseconds.

[time.4 | normal | -]
An estimate before the measurement is useful. The propagation of a covariance matrix with six rows and columns needs two matrix products, so four hundred and thirty two multiplications, and nearly as many additions. If you assume ten cycles for each pair, including the memory access, that's four thousand three hundred cycles. So the budget is realistic, if single precision is used.

[time.5 | question | -]
Why does the lab limit the filter to thirty percent, if nothing else is running yet?

[time.6 | normal | -]
Because other functions follow. The attitude controller, the radio link, the data recording and the range sensor. A reserve is also necessary for changes later in the project. Processor load is a budget with a margin, like mass and power.

[time.7 | normal | labs, Module 6, "Stage 5"]
The measurement uses the cycle counter of the processor. It's read before and after each step, for at least ten thousand calls. The report contains the mean and the worst case, separately for the propagation, each update and the reset.

[time.8 | question | -]
Why ten thousand calls, and not one?

[time.9 | normal | labs, Module 6, "Stage 5"]
Because the execution time isn't constant. In some cycles, only the propagation is active, and in others, all the updates coincide. Interrupts add to it, and so do the wait states of the memory. The mean describes the processor load. The deadline is violated by the worst case.

[time.10 | normal | -]
A measured maximum isn't a proven upper limit. It's the largest value that has occurred so far. That's why the budget contains a large margin. For safety critical software, a static analysis of the worst case execution time is done in addition.

[time.11 | normal | labs, Module 6, "Acceptance criteria"]
The final criterion is a continuous run of at least ten minutes, without a missed sample. At one kilohertz, that's six hundred thousand cycles, and the counter of missed samples must be zero.

[time.12 | normal | labs, Module 6, "Stage 1" and "Stage 5"]
If the budget is exceeded, optimise on the basis of the table. Typical causes are an accidental double precision constant, a matrix product with many zeros, or an update rate that is higher than necessary. A change without a measurement often improves a step that hardly contributes.

[time.13 | key | labs, Module 6, "Acceptance criteria"]
At one kilohertz, the period is one millisecond, and the filter gets thirty percent of it in the worst case. Measure each step over at least ten thousand calls, and report the mean and the maximum.

## val | Scope of the evidence

[val.1 | question | -]
The three implementations agree, and the timing is correct. Does this prove that the attitude is correct?

[val.2 | normal | -]
No. The back to back test shows that the embedded filter equals the reference. If the reference contains a wrong sign, then all three contain it. This is verification of the implementation, and not validation of the filter.

[val.3 | normal | -]
The filter itself was tested in the module project, with a Monte Carlo simulation. There, the true state is known, and the consistency can be evaluated. But the simulation contains only the errors that you've modelled.

[val.4 | normal | -]
What's missing is a test of the complete chain against an independent physical reference. For example, rotate the vehicle by ninety degrees against a machinist's square, and compare the estimate. Then return to the start position, and check whether the estimate returns as well.

[val.5 | normal | -]
This test finds errors that neither the simulation nor the replay can find. An exchanged axis, a sensor that is mounted differently than assumed, or a scale factor error. For a satellite, the corresponding step is the alignment measurement and the end to end polarity test before the launch.

[val.6 | normal | labs, Module 6, "Review"]
The reason for this effort is the next lab. There, the estimate controls the motors. A constant attitude error of the filter becomes a constant attitude error of the vehicle, and the controller can't detect it.

[val.7 | key | labs, Module 6, "Review"]
Three tests answer three different questions. Back to back, is the implementation equal to the reference? Simulation, is the filter consistent? Physical reference, does the filter match this vehicle? All three are required before the propellers are mounted.

## recap | Summary

[recap.1 | normal | -]
Let's summarise. The filter was moved from Python to the target in steps, and each step changed one thing only. The language and the numeric type, then the processor, then the sensors.

[recap.2 | normal | -]
Single precision is sufficient, if the critical operations are known. The back to back test with three implementations localises a fault. And the worst case execution time is measured, not estimated.

[recap.3 | normal | -]
And the raw data are always recorded, because only a reproducible event can be analysed.

[recap.4 | plain | labs, Module 6]
Now it's your turn. The lab takes eight to twelve hours, distributed over one or two weeks. Begin with the design on paper, and define the tolerances before you run the first test.

[recap.5 | plain | -]
In the next video, the estimate closes a control loop for the first time. It covers the attitude control on a test stand, from the identification of the plant to the comparison of the measured step response with the simulation.
