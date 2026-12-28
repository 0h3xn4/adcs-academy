# h01.L6 MEKF on a microcontroller

## open | Introduction

[open.1 | normal | labs, Module 6, "Goal"]
This video describes the port of an attitude filter from Python to a microcontroller, and the tests that prove its correctness. It's the subject of the lab in Module six. The filter is the multiplicative extended Kalman filter of the module project. It runs on the flight controller, at the rate of the inertial sensor.

[open.2 | normal | labs, Module 6, "Goal"]
The estimate is the input of the attitude controller in the next lab, so an error in the filter moves the vehicle. An attitude error of one degree tilts the thrust, and the vehicle accelerates sideways with about seventeen centimetres per second squared. After five seconds, it's two metres away from its position.

[open.3 | normal | labs, Module 6, "Safety and setup"]
We assume that the filter in Python has passed its simulation tests, and that the inertial sensor delivers samples with time stamps, as in the lab of Module three. The equations of the filter aren't derived here. No propellers are mounted in this lab, and U S B power is sufficient.

[open.4 | normal | - | pause]
The video has seven sections. They cover the magnetometer, the design for the target, the port and its unit tests, the back to back test, the live operation, the timing budget, and the scope of the evidence.

[open.5 | normal | -]
Flight software for satellites is verified in the same sequence. The algorithm is tested in the simulation, then as compiled code on the computer, then on the target processor, and finally with the real sensors. The common names are model, software, processor and hardware in the loop. Each stage changes one element, so a fault can be assigned to it.

[open.6 | key | labs, Module 6, "Acceptance criteria"]
After this video, you can select the numeric type and the schedule of an embedded filter, plan a back to back test that localises a fault, measure the worst case execution time against a budget, and state which test proves which property.

## mag | 1 · Magnetometer

[mag.1 | normal | M&C §5.1, p. 184]
The lab uses two sensors that are already in operation. The gyroscope propagates the attitude, and the accelerometer provides the direction of gravity. One direction determines two of the three attitude angles. The rotation about the vertical, the yaw angle, remains unobservable. A second direction is necessary for it.

[mag.2 | normal | labs, Module 6, "Magnetometer"]
The lab offers two options. In the first one, a magnetometer is added, and all three angles are observable. In the second one, it's omitted. The filter then has a yaw estimate that drifts with the gyroscope, and its reported variance has to increase accordingly.

[mag.3 | normal | -]
The second option tests an important property, namely that the filter reports its own uncertainty. With a residual bias of one hundredth of a degree per second, the yaw error reaches six degrees after ten minutes. If the reported standard deviation stays far below this value, the filter is inconsistent.

[mag.4 | normal | M&C §11.1, p. 405]
If the magnetometer is selected, the disturbances on the vehicle have to be estimated first. The largest one comes from the supply line of the battery. A straight wire with a current of five amperes produces fifty microtesla at a distance of two centimetres. The field of the Earth has a magnitude of about thirty to sixty microtesla. The disturbance is as large as the signal.

[mag.5 | normal | -]
Two measures reduce it. The return current flows in the opposite direction, so if both wires are twisted, most of their field cancels. The second measure is the distance. The field of a single wire decreases with the distance, and the field of a pair of wires with its square.

[mag.6 | normal | labs, Module 6, "Magnetometer"; M&C §4.5, p. 136; M&C §7.5.1, pp. 309–310]
The sensor is therefore mounted on top of the frame, as far as possible from the battery line and the motors. Satellites solve the same problem with a boom, or by switching the magnetic torquers off during the measurement.

[mag.7 | normal | m06.L2; De Silva & Mann 2016, §2.1, p. 3]
The constant part of the disturbance is removed by a calibration for hard iron and soft iron, as discussed in lecture two of this module. It has to be done in the final position and with the battery installed. The part that changes with the motor current remains. In a building, steel structures also distort the field, so the heading isn't an absolute reference.

