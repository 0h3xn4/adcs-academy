"""Tests for .github/scripts/copy_videos.py and .github/workflows/videos.yml."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

from gnclab.app import lectures

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github" / "scripts" / "copy_videos.py"

_spec = importlib.util.spec_from_file_location("copy_videos", SCRIPT)
cv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cv)

REPO = "o/course"


class FakeGitHub:
    """Two repositories with releases; ``gh`` calls change them like GitHub does."""

    def __init__(self):
        self.releases = {cv.SOURCE: {"media": {}}, REPO: {"v1.0.0": {}}}
        self.next_id = 1
        self.log: list[str] = []

    def put(self, repo, tag, name, data: bytes, state="uploaded"):
        self.releases[repo][tag][name] = {
            "id": self.next_id, "name": name, "size": len(data), "state": state, "data": data,
            "digest": "sha256:" + hashlib.sha256(data).hexdigest()}
        self.next_id += 1

    def video(self, stem, version="1", size=None):
        mp4 = f"{stem} film {version}".encode()
        files = {"mp4": mp4, "vtt": f"text {version}".encode(), "jpg": b"poster",
                 "json": json.dumps({"size_bytes": size or len(mp4), "v": version}).encode()}
        for ext, data in files.items():
            self.put(cv.SOURCE, "media", f"{stem}.{ext}", data)

    def names(self, tag="videos"):
        return {n: a["data"] for n, a in self.releases[REPO][tag].items()}

    def __call__(self, *args):
        self.log.append(" ".join(args))
        if args[0] == "release":
            verb, tag, repo = args[1], args[2], args[args.index("--repo") + 1]
            if verb == "create":
                assert "--latest=false" in args
                self.releases[repo][tag] = {}
            elif verb == "download":
                folder = Path(args[args.index("--dir") + 1])
                for flag, name in zip(args, args[1:]):
                    if flag == "--pattern":
                        (folder / name).write_bytes(self.releases[repo][tag][name]["data"])
            elif verb == "upload":
                for path in args[args.index("--clobber") + 1:]:
                    self.put(repo, tag, Path(path).name, Path(path).read_bytes())
            return ""
        path = next(a for a in args if a.startswith("repos/"))
        repo, rest = "/".join(path.split("/")[1:3]), path.split("/", 3)[3]
        if rest.startswith("releases/tags/"):
            return json.dumps({"id": rest.rsplit("/", 1)[1]})
        if rest.startswith("releases?"):
            return "\n".join(self.releases[repo])
        if "/assets?" in rest:
            page = int(rest.rsplit("=", 1)[1])
            every = list(self.releases[repo][rest.split("/")[1]].values())
            return json.dumps([{k: v for k, v in a.items() if k != "data"} for a in every[(page - 1) * 100:page * 100]])
        found = [(files, n) for files in self.releases[repo].values() for n, a in files.items()
                 if str(a["id"]) == rest.rsplit("/", 1)[1]]
        (files, name), = found
        asset = files.pop(name)
        if "PATCH" in args:
            new = args[-1].removeprefix("name=")
            assert new not in files, "GitHub refuses a name that is taken"
            files[new] = asset | {"name": new}
        return ""


@pytest.fixture
def github(monkeypatch):
    fake = FakeGitHub()
    monkeypatch.setattr(cv, "gh", fake)
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    return fake


def run():
    return cv.main(["--repo", REPO])


def test_first_run_copies_every_video_and_nothing_else(github):
    for n in range(1, 31):   # 120 files: more than one page
        github.video(f"m01-L{n}")
    github.video("h01-L1")
    github.put(cv.SOURCE, "media", "m01-L1.voice.zip", b"narration pack")
    assert run() == 0
    want = {n: a["data"] for n, a in github.releases[cv.SOURCE]["media"].items() if not n.endswith(".zip")}
    assert github.names() == want and len(want) == 124
    assert github.names("v1.0.0") == {}


def test_second_run_changes_nothing(github):
    github.video("m01-L1")
    run()
    github.log.clear()
    assert run() == 0
    assert not [c for c in github.log if "upload" in c or "DELETE" in c or "PATCH" in c or "create" in c]


def test_new_version_replaces_only_the_changed_files(github):
    github.video("m01-L1")
    github.video("m01-L2")
    run()
    poster = github.releases[REPO]["videos"]["m01-L1.jpg"]["id"]
    github.video("m01-L1", "2")
    assert run() == 0
    assert github.names()["m01-L1.mp4"] == b"m01-L1 film 2"
    assert github.names()["m01-L2.mp4"] == b"m01-L2 film 1"
    assert github.releases[REPO]["videos"]["m01-L1.jpg"]["id"] == poster
    assert len(github.names()) == 8


@pytest.mark.parametrize("broken", ["missing", "uploading", "mixed"])
def test_a_half_finished_upload_is_left_alone(github, broken):
    github.video("m01-L1")
    run()
    before = github.names()
    github.video("m01-L1", "2", size=5 if broken == "mixed" else None)
    media = github.releases[cv.SOURCE]["media"]
    if broken == "missing":
        del media["m01-L1.mp4"]
    if broken == "uploading":
        media["m01-L1.mp4"]["state"] = "starter"
    github.video("m01-L2")
    assert run() == 0
    assert {n: d for n, d in github.names().items() if n.startswith("m01-L1.")} == before
    assert "m01-L2.mp4" in github.names()


def test_a_stopped_run_is_repaired(github):
    github.video("m01-L1")
    run()
    ours = github.releases[REPO]["videos"]
    del ours["m01-L1.mp4"]          # stopped between "delete" and "rename"
    github.put(REPO, "videos", "new.m01-L1.mp4", b"m01-L1 film 1")
    github.put(REPO, "videos", "new.m01-L1.vtt", b"half")
    assert run() == 0
    assert github.names() == {n: a["data"] for n, a in github.releases[cv.SOURCE]["media"].items()}


def test_a_damaged_copy_never_replaces_the_old_file(github, monkeypatch):
    github.video("m01-L1")
    run()
    before = github.names()
    github.video("m01-L1", "2")
    put = github.put
    monkeypatch.setattr(github, "put", lambda repo, tag, name, data: put(repo, tag, name, data[:-1]))
    assert run() == 1
    assert {n: d for n, d in github.names().items() if not n.startswith("new.")} == before


def test_a_video_that_is_gone_from_the_source_stays(github):
    github.video("m01-L1")
    run()
    github.releases[cv.SOURCE]["media"].clear()
    assert run() == 0
    assert len(github.names()) == 4


def test_the_desktop_app_reads_the_release_that_the_script_fills():
    assert lectures.MEDIA.endswith(f"/adcs-gnc-self-study/releases/download/{cv.TAG}")


def test_workflow_is_pinned_and_least_privilege():
    wf = (ROOT / ".github" / "workflows" / "videos.yml").read_text(encoding="utf-8")
    for line in wf.splitlines():
        if "uses:" in line:
            assert len(line.split("@", 1)[1].split()[0]) == 40, line
    assert "permissions:\n  contents: read" in wf.split("jobs:", 1)[0]
    assert "github.ref == 'refs/heads/main'" in wf
    assert "secrets." not in wf
