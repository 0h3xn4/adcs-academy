"""Self-tests of the home screen (`adcs-academy app`, adcs_academy/app/)."""

import http.cookiejar
import importlib
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from adcs_academy import content, state
from adcs_academy.app import api, server
from adcs_academy.paths import repo_root

ROOT = repo_root()
STUBS = Path(importlib.import_module("adcs_academy.stubs").__file__).parent


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("ADCS_ACADEMY_PROGRESS_DIR", str(tmp_path / "progress"))


# ---- api ---------------------------------------------------------------------

def test_overview_lists_every_module_and_lesson():
    data = api.overview()
    assert [m["id"] for m in data["modules"]] == list(content.MODULES)
    lessons = [l["id"] for m in data["modules"] for l in m["lessons"]]
    assert lessons == [l.id for l in content.all_lessons()]
    assert data["next"] and "m01.L1" in data["next"][0]
    assert data["due"] == 0
    json.dumps(data)  # the server sends it as JSON


def test_overview_marks_learned_apart_from_due(monkeypatch):
    """DID-17: a lesson is "practised" after one sitting, "learned" only after a pass on a
    later review day; due concepts are counted per lesson."""
    import datetime as dt
    day = dt.date(2026, 1, 1)
    lesson = content.lesson("m01.L1")
    state.record_grader(lesson.id, 3, 3)
    st = state.load()
    for d in content.module("m01").derivations.values():
        if d.lesson == lesson.id:
            st["derivations"][d.id] = {"tries": 1, "done": day.isoformat()}
    state.save(st)
    for cid in lesson.concepts:
        state.record_concept(cid, True, day)
    monkeypatch.setattr(state, "today", lambda: day)
    row = api.overview()["modules"][0]["lessons"][0]
    assert row["mark"] == "practised" and row["done"] and row["due"] == 0
    assert row["learned"] == {"done": 0, "total": len(lesson.concepts)}
    assert row["review_on"] == "2026-01-02"
    later = day + dt.timedelta(days=1)
    monkeypatch.setattr(state, "today", lambda: later)
    assert api.overview()["modules"][0]["lessons"][0]["due"] == len(lesson.concepts)
    for cid in lesson.concepts:
        state.record_concept(cid, True, later)
    row = api.overview()["modules"][0]["lessons"][0]
    assert row["mark"] == "learned" and row["due"] == 0 and row["review_on"] is None


def test_overview_shows_no_answers():
    """Progress only: no drill answers, derivation targets or grader internals."""
    text = json.dumps(api.overview())
    for d in (d for m in content.MODULES.values() for d in m.derivations.values()):
        assert d.target not in text or len(d.target) < 4, d.id
    for word in ('"answer"', '"target"', '"why"', '"expected"'):
        assert word not in text


@pytest.mark.parametrize("cmd,arg,expected", [
    ("next", "", ["next"]),
    ("status", None, ["status"]),
    ("review", "", ["review"]),
    ("check", "m01.L1", ["check", "m01.L1"]),
    ("check", "M1.l1", ["check", "m01.L1"]),
    ("drill", "m01", ["drill", "m01"]),
    ("drill", "m01.L2", ["drill", "m01.L2"]),
    ("derive", "m01.D1", ["derive", "m01.D1"]),
    ("interview", "m02", ["interview", "m02"]),
    ("interview", "", ["interview"]),
    ("exam", "m1", ["exam", "m01"]),
])
def test_allowed_commands(cmd, arg, expected):
    assert api.command_args(cmd, arg) == expected


@pytest.mark.parametrize("cmd,arg", [
    ("rm", "-rf"),                     # not a command of the course
    ("reset", "--yes"),                # deletes progress: not from the home screen
    ("exam-log", "m01"),               # only `adcs-academy exam` (or /examine) records exams
    ("exam", ""),                      # needs a module
    ("exam", "m01.L1"),                # a lesson, not a module
    ("check", ""),                     # needs a lesson
    ("check", "m01.L99"),              # unknown lesson
    ("check", "m01.L1; rm -rf ~"),     # shell text
    ("check", "m01.L1 && calc"),
    ("drill", "$(whoami)"),
    ("status", "m01"),                 # takes no argument
    ("derive", "m01.L1"),              # a lesson, not a derivation
])
def test_refused_commands(cmd, arg):
    with pytest.raises(api.BadCommand):
        api.command_args(cmd, arg)


def test_concept_ids_are_drill_targets():
    cid = next(iter(content.module("m01").concepts))
    assert api.command_args("drill", cid) == ["drill", cid]


def test_cli_passes_options_to_the_app(monkeypatch):
    seen = {}
    monkeypatch.setattr("adcs_academy.app.launch", lambda argv: seen.setdefault("argv", argv) and 0)
    from adcs_academy import cli
    cli.main(["app", "--no-browser", "--port", "9999"])
    assert seen["argv"] == ["--no-browser", "--port", "9999"]


def test_jupyter_options():
    args = server.parse_args(["--port", "1234", "--no-browser", "--allow-root"])
    argv = server.jupyter_argv(args, "tok")
    assert "--ServerApp.port=1234" in argv and "--no-browser" in argv and "--allow-root" in argv
    assert "--IdentityProvider.token=tok" in argv
    assert argv[argv.index("--ServerApp.jpserver_extensions") + 1] == "adcs_academy.app=True"
    assert "--ServerApp.default_url=/adcs-academy" in argv
    assert "--LabApp.news_url=" in argv  # no calls to the internet
    assert "--ServerApp.ip=127.0.0.1" in argv  # never listens on the network by default
    assert "--LabApp.expose_app_in_browser=True" in argv  # UX-03/04: save and open from the home page


def test_app_prints_an_address_that_opens(monkeypatch, capsys):
    """On WSL no browser opens, and Jupyter prints `token=...` instead of the token."""
    from types import SimpleNamespace
    callbacks = []
    fake = SimpleNamespace(
        web_app=SimpleNamespace(settings={"base_url": "/"}, add_handlers=lambda *a: None),
        log=SimpleNamespace(info=lambda *a: None),
        io_loop=SimpleNamespace(add_callback=callbacks.append),
        connection_url="http://127.0.0.1:4321/", identity_provider=SimpleNamespace(token="tok"))

    def start(argv):
        monkeypatch.setattr("jupyterlab.labapp.LabApp.launch_instance",
                            lambda **kw: server._load_jupyter_server_extension(fake))
        monkeypatch.setenv("PATH", os.environ["PATH"])
        server.launch(["--no-build", *argv])
        while callbacks:
            callbacks.pop()()
        return capsys.readouterr().out

    monkeypatch.setattr(server, "_print_address", False)
    assert "    http://localhost:4321/adcs-academy?token=tok\n" in start([])
    assert "tok" not in start(["--token", "tok"])      # the desktop app: not in its log file


def test_extra_options_replace_the_defaults():
    args = server.parse_args(["--ServerApp.port_retries=0"])
    argv = server.jupyter_argv(args, "tok")
    assert [a for a in argv if a.startswith("--ServerApp.port_retries")] == ["--ServerApp.port_retries=0"]


def test_static_files_are_packaged():
    static = Path(server.STATIC)
    for name in ("index.html", "app.js", "style.css", "vendor/xterm.js", "vendor/xterm.css",
                 "vendor/addon-fit.js", "vendor/LICENSE-xterm", "tokens.css", "../lab_settings/overrides.json",
                 "../lab_settings/page_config.json"):
        assert (static / name).is_file(), name
    assert "{{BASE_URL}}" in (static / "index.html").read_text(encoding="utf-8")


# ---- the running server ------------------------------------------------------

def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def app_server(tmp_path_factory):
    """`adcs-academy app` on a course copy (graders, lessons, pristine stubs)."""
    course = tmp_path_factory.mktemp("course")
    skip = shutil.ignore_patterns("__pycache__", "*.pyc", "*.ipynb")
    for name in ("graders", "lessons", "projects"):
        shutil.copytree(ROOT / name, course / name, ignore=skip)
    shutil.copytree(STUBS, course / "workspace", ignore=skip)
    (course / "workspace" / "__init__.py").write_text("", encoding="utf-8")
    port, token = _free_port(), "test-token-123"
    env = dict(os.environ, ADCS_ACADEMY_ROOT=str(course), ADCS_ACADEMY_PROGRESS_DIR=str(course / "progress"),
               PYTHONPATH=os.pathsep.join(filter(None, [str(course), os.environ.get("PYTHONPATH")])),
               JUPYTER_RUNTIME_DIR=str(course / ".runtime"), PYTHONIOENCODING="utf-8",
               JUPYTERLAB_WORKSPACES_DIR=str(course / ".workspaces"),   # no layout from other runs
               JUPYTERLAB_SETTINGS_DIR=str(course / ".lab-settings"))   # ... and no theme
    extra = ["--allow-root"] if hasattr(os, "geteuid") and os.geteuid() == 0 else []
    log = open(course / "server.log", "w", encoding="utf-8")
    proc = subprocess.Popen([sys.executable, "-m", "adcs_academy.cli", "app", "--no-browser",
                             "--port", str(port), "--token", token, *extra],
                            cwd=course, env=env, stdout=log, stderr=subprocess.STDOUT)
    base = f"http://127.0.0.1:{port}"
    direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(120):
        try:
            direct.open(f"{base}/api/status?token={token}", timeout=2)
            break
        except OSError:
            if proc.poll() is not None:
                break
            time.sleep(0.5)
    else:
        proc.kill()
        pytest.fail("adcs-academy app did not start:\n" + (course / "server.log").read_text(encoding="utf-8"))
    if proc.poll() is not None:
        pytest.fail("adcs-academy app stopped:\n" + (course / "server.log").read_text(encoding="utf-8"))
    yield {"base": base, "token": token, "course": course}
    proc.terminate()
    try:
        proc.wait(timeout=20)
    except subprocess.TimeoutExpired:
        proc.kill()
    log.close()


def _session(srv):
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar),
                                         urllib.request.ProxyHandler({}))
    page = opener.open(f"{srv['base']}/adcs-academy?token={srv['token']}", timeout=10).read().decode()
    xsrf = next(c.value for c in jar if c.name == "_xsrf")
    return opener, xsrf, page


def _post(opener, xsrf, url, body, timeout=300):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "X-XSRFToken": xsrf})
    return opener.open(req, timeout=timeout)


def test_app_builds_the_notebooks_first(app_server):
    assert (app_server["course"] / "notebooks" / "m01" / "L1_frames_and_dcms.ipynb").is_file()


def test_home_page_needs_the_token(app_server):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with pytest.raises(urllib.error.HTTPError) as exc:
        opener.open(f"{app_server['base']}/adcs-academy/api/overview", timeout=10)
    assert exc.value.code == 403
    page = opener.open(f"{app_server['base']}/adcs-academy", timeout=10)
    assert "/login" in page.geturl()  # no token: the login page, not the home screen


def test_home_page_and_overview(app_server):
    opener, _, page = _session(app_server)
    assert "<title>Home – ADCS Academy</title>" in page and "/adcs-academy/static/app.js" in page
    data = json.loads(opener.open(f"{app_server['base']}/adcs-academy/api/overview", timeout=30).read())
    assert data["root"] == str(app_server["course"])
    js = opener.open(f"{app_server['base']}/adcs-academy/static/app.js", timeout=10).read()
    assert b"runInTerminal" in js


def test_check_runs_the_grader(app_server):
    opener, xsrf, _ = _session(app_server)
    r = json.loads(_post(opener, xsrf, f"{app_server['base']}/adcs-academy/api/check",
                         {"lesson": "m01.L1"}).read())
    assert r["code"] == 1 and "m01.L1: 0/" in r["output"] and "not implemented yet" in r["output"]
    data = json.loads(opener.open(f"{app_server['base']}/adcs-academy/api/overview", timeout=30).read())
    l1 = data["modules"][0]["lessons"][0]
    assert l1["grader"] and l1["grader"]["passed"] == 0  # the check was recorded


def test_post_needs_the_xsrf_header(app_server):
    opener, _, _ = _session(app_server)
    with pytest.raises(urllib.error.HTTPError) as exc:
        _post(opener, "wrong", f"{app_server['base']}/adcs-academy/api/check", {"lesson": "m01.L1"})
    assert exc.value.code == 403


def test_run_opens_a_terminal_only_for_allowed_commands(app_server):
    opener, xsrf, _ = _session(app_server)
    r = json.loads(_post(opener, xsrf, f"{app_server['base']}/adcs-academy/api/run",
                         {"cmd": "drill", "arg": "m01.L1"}).read())
    assert r["command"] == "adcs-academy drill m01.L1" and r["name"]
    terms = json.loads(opener.open(f"{app_server['base']}/api/terminals", timeout=10).read())
    assert r["name"] in [t["name"] for t in terms]
    with pytest.raises(urllib.error.HTTPError) as exc:
        _post(opener, xsrf, f"{app_server['base']}/adcs-academy/api/run", {"cmd": "reset", "arg": "--yes"})
    assert exc.value.code == 400


# ---- update check (desktop app only) ----------------------------------------

from adcs_academy.app import updates  # noqa: E402


