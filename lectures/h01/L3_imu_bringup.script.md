# h01.L3 IMU bring-up: interrupts and time stamps

## open | Introduction

[open.1 | normal | labs, Module 3, "Why this lab"]
This video covers the data path of the inertial measurement unit, from the sensor to a log file on the computer. The path delivers time stamped samples of the angular rate and the specific force at one kilohertz. It's the subject of the lab in Module three.

[open.2 | normal | labs, Module 3, "Why this lab"]
This data path stays in use until Module ten. The noise analysis, the attitude filter and the controllers all receive their data through it. An error that you leave in this layer appears later as a strange noise, as a filter divergence, or as a loss of stability, and it's then expensive to find.

[open.3 | normal | labs, Module 3, "Rules"]
We assume that you know the microcontroller at the level of a data sheet, and that you know what a gyroscope and an accelerometer measure. You write the firmware yourself, in C. The video therefore shows no code and no register values. It explains the architecture, the design decisions at each stage, and the evidence that a stage works.

[open.4 | normal | labs, Module 3, "Safety"]
The setup is a flight controller, a U S B cable and a computer. The battery stays disconnected, the speed controllers stay without power, and the propellers stay off. This lab therefore has no safety relevant hazard.

[open.5 | normal | - | pause]
The video has nine sections. It begins with the timing requirements, the toolchain, the interface to the sensor, and the sensor configuration. It continues with the interrupt and the time stamp, the packet format, and the sensor frame. The last two sections cover the timing analysis and the static check of the sensor.

[open.6 | key | labs, Module 3, "Acceptance criteria"]
After this video, you can derive the timing requirements of an inertial sensor and describe the path from the data ready signal to the log file. You can also design a packet format that detects lost data, and verify the sampling and the orientation of the sensor with a static test.

## req | 1 · Timing requirements

[req.1 | normal | Kok et al. 2017, §3.5, p. 26, Eq. (3.57)]
A gyroscope measures the angular rate, and the estimator needs the change of the attitude. For one sample, the increment is the rate, multiplied by the sampling interval. The interval is therefore a factor in the measurement, and its relative error has the same weight as a scale factor error of the sensor.

[req.2 | normal | Kok et al. 2017, §1.2, pp. 6–7, Fig. 1.6]
In inertial navigation, errors accumulate. A published experiment shows the order of magnitude. The data of a motionless smartphone were integrated for ten seconds. The computed orientation was wrong by a few degrees, and the computed position by several metres.

[req.3 | normal | -]
Two timing errors have to be distinguished. The first one is jitter, which is a variation of the time stamp by a few microseconds around the true instant. At a rate of three hundred degrees per second, an error of five microseconds corresponds to one point five millidegrees.

[req.4 | normal | -]
Jitter doesn't accumulate, as long as each interval is computed from the time stamps. The sum of the intervals is the last time stamp minus the first one, and all the errors in between cancel. What remains is a small error where the rate changes. Moderate jitter is therefore acceptable, if it's measured.

[req.5 | normal | -]
The second error is an undetected loss of samples. Assume that the software uses a constant interval of one millisecond, and one sample in ten is lost. A rotation of ninety degrees is then integrated to eighty one degrees. The error is proportional to the motion, so it looks like a scale factor error, and the filter can't distinguish the two.

[req.6 | key | -]
Two requirements follow. Every sample carries its own time stamp, taken as close as possible to the measurement. And every lost sample is detected and counted. A small known jitter is acceptable, and an unknown loss isn't.

## tool | 2 · Toolchain and first program

[tool.1 | normal | labs, Module 3, task 1]
The first program blinks a light emitting diode at one hertz. This is the smallest program that exercises the complete toolchain. It covers the compiler, the linker script, the start up code, the clock configuration, the pin assignment and the upload.

[tool.2 | normal | labs, Module 3, task 1]
The lab requires that a hardware timer generates the interval, and not a counting loop. A loop depends on the compiler optimisation, on the clock and on every interrupt. The timer depends on the clock only. So if you measure the period of the diode, for example over one minute, you verify the clock configuration as well.

