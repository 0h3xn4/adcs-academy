# m09.L2 Powered descent guidance

## open | Introduction
[open.1 | normal | Malyuta Survey §3.1, p. 30]
This lecture is about powered descent guidance. It covers the last few kilometres of a landing, in which a vehicle must reach a prescribed point on the surface with a prescribed velocity. The engine is the only means to do this. Typical applications are landings on the Moon and on Mars, and the return of rocket stages.
[open.2 | normal | -]
The task differs from the ascent in one important respect. The orbit could be entered at any point along the ground, but a lander needs all components of the position and of the velocity. The engine must be throttled for this, so the guidance now commands the direction and the magnitude of the thrust.
[open.3 | normal | Everett & Iyer 2020, pp. 1–3]
There is a solution in closed form. It calculates the commanded acceleration from the present state, the target and the remaining time with a few multiplications. Laws of this kind guided the Apollo landings, and they are still considered for new vehicles, because they are simple, robust and nearly optimal in propellant.
[open.4 | normal | - | pause]
We assume that you know the ascent guidance of the last lecture, the integral of the thrust acceleration as a measure of the propellant, and feedback control. Two derivations are left to you. They supply the numerical coefficients of the two guidance laws that we discuss.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one describes the phases of a landing. Section two defines the model. Section three introduces the zero-effort errors, and section four the guidance law with minimum energy. Section five uses it as feedback. Section six prescribes the final attitude. Section seven selects the time-to-go, and section eight examines the constraints.
[open.6 | key | -]
After this lecture you can describe the landing problem with two error vectors and explain the structure of the guidance law. You can explain why it works as feedback, and what happens shortly before the end. You can select the time-to-go, and you can name the constraints that the law doesn't guarantee.

## phase | 1 · Phases of a landing
[phase.1 | normal | Kraft et al. 1970, p. 2; NASA TN D-6846, pp. 8–10]
The descent of Apollo eleven is a good example of the structure. It was divided into three phases with different objectives. The braking phase reduced the orbital velocity efficiently. The approach phase gave the crew a view of the landing area. The landing phase brought the vehicle to the surface.
[phase.2 | normal | NASA TN D-6846, Table I, p. 9]
The planned numbers show the proportions. The braking phase began at an altitude of about fifteen kilometres and ended after eight and a half minutes at a little more than two kilometres. It needed almost eighty percent of the total velocity change. The approach phase took one minute and forty seconds.
[phase.3 | normal | NASA TN D-6846, p. 8]
During most of the braking phase the engine ran at maximum thrust, because this is efficient. In the last two minutes it was throttled. Only then could the guidance control the final position and velocity and remove the deviations that had accumulated.
[phase.4 | normal | Kraft et al. 1970, pp. 2–3; NASA TN D-6846, p. 7]
Braking and approach used the same guidance law. Only the targets were different. When the remaining time to the target of the braking phase had decreased to sixty seconds, the computer loaded the targets of the approach phase. A complex trajectory was therefore composed of simple segments.
[phase.5 | normal | -]
We examine one such segment, the approach. The target of the segment is called a gate. It lies slightly above the landing site, and the vehicle must pass it with a small downward velocity. A simpler law then controls the vertical descent to the surface.
[phase.6 | key | Kraft et al. 1970, pp. 2–3]
A landing consists of phases with their own objectives. The same guidance law can be used for several phases if every phase has suitable targets. The target contains a position, a velocity and the time at which they shall be reached.

