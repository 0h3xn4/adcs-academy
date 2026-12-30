# m07.L4 Attitude control

## open | Introduction
[open.1 | normal | M&C §7.2, p. 289]
This lecture is about the control of the attitude in three dimensions. The task is called regulation. The controller turns the spacecraft to a fixed attitude and brings the rate to zero. We treat a controller with a quaternion, its stability for large angles, and the effects that must be handled in flight software.
[open.2 | normal | M&C §7.1, p. 287]
The last lectures used linear models for one axis. A turn over a large angle has a different character. The equations of motion are nonlinear, the three axes influence each other, the actuators have limits, and the attitude itself has a property that no linear model contains.
[open.3 | normal | -]
Satellites with three-axis control use controllers of this type, for example to point a camera at a ground station, to track the Sun, or to turn before an orbit manoeuvre. The basic law has only two terms. Errors in practice usually come from sign conventions, from the double meaning of the quaternion, or from limited torque.
[open.4 | normal | - | pause]
We assume that you know quaternions from module one, the equations of a rigid body from module two, and the damping ratio of a second-order system. One result is your own work. You derive how the gains of the quaternion controller determine the damping ratio for small errors.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one defines the attitude error, and section two the controller. Section three explains the stability for large angles. Section four describes unwinding, and section five its solution with hysteresis. Section six treats the gyroscopic torque, and section seven the torque limits. Section eight describes the implementation and the verification.
[open.6 | key | -]
After this lecture you can write a quaternion controller with the convention of Markley and Crassidis and select its gains. You can explain unwinding and prevent it in a robust way. You can judge the influence of the gyroscopic torque and of limited actuators on a large manoeuvre.

## error | 1 · Attitude error
[error.1 | normal | M&C §7.2, p. 289, Eq. (7.1)]
Two equations describe the motion. The first is the kinematic equation, which connects the quaternion with the rate. The second is Euler's equation, which connects the rate with the torque. The control torque appears only in the second equation, so the attitude can be changed only through the rate.
[error.2 | normal | -]
The attitude error can't be calculated as the difference of two quaternions, because a difference isn't a rotation. The correct error is the rotation from the desired attitude to the actual attitude. For a rotation, the operation that corresponds to a difference is the multiplication with the inverse.
[error.3 | normal | M&C §7.2, p. 289, Eq. (7.2)]
The error quaternion is the actual quaternion multiplied by the inverse of the desired quaternion. We use the convention of module one, with the scalar part as the fourth element. If both attitudes are equal, the result is the identity quaternion, with a vector part of zero and a scalar part of one.
[error.4 | normal | M&C §2.9.3, p. 45, Eq. (2.124)]
The vector part has a clear meaning. It points along the axis of the error rotation, expressed in body axes. Its length is the sine of half the error angle. The vector part therefore contains both pieces of information that a controller needs, the axis of the correction and the size of the error.
[error.5 | normal | -]
The figure shows this length. It increases up to an error of one hundred and eighty degrees and is almost linear below sixty degrees. No angle has to be calculated, and no singularity occurs. This is the reason why the quaternion is preferred for control over Euler angles.
[error.6 | normal | M&C §6.2.1.1, p. 241, Eq. (6.16)]
For small errors, the vector part is one half of the error angle. The factor one half is a common source of design errors. A controller that was designed for the angle and uses the vector part has only half of the intended proportional gain, and its natural frequency is too low by a factor of one point four.
[error.7 | key | M&C §7.2, p. 289, Eq. (7.2); M&C §2.9.3, p. 45, Eq. (2.124)]
The attitude error is a rotation and is calculated with a quaternion product. Its vector part gives the axis and the size of the error. Verify the order of the product and the position of the scalar part, because both differ between publications and software libraries.

