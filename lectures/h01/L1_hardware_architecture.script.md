# h01.L1 Hardware architecture

## open | Introduction

[open.1 | normal | hardware guide, "Why a small whoop"]
This video describes the hardware architecture of the drone project. It's the first of nine videos on the hardware track of the course. The goal of the track is to bring your own guidance, navigation and control software onto a real vehicle, a quadrotor with a mass of about fifty grams, and to test it step by step up to an autonomous hover and landing.

[open.2 | normal | hardware guide, "Principle: you write the flight code, not the motor code"]
The flight software is yours from end to end. You write the sensor drivers, the state estimator, the controllers, the mode logic and the logging. No autopilot stack runs underneath. That makes the project small enough to understand completely, and realistic enough to show the problems that a simulation hides.

[open.3 | normal | hardware guide, "Status"]
The second video covers the safety concept. The remaining seven follow the drone labs, from the first sensor data in Module three to the autonomous hover in Module ten. This one provides the basis for all of them, which is the set of components, their interfaces and the timing of the signal chain.

[open.4 | normal | - | pause]
We assume that you know feedback loops, basic electronics and embedded software. The estimation and control theory comes from the course modules and isn't repeated. The subject here is what the hardware does to that theory, through delay, noise, limited precision and limited power.

[open.5 | normal | - | pause]
The video has nine sections. We justify the choice of the vehicle, and follow the signal chain and its timing. Then we go through the flight controller, the speed controllers, and the propulsion with the battery. The additional sensors and the radio link complete the vehicle. The last two sections cover the procurement and the test sequence.

[open.6 | key | -]
After this video, you can draw the signal chain from the sensors to the propellers, state the rate and the latency of each link, name the limits of each component, and check an order for variants that don't work together.

## why | 1 · Choice of the test vehicle

[why.1 | normal | hardware guide, "Why a small whoop"]
The course is about spacecraft, and the test vehicle is a quadrotor, because it's the cheapest vehicle with six degrees of freedom that has the control architecture of a lander. An inertial measurement unit feeds an attitude estimator. The estimator feeds a cascade of an attitude loop and a rate loop. An allocator distributes force and torque to the actuators, and a guidance law commands altitude and descent.

[why.2 | normal | hardware guide, "Why a small whoop"]
A quadrotor is also unstable without control. A sign error, a wrong time stamp or an unmodelled delay doesn't appear as a small residual in a plot. It leads to a loss of control within a fraction of a second. For verification this is an advantage, because errors in the software can't remain hidden.

[why.3 | normal | Grip et al. 2018, p. 4; JPL news, 19 April 2021]
There's also a flight precedent. Ingenuity, the Mars helicopter, combined an inertial measurement unit with a laser altimeter and a downward camera, and flew without a pilot in the loop. Our sensor set follows the same concept, and the published papers on its guidance and control are a reference throughout this series.

[why.4 | normal | hardware guide, "Why a small whoop"; BetaFPV, Meteor75 Pro product page]
The specific class is a ducted seventy five millimetre frame, usually sold as a whoop. The motors are about eighty millimetres apart on the diagonal. An earlier version of this project used a five inch quadrotor. The price was more than a thousand euros, and its open propellers can cause serious injuries. The control problem is the same, and the risk is much lower.

[why.5 | normal | hardware guide, "Why a small whoop"]
The small size has three consequences for the design. The payload is limited to a few grams, and the endurance is three to four minutes per battery. The third one concerns the magnetometer, which sits within centimetres of conductors that carry several amperes. It drives a large part of the calibration work in Module six.

[why.6 | key | hardware guide, "Why a small whoop"]
The vehicle has the control architecture of a lander, it is unstable in open loop, and its small mass keeps the risk manageable. The price is payload, endurance and magnetic cleanliness.

## chain | 2 · Signal chain and timing

[chain.1 | normal | -]
We start with the architecture as a block diagram. The sensors are on the left. One microcontroller in the middle runs the estimator and the controllers. On the right, the electronic speed controllers drive four motors, and the vehicle dynamics close the loop.

[chain.2 | normal | labs, Module 3, task 3]
The inertial measurement unit sets the pace. We run it at an output data rate of one kilohertz, and its data ready interrupt triggers the processing. That leaves a budget of one millisecond for everything that has to happen in each cycle.

[chain.3 | normal | hardware guide, "Bill of materials"; STM32F405 product page]
The processor runs at up to one hundred and sixty eight megahertz, so one cycle of the control loop corresponds to at most one hundred and sixty eight thousand clock cycles. Reading the sensor, propagating the filter, running two control loops, mixing and logging have to fit into this budget, with margin.

