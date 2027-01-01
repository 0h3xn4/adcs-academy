"""The videos in videos/ and the tool that puts them there (lectures/pipeline/add_video.py).

CI checks the repository out without the .mp4 files (1.5 GB). So these tests
read git's index: it names every file and its content, present or not.
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from adcs_academy.app import lectures

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("add_video", ROOT / "lectures" / "pipeline" / "add_video.py")
av = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(av)


def index(*paths) -> dict[str, str]:
    """File -> git blob, for the files that git tracks."""
    if not (ROOT / ".git").exists() or shutil.which("git") is None:
        pytest.skip("not a git clone")
    out = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files", "-s", *paths], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout
    return {line.split("\t", 1)[1]: line.split()[1] for line in out.splitlines()}


def test_every_video_is_in_the_repository_with_its_chapters():
    files = index("videos")
    table = lectures.video_table()
    want = {f"videos/{lectures.stem(lid)}.{ext}" for lid in table for ext in ("mp4", "vtt")}
    extra = {f for f in files if not f.endswith(".md")} - want
    assert want <= set(files) and not extra, "videos/ and adcs_academy/app/videos.txt do not match"
    for lid, v in table.items():
        assert files[f"videos/{lectures.stem(lid)}.mp4"] == v.blob, f"{lid}: chapters of another version of the video"


def test_every_cited_source_has_its_full_reference():
    """Owner, 2026-12-27: always credit all sources, clearly and in detail."""
    page = (ROOT / "videos" / "SOURCES.md").read_text(encoding="utf-8")
    names = [n for line in page.splitlines() if line.startswith("- **")
             for n in re.findall(r"\*\*(.+?)\*\*", line.split("**: ")[0] + "**")]
    assert len(names) == len(set(names)) > 90
    known = re.compile("(" + "|".join(map(re.escape, names)) + r")(?!\w)")
    # the course's own pages, and "p. 4": goes on with the source before
    other = re.compile(r"(labs|lesson|hardware guide|buying guide|constants table|[mh]\d\d\.[LD]\d)\b"
                       r"|(§ ?[\dA-Z]|pp?\. |Eqs?\. |Ch\. |Tables? |Figs?\. |App\. |Examples? |Problems? |Rule )")
    cited = {part.strip() for v in lectures.video_table().values() for s in v.sources
             for part in s["cite"].split(";") if part.strip()}
    bad = {c for c in cited if not known.match(c) and not other.match(c)}
    assert not bad, f"add the full reference to videos/SOURCES.md: {bad}"


def test_no_render_data_in_the_repository():
    """Owner, 2026-12-27: the .json files of the videos are never shared."""
    bad = [f for f in index() if re.search(r"(^|/)([mh]\d\d-)?L\d+\.json$", f)]
    assert not bad


def test_ci_does_not_fetch_the_videos():
    for path in (ROOT / ".github" / "workflows").glob("*.yml"):
        for step in path.read_text(encoding="utf-8").split("uses: actions/checkout@")[1:]:
            step = re.split(r"\n      - |\n  \w", step)[0]
            assert "!/videos/*.mp4" in step or "sparse-checkout: .github/scripts" in step, path.name


def _render(folder: Path, size=None) -> Path:
    folder.mkdir()
    (folder / "m01-L1.mp4").write_bytes(b"film")
    (folder / "m01-L1.vtt").write_text("WEBVTT\n")
    (folder / "m01-L1.jpg").write_bytes(b"\xff\xd8")
    (folder / "m01-L1.json").write_text(json.dumps({
        "duration": 99.5, "size_bytes": size or 4, "chapters": [{"title": "One: two", "start": 0.0}],
        "source_blob": "abc", "narration": [{"text": "SECRET"}],
        "citations": [{"time": 3.0, "cite": "M&C §4", "text": "SECRET"}, {"time": 9.0, "cite": "M&C §4", "text": "SECRET"}]}))
    return folder


@pytest.fixture
def target(tmp_path, monkeypatch):
    monkeypatch.setenv("ADCS_ACADEMY_ROOT", str(tmp_path))
    monkeypatch.setattr(lectures, "POSTERS", tmp_path / "posters")
    monkeypatch.setattr(lectures, "TABLE", tmp_path / "videos.txt")
    lectures.video_table.cache_clear()
    yield tmp_path
    lectures.video_table.cache_clear()


def test_add_a_video(target):
    out = str(_render(target / "out"))
    assert av.main(["--record", out, "m01.L1"]) == 0
    assert "SECRET" not in (target / "out" / "m01-L1.video.txt").read_text(encoding="utf-8")
    assert av.main([out, "m01.L1"]) == 0
    v = lectures.video_table()["m01.L1"]
    assert (v.duration, v.size_bytes, v.chapters) == (99.5, 4, [{"title": "One: two", "start": 0.0}])
    assert v.sources == [{"cite": "M&C §4", "time": 3.0}] and v.script == "abc"
    assert v.blob == "39d367e63c54ec1096fc48243bca5a579f989426"          # git hash-object
    made = [p for p in target.rglob("*") if p.is_file() and "out" not in p.parts]
    assert sorted(p.name for p in made) == ["m01-L1.jpg", "m01-L1.mp4", "m01-L1.vtt", "videos.txt"]
    assert not any(b"SECRET" in p.read_bytes() for p in made)


def test_a_json_of_another_version_is_refused(target):
    with pytest.raises(SystemExit, match="another version"):
        av.main(["--record", str(_render(target / "out", size=5)), "m01.L1"])


def test_a_record_of_another_version_is_refused(target):
    out = _render(target / "out")
    av.main(["--record", str(out), "m01.L1"])
    (out / "m01-L1.mp4").write_bytes(b"new film")
    with pytest.raises(SystemExit, match="another version"):
        av.main([str(out), "m01.L1"])
    assert not (target / "videos").exists()


def test_subtitles_follow_each_other():
    """Two subtitles are never on the screen at the same time (they would jump)."""
    def seconds(text):
        return sum(float(x) * k for x, k in zip(text.split(":"), (3600, 60, 1)))
    files = sorted((ROOT / "videos").glob("*.vtt"))
    assert files
    for f in files:
        end = 0.0
        for line in f.read_text(encoding="utf-8").split("\n"):
            if " --> " in line:
                a, b = (seconds(t) for t in line.split(" --> "))
                assert end <= a + 1e-9 and a < b, (f.name, line)
                end = b
