# m09.L1 Ascent guidance

## open | Introduction
[open.1 | normal | Hanson et al. 1995, p. 308]
This lecture is about ascent guidance. Guidance is the part of the flight software that decides where the thrust has to point, so that the vehicle reaches its target orbit. Navigation supplies the present state, and control turns the vehicle into the commanded direction. Guidance connects the two.
[open.2 | normal | Hanson et al. 1995, pp. 307–308]
The topic matters to everybody who builds satellites. The orbit of a satellite begins with the position and velocity at engine cutoff. An error at this moment must be corrected with the propellant of the satellite. The ascent also determines the mass that can be launched and the loads on the structure.
[open.3 | normal | Mahajan & Condon 2025, pp. 3–4]
The problem is an optimisation with exact final conditions. In the simplest case, the engine runs at constant thrust, and only its direction can be chosen. We look for the direction as a function of time that reaches the target with the least propellant.
[open.4 | normal | - | pause]
We assume that you know the equations of motion of a rocket, the exhaust velocity and Newton's method for a system of equations. Two derivations are left to you. One is the rate of turn over a round planet, and the other one is the steering law in terms of the costates.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one describes the phases of an ascent. Section two defines the model. Section three treats the gravity turn in the atmosphere, section four optimal steering in vacuum, and section five the resulting linear tangent law. Section six determines its parameters. Section seven closes the loop, and section eight shows the limits of the model.
[open.6 | key | -]
After this lecture you can explain why a launcher flies a gravity turn first and an optimised trajectory later. You can state the assumptions behind linear tangent steering. You can formulate the targeting as a system of equations, and you can judge what closed-loop guidance corrects and what it can't.

## phase | 1 · Phases of an ascent
[phase.1 | normal | Hanson et al. 1995, p. 308]
A conventional ascent has two guidance phases. In the first phase, the vehicle flies through the atmosphere and follows a table of attitude commands. This is called open-loop guidance, because the table was calculated before the launch. In the second phase, an algorithm in the flight computer calculates the commands from the present state. This is closed-loop guidance.
[phase.2 | normal | Hanson et al. 1995, pp. 308–309; Hanson et al. 1995, p. 324]
In the atmosphere, the structure sets the limits. The table is optimised on the ground for the forecast wind and the expected density, and it respects the load limits. Closed-loop guidance in this phase was investigated by NASA for several launch vehicles, and it brought no advantage.
[phase.3 | normal | Hanson et al. 1995, p. 310]
Above the dense atmosphere the loads are small, and only the target counts. Now the deviations of the first phase are corrected, for example those caused by the wind or by the thrust of the boosters. The best known algorithms are the Iterative Guidance Mode of the Saturn rockets and the Powered Explicit Guidance of the Space Shuttle.
[phase.4 | normal | Mahajan & Condon 2025, pp. 1–2]
These algorithms are not historical. The Space Launch System uses a further development of the Shuttle guidance for its core stage and its upper stage. The Orion spacecraft uses it for its manoeuvres in space. All of them contain the steering law that we develop in this lecture.
[phase.5 | normal | NASA TN D-6846, pp. 13–14]
An ascent from the Moon needs no phase for the atmosphere. The lunar module of Apollo rose vertically for ten seconds to clear the terrain, and then its closed-loop guidance turned it towards the horizontal. The trajectory with the least propellant would even start along the surface.
[phase.6 | key | Hanson et al. 1995, p. 308; Hanson et al. 1995, p. 310]
In the atmosphere, a launcher follows an optimised table, because the loads dominate. In vacuum, closed-loop guidance calculates the thrust direction again and again. It minimises the propellant and corrects the deviations.

