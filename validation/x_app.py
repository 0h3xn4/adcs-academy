"""What the program does around the content: reading answers, checking derivations, exams, reviews, frames.
SPOILER WARNING: see core.py."""

import binascii
import datetime as dt
import subprocess
import tempfile
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

from validation.core import REFERENCE, REG, REIMPLEMENTED
from validation.tools import r_eval

ROOT = Path(__file__).resolve().parent.parent


def check(item, title, tool, *, module="app", **kw):
    return REG.check("Program", module, item, title, tool, **kw)


TYPED = {                      # what people type -> the same in R
    "0.5": "0.5", "-1.5e-3": "-1.5e-3", "+2": "2", ".25": ".25", "sqrt(2)/2": "sqrt(2)/2", "pi/3": "pi/3", "2*pi": "2*pi",
    "-pi/4+1": "-pi/4+1", "30 deg": "30*pi/180", "12.5deg": "12.5*pi/180", "cos(60 deg)": "cos(60*pi/180)",
    "atan2(-1, -1)": None, "atan(1)*4": "atan(1)*4", "exp(-1)": "exp(-1)", "log(10)": "log(10)", "2**10": "2^10",
    "1/3-1/7": "1/3 - 1/7", "asin(0.3)": "asin(0.3)", "acos(-0.3)": "acos(-0.3)", "3.986e14/7e6**2": "3.986e14/7e6^2",
    "sqrt(3.986004418e14/6778137)": "sqrt(3.986004418e14/6778137)", "tan(0.2)**2": "tan(0.2)^2"}


@check("typed-answers", "Typed answers mean what they say", "R", rtol=1e-14, atol=1e-300)
def _():
    from adcs_academy import answers
    ours = [answers.parse(a)[0] for a, r in TYPED.items() if r]
    yield from zip(ours, r_eval("c(" + ",".join(r for r in TYPED.values() if r) + ")"))
    yield answers.parse("[1, 2; 3]"), [1, 2, 3]
    yield answers.parse("0.1 0.2 -0.3"), [0.1, 0.2, -0.3]


@check("tolerance", "The accepted error is exactly the announced one", "Python decimal arithmetic")
def _():
    """Just inside and just outside of the band, for many sizes of the answer."""
    from adcs_academy import answers
    rng = np.random.default_rng(1)
    for _ in range(400):
        x, rtol, atol = float(rng.normal() * 10.0 ** rng.integers(-9, 9)), 2e-3, float(rng.choice([0, 1e-3]))
        x = float(f"{x:.6g}")
        edge = Decimal(repr(rtol)) * abs(Decimal(repr(x))) + Decimal(repr(atol))
        for f, want in ((Decimal("0.999"), True), (Decimal("1.001"), False)):
            for s in (1, -1):
                y = np.array([float(Decimal(repr(x)) + s * f * edge)])
                yield float(answers.matches(y, x, atol, rtol)), float(want)
    yield float(answers.matches(np.array([-179.9]), 180.0, 0, 2e-3, period=360)), 1.0
    yield float(answers.matches(np.array([-179.0]), 180.0, 0, 2e-3, period=360)), 0.0


def expression(text, names):
    import sympy as sp
    import symengine as se
    return se.sympify(sp.sympify(text, {n: sp.Symbol(n) for n in names}))


def numeric(text, names, point):
    """Value with SymEngine and 50 digits."""
    import symengine as se
    values = {se.Symbol(n): se.RealMPFR(repr(float(point.get(n, 0.0))), 170) for n in names}
    return complex(expression(text, names).subs(values).n(170))


