# m09.L3 Fuel-optimal landing with convex optimisation

## open | Introduction
[open.1 | normal | Malyuta Survey §3.1, p. 32]
This lecture is about landing guidance with minimum propellant. The guidance law of the last lecture has a closed form, but it minimises the wrong quantity, and it doesn't know the limits of the engine or the terrain. Here we state the complete problem, with all its constraints, and solve it numerically.
[open.2 | normal | Malyuta Tutorial, pp. 3, 44]
The practical question is whether a flight computer can do this reliably within a short time. For general nonlinear problems there's no such guarantee. For convex problems there is one. Methods of this kind have been flown on test rockets, and convex optimisation is used for the landing of the Falcon Nine.
[open.3 | normal | Malyuta Tutorial, p. 6]
The landing problem isn't convex in its original form. The main topic of this lecture is therefore a sequence of reformulations. The remarkable point is that the most important one loses nothing. The solution of the new problem is also the solution of the original problem.
[open.4 | normal | - | pause]
We assume that you know the example and the minimum-energy law of the last lecture, the relation between thrust and propellant, and the discretisation of a linear system. Two derivations are left to you. They concern the approximation of the thrust limits in section five.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one states the problem, and section two explains convexity. Section three relaxes the thrust limits. Section four changes the variables, and section five approximates the remaining limits. Section six discretises the problem. Section seven searches the flight time, and section eight examines the solution and its use in flight.
[open.6 | key | -]
After this lecture you can formulate the landing as a convex optimisation problem, and you can explain why each step is necessary. You can explain what lossless means and how to check it. You can interpret the optimal thrust profile, and you know what the method doesn't cover.

## prob | 1 · Problem statement
[prob.1 | normal | Malyuta Survey §3.1, Eq. (63b), p. 33]
The vehicle is again a point mass above a flat surface with constant gravity. There's one difference from the last lecture. The control is now the thrust vector itself, and the acceleration is the thrust divided by the mass. The mass is a state of the system, because propellant is consumed.
[prob.2 | normal | Malyuta Survey §3.1, Eqs. (63a), (63c), pp. 32–33]
The mass decreases in proportion to the magnitude of the thrust. The constant of proportionality follows from the specific impulse. The propellant consumption is therefore the integral of the thrust magnitude, apart from this constant. This integral is the objective that we minimise.
[prob.3 | normal | Malyuta Tutorial, p. 8]
The magnitude of the thrust has two limits. The upper limit is the performance of the engine. The lower limit exists because the combustion becomes unstable at small thrust. The engine runs continuously during the descent, so switching it off isn't an option.
[prob.4 | normal | Malyuta Survey §3.1, Eq. (63e), p. 33; Malyuta Tutorial, p. 10]
The path is limited by a glide slope. The vehicle must stay inside a cone above the landing site. This ensures sufficient altitude during the approach and prevents a collision with nearby terrain. In this lecture, the angle of the cone is measured from the horizontal.
[prob.5 | normal | -]
The example is the cargo lander of the last lecture, but on a lower and slower approach. It starts at an altitude of two thousand metres and a horizontal distance of three thousand two hundred metres. It approaches with thirty-five metres per second and descends with forty-five. The gate is unchanged.
[prob.6 | normal | -]
The mass is four tonnes, and the thrust can be varied between eight and twenty kilonewtons. The weight on the Moon is only six and a half kilonewtons. Even at minimum thrust, the upright vehicle would accelerate upwards. It can't hover, so the braking has to end exactly at the gate.
[prob.7 | normal | -]
The glide slope is thirty degrees above the horizontal. The start lies only two degrees above this limit, so the constraint will matter. The specific impulse is three hundred and twenty seconds. The initial and the final state are fixed. The flight time is free.
[prob.8 | key | Malyuta Survey §3.1, Eq. (63), pp. 32–33]
The problem is now complete. Find the thrust as a function of time and the flight time so that the propellant consumption becomes minimal. The equations of motion, the thrust limits, the glide slope and both boundary states are constraints.

