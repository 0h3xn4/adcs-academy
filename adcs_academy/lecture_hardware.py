"""Drawings and slide helpers of the drone videos (series h01), in the style of ``lecture_pro``.

The parts are technical drawings of a generic vehicle, not photos or drawings of a product. ``at`` is the centre on
the slide and ``k`` the scale. Curves that look like measurements come from a simulation and carry ``simulated``.
"""

from __future__ import annotations

import numpy as np
from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, Arc, Circle, DashedLine, Dot, FadeIn, FadeOut, Line, Mobject, Polygon, Rectangle,
                   RoundedRectangle, Text, VGroup, VMobject)
from manim.animation.animation import Animation

from adcs_academy.lecture_pro import (AMBER, BODY, C1, CITE_Y, CX0, CX1, CY0, CY1, CYAN, DIM, ERR, FAINT, FOOT_Y, FULL, INK, LABEL, OKAY, PANEL, Plot,
                                      ProLecture, Solid, Table, View, arrow2, box_faces, bullet, callout, eq, label, link, node, para)

METAL, STEEL, BOARD = "#8792a1", "#5c6878", "#1d4a3a"
MODULE = "ADCS Academy   |   Drone lab"

# A gyro at rest, computed: noise N (datasheet of the ICM-42688-P) and a random walk K (an example).
N_GYRO, K_GYRO, GYRO_HZ, GYRO_T = .0028, 2e-5, 10., 10800.       # deg/s/sqrt(Hz), deg/s/sqrt(s), Hz, s


def quiet_gyro(rng, n=N_GYRO, k=K_GYRO, hz=GYRO_HZ, T=GYRO_T):
    """The rate (deg/s) that a gyro at rest reports."""
    m, dt = int(T * hz), 1 / hz
    return n / np.sqrt(dt) * rng.standard_normal(m) + np.cumsum(k * np.sqrt(dt) * rng.standard_normal(m))


def adev(w, taus, hz=GYRO_HZ):
    """Overlapping Allan deviation of the rate w for the window lengths taus (s)."""
    th, out = np.concatenate([[0], np.cumsum(w) / hz]), []
    for m in np.round(np.asarray(taus) * hz).astype(int):
        d = th[2 * m:] - 2 * th[m:-m] + th[:-2 * m]
        out.append(np.sqrt(np.mean(d * d) / 2) * hz / m)
    return np.array(out)


# -- drawings ----------------------------------------------------------------------------------

def _ln(a, b, color=DIM, sw=4):
    return Line([*a, 0], [*b, 0], color=color, stroke_width=sw)


def _rect(x, y, w, h, fill=PANEL, stroke=DIM, sw=2.5, r=0.04):
    return RoundedRectangle(width=w, height=h, corner_radius=min(r, w / 2.1, h / 2.1), stroke_color=stroke, stroke_width=sw, fill_color=fill,
                            fill_opacity=1).move_to([x, y, 0])


def _put(g, at, k, deg=0.0):
    return g.scale(k, about_point=ORIGIN).rotate(-np.radians(deg), about_point=ORIGIN).shift([at[0], at[1], 0])


ROTORS = {1: (1, 1, 1), 2: (-1, -1, 1), 3: (-1, 1, -1), 4: (1, -1, -1)}            # x right, y forward, +1: counterclockwise


