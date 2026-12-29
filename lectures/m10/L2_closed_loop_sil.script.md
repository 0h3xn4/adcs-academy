# m10.L2 Closed-loop software-in-the-loop

## open | Introduction
[open.1 | normal | NASA Tech Briefs NPO-30689, 2004]
This lecture is about the closed control loop in a simulation. The flight software runs on a workstation, and the vehicle is replaced by the model of the previous lecture. This arrangement is called software-in-the-loop. It's the first environment in which the complete algorithms of navigation and control work together.
[open.2 | normal | -]
The simulation answers questions that no single part can answer. Does the control loop remain stable with noisy measurements? What happens if the mass differs from the assumed value? How much delay is permitted? These questions concern the interaction of the parts, and the errors usually occur at the interfaces between them.
[open.3 | normal | -]
The results are only useful if the simulation is set up correctly. The software must not know more than it would know in flight, and its performance must be compared with numerical requirements. A trajectory that looks good isn't a result. Both topics therefore have the same weight here as the control laws.
[open.4 | normal | - | pause]
We assume that you know the model from the previous lecture, the error quaternion, and the cascade control and the PID controller from the seventh module. Two derivations are left to you. These are the altitude error that a wrong mass causes, and the attitude error that a gyro bias causes.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one describes the structure of the simulation, and section two the cascade. Sections three and four treat the position controller, and the commands for thrust and attitude. Section five examines the accelerometer, and section six the attitude filter. Section seven is about time and delay, and section eight about the requirements.
[open.6 | key | -]
After this lecture you can build a software-in-the-loop simulation of a quadrotor. You can explain the purpose of each control loop, and what an accelerometer measures in flight. You can also test the system against requirements, and state for which cases they're fulfilled.

## sil | 1 · Software in the loop
[sil.1 | normal | -]
The simulation has two parts. The first is the plant. It contains the true state, the true parameters and the equations of motion. The second is the flight software. It contains the estimator, the controllers and the control allocation. Two interfaces connect them, the sensor measurements in one direction, and the rotor thrusts in the other.
[sil.2 | normal | NASA Tech Briefs NPO-30689, 2004]
Why don't we test on the flight computer from the beginning? A test bed with the target processor is expensive, and several developers have to share it. Debugging tools are often missing in such an environment. Most of the flight software doesn't depend on the processor, so it can be tested on any workstation.
[sil.3 | normal | NASA Tech Briefs NPO-30689, 2004]
There's a limitation. The timing on a workstation differs from the timing on the target processor. The simulation doesn't show whether the software finishes its calculations in time. It examines the algorithms and their interaction. Execution time and hardware interfaces need later tests on the real computer.
[sil.4 | normal | -]
The most important rule concerns information. The flight software receives only the outputs of the sensors, with noise and bias. It never reads the true state. It also uses its own set of parameters, the nominal values. The plant has a second set, which may be different. The two sets are separate objects in the program.
[sil.5 | normal | -]
In our example, the nominal mass is one point six kilograms. The plant may have a mass that's up to twelve percent higher or lower, for example because of a different battery. The software doesn't receive this information. The simulation then shows whether the controller can tolerate the difference.
[sil.6 | normal | -]
The sensor models are simple. The rate gyro and the accelerometer have white noise and a constant bias. The position and the velocity come from an external system with white noise only. All sensors deliver a value every four milliseconds. The random numbers have a fixed seed, so every run can be repeated exactly.
[sil.7 | key | -]
A software-in-the-loop simulation separates the plant from the flight software. Only measurements and commands cross the boundary. The true state and the true parameters remain in the plant. The simulation examines algorithms, not execution times.

