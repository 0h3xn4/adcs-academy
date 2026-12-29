# m03.L4 Reference frames and time systems

## open | Introduction
[open.1 | normal | Vallado §3.3.2, pp. 151–153]
This lecture treats the reference frames and the time systems that are used for a satellite in an Earth orbit. A position has a meaning only together with a frame and a time scale. Both are part of every interface between orbit determination, attitude control and ground segment.
[open.2 | normal | Vallado §3.5, p. 174]
The orbit propagator works in an inertial frame. A navigation receiver, a ground station and a map use a frame that is fixed to the Earth. The attitude control uses a frame that moves with the satellite. The task is to convert between these frames without errors.
[open.3 | normal | -]
Errors of this kind are common in integration, and they are difficult to see. The orbit looks correct, the numbers have the correct magnitude, but the satellite points to a wrong place on the ground. A mistake of eighteen seconds in time is a mistake of one hundred and thirty-seven kilometres along a low orbit.
[open.4 | normal | - | pause]
We use a simplified transformation between the inertial and the Earth-fixed frame. It is a rotation about one axis. The complete transformation with precession, nutation and polar motion is described, but not derived. One section gives the size of the terms that we neglect.
[open.5 | normal | - | pause]
The lecture has eight sections. We begin with the time scales and the Julian date. Then we define sidereal time and use it to rotate positions and velocities into the Earth-fixed frame. A section on the limits of this rotation follows. The last two sections treat geodetic coordinates and local orbital frames.
[open.6 | key | -]
After this lecture you can compute the Julian date and the rotation angle of the Earth, transform a state into the Earth-fixed frame, convert a position into latitude, longitude and height, build the local orbital frames, and estimate the error of the simplified model.

## time | 1 · Time scales
[time.1 | normal | Vallado §3.5.3, p. 190]
Two physical processes define time in this field. The first is an atomic transition. The S I second is a fixed number of periods of the radiation of the caesium atom. International Atomic Time, T A I, counts these seconds. It is uniform, and it doesn't depend on the Earth.
[time.2 | normal | Vallado §3.5.1, pp. 179–180]
The second process is the rotation of the Earth. The time scale U T one follows from the observed rotation angle. The rotation isn't uniform, so U T one isn't a uniform time scale. It is an angle in the unit of time, and this angle is what the frame transformation needs.
[time.3 | normal | Vallado §3.5.1, p. 180]
Coordinated Universal Time, U T C, is the compromise between them. It has atomic seconds, and leap seconds are inserted so that it stays within zero point nine seconds of U T one. Civil time and most ground systems are based on U T C.
[time.4 | normal | Vallado §3.5.4, pp. 190–191, Table 3-4; IERS Bulletin C 72]
The difference between atomic time and U T C is a whole number of seconds. At the end of twenty twenty-six it is thirty-seven seconds. It has to be taken from a table, because the leap seconds follow from observations and can't be computed in advance. Such a table is a configuration item of the software.
[time.5 | normal | Vallado §3.5.1, p. 181; §3.5.4, p. 191, Table 3-4]
G P S time has no leap seconds. Its difference to atomic time is always nineteen seconds, so at present it is eighteen seconds ahead of U T C. A navigation receiver can deliver either of them. An exchange of the two causes the error of eighteen seconds that was mentioned in the introduction.
[time.6 | normal | Vallado §3.5.4, p. 190, Eq. (3-49)]
Terrestrial Time, TT, is the time scale for the ephemerides of the Sun, the Moon and the planets. It is ahead of atomic time by thirty-two point one eight four seconds. The epoch J two thousand is defined in this scale. For the direction to the Sun the difference is negligible, for precise orbit determination it isn't.
[time.7 | normal | Vallado §3.2, p. 132; §3.5.1, p. 180]
In this course we set U T one equal to U T C. The error is below zero point nine seconds. The surface of the Earth moves with four hundred and sixty-five metres per second at the equator, so the position on the ground is wrong by at most about four hundred metres.
[time.8 | normal | -]
In a flight system it is good practice to compute with one uniform time scale, for example G P S time. The conversion to U T C is done only at the interfaces to operators, and the conversion to U T one only in the frame transformation. A leap second then can't disturb a filter or a controller.
[time.9 | key | Vallado §3.5.1, pp. 180–181]
Atomic time is uniform, U T one is the rotation of the Earth, and U T C connects the two with leap seconds. Every time stamp needs the name of its time scale.