## model | 2 · Model
[model.1 | normal | Han et al. 2024, §II.A, p. 4]
We describe the vehicle as a point mass in a vertical plane. The state consists of the distance along the ground, the altitude, and the horizontal and vertical velocity. Two angles are important. The pitch angle theta gives the direction of the thrust, and the flight-path angle gamma gives the direction of the velocity. Both are measured from the local horizontal.
[model.2 | normal | Mahajan & Condon 2025, Eq. (2), p. 3; Mahajan & Condon 2025, p. 5]
The basic model has a flat planet, constant gravity and no atmosphere. The horizontal acceleration is the thrust acceleration times the cosine of the pitch angle. The vertical acceleration contains the sine, and gravity is subtracted.
[model.3 | normal | Mahajan & Condon 2025, Eq. (3), p. 3; Vallado §6.7, p. 373]
The thrust acceleration isn't constant. The engine consumes propellant with a constant mass flow, which is the thrust divided by the exhaust velocity. The vehicle becomes lighter, so the acceleration increases. But it's a known function of time, and this is what the following theory needs.
[model.4 | normal | -]
Our example is a cargo vehicle that returns from the surface of the Moon. It has a mass of six tonnes at lift-off, a thrust of twenty kilonewtons and a specific impulse of three hundred and twenty seconds. The initial acceleration is about twice the lunar gravity. After seven minutes it has almost doubled.
[model.5 | normal | Vallado, Table D-3, p. 1041]
The target is an elliptical orbit between twenty-five and one hundred kilometres altitude, and the vehicle enters it at the lowest point. There, the velocity must be horizontal and have a magnitude of one thousand six hundred and eighty-five metres per second. These are the three final conditions.
[model.6 | normal | NASA TN D-6846, p. 13]
The distance along the ground isn't prescribed. The orbit is the same if it's entered a few kilometres earlier or later, and the time of the launch can adjust the phase. This freedom is important. It is the reason why the engine needs no throttle, and it simplifies the optimal steering law.
[model.7 | key | Mahajan & Condon 2025, Eqs. (2)–(3), p. 3]
The model has a known thrust acceleration, constant gravity and one free function, the pitch angle. The target prescribes the altitude and both velocity components. The distance along the ground is free.

## turn | 3 · Gravity turn
[turn.1 | normal | Hanson et al. 1995, p. 313]
We begin with the atmosphere. The load on a long and thin structure is determined by the product of the dynamic pressure and the angle of attack. The dynamic pressure is given by the trajectory, so the angle of attack must remain small. The simplest solution is to keep the thrust along the velocity.
[turn.2 | normal | Han et al. 2024, §II.A, p. 4]
Then no force component of the engine turns the velocity. Only gravity does. This trajectory is called a gravity turn. The vehicle changes from the vertical to the horizontal direction without lift, so its angle of attack remains zero.
[turn.3 | normal | Han et al. 2024, Eqs. (1a)–(1b), p. 4]
Two equations describe it over a flat planet. The speed increases with the thrust acceleration, minus the component of gravity along the velocity. The flight-path angle decreases with gravity times the cosine of the angle, divided by the speed. Thrust doesn't appear in the second equation.
[turn.4 | normal | Han et al. 2024, Eq. (1b), p. 4]
The second equation has two consequences. An exactly vertical trajectory remains vertical, because the cosine is zero. The launcher therefore needs a small pitch manoeuvre after lift-off. And the rate decreases with the speed, so most of the turn is decided early, while the vehicle is still slow.
[turn.5 | normal | Vallado, Table 8-4, p. 567]
We test this with a small launcher of thirty tonnes. Its thrust is one point four times its weight, and it rises vertically for ten seconds. Then it's tilted by half a degree, by one degree or by one and a half degrees. After that, the thrust follows the velocity. The simulation contains the drag and the round Earth.
[turn.6 | normal | -]
The difference is large. The first stage burns out after one hundred and forty seconds. With half a degree, it's at an altitude of eighty-one kilometres and still climbs with fifty-three degrees. With one and a half degrees it's only at forty-one kilometres, and the path has nearly become horizontal. One degree in the initial angle changes the result by forty kilometres.
[turn.7 | normal | Hanson et al. 1995, pp. 313–314]
The gravity turn doesn't remove all loads. In our example, the dynamic pressure is highest after one minute, at an altitude of about ten and a half kilometres and a speed of more than four hundred metres per second. A horizontal wind of thirty metres per second produces an angle of attack of three and a half degrees there. The trajectory is therefore adapted to the wind forecast.
[turn.8 | normal | -]
A gravity turn isn't suitable as a method for reaching a target. It has only a few free parameters, the time and the size of the first pitch manoeuvre. For our lunar vehicle at full thrust, we varied both over a wide range. When the path becomes horizontal at the required speed, the altitude is always fifty-nine kilometres instead of twenty-five.
[turn.9 | key | Han et al. 2024, §II.A, p. 4; Hanson et al. 1995, p. 309]
In a gravity turn, the thrust points along the velocity and gravity alone changes the direction. This keeps the angle of attack small. The result depends strongly on the first seconds, and it can't be aimed at an arbitrary target.

