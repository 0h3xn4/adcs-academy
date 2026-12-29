# m03.L1 The two-body problem

## open | Introduction
[open.1 | normal | Vallado §1.3, p. 20]
This lecture treats the motion of a satellite around the Earth under gravity alone, the two-body problem. It is the starting point for almost every analysis of an orbit. Its solution is exact, it contains only a few constants, and it is accurate enough for the first design of a mission.
[open.2 | normal | -]
The attitude control system depends on the orbit. The gravity-gradient torque, the magnetic field, the direction of the nadir and the eclipse are functions of the position. Payload operations and ground contacts need the position in advance, often for several days. All these functions require an orbit propagator.
[open.3 | normal | -]
Small errors have large effects in such a prediction. If the semi-major axis of a satellite at an altitude of five hundred and fifty kilometres is wrong by only ten metres, the predicted position is wrong by one point four kilometres after one day. The error grows with every revolution. This lecture explains the reason.
[open.4 | normal | Vallado §1.3.1, p. 23 | pause]
We assume that both bodies are spherically symmetric, that the satellite has a negligible mass, and that no other forces act. The flattening of the Earth, the atmosphere, the Moon and the Sun are not covered here. They are treated as perturbations in module four.
[open.5 | normal | - | pause]
The lecture has seven sections. We derive the equation of motion and three constants of the motion, which are the angular momentum, the energy and the eccentricity vector. Then we classify the types of orbits and derive the orbital period. The last section uses the constants to verify a numerical propagator.
[open.6 | key | -]
After this lecture you can write the equation of motion in the form for a simulator, compute the size and the shape of an orbit from one position and one velocity, estimate speeds and periods, and verify a numerical propagation without a reference solution.

## eom | 1 · Equation of motion
[eom.1 | normal | Vallado §1.3, pp. 21–22, Fig. 1-12]
We begin with two bodies in an inertial frame. The vector r points from the centre of the Earth to the satellite. The frame may move with the Earth, but its axes must not rotate. In the lectures of this course such a frame is called E C I, the Earth-centred inertial frame.
[eom.2 | normal | Vallado §1.3, pp. 21–23, Eqs. (1-12) and (1-13)]
Newton's law of gravitation gives the force on each body. The forces have the same magnitude and opposite directions. We divide each force by the mass of its body, and we subtract the two accelerations. The result is the acceleration of the satellite relative to the Earth.
[eom.3 | normal | Vallado §1.3, p. 23, Eqs. (1-13) and (1-14)]
This relative acceleration contains the gravitational constant times the sum of both masses. The mass of the satellite is smaller than the mass of the Earth by about twenty orders of magnitude, so it is neglected. The product of the gravitational constant and the mass of the Earth is the gravitational parameter mu.
[eom.4 | normal | Vallado §1.3, p. 23, Eq. (1-14)]
The equation of motion has a compact form. The second derivative of r is equal to minus mu, divided by r cubed, times the vector r. The magnitude of the acceleration is mu over r squared. One power of r in the denominator normalises the vector.
[eom.5 | normal | Vallado §8.4, p. 526]
For a simulator, we write the three equations of second order as six equations of first order. The state contains the position and the velocity. The derivative of the position is the velocity, and the derivative of the velocity is the gravitational acceleration. This is the same interface as in the attitude simulator of module two.
[eom.6 | normal | -]
At an altitude of five hundred and fifty kilometres, the acceleration is eight point three metres per second squared, about eighty-five percent of the value on the ground. A satellite is therefore not outside the gravity field. Its speed is high enough that the curvature of its path follows the curvature of the Earth.
[eom.7 | normal | Vallado §8.4, p. 525, Eq. (8-3)]
The largest force that we neglect in this orbit comes from the flattening of the Earth. Its acceleration is about eleven millimetres per second squared, or zero point one four percent of the main term. In a precise propagator all additional accelerations are added to the right side of the same equation.
[eom.8 | key | Vallado §1.3, p. 23, Eq. (1-14)]
The two-body equation states that the acceleration is minus mu over r cubed times r. It is valid in an inertial frame, for a satellite of negligible mass and a spherically symmetric Earth.

