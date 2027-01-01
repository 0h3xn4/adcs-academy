"""How one validation check works: the course's number next to the number of a trusted tool.

SPOILER WARNING: the files in this folder compute answers of the course's
problems and derivations with other programs. Do not read them while you study.

A check never uses the course's formula. For a practice problem it reads the
printed text, as a learner does, and computes the answer with another program.
"""

from __future__ import annotations

import re
import time
import traceback
from dataclasses import asdict, dataclass, field

import numpy as np

# What kind of evidence a check gives. The report explains these words.
TOOL = "tool"                 # an established program computes the same quantity
SIMULATION = "simulation"     # an established simulator flies the case; the quantity is measured
REFERENCE = "reference"       # published numbers (a standard, an agency, test data of the authors)
REIMPLEMENTED = "second implementation"  # no tool exists: written again from the specification
INTERNAL = "internal"         # the course's own numbers fit each other: no independent evidence


PER_VALUE = "per value"       # the check sets it, e.g. from the decimals of a printed number


@dataclass
class Result:
    area: str
    module: str
    item: str
    title: str
    tool: str
    kind: str
    cases: int = 0
    worst: float = 0.0        # largest difference, as a fraction of the tolerance
    diff: float = 0.0         # largest relative difference
    tol: str = ""
    ok: bool = True
    note: str = ""
    seconds: float = 0.0
    failures: list = field(default_factory=list)

    def dict(self):
        return asdict(self)


NUM = r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?"


class Text:
    """Numbers out of the printed text of a problem."""

    def __init__(self, text: str):
        self.text = text

    def __contains__(self, word):
        return word in self.text

    def num(self, pattern: str, k: int = 1) -> float:
        """The number at ``#`` in the pattern (a regular expression), e.g. ``e = #``."""
        m = re.search(pattern.replace("#", f"({NUM})"), self.text)
        if not m:
            raise ValueError(f"no match for {pattern!r} in: {self.text}")
        return float(m.group(k))

    def nums(self, pattern: str) -> list[float]:
        m = re.search(pattern.replace("#", f"({NUM})"), self.text, re.S)
        if not m:
            raise ValueError(f"no match for {pattern!r} in: {self.text}")
        return [float(x) for x in m.groups()]

    def vec(self, before: str) -> np.ndarray:
        """The bracketed list after ``before``."""
        m = re.search(before + r"\s*\(?\[([^\[\]]*)\]", self.text)
        if not m:
            raise ValueError(f"no vector after {before!r} in: {self.text}")
        return np.array([float(x) for x in re.findall(NUM, m.group(1))])

    def mat(self, k: int = 0) -> np.ndarray:
        """The k-th printed matrix (rows ``  [+1.0, -2.0]`` under each other)."""
        blocks, cur = [], []
        for line in self.text.split("\n") + [""]:
            if line.startswith("  ["):
                cur.append([float(x) for x in re.findall(NUM, line)])
            elif cur:
                blocks.append(np.array(cur))
                cur = []
        return blocks[k]


def compare(course, tool, atol, rtol, period=None, sign_free=False):
    """(largest |difference| / tolerance, largest relative difference)."""
    a, b = np.atleast_1d(np.asarray(course, float)), np.atleast_1d(np.asarray(tool, float))
    if a.shape != b.shape:
        raise ValueError(f"shape {a.shape} against {b.shape}")
    if sign_free and np.sum(np.abs(a + b)) < np.sum(np.abs(a - b)):
        b = -b
    d = np.abs(a - b)
    if period:
        d = np.abs((a - b + period / 2) % period - period / 2)
    if not np.all(np.isfinite(d)):
        return float("inf"), float("inf")
    tol = np.maximum(atol + rtol * np.abs(b), 1e-300)
    scale = np.maximum(np.max(np.abs(b)), 1e-12)
    return float(np.max(d / tol)), float(np.max(d) / scale)


def allowed(atol, rtol):
    return f"{rtol:g} relative" if rtol else f"{atol:g} absolute"


class Registry:
    def __init__(self):
        self.checks = []          # (area, module, item, title, tool, kind, function)
        self.drills = {}          # generator name -> spec
        self.derivs = {}

    # -- practice problems -----------------------------------------------------
    def drill(self, module, name, tool, *, kind=TOOL, n=20, rtol=1e-6, atol=1e-9, accept=False,
              note=""):
        """Register ``f(Text) -> number(s)``. ``accept``: compare with the tolerance that the
        course gives the learner (the text prints rounded numbers, or the tool models more)."""
        def deco(f):
            self.drills[(module, name)] = dict(f=f, tool=tool, kind=kind, n=n, rtol=rtol,
                                               atol=atol, accept=accept, note=note)
            return f
        return deco

    # -- derivation targets ----------------------------------------------------
    def deriv(self, item, tool, *, kind=TOOL, n=12, rtol=1e-6, atol=1e-9, note="", points=None):
        """Register ``f(**symbols) -> number`` for one derivation."""
        def deco(f):
            self.derivs[item] = dict(f=f, tool=tool, kind=kind, n=n, rtol=rtol, atol=atol,
                                     note=note, points=points)
            return f
        return deco

    # -- anything else ---------------------------------------------------------
    def check(self, area, module, item, title, tool, *, kind=TOOL, rtol=1e-6, atol=1e-9, note=""):
        """Register a generator that yields ``(course, tool)`` or ``(course, tool, atol, rtol)``."""
        def deco(f):
            self.checks.append(dict(area=area, module=module, item=item, title=title, tool=tool,
                                    kind=kind, f=f, rtol=rtol, atol=atol, note=note))
            return f
        return deco


