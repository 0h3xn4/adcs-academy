# m06.L3 Static attitude determination

## open | Introduction
[open.1 | normal | M&C Ch. 5, pp. 183–184]
This lecture covers static attitude determination. The word static means that the attitude is calculated only from directions that are measured at the same time. The method needs no model of the motion, no earlier data and normally no initial estimate. Its result is the complete attitude matrix or the attitude quaternion.
[open.2 | normal | -]
Such a method is needed wherever a filter can't start alone. After separation from the launcher or after a restart of the computer, the attitude is unknown, and an extended Kalman filter could diverge from a poor initial value. Inside every star tracker, the same calculation runs several times per second.
[open.3 | normal | -]
The example is the Earth observation satellite of the last lecture, after a restart. It has a Sun sensor with an error of half a degree and a magnetometer with an error of two degrees, both per axis. The Sun direction and the magnetic field are sixty degrees apart. We calculate the attitude and its accuracy. Later we add the star tracker.
[open.4 | normal | - | pause]
We assume the attitude matrix, the quaternion, least squares and the covariance matrix. The last step of the TRIAD method, the signs in Davenport's matrix, and the error of two perpendicular directions are exercises for you, so they aren't shown here.
[open.5 | normal | - | pause]
The lecture has eight sections. The first explains vector pairs and degrees of freedom. The second and the third treat the TRIAD method and its accuracy. Then follow Wahba's problem, Davenport's method and the numerical implementation. The last two sections deal with the covariance of the result and with the check of the data in operation.
[open.6 | key | -]
After this lecture you can decide whether a set of directions determines the attitude, calculate it with two methods, choose the weights, predict the accuracy from the geometry, and detect faulty measurements before they reach the filter.

## pairs | 1 · Vector pairs and degrees of freedom
[pairs.1 | normal | M&C §5.1, p. 184]
The input is a set of vector pairs. Each pair contains the same direction twice. The vector b has the components in body axes, as measured by the sensor. The vector r has the components in the reference system. Only the direction is used, so all vectors are normalised to length one.
[pairs.2 | normal | -]
The reference vectors come from models. The direction to the Sun depends on the date and the time. The magnetic field also depends on the position of the satellite. The method therefore requires a correct clock and a known orbit. An error in the reference vector has the same effect as an error of the sensor.
[pairs.3 | normal | M&C §5.1, pp. 184–185, Eq. (5.1)]
The attitude matrix A connects both representations. It transforms the components from the reference system into body axes, so A times r equals b. This equation must hold for every pair at the same time. The task is to find the one matrix that satisfies all pairs as well as possible.
[pairs.4 | normal | M&C §5.1, p. 184]
A count shows what is necessary. An attitude has three degrees of freedom. A unit vector has three components, but because of the fixed length only two of them are independent. One pair therefore isn't sufficient. The satellite could still rotate about the measured direction without any change in the measurement.
[pairs.5 | normal | M&C §5.1, pp. 184–185, Eq. (5.2)]
Two pairs give four numbers, one more than necessary. The additional information is the angle between the two directions. It must be equal in both systems, because a rotation doesn't change angles. With real sensors it isn't exactly equal, so no rotation satisfies both equations exactly. The methods differ in the way they treat this contradiction.
[pairs.6 | normal | M&C §5.1, p. 184]
Parallel or opposite directions fail as well, because the rotation about the common axis remains free. In a low orbit, the magnetic field turns continuously, so such times occur. In the shadow of the Earth the Sun is missing completely. Then a static method gives no result, and a filter must bridge the gap.
[pairs.7 | key | M&C §5.1, p. 184]
A vector pair is one direction in body axes and in reference axes. Each pair gives two degrees of freedom, and the attitude needs three. At least two directions are necessary, and they must not be parallel or opposite.

