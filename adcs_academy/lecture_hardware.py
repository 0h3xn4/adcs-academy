"""Pictures for the hardware series (h01): the small drone and its parts, the test stands, a desk, a screen."""

from itertools import combinations

import numpy as np
from manim import *

from adcs_academy.lecture_control import SKIN
from adcs_academy.lecture_estimate import pic
from adcs_academy.lecture_kit import tex, txt
from adcs_academy.lecture_landing import ok
from adcs_academy.lecture_orbits import T, arrow2

GOOD, BAD, KEY, SENSE, POWER, QUIET = "#83C167", "#ff6b6b", "#ffd166", "#7fc4ff", "#ffb454", GREY_B
PCB, DARK, FRAME_, CELL, MARS_ = "#1f5a3c", "#10141b", "#5a6474", "#aeb6c2", "#c1623f"


def _rod(a, b, color, sw):
    return Line(pic(a), pic(b), color=color, stroke_width=sw)


def _box(x, y, w, h, color, r=.08, stroke=None, sw=3):
    return RoundedRectangle(width=w, height=h, corner_radius=min(r, w / 2.01, h / 2.01), color=stroke or color, stroke_width=sw if stroke else 0,
                            fill_color=color, fill_opacity=1).move_to([x, y, 0])


def _put(g, at, k=1.0, deg=0.0):
    """Scale, lean to the right by deg, and move the picture g, which is drawn around the origin."""
    return ok(g.scale(k, about_point=ORIGIN).rotate(-np.radians(deg), about_point=ORIGIN).shift(pic(at)))


# A gyro that lies still, made by the computer: noise N (data sheet of the ICM-42688-P) and a random walk K (an example).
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


