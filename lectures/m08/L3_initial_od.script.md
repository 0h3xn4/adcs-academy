# m08.L3 Initial orbit determination

## open | Introduction
[open.1 | normal | Vallado §7.1, p. 426]
This lecture is about initial orbit determination. A sensor has observed a satellite a few times, and nothing else is known about its orbit. The task is to calculate a first position and velocity from these observations. It is needed after a launch, for unknown objects, and after a manoeuvre that wasn't announced.
[open.2 | normal | Vallado §10.3, p. 756; Vallado §10.4, p. 766]
The result is only an estimate. The precise orbit comes from a least-squares method, which uses all observations and a complete model of the forces. That method is iterative and needs a starting value close to the solution. Otherwise, it can diverge or converge to a wrong orbit. This starting value is our result.
[open.3 | normal | -]
We treat two situations. In the first one, a radar or a navigation receiver supplies positions, and the velocity is missing. In the second one, a telescope supplies only directions, and the distance is missing as well. For both cases there are classical methods, which are still in use.
[open.4 | normal | - | pause]
We assume that you know the two-body problem, the Lagrange coefficients and the universal variable from the last lecture. Two results are your own work. You derive the first terms of the series for the Lagrange coefficient f, and you eliminate the unknown distances from the equations of Gauss.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one describes the task and the data. Section two explains the method of Gibbs, and section three the method of Herrick and Gibbs. Section four compares their errors. Section five is about the directions from a telescope. Section six describes the geometry of Gauss's method, section seven its iteration, and section eight the quality of the result.
[open.6 | key | -]
After this lecture you can calculate the velocity from three positions with two methods and select the correct one. You can explain how an orbit follows from three directions. You can judge the accuracy of the result and decide whether it is good enough for the next step.

## task | 1 · Task and data
[task.1 | normal | Vallado §7.3, p. 433]
The motion of a satellite is described by six independent quantities, for example three components of the position and three of the velocity. Six orbital elements contain the same information. The observations must therefore supply at least six independent numbers. The method depends on the type of these numbers.
[task.2 | normal | Vallado §7.2, p. 426; Vallado §7.5, p. 454]
A radar measures the distance and two angles, so each observation gives a complete position. Some radars also measure the rate of the distance, but angle rates are usually too noisy. With positions only, two observations give six numbers. We use three, because the third one simplifies the solution and allows a test.
[task.3 | normal | Vallado §7.3, p. 433]
A telescope takes images of the sky. The position of the satellite in the image is compared with the known stars, which gives a precise direction. The distance remains unknown. Each observation contains only two numbers, so at least three observations are necessary.
[task.4 | normal | -]
Our first example is an Earth observation satellite shortly after launch. Its orbit has a semi-major axis of six thousand nine hundred and forty-five kilometres. A radar measures its position with an error of twenty metres in each direction. We know the true orbit of the simulation, so we can calculate the error of every result.
[task.5 | normal | -]
In practice, there is a task before the calculation. A modern launch often carries dozens of satellites, and the sensor sees many objects in a similar orbit. The observations must first be assigned to one object. If two objects are mixed, the methods still give a result, but this orbit doesn't belong to any satellite.
[task.6 | key | Vallado §7.3, p. 433; Vallado §7.5, p. 454]
Initial orbit determination calculates six numbers from a few observations of one object. Radars supply positions, telescopes supply directions. All methods of this lecture assume two-body motion between the observations, and their result is a starting value for the precise method.

