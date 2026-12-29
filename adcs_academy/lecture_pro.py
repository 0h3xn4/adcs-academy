"""Picture style of the lectures: engineering slides (since December 2026).

The audience are engineers, software developers and master's students. A picture is therefore a slide
that is built up while the voice explains it: a figure, a derivation, a table, a plot or a block diagram,
with a section title, the source and a footer. It stays on the screen for several passages, so the viewer can
compare. ``lecture_kit`` holds the scene class, the cues and the 3-D tools; this module adds::

    class Lecture(ProLecture):
        def p_dcm_1(self, t):
            fig, right = self.split(0.5)                                # two areas: (x0, x1, y0, y1)
            self.eqs = self.ledger(right, eq(r"..."), eq(r"..."), note("..."))
            self.show([self.figure(fig)])
            t.at("dot product", self.eqs[0])                            # an object alone fades in

        def p_dcm_2(self, t):                                           # the same slide goes on
            t.at("sum", self.eqs[1])

A slide is laid out as a whole before its first part appears, so nothing moves when a part is added.
"""

from __future__ import annotations

import textwrap

import numpy as np
from manim import (DOWN, LEFT, PI, RIGHT, UP, WHITE, Arc, Circle, DashedVMobject, Dot, FadeIn, FadeOut, Line, ManimColor,
                   MathTex, Mobject, Polygon, Rectangle, RoundedRectangle, Text, VGroup, VMobject)
from manim.animation.animation import Animation

from adcs_academy import lecture_kit as kit
from adcs_academy.lecture_kit import (A_ax, Beat, Grid, R1, R2, R3, ScriptedLecture, Solid, Vec3, View, arc3, arrow2, box_faces,
                                      center_of, fnum, frame3, r2, skew, slerp, tex, turn_arrow, txt, unit)

# -- layout grid (scene units; the frame is 14.22 x 8) ------------------------------------
HEAD_Y0, HEAD_Y1 = 3.1, 3.62
CX0, CX1, CY0, CY1 = -6.75, 6.75, -3.3, 2.75
FULL = (CX0, CX1, CY0, CY1)
RULE_Y, FOOT_Y, CITE_Y = 3.0, -3.72, 3.76

# -- sizes: formula, small formula, text, label ---------------------------------------------
EQ, EQS, BODY, LABEL = 40, 34, 27, 23
SW = 5                                           # arrows and axes

# -- colours, one meaning each --------------------------------------------------------------
INK = ManimColor("#e8edf3")                      # text and formulas
DIM = ManimColor("#94a3b5")                      # labels, secondary text
FAINT = ManimColor("#33455a")                    # rules, grids, panel borders
PANEL = ManimColor("#13243a")                    # panel background
CYAN = ManimColor("#58c4dd")                     # structure: section numbers, bars, active block
AMBER = ManimColor("#f0b75a")                    # the quantity of interest
OKAY, ERR = ManimColor("#6fbf8b"), ManimColor("#e5737a")      # verified, wrong
GREYN = ManimColor("#a9b7c6")                    # reference frame N
C1, C2, C3 = ManimColor("#e5737a"), ManimColor("#6fbf8b"), ManimColor("#6aa5ea")     # body axes 1, 2, 3
AXES, NNN = [C1, C2, C3], [GREYN] * 3
SERIES = [CYAN, AMBER, ERR, OKAY, C3]             # curves of a plot, in this order
MONO = "DejaVu Sans Mono"


# -- text ------------------------------------------------------------------------------------

def label(s, color=DIM, size=LABEL, **kw):
    return Text(s, font_size=size, color=color, **kw)


def para(s, width, size=BODY, color=INK, **kw):
    """A paragraph that is broken into lines of at most ``width`` scene units."""
    one = Text(s.replace("\n", " "), font_size=size, color=color, **kw)
    if one.width <= width and "\n" not in s:
        return one
    chars = max(8, int(len(s) * width / one.width))
    while True:
        lines = [x for p in s.split("\n") for x in textwrap.wrap(p, chars)]
        g = VGroup(*[Text(x, font_size=size, color=color, **kw) for x in lines])
        if g[0].width and max(m.width for m in g) <= width or chars < 9:
            break
        chars -= 1
    step = 0.0158 * size
    for i, m in enumerate(g):
        base = _baseline(m, lines[i])
        m.align_to([0, 0, 0], LEFT).shift([0, -i * step - base, 0])
    return g


