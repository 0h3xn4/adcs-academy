"""Print cover of the textbook: back, spine and front as one PDF page.

The artwork is computed, not drawn. It shows the momentum sphere of a rigid
body that tumbles without torque: each line is a path that the angular
momentum vector can take in the body frame (Module 2). The front cover
looks at the sphere from one side, the back cover from the opposite side. The
dots are one tumble, integrated from Euler's equations, at equal time steps.

Print format: soft cover, DIN A4 (or 17 x 24 cm), bleed on all four outer edges,
CMYK colours only, no transparency, no images, all fonts embedded, trim and
bleed boxes set. The spine width depends on the page count and on the
printer's paper (``PRINTERS``), so there is one file per printer.

``python -m adcs_academy.book`` writes the covers with the book. For another
printer, take the spine width and the bleed from its cover calculator:
``python -m adcs_academy.book.cover --pages 346 --spine 20.5 --bleed 5``.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from adcs_academy.book import BRAND

if TYPE_CHECKING:
    from adcs_academy.book import Trim

MM_PER_IN = 25.4


@dataclass(frozen=True)
class Printer:
    """How one print-on-demand service sizes a soft cover."""

    name: str
    bleed: float       # mm, on every outer edge
    per_page: float    # mm of spine per page
    extra: float       # mm of spine for the cover itself

    def spine(self, pages: int) -> float:
        return pages * self.per_page + self.extra


# Sources (read 2026-12-27): KDP "Create a Paperback Cover" (white paper, black ink
# or standard colour: 0.002252 in per page; bleed 0.125 in); Lulu "Book
# Creation Guide" (pages / 17.48 + 1.524 mm; bleed 3.175 mm).
PRINTERS = {
    "KDP": Printer("KDP", bleed=3.175, per_page=0.002252 * MM_PER_IN, extra=0.0),
    "Lulu": Printer("Lulu", bleed=3.175, per_page=1 / 17.48, extra=1.524),
}
MIN_SPINE_TEXT_PAGES = 81    # KDP from 79, Lulu above 80 pages

# CMYK in percent. Total ink stays at or below 270 % (Lulu's limit).
COLOURS = {
    "ground": (100, 80, 38, 50),
    "major": (0, 46, 74, 0),        # paths around the axis of largest inertia
    "minor": (46, 4, 12, 0),        # paths around the axis of smallest inertia
    "edge": (0, 4, 10, 0),          # the separatrices between the two families
    "tumble": (0, 10, 82, 0),       # one tumble at equal time steps
    "paper": (0, 0, 0, 0),
    "soft": (28, 12, 6, 2),         # secondary text
}
MAX_INK = 270

INERTIA = np.array([1.0, 1.75, 2.6])     # principal moments, minor axis first
STEP_DEG = 3.0                           # spacing of the paths towards the middle axis


# --------------------------------------------------------------------------
# Artwork: paths of the angular momentum on the unit sphere

def momentum_paths() -> list[tuple[str, np.ndarray]]:
    """(colour, N x 3 points) of closed paths on the unit momentum sphere.

    A path is where the unit sphere meets the energy ellipsoid
    sum(h_i^2 / I_i) = 2T. The energies are those at equal angles from the
    minor and from the major axis towards the intermediate axis.
    """
    a = 1.0 / INERTIA
    phi = np.linspace(0.0, 2 * np.pi, 721)
    paths = []
    for colour, k in (("minor", 0), ("major", 2)):
        others = [i for i in range(3) if i != k]
        for theta in np.radians(np.arange(STEP_DEG, 90.0, STEP_DEG)):
            energy = a[k] * np.cos(theta) ** 2 + a[1] * np.sin(theta) ** 2
            h = np.zeros((phi.size, 3))
            for i, wave in zip(others, (np.cos(phi), np.sin(phi))):
                h[:, i] = np.sqrt((energy - a[k]) / (a[i] - a[k])) * wave
            h[:, k] = np.sqrt(np.clip(1.0 - (h ** 2).sum(axis=1), 0.0, None))
            for sign in (1.0, -1.0):
                side = h.copy()
                side[:, k] *= sign
                paths.append((colour, side))
    # Separatrices: the energy of the intermediate axis gives two great circles.
    slope = np.sqrt((a[0] - a[1]) / (a[1] - a[2]))
    for sign in (1.0, -1.0):
        u = np.array([1.0, 0.0, sign * slope]) / np.hypot(1.0, slope)
        paths.append(("edge", np.outer(np.cos(phi), u) + np.outer(np.sin(phi), [0, 1.0, 0])))
    return paths


def tumble(steps: int = 64, theta_deg: float = 88.2) -> np.ndarray:
    """One closed tumble near the separatrix, at ``steps`` equal time steps.

    Torque-free Euler equations in the body frame, dh/dt = h x (h / I), by
    RK4. The body stays near the intermediate axis for a long time and then
    turns over quickly: the dots crowd and spread.
    """
    def rate(h: np.ndarray) -> np.ndarray:
        return np.cross(h, h / INERTIA)

    theta = np.radians(theta_deg)
    h = np.array([0.0, np.sin(theta), np.cos(theta)])
    dt, track = 0.01, [h]
    turns = 0
    while turns < 2:                       # h[0] changes sign twice per turn
        k1 = rate(h)
        k2 = rate(h + dt / 2 * k1)
        k3 = rate(h + dt / 2 * k2)
        k4 = rate(h + dt * k3)
        new = h + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        turns += bool(h[0] * new[0] < 0)
        h = new
        track.append(h)
    points = np.array(track)
    at = np.linspace(0, len(points) - 1, steps, endpoint=False)
    return np.array([np.interp(at, np.arange(len(points)), c) for c in points.T]).T


def view(direction: tuple[float, float, float], roll_deg: float) -> np.ndarray:
    """Rotation to view axes (right, up, towards the reader) for a view direction."""
    out = np.array(direction, float)
    out /= np.linalg.norm(out)
    right = np.cross([0.0, 0.0, 1.0], out)
    right /= np.linalg.norm(right)
    up = np.cross(out, right)
    c, s = np.cos(np.radians(roll_deg)), np.sin(np.radians(roll_deg))
    return np.array([c * right + s * up, -s * right + c * up, out])


def _near_runs(points: np.ndarray):
    """The parts of a closed path with z >= 0, each cut exactly at the sphere's edge."""
    near = points[:, 2] >= 0
    cuts = np.flatnonzero(near[1:] != near[:-1]) + 1
    if not cuts.size:
        if near[0]:
            yield points
        return
    # Start at a crossing, so that no part is split at the first point.
    ring = np.roll(points[:-1], -cuts[0], axis=0)
    near = np.append(ring[:, 2] >= 0, ring[0, 2] >= 0)
    start = 0
    for stop in np.flatnonzero(near[1:] != near[:-1]) + 1:
        if near[start]:
            ends = []
            for inside, outside in ((start, start - 1), (stop - 1, stop % len(ring))):
                a, b = ring[inside], ring[outside]
                edge = a + (b - a) * a[2] / (a[2] - b[2])
                ends.append(edge / np.linalg.norm(edge))
            yield np.vstack([ends[0], ring[start:stop], ends[1]])
        start = stop