## mom | 2 · Angular momentum
[mom.1 | normal | Vallado §1.3.2, pp. 23–24]
The equation of motion is nonlinear, but it has constants that can be derived without solving it. The first one follows from the direction of the force. We form the cross product of the position vector with the equation of motion.
[mom.2 | normal | Vallado §1.3.2, p. 24, Eq. (1-15)]
The right side is zero, because the acceleration is parallel to r. The left side is the time derivative of r cross v, because v cross v is zero. The vector h, defined as r cross v, is therefore constant. It is called the specific angular momentum, which means angular momentum per unit of mass.
[mom.3 | normal | Vallado §1.3.2, p. 24, Eq. (1-15)]
The constant direction of h has a geometric consequence. Position and velocity are always perpendicular to h, so the satellite stays in one plane through the centre of the Earth. This is the orbital plane. Its orientation in space is defined completely by the direction of h.
[mom.4 | normal | Vallado §1.3.2, p. 24, Eqs. (1-16) and (1-17)]
The magnitude of h connects distance and speed. It is equal to r times v times the cosine of the flight-path angle, which is measured from the local horizontal to the velocity. At the lowest and at the highest point this angle is zero, and h is simply the product of r and v.
[mom.5 | normal | -]
As an example we use a geostationary transfer orbit. It begins at an altitude of three hundred kilometres with a speed of ten point one five kilometres per second. The highest point is at thirty-five thousand seven hundred and eighty-six kilometres. The constant h gives the speed at this point directly, one point six one kilometres per second.
[mom.6 | normal | Vallado §1.3.5, pp. 29–30]
The angular momentum also contains Kepler's second law. The line from the Earth to the satellite sweeps an area, and the area per unit of time is one half of h. It is constant. The satellite is therefore fast near the Earth and slow far away, which determines the visibility from a ground station.
[mom.7 | normal | -]
In our transfer orbit the satellite spends sixty-nine percent of the time above twenty thousand kilometres. The passage through the lowest part takes only a few minutes. For a power or thermal analysis, and for the planning of manoeuvres, this distribution of time is as important as the geometry.
[mom.8 | key | Vallado §1.3.2, p. 24, Eq. (1-15)]
The specific angular momentum r cross v is constant for every central force. Its direction defines the orbital plane, and its magnitude is twice the area that is swept per unit of time.

## ene | 3 · Specific energy
[ene.1 | normal | Vallado §1.3.3, pp. 25–26]
The second constant is the energy. We multiply the equation of motion with the velocity, this time with the dot product. The first term is the derivative of v squared over two. The second term is the derivative of minus mu over r. The sum of both derivatives is zero.
[ene.2 | normal | Vallado §1.3.3, p. 26, Eq. (1-20)]
The specific mechanical energy epsilon is therefore constant. It is the kinetic energy, v squared over two, minus mu over r. The unit is joule per kilogram, or metres squared per second squared. Vallado uses the letter xi for the same quantity.
[ene.3 | normal | Vallado §1.3.3, p. 26, Eq. (1-20)]
The zero of the potential energy is a convention. In astrodynamics it is placed at an infinite distance. The energy of a satellite in a closed orbit is therefore negative. The negative value states how much energy is missing for an escape from the Earth.
[ene.4 | normal | Vallado §1.3.3, p. 27, Eq. (1-21)]
The energy determines the size of the orbit. If we insert the lowest point of the orbit and the expression for h, the eccentricity cancels. The result is minus mu divided by two a, where a is the semi-major axis, half of the longest diameter of the ellipse.
[ene.5 | normal | -]
We verify this with the transfer orbit. At the lowest point the kinetic energy is fifty-one point five and the potential energy is minus fifty-nine point seven megajoules per kilogram. At the highest point the values are one point three and minus nine point five. The sum is minus eight point two in both cases.
[ene.6 | normal | -]
This relation is used in every orbit determination and after every launch. One position and one velocity give the energy, and the energy gives the semi-major axis. A navigation receiver delivers both vectors, so a single measurement is sufficient for a first estimate of the orbit.
[ene.7 | normal | Vallado §1.3.3, p. 27, Eqs. (1-21) and (1-22)]
The two expressions for the energy can be combined. The result is the vis-viva equation, which gives the speed at any distance for a known semi-major axis. It is the most frequently used formula in the design of manoeuvres. You derive it as the first exercise of the lesson.
[ene.8 | normal | -]
The same relation gives the sensitivity of a launch. If the speed at the injection into our transfer orbit is too high by one metre per second, the semi-major axis increases by thirty kilometres, and the highest point by sixty-one kilometres. An error of less than ten kilometres at the highest point requires the injection speed with an accuracy of two parts in one hundred thousand.
[ene.9 | key | Vallado §1.3.3, pp. 26–27, Eqs. (1-20) and (1-21)]
The specific energy is v squared over two minus mu over r. It is constant and equal to minus mu over two a, so it determines the semi-major axis alone.