## best | 4 · Optimal steering
[best.1 | normal | Mahajan & Condon 2025, Eq. (4), p. 4]
In vacuum, the angle of attack doesn't matter. The thrust may point in any direction, and we can look for the best one. The objective is the largest possible mass at cutoff. If the mass flow is constant, this is identical to the shortest possible burn.
[best.2 | normal | -]
A simple plan shows what is at stake. The vehicle climbs with a constant pitch angle of thirty-one degrees, and at the right moment it turns the thrust to the horizontal. It arrives exactly at the target after four hundred and twenty-three seconds. The plan is feasible, but it's not optimal.
[best.3 | normal | -]
Why should another direction be better? A part of the thrust must always work against gravity, and this effort grows with the burn time. If the vehicle climbs early, the thrust can later be used for the horizontal speed. How much it should climb at each moment can't be guessed. We need a condition for the optimum.
[best.4 | normal | Mahajan & Condon 2025, Eqs. (5)–(6), p. 4]
Optimal control theory supplies it. Each component of the state gets a second variable, which is called the costate. It describes how much the cost changes when this component is changed a little at the present time. The costates are combined with the equations of motion in the Hamiltonian function.
[best.5 | normal | Mahajan & Condon 2025, Eq. (6), p. 4]
Pontryagin's principle then says that the control must minimise the Hamiltonian at every moment. For the thrust direction, the answer is clear. The unit vector of the thrust is opposite to the costate of the velocity. This turns the search for an unknown function into the question of how this costate changes with time.
[best.6 | normal | Mahajan & Condon 2025, p. 5]
Here the simple model helps. Gravity is the same at every position, so the position doesn't influence the acceleration. As a consequence, the costate of the position is constant. This is exact only over a flat planet with uniform gravity.
[best.7 | normal | Mahajan & Condon 2025, p. 6]
The free distance along the ground gives another condition. If a final value isn't prescribed, a small change of it has no influence on the cost. The horizontal costate of the position is therefore zero. With these facts, the optimal direction is known except for a few constants. You carry out the derivation in the lesson.
[best.8 | key | Mahajan & Condon 2025, Eq. (6), p. 4; Mahajan & Condon 2025, pp. 5–6]
With constant mass flow, the least propellant means the shortest burn. The optimal thrust is opposite to the costate of the velocity. Uniform gravity makes the costate of the position constant, and the free distance makes its horizontal part zero.

## law | 5 · Linear tangent law
[law.1 | normal | Mahajan & Condon 2025, Eq. (22), p. 6; Hanson et al. 1995, p. 319]
The result is remarkably simple. The tangent of the pitch angle is a linear function of time. It begins with an initial value and decreases with a constant rate. This is the linear tangent law. It's optimal for a flight in vacuum over a flat planet.
[law.2 | normal | -]
For our vehicle, the pitch angle begins at forty-one degrees and ends at three degrees. The tangent is a straight line, but the angle itself isn't. It decreases by seven degrees in the first hundred seconds and by ten and a half degrees between three hundred and four hundred seconds.
[law.3 | normal | -]
The burn takes four hundred and nineteen and a half seconds and consumes two thousand six hundred and seventy-three kilograms of propellant. This is twenty-five kilograms less than the simple plan with two directions. The saving is one percent of the propellant, but for a payload of a few hundred kilograms it's significant.
[law.4 | normal | -]
A claim of optimality should be tested with an independent method. We divided the burn into thirty intervals and let a numerical optimiser choose the angle in each of them. It knew nothing about the linear tangent law. Its best burn time agrees within one hundredth of a second, and its angles lie on the same curve.
[law.5 | normal | Mahajan & Condon 2025, p. 6]
The thrust acceleration doesn't appear in the condition for the direction. The law is therefore valid for every known thrust history, also for a vehicle with several stages. Only the two parameters and the burn time change, because they depend on the motion.
[law.6 | normal | Mahajan & Condon 2025, Eq. (21), p. 6; Mahajan & Condon 2025, p. 3]
If the distance along the ground is prescribed, its costate isn't zero any more. Then the tangent is the quotient of two linear functions, and the law is called bilinear. This case occurs for a precise landing or for a return to the launch site after an abort.
[law.7 | key | Mahajan & Condon 2025, Eqs. (21)–(22), p. 6]
In the optimal ascent, the tangent of the pitch angle changes linearly with time. Two numbers describe the complete steering programme. The law needs vacuum, uniform gravity and a free distance along the ground. A prescribed distance leads to the bilinear form.

