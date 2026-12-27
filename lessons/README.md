# All lessons

Read the lesson texts here on GitHub, or download the videos (22 to 34
minutes each, 20 to 40 MB). To run the figures and check your code,
[install the course](../docs/getting-started.md).

- **Work** is the time for the whole lesson: code, derivations and practice.
- The modules build on each other. Start with Module 1.
- The videos have subtitles in the apps. For another player, get the `.vtt`
  files from the [video release](https://github.com/0h3xn4/adcs-gnc-self-study/releases/tag/videos).

**Modules:** [1](#module-1-attitude-representations-and-kinematics) ·
[2](#module-2-rigid-body-dynamics-and-numerics) ·
[3](#module-3-orbital-mechanics-i-the-two-body-problem) ·
[4](#module-4-orbital-mechanics-ii-perturbations-and-propagation) ·
[5](#module-5-estimation-i-least-squares-and-the-kalman-filter) ·
[6](#module-6-estimation-ii-ekf-mekf-and-ukf-for-navigation) ·
[7](#module-7-control) ·
[8](#module-8-flight-dynamics-manoeuvres-lambert-orbit-determination) ·
[9](#module-9-guidance-ascent-and-powered-descent) ·
[10](#module-10-6-dof-integration-flight-code-in-c-and-vv)

## Module 1: Attitude representations and kinematics

| Lesson | Work | Video |
| --- | --- | --- |
| [1. Frames and direction cosine matrices](m01/L1_frames_and_dcms.md) | 60–90 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m01-L1.mp4) |
| [2. Euler angles and gimbal lock](m01/L2_euler_angles.md) | 60–90 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m01-L2.mp4) |
| [3. Quaternions](m01/L3_quaternions.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m01-L3.mp4) |
| [4. Attitude kinematics and integration](m01/L4_kinematics.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m01-L4.mp4) |

After the lessons: the [project](../projects/m01_attitude_toolkit.md) and the exam (`gnclab exam m01`).

## Module 2: Rigid-body dynamics and numerics

| Lesson | Work | Video |
| --- | --- | --- |
| [1. Inertia: composite bodies and principal axes](m02/L1_inertia.md) | 60–90 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m02-L1.mp4) |
| [2. Euler's equations and spin stability](m02/L2_euler_equations.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m02-L2.mp4) |
| [3. Axisymmetric torque-free motion](m02/L3_axisymmetric.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m02-L3.mp4) |
| [4. Numerics and the gravity-gradient torque](m02/L4_numerics.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m02-L4.mp4) |

After the lessons: the [project](../projects/m02_tumbling_simulator.md) and the exam (`gnclab exam m02`).

## Module 3: Orbital mechanics I: the two-body problem

| Lesson | Work | Video |
| --- | --- | --- |
| [1. The two-body problem](m03/L1_two_body.md) | 60–90 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m03-L1.mp4) |
| [2. Classical orbital elements](m03/L2_orbital_elements.md) | 90–150 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m03-L2.mp4) |
| [3. Kepler's equation and propagation](m03/L3_kepler_propagation.md) | 120–180 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m03-L3.mp4) |
| [4. Frames and time](m03/L4_frames_and_time.md) | 90–150 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m03-L4.mp4) |

After the lessons: the [project](../projects/m03_two_body_propagator.md), the exam (`gnclab exam m03`)
and, if you build the drone, the [lab](../labs/m03_imu_bringup.md).

## Module 4: Orbital mechanics II: perturbations and propagation

| Lesson | Work | Video |
| --- | --- | --- |
| [1. Cowell's method and the J2 acceleration](m04/L1_cowell_and_j2.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m04-L1.mp4) |
| [2. Secular J2 effects and Sun-synchronous orbits](m04/L2_secular_j2.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m04-L2.mp4) |
| [3. Atmospheric drag and orbit lifetime](m04/L3_drag.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m04-L3.mp4) |
| [4. TLEs, SGP4 and ground tracks](m04/L4_tle_sgp4.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m04-L4.mp4) |

After the lessons: the [project](../projects/m04_perturbed_propagator.md), the exam (`gnclab exam m04`)
and, if you build the drone, the [lab](../labs/m04_imu_logging_allan.md).

## Module 5: Estimation I: least squares and the Kalman filter

| Lesson | Work | Video |
| --- | --- | --- |
| [1. Random vectors and least squares](m05/L1_least_squares.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m05-L1.mp4) |
| [2. Recursive least squares and the Kalman filter](m05/L2_kalman_filter.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m05-L2.mp4) |
| [3. From continuous to discrete models](m05/L3_discretization.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m05-L3.mp4) |
| [4. Tuning, consistency and smoothing](m05/L4_consistency.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m05-L4.mp4) |

After the lessons: the [project](../projects/m05_tracking_filter.md), the exam (`gnclab exam m05`)
and, if you build the drone, the [lab](../labs/m05_gyro_noise_model.md).

## Module 6: Estimation II: EKF, MEKF and UKF for navigation

| Lesson | Work | Video |
| --- | --- | --- |
| [1. Extended Kalman filter](m06/L1_ekf.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m06-L1.mp4) |
| [2. Sensor models and Allan variance](m06/L2_sensor_models.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m06-L2.mp4) |
| [3. Static attitude determination](m06/L3_wahba.md) | 2 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m06-L3.mp4) |
| [4. Multiplicative EKF for attitude](m06/L4_mekf.md) | 3–4 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m06-L4.mp4) |
| [5. Unscented Kalman filter](m06/L5_ukf.md) | 2 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m06-L5.mp4) |

After the lessons: the [project](../projects/m06_attitude_estimator.md), the exam (`gnclab exam m06`)
and, if you build the drone, the [lab](../labs/m06_mekf_on_drone.md).

## Module 7: Control

| Lesson | Work | Video |
| --- | --- | --- |
| [1. Linear systems](m07/L1_linear_systems.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m07-L1.mp4) |
| [2. PID and loop shaping](m07/L2_pid_loop_shaping.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m07-L2.mp4) |
| [3. State feedback](m07/L3_state_feedback.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m07-L3.mp4) |
| [4. Attitude control](m07/L4_attitude_control.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m07-L4.mp4) |
| [5. Cascaded loops and allocation](m07/L5_cascade_allocation.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m07-L5.mp4) |

After the lessons: the [project](../projects/m07_cascaded_attitude_controller.md), the exam (`gnclab exam m07`)
and, if you build the drone, the [lab](../labs/m07_attitude_test_stand.md).

## Module 8: Flight dynamics: manoeuvres, Lambert, orbit determination

| Lesson | Work | Video |
| --- | --- | --- |
| [1. Impulsive manoeuvres and delta-v budgets](m08/L1_impulsive_manoeuvres.md) | 90–120 min | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m08-L1.mp4) |
| [2. Universal variables and Lambert's problem](m08/L2_lambert.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m08-L2.mp4) |
| [3. Initial orbit determination](m08/L3_initial_od.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m08-L3.mp4) |
| [4. Batch least-squares orbit determination](m08/L4_batch_od.md) | 3–4 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m08-L4.mp4) |
| [5. Relative motion and Monte Carlo](m08/L5_relative_motion_mc.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m08-L5.mp4) |

After the lessons: the [project](../projects/m08_rendezvous_and_od.md) and the exam (`gnclab exam m08`).

## Module 9: Guidance: ascent and powered descent

| Lesson | Work | Video |
| --- | --- | --- |
| [1. Ascent guidance: gravity turn and linear tangent steering](m09/L1_ascent_guidance.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m09-L1.mp4) |
| [2. Powered descent: polynomial (E-guidance) laws](m09/L2_polynomial_descent.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m09-L2.mp4) |
| [3. Convex powered-descent guidance](m09/L3_convex_descent.md) | 3–4 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m09-L3.mp4) |

After the lessons: the [project](../projects/m09_lander_trade_study.md), the exam (`gnclab exam m09`)
and, if you build the drone, the [lab](../labs/m09_guided_landing.md).

## Module 10: 6-DOF integration, flight code in C, and V&V

| Lesson | Work | Video |
| --- | --- | --- |
| [1. The 6-DOF quadrotor model](m10/L1_sixdof_model.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m10-L1.mp4) |
| [2. Closed-loop software-in-the-loop](m10/L2_closed_loop_sil.md) | 3–4 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m10-L2.mp4) |
| [3. Flight code in C](m10/L3_flight_code_c.md) | 3–4 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m10-L3.mp4) |
| [4. Verification and validation](m10/L4_verification_validation.md) | 2–3 h | [video](https://github.com/0h3xn4/adcs-gnc-self-study/releases/download/videos/m10-L4.mp4) |

After the lessons: the [project](../projects/m10_sil_verification_campaign.md), the exam (`gnclab exam m10`)
and, if you build the drone, the [lab](../labs/m10_autonomous_hover.md).