[tool.3 | normal | STM32F405 datasheet, DS8626, §3.13; ArduPilot docs, "GOKU F405 HD 1-2S 12A ELRS AIO V2"]
The firmware is loaded over U S B. The microcontroller has a boot loader in its system memory, which was programmed at the factory. The boot button on the board selects it at power up. A defective application can't overwrite this boot loader, so the board remains recoverable.

[tool.4 | normal | labs, Module 3, "Safety"]
Before the first upload, save the firmware that was delivered with the board, or at least note its version. It's your reference configuration. If a sensor doesn't respond later, the original firmware shows whether the hardware is defective.

[tool.5 | plain | -]
The general rule behind this step is to change one unknown at a time. If the first program already used the sensor, a failure could have ten causes. The blinking diode removes most of them.

## spi | 3 · Interface to the sensor

[spi.1 | normal | labs, Module 3, task 2]
The sensor is connected through a serial peripheral interface, in short S P I. It uses four lines, namely a clock, one data line in each direction, and a chip select. The microcontroller generates the clock, and with each clock period, one bit moves in each direction.

[spi.2 | normal | ICM-42688-P datasheet, DS-000347, highlights]
The interface is fast. The sensor supports a clock of up to twenty four megahertz. A burst read of all axes takes about fifteen bytes, including the address. That's one hundred and twenty bits. At ten megahertz, the transfer takes twelve microseconds, so just over one percent of the sampling interval.

[spi.3 | normal | -]
Most problems at this stage come from three settings. They are the polarity and phase of the clock, the clock rate, and the timing of the chip select. A wrong phase is difficult to recognise, because the data aren't random. They're shifted by one bit, and look plausible at first sight.

[spi.4 | normal | labs, Module 3, task 2; ICM-42688-P datasheet, DS-000347, §14]
For that reason, the first access reads the identification register. Its name in the datasheet is who am I, and it contains a constant. If the value matches, then the wiring, the clock mode, the bit order and the device type are verified in a single step.

[spi.5 | normal | labs, Module 3, task 2]
If the value doesn't match, the firmware stops in a defined error state, and signals an error code with the diode. It doesn't continue with default values, and it doesn't repeat the access silently until it succeeds. An intermittent identification is a hardware or timing fault, and hiding it moves the fault into the flight.

[spi.6 | normal | labs, Module 3, task 2]
The identification proves only the read direction. A second test writes a configuration register and reads it back. If the value returns, the write direction works too, and the register bank is the one that you expected.

[spi.7 | key | -]
Verify the interface in two steps. Read a known constant, and then write a value and read it back. Any mismatch leads to a visible error state, and never to a silent continuation.

## conf | 4 · Sensor configuration

[conf.1 | normal | labs, Module 3, task 3; ICM-42688-P datasheet, DS-000347, §5.6]
Three parameters have to be selected. They are the output data rate, the measurement range, and the bandwidth of the filter on the chip. The output data rate is specified by the lab as one kilohertz, and this sensor supports it for the gyroscope and for the accelerometer.

[conf.2 | normal | ICM-42688-P datasheet, DS-000347, highlights]
The range of the gyroscope can be selected between about sixteen and two thousand degrees per second. The output word has sixteen bits in each case. So the range determines the quantisation step.

[conf.3 | normal | -]
The step follows from the range and the word length. Two thousand degrees per second, divided by two to the power of fifteen, gives a step of sixty one millidegrees per second. For the smallest range, the step is about half a millidegree per second. The ratio of the ranges is also the ratio of the steps.

[conf.4 | normal | ICM-42688-P datasheet, DS-000347, Table 1]
Whether the step matters is decided by a comparison with the noise. The noise density of this gyroscope is two point eight millidegrees per second per square root hertz. Multiplied by the square root of the noise bandwidth, that gives the standard deviation of one sample. If the step is much larger than this value, it hides the noise. If it's comparable or smaller, a finer step brings little.

[conf.5 | normal | -]
The lower limit of the range comes from the vehicle. If the true rate exceeds the range, the output saturates. A saturated signal is the more dangerous error, because it's smooth, and it looks valid. The design therefore starts with the maximum rate of the vehicle, adds a margin, and then checks the quantisation.

[conf.6 | normal | labs, Module 3, task 3]
The third parameter is the filter on the chip. It reduces the vibration of the motors before the sampling, and so it prevents aliasing. But a lower bandwidth means a larger group delay, and this delay enters the budget of the control loop.