def quad_top(at=(0, 0), k=1.0, deg=0.0, num=False, turn=False, props=True, hi=()):
    """The vehicle from above, front up (about 3.8 wide). num: motor numbers, turn: directions of rotation, hi: motors in amber."""
    g = VGroup()
    for x, y, _ in ROTORS.values():
        g.add(_ln((0, 0), (x, y), STEEL, max(2.5, 9 * k)))
    for i, (x, y, s) in ROTORS.items():
        col = AMBER if i in hi else METAL
        g.add(Circle(0.86, stroke_color=col, stroke_width=4, fill_color="#0f1d30", fill_opacity=1).move_to([x, y, 0]))
        if props:
            for j in range(3):
                a = np.radians(120 * j + (25 if s > 0 else 65))
                g.add(_ln((x, y), (x + 0.72 * np.cos(a), y + 0.72 * np.sin(a)), col, max(2.5, 6 * k)))
        g.add(Circle(0.15, stroke_color=DIM, stroke_width=2.5, fill_color=PANEL, fill_opacity=1).move_to([x, y, 0]))
        if turn:
            a0, da = (np.radians(200), np.radians(140) * s) if s > 0 else (np.radians(340), np.radians(140) * s)
            arc = Arc(0.52, a0, da, arc_center=[x, y, 0], color=CYAN if s > 0 else AMBER, stroke_width=4)
            e = np.array([x + 0.52 * np.cos(a0 + da), y + 0.52 * np.sin(a0 + da), 0])
            d = s * np.array([-np.sin(a0 + da), np.cos(a0 + da), 0])
            n = np.array([-d[1], d[0], 0])
            g.add(arc, Polygon(e + 0.18 * d, e + 0.1 * n, e - 0.1 * n, stroke_width=0, fill_color=arc.get_color(), fill_opacity=1))
        if num:
            g.add(label(str(i), INK, 26, weight="BOLD").scale(1 / k).move_to([1.98 * x, 1.6 * y, 0]))
    g.add(_rect(0, 0, 0.95, 0.95, BOARD, METAL), _rect(0, 0, 0.36, 0.36, "#0a1422", DIM, 2),
          Polygon([-0.16, 0.6, 0], [0.16, 0.6, 0], [0, 0.88, 0], stroke_width=0, fill_color=AMBER, fill_opacity=1))
    return _put(g, at, k, deg)


def quad_side(at=(0, 0), k=1.0, deg=0.0, props=True, sensor=False, battery=True, hi=None):
    """The vehicle from the side (3.6 wide), leaning to the right by deg. sensor: range and flow module below the frame."""
    g = VGroup(_rect(0, 0, 2.3, 0.09, STEEL, STEEL))
    for s in (-1, 1):
        g.add(_rect(1.14 * s, 0.16, 1.24, 0.42, "#0f1d30", METAL, 3), _rect(1.14 * s, 0.02, 0.24, 0.24, METAL, DIM, 2))
        if props:
            g.add(_ln((1.14 * s - 0.52, 0.27), (1.14 * s + 0.52, 0.27), INK, max(2.5, 5 * k)))
    if battery:
        g.add(_rect(0, -0.27, 1.05, 0.34, AMBER if hi == "battery" else METAL, DIM))
    g.add(_rect(0, 0.14, 0.86, 0.1, BOARD, DIM, 2), Polygon([-0.42, 0.22, 0], [-0.24, 0.56, 0], [0.28, 0.56, 0], [0.46, 0.22, 0], stroke_color=DIM,
                                                          stroke_width=2.5, fill_color=PANEL, fill_opacity=1))
    if sensor:
        g.add(_rect(0.74, -0.15, 0.26, 0.2, "#0a1422", CYAN))
    return _put(g, at, k, deg)