## convex | 2 · Convexity
[convex.1 | normal | Malyuta Tutorial, p. 5, Eq. (2)]
Two definitions are needed. A set is convex if it contains the complete straight line between any two of its points. A disc is convex. A ring isn't, because a line between opposite points crosses the hole. The intersection of convex sets is also convex, so constraints can be combined.
[convex.2 | normal | Malyuta Tutorial, p. 5, Eq. (3)]
A function is convex if its graph lies below the straight line between any two of its points. A parabola that opens upwards has this property. So does the magnitude of a vector. A linear function is convex as well, as the limiting case.
[convex.3 | normal | Malyuta Tutorial, pp. 5–6, Eq. (4)]
A convex problem minimises a convex function subject to convex constraints. Equality constraints must be linear, apart from a constant offset. This is a severe restriction for trajectories, because the equations of motion are equality constraints. They must therefore be linear in the unknown variables.
[convex.4 | normal | Malyuta Tutorial, p. 6]
What's the benefit? Every local minimum of a convex problem is a global minimum. A solver can't get stuck in a poor solution, and its result doesn't depend on a good initial guess. If no solution exists, this can be detected as well.
[convex.5 | normal | Malyuta Tutorial, pp. 3, 6]
The second benefit concerns the computing time. Interior-point methods need a few tens of iterations. For a required accuracy, the number of operations is bounded by a polynomial of the problem size. A flight computer can therefore be dimensioned for the worst case.
[convex.6 | normal | Malyuta Tutorial, p. 8, Fig. S1]
Our landing problem violates these conditions in two places. The first is the thrust limit. The admissible thrust vectors form a shell between two spheres, or a ring in the plane. Eight kilonewtons to the left and eight kilonewtons to the right are both admissible. Their mean value is zero, and zero isn't.
[convex.7 | normal | Malyuta Tutorial, p. 45]
The second is the division by the mass. Thrust and mass are both unknown, so the quotient isn't linear. The equations of motion are therefore not admissible as equality constraints. The upper thrust limit and the glide slope cause no difficulty, because both describe convex sets.
[convex.8 | key | Malyuta Tutorial, pp. 3, 6]
Convex problems have one global minimum, and it can be found in a limited time. The landing problem has two nonconvex elements. These are the lower thrust limit and the division by the mass. The next sections remove them one after the other.

## relax | 3 · Lossless convexification
[relax.1 | normal | -]
The simplest approach is to omit the lower thrust limit. The ring becomes a disc, and the disc is convex. For our lander, the solution then needs two hundred and fifteen kilograms of propellant. But the engine is switched off for twenty-eight seconds. This engine can't execute the result.
[relax.2 | normal | Malyuta Survey §2.3, p. 20, Eq. (38)]
The better approach introduces an additional variable, called a slack variable. It's written as a capital gamma. The lower and the upper limit now apply to gamma. The magnitude of the thrust only has to be smaller than or equal to gamma.
[relax.3 | normal | Malyuta Tutorial, p. 45, Eq. (97)]
Gamma also replaces the thrust magnitude in the mass equation and in the objective. The vehicle pays for gamma, and not for the thrust that it really uses. If the thrust is smaller than gamma, the difference is propellant that's consumed without any effect.
[relax.4 | normal | Malyuta Tutorial, p. 8, Fig. S1; Malyuta Survey, Fig. 4, p. 20]
The picture shows the new set for a thrust in the plane. The vertical axis is gamma. The condition describes a cone that opens upwards, and the two limits cut it horizontally. The result is a truncated cone. It's a solid body without a hole, and it's convex.
[relax.5 | normal | Malyuta Tutorial, p. 8]
This set is larger than the original one. It contains points in the interior of the cone, for example zero thrust with a gamma of eight kilonewtons. Such a point violates the original limit. Only the points on the lateral surface of the cone correspond to a thrust that the engine can deliver.
[relax.6 | normal | Malyuta Survey §2.3, pp. 20–21]
Why should the solution lie on this surface? Gamma costs propellant, and only the thrust changes the trajectory. An interior point pays for an effect that it doesn't use. Açıkmeşe and Ploen gave the proof. They applied the maximum principle and showed that the optimum uses only points of this surface. The relaxation is therefore called lossless.
[relax.7 | normal | Malyuta Tutorial, pp. 46–47]
The proof has conditions, and they must be verified for each problem. One of them concerns state constraints such as the glide slope. The path may touch the limit at isolated instants, but it must not follow it for a finite time. Otherwise the proof doesn't apply.
[relax.8 | normal | -]
In practice, the result is also checked numerically. We compare the thrust magnitude with gamma in every interval of the solution. In our example, the two values differ by less than one tenth of a newton. The solution therefore satisfies the original thrust limits.
[relax.9 | key | Malyuta Survey §2.3, pp. 20–21]
A slack variable turns the ring into a convex body in one more dimension. The body contains points that aren't admissible, but under the conditions of the proof the optimal solution never uses them. Check the equality in every solution.