## model | 2 · Model
[model.1 | normal | Malyuta Survey §3.1, Eq. (59b), p. 31]
The coordinate system is fixed to the landing site. The first two axes are horizontal, and the third axis points upwards. At this scale the ground is flat, and gravity is a constant vector. We neglect the atmosphere, which is exact for the Moon and an approximation for Mars.
[model.2 | normal | Malyuta Survey §3.1, Eq. (59b), p. 31]
The vehicle is a point mass. Its acceleration is the sum of the thrust acceleration and gravity. The guidance commands the thrust acceleration, that is, the thrust divided by the mass. The equation is then linear, and the mass doesn't appear in it. The thrust follows afterwards by multiplying with the present mass.
[model.3 | normal | NASA TN D-6846, p. 7]
The attitude isn't part of the model, but it isn't independent either. The engine is fixed to the vehicle apart from a small gimbal angle. The direction of the commanded acceleration therefore determines the attitude of the lander. Its magnitude determines the throttle setting.
[model.4 | normal | -]
Our example is an uncrewed cargo lander on the Moon. The segment begins at an altitude of two thousand four hundred metres and a horizontal distance of three thousand two hundred metres. The lander approaches with eighty metres per second and descends with fifty-five metres per second.
[model.5 | normal | -]
The gate lies twenty-five metres above the landing site, and the vehicle passes it with a downward velocity of one metre per second. The mass is four tonnes, and the engine delivers at most twenty kilonewtons. The largest thrust acceleration is therefore five metres per second squared, about three times the lunar gravity.
[model.6 | normal | Vallado Eq. (6-42), p. 373]
The propellant is measured by the velocity change, which is the integral of the magnitude of the thrust acceleration over time. It isn't the difference between the initial and the final velocity. Thrust that only holds the vehicle against gravity also counts, although the velocity doesn't change.
[model.7 | key | Malyuta Survey §3.1, Eq. (59), p. 31]
The state is a position and a velocity relative to the landing site. The command is the thrust acceleration, and gravity is constant. The initial state, the final state and the flight time are given. The attitude follows from the command.

## zero | 3 · Zero-effort errors
[zero.1 | normal | Malyuta Survey §3.1, Eq. (61), pp. 31–32]
What has to be corrected? The natural answer is the difference between the present state and the target. But the vehicle moves, and gravity acts on it. A more useful question is where the vehicle would be at the final time if the engine delivered no thrust from now on.
[zero.2 | normal | Malyuta Survey §3.1, Eq. (61a), pp. 31–32]
This prediction is a simple ballistic trajectory. The difference between the target position and the predicted position is called the zero-effort miss. It's a vector that tells how far and in which direction the vehicle would miss the target without any effort.
[zero.3 | normal | Malyuta Survey §3.1, Eq. (61b), p. 32]
The same comparison is made for the velocity. The target velocity minus the predicted velocity is the zero-effort velocity error. Gravity also changes the velocity during the remaining time, and this effect is included in the prediction.
[zero.4 | normal | -]
In our example, the lander without thrust would hit the ground after thirty seconds. The prediction for the full flight time of fifty-seven and a half seconds is therefore only a mathematical point. It lies one thousand four hundred metres beyond the target and almost three and a half kilometres below it.
[zero.5 | normal | -]
The two vectors contain all information that the guidance needs. If both are zero, the vehicle reaches the target without thrust. Gravity, the present velocity and the target are already considered. A law that uses only these vectors commands nothing that would happen anyway.
[zero.6 | normal | -]
The time-to-go appears in both vectors, and it has a strong influence. The effect of gravity on the position grows with the square of this time. An error in the assumed time therefore changes the command immediately. We'll come back to the selection of the time in section seven.
[zero.7 | key | Malyuta Survey §3.1, Eq. (61), pp. 31–32]
The zero-effort miss and the zero-effort velocity error are the errors at the final time without further thrust. They follow from a ballistic prediction. They contain the state, the target, gravity and the time-to-go.

