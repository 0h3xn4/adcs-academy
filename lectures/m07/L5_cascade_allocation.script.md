# m07.L5 Cascaded loops and allocation

## open | Introduction
[open.1 | normal | FBS §1.5, pp. 1-16 to 1-17]
This lecture is about the structure of an attitude controller and about the commands to its actuators. A cascade divides the controller into an inner loop for the rate and an outer loop for the attitude. The allocation then distributes the commanded torque to several wheels or rotors.
[open.2 | normal | -]
In the last lecture, one law calculated the torque directly from attitude and rate. Real vehicles need more. The torque comes from four rotors or from four reaction wheels, each of them has limits, and several disturbances and delays act at different places. A clear structure makes these effects manageable.
[open.3 | normal | -]
We use two vehicles. The first is a drone with four rotors, because its actuators are strongly coupled and saturate often. The second is a satellite with four reaction wheels, which has more actuators than axes. Both use the same two ideas, a cascade and an allocation.
[open.4 | normal | - | pause]
We assume that you know crossover frequency, phase margin and integral action from the lecture about loop shaping, and the quaternion controller from the last lecture. Two results are your own work. You derive the inverse of the mixer matrix and the damping ratio of a simple cascade.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one explains the cascade, section two the rate loop, and section three the attitude loop. Section four treats limits inside the cascade. Section five describes the forces of a quadrotor, and section six redundant reaction wheels. Section seven is about allocation with limits, and section eight about implementation and verification.
[open.6 | key | -]
After this lecture you can design a rate loop and an attitude loop with sufficient separation. You can describe how actuators produce force and torque and invert this relation. You can define what the software gives up when an actuator reaches its limit, and you can verify this behaviour.

## chain | 1 · Cascade structure
[chain.1 | normal | FBS §1.5, pp. 1-16 to 1-17, Fig. 1.13]
The attitude controller compares the attitude with its reference and calculates a rate command. The rate controller compares this command with the measured rate and calculates a torque command. The output of one controller is the reference of the next one. This is called a cascade.
[chain.2 | normal | -]
How is this related to the quaternion controller? If both controllers are only proportional and nothing is limited, the cascade gives exactly the same torque as the law of the last lecture. Only the grouping of the terms is different. The advantages appear when integral action, limits and different cycle times are added.
[chain.3 | normal | FBS §1.5, pp. 1-16 to 1-17, Fig. 1.13; PX4 Guide, "Controller Diagrams"]
This structure is common in engineering. An electrical drive uses three loops, for the current, the velocity and the position. The flight software P X four for drones uses four, for position, velocity, attitude and rate. In a satellite, the wheel electronics often close another loop inside the rate loop.
[chain.4 | normal | M&C §12.2.1.1, p. 440]
The first reason for the cascade is the measurement. A gyro measures the rate directly. The difference of two noisy attitudes amplifies the noise. With zero point zero three degrees of noise and two hundred and fifty measurements per second, the difference has a noise of more than ten degrees per second.
[chain.5 | normal | FBS §1.5, p. 1-17]
The second reason is disturbances. A disturbance torque changes the rate first and the attitude later. The rate loop reacts immediately and reduces the effect, before a large attitude error appears. A controller that uses only the attitude would have to wait for the error.
[chain.6 | normal | FBS §1.5, p. 1-17]
The third reason is the design process. The loops are designed and tested one after another, starting with the inner loop. If a motor is replaced, only the rate controller is designed again. As long as the closed rate loop behaves as before, the attitude controller remains unchanged.
[chain.7 | key | FBS §1.5, pp. 1-16 to 1-17]
In a cascade, the outer controller sets the reference of the inner controller. The inner loop uses the direct measurement of the rate and reduces disturbances early. Each loop has a clear interface, so it can be designed, limited and tested separately.