## triad | 2 · The TRIAD method
[triad.1 | normal | M&C Ch. 5, pp. 183–184]
The oldest published method was presented by Harold Black in nineteen sixty-four. It is called TRIAD and uses exactly two directions. It has been used widely, both on the ground and on board. Its advantages are the small effort and a result that is easy to verify.
[triad.2 | normal | M&C §5.1, p. 185, Eq. (5.5)]
The idea is to construct a coordinate system from the two directions. The first axis is the first direction itself. The second axis is the normalised cross product of both directions, so it is perpendicular to their plane. The third axis is the cross product of the first two and completes the right-handed system.
[triad.3 | normal | M&C §5.1, p. 185, Eqs. (5.3)–(5.5)]
This construction is carried out twice. The first system uses the measured vectors in body axes, the second one the vectors in the reference system. The three axes are written as the columns of two matrices, M b and M r. Both are orthogonal, regardless of the measurement errors.
[triad.4 | normal | M&C §5.1, p. 185, Eq. (5.4)]
Physically, both matrices describe the same three axes. The attitude matrix must therefore transform each axis of the reference version into the corresponding axis of the body version. These three equations determine A completely. The solution takes one line, and you derive it in the exercise.
[triad.5 | normal | -]
The method has good numerical properties. It needs two cross products per system, no iteration and no initial value. The result is an orthogonal matrix with determinant plus one, even if the measurements contain errors. A separate normalisation of the attitude isn't necessary.
[triad.6 | normal | M&C Ch. 5, p. 184]
The construction uses only three of the four available numbers. The first direction contributes two. The second contributes one, because only the plane of both vectors matters for the second axis. The measured angle between the directions isn't used. It is available as a separate check of the data.
[triad.7 | key | M&C §5.1, p. 185, Eqs. (5.4)–(5.5)]
TRIAD constructs the same right-handed coordinate system from two directions, once in body axes and once in reference axes. The attitude matrix transforms one into the other. The method is exact, simple and limited to two directions.

## acc | 3 · Accuracy of TRIAD
[acc.1 | normal | M&C §5.1, p. 185]
The two directions aren't treated equally. The first axis of the system is the first vector itself, so the calculated attitude reproduces the first measurement exactly. The complete error of the first sensor enters the result. The second measurement only fixes the rotation about the first direction.
[acc.2 | normal | M&C §5.1, p. 185]
This leads to a clear rule. The more accurate sensor belongs in the first position. The derivation of the method assumes that the first vector is much more accurate than the second. If both sensors have a similar accuracy, the method gives away information.
[acc.3 | normal | -]
We calculate the example with two hundred thousand random measurements. With the Sun sensor first, the total error is two point four degrees, as the root mean square over all three axes. With the magnetometer first, it is three point one degrees. The change of the order costs almost thirty percent, without any change of the hardware.
[acc.4 | normal | -]
The individual axes show the reason. Perpendicular to the Sun direction, the error is half a degree, which is the error of the Sun sensor. The rotation about the Sun direction comes only from the magnetometer and has an error of two point three degrees. This value is larger than the sensor error, because the directions aren't perpendicular.
[acc.5 | normal | M&C §5.1–§5.2, pp. 185–186]
The method has two limits. It accepts no weights, so a slightly better sensor can't be used in proportion. And it accepts only two directions. A star tracker with nine stars would lose most of its data. In our simulation, two random stars give three times the error about the boresight compared with all nine.
[acc.6 | normal | -]
The program must also handle poor geometry. The cross product approaches zero when the directions are almost parallel, and small errors are then strongly amplified. Calculate its magnitude first. If the angle is below a limit, for example fifteen degrees, the program should report an invalid attitude instead of a number without meaning.
[acc.7 | key | M&C §5.1, p. 185]
TRIAD reproduces the first direction exactly and uses the second only for the remaining rotation. The more accurate sensor comes first. The method has no weights and no access to further directions, and it needs a test of the angle between the vectors.

