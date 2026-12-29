# m04.L3 Atmospheric drag and orbit lifetime

## open | Introduction
[open.1 | normal | Vallado §8.6.2, p. 551]
After the flattening of the Earth, atmospheric drag is the most important perturbation in a low orbit. At five hundred and fifty kilometres it is more than one hundred thousand times smaller than the J two term. It is still decisive, because it isn't conservative. It removes energy in every revolution and lowers the orbit until the satellite re-enters.
[open.2 | normal | -]
Three engineering tasks depend on it. The propellant budget must contain the maintenance of the altitude. The prediction of the position, for example for the avoidance of a collision, is limited mainly by the uncertainty of the drag. And the regulations for space debris require proof that the satellite leaves its orbit in time.
[open.3 | normal | -]
The lecture uses one reference satellite. It has a mass of one hundred and ten kilograms, a cross-section of half a square metre and a drag coefficient of two point two. Its orbit is circular at five hundred and fifty kilometres. All numbers for the decay and the lifetime refer to this satellite, if no other value is given.
[open.4 | normal | - | pause]
The model contains a rotating atmosphere without winds and a density that depends only on the altitude. A time-varying model is used for comparison. The formulas for the decay rate of a circular orbit and for its lifetime aren't shown. Their derivation is your task, and the lecture shows numerical results.
[open.5 | normal | - | pause]
The lecture has eight sections. We begin with the acceleration and the velocity relative to the atmosphere. Two sections treat the density and its variability. Then we use the energy to describe the decay of a circular orbit, and we treat eccentric orbits. The last sections calculate the lifetime and discuss its uncertainty in the design of a mission.
[open.6 | key | -]
After this lecture you can formulate the drag acceleration, use an exponential density model and state its limits, explain the decay with the orbital energy, calculate the lifetime of a circular orbit, and justify a range for the result.

## acc | 1 · Drag acceleration
[acc.1 | normal | Vallado §8.6.2, p. 551, Eq. (8-28)]
The drag acceleration is proportional to the density and to the square of the relative velocity. It acts against the velocity of the satellite relative to the air. The properties of the satellite appear in three quantities, the drag coefficient, the area and the mass.
[acc.2 | normal | Vallado §8.6.2, pp. 551–552]
The drag coefficient describes the exchange of momentum between the molecules and the surface. For satellites a value of two point two is often used, and for spheres two point zero to two point one. The value depends on the shape and the surface. It is rarely known to more than three digits.
[acc.3 | normal | Vallado §8.6.2, p. 552]
The area is the cross-section perpendicular to the flow. For a satellite with solar panels it depends on the attitude and changes during the revolution. A precise model therefore needs the attitude simulation. For a first estimate, a mean area over the planned attitude profile is sufficient.
[acc.4 | normal | Vallado §8.6.2, p. 552]
The three quantities are combined in the ballistic coefficient. In this course it is the mass divided by the drag coefficient and the area. A large value means a small influence of drag. Many organisations use the inverse value. An interface document must state the definition and the unit, otherwise the error is several orders of magnitude.
[acc.5 | normal | -]
The reference satellite has a ballistic coefficient of one hundred kilograms per square metre. At five hundred and fifty kilometres the acceleration is about nine times ten to the minus eight metres per second squared. This is one hundred millionth of the gravity at the surface. Added up over one year, it is a velocity change of almost three metres per second.
[acc.6 | normal | -]
The same satellite at three hundred and fifty kilometres has an acceleration that is thirty times larger. The annual velocity change is then about ninety metres per second. The difference between the two cases is almost only the density. The orbital velocity differs by less than two percent.
[acc.7 | key | Vallado §8.6.2, pp. 551–552, Eq. (8-28)]
Drag is proportional to the density and to the square of the relative velocity. The ballistic coefficient contains mass, drag coefficient and area, and its definition must be stated.