## rate | 2 · Rate loop
[rate.1 | normal | -]
We design the roll axis of a drone. The controlled system of the rate loop has two parts. The motors follow a torque command with a lag of first order. The torque then accelerates the inertia, so the rate is the integral of torque divided by inertia.
[rate.2 | normal | -]
Our drone has a mass of one point five kilograms and a roll inertia of zero point zero one five kilogram metres squared. The time constant of the motors is twenty-five milliseconds. Each rotor produces between zero point two and nine newtons. These values are chosen for the example.
[rate.3 | normal | -]
The rate controller has a proportional and an integral term. The integral term compensates a constant torque, for example from a centre of mass that isn't exactly in the middle. Its corner frequency is one tenth of the crossover frequency, so it costs only about six degrees of phase margin.
[rate.4 | normal | -]
We select a crossover frequency of twenty-five radians per second. The figure shows the magnitude of the open loop. Above the crossover, the motor lag makes the curve steeper. The phase margin is fifty-two degrees, and most of the lost phase comes from the motors.
[rate.5 | normal | -]
Every additional delay reduces this margin. The gyro filter, the calculation and the transfer to the motor controllers together easily need five milliseconds, and this costs seven degrees. The complete margin is used up after thirty-seven milliseconds. The inner loop is therefore the most time-critical part of the software.
[rate.6 | normal | FBS §12.1, pp. 12-3 to 12-4]
The figure shows the closed rate loop. At low frequencies the loop gain is large, and the rate follows its command almost exactly. At five radians per second the deviation is eight percent. Above about forty radians per second, the rate can't follow any more.
[rate.7 | normal | -]
The rate loop is tested first and alone. The attitude loop is switched off, and a small step of the rate command is applied. The response must agree with the simulation, in sign, in rise time and in overshoot. An error at this level can't be corrected by the outer loop.
[rate.8 | key | FBS §12.1, pp. 12-3 to 12-4]
The rate loop is as fast as actuators and delays permit. Its integral term removes the effect of constant torques. Below its bandwidth, the closed loop behaves like an ideal actuator for the rate. This property is the basis for the attitude loop.

## att | 3 · Attitude loop
[att.1 | normal | FBS §1.5, p. 1-17]
For the attitude controller, the closed rate loop is part of the controlled system. If it is fast, the attitude is simply the integral of the commanded rate. An integrator needs only a proportional controller. The attitude loop therefore has a single gain for each axis.
[att.2 | normal | -]
With an ideal rate loop, the crossover frequency of the attitude loop would be equal to this gain. Our design value is five radians per second, one fifth of the inner crossover. The real rate loop changes the gain by about eight percent, so the calculation should use the real one.
[att.3 | normal | -]
The figure shows the response to a step of the attitude reference. With a ratio of five, the attitude reaches the new value without overshoot. It is within two percent after zero point eight five seconds. This is the behaviour of a simple system of first order.
[att.4 | normal | -]
What happens if the outer loop is made faster? With a ratio of two, the overshoot is six and a half percent. With equal crossover frequencies it is forty-five percent, and the oscillation lasts for more than one second. The higher gain has made the response worse.
[att.5 | normal | -]
The reason is the phase lag of the inner loop. The table shows the phase margin of the attitude loop. It is eighty-two degrees for a ratio of five, sixty-four degrees for two, and only twenty-six degrees for one. Without separation, the inner loop isn't an ideal actuator any more.
[att.6 | normal | FBS §12.6, Example 12.9, pp. 12-27 to 12-28]
How large must the ratio be? In an example of Åström and Murray for a vertical take-off aircraft, the inner loop has ten times the bandwidth of the outer loop. Smaller ratios are possible, but then the assumption of an ideal inner loop must be verified with the complete model.
[att.7 | normal | -]
We apply a constant torque of zero point zero five newton metres. The attitude deviates by zero point eight degrees and returns below zero point one degrees after one point three seconds. Without the integral term in the rate loop, a constant error of one point four degrees remains.
[att.8 | normal | M&C §7.2, p. 291, Eq. (7.12)]
In three dimensions, the attitude error is the vector part of the error quaternion, with the sign of the scalar part. The rate command is proportional to this vector and has the opposite sign. Remember the factor one half between the vector part and the angle. If it is forgotten, the attitude loop is slower by a factor of two.
[att.9 | key | FBS §12.6, pp. 12-27 to 12-28]
The attitude loop needs only a proportional gain if the rate loop is much faster. If the crossover frequencies are close to each other, the phase margin decreases and the attitude oscillates. Select the separation, and verify it with the real inner loop.

