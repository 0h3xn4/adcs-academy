# m03.L3 Kepler's equation and propagation

## open | Introduction
[open.1 | normal | Vallado §2.2, p. 43; §2.3, p. 79]
This lecture connects the position in an orbit with time. The first part derives Kepler's equation and its numerical solution. The second part uses it to propagate a state vector, that is, to compute position and velocity at a later or earlier time from one known state.
[open.2 | normal | Vallado §2.3, p. 79]
This function is the core of mission analysis software. Ground contacts, eclipses, manoeuvre times and pointing commands all need the position at a given time. The analytical solution gives this position directly for any time, without computing the states in between. It therefore costs almost nothing.
[open.3 | normal | -]
A numerical integration of one day with a step of ten seconds needs more than thirty-four thousand evaluations of the acceleration. The analytical solution needs about five iterations of one scalar equation. This difference decides whether an analysis of thousands of orbits takes hours or seconds.
[open.4 | normal | - | pause]
We assume the two-body problem and a known initial state. The orbit may be an ellipse or a hyperbola. The parabola and the universal variables, which treat all conic sections in one formulation, are mentioned but not derived. Perturbations follow in module four.
[open.5 | normal | - | pause]
The lecture has eight sections. We describe the motion in an eccentric orbit, and we define the mean anomaly and the eccentric anomaly. Then we derive Kepler's equation and solve it numerically. The hyperbola follows. The last two sections treat the propagation of a state vector and its verification.
[open.6 | key | -]
After this lecture you can compute the time between two positions and the position at a given time, implement a solver that converges for all eccentricities, propagate a state with the Lagrange coefficients, and state the limits of the result.

## mot | 1 · Motion in an eccentric orbit
[mot.1 | normal | Vallado §1.3.2, p. 24, Eq. (1-18)]
The angular momentum is constant and equal to r squared times the rate of the true anomaly. The rate is therefore inversely proportional to the square of the distance. In a circular orbit it is constant. In an ellipse it is largest at the periapsis and smallest at the apoapsis.
[mot.2 | normal | -]
We use the communication orbit of the previous lecture again. The semi-major axis is twenty-six thousand five hundred and sixty kilometres, the eccentricity is zero point seven two, and the period is twelve hours. The true anomaly changes by four point four degrees per minute at the periapsis, and by only zero point one two at the apoapsis.
[mot.3 | normal | -]
The plot shows the true anomaly against the time since the periapsis. After one hour it is already one hundred and nineteen degrees. In the second hour it increases by twenty-four degrees, and in the third by thirteen. An assumption of constant rate would be wrong by up to ninety degrees.
[mot.4 | normal | -]
This behaviour is the purpose of the orbit. The satellite is above twenty thousand kilometres for seventy-three percent of the time. For the attitude control it has another consequence. A nadir-pointing satellite needs a pitch rate that varies by a factor of thirty-eight, and the guidance function has to compute it from the orbit.
[mot.5 | normal | Vallado §2.2, p. 43]
The function that we need is the true anomaly as a function of time. No closed formula exists. Kepler's second law gives the starting point for the solution. The area that is swept since the periapsis is proportional to the elapsed time, so the time problem becomes a problem of areas.
[mot.6 | key | Vallado §2.2, p. 43, Eq. (2-2)]
The true anomaly doesn't increase uniformly with time. The swept area does, and it connects time and position.

## mean | 2 · Mean anomaly
[mean.1 | normal | Vallado §2.2, pp. 45–46, Eqs. (2-5) and (2-6)]
We define an angle that increases uniformly. The mean anomaly M is the mean motion n multiplied by the time since the periapsis passage. The mean motion is the square root of mu over a cubed, as derived in the first lecture of this module.
[mean.2 | normal | Vallado §2.2, p. 46]
The mean anomaly corresponds to a uniform motion on a circle with the same period. It has no direct geometric meaning in the ellipse. It is a measure of time in the unit of an angle. One revolution corresponds to three hundred and sixty degrees, or two pi.
[mean.3 | normal | Vallado §2.2, p. 46]
All anomalies agree at two points. At the periapsis they are zero, and at the apoapsis they are one hundred and eighty degrees. Between these points they are different, but they are always in the same half of the orbit. This property is a useful test for an implementation.
[mean.4 | normal | -]
In our example the mean motion is thirty point one degrees per hour. After one hour the mean anomaly is thirty degrees, while the true anomaly is one hundred and nineteen. The difference is almost ninety degrees. For small eccentricities it is approximately two times e, in radians.
[mean.5 | normal | Vallado §2.4.2, p. 106]
Orbit data are often published with the mean anomaly instead of the true anomaly, for example in the two-line element sets. The reason is practical. The mean anomaly can be extrapolated in time by a multiplication. An interface has to state clearly which of the anomalies is transmitted.
[mean.6 | key | Vallado §2.2, pp. 45–46, Eqs. (2-5) and (2-6)]
The mean anomaly is the mean motion times the time since the periapsis. It increases uniformly and represents time, not a direction in space.