def _baseline(m, s):
    """Height of the base line of a text object (letters like g and p reach below it)."""
    chars = [c for c in s if not c.isspace()]
    ys = [g.get_bottom()[1] for c, g in zip(chars, m.submobjects) if c not in LOW]
    return min(ys) if ys and len(chars) == len(m.submobjects) else m.get_bottom()[1]


LOW = set("gjpqyQφψβγμρηχξζ,;()[]{}|/_@$'\"*-=·°²−+<>~^")          # characters that don't stand on the base line


def note(s, color=INK, size=BODY):
    """Text for a ledger: wrapped to the width of the column."""
    return lambda w: para(s, w, size, color)


def dim(s, size=LABEL):
    return note(s, DIM, size)


def eq(*s, size=EQ, color=INK, cap=None):
    """A formula for a ledger, with an optional caption above it."""
    def make(w):
        m = MathTex(*s, font_size=size, color=color)
        if m.width > w:
            raise ValueError(f"formula is wider than its column ({m.width:.1f} > {w:.1f}): {s}")
        if cap is None:
            return m
        g = VGroup(label(cap), m).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        g.formula = m
        return g
    return make


def bullet(s, color=INK, size=BODY, mark=CYAN):
    def make(w):
        p = para(s, w - 0.35, size, color)
        first = p[0] if isinstance(p, VGroup) and not isinstance(p, Text) else p
        sq = Rectangle(width=0.1, height=0.1, stroke_width=0, fill_color=mark, fill_opacity=1)
        p.align_to([0.35, 0, 0], LEFT)
        sq.move_to([0.05, _baseline(first, first.text) + 0.0036 * size, 0])
        return VGroup(sq, p)
    return make


def callout(s, color=CYAN, size=BODY, head=None):
    """A panel with a coloured bar: a result (OKAY), a warning (ERR), a remark (CYAN)."""
    def make(w):
        body = [para(s, w - 0.6, size)] if isinstance(s, str) else [s]
        if head:
            body.insert(0, label(head, color, weight="BOLD"))
        g = VGroup(*body).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        box = Rectangle(width=w, height=g.height + 0.44, stroke_width=0, fill_color=PANEL, fill_opacity=1)
        bar = Rectangle(width=0.07, height=box.height, stroke_width=0, fill_color=color, fill_opacity=1)
        bar.align_to(box, LEFT)
        g.move_to(box).align_to(box.get_left() + 0.32 * RIGHT, LEFT)
        return VGroup(box, bar, g)
    return make


def code(s, size=22, hi=()):
    """Program text in a panel. hi: numbers of lines to emphasise (from 0)."""
    def make(w):
        lines, g = s.strip("\n").split("\n"), VGroup()
        for i, x in enumerate(lines):
            if not x.strip():
                continue
            body = x.lstrip(" ")
            c = DIM if body.startswith("#") else AMBER if i in hi else INK
            m = Text(body, font=MONO, font_size=size, color=c, disable_ligatures=True)
            m.align_to([0.0082 * size * (len(x) - len(body)) * 1.02, 0, 0], LEFT)
            m.shift([0, -0.0152 * size * i - _baseline(m, body), 0])
            g.add(m)
        if g.width > w - 0.5:
            raise ValueError(f"program text is wider than its column ({g.width:.1f} > {w - 0.5:.1f})")
        box = RoundedRectangle(width=w, height=g.height + 0.5, corner_radius=0.06, stroke_color=FAINT, stroke_width=2,
                               fill_color=ManimColor("#0a1422"), fill_opacity=1)
        g.move_to(box).align_to(box.get_left() + 0.28 * RIGHT, LEFT)
        out = VGroup(box, g)
        out.lines = g
        return out
    return make


