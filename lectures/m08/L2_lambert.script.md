# m08.L2 Lambert's problem

## open | Introduction
[open.1 | normal | Vallado §7.6, p. 467]
This lecture is about Lambert's problem. Two positions and the time of flight between them are given, and the orbit that connects them is unknown. The problem is named after Johann Heinrich Lambert, who formed the first solution in the eighteenth century. It is a basic tool of mission planning.
[open.2 | normal | Vallado §7.6, p. 467; Vallado §12.2.2, p. 948]
The solution is used for rendezvous and intercept, for transfers to other planets, and for the determination of an orbit from two measured positions. In all these cases, the time isn't a result of the calculation, as in the Hohmann transfer. It is given as a condition.
[open.3 | normal | -]
A Lambert solver is called very often. A planning tool evaluates many thousands of combinations of departure and arrival. Each call must return a correct result or a clear error message. The numerical properties of the solver are therefore as important as the equations, and both are part of this lecture.
[open.4 | normal | - | pause]
We assume that you know Kepler's equation and the conservation laws from module three, and the velocity changes from the last lecture. Three results are your own work. You derive the semi-major axis of the transfer with minimum energy, a series for a function that we need, and the step to the two velocities.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one states the problem, and section two describes the geometry of the transfer. Section three introduces the universal variable, and section four its numerical evaluation. Section five uses it to propagate an orbit in time. Section six solves Lambert's problem. Section seven is about porkchop plots, and section eight about verification.
[open.6 | key | -]
After this lecture you can propagate every type of orbit with one set of equations. You can explain which solutions Lambert's problem has and how a solver finds them. You can read a map of departure and arrival dates, and you can check whether a mathematical solution is a possible flight.

## prob | 1 · Problem statement
[prob.1 | normal | Vallado §7.6, p. 467]
The input consists of two position vectors, measured from the centre of the Earth, and a time of flight. The result consists of two velocity vectors, one at the departure and one at the arrival. With one position and its velocity, the complete orbit is known, so all other quantities follow.
[prob.2 | normal | Vallado §7.6, p. 467]
Compare this with the propagation of an orbit. There, position and velocity are given at the start, and the state at a later time is calculated. This is an initial value problem. Lambert's problem specifies conditions at both ends of the arc. It is a boundary value problem and always needs an iteration.
[prob.3 | normal | -]
Our example is a servicing spacecraft in a circular orbit at an altitude of five hundred and sixty kilometres. It has to reach a point at two thousand kilometres, which lies one hundred and twenty degrees ahead in the same plane. The two positions are fixed. We vary only the time of flight.
[prob.4 | normal | -]
The figure shows four solutions. For twenty minutes the path is a hyperbola. For twenty-five, thirty-five and sixty minutes the paths are ellipses. A shorter time gives a straighter path. With a longer time, the spacecraft first climbs above the target altitude and then falls back to the target point.
[prob.5 | normal | -]
The velocity change depends strongly on the time. The sum of the departure and the arrival burn is eleven point seven kilometres per second for twenty minutes, one point two nine for thirty-five, and five point eight for sixty. A time that differs only by some minutes from the best value is expensive.
[prob.6 | normal | Vallado §7.7, p. 499]
The solution is based on three assumptions. The motion follows two-body dynamics, so there is only the central gravity. The burns are impulsive. And the arc isn't checked for a collision with the Earth. The user of the solver is responsible for these points, and we come back to them in section eight.
[prob.7 | key | Vallado §7.6, p. 467]
Lambert's problem asks for the orbit between two given positions in a given time. The results are the velocities at both ends. The time of flight selects the orbit, from fast hyperbolas to slow ellipses, and it determines the cost of the transfer.