## rel | 2 · Velocity relative to the atmosphere
[rel.1 | normal | Vallado §8.6.2, p. 552]
The atmosphere rotates approximately with the Earth. The relative velocity is the inertial velocity of the satellite minus the velocity of the air. The velocity of the air is the cross product of the rotation vector of the Earth and the position. Both vectors have to be given in the same inertial frame.
[rel.2 | normal | -]
At five hundred and fifty kilometres above the equator, the air moves to the east at about five hundred metres per second. The satellite moves at seven thousand six hundred metres per second. The correction is about seven percent of the velocity. Because of the square, its effect on the drag is about twice as large.
[rel.3 | normal | Vallado §9.6.2, p. 675]
The effect depends on the inclination. We compute the power of the drag averaged over one revolution, relative to an atmosphere without rotation. For an equatorial orbit to the east the factor is zero point eight seven. At fifty-three degrees it is zero point nine two. In the sun-synchronous orbit it is slightly larger than one.
[rel.4 | normal | -]
The rotation also changes the direction. In an almost polar orbit the air comes from the side above the equator, and the angle between the flow and the orbital velocity reaches almost four degrees. This matters for the attitude control of a satellite with a small cross-section, because the flow then also meets its side surfaces.
[rel.5 | normal | Vallado §8.6.2, p. 552]
The model has limits. The upper atmosphere doesn't follow the rotation exactly, and winds are superimposed. In most applications they are neglected, because reliable data are missing. The error is smaller than the uncertainty of the density, which the next two sections treat.
[rel.6 | key | Vallado §8.6.2, p. 552]
The relative velocity is the inertial velocity minus the velocity of the rotating atmosphere. The rotation changes the drag of an eastward orbit by up to thirteen percent and tilts the flow by some degrees.

## atm | 3 · Density models
[atm.1 | normal | Vallado §8.6.2, pp. 553 and 565, Eq. (8-33)]
The pressure at an altitude carries the weight of the air above it. Together with the gas law, this leads to an exponential decrease of the density. The exponential model has three parameters, a base altitude, the density at this altitude, and the scale height.
[atm.2 | normal | Vallado §8.6.2, p. 565, Eq. (8-33)]
The scale height is the difference in altitude over which the density decreases by the factor e, to thirty-seven percent. After ten scale heights only five parts in one hundred thousand remain. A small scale height means a steep decrease. The parameter is therefore the most important one for the lifetime.
[atm.3 | normal | Vallado §8.6.2, p. 567, Table 8-4]
The scale height isn't constant. It increases with the temperature and with a smaller mass of the molecules, and both change with the altitude. In the table of the course it is about six kilometres at an altitude of one hundred kilometres, sixty-four at five hundred, and two hundred and sixty-eight at one thousand.
[atm.4 | normal | Vallado §8.6.2, pp. 566–567, Table 8-4]
The model of the course is therefore divided into bands. Each band has its own base altitude, base density and scale height. The table has nineteen rows between one hundred and one thousand kilometres. The parameters are selected so that the density is almost continuous at the limits of the bands.
[atm.5 | normal | Vallado §8.6.2, p. 567, Table 8-4]
The plot has a logarithmic axis for the density. In each band the curve is a straight line, and its slope belongs to the scale height. Between one hundred and fifty and one thousand kilometres the density decreases by almost six orders of magnitude. This explains the strong dependence of all results on the altitude.
[atm.6 | normal | Vallado §8.6.2, pp. 553 and 565, Eq. (8-33)]
The definition of the altitude has to be fixed. The original model uses the altitude above the ellipsoid. The course uses the distance from the centre minus the equatorial radius. Above the poles the difference is twenty-one kilometres. At five hundred and fifty kilometres this corresponds to a factor of one point four in the density.
[atm.7 | normal | -]
The implementation has three typical errors. Altitude and scale height are given in kilometres, but the state is in metres. The search for the band fails at the limits, or outside the table. And a table with a wrong unit for the density gives a result that is wrong by a factor of one thousand. A unit test covers all three.
[atm.8 | normal | Vallado §8.6.2, pp. 565 and 567]
The advantage of this model is its simplicity. It needs no input data, it is fast, and its integrals can be solved analytically in special cases. It is suitable for design studies and for the test of software. It contains no dependence on time, on latitude or on solar activity, so it can't describe a real day.
[atm.9 | key | Vallado §8.6.2, p. 565, Eq. (8-33)]
The density decreases exponentially with the altitude. The scale height describes the decrease and increases with the altitude. The course uses a static model in bands.

