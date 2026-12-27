# The ADCS Academy program

> **⚠ Contains answers.** `content/` holds the answers of the drills,
> derivations and exams. If you are learning, use the
> [commands](../docs/commands.md) and do not read this folder.

For people who change the program. How to start:
[CONTRIBUTING.md](../CONTRIBUTING.md).

| Part | Files |
| --- | --- |
| Command line | `cli.py` |
| Course content (answers!) | `content/mXX.py`; exam statements in `content/checks/` |
| Checks of the learner's code | `grading.py`, `pytest_plugin.py`, `cbuild.py` (C code); the checks themselves are in `../graders/` |
| Drills, derivations, exam, interview | `drills.py`, `derive.py`, `exam.py`, `interview.py` |
| Progress and reviews | `state.py`, `progress.py`, `retention.py`, `goal.py` |
| Lesson notebooks and their figures | `notebooks.py`, `viz*.py`, `worked.py` |
| Home screen (`adcs-academy app`) | `app/` |
| Course folder of the desktop app | `course.py` |
| Empty workspace files | `stubs/` (a copy of `../workspace/`) |
| Textbook | `book/` |
| Lecture videos | `lecture_*.py`, `narration.py`, `audio_audit.py`, `visual_audit.py` |
