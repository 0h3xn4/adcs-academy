# m04.L1 Cowell's method and the J2 acceleration

## open | Introduction
[open.1 | normal | Vallado §8.2, p. 519]
Module three treated the two-body problem, in which the orbit never changes. Module four treats real orbits. They change continuously, because the Earth isn't a sphere, and because there are other forces besides its attraction. This lecture introduces the numerical propagation of a perturbed orbit and the largest perturbation, the flattening of the Earth.
[open.2 | normal | -]
The previous lecture on propagation ended with a result. A satellite at five hundred and fifty kilometres is more than six hundred kilometres away from the two-body prediction after one day. Without a model for the flattening, neither the pointing of an antenna nor the planning of an image is possible.
[open.3 | normal | -]
A numerical propagator is also a tool for verification. Analytical models of the later lectures are compared with it, and the simulation of the attitude control receives its environment from it. Its own errors must therefore be known and smaller than the effects that are studied.
[open.4 | normal | - | pause]
The model contains the point mass and the second zonal harmonic, called J two. The rotation axis of the Earth is fixed in space, and other forces are neglected in this lecture. Drag follows in the third lecture of the module. The components of the acceleration aren't shown, because their derivation is your task.
[open.5 | normal | - | pause]
The lecture has eight sections. We compare the perturbations by size, and we formulate the equation of motion after Cowell. Two sections treat its numerical integration and the control of the error. Then we develop the gravitational potential and the J two term. The last two sections treat the reference frame and the quantities that are conserved.
[open.6 | key | -]
After this lecture you can name the dominant perturbations for a given orbit, write the equation of motion with perturbations, select and control a numerical integrator, derive the J two acceleration from its potential, and verify a propagator without a reference solution.

## pert | 1 · Orbit perturbations
[pert.1 | normal | Vallado §8.2, p. 519]
A perturbation is a deviation from the ideal two-body motion. Its sources are the shape of the Earth, the atmosphere, the attraction of the Sun and the Moon, the pressure of the sunlight, and the thrust of the satellite itself. Tides and relativistic effects are smaller and matter only for precise orbit determination.
[pert.2 | normal | Vallado §8.6.1, p. 547; §8.6.2, p. 567, Table 8-4]
The chart compares the accelerations at five hundred and fifty kilometres with the central attraction. The flattening reaches almost three parts in a thousand. The next terms of the gravity field are about one part in one hundred thousand. For the atmosphere we use a mean density and a ratio of area to mass of one hundredth of a square metre per kilogram.
[pert.3 | normal | -]
Drag is then about two parts in one hundred million. The attraction of the Sun is about three times larger than drag, and the attraction of the Moon about six times. The solar pressure is smaller. The flattening is more than one hundred times larger than all the others. A propagator for this orbit begins with the point mass and J two.
[pert.4 | normal | Vallado §8.6.2, p. 551]
The order depends on the altitude. In a low orbit drag is the second most important effect, because it accumulates, and shortly before re-entry it can be larger than the flattening. In high orbits the atmosphere is negligible. In the geostationary orbit the attraction of the Moon is already about as large as the flattening, and still farther out the Moon and the Sun dominate.
[pert.5 | normal | -]
The size alone doesn't decide. The effect of a small acceleration depends on its direction and on its variation along the orbit. Drag always acts against the motion, so its effect accumulates. A periodic acceleration can cancel over one revolution. Drag therefore decides the lifetime of the orbit, although it is the smaller force.
[pert.6 | normal | Vallado §8.2, pp. 519–520]
There are two groups of methods. Analytical methods give formulas for the change of the orbital elements. They are fast and show the structure of the effect. Numerical methods integrate the equation of motion. They are general and accurate, but each result is valid only for one set of initial conditions and parameters.
[pert.7 | key | Vallado §8.2, p. 519; §8.6.2, p. 551]
In a low orbit the flattening of the Earth is the largest perturbation. Drag is much smaller, but its effect accumulates.

