# Validation: all results

<!-- Made by `python -m validation.report` from validation/results.json. Do not edit by hand. -->

This is the full list behind the [validation report](validation.md). It was
made on 2027-01-01 with version 0.40.0 of the course or a later state of its code.
**376 of 376 checks agree**, with 11,507 single comparisons.

- **How**: *computed* means that an established program computes the same
  quantity. *Simulated* means that an established simulator flies the case and
  the quantity is measured in the result. *Published values* come from an
  agency, a standard or the authors of a method. *Second program* means that no
  established tool exists, so the quantity was programmed a second time.
  *Self-check* means that numbers of the course fit each other; this is no
  independent evidence.
- **Allowed difference**: relative, if nothing else is written. *The problem's
  own* is the error that the course accepts in your answer. *Per value* is set
  for each number, mostly by the decimals that the course shows.
- **Used**: the largest difference that was found, in percent of the allowed
  one. 100 % would be the limit.

The names of the tools are explained in the
[report](validation.md#the-tools-and-their-versions).

## Constants and tables

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Earth constants, standard gravity | Orekit, Astropy, PROJ | computed | 9 | per value | 0 % |
| J2 of the Earth | Orekit (EGM96 and WGS 84 values) | computed | 2 | 1e-06 | under 1 % |
| Mean motion of the Sun | NASA SPICE (tropical year), ERFA | computed | 2 | 1e-06 | 2 % |
| Earth rotation rate | ERFA (Earth rotation angle, IAU 2000) | computed | 1 | 1e-07 | 20 % |
| Gravity of the Moon and Mars | Orekit (JPL planetary constants) | published values | 3 | 0.003 | 87 % |
| Atmosphere table: the bands join | the table itself | self-check | 18 | 0.02 | under 1 % |
| Atmosphere table, 100 to 1000 km | ussa1976 (U.S. Standard Atmosphere 1976) | published values | 19 | 0.45 | 62 % |
| SGP4 engine of the course | Vallado's published test output (tcppver.out) | published values | 666 | per value | under 1 % |
| SGP4 engine of the course | Orekit (its own SGP4) | simulated | 8 | 1e-05 absolute | under 1 % |

## Teaching content

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Optimal ascent follows the linear tangent law | CasADi and IPOPT (direct optimisation) | simulated | 12 | 0.002 | under 1 % |
| Worked examples: every number of every step | Basilisk | computed | 241 | per value | 54 % |

## Lessons

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| m02.L4: Gravity gradient at low altitude | Orekit | computed | 1 | per value | 50 % |
| m03.L1: Circular speed of a low orbit | Orekit | computed | 1 | per value | 63 % |
| m03.L4: Time scales, sidereal time, precession, nutation, polar motion, latitudes | ERFA (IAU SOFA), NASA SPICE | computed | 9 | per value | 92 % |
| m04.L1: Size of the perturbations | Orekit, Astropy | computed | 7 | per value | 92 % |
| m04.L2: ISS node, Sun-synchronous and critical inclination, frozen orbit | Orekit DSST, NASA SPICE | computed | 5 | per value | 84 % |
| m04.L3: Rotation of the atmosphere, density range | Orekit | computed | 5 | per value | 79 % |
| m04.L4: TLE conventions: UT1, TEME and J2000 | ERFA (IAU SOFA) | computed | 2 | per value | 62 % |
| m05.L4: Limits for the average NEES | R (chi-square distribution) | computed | 1 | per value | 54 % |
| m07.L2: Margins from the sensitivity peak; phase of the integral term | python-control | computed | 3 | per value | 58 % |
| m08.L1: Hohmann, bi-elliptic and plane change numbers | Orekit | computed | 5 | per value | 78 % |
| m08.L5: Frame rotation in relative motion; rule of three | Orekit, R | computed | 2 | per value | 71 % |
| m09.L1: Gravity of the Moon and centrifugal term | Orekit (JPL constant of the Moon) | computed | 2 | per value | 62 % |
| m10.L3: Number formats | NumPy (IEEE 754) | computed | 3 | per value | 79 % |
| m10.L4: Runs needed without and with one failure | R (binom.test) | computed | 2 | per value | 0 % |

## Lectures

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| m03.L1: Periods, escape speed | Orekit, NASA SPICE | computed | 2 | per value | 83 % |
| m04.L2: Node rates, Sun-synchronous inclinations | Orekit DSST, NASA SPICE | computed | 2 | per value | 57 % |
| m08.L1: Burn at the apogee of a transfer orbit with inclination 6° | Orekit | computed | 1 | per value | 43 % |

## Figures and explorers

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Axis and angle explorer | Basilisk | computed | 33 | per value | 82 % |
| Euler angle explorer (3-2-1) | Basilisk | computed | 30 | per value | 83 % |
| Euler rates near 90 deg pitch | Basilisk | computed | 1 | 0.0001 | under 1 % |
| Quaternion over two turns | Basilisk | computed | 4 | 1e-06 | under 1 % |
| Inertia of a satellite with a panel | MuJoCo | computed | 88 | per value | 76 % |
| Polhodes on the momentum sphere | Basilisk spacecraft simulation | simulated | 18 | 1e-06 | under 1 % |
| Spin about each principal axis | Basilisk spacecraft simulation | simulated | 9 | 1e-06 | 30 % |
| Cones of a spinning symmetric body | Basilisk spacecraft simulation | simulated | 4 | 1e-06 | under 1 % |
| Conic from a start state | NASA SPICE | computed | 67 | per value | 80 % |
| Classical elements in 3-D | Orekit | computed | 85 | 1e-06 | under 1 % |
| Kepler's equation | Orekit | computed | 8 | per value | under 1 % |
| One orbit in two frames | NASA SPICE | computed | 9 | per value | 33 % |
| Osculating elements with J2 | Orekit (numerical orbit) | simulated | 36 | per value | under 1 % |
| Energy with and without the J2 term | Orekit (numerical orbit) | simulated | 2 | 1e-06 | under 1 % |
| Sun-synchronous inclination | Orekit (DSST), SPICE (tropical year) | computed | 20 | per value | 65 % |
| ISS ground track | Orekit (TLE propagator), ERFA (sidereal time) | computed | 4 | 1e-06 | under 1 % |
| Gaussian samples and ellipses | FilterPy, R (pchisq) | computed | 104 | per value | 30 % |
| Normal equations against QR | mpmath (60 digits) | computed | 6 | 0.0001 | under 1 % |
| Kalman filter against batch least squares | FilterPy, statsmodels | computed | 45 | 1e-06 | under 1 % |
| Process noise over a step | FilterPy | computed | 4 | 1e-06 | under 1 % |
| Filter consistency (NEES and NIS) | FilterPy, R (qchisq) | computed | 112 | per value | under 1 % |
| Filter and smoother errors | FilterPy (RTS smoother) | computed | 4 | 1e-06 | under 1 % |
| Polar measurement in x and y | CasADi, QUADPACK | computed | 44 | per value | 27 % |
| Attitude error of two vectors | SciPy (covariance of align_vectors) | computed | 7 | 0.06 | 44 % |
| NEES plot with its band | R (qchisq) | computed | 2 | 1e-06 | under 1 % |
| Errors with 3-sigma bounds | NumPy (direct) | second program | 6 | 1e-06 | 0 % |
| Second-order step response | python-control | computed | 30 | per value | under 1 % |
| Bode and Nyquist plots with margins | mpmath (roots of the loop equations) | computed | 4 | per value | 42 % |
| Integrator windup | SUNDIALS (CVODE) | simulated | 4 | 1e-06 | 22 % |
| Unwinding of the quaternion law | SUNDIALS, Basilisk (kinematics) | simulated | 2 | 1e-06 | under 1 % |
| Cascade for several bandwidth ratios | SciPy signal, mpmath | computed | 6 | per value | 64 % |
| Hohmann and bi-elliptic transfers | Orekit | computed | 16 | 1e-06 | under 1 % |
| Passes over a ground station | NASA SPICE | simulated | 42 | per value | 28 % |
| Relative motion explorer | NASA SPICE (two orbits) | simulated | 39 | 1e-05 | under 1 % |
| Gravity turns | SUNDIALS (CVODE) | simulated | 10 | 1e-05 | under 1 % |
| Minimum-energy landing | CVXPY (Clarabel) | computed | 22 | per value | 5 % |
| Hover without feedback | MuJoCo | computed | 2 | 1e-06 | under 1 % |
| Filter frequency response | python-control | computed | 3 | 1e-06 | under 1 % |
| Scatter of the pass fraction | R (dbinom) | computed | 3 | 1e-06 | under 1 % |

## Graders

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Attitude references: quaternion, rotation vector, Euler angles | Basilisk RigidBodyKinematics, NASA SPICE | computed | 160 | 1e-06 | under 1 % |
| Rigid-body references: angular acceleration, kinematics, long motion | MuJoCo, Basilisk RigidBodyKinematics, SUNDIALS CVODE | computed | 18 | 1e-08 | 14 % |
| Orbit references: elements, propagation, perifocal frame | Orekit, NASA SPICE | computed | 100 | per value | under 1 % |
| Perturbation references: J2 field, drag, one day of motion | Orekit | computed | 49 | per value | under 1 % |
| Navigation references: attitude matrix, composition, error | Basilisk RigidBodyKinematics | computed | 120 | 1e-06 | under 1 % |
| Flight-dynamics references: propagation and elements | NASA SPICE | computed | 15 | per value | under 1 % |
| Drone references: rotor forces, motion, attitude filter | MuJoCo, Basilisk RigidBodyKinematics | computed | 40 | 1e-07 | 5 % |

## Program

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Typed answers mean what they say | R | computed | 23 | 1e-14 | 2 % |
| The accepted error is exactly the announced one | Python decimal arithmetic | computed | 1602 | 1e-06 | 0 % |
| The derivation checker accepts equal forms and rejects wrong ones | SymEngine | computed | 1151 | 1e-06 | 0 % |
| Exam score: one decimal, halves up | Python decimal arithmetic | computed | 72 | 1e-06 | 0 % |
| Somebody who only guesses cannot pass the exam | R (binomial distribution) | computed | 2 | 0.08 | 1 % |
| Every part of a module can come up in the exam | SciPy (chi-square test) | computed | 31 | 1e-06 | 0 % |
| Review dates: the chance to remember stays at 85 % or more | FSRS (open spaced repetition, default memory model) | published values | 6 | 1e-06 | 0 % |
| Review dates follow the Leitner rules | Leitner system | second program | 150 | per value | 0 % |
| Drone lab: CRC and frames of the C code, with address and undefined-behaviour checks | CRC-16/CCITT-FALSE: CPython binascii, crcmod; GCC sanitizers | computed | 904 | per value | 0 % |

## Practice problems

### Practice problems: Module 1, Attitude representations and kinematics

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Elementary rotations R1, R2, R3 | NASA SPICE | computed | 40 | 1e-06 | under 1 % |
| Composing DCMs | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Principal axis and angle | Basilisk | computed | 40 | the problem's own | 2 % |
| 3-2-1 Euler angles | NASA SPICE | computed | 40 | the problem's own | 12 % |
| Euler angle singularities | Basilisk | computed | 12 | 1e-06 | 0 % |
| Quaternion from axis and angle | Basilisk | computed | 20 | 1e-06 | 0 % |
| Quaternion product convention | Basilisk | computed | 20 | 1e-06 | under 1 % |
| Attitude error quaternion | Basilisk | computed | 20 | 0.0001 | under 1 % |
| Attitude error quaternion | Basilisk | computed | 20 | the problem's own | 12 % |
| Quaternion kinematics | Basilisk | computed | 20 | the problem's own | 7 % |
| Quaternion kinematics | Basilisk spacecraft simulation | simulated | 6 | 1e-07 | under 1 % |
| Numerical integration order | Basilisk integrators (Euler, RK4) | simulated | 10 | 0.25 | 1 % |

### Practice problems: Module 2, Rigid-body dynamics and numerics

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Parallel-axis theorem and composite bodies | MuJoCo | computed | 40 | 1e-06 | under 1 % |
| Inertia in a rotated frame | MuJoCo | computed | 20 | 1e-06 | under 1 % |
| Principal moments and valid inertias | MuJoCo | computed | 28 | 1e-06 | under 1 % |
| Euler's equations with wheels | Basilisk spacecraft simulation | simulated | 20 | 1e-05 | 2 % |
| Energy, momentum and the polhode | Basilisk spacecraft simulation | simulated | 30 | 1e-06 | under 1 % |
| Spin stability and the major-axis rule | Basilisk spacecraft simulation | simulated | 8 | 1e-06 | 0 % |
| Spin stability and the major-axis rule | Basilisk simulation with damped slosh masses | simulated | 5 | 1e-06 | 0 % |
| Spin stability and the major-axis rule | Basilisk spacecraft simulation | simulated | 8 | 1e-05 | under 1 % |
| Body nutation rate (axisymmetric) | Basilisk spacecraft simulation | simulated | 16 | 1e-06 | under 1 % |
| Inertial precession and nutation angle | Basilisk spacecraft simulation | simulated | 8 | 1e-06 | under 1 % |
| Inertial precession and nutation angle | Basilisk spacecraft simulation | simulated | 8 | 1e-05 | under 1 % |
| Gyroscopic stiffness | Basilisk spacecraft simulation | simulated | 8 | 1e-05 | 7 % |
| Step-size selection and error estimates | Basilisk integrators (Euler, RK4) | simulated | 10 | 0.1 | 3 % |
| Step-size selection and error estimates | numdifftools (Richardson extrapolation) | computed | 20 | 1e-06 | under 1 % |
| Gravity-gradient torque | Basilisk GravityGradientEffector | computed | 12 | the problem's own | 13 % |
| Gravity-gradient torque | Basilisk GravityGradientEffector | computed | 12 | 1e-06 | under 1 % |

### Practice problems: Module 3, Orbital mechanics I: the two-body problem

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Energy, vis-viva and escape | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Energy, vis-viva and escape | Orekit | computed | 20 | 1e-06 | under 1 % |
| Energy, vis-viva and escape | NASA SPICE | computed | 20 | 0.0001 | 8 % |
| Kepler's third law | Orekit | computed | 40 | 1e-06 | under 1 % |
| Conic geometry | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Conic geometry | Orekit | computed | 20 | 1e-06 | under 1 % |
| Inclination and node from h | NASA SPICE | computed | 40 | 1e-06 | under 1 % |
| Element quadrant checks | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Element quadrant checks | NASA SPICE | computed | 20 | the problem's own | under 1 % |
| Circular and equatorial orbits | NASA SPICE | computed | 40 | the problem's own | under 1 % |
| Kepler's equation | Orekit | computed | 40 | 1e-06 | under 1 % |
| Kepler's equation | SciPy (optimize.newton, one iteration) | computed | 20 | 1e-06 | 0 % |
| True and eccentric anomaly | Orekit | computed | 40 | 1e-06 | under 1 % |
| Time of flight on an ellipse | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Lagrange f and g coefficients | NASA SPICE | computed | 40 | 1e-06 | under 1 % |
| Julian date and J2000 | ERFA (IAU SOFA) | computed | 20 | 1e-08 absolute | 0 % |
| Julian date and J2000 | Astropy | computed | 20 | 1e-12 absolute | under 1 % |
| Sidereal time and ECI to ECEF | ERFA (IAU SOFA) | computed | 20 | 1e-06 absolute | under 1 % |
| Sidereal time and ECI to ECEF | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Geodetic coordinates on WGS-84 | PROJ | computed | 20 | 1e-09 | under 1 % |
| RIC and LVLH frames | Orekit | computed | 20 | 1e-06 | under 1 % |

### Practice problems: Module 4, Orbital mechanics II: perturbations and propagation

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Size and direction of the J2 acceleration | Orekit | computed | 40 | 1e-06 | under 1 % |
| J2 potential and conserved quantities | Orekit | computed | 20 | 1e-06 | under 1 % |
| J2 potential and conserved quantities | Orekit (one day with J2) | simulated | 8 | 1e-06 | 0 % |
| Secular J2 rates of node and perigee | Orekit (DSST mean elements) | computed | 24 | 0.0001 | under 1 % |
| Sun-synchronous orbits | Orekit (DSST mean elements), SPICE (tropical year) | computed | 6 | 1e-06 | under 1 % |
| Sun-synchronous orbits | ERFA (mean longitude of the Sun) | computed | 20 | 0.0001 | under 1 % |
| Critical inclination and frozen orbits | Orekit (DSST mean elements) | computed | 4 | 1e-06 | under 1 % |
| Critical inclination and frozen orbits | Orekit (DSST mean elements) | computed | 6 | 0.002 | under 1 % |
| Exponential atmosphere | Basilisk exponentialAtmosphere | computed | 10 | the problem's own | 0 % |
| Exponential atmosphere | Basilisk exponentialAtmosphere | computed | 5 | 1e-06 | under 1 % |
| Drag acceleration and ballistic coefficient | Orekit IsotropicDrag | computed | 20 | 1e-06 | under 1 % |
| Drag acceleration and ballistic coefficient | Orekit (rotating frame) | computed | 20 | 1e-06 | under 1 % |
| Orbit decay and lifetime | Orekit (one revolution with drag) | simulated | 6 | the problem's own | under 1 % |
| Orbit decay and lifetime | SUNDIALS (CVODE) | simulated | 10 | 0.0001 | under 1 % |
| TLE format | Orekit (TLE parser) | computed | 20 | 1e-06 | 0 % |
| TLE format | Orekit | computed | 20 | 1e-06 | under 1 % |
| TLE format | sgp4 (reference SGP4 code) | computed | 20 | 1e-06 | under 1 % |
| Ground track and visibility geometry | Orekit | computed | 40 | 1e-06 | under 1 % |
| Ground track and visibility geometry | NASA SPICE | computed | 20 | 1e-06 | under 1 % |

### Practice problems: Module 5, Estimation I: least squares and the Kalman filter

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Covariance of linear maps | uncertainties | computed | 40 | 1e-06 | under 1 % |
| Cholesky factor and Gaussian sampling | mpmath (30 digits) | computed | 20 | 1e-06 | under 1 % |
| Cholesky factor and Gaussian sampling | SciPy (Covariance.from_cholesky) | computed | 20 | 1e-06 | 0 % |
| Weighted least squares | statsmodels | computed | 40 | 1e-06 | under 1 % |
| Weighted least squares | uncertainties | computed | 20 | 1e-06 | under 1 % |
| Normal equations versus QR | mpmath (60 digits) | computed | 8 | 1e-06 | 0 % |
| Kalman measurement update | FilterPy | computed | 40 | 1e-06 | under 1 % |
| Covariance prediction | FilterPy | computed | 20 | 1e-06 | 0 % |
| Joseph form and sub-optimal gains | uncertainties | computed | 20 | 1e-06 | under 1 % |
| Kalman filter as recursive least squares | FilterPy | computed | 20 | 1e-06 | under 1 % |
| Zero-order-hold discretisation | python-control | computed | 20 | 1e-06 | under 1 % |
| Discrete process noise (Van Loan) | FilterPy | computed | 20 | 1e-06 | 0 % |
| Gauss-Markov processes | FilterPy and python-control | computed | 20 | 1e-06 | under 1 % |
| Gauss-Markov processes | python-control | computed | 20 | 1e-06 | 0 % |
| Gyro noise parameters | FilterPy and Astropy units | computed | 20 | 1e-06 | under 1 % |
| Gyro noise parameters | FilterPy | computed | 20 | 1e-06 | under 1 % |
| NEES, NIS and chi-square tests | FilterPy | computed | 20 | 1e-06 | under 1 % |
| NEES, NIS and chi-square tests | R (random chi-square draws) | simulated | 12 | 1e-06 | 0 % |
| Observability rank | python-control | computed | 20 | 1e-06 | 0 % |
| Steady-state Kalman filter | python-control and FilterPy | computed | 20 | 1e-06 | under 1 % |
| RTS smoother | FilterPy | computed | 20 | 1e-06 | under 1 % |

### Practice problems: Module 6, Estimation II: EKF, MEKF and UKF for navigation

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Range/bearing measurement Jacobian | CasADi (automatic differentiation) | computed | 40 | 1e-06 | under 1 % |
| Kalman update arithmetic and angle innovations | FilterPy | computed | 20 | 1e-06 | under 1 % |
| Kalman update arithmetic and angle innovations | Astropy (Angle.wrap_at) | computed | 20 | 1e-06 | 0 % |
| Linearisation error (polar to Cartesian) | QUADPACK (integral over the distribution) | computed | 20 | 1e-08 | under 1 % |
| Linearisation error (polar to Cartesian) | QUADPACK, CasADi | computed | 20 | 1e-08 | under 1 % |
| Discrete process noise of the CV model | FilterPy | computed | 20 | 1e-06 | 0 % |
| Gyro noise units and sqrt(dt) scaling | Astropy units | computed | 20 | 1e-06 | under 1 % |
| Gyro noise units and sqrt(dt) scaling | FilterPy | computed | 40 | 1e-06 | under 1 % |
| Reading an Allan deviation plot | allantools | computed | 40 | 0.001 | 38 % |
| Accelerometer as gravity reference | MuJoCo (accelerometer) | computed | 20 | 1e-06 | under 1 % |
| Accelerometer as gravity reference | ahrs (Tilt) | computed | 20 | 1e-06 | under 1 % |
| Wahba's problem and Davenport's K | Basilisk (attitude matrix) | computed | 20 | 1e-06 | under 1 % |
| Wahba's problem and Davenport's K | SciPy (align_vectors) and mpmath | computed | 10 | 1e-06 | under 1 % |
| Attitude accuracy from vector pairs | SciPy (align_vectors) | computed | 20 | 1e-06 | under 1 % |
| MEKF covariance propagation | FilterPy | computed | 40 | 1e-06 | under 1 % |
| MEKF measurement Jacobian and reset | Basilisk (finite differences) | computed | 20 | 1e-06 | under 1 % |
| MEKF measurement Jacobian and reset | SciPy (Rotation) | computed | 20 | 1e-06 | 0 % |
| Filter consistency: NEES and chi-square bounds | FilterPy | computed | 20 | 1e-06 | under 1 % |
| Filter consistency: NEES and chi-square bounds | R (qchisq) | computed | 10 | 1e-09 | under 1 % |
| Sigma points and weights | FilterPy | computed | 20 | 1e-06 | under 1 % |
| Unscented transform of a quadratic | FilterPy | computed | 20 | 1e-06 | under 1 % |

### Practice problems: Module 7, Control

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Linearisation about an equilibrium | CasADi (automatic differentiation) | computed | 20 | 1e-06 | 0 % |
| Linearisation about an equilibrium | MuJoCo | computed | 20 | 1e-06 | under 1 % |
| Eigenvalues and stability | mpmath (30 digits) | computed | 40 | 1e-06 | under 1 % |
| Transfer function from state space | python-control | computed | 40 | 1e-06 | under 1 % |
| Second-order step response | python-control (step response) | computed | 20 | 1e-06 | under 1 % |
| Second-order step response | python-control (step response) | computed | 40 | 1e-05 | 3 % |
| PID structure and derivative filter | python-control | computed | 40 | 1e-06 | under 1 % |
| Gain, phase and delay margins | python-control | computed | 20 | 1e-06 | under 1 % |
| Gain, phase and delay margins | mpmath (root of the characteristic equation) | computed | 20 | 1e-06 | under 1 % |
| Discretisation (ZOH, Tustin) | python-control | computed | 40 | 1e-06 | under 1 % |
| Controllability | python-control | computed | 20 | 1e-06 | 0 % |
| Pole placement and observers | python-control | computed | 40 | 1e-06 | under 1 % |
| LQR | python-control | computed | 20 | 1e-07 | 36 % |
| Separation principle | python-control | computed | 12 | 1e-06 | 38 % |
| Quaternion PD gains | python-control and Basilisk | computed | 40 | 1e-06 | under 1 % |
| Unwinding and hysteresis | Basilisk | computed | 20 | the problem's own | 2 % |
| Unwinding and hysteresis | python-control (relay with hysteresis) | computed | 20 | 1e-06 | 0 % |
| Gyroscopic term and torque saturation | MuJoCo | computed | 20 | 1e-06 | 0 % |
| Gyroscopic term and torque saturation | CVXPY (projection on the ball) | computed | 20 | 1e-06 | under 1 % |
| Cascaded rate/attitude loops | python-control | computed | 20 | 1e-06 | under 1 % |
| Quadrotor mixer | MuJoCo | computed | 40 | 1e-06 | under 1 % |
| Saturation-aware allocation | MuJoCo and CVXPY (linear program) | computed | 20 | 1e-06 | under 1 % |

### Practice problems: Module 8, Flight dynamics: manoeuvres, Lambert, orbit determination

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Rocket equation and propellant mass | Orekit | computed | 28 | 1e-06 | under 1 % |
| Hohmann transfer delta-v and time | Orekit | computed | 40 | 1e-06 | under 1 % |
| Plane changes and combined burns | Orekit | computed | 20 | 1e-06 | under 1 % |
| Plane changes and combined burns | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Lambert geometry: transfer angle and minimum energy | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Lambert geometry: transfer angle and minimum energy | lamberthub (Izzo) over all flight times | computed | 8 | 1e-06 | under 1 % |
| Departure delta-v from C3 | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Angles-only measurements and Lagrange coefficients | NASA SPICE | computed | 40 | 1e-06 | under 1 % |
| Gibbs coplanarity | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Weighted least squares and information | statsmodels | computed | 20 | 1e-06 | under 1 % |
| Measurement models and the STM | NASA SPICE | computed | 20 | 1e-06 | under 1 % |
| Measurement models and the STM | python-control | computed | 20 | 1e-06 | 0 % |
| Clohessy-Wiltshire relative motion | NASA SPICE (two orbits) | computed | 40 | 1e-06 | 2 % |
| Monte Carlo statistics and execution errors | R (exact binomial test) | computed | 12 | 1e-06 | 0 % |
| Monte Carlo statistics and execution errors | R (glm, binomial) | computed | 10 | 1e-06 | under 1 % |
| Monte Carlo statistics and execution errors | uncertainties | computed | 20 | 1e-06 | under 1 % |

### Practice problems: Module 9, Guidance: ascent and powered descent

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Gravity-turn equations | NASA SPICE | computed | 40 | 1e-06 | under 1 % |
| Linear tangent steering | CasADi | computed | 16 | 1e-06 | 2 % |
| Ascent delta-v and losses | Orekit | computed | 8 | 1e-06 | under 1 % |
| Ascent delta-v and losses | SUNDIALS (CVODE) | computed | 20 | 1e-07 | 5 % |
| Zero-effort miss and velocity | SUNDIALS (CVODE) | computed | 20 | 1e-08 | under 1 % |
| Minimum-energy (E-guidance) command | CVXPY (Clarabel) | computed | 40 | 1e-05 | 3 % |
| Delta-v and time-to-go | QUADPACK | computed | 20 | 1e-06 | under 1 % |
| Delta-v and time-to-go | MuJoCo (accelerometer) | computed | 20 | 1e-06 | 0 % |
| Lossless convexification | Astropy units | computed | 20 | 1e-06 | 0 % |
| Lossless convexification | mpmath | computed | 20 | 1e-06 | under 1 % |
| ZOH discretisation and mass | python-control | computed | 20 | 1e-06 | 0 % |
| ZOH discretisation and mass | SUNDIALS (CVODE) | computed | 20 | 1e-07 | under 1 % |
| Glide-slope constraint | NASA SPICE | computed | 20 | 1e-06 | under 1 % |

### Practice problems: Module 10, 6-DOF integration, flight code in C, and V&V

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| Quad-X mixer and rotor torques | MuJoCo | computed | 40 | 1e-06 | under 1 % |
| Hover thrust and tilt for acceleration | MuJoCo | computed | 40 | 1e-06 | under 1 % |
| Rigid-body rotational dynamics | MuJoCo | computed | 20 | 1e-06 | under 1 % |
| Cascaded loops and PD gain design | python-control | computed | 20 | 1e-06 | under 1 % |
| Cascaded loops and PD gain design | MuJoCo and python-control | computed | 20 | 1e-06 | under 1 % |
| Complementary attitude filter | python-control | computed | 20 | 1e-06 | under 1 % |
| Complementary attitude filter | Second implementation of gnc.h with Basilisk's attitude functions | simulated | 10 | the problem's own | 8 % |
| What an accelerometer measures | MuJoCo | computed | 20 | 1e-06 | under 1 % |
| Discrete rate PID with anti-windup | Second implementation of gnc.h in exact fractions | second program | 400 | 1e-06 | under 1 % |
| Flight-code numerics | C library (nextafterf) | computed | 20 | 1e-06 | 0 % |
| Flight-code numerics | mpmath | computed | 20 | 1e-06 | under 1 % |
| Zero-failure test counts | R (exact binomial test) | computed | 22 | 1e-06 | under 1 % |
| Confidence intervals for pass rates | R (prop.test, Wilson score interval) | computed | 10 | 1e-06 | under 1 % |
| Dispersion statistics | SciPy (stats.uniform) | computed | 20 | 1e-06 | under 1 % |
| Dispersion statistics | R (pnorm) | computed | 20 | 1e-06 | under 1 % |

## Derivations

### Derivations: Module 1, Attitude representations and kinematics

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| D1: Frames and direction cosine matrices | NASA SPICE | computed | 12 | 1e-06 | under 1 % |
| D2: Euler angles and gimbal lock | NASA SPICE | computed | 12 | 1e-06 | under 1 % |
| D3: Euler angles and gimbal lock | Basilisk | computed | 12 | 1e-06 | under 1 % |
| D4: Quaternions | Basilisk | computed | 12 | 1e-06 | 0 % |
| D5: Quaternions | SymEngine and Basilisk | computed | 12 | 1e-12 | 0 % |
| D6: Attitude kinematics and integration | Basilisk | computed | 12 | 1e-06 | under 1 % |

### Derivations: Module 2, Rigid-body dynamics and numerics

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| D1: Inertia: composite bodies and principal axes | MuJoCo | computed | 12 | 1e-09 | under 1 % |
| D2: Inertia: composite bodies and principal axes | mpmath | computed | 12 | 1e-12 | under 1 % |
| D3: Euler's equations and spin stability | CasADi | computed | 12 | 1e-09 | under 1 % |
| D4: Euler's equations and spin stability | Basilisk spacecraft simulation | simulated | 8 | 1e-05 | 2 % |
| D5: Axisymmetric torque-free motion | Basilisk spacecraft simulation | simulated | 6 | 1e-06 | under 1 % |
| D6: Axisymmetric torque-free motion | Basilisk spacecraft simulation | simulated | 6 | 1e-06 | under 1 % |
| D7: Numerics and the gravity-gradient torque | Basilisk GravityGradientEffector | computed | 6 | 1e-06 | under 1 % |
| D8: Numerics and the gravity-gradient torque | CasADi | computed | 12 | 1e-12 | under 1 % |

### Derivations: Module 3, Orbital mechanics I: the two-body problem

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| D1: The two-body problem | Orekit | computed | 12 | 1e-06 | under 1 % |
| D2: The two-body problem | NASA SPICE | computed | 12 | 1e-06 | under 1 % |
| D3: Classical orbital elements | Orekit | computed | 12 | 1e-06 | under 1 % |
| D4: Classical orbital elements | NASA SPICE | computed | 12 | 1e-06 | under 1 % |
| D5: Kepler's equation and propagation | Orekit | computed | 12 | 1e-06 | under 1 % |
| D6: Kepler's equation and propagation | SciPy | computed | 12 | 1e-06 | under 1 % |
| D7: Kepler's equation and propagation | NASA SPICE | computed | 12 | 1e-06 | under 1 % |
| D8: Frames and time | NASA SPICE | computed | 12 | 1e-06 | under 1 % |

### Derivations: Module 4, Orbital mechanics II: perturbations and propagation

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| D1: Cowell's method and the J2 acceleration | Orekit | computed | 12 | 1e-09 | under 1 % |
| D2: Cowell's method and the J2 acceleration | Orekit | computed | 12 | 1e-09 | under 1 % |
| D3: Secular J2 effects and Sun-synchronous orbits | Orekit | computed | 8 | 0.0001 | under 1 % |
| D4: Secular J2 effects and Sun-synchronous orbits | Orekit | computed | 5 | 0.0001 | under 1 % |
| D5: Secular J2 effects and Sun-synchronous orbits | Orekit | computed | 8 | 0.0001 | under 1 % |
| D6: Atmospheric drag and orbit lifetime | Orekit | computed | 12 | 1e-06 | under 1 % |
| D7: Atmospheric drag and orbit lifetime | SUNDIALS | simulated | 8 | 1e-06 | under 1 % |
| D8: TLEs, SGP4 and ground tracks | Orekit | computed | 12 | 1e-08 | under 1 % |

### Derivations: Module 5, Estimation I: least squares and the Kalman filter

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| D1: Random vectors and least squares | uncertainties | computed | 12 | 1e-06 | under 1 % |
| D2: Random vectors and least squares | statsmodels | computed | 12 | 1e-06 | under 1 % |
| D3: Recursive least squares and the Kalman filter | FilterPy | computed | 12 | 1e-06 | under 1 % |
| D4: Recursive least squares and the Kalman filter | uncertainties | computed | 12 | 1e-06 | under 1 % |
| D5: From continuous to discrete models | FilterPy | computed | 12 | 1e-06 | under 1 % |
| D6: From continuous to discrete models | FilterPy | computed | 12 | 1e-06 | under 1 % |
| D7: Tuning, consistency and smoothing | python-control | computed | 12 | 1e-06 | under 1 % |

### Derivations: Module 6, Estimation II: EKF, MEKF and UKF for navigation

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| D1: Extended Kalman filter | CasADi | computed | 12 | 1e-06 | 0 % |
| D2: Extended Kalman filter | FilterPy | computed | 12 | 1e-06 | under 1 % |
| D3: Sensor models and Allan variance | allantools | computed | 12 | 0.001 | 4 % |
| D4: Sensor models and Allan variance | allantools | computed | 12 | 0.001 | 76 % |
| D5: Static attitude determination | SciPy | computed | 12 | 1e-06 | under 1 % |
| D6: Multiplicative EKF for attitude | FilterPy | computed | 12 | 1e-06 | under 1 % |
| D7: Multiplicative EKF for attitude | Basilisk | computed | 12 | 1e-06 | under 1 % |
| D8: Unscented Kalman filter | FilterPy | computed | 12 | 1e-06 | under 1 % |

### Derivations: Module 7, Control

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| D1: Linear systems | MuJoCo | computed | 12 | 1e-06 | under 1 % |
| D2: Linear systems | python-control | computed | 12 | 1e-06 | under 1 % |
| D3: PID and loop shaping | python-control | computed | 12 | 1e-06 | under 1 % |
| D4: PID and loop shaping | python-control | computed | 12 | 1e-06 | 0 % |
| D5: State feedback | python-control | computed | 12 | 1e-07 | under 1 % |
| D6: Attitude control | python-control and Basilisk | computed | 12 | 1e-06 | under 1 % |
| D7: Cascaded loops and allocation | MuJoCo | computed | 12 | 1e-06 | under 1 % |
| D8: Cascaded loops and allocation | python-control | computed | 12 | 1e-06 | under 1 % |

### Derivations: Module 8, Flight dynamics: manoeuvres, Lambert, orbit determination

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| D1: Impulsive manoeuvres and delta-v budgets | Orekit | computed | 12 | 1e-06 | under 1 % |
| D2: Universal variables and Lambert's problem | lamberthub over all flight times | computed | 6 | 1e-06 | under 1 % |
| D3: Universal variables and Lambert's problem | mpmath | computed | 12 | 1e-06 | 0 % |
| D4: Initial orbit determination | NASA SPICE | computed | 12 | 1e-06 | under 1 % |
| D5: Batch least-squares orbit determination | CasADi | computed | 12 | 1e-06 | under 1 % |
| D6: Batch least-squares orbit determination | NASA SPICE | computed | 12 | 1e-06 | under 1 % |
| D7: Relative motion and Monte Carlo | NASA SPICE | computed | 12 | 1e-05 | under 1 % |
| D8: Relative motion and Monte Carlo | NASA SPICE | computed | 12 | 1e-05 | 7 % |

### Derivations: Module 9, Guidance: ascent and powered descent

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| D1: Ascent guidance: gravity turn and linear tangent steering | NASA SPICE | computed | 12 | 1e-06 | under 1 % |
| D2: Ascent guidance: gravity turn and linear tangent steering | CasADi | computed | 12 | 1e-05 | 1 % |
| D3: Powered descent: polynomial (E-guidance) laws | CVXPY | computed | 12 | 1e-05 | 4 % |
| D4: Powered descent: polynomial (E-guidance) laws | SciPy | computed | 12 | 1e-06 | under 1 % |
| D5: Convex powered-descent guidance | mpmath | computed | 12 | 1e-06 | under 1 % |
| D6: Convex powered-descent guidance | SUNDIALS | computed | 12 | 1e-06 | under 1 % |

### Derivations: Module 10, 6-DOF integration, flight code in C, and V&V

| What | Compared with | How | Cases | Allowed difference | Used |
| --- | --- | --- | --- | --- | --- |
| D1: The 6-DOF quadrotor model | MuJoCo | computed | 12 | 1e-06 | under 1 % |
| D2: The 6-DOF quadrotor model | MuJoCo | computed | 12 | 1e-06 | under 1 % |
| D3: Closed-loop software-in-the-loop | MuJoCo and python-control | computed | 12 | 1e-06 | under 1 % |
| D4: Closed-loop software-in-the-loop | Second implementation of gnc.h with Basilisk's attitude functions | simulated | 6 | 0.0001 | 5 % |
| D5: Flight code in C | mpmath | computed | 12 | 1e-06 | 0 % |
| D6: Flight code in C | python-control | computed | 12 | 1e-06 | under 1 % |
| D7: Verification and validation | R | computed | 8 | 1e-06 | under 1 % |
| D8: Verification and validation | R | computed | 8 | 1e-06 | under 1 % |
