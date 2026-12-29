# h01.L8 Altitude control and landing: claims table

Script: `L8_altitude_and_landing.script.md` (73 passages, 52 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Altitude hold, then guided descent and landing with the learner's own law | labs, Module 9, "Goal" |
| open.2 | Apollo: automatic vertical descent started at a time to go of 10 s in the approach phase, normally 3 ft/s | Kraft et al. 1970, pp. 2–3 |
| open.3 | Touchdown speed below 0.3 m/s | labs, Module 9, "Stage 5" |
| open.4 | Attitude hold passed on the stand and in tethered hover, Lesson 2 passed; only the vertical channel is guided; the tether limits the drift | labs, Module 9, "Prerequisite" and "Goal" |
| open.6 | Stages 1 to 5 | labs, Module 9, "Stages" |
| rng.1 | Matek 3901-L0X: flow camera and range sensor, 2 g; only the range is needed | labs, Module 9, "Stage 1"; Matek 3901-L0X product page |
| rng.2 | Infrared time-of-flight ranging | ST VL53L0X datasheet, DS11555, p. 1 |
| rng.4 | Indoor minimum 120 cm on white (88 %), 70 cm on grey (17 %), 33 ms budget | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| rng.5 | Hover at 0.8 m, descent from about 1.2 m | labs, Module 9, "Stage 3" and "Stage 4" |
| rng.6 | Light surface with some pattern; range tested by hand at 1.2 m | labs, Module 9, "Stage 1" |
| rng.7 | Range from 8 cm; no valid reading below the minimum range | Matek 3901-L0X product page; labs, Module 9, "Stage 1" |
| rng.8 | 60 s at rest, noise standard deviation written down | labs, Module 9, "Stage 1" |
| rng.9 | Summary | labs, Module 9, "Stage 1"; ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| tilt.1 | Sensor along the body axis | labs, Module 9, "Stage 1" |
| tilt.2 | h = d cos φ cos θ, element A33 of the 3-2-1 attitude matrix, Eq. (2.164) | labs, Module 9, "Stage 1"; M&C §2.9.6, p. 55 |
| tilt.5 | Tilt correction verified at 20° | labs, Module 9, "Stage 1" |
| tilt.6 | Full field of view of 25°; the raw range can grow less than the cosine predicts | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22; labs, Module 9, "Stage 1" |
| tilt.7 | Use what was measured and write it down | labs, Module 9, "Stage 1" |
| tilt.8 | Summary | labs, Module 9, "Stage 1" |
| est.2 | Standard deviation 4 % at 120 cm (white) and 7 % at 70 cm (grey); 3 cm is an example inside this range | ST VL53L0X datasheet, DS11555, §6.3.1, Table 13, p. 23 |
| est.4 | Vertical Kalman filter with the accelerometer as input | labs, Module 9, "Stage 1"; m06.L2 |
| est.5 | Two states; range noise from stage 1 | labs, Module 9, "Stage 1" |
| est.7 | 60 s of hand-held motion, no visible lag against a numerical derivative of the range | labs, Module 9, "Stage 1" |
| est.9 | Summary | labs, Module 9, "Stage 1" |
| sil.1 | 1-D model with a first-order motor lag from the Module 7 logs | labs, Module 9, "Stage 2" |
| sil.2 | Range noise from stage 1, thrust bias ±5 % | labs, Module 9, "Stage 2" |
| sil.4 | Below 0.3 m/s in 100 of 100 runs | labs, Module 9, "Stage 2" |
| sil.7 | Run the C code (or a Python port) against the model | labs, Module 9, "Stage 2" |
| sil.8 | Summary | labs, Module 9, "Stage 2" |
| hold.1 | 3 m × 3 m clear, tethered, soft surface, nobody inside; limits tested on the bench | labs, Module 9, "Safety rules" |
| hold.2 | Ceiling 1.5 m; no new range for 100 ms or a value out of range: gentle descent; tested by covering the sensor | labs, Module 9, "Safety rules" |
| hold.3 | Descent-rate limit; never cut the throttle when the descent is already too fast | labs, Module 9, "Safety rules" |
| hold.4 | Altitude loop around the hover thrust | labs, Module 9, "Stage 3" |
| hold.5 | Thrust per command depends highly on the battery voltage | labs, Module 9, "Stage 3"; PX4 Guide, "Multicopter PID Tuning Guide" |
| hold.6 | Integrator windup | m07.L2 |
| hold.7 | Countermeasures against windup | m07.L2 |
| hold.8 | 0.8 m for 30 s, RMS below 5 cm, peak below 15 cm; step 0.8 to 1.0 m in under 3 s | labs, Module 9, "Stage 3" |
| hold.9 | Summary | labs, Module 9, "Stage 3" and "Safety rules" |
| desc.1 | From about 1.2 m to 0.05 m at −0.1 m/s in 6 s, guidance rate for example 50 Hz | labs, Module 9, "Stage 4" |
| desc.2 | Zero-effort miss and zero-effort velocity | m09.L2 |
| desc.3 | The guidance output is the thrust acceleration, gravity is already inside | labs, Module 9, "Stage 4" |
| desc.7 | The altitude loop stays as feedback around the guided reference; feed-forward thrust from the law | labs, Module 9, "Stage 4" |
| desc.9 | Freeze below 0.5 s, then a constant slow descent | labs, Module 9, "Stage 4" |
| desc.10 | Summary | labs, Module 9, "Stage 4" |
| td.1 | Range from 8 cm; fault after 100 ms without a new range; plan the last centimetres without the sensor | Matek 3901-L0X product page; labs, Module 9, "Stage 1" and "Safety rules" |
| td.3 | Range threshold and vertical speed, or a thrust or accelerometer signature | labs, Module 9, "Stage 5" |
| td.4 | PX4: ground contact, maybe landed, landed; each condition for a minimum time | labs, Module 9, "Stage 5"; PX4 Guide, "Land Detector" |
| td.5 | A wrong hover throttle can give ground contact or maybe landed while still in the air | PX4 Guide, "Land Detector" |
| td.7 | Five landings in a row below 0.3 m/s, no bounce, motors off within 1 s | labs, Module 9, "Stage 5" |
| td.8 | One plot per stage; comparison of SIL and flight | labs, Module 9, "Deliverables" |
| td.9 | Summary | labs, Module 9, "Stage 5" |
| recap.4 | 3–4 sessions of 2–3 h; one change per flight; log everything | labs, Module 9 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| open.2 | 3 ft/s = 0.91 m/s | closed form |
| open.3, desc.6 | −5 % thrust, law only: contact after 2.6 s with 0.54 m/s | simulation of the law |
| rng.3 | 2 m / c = 6.7 ns; 1 cm of range = 67 ps | closed form |
| tilt.3 | 1 m · (1/cos − 1): 1.5 cm at 10°, 6.4 cm raw (6.0 cm of height) at 20° | closed form, thin beam |
| tilt.6 | 25° cone, tilt 20°: the edge is 7.5° from the vertical | closed form |
| est.2 | √2 · 3 cm · 30 Hz = 1.27 m/s | closed form |
| est.3 | ½ · 0.01 g · (10 s)² = 4.9 m | closed form |
| est.6 | hand motion 30 cm, range noise 3 cm at 30 Hz, filter with two states | simulation |
| sil.3 | 5 % thrust deficit, 1.2 m: 2.2 s | closed form |
| sil.5 | 100 landings with a thrust error up to ±5 % and 3 cm range noise: more than 90 % of the touchdown speeds between 8 and 14 cm/s; the largest value of 100 is between 14 and 17 cm/s in repeated campaigns | simulation of our example design |
| hold.3 | fall from 0.8 m: 4.0 m/s | closed form |
| hold.7 | motors run 1.5 s after the reference has started: overshoot 33 cm; reference and integrator wait: 13 cm | simulation |
| desc.4 | t_f = 6 s: thrust 0.984 to 1.010 of hovering, at most 0.27 m/s | simulation of the law |
| desc.5 | t_f = 2 s: 0.83 of hovering at the start, at most 0.84 m/s | simulation of the law |
| desc.8 | −5 % thrust, law and altitude controller: at most 4.8 cm from the trajectory, contact with 0.10 m/s | simulation of our example design |
| td.2 | 8 cm / 0.1 m/s = 0.8 s | closed form |
| td.7 | 0.3 m/s = drop from 4.6 mm | closed form |