## law | 2 · Quaternion controller
[law.1 | normal | M&C §7.2, p. 290, Eq. (7.7)]
The control torque has two terms. The first is proportional to the vector part of the error quaternion and turns the spacecraft back. The second is proportional to the rate and damps the motion. Both have a negative sign. This is a proportional and derivative controller, as in the lecture about PID control.
[law.2 | normal | -]
The derivative term doesn't need a differentiation, because a gyro or the attitude filter gives the rate directly. In Markley and Crassidis both gains are positive numbers. In practice, they are often diagonal matrices, because the three principal inertias are different.
[law.3 | normal | -]
For small errors, the three axes are independent, and each is a system of second order. The procedure is the same as for a mechanical oscillator. Select a natural frequency and a damping ratio, and calculate the two gains with the inertia of the axis. You derive this relation yourself in the lesson.
[law.4 | normal | -]
Our example is the satellite of the last lectures with inertias of twenty-four, thirty and twelve kilogram metres squared. We select a natural frequency of zero point zero five radians per second and a damping ratio of zero point eight for all three axes. The gains of an axis are then proportional to its inertia.
[law.5 | normal | -]
A turn of ten degrees about the diagonal of the body axes ends below zero point one degrees after one hundred and twenty-seven seconds. The largest torque is ten millinewton metres and occurs at the start. The wheels can produce twenty, so the linear design is valid for this turn.
[law.6 | normal | -]
How large may the natural frequency be? The limits are the same as for every feedback loop. These are the delay of the computer and the wheels, flexible structures, sensor noise, and the maximum torque. The lower limit is given by the required settling time and by the disturbance torques.
[law.7 | normal | -]
This controller has no integral term. A constant disturbance torque therefore produces a constant pointing error, as in the last two lectures. Common remedies are an estimate of the disturbance torque that is added to the command, or an integral term with a limit that is active only for small errors.
[law.8 | key | M&C §7.2, p. 290, Eq. (7.7)]
The controller combines the vector part of the error quaternion with the rate. For small errors it behaves like three independent oscillators with damping. The gains follow from natural frequency, damping ratio and inertia, including the factor one half.

## stab | 3 · Stability for large angles
[stab.1 | normal | -]
The linear design says nothing about an error of one hundred and fifty degrees. The poles of a linearised model are valid only near the target. Simulations of single cases aren't a proof either. We need an argument that is valid for all initial attitudes and rates.
[stab.2 | normal | M&C §7.2, p. 290]
Lyapunov's direct method provides this argument. It uses a scalar function of the state, similar to an energy. The function is zero at the target and positive everywhere else. If the controller makes this function decrease along every motion, the system can't move away from the target permanently.
[stab.3 | normal | M&C §7.2, p. 290, Eq. (7.9)]
For our controller, the function has two parts. The first contains the kinetic energy of the rotation. The second contains the attitude error and corresponds to the energy that is stored in a spring. It is zero only if the rate is zero and the error quaternion is the identity.
[stab.4 | normal | M&C §7.2, p. 290, Eqs. (7.10) and (7.11)]
The derivative of this function is never positive. The proportional term only exchanges energy between both parts. The gyroscopic torque disappears from the result, because it is always perpendicular to the rate and does no work. Only the damping term removes energy. You verify this calculation in the lesson.
[stab.5 | normal | M&C §7.2, pp. 290–291]
One gap remains. The derivative is zero whenever the rate is zero, also at a wrong attitude. LaSalle's theorem closes this gap. At a wrong attitude the proportional torque isn't zero, so the spacecraft starts to rotate again. It can stay at rest only at the target.
[stab.6 | normal | -]
The figure shows a simulation with an initial error of one hundred and fifty degrees, without a torque limit and with the compensation of the gyroscopic torque from section six. The function decreases in every moment, although the rate increases at first. The turn ends below zero point one degrees after one hundred and eighty-four seconds.
[stab.7 | normal | -]
The proof has assumptions. The body is rigid, the measurements are exact, and the torque has no delay and no limit. In addition, the proportional gain is the same for all axes. With gains proportional to the inertia, as in our example, the proof is also possible if the gyroscopic torque is compensated. Section six explains this compensation.
[stab.8 | key | M&C §7.2, pp. 290–291]
The quaternion controller is stable for every initial attitude, not only for small errors. The proof uses an energy function that decreases because of the damping term. It doesn't cover torque limits, delays, noise or flexible structures, so these effects need a separate analysis.

