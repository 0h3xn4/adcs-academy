# m06.L2 Sensor models and Allan variance

## open | Introduction
[open.1 | normal | -]
This lecture covers the mathematical models of the sensors for attitude determination. A filter needs an equation for every measurement and a statistical description of its error. The lecture shows how these models are built, how their parameters are measured in the laboratory, and how they decide on the selection of a sensor.
[open.2 | normal | -]
The extended Kalman filter of the last lecture assumed that the covariances of the noise are known. In a project, nobody supplies them in this form. Data sheets use different units, and some errors aren't noise at all. With wrong parameters the gain is wrong, and the calculated accuracy has no meaning.
[open.3 | normal | -]
The example is an Earth observation satellite with a star tracker and a gyro. When the Sun or the Earth enters the field of view, the star tracker fails for up to ten minutes. During this time, the attitude error must stay below zero point zero two degrees per axis, as one standard deviation. Two gyros are available, a micromechanical one and a fibre optic one.
[open.4 | normal | - | pause]
We assume white noise, its spectral density and the random walk from module five. The scatter of a single gyro sample and the Allan variance of the two noise processes are your derivations on paper, so these formulas aren't given here.
[open.5 | normal | - | pause]
The lecture has eight sections. We start with the role of the sensor models and with the model of a gyro. Then follow the noise densities, the discrete simulation and the Allan variance. Section six treats the accelerometer and the magnetometer, section seven the Sun sensor and the star tracker. The last section compares the two gyros in an error budget.
[open.6 | key | -]
After this lecture you can write the measurement model of a gyro and of a vector sensor, convert the units of data sheets, verify a sensor simulation, read an Allan deviation plot, and predict the attitude error during the failure of a star tracker.

## role | 1 · Role of the sensor models
[role.1 | normal | NFBP §1.1.2, p. 2, Eq. (1.7)]
A sensor model has two parts. The first is a deterministic function that calculates the ideal measurement from the state. It contains the geometry, for example the mounting matrix of the sensor and the reference direction. The second part describes the error, that is, the difference between the real and the ideal measurement.
[role.2 | normal | -]
Errors differ in their behaviour over time. Noise changes from sample to sample, and averaging reduces it. A bias is constant or changes slowly, so averaging doesn't help. Scale factor errors and misalignments grow with the measured quantity. A delay of the time stamp acts only while the satellite is rotating.
[role.3 | normal | -]
Each type is treated differently. Noise is described by a covariance. A bias that can be observed becomes an additional state of the filter. Scale factors and misalignments are usually calibrated, and the time stamp is corrected in the software. If a bias is described as noise, the filter becomes overconfident after many measurements.
[role.4 | normal | M&C §6.2.1.4, pp. 245–246]
The gyro has a special role. Most attitude filters don't treat its data as a measurement. They use it in the prediction, in place of a model of the rotational dynamics. The noise of the gyro therefore isn't part of the measurement covariance. It determines the process noise.
[role.5 | normal | -]
Two models exist in every project. The model in the simulation contains all known effects, including those that the filter can't estimate. The model in the filter is simpler and contains only what is observable and relevant. If both were identical, the simulation couldn't show how the filter reacts to effects that aren't modelled.
[role.6 | key | M&C §6.2.1.4, pp. 245–246]
A sensor model consists of an ideal measurement and a description of the error. Noise belongs in a covariance, an observable bias in the state, scale factors in the calibration. The gyro usually replaces the dynamic model, so its noise becomes process noise.