## limits | 4 · Limits in the cascade
[limits.1 | normal | PX4 Guide, "Controller Diagrams"]
An important advantage of the cascade is that its internal signals have a physical meaning. The rate command can be limited directly, for example to protect the structure or to keep a gyro within its range. P X four limits the commanded velocity and the commanded rate in this way.
[limits.2 | normal | -]
A step of sixty degrees demonstrates the effect. Without a limit, the rate command is two hundred and seventy-seven degrees per second, and the torque command is almost the full available torque. With a limit of two hundred and twenty degrees per second, a reserve of one fifth remains, and the turn takes nearly the same time.
[limits.3 | normal | -]
Integral action needs special care. If the actuator is saturated or the vehicle can't move, the error remains, and the integral term continues to increase. When the vehicle is free again, this stored value first has to be reduced. The result is a large overshoot, which is called windup.
[limits.4 | normal | -]
The figure shows a typical case. The drone stands on the ground, and its reference differs from the ground by three degrees. The rate controller integrates for two seconds. After take-off, the drone turns by ten degrees instead of three. A start with an empty integrator doesn't show this error.
[limits.5 | normal | -]
Three measures are common. The integrator is stopped while the actuator is saturated in the same direction. Its value is limited. And it is held at zero as long as the vehicle can't move, for example on the ground, or on a satellite before separation from the launch vehicle.
[limits.6 | normal | -]
Saturation of the inner loop also affects the outer loop. While the torque is at its limit, the rate doesn't follow its command, and the design of the attitude loop isn't valid. The limits of the commands should therefore be selected such that the inner loop normally keeps some reserve.
[limits.7 | key | -]
In a cascade, rate and torque commands can be limited at the place where they occur. Every integrator needs a protection against windup and a defined state before the start. Limit the outer command such that the inner loop doesn't saturate during normal operation.

## mixer | 5 · Forces of a quadrotor
[mixer.1 | normal | Lee et al. 2010, §II, p. 2, Eq. (1)]
We now know the required torque, but the motors need individual commands. A quadrotor has four rotors, and the controllers command four quantities. These are the total thrust and the torque about the roll, pitch and yaw axes. The software that converts them is called a mixer.
[mixer.2 | normal | Lee et al. 2010, §II, p. 2]
Each rotor produces a force perpendicular to the plane of the rotors, upwards. The rotor has a distance from the centre of mass, so the force also produces a torque. The cross product of position and force gives the contribution to roll and pitch. More force on one side tilts the drone.
[mixer.3 | normal | Lee et al. 2010, §I and §II, pp. 1–2]
Yaw works differently. The air resists the rotation of the rotor, and the body receives a reaction torque in the opposite direction. Two rotors turn clockwise and two counter-clockwise, so the reaction torques cancel in hover. A difference between the two pairs turns the drone about its vertical axis.
[mixer.4 | normal | Demirbilek 2022, §II, p. 1; Lee et al. 2010, §II, p. 2]
Force and reaction torque both increase with the square of the rotor speed. Their ratio is therefore constant and has the unit of a length. We call it the yaw coefficient. For our drone it is zero point zero one five metres, and the lever arm for roll and pitch is zero point one five six metres.
[mixer.5 | normal | Lee et al. 2010, §II, p. 2, Eq. (1)]
All these relations are linear in the rotor forces. A four by four matrix therefore converts the four forces to total thrust and torque. Its inverse gives the four forces for any command. You derive both from the geometry in the lesson, including the signs.
[mixer.6 | normal | -]
Most errors in a mixer are errors of signs or of the motor numbers. Some checks are independent of the derivation. Equal forces must give no torque. Each torque command alone must not change the total thrust. And the matrix multiplied by its inverse must give the identity matrix.
[mixer.7 | normal | -]
The geometry also determines the largest torque. In hover, our drone needs three point seven newtons for each rotor. With constant total thrust, the largest roll torque is two point two newton metres, and the largest yaw torque only zero point two one. Yaw is weaker by a factor of ten.
[mixer.8 | key | Lee et al. 2010, §II, p. 2, Eq. (1)]
Four rotor forces determine the total thrust and three torques. Roll and pitch use a lever arm, yaw uses the reaction torque of the rotors and is much weaker. The relation is linear and can be inverted, and simple checks find wrong signs.