## unwind | 4 · Unwinding
[unwind.1 | normal | M&C §7.6, p. 313]
A quaternion and the same quaternion with the opposite sign describe the same attitude. For a mathematical description this is harmless. For the controller it isn't, because the vector part changes its sign as well, and with it the direction of the control torque.
[unwind.2 | normal | M&C §7.6, p. 313]
The simple law of section two therefore has two rest positions, although they are the same physical attitude. The one with a scalar part of plus one is stable. The one with minus one is unstable. If the error quaternion is close to the unstable one, the controller turns the spacecraft away from the correct attitude.
[unwind.3 | normal | M&C §7.2, p. 291; Su and Zhang 2022, §I, p. 1]
The spacecraft then makes almost a full rotation until it reaches the stable position. This is called unwinding. The stability proof remains correct, the spacecraft reaches the target from every initial state. The proof just doesn't say that it uses the short path.
[unwind.4 | normal | -]
We simulate the case for an attitude error of ten degrees. With a negative scalar part, the quaternion of this error corresponds to three hundred and fifty degrees. The satellite turns by three hundred and fifty degrees and needs three hundred and twenty-seven seconds instead of one hundred and twenty-seven. The total impulse of the torque is twenty-two times larger.
[unwind.5 | normal | -]
How does the wrong sign occur in practice? A star tracker or an attitude filter can change the sign of its output from one measurement to the next, and both outputs are correct. The reference from a mission planning tool can have the other sign as well. The satellite then starts a full turn without any visible reason.
[unwind.6 | normal | M&C §7.2, p. 291, Eq. (7.12)]
The first solution is simple. The proportional term is multiplied by the sign of the scalar part of the error. If the scalar part is negative, the torque changes its direction, and the satellite uses the shorter path. Both quaternions of the same attitude then give the same torque.
[unwind.7 | normal | -]
The multiplication by the sign can also be done in the software module that calculates the error. A common rule is to always change the error quaternion such that its scalar part is positive. Both implementations are equivalent, but one of them should be defined in the interface document and tested.
[unwind.8 | key | M&C §7.2, p. 291, Eq. (7.12); M&C §7.6, p. 313]
Two quaternions belong to each attitude. A controller that ignores this can turn by almost three hundred and sixty degrees instead of a few. The sign of the scalar part selects the shorter path and must be part of every quaternion controller.

## hyst | 5 · Hysteresis
[hyst.1 | normal | M&C §7.6, pp. 313–314]
The sign function has a disadvantage. At an error of exactly one hundred and eighty degrees both directions are equally long, and the torque changes its direction abruptly. Close to this point, small measurement noise is sufficient to change the sign again and again. This is called chattering.
[hyst.2 | normal | -]
We simulate a satellite with coarse sensors and a noise of about one degree. The turn starts at one hundred and eighty degrees. In the first seconds the torque changes its direction thirty times, each time by the full amount. This heats the wheels, excites flexible structures and delays the turn.
[hyst.3 | normal | M&C §7.6, p. 314]
For a very small noise this effect is rare, but the theory is strict. For any noise level, however small, a sequence of measurement errors exists that keeps the system near this point for all time. The simple sign function isn't robust in this sense.
[hyst.4 | normal | Su and Zhang 2022, §I, p. 2]
A better continuous law can't solve the problem. The set of all attitudes is closed, like the surface of a sphere. It is proven that no continuous feedback of the attitude can stabilise one attitude from all initial attitudes. A continuous law always has at least one more rest position.
[hyst.5 | normal | M&C §7.6, p. 315, Eq. (7.66)]
The solution is a controller with a memory. A variable h has the value plus one or minus one and replaces the sign in the control law. It changes only if the scalar part has clearly crossed zero, by more than a selected width delta. The controller decides once for a direction and keeps it.
[hyst.6 | normal | -]
The figure shows the rule. The memory keeps its value as long as the product of h and the scalar part is greater than minus delta. In our simulation with a width of zero point one, no change occurs, and the satellite starts the turn immediately.
[hyst.7 | normal | M&C §7.6, p. 315]
The width is a compromise. The controller accepts a path that is a little longer than necessary. With a width of zero point one, it can turn up to one hundred and ninety-one degrees instead of one hundred and sixty-nine. A width of zero gives the simple sign again, and a width of one or more gives full unwinding.
[hyst.8 | normal | -]
The width should be several times larger than the noise of the scalar part. For a star tracker, a very small value is sufficient. The memory must also have a defined initial value. When the controller is switched on, h is set to the sign of the first scalar part, otherwise an unnecessary long turn is possible.
[hyst.9 | key | M&C §7.6, pp. 313–315]
A sign without memory can chatter near one hundred and eighty degrees. No continuous law avoids the problem completely. A memory variable with hysteresis gives a clear decision, and the price is a slightly longer path in a small region.