[mag.8 | normal | buying guide, "Before you order", point 6]
The component itself needs a check. Two different magnetometer chips are sold on boards that look identical, and their registers differ. The identification is read first, as with the inertial sensor. A driver for the wrong chip delivers plausible numbers without any physical meaning.

[mag.9 | key | labs, Module 6, "Magnetometer"]
Without a magnetometer, yaw is unobservable, and the variance has to show it. With a magnetometer, the position on the vehicle and the calibration in the final configuration determine the quality. The selected option is documented in the report.

## des | 2 · Design for the target

[des.1 | normal | labs, Module 6, "Stage 1"]
The lab begins with a design on paper. Three decisions are required before the implementation, namely the numeric type, the memory layout, and the schedule. All three are difficult to change later, because every function depends on them.

[des.2 | normal | STM32F405 datasheet, DS8626, §2]
The numeric type comes first. Python calculates in double precision, with about sixteen decimal digits. The floating point unit of our processor supports single precision only, with about seven digits. Double precision is possible, but it's emulated in software, and each operation takes many times longer.

[des.3 | normal | -]
Whether single precision is sufficient depends on the accumulated rounding error. We've examined it for the propagation. A simulated motion was integrated at one kilohertz, once in double and once in single precision. The diagram shows the difference between the two attitudes over two minutes.

[des.4 | normal | -]
After one hundred and twenty thousand steps, the attitudes differ by less than one hundredth of a degree. The gyroscope noise alone causes a larger error in the same time, so single precision is sufficient for the propagation.

[des.5 | normal | labs, Module 6, "Stage 1"]
This result can't be transferred to every operation. Critical are the subtraction of nearly equal numbers, and the addition of a very small number to a large one. In the filter, this concerns the normalisation of the quaternion, the symmetry of the covariance matrix, and the small terms in the process noise. The lab asks you to identify the critical quantities in your own implementation.

[des.6 | normal | -]
The addition can be quantified. A single precision number has a significand of twenty four bits. Between two to the power of k, and two to the power of k plus one, the numbers are equally spaced, and the spacing is two to the power of k minus twenty three. The relative resolution is constant, and the absolute resolution becomes worse as the number grows.

[des.7 | normal | -]
The consequence is visible in a time stamp in seconds. After two hours and seventeen minutes, its value exceeds two to the power of thirteen, and the spacing is one millisecond. That's the sampling interval itself. The difference of two time stamps is then either one or two milliseconds. A time stamp is therefore stored as an integer.

[des.8 | normal | labs, Module 6, "Stage 1"]
The second decision is the memory layout. All matrices have a fixed size that is known at compile time. The covariance matrix has six rows and six columns. There's no dynamic memory allocation, so the memory can't run out or become fragmented in operation. Coding rules for flight software typically contain the same restriction.

[des.9 | normal | labs, Module 6, "Stage 1"]
The third decision is the schedule. The propagation runs with every sample of the gyroscope, at five hundred to one thousand hertz. The updates with the accelerometer and the magnetometer run at a lower rate, for example at fifty to one hundred hertz.

[des.10 | normal | -]
The reason is the frequency content. The attitude can change quickly, and only the gyroscope measures this. The bias changes slowly, and the two vector measurements correct it at a low rate. A lower rate also reduces the average computing load. It doesn't reduce the peak, because all the steps can coincide in one cycle.

[des.11 | key | labs, Module 6, "Stage 1"]
Single precision is selected, with a list of the critical operations. All sizes are fixed at compile time, time stamps are integers, and the fast propagation is separated from the slow updates.

## port | 3 · Port and unit tests

[port.1 | normal | -]
A direct step from Python to the running board changes everything at the same time, namely the language, the numeric type, the compiler, the processor, the sensor and the timing. If the result is wrong, the cause can be in any of these.

[port.2 | normal | labs, Module 6, "Stage 2"]
The lab therefore requires an intermediate step. The C code of the filter is in separate files, without any access to the hardware. It receives numbers and returns numbers, so the same source code can be compiled for the computer and for the flight controller.

