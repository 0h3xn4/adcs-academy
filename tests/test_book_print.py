"""The textbook as a printed object: no notebook wording, captions, references, tables.

Each test guards a finding of the textbook review of 2026-12-29.
"""

from __future__ import annotations

import re

import pytest

from adcs_academy import book, content
from adcs_academy.book import captions, index_terms, practice, refs


@pytest.fixture(scope="module")
def indexed_text(tmp_path_factory):
    return book.book_md(tmp_path_factory.mktemp("fig"), figures=False)


@pytest.fixture(scope="module")
def book_text(indexed_text):
    return re.sub(r"\\index\{[^}]*\}", "", indexed_text)


@pytest.fixture(scope="module")
def prose(book_text):
    """The text outside fenced code and inline code, without the front matter."""
    text = book_text[book_text.index("\\mainmatter"):]
    text = re.sub(r"^```.*?^```$", "", text, flags=re.S | re.M)
    return re.sub(r"`[^`\n]*`", "", text)


def _lesson(lesson_id: str, fig_dir, **kw) -> str:
    module = content.MODULES[lesson_id[:3]]
    index = next(i for i, les in enumerate(module.lessons) if les.id == lesson_id)
    return book.lesson_md(module, index, fig_dir, **kw)


# --- cross-references --------------------------------------------------------

def test_book_speaks_of_chapters_and_sections(prose):
    """"Lesson 2" is Section 3.2 in the book; only names of files and labs keep the old words."""
    prose = prose.replace("your Module 4 Allan", "").replace("your Module 5 lab", "")
    assert not re.findall(r"\bModules? \d.*", prose)
    assert not re.findall(r"(?<!\*\*)\bLesson \d.*", prose)
    assert not re.findall(r"\bM\d\d L\d.*", prose)
    assert not re.findall(r"\b[Tt]his lesson\b.*", prose)
    assert "See it" not in prose


def test_references_name_an_existing_section(book_text, prose):
    sections = {f"{book.chapter_number(m)}.{i + 1}"
                for m in content.MODULES.values() for i in range(len(m.lessons))}
    named = set(re.findall(r"\bSections? (\d+\.\d+)", prose))
    assert len(named) > 30 and named <= sections


def test_reference_rules():
    assert refs.for_print("Use Lesson 2 and Module 5.", 3) == "Use Section 3.2 and Chapter 5."
    assert refs.for_print("Module 5 (Lesson 2)", 3) == "Chapter 5 (Section 5.2)"
    assert refs.for_print("Modules 1–7", 1) == "Chapters 1–7"
    assert refs.for_print("| M01 L1, L3 | M07 |") == "| Sections 1.1, 1.3 | Chapter 7 |"
    assert refs.for_print("all four Module 1 lessons") == "all four sections of Chapter 1"
    for kept in ("**Lesson 2** functions", "`Lesson 2`", "```python\n# Lesson 2, Module 1\n```",
                 "your Module 4 lab"):
        assert refs.for_print(kept, 3) == kept
    assert refs.for_print(r"$\text{(Lesson 1)}$", 3) == r"$\text{(Section 3.1)}$"


def test_every_print_phrase_is_still_in_a_source_text():
    """A changed lesson must not silently bring the notebook wording back."""
    root = book.content_root()
    texts = [p.read_text(encoding="utf-8") for d in ("lessons", "projects", "docs")
             for p in (root / d).rglob("*.md")]
    # links in the docs pages lose their targets before the phrases apply
    texts = [book._REL_LINK.sub(r"\1", re.sub(r"\bModule", "Module", t)) for t in texts]
    from adcs_academy.content import worked
    import inspect
    texts.append(inspect.getsource(worked))
    joined = "\n".join(texts)
    for pattern, _new in refs._PHRASES:
        assert pattern.search(joined), pattern.pattern


# --- figures -----------------------------------------------------------------

def test_captions_describe_the_printed_picture():
    """One caption per figure, for paper: no docstring, no slider, no duplicate."""
    texts = [p.caption for entries in captions.CAPTIONS.values() for p in entries]
    assert len(texts) == len(set(texts)) >= 40
    for text in texts:
        assert not re.search(r"slider|drag|move the|default|\bSee it\b", text, re.I), text
        assert text.endswith(".") and len(text) > 30, text


def test_each_explore_figure_has_a_caption():
    """Every viz function that a printed cell calls has a caption (and no caption is unused)."""
    called = set()
    for module in content.MODULES.values():
        for lesson in module.lessons:
            src = (book.content_root() / lesson.source).read_text(encoding="utf-8")
            for cell in re.findall(r"^```python\n(.*?)^```$", src, re.S | re.M):
                for names in re.findall(r"^from adcs_academy\.viz\w* import (.+)$", cell, re.M):
                    called |= {n.strip() for n in names.split(",")} if "workspace" not in \
                        book._WORKSPACE_CONSTANT.sub("", cell) else set()
    drawn = {n for n in captions.CAPTIONS if not re.fullmatch(r"m\d\d\.L\d", n)}
    assert drawn == called


