# h01.L3 IMU bring-up: interrupts and time stamps: claims table

Script: `L3_imu_bringup.script.md` (84 passages, 50 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Firmware of the learner streams time-stamped IMU samples at 1 kHz into a log | labs, Module 3, "Why this lab" |
| open.2 | The data path is used until Module 10 | labs, Module 3, "Why this lab" |
| open.3 | The learner writes the firmware in C; vendor start-up code is allowed | labs, Module 3, "Rules" |
| open.4 | USB power only, no battery, propellers off | labs, Module 3, "Safety" |
| open.5 | The acceptance list | labs, Module 3, "Acceptance criteria" |
| req.1 | Attitude increment = rate × sampling time | Kok et al. 2017, §3.5, p. 26, Eq. (3.57) |
| req.2 | Phone at rest: after 10 s the orientation is off by a few degrees and the position by several metres | Kok et al. 2017, §1.2, pp. 6–7, Fig. 1.6 |
| tool.1 | First program: LED at 1 Hz | labs, Module 3, task 1 |
| tool.2 | From a hardware timer, not from a busy loop | labs, Module 3, task 1 |
| tool.3 | Boot loader in system memory (USB DFU); boot button on the board | STM32F405 datasheet, DS8626, §3.13; ArduPilot docs, "GOKU F405 HD 1-2S 12A ELRS AIO V2" |
| tool.4 | Save the stock firmware or note its version | labs, Module 3, "Safety" |
| spi.1 | The IMU is connected over SPI | labs, Module 3, task 2 |
| spi.2 | SPI clock up to 24 MHz | ICM-42688-P datasheet, DS-000347, highlights |
| spi.4 | WHO_AM_I register with a fixed value | labs, Module 3, task 2; ICM-42688-P datasheet, DS-000347, §14 |
| spi.5 | Question to the next passage | labs, Module 3, task 2 |
| spi.6 | Stop with a clear error code (LED pattern) if the value is wrong | labs, Module 3, task 2 |
| spi.7 | Write and read back a configuration register | labs, Module 3, task 2 |
| conf.1 | Rate, full-scale range and on-chip filter are chosen; output data rates of gyro and accelerometer include 1 kHz | labs, Module 3, task 3; ICM-42688-P datasheet, DS-000347, §5.6 |
| conf.2 | Full-scale ranges ±15.6 to ±2000 °/s, 16-bit output | ICM-42688-P datasheet, DS-000347, highlights |
| conf.5 | Rate noise spectral density 0.0028 °/s/√Hz | ICM-42688-P datasheet, DS-000347, Table 1 |
| conf.7 | Choose the on-chip filter with a reason | labs, Module 3, task 3 |
| conf.9 | Write down the setting, the reason and the datasheet section | labs, Module 3, task 3 |
| irq.1 | Data-ready interrupt | labs, Module 3, tasks 3 and 4 |
| irq.3 | Interrupt latency of the Cortex-M4: 12 cycles with zero wait state memory | Arm, "Beginner guide on interrupt latency" |
| irq.6 | 1 MHz free-running timer; latch it and read the sample in one burst; the reason for the order stays open because the learner has to explain it | labs, Module 3, task 4 |
| irq.7 | 32-bit timer if possible; the F405 has two 32-bit timers | labs, Module 3, task 4; STM32F405 datasheet, DS8626, §2 |
| irq.9 | Same | labs, Module 3, task 4 |
| pack.2 | Sync bytes, counter, time stamp, data, CRC | labs, Module 3, task 5 |
| pack.6 | Ring buffer between the interrupt and the main loop | labs, Module 3, task 5 |
| pack.8 | Count overruns, status packet once per second | labs, Module 3, task 5 |
| pack.9 | Raw file first, SI units in a separate step | labs, Module 3, task 6 |
| frame.1 | Axes drawing in the datasheet, mounting on the board | ICM-42688-P datasheet, DS-000347, pinout and axes drawing; labs, Module 3, task 7 |
| frame.2 | X forward, y right, z down; passive DCM from sensor to body components | labs, Module 3, task 7 |
| frame.5 | Tilt tests: nose down, right side down, upside down | labs, Module 3, task 7 |
| frame.6 | The accelerometer measures the specific force | Kok et al. 2017, §2.3, p. 10, Eq. (2.3) |
| frame.7 | Expected body axis and sign for each tilt test | labs, Module 3, task 7 |
| tim.1 | 10 min log on a still desk | labs, Module 3, task 8 |
| tim.2 | Zero lost sequence numbers, zero overruns | labs, Module 3, task 8 and "Acceptance criteria" |
| tim.3 | Jitter (1σ) at most 5 µs, no interval outside ±20 % of the mean | labs, Module 3, "Acceptance criteria" |
| tim.7 | Clock ratio; internal clock of the IMU accurate to about 1 % | labs, Module 3, task 8; ICM-42688-P datasheet, DS-000347, §4.10 |
| tim.8 | Left open: the learner has to state the reference clock | labs, Module 3, task 8 |
| tim.9 | Same criteria | labs, Module 3, "Acceptance criteria" |
| stat.1 | Static sanity check from the same log | labs, Module 3, task 9 |
| stat.2 | At rest: noise around a bias | Kok et al. 2017, §2.4, p. 12, Example 2.3 |
| stat.3 | Initial zero-rate offset ±0.5 °/s | ICM-42688-P datasheet, DS-000347, §3.1, Table 1 |
| stat.4 | 9.780 m/s² at the equator, 9.832 m/s² at the poles; the lab allows 2 % | labs, Module 3, "Acceptance criteria"; Vallado, 4th ed., p. 141, Eq. (3-12) |
| stat.5 | At rest the accelerometer measures mainly gravity; bias and tilt can't be separated | Kok et al. 2017, §2.4, p. 12, Example 2.3 |
| stat.7 | The bias of the phone changed between the first and the last minute of an hour | Kok et al. 2017, §2.4, p. 12, Example 2.3 |
| stat.8 | Summary | Kok et al. 2017, §2.4, p. 12, Example 2.3 |
| recap.4 | 6 to 10 h | labs, Module 3, "Acceptance criteria" |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| req.3 | 300 °/s × 5 µs = 0.0015° | closed form |
| req.6 | one sample in ten lost: 81° instead of 90° | closed form |
| spi.2 | 15 bytes = 120 bits; 12 µs at 10 MHz | closed form; 14 data bytes and one address byte |
| conf.3 | 2000 / 2¹⁵ = 0.061 °/s; 15.625 / 2¹⁵ = 0.00048 °/s | closed form |
| conf.8 | 1 / (2π · 100 Hz) = 1.6 ms; 25 Hz: 6.4 ms | group delay of a first-order low pass at low frequency |
| irq.3 | 12 / 168 MHz = 71 ns | closed form |
| irq.7 | 2¹⁶ µs = 65.5 ms; 2³² µs = 71.6 min | closed form |
| pack.3 | 2⁻¹⁶ = 1 / 65 536; bursts up to 16 bits | properties of a 16-bit CRC |
| pack.7 | 24 bytes × 1 kHz = 24 kB/s; 100 ms: 2.4 kB | closed form; packet size and pause are examples |
| frame.5 | 24 rotations that map the axes onto themselves | count of signed permutation matrices with determinant +1 |
| tim.1, tim.7 | 600 000 samples; 1 % of 600 s = 6 s | closed form |
| tim.5 | √10⁻⁵ × 1 ms = 3.2 µs | closed form |
| stat.3 | 0.5 °/s × 60 s = 30°; Earth 360° / 86 164 s = 0.25° per minute | closed form |
| stat.5 | 9.81 · sin 1° = 0.17 m/s² | closed form |
