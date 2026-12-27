#!/usr/bin/env python3
"""Copy the finished lecture videos into the release "videos" of this repository.

Run by .github/workflows/videos.yml. Standard library and ``gh`` only.

The videos are made in 0h3xn4/gnclab-lectures; its release "media" is the
work place of the renderer. Learners, the lesson list and the desktop app
use the copies in this repository. For each video there are four files:
mNN-LN.mp4, .vtt (subtitles), .jpg (poster) and .json (chapters).

- Only files whose SHA-256 (the asset "digest") differs are copied, so a run
  without a new video changes nothing.
- A video whose four files do not belong together is left alone (a render is
  uploading at that moment, or stopped half-way). The next run takes it.
- New files are first uploaded under the name ``new.<file>`` and checked.
  Only then the old file goes and the new one gets its name, so an address
  is without a file for about a second, not for the whole upload.
- A video that is gone from the source stays here: nothing is only deleted.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SOURCE, SOURCE_TAG = "0h3xn4/gnclab-lectures", "media"
TAG = "videos"
TITLE = "Lecture videos"
NOTES = """\
All videos of the course, with subtitles.

You do not need to search here: the [list of all lessons](https://github.com/{repo}/blob/main/lessons/README.md) \
links the video of each lesson, and the [labs page](https://github.com/{repo}/blob/main/labs/README.md) links the \
videos of the drone project.

- `m01-L1.mp4` is the video of Module 1, Lesson 1. `h01-L1.mp4` is the first video of the drone project.
- `.vtt` are the subtitles, `.jpg` the still picture, `.json` the chapters (for the apps).

The program itself is in the [latest release](https://github.com/{repo}/releases/latest).
"""
PARTS = ("mp4", "vtt", "jpg", "json")
NAME = re.compile(r"([mh]\d\d-L\d+)\.(%s)" % "|".join(PARTS))
NEW = "new."


def gh(*args: str) -> str:
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"gh {' '.join(args[:3])} failed: {r.stderr.strip() or r.stdout.strip()}")
    return r.stdout


def assets(repo: str, tag: str) -> dict[str, dict]:
    """File name -> asset (id, name, size, state, digest) of a release."""
    release = json.loads(gh("api", f"repos/{repo}/releases/tags/{tag}"))["id"]
    out: dict[str, dict] = {}
    page = 1
    while True:
        batch = json.loads(gh("api", f"repos/{repo}/releases/{release}/assets?per_page=100&page={page}"))
        out.update({a["name"]: a for a in batch})
        if len(batch) < 100:
            return out
        page += 1


def ensure_release(repo: str) -> None:
    names = gh("api", f"repos/{repo}/releases?per_page=100", "--jq", ".[].tag_name").split()
    if TAG not in names:
        # --latest=false: "latest release" must stay the program (installers, update check).
        gh("release", "create", TAG, "--repo", repo, "--title", TITLE, "--latest=false",
           "--notes", NOTES.format(repo=repo))
        print(f"created the release {TAG}")


def plan(source: dict[str, dict], ours: dict[str, dict]) -> tuple[dict[str, list[str]], list[str]]:
    """(video -> files to copy, videos with a missing or unfinished file)."""
    stems = sorted({m[1] for name in source if (m := NAME.fullmatch(name))})
    todo, unfinished = {}, []
    for stem in stems:
        files = [f"{stem}.{ext}" for ext in PARTS]
        if any(source.get(f, {}).get("state") != "uploaded" or not source[f].get("digest") for f in files):
            unfinished.append(stem)
            continue
        changed = [f for f in files if source[f]["digest"] != ours.get(f, {}).get("digest")]
        if changed:
            todo[stem] = changed
    return todo, unfinished


def sha256(path: Path) -> str:
    with open(path, "rb") as f:
        return "sha256:" + hashlib.file_digest(f, "sha256").hexdigest()


def belongs_together(meta: Path, mp4: dict) -> bool:
    """The .json names the size of the .mp4 that it was made with."""
    return json.loads(meta.read_text(encoding="utf-8")).get("size_bytes") == mp4["size"]


def copy(repo: str, stem: str, files: list[str], source: dict[str, dict], ours: dict[str, dict], tmp: Path) -> bool:
    """Copy the files of one video. False if the source changed meanwhile."""
    wanted = sorted({*files, f"{stem}.json"})
    gh("release", "download", SOURCE_TAG, "--repo", SOURCE, "--dir", str(tmp),
       *[x for f in wanted for x in ("--pattern", f)])
    if any(sha256(tmp / f) != source[f]["digest"] for f in wanted):
        return False
    if not belongs_together(tmp / f"{stem}.json", source[f"{stem}.mp4"]):
        return False
    for f in files:
        (tmp / f).rename(tmp / f"{NEW}{f}")
    gh("release", "upload", TAG, "--repo", repo, "--clobber", *[str(tmp / f"{NEW}{f}") for f in files])
    uploaded = assets(repo, TAG)
    for f in files:
        if uploaded.get(NEW + f, {}).get("digest") != source[f]["digest"]:
            raise RuntimeError(f"{f}: the uploaded copy differs from the source")
    for f in files:
        if f in ours:
            gh("api", "-X", "DELETE", f"repos/{repo}/releases/assets/{ours[f]['id']}")
        gh("api", "-X", "PATCH", f"repos/{repo}/releases/assets/{uploaded[NEW + f]['id']}", "-f", f"name={f}")
    return True


def repair(repo: str, ours: dict[str, dict]) -> dict[str, dict]:
    """After a run that stopped: name a checked file whose place is empty, drop the other ``new.`` files."""
    left = [n for n in ours if n.startswith(NEW)]
    for name in left:
        asset, final = ours[name], name.removeprefix(NEW)
        if final not in ours and asset.get("state") == "uploaded":
            gh("api", "-X", "PATCH", f"repos/{repo}/releases/assets/{asset['id']}", "-f", f"name={final}")
        else:
            gh("api", "-X", "DELETE", f"repos/{repo}/releases/assets/{asset['id']}")
    return assets(repo, TAG) if left else ours


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"), help="owner/name of this repository")
    args = ap.parse_args(argv)
    ensure_release(args.repo)
    source = assets(SOURCE, SOURCE_TAG)
    ours = repair(args.repo, assets(args.repo, TAG))
    todo, unfinished = plan(source, ours)
    copied, failed = [], []
    for stem, files in todo.items():
        with tempfile.TemporaryDirectory() as tmp:
            try:
                done = copy(args.repo, stem, files, source, ours, Path(tmp))
            except RuntimeError as e:
                print(f"::error::{stem}: {e}")
                failed.append(stem)
                continue
        (copied if done else unfinished).append(stem)
        print(f"{stem}: {'copied ' + ' '.join(files) if done else 'the source is changing'}", flush=True)
    for stem in unfinished:
        print(f"::warning::{stem} is not complete in {SOURCE}; the next run copies it")
    total = len({m[1] for n in assets(args.repo, TAG) if (m := NAME.fullmatch(n))})
    line = f"{len(copied)} videos copied, {len(unfinished)} not ready, {len(failed)} failed, {total} in the release"
    print(line)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"### Lecture videos\n{line}\n\nCopied: {' '.join(copied) or 'none'}\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
