# m08.L1 Impulsive manoeuvres and delta-v budgets

## open | Introduction
[open.1 | normal | Vallado §6.1, p. 318]
This lecture is about orbital manoeuvres and the velocity changes that they require. A satellite uses its thrusters to correct its orbit after launch, to reach the operational orbit, to maintain it, and to leave it at the end of the mission. The sum of these velocity changes determines the propellant mass.
[open.2 | normal | -]
The velocity change is usually called delta vee. It is a convenient quantity for planning, because it depends only on the orbits and not on the mass or the thruster of the satellite. The propulsion system enters later, when the sum is converted into propellant mass.
[open.3 | normal | -]
This is a central number in the design of every satellite. It decides between chemical and electric propulsion, it defines the size of the tank, and it limits the lifetime. An error in this calculation is expensive, because propellant can't be refilled on almost any satellite.
[open.4 | normal | - | pause]
We assume that you know the orbital elements, the energy of an orbit and Kepler's third law from module three. One result is your own work. You derive the velocity change of the first burn of a Hohmann transfer as a formula, with the two orbit radii.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one explains the model of an instant velocity change, and section two the rocket equation. Section three describes the relation between speed and orbit size. Section four treats the Hohmann transfer, and section five transfers with three burns. Section six is about changes of the orbital plane, section seven about combined burns, and section eight about the complete budget.
[open.6 | key | -]
After this lecture you can calculate transfers between circular orbits and decide where a change of the plane is favourable. You can describe a burn as a vector. You can set up a budget with margins, convert it into propellant mass, and judge when the model of an instant burn isn't valid.

## imp | 1 · Impulsive model
[imp.1 | normal | Vallado §6.3, p. 321]
A thruster accelerates the satellite for some time. In the simplest model, the velocity changes in an instant, and the position remains the same. This is called an impulsive manoeuvre. The complete burn is then described by one point on the orbit and by one velocity change with three components.
[imp.2 | normal | Vallado §6.1, p. 318; Vallado §7.7, p. 499]
A real burn needs time, often several minutes. The error of the model stays small if the satellite covers only a short arc of its orbit during the burn. The final planning of a manoeuvre always uses numerical integration with the real thrust, but the impulsive model gives the design and the first estimate.
[imp.3 | normal | -]
An example is an Earth observation satellite of two hundred kilograms with a thruster of ten newtons. A velocity change of sixteen and a half metres per second needs five and a half minutes. This is six percent of the orbital period, so the impulsive model is suitable for the planning.
[imp.4 | normal | -]
With an electric thruster of fifteen millinewtons, the situation is different. For thirty-three metres per second, the thruster must operate for one hundred and twenty-two hours. The satellite slowly follows a spiral through many revolutions. Such transfers need a model with continuous thrust, which isn't part of this lecture.
[imp.5 | normal | -]
Large satellites have the same problem. A satellite of two point nine tonnes with an engine of four hundred newtons needs two point four hours for the burn at the apogee of its transfer orbit. If this burn is planned as an impulse, the lowest point of the final orbit is one thousand four hundred and fifty kilometres too low.
[imp.6 | normal | -]
The usual solution is to divide the manoeuvre. With three shorter burns at three successive passages of the apogee, the error falls to forty-two kilometres. Between the burns, the orbit is determined again and the next burn is corrected. The disadvantage is a longer transfer.
[imp.7 | key | Vallado §7.7, p. 499]
An impulsive manoeuvre changes the velocity instantly and keeps the position. The model is valid if the burn is short in comparison with the orbital period. Always calculate the burn duration first, then decide which model is suitable.

