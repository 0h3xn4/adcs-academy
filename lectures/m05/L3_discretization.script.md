# m05.L3 From continuous to discrete models

## open | Introduction
[open.1 | normal | M&C §12.1.3, p. 434]
This lecture connects two descriptions of a system. The physics gives differential equations in continuous time. The Kalman filter of the previous lecture works in discrete steps and needs the matrices F and Q. We calculate these matrices from the differential equation, and we treat the noise models of sensors that belong to it.
[open.2 | normal | NFBP §2.2.3, p. 17]
Errors in this conversion are difficult to detect. A filter with a wrong process noise matrix still runs and still returns plausible values. If the matrix was only adjusted by hand for one time step, the filter becomes wrong as soon as the step is changed. A correct conversion makes the filter independent of the step and of the person who tuned it.
[open.3 | normal | -]
The example is one axis of a satellite. The state consists of the angle and the angular rate. A reaction wheel produces a known torque, and small disturbance torques act as noise. The moment of inertia is ten kilogram metres squared. The on-board computer executes the control and the filter at a fixed interval.
[open.4 | normal | - | pause]
We assume linear differential equations, the transformation of a covariance from lecture one and the Kalman filter from lecture two. The process noise matrix of the example and the discrete form of the Gauss Markov process are your derivations on paper, so the lecture shows the method and numerical results, but not these formulas.
[open.5 | normal | - | pause]
The lecture has eight sections. We start with the continuous model and the transition matrix. Then we treat constant inputs, continuous white noise and the process noise covariance. Section six describes a numerical method that gives all matrices at once. The last two sections cover models for sensor errors and the verification of the discrete model.
[open.6 | key | -]
After this lecture you can calculate the transition matrix and the input matrix for a constant input, explain spectral densities and their units, and calculate the process noise covariance from a continuous model. You can also select a model for the errors of a sensor and verify a discrete model with simple tests.

## cont | 1 · Continuous model and sampled system
[cont.1 | normal | M&C §12.1.3, p. 435, Eq. (12.44); NFBP §5.2.2, p. 44, Eq. (5.18)]
The general linear model has three parts. The derivative of the state is A times the state, plus B times the known input u, plus G times the noise w. The matrix A describes the dynamics, B the effect of the actuators, and G the points where the disturbances enter. All matrices are constant during one step.
[cont.2 | normal | -]
For the satellite axis, the derivative of the angle is the rate, and the derivative of the rate is the torque divided by the moment of inertia. The matrix A has a single one in the upper right corner. The torque of the wheel acts only on the rate, and so does the disturbance torque.
[cont.3 | normal | M&C §12.1.3, p. 434]
The computer sees this system only at the sampling times. An analogue to digital converter supplies the measurements, and a digital to analogue converter sends the command to the actuator. Between two sampling times the physics continues without the computer. The discrete model must describe exactly what happens during this interval.
[cont.4 | normal | M&C §12.1.3, pp. 435–436, Eqs. (12.46)–(12.49)]
We look for the discrete model from the previous lecture, extended by the input. The new state is F times the old state, plus Gamma times the input, plus the discrete noise. F is also written as Phi in the literature. We need three matrices, F, Gamma and the covariance Q d of the discrete noise.
[cont.5 | normal | -]
The three matrices have different sources of error. A wrong F shifts the prediction. A wrong Gamma gives an error at every command. A wrong Q d leaves the prediction unchanged, but the covariance and the gain are wrong. The third error is the most difficult one, because no single result looks wrong.
[cont.6 | key | M&C §12.1.3, pp. 435–436]
The continuous model has the matrices A, B and G. The discrete model needs F, Gamma and Q d for one step. The conversion has to describe the behaviour between the sampling times.

