# Common questions

## Before you start

**Is it free?**
Yes. The course and the apps are free, under the [MIT licence](../LICENSE).
The videos are free too: you may share them unchanged, with credit, but not
for money
([licence](https://creativecommons.org/licenses/by-nc-nd/4.0/)). Only the optional drone costs money (see
[hardware](../hardware/README.md)).

**Can I trust the content?**
The problems, formulas, figures and code checks were compared with
established programs such as NASA's SPICE, Basilisk and Orekit. The
[validation report](validation.md) shows the results and the limits.

**Who is the course for?**
For engineers and software developers who work on satellites, and for master's
students in aerospace engineering. It also suits you if you prepare for a job in
ADCS, GNC or flight dynamics.

**What do I need to know before?**
Basic Python (functions, numpy arrays) and engineering mathematics (vectors,
matrices, eigenvalues, derivatives, ordinary differential equations). You need no
background in spaceflight. C comes only in Module 10 and in the drone labs.

**How long does it take?**
About 34 weeks at 5 to 10 hours per week. A lesson needs 1 to 4 hours. The
[list of lessons](../lessons/README.md) gives the time for each one.

**Do I need to buy the textbooks?**
No. The lessons explain what you need and name the page in the book. The
two main books are useful if you want to go deeper (see
[reference literature](glossary.md#reference-literature)).

**Do I need the drone?**
No. The drone labs are an extra. All lessons and exams work without it.
One project (Module 6) also uses a recording from a real motion sensor. The
drone's flight controller on your desk is enough for that; nothing has to
fly.

**Do I need an AI assistant or Claude?**
No. Nothing in the course needs one, and the exams run without a network.
See [optional extras](how-it-works.md#optional-extras-with-claude-code).

**Does it work on a Mac or an iPhone?**
There is no app for them. On an iPhone you can watch the
[videos](../lessons/README.md) and read the lessons here on GitHub. macOS is
not supported or tested.

**Where does the content come from?**
From books, NASA reports, papers and data sheets that were read for the
course. See the [list of all sources](sources.md). The texts and videos were
made with the help of AI and checked against these sources.

**Can I use the results or the code for a real spacecraft or drone?**
The course is for learning only and comes without any warranty. Do not use it
as the only basis for decisions about real hardware, flights or safety. See
the [disclaimer](disclaimer.md).

**Is the exam an official certificate?**
No. The exams are for your own practice.

## While you learn

**What do I do next?**
Look at the home screen of the app, or run `adcs-academy next`.

**All checks are red. Is something broken?**
No. At first, every function in `workspace/` is empty, and the check says
"not implemented yet". Each check turns green when your function is right.

**I am stuck. Where are the solutions?**
The course does not show them, on purpose: you learn by finding them. The
check names what is wrong. Read that section of the lesson again, watch the
video, then try again. The textbook has a separate
[answer booklet](getting-started.md#d-printable-textbook) for its printed
exercises.

**Why should I not open `graders/`, `adcs_academy/`, `tests/` and `sources/`?**
They contain answers.

**I know this lesson already. Can I skip it?**
You can take its entry test, for example `adcs-academy entry m01.L2`. A full pass
does the practice step of the lesson for you.

**I failed an exam. What now?**
Nothing is lost. The report names the lessons to read again. You can take
the exam again; the numbers are new each time.

**What does a name like `m01.L2` mean?**
Module 1, lesson 2. `m01.D3` is derivation 3 of Module 1. `h01.L4` is
video 4 of the drone series, and `m00.L1` is the introduction video.

## Your data

**Where is my progress?**
On your computer, in the folder `progress/`. In the phone app, it is on
the phone. Your results are not sent anywhere.

**Do the phone and the computer share my progress?**
No. Each one keeps its own.

**How do I make a backup?**
Copy the folders `workspace/`, `notebooks/`, `projects/` and `progress/`.
In the phone app, use Progress, "Save progress to a file".

**How do I start again from zero?**
See [start again from zero](setup-details.md#start-again-from-zero).

## Settings

**Where are the settings?**
In the desktop app: the Settings button at the top right, File > Settings, or
Ctrl and the comma key. In the phone app: the settings button at the top
right. A change works at once, and the app keeps it.

**What can I change?**

| Setting | Desktop app | Phone app |
| --- | --- | --- |
| Theme: as the computer or phone, light, or dark | yes, JupyterLab too | yes |
| Text size | yes | yes |
| Size of the code in the editor | in JupyterLab's own settings | yes |
| Speed and subtitles of the lectures | yes | yes |
| Keep all lectures offline, or delete them | yes | not needed: they are all in the app |
| Problems in one review (5 to 30, or all) | yes | yes |
| Weekly goal | yes | yes |
| Keep the screen on while you learn | no | yes |
| Open the course folder | yes | no |
| Look for new versions | yes | no |

<p>
<img src="img/screenshots/desktop-settings.png" alt="The settings of the desktop app" width="480">
<img src="img/screenshots/phone-settings.png" alt="The settings of the phone app" width="186">
</p>

"Reset settings" sets them back. It does not touch your progress, your goal
or your files.

**Does the desktop app need the network?**
Only for the videos that you did not save, and once a day to look for a new
version. You can turn that off in the settings.

## Something is wrong

**The installation does not work.**
See [when something does not work](getting-started.md#when-something-does-not-work).

**I found a mistake in the course.**
Please [open an issue](https://github.com/0h3xn4/adcs-academy/issues/new/choose)
and name the lesson. You need a free GitHub account for that.
