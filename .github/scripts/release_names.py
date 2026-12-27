#!/usr/bin/env python3
"""Give the releases and their files the names of the repository, ADCS Academy.

Run by .github/workflows/release.yml after release_tags.py. Standard library
only. Until 0.29.0 a release was called "v0.29.0", the installers
"gnclab_0.29.0_...", and the books "ADCS-GNC-Textbook...". For each
release vX.Y.Z the script changes, where needed:

- the title to "ADCS Academy X.Y.Z",
- the file names (see ``new_name``; GitHub renames the file in place, so
  its content and its download count stay), and
- the old file names in the text.

It never touches a tag and never deletes or uploads a file. If a file with
the new name exists already, it leaves both and reports a problem. A second
run changes nothing. It exits with 1 if a problem was reported.

Usage: release_names.py [--dry-run] [--repo OWNER/NAME]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile

from release_tags import GhError, gh, title

VERSION_TAG = re.compile(r"v(\d+\.\d+\.\d+)")
OLD_BOOK, NEW_BOOK = "ADCS-GNC-Textbook", "ADCS-Academy-Textbook"
OLD_INSTALLER, NEW_INSTALLER = "gnclab_", "ADCS-Academy_"


def new_name(name: str) -> str:
    """The name that a release file must have (often the one it has)."""
    for old, new in ((OLD_BOOK, NEW_BOOK), (OLD_INSTALLER, NEW_INSTALLER)):
        if name.startswith(old):
            return new + name[len(old):]
    return name


def all_releases(repo: str) -> list[dict]:
    found: list[dict] = []
    page = 1
    while True:
        batch = json.loads(gh("api", f"repos/{repo}/releases?per_page=100&page={page}"))
        found += batch
        if len(batch) < 100:
            return found
        page += 1


def update(repo: str, release: dict, dry_run: bool, problems: list[str]) -> None:
    tag = release["tag_name"]
    m = VERSION_TAG.fullmatch(tag)
    if not m:
        return   # not a version of the course
    do = "would rename" if dry_run else "renamed"

    names = {a["name"] for a in release["assets"]}
    for asset in release["assets"]:
        old, new = asset["name"], new_name(asset["name"])
        if new == old:
            continue
        if new in names:
            problems.append(f"{tag}: {old} not renamed, because {new} exists too")
            continue
        if not dry_run:
            gh("api", f"repos/{repo}/releases/assets/{asset['id']}", "-X", "PATCH",
               "-f", f"name={new}")
        print(f"{tag}: {do} {old} to {new}")

    want = title(m.group(1))
    body = release["body"] or ""
    text = body.replace(OLD_BOOK, NEW_BOOK)
    if release["name"] == want and text == body:
        return
    if not dry_run:
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                         encoding="utf-8", newline="") as f:
            f.write(text)
        try:
            gh("api", f"repos/{repo}/releases/{release['id']}", "-X", "PATCH",
               "-f", f"name={want}", "-F", f"body=@{f.name}")
        finally:
            os.unlink(f.name)
    print(f"{tag}: {'would set' if dry_run else 'set'} the title to {want!r}"
          + ("" if text == body else " and the new file names in the text"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true",
                    help="print what would be changed; change nothing")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"),
                    help="OWNER/NAME (default: $GITHUB_REPOSITORY)")
    args = ap.parse_args(argv)
    if not args.repo:
        ap.error("--repo or GITHUB_REPOSITORY is required")

    problems: list[str] = []
    for release in all_releases(args.repo):
        try:
            update(args.repo, release, args.dry_run, problems)
        except GhError as e:
            # Report it and go on: one refused change must not stop the others.
            problems.append(f"{release['tag_name']}: {e}")
    for p in problems:
        print(f"::error::{p}" if os.environ.get("GITHUB_ACTIONS") else f"PROBLEM: {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