## jd | 2 · Julian date
[jd.1 | normal | Vallado §3.5.1, pp. 182 and 184]
Calendar dates aren't suitable for computations. Months have different lengths, and there are leap years. The Julian date solves this problem. It is one number, the number of days since noon on the first of January, four thousand seven hundred and thirteen B C. A time interval is a simple difference.
[jd.2 | normal | Vallado §3.5.1, p. 183, Algorithm 14; M&C §2.6.3, p. 33, Eq. (2.68)]
This algorithm converts a calendar date between the years nineteen hundred and twenty-one hundred. The first two terms count the days of complete years with their leap days. The third term counts the months. The operator I N T truncates towards zero. The last term is the fraction of the day.
[jd.3 | normal | Vallado §3.5.1, pp. 183–184, Algorithm 14]
As an example we take the fifteenth of June, twenty twenty-seven, at eight hours twenty. The year terms are seven hundred and forty-three thousand nine hundred and nine, and minus three thousand five hundred and forty-nine. The month term is one hundred and eighty-three. The result is two million four hundred and sixty-one thousand five hundred and seventy-one point eight four seven.
[jd.4 | normal | Vallado §3.5.1, pp. 182–183]
The Julian day starts at noon. A date at midnight therefore ends with point five. This half day is a frequent source of errors. The Modified Julian Date subtracts two million four hundred thousand point five, so it starts at midnight and has fewer digits.
[jd.5 | normal | Vallado §3.5.1, p. 184, Eq. (3-42)]
The reference epoch J two thousand has the Julian date two million four hundred and fifty-one thousand five hundred and forty-five. The models for the rotation of the Earth and for the ephemerides use the time since this epoch in Julian centuries. One century has thirty-six thousand five hundred and twenty-five days.
[jd.6 | normal | Vallado §3.5.1, p. 183]
The Julian date is a large number, and this limits its resolution. A double-precision number of this size has a spacing of forty microseconds. A satellite in low orbit moves thirty centimetres in this time. With single precision the spacing is a quarter of a day, which makes the value useless.
[jd.7 | normal | Vallado §3.5.1, p. 183]
The solution is to store the date in two parts, the whole day and the fraction of the day. Another solution is a counter of seconds since a mission epoch. Flight software normally uses integers for this purpose, because an integer doesn't lose resolution during the mission.
[jd.8 | key | Vallado §3.5.1, pp. 182–184]
The Julian date is a continuous count of days that starts at noon. The time argument of the models is the number of Julian centuries since J two thousand.