REG = Registry()


def _run(res: Result, pairs, atol, rtol, **kw) -> Result:
    start = time.perf_counter()
    try:
        for label, course, tool, *t in pairs:
            a, r = t if t else (atol, rtol)
            if t:
                res.tol = PER_VALUE
            worst, diff = compare(course, tool, a, r, **kw)
            res.cases += 1
            res.worst, res.diff = max(res.worst, worst), max(res.diff, diff)
            if worst > 1:
                res.ok = False
                if len(res.failures) < 3:
                    res.failures.append(f"{label}: course {np.asarray(course).tolist()}, "
                                        f"tool {np.asarray(tool).tolist()}")
    except Exception:  # noqa: BLE001 - a broken check is a failed check, with its reason
        res.ok = False
        res.failures.append(traceback.format_exc(limit=-3))
    if not res.cases:
        res.ok = False
        res.failures.append("no cases were compared")
    res.seconds = round(time.perf_counter() - start, 2)
    return res


def run_drills(only=None):
    from adcs_academy import content
    for m in content.MODULES.values():
        for c in m.concepts.values():
            for g in c.generators:
                name = g.__name__
                if only and not only(m.id, name):
                    continue
                spec = REG.drills.get((m.id, name))
                res = Result("Practice problems", m.id, name, c.title, "", "")
                if spec is None:
                    res.ok, res.failures = False, ["no check is written for this problem type"]
                    yield res
                    continue
                res.tool, res.kind, res.note = spec["tool"], spec["kind"], spec["note"]
                res.tol = ("the tolerance of the problem" if spec["accept"]
                           else allowed(spec["atol"], spec["rtol"]))

                def pairs(spec=spec, g=g):
                    for seed in range(spec["n"]):
                        p = g(np.random.default_rng(1000 + seed))
                        t = ((p.atol, p.rtol) if spec["accept"] else (spec["atol"], spec["rtol"]))
                        kw.update(period=p.period, sign_free=p.sign_ambiguous)
                        yield p.prompt, p.answer, spec["f"](Text(p.prompt)), *t
                kw: dict = {}
                yield _run_kw(res, pairs(), kw)


def _run_kw(res, pairs, kw):
    """Like _run, with the period and the sign rule of each problem."""
    start = time.perf_counter()
    try:
        for label, course, tool, atol, rtol in pairs:
            worst, diff = compare(course, tool, atol, rtol, **kw)
            res.cases += 1
            res.worst, res.diff = max(res.worst, worst), max(res.diff, diff)
            if worst > 1:
                res.ok = False
                if len(res.failures) < 3:
                    res.failures.append(f"{label}\n  course {np.asarray(course).tolist()}, "
                                        f"tool {np.asarray(tool).tolist()}")
    except Exception:  # noqa: BLE001
        res.ok = False
        res.failures.append(traceback.format_exc(limit=-3))
    res.seconds = round(time.perf_counter() - start, 2)
    return res


def run_derivs(only=None):
    import sympy as sp
    from adcs_academy import content, derive as _  # noqa: F401
    import importlib
    parse = importlib.import_module("adcs_academy.derive")._parse
    for m in content.MODULES.values():
        for d in m.derivations.values():
            if only and not only(m.id, d.id):
                continue
            spec = REG.derivs.get(d.id)
            res = Result("Derivations", m.id, d.id, content.lesson(d.lesson).title, "", "")
            if spec is None:
                res.ok, res.failures = False, ["no check is written for this derivation"]
                yield res
                continue
            res.tool, res.kind, res.note = spec["tool"], spec["kind"], spec["note"]
            res.tol = allowed(spec["atol"], spec["rtol"])
            target = sp.lambdify([sp.Symbol(s, real=True) for s in d.symbols],
                                 parse(d.target, d.symbols), "math")

            def pairs(spec=spec, d=d, target=target):
                rng = np.random.default_rng(7)
                for _ in range(spec["n"]):
                    point = (spec["points"] or d.sampler)(rng)
                    point = {k: float(point.get(k, 0.0)) for k in d.symbols}
                    yield str(point), target(*point.values()), spec["f"](**point)
            yield _run(res, pairs(), spec["atol"], spec["rtol"])


def run_checks(only=None):
    for c in REG.checks:
        if only and not only(c["module"], c["item"]):
            continue
        res = Result(c["area"], c["module"], c["item"], c["title"], c["tool"], c["kind"],
                     note=c["note"], tol=allowed(c["atol"], c["rtol"]))
        yield _run(res, ((str(i), *t) for i, t in enumerate(c["f"]())), c["atol"], c["rtol"])
