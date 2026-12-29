# m04.L4 TLEs, SGP4 and ground tracks

## open | Introduction
[open.1 | normal | Acciarini et al. 2024, §1, p. 2]
The United States Space Force tracks the objects in orbits around the Earth and publishes their orbits as two-line element sets. The abbreviation is T L E. Such a set isn't a state vector. It is the input of one particular analytical propagator with the name S G P four. This lecture treats the format, the propagator, and the way from its result to a pass over a ground station.
[open.2 | normal | Levit & Marshall 2010, §1–2, pp. 2–3]
There are three typical applications. A ground station points its antenna with the predicted position. A team checks its own orbit determination with an independent orbit. And a mission control screens its satellites against the catalogue. The European Space Agency has used these sets for a first screening of two of its satellites, because for most other objects no other public source exists.
[open.3 | normal | -]
Most errors in this chain are errors of interpretation. In the example of this lecture, elements that are used in the wrong theory move the satellite by almost eight kilometres. Coordinates in the wrong frame cause seventeen kilometres, and the wrong definition of the latitude up to twenty-one. The software reports none of them, because every single number looks plausible.
[open.4 | normal | - | pause]
We assume the Kepler elements, the secular effects of the flattening and the sidereal angle from the previous lectures. The equations of S G P four aren't derived here. The elevation above a spherical Earth, the parser with its checksum, and the comparison with your own propagator are your tasks in the lesson.
[open.5 | normal | - | pause]
The lecture has eight sections. The first three describe the format, the fields and the meaning of mean elements. Then we treat the propagator and its accuracy. The last three sections transform the result into the frame of the Earth, calculate the ground track, and end with the passes over a ground station.
[open.6 | key | -]
After this lecture you can validate an element set, state what its fields mean, run the propagator with the correct constants and units, estimate the error from the age of the set, transform the position into geodetic coordinates, and calculate the passes over a station.

## tle | 1 · Two-line element set
[tle.1 | normal | Acciarini et al. 2024, §1, p. 2; sgp4 2.27 documentation, Usage]
A set consists of two lines with sixty-nine characters each. We use one set in the whole lecture. It belongs to the International Space Station and is valid for the ninth of December twenty nineteen. The documentation of the S G P four library for Python uses it as an example, so that you can compare your results.
[tle.2 | normal | sgp4 2.27 documentation, Double-checking your TLE lines; sgp4/io.py, twoline2rv]
The format comes from punched cards. A field is defined only by the numbers of its columns. There are no separators and no names. The inclination, for example, is in the columns nine to sixteen of the second line. A blank is therefore part of the data, and a program must not split the line at the blanks.
[tle.3 | normal | Vallado §2.4.2, p. 107, Fig. 2-19]
The first line identifies the object and the time. It contains the catalogue number, the international designator with the year, the number and the piece of the launch, and the epoch. Then follow two derivatives of the mean motion and the drag parameter B star. The last field in front of the checksum is the number of the element set.
[tle.4 | normal | Vallado §2.4.2, p. 107, Fig. 2-19]
The second line contains the orbit. After the catalogue number come the inclination, the right ascension of the ascending node, the eccentricity, the argument of perigee, the mean anomaly and the mean motion. The last field is the number of revolutions at the epoch.
[tle.5 | normal | sgp4/io.py, compute_checksum]
Column sixty-nine is a checksum. It is the sum of all digits in the first sixty-eight columns, modulo ten. A minus sign counts as one, and all other characters count as zero. One wrong digit always changes the sum. Two digits in the wrong order don't change it, and this is a frequent error when data is typed by hand.
[tle.6 | normal | sgp4 2.27 documentation, Double-checking your TLE lines]
A lost blank is more dangerous. In our example one blank less in front of the right ascension makes eleven degrees out of two hundred and eleven. The sum of the digits is still correct, because blanks don't count. The length of the line reveals the error. So a reader checks the length first, and only then the checksum.
[tle.7 | normal | -]
A robust reader therefore makes five checks. Both lines have sixty-nine characters. They begin with one and two. Both contain the same catalogue number. Both checksums are correct. And all values are in their physical range. A set that fails one of the checks is rejected with a message. It must never be repaired automatically.
[tle.8 | normal | CelesTrak GP data; sgp4 2.27 documentation, Using OMM elements instead of TLE]
The catalogue number has only five digits, and since July twenty twenty-six new objects receive numbers above one hundred thousand. One extension of the format replaces the first digit by a letter. The long-term replacement is the Orbit Mean Elements Message, which has named fields and is available as text, J SON or X M L. It contains the same mean elements, so the rest of this lecture is valid for both formats.
[tle.9 | key | sgp4/io.py, twoline2rv and compute_checksum]
A two-line element set has fixed columns and a weak checksum. Read it by columns, check length, line numbers, catalogue numbers, checksums and ranges, and reject a set that isn't correct.