@pytest.mark.parametrize("latest,current,newer", [
    ("v0.12.0", "0.11.2", True), ("0.11.3", "0.11.2", True), ("v1.0.0", "0.99.9", True),
    ("v0.11.2", "0.11.2", False), ("v0.10.9", "0.11.2", False), ("nightly", "0.11.2", False),
    ("", "0.11.2", False),
])
def test_is_newer(latest, current, newer):
    assert updates.is_newer(latest, current) is newer


def test_no_update_check_outside_the_desktop_app(tmp_path, monkeypatch):
    monkeypatch.delenv("ADCS_ACADEMY_DESKTOP", raising=False)
    calls = []
    out = updates.check(tmp_path / "c.json", fetch=lambda: calls.append(1) or {})
    assert not out["enabled"] and not out["newer"] and not calls


def test_update_check_can_be_turned_off(tmp_path, monkeypatch):
    monkeypatch.setenv("ADCS_ACADEMY_DESKTOP", "1")
    monkeypatch.setenv("ADCS_ACADEMY_NO_UPDATE_CHECK", "1")
    calls = []
    assert not updates.check(tmp_path / "c.json", fetch=lambda: calls.append(1) or {})["enabled"]
    assert not calls


def test_update_check_once_a_day(tmp_path, monkeypatch):
    monkeypatch.setenv("ADCS_ACADEMY_DESKTOP", "1")
    monkeypatch.delenv("ADCS_ACADEMY_NO_UPDATE_CHECK", raising=False)
    calls = []

    def fetch():
        calls.append(1)
        return {"tag": "v99.0.0", "url": f"https://github.com/{updates.REPO}/releases/tag/v99.0.0"}

    cache = tmp_path / "c.json"
    out = updates.check(cache, now=1000.0, fetch=fetch)
    assert out["newer"] and out["latest"] == "99.0.0" and out["url"].endswith("/v99.0.0")
    assert updates.check(cache, now=1000.0 + 3600, fetch=fetch)["newer"]
    assert len(calls) == 1
    updates.check(cache, now=1000.0 + 25 * 3600, fetch=fetch)
    assert len(calls) == 2


def test_update_check_offline_and_odd_answers(tmp_path, monkeypatch):
    monkeypatch.setenv("ADCS_ACADEMY_DESKTOP", "1")
    monkeypatch.delenv("ADCS_ACADEMY_NO_UPDATE_CHECK", raising=False)

    def offline():
        raise OSError("no network")

    out = updates.check(tmp_path / "a.json", fetch=offline)
    assert out["enabled"] and not out["newer"]
    # A link that is not this repository's release page is never shown.
    out = updates.check(tmp_path / "b.json", fetch=lambda: {"tag": "v99.0.0", "url": "https://evil.example/x"})
    assert out["newer"] and out["url"] == updates.RELEASES_PAGE


# ---- lectures tab ------------------------------------------------------------

from adcs_academy.app import lectures  # noqa: E402

class FakeGitHub:
    def __init__(self, files=None, fail=False):
        self.calls, self.fail = [], fail
        self.files = files or {"m01-L1.vtt": b"WEBVTT\n"}

    def __call__(self, url):
        self.calls.append(url)
        if self.fail:
            raise OSError("offline")
        return self.files[url.rsplit("/", 1)[1]]


@pytest.fixture
def lecture_root(tmp_path, monkeypatch):
    """A course folder of the desktop app: it has no videos."""
    monkeypatch.setenv("ADCS_ACADEMY_ROOT", str(tmp_path))
    return tmp_path


@pytest.mark.parametrize("bad", ["m01.L99", "../etc/passwd", "m01-L1", "m1.L1", "", None, "m01.L1/../x", "h01.L10", "h02.L1", "m00.L2"])
def test_lecture_ids_are_checked(bad):
    with pytest.raises(lectures.UnknownLecture):
        lectures.check_id(bad)


def test_lecture_listing(lecture_root):
    mods = lectures.listing()
    assert [l["id"] for m in mods[1:-1] for l in m["lectures"]] == [l.id for l in content.all_lessons()]
    assert mods[0]["lectures"] == [{"id": "m00.L1", "title": "Introduction to ADCS Academy", "downloaded": False,
                                    "duration": lectures.video_table()["m00.L1"].duration}]
    assert not any(l["downloaded"] for m in mods for l in m["lectures"])


def test_hardware_videos_have_the_titles_of_their_scripts(lecture_root):
    """The hardware series (h01) has no lessons: its titles are in the app, and the scripts are the reference."""
    from adcs_academy.lecture_script import load_script
    scripts = sorted((Path(__file__).resolve().parents[1] / "lectures" / "h01").glob("L*.script.md"))
    titles = {s.lecture_id: s.title for s in map(load_script, scripts)}
    group = lectures.listing()[-1]
    assert group["id"] == "h01" and {l["id"]: l["title"] for l in group["lectures"]} == titles
    assert lectures.check_id("h01.L9") == "h01.L9"
    # every video belongs to the drone work of one module
    assert [v["id"] for m in content.MODULES for v in lectures.drone_videos(m)] == sorted(titles)


def test_the_introduction_has_the_title_of_its_script(lecture_root):
    from adcs_academy.lecture_script import load_script
    s = load_script(next((Path(__file__).resolve().parents[1] / "lectures" / "m00").glob("L1_*.script.md")))
    assert lectures.INTRO_TITLES == {s.lecture_id: s.title}


def test_lecture_details(lecture_root):
    gh = FakeGitHub()
    d = lectures.details("m01.L1", "/adcs-academy/lectures/files/", "/adcs-academy/static/", fetch=gh)
    assert d["title"] == content.lesson("m01.L1").title
    assert d["chapters"][0]["start"] == 0.0 and 60 < d["chapters"][1]["start"] < d["duration"]
    assert d["subtitles"] == "/adcs-academy/lectures/files/m01-L1.vtt"
    assert d["poster"] == "/adcs-academy/static/posters/m01-L1.jpg"
    # the videos of this version of the program, not of a later one with other chapter times
    from adcs_academy import __version__
    assert d["video"] == d["remote_video"]
    assert d["video"].endswith(f"/adcs-academy/raw/v{__version__}/videos/m01-L1.mp4")
    assert not d["downloaded"] and not d["in_clone"]
    # cached: no second fetch; offline later: the cached copy still works
    lectures.details("m01.L1", "/x/", fetch=gh)
    assert len(gh.calls) == 1
    assert lectures.details("m01.L1", "/x/", fetch=FakeGitHub(fail=True))["subtitles"]


def test_a_new_version_gets_its_own_subtitles_and_video(lecture_root, monkeypatch):
    """After an update of the app, the old subtitles (up to a week) and the old offline copy
    (for ever) played with the chapter times of the new video."""
    size = lectures.video_table()["m01.L1"].size_bytes
    folder = lecture_root / ".adcs-academy" / "lectures"
    folder.mkdir(parents=True)
    (folder / "m01-L1.vtt").write_bytes(b"WEBVTT old\n")          # an older version: no note
    with open(folder / "m01-L1.mp4", "wb") as f:
        f.truncate(size - 1)
    d = lectures.details("m01.L1", "/x/", fetch=FakeGitHub(fail=True))       # offline: better than nothing
    assert d["outdated"] and d["downloaded"] and d["video"] == "/x/m01-L1.mp4" and d["subtitles"]
    gh = FakeGitHub()
    d = lectures.details("m01.L1", "/x/", fetch=gh)
    assert d["outdated"] and d["video"] == d["remote_video"] and len(gh.calls) == 1
    assert (folder / "m01-L1.vtt").read_bytes() == b"WEBVTT\n"
    with open(folder / "m01-L1.mp4", "wb") as f:
        f.truncate(size)
    d = lectures.details("m01.L1", "/x/", fetch=gh)
    assert not d["outdated"] and d["video"] == "/x/m01-L1.mp4" and len(gh.calls) == 1


def test_lecture_details_offline_without_cache(lecture_root):
    """Without a connection the chapters are still there; only the subtitles are missing."""
    d = lectures.details("m01.L1", "/x/", fetch=FakeGitHub(fail=True))
    assert d["chapters"] and d["subtitles"] is None


def test_a_clone_plays_its_own_videos(lecture_root):
    videos = lecture_root / "videos"
    videos.mkdir()
    (videos / "m01-L1.mp4").write_bytes(b"video")
    (videos / "m01-L1.vtt").write_text("WEBVTT\n")
    gh = FakeGitHub(fail=True)
    d = lectures.details("m01.L1", "/base/", fetch=gh)
    assert d["video"] == "/base/m01-L1.mp4" and d["subtitles"] == "/base/m01-L1.vtt"
    assert d["downloaded"] and d["in_clone"] and gh.calls == []
    assert lectures.file_folder("m01-L1.mp4") == videos
    assert lectures.listing()[1]["lectures"][0]["downloaded"]
    lectures.delete_download("m01.L1")                       # never touches a file of the repository
    assert (videos / "m01-L1.mp4").is_file()


def test_chapters_and_posters_are_complete():
    table = lectures.video_table()
    assert list(table) == sorted([l.id for l in content.all_lessons()] + list(lectures.EXTRA_TITLES))
    for lid, v in table.items():
        starts = [c["start"] for c in v.chapters]
        assert v.sources and all(0 <= c["time"] < v.duration for c in v.sources), lid
        assert len(starts) > 3 and starts[0] == 0 and starts == sorted(set(starts)) and starts[-1] < v.duration, lid
        assert (lectures.POSTERS / f"{lectures.stem(lid)}.jpg").read_bytes()[:2] == b"\xff\xd8", lid
    assert lectures.format_table(table) == lectures.TABLE.read_text(encoding="utf-8")


class FakeResponse:
    def __init__(self, data, length=None):
        self.data, self.headers = data, {"Content-Length": str(len(data) if length is None else length)}

    def read(self, n=-1):
        out, self.data = (self.data, b"") if n < 0 else (self.data[:n], self.data[n:])
        return out

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_keep_a_lecture_offline(lecture_root, monkeypatch):
    monkeypatch.setattr(lectures, "outdated", lambda lid: False)      # the fake video is short
    state = lectures.start_download("m01.L1", opener=lambda req, timeout: FakeResponse(b"video" * 1000),
                                    wait=True)
    assert lectures.video_file("m01.L1").read_bytes() == b"video" * 1000
    assert not state.get("running")
    d = lectures.details("m01.L1", "/base/", fetch=FakeGitHub())
    assert d["downloaded"] and d["video"] == "/base/m01-L1.mp4"
    lectures.delete_download("m01.L1")
    assert not lectures.video_file("m01.L1").exists()


def test_a_broken_download_leaves_no_file(lecture_root):
    state = lectures.start_download("m01.L2", opener=lambda req, timeout: FakeResponse(b"abc", length=99),
                                    wait=True)
    assert state["error"] and "stopped" in state["error"]
    assert not list((lecture_root / ".adcs-academy" / "lectures").glob("m01-L2*"))


class SlowResponse(FakeResponse):
    """A download that sends one block, then waits until the test lets it go on."""

    def __init__(self, gate):
        super().__init__(b"x" * (1 << 20) * 3)
        self.gate = gate

    def read(self, n=-1):
        if len(self.data) < (3 << 20):
            self.gate.wait(10)
        return super().read(n)


def test_a_download_can_be_cancelled(lecture_root):
    """UX-12: Cancel stops a lecture download and leaves no part file."""
    import threading
    gate = threading.Event()
    lectures.start_download("m01.L3", opener=lambda req, timeout: SlowResponse(gate))
    for _ in range(100):
        if lectures._download_state("m01.L3").get("download", {}).get("done"):
            break
        time.sleep(0.05)
    assert lectures.cancel_download("m01.L3")
    gate.set()
    for _ in range(100):
        if not lectures._download_state("m01.L3"):
            break
        time.sleep(0.05)
    assert lectures._download_state("m01.L3") == {}            # no error shown: the learner chose it
    assert not list((lecture_root / ".adcs-academy" / "lectures").glob("m01-L3*"))
    assert not lectures.cancel_download("m01.L3")             # nothing runs now


_SLOW_TREE = """import subprocess, sys, time
child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
print(child.pid, flush=True)
time.sleep(120)
"""


def _alive(pid):
    if os.name == "nt":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout
        return str(pid) in out
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    try:                                   # a zombie (ended, not yet reaped) counts as ended
        with open(f"/proc/{pid}/stat") as f:
            return f.read().split(")")[-1].split()[0] != "Z"
    except OSError:
        return True


def test_cancel_stops_a_job_and_its_children(tmp_path):
    """UX-12: Cancel stops a running check with the grader that it started (the whole tree)."""
    import threading
    from adcs_academy.app import server
    result = {}
    t = threading.Thread(target=lambda: result.update(
        r=server._run_job([sys.executable, "-c", _SLOW_TREE], "check", tmp_path)))
    t.start()
    for _ in range(100):
        if "check" in server._jobs:
            break
        time.sleep(0.05)
    time.sleep(1.0)                        # the child has started
    started = time.monotonic()
    assert server.cancel("check")
    t.join(30)
    assert not t.is_alive() and time.monotonic() - started < server.STOP_GRACE + 5
    proc, cancelled = result["r"]
    assert cancelled
    child = int(proc.stdout.split()[0])
    for _ in range(150):                   # a loaded CI machine needed more than 5 s once
        if not _alive(child):
            break
        time.sleep(0.1)
    stat = Path(f"/proc/{child}/stat")
    assert not _alive(child), stat.read_text() if stat.exists() else f"process {child} still runs"
    assert not server.cancel("check")      # nothing runs now