class Art:
    """Vector artwork of one page: PDF path operators in CMYK, sizes in mm."""

    def __init__(self, width: float, height: float):
        self.width, self.height = width, height
        self.ops: list[str] = [f"{72 / MM_PER_IN:.6f} 0 0 {72 / MM_PER_IN:.6f} 0 0 cm 1 J 1 j"]

    @staticmethod
    def _ink(colour: str) -> str:
        return " ".join(f"{v / 100:g}" for v in COLOURS[colour])

    def rect(self, x: float, y: float, w: float, h: float, colour: str) -> None:
        self.ops.append(f"{self._ink(colour)} k {x:.3f} {y:.3f} {w:.3f} {h:.3f} re f")

    def line(self, points: np.ndarray, colour: str, width_pt: float) -> None:
        xy = [f"{x:.2f} {y:.2f}" for x, y in points]
        self.ops.append(f"{self._ink(colour)} K {width_pt * MM_PER_IN / 72:.4f} w "
                        f"{xy[0]} m " + " ".join(f"{p} l" for p in xy[1:]) + " S")

    def dot(self, x: float, y: float, r: float, colour: str) -> None:
        k = 0.5523 * r
        self.ops.append(
            f"{self._ink(colour)} k {x + r:.3f} {y:.3f} m "
            f"{x + r:.3f} {y + k:.3f} {x + k:.3f} {y + r:.3f} {x:.3f} {y + r:.3f} c "
            f"{x - k:.3f} {y + r:.3f} {x - r:.3f} {y + k:.3f} {x - r:.3f} {y:.3f} c "
            f"{x - r:.3f} {y - k:.3f} {x - k:.3f} {y - r:.3f} {x:.3f} {y - r:.3f} c "
            f"{x + k:.3f} {y - r:.3f} {x + r:.3f} {y - k:.3f} {x + r:.3f} {y:.3f} c f")

    def clip(self, x: float, y: float, w: float, h: float) -> None:
        self.ops.append(f"q {x:.3f} {y:.3f} {w:.3f} {h:.3f} re W n")

    def unclip(self) -> None:
        self.ops.append("Q")

    def pdf(self) -> bytes:
        """A one-page PDF file with this artwork."""
        stream = zlib.compress("\n".join(self.ops).encode("ascii"), 9)
        box = f"[0 0 {self.width / MM_PER_IN * 72:.4f} {self.height / MM_PER_IN * 72:.4f}]"
        objects = [
            b"<</Type/Catalog/Pages 2 0 R>>",
            b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
            f"<</Type/Page/Parent 2 0 R/MediaBox{box}/Resources<<>>/Contents 4 0 R>>".encode(),
            f"<</Length {len(stream)}/Filter/FlateDecode>>stream\n".encode() + stream
            + b"\nendstream",
        ]
        out, at = b"%PDF-1.4\n", []
        for n, obj in enumerate(objects, 1):
            at.append(len(out))
            out += b"%d 0 obj\n" % n + obj + b"\nendobj\n"
        xref = len(out)
        out += b"xref\n0 5\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % a for a in at)
        return out + b"trailer<</Size 5/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % xref