## rocket | 2 · Rocket equation
[rocket.1 | normal | Vallado §6.7.1, p. 373]
The rocket equation connects the velocity change with the mass. The velocity change is the effective exhaust velocity multiplied by the natural logarithm of the mass ratio. The mass ratio is the mass before the burn divided by the mass after the burn. The equation is ideal, it contains no losses.
[rocket.2 | normal | Vallado Example 6-13, p. 388]
The exhaust velocity is usually given as the specific impulse in seconds, multiplied by the standard gravity of the Earth. For our examples we assume two hundred and twenty seconds for a simple chemical thruster, three hundred and twenty for a large chemical engine, and one thousand five hundred for an electric thruster.
[rocket.3 | normal | -]
The figure shows the propellant for a satellite with a dry mass of one tonne and a chemical engine. One kilometre per second requires three hundred and seventy-five kilograms. Two kilometres per second require almost nine hundred, and four more than two and a half tonnes. The mass grows exponentially.
[rocket.4 | normal | -]
The reason is simple. The propellant for the last burn must be accelerated by all earlier burns. Every additional kilogram of dry mass therefore also needs additional propellant, and this propellant needs a larger tank. A mass increase late in a project is felt several times.
[rocket.5 | normal | -]
A high exhaust velocity reduces the propellant mass, but the thrust of such systems is low for a given electrical power. The selection is therefore a compromise between mass, transfer time and power. A small satellite that accepts a transfer of some weeks can save most of the propellant.
[rocket.6 | normal | -]
The equation also defines the order of the calculation. First add the velocity changes of all manoeuvres. Then convert the sum into a mass once, starting with the dry mass at the end of the mission. Different thrusters are treated one after the other, from the last burn to the first.
[rocket.7 | key | Vallado §6.7.1, p. 373]
The rocket equation converts a velocity change into a mass ratio. Because of the logarithm, the propellant mass increases exponentially with the velocity change. A higher specific impulse reduces the propellant, but usually also the thrust, and the manoeuvres take longer.

## speed | 3 · Speed and orbit size
[speed.1 | normal | Vallado §1.3.3, p. 27, Eq. (1-22)]
All transfers in this lecture use one equation. It is called the vis-viva equation and follows from the conservation of energy. It gives the speed on an orbit from the present distance and the semi-major axis. No other orbital element is necessary.
[speed.2 | normal | Vallado §6.3, p. 320]
For a circular orbit, the distance equals the semi-major axis, and the speed decreases with the square root of the distance. The figure shows two values. At an altitude of five hundred and sixty kilometres the speed is seven point five eight kilometres per second, and in the geostationary orbit three point zero seven.
[speed.3 | normal | -]
What does a small burn along the velocity do? The satellite is still at the same point, but its energy has increased. The orbit passes through the point of the burn again after each revolution. The largest change of the altitude occurs on the opposite side of the orbit.
[speed.4 | normal | -]
A numerical value is useful for daily work. In our low orbit, one metre per second along the velocity raises the opposite side by three point seven kilometres. The semi-major axis increases by half of this value. The same burn against the velocity lowers the opposite side by the same amount.
[speed.5 | normal | -]
The period changes as well. The same metre per second makes one revolution two point three seconds longer. After one day, the satellite is about two hundred and sixty kilometres behind its old position along the orbit. Operators use this effect to distribute satellites of a constellation, with very little propellant.
[speed.6 | normal | -]
The other two directions have different effects. A burn perpendicular to the orbital plane rotates the plane. A radial burn changes the shape of the orbit, but hardly its energy. For a change of the altitude, the direction along the velocity is therefore the efficient one.
[speed.7 | key | Vallado §1.3.3, p. 27, Eq. (1-22)]
The vis-viva equation gives the speed from distance and semi-major axis. A burn along the velocity changes the energy and moves mainly the opposite side of the orbit. A small burn also changes the period, and the effect along the orbit grows every day.