def quad3d(view, getR=lambda: np.eye(3), scale=1.0, live=False, center=(0, 0, 0), props=True):
    """The vehicle in perspective: body axis 1 forward, 2 right, 3 down (so the drawing has its top at -3). props=False: without propellers."""
    f = []
    a = np.linspace(0, 2 * np.pi, 21)
    for sx in (1, -1):
        for sy in (1, -1):
            c = np.array([0.72 * sx, 0.72 * sy, 0.0])
            for q0, q1 in zip(a, a[1:]):
                m = (q0 + q1) / 2
                n = np.array([np.cos(m), np.sin(m), 0])
                p = [c + 0.6 * np.array([np.cos(q), np.sin(q), 0]) + [0, 0, z] for q, z in ((q0, 0.12), (q0, -0.12), (q1, -0.12), (q1, 0.12))]
                f.append((np.array(p), n, METAL))
            f.append((np.array([c + 0.6 * np.array([np.cos(q), np.sin(q), 0]) + [0, 0, -0.12] for q in a[:-1]]), np.array([0, 0, -1.0]), "#22324a"))
            star = []                                                                              # one face per propeller, so that the duct never hides a blade
            for j in range(3 if props else 0):
                q = np.radians(120 * j + (20 if sx * sy > 0 else 60))
                u, w = np.array([np.cos(q), np.sin(q), 0]), np.array([-np.sin(q), np.cos(q), 0])
                star += [c - 0.05 * w, c + 0.52 * u - 0.09 * w, c + 0.52 * u + 0.09 * w, c + 0.05 * w]
            if star:
                f.append((np.array(star) + [0, 0, -0.16], np.array([0, 0, -1.0]), "#dfe4ea"))
    f += box_faces((0, 0, 0.12), (0.8, 0.42, 0.2), "#a9b7c6") + box_faces((0, 0, -0.06), (0.52, 0.52, 0.14), BOARD)
    f += box_faces((0.05, 0, -0.24), (0.4, 0.3, 0.22), {"+1": "#c3ccd6", "*": METAL})
    return Solid(view, getR, f, scale, live, center)


def pcb(at=(0, 0), k=1.0, on=None, names=True):
    """The flight controller from above (3.6 wide). on: the units in colour (mcu, imu, log, rx, esc). ``g.unit[name]`` is a unit."""
    g = VGroup(_rect(0, 0, 3.6, 3.6, "#12302a", METAL, 3, 0.2), *[Circle(0.16, stroke_color=DIM, stroke_width=3, fill_color="#0b1624", fill_opacity=1)
                                                                 .move_to([x, y, 0]) for x in (-1.5, 1.5) for y in (-1.5, 1.5)],
               _rect(0, -1.72, 0.7, 0.3, "#c9ced8", DIM, 2))
    unit_ = {}
    for name, x, y, w, h, s in (("mcu", -0.1, 0.1, 1.25, 1.25, "MCU"), ("imu", 1.12, 0.25, 0.55, 0.55, "IMU"), ("log", -1.2, 0.25, 0.68, 0.8, "Flash"),
                                ("rx", 0, 1.3, 1.2, 0.5, "RX"), ("esc", 0, -1.05, 2.5, 0.5, "ESC")):
        lit = on is None or name in on
        u = VGroup(_rect(x, y, w, h, "#0a1422", CYAN if lit else DIM, 3 if lit else 2))
        if names:
            t = label(s, INK if lit else DIM, 21).scale(1 / k)
            if t.width > 0.94 * w:
                t.scale(0.94 * w / t.width)
            u.add(t.move_to([x, y, 0]))
        unit_[name] = u
        g.add(u)
    g = _put(g, at, k)
    g.unit = unit_
    return g


def ingenuity(at=(0, 0), k=1.0):
    """The Mars helicopter from the side: two coaxial rotors, fuselage, four legs."""
    g = VGroup(_ln((0, 0.2), (0, 1.8), METAL, 7 * k), _ln((-1.9, 1.05), (1.9, 1.05), INK, 6 * k), _ln((-1.9, 1.42), (1.9, 1.42), INK, 6 * k),
               _rect(0, 1.85, 0.85, 0.09, "#2b5590", DIM, 2), *[_ln((0.25 * s, 0.1), (e * s, -1.0), METAL, 5 * k) for s in (-1, 1) for e in (0.75, 1.25)],
               _rect(0, 0, 0.75, 0.7, "#6b6452", DIM))
    return _put(g, at, k)


