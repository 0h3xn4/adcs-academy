<img src="docs/img/adcs-academy-logo.svg" alt="ADCS Academy logo: a satellite inside a tilted attitude ring" width="112" align="right">

# gnclab: learn how spacecraft find their way

[![latest release](https://img.shields.io/github/v/release/0h3xn4/adcs-academy?label=release)](https://github.com/0h3xn4/adcs-academy/releases/latest)
[![tool tests](https://github.com/0h3xn4/adcs-academy/actions/workflows/tool-tests.yml/badge.svg?branch=main)](https://github.com/0h3xn4/adcs-academy/actions/workflows/tool-tests.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

How does a satellite know where it points, and how does it turn? How does a
rocket reach orbit, and how does a lander touch down softly? gnclab is a
free course that teaches you to answer these questions **by building the
software yourself**, step by step.

The subject has two names that you will see everywhere:

- **ADCS**: attitude determination and control system. *Attitude* means
  which way the spacecraft points.
- **GNC**: guidance, navigation and control. Where to go, where you are,
  and how to get there.

## Start here

| You have | Do this |
| --- | --- |
| **A Windows or Linux computer** | [Install the desktop app](docs/getting-started.md#a-desktop-app-windows-or-linux). One installer, no terminal. **Best choice for most people.** |
| **An Android phone** | [Install ADCS Academy](docs/getting-started.md#b-phone-app-android). The course as an offline app. |
| **Python and git on your computer** | [Set it up yourself](docs/getting-started.md#c-python-and-git). Best for the drone labs. |
| **Only five minutes** | [Read the first lesson](lessons/m01/L1_frames_and_dcms.md) here on GitHub, or [download its video](https://github.com/0h3xn4/adcs-academy/raw/main/videos/m01-L1.mp4). |

Not sure if the course is for you? Read
[what you should know before](#what-you-should-know-before) and the
[common questions](docs/faq.md).

![The home screen of the desktop app on the first day: the next step, and buttons for each step](docs/img/screenshots/desktop-home.png)

## How a lesson works

1. **Watch or read.** One video lecture and a 10-minute text.
2. **Build it.** You write a few short Python functions. An automatic
   check tells you at once which ones are right.
3. **Work it out on paper.** You derive a formula, type your result, and
   the computer checks it.
4. **Practise.** Short problems with new numbers each time. They come back
   some days later, so that you do not forget them.

Each module ends with a project for your portfolio and an exam. The
command `gnclab next`, or the home screen of the app, always tells you what
to do now. More: [how the course works](docs/how-it-works.md).

## The ten modules

Every lesson and every video, with links:
**[list of all lessons](lessons/README.md)**.

| # | Module | You learn to |
| --- | --- | --- |
| 1 | [Attitude](lessons/README.md#module-1-attitude-representations-and-kinematics) | describe which way a spacecraft points |
| 2 | [Rotating bodies](lessons/README.md#module-2-rigid-body-dynamics-and-numerics) | predict how it spins and tumbles |
| 3 | [Orbits I](lessons/README.md#module-3-orbital-mechanics-i-the-two-body-problem) | compute where a satellite is on its orbit |
| 4 | [Orbits II](lessons/README.md#module-4-orbital-mechanics-ii-perturbations-and-propagation) | add the Earth's shape and air drag |
| 5 | [Estimation I](lessons/README.md#module-5-estimation-i-least-squares-and-the-kalman-filter) | get a good estimate from noisy measurements |
| 6 | [Estimation II](lessons/README.md#module-6-estimation-ii-ekf-mekf-and-ukf-for-navigation) | find the attitude from sensor data |
| 7 | [Control](lessons/README.md#module-7-control) | make a vehicle turn and hold its attitude |
| 8 | [Flight dynamics](lessons/README.md#module-8-flight-dynamics-manoeuvres-lambert-orbit-determination) | plan manoeuvres and determine orbits |
| 9 | [Guidance](lessons/README.md#module-9-guidance-ascent-and-powered-descent) | steer a launcher up and a lander down |
| 10 | [All together](lessons/README.md#module-10-6-dof-integration-flight-code-in-c-and-vv) | simulate, code and test a full vehicle |

The whole course takes about 34 weeks at 5 to 10 hours per week. There is
also an optional [drone project](labs/README.md): your own code flies a
small drone.

> **For learning only, without any warranty.** Drones can injure people, and
> lithium batteries can burn. Please read the
> [disclaimer](docs/disclaimer.md).

## What you should know before

- **Python, the basics:** you can write a function and use numpy arrays.
- **Maths:** vectors, matrices, derivatives, and what a differential
  equation is.
- **Spacecraft:** nothing. The course starts at the beginning.

You need C only for Module 10 and the drone labs.

## What is inside

- 42 lessons, each with a video lecture (22 to 34 minutes, with subtitles)
- About 400 automatic checks for your code
- 75 derivations on paper
- Practice problems for 123 concepts, with new numbers each time
- 10 portfolio projects and 10 offline exams
- 119 interview questions, for a job in the field
- 7 drone labs with 9 videos
- A [printable textbook](docs/getting-started.md#d-printable-textbook) (PDF)

Every technical statement cites a published source that was read for it.
Here is the **[list of all sources](docs/sources.md)**.

## Find what you need

| I want to… | Go to |
| --- | --- |
| install or update the course | [Getting started](docs/getting-started.md) |
| fix an installation problem | [When something does not work](docs/getting-started.md#when-something-does-not-work) |
| see all lessons and videos | [List of all lessons](lessons/README.md) |
| understand checks, reviews and exams | [How the course works](docs/how-it-works.md) |
| look up a command | [Commands](docs/commands.md) |
| look up an abbreviation | [Glossary](docs/glossary.md) |
| check a sign, a frame or a unit | [Conventions](docs/conventions.md) |
| build the drone | [Drone labs](labs/README.md) |
| get an answer to a common question | [Common questions](docs/faq.md) |
| see which books and papers the course uses | [Sources](docs/sources.md) |
| know what the course is not made for | [Disclaimer](docs/disclaimer.md) |
| see what changed | [Changelog](CHANGELOG.md) |
| report a mistake or ask something | [Open an issue](https://github.com/0h3xn4/adcs-academy/issues/new/choose) |
| help to improve the course | [Contributing](https://github.com/0h3xn4/adcs-academy/blob/main/CONTRIBUTING.md) |

The full list of pages is in [docs/](docs/README.md).

## More pictures

<details>
<summary>Desktop app: lesson, lecture, exam</summary>

![A lesson in the desktop app](docs/img/screenshots/desktop-notebook.png)

![The lecture player](docs/img/screenshots/desktop-lectures.png)

![The exam runs offline inside the app](docs/img/screenshots/desktop-exam.png)

</details>

<details>
<summary>ADCS Academy, the Android app</summary>

<p>
<img src="docs/img/screenshots/phone-learn.png" alt="Learn tab: the next lesson and the module list" width="150">
<img src="docs/img/screenshots/phone-lesson.png" alt="A lesson: its video and what you can do after it" width="150">
<img src="docs/img/screenshots/phone-player.png" alt="The lecture player" width="150">
<img src="docs/img/screenshots/phone-drill.png" alt="Practice problems and self-check questions in a lesson" width="150">
<img src="docs/img/screenshots/phone-exam.png" alt="The start page of a module exam" width="150">
</p>

</details>

## What the folders are

If you use the desktop app or the phone app, you do not need the folders
on this page. If you use git, you work in the first group.

| Folder | What is in it |
| --- | --- |
| **For learners** | |
| [`lessons/`](lessons/README.md) | the lesson texts |
| `workspace/` | **your code**: one Python file per module, with empty functions to fill in |
| `notebooks/` | your copies of the lessons to run and edit; made by `gnclab lessons` |
| [`projects/`](projects/README.md) | the module projects |
| [`labs/`](labs/README.md), [`hardware/`](hardware/README.md) | the drone labs, and the parts to buy |
| [`videos/`](https://github.com/0h3xn4/adcs-academy/tree/main/videos) | all lecture videos, with subtitles |
| [`docs/`](docs/README.md) | guides and reference pages |
| `progress/` | your results; they stay on your computer |
| **⚠ Contain answers: do not open them while you learn** | |
| `graders/`, `gnclab/`, `tests/` | the automatic checks and the program behind the course |
| [`sources/`](sources/README.md) | which book page supports which statement |
| **For people who work on the course** | |
| `lectures/`, `desktop/` | how the videos and the desktop app are made |
| `archive/` | the old course from before gnclab; not used any more |

You will see two names. **gnclab** is the course and its program. **ADCS
Academy** is the same course as an Android app, and this repository is named
after it (until December 2026 it was `adcs-gnc-self-study`; old links still work).

## Sources and credits

The course explains published methods in its own words, with its own pictures
and examples. The four main books are:

- F. L. Markley, J. L. Crassidis: *Fundamentals of Spacecraft Attitude
  Determination and Control*, Springer, 2014
- D. A. Vallado: *Fundamentals of Astrodynamics and Applications*, 4th
  edition, Microcosm Press, 2013
- K. J. Åström, R. M. Murray: *Feedback Systems*, 2nd edition, 2020,
  [free online](https://fbswiki.org)
- J. R. Carpenter, C. N. D'Souza (editors): *Navigation Filter Best
  Practices*, NASA/TP-2018-219822, 2018,
  [free online](https://ntrs.nasa.gov/citations/20180003657)

All other papers, reports, data sheets, web pages, software and fonts are in
the **[list of all sources](docs/sources.md)**. All rights in the sources
belong to their authors and publishers.

Texts, exercises, code, pictures and videos were made with the help of AI and
checked against the sources. The voice in the videos is an AI voice, modelled
on the author's own voice.

## Disclaimer

The course, its code, the apps, the textbook and the videos are **for learning
only**. They can contain errors and come without any warranty. Do not use them
as the only basis for decisions about real hardware, flights or safety. You
use them at your own risk; liability is excluded as far as the law allows.

The authors, publishers, agencies and companies named as sources have not
checked, approved or endorsed the course, and it is not connected with them.
Names and trademarks belong to their owners.

**Drone project:** drones can injure people, and lithium batteries can burn.
Read the safety section of each lab before you power anything. Rules and
prices are as of December 2026 and for Germany. This is not legal advice. No
product shown is sponsored.

The full text is on the [disclaimer page](docs/disclaimer.md).

## License

[MIT](LICENSE): you may use, copy and change everything here, except the
videos. The files in `videos/` are under
[CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/): share
them unchanged, with credit to ADCS Academy, and not for money.