## phi | 2 · State transition matrix
[phi.1 | normal | M&C §12.1.3, p. 435, Eqs. (12.46)–(12.47)]
Without input and noise, the solution of the differential equation is the matrix exponential of A times delta t, multiplied by the initial state. This matrix exponential is the transition matrix F. It is the exact solution for a constant matrix A and any length of the step. It isn't an approximation for small steps.
[phi.2 | normal | M&C §12.1.3, p. 436, Eq. (12.50)]
The matrix exponential is defined by the same series as the exponential function of a number. It starts with the identity matrix, plus A delta t, plus one half A squared delta t squared, and so on. The exponential of a matrix is not the matrix of the exponentials of its elements. In NumPy, the function exp does the second and is wrong here.
[phi.3 | normal | NFBP §5.1.2, p. 42, Eq. (5.9)]
For the satellite axis, A multiplied by itself is zero. The series ends after two terms, and F has ones on the diagonal and delta t in the upper right corner. The new angle is the old angle plus the rate times the step. This is the matrix that we used without derivation in the previous lecture.
[phi.4 | normal | NFBP §2.2.2, p. 16, Table 1; M&C §6.2.2, p. 251, Eq. (6.59a)]
Many programs always stop after the second term. This first-order approximation is adequate only for steps that are short compared with the dynamics. A solar array with a natural frequency of zero point three hertz shows the limit. Without damping, the amplitude of its vibration must remain constant.
[phi.5 | normal | -]
With ten steps per second, the first-order approximation increases the amplitude by one point eight percent in every step. After ten seconds the calculated amplitude is almost six times too large. The model predicts an instability that doesn't exist. The matrix exponential keeps the amplitude constant for every step size.
[phi.6 | normal | NFBP §2.2.2, p. 16, Table 1]
For orbits, NASA has published a comparison. The covariance was propagated for one revolution, with an allowed error of one percent. The first-order approximation needs steps of zero point one two five seconds. A second-order method with the change of A allows sixteen seconds. The effort per step is only slightly larger, and the number of steps decreases by a factor of more than one hundred.
[phi.7 | normal | M&C §12.1.3, p. 435, Eq. (12.47)]
Two simple tests check a transition matrix. For a step of zero, it must be the identity matrix. And the matrix for two steps must be the product of the matrices for one step. The first-order approximation of the vibration fails the second test. Such tests don't need a reference solution and belong in the unit tests.
[phi.8 | key | M&C §12.1.3, pp. 435–436, Eqs. (12.47), (12.50)]
The transition matrix is the matrix exponential of A times the step. The first-order approximation is only valid for steps that are short compared with the dynamics. Check the identity for a step of zero and the product rule.

## zoh | 3 · Constant input during one step
[zoh.1 | normal | M&C §12.1.3, pp. 434–435, Fig. 12.2]
The command to the reaction wheel is calculated once per step and then held until the next value arrives. This behaviour is called a zero-order hold. The torque is therefore a staircase function. Within one step it is constant, and this makes an exact solution possible.
[zoh.2 | normal | M&C §12.1.3, p. 435, Eqs. (12.44)–(12.47)]
A torque that acts at the beginning of the step has more time to change the angle than a torque at the end. For each short interval, the effect is propagated with the matrix exponential of the remaining time. The sum over all intervals is an integral. Gamma is the integral of the matrix exponential over the step, multiplied by B.
[zoh.3 | normal | -]
We use numbers. The angle is half a degree, the rate minus zero point one degrees per second. The wheel produces twenty millinewton metres for one second. The angular acceleration is zero point one one five degrees per second squared. After one second the rate is plus zero point zero one five degrees per second and the angle zero point four five seven degrees.
[zoh.4 | normal | -]
A frequent simplification multiplies B by delta t and ignores the effect of the torque on the angle during the same step. The calculated angle is then zero point four degrees. The error of almost zero point zero six degrees occurs again with every command. For a fine-pointing satellite this is more than the complete error budget.
[zoh.5 | normal | M&C §12.1.3, p. 435, Eq. (12.47)]
Textbooks sometimes give a formula for Gamma with the inverse of A. It is valid only if this inverse exists. For the satellite axis, A is singular, and the same is true for every model that contains an integration. An implementation with this formula fails exactly for the most common models.
[zoh.6 | normal | M&C §12.1.3, p. 435]
A better method treats the input as an additional state. During the step its derivative is zero. The extended system has no input any more, and a single matrix exponential contains both F and Gamma as blocks. No inverse and no numerical integration are necessary. You develop this matrix in the lesson.
[zoh.7 | key | M&C §12.1.3, p. 435, Eqs. (12.46)–(12.47)]
The zero-order hold keeps the command constant during a step. Gamma is the integral of the matrix exponential over the step, times B. Calculate it with one matrix exponential of the extended system, not with the inverse of A.

