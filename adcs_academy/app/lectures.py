"""Lecture videos in the home screen (tab "Lectures").

The videos and their subtitles are the files ``videos/mNN-LN.mp4`` and
``.vtt`` of the repository. ``h01`` is the hardware series: one video for
each drone lab, after two that prepare them. ``t01`` is the tools series:
videos about programs that real missions use.

- A git clone has the videos: the home screen plays them from there.
- The desktop app does not carry them (1.5 GB). It streams a video from the
  repository on GitHub, at the tag of its own version, or plays a copy that
  the learner downloaded for offline use. Downloads and subtitles are kept in
  ``<course folder>/.adcs-academy/lectures/``.

Chapter times, sources, lengths and posters are part of the program (``videos.txt``,
``static/posters/``); ``lectures/pipeline/add_video.py`` writes them together
with the video. Subtitles must come from the same server as the page
(browsers block cross-site subtitle files), so the server fetches them.
"""

from __future__ import annotations

import re
import threading
import time
import urllib.request
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from adcs_academy import __version__, content
from adcs_academy.app.updates import REPO
from adcs_academy.paths import repo_root

MEDIA = f"https://github.com/{REPO}/raw/v{__version__}/videos"
TABLE = Path(__file__).with_name("videos.txt")
POSTERS = Path(__file__).with_name("static") / "posters"
META_MAX_AGE = 7 * 24 * 3600   # re-read subtitles after a week (a new version of the app)
TIMEOUT = 20.0
_ID = re.compile(r"^[mht]\d{2}\.L\d{1,2}$")
HARDWARE = "h01"
HARDWARE_TITLE = "Hardware project: the drone"
HARDWARE_VIDEOS = {         # number -> title; tests compare them with the scripts in lectures/h01/
    1: "Meet the drone", 2: "Safety first", 3: "The first heartbeat", 4: "Three quiet hours", 5: "The forger",
    6: "Your filter on the chip", 7: "On the hinge", 8: "The last metre", 9: "All by itself"}
HARDWARE_TITLES = {f"{HARDWARE}.L{n}": s for n, s in HARDWARE_VIDEOS.items()}
TOOLS = "t01"
TOOLS_TITLE = "Tools of real missions"
TOOLS_VIDEOS: dict[int, str] = {}       # number -> title, only finished videos; tests compare them with lectures/t01/
TOOLS_TITLES = {f"{TOOLS}.L{n}": s for n, s in TOOLS_VIDEOS.items()}
SERIES_TITLES = HARDWARE_TITLES | TOOLS_TITLES     # the videos that belong to no lesson
_LABS = {"m02": (1, 2), "m03": (3,), "m04": (4,), "m05": (5,), "m06": (6,), "m07": (7,), "m09": (8,), "m10": (9,)}
_downloads: dict[str, dict] = {}
_lock = threading.Lock()


class UnknownLecture(ValueError):
    pass


def folder() -> Path:
    """Offline copies and subtitles (desktop app)."""
    return repo_root() / ".adcs-academy" / "lectures"


def videos() -> Path:
    """The videos of the repository; only a git clone has this folder."""
    return repo_root() / "videos"


def stem(lecture_id: str) -> str:
    """``m01.L1`` -> ``m01-L1`` (the asset names)."""
    return lecture_id.replace(".", "-")


def check_id(lecture_id: str) -> str:
    if not isinstance(lecture_id, str) or not _ID.match(lecture_id):
        raise UnknownLecture(f"not a lecture id: {lecture_id!r}")
    if lecture_id in SERIES_TITLES:
        return lecture_id
    try:
        return content.lesson(lecture_id).id
    except LookupError:
        raise UnknownLecture(f"no such lesson: {lecture_id}") from None


def _title(lid: str) -> str:
    return SERIES_TITLES.get(lid) or content.lesson(lid).title


def drone_videos(module_id: str) -> list[dict]:
    """The hardware videos that belong to the drone work of a module."""
    return [{"id": f"{HARDWARE}.L{n}", "title": HARDWARE_VIDEOS[n]} for n in _LABS.get(module_id, ())]


# ---- videos.txt ------------------------------------------------------------

@dataclass(frozen=True)
class Video:
    duration: float       # seconds
    size_bytes: int
    blob: str             # git's name of the file content; tests compare it with videos/
    script: str           # hash of the lecture's script files at the render (gnclab-lectures, plan_renders.py)
    chapters: list[dict]  # {"title", "start"}
    sources: list[dict]   # {"cite", "time"}, each source once


_HEAD = """\
# The videos in videos/. For each one: length (seconds), size (bytes), git blob of
# the video and hash of the script that it was made from; then its chapters and its
# sources with their times. Written by lectures/pipeline/add_video.py.
"""


def format_table(table: dict[str, Video]) -> str:
    out = [_HEAD]
    for lid in sorted(table):
        v = table[lid]
        out.append(f"\n{lid} {v.duration} {v.size_bytes} {v.blob} {v.script}\n")
        out += [f"  chapter {c['start']} {c['title']}\n" for c in v.chapters]
        out += [f"  source {c['time']} {c['cite']}\n" for c in v.sources]
    return "".join(out)


@lru_cache(maxsize=1)
def video_table() -> dict[str, Video]:
    return parse_table(TABLE.read_text(encoding="utf-8"))


def parse_table(text: str) -> dict[str, Video]:
    table: dict[str, Video] = {}
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        if line.startswith("  "):
            kind, time_, text = line.strip().split(" ", 2)
            if kind == "chapter":
                table[lid].chapters.append({"title": text, "start": float(time_)})
            else:
                table[lid].sources.append({"cite": text, "time": float(time_)})
        else:
            lid, duration, size, blob, script = line.split()
            table[lid] = Video(float(duration), int(size), blob, script, [], [])
    return table