## var | 4 · Variability of the density
[var.1 | normal | Vallado §8.6.2, p. 553]
The upper atmosphere is heated from outside. Extreme ultraviolet radiation of the Sun heats it almost immediately. Charged particles heat it with a delay through the magnetic field of the Earth. A warmer atmosphere expands. At a fixed altitude the density then increases, because denser layers are raised to this altitude.
[var.2 | normal | Vallado §8.6.2, p. 560]
Ultraviolet radiation is absorbed before it reaches the ground. A substitute is therefore measured, the solar radio flux at a wavelength of ten point seven centimetres. It is called F ten point seven and is given in solar flux units. Typical values range from about seventy at low activity to more than three hundred at very high activity.
[var.3 | normal | NRLMSIS 2.1 (Emmert et al., 2022)]
The plot compares the static model of the course with an empirical model of the atmosphere, called N R L M S I S. The two outer curves belong to a flux of seventy and of two hundred units. The static model lies between them. All three curves are similar at one hundred and fifty kilometres and diverge above.
[var.4 | normal | NRLMSIS 2.1 (Emmert et al., 2022)]
The ratio between high and low activity increases with the altitude. At three hundred kilometres it is about four, at four hundred kilometres nine, and at five hundred and fifty kilometres twenty. A statement about drag at this altitude without the solar activity is therefore almost meaningless.
[var.5 | normal | Vallado §8.6.2, p. 555]
The activity follows a cycle of about eleven years. The length and the maximum differ from cycle to cycle and are difficult to predict. A mission of five years can fall into the maximum or into the minimum. The start date of the mission is therefore an input parameter for the propellant budget and for the lifetime.
[var.6 | normal | Vallado §8.6.2, p. 554; NRLMSIS 2.1 (Emmert et al., 2022)]
The density also changes during the day. The maximum is in the afternoon, between two and three o'clock local time, and the minimum in the early morning. At five hundred and fifty kilometres above the equator, the empirical model gives a ratio of almost five for medium activity. A satellite crosses this variation once in every revolution.
[var.7 | normal | Fang et al. (2022), Space Weather 20]
Magnetic storms act within hours. In February twenty twenty-two a minor to moderate storm followed the launch of forty-nine satellites into a very low initial orbit. Thirty-eight of them were lost because of the increased density. Simulations of this event show an increase of fifty to one hundred and twenty-five percent between two hundred and four hundred kilometres.
[var.8 | normal | Vallado §8.6.2, pp. 553 and 565]
The selection of the model follows from the task. A static model is sufficient for a concept study and for the comparison of variants. For operations a time-varying model is used, with measured and predicted indices for the flux and the magnetic activity. Even then the density remains the largest source of error.
[var.9 | key | Vallado §8.6.2, pp. 553–555]
Solar radiation and magnetic storms heat the upper atmosphere and increase the density. At five hundred and fifty kilometres the solar cycle changes the density by more than a factor of ten.

## ene | 5 · Energy and decay of a circular orbit
[ene.1 | normal | Vallado §9.6.2, p. 676, Eq. (9-51)]
The effect on the orbit follows from the energy. The power of the drag per unit of mass is the scalar product of the velocity and the acceleration. The drag acts almost exactly against the velocity, so the power is always negative. The total energy of the previous lectures is no longer constant and decreases continuously.
[ene.2 | normal | Vallado §9.6.2, p. 676]
In a two-body orbit the energy depends only on the semi-major axis. Less energy means a smaller semi-major axis. If the power is known, the rate of the semi-major axis is known as well. In the lesson you carry out this step for a circular orbit and obtain a formula for the decay rate.
[ene.3 | normal | -]
The plot shows the result for the reference satellite with the static model. At three hundred kilometres the orbit decays by about one kilometre per day, at four hundred kilometres by one hundred and seventy metres, and at five hundred and fifty kilometres by fourteen metres per day. The scale is logarithmic, and the curve follows the density.
[ene.4 | normal | Vallado §9.6.2, pp. 676–677, Table 9-3]
The orbital velocity increases during the decay. A satellite at four hundred kilometres is eighty-three metres per second faster than at five hundred and fifty. A force against the motion leads to a higher velocity. This is called the drag paradox, and the energy balance explains it.
[ene.5 | normal | Vallado §9.6.2, p. 676, Eq. (9-52)]
In a circular orbit the potential energy is minus two times the kinetic energy. If the total energy decreases by one unit, the potential energy decreases by two units and the kinetic energy increases by one. The loss of altitude provides twice the energy that the drag removes.
[ene.6 | normal | -]
The same result follows from the forces. The path is a very flat spiral and points slightly downwards. Gravity then has a small component in the direction of the motion. In a slow decay this component is exactly twice as large as the drag. The satellite is accelerated by the difference.
[ene.7 | normal | -]
For the prediction, the position along the track matters more than the altitude. A lower orbit has a shorter period, so the satellite moves ahead of the position without drag. This deviation grows with the square of the time. At four hundred kilometres it is twelve kilometres after one day and six hundred kilometres after one week.
[ene.8 | normal | -]
The energy is also the test of the implementation. The change of the total energy between two times must be equal to the integral of the power of the drag. The test needs an independent calculation of this power, otherwise an error of the acceleration appears on both sides. It then finds a wrong sign, a wrong relative velocity and a wrong unit. It also fails if the energy lacks the J two part.
[ene.9 | key | Vallado §9.6.2, p. 676]
Drag removes energy, so the semi-major axis decreases and the velocity of a circular orbit increases. The deviation along the track grows with the square of the time.