[chain.4 | normal | -]
The delay between measurement and actuation is more important than the average load. A pure time delay reduces the phase in proportion to the frequency. It therefore costs phase margin, and it limits the bandwidth that the rate loop can reach.

[chain.5 | normal | -]
As a numerical example, take a rate loop with a crossover at one hundred radians per second, and a total delay of five milliseconds. The product is zero point five radians. That corresponds to almost twenty nine degrees of phase margin, before the motor dynamics are even considered.

[chain.6 | normal | -]
Some of the contributions are fixed by the hardware. The motor and the propeller have a time constant that is a property of the parts. The sampling, the on chip filter of the sensor, the computation time and the transmission of the motor command are design decisions. In Module seven, you measure the sum of all of them, and compare it with the value in your simulation.

[chain.7 | plain | -]
The same two criteria apply to every component that follows. We ask what information it adds to the loop, and how much delay and uncertainty it adds with it.

## fc | 3 · Flight controller

[fc.1 | normal | hardware guide, "Bill of materials"]
The central component is an all in one flight controller with a mass of about five grams. It combines five functions on one board, which are the microcontroller, the inertial measurement unit, a flash memory for logs, the radio receiver, and a speed controller for four motors.

[fc.2 | normal | hardware guide, "Bill of materials"; STM32F405 product page]
The microcontroller is an S T M thirty two F four oh five, with an Arm Cortex M four core. It has up to one megabyte of flash and one hundred and ninety two kilobytes of main memory. That's generous for an attitude filter with six states, and far too little for a Linux system or a large flight software framework.

[fc.3 | normal | STM32F405 product page]
Its floating point unit works in single precision. Double precision is possible, but the compiler has to emulate it in software, which costs many times more cycles. So the numeric type of your filter is a real design decision, and Module six checks its effect against a double precision reference.

[fc.4 | normal | ICM-42688-P datasheet, DS-000347, highlights and §4.7; ICM-42688-P datasheet, DS-000347, §2]
The inertial measurement unit is the I C M four two six eight eight P, from T D K. It combines a three axis gyroscope and a three axis accelerometer in one package. The gyroscope range can be set from about fifteen up to two thousand degrees per second, and the accelerometer range from two up to sixteen g.

[fc.5 | normal | ICM-42688-P datasheet, DS-000347, Table 1]
Two numbers in its data sheet matter for the estimator. The rate noise density is two point eight millidegrees per second per root hertz. And the zero rate output changes by up to five millidegrees per second for each degree of temperature.

[fc.6 | normal | -]
The second number has a direct consequence. If the board warms up by ten degrees after power on, the bias can move by zero point zero five degrees per second. Integrated without correction, that's three degrees of attitude error per minute. The bias therefore has to be a state of the filter, and not a constant that is measured once.

[fc.7 | normal | hardware guide, "Bill of materials"]
The flash memory has eight megabytes, and in flight, it's your only complete record. The radio link is too slow for full rate data. A sample with a time stamp, six raw values, a counter and a checksum takes about twenty bytes. At one kilohertz, the memory is full after less than seven minutes. That's longer than a flight, but you have to plan what you log.

[fc.8 | normal | hardware guide, "Bill of materials"]
One limitation affects the development process. The small boards of this class have no documented debug pads. The firmware is loaded over U S B, and most of the diagnosis relies on logs, counters and a status L E D. To step through code with a debugger, develop the drivers on a separate evaluation board first.

[fc.9 | key | -]
The flight controller combines a single precision microcontroller, a consumer grade inertial sensor, eight megabytes of flash memory, the receiver and the motor drivers. Its limits are numeric precision, bias drift with temperature, and restricted debugging.

## esc | 4 · Speed controllers and DShot

[esc.1 | normal | PX4 Guide, "Basic Concepts", ESCs & Motors]
The motors are brushless, so an electronic circuit has to commutate them. This is the function of the electronic speed controller, the E S C. It takes a throttle command from the flight controller, and it switches the three motor phases at the right rotor angle.

[esc.2 | normal | hardware guide, "Principle: you write the flight code, not the motor code"]
The speed controller is the one place where you don't write the firmware. It keeps the software that it was delivered with. Motor commutation is a field of its own, and it isn't part of guidance, navigation and control. The boundary of your system is the digital command.

[esc.3 | normal | Betaflight docs, "DShot"; ArduPilot docs, "DShot ESCs"]
The protocol at this interface is called D shot. A frame has sixteen bits. Eleven bits carry the throttle value, one bit requests telemetry, and four bits are a checksum. If the checksum is wrong, the speed controller can discard the frame instead of acting on it.

