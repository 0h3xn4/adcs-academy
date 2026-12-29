# m05.L1 Random vectors and least squares

## open | Introduction
[open.1 | normal | M&C §12.3.1, p. 451]
This lecture treats the estimation of constant quantities from measurements with errors. The method is least squares. Every sensor on a satellite needs calibration constants, every orbit determination needs an initial state, and both are calculated from more measurements than unknowns. The result has two parts, the estimated value and its uncertainty.
[open.2 | normal | -]
The second part is the reason for the theory. A calibration constant without an uncertainty can't be used in an error budget. A state vector without a covariance can't be used for the avoidance of a collision. The covariance also shows before a test whether the planned measurements are sufficient, and it is the input of the Kalman filter in the next lecture.
[open.3 | normal | -]
One example accompanies us. The bias of a gyro depends on its temperature. In a thermal chamber the bias is measured at nine temperatures from minus twenty to plus sixty degrees. Each measurement has a standard deviation of zero point zero five degrees per hour. We look for a straight line with two unknowns, the bias at zero degrees and the temperature coefficient.
[open.4 | normal | - | pause]
We assume linear algebra and elementary statistics. The quantities to be estimated are constant during the measurement. Quantities that change with time are the subject of the next lecture. The generation of correlated samples, the solution with the orthogonal decomposition and its covariance are your tasks in the lesson, so the lecture gives only the principle.
[open.5 | normal | - | pause]
The lecture has eight sections. The first three introduce the measurement model, the covariance and its transformation. Then we derive the weighted least squares solution and its covariance. Section six treats the numerical solution. The last two sections cover the validation with residuals and the extension to nonlinear models.
[open.6 | key | -]
After this lecture you can formulate a linear measurement model, interpret and transform a covariance matrix, derive the weighted least squares estimate and its covariance, select a numerically stable solution, detect a wrong model from the residuals, and extend the method to nonlinear measurements.

## meas | 1 · Measurements and errors
[meas.1 | normal | M&C §12.3.1, p. 451]
Three values have to be distinguished. The true value is what we look for, and in practice it is never known. The measured value is the true value plus the measurement error. The estimated value is the result of the calculation. The measurement error is unknown as well, because it is the difference to the unknown true value.
[meas.2 | normal | M&C §12.3.1, p. 451]
The residual is the measured value minus the estimated value. It can always be calculated. The residual and the measurement error are often confused in test reports. The residuals show how well the model describes the data. They don't directly show how close the estimate is to the truth.
[meas.3 | normal | Vallado §10.2.1, p. 740]
The error has several components. Noise is the random scatter around the mean value. A bias is a constant offset. A drift is a slow and unpredictable change of the mean. Least squares reduces the influence of the noise. It doesn't remove a bias of the instrument, unless the bias is one of the unknowns in the model.
[meas.4 | normal | M&C §12.3.2, pp. 451–452, Eqs. (12.78)–(12.79)]
In the linear model all measurements are elements of one vector y. It is the matrix H multiplied by the vector of the unknowns, plus the noise vector v. The noise has a mean value of zero and the covariance matrix R. The matrix H contains only known quantities. It describes what the test measures.
[meas.5 | normal | -]
For the gyro, the vector y contains the nine measured values of the bias. Every row of H consists of a one and the temperature of the measurement. The vector x contains the bias at zero degrees and the temperature coefficient. The noise matrix R is diagonal, because the nine measurements are independent, and all variances are equal.
[meas.6 | normal | -]
The word linear refers to the unknowns, not to the temperature. A model with the square of the temperature is still a linear problem. It has a third unknown and a third column in H with the squared temperatures. This covers polynomials, scale factors, misalignments and many other calibration models, as long as the unknowns appear only as factors.
[meas.7 | key | M&C §12.3.1–12.3.2, pp. 451–452]
A measurement is the true value plus an error. The linear model writes all measurements as H times x plus v, with zero-mean noise and the covariance R. The residual is known, the error isn't.

