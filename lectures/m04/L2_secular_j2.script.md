# m04.L2 Secular J2 effects and Sun-synchronous orbits

## open | Introduction
[open.1 | normal | Vallado §9.6.1, p. 647]
The previous lecture computed the motion under the J two term with a numerical propagator. This lecture describes the same motion analytically. The result is a small set of formulas for the slow rotation of the orbital plane and of the perigee. They are the basis for the design of sun-synchronous orbits, constellations and communication orbits.
[open.2 | normal | -]
A propagator gives a position for each time, but it doesn't answer a design question directly. Typical questions are the inclination that keeps the lighting of the images constant, or the distance between two orbital planes after three months. A numerical search needs many long propagations. A formula gives a first answer in one line, and it shows which parameter matters.
[open.3 | normal | -]
The effect isn't small. In a circular orbit at five hundred and fifty kilometres with an inclination of fifty-three degrees, the plane rotates by four and a half degrees per day. After eighty days it has made one full turn. Every mission plan for more than a few days has to include this rotation.
[open.4 | normal | - | pause]
The model is limited to the J two term and to the first order. Higher terms of the gravity field, drag, the Sun and the Moon are neglected, except in two places that are marked. The formula for the rate of the node and the condition for the sun-synchronous inclination aren't shown. Their derivation is your task.
[open.5 | normal | - | pause]
The lecture has eight sections. We define osculating and mean elements, and we average the potential of the J two term over one revolution. Then we treat the motion of the node, the sun-synchronous orbit, and the choice and maintenance of its inclination. The last sections treat the perigee, frozen orbits, and the measurement of secular rates.
[open.6 | key | -]
After this lecture you can distinguish osculating and mean elements, compute the secular rates of an orbit, design a sun-synchronous orbit, explain the critical inclination and the frozen orbit, and verify the rates with a numerical propagation.

## osc | 1 · Osculating and mean elements
[osc.1 | normal | Vallado §9.2, p. 616]
Each position and velocity can be converted to orbital elements with the formulas of the two-body problem. The result is the set of osculating elements. They describe the orbit that the satellite would follow if all perturbations were removed at this instant. In a perturbed orbit, a different set belongs to every instant.
[osc.2 | normal | -]
The plot shows the osculating right ascension of the ascending node for our reference orbit, at five hundred and fifty kilometres and ninety-seven point six degrees. It contains a steady increase and an oscillation. The increase is almost one degree per day. The oscillation repeats twice per revolution, and its total width is only one hundredth of a degree.
[osc.3 | normal | Vallado §9.2, pp. 614–615, Fig. 9-1]
Three types of change are distinguished. Short-periodic changes repeat within about one revolution. Long-periodic changes take ten to a hundred times longer, often weeks or months, because they follow the motion of the perigee and the node. Secular changes grow with time and don't return. They determine the behaviour over a long time.
[osc.4 | normal | Vallado §9.2, p. 616, Eq. (9-1)]
This can be written as a series. The element has a constant part, a part that is proportional to time, and periodic terms. Terms with the argument of perigee alone are long-periodic. Terms that contain the true anomaly are short-periodic. The analytical method determines the coefficients of the series separately.
[osc.5 | normal | Vallado §9.2, p. 616]
Mean elements are osculating elements without the periodic changes. They are averaged over an interval of time or of an angle, so they vary smoothly. They describe the long-term behaviour and are suitable for mission planning. Osculating elements describe the true position and are needed for pointing and tracking.
[osc.6 | normal | Vallado §9.2, p. 616; §9.9, p. 708]
The word mean isn't unique. Every analytical theory has its own definition of the average, and the values differ slightly. A set of mean elements is therefore only meaningful together with the theory that produced it. This is important for the published orbital data in the fourth lecture of this module.
[osc.7 | normal | Vallado §9.9, p. 708]
A confusion of the two types has a large effect. In our reference orbit the osculating semi-major axis at the start is one point six kilometres larger than the mean value. If it is used as a mean value, the computed period is wrong. The error along the track is about two hundred and thirty kilometres after one day.
[osc.8 | normal | Vallado §9.9, p. 708]
The rule for the interface follows. A numerical propagator needs osculating elements or a state vector. An analytical theory needs its own mean elements. The documentation of an interface must state the type of the elements, the theory, the reference frame and the epoch. The name semi-major axis alone is not sufficient.
[osc.9 | key | Vallado §9.2, pp. 614–616]
Osculating elements belong to the state at one instant. Mean elements are averaged and show the secular change. The two types must not be exchanged.

