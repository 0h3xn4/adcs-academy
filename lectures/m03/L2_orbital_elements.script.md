# m03.L2 Classical orbital elements

## open | Introduction
[open.1 | normal | Vallado §2.4, p. 95]
This lecture treats the classical orbital elements. They are six numbers that describe an orbit and the position of the satellite in it. They contain the same information as a position and a velocity vector, but each number has a direct geometric meaning.
[open.2 | normal | Vallado §2.5, p. 112]
Both descriptions are used in every satellite project. The integrator, the navigation receiver and the orbit determination work with position and velocity. The mission analysis, the launch contract and the operations plan specify orbital elements. The conversion between both forms is therefore a standard function of flight dynamics software.
[open.3 | normal | -]
The conversion is short, but it contains several traps. One missing case distinction places a communication satellite on the wrong side of the Earth, in our example with an error of twenty-nine thousand kilometres. The program doesn't report an error, because the result is a valid orbit.
[open.4 | normal | - | pause]
We assume two-body motion around a spherical Earth, as in the previous lecture. The effect of perturbations on the elements belongs to module four. The precise definition of the inertial frame, with its reference epoch, follows in the fourth lecture of this module.
[open.5 | normal | - | pause]
The lecture has eight sections. The first three define the elements. The next two convert a state vector into elements and discuss quadrants and numerical precision. Then we convert the elements back into a state vector. The last two sections treat the singular cases and the difference between osculating and mean elements.
[open.6 | key | -]
After this lecture you can explain the six elements, convert in both directions, avoid the typical errors of the conversion, handle circular and equatorial orbits, and decide when orbital elements aren't a suitable description.

## set | 1 · State vector and orbital elements
[set.1 | normal | Vallado §2.4, p. 95]
The state of a satellite in space requires six independent quantities. The equation of motion is of second order in three dimensions, so its solution has six constants of integration. Three components of the position and three components of the velocity at one time are one possible choice.
[set.2 | normal | Vallado §2.5, p. 112]
These components are convenient for computation, but they are difficult to interpret. From the six numbers of this state vector, nobody can see directly whether the orbit is elliptical, how low the satellite comes, or whether it passes over a ground station in northern Europe.
[set.3 | normal | Vallado §2.4.1, pp. 95–100]
The classical elements separate these questions. The semi-major axis a gives the size, and the eccentricity e gives the shape. The inclination and the right ascension of the ascending node give the orientation of the orbital plane. The argument of periapsis gives the orientation of the ellipse in the plane, and the true anomaly gives the position of the satellite.
[set.4 | normal | Vallado §2.3.1, p. 80; §9.2, pp. 615–616]
In the two-body problem, five of the six elements are constant, and only the true anomaly changes with time. With perturbations the five elements vary slowly. This separation of slow and fast variables is the reason for the use of elements in orbit prediction and in mission analysis.
[set.5 | normal | -]
A typical orbit specification for an Earth observation satellite contains only a few of them. The altitude and the maximum eccentricity determine the resolution of the images. The inclination determines the latitudes that are observed. The right ascension of the ascending node determines the local time of the observation.
[set.6 | key | Vallado §2.4, p. 95; §2.3.1, p. 80]
Six quantities define the state of a satellite. The classical elements describe size, shape, orientation of the plane, orientation in the plane and position. Without perturbations only the position changes.

