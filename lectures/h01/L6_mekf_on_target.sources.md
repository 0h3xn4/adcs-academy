# h01.L6 Your filter on the chip: claims table

Script: `L6_twins.script.md` (75 passages, 44 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.4 | Port of the Python MEKF to C, proof with a back-to-back test | labs, Module 6, "Goal" |
| open.5 | No propellers in the whole lab; the estimate is streamed | labs, Module 6, "Safety and setup" |
| open.6 | The acceptance list | labs, Module 6, "Acceptance criteria" |
| compass.2 | Gravity alone leaves the rotation about the vertical free | M&C §5.1, p. 184 |
| compass.4 | Dipole model: about 30 µT at the magnetic equator, twice as much at the poles | M&C §11.1, p. 405 |
| compass.6 | Mount far from the battery lead and the motors, calibrate on the drone with the battery fitted | labs, Module 6, "Magnetometer"; M&C §4.5, p. 136 |
| compass.7 | Hard-iron and soft-iron errors; indoor fields are disturbed by building parts | m06.L2; De Silva & Mann 2016, §2.1, p. 3 |
| compass.8 | Question to the next passage | labs, Module 6, "Magnetometer" |
| compass.9 | Option 2 without magnetometer: yaw unobservable, its variance grows | labs, Module 6, "Magnetometer" |
| compass.10 | HMC5883L and QMC5883L have different registers | buying guide, "Before you order", point 6 |
| compass.11 | Write down the option | labs, Module 6, "Magnetometer" |
| desk.1 | Design on paper first | labs, Module 6, "Stage 1" |
| desk.2 | Single or double precision | labs, Module 6, "Stage 1" |
| desk.3 | The FPU of the F405 is single precision | STM32F405 datasheet, DS8626, §2 |
| desk.6 | Normalisation, symmetry and small time steps need care | labs, Module 6, "Stage 1" |
| desk.7 | Fixed sizes, no dynamic memory | labs, Module 6, "Stage 1" |
| desk.8 | Propagation at the gyro rate, updates at 50–100 Hz | labs, Module 6, "Stage 1" |
| desk.9 | Summary | labs, Module 6, "Stage 1" |
| port.3 | Files that compile for the PC and for the target | labs, Module 6, "Stage 2" |
| port.5 | C functions called from Python | labs, Module 6, "Stage 2" |
| port.6 | One propagation and one update on random inputs | labs, Module 6, "Stage 2" |
| port.8 | Summary | labs, Module 6, "Stage 2" |
| three.1 | 2–5 min log, moved by hand | labs, Module 6, "Stage 3" |
| three.2 | Python, C on the PC, C on the board in replay mode | labs, Module 6, "Stage 3" |
| three.3 | Identical initialisation and tuning; compare sample by sample | labs, Module 6, "Stage 3" |
| three.8 | 5e-4 rad for (a)/(b), 1e-4 rad for (b)/(c) | labs, Module 6, "Acceptance criteria" |
| three.10 | Summary | labs, Module 6, "Stage 3" |
| live.1 | Live run from the IMU interrupt or the main loop | labs, Module 6, "Stage 4" |
| live.2 | Attitude, bias, covariance and innovations at about 50 Hz; raw data at full rate | labs, Module 6, "Stage 4" |
| live.4 | Replay of the live run in Python | labs, Module 6, "Stage 4" |
| live.5 | The accelerometer guard of the lecture | m06.L4 |
| live.6 | NIS of the live run inside the band at a stated fraction | labs, Module 6, "Acceptance criteria" |
| live.7 | Quaternion norm and smallest eigenvalue of P monitored | labs, Module 6, "Acceptance criteria" |
| live.8 | Summary | labs, Module 6, "Stage 4" |
| budget.2 | Up to 168 MHz | STM32F405 datasheet, DS8626, §2 |
| budget.3 | At most 30 % of the gyro period | labs, Module 6, "Acceptance criteria" |
| budget.6 | Cycle counter, at least 10 000 calls | labs, Module 6, "Stage 5" |
| budget.8 | Worst case and mean | labs, Module 6, "Stage 5" |
| budget.9 | At least 10 min without a missed sample | labs, Module 6, "Acceptance criteria" |
| budget.11 | Fewer accelerometer and magnetometer updates are part of the schedule; timing per step shows where to look | labs, Module 6, "Stage 1" and "Stage 5" |
| budget.12 | Summary | labs, Module 6, "Acceptance criteria" |
| trust.5 | Module 7 uses this estimator in the attitude loop | labs, Module 6, "Review" |
| trust.6 | It must be trustworthy before any propeller goes on | labs, Module 6, "Review" |
| recap.4 | 8–12 h over 1–2 weeks | labs, Module 6 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| compass.4 | 5 A at 2 cm: μ₀I/(2πr) = 50 µT | closed form, one straight wire; the return wire next to it cancels a part |
| desk.5 | single against double precision after 2 min: 1.6·10⁻⁴ rad = 0.009° | simulation |
| three.8 | 5·10⁻⁴ rad = 0.029° | closed form |
| budget.2, budget.3 | 168 MHz / 1 kHz = 168 000 cycles; 30 % = 50 400 | closed form |