## mass | 4 · Change of variables
[mass.1 | normal | Malyuta Tutorial, p. 45, Eq. (97c)]
The second nonconvex element is the quotient of thrust and mass. The mass changes during the flight, in our example by about six percent. We could neglect this change, but there's an exact alternative. A suitable choice of variables makes the equations linear.
[mass.2 | normal | Malyuta Tutorial, p. 45, Eq. (98)]
The first new variable is the thrust acceleration, the thrust divided by the mass. It's the same quantity as in the last lecture. The equation of motion is linear in this variable, because the acceleration of the vehicle is simply the sum of this vector and gravity.
[mass.3 | normal | Malyuta Tutorial, p. 45, Eq. (98)]
The slack variable is divided by the mass in the same way. We call the result sigma. The condition that the thrust is limited by gamma keeps its form, because both sides are divided by the same positive number. The cone from the last section remains a cone.
[mass.4 | normal | Malyuta Tutorial, p. 45, Eq. (99)]
The mass equation is still missing. Its right side contains gamma, which is now the product of sigma and the mass. If we divide the equation by the mass, the left side becomes the derivative of the logarithm of the mass. The third new variable is therefore this logarithm. It's called z.
[mass.5 | normal | Malyuta Tutorial, p. 45, Eq. (99)]
The derivative of z is proportional to sigma, with a constant factor. All equations of motion are now linear, and we've made no approximation. Position, velocity and z are the states. The thrust acceleration and sigma are the controls.
[mass.6 | normal | Malyuta Tutorial, p. 45]
The objective changes as well. Minimum propellant means maximum final mass, and the logarithm increases with the mass. The final value of z is its initial value minus a constant times the integral of sigma. Minimising the integral of sigma therefore gives the same solution.
[mass.7 | normal | Malyuta Tutorial, p. 45, Eq. (100)]
The change of variables has a price. The thrust limits are constant numbers, but sigma is the slack divided by the mass. Its limits therefore depend on the mass, and in terms of z they contain an exponential function. The nonlinearity has moved from the equations of motion into the inequalities.
[mass.8 | key | Malyuta Tutorial, p. 45, Eqs. (98)–(100)]
The thrust acceleration, sigma and the logarithm of the mass replace the thrust, gamma and the mass. The equations of motion become exactly linear. The objective is the integral of sigma. Only the thrust limits are still nonlinear.

## bounds | 5 · Approximation of the thrust limits
[bounds.1 | normal | Malyuta Tutorial, p. 45, Eq. (100)]
The two limits need different treatment. The exponential function decreases with z, and it's convex. For the lower limit, sigma must lie above the curve. The region above a convex function is a convex set, so the lower limit is already admissible.
[bounds.2 | normal | Malyuta Tutorial, p. 45]
For the upper limit, sigma must lie below the curve. The region below a convex function isn't convex, because the straight line between two points of the curve lies above it. This limit must be changed. The natural replacement is a straight line.
[bounds.3 | normal | Malyuta Tutorial, p. 45]
There's a second consideration. We want a standard problem class for which fast and reliable solvers exist. In a second-order cone program, all constraints are linear or have the form of the thrust cone. An exponential function isn't contained in this class, but a quadratic function is.
[bounds.4 | normal | Malyuta Tutorial, pp. 45–46]
Both limits are therefore replaced by Taylor polynomials. The lower limit receives a polynomial of second order, and the upper limit one of first order. Both are expanded about a reference mass that's a known function of time. The polynomials and the reference are your derivations.
[bounds.5 | normal | Malyuta Tutorial, p. 46, Eq. (103)]
An approximation must not permit a thrust that the engine can't deliver. The choice of the reference ensures this. The mass is also restricted to the range that's physically possible at each time. Both approximations then lie on the safe side. This is one of the results of the original paper.
[bounds.6 | normal | -]
How much is lost? In our example, the approximation reduces the available maximum thrust by at most zero point one three percent, at the end of the flight. The error of the lower limit is about sixty times smaller. Compared with the uncertainty of a real engine, both are negligible.
[bounds.7 | key | Malyuta Tutorial, pp. 45–46]
The lower limit becomes a quadratic function, and the upper limit becomes a linear function. Both are conservative. This step isn't exact, unlike the previous ones, but the loss is small. The result is a convex problem that still depends on continuous time.