## gib | 2 · Gibbs method
[gib.1 | normal | Vallado §7.5.1, p. 454]
Three positions on one orbit are given in the order of time, and the velocity at the middle one is wanted. Josiah Gibbs solved this problem with pure geometry. The three points and the centre of the Earth determine an ellipse completely. The times of the observations aren't needed.
[gib.2 | normal | Vallado §7.5.1, pp. 455 and 460, Eq. (7-27)]
The first step is a test. An orbit lies in one plane that contains the centre of the Earth, so the three vectors must be coplanar. We calculate the angle between the first vector and the plane of the other two. Set the tolerance before the calculation. For real sensor data, Vallado reports angles up to three degrees.
[gib.3 | normal | Vallado §7.5.1, p. 460]
The method uses three auxiliary vectors. N and D are formed from the cross products of the positions, and both are perpendicular to the orbital plane. S lies in the plane. It contains the differences of the three distances, so it is zero for a circular orbit.
[gib.4 | normal | Vallado §7.5.1, pp. 459–460]
The velocity at the middle point follows in one step, without an iteration. The first term is perpendicular to the middle position, and the second term adds the influence of the shape. The square root contains the gravitational parameter and the lengths of N and D. It gives the magnitude of the velocity.
[gib.5 | normal | -]
In our example, the positions are eight minutes apart, which corresponds to angles of thirty degrees. Without errors in the data, the method returns the true speed of seven thousand five hundred and ninety-four metres per second. With the error of twenty metres, the typical velocity error is only zero point one metres per second.
[gib.6 | normal | Vallado §7.5.1, p. 454]
The order of the vectors is important, because the cross products depend on it. If the first and the third position are exchanged, the velocity has the opposite sign. If the first and the second are exchanged, the result belongs to another position and also has the wrong sign. A program should therefore sort the data by time.
[gib.7 | normal | -]
Where does the speed come from, if the times aren't used? The three points show the curvature of the orbit. The curvature and the known gravity give the speed. This works well, but it assumes that the gravity is exactly that of a point mass. We come back to this assumption in section four.
[gib.8 | key | Vallado §7.5.1, pp. 454–460]
The Gibbs method gives the velocity from three positions with vector products only. The vectors must be coplanar and sorted by time. The method is exact for two-body motion, and it needs a sufficient angle between the positions.

## hg | 3 · Herrick-Gibbs method
[hg.1 | normal | Vallado §7.5.1, p. 459; Vallado §7.5.2, p. 461]
A radar observes a satellite in a low orbit for only a few minutes, and the measurements are often some seconds apart. For such small angles, the Gibbs method becomes inaccurate. The three points lie almost on a straight line, and a small measurement error changes the curvature completely.
[hg.2 | normal | -]
The numbers show the effect. With positions one minute apart, the error of twenty metres produces a velocity error of about six metres per second. With fifteen seconds, it is about one hundred metres per second. The equations are still exact, but the result is useless.
[hg.3 | normal | -]
For close positions, the time is the better information. A first idea is to divide the distance between the first and the third position by the time. This is the average speed along the straight line. For our orbit and one minute, the result is five and a half metres per second too small, because the real path is curved.
[hg.4 | normal | Vallado §7.5.2, pp. 461–465]
Samuel Herrick improved this idea with a Taylor series around the middle position. The series contains higher derivatives of the position, which aren't measured. But the acceleration is known from the law of gravity. If it is inserted for all three positions, the higher terms can be calculated.
[hg.5 | normal | Vallado §7.5.2, p. 466]
The result is a weighted sum of the three positions. Each weight has two parts. The first part contains only the time differences and corresponds to a numerical derivative. The second part contains the gravitational parameter and corrects the curvature. No cross product and no iteration is necessary.
[hg.6 | normal | -]
In our example with one minute and perfect data, the numerical derivative alone has an error of five and a half metres per second. With the gravity terms, the error is below three millimetres per second. The correction uses the same positions, and it costs only a few multiplications.
[hg.7 | normal | Vallado §7.5.2, p. 462]
The method remains an approximation. The error of the series grows quickly with the angle. Vallado calls a separation of three degrees acceptable, and he warns that seventy degrees give wrong results. In our example with eight minutes, the error is eleven metres per second, even with perfect data.
[hg.8 | key | Vallado §7.5.2, pp. 461–466]
The Herrick-Gibbs method uses three positions and their times. It is a numerical derivative with a correction for gravity. It works well for small angles, where the Gibbs method fails, and it becomes inaccurate for large ones.

