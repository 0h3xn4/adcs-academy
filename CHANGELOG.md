# Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.42.1] - 2027-01-02

### Fixed

- Desktop app on Linux: Cancel now also stops a program of a code check that
  ignored the first request to stop and outlived the check itself.

## [0.42.0] - 2027-01-02

The desktop app and the phone app have settings now. Both use the same names,
and each change works at once.

### Added

- **Settings in the desktop app**: the button at the top right, File >
  Settings, or Ctrl and the comma key.
  - Theme: as the computer, light or dark. JupyterLab, the start screen and
    the menu bar follow.
  - Text size, and the speed and subtitles of the lectures.
  - Keep all lectures offline with one click, with the size, the progress and
    a Stop button. One click deletes them again.
  - Problems in one review (5 to 30, or all). `adcs-academy review` uses it too.
  - Weekly goal, the settings of JupyterLab's editor, the course folder, and
    the look for new versions (off or on, and "Check now").
- **Settings in the phone app**: theme, text size, code size, speed and
  subtitles, problems in one review, weekly goal, and a screen that stays on
  in lessons, practice, code and exams.
- "Reset settings" in both apps. It does not touch progress, goal or files.
- [Common questions](docs/faq.md#settings) has a table of all settings.

### Changed

- All guides were checked and match the apps. New pictures of both apps.
- In a narrow window, Settings and Help show only their picture.

### Fixed

- Desktop app: in the list of lessons, "watched" and "offline" are below the
  title. They took room from it before.
- Desktop app on Linux: the choice boxes look like the other controls.
- Phone app: a wide matrix in a worked example scrolls when the text is large.

## [0.41.0] - 2027-01-01

The course was compared with the tools that the space industry uses. The result
is a public [validation report](docs/validation.md).

### Added

- **A validation report**: 376 checks with more than 11,000 comparisons against
  Basilisk, NASA's SPICE, Orekit, ERFA, MuJoCo, SUNDIALS, CasADi, R and others.
  They cover all 218 problem types, all 75 derivations, the figures, the
  constants, the numbers in the texts, the code checks, the exam and the review
  dates. All agree. The report also says what is *not* validated.
- The comparison is in `validation/` (it contains answers) and runs again on
  GitHub each week and with each change of the course.
- Help, the front page and the common questions lead to the report.

### Fixed

- M10, complementary filter: the practice problem draws only small angles. For
  very large ones the accepted answer was slightly outside the accepted error
  for an exact calculation (1 of 800 draws).
- M2 and M10 checks: all random test bodies have moments of inertia that a real
  body can have.
- M10 Lesson 4: the inertia in the example and in the check varies by 5 % and
  6 %, not 10 % and 15 %, which gave some impossible bodies. The lesson
  explains it.
- M1 Lesson 3: the check of the attitude error also looks at the length of the
  quaternion. Code that returned a wrong length passed before.
- Desktop app: a screen reader can read the width of the course list and of the
  help.
- Videos: a subtitle never overlaps the next one.

## [0.40.0] - 2027-01-01

A full end-to-end test of the course, its tools and the desktop app. The app
looks clearer, commands start faster, and the faults that the test found are
fixed.

### Added

- **A weekly goal on Home.** "Set a weekly goal" is in the Next card. The
  command `adcs-academy goal` does the same.
- **An overview of all lectures** in the Lectures tab, with a picture, the
  length and what you watched.
- `adcs-academy lessons --changed` gives the newer lesson text also to the
  notebooks that you edited. Home has an "Update" button for it. Your old
  notebooks are kept in `notebooks/backup/`.

### Changed

- **The Next card is a list of steps with one blue button**: the step to do
  now. What is due for review comes first.
- **Commands start in about 0.1 s** (before: 0.7 s).
- **All plots in the lessons have one look**, and they are sharp on screens
  with a high resolution.
- **A notebook that you did not edit gets a newer lesson text by itself**, with
  a copy of the old one. Before, it kept the old text.
- The report of a check shows passed and failed tests in colour.
- The desktop app opens in a size that fits your screen, and keeps the size of
  the last time.
- The pictures in the README show the new version.

### Fixed

- Desktop app: two windows on the same course folder could overwrite each
  other's notebooks. The second window now says that the app is already open.
- Drills and exams in the app: the line where you type the answer was half
  below the edge of the window, and long lines were cut at the right.
- The answer `1j` stopped a drill with an error, and very large nested powers
  made it hang. Both now ask for the answer again.
- Lectures: an old offline copy can be updated, a failed load can be tried
  again, and the player keeps the right position when you change the lecture
  quickly.
- The list of reasons for reviews showed `[object HTMLLIElement]`.
- The terminal showed raw LaTeX in some texts and cut lines inside words.
- The explorer of a second-order system showed too short a time for a system
  with a slow pole.
- An exam question for four numbers showed an example with three.

## [0.39.0] - 2026-12-30

A short introduction video presents the whole course before lecture 1.1.

### Added

- **An introduction video for the whole course** (`m00.L1`, about four
  minutes): what ADCS Academy covers, why and for whom it was made, how it
  works, and which sources it is based on. It is the first entry of the
  Lectures tab, and the README and the list of lessons link to it.

## [0.38.0] - 2026-12-30

Modules 9 and 10 of the video lectures are new. All 42 lectures now have the
professional version.

### Changed

- **Lectures 9.1 to 9.3 are new**, with a new script, new slides and a new
  recording: ascent guidance, powered descent guidance, and fuel-optimal
  landing with convex optimisation.
- **Lectures 10.1 to 10.4 are new** in the same way: the quadrotor model with
  six degrees of freedom, closed-loop software-in-the-loop, flight code in C,
  and verification and validation. They have the same style as the lectures
  of modules 1 to 8.

## [0.37.0] - 2026-12-30

Modules 7 and 8 of the video lectures are new.

### Changed

- **Lectures 7.1 to 7.5 are new**, with a new script, new slides and a new
  recording: linear systems, PID and loop shaping, state feedback, attitude
  control, and cascaded loops with control allocation.
- **Lectures 8.1 to 8.5 are new** in the same way: impulsive manoeuvres and
  delta-v budgets, Lambert's problem, initial orbit determination, batch
  orbit determination, and relative motion with Monte Carlo analysis. They
  have the same style as the lectures of modules 1 to 6.
- **Lecture 6.5 has a new recording.** Two sentences are now in the course's
  own words. The content is the same.

## [0.36.0] - 2026-12-30

Module 6 of the video lectures is new.

### Changed

- **Lectures 6.1 to 6.5 are new**, with a new script, new slides and a new
  recording: the extended Kalman filter, sensor models and the Allan
  variance, static attitude determination, the multiplicative extended
  Kalman filter for attitude, and the unscented Kalman filter. They have the
  same style as the lectures of modules 1 to 5.

## [0.35.0] - 2026-12-29

Module 5 of the video lectures is new.

### Changed

- **Lectures 5.1 to 5.4 are new**, with a new script, new slides and a new
  recording: random vectors and least squares, recursive least squares and the
  Kalman filter, the step from continuous to discrete models, and tuning,
  consistency and smoothing. They have the same style as the lectures of
  modules 1 to 4.

## [0.34.0] - 2026-12-29

Module 4 of the video lectures is new.

### Changed

- **Lectures 4.1 to 4.4 are new**, with a new script, new slides and a new
  recording: Cowell's method and the flattening of the Earth, secular effects
  and Sun-synchronous orbits, drag, and two-line element sets with SGP4 and
  ground tracks. They have the same style as the lectures of modules 1 to 3.
- The recording tool speaks two to three times faster on processors without
  bfloat16, with the same sound.

### Fixed

- The slides of modules 4 to 10 were compared with their texts before the
  recording. 19 wrong or inexact statements were corrected.

## [0.33.0] - 2026-12-29

Module 3 of the video lectures is new, three lectures of module 1 are corrected,
and the textbook was reviewed from cover to cover.

### Changed

- **Lectures 3.1 to 3.4 are new**, with a new script, new slides and a new
  recording: the two-body problem, classical orbital elements, Kepler
  propagation, and reference frames and time scales. They have the same style
  as the lectures of modules 1 and 2.
- **The textbook was reviewed from cover to cover** (owner, 2026-12-29), and
  the answer booklet with it. Every printed problem was solved again with a
  second program: all printed answers are right.
- The textbook now speaks of its own chapters and sections. "Lesson 2" is
  "Section 3.2", and "Module 5" is "Chapter 5". Notebook wording such as "run
  this cell" is gone.
- Each printed figure has its own caption that says what the picture shows. A
  note says where the notebook version has sliders.
- The textbook prints the output of the short demo programs, the atmosphere
  figure (4.3) and the LQR figure (7.3), and the full contract of the `PID` class.
- The index also lists the main ideas (quaternion, Euler angles, gimbal lock,
  Kalman filter and about 100 more), not only the abbreviations.
- The figure of the ground station passes (8.4) covers 24 hours, so there are
  several passes to count. The figures of 3.4, 5.3 and 5.4 have no labels on top
  of each other and more axis numbers.
- The front page, the common questions and the contributing guide are written
  for engineers, software developers and master's students, like the new
  videos. The module table names the topics of each module.
- New screenshots of the desktop app and the phone app. The old ones still
  showed the old name of the program and the old videos.
- Newer versions of the Python packages (among them JupyterLab 4.7, CVXPY 1.10
  and Pygments 2.21.1) and of the parts of the desktop app.

### Fixed

- **Lecture 1.2** said that an Earth-pointing satellite rotates about the negative
  orbit normal. It rotates about the orbit normal.
- Lecture 1.3 gives 1844 as the year in which Hamilton published his first
  paper on quaternions, not as the year of the discovery.
- Lecture 1.1 describes the task of attitude determination in a clearer way.
- All scripts of modules 3 to 10 were read critically once more before the
  recording, and wrong or inexact statements were corrected.
- **Practice problems with impossible numbers.** Some drills described bodies
  that cannot exist (one principal moment larger than the sum of the other two)
  or orbits that hit the Earth. The random numbers now always describe a real
  body and a real orbit. This also changes the numbers of some printed problems.
- No problem is printed twice in the textbook, and an entry test no longer asks
  for "your result" from the chapter that it tests.
- Some explanations after a drill stated the result of a derivation task. They
  now name the task instead.
- A whole number as an answer prints as "6", not as "6.000".
- Drill texts no longer show "-0.0" or "+ -3".
- Lesson 3.1: the signs of the errors of semi-major axis and period that follow
  from an energy error.
- Lesson 4.1: which perturbation is the largest in low orbit and in
  geostationary orbit, now with numbers.
- Lesson 4.4: catalogue numbers from 100000 on have no TLE (new section on OMM).
- Lesson 6.2: how the roll error of a star tracker follows from its cross-axis
  error.
- Lessons 2.1, 2.2, 5.4 and 8.5: unclear or incomplete sentences.
- In the textbook, the practice note split some learning goals in two, and some
  tables had columns that were too narrow.
- A lesson opened again from Home could show as a very narrow strip in
  JupyterLab, until the window changed size. It fills the window now.
- The Lectures page said that the videos stream from a release. They stream
  from the course's repository.

## [0.32.0] - 2026-12-29

The videos are for engineers now (owner, 2026-12-28): each lecture
states its topic, purpose and plan, derives and applies the theory with real
numbers, and ends with verification and limits.

### Changed

- **Lectures 1.1 to 2.4 are new**, with a new script, new slides and a new
  recording. They are written for engineers and software developers at a
  satellite company and for master's students. There are no stories, riddles or
  everyday comparisons at the start. Each lecture begins with the topic, its
  purpose in a project, the assumptions and the plan. It continues with
  definitions, derivations, a worked satellite example with units, numerical
  limits and test methods.
- The slides have a new, quiet style: tables, plots with axes and units,
  equations with captions, and the source of each claim at the top right.
- The other lectures follow module by module. Their new scripts and slides are
  in `lectures/` already.
- Lecture 2.1 is now called "The inertia tensor".
- **The nine videos of the drone project are new, for engineers and master's
  students** (owner, 2026-12-28). New scripts and new slides: each video starts
  with the topic, its purpose and its sections, then gives the theory, computed
  examples, failure modes and acceptance criteria. The titles name the topic,
  for example "MEKF on a microcontroller".

## [0.31.0] - 2026-12-27

Learn NASA's flight software framework cFS with your own code (owner,
2026-12-27).

