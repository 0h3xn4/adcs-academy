"""Course references -> book references.

The lessons say "Module 3", "Lesson 2" and "the See it cell". The book has
chapters, numbered sections and other headings, so the text is adapted for
print. Code, math and command names stay as they are, and so do the bold
"**Lesson 2** functions": that is the heading in the workspace file.
"""

from __future__ import annotations

import re

# Notebook wording -> print wording (any white space matches a line break).
_PHRASES = [(re.compile(re.escape(a).replace(r"\ ", r"\s+")), b) for a, b in [
    ("Run the cell in *See it* to see what", "See in *Explore* what"),
    ("For tiny angles, look again at the small-angle cell in Lesson 1",
     "For tiny angles, look again at the small-angle table in Lesson 1"),
    ("From the Lesson 4 \"See it\" cell", "From *Experiment with your own code* in Lesson 4"),
    ("(`P` in its \"See it\" cell)", "(`P` in its *Experiment with your own code*)"),
    ("the \"See it\" plot below", "the *Explore* figure below"),
    ("The \"See it\" cell shows this sensitivity", "The *Explore* figure shows this sensitivity"),
    ("Run this cell: it takes", "This program takes"),
    ("This cell recovers", "This program recovers"),
    ("and test it in the same cell", "and test it with the same program"),
    ("the cell below shows", "the program below shows"),
    ("you run the cell", "you run the program"),
    ("The cell compiles", "The program compiles"),
    ("lesson of this module", "section of this chapter"),
    ("matrix of the lesson", "matrix of the section"),
    ("subject of the module project", "subject of the chapter project"),
    ("Several definitions exist; see conventions.md", "Several definitions exist; see the appendix *Conventions*"),
    ("names the lesson section that teaches each one", "names the section that teaches each one"),
    ("It does not explain them: read the lesson.", "It does not explain them: read the section."),
    ("used in the lessons, labs and project briefs", "used in this book and in the labs"),
    ("method works is in its lesson and", "method works is in its section and"),
    ("For sign and frame conventions, see conventions.md.",
     "For sign and frame conventions, see the appendix *Conventions*."),
    ("All other sources: list of all sources. The rules for them: sources policy.",
     "All other sources, with links: `docs/sources.md` in the course repository."),
    ("Missing a term? Add it when it first appears in a lesson, lab or brief.", ""),
]]

_SP = r"(?:\s+|~)"
_RULES = [
    # "all four Module 1 lessons pass" -> "all four sections of Chapter 1 pass"
    (re.compile(rf"\bModule{_SP}(\d+){_SP}lessons\b"), r"sections of Chapter \1"),
    (re.compile(r"\b(this|This|next)(\s+)module\b"), r"\1\2chapter"),
    # "Module 1, D6" is a derivation id: "Chapter 1, D6"; the drone labs keep their names
    (re.compile(rf"\bModule{_SP}(\d+)(?!{_SP}(?:drone\s+)?lab\b|{_SP}Allan\b|\d)"), r"Chapter \1"),
    (re.compile(rf"\bModules{_SP}(\d+)"), r"Chapters \1"),
]
_TABLE_LESSONS = re.compile(r"\bM(\d\d) L(\d)((?:, L\d)*)")
_TABLE_MODULE = re.compile(r"\bM(\d\d)\b(?!\.)")
_LESSON = re.compile(rf"(?<!\*\*)\bLesson{_SP}(\d+)\b(?!\*\*)")
_THIS_LESSON = re.compile(r"\b(this|This)(\s+)lesson\b")
_MATH_REF = re.compile(r"(\\text\{\(?)(Module|Lesson) (\d+)")
_CHAPTER_LESSON = re.compile(rf"\bChapter (\d+) \(Lesson{_SP}(\d+)\b")

# Not text: fenced code, display and inline math, inline code, raw LaTeX, link targets.
_KEEP = re.compile(r"(^```.*?^```$|\$\$.*?\$\$|\$[^$\n]+?\$|`[^`\n]*`|\]\([^)]*\))",
                   re.S | re.M)


def _table_lessons(m: re.Match) -> str:
    ch = int(m[1])
    nums = [m[2], *re.findall(r"\d", m[3])]
    secs = ", ".join(f"{ch}.{n}" for n in nums)
    return f"Section{'s' if len(nums) > 1 else ''} {secs}"


def for_print(md: str, chapter: int | None = None) -> str:
    """Markdown of a lesson, project or appendix with the book's own references.

    ``chapter`` turns "Lesson 2" into "Section <chapter>.2".
    """
    for pat, new in _PHRASES:
        md = pat.sub(lambda _m, new=new: new, md)
    parts = _KEEP.split(md)
    for i in range(0, len(parts), 2):
        text = parts[i]
        text = _TABLE_LESSONS.sub(_table_lessons, text)
        text = _TABLE_MODULE.sub(lambda m: f"Chapter {int(m[1])}", text)
        for pat, new in _RULES:
            text = pat.sub(new, text)
        text = _CHAPTER_LESSON.sub(r"Chapter \1 (Section \1.\2", text)
        if chapter:
            text = _LESSON.sub(rf"Section {chapter}.\1", text)
        parts[i] = _THIS_LESSON.sub(r"\1\2section", text)
    if chapter:
        for i in range(1, len(parts), 2):         # words inside a formula
            if parts[i].startswith("$"):
                parts[i] = _MATH_REF.sub(
                    lambda m: m[1] + (f"Chapter {m[3]}" if m[2] == "Module"
                                      else f"Section {chapter}.{m[3]}"), parts[i])
    return "".join(parts)