[conf.7 | normal | -]
The delay can be estimated. A first order low pass delays slow signals by one divided by two pi times its bandwidth. At one hundred hertz, that's one point six milliseconds. At twenty five hertz, it's six point four. The filter on the chip can have a higher order, so take the actual delay from the datasheet.

[conf.8 | normal | labs, Module 3, task 3]
Document each setting with its reason and with the section of the datasheet. In a satellite project, this is the configuration baseline of the unit. Without it, nobody can interpret an old log file.

[conf.9 | key | -]
The range follows from the maximum rate of the vehicle, and it's checked against the noise. The bandwidth is a compromise between aliasing and delay. Each setting is recorded with its reason.

## irq | 5 · Interrupt and time stamp

[irq.1 | normal | labs, Module 3, tasks 3 and 4]
The sensor produces a new sample every millisecond, and there are two ways to detect it. With polling, the software reads a status flag in a loop. With an interrupt, the sensor changes the level of a line, and the hardware of the microcontroller calls a handler.

[irq.2 | normal | -]
The difference is the uncertainty in time. With polling, the detection is late by up to one period of the loop, and this period varies with the load. With an interrupt, the delay is determined by the hardware, as long as no other interrupt with the same or a higher priority is active.

[irq.3 | normal | Arm, "Beginner guide on interrupt latency"]
For the Cortex M four, the manufacturer specifies a latency of twelve clock cycles, under the condition that the memory has no wait states. At one hundred and sixty eight megahertz, that's about seventy nanoseconds. In practice, wait states of the flash memory add to it.

[irq.4 | normal | -]
A measured jitter of several microseconds therefore comes from the software. A second interrupt with the same priority delays the handler until it has finished. A section with disabled interrupts does the same. The U S B stack is a typical source of both. The jitter is a property of the priority scheme, and not of the processor.

[irq.5 | normal | labs, Module 3, task 4]
The time stamp comes from a hardware timer that counts at one megahertz and is never reset. In the handler, two actions are required. The timer value is latched, and the sample is read in a single burst. The lab prescribes the order, and it asks you to justify it in your report. The justification follows from the delays that lie between the two actions.

[irq.6 | normal | labs, Module 3, task 4; STM32F405 datasheet, DS8626, §2]
The width of the timer matters as well. A sixteen bit counter overflows after sixty five milliseconds, and a thirty two bit counter after seventy one minutes. The microcontroller offers both. With unsigned arithmetic, the difference of two values stays correct across one overflow. Across two overflows, it doesn't.

[irq.7 | normal | -]
A burst read has a second purpose besides speed. All axes must belong to the same sampling instant. If the axes are read one by one, the sensor may update its registers in between, and the sample then mixes two instants. Such a sample is wrong only during a motion, so a static test doesn't reveal it.

[irq.8 | key | labs, Module 3, task 4]
The data ready interrupt defines the instant. The handler stores the value of a free running timer, reads the complete sample in one burst, and returns. Everything else happens outside of the handler.

## pack | 6 · Packet format and logging

[pack.1 | normal | -]
The connection to the computer is a stream of bytes without structure. The receiver may start in the middle of a sample, a byte may be corrupted, or a whole sample may be missing. The packet format has to make each of these events visible.

[pack.2 | normal | labs, Module 3, task 5]
The format has five fields. Synchronisation bytes mark the beginning. A sequence counter increases by one with each packet. Then follow the time stamp and the raw values of the sensor. At the end, there's a cyclic redundancy check, a C R C. Telemetry packets of satellites use the same elements.

[pack.3 | normal | -]
Each field covers one failure. The synchronisation bytes solve the start in the middle of the stream. The sequence counter detects a missing packet. The C R C detects corrupted data. With sixteen bits, it detects every error burst of up to sixteen bits, and a random pattern passes with a probability of about one in sixty five thousand.

[pack.4 | normal | -]
The sensor data may contain the same bytes as the synchronisation pattern, so the receiver treats the pattern as a hypothesis only. A packet is accepted if the pattern, the length and the C R C agree. Otherwise, the receiver moves on by one byte, not by one packet, and searches again. A test with artificially corrupted data shows whether this logic works.