## gyro | 6 · Gyroscopic torque
[gyro.1 | normal | M&C §7.2, p. 289, Eq. (7.1)]
Euler's equation contains the cross product of the rate and the angular momentum. This gyroscopic torque couples the three axes. It is zero if the spacecraft rotates about a principal axis. For any other axis it changes the direction of the rotation, although no external torque acts.
[gyro.2 | normal | -]
The term increases with the square of the rate. For our satellite and a rotation about the diagonal it is only nine micronewton metres at the orbital rate. At one degree per second it is two point three millinewton metres, and at three degrees per second twenty, which is the limit of the wheels.
[gyro.3 | normal | M&C §7.2, p. 290]
With equal proportional gains for all axes, the term plays no role for the stability. It influences the path. In the turn of one hundred and fifty degrees, the rate reaches two point seven degrees per second, and the satellite deviates by up to eleven degrees from the shortest path.
[gyro.4 | normal | M&C Problem 7.1, p. 337]
A deviation can violate a constraint, for example if a camera must not point near the Sun. The controller can compensate the term. It calculates the cross product with the measured rate and the known inertia, and adds the result to the command. This also completes the stability proof for gains that are proportional to the inertia.
[gyro.5 | normal | -]
With an exact inertia, the deviation in our example falls below one tenth of a degree. If the assumed inertias are wrong by five percent, two and a half degrees remain. The compensation is therefore only as good as the model. It improves the path, and the stability shouldn't depend on it.
[gyro.6 | normal | M&C §7.2, p. 291, Eqs. (7.15) and (7.16)]
With reaction wheels, the angular momentum of the wheels is part of the cross product. For a fast wheel, this contribution can be much larger than that of the body, even at a low rate. The compensation must then use the total momentum, and the speed measurement of the wheels becomes an input of the attitude controller.
[gyro.7 | key | M&C §7.2, pp. 289–291; M&C Problem 7.1, p. 337]
The gyroscopic torque couples the axes and increases with the square of the rate. A regulation controller with equal proportional gains is stable without its compensation. The compensation keeps the satellite on the shortest path, but it requires a good inertia and the momentum of the wheels.

