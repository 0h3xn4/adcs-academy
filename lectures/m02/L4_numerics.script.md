# m02.L4 Numerics and the gravity-gradient torque

## open | Introduction
[open.1 | normal | M&C §3.3.2, p. 84]
This lecture turns the equations of module two into an attitude simulator. The first part covers the numerical integration of the coupled attitude and rate equations. The second part adds the first external torque, the gravity gradient, which acts on every spacecraft in orbit around the Earth.
[open.2 | normal | Vallado §8.5.1, p. 536]
A simulator is used for the design of controllers, for the verification of flight software and for the analysis of flight data. All results depend on the accuracy of the integration. For the orbits of Landsat four and Landsat six, a fixed step of one minute gave an error of about forty-seven metres. With three minutes the average error was nine hundred and thirty-six metres.
[open.3 | normal | -]
The step was three times larger, and the error was twenty times larger. A plot of such an orbit looks correct in both cases. The size of the numerical error has to be measured, and this lecture shows the methods. They are the same for orbit and attitude.
[open.4 | normal | - | pause]
We assume a rigid body with a known inertia tensor, the quaternion kinematics of module one and Euler's equation. The gravity field is spherically symmetric, and the orbit is known. Other disturbance torques, for example from drag and solar radiation pressure, are not part of this lecture.
[open.5 | normal | - | pause]
The lecture has eight sections. We define the state vector, and we integrate it with a Runge-Kutta method. The next sections cover the step size, numerical stability, error estimation and conservation tests. The last two sections treat the gravity-gradient torque and the motion that it produces.
[open.6 | key | -]
After this lecture you can write a simulator for the attitude motion, select the step size from a measured error, recognise typical implementation errors, and estimate the effect of the gravity gradient on pointing and momentum.

## state | 1 · State vector
[state.1 | normal | M&C §3.3.2, p. 84, Eqs. (3.79d) and (3.81)]
The motion of a rigid body is described by two differential equations. The first gives the derivative of the quaternion, and it contains the angular velocity. The second is Euler's equation for the angular velocity, and it contains the torque. In module one the angular velocity was a given function of time. Now it is a result.
[state.2 | normal | M&C §3.3.2, p. 84; §3.3.6.1, p. 104, Eq. (3.155)]
The two equations are coupled. The angular velocity changes the attitude. The attitude determines the torque, because gravity acts in a direction that is fixed relative to the Earth. The torque in turn changes the angular velocity. The equations therefore have to be integrated together.
[state.3 | normal | M&C §3.3.2, p. 84, Eqs. (3.79d) and (3.81)]
We combine both variables in one state vector x. It has seven elements, four for the quaternion and three for the angular velocity. The simulator needs one function that returns the derivative of this vector for a given time and state. The inertia tensor and the torque model are parameters of the function.
[state.4 | normal | -]
This interface separates the physical model from the numerical method. The integrator doesn't know anything about spacecraft, and the model doesn't know the step size. Both parts can be tested alone. Reaction wheels add one element for the momentum of each wheel, and the integrator remains the same.
[state.5 | normal | -]
As an example we use a small Earth observation satellite. Its principal moments are twenty-four, thirty and twelve kilogram metres squared. After separation it rotates with seven point five degrees per second about an axis that isn't a principal axis. We use this rotation as a test case in the following sections.
[state.6 | key | M&C §3.3.2, p. 84]
The state vector contains the quaternion and the angular velocity. One function returns its derivative, and both equations are integrated together.

## rk | 2 · Runge-Kutta integration
[rk.1 | normal | Vallado §8.5, pp. 528–529, Eqs. (8-5) and (8-6)]
The simplest integrator uses the derivative at the beginning of the step and extrapolates along a straight line. This is the Euler method. The classical Runge-Kutta method evaluates the derivative four times in every step, once at the beginning, twice in the middle and once at the end.
[rk.2 | normal | Vallado §8.5, p. 529, Eq. (8-6)]
Each evaluation uses a state that is built from the previous one. The new state is the old state plus the step times a weighted average of the four derivatives, and the two values in the middle have twice the weight. The method needs only the current state, so it can start at any time.
[rk.3 | normal | Vallado §8.5, p. 529]
The local error of one step is of fifth order in the step size. The number of steps grows when the step becomes smaller, so the error at a fixed final time is of fourth order. The method is therefore called a fourth-order method.
[rk.4 | normal | Vallado §8.5, p. 529, Eq. (8-6)]
The torque belongs to the derivative. It has to be evaluated for the time and the state of each stage, four times in every step. A common shortcut computes the torque once at the beginning of the step and keeps it constant. This looks harmless if the torque changes slowly.
[rk.5 | normal | -]
We simulate our satellite for one orbit with the gravity-gradient torque and a step of ten seconds. With the torque at every stage, the attitude error is below one millionth of a degree. With the constant torque, the error is zero point seven five degrees. The shortcut reduces the accuracy by a factor of several million.
[rk.6 | normal | -]
The quaternion needs a normalisation after each complete step, as in module one. The four stages inside the step are not normalised, because this would change the method. A torque from a digital controller is a different case. It is constant between two samples in reality, so the step must end at every sample time.
[rk.7 | key | Vallado §8.5, p. 529, Eq. (8-6)]
The classical Runge-Kutta method uses four derivatives in every step and has fourth-order accuracy. The torque is evaluated for the time and the state of each stage.