_STUBBORN_TREE = """import subprocess, sys, time
code = "import signal, sys, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); open(sys.argv[1], 'w').close(); time.sleep(120)"
child = subprocess.Popen([sys.executable, "-c", code, sys.argv[1]])
print(child.pid, flush=True)
time.sleep(120)
"""


@pytest.mark.skipif(os.name == "nt", reason="POSIX process groups")
def test_cancel_kills_a_child_that_outlives_its_parent(tmp_path):
    """UX-12: the hard kill also reaches a child that ignores the polite stop after the
    job's own process has already ended."""
    import threading
    from adcs_academy.app import server
    ready = tmp_path / "ready"
    result = {}
    t = threading.Thread(target=lambda: result.update(
        r=server._run_job([sys.executable, "-c", _STUBBORN_TREE, str(ready)], "check", tmp_path)))
    t.start()
    for _ in range(300):
        if ready.exists():
            break
        time.sleep(0.05)
    assert ready.exists(), "the child did not start"
    assert server.cancel("check")
    t.join(30)
    proc, cancelled = result["r"]
    assert cancelled
    child = int(proc.stdout.split()[0])
    try:
        for _ in range(int((server.STOP_GRACE + 10) / 0.1)):
            if not _alive(child):
                break
            time.sleep(0.1)
        assert not _alive(child), f"process {child} still runs after the hard kill"
    finally:
        if _alive(child):
            os.kill(child, signal.SIGKILL)


def test_cancel_route(app_server):
    opener, xsrf, _ = _session(app_server)
    base = app_server["base"]
    assert json.loads(_post(opener, xsrf, f"{base}/adcs-academy/api/cancel", {"job": "check"}).read()) == \
        {"cancelled": False}
    with pytest.raises(urllib.error.HTTPError) as exc:
        _post(opener, xsrf, f"{base}/adcs-academy/api/cancel", {"job": "rm"})
    assert exc.value.code == 400


def test_lecture_routes(app_server):
    folder = app_server["course"] / ".adcs-academy" / "lectures"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "m01-L1.vtt").write_bytes(b"WEBVTT\n")
    (folder / "m01-L1.vtt.version").write_text(lectures.__version__)
    (folder / "m01-L1.mp4").write_bytes(bytes(range(256)) * 40)
    with open(folder / "m01-L1.mp4", "r+b") as f:
        f.truncate(lectures.video_table()["m01.L1"].size_bytes)
    opener, xsrf, _ = _session(app_server)
    base = app_server["base"]
    mods = json.loads(opener.open(f"{base}/adcs-academy/api/lectures", timeout=10).read())
    assert mods[1]["lectures"][0] == {"id": "m01.L1", "title": mods[1]["lectures"][0]["title"],
                                      "downloaded": True,
                                      "duration": lectures.video_table()["m01.L1"].duration}
    d = json.loads(opener.open(f"{base}/adcs-academy/api/lectures/m01.L1", timeout=30).read())
    assert d["video"] == "/adcs-academy/lectures/files/m01-L1.mp4"
    assert opener.open(f"{base}{d['poster']}", timeout=10).read()[:2] == b"\xff\xd8"
    req = urllib.request.Request(f"{base}{d['video']}", headers={"Range": "bytes=100-199"})
    r = opener.open(req, timeout=10)
    assert r.status == 206 and len(r.read()) == 100  # seeking works
    assert opener.open(f"{base}{d['subtitles']}", timeout=10).read() == b"WEBVTT\n"
    with pytest.raises(urllib.error.HTTPError) as exc:
        opener.open(f"{base}/adcs-academy/api/lectures/m01.L99", timeout=10)
    assert exc.value.code == 404
    with pytest.raises(urllib.error.HTTPError):
        opener.open(f"{base}/adcs-academy/lectures/files/..%2F..%2Fprogress%2Fstate.json", timeout=10)
    # a git clone: the video comes from the folder videos/
    (app_server["course"] / "videos").mkdir()
    (app_server["course"] / "videos" / "m01-L2.mp4").write_bytes(b"clone")
    assert opener.open(f"{base}/adcs-academy/lectures/files/m01-L2.mp4", timeout=10).read() == b"clone"
    shutil.rmtree(app_server["course"] / "videos")
    r = json.loads(_post(opener, xsrf, f"{base}/adcs-academy/api/lectures/m01.L1", {"action": "delete"}).read())
    assert r == {"deleted": True} and not (folder / "m01-L1.mp4").exists()


# ---- layout in a real browser (visual audit 2026-12-15) ---------------------------
# Needs Playwright with Chromium: CI runs these in the e2e job on Linux (ADCS_ACADEMY_UI=1).

UI = os.environ.get("ADCS_ACADEMY_UI") == "1"
ui = pytest.mark.skipif(not UI, reason="browser layout tests: set ADCS_ACADEMY_UI=1 (needs Playwright)")


@pytest.fixture(scope="module")
def browser():
    from playwright.sync_api import sync_playwright   # ADCS_ACADEMY_UI=1 without Playwright fails here
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


def _home(browser, srv, width=800, height=560, scheme="light"):
    page = browser.new_page(viewport={"width": width, "height": height}, color_scheme=scheme)
    page.goto(f"{srv['base']}/adcs-academy?token={srv['token']}")
    page.wait_for_selector("section.module")
    page.click("#tree .tree-mod[data-id=m01]")   # Home shows the module of the last place: start at m01
    page.wait_for_selector("section.module[data-id=m01]")
    return page


def _each_module(page):
    """Selects each module in the course tree in turn: Home shows one module at a time."""
    ids = page.eval_on_selector_all("#tree .tree-mod", "bs => bs.map((b) => b.dataset.id)")
    assert len(ids) == 10
    for mid in ids:
        page.click(f"#tree .tree-mod[data-id={mid}]")
        page.wait_for_selector(f"section.module[data-id={mid}]")
        yield mid


# Contrast of each element's text against the card behind it (WCAG relative luminance).
_CONTRAST_JS = """(sel) => {
  const lum = (c) => { const v = c.match(/[\\d.]+/g).slice(0, 3).map((x) => { x /= 255;
    return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; });
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const bg = (el) => { for (; el; el = el.parentElement) { const c = getComputedStyle(el).backgroundColor;
    if (!/rgba\\(.*, 0\\)$/.test(c) && c !== "transparent") return c; } return "rgb(255, 255, 255)"; };
  return [...document.querySelectorAll(sel)].map((el) => {
    const a = lum(getComputedStyle(el).color), b = lum(bg(el));
    return [el.textContent.trim().slice(0, 30), (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)];
  });
}"""


@ui
@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_layout_nothing_leaves_the_smallest_window(browser, app_server, scheme):
    """VIS-01, VIS-05: at the desktop app's minimum size every button stays inside. 780 px:
    the window is at least 800 px, less a classic Windows scroll bar (17 px)."""
    page = _home(browser, app_server, width=780, scheme=scheme)
    for mid in _each_module(page):
        out = page.evaluate("""() => [...document.querySelectorAll('button, a, .chip, td')]
            .filter((e) => e.offsetParent && e.getBoundingClientRect().right > document.documentElement.clientWidth + 0.5)
            .map((e) => e.textContent.trim().slice(0, 30))""")
        assert not out, f"{mid}: outside the window: {out[:10]}"
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    page.close()


@ui
@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_layout_text_contrast(browser, app_server, scheme):
    """VIS-02, VIS-03: links and primary buttons are readable in both themes (WCAG AA 4.5:1)."""
    page = _home(browser, app_server, width=1280, height=860, scheme=scheme)
    for sel in ("#next a", "button.primary", "button:not(.primary)", ".chip.ok", ".chip.bad"):
        low = [(t, round(c, 2)) for t, c in page.evaluate(_CONTRAST_JS, sel) if c < 4.5]
        assert not low, f"{sel}: {low[:5]}"
    page.close()


@ui
def test_layout_panel_edges_say_their_size(browser, app_server):
    """VAL-05 (found with axe-core, WCAG 4.1.2): an edge that takes the focus has a value."""
    page = _home(browser, app_server, width=1280, height=860)
    page.click("#help-toggle")
    for edge, lo, hi in (("#tree-resize", 160, 480), ("#help-resize", 240, 640)):
        page.wait_for_selector(f"{edge}[aria-valuenow]", state="attached", timeout=5000)
        now = float(page.get_attribute(edge, "aria-valuenow"))
        assert lo <= now <= hi, (edge, now)
        page.focus(edge)
        page.keyboard.press("Home")
        assert float(page.get_attribute(edge, "aria-valuenow")) == lo
    with page.expect_response("**/prefs"):    # as before, for the next tests
        page.evaluate("showHelp(false); savePref('tree_w', null); savePref('help_w', null);")
    page.wait_for_timeout(500)
    page.close()


@ui
def test_layout_jupyterlab_frame_starts_below_the_bar(browser, app_server):
    """VIS-04: the JupyterLab frame does not slide under the top bar."""
    page = _home(browser, app_server, width=1280, height=860)
    page.click("#tab-lab")
    top, bar = page.evaluate("[document.getElementById('lab').getBoundingClientRect().top,"
                             " document.querySelector('.top').getBoundingClientRect().bottom]")
    assert top >= bar - 0.5
    assert page.locator("#refresh").count() == 0  # UX-16: no Refresh (Home loads when shown)
    page.close()


@ui
def test_layout_notebook_fills_jupyterlab_after_a_visit_to_home(browser, app_server):
    """JupyterLab measured itself while its frame was hidden. A lesson opened again from Home
    was then a strip of 12 px next to the file list, until the window changed size."""
    page = _home(browser, app_server, width=1280, height=860)
    lab = page.frame_locator("#lab")
    page.click("#tab-lab")
    page.wait_for_function("document.getElementById('lab-loading').hidden", timeout=60000)
    if not lab.locator("#jp-left-stack").is_visible():     # the learner left the file list open
        lab.locator(".jp-SideBar.jp-mod-left [data-id=filebrowser]").click()
    for _ in range(2):
        page.click("#tab-home")
        page.wait_for_timeout(1500)
        page.locator("a", has_text="lesson m01.L1").first.click()
        lab.locator(".jp-NotebookPanel").first.wait_for(state="attached", timeout=60000)
        page.wait_for_timeout(1500)
    assert lab.locator("#jp-main-content-panel").evaluate("e => e.offsetWidth") == 1280
    page.close()


def _act(scope, name):
    """Clicks the action `name` of a lesson row or a module foot: the visible next-step
    button, or the same action in its "More" list (UX-08)."""
    named = re.compile("^" + re.escape(name) + "( |$)")     # "Check m01.L1": the name says its lesson
    target = scope.get_by_role("button", name=named).or_(scope.get_by_role("link", name=named)).first
    if not target.is_visible():
        scope.locator("details.more > summary").first.click()
    target.click()


@ui
def test_layout_terminal_shows_only_the_command(browser, app_server):
    """VIS-06: the terminal panel runs the command itself: no shell prompt, no echoed command."""
    page = _home(browser, app_server, width=1280, height=860)
    _act(page.locator("section.module[data-id=m01] tr").first, "Drill")
    page.wait_for_function("document.querySelector('.xterm-rows') && /answer>/.test(document.querySelector('.xterm-rows').innerText)",
                           timeout=60000)
    text = page.inner_text(".xterm-rows")
    assert "adcs-academy drill" not in text and "$ " not in text.split("answer>")[0]
    page.click("#panel-close")
    page.close()


# ---- sessions in the panel (UX audit 2026-12-17: UX-01, UX-02) ---------------------

_PROMPT = ("document.querySelector('.xterm-rows') && "
           "/answer>/.test(document.querySelector('.xterm-rows').innerText)")


def _terminals(page):
    return page.evaluate("""async () => (await (await fetch('/api/terminals',
        {credentials: 'same-origin'})).json()).map((t) => t.name).sort()""")


@ui
def test_session_running_exam_asks_before_it_ends(browser, app_server):
    """UX-01: Close, or a click on another command, never ends a running exam without a
    question; Escape and the default button keep the exam."""
    page = _home(browser, app_server, width=1280, height=860)
    _act(page.locator("section.module[data-id=m01] .module-foot"), "Take the exam")
    page.wait_for_function(_PROMPT, timeout=60000)
    running = _terminals(page)
    assert running
    page.click("#panel-close")
    assert page.is_visible("#confirm")
    assert page.evaluate("document.activeElement.id") == "confirm-keep"
    page.click("#confirm-keep")
    page.wait_for_selector("#confirm", state="hidden", timeout=5000)
    assert page.is_visible("#panel")
    assert _terminals(page) == running
    _act(page.locator("section.module[data-id=m01] tr").first, "Check")
    assert page.is_visible("#confirm")
    page.keyboard.press("Escape")
    page.wait_for_selector("#confirm", state="hidden", timeout=5000)
    assert page.inner_text("#panel-title") == "adcs-academy exam m01"
    assert _terminals(page) == running
    page.click("#panel-close")
    page.click("#confirm-stop")
    page.wait_for_selector("#panel", state="hidden", timeout=5000)
    page.wait_for_function("""async (names) => { const now = (await (await fetch('/api/terminals',
        {credentials: 'same-origin'})).json()).map((t) => t.name);
        return names.every((n) => !now.includes(n)); }""", arg=running, timeout=20000)
    page.close()