## ecc | 4 · Eccentricity vector and orbit equation
[ecc.1 | normal | Vallado §1.3.4, pp. 27–28, Eq. (1-23)]
The third constant determines the shape of the orbit and its orientation in the plane. We form the cross product of the velocity with h, divide it by mu, and subtract the unit vector in the direction of r. The result is the eccentricity vector e.
[ecc.2 | normal | Vallado §2.4.1, p. 98]
This vector lies in the orbital plane, it is constant, and it points to the periapsis, the point of the smallest distance. Its magnitude is the eccentricity of the orbit. That the vector is constant is a special property of the inverse square law, and you can prove it with the equation of motion and the constant h.
[ecc.3 | normal | Vallado §1.3.4, p. 28]
The eccentricity vector leads directly to the shape of the orbit. We form the dot product of e with the position vector r. The angle between both vectors is called the true anomaly nu. The left side of the equation is e times r times the cosine of nu.
[ecc.4 | normal | Vallado §1.3.4, pp. 28–29, Eq. (1-24)]
On the right side, r dotted with v cross h is equal to h squared, because the factors of a triple product can be exchanged cyclically. The second term gives minus r. We solve for r, and we obtain the orbit equation. The distance is p divided by one plus e times the cosine of nu.
[ecc.5 | normal | Vallado §1.3.4, p. 29, Eq. (1-24); §1.2.1, p. 13]
The parameter p is h squared divided by mu. It is the distance at a true anomaly of ninety degrees. The equation describes a conic section with the centre of the Earth in one focus. This is Kepler's first law, extended to orbits that aren't closed.
[ecc.6 | normal | Vallado §2.4, p. 97, Eq. (2-75)]
The limits of the distance follow from the orbit equation. The smallest distance is a times one minus e, and the largest distance is a times one plus e. They are measured from the centre of the Earth. The altitude is smaller by the radius of the Earth, and the confusion of both is a frequent error.
[ecc.7 | normal | -]
For the transfer orbit, one position and one velocity give a semi-major axis of twenty-four thousand four hundred and twenty-one kilometres and an eccentricity of zero point seven two seven. The parameter p is eleven thousand five hundred and thirty kilometres. The plot shows this orbit to scale, with the Earth in the focus.
[ecc.8 | normal | Vallado §1.3.3, p. 26, Eq. (1-20); §9.6.1, p. 660]
The constant direction of e means that the ellipse doesn't rotate in its plane. This is true only for the ideal model. The flattening of the Earth rotates the line between the lowest and the highest point. In a simulation the direction of e is therefore a sensitive indicator for perturbations.
[ecc.9 | key | Vallado §1.3.4, p. 29, Eq. (1-24); §2.4.1, p. 98]
The eccentricity vector points to the periapsis, and its magnitude is the eccentricity. The orbit is a conic section, and its distance is p over one plus e cosine nu.