## ecc | 6 · Eccentric orbits
[ecc.1 | normal | Vallado §9.6.2, p. 676]
In an eccentric orbit the drag is concentrated at the perigee. The density and the velocity are largest there. We take an orbit with a perigee at two hundred and fifty and an apogee at fifteen hundred kilometres. More than ninety percent of the energy is lost in one sixth of the orbit around the perigee.
[ecc.2 | normal | Vallado §9.6.2, pp. 676–677, Fig. 9-10]
A braking impulse at the perigee lowers the opposite side of the orbit, the apogee. The perigee itself remains almost unchanged. The orbit becomes more circular with every revolution. Only when it is almost circular do both altitudes decrease together, and the decay then becomes fast.
[ecc.3 | normal | -]
The plot shows the numerical result for the reference satellite. The lifetime is about seven hundred and eighty days. After half of this time the apogee has decreased from fifteen hundred to eleven hundred kilometres, but the perigee by only eight kilometres. In the last weeks both curves meet and fall steeply.
[ecc.4 | normal | Vallado §9.6.2, p. 678]
The altitude of the perigee determines the lifetime of such an orbit, and it is itself variable. In orbits with a high apogee, the Sun and the Moon change it periodically by a considerable amount. The initial orientation can shorten the lifetime strongly or extend it. A model with drag alone isn't sufficient for these orbits.
[ecc.5 | normal | -]
The effect is also used deliberately. A rocket stage in a transfer orbit is left with a low perigee, so that the atmosphere removes it without further propellant. A spacecraft can lower its apogee by passes through the upper atmosphere. This is called aerobraking and exchanges propellant for time.
[ecc.6 | key | Vallado §9.6.2, pp. 676–677]
In an eccentric orbit drag acts near the perigee and lowers the apogee. The orbit becomes circular before it decays rapidly.

## life | 7 · Orbit lifetime
[life.1 | normal | -]
The decay is slow compared with one revolution. The orbit can therefore be treated as circular at every moment, with a radius that decreases slowly. The time for a small step in altitude is this step divided by the decay rate. The sum over all steps from the initial to the final altitude is the lifetime.
[life.2 | normal | -]
The plot shows the altitude over time for the reference satellite. The lifetime with the static model is eleven point seven years. The curve is almost flat at the beginning and very steep at the end. After half of the lifetime the satellite is still at five hundred and eight kilometres.
[life.3 | normal | -]
The lifetime depends strongly on the initial altitude. At three hundred kilometres it is thirty-nine days, at four hundred kilometres ten months, at five hundred kilometres five years, at six hundred kilometres twenty-six years, and at seven hundred kilometres more than one hundred years. Each step of one hundred kilometres changes the class of the mission.
[life.4 | normal | -]
The final altitude is almost irrelevant. From two hundred kilometres the reference satellite needs only two days. For this reason the simplifications at the end of the decay have little influence. The error of the result comes from the first years, when the satellite is still close to its initial altitude.
[life.5 | normal | -]
This gives a simple estimate. Divide the scale height at the initial altitude by the initial decay rate. For the reference satellite this is sixty-four kilometres divided by fourteen and a half metres per day, or about twelve years. The numerical integration gives eleven point seven. The estimate is suitable as a check of a program.
[life.6 | normal | -]
The lifetime is proportional to the ballistic coefficient. A satellite with twice the mass and the same area remains in orbit twice as long. This also holds for the density. If the density is twice as large at all altitudes, the lifetime is halved. The uncertainty of these parameters transfers directly to the result.
[life.7 | normal | -]
The method can be verified in two ways. For a single exponential law, the integral has an analytical solution, which you derive in the lesson. For the full table, the decay over a few days is compared with a numerical propagation. The step in altitude is reduced until the result no longer changes.
[life.8 | key | -]
The lifetime of a circular orbit is the integral of the altitude step over the decay rate. Most of the time is spent near the initial altitude. The scale height divided by the initial decay rate is a good estimate.