## ecc | 3 · Eccentric anomaly
[ecc.1 | normal | Vallado §2.2, p. 44, Fig. 2-2]
The connection between time and position needs an auxiliary angle. We draw a circle around the ellipse. It has the same centre, and its radius is the semi-major axis. This circle is called the auxiliary circle.
[ecc.2 | normal | Vallado §2.2, p. 44, Fig. 2-2]
The satellite is projected onto the circle, perpendicular to the major axis. The angle at the centre of the ellipse, from the periapsis to the projected point, is the eccentric anomaly E. The true anomaly is measured at the focus, where the Earth is. The two angles have different vertices.
[ecc.3 | normal | Vallado §2.2, pp. 44–48, Eqs. (2-8) and (2-11)]
The position in the orbital plane has a simple form with this angle. The first coordinate, measured from the focus, is a times cosine E minus e. The second coordinate is the coordinate of the circle multiplied by the ratio of the axes, the square root of one minus e squared.
[ecc.4 | normal | Vallado §2.2, p. 48, Eq. (2-11)]
The distance follows from both coordinates. It is a times one minus e times the cosine of E. In contrast to the orbit equation with the true anomaly, this formula has no denominator. It is well suited for computations, also for high eccentricities.
[ecc.5 | normal | Vallado §2.2, pp. 47–48]
Eccentric and true anomaly are connected by a half-angle formula, which you derive in the lesson. For the implementation, the sine and the cosine of the true anomaly are computed from the two coordinates, and a function with two arguments gives the angle in the correct quadrant.
[ecc.6 | normal | -]
In the example an eccentric anomaly of ninety degrees corresponds to the end of the minor axis. The distance is equal to a at this point. The true anomaly is one hundred and thirty-six degrees, and the satellite arrives there after one point six hours. The next section derives this time.
[ecc.7 | key | Vallado §2.2, pp. 44–48]
The eccentric anomaly is measured at the centre of the ellipse on the auxiliary circle. Position and distance are simple functions of it.

## kep | 4 · Kepler's equation
[kep.1 | normal | Vallado §2.2, pp. 43–45, Eqs. (2-2) and (2-3)]
We compute the area that the satellite has swept since the periapsis. The ellipse is a circle that is compressed in one direction by the factor b over a. We can therefore determine the area on the circle and multiply it by this factor.
[kep.2 | normal | Vallado §2.2, pp. 44–45]
On the circle, the sector between the periapsis and the projected point has the area one half a squared times E. This sector has its vertex at the centre of the ellipse. The area that we need has its vertex at the focus. The difference is a triangle between the centre, the focus and the projected point.
[kep.3 | normal | Vallado §2.2, pp. 44–45]
The base of the triangle is the distance between centre and focus, a times e. Its height is a times the sine of E. We subtract this triangle. The remaining area is one half a squared times E minus e sine E.
[kep.4 | normal | Vallado §2.2, p. 45, Eqs. (2-2) and (2-4)]
Now we use the second law. The ratio of the swept area to the total area is equal to the ratio of the elapsed time to the period. The factor b over a and the square of a cancel. The result is Kepler's equation. The mean anomaly is equal to E minus e times the sine of E.
[kep.5 | normal | Vallado §2.2.5, p. 63]
The equation can be used in two directions. If the position is given and the time is required, the formula is evaluated once. If the time is given and the position is required, the equation has to be solved for E. This is a transcendental equation without an exact algebraic solution.
[kep.6 | normal | -]
We continue the example. For an eccentric anomaly of ninety degrees the mean anomaly is one point five seven one minus zero point seven two, or zero point eight five one radians. Divided by the mean motion, this gives one point six two hours.
[kep.7 | normal | Vallado §2.2.5, p. 66]
The angle E stands outside and inside of the sine function, so it must be in radians. With degrees the result is eighty-nine point three degrees instead of forty-eight point seven. The error is large, but the value looks reasonable. Vallado names this as a common mistake.
[kep.8 | key | Vallado §2.2, pp. 45–46, Eqs. (2-4) and (2-6)]
Kepler's equation states that M is equal to E minus e sine E, with the angles in radians. From position to time it is a formula. From time to position it needs an iteration.

