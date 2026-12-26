# h01.L1 Meet the drone: claims table

Script: `L1_meet_the_drone.script.md` (92 passages, 55 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The whoop weighs about 50 g with battery | hardware guide, "Why a small whoop" |
| open.4 | The learner writes the firmware on the flight controller: drivers, estimator, controllers, mode logic, logging | hardware guide, "Principle: you write the flight code, not the motor code" |
| open.5 | The drone track runs beside the course modules; labs exist for Modules 3, 4, 5, 6, 7, 9 and 10 | hardware guide, "Status" |
| small.2 | A quadcopter has the same GNC chain as a lander: IMU, estimator, cascaded control, allocation, guidance | hardware guide, "Why a small whoop" |
| small.3 | It is unstable without control, so bugs show at once | hardware guide, "Why a small whoop" |
| small.4 | The Mars helicopter used a laser rangefinder and a camera; it flew autonomously, piloted by onboard systems | Grip et al. 2018, p. 4; JPL news, 19 April 2021 |
| small.5 | The earlier plan was a 5-inch quad, kit €1,000–1,300. That its props can hurt badly is the reason for the change to ducted props | hardware guide, "Why a small whoop" |
| small.6 | 75 mm whoop with ducted props; wheelbase of the Meteor75 Pro about 81 mm | hardware guide, "Why a small whoop"; BetaFPV, Meteor75 Pro product page |
| small.7 | Ducts protect props, people and furniture | hardware guide, "Bill of materials" |
| small.9 | Limits: a few grams of payload, 3–4 min per pack, magnetometer close to motor currents | hardware guide, "Why a small whoop" |
| small.10 | Same chain, cheap, unstable | hardware guide, "Why a small whoop" |
| line.5 | IMU at a 1 kHz output data rate | labs, Module 3, task 3 |
| brain.1 | AIO flight controller of about 5 g with MCU, IMU, log flash, receiver and ESC | hardware guide, "Bill of materials" |
| brain.2 | STM32F405; up to 168 MHz | hardware guide, "Bill of materials"; ArduPilot docs, "GOKU F405 HD 1-2S 12A ELRS AIO V2" |
| brain.3 | Cortex-M4 core with a single-precision FPU | STM32F405 datasheet, DS8626, §2 and §3.1 |
| brain.4 | 3-axis gyroscope and 3-axis accelerometer in one package | ICM-42688-P datasheet, DS-000347, highlights and §4.7 |
| brain.5 | 8 MB log flash on the board | hardware guide, "Bill of materials" |
| brain.6 | Built-in ELRS receiver | hardware guide, "Bill of materials" |
| brain.7 | The ESC drives the motor from the command of the flight controller | PX4 Guide, "Basic Concepts", ESCs & Motors |
| brain.8 | Question to the next passage | hardware guide, "Principle: you write the flight code, not the motor code" |
| brain.9 | The ESC keeps its stock firmware (Bluejay or BLHeli_S) | hardware guide, "Principle: you write the flight code, not the motor code" |
| brain.10 | 16-bit frame: 11 bits throttle, 1 bit telemetry request, 4 bits checksum | Betaflight docs, "DShot"; ArduPilot docs, "DShot ESCs" |
| brain.11 | The DShot value 0 means disarmed (stop) | Betaflight docs, "DShot" |
| muscle.1 | The first two digits of the motor size are the stator width in mm, the last two its height | GetFPV, "All About Multirotor Drone FPV Motors" |
| muscle.2 | KV = revolutions per minute per volt without a load | GetFPV, "All About Multirotor Drone FPV Motors" |
| muscle.5 | 1102 14000 KV is listed for a 2S quad. The page of the 1S Meteor75 Pro named 21000 KV when it was read (December 2026); the hardware guide still says 22000 KV | hardware guide, "Bill of materials"; BetaFPV, Meteor75 Pro product page |
| muscle.6 | 45 mm 3-blade props, two sets, "you will break them" | hardware guide, "Bill of materials" |
| muscle.7 | Two pairs of counter-rotating rotors; a swapped prop is not found with props off | m07.L5; hardware guide, "Test stands before free flight" |
| muscle.8 | 4 × 1S 580 mAh | hardware guide, "Bill of materials" |
| muscle.10 | About 30 g without and about 50 g with battery | hardware guide, "Why a small whoop"; BetaFPV, Meteor75 Pro product page |
| senses.2 | Gravity leaves the rotation about the vertical free; QMC5883L breakout, about €4 | M&C §5.1, p. 184; hardware guide, "Bill of materials" |
| senses.3 | A magnetometer measures the sum of all local fields, also those of currents and of magnetic parts | M&C §4.5, p. 136 |
| senses.5 | Dipole field falls with the third power of the distance; mount far from the battery lead, calibrate with the battery fitted | labs, Module 6, "Magnetometer"; M&C §4.5, p. 136 |
| senses.6 | VL53L0X: infrared time-of-flight laser sensor, class 1; 0.08–2 m in the Matek module | hardware guide, "Bill of materials"; ST VL53L0X datasheet, DS11555, p. 1 |
| senses.8 | A downward camera sees the motion of the ground | PX4 Guide, "Optical Flow" |
| senses.10 | Flow gives an angle, the distance sensor makes it a speed. Mass 2 g: Matek page | PX4 Guide, "Optical Flow" |
| senses.11 | More than 60 lux; lens more than 2 cm above the ground at the start | Matek 3901-L0X product page |
| hand.1 | The RC link is non-negotiable | hardware guide, "Bill of materials" |
| hand.2 | 2-position switch as kill switch; "No kill switch, no test" | hardware guide, "Bill of materials"; labs, Module 7, "Safety rules" |
| hand.5 | Radio and receiver bind with the same major version and the same regulatory domain | ExpressLRS docs, "Binding" and "Firmware Options" |
| hand.6 | EU-LBT hardware and firmware; 100 mW limit at 2.4 GHz | hardware guide, "Rules in Germany"; ExpressLRS docs, "Firmware Options" |
| shop.1 | About €375 plus shipping | hardware guide, "Bill of materials" |
| shop.2 | Researched on 9 December 2026 from search-engine snapshots | buying guide, "How reliable is this?" |
| shop.4 | Buy the ICM42688 version, not the MPU6000 version, and the one with the ELRS receiver: the shop sells the board also without it | buying guide, "Before you order", point 1 |
| shop.5 | Check the KV; 1.5 mm shaft | buying guide, "Before you order", point 3; hardware guide, "Bill of materials" |
| shop.6 | The Matek 3901-L0X needs 4.5–5.5 V | buying guide, "Before you order", point 2; Matek 3901-L0X product page |
| shop.7 | EU domain on both sides; LiHV cells 4.35 V need a charger with LiHV | buying guide, "Before you order", points 4 and 8 |
| shop.8 | GY-271 boards carry an HMC5883L or a QMC5883L; the registers differ | hardware guide, "When each part is needed"; buying guide, "Before you order", point 6 |
| shop.9 | Question to the next passage | hardware guide, "When each part is needed" |
| shop.10 | Nothing to buy before Module 2; parts per module. The maker marks the Matek 3901-L0X as "EOL" (end of life), read on 26 December 2026 | hardware guide, "When each part is needed"; buying guide, "Before you order", point 9; Matek 3901-L0X product page |
| path.1 | Five stages from the bench to free flight | hardware guide, "Test stands before free flight" |
| path.2 | Bench with props off, then the 1-DOF hinge stand | hardware guide, "Test stands before free flight" |
| path.3 | 3-DOF ball joint, tethered hover, then free flight | hardware guide, "Test stands before free flight" |
| path.4 | Tests of the Mars helicopter on a force sensor, on a gimbal and on a swing arm before free flight | Grip et al. 2018, §VIII, p. 14 |
| path.7 | The five stages | hardware guide, "Test stands before free flight" |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| line.5 | a blink of 0.1 to 0.4 s contains 100 to 400 samples at 1 kHz | common value of a blink, order of magnitude only |
| muscle.3 | 14000 × 3.8 = 53 200 rpm = 887 turns per second | closed form |
| muscle.9 | 580 mAh in 4 min = 8.7 A | closed form |
| senses.7 | 2 m / c = 6.7 ns | closed form |