class Table(VGroup):
    """A table with rules. ``t.head``, ``t.r[i]`` (row with its rule) can appear one after another.

    A cell is a text, ``$formula$`` or an object. align: one letter (l, c, r) per column."""

    def __init__(self, head, rows, align=None, size=LABEL, dy=0.56, colors=None, width=None, gap=0.45):
        super().__init__()
        n = len(head)
        align = align or "l" * n

        def cell(s, color, weight="NORMAL"):
            if s is None or isinstance(s, str) and s == "":
                return None
            if isinstance(s, Mobject):
                return s
            return MathTex(s.strip("$"), font_size=size * 1.45, color=color) if s.startswith("$") else Text(
                s, font_size=size, color=color, weight=weight)
        cells = [[cell(s, DIM, "BOLD") for s in head]] + [[cell(s, (colors or {}).get(i, INK)) for s in r] for i, r in enumerate(rows)]
        w = [max((r[j].width for r in cells if r[j] is not None), default=0.3) for j in range(n)]
        if width:                                                # spread the columns over the full width
            gap = max(gap, (width - sum(w)) / n)
            if sum(w) + n * 0.15 > width:
                raise ValueError(f"table is wider than its area ({sum(w) + n * 0.15:.1f} > {width:.1f})")
            gap = min(gap, (width - sum(w)) / n)
        x = np.concatenate([[0], np.cumsum(np.array(w) + gap)])

        def rule(y, color=FAINT, sw=2):
            return Line([0, y, 0], [x[-1], y, 0], color=color, stroke_width=sw)
        self.r = []
        for i, r in enumerate(cells):
            y = -i * dy
            for j, m in enumerate(r):
                if m is None:
                    continue
                m.move_to([x[j] + w[j] / 2, y, 0])
                if type(m) is Text:                              # the texts of a row stand on one line
                    m.shift([0, y - 0.0035 * size - _baseline(m, m.text), 0])
                if align[j] != "c":
                    m.align_to([x[j] if align[j] == "l" else x[j] + w[j], 0, 0], LEFT if align[j] == "l" else RIGHT)
            self.r.append(VGroup(*[m for m in r if m is not None], rule(y - dy / 2, DIM if i == 0 else FAINT)))
        self.head = self.r.pop(0)
        self.add(self.head, *self.r)


def matrix(rows, size=EQS, color=INK, d=3, name=None, colors=None, by="row", dx=None, dy=None):
    """Numbers or symbols in brackets, with an optional name in front. ``m.g`` is the Grid."""
    g = Grid(rows, size=size, color=color, d=d, dx=dx, dy=dy)
    for b in g.br:
        b.set_stroke(width=2.5)
    for i, c in enumerate(colors or []):
        (g.row(i) if by == "row" else g.col(i)).set_color(c)
    out = VGroup(g)
    if name:
        n = MathTex(name + " =", font_size=size * 1.1, color=color)
        out = VGroup(n, g).arrange(RIGHT, buff=0.18)
        out.name_tex = n
    out.g = g
    return out


# -- figures --------------------------------------------------------------------------------

def panel(box, title=None):
    x0, x1, y0, y1 = box
    r = RoundedRectangle(width=x1 - x0, height=y1 - y0, corner_radius=0.08, stroke_color=FAINT, stroke_width=2,
                         fill_color=PANEL, fill_opacity=0.55).move_to(center_of(box))
    g = VGroup(r)
    if title:
        g.add(label(title).move_to([x0 + 0.25, y1 - 0.3, 0], aligned_edge=LEFT))
    return g


def node(s, w=2.4, h=0.95, color=FAINT, sub=None, size=LABEL + 1, fill=PANEL, at=(0, 0, 0)):
    """A block of a block diagram. ``n.box`` is its frame."""
    b = RoundedRectangle(width=w, height=h, corner_radius=0.07, stroke_color=color, stroke_width=2.5, fill_color=fill,
                         fill_opacity=1)
    t = MathTex(s.strip("$"), font_size=size * 1.5, color=INK) if s.startswith("$") else para(s, w - 0.24, size)
    g = VGroup(t, *([label(sub, size=20)] if sub else [])).arrange(DOWN, buff=0.1)
    if g.height > h - 0.1 or g.width > w - 0.1:
        raise ValueError(f"block is too small for {s!r}: needs {g.width:.1f} x {g.height:.1f}")
    out = VGroup(b, g.move_to(b))
    out.box = b
    return out.move_to(np.array([*at[:2], 0.0]))