## wahba | 4 · Wahba's problem
[wahba.1 | normal | M&C §5.2, p. 186]
In nineteen sixty-five, Grace Wahba formulated the general problem. Given is any number of vector pairs, and each has a weight. The rotation is wanted that fits all pairs best. Almost all methods for more than two directions are based on this problem, and they differ only in the calculation.
[wahba.2 | normal | M&C §5.2, p. 186, Eq. (5.7)]
The criterion is a least squares sum. For each pair, the difference between the measured vector and the transformed reference vector is squared and multiplied by the weight. The attitude matrix is chosen so that the sum is as small as possible. In addition, the matrix must be orthogonal and have determinant plus one.
[wahba.3 | normal | M&C §5.5.2, pp. 206–207, Eq. (5.112)]
The weight is the inverse of the variance, as in every weighted least squares problem. In the example, the Sun sensor is four times more accurate than the magnetometer. Its weight is therefore sixteen times larger. Only the ratio of the weights influences the attitude, a common factor cancels.
[wahba.4 | normal | M&C §5.6, pp. 209–210]
This choice can be justified by statistics. If the errors are distributed symmetrically about the true direction, Wahba's criterion with these weights gives the maximum likelihood estimate. No other attitude explains the measured directions better. With arbitrary weights the result is still a valid rotation, but it isn't the best one.
[wahba.5 | normal | M&C §5.2, p. 186, Eqs. (5.8)–(5.9)]
The sum can be simplified. For unit vectors, the squared difference is two minus twice the scalar product. The constant part doesn't influence the solution. Therefore, minimising the sum of the squares is the same as maximising the weighted sum of the scalar products between measured and transformed directions.
[wahba.6 | normal | M&C §5.2, p. 186, Eqs. (5.9), (5.11)]
This sum can be written with one matrix. The matrix B is the weighted sum of the products of b and the transposed r. The quantity to be maximised is the trace of A times B transposed. With B, all measurements are condensed into nine numbers. The further effort doesn't depend on the number of directions.
[wahba.7 | normal | M&C §5.2, pp. 186–187, Eqs. (5.12)–(5.13)]
B itself isn't an attitude matrix, because it generally isn't orthogonal. The solution is the rotation that is closest to B, measured by the sum of the squared differences of the elements. An ordinary least squares solution for the nine elements would ignore the orthogonality and wouldn't be a rotation. This constraint makes the problem nonlinear.
[wahba.8 | normal | -]
How large is the advantage over TRIAD? In our example it is hardly measurable, because the Sun sensor is much more accurate. For two sensors with equal accuracy and the same angle, the total error decreases by seven percent. The real advantage is the use of more than two directions and of correct weights.
[wahba.9 | key | M&C §5.2, p. 186, Eqs. (5.7), (5.11)]
Wahba's problem searches for the rotation with the smallest weighted sum of squared differences. The weights are inverse variances. All data are contained in the matrix B, and the solution maximises the trace of A times B transposed.

## dav | 5 · Davenport's q method
[dav.1 | normal | M&C §5.3.1, p. 187]
Paul Davenport found the first solution that was useful in practice. He replaced the attitude matrix by the quaternion. The nine elements of the matrix with six constraints become four components with only one constraint, the length of the quaternion. The orthogonality is then satisfied automatically.
[dav.2 | normal | M&C §5.3.1, p. 187, Eqs. (5.16)–(5.17)]
Every element of the attitude matrix is a sum of products of two quaternion components. The trace in Wahba's problem is linear in these elements. Together this gives a quadratic form, q transposed times K times q. The symmetric matrix K has four rows and four columns and contains all measurements.
[dav.3 | normal | M&C §5.3.1, pp. 187–188, Eqs. (5.17)–(5.18)]
K is built from B. The upper left block contains the symmetric part of B and its trace, the lower right element is the trace. The vector z contains the differences between the elements of B across the diagonal. Its signs depend on the convention of the quaternion, and you determine them in the exercise.
[dav.4 | normal | -]
A numerical test finds a wrong sign immediately. Take a random quaternion and a random matrix B. Calculate the trace directly with the attitude matrix, and then the quadratic form with K. Both numbers must agree to rounding accuracy for every quaternion. A correct result for a single example with a small angle isn't sufficient.
[dav.5 | normal | M&C §5.3.1, p. 188, Eqs. (5.19)–(5.23)]
Now the quadratic form is maximised for a quaternion of length one. We express q in the four orthogonal eigenvectors of K. The value of the form is then a weighted average of the four eigenvalues. An average can't be larger than the largest eigenvalue, and it reaches this value when q is the corresponding eigenvector.
[dav.6 | normal | M&C §5.3.1, pp. 188–189]
The nonlinear problem has thus become an eigenvalue problem. No initial value is necessary, and a local minimum can't mislead the calculation. The sign of the eigenvector is arbitrary, but both signs describe the same attitude. For a continuous output, the sign that is closer to the previous quaternion is selected.
[dav.7 | normal | M&C §5.3.1, p. 189]
The eigenvalues also show whether the solution is unique. With only one direction, the two largest eigenvalues are equal, and every mixture of the two eigenvectors is a solution. The method hasn't failed in this case, the data are insufficient. In the example with sixty degrees, the second eigenvalue is nine percent smaller. At ten degrees the difference is only three tenths of a percent.
[dav.8 | key | M&C §5.3.1, p. 188, Eq. (5.23)]
With the quaternion, Wahba's problem becomes the maximum of a quadratic form. The optimal quaternion is the normalised eigenvector of K for the largest eigenvalue. If the two largest eigenvalues are equal, the data don't determine the attitude.

