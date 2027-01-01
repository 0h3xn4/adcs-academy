# Validation against established tools

**⚠ SPOILER WARNING: the scripts here compute answers of the course's problems
and derivations. Do not read them while you learn.** The results without
answers are in [docs/validation.md](../docs/validation.md).

```bash
pip install -e ".[test]" -c constraints.txt
pip install -r validation/requirements.txt      # also needed: Java 17 or newer, R 4, gcc
python -m validation.run m03 -v                 # one module, every check
python -m validation.run -j 4 -o validation/results.json    # everything, about 1 minute
python -m validation.report                     # writes docs/validation-results.md
```

| File | What it checks |
| --- | --- |
| `m01.py` to `m10.py` | the practice problems and derivations of a module |
| `x_figures.py`, `x_constants.py` | figures, constants, tables, worked examples, SGP4 |
| `x_lessons.py`, `x_lectures.py` | numbers that the texts and slides state |
| `x_graders.py` | the reference functions inside the graders |
| `x_app.py` | exam, typed answers, review dates, messages of the drone labs |
| `phone.py` | the phone app's Python engine against CPython |
| `access.py` | the desktop app with axe-core (WCAG 2.2 AA) |
| `tools.py` | starts the tools and translates conventions |
| `core.py`, `run.py`, `report.py` | the engine, the command, the results page |

## Rules for a new check

- A new problem type or derivation needs a check here.
  `tests/test_validation.py` fails without one.
- Compute the answer with the other tool from the printed text. Never copy the
  course's formula.
- If no tool exists, write `kind=REIMPLEMENTED`, and name it in the report under
  "What is not validated".
- Do not raise an allowed difference to make a check pass. Find the reason.
- Functions that call the tools in place of the learner's code would be
  solutions. They must not be committed.
