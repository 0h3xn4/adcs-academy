"""The guides for learners: links that work, and lists that match the course.

Beginners start on GitHub or in the course folder of the desktop app, so a
dead link or a missing lesson there stops them.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

from adcs_academy.app.lectures import HARDWARE_VIDEOS
from adcs_academy.app.updates import REPO
from adcs_academy.book.cover import URL
from adcs_academy.content import MODULES
from adcs_academy.course import course_files
from adcs_academy.paths import repo_root

ROOT = repo_root()
SKIP_DIRS = {".venv", "build", "node_modules", "notebooks", "workspace", "progress"}
MEDIA = f"https://github.com/{REPO}/raw/main/videos/"


def _pages() -> list[Path]:
    out = []
    for path in ROOT.rglob("*.md"):
        rel = path.relative_to(ROOT)
        # course-v1 is retired and says that its links are broken. In
        # projects/, only the briefs belong to the course, not projects/mXX/.
        if (rel.parts[0] in SKIP_DIRS or "course-v1" in rel.parts or "node_modules" in rel.parts
                or (rel.parts[0] == "projects" and len(rel.parts) > 2)):
            continue
        out.append(path)
    return sorted(out)


def _without_code(text: str) -> str:
    text = re.sub(r"^( *)```.*?^\1```", "", text, flags=re.M | re.S)
    return re.sub(r"`[^`\n]*`", "`x`", text)


def _links(text: str) -> list[str]:
    text = _without_code(text)
    return (re.findall(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", text)
            + re.findall(r"<(?:img|a)\b[^>]*?\b(?:src|href)=\"([^\"]+)\"", text))


def _anchors(text: str) -> set[str]:
    """Heading anchors as GitHub makes them."""
    seen: dict[str, int] = {}
    out = set()
    text = re.sub(r"^( *)```.*?^\1```", "", text, flags=re.M | re.S)
    for heading in re.findall(r"^#{1,6} +(.+?) *#*$", text, flags=re.M):
        heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
        slug = re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        out.add(f"{slug}-{n}" if n else slug)
    return out


def _broken(page: Path, allowed: set[str] | None = None) -> list[str]:
    """Local links of a page that lead nowhere. With ``allowed``, a link must
    also stay inside these files (paths relative to the root)."""
    bad = []
    for link in _links(page.read_text(encoding="utf-8")):
        if re.match(r"[a-z][a-z0-9+.-]*:|//", link):
            continue
        rel, _, anchor = link.partition("#")
        target = (page.parent / rel).resolve() if rel else page
        if not target.exists() or not target.is_relative_to(ROOT):
            bad.append(link)
            continue
        if allowed is not None and target.relative_to(ROOT).as_posix() not in allowed:
            bad.append(f"{link} (not in the course folder of the desktop app)")
        elif anchor and target.suffix == ".md" and (
                anchor not in _anchors(target.read_text(encoding="utf-8"))):
            bad.append(f"{link} (no such heading)")
    return bad


@pytest.mark.parametrize("page", _pages(), ids=lambda p: p.relative_to(ROOT).as_posix())
def test_local_links_work(page):
    assert _broken(page) == []


def test_links_work_in_the_desktop_course_folder():
    """The desktop app copies only the course files. Their links must not lead
    to a part of the repository that is missing there."""
    files = set(course_files(ROOT))
    bad = {f: b for f in sorted(files) if f.endswith(".md") if (b := _broken(ROOT / f, files))}
    assert bad == {}


def test_link_check_finds_broken_links(tmp_path, monkeypatch):
    monkeypatch.setitem(_broken.__globals__, "ROOT", tmp_path)
    (tmp_path / "b.md").write_text("# One: two\n\n# One: two\n", encoding="utf-8")
    page = tmp_path / "a.md"
    page.write_text("[1](b.md#one-two) [2](b.md#one-two-1) [3](b.md#three) [4](c.md)\n"
                    "`[5](no.md)`\n```\n[6](no.md)\n```\n<img src=\"x.png\">\n", encoding="utf-8")
    assert _broken(page) == ["b.md#three (no such heading)", "c.md", "x.png"]


def test_lesson_list_has_every_lesson_and_video():
    text = (ROOT / "lessons" / "README.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| \[(\d+)\. (.+?)\]\((m\d\d)/(L\d+)_\w+\.md\) \| (.+?) \| "
                      r"\[video\]\((\S+?)\) \|$", text, flags=re.M)
    want = [(str(n), lesson.title, mid, f"L{n}", f"{MEDIA}{mid}-L{n}.mp4")
            for mid, mod in MODULES.items() for n, lesson in enumerate(mod.lessons, 1)]
    assert [(r[0], r[1], r[2], r[3], r[5]) for r in rows] == want
    for num, _, mid, lid, work, _ in rows:
        page = next((ROOT / "lessons" / mid).glob(f"{lid}_*.md")).read_text(encoding="utf-8")
        assert f"**Work:** {work} ·" in page, f"{mid}.L{num}: work time"
    for mod in MODULES.values():
        assert f"## Module {int(mod.id[1:])}: {mod.title}\n" in text


def test_project_and_lab_lists_are_complete():
    for folder in ("projects", "labs"):
        text = (ROOT / folder / "README.md").read_text(encoding="utf-8")
        for page in sorted((ROOT / folder).glob("m*.md")):
            assert f"({page.name})" in text, f"{folder}/README.md does not list {page.name}"
    labs = (ROOT / "labs" / "README.md").read_text(encoding="utf-8")
    assert all(f"{MEDIA}h01-L{n}.mp4" in labs for n in HARDWARE_VIDEOS)


def test_commands_page_lists_every_command(capsys):
    from adcs_academy.cli import main
    with pytest.raises(SystemExit):
        main(["--help"])
    commands = re.search(r"\{([\w,\-]+)\}", capsys.readouterr().out).group(1).split(",")
    page = (ROOT / "docs" / "commands.md").read_text(encoding="utf-8")
    listed = set(re.findall(r"`adcs-academy ([\w\-]+)", page))
    assert listed == set(commands)


def test_front_page_numbers_match_the_course():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    lessons = sum(len(m.lessons) for m in MODULES.values())
    concepts = len({c for m in MODULES.values() for c in m.concepts})
    derivations = sum(len(m.derivations) for m in MODULES.values())
    questions = sum(len(m.interview) for m in MODULES.values())
    weeks = sum(m.weeks for m in MODULES.values())
    for part in (f"{lessons} lessons", f"{concepts} concepts", f"{derivations} derivations",
                 f"{len(MODULES)} portfolio projects", f"{questions} interview questions",
                 f"about {weeks} weeks"):
        assert part in text, part


def test_no_file_uses_the_old_address_of_the_repository():
    """Renamed in December 2026. GitHub forwards the old address only until
    somebody creates a repository with the old name."""
    old = "0h3xn4/" + "adcs-gnc-self-study"
    files = subprocess.run(["git", "ls-files", "-z", "--", ".", ":!videos/*.mp4"], cwd=ROOT, capture_output=True, check=True)
    names = [n for n in files.stdout.decode().split("\0") if n]
    assert names
    bad = [n for n in names if (ROOT / n).is_file() and old.encode() in (ROOT / n).read_bytes()]
    assert not bad, bad
    assert URL == f"github.com/{REPO}"


# ---- sources and disclaimers (owner, 2026-12-27: state all sources clearly, disclaim everything)

def _source_ids(text: str) -> set[str]:
    """arXiv, NASA NTRS and DOI numbers in a text."""
    return (set(re.findall(r"(?i)(?:arxiv[: ]*|arxiv\.org/(?:abs|pdf)/)(\d{4}\.\d{4,5})", text))
            | set(re.findall(r"(?:ntrs\.nasa\.gov/(?:api/)?citations/|NTRS[ :]*)(\d{11})", text))
            | set(re.findall(r"doi\.org/([^\s)\]]+)", text)))


def _sources_page() -> str:
    return (ROOT / "docs" / "sources.md").read_text(encoding="utf-8")


def test_sources_page_has_every_paper_that_the_course_cites():
    known = _source_ids(_sources_page())
    assert len(known) > 70
    missing = {}
    for folder in ("lessons", "labs", "projects", "hardware", "docs", "sources", "lectures",
                   "adcs_academy/content", "graders"):
        for path in sorted((ROOT / folder).rglob("*")):
            rel = path.relative_to(ROOT)
            if (path.suffix not in (".md", ".py") or "build" in rel.parts
                    or (rel.parts[0] == "projects" and len(rel.parts) > 2)):
                continue
            if new := _source_ids(path.read_text(encoding="utf-8")) - known:
                missing[rel.as_posix()] = new
    assert missing == {}, "add the full reference to docs/sources.md"


def test_sources_page_has_every_source_of_the_videos():
    """videos/SOURCES.md has the short names of the screen, docs/sources.md
    has the same references once, with links that are easy to tap."""
    def plain(text: str) -> str:
        return re.sub(r"\[[^\]]+\]\((https?://[^)]+)\)", r"\1", text)
    page = {line[2:] for line in plain(_sources_page()).splitlines() if line.startswith("- ")}
    videos = [line.split("**: ", 1)[1] for line in
              (ROOT / "videos" / "SOURCES.md").read_text(encoding="utf-8").splitlines()
              if line.startswith("- **")]
    assert len(videos) > 90
    assert set(videos) - page == set()


def test_sources_page_names_the_software_that_the_course_ships():
    import tomllib
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    names = {re.match(r"[\w-]+", d)[0] for d in project["dependencies"]}
    shown = {"control": "python-control", "ziglang": "zig"}
    page = _sources_page().lower()
    assert {n for n in names if shown.get(n, n) not in page} == set()


@pytest.mark.parametrize("page", ["README.md", "docs/README.md", "docs/faq.md", "lessons/README.md",
                                  "labs/README.md", "projects/README.md", "hardware/README.md",
                                  "videos/README.md"])
def test_start_pages_lead_to_sources_and_disclaimer(page):
    links = {link.partition("#")[0].rsplit("/", 1)[-1]
             for link in _links((ROOT / page).read_text(encoding="utf-8"))}
    assert "disclaimer.md" in links
    assert "sources.md" in links or page == "labs/README.md"


def test_every_lab_has_the_disclaimer_in_its_safety_section():
    for lab in sorted((ROOT / "labs").glob("m*.md")):
        safety = lab.read_text(encoding="utf-8").split("\n## Safety", 1)[1].split("\n## ", 1)[0]
        assert "(../docs/disclaimer.md)" in safety, lab.name


def test_the_front_page_states_the_disclaimer_itself():
    text = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split("\n## Disclaimer\n")[1].split())
    for words in ("for learning only", "without any warranty", "at your own risk",
                  "have not checked, approved or endorsed", "Drone project", "not legal advice"):
        assert words in text