## newt | 5 · Numerical solution
[newt.1 | normal | Vallado §2.2.5, pp. 64–65, Eq. (2-51)]
The standard method for the solution is Newton's method. We write the equation as a function F of E that must be zero. The method replaces the function by its tangent at the current estimate. The zero of the tangent is the next estimate.
[newt.2 | normal | -]
For our orbit with a mean anomaly of sixty degrees, we begin with E equal to M. The first step goes to one hundred and sixteen degrees, the second to one hundred and two. After four steps the error is below ten to the minus eight radians. Close to the solution, the number of correct digits doubles in every step.
[newt.3 | normal | Vallado §2.2.5, p. 65; p. 74, Fig. 2-10]
The convergence isn't guaranteed. The derivative of the function is one minus e times the cosine of E. For small angles and an eccentricity close to one, the derivative is almost zero. The tangent is nearly horizontal, and its zero is far away from the solution.
[newt.4 | normal | -]
The plot shows the number of steps for the start value M, on a grid of half a degree. With an eccentricity of zero point five, five steps are sufficient everywhere. With zero point nine the maximum is eight. With zero point nine nine, eleven percent of all mean anomalies need more than ten steps, and a few of them need more than one hundred.
[newt.5 | normal | Vallado §2.2.5, p. 65 and pp. 74–77]
The solution is a better start value. The shape of the function shows on which side of the root the iteration approaches without overshoot. In the lesson you choose a start value that is safe for every mean anomaly and every eccentricity below one, and you justify it.
[newt.6 | normal | Vallado §2.2.5, p. 65; §2.2, p. 46, Eq. (2-7)]
Two details complete the solver. The mean anomaly is reduced to one revolution before the iteration, and the complete revolutions are added again afterwards. The iteration ends when the step is smaller than a tolerance. A step below ten to the minus eight is a usual criterion.
[newt.7 | normal | -]
In flight software an iteration without a limit isn't acceptable, because the execution time must have an upper bound. The solver therefore has a maximum number of steps. If it is reached, the function reports an error and doesn't return the last estimate. The caller decides about the reaction.
[newt.8 | normal | -]
The test covers a grid of the complete range. The eccentricity goes from zero to zero point nine nine, and the mean anomaly covers one revolution with a high density near zero. For each point the result is inserted into Kepler's equation. The residual must be close to the rounding error.
[newt.9 | key | Vallado §2.2.5, p. 65 and p. 74]
Newton's method solves Kepler's equation in a few steps if the start value is suitable. Small mean anomalies at high eccentricity are the critical region.

## hyp | 6 · Hyperbolic orbits
[hyp.1 | normal | Vallado §2.2.3, pp. 53–54]
Departure trajectories to the Moon or to the planets have positive energy. The semi-major axis is negative, and no auxiliary circle exists. Its role is taken by an equilateral hyperbola. The corresponding variable is the hyperbolic anomaly H. It is a measure of an area and not an angle.
[hyp.2 | normal | Vallado §2.2.3, p. 55, Eq. (2-33); p. 57, Eqs. (2-38) and (2-39)]
The equations have the same structure as before. Sine and cosine are replaced by the hyperbolic functions, and some plus and minus signs are exchanged. The mean anomaly is e times the hyperbolic sine of H, minus H. The distance is a times one minus e times the hyperbolic cosine of H.
[hyp.3 | normal | Vallado §2.2.3, p. 57, Eq. (2-39)]
The mean anomaly is again proportional to the time since the periapsis, and the mean motion uses the magnitude of a. There is no period, so the mean anomaly isn't reduced to an interval. It can have any real value, and negative values belong to the approach.
[hyp.4 | normal | -]
As an example a probe leaves a low orbit at two hundred kilometres with an excess speed of three kilometres per second. The eccentricity is one point one five. After one day the mean anomaly is five point eight five, the hyperbolic anomaly is two point seven one, and the distance is three hundred and thirty-eight thousand kilometres.
[hyp.5 | normal | Vallado §2.2.5, p. 71 and pp. 74–77]
The solver needs its own start value. The hyperbolic sine grows exponentially, so a start value that is too large causes many small steps, and a very large one causes an overflow of the number format. The choice of this start value is part of the lesson as well.
[hyp.6 | key | Vallado §2.2.3, p. 55, Eq. (2-33); p. 57, Eqs. (2-38) and (2-39)]
For the hyperbola, M is e times the hyperbolic sine of H minus H. The mean anomaly isn't periodic, and the solver needs a separate start value.