def link(a, b, lab=None, color=DIM, via=None, side=UP, size=LABEL, sw=3, dash=False, buff=0.0):
    """An arrow between two blocks or points, straight or with corners at the points ``via``."""
    pa = a.get_center() if isinstance(a, Mobject) else np.array([*a[:2], 0.0])
    pb = b.get_center() if isinstance(b, Mobject) else np.array([*b[:2], 0.0])
    mid = [np.array([*p[:2], 0.0]) for p in via or []]

    def edge(m, p, q):
        if not isinstance(m, Mobject):
            return p
        m = getattr(m, "box", m)
        d, w, h = q - p, m.width / 2 + buff, m.height / 2 + buff
        k = min(w / abs(d[0]) if abs(d[0]) > 1e-6 else 1e9, h / abs(d[1]) if abs(d[1]) > 1e-6 else 1e9)
        return p + d * k
    pts = [edge(a, pa, (mid or [pb])[0]), *mid, edge(b, pb, ([pa, *mid])[-1])]
    line = VMobject(color=color, stroke_width=sw).set_points_as_corners(pts)
    g = VGroup(DashedVMobject(line, num_dashes=max(4, int(line.get_arc_length() / 0.22))) if dash else line)
    d = unit(pts[-1] - pts[-2])
    n = np.array([-d[1], d[0], 0])
    g.add(Polygon(pts[-1], pts[-1] - 0.2 * d + 0.085 * n, pts[-1] - 0.2 * d - 0.085 * n, color=color, fill_opacity=1,
                  stroke_width=0))
    if lab:
        m = MathTex(lab.strip("$"), font_size=size * 1.45, color=color) if lab.startswith("$") else label(lab, color, size)
        seg = max(range(len(pts) - 1), key=lambda i: np.linalg.norm(pts[i + 1] - pts[i]))
        m.next_to((pts[seg] + pts[seg + 1]) / 2, side, buff=0.12)
        g.add(m)
        g.lab = m
    return g


