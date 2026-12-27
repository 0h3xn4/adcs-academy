# t01.L2 NASA's core Flight System: claims table

Lecture: `L2_core_flight_system.py`, script: `L2_core_flight_system.script.md` (116 passages, 64 with a source).
Everything about the software is pinned to **cFS v7.0.1** (official release of 13 May 2026, commit 088b2fa).

NASA did not make, check or approve this lecture. It uses no NASA logo and no NASA picture. All drawings are our own.

**Gundy-Burlet 2015** = K. Gundy-Burlet, *The Use of Standards on the LADEE Mission*, NASA Ames, 2015, NTRS 20150022370 (pages of the PDF), https://ntrs.nasa.gov/citations/20150022370
**McComas et al. 2016** = D. McComas, J. Wilmot, A. Cudmore, *The Core Flight System (cFS) Community: Providing Low Cost Solutions for Small Spacecraft*, 30th Annual AIAA/USU Conference on Small Satellites, SSC16-IV-1, 2016, NTRS 20160010300 (printed pages), https://ntrs.nasa.gov/citations/20160010300
**McComas 2015** = D. McComas, *Lessons from 30 Years of Flight Software*, NASA Goddard, 2015, NTRS 20150019915 (slide numbers), https://ntrs.nasa.gov/citations/20150019915
**Cannon 2015** = H. Cannon, *Flight Software for the LADEE Mission*, Aerospace Control and Guidance Systems Committee Meeting #116, 2015, NTRS 20160000569 (slides), https://ntrs.nasa.gov/citations/20160000569
**cFS v7.0.1** = NASA and contributors, *core Flight System (cFS)*, version 7.0.1, 2026, Apache License 2.0, with the name of the file, https://github.com/nasa/cFS/tree/v7.0.1
**cFE Developer's Guide** = NASA Goddard, *cFE Application Developers Guide*, in cFS v7.0.1 (`cfe/docs/cFE Application Developers Guide.md`), https://github.com/nasa/cFE/tree/v7.0.1/docs
**cFE User's Guide** = NASA Goddard, *cFE User's Guide*, in cFS v7.0.1 (`cfe/docs/src/cfe_es.dox`, `cfe_sb.dox`), https://github.com/nasa/cFE/tree/v7.0.1/docs/src
**STM32F405 datasheet** = STMicroelectronics, *STM32F405xx STM32F407xx datasheet*, DS8626 Rev 12, https://www.st.com/resource/en/datasheet/stm32f405rg.pdf
**t01.L2 verification** = our own runs on the real cFS v7.0.1 on Linux, see `L2_core_flight_system.verification.md`.

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | LADEE, launched in September 2013. Right after activation, the fault management shut down all reaction wheels. | Gundy-Burlet 2015, pp. 1, 3 |
| open.3 | A flag was read as an error flag, but it was a warning flag. The cause was a misread interface document. | Gundy-Burlet 2015, p. 3 |
| open.4 | The fault management table was updated to ignore the flag, and the attitude system returned to normal. | Gundy-Burlet 2015, p. 3 |
| open.6 | LADEE's software was built on cFE and cFS. The state estimator, the attitude controller and the limit checker are applications on it (Figure 3). | Gundy-Burlet 2015, pp. 2, 6 |
| open.7 | The source is published under the Apache License 2.0 and builds on a normal computer. | cFS v7.0.1, README, LICENSE |
| why.2 | The applications of a mission: commands, telemetry, files, memory, limits, scheduler, health. Start with a script file. | McComas et al. 2016, pp. 3, 4 |
| why.3 | "Clone and own": copy the software of earlier missions and change it. | McComas et al. 2016, p. 1 |
| why.5 | Little was saved, because the changes were not controlled and spread. The recipe is our own picture. | McComas 2015, pp. 45, 48 |
| why.6 | New hardware or a new operating system changed the whole software. Changes went through tests, documents and all other products. | McComas 2015, pp. 45, 48 |
| why.7 | A team of engineers analysed the missions of a decade and looked for common and variable parts. | McComas et al. 2016, p. 1 |
| why.8 | LRO, launched in 2009, is the first mission with the cFE on the time line. The interface of the cFE is unchanged since that launch (written in 2016). | McComas 2015, p. 69; McComas et al. 2016, p. 2 |
| why.9 | For a mission like GPM: 49 years of work for one person from scratch, about 2 with the cFS. An estimate with a cost model, by the makers of the cFS. | McComas et al. 2016, p. 4 |
| layers.2 | Four layers. The lowest one holds the operating system and the board support package. | McComas et al. 2016, p. 2 |
| layers.3 | OSAL and PSP give an interface that is independent of the operating system and the hardware. | McComas et al. 2016, pp. 2, 3 |
| layers.4 | The cFE and its five services: Executive, Software Bus, Event, Table, Time. | cFE Developer's Guide, §1.2 |
| layers.5 | Applications are components in the top layer. The comparison with apps on a phone is in the paper. | McComas et al. 2016, pp. 2, 3 |
| layers.7 | Applications can be developed independently of the platform. | McComas et al. 2016, pp. 2, 3 |
| layers.8 | The folders `osal/src/os` and `psp/fsw` hold versions for Linux (POSIX), VxWorks and RTEMS (and for QNX). | cFS v7.0.1, psp and osal |
| layers.9 | The start script: a text file with one line for each app: file, entry point, name, priority, stack size, action after an exception. | cFE User's Guide, Executive Services |
| bus.3 | Applications send packets without regard to where they go, and receive the messages that they have subscribed to. The newspaper is our own picture. | cFE Developer's Guide, §6 |
| bus.4 | Messages are identified and routed with a Message ID. The bus finds the receivers in its routing table. | cFE Developer's Guide, §6.1.1, §6.1.3 |
| bus.5 | Pipes are queues for messages. An application creates its pipe and subscribes to messages. | cFE Developer's Guide, §6.1.2, §6.3 |
| bus.6 | The primary header holds the stream id, the sequence count and the length. The secondary header of telemetry holds the time. | cFS v7.0.1, ccsds_hdr.h |
| bus.10 | Our satellite: one axis, 12 kg m², steady torque 0.01 N m. | t01.L2 verification |
| bus.11 | Our loop runs at 10 Hz. Median of the time from the measurement to the torque: 0.08 to 0.13 ms. | t01.L2 verification |
| full.1 | The bus limits how many messages may be in a pipe. | cFE Developer's Guide, §6.1.2.1 |
| full.2 | Two limits: pipe depth and message limit. The default of the message limit is four. | cFE Developer's Guide, §6.1.2.1; cFE User's Guide, Software Bus |
| full.5 | Slow logger, 30 s: 60 messages read, 217 lost. The controller lost none. | t01.L2 verification |
| full.6 | Messages beyond the limit are rejected for this pipe, other pipes are served normally, and the bus sends an event. | cFE Developer's Guide, §6.1.2.1; cFE User's Guide, Software Bus |
| full.8 | The message in work was 1.9 s old. | t01.L2 verification |
| full.9 | A full pipe leads to an event, not to an answer for the sender. | cFE User's Guide, Software Bus |
| full.10 | Sequence count and time are in the headers. | cFS v7.0.1, ccsds_hdr.h |
| app.2 | The shape of an app: initialise (pipe, subscriptions, table), then a loop that waits for a message. | cFS v7.0.1, sample_app.c |
| app.4 | An application can wait for a message on its pipe, without an end or with a time limit. | cFE Developer's Guide, §6.1.2 |
| app.5 | A scheduler app sends the messages that wake up the others, from a table. | cFS v7.0.1, sch_lab; McComas et al. 2016, p. 4 |
| app.6 | One cycle of our demo. | t01.L2 verification |
| app.8 | LADEE: models in Simulink, C code generated from them, and an interface layer written by hand to the cFE. Estimator, attitude controller and actuator manager are separate applications. | Cannon 2015; Gundy-Burlet 2015, pp. 2, 6 |
| tables.3 | Tables hold parameters that may change during a mission. Attitude control gains are one of the examples. | cFE Developer's Guide, §8, §8.1.1 |
| tables.5 | Each table has an active and an inactive image. | cFE Developer's Guide, §8.1.2 |
| tables.6 | Load into the inactive image, validate, activate. The table can only be exchanged when the application has released its address. | cFE Developer's Guide, §8.1.4, §8.1.6, §8.3.2 |
| tables.7 | The application registers a function that checks the values. | cFE Developer's Guide, §8.1.6, §8.4.1 |
| tables.8 | Our wrong table: the gain of the rate is negative. | t01.L2 verification |
| tables.9 | Event 81: "Cannot activate table, Inactive image not Validated". | t01.L2 verification |
| tables.10 | Turn rates 1.07 and 0.50 deg/s with the two tables. | t01.L2 verification |
| tables.11 | Event 100: "Load already in progress". | t01.L2 verification |
| tables.12 | After a restart, the values from the file were in use again. | t01.L2 verification |
| crash.2 | Restart of one application by command: it is stopped, its resources are released, and it is loaded again. | cFE User's Guide, Executive Services |
| crash.4 | 6.2 s in our run. The scan runs once a second (1,000 ms), the kill timeout is 5 scans. Both are configuration values. | t01.L2 verification; cFS v7.0.1, cfe_es_apps.c |
| crash.5 | Drift of 0.91° during the restart. | t01.L2 verification |
| crash.7 | The Critical Data Store: a small memory that survives a reset. The application copies its data into it from time to time. | cFE Developer's Guide, §5.10.3 |
| crash.8 | Without the store, the restarted controller turned the satellite from 10° to 0°. | t01.L2 verification |
| crash.10 | Division by zero: only the controller was restarted, back after 7.2 s, both values restored. The exception is caught by the PSP and handled as the start script says. | t01.L2 verification; cFS v7.0.1, cfe_psp_exception.c |
| crash.12 | A write to address zero ended the whole process. On Linux, all applications are threads of one process. | t01.L2 verification; cFE User's Guide, Executive Services |
| crash.13 | Processor reset keeps the store, power-on reset clears it. After a maximum number of processor resets, a power-on reset follows (2 in the configuration of this release). | cFE Developer's Guide, §5.10.3; cFE User's Guide, Executive Services |
| guard.2 | Limit Checker (LC) and Stored Command (SC). | cFS v7.0.1, LC and SC |
| guard.4 | Watchpoints say what to compare, actionpoints say when to act and which command list to start. | cFS v7.0.1, LC |
| guard.7 | 1 N m s after 100 s, then the command list started, and the angle stayed within 0.5°. | t01.L2 verification |
| guard.8 | "RTS 003 Command Failed Checksum: RTS Stopped". | t01.L2 verification |
| guard.9 | The state after a power-on reset is "disabled" by default. An actionpoint becomes passive after it has started its list. | cFS v7.0.1, lc_action.c, lc_internal_cfg.h |
| guard.10 | LADEE again: a rule in the fault management table and its update. | Gundy-Burlet 2015, pp. 3, 6 |
| limits.2 | "This bundle has not been fully verified as an operational system, and is provided as a starting point vs an end product." Verification is the responsibility of the mission. | cFS v7.0.1, README |
| limits.3 | The release only has versions of command ingest and telemetry output for the lab, over a network (UDP). Users write their own for flight. | McComas et al. 2016, p. 5 |
| limits.4 | 197 of the 198 test programs passed. The last one needs IPv6. | t01.L2 verification |
| limits.7 | GPM: the cFS is 42 % of the lines (without the operating system) and uses about 35 % of a memory bank of 2 MB. STM32F405: up to 1 Mbyte of flash memory. | McComas et al. 2016, p. 4; STM32F405 datasheet, p. 1 |
| recap.5 | The start file and the messages on the screen. | cFS v7.0.1, README |