## sid | 3 · Sidereal time
[sid.1 | normal | Vallado §3.5, p. 176, Fig. 3-21]
The transformation needs the rotation angle of the Earth with respect to the inertial frame, not with respect to the Sun. The two are different, because the Earth moves around the Sun. From one noon to the next the Earth turns a little more than one revolution.
[sid.2 | normal | Vallado §3.5, p. 176; §3.5.1, p. 180]
One revolution with respect to the stars takes twenty-three hours, fifty-six minutes and four seconds. This is the sidereal day. The solar day of twenty-four hours is almost four minutes longer. A simulation that rotates the Earth once in twenty-four hours has an error of one degree after the first day.
[sid.3 | normal | Vallado §3.5.2, p. 185; M&C §2.6.3, pp. 32–33, Fig. 2.3]
The angle is measured in the equatorial plane. It starts at the x axis of the inertial frame, which is the direction of the mean vernal equinox, and ends at the Greenwich meridian. It is called Greenwich Mean Sidereal Time, G M S T. It is positive towards the east.
[sid.4 | normal | Vallado §3.5.2, p. 188, Eq. (3-47)]
The model of the International Astronomical Union from nineteen eighty-two is a polynomial of the third degree. The argument is the time in Julian centuries since J two thousand, in the scale U T one. The result is in seconds of time. The large linear term contains the daily rotation, and the higher terms are small corrections.
[sid.5 | normal | M&C §2.6.3, p. 34]
The result has to be converted into an angle. It is reduced to one day by a modulo operation with eighty-six thousand four hundred seconds. A complete revolution corresponds to this interval, so one second of time is one part in two hundred and forty of a degree.
[sid.6 | normal | -]
For our date the argument is zero point two seven four five centuries. The polynomial gives about eight hundred and sixty-nine million seconds. This is ten thousand and fifty-five complete revolutions, and a remainder of six thousand eight hundred and fifteen seconds. The angle is twenty-eight point four degrees.
[sid.7 | normal | -]
A rough check needs no software. In the middle of June the right ascension of the Sun is about eighty-five degrees, and at noon the Greenwich meridian points approximately to the Sun. At eight twenty it is three hours and forty minutes earlier, or fifty-five degrees less. The estimate is thirty degrees, close to the result.
[sid.8 | normal | Vallado §3.5.2, p. 188, Example 3-5]
Such an estimate detects errors of the time zone, of the half day and of the unit. The exact test uses a published reference value. The book of Vallado contains one, and the lesson uses it. The deviation has to be on the level of rounding, about one millionth of a degree.
[sid.9 | key | Vallado §3.5.2, p. 188, Eq. (3-47); M&C §2.6.3, p. 34]
Greenwich Mean Sidereal Time is the angle from the vernal equinox to the Greenwich meridian. It is a polynomial of the U T one time.

## rot | 4 · Transformation of the position
[rot.1 | normal | Vallado §3.3.2, pp. 151–153; M&C §2.6.3, p. 32]
Both frames have their origin at the centre of the Earth, and both have the z axis along the rotation axis. The Earth-Centred Inertial frame, E C I, doesn't rotate. The axes of the Earth-Centred Earth-Fixed frame, E C E F, are fixed to the crust, and its x axis passes through the Greenwich meridian.
[rot.2 | normal | M&C §2.6.3, p. 32, Eq. (2.67)]
The transformation is a passive rotation about the z axis by the sidereal angle. It uses the elementary matrix R three from module one. The vector itself doesn't change. We only compute its components in the other frame.
[rot.3 | normal | -]
In the example a satellite is above the equator at five hundred and fifty kilometres, and its inertial position has an angle of seventy-five degrees from the x axis. The Greenwich meridian is at twenty-eight point four degrees. The longitude of the satellite is the difference, forty-six point six degrees east.
[rot.4 | normal | -]
This example is also a test of the sign. With the transposed matrix the longitude would be one hundred and three point four degrees. The error is twice the sidereal angle. The norm of the vector and the latitude are correct in both cases, so a test of these quantities doesn't detect the error.
[rot.5 | normal | M&C §2.6.3, p. 32, Eq. (2.67)]
The inverse transformation is the transpose of the matrix. It is used for ground stations. A station has constant coordinates in the Earth-fixed frame. For the pointing of an antenna its position is transformed into the inertial frame at each time step, and the difference to the satellite position gives the direction.
[rot.6 | normal | Vallado §3.3.2, p. 153]
The gravity field of the Earth is also fixed to the crust. A propagator with a detailed gravity model transforms the position into the Earth-fixed frame, evaluates the acceleration there, and transforms the result back. The frame transformation is therefore evaluated at each step of the integration.
[rot.7 | normal | -]
The ground track is another application. In the inertial frame the orbit is a closed ellipse. In the Earth-fixed frame the same motion is an open curve, because the Earth rotates below the orbit. Its projection onto the surface is the ground track, and it shows which regions the satellite can observe.
[rot.8 | key | M&C §2.6.3, p. 32, Eq. (2.67)]
The Earth-fixed position is R three of the sidereal angle times the inertial position. A sign error remains invisible in the norm and in the latitude.