# ---- files -------------------------------------------------------------------

def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": f"adcs_academy/{__version__}"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()


def _fresh(path: Path) -> bool:
    return path.is_file() and time.time() - path.stat().st_mtime < META_MAX_AGE


def _cached(name: str, fetch=_get) -> Path:
    """The file ``name`` of videos/, from the cache or GitHub."""
    path = folder() / name
    if not _fresh(path):
        try:
            data = fetch(f"{MEDIA}/{name}")
        except Exception:
            if path.is_file():
                return path  # offline: an old copy is better than none
            raise
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(path)
    return path


def video_file(lecture_id: str) -> Path:
    """Where the offline copy of a video goes (desktop app)."""
    return folder() / f"{stem(lecture_id)}.mp4"


def in_clone(lecture_id: str) -> bool:
    """Is the video here as a file of the repository?"""
    return (videos() / f"{stem(lecture_id)}.mp4").is_file()


def file_folder(name: str) -> Path:
    """The folder that serves ``name`` (mNN-LN.mp4 or .vtt): the clone first, then the offline copies."""
    return videos() if (videos() / name).is_file() else folder()


def listing() -> list[dict]:
    """Every lesson's lecture, by module, then the hardware and the tools series, with the download states (no network)."""
    groups = [(mod.id, mod.title, [(les.id, les.title) for les in mod.lessons]) for mod in content.MODULES.values()]
    groups.append((HARDWARE, HARDWARE_TITLE, list(HARDWARE_TITLES.items())))
    if TOOLS_TITLES:
        groups.append((TOOLS, TOOLS_TITLE, list(TOOLS_TITLES.items())))
    return [{"id": gid, "title": title, "lectures": [
        {"id": lid, "title": name, "downloaded": in_clone(lid) or video_file(lid).is_file(), **_download_state(lid)}
        for lid, name in group]} for gid, title, group in groups]


def details(lecture_id: str, base: str, static: str = "/adcs-academy/static/", fetch=_get) -> dict:
    """What the player needs: chapters, duration, video, subtitle and poster URLs.

    ``base`` is the server's URL prefix for the video files
    (``/adcs-academy/lectures/files/``), ``static`` the one for the program's files.
    """
    lid = check_id(lecture_id)
    s, info = stem(lid), video_table()[lid]
    here = in_clone(lid)
    out = {
        "id": lid,
        "title": _title(lid),
        "duration": info.duration,
        "chapters": info.chapters,
        "subtitles": None,
        "poster": f"{static}posters/{s}.jpg",
        "remote_video": f"{MEDIA}/{s}.mp4",
        "size_bytes": info.size_bytes,
        "downloaded": here or video_file(lid).is_file(),
        "in_clone": here,
        **_download_state(lid),
    }
    try:
        if not (videos() / f"{s}.vtt").is_file():
            _cached(f"{s}.vtt", fetch)
        out["subtitles"] = f"{base}{s}.vtt"
    except Exception:
        pass
    out["video"] = f"{base}{s}.mp4" if out["downloaded"] else out["remote_video"]
    return out


# ---- downloads for offline use ---------------------------------------------

def _download_state(lid: str) -> dict:
    with _lock:
        d = _downloads.get(lid)
        return {"download": dict(d)} if d else {}


def _download(lid: str, opener=urllib.request.urlopen) -> None:
    target = video_file(lid)
    part = target.with_suffix(".mp4.part")
    state = _downloads[lid]
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(f"{MEDIA}/{stem(lid)}.mp4",
                                     headers={"User-Agent": f"adcs_academy/{__version__}"})
        with opener(req, timeout=TIMEOUT) as r, open(part, "wb") as f:
            total = int(r.headers.get("Content-Length") or 0)
            with _lock:
                state["total"] = total
            while True:
                with _lock:
                    if state.get("cancel"):
                        raise _Cancelled
                block = r.read(1 << 20)
                if not block:
                    break
                f.write(block)
                with _lock:
                    state["done"] += len(block)
        if total and part.stat().st_size != total:
            raise OSError(f"download stopped at {part.stat().st_size} of {total} bytes")
        part.replace(target)
        with _lock:
            _downloads.pop(lid, None)
    except _Cancelled:
        part.unlink(missing_ok=True)
        with _lock:
            _downloads.pop(lid, None)
    except Exception as exc:
        part.unlink(missing_ok=True)
        with _lock:
            state["error"] = str(exc) or type(exc).__name__
            state["running"] = False


class _Cancelled(Exception):
    """The learner cancelled a download."""


def cancel_download(lecture_id: str) -> bool:
    """Stop a running download; its part file goes. False if none runs."""
    lid = check_id(lecture_id)
    with _lock:
        d = _downloads.get(lid)
        if not d or not d.get("running"):
            return False
        d["cancel"] = True
        return True


def start_download(lecture_id: str, opener=urllib.request.urlopen, wait: bool = False) -> dict:
    lid = check_id(lecture_id)
    with _lock:
        d = _downloads.get(lid)
        if d and d.get("running"):
            return dict(d)
        _downloads[lid] = {"running": True, "done": 0, "total": 0, "error": None}
    t = threading.Thread(target=_download, args=(lid, opener), daemon=True)
    t.start()
    if wait:
        t.join()
    return _download_state(lid).get("download", {"running": False, "done": 0, "total": 0, "error": None})


def delete_download(lecture_id: str) -> None:
    lid = check_id(lecture_id)
    video_file(lid).unlink(missing_ok=True)