## cow | 2 · Cowell's formulation
[cow.1 | normal | Vallado §8.4, p. 525, Eq. (8-3)]
The numerical approach is direct. The perturbing accelerations are added to the acceleration of the two-body problem. The equation is written in an inertial frame with Cartesian coordinates. This is called Cowell's formulation. Each perturbation is one additional term, so a model can be extended step by step.
[cow.2 | normal | Vallado §8.4, p. 526]
Standard integrators need a system of first order. We combine position and velocity into a state vector with six components. The derivative of the position is the velocity, and the derivative of the velocity is the sum of all accelerations. This is the same state-space form as in the simulation of the attitude in module two.
[cow.3 | normal | -]
The software follows this structure. One function computes the derivative of the state. It calls one function for each force. Every force model has the same interface, position and velocity as input and an acceleration as output, and can be tested separately. A configuration decides which models are active.
[cow.4 | normal | Vallado §8.6.1, p. 549]
The frames need attention. The integration is done in the inertial frame. A detailed gravity model needs the position in the Earth-fixed frame, and its acceleration must be transformed back. For the J two term alone this transformation isn't necessary. Section seven gives the reason.
[cow.5 | normal | Vallado §8.1, p. 518; §8.3, p. 523]
The formulation isn't the only one. Encke's method integrates only the deviation from a two-body orbit. Other methods integrate the orbital elements, which change slowly. Both allow longer steps. With modern computers this benefit has become less important, and Cowell's formulation is the usual choice.
[cow.6 | normal | -]
The price is the number of evaluations. The state changes completely within one revolution, so many steps per revolution are needed, even if the perturbation is small. For one satellite over one day this takes less than a second. For the analysis of a large constellation over years it becomes relevant.
[cow.7 | key | Vallado §8.4, p. 525, Eq. (8-3)]
The formulation of Cowell integrates position and velocity in an inertial frame. Perturbations are added as separate accelerations.

## num | 3 · Numerical integration
[num.1 | normal | Vallado §8.5, pp. 528–529, Eq. (8-6)]
An integrator advances the state from one time to the next with a step h. The classical Runge-Kutta method evaluates the derivative four times per step and combines the values in a weighted mean. It agrees with the Taylor series of the solution up to the fourth order in h.
[num.2 | normal | Vallado §8.2, p. 520]
Two kinds of error occur. The truncation error results from the terms of the series that are left out. It decreases when the step becomes smaller. The rounding error results from the finite number of digits. It increases with the number of steps. A very small step is therefore not only slow, it can also be less accurate.
[num.3 | normal | -]
We integrate the orbit at five hundred and fifty kilometres over one day with fixed steps. With two minutes the error is fifty-five kilometres. With one minute it is one point eight kilometres, and with thirty seconds sixty-six metres. A step of half the size reduces the error by a factor of almost thirty.
[num.4 | normal | Vallado §8.5, p. 536]
As a rule of thumb one hundred steps per revolution are satisfactory for standard applications. In our orbit this is about one minute. The result shows the meaning of the word satisfactory. After one day the error is almost two kilometres. The requirement of the application has to decide, not the rule.
[num.5 | normal | Vallado §8.2, p. 520]
The error isn't distributed equally. A small error in the energy changes the orbital period, and the difference in time accumulates along the track. The radial and the cross-track errors remain small. This is the same behaviour that module three showed for an error in the initial state.
[num.6 | normal | Vallado §8.5, pp. 527 and 536]
Eccentric orbits are a special problem for a fixed step. In the communication orbit with an eccentricity of zero point seven two the acceleration at the perigee is thirty-eight times larger than at the apogee. A step that is suitable for the apogee is too large for the perigee, and the reverse is a waste of time.
[num.7 | key | Vallado §8.5, pp. 527–529]
A smaller step reduces the truncation error until rounding dominates. A fixed step is suitable for almost circular orbits only.

## tol | 4 · Error control
[tol.1 | normal | Vallado §8.5, p. 530]
Modern integrators select the step themselves. They compute each step with two formulas of different order that use the same evaluations. The difference of the two results is an estimate of the local error. If it is larger than the tolerance, the step is repeated with a smaller size. If it is much smaller, the next step becomes larger.
[tol.2 | normal | -]
The plot shows the result for the communication orbit with a method of eighth order. Near the perigee the step is about three minutes, and near the apogee it is more than one hour. The complete revolution of twelve hours needs only forty-five steps. No setting is made for this orbit, the control does it.
[tol.3 | normal | SciPy 1.18 documentation, solve_ivp]
In the function solve I V P of the SciPy library the limit for each component of the state is the absolute tolerance plus the relative tolerance times the magnitude of the component. The state has mixed units. A position is of the order of seven million metres, a velocity of the order of seven thousand metres per second.
[tol.4 | normal | SciPy 1.18 documentation, solve_ivp]
The default relative tolerance is one part in a thousand. For a position this permits a local error of almost seven kilometres in each step. The default values are made for general problems, not for orbits.
[tol.5 | normal | -]
The consequence is drastic. With the default settings the propagated altitude of our satellite falls below the surface of the Earth after one hundred and forty-two minutes. No warning appears, because the integrator has met the tolerance that was requested.
[tol.6 | normal | Vallado §8.2, p. 520]
The tolerance limits the error of one step, not the error of the result. The errors of thousands of steps add up. From the tolerance alone the final error can't be concluded. It has to be determined by a separate test. In the lesson you select the tolerances and show that they are sufficient.
[tol.7 | normal | -]
Flight software often uses a fixed step in spite of this. The reason is the constant execution time, which simplifies the verification of the real-time behaviour. The orbits are usually almost circular, and new orbit data limit the length of the propagation. On the ground a variable step is the better choice.
[tol.8 | key | Vallado §8.5, p. 530; SciPy 1.18 documentation, solve_ivp]
A variable step is controlled by an estimate of the local error. Default tolerances aren't suitable for orbits, and the final error needs its own test.