[esc.4 | normal | Betaflight docs, "DShot"]
The number in the name is the bit rate. At six hundred kilobits per second, one bit takes one point six seven microseconds, and a complete frame about twenty seven microseconds. Compared with a control period of one millisecond, the transmission delay is negligible.

[esc.5 | normal | PX4 Guide, "DShot ESCs"]
An older interface encodes the throttle as the width of an analogue pulse. That needs a calibration for each speed controller, and it has no error detection. A digital protocol removes both problems, and it makes the command reproducible from one motor to the next.

[esc.6 | normal | Betaflight docs, "DShot"]
One detail is relevant for safety. The value zero doesn't mean minimum speed, it means disarmed. The values from one to forty seven are reserved for commands, and the throttle range starts at forty eight. An off by one error at the low end is therefore not a small thrust error, but a different message.

[esc.7 | normal | labs, Module 7, "Safety rules"]
The throttle command controls neither thrust nor torque nor speed directly. To first order, it sets a share of the battery voltage across the motor. The resulting speed depends on the load and on the battery, and the thrust depends on the speed. As the battery discharges, the same command produces less thrust. The relation is therefore measured, and the lab asks you to record the battery voltage with every run.

[esc.8 | key | -]
The interface between your software and the propulsion is a sixteen bit frame with a checksum. Zero means disarmed. The command is not a thrust, so the mapping from command to thrust needs its own measurement.

## prop | 5 · Motors, propellers and battery

[prop.1 | normal | GetFPV, "All About Multirotor Drone FPV Motors"]
The motor designation encodes the stator. One one oh two means a stator diameter of eleven millimetres and a height of two millimetres. The second important parameter is the velocity constant, K V, which gives the speed without load in revolutions per minute for each volt.

[prop.2 | normal | -]
Consider a variant with a K V of fourteen thousand on a single lithium cell at three point eight volts. The speed without load is fifty three thousand two hundred revolutions per minute, or almost nine hundred revolutions per second. With a propeller, the motor stays well below that.

[prop.3 | normal | hardware guide, "Bill of materials"; BetaFPV, Meteor75 Pro product page]
The same mechanical motor is sold with very different values of K V. The variant with fourteen thousand is listed for a vehicle with two cells in series. The manufacturer's own vehicle with one cell uses about twenty one thousand. With too low a value, the maximum thrust on one cell drops, and the control authority drops with it.

[prop.4 | normal | -]
The required thrust follows from the mass. At fifty grams, the weight is about zero point four nine newtons, so each motor carries zero point one two newtons in hover. A controller needs headroom above that for every correction. Measure the maximum thrust of one motor before you fix the limits in your allocator.

[prop.5 | normal | m07.L5; hardware guide, "Test stands before free flight"]
The propellers have three blades and a diameter of forty five millimetres. Two rotate clockwise and two counter clockwise, so their reaction torques cancel in hover, and the difference controls yaw. The two directions need different propellers. A swapped propeller pushes air upwards, and a test without propellers does not detect this.

[prop.6 | normal | hardware guide, "Bill of materials"]
The battery is one lithium polymer cell with a capacity of five hundred and eighty milliampere hours. If a flight empties it in four minutes, the average current is eight point seven amperes. In relation to the capacity, that's a discharge rate of fifteen.

[prop.7 | normal | -]
At this rate, the internal resistance matters. Assume twenty milliohms for the cell and the connector together. Eight point seven amperes then cost about zero point one seven volts, and short current peaks cost more. This sag appears in your data as a loss of thrust, and in the worst case as a reset of the microcontroller.

[prop.8 | normal | hardware guide, "Why a small whoop"; BetaFPV, Meteor75 Pro product page]
The battery is also the heaviest single component. The vehicle weighs about thirty grams without it, and about fifty with it. Moving it by five millimetres moves the centre of mass by two millimetres. The front and rear motors then run at different speeds in hover, and the integrator of the controller has to compensate for it.

[prop.9 | key | -]
Match the K V to the number of cells, measure thrust instead of assuming it, and fix the battery in a reproducible position. Voltage and centre of mass both enter your plant model.

## sens | 6 · Additional sensors

[sens.1 | normal | M&C §5.1, p. 184]
With gyroscopes and accelerometers alone, the state isn't fully observable. Gravity gives a reference for roll and pitch. A rotation about the vertical doesn't change the gravity vector in the body frame, so the heading remains unobservable. Height and horizontal position have no reference at all.

