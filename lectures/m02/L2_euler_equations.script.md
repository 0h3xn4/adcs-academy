# m02.L2 Euler's equations and spin stability

## open | Introduction
[open.1 | normal | M&C §3.3.2, p. 84, Eq. (3.81)]
This lecture derives the equation of motion for the rotation of a rigid spacecraft. It relates the torque to the rate of change of the angular velocity. In attitude dynamics it has the role that Newton's second law has for translation, and it is known as Euler's rotational equation.
[open.2 | normal | -]
Together with the kinematic equation from module one it forms a complete attitude simulator. The torque changes the angular velocity, and the angular velocity changes the attitude. The same equation is used in the design of the controller, in the feedforward torque of a slew manoeuvre, and in the prediction of the motion after separation from the launcher.
[open.3 | normal | M&C §3.3.3.2, p. 88]
Mistakes in this area can affect an entire mission. Explorer one, the first satellite of the United States, was intended to spin about its longitudinal axis. In orbit it changed to a rotation about a transverse axis, without any external torque. At the end of this lecture you can predict this behaviour from the moments of inertia.
[open.4 | normal | - | pause]
We assume a rigid body whose mass properties are known from the previous lecture. External torques, for example from gravity and from the magnetic field, are treated as given. The gravity gradient torque and the numerical simulation follow in lecture four of this module.
[open.5 | normal | - | pause]
The lecture has eight sections. We begin with the angular momentum in the inertial frame and with derivatives in a rotating frame. From these we obtain Euler's equation, and we extend it to reaction wheels. The next sections cover the conserved quantities and the geometry of the free motion. The last two sections treat the stability of a spin and the effect of energy dissipation.
[open.6 | key | -]
After this lecture you can derive the equation of motion with and without reaction wheels, use the conserved quantities as a test of a simulation, and decide about which axis a spacecraft can spin in a stable way.

## mom | 1 · Torque and angular momentum
[mom.1 | normal | M&C §3.3.1, pp. 78–79, Eqs. (3.53) and (3.58)]
The basis is the balance of angular momentum. In an inertial frame, the rate of change of the angular momentum about the centre of mass is equal to the sum of the external torques about the centre of mass. Without external torque the angular momentum vector is constant in magnitude and in direction.
[mom.2 | normal | M&C §3.3.1, p. 78, Eq. (3.53)]
Only external torques appear in this balance. The forces between two parts of the spacecraft occur in pairs that act along the same line, and their torques cancel. A reaction wheel, a moving antenna or sloshing propellant can therefore never change the total angular momentum. They only redistribute it.
[mom.3 | normal | M&C §3.3.1, p. 79]
The equation holds even if the centre of mass is accelerated, as it is in every orbit. This allows us to treat orbit and attitude separately. The equation does not hold in a rotating frame, however, and this restriction is the reason for the next section.
[mom.4 | normal | M&C §3.3.2, p. 80]
The difficulty is the inertia tensor. The angular momentum is the inertia tensor multiplied by the angular velocity. In the inertial frame the elements of the tensor change continuously while the spacecraft rotates. In the body frame they are constant. We therefore want to write the balance in body components.
[mom.5 | key | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 80]
The balance of angular momentum is valid in the inertial frame, and the inertia tensor is constant in the body frame. The derivation has to combine both frames.

