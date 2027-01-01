"""Write docs/validation-results.md from validation/results.json: ``python -m validation.report``.

The page is for learners: it names what was compared and how well it agrees, and no formula or answer.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "validation" / "results.json"
PAGE = ROOT / "docs" / "validation-results.md"
KIND = {"tool": "computed", "simulation": "simulated", "reference": "published values",
        "second implementation": "second program", "internal": "self-check"}
AREAS = ["Constants and tables", "Teaching content", "Lessons", "Lectures", "Figures and explorers", "Graders",
         "Program", "Practice problems", "Derivations"]

HEAD = """# Validation: all results

<!-- Made by `python -m validation.report` from validation/results.json. Do not edit by hand. -->

This is the full list behind the [validation report](validation.md). It was
made on {date} with version {course} of the course or a later state of its code.
**{ok} of {n} checks agree**, with {cases:,} single comparisons.

- **How**: *computed* means that an established program computes the same
  quantity. *Simulated* means that an established simulator flies the case and
  the quantity is measured in the result. *Published values* come from an
  agency, a standard or the authors of a method. *Second program* means that no
  established tool exists, so the quantity was programmed a second time.
  *Self-check* means that numbers of the course fit each other; this is no
  independent evidence.
- **Allowed difference**: relative, if nothing else is written. *The problem's
  own* is the error that the course accepts in your answer. *Per value* is set
  for each number, mostly by the decimals that the course shows.
- **Used**: the largest difference that was found, in percent of the allowed
  one. 100 % would be the limit.

The names of the tools are explained in the
[report](validation.md#the-tools-and-their-versions).
"""


def used(x: float) -> str:
    p = 100 * x
    return "0 %" if p == 0 else "under 1 %" if p < 1 else f"{p:.0f} %"


def allowed(t: str) -> str:
    if t == "the tolerance of the problem":
        return "the problem's own"
    return t.removesuffix(" relative")


def page(data: dict) -> str:
    from adcs_academy import content
    rows = data["results"]
    out = [HEAD.format(date=data["date"], course=data["course"], ok=sum(r["ok"] for r in rows), n=len(rows),
                       cases=sum(r["cases"] for r in rows))]
    by = defaultdict(list)
    for r in rows:
        by[r["area"]].append(r)
    assert set(by) == set(AREAS), set(by) ^ set(AREAS)
    for area in AREAS:
        out.append(f"## {area}\n")
        groups = defaultdict(list)
        for r in by[area]:
            groups[r["module"] if area in ("Practice problems", "Derivations") else ""].append(r)
        for mid, rs in groups.items():
            if mid:
                out.append(f"### {area}: Module {int(mid[1:])}, {content.MODULES[mid].title}\n")
            out.append("| What | Compared with | How | Cases | Allowed difference | Used |")
            out.append("| --- | --- | --- | --- | --- | --- |")
            merged: dict = {}         # problem types of one concept with the same tool: one line
            for r in rs:
                name = f"{r['item'].split('.')[1]}: {r['title']}" if area == "Derivations" else r["title"]
                if area in ("Lessons", "Lectures"):
                    name = f"{r['item'].split()[0]}: {name}"
                # how the tool was used could give the way to an answer away
                hint = r" \([^)]*\)" if area == "Derivations" else r" \([^)]*(series|derivatives|costates)[^)]*\)"
                tool = re.sub(hint, "", r["tool"])
                key = (name + ("" if r["ok"] else " **does not agree**"), tool, KIND[r["kind"]], allowed(r["tol"]))
                cases, worst = merged.get(key, (0, 0.0))
                merged[key] = (cases + r["cases"], max(worst, r["worst"]))
            for (name, tool, kind, tol), (cases, worst) in merged.items():
                out.append(f"| {name} | {tool} | {kind} | {cases} | {tol} | {used(worst)} |")
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def main() -> None:
    PAGE.write_text(page(json.loads(RESULTS.read_text(encoding="utf-8"))), encoding="utf-8")
    print(PAGE)


if __name__ == "__main__":
    main()