@ui
def test_session_goes_on_while_another_tab_is_open(browser, app_server):
    """UX-01: a tab change hides the panel but keeps the command; the top-bar marker brings
    it back. A drill saves every answer, so Close asks nothing."""
    page = _home(browser, app_server, width=1280, height=860)
    _act(page.locator("section.module[data-id=m01] tr").first, "Drill")
    page.wait_for_function(_PROMPT, timeout=60000)
    running = _terminals(page)
    page.click("#tab-lectures")
    assert page.is_hidden("#panel")
    assert page.is_visible("#session-marker")
    assert "adcs-academy drill m01.L1" in page.inner_text("#session-marker")
    page.click("#session-marker")
    assert page.get_attribute("#tab-home", "aria-current") == "page"
    assert page.is_visible("#panel") and page.is_hidden("#session-marker")
    assert "answer>" in page.inner_text(".xterm-rows")
    assert _terminals(page) == running
    page.click("#panel-close")
    page.wait_for_selector("#panel", state="hidden", timeout=5000)
    assert page.is_hidden("#confirm")
    page.close()


@ui
def test_check_report_is_still_there_after_a_tab_change(browser, app_server):
    """UX-02: the learner opens the code to fix the failed checks; back on the home screen
    the report is still shown."""
    page = _home(browser, app_server, width=1280, height=860)
    _act(page.locator("section.module[data-id=m01] tr").first, "Check")
    page.wait_for_function("document.getElementById('panel-output').textContent.includes('checks passed')",
                           timeout=120000)
    page.click("#tab-lab")
    assert page.is_visible("#panel")                    # next to the code (lesson bar, UX-02)
    page.click("#tab-lectures")
    assert page.is_hidden("#panel") and page.is_hidden("#session-marker")  # finished: no marker
    page.click("#tab-home")
    assert page.is_visible("#panel")
    assert "checks passed" in page.inner_text("#panel-output")
    page.click("#panel-close")
    page.close()


@ui
def test_keyboard_leaves_the_terminal(browser, app_server):
    """UX-06 (WCAG 2.1.2 no keyboard trap): Tab leaves the terminal; Escape moves the focus to
    Close; a second Escape closes the panel."""
    page = _home(browser, app_server, width=1280, height=860)
    _act(page.locator("section.module[data-id=m01] tr").first, "Drill")
    page.wait_for_function(_PROMPT, timeout=60000)
    in_term = "Boolean(document.activeElement.closest('.xterm'))"
    page.wait_for_function(in_term, timeout=10000)
    page.keyboard.press("Tab")
    assert not page.evaluate(in_term)
    page.click(".xterm")
    page.keyboard.press("Shift+Tab")
    assert not page.evaluate(in_term)
    page.click(".xterm")
    page.keyboard.press("Escape")
    assert page.evaluate("document.activeElement.id") == "panel-close"
    assert page.is_visible("#panel")
    page.keyboard.press("Escape")
    page.wait_for_selector("#panel", state="hidden", timeout=5000)
    page.close()


@ui
def test_escape_on_a_running_exam_asks_first(browser, app_server):
    """UX-01 with UX-06: Escape cannot end an exam without the question."""
    page = _home(browser, app_server, width=1280, height=860)
    _act(page.locator("section.module[data-id=m01] .module-foot"), "Take the exam")
    page.wait_for_function(_PROMPT, timeout=60000)
    page.click(".xterm")
    page.keyboard.press("Escape")
    page.keyboard.press("Escape")
    assert page.is_visible("#confirm")
    page.keyboard.press("Escape")                        # keep the exam
    page.wait_for_selector("#confirm", state="hidden", timeout=5000)
    assert page.is_visible("#panel")
    page.click("#panel-close")
    page.click("#confirm-stop")
    page.wait_for_selector("#panel", state="hidden", timeout=5000)
    page.close()


# ---- display preferences and zoom (UX-07) -------------------------------------------

def test_prefs_defaults_and_damaged_file(tmp_path, monkeypatch):
    from adcs_academy.app import prefs
    monkeypatch.setattr(prefs, "repo_root", lambda: tmp_path)
    defaults = {"zoom": 1.0, "last": None, "lecture_positions": {}, "lectures_watched": [], "help_open": False,
                "panel_h": None, "tree_w": None, "help_w": None, "subtitles": False,
                "theme": "system", "lab_theme": "system", "lecture_speed": 1.0, "review_limit": 15, "update_check": True}
    assert prefs.load() == defaults
    prefs.path().parent.mkdir(parents=True)
    prefs.path().write_text("{not json", encoding="utf-8")
    assert prefs.load() == defaults
    prefs.path().write_text('{"zoom": 99, "other": 1, "last": {"kind": "shell"}}', encoding="utf-8")
    assert prefs.load() == defaults


def test_prefs_store_only_known_valid_values(tmp_path, monkeypatch):
    from adcs_academy.app import prefs
    monkeypatch.setattr(prefs, "repo_root", lambda: tmp_path)
    assert prefs.save({"zoom": 1.25})["zoom"] == 1.25
    assert prefs.load()["zoom"] == 1.25
    saved = prefs.save({"last": {"kind": "lesson", "id": "m01.L3", "file": "code"},
                        "lecture_positions": {"m02.L1": 61.7, "h01.L3": 5}, "lectures_watched": ["m01.L2", "m01.L1", "m01.L2"]})
    assert saved["last"] == {"kind": "lesson", "id": "m01.L3", "file": "code"}
    assert saved["lecture_positions"] == {"m02.L1": 61, "h01.L3": 5} and saved["lectures_watched"] == ["m01.L1", "m01.L2"]
    saved = prefs.save({"panel_h": 0.6123, "tree_w": 300.4, "help_w": None})
    assert (saved["panel_h"], saved["tree_w"], saved["help_w"]) == (0.612, 300.0, None)
    bads = ({"zoom": 0.1}, {"zoom": "2"}, {"zoom": True}, {"colour": "red"}, {}, [1], None,
            {"last": {"kind": "lecture", "id": "../etc"}}, {"last": {"kind": "lesson", "id": "m01.L1", "file": "x"}},
            {"lecture_positions": {"m01.L1": -1}}, {"lecture_positions": {"<b>": 1}},
            {"lectures_watched": ["m01.L1"] * 101}, {"lectures_watched": "m01.L1"},
            {"theme": "blue"}, {"theme": None}, {"lecture_speed": 3}, {"lecture_speed": True}, {"review_limit": 7},
            {"update_check": 1}, {"panel_h": 0.99}, {"panel_h": "50%"}, {"tree_w": 5000}, {"help_w": False})
    for bad in bads:
        with pytest.raises(prefs.BadPref):
            prefs.save(bad)
    assert json.loads(prefs.path().read_text(encoding="utf-8")) == saved


def test_prefs_route(app_server):
    opener, xsrf, _ = _session(app_server)
    url = f"{app_server['base']}/adcs-academy/api/prefs"
    assert json.loads(_post(opener, xsrf, url, {"zoom": 1.5}).read())["zoom"] == 1.5
    assert json.loads(opener.open(url, timeout=10).read())["zoom"] == 1.5
    with pytest.raises(urllib.error.HTTPError) as exc:
        _post(opener, xsrf, url, {"zoom": 7})
    assert exc.value.code == 400
    _post(opener, xsrf, url, {"zoom": 1})


# The desktop app's IPC, as Tauri puts it into the page: records each call.
_FAKE_TAURI = """window.__calls = [];
window.__TAURI_INTERNALS__ = { invoke: (cmd, args) => { window.__calls.push([cmd, args]); return Promise.resolve(); } };"""


@ui
def test_zoom_keys_in_the_desktop_app(browser, app_server):
    """UX-07: in the desktop app Ctrl+= / Ctrl+- / Ctrl+0 zoom the web view, also from the
    JupyterLab frame, and the level is there again at the next start."""
    page = browser.new_page(viewport={"width": 1280, "height": 860})
    page.add_init_script(_FAKE_TAURI)
    page.goto(f"{app_server['base']}/adcs-academy?token={app_server['token']}")
    page.wait_for_selector("section.module")
    zooms = "window.__calls.filter((c) => c[0] === 'plugin:webview|set_webview_zoom').map((c) => c[1].value)"
    page.keyboard.press("Control+Equal")
    page.keyboard.press("Control+Equal")
    assert page.evaluate(zooms) == [1.1, 1.25]
    assert page.inner_text("#zoom-status") == "Zoom 125 %"
    page.click("#tab-lab")
    lab = page.frame_locator("#lab")
    lab.locator("#jp-main-dock-panel").wait_for(timeout=60000)
    lab.locator("#jp-main-dock-panel").click()
    page.keyboard.press("Control+Minus")
    assert page.evaluate(zooms)[-1] == 1.1
    page.wait_for_function("fetch('adcs-academy/api/prefs').then((r) => r.json()).then((p) => p.zoom === 1.1)")
    page.close()
    again = browser.new_page(viewport={"width": 1280, "height": 860})
    again.add_init_script(_FAKE_TAURI)
    again.goto(f"{app_server['base']}/adcs-academy?token={app_server['token']}")
    again.wait_for_function(zooms + ".length > 0")
    assert again.evaluate(zooms) == [1.1]
    again.keyboard.press("Control+Digit0")
    assert again.evaluate(zooms)[-1] == 1
    again.wait_for_function("fetch('adcs-academy/api/prefs').then((r) => r.json()).then((p) => p.zoom === 1)")
    again.close()


@ui
def test_no_zoom_calls_in_a_browser(browser, app_server):
    """In a normal browser (`adcs-academy app`) the browser's own zoom stays: no keys are taken."""
    page = _home(browser, app_server, width=1280, height=860)
    page.keyboard.press("Control+Equal")
    assert page.is_hidden("#zoom-status")
    page.close()


# ---- never lose edits (UX-03, UX-04, UX-05) ---------------------------------------------

def _open_code_and_type(page, text):
    """Opens workspace/m01_attitude.py from the m01.L1 row and types at its end, unsaved."""
    _act(page.locator("section.module[data-id=m01] tr").first, "Code")
    editor = page.frame_locator("#lab").locator(".jp-FileEditor .cm-content").first
    editor.wait_for(timeout=60000)
    editor.click()
    page.keyboard.press("Control+End")
    page.keyboard.type(text)
    page.frame_locator("#lab").locator(".jp-mod-dirty").first.wait_for(timeout=10000)


@pytest.fixture
def stub_m01(app_server):
    path = app_server["course"] / "workspace" / "m01_attitude.py"
    original = path.read_bytes()
    yield path
    path.write_bytes(original)


@ui
def test_check_saves_the_open_files_first(browser, app_server, stub_m01):
    """UX-03: Check grades what the learner sees in the editor, not the last autosave."""
    page = _home(browser, app_server, width=1280, height=860)
    _open_code_and_type(page, "\n# SAVED-BEFORE-CHECK\n")
    page.click("#tab-home")
    _act(page.locator("section.module[data-id=m01] tr").first, "Check")
    page.wait_for_function("document.getElementById('panel-output').textContent.includes('checks passed')",
                           timeout=120000)
    assert "SAVED-BEFORE-CHECK" in stub_m01.read_text(encoding="utf-8")
    page.click("#panel-close")
    page.close()


@ui
def test_home_reload_keeps_an_open_more_list(browser, app_server):
    """Home loads again when the window gets the focus back: an open "More" list stays open
    and keeps the focus (before, it closed under the pointer)."""
    page = _home(browser, app_server, width=1280, height=860)
    row = page.locator("section.module[data-id=m01] tr").first
    row.locator("details.more > summary").first.click()
    with page.expect_response(lambda r: "/adcs-academy/api/overview" in r.url):
        page.evaluate("window.dispatchEvent(new Event('focus'))")
    page.wait_for_timeout(100)
    row = page.locator("section.module[data-id=m01] tr").first
    assert row.locator("details.more").first.evaluate("d => d.open")
    assert page.evaluate("document.activeElement.tagName") == "SUMMARY"
    page.close()


@ui
def test_links_open_files_in_the_running_jupyterlab(browser, app_server):
    """UX-04: a second link opens its file in the same JupyterLab: no reload, no lost edits."""
    page = _home(browser, app_server, width=1280, height=860)
    _act(page.locator("section.module[data-id=m01] tr").first, "Open lesson")
    lab = page.frame_locator("#lab")
    lab.locator(".jp-NotebookPanel:not(.lm-mod-hidden)").first.wait_for(timeout=60000)
    page.wait_for_function("Boolean(document.getElementById('lab').contentWindow.jupyterapp)", timeout=30000)
    page.evaluate("document.getElementById('lab').contentWindow.__sameLab = true")
    page.click("#tab-home")
    _act(page.locator("section.module[data-id=m01] tr").first, "Code")
    lab.locator(".jp-FileEditor:not(.lm-mod-hidden)").first.wait_for(timeout=30000)
    assert page.evaluate("document.getElementById('lab').contentWindow.__sameLab === true")
    page.close()