def draw_sphere(art: Art, rot: np.ndarray, x: float, y: float, radius: float, *,
                scale: float = 1.0) -> None:
    """The near side of the momentum sphere with centre (x, y)."""
    centre = np.array([x, y])
    for colour, pts in momentum_paths():
        seen = pts @ rot.T
        for run in _near_runs(seen):
            if len(run) > 1:
                art.line(centre + radius * run[:, :2], colour,
                         (1.6 if colour == "edge" else 0.8) * scale)
    dots = [centre + radius * p[:2] for p in tumble() @ rot.T if p[2] > 0.02]
    for colour, size in (("ground", 2.0), ("tumble", 1.4)):    # all rims below all dots
        for px, py in dots:
            art.dot(px, py, size * scale, colour)


# --------------------------------------------------------------------------
# Layout. Positions are millimetres from the top left corner of the trimmed
# front or back cover, for an A4 page; other formats scale them.

FRONT_VIEW, FRONT_ROLL = (0.42, 0.88, 0.22), -60.0
FRONT_SPHERE = (143.0, 214.0, 117.0)     # centre x, centre y, radius
BACK_SPHERE = (47.0, 236.0, 72.0)
BARCODE = (50.8, 30.5)                   # KDP and Lulu: kept free at the lower right of the back
MARGIN = 18.0

HEADLINE = r"Start with a rotation matrix.\\ Finish with flight code in C."
BLURB = (
    "Each section of this book is short. You recall what you need, read, solve a problem, "
    "derive the key result on paper, and then write the algorithm yourself in Python. Each "
    "chapter ends with exercises, a mixed review and a project.",
    "The free ADCS Academy software checks your code and your derivations on your own computer, "
    "also without a network. The answers to the numbered problems are in a separate booklet.",
    "For engineers and students who want to work in satellite attitude control, in launcher "
    "or lander GNC, or in flight dynamics.",
)
ABOUT_THE_COVER = (
    "On the cover: the angular momentum of a body that tumbles freely in space. Each line is "
    "a path that the momentum vector can take, seen from the body. The dots mark one tumble "
    "at equal time steps.")
URL = "github.com/0h3xn4/adcs-academy"


@dataclass(frozen=True)
class Cover:
    """Sizes of one cover, in mm. The page is back + spine + front + bleed."""

    trim_width: float
    trim_height: float
    spine: float
    bleed: float

    @property
    def width(self) -> float:
        return 2 * (self.trim_width + self.bleed) + self.spine

    @property
    def height(self) -> float:
        return self.trim_height + 2 * self.bleed

    @property
    def front_x(self) -> float:
        """Left edge of the front cover on the page."""
        return self.bleed + self.trim_width + self.spine

    @property
    def scale(self) -> float:
        return self.trim_width / 210.0


