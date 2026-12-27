# Commands

You can do almost everything with buttons: run `gnclab app`, or use the
desktop app. This page is for people who like the terminal.

`m01.L1` means Module 1, lesson 1. `m01.D1` is derivation 1 of Module 1.
`gnclab <command> --help` shows all options of a command.

## The four that you need

| Command | What it does |
| --- | --- |
| `gnclab next` | Tells you what to do now. **Start each session with it.** |
| `gnclab check m01.L1` | Checks your code for a lesson. |
| `gnclab review` | Asks the problems that are due today. |
| `gnclab app` | Opens the home screen in your browser, with buttons for everything below. |

## Before and in a lesson

| Command | What it does |
| --- | --- |
| `gnclab recall m01.L2` | Problems on what the lesson builds on. |
| `gnclab pretest m01.L2` | One problem before you read the lesson. Not scored. |
| `gnclab entry m01.L2` | Entry test, if you know the lesson already. A full pass does the drill step. |
| `gnclab worked m01.L1` | A worked example: first all steps, then the last steps are yours. Without a lesson, it lists the lessons that have one. |
| `gnclab derive m01.D1` | Checks the final result of a derivation. Without an item, it lists all derivations. |
| `gnclab drill m01.L1` | Problems with new numbers, for a lesson or a whole module (`m01`). `skip` passes a problem, `q` stops. |
| `gnclab selfcheck m01.L1` | The "Check yourself" questions: type your answer, then see the key points. |
| `gnclab reflect m01.L1` | A note for yourself: what was hardest? |

## At the end of a module

| Command | What it does |
| --- | --- |
| `gnclab interview m01` | Timed interview questions. You score yourself. `-n 3` sets the number of questions, `-t 120` the seconds for each. |
| `gnclab exam m01` | The [module exam](how-it-works.md#the-module-exam). |

## Your progress

| Command | What it does |
| --- | --- |
| `gnclab status` | Your progress per lesson. `--write` also writes it to `PROGRESS.md`. |
| `gnclab goal 120` | Sets a weekly goal in minutes. `0` removes it. |
| `gnclab report retention` | How well you remember each lesson after some days. |
| `gnclab report alignment` | The goals of each lesson, and the exercises that test them. |
| `gnclab why` | Why the reviews come back later and feel hard. |

## Course files

| Command | What it does |
| --- | --- |
| `gnclab lessons` | Makes your lesson notebooks in `notebooks/`. It never changes a notebook that you already have; it lists the ones whose lesson text changed. |
| `gnclab lessons --force --module m01` | Makes the notebooks of a module again. Your old ones are saved in `notebooks/backup/` first. |
| `gnclab reset` | Shows what a reset would delete. `gnclab reset --yes` deletes your progress. |
| `gnclab exam-log` | Used by the [Claude Code extras](how-it-works.md#optional-extras-with-claude-code). You do not need it. |