## typ | 5 · Types of orbits
[typ.1 | normal | Vallado §1.3, p. 20, Table 1-1; §1.3.6, p. 33]
The eccentricity and the sign of the energy classify all solutions. For e equal to zero the orbit is a circle, and for e between zero and one it is an ellipse. Both have negative energy. The parabola has e equal to one and energy zero, and the hyperbola has e larger than one and positive energy.
[typ.2 | normal | Vallado §1.2.1, p. 13; §1.3, p. 20, Table 1-1]
The semi-major axis follows the same pattern. It is positive for the ellipse, infinite for the parabola, and negative for the hyperbola. A program that uses the semi-major axis must handle these cases. The angular momentum and the eccentricity vector are defined for all of them, so they are the better choice inside a general routine.
[typ.3 | normal | Vallado §1.3.6, p. 33, Eq. (1-33)]
Two speeds are important as reference values. In a circular orbit the distance is equal to the semi-major axis, and the speed is the square root of mu over r. At an altitude of five hundred and fifty kilometres it is seven point five nine kilometres per second.
[typ.4 | normal | Vallado §1.3.6, p. 33, Eq. (1-34)]
The escape speed is obtained by setting the energy to zero. It is the square root of two mu over r, larger than the circular speed by the square root of two. At three hundred kilometres it is ten point nine three kilometres per second. The escape speed doesn't depend on the direction of the velocity.
[typ.5 | normal | -]
The plot shows both speeds as functions of the altitude. The injection into the geostationary transfer orbit lies between the two curves, at ten point one five kilometres per second. Only seven hundred and seventy-four metres per second are missing for an escape. All closed orbits that start horizontally from this altitude lie in the interval between the curves.
[typ.6 | normal | Vallado §9.10, p. 726, Table 9-4]
Real orbits are never exactly circular. The catalogue values in Vallado give an eccentricity of zero point zero zero one for the Space Station and of zero point zero zero zero two for Landsat seven. In such cases the direction of the periapsis is poorly defined, and it is sensitive to small errors. The next lecture treats this problem.
[typ.7 | key | Vallado §1.3, p. 20, Table 1-1; §1.3.6, p. 33]
Negative energy means a closed orbit, zero energy is the limit, and positive energy means an escape. The circular speed is the square root of mu over r, and the escape speed is larger by the square root of two.

## per | 6 · Orbital period
[per.1 | normal | Vallado §1.3.5, p. 30]
The period follows from Kepler's second law. The area per unit of time is h over two. In one revolution the satellite sweeps the complete area of the ellipse, pi times a times b, where b is the semi-minor axis. The period is the area divided by the constant rate.
[per.2 | normal | Vallado §1.3.5, p. 30, Eq. (1-26)]
We replace b and h by a and e, and the eccentricity cancels. The period is two pi times the square root of a cubed over mu. This is Kepler's third law. Two orbits with the same semi-major axis have the same period, even if their shapes are very different.
[per.3 | normal | Vallado §1.3.5, p. 31, Eq. (1-27)]
The mean angular rate is called the mean motion n. It is two pi divided by the period, or the square root of mu over a cubed. We used it in module two for the gravity-gradient torque. In a circular orbit it is the actual angular rate, and in an ellipse it is the average.
[per.4 | normal | Vallado §1.3.5, pp. 30–31, Example 1-1]
The table shows three values. At five hundred and fifty kilometres the period is ninety-five point six minutes, which gives fifteen revolutions per day. The transfer orbit needs ten point six hours. For a period of one sidereal day, the semi-major axis is forty-two thousand one hundred and sixty-four kilometres, the geosynchronous orbit.
[per.5 | normal | -]
The third law explains the example from the introduction. A relative error of the semi-major axis produces a relative error of the period that is one and a half times larger. For ten metres at our altitude the period changes by twelve milliseconds. This seems negligible for one revolution.
[per.6 | normal | -]
The error accumulates, because every revolution begins too late or too early. In twelve milliseconds the satellite moves ninety-four metres. After fifteen revolutions the position error along the orbit is one point four kilometres, while the errors in altitude and across the orbit remain at the level of metres.
[per.7 | normal | -]
This has consequences for operations. The prediction of a ground contact is mainly a problem of time, and the quality of the semi-major axis decides how often the orbit has to be determined again. For a constellation the same effect is useful. A small change of altitude shifts a satellite relative to the others without a large manoeuvre.
[per.8 | key | Vallado §1.3.5, p. 30, Eq. (1-26)]
The period depends only on the semi-major axis. A constant error of the semi-major axis produces a position error along the orbit that grows linearly with time.