## vel | 5 · Transformation of the velocity
[vel.1 | normal | Vallado §3.4.2, p. 167, Eq. (3-25)]
The velocity needs more than a rotation. The Earth-fixed frame rotates, so an object at rest in this frame has a velocity in the inertial frame. The transport theorem from module two connects the two time derivatives. The difference is the cross product of the angular velocity of the Earth and the position.
[vel.2 | normal | Vallado §3.2, p. 132]
The angular velocity of the Earth is seven point two nine two times ten to the minus five radians per second. It is parallel to the z axis of both frames. At the altitude of five hundred and fifty kilometres the cross product has a magnitude of up to five hundred and five metres per second.
[vel.3 | normal | -]
The satellite has an inertial velocity of seven point five nine kilometres per second at this altitude. If only the rotation is applied, the velocity has the correct magnitude in the inertial sense, but it is wrong by seven percent relative to the ground. Two receivers with different conventions show exactly this difference.
[vel.4 | normal | -]
The effect is important for the attitude control of an Earth observation satellite. Consider a sun-synchronous orbit with an inclination of ninety-seven point six degrees. When the satellite crosses the equator, the ground below it moves to the east with the rotation of the Earth.
[vel.5 | normal | -]
The velocity relative to the ground then differs from the inertial velocity by an angle of three point seven degrees. A line camera needs its lines perpendicular to the motion over the ground. The satellite therefore performs a yaw rotation by this angle, and the angle varies with the latitude. This is called yaw steering.
[vel.6 | normal | Vallado §3.4.2, p. 167, Eq. (3-25)]
The order of the operations is important. All vectors in one equation need components in the same frame. The cross product may be formed in either frame, but not with a position from one frame and a velocity from the other. In the lesson you write this function in Earth-fixed components.
[vel.7 | normal | -]
A numerical test is simple. The position is transformed at two times that differ by a small step, and the difference quotient is compared with the velocity function. This test needs no reference data, and it detects a wrong sign as well as a missing cross product.
[vel.8 | key | Vallado §3.4.2, p. 167, Eq. (3-25)]
The inertial velocity is the relative velocity plus omega cross r. The second term is about half a kilometre per second in a low orbit.

## lim | 6 · Limits of the simple rotation
[lim.1 | normal | Vallado §3.7, p. 204, Eq. (3-57)]
The complete transformation consists of four rotations. Precession and nutation describe the motion of the rotation axis in space. The sidereal rotation follows. The last matrix describes polar motion, which is the motion of the axis with respect to the crust. We use only the sidereal rotation.
[lim.2 | normal | Vallado §3.7, p. 206, Fig. 3-25]
The Sun and the Moon exert a torque on the equatorial bulge of the Earth. The rotation axis therefore moves on a cone with a half angle of twenty-three point five degrees and a period of about twenty-six thousand years. This is precession. The vernal equinox moves by about fifty arc seconds per year.
[lim.3 | normal | Vallado §3.7, p. 206]
Fifty arc seconds are a small angle, but they accumulate. From the epoch J two thousand to our date in June twenty twenty-seven the sum is zero point three eight degrees. At the radius of a low orbit this corresponds to forty-six kilometres. Precession is by far the largest of the neglected terms.
[lim.4 | normal | Vallado §3.7, pp. 206–207]
Nutation is a periodic motion of the axis with a small amplitude, up to seventeen arc seconds in longitude. In a low orbit this is a position error of up to six hundred metres. The sidereal angle has a corresponding correction, the difference between apparent and mean sidereal time.
[lim.5 | normal | Vallado §3.7, p. 209, Table 3-5]
Polar motion is the smallest term. The pole moves by up to about nine metres on the surface. It can't be predicted accurately over a long time, so the values are published together with the difference between U T one and U T C. These quantities are called Earth orientation parameters.
[lim.6 | normal | Vallado §3.7, p. 207]
What does this mean for our inertial frame? With a rotation about one axis, the frame is defined by the equator and the equinox of the current date, not by those of J two thousand. The two frames may not be mixed. A star catalogue, for example, gives directions in a frame that is close to J two thousand.
[lim.7 | normal | -]
The consequence for the attitude is direct. A star tracker measures the attitude relative to the frame of its catalogue. If the orbit is given in a frame of date and the difference is ignored, the pointing error is about zero point four degrees. For a camera with a narrow field of view the target isn't in the image.
[lim.8 | normal | Vallado §3.7, pp. 204–205]
For ground tracks, contact times and studies the simple rotation is sufficient, provided that all vectors use the same frame. An operational system uses a tested library with the complete model and current Earth orientation parameters. Its name and version belong in the interface document.
[lim.9 | key | Vallado §3.7, p. 204, Eq. (3-57); p. 206]
The simple rotation neglects precession, nutation and polar motion. Between J two thousand and the frame of date there are already almost zero point four degrees.

