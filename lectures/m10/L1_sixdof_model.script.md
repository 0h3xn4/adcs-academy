# m10.L1 Quadrotor model with six degrees of freedom

## open | Introduction
[open.1 | normal | -]
This lecture is about the simulation model of a complete vehicle. The previous modules treated the rotation, the control loops and the motion of a point mass separately. Flight software has to work with all of them at the same time. It's therefore developed and tested against a model with six degrees of freedom.
[open.2 | normal | -]
The vehicle is a quadrotor. It has four fixed rotors and no other actuators. The equations are short, but translation and rotation are coupled, and the vehicle is unstable without control. The same model structure is used for landers, launch vehicles and satellites with thrusters. Only the forces and torques differ.
[open.3 | normal | -]
Most errors in such models aren't errors of physics. They're errors of convention, for example a wrong sign or a rotation in the wrong direction. A model with such an error often looks plausible. The second main topic of this lecture is therefore the systematic verification of a simulator.
[open.4 | normal | - | pause]
We assume that you know quaternions and attitude matrices from the first module, Euler's equation from the second, and numerical integration. Two derivations are left to you. These are one row of the mixer matrix, and the horizontal acceleration of an inclined vehicle.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one defines the reference frames, and section two the state vector. Sections three and four describe the translation and the rotation. Section five examines their coupling. Section six covers the rotors and the mixer. Section seven is about the numerical integration, and section eight about the verification.
[open.6 | key | -]
After this lecture you can write the equations of motion of a quadrotor with a quaternion. You can describe how four rotor thrusts produce a force and three torques. You can name five tests for a simulator, and you can explain which errors each of them detects.

## frames | 1 · Reference frames
[frames.1 | normal | -]
Two reference frames are needed. The first is the world frame. It's fixed to the ground, and we use the aeronautical convention. The first axis points north, the second axis east, and the third axis down. The frame is called N E D, or north, east, down.
[frames.2 | normal | -]
The third axis has consequences for the signs. Gravity acts in the positive direction. The altitude is the negative of the third coordinate. A vehicle at an altitude of ten metres has a vertical coordinate of minus ten metres, and a climb means a negative vertical velocity.
[frames.3 | normal | M&C §2.9.6, p. 55]
The second frame is fixed to the vehicle. Its origin is the centre of mass. The first axis points forward, the second to the right, and the third down. Rotations about these axes are called roll, pitch and yaw. The positive direction follows from the right-hand rule.
[frames.4 | normal | -]
With these axes, positive roll lowers the right side. Positive pitch raises the nose, and positive yaw turns the nose to the right. You should derive these statements once and write them down. They're the reference for every sign check in this module.
[frames.5 | normal | Faessler et al. 2018, §§II–III, p. 2]
Other sources use other conventions. A frequently cited paper on quadrotors uses a world frame whose third axis points up. Gravity then has a negative sign, and the thrust a positive one. Many robotics programs also use a body frame with the second axis to the left. Every convention is correct in itself.
[frames.6 | normal | M&C §2.9.6, p. 55]
Problems arise when equations from two conventions are combined. Read the definitions of each source before you use an equation from it. In software, state the frame and the units of every input and output in the interface. A conversion belongs to one place, and not into many functions.
[frames.7 | key | -]
The world frame has the axes north, east and down. The body frame has the axes forward, right and down. Altitude is the negative vertical coordinate. The attitude describes the transformation from the world frame into the body frame, as in the first module.

## state | 2 · State vector
[state.1 | normal | -]
The state contains all quantities that are needed to predict the future motion from given inputs. For a rigid body, these are the position and the velocity of the centre of mass, the attitude, and the angular velocity. The inputs are the thrusts of the four rotors.
[state.2 | normal | M&C §3.2, p. 71]
Each quantity is expressed in a particular frame. Position and velocity are expressed in the world frame. The quaternion transforms from the world frame into the body frame. The angular velocity describes the rotation of the body relative to the world, and its components are given in the body frame.
[state.3 | normal | -]
The last choice corresponds to the sensors. A rate gyro is fixed to the vehicle and measures exactly these components. The first choice corresponds to navigation, which reports the position relative to the ground. The state vector therefore matches the quantities that the flight software will receive later.
[state.4 | normal | -]
Together this gives thirteen numbers. There are three for the position, three for the velocity, four for the quaternion and three for the angular velocity. But a rigid body has only six degrees of freedom, so one would expect twelve numbers. The quaternion contains one redundant component, because its magnitude must be one.
[state.5 | normal | -]
The magnitude of one is a constraint that the simulation has to maintain. The equations preserve it exactly, but a numerical integration doesn't. The quaternion is therefore normalised after each step. The order of the thirteen numbers and the position of the scalar component must be the same in the complete program.
[state.6 | key | -]
The state has thirteen components. Position and velocity are given in the world frame, and the angular velocity is given in the body frame. The quaternion connects the two frames. It has four components and one constraint.

