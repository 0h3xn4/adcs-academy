# m08.L5 Relative motion and Monte Carlo

## open | Introduction
[open.1 | normal | -]
This lecture is about the motion of one satellite relative to another. It is needed for docking, for inspection and servicing, for formation flying, and for the removal of debris. In all these cases, two satellites are only a few kilometres apart, and the small distance between them is the quantity of interest.
[open.2 | normal | Vallado §6.8, pp. 388–389]
We could propagate both orbits separately and subtract the positions. This is correct, but it doesn't show what a manoeuvre will do. The better way is a coordinate system that moves with one of the satellites. In this system, the motion follows from a set of linear equations with a simple solution.
[open.3 | normal | Vallado §8.6.5, p. 591]
The second topic is uncertainty. A thruster never delivers exactly the commanded velocity change, and near another satellite a small error can lead to a collision. We therefore need the probability of the possible results, not only the planned trajectory. The standard tool is the Monte Carlo simulation.
[open.4 | normal | - | pause]
We assume that you know rotating coordinate systems, linear systems with their transition matrix, and the propagation of a covariance matrix. Two results are your own work. You derive the radial solution of the linear equations, and you find the initial velocity that prevents a drift.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one defines the coordinate system. Section two contains the equations of motion, and section three their typical solutions. Section four calculates a transfer with two manoeuvres. Section five is about safety and the limits of the model. Section six treats execution errors, section seven the Monte Carlo simulation, and section eight the number of runs.
[open.6 | key | -]
After this lecture you can describe a relative trajectory in the correct coordinate system and plan a transfer to a hold point. You can judge whether the transfer is safe if a manoeuvre fails. You can calculate the scatter of the result in two independent ways and state how certain your statistics are.

## frame | 1 · Coordinate system
[frame.1 | normal | Vallado §6.8, pp. 388–389]
One satellite is the reference. It is called the chief, or the target. The other one is the deputy, or the chaser. The origin of the coordinate system is the chief. The relative position is the vector from the chief to the deputy, and it is written in axes that turn with the orbit of the chief.
[frame.2 | normal | Vallado §6.8, Fig. 6-25, p. 389]
The first axis is radial and points away from the Earth. The third axis is perpendicular to the orbital plane, in the direction of the angular momentum. The second axis completes the right-handed system. For a circular orbit, it points in the direction of flight. We call the axes radial, in-track and cross-track.
[frame.3 | normal | Vallado §6.8, footnote, p. 389; NASA TM-78668, p. 12]
Other definitions are common. The local vertical, local horizontal frame of the Space Shuttle has its third axis towards the centre of the Earth and its first axis in the direction of flight. Clohessy and Wiltshire used again another order. A sign error between two teams can turn a safe approach into a collision, so write the definition into every interface document.
[frame.4 | normal | Vallado §3.4.2, Eq. (3-25), p. 167]
The axes rotate, and this affects the velocity. The relative velocity in the rotating system is the difference of the inertial velocities minus the cross product of the angular velocity and the relative position. This correction is the transport theorem, which you know from the attitude dynamics.
[frame.5 | normal | -]
An example shows its size. Two satellites fly on the same circular orbit at an altitude of five hundred and twenty kilometres, one kilometre apart. Their distance is constant, so the relative velocity in the rotating system is zero. The difference of the inertial velocities is one point one metres per second, because their directions of flight differ slightly.
[frame.6 | normal | -]
One point one metres per second is more than many approach manoeuvres. If a program uses the inertial difference as relative velocity, every manoeuvre is wrong by this amount. The error grows with the distance, so a test at a distance of a few metres doesn't detect it. Test the conversion with two satellites on the same orbit.
[frame.7 | key | Vallado §3.4.2, p. 167; Vallado §6.8, p. 389]
We describe the deputy relative to the chief in the axes radial, in-track and cross-track. The axes rotate with the orbit, so the relative velocity contains the term from the transport theorem. Always document the definition of the axes.