## casc | 2 · The control cascade
[casc.1 | normal | -]
A quadrotor can accelerate sideways only by an inclination. The controller therefore follows the chain of the previous lecture in the reverse direction. It consists of several loops, and each loop calculates the command for the next inner loop. Only the innermost result is sent to the rotors.
[casc.2 | normal | -]
The position controller calculates a desired acceleration. From this, a geometric step derives the total thrust and the desired attitude. The attitude controller calculates a desired angular velocity. The rate controller calculates the torques. Finally, the control allocation distributes the thrust and the torques to the four rotors.
[casc.3 | normal | FBS §15.4, p. 15-18]
This structure is called cascade control. It uses one group of actuators and several measured quantities. The outer controller doesn't act on the actuator directly. It changes the reference value of the inner controller. The inner controller ensures that its own quantity follows this reference.
[casc.4 | normal | FBS §15.4, p. 15-19]
The inner loop has two advantages. It reduces the effect of disturbances and uncertain parameters before they reach the outer loop. It also simplifies the design of the outer loop. The controllers are designed one after the other, and the design starts with the innermost loop.
[casc.5 | normal | FBS Example 12.9, pp. 12-27–12-28]
The outer loop assumes that the inner loop follows its command almost perfectly. This is only valid if the inner loop is clearly faster. An example in the literature, a vectored-thrust aircraft, uses a bandwidth of one radian per second for the position, and ten radians per second for the inclination.
[casc.6 | normal | -]
We've measured the influence of this ratio with our own vehicle. The commanded step is two metres to the north, without sensor errors. With an attitude loop that's four times faster than the position loop, the overshoot is twenty-four centimetres. With a ratio of two, it's the same. With equal speeds, it increases to forty centimetres.
[casc.7 | normal | -]
If the attitude loop is only half as fast as the position loop, the oscillation doesn't decay. After twenty seconds, the vehicle swings by several metres. Each controller would be stable on its own. The instability results only from the combination, and this is exactly what the simulation of the complete loop is for.
[casc.8 | key | FBS §15.4, p. 15-19]
In a cascade, each loop supplies the command for the next inner loop. The inner loops must be faster than the outer ones. Design and test the loops from the inside to the outside, and verify the assumption about the speed in the complete simulation.

## pos | 3 · Position control
[pos.1 | normal | -]
The outermost loop compares the desired and the measured position. For each of the three world axes, a PID controller calculates an acceleration. The proportional part reacts to the position error, the derivative part to the velocity, and the integral part to errors that remain for a longer time.
[pos.2 | normal | -]
The command must be limited. A large position error would otherwise require an extreme inclination. The horizontal limit keeps the inclination moderate. In our example it's six metres per second squared. The vertical limit ensures that the thrust remains positive, because the rotors can't pull the vehicle down.
[pos.3 | normal | -]
Why is the integral part necessary? The controller converts the desired acceleration into a force with the nominal mass. If the true mass is different, the force is wrong, and the vehicle doesn't stay at the desired altitude. Without an integral part, a constant altitude error remains.
[pos.4 | normal | -]
The diagram shows the altitude in our simulation. The plant is twelve percent heavier than the nominal value. Without the integral part, the vehicle sinks by twenty-four centimetres and remains there. With a plant that's twelve percent lighter, it rises by the same amount. How this error depends on the gain is your derivation.
[pos.5 | normal | FBS §11.1, p. 11-4]
With the integral part, the error returns to zero. The reason is general. If the loop reaches a steady state, the integral is constant, and this is only possible with an error of zero. The proof doesn't need the exact value of the mass. It only assumes that a steady state exists.
[pos.6 | normal | -]
But the integral part needs time. In our example, the vehicle first sinks by twenty-one centimetres. It takes six and a half seconds until the error is smaller than ten centimetres. During the step manoeuvre, the integral part also contributes to the overshoot. It removes constant errors, and it slows down the final approach.
[pos.7 | key | FBS §11.1, p. 11-4]
The position controller supplies a limited acceleration in the world frame. The integral part removes the constant error of a wrong mass, provided that the loop is stable. It doesn't prevent the temporary error at the beginning. The requirements must take this into account.