## num | 7 · Verification of a propagator
[num.1 | normal | Vallado §8.2, p. 520]
The two-body problem has an analytical solution, but a simulator integrates the equations numerically, because perturbations are added later. The integration has truncation and rounding errors that accumulate with time. The three constants of the motion show these errors without a reference solution.
[num.2 | normal | -]
We integrate the transfer orbit for two revolutions with the Runge-Kutta method and a fixed step. With a step of one minute, the relative error of the energy is about two parts per million, and the position error is one point nine kilometres. With ten seconds the position error is only one metre.
[num.3 | normal | -]
The plot of the energy error against time shows where the error arises. It is constant for most of the orbit, and it changes only near the lowest point, where the acceleration varies quickly. A fixed step is therefore inefficient for an eccentric orbit. An integrator with step control reduces the step in this region only.
[num.4 | normal | -]
The constants also detect implementation errors, but not all constants detect the same errors. Suppose that the exponent in the acceleration is wrong. The force still points to the centre of the Earth, so h remains constant, and the test of the angular momentum passes. The energy and the eccentricity vector are not constant and reveal the error.
[num.5 | normal | -]
In an example with the exponent three point zero one instead of three, the angular momentum is constant to eleven digits, while the energy varies by several percent. A complete test therefore uses all three constants. This is a general rule for verification. A test that can't fail for a certain error gives no evidence about it.
[num.6 | normal | -]
A wrong value of mu is an error that none of the constants detects, if the test uses the same wrong value. A difference of only one part per million produces a position error of about three hundred and thirty metres per day. The constants have to be compared with an independent source, and they must be defined in one place.
[num.7 | normal | -]
Units are the third source of errors. The gravitational parameter is published in kilometres and in metres, and the values differ by a factor of ten to the ninth. In this course all functions use S I units. The conversion takes place at the interfaces, where data are read or displayed.
[num.8 | normal | Vallado §8.4, p. 525, Eq. (8-3)]
When perturbations are added, the energy of the two-body problem is no longer constant, and the simple test isn't valid. The order of the work is therefore important. The integrator is verified with pure two-body motion first. Then the perturbations are added one after another, and each receives its own test.
[num.9 | key | Vallado §8.2, p. 520]
The drift of energy, angular momentum and eccentricity vector measures the numerical error. Every propagation result should be reported with the integrator, the step or tolerance, and this drift.

## recap | Summary
[recap.1 | normal | Vallado §1.3, p. 23, Eq. (1-14); §1.3.2, p. 24, Eq. (1-15)]
We summarise the results. The two-body equation contains one parameter, mu. The angular momentum r cross v is constant, and it defines the orbital plane. The specific energy is constant as well, and it determines the semi-major axis, the period and the type of the orbit.
[recap.2 | normal | Vallado §1.3.4, p. 29, Eq. (1-24); §1.3.5, p. 30, Eq. (1-26)]
The eccentricity vector defines the shape and the direction of the periapsis. The distance follows from the orbit equation. The period depends only on the semi-major axis, and an error of the semi-major axis becomes a growing error along the orbit.
[recap.3 | normal | -]
In the lesson you implement the equation of motion, the three constants, the semi-major axis, the period, the speed at a given distance and the orbit equation. The two paper derivations are the vis-viva equation and the relation between eccentricity, energy and angular momentum.
[recap.4 | normal | Vallado §2.4.1, p. 95]
Position and velocity describe the orbit completely, but their six numbers are difficult to interpret. The next lecture converts them into the classical orbital elements, which describe size, shape and orientation directly.