## plane | 2 · Orientation of the orbital plane
[plane.1 | normal | Vallado §3.3.2, p. 151; §3.2.1, pp. 146–147]
The orientation is measured in the Earth-centred inertial frame. Its fundamental plane is the equator. The z axis points to the North Pole, and the x axis points to the vernal equinox, the direction from the Earth to the Sun at the beginning of spring. The frame doesn't rotate with the Earth.
[plane.2 | normal | Vallado §2.4.1, p. 99, Eq. (2-82)]
The inclination i is the angle between the z axis and the angular momentum vector h. It is equal to the tilt of the orbital plane relative to the equator. Its range is zero to one hundred and eighty degrees. Its cosine is the z component of h divided by the magnitude of h.
[plane.3 | normal | Vallado §2.4.1, p. 99]
Below ninety degrees the satellite moves in the direction of the rotation of the Earth, and the orbit is called prograde. Above ninety degrees it is retrograde. Exactly ninety degrees is a polar orbit. Most Earth observation satellites are slightly retrograde, for a reason that module four explains.
[plane.4 | normal | -]
The inclination limits the ground coverage. The satellite never reaches a latitude higher than the inclination, or higher than one hundred and eighty degrees minus the inclination for a retrograde orbit. A satellite with an inclination of fifty-one point six degrees never passes directly over Stockholm or Oslo.
[plane.5 | normal | Vallado §6.4, p. 338, Eqs. (6-11) and (6-12)]
The launch site imposes a second limit. A launch without a later plane change reaches only inclinations that are at least as large as the latitude of the site. A smaller inclination requires a change of the orbital plane. In low orbit a rotation of the plane by one degree costs one hundred and thirty-two metres per second.
[plane.6 | normal | Vallado §2.4.1, p. 99]
The inclination alone doesn't fix the plane, because the plane can still be rotated about the z axis. The orbital plane intersects the equator in a line. The satellite crosses this line from south to north at the ascending node, and from north to south at the descending node.
[plane.7 | normal | Vallado §2.4.1, p. 99, Eqs. (2-83) and (2-84)]
The node vector n points to the ascending node. It is the cross product of the z axis and h. The angle from the x axis to n, measured eastward in the equatorial plane, is the right ascension of the ascending node, capital omega. It is often abbreviated as the node, or R A A N.
[plane.8 | normal | Vallado §2.4.1, p. 99, footnote]
This angle is not a geographic longitude. The x axis is fixed in inertial space, and the Earth rotates below the orbit. The longitude of the equator crossing changes with every revolution, while the right ascension of the node remains constant in the two-body problem.
[plane.9 | key | Vallado §2.4.1, p. 99]
The inclination and the right ascension of the ascending node define the orbital plane. Both follow from the direction of the angular momentum vector alone.

## arg | 3 · Orientation and position in the plane
[arg.1 | normal | Vallado §2.4.1, p. 100, Eq. (2-85)]
Inside the plane, the ellipse needs one more angle. The argument of periapsis, the small omega, is measured from the ascending node to the periapsis in the direction of the motion. It is the angle between the node vector n and the eccentricity vector e.
[arg.2 | normal | -]
As an example we use a communication orbit for high latitudes. The semi-major axis is twenty-six thousand five hundred and sixty kilometres, the eccentricity is zero point seven two, and the inclination is sixty-three point four degrees. The argument of periapsis is two hundred and seventy degrees, so the periapsis is at the southernmost point.
[arg.3 | normal | Vallado §9.10, pp. 725–726, Fig. 9-28 and Table 9-4]
The highest point is therefore in the north, at an altitude of more than thirty-nine thousand kilometres. The satellite moves slowly there, and it is visible from northern countries for many hours. The Russian Molniya satellites use orbits of this type.
[arg.4 | normal | Vallado §2.4.1, p. 100, Eq. (2-86)]
The last element is the true anomaly nu, the angle from the periapsis to the satellite. It was defined in the previous lecture with the eccentricity vector and the position. It is the only element that depends on time in the two-body problem.
[arg.5 | normal | Vallado §2.4.1, p. 102, Eqs. (2-89) and (2-90)]
The sum of the argument of periapsis and the true anomaly is called the argument of latitude u. It is measured from the ascending node to the satellite. For nearly circular orbits this angle is more useful than its two parts, as we show in section seven.
[arg.6 | normal | -]
The figure shows all angles together. Two angles rotate the plane, one angle rotates the ellipse in the plane, and one angle moves the satellite. The reference directions form a chain. The x axis leads to the node, the node leads to the periapsis, and the periapsis leads to the satellite.
[arg.7 | key | Vallado §2.4.1, p. 100]
The argument of periapsis is measured from the node to the periapsis, and the true anomaly from the periapsis to the satellite. Both are measured in the orbital plane, in the direction of the motion.