## limit | 7 · Torque limits
[limit.1 | normal | -]
The turn of one hundred and fifty degrees requires one hundred and twelve millinewton metres at the start. The wheels produce twenty. The command is saturated, and the stability proof isn't valid during this time. Two questions follow. How is the torque limited, and what happens to the turn?
[limit.2 | normal | -]
The simplest method limits each axis separately. The direction of the torque then changes. A command of thirty, eighteen and six millinewton metres becomes twenty, eighteen and six. The direction differs by eleven degrees from the intended one, so the limited torque also turns the satellite about another axis.
[limit.3 | normal | -]
The alternative is to scale the complete vector. All three components are multiplied by the same factor, until the largest is within its limit or the length is within the limit. The direction remains correct, but the available torque isn't fully used. For large turns this method is usually preferred.
[limit.4 | normal | -]
The larger problem is braking. The controller starts to brake when the damping term exceeds the proportional term. This moment was selected for unlimited torque. With limited torque the satellite can't stop in time, it passes the target and must return.
[limit.5 | normal | -]
In our example with a natural frequency of zero point zero five, the overshoot is still below two degrees. If we double the natural frequency to obtain a faster response, the satellite passes the target by forty-nine degrees, and the turn needs more time than before. Higher gains make a large turn slower.
[limit.6 | normal | -]
The solution is to limit the rate. The controller first calculates a desired rate from the attitude error, limits its magnitude, and then controls the rate. With zero point five degrees per second the torque stays below the limit, and the overshoot is below half a degree. The turn needs longer, about four hundred seconds.
[limit.7 | normal | -]
The rate limit also protects the wheels. The angular momentum of the satellite during the turn must be absorbed by them. Without a rate limit, the pitch wheel must take zero point seven nine newton metre seconds, with the limit only zero point one six. The wheel size therefore determines the possible speed of a turn.
[limit.8 | normal | M&C §7.1, pp. 287–288]
For demanding missions, the turn is planned in advance. A profile for attitude, rate and torque is calculated such that all limits are respected. The controller only corrects small deviations from this profile. An open-loop profile alone would be sensitive to model errors, so the feedback remains necessary.
[limit.9 | key | -]
A limited torque changes the behaviour of large turns completely. Preserve the direction of the torque, limit the rate or follow a planned profile, and consider the momentum of the wheels. Higher gains don't make a saturated turn faster.

## verify | 8 · Implementation and verification
[verify.1 | normal | -]
In flight software, the controller runs in a fixed cycle. In each cycle it reads the estimated attitude and rate, calculates the error quaternion, updates the memory variable, calculates the torque, limits it, and distributes it to the wheels. Between two cycles the torque remains constant.
[verify.2 | normal | -]
The simulation must reproduce this sequence. The controller is called with the cycle of the software, the torque is held constant, and the equations of motion are integrated with a smaller step. The quaternion is normalised after each step. A simulation with a continuous controller hides the effect of the cycle time.
[verify.3 | normal | -]
The first test is a sign test. Start with a small positive error about each axis separately, and check that the torque is negative about the same axis. Then repeat the test with the opposite sign of the quaternion. The result must be identical. This test takes minutes and finds the most frequent errors.
[verify.4 | normal | -]
The second test compares small turns with the linear theory. The measured frequency and damping of each axis must agree with the design values. A frequency that is wrong by a factor of one point four indicates that the factor one half was forgotten or used twice.
[verify.5 | normal | -]
The third test covers the difficult cases. These are errors close to one hundred and eighty degrees, an initial rate in the wrong direction, a reference with the opposite sign, saturated wheels, and a high momentum in one wheel. Each case is simulated with noise and with realistic delays.
[verify.6 | normal | -]
Finally, a Monte Carlo analysis varies the initial attitude, the inertia, the alignment of the wheels and the sensor errors. The result is a distribution of the settling time, the largest torque and the largest deviation from the path. These numbers are compared with the requirements of the mission.
[verify.7 | key | -]
Simulate the controller with its real cycle and its real limits. Check the signs first, then the linear behaviour, then the difficult cases. A quaternion controller has only a few lines, but several errors in these lines remain invisible for small angles.

## recap | Summary
[recap.1 | normal | M&C §7.2, pp. 289–291]
The attitude error is a quaternion product. The controller uses its vector part and the rate. It is stable for all initial attitudes, and for small errors each axis behaves like a system of second order.
[recap.2 | normal | M&C §7.2, p. 291; M&C §7.6, pp. 313–315]
The quaternion has two signs for each attitude. The sign of the scalar part prevents unwinding, and a memory with hysteresis prevents chattering close to one hundred and eighty degrees.
[recap.3 | normal | M&C §7.2, p. 290]
The gyroscopic torque influences the path of a large turn. Limited torque requires a limited rate or a planned profile. The verification must include the cycle time, the noise and all limits.
[recap.4 | key | -]
In the lesson you program the controller, the hysteresis, the torque limit and a simulation. The next lecture divides the controller into two loops, an inner loop for the rate and an outer loop for the attitude. It then distributes force and torque to several actuators.