@ui
def test_window_close_saves_and_asks_about_a_running_exam(browser, app_server, stub_m01):
    """UX-05 and UX-01: before the desktop window closes (main.rs calls academyBeforeClose and
    reads the title), open files are saved, and a running exam asks first."""
    page = _home(browser, app_server, width=1280, height=860)
    _open_code_and_type(page, "\n# SAVED-ON-CLOSE\n")
    page.click("#tab-home")
    _act(page.locator("section.module[data-id=m01] .module-foot"), "Take the exam")
    page.wait_for_function(_PROMPT, timeout=60000)
    page.evaluate("() => { window.academyBeforeClose(); }")   # main.rs does not wait for it either
    page.wait_for_selector("#confirm", state="visible", timeout=5000)
    assert page.title() == "adcs-academy-close:1:asking"
    page.click("#confirm-keep")
    page.wait_for_function("document.title === 'adcs-academy-close:1:stay'", timeout=5000)
    assert "SAVED-ON-CLOSE" not in stub_m01.read_text(encoding="utf-8")   # the learner stays
    page.evaluate("() => { window.academyBeforeClose(); }")   # main.rs does not wait for it either
    page.click("#confirm-stop")
    page.wait_for_function("document.title === 'adcs-academy-close:2:close'", timeout=10000)
    assert "SAVED-ON-CLOSE" in stub_m01.read_text(encoding="utf-8")
    page.close()


# ---- lesson bar in the JupyterLab tab (UX-02, UX-09) ------------------------------------

@ui
def test_lesson_bar_checks_next_to_the_code(browser, app_server):
    """UX-02: the JupyterLab tab names the lesson of the open file and runs its check there;
    the report shows under JupyterLab, not on top of it."""
    page = _home(browser, app_server, width=1280, height=860)
    _act(page.locator("section.module[data-id=m01] tr").nth(1), "Code")
    assert page.is_visible("#lessonbar")
    assert page.input_value("#lessonbar-lesson") == "m01.L2"
    assert "Check" in page.inner_text("#lessonbar-progress")
    page.click("#lessonbar-check")
    page.wait_for_function("document.getElementById('panel-output').textContent.includes('m01.L2')"
                           " && document.getElementById('panel-output').textContent.includes('checks passed')",
                           timeout=120000)
    assert page.get_attribute("#tab-lab", "aria-current") == "page"      # still next to the code
    frame_bottom, panel_top = page.evaluate("[document.getElementById('lab').getBoundingClientRect().bottom,"
                                            " document.getElementById('panel').getBoundingClientRect().top]")
    assert frame_bottom <= panel_top + 0.5
    # JupyterLab brings another lesson's notebook to the front: the bar follows.
    page.wait_for_function("Boolean(document.getElementById('lab').contentWindow.jupyterapp)", timeout=60000)
    # The code file first: when it opens late, it takes the front from the notebook again.
    page.wait_for_function("document.getElementById('lab').contentWindow.jupyterapp.shell.currentWidget"
                           "?.title.label === 'm01_attitude.py'", timeout=60000)
    page.evaluate("""() => { document.getElementById('lab').contentWindow.jupyterapp.commands
        .execute('docmanager:open', {path: 'notebooks/m02/L1_inertia.ipynb'}); }""")
    page.wait_for_function("document.getElementById('lessonbar-lesson').value === 'm02.L1'", timeout=30000)
    page.click("#panel-close")
    page.wait_for_selector("#panel", state="hidden", timeout=5000)
    assert page.evaluate("document.getElementById('lab').getBoundingClientRect().bottom") >= 860 - 0.5
    assert page.is_hidden("#lessonbar") is False
    page.click("#tab-home")
    assert page.is_hidden("#lessonbar")
    page.close()


@ui
def test_an_exam_never_shows_next_to_the_code(browser, app_server):
    """The exam allows no lessons and no code: on the JupyterLab tab its panel is hidden and
    only the top-bar marker shows."""
    page = _home(browser, app_server, width=1280, height=860)
    _act(page.locator("section.module[data-id=m01] .module-foot"), "Take the exam")
    page.wait_for_function(_PROMPT, timeout=60000)
    page.click("#tab-lab")
    assert page.is_hidden("#panel") and page.is_visible("#session-marker")
    page.click("#session-marker")
    page.click("#panel-close")
    page.click("#confirm-stop")
    page.wait_for_selector("#panel", state="hidden", timeout=5000)
    page.close()


# ---- fewer controls at once (UX-08) ---------------------------------------------------

@ui
def test_each_lesson_shows_one_next_step(browser, app_server):
    """UX-08: a lesson row shows one action (its next step) and a "More" list with the rest;
    the list opens from the keyboard and Escape closes it without closing anything else."""
    page = _home(browser, app_server, width=1280, height=860)
    for mid in _each_module(page):
        rows = page.locator("section.module tr")
        for i in range(rows.count()):
            visible = rows.nth(i).locator("td.actions > a, td.actions > button, td.actions > details > summary")
            assert visible.count() == 2, rows.nth(i).inner_text()[:40]
        shown = page.evaluate("""() => [...document.querySelectorAll('#modules button, #modules a, #modules summary')]
            .filter((e) => e.checkVisibility({ contentVisibilityAuto: true, visibilityProperty: true })).length""")
        assert shown <= rows.count() * 2 + 3, mid      # rows x 2, the foot: exam, brief, More
    page.click("#tree .tree-mod[data-id=m01]")
    rows = page.locator("section.module tr")
    first = rows.first
    shown_action = first.locator("td.actions > a, td.actions > button").inner_text()
    first.locator("summary").focus()
    page.keyboard.press("Enter")
    items = first.locator(".more-items > *")
    in_list = [items.nth(i).inner_text() for i in range(items.count())]
    assert sorted([shown_action, *in_list]) == ["Check", "Code", "Derive", "Drill", "Open lesson",
                                                "Watch the lecture"]
    page.keyboard.press("Escape")
    assert not first.locator("details.more").evaluate("d => d.open")
    assert page.evaluate("document.activeElement.textContent.trim()").startswith("More")
    page.close()


# ---- Continue and course position (UX-09) ------------------------------------------------

@ui
def test_continue_opens_the_last_place(browser, app_server):
    """UX-09: Home shows the course total and, after a lesson was opened, a Continue button
    that opens it again; the place is kept in the course folder (also after a new start)."""
    page = _home(browser, app_server, width=1280, height=860)
    assert "/42 lessons learned" in page.inner_text("#course-total")
    _act(page.locator("section.module[data-id=m01] tr").nth(2), "Code")
    page.frame_locator("#lab").locator(".jp-FileEditor").first.wait_for(timeout=60000)
    page.wait_for_function("""fetch('adcs-academy/api/prefs').then((r) => r.json())
        .then((p) => p.last && p.last.id === 'm01.L3' && p.last.file === 'code')""", timeout=10000)
    page.close()
    again = _home(browser, app_server, width=1280, height=860)
    again.wait_for_selector("#continue:not([hidden])", timeout=10000)
    assert "Continue the code" in again.inner_text("#continue") and "m01.L3" in again.inner_text("#continue")
    again.click("#continue button")
    assert again.get_attribute("#tab-lab", "aria-current") == "page"
    assert again.input_value("#lessonbar-lesson") == "m01.L3"
    again.close()


@ui
def test_lessons_and_lectures_link_to_each_other(browser, app_server):
    """UX-09: a lesson's More list opens its lecture; the lecture list marks watched lectures."""
    opener, xsrf, _ = _session(app_server)
    _post(opener, xsrf, f"{app_server['base']}/adcs-academy/api/prefs", {"lectures_watched": ["m01.L2"]})
    page = _home(browser, app_server, width=1280, height=860)
    page.route("**/adcs-academy/api/lectures/m01.L1", lambda r: r.fulfill(status=502, body="{}"))  # offline here
    _act(page.locator("section.module[data-id=m01] tr").first, "Watch the lecture")
    assert page.get_attribute("#tab-lectures", "aria-current") == "page"
    page.wait_for_function("document.getElementById('lecture-title').textContent.startsWith('m01.L1')")
    page.wait_for_selector("#tree .tree-lesson[data-id='m01.L2'] .mark")
    assert "watched" in page.inner_text("#tree .tree-lesson[data-id='m01.L2']")
    # the mark is below the title and takes no room from it
    assert page.evaluate("""() => { const n = document.querySelector("#tree .tree-lesson[data-id='m01.L2'] .tree-name");
        const m = n.querySelector(".mark").getBoundingClientRect(), t = document.createRange(); t.selectNode(n.firstChild);
        return m.top >= t.getBoundingClientRect().bottom - 2 && n.getBoundingClientRect().width > 100; }""")
    assert "watched" not in page.inner_text("#tree .tree-lesson[data-id='m01.L3']")
    assert page.get_attribute("#tree .tree-lesson[data-id='m01.L1']", "aria-current") == "location"
    _post(opener, xsrf, f"{app_server['base']}/adcs-academy/api/prefs", {"lectures_watched": [], "last": None})
    page.close()


@ui
def test_the_hardware_videos_have_their_own_group(browser, app_server):
    """The nine drone videos belong to no lesson: a group in the Lectures tab, and a link in the module's More list."""
    opener, xsrf, _ = _session(app_server)
    _post(opener, xsrf, f"{app_server['base']}/adcs-academy/api/prefs", {"lectures_watched": ["h01.L1"], "last": None})
    page = _home(browser, app_server, width=1280, height=860)
    page.route("**/adcs-academy/api/lectures/h01.*", lambda r: r.fulfill(status=502, body="{}"))  # offline here
    assert not page.locator("#tree [data-id=h01]").count()                  # Home shows modules only
    page.click("#tab-lectures")
    page.wait_for_selector("#tree .tree-mod[data-id=h01]")
    groups = page.locator("#tree .tree-mod").evaluate_all("x => x.map((e) => e.dataset.id)")
    assert (groups[0], groups[1], groups[-1]) == ("m00", "m01", "h01")      # the introduction comes first
    page.click("#tree .tree-mod[data-id=h01]")
    assert "1/9 watched" in page.inner_text("#tree .tree-mod[data-id=h01]")
    page.click("#tree .tree-lesson[data-id='h01.L3']")
    page.wait_for_function("document.getElementById('lecture-title').textContent.startsWith('h01.L3')")
    page.wait_for_selector("#tree .tree-lesson[data-id='h01.L3'][aria-current=location]")
    page.click("#tab-home")
    assert "h01.L3" in page.inner_text("#continue")
    _post(opener, xsrf, f"{app_server['base']}/adcs-academy/api/prefs", {"lectures_watched": [], "last": None})
    page.close()


# ---- help (UX-10) ----------------------------------------------------------------------

@ui
@pytest.mark.parametrize("tab", ["home", "lab", "lectures"])
def test_help_is_in_the_same_place_on_every_tab(browser, app_server, tab):
    """UX-10, WCAG 3.2.6: the Help button is at the same place on every tab; F1 and the
    button open a panel on the right that starts with the current tab's part; Escape closes it."""
    opener, xsrf, _ = _session(app_server)    # the last test's "closed" may not have reached the server
    _post(opener, xsrf, f"{app_server['base']}/adcs-academy/api/prefs", {"help_open": False})
    page = _home(browser, app_server, width=1280, height=860)
    page.click("#tab-" + tab)
    box = page.locator("#help-toggle").bounding_box()
    assert box["x"] + box["width"] > 1280 - 40 and box["y"] < 50          # right end of the top bar
    page.click("#help-toggle")
    assert page.is_visible("#help")
    assert page.get_attribute("#help-toggle", "aria-expanded") == "true"
    assert page.locator("#help section").first.get_attribute("data-tab") == tab
    assert page.evaluate("document.activeElement.id") == "help-close"
    page.keyboard.press("Escape")
    assert page.is_hidden("#help")
    assert page.evaluate("document.activeElement.id") == "help-toggle"
    page.keyboard.press("F1")
    assert page.is_visible("#help")
    page.keyboard.press("F1")
    assert page.is_hidden("#help")
    page.close()


@ui
def test_help_does_not_cover_the_work(browser, app_server):
    """The open help panel takes room on the right: JupyterLab and the lesson bar end before it."""
    page = _home(browser, app_server, width=1280, height=860)
    page.click("#tab-lab")
    page.keyboard.press("F1")
    right = page.evaluate("[document.getElementById('lab').getBoundingClientRect().right,"
                          " document.getElementById('lessonbar').getBoundingClientRect().right,"
                          " document.getElementById('help').getBoundingClientRect().left]")
    assert right[0] <= right[2] + 0.5 and right[1] <= right[2] + 0.5
    page.keyboard.press("F1")
    page.close()


@ui
@pytest.mark.parametrize("width", [1280, 1050])
def test_tree_and_help_leave_room_for_the_lessons(browser, app_server, width):
    """With the course tree on the left and the help on the right, every lesson button stays
    between them (the lesson rows wrap by the room of the content, not of the window)."""
    page = _home(browser, app_server, width=width, height=860)
    page.click("#help-toggle")
    out = page.evaluate("""() => { const help = document.getElementById('help').getBoundingClientRect().left;
        const tree = document.getElementById('tree').getBoundingClientRect().right;
        return [...document.querySelectorAll('#modules button, #modules a, #modules summary, #modules .chip')]
          .filter((e) => e.checkVisibility({ contentVisibilityAuto: true, visibilityProperty: true }))
          .map((e) => [e.textContent.trim().slice(0, 20), e.getBoundingClientRect()])
          .filter(([, r]) => r.right > help + 0.5 || r.left < tree - 0.5).map(([t]) => t); }""")
    assert not out, out[:5]
    page.click("#help-close")
    page.close()