## hoh | 4 · Hohmann transfer
[hoh.1 | normal | Vallado §6.3.1, p. 322]
The most important transfer connects two circular orbits in the same plane. The satellite leaves the first orbit on an ellipse, which touches both circles. It is named after Walter Hohmann, who published it in nineteen twenty-five. Both burns are tangential, so no thrust is used to change the direction.
[hoh.2 | normal | Vallado §6.3.1, p. 323, Eq. (6-3)]
The ellipse is easy to determine. Its lowest point lies on the inner circle, and its highest point on the outer circle. The semi-major axis is therefore the mean of both radii. With this value, the vis-viva equation gives the speed of the transfer orbit at both ends.
[hoh.3 | normal | Vallado §6.3.1, p. 323, Fig. 6-4]
The first burn increases the speed from the circular value to the value of the ellipse at its lowest point. At the highest point, the satellite is slower than a satellite on the outer circle. A second burn, again along the velocity, closes this difference and makes the orbit circular.
[hoh.4 | normal | Vallado §6.3.1, p. 323, Eq. (6-3)]
Between the burns, the satellite flies without thrust for half a revolution. The transfer time is half the period of the ellipse. It can't be selected freely. If the satellite has to arrive at a certain point of the outer orbit, it must wait for the right moment to start.
[hoh.5 | normal | -]
We raise our Earth observation satellite from five hundred to five hundred and sixty kilometres. Each burn requires sixteen and a half metres per second, together thirty-three. The transfer takes forty-eight minutes. For such small changes, both burns are nearly equal.
[hoh.6 | normal | -]
One detail surprises many engineers. Both burns accelerate the satellite, but its final speed is lower than before, by thirty-three metres per second. On the way up, the satellite loses more speed than the burns add. The energy of the orbit has nevertheless increased.
[hoh.7 | normal | -]
A second example is a navigation satellite. It starts from a parking orbit at three hundred kilometres and goes to a radius of twenty-nine thousand six hundred kilometres. The burns are two point one four and one point four four kilometres per second. The transfer takes three point four hours.
[hoh.8 | normal | Vallado §6.3.1, p. 323, Fig. 6-4]
Of all transfers with two burns between these circles, the Hohmann transfer needs the smallest velocity change. The way down has the same cost as the way up, with both burns against the velocity. Faster transfers are possible, but they need more propellant. They are the topic of the next lecture.
[hoh.9 | key | Vallado §6.3.1, pp. 322–323]
The Hohmann transfer uses half an ellipse that touches both circular orbits. It has two tangential burns and is the cheapest transfer with two burns. The transfer time is fixed, so the start must be planned if the arrival position is important.

## three | 5 · Transfers with three burns
[three.1 | normal | Vallado §6.3.1, pp. 323–324, Fig. 6-5]
A transfer with three burns can be cheaper, although it looks like a detour. The first burn leads to a point far outside the target orbit. There, the second burn raises the lowest point of the orbit to the target radius. The third burn slows the satellite down on the target circle.
[three.2 | normal | -]
The advantage comes from the second burn. Far away from the Earth the satellite is slow, and a small velocity change moves the opposite side by a large distance. This saving must be larger than the additional cost of the first and the third burn.
[three.3 | normal | Vallado §6.3.2, p. 330]
The result depends on the ratio of the final to the initial radius. Below eleven point nine four, the Hohmann transfer is always better. Above fifteen point five eight, the transfer with three burns can be better, if the far point is distant enough. Between these values, a detailed comparison is necessary.
[three.4 | normal | -]
We compare both for a ratio of twenty, starting at an altitude of five hundred kilometres. The Hohmann transfer needs four point zero seven kilometres per second and one point one days. With three burns and a far point at sixty times the initial radius, it is three point nine six, but nearly fourteen days.
[three.5 | normal | -]
For the usual orbits around the Earth this case doesn't occur. The ratio from a low orbit to the geostationary orbit is only six point three. The situation is different if the plane must be changed by a large angle, because the change is cheap at the far point. The next section explains why.
[three.6 | key | Vallado §6.3.2, p. 330]
A transfer with three burns uses the low speed at a distant point. For two orbits in the same plane, it is only useful above a radius ratio of about twelve. The saving is small, and the transfer takes much longer.