[port.3 | normal | -]
This separation is an architecture decision, and not only a convenience for the test. The estimator is independent of the driver, the processor and the operating system. If the hardware changes in the next project, the verified core remains unchanged.

[port.4 | normal | labs, Module 6, "Stage 2"]
On the computer, Python calls the C functions directly. Both implementations receive identical inputs, and the outputs are compared numerically. The comparison begins with single functions, first with one propagation, and then with one update.

[port.5 | normal | labs, Module 6, "Stage 2"]
The inputs are random. A few thousand random states cover far more cases than a small number of examples written by hand. The seed of the random number generator is recorded, so that each failure can be reproduced.

[port.6 | normal | -]
These inputs have to excite every element of every matrix. If the test uses a level vehicle with a bias of zero, many elements are zero, and a wrong sign or an exchanged index has no effect. Suitable inputs have large rotations about all axes, a large bias, and a covariance matrix with all correlations.

[port.7 | normal | -]
The tolerance is defined before the test. In single precision, one rounding error is about six times ten to the minus eight. For a single step, relative differences around ten to the minus six are therefore normal. A difference of ten to the minus three in one step isn't rounding. It's a mistake in the port.

[port.8 | key | labs, Module 6, "Stage 2"]
The filter is independent of the hardware, and it's tested on the computer first. Single functions are compared with random inputs that excite all elements, and with a tolerance that was defined in advance.

## btb | 4 · Back-to-back test

[btb.1 | normal | labs, Module 6, "Stage 3"]
The next step tests the complete filter with real data. The vehicle is moved by hand for two to five minutes, about all three axes and with some fast rotations. The board records the raw data of all sensors with their time stamps.

[btb.2 | normal | labs, Module 6, "Stage 3"]
This record is processed by three implementations. A is the reference in Python. B is the C code, compiled for the computer. C is the same C code on the flight controller. For this purpose, the board runs in a replay mode, and receives the recorded samples instead of the sensor data.

[btb.3 | normal | labs, Module 6, "Stage 3"]
The initial state and the tuning parameters are identical. The three outputs are compared sample by sample, and not only at the end. The time at which a difference begins is the most useful information for the search, because the input at this time is known.

[btb.4 | normal | -]
The pair that disagrees contains the diagnosis. In the first case, A and B agree, and C deviates. The source code of B and C is identical, so the port is correct, and the cause is in the target.

[btb.5 | normal | -]
Possible causes in the target are the compiler options, a stack overflow, a variable that is changed by an interrupt, or samples that were damaged in the transfer. The last one is excluded with a checksum over the replayed data.

[btb.6 | normal | -]
In the second case, B and C agree, and A deviates. The target is correct, and the port or the numeric type is the cause. This can be examined on the computer with a debugger. With only two implementations, a deviation is detected, but it isn't localised. That's the reason for the third one.

[btb.7 | normal | labs, Module 6, "Acceptance criteria"]
The lab specifies the tolerances. Between Python and C, the limit for the attitude is five times ten to the minus four radians, which is about three hundredths of a degree. Between the two versions in C, the limit is five times smaller, because the source code and the numeric type are the same.

[btb.8 | normal | -]
In our test of the propagation, single precision used less than a third of the first tolerance. The limit can be met with a correct implementation, but the margin is small. If the difference increases steadily, a systematic term is the probable cause, for example a constant that was written with too few digits.

[btb.9 | key | labs, Module 6, "Stage 3"]
The back to back test uses one record, three implementations, and a comparison at every sample. The pair that disagrees shows whether the port or the target is the cause.

## live | 5 · Live operation

[live.1 | normal | labs, Module 6, "Stage 4"]
After the replay, the filter receives the real sensor data. It runs in the cycle of the gyroscope, from the interrupt or from the main loop. The algorithm hasn't changed since the last test. The new elements are the timing and the real environment.

