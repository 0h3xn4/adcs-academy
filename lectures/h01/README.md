# h01: the hardware series

Nine videos of about 25 minutes for the drone track, one for each drone lab after
two that prepare them. The audience is the same as for the lectures: engineers, software
developers and master's students. The videos follow the same standard
(`lectures/pipeline/LECTURE_BRIEF.md`) and use the same narrator and the same slides
(`adcs_academy/lecture_pro.py`, with the drawings of the vehicle in
`adcs_academy/lecture_hardware.py`). All sources and the check: [sources.md](sources.md).

| id | title | lab | content |
|---|---|---|---|
| h01.L1 | Hardware architecture | before Module 2 | parts, interfaces, selection, sequence of the tests |
| h01.L2 | Safety concept and failsafes | before the first battery | hazards, inhibits, battery, kill switch, fault reactions, law |
| h01.L3 | IMU bring-up: interrupts and time stamps | Module 3 | sensor interface, configuration, interrupt, log format, axes, timing test |
| h01.L4 | IMU logging and Allan deviation | Module 4 | Allan deviation, long record, reading the curve, artefacts, confidence |
| h01.L5 | Gyro noise model | Module 5 | from the curve to the model of the filter, Monte Carlo comparison |
| h01.L6 | MEKF on a microcontroller | Module 6 | port to C, numerical precision, back-to-back test, execution time |
| h01.L7 | Attitude control on a test stand | Module 7 | rate loop, attitude loop, polarity test, first tethered hover |
| h01.L8 | Altitude control and landing | Module 9 | range sensor, altitude filter, campaign, descent, touchdown detection |
| h01.L9 | Autonomous hover | Module 10 | hardware in the loop, thrust curve, optical flow, fault reactions, flight against simulation |

Rules for this series:

- No code, no register values and no answers to the review questions of the labs. The videos
  explain the theory, the order of the steps, the acceptance criteria and typical errors. The lab text stays the reference.
- No footage of the real drone is needed. Pictures: drawn drone from the side and from above,
  block diagrams, the stands, curves from our own simulations. No photos of products.
- Every curve that looks like a measurement is marked "simulated" on the screen.
- Product pages, prices and rules change. They were read again on 26 December 2026, just before the
  videos were made. The guides in `hardware/` are the place for later changes.