## impl | 6 · QUEST and implementation
[impl.1 | normal | M&C §5.3.2, p. 189]
In nineteen seventy-eight, Davenport's method was used for the astronomy satellite HEAO-B. The satellite MAGSAT followed one year later and required more frequent solutions. The computers of that time couldn't calculate the eigenvalues fast enough. For this purpose, the QUEST method was developed, and it became the most widely used one.
[impl.2 | normal | M&C §5.3.2, pp. 190–191]
QUEST doesn't calculate all eigenvalues. It searches only for the largest one as the root of the characteristic polynomial, with Newton's method. A very good starting value is known in advance, so one iteration is usually sufficient. The quaternion then follows from a small linear system. The solved problem is the same, only the calculation differs.
[impl.3 | normal | M&C §5.3.2–§5.3.4, pp. 191–192]
The speed has a price. The roots of a characteristic polynomial are in principle less robust than a direct eigenvalue calculation. In addition, the formulas lose their accuracy when the attitude is a rotation of one hundred and eighty degrees. The remedy is a temporary change of the reference axes, called the method of sequential rotations.
[impl.4 | normal | M&C §5.2, p. 187; M&C §5.3.1, p. 189; M&C §5.4.1, pp. 196–197]
On present computers, the original method is the better choice, provided that a robust routine for symmetric eigenvalue problems is available. For a matrix with four rows this takes microseconds. An alternative is the singular value decomposition of B, which gives the attitude matrix directly. All methods must give the same attitude within the numerical accuracy.
[impl.5 | normal | SciPy documentation, Rotation.align_vectors]
Library functions need care with the conventions. SciPy has a function called align vectors that solves Wahba's problem. If the body vectors are the first argument and the reference vectors the second, the returned matrix is the attitude matrix. The returned quaternion, however, is the conjugate of ours. Therefore, compare matrices and not quaternions.
[impl.6 | normal | -]
The numerical range also deserves attention. For a star tracker with an error of two arcseconds, the weight in inverse square radians is about ten billion. In single precision, this can cause a loss of accuracy. Divide all weights by their sum. The attitude doesn't change, and the elements of K stay in the range of one.
[impl.7 | normal | -]
A complete test uses several thousand random attitudes without noise. The calculated attitude must agree with the true one to rounding accuracy. Rotations of one hundred and eighty degrees and an attitude close to the identity belong to the test. Then follow a permutation of the pairs, a common factor on the weights, and a comparison with a second method.
[impl.8 | key | M&C §5.3.1–§5.3.2, pp. 189–191]
QUEST and Davenport's method solve the same problem. Today a robust eigenvalue routine is preferred. Check the conventions of every library, normalise the weights, and include rotations by half a turn in the test.

## cov | 7 · Covariance and geometry
[cov.1 | normal | M&C §5.5.2, pp. 205–206, Eq. (5.107)]
An attitude without an accuracy can't be used by a filter. The usual model for the errors of a direction is the QUEST measurement model. The error lies in the plane perpendicular to the true direction and has the same standard deviation in both axes of this plane. There is no error along the direction, because the length is always one.
[cov.2 | normal | M&C §5.5.2, pp. 206–207, Eqs. (5.113)–(5.114)]
From this model follows a compact result. Each direction contributes an information matrix, the inverse variance times the identity minus b times b transposed. The contributions are added. The inverse of the sum is the covariance of the attitude error in body axes. Only the directions and the standard deviations are needed, not the measured values.
[cov.3 | normal | M&C §5.5.2, pp. 206–207, Eq. (5.114)]
The matrix in brackets is a projection. It removes the component along b, so the direction gives no information about a rotation about itself. For the two axes perpendicular to b, it gives the full information. This is the same statement as the count of the degrees of freedom, now with numbers.
[cov.4 | normal | -]
For the example, the formula gives two point three degrees about the Sun direction and half a degree about the other two axes. The total is two point four degrees. A simulation with forty thousand random measurements gives the same values within one percent. The covariance can therefore be calculated before the mission, without measured data.
[cov.5 | normal | -]
The diagram shows the total error as a function of the angle between the Sun and the magnetic field. At ninety degrees it reaches its minimum of two point one degrees. At thirty degrees it is twice as large, at ten degrees almost twelve degrees. The sensors are the same in all cases, only the geometry changes.
[cov.6 | normal | M&C §5.5.3, pp. 207–208, Eq. (5.120)]
For a small angle, the largest error belongs to a rotation about the common direction of the vectors. It is inversely proportional to the sine of the angle. The accuracy along an orbit varies accordingly. A specification must therefore state for which geometry the value applies, or for which percentage of the time.
[cov.7 | normal | M&C §5.5.2, p. 207, Eq. (5.114)]
The same formula describes the star tracker. Nine stars in a field of view of twelve degrees, each with an error of two arcseconds, give seven tenths of an arcsecond perpendicular to the boresight and about eight arcseconds around it. All stars lie within a narrow cone, so the rotation about its axis is poorly determined. This confirms the values of the last lecture.
[cov.8 | normal | M&C §5.5.2, p. 206, Eq. (5.109)]
Errors of the reference vectors are included in the same way. The variances of the sensor and of the reference vector are added. For the magnetometer, this covers the errors of the field model and of the position. But this is only correct for random errors. A constant offset of the magnetometer isn't reduced by averaging, and it must be calibrated.
[cov.9 | key | M&C §5.5.2, pp. 206–207, Eqs. (5.113)–(5.114)]
The information of all directions is added, and the inverse is the covariance of the attitude error. Each direction determines two axes and says nothing about the rotation about itself. A small angle between the directions gives a large error, regardless of the quality of the sensors.