## step | 3 · Step size
[step.1 | normal | Vallado §8.5.1, p. 536]
The step size depends on the most rapidly varying component of the motion and on the required accuracy. In an attitude simulation this component can be the rotation of the body, the nutation, a flexible mode, or the controller. The orbital motion is slower by several orders of magnitude.
[step.2 | normal | Vallado §8.5.1, p. 536]
The first step size is a guess. A step of one tenth of the shortest period is a common starting value. For our tumbling satellite one revolution takes forty-eight seconds, so the guess is about five seconds. The question is which error this step causes.
[step.3 | normal | -]
The plot shows the attitude error after one thousand seconds. With a step of four seconds it is one point one degrees. With two seconds it is zero point zero five degrees, and with one second it is zero point zero zero three degrees. The guess of five seconds gives an error of three degrees, which isn't acceptable.
[step.4 | normal | Vallado §8.5, p. 529]
In a logarithmic plot the points approach a straight line with the slope four. Half the step size gives one sixteenth of the error, and twice the computing time. This high order is the reason for the wide use of the method. A moderate reduction of the step is usually sufficient.
[step.5 | normal | -]
The error can't be reduced without limit. The lower curve uses double precision, and the upper curve uses single precision, which is common on processors without hardware for double precision. In single precision the error remains at a few thousandths of a degree for all steps below one second. The rounding errors of the individual steps then dominate.
[step.6 | normal | -]
A smaller step is therefore not always better. In single precision it increases the computing time without any gain. The useful range lies between the step that is limited by accuracy and the step that is limited by rounding, and both limits are found by a measurement.
[step.7 | key | Vallado §8.5, p. 529; §8.5.1, p. 536]
The fastest motion and the required accuracy determine the step size. For a fourth-order method, half the step gives about one sixteenth of the error, until rounding errors dominate.

## stab | 4 · Numerical stability
[stab.1 | normal | Doehring et al. 2024, §2.2, p. 4, Eq. (2.7)]
Accuracy isn't the only condition. For an oscillation, each step multiplies the amplitude by a factor that depends on the frequency and on the step size. The method is stable if the magnitude of this factor isn't larger than one. You derive the factor on paper in the lesson.
[stab.2 | normal | -]
The effect is important for fast modes. Suppose that a solar panel has a flexible mode with a frequency of one hertz, and that the model contains no damping. The exact solution is an oscillation with constant amplitude. We integrate it with three step sizes.
[stab.3 | normal | -]
With a step of half a second the amplitude grows by a factor of seventeen in two seconds. The simulation diverges, although the physical system is stable. This error is easy to detect, because the values soon become unreasonable.
[stab.4 | normal | -]
With a step of a quarter of a second the result looks plausible, but it is wrong as well. After ten seconds only four percent of the amplitude remain. The method has introduced an artificial damping. An engineer could conclude that the panel oscillation decays quickly, and that a slew needs no settling time.
[stab.5 | normal | Vallado §8.5.1, p. 536]
With one tenth of the period, the usual starting value, the amplitude is ninety-six percent after ten seconds. After one minute it is seventy-eight percent. For a study of damping this step is still too large. With one twentieth of the period more than ninety-nine percent remain after one minute.
[stab.6 | normal | -]
The fast mode restricts the step for the entire simulation, even if its amplitude is small. Two solutions are common. The mode is removed from the model if it isn't relevant for the question, or the simulation accepts the small step. In both cases the decision has to be documented.
[stab.7 | key | Doehring et al. 2024, §2.2, p. 4, Eq. (2.7)]
A step that is too large for a fast mode causes growth or artificial damping. The model has to be checked for its fastest mode before the step size is chosen.