@check("derivation-checker", "The derivation checker accepts equal forms and rejects wrong ones", "SymEngine", module="all")
def _():
    """Each target in other forms (must pass) and with typical mistakes (must fail).

    Whether two forms are equal is decided by SymEngine with 50 digits, not by the course.
    """
    import sympy as sp
    import symengine as se

    from adcs_academy import content, derive
    for mod in content.MODULES.values():
        for d in mod.derivations.values():
            e = expression(d.target, d.symbols)
            s = sp.sympify(d.target, {n: sp.Symbol(n) for n in d.symbols})
            x = se.Symbol(d.symbols[0])
            same = [str(e), str(se.expand(e)), f"({d.target})*1", f"0 + ({d.target})", str(sp.together(s)),
                    f"({d.target} + {x}) - {x}"]
            wrong = [f"-({d.target})", f"2*({d.target})", f"({d.target})/2", f"({d.target})*1001/1000", f"({d.target}) + 1", "0"]
            wrong += [str(e.subs({v: 2 * v})) for v in e.free_symbols]
            rng = np.random.default_rng(3)
            pts = [d.sampler(rng) for _ in range(6)] if d.sampler else [{n: rng.uniform(0.2, 1.1) for n in d.symbols} for _ in range(6)]
            true = [numeric(d.target, d.symbols, p) for p in pts]
            for text in same + wrong:
                equal = all(abs(numeric(text, d.symbols, p) - t) <= 1e-9 + 1e-9 * abs(t) for p, t in zip(pts, true))
                assert equal or text not in same, (d.id, "an equal form is not equal")
                yield float(derive.is_correct(d.id, text)), float(equal)


@check("exam-score", "Exam score: one decimal, halves up", "Python decimal arithmetic")
def _():
    from adcs_academy import exam
    for most in (20, 18, 16, 14):
        for p in range(most + 1):
            q = (Decimal(10 * p) / Decimal(most)).quantize(Decimal("0.1"), ROUND_HALF_UP)
            yield exam.score_of(p, most), float(q)


@check("exam-guessing", "Somebody who only guesses cannot pass the exam", "R (binomial distribution)", rtol=0.08, atol=0.02)
def _():
    """True or false by chance, no answer to the rest: mean points per set and the best possible score."""
    from adcs_academy import content, exam, state
    rng = np.random.default_rng(11)
    points, best = [], 0.0
    for m in content.MODULES:
        for seed in range(12):
            qs = exam.build(m, st=state._empty(), seed=seed)
            sets = [q for q in qs if q.kind == "check"]
            points += [exam.grade(q, "".join(rng.choice(["T", "F"], len(q.statements)))) for q in sets for _ in range(20)]
            best = max(best, exam.score_of(sum(exam.POINTS for _ in sets), exam.POINTS * len(qs)))
    n, full = exam.STATEMENTS, exam.POINTS
    yield np.mean(points), r_eval(f"sum(pmax({full} - 0:{n}, 0) * dbinom(0:{n}, {n}, 0.5))")[0]
    yield float(best < state.PASS_MARK), 1.0


@check("exam-draw", "Every part of a module can come up in the exam", "SciPy (chi-square test)")
def _():
    """A new learner: each derivation and each statement set is drawn equally often."""
    from scipy.stats import chisquare

    from adcs_academy import content, exam, state
    low = []
    for m, mod in content.MODULES.items():
        seen = {}
        for seed in range(400):
            for q in exam.build(m, st=state._empty(), seed=seed):
                seen.setdefault(q.kind, {}).setdefault(q.id, 0)
                seen[q.kind][q.id] += 1
        yield len(seen["derive"]), len(mod.derivations)
        yield len(seen["check"]), len(mod.checks)
        yield len(seen["drill"]), len(mod.concepts)
        low += [chisquare(list(seen["derive"].values())).pvalue, chisquare(list(seen["drill"].values())).pvalue]
    yield float(min(low) > 0.01 / len(low)), 1.0


@check("review-recall", "Review dates: the chance to remember stays at 85 % or more", "FSRS (open spaced repetition, default memory model)",
       kind=REFERENCE, note="a model fitted to the reviews of many Anki users, not to users of this course")
def _():
    """Always right and always on time: what the memory model expects at each review of the course."""
    import fsrs

    from adcs_academy.state import INTERVALS
    utc = dt.timezone.utc
    day, sch = dt.datetime(2027, 1, 1, 12, tzinfo=utc), fsrs.Scheduler(enable_fuzzing=False)
    card, recall = fsrs.Card(), []
    card, _ = sch.review_card(card, fsrs.Rating.Good, day)
    for gap in INTERVALS[1:]:
        day += dt.timedelta(days=gap)
        recall.append(sch.get_card_retrievability(card, day))
        card, _ = sch.review_card(card, fsrs.Rating.Good, day)
    print("   expected recall at the reviews:", [round(float(x), 3) for x in recall])
    for x in recall:
        yield float(x >= 0.85), 1.0