## aim | 6 · Targeting
[aim.1 | normal | Mahajan & Condon 2025, pp. 6–7]
The form of the law is known, but its numbers aren't. We need the initial tangent, its rate of change and the burn time. These are three unknowns. The target supplies three conditions, the altitude and the two velocity components. In mathematics, this is a boundary value problem.
[aim.2 | normal | -]
A first guess shows the difficulty. We choose an initial angle of forty-five degrees, a small rate of change, and the burn time that the initial acceleration would need for the horizontal speed. The simulated flight ends one hundred kilometres too high. It's also nearly three hundred metres per second too fast.
[aim.3 | normal | -]
The three errors at the end form a vector, which depends on the three unknowns. We want to make it zero. Newton's method is suitable. Each step needs the derivatives of the errors with respect to the unknowns. They are obtained by repeating the simulated flight with slightly changed values.
[aim.4 | normal | -]
The derivatives also have a physical meaning. If the initial angle is one degree larger, the vehicle ends seven kilometres higher and climbs with forty-three metres per second. If the burn is one second longer, it's six metres per second faster. The first unknown mainly controls the altitude, and the burn time mainly controls the speed.
[aim.5 | normal | -]
Three numerical details decide whether the method works. The errors have different units, so scale them to a similar size. The first steps can be much too large, so limit them if the error doesn't decrease. And the integration must be much more accurate than the desired result, otherwise the derivatives contain only numerical noise.
[aim.6 | normal | -]
The solution should then be verified. Fly it with another integrator and a smaller step size, and compare the final state with the target. Repeat the solution from several first guesses. If all of them lead to the same parameters, the result is probably not a coincidence of the starting point.
[aim.7 | key | Mahajan & Condon 2025, pp. 6–7]
Targeting is a system of three equations for the initial tangent, its rate and the burn time. It's solved with Newton's method and simulated flights. Scale the errors, limit the steps, and verify the solution independently.

## loop | 7 · Closed-loop guidance
[loop.1 | normal | Hanson et al. 1995, p. 308]
Until now, the calculation was made once before the launch. In reality, the thrust, the mass and the navigation aren't known exactly. We now examine what happens if the thrust is two percent lower than expected. From here on, the simulation contains the round Moon, and the solution was calculated with this model.
[loop.2 | normal | -]
If the vehicle simply follows the calculated programme, it arrives four kilometres too low. It is also forty-four metres per second too slow, and it descends with twenty metres per second. The lowest point of this orbit would lie almost one hundred kilometres below the surface. The vehicle would hit the Moon.
[loop.3 | normal | Mahajan & Condon 2025, p. 2]
The remedy is to repeat the calculation during the flight. In every cycle, the navigation supplies the present state. From there, the guidance solves the same targeting problem again and gets new values for the angle, the rate and the remaining burn time. The Space Shuttle did this about every two seconds.
[loop.4 | normal | -]
We repeat the calculation every two seconds, although the guidance still assumes the wrong thrust. The burn becomes nine seconds longer. The altitude error is less than one metre, and about one metre per second is missing in the speed. The deviation costs only three kilograms of additional propellant.
[loop.5 | normal | -]
The remaining speed error arises at the end. Shortly before cutoff, the remaining time is so short that small position errors would require very large angles. The parameters are therefore kept constant during the last seconds, in our case for eight seconds. Real systems then end the burn when the measured velocity is reached.
[loop.6 | normal | -]
A small error in the direction is more dangerous than it looks. If the velocity at cutoff points one degree too low or too high, the lowest point of the orbit drops from twenty-five to fourteen kilometres. On the Earth, this can decide whether a satellite remains in orbit. For this reason, the vertical velocity is a target of its own.
[loop.7 | normal | -]
Closed-loop guidance has limits. It corrects deviations only as long as enough propellant and time remain. It relies on the navigation, and an error in the navigated velocity appears directly in the orbit. The margin for propellant is therefore determined with a Monte Carlo simulation, as we did for the rendezvous.
[loop.8 | key | Hanson et al. 1995, p. 308; Mahajan & Condon 2025, p. 2]
Closed-loop guidance solves the targeting problem again in every cycle, starting from the measured state. It corrects errors of the thrust and of the model. Keep the parameters constant shortly before cutoff, and include the navigation error in the analysis.