## geo | 2 · Transfer geometry
[geo.1 | normal | Vallado §7.6, p. 469, Eq. (7-33)]
The first quantity is the transfer angle, which is the angle between the two position vectors. Its cosine is the scalar product of the vectors divided by the product of their lengths. This equation gives only values up to one hundred and eighty degrees, although the spacecraft may travel through a larger angle.
[geo.2 | normal | Vallado §7.6, p. 468, Fig. 7-8]
Two paths connect the same positions in the same time. The short way has a transfer angle below one hundred and eighty degrees. The long way goes around the other side of the Earth. If the way is specified, the problem has exactly one solution without complete revolutions.
[geo.3 | normal | -]
In practice, you specify the direction of motion. A prograde orbit moves towards the east, so its angular momentum has a positive component along the axis of the Earth. The cross product of the two positions shows whether the short way has this direction. If not, the long way is the prograde one.
[geo.4 | normal | -]
In our example the angles are one hundred and twenty and two hundred and forty degrees. In thirty-five minutes, the long way would pass almost three thousand kilometres below the surface of the Earth. It needs about ninety minutes to become a useful orbit, and then it costs one point seven kilometres per second for a satellite that moves in this direction.
[geo.5 | normal | Vallado §7.6, p. 468]
The two vectors also define the plane of the transfer. This fails if the angle is exactly one hundred and eighty degrees. Both vectors then lie on one line, and every plane through this line is possible. Most solvers can't calculate this case, although the Hohmann transfer is exactly of this type.
[geo.6 | normal | -]
The region close to this angle is also difficult. Suppose the transfer angle is about one hundred and seventy-nine degrees, and the target lies only half a degree outside the orbital plane. The transfer plane is then tilted by twenty-seven degrees, and the departure burn increases from one point three to three point eight kilometres per second.
[geo.7 | normal | Vallado §7.6.1, p. 470]
Lambert found a remarkable property. The time of flight depends only on three lengths. These are the semi-major axis, the sum of the two distances from the centre, and the chord, which is the straight line between the two points. The shape of the triangle enters only through these values.
[geo.8 | normal | Vallado §7.6.1, pp. 470 and 472]
There is also a smallest possible orbit. The energy of an ellipse depends on its semi-major axis, and below a certain value no ellipse reaches both points. This limit is the transfer with minimum energy. You find it with the distances to the two foci, and this derivation is one of your exercises.
[geo.9 | key | Vallado §7.6, pp. 468–469]
The scalar product gives the transfer angle, and the direction of motion decides between the short and the long way. At one hundred and eighty degrees the plane is undefined. Close to this angle, small changes of the target cause large changes of the velocity.

## uni | 3 · Universal variable
[uni.1 | normal | Vallado §2.2.4, p. 58]
A solver has to work for ellipses, parabolas and hyperbolas. The classical form of Kepler's equation is different for each type. During an iteration the type can change from one step to the next. Therefore we need one formulation that is valid for all orbits.
[uni.2 | normal | Vallado §2.2.4, p. 58, Eq. (2-40)]
Karl Sundman proposed the solution in nineteen twelve. He replaced the time by a new independent variable, which is called the universal variable and written as the Greek letter chi. Its rate of change is the square root of the gravitational parameter divided by the distance. Close to the Earth it changes quickly, far away slowly.
[uni.3 | normal | Vallado §2.2.4, p. 62]
For an ellipse the meaning is simple. The universal variable is the change of the eccentric anomaly multiplied by the square root of the semi-major axis. It starts at zero and increases by the same amount in every revolution. In our circular orbit, this amount is five hundred and twenty-three square roots of a kilometre.
[uni.4 | normal | Vallado §2.3, p. 93]
The type of the orbit is described by the reciprocal of the semi-major axis, called alpha. It follows directly from the initial distance and speed. Alpha is positive for an ellipse, zero for a parabola, and negative for a hyperbola. In contrast to the semi-major axis, it has no singularity at the parabola.
[uni.5 | normal | Vallado §2.2.4, p. 62]
The product of alpha and the square of chi is a number without a unit, which we call z. For an ellipse, it is the square of the change of the eccentric anomaly. One complete revolution corresponds to four pi squared, which is thirty-nine point five. For a hyperbola, z is negative.
[uni.6 | normal | Vallado §2.2.4, pp. 62–63, Eq. (2-49)]
All trigonometric and hyperbolic terms can be collected in two functions of z. They are called Stumpff functions, and we write them as C and S. For positive values they contain the cosine and the sine, for negative values the hyperbolic cosine and sine. At zero they have the values one half and one sixth.
[uni.7 | normal | Vallado §2.2.4, p. 63]
The figure shows both functions. They pass smoothly from the hyperbolic side to the elliptical side. Nothing special happens at zero, although the equations for both sides look different. This smooth transition is the reason why one program can treat all types of orbits without a separate case for the parabola.
[uni.8 | key | Vallado §2.2.4, pp. 58–63]
The universal variable replaces the eccentric anomaly for all types of orbits. Alpha is the reciprocal of the semi-major axis, and its sign gives the type. The Stumpff functions C and S depend only on z and are smooth at the parabola.