## cov | 2 · Mean and covariance
[cov.1 | normal | M&C §12.3.2, p. 452; NFBP App. A, p. 105]
A vector whose elements are random numbers is a random vector. Its mean is the vector of the expected values. Its covariance matrix is the expected value of the deviation from the mean times its transpose. The matrix is symmetric, and it is positive semi-definite, because it can't assign a negative variance to any direction.
[cov.2 | normal | NFBP App. A, p. 105; §2.1.1, p. 11, Eq. (2.5); Vallado §10.2.1, p. 747]
The diagonal contains the variances, the squares of the standard deviations. The elements outside the diagonal contain the covariances. They are the product of the two standard deviations and the correlation coefficient. This coefficient is between minus one and plus one. A value of zero means that the two components aren't correlated.
[cov.3 | normal | Vallado §10.2.1, p. 747]
The units deserve attention. For a state with position and velocity, the blocks of the matrix have the units square metres, square metres per second, and square metres per second squared. A conversion from kilometres to metres changes the first block by a factor of one million. An interface must therefore state the units and the order of the elements.
[cov.4 | normal | NFBP App. A, p. 105; Vallado §10.2.1, pp. 747–748]
The normal distribution is described completely by its mean and covariance. In two or three dimensions we draw the covariance as an ellipse or an ellipsoid. The eigenvectors give the directions of its axes, and the square roots of the eigenvalues give the standard deviations along them. The figure shows two components with a correlation of zero point eight.
[cov.5 | normal | Vallado §10.2.1, p. 745, Table 10-1]
The probability inside such an ellipsoid depends on the number of dimensions. In one dimension, one sigma contains sixty-eight percent. In three dimensions, the ellipsoid of one sigma contains only twenty percent. A requirement for the accuracy of a position has to state the number of dimensions and the probability, not only the number of sigmas.
[cov.6 | normal | Vallado §10.2.1, p. 743, Eq. (10-5)]
From samples, for example the runs of a Monte Carlo simulation, we calculate the sample mean and the sample covariance. The sum of the squared deviations is divided by the number of samples minus one. The lesson explains this divisor. With few samples the result is itself uncertain, and a comparison with a requirement must include this uncertainty.
[cov.7 | key | NFBP App. A, p. 105; Vallado §10.2.1, p. 747]
The covariance matrix contains the variances on the diagonal and the correlations outside it. Its eigenvectors and eigenvalues define the error ellipsoid. State the units, the order of the elements and the number of dimensions.

## map | 3 · Linear transformations
[map.1 | normal | -]
Estimated quantities are seldom used in the form in which they were calculated. A position is rotated into another frame, a bias is converted to another unit, or a prediction is calculated from the constants. All these operations are linear, y equals A times x plus b, with known A and b. We need the mean and the covariance of y.
[map.2 | normal | M&C Example 12.4, p. 460; NFBP §2.1.1, p. 11, Eqs. (2.13)–(2.14)]
The derivation needs only one property, that the expected value of a linear function is the linear function of the expected value. So the mean of y is A times the mean of x plus b. If we subtract it from y, the constant b cancels. The deviation of y is A times the deviation of x.
[map.3 | normal | M&C Example 12.4, p. 460; Vallado §10.2.1, p. 746, Eq. (10-8)]
Now we insert this deviation into the definition of the covariance. The known matrix A and its transpose leave the expected value on both sides, and between them remains the covariance of x. The covariance of y is A times P times A transposed. The derivation doesn't use the normal distribution. The result is valid for every distribution with a finite covariance.
[map.4 | normal | -]
A numerical example is the position error of a satellite in its orbital frame. The standard deviation is ten metres in the radial direction and sixty metres along the track, without correlation. We rotate the matrix by forty degrees into the frame of an instrument. The standard deviations become thirty-nine and forty-six metres, and the correlation coefficient becomes zero point nine four.
[map.5 | normal | -]
The uncertainty has not changed, only its description. The ellipse is the same, and so are the eigenvalues. If only the two standard deviations are transferred to the instrument team, the information about the long and the short axis is lost. The error in one direction would be overestimated by a factor of four. A covariance is therefore always transferred as a complete matrix.
[map.6 | normal | NFBP App. A, pp. 105–106, Eqs. (A.4)–(A.8)]
The same rule is used in the other direction for simulations. A generator delivers independent random numbers with a variance of one. A linear transformation gives them the required covariance. For the matrix we need a square root of P, for example the Cholesky factor, a lower triangular matrix. In the lesson you derive the transformation and implement it.
[map.7 | normal | NFBP App. A, p. 106, Eqs. (A.7)–(A.8)]
The Cholesky factor exists only if P is positive definite. If one direction is known perfectly, its variance is zero and the function reports an error. This happens, for example, with an unused element of a state vector. A decomposition into eigenvectors and eigenvalues also works in this case. A negative eigenvalue, however, indicates a defect in the software.
[map.8 | key | Vallado §10.2.1, p. 746, Eq. (10-8); M&C Example 12.4, p. 460]
For a linear transformation, the mean becomes A times the mean plus b, and the covariance becomes A P A transposed. The rule doesn't depend on the distribution. Always transfer the complete matrix.