## gyro | 2 · Model of a rate gyro
[gyro.1 | normal | M&C §4.7, pp. 141–143]
A rate gyro measures the angular velocity relative to inertial space. Three principles are in use. Mechanical gyros use a spinning mass. Optical gyros compare light that travels around a closed path in opposite directions. Vibrating gyros measure the Coriolis force on an oscillating structure, and micromechanical gyros belong to this group.
[gyro.2 | normal | M&C §4.7, pp. 141–143]
The accuracy differs by orders of magnitude. The textbook of Markley and Crassidis gives a sensitivity of one thousandth of a degree per hour for ring laser gyros, and typically one tenth of a degree per hour for fibre optic gyros. Micromechanical gyros are cheap, light and need little power, but their performance is lower.
[gyro.3 | normal | M&C §4.7.1, p. 143, Eq. (4.31a)]
The standard model for each axis is short. The measured rate is the true rate plus the bias plus white noise. The bias is the output that remains on average when the sensor is at rest in inertial space. The noise is denoted by eta v.
[gyro.4 | normal | M&C §4.7.1, pp. 143–144, Eqs. (4.31b), (4.32)]
The bias isn't constant. Its derivative is a second white noise, eta u, so the bias performs a random walk. The model therefore has two parameters, the density sigma v of the rate noise and the density sigma u of the bias noise. The two noise processes are independent of each other, and they are independent on the three axes.
[gyro.5 | normal | M&C §4.7.1, p. 144, Eq. (4.34)]
A more complete model adds a matrix with scale factors and misalignments, multiplied by the true rate. Consider a slew of thirty degrees. A scale factor error of one part in a thousand gives an attitude error of zero point zero three degrees. A misalignment of one milliradian gives almost the same error about another axis.
[gyro.6 | normal | M&C §4.6, p. 139]
Inertial space matters in the laboratory. A gyro at rest on the ground measures the rotation of the Earth, which is fifteen degrees per hour. At a latitude of fifty degrees, a vertical axis measures eleven and a half degrees per hour. This is a large signal compared with the bias of a good sensor, and it must be subtracted.
[gyro.7 | normal | Malkin 2016, §2, p. 5, Eq. (7); Wheeler et al. 2022, §II, pp. 2–3]
The model doesn't contain everything. Many sensors also show flicker noise, which lies between white noise and random walk. The drift of a real gyro remains bounded, while a random walk grows without limit. And the bias depends on the temperature. These effects are covered by larger noise parameters or by a calibration.
[gyro.8 | key | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.34)]
Measured rate equals true rate plus bias plus white noise, and the bias is a random walk. Two densities, sigma v and sigma u, describe one axis. For large slews, scale factors and misalignments must be added.

## dens | 3 · Noise densities and angle error
[dens.1 | normal | NFBP §1.1.1, p. 2, Eq. (1.5)]
Sigma v isn't the standard deviation of the measured rate. Continuous white noise has no correlation between two different times, and its variance is infinite. The parameter is a density. A finite value results only after an operation that takes time, such as averaging or integration.
[dens.2 | normal | Wheeler et al. 2022, §III.A, p. 4, Eq. (7)]
Integration of the rate gives the angle. The variance of the angle error grows in proportion to time, and its standard deviation grows with the square root of time. The first parameter is therefore called the angle random walk. The picture shows simulated angle errors of the micromechanical gyro over ten minutes.
[dens.3 | normal | M&C Example 6.2, p. 261]
The unit follows from this law. An angle divided by the square root of a time gives degrees per root hour, or in the unit system of the filter, radians per root second. The micromechanical gyro has zero point one five degrees per root hour. After one hour, the standard deviation of the angle from this noise is zero point one five degrees.
[dens.4 | normal | Wheeler et al. 2022, §II, pp. 2–4]
Data sheets often use a second unit, degrees per hour per root hertz. Because one hour has three thousand six hundred seconds, the numerical value is larger by a factor of sixty. The micromechanical gyro has nine in this unit. The fibre optic gyro has six tenths, which is one hundredth of a degree per root hour. A comparison without conversion is wrong.
[dens.5 | normal | -]
A constant bias has a different law. Its angle error grows in proportion to time. The filter estimates the bias as long as the star tracker works, but a residual error remains. We assume a residual error of three tenths of a degree per hour for the micromechanical gyro. After ten minutes this gives zero point zero five degrees.
[dens.6 | normal | M&C Example 6.2, p. 261]
The second density, sigma u, is called the rate random walk. It moves the bias away from the last estimated value. The integral of this drift is an angle error that grows even faster than linearly. In a short failure it is hardly visible, in a long one it dominates.
[dens.7 | normal | -]
The diagram shows the three contributions for the micromechanical gyro. After one minute, the angle random walk is the largest by a factor of four. After ten minutes, the contributions are zero point zero six, zero point zero five and zero point zero four degrees. After twenty minutes, the order is reversed. The duration of the failure decides which parameter is important.
[dens.8 | key | Wheeler et al. 2022, §III.A, p. 4, Eq. (7)]
Gyro noise is given as a density. The angle error from white noise grows with the square root of time, the error from a constant bias grows linearly, and the error from the rate random walk grows faster. Convert all data sheets to one unit before you compare them.