[sens.2 | normal | hardware guide, "Bill of materials"]
Three additional sensors close these gaps. A magnetometer provides the heading from Module six on. A laser range sensor provides the height, and an optical flow sensor provides the horizontal velocity, both from Module nine on.

[sens.3 | normal | M&C §4.5, p. 136; M&C §11.1, p. 405]
The magnetometer measures the sum of all fields at its location. We want the field of the Earth, which is a few tens of microteslas. Currents in the wires and magnetic material in the motors add to it. On a satellite, the sensor would sit on a boom. Here, the available distance is a few centimetres.

[sens.4 | normal | -]
The disturbance can be estimated. A long straight wire with nine amperes, at a distance of three centimetres, produces a field of sixty microteslas. That's as large as the field of the Earth itself. The supply and the return wire partly cancel if they run close together, so the routing of the battery cable has a direct effect on the heading.

[sens.5 | normal | labs, Module 6, "Magnetometer"; M&C §4.5, p. 136]
The field of a magnetic dipole decreases with the third power of the distance, so twice the distance reduces it by a factor of eight. Mount the magnetometer on top of the canopy, as far from the battery cable as the frame allows, and calibrate it on the complete vehicle with the battery fitted.

[sens.6 | normal | hardware guide, "Bill of materials"; ST VL53L0X datasheet, DS11555, p. 1]
The range sensor measures the time of flight of an infrared laser pulse. The laser belongs to class one, which is safe for the eyes. In our module, the usable range is from eight centimetres to two metres. For one metre of height, the light travels for six point seven nanoseconds. A resolution of one centimetre corresponds to sixty seven picoseconds.

[sens.7 | normal | PX4 Guide, "Optical Flow"]
The flow sensor is a small camera that tracks the motion of the ground texture. Its output is an angular rate, not a velocity. To get a velocity, you subtract the rotation of the vehicle, which comes from the gyroscope, and you multiply by the height, which comes from the range sensor.

[sens.8 | normal | -]
The velocity inherits the relative error of the height. If the height is wrong by five percent, the velocity is wrong by five percent. The errors aren't independent, because the same height also drives the altitude loop. The three sensors have to be treated as one measurement system, with common time stamps.

[sens.9 | normal | Matek 3901-L0X product page]
Range and flow come in one module with a mass of two grams. The manufacturer states two operating conditions. The scene needs an illumination of more than sixty lux, and the lens needs a distance of more than two centimetres to the ground at take off, which affects the mounting.

[sens.10 | key | -]
The magnetometer makes heading observable, but it needs a careful layout and a calibration on the complete vehicle. The range sensor makes height observable, and together with the gyroscope, it turns optical flow into a velocity.

## link | 7 · Radio link and kill switch

[link.1 | normal | hardware guide, "Bill of materials"; labs, Module 7, "Safety rules"]
The vehicle flies autonomously, but the remote control is still a mandatory component. It carries the kill switch, a switch with two positions that stops all four motors. The rule for every session is that no test takes place without a working kill switch.

[link.2 | normal | -]
The flight software can also stop the motors, but it is the item under test. A safety function must not depend on the logic whose failure it has to cover. Here, the separation is limited, because the receiver sits on the same board, and your firmware reads it. Keep the path from the switch to the disarm command as short as possible, and test it at the beginning of every session.

[link.3 | normal | ExpressLRS docs, "Binding" and "Firmware Options"]
The link uses the ExpressLRS protocol. The transmitter and the receiver have to be bound to each other. That works only if both run the same major firmware version and the same regulatory domain. If the pair doesn't bind, check these two settings first.

[link.4 | normal | hardware guide, "Rules in Germany"; ExpressLRS docs, "Firmware Options"]
The regulatory domain is also a legal requirement. In the European Union, a transmitter in the two point four gigahertz band has to listen before it transmits, and the power is limited to one hundred milliwatts. Look for the designation E U L B T on both sides. A device for another region may work technically, but you may not operate it here.

[link.5 | key | -]
The remote control is a safety component. Keep the path from the switch to the motors short, test it before every session, and buy the European version.

## buy | 8 · Procurement checks

[buy.1 | normal | hardware guide, "Bill of materials"; buying guide, "How reliable is this?"]
The complete kit, including tools and test stands, costs about three hundred and seventy five euros plus shipping. The buying guide in the course lists sources and prices as of December twenty twenty six. Prices, stock and product variants change, so verify each item on the page of the shop.