## ls | 4 · Weighted least squares
[ls.1 | normal | M&C §12.3.2, p. 451; Vallado §10.1, p. 731]
There are nine measurements and two unknowns, so in general no line passes through all points. Least squares selects the estimate for which the sum of the squared residuals is smallest. Legendre and Gauss published the method independently at the beginning of the nineteenth century, and Gauss used it for the determination of orbits.
[ls.2 | normal | M&C §12.3.2, p. 452, Eq. (12.80); Vallado §10.2.2, p. 750]
Measurements of different quality need weights. Each residual is divided by the standard deviation of its measurement before it is squared. In matrix form, the cost function is the residual transposed times the weight matrix W times the residual. The weight matrix is the inverse of R. This form also includes measurements with correlated errors.
[ls.3 | normal | M&C §12.3.2, p. 452, Eqs. (12.80)–(12.81)]
For the minimum, the derivative with respect to the estimate must be zero. The derivative of the quadratic form is minus two times H transposed W times the residual. We set it to zero and insert y minus H times x. The result is the system of the normal equations. It has as many equations as unknowns, independent of the number of measurements.
[ls.4 | normal | M&C §12.3.2, p. 452, Eq. (12.82)]
The second derivative is two times H transposed W H. This matrix is positive definite if the columns of H are linearly independent. Then the cost function has exactly one minimum. The condition has a physical meaning. The measurements must contain information about every unknown. This property is called observability.
[ls.5 | normal | -]
A test at only one temperature violates the condition. The two columns of H are then proportional, and the bias and the temperature coefficient can't be separated, no matter how often the measurement is repeated. The same occurs in orbit determination if all measurements come from a single short pass. More data doesn't help, the geometry must change.
[ls.6 | normal | -]
For the gyro the solution is a bias of one point one eight degrees per hour at zero degrees and a coefficient of zero point zero one five six degrees per hour and degree. The plot shows the measurements and the line. The largest residual is one point three standard deviations, which is plausible for nine measurements.
[ls.7 | normal | -]
We change one point to show the effect of the weights. The value at fifty degrees now comes from a second sensor with a five times larger standard deviation, and it is wrong by half a degree per hour. With equal weights it turns the line clearly. With the correct weights the result is nearly the original one. The weights have to come from the datasheet or from a test, not from the desired result.
[ls.8 | key | M&C §12.3.2, p. 452, Eq. (12.81)]
The weighted least squares estimate minimises the sum of the squared residuals, each divided by its variance. It follows from the normal equations and is unique if the columns of H are linearly independent.

## acc | 5 · Covariance of the estimate
[acc.1 | normal | M&C §12.3.2, p. 452, Eqs. (12.81)–(12.83)]
The estimate is a linear function of the measurements, and the measurements contain random errors. So the estimate is a random vector. We insert the measurement model into the solution. The product of the inverse matrix with H transposed W H is the identity. The estimate is the true value plus a matrix times the noise.
[acc.2 | normal | M&C §12.3.2, p. 452]
The noise has a mean value of zero, so the expected value of the estimate is the true value. The estimator is unbiased. This is valid for every choice of the weights. Wrong weights therefore don't cause a systematic error. They make the estimate less accurate than possible, and they make the calculated covariance wrong.
[acc.3 | normal | M&C §12.3.4, p. 456, Eqs. (12.101)–(12.102)]
The covariance follows from the rule of section three. The matrix in front of the noise takes the role of A, and the covariance of the noise is R. With the weight equal to the inverse of R, most of the factors cancel. The covariance of the estimate is the inverse of H transposed times R inverse times H.
[acc.4 | normal | M&C §12.3.4, p. 456]
The measured values don't appear in this formula. It contains only the geometry of the test in H and the quality of the sensor in R. The accuracy can therefore be calculated before a single measurement exists. This makes it a tool for planning. The number of temperatures, their range and the noise are varied until the requirement is fulfilled.
[acc.5 | normal | -]
We use the covariance to predict the bias at other temperatures. The prediction is a linear function of the two unknowns, so the rule for transformations applies. The plot shows a band of three standard deviations around the line. At sixty degrees the standard deviation is zero point zero three one, at eighty degrees, outside of the tested range, zero point zero four two.
[acc.6 | normal | M&C §12.3.3, p. 453, Eq. (12.86); §12.3.4, p. 456, Eq. (12.100)]
The inverse of the covariance is called the information matrix. For independent measurements the information of the groups is simply added. A new test therefore adds its own term to the existing matrix, and the old data aren't needed again. The recursive estimator in the next lecture is based on this property.
[acc.7 | normal | M&C §12.3.4, pp. 455–456, Eqs. (12.98)–(12.102)]
There is a lower limit for the covariance of every unbiased estimator, the Cramer Rao bound. For normally distributed noise, weighted least squares reaches this limit. No other unbiased method can extract more from the same data. If the accuracy isn't sufficient, a different algorithm doesn't help. Better sensors, more measurements or a better geometry are necessary.
[acc.8 | normal | -]
The formula is only as good as its assumptions. It assumes that the model is complete, that the noise has a mean of zero and that R is correct. A bias common to all measurements, for example an error of the reference sensor, doesn't appear in it. Such contributions have to be added separately in the error budget.
[acc.9 | key | M&C §12.3.4, p. 456, Eq. (12.102)]
The estimate is unbiased, and its covariance is the inverse of H transposed R inverse H. It doesn't depend on the measured values, so it can be used to design the test.