## trans | 2 · Derivatives in a rotating frame
[trans.1 | normal | M&C §3.1.3, p. 70, Eqs. (3.13) and (3.14)]
We need a relation between the derivatives of a vector in two frames. The components of a vector v in the body frame are the attitude matrix times its components in the inertial frame. We differentiate this product. The result has two terms, one with the derivative of the vector and one with the derivative of the attitude matrix.
[trans.2 | normal | M&C §3.1.1, p. 68, Eq. (3.3); §3.1.3, p. 70, Eq. (3.14)]
The derivative of the attitude matrix is known from module one. It is minus the cross product matrix of omega, multiplied by the attitude matrix. We insert it, and we express the result with the vector in body components. The second term becomes minus omega cross v.
[trans.3 | normal | M&C §3.1.3, p. 70, Eq. (3.14)]
We solve for the derivative in the inertial frame. It is the derivative seen in the body frame plus omega cross v. This relation is called the transport theorem. It holds for every vector, for example for a position, a magnetic field or an angular momentum.
[trans.4 | normal | -]
A magnetometer shows both parts. Suppose that the field is constant in the inertial frame with a magnitude of forty microtesla, and that the satellite rotates with one degree per second perpendicular to it. The measured vector then changes by zero point seven microtesla per second, although the field itself doesn't change.
[trans.5 | normal | -]
Many detumbling controllers use this effect. They estimate the angular velocity from the change of the measured field. The estimate assumes that the change of the field itself is small, and the transport theorem states exactly which term is neglected.
[trans.6 | key | M&C §3.1.3, p. 70, Eq. (3.14)]
The derivative in the inertial frame is the derivative in the body frame plus omega cross the vector.

## euler | 3 · Euler's equation
[euler.1 | normal | M&C §3.3.2, p. 84, Eq. (3.80)]
We apply the transport theorem to the angular momentum. The external torque is equal to the derivative of H in the body frame plus omega cross H. All vectors in this equation are now given in body components.
[euler.2 | normal | M&C §3.3.2, p. 84, Eqs. (3.80) and (3.81)]
For a rigid body, H is the constant inertia tensor times omega. Its derivative in the body frame is the inertia tensor times the angular acceleration. We solve for this term and obtain Euler's equation. The inertia times the angular acceleration is the external torque minus omega cross I omega.
[euler.3 | normal | M&C §3.3.7, p. 112]
The second term is called the gyroscopic torque. It isn't a torque in the sense of the balance equation, because no external body causes it. It appears because the equation is written in a rotating frame. The term is quadratic in the angular velocity, so it is small for slow manoeuvres and dominant for spinning spacecraft.
[euler.4 | normal | M&C §3.3.2, p. 83; §3.3.3.1, p. 85]
The gyroscopic torque vanishes if the angular momentum is parallel to the angular velocity. According to the previous lecture this is the case only for a rotation about a principal axis. For every other axis a constant angular velocity requires a permanent torque.
[euler.5 | normal | -]
We compute this torque for the satellite of the previous lecture. It has a deployed panel and a product of inertia of minus twenty-four. A slew with a constant rate of zero point five degrees per second about body axis two needs a holding torque of one point eight millinewton metres about axis one.
[euler.6 | normal | -]
This value is small compared with the torque of a reaction wheel, but it acts during the entire slew and always in the same direction. In an open loop simulation without this torque the satellite would leave the commanded axis. In flight the feedback controller supplies the torque, and a feedforward term reduces the remaining error.
[euler.7 | normal | M&C §3.3.2, p. 84, Eq. (3.81)]
For the implementation the equation is solved for the angular acceleration. The inertia tensor is a full matrix, so a linear system with three equations has to be solved. The inverse of the constant matrix can be computed once in advance. A transformation into principal axes isn't necessary.
[euler.8 | normal | -]
A frequent error is a division by the diagonal elements. In our example a torque of twelve point six millinewton metres about axis two gives zero point zero two three degrees per second squared about axis two, and in addition zero point zero zero four about axis three. The division by the diagonal gives zero point zero two and no motion about axis three at all.
[euler.9 | key | M&C §3.3.2, p. 84, Eq. (3.81)]
The inertia tensor times the angular acceleration is equal to the external torque minus the gyroscopic torque. With a full inertia matrix this is a coupled linear system.