## att | 4 · Thrust, attitude and allocation
[att.1 | normal | M&C §3.3.1, p. 79]
The next step converts the acceleration into commands. According to Newton's law, the rotors must supply the desired acceleration minus gravity, multiplied by the mass. This gives a force vector in the world frame. Its magnitude is the total thrust, and its direction determines the inclination of the vehicle.
[att.2 | normal | M&C §2.4, p. 27]
The rotors push only along the negative third body axis. The third axis of the desired attitude is therefore known. The rotation about this axis is still free, and it's fixed by the desired heading. The three axes, expressed in the world frame, are the rows of the desired attitude matrix.
[att.3 | normal | -]
The construction of the other two axes requires care. The heading is defined by the horizontal projection of the first body axis. A simple cross product gives a slightly different heading if the vehicle is inclined. The deviation is small, so it's easy to overlook. Finding the exact construction is part of the exercise.
[att.4 | normal | M&C §7.2, Eq. (7.2), p. 289]
The attitude controller compares the desired and the estimated attitude with the error quaternion. It's the product of the estimated quaternion and the inverse of the desired one. For small errors, twice the vector part is the rotation angle about the three body axes. The controller multiplies it with a gain.
[att.5 | normal | M&C §7.2, Eq. (7.12), p. 291]
A quaternion and its negative describe the same attitude. If the scalar part of the error is negative, the simple control law turns the vehicle the long way round. The sign of the scalar part must therefore be included. This is one factor in the program, and its absence is visible only in large manoeuvres.
[att.6 | normal | -]
The rate controller works directly with the gyro measurement. It's the innermost and fastest loop, and it's a PID controller for each body axis. The gyro bias acts here like a small error of the measured rate. The next lecture transfers exactly this algorithm to the programming language of the flight computer.
[att.7 | normal | PX4 Parameter Reference, CA_METHOD]
The control allocation uses the inverse mixer matrix. Afterwards, each thrust is limited to the range between zero and the maximum. If one rotor reaches a limit, the total thrust and all three torques change. The autopilot P X four offers this simple method, and a second one that removes the saturation step by step.
[att.8 | normal | PX4 Parameter Reference, MC_YAW_WEIGHT]
In our step manoeuvre, rotors reach both limits at the beginning, but only for twelve milliseconds. The loop remains stable. If the authority isn't sufficient for all commands, the yaw axis should be reduced first. It has the smallest control authority, and it isn't critical for a stable hover.
[att.9 | key | -]
The desired force determines the thrust and the inclination, and the heading determines the remaining rotation. The error quaternion with the correct sign supplies the shortest rotation. The allocation inverts the mixer matrix and has to respect the limits of the rotors.

## spec | 5 · What the accelerometer measures
[spec.1 | normal | Martin & Sarras 2016, §II, p. 2]
The attitude can't be measured directly. An inertial measurement unit contains rate gyros and accelerometers. An accelerometer doesn't measure the acceleration of the vehicle. It measures the specific force. This is the sum of all external forces except gravity, divided by the mass.
[spec.2 | normal | -]
In vector form, the specific force is the acceleration minus gravity. If the sensor lies on a table, the acceleration is zero. The table supports it with an upward force, so the measurement has the magnitude of gravity and points upward. In free fall, the measurement is zero, although the vehicle accelerates.
[spec.3 | normal | -]
The measurement at rest contains information about the inclination. On a surface that's inclined by twenty degrees, the first axis measures three point four metres per second squared, and the third axis minus nine point two. The ratio of the two components gives the angle. An inclinometer uses this principle.
[spec.4 | normal | Martin & Sarras 2016, §I, p. 1]
Many attitude filters assume that this is also valid in flight, so that the accelerometer indicates the direction of gravity in the body frame. According to Martin and Sarras, this is a rather poor approximation for a quadrotor. The reason is the force that acts on the vehicle.
[spec.5 | normal | Martin & Sarras 2016, §II, p. 2]
In our model, the thrust is the only force except gravity. It always points along the negative third body axis. The specific force therefore has the components zero, zero, and minus thrust divided by mass. The first two components are zero for every inclination, because the table is missing.
[spec.6 | normal | -]
The table compares the two cases for twenty degrees. In flight at constant altitude, the third component is minus ten point four metres per second squared, and the others are zero. The sensor reports the same direction as in level flight. A single measurement contains no information about the inclination.
[spec.7 | normal | Martin & Sarras 2016, §§I–II, pp. 1–2]
On a real vehicle, the rotors also produce a drag force that depends on the velocity. It's small, but it dominates the first two components of the measurement. Estimators can use this effect to determine the velocity. Our model neglects it, and this belongs to the list of assumptions.
[spec.8 | normal | -]
Is the accelerometer useless then? No. If the vehicle holds its position for a longer time, its mean acceleration is zero. The mean thrust is then vertical, and the vehicle is level on average. The sensor therefore supplies a weak statement about the long-term mean value, and not about the present attitude.
[spec.9 | key | -]
An accelerometer measures the specific force, which is the acceleration minus gravity. In an ideal quadrotor, only the thrust is measured, and it always lies on the third body axis. The measurement indicates the vertical direction only on average over a longer time.