## avg | 2 · Averaging the J2 potential
[avg.1 | normal | Vallado §9.6.1, p. 647]
The starting point is the potential of the previous lecture. The part of it that remains without the point mass is called the disturbing function R. For the J two term it depends on the distance and on the latitude of the satellite. Both change during the revolution.
[avg.2 | normal | Vallado §9.6.1, p. 648]
We express both by orbital elements. The distance follows from the orbit equation. The sine of the latitude is the sine of the inclination times the sine of the angle from the ascending node to the satellite. This angle is the sum of the argument of perigee and the true anomaly.
[avg.3 | normal | Vallado §9.6.1, pp. 648–649]
For the secular effect only the average over one revolution matters. The average is taken over time, not over the true anomaly, because the satellite stays longer near the apogee. The mean anomaly grows uniformly with time, so it is the correct variable of integration.
[avg.4 | normal | Vallado §9.6.1, p. 649, Eq. (9-36)]
The averaged disturbing function is short. It contains the semi-major axis, the eccentricity and the inclination. It doesn't contain the mean anomaly, because we integrated over it. It also doesn't contain the argument of perigee or the node. The absence of these three angles determines the result.
[avg.5 | normal | Vallado §9.3.1, p. 626, Eq. (9-12)]
The planetary equations of Lagrange connect the disturbing function with the elements. The rate of each element is a combination of partial derivatives of R. The equations have a pattern. The rates of semi-major axis, eccentricity and inclination contain only derivatives with respect to the three angles.
[avg.6 | normal | Vallado §9.6.1, p. 656]
The averaged function doesn't depend on these angles, so the derivatives are zero. The first result follows without any calculation. J two causes no secular change of the semi-major axis, the eccentricity and the inclination. The flattening doesn't lower the orbit. Its size and shape and its inclination only oscillate.
[avg.7 | normal | Vallado §9.3.1, p. 626, Eq. (9-12); §9.6.1, p. 647]
The rates of the node, the argument of perigee and the mean anomaly contain derivatives with respect to the other three elements. These derivatives aren't zero. The three angles therefore change secularly. Because size, shape and inclination are constant on average, the rates are constant as well.
[avg.8 | normal | Vallado §9.6.1, pp. 649–650; §9.3.1, p. 626]
The result is a first-order theory. It neglects terms with the square of J two, which are smaller by about a factor of one thousand. In this order it doesn't matter if mean or osculating values are inserted in the rates. The equations are singular for a circular and for an equatorial orbit, because the angles aren't defined there.
[avg.9 | key | Vallado §9.6.1, pp. 649 and 656]
The averaged J two potential depends only on semi-major axis, eccentricity and inclination. These three have no secular change. The node, the perigee and the mean anomaly drift at constant rates.