## err | 5 · Error estimation
[err.1 | normal | -]
In the previous sections the error was known, because we had a reference with a much smaller step. In a new simulation no reference exists. The error has to be estimated from the simulation itself.
[err.2 | normal | Fehlberg 1969, p. 16]
The classical method is step doubling, also called Richardson extrapolation. The same case is computed twice, first with the step h and then with half the step. If both results agree within the tolerance, the step is sufficient. The difference also gives an estimate of the remaining error.
[err.3 | normal | -]
The estimate uses the order of the method. If the error of the first result is sixteen times the error of the second, their difference determines both errors. You derive the factor in the lesson, and you use it to compute the step for a given tolerance.
[err.4 | normal | -]
The assumption behind this estimate must be verified. A third run with a quarter of the step shows whether the differences decrease with the expected ratio. If they don't, the step is outside the asymptotic range, or the model contains a discontinuity, for example a thruster that switches within a step.
[err.5 | normal | Vallado §8.5, pp. 530–531]
Embedded methods automate this test. The method of Runge, Kutta and Fehlberg computes two results of different order in every step and compares them. The step is reduced if the difference is too large, and increased if it is very small. This is efficient for eccentric orbits, where the speed varies strongly.
[err.6 | normal | Vallado §8.5.1, pp. 536–537]
In this course the simulator has a fixed step. The results are then available at regular times, and a run can be repeated exactly. The price is that the step must be verified for each type of manoeuvre. A step that is sufficient for Earth pointing isn't automatically sufficient for a tumbling satellite.
[err.7 | key | Fehlberg 1969, p. 16]
Step doubling estimates the error without a reference. The case is computed with h and with half of h, and the difference is compared with the tolerance.

## cons | 6 · Conservation tests
[cons.1 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eqs. (3.77) and (3.79b)]
Physics provides an additional test. Without external torque, the angular momentum vector in the inertial frame and the kinetic energy are constant. The simulator computes both at every step. The largest relative deviation from the initial value is called the drift.
[cons.2 | normal | -]
For our tumbling satellite we measure the drift of the momentum in five minutes. With a step of two seconds it is twenty-one parts per million. With one second it is one point three, and with half a second it is zero point zero eight. The drift decreases at least with the order of the method, as it should.
[cons.3 | normal | -]
Now we introduce a small model error. A constant torque of one micronewton metre is active, although the test assumes a free motion. The drift is about seventy parts per million for all three steps. A smaller step doesn't help, so the integration can't be the cause.
[cons.4 | normal | -]
This behaviour separates two classes of errors. A drift that decreases with the step comes from the integration. A drift that doesn't decrease comes from the model. Typical causes are a wrong sign, an inertia tensor in the wrong frame, or a disturbance torque that is still active.
[cons.5 | normal | M&C §3.3.2, p. 83, Eqs. (3.77) and (3.79b)]
The two quantities detect different errors. The energy contains only the angular velocity, so an error in the attitude has no influence on it. The inertial momentum vector contains the attitude matrix as well. A simulator therefore has to monitor both.
[cons.6 | normal | -]
In operation the external torque isn't zero, and the momentum isn't constant. The test still works in an extended form. The change of the inertial momentum must be equal to the time integral of the external torque. This balance can run in every simulation, and it detects a wrong torque or a wrong frame immediately.
[cons.7 | key | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.77)]
In a free motion the inertial momentum vector and the energy are constant. A drift that doesn't decrease with the step size indicates an error in the model.

## grav | 7 · Gravity-gradient torque
[grav.1 | normal | M&C §3.3.6.1, pp. 103–104, Eqs. (3.150) and (3.153)]
We now add the first external torque. The gravitational acceleration decreases with the square of the distance from the centre of the Earth. The part of a satellite that is closer to the Earth is attracted more strongly than the part that is farther away.
[grav.2 | normal | -]
The differences are small. Two masses of two kilograms are placed three metres above and three metres below the centre of mass. At an altitude of five hundred and fifty kilometres their forces differ by only twenty-nine micronewtons. The force acts permanently, however, and always in the same direction relative to the Earth.
[grav.3 | normal | M&C §3.3.6.1, pp. 103–104, Eqs. (3.150)–(3.155)]
For the derivation, the acceleration is expanded to first order in the distance from the centre of mass. The constant term produces no torque about the centre of mass. The linear term is the gravity gradient. The sum over all mass elements contains the same integrals as the inertia tensor.
[grav.4 | normal | M&C §3.3.6.1, p. 104, Eq. (3.155)]
The result is a compact equation. The torque is three mu divided by R cubed, multiplied by the cross product of n and I n. Here mu is the gravitational parameter of the Earth, and R is the distance from its centre. The unit vector n points to the nadir and is given in body components.
[grav.5 | normal | M&C §3.3.6.1, p. 104]
Three properties follow directly. The torque decreases with the third power of the distance. It is perpendicular to the nadir vector, so it can't produce a rotation about the vertical. And it is zero if the nadir vector is parallel to a principal axis, because I n is then parallel to n.
[grav.6 | normal | M&C §3.3.8, p. 114, Eqs. (3.180) and (3.181)]
In a circular orbit the factor three mu divided by R cubed is equal to three times the square of the mean motion. At an altitude of five hundred and fifty kilometres it has the value three point six times ten to the minus six per second squared. The torque is this factor times differences of the moments of inertia.
[grav.7 | normal | -]
We compute it for our satellite with a deviation of ten degrees in pitch from the nadir direction. The torque is seven point four micronewton metres. The maximum value of twenty-two micronewton metres occurs at a deviation of forty-five degrees. A reaction wheel for this class of satellite can compensate these values easily.
[grav.8 | normal | -]
The accumulated momentum is more important than the torque. If the satellite holds the ten degrees relative to the nadir, the torque always has the same direction. The wheels then store zero point six four newton metre seconds per day. The desaturation with magnetic torquers has to remove this amount continuously.
[grav.9 | key | M&C §3.3.6.1, p. 104, Eq. (3.155)]
The gravity-gradient torque is three mu over R cubed, times n cross I n. It is perpendicular to the nadir vector and zero if a principal axis points to the nadir.