### Added

- **New drone lab: [your filter as an app on NASA's core Flight
  System](labs/m10_cfs_flight_computer.md).** Your C filter from Module 10 runs
  on the real cFS 7.0.1. You send commands, change gains while it runs, set
  limits, and make it survive a restart. Stages 1 to 5 work without a drone: a
  simulated one is included. Stage 6 uses the real drone with the props off.
- `labs/cfs/lab.py`: downloads and builds cFS, plays the drone, is a small
  ground station, and tests your work stage by stage. It needs Linux or WSL.
- The lab recommends cFS Basecamp, a free learning kit, as an extra.
- cFS words in the glossary, and the sources of the lab in the list of sources.
- A check on GitHub builds the lab with the real cFS when it changes, and once
  a month.

## [0.30.0] - 2026-12-27

The program, its commands, its folders and the apps have one name: ADCS
Academy (owner, 2026-12-27). Until now they were called `gnclab`. Your
progress, settings and own code carry over.

### Changed

- **Command and package:** `adcs-academy check m01.L1`, and in notebooks and
  scripts `from adcs_academy import check`. There is no `gnclab` command any
  more.
- **Update with git:** `git pull --no-rebase`, then
  `pip install -e . -c constraints.txt`, then `adcs-academy lessons`. The last
  command changes the import lines and commands in your own notebooks,
  `workspace/` and `projects/`. It first saves the old files in `backup/`.
  `pip uninstall gnclab` removes the old command.
- **Desktop app:** the program, its entry in the start menu and its publisher
  are called ADCS Academy. The new installer removes the old app and keeps your
  course folder and progress. A new course folder is `Documents/ADCS-Academy`.
  With the AppImage, delete the old file yourself.
- **Phone app:** it has a new internal name, so Android shows it as a second
  app. Save your progress to a file in the old app, load it in the new one,
  then uninstall the old one.
- **Environment variables** start with `ADCS_ACADEMY_`. The old names still
  work.
- **Textbook and answer booklet:** covers, title pages and file properties say
  ADCS Academy. The numbers in the exercises changed once, so use the textbook
  and the answer booklet of the same version.
- Three lecture videos (m04.L4, m05.L1, m05.L2) show the new command.

### Fixed

- The start scripts in a course folder find a course folder that is not in the
  standard place.
- The answer booklet no longer says that the answers are in the textbook.
- Windows desktop app: the `adcs-academy` command in the course folder
  (`.adcs-academy\bin\adcs-academy.cmd`) works. It stopped with "The system
  cannot find the path specified".

## [0.29.0] - 2026-12-27

The whole repository states its sources and a disclaimer (owner, 2026-12-27).

### Added

- **[All sources](docs/sources.md) on one page:** 119 books, papers, reports,
  data sheets and web pages with authors, full title, year and link. Further
  reading that was not read for the course, and software and fonts with their
  licences, are listed separately.
- **[Disclaimer](docs/disclaimer.md):** for learning only, no warranty, own
  risk, drones and batteries, rules and prices, no connection with the sources.
- The front page states the main books and the disclaimer itself. The lists of
  lessons, projects and labs, the safety section of every lab and the hardware
  pages link to both.
- The desktop app has "Sources and disclaimer" in its help. The textbook and the
  answer booklet have both on the page after the title.
- Tests: a paper that the course cites but that is not on the sources page
  fails the tests.

### Changed

- `videos/SOURCES.md`: 18 web pages, news reports and data sheets now have their
  full address.

## [0.28.0] - 2026-12-27

The lecture videos are files of the repository, so every clone has them
(owner, 2026-12-27).

### Added

- **Folder `videos/`**: the 42 lectures and the nine drone videos with
  subtitles. `videos/README.md` has the credits and a disclaimer,
  `videos/SOURCES.md` the full list of sources with
  authors, title, year and link.
- **Licence of the videos: CC BY-NC-ND 4.0** (`videos/LICENSE.md`). The code
  stays under the MIT licence.
- The desktop app plays the videos of a clone from the disk, without internet.
- `docs/setup-details.md` shows how to clone the course without the videos.
- `lectures/pipeline/add_video.py` puts a finished video into the repository.

### Changed

- **The course repository is now called `adcs-academy`.** The links in the
  guides, the desktop app and on the textbook cover use the new name. Old links
  still work.
- The desktop app streams the videos from the repository, in the version that
  belongs to the program. Chapters, sources and pictures come with the program.
- A full clone now downloads about 1.7 GB. The installers and the desktop
  app do not grow with the videos.

### Fixed

- A check no longer stops with "could not be loaded" when another program
  removes a file in a folder above the course.

### Removed

- The release "Lecture videos" (tag `videos`) and the workflow that filled it.
  Version 0.27.0 streams from that release: update to 0.28.0 to watch
  the lectures. The release goes away when 0.28.0 is out.
- The `.json` files with the full text of a video's narration are no longer
  published.

## [0.27.0] - 2026-12-27

The lecture videos are now part of this repository (owner, 2026-12-27).

### Added

- **Release "Lecture videos"** (tag `videos`): the 42 lectures and the nine
  drone videos, each with subtitles, a still picture and chapters. They are
  release files, not part of the git history, so an installation stays small.
- Workflow `videos` (`.github/scripts/copy_videos.py`): copies each new version
  of a video from the render jobs in `gnclab-lectures`, checks it, and only
  then replaces the old one. A half-finished upload is never copied.

### Changed

- The lesson list, the labs page, the README and the desktop app load the
  videos from this repository. Desktop apps up to 0.26.0 keep working: the
  files at the old address stay. The Android app has its videos inside, so
  nothing changes there.

## [0.26.0] - 2026-12-27

All lecture videos leave more time between two thoughts (owner, 2026-12-27).

### Added

- **Longer pauses in the lecture scripts.** `| pause` in the header of a
  passage gives a pause of 2 seconds after it, and the end of each chapter has
  this pause without a mark. A test makes sure that every opening has one.

### Changed

- **2 seconds of silence after the introduction and before every chapter**, in
  all 42 lectures and the 9 videos of the hardware track. Before, it was
  0.5 to 0.9 seconds. The words and the pictures of the videos are the same.
  Subtitles and chapter marks fit the new times.
