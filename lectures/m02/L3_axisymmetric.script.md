# m02.L3 Axisymmetric torque-free motion

## open | Introduction
[open.1 | normal | M&C §3.3.4.1, p. 90]
This lecture treats the free rotation of an axisymmetric spacecraft, which is a body with two equal principal moments of inertia. For this class of bodies Euler's equation has a closed solution. The angular velocity and the attitude are known at every time without a numerical integration.
[open.2 | normal | M&C §3.3.3.1, pp. 84–85; Ch. 1, p. 7; §3.3.5.1, p. 100]
The case is important in practice. Spin stabilisation was widely used in the early space programme, and it has returned with small satellites. A kick stage can spin while its motor burns, dual-spin satellites contain a rotating platform, and every reaction wheel is close to an axisymmetric body.
[open.3 | normal | -]
The question in all these cases is how far the spin axis departs from its intended direction. In this lecture we analyse a spinning kick stage whose gyros show a small transverse rate. An estimate from the rates alone gives an error of zero point eight degrees. The true error is three degrees, and in a burn of five hundred metres per second it causes a lateral velocity of twenty-six metres per second.
[open.4 | normal | - | pause]
We assume a rigid body and Euler's equation from the previous lecture. External torques are zero in the first five sections and small in the last three. Euler angles and rotation matrices are used as in module one.
[open.5 | normal | - | pause]
The lecture has eight sections. We define the inertia properties, and we solve the motion first in the body frame and then in the inertial frame. Two cones summarise the geometry, and the closed solution for the attitude follows. The last three sections cover gyroscopic stiffness, the response to an impulse, and nutation damping.
[open.6 | key | -]
After this lecture you can describe nutation in both frames, compute the nutation angle from gyro data, use the closed solution to test a simulator, and estimate how a spinning spacecraft reacts to a disturbance.

## axi | 1 · Axisymmetric spacecraft
[axi.1 | normal | M&C §3.3.3.1, p. 87; §3.3.4.1, p. 90]
We place body axis three along the axis of symmetry. The inertia tensor in principal axes then contains only two different values. The moment about the axis of symmetry is the axial moment I a. The moment about every perpendicular axis is the transverse moment I t.
[axi.2 | normal | M&C §3.3.3.1, p. 87]
Because the two transverse moments are equal, every axis in the transverse plane is a principal axis. The directions of body axes one and two can therefore be chosen freely, for example along the axes of the gyro unit. The geometry of the spacecraft need not be round. A square box also has two equal moments.
[axi.3 | normal | M&C §3.3.4.1, p. 94, Fig. 3.4]
Two classes are distinguished. In an oblate body the axial moment is larger than the transverse moment, and the shape is flat. In a prolate body the axial moment is smaller, and the shape is slender. Almost every result of this lecture has a different sign for the two classes.
[axi.4 | normal | -]
We use two configurations with rounded values. The first is a small science satellite after separation. It is oblate, with a transverse moment of twelve and an axial moment of sixteen kilogram metres squared. It spins with thirty degrees per second.
[axi.5 | normal | -]
The second configuration is the same type of satellite on its kick stage. The stack is slender, with a transverse moment of ninety and an axial moment of twenty-four. It spins with one revolution per second during the burn. A single mission can therefore contain a prolate phase and an oblate phase.
[axi.6 | key | M&C §3.3.4.1, pp. 90 and 94]
An axisymmetric spacecraft has one axial and one transverse moment of inertia. It is oblate if the axial moment is larger, and prolate if it is smaller.

