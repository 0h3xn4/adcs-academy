# t01.L2 NASA's core Flight System: verification

Date: 2026-12-27. Lecture: `L2_core_flight_system.py` with `L2_core_flight_system.script.md`.

| check | how | result |
|---|---|---|
| sources | The cited pages, sections and source files were read again next to the narration and the pictures. | all cited passages confirmed |
| software | cFS v7.0.1 (088b2fa) was built from its source and run on Linux. Our own apps, tables and commands were added, and its own code was not changed. | see the runs below |
| numbers | `verification/t01/lecture_check.py` in a private repository reads the raw logs again. It imports nothing from the lecture. | all checks passed |
| curves | The lecture file holds a second model of the control loop and compares it with the stored samples each time it runs. | below 0.1° (0.25° for the run without the store), 0.002 N m s |

Limit of this check: the writer of the lecture also did this check. It was not done by a second person.

## The runs

Our satellite: one axis, 12 kg m², steady torque 0.01 N m, torque of the wheel up to 0.1 N m, 10 steps per second. The app of the wheel sets the torque to zero when no command has arrived for 0.5 s.
The satellite, the controller and the slow logger are three apps of our own. The scheduler, the Limit Checker and the Stored Command app are the ones of the release, with our tables.

| run | what we did | what happened |
|---|---|---|
| A | turn to 20°, then a table with a negative gain, then a good table with half the turn rate, then back to 0° | the check of the app refused the first table, event 81 "Cannot activate table, Inactive image not Validated"; turn rates 1.07 and 0.50 deg/s |
| A2 | the good table directly after the refused one | event 100 "Load already in progress" |
| B1 | restart of the controller by command | complete 6.2 s after the command; drift 0.91°; target and disturbance came back from the Critical Data Store |
| B2 | the same, controller built without the store | the satellite turned from 10° to 0°, no error message |
| C1 | division by zero in the controller, start file says "restart this app" | only this app was restarted, back after 7.2 s |
| C2 | write to address zero in the controller | the whole process ended (signal 11) |
| C3 | division by zero, start file says "processor reset" | processor reset, "count not reached (0/2)" |
| D, D2 | an app that needs 0.5 s for each message, 10 messages a second | after 30 s: 60 read, 217 lost, the message in work was 1.9 s old; the controller lost none |
| E | no command, the steady torque fills the wheel | 1 N m s after 100 s, three samples, command list 3, momentum back to zero; angle at most 0.5° |
| E2 | the same with a wrong checksum in the list | "RTS 003 Command Failed Checksum: RTS Stopped" |
| F | processor reset by command | the numbers in the store survived |
| G | gains changed by table, then a restart of the app | the gains of the file were in use again |

Time from the measurement to the torque command: median 0.08 to 0.13 ms on our Linux computer.
Own tests of the release: 198 programs. 197 passed. `network-api-test` failed, because our container has no IPv6. (Two timer tests failed when all tests ran at the same time, and passed alone.)

## Not run

VxWorks, RTEMS, a space computer, a radio link, and any flight hardware.
