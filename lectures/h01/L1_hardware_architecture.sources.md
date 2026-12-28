# h01.L1 Hardware architecture: claims table

Script: `L1_hardware_architecture.script.md` (85 passages, 53 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | A 75 mm ducted quadrotor with a mass of about 50 g is the test vehicle of the course | hardware guide, "Why a small whoop" |
| open.2 | The learner writes the drivers, estimator, controllers, mode logic and logging; no autopilot stack runs underneath | hardware guide, "Principle: you write the flight code, not the motor code" |
| open.3 | Labs exist for Modules 3, 4, 5, 6, 7, 9 and 10 | hardware guide, "Status" |
| why.2 | A quadrotor has the same GNC chain as a lander: IMU, attitude estimator, cascaded control, allocation, guidance | hardware guide, "Why a small whoop" |
| why.3 | It is unstable without control, so errors in signs, time stamps and delays show at once | hardware guide, "Why a small whoop" |
| why.4 | The Mars helicopter used an IMU, a laser altimeter and a downward camera, and flew without a pilot in the loop | Grip et al. 2018, p. 4; JPL news, 19 April 2021 |
| why.5 | 75 mm ducted frame; wheelbase of the Meteor75 Pro about 81 mm; the earlier plan was a 5-inch quad with a kit of €1,000 to €1,300, changed because of the injury risk | hardware guide, "Why a small whoop"; BetaFPV, Meteor75 Pro product page |
| why.6 | Payload of a few grams, 3 to 4 min per pack, magnetometer close to the motor currents | hardware guide, "Why a small whoop" |
| why.7 | Same architecture, unstable, manageable risk | hardware guide, "Why a small whoop" |
| chain.2 | IMU at an output data rate of 1 kHz with a data ready interrupt | labs, Module 3, task 3 |
| chain.3 | STM32F405 at 168 MHz | hardware guide, "Bill of materials"; STM32F405 product page |
| fc.1 | All-in-one board of about 5 g with MCU, IMU, log flash, receiver and ESC | hardware guide, "Bill of materials" |
| fc.2 | STM32F405: Cortex-M4 at 168 MHz, up to 1 MB of flash, 192 KB of SRAM (plus 4 KB of backup SRAM) | hardware guide, "Bill of materials"; STM32F405 product page |
| fc.3 | The FPU of the STM32F405 is single precision | STM32F405 product page |
| fc.4 | Three-axis gyroscope and accelerometer; ranges from ±15.625 to ±2000 °/s and from ±2 to ±16 g | ICM-42688-P datasheet, DS-000347, highlights and §4.7; ICM-42688-P datasheet, DS-000347, §2 |
| fc.5 | Rate noise spectral density 0.0028 °/s/√Hz; zero-rate output change over temperature ±0.005 °/s/°C | ICM-42688-P datasheet, DS-000347, Table 1 |
| fc.7 | 8 MB of flash memory for logs | hardware guide, "Bill of materials" |
| fc.8 | The debug pads of the board are not documented; firmware over USB; step debugging on a separate evaluation board | hardware guide, "Bill of materials" |
| esc.1 | The ESC drives the brushless motor from the command of the flight controller | PX4 Guide, "Basic Concepts", ESCs & Motors |
| esc.2 | The ESC keeps its stock firmware (Bluejay or BLHeli_S) | hardware guide, "Principle: you write the flight code, not the motor code" |
| esc.3 | 16-bit frame: 11 bits of throttle, 1 bit telemetry request, 4 bits checksum | Betaflight docs, "DShot"; ArduPilot docs, "DShot ESCs" |
| esc.4 | DShot600: 1.67 µs per bit | Betaflight docs, "DShot" |
| esc.5 | DShot needs no calibration, has a checksum and a shorter latency than PWM | PX4 Guide, "DShot ESCs" |
| esc.6 | 0 is disarmed, 1 to 47 are reserved for commands, 48 to 2047 are throttle values | Betaflight docs, "DShot" |
| esc.8 | The thrust per command changes with the battery voltage: log the voltage | labs, Module 7, "Safety rules" |
| prop.1 | The first two digits of the motor size are the stator diameter, the last two the stator height in mm; KV is the no-load speed per volt | GetFPV, "All About Multirotor Drone FPV Motors" |
| prop.3 | 1102 with 14000 KV is listed for two cells; the page of the Meteor75 Pro (one cell) names 21000 KV (read in December 2026) | hardware guide, "Bill of materials"; BetaFPV, Meteor75 Pro product page |
| prop.5 | 45 mm three-blade propellers, two pairs of counter-rotating rotors; a swapped propeller is not found without propellers | m07.L5; hardware guide, "Test stands before free flight" |
| prop.6 | 4 packs with one cell of 580 mAh | hardware guide, "Bill of materials" |
| prop.8 | About 30 g without and about 50 g with the battery | hardware guide, "Why a small whoop"; BetaFPV, Meteor75 Pro product page |
| sens.1 | A single vector measurement (gravity) leaves the rotation about this vector undetermined | M&C §5.1, p. 184 |
| sens.2 | Magnetometer for Module 6, range and flow sensor for Module 9 | hardware guide, "Bill of materials" |
| sens.3 | A magnetometer measures the sum of all local fields; on spacecraft it is often on a boom. The field of the Earth is a few tens of microteslas at the surface | M&C §4.5, p. 136; M&C §11.1, p. 405 |
| sens.5 | A dipole field falls with the third power of the distance; mount the sensor far from the battery lead and calibrate it on the complete vehicle | labs, Module 6, "Magnetometer"; M&C §4.5, p. 136 |
| sens.6 | VL53L0X: infrared time-of-flight sensor, laser class 1; 8 cm to 2 m in the Matek module | hardware guide, "Bill of materials"; ST VL53L0X datasheet, DS11555, p. 1 |
| sens.7 | Flow gives an angular rate; with the rotation removed and the distance it becomes a velocity | PX4 Guide, "Optical Flow" |
| sens.10 | Mass 2 g; more than 60 lux; lens more than 2 cm above the ground at the start | Matek 3901-L0X product page |
| link.1 | The radio link with a kill switch is mandatory: "No kill switch, no test" | hardware guide, "Bill of materials"; labs, Module 7, "Safety rules" |
| link.4 | Transmitter and receiver bind with the same major version and the same regulatory domain | ExpressLRS docs, "Binding" and "Firmware Options" |
| link.5 | EU-LBT hardware and firmware, 100 mW at 2.4 GHz | hardware guide, "Rules in Germany"; ExpressLRS docs, "Firmware Options" |
| buy.1 | About €375 plus shipping; prices were researched on 9 December 2026 | hardware guide, "Bill of materials"; buying guide, "How reliable is this?" |
| buy.2 | Order the ICM42688 version, not the MPU6000 version, and the one with the receiver | buying guide, "Before you order", point 1 |
| buy.3 | KV suited to one cell; 1.5 mm shaft and propeller bore | buying guide, "Before you order", point 3; hardware guide, "Bill of materials" |
| buy.4 | The Matek 3901-L0X needs 4.5 to 5.5 V | buying guide, "Before you order", point 2; Matek 3901-L0X product page |
| buy.5 | EU domain on both sides; high voltage cells end at 4.35 V and need a suitable charger setting | buying guide, "Before you order", points 4 and 8 |
| buy.6 | GY-271 boards carry an HMC5883L or a QMC5883L with different registers | hardware guide, "When each part is needed"; buying guide, "Before you order", point 6 |
| buy.7 | Question to the next passage | hardware guide, "When each part is needed" |
| buy.8 | Parts per module; the maker marks the Matek 3901-L0X as end of life (read on 26 December 2026) | hardware guide, "When each part is needed"; buying guide, "Before you order", point 9; Matek 3901-L0X product page |
| plan.1 | Five stages from the bench to free flight | hardware guide, "Test stands before free flight" |
| plan.2 | Bench without propellers, then the 1-DOF hinge stand, then the 3-DOF ball joint | hardware guide, "Test stands before free flight" |
| plan.3 | Tethered hover, then free flight after the stand tests pass their criteria | hardware guide, "Test stands before free flight" |
| plan.4 | Tests of the Mars helicopter on a force and torque sensor, on a gimbal and on a swing arm before free flight | Grip et al. 2018, §VIII, p. 14 |
| plan.7 | The stages and their criteria | hardware guide, "Test stands before free flight" |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| chain.3 | 168 MHz × 1 ms = 168 000 cycles | closed form |
| chain.5 | 100 rad/s × 5 ms = 0.5 rad = 28.6° | closed form, example values |
| fc.6 | 0.005 °/s/°C × 10 °C = 0.05 °/s = 3° per minute | closed form; the 10 °C are an example |
| fc.7 | 8 MB / (20 bytes × 1 kHz) = 7.0 min (6.99 with 8 × 2²⁰ bytes) | closed form; 20 bytes per sample is an estimate |
| esc.4 | 16 × 1.67 µs = 26.7 µs | closed form |
| prop.2 | 14 000 × 3.8 = 53 200 rpm = 887 revolutions per second | closed form |
| prop.4 | 0.050 kg × 9.81 m/s² = 0.49 N, 0.12 N per motor | closed form |
| prop.6 | 580 mAh in 4 min = 8.7 A = 15 C | closed form |
| prop.7 | 8.7 A × 20 mΩ = 0.17 V | closed form; the resistance is an assumption |
| prop.8 | 5 mm × 20 g / 50 g = 2 mm | closed form |
| sens.4 | 9 A at 3 cm: 60 µT | field of a long straight wire |
| sens.6 | 1 m: 6.7 ns; 1 cm: 67 ps (round trip) | closed form |