## cw | 2 · Equations of motion
[cw.1 | normal | Vallado §6.8, pp. 389–393]
The equations start from the two-body motion of both satellites. The difference of the two gravitational accelerations is linearised, because the distance is much smaller than the radius of the orbit. The orbit of the chief is circular. The result is known as the Clohessy-Wiltshire equations or as Hill's equations.
[cw.2 | normal | Vallado §6.8, Eq. (6-61), p. 393]
The slide shows the three equations without thrust. The only parameter is the mean motion n of the chief. Two types of terms appear. The terms with two n are Coriolis accelerations, and they couple the radial and the in-track direction. The other terms are proportional to the position.
[cw.3 | normal | Vallado §6.8, Eq. (6-61), p. 393]
In the radial equation, the acceleration is directed away from the chief. A satellite above the chief feels less gravity and a larger centrifugal acceleration, so it is pushed further up. For one kilometre in our orbit, this is three point six millimetres per second squared. In-track, there is no such term.
[cw.4 | normal | Vallado §6.8.1, p. 393]
The third equation is independent of the other two. It describes a harmonic oscillation through the orbital plane of the chief with the period of the orbit. The two satellites have slightly different orbital planes, and the planes intersect twice in each revolution. This part can be planned separately.
[cw.5 | normal | -]
The equations are linear, and their coefficients are constant. So the state at any later time is the initial state multiplied by a transition matrix, and this matrix depends only on the elapsed time. It is known in closed form with sines and cosines, so no integration is necessary. You derive its first row in the lesson.
[cw.6 | normal | Vallado §6.8.2, p. 411]
Remember the assumptions. The satellites are within a few kilometres, the orbit of the chief is circular, and no other forces act between the manoeuvres. In section five we check how large the errors are when these assumptions are violated.
[cw.7 | key | Vallado §6.8, Eq. (6-61), p. 393]
The equations of the relative motion are linear with constant coefficients. The radial and the in-track motion are coupled by Coriolis terms, and the cross-track motion is an independent oscillation. The transition matrix gives the state at any time in one step.

## sol | 3 · Typical trajectories
[sol.1 | normal | Vallado §6.8.2, p. 401]
We look at the plane of the orbit, with the direction of flight to the right and the radial direction up. A satellite on a circular orbit slightly below the chief has a shorter period. It moves ahead on a straight line. A satellite above the chief falls behind in the same way.
[sol.2 | normal | -]
If the deputy is released two hundred metres above the chief with zero relative velocity, it doesn't stay there. The radial term accelerates it upwards, and the Coriolis term turns the motion backwards. After one revolution it is at the same height, but seven and a half kilometres behind the chief.
[sol.3 | normal | -]
A manoeuvre in the direction of flight has a surprising result. The deputy is four kilometres behind the chief and accelerates forward by half a metre per second. At first it approaches, but only by two hundred and seventeen metres. After one revolution, it is eight and a half kilometres further away than before.
[sol.4 | normal | Vallado §6.8.2, p. 401; NASA SP-4203, p. 248]
The reason is orbital mechanics. The manoeuvre raises the orbit, and a higher orbit has a longer period. The crew of Gemini four experienced this in nineteen sixty-five, when it tried to reach the upper stage of its launcher by accelerating towards it. To catch up, a satellite must first go lower.
[sol.5 | normal | Vallado §6.8.2, Eq. (6-64), p. 400]
There are also closed trajectories. For one particular initial velocity, both satellites have the same period, and the deputy returns to its starting point. In the orbital plane, the trajectory is an ellipse that is twice as long in-track as radially, and it can surround the chief. You find the condition for this velocity in the lesson.
[sol.6 | normal | NASA TM-78668, pp. 37 and 41]
The points directly in front of and behind the chief are special. A deputy at rest there stays at rest, because it is on the same orbit with the same period. These points are natural hold points. A hold point above or below the chief needs continuous thrust.
[sol.7 | key | Vallado §6.8.2, pp. 400–401]
A lower orbit moves ahead, a higher orbit falls behind. Most initial states lead to a drift, one condition gives a closed ellipse. Points on the orbit of the chief are hold points without thrust.