## fld | 2 · Fields of the element set
[fld.1 | normal | Vallado §2.4.2, pp. 106–107, Fig. 2-19]
The angles are given in degrees with four decimals. One unit of the last decimal corresponds to twelve metres at the radius of this orbit. The eccentricity has an implied decimal point. The seven digits in the file mean zero point zero zero zero seven four one seven. A reader that forgets the point produces an impossible eccentricity, and the check of the range finds it.
[fld.2 | normal | Vallado §2.4.2, p. 106, Eq. (2-97)]
Instead of the semi-major axis the set contains the mean motion, in revolutions per day. The station makes about fifteen and a half revolutions per day, so one revolution takes ninety-three minutes. The published value is a mean value in the definition of Kozai. The propagator converts it internally into the definition that its equations need.
[fld.3 | normal | Vallado §2.4.2, p. 106; sgp4/io.py, twoline2rv]
The epoch is a time in U T C. The first two digits are the year. Fifty-seven to ninety-nine belong to the last century, and smaller numbers to this one. Then follows the day of the year with eight decimals. The number one is the first of January at midnight, not zero. In our example day three hundred and forty-three is the ninth of December.
[fld.4 | normal | -]
The count from one is a classic error in the software. If the first of January is counted as zero, the epoch is wrong by one day. The station makes fifteen and a half revolutions in this day. The calculated position is therefore almost exactly on the opposite side of the Earth. For another satellite the error could be a small angle, which is more difficult to find.
[fld.5 | normal | Vallado §2.4.2, pp. 106–107, Eq. (2-97), Fig. 2-19]
B star describes the drag. It is proportional to the drag coefficient and the area, and inversely proportional to the mass. So a large value means a strong influence of the drag. This is the opposite of the ballistic coefficient in this course. The unit is one divided by the radius of the Earth, and the field has an implied decimal point and an exponent.
[fld.6 | normal | Vallado §2.4.2, p. 106; Acciarini et al. 2024, §1, p. 2]
The value isn't a measured property of the satellite. It is a free parameter of the orbit determination, and it absorbs errors of the force model. Manoeuvres, solar radiation pressure and errors in the gravity model go into it. It can even be negative. Don't derive the mass or the area of a satellite from it.
[fld.7 | normal | -]
The influence on the prediction is large. We propagate the example a second time with B star equal to zero and compare the positions. After one day the difference is about one kilometre, after three days nine, and after seven days forty-seven. After two weeks it is almost one hundred and ninety kilometres. It grows approximately with the square of the time, as we know it from the drag.
[fld.8 | key | Vallado §2.4.2, pp. 106–107]
The angles are in degrees, the mean motion in revolutions per day, and the epoch in U T C with a day count from one. B star is a parameter of the fit and not a property of the satellite.