## wheel | 4 · Reaction wheels
[wheel.1 | normal | M&C Problem 3.8, p. 120]
Most satellites are controlled with reaction wheels. A wheel stores angular momentum in its rotor. We therefore write the total angular momentum as the sum of two parts, the inertia tensor times omega and the wheel momentum h. The inertia is that of the entire satellite, including the wheels as if they were locked.
[wheel.2 | normal | M&C Problem 3.8, p. 120]
The vector h is the momentum of the rotors relative to the body. The derivation is the same as before. We insert the sum into the balance of angular momentum and use the transport theorem. Two new terms appear, the derivative of h and omega cross h.
[wheel.3 | normal | M&C Problem 3.8, p. 120; §3.3.5.1, p. 102, Eq. (3.147)]
The derivative of h is the control. If the motor accelerates the rotor in one direction, the body is accelerated in the opposite direction. A change of the wheel momentum by fifty millinewton metres about axis one accelerates our satellite by zero point zero two degrees per second squared.
[wheel.4 | normal | M&C Problem 3.8, p. 120]
The term omega cross h couples the stored momentum to the rotation of the body. It is present even if the wheel runs at a constant speed. Suppose that the wheels store four newton metre seconds along axis one, and that the satellite rotates with zero point five degrees per second about axis two.
[wheel.5 | normal | -]
The gyroscopic torque of the wheels is then thirty-five millinewton metres about axis three. This is almost twenty times the value from the inertia tensor alone. In a satellite with wheels, the wheel momentum usually determines the gyroscopic torque, and the feedforward term must contain it.
[wheel.6 | normal | M&C §3.3.5.1, pp. 100–102, Eqs. (3.139)–(3.147); Problem 3.8, p. 120]
A note on conventions is necessary here. The main text of the reference book uses a different division. There the wheel momentum is the axial momentum relative to inertial space, and the axial inertia of the rotors is removed from the inertia tensor. Both forms describe the same motion, but their inertia values must not be mixed.
[wheel.7 | normal | M&C §3.3.7, pp. 111–112, Eq. (3.173)]
The sum of both parts is also useful for failure detection. The Hubble Space Telescope computes the total angular momentum from gyro rates and wheel speeds. The known torques explain the slow changes of this sum. A large unexplained torque indicates a failure of a gyro or of a wheel tachometer.
[wheel.8 | key | M&C Problem 3.8, p. 120]
Reaction wheels add two terms. The change of the wheel momentum is the control torque, and omega cross h is a gyroscopic torque that exists at constant wheel speed.

## inv | 5 · Conserved quantities
[inv.1 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eqs. (3.75)–(3.77)]
Without external torque and without wheels, two quantities are constant. The first is the angular momentum vector in the inertial frame. The second is the kinetic energy of the rotation, which is one half of omega transposed times I times omega. In a rigid body only an external torque can change it.
[inv.2 | normal | M&C §3.3.3.1, p. 85]
In the body frame the direction of the angular momentum changes, because the body rotates relative to it. Its magnitude remains constant. The components of H in the body frame therefore move on a sphere, and we use this property in the next section.
[inv.3 | normal | -]
Both quantities are standard tests for a simulation. The plot shows a free motion that was integrated with a step of zero point one seconds. The relative errors of the momentum magnitude and of the energy remain below one part in one hundred million over four minutes. A growing error indicates a step size that is too large.
[inv.4 | normal | -]
These two scalar tests are not sufficient. A wrong sign of the gyroscopic term leaves the magnitude of the angular momentum and the energy unchanged. The lesson asks you to show this. The resulting motion is wrong, although both curves are perfectly flat.
[inv.5 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.79b)]
The complete test uses the vector. The attitude is integrated together with the angular velocity, and the angular momentum is transformed into the inertial frame at every step. All three components must remain constant. With the wrong sign, the direction of this vector changes within seconds.
[inv.6 | key | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.77)]
In a free motion the kinetic energy and the angular momentum vector in the inertial frame are constant. A simulator has to pass the test with the complete vector.