## plane | 6 · Plane changes
[plane.1 | normal | Vallado §6.4.2, p. 343]
Now we change the orientation of the orbit but not its size. The velocity before and after the burn has the same magnitude, but a different direction. Both vectors and the velocity change form a triangle with two equal sides. The angle between them is the angle of the plane change.
[plane.2 | normal | Vallado §6.4.2, p. 343, Eq. (6-19)]
For a circular orbit, the triangle gives a simple formula. The velocity change is twice the speed multiplied by the sine of half the angle. For an angle of sixty degrees, it is as large as the complete orbital speed. Even small changes are expensive in a low orbit.
[plane.3 | normal | -]
In our orbit at five hundred and sixty kilometres, one degree of inclination costs one hundred and thirty-two metres per second. This is four times the cost of the transfer that raised the altitude by sixty kilometres. An error of only one tenth of a degree after launch costs thirteen metres per second.
[plane.4 | normal | Vallado §6.4.2, p. 343]
The cost is proportional to the speed. Therefore the plane is changed where the satellite is slow. In a transfer orbit to the geostationary altitude, a change of six degrees costs more than one thousand metres per second at the lowest point, but only one hundred and sixty-eight at the highest.
[plane.5 | normal | Vallado §6.4.2, p. 342, Fig. 6-10]
The position of the burn is also restricted. The satellite is at the same point before and after the burn, so this point must lie on both orbits. If only the inclination has to change, the old and the new orbit intersect at the equator. The burn must therefore take place at a node.
[plane.6 | normal | -]
Often it is better to avoid the burn. The launcher can deliver the satellite directly into the correct plane. The ascending node can also be moved without propellant. The satellite waits at a slightly different altitude, and the flattening of the Earth rotates its orbit at a different rate, as module four explains.
[plane.7 | key | Vallado §6.4.2, pp. 342–343]
A plane change rotates the velocity vector. Its cost is proportional to the speed and to the angle, if the angle is small. Change the plane at the slowest point, use natural drift where possible, and avoid large changes in a low orbit.

## comb | 7 · Combined burns
[comb.1 | normal | Vallado §6.5, p. 350]
Many missions need a new altitude and a new plane. At the highest point of the transfer orbit, the satellite must be accelerated to the circular speed, and its velocity must be rotated. Both can be done with one burn, and one combined burn always needs less than two separate ones.
[comb.2 | normal | Vallado §6.5.1, p. 352, Eq. (6-31)]
The reason is the triangle of the vectors. The initial velocity and the required velocity have different lengths, and the angle of the plane change lies between them. The law of cosines gives the third side. This side is shorter than the detour over any intermediate velocity.
[comb.3 | normal | -]
Our example is a communications satellite on a transfer orbit with an inclination of six degrees. Making the orbit circular requires one thousand four hundred and seventy-two metres per second, and the separate plane change one hundred and sixty-eight. The combined burn requires one thousand four hundred and ninety.
[comb.4 | normal | -]
The plane change therefore costs only eighteen metres per second in addition to the circular orbit. For a dry mass of one thousand eight hundred kilograms, the combined burn saves one hundred and forty-one kilograms of propellant. In the geostationary orbit, the same propellant gives two hundred and thirty-seven metres per second for station keeping.
[comb.5 | normal | Vallado §6.5.1, p. 354, Table 6-3]
Can the first burn also take a part of the plane change? The optimum places about five to ten percent of the angle into the first burn. In the examples of Vallado, this saves between five and sixty-two metres per second. For large angles, a transfer with a far point can also become cheaper.
[comb.6 | normal | Vallado §6.3, p. 321, Eq. (6-2)]
For flight software, a burn is always a vector. First determine the velocity that the satellite must have after the burn, at the same position. Then subtract the present velocity. This rule is valid for every manoeuvre, for changes of altitude, of the plane, and for any combination.
[comb.7 | normal | Vallado §6.3, p. 320]
The vector also defines the attitude. In our example, the thrust is directed twelve degrees away from the velocity. The satellite must turn its engine into this direction before the burn, and the coordinate system of the vector must be agreed with the attitude control. A wrong sign or a wrong frame destroys the mission.
[comb.8 | key | Vallado §6.5, pp. 350–352]
Combine a change of the plane with a change of the speed whenever possible. The velocity change is the difference between the required and the present velocity vector. Its magnitude determines the propellant, and its direction determines the attitude of the satellite.

