# Contributing

Thank you for your help. Small reports are welcome too.

## Report a mistake or ask something

[Open an issue](https://github.com/0h3xn4/adcs-academy/issues/new/choose)
and choose a form. Name the lesson or the check, for example `m03.L2`. You do
not need to know git for this.

Issues are public. **Do not post solutions** to the exercises, and no
private data.

## Change a text

1. Open the file on GitHub and tap the pencil. GitHub makes a copy for you.
2. Change the text and send it as a pull request.

- Every technical statement needs a source that you have read:
  [sources policy](docs/sources-policy.md). Add the source with authors, full
  title, year and link to the [list of all sources](docs/sources.md). A test
  looks for missing papers.
- Write for engineers, software developers and master's students: precise terms,
  units and assumptions, no stories or everyday comparisons. Keep the sentences
  short. Many readers do not speak English as their first language, and many are
  new to ADCS and GNC: define a term when it first appears.
- Lesson texts are in `lessons/`. If you add a lesson, add it to the
  [list of lessons](lessons/README.md) too. A test compares them.

## Change the program

```bash
pip install -e ".[test]" -c constraints.txt
ADCS_ACADEMY_PROGRESS_DIR=/tmp/prog python -m pytest tests -q
```

The variable keeps the tests away from your own `progress/` folder. GitHub runs
more checks on each pull request: the whole course from start to end, the home
screen in a browser and, if you change exercises, lessons or checks, the
comparison with [established tools](validation/README.md).

| Where | What it is |
| --- | --- |
| `adcs_academy/` | the program: commands, exam, reviews, home screen ([map](adcs_academy/README.md)) |
| `adcs_academy/content/` | the exercises and answers of each module |
| `graders/` | the automatic checks of the learner's code |
| `validation/` | the comparison of the course with established tools ([README](validation/README.md)) |
| `labs/cfs/` | the tool and the files of the cFS drone lab ([README](labs/cfs/README.md)) |
| `desktop/` | the desktop app ([README](desktop/README.md)) |
| `lectures/` | scripts and pictures of the videos ([README](lectures/README.md)) |
| `videos/` | the finished videos with subtitles ([README](videos/README.md)) |
| `tests/` | tests of the program |

The phone app, and the jobs that render the videos, are in
[a repository of their own](https://github.com/0h3xn4/gnclab-lectures).

Rules:

- **Never commit a solution** to an exercise, not even in a test.
- A new problem or derivation needs a check in `validation/`. A test fails
  without it.
- A new module follows the [module template](docs/module-template.md).
- Commit messages start with `feat:`, `fix:`, `perf:`, `docs:`, `style:`,
  `test:`, `ci:` or `chore:`.

## Releases

A merged pull request with the title `chore(release): X.Y.Z` makes the tag,
the GitHub release and the installers. [CHANGELOG.md](CHANGELOG.md) has the
changes of each version.