## trans | 3 · Translational dynamics
[trans.1 | normal | -]
The first equation is purely kinematic. The derivative of the position is the velocity. Because both are expressed in the world frame, no transformation is necessary. The second equation is Newton's law, with the sum of all forces divided by the mass.
[trans.2 | normal | M&C §3.3.1, p. 79]
Newton's law has its simple form only in an inertial frame. In a rotating frame, additional terms appear. The body frame rotates with the vehicle, sometimes rapidly. We therefore write the translation in the world frame, although the thrust is known in the body frame.
[trans.3 | normal | M&C §3.1.3, Eq. (3.15), p. 70]
Strictly speaking, the world frame rotates too, because it's fixed to the Earth. The Coriolis acceleration at fifteen metres per second is about two millimetres per second squared. That's more than four thousand times smaller than gravity. We neglect it and document this decision as an assumption of the model.
[trans.4 | normal | Faessler et al. 2018, Eq. (2), p. 2]
Two forces act on the vehicle. Gravity is constant in the world frame and points along the positive third axis. The thrust is the sum of the four rotor thrusts. The rotors are fixed to the vehicle, so the direction of the thrust is constant in the body frame, along the negative third axis.
[trans.5 | normal | -]
The thrust has to be transformed into the world frame before the two forces are added. The attitude matrix from the first module transforms from the world into the body frame. You have to decide whether this matrix or its transpose is needed here. This decision is part of the exercise.
[trans.6 | normal | -]
An error at this point is hard to see. If the vehicle is level, both matrices give the same force, for every heading. The hover test therefore passes with the wrong matrix. Only a test with an inclined vehicle and a known direction of motion shows the difference.
[trans.7 | key | -]
Translation is written in the world frame, because Newton's law requires an inertial frame. Gravity is constant there. The thrust is constant in direction in the body frame and must be transformed with the current attitude. This transformation is the coupling between rotation and translation.

## rot | 4 · Rotational dynamics
[rot.1 | normal | M&C §3.3.2, pp. 80–81]
For the rotation, the body frame is the better choice. The inertia tensor describes the distribution of the mass. Expressed in the body frame, it's constant, because the vehicle is rigid. In the world frame it would change with every rotation, and it would have to be calculated again at every step.
[rot.2 | normal | M&C §3.3.2, Eq. (3.81), p. 84]
The equation of motion is Euler's equation from the second module. The derivative of the angular momentum in the body frame is the torque minus the gyroscopic term. This term is the cross product of the angular velocity and the angular momentum. It exists because the body frame rotates.
[rot.3 | normal | -]
How important is the gyroscopic term? In slow flight it's small, because it contains products of two rates. In a fast manoeuvre it couples the three axes. If the rotors are stopped and the vehicle rotates about its intermediate axis of inertia, this term alone turns the axis over again and again.
[rot.4 | normal | -]
The diagram shows this case for our example vehicle. At the start, it rotates with eight radians per second about the pitch axis, with a small disturbance in the other axes. There's no torque. The pitch rate changes its sign twice within ten seconds. The simulator must reproduce such a motion without an artificial loss of energy.
[rot.5 | normal | M&C §3.2.1, Eq. (3.18), p. 71]
The attitude follows from the kinematic equation of the quaternion. Its derivative is one half of the product of the angular velocity and the quaternion. The angular velocity is written as a quaternion with a zero scalar component. The order of the two factors depends on the product convention, so take it from the first module.
[rot.6 | normal | M&C §3.3.2, p. 84]
The four equations are now complete. Two of them are kinematic, for the position and the quaternion. Two are dynamic, for the velocity and the angular velocity. They need only the mass, the inertia tensor and gravity as parameters, and the thrust and the torques as inputs.
[rot.7 | key | -]
Rotation is written in the body frame, because the inertia tensor is constant there. The price is the gyroscopic term. The quaternion is integrated from the angular velocity. With the two translational equations, this gives a complete model of a rigid body.