## node | 3 · Motion of the ascending node
[node.1 | normal | Vallado §9.6.1, pp. 658–659, Fig. 9-3]
The motion of the node has a mechanical explanation. The additional mass at the equator pulls the satellite towards the equatorial plane. On the northern half of the orbit the force has a component to the south, and on the southern half to the north. Averaged over one revolution, this is a torque about the line of nodes.
[node.2 | normal | Vallado §9.6.1, p. 659]
The orbit reacts like a gyroscope. The torque is perpendicular to the angular momentum, so it changes the direction of this vector and not its magnitude. The angular momentum moves on a cone about the axis of the Earth. The inclination remains constant, and the node moves along the equator.
[node.3 | normal | Vallado §9.6.1, pp. 659–660]
The direction depends on the inclination. In a prograde orbit the node moves to the west. In a retrograde orbit it moves to the east. In an exactly polar orbit the torque is zero on average, and the plane keeps its orientation in space. The sign is the first check of an implementation.
[node.4 | normal | Vallado §9.6.1, p. 649]
The rate follows from the Lagrange equation of the node. It contains the derivative of the averaged function with respect to the inclination. In the lesson you calculate this derivative and simplify the result with the mean motion. The curves on the next slides are computed from the averaged function by numerical differentiation.
[node.5 | normal | Vallado §9.6.1, p. 660, Fig. 9-4]
The plot shows the rate over the inclination for three altitudes. The magnitude is largest for orbits close to the equator and zero at ninety degrees. The curves are antisymmetric about this point. A higher orbit has a smaller rate, because the influence of the flattening decreases with the distance and the mean motion is lower.
[node.6 | normal | -]
Some values are useful for orientation. At five hundred and fifty kilometres and an inclination of fifty-three degrees, the rate is minus four point five degrees per day. At ninety-seven point six degrees it is plus zero point nine nine degrees per day. At twelve hundred kilometres the values are smaller by about a quarter.
[node.7 | normal | -]
The dependence on the altitude is a tool for constellations. Several satellites are launched together at three hundred and fifty kilometres and fifty-three degrees. One group is raised to five hundred and fifty kilometres first. The other group waits in the low orbit. The nodes separate by almost half a degree per day.
[node.8 | normal | -]
After one hundred and twenty-four days the planes are sixty degrees apart, and the second group is raised as well. The transfer costs about one hundred and twelve metres per second. A direct change of the plane would cost about six thousand metres per second. The drift replaces propellant by waiting time, plus a small amount of propellant against drag in the low orbit.
[node.9 | key | Vallado §9.6.1, pp. 658–660]
The torque of the equatorial bulge rotates the orbital plane about the axis of the Earth. The node moves to the west in prograde orbits and to the east in retrograde orbits.

## sun | 4 · Sun-synchronous orbits
[sun.1 | normal | Vallado §11.4.1, p. 862]
An orbital plane that is fixed in space changes its orientation to the Sun, because the Earth moves around the Sun. After three months the angle has changed by ninety degrees. For an imaging mission the shadows and the brightness change, and for the satellite the power and the temperature change.
[sun.2 | normal | Vallado §11.4.1, p. 863]
The sun-synchronous orbit avoids this. Seen from the Earth, the Sun moves to the east by three hundred and sixty degrees in one year. This is zero point nine eight five six degrees per day. If the node moves with the same rate, the angle between the line of nodes and the direction of the Sun is constant on average.
[sun.3 | normal | Vallado §11.4.1, p. 864, Fig. 11-11]
This angle is specified as a local time. The local time of the ascending node is the mean solar time at the point where the satellite crosses the equator to the north. Twelve o'clock means that the Sun is above the node. Each hour of difference corresponds to fifteen degrees. In a sun-synchronous orbit this time is the same for every revolution.
[sun.4 | normal | Vallado §3.5, p. 178; §11.4.1, p. 864]
The reference is the mean Sun. The true Sun deviates from it by up to sixteen minutes, and its declination changes by plus or minus twenty-three point four degrees over the year. The lighting of a place at a fixed local time therefore still has a seasonal variation. The orbit removes the drift, not the seasons.
[sun.5 | normal | Vallado §11.4.1, p. 864]
Two choices are typical. With a node at six or eighteen hours, the plane is almost perpendicular to the direction of the Sun, and the solar panels receive light almost all the time. For optical images the satellite crosses the equator in daylight, for example at half past ten, with the Sun high above the scene.
[sun.6 | normal | -]
The choice affects the power budget. We compute the eclipse at five hundred and fifty kilometres with a cylindrical shadow. With a node at half past ten, each revolution contains an eclipse of about thirty-five minutes, during the whole year. With a node at six hours there is no eclipse for about nine months, and at most twenty-two minutes in the remaining time.
[sun.7 | normal | -]
An orbit with an inclination of fifty-three degrees behaves differently. Its node moves to the west, against the motion of the Sun. The relative rate is five and a half degrees per day, and the local time passes through all hours in sixty-six days. Thermal and power design must cover all directions of the Sun.
[sun.8 | key | Vallado §11.4.1, p. 863]
In a sun-synchronous orbit the node moves to the east by zero point nine eight five six degrees per day. The local time of the node is constant on average.