def hinge(at=(0, 0), deg=0.0, k=1.0, props=True):
    """The vehicle on the hinge stand, seen along the axis. at: the axis."""
    g = VGroup(_rect(0, -1.0, 0.22, 2.0, STEEL, DIM), _rect(0, -2.08, 2.8, 0.2, STEEL, DIM), quad_side((0, 0.12), 1.0, deg, props),
               Circle(0.13, stroke_color=INK, stroke_width=3, fill_color=AMBER, fill_opacity=1))
    return _put(g, at, k)


def ballstand(at=(0, 0), deg=0.0, k=1.0):
    """The vehicle on the ball joint. at: the centre of the ball."""
    a = np.radians(deg)
    g = VGroup(_rect(0, -1.05, 0.16, 1.9, STEEL, DIM), _rect(0, -2.08, 2.8, 0.2, STEEL, DIM), quad_side((0.62 * np.sin(a), 0.62 * np.cos(a)), 1.0, deg),
               Circle(0.2, stroke_color=INK, stroke_width=3, fill_color=AMBER, fill_opacity=1))
    return _put(g, at, k)


def ground(x0, x1, y, hatch=True):
    g = VGroup(_ln((x0, y), (x1, y), DIM, 4))
    if hatch:
        g.add(*[_ln((x, y), (x - 0.15, y - 0.18), FAINT, 2) for x in np.arange(x0 + 0.25, x1, 0.3)])
    return g


def tether(at, y0, k=1.0, deg=0.0, sag=0.0, sensor=False, anchor=None):
    """The vehicle on a tether to a mass on the floor at the height y0."""
    a = np.array([at[0], at[1] - 0.44 * k, 0])
    b = np.array([at[0] if anchor is None else anchor, y0 + 0.2, 0])
    s = VMobject(color=AMBER, stroke_width=3).set_points_smoothly([a, (a + b) / 2 + sag * RIGHT, b])
    return VGroup(s, _rect(b[0], y0 + 0.1, 0.55, 0.2, STEEL, DIM), quad_side(at, k, deg, sensor=sensor))


def cone(at, h, half=12.5, color=ERR, op=0.22, deg=0.0):
    """The field of view of the range sensor: a cone of the length h below the point, tilted by deg."""
    o, w = np.array([*at, 0.0]), h * np.tan(np.radians(half))
    return Polygon(o, o + [-w, -h, 0], o + [w, -h, 0], stroke_width=0, fill_color=color, fill_opacity=op).rotate(-np.radians(deg), about_point=o)


def dimline(a, b, s, side=RIGHT, color=AMBER, size=LABEL, buff=0.12):
    """A dimension line with arrow heads at both ends and its value."""
    a, b = np.array([*a, 0.0]), np.array([*b, 0.0])
    m = (a + b) / 2
    return VGroup(arrow2(m, a, color, 3, 0.15), arrow2(m, b, color, 3, 0.15), label(s, color, size).next_to(m, side, buff=buff))


# -- slides --------------------------------------------------------------------------------------

def head(s, color=CYAN, size=27):
    """A heading inside a slide (for a ledger)."""
    return lambda w: para(s, w, size, color, weight="BOLD")


