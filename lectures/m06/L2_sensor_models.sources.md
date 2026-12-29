# m06.L2 Sensor models and Allan variance: claims table (v8)

Lecture: `L2_sensor_models.py`, script: `L2_sensor_models.script.md` (75 passages, 48 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014. Printed page numbers.
**NFBP** = J. R. Carpenter and C. N. D'Souza, *Navigation Filter Best Practices*, NASA/TP-2018-219822, 2018. Printed page numbers.
**Wheeler et al. 2022** = J. M. Wheeler, J. N. Chamoun, V. Dangui and M. J. F. Digonnet, "Analytic Method for Estimating Aircraft Fix Displacement from Gyroscope's Allan-Deviation Parameters", arXiv:2202.09360, 2022. Pages of the PDF.
**Malkin 2016** = Z. Malkin, "Application of the Allan Variance to Time Series Analysis in Astrometry and Geodesy: A Review", arXiv:1607.04712, 2016. Pages of the PDF.
**Solà 2017** = J. Solà, "Quaternion kinematics for the error-state Kalman filter", arXiv:1711.02508, 2017. Pages of the PDF.
**De Silva and Mann 2016** = O. De Silva and G. K. I. Mann, "The Right Invariant Nonlinear Complementary Filter for Low Cost Attitude and Heading Estimation of Platforms", arXiv:1611.10346, 2016. Pages of the PDF.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| role.1 | Measurement as a function of the state plus an error. | NFBP §1.1.2, p. 2, Eq. (1.7) |
| role.4 | Gyro information as part of the dynamic model (dynamic model replacement) instead of a measurement update. | M&C §6.2.1.4, pp. 245–246 |
| role.6 | Repeats role.4. | M&C §6.2.1.4, pp. 245–246 |
| gyro.1 | Spinning-mass gyros, optical gyros (Sagnac effect), Coriolis vibratory gyros; MEMS gyros are Coriolis vibratory gyros. | M&C §4.7, pp. 141–143 |
| gyro.2 | Ring laser gyros 0.001 deg/h, fibre optic gyros typically about 0.1 deg/h; MEMS gyros with low cost, mass and power, but low performance. | M&C §4.7, pp. 141–143 |
| gyro.3 | Measured rate = true rate + bias + white noise. | M&C §4.7.1, p. 143, Eq. (4.31a) |
| gyro.4 | The derivative of the bias is white noise; both processes independent, covariances σ²δ(t−s)I. | M&C §4.7.1, pp. 143–144, Eqs. (4.31b), (4.32) |
| gyro.5 | Model with the matrix S of scale factors and misalignments. Numbers computed. | M&C §4.7.1, p. 144, Eq. (4.34) |
| gyro.6 | Rotation rate of the Earth 7.292115·10⁻⁵ rad/s. Numbers computed. | M&C §4.6, p. 139 |
| gyro.7 | Flicker noise as a noise type between white noise and random walk; the drift is a bounded random walk; sources of drift from temperature. | Malkin 2016, §2, p. 5, Eq. (7); Wheeler et al. 2022, §II, pp. 2–3 |
| gyro.8 | Repeats gyro.3 to gyro.5. | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.34) |
| dens.1 | The spectral density isn't a covariance; white noise is described with the delta function. | NFBP §1.1.1, p. 2, Eq. (1.5) |
| dens.2 | The variance of the accumulated angle grows with t. | Wheeler et al. 2022, §III.A, p. 4, Eq. (7) |
| dens.3 | Units rad/s^(1/2) of σ_v. | M&C Example 6.2, p. 261 |
| dens.4 | N in (deg/h)/√Hz and in deg/√h. Conversion computed. | Wheeler et al. 2022, §II, pp. 2–4 |
| dens.6 | Units rad/s^(3/2) of σ_u. | M&C Example 6.2, p. 261 |
| dens.8 | Repeats dens.2, dens.5 and dens.6. | Wheeler et al. 2022, §III.A, p. 4, Eq. (7) |
| disc.1 | Division by the sampling interval and integration. | M&C §4.7.1, p. 144, Eq. (4.35) |
| disc.2 | Pointer to the derivation. The two laws aren't given. | M&C §4.7.1, pp. 144–147 |
| disc.5 | Average of the two bias values and additional term of σ_u in the variance. The size is computed. | M&C §4.7.1, pp. 145–147, Eq. (4.54) |
| disc.8 | Repeats disc.1 and disc.2. | M&C §4.7.1, pp. 144–147 |
| allan.1 | Introduced for frequency standards; statistical tool for the noise of time series. | Malkin 2016, abstract and §1, p. 1 |
| allan.2 | Definition with the averages of adjacent intervals. | Malkin 2016, §2, p. 5, Eq. (6); Wheeler et al. 2022, §II, p. 3, Eq. (4) |
| allan.4 | The average runs over every start time. Counts computed. | Wheeler et al. 2022, §II, p. 3, Eq. (4) |
| allan.5 | Slope −1/2 at short times, minimum, slope +1/2. The values of the example are computed. | Wheeler et al. 2022, §II, p. 4 |
| allan.6 | The value at 1 s gives N; the height of the rising line is given by K. The reading point of K is a derivation of the lesson. | Wheeler et al. 2022, §II, p. 4 |
| allan.7 | Slope 0 for flicker noise; the Allan deviation of a bounded drift falls again; the minimum isn't sufficient as a measure of the drift. | Malkin 2016, §2, p. 5, Eq. (7) and Fig. 4; Wheeler et al. 2022, §II, p. 4 |
| allan.10 | Repeats allan.2, allan.5 and allan.6. | Wheeler et al. 2022, §II, pp. 3–4 |
| vect.1 | A unit vector gives two of the three attitude parameters. | M&C §5.1, p. 184 |
| vect.2 | Accelerometer: R^T(a − g) + bias + noise. | Solà 2017, §5.3.1, p. 55, Eq. (231) |
| vect.4 | Accelerations of the platform are absorbed in the measurement noise. Numbers computed. | De Silva and Mann 2016, §2.1, p. 3 |
| vect.5 | Sum of the ambient field and local fields; the need for a known field limits the use for attitude to low orbits. | M&C §4.5, pp. 135–136 |
| vect.6 | Local fields, also from torquers; field of a dipole falls with 1/r³. Numbers computed. | M&C §4.5, p. 136; M&C §11.1.1, pp. 404–405, Eq. (11.5) |
| vect.7 | The magnitudes give an attitude-independent observation; bias, scale factors, non-orthogonality. | M&C §6.4, pp. 269–270 |
| vect.8 | Repeats vect.1, vect.5 and vect.6. | M&C §5.1, p. 184; M&C §4.5, p. 136 |
| opt.1 | Current proportional to n·s, zero for a cell that faces away; six cells give the vector. | M&C §4.3, pp. 133–134, Eqs. (4.18)–(4.22) |
| opt.2 | Least sensitive near normal incidence; albedo and glint up to 20°; fine sensors 1° to better than 1 arcmin. Numbers computed. | M&C §4.3, pp. 133–134 |
| opt.3 | Digital camera, defocused image, centroid 0.1 pixel, catalogue, attitude. | M&C §4.2.1–§4.2.2, pp. 125–127 |
| opt.4 | Formulas for the accuracy across and about the boresight. Numbers computed with own values. | M&C §4.2.3, p. 128, Eqs. (4.6), (4.8) |
| opt.5 | δq on the left: error in the body frame, on the right: in the reference frame. | M&C §6.2.1, p. 242, Eq. (6.21); M&C §6.1.3, p. 239 |
| opt.7 | Aberration about 20 arcsec from the motion of the Earth, about 5 arcsec from the orbit; correction. Both numbers computed. | M&C §4.2.5, pp. 130–133 |
| opt.9 | Repeats opt.4, opt.5 and opt.7. | M&C §4.2.3, p. 128; M&C §6.2.1, p. 242, Eq. (6.21) |
| bud.6 | Tuning of the process noise until the performance is acceptable. | M&C §12.3.7.4, p. 469 |
| bud.7 | Covariance analysis of a filter with gyro and star tracker; repeated calibration during the mission (magnetometer). | M&C §6.3–§6.4, pp. 262–270 |
| recap.1 | Repeats gyro.3, gyro.4 and disc.4. | M&C §4.7.1, pp. 143–147, Eqs. (4.31)–(4.54) |
| recap.2 | Repeats allan.5. | Wheeler et al. 2022, §II, pp. 3–4 |
| recap.3 | Repeats vect.1 and opt.4. | M&C §5.1, p. 184; M&C §4.2.3, p. 128 |
| recap.4 | Content of the next lecture. | M&C §5.1–§5.2, pp. 184–187 |

