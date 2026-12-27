# h01.L9 All by itself: claims table

Script: `L9_all_by_itself.script.md` (81 passages, 54 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | First flight on 19 April 2021: 3 m, 30 s hover, 39.1 s in total | JPL news, 19 April 2021 |
| open.2 | Airborne at 3:34 a.m. EDT, data on Earth at 6:46 a.m. EDT; altimeter data showed the flight | JPL news, 19 April 2021 |
| open.3 | Autonomous, no joystick, not observable in real time | JPL news, 19 April 2021 |
| open.4 | Take-off to 0.8 m, 30 s hover | labs, Module 10, "Stage 4" |
| open.5 | Modules 6, 7 and 9 have to work before | labs, Module 10, "Prerequisite" |
| open.6 | Stages 1 to 6 | labs, Module 10, "Stages" |
| chip.1 | Flight code compiled for the flight controller, props off | labs, Module 10, "Stage 1" |
| chip.2 | Execution time of one loop over 60 s | labs, Module 10, "Stage 1" |
| chip.3 | Worst case below 50 % of the period | labs, Module 10, "Stage 1" |
| chip.4 | Processor in the loop with recorded IMU samples of a Module 6 log | labs, Module 10, "Stage 1" |
| chip.6 | Single-precision FPU | STM32F405 datasheet, DS8626, §2 |
| chip.7 | No NaN for the edge inputs of Lesson 3 | labs, Module 10, "Stage 1" |
| chip.8 | Summary | labs, Module 10, "Stage 1" |
| dream.1 | Normal flight firmware on the real board, simulated world | labs, Module 10, "Stage 2"; PX4 Guide, "Hardware in the Loop Simulation (HITL)" |
| dream.2 | The PC sends gyro, accelerometer, range and flow data and gets four motor commands | labs, Module 10, "Stage 2" |
| dream.7 | Step-locked protocol, slower than real time | labs, Module 10, "Stage 2" |
| dream.8 | Sequence number and checksum; zero unexplained losses | labs, Module 10, "Stage 2" |
| dream.9 | Latency measured and added to the SIL model; same seeds | labs, Module 10, "Stage 2" |
| dream.11 | Inject a 40° tilt and a loss of the range sensor | labs, Module 10, "Stage 2" |
| dream.12 | Summary | labs, Module 10, "Stage 2" |
| weigh.1 | Map from motor command to thrust per motor | labs, Module 10, "Stage 3" |
| weigh.2 | Frame clamped to the thrust stand, nobody in the prop plane, scale under the arm | labs, Module 10, "Stage 3" and "Safety rules" |
| weigh.5 | Thrust curve; thrust grows with the square of the speed | labs, Module 10, "Stage 3"; m10.L1 |
| weigh.7 | The map from command to thrust depends highly on the battery voltage | PX4 Guide, "Multicopter PID Tuning Guide" |
| weigh.8 | Hover throttle within 10 %, or update the model and run the SIL campaign again | labs, Module 10, "Stage 3" |
| weigh.9 | Summary | labs, Module 10, "Stage 3" |
| place.1 | Horizontal error RMS below 0.15 m with flow and range | labs, Module 10, "Stage 4" |
| place.2 | A downward camera for the speed estimate | PX4 Guide, "Optical Flow" |
| place.4 | Camera and distance sensor together give the speed | PX4 Guide, "Optical Flow" |
| place.7 | For pure rotations the flow and the gyro integral have to be the same | PX4 Guide, "Optical Flow" |
| place.8 | More than 60 lux | Matek 3901-L0X product page |
| place.12 | Position from flow and range, or from an external reference | labs, Module 10, "Stage 4" |
| rules.1 | Arming and fault rules | labs, Module 10, "Safety rules" |
| rules.2 | Arming only on the ground, level, with a healthy estimator | labs, Module 10, "Safety rules" |
| rules.4 | Attitude hold with a fixed, gentle descent throttle | labs, Module 10, "Safety rules" |
| rules.5 | Module 7: the motors are cut on RC link loss. Module 10: gentle descent | labs, Module 7, "Safety rules"; labs, Module 10, "Safety rules" |
| rules.7 | Disarm only on the kill switch or a tilt above 35° | labs, Module 10, "Safety rules" |
| rules.8 | Mode switch back to the manual attitude mode | labs, Module 10, "Safety rules" |
| rules.9 | Summary | labs, Module 10, "Safety rules" |
| fly.1 | Tethered, soft surface; expectation written down before | labs, Module 10, "Safety rules" and "Stage 4" |
| fly.2 | Ground effect; lens more than 2 cm above the ground, range from 8 cm | Shi et al. 2019, §I, p. 1; Matek 3901-L0X product page |
| fly.4 | Take-off of the Mars helicopter: only the rates controlled during the first centimetres | Grip et al. 2018, §III, pp. 5–6 |
| fly.5 | Smooth vertical reference to 0.8 m, 30 s | labs, Module 10, "Stage 4" |
| fly.6 | Manual landing by the safety pilot first; five flights in a row | labs, Module 10, "Stage 4" |
| fly.8 | Five cycles in a row; few successes prove little | labs, Module 10, "Stage 5"; m10.L4 |
| fly.9 | Five full cycles without an intervention | labs, Module 10, "Stage 5" |
| fly.10 | Summary | labs, Module 10, "Stage 4" and "Stage 5" |
| truth.1 | Replay of each flight in the simulator | labs, Module 10, "Stage 6" |
| truth.2 | Same reference, same gains, measured mass and thrust curve | labs, Module 10, "Stage 6" |
| truth.3 | Hover throttle, attitude noise, altitude overshoot, settling time | labs, Module 10, "Stage 6" |
| truth.5 | Drag, motor dynamics, rotor gyroscopic effects, ground effect | labs, Module 10, "Stage 6" |
| truth.6 | A physical explanation, backed by a measurement | labs, Module 10, "Stage 6" |
| truth.9 | Summary | labs, Module 10, "Stage 6" |
| recap.3 | 4–6 sessions; at most 4 pages | labs, Module 10 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| open.2 | 6:46 − 3:34 = 3 h 12 min | from the source |
| dream.6 | 40 bytes × 10 bits / 115 200 bit/s = 3.5 ms | closed form; 8 data bits, start and stop bit |
| weigh.7 | (6/7)² = 0.73 | closed form; speed proportional to the voltage is an assumption |
| place.6 | 0.1 m/s / 0.8 m = 7.2 °/s | closed form |
| place.11 | 1 cm/s × 30 s = 30 cm | closed form |