## aim | 4 · Transfer with two manoeuvres
[aim.1 | normal | -]
Our example is an inspection satellite. The chief flies at an altitude of five hundred and twenty kilometres, and one revolution takes ninety-five minutes. The deputy waits four kilometres behind it. It shall move to a new hold point three hundred metres behind the chief and stop there.
[aim.2 | normal | Vallado §6.8.2, pp. 408–410]
The calculation uses four blocks of the transition matrix, each with three rows and columns. The final position is the first block times the initial position plus the second block times the initial velocity. The initial position, the final position and the time are given. So the required velocity follows from a linear system.
[aim.3 | normal | Vallado §6.8.2, pp. 408–410]
The first manoeuvre is the difference between this velocity and the current one. At the end, the arrival velocity must be cancelled, and this is the second manoeuvre. Compared with the Lambert problem, no iteration is necessary, because the equations are linear.
[aim.4 | normal | -]
We choose a transfer time of forty-two minutes. The first manoeuvre has one point two seven metres per second, almost entirely downwards. The second one has the same magnitude. The trajectory passes below the chief's orbit, with a largest distance of about nine hundred and fifty metres, and ends at the hold point.
[aim.5 | normal | -]
The transfer time is a design parameter. Nineteen minutes require seven metres per second in total, forty-two minutes two point five, and seventy-six minutes only zero point seven. A longer transfer needs less propellant, but it isn't automatically better, as we'll see in the next section.
[aim.6 | normal | -]
For some transfer times, the linear system has no solution. The block that connects the initial velocity with the final position becomes singular. One such time is a complete revolution, because then the radial velocity has no effect on the final position. Near these times, the required manoeuvres become very large. The lesson asks you to examine this.
[aim.7 | key | Vallado §6.8.2, pp. 408–410]
Two manoeuvres bring the deputy from one point to another in a given time. The first one follows from a linear system with a block of the transition matrix, the second one cancels the arrival velocity. Avoid the times at which this block is singular.

## safe | 5 · Safety and model limits
[safe.1 | normal | -]
What happens if the second manoeuvre fails, for example because the computer has switched to safe mode? The deputy then continues on its trajectory without control. A transfer is called passively safe if this free trajectory doesn't come too close to the chief for a specified time.
[safe.2 | normal | -]
A transfer time of half a revolution has an interesting property. Both manoeuvres are purely radial, so the period of the deputy doesn't change. Without the second manoeuvre, it moves on a closed curve and is back at its starting point after one revolution. It never passes the chief.
[safe.3 | normal | -]
The economical transfer of seventy-six minutes is different. Its first manoeuvre lowers the orbit, and the deputy drifts forward by more than three kilometres in each revolution. Without the second manoeuvre, it passes about six hundred metres below the chief after one and a quarter revolutions. With errors, this distance is not guaranteed.
[safe.4 | normal | NASA TM-78668, pp. 3–5]
The direction of the final approach also matters. An approach from below along the radius uses the natural acceleration away from the chief. It brakes the deputy without thrust towards the chief. This reduces the exhaust that hits the other satellite, and a failure of the thrusters leads away from it.
[safe.5 | normal | -]
Now the accuracy of the model. We compare our transfer with a nonlinear calculation of both orbits. The linear model is wrong by fourteen metres at the end. If the transfer starts at twenty kilometres, the error is three hundred and forty metres. It grows with the square of the distance.
[safe.6 | normal | -]
The shape of the chief's orbit is even more important. With an eccentricity of only one thousandth, the error of our transfer reaches forty metres. With one hundredth it is up to two hundred and seventy metres. In comparison, the flattening of the Earth contributes only eight metres.
[safe.7 | normal | Vazquez et al. 2015, pp. 1–3; Vallado §6.8.3, p. 411]
For eccentric orbits, there is a corresponding linear model, the Tschauner-Hempel equations. Their transition matrix is also known explicitly. For large distances or long times, a nonlinear propagation with all forces is the reference. The linear model remains useful for the design and for the onboard software.
[safe.8 | key | Vallado §6.8.2, p. 411]
Check every transfer for the case that the next manoeuvre fails. Compare the linear model with a nonlinear one for your distance and your eccentricity. The propellant is only one of several criteria.

