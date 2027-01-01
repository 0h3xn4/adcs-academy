"""A course folder from version 0.29 or older keeps working: the program had another name then."""

import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from adcs_academy import carry_over, course, notebooks

ROOT = Path(__file__).resolve().parents[1]
OLD = carry_over.OLD
NOW = dt.datetime(2026, 12, 28, 9, 0, 0)
LESSON = "lessons/m01/L1_frames_and_dcms.md"
NOTEBOOK = "notebooks/m01/L1_frames_and_dcms.ipynb"


def _old_notebook(lesson: str) -> dict:
    """The notebook that version 0.29 built from ``lesson``, with a cell and an output of the learner."""
    text = carry_over._old_name(lesson)
    nb = json.loads(json.dumps(notebooks.md_to_notebook(text, LESSON)))
    nb["metadata"] = json.loads(json.dumps(nb["metadata"]).replace("adcs_academy", OLD))
    nb["cells"].append({"cell_type": "code", "id": "mine", "metadata": {}, "execution_count": 3,
                        "source": f"import {OLD}\n{OLD}.check('m01.L1')  # my cell",
                        "outputs": [{"output_type": "stream", "name": "stdout", "text": f"{OLD} said 7/10\n"}]})
    return nb


@pytest.fixture
def old_course(tmp_path):
    """A course folder as the desktop app 0.29 left it."""
    root = tmp_path / "course"
    lesson = (ROOT / LESSON).read_text(encoding="utf-8")
    files = {
        LESSON: carry_over._old_name(lesson),
        NOTEBOOK: json.dumps(_old_notebook(lesson)),
        "notebooks/broken.ipynb": f"not json {OLD}",
        "workspace/m01_attitude.py": f"# grader: {OLD} check m01.L1\ndef skew(v):\n    return 'mine'\n",
        "workspace/plain.py": "x = 1\n",
        "projects/m01/run.py": (f"import os\nfrom {OLD}.viz import double_cover\nimport {OLD}\n"
                                f"print({OLD}.__version__, os.environ.get('{OLD.upper()}_ROOT'), my_{OLD}_x)\n"),
        "progress/state.json": '{"version": 2, "lessons": {"m01.L1": {"grader_done": "2026-12-01"}}}',
        f".{OLD}/ui.json": '{"zoom": 1.2}',
        f".{OLD}/lectures/m01-L1.mp4": "video",
        f".{OLD}/bin/{OLD}": "#!/bin/sh\n",
        f".{OLD}/content/m01.py": "MODULE = 1\n",
    }
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    known = {rel: course._sha256(root / rel) for rel in (LESSON, f".{OLD}/content/m01.py")}
    (root / f".{OLD}/manifest.json").write_text(json.dumps({"version": "0.29.0", "files": known}, indent=1),
                                               encoding="utf-8")
    return root


def test_the_learners_files_get_the_new_name_and_are_saved_first(old_course):
    before = {rel: (old_course / rel).read_bytes() for rel in
              (NOTEBOOK, "workspace/m01_attitude.py", "projects/m01/run.py")}
    changed = carry_over.carry_over(old_course, NOW)
    assert sorted(changed) == sorted(before)
    assert (old_course / "workspace/m01_attitude.py").read_text(encoding="utf-8") == \
        "# grader: adcs-academy check m01.L1\ndef skew(v):\n    return 'mine'\n"
    assert (old_course / "projects/m01/run.py").read_text(encoding="utf-8") == (
        "import os\nfrom adcs_academy.viz import double_cover\nimport adcs_academy\n"
        f"print(adcs_academy.__version__, os.environ.get('ADCS_ACADEMY_ROOT'), my_{OLD}_x)\n")
    backup = old_course / "backup" / "2026-12-28_090000_old-name"
    for rel, data in before.items():
        assert (backup / rel).read_bytes() == data, rel
    assert (old_course / "notebooks/broken.ipynb").read_text(encoding="utf-8") == f"not json {OLD}"
    # A second run finds nothing to do.
    assert carry_over.carry_over(old_course, NOW) == []


def test_a_notebook_keeps_its_cells_and_counts_as_current(old_course, monkeypatch):
    lesson = (ROOT / LESSON).read_text(encoding="utf-8")
    (old_course / LESSON).write_text(lesson, encoding="utf-8")   # the update of the lessons
    carry_over.carry_over(old_course, NOW)
    nb = json.loads((old_course / NOTEBOOK).read_text(encoding="utf-8"))
    mine = nb["cells"].pop()
    assert mine["source"] == "import adcs_academy\nadcs_academy.check('m01.L1')  # my cell"
    assert mine["outputs"][0]["text"] == f"{OLD} said 7/10\n"      # what the old program printed
    fresh = json.loads(json.dumps(notebooks.md_to_notebook(lesson, LESSON)))
    del fresh["metadata"]["adcs_academy"]["cells_sha256"], nb["metadata"]["adcs_academy"]["cells_sha256"]  # new in 0.40
    assert nb["cells"] == fresh["cells"] and nb["metadata"] == fresh["metadata"]
    monkeypatch.setenv("ADCS_ACADEMY_ROOT", str(old_course))
    assert notebooks.notebook_state(old_course / LESSON) == "current"