- **Module 5, lectures 1 and 2 have examples of their own.** They retold two
  worked examples of a textbook with its story and its numbers, which the
  sources policy of this course rules out. Now lecture 1 finds the rate of a
  turning satellite from seven angles, and in lecture 2 a satellite has to stop
  at a star. The methods and their sources stay the same.

## [0.25.0] - 2026-12-27

The textbook has a printable cover, and the repository is easier to
understand for beginners (owner, 2026-12-27).

### Added

- **Soft cover for the textbook** (`gnclab/book/cover.py`). Each release now
  also has `ADCS-Academy-Textbook-Cover-KDP.pdf` and
  `ADCS-Academy-Textbook-Cover-Lulu.pdf`: back cover, spine and front cover on
  one page, for the DIN A4 textbook. The spine width follows the page count
  and the printer's paper. The files have 3.2 mm bleed, CMYK colours, no
  transparency and embedded fonts; the lower right of the back cover stays
  free for an ISBN barcode.
- The cover art is computed from Euler's equations: the paths that the
  angular momentum of a freely tumbling body can take, seen from the body.
- For another printer: `python -m gnclab.book.cover --pages <n> --spine <mm>
  --bleed <mm>` builds the cover with the numbers of its cover calculator.
- `tests/test_docs.py`: a dead link in the guides, or a list that does not
  match the course, now fails the tests.

### Changed

- **New front page and guides.** The README is now short: what the course is,
  four ways to start, how a lesson works, what to know before, and where to
  find each thing. The details have pages of their own in `docs/`: getting
  started (with a first lesson step by step), how the course works, commands,
  common questions and setup details. `docs/README.md` is the index.
- **A list of all lessons** (`lessons/README.md`) with the text, the work time
  and the video of each one. The folders `projects/`, `labs/`, `hardware/`,
  `sources/`, `gnclab/` and `archive/` say what they are and if they hold
  answers.
- `CONTRIBUTING.md`, and forms to report a mistake, report a problem or ask a
  question.
- New screenshots. The size of the phone app is now correct (1.5 GB).

### Fixed

- **`gnclab app` prints an address that opens** when no browser starts, for
  example in WSL. Before, the address had `token=...` instead of the token.

## [0.24.1] - 2026-12-27

### Fixed

- **A hanging C compiler no longer blocks a check forever** (`gnclab/cbuild.py`).
  On the Windows CI runner `zig cc` once hung for 9 minutes until the job
  limit stopped it; a Module 10 check on a learner's computer would hang the
  same way. Each compiler or `nm` call now has a limit of 240 s. After a
  timeout gnclab stops the compiler and all programs it started, and tries
  once more. A second hang fails the check with a message that says what to
  do.

### Changed

- New setting `GNCLAB_CC_TIMEOUT` (seconds) changes the compiler time limit
  (README, "Optional extras"). A hang now gives a failed check instead of
  waiting without end.

## [0.24.0] - 2026-12-27

The hardware track has its own nine videos (owner, 2026-12-26).

### Added

- **Nine videos for the hardware track** (`lectures/h01/`): the parts of the
  drone, the safety rules, and then each lab step by step, from the first
  sensor data to the autonomous landing. Same narrator and same standard as
  the lectures. Each script has a claims table with its sources. The videos
  show no code and no answers. A curve that is not measured is marked.
- The desktop app and the phone app have a group for these videos in the
  Lectures tab. A module with a drone lab links to its video.

### Changed

- Module 9 lab: the range sensor needs a light floor and sees a cone, not a
  thin beam (data sheet). Module 6 lab: the debug probe is optional.
- Hardware guide: newer KV value of the Meteor75 Pro motors, and the 19 m/s
  limit for privately built drones under 250 g.
- Buying guide, second look on 26 December 2026: choose the flight controller
  **with** the radio receiver (the shop page opens on the version without
  one), the flow sensor is end of life at its maker, and the two EU-LBT
  radios were sold out.

## [0.23.1] - 2026-12-26

The narrator's pauses are clean (owner, 2026-12-26: "whenever the speaker
does a brief pause there is a weird noise and the continuation to the next
phrase sounds truncated").

### Fixed

- **No more noise at the pauses of the lectures.** The voice model copied
  the faint room sound of its voice sample, but only while it spoke, so a
  hiss came and went with every phrase. `lectures/pipeline/denoise.py`
  (DeepFilterNet 3) removes it from every reading.