## disc | 4 · Discrete simulation of a gyro
[disc.1 | normal | M&C §4.7.1, p. 144, Eq. (4.35)]
A digital gyro delivers one value per sampling interval. This value is approximately the mean of the rate over the interval. Many sensors deliver the integral instead, called the angle increment, and the two differ only by the factor of the interval length. The simulation must therefore produce the average of the noise.
[disc.2 | normal | M&C §4.7.1, pp. 144–147]
Two random numbers are necessary per step. The first represents the average of the white noise over the interval. The second represents the change of the bias, which is an integral of white noise. Both standard deviations depend on the sampling interval, but in a different way. Derive the two laws before you write the program.
[disc.3 | normal | -]
A frequent error is a fixed scatter per sample, for example a value read from a recording. If the program later runs at another rate, the sensor in the simulation changes. We test this with ten minutes of data. The scatter was adjusted at ten hertz. At one hertz the angle error is three times too large, at one hundred hertz it is three times too small.
[disc.4 | normal | -]
This gives the test for the simulation. The angle error after a fixed time is a physical quantity, so it mustn't depend on the sampling rate. With the correct scaling, all three rates give zero point zero six degrees. The test needs many runs. From two thousand runs, the standard deviation is known to about one point six percent.
[disc.5 | normal | M&C §4.7.1, pp. 145–147, Eq. (4.54)]
Markley and Crassidis derive the exact discrete model. It uses the average of the old and the new bias, and it adds a small term to the variance of the noise. For the micromechanical gyro at ten hertz, this term is about three billionths of the total. The simpler model is sufficient in this case.
[disc.6 | normal | -]
A complete simulation contains further effects. Quantisation rounds the output to steps. A sensor with sixteen bits and a range of plus and minus two hundred and fifty degrees per second has a step of twenty-seven degrees per hour. The rounding error has a standard deviation of eight degrees per hour. The range, the bandwidth and the delay must also be simulated.
[disc.7 | normal | -]
The random numbers need a clear structure. A fixed seed makes every run repeatable. Each axis and each sensor gets its own independent sequence. Then a change to the star tracker model doesn't change the noise of the gyro, and two versions of the filter can be compared with exactly the same data.
[disc.8 | key | M&C §4.7.1, pp. 144–147]
A digital sample is an average over the sampling interval. The scatter per sample depends on the sampling rate, but the angle error after a fixed time doesn't. Test every simulation of a gyro with at least three rates.