class Plot(VGroup):
    """Axes with ticks, grid, names and units. ``p.line(x, y)`` gives a curve, ``p.at(x, y)`` a point on the screen.

    logx, logy: the ranges and the ticks are powers of ten."""

    def __init__(self, box, xr, yr, xname, yname, xticks, yticks, logx=False, logy=False, fx=None, fy=None, size=21):
        super().__init__()
        x0, x1, y0, y1 = box
        self.logx, self.logy = logx, logy
        self.xr, self.yr = xr, yr

        def tick(v, log, f):
            if f:
                return Text(f(v), font_size=size, color=DIM)
            return MathTex(rf"10^{{{v}}}", font_size=size * 1.45, color=DIM) if log else Text(f"{v:g}".replace("-", "−"),
                                                                                              font_size=size, color=DIM)
        ty = [tick(v, logy, fy) for v in yticks]
        tx = [tick(v, logx, fx) for v in xticks]
        yn, xn = Text(yname or " ", font_size=size, color=INK), Text(xname or " ", font_size=size, color=INK)
        self.x0, self.x1 = x0 + max((m.width for m in ty), default=0) + 0.15, x1 - 0.25
        self.y0, self.y1 = y0 + 0.2 + max((m.height for m in tx), default=0.2) + 0.4, y1 - 0.52
        yn.move_to([x0, y1, 0], aligned_edge=UP + LEFT)
        xn.move_to([self.x1, y0, 0], aligned_edge=DOWN + RIGHT)
        grid = VGroup()
        for v, m in zip(yticks, ty):
            y = self._s(v, self.yr, self.y0, self.y1)
            grid.add(Line([self.x0, y, 0], [self.x1, y, 0], color=FAINT, stroke_width=2))
            m.move_to([self.x0 - 0.12, y, 0], aligned_edge=RIGHT)
        for v, m in zip(xticks, tx):
            x = self._s(v, self.xr, self.x0, self.x1)
            grid.add(Line([x, self.y0, 0], [x, self.y1, 0], color=FAINT, stroke_width=2))
            m.move_to([x, self.y0 - 0.14, 0], aligned_edge=UP)
        axes = VMobject(color=DIM, stroke_width=3).set_points_as_corners(
            [[self.x0, self.y1, 0], [self.x0, self.y0, 0], [self.x1, self.y0, 0]])
        self.add(grid, axes, *ty, *tx, xn, yn)

    @staticmethod
    def _s(v, r, a, b):
        return a + (v - r[0]) / (r[1] - r[0]) * (b - a)

    def at(self, x, y):
        x = np.log10(np.maximum(x, 1e-300)) if self.logx else np.asarray(x, float)
        y = np.log10(np.maximum(y, 1e-300)) if self.logy else np.asarray(y, float)
        return np.stack([self._s(x, self.xr, self.x0, self.x1), self._s(y, self.yr, self.y0, self.y1),
                         np.zeros(np.broadcast(x, y).shape)], -1)

    def line(self, x, y, color=CYAN, sw=4, dash=False, smooth=False):
        """A curve. Parts outside the axes are cut off."""
        P = self.at(np.asarray(x, float), np.asarray(y, float) * np.ones(np.shape(x)))
        ok = (P[:, 1] >= self.y0 - 1e-6) & (P[:, 1] <= self.y1 + 1e-6) & (P[:, 0] >= self.x0 - 1e-6) & (P[:, 0] <= self.x1 + 1e-6)
        g, run = VGroup(), []
        for p, k in [*zip(P, ok), (None, False)]:
            if k:
                run.append(p)
            else:
                if len(run) > 1:
                    m = VMobject(color=color, stroke_width=sw)
                    m = m.set_points_smoothly(run) if smooth else m.set_points_as_corners(run)
                    g.add(DashedVMobject(m, num_dashes=max(6, int(m.get_arc_length() / 0.2))) if dash else m)
                run = []
        return g

    def dots(self, x, y, color=AMBER, r=0.05):
        return VGroup(*[Dot(p, radius=r, color=color) for p in self.at(np.asarray(x, float), np.asarray(y, float))])

    def tag(self, s, x, y, color=INK, side=RIGHT, buff=0.12, size=21):
        """A name next to a curve or a point (instead of a legend)."""
        m = MathTex(s.strip("$"), font_size=size * 1.45, color=color) if s.startswith("$") else Text(s, font_size=size, color=color)
        return m.next_to(self.at(x, y), side, buff=buff)


def satellite(view, getR, scale=1.0, live=True, center=(0, 0, 0), hi=None):
    """An Earth observation satellite. Body axis 3: instrument aperture; solar arrays along axis 2, cells face -3
    turned to +1; star tracker baffle on the +2 side. hi: name of a unit to emphasise ('tracker', 'array', 'payload')."""
    bus, edge = "#8792a1", "#aeb8c4"
    c = lambda name, col: "#f0b75a" if hi == name else col                                     # noqa: E731
    f = box_faces((0, 0, 0), (0.62, 0.62, 0.86), {"*": bus, "+3": edge})
    for s in (1, -1):
        for k in range(2):                                           # two wings of two panels
            f += box_faces((0.0, s * (0.62 + 0.56 * k), 0), (0.03, 0.52, 0.8), {"+1": c("array", "#2b5590"), "*": "#5c6878"})

    def tube(p, axis, r, h, col, dark="#111a26", n=12):
        axis = unit(axis)
        u = unit(np.cross(axis, [0.3, 0.9, 0.2]))
        w = np.cross(axis, u)
        a = np.linspace(0, 2 * np.pi, n + 1)
        ring = [np.asarray(p) + r * (np.cos(q) * u + np.sin(q) * w) for q in a]
        out = [(np.array([ring[i], ring[i] + h * axis, ring[i + 1] + h * axis, ring[i + 1]]),
                np.cos(a[i] / 2 + a[i + 1] / 2) * u + np.sin(a[i] / 2 + a[i + 1] / 2) * w, col) for i in range(n)]
        out.append((np.array([x + h * axis for x in ring[:-1]]), axis, dark))
        return out
    f += tube((0, 0, 0.43), (0, 0, 1), 0.23, 0.2, c("payload", "#c3ccd6"))
    f += tube((-0.12, 0.12, -0.43), TRACKER, 0.1, 0.26, c("tracker", "#c3ccd6"))
    return Solid(view, getR, f, scale, live, center)


