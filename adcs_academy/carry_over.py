"""Carry a course folder over from the program's old name.

Up to version 0.29 the package, the command, the hidden folder and the
environment variables had another name (``OLD``). This module is the one place
in the package that knows it. It changes only the name, in the learner's own
files too, so that notebooks and code from before run on:

- the hidden folder moves to ``.adcs-academy/`` with everything in it;
- notebooks, ``workspace/`` and ``projects/mXX/``: import lines, commands and
  variable names get the new name. The file as it was is first copied to
  ``backup/<date_time>_old-name/``. Outputs of cells stay as they are;
- environment variables with the old name still count (``environment``).

It runs before each course update of the desktop app and before
``adcs-academy lessons``. Where nothing has the old name, it does nothing.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import shutil
from pathlib import Path

OLD = "gnclab"
PACKAGE, COMMAND, HIDDEN, ENV = "adcs_academy", "adcs-academy", ".adcs-academy", "ADCS_ACADEMY_"
OLD_HIDDEN, OLD_ENV = f".{OLD}", f"{OLD.upper()}_"

_COMMANDS = ("next|check|review|app|recall|pretest|entry|worked|derive|drill|selfcheck|reflect|"
             "interview|exam-log|exam|status|goal|report|why|lessons|reset")
_RULES = [
    (re.compile(rf"\b{OLD_ENV}(?=[A-Z])"), ENV),
    (re.compile(rf"(?<![\w)\]])\.{OLD}\b"), HIDDEN),
    (re.compile(rf"\b{OLD} (?=(?:{_COMMANDS}|--\w+)\b)"), f"{COMMAND} "),
    (re.compile(rf"\b{OLD}(?=[./]\w)"), PACKAGE),
    (re.compile(rf"\b(from|import|-m) {OLD}\b"), rf"\1 {PACKAGE}"),
]
_BARE = re.compile(rf"(?<![\w-]){OLD}(?![\w-])")
_CODE = {".py", ".c", ".h"}
_LEARNER = ("workspace", "projects/m[0-9][0-9]", "notebooks")


def new_name(text: str, prose: bool = False) -> str:
    """``text`` with the new name. In ``prose`` the bare name is the course, else the package."""
    if OLD not in text and OLD_ENV not in text:
        return text
    for pattern, new in _RULES:
        text = pattern.sub(new, text)
    return _BARE.sub("ADCS Academy" if prose else PACKAGE, text)


def _old_name(text: str) -> str:
    """The lesson text as it was before the name changed (only lessons: they have no links
    to the repository and no bare names)."""
    return text.replace(COMMAND, OLD).replace(PACKAGE, OLD)


def _hash(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def notebook(text: str, lesson: str | None = None) -> str:
    """The notebook file ``text`` with the new name in its cells and its metadata.

    ``lesson``: the lesson source of today. If only the name changed in it since the
    notebook was built, the notebook counts as built from it."""
    nb = json.loads(text)
    cells = nb.get("cells", [])
    for cell in cells:
        src = cell.get("source", "")
        prose = cell.get("cell_type") == "markdown"
        cell["source"] = ([new_name(line, prose) for line in src] if isinstance(src, list)
                          else new_name(src, prose))
    meta = nb.get("metadata", {})
    if OLD in meta:
        info = meta.setdefault(PACKAGE, meta.pop(OLD))
        if lesson is not None and info.get("source_sha256") == _hash(_old_name(lesson)):
            info["source_sha256"] = _hash(lesson)
    return json.dumps(nb, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def move_hidden_folder(root: Path) -> None:
    old, new = root / OLD_HIDDEN, root / HIDDEN
    if not old.is_dir():
        return
    new.mkdir(exist_ok=True)
    left = False
    for item in old.iterdir():
        if item.name == "bin":      # the launcher of the old command
            shutil.rmtree(item, ignore_errors=True)
            continue
        if (new / item.name).exists():
            left = True             # never overwrite; the old one stays where it is
            continue
        shutil.move(str(item), str(new / item.name))
    manifest = new / "manifest.json"
    if manifest.is_file():          # the paths of the course files in it
        text = manifest.read_text(encoding="utf-8")
        manifest.write_text(text.replace(f'"{OLD_HIDDEN}/', f'"{HIDDEN}/'), encoding="utf-8")
    if not left:
        shutil.rmtree(old, ignore_errors=True)


def _learner_files(root: Path) -> list[Path]:
    out = []
    for pattern in _LEARNER:
        for base in root.glob(pattern):
            for p in base.rglob("*"):
                parts = p.relative_to(base).parts
                if ("backup" in parts or ".ipynb_checkpoints" in parts or "__pycache__" in parts
                        or p.suffix not in _CODE | {".ipynb"} or not p.is_file()):
                    continue
                out.append(p)
    return sorted(out)


def carry_over(root: Path, now: dt.datetime | None = None) -> list[str]:
    """Bring the course folder ``root`` to the new name. Returns the changed files.

    Needs the lessons of today in ``root/lessons`` to tell which notebooks are current."""
    root = Path(root)
    move_hidden_folder(root)
    stamp = (now or dt.datetime.now()).strftime("%Y-%m-%d_%H%M%S")
    backup = root / "backup" / f"{stamp}_old-name"
    changed = []
    for path in _learner_files(root):
        rel = path.relative_to(root)
        try:
            raw = path.read_bytes()
            if OLD.encode() not in raw.lower():
                continue
            text = raw.decode("utf-8")
            if path.suffix == ".ipynb":
                src = root / "lessons" / Path(*rel.parts[1:]).with_suffix(".md")
                lesson = src.read_text(encoding="utf-8") if src.is_file() else None
                same = json.dumps(json.loads(text), indent=1, ensure_ascii=False, sort_keys=True) + "\n"
                new = notebook(text, lesson)
                if new == same:     # the old name is only in outputs
                    continue
            else:
                new = new_name(text)
                if new == text:
                    continue
        except (OSError, ValueError, AttributeError):   # damaged: leave it alone
            continue
        saved = backup / rel
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, saved)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_bytes(new.encode("utf-8"))
        tmp.replace(path)
        changed.append(rel.as_posix())
    return changed


def report_line(changed: list[str]) -> str:
    return (f"{len(changed)} of your files use the program's new name now (imports and commands). "
            "The files as they were are in backup/.")


def environment(env=os.environ) -> None:
    """A setting that a learner made under the old name still counts."""
    for key in [k for k in env if k.startswith(OLD_ENV)]:
        env.setdefault(ENV + key[len(OLD_ENV):], env[key])
