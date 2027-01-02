# Module template (for building new modules)

For people who build the course, not for learners. How to start:
[CONTRIBUTING.md](https://github.com/0h3xn4/adcs-academy/blob/main/CONTRIBUTING.md).

Every module has the same parts. Copy the structure of Module 1.

| Part | File(s) | Notes |
| --- | --- | --- |
| Content | `adcs_academy/content/mXX.py` | `Module` object: lessons, concepts with drill generators, derivations, interview questions. Register it in `adcs_academy/content/__init__.py`. Starts with a SPOILER WARNING. |
| Exam statement sets | `adcs_academy/content/checks/mXX.py` | `CHECKS`: at least 6 situations, each with true and false statements (at least 2 of each), covering every lesson. The offline exam (`adcs-academy exam`) uses them for its "why" part; rules in `adcs_academy/content/checks/__init__.py`, checked by `tests/test_exam.py`. The module also needs at least 5 concepts and 2 derivations. |
| Lessons | `lessons/mXX/LN_<name>.md` | Sections: header (read/work time, grader), objectives, Read (≈ 10 min, starts with "Recall first"), See it, Do it, Derive it, Drill it, Check yourself, Go deeper. Build notebooks with `adcs-academy lessons`. Add each lesson to `lessons/README.md` and the project to `projects/README.md` (`tests/test_docs.py` checks both). |
| Workspace stub | `workspace/mXX_<name>.py` | Function contracts with docstrings and conventions; bodies `raise NotImplementedError`. |
| Pristine stub copy | `adcs_academy/stubs/mXX_<name>.py` | The same file as the workspace stub. The tool tests and the e2e run use this copy, so CI stays green when the learner solves `workspace/`. Change both copies together; `tests/test_stubs.py` checks the signatures. |
| Graders | `graders/mXX/test_lN_*.py` | Property tests plus an **independent** reference (scipy, Basilisk, Orekit, …). One-line docstring = check title. Failure messages say what is wrong, never how to fix it. `graders/mXX/_support.py` imports `_Workspace`, `arr` and `fmt` from `graders/_common.py`; physical constants stay a local copy (`tests/test_constants.py` checks it). |
| Project | `projects/mXX_<name>.md` | Scenario, tasks, acceptance criteria, self-review in `projects/mXX/REVIEW.md` (optional outside review: `/examine mXX project`). |
| Tool tests | `tests/test_*.py` | Drill answers and derivation targets checked against independent references. |
| Validation | `validation/mXX.py` | Every problem type and derivation compared with an established tool, see [below](#validation-against-established-tools-mandatory). |
| Sources | `sources/mXX.md`, `docs/sources.md` | Which page supports which statement; the full reference of each new source ([sources policy](sources-policy.md)). |
| Lectures | `lectures/mXX/`, `videos/` | One video for each lesson ([lectures/README.md](https://github.com/0h3xn4/adcs-academy/blob/main/lectures/README.md)). |

## Lesson rules

- Short read first, then active work. The first graded success in under an hour.
- Give conventions and definitions. Leave the key step of each exercise to the learner.
- Each lesson: 2–4 concepts for the review queue, 1–2 derivations.

## Validation against established tools (mandatory)

Each problem type and derivation needs a check with a trusted tool in
`validation/mXX.py`. The rules are in
[validation/README.md](https://github.com/0h3xn4/adcs-academy/blob/main/validation/README.md).
`tests/test_validation.py` fails without the check.

## Grader validation (mandatory)

1. Write a reference solution **outside the repo** (scratchpad). Never commit it.
2. Run the graders against it: `ADCS_ACADEMY_WS_MXX=ref_module PYTHONPATH=<dir> pytest graders/mXX`. All must pass.
3. Write wrong variants (convention flips, naive numerics, off-by-factor). Each must fail at least one check, ideally with a diagnostic hint.
4. Run `pytest tests/` for the tool itself.
