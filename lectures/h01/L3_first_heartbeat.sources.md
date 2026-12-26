# h01.L3 The first heartbeat: claims table

Script: `L3_first_heartbeat.script.md` (92 passages, 51 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | A phone at rest; its inertial data are integrated | Kok et al. 2017, §1.2, pp. 6–7, Fig. 1.6 |
| open.2 | After 10 s the orientation is off by a few degrees and the position by several metres | Kok et al. 2017, §1.2, pp. 6–7, Fig. 1.6 |
| open.4 | Data path from sensor to log, used until Module 10 | labs, Module 3, "Why this lab" |
| open.5 | Props off, USB power only, no LiPo | labs, Module 3, "Safety" |
| open.6 | The learner writes the firmware; vendor start-up code is allowed | labs, Module 3, "Rules" |
| open.7 | The acceptance list | labs, Module 3, "Acceptance criteria" |
| time.4 | Attitude increment = rate × sampling time | Kok et al. 2017, §3.5, p. 26, Eq. (3.57) |
| time.8 | Same | Kok et al. 2017, §3.5, p. 26, Eq. (3.57) |
| alive.1 | LED at 1 Hz | labs, Module 3, task 1 |
| alive.4 | From a hardware timer, not from a busy loop | labs, Module 3, task 1 |
| alive.5 | Boot loader in system memory (USB DFU); boot button on the board | STM32F405 datasheet, DS8626, §3.13; ArduPilot docs, "GOKU F405 HD 1-2S 12A ELRS AIO V2" |
| alive.6 | Save the stock firmware or note its version | labs, Module 3, "Safety" |
| talk.1 | The IMU is connected over SPI | labs, Module 3, task 2 |
| talk.5 | WHO_AM_I register with a fixed value | labs, Module 3, task 2; ICM-42688-P datasheet, DS-000347, §14 |
| talk.7 | Stop with an LED error code | labs, Module 3, task 2 |
| talk.8 | Write and read back a configuration register | labs, Module 3, task 2 |
| setup.1 | Rate, full-scale range, on-chip filter | labs, Module 3, task 3 |
| setup.2 | Output data rates of gyro and accelerometer include 1 kHz | ICM-42688-P datasheet, DS-000347, §5.6 |
| setup.3 | Full-scale ranges ±15.6 to ±2000 °/s | ICM-42688-P datasheet, DS-000347, highlights |
| setup.7 | Choose the on-chip filter with a reason | labs, Module 3, task 3 |
| setup.8 | Write down the setting, the reason and the datasheet section | labs, Module 3, task 3 |
| bell.3 | Data-ready interrupt | labs, Module 3, tasks 3 and 4 |
| bell.5 | Latch the timer first, then a burst read of all axes | labs, Module 3, task 4 |
| bell.6 | Question of the lab write-up | labs, Module 3, task 4 |
| bell.7 | Left open: the learner has to explain it | labs, Module 3, task 4 |
| bell.8 | Free-running timer at 1 MHz, 32-bit if possible; the F405 has two 32-bit timers | labs, Module 3, task 4; STM32F405 datasheet, DS8626, §2 |
| pack.3 | Sync bytes, counter, time stamp, data, CRC | labs, Module 3, task 5 |
| pack.7 | Ring buffer between the interrupt and the main loop | labs, Module 3, task 5 |
| pack.8 | Count overruns, status packet once per second | labs, Module 3, task 5 |
| pack.9 | Raw file first, SI units in a separate step | labs, Module 3, task 6 |
| axes.1 | The sensor-to-body frame has to be found | labs, Module 3, task 7 |
| axes.2 | Axes drawing in the datasheet, mounting on the board | ICM-42688-P datasheet, DS-000347, pinout and axes drawing; labs, Module 3, task 7 |
| axes.3 | X forward, y right, z down; passive DCM from sensor to body components | labs, Module 3, task 7 |
| axes.5 | Verify with three tilt tests | labs, Module 3, task 7 |
| axes.6 | The accelerometer measures the specific force | Kok et al. 2017, §2.3, p. 10, Eq. (2.3) |
| axes.7 | Nose down, right side down, upside down | labs, Module 3, task 7 |
| ten.1 | 10 min log on a still desk | labs, Module 3, task 8 |
| ten.2 | Zero lost sequence numbers, zero overruns | labs, Module 3, task 8 and "Acceptance criteria" |
| ten.3 | Jitter (1σ) at most 5 µs | labs, Module 3, "Acceptance criteria" |
| ten.6 | Clock ratio; internal clock of the IMU accurate to about 1 % | labs, Module 3, task 8; ICM-42688-P datasheet, DS-000347, §4.10 |
| ten.8 | Question of the lab write-up | labs, Module 3, task 8 |
| ten.9 | Left open: the learner has to state the reference clock | labs, Module 3, "Acceptance criteria" |
| ten.10 | Same criteria | labs, Module 3, "Acceptance criteria" |
| still.1 | Static sanity check from the same log | labs, Module 3, task 9 |
| still.2 | At rest: noise around a bias | Kok et al. 2017, §2.4, p. 12, Example 2.3 |
| still.3 | Initial zero-rate offset ±0.5 °/s | ICM-42688-P datasheet, DS-000347, §3.1, Table 1 |
| still.5 | At rest the accelerometer measures mainly gravity; bias and tilt cannot be separated | Kok et al. 2017, §2.4, p. 12, Example 2.3 |
| still.6 | 9.780 m/s² at the equator, 9.832 m/s² at the poles; the lab allows 2 % | labs, Module 3, "Acceptance criteria"; Vallado, 4th ed., p. 141, Eq. (3-12) |
| still.8 | The bias of the phone changed between the first and the last minute of an hour | Kok et al. 2017, §2.4, p. 12, Example 2.3 |
| still.9 | Summary | Kok et al. 2017, §2.4, p. 12, Example 2.3 |
| recap.4 | 6–10 h | labs, Module 3, "Acceptance criteria" |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| time.5, time.7 | 300 °/s × 1 ms = 0.3°; one sample in ten lost: 81° instead of 90° | closed form |
| bell.8 | 2³² µs = 71.6 min; 2¹⁶ µs = 65.5 ms | closed form |
| ten.1, ten.7 | 600 s × 1 kHz = 600 000; 1 % of 600 s = 6 s | closed form |
| still.4 | 0.5 °/s × 60 s = 30° | closed form |