## body | 2 · Motion in the body frame
[body.1 | normal | M&C §3.3.4.1, p. 90, Eqs. (3.93) and (3.94)]
We insert the two moments into Euler's equation without torque. In the third equation the difference of the transverse moments is zero. The axial rate omega three is therefore exactly constant, and this holds for any size of the transverse rates.
[body.2 | normal | M&C §3.3.4.1, p. 90, Eqs. (3.94a) and (3.94b)]
With a constant omega three the other two equations become linear. The derivative of omega one is minus lambda times omega two, and the derivative of omega two is lambda times omega one. The constant lambda contains the two moments and the axial rate. You derive it on paper in the lesson.
[body.3 | normal | M&C §3.3.4.1, pp. 90–91, Eqs. (3.96)–(3.100)]
These are the equations of a harmonic oscillator. The transverse rate keeps its magnitude, and its direction turns about the axis of symmetry with the constant rate lambda. This rate is called the body nutation rate. The angular momentum turns in the body frame with the same rate.
[body.4 | normal | -]
A gyro unit in the satellite shows this motion directly. Suppose that the separation leaves a transverse rate of three degrees per second. Gyro one and gyro two then measure sinusoids with this amplitude and a phase difference of ninety degrees. The period is thirty-six seconds, although one revolution of the satellite takes only twelve seconds.
[body.5 | normal | M&C §3.3.4.1, p. 91]
The sign of lambda depends on the shape. For the oblate satellite the transverse rate turns in the same sense as the spin. For the prolate stack it turns in the opposite sense. In the gyro data the sign is visible in the order of the two signals, because either gyro one or gyro two leads.
[body.6 | normal | M&C §3.3.4.1, pp. 90–91, Eq. (3.98)]
The sign convention must be stated in every interface. In this course a positive lambda is a right-handed rotation about positive body axis three, seen in the body frame. The reference book defines its body nutation rate with the opposite sign. Both descriptions are correct, but a mixed use gives an attitude error that grows with time.
[body.7 | normal | M&C §3.3.4.1, p. 90, Eq. (3.98)]
The relation can also be used in the inverse direction. The nutation period and the spin rate are measured with high accuracy in the telemetry. Their ratio depends only on the ratio of the two moments of inertia. A few minutes of gyro data after separation therefore verify the inertia ratio in orbit.
[body.8 | normal | M&C §3.3.4.1, p. 91]
If the two moments are almost equal, the body nutation rate approaches zero. The transverse rate is then nearly constant in the body frame. In the gyro data this case can be confused with a gyro bias. The inertia ratio should be known before a constant transverse rate is interpreted.
[body.9 | key | M&C §3.3.4.1, pp. 90–91]
In the body frame the axial rate is constant, and the transverse rate turns about the axis of symmetry with the constant body nutation rate. Its sign distinguishes oblate and prolate bodies.

## space | 3 · Motion in the inertial frame
[space.1 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.4.1, p. 91, Eq. (3.101)]
For pointing we need the motion of the spin axis in the inertial frame. The angular momentum is the fixed reference. Its direction is constant as long as no torque acts. The axis of symmetry, the angular velocity and the angular momentum always lie in one plane. The lesson asks for the reason.
[space.2 | normal | M&C §3.3.4.1, p. 92, Eq. (3.111)]
Since the three vectors are coplanar, the angular velocity can be written as a sum of two parts. The first part is directed along the angular momentum, and the second part along the axis of symmetry. The two directions are not perpendicular, so this isn't a projection on orthogonal axes.
[space.3 | normal | M&C §3.3.4.1, p. 92, Eqs. (3.109)–(3.111)]
Both parts have a constant magnitude. The first is the rate at which the axis of symmetry moves around the fixed angular momentum. This course calls it the inertial precession rate, and the reference book calls it the inertial nutation rate. The second part is a rotation of the body about its own axis.
[space.4 | normal | M&C §3.3.4.1, p. 92, Eqs. (3.105) and (3.106)]
The angle between the axis of symmetry and the angular momentum is the nutation angle theta. The cosine of theta is the axial moment times omega three, divided by the magnitude of the angular momentum. All these quantities are constant, so the nutation angle is constant as well.
[space.5 | normal | -]
We compute it for the oblate satellite. The transverse component of the angular momentum is zero point six three, and the axial component is eight point three eight newton metre seconds. The nutation angle is four point three degrees. The axis of symmetry completes one revolution around the angular momentum in nine seconds.
[space.6 | normal | M&C §3.3.4.1, p. 93, Eq. (3.114)]
The nutation angle must not be confused with the angle between the axis of symmetry and the angular velocity. This second angle follows from the rates alone, without the moments of inertia. The rates are what the gyros measure, so the error is easily made.
[space.7 | normal | -]
The kick stage shows the difference. A transverse rate of five degrees per second at three hundred and sixty degrees per second gives an angle of zero point eight degrees for the angular velocity. The transverse moment is much larger than the axial moment, however. The nutation angle is three point zero degrees, almost four times as large.
[space.8 | normal | M&C §3.3.4.1, p. 92, Eqs. (3.106) and (3.107)]
For the implementation we don't use the inverse cosine. It loses accuracy at small angles, and the rounded argument can exceed one. A two-argument arctangent of the transverse and the axial component of the angular momentum is accurate for all angles. It also gives the correct result for a negative spin rate, where theta is larger than ninety degrees.
[space.9 | key | M&C §3.3.4.1, pp. 91–93]
The axis of symmetry moves around the fixed angular momentum with a constant rate and at a constant nutation angle. This angle follows from the components of the angular momentum, not from those of the angular velocity.