## prop | 7 · Propagation of a state vector
[prop.1 | normal | Vallado §2.3.1, pp. 80–81, Algorithm 7]
We now have all parts for the propagation of a state. The direct way converts the state into orbital elements, advances the mean anomaly, solves Kepler's equation and converts back. This works, but it inherits the singular cases of the elements, for example for a circular orbit.
[prop.2 | normal | Vallado §2.3.1, pp. 82–83, Eq. (2-58)]
A second way avoids the elements. The motion stays in one plane, and the initial position and velocity span this plane. Every later position is therefore a linear combination of the two initial vectors. The scalar factors are the Lagrange coefficients f and g. The velocity uses their derivatives.
[prop.3 | normal | Vallado §2.3.1, p. 84, Eq. (2-64)]
The coefficients can be written with the change of the true anomaly. They contain the distances at both times, the parameter p and the gravitational parameter. For a short time f is close to one, and g is close to the elapsed time, so the formula becomes a motion with constant velocity.
[prop.4 | normal | -]
The plot shows both coefficients for our orbit, starting at the periapsis. After ten minutes f is zero point eight four, and g is five hundred and sixty-nine seconds. After one hour f is negative, because the angle to the initial position is larger than ninety degrees. The coefficients are ordinary numbers without singularities.
[prop.5 | normal | Vallado §2.3.1, p. 85, Eq. (2-65)]
The same coefficients can be expressed with the change of the eccentric anomaly. This form needs the semi-major axis and the two distances, but no true anomaly. It is the better choice in a propagator, because the eccentric anomaly is the result of the solver. You derive f in the lesson.
[prop.6 | normal | Vallado §2.3.1, p. 81; pp. 83–85]
The complete algorithm has four steps. The state gives the semi-major axis, the eccentricity and the initial anomaly. The mean anomaly is advanced by the mean motion times the time interval. Kepler's equation gives the new anomaly. The coefficients then give position and velocity.
[prop.7 | normal | Vallado §2.2.4, p. 58]
The algorithm needs one case distinction, between ellipse and hyperbola. Close to the parabola both forms lose precision. The formulation with universal variables treats all conic sections with the same equations and avoids this problem. It is recommended for software that processes many satellites on all types of orbits, and it is an optional topic of this course.
[prop.8 | key | Vallado §2.3.1, pp. 82–84, Eqs. (2-58) and (2-63)]
Position and velocity at any time are linear combinations of the initial position and velocity. The Lagrange coefficients follow from Kepler's equation and need no orbital elements with angles.

## ver | 8 · Verification and limits
[ver.1 | normal | Vallado §2.3.1, pp. 83–84, Eq. (2-63)]
An analytical propagator contains programming errors like any other program. The first test is an identity. The product of f and the derivative of g, minus the product of the derivative of f and g, is equal to one. It detects an error in a single coefficient immediately.
[ver.2 | normal | -]
The second test uses the reversibility of the motion. A propagation by a time interval, followed by a propagation by the negative interval, returns to the initial state. The third test uses the constants of the motion. Energy, angular momentum and eccentricity vector must agree within rounding errors.
[ver.3 | normal | -]
All these tests can pass with a wrong time. If the mean motion contains an error, the satellite moves on the correct orbit, but too fast. Only a comparison with a numerical integration of the equation of motion detects this. The two methods have no code in common, so a common error is unlikely.
[ver.4 | normal | -]
We compare both methods for one day in our example orbit. With a fixed step of sixty seconds the integration differs by nine hundred and eighty metres. With ten seconds the difference is half a metre. It decreases with the step size, so it belongs to the integration and not to the propagator.
[ver.5 | normal | -]
The agreement confirms the solution of the two-body problem, not the position of a real satellite. We repeat the integration for a low Earth orbit and include the flattening of the Earth. The same initial state now leads to a different position. The deviation is forty-two kilometres after one revolution and more than six hundred kilometres after one day.
[ver.6 | normal | -]
The analytical solution is therefore used for design studies, for short predictions, for initial values and as a reference for tests. The on-board prediction for pointing usually needs at least the main effect of the flattening. The next module adds it to the same framework.
[ver.7 | key | Vallado §2.3.1, pp. 83–84, Eq. (2-63)]
The propagator is verified with the identity of the coefficients, with reversibility, with the constants of motion and with an independent integration. Its accuracy for a real satellite is limited by the missing perturbations.

## recap | Summary
[recap.1 | normal | Vallado §2.2, pp. 43–48]
We summarise the results. The mean anomaly represents time, the eccentric anomaly is the auxiliary angle, and the true anomaly is the direction to the satellite. Kepler's equation connects the first two.
[recap.2 | normal | Vallado §2.2.5, pp. 63–65; §2.3.1, pp. 82–84]
The equation is solved with Newton's method and a safe start value. The Lagrange coefficients then give the new state as a combination of the initial position and velocity. Hyperbolic orbits use the same structure with hyperbolic functions.
[recap.3 | normal | -]
In the lesson you implement both solvers, the conversions between the anomalies and the propagator, and you compare it with a numerical integration. The three paper derivations concern the half-angle formula, the Newton step and the coefficient f.
[recap.4 | normal | -]
All positions in this module were given in an inertial frame. A ground station, a map and a navigation receiver use a frame that rotates with the Earth. The next lecture treats reference frames and time systems.