[pack.5 | normal | labs, Module 3, task 5]
Between the interrupt and the U S B transfer sits a ring buffer. The handler writes at one end, and the main loop reads at the other. That decouples the strict timing of the sensor from the irregular timing of the computer.

[pack.6 | normal | -]
The required size can be estimated. A packet of about twenty four bytes at one kilohertz produces twenty four kilobytes per second. If the operating system of the computer pauses the transfer for one hundred milliseconds, the buffer has to hold two point four kilobytes. A margin is added, because the longest pause isn't known.

[pack.7 | normal | labs, Module 3, task 5]
If the buffer overflows in spite of this, the firmware counts the lost packets, and it reports the number once per second in a status packet. A counter that reads zero is evidence, and a missing counter isn't.

[pack.8 | normal | labs, Module 3, task 6]
On the computer, a Python program checks the packets and stores the raw bytes unchanged. The conversion into radians per second and metres per second squared is a separate step. If a scale factor turns out to be wrong, the conversion is repeated, and the measurement remains valid.

[pack.9 | key | -]
The packet contains synchronisation, sequence counter, time stamp, raw data and C R C. The ring buffer is sized for the longest pause of the receiver, overflows are counted, and the raw data are archived without conversion.

## frame | 7 · Sensor frame and body frame

[frame.1 | normal | ICM-42688-P datasheet, DS-000347, pinout and axes drawing; labs, Module 3, task 7]
The sensor reports its values in its own frame, and the datasheet defines the axes. The orientation of the sensor on the board follows from the layout, and the orientation of the board follows from the assembly. The software needs the values in the body frame of the vehicle.

[frame.2 | normal | labs, Module 3, task 7]
The course uses a body frame with x forward, y to the right, and z down. The relation between the two frames is a direction cosine matrix, with the convention of Module one. It converts the components of a vector from the sensor frame into the body frame.

[frame.3 | normal | -]
For a sensor that is mounted in multiples of ninety degrees, each row and each column of this matrix contains a single entry, plus one or minus one. Its determinant must be plus one. A determinant of minus one describes a mirror image, and at least one sign is wrong. This check needs no hardware.

[frame.4 | normal | labs, Module 3, task 7]
The determinant alone isn't sufficient. There are twenty four orientations of this kind, all with a determinant of plus one. Only a measurement with a known reference can identify the right one. The reference is gravity, and the lab prescribes three static orientations, which are nose down, right side down, and upside down.

[frame.5 | normal | Kok et al. 2017, §2.3, p. 10, Eq. (2.3)]
An accelerometer measures the specific force, which is the acceleration without the contribution of gravity. At rest, that's the force of the support, divided by the mass. Its magnitude is about nine point eight metres per second squared, and it points upwards. This direction is a common source of sign errors.

[frame.6 | normal | labs, Module 3, task 7]
The expected axis and the expected sign are written down for each orientation before the measurement. If the result is interpreted afterwards, a plausible explanation can be found for any sign. With a prediction, the test can fail, and only a test that can fail has a value.

[frame.7 | key | -]
A matrix connects the sensor frame with the body frame. The determinant excludes mirror images, and three static orientations with a prediction identify the right one.

## tim | 8 · Timing analysis

[tim.1 | normal | labs, Module 3, task 8]
The acceptance test of the data path is a log of ten minutes with the board at rest. At one kilohertz, that's six hundred thousand samples.

[tim.2 | normal | labs, Module 3, task 8 and "Acceptance criteria"]
The first criterion is completeness. The sequence counter has no gap, and the overflow counter of the ring buffer is zero. The requirement is exactly zero, because the average loss rate isn't the point. A single loss shows that the design has no margin.

[tim.3 | normal | labs, Module 3, "Acceptance criteria"]
The second criterion is the jitter. The standard deviation of the interval must not exceed five microseconds, and no interval may differ by more than twenty percent from the mean.

[tim.4 | normal | -]
Two criteria are necessary, because the standard deviation hides rare events. Assume that one interval in one hundred thousand is late by one millisecond. This event alone causes a standard deviation of only three microseconds, so a test on the standard deviation could still pass. The histogram shows the event as a separate group. In a real time system, the worst case counts, and not the average.