## dsg | 8 · Uncertainty and mission design
[dsg.1 | normal | Vallado §10.10.2, p. 833; §9.6.2, pp. 678–679]
A calculated lifetime is not a single number. The largest contribution to the uncertainty is the prediction of the solar flux, followed by the density model. The drag coefficient and the mean area add further uncertainty. Near the end the satellite can tumble, and its area is then unknown.
[dsg.2 | normal | NRLMSIS 2.1 (Emmert et al., 2022)]
We repeat the calculation with the empirical model and a constant solar activity. At high activity the reference satellite re-enters after five years, at low activity after seventy-nine years. A real mission sees a mixture of both. The report must therefore state the assumed activity and a range, not only the mean value.
[dsg.3 | normal | FCC (2024), 89 FR 65217, §25.283(e)]
Regulations limit the time in orbit after the end of the mission. For many years twenty-five years was the usual guideline. In the United States the communications authority now requires that the satellites it licenses below two thousand kilometres re-enter no later than five years after the end of their mission.
[dsg.4 | normal | -]
With the static model, five years correspond to an initial altitude of just under five hundred kilometres for the reference satellite. With half the ballistic coefficient the limit is five hundred and forty kilometres, and with twice the value four hundred and fifty-nine. Our satellite at five hundred and fifty doesn't fulfil the requirement without a further measure.
[dsg.5 | normal | -]
The first measure is a manoeuvre at the end of the mission. Lowering the circular orbit from five hundred and fifty to four hundred kilometres costs eighty-three metres per second. The remaining lifetime is ten months. The propellant has to be reserved, and the propulsion system must still work at the end of the mission.
[dsg.6 | normal | Shukla and Sawant (2024), arXiv:2408.13562]
The second measure is a larger area. A drag sail is deployed at the end of the mission. With an area of two square metres instead of one half, the lifetime of our satellite decreases to two point nine years, and with four square metres to one and a half years. It needs no propellant, but the deployment has to be reliable.
[dsg.7 | normal | -]
During the mission the altitude has to be maintained. The required velocity change per year follows from the drag. For the reference satellite it is eighty-nine metres per second at three hundred and fifty kilometres, fifteen at four hundred and fifty, and three at five hundred and fifty. At high solar activity the last value is two and a half times larger.
[dsg.8 | normal | Vallado §9.6.2, p. 679]
The uncertainty also limits the daily operation. If the density is wrong by twenty percent, the predicted position at four hundred kilometres is wrong by two and a half kilometres after one day and by twenty-two kilometres after three days. The ballistic coefficient is therefore estimated from tracking data and updated regularly.
[dsg.9 | key | Vallado §10.10.2, p. 833]
The lifetime depends mainly on the solar activity, and it has to be reported as a range. The altitude, the ballistic coefficient and a disposal measure must fulfil the limit of five years.

## recap | Summary
[recap.1 | normal | Vallado §8.6.2, pp. 551–552 and 565]
Drag is proportional to the density and to the square of the velocity relative to the rotating atmosphere. The ballistic coefficient describes the satellite. The density decreases exponentially with the altitude, and the solar activity changes it by more than a factor of ten in the upper part of the low orbits.
[recap.2 | normal | Vallado §9.6.2, pp. 676–677]
Drag removes energy. A circular orbit shrinks and becomes faster. An eccentric orbit loses altitude at the apogee first. The lifetime is dominated by the time near the initial altitude, and its uncertainty is dominated by the density.
[recap.3 | normal | -]
In the lesson you implement the density, the acceleration, the extended derivative function, the decay rate and the lifetime. On paper you derive the decay rate and the analytical lifetime. Then you compare the rate with your propagator, and you explain the difference.
[recap.4 | normal | -]
The perturbations of this module are now complete for the low orbit. The next lecture treats the published orbital data of real satellites. They contain mean elements and a drag parameter for an analytical theory. With them the position of every catalogued object can be computed, and with it the ground track.