## mean | 3 · Mean elements
[mean.1 | normal | Vallado §2.4.2, p. 106]
The elements in the previous lectures were osculating. They follow directly from the position and the velocity at one moment. The elements in the set are different. All of them are mean values. This difference is the reason for the most important rule of this lecture, that the set must be used only with its own propagator.
[mean.2 | normal | -]
We calculate the states of the station with S G P four and convert each state into the osculating semi-major axis. The plot shows the deviation from its average over three revolutions. The flattening of the Earth causes an oscillation with two periods per revolution. The distance between the highest and the lowest value is twelve kilometres.
[mean.3 | normal | Vallado §9.7.2, pp. 692–693]
An analytical theory separates this motion into three parts. The secular part grows with time. The long-periodic part follows the rotation of the perigee. The short-periodic part has the period of the revolution or a fraction of it. A mean element contains only the slow part, and the theory adds the periodic terms when it calculates a position.
[mean.4 | normal | Vallado §9.7.4, p. 698]
What remains after the separation depends on the theory. The definitions of Kozai and Brouwer differ, and so do the numbers for the same orbit. Mean elements of different theories can't be exchanged. A mean element is therefore not simply an average over a set of data. It is a constant that belongs to a particular set of equations.
[mean.5 | normal | -]
A test shows the size of the error. We put the elements of the example into the formulas for the two-body problem, as if they were osculating, and compare the result with S G P four at the epoch. The difference is seven point six kilometres. Almost seven of them are radial. This is the error at the time zero, before any propagation.
[mean.6 | normal | -]
If you need an initial state for a numerical propagator, run S G P four at the epoch and use its position and velocity. This state contains the periodic terms. It is given in a special frame, which we treat in section six. The accuracy is still only the accuracy of the set, and a better propagator doesn't improve the initial state.
[mean.7 | normal | Acciarini et al. 2024, §1, p. 2; Levit & Marshall 2010, §2, p. 3]
In the other direction there is no simple formula. A new set is the result of a least-squares fit. The mean elements and B star are changed until the output of the propagator agrees with the observations. For low orbits, the observations of about ten days are used. If your satellite has a G P S receiver, you can fit such a set yourself.
[mean.8 | key | Vallado §2.4.2, p. 106; Acciarini et al. 2024, §1, p. 2]
The elements are mean elements of a particular theory. Used as osculating elements they cause an error of kilometres already at the epoch. Convert them only by running the propagator that belongs to them.

## sgp | 4 · The SGP4 propagator
[sgp.1 | normal | Vallado §9.7.4, pp. 696–697]
The development of the simplified general perturbations models began in the nineteen sixties. In nineteen eighty the source code and most of the equations were published in the third Spacetrack Report. In two thousand and six Vallado and three colleagues published a corrected version with test cases. The common libraries, also the one in this course, are based on this code.
[sgp.2 | normal | Vallado §9.7.2, pp. 692–693; §9.7.4, p. 698]
The calculation is a chain of formulas. The mean elements are brought to the requested time with the secular rates of gravity and drag. Then the long-periodic and the short-periodic terms are added. The last step converts the result into position and velocity. There is no integration with steps, so the calculation time doesn't depend on the prediction interval.
[sgp.3 | normal | Vallado §9.7.4, p. 698]
The model of the forces is simple. The gravity field has only a few zonal terms. The density of the atmosphere is static and decreases with the altitude. The attraction of the Sun and the Moon and the resonances are partly included. The present solar activity isn't an input, it can only appear indirectly in the fitted value of B star.
[sgp.4 | normal | sgp4 2.27 documentation, introduction; Vallado §9.7.4, p. 697]
For orbits with a period of two hundred and twenty-five minutes and longer, a second branch of the model is used. It contains the terms for the Sun, the Moon and the resonances. The limit corresponds to an altitude of about five thousand nine hundred kilometres for a circular orbit. The library selects the branch automatically. A complete test therefore needs sets from both sides of the limit.
[sgp.5 | normal | sgp4 2.27 documentation, Gravity]
The constants of the Earth model are part of the definition. The library uses the older constants from nineteen seventy-two, because the published sets are most likely produced with them. More modern constants make the result worse. In our example the difference is fifteen metres at the epoch and half a kilometre after two weeks. It is small, but systematic and avoidable.
[sgp.6 | normal | sgp4 2.27 documentation, Usage]
The interface has three properties that you have to handle. The time is a Julian date, divided into two numbers, because a single number has steps of forty microseconds. The output is in kilometres and kilometres per second, while this course uses metres. And the function returns an error code. If it isn't zero, the position must not be used.
[sgp.7 | normal | Vallado §9.7.4, p. 697; sgp4 2.27 documentation, introduction]
The verification of your own integration is easy, because reference results exist. The documentation gives the position of our example for twenty forty-two U T C on the same day. Different implementations of the code agree within a tenth of a millimetre. A deviation of metres is therefore not a numerical effect. It indicates other constants, another time or another version of the model.
[sgp.8 | key | Vallado §9.7.4, pp. 696–698]
S G P four is a set of closed formulas with a simplified force model. Use it with the constants from nineteen seventy-two, convert the units, check the error code, and verify the integration with the published test cases.