# ---- course tree on the left (layout rule) ----------------------------------------------

@ui
def test_course_tree_on_the_left_of_every_tab(browser, app_server):
    """Layout rule "navigation left, content centre": the course tree (module > lesson, with
    status) is left of the content on Home and Lectures; Home shows the module chosen there.
    In JupyterLab it opens from the lesson bar, Escape closes it, a lesson opens its notebook."""
    page = _home(browser, app_server, width=1280, height=860)
    tree = page.locator("#tree")
    assert tree.is_visible() and page.locator("#tree .tree-mod").count() == 10
    assert "/42 lessons learned" in page.inner_text("#tree .course-total")
    left = lambda sel: page.evaluate(f"document.querySelector('{sel}').getBoundingClientRect().left")
    right_of_tree = page.evaluate("document.getElementById('tree').getBoundingClientRect().right")
    assert left("main") >= right_of_tree - 0.5
    page.click("#tree .tree-mod[data-id=m03]")
    assert page.locator("section.module").count() == 1
    assert page.get_attribute("section.module", "data-id") == "m03"
    assert page.get_attribute("#tree .tree-mod[data-id=m03]", "aria-expanded") == "true"
    page.click("#tree .tree-lesson[data-id='m03.L2']")
    assert page.evaluate("document.activeElement.closest('tr').dataset.id") == "m03.L2"

    page.click("#tab-lectures")
    assert tree.is_visible() and left(".lectures") >= right_of_tree - 0.5

    page.click("#tab-lab")
    assert tree.is_hidden()
    page.frame_locator("#lab").locator("#jp-main-dock-panel").wait_for(timeout=60000)
    page.click("#tree-toggle")
    assert tree.is_visible() and page.get_attribute("#tree-toggle", "aria-expanded") == "true"
    page.keyboard.press("Escape")
    assert tree.is_hidden() and page.evaluate("document.activeElement.id") == "tree-toggle"
    page.click("#tree-toggle")
    page.click("#tree .tree-mod[data-id=m02]")          # opens a second module, the list stays
    assert page.get_attribute("#tree .tree-mod[data-id=m02]", "aria-expanded") == "true"
    if page.get_attribute("#tree .tree-mod[data-id=m01]", "aria-expanded") != "true":    # no last place yet
        page.click("#tree .tree-mod[data-id=m01]")
    page.click("#tree .tree-lesson[data-id='m01.L2']")
    assert tree.is_hidden()
    assert page.input_value("#lessonbar-lesson") == "m01.L2"
    page.wait_for_function("""() => { const w = document.getElementById('lab').contentWindow.jupyterapp
        .shell.currentWidget; return w && w.context && w.context.path.endsWith('L2_euler_angles.ipynb'); }""",
                           timeout=60000)
    page.close()


# ---- waits: busy sign, elapsed time, Cancel (UX-12) ------------------------------------

@ui
def test_a_long_check_shows_busy_time_and_cancel(browser, app_server):
    """UX-12, timing rule: a check shows a busy sign after 1 s, the elapsed time and Cancel
    after 10 s; Cancel asks the server to stop the grader and says so in plain words."""
    page = browser.new_page(viewport={"width": 1280, "height": 860})
    page.clock.install()
    page.goto(f"{app_server['base']}/adcs-academy?token={app_server['token']}")
    page.wait_for_selector("section.module")
    page.click("#tree .tree-mod[data-id=m01]")
    held, cancels = [], []
    page.route("**/adcs-academy/api/check", lambda route: held.append(route))
    page.route("**/adcs-academy/api/cancel", lambda route: (cancels.append(route.request.post_data_json),
                                                      route.fulfill(json={"cancelled": True})))
    _act(page.locator("section.module[data-id=m01] tr").first, "Check")
    page.wait_for_function("document.getElementById('panel-output').textContent.startsWith('Running')")
    assert page.is_hidden("#panel-busy")                        # no sign for short waits
    page.clock.run_for(1100)
    assert page.is_visible("#panel-busy") and page.is_hidden("#panel-cancel")
    page.clock.run_for(10000)
    assert page.is_visible("#panel-cancel")
    assert page.inner_text("#panel-busy-text").endswith("11 s")
    page.click("#panel-cancel")
    page.wait_for_function("document.getElementById('panel-cancel').disabled")
    assert cancels == [{"job": "check"}]
    held[0].fulfill(json={"ok": False, "code": -15, "cancelled": True, "output": ""})
    page.wait_for_function("document.getElementById('panel-output').textContent.includes('cancelled')")
    assert "Click Check to run it again" in page.inner_text("#panel-output")
    assert page.is_hidden("#panel-busy") and page.is_hidden("#panel-cancel")
    page.close()


@ui
def test_jupyterlab_shows_a_busy_sign_while_it_starts(browser, app_server):
    """UX-12: the JupyterLab frame is empty for 1-6 s at its start: a busy sign covers it."""
    page = _home(browser, app_server, width=1280, height=860)
    page.click("#tab-lab")
    assert page.is_visible("#lab-loading")
    page.wait_for_selector("#lab-loading", state="hidden", timeout=60000)
    page.frame_locator("#lab").locator("#jp-main-dock-panel").wait_for(timeout=5000)
    page.click("#tab-home")
    assert page.is_hidden("#lab-loading")
    page.close()


# ---- resizable panels (UX-13) -----------------------------------------------------------

def _prefs(page):
    return page.evaluate("fetch('adcs-academy/api/prefs').then((r) => r.json())")


@ui
def test_panels_are_resizable_and_keep_their_size(browser, app_server):
    """UX-13, rule "window and panels are resizable": the output panel, the course tree and
    the help panel change size by drag, by click (no drag needed) and by arrow keys; the sizes
    are there again at the next start."""
    page = _home(browser, app_server, width=1280, height=800)
    page.route("**/adcs-academy/api/check", lambda route: None)           # the check never ends here
    _act(page.locator("section.module[data-id=m01] tr").first, "Check")
    page.wait_for_selector("#panel:not([hidden])")
    height = lambda: page.evaluate("document.getElementById('panel').offsetHeight")
    assert abs(height() - 0.45 * 800) < 2
    sep = page.locator("#panel-resize").bounding_box()
    page.mouse.move(sep["x"] + 300, sep["y"] + 4)
    page.mouse.down()
    page.mouse.move(sep["x"] + 300, 200, steps=5)
    page.mouse.up()
    assert abs(height() - 600) < 2                                  # dragged to y = 200
    page.focus("#panel-resize")
    page.keyboard.press("ArrowDown")
    assert abs(height() - 0.70 * 800) < 2
    assert page.get_attribute("#panel-resize", "aria-valuenow") == "70"
    page.click("#panel-resize")               # a click steps through 30, 45, 70 %: from 70 to 30
    assert abs(height() - 0.30 * 800) < 2
    page.click("#panel-resize")
    assert abs(height() - 0.45 * 800) < 2

    tree = lambda: page.evaluate("document.getElementById('tree').offsetWidth")
    before = tree()
    page.focus("#tree-resize")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowRight")
    assert tree() == before + 32
    page.keyboard.press("F1")
    help_w = lambda: page.evaluate("document.getElementById('help').offsetWidth")
    wide = help_w()
    page.focus("#help-resize")
    page.keyboard.press("ArrowLeft")
    assert help_w() == wide + 16
    page.wait_for_function("""fetch('adcs-academy/api/prefs').then((r) => r.json())
        .then((p) => p.tree_w && p.help_w && p.panel_h)""")
    saved = _prefs(page)
    page.close()

    again = _home(browser, app_server, width=1280, height=800)
    again.wait_for_function(f"document.getElementById('tree').offsetWidth === {before + 32}")
    assert again.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--panel-h').trim()") \
        == f"{saved['panel_h'] * 100:g}vh"
    opener, xsrf, _ = _session(app_server)
    _post(opener, xsrf, f"{app_server['base']}/adcs-academy/api/prefs",
          {"panel_h": None, "tree_w": None, "help_w": None, "help_open": False})
    again.close()


# ---- error messages with cause and next step (UX-14) ------------------------------------