TRACKER = unit([-0.45, 0.35, -0.82])               # boresight of the star tracker of ``satellite`` in body axes


def globe(view, radius=1.0, getR=lambda: np.eye(3), center=(0, 0, 0), n=6, color="#3d6f9e", live=False):
    """The Earth as a disc with parallels and meridians. The rows of getR() are its axes, so it can turn."""
    g = VGroup()

    def draw():
        R, out = np.asarray(getR()), []
        disc = Circle(radius=radius * view.s, stroke_color=color, stroke_width=3, fill_color="#12304d", fill_opacity=1)
        out.append(disc.move_to(view.p(center)))
        ang = np.linspace(0, 2 * np.pi, 73)
        rings = [np.stack([np.cos(b) * np.cos(ang), np.cos(b) * np.sin(ang), np.sin(b) * np.ones(73)], 1)
                 for b in np.radians([-60, -30, 0, 30, 60])]
        rings += [np.stack([np.cos(ang) * np.cos(a), np.cos(ang) * np.sin(a), np.sin(ang)], 1) for a in np.arange(n) * PI / n]
        for i, X in enumerate(rings):
            X = X @ R
            run = []
            for x, front in [*zip(X, X @ view.toward > 0), (None, False)]:
                if front:
                    run.append(view.p(np.asarray(center) + radius * x))
                else:
                    if len(run) > 2:
                        out.append(VMobject(color=color, stroke_width=3 if i == 2 else 2).set_points_as_corners(run))
                    run = []
        return VGroup(*out)
    g.add(*draw())
    if live:
        g.add_updater(lambda m: m.become(draw()))
    return g