[buy.2 | normal | buying guide, "Before you order", point 1]
Five interface checks prevent most mistakes. The first one is the variant of the flight controller. The labs are written for the I C M four two six eight eight, but the same board is also sold with an older sensor, the M P U six thousand. It's also sold with and without the radio receiver, and you need the version with the receiver.

[buy.3 | normal | buying guide, "Before you order", point 3; hardware guide, "Bill of materials"]
The second check concerns the propulsion. The K V has to match a single cell, and the bore of the propeller has to match the motor shaft of one point five millimetres.

[buy.4 | normal | buying guide, "Before you order", point 2; Matek 3901-L0X product page]
The third check is the supply voltage of the sensor module. It needs four point five to five point five volts, and a single cell delivers less than that over most of its discharge. The module has to run from the regulated five volt output of the flight controller. Confirm in the pin diagram that this output is available.

[buy.5 | normal | buying guide, "Before you order", points 4 and 8]
The fourth check is the radio domain, on the transmitter and on the receiver. The fifth one is the charger. The cells are high voltage lithium polymer cells with an end of charge voltage of four point three five volts, instead of four point two, and the charger has to support that type explicitly.

[buy.6 | normal | hardware guide, "When each part is needed"; buying guide, "Before you order", point 6]
One more check applies on delivery. The common magnetometer board exists with two different chips, whose register maps aren't compatible. Read the marking on the chip before you write the driver.

[buy.7 | normal | hardware guide, "When each part is needed"; buying guide, "Before you order", point 9; Matek 3901-L0X product page]
The parts aren't needed at the same time. Modules three to five need only the flight controller and a U S B cable. The magnetometer follows in Module six, the propulsion, the radio and the test stands in Module seven, and the range and flow module in Module nine. There's one exception. The manufacturer has marked the range and flow module as end of life, so buy it early if you plan to complete the series.

[buy.8 | key | -]
Check the sensor variant and the receiver, the K V and the shaft, the five volt supply, the radio domain, and the charge voltage. For the first three labs, one board and one cable are sufficient.

## plan | 9 · Test sequence

[plan.1 | normal | hardware guide, "Test stands before free flight"]
The vehicle isn't assembled and then flown. The test campaign has five stages, and each stage releases only a few additional degrees of freedom.

[plan.2 | normal | hardware guide, "Test stands before free flight"]
Stage one is the bench, without propellers and powered over U S B. Drivers, logging, the estimator and the timing are verified there. Stage two is a hinge with one rotational degree of freedom, for the roll loop. Stage three is a ball joint with three rotational degrees of freedom and no translation.

[plan.3 | normal | hardware guide, "Test stands before free flight"]
Stage four is a tethered hover indoors, with all six degrees of freedom but a limited range. Stage five is free flight, and it's permitted only when the previous stages have met their acceptance criteria.

[plan.4 | normal | Grip et al. 2018, §VIII, p. 14]
The team of the Mars helicopter used the same principle. Before free flight, the vehicle was mounted on a force and torque sensor, then on a gimbal, and then on a swing arm. Each configuration isolated one part of the dynamics, so that it could be identified and compared with the model.

[plan.5 | normal | -]
The technical benefit is fault isolation. In free flight, a sensor misalignment, a wrong mixer sign, an unstable gain and a swapped propeller all end in the same way, in a crash after less than a second. On the hinge, only one loop is active, the test can be repeated, and the log is long enough for an analysis.

[plan.6 | key | hardware guide, "Test stands before free flight"]
The sequence is bench, hinge, ball joint, tether and free flight. Each stage has acceptance criteria, and each one validates a part of the model that the next stage relies on.

## recap | Summary

[recap.1 | normal | -]
The architecture is a chain of sensors, one microcontroller, speed controllers and four motors. The inertial sensor sets the pace at one kilohertz. The total delay in the chain limits the bandwidth that you can achieve.

[recap.2 | normal | -]
The main limitations are known in advance. They are single precision arithmetic, a bias that drifts with temperature, thrust that depends on the battery voltage, and a magnetometer close to strong currents. Each of them returns in one of the labs.

[recap.3 | normal | -]
Range, flow and gyroscope together provide the horizontal velocity. The remote control is a safety component. The test sequence adds degrees of freedom only after the previous stage has passed.

[recap.4 | plain | -]
As preparation, read the bill of materials in the hardware guide. For each item, write down its interface, its supply voltage, its rate, and the failure that you'd see if it were missing or wrong. That list is a good start for your own interface document.

[recap.5 | plain | -]
The next video covers the safety concept. It goes through the hazards of propellers and lithium batteries, the inhibits and failsafes that have to be in place before the first powered test, and the legal framework in Germany.