[live.2 | normal | labs, Module 6, "Stage 4"]
The telemetry contains the attitude, the bias, the diagonal of the covariance matrix and the innovations. A rate of fifty hertz is sufficient for the supervision. At the same time, the raw sensor data are recorded at the full rate.

[live.3 | normal | labs, Module 6, "Stage 4"]
The raw data make every event reproducible. If the live filter shows an unexpected behaviour, the same record is processed by the reference, step by step. Without raw data, only the symptom is available. For the same reason, satellites transmit raw sensor data to the ground after an anomaly.

[live.4 | normal | m06.L4]
Specific situations are then tested. If the vehicle is moved sideways without a rotation, the accelerometer measures an acceleration in addition to gravity, and its direction is wrong. If the filter rejects such measurements, as discussed in lecture four, the estimated attitude stays constant.

[live.5 | normal | labs, Module 6, "Acceptance criteria"]
The quantitative criterion is the consistency of the innovations. The normalised innovation squared compares each innovation with its predicted covariance. For a unit vector measurement, it has two degrees of freedom. For a consistent filter, its average is close to two.

[live.6 | normal | -]
The distribution gives a second criterion. With two degrees of freedom, the probability that the value exceeds a limit is the exponential function of minus half the limit. For a probability of five percent, the limit is about six. A consistent filter therefore exceeds the value of six in one of twenty updates.

[live.7 | normal | -]
The diagram shows both cases with simulated data. If the measurement noise is fifty percent larger than assumed, the average increases from two to four point five, and one quarter of the values exceeds the limit. A much smaller average means that the assumed noise is too large. The lab asks you to state the fraction inside the limits, and to explain it.

[live.8 | normal | labs, Module 6, "Acceptance criteria"]
The board also monitors two health indicators. The norm of the quaternion must remain at one, and the smallest eigenvalue of the covariance matrix must remain positive. A drift of one of them precedes an invalid estimate, so these indicators give an early warning.

[live.9 | key | labs, Module 6, "Stage 4"]
The estimate is transmitted at a low rate, and the raw data are recorded at the full rate. The normalised innovations verify the consistency. The quaternion norm and the covariance are monitored on board.

## time | 6 · Timing budget

[time.1 | normal | -]
The filter on the target has a requirement that the Python program never had. In every cycle, it must finish before the next sample arrives. A sample that is missed isn't integrated, and at a rate of two hundred degrees per second, one missing sample causes an attitude error of two tenths of a degree.

[time.2 | normal | labs, Module 3, "Why this lab"]
The sampling interval has the same effect. If the real rate deviates from the nominal one by one percent, and the program uses the nominal interval, a rotation of ninety degrees is estimated with an error of zero point nine degrees. The propagation therefore uses the measured time stamps, and it bridges a missing sample with the longer interval.

[time.3 | normal | STM32F405 datasheet, DS8626, §2]
The budget follows from the clock. The processor runs at one hundred and sixty eight megahertz. With one thousand samples per second, that's one hundred and sixty eight thousand clock cycles per sample.

[time.4 | normal | labs, Module 6, "Acceptance criteria"]
The filter may use at most thirty percent of the period in the worst case. That's about fifty thousand cycles, or three hundred microseconds. The other functions share the remaining part.

[time.5 | normal | -]
An estimate before the measurement shows whether the budget is realistic. The propagation of a covariance matrix with six rows and columns needs two matrix products, each with six to the power of three multiplications, and nearly as many additions. The sum is four hundred and thirty two pairs. With ten cycles for each pair, including the memory access, that's four thousand three hundred cycles, less than a tenth of the budget.

[time.6 | normal | -]
The limit of thirty percent contains a reserve for other functions, such as the attitude controller, the radio link, the data recording and the range sensor. Changes later in the project also need computing time. Processor load is therefore managed as a budget with a margin, like mass and power.

[time.7 | normal | labs, Module 6, "Stage 5"]
The measurement uses the cycle counter of the processor. It's read before and after each step, for at least ten thousand calls. The report contains the mean and the worst case, separately for the propagation, each update and the reset.