class OrbitView:
    """An orbit around the Earth in the ECI frame, drawn to scale. Angles in radians, lengths in units of the scale.

    a, e: size and shape. ``pt(nu)`` is a point of the orbit in ECI, ``P, Q, W`` are the perifocal axes, ``N`` the node."""

    def __init__(self, view, a=1.0, e=0.0, i=0.0, raan=0.0, argp=0.0):
        self.v, self.a, self.e, self.i, self.raan, self.argp = view, a, e, i, raan, argp
        self.A = R3(argp) @ R1(i) @ R3(raan)
        self.P, self.Q, self.W = self.A
        self.N = np.array([np.cos(raan), np.sin(raan), 0.0])
        self.M = np.cross(self.W, self.N)                              # in the plane, 90 degrees after the node

    def pt(self, nu):
        r = self.a * (1 - self.e ** 2) / (1 + self.e * np.cos(nu))
        return r * (np.cos(nu) * self.P + np.sin(nu) * self.Q)

    def _dash(self, X, color, sw, hide):
        """A curve in space. hide: radius of the Earth, the part behind it is left out."""
        g, run = VGroup(), []
        for x in [*X, None]:
            behind = x is not None and hide and x @ self.v.toward < 0 and np.linalg.norm(self.v.raw(x)) < hide
            if x is None or behind:
                if len(run) > 1:
                    g.add(VMobject(color=color, stroke_width=sw).set_points_as_corners(run))
                run = []
            else:
                run.append(self.v.p(x))
        return g

    def path(self, color=AMBER, sw=5, hide=0.0, nu=(0, 2 * np.pi)):
        return self._dash([self.pt(x) for x in np.linspace(*nu, 181)], color, sw, hide)

    def disc(self, color=AMBER, op=0.10):
        return Polygon(*[self.v.p(self.pt(x)) for x in np.linspace(0, 2 * np.pi, 120)[:-1]], stroke_width=0, fill_color=color, fill_opacity=op)

    def equator(self, r=None, color=GREYN, op=0.08):
        r = r or self.a
        P = [self.v.p([r * np.cos(x), r * np.sin(x), 0]) for x in np.linspace(0, 2 * np.pi, 120)[:-1]]
        return Polygon(*P, color=color, stroke_width=3, fill_color=color, fill_opacity=op)

    def axes(self, r=1.2, color=GREYN, names=(r"\hat{\mathbf x}", r"\hat{\mathbf y}", r"\hat{\mathbf z}"), size=34):
        return frame3(self.v, lambda: np.eye(3), names, [color] * 3, length=r, live=False, size=size, sw=4)

    def arrow(self, x, color, name=None, size=36, sw=6, off=(0, 0, 0)):
        return Vec3(self.v, lambda: np.asarray(x, float), color, name, size=size, sw=sw, live=False, loff=off)

    def arc(self, u, w, a0, a1, r, color, name=None, size=36, sw=5, out=0.2):
        """An angle from a0 to a1 in the plane of the unit vectors u and w, with a name next to its middle."""
        X = [r * (np.cos(x) * u + np.sin(x) * w) for x in np.linspace(a0, a1, 40)]
        P = [self.v.p(x) for x in X]
        g = VGroup(VMobject(color=color, stroke_width=sw).set_points_as_corners(P[:-2]), arrow2(P[-5], P[-1], color, sw, 0.17))
        if name:
            m = (a0 + a1) / 2
            g.add(MathTex(name, font_size=size, color=color).move_to(self.v.p((r + out) * (np.cos(m) * u + np.sin(m) * w))))
        return g


# -- the scene ---------------------------------------------------------------------------------

class ProBeat(Beat):
    """A passage while it is narrated. ``t.at("words", thing)``: an object fades in, an animation plays."""

    def do(self, *things, rt=0.7):
        anims = [FadeIn(x) if isinstance(x, Mobject) else x for x in things]
        super().do(*anims, rt=rt)


