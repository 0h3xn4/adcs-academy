# h01.L8 The last metre: claims table

Script: `L8_the_last_metre.script.md` (84 passages, 56 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Apollo: automatic vertical descent is started at a time to go of 10 s in the approach phase | Kraft et al. 1970, pp. 2–3 |
| open.2 | Normally 3 ft/s; the guidance nulls the velocity error | Kraft et al. 1970, pp. 2–3 |
| open.4 | Altitude hold, then guided descent and landing with the learner's own law | labs, Module 9, "Goal" |
| open.5 | Only the vertical channel is guided; the tether limits the drift | labs, Module 9, "Goal" |
| open.6 | Stages 1 to 5 | labs, Module 9, "Stages" |
| eye.1 | Matek 3901-L0X: flow camera and range sensor, 2 g; only the range is needed | labs, Module 9, "Stage 1"; Matek 3901-L0X product page |
| eye.2 | Infrared time-of-flight ranging | ST VL53L0X datasheet, DS11555, p. 1 |
| eye.5 | Indoor minimum 120 cm on white (88 %), 70 cm on grey (17 %), 33 ms budget | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| eye.6 | Hover at 0.8 m, descent from about 1.2 m | labs, Module 9, "Stage 3" and "Stage 4" |
| eye.7 | Same table; the blanket is an example of a dark target. Not measured by us | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| eye.8 | Range from 8 cm; the lab: no valid reading below the minimum range | Matek 3901-L0X product page; labs, Module 9, "Stage 1" |
| eye.9 | 60 s at rest, noise standard deviation written down | labs, Module 9, "Stage 1" |
| eye.10 | Summary | labs, Module 9, "Stage 1"; ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| lean.1 | Sensor along the body axis | labs, Module 9, "Stage 1" |
| lean.5 | h = d cos φ cos θ, element A33 of the 3-2-1 attitude matrix, Eq. (2.164) | labs, Module 9, "Stage 1"; M&C §2.9.6, p. 55 |
| lean.6 | Tilt correction verified at 20° | labs, Module 9, "Stage 1" |
| lean.7 | Same test | labs, Module 9, "Stage 1" |
| lean.8 | The data sheet's ranging conditions name a full field of view of 25° | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| lean.9 | Same. How far the reading grows with tilt is not in the data sheet, so the learner measures it | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| lean.10 | Summary | labs, Module 9, "Stage 1" |
| blend.3 | Standard deviation 4 % at 120 cm (white) and 7 % at 70 cm (grey); 3 cm is an example inside this range | ST VL53L0X datasheet, DS11555, §6.3.1, Table 13, p. 23 |
| blend.7 | Two-state vertical Kalman filter with the accelerometer as input | labs, Module 9, "Stage 1"; m06.L2 |
| blend.8 | Range noise measured in stage 1 | labs, Module 9, "Stage 1" |
| blend.9 | 60 s of hand-held motion | labs, Module 9, "Stage 1" |
| blend.10 | No visible lag against a numerical derivative of the range | labs, Module 9, "Stage 1" |
| blend.11 | Summary | labs, Module 9, "Stage 1" |
| desk.1 | 1-D model with a first-order motor lag from the Module 7 logs | labs, Module 9, "Stage 2" |
| desk.2 | Range noise from stage 1, thrust bias ±5 % | labs, Module 9, "Stage 2" |
| desk.5 | Below 0.3 m/s in 100 of 100 runs | labs, Module 9, "Stage 2" |
| desk.8 | Run the C code (or a Python port) against the model | labs, Module 9, "Stage 2" |
| desk.9 | Summary | labs, Module 9, "Stage 2" |
| stay.1 | 3 m × 3 m clear, tethered, soft surface, nobody inside; limits tested on the bench | labs, Module 9, "Safety rules" |
| stay.2 | Ceiling 1.5 m; no new range for 100 ms: gentle descent; tested by covering the sensor | labs, Module 9, "Safety rules" |
| stay.3 | Descent-rate limit | labs, Module 9, "Safety rules" |
| stay.4 | "never cut throttle when the descent is already too fast" | labs, Module 9, "Safety rules" |
| stay.5 | Altitude loop around the hover thrust | labs, Module 9, "Stage 3" |
| stay.6 | Thrust per command depends highly on the battery voltage | labs, Module 9, "Stage 3"; PX4 Guide, "Multicopter PID Tuning Guide" |
| stay.8 | Integrator windup | m07.L2 |
| stay.9 | 0.8 m for 30 s, RMS below 5 cm; step 0.8 to 1.0 m in under 3 s | labs, Module 9, "Stage 3" |
| stay.10 | Summary | labs, Module 9, "Stage 3" and "Safety rules" |
| path.1 | From about 1.2 m to 0.05 m at −0.1 m/s in 6 s | labs, Module 9, "Stage 4" |
| path.3 | Question to the next passage | labs, Module 9, "Stage 4" |
| path.4 | The guidance output is the thrust acceleration, gravity is already inside | labs, Module 9, "Stage 4" |
| path.10 | The altitude loop stays as feedback around the guided reference | labs, Module 9, "Stage 4" |
| path.11 | Freeze below 0.5 s, then a constant slow descent | labs, Module 9, "Stage 4" |
| path.12 | Summary | labs, Module 9, "Stage 4" |
| touch.1 | Range from 8 cm | Matek 3901-L0X product page; labs, Module 9, "Stage 1" |
| touch.2 | Fault after 100 ms without a new range | labs, Module 9, "Safety rules" |
| touch.3 | Plan the last centimetres without the sensor | labs, Module 9, "Stage 1" and "Safety rules" |
| touch.4 | Constant slow descent until contact; touchdown detection | labs, Module 9, "Stage 4" and "Stage 5" |
| touch.6 | PX4: ground contact, maybe landed, landed; each condition for 300 ms. The lab names range and speed, or a thrust or accelerometer signature | labs, Module 9, "Stage 5"; PX4 Guide, "Land Detector" |
| touch.8 | A wrong hover throttle can give ground contact or maybe landed while still in the air | PX4 Guide, "Land Detector" |
| touch.10 | Five landings in a row below 0.3 m/s, no bounce, motors off within 1 s | labs, Module 9, "Stage 5" |
| touch.11 | Summary | labs, Module 9, "Stage 5" |
| recap.3 | Hand-over at 10 s to go | Kraft et al. 1970, pp. 2–3 |
| recap.4 | 3–4 sessions of 2–3 h; comparison of SIL and flight | labs, Module 9 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| open.2 | 3 ft/s = 0.91 m/s | closed form |
| eye.4 | 2 m / c = 6.7 ns; 1 cm of height = 0.067 ns | closed form |
| lean.4 | 1 m · (1/cos − 1): 1.5 cm at 10°, 6.4 cm raw (6.0 cm of height) at 20° | closed form, thin beam |
| lean.8 | 25° cone, tilt 20°: the edge is 7.5° from the vertical, its distance is 0.9 % longer | closed form |
| blend.3 | √2 · 3 cm · 30 Hz = 1.3 m/s | closed form |
| blend.5 | ½ · 0.01 g · (10 s)² = 4.9 m | closed form |
| desk.4 | 5 % thrust deficit, 1.2 m: 2.2 s | closed form |
| stay.4 | fall from 0.8 m: 4.0 m/s | closed form |
| path.6 | t_f = 6 s: thrust 0.984 to 1.010 of hovering, at most 0.27 m/s | simulation of the law |
| path.7 | t_f = 2 s: 0.83 of hovering at the start, at most 0.84 m/s | simulation of the law |
| path.9 | −5 % thrust, law only: contact after 2.6 s with 0.54 m/s | simulation of the law |
| touch.10 | 0.3 m/s = drop from 4.6 mm | closed form |