## wheels | 6 · Redundant reaction wheels
[wheels.1 | normal | M&C §4.8.3, p. 153, Eqs. (4.64) and (4.65)]
A satellite with reaction wheels has the same task. Each wheel produces torque and stores angular momentum along its spin axis. The unit vectors of all spin axes are the columns of the distribution matrix. This matrix multiplied by the wheel torques gives the torque on the body.
[wheels.2 | normal | M&C §4.8.3, p. 153]
Three wheels are sufficient for three axes, and the matrix can be inverted. Many satellites carry a fourth wheel, because the mission must continue after a failure. With four wheels, the solution isn't unique any more. The software must select one of infinitely many combinations.
[wheels.3 | normal | M&C §4.8.3, pp. 154 and 163]
A common arrangement is a pyramid, with all wheels inclined to the body axes. In our example, each wheel produces twenty millinewton metres. Together they produce thirty-three about the roll axis, forty-six about the pitch axis and thirty-three about the yaw axis. The preferred axis is selected by the angle of the wheels.
[wheels.4 | normal | M&C §4.8.3, p. 156, Eqs. (4.71) and (4.73)]
The standard solution is the pseudoinverse of the distribution matrix. It produces the required torque and minimises the sum of the squares of the wheel torques. The calculation is a multiplication with a constant matrix, so it is simple and predictable in flight software.
[wheels.5 | normal | M&C §4.8.3, pp. 157 and 163, Table 4.2]
The pseudoinverse doesn't use the full capability. Another method minimises the largest torque of any wheel. For the pyramid, the capacity in the least favourable direction increases from one point three three to one point six three times that of a single wheel. The price is a more complicated algorithm.
[wheels.6 | normal | M&C §4.8.3, pp. 153 and 162]
The free combination of the wheels is called the null space. It changes the speeds of all wheels, but the torques on the body cancel. The software uses it to move wheels away from zero speed, where friction disturbs the pointing, or away from a speed that excites a vibration of the structure.
[wheels.7 | normal | M&C §4.8.3, p. 163, Table 4.2]
After a failure, the matrix has only three columns and is inverted directly. The capacity in the least favourable direction falls to zero point eight two of a single wheel. In our example this is sixteen instead of twenty-seven millinewton metres. The limits of the turn planning must then be changed as well.
[wheels.8 | key | M&C §4.8.3, pp. 153–163]
Four wheels provide redundancy and an additional degree of freedom. The pseudoinverse is the usual distribution. The null space controls the wheel speeds without a torque on the satellite. Verify the performance with one failed wheel, because this case determines the size of the wheels.