@check("review-queue", "Review dates follow the Leitner rules", "Leitner system", kind=REIMPLEMENTED)
def _():
    """Random answers on random days against the written rules."""
    import os

    from adcs_academy import state
    old = os.environ.get("ADCS_ACADEMY_PROGRESS_DIR")
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["ADCS_ACADEMY_PROGRESS_DIR"] = tmp
        try:
            rng = np.random.default_rng(5)
            gaps, day, box, due = [1, 3, 7, 16, 35, 80], dt.date(2027, 1, 1), 0, dt.date(2027, 1, 1)
            for _ in range(150):
                day += dt.timedelta(days=int(rng.choice([0, 1, 2, 5, 20, 60, 90])))
                ok = bool(rng.random() < 0.8)
                if not ok:
                    box, due = 1, day + dt.timedelta(days=gaps[0])
                elif day >= due:
                    box = min(box + 1, 6)
                    due = day + dt.timedelta(days=gaps[box - 1])
                e = state.record_concept("x", ok, day=day)
                yield [e["box"], dt.date.fromisoformat(e["due"]).toordinal()], [box, due.toordinal()], 0, 0
        finally:
            if old is None:
                del os.environ["ADCS_ACADEMY_PROGRESS_DIR"]
            else:
                os.environ["ADCS_ACADEMY_PROGRESS_DIR"] = old


@check("usb-frames", "Drone lab: CRC and frames of the C code, with address and undefined-behaviour checks",
       "CRC-16/CCITT-FALSE: CPython binascii, crcmod; GCC sanitizers", module="labs")
def _():
    import crcmod.predefined
    src = ROOT / "labs/cfs/apps/drone_io/fsw"
    main = r"""
#include "drone_frame.h"
#include <stdio.h>
int main(void) {
    drone_frame_rx_t rx = {0}; uint8_t out[DRONE_FRAME_MAX], in[256]; unsigned n, type, x;
    while (scanf("%u %u", &type, &n) == 2) {
        for (unsigned i = 0; i < n; i++) { if (scanf("%2x", &x) != 1) return 1; in[i] = (uint8_t)x; }
        size_t m = drone_frame_build((uint8_t)type, in, n, out);
        int good = 0, bad = 0;
        for (size_t i = 0; i < m; i++) { int r = drone_frame_rx(&rx, out[i]); good += r == 1; bad += r == -1; }
        int same = rx.len == n && rx.type == type;
        for (unsigned i = 0; i < n && same; i++) same = rx.content[i] == in[i];
        out[2 + (n % 5)] ^= 0x10;                       /* one damaged bit must not pass */
        int passed = 0;
        for (size_t i = 0; i < m; i++) passed += drone_frame_rx(&rx, out[i]) == 1;
        for (int i = 0; i < 80; i++) passed += drone_frame_rx(&rx, 0) == 1;
        printf("%u %u %d %d %d %d\n", drone_frame_crc(in, n), m ? (unsigned)(out[m - 2] | out[m - 1] << 8) : 0u, good, bad, same, passed);
    }
    return 0;
}
"""
    rng = np.random.default_rng(2)
    msgs = [(1, b"123456789")] + [(int(rng.integers(0, 256)), rng.bytes(int(rng.integers(0, 65)))) for _ in range(300)]
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "t.c").write_text(main)
        subprocess.run(["gcc", "-std=c99", "-Wall", "-Wextra", "-Werror", "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                        f"-I{src}", str(Path(tmp) / "t.c"), str(src / "drone_frame.c"), "-o", str(Path(tmp) / "t")], check=True)
        text = "\n".join(f"{t} {len(b)} " + " ".join(f"{x:02x}" for x in b) for t, b in msgs)
        out = subprocess.run([str(Path(tmp) / "t")], input=text, capture_output=True, text=True, check=True).stdout
    crc = crcmod.predefined.mkPredefinedCrcFun("crc-ccitt-false")
    for (t, b), row in zip(msgs, out.strip().split("\n"), strict=True):
        content, frame, good, bad, same, passed = map(int, row.split())
        yield content, binascii.crc_hqx(b, 0xFFFF), 0, 0
        yield frame, crc(bytes([t, len(b)]) + b), 0, 0
        yield [good, bad, same, passed], [1, 0, 1, 0], 0, 0
    yield crc(b"123456789"), 0x29B1, 0, 0                # the check value of the CRC catalogue