## pot | 5 · Gravitational potential
[pot.1 | normal | Vallado §8.2, p. 522]
Gravity can be described by one scalar function instead of three components. The gravitational potential U assigns a number to each point in space. The acceleration is the gradient of U. The gradient is the vector of the three partial derivatives, and it points in the direction of the steepest increase.
[pot.2 | normal | Vallado §8.2, pp. 522–523]
For a point mass the potential is mu divided by r. The derivative with respect to a coordinate gives minus mu over r cubed times this coordinate. This is the acceleration of the two-body problem. The surfaces of constant potential are spheres, and the acceleration is perpendicular to them.
[pot.3 | normal | Vallado §8.2, p. 522]
Two sign conventions exist. In physics the potential is often defined with a negative sign, and the acceleration is the negative gradient. This lecture uses the convention of geodesy, as Vallado does. The potential is positive, and the acceleration is the positive gradient. The acceleration is the same in both cases, but a mixture of formulas gives a wrong sign.
[pot.4 | normal | Vallado §8.6.1, p. 538]
The potential has two advantages. The contributions of all mass elements of a body can be added as numbers, without components. And a scalar function shows its symmetries directly. If the potential doesn't depend on a coordinate, there is no acceleration in this direction.
[pot.5 | normal | -]
The potential also gives a test for software. The gradient can be computed numerically with small differences and compared with the analytical formula. The test finds an error in any of the three components, and it needs no reference data. We use a step of a few metres, because the potential of the Earth is a large number.
[pot.6 | key | Vallado §8.2, pp. 522–523]
The acceleration is the gradient of the potential. For the point mass the potential is mu over r.

## jtwo | 6 · The J2 term
[jtwo.1 | normal | Vallado §3.2.2, pp. 134–135; §8.6.1, p. 547]
The equatorial radius of the Earth is twenty-one kilometres larger than the polar radius. The additional mass at the equator is called the equatorial bulge. Its effect on the potential is described by the first term of a series beyond the point mass.
[jtwo.2 | normal | Vallado §8.6.1, p. 545, Eq. (8-21)]
The term consists of four factors. The first is the potential of the point mass. The second is the coefficient J two, a number that describes the size of the flattening. The third is the ratio of the equatorial radius to the distance, squared. The fourth is a function of the latitude.
[jtwo.3 | normal | Vallado §8.6.1, p. 547, Eq. (8-23)]
J two has the value one point zero eight three times ten to the minus three. It has no unit. It is determined from the observed motion of satellites. The coefficient and the radius belong together. A coefficient from one gravity model must not be combined with the radius of another one.
[jtwo.4 | normal | Vallado §8.6.1, p. 540]
The function of the latitude is the second Legendre polynomial. Its argument is the sine of the geocentric latitude, which is z divided by r. At the equator its value is minus one half, and at the poles it is one. It vanishes at a latitude of thirty-five degrees.
[jtwo.5 | normal | -]
The arrows show the gradient of this term at an altitude of five hundred and fifty kilometres. Above the equator it points towards the Earth, so the total attraction is stronger. Above the poles it points away from the Earth and is twice as large. In between it has a component towards the equatorial plane.
[jtwo.6 | normal | -]
This component is important for the orbit. The attraction no longer points to the centre of the Earth. The force has a torque about the centre, and the angular momentum of the orbit isn't constant any more. The orbital plane rotates slowly. The next lecture computes this rotation.
[jtwo.7 | normal | -]
Above the equator the additional acceleration at five hundred and fifty kilometres is one point four parts in a thousand of the central attraction. The ratio decreases with the square of the distance. In the geostationary orbit it is only thirty-seven parts in a million.
[jtwo.8 | normal | Vallado §8.6.1, pp. 545–547; constants table]
The complete series contains many more terms. Zonal terms depend only on the latitude, others also on the longitude. The next zonal coefficient, J three, is about four hundred times smaller than J two. Operational orbit determination uses fields with a degree of fifty and more.
[jtwo.9 | key | Vallado §8.6.1, p. 545, Eq. (8-21)]
The J two term describes the equatorial bulge. Its gradient points inwards above the equator and outwards above the poles, and in general not to the centre of the Earth.