## psd | 4 · White noise and spectral density
[psd.1 | normal | NFBP §1.1.1, pp. 1–2, Eqs. (1.3)–(1.5)]
The disturbance torque isn't known, so it is described statistically. Continuous white noise has a mean value of zero, and its values at two different times are not correlated, no matter how close the times are. Its strength is given by the matrix Q c, the power spectral density. This matrix is not a covariance.
[psd.2 | normal | NFBP §5.2.1, p. 43; §5.2.4, p. 45]
A single value of continuous white noise has no finite variance. No physical signal has this property, because every real signal has a limited bandwidth. White noise is a model for disturbances that change much faster than the system. Only its integral over a certain time has a physical meaning, and this integral has a finite variance.
[psd.3 | normal | NFBP §2.2.3.1, p. 18; §5.2.1, p. 43, Eq. (5.13)]
The integral of white noise is a random walk. Its variance is the spectral density multiplied by the time. For the satellite axis, the disturbance changes the angular rate. If the time is four times as long, the variance of the rate is four times as large, and the standard deviation only twice as large.
[psd.4 | normal | NFBP §2.2.3.1, p. 18; M&C Example 6.1, p. 252]
The units follow from this relation. The variance of the rate has the unit degrees squared per second squared. So the spectral density has the unit degrees squared per second cubed. Its square root has the unit degrees per second, per square root of a second. If a square root of a time appears in a datasheet, the value is the root of a spectral density.
[psd.5 | normal | -]
In the example, this square root is zero point zero zero two degrees per second, per square root of a second. After one hundred seconds without control, the standard deviation of the rate is zero point zero two degrees per second. The five curves show simulated rates. Most of them stay within two standard deviations, and none of them returns systematically to zero.
[psd.6 | normal | M&C §4.7.1, pp. 144–146, Eqs. (4.32), (4.35), (4.50)]
For sensors the relation is reversed. A gyro delivers the mean value of the rate during one sampling interval. The mean value of white noise has a variance equal to the spectral density divided by the interval. So the noise of a sample depends on the interval. A datasheet with a noise value in degrees per second is incomplete without the bandwidth or the sampling interval.
[psd.7 | normal | -]
A frequent error in simulations follows from this. The program draws a random number with the standard deviation from the datasheet in every step, independent of the step. If the step is changed, the simulated sensor becomes better or worse. The spectral density must be stored in the configuration, and the variance must be calculated from it and the current step.
[psd.8 | key | NFBP §1.1.1, p. 2, Eq. (1.5); §5.2.1, p. 43, Eq. (5.13)]
Continuous white noise is described by a spectral density, not by a variance. The variance of its integral is the density times the time. The variance of its mean value is the density divided by the time.

## qd | 5 · Covariance of the discrete process noise
[qd.1 | normal | NFBP §1.1.5, p. 6, Eqs. (1.42)–(1.43)]
During one step, the noise acts on the system continuously. Every small contribution is propagated to the end of the step with the matrix exponential of the remaining time, exactly like the constant input. The sum is a random vector with a mean value of zero. We need the covariance of this vector.
[qd.2 | normal | NFBP §1.1.5, p. 6, Eq. (1.42); §2.2.3, p. 17, Eq. (2.44)]
The covariance is the expected value of the sum times its transpose. This gives a double integral over two times. The noise at two different times isn't correlated, so only the contributions with equal times remain. The result is a single integral over the step. Its integrand has the known form, F times a covariance times F transposed.
[qd.3 | normal | -]
The figure shows the result for a step of ten seconds, simulated with four hundred cases. The noise acts only on the rate. Nevertheless the angle also has a random error at the end of the step, and the two errors are correlated. A disturbance early in the step changes both the rate and the angle.
[qd.4 | normal | M&C §6.2.2, p. 251, Eq. (6.59b)]
The first-order approximation multiplies G Q c G transposed by delta t. It ignores the propagation during the step. For the satellite axis, it contains only the variance of the rate. For short steps this is often adequate, because the next steps add the missing part. For a long step, or for a long gap between two measurements, it isn't.
[qd.5 | normal | NFBP §2.2.3, p. 17, Eq. (2.46)]
A second approximation assumes that the disturbance is constant within a step and changes randomly from step to step. It gives Gamma W Gamma transposed. This is a different physical model, in which the step size is a property of the disturbance. The covariance W is then only valid for the step for which it was determined.
[qd.6 | normal | -]
We compare the models. All of them are adjusted for a step of one second, and then the uncertainty of the angle is calculated after one hundred seconds without measurements. For a step of one second, all of them give one point one five degrees. This result alone doesn't show which model is correct.
[qd.7 | normal | NFBP §2.2.3, p. 17]
Now the step is changed. With a fixed matrix Q, the result is three point seven degrees for ten steps per second and zero point three four degrees for one step in ten seconds. The model with constant disturbances has the opposite error. Only the integral returns one point one five degrees in every case, because the physics doesn't depend on the step.
[qd.8 | key | NFBP §1.1.5, p. 6, Eq. (1.42); §2.2.3, p. 17]
The discrete process noise covariance is an integral of the propagated spectral density over the step. Only this integral gives results that are independent of the step size. A fixed matrix must be adjusted again after every change of the step.