## sel | 4 · Errors and selection
[sel.1 | normal | Vallado §7.5.2, p. 467]
Which method is better in a given case? Vallado compares both. Below one degree between the positions, Herrick-Gibbs is superior. Above five degrees, Gibbs is superior. The exact point between these values depends on the errors of the data, and in the lesson you determine it for a radar.
[sel.2 | normal | -]
The table shows our satellite with an error of twenty metres. For one minute, Gibbs has an error of six metres per second, and Herrick-Gibbs of zero point four. For eight minutes, the values are zero point one and eleven. In both cases, the wrong choice increases the error by more than a factor of ten.
[sel.3 | normal | -]
There is a third source of errors. The real Earth is flattened, but both methods assume a point mass. In our example, the flattening changes the result of Gibbs by ten metres per second, because this method calculates the speed from the gravity. With Herrick-Gibbs and one minute, the change is only three centimetres per second.
[sel.4 | normal | -]
This difference is important in practice. In a simulation with a point mass, Gibbs with a wide separation looks almost perfect. With real data in a low orbit, the flattening causes errors of up to ten metres per second. They depend on the position in the orbit, not on the separation. Always test a method with a realistic simulation, not only with its own assumptions.
[sel.5 | normal | -]
Herrick-Gibbs has its own weak point, the time. If one time tag is wrong by one tenth of a second, the velocity error is six metres per second. This is more than the influence of the position errors. The clocks of the sensor and the time scale of the data must therefore be checked first.
[sel.6 | normal | -]
What does a velocity error mean for operations? With Herrick-Gibbs and one minute, the velocity error of zero point four metres per second becomes a position error of about sixty kilometres after one day. This is sufficient to find the satellite again during the next passes, but not for collision warnings.
[sel.7 | key | Vallado §7.5.2, p. 467]
Use Herrick-Gibbs for small angles and Gibbs for large ones. Besides the measurement error, consider the flattening of the Earth and the time tags. Calculate the expected position error at the time of the next observation, because this decides whether the result is useful.

## look | 5 · Directions from a telescope
[look.1 | normal | Vallado §7.3, p. 434]
Now we have only directions. The telescope gives two angles for each time, the right ascension and the declination. They are measured from the position of the observer and not from the centre of the Earth. Such angles are called topocentric. For a low satellite, the difference to geocentric angles is large.
[look.2 | normal | Vallado §7.3, p. 434, Eq. (7-4)]
The two angles are converted into a unit vector, the line of sight. It points from the telescope to the satellite and has the length one. It isn't a position, because the distance along this line is unknown. This unknown distance is called the slant range.
[look.3 | normal | Vallado §7.3, p. 434, Eq. (7-5)]
The position of the satellite is the sum of two vectors. The first one is the position of the telescope, measured from the centre of the Earth. The second one is the line of sight multiplied by the slant range. In this equation, everything is known except one number.
[look.4 | normal | Vallado §7.3, p. 434; Vallado §7.3.2, p. 442]
All vectors must be given in the same inertial coordinate system. The telescope is fixed on the Earth, so its inertial position changes with the rotation of the Earth. In our example, it moves by seventy-four kilometres in three minutes. This movement belongs to the calculation and mustn't be neglected.
[look.5 | normal | -]
Our second example is a rocket body at an altitude of one thousand three hundred kilometres. A telescope at a latitude of twenty-eight degrees takes three images, with three minutes between them. During these six minutes, the object moves by nineteen degrees along its orbit. The errors of the directions are two arcseconds.
[look.6 | normal | Vallado §7.3.1, p. 435]
We can count the numbers. Three observations with two angles give six values. The unknowns are three slant ranges and the velocity at the middle time, which has three components. The problem has a solution, but the equations aren't linear. Several methods exist, and the most famous one is by Karl Friedrich Gauss.
[look.7 | key | Vallado §7.3, p. 434]
A telescope gives a line of sight without a distance. The position of the satellite is the position of the telescope plus the slant range times the line of sight. Three observations are sufficient. The inertial position of the telescope must be calculated separately for each time.