## disc | 6 · Discretisation
[disc.1 | normal | -]
A solver works with a finite number of unknowns. We therefore divide the flight time into intervals of equal length. In each interval, the thrust acceleration and sigma are constant. This is the zero-order hold that you know from digital control. The unknowns are the values in the intervals and the states at the nodes.
[disc.2 | normal | Malyuta Tutorial, p. 30]
The system is linear, and the control is constant in each interval. The state at the next node therefore follows exactly from the state at the present node, without numerical integration. The derivation of the two matrices is part of the exercise. The equations of motion become linear equality constraints.
[disc.3 | normal | -]
With sixty intervals, our problem has four hundred and eighty-five unknowns. The solver needs about twenty iterations. On a server, this takes roughly ten milliseconds. The size grows only linearly with the number of intervals. With one hundred and sixty intervals, the computing time is still far below one second.
[disc.4 | normal | -]
How many intervals are necessary? With only twelve intervals, the propellant increases by three tenths of a percent, because the thrust can change only at the nodes. With forty intervals, the difference from a very fine division is already negligible. The accuracy of the consumption is therefore not the critical point.
[disc.5 | normal | Malyuta Tutorial, p. 52]
The critical point is the path between the nodes. The solver enforces the constraints only at the nodes. In our example with twelve intervals, all nodes satisfy the glide slope, but the path between them falls almost two metres below the limit. This effect is called clipping.
[disc.6 | normal | Malyuta Tutorial, p. 52]
More nodes reduce the effect. With eighty intervals, the violation is only four centimetres. Alternatively, the constraint is formulated with a margin. In both cases, integrate the result independently with small steps and check all constraints along the complete path.
[disc.7 | key | Malyuta Tutorial, pp. 30, 52]
With constant controls in each interval, the discrete equations are exact. The result is a second-order cone program with a few hundred unknowns. The constraints hold only at the nodes, so the path between them has to be verified.

## time | 7 · Flight time
[time.1 | normal | Malyuta Tutorial, p. 47]
Up to now the flight time was a given number. If it were an additional unknown, it would multiply the other variables, and the problem would no longer be convex. The flight time is therefore determined in an outer loop. For each candidate, the convex problem is solved once.
[time.2 | normal | -]
The curve shows the propellant for our lander. The minimum lies at sixty-four seconds, with two hundred and twenty-three kilograms. At fifty-five seconds the consumption is ten kilograms higher. The curve is flat near the minimum, so a small error of the flight time costs very little.
[time.3 | normal | -]
Below forty-eight and a half seconds there's no solution. The solver reports that the problem is infeasible. This isn't a failure of the method, but information about the vehicle. The physical reasons for such a limit are one of the questions of the exercise. Shortly above the limit, the consumption rises steeply.
[time.4 | normal | -]
For long flight times the consumption increases as well, because the engine can't run below its minimum thrust. Every additional second then consumes propellant. At one hundred seconds the lander needs forty-five kilograms more than in the best case.
[time.5 | normal | Malyuta Tutorial, p. 47]
The curve has a single minimum. This property is known for this type of problem, and it permits a simple search. The golden-section search starts with an interval that contains the minimum. It removes about thirty-eight percent of the interval with every additional solution.
[time.6 | normal | -]
In our example, we start between fifty and eighty seconds and stop at an interval of half a second. This requires eleven solutions. For the computing time on board, count the complete search and not a single solution. An infeasible candidate also needs time, and the search has to handle it.
[time.7 | key | Malyuta Tutorial, p. 47]
The flight time is searched outside the convex problem. The consumption has one minimum, a lower limit of feasibility and a slow increase for long flights. The number of solutions in the search determines the computing time.