## lib | 8 · Motion in the gravity field
[lib.1 | normal | M&C §3.3.6.1, p. 105]
The attitude with zero torque can be stable or unstable. The torque tends to align the axis of the minimum moment of inertia with the nadir vector. If the minor axis points to the nadir, a small deviation produces a restoring torque. If the major axis points to the nadir, the torque increases the deviation.
[lib.2 | normal | -]
We simulate the pitch motion for three orbits with an initial deviation of ten degrees. With the minor axis along the vertical, the satellite oscillates between plus and minus ten degrees. If the moments of the roll axis and the nadir axis are exchanged, the satellite turns over within the first orbit.
[lib.3 | normal | M&C §3.3.8, p. 115, Eqs. (3.183) and (3.184)]
The oscillation is called libration. For small angles its frequency is the mean motion times the square root of three times the difference of the roll and the yaw moment, divided by the pitch moment. For our satellite the period is eighty-seven minutes. One orbit takes ninety-six minutes.
[lib.4 | normal | M&C §3.3.8, p. 115, Eq. (3.183)]
The two periods are close to each other, and this is a design problem. In a slightly eccentric orbit the angular velocity of the nadir direction varies once per orbit, and this variation excites the libration. The amplitude becomes large if the libration frequency is close to the mean motion.
[lib.5 | normal | M&C §3.3.8, p. 115, Eq. (3.183)]
With an eccentricity of only zero point zero zero one, the forced oscillation of our satellite has an amplitude of zero point five seven degrees. A design with a much smaller nadir moment has ten times less. The mass distribution should therefore keep the libration frequency away from the mean motion.
[lib.6 | normal | M&C §3.3.6.1, p. 105]
Passive stabilisation uses these properties. A boom with a tip mass increases the moments about roll and pitch, and the satellite follows the nadir direction without fuel and without a computer. The deployment time must be selected carefully, because the inverted attitude is stable as well. Dampers remove the remaining libration.
[lib.7 | normal | M&C §3.3.6.1, pp. 105–106; §3.3.8, pp. 114–118]
Rotation about the vertical isn't controlled, because the torque has no component in this direction. A momentum wheel along the pitch axis is one solution. Stability of all three axes also requires a certain order of the moments. In almost all designs the nadir moment is the smallest and the pitch moment is the largest.
[lib.8 | key | M&C §3.3.6.1, p. 105]
The gravity gradient aligns the axis of minimum inertia with the nadir. The satellite oscillates about this attitude with a period of the same order as the orbital period.

## recap | Summary
[recap.1 | normal | M&C §3.3.2, p. 84; Vallado §8.5, p. 529]
We summarise the results. The quaternion and the angular velocity form one state vector. The Runge-Kutta method evaluates the derivative and the torque four times in each step, and its global error is of fourth order.
[recap.2 | normal | Vallado §8.5.1, p. 536; Fehlberg 1969, p. 16]
The fastest motion determines the step size. Step doubling estimates the error, and conservation tests separate numerical errors from model errors. A step that is too large can cause divergence or an artificial damping.
[recap.3 | normal | M&C §3.3.6.1, pp. 104–105, Eq. (3.155)]
The gravity-gradient torque depends on the inertia tensor and on the direction of the nadir. It aligns the axis of minimum inertia with the vertical, and it adds momentum if another attitude is held.
[recap.4 | normal | -]
In the lesson you implement the state derivative, the propagation, the drift, the error estimate, the step for a given tolerance and the gravity-gradient torque. The two paper derivations concern the first component of this torque and the factor of one Runge-Kutta step.
[recap.5 | normal | -]
This completes the lectures of module two. In the project you combine the functions in a simulator for a tumbling satellite and verify it. Module three treats the orbit. It begins with the two-body problem, which gives the position vector that the gravity-gradient torque needs.
