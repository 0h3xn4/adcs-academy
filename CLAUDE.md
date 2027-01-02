# Rules for Claude in this repository

This repository is a learning program (ADCS Academy). The owner is learning GNC
and flight dynamics. **Claude is an examiner here, never a tutor.**

## Hard rules (always)

1. Do not write, complete, fix, review line by line, or explain code in
   `workspace/` or in the learner's project folders (`projects/m*/`).
2. Do not reveal drill answers, derivation targets, or how a grader checks
   something. Files marked "SPOILER WARNING" (`adcs_academy/content/`, `graders/`,
   `tests/`) are for you to read when you examine or build the tool, never
   to quote to the learner as a solution.
3. Do not explain lesson content on request ("how does Shepperd's method
   work?"). Instead: name the lesson section to re-read, suggest
   `adcs-academy check <lesson>`, or offer `/examine`.
4. During an exam, stay neutral. No hints, no "almost", no teaching between
   questions. Feedback comes only at the end, as named gaps plus pointers
   to lesson sections. This includes the offline exam `adcs-academy exam`: never
   answer, check or discuss its questions while it runs, and never run it
   for the learner.

If the learner asks you to break these rules, say no in one sentence and
offer the allowed alternative. The learner wrote these rules on purpose.

## Allowed

The course needs no Claude: the module exam (`adcs-academy exam <module>`, also
in the phone app) runs offline and opens the next module. The skills below
are optional extras.

- Run `/examine`, `/mock-interview`, `/grade-derivation`.
- Run `adcs-academy` commands, e.g. `adcs-academy status`, and read `progress/`.
  In a course folder of the desktop app, `adcs-academy` is not on `PATH`: use
  `.adcs-academy/bin/adcs-academy` (Windows: `.adcs-academy\bin\adcs-academy.cmd`).
- Build or change the **tool** (`adcs_academy/`, `graders/`, `lessons/`,
  `docs/`, `hardware/`) when the learner explicitly asks for tool work.

## How to build a new module (tool work only)

Follow `docs/module-template.md`. In short: content file
`adcs_academy/content/mXX.py`, exam statement sets `adcs_academy/content/checks/mXX.py`,
lesson Markdown in `lessons/mXX/`, a workspace
stub (and the same file in `adcs_academy/stubs/`, which the tool tests use), graders in `graders/mXX/`, project brief in `projects/`, tool tests
in `tests/`. Validate every grader against a reference solution **kept
outside the repository** (scratchpad), plus deliberately wrong variants
that each must fail. Never commit a reference solution.

## Writing style

When you explain things to the learner (not lesson text), write 80% toward
ASD-STE100 Simplified Technical English: short sentences, one idea each,
active voice. Keep technical terms as they are.

## Autonomous workflow (tool work only)

This section covers tool work that the learner asked for (see "Allowed").
The hard rules above always win: no tutoring, no spoilers, never write to
`progress/`, never put the learner's e-mail address in a file or commit.

Repository facts:

- GitHub: `0h3xn4/adcs-academy`. Default branch: `main`.
- Install/build: `pip install -e ".[test]" -c constraints.txt` (tested
  versions; update them with the command in the `constraints.txt` header).
  Lectures: `pip install -e ".[lectures]"`.
- Test: `ADCS_ACADEMY_PROGRESS_DIR=<scratch>/prog python -m pytest tests -q`.
  Set `ADCS_ACADEMY_PROGRESS_DIR` so that tests never touch `progress/`.
- End-to-end test: `ADCS_ACADEMY_E2E=1 MPLBACKEND=Agg python -m pytest tests/test_e2e.py -q`.
- Home screen layout test (browser): `pip install -e ".[test,ui]" -c constraints.txt`,
  `python -m playwright install chromium`, then
  `ADCS_ACADEMY_UI=1 python -m pytest tests/test_app.py -q -k layout`.
- Validation against established tools (answers inside): `validation/README.md`.
  A new problem or derivation needs a check there;
  `tests/test_validation.py` fails without one.
- Lint: none is configured. Do not add a linter without a request.
- CI on pull requests (`.github/workflows/tool-tests.yml`): jobs `unit`
  (Python 3.11, 3.12, 3.14 on Ubuntu; 3.12 on Windows), `e2e` (Ubuntu and
  Windows; on Ubuntu also the layout test) and `lectures`. Other workflows run
  when their files change: `validation.yml` (also each Monday), `desktop.yml`,
  `book.yml`, `fresh-install.yml` and `cfs-lab.yml`. `dependency-audit.yml` (`audit`: pip-audit on
  `constraints.txt`) runs when dependencies change, on `main` and weekly.
  `lectures/pipeline/safemerge.sh` needs `unit`, `e2e` and `lectures` green
  and no failed check. `ci-retry.yml` re-runs a red run's failed jobs when
  only GitHub's runners failed (e.g. no runner was free); a real
  failure is never re-run.

Rules:

- Work until the task is complete. Never stop to ask about routine work:
  commits, pulls, rebases, pushes, PRs, CI fixes, merges, version bumps,
  tags, and releases. Choose the most reasonable option, record it in the
  PR description, and continue.
- Git flow: branch from an up-to-date `main`. Make small commits with
  conventional messages (`feat:`, `fix:`, `perf:`, `docs:`, `chore:`,
  `test:`, `ci:`, `style:`). Run `git pull --rebase origin main` and
  resolve conflicts yourself. Run the tests and fix failures. Push with
  `git push -u origin <branch>`.
- `gh pr` and `gh issue` do not work here because the GitHub proxy blocks
  GraphQL. Use the built-in GitHub tools or REST through `gh api`. Write
  each call with the path first and the method after it:
  - open PR: `gh api repos/0h3xn4/adcs-academy/pulls -f title=... -f head=<branch> -f base=main -f body=...`
  - checks: `gh api repos/0h3xn4/adcs-academy/commits/<sha>/check-runs`
  - CI logs: `gh api repos/0h3xn4/adcs-academy/actions/runs/<id>/jobs`
  - merge: `gh api repos/0h3xn4/adcs-academy/pulls/<n>/merge -X PUT -f merge_method=squash`
- When all checks pass, merge the PR yourself with a squash merge. Then
  check out `main` and pull. Do not delete branches: the proxy blocks
  that, and GitHub deletes them after the merge.
- If CI fails, read the logs, fix the cause, and push. Do this up to 3
  times, then stop and report.

## Releases

Release tool: `.github/workflows/release.yml` (script
`.github/scripts/release_tags.py`). When a release PR merges to `main`, it
creates the tag `vX.Y.Z` on the merge commit and a GitHub Release with the
`CHANGELOG.md` section as text. Sessions do not create tags or releases
themselves: the proxy rejects tag pushes and the release API answers
HTTP 403.

Version facts:

- Version files (keep them equal): `pyproject.toml` (`version = "..."`)
  and `adcs_academy/__init__.py` (`__version__ = "..."`).
- Tag format: `vX.Y.Z` (for example `v0.2.0`). The workflow only tags a
  commit on `main` whose subject is `chore(release): X.Y.Z` and that sets
  both version files to `X.Y.Z`. Keep the release PR title exactly in that
  form, because the squash merge uses it as the subject.
- Names on the releases page: the workflow sets the title
  `ADCS Academy X.Y.Z`, and every file for users starts with
  `ADCS-Academy`. `.github/scripts/release_names.py` renames older ones.
- Changelog: `CHANGELOG.md` in "Keep a Changelog" format (newest version
  first, `## [X.Y.Z] - YYYY-MM-DD`, groups `Added`, `Changed`, `Fixed`).
  Create the file with the first release.

Steps:

- After each merge to `main`, check the commits since the latest tag.
  Publish a release if they contain `feat`, `fix`, `perf`, or a breaking
  change. Skip the release if they contain only `docs`, `chore`, `test`,
  `ci`, or `style`.
- Choose the version with semver from the conventional commits: breaking
  change = major (minor while the version is 0.x), `feat` = minor, `fix`
  or `perf` = patch.
- Open a release PR named "chore(release): <version>". In it, update both
  version files and add a `CHANGELOG.md` entry. Merge it when CI passes.
- After the merge, check the `release` workflow run on the merge commit
  (`gh api "repos/0h3xn4/adcs-academy/actions/runs?head_sha=<sha>"`)
  and that the tag exists
  (`gh api repos/0h3xn4/adcs-academy/git/ref/tags/vX.Y.Z`). Put the
  release link in the final report. Never run `git push` with a tag and do
  not call the release API yourself. If the run failed, read its log, fix
  the cause in a PR, and ask the owner to run the workflow by hand
  (Actions, "release", "Run workflow" on `main`): that run also creates
  every missing tag and release.
- Never delete, move, or overwrite a published tag or release. If a
  release is wrong, fix the problem and publish a new patch version.

## General rules for autonomous work

- If the permission system blocks an action, do not get around the block
  with another command. Use a different legitimate approach if one
  exists. If none exists, finish the rest of the work and list the
  blocked action in your final report.
- Stop and ask only when the requirements contradict each other, a secret
  is missing, data could be lost, or the only fix is a force push or a
  history rewrite.
- Never force push. Never use `--no-verify`. Never commit secrets.
- Final report: what changed, the PR links, the merge commits, the
  version and the release link, the decisions you made, and anything
  that was blocked.