## gau | 6 · Geometry of Gauss's method
[gau.1 | normal | Vallado §7.1, p. 425]
Gauss developed the method for the minor planet Ceres. Giuseppe Piazzi had observed it in eighteen hundred and one along only nine degrees of its orbit, before it disappeared behind the Sun. With the calculations of Gauss, it was found again at the end of the same year.
[gau.2 | normal | Vallado §7.3.2, p. 439, Eq. (7-14)]
The method starts with the orbital plane. All three positions lie in it, so the middle position can be written as a combination of the first and the third one. The two weights are called c one and c three. If they were known, the problem would be nearly solved.
[gau.3 | normal | Vallado §7.3.2, p. 439]
The weights are related to the motion. The first and the third position can be expressed with the Lagrange coefficients and the state at the middle time. From this follow equations for both weights. For a uniform motion they would be equal to one half. In our example they are zero point five zero seven, because the orbit is curved.
[gau.4 | normal | Vallado §7.3.2, pp. 439–441]
Now we replace each position by the telescope position plus the unknown range times the line of sight. This vector equation has three components and contains the three slant ranges. If the weights are known, it is a linear system. You solve it on paper with scalar products, which each remove two ranges.
[gau.5 | normal | Vallado §7.3.2, p. 440]
The system can only be solved if the three lines of sight don't lie in one plane. In our example, the middle one is only zero point eight degrees away from the plane of the other two. This small angle carries the complete information about the distance, so the method reacts strongly to measurement errors.
[gau.6 | normal | -]
Two effects cause this small angle. The orbit is curved by gravity, and the telescope moves with the Earth. If the observer were at the centre of the Earth, all lines of sight would lie in the orbital plane, and the distance couldn't be calculated. The method needs the offset of the observer.
[gau.7 | key | Vallado §7.3.2, pp. 439–441]
Gauss uses the fact that three positions of an orbit lie in one plane. The middle position is a weighted sum of the other two. With known weights, the three slant ranges follow from a linear system. The weights depend on the motion, which isn't known yet.

## iter | 7 · First estimate and iteration
[iter.1 | normal | Vallado §7.3.2, p. 440]
The weights are first approximated with the series of the Lagrange coefficients. This series contains only the time differences and the distance of the satellite from the centre of the Earth at the middle time. The velocity doesn't appear. The number of unknowns becomes much smaller.
[iter.2 | normal | Vallado §7.3.2, p. 441]
Two relations now connect the middle slant range and the distance from the centre. The first one comes from the motion and contains the gravity. The second one is pure geometry, the triangle of the Earth's centre, the telescope and the satellite. The figure shows both, and the solution is their intersection.
[iter.3 | normal | Vallado §7.3.2, p. 441, Eq. (7-16)]
If the slant range is eliminated, a polynomial of degree eight remains. Only four powers of the distance appear. The roots are calculated numerically, and only real positive values are possible. For our rocket body there is exactly one, at seven thousand six hundred and seventy-eight kilometres. The true value is almost eleven kilometres larger.
[iter.4 | normal | Vallado §7.3.2, p. 441]
The solution isn't always unique. For a satellite in an inclined geosynchronous orbit, we found three positive roots, at about twenty-four thousand five hundred, forty-one thousand eight hundred and forty-five thousand nine hundred kilometres. All of them satisfy the equation. How you choose between them is a question in the lesson.
[iter.5 | normal | -]
With the root, the weights, the three ranges and the velocity can be calculated. This first estimate is already useful. In our example, the middle slant range of one thousand six hundred and twenty-two kilometres has an error of thirteen kilometres, and the velocity an error of fifty-four metres per second.
[iter.6 | normal | Vallado §7.3.2, pp. 441–442]
The error comes from the truncated series. Now position and velocity are known approximately, so the exact Lagrange coefficients can be calculated with the universal variable. They give better weights, and these give better ranges. This loop is repeated until the ranges no longer change.
[iter.7 | normal | -]
The figure shows the convergence. The error changes its sign in each pass, and each pass reduces it to fifty-six percent. After thirty-five passes the ranges are constant. A program should always limit the number of passes, because the convergence isn't guaranteed. For a very eccentric orbit, the same loop diverged in our test.
[iter.8 | normal | Vallado §7.3.2, p. 439]
How long may the arc be? According to Vallado, the method works best if the observations are less than sixty degrees apart, and very well below ten degrees. For arcs over several days there are other methods, for example the double-r iteration, which estimates two distances directly.
[iter.9 | key | Vallado §7.3.2, pp. 440–442]
The first estimate uses series and leads to a polynomial of degree eight. Its positive root gives the ranges and the velocity. An iteration with exact Lagrange coefficients removes the error of the series. Limit the number of passes and check the convergence.