- **No more click before the first word of a sentence** (owner: "I heard
  a weird 'pop'"). The sound model swings in with a click at the start of
  a reading. New readings start with silence, and finished readings lose
  the click. Sentences whose first word was hardly audible were spoken
  again.
- **The first and last sounds of a sentence stay whole.**
  `lectures/pipeline/pauses.py` joins sentences where the sound itself is
  quiet. A pause inside one reading stays as it was spoken.
- All 42 lectures have a new sound track with the same words; in the few
  sentences that were spoken again a word can come up to half a second
  earlier or later. The pictures, chapters and subtitles did not change. A lecture
  that you kept offline in the desktop app keeps the old sound until you
  delete the offline copy and keep it again.

### Changed

- Narration packs use Opus in audio mode with 80 kbit/s instead of voice
  mode with 64 kbit/s.

## [0.23.0] - 2026-12-26

All 42 lectures are rebuilt and have a new narrator (owner, 2026-12-25:
"way too short, often jump into topics without any context, explanation").

### Added

- **New lectures for all ten modules**, about 22 to 34 minutes each instead
  of 8 to 12. Each one starts from a real situation, explains every term
  before it is used, derives step by step, and works with numbers. All
  claims were checked again against the books; the numbers are checked by
  a second, independent script.
- **The text of a lecture is a file of its own**,
  `lectures/mNN/LN_<slug>.script.md`, next to the scene file. The pictures
  follow the spoken words, so new narration needs no new timing.
- **Narration packs** (`gnclab/narration.py`): the finished narration of a
  lecture with its word times. A render needs no speech model any more.
- `lectures/pipeline/preview.py` shows stills of any passage in seconds.
- Shared picture tools: `gnclab/lecture_kit.py` and `gnclab/lecture_*.py`
  (attitude, bodies, orbits, belt, estimate, control, landing, drone).
- `lectures/pipeline/narrate.py` makes the narration. It reads whole
  passages, checks every sound (`phones.py`), so that names of vectors and
  matrices are said right, and speaks a sentence with a problem again.
- `lectures/pipeline/listen.py` listens to the finished narration with a
  speech recogniser and names the sentences that it does not understand.

### Changed

- **New narrator** for all lectures: a synthetic voice that reads the text
  itself, with natural pauses and stress. Every sentence is checked twice
  against the script: sound by sound, and by a second listener.
- The standard for lectures (`lectures/pipeline/LECTURE_BRIEF.md`): context
  first, about 25 to 35 minutes, no jumps. The old one asked for short videos.
- The sound of the new lectures is stored with 64 kbit/s (speech only), so
  that all lectures still fit into one phone app.
- The security check of the dependencies accepts one known warning in Pillow
  (CVE-2026-137940, a crash in `ImageMath`), because no Pillow version fixes
  it yet. The course does not use `ImageMath`. All other warnings still block.

## [0.22.1] - 2026-12-19

Version 0.22.0 was merged without its release commit subject, so it got
no tag and no release. Its changes ship here as 0.22.1.

Worked examples are clean and easy to read (Burki, 2026-12-19: "so
convoluted and users get lost easily"). The numbers, the relations and
the sources are the same; only the layout and the wording changed.

### Changed

- **One clear layout for every worked example** (`gnclab worked`, lesson
  notebooks, the desktop app's terminal, the textbook): *Given*, *Find*,
  numbered steps, *Answer*, *Source*. Each step has a short title (what
  the step does), the work in short lines, and the result after an arrow.
  Before, each step was one long paragraph that mixed the rule, the
  reason, the source and the result.
- **Sources moved out of the steps** into the Source line at the end
  (same citations: M&C Eq. 2.47 and p. 55, Eq. 2.124; Vallado §8.5).
- **Matrices print as aligned columns** next to their name.
- **Smaller steps.** Composition (m01.L1) now has four steps: the order,
  which row and column, the column of R_3, and the dot product with every
  product written out. The step-size example (m01.L4) names its
  quantities h_old, h_new, e_old and e_new. The quaternion example
  (m01.L3) keeps its four steps.
- A fading round says "the last step" instead of "the last 1 step".

### Added

- `gnclab.worked.as_dict(example, hidden)`: the parts of an example as
  plain data, so an app can lay it out itself (the phone app shows a real
  matrix, subscripts and step cards). `round_text()` prints a fading
  round; `Given` holds a given quantity or matrix.

## [0.21.1] - 2026-12-18

Explorer pictures no longer flicker or jump while a slider moves, in the
desktop app and in JupyterLab (Burki, 2026-12-18). The content and the
numbers are the same.

### Fixed

- **No blank frames.** ipywidgets' `interact` cleared its output and put
  in a new picture for every slider step. A new picture has no height
  until the browser has decoded it, so for a frame the figure was gone
  and the page below jumped up. The explorers now use a live panel
  (`gnclab.viz._live`): the picture is an image widget whose data is
  replaced in place, so the old picture stays until the new one is
  ready, and the printed text is replaced in one step. Recorded in
  WebKitGTK (the engine of the Linux app), 7 s of slider moves: before
  26 blank-figure frames and 14 frames with the page below moving
  (axis-angle explorer), after 0 and 0.
- **No size jumps.** Each picture was cut to its own tight box, so it
  changed width while tick labels and titles changed (9 of 14 explorers,
  up to 37 px). The box now only grows (`gnclab.viz._render_png`), and
  the first box has a margin at the sides, so every explorer keeps one
  size over its whole slider range. The text below keeps its number of
  lines.
- **A little faster.** Later pictures are drawn into the known box at
  once, without the layout pass of savefig "tight", and packed with
  faster PNG settings (median redraw about 10 % shorter).

### Changed

- Explorer pictures have about 0.3 in more white space at the left and
  right and 0.05 in at the top and bottom (the fixed box).
- `tests/test_viz_live.py` checks that every explorer swaps its picture
  in place, keeps its size and never clears its output.

## [0.21.0] - 2026-12-18

The printable textbook and its answer booklet now follow the course's
learning steps on paper (audit `AUDIT-textbook-didactic.md`, DID-B01 to
DID-B11). Before, those steps were only pointers to the software. The
facts are the same: every new problem is an existing drill generator with
fixed numbers, and every answer is the drill's own value and reason. New
guidance sentences are drafts marked REVIEW in `gnclab/book`. The book
grows from about 274 to 344 pages, the booklet from about 27 to 115.

### Added

- **Quick checks in print (DID-B01).** After each text part that has a
  quick check, the book prints numbered problems ("Check 1.3") to answer
  with the text covered. Answers are in the booklet.
- **Recall first in print (DID-B02).** Each section that builds on earlier
  ones starts with problems on those parts ("Recall 2.1"). The book names
  where to look back.
- **Fading in print (DID-B03).** After each full worked example (Module 1),
  two rounds with new numbers: first the last step is left blank, then the
  last two ("Worked 1.1", "Worked 1.2"). The booklet gives each blank step
  with its full step text.
- **Mixed review (DID-B04).** Each chapter ends with a mixed review: the
  chapter's own topics, plus topics from 1, 2, 4 and 8 chapters back,
  interleaved ("Review 3.4"). Do it a day after the chapter and again a
  week later.
- **Entry test (DID-B07).** Each chapter starts with an optional entry test
  (one problem per concept, by section). All right in a section: skim it,
  then do its programming exercise.
- **Goal map (DID-B06).** Each learning goal names the checks, exercises,
  derivations and programming exercise that practise it, or says that the
  module exam tests it.
- **Why recall, spacing and mixing help (DID-B09)** in "How to use this
  book", with the same text and references as `gnclab why`.
- **Learning record (DID-B10)**, Appendix C: a weekly minutes goal, and for
  each section the dates "practised", "learned" (solved again after at least a
  day) and "due". There is also a column for the reflection note.

### Changed

- **Booklet feedback (DID-B05, DID-B08).** Every answer now has the value,
  the reason and a next step (the section and part to re-read, then solve
  the problem again the next day). The front page says that a wrong answer
  is a normal step and has no penalty. Each section's "Check yourself" names
  where to compare. The booklet prints no key points (spoiler rule).
- **Print wording (DID-B11).** Notebook-only sentences ("the cell below",
  "type your answers", `gnclab reflect`) have print wording.

## [0.20.0] - 2026-12-18

Didactic plan items 1 to 15, the whole plan (audit `AUDIT-didactic.md`): a lesson counts as
learned only after you pass it again after a delay; every item is linked to
a lesson goal; a quick check follows each part of a lesson and each
lecture; Module 1 has worked examples with fading steps; each drill answer
names the next step; reviews mix lessons; missed exam questions and solved
derivations come back in review; a retention report; lessons start with
"Recall first"; an entry test lets you skip what you know; Check yourself
with typed answers and key points; a weekly minutes goal; one problem to
try before you read; an optional reflection note; why spaced practice
helps.

**Saved data (additive, approved):** derivation entries in `state.json` may
now have `box` and `due`; new optional top-level fields `goal` and
`reflections`; drill lines in `log.jsonl` have extra keys and there are new
event types (`selfcheck`, `goal`, `reflection`, `derivation-again`). Old
files load as before; the state format stays 2. Lesson pages changed: run `gnclab lessons --force`
to rebuild your notebooks (the old ones are kept in `notebooks/backup/`).

### Added

- **Worked examples (DID-06), Module 1 pilot.** `gnclab worked m01.L1`
  (and `worked_example("m01.L1")` in the lesson notebook) shows one problem
  solved step by step, then new numbers with the last step, then the last
  two steps left to you. Lessons m01.L1, L3 and L4 have one. m01.L2 has
  none: its formulas are derivation targets. The example texts are drafts
  marked REVIEW in `gnclab/content/worked.py`. Rounds do not go into the
  review queue. The textbook prints the full example.
- **Next step after each drill answer (DID-13, DID-15).** A correct answer
  names the next review date. A wrong or skipped answer names the lesson
  part to re-read and says that wrong answers are part of practice. A wrong
  derivation says that a new try has no penalty.
- **Spaced review of derivations and exam misses (DID-10).** A solved
  derivation comes back on the drill intervals (1, 3, 7, … days); a wrong
  try after it was solved sets it back to 1 day. After an exam (never
  during it), missed drill concepts go back to box 1 and missed derivations
  are due tomorrow. `gnclab review`, `gnclab next`, `gnclab status` and the
  desktop Home list due derivations.
- **Retention report (DID-23).** `gnclab report retention [mXX]`: pass rate
  at the delayed test (the first answer to a concept a day or more after
  the previous one) per lesson, and the weakest lessons and items. Drill
  log lines also record the answer, the seconds, the problem kind, the
  source (drill, review, quick check, exam), the box before and whether the
  concept was due.
- **Check yourself with typed answers (DID-08, DID-09).** `gnclab selfcheck
  <lesson>`: type a short answer, then compare with the key points (21
  questions take them from the interview bank; match choice marked REVIEW)
  or with the lesson, and mark the points you had. Practice only: never
  counted as progress.
- **Weekly goal (DID-19).** `gnclab goal 120` sets minutes per week;
  `gnclab goal`, `gnclab status` and the desktop Home show "This week: N of
  M min practised" (drill and exam time from the log).
- **Try before you read (DID-12).** `gnclab pretest <lesson>`: one problem,
  not scored and not recorded, with the answer and the reason at once.
- **Reflection (DID-21).** `gnclab reflect <lesson>`: an optional note on
  what was hardest and what you will do about it; it comes back at the next
  review of that lesson. Never graded.
- **Why spaced practice helps (DID-18).** `gnclab why`, one click away on
  the desktop Home and in `docs/getting-started.md`: four sentences with
  references (draft marked REVIEW).
- **Recall first (DID-03).** 38 lessons start their Read part with one
  problem for each concept from earlier lessons that they build on
  (`gnclab recall <lesson>`; the choice is in `gnclab/content/prereq.py`,
  marked REVIEW). Lessons that start a new subject have none.
- **Entry test (DID-07).** `gnclab entry <lesson>` (and a button in the
  phone app) asks one problem per concept before you read. A full pass does
  the lesson's drill step, so the next step moves on to the code exercise.
- **Less guidance when results are good (DID-07).** The worked example is
  skipped when every concept of the lesson is at level 3 or higher
  (`gnclab worked <lesson> --show` shows it).
- **Quick checks (DID-04).** `gnclab.try_it("m01.elementary")` asks one
  drill problem and then shows the answer and the reason. Each lesson asks
  every one of its concepts once, right after the Read part that teaches
  it. The desktop lecture player offers a quick check of the lesson's
  concepts; it becomes the main button when the video ends. The textbook
  shows a "Quick check" box with the `gnclab drill` command.
- **Goals and their items (DID-02).** `gnclab/content/goals.py` links each
  drill concept, derivation and exam statement set, and each lesson's code
  exercise, to the goals of its lesson. `gnclab report alignment [mXX]`
  lists per goal its practice and test items with a status (ok, types
  differ, no test item, no practice item), and the items without a goal.

- **Learned, apart from due.** A lesson is *practised* when its grader
  passes, its derivations are done and every concept was answered correctly
  once. It is *learned* only when every concept was answered correctly again
  on a review day, a day or more later (Leitner box 2 or higher). Lessons
  with concepts due for review are listed separately.
- `gnclab status`: four marks (✅ learned, 🟦 practised, 🟨 started,
  ⬜ not started), a "Learned: n/4 lessons · due for review: …" line per
  module, and a Learned column in `PROGRESS.md`.
- Desktop app: a fourth status mark (practised), a "Learned n/m" or
  "Review due" chip per lesson, Drill as the next step of a due lesson, and
  "lessons learned" in the course totals.

### Changed

- **A passed module exam moves the next step on (DID-07).** `gnclab next`
  and the phone app's "Up next" skip the open derivations and drills of a
  module whose exam you passed; the code exercises stay required, because
  later modules use them.
- **Mixed review (DID-11).** `gnclab review` takes the next concept from
  another lesson where possible (oldest due still first). In the phone app,
  Mixed practice uses only concepts you have drilled before.
- **Goal wording (DID-01).** 24 goals now start with a verb that a test can
  measure ("Know", "Use", "Get", "Handle", "Do", "Show" replaced); Module 5
  Lesson 1 has 3 goals instead of 4. Wording drafts are marked REVIEW in
  the content files; no fact changed. A test keeps the lesson pages and the
  content files in step.
- `gnclab next`: "Module mXX lessons are practised" (was "done").
- The phone app (ADCS Academy) counts lesson and module progress from test
  results only (drills, derivations, code); "Read" and "Lecture" stay as
  marks of your place (gnclab-lectures).

## [0.19.0] - 2026-12-18

A new look for the desktop app. Learning content, grading and behaviour are
unchanged; everything from the 0.17.0 and 0.18.0 UX work stays.

### Changed

- **Palette.** Calmer, cooler neutrals with layered surfaces, a deeper
  accent blue, and soft tinted status colours. The dark theme has real
  depth, and native scroll bars, menus and video controls follow the theme
  (`color-scheme`). Every text colour meets WCAG AA (4.5:1) in both themes;
  a new test checks each pair in `tokens.css`.
- **Design tokens.** `tokens.css` (still the one place for design values)
  now also holds a type scale, a spacing scale, control sizes, shadows and
  the terminal colours. Text is 15 px, controls 14 px, with semibold
  headings and aligned numbers.
- **Top bar.** The app icon and a small version badge next to the name;
  Home, JupyterLab and Lectures are one segmented switch with icons; Help
  is a quiet button with an icon.
- **Status marks** are drawn icons (ring: not started, half: started,
  check: done), not emoji. Screen readers still hear the word.
- **Course list.** Chevrons, a module code badge, one progress segment per
  lesson, a tinted selected module and a clearer current lesson.
- **Lessons.** Soft pill chips, row hover, refined buttons with hover
  states, a progress meter in the module header, a menu-style "More" list.
- **Panels.** A soft edge and shadow, a monospace title, and a terminal in
  dark colours from the tokens. Lesson bar chips that do not fit are
  hidden whole instead of cut in half.
- **Help, dialogs, errors, the update note and the lecture player** in the
  same style. The lecture view shows a quiet empty area until a lecture is
  chosen.
- **Start page** of the desktop window: a centred card with the app icon.
- **JupyterLab follows the system theme** (light or dark), like the rest of
  the window.
- README and getting-started screenshots retaken.

## [0.18.0] - 2026-12-18

Desktop app GUI/UX plan, items 6 to 16. Learning content and grading are
unchanged.

### Added

- **Continue on Home.** A Continue button opens the last lesson, code file
  or lecture (at its position). Home shows the course total ("12/42
  lessons done · 2/10 exams passed"). Lessons and lectures link to each
  other; watched lectures are marked.
- **Course tree on the left** of Home and Lectures (course > module >
  lesson, with status). Home shows one module at a time. In JupyterLab
  the tree opens from "Course" in the lesson bar.
- **Help panel on the right**, the same on every tab: a Help button and F1.
  It explains the tool only, never lesson content.
- **Busy sign and Cancel.** A check or notebook build shows a busy sign
  after 1 s, the elapsed time and Cancel after 10 s (new route
  `POST /gnclab/api/cancel`; stops the command and its child processes).
  A lecture download can be cancelled. A check shows no percent: the
  grader does not report how far it is.
- **Resizable panels.** The output panel, the course tree and the help
  panel have separators: drag, click (three sizes), or arrow keys.
- **Desktop menu bar** (File, View with zoom, Help) and a window title that
  names the view. Shortcuts Alt+1/2/3 (views) and Ctrl+Shift+Enter (check).
- **Undo** for "Delete offline copy" (8 s).

### Changed

- **One next-step button per lesson**; the other actions are in a "More"
  list. Home has at most 124 controls (was 263). "Notebook" is now "Open
  lesson".
- **One set of terms.** Next steps use the button words (Check, Drill,
  Derive, Review now, Take the exam) and lesson and file names instead of
  command lines and paths.
- **Error messages** say what happened, the cause and the next step. A
  damaged or locked progress file shows its own message with "Try again"
  instead of "Unhandled error" (overview route answers HTTP 409).
- **Screen readers and keyboard.** View buttons are a navigation with
  `aria-current`; each action names its lesson or module; status marks
  have names; the end of a check is announced; every control has a 2 px
  focus ring.
- **Subtitles are off at first**; a Subtitles button turns them on and the
  choice is kept.
- No Refresh button: Home loads again when shown or when the window gets
  the focus back.
- JupyterLab hides the extension manager, debugger and property inspector.
- Colours, fonts, sizes and timing limits are in one place
  (`gnclab/app/static/tokens.css` and a `TIMING` table in `app.js`).
- Display settings in `.gnclab/ui.json` gain keys for lecture positions,
  watched lectures, the last place, panel sizes, help and subtitles.
  Lecture positions saved before (browser storage, lost at each start) are
  not carried over.

### Fixed

- Continue no longer opens the previous file while JupyterLab restores its
  layout.
- An open "More" list no longer closes when Home loads again (on return to
  Home or when the window gets the focus back); the focus stays on it.

## [0.17.0] - 2026-12-18

### Added

- **Zoom in the desktop app.** Ctrl +, Ctrl − and Ctrl 0 and Ctrl + mouse
  wheel zoom the whole window, JupyterLab included; a short note shows the
  level, and the level is kept for the next start (new file
  `.gnclab/ui.json` in the course folder for display settings).
- **Lesson bar in the JupyterLab tab.** Above JupyterLab, a bar shows the
  lesson of the open file, its progress, and Check and Drill. A check
  report or a drill now shows under JupyterLab, next to the code; an exam
  still shows only on Home.

### Changed

- **No lost edits in the desktop app.** Check first saves the open files
  in JupyterLab, so it grades what is on the screen. Lesson and code links
  open the file in the running JupyterLab instead of loading it again
  (which lost unsaved edits). JupyterLab saves every 15 s (was 120 s).
  Closing the window saves the open files first; during an exam it asks.

### Fixed

- **Windows installer icon.** The setup `.exe` and the uninstaller now show
  the ADCS Academy icon instead of the NSIS default.

## [0.16.0] - 2026-12-17

### Changed

- **No lost exam in the desktop app.** Closing the panel, or clicking
  another command, asks before it stops a running exam (an exam records
  nothing until its last answer); the safe choice has the focus and
  Escape keeps the exam. A tab change only hides the panel: the command
  goes on, and a marker in the top bar brings it back. A check report
  stays in the panel after a tab change. Drills, derivations and reviews
  save each answer at once, so they end without a question.
- **Keyboard in the desktop app's terminal.** Tab and Shift+Tab move the
  focus out of the drill and exam terminal. Escape in the terminal moves
  the focus to Close; a second Escape closes the panel (a running exam
  still asks first). The panel head says so while a terminal is shown.

### Fixed

- **Desktop app icon.** The desktop app (Windows installer, program,
  window, taskbar, Start menu and desktop shortcuts, start screen; Linux
  AppImage and .deb) now has the ADCS Academy icon of the Android app
  instead of the first gnclab icon. `desktop/make_icons.py` draws every
  icon file from `desktop/icon.svg`. After an update, the Windows
  installer tells Explorer to redraw its cached icons; a taskbar pin made
  before the update may still need unpin and pin again.

## [0.15.1] - 2026-12-16

### Changed

- **Textbook page format: DIN A4.** `ADCS-Academy-Textbook.pdf` and the answer
  booklet are now DIN A4 instead of 7 x 10 in (a European format, printed
  by Amazon KDP, BoD and Lulu). They keep all print-ready properties of
  0.15.0. Margins: 28 mm inside, 22 mm outside; running heads and page
  numbers at least 12.7 mm from the edge. 274 + 33 pages.
  `python -m gnclab.book --trim 17x24` builds the smaller European
  textbook format (17 x 24 cm); the US 7 x 10 in size is gone.

## [0.15.0] - 2026-12-16

### Added

- **Print-ready textbook.** `ADCS-Academy-Textbook.pdf` and the answer booklet
  are now 7 x 10 in books for print on demand (Amazon KDP, Lulu). They have
  a 0.875 in gutter, chapters on right-hand pages, running heads, title and
  imprint pages, a contents list and an index of the glossary terms. All
  fonts are embedded and there is no bleed. Black links.
  `gnclab.book.check_pdf` fails the build on a wrong page size or a font
  that is not embedded. `python -m gnclab.book --trim a4` builds the old A4
  size for home printing.

### Changed

- **Textbook layout.** New fonts (TeX Gyre Pagella, Heros headings). Each
  chapter's first page lists its sections. Numbering stops at sections. Code
  has a left rule instead of a grey tint. "Check your code" commands sit in
  boxes. Figures print at 300 dpi; wide figures are redrawn narrower, so
  figure text prints at 7.5 pt or larger; multi-line plots get dash patterns
  that stay apart in black and white. Wide display equations are scaled to
  fit. Content unchanged. The book is 296 pages (was 252 A4 pages).
- **Explorers follow their sliders live.** Every "See it" explorer now
  redraws while a slider moves, not only when it is let go (also in the
  desktop app's JupyterLab and, from its next build, in ADCS Academy). This
  reverses AUD-45 (polhode, orbit elements, NEES/NIS and Wahba explorers
  redrew on release only). `gnclab.viz.slider()` refuses
  `continuous_update=False`; `tests/test_viz_live.py` checks that every
  explorer redraws in under 1.5 s (0.1 to 0.25 s on a laptop).
- **Faster explorers, same pictures.** Polhode explorer: the 14 paths are
  solved in one call and cached per I2 (0.7 s to 0.16 s per redraw); the
  paths are the same curves (antialiasing-level pixel differences: the
  solver now chooses one step sequence for all paths; they stay on the
  momentum sphere and energy ellipsoid to 1e-7). NEES/NIS Monte Carlo: runs
  go through the filter together, same random numbers (60 times faster;
  values equal to 1e-10). Wahba explorer: cached per slider pair, same
  numbers. CW explorer: transition matrices computed once, same numbers.

### Fixed

- **Textbook:** 4 lesson figures (m02.L2, m02.L3 x2, m03.L2) were missing
  from the book: a viz module imported during another lesson's figure run
  saved them under the wrong name.

## [0.14.3] - 2026-12-15

### Fixed

- Lecture videos: narration, slides and citations of 23 lectures now match
  Markley & Crassidis and Vallado (source audit, `AUDIT-sources.md`); slides
  no longer show a derivation result or a check-yourself answer.
- Lecture videos: the source citation moved from the bottom-right corner,
  where the players' controls cover it, to the top-right corner above the
  heading (visual audit VIS-14). The visual audit of the render now reports
  text that touches the citation. All 42 lectures are rendered again.

## [0.14.2] - 2026-12-15

### Added

- Layout tests: every lesson figure is checked for text that runs into
  other text (`tests/test_viz_layout.py`, matplotlib default font), and the
  home screen is checked in a browser at the smallest window size, in light
  and dark (`GNCLAB_UI=1 pytest tests/test_app.py -k layout`; new extra
  `ui` = Playwright; runs in CI).

### Changed

- **Desktop terminal panel:** it now runs the `gnclab` command itself, not
  through a shell. No shell prompt, no echoed command; when the command
  ends, the panel says "[finished: press Close]".
- **m08 L5 CW explorer:** starts with x0 = 100 m, so the first plot shows a
  trajectory (before: all offsets 0, an empty plot).
- **m03 L2 orbit-elements explorer:** axes in 1000 km.
- **`gnclab status`:** fits the terminal width (80 columns and more); the
  "REGRESSED" note is on its own line. `gnclab next` wraps under its text.

### Fixed

Visual audit (2026-12-15): every screen of the desktop app, the phone app
and every lesson figure was screenshotted and checked for overlaps.

- **Desktop home:** at the smallest window, lesson rows stack and all
  buttons stay in view; dark-mode links and buttons are readable (contrast
  4.5:1 or more); the JupyterLab tab no longer cuts the top of its menu
  bar; Refresh shows on Home only; modules show an open/close marker;
  chapter links look like links; the start page shows a spinner and a
  readable error in dark mode.
- **Figures:** 3-D axes have fewer, smaller tick labels that do not run
  into each other; legends and titles no longer cover data or each other
  (m02 L3, m03 L2, m05 L2-L4); log axes in m05 L4 have readable labels.
- **Explorers:** sliders fit a narrow notebook (value stays in view).

## [0.14.1] - 2026-12-15

### Fixed

Source verification audit (2026-12-15): all content and all 42 videos were
checked against Markley & Crassidis and Vallado (page images) and the cited
open sources. No wrong equation, sign or frame convention was found. These
fixes change exam statements, drills and one grader, but no simulation result.

- **m05 grader:** the stiff-case check of `kf_update` no longer rejects a
  correct Joseph-form update because of round-off. The case now stays well
  above double-precision resolution; the `kf_update` contract and Lesson 2
  state what floating point can promise.
- **m04 exam:** a statement on mean vs osculating elements in secular-rate
  formulas now agrees with Vallado §9.6.1, p. 650 and the lesson.
- **m08 interview:** the Hohmann vs bi-elliptic answer compares transfers
  between the same two orbits (Vallado Eq. 6-3, 6-5, Example 6-2).
- **m09 drill:** the gravity-loss drill only gives physically possible
  ascents (zero vertical speed at start and end), so the loss is positive.
- **Exam statements (all modules):** statements that a careful student
  could answer either way, or that rested on unsourced course advice, are
  reworded or replaced by sourced statements.
- **Drills (all modules):** prompts and "why" lines no longer print a
  derivation result of any module; they ask for your own result. The tool
  test and the answer-booklet filter now ignore spacing, `*`, brackets and
  `**` vs `^`.
- **m02:** the conservation-drift rule matches RK4 (the energy drift can
  fall faster than 16 per halving), and the project's convergence criterion
  no longer fails a correct simulator.
- **m01 grader:** the tiny-angle test checks the angle itself, as Lesson 1
  says; the sign hint of the kinematics test names the real cause.
- **m06 L1** teaches the NIS test with its source; **m08 L1** describes
  what the transfer-comparison plot really shows.
- Citations, wording and the `sources/mXX.md` tables corrected in all
  modules; `gnclab/constants.py` names its sources; glossary J2 entry,
  roadmap duration; the drone parts list asks you to check the motor KV.

## [0.14.0] - 2026-12-15

### Added

- **Offline module exam: `gnclab exam <module>`.** No Claude, no network,
  no other person: the course's own code builds and grades every question.
  10 questions from all lessons of the module: 5 problems with fresh
  numbers (aimed first at your 2 weakest concepts), 2 derivations checked
  by sympy, and 3 statement sets (a situation and 4 statements to mark true
  or false: conventions, failure modes, design trades, transfer). A problem
  or derivation gives 2 points or 0; a statement set 2 for 4 of 4 right, 1
  for 3 of 4. No feedback during the exam; the report names the gaps and
  the lessons to re-read, never the answers. Pass mark 7.0/10.
- 69 statement sets for the 10 modules (`gnclab/content/checks/`), checked
  by the new tool tests in `tests/test_exam.py`.
- Home screen (`gnclab app`, desktop app): a "Take the exam" button per
  module; `gnclab exam` steps in "Next" are buttons too.

- **Printable textbook.** Each release has `ADCS-Academy-Textbook.pdf`
  (A4, about 250 pages: one chapter per module, the lesson text and maths,
  the explorer figures, the programming exercises with their function
  contracts, the derivations, about 220 numbered exercises and the module
  project as homework) and a separate answer booklet
  `ADCS-Academy-Textbook-Answers.pdf` (numeric answers with the drill's "why"
  line only; no derivation results, no reference code). Build both with
  `python -m gnclab.book` (needs pandoc and XeLaTeX). The new workflow
  `book.yml` builds them on pull requests and attaches them to each
  release.

### Changed

- **The module gate no longer needs Claude.** A pass of the offline exam
  (kind `exam` in `progress/state.json`) opens the next module. The
  optional oral exam in Claude Code (`/examine`, kind `oral`) still counts,
  and so do earlier written-exam passes from the phone app (kind
  `written`), so no pass already earned is lost. `gnclab next` and
  `gnclab status` now point to `gnclab exam` and show "Module exam".
- File format: exam entries in `state.json` and `log.jsonl` can carry
  extra fields; the offline exam adds `format`, `points`, `most` and
  `seconds`. Older gnclab versions ignore them.
- Project briefs and drone labs: the project review is now a self-review
  against the acceptance criteria (`projects/mXX/REVIEW.md`); `/examine
  mXX project` is an optional outside review. README, getting started,
  roadmap, module template, desktop README and `CLAUDE.md`: Claude Code
  skills are optional extras.
- CI: new workflow `ci-retry` re-runs the failed jobs of a run when only
  GitHub's runners failed (for example "The job was not acquired by Runner"
  on `macos-latest`, which cancelled the desktop build on PR 114 twice). A
  real failure (test, build, timeout) is never re-run; at most 3 attempts.

### Removed

- **macOS support.** No intended user of the course has a Mac. Releases no
  longer carry the macOS desktop installers (`..._aarch64.dmg`,
  `..._x64.dmg`), and CI no longer tests on macOS (tool tests, fresh
  install, desktop app build). `gnclab.cbuild` drops its macOS code
  (`.dylib` names, the Mach-O `nm -m` reader). README, getting started and
  the desktop README now name the platforms: Linux, native Windows, WSL and
  the Android app. Releases that already have the macOS installers keep
  them.

### Fixed

- Drill (M10, quaternion renormalisation without a square root): the
  prompt and the "why" line no longer state the result of derivation
  m10.D5. A new tool test fails if any drill text contains a derivation
  result.

### Lesson corrections

- M10 L4: the confidence formula `alpha = 1 - confidence` is now shown as
  maths (it was printed as raw text).

## [0.13.0] - 2026-12-15

### Added

- Each course release now has the Android app attached: `ADCS-Academy.apk`
  (with `app-info.json`, which names the app version and the course release
  it was built from). The new workflow `android-app.yml` copies it from the
  app's build repository after each release. Each hour it also keeps the
  latest release on the newest app build. About an hour after a release,
  the app built from that release replaces the first copy.

### Changed

- The Android app is now called **ADCS Academy**. It has a new logo and app
  icon (adaptive icon, themed icon on Android 13 and newer). The download
  is `ADCS-Academy.apk`; until now it was `gnclab-lectures.apk`. Progress
  files from the old app still load. As before, uninstall the old app
  before you install a new one, and save your progress to a file first.
- Getting started, section 7: the app's new name, what it contains, and
  the course release as the download place.
- README: rewritten as a landing page with the ways to learn (desktop
  app, computer, ADCS Academy, lectures only) and the ADCS Academy logo.

## [0.12.1] - 2026-12-13

### Fixed

- Lectures: the Module 6 lecture 1 render no longer stops at its numeric
  self-check on some machines (Ubuntu 26.04, other C libraries). The
  finite-difference error curves now use correctly rounded values; the
  published video does not change.
- Lecture audio check: a digit with "'s" ("b 1's") counts as the spoken
  number ("b one's").

### Lesson corrections

- Lecture narration, so that every block has a clean voice take: M01 L1
  "So the two matrices differ.", M04 L4 "a value below one in a thousand",
  M05 L4 "the smoother's estimate of the next state". Same claims; the
  three lectures are re-rendered and the phone app rebuilt.

## [0.12.0] - 2026-12-13

### Added

- Desktop app for Windows, macOS (Apple silicon and Intel) and Linux
  (AppImage, .deb). Each release has the installers attached. The app
  brings its own Python, C compiler and course files: no Python, git or
  WSL install is needed. It opens a home screen with next steps, progress,
  Check, Drill, Derive, Review and Interview, JupyterLab in a tab, and a
  Lectures tab (stream, or keep a lecture offline). It shows a link when a
  newer version is out. The installers are not signed: see
  `docs/getting-started.md` step 0 for the first start.
- `gnclab app`: the same home screen in the browser, from a normal install.
- Native Windows support without WSL: Module 10 builds the C flight code as
  a `.dll` with MinGW gcc or `zig cc` (the `ziglang` package, a
  Windows-only dependency that pip installs).
- `python -m gnclab.course pack|sync`: installs and updates a course folder
  without git (used by the desktop app). Changed course files are backed up;
  your work in `workspace/`, `notebooks/`, `progress/` and `projects/mXX/`
  is never touched.

### Fixed

- Windows: saving progress no longer fails with "Permission denied" when
  two gnclab commands (for example a notebook and a terminal) save at the
  same moment, or while another one reads `state.json`.

### Lesson corrections

- M10 L3 "See it": the cell builds the library with `gnclab.cbuild`, so it
  also works on Windows.

## [0.11.3] - 2026-12-13

### Fixed

- Three lesson explorers no longer give away the answer to their "See it"
  question: the conic explorer (M03 L1) no longer prints the escape speed
  ratio, and the CW explorer (M08 L5) no longer prints n x0 in its title.
  The sampling explorer (M05 L1) counts the samples inside the 2-sigma
  ellipse only after you tick a box, so you predict the fraction first.

### Lesson corrections

- M05 L1 "See it": predict the 2-sigma fraction first, then tick the box
  to count the samples.

## [0.11.2] - 2026-12-12

### Changed

- `gnclab check`: a check that the grader could not run (skipped) is left out of the total, so it no longer keeps a lesson from counting as done (AUD-40).

### Fixed

- Lecture rendering: the speech check no longer reports correct narration as
  wrong. Numbers compare by value ("7,000" = "seven thousand", "2026" =
  "twenty twenty six"), units and same-sounding spellings match ("km",
  "Allen"), and a short word that starts a phrase after a pause is not a
  click. A narration block without a clean take now tries up to 20 takes
  instead of 6.

## [0.11.1] - 2026-12-12

### Changed

- `skip` in a drill passes the problem without a score; the concept keeps
  its place in the review queue. Type `q` (or press Ctrl-C) to stop a
  drill, review or interview; answers given so far are saved.
- `gnclab reset` deletes only the files that gnclab writes in `progress/`
  (and `PROGRESS.md`) and shows the folder; your other files stay.
- Command line options are checked: exam scores 0 to 10, counts of 1 or
  more, known module ids.
- `gnclab` starts faster: scipy and sympy load only when a command needs them.
- Removed the retired Markdown + Piper lecture pipeline (`gnclab/lectures.py`,
  `lectures/build/render.mjs`) and the `markdown` and `piper-tts` extras.

### Fixed

- Lesson, concept and derivation ids accept case and padding slips
  (`M1.l1`). An unknown id prints one line with the closest ids, and
  `review` skips concept ids that a newer version renamed.
- Angle drills compare answers on the circle: 180 and -179.995 deg are
  0.005 deg apart.
- Typed answers and derivation results are read without running Python
  code. Parse errors are one line ("write products with *"); drill answers
  accept `30 deg`. Exact-mode derivations say "use exact fractions" when
  the answer has decimals.
- `gnclab check`: a workspace file with a syntax error gives one message
  with the line, and the run is not recorded. Skipped checks show their
  reason instead of a raw tuple.
- `gnclab interview` names the drilled modules in the mock-interview
  pointer, says when the time limit passes, and says "type 0, 1 or 2".
- `gnclab status` columns line up for long lesson titles.
- Explorers: Bode title gives the gain margin in dB too; crossover lines
  and polhode curves differ by line style; the conic explorer warns when
  the orbit hits the Earth; the discretization demo names the unit of q;
  slow explorers redraw on slider release; the Euler explorer explains
  gimbal lock instead of showing a scipy warning.

### Lesson corrections

- Drill prompts say "row i, column j (counting from one)" everywhere.

## [0.11.0] - 2026-12-12

### Changed

- **gnclab needs Python 3.11 or newer** (3.11.5 or newer recommended).
  Python 3.10 reached end of life in October 2026, and some dependencies
  (pillow, tornado, soupsieve) no longer publish security fixes for it.
  On Python 3.10, make a new virtual environment with Python 3.11+ and
  install again: `pip install -e . -c constraints.txt`.

### Fixed

- The module 6 and 10 tool tests use the pristine stubs in `gnclab/stubs/`,
  so they stay green when you solve those modules in `workspace/`.

## [0.10.7] - 2026-12-11

### Changed

- Drill answers are checked with a relative tolerance by default. A small
  answer must now be given to about 3 to 4 significant figures. Each drill
  states the accepted error before you answer.

### Fixed

- The drill checker no longer accepts 0, half, double or ten times the
  true value when the answer is small.
- The "expected" value printed after a wrong answer now has enough digits,
  and it is always accepted by the checker (before, some values printed as
  `0.0000` or failed their own check).
- Every drill generator now has an independent check in the tool tests,
  and a test fails when a new generator has none. No wrong drill answer
  was found.

## [0.10.6] - 2026-12-11

### Changed

- git ignores `progress/` and `PROGRESS.md`. Your scores and the examiner's
  notes stay on your computer and are never uploaded. Back up `progress/`
  yourself, or set `GNCLAB_PROGRESS_DIR` to a folder that you back up.
  **Update:** if `git pull` stops because of `PROGRESS.md`, see "Once:
  `PROGRESS.md` is no longer in git" in the README.
- Install with the tested versions: `pip install -e . -c constraints.txt`.
- CI tests Python 3.10, 3.12 and 3.14 on Linux, Python 3.12 on macOS, and
  the lecture pipeline. A weekly job checks the tested versions for known
  vulnerabilities (pip-audit).

### Fixed

- The tool tests no longer depend on an unsolved `workspace/`: they use the
  pristine stubs in `gnclab/stubs/`, so solving lessons never turns the
  tool CI red. The end-to-end notebook run no longer hangs on explorer
  cells.

## [0.10.5] - 2026-12-11

### Changed

- Lesson notebooks are no longer in git. `gnclab lessons` builds them from
  the `.md` sources into `notebooks/mXX/`, which git ignores, so
  `git pull` of a lesson correction never collides with a notebook that
  you ran. Open them from there, for example
  `jupyter lab notebooks/m01/L1_frames_and_dcms.ipynb`.
- `gnclab lessons` lists the notebooks whose lesson text changed.
  `gnclab lessons --force` saves each old notebook to
  `notebooks/backup/<date_time>/` before it rebuilds it. `gnclab next`
  says when the notebook of your lesson is missing or out of date.
- **Update from 0.10.4 or older:** see "Once: update from gnclab 0.10 or
  older" in the README. `gnclab lessons` moves your old notebooks from
  `lessons/` to `notebooks/` unchanged.

### Fixed

- The first cell of each notebook turns on `%autoreload`, so the next cell
  uses your saved workspace code without a kernel restart.

### Lesson corrections

- M03 L2: `acos` gives the right range for the inclination but loses
  precision near 0° and 180°. A new cell shows it.
- M08 L3: the Gauss refinement loop needs a limit on the number of passes
  and a check that the ranges settle.
- M08 workspace and content headers: the relative-motion frame is RIC
  (Hill, Vallado RSW), not the course LVLH of M03 L4. Interview question
  m03.i10 no longer treats the two as the same.
- Every workspace header links `docs/conventions.md`.

## [0.10.4] - 2026-12-11

### Fixed

- Every slider in the lesson explorers now names its quantity, its frame
  where one applies, and its unit, for example "x0, radial, + away from
  Earth (m)" or "1st, yaw about axis 3 (deg)". Long labels show in full.
- The axis-angle, Euler and inertia explorers print their matrices as text
  below the figure, so you can zoom, copy and screen-read them.

## [0.10.3] - 2026-12-11

### Changed

- The review queue moves a concept up one box only when its review is due,
  so at most one box per day. A correct answer before the due date counts
  as practice. The retention line now says "next review in 7 days or more".
- `gnclab next` opens the next module only after an oral exam score of at
  least 7.0 (the examiner's pass mark). `gnclab status` shows the oral exam
  as PASS or FAIL.
- `grader_done` in `state.json` now means "the latest grader run passed"
  (state format version 2). `first_passed` keeps the first passing date.
  Version 1 files are migrated on load; the original is kept as
  `progress/state.v1.json.bak`. Grader records now include the gnclab version.

### Fixed

- A grader run that fails after an earlier pass now shows the lesson as
  REGRESSED in `status`, and `next` sends you back to it.
- A damaged `state.json` (invalid JSON, git merge conflict markers, newer
  format) now stops with the file name and recovery steps instead of a
  traceback. Each save keeps the previous state in `state.json.bak`.
- A notebook and a terminal that record results at the same time no longer
  lose an update (lock file `progress/state.lock`).
- `gnclab check` reads and writes its grader files and output as UTF-8, so a
  non-UTF-8 locale cannot break a grader run. The result is recorded before
  the check marks are printed, so a console that cannot show them no longer
  loses the result.

## [0.10.2] - 2026-12-11

### Added

- `gnclab check` prints "Running the <lesson> grader..." at once and has a
  time limit: `GNCLAB_CHECK_TIMEOUT` (default 300 s) or
  `check(lesson, timeout=...)` in a notebook.

### Fixed

- A grader that hangs (for example a solver that does not converge) now
  stops at the time limit, names the check that did not finish, and is not
  recorded.
- A grader file that cannot load now shows its error as a failed check, and
  a run in which no check ran shows pytest's output. Neither is recorded,
  so "0/0 checks passed" no longer appears.
- A crash of the grader process (for example a segmentation fault in the
  M10 C code) now fails only the check that crashed; the other checks still
  run.

## [0.10.1] - 2026-12-11

### Added

- `gnclab --version`. `gnclab status` and `PROGRESS.md` show the version;
  each `progress/log.jsonl` event records the version and a local time with
  its UTC offset.

### Changed

- Minimum versions: `jupyterlab>=4.6.4`, `pytest>=9.0.3` and, for lectures,
  `markdown>=3.8.1`, past known security advisories.

### Fixed

- The package docstring (`help(gnclab)`) no longer shows a derivation answer.
- The CLI no longer crashes in a console that is not UTF-8 (for example
  cp1252); progress files and lesson sources are read and written as UTF-8.
- After a non-editable install (`pip install .`), commands now stop with a
  message to install with `pip install -e .`, instead of reporting
  "0/0 checks passed".

## [0.10.0] - 2026-12-11

### Added

- Video lectures for Module 8: L1 (impulsive manoeuvres), L2 (Lambert's
  problem), L3 (initial orbit determination), L4 (batch least-squares
  orbit determination) and L5 (relative motion and Monte Carlo), each with
  a sources file and a verification record.

### Fixed

- Module 8 lessons L1 (Example 6-2 context, Table 6-3 share, a stray line
  in "Go deeper") and L3 (Herrick-Gibbs spacing wording).

## [0.9.1] - 2026-12-11

### Fixed

- Lecture voice: respellings for a lone lowercase "s", Phi, chi, Hohmann
  and bi-elliptic, so the speech engine says them as written.
- Module 5 lecture L3: reworded one line that the voice check heard as
  "V times X".

## [0.9.0] - 2026-12-11

### Added

- Video lectures for Module 7: L1 (linear systems), L2 (PID and loop
  shaping), L3 (state feedback), L4 (attitude control) and L5 (cascaded
  loops and allocation), each with a sources file and a verification
  record.

### Fixed

- Module 7 lessons L1 to L5: citation and wording fixes found in
  verification.

## [0.8.0] - 2026-12-11

### Added

- Video lectures for Module 9: L1 (ascent guidance), L2 (polynomial
  powered descent) and L3 (convex powered-descent guidance), each with a
  sources file and a verification record.

### Fixed

- Module 9 lessons and `sources/m09.md`: corrected citations (Hanson
  p. 319, Malyuta Fig. 11 on p. 34) and wording found in verification.

## [0.7.1] - 2026-12-11

### Fixed

- Module 1 lectures: clearer spoken wording for the current voice. L1 says
  "the first axis of N" (the voice ran "n one" into "none"); L2 says "At
  eighty degrees, it is three point five" (heard as "eighty-three point
  five" before). L1 to L3 were re-rendered and listen-checked.

## [0.7.0] - 2026-12-09

### Added

- Video lectures for Module 6: L1 (extended Kalman filter), L2 (sensor
  models and Allan variance), L3 (static attitude determination), L4
  (multiplicative EKF) and L5 (unscented Kalman filter).
- Video lectures for Module 10: L1 (6-DOF model), L2 (closed-loop SIL),
  L3 (flight code in C) and L4 (verification and validation).
- Each lecture has a sources file and a verification record.

### Fixed

- Module 6 lessons: the EKF gain also uses the Jacobians (L1); noise
  scaling, flicker noise, Markov drift and star-tracker wording (L2);
  static methods typically need no a priori estimate (L3); one Cholesky
  factor per update (L5).
- Module 10 lessons: rotor reaction torque wording (L1); absorption
  citation (L3).

## [0.6.0] - 2026-12-09

### Changed

- Hardware track: the drone is now a 1S whoop kit (Flywoo GOKU F405 HD
  AIO flight controller, Meteor75 Pro frame) at about 375 EUR instead of
  1,000-1,300 EUR. `hardware/drone.md` and `hardware/sourcing-germany.md`
  list parts, German shops, prices and the checks to do before ordering.
- Labs M03, M06, M07 and M09 follow the new kit: DFU flashing, a
  QMC5883L magnetometer on the I2C pads, a multimeter check at first
  power-up, and the Matek 3901-L0X range sensor over UART.
- Lesson M10 L1 states that the simulator's default vehicle is a 5-inch
  quadrotor and that the labs use the values of your own whoop.

## [0.5.0] - 2026-12-09

### Added

- Video lectures for Module 5: L1 (least squares), L2 (the Kalman filter),
  L3 (discretization and sensor error models) and L4 (filter consistency),
  each with a sources file and a verification record.
- `lectures/pipeline/`: tools for parallel lecture sessions: a container
  setup script with pinned constraints and a SHA-256-checked voice model,
  a conductor guide, a respelling test, a clip listen-check, and the ship
  and merge gates (`shipcheck.sh`, `safemerge.sh`).

### Changed

- CI: the workflow token has read-only repository access.

### Fixed

- Narration respelling so the voice says "Gauss" (it said "Goss").
- M05 L3 lesson: the Allan deviation is built in Module 6, not in this
  lesson.

## [0.4.0] - 2026-12-09

### Added

- Video lectures for M04 L2 (secular J2 effects and Sun-synchronous
  orbits), L3 (atmospheric drag and orbit lifetime) and L4 (TLEs, SGP4 and
  ground tracks), each with a sources file and a verification record.
- `lectures/pipeline/renderslot.sh`: runs at most two heavy render jobs at
  a time.

### Fixed

- The lecture take check compared spelled acronyms ("TLE", "QR") with a
  matrix-symbol reading ("matrix T, L E"), so every sentence with an
  acronym got false warnings and a worse take could be kept.
- Narration respelling so the voice says "osculating" (it said
  "oscillating").
- M04 L4 lesson: Vallado p. 170 is in section 3.4.4, not 3.4.3.

## [0.3.0] - 2026-12-09

### Added

- Video lectures for Module 3 (L1 the two-body problem, L2 classical
  orbital elements, L3 Kepler's equation and propagation, L4 frames and
  time) and M04 L1 (Cowell's method and the J2 acceleration), each with a
  sources file and a verification record.

### Fixed

- Narration respellings so the voice says precession, nutation, sidereal,
  apoapsis, oblate and perifocal correctly (it said "procession",
  "mutation", "side real", "apopesis", "ablate", "parafocal"). The M02 L3
  video is re-rendered with them.
- M04 L1 lesson: J2 is about 400 times J3 (Vallado's constants table), not
  "almost 1000 times"; the along-track error cite now points to pp. 520
  and 747. The same ratio is fixed in interview item m04.i01.

## [0.2.0] - 2026-12-08

### Added

- Video lectures for M01 L4 (attitude kinematics) and Module 2 L2–L4
  (Euler's equations, the axisymmetric body, numerical integration), each
  with a sources file and a verification record.
- Lecture pipeline tools in `lectures/pipeline/` (fast visual check, prompt
  filler, page-number fixer for the private book index) and container
  set-up and shipping notes in `HANDOFF.md`.
- Narration respelling for "coning".

### Fixed

- M01 L4 lesson cites the correct book section.
- M02 L3 lesson lists the three rotations without implying an order.

## [0.1.0]

- Untagged baseline at the commit "chore: autonomous workflow rules and
  narrow Claude permissions".
