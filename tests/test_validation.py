"""The validation (validation/, docs/validation.md) covers the whole course and its page is current.

The comparison itself needs the reference tools and runs in validation.yml.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from adcs_academy.content import MODULES
from validation import report

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "validation" / "results.json").read_text(encoding="utf-8"))


def _items(area):
    return {(r["module"], r["item"]) for r in DATA["results"] if r["area"] == area}


def test_every_problem_type_and_derivation_is_validated():
    """After a new problem or derivation: write its check in validation/, run
    ``python -m validation.run -j 4 -o validation/results.json`` and ``python -m validation.report``."""
    assert _items("Practice problems") == {
        (m.id, g.__name__) for m in MODULES.values() for c in m.concepts.values() for g in c.generators}
    assert _items("Derivations") == {(m.id, d) for m in MODULES.values() for d in m.derivations}


def test_all_checks_agree():
    assert [r["item"] for r in DATA["results"] if not r["ok"] or not r["cases"] or r["worst"] > 1] == []


def test_results_page_is_made_from_the_results():
    assert report.PAGE.read_text(encoding="utf-8") == report.page(DATA)


def test_report_states_the_numbers_of_the_results():
    n, cases = len(DATA["results"]), sum(r["cases"] for r in DATA["results"])
    for name in ("README.md", "docs/validation.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert f"{n} checks" in text, name
        assert f"more than {cases // 1000},000" in text, name
    text = (ROOT / "docs" / "validation.md").read_text(encoding="utf-8")
    problems = len(_items("Practice problems"))
    assert f"all {problems} problem types" in text and f"all {len(_items('Derivations'))}," in text


def test_pages_for_learners_show_no_derivation_result():
    def plain(s):
        return re.sub(r"[\s*()\[\]_]|\*\*|\^", "", s).lower()
    pages = plain("".join((ROOT / "docs" / f).read_text(encoding="utf-8")
                          for f in ("validation.md", "validation-results.md")))
    for m in MODULES.values():
        for d in m.derivations.values():
            target = plain(d.target)
            assert len(target) < 6 or target not in pages, d.id