## Computed numbers

- Gyros of the example (free choice): micromechanical 0.15 °/√h = 9 (°/h)/√Hz, residual bias 0.3 °/h; fibre optic 0.01 °/√h = 0.6 (°/h)/√Hz, residual bias 0.02 °/h; initial error 0.003°, limit 0.02°, failure 10 minutes. The densities of the bias noise are only in the program, because they would show the reading point of the Allan plot.
- After 10 minutes: micromechanical 0.061°, 0.050°, 0.039°, total 0.088° (limit after 1.0 min); fibre optic 0.0041°, 0.0033°, 0.0008°, total 0.0061° (limit after 47 min). 20,000 simulated failures agree within 1 %.
- Filter with only the angle random walk: predicted 0.061°, NEES 2.1.
- Angle error after 10 minutes with a fixed scatter per sample at 1, 10, 100 Hz: 0.19°, 0.06°, 0.02°; correct scaling: 0.06°.
- Additional term of the exact discrete model at 10 Hz: 2.9·10⁻⁹ of the variance.
- 16 bit, ± 250 °/s: step 27 °/h, rounding error 7.9 °/h.
- Allan deviation of the micromechanical gyro: 9.0 °/h at 1 s, minimum 0.42 °/h at about 15 minutes. Scatter of 200 recordings of 10 h: 0.3 % at 1 s, 10 % at 1000 s, 24 % at 1 h.
- Overlap: 10 h at 10 Hz, 1000 s: 35 or 340,001 differences.
- Accelerometer: 2 m/s² horizontal: 11.5°, magnitude + 2.1 %. Magnetometer: 1 µT in 40 µT: 1.4°. Torquer 10 A m²: 16 µT at 0.5 m, 2 µT at 1 m on the axis.
- Photocell: current error of 1 % of the maximum current: 3.3° at 10°, 0.66° at 60°.
- Star tracker 12°, 2048 pixels, 0.1 pixel, 9 stars: 0.70″ and 8.2″. Two units at right angles: 0.70″, 0.70″, 0.50″.
- Aberration: 20.5″ (29.78 km/s), 5.2″ (550 km orbit, 7.59 km/s). M&C write "less than 5 arcsec" for the second value; the exact number is slightly larger, so the lecture says "about five".
- Earth-pointing satellite at 550 km: 0.0627 °/s, 0.1 s: 22.6″.

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L2_sensor_models.verification.md`.