## cones | 4 · Body cone and space cone
[cones.1 | normal | M&C §3.3.4.1, p. 93]
A geometrical description combines the two frames. In the body frame the angular velocity turns around the axis of symmetry at a constant angle. It describes a cone that is fixed in the spacecraft, the body cone.
[cones.2 | normal | M&C §3.3.4.1, p. 93]
In the inertial frame the angular velocity turns around the angular momentum, also at a constant angle. It describes a second cone that is fixed in inertial space, the space cone. At every time the angular velocity lies on both cones, so the cones touch along this line.
[cones.3 | normal | M&C §3.3.4.1, p. 93]
The angular velocity is the instantaneous axis of rotation. Points of the body on this axis have no velocity. The body cone therefore rolls on the space cone without slipping. The complete rotation of the spacecraft is described by this rolling motion.
[cones.4 | normal | M&C §3.3.4.1, p. 94 and Fig. 3.4]
The picture shows a prolate body. The space cone is outside the body cone, and the axis of symmetry is farther from the angular momentum than the angular velocity is. In the oblate case the arrangement is different. You examine it with the interactive figure of the lesson.
[cones.5 | normal | -]
The angles in the picture are enlarged. For the kick stage the body cone has a half angle of zero point eight degrees, and the space cone a half angle of two point two degrees. Their sum is the nutation angle of three point zero degrees. The construction is useful as a quick plausibility test of a simulation.
[cones.6 | key | M&C §3.3.4.1, p. 93]
The body cone is fixed in the spacecraft, and the space cone is fixed in inertial space. They touch along the angular velocity, and the body cone rolls without slipping.

## exact | 5 · Closed-form attitude
[exact.1 | normal | M&C §3.3.4.1, pp. 91–92, Eqs. (3.108) and (3.110)]
Both parts of the angular velocity have a constant rate, and each has a fixed axis in one of the two frames. The angular momentum is fixed in the inertial frame, and the axis of symmetry is fixed in the body frame. The two rotation angles are therefore linear functions of time.
[exact.2 | normal | M&C §3.3.4.1, pp. 91–92, Eq. (3.105)]
The attitude at time t is a product of three rotations. One is the initial attitude, one is the rotation about the angular momentum, and one is the rotation about the axis of symmetry. The order of the factors is important, and you determine it in the lesson from the kinematic equation of module one.
[exact.3 | normal | -]
The main use of this solution is verification. A simulator for real spacecraft handles a general inertia tensor and external torques, and in general no exact result is available for comparison. The axisymmetric free motion is one of the few cases with an exact reference for the complete attitude.
[exact.4 | normal | -]
The plot shows such a test for the oblate satellite. A Runge-Kutta method of fourth order integrates one thousand seconds with different step sizes. With a step of one second the final attitude error is one point two degrees. With half a second it is zero point zero eight degrees.
[exact.5 | normal | -]
The error decreases by a factor of sixteen when the step is halved, as expected for a method of fourth order. This slope is a stronger test than a single small error. If an error remains constant when the step decreases, the equations contain a mistake. The details of step size selection follow in the next lecture.
[exact.6 | normal | -]
The test must compare the attitude, not only the rates. A simulator can have correct body rates and a wrong sign in the kinematic equation. The nutation angle and the body nutation rate are then still correct in every plot, but the attitude is completely wrong after a few seconds.
[exact.7 | normal | M&C §3.3.4.2, pp. 94–95]
The closed solution has a clear limit. In a real spacecraft the two transverse moments are never exactly equal. For three different moments the free motion is described by Jacobian elliptic functions, and the nutation angle is no longer constant.
[exact.8 | normal | -]
We compute the effect for a deviation of two percent in opposite directions, so that the transverse moments are eleven point eight and twelve point two. The nutation angle then varies between four point two and four point six degrees. The attitude differs from the axisymmetric solution by two point seven degrees after one thousand seconds. For design estimates this is acceptable, for attitude prediction it isn't.
[exact.9 | key | M&C §3.3.4.1, pp. 91–92]
The closed solution is a product of three rotations with angles that are linear in time. It is an exact reference for the verification of an attitude simulator.