## num | 6 · Numerical solution
[num.1 | normal | Ipsen 2025, §1, p. 1]
The formulas are correct, but the inverse shouldn't be calculated in the software. The sensitivity of the solution to rounding errors is described by the condition number of H. It is the ratio of the largest to the smallest singular value. The normal equations contain H transposed H, and its condition number is the square of that of H.
[num.2 | normal | Ipsen 2025, §1, p. 1]
In double precision, about sixteen decimal digits are available. The square consumes them twice as fast. If the condition number of H reaches ten to the seven, the normal equations are numerically singular. The recommended methods are the orthogonal decomposition, called Q R, and the singular value decomposition. Both work with H itself and don't form the product.
[num.3 | normal | -]
An example shows that this isn't an academic case. A rate changes slowly, and we fit a line to eleven samples at intervals of one second. The time tags are seconds since the year two thousand, about eight hundred and fifty million. The determinant of the normal equations is one thousand two hundred and ten. In double precision the computer obtains exactly zero.
[num.4 | normal | -]
The reason is the subtraction of two almost equal numbers with twenty digits. The program stops with a division by zero, or with slightly different data it returns a wrong slope without a message. For samples every two seconds, the slope even has the wrong sign. The decomposition with orthogonal columns gives the correct slope with more than twelve digits from the same data.
[num.5 | normal | Ipsen 2025, §1, p. 1]
The decomposition writes H as the product of a matrix with orthonormal columns and an upper triangular matrix. The length of a vector doesn't change when it is multiplied by orthonormal columns, so the condition number of the triangular matrix is that of H and not its square. The final system is solved by back substitution. The complete derivation is part of the lesson.
[num.6 | normal | NFBP §7.1, p. 64]
Independent of the method, the problem should be scaled. If the time is counted from the first sample, the condition number of the example decreases by many orders of magnitude, and even the normal equations work. Unknowns with very different units, such as metres and radians per second, are scaled to similar magnitudes. The results are converted back at the end.
[num.7 | normal | -]
For a review of the software, three questions are sufficient. Does the code form H transposed H or an explicit inverse? Is the condition number calculated and compared with a limit? And is there a test with a badly conditioned problem and a known solution? A test with exact data must return the exact parameters up to rounding errors.
[num.8 | key | Ipsen 2025, §1, p. 1; NFBP §7.1, p. 64]
The normal equations square the condition number. Shift and scale the data first, then use an orthogonal decomposition. Monitor the condition number, and test the software with a badly conditioned problem.

## res | 7 · Residuals and model validation
[res.1 | normal | Vallado §10.2.1, p. 750]
The calculation always returns a result, also for a wrong model. A curve can fit the data well and still have no value for a prediction. The validation is therefore a separate step. It uses the residuals, each divided by the standard deviation of its measurement. For a correct model, they are of the order of one and show no pattern.
[res.2 | normal | -]
The plot shows the residuals of the gyro example. They are between minus one and plus one point three, and they show no clear pattern. The sum of their squares is four point nine. Its expected value is the number of measurements minus the number of unknowns, here seven. The assumed noise and the linear model are consistent with these data.
[res.3 | normal | -]
Now we take a second gyro, whose bias also has a quadratic term. The straight line gives almost the same coefficients. But the residuals form an arc, positive at both ends and negative in the middle. The sum of the squares is forty-three instead of seven. The pattern indicates a missing term, and the size of the sum confirms that noise can't explain it.
[res.4 | normal | -]
With a third unknown for the quadratic term, the sum decreases to four point two and the pattern disappears. The consequence appears outside of the measured range. At eighty degrees the straight line predicts two point four degrees per hour, and the quadratic model almost three. The calculated standard deviation of the line was only zero point zero four. It can't show an error of the model.
[res.5 | normal | Vallado §10.2, p. 734; §10.2.1, p. 750]
More unknowns always reduce the sum. A polynomial of the eighth degree passes through all nine points, and its residuals are zero. Between the points and beyond them it is useless, because it describes the noise. A new term needs a physical reason, and it should be confirmed with measurements that weren't used in the fit.
[res.6 | normal | Vallado §10.2.1, pp. 748–750]
Single wrong measurements, called outliers, have a large influence because the residuals are squared. They can be rejected if the residual exceeds a limit of several standard deviations. With few data this is dangerous, and it must not be repeated until everything fits. Every rejected value is documented, and the cause is examined.
[res.7 | key | Vallado §10.2.1, pp. 748–750]
Validate every fit with the normalised residuals. A pattern indicates a missing term, and the weighted sum of squares should be near the number of measurements minus the number of unknowns. The covariance doesn't contain errors of the model.

