# h01.L9 Autonomous hover

## open | Introduction

[open.1 | normal | labs, Module 10, "Goal"]
This video describes the autonomous flight of the vehicle, from the test of the flight code on the target to a take off, a hover and a landing without a pilot. It's the subject of the lab in Module ten. The estimator, the controller and the guidance of the previous labs operate together for the first time.

[open.2 | normal | JPL news, 19 April 2021]
The first flight of the Mars helicopter Ingenuity had the same profile. In April twenty twenty one, it climbed to three metres, hovered for thirty seconds, and landed after a total of thirty nine seconds. The data reached the Earth more than three hours later, so an intervention during the flight wasn't possible.

[open.3 | normal | -]
In our lab, a safety pilot is present, but the time is also too short for a decision. In a free fall from eighty centimetres, the vehicle reaches the floor after four tenths of a second, with a speed of four metres per second. Every reaction to a fault therefore has to be defined, implemented and tested before the flight.

[open.4 | normal | labs, Module 10, "Prerequisite"]
We assume that the altitude hold and the landing of the previous video work, and that the simulation campaign of Module ten has been passed. The flights take place indoors and on the tether. The equations of the controller and the flight code aren't shown, because they're part of your project.

[open.5 | normal | - | pause]
The video has seven sections. They cover the flight code on the target, the test with hardware in the loop, the thrust measurement, the position from optical flow, the modes and fault reactions, the flight sequence, and the comparison with the simulation.

[open.6 | key | labs, Module 10, "Stages"]
After this video, you can state the evidence that is necessary before an autonomous flight, plan a test with hardware in the loop, including its latency, and explain the error sources of an optical flow sensor. You can also define the reactions to faults, and compare a flight with its simulation in a verifiable form.

## tgt | 1 · Flight code on the target

[tgt.1 | normal | labs, Module 10, "Stage 1"]
The first stage takes place on the bench, without propellers. The flight code has passed its tests on the computer. It's now compiled for the flight controller, with the same compiler warnings enabled, and it runs in the control loop at the rate that was used in the simulation.

[tgt.2 | normal | labs, Module 10, "Stage 1"]
The first question is the execution time. It's measured with a hardware timer over sixty seconds, and the worst case is reported. It must be below fifty percent of the period. At one kilohertz, that's five hundred microseconds. The remaining half is the reserve for interrupts, telemetry and later changes.

[tgt.3 | normal | labs, Module 10, "Stage 1"]
The second question is the numerical result. Recorded samples of the inertial sensor are sent to the flight controller over U S B. It computes the outputs and returns them, and they're compared with the outputs of the Python functions. This method is called processor in the loop.

[tgt.4 | normal | STM32F405 datasheet, DS8626, §2]
A small difference is expected, because the floating point unit of the processor uses single precision, and Python uses double precision. The tolerance is derived from this fact and written down before the comparison. A tolerance that is selected after the comparison isn't evidence.

[tgt.5 | normal | labs, Module 10, "Stage 1"]
The third question concerns invalid inputs. The same edge cases as in the module are applied on the target, for example values that aren't numbers, or values out of range. The outputs must remain finite and within their limits. An invalid number that enters an integrator remains there permanently.

[tgt.6 | normal | -]
This is a typical failure mode of recursive algorithms. If one sample of the gyroscope is invalid, the filter state becomes invalid in the same cycle, and all later outputs as well. The detection is a check of each input before it's used. The reaction is to skip the sample and to count the event.

[tgt.7 | key | labs, Module 10, "Stage 1"]
The worst case of the execution time is below half of the period. The outputs agree with the reference within a tolerance that was justified in advance. Invalid inputs don't propagate to the motor commands.

## hil | 2 · Hardware in the loop

[hil.1 | normal | labs, Module 10, "Stage 2"; PX4 Guide, "Hardware in the Loop Simulation (HITL)"]
In the second stage, the flight controller operates in a closed loop with a simulation. The board runs all of its software, with the estimator, the controller and the allocation. The motors are off, and the vehicle exists only as a model on the computer.