class ProLecture(ScriptedLecture):
    MIN_TEXT, MIN_TEX, MIN_STROKE = 20, 29, 2
    STILL_MAX = 22.0
    BEAT, HEAD_FIRST = ProBeat, True
    sections = ()

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        if "script" in vars(cls) and cls.script is not None:
            cls.sections = tuple(cls.script.chapters)

    def setup(self):
        super().setup()
        self.camera.background_color = "#0b1624"
        rule = Line([CX0, RULE_Y, 0], [CX1, RULE_Y, 0], color=FAINT, stroke_width=2)
        mod, les = self.lecture_id.split(".")
        foot = Text(f"ADCS Academy   |   {int(mod[1:])}.{les[1:]}  {self.title}", font_size=16, color=DIM)
        foot.move_to([CX0, FOOT_Y, 0], aligned_edge=LEFT)
        self.chrome = VGroup(rule, foot)
        self.chrome.chrome = True
        self.add(self.chrome)
        self._steps = VGroup()

    def content(self):
        return [m for m in super().content() if m is not self.chrome and m is not self._steps]

    def _make_heading(self, s):
        h = Text(s, font_size=29, weight="BOLD", color=INK)
        h.move_to([CX0, (HEAD_Y0 + HEAD_Y1) / 2, 0], aligned_edge=LEFT)
        h.is_heading = True
        self._headings.append(h)
        self.remove(self._steps)                                  # progress: one short bar for each section
        n, k = len(self.script.chapters), len(self.chapters) - 1
        self._steps = VGroup(*[Rectangle(width=0.34, height=0.05, stroke_width=0, fill_opacity=1,
                                         fill_color=CYAN if i <= k else FAINT) for i in range(n)]).arrange(RIGHT, buff=0.08)
        self._steps.move_to([CX1, FOOT_Y, 0], aligned_edge=RIGHT)
        self._steps.chrome = True
        self.add(self._steps)
        return h

    def _show_cite(self, cite):
        m = Text(cite, font_size=17, color=DIM).move_to([CX1, CITE_Y, 0], aligned_edge=RIGHT)
        self.clear_cite()
        self.add(m)
        self._cite_mob = m

    # -- layout -------------------------------------------------------------------------------
    def split(self, share=0.5, gap=0.5, box=FULL):
        """The area as a left and a right part."""
        x0, x1, y0, y1 = box
        m = x0 + share * (x1 - x0)
        return (x0, m - gap / 2, y0, y1), (m + gap / 2, x1, y0, y1)

    def ledger(self, box, *items, gap=0.34, valign="top"):
        """Formulas, texts and panels below each other in ``box``. Returns them; nothing is shown yet."""
        x0, x1, y0, y1 = box
        ms = [f(x1 - x0) if callable(f) and not isinstance(f, Mobject) else f for f in items]
        room = (y1 - y0 - sum(m.height for m in ms)) / max(1, len(ms) - 1)
        g = VGroup(*ms).arrange(DOWN, buff=min(gap, max(room, 0.18)), aligned_edge=LEFT)
        if g.height > y1 - y0 + 0.02:
            raise ValueError(f"ledger is too high: {g.height:.2f} > {y1 - y0:.2f}")
        y = {"top": y1, "middle": (y0 + y1 + g.height) / 2}[valign]
        g.move_to([x0, y, 0], aligned_edge=UP + LEFT)
        return ms

    WIDE, KEY = (-6.0, 6.2, -2.9, 2.3), (-5.8, 5.8, -2.5, 2.0)          # a slide of text and formulas, a result
    FIG, TXT = (-6.75, 1.0, -3.2, 2.7), (1.8, 6.75, -3.0, 2.3)          # a plot and the column on its right

    def steps(self, t, parts, box=None, gap=0.6, show=()):
        """A slide that is only a ledger: parts = (("cue", item, other objects ...), ...), in the order of the ledger.

        An empty cue: the part is there from the beginning, together with the objects in ``show``."""
        led = self.ledger(box or self.WIDE, *[p[1] for p in parts], gap=gap)
        self.show([*show, *[x for p, m in zip(parts, led) if not p[0] for x in (m, *p[2:])]])
        for p, m in zip(parts, led):
            if p[0]:
                t.at(p[0], m, *p[2:])
        return led

    def agenda(self, size=28):
        """The sections of the lecture as numbered rows (all of them, also in a preview of one section)."""
        names = [c.title for c in type(self).sections if " · " in c.title]
        dy = min(0.72, 5.3 / len(names))
        out = []
        for i, s in enumerate(names):
            k, name = s.split(" · ", 1)
            y = dy * (len(names) - 1) / 2 - dy * i - 0.2
            r = VGroup(label(k, CYAN, size, weight="BOLD"), label(name, INK, size))
            for m, x, t in ((r[0], -5.4, k), (r[1], -4.7, name)):
                m.align_to([x, 0, 0], LEFT).shift([0, y - _baseline(m, t), 0])
            out.append(r)
        return out

    def recolor(self, *mobs, color=DIM, op=None):
        """Animations that step parts back (or bring them forward again)."""
        return [m.animate.set_color(color) if op is None else m.animate.set_opacity(op) for m in mobs]


__all__ = [n for n in dir() if not n.startswith("_") and n not in ("annotations", "textwrap")]
__all__ += [n for n in ("DEGREES", "ORIGIN", "Create", "Write", "Transform", "ReplacementTransform", "ValueTracker",
                        "SurroundingRectangle", "Arrow", "DashedLine", "TransformMatchingTex", "Indicate", "Rotate", "GrowArrow",
                        "CurvedArrow", "always_redraw")]
from manim import (DEGREES, ORIGIN, Arrow, Create, CurvedArrow, DashedLine, GrowArrow, Indicate, ReplacementTransform, Rotate,  # noqa: E402
                   SurroundingRectangle, Transform, TransformMatchingTex, ValueTracker, Write, always_redraw)