## dsg | 5 · Choice and maintenance of the inclination
[dsg.1 | normal | Vallado §11.4.1, pp. 863–864]
The rate of the node depends on three elements, so one condition fixes one of them. In practice the semi-major axis and the eccentricity follow from the resolution, the coverage and the lifetime of the mission. The condition is then solved for the inclination. The initial node, and with it the local time, follows from the time of the launch.
[dsg.2 | normal | Vallado §11.4.1, p. 863; §9.6.1, p. 660]
The plot shows the solution for circular orbits. The node has to move to the east, so all of these orbits are retrograde. At three hundred kilometres the inclination is ninety-six point seven degrees, at five hundred and fifty kilometres ninety-seven point six, and at twelve hundred kilometres one hundred point four degrees.
[dsg.3 | normal | -]
This has a consequence for the coverage. A satellite with an inclination of ninety-seven point six degrees reaches a latitude of eighty-two point four degrees north and south. The area directly at the poles is never crossed. If the instrument has to observe it, a sufficient swath width or a lateral pointing is required.
[dsg.4 | normal | Vallado §11.4.1, pp. 865–866, Eq. (11-17)]
The rate is sensitive to the inclination. An error of one tenth of a degree changes the node by four point seven degrees relative to the Sun in one year. A loss of ten kilometres of altitude without a correction of the inclination changes it by one point eight degrees per year. The injection accuracy of the launcher is therefore a requirement.
[dsg.5 | normal | Vallado §11.4.1, p. 866]
Even a perfect injection doesn't remain perfect. This is the first place where the model is extended. The attraction of the Sun produces a small torque on the orbit. In most orbits it cancels over time. In a sun-synchronous orbit the geometry to the Sun is always the same, so the inclination changes slowly in one direction.
[dsg.6 | normal | Vallado §11.4.1, pp. 867–868, Eq. (11-21)]
For our orbit with a node at half past ten in the evening, we compute a decrease of zero point zero three degrees per year. The rate of the node then changes linearly, and the node itself quadratically. The deviation is zero point seven degrees after one year, three degrees after two years, and almost seven degrees after three years.
[dsg.7 | normal | Vallado §11.4.1, pp. 866–868, Fig. 11-13]
The mission defines a window for the node. When the node reaches the edge of the window, the inclination is corrected beyond its nominal value. The node then drifts back through the window to the other edge, reverses, and returns. One manoeuvre changes only the inclination and controls both elements. With a window of plus or minus one and a half degrees, one cycle takes about four years.
[dsg.8 | normal | Vallado §11.4.1, pp. 866–867, Eq. (11-18)]
The thrust is perpendicular to the orbital plane, and it is most effective at the equator. For our example the compensation of the solar effect costs about four metres per second per year. A satellite without propulsion can be launched with a selected offset of the inclination, so that the node remains in the window during the mission.
[dsg.9 | key | Vallado §11.4.1, pp. 863 and 865–867]
The altitude determines the inclination of a sun-synchronous orbit, about ninety-seven to one hundred degrees in low orbits. The inclination has to be maintained, because small errors accumulate in the node.