## qual | 8 · Quality of the result
[qual.1 | normal | -]
After the iteration, calculate the three directions from the orbit and compare them with the measurements. They agree perfectly, even if the measurements are wrong. Six numbers determine six unknowns, so there is no redundancy. A good agreement with the same three observations proves only that the program works.
[qual.2 | normal | -]
A real test needs a fourth observation. In our example, we predict the direction six minutes after the middle image. With direction errors of two arcseconds, the typical deviation is about thirty-five arcseconds. A much larger deviation shows a wrong root, a wrong assignment, or an outlier in the data.
[qual.3 | normal | -]
The length of the arc has the strongest influence. With images three minutes apart, the position error is about nine hundred metres and the velocity error four metres per second. With one minute, the same telescope gives eight kilometres and thirty-five metres per second. A longer arc is worth more than a better camera.
[qual.4 | normal | -]
Convert this into a prediction error. For the arc of six minutes, the typical error after one revolution is about one hundred kilometres. For the arc of two minutes, it is about eight hundred and fifty. In the second case, a telescope with a small field of view probably won't find the object again.
[qual.5 | normal | -]
Some simple checks find the worst errors. The slant range must be positive, and the lowest point of the orbit must be above the surface of the Earth. Compare the semi-major axis and the inclination with the expected values, for example with the data of the launcher. Reject the result automatically if a check fails.
[qual.6 | normal | Vallado §10.4, p. 766; Vallado §7.3.2, p. 442]
Then the result goes to the least-squares method. It uses all observations of the pass, not only three, and a complete force model. If several triples of observations are available, calculate several initial orbits, move them to a common time and compare them. Large differences indicate outliers.
[qual.7 | normal | -]
This is the complete process for an unknown object. Collect the observations and assign them to one object. Select the method according to the type of data and the angle. Calculate the initial orbit, apply the checks, and determine the precise orbit. Then predict the next pass and observe the object again.
[qual.8 | key | Vallado §7.3.2, p. 442]
Three observations determine an orbit, but they can't confirm it. Use an additional observation as a test, and estimate the prediction error from the arc length and the measurement errors. The initial orbit is the starting value for a least-squares solution, never the final product.

## recap | Summary
[recap.1 | normal | Vallado §7.5.1, pp. 454–460; Vallado §7.5.2, pp. 461–467]
From three positions, the Gibbs method calculates the velocity with geometry, and the Herrick-Gibbs method with a Taylor series and the times. The first one is suitable for large angles, the second one for small angles.
[recap.2 | normal | Vallado §7.3.2, pp. 439–442]
From three directions, Gauss's method calculates the slant ranges. It uses the common plane of the positions, a polynomial of degree eight for the first estimate, and an iteration with the exact Lagrange coefficients.
[recap.3 | normal | -]
The accuracy depends on the arc length, the measurement errors, the time tags and the neglected forces. The result fits its own three observations perfectly, so test it with an additional one before you use it.
[recap.4 | normal | -]
In the lesson you program the line of sight and the three methods, and you compare Gibbs and Herrick-Gibbs with noisy data. The next lecture uses the initial orbit in a batch least-squares method and explains the covariance of its result.