## loan | 6 · Calculation with one matrix exponential
[loan.1 | normal | M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58); p. 285, ref. 40]
For small systems, the integral can be solved by hand. For a filter with fifteen states this isn't practical. Van Loan published a method in nineteen seventy-eight that needs only one matrix exponential. The method is used in attitude filters and is suitable for every constant model of the form that we use here.
[loan.2 | normal | M&C §6.2.2, p. 251, Eq. (6.56)]
A matrix with twice the size of the state is assembled from four blocks. The upper left block is minus A, the upper right block is G Q c G transposed, the lower left block is zero, and the lower right block is A transposed. Everything is multiplied by delta t. Then the matrix exponential is calculated.
[loan.3 | normal | M&C §6.2.2, p. 251, Eqs. (6.57)–(6.58)]
The result has the same block structure. One block is the transpose of F. Another block is the inverse of F times Q d. The product of the two suitable blocks gives Q d without any inverse. In the lesson you identify the blocks with the satellite axis, for which the series can be written on paper.
[loan.4 | normal | M&C §6.2.2, p. 251]
The method assumes that A, G and Q c are constant during the step. In attitude filters A contains the current angular rate, which changes slowly. The assumption is good if the rate changes little during one step. For strongly variable systems, the step is divided, and the covariances are combined.
[loan.5 | normal | -]
Rounding errors make the result slightly asymmetric. The mean of the matrix and its transpose removes this error. With very different units, for example radians and radians per second, or with very long steps, the numerical accuracy decreases. The matrix with minus A then contains rapidly increasing elements. Several shorter steps are the better solution.
[loan.6 | normal | -]
We have verified the method with an independent calculation. For the solar array with a small damping and a step of half a second, the integral was calculated numerically. The relative difference to Van Loan's method is below ten to the minus ten. A test of this kind takes a few lines and finds an exchanged block immediately.
[loan.7 | key | M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58)]
Van Loan's method calculates F and Q d with one matrix exponential of twice the size. The matrices must be constant during the step. Make the result symmetric, and verify the implementation with a numerical integral.

## err | 7 · Models for sensor errors
[err.1 | normal | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32)]
Sensor errors that change with time are described with the same mathematics. The standard model of a gyro is the best-known example. The measured rate is the true rate plus a bias plus white noise. The bias isn't constant. Its derivative is a second white noise. The two spectral densities characterise the instrument.
[err.2 | normal | M&C §4.7.1, pp. 144–145, Eqs. (4.39)–(4.40); NFBP §5.2.1, pp. 43–44, Eqs. (5.12)–(5.15)]
The first building block is the white noise itself. The second is the random walk for the bias. Its variance grows linearly with time and without limit. In a filter with regular measurements this isn't a problem, because the measurements limit the uncertainty of the bias. The process noise prevents the filter from regarding the bias as known.
[err.3 | normal | NFBP §5.2.1, p. 44]
Without measurements, the unlimited growth becomes a problem. In a long eclipse of a sensor, or if the bias isn't observable, the variance reaches values that no real instrument has. The next measurement is then weighted incorrectly, and in the extreme case the number overflows. A model with a limited variance is preferable here.
[err.4 | normal | NFBP §5.2.4, p. 45, Eq. (5.25)]
The third building block is the first-order Gauss Markov process. Its derivative contains an additional term that pulls the value back to zero with the time constant tau. A deviation at one time is still partly present later, but the correlation decreases to about thirty-seven percent after the time tau.
[err.5 | normal | NFBP §5.2.4, p. 45]
The figure compares both processes with the same noise and a time constant of ten minutes. At the beginning they hardly differ. After one hour, the random walk continues to spread, while the Gauss Markov process stays within constant limits. The limit depends on the spectral density and the time constant. You derive it in the lesson.
[err.6 | normal | NFBP §5.2.4, p. 45]
For this reason, the NASA guide for navigation filters recommends the Gauss Markov process for biases. The two parameters have a physical meaning. The stationary standard deviation is the instability of the bias from the datasheet or the test. The time constant is the time over which the bias remains approximately the same, often the orbital period because of the temperature.
[err.7 | normal | NFBP §5.2, pp. 43–45; M&C §6.2.2, p. 251]
All three building blocks have the form of our continuous model. A bias is added to the state vector as an additional state with its own row in A and its own spectral density. The method of the previous section then gives the complete discrete model. No special code for the individual sensor is required.
[err.8 | key | NFBP §5.2.1, p. 43; §5.2.4, p. 45]
White noise, random walk and the first-order Gauss Markov process are the building blocks for sensor errors. The variance of the random walk has no limit, the variance of the Gauss Markov process has one. All of them become additional states of the model.