def test_a_notebook_of_a_changed_lesson_stays_stale(old_course, monkeypatch):
    lesson = (ROOT / LESSON).read_text(encoding="utf-8") + "\nOne more sentence.\n"
    (old_course / LESSON).write_text(lesson, encoding="utf-8")
    carry_over.carry_over(old_course, NOW)
    monkeypatch.setenv("ADCS_ACADEMY_ROOT", str(old_course))
    assert notebooks.notebook_state(old_course / LESSON) == "stale"


def test_course_update_from_the_old_name(old_course, tmp_path, monkeypatch):
    payload = tmp_path / "payload"
    course.pack(ROOT, payload)
    report = course.sync(payload, old_course, NOW)
    assert report.previous == "0.29.0" and not report.backed_up      # the manifest moved too
    assert not (old_course / f".{OLD}").exists()
    hidden = old_course / ".adcs-academy"
    assert json.loads((hidden / "ui.json").read_text(encoding="utf-8")) == {"zoom": 1.2}
    assert (hidden / "lectures/m01-L1.mp4").read_text(encoding="utf-8") == "video"
    assert not (hidden / "bin" / OLD).exists()
    assert '"grader_done": "2026-12-01"' in (old_course / "progress/state.json").read_text(encoding="utf-8")
    assert any("3 of your files use the program's new name" in line for line in report.lines())
    # The update brings the lesson text with the new name: the notebook is still built from it.
    monkeypatch.setenv("ADCS_ACADEMY_ROOT", str(old_course))
    assert notebooks.notebook_state(old_course / LESSON) == "current"
    again = course.sync(payload, old_course, NOW)
    assert not again.changed and not again.renamed


def test_hidden_folder_never_overwrites(old_course):
    (old_course / ".adcs-academy").mkdir()
    (old_course / ".adcs-academy/ui.json").write_text('{"zoom": 1.0}', encoding="utf-8")
    carry_over.carry_over(old_course, NOW)
    assert (old_course / ".adcs-academy/ui.json").read_text(encoding="utf-8") == '{"zoom": 1.0}'
    assert (old_course / f".{OLD}/ui.json").read_text(encoding="utf-8") == '{"zoom": 1.2}'


def test_every_lesson_can_be_compared_with_the_old_text():
    """``_old_name`` must not touch anything else in a lesson, or a notebook would look stale."""
    for p in sorted((ROOT / "lessons").glob("m*/*.md")):
        text = p.read_text(encoding="utf-8")
        assert carry_over.new_name(carry_over._old_name(text), prose=True) == text, p.name


def test_settings_with_the_old_name_still_count(tmp_path):
    env = {f"{OLD.upper()}_CC": "clang", f"{OLD.upper()}_ROOT": "/old", "ADCS_ACADEMY_ROOT": "/new"}
    carry_over.environment(env)
    assert env["ADCS_ACADEMY_CC"] == "clang" and env["ADCS_ACADEMY_ROOT"] == "/new"
    env = {k: v for k, v in os.environ.items() if not k.startswith("ADCS_ACADEMY_")}
    env[f"{OLD.upper()}_PROGRESS_DIR"] = str(tmp_path / "mine")
    out = subprocess.run([sys.executable, "-c", "from adcs_academy.paths import progress_dir; print(progress_dir())"],
                         env=env, capture_output=True, text=True, check=True).stdout.strip()
    assert Path(out) == tmp_path / "mine"


# ---- the old name is gone -------------------------------------------------------

# Files that may hold it, and why.
MAY_NAME_IT = {
    "CHANGELOG.md": "the entries of the old versions",
    "adcs_academy/carry_over.py": "carries old course folders over",
    "desktop/src-tauri/src/carry_over.rs": "carries the old app's folders over",
    "desktop/src-tauri/nsis/hooks.nsh": "removes the old app on Windows",
    "desktop/src-tauri/tauri.conf.json": "replaces the old Linux package",
    ".github/scripts/release_names.py": "renames the files of old releases",
    ".github/scripts/update_from_old_name.sh": "tests the update from 0.29.0",
    ".github/workflows/desktop.yml": "tests the update from 0.29.0",
    "tests/test_release_names.py": "tests release_names.py",
}
# The two repositories behind the course keep their names (owner, 2026-12-27).
REPOS = ("lectures", "sources")


def _tracked():
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git checkout")
    return [p for p in out.decode("utf-8").split("\0") if p]


def test_only_the_new_name_is_used():
    bad = []
    for rel in _tracked():
        assert OLD not in rel.lower(), rel
        path = ROOT / rel
        if rel in MAY_NAME_IT or path.suffix in (".mp4", ".jpg", ".png", ".ico") or not path.is_file():
            continue
        text = path.read_bytes().lower().decode("utf-8", "replace")
        for repo in REPOS:
            text = text.replace(f"{OLD}-{repo}", "")
        if OLD in text:
            bad.append(rel)
    assert not bad, bad