[hil.2 | normal | labs, Module 10, "Stage 2"]
In each step, the computer sends the simulated measurements of the gyroscope, the accelerometer, the range and the optical flow. The flight controller returns four motor commands. The model applies these commands, computes the next state, and the cycle is repeated.

[hil.3 | normal | -]
The algorithms were already tested in the simulation on the computer. The new elements are the real processor, the real timing, and the communication. In the first simulation, the model waited until the controller had finished. Now, two devices run in parallel, and each message needs time.

[hil.4 | normal | -]
This time can be calculated. A message with all measurements has a length of about forty bytes. On a serial line, each byte needs ten bits, including the start and the stop bit. At a common rate of about one hundred fifteen thousand bits per second, the transmission takes three and a half milliseconds.

[hil.5 | normal | -]
At a loop rate of one kilohertz, this is three and a half periods, and the answer needs additional time. In a control loop with a crossover frequency of twenty radians per second, a round trip of seven milliseconds costs eight degrees of phase margin. The latency isn't negligible.

[hil.6 | normal | labs, Module 10, "Stage 2"]
There are two solutions. The first one is a faster connection. The second one is a protocol that is locked to the steps. The model waits for the answer before it continues. The simulation then runs slower than real time, but the result doesn't depend on the transmission time.

[hil.7 | normal | labs, Module 10, "Stage 2"]
Each message contains a sequence number and a checksum. The sequence number shows a lost message, and the checksum shows a damaged one. The latency of the round trip is recorded for every message. The lab permits no loss without an explanation.

[hil.8 | normal | labs, Module 10, "Stage 2"]
The measured latency is then added to the simulation on the computer. The hover and the step response are repeated in both environments with the same random numbers. The results must agree within a tolerance that was predicted. If they don't, the difference is caused by the target or by the interface.

[hil.9 | normal | labs, Module 10, "Stage 2"]
The most important use of this set up is the test of faults. The loss of the range sensor is injected during the simulated flight, and the vehicle has to change to the gentle descent. A tilt of forty degrees is injected, and the motors have to be disarmed. With the real vehicle, these tests would be dangerous.

[hil.10 | normal | -]
The method also has a limit. The dynamics, the noise and the aerodynamics are still models. If the simulated thrust is wrong, the test with hardware in the loop agrees with the simulation, and the flight doesn't. The next stage addresses the largest uncertainty of the model.

[hil.11 | key | labs, Module 10, "Stage 2"]
The test with hardware in the loop verifies the timing, the communication and the fault reactions on the real board. The latency is measured and included in the simulation. The physical model isn't verified by this test.

## thr | 3 · Thrust measurement

[thr.1 | normal | labs, Module 10, "Stage 3"]
The controller computes forces, but the hardware receives motor commands. The relation between them has been an assumption, taken from a datasheet or from a similar motor. In this stage, it's measured for each motor, and the model is updated with the result.

[thr.2 | normal | labs, Module 10, "Stage 3" and "Safety rules"]
The frame is clamped to a stand, with a digital scale under the arm. The command is first checked without propellers. The propellers are then mounted, and nobody may be in their plane. Eye protection is mandatory, as in the test on the hinge stand.

[thr.3 | normal | -]
The set up itself can falsify the measurement. The propeller accelerates air downwards. If this flow hits the plate of the scale, it adds a force in the opposite direction, and the measured thrust is too small. The arrangement has to let the air pass beside the scale.

[thr.4 | normal | labs, Module 10, "Stage 3"; m10.L1]
The command is increased in steps, and the thrust is recorded at each step. The relation isn't linear, because the thrust is proportional to the square of the rotor speed. If the speed is doubled, the thrust is four times larger. A curve is fitted to the points, and its inverse is used in the allocation.