def artwork(c: Cover) -> Art:
    art = Art(c.width, c.height)
    art.rect(0, 0, c.width, c.height, "ground")
    rot = view(FRONT_VIEW, FRONT_ROLL)
    half_turn = np.diag([-1.0, 1.0, -1.0])         # the same sphere from behind
    for panel_x, clip_x, sphere, r in (
            (c.front_x, c.front_x, FRONT_SPHERE, rot),
            (c.bleed, 0.0, BACK_SPHERE, half_turn @ rot)):
        x, y, radius = (v * c.scale for v in sphere)
        art.clip(clip_x, 0, c.trim_width + c.bleed, c.height)
        draw_sphere(art, r, panel_x + x, c.height - c.bleed - y, radius, scale=c.scale)
        art.unclip()
    return art


def _tex_escape(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text)


def cover_tex(c: Cover, title: str, subtitle: str, chapters: list[str], art_name: str,
              *, spine_text: bool = True) -> str:
    """LaTeX source of the cover: the artwork as background, the text on top."""
    k = c.scale
    top = c.bleed
    items: list[str] = []

    def put(x: float, y: float, tex: str) -> None:
        items.append(f"\\put({x:.3f},{-y:.3f}){{{tex}}}")

    def box(width: float, size: float, lead: float, colour: str, tex: str, bold=False) -> str:
        """A paragraph whose top edge is at the reference point."""
        weight = "\\bfseries" if bold else ""
        return (f"\\makebox(0,0)[tl]{{\\parbox[t]{{{width:.3f}mm}}{{\\raggedright{weight}"
                f"\\fontsize{{{size * k:.2f}}}{{{lead * k:.2f}}}\\selectfont"
                f"\\color{{{colour}}}{tex}\\par}}}}")

    def place(panel_x: float, x: float, y: float, width: float, *args, **kw) -> None:
        put(panel_x + x * k, top + y * k, box(width * k, *args, **kw))

    t = _tex_escape(title)
    front, back = c.front_x, c.bleed
    big = t.replace(" and ", "\\\\ and ", 1).replace(" Dynamics", "\\\\ Dynamics")
    place(front, MARGIN - 1, 20, 185, 57, 59, "paper", big, bold=True)
    place(front, MARGIN, 87, 120, 17, 21, "soft", _tex_escape(subtitle))
    # Two lines: on one line the name runs into the sphere.
    place(front, MARGIN, 272, 40, 16, 20, "paper", BRAND.replace(" ", "\\\\ "), bold=True)

    place(back, MARGIN, 21, 174, 25, 30, "paper", HEADLINE, bold=True)
    place(back, MARGIN, 50, 142, 11.5, 16.5, "paper",
          "\\par\\vspace{6pt}".join(_tex_escape(p) for p in BLURB))
    half = (len(chapters) + 1) // 2
    for col, part in enumerate((chapters[:half], chapters[half:])):
        rows = "\\par\\vspace{3pt}".join(
            f"\\hangindent={8 * k:.2f}mm\\makebox[{8 * k:.2f}mm][l]{{\\bfseries\\color{{major}}"
            f"{col * half + n}}}{_tex_escape(name)}" for n, name in enumerate(part, 1))
        place(back, MARGIN + 88 * col, 112, 82, 10.5, 14, "paper", rows)
    place(back, 132, 193, 60, 9, 13, "soft", _tex_escape(ABOUT_THE_COVER))
    place(back, 132, 222, 62, 9, 13, "paper", URL)

    if spine_text:
        size = min(21.0, (c.spine - 6.4) * 72 / MM_PER_IN * 0.62)
        mid = c.bleed + c.trim_width + c.spine / 2
        spine = f"\\fontsize{{{size:.2f}}}{{{size:.2f}}}\\selectfont\\bfseries\\color{{paper}}"
        lift = f"\\raisebox{{-{0.36 * size:.2f}pt}}"        # centre the capitals on the spine
        for y, align, text in ((MARGIN + 2, "l", t), (297 - MARGIN - 2, "r", BRAND)):
            put(mid, top + y * k, f"\\makebox(0,0){{\\rotatebox{{-90}}{{\\makebox[0pt][{align}]"
                f"{{{lift}{{{spine} {text}}}}}}}}}")

    colours = "".join(f"\\definecolor{{{n}}}{{cmyk}}{{{','.join(f'{v / 100:g}' for v in q)}}}\n"
                      for n, q in COLOURS.items())
    pt = 72 / MM_PER_IN
    trim_box = " ".join(f"{v * pt:.3f}" for v in (c.bleed, c.bleed, c.width - c.bleed,
                                                  c.height - c.bleed))
    bleed_box = f"0 0 {c.width * pt:.3f} {c.height * pt:.3f}"
    body = "\n".join(items)
    return rf"""% Generated by adcs_academy.book.cover.
\documentclass{{article}}
\usepackage[paperwidth={c.width:.3f}mm,paperheight={c.height:.3f}mm,margin=0mm]{{geometry}}
\usepackage[cmyk]{{xcolor}}
\usepackage{{graphicx,fontspec}}
\setmainfont{{TeX Gyre Heros}}
\pagestyle{{empty}}
\setlength{{\parindent}}{{0pt}}
\special{{pdf:docinfo << /Title ({title}: Cover) /Author ({BRAND}) /Subject ({subtitle}) >>}}
\hyphenpenalty=10000
{colours}\begin{{document}}
\AddToHook{{shipout/background}}{{%
\special{{pdf:put @thispage << /TrimBox [{trim_box}] /BleedBox [{bleed_box}] >>}}%
\setlength{{\unitlength}}{{1mm}}%
\put(0,{-c.height:.3f}){{\includegraphics[width={c.width:.3f}mm]{{{art_name}}}}}
{body}
}}
\mbox{{}}
\end{{document}}
"""