## exe | 6 · Execution errors
[exe.1 | normal | Vallado §8.6.5, p. 591]
Until now, the manoeuvres were perfect. A real thruster has two types of errors. The magnitude is wrong because the thrust and the burn time vary. The direction is wrong because the thruster isn't aligned perfectly and the attitude control has an error. We describe both with normal distributions.
[exe.2 | normal | -]
In our example, the standard deviation of the magnitude is one percent. For the direction, it is half a degree about each of the two axes perpendicular to the thrust. One percent of one point two seven metres per second is thirteen millimetres per second, and half a degree corresponds to eleven.
[exe.3 | normal | Vallado §10.6, p. 781, Eq. (10-29); Vallado §10.8.4, p. 825]
Such small errors act for forty-two minutes. The relative motion is linear, so the velocity error becomes a position error through the same block of the transition matrix as before. In the same way, the covariance of the velocity becomes the covariance of the final position. This method is called linear covariance analysis.
[exe.4 | normal | -]
The result is an ellipse around the hold point. Its standard deviations are thirty-nine metres radially and eighty-one metres in-track. An error of one centimetre per second has grown to tens of metres. The two directions are strongly correlated, so the ellipse is inclined to the axes.
[exe.5 | normal | -]
Is this acceptable? The hold point is only three hundred metres away from the chief. A deviation of three standard deviations in-track is already two hundred and forty-four metres. A rule could demand that the deputy never enters a sphere with a radius of two hundred metres without permission. We need the probability of a violation.
[exe.6 | key | Vallado §10.8.4, p. 825]
Execution errors are errors of magnitude and direction. The transition matrix converts their covariance into the covariance of the final position. This takes a fraction of a second and is suitable for comparing many designs.

## mc | 7 · Monte Carlo simulation
[mc.1 | normal | Hanson & Beard 2010, §1, p. 1]
A Monte Carlo simulation calculates the process many times with random inputs. It is useful when the process is too complicated for a direct solution. Each run draws the errors from their distributions, simulates the complete trajectory, and stores the result. Afterwards, the results are evaluated statistically.
[mc.2 | normal | -]
We do this for our transfer with one thousand runs. Each run applies the manoeuvre with a random error of magnitude and direction. Then it propagates both satellites with the nonlinear equations of motion. The points on the slide show the final positions of all one thousand runs, and the ellipse comes from the linear method.
[mc.3 | normal | -]
The standard deviations of the simulation are thirty-eight and seventy-nine metres. The linear method predicted thirty-nine and eighty-one. The difference is within the statistical scatter of one thousand runs. The centre of the cloud is displaced by about sixteen metres in-track, and this is mostly the error of the linear model from section five.
[mc.4 | normal | -]
Two independent methods agree, which is a strong test for both. An error in the transition matrix or in the random number generation would appear as a difference. Do this comparison first with a simple case, and add further effects only afterwards.
[mc.5 | normal | -]
Seventy of the one thousand runs end within two hundred metres of the chief. A violation in seven percent of the cases isn't acceptable. The first design has failed, although the planned trajectory looked perfect. This is a typical result of a Monte Carlo analysis.
[mc.6 | normal | NASA TM-78668, p. 10]
The usual solution is a correction on the way. After half of the time, the relative position and velocity are measured, and a small manoeuvre removes the predicted error. Its mean size is only five centimetres per second. The terminal phase of the Shuttle rendezvous also contained two such corrections.
[mc.7 | normal | -]
With perfect measurements, the correction reduces the scatter to about one metre. With a navigation error of five metres and five millimetres per second in each axis, nineteen metres radially and fifteen in-track remain. The accuracy is now determined by the navigation and not by the thruster. It makes no sense to buy a better thruster in this case.
[mc.8 | normal | Hanson & Beard 2010, §2, p. 9; NASA TM-78668, p. 9]
This shows the most important rule. The simulation must contain all effects that influence the result, with realistic uncertainties. If the navigation error is missing, the simulation gives a precise but wrong answer. More runs don't repair this.
[mc.9 | key | Hanson & Beard 2010, §1, p. 1; Hanson & Beard 2010, §2, p. 9]
A Monte Carlo simulation repeats the process with random inputs and evaluates the results statistically. Check it with the linear covariance analysis. Its quality depends first on the model and the input uncertainties, and only then on the number of runs.