## allan | 5 · Allan variance
[allan.1 | normal | Malkin 2016, abstract and §1, p. 1]
The two densities are determined from a recording of the sensor at rest. The ordinary standard deviation isn't suitable, because it mixes all noise processes and increases with the length of the recording if the bias drifts. The Allan variance separates the processes by their time scale. It was originally developed for frequency standards.
[allan.2 | normal | Malkin 2016, §2, p. 5, Eq. (6); Wheeler et al. 2022, §II, p. 3, Eq. (4)]
The recording is divided into sections of length tau, and the mean of each section is calculated. The Allan variance is half of the mean squared difference between two adjacent means. Its square root is the Allan deviation. The calculation is repeated for many values of tau, from one sample to a considerable part of the recording.
[allan.3 | normal | -]
The use of differences has a practical advantage. Every constant part of the signal cancels, for example the constant bias and the rotation of the Earth. The result contains only changes of the signal. The Allan variance therefore says nothing about the size of the constant bias, which must be determined separately.
[allan.4 | normal | Wheeler et al. 2022, §II, p. 3, Eq. (4)]
The sections can start at any sample. This is the overlapping estimate. An example shows the difference. A recording of ten hours at ten hertz and a section length of one thousand seconds give thirty-five differences without overlap. With overlap there are three hundred and forty thousand. They aren't independent, but they use all of the data.
[allan.5 | normal | Wheeler et al. 2022, §II, p. 4]
The diagram shows the simulated micromechanical gyro with logarithmic axes. White noise gives a straight line with slope minus one half on the left. The rate random walk gives a line with slope plus one half on the right. The minimum lies between them, here about four tenths of a degree per hour at an averaging time of a quarter of an hour.
[allan.6 | normal | Wheeler et al. 2022, §II, p. 4]
The angle random walk is read from the falling line at an averaging time of one second. The value is nine degrees per hour, so the density is nine degrees per hour per root hertz. The rate random walk follows from the height of the rising line. The place where you read it results from your derivation.
[allan.7 | normal | Malkin 2016, §2, p. 5, Eq. (7) and Fig. 4; Wheeler et al. 2022, §II, p. 4]
Real sensors often show more. Flicker noise gives a horizontal section between the two lines. If the drift is bounded, the curve falls again at very long times. The minimum alone is a popular number, but Wheeler and colleagues show that it isn't sufficient as a measure of the drift.
[allan.8 | normal | -]
The estimate itself is uncertain. We simulated two hundred recordings of ten hours with the same sensor. At one second, the results scatter by three tenths of a percent. At one thousand seconds the scatter is ten percent, and at one hour it is almost a quarter. The recording must therefore be many times longer than the longest averaging time that you want to use.
[allan.9 | normal | -]
The measurement needs care. The sensor stands on a base without vibration, at a constant temperature, and it is recorded only after it has warmed up. A slow change of temperature looks like a rate random walk in the diagram. The raw data must be recorded without a filter, because a low-pass filter changes the left part of the curve.
[allan.10 | key | Wheeler et al. 2022, §II, pp. 3–4]
The Allan variance is half of the mean squared difference between adjacent averages. White noise falls with slope minus one half, the rate random walk rises with slope plus one half. The value at one second gives the angle random walk. The right part requires long recordings.

## vect | 6 · Accelerometer and magnetometer
[vect.1 | normal | M&C §5.1, p. 184]
The gyro measures only changes of the attitude. An absolute attitude requires directions whose components are known in a reference coordinate system. The model is the same for all these sensors. The attitude matrix transforms the reference vector into body axes. One direction fixes only two of the three degrees of freedom, because the rotation about the vector itself remains unknown.
[vect.2 | normal | Solà 2017, §5.3.1, p. 55, Eq. (231)]
An accelerometer measures the specific force. This is the acceleration minus the gravitational acceleration, in body axes. The bias and the noise are added, as for the gyro. If the vehicle stands still, only the support force remains, and the sensor shows the direction of the vertical.
[vect.3 | normal | -]
In orbit, a satellite is in free fall. Apart from small forces, such as drag and thrust, the specific force is zero, so the accelerometer gives no information about the attitude. It is useful there for measuring a manoeuvre. As an attitude sensor it is suitable for drones, aircraft and launch vehicles before lift-off.
[vect.4 | normal | De Silva and Mann 2016, §2.1, p. 3]
An acceleration of the vehicle falsifies the direction. A drone with a horizontal acceleration of two metres per second squared has an error of eleven and a half degrees. The magnitude of the measured vector increases by only two percent, so a test of the magnitude barely detects this. Low-cost filters simply treat the acceleration as noise.
[vect.5 | normal | M&C §4.5, pp. 135–136]
A magnetometer measures the magnetic field at its location. The reference vector comes from a model of the Earth's field, such as the IGRF. The sensor also measures the fields of the satellite itself, and a constant part is described as an offset. The field model limits the use for attitude determination to low orbits.
[vect.6 | normal | M&C §4.5, p. 136; M&C §11.1.1, pp. 404–405, Eq. (11.5)]
The influence of the satellite is considerable. In a field of forty microtesla, an offset of one microtesla changes the direction by up to one point four degrees. A magnetic torquer with ten ampere square metres produces sixteen microtesla along its axis at half a metre, and two at one metre. Therefore, the torquers are switched off during the measurement.
[vect.7 | normal | M&C §6.4, pp. 269–270]
Offsets are calibrated in flight, even without knowledge of the attitude. The magnitude of the field is the same in every coordinate system. The difference between the measured magnitude and the magnitude of the model depends only on the errors of the sensor. The offsets, the scale factors and the non-orthogonality can be estimated from many measurements in different directions.
[vect.8 | key | M&C §5.1, p. 184; M&C §4.5, p. 136]
Vector sensors compare a measured direction with a reference direction, and each direction gives two degrees of freedom. Accelerometers show the vertical only without acceleration and not in orbit. Magnetometers need a field model and a calibration of the offsets.