[thr.5 | normal | PX4 Guide, "Multicopter PID Tuning Guide"]
The battery voltage has to be recorded with every point. As an approximation, the speed of the rotors at a constant command is proportional to the voltage. If the voltage decreases by one seventh, about a quarter of the thrust is lost.

[thr.6 | normal | -]
The effect on the hover command follows directly. The rotor speed for the hover is constant, so the command has to increase by the inverse ratio of the voltages, which is seventeen percent in this example. A measurement without the voltage could therefore reject a correct model, or accept a wrong one.

[thr.7 | normal | labs, Module 10, "Stage 3"]
The criterion of the lab is the hover command. The measured value has to be within ten percent of the prediction. If it isn't, the model is updated, and the complete simulation campaign is repeated, because the previous results belong to a different vehicle.

[thr.8 | key | labs, Module 10, "Stage 3"]
The relation between the command and the thrust is measured for each motor, together with the battery voltage. If the hover command deviates by more than ten percent, the model is updated and the campaign is repeated.

## flow | 4 · Position from optical flow

[flow.1 | normal | labs, Module 10, "Stage 4"]
In the previous lab, only the tether limited the lateral drift. Now the vehicle has to hold its position, with a root mean square error below fifteen centimetres over thirty seconds. This requires a measurement of the horizontal motion.

[flow.2 | normal | PX4 Guide, "Optical Flow"]
The measurement comes from the camera on the lower side of the vehicle. It compares consecutive images of the floor and determines their displacement. The result is an angular rate, which is called the optical flow. The camera doesn't recognise objects, and it doesn't measure a position.

[flow.3 | normal | PX4 Guide, "Optical Flow"]
The horizontal speed is derived from this angular rate. If the vehicle moves with the speed v at the altitude h, the direction to the point on the floor below it turns with the rate v divided by h. The speed is therefore the flow multiplied by the altitude. This is the reason for the range sensor on the same board.

[flow.4 | normal | -]
The relation also shows the influence of the altitude error. An error of ten percent in the altitude gives an error of ten percent in the speed, and the gain of the position loop changes by the same factor.

[flow.5 | normal | PX4 Guide, "Optical Flow"]
A rotation of the vehicle also moves the image. If the vehicle tilts at a constant position, the camera measures a flow, although the horizontal speed is zero. At an altitude of eighty centimetres, a rotation of seven degrees per second produces the same flow as a speed of ten centimetres per second.

[flow.6 | normal | PX4 Guide, "Optical Flow"]
The gyroscope measures this rotation, so it can be subtracted from the flow. The correction requires the right sign, the same units, and the same time interval for both sensors. If the gyroscope data are delayed by a few milliseconds against the image, a fast rotation still produces an apparent speed.

[flow.7 | normal | PX4 Guide, "Optical Flow"]
The correction is verified by hand. The vehicle is rotated about its horizontal axes without a displacement. The raw flow and the integral of the gyroscope have to agree, and the corrected speed has to remain close to zero. A wrong sign doubles the apparent speed, so it's detected immediately.

