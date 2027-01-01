<img src="docs/img/adcs-academy-logo.svg" alt="ADCS Academy logo: a satellite inside a tilted attitude ring" width="112" align="right">

# ADCS Academy: spacecraft attitude control and GNC

[![latest release](https://img.shields.io/github/v/release/0h3xn4/adcs-academy?label=release)](https://github.com/0h3xn4/adcs-academy/releases/latest)
[![tool tests](https://github.com/0h3xn4/adcs-academy/actions/workflows/tool-tests.yml/badge.svg?branch=main)](https://github.com/0h3xn4/adcs-academy/actions/workflows/tool-tests.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

ADCS Academy is a free course on attitude determination and control (ADCS) and
on guidance, navigation and control (GNC) of spacecraft, launchers and landers.
You implement the methods yourself: attitude kinematics, orbit propagation,
Kalman filters, controllers and guidance laws, first in Python and at the end as
flight code in C. Automatic checks compare your code with independent
references.

**Who it is for:** engineers and software developers who work on satellites, and
master's students in aerospace engineering. You need Python and engineering
mathematics, but no background in spaceflight: see
[what you should know before](#what-you-should-know-before).

## Start here

| You have | Do this |
| --- | --- |
| **A Windows or Linux computer** | [Install the desktop app](docs/getting-started.md#a-desktop-app-windows-or-linux). One installer, no terminal. **Recommended for most people.** |
| **An Android phone** | [Install ADCS Academy](docs/getting-started.md#b-phone-app-android). The course as an offline app. |
| **Python and git on your computer** | [Set it up yourself](docs/getting-started.md#c-python-and-git). Best for the drone labs. |
| **A few minutes, to look at it** | [Download the introduction video](https://github.com/0h3xn4/adcs-academy/raw/main/videos/m00-L1.mp4) (about four minutes), [read the first lesson](lessons/m01/L1_frames_and_dcms.md) here on GitHub, or [download its lecture](https://github.com/0h3xn4/adcs-academy/raw/main/videos/m01-L1.mp4). |

More about the course: [common questions](docs/faq.md) and the
[roadmap](docs/roadmap.md) with the reasons for the order of the modules.

![The home screen of the desktop app on the first day: the next step, and buttons for each step](docs/img/screenshots/desktop-home.png)

## How a lesson works

1. **Lecture and text.** A video lecture with the theory, a computed example and
   the limits of the method, and a text for reference (10 minutes).
2. **Implementation.** You write the functions of the lesson in Python (in
   Module 10 also in C). Automatic checks test them against physical properties
   and independent references, and name what is wrong.
3. **Derivation.** You derive a key result on paper and type the final
   expression. Any equivalent form is accepted.
4. **Practice.** Short numerical problems with new numbers each time. They come
   back after days and weeks, so that you keep the material.

Each module ends with a project for your portfolio and an exam. The
command `adcs-academy next`, or the home screen of the app, always tells you what
to do now. More: [how the course works](docs/how-it-works.md).

## The ten modules

Every lesson and every video, with links:
**[list of all lessons](lessons/README.md)**.

| # | Module | Topics |
| --- | --- | --- |
| 1 | [Attitude](lessons/README.md#module-1-attitude-representations-and-kinematics) | direction cosine matrices, Euler angles, quaternions, attitude kinematics |
| 2 | [Rigid-body dynamics](lessons/README.md#module-2-rigid-body-dynamics-and-numerics) | inertia tensor, Euler's equations, spin stability, gravity-gradient torque, integrators |
| 3 | [Orbits I](lessons/README.md#module-3-orbital-mechanics-i-the-two-body-problem) | two-body problem, orbital elements, Kepler's equation, frames and time systems |
| 4 | [Orbits II](lessons/README.md#module-4-orbital-mechanics-ii-perturbations-and-propagation) | J2, Sun-synchronous orbits, atmospheric drag and lifetime, TLEs and SGP4 |
| 5 | [Estimation I](lessons/README.md#module-5-estimation-i-least-squares-and-the-kalman-filter) | least squares, Kalman filter, discretisation, consistency tests, smoothing |
| 6 | [Estimation II](lessons/README.md#module-6-estimation-ii-ekf-mekf-and-ukf-for-navigation) | EKF, sensor models, Allan variance, static attitude determination, MEKF, UKF |
| 7 | [Control](lessons/README.md#module-7-control) | linear systems, PID and loop shaping, state feedback, attitude control, cascaded loops |
| 8 | [Flight dynamics](lessons/README.md#module-8-flight-dynamics-manoeuvres-lambert-orbit-determination) | impulsive manoeuvres, Lambert's problem, orbit determination, relative motion, Monte Carlo |
| 9 | [Guidance](lessons/README.md#module-9-guidance-ascent-and-powered-descent) | gravity turn, linear tangent steering, polynomial and convex powered descent |
| 10 | [Integration](lessons/README.md#module-10-6-dof-integration-flight-code-in-c-and-vv) | 6-DOF simulation, software-in-the-loop, flight code in C, verification and validation |

The whole course takes about 34 weeks at 5 to 10 hours per week. There is
also an optional [drone project](labs/README.md): your own code flies a
small drone.

> **For learning only, without any warranty.** Drones can injure people, and
> lithium batteries can burn. Please read the
> [disclaimer](docs/disclaimer.md).

## What you should know before

- **Python:** you can write and call functions and work with numpy arrays.
- **Mathematics:** vectors, matrices and eigenvalues, derivatives, and ordinary
  differential equations.
- **Spaceflight:** no background. The lessons define the terms that they use, and
  there is a [glossary](docs/glossary.md).

You need C only for Module 10 and the drone labs.

## What is inside

- 42 lessons, each with a video lecture (19 to 27 minutes, with subtitles)
- About 400 automatic checks for your code
- 75 derivations on paper
- Practice problems for 123 concepts, with new numbers each time
- 10 portfolio projects and 10 offline exams
- 119 interview questions for ADCS, GNC and flight dynamics jobs
- 8 drone labs with 9 videos, one of them on NASA's flight software cFS
- A [printable textbook](docs/getting-started.md#d-printable-textbook) (PDF)

Every technical statement cites a published source that was read for it.
Here is the **[list of all sources](docs/sources.md)**.

## Validated with established tools

The problems, formulas, figures and code checks were compared with programs
that the space industry uses, for example NASA's SPICE, Basilisk, Orekit and
MuJoCo: 376 checks with more than 11,000 comparisons, and all agree. The
**[validation report](docs/validation.md)** shows each comparison, and also what
is *not* validated. The comparison runs again each week.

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
| see how the course was checked | [Validation report](docs/validation.md) |
| know what the course is not made for | [Disclaimer](docs/disclaimer.md) |
| see what changed | [Changelog](CHANGELOG.md) |
| report a mistake or ask something | [Open an issue](https://github.com/0h3xn4/adcs-academy/issues/new/choose) |
| help to improve the course | [Contributing](https://github.com/0h3xn4/adcs-academy/blob/main/CONTRIBUTING.md) |

The full list of pages is in [docs/](docs/README.md).

## More pictures

<details>
<summary>Desktop app: lesson, lecture, exam</summary>

![A lesson in the desktop app](docs/img/screenshots/desktop-notebook.png)

![The overview of all lectures](docs/img/screenshots/desktop-lectures.png)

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
| `notebooks/` | your copies of the lessons to run and edit; made by `adcs-academy lessons` |
| [`projects/`](projects/README.md) | the module projects |
| [`labs/`](labs/README.md), [`hardware/`](hardware/README.md) | the drone labs, and the parts to buy |
| [`videos/`](https://github.com/0h3xn4/adcs-academy/tree/main/videos) | all lecture videos, with subtitles |
| [`docs/`](docs/README.md) | guides and reference pages |
| `progress/` | your results; they stay on your computer |
| **⚠ Contain answers: do not open them while you learn** | |
| `graders/`, `adcs_academy/`, `tests/` | the automatic checks and the program behind the course |
| [`validation/`](https://github.com/0h3xn4/adcs-academy/tree/main/validation) | the comparison with other programs ([report](docs/validation.md), without answers) |
| [`sources/`](sources/README.md) | which book page supports which statement |
| **For people who work on the course** | |
| `lectures/`, `desktop/` | how the videos and the desktop app are made |
| `archive/` | the first version of the course; not used any more |

(Until December 2026 this repository was called `adcs-gnc-self-study`. Old
links still work.)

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
