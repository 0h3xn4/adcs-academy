# M10 lab — Your filter as an app on NASA's core Flight System

**Time:** 10–14 h · **Prerequisite:** Module 10 Lesson 3 (your `gnc.c`
passes its grader) · **Hardware:** none for stages 1–5, a simulated drone is
included. Stage 6: the flight controller and the USB cable of the Module 3
lab · **Computer:** Linux, or Windows with
[WSL](../docs/setup-details.md#windows-set-up-wsl-first) · **Result:** your C
filter runs as an app on real flight software. You command it from the ground,
change its gains while it runs, and it survives a restart

## Goal

The core Flight System (cFS) is the open flight software framework of NASA.
Lunar Reconnaissance Orbiter was the first mission with its core, in 2009
(McComas 2015, p. 69). On the lunar orbiter LADEE, the state estimator and the
attitude controller were two apps on the cFS, next to many others
(Gundy-Burlet 2015, pp. 2, 6).

In this lab you write such an app. The mathematics is ready: it is your
`gnc_cf_step` from Lesson 3. New is everything around it: messages, commands,
housekeeping, tables, limits and restarts.

```text
  DRONE                      FLIGHT COMPUTER (Linux with cFS)              GROUND
 +---------+   USB   +----------+  IMU  +-----------+                  +--------+
 | IMU     | ------> | DRONE_IO | ----> | DRONE_ATT |  attitude, tilt  | lab.py |
 | motors  | <------ |          |       | (yours)   | -------+-------> | listen |
 +---------+  mode   +----------+       +-----------+        |         | send   |
                          ^                                  v         +--------+
                          |  "safe"     +----+   start   +----+
                          +------------ | SC | <-------- | LC |
                                        +----+  RTS 3    +----+
```

- **DRONE_IO** talks to the drone. The course gives you this app. Read it
  first: `labs/cfs/apps/drone_io/fsw/drone_io.c`.
- **DRONE_ATT** is your app.
- **LC** (Limit Checker) and **SC** (Stored Command) are apps of cFS. You
  configure them with tables and write no code for them.
- The arrows are messages on the **software bus**. An app does not know who
  sends a message and who receives it.

## Why cFS does not run on the drone itself

The flight controller has an STM32F405 with 192 KB of RAM (datasheet DS8626).
That is too little:

- The cFS core of this lab reserves about 1.2 MB of RAM on Linux. Of this,
  512 KB are for tables, the default setting.
- The CubeSat Dellingr ran cFS with FreeRTOS on a small ARM7 with 2 MB of RAM.
  Even there, the code had to stay in flash memory (Cudmore 2017, slides 5
  and 10).
- The smallest port in our sources uses a microcontroller with 256 KB of RAM.
  It also needs an external memory chip (Wu and Xin 2026, §4.2.2).

Drones can still use cFS, on a second computer. NASA's software ICAROUS runs
on cFS on a companion computer and takes its data from the autopilot
(Consiglio et al. 2019, section on ICAROUS). Another NASA project has flown
drones with cFS since 2016 (Lowry et al. 2017). So here your PC is the flight
computer, and the drone is the hardware that it watches.

## Safety

You do this lab at your own risk: see the [disclaimer](../docs/disclaimer.md).

- **Props off**, for the whole lab. No stage needs a motor.
- Stage 6: power the board from USB only. Do not connect a LiPo.
- cFS on your PC is not a safety device. Linux can stop it at any time. The
  drone itself must go to SAFE when the messages stop, and the kill switch on
  the radio stays the only thing you trust in flight.
- Do not fly with this set-up. NASA calls its published cFS a starting point,
  not a finished product (cFS README).

## Prepare

On Ubuntu (also in WSL):

```bash
sudo apt install git cmake build-essential
python3 labs/cfs/lab.py setup     # downloads cFS 7.0.1 to ~/cfs-lab (about 50 MB)
python3 labs/cfs/lab.py build
```

`setup` makes the folder `labs/m10/cfs/`. It is yours: a course update never
changes it.

| Your files | What they do |
| --- | --- |
| `drone_att/fsw/drone_att.c` | your app. At the start it only answers a no-op command |
| `drone_att/CMakeLists.txt` | which files belong to it. Your `workspace/m10_c/gnc.c` is already there |
| `mission/targets.cmake` | which apps are built |
| `mission/cpu1_cfe_es_startup.scr` | which apps start |
| `mission/tables/` | your versions of the tables of other apps |

All messages of the lab are in `labs/cfs/apps/drone_io/fsw/drone_msgs.h`. That
file is the contract. Do not change it.

**Where to read.** The manual is in the download:
`~/cfs-lab/cFS/cfe/docs/cFE Application Developers Guide.md` ("the Guide"
below). NASA's example app is in `~/cfs-lab/cFS/apps/sample_app`.

## Stages

Each stage has a test:

```bash
python3 labs/cfs/lab.py check --stage 2
```

It builds your files, starts cFS with the simulated drone, and sends commands
like a ground station. It always starts with stage 1. All five stages take
about 75 seconds. Stop your own cFS and simulated drone first.

### Stage 1 — Run a flight system

Open four terminals and look at a flight system that somebody else made:

```bash
python3 labs/cfs/lab.py drone      # 1: the simulated drone
python3 labs/cfs/lab.py start      # 2: cFS
python3 labs/cfs/lab.py listen     # 3: telemetry and events
python3 labs/cfs/lab.py send noop DRONE_IO     # 4: commands
```

1. Turn the drone: type `30 0 0 2` in terminal 1 (roll, pitch and yaw in
   degrees, then seconds).
2. Command the mode: `send mode active`. Then stop cFS with Ctrl+C. What does
   the drone do, and after how many seconds? Start both programs again.
3. Type `unplug` and later `plug` in terminal 1. Follow the events.
4. Read `drone_io.c`. Find the five things that every app does: register for
   events, make a pipe, subscribe, wait in a loop, and count its commands.

**Accept:** `check --stage 1` passes. You can explain each event in
terminal 3.

### Stage 2 — Your app on the software bus

Add DRONE_ATT to `targets.cmake` and to the start script. Then write the app:

1. Subscribe to the IMU message. Run `gnc_cf_step` once for each sample and
   send one attitude message for each sample. Start level, with yaw zero.
2. Take the time step from the clock **of the drone**. This clock overflows
   after 71.6 minutes, and samples can get lost on the cable.
3. Send the housekeeping message on request (`DRONE_ATT_SEND_HK_MID`). It
   counts commands, wrong commands, filter steps, lost samples and samples that
   the filter refused.
4. One sample with a value that is not a number must not damage the state.

Read: Guide §4.2 (best practices), §6.1–6.7 (software bus), §7 (events).

**Accept:** `check --stage 2` passes. The drone starts with 10° of roll, and
your filter has 4 seconds to find it. Then the attitude error stays below 2°
in a slow turn and below 3° after a fast turn with 8 lost samples.

### Stage 3 — Gains from a table

Engineers change controller gains in flight. In cFS, such numbers are in a
table, not in the code (Guide §8.1.1).

1. Make the table `DRONE_ATT.Gains` with the file
   `drone_att/tables/drone_att_gains.c`. The build turns it into
   `/cf/drone_att_gains.tbl`. The type is in `drone_msgs.h`.
2. Use the values of the table for each filter step, and show them in the
   housekeeping.
3. Register a function that checks a new table. It accepts only 0 ≤ K ≤ 1
   and a finite Gate > 0.
4. Change the gains while the app runs. Copy your table to a second file with
   other numbers, build, and use `send load`, `send validate` and
   `send activate`.

Read: Guide §8.1–8.6.

**Accept:** `check --stage 3` passes. It also tries five bad tables. Your app
refuses each one and keeps the old gains.

### Stage 4 — Fault protection without code

If the tilt is above 45° for three checks in a row, the drone goes to SAFE.
You write only tables, no C function:

1. **Watchpoint 0** of LC: `TiltDeg` of your attitude message is above 45.
2. **Actionpoint 0** of LC: after three fails in a row it starts the command
   sequence RTS 3. The scheduler checks it twice a second.
3. **RTS 3** of SC: one command to DRONE_IO, set the mode to SAFE.

Copy NASA's example tables from `~/cfs-lab/cFS/apps/lc/fsw/tables/` and
`~/cfs-lab/cFS/apps/sc/fsw/tables/` to `mission/tables/`, with the same file
names. Your copies win over the originals.

After a start, LC and SC do nothing until the ground arms them:
`send arm`. If nothing happens, read the events. SC says why it refused a
command.

Read: `cfs_lc.dox` and `cfs_sc.dox` in the folders `docs/dox_src/` of the two
apps (operation, table definitions).

**Accept:** `check --stage 4` passes: 35° changes nothing, 55° gives SAFE
within 4 s.

### Stage 5 — A restart without amnesia

A crashed app can be restarted alone, while the others go on. But the
accelerometer cannot see the heading. A filter that starts again at zero has
lost it.

1. Try it: turn the simulated drone to a yaw of 90°, then
   `send restart DRONE_ATT`. Look at the attitude.
2. Keep what the filter must remember in the Critical Data Store. Think about
   what else must be right in the first step after the restart.

Read: Guide §5.10.3.

**Accept:** `check` passes with all five stages.

### Stage 6 — Your real drone (props off)

1. Add `labs/cfs/apps/drone_io/fsw/drone_frame.c` and `.h` to your firmware
   from the Module 3 lab. They need no cFS and no operating system.
2. Send an IMU frame over USB 100 times a second, in SI units and in the body
   axes forward, right, down. Subtract the gyro bias that you measure at rest.
3. Obey the mode frames. If no mode frame comes for 3 seconds in ACTIVE, go to
   SAFE. Only a new power-on leaves SAFE. An LED can show the mode.
4. Run cFS on the real drone:
   `python3 labs/cfs/lab.py start --port /dev/ttyACM0`. In WSL, first
   [attach the USB device](../docs/setup-details.md#windows-set-up-wsl-first).
   If Linux refuses the port: `sudo usermod -aG dialout $USER`, then log in
   again.
5. Hold the drone in your hand. Tilt it by a known angle (a printed
   protractor is enough), then beyond 45°.
6. Pull the cable while it is ACTIVE. Measure the time until SAFE.

**Accept:** at rest at 0°, 30° and 60°, TiltDeg is within 3° of your
protractor. More than 45° gives SAFE. The pulled cable gives SAFE within
3.5 s. In 10 minutes at rest, no sample is lost, or you can explain each one.

## Go further (optional)

- **A flight computer that you can hold.** A Raspberry Pi with Linux can take
  the place of the PC. The commands should be the same. We have not tested
  this.
- **cFS Basecamp** is a free learning kit for cFS by David McComas, who worked
  on cFS at NASA. It has a graphical ground system, 11 slide decks, and
  tutorials that build an app in small steps:
  [github.com/cfs-tools/cfs-basecamp](https://github.com/cfs-tools/cfs-basecamp).
  Its lessons `nasa-world` and `nasa-table` are a good preparation for stages 2
  and 3. Basecamp has its own app framework and its own licence (AGPL-3.0 with
  extra terms), so this lab links to it and copies nothing.
- **Unit tests.** cFS has a test framework that replaces the core with
  stand-ins (`ut_assert`). Test your table check with it.

## Deliverables

In `labs/m10/cfs/`, your own folder:

- your app and tables, and the output of `check`
- a page about your app: its messages, commands, events and tables, so that
  another team could use it without your code
- stage 6: the log of `listen` for the tilt test and for the pulled cable, with
  your measured times

## Review

Answer in writing. No answer key is in the course: the Guide and your own
tests decide.

1. Which failures does the tilt limit detect, and which ones not? What happens
   if DRONE_ATT itself hangs?
2. Your app can lose a message even if the cable is perfect. Where, and how
   would you see it?
3. Why does the drone need its own time-out, although LC and SC are there?
4. What should your app do if the drone restarts and its counter begins at zero
   again?
5. A restart of DRONE_IO takes several seconds. What does the drone do in that
   time, and is that right?
6. Which parts of your app would change on a satellite with another processor
   and VxWorks? Which would not?

## Sources

All sources with links: [list of sources](../docs/sources.md).

- cFS 7.0.1 and its manuals, NASA, Apache License 2.0. This lab downloads it
  and does not change it. NASA has not made, checked or approved this lab.
- McComas 2015 (NTRS 20150019915), Gundy-Burlet 2015 (NTRS 20150022370)
- Cudmore 2017 (NTRS 20170011566), Wu and Xin 2026
  (doi:10.3390/electronics15051020)
- Consiglio et al. 2019 (NTRS 20200002709), Lowry et al. 2017
  (NTRS 20200000291)