## num | 4 · Numerical evaluation
[num.1 | normal | -]
The equations of the Stumpff functions have a problem close to zero. The cosine of a small angle is almost one, and the equation subtracts it from one. Two nearly equal numbers are subtracted, so most of their digits cancel. This effect is called loss of significance.
[num.2 | normal | -]
The table shows C, calculated with double precision, which has about sixteen digits. For z equal to ten to the minus eight, about eight correct digits remain. For ten to the minus twelve there are only four. For ten to the minus sixteen the result is zero, although the correct value is one half.
[num.3 | normal | -]
Such small values are normal in operation. A time step of one second in our low orbit gives a value of about ten to the minus six. Orbits close to a parabola also have a small z, and every iteration that crosses from a hyperbola to an ellipse passes through this region.
[num.4 | normal | Vallado §2.2.4, p. 63]
Vallado replaces both functions by their constants at zero if z is smaller than one millionth. This avoids the failure, but at the limit the result has only about seven correct digits. For many applications this is sufficient. A general library should be accurate for every argument, because nobody knows its later use.
[num.5 | normal | -]
A better solution is a Taylor series close to zero. It needs no subtraction of nearly equal numbers. You derive the first terms yourself. Then you decide how many terms are necessary and where the program changes from the series to the closed equation. Both errors must be small at this point.
[num.6 | normal | -]
How can you test such a function? Compare it with a calculation in higher precision, which is available in many libraries. Use arguments on both sides of the change and on a logarithmic scale, positive and negative. A test at a few round values wouldn't find the error that the table shows.
[num.7 | normal | -]
There is a second limit on the hyperbolic side. The hyperbolic functions grow exponentially, and the largest double precision number is exceeded if the square root of minus z is above about seven hundred and ten. A solver that searches without limits can reach such values. Its search interval must be restricted.
[num.8 | key | -]
The closed equations of the Stumpff functions lose digits close to zero. Use a series there, and test the function against higher precision. The same loss of significance occurs in many equations of flight software, whenever two nearly equal numbers are subtracted.

## prop | 5 · Propagation in time
[prop.1 | normal | Vallado §2.2.4, p. 62, Eq. (2-50)]
Now we use the universal variable to propagate an orbit. The initial position and velocity and a time step are given. The equation connects the time with chi. It contains the initial distance, the initial radial speed, alpha and the two Stumpff functions. This is Kepler's equation in universal form.
[prop.2 | normal | Vallado §2.3, pp. 93–94]
The equation can't be solved for chi directly, so we use Newton's method. The derivative of the time equation has a simple meaning. It is the distance from the centre at the present value of chi. The distance is always positive, so the time increases steadily, and there is exactly one solution.
[prop.3 | normal | -]
We propagate the thirty-five-minute transfer of our spacecraft. The first estimate assumes a constant rate and gives one hundred and sixty-seven. The first Newton step gives one hundred and seventy-six point nine two, and the next one one hundred and seventy-six point eight five four. The third step changes only the sixth digit after the decimal point.
[prop.4 | normal | Vallado §2.3, p. 94]
The new position is a combination of the initial position and the initial velocity. The two factors are the Lagrange coefficients, called f and g. In our example, f is minus zero point six one, and g is nine hundred and one seconds. The motion stays in one plane, so two vectors are sufficient.
[prop.5 | normal | Vallado §2.3.1, pp. 83–84, Eq. (2-63)]
The new velocity is formed in the same way, with the rates of f and g. The four coefficients satisfy one condition. The product of f and the rate of g minus the product of g and the rate of f must be one. This follows from the constant angular momentum and is a cheap test.
[prop.6 | normal | -]
We compared the result with a numerical integration of the equation of motion. The difference is below one millimetre for the ellipse of thirty-five minutes and also for the hyperbola of twenty minutes. The same program calculated both cases, and it didn't need to know the type of the orbit.
[prop.7 | normal | -]
The advantage over integration is the constant effort. One step over ten days costs nearly the same as one step over ten seconds. The disadvantage is the model, which contains only the central gravity. For precise predictions, the methods of module four are required. In a planning tool, the fast method is usually sufficient.
[prop.8 | key | Vallado §2.3, pp. 93–94]
The universal form of Kepler's equation gives the time as a function of chi. Newton's method solves it in a few steps, and its derivative is the distance. The Lagrange coefficients then give the new position and velocity as combinations of the old ones.