## opt | 7 · Sun sensor and star tracker
[opt.1 | normal | M&C §4.3, pp. 133–134, Eqs. (4.18)–(4.22)]
A coarse Sun sensor consists of photocells. The current of a cell is proportional to the cosine of the angle between its normal and the direction to the Sun. If the cell faces away, the current is zero. Six cells on opposite sides of three axes give all three components of the direction.
[opt.2 | normal | M&C §4.3, pp. 133–134]
A cosine is flat near zero. An error of one percent of the maximum current causes an angle error of three point three degrees at an angle of incidence of ten degrees, but only seven tenths of a degree at sixty degrees. Light reflected from the Earth can falsify the direction by up to twenty degrees. Fine Sun sensors reach one degree to better than one arcminute.
[opt.3 | normal | M&C §4.2.1–§4.2.2, pp. 125–127]
A star tracker is a digital camera with a star catalogue. The image of a star is slightly defocused and covers several pixels, so its centre can be determined to about a tenth of a pixel. The software identifies the stars and calculates the complete attitude, usually as a quaternion.
[opt.4 | normal | M&C §4.2.3, p. 128, Eqs. (4.6), (4.8)]
The accuracy follows from the optics. We assume a field of view of twelve degrees, two thousand and forty-eight pixels per side, and nine stars. Perpendicular to the boresight, the random error is seven tenths of an arcsecond. About the boresight it is eight arcseconds, almost twelve times larger, because the stars have only a short lever arm for this rotation.
[opt.5 | normal | M&C §6.2.1, p. 242, Eq. (6.21); M&C §6.1.3, p. 239]
The model describes the error as a small rotation in the axes of the sensor. The measured quaternion is the error quaternion times the true quaternion. The three standard deviations are different, and the order of the product matters. In the opposite order, the large error would lie about an axis of the reference system instead of the boresight.
[opt.6 | normal | -]
Two star trackers with perpendicular boresights solve this problem. Each one measures the weak axis of the other with high accuracy. In our example, the combined random error is at most seven tenths of an arcsecond about every axis. The two units also rarely lose their stars at the same time, if their directions are selected properly.
[opt.7 | normal | M&C §4.2.5, pp. 130–133]
Some errors are deterministic. Because of the finite speed of light, the motion of the observer shifts the apparent positions of the stars. The motion of the Earth around the Sun causes about twenty arcseconds, the motion in a low orbit about five. This aberration is calculated and corrected. It doesn't belong in the noise covariance.
[opt.8 | normal | -]
The time of the measurement is equally important. A satellite in a low orbit that always points to the Earth rotates by about zero point zero six degrees per second. An error of one tenth of a second in the time stamp gives twenty-three arcseconds. This is more than thirty times the random error of the star tracker.
[opt.9 | key | M&C §4.2.3, p. 128; M&C §6.2.1, p. 242, Eq. (6.21)]
The error of a star tracker is a small rotation in sensor axes, with a much larger part about the boresight. Aberration and time delay are systematic effects, and they can be larger than the noise. Correct them before you select a covariance.