## round | 8 · Limits of the flat model
[round.1 | normal | Chapman 1958, Eq. (6), p. 11]
The planet isn't flat. If a vehicle moves horizontally over a round planet, a part of gravity is needed to bend its path around the planet. This part is the square of the horizontal speed divided by the distance from the centre. Only the rest pulls the vehicle down.
[round.2 | normal | Vallado, Table D-3, p. 1041]
At five hundred metres per second, this effect is nine percent of the lunar gravity. At one thousand, it's thirty-five percent. At our final speed, it's as large as gravity itself. This is no surprise, because the vehicle is in orbit then and doesn't need any thrust to stay up.
[round.3 | normal | -]
The flat solution therefore pushes upwards too much. If we fly it unchanged over a round Moon, the vehicle ends seventeen kilometres too high and climbs with almost one hundred and ninety metres per second. The solution was optimal, but for the wrong problem.
[round.4 | normal | Mahajan & Condon 2025, p. 2]
Repeating the calculation helps here too. If the flat model is solved again every two seconds, the altitude error shrinks to about sixty metres. But a vertical speed of fourteen metres per second remains, and the vehicle needs twenty-six kilograms more propellant than necessary. The feedback hides the model error, but it doesn't remove its cost.
[round.5 | normal | -]
A small improvement of the model is much more effective. In every cycle, the guidance reduces gravity by the effect of the present speed. Everything else stays the same. The altitude error is then about one metre, the vertical speed is below half a metre per second, and the additional propellant is less than half a kilogram.
[round.6 | normal | Mahajan & Condon 2025, p. 2]
This is the principle of the operational algorithms. They keep the simple steering law and use a better prediction of the final state. In our example, linear tangent steering with the round model needs only a tenth of a kilogram more than the best general steering programme that we found.
[round.7 | normal | -]
How do you decide whether a guidance model is good enough? Compare it with a detailed simulation that the guidance doesn't know. Examine the final errors and also the propellant, because a feedback can produce a perfect final state at a high price. Vary the thrust, the mass and the initial state.
[round.8 | key | Chapman 1958, Eq. (6), p. 11; Mahajan & Condon 2025, p. 2]
Near orbital speed, the flat model overestimates the effective gravity. The steering law remains useful if the prediction contains the round planet and the calculation is repeated. Judge guidance by its final errors and by its propellant.

## recap | Summary
[recap.1 | normal | Hanson et al. 1995, pp. 308–310; Han et al. 2024, §II.A, p. 4]
A launcher first flies through the atmosphere with a small angle of attack and follows an optimised table. Gravity turns the path. Above the atmosphere, closed-loop guidance takes over and aims at the orbit.
[recap.2 | normal | Mahajan & Condon 2025, p. 6]
The optimal steering in vacuum over a flat planet is the linear tangent law. Its two parameters and the burn time follow from three final conditions, which are solved with Newton's method.
[recap.3 | normal | Mahajan & Condon 2025, p. 2]
Repeating the solution in every cycle corrects errors of the thrust and of the model. A better prediction saves propellant. The end of the burn needs special treatment, because the solution becomes very sensitive there.
[recap.4 | normal | -]
In the lesson, you derive both results, and you program the gravity turn, the steering law and the targeting. The next lecture turns to the opposite problem, the powered descent. There, the vehicle must arrive at a prescribed point with zero velocity.