class HardwarePictures:
    """Methods for ScriptedLecture. ``at`` is a point (x, y), ``k`` a scale."""

    # -- the drone and its parts -----------------------------------------------------
    def whoop(self, at, k=1.0, deg=0.0, spin=True, props=True, eye=False, load=True):
        """The drone from the side (about 3.4 wide). eye: the laser and the camera under it; load: with its battery."""
        g = VGroup(_rod((-1.1, 0), (1.1, 0), FRAME_, 12 * k))
        if load:
            g.add(_box(0, -.33, 1.05, .34, CELL, stroke=WHITE))
        g.add(_box(0, .16, .8, .13, PCB), Polygon([-.42, .24, 0], [-.22, .6, 0], [.3, .6, 0], [.46, .24, 0], stroke_width=0, fill_color="#8b95a5", fill_opacity=1))
        if eye:
            g.add(_box(.72, -.12, .3, .16, "#111", stroke=SENSE))
        for s in (-1, 1):
            g.add(_box(1.12 * s, -.02, .2, .3, GREY_B))
            if props:
                g.add(_rod((1.12 * s - .47, .2), (1.12 * s + .47, .2), KEY if spin else GREY_A, 7 * k))
                if spin:
                    g.add(Ellipse(width=.94, height=.12, stroke_width=0, fill_color=KEY, fill_opacity=.35).move_to([1.12 * s, .2, 0]))
            g.add(RoundedRectangle(width=1.16, height=.4, corner_radius=.1, color=WHITE, stroke_width=max(4, 5 * k)).move_to([1.12 * s, .1, 0]))
        return _put(g, at, k, deg)

    def blades(self, at, r, color=KEY, deg=0.0, n=3, op=1.0):
        """A propeller from above."""
        g = VGroup()
        for j in range(n):
            b = Ellipse(width=r, height=.3 * r, stroke_width=0, fill_color=color, fill_opacity=op).move_to([r / 2, .05 * r, 0]).rotate(TAU * j / n, about_point=ORIGIN)
            g.add(b)
        g.add(Dot(ORIGIN, radius=.13 * r, color=WHITE))
        return _put(g, at, 1.0, -deg)

    def crash(self, m, a, x1, k=1.0, deg=180.0, floor=-2.4, **kw):
        """The drone m falls from the point a to the floor at x1 and turns over."""
        def pose(s):
            q = np.radians(deg * s)
            low = floor + k * (1.7 * abs(np.sin(q)) + (.55 if np.cos(q) > 0 else .7) * abs(np.cos(q))) + .05
            return self.whoop((a[0] + (x1 - a[0]) * s, max(a[1] + (floor - a[1]) * s * s, low)), k, deg * s, **kw)
        return self.go(m, pose)

    def whoop_top(self, at, k=1.0, deg=0.0, turn=20.0, on=(1, 2, 3, 4), lab=False, board=True, props=True):
        """The drone from above, nose up. Rotors 1 (front right) and 2 (back left) spin to the left, 3 and 4 to the right.
        on: the propellers in colour, the others are grey."""
        g, spots = VGroup(), {1: (1, 1), 2: (-1, -1), 3: (-1, 1), 4: (1, -1)}
        for x, y in spots.values():
            g.add(_rod((0, 0), (1.05 * x, 1.05 * y), FRAME_, 13 * k))
        for i, (x, y) in spots.items():
            c = [1.05 * x, 1.05 * y, 0]
            g.add(Circle(.86, color=WHITE, stroke_width=6 * k, fill_color="#17202c", fill_opacity=1).move_to(c))
            if props:
                g.add(self.blades(c, .74, (POWER if i in (1, 2) else SENSE) if i in on else GREY_D, turn if i in (1, 2) else 60 - turn))
            if lab:
                g.add(txt(str(i), 40, WHITE, weight="BOLD").scale(1 / k).move_to(np.array(c) * 1.95))
        g.add(_box(0, 0, 1.0, 1.0, PCB if board else FRAME_, stroke=WHITE), Triangle(color=KEY, fill_color=KEY, fill_opacity=1, stroke_width=0).scale(.17).move_to([0, .68, 0]))
        if board:
            g.add(_box(0, .05, .4, .4, "#15181d", .03))
        return _put(g, at, k, deg)

    def board(self, at, k=1.0, on=None, names=False):
        """The flight controller from above (3.6 wide). on: the parts in colour: mcu, imu, log, rx, esc. All, if None."""
        g = VGroup(_box(0, 0, 3.6, 3.6, PCB, .25, stroke=WHITE, sw=4), *[Circle(.17, color="#d9b45a", stroke_width=6, fill_color=BLACK, fill_opacity=1).move_to([x, y, 0]) for x in (-1.5, 1.5) for y in (-1.5, 1.5)],
                   _box(0, -1.72, .75, .35, "#c9ced8", .06))
        for name, x, y, w, h, c, s in (("mcu", -.1, .1, 1.25, 1.25, KEY, "MCU"), ("imu", 1.12, .25, .5, .5, SENSE, "IMU"), ("log", -1.25, .25, .55, .75, "#c792ea", "flash"),
                                       ("rx", 0, 1.35, 1.1, .5, GOOD, "RX"), ("esc", 0, -1.05, 2.5, .5, POWER, "ESC")):
            lit = on is None or name in on
            g.add(_box(x, y, w, h, "#15181d", .05, stroke=c if lit else GREY_D, sw=6 if lit else 3))
            if name == "mcu":
                g.add(*[_rod((x + s1 * .7, y - .5 + .2 * j), (x + s1 * .8, y - .5 + .2 * j), "#c9ced8", 5 * k) for s1 in (-1, 1) for j in range(6)])
            if names and lit:
                g.add(txt(s, 30, c).scale(1 / k).move_to([x, y - (h / 2 + .24 if name in ("imu", "log") else 0), 0]))
        return _put(g, at, k)

    def chip(self, at, s, w=2.6, h=1.5, color=KEY, size=40, legs=5):
        """A chip with words on it."""
        g = VGroup(*[_rod((-w / 2 + w * (j + .5) / legs, q * h / 2), (-w / 2 + w * (j + .5) / legs, q * (h / 2 + .18)), "#c9ced8", 9) for j in range(legs) for q in (-1, 1)],
                   _box(0, 0, w, h, "#15181d", .06, stroke=color, sw=5), txt(s, size, color))
        if g[-1].width > w - .3:
            g[-1].scale_to_fit_width(w - .3)
        return ok(g.shift(pic(at)))

    def cell(self, at, k=1.0, level=None, color=GOOD, deg=0.0, fat=0.0):
        """The battery (2.6 x 1.2) with its two wires. level: how full, 0 to 1. fat: how much it has swollen."""
        g = VGroup(ArcBetweenPoints(np.array([1.3, .25, 0]), np.array([2.1, .55, 0]), angle=-.6, color=BAD, stroke_width=9 * k), ArcBetweenPoints(np.array([1.3, -.1, 0]), np.array([2.1, .2, 0]), angle=-.6, color="#444c58", stroke_width=9 * k),
                   _box(2.25, .38, .4, .55, "#e9e4d0", .06))
        if fat:
            g.add(Ellipse(width=2.5, height=1.2 + 2 * fat, stroke_width=0, fill_color=CELL, fill_opacity=1))
        g.add(_box(0, 0, 2.6, 1.2, CELL if level is None else DARK, .15, stroke=WHITE, sw=5))
        if level is not None and level > .02:
            g.add(_box(-1.2 + 1.2 * level, 0, 2.4 * level, 1.0, color, .1))
        return _put(g, at, k, deg)

    def motor(self, at, k=1.0, color=GREY_B, prop=False):
        """A motor from the side (1.6 wide)."""
        g = VGroup(_rod((0, .3), (0, .95), "#e0e4ea", 10 * k), _box(0, 0, 1.6, .75, color, .1, stroke=WHITE, sw=4), *[_rod((x, -.25), (x, .25), DARK, 8 * k) for x in (-.5, -.17, .17, .5)], _box(0, -.52, 1.2, .25, FRAME_, .05))
        if prop:
            g.add(Ellipse(width=3.6, height=.22, stroke_width=0, fill_color=KEY, fill_opacity=.9).move_to([0, .95, 0]))
        return _put(g, at, k)

    def remote(self, at, k=1.0, kill=False, sticks=((0, 0), (0, 0))):
        """The remote control (3.4 wide). The red switch is up; kill: it is flipped."""
        g = VGroup(_rod((0, .9), (0, 1.75), GREY_B, 11 * k), _box(0, 0, 3.4, 1.9, "#2c3440", .35, stroke=WHITE, sw=5))
        for x, (u, v) in zip((-.95, .95), sticks):
            g.add(Circle(.45, color=GREY_B, stroke_width=5, fill_color=DARK, fill_opacity=1).move_to([x, -.1, 0]), _rod((x, -.1), (x + .3 * u, -.1 + .3 * v), GREY_A, 12 * k), Dot([x + .3 * u, -.1 + .3 * v, 0], radius=.15, color=WHITE))
        a = np.array([1.35, .95, 0])
        g.add(Line(a, a + (np.array([.45, .12, 0]) if kill else np.array([-.05, .55, 0])), color=BAD, stroke_width=16 * k), Dot(a, radius=.13, color=BAD))
        return _put(g, at, k)

    def prop_side(self, x0, x1, y, color=KEY):
        return ok(Ellipse(width=x1 - x0, height=.16, stroke_width=0, fill_color=color, fill_opacity=.8).move_to([(x0 + x1) / 2, y, 0]))

    def ingenuity(self, at, k=1.0, deg=0.0, legs=True):
        """The Mars helicopter from the side: two rotors, one over the other, a box, four thin legs."""
        g = VGroup(_rod((0, .2), (0, 1.75), GREY_B, 11 * k), _rod((-1.9, 1.05), (1.9, 1.05), WHITE, 9 * k), _rod((-1.9, 1.45), (1.9, 1.45), WHITE, 9 * k), _box(0, 1.85, .8, .12, "#2f5fb3", .03), _box(0, 0, .75, .7, "#b9a27a", .06, stroke=WHITE))
        if legs:
            g.add(*[_rod((.25 * s, .2), (e * s, -1.0), GREY_B, 7 * k) for s in (-1, 1) for e in (.75, 1.25)])
        return _put(g, at, k, deg)

    # -- people and things ------------------------------------------------------------
    def person(self, at, k=1.0, c=GREY_B, arms="down"):
        """A stick figure; at: the middle of the body. arms: down, up, out."""
        y = {"down": -.35, "up": .75, "out": .15}[arms]
        g = VGroup(Circle(.27, color=c, stroke_width=7, fill_color=DARK, fill_opacity=1).move_to([0, .95, 0]), _rod((0, .68), (0, -.3), c, 8), _rod((0, -.3), (-.38, -1.1), c, 8), _rod((0, -.3), (.38, -1.1), c, 8), _rod((0, .4), (-.55, y), c, 8), _rod((0, .4), (.55, y), c, 8))
        return _put(g, at, k)

    def palm(self, at, k=1.0):
        """An open hand that holds something: its surface is at the point."""
        g = VGroup(_rod((.6, -.5), (2.2, -1.1), "#3b6ea5", 58 * k), _box(0, -.24, 2.6, .42, SKIN, .2), _box(-1.2, -.06, .6, .28, SKIN, .13))
        return _put(g, at, k)

    def finger(self, at, k=1.0, deg=0.0):
        """A finger that points down on the point."""
        return _put(VGroup(_box(0, 1.1, .5, 2.2, SKIN, .24), _box(0, .22, .28, .26, "#f3d6c6", .1)), at, k, deg)

    def cup(self, at, k=1.0, deg=0.0, tea="#b5703a"):
        g = VGroup(Arc(.42, -PI / 2, PI, color=WHITE, stroke_width=11 * k, arc_center=[.75, 0, 0]), Polygon([-.8, .8, 0], [.8, .8, 0], [.6, -.75, 0], [-.6, -.75, 0], color=WHITE, stroke_width=5, fill_color="#d9dee6", fill_opacity=1), Ellipse(width=1.55, height=.24, stroke_width=0, fill_color=tea, fill_opacity=1).move_to([0, .78, 0]))
        return _put(g, at, k, deg)

    def laptop(self, at, k=1.0, lines=(), color=GOOD, size=34):
        """A screen (4.6 x 2.9) with lines of words on it."""
        g = VGroup(Polygon([-2.9, -1.75, 0], [2.9, -1.75, 0], [2.4, -1.45, 0], [-2.4, -1.45, 0], stroke_width=0, fill_color=GREY_B, fill_opacity=1), _box(0, 0, 4.6, 2.9, DARK, .15, stroke=WHITE, sw=6))
        _put(g, at, k)
        if lines:
            w = VGroup(*[txt(s, size, color) for s in lines]).arrange(DOWN, buff=.28, aligned_edge=LEFT)
            if w.width > 4.3 * k:
                w.scale_to_fit_width(4.3 * k)
            g.add(w.move_to(pic(at)))
        return ok(g)

    def screen(self, at, w, h):
        """An empty screen for a curve."""
        return ok(_box(at[0], at[1], w, h, DARK, .15, stroke=GREY_B, sw=5))

    def phone(self, at, k=1.0, deg=0.0, lines=()):
        g = VGroup(_box(0, 0, 1.7, 3.2, "#2c3440", .22, stroke=WHITE, sw=6), _box(0, .05, 1.45, 2.6, DARK, .06))
        _put(g, at, k, deg)
        if lines:
            g.add(VGroup(*[txt(s, 34, KEY) for s in lines]).arrange(DOWN, buff=.2).move_to(pic(at)))
        return ok(g)

    def desk(self, y=-2.0, x0=-6.4, x1=6.4, color="#8a5a2b"):
        return ok(_rod((x0, y), (x1, y), color, 16))

    def floor(self, y=-2.4, x0=-6.5, x1=6.5, color="#5b8c5a"):
        return ok(_rod((x0, y), (x1, y), color, 10))

    def cord(self, a, b, color=GREY_B, sag=.6, sw=7):
        """A loose cable between two points."""
        a, b = pic(a), pic(b)
        return ok(VMobject(color=color, stroke_width=sw).set_points_smoothly([a, .72 * a + .28 * b + .8 * sag * DOWN, .28 * a + .72 * b + .8 * sag * DOWN, b]))

    def tag(self, s, at, color=KEY, size=36):
        """Words on a small sign."""
        m = txt(s, size, color).move_to(pic(at))
        return ok(VGroup(RoundedRectangle(width=m.width + .5, height=m.height + .38, corner_radius=.12, color=color, stroke_width=4, fill_color=DARK, fill_opacity=1).move_to(m), m))

    def fake(self, at=(5.2, 2.5), s="simulated"):
        """The mark on every curve that looks like a measurement and is not one."""
        return self.tag(s, at, GREY_B, 30)

    def knob(self, at, share, k=1.0, color=KEY):
        """A knob with a pointer. share: how far it is turned, 0 to 1."""
        q = np.radians(225 - 270 * share)
        g = VGroup(*[_rod((.78 * np.cos(p), .78 * np.sin(p)), (.98 * np.cos(p), .98 * np.sin(p)), GREY_B, 5) for p in np.radians(225 - 27 * np.arange(11))],
                   Circle(.65, color=WHITE, stroke_width=5, fill_color="#3a424f", fill_opacity=1), _rod((.1 * np.cos(q), .1 * np.sin(q)), (.55 * np.cos(q), .55 * np.sin(q)), color, 10))
        return _put(g, at, k)

    def tick(self, at, k=1.0, color=GOOD):
        p = pic(at)
        return ok(VMobject(color=color, stroke_width=13 * k).set_points_as_corners([p + k * np.array([-.3, .02, 0]), p + k * np.array([-.08, -.22, 0]), p + k * np.array([.36, .32, 0])]))

    def cross_(self, at, k=1.0, color=BAD):
        p = pic(at)
        return ok(VGroup(*[ok(Line(p + .3 * k * a, p - .3 * k * a, color=color, stroke_width=13 * k)) for a in (UL, UR)]))

    def alarm(self, at, k=1.0, s="!"):
        """A warning triangle."""
        return _put(VGroup(Triangle(color=KEY, fill_color=DARK, fill_opacity=1, stroke_width=9).scale(1.0).move_to([0, .1, 0]), txt(s, 80, KEY, weight="BOLD").move_to([0, .02, 0])), at, k)

    def flame(self, at, k=1.0):
        o = [[0, 0, 0], [-.5, .35, 0], [-.42, .95, 0], [-.15, .8, 0], [0, 1.6, 0], [.3, .95, 0], [.45, 1.05, 0], [.5, .4, 0], [0, 0, 0]]
        i = [[0, .08, 0], [-.25, .35, 0], [0, .95, 0], [.25, .4, 0], [0, .08, 0]]
        return _put(VGroup(VMobject(stroke_width=0, fill_color="#ff7a3c", fill_opacity=1).set_points_smoothly(o), VMobject(stroke_width=0, fill_color=KEY, fill_opacity=1).set_points_smoothly(i)), at, k)

    def eye_(self, at, k=1.0, color=WHITE, goggles=False):
        g = VGroup(VMobject(color=color, stroke_width=7, fill_color="#e9edf2", fill_opacity=1).set_points_smoothly([[-1, 0, 0], [0, .55, 0], [1, 0, 0]]).add_points_as_corners([[1, 0, 0]]), VMobject(color=color, stroke_width=7, fill_color="#e9edf2", fill_opacity=1).set_points_smoothly([[-1, 0, 0], [0, -.55, 0], [1, 0, 0]]),
                   Dot(ORIGIN, radius=.42, color="#4a86c5"), Dot(ORIGIN, radius=.2, color=BLACK))
        if goggles:
            g.add(RoundedRectangle(width=2.7, height=1.7, corner_radius=.5, color=KEY, stroke_width=11, fill_color=SENSE, fill_opacity=.25))
        return _put(g, at, k)

    # -- the test stands ----------------------------------------------------------------
    def hinge(self, at, deg=0.0, k=1.0, spin=True, props=True):
        """The drone on a hinge between two posts, seen along the axis. at: the axis."""
        g = VGroup(_rod((0, 0), (0, -2.0), "#8a5a2b", 22 * k), _box(0, -2.1, 2.6, .25, "#8a5a2b", .05))
        g.add(self.whoop((0, .1), 1.0, deg, spin, props), Dot(ORIGIN, radius=.16, color=BAD))
        return _put(g, at, k)

    def ballstand(self, at, deg=0.0, k=1.0, spin=True):
        """The drone on a ball joint. at: the ball."""
        g = VGroup(_rod((0, -.1), (0, -2.0), GREY_B, 20 * k), _box(0, -2.1, 2.6, .25, GREY_B, .05), Circle(.27, color=WHITE, stroke_width=4, fill_color="#9fb4d6", fill_opacity=1), self.whoop((.62 * np.sin(np.radians(deg)), .62 * np.cos(np.radians(deg))), 1.0, deg, spin))
        return _put(g, at, k)

    def tether(self, at, y0=-2.4, deg=0.0, k=1.0, sag=0.0, eye=False):
        """The drone on a string over the floor at the height y0."""
        a = pic(at) + .5 * k * DOWN
        b = np.array([at[0], y0, 0])
        s = VMobject(color=GOOD, stroke_width=6).set_points_smoothly([a, (a + b) / 2 + sag * RIGHT, b])
        return ok(VGroup(s, _box(at[0], y0 + .02, .45, .18, GREY_B, .03), self.whoop(at, k, deg, eye=eye)))

    def beam(self, at, h, half=12.5, color=BAD, op=.3):
        """What the laser sees: a cone of h down from the point."""
        o, w = pic(at), h * np.tan(np.radians(half))
        return ok(Polygon(o, o + np.array([-w, -h, 0]), o + np.array([w, -h, 0]), stroke_width=0, fill_color=color, fill_opacity=op))

    # -- panels: tables, block diagrams, statements ----------------------------------------
    def fit_(self, m, w, smin=.62):
        """Shrink words that are wider than w. A text that needs less than 62 % is too long for the screen."""
        k = w / max(m.width, 1e-6)
        assert k > smin, f"text too long for its place: {getattr(m, 'text', m)}"
        return m.scale(k) if k < 1 else m

    def label_(self, s, size, w, color=WHITE):
        """Words for a box of width w: on two or three lines when one line is too long."""
        m = txt(s, size, color)
        q = s.split()
        if m.width > w and len(q) > 1:
            n = min(len(q), 2 if m.width < 1.9 * w else 3)
            cuts = min(((max(len(" ".join(q[a:b])) for a, b in zip((0, *c), (*c, len(q)))), c) for c in combinations(range(1, len(q)), n - 1)))[1]
            m = VGroup(*[txt(" ".join(q[a:b]), size, color) for a, b in zip((0, *cuts), (*cuts, len(q)))]).arrange(DOWN, buff=.14)
        return self.fit_(m, w)

    @staticmethod
    def at_line(m, x, y):
        """Put words with their left edge at x and their base line at y (a comma or a g must not lift the word)."""
        low = [g.get_bottom()[1] for g, c in zip(m, getattr(m, "text", "")) if c not in "gjpqyQ,;:()[]|/_-+=<>≈×·°\"'"]
        return m.shift([x - m.get_left()[0], y - (np.median(low) if low else m.get_bottom()[1]), 0])

    def points(self, t, items, x=-5.9, y=1.9, dy=1.05, size=40, w=None):
        """Statements, one per cue: (cue, words[, colour of the mark])."""
        for k, ((cue, _, *c), m) in enumerate(zip(items, self.column_([i[1] for i in items], size, w or 5.95 - x))):
            mark = Rectangle(width=.1, height=.52, stroke_width=0, fill_color=c[0] if c else KEY, fill_opacity=1).move_to([x, y - dy * k, 0])
            t.at(cue, FadeIn(mark), FadeIn(self.at_line(m, x + .35, y - dy * k - .15), shift=.15 * RIGHT), rt=.6)

    def column_(self, words, size, w, colors=None):
        """Lines of one column: the longest one decides the size of all of them."""
        g = [txt(s or " ", size, c) for s, c in zip(words, colors or [WHITE] * len(words))]
        wide = max(g, key=lambda m: m.width)
        k = wide.width
        k = self.fit_(wide, w).width / max(k, 1e-6)
        return [m if m is wide else m.scale(k) for m in g]

    def spec(self, t, items, x0=-5.9, x1=.9, x2=6.2, y=1.95, dy=.95, size=36):
        """A table, one line per cue: (cue, name, value[, colour])."""
        A = self.column_([i[1] for i in items], size, x1 - x0 - .3, [GREY_A] * len(items))
        B = self.column_([i[2] for i in items], size, x2 - x1, [i[3] if len(i) > 3 else WHITE for i in items])
        for k, (i, a, b) in enumerate(zip(items, A, B)):
            v = y - dy * k
            g = VGroup(*[self.at_line(m, x, v - .15) for m, x, s in ((a, x0, i[1]), (b, x1, i[2])) if s])
            t.at(i[0], FadeIn(g), FadeIn(ok(Line([x0, v - .47, 0], [x2, v - .47, 0], color=GREY_D, stroke_width=3))), rt=.6)

    def flow(self, t, items, y=.3, x0=-6.3, x1=6.3, h=1.15, gap=.55, size=34, loop=None):
        """Blocks from left to right with arrows, one per cue: (cue, name[, colour]). loop: a cue for the feedback path."""
        n = len(items)
        w = (x1 - x0 - (n - 1) * gap) / n
        X = [x0 + w / 2 + k * (w + gap) for k in range(n)]
        L = [self.label_(i[1], size, w - .3) for i in items]
        q = min(1, *[(h - .3) / m.height for m in L])
        for k, (cue, s, *c) in enumerate(items):
            b = VGroup(RoundedRectangle(width=w, height=h, corner_radius=.08, color=c[0] if c else SENSE, stroke_width=5, fill_color=DARK, fill_opacity=1).move_to([X[k], y, 0]), L[k].scale(q).move_to([X[k], y, 0]))
            a = [FadeIn(ok(arrow2([X[k] - w / 2 - gap + .05, y, 0], [X[k] - w / 2 - .05, y, 0], WHITE, sw=7, tip=.2)))] if k else []
            t.at(cue, FadeIn(ok(b)), *a, rt=.6)
        if loop:
            p = [[X[-1], y - h / 2 - .05, 0], [X[-1], y - h / 2 - .8, 0], [X[0], y - h / 2 - .8, 0]]
            t.at(loop, FadeIn(ok(VGroup(Line(p[0], p[1], color=GREY_B, stroke_width=6), Line(p[1], p[2], color=GREY_B, stroke_width=6), arrow2(p[2], [X[0], y - h / 2 - .05, 0], GREY_B, sw=6, tip=.2)))), rt=.6)

    def eqs(self, t, items, x=0.0, y=1.6, dy=1.3, size=56):
        """Formulas, one per cue: (cue, latex[, colour])."""
        for k, (cue, s, *c) in enumerate(items):
            t.at(cue, FadeIn(self.fit_(tex(s, size=size, color=c[0] if c else WHITE), 12.6).move_to([x, y - dy * k, 0])), rt=.7)

    def title_(self, s, y=2.3, size=40, color=GREY_A, x=0.0):
        """A small heading over a picture."""
        return self.fit_(txt(s, size, color), 12.6).move_to([x, y, 0])

    def top(self, s, *new):
        """A new picture under a small heading."""
        self.show([FadeIn(self.title_(s)), *[FadeIn(m) for m in new]], rt=.4)

    def lane(self, y, spans, names=(), x0=-6.0, k=12.0, color=SENSE, h=.5):
        """One line of a timing diagram: spans are (start, end) as shares of the width."""
        g = VGroup(Line([x0, y - h / 2, 0], [x0 + k, y - h / 2, 0], color=GREY_D, stroke_width=3))
        for j, (a, b) in enumerate(spans):
            g.add(Rectangle(width=max(.05, k * (b - a)), height=h, stroke_width=0, fill_color=color, fill_opacity=.9).move_to([x0 + k * (a + b) / 2, y, 0]))
            if j < len(names):
                g.add(txt(names[j], 30, WHITE).move_to([x0 + k * (a + b) / 2, y + h / 2 + .3, 0]))
        return ok(g)

    # -- lists and small scenes -----------------------------------------------------------
    def steps(self, t, items, x=-3.0, y=1.8, dy=.95, size=44, mark=None):
        """Numbered lines, one per cue: (cue, words)."""
        for k, (cue, s) in enumerate(items, 1):
            m = VGroup(txt(str(k) if mark is None else mark, size, KEY, weight="BOLD"), txt(s, size)).arrange(RIGHT, buff=.4).move_to([x, y - dy * (k - 1), 0], aligned_edge=LEFT)
            t.at(cue, FadeIn(m, shift=.2 * RIGHT), rt=.7)

    def path_(self, now, y=-2.2, names=("bench", "hinge", "ball joint", "tether", "free flight")):
        """The five steps to free flight; now: how many are lit."""
        X = np.linspace(-5.2, 5.2, len(names))
        g = VGroup(_rod((X[0], y), (X[-1], y), GREY_D, 7))
        for i, (x, s) in enumerate(zip(X, names)):
            c = KEY if i < now else GREY_D
            g.add(Dot([x, y, 0], radius=.2, color=c), txt(s, 36, c if i < now else GREY_B).move_to([x, y - .52, 0]))
        return ok(g)

    def lit(self, m, now, y=-2.2):
        """Light the first steps of the picture m of path_()."""
        return self.go(m, lambda a: self.path_(now, y))

    def allan_axes(self, o=(-5.2, -2.3), w=7.4, h=4.2, xr=(0, 3.2), yr=(-4, -2.3), size=30):
        """Two axes that count in powers of ten: (axes, P). P takes the window in seconds and the deviation in deg/s."""
        o = pic(o)

        def P(tau, s):
            return o + np.array([w * (np.log10(tau) - xr[0]) / (xr[1] - xr[0]), h * (np.log10(s) - yr[0]) / (yr[1] - yr[0]), 0])
        g = VGroup(Line(o, o + h * UP, color=GREY_B, stroke_width=4), Line(o, o + w * RIGHT, color=GREY_B, stroke_width=4))
        for d in range(int(np.ceil(xr[0])), int(np.floor(xr[1])) + 1):
            p = P(10. ** d, 10. ** yr[0])
            g.add(Line(p, p + .12 * UP, color=GREY_B, stroke_width=4), txt(f"{10. ** d:g} s", size, GREY_B).move_to(p + .38 * DOWN))
        for d in range(int(np.ceil(yr[0])), int(np.floor(yr[1])) + 1):
            p = P(10. ** xr[0], 10. ** d)
            g.add(Line(p, p + .12 * RIGHT, color=GREY_B, stroke_width=4), txt(f"{10. ** d:.{-d}f}", size, GREY_B).next_to(p, LEFT, buff=.12))
        return ok(g), P


__all__ = ["HardwarePictures", "GOOD", "BAD", "KEY", "SENSE", "POWER", "QUIET", "PCB", "DARK", "FRAME_", "CELL", "MARS_", "T", "ok", "pic", "tex", "arrow2",
           "N_GYRO", "K_GYRO", "GYRO_HZ", "GYRO_T", "quiet_gyro", "adev"]