## acc | 5 · Accuracy and age
[acc.1 | normal | Vallado §2.4.2, p. 107, Fig. 2-19; §9.7.2, p. 692]
The format contains no information about the accuracy. There is no covariance and no quality flag. The user has to assume the error. For theories of this kind the total position error at the epoch is at best about one kilometre. This is a property of the model, and it can't be removed by a better computer.
[acc.2 | normal | sgp4 2.27 documentation, introduction; Levit & Marshall 2010, §3, p. 5]
The error grows with the distance from the epoch. The documentation of the library gives one to three kilometres per day. A study with four satellites that are tracked by laser found a typical growth of one and a half kilometres per day. The spherical satellites in this study can't manoeuvre, so the numbers describe the undisturbed case.
[acc.3 | normal | -]
The table converts these rates into errors of position and time. After three days we expect three to nine kilometres, after seven days seven to twenty-one. Most applications need the error in time. If the whole error lies along the track, it is divided by the orbital velocity. Seven days then correspond to roughly one to three seconds.
[acc.4 | normal | -]
In low orbits the reason for the growth is mainly the drag, as in the previous lecture. An error of the density changes the period, and the position along the track deviates more and more. During a geomagnetic storm the error grows faster than the table shows. After such an event, use a new set as soon as one is available.
[acc.5 | normal | -]
A manoeuvre makes the set invalid. S G P four has no input for thrust. A change of only one metre per second in the direction of flight shifts the satellite by about two hundred and sixty kilometres along the track within one day. Your own planned manoeuvres have to be marked in the processing, so that old sets aren't used after them.
[acc.6 | normal | Levit & Marshall 2010, §1, p. 2]
For the avoidance of collisions the accuracy isn't sufficient. Predictions with these sets imply far too many possible collisions, each with a very small probability. They can't justify a manoeuvre. They are suitable as a first filter, which selects the objects for a calculation with better data. Such data must have a covariance.
[acc.7 | normal | sgp4 2.27 documentation, Epoch]
In operation you can measure the quality yourself. When a new set arrives, propagate the previous one to the new epoch and compare the two positions. A sudden increase of the difference indicates a manoeuvre, a storm or a wrong assignment of the object. As a rule, a set isn't useful for more than about two weeks before or after its epoch.
[acc.8 | key | Vallado §9.7.2, p. 692; Levit & Marshall 2010, §3, p. 5]
Assume an error of about one kilometre at the epoch and a growth of one to three kilometres per day. Record the age of the set with every result, and compare consecutive sets.