## stiff | 6 · Gyroscopic stiffness
[stiff.1 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.3.1, p. 85, Eq. (3.82)]
We now add a small external torque. The torque is the derivative of the angular momentum in the inertial frame, so the angular momentum changes in the direction of the torque vector. If the torque is perpendicular to the angular momentum, the magnitude remains the same to first order, and only the direction changes.
[stiff.2 | normal | M&C §3.3.3.1, p. 85, Eq. (3.82)]
The rate of this change is the torque divided by the magnitude of the angular momentum. A larger angular momentum gives a smaller drift. This property is called gyroscopic stiffness, and it is the basis of spin stabilisation.
[stiff.3 | normal | -]
We compare two cases with a constant disturbance torque of ten micronewton metres, an assumed value for a small satellite. Without spin, the angle grows with the square of time. After one hour the satellite has rotated by three hundred and nine degrees.
[stiff.4 | normal | -]
With the spin of thirty degrees per second, the direction of the angular momentum changes by only zero point two five degrees in the same hour. The angle grows linearly, and it reaches five point nine degrees after one day. The spin doesn't remove the disturbance. It changes a quadratic growth into a slow linear drift.
[stiff.5 | normal | -]
The relation can be used for sizing. If the drift must stay below one degree per day with the same torque, the angular momentum has to be at least fifty newton metre seconds. The oblate satellite would have to spin with thirty revolutions per minute, six times faster than assumed.
[stiff.6 | normal | M&C §3.3.3.1, p. 85, Eq. (3.82)]
The same property makes a commanded change of direction expensive. A thruster torque of ten millinewton metres needs twenty-two minutes to rotate the spin axis of our satellite by ninety degrees. A high spin rate and frequent pointing manoeuvres are conflicting requirements.
[stiff.7 | normal | M&C Ch. 1, pp. 7–8; §3.3.8, p. 116]
Two designs avoid a part of this conflict. In a dual-spin spacecraft a platform with the antenna is held against the rotation. In a momentum-bias spacecraft the main body doesn't spin at all, and a wheel with nearly constant speed provides the angular momentum. The drift relation is valid for the total angular momentum in all three cases.
[stiff.8 | key | M&C §3.3.3.1, p. 85, Eq. (3.82)]
A transverse torque turns the angular momentum in the direction of the torque vector, with a rate equal to the torque divided by the angular momentum. This gives stability against disturbances and makes manoeuvres slow.

## imp | 7 · Response to an impulse
[imp.1 | normal | -]
The drift relation describes the angular momentum. For a short impulse, for example from a separation spring or a thruster, the spin axis has to be considered as well. During the impulse the angular momentum changes, but the attitude has no time to change. After the impulse the two directions no longer coincide.
[imp.2 | normal | -]
The angle between them is the nutation angle, so every transverse impulse starts a nutation. The kick stage receives an impulse of seven point nine newton metre seconds. The angular momentum tilts by three degrees. The spin axis then moves on a circle around the new direction, with a period of three point seven seconds.
[imp.3 | normal | -]
The circle passes through the original direction. The spin axis therefore reaches a maximum deviation of twice the nutation angle, which is six degrees. The mean direction isn't the original one either. On average the thrust of the motor acts along the tilted angular momentum.
[imp.4 | normal | -]
For a burn of five hundred metres per second this gives a lateral velocity of twenty-six metres per second. The loss along the intended direction is less than one percent. The main effect is an error in direction, and it has to be corrected with propellant of the satellite.
[imp.5 | normal | -]
The motion can also be used on purpose. If a second equal impulse follows after half a period, the angular momentum moves to the position that the spin axis has just reached. The two directions coincide again. The spin axis has turned by six degrees, and the nutation is removed.
[imp.6 | normal | -]
In the simulation the remaining nutation angle is below zero point zero two degrees. The method depends on timing, because the half period follows from the moments of inertia. With an error of ten percent in the interval, a nutation of about zero point nine degrees remains. This is another reason to verify the inertia ratio in orbit.
[imp.7 | key | -]
A transverse impulse tilts the angular momentum and starts a nutation around the new direction. The peak deviation of the spin axis is twice the nutation angle.