## law | 4 · Minimum-energy guidance
[law.1 | normal | Malyuta Survey §3.1, Eq. (59), p. 31]
Many thrust profiles lead to the target. We need a criterion to choose one of them. The classical choice is the integral of the squared acceleration. It avoids large commands, and it's called minimum energy or minimum control effort. The flight time is fixed at first.
[law.2 | normal | Malyuta Survey §3.1, p. 32; Everett & Iyer 2020, p. 2]
The solution has a simple form. Each component of the thrust acceleration is a linear function of time. The velocity is then a quadratic function, and the position is a polynomial of third degree. Because of this, the method belongs to the family of polynomial guidance.
[law.3 | normal | Everett & Iyer 2020, p. 2]
A linear function has two coefficients, the initial value and the slope. There are also two conditions for each axis, the final position and the final velocity. The coefficients therefore follow from two linear equations. No iteration is necessary, and the three axes can be calculated separately.
[law.4 | normal | Malyuta Survey §3.1, Eq. (60), p. 31]
We need only the value at the present time, because this is the command. It can be written with the two zero-effort errors. The first term is the miss divided by the square of the time-to-go. The second term is the velocity error divided by the time-to-go. Each term has a constant numerical coefficient, which you derive in the lesson.
[law.5 | normal | Malyuta Survey §3.1, Eq. (60), p. 31]
This law is known as E-guidance. It has the structure of a controller with a proportional and a derivative term. The difference is that its gains aren't constant. They increase as the time-to-go decreases, because the same error must be removed in a shorter time.
[law.6 | normal | -]
The result for our lander is a smooth trajectory. The thrust is small at the beginning and grows towards the end. The direction of the thrust also changes continuously. At the gate, it's inclined by thirty-seven degrees from the vertical, because the lander is still reducing its horizontal speed.
[law.7 | normal | Everett & Iyer 2020, p. 3; Malyuta Survey §3.1, p. 32]
Minimum energy isn't minimum propellant. The propellant depends on the magnitude of the acceleration, not on its square. In our example, the law needs a velocity change of one hundred and seventy metres per second. A numerical optimisation with the same thrust limit finds one hundred and sixty-five. The simple law costs about three percent more.
[law.8 | key | Malyuta Survey §3.1, pp. 31–32]
Minimum energy with a fixed time gives a linear acceleration profile. The present command is a combination of the zero-effort miss and the zero-effort velocity error with gains that depend on the time-to-go. It's not optimal in propellant, but it's close.

## loop | 5 · Feedback in flight
[loop.1 | normal | Malyuta Survey §3.1, p. 31]
The profile could be calculated once and stored. Explicit guidance does something better. In every cycle, it calculates both errors again from the present state and applies only the first moment of the new profile. The law becomes a feedback law without additional design.
[loop.2 | normal | -]
Without disturbances, both methods give the same trajectory. The reason is that the rest of an optimal profile is again optimal for the remaining problem. You verify this property in the lesson with your own program. It's also an excellent test, because any mistake in the law destroys the agreement.
[loop.3 | normal | NASA TN D-6846, pp. 4 and 8]
Disturbances are the normal case. The altitude above the ground is a typical example. Navigation with inertial sensors has no information about the terrain, and a radar measures the true altitude only when the surface is close enough. Then the estimated altitude changes suddenly.
[loop.4 | normal | -]
We simulate this. After twenty seconds, the radar shows that the lander is sixty metres lower than assumed. If it follows the stored profile, it misses the gate by sixty metres and hits the ground. With the feedback law, it reaches the gate exactly, and the additional propellant is negligible.
[loop.5 | normal | -]
The time of the correction is decisive. If the same information arrives only seven and a half seconds before the gate, the commanded acceleration jumps from four point four to more than ten metres per second squared. This is twice the capability of the engine. The law is correct, but it can't be executed.
[loop.6 | normal | NASA TN D-6846, p. 6]
For a position error, the command is proportional to one divided by the square of the time-to-go. With half of the time, the same error needs four times the acceleration. At zero, the command becomes infinite. Even the noise of a good navigation then produces large and useless commands.
[loop.7 | normal | NASA TN D-6846, p. 6; Kraft et al. 1970, pp. 2–3]
The law must therefore end before the time-to-go reaches zero. Apollo placed the target so that the desired conditions were reached earlier. After that, another mode took over. It controlled only the velocity, for a vertical descent at constant speed. This mode has no position target and no singularity.
[loop.8 | key | Malyuta Survey §3.1, p. 31; NASA TN D-6846, p. 6]
Explicit guidance repeats the calculation from the present state in every cycle and thereby corrects disturbances. The gains grow as the end approaches. Corrections must come early, and the law must be replaced before the time-to-go becomes zero.