## filt | 6 · The complementary filter
[filt.1 | normal | -]
Two sensors with different errors are available. The integration of the gyro follows every fast movement, but the bias is integrated too, so the attitude error increases with time. The accelerometer has no such drift, but its statement is noisy, and it's only valid on average. The filter combines the advantages of both.
[filt.2 | normal | M&C §6.2.2, Eqs. (6.60)–(6.61), p. 251]
Each step consists of a prediction and a correction. The prediction rotates the estimated quaternion with the measured angular velocity over one sampling interval. For a constant rate, there's an exact formula, which you know from the first module. This part alone would be a pure integration of the gyro.
[filt.3 | normal | -]
The correction compares two directions, the measured vertical direction from the accelerometer, and the predicted direction from the attitude matrix. The estimate is rotated by a small fraction of the difference. The correction is only made if the magnitude of the specific force is close to gravity. This condition is called a gate.
[filt.4 | normal | FBS §15.4, pp. 15-23–15-24]
The name of the filter comes from the frequency domain. The integrated gyro signal passes through a high-pass filter, and the accelerometer signal passes through a low-pass filter. The sum of the two transfer functions is one. A correct signal is therefore not changed, and the errors are attenuated in different frequency ranges.
[filt.5 | normal | -]
What happens without this combination? In the first experiment, the software uses only the gyro. The error of the vertical direction grows by about seventeen degrees per minute. The position error nevertheless remains below ten centimetres for two minutes, because the integral part of the position controller compensates for it. Then the vehicle becomes unstable.
[filt.6 | normal | -]
In the second experiment, the software uses only the accelerometer for the attitude. The estimate always shows a level vehicle, apart from noise. A real inclination isn't noticed, so the outer loops receive no information about it. Within six seconds the error grows to more than fifty degrees. The vehicle hits the ground after seven and a half seconds.
[filt.7 | normal | -]
With both sensors, the error of the vertical direction remains below one degree in hover. The bias of our gyro is about two tenths of a degree per second. The filter thus works as intended. How the remaining error depends on the bias, the gain and the sampling interval is your second derivation.
[filt.8 | normal | FBS §15.4, p. 15-24]
The filter has two limitations. The heading isn't corrected, because a rotation about the vertical direction doesn't change the accelerometer signal. In our run it drifts by twelve degrees in one minute. In addition, the filter doesn't estimate the bias. A Kalman filter can do this, but it requires a model of the complete system.
[filt.9 | key | -]
The complementary filter combines a fast sensor that drifts with a noisy sensor that doesn't drift. Neither of them is sufficient alone. The heading needs an additional sensor. A small position error doesn't prove that the attitude estimate is correct.

## time | 7 · Loop order and delay
[time.1 | normal | -]
A digital control loop has a fixed order. In each cycle, the sensors are sampled first. The filter updates the attitude, the controllers calculate the torques, and the allocation determines the thrusts. Then the plant is integrated over one interval with constant thrusts. This order is part of the specification.
[time.2 | normal | -]
If the order is changed, the software still runs. If the filter is called after the controllers, for example, the controllers use the attitude of the previous cycle. This is an additional delay of four milliseconds. It isn't visible in a normal run, but two implementations no longer agree number for number.
[time.3 | normal | NASA, H. Grip, 27 May 2021]
Larger delays are dangerous. During the sixth flight of the Mars helicopter Ingenuity, one image of the navigation camera was lost. All later images received wrong time stamps. The navigation software then corrected the estimate with old information. The vehicle began to oscillate, with inclinations of more than twenty degrees.
[time.4 | normal | NASA, H. Grip, 27 May 2021]
The helicopter landed safely, about five metres from the planned position. The motors, the sensors and the control law had no defect. The error was only in the relation between measurement and time. According to the report, one reason for the safe landing was the stability margin of the controller.
[time.5 | normal | -]
In the simulation, this margin can be measured. From the fourth second on, the controllers receive the estimated attitude with an additional delay. With eighty milliseconds, the vehicle still hovers. The largest inclination increases from three tenths of a degree to seven tenths. The position error doesn't change visibly.
[time.6 | normal | -]
With one hundred and fifty milliseconds, an oscillation begins and grows in each period. The vehicle hits the ground four seconds after the start of the delay. With one hundred milliseconds, the instability develops slowly, and the crash occurs after about forty seconds. A short test would have been passed.
[time.7 | normal | -]
Two conclusions follow. Every measurement needs the time at which it was taken, and the estimator has to use this time. In addition, the permitted delay belongs in the documentation of the controller. It isn't sufficient to know that the nominal system is stable. You need to know how far it is from instability.
[time.8 | key | -]
The order of the calculations and the sampling interval belong to the specification of the software. Delay reduces the stability margin before it becomes visible in the position. Increase the delay in the simulation until the loop fails, and record the limit.