def build_cover(out_dir: Path, stem: str, trim: Trim, printer: Printer, pages: int, title: str,
                subtitle: str, chapters: list[str]) -> Path:
    """Write ``<stem>-Cover-<printer>.pdf`` for a book of ``pages`` pages."""
    if not shutil.which("xelatex"):
        raise RuntimeError("xelatex not found: install TeX Live (XeLaTeX)")
    c = Cover(trim.width, trim.height, printer.spine(pages), printer.bleed)
    name = f"{stem}-Cover-{printer.name}"
    art = out_dir / "cover" / f"{name}-art.pdf"
    art.parent.mkdir(exist_ok=True)
    art.write_bytes(artwork(c).pdf())
    tex = out_dir / f"{name}.tex"
    tex.write_text(cover_tex(c, title, subtitle, chapters, f"cover/{art.name}",
                             spine_text=pages >= MIN_SPINE_TEXT_PAGES), encoding="utf-8")
    proc = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", tex.name],
                          cwd=out_dir, capture_output=True, text=True, errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"{tex.name} failed:\n{proc.stdout[-4000:]}")
    pdf = out_dir / f"{name}.pdf"
    problems = check_cover(pdf, c)
    if problems:
        raise RuntimeError(f"{pdf.name} is not print-ready: " + "; ".join(problems))
    return pdf


def check_cover(pdf: Path, c: Cover) -> list[str]:
    """Problems a print shop would reject: page count, page and trim size, fonts."""
    from adcs_academy.book import font_problems

    if not shutil.which("pdfinfo") or not shutil.which("pdffonts"):
        return []                       # as for the book: no poppler-utils, no check
    info = subprocess.run(["pdfinfo", "-box", str(pdf)], capture_output=True, text=True).stdout
    problems = [] if re.search(r"^Pages:\s+1$", info, re.M) else ["not exactly one page"]
    pt = 72 / MM_PER_IN
    b, w, h = c.bleed * pt, c.width * pt, c.height * pt
    for box, want in (("MediaBox", (0, 0, w, h)), ("TrimBox", (b, b, w - b, h - b))):
        m = re.search(rf"^{box}:\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)", info, re.M)
        if not m or any(abs(float(v) - x) > 0.5 for v, x in zip(m.groups(), want)):
            problems.append(f"{box} is not {' '.join(f'{x:.1f}' for x in want)} pt")
    return problems + font_problems(pdf)


def main(argv: list[str] | None = None) -> int:
    from adcs_academy import book, content

    p = argparse.ArgumentParser(prog="python -m adcs_academy.book.cover",
                                description="Build the textbook cover for one printer.")
    p.add_argument("--pages", type=int, required=True, help="page count of the textbook PDF")
    p.add_argument("--spine", type=float, required=True, help="spine width in mm")
    p.add_argument("--bleed", type=float, default=5.0, help="bleed in mm (default: 5)")
    p.add_argument("--trim", choices=sorted(book.TRIMS), default=book.DEFAULT_TRIM)
    p.add_argument("--out", type=Path, default=Path("build/book"))
    args = p.parse_args(argv)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    printer = Printer("custom", bleed=args.bleed, per_page=0.0, extra=args.spine)
    print(build_cover(out, book.BOOK_NAME, book.TRIMS[args.trim], printer, args.pages, book.TITLE,
                      book.SUBTITLE, [m.title for m in content.MODULES.values()]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
