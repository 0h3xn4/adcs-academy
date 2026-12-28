# h01.L9 Autonomous hover: claims table

Script: `L9_autonomous_hover.script.md` (71 passages, 52 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The learner's own estimator and controller fly the vehicle | labs, Module 10, "Goal" |
| open.2 | First flight on 19 April 2021: 3 m, 30 s hover, 39.1 s in total; data on Earth more than three hours later; autonomous | JPL news, 19 April 2021 |
| open.4 | Modules 6, 7 and 9 have to work before; SIL campaign passed | labs, Module 10, "Prerequisite" |
| open.6 | Stages 1 to 6 | labs, Module 10, "Stages" |
| tgt.1 | Flight code compiled for the flight controller, same warnings, loop rate of the SIL, props off | labs, Module 10, "Stage 1" |
| tgt.2 | Hardware timer, worst case over 60 s, below 50 % of the period | labs, Module 10, "Stage 1" |
| tgt.3 | Processor in the loop with recorded IMU samples of a Module 6 log | labs, Module 10, "Stage 1" |
| tgt.4 | Single-precision FPU | STM32F405 datasheet, DS8626, §2 |
| tgt.5 | No NaN for the edge inputs of Lesson 3 | labs, Module 10, "Stage 1" |
| tgt.7 | Summary | labs, Module 10, "Stage 1" |
| hil.1 | Normal flight firmware on the real board, simulated world | labs, Module 10, "Stage 2"; PX4 Guide, "Hardware in the Loop Simulation (HITL)" |
| hil.2 | The PC sends gyro, accelerometer, range and flow data and gets four motor commands | labs, Module 10, "Stage 2" |
| hil.6 | Step-locked protocol, slower than real time | labs, Module 10, "Stage 2" |
| hil.7 | Sequence number and checksum; round-trip latency logged; zero unexplained losses | labs, Module 10, "Stage 2" |
| hil.8 | Latency measured and added to the SIL model; same seeds; agreement within the predicted tolerance | labs, Module 10, "Stage 2" |
| hil.9 | Inject a 40° tilt and a loss of a sensor; the disarm conditions trigger | labs, Module 10, "Stage 2" |
| hil.11 | Summary | labs, Module 10, "Stage 2" |
| thr.1 | Map from motor command to thrust per motor | labs, Module 10, "Stage 3" |
| thr.2 | Frame clamped to the thrust stand, nobody in the prop plane, scale under the arm; command check first without propellers | labs, Module 10, "Stage 3" and "Safety rules" |
| thr.4 | Thrust curve; thrust grows with the square of the speed | labs, Module 10, "Stage 3"; m10.L1 |
| thr.5 | The map from command to thrust depends highly on the battery voltage | PX4 Guide, "Multicopter PID Tuning Guide" |
| thr.7 | Hover throttle within 10 %, or update the model and run the SIL campaign again | labs, Module 10, "Stage 3" |
| thr.8 | Summary | labs, Module 10, "Stage 3" |
| flow.1 | Horizontal error RMS below 0.15 m over 30 s | labs, Module 10, "Stage 4" |
| flow.2 | A downward camera for the speed estimate | PX4 Guide, "Optical Flow" |
| flow.3 | Camera and distance sensor together give the speed | PX4 Guide, "Optical Flow" |
| flow.5 | Rotations also produce flow | PX4 Guide, "Optical Flow" |
| flow.6 | Compensation with the gyro | PX4 Guide, "Optical Flow" |
| flow.7 | For pure rotations the flow and the gyro integral have to be the same | PX4 Guide, "Optical Flow" |
| flow.8 | More than 60 lux; range on a white and on a grey target | Matek 3901-L0X product page; ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| flow.10 | Position from flow and range, or from an external reference | labs, Module 10, "Stage 4" |
| flow.11 | Summary | labs, Module 10, "Stage 4" |
| fdir.1 | Arming and fault rules | labs, Module 10, "Safety rules" |
| fdir.2 | Arming only on the ground, level, with a healthy estimator | labs, Module 10, "Safety rules" |
| fdir.3 | Attitude hold with a fixed, gentle descent throttle | labs, Module 10, "Safety rules" |
| fdir.4 | Disarm only on the kill switch or a tilt above 35° | labs, Module 10, "Safety rules" |
| fdir.5 | Module 7: the motors are cut on RC link loss. Module 10: gentle descent | labs, Module 7, "Safety rules"; labs, Module 10, "Safety rules" |
| fdir.7 | Mode switch back to the manual attitude mode | labs, Module 10, "Safety rules" |
| fdir.8 | Test every rule in HIL and on the bench, log the result | labs, Module 10, "Safety rules" and "Stage 2" |
| fdir.9 | Summary | labs, Module 10, "Safety rules" |
| fly.1 | Tethered, soft surface; one change per flight; expectation written down before | labs, Module 10, "Safety rules" and "Stage 4" |
| fly.2 | Ground effect; range from 8 cm, flow from a minimum distance | Shi et al. 2019, §I, p. 1; Matek 3901-L0X product page |
| fly.3 | Take-off of the Mars helicopter: only the rates controlled during the first centimetres | Grip et al. 2018, §III, pp. 5–6 |
| fly.5 | Smooth vertical reference to 0.8 m, 30 s; manual landing by the safety pilot first | labs, Module 10, "Stage 4" |
| fly.6 | Altitude RMS below 5 cm, horizontal RMS below 0.15 m, five flights in a row, then five full cycles without an intervention | labs, Module 10, "Stage 4" and "Stage 5" |
| fly.7 | Zero failures in n runs: confidence bound of the pass probability | m10.L4 |
| fly.8 | Summary | labs, Module 10, "Stage 4" and "Stage 5" |
| cmp.1 | Replay with the same reference and gains, measured mass and thrust curve | labs, Module 10, "Stage 6" |
| cmp.2 | Hover throttle, attitude noise, altitude overshoot, settling time | labs, Module 10, "Stage 6" |
| cmp.3 | Drag, motor dynamics, rotor gyroscopic effects, ground effect; a physical explanation backed by a measurement | labs, Module 10, "Stage 6" |
| cmp.7 | Summary | labs, Module 10, "Stage 6" |
| recap.3 | 4–6 sessions; at most 4 pages; one plot per stage, safety test results, sim-versus-flight table | labs, Module 10 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| open.2 | 6:46 − 3:34 = 3 h 12 min | from the source |
| open.3 | fall from 0.8 m: 0.40 s, 4.0 m/s | closed form |
| tgt.2 | 50 % of 1 ms = 500 µs | closed form |
| hil.4 | 40 bytes · 10 bits / 115 200 bit/s = 3.5 ms | closed form; 8 data bits, start and stop bit |
| hil.5 | 20 rad/s · 7 ms = 8.0° | closed form |
| thr.5 | (6/7)² = 0.73 | closed form; speed proportional to the voltage is an assumption |
| thr.6 | 7/6 = 1.17 | closed form, same assumption |
| flow.4 | speed proportional to the altitude | closed form |
| flow.5 | 0.1 m/s / 0.8 m = 7.2 °/s | closed form |
| flow.9 | 1 cm/s · 30 s = 30 cm | closed form |
| fly.7 | 0.55⁵ = 0.050 | closed form |
