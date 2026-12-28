# h01.L7 On the hinge: claims table

Script: `L7_on_the_hinge.script.md` (76 passages, 55 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Tests in the 25-ft space simulator at JPL at Mars-like density | Grip et al. 2018, p. 1 and §VIII, p. 14 |
| open.2 | The vehicle on a force/torque sensor and on a gimbal with roll and pitch free, excited for system identification | Grip et al. 2018, §VIII, p. 14 |
| open.4 | One measured rotor derivative was about 2.5 times the model value | Grip et al. 2017, §8.1.2 |
| open.5 | 1-DOF hinge stand, then 3-DOF ball-joint stand | labs, Module 7, "Goal" |
| open.6 | Eye protection whenever props are on; kill switch at the start of every session | hardware guide, "Rules and safety" |
| open.7 | The acceptance list | labs, Module 7, "Acceptance criteria" |
| wake.2 | Measure for a short between the battery pads before the first battery | labs, Module 7, "Safety rules" |
| wake.3 | Props off, throttle cap of for example 30 %; Betaflight: props off for motor tests | labs, Module 7, "Safety rules"; Betaflight docs, "Motors Tab" |
| wake.4 | Kill switch, RC link loss and tilt limit tested with props off | labs, Module 7, "Safety rules" |
| wake.5 | Question to the next passage | labs, Module 7, "Safety rules" |
| wake.6 | Use tilt, not total attitude error; a large yaw command must not trip it | labs, Module 7, "Safety rules" |
| wake.7 | Summary | labs, Module 7, "Safety rules" |
| signs.1 | Motor numbering, spin directions and mixer signs, props off | labs, Module 7, "Stage 0" |
| signs.3 | Motor 1 front-right, counter-clockwise | labs, Module 7, "Stage 0" |
| signs.5 | Mixer sign check | labs, Module 7, "Stage 0" |
| signs.6 | The motors on the side that should go up speed up | labs, Module 7, "Stage 0" |
| signs.9 | Props-off checks cannot find a swapped prop | labs, Module 7, "Stage 0" |
| signs.10 | Summary | labs, Module 7, "Stage 0" |
| door.1 | 3 mm rod, two 3 × 8 mm bearings, wooden block | hardware guide, "Test stands before free flight" |
| door.2 | Stand screwed or clamped to a heavy base, nobody within prop reach, eye protection | labs, Module 7, "Safety rules" |
| door.4 | Fit of the inertia from the rate response to torque steps | labs, Module 7, "Stage 1" |
| door.5 | Fit of the motor time constant from the same response | labs, Module 7, "Stage 1" |
| door.6 | Torque doublets | labs, Module 7, "Stage 1" |
| door.7 | Low-gain P rate loop closed, no I term | labs, Module 7, "Stage 1" |
| door.8 | Summary | labs, Module 7, "Stage 1" |
| inner.1 | The captain and the helmsman of the lecture | m07.L5 |
| inner.2 | Start at half of the design gains; PX4: 20–30 % per iteration, then 5–10 % | labs, Module 7, "Stage 1"; PX4 Guide, "Multicopter PID Tuning Guide" |
| inner.4 | Large gains may cause dangerous oscillations | PX4 Guide, "Multicopter PID Tuning Guide" |
| inner.5 | ±100 °/s for at most 0.15 s, after a check of the stand travel and of the tilt limit | labs, Module 7, "Stage 1" |
| inner.6 | Rise time and overshoot against the simulation of the same loop | labs, Module 7, "Stage 1" and "Data analysis" |
| inner.8 | Motors twitchy and maybe hot when the D gain is too high | PX4 Guide, "Multicopter PID Tuning Guide" |
| inner.9 | Summary | labs, Module 7, "Stage 1" |
| hold.1 | Attitude steps ±10° and ±20° | labs, Module 7, "Stage 1" |
| hold.2 | Stick from outside the prop zone | labs, Module 7, "Stage 1" |
| hold.3 | Known offset mass clamped before arming | labs, Module 7, "Stage 1" |
| hold.5 | A constant disturbance needs integral action | m07.L2 |
| hold.6 | Zero steady-state error with the offset mass | labs, Module 7, "Stage 1" and "Acceptance criteria" |
| hold.7 | Summary | labs, Module 7, "Stage 1" |
| ball.1 | 5 mm ball joint under the centre of mass, on a post | hardware guide, "Test stands before free flight" |
| ball.2 | Same steps on roll, pitch and yaw | labs, Module 7, "Stage 2" |
| ball.4 | Pivot away from the centre of mass: tilt-dependent gravity torque; measure it | labs, Module 7, "Stage 2" |
| ball.6 | Combined tilt and yaw step; yaw is given up first | labs, Module 7, "Stage 2"; m07.L5 |
| ball.7 | Attitude command 170–190° away in yaw: short way, no chatter | labs, Module 7, "Stage 2" |
| ball.8 | Summary | labs, Module 7, "Stage 2" |
| differ.1 | Plot log and simulation together | labs, Module 7, "Data analysis" |
| differ.2 | Explain every difference above 20 % | labs, Module 7, "Data analysis" |
| differ.5 | Log the battery voltage; thrust per command depends strongly on it | labs, Module 7, "Data analysis" and "Safety rules"; PX4 Guide, "Multicopter PID Tuning Guide" |
| differ.6 | Update the simulation parameters, not the gains | labs, Module 7, "Data analysis" |
| differ.8 | Summary | labs, Module 7, "Data analysis" |
| string.1 | Tethered hover between the ball stand and free flight; the Module 9 lab requires it | hardware guide, "Test stands before free flight"; labs, Module 9, "Prerequisite" |
| string.2 | Ground effect: more lift, less drag; hard to model, helpful or disruptive | Shi et al. 2019, §I, p. 1 |
| string.3 | Take-off: climb over the first few centimetres with a commanded thrust, only the rates controlled | Grip et al. 2018, §III, pp. 5–6 |
| string.5 | The attitude loop does not control the position; a lean accelerates the drone sideways | m10.L1 |
| string.6 | Tethered, over a blanket, kill switch in hand. Ten seconds is the advice of the video | hardware guide, "Test stands before free flight" |
| recap.4 | 3–5 sessions of 2–3 h; list of open issues before the tethered hover | labs, Module 7 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| inner.5 | 100 °/s × 0.15 s = 15° | closed form |
| ball.5 | 0.05 kg · g · 5 mm · sin 20° = 8.4·10⁻⁴ N m | closed form |
| string.5 | 1°: 0.17 m/s², after 3 s 0.77 m | closed form, no drag |