## ver | 8 · Data check and operation
[ver.1 | normal | M&C §5.3.1, p. 189]
Wahba's criterion also supplies a test of the data. If the weights are the inverse variances, twice the minimum value follows a chi-square distribution. The number of degrees of freedom is two N minus three, because each direction gives two numbers and the attitude uses three. A value that is much too large indicates an error in the data.
[ver.2 | normal | -]
For nine stars, there are fifteen degrees of freedom. The average of the test value is therefore fifteen, and ninety-five percent of the values lie below twenty-five. For operation, a limit with few false alarms is chosen. Only one of one thousand correct images exceeds a value of thirty-eight.
[ver.3 | normal | -]
We test this limit with a faulty star. Its measured position is shifted by twenty arcseconds, about ten times the normal error. The typical test value rises to almost ninety, and practically every faulty image is detected. Without the test, the error about the boresight would more than double, although the result still looks plausible.
[ver.4 | normal | -]
With only two directions, one degree of freedom remains. This is the angle between the vectors. In the example, the difference between the measured and the calculated angle has a standard deviation of two point one degrees. A limit of three sigma is about six degrees. An error that doesn't change this angle can't be detected by this test.
[ver.5 | normal | M&C Ch. 5, p. 183]
The measurements must belong to the same time. In a polar low orbit, the magnetic field turns by one to two degrees in ten seconds. Data of this age cause an error as large as that of the magnetometer. If the sensors are read at different times, the gyro data are used to transform all directions to one time.
[ver.6 | normal | -]
The program should release an attitude only if four conditions are satisfied. At least two directions are valid. The angle between them is large enough. The two largest eigenvalues are clearly different. The test value lies below its limit. Otherwise the status is invalid, and the satellite remains in a safe mode that needs no complete attitude.
[ver.7 | normal | -]
The filter receives the attitude together with its covariance as the initial value. Both belong together, because the initial uncertainty decides how the first measurements are weighted. After the start, the static solution remains useful as an independent monitor. If the difference between both solutions exceeds the expected value, one of them is wrong.
[ver.8 | key | M&C §5.3.1, p. 189]
Twice the minimum of Wahba's criterion is a chi-square test for the data. It needs correct weights and more than the minimum number of directions to be effective. Use only simultaneous measurements, and transfer the attitude to the filter together with its covariance.

## recap | Summary
[recap.1 | normal | M&C §5.1, pp. 184–185]
An attitude requires at least two directions that aren't parallel. TRIAD constructs a coordinate system from exactly two of them and trusts the first one completely. It is suitable for simple systems, if the more accurate sensor comes first.
[recap.2 | normal | M&C §5.2, p. 186, Eqs. (5.7), (5.11); M&C §5.3.1, p. 188, Eq. (5.23)]
Wahba's problem takes any number of directions with weights. Davenport's method condenses the data into the matrix K, and the optimal quaternion is the eigenvector for the largest eigenvalue. QUEST solves the same problem with less computing time.
[recap.3 | normal | M&C §5.5.2, p. 207, Eq. (5.114)]
The covariance follows from the directions and the sensor errors alone. The geometry is as important as the quality of the sensors. The minimum value of the criterion shows whether the data are consistent with the assumed errors.
[recap.4 | key | -]
A static solution uses only the data of one moment. It ignores the gyro and all earlier measurements. The next lecture combines both sources in the multiplicative extended Kalman filter, which estimates the attitude and the bias of the gyro at the same time.
