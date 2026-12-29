# Drone labs (optional)

Your own code flies a small drone that weighs about 50 g. You write the
software that reads its sensors, works out its attitude and controls it. The
lessons and exams of the course do not need the drone, and one lab
([cFS](m10_cfs_flight_computer.md)) works with a simulated one. Only the Module 6
project uses a recording from its motion sensor.

> **Safety first.** Read the safety section of a lab before you power
> anything. The propellers stay off until a lab tells you to mount them.
>
> Drones can injure people, and lithium batteries can burn. A lab cannot
> replace your own judgement. You do the labs at your own risk, without any
> warranty. Please read the [disclaimer](../docs/disclaimer.md).

## Before you start

1. Watch [Hardware architecture](https://github.com/0h3xn4/adcs-academy/raw/main/videos/h01-L1.mp4)
   (the parts) and [Safety concept and failsafes](https://github.com/0h3xn4/adcs-academy/raw/main/videos/h01-L2.mp4).
2. Read [what to buy](../hardware/README.md). The parts cost about €375,
   plus shipping.
3. Install the course with [Python and git](../docs/getting-started.md#c-python-and-git).
   On Windows, use [WSL](../docs/setup-details.md#windows-set-up-wsl-first).

## The labs

Do each lab after the lessons of its module. They build on each other. Only
the cFS lab stands alone: it needs your C code of Module 10, and a drone only
for its last stage.

| Lab | What you do | Time | Video |
| --- | --- | --- | --- |
| [Module 3: IMU bring-up](m03_imu_bringup.md) | read the motion sensor at a fixed rate | 6–10 h | [video 3](https://github.com/0h3xn4/adcs-academy/raw/main/videos/h01-L3.mp4) |
| [Module 4: IMU logging](m04_imu_logging_allan.md) | record the sensor at rest for hours | 5–8 h | [video 4](https://github.com/0h3xn4/adcs-academy/raw/main/videos/h01-L4.mp4) |
| [Module 5: gyro noise model](m05_gyro_noise_model.md) | describe the errors of your sensor | 4–6 h | [video 5](https://github.com/0h3xn4/adcs-academy/raw/main/videos/h01-L5.mp4) |
| [Module 6: MEKF on the drone](m06_mekf_on_drone.md) | run your attitude filter on the drone | 8–12 h | [video 6](https://github.com/0h3xn4/adcs-academy/raw/main/videos/h01-L6.mp4) |
| [Module 7: attitude test stand](m07_attitude_test_stand.md) | hold the attitude on a test stand | 3–5 sessions | [video 7](https://github.com/0h3xn4/adcs-academy/raw/main/videos/h01-L7.mp4) |
| [Module 9: guided landing](m09_guided_landing.md) | hold the height and land | 3–4 sessions | [video 8](https://github.com/0h3xn4/adcs-academy/raw/main/videos/h01-L8.mp4) |
| [Module 10: NASA's flight software cFS](m10_cfs_flight_computer.md) | run your C filter as an app on real flight software. **Works without the drone** | 10–14 h | |
| [Module 10: autonomous hover](m10_autonomous_hover.md) | take off, hover and land without a pilot | 4–6 sessions | [video 9](https://github.com/0h3xn4/adcs-academy/raw/main/videos/h01-L9.mp4) |

A session is 2 to 3 hours. In Module 2 you order and assemble the parts.
Module 1 and Module 8 have no lab.