## rv | 4 · Conversion of a state vector
[rv.1 | normal | Vallado §2.5, p. 112]
We now convert a state vector into elements. The state must be given in an inertial frame. A velocity relative to the rotating Earth gives wrong elements. Navigation receivers usually deliver Earth-fixed coordinates, so this conversion comes first in practice.
[rv.2 | normal | Vallado §2.5, pp. 112–113]
The algorithm begins with three vectors. The angular momentum h is r cross v. The node vector n is the z axis cross h. The eccentricity vector e is v cross h over mu, minus the unit vector of r. All six elements are derived from these vectors and the state.
[rv.3 | normal | Vallado §2.5, pp. 112–114, Algorithm 9]
The size and the shape come first. The specific energy gives the semi-major axis, and the magnitude of e gives the eccentricity. For our example the energy is minus seven point five megajoules per kilogram, and the semi-major axis is twenty-six thousand five hundred and sixty kilometres.
[rv.4 | normal | Vallado §2.5, p. 114, Algorithm 9; §2.4.1, pp. 99–100, Eqs. (2-82)–(2-86)]
All four angles follow from dot products. The cosine of the inclination uses h, and the cosine of the node uses n. The cosine of the argument of periapsis uses n and e. The cosine of the true anomaly uses e and r. In each case the dot product is divided by both magnitudes.
[rv.5 | normal | -]
For the example, the arc cosine gives an inclination of sixty-three point four degrees, a node of forty degrees, an argument of periapsis of ninety degrees and a true anomaly of one hundred degrees. Three values agree with the orbit that we started from. The argument of periapsis doesn't.
[rv.6 | normal | -]
The correct value is two hundred and seventy degrees. With ninety degrees the highest point lies above the southern hemisphere, and the computed position is wrong by twenty-nine thousand kilometres. Semi-major axis, eccentricity, inclination, node and energy are all correct, so a superficial check doesn't detect the error.
[rv.7 | key | Vallado §2.5, pp. 112–114]
The conversion uses the vectors h, n and e. The energy gives the semi-major axis, the magnitude of e gives the eccentricity, and dot products give the cosines of the four angles.

## acc | 5 · Quadrants and numerical precision
[acc.1 | normal | Vallado §2.4.1, pp. 99–100]
The error comes from the arc cosine. The cosine has the same value for an angle and for three hundred and sixty degrees minus this angle. The function returns only the value between zero and one hundred and eighty degrees. This range is sufficient for the inclination, but not for the other three angles.
[acc.2 | normal | Vallado §2.4.1, pp. 99–100 and p. 100, footnote]
Each of the three angles needs an additional condition that selects the correct half of the circle. One option is a sign test of a suitable vector component. The other option is the function a tan two with a sine and a cosine term. The lesson asks you to find the conditions.
[acc.3 | normal | -]
A unit test must contain angles in all four quadrants for each of these elements. A test with a single orbit, or with angles below one hundred and eighty degrees only, passes with the faulty program. In our example three of the four angles were correct by chance.
[acc.4 | normal | -]
The second problem of the arc cosine is its precision. For small angles the cosine is one minus half of the square of the angle. For an inclination of ten to the minus six radians, this change is only five times ten to the minus thirteen. A double-precision number has about sixteen decimals, so only four digits of the angle remain.
[acc.5 | normal | -]
The plot shows the relative error of the angle that the arc cosine returns. At ten to the minus three radians it is negligible. At ten to the minus seven it is several parts in ten thousand, and at ten to the minus eight the result is exactly zero. The information is lost.
[acc.6 | normal | Vallado §1.3.5, p. 30]
This case is relevant for geostationary satellites, whose orbits lie close to the equatorial plane. A program that needs a precise small inclination must use a different formula, which doesn't depend on the cosine alone. The lesson contains the exercise and a cell to test your solution.
[acc.7 | normal | -]
A third detail is the rounding of the argument. If a dot product of two unit vectors is larger than one by a single rounding error, the arc cosine returns not a number. The argument must therefore be limited to the interval from minus one to one. The same applies to every angle between two vectors.
[acc.8 | key | Vallado §2.4.1, pp. 99–100]
The arc cosine covers only half of the circle, and it loses precision near zero and one hundred and eighty degrees. The node, the argument of periapsis and the true anomaly need a quadrant check.