## geo | 7 · Geodetic coordinates
[geo.1 | normal | Vallado §3.2.2, p. 134; M&C §2.6.3, p. 34]
A map needs latitude, longitude and height. These coordinates refer to a surface. The reference surface is an ellipsoid of revolution. The standard W G S eighty-four has an equatorial radius of six thousand three hundred and seventy-eight point one three seven kilometres, and the polar radius is twenty-one point four kilometres smaller.
[geo.2 | normal | Vallado §3.2.2, p. 134; M&C §2.6.3, p. 34, Fig. 2.4]
There are two definitions of latitude. The geocentric latitude belongs to the position vector and gives its elevation above the equatorial plane. The geodetic latitude belongs to the normal of the ellipsoid, which is the local vertical, and gives the inclination of this normal to the same plane. Maps and navigation receivers use the geodetic latitude.
[geo.3 | normal | M&C §2.6.3, p. 35, Eq. (2.76)]
The two agree at the equator and at the poles. The difference is largest near forty-five degrees, where it is zero point one nine degrees. On the ground this is twenty-one kilometres. A geocentric latitude in a target list therefore leads to an image of the wrong area.
[geo.4 | normal | M&C §2.6.3, p. 35, Eqs. (2.73) and (2.74)]
The conversion into Cartesian coordinates begins with the distance N, measured along the normal from the surface to the z axis. It depends on the latitude. The horizontal coordinates then follow from N plus the height, multiplied by the cosine of the latitude. You derive the z coordinate in the lesson.
[geo.5 | normal | M&C §2.6.3, p. 35, Eq. (2.74)]
As an example we take a ground station at sixty degrees north and twenty degrees east, at a height of fifty metres. The distance N is six thousand three hundred and ninety-four kilometres. The x coordinate is three thousand and four kilometres, and the y coordinate is one thousand and ninety-three.
[geo.6 | normal | Vallado §3.4.4, pp. 170–172; M&C §2.6.3, p. 35, Eq. (2.77)]
The inverse conversion is more difficult, because N depends on the unknown latitude. A common solution is an iteration that starts with the geocentric latitude. For the ground station the error is thirty-one metres after the first step, five centimetres after the second, and below a tenth of a millimetre after the third. Closed solutions exist as well.
[geo.7 | normal | Vallado §3.4.4, pp. 170–172]
The function has critical points. On the polar axis the longitude is undefined, and a height formula that divides by the cosine of the latitude fails. The function must also work for the height of a satellite, not only close to the surface. All of these cases belong in the test.
[geo.8 | normal | M&C §2.6.4, p. 36]
The ellipsoid also affects the pointing. The geocentric nadir points to the centre of the Earth, the geodetic nadir along the normal of the ellipsoid. At five hundred and fifty kilometres they differ by up to zero point one eight degrees, which is one point seven kilometres on the ground. A nadir mode has to state which one it uses.
[geo.9 | key | Vallado §3.2.2, p. 134; M&C §2.6.3, p. 35]
Geodetic latitude refers to the normal of the ellipsoid. An exchange with the geocentric latitude causes an error of up to twenty-one kilometres.