## sym | 7 · Reference frame and symmetry
[sym.1 | normal | Vallado §8.6.1, p. 547]
The J two term depends on the distance and on the latitude. It doesn't depend on the longitude, because the field is symmetric about the rotation axis. The daily rotation of the Earth therefore doesn't change it. In the inertial frame the potential is constant in time.
[sym.2 | normal | -]
This gives the reason for the simplification in section two. The acceleration can be computed directly from the inertial position. Neither the sidereal time nor a rotation matrix is needed. The only condition is that the z axis of the frame agrees with the rotation axis of the Earth.
[sym.3 | normal | Vallado §3.7, pp. 206–207]
This condition is an approximation. The rotation axis moves with precession and nutation. In twenty twenty-seven it deviates from the z axis of the J two thousand frame by zero point one five degrees. If the J two model is used with a position in this frame, the bulge has a wrong orientation by this angle.
[sym.4 | normal | -]
How large is the error? We compare two propagations of our orbit over one day, with the correct and with the inclined axis. The positions differ by seven kilometres. For a study this is acceptable, for operational predictions it isn't. The course neglects this effect and states it as an assumption.
[sym.5 | normal | Vallado §8.6.1, pp. 548–549]
Terms that depend on the longitude are different. They describe for example the elliptical shape of the equator. They rotate with the Earth, so in the inertial frame their potential changes with time. For these terms the transformation into the Earth-fixed frame is unavoidable.
[sym.6 | key | Vallado §8.6.1, p. 547]
The J two field is symmetric about the rotation axis. It can be evaluated in an inertial frame whose z axis is the rotation axis.

## con | 8 · Conserved quantities and verification
[con.1 | normal | Vallado §8.2, pp. 521–522]
The two-body problem has several constants of the motion. With J two most of them are lost. The two-body energy, the direction of the angular momentum and the eccentricity vector all vary with time. For the test of a propagator we need quantities that remain constant with this perturbation.
[con.2 | normal | -]
The first is the total energy. It contains the kinetic energy, the potential of the point mass and the J two term. The J two term must have the correct sign. In the lesson you derive it in terms of position, and you show that the sum is constant.
[con.3 | normal | Vallado §8.6.1, p. 550, Eq. (8-25)]
The second is the z component of the angular momentum. The field has no component in the direction of the longitude, so there is no torque about the rotation axis. The two other components vary, because the orbital plane rotates.
[con.4 | normal | -]
The plot shows our orbit over four revolutions. The two-body energy oscillates by almost three parts in a thousand, twice in each revolution. The total energy is constant. In the numerical solution over one day its relative variation is about three parts in a trillion, which is the error of the integration.
[con.5 | normal | -]
The semi-major axis is computed from the two-body energy, so it oscillates as well, by nineteen kilometres in this orbit. This is not an error of the propagator. The osculating elements describe the ellipse that belongs to the present state, and this ellipse changes during the revolution.
[con.6 | normal | -]
A test with conserved quantities has a limit. A wrong value of J two in both the acceleration and the energy isn't detected, because the energy is then constant for the wrong field. The same is true for a wrong radius. Constants need a separate comparison with a published value.
[con.7 | normal | -]
The verification therefore has several parts. The acceleration is compared with a numerical gradient. The conserved quantities show errors of the integration. A comparison with an independent program detects wrong constants and wrong units. And a test without J two must reproduce the analytical solution of module three.
[con.8 | key | Vallado §8.2, pp. 521–522; §8.6.1, p. 550]
With J two the total energy and the z component of the angular momentum are constant. The two-body energy and the osculating semi-major axis oscillate.

## recap | Summary
[recap.1 | normal | Vallado §8.4, p. 525, Eq. (8-3); §8.6.2, p. 551]
The flattening of the Earth is the largest perturbation in a low orbit. Cowell's formulation adds it to the equation of motion and integrates the Cartesian state. The step is controlled by an estimate of the local error, and the tolerances have to be selected for the problem.
[recap.2 | normal | Vallado §8.6.1, p. 545, Eq. (8-21)]
The J two acceleration is the gradient of a potential that depends on the distance and the latitude. It is symmetric about the rotation axis. The total energy and the z component of the angular momentum are conserved, and they are the first test of a propagator.
[recap.3 | normal | -]
In the lesson you implement both accelerations, the energy, the derivative function and the propagator. You investigate the effect of the tolerances. On paper you derive the z component of the acceleration and the J two part of the energy.
[recap.4 | normal | -]
A numerical propagation shows what happens, but not why. The next lecture averages the effect of J two over one revolution. The result is a set of simple formulas for the rotation of the orbital plane, and with them the design of the sun-synchronous orbit.
