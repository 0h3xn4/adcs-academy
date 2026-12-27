"""Lecture videos in the home screen (tab "Lectures").

The videos are the assets of the ``media`` release of the lectures
repository (``mNN-LN.mp4``, ``.vtt`` subtitles, ``.jpg`` poster, ``.json``
details), the same files as in the Android app. ``h01`` is the hardware
series: one video for each drone lab, after two that prepare them. The home screen streams a
video from GitHub, or plays a copy that the learner downloaded for offline
use. Downloads and the small files (subtitles, chapters) are kept in
``<course folder>/.gnclab/lectures/``.

Subtitles must come from the same server as the page (browsers block
cross-site subtitle files), so the server fetches them; the page never
sees the narration text or the QA data of the ``.json`` file.
"""

from __future__ import annotations

import json
import re
import threading
import time
import urllib.request
from pathlib import Path

from gnclab import __version__, content
from gnclab.paths import repo_root

REPO = "0h3xn4/adcs-gnc-self-study"
MEDIA = f"https://github.com/{REPO}/releases/download/videos"
META_MAX_AGE = 7 * 24 * 3600   # re-read details and subtitles after a week (new renders)
TIMEOUT = 20.0
_ID = re.compile(r"^[mh]\d{2}\.L\d{1,2}$")
HARDWARE = "h01"
HARDWARE_TITLE = "Hardware project: the drone"
HARDWARE_VIDEOS = {         # number -> title; tests compare them with the scripts in lectures/h01/
    1: "Meet the drone", 2: "Safety first", 3: "The first heartbeat", 4: "Three quiet hours", 5: "The forger",
    6: "Your filter on the chip", 7: "On the hinge", 8: "The last metre", 9: "All by itself"}
HARDWARE_TITLES = {f"{HARDWARE}.L{n}": s for n, s in HARDWARE_VIDEOS.items()}
_LABS = {"m02": (1, 2), "m03": (3,), "m04": (4,), "m05": (5,), "m06": (6,), "m07": (7,), "m09": (8,), "m10": (9,)}
_downloads: dict[str, dict] = {}
_lock = threading.Lock()


class UnknownLecture(ValueError):
    pass


def folder() -> Path:
    return repo_root() / ".gnclab" / "lectures"


def stem(lecture_id: str) -> str:
    """``m01.L1`` -> ``m01-L1`` (the asset names)."""
    return lecture_id.replace(".", "-")


def check_id(lecture_id: str) -> str:
    if not isinstance(lecture_id, str) or not _ID.match(lecture_id):
        raise UnknownLecture(f"not a lecture id: {lecture_id!r}")
    if lecture_id in HARDWARE_TITLES:
        return lecture_id
    try:
        return content.lesson(lecture_id).id
    except LookupError:
        raise UnknownLecture(f"no such lesson: {lecture_id}") from None


def _title(lid: str) -> str:
    return HARDWARE_TITLES.get(lid) or content.lesson(lid).title


def drone_videos(module_id: str) -> list[dict]:
    """The hardware videos that belong to the drone work of a module."""
    return [{"id": f"{HARDWARE}.L{n}", "title": HARDWARE_VIDEOS[n]} for n in _LABS.get(module_id, ())]


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": f"gnclab/{__version__}"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()


def _fresh(path: Path) -> bool:
    return path.is_file() and time.time() - path.stat().st_mtime < META_MAX_AGE


def _cached(name: str, fetch=_get) -> Path:
    """The file ``name`` of the media release, from the cache or GitHub."""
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
    return folder() / f"{stem(lecture_id)}.mp4"


def listing() -> list[dict]:
    """Every lesson's lecture, by module, then the hardware series, with the download states (no network)."""
    groups = [(mod.id, mod.title, [(les.id, les.title) for les in mod.lessons]) for mod in content.MODULES.values()]
    groups.append((HARDWARE, HARDWARE_TITLE, list(HARDWARE_TITLES.items())))
    return [{"id": gid, "title": title, "lectures": [
        {"id": lid, "title": name, "downloaded": video_file(lid).is_file(), **_download_state(lid)}
        for lid, name in videos]} for gid, title, videos in groups]


def details(lecture_id: str, base: str, fetch=_get) -> dict:
    """What the player needs: chapters, duration, video, subtitle and poster URLs.

    ``base`` is the server's URL prefix for the cached files
    (``/gnclab/lectures/files/``).
    """
    lid = check_id(lecture_id)
    s = stem(lid)
    meta = json.loads(_cached(f"{s}.json", fetch).read_text(encoding="utf-8"))
    out = {
        "id": lid,
        "title": meta.get("title") or _title(lid),
        "duration": meta.get("duration"),
        "chapters": [{"title": str(c.get("title", "")), "start": float(c.get("start", 0))}
                     for c in meta.get("chapters", [])],
        "subtitles": None,
        "poster": f"{MEDIA}/{s}.jpg",
        "remote_video": f"{MEDIA}/{s}.mp4",
        "size_bytes": meta.get("size_bytes"),
        "downloaded": video_file(lid).is_file(),
        **_download_state(lid),
    }
    try:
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
                                     headers={"User-Agent": f"gnclab/{__version__}"})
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