## loc | 8 · Local orbital frames
[loc.1 | normal | Vallado §3.3.3, pp. 155–156]
The last group of frames moves with the satellite. They are used for relative positions, for orbit errors and for the attitude of an Earth-pointing satellite. They are computed from the position and the velocity in the inertial frame, and they are the reference for most control modes.
[loc.2 | normal | Vallado §3.3.3, pp. 156–157, Fig. 3-15]
The first frame has a radial, an in-track and a cross-track axis. The radial axis is the unit vector of the position. The cross-track axis is the unit vector of the angular momentum. The in-track axis completes the right-handed set. We use the abbreviation R I C.
[loc.3 | normal | Vallado §3.3.3, pp. 156–157]
The in-track axis is perpendicular to the position, not parallel to the velocity. The two directions agree in a circular orbit. In the communication orbit with an eccentricity of zero point seven two, they differ by thirty-six degrees at a true anomaly of ninety degrees. A frame that follows the velocity exists as well, with another name.
[loc.4 | normal | -]
Errors of a predicted orbit are normally given in this frame, because the axes behave differently. An error in the orbital period accumulates along the track. The radial and the cross-track errors remain bounded in the two-body problem. One number for the distance error hides this information.
[loc.5 | normal | M&C §2.6.4, p. 36, Eq. (2.78)]
The second frame is the local-vertical, local-horizontal frame, L V L H. The z axis points to the centre of the Earth. The y axis is opposite to the orbit normal, and the x axis completes the set. In a circular orbit the x axis is parallel to the velocity.
[loc.6 | normal | M&C §2.6.4, p. 36, Eq. (2.79)]
Roll, pitch and yaw of an Earth-pointing satellite are the angles between the body frame and this frame. The matrix from the inertial frame into the orbital frame has the axes of the orbital frame as its rows. This is the same construction as in the first lecture of module one.
[loc.7 | normal | -]
The frame rotates with the orbital motion. In the orbit at five hundred and fifty kilometres the rate is zero point zero six three degrees per second, about the negative y axis. A satellite that is at rest in this frame has this rate in the inertial frame, and its gyroscopes measure it.
[loc.8 | normal | Vallado §3.3.3, pp. 156–157]
The names aren't standardized. Some documents use the name L V L H for the radial frame. Others order the axes in another way or reverse a sign. Such a difference corresponds to an attitude error of ninety or one hundred and eighty degrees. An interface document therefore defines each axis in words.
[loc.9 | key | Vallado §3.3.3, pp. 156–157; M&C §2.6.4, p. 36]
Local orbital frames are built from position and velocity. The in-track axis is parallel to the velocity only in special cases, and the name L V L H has several definitions.

## recap | Summary
[recap.1 | normal | Vallado §3.5.1, pp. 180–184; §3.5.2, p. 188, Eq. (3-47)]
Atomic time is uniform, and U T one describes the rotation of the Earth. The Julian date makes a calendar date usable in formulas. From it follows Greenwich Mean Sidereal Time, the angle between the inertial and the Earth-fixed frame.
[recap.2 | normal | M&C §2.6.3, p. 32, Eq. (2.67); Vallado §3.4.2, p. 167, Eq. (3-25)]
One rotation about the z axis transforms the position. The velocity needs the additional term omega cross r. The simple model neglects precession, nutation and polar motion, and it may only be used if all vectors refer to the same frame.
[recap.3 | normal | -]
In the lesson you implement the Julian date, the sidereal time, both transformations, the geodetic conversion and the two local frames. You derive the z coordinate of a point on the ellipsoid. With this lesson you have all the parts for the project of module three.
[recap.4 | normal | -]
So far the orbit has kept its size, its shape and its orientation. A real orbit changes under perturbations and by manoeuvres. The next module treats both. It begins with perturbations and special orbits, among them the sun-synchronous orbit.