@pytest.fixture
def damaged_state(app_server):
    """progress/state.json of the app server's course is damaged for one test."""
    path = app_server["course"] / "progress" / "state.json"
    old = path.read_bytes() if path.exists() else None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{not json", encoding="utf-8")
    yield path
    if old is None:
        path.unlink()
    else:
        path.write_bytes(old)


def test_a_damaged_progress_file_gives_its_cause_and_next_step(app_server, damaged_state):
    """UX-14: the overview route sends the progress file's own message (cause and repair),
    not "Unhandled error"."""
    opener, _, _ = _session(app_server)
    with pytest.raises(urllib.error.HTTPError) as exc:
        opener.open(f"{app_server['base']}/adcs-academy/api/overview", timeout=30)
    assert exc.value.code == 409
    message = json.loads(exc.value.read())["message"]
    assert "is damaged" in message and "state.json.bak" in message


@ui
def test_home_explains_a_damaged_progress_file(browser, app_server, damaged_state):
    page = browser.new_page(viewport={"width": 1280, "height": 860})
    page.goto(f"{app_server['base']}/adcs-academy?token={app_server['token']}")
    box = page.locator("#due .problem")
    box.wait_for()
    text = box.inner_text()
    assert "Your progress cannot be shown." in text and "state.json.bak" in text
    assert "Unhandled" not in text and box.get_attribute("role") == "alert"
    assert box.locator("button", has_text="Try again").is_visible()
    page.close()


@ui
def test_errors_say_what_to_do(browser, app_server):
    """UX-14: a server that does not answer, or a lecture without a connection, gives the
    cause and the next step in plain words, not an HTTP status."""
    page = _home(browser, app_server, width=1280, height=860)
    page.route("**/adcs-academy/api/check", lambda route: route.abort())
    _act(page.locator("section.module[data-id=m01] tr").first, "Check")
    page.wait_for_function("document.getElementById('panel-output').textContent.includes('did not run')")
    out = page.inner_text("#panel-output")
    assert "does not answer" in out and "Close the app and open it again" in out
    page.route("**/adcs-academy/api/lectures/m01.L2", lambda r: r.fulfill(
        status=502, json={"message": "cannot reach the lecture files: timed out"}))
    page.click("#panel-close")
    page.click("#tab-lectures")
    page.click("#tree .tree-lesson[data-id='m01.L2']")
    err = page.locator("#video-error .problem")
    err.wait_for()
    assert "no connection to GitHub" in err.inner_text() and "offline" in err.inner_text()
    page.close()


_FAKE_START_EVENTS = """window.__TAURI__ = { event: {
  listen: (name, fn) => { window.__show = fn; }, emit: () => {} } };"""


@ui
def test_start_page_shows_the_end_of_the_log(browser):
    """UX-14: when the course server stops, the start page shows the last lines of its log
    (the cause), not the first ones."""
    page = browser.new_page(viewport={"width": 800, "height": 600})
    page.add_init_script(_FAKE_START_EVENTS)
    page.goto((ROOT / "desktop" / "ui" / "index.html").as_uri())
    log = "\n".join(f"line {i}" for i in range(200)) + "\nOSError: the cause"
    page.evaluate("(log) => window.__show({ payload: { text: 'The course server stopped (1).', error: true, log } })", log)
    at_end = page.evaluate("""() => { const p = document.getElementById('log');
        return p.scrollHeight > p.clientHeight && p.scrollTop + p.clientHeight >= p.scrollHeight - 2; }""")
    assert at_end
    assert "Close the app" in page.inner_text("#hint")
    page.close()


# ---- DID-17: learned apart from due ----------------------------------------------------

@ui
def test_practised_lesson_due_for_review_shows_drill(browser, app_server):
    """A practised lesson whose concepts are due shows the practised mark, a "Review due" chip
    and Drill as its one next-step button; the course total counts learned lessons only."""
    page = browser.new_page(viewport={"width": 1280, "height": 860})

    def practised(route):
        data = route.fetch().json()
        row = data["modules"][0]["lessons"][0]
        row.update(mark="practised", done=True, started=True, grader_done=True, due=2,
                   grader={"passed": 3, "total": 3}, notebook_exists=True,
                   derivations={"done": 1, "total": 1, "next": None},
                   drilled={"done": 3, "total": 3}, learned={"done": 1, "total": 3})
        route.fulfill(json=data)

    page.route("**/adcs-academy/api/overview", practised)
    page.goto(f"{app_server['base']}/adcs-academy?token={app_server['token']}")
    page.wait_for_selector("section.module")
    page.click("#tree .tree-mod[data-id=m01]")
    row = page.locator("section.module[data-id=m01] tr").first
    assert row.locator("td.title .status").get_attribute("aria-label") == "practised"
    assert "Review due" in row.locator(".chip").all_inner_texts()
    assert row.locator("td.actions > button.primary").inner_text().startswith("Drill")
    assert page.inner_text("#course-total").startswith("0/42 lessons learned")
    page.close()


# ---- one set of terms (UX-11) -------------------------------------------------------------

@ui
def test_next_steps_use_the_words_of_the_buttons(browser, app_server):
    """UX-11: Next names actions with the button words (Check, Drill, ...) and lessons by their
    id, not by command lines or paths; the command and the path are in the tooltip. The lesson
    chips use the same words as the buttons."""
    page = _home(browser, app_server, width=1280, height=860)
    steps = page.locator("#next-steps")
    text = steps.inner_text()
    assert "adcs-academy " not in text and "notebooks/" not in text and "workspace/" not in text
    assert "grader at" not in text
    cmd = steps.locator("button.cmd").first
    assert cmd.inner_text().split()[0] in ("Check", "Drill", "Derive", "Review", "Take", "Interview", "Entry")
    assert cmd.get_attribute("title").startswith("Terminal: adcs-academy ")
    link = steps.locator("a").first
    assert "/" in link.get_attribute("title") and "/" not in link.inner_text()
    chips = page.locator("section.module tr").first.locator(".chip").all_inner_texts()
    assert [c.split()[0] for c in chips[:3]] == ["Check", "Derive", "Drill"]
    assert chips[3].split()[0] in ("Learned", "Review")     # the status after a delay (DID-17)
    page.close()


# ---- screen reader and focus (UX-15, UX-19) ------------------------------------------------

@ui
def test_screen_reader_names_and_structure(browser, app_server):
    """UX-15: the view buttons mark the current view (aria-current) and the window title names
    it; each view has one h1; every lesson action names its lesson; status marks have words;
    the end of a check is announced. UX-19: a 2 px focus ring."""
    page = _home(browser, app_server, width=1280, height=860)
    assert page.get_attribute("#tab-home", "aria-current") == "page"
    assert page.title() == "Home – ADCS Academy"
    visible_h1 = "[...document.querySelectorAll('h1')].filter((h) => !h.closest('[hidden]')).length"
    assert page.evaluate(visible_h1) == 1
    names = page.evaluate("""() => [...document.querySelectorAll('#modules tr button, #modules tr a')]
        .map((b) => b.getAttribute('aria-label') || b.textContent.trim())""")
    assert names and all(re.search(r"m\d\d\.L\d", n) for n in names), names[:5]
    marks = page.locator("#modules [role=img]").evaluate_all("ms => ms.map((m) => m.getAttribute('aria-label'))")
    assert marks and set(marks) <= {"learned", "practised", "started", "not started"}
    page.route("**/adcs-academy/api/check", lambda r: r.fulfill(json={
        "ok": False, "code": 1, "cancelled": False, "output": "m01.L1: 3/10 checks passed\n"}))
    _act(page.locator("section.module[data-id=m01] tr").first, "Check")
    page.wait_for_function("document.getElementById('announce').textContent.includes('3/10 checks passed')")
    assert page.get_attribute("#announce", "role") == "status"
    page.click("#panel-close")
    page.click("#tab-lectures")
    assert page.title() == "Lectures – ADCS Academy" and page.get_attribute("#tab-home", "aria-current") is None
    assert page.evaluate(visible_h1) == 1
    page.focus("#tab-home")
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Tab")
    ring = page.evaluate("[getComputedStyle(document.activeElement).outlineStyle,"
                         " getComputedStyle(document.activeElement).outlineWidth]")
    assert ring == ["solid", "2px"]
    page.close()


# ---- design tokens and timing in one place (UX-18) ----------------------------------------

STATIC_DIR = ROOT / "adcs_academy" / "app" / "static"


def test_design_tokens_are_in_one_place():
    """UX-18: colours and fonts are only in tokens.css; the desktop start page uses the same
    file (a copy, because it loads before the course server runs)."""
    tokens = (STATIC_DIR / "tokens.css").read_text(encoding="utf-8")
    assert (ROOT / "desktop" / "ui" / "tokens.css").read_text(encoding="utf-8") == tokens, \
        "copy adcs_academy/app/static/tokens.css to desktop/ui/tokens.css"
    assert (ROOT / "desktop" / "ui" / "theme.js").read_bytes() == (STATIC_DIR / "theme.js").read_bytes(), \
        "copy adcs_academy/app/static/theme.js to desktop/ui/theme.js"
    colour = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(")
    for css in (STATIC_DIR / "style.css", ROOT / "desktop" / "ui" / "start.css"):
        text = css.read_text(encoding="utf-8")
        assert not colour.findall(text), f"{css.name}: colours belong in tokens.css"
        assert "font-family: system-ui" not in text and "monospace" not in text
    for page in (STATIC_DIR / "index.html", ROOT / "desktop" / "ui" / "index.html"):
        html = page.read_text(encoding="utf-8")
        assert html.index("tokens.css") < html.index("style.css" if "static" in str(page) else "start.css")


def test_timing_limits_are_in_one_table():
    """UX-18: every wait of the page comes from the TIMING table of app.js."""
    js = (STATIC_DIR / "app.js").read_text(encoding="utf-8")
    assert "const TIMING = {" in js
    literal = re.findall(r"set(?:Timeout|Interval)\([^;]*?,\s*\d+\s*\)", js)
    assert not literal, literal


# ---- look (polish 2026-12-18) -----------------------------------------------------------------

def _theme_colours(css):
    """The colour tokens of the light theme and of the dark theme, as {name: '#rrggbb'}."""
    light_part, dark_part = css.split(':root[data-theme="dark"]', 1)
    def pick(text):
        out = {}
        for name, value in re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{3,6})\b", text):
            if len(value) == 4:
                value = "#" + "".join(c * 2 for c in value[1:])
            out[name] = value.lower()
        return out
    light = pick(light_part)
    return light, {**light, **pick(dark_part)}


def _contrast(a, b):
    def lum(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_token_colours_are_readable_in_both_themes():
    """WCAG 2.2 AA: every text colour of tokens.css on every background that carries it
    is at least 4.5:1, in the light and the dark theme."""
    pairs = [("fg", "bg"), ("fg", "card"), ("muted", "bg"), ("muted", "card"), ("muted", "sunken"),
             ("muted", "neutral-soft"), ("muted", "accent-soft"), ("accent", "card"), ("accent", "bg"),
             ("accent", "accent-soft"), ("on-accent", "accent"), ("on-accent", "accent-hover"),
             ("ok", "ok-soft"), ("warn", "warn-soft"), ("bad", "bad-soft"), ("bad", "card"),
             ("fg", "bad-soft"), ("fg", "hover"), ("term-fg", "term-bg")]
    for theme in _theme_colours((STATIC_DIR / "tokens.css").read_text(encoding="utf-8")):
        low = [(f, b, round(_contrast(theme[f], theme[b]), 2)) for f, b in pairs
               if _contrast(theme[f], theme[b]) < 4.5]
        assert not low, low


def test_status_marks_are_drawn_icons():
    """Status marks are drawn icons with words (learned, practised, started, not started), not emoji, on
    the page and in its help; buttons with data-icon get a line icon from app.js."""
    js = (STATIC_DIR / "app.js").read_text(encoding="utf-8")
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    for emoji in ("✅", "🟨", "⬜"):
        assert emoji not in js and emoji not in html
    for kind in ("learned", "practised", "started", "new"):
        assert f'data-status="{kind}"' in html
        assert re.search(rf"\b{kind}: \[\[", js), kind          # a drawn shape for each mark
    icons = set(re.findall(r'data-icon="(\w+)"', html))
    assert icons and all(re.search(rf"\b{name}: \[\[", js) for name in icons), icons
    assert (STATIC_DIR / "icon.svg").read_bytes() == (ROOT / "desktop" / "icon.svg").read_bytes()


def test_jupyterlab_follows_the_system_theme():
    """The JupyterLab tab is dark when the system is dark, as the rest of the window."""
    themes = json.loads((STATIC_DIR.parent / "lab_settings" / "overrides.json").read_text(encoding="utf-8"))
    assert themes["@jupyterlab/apputils-extension:themes"]["adaptive-theme"] is True


@ui
@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_layout_status_icons_and_meters(browser, app_server, scheme):
    """Each lesson row and tree lesson shows a drawn status mark with its word; each module
    has one meter segment per lesson; the terminal takes its colours from tokens.css."""
    page = _home(browser, app_server, width=1280, height=860, scheme=scheme)
    marks = page.eval_on_selector_all("section.module td.title .status",
                                      "ns => ns.map((n) => [n.getAttribute('aria-label'), !!n.querySelector('svg')])")
    assert marks and all(word in ("learned", "practised", "started", "not started") and svg
                         for word, svg in marks)
    rows = page.locator("section.module[data-id=m01] tr").count()
    assert page.locator("section.module[data-id=m01] .module-head .meter > span").count() == rows
    assert page.locator("#tab-home svg.icon").count() == 1
    assert page.locator(".help [data-status]").count() == 0      # replaced by drawn marks
    page.close()


# ---- small items (UX-16, UX-17, UX-20, UX-21, UX-23) -------------------------------------

@ui
def test_shortcuts_switch_views_and_check(browser, app_server):
    """UX-20: Alt+1/2/3 open Home, JupyterLab, Lectures (also from the JupyterLab frame);
    Ctrl+Shift+Enter checks the current lesson. UX-21: no extension manager or debugger."""
    page = _home(browser, app_server, width=1280, height=860)
    page.keyboard.press("Alt+3")
    assert page.get_attribute("#tab-lectures", "aria-current") == "page"
    page.keyboard.press("Alt+2")
    assert page.get_attribute("#tab-lab", "aria-current") == "page"
    lab = page.frame_locator("#lab")
    lab.locator("#jp-main-dock-panel").wait_for(timeout=60000)
    assert lab.locator("[data-id='extensionmanager.main-view'], [data-id='jp-debugger-sidebar']").count() == 0
    page.select_option("#lessonbar-lesson", "m01.L2")
    page.route("**/adcs-academy/api/check", lambda r: r.fulfill(json={
        "ok": True, "code": 0, "cancelled": False, "output": "m01.L2: 6/6 checks passed\n"}))
    lab.locator("#jp-main-dock-panel").click()
    page.keyboard.press("Control+Shift+Enter")
    page.wait_for_function("document.getElementById('panel-output').textContent.includes('6/6 checks passed')")
    assert page.inner_text("#panel-title") == "adcs-academy check m01.L2"
    page.click("#panel-close")
    lab.locator("#jp-main-dock-panel").click()
    page.keyboard.press("Alt+1")
    assert page.get_attribute("#tab-home", "aria-current") == "page"
    page.close()


_LECTURE = {"id": "m01.L1", "title": "Frames", "video": "data:video/mp4;base64,", "poster": "",
            "subtitles": "data:text/vtt;base64,V0VCVlRUCgowMDowMC4wMDAgLS0+IDAwOjAxLjAwMApIZWxsbwo=",
            "remote_video": "https://example.org/x.mp4", "chapters": [], "downloaded": True, "size_bytes": 1}


@ui
def test_subtitles_off_at_first_and_delete_can_be_undone(browser, app_server):
    """UX-17: subtitles are off at first, one click turns them on, the choice is kept.
    UX-23: "Delete offline copy" shows Undo; Undo keeps the file (no delete call)."""
    page = _home(browser, app_server, width=1280, height=860)
    deletes = []
    page.route("**/adcs-academy/api/lectures/m01.L1", lambda r: (
        deletes.append(1) if r.request.method == "POST" else None,
        r.fulfill(json={"deleted": True} if r.request.method == "POST" else _LECTURE)))
    page.click("#tab-lectures")
    page.click("#tree .tree-lesson[data-id='m01.L1']")
    page.wait_for_selector("#lecture-tools:not([hidden])")
    mode = "[...document.getElementById('video').textTracks].map((t) => t.mode).join()"
    assert page.get_attribute("#subtitles", "aria-pressed") == "false"
    assert page.evaluate(mode) in ("hidden", "disabled")
    page.click("#subtitles")
    assert page.get_attribute("#subtitles", "aria-pressed") == "true" and page.evaluate(mode) == "showing"
    assert _prefs(page)["subtitles"] is True
    page.click("#lecture-download")                   # "Delete offline copy"
    assert "few seconds" in page.inner_text("#lecture-state")
    page.click("#lecture-state button")               # Undo
    assert page.inner_text("#lecture-download") == "Delete offline copy" and not deletes
    opener, xsrf, _ = _session(app_server)
    _post(opener, xsrf, f"{app_server['base']}/adcs-academy/api/prefs", {"subtitles": False})
    page.close()


@ui
def test_desktop_menu_commands(browser, app_server):
    """UX-22: the desktop menu bar (main.rs) calls window.academyMenu: views, zoom and Help."""
    page = browser.new_page(viewport={"width": 1280, "height": 860})
    page.add_init_script(_FAKE_TAURI)
    page.goto(f"{app_server['base']}/adcs-academy?token={app_server['token']}")
    page.wait_for_selector("section.module")
    page.evaluate("window.academyMenu('lectures')")
    assert page.get_attribute("#tab-lectures", "aria-current") == "page"
    page.evaluate("window.academyMenu('zoom-in')")
    zooms = "window.__calls.filter((c) => c[0] === 'plugin:webview|set_webview_zoom').map((c) => c[1].value)"
    assert page.evaluate(zooms)[-1] == 1.1
    page.evaluate("window.academyMenu('zoom-reset')")
    assert page.evaluate(zooms)[-1] == 1
    page.evaluate("window.academyMenu('help')")
    assert page.is_visible("#help")
    page.evaluate("window.academyMenu('help')")
    assert page.is_hidden("#help")
    page.close()


@ui
def test_lecture_offers_a_quick_check_after_the_video(browser, app_server):
    """DID-04: under a lecture, a quick check (one drill problem per concept of its lesson);
    when the video ends it becomes the focused main button; it runs `adcs-academy drill <lesson>`."""
    page = _home(browser, app_server, width=1280, height=860)
    page.route("**/adcs-academy/api/lectures/m01.L1", lambda r: r.fulfill(json={
        "id": "m01.L1", "title": "Frames", "video": "about:blank", "poster": "", "subtitles": "",
        "chapters": [], "downloaded": False, "remote_video": "about:blank"}))
    page.click("#tab-lectures")
    page.click("#tree .tree-lesson[data-id='m01.L1']")
    quiz = page.locator("#lecture-quiz")
    quiz.wait_for()
    assert "3 problems" in quiz.inner_text()
    page.evaluate("document.getElementById('video').dispatchEvent(new Event('ended'))")
    assert page.evaluate("document.activeElement.id") == "lecture-quiz-start"
    assert "primary" in page.get_attribute("#lecture-quiz-start", "class")
    page.route("**/adcs-academy/api/run", lambda r: r.fulfill(json={"error": "test"}, status=503))
    page.click("#lecture-quiz-start")
    page.wait_for_function("document.getElementById('panel-title').textContent === 'adcs-academy drill m01.L1'")
    page.close()


# ---- full test of the app 2027-01: each test failed before its fix -------------------------

def _with_overview(browser, srv, change, **view):
    """Home with a changed overview answer: a state of the course that takes weeks to reach."""
    page = browser.new_page(viewport={"width": 1280, "height": 860, **view})

    def answer(route):
        data = route.fetch().json()
        change(data)
        route.fulfill(json=data)
    page.route("**/adcs-academy/api/overview", answer)
    page.goto(f"{srv['base']}/adcs-academy?token={srv['token']}")
    page.wait_for_selector("section.module")
    return page


_PLANS = [
    {"kind": "practise", "module": "m01", "lesson": "m01.L2", "title": "T", "derive": "m01.D2", "derive_open": 2, "drill": True},
    {"kind": "exam_again", "module": "m01", "title": "T", "pass_mark": 7, "score": 6.0, "date": "2026-12-01", "notes": "Quaternions"},
    {"kind": "module_end", "module": "m02", "title": "T", "pass_mark": 7, "project": "projects/m01_attitude_sim.md",
     "hardware": "Order the parts (hardware/drone.md)."},
    {"kind": "finished"},
]


@ui
@pytest.mark.parametrize("size", [(800, 500), (1366, 700), (1280, 800)], ids=lambda s: f"{s[0]}x{s[1]}")
def test_the_last_line_of_the_terminal_is_in_view(browser, app_server, size):
    """The line with the answer was half below the edge of the window, and long lines were cut."""
    page = _home(browser, app_server, width=size[0], height=size[1])
    _act(page.locator("section.module[data-id=m01] tr").first, "Drill")
    page.wait_for_function(_PROMPT, timeout=60000)
    box = page.evaluate("""() => { const r = document.querySelector('.xterm-screen').getBoundingClientRect();
                                   return [r.bottom, r.right]; }""")
    assert box[0] <= size[1] and box[1] <= size[0]
    page.click("#panel-close")
    page.close()


@ui
def test_the_link_to_the_next_lesson_looks_like_the_main_button(browser, app_server):
    """On a new computer "Open lesson m01.L1" is a link, and the main colour was for buttons only:
    a new learner saw five equal buttons. The quiet rows of the module have no second main button."""
    def fresh(d):
        for lesson in d["modules"][0]["lessons"]:
            lesson.update(notebook_exists=True, started=False, grader=None, grader_done=False, done=False, due=0)
        d["plan"] = {"kind": "lesson", "module": "m01", "lesson": "m01.L1", "title": "T", "minutes": 10, "known": False,
                     "notebook": "notebooks/m01/L1_frames_and_dcms.ipynb", "workspace": "workspace/m01_attitude.py",
                     "check": None, "passed_before": None, "review": None}
    page = _with_overview(browser, app_server, fresh)
    main = page.locator("#next .primary")
    assert main.all_inner_texts() == ["Open lesson m01.L1"]
    colour = "el => getComputedStyle(el).backgroundColor"
    assert main.evaluate(colour) != page.locator("#next .task button").first.evaluate(colour)
    assert page.locator("td.actions > .primary").count() == 0


@ui
@pytest.mark.parametrize("plan", _PLANS, ids=lambda p: p["kind"])
@pytest.mark.parametrize("due", [False, True])
def test_next_card_has_one_main_button(browser, app_server, plan, due):
    """The Next card had up to five main buttons in running text. Now: one, for the next action;
    what is due for review comes first. The reasons for reviews are a readable list."""
    review = {"concepts": 1, "derivations": 2, "minutes": 11} if due else None
    page = _with_overview(browser, app_server, lambda d: d.update(plan={**plan, "review": review}), width=800)
    main = page.locator("#next button.primary, #next a.primary").all_inner_texts()
    assert main == (["Review now"] if due else {"practise": ["Derive m01.D2"], "exam_again": ["Drill m01"],
                                                "module_end": ["Take the exam m02"], "finished": []}[plan["kind"]])
    text = page.inner_text("#next")
    assert "(s)" not in text and "undefined" not in text and "[object" not in text
    if due:
        assert "1 concept and 2 derivations due for review" in text
        page.click("#due summary")
        points = page.locator("#due li").all_inner_texts()
        assert len(points) >= 3 and "[object" not in page.inner_text("#due")
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    page.close()


def test_plan_and_text_steps_agree():
    """`adcs-academy next` and the Next card come from the same data."""
    data = api.overview()
    assert data["plan"]["kind"] == "lesson" and data["plan"]["lesson"] == "m01.L1" and data["plan"]["review"] is None
    assert data["next"][0].startswith("m01.L1 " + data["plan"]["title"])
    state.record_concept("m01.quat-def", False)
    st = state.load()
    st["concepts"]["m01.quat-def"]["due"] = "2000-01-01"
    state.save(st)
    data = api.overview()
    assert data["plan"]["review"] == {"concepts": 1, "derivations": 0, "minutes": 2}
    assert "1 concept due" in data["next"][0] and len(data["next"]) == 2


def test_goal_is_checked():
    assert api.set_goal(90) == {"minutes": 90, "done": 0}
    for bad in (-1, 1.5, "90", None, True, 10 ** 6):
        with pytest.raises(api.BadGoal):
            api.set_goal(bad)
    assert api.set_goal(0)["minutes"] == 0


@ui
def test_weekly_goal_is_set_on_home(browser, app_server):
    """The goal could be set only with a command in a terminal."""
    page = _home(browser, app_server, width=1280, height=860)
    page.click("#goal button")
    page.fill("#goal input", "150")
    page.evaluate("load()")                          # a reload (the window gets the focus) keeps the form
    page.wait_for_timeout(300)
    assert page.input_value("#goal input") == "150"
    page.keyboard.press("Enter")
    page.wait_for_function("document.getElementById('goal').textContent.includes('of 150 min')")
    page.click("#goal button")
    page.fill("#goal input", "0")
    page.click("#goal button[type=submit]")
    page.wait_for_function("!document.getElementById('goal').textContent.includes('of 150')")
    page.close()


@ui
def test_edited_notebooks_get_the_new_lesson_text_from_home(browser, app_server):
    """After an update of the course, only a terminal command gave the new lesson text."""
    course = app_server["course"]
    src = next((course / "lessons" / "m02").glob("L2*.md"))
    nb = course / "notebooks" / "m02" / (src.stem + ".ipynb")
    data = json.loads(nb.read_text(encoding="utf-8"))
    data["cells"][1]["source"] = "my own note"
    nb.write_text(json.dumps(data), encoding="utf-8")
    old = src.read_bytes()
    try:
        src.write_bytes(old + b"\nA corrected line.\n")
        page = _home(browser, app_server, width=1280, height=860)
        page.wait_for_selector("#old-lessons:not([hidden])")
        assert "1 lesson " in page.inner_text("#old-lessons") and "m02.L2" in page.inner_text("#old-lessons")
        page.click("#old-lessons button")
        page.wait_for_function("document.getElementById('panel-output').textContent.includes('rebuilt')", timeout=30000)
        page.wait_for_function("document.getElementById('old-lessons').hidden")
        assert "A corrected line" in nb.read_text(encoding="utf-8")
        assert any("my own note" in p.read_text(encoding="utf-8") for p in (course / "notebooks" / "backup").rglob(nb.name))
        page.close()
    finally:
        src.write_bytes(old)


@ui
def test_jupyterlab_uses_the_whole_width_at_its_first_start(browser, app_server):
    """JupyterLab kept an empty strip of 250 px on the right at the first start in a course folder."""
    page = _home(browser, app_server, width=1280, height=860)
    page.click("#tab-lab")
    page.wait_for_function("document.getElementById('lab-loading').hidden", timeout=60000)
    page.wait_for_timeout(500)
    lab = page.frame_locator("#lab")
    right = lab.locator("#jp-main-dock-panel").evaluate("e => e.getBoundingClientRect().right")
    assert right > 1280 - 60, right              # only the icons of the right bar, if it shows at all
    page.close()


@ui
def test_the_last_chosen_lecture_shows(browser, app_server):
    """A slow answer for the first lecture replaced the one chosen after it; a lecture that did
    not load showed the video and chapters of the last one under its title."""
    page = _home(browser, app_server, width=1280, height=860)
    held = []
    page.route("**/adcs-academy/api/lectures/m01.L1", lambda r: held.append(r))
    page.route("**/adcs-academy/api/lectures/m01.L2", lambda r: r.fulfill(json={
        **_LECTURE, "id": "m01.L2", "title": "Second", "chapters": [{"title": "Only chapter", "start": 0}]}))
    page.route("**/adcs-academy/api/lectures/m01.L3", lambda r: r.fulfill(status=502, body="{}"))
    page.click("#tab-lectures")
    page.click("#tree .tree-lesson[data-id='m01.L1']")
    page.click("#tree .tree-lesson[data-id='m01.L2']")
    page.wait_for_function("document.getElementById('lecture-title').textContent === 'm01.L2 Second'")
    held[0].fulfill(json=_LECTURE)
    page.wait_for_timeout(300)
    assert page.inner_text("#lecture-title") == "m01.L2 Second"
    page.click("#tree .tree-lesson[data-id='m01.L3']")
    page.wait_for_selector("#video-error:not([hidden])")
    assert page.is_hidden("#video") and page.is_hidden("#lecture-tools") and not page.inner_text("#chapters")
    page.close()


@ui
def test_all_lectures_are_shown_with_their_pictures(browser, app_server):
    """The Lectures tab was an empty box until a lecture was chosen in the list."""
    page = _home(browser, app_server, width=800)
    page.route("**/adcs-academy/api/lectures/m01.L2", lambda r: r.fulfill(json={**_LECTURE, "id": "m01.L2", "title": "Second"}))
    page.click("#tab-lectures")
    page.wait_for_selector("#gallery .lecture-card")
    assert page.locator("#gallery .lecture-card").count() == len(lectures.video_table())
    page.wait_for_function("[...document.querySelectorAll('#gallery img')].slice(0, 3).every((i) => i.naturalWidth > 0)")
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    page.click(".lecture-card[data-id='m01.L2']")
    page.wait_for_function("document.getElementById('lecture-title').textContent === 'm01.L2 Second'")
    assert page.is_hidden("#gallery")
    page.click("#all-lectures")
    page.wait_for_selector("#gallery:not([hidden])")
    assert page.is_hidden("#player")
    page.wait_for_function("document.activeElement.dataset.id === 'm01.L2'")
    page.close()


@ui
def test_a_second_check_stops_the_first(browser, app_server):
    """Two checks ran at the same time, and the end of the first one took the busy sign and the
    Cancel button of the second away."""
    page = browser.new_page(viewport={"width": 1280, "height": 860})
    page.clock.install()
    page.goto(f"{app_server['base']}/adcs-academy?token={app_server['token']}")
    page.wait_for_selector("section.module")
    page.click("#tree .tree-mod[data-id=m01]")
    held = []
    page.route("**/adcs-academy/api/check", lambda route: held.append(route))
    page.route("**/adcs-academy/api/cancel", lambda route: (
        route.fulfill(json={"cancelled": True}),
        held[0].fulfill(json={"ok": False, "code": -15, "cancelled": True, "output": ""})))
    rows = page.locator("section.module[data-id=m01] tr")
    _act(rows.nth(0), "Check")
    page.wait_for_function("document.getElementById('panel-output').textContent.startsWith('Running the m01.L1')")
    _act(rows.nth(1), "Check")
    page.wait_for_function("document.getElementById('panel-output').textContent.startsWith('Running the m01.L2')")
    page.wait_for_timeout(200)
    page.clock.run_for(11000)
    assert page.is_visible("#panel-busy") and page.is_visible("#panel-cancel")
    assert page.inner_text("#panel-busy-text").startswith("Checking m01.L2")
    report = "m01.L2: 1/2 checks passed\n\n \u2713 first\n \u2717 second\n     a reason\n"
    held[1].fulfill(json={"ok": False, "code": 1, "cancelled": False, "output": report})
    page.wait_for_selector("#panel-output .report-sum")
    assert page.evaluate("document.getElementById('panel-output').textContent") == report
    assert page.locator("#panel-output .report-line").count() == 2 and page.is_hidden("#panel-busy")
    page.close()