## per | 6 · Perigee, mean anomaly and critical inclination
[per.1 | normal | Vallado §9.6.1, p. 650]
The second angle with a secular change is the argument of perigee. Its Lagrange equation has two parts. The first part is the rotation of the ellipse in its own plane. The second part results from the motion of the node, because the argument of perigee is measured from the node.
[per.2 | normal | Vallado §9.6.1, p. 651, Eq. (9-39)]
The sum of both parts is this rate. It is proportional to the mean motion, to J two, and to the square of the ratio of the Earth's radius to the semi-latus rectum. The sign is determined by the last factor, which contains only the inclination. The book writes it with the sine, and the two forms are equal.
[per.3 | normal | Vallado §9.6.1, p. 660]
The plot shows the rate at five hundred and fifty kilometres. In an orbit close to the equator the perigee moves forward by fifteen degrees per day. In a polar orbit it moves backward by three point seven degrees per day. The curve crosses zero at sixty-three point four and at one hundred and sixteen point six degrees.
[per.4 | normal | Vallado §9.6.1, p. 660]
This value is called the critical inclination. It follows from the condition that five times the square of the cosine is equal to one. It doesn't depend on the altitude, on the eccentricity or on J two. It is a property of the shape of the field, so it is the same for every flattened planet in this approximation.
[per.5 | normal | Vallado §9.9.2, pp. 714–715]
The most important application is a communication orbit for high latitudes. The satellite has an eccentric orbit with a period of about twelve hours, and the apogee lies above the northern hemisphere. The satellite moves slowly there and is visible for many hours. The Molniya satellites used such orbits.
[per.6 | normal | -]
We compare two inclinations for a semi-major axis of twenty-six thousand five hundred and sixty kilometres and an eccentricity of zero point seven two. At fifty-five degrees the perigee moves by thirty-four degrees per year. The latitude of the apogee decreases from fifty-five to forty-three degrees in the first year and to seventeen degrees in the second.
[per.7 | normal | Vallado §9.9.2, p. 714]
At sixty-three point four degrees the same orbit has a rate of about one tenth of a degree per year. The apogee remains at its latitude, and no propellant is needed against the effect of J two. In reality the Sun and the Moon also change such a high orbit, so some orbit maintenance remains necessary.
[per.8 | normal | Vallado §9.6.1, pp. 651–652, Eq. (9-41)]
The third angle is the mean anomaly. J two adds a small term to the mean motion. In our reference orbit the mean anomaly changes by minus three point five degrees per day, and the argument of perigee by minus three point four. Together the satellite is almost seven degrees behind a two-body orbit with the same mean semi-major axis after one day.
[per.9 | normal | -]
In the distance along the track this is about eight hundred and forty kilometres. The time from one ascending node to the next is seven point four seconds longer than the period of the two-body problem. This nodal period is the relevant one for ground tracks, because it refers to the crossing of the equator.
[per.10 | key | Vallado §9.6.1, pp. 651–652 and 660]
The perigee doesn't move at the critical inclinations of sixty-three point four and one hundred and sixteen point six degrees. J two also changes the mean anomaly, and with it the time between two crossings of the equator.

## frz | 7 · Frozen orbits
[frz.1 | normal | Vallado §11.4.4, p. 886]
In a low orbit the critical inclination usually isn't available, because the inclination is fixed by other requirements. The perigee of our reference orbit makes one turn in one hundred and six days. With an eccentricity of one thousandth, the altitude above a given latitude changes by fourteen kilometres during this time.
[frz.2 | normal | Vallado §8.6.1, p. 548, Fig. 8-4; §11.4.4, p. 886]
Here the model is extended for the second time. The next zonal harmonic, J three, describes a small difference between the northern and the southern hemisphere. It is about four hundred times smaller than J two. In an almost circular orbit it is still important, because its effect on the perigee is divided by the small eccentricity.
[frz.3 | normal | Vallado §11.4.4, p. 886]
The description uses the eccentricity vector. Its length is the eccentricity, and its angle is the argument of perigee. With J two alone, the tip of this vector moves on a circle about the origin. J three displaces the centre of the circle upwards, to an argument of perigee of ninety degrees.
[frz.4 | normal | Vallado §11.4.4, pp. 886–887]
At the centre both effects cancel. The eccentricity and the argument of perigee have no secular and no long-periodic change. This is the frozen orbit. For our reference orbit the numerical average gives an eccentricity of zero point zero zero one one. The perigee is above the northernmost point of the orbit.
[frz.5 | normal | Vallado §11.4.4, pp. 886–887]
The plot shows two orbits that start beside the centre. In about one hundred days they move around the frozen point once. The closer the start, the smaller the circle. An injection error therefore doesn't grow, but it remains as a periodic variation of the altitude.
[frz.6 | normal | Vallado §11.4.4, p. 886]
The advantage is a constant geometry. In every revolution the satellite has the same altitude above the same latitude. For an instrument the scale of the images and the overlap of the tracks remain equal. An altimeter or a radar benefits as well, because the distance varies less.
[frz.7 | normal | Vallado §11.4.4, pp. 886–887]
Two points are important in practice. The frozen values are mean elements. For the initial state of a numerical propagator, the short-periodic part has to be added. And the two zonal terms give only a first estimate. In a published example the higher harmonics change the eccentricity by about ten percent, so the value is refined numerically.
[frz.8 | key | Vallado §11.4.4, p. 886]
In a frozen orbit the effects of J two and J three on the perigee cancel. The mean eccentricity is about one thousandth, the argument of perigee is ninety degrees, and the altitude over each latitude is constant.