## sol | 6 · Solution of Lambert's problem
[sol.1 | normal | Vallado §7.6.4, pp. 490–491]
In Lambert's problem the initial velocity is unknown, so alpha is unknown as well. The two positions are known, and with them the transfer angle. It is possible to express everything else by z. Every value of z then describes one orbit through both points, with its own time of flight.
[sol.2 | normal | Vallado §7.6.4, p. 490, Eq. (7-59)]
Two auxiliary quantities are necessary. The first one, called A, contains only the two distances and the transfer angle, so it is constant during the iteration. It is positive for the short way and negative for the long way. The second one, called y, also depends on z through the Stumpff functions.
[sol.3 | normal | Vallado §7.6.4, pp. 491–492, Fig. 7-13]
The time of flight follows from y and z. The figure shows it for our example. The parabola needs twenty point nine minutes. Faster transfers are hyperbolas and lie on the left. Slower ones are ellipses, and the time grows without a limit when z approaches four pi squared.
[sol.4 | normal | -]
The curve increases everywhere. Therefore each time of flight has exactly one solution in this range, and for thirty-five minutes it is at three point nine three. The solution of a complicated boundary value problem is reduced to the search for a single number. This is the main idea of the method.
[sol.5 | normal | Vallado §7.6.4, p. 493]
The curve ends on the left side. The quantity y is under a square root and mustn't be negative. In our example, this happens below a z of minus seven. The lower limit of the search must be raised to this value. On the long way, A is negative and this limit doesn't exist.
[sol.6 | normal | Vallado §7.6.4, pp. 491–493]
Vallado uses bisection. The interval is divided in the middle, and the half that contains the solution is kept. This always converges if the interval is valid. For an accuracy of one microsecond, our example needs thirty-three steps. Newton's method needs four, if it starts at zero.
[sol.7 | normal | Vallado §7.6.4, p. 491]
Newton's method can fail for difficult hyperbolic cases. If we require a flight time of only one minute, the second step already leaves the valid range. A robust solver therefore combines both methods. It takes the Newton step if the result remains inside the interval, and otherwise it divides the interval.
[sol.8 | normal | Izzo 2015, abstract]
Many other solvers have been published. An example is the algorithm of Dario Izzo from two thousand and fifteen. It uses a different variable with a very good first estimate, and for transfers without complete revolutions it converges in only two iterations. For large maps, this saves computing time.
[sol.9 | normal | Vallado §7.6, p. 469, Fig. 7-9]
If the time is long enough, the spacecraft can also complete one or more revolutions before the arrival. In our example, one complete revolution is possible above one hundred and forty-five minutes. For three hours there are three solutions on the short way, one without and two with a complete revolution.
[sol.10 | normal | Vallado §7.6.4, p. 491]
After the iteration, z and y are known. The Lagrange coefficients follow from y, A and the distances. They connect the two positions and the initial velocity, and the last step to both velocities is your own work. Check afterwards that the angular momentum is the same at both ends.
[sol.11 | key | Vallado §7.6.4, pp. 490–493]
Lambert's problem is a search for one number. The time of flight increases with z, from hyperbolas over the parabola to ellipses. Keep y positive, protect Newton's method with an interval, and remember that longer times also allow solutions with complete revolutions.

## map | 7 · Porkchop plots
[map.1 | normal | Vallado §12.2.2, p. 948]
The most famous application is the transfer to another planet. In the simplest model, the spacecraft flies around the Sun from the position of the Earth at departure to the position of the target planet at arrival. Both positions follow from the dates, and Lambert's problem gives the orbit between them.
[map.2 | normal | Vallado §12.2.2, pp. 948–950]
At both ends, we subtract the velocity of the planet from the velocity of the spacecraft. The difference is the speed relative to the planet at a large distance. At departure, its square is called C three. It is twice the energy of the escape orbit, and the payload tables of launch vehicles use it.
[map.3 | normal | Vallado §12.3, p. 954]
A porkchop plot shows these values for many combinations of dates. The departure date is on the horizontal axis, and the arrival date on the vertical axis. Each point is the solution of one Lambert problem. The name comes from the shape of the contour lines.
[map.4 | normal | -]
We calculated a plot for the transfer from the Earth to Mars at the end of twenty twenty-eight. The lines show C three in square kilometres per square second. There are two regions with low values. The lower one belongs to the short way, and the upper one to the long way.
[map.5 | normal | -]
The best values of both regions are almost equal, about nine. The short way starts on the tenth of December and takes two hundred and twenty-two days. The long way starts on the twenty-ninth of November and takes three hundred and fifteen days. The lesson asks you why a ridge separates two such regions.
[map.6 | normal | -]
The arrival is also important. On the short way, the spacecraft arrives at Mars with four point nine kilometres per second, on the long way with three point two. If it leaves nine days earlier and arrives in September, C three increases only slightly, and the arrival speed falls to about three. This saves propellant at the entry into the orbit.
[map.7 | normal | -]
A mission needs a launch period and not a single day, because of weather and technical delays. For a fixed arrival on the twenty-first of September twenty twenty-nine, C three stays below ten point three for twenty days from the fourteenth of November. The launch vehicle is selected for the largest value in the period.
[map.8 | normal | -]
A plot with a resolution of one day has more than twenty thousand points. The solver must therefore be fast, and it must never fail silently. Mark a point without a solution as invalid, not as zero. Otherwise, an optimiser finds this point and reports a transfer without any cost.
[map.9 | key | Vallado §12.3, pp. 954–956]
A porkchop plot is a map of Lambert solutions over the departure and the arrival date. C three determines the launch vehicle, and the arrival speed determines the braking burn. Their minima are at different dates, so the selection is always a compromise.