## pol | 6 · Geometry of the free motion
[pol.1 | normal | M&C §3.3.3.1, pp. 85–86, Eq. (3.85)]
The conserved quantities describe the free motion without a solution of the differential equation. We use principal axes and the components of the angular momentum. The constant magnitude defines a sphere, and the constant energy defines an ellipsoid. The angular momentum satisfies both conditions, so it moves along the curve of intersection.
[pol.2 | normal | M&C §3.3.3.1, pp. 86–87 and Fig. 3.2]
The picture shows these curves for a small spacecraft with the principal moments ten, fourteen and eighteen kilogram metres squared. Every curve belongs to one value of the energy. Around the minor axis and around the major axis we find closed curves. The angular momentum stays in the vicinity of these axes.
[pol.3 | normal | M&C §3.3.3.1, p. 87, Eq. (3.89)]
The intermediate axis is different. No closed curve surrounds it. Two curves intersect there, and they separate the motion about the minor axis from the motion about the major axis. They are called separatrices. A state near the intermediate axis moves away from it, passes the opposite side, and returns.
[pol.4 | normal | M&C §3.3.3.3, p. 89]
In the literature the word polhode is used for the corresponding path of the angular velocity on the energy ellipsoid. The two descriptions contain the same information. For the analysis of simulation data the momentum sphere is more convenient, because its radius is constant.
[pol.5 | normal | M&C §3.3.3.1, p. 87, Eq. (3.86)]
One number determines the family of curves. The square of the momentum divided by twice the energy has the unit of a moment of inertia, and it always lies between the smallest and the largest principal moment. The lesson asks you with which value it has to be compared.
[pol.6 | key | M&C §3.3.3.1, pp. 85–87]
The angular momentum in the body frame moves along the intersection of a sphere and an ellipsoid. The curves surround the minor axis or the major axis, but never the intermediate axis.

## stab | 7 · Stability of a spin
[stab.1 | normal | M&C §3.3.3.1, pp. 84–85, Eq. (3.82)]
Spin stabilisation is a simple method to keep the direction of an axis. The larger the angular momentum, the smaller is the rotation of the axis that a disturbance torque produces in a given time. The method requires that small deviations from the spin axis remain small.
[stab.2 | normal | M&C §3.3.3.1, p. 86]
For the analysis we assume a spin with a constant rate about one principal axis and small rates about the two others. We insert this into Euler's equation and neglect products of small quantities. Two coupled linear equations remain, and their combination gives one equation of second order.
[stab.3 | normal | M&C §3.3.3.1, p. 86]
The second derivative of the disturbance is minus a constant k multiplied by the disturbance. The constant depends on the three moments of inertia and on the spin rate. You derive it on paper in the lesson. Its sign determines the type of the motion.
[stab.4 | normal | M&C §3.3.3.1, p. 86]
If k is positive, the disturbance is a harmonic oscillation with a constant amplitude. This is nutation. If k is negative, the disturbance grows exponentially. The result agrees with the geometry of the previous section. A spin about the major or the minor axis is stable, and a spin about the intermediate axis is unstable.
[stab.5 | normal | -]
We simulate the small spacecraft with a spin of thirty degrees per second and with disturbances of one percent about the other axes. For the minor and the major axis, the angle between the spin axis and the angular momentum remains below two degrees.
[stab.6 | normal | M&C §3.3.4.2, pp. 95–96]
For the intermediate axis the disturbance grows by a factor of e every six point four seconds. After forty-four seconds the spin axis is perpendicular to the angular momentum, and it then turns over completely. The motion is periodic, so the axis returns, and a reversal occurs every seventy-six seconds.
[stab.7 | normal | -]
Smaller disturbances don't prevent this. If the initial disturbance is ten times smaller, the first reversal is delayed by only fifteen seconds. An unstable equilibrium can't be used without active control, no matter how carefully the spacecraft is released.
[stab.8 | normal | Mardešić et al. 2020, p. 1]
The effect was observed in orbit in nineteen eighty-five. The cosmonaut Dzhanibekov released a rotating wing nut, and its orientation reversed suddenly after a number of turns. In the literature the behaviour is known as the Dzhanibekov effect or as the tennis racket effect.
[stab.9 | key | M&C §3.3.3.1, pp. 85–87]
For a rigid body, a spin about the major or the minor axis is stable. A spin about the intermediate axis is unstable, and the disturbance grows exponentially.

