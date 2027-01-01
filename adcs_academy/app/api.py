"""Data and commands for the ADCS Academy home screen (``adcs-academy app``).

Pure functions, no web server: ``adcs_academy.app.server`` wraps them. Nothing
here shows drill answers, derivation targets or grader internals: the home
screen shows the same progress data as ``adcs-academy status`` and ``adcs-academy next``.
"""

from __future__ import annotations

import os
import re
import sys

from adcs_academy import __version__, content, goal, notebooks, state, why
from adcs_academy.app import lectures
from adcs_academy.content import UnknownId
from adcs_academy.paths import repo_root
from adcs_academy.progress import lesson_done, lesson_mark, lesson_status, next_plan, next_steps


def _exists(rel: str) -> bool:
    return (repo_root() / rel).is_file()


def overview() -> dict:
    """Progress of every module and lesson, the next steps, and due reviews."""
    st = state.load()
    modules = []
    for mod in content.MODULES.values():
        lessons = []
        for lesson in mod.lessons:
            s = lesson_status(lesson, st)
            open_d = [d for d, ok in s["derivations"] if not ok]
            g = s["grader"]
            lessons.append({
                "id": lesson.id,
                "title": lesson.title,
                "minutes": lesson.minutes_read,
                "notebook": lesson.notebook,
                "notebook_exists": _exists(lesson.notebook),
                "notebook_old": notebooks.outdated(repo_root() / lesson.source),
                "grader": {"passed": g["passed"], "total": g["total"]} if g else None,
                "grader_done": s["grader_done"],
                "regressed": s["regressed"],
                "derivations": {"done": len(s["derivations"]) - len(open_d),
                                "total": len(s["derivations"]),
                                "next": open_d[0] if open_d else None},
                "drilled": {"done": sum(ok for _, ok in s["drilled"]), "total": len(s["drilled"])},
                "done": lesson_done(s),          # practised: every step done once
                "learned": {"done": sum(ok for _, ok in s["learned"]), "total": len(s["learned"])},
                "mark": lesson_mark(s),          # learned | practised | started | new
                "due": len(s["due"]),
                "review_on": s["review_on"],
                "started": s["started"],
            })
        exams = state.gate_exams(st, mod.id)
        modules.append({
            "id": mod.id,
            "title": mod.title,
            "workspace": mod.extra.get("workspace"),
            "project": mod.project,
            "hardware": mod.hardware if mod.hardware.endswith(".md") else None,
            "hardware_note": mod.hardware if mod.hardware and not mod.hardware.endswith(".md") else None,
            "drone_videos": lectures.drone_videos(mod.id),
            "lessons": lessons,
            "exam": {"passed": state.exam_passed(st, mod.id),
                     "best": max((e["score"] for e in exams), default=None),
                     "pass_mark": state.PASS_MARK},
        })
    due = [c for c in state.due_concepts() if content.has_concept(c)]
    return {
        "version": __version__,
        "root": str(repo_root()),
        "platform": sys.platform,
        "desktop": os.environ.get("ADCS_ACADEMY_DESKTOP") == "1",
        "next": next_steps(),       # as text (the phone app)
        "plan": next_plan(),        # as data (the home screen)
        "due": len(due),
        "due_derivations": len([d for d in state.due_derivations() if content.has_derivation(d)]),
        "goal": {"minutes": goal.get(), "done": goal.minutes_this_week()},
        "spacing_note": {"title": why.TITLE, "points": why.POINTS},
        "modules": modules,
    }


MAX_GOAL = 7 * 24 * 60   # minutes in a week


class BadGoal(ValueError):
    """The page sent something else than a number of minutes."""


def set_goal(minutes) -> dict:
    """Store the weekly goal (0 removes it); returns it with this week's minutes."""
    if isinstance(minutes, bool) or not isinstance(minutes, int) or not 0 <= minutes <= MAX_GOAL:
        raise BadGoal(f"a whole number of minutes from 0 to {MAX_GOAL}")
    goal.set_goal(minutes)
    return {"minutes": goal.get(), "done": goal.minutes_this_week()}


# ---- commands that the home screen may run ---------------------------------

_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.\-]{0,40}$")


def _lesson(arg: str) -> str:
    return content.lesson(arg).id


def _module(arg: str) -> str:
    return content.module(arg).id


def _drill_target(arg: str) -> str:
    for lookup in (content.lesson, content.module, content.concept):
        try:
            return lookup(arg).id
        except UnknownId:
            continue
    raise UnknownId(f"unknown drill target: {arg}")


def _derivation(arg: str) -> str:
    return content.derivation(arg).id


# command -> (validator of the argument, or None if it takes none; argument required?)
COMMANDS = {
    "next": (None, False),
    "status": (None, False),
    "review": (None, False),
    "check": (_lesson, True),
    "drill": (_drill_target, True),
    "entry": (_lesson, True),
    "recall": (_lesson, True),
    "selfcheck": (_lesson, True),
    "pretest": (_lesson, True),
    "worked": (_lesson, True),
    "derive": (_derivation, True),
    "interview": (_module, False),
    "exam": (_module, True),
}


class BadCommand(ValueError):
    """The home screen asked for a command or argument that is not allowed."""


def command_args(cmd: str, arg: str | None = None) -> list[str]:
    """Validate a home-screen command and return its command-line arguments.

    Only the commands in ``COMMANDS`` are allowed, and the argument must be
    a known id. The result never holds text from the request itself: ids
    come back from the content tables.
    """
    if cmd not in COMMANDS:
        raise BadCommand(f"command not allowed: {cmd!r}")
    validate, required = COMMANDS[cmd]
    arg = (arg or "").strip()
    if not arg:
        if required:
            raise BadCommand(f"adcs-academy {cmd} needs an id")
        return [cmd]
    if validate is None:
        raise BadCommand(f"adcs-academy {cmd} takes no argument")
    if not _ID.match(arg):
        raise BadCommand(f"not an id: {arg!r}")
    try:
        return [cmd, validate(arg)]
    except UnknownId as exc:
        raise BadCommand(str(exc)) from None