## final | 6 · Final attitude
[final.1 | normal | Everett & Iyer 2020, p. 3]
The linear profile has a disadvantage. Its final acceleration is a result, not a condition. The attitude at the end can't be chosen. In our example, the lander would arrive with an inclination of thirty-seven degrees. For a vertical descent, it should already be upright.
[final.2 | normal | Malyuta Survey §3.1, p. 32; NASA TN D-6846, p. 6]
Apollo guidance solved this with one additional condition for each axis, the acceleration at the final time. An additional condition needs an additional coefficient. The acceleration profile becomes quadratic, and the position becomes a polynomial of fourth degree.
[final.3 | normal | Malyuta Survey §3.1, p. 32; Everett & Iyer 2020, p. 3]
The structure remains the same. The command contains the zero-effort miss, the zero-effort velocity error and now the desired final acceleration. The coefficients are different. If the final acceleration points exactly upwards and is slightly larger than gravity, the lander arrives in an upright attitude.
[final.4 | normal | NASA TN D-6846, pp. 6–7 and 10]
For Apollo, this freedom had a second purpose. The targets of the approach phase were chosen so that the crew could see the landing site through the window during the whole phase. The guidance also displayed the angle at which the site appeared, and the commander could shift the target with the hand controller.
[final.5 | normal | Everett & Iyer 2020, p. 3]
The additional condition isn't free. With the best flight time for this law, our lander needs one hundred and eighty-eight metres per second instead of one hundred and seventy. This is eleven percent more. The quadratic law doesn't minimise a simple cost function. It's chosen because of its final attitude.
[final.6 | normal | Everett & Iyer 2020, p. 4]
Both laws belong to one family. The gain of the zero-effort miss can be used as a free parameter. One value gives the linear profile, another one the quadratic profile, and values between them give a compromise between propellant and final attitude. This parameter is selected with simulations.
[final.7 | key | Malyuta Survey §3.1, p. 32; Everett & Iyer 2020, p. 3]
A condition for the final acceleration fixes the final attitude. The profile becomes quadratic, and the structure of the law remains. The price is additional propellant. A free gain allows a compromise.

## time | 7 · Time-to-go
[time.1 | normal | Malyuta Survey §3.1, Eq. (59), p. 31]
So far, the flight time was given. In reality, it's a free parameter of the design, and its influence is large. We calculate the profile for many flight times and record two numbers for each of them, the velocity change and the largest acceleration.
[time.2 | normal | -]
A short flight needs a strong engine. For thirty-five seconds, the largest acceleration is almost fifteen metres per second squared, three times the available value. The velocity change is also high, because the lander is first accelerated towards the target and must then brake even harder.
[time.3 | normal | -]
A long flight wastes propellant in another way. The engine must carry the weight of the vehicle for the whole time. For one hundred seconds, the acceleration is moderate, but the velocity change is two hundred and thirty-one metres per second. Every additional second costs about one and a half metres per second.
[time.4 | normal | -]
Between them lies a minimum. In our example, it's at fifty-two seconds and one hundred and sixty-seven metres per second. But the largest acceleration there is more than six metres per second squared, and the engine delivers only five. The minimum of the propellant isn't feasible.
[time.5 | normal | -]
The best feasible flight time lies on the thrust limit, at fifty-seven and a half seconds. It costs only three metres per second more than the minimum. The curve is flat, so a few additional seconds are cheap. A real design uses them as a margin for disturbances.
[time.6 | normal | -]
How is the largest acceleration found? The profile is a linear function of time, but the engine sees the magnitude of the vector. Check the magnitude over the complete flight, not only at the beginning. The velocity change also needs the integral of the magnitude, and not of the separate components.
[time.7 | normal | Everett & Iyer 2020, p. 4]
In flight, there are several methods. The time can be calculated once from an optimality condition and then counted down. It can be determined before the flight with simulations and loaded as a parameter. In both cases, the guidance must also work for other initial states than the planned one.
[time.8 | key | Everett & Iyer 2020, p. 4]
A short flight time exceeds the thrust limit, and a long one wastes propellant. Select the time with the least velocity change that respects the limit along the complete profile. Because the minimum is flat, a margin costs little.