## coe | 6 · Conversion of orbital elements
[coe.1 | normal | Vallado §2.6, p. 116; §3.3.3, p. 155]
The opposite conversion begins in the orbital plane. The perifocal frame has its first axis P in the direction of the periapsis and its third axis W in the direction of h. The second axis Q completes the right-handed system. In this frame the state has a simple form.
[coe.2 | normal | Vallado §2.6, p. 116, Eq. (2-104)]
The distance follows from the orbit equation, with the parameter p equal to a times one minus e squared. The components of the position are the distance times the cosine and the sine of the true anomaly. The third component is zero.
[coe.3 | normal | Vallado §2.6, p. 117, Eq. (2-106)]
The velocity contains the factor square root of mu over p. The first component is minus the sine of nu, and the second component is e plus the cosine of nu. Both formulas are valid for the ellipse, the parabola and the hyperbola, if p is used instead of a.
[coe.4 | normal | Vallado §2.6, pp. 118–119; §3.4.1, p. 162, Eq. (3-15)]
The state must then be transformed into the inertial frame. The two frames differ by three rotations. One rotation about a third axis uses the node, one about a first axis uses the inclination, and one about a third axis uses the argument of periapsis. In the terms of module one this is a three one three sequence.
[coe.5 | normal | -]
The order of the three matrices is an exercise of the lesson. The definition of the angles determines it completely. The matrix from E C I to the perifocal frame is built first, and its transpose transforms position and velocity back into E C I components.
[coe.6 | normal | Vallado §2.6, p. 118]
Both conversions together form a strong test. A state is converted into elements and back, and the result must be equal to the original state within rounding errors. The test compares states and not elements, because different sets of angles can describe the same state in the singular cases.
[coe.7 | normal | -]
The round trip alone isn't sufficient. If both functions contain the same wrong convention, for example the same wrong order of rotations, the errors cancel. An independent reference is required in addition, for example a simple orbit whose state can be written down by hand, such as a polar orbit at its ascending node.
[coe.8 | key | Vallado §2.6, pp. 116–119, Eqs. (2-104) and (2-106)]
The elements give position and velocity in the perifocal frame. A three one three rotation with the node, the inclination and the argument of periapsis transforms them into the inertial frame.