## nonl | 8 · Nonlinear least squares
[nonl.1 | normal | M&C §12.3.5, p. 456, Eqs. (12.103)–(12.104)]
Many measurements in space flight are nonlinear functions of the unknowns, for example a distance or a direction. The model is then y equals h of x plus v. The cost function has the same form, but in general there is no closed solution for its minimum. The linear method is used repeatedly instead.
[nonl.2 | normal | M&C §12.3.5, p. 457, Eqs. (12.105)–(12.111)]
We need a first estimate. The function h is replaced by its Taylor series of the first order at this point. The matrix H now contains the partial derivatives. The difference between the measurement and the predicted measurement takes the place of y. The linear solution gives a correction of the first estimate. This is repeated with the corrected value until the change is small.
[nonl.3 | normal | -]
The example is a position in a plane from the distances to three ground stations. A distance has a simple derivative, the unit vector from the station to the object. The first estimate is five kilometres away from the solution. The corrections are four point one kilometres, one point one kilometres, thirty-four metres and thirty-five centimetres.
[nonl.4 | normal | M&C §12.3.5, p. 459]
The covariance is calculated with the same formula as before, with the matrix H at the last estimate. Its result is an approximation, because the true position isn't known and the function is only locally linear. The approximation is good if the uncertainty is small compared with the distance over which the derivatives change.
[nonl.5 | normal | M&C §12.3.5, p. 459; Example 12.4, p. 461]
Convergence isn't guaranteed. We place the three stations almost on one line. A first estimate on the correct side leads to the correct position. A first estimate on the other side converges to a mirrored position, almost seven kilometres away. The iteration ends regularly, and the corrections become as small as in the correct case.
[nonl.6 | normal | -]
The residuals reveal the wrong solution. In the correct case they are a few metres, in the mirrored case several hundred metres. So the sum of the weighted squares must be checked after every iteration. A second protection is the start from several first estimates. A better geometry, with stations that aren't on one line, removes the ambiguity.
[nonl.7 | normal | M&C §12.3.5, pp. 461–462, Eq. (12.114)]
If the first estimate is poor, the full correction can make the cost larger. The Levenberg Marquardt method adds a term to the normal equations that shortens the step and turns it towards the steepest descent. It is more robust, but it also finds only the next minimum. Numerical libraries offer it as a standard function.
[nonl.8 | key | M&C §12.3.5, pp. 456–459]
Nonlinear least squares linearises at the current estimate, solves for a correction and repeats. It needs a good first estimate, and the residuals must be checked after the convergence.

## recap | Summary
[recap.1 | normal | M&C §12.3.2, p. 452, Eq. (12.81); §12.3.4, p. 456, Eq. (12.102)]
A linear measurement model has a known matrix H and noise with the covariance R. The weighted least squares estimate is unbiased. Its covariance depends only on H and R, and it can be calculated before the test. For normally distributed noise, no other unbiased estimator is better.
[recap.2 | normal | Vallado §10.2.1, p. 746, Eq. (10-8); Ipsen 2025, §1, p. 1]
A covariance is transformed with A P A transposed. The software shifts and scales the data and uses an orthogonal decomposition. The normalised residuals validate the model, because the covariance doesn't contain an error of the model.
[recap.3 | normal | -]
In the lesson you implement the sample statistics, the transformation, the generation of correlated samples and the least squares solver, first with the normal equations and then with the orthogonal decomposition. On paper you derive the variance of a linear combination and the best combination of two measurements.
[recap.4 | normal | -]
The next lecture extends the method to measurements that arrive one after the other. The new measurement updates the previous estimate without the old data. Together with a model for the change of the state with time, this leads to the Kalman filter.