## teme | 6 · TEME and Earth-fixed coordinates
[teme.1 | normal | Vallado §3.7.4, p. 231]
The result of S G P four is given in a frame with the name T E M E. This means true equator, mean equinox. Its z axis is the true axis of the Earth at the date. Its x axis lies in the true equator, but it isn't the axis of any standard frame. The frame has its origin in the centre of the Earth and doesn't rotate with it.
[teme.2 | normal | -]
This frame isn't the J two thousand frame. The axis of the Earth moves because of precession, and in twenty nineteen the two frames differ by zero point two eight degrees. If we interpret the position of the example as a J two thousand vector, the error is seventeen kilometres. For another point of the orbit it can reach thirty-three.
[teme.3 | normal | Vallado §3.7.4, pp. 232–233, Table 3-6]
The error increases every year, by more than one and a half kilometres in this orbit. It is hard to detect. The magnitudes of the position and the velocity are correct, and also the energy and the period. Only a comparison with a position from another source shows it. For that reason, a message with a state vector must contain the name of the frame.
[teme.4 | normal | Vallado §3.7.4, p. 233, Eq. (3-90)]
The way to the Earth-fixed frame is a single rotation about the z axis. The angle is the Greenwich mean sidereal time in the definition of nineteen eighty-two. It has to be the mean angle and not the apparent one, because this frame uses the mean equinox. The rotation matrix is the passive matrix R three from the first module.
[teme.5 | normal | Vallado §3.5.2, p. 188, Eq. (3-47); §3.5.1, p. 180]
The angle follows from a polynomial in the time since the year two thousand. At the epoch of the example it is three hundred and twenty-seven point eight degrees. The argument is the time U T one. If U T C is used instead, the time is wrong by less than zero point nine seconds. On the ground this is less than four hundred and twenty metres.
[teme.6 | normal | Vallado §3.7.4, pp. 232–233, Table 3-6]
The result is called pseudo Earth-fixed, because the motion of the pole is neglected. In the example of the textbook this motion is sixteen metres. Compared with the error of the element set, both simplifications are acceptable. For a precise orbit from a G P S receiver they aren't, and the complete transformation from the third module is necessary.
[teme.7 | normal | Vallado §3.7.4, p. 233]
If another program needs inertial coordinates, first rotate into the pseudo Earth-fixed frame. From there use the standard transformation into the frame that is required. This is the preferred way, because no official definition of the T E M E frame exists. Astronomy libraries offer this conversion, and you should use it instead of your own approximation.
[teme.8 | key | Vallado §3.7.4, pp. 231–233, Eq. (3-90)]
S G P four delivers coordinates in its own frame, true equator and mean equinox. One rotation by the Greenwich mean sidereal time leads to the Earth-fixed frame. A direct use as J two thousand coordinates is wrong by many kilometres.

## trk | 7 · Geodetic coordinates and ground track
[trk.1 | normal | Vallado §3.2.2, pp. 134–136, Fig. 3-3]
For a map we need the latitude, the longitude and the height. The reference surface is an ellipsoid. The geocentric latitude is measured at the centre of the Earth. The geodetic latitude uses the local normal of the ellipsoid and gives its inclination to the equatorial plane. Maps and the coordinates of ground stations use the geodetic latitude.
[trk.2 | normal | Vallado §3.4.4, p. 170]
The two values are equal at the equator and at the poles. The largest difference is zero point one nine degrees, at a latitude of forty-five degrees. On the ground this corresponds to twenty-one kilometres. The height is affected as well. At the epoch of the example the height above the ellipsoid is four hundred and twenty-two kilometres. The radius minus the equatorial radius is only four hundred and nine.
[trk.3 | normal | Vallado §3.2.2, p. 138, Eq. (3-7); §3.4.4, pp. 170–173]
The direction from geodetic to Cartesian coordinates is a closed formula. It uses the radius of curvature N, which depends on the latitude. The inverse direction usually needs an iteration for the latitude. Close to the poles the formula for the height divides by a small number and needs a special case. A test converts points from all regions forward and back and compares them.
[trk.4 | normal | Vallado §2.7, pp. 120–123]
The ground track is the sequence of the points directly below the satellite. The map shows the first revolution of the example. The highest latitude is almost equal to the inclination. Here it is fifty-one point eight degrees, slightly more than the inclination of fifty-one point six, because the map uses the geodetic latitude.
[trk.5 | normal | Vallado §2.7, pp. 121–122; §9.6.1, p. 659]
The next revolution crosses the equator further to the west. The Earth turns by twenty-three point three degrees while the station makes one revolution from node to node. The calculated shift is twenty-three point six degrees. The additional zero point three degrees are the regression of the node, which we know from the second lecture of this module.
[trk.6 | normal | -]
At the equator this shift is a distance of two thousand six hundred kilometres. An instrument with a narrower field of view therefore leaves gaps between two revolutions. The station crosses the equator fifteen times per day in the direction to the north. How the tracks of the following days fill the gaps is a decision in the design of the orbit.
[trk.7 | normal | -]
Three simple checks find most errors in a ground track. The highest latitude must agree with the inclination. The shift must agree with the rotation of the Earth during one revolution. And it must be directed to the west. If the rotation is implemented with the wrong sign, the track has the correct shape, but it moves to the east.
[trk.8 | key | Vallado §2.7, pp. 120–123; §3.4.4, p. 170]
Use the geodetic latitude for maps and stations. The ground track of a low orbit shifts to the west with every revolution. Its highest latitude and its shift are checks for the whole chain.