## bud | 8 · Error budget and verification
[bud.1 | normal | -]
We return to the failure of the star tracker. Four errors contribute to the attitude error at the end, the initial error, the angle random walk, the residual bias and the rate random walk. They are independent, so their variances are added. The initial error is zero point zero zero three degrees for both gyros.
[bud.2 | normal | -]
The micromechanical gyro reaches about zero point zero nine degrees after ten minutes. This is more than four times the limit. No contribution is negligible, so an improvement of one parameter isn't sufficient. For the fibre optic gyro, the result is zero point zero zero six degrees, and three quarters of the variance come from noise and residual bias.
[bud.3 | normal | -]
The diagram shows the development over time. The micromechanical gyro exceeds the limit after one minute. The fibre optic gyro would stay below it for three quarters of an hour. The requirement therefore demands the more accurate gyro, or a second star tracker with another viewing direction that continues to supply data.
[bud.4 | normal | -]
The budget is verified with a simulation. Twenty thousand random failures with the discrete gyro model give the same standard deviations, within one percent. This agreement shows that the units and the scaling are correct. It doesn't show that the parameters are correct, because both calculations use the same values.
[bud.5 | normal | -]
An incomplete model is dangerous. If the filter knows only the angle random walk, it predicts zero point zero six degrees for the micromechanical gyro. The real error is more than forty percent larger. The average NEES of one axis is two point one instead of one. After the failure, the filter gives the new star tracker data too little weight.
[bud.6 | normal | M&C §12.3.7.4, p. 469]
In practice, the measured parameters are the starting values. The process noise is then adjusted until the performance is acceptable, usually to larger values, because the model doesn't contain all effects. Record the measured value, the selected value and the reason. Otherwise nobody can later judge whether the factor is still necessary.
[bud.7 | normal | M&C §6.3–§6.4, pp. 262–270]
The parameters are checked in flight. The differences between the predicted attitude and the star tracker measurement show whether the noise model is correct. Slews in several directions make scale factors and misalignments visible. Such calibrations are repeated during the mission, because the properties of the sensors change with time.
[bud.8 | key | -]
An error budget shows which parameter limits the accuracy for a given duration. Verify it with a Monte Carlo simulation, and verify the parameters with laboratory data and flight data. Select the covariance of the filter larger than the measured one if effects are missing in the model.

## recap | Summary
[recap.1 | normal | M&C §4.7.1, pp. 143–147, Eqs. (4.31)–(4.54)]
A gyro is described by the true rate, a bias and white noise. The bias is a random walk. The parameters are densities, so the scatter of one sample depends on the sampling rate. A simulation is correct when the angle error after a fixed time doesn't depend on this rate.
[recap.2 | normal | Wheeler et al. 2022, §II, pp. 3–4]
The Allan deviation of a long recording at rest shows the angle random walk as a falling line and the rate random walk as a rising line. The recording must be much longer than the averaging times that are evaluated. A constant bias isn't visible in it.
[recap.3 | normal | M&C §5.1, p. 184; M&C §4.2.3, p. 128]
Vector sensors supply an absolute reference. One direction gives two degrees of freedom, a star tracker gives three, with a larger error about the boresight. Offsets, aberration and delays are systematic errors. They are calibrated or corrected and not hidden in the noise.
[recap.4 | key | M&C §5.1–§5.2, pp. 184–187]
The error budget connects the sensor parameters with the requirement of the mission. In our example, it decided between two gyros. The next lecture calculates a complete attitude from several measured directions at one time, with the TRIAD method and the solution of Wahba's problem.