[flow.8 | normal | Matek 3901-L0X product page; ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
The floor has to satisfy two sensors. The range sensor needs a bright surface. The camera needs a visible texture and sufficient light, and the manufacturer specifies more than sixty lux. A white sheet alone is suitable for the range, but it has no features for the camera. A bright surface with dark tape satisfies both.

[flow.9 | normal | -]
The position is the integral of the speed, so an error of the speed accumulates. A constant error of one centimetre per second gives thirty centimetres after thirty seconds, which is twice the permitted error. The estimator can't detect this drift, because no sensor measures the absolute position.

[flow.10 | normal | labs, Module 10, "Stage 4"]
The evidence therefore needs an external reference. A mark on the floor and a video of the flight are sufficient for the accuracy that is required here. The estimated position alone would show that the controller follows the estimate. It wouldn't show that the vehicle remains in place.

[flow.11 | key | labs, Module 10, "Stage 4"]
The speed is the flow, corrected by the rotation, and multiplied by the altitude. The position is only integrated, so it drifts. The accuracy is verified with an external reference.

## fdir | 5 · Modes and fault reactions

[fdir.1 | normal | labs, Module 10, "Safety rules"]
In an autonomous flight, the software decides about the start, the abort and the end. The rules for these decisions are defined before the flight, and they're described as a state machine. In satellites, the same function is called fault detection, isolation and recovery.

[fdir.2 | normal | labs, Module 10, "Safety rules"]
The conditions for arming are strict. The vehicle has to be on the ground and level, and the estimator has to be healthy. If one of these conditions isn't satisfied, the motors don't start. A refused start has no consequences, so the rule can be conservative.

[fdir.3 | normal | labs, Module 10, "Safety rules"]
In the air, the situation is different, because switching the motors off causes a fall. Three faults leave the attitude control intact. They're the loss of the range sensor, the loss of the radio link, and an altitude above the ceiling. In these cases, the vehicle holds its attitude, and it descends gently with a fixed thrust below the hover thrust.

[fdir.4 | normal | labs, Module 10, "Safety rules"]
The motors are switched off in two cases only. The first one is the kill switch of the safety pilot. The second one is a tilt of more than thirty five degrees. The planned manoeuvres never reach this value, so it indicates a loss of control. In this state, running motors increase the damage.

[fdir.5 | normal | labs, Module 7, "Safety rules"; labs, Module 10, "Safety rules"]
A comparison with the hinge stand is instructive. In that lab, the loss of the radio link stopped the motors. In flight, it starts a descent. Both rules are correct, because the safe state depends on the situation. On the stand, the vehicle can't fall, and in the air, it can.

[fdir.6 | normal | -]
Satellites have the same dependence on the mission phase. In a normal operation phase, a serious fault leads to a safe mode. During a critical manoeuvre, such as an orbit insertion, the same transition could cause the loss of the mission, so the software continues with redundant units.

[fdir.7 | normal | labs, Module 10, "Safety rules"]
The safety pilot has a second option besides the kill switch. A mode switch returns the vehicle to the manual attitude mode of Module seven. It's used if the behaviour is unusual, but the vehicle isn't in danger. The pilot has to know the position of both switches without looking at them.

[fdir.8 | normal | labs, Module 10, "Safety rules" and "Stage 2"]
Every rule is tested individually, first with hardware in the loop, and then on the bench without propellers. The test report contains the condition, the expected reaction, the observed reaction and the time between them. A reaction that was never triggered in a test isn't a barrier.

[fdir.9 | key | labs, Module 10, "Safety rules"]
Arming requires the ground, a level attitude and a healthy estimator. The kill switch and a large tilt stop the motors, and the other faults lead to a gentle descent. Each reaction is tested before the flight.

## fly | 6 · Flight sequence

[fly.1 | normal | labs, Module 10, "Safety rules" and "Stage 4"]
The flight is prepared like a test campaign. The tether, the surface and the clear area are checked, and the kill switch is tested. The expected result is written down before each flight. Only one parameter is changed between two flights, so each change of the behaviour can be assigned.

[fly.2 | normal | Shi et al. 2019, §I, p. 1; Matek 3901-L0X product page]
The take off is the phase with the least information. The range isn't valid below eight centimetres, and the camera is too close to the floor for a reliable flow. The airflow of the rotors is also deflected by the ground, so the thrust deviates from the model.

[fly.3 | normal | Grip et al. 2018, §III, pp. 5–6]
A position controller would react to invalid measurements in this phase. The Mars helicopter used a different control mode for it. During the first centimetres, only the angular rates were controlled, with a fixed thrust command. The other loops were activated after this phase.

[fly.4 | normal | -]
The same principle is applied in the lab. The vehicle leaves the ground with a defined thrust. The altitude loop starts when the range is valid, and the position loop starts when the flow is valid. At each transition, the reference is initialised with the current estimate, so that the command has no step.

[fly.5 | normal | labs, Module 10, "Stage 4"]
The climb follows a smooth reference up to eighty centimetres, and not a step. The error of the controller remains small, and the thrust stays far from its limits. The hover then lasts thirty seconds. In the first flights, the safety pilot performs the landing manually.

[fly.6 | normal | labs, Module 10, "Stage 4" and "Stage 5"]
The criterion for the hover is met in five consecutive flights. The altitude error is below five centimetres, and the horizontal error below fifteen, both as a root mean square. The autonomous landing is added after this result, and five full cycles without an intervention are required.

[fly.7 | normal | m10.L4]
The statistical value of five successes is limited. If the true probability of success were only fifty five percent, five consecutive successes would still occur in one of twenty cases. The five flights confirm that the simulation campaign describes the vehicle. The probability of success is derived from the hundreds of simulated flights.

[fly.8 | key | labs, Module 10, "Stage 4" and "Stage 5"]
The loops are activated when their measurements are valid, and without a step in the command. The hover is accepted first, and then the complete cycle, each with five consecutive flights.

## cmp | 7 · Comparison with the simulation

[cmp.1 | normal | labs, Module 10, "Stage 6"]
The last stage determines the quality of the model. Each flight is repeated in the simulation, with the same reference, the same gains, the measured mass and the measured thrust curve. The records are drawn over each other.

[cmp.2 | normal | labs, Module 10, "Stage 6"]
The comparison is quantitative. A table contains the hover command, the noise of the attitude, the overshoot of the altitude and the settling time. For each quantity, it states the value from the simulation, the value from the flight, and the difference.

[cmp.3 | normal | labs, Module 10, "Stage 6"]
Each difference needs a physical explanation. The model of Module ten neglects several effects on purpose. These are the aerodynamic drag, the dynamics of the motors, the gyroscopic torque of the rotors, and the ground effect. Each effect produces a characteristic trace in the data.

[cmp.4 | normal | -]
An explanation remains a hypothesis until a measurement supports it. If the ground effect is suspected, the flight is repeated at a larger altitude. If the vibration of the motors is suspected, the spectrum of the attitude noise is compared with the rotor speed. One experiment tests one hypothesis.

[cmp.5 | normal | -]
A numerical example shows the reasoning. A hover command that is five percent higher than predicted can be caused by a larger mass, or by a lower voltage. The mass is verified with a scale. The voltage is in the record, so the prediction can be corrected with it. If the offset remains, and the mass is confirmed, the thrust curve has to be measured again.

[cmp.6 | normal | -]
If no explanation is found, the report states this. It lists the difference, the excluded causes, and the next measurement. In a review, an open point with a plan is acceptable. An unexplained difference that isn't mentioned is a finding.

[cmp.7 | key | labs, Module 10, "Stage 6"]
The flight is repeated in the simulation with the measured parameters, and the differences are listed with numbers. Each explanation is supported by a measurement, and open points are documented.

## recap | Summary

[recap.1 | normal | -]
The flight code was verified on the target, then in a closed loop with a simulated vehicle, and finally in flight. Each stage added one element, namely the processor, the interface, and the physical environment.

[recap.2 | normal | -]
The thrust measurement and the optical flow connect the model with the hardware. The fault reactions depend on the flight phase, and each one has been triggered in a test before the first take off.

[recap.3 | plain | labs, Module 10]
The lab takes four to six sessions of two to three hours. The report has at most four pages, with one diagram for each stage, the results of the safety tests, and the table of differences between the simulation and the flight.

[recap.4 | plain | -]
This video concludes the series. The nine videos followed the development of a flight control system, from the selection of the hardware and the safety concept to the sensor characterisation, the estimation, the control, and the autonomous flight. The same sequence of verification steps is used for the attitude control system of a satellite.