def test_a_missing_caption_stops_the_build(tmp_path, monkeypatch):
    monkeypatch.delitem(captions.CAPTIONS, "double_cover")
    with pytest.raises(KeyError, match="double_cover"):
        _lesson("m01.L3", tmp_path)


def test_program_output_is_printed_under_the_program(tmp_path):
    """A cell without a figure shows its output; a figure without an explorer is drawn."""
    text = _lesson("m03.L2", tmp_path)
    assert re.search(r"```\n\n\\needspace\{\d+\\baselineskip\}\n\nOutput:\n\n```text\nacos: i = ", text)
    lqr = _lesson("m07.L3", tmp_path)
    assert f"![{captions.CAPTIONS['m07.L3'][0].caption}](fig/" in lqr
    assert "sliders" not in lqr


def test_atmosphere_figure_needs_no_workspace(tmp_path):
    """The table of the workspace header comes from the stub."""
    assert "](fig/m04-L3-" in _lesson("m04.L3", tmp_path)


# --- text blocks ---------------------------------------------------------------

def test_practice_note_follows_the_whole_goal(book_text):
    """A goal over two lines keeps its words together."""
    notes = re.findall(r"^(.*)\*\((?:practice|tested in)[^\n]*$\n?(.*)$", book_text, re.M)
    assert len(notes) > 80
    for before, after in notes:
        assert before.rstrip().endswith("."), before
        assert not after.startswith("   "), after


def test_later_check_and_derive_cells_are_boxes(book_text):
    assert not re.search(r"^```python\n(?:#[^\n]*\n)*(?:check|derive)\(", book_text, re.M)


def test_class_contract_is_printed(book_text):
    start = book_text.index("class PID:")
    listing = book_text[start:book_text.index("```", start)]
    assert "def update(self, r, y):" in listing and "def reset(self):" in listing
    assert "raise" not in listing


def test_worked_rounds_stay_with_their_label(book_text):
    rounds = book_text.count("\n**Worked ")
    assert len(re.findall(r"^\\needspace\{\d+\\baselineskip\}\n\n:::: check\n(?:::: exercise\n)?"
                          r"\*\*Worked ", book_text, re.M)) == rounds > 5


def test_table_columns_follow_their_contents():
    md = "| A | B |\n| --- | --- |\n| X | " + "long text " * 20 + "|\n"
    rule = book.table_widths(md).split("\n")[1]
    a, b = (len(c) for c in rule.strip("|").split("|"))
    assert a < b / 10
    assert book.table_widths("no table") == "no table"


def test_appendix_has_no_repository_instructions(book_text):
    appendix = book_text[book_text.index("\\appendix"):]
    assert "Missing a term?" not in appendix and "conventions.md" not in appendix


# --- index -----------------------------------------------------------------------

def test_index_leads_to_the_main_ideas(indexed_text):
    """Each main idea has an entry, but only where a section treats it."""
    entries = re.findall(r"\\index\{([^}]*)\}", indexed_text)
    texts = [e.rpartition("@")[2] for e in entries]
    for term in ("quaternion", "Euler angles", "gimbal lock", "Kalman filter",
                 "Kepler's equation", "reaction wheel", "inertia matrix"):
        assert 1 <= texts.count(term) <= 10, term
    missing = {t for t in book.main_index_terms() if t not in texts}
    assert not missing, "remove from index_terms.py or widen the pattern"
    assert not {t for t in texts if t in index_terms.PLAIN_WORDS}


# --- practice problems ------------------------------------------------------------

def test_no_problem_is_printed_twice():
    prompts = [ex.problem.prompt for m in content.MODULES.values() for ex in book.exercises(m)]
    for mid in content.MODULES:
        cp = practice.chapter(mid)
        items = list(cp.entry) + list(cp.review)
        for groups in cp.cells.values():
            for cell in groups:
                items += [it for it in cell if isinstance(it, practice.Item)]
        prompts += [it.problem.prompt for it in items]
    twice = {p for p in prompts if prompts.count(p) > 1}
    assert not twice


def test_entry_tests_ask_for_no_own_results():
    """The entry test comes before the chapter: there is no "your D2 result" yet."""
    for mid in content.MODULES:
        for it in practice.chapter(mid).entry:
            assert not re.search(r"\byour\b[^.]*\bD\d", it.problem.prompt), it.problem.prompt