## sing | 7 · Singular cases
[sing.1 | normal | Vallado §2.4.1, pp. 100–103]
The classical elements have singularities. A circular orbit has no periapsis, so the argument of periapsis and the true anomaly are undefined. An equatorial orbit has no ascending node, so the right ascension and the argument of periapsis are undefined. The orbit itself is regular in all cases. Only the description fails.
[sing.2 | normal | Vallado §2.4.1, pp. 101–103, Eqs. (2-87), (2-89) and (2-92)]
A combined angle remains defined. For the circular orbit it is the argument of latitude, from the node to the satellite. For the equatorial ellipse it is the true longitude of the periapsis, from the x axis. If the orbit is circular and equatorial, only the true longitude of the satellite remains.
[sing.3 | normal | Vallado §2.6, pp. 117–118, Eqs. (2-105) and (2-107)]
The program needs a convention. In this course the undefined angles are set to zero, and the combined angle takes the free position. The inverse function then works without any case distinction, because a rotation by zero has no effect. The threshold for a circular orbit is a parameter of the function.
[sing.4 | normal | Vallado §2.4.1, p. 98, footnote; p. 101]
Real orbits are never exactly circular, so the more frequent problem is the vicinity of the singularity. The formulas still work, but the direction of the periapsis becomes very sensitive. Vallado warns that some angles change rapidly near the boundary.
[sing.5 | normal | -]
We compute this sensitivity for a satellite at five hundred and fifty kilometres. The velocity changes by one centimetre per second in the orbital plane. With an eccentricity of zero point zero one the argument of periapsis changes by about zero point zero one degrees. With zero point zero zero zero one it changes by more than one degree, and with ten to the minus five by fourteen degrees.
[sing.6 | normal | -]
The argument of latitude doesn't change at all in the same test, because it depends only on the position and on the orbital plane. The true anomaly changes by the same amount as the argument of periapsis, in the opposite direction. The satellite hasn't moved. Only the two parts of the angle were exchanged.
[sing.7 | normal | Vallado §2.4.1, p. 98, footnote; §2.4.3, p. 108]
This has practical consequences. A telemetry display with the argument of periapsis of a nearly circular orbit seems to show large variations, and a controller that uses it reacts to noise. Equinoctial elements avoid the singularities at zero eccentricity and zero inclination. For numerical work, position and velocity are the safest choice.
[sing.8 | key | Vallado §2.4.1, pp. 98–103]
The argument of periapsis and the node are undefined for circular and equatorial orbits, and very sensitive close to them. Combined angles, equinoctial elements or the state vector avoid the problem.

## mean | 8 · Osculating and mean elements
[mean.1 | normal | Vallado §9.2, p. 616]
Under perturbations the conversion of the current state gives different elements at every time. They are called osculating elements. They describe the two-body orbit that the satellite would follow if all perturbations ended at this moment. The conversion function of the lesson always returns this type.
[mean.2 | normal | Vallado §9.2, p. 616]
Mean elements are averaged over a certain interval. The short-periodic variations are removed, and the slow changes remain. They are used for mission planning over long times. Several definitions of mean elements exist, and each one belongs to a specific theory.
[mean.3 | normal | Vallado §2.4.2, pp. 105–108]
The most frequent source of mean elements is the two-line element set, which is publicly available for a large number of satellites. It contains the mean motion, the eccentricity, three angles and the mean anomaly, together with an epoch and a drag parameter. All values are mean values, and they contain errors of the order of one kilometre or more.
[mean.4 | normal | Vallado §2.4.2, pp. 105–106; §9.7, pp. 690–697]
A common interface error is the use of these numbers as osculating elements. Accurate results require the procedures and the assumptions with which the elements were produced. A two-line element set therefore has to be propagated with the associated theory, called S G P four, and not with the conversion formulas of this lecture.
[mean.5 | normal | -]
An interface document for orbital elements should state the type of the elements, the theory, the epoch and its time scale, the reference frame, and the units. Without this information six numbers with many digits can be wrong by several kilometres, and the user can't detect it.
[mean.6 | key | Vallado §9.2, p. 616; §2.4.2, pp. 105–106]
Osculating elements follow from the current state. Mean elements are averages that belong to a theory. Both types must never be mixed.

## recap | Summary
[recap.1 | normal | Vallado §2.4.1, pp. 95–100]
We summarise the results. The six classical elements are the semi-major axis, the eccentricity, the inclination, the right ascension of the ascending node, the argument of periapsis and the true anomaly. The first five are constant in the two-body problem.
[recap.2 | normal | Vallado §2.5, pp. 112–114; §2.6, pp. 116–119]
The conversion from a state uses the vectors h, n and e, and three of the angles need a quadrant check. The conversion back uses the perifocal frame and a three one three rotation. Circular and equatorial orbits need combined angles.
[recap.3 | normal | -]
In the lesson you implement the rotation matrix, both conversions and the special cases. The paper derivations concern the radial velocity and the flight-path angle as functions of the true anomaly. The drills train the angles and their quadrants.
[recap.4 | normal | Vallado §2.2, p. 49]
The elements describe where the satellite is, but not when. The true anomaly doesn't increase uniformly with time. The next lecture treats Kepler's equation, which connects the time and the position in the orbit.