class HardwareProLecture(ProLecture):
    """An engineering slide lecture on the drone, with a footer that names the lab series."""

    def setup(self):
        super().setup()
        _, n = self.lecture_id.split(".")
        foot = Text(f"{MODULE} {n[1:]}   |   {self.title}", font_size=16, color=DIM).move_to([CX0, FOOT_Y, 0], aligned_edge=LEFT)
        self.chrome.remove(self.chrome[1]).add(foot)

    def show(self, new=(), keep=(), rt=0.6):
        super().show(new, keep, rt)

    def lines(self, t, items, rt=0.7):
        """Parts with their cues, in any order: [("spoken words", part, ...), ...]. Each part appears when its words are spoken."""
        for cue, *parts in sorted(items, key=lambda i: t.passage.when(i[0], 1, False)):
            t.at(cue, *[p for p in parts if p is not None], rt=rt)

    def simulated(self, at=(CX1, 2.55), s="simulated"):
        """The mark on every curve that isn't a measurement."""
        m = label(s, AMBER, 21)
        b = RoundedRectangle(width=m.width + 0.3, height=0.42, corner_radius=0.06, stroke_color=AMBER, stroke_width=2, fill_opacity=0)
        return VGroup(b, m.move_to(b)).move_to([*at, 0], aligned_edge=RIGHT)

    def cover(self, n, drawing, *rows):
        """The title slide: (head, rows) with the drawing on the right."""
        kicker = label(f"Drone lab   |   Video {n} of 9", CYAN, 25)
        title = para(self.title, 7.0, 44, weight="BOLD")
        g = VGroup(kicker, title).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 2.45, 0], aligned_edge=UP + LEFT)
        ms = [bullet(s)(6.6) for s in rows]
        if ms:
            VGroup(*ms).arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(g, DOWN, buff=0.6, aligned_edge=LEFT)
        self.show([g, drawing])
        return ms

    def table(self, head_, rows, at=(CX0, 2.35), align=None, size=25, dy=0.72, width=13.5, colors=None, gap=0.4):
        """A table with its upper left corner at ``at``."""
        while True:                                      # a table that is too wide gets smaller letters, but never less than MIN_TEXT
            try:
                return Table(head_, rows, align, size, dy, colors, width, gap).move_to([*at, 0], aligned_edge=UP + LEFT)
            except ValueError:
                size -= 1
                if size < self.MIN_TEXT:
                    raise

    def chain(self, names, y=1.0, x0=CX0, x1=CX1, h=1.05, gap=0.75, colors=None, size=LABEL + 1):
        """Blocks from left to right. Each part is a block together with the arrow that leads to it. names: text or (text, subtitle)."""
        n, w = len(names), (x1 - x0 - gap * (len(names) - 1)) / len(names)
        out, last = [], None
        for i, s in enumerate(names):
            s, sub = s if isinstance(s, tuple) else (s, None)
            b = node(s, w, h, (colors or {}).get(i, DIM), sub, size, at=(x0 + w / 2 + i * (w + gap), y))
            out.append(VGroup(*([link(last, b)] if last else []), b))
            out[-1].box = b.box
            last = b
        return out

    def two(self, a, b, y1=2.2, share=0.5):
        """Two columns of bullets with headings: ((heading, item, ...), (heading, item, ...))."""
        L, R = self.split(share, 0.7)
        return [self.ledger((B[0], B[1], CY0, y1), head(c[0]), *[x if callable(x) else bullet(x) for x in c[1:]]) for B, c in ((L, a), (R, b))]

    def objectives(self, t, *items):
        """The last slide of the introduction: [("spoken words", text), ...]."""
        g = self.ledger((-5.6, 5.8, CY0, 1.9), head("Objectives"), *[bullet(s, size=29) for _, s in items], gap=0.5)
        self.show([g[0]])
        for (cue, _), m in zip(items, g[1:]):
            t.at(cue, m)

    def sections_(self, t, *cues):
        """The agenda: one cue per section."""
        rows = self.agenda()
        self.show([])
        for cue, r in zip(cues, rows, strict=True):
            t.at(cue, r)

    def results(self, t, *items, title="Results", size=28):
        """Panels below each other: [("spoken words", text, colour), ...]."""
        g = self.ledger((-6.0, 6.0, CY0, 2.2), head(title), *[callout(s, c, size) for _, s, c in items], gap=0.4)
        self.show([g[0]])
        for (cue, *_), m in zip(items, g[1:]):
            t.at(cue, m)


from adcs_academy.lecture_pro import *  # noqa: E402, F403

__all__ = [n for n in dir() if not n.startswith("_") and n not in ("annotations", "Animation", "Mobject")]
__all__ += ["Rectangle", "RoundedRectangle", "Polygon", "Line", "Circle", "Arc", "Dot"]