## damp | 8 · Nutation damping
[damp.1 | normal | M&C §3.3.3.1, p. 87, Eqs. (3.87) and (3.88)]
In a rigid body the nutation continues without end. With energy dissipation it changes slowly, and the direction of the change follows from the energy. At a constant angular momentum the kinetic energy depends only on the nutation angle. We write it with the axial and the transverse component of the angular momentum.
[damp.2 | normal | M&C §3.3.3.1, p. 87, Eq. (3.87); §3.3.3.2, p. 88]
For an oblate body the energy is lowest at a nutation angle of zero. Dissipation therefore reduces the nutation, and the body returns to a pure spin. For a prolate body the energy is highest at zero. Dissipation increases the angle until the body rotates about a transverse axis.
[damp.3 | normal | -]
The amounts are remarkably small. For the flat satellite of our example, a nutation of four point three degrees contains only four millijoules more energy than the pure spin. The total rotational energy is two point two joules. A small passive device is sufficient to remove it.
[damp.4 | normal | M&C §3.3.3.2, p. 88; §4.12, pp. 170–171]
Such a device is called a nutation damper. A common type is a closed ring that is completely filled with a viscous fluid. The nutation accelerates the ring, the fluid lags behind, and the friction converts energy into heat. The Space Technology five mission of NASA carried a damper of this type.
[damp.5 | normal | M&C §4.12, p. 171]
The filling is a design detail with consequences. If a gas bubble remains, the surface tension can hold the fluid in place, and the damping is lost. The ring is therefore commonly filled completely, and bellows compensate the thermal expansion of the fluid.
[damp.6 | normal | M&C §3.3.3.2, p. 88; §3.3.5.2, p. 102]
In a prolate configuration every source of dissipation is harmful. Liquid propellant is an important one. The nutation of a spinning stage with partly filled tanks can grow during a long coast phase. The plot shows the growth for the kick stage with an assumed damping, and the time scale has to be determined for each design.
[damp.7 | normal | -]
The countermeasures are a short coast phase, an active nutation control with thrusters, or a mass distribution with a larger axial moment. For the review of a spinning configuration, the first question is therefore the inertia ratio with its uncertainty, for all fill levels of the tanks and for all deployment states.
[damp.8 | key | M&C §3.3.3.2, p. 88]
Energy dissipation removes the nutation of an oblate spacecraft and increases the nutation of a prolate spacecraft. A passive damper is only suitable for the oblate case.

## recap | Summary
[recap.1 | normal | M&C §3.3.4.1, pp. 90–91]
We summarise the results. In the body frame the axial rate is constant, and the transverse rate turns with the body nutation rate. Its sign shows whether the spacecraft is oblate or prolate.
[recap.2 | normal | M&C §3.3.4.1, pp. 92–93, Eq. (3.106)]
In the inertial frame the axis of symmetry moves around the fixed angular momentum at the constant nutation angle. This angle is computed from the angular momentum. The attitude is a product of three rotations, and it is an exact reference for a simulator.
[recap.3 | normal | M&C §3.3.3.1, p. 85, Eq. (3.82); §3.3.3.2, p. 88]
A torque turns the angular momentum with a rate of torque divided by angular momentum. An impulse starts a nutation, and energy dissipation removes it only for an oblate body.
[recap.4 | normal | -]
In the lesson you implement the body nutation rate, the inertial precession rate, the nutation angle and the closed solution. The two paper derivations concern the two rates. The automatic test compares your closed solution with a numerical integration over one thousand seconds, so a wrong order of the rotations is detected.
[recap.5 | normal | -]
The next lecture completes module two. It covers the numerical integration of the coupled attitude and rate equations, the selection of the step size, and the gravity gradient torque.