## alloc | 7 · Allocation with limits
[alloc.1 | normal | PX4 Guide, "Airmode & Mixer Saturation"]
Every actuator has limits. The rotors of our drone can't produce a negative force, and not more than nine newtons. A combination of total thrust and torque can require a force outside this range. The allocation must then decide which part of the command isn't fulfilled.
[alloc.2 | normal | -]
In our example, the drone climbs with a thrust of twenty-four newtons, and roll, pitch and yaw torque are commanded at the same time. The mixer requires nine point eight newtons from one motor. The three other motors are within their limits. The simplest reaction is to set this motor to nine newtons.
[alloc.3 | normal | -]
This changes all four quantities. The thrust falls by three percent. Only eighty-five percent of the roll torque and seventy-six percent of the pitch torque remain, but eighty-nine percent of the yaw torque. The tilt axis has also changed its direction. Nobody has decided this result, it is accidental.
[alloc.4 | normal | Lee et al. 2010, §II, p. 2]
A better allocation uses priorities. The thrust of a quadrotor always points along the vertical axis of its body. Roll and pitch determine this direction, and with it the acceleration of the drone. A rotation about the vertical axis doesn't change it. Yaw is therefore the first quantity that is reduced.
[alloc.5 | normal | PX4 Parameter Reference, MC_YAW_WEIGHT]
P X four uses the same argument in its attitude controller. Its documentation says that yaw has much less control authority and isn't critical for stable hovering or navigation. A parameter reduces the weight of yaw in comparison with roll and pitch.
[alloc.6 | normal | -]
In our example, the software keeps thrust, roll and pitch exactly and reduces the yaw torque to about one half. The most loaded motor is then at its limit of nine newtons. The heading reacts more slowly for a short time, but the flight path isn't affected.
[alloc.7 | normal | PX4 Guide, "Airmode & Mixer Saturation"]
If roll and pitch don't fit even without yaw, there are two options. Both torques are reduced by the same factor, or the total thrust is changed to make room for them. P X four offers both. More thrust at low throttle keeps the attitude control active, but the drone can climb against the command.
[alloc.8 | normal | -]
For a satellite, the same question has a different answer. The torque vector is normally scaled as a whole, so that the axis of the turn doesn't change. If the mission needs only the direction of a camera, the rotation about the line of sight can have a lower priority.
[alloc.9 | key | -]
Limiting each actuator separately gives an accidental result. A good allocation defines which quantities are kept and which are reduced first. This order depends on the mission, so it is a requirement and not a detail of the implementation.

## verify | 8 · Implementation and verification
[verify.1 | normal | -]
The loops can run at different rates. The rate loop runs at the rate of the gyro, often several hundred times per second for a drone. The attitude loop can be slower, because its bandwidth is lower. The allocation belongs to the inner loop and runs in every cycle.
[verify.2 | normal | -]
The allocation returns the torque that was really possible. This information is important for the rate controller, because its integrator must stop when the actuators are saturated. A saturation flag without a direction isn't sufficient. The integrator may still move away from the limit.
[verify.3 | normal | -]
On the hardware, the first test uses one actuator at a time. Each motor or wheel receives a small command, and the direction of rotation and of the torque are compared with the model. This finds exchanged connectors and wrong signs before any loop is closed. For a drone, the propellers are removed first.
[verify.4 | normal | -]
Then the loops are closed from the inside to the outside. The rate loop is tested on a stand that permits rotation about one axis, then the attitude loop. For each step, the measured response is compared with the simulation. Differences are explained before the next step.
[verify.5 | normal | -]
The simulation varies the uncertain parameters. If the motors are twice as slow as assumed, with fifty instead of twenty-five milliseconds, the phase margin of the rate loop falls from fifty-two to thirty-seven degrees. The attitude loop hardly changes, because the separation is still sufficient.
[verify.6 | normal | -]
Further cases are a saturated actuator with a simultaneous command on all axes, a constant disturbance torque, a release from the ground, and the failure of one wheel. For each case, the requirement states which error is permitted, for how long, and which axis has priority.
[verify.7 | key | -]
Test actuators individually, then the rate loop, then the attitude loop. Return the achieved torque to the controller. Verify saturation and failures as normal operating cases, because in these situations the structure of the controller determines the result.

## recap | Summary
[recap.1 | normal | FBS §1.5, pp. 1-16 to 1-17]
A cascade consists of a fast rate loop and a slower attitude loop. The rate loop uses the gyro and removes disturbances. The attitude loop needs only a proportional gain, if the bandwidths are sufficiently separated.
[recap.2 | normal | Lee et al. 2010, §II, p. 2, Eq. (1); M&C §4.8.3, p. 156, Eq. (4.71)]
The allocation converts force and torque to commands for the actuators. For a quadrotor it is the inverse of a matrix. For redundant wheels it is usually the pseudoinverse, and the null space controls the wheel speeds.
[recap.3 | normal | -]
Limits need a decision. Stop the integrators during saturation, limit the rate command, and define which quantity is given up first. For a drone this is yaw, for a satellite it depends on the mission.
[recap.4 | normal | -]
In the lesson you design a cascade, derive the mixer and write an allocation with limits. This lecture completes the module about control. The next module treats orbital manoeuvres and navigation. Its first lecture explains impulsive manoeuvres and the budget of velocity changes for a mission.