## Numbers measured or computed for the lecture

| where | numbers | second way |
|---|---|---|
| tables.8 | the turn rate with the wrong sign grows: 12 kg m², gain 8.4, torque limit 0.1 N m | computed in the lecture file only, a sketch of the danger. This table never flew, not even in our simulation. |
| tables.10 | angle 0° to 20° and back, one sample per second | a second model of the loop in the lecture file: largest difference below 0.1° |
| crash.5, crash.8, crash.9 | angle around the restart, with and without the store | the same model: below 0.1° and 0.25° |
| guard.7 | momentum of the wheel | the same model: below 0.002 N m s. Torque times time: 0.01 N m · 100 s = 1 N m s |
| full.10 | counter 7 to 9, times 14.3 and 12.4 | an example, not measured |
| bus.6 | number 950, counter 7, length 36, time 12.3 | an example of a header. 950 is the hexadecimal Message ID 0x0950 of our demo |
| recap.6 | Basilisk is made by the AVS Lab, University of Colorado Boulder | https://avslab.github.io/basilisk/ |

## Not shown on purpose

The lecture doesn't show the formula of a controller, its gains as a rule, or C code. The numbers in the table of gains (3.0, 8.4, 0.3) belong only to our demo satellite. Module 6, 7 and 10 ask the student to find gains and to write such code themselves.

## Limits of the demo

It ran on a normal Linux computer and not on a space computer, so the times are not times of a satellite. One axis, no sensor noise, no flexible parts. The steady torque is larger than on a real satellite of this size. The "magnetic coils" that unload the wheel are only a torque in the model.