## couple | 5 · Coupling and stability
[couple.1 | normal | -]
The structure of the equations has an important property. The attitude determines the direction of the thrust, so the rotation influences the translation. The translation has no influence on the rotation in this model. The system is therefore a chain. Torques change the rates, rates change the attitude, and the attitude changes the velocity.
[couple.2 | normal | -]
The vehicle has six degrees of freedom, but only four independent inputs. Such a system is called underactuated. There's no actuator for a horizontal force. For a horizontal acceleration, the vehicle must first rotate. The attitude can't be chosen independently of the desired trajectory.
[couple.3 | normal | -]
An example without control shows the consequence. The vehicle hovers, and the thrust is exactly equal to the weight. The initial roll angle is two degrees, and all torques are zero. According to the equations, the angle stays at two degrees. Nothing brings the vehicle back to the level attitude.
[couple.4 | normal | -]
The horizontal component of the thrust now produces a constant acceleration. After one second, the vehicle has moved by seventeen centimetres. After three seconds, it's one and a half metres, and after five seconds more than four metres. Meanwhile, the altitude decreases by only seven centimetres.
[couple.5 | normal | -]
From the angle to the position, the signal is integrated twice. From the torque to the position, there are four integrations. Such a chain isn't stable without feedback. The altitude alone doesn't show the problem, so an observer may believe for the first second that the vehicle hovers correctly.
[couple.6 | normal | Faessler et al. 2018, Eqs. (2) and (4), p. 2]
The model omits several effects. There's no aerodynamic drag, no delay of the motors, no gyroscopic torque of the rotors and no ground effect. More detailed models contain drag and rotor gyroscopic terms. Keep the list of omissions with the model, because it limits the conclusions that you can draw from a simulation.
[couple.7 | key | -]
A quadrotor has four inputs for six degrees of freedom. Horizontal motion requires an inclination of the vehicle. The model is a chain of integrators from the torque to the position, and it's unstable without control. The controller of the next lecture follows the same chain.

## rotor | 6 · Rotors and mixer
[rotor.1 | normal | PX4 airframe 4001_quad_x]
The four rotors are arranged in the form of an X. The forward axis lies between two arms. We use the numbering of the open autopilot P X four. Rotor one is at the front right, rotor two at the rear left, rotor three at the front left, and rotor four at the rear right.
[rotor.2 | normal | PX4 airframe 4001_quad_x]
Opposite rotors have the same direction of rotation. Rotors one and two turn counter-clockwise, seen from above. Rotors three and four turn clockwise. This arrangement balances the reaction torques. If all rotors turned in the same direction, the vehicle would rotate continuously about its vertical axis.
[rotor.3 | normal | -]
Each rotor contributes to the total thrust. It also produces a torque about the centre of mass, because it's mounted at a distance from it. This lever arm generates roll and pitch torques. The torque follows from the cross product of the position of the rotor and its thrust vector.
[rotor.4 | normal | -]
The second torque is the reaction torque. The motor turns the propeller against the drag of the air, and the opposite torque acts on the vehicle. In this model, it's proportional to the thrust of the rotor. The constant of proportionality has the unit of a length.
[rotor.5 | normal | -]
Consider rotor one as a check of the signs. More thrust at the front right raises this corner. The vehicle rolls to the left, so the roll torque is negative, and the pitch torque is positive. The rotor turns counter-clockwise, so the reaction on the vehicle is clockwise. With the third axis down, this is a positive yaw torque.
[rotor.6 | normal | -]
All relations are linear in the four thrusts. They can be combined in a matrix with four rows and four columns, called the mixer matrix. The first row gives the total thrust, and the others give the three torques. The entries are your derivation. Build the matrix column by column from the cross products.
[rotor.7 | normal | -]
The matrix is invertible, so the relation can be reversed. The controller calculates a desired thrust and three desired torques, and the inverse matrix supplies the thrusts of the individual rotors. This step is called control allocation. It fails if a rotor would need a negative thrust or more than its maximum.
[rotor.8 | normal | -]
The authority isn't equal for all axes. In our example, the lever arm for roll and pitch is fourteen centimetres. The constant of the reaction torque is only one point six centimetres. For the same change of the rotor thrusts, the yaw torque is almost nine times smaller. Yaw is therefore the slowest axis of a quadrotor.
[rotor.9 | key | -]
Each rotor produces a thrust, a torque from its lever arm and a reaction torque. The mixer matrix combines these relations. Its inverse is the control allocation. Verify every sign with one rotor alone, before you use the matrix.

## integ | 7 · Numerical integration
[integ.1 | normal | -]
The equations are solved numerically in steps of fixed length. During a step, the rotor thrusts are constant. This corresponds to a digital controller, which calculates a new command once in every cycle. The simulation and the controller therefore use the same time grid, or the controller uses a multiple of it.
[integ.2 | normal | Vallado §8.5, Eq. (8-6), p. 529]
We use the classical Runge-Kutta method of fourth order. In each step, the derivatives are evaluated four times, at the beginning, twice in the middle and at the end. The new state results from a weighted mean of the four values. The two evaluations in the middle have twice the weight of the others.
[integ.3 | normal | -]
Afterwards the quaternion is normalised. The error of its magnitude is very small with this method. In our example, with a step of ten milliseconds, it's about two parts in one hundred million after thirty seconds. The normalisation prevents an accumulation in long simulations, but it doesn't correct an error of the direction.
[integ.4 | normal | Vallado §8.5, p. 529]
The order describes how the error depends on the step. With a method of fourth order, half of the step reduces the global error by a factor of about sixteen. With a method of first order, the factor is only two. This property can be measured, and it's used for the verification later.
[integ.5 | normal | -]
How long may a step be? In a manoeuvre of two seconds, our example has a position error of fourteen micrometres with a step of twenty milliseconds. Accuracy alone would permit an even longer step. The simple Euler method has an error of fifteen centimetres with the same step.
[integ.6 | normal | -]
The second criterion is the fastest dynamics in the system. With a controller, the rates react within some tens of milliseconds. The step must be clearly shorter than this time. A step of four milliseconds is a suitable choice for this module. A minute of flight then requires fifteen thousand steps.
[integ.7 | key | -]
The method is a Runge-Kutta method of fourth order with constant inputs in each step. The quaternion is normalised after each step. The step follows from the required accuracy and from the fastest dynamics, and not from the available computing time.

