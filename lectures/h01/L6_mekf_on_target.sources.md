# h01.L6 MEKF on a microcontroller: claims table

Script: `L6_mekf_on_target.script.md` (76 passages, 44 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Port of the Python MEKF to C on the flight controller at the IMU rate | labs, Module 6, "Goal" |
| open.2 | Proof with a back-to-back test, timing budget of every step | labs, Module 6, "Goal" |
| open.3 | The Python filter meets its criteria, the IMU bring-up works; no propellers, USB power is enough | labs, Module 6, "Safety and setup" |
| open.6 | The acceptance list | labs, Module 6, "Acceptance criteria" |
| mag.1 | Gravity alone leaves the rotation about the vertical free | M&C §5.1, p. 184 |
| mag.2 | Two options: with and without magnetometer; the yaw variance grows without it | labs, Module 6, "Magnetometer" |
| mag.4 | Dipole model: about 30 µT at the magnetic equator, twice as much at the poles | M&C §11.1, p. 405 |
| mag.6 | Mount far from the battery lead and the motors; satellites: boom, torquers off during the measurement | labs, Module 6, "Magnetometer"; M&C §4.5, p. 136; M&C §7.5.1, pp. 309–310 |
| mag.7 | Hard-iron and soft-iron errors; indoor fields are disturbed by building parts; calibrate on the drone with the battery fitted | m06.L2; De Silva & Mann 2016, §2.1, p. 3 |
| mag.8 | HMC5883L and QMC5883L have different registers | buying guide, "Before you order", point 6 |
| mag.9 | Write down the option | labs, Module 6, "Magnetometer" |
| des.1 | Design on paper first | labs, Module 6, "Stage 1" |
| des.2 | The FPU of the F405 is single precision | STM32F405 datasheet, DS8626, §2 |
| des.5 | Normalisation, symmetry and small time steps need care | labs, Module 6, "Stage 1" |
| des.8 | Fixed sizes, no dynamic memory | labs, Module 6, "Stage 1" |
| des.9 | Propagation at 500 Hz–1 kHz, updates at 50–100 Hz | labs, Module 6, "Stage 1" |
| des.11 | Summary | labs, Module 6, "Stage 1" |
| port.2 | Files that compile for the PC and for the target | labs, Module 6, "Stage 2" |
| port.4 | C functions called from Python; one propagation and one update | labs, Module 6, "Stage 2" |
| port.5 | Random inputs | labs, Module 6, "Stage 2" |
| port.8 | Summary | labs, Module 6, "Stage 2" |
| btb.1 | 2–5 min log, moved by hand, all axes, some fast turns | labs, Module 6, "Stage 3" |
| btb.2 | Python, C on the PC, C on the board in replay mode | labs, Module 6, "Stage 3" |
| btb.3 | Identical initialisation and tuning; compare sample by sample | labs, Module 6, "Stage 3" |
| btb.7 | 5e-4 rad for (a)/(b), 1e-4 rad for (b)/(c) | labs, Module 6, "Acceptance criteria" |
| btb.9 | Summary | labs, Module 6, "Stage 3" |
| live.1 | Live run from the IMU interrupt or the main loop | labs, Module 6, "Stage 4" |
| live.2 | Attitude, bias, covariance and innovations at about 50 Hz; raw data at full rate | labs, Module 6, "Stage 4" |
| live.3 | Replay of the live run in Python | labs, Module 6, "Stage 4" |
| live.4 | The accelerometer guard of the lecture | m06.L4 |
| live.5 | NIS with 2 degrees of freedom per unit-vector sensor | labs, Module 6, "Acceptance criteria" |
| live.8 | Quaternion norm and smallest eigenvalue of P monitored | labs, Module 6, "Acceptance criteria" |
| live.9 | Summary | labs, Module 6, "Stage 4" |
| time.2 | Time stamps of the samples are taken in the data-ready interrupt | labs, Module 3, "Why this lab" |
| time.3 | Up to 168 MHz | STM32F405 datasheet, DS8626, §2 |
| time.4 | Worst case at most 30 % of the gyro period | labs, Module 6, "Acceptance criteria" |
| time.7 | Cycle counter, at least 10 000 calls, mean and worst case per step | labs, Module 6, "Stage 5" |
| time.8 | Worst case and mean | labs, Module 6, "Stage 5" |
| time.10 | At least 10 min without a missed sample | labs, Module 6, "Acceptance criteria" |
| time.11 | Fewer accelerometer and magnetometer updates are part of the schedule; timing per step shows where to look | labs, Module 6, "Stage 1" and "Stage 5" |
| time.12 | Summary | labs, Module 6, "Acceptance criteria" |
| val.6 | Module 7 uses this estimator in the attitude loop | labs, Module 6, "Review" |
| val.7 | It must be trustworthy before any propeller goes on | labs, Module 6, "Review" |
| recap.4 | 8–12 h over 1–2 weeks | labs, Module 6 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| mag.3 | 0.01 °/s × 600 s = 6° | closed form; the bias is an example |
| mag.4 | 5 A at 2 cm: μ₀I/(2πr) = 50 µT | closed form, one straight wire |
| mag.5 | field of a wire 1/r, of a pair of opposite wires 1/r² | closed form (far from the pair) |
| des.4 | single against double precision after 2 min (120 000 steps): 1.4·10⁻⁴ rad = 0.008° | simulation |
| des.6, des.7 | spacing 2^(k−23) between 2^k and 2^(k+1); 2¹³ s = 8192 s = 2 h 17 min; spacing of single-precision numbers there 2⁻¹⁰ s = 0.98 ms | IEEE 754, 24-bit significand |
| port.7 | rounding error 2⁻²⁴ = 6·10⁻⁸ | IEEE 754 |
| btb.7 | 5·10⁻⁴ rad = 0.029° | closed form |
| btb.8 | 1.4·10⁻⁴ / 5·10⁻⁴ = 0.28 | from des.4 |
| live.5 | mean of a chi-square variable with 2 degrees of freedom = 2 | closed form |
| time.3, time.4 | 168 MHz / 1 kHz = 168 000 cycles; 30 % = 50 400 cycles = 300 µs | closed form |
| time.5 | 2 · 6³ = 432 products; × 10 cycles = 4320 cycles = 26 µs | closed form; 10 cycles per pair is an assumption |
| time.10 | 600 s × 1 kHz = 600 000 | closed form |
| open.2 | g · sin 1° = 0.171 m/s²; ½ · 0.171 · 5² = 2.1 m | closed form; thrust equal to the weight, no air drag |
| des.4 | gyroscope noise over 2 min: 0.0028 °/√s · √120 s = 0.031° > 0.008° | closed form, datasheet noise density |
| live.6 | P(χ² > x) = exp(−x/2) with 2 degrees of freedom; 5 % at x = 5.99 | closed form |
| live.7 | noise 1.5 times larger: mean 2 · 1.5² = 4.5; P(> 6) = exp(−6/4.5) = 0.26 | closed form and simulation, innovation dominated by the measurement noise |
| time.1 | 200 °/s · 1 ms = 0.2° | closed form |
| time.2 | 1 % of 90° = 0.9° | closed form |