## ver | 8 · Measurement of secular rates
[ver.1 | normal | -]
An analytical formula has to be verified before it is used. The reference is the numerical propagator of the previous lecture with the same J two model. The comparison detects errors of the sign, of the units and of the factors. It doesn't test the model itself, because both use the same physics.
[ver.2 | normal | -]
The procedure has four steps. The orbit is propagated over several revolutions. Every state is converted to osculating elements. The angle is made continuous. Then a straight line is fitted with the method of least squares, and its slope is the secular rate. The short-periodic part remains in the residuals.
[ver.3 | normal | -]
The third step is a frequent source of errors. An angle between zero and three hundred and sixty degrees jumps when it passes the end of the interval. A fit through this jump gives a meaningless slope. Differences of more than half a turn between two samples have to be removed first. The time step must be short enough for this.
[ver.4 | normal | -]
The length of the interval matters as well. The plot shows the fitted rate for our orbit as a function of the interval. With a quarter of a revolution the result is wrong by almost a factor of two, because the fit follows the oscillation. After five revolutions the deviation is below one part in a thousand.
[ver.5 | normal | -]
Over fifteen revolutions the fit and the formula agree to better than one tenth of a percent. A larger difference indicates an error. A small remaining difference is expected, and its explanation is a question in the lesson. The tolerance of such a test needs a justification from the order of the theory.
[ver.6 | normal | -]
The check of the mean elements is similar. The semi-major axis is averaged over complete revolutions and must not show a trend. If it decreases in a model with J two alone, the integrator loses energy, and its tolerance has to be reduced. This separates a numerical error from a physical effect.
[ver.7 | normal | -]
The same method is used for real data. The node of an operational satellite is determined every day, and its slope is compared with the required rate. For a sun-synchronous mission this shows the state of the inclination, and it gives the date of the next correction before the limit of the window is reached.
[ver.8 | key | -]
A secular rate is measured with a continuous angle and a linear fit over several complete revolutions. The comparison with the formula verifies the implementation, not the model.

## recap | Summary
[recap.1 | normal | Vallado §9.2, p. 616; §9.6.1, pp. 649 and 656]
Averaging the J two potential over one revolution separates the secular from the periodic changes. Semi-major axis, eccentricity and inclination have no secular change. The node, the argument of perigee and the mean anomaly drift at constant rates. The rates are used with mean elements.
[recap.2 | normal | Vallado §11.4.1, p. 863; §9.6.1, p. 660]
In a sun-synchronous orbit the node follows the mean Sun, which requires a retrograde orbit of about ninety-seven to one hundred degrees. At the critical inclination the perigee doesn't move. In a frozen orbit the third zonal harmonic compensates the motion of the perigee.
[recap.3 | normal | -]
In the lesson you implement the secular rates, the sun-synchronous inclination and the fit of a rate. On paper you derive the rate of the node, the inclination condition, and the ratio of the two rates. Then you compare your formulas with your own propagator.
[recap.4 | normal | -]
All forces in this lecture were conservative, so the mean size of the orbit remained constant. The next lecture adds the drag of the atmosphere. It removes energy, lowers the orbit and limits the lifetime of the mission. It is also the largest source of uncertainty in the prediction of low orbits.