## verif | 8 · Verification of the simulator
[verif.1 | normal | Gundy-Burlet 2013, §III, p. 3]
Two terms have to be distinguished. Verification asks whether the program solves the equations correctly. Validation asks whether the equations describe reality with sufficient accuracy, and it needs measurements from the vehicle. This section deals with verification only. It's possible without any flight data.
[verif.2 | normal | -]
The first test is the equilibrium. The vehicle is level and at rest, and each rotor carries one quarter of the weight. All thirteen derivatives must then be zero. Repeat the test with several headings, because the result mustn't depend on the heading.
[verif.3 | normal | -]
The second test is free fall. The rotors produce no thrust. The acceleration must be equal to gravity, for every attitude and every angular velocity. This test examines the translational equation without the thrust. A dependence on the attitude would mean that gravity is expressed in the wrong frame.
[verif.4 | normal | M&C §3.3.1–3.3.2, pp. 79–84]
The third test uses conservation laws. With four equal thrusts there's no torque. The angular momentum in the world frame and the rotational energy then stay constant, even if the vehicle tumbles. Without thrust, the sum of kinetic and potential energy is constant too. These quantities are simple to calculate.
[verif.5 | normal | Vallado §8.5, p. 529]
The fourth test measures the order of the integration. A manoeuvre is calculated with several step sizes and compared with a very small step. The diagram shows our result. With each halving of the step, the error decreases by a factor of about sixteen. The Euler method is shown for comparison.
[verif.6 | normal | -]
The fifth test is an independent model. The same physics is programmed a second time in a different form. For example, it uses the attitude matrix instead of the quaternion, and another integration method. Both programs must give the same trajectory for a general manoeuvre with all axes in motion.
[verif.7 | normal | -]
Which test finds which error? We've inserted five errors into our simulator, one after the other, and applied all tests. The errors are a wrong direction of the thrust transformation, a missing gyroscopic term, a wrong order of the quaternion product, a rate that's integrated with first order, and a wrong sign of the reaction torque.
[verif.8 | normal | -]
The hover and the free-fall test find none of these errors. The conservation test finds the three errors in the rotational equations. The order test finds only the error in the integration. The wrong transformation of the thrust and the wrong sign of the reaction torque pass the first four tests.
[verif.9 | normal | -]
The independent model finds all five errors. But this is only true because it was derived separately. If both programs use the same mixer matrix, a sign error in this matrix remains hidden. The independence must include the derivation of the equations and not only the programming.
[verif.10 | normal | -]
In our test, the wrong direction of the thrust transformation leads to a difference of fifteen metres after two seconds. The wrong reaction torque leads to only fourteen centimetres. The size of the difference therefore isn't a measure of the severity. The second error would make the yaw control unstable.
[verif.11 | key | -]
Verify a simulator with the equilibrium, free fall, conservation laws, the order of the integration and an independent model. Each test covers only a part of the equations. Repeat all of them after every change, preferably automatically.

## recap | Summary
[recap.1 | normal | M&C §3.3.2, p. 84]
We've built a model of a complete vehicle. The state has thirteen components. The translation is written in the world frame, and the rotation in the body frame. The attitude determines the direction of the thrust and connects the two parts.
[recap.2 | normal | -]
The four rotors produce one force and three torques. The mixer matrix describes this relation. The vehicle is underactuated and unstable without control. Several physical effects have been omitted on purpose. Most errors concern signs and transformations, and they're found only by a combination of tests.
[recap.3 | normal | -]
In the exercise for this lecture, you implement the mixer matrix, the derivatives, the integration step and the energy, and you derive one row of the matrix and the horizontal acceleration of an inclined vehicle. The tests of section eight are a good plan for your own checks.
[recap.4 | key | -]
The next lecture closes the control loops around this model. It adds the measurements of the sensors, a filter for the attitude, and a cascade of controllers from the position down to the angular velocity.
