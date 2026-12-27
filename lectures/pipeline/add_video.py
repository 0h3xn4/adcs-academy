#!/usr/bin/env python3
"""Put a finished lecture video into the repository.

    python lectures/pipeline/add_video.py RENDER_FOLDER m05.L1 [m05.L2 ...]

RENDER_FOLDER holds the output of a render: mNN-LN.mp4, .vtt, .jpg and .json,
or the same files as mNN/LN.mp4 and so on. For each lecture this script

- copies the video and its subtitles to ``videos/``,
- copies the poster to ``gnclab/app/static/posters/``,
- writes the length, the size, the chapters and the sources to
  ``gnclab/app/videos.txt`` (for the desktop app and the phone app).

The .json file itself never goes into the repository or onto a public page
(owner, 2026-12-27): it holds the whole narration and check results.

Add final versions only. Git keeps every version of a file for good, so each
new version of a video makes every clone 20 to 40 MB larger.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from gnclab.app import lectures  # noqa: E402

LIMIT = 100_000_000   # GitHub refuses larger files


def git_blob(data: bytes) -> str:
    """The name that git gives a file with this content."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def find(folder: Path, lecture_id: str, ext: str) -> Path:
    mod, les = lecture_id.split(".")
    for path in (folder / f"{mod}-{les}.{ext}", folder / mod / f"{les}.{ext}"):
        if path.is_file():
            return path
    raise SystemExit(f"{lecture_id}: no .{ext} file in {folder}")


def add(folder: Path, lecture_id: str, table: dict) -> None:
    lid = lectures.check_id(lecture_id)
    stem = lectures.stem(lid)
    data = find(folder, lid, "mp4").read_bytes()
    meta = json.loads(find(folder, lid, "json").read_text(encoding="utf-8"))
    if meta["size_bytes"] != len(data):
        raise SystemExit(f"{lid}: the .json belongs to another version of the video")
    if len(data) >= LIMIT:
        raise SystemExit(f"{lid}: {len(data) / 1e6:.0f} MB; GitHub refuses files over 100 MB")
    videos = lectures.videos()
    videos.mkdir(exist_ok=True)
    (videos / f"{stem}.mp4").write_bytes(data)
    shutil.copyfile(find(folder, lid, "vtt"), videos / f"{stem}.vtt")
    lectures.POSTERS.mkdir(exist_ok=True)
    shutil.copyfile(find(folder, lid, "jpg"), lectures.POSTERS / f"{stem}.jpg")
    sources: dict[str, float] = {}
    for c in meta["citations"]:
        sources.setdefault(c["cite"], float(c["time"]))
    table[lid] = lectures.Video(
        duration=float(meta["duration"]), size_bytes=len(data), blob=git_blob(data), script=meta["source_blob"],
        chapters=[{"title": c["title"], "start": float(c["start"])} for c in meta["chapters"]],
        sources=[{"cite": cite, "time": t} for cite, t in sources.items()])


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    table = dict(lectures.video_table()) if lectures.TABLE.is_file() else {}
    for lid in argv[1:]:
        add(Path(argv[0]), lid, table)
        print(f"{lid}: added")
    lectures.TABLE.write_text(lectures.format_table(table), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