[tim.5 | normal | -]
The position of such a group identifies its cause. A second peak at a fixed distance points to a competing interrupt with a constant run time. A long tail points to a section with disabled interrupts. Intervals of twice the nominal value point to a missed sample.

[tim.6 | normal | labs, Module 3, task 8; ICM-42688-P datasheet, DS-000347, §4.10]
The third result is the mean rate. It'll probably differ from one thousand hertz. The sensor uses its own oscillator, with a specified accuracy of about one percent, and the microcontroller uses another one. One percent corresponds to six seconds in ten minutes.

[tim.7 | normal | labs, Module 3, task 8]
The lab asks which of the two clocks you use as the reference, and why. The answer belongs in your report. Compare the specified accuracy of both oscillators, and consider that the computer offers a third, independent clock.

[tim.8 | key | labs, Module 3, "Acceptance criteria"]
The timing is accepted with a log of ten minutes, no lost sample, a standard deviation of at most five microseconds, and no interval outside of twenty percent. The evidence is the histogram, and not only the statistics.

## stat | 9 · Static check of the sensor

[stat.1 | normal | labs, Module 3, task 9]
The same log supports a first assessment of the sensor. The board is at rest, so the true angular rate is zero, apart from the rotation of the Earth. Everything else in the signal is an error.

[stat.2 | normal | Kok et al. 2017, §2.4, p. 12, Example 2.3]
The output of the gyroscope shows two components. One is the bias, which is a mean value that differs from zero. The other one is the noise, a random variation around it. The statistics of one axis are independent of those of the others, so report them per axis.

[stat.3 | normal | ICM-42688-P datasheet, DS-000347, §3.1, Table 1]
The datasheet specifies an initial offset of plus or minus half a degree per second. Integrated over one minute, that's an attitude error of thirty degrees. For comparison, the Earth rotates by a quarter of a degree per minute. So this gyroscope can't measure the rotation of the Earth directly.

[stat.4 | normal | labs, Module 3, "Acceptance criteria"; Vallado, 4th ed., p. 141, Eq. (3-12)]
For the accelerometer, compute the mean of each axis and the norm of the mean vector. The norm must agree with nine point eight one metres per second squared within two percent. The theoretical value varies from nine point seven eight at the equator to nine point eight three at the poles, so the variation of gravity is well inside this tolerance.

[stat.5 | normal | Kok et al. 2017, §2.4, p. 12, Example 2.3]
The mean values of the horizontal axes need a careful interpretation. A value there can be a bias of the sensor, or an inclination of the table. An inclination of one degree produces zero point one seven metres per second squared. A single static orientation can't separate the two.

[stat.6 | normal | Kok et al. 2017, §2.4, p. 12, Example 2.3]
The bias can be subtracted as a constant. That improves the result, but it doesn't solve the problem. In the published experiment, the bias had changed between the first and the last minute of one hour, although the device was at rest. Temperature and the internal noise processes move it. How fast it moves is the subject of the next lab.

[stat.7 | key | Kok et al. 2017, §2.4, p. 12, Example 2.3]
At rest, the gyroscope shows bias and noise, and the accelerometer shows the reaction to gravity. The norm verifies the scale factor. A constant correction removes the initial bias, but not its variation.

## recap | Summary

[recap.1 | normal | -]
The data path has five stages. The sensor signals a new sample. The handler latches the timer and reads all axes. The packet receives a sequence counter and a C R C. The ring buffer decouples the transfer, and the computer checks and archives the raw data.

[recap.2 | normal | -]
Each stage has its own evidence. The toolchain is verified by the blinking diode, the interface by the identification register, the transfer by the counters, the frame by three orientations, and the timing by the histogram.

[recap.3 | normal | -]
The requirement behind all stages is the same. An angular rate without a reliable time is no attitude information.

[recap.4 | plain | labs, Module 3, "Acceptance criteria"]
For the lab in Module three, read the acceptance criteria first, and plan backwards from there. The estimated effort is six to ten hours. Keep a log of the datasheet sections that you use.

[recap.5 | plain | -]
The next video uses this data path for a measurement of three hours at rest. From this measurement, we derive the noise parameters of your gyroscope, with the Allan deviation.