## req | 8 · Requirements and results
[req.1 | normal | -]
A run becomes a test only through a requirement with a number, a time interval and conditions. We use three requirements for our example. In hover, the position error in each axis must be at most ten centimetres after three seconds. The estimated vertical direction must be correct to one degree.
[req.2 | normal | -]
The third requirement concerns a step of two metres. After three seconds, the position must stay within twenty-five centimetres of the target, and the overshoot must not exceed the same value. All three requirements are evaluated automatically from the recorded true state, and not from the estimate.
[req.3 | normal | -]
The nominal vehicle fulfils all of them. In hover, the largest position error is one point six centimetres, and the largest direction error is eight tenths of a degree. After the step, the vehicle stays within the tolerance from one point two seconds on, and the overshoot is nineteen centimetres.
[req.4 | normal | -]
One successful run isn't sufficient, because it covers only one set of parameters. We therefore vary the mass by up to twelve percent, the moments of inertia by fifteen percent, and the sensor biases. One hundred hover runs are calculated with random combinations. For each run, the largest error after three seconds is recorded.
[req.5 | normal | -]
Only forty-five of the one hundred runs fulfil the hover requirement. The diagram shows the reason. The error is determined almost completely by the deviation of the mass. All runs with a deviation of less than six percent pass, and all runs with more than six and a half percent fail.
[req.6 | normal | -]
What should be done with such a result? The requirement must not be changed quietly until the test passes. There are three proper options. The controller can be improved, the requirement can receive a longer settling time with a justification, or the permitted mass deviation is limited to five percent.
[req.7 | normal | -]
We examine the third option. With a deviation of at most five percent, all one hundred runs pass, and the largest error is eight centimetres. The simulation has thus produced a new requirement for the operation. The mass has to be measured before the flight, and the parameter has to be updated.
[req.8 | normal | -]
The test environment needs checks as well. The recorded states must satisfy the equations of the plant in every step. The software must not have access to the true values. And a deliberately wrong controller has to fail. If the test accepts it, the test is defective and not the controller.
[req.9 | key | -]
A requirement contains a number, a time interval and the conditions. One nominal run isn't sufficient. Vary the parameters, find the limit, and record it. The result is a statement about the range in which the system works, and not only about one case.

## recap | Summary
[recap.1 | normal | FBS §15.4, p. 15-19]
We've closed the control loop around the model with six degrees of freedom. The plant and the flight software are separated, and only measurements and commands are exchanged. The controllers form a cascade from the position to the angular velocity, and every inner loop is faster than the outer one.
[recap.2 | normal | Martin & Sarras 2016, §II, p. 2]
The accelerometer of a quadrotor measures the thrust and not the inclination. The complementary filter therefore combines it with the gyro and uses only its long-term statement. The integral part removes constant errors, but it can also hide a wrong attitude estimate. For this reason, the estimate has its own requirement.
[recap.3 | normal | -]
In the exercise for this lecture, you implement the controllers, the allocation, the filter and the simulation loop, and you select the gains. You derive the altitude error with a wrong mass, and the attitude error with a gyro bias. The requirements of the lesson are different from those in our example.
[recap.4 | key | -]
The next lecture transfers parts of these algorithms to the programming language C. It treats the rules for flight code, the behaviour with invalid inputs, and the comparison of the program with the design model.