## ver | 8 · Verification of the discrete model
[ver.1 | normal | -]
The discrete model is a component of the software and is verified separately, before it is used in a filter. Four tests are sufficient. They use only the properties of the exact solution and no reference data. A failed test therefore points directly to the conversion and not to the tuning.
[ver.2 | normal | NFBP §5.2.2, p. 44, Eq. (5.22)]
The first test divides the step. One step of ten seconds and ten steps of one second must give the same covariance. The recursion is F P F transposed plus Q d. This test finds a fixed Q, a wrong unit and a missing correlation between angle and rate, because all of them depend on the step.
[ver.3 | normal | -]
The second test compares the matrices with a numerical integration of the definition. The third test checks the limits. For a step of zero, F must be the identity and Q d must be zero. For a stable system and a very long step, Q d must approach the stationary covariance of the continuous system.
[ver.4 | normal | -]
The fourth test is a simulation. Random samples with the covariance Q d drive the discrete model, and the statistics of many runs are compared with the calculated covariance. For four hundred runs, the standard deviation has a statistical error of about three and a half percent. Differences of more than three times this value indicate an error in the code.
[ver.5 | normal | -]
Three rules help in projects. The configuration contains spectral densities and time constants with their units, not discrete variances. The time step is a variable that is read from the clock, because real steps vary and measurements are missing. And simulation and filter use the same conversion function, but different and documented parameters.
[ver.6 | normal | NFBP §2.2.3, p. 17]
The last point needs an explanation. The process noise of the filter usually has to be larger than the noise in the simulation. It also has to cover the errors of the model, for example a wrong moment of inertia. How large it must be, and how the choice is tested, is the topic of the next lecture.
[ver.7 | key | NFBP §2.2.3, p. 17; §5.2.2, p. 44, Eq. (5.22)]
Verify the discrete model before the filter. Divide the step, integrate numerically, check the limits and simulate. Store spectral densities with units, and calculate the discrete matrices from the actual step.

## recap | Summary
[recap.1 | normal | M&C §12.1.3, p. 435, Eqs. (12.46)–(12.47)]
The transition matrix is the matrix exponential of A times the step. A constant input during the step leads to an integral of this exponential. Both are exact for constant matrices. The first-order approximation needs steps that are short compared with the dynamics.
[recap.2 | normal | NFBP §1.1.5, p. 6, Eq. (1.42); M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58)]
Continuous white noise is described by a spectral density. The discrete covariance is its propagated integral over the step, and Van Loan's method calculates it with one matrix exponential. Only this covariance gives results that don't depend on the step size.
[recap.3 | normal | -]
In the lesson you implement the conversion for a constant input, Van Loan's method and two noise models. On paper you derive the position variance of a double integrator and the exact discrete form of the Gauss Markov process, and you compare both with your code.
[recap.4 | normal | -]
We now have all components of the filter. The remaining question is whether its covariance is true. The next lecture treats the statistical tests for the consistency, the systematic choice of Q and R, and smoothing, which uses all data of a pass or a test afterwards.