## ver | 8 · Verification and use
[ver.1 | normal | -]
The most important test of a Lambert solver is simple. Take the calculated initial velocity and propagate it over the time of flight with an independent method, for example a numerical integration. The final position must be the target. In our example, the difference is well below one millimetre.
[ver.2 | normal | -]
Further tests use known results. Take two points on a circular orbit with the correct time, then the solver must return the circular speed. Exchange the two points and fly the arc backwards, then both velocities must be the same with the opposite sign. Test short and long way, hyperbolas, and angles close to zero and to one hundred and eighty degrees.
[ver.3 | normal | -]
A correct solution isn't always a possible flight. The table shows the lowest altitude on the arc. For twenty minutes and for twenty-five minutes, the path goes through the Earth. For thirty minutes, the lowest altitude is two hundred and seventy kilometres. The solver reports all of them as valid results, so check the path separately.
[ver.4 | normal | -]
Compare the cost with a simple reference. The Hohmann transfer between the two circular orbits needs zero point six eight kilometres per second and fifty-six minutes. Our best case, with one point two nine in thirty-five minutes, is faster but almost twice as expensive. The difference is the price of the condition on the time.
[ver.5 | normal | Vallado §7.7, p. 499]
The real Earth isn't a point mass. If we fly the thirty-five-minute solution with the flattening of the Earth, on an orbit with fifty degrees of inclination, the spacecraft misses the target point by eighteen kilometres. For flights over many revolutions, such errors grow, and the simple solution is only a first estimate.
[ver.6 | normal | -]
The standard remedy is a correction with the accurate model. Propagate the solution, measure the miss, and correct the initial velocity with the sensitivity matrix. In our example, the first correction reduces the miss from eighteen kilometres to twenty metres, and the second one to less than one millimetre. The total change is ten and a half metres per second.
[ver.7 | normal | -]
The same matrix shows the influence of burn errors. An error of one metre per second at departure moves the arrival point by up to four point nine kilometres. No thruster is perfect, so a real transfer contains at least one correction burn, and its propellant must be included in the budget.
[ver.8 | key | -]
Verify each solution by propagation, and check its lowest altitude. Use Lambert's solution as the first estimate for a model with all relevant forces. Then correct it in a few steps, and plan a correction burn for the errors of the thruster.

## recap | Summary
[recap.1 | normal | Vallado §7.6, pp. 467–468]
Lambert's problem determines the orbit between two positions in a given time. The direction of motion selects the short or the long way. At a transfer angle of one hundred and eighty degrees, the plane isn't defined.
[recap.2 | normal | Vallado §2.2.4, pp. 58–63; Vallado §7.6.4, pp. 490–493]
The universal variable and the Stumpff functions treat all types of orbits with the same equations. The solver searches one number, for which the time of flight is correct. Close to zero, the functions need a series.
[recap.3 | normal | Vallado §12.3, p. 954]
A porkchop plot collects many solutions and shows the best dates for departure and arrival. A mathematical solution must be verified by propagation, by its lowest altitude, and with an accurate model of the forces.
[recap.4 | normal | -]
In the lesson you program the Stumpff functions, the propagation and the Lambert solver, and you create a map of the velocity change. The next lecture is about initial orbit determination, which finds an orbit from a few measured positions or directions.