## sol | 8 · Solution and use in flight
[sol.1 | normal | Malyuta Survey §3.1, p. 33, Fig. 11]
The optimal thrust has a clear structure. The engine runs at maximum thrust for three and a half seconds, then at minimum thrust until fifty-one and a half seconds, and at maximum thrust until the end. This sequence of maximum, minimum and maximum is the known form of the optimal solution.
[sol.2 | normal | -]
The structure has a physical interpretation. The first phase corrects the initial velocity and accelerates the lander towards the site. During the long middle phase, the engine consumes as little as possible. The velocity is then removed as late as possible, because every second of flight against gravity costs propellant.
[sol.3 | normal | -]
The path touches the glide slope once, after about twenty seconds. The proof of the lossless relaxation permits this. Without the glide slope, the path would run about fifty metres below the limit, and the lander would save only seven tenths of a kilogram. Safety is inexpensive here.
[sol.4 | normal | -]
Compare this with the minimum-energy law, with its best flight time for the same engine. It needs two hundred and twenty-nine kilograms, which is five kilograms more. Its thrust remains within the limits in this case. But its path runs almost one hundred and twenty metres below the glide slope, and the law can't know that.
[sol.5 | normal | Malyuta Tutorial, p. 8, Eq. (9d), and p. 45, Eq. (95f)]
Further constraints can be added if they fit into the convex form. An example is the inclination of the thrust, which is unlimited so far and reaches forty-seven degrees. With a limit of thirty-five degrees, the lander needs four and a half kilograms more, and the flight takes six seconds longer.
[sol.6 | normal | -]
An optimal profile is still only a plan. Assume that the real thrust is two percent below the commanded value. If the lander follows the stored profile, it's about eighty-five metres too low at the end. It would hit the ground before it reaches the gate.
[sol.7 | normal | -]
The remedy is feedback by repeated optimisation. About every five seconds, the problem is solved again from the measured state. In our simulation, the lander then reaches the gate to within three metres. The plan must use less than the full thrust, here ninety-five percent. A maximum that's already used leaves no reserve for corrections.
[sol.8 | normal | Malyuta Survey §3.1, p. 34]
The method has been demonstrated in flight. An experimental rocket with the name Xombie flew trajectories that were optimised on board, in a campaign of seven flights. The algorithm calculated a landing trajectory in one hundred milliseconds on a processor with one point four gigahertz.
[sol.9 | normal | Malyuta Survey §3.1, pp. 34–35]
The limits of the method follow from the model. The attitude is represented only by the direction of the thrust, so the rotation has to be verified in a separate simulation. If the attitude dynamics are included, the problem is no longer convex. It's then solved as a sequence of convex approximations.
[sol.10 | key | Malyuta Survey §3.1, p. 33]
The optimal thrust uses only its limits, in the order maximum, minimum, maximum. In our example, the gain in propellant over the simple law is small. The decisive advantage is that the constraints are guaranteed at the nodes. In flight, the solution has to be repeated, with a reserve of thrust.

## recap | Summary
[recap.1 | normal | Malyuta Survey §2.3, pp. 20–21; Malyuta Tutorial, p. 45]
We've stated the landing with minimum propellant as an optimisation problem. Two elements weren't convex. A slack variable removed the lower thrust limit without loss, and new variables made the equations of motion linear. The remaining thrust limits were approximated conservatively.
[recap.2 | normal | Malyuta Tutorial, pp. 47, 52]
Discretisation gives a second-order cone program. A search over the flight time surrounds it. The solution has one global minimum, and the computing time is limited. The equality of thrust and slack, and the constraints between the nodes, have to be checked after every solution.
[recap.3 | normal | -]
The exercise for this lecture implements the discrete equations, the cone program and the search of the flight time, and it asks for the two derivations. In the project of this module you then compare the convex guidance with the minimum-energy law for a Mars lander, including dispersions.
[recap.4 | key | -]
This lecture completes the module on ascent and landing. The next module turns to a complete vehicle. It begins with a simulation model of a quadrotor with six degrees of freedom, in which translation and rotation are coupled.
