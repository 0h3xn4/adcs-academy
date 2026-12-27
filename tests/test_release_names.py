"""Tests for .github/scripts/release_names.py: titles and file names of releases."""

from __future__ import annotations

import importlib
import json
import re
import sys
from pathlib import Path

import pytest

from adcs_academy.book import BOOK_NAME

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def names(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / ".github" / "scripts"))
    for mod in ("release_names", "release_tags"):
        monkeypatch.delitem(sys.modules, mod, raising=False)
    return importlib.import_module("release_names")


class GitHub:
    """Acts like the release API: lists releases, renames files and releases."""

    def __init__(self, releases: list[dict]):
        self.releases, self.changes = releases, 0

    def gh(self, *args: str) -> str:
        path = args[1]
        if "/releases?" in path:
            page = int(path.rsplit("page=", 1)[1])
            return json.dumps(self.releases[(page - 1) * 100: page * 100])
        assert args[2:4] == ("-X", "PATCH"), args   # nothing else may be sent
        self.changes += 1
        fields = {}
        for flag, value in zip(args[4::2], args[5::2]):
            k, _, v = value.partition("=")
            fields[k] = Path(v[1:]).read_text(encoding="utf-8") if flag == "-F" else v
        number = int(path.rsplit("/", 1)[1])
        items = ([a for r in self.releases for a in r["assets"]] if "/assets/" in path
                 else self.releases)
        next(x for x in items if x["id"] == number).update(fields)
        return ""


def release(number: int, tag: str, *files: str, name: str | None = None, body: str = "") -> dict:
    return {"id": number, "tag_name": tag, "name": name or tag, "body": body,
            "assets": [{"id": number * 100 + i, "name": f} for i, f in enumerate(files)]}


def files(r: dict) -> list[str]:
    return [a["name"] for a in r["assets"]]


def old() -> list[dict]:
    return [
        release(1, "v0.28.0", "ADCS-Academy.apk", "app-info.json", "ADCS-GNC-Textbook.pdf",
                "ADCS-GNC-Textbook-Cover-KDP.pdf", "gnclab_0.28.0_amd64.AppImage",
                "gnclab_0.28.0_amd64.deb", "gnclab_0.28.0_x64-setup.exe",
                body="Get `ADCS-GNC-Textbook.pdf` for gnclab."),
        release(2, "v0.2.0"),
        release(3, "videos", "gnclab_x.mp4", name="Lecture videos"),
    ]


def test_titles_files_and_texts_get_the_new_name(names, monkeypatch, capsys):
    hub = GitHub(old())
    monkeypatch.setattr(names, "gh", hub.gh)
    assert names.main(["--repo", "o/r"]) == 0
    new, first, videos = hub.releases
    assert [new["name"], first["name"]] == ["ADCS Academy 0.28.0", "ADCS Academy 0.2.0"]
    assert files(new) == [
        "ADCS-Academy.apk", "app-info.json", "ADCS-Academy-Textbook.pdf",
        "ADCS-Academy-Textbook-Cover-KDP.pdf", "ADCS-Academy_0.28.0_amd64.AppImage",
        "ADCS-Academy_0.28.0_amd64.deb", "ADCS-Academy_0.28.0_x64-setup.exe"]
    assert new["body"] == "Get `ADCS-Academy-Textbook.pdf` for gnclab."
    assert videos == old()[2]   # not a version of the course
    # A second run has nothing to do.
    hub.changes = 0
    assert names.main(["--repo", "o/r"]) == 0
    assert hub.changes == 0


def test_dry_run_changes_nothing(names, monkeypatch, capsys):
    hub = GitHub(old())
    monkeypatch.setattr(names, "gh", hub.gh)
    assert names.main(["--repo", "o/r", "--dry-run"]) == 0
    assert hub.changes == 0 and hub.releases == old()
    assert "would rename gnclab_0.28.0_amd64.deb" in capsys.readouterr().out


def test_a_file_that_has_the_new_name_already_is_never_replaced(names, monkeypatch, capsys):
    hub = GitHub([release(1, "v0.28.0", "ADCS-GNC-Textbook.pdf", "ADCS-Academy-Textbook.pdf")])
    monkeypatch.setattr(names, "gh", hub.gh)
    assert names.main(["--repo", "o/r"]) == 1
    assert files(hub.releases[0]) == ["ADCS-GNC-Textbook.pdf", "ADCS-Academy-Textbook.pdf"]
    assert "exists too" in capsys.readouterr().out


def test_the_builds_use_the_same_names(names):
    assert BOOK_NAME == names.NEW_BOOK
    flows = ROOT / ".github" / "workflows"
    book = (flows / "book.yml").read_text(encoding="utf-8")
    assert f"build/book/{BOOK_NAME}.pdf" in book and f"build/book/{BOOK_NAME}-Answers.pdf" in book
    assert f"/{names.NEW_INSTALLER}$(" in (flows / "desktop.yml").read_text(encoding="utf-8")
    guide = (ROOT / "docs" / "getting-started.md").read_text(encoding="utf-8")
    assert f"./{names.NEW_INSTALLER}<version>_amd64.deb" in guide
    named = re.findall(r"`(ADCS-[\w-]+?\.pdf)`", guide)
    assert named and all(n.startswith(BOOK_NAME) for n in named)