## diss | 8 · Energy dissipation
[diss.1 | normal | M&C §3.3.5, p. 99; §3.3.3.2, p. 88]
Real spacecraft are not perfectly rigid. Antennas and solar panels bend, and propellant moves in the tanks. These motions convert kinetic energy into heat. The forces are internal, so the angular momentum remains constant while the energy decreases.
[diss.2 | normal | M&C §3.3.3.1, pp. 86–87, Eqs. (3.85) and (3.86)]
For a pure spin the energy is the square of the angular momentum divided by twice the moment of inertia. At a given angular momentum the spin about the minor axis has the highest energy, and the spin about the major axis has the lowest. With dissipation the motion ends in the state with the lowest energy.
[diss.3 | normal | -]
We add a simple model of internal damping to the simulation. The spacecraft begins with a spin about the minor axis and a deviation of two degrees. The deviation grows slowly at first. After about nine minutes the spin axis is forty-five degrees away from the angular momentum, and after about seventeen minutes the spacecraft rotates about its major axis.
[diss.4 | normal | -]
In this final state the energy has decreased to fifty-six percent of the initial value. The rotation rate has decreased from thirty to about seventeen degrees per second. The angular momentum is unchanged. The time scale depends on the damping, which is an assumption in this model, but the final state doesn't depend on it.
[diss.5 | normal | M&C §3.3.3.2, p. 88]
This explains the behaviour of Explorer one. The satellite was long and slender, so its longitudinal axis was the minor axis. The energy loss was attributed to its four flexible wire antennas. The satellite entered a flat spin, a rotation about an axis perpendicular to the intended one.
[diss.6 | normal | M&C §3.3.3.2, p. 88]
The sign of the final spin is also uncertain. The momentum crosses a separatrix, and small differences decide whether the spacecraft ends with the positive or the negative major axis along the momentum. In our simulation a moderate change of the damping reverses the result. For an antenna or an instrument this can mean the wrong direction.
[diss.7 | normal | M&C §3.3.3.2, p. 88; §3.3.5.2, p. 102]
Two design rules follow. A spacecraft that relies on spin stabilisation without control should spin about its major axis, so its shape is flat and not slender. If a spin about the minor axis is unavoidable, for example during an orbit manoeuvre, its duration must be short compared with the growth of the nutation, or an active nutation control is required.
[diss.8 | normal | M&C §3.3.3.2, p. 88]
For a spin about the major axis the dissipation is helpful, because it reduces nutation. Spinning spacecraft therefore often carry passive nutation dampers. The same device would destabilise a spin about the minor axis, so its effect has to be evaluated together with the mass properties.
[diss.9 | key | M&C §3.3.3.2, p. 88]
With energy dissipation only the spin about the major axis is stable. A spacecraft that spins about its minor axis ends in a flat spin.

## recap | Summary
[recap.1 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.1.3, p. 70, Eq. (3.14); §3.3.2, p. 84, Eq. (3.81)]
We summarise the results. The external torque changes the angular momentum in the inertial frame. The transport theorem converts this balance to the body frame, and the result is Euler's equation with the gyroscopic torque.
[recap.2 | normal | M&C Problem 3.8, p. 120; §3.3.1, p. 79, Eq. (3.58)]
Reaction wheels add the control torque and a coupling with the stored momentum. In a free motion the energy and the inertial angular momentum vector are constant, and both are used to test a simulator.
[recap.3 | normal | M&C §3.3.3.1, pp. 85–87; §3.3.3.2, p. 88]
A rigid body can spin about its major or its minor axis. With energy dissipation only the major axis remains stable.
[recap.4 | normal | -]
In the lesson you implement the equation of motion with wheels, the energy, the momentum, and a function that evaluates the stability of a spin. The automatic test checks the angular momentum vector in the inertial frame. The two paper derivations concern the constant k and the equation for the first axis with constant wheel momentum.
[recap.5 | normal | -]
The next lecture treats spacecraft with an axis of symmetry. For these the equation of motion has a closed solution, and we can compute the nutation and the precession of a spinning satellite directly.
