"""Small helpers for text that the learner reads."""

from __future__ import annotations

import builtins
import contextlib
import re
import shutil
import sys
import textwrap


def count(n: int, word: str) -> str:
    """``1 concept``, ``2 concepts``."""
    return f"{n} {word}" + ("" if n == 1 else "s")


_TEX = {"alpha": "α", "beta": "β", "gamma": "γ", "Gamma": "Γ", "delta": "δ", "Delta": "Δ", "theta": "θ",
        "lambda": "λ", "mu": "μ", "nu": "ν", "rho": "ρ", "sigma": "σ", "phi": "φ", "psi": "ψ", "omega": "ω",
        "pi": "π", "times": "×", "pm": "±", "le": "≤", "ge": "≥", "to": "→", "int": "∫", "cdot": "·",
        "approx": "≈", "det": "det ", "sin": "sin ", "cos": "cos ", "|": "‖", ",": " "}
_SPACED = {"times", "pm", "le", "ge", "to", "approx"}
_ACCENT = {"hat": "\u0302", "dot": "\u0307", "bar": "\u0304"}
_RAISED = str.maketrans("0123456789-+T", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ᵀ")


def _tex(m: re.Match) -> str:
    s = re.sub(r"\\(?:mathbf|boldsymbol|mathrm|text)\b\s*", "", m.group(1))
    s = re.sub(r"\\([A-Za-z]+|[|,])(\s*)(?=(.?))", lambda c: (
        _TEX[c.group(1)] + ("" if c.group(1) not in _SPACED and c.group(3).isalpha() else c.group(2))
        if c.group(1) in _TEX else c.group(0)), s)
    s = re.sub(r"\\(hat|dot|bar)\b\s*(?:\{\s*(\w)\s*\}|(\w))",
               lambda c: (c.group(2) or c.group(3)) + _ACCENT[c.group(1)], s)
    s = re.sub(r"\^(?:\{([-+\dT]+)\}|([\dT]))", lambda c: (c.group(1) or c.group(2)).translate(_RAISED), s)
    return re.sub(r" +", " ", s.replace("{", "").replace("}", "")).strip()


def plain(text: str) -> str:
    """A line of a lesson for the terminal: formulas ($...$) in Unicode signs, no Markdown marks."""
    text = re.sub(r"\$([^$]+)\$", _tex, text)
    return re.sub(r"(?<![\w*])(\*\*|\*)(?=\S)(.+?)(?<=\S)\1(?![\w*])", r"\2", text)


WIDEST = 100     # columns: longer lines are hard to read


def wrap(text: str, columns: int) -> str:
    """Break the lines of ``text`` that are longer than ``columns`` between words. A continued
    line keeps the line's indent plus the width of a list mark ("1. ", "•", "✓")."""
    out = []
    for line in text.split("\n"):
        if len(line) < columns:
            out.append(line)
            continue
        m = re.match(r"(\s*)((?:\d+[.)]|\(\w\)|[•✓✗-])\s+)?", line)
        indent = " " * (len(m.group(1)) + len(m.group(2) or ""))
        out.append(textwrap.fill(line, width=max(30, columns - 1), subsequent_indent=indent,
                                 break_long_words=False, break_on_hyphens=False))
    return "\n".join(out)


@contextlib.contextmanager
def wrapped_terminal():
    """While the command runs in a terminal, `print` and the prompts of `input` break long
    lines between words; a terminal itself breaks them in the middle of a word."""
    if not sys.stdout.isatty():
        yield
        return
    real_print, real_input = builtins.print, builtins.input

    def columns() -> int:
        return min(WIDEST, shutil.get_terminal_size((WIDEST, 24)).columns)

    def print_(*args, sep=" ", end="\n", file=None, flush=False):
        if file is None or file is sys.stdout:
            args = (wrap((" " if sep is None else sep).join(map(str, args)), columns()),)
        real_print(*args, sep=sep, end=end, file=file, flush=flush)

    def input_(prompt=""):
        return real_input(wrap(str(prompt), columns()))

    builtins.print, builtins.input = print_, input_
    try:
        yield
    finally:
        builtins.print, builtins.input = real_print, real_input
