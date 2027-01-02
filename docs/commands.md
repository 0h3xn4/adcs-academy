# Commands

You can do almost everything with buttons: run `adcs-academy app`, or use the
desktop app. This page is for people who like the terminal.

`m01.L1` means Module 1, lesson 1. `m01.D1` is derivation 1 of Module 1.
`adcs-academy <command> --help` shows all options of a command.

## The four that you need

| Command | What it does |
| --- | --- |
| `adcs-academy next` | Tells you what to do now. **Start each session with it.** |
| `adcs-academy check m01.L1` | Checks your code for a lesson. |
| `adcs-academy review` | Asks the problems that are due today, up to 15 (you can change that in the app's settings). `-n 5` asks up to 5. |
| `adcs-academy app` | Opens the home screen in your browser, with buttons for everything below. |

## Before and in a lesson

| Command | What it does |
| --- | --- |
| `adcs-academy recall m01.L2` | Problems on what the lesson builds on. |
| `adcs-academy pretest m01.L2` | One problem before you read the lesson. Not scored. |
| `adcs-academy entry m01.L2` | Entry test, if you know the lesson already. A full pass does the drill step. |
| `adcs-academy worked m01.L1` | A worked example: first all steps, then the last steps are yours. Without a lesson, it lists the lessons that have one. |
| `adcs-academy derive m01.D1` | Checks the final result of a derivation. Without an item, it lists all derivations. |
| `adcs-academy drill m01.L1` | Problems with new numbers, for a lesson or a whole module (`m01`). `skip` passes a problem, `q` stops. |
| `adcs-academy selfcheck m01.L1` | The "Check yourself" questions: type your answer, then see the key points. |
| `adcs-academy reflect m01.L1` | A note for yourself: what was hardest? |

## At the end of a module

| Command | What it does |
| --- | --- |
| `adcs-academy interview m01` | Timed interview questions. You score yourself. `-n 3` sets the number of questions, `-t 120` the seconds for each. |
| `adcs-academy exam m01` | The [module exam](how-it-works.md#the-module-exam). |

## Your progress

| Command | What it does |
| --- | --- |
| `adcs-academy status` | Your progress per lesson. `--write` also writes it to `PROGRESS.md`. |
| `adcs-academy goal 120` | Sets a weekly goal in minutes. `0` removes it. In the app: "Set a weekly goal" on Home. |
| `adcs-academy report retention` | How well you remember each lesson after some days. |
| `adcs-academy report alignment` | The goals of each lesson, and the exercises that test them. |
| `adcs-academy why` | Why the reviews come back later and feel hard. |

## Course files

| Command | What it does |
| --- | --- |
| `adcs-academy lessons` | Makes your lesson notebooks in `notebooks/`. A notebook that you did not edit gets a changed lesson text by itself; one with your edits is only listed. |
| `adcs-academy lessons --changed` | Also updates the notebooks with your edits. Your old ones are saved in `notebooks/backup/` first. |
| `adcs-academy lessons --force --module m01` | Makes the notebooks of a module again. Your old ones are saved in `notebooks/backup/` first. |
| `adcs-academy reset` | Shows what a reset would delete. `adcs-academy reset --yes` deletes your progress. |
| `adcs-academy exam-log` | Used by the [Claude Code extras](how-it-works.md#optional-extras-with-claude-code). You do not need it. |