## limits | 8 · Constraints
[limits.1 | normal | Malyuta Survey §3.1, p. 32]
The laws of this lecture satisfy the final conditions, but they know no other constraints. Closed solutions can't handle most operational constraints. They must be checked afterwards for every trajectory. Three of them are especially important, the lower thrust limit, the ground and the attitude.
[limits.2 | normal | NASA TN D-6846, p. 4]
A large rocket engine can't be throttled to arbitrarily small thrust. The engine of Apollo could be throttled between ten and sixty percent, or it ran at maximum thrust. Assume that our engine needs at least forty percent. This is two metres per second squared.
[limits.3 | normal | -]
Our profile violates this limit. At the beginning, the commanded acceleration is only one point two metres per second squared, and it remains below the limit for fifteen seconds. The real engine would brake too much. The feedback would correct the consequences, but the propellant and the trajectory would change.
[limits.4 | normal | Kraft et al. 1970, p. 3]
The ground becomes a problem when the landing site is changed. A camera may detect a rock at the planned position, and the target is moved. If it's moved three hundred metres further away with twenty-five seconds left, and the flight time is selected again, the additional velocity change is nine metres per second. With fifteen seconds left, it's sixteen.
[limits.5 | normal | Kraft et al. 1970, p. 3]
A shift towards the vehicle is much harder, because the lander must stop earlier. With fifteen seconds left and the same thrust limit, the best remaining flight time is three times as long, and the velocity change increases by fifty-eight metres per second. During Apollo, too, it was easier to land further away than closer.
[limits.6 | normal | -]
There is another problem. The calculated trajectory for this short target passes seventeen metres below the surface before it rises to the gate. The final conditions are satisfied, but the vehicle is lost. The polynomial doesn't know that the ground exists.
[limits.7 | normal | -]
Every new target therefore needs a check before it's accepted. Calculate the complete trajectory, compare the thrust with both limits, and compare the altitude with the terrain. If a check fails, try another flight time or reject the target. This calculation is cheap, because the trajectory is a polynomial.
[limits.8 | normal | Malyuta Survey §3.1, pp. 32–33]
For precise landings with little propellant, this procedure isn't sufficient. The constraints should be part of the optimisation itself. The next lecture formulates the landing as a convex problem that contains the thrust limits and a safe approach cone, and it can be solved on board.
[limits.9 | key | Malyuta Survey §3.1, p. 32]
Polynomial guidance guarantees the final state, but not the thrust limits, the clearance to the ground or the attitude during the flight. Check them for every new target. If the constraints determine the trajectory, use numerical optimisation.

## recap | Summary
[recap.1 | normal | Malyuta Survey §3.1, pp. 31–32]
The zero-effort miss and the zero-effort velocity error describe what remains to be corrected. The minimum-energy law combines them with gains that depend on the time-to-go. The result is a linear acceleration profile.
[recap.2 | normal | NASA TN D-6846, p. 6; Everett & Iyer 2020, p. 3]
As feedback, the law corrects disturbances, but it must end before the time-to-go becomes zero. A quadratic profile also fixes the final attitude of the lander, and it needs more propellant.
[recap.3 | normal | Everett & Iyer 2020, p. 4; Malyuta Survey §3.1, p. 32]
The time-to-go is a compromise between the thrust limit and the propellant. All other constraints have to be checked separately for every trajectory, especially after a change of the landing site.
[recap.4 | normal | -]
In the lesson you derive the coefficients of both laws and program the profile, the velocity change and the selection of the flight time. The next lecture treats the fuel-optimal landing with convex optimisation, in which the constraints are part of the problem.