[time.8 | normal | labs, Module 6, "Stage 5"]
The large number of calls is necessary, because the execution time isn't constant. In some cycles, only the propagation is active, and in others, all the updates coincide. Interrupts and the wait states of the memory add to it. The mean describes the processor load, but the deadline is violated by the worst case.

[time.9 | normal | -]
A measured maximum isn't a proven upper limit. It's the largest value that has occurred so far, and the budget contains a margin for this reason. For safety critical software, a static analysis of the worst case execution time is done in addition.

[time.10 | normal | labs, Module 6, "Acceptance criteria"]
The final criterion is a continuous run of at least ten minutes without a missed sample. At one kilohertz, that's six hundred thousand cycles, and the counter of missed samples must be zero. The counter is part of the telemetry, so a violation is detected during the run.

[time.11 | normal | labs, Module 6, "Stage 1" and "Stage 5"]
If the budget is exceeded, the measured table determines the optimisation. Typical causes are an accidental double precision constant, a matrix product with many zeros, or an update rate that is higher than necessary. A change without a measurement often improves a step that hardly contributes.

[time.12 | key | labs, Module 6, "Acceptance criteria"]
At one kilohertz, the period is one millisecond, and the filter gets thirty percent of it in the worst case. Each step is measured over at least ten thousand calls, and the report contains the mean and the maximum.

## val | 7 · Scope of the evidence

[val.1 | normal | -]
At this point, the three implementations agree, and the timing is correct. This doesn't prove that the attitude is correct. The back to back test shows that the embedded filter equals the reference. If the reference contains a wrong sign, all three contain it.

[val.2 | normal | -]
The test is a verification of the implementation, and not a validation of the filter. The distinction is important for the test report, because each statement needs the test that supports it.

[val.3 | normal | -]
The filter itself was tested in the module project, with a Monte Carlo simulation. There, the true state is known, and the consistency can be evaluated. However, the simulation contains only the errors that were modelled.

[val.4 | normal | -]
The missing element is a test of the complete chain against an independent physical reference. For example, the vehicle is rotated by ninety degrees against a machinist's square, and the estimate is compared with this angle. It's then returned to the start position, and the estimate has to return as well.

[val.5 | normal | -]
This test finds errors that neither the simulation nor the replay can find. Examples are an exchanged axis, a sensor that is mounted differently than assumed, or a scale factor error. For a satellite, the corresponding steps are the alignment measurement and the end to end polarity test before the launch.

[val.6 | normal | labs, Module 6, "Review"]
In the next lab, the estimate controls the motors. A constant attitude error of the filter becomes a constant attitude error of the vehicle, and the controller can't detect it. The physical reference is therefore a precondition for the first run with propellers.

[val.7 | key | labs, Module 6, "Review"]
Three tests support three statements. The back to back test shows that the implementation equals the reference. The simulation shows that the filter is consistent. The physical reference shows that the filter matches this vehicle. All three are required before the propellers are mounted.

## recap | Summary

[recap.1 | normal | -]
The filter was moved from Python to the target in steps, and each step changed one element only. The first step changed the language and the numeric type, the second one the processor, and the third one the sensors.

[recap.2 | normal | -]
Single precision is sufficient, if the critical operations are known. The back to back test with three implementations localises a fault. The worst case execution time is measured against a budget of thirty percent.

[recap.3 | normal | -]
The raw data are always recorded, because only a reproducible event can be analysed. Agreement with the reference doesn't replace a test against a physical angle.

[recap.4 | plain | labs, Module 6]
The lab takes eight to twelve hours, distributed over one or two weeks. A good start is the design on paper, with the tolerances defined before the first test.

[recap.5 | plain | -]
The next video covers the attitude control on a test stand, from the identification of the plant to the comparison of the measured step response with the simulation. There, the estimate closes a control loop for the first time.