## budget | 8 · Delta-v budget
[budget.1 | normal | Vallado §11.2, p. 851]
The budget collects all velocity changes of a mission in one table. It starts with the separation from the launcher and ends with the disposal of the satellite. For each manoeuvre it contains a nominal value, the assumption behind it, and a margin.
[budget.2 | normal | -]
The table shows our Earth observation satellite. The correction of the launcher errors requires sixteen metres per second, and raising the orbit thirty-three. We assume forty-five for the maintenance during five years and five for collision avoidance. Lowering the orbit at the end requires eighty-seven. The sum is one hundred and eighty-six.
[budget.3 | normal | -]
The largest entry is the disposal. It lowers the perigee to two hundred and fifty kilometres, so that the atmosphere removes the satellite quickly. This propellant must be reserved until the end. An operator who uses it for a longer mission can't fulfil the disposal requirement any more.
[budget.4 | normal | -]
With a margin of ten percent, the total is two hundred and five metres per second. For a dry mass of one hundred and eighty kilograms and a specific impulse of two hundred and twenty seconds, this requires about eighteen kilograms of propellant. The electric thruster needs only two and a half, but it must operate for twenty-eight days.
[budget.5 | normal | -]
The margin covers execution errors. If the disposal burn is one percent too small, the perigee is three kilometres too high. If its direction is wrong by one degree, the loss along the orbit is negligible, but one and a half metres per second act sideways. The last lecture of this module quantifies such errors with a Monte Carlo analysis.
[budget.6 | normal | -]
Some consumers are easily forgotten. The attitude control needs propellant if it uses thrusters. A small amount remains in the tank and in the pipes. Leakage and the uncertainty of the measurement of the remaining propellant are also part of the budget. They are usually given as masses, not as velocity changes.
[budget.7 | normal | -]
The budget is used during the whole mission. After each manoeuvre, the orbit determination shows the velocity change that was really achieved. The thruster model is corrected with this result, the remaining propellant is calculated, and the budget is updated. The remaining lifetime is a result of this process.
[budget.8 | normal | -]
Verify the plan with a numerical simulation. It uses the real thrust and mass, the flattening of the Earth and the atmosphere. Compare the orbit after the burn with the impulsive solution. Differences must be explained by the burn duration or by a known disturbance.
[budget.9 | key | Vallado §11.2, p. 851]
A budget lists each manoeuvre with an assumption and a margin. Include the disposal from the beginning. Convert the sum into a mass, check the burn durations, and update the budget after each manoeuvre with the measured result.

## recap | Summary
[recap.1 | normal | Vallado §7.7, p. 499; Vallado §6.7.1, p. 373]
The impulsive model describes a burn as an instant change of the velocity vector. It is valid for short burns. The rocket equation converts the velocity change into propellant, and the mass grows exponentially.
[recap.2 | normal | Vallado §6.3.1, p. 323; Vallado §6.3.2, p. 330]
Between two circular orbits in one plane, the Hohmann transfer is the cheapest solution with two burns. Three burns are only useful for very large ratios of the radii or for large plane changes.
[recap.3 | normal | Vallado §6.4.2, p. 343; Vallado §6.5, p. 350]
Change the plane where the satellite is slow, and combine this with a change of the speed. The burn vector is the required velocity minus the present velocity. It also defines the attitude.
[recap.4 | normal | -]
In the lesson you program the transfers, the plane change and the burn vectors, and you compare two ways to the geostationary orbit. The next lecture treats Lambert's problem, the transfer between two given positions in a given time.