## vis | 8 · Passes over a ground station
[vis.1 | normal | Vallado §4.4.3, pp. 262–263, Eq. (4-6)]
A ground station is given by its geodetic coordinates. We convert them into an Earth-fixed position and subtract it from the position of the satellite. The result is the vector from the station to the satellite. Its component along the local vertical, divided by its length, is the sine of the elevation. The vertical is the normal of the ellipsoid.
[vis.2 | normal | -]
As an example we use a station at forty-eight degrees north and eleven degrees east. The first pass begins shortly before the epoch. The satellite rises in the west at a distance of two thousand four hundred kilometres. After five point four minutes it reaches an elevation of fifty-two degrees at a distance of five hundred and twenty kilometres. After ten point eight minutes it sets.
[vis.3 | normal | Vallado §4.2.1, p. 247]
Close to the horizon, terrain and buildings block the line of sight, and the signal passes through much more atmosphere. An elevation mask defines from which elevation a pass is used. With a mask of ten degrees, only six and a half of the ten point eight minutes remain. The mask must be stated together with every contact time.
[vis.4 | normal | -]
In twenty-four hours there are seven passes over this station. Five of them reach more than forty degrees. The other two stay below ten degrees and are lost with the mask. The usable passes follow each other in consecutive revolutions, and after the second pass there are fifteen hours without contact. This gap is important for the autonomy of the satellite and for its memory.
[vis.5 | normal | -]
Above the horizon the total contact time is seventy minutes per day. With the mask of ten degrees it is thirty-three minutes. A link with two megabits per second can then transfer about three point nine gigabits per day. The budget for the data volume needs this calculation over several weeks, because the passes change from day to day.
[vis.6 | normal | -]
The prediction is also necessary for the frequency. During the first pass the distance changes with up to six point nine kilometres per second. At two point two gigahertz the received frequency is shifted by up to fifty kilohertz in both directions. The change is fastest at the highest elevation. The receiver compensates for it with the predicted range rate.
[vis.7 | normal | -]
Now we combine this with the error of the element set. An error of ten kilometres along the track shifts the pass by one point three seconds. At the horizon this is negligible. At the highest elevation of the first pass, the direction is wrong by one point one degrees. If the antenna has a narrow beam, this error limits the permitted age of the set.
[vis.8 | normal | -]
The requirement is derived in this order. The width of the beam gives the permitted pointing error. The smallest distance converts it into a permitted position error. The growth of the error then gives the maximum age of the set. For one degree and five hundred kilometres the result is about nine kilometres. With the largest growth, this is reached after two and a half days.
[vis.9 | key | Vallado §4.4.3, pp. 262–263]
The elevation follows from the Earth-fixed vector to the satellite and the normal of the ellipsoid. Contact time and data volume depend on the elevation mask, and the pointing requirement limits the age of the element set.

## recap | Summary
[recap.1 | normal | Vallado §2.4.2, pp. 106–107; Acciarini et al. 2024, §1, p. 2]
A two-line element set contains mean elements in a format with fixed columns. It is valid only together with S G P four. The reader has to check the format, because the checksum alone doesn't find every error. B star is a parameter of the fit.
[recap.2 | normal | Vallado §9.7.2, p. 692; §3.7.4, p. 233, Eq. (3-90)]
The position has an error of about one kilometre at the epoch, and it grows by one to three kilometres per day. The result is given in the T E M E frame. A rotation by the Greenwich mean sidereal time gives Earth-fixed coordinates, and the ellipsoid gives the latitude and the height.
[recap.3 | normal | -]
In the lesson you write the parser with its checks, the transformation into the Earth-fixed frame, the geodetic conversion and the elevation. You compare your own propagator with S G P four and explain the difference. On paper you derive the elevation above a spherical Earth.
[recap.4 | normal | -]
This completes the module about perturbations. You can now model the orbit of a satellite, and you can use the published orbits of others. The next module begins with random vectors and least squares. They are the basis for determining an orbit or an attitude from measurements with errors.