## runs | 8 · Number of runs
[runs.1 | normal | Hanson & Beard 2010, §1, p. 2; Hanson & Beard 2010, §4.1, p. 21]
The result of a Monte Carlo simulation is itself random. A second campaign with other random numbers gives slightly different values. The error of a mean value decreases with the square root of the number of runs. For half the error, four times as many runs are necessary.
[runs.2 | normal | Hanson & Beard 2010, App. B.3, pp. 66–68]
Requirements often refer to rare events, for example the deviation that isn't exceeded in ninety-nine percent of the cases. Such a value is determined by only a few runs at the edge of the distribution, so it's much less certain than the mean value. It should be reported with its uncertainty.
[runs.3 | normal | -]
The table shows this for our example. The true value is about two hundred and thirty metres. We repeated campaigns of each size one thousand times. With one hundred runs, nine of ten campaigns give a value between about one hundred and eighty and two hundred and sixty metres. With ten thousand runs, the interval is only ten metres wide.
[runs.4 | normal | Hanson & Beard 2010, App. A.4.1, p. 54, Eq. (26)]
Another situation is a campaign without any failure. In our example, no run came closer than one hundred metres to the chief. This doesn't prove that the event is impossible. With two million simplified runs, we find a probability of about two in ten thousand. In one thousand runs, such an event usually doesn't appear.
[runs.5 | normal | Hanson & Beard 2010, App. A.4.1, p. 54, Eq. (26)]
From zero failures, only an upper limit follows. The idea is simple. For an assumed failure probability, we calculate how likely it is that all runs succeed. If this is very unlikely, the assumed probability was too high. The result depends on the number of runs and on the desired confidence. You derive the number of runs in the lesson.
[runs.6 | normal | Hanson & Beard 2010, §4.1, p. 24]
In practice, campaigns with about two thousand runs were usual for the launch vehicles at NASA. This number wasn't chosen arbitrarily. It belongs to a required success rate and an accepted risk of a wrong conclusion. Decide on both before the campaign, and not after you have seen the result.
[runs.7 | normal | Hanson & Beard 2010, §4.5, pp. 29–30]
A campaign must be reproducible. Store the start value of the random number generator, the version of the software and all input data. With the same start value, the generator produces the same sequence. Then a single suspicious run can be repeated and examined in detail.
[runs.8 | key | Hanson & Beard 2010, §4.1, p. 21]
Every Monte Carlo result needs a statement about its uncertainty. The error decreases with the square root of the number of runs, and rare events need many of them. Zero failures give only an upper limit. Store the start value of the random numbers.

## recap | Summary
[recap.1 | normal | Vallado §6.8, pp. 389–393]
The relative motion near a circular orbit is described by the Clohessy-Wiltshire equations in rotating axes. Lower orbits move ahead, higher orbits fall behind, and hold points without thrust lie on the orbit of the chief.
[recap.2 | normal | Vallado §6.8.2, pp. 408–411]
A transfer with two manoeuvres follows from a linear system. Choose the transfer time with regard to propellant and to safety after a failure, and check the linear model against a nonlinear one.
[recap.3 | normal | Hanson & Beard 2010, §2, p. 9]
The scatter of the result follows from the linear covariance analysis and from a Monte Carlo simulation. Both should agree. The input uncertainties must be complete, and the number of runs limits the possible statements.
[recap.4 | normal | -]
In the lesson you program the conversion of the frame, the transition matrix, the transfer and the error analysis. In the project of this module, you plan a rendezvous and determine the orbit from tracking data. The next module is about guidance for ascent and landing.
