# h01.L7 Attitude control on a test stand: claims table

Script: `L7_attitude_test_stand.script.md` (73 passages, 55 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | 1-DOF hinge stand, then 3-DOF ball-joint stand | labs, Module 7, "Goal" |
| open.2 | Vehicle on a force/torque sensor and on a gimbal with roll and pitch free, in the 25-ft space simulator at Mars-like density, excited for system identification | Grip et al. 2018, p. 1 and §VIII, p. 14 |
| open.3 | One measured rotor derivative was about 2.5 times the model value | Grip et al. 2017, §8.1.2 |
| open.4 | Eye protection whenever props are on; kill switch at the start of every session | hardware guide, "Rules and safety" |
| open.5 | Hinge stand, then ball-joint stand, comparison with the simulation | labs, Module 7, "Goal" |
| open.6 | The acceptance list | labs, Module 7, "Acceptance criteria" |
| com.2 | Measure for a short between the battery pads before the first battery | labs, Module 7, "Safety rules" |
| com.3 | Props off, throttle cap of for example 30 %; Betaflight: props off for motor tests | labs, Module 7, "Safety rules"; Betaflight docs, "Motors Tab" |
| com.4 | Kill switch, RC link loss and tilt limit tested with props off | labs, Module 7, "Safety rules" |
| com.5 | Question to the next passage | labs, Module 7, "Safety rules" |
| com.6 | Use tilt, not total attitude error; a large yaw command must not trip it | labs, Module 7, "Safety rules" |
| com.7 | Summary | labs, Module 7, "Safety rules" |
| pol.1 | Motor numbering, spin directions and mixer signs, props off | labs, Module 7, "Stage 0" |
| pol.2 | Motor 1 front-right, counter-clockwise | labs, Module 7, "Stage 0" |
| pol.3 | The motors on the side that should go up speed up | labs, Module 7, "Stage 0" |
| pol.7 | Props-off checks cannot find a swapped prop; document the method | labs, Module 7, "Stage 0" |
| pol.8 | Summary | labs, Module 7, "Stage 0" |
| idn.1 | 3 mm rod, two 3 × 8 mm bearings, wooden block | hardware guide, "Test stands before free flight" |
| idn.2 | Stand screwed or clamped to a heavy base, nobody within prop reach, eye protection | labs, Module 7, "Safety rules" |
| idn.3 | Inner plant: motor lag 1/(τ_m s + 1) and 1/(J s) | m07.L5 |
| idn.4 | Fit of the inertia and the motor time constant from the logged rate response | labs, Module 7, "Stage 1" |
| idn.5 | Torque steps and doublets | labs, Module 7, "Stage 1" |
| idn.8 | Low-gain P rate loop closed, no I term | labs, Module 7, "Stage 1" |
| idn.10 | Summary | labs, Module 7, "Stage 1" |
| rat.1 | Cascade: inner rate loop, outer attitude loop | m07.L5 |
| rat.2 | Start at half of the design gains; PX4: 20–30 % per iteration, then 5–10 % | labs, Module 7, "Stage 1"; PX4 Guide, "Multicopter PID Tuning Guide" |
| rat.4 | Large gains may cause dangerous oscillations | PX4 Guide, "Multicopter PID Tuning Guide" |
| rat.6 | ±100 °/s for at most 0.15 s, after a check of the stand travel and of the tilt limit | labs, Module 7, "Stage 1" |
| rat.7 | Rise time and overshoot against the simulation of the same loop | labs, Module 7, "Stage 1" and "Data analysis" |
| rat.8 | Motors twitchy and maybe hot when the D gain is too high | PX4 Guide, "Multicopter PID Tuning Guide" |
| rat.9 | Summary | labs, Module 7, "Stage 1" |
| att.1 | Attitude steps ±10° and ±20° | labs, Module 7, "Stage 1" |
| att.2 | Stick from outside the prop zone | labs, Module 7, "Stage 1" |
| att.3 | Known offset mass clamped before arming | labs, Module 7, "Stage 1" |
| att.4 | A constant disturbance needs integral action | m07.L2 |
| att.5 | Zero steady-state error with the offset mass | labs, Module 7, "Stage 1" and "Acceptance criteria" |
| att.7 | Summary | labs, Module 7, "Stage 1" |
| bal.1 | 5 mm ball joint under the centre of mass, on a post | hardware guide, "Test stands before free flight" |
| bal.2 | Same steps on roll, pitch and yaw; pivot offset | labs, Module 7, "Stage 2" |
| bal.3 | Pivot away from the centre of mass: tilt-dependent gravity torque | labs, Module 7, "Stage 2" |
| bal.5 | Measure it and add it to the simulation model | labs, Module 7, "Stage 2" |
| bal.6 | Combined tilt and yaw step; yaw is given up first | labs, Module 7, "Stage 2"; m07.L5 |
| bal.7 | Attitude command 170–190° away in yaw: short way, no chatter | labs, Module 7, "Stage 2" |
| bal.8 | Summary | labs, Module 7, "Stage 2" |
| cmp.1 | Plot log and simulation together | labs, Module 7, "Data analysis" |
| cmp.2 | Explain every difference above 20 % | labs, Module 7, "Data analysis" |
| cmp.4 | Log the battery voltage; thrust per command depends strongly on it | labs, Module 7, "Data analysis" and "Safety rules"; PX4 Guide, "Multicopter PID Tuning Guide" |
| cmp.5 | Update the simulation parameters, not the gains | labs, Module 7, "Data analysis" |
| cmp.7 | Summary | labs, Module 7, "Data analysis" |
| tet.1 | Tethered hover between the ball stand and free flight; the Module 9 lab requires it | hardware guide, "Test stands before free flight"; labs, Module 9, "Prerequisite" |
| tet.2 | Ground effect: hard to model, helpful or disruptive | Shi et al. 2019, §I, p. 1 |
| tet.3 | Take-off: climb over the first few centimetres with a commanded thrust, only the rates controlled | Grip et al. 2018, §III, pp. 5–6 |
| tet.4 | The attitude loop does not control the position; a lean accelerates the drone sideways | m10.L1 |
| tet.5 | Tethered, kill switch in hand. Ten seconds is the advice of the video | hardware guide, "Test stands before free flight" |
| recap.4 | 3–5 sessions of 2–3 h; list of open issues before the tethered hover | labs, Module 7 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| idn.6 | 10⁻³ N m · 0.1 s / 3·10⁻⁵ kg m² = 3.33 rad/s = 191 °/s; angle τT²/J = 0.333 rad = 19° | closed form; the inertia is an example (50 g, radius of gyration 2.5 cm) |
| rat.5 | arctan(20 · 0.03) = 31°; 20 rad/s · 5 ms = 5.7° | closed form; lag and delay are examples |
| rat.6 | 100 °/s × 0.15 s = 15° | closed form |
| att.4 | 2 g · g · 4 cm = 7.8·10⁻⁴ N m; / 0.01 N m/rad = 4.5° | closed form; mass, arm and stiffness are examples |
| bal.4 | 0.05 kg · g · 5 mm · sin 20° = 8.4·10⁻⁴ N m; √(J / (m g d)) = 0.11 s | closed form |
| cmp.4 | (3.5 / 4.2)² = 0.69 | closed form; motor speed taken as proportional to the voltage |
| tet.4 | 1°: 0.17 m/s², after 3 s 0.77 m | closed form, no drag |
| pol.5 | wrong sign in the rate loop of the example (gain 14 1/s, motor lag 30 ms): the rate doubles in 0.065 s | simulation |
| pol.6 | from 5 °/s the tilt passes 90° after 0.51 s | simulation |
