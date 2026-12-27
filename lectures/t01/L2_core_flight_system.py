"""t01.L2 - NASA's core Flight System: the pictures.

The words are in L2_core_flight_system.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). The curves are measured: our own controller for one axis ran on the real cFS v7.0.1 (Linux), and the
samples are stored below. A second model of the same loop, computed here, checks them.

Examiner rule: the controller appears only as "an error, a rate and a sum over time". No gain formula, no answer to a drill or to a
question of a lesson is shown. No NASA logo and no NASA picture is used; all drawings are our own.
Sources: L2_core_flight_system.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_attitude import *
from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_kit import *
from adcs_academy.lecture_landing import *
from adcs_academy.lecture_orbits import *

CTRL, SENS, LOG_, BUS_, GOOD, BAD, WATCH, SAFE = EST, "#7fc4ff", "#c792ea", "#9fb4d6", GREEN, "#ff6b6b", "#ffb454", "#5fd3bc"
DARK_ = "#10141b"


# ---- the measured runs: one sample per second (momentum run: one per two seconds). Angles in degrees, momentum in N m s
A_DEG = [0.0, 0.02, 0.14, 0.69, 1.5, 2.45, 3.45, 4.49, 5.55, 6.61, 7.67, 8.73, 9.8, 10.87, 11.94, 13.0, 14.07, 15.14, 16.2, 17.27, 18.29, 19.14, 19.78, 20.2, 20.45, 20.56, 20.57, 20.53, 20.45, 20.36, 20.28, 20.21, 20.15, 20.11, 20.08, 20.06, 20.04, 20.04, 20.03, 20.03, 20.03, 20.02, 20.02, 20.02, 20.02, 20.02, 19.86, 19.53, 19.11, 18.65, 18.17, 17.69, 17.2, 16.7, 16.21, 15.71, 15.21, 14.72, 14.22, 13.73, 13.23, 12.73, 12.24, 11.74, 11.24, 10.75, 10.25, 9.76, 9.26, 8.76, 8.27, 7.77, 7.27, 6.78, 6.28, 5.79, 5.29, 4.79, 4.3, 3.8, 3.3, 2.81, 2.31, 1.82, 1.3, 0.79, 0.34, -0.01, -0.24, -0.38, -0.44, -0.44, -0.41, -0.36, -0.3, -0.24, -0.19, -0.15]
B_DEG = [0.0, 0.02, 0.14, 0.69, 1.5, 2.45, 3.45, 4.49, 5.55, 6.61, 7.67, 8.63, 9.4, 9.95, 10.3, 10.49, 10.56, 10.55, 10.49, 10.41, 10.32, 10.25, 10.18, 10.13, 10.09, 10.07, 10.05, 10.04, 10.03, 10.03, 10.02, 10.02, 10.02, 10.02, 10.02, 10.02, 10.01, 10.01, 10.01, 10.01, 10.01, 10.01, 10.01, 10.01, 10.0, 10.0, 10.0, 10.01, 10.06, 10.16, 10.3, 10.5, 10.74, 10.91, 10.82, 10.6, 10.35, 10.11, 9.92, 9.79, 9.72, 9.69, 9.69, 9.71, 9.74, 9.78, 9.82, 9.87, 9.96, 10.09, 10.28, 10.51, 10.79, 11.12, 11.5, 11.92, 12.39, 12.65, 12.48, 11.96, 11.32, 10.73, 10.24, 9.89, 9.66, 9.54, 9.5, 9.52, 9.57, 9.63, 9.7, 9.76, 9.81, 9.86, 9.89, 9.91]
B0_DEG = [0.0, 0.02, 0.14, 0.69, 1.5, 2.45, 3.45, 4.49, 5.55, 6.61, 7.67, 8.63, 9.4, 9.95, 10.3, 10.49, 10.56, 10.55, 10.49, 10.41, 10.32, 10.25, 10.18, 10.13, 10.09, 10.07, 10.05, 10.04, 10.03, 10.03, 10.02, 10.02, 10.02, 10.02, 10.02, 10.02, 10.01, 10.01, 10.01, 10.01, 10.01, 10.01, 10.01, 10.01, 10.0, 10.0, 10.0, 10.01, 10.06, 10.16, 10.3, 10.5, 10.74, 10.89, 10.63, 10.03, 9.26, 8.41, 7.52, 6.6, 5.68, 4.75, 3.82, 2.89, 1.99, 1.22, 0.63, 0.19, -0.19, -0.52, -0.8, -1.04, -1.23, -1.37, -1.46, -1.51, -1.5, -1.29, -0.9, -0.46, -0.07, 0.23, 0.43, 0.54, 0.57, 0.56, 0.51, 0.45, 0.38, 0.31, 0.25, 0.2, 0.16, 0.13, 0.11, 0.09]
E_H = [0.0, 0.012, 0.035, 0.061, 0.084, 0.105, 0.124, 0.143, 0.163, 0.182, 0.202, 0.221, 0.241, 0.261, 0.281, 0.301, 0.321, 0.341, 0.361, 0.381, 0.401, 0.421, 0.441, 0.461, 0.481, 0.501, 0.521, 0.541, 0.561, 0.581, 0.601, 0.621, 0.641, 0.661, 0.681, 0.701, 0.721, 0.741, 0.761, 0.781, 0.801, 0.821, 0.841, 0.861, 0.881, 0.901, 0.921, 0.941, 0.961, 0.981, 1.001, 1.021, 1.041, 1.025, 0.975, 0.919, 0.87, 0.827, 0.788, 0.751, 0.713, 0.675, 0.636, 0.597, 0.557, 0.517, 0.477, 0.438, 0.398, 0.358, 0.318, 0.278, 0.238, 0.198, 0.158, 0.118, 0.078, 0.041, 0.05, 0.083, 0.118, 0.145, 0.167, 0.185, 0.203, 0.22, 0.239, 0.258, 0.277]
E_DEG = [0.0, 0.07, 0.14, 0.17, 0.15, 0.12, 0.09, 0.06, 0.04, 0.03, 0.02, 0.02, 0.01, 0.01, 0.01, 0.01, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.0, -0.2, -0.42, -0.5, -0.46, -0.37, -0.26, -0.18, -0.13, -0.09, -0.06, -0.05, -0.04, -0.03, -0.02, -0.02, -0.01, -0.01, -0.01, -0.0, -0.0, -0.0, -0.0, -0.0, -0.0, 0.03, 0.26, 0.45, 0.5, 0.44, 0.34, 0.24, 0.17, 0.11, 0.08, 0.06, 0.04]

A_DEG, B_DEG, B0_DEG, E_H, E_DEG = map(np.array, (A_DEG, B_DEG, B0_DEG, E_H, E_DEG))
T_GONE, T_BACK = 46.0, 52.4                                                 # s: the restart command, the first command afterwards


def axis_run(n, target, rate=lambda t: .01745, gone=(), forget=None, J=12.0, dist=.01, h=.1):
    """The same loop once more, without cFS: kp 3, kd 8.4, ki 0.3, torque limit 0.1 N m, one step behind like on the bus."""
    a = w = u = s = 0.0
    hw, age, A, H = 0.0, 5, [], []
    for k in range(n):
        t = k * h
        age += 1
        if age > 5:
            u = 0.0
        w += (u + dist) / J * h
        a += w * h
        hw -= u * h
        A.append(np.degrees(a)), H.append(hw)
        if any(p <= t < q for p, q in gone):
            continue
        goal = np.radians(target(t))
        if forget and t >= forget:
            goal = 0.0
            if s and t < forget + h:
                s = 0.0
        e = a - goal
        if abs(e) < .035:
            s += .3 * e * h
        lim = rate(t) * 8.4 / 3
        u = float(np.clip(-3 * np.clip(e, -lim, lim) - 8.4 * w - s, -.1, .1))
        age = 0
    return np.array(A), np.array(H)


# slope of the two turns of run A, and the model of the same loop next to the measured curves
assert abs((A_DEG[18] - A_DEG[10]) / 8 - 1.07) < .02 and abs((A_DEG[75] - A_DEG[55]) / 20 + .496) < .01
_a, _ = axis_run(970, lambda t: 20 if 1.5 <= t < 44.9 else 0, lambda t: .01745 if t < 44 else .00873)
assert np.abs(_a[::10] - A_DEG[:97]).max() < .1
_b, _ = axis_run(650, lambda t: 10 if t >= 1.5 else 0, gone=((T_GONE, T_BACK),))
assert np.abs(_b[::10] - B_DEG[:65]).max() < .1
_c, _ = axis_run(650, lambda t: 10 if t >= 1.5 else 0, gone=((T_GONE, T_BACK),), forget=T_BACK)
assert np.abs(_c[::10] - B0_DEG[:65]).max() < .25
_, _h = axis_run(1000, lambda t: 0)
assert np.abs(_h[::20] - E_H[:50]).max() < .002 and E_H[49] < 1 < E_H[50]    # one newton metre second after 100 s
assert round(B_DEG[46:60].max() - 10, 1) == .9 and abs(B0_DEG[66]) < 1    # after 66 s the test went on with other commands
GOT, LOST = 60, 217
assert GOT + LOST == 277 and round(3.9 * .5, 1) in (1.9, 2.0)


class Lecture(LandingPictures, ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "open.3": "neither of them",
        "open.4": "the repair",
        "open.6": "the base below it",
        "open.7": "open to everybody",
        "open.8": "what you should know",
        "why.3": "the easy way",
        "why.7": "a team looks back",
        "layers.1": "think of a house",
        "layers.3": "the foundation",
        "layers.7": "only the bottom",
        "layers.8": "what we have run",
        "bus.3": "a list that never ends",
        "bus.8": "none",
        "bus.9": "a simulator in its place",
        "full.2": "two limits",
        "full.5": "277 messages later",
        "full.7": "what if it's yours?",
        "full.10": "look at the header",
        "app.7": "inside the controller",
        "tables.2": "a new program?",
        "tables.4": "ten times a second",
        "crash.1": "now we get rude",
        "crash.4": "longer than you think",
        "crash.13": "a reset of the computer",
                "guard.9": "two traps",
        "limits.6": "nothing",
        "recap.7": "a question for you",
    }

    # ============================================================ shared pictures
    def app(self, s, at, c=CTRL, w=2.7, h=1.1, size=38):
        g = self.block(s, at, c, w, h, size)
        if g[1].width > w - .6:
            g[1].scale_to_fit_width(w - .6)
        return ok(g)

    def bus(self, y=-.6, x0=-6.2, x1=6.2, name=True):
        g = VGroup(RoundedRectangle(width=x1 - x0, height=.62, corner_radius=.3, stroke_width=0, fill_color="#33415c", fill_opacity=1).move_to([(x0 + x1) / 2, y, 0]))
        if name:
            g.add(T("software bus", (x0 + x1) / 2 - 2, y, 34, BUS_))
        return ok(g)

    def post(self, at, c=SENS, k=1.0):
        """A message: an envelope."""
        w, h = .8, .5
        return ok(VGroup(Rectangle(width=w, height=h, color=WHITE, stroke_width=3, fill_color=c, fill_opacity=1), VMobject(color=DARK_, stroke_width=4).set_points_as_corners([[-w / 2, h / 2, 0], [0, -.05, 0], [w / 2, h / 2, 0]])).scale(k).shift(pic(at)))

    def wire(self, a, b, c=GREY_B, sw=6):
        return ok(Line([*a, 0], [*b, 0], color=c, stroke_width=sw))

    def arrow(self, a, b, c=WHITE, sw=8):
        return ok(arrow2(pic(a), pic(b), c, sw=sw, tip=.27))

    def pipe(self, at, n, cap=4, c=SENS, w=.95, color=GREY_B):
        """A mailbox for cap messages, n are in it. The oldest is on the right."""
        g = VGroup()
        for i in range(cap):
            x = at[0] + (i - (cap - 1) / 2) * w
            g.add(Rectangle(width=w, height=.8, color=color, stroke_width=5, fill_color=DARK_, fill_opacity=1).move_to([x, at[1], 0]))
            if i >= cap - n:
                g.add(self.post((x, at[1]), c, .85))
        return ok(g)

    def craft(self, at, deg=0.0, k=1.5, on=True):
        """The satellite from above, with its wheel."""
        w = VGroup(Circle(.27, color=GOOD if on else BAD, stroke_width=7, fill_color=DARK_, fill_opacity=1), Line([-.27, 0, 0], [.27, 0, 0], color=GOOD if on else BAD, stroke_width=5)).scale(k)
        return ok(VGroup(self.craft_top(ORIGIN, deg, k), w).shift(pic(at)))

    def slip(self, rows, at, w=4.6, size=36, color=GREY_B, colors=None):
        """A table on a card: (left, right) in every row."""
        n, dy = len(rows), .78 * size / 36
        g = VGroup(RoundedRectangle(width=w, height=dy * n + .3, corner_radius=.12, color=color, stroke_width=5, fill_color=DARK_, fill_opacity=1))
        for i, (a, b) in enumerate(rows):
            y, c = (n - 1) / 2 * dy - i * dy, (colors or {}).get(i, WHITE)
            g.add(txt(a, size, c).move_to([-w / 2 + .3, y, 0], aligned_edge=LEFT), txt(b, size, c).move_to([w / 2 - .3, y, 0], aligned_edge=RIGHT))
        return ok(g.shift(pic(at)))

    def safe(self, at, k=1.0, s=("target", "disturbance"), full=True):
        g = VGroup(RoundedRectangle(width=3.4, height=2.0, corner_radius=.18, color=SAFE, stroke_width=9, fill_color=DARK_, fill_opacity=1))
        if full:
            g.add(*[txt(x, 38, SAFE).move_to([0, .4 - .8 * i, 0]) for i, x in enumerate(s)])
        return ok(g.scale(k).shift(pic(at)))

    LAY = (("the computer", GREY_B), ("foundation", WATCH), ("frame", SENS), ("rooms", CTRL))

    def house(self, at=(-3.3, -2.5), n=4, names=None, w=5.8, h=1.05, dim=()):
        """The four layers from the ground up; the roof comes with the last one."""
        g = VGroup()
        for i in range(n):
            s, c = (names or [x[0] for x in self.LAY])[i], self.LAY[i][1]
            y = at[1] + h / 2 + i * (h + .06)
            b = Rectangle(width=w, height=h, color=c, stroke_width=5, fill_color=c, fill_opacity=.18).move_to([at[0], y, 0])
            m = txt(s, 38, c).move_to([at[0], y, 0])
            if i in dim:
                b.set_opacity(.15), m.set_opacity(.35)
            g.add(b, m)
        if n == 4:
            y = at[1] + 4 * (h + .06)
            g.add(Polygon([at[0] - w / 2 - .15, y, 0], [at[0], y + .75, 0], [at[0] + w / 2 + .15, y, 0], color=CTRL, stroke_width=5, fill_color=CTRL, fill_opacity=.12))
        return ok(g)

    def draw(self, t, P, xs, ys, c, cue=None, rt=2.5, sw=7):
        m = self.curve(P, xs, ys, c, sw)
        ok(m)
        t.at(cue, Create(m, rate_func=linear), rt=rt) if cue else t.do(Create(m, rate_func=linear), rt=rt)
        return m

    def level(self, P, x0, x1, y, c=WATCH):
        return ok(DashedLine(P(x0, y), P(x1, y), color=c, stroke_width=5))

    def moving(self, m, a, b, f):
        """f(position) drawn along the way from a to b."""
        a, b = np.array(a, float), np.array(b, float)
        return self.go(m, lambda s: f(tuple(a + (b - a) * s)))

    # ============================================================ opening
    def moon(self, at, r=1.0):
        return ok(VGroup(Circle(r, stroke_width=0, fill_color="#9aa0a8", fill_opacity=1), *[Circle(q * r, stroke_width=0, fill_color="#7d838c", fill_opacity=1).move_to([x * r, y * r, 0]) for x, y, q in ((-.35, .3, .2), (.3, .45, .13), (.2, -.3, .25), (-.4, -.45, .12))]).shift(pic(at)))

    def p_open_1(self, t):
        m = self.craft((-5.2, -1.0), 20)
        self.show([FadeIn(self.moon((4.9, 1.2), 1.3)), FadeIn(m)], rt=.2)
        t.at("leaves the Earth", self.moving(m, (-5.2, -1.0), (-1.5, .1), lambda p: self.craft(p, 20)), FadeIn(T("September 2013", -4.1, 2.45, 42, GREY_A)), rt=2.2)
        t.at("called Ladee", FadeIn(T("LADEE", -4.0, .1, 48, CTRL)))
        t.at("switches off all", self.go(m, lambda s: self.craft((-1.5, .1), 20, on=False)), FadeIn(T("wheels off", 3.6, -1.7, 54, BAD)), rt=.6)

    def p_open_2(self, t):
        self.show([FadeIn(self.craft((-3.8, .0), 20, 1.8, False))], rt=.2)
        t.at("what would you check", FadeIn(T("what do you check first?", 2.6, 1.9, 44, CTRL)))
        t.at("first? The wheels", FadeIn(T("the wheels?", 2.6, .4, 48)))
        t.at("The controller", FadeIn(T("the controller?", 2.6, -.8, 48)))

    def p_open_3(self, t):
        self.show([], rt=.1)
        f = self.slip([("wheel flag", "1")], (-3.3, .9), 4.6, 42, SENS)
        t.at("a small flag", FadeIn(f))
        t.at("read it as an error", FadeIn(self.arrow((-.8, .9), (.7, .9))), FadeIn(self.app("error!", (2.6, .9), BAD, 3.0, 1.2, 46)))
        t.at("only a warning", FadeIn(T("it meant: warning", -3.3, -.5, 46, WATCH)))
        t.at("misread the document", FadeIn(T("a misread document", 0, -1.9, 50, GREY_A)))

    def p_open_4(self, t):
        self.show([], rt=.1)
        a = self.slip([("flag 1", "counts"), ("flag 2", "counts"), ("flag 3", "counts")], (-3.4, .3), 5.2, 42, WATCH)
        b = self.slip([("flag 1", "counts"), ("flag 2", "ignore"), ("flag 3", "counts")], (-3.4, .3), 5.2, 42, GOOD, {1: GOOD})
        t.at("wrote a new program", FadeIn(T("no new program", -3.4, 2.2, 44, GREY_A)))
        t.at("changed one table", FadeIn(a))
        t.at("which flags count", FadeOut(a), FadeIn(b), rt=.7)
        t.at("back to normal", FadeIn(self.craft((3.6, .3), 20, 1.5)), FadeIn(T("wheels on", 3.6, -2.2, 50, GOOD)))

    def p_open_5(self, t):
        self.show([FadeIn(self.moon((4.6, 1.5), 1.1)), FadeIn(self.craft((-.6, .9), 70, 1.4))], rt=.2)
        t.at("How do you build", FadeIn(T("repair it with a table,", 0, -1.2, 52, CTRL)))
        t.at("flying to the Moon", FadeIn(T("on the way to the Moon?", 0, -2.1, 52, CTRL)))

    def p_open_6(self, t):
        self.show([], rt=.1)
        t.at("a base that NASA", FadeIn(Rectangle(width=11.6, height=1.3, color=SENS, stroke_width=6, fill_color=SENS, fill_opacity=.15).move_to([0, -1.6, 0])))
        t.at("core Flight System", FadeIn(T("core Flight System", 0, -1.6, 56, SENS)))
        t.at("short name is", FadeIn(T("cFS", 0, 2.1, 64, SENS)))
        t.at("lived inside it", *[FadeIn(self.app(s, (x, -.2), c, 3.4)) for s, x, c in (("estimator", -3.9, LOG_), ("controller", 0, CTRL), ("limit checker", 3.9, WATCH))])

    def p_open_7(self, t):
        self.show([], rt=.1)
        t.at("has published it", FadeIn(T("open source, free to read and run", 0, 2.1, 46, SENS)))
        t.at("our own controller", FadeIn(self.app("our controller", (0, .7), CTRL, 4.4, 1.1, 42)), FadeIn(self.app("the real cFS, version 7.0.1", (0, -.55), SENS, 7.4, 1.1, 42)))
        t.at("NASA didn't make", FadeIn(T("not made, checked or approved by NASA", 0, -2.2, 46, WATCH)))

    def p_open_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("a controller with a", "Module 6 and 7: control with a wheel", WHITE), ("the step from the", "Module 10: from the model to flight code", WHITE), ("a programmer", "you don't need to be a programmer", GOOD)], 0, 1.4, 1.4, 48)

    def p_open_9(self, t):
        self.goals(t, ["where your control law lives", "how it gets its data", "how to change gains in flight", "what happens when it crashes"],
                   ["where your control law", "how it gets", "how to change", "what really happens"], "After this lecture", 46, .6)

    # ============================================================ 1 - why
    def p_why_1(self, t):
        page = ok(VGroup(Rectangle(width=2.5, height=3.3, color=CTRL, stroke_width=6, fill_color=DARK_, fill_opacity=1), *[Line([-.85, 1.0 - .5 * i, 0], [.85 - .4 * (i % 2), 1.0 - .5 * i, 0], color=CTRL, stroke_width=6) for i in range(5)]).shift([-4.2, .2, 0]))
        self.show([], rt=.1)
        t.at("Your control law", FadeIn(page), FadeIn(T("your control law", -4.2, -2.1, 40, CTRL)))
        t.at("How much other software", FadeIn(self.arrow((-2.5, .2), (-.6, .2))), FadeIn(T("and what else?", 3.0, .2, 58)))

    def p_why_2(self, t):
        self.show([], rt=.1)
        P = [(-3.4, 1.7), (3.4, 1.7), (-3.4, .3), (3.4, .3), (-3.4, -1.1), (3.4, -1.1)]
        for (cue, s), p in zip((("read the sensors", "read sensors"), ("receive commands", "receive commands"), ("Files have", "store files"), ("Memory has", "check the memory"), ("Limits have", "watch limits"), ("start all of this", "start everything")), P):
            t.at(cue, FadeIn(self.app(s, p, SENS, 5.4, 1.1, 42)), rt=.6)

    def p_why_3(self, t):
        self.show([], rt=.1)
        t.at("software of the last mission", FadeIn(self.app("mission 1", (-4.4, .5), SENS, 3.0, 1.5, 44)))
        t.at("made a copy", FadeIn(self.arrow((-2.8, .5), (-1.7, .5))), FadeIn(self.app("copy", (0, .5), SENS, 3.0, 1.5, 44)))
        t.at("changed the copy", FadeIn(self.arrow((1.6, .5), (2.7, .5))), FadeIn(self.app("mission 2", (4.4, .5), WATCH, 3.0, 1.5, 44)))
        t.at("Clone and own", FadeIn(T("clone and own", 0, -1.7, 64, CTRL)))

    def p_why_4(self, t):
        self.show([FadeIn(T("it has already flown", 0, 1.2, 54, GOOD))], rt=.2)
        t.at("why did it save", FadeIn(T("so why did it save so little?", 0, -.6, 54, CTRL)))

    def p_why_5(self, t):
        rows = ["flour", "nuts", "one hour", "sugar", "butter"]
        new = ["flour", "raisins", "40 minutes", "less sugar", "oil"]
        self.show([], rt=.1)
        c = self.card(rows, (-3.4, -.3, 0), 4.6, 42, GOOD)
        t.at("a recipe that always", FadeIn(c), FadeIn(T("your friend's recipe", -3.4, 2.45, 42, GOOD)))
        d = [ok(self.card(new[:1 + k] + rows[1 + k:], (-3.4, -.3, 0), 4.6, 42, WATCH)) for k in range(1, 5)]
        t.at("change a bit here", FadeOut(c), FadeIn(d[0]), rt=.4)
        t.at("a bit there", FadeOut(d[0]), FadeIn(d[1]), rt=.4)
        t.at("after ten changes", FadeOut(d[1]), FadeIn(d[3]), rt=.5)
        t.at("a new recipe", FadeIn(T("a new recipe", 3.3, .8, 52, WATCH)))
        t.at("taste it all over", FadeIn(T("bake and taste again", 3.3, -.6, 46, BAD)))

    def p_why_6(self, t):
        self.show([], rt=.1)
        t.at("A new computer", FadeIn(self.app("new computer", (0, 1.8), WATCH, 4.2, 1.0, 42)))
        for cue, s, x in (("Through the code", "code", -4.2), ("through the documents", "documents", 0), ("through all the tests", "tests", 4.2)):
            t.at(cue, FadeIn(self.arrow((x * .3, 1.2), (x, .3))), FadeIn(self.app(s, (x, -.35), BAD, 3.4, 1.1, 42)), rt=.7)
        t.at("paid for them", FadeIn(T("paid for again and again", 0, -2.0, 50, BAD)))

    def p_why_7(self, t):
        self.show([], rt=.1)
        t.at("ten years of missions", FadeIn(T("ten years of missions", 0, 2.2, 44, GREY_A)))
        t.at("always the same", FadeIn(self.app("always the same?", (-3.4, .8), SENS, 5.2, 1.2, 44)))
        t.at("different each time", FadeIn(self.app("different each time?", (3.4, .8), WATCH, 5.2, 1.2, 44)))
        t.at("became the core", FadeIn(self.arrow((-3.4, .1), (-3.4, -.9), SENS)), FadeIn(T("the core", -3.4, -1.5, 56, SENS)))
        t.at("stay outside", FadeIn(self.arrow((3.4, .1), (3.4, -.9), WATCH)), FadeIn(T("outside", 3.4, -1.5, 56, WATCH)))

    def p_why_8(self, t):
        self.show([FadeIn(self.wire((-5.6, -.4), (5.6, -.4)))], rt=.2)
        t.at("two thousand nine", FadeIn(Dot([-4.0, -.4, 0], radius=.16, color=SENS)), FadeIn(T("2009", -4.0, -1.1, 48, SENS)), FadeIn(T("first flight", -4.0, .4, 42, SENS)))
        t.at("takes pictures of", FadeIn(self.moon((-4.0, 1.7), .65)))
        t.at("seven years later", FadeIn(Dot([3.6, -.4, 0], radius=.16, color=GOOD)), FadeIn(T("2016", 3.6, -1.1, 48, GOOD)))
        t.at("hadn't changed since", FadeIn(self.arrow((-3.6, -.4), (3.3, -.4), GOOD)), FadeIn(T("the same rules to talk to it", 0, -2.3, 46, GOOD)))

    def p_why_9(self, t):
        self.show([FadeIn(T("work of one person, in years", 0, 2.3, 42, GREY_A))], rt=.2)
        k = 9.0 / 49
        t.at("forty nine years", FadeIn(T("from zero", -5.2, .9, 40)), FadeIn(ok(Rectangle(width=49 * k, height=.9, stroke_width=0, fill_color=BAD, fill_opacity=.9).move_to([-3.8, .9, 0], aligned_edge=LEFT))), FadeIn(T("49", 5.75, .9, 52, BAD)))
        t.at("takes about two", FadeIn(T("with cFS", -5.2, -.6, 40)), FadeIn(ok(Rectangle(width=2 * k, height=.9, stroke_width=0, fill_color=GOOD, fill_opacity=.9).move_to([-3.8, -.6, 0], aligned_edge=LEFT))), FadeIn(T("2", -2.9, -.6, 52, GOOD)))
        t.at("their own estimate", FadeIn(T("an estimate of the cFS team", 0, -2.1, 44, WATCH)))

    def p_why_10(self, t):
        self.show([], rt=.1)
        t.at("Don't copy", FadeIn(T("don't copy and change", 0, 1.4, 52, BAD)))
        t.at("Find the part", FadeIn(T("find the part that never changes", 0, 0, 54, GOOD)))
        t.at("leave it alone", FadeIn(T("and leave it alone", 0, -1.2, 54, GOOD)))

    # ============================================================ 2 - layers
    def p_layers_1(self, t):
        self.show([], rt=.1)
        h = [self.house(n=k, names=("the ground", "the foundation", "water and power", "the rooms")) for k in range(1, 5)]
        t.at("There's the ground", FadeIn(h[0]), rt=.4)
        t.at("a foundation that", FadeOut(h[0]), FadeIn(h[1]), rt=.4)
        t.at("the frame", FadeOut(h[1]), FadeIn(h[2]), rt=.4)
        t.at("the rooms", FadeOut(h[2]), FadeIn(h[3]), rt=.4)
        t.at("a new foundation", FadeIn(T("new place:", 3.6, .9, 44)), FadeIn(T("new foundation", 3.6, 0, 48, WATCH)))
        t.at("redesign the kitchen", FadeIn(T("same kitchen", 3.6, -1.1, 48, CTRL)))

    def p_layers_2(self, t):
        self.show([FadeIn(self.house(names=("the ground", "the foundation", "water and power", "the rooms"), dim=(1, 2, 3)))], rt=.2)
        t.at("the computer board", FadeIn(T("the computer board", 3.6, -1.1, 42)))
        t.at("its operating system", FadeIn(T("+ operating system", 3.6, -2.0, 42)))

    def p_layers_3(self, t):
        self.show([], rt=.1)
        for cue, s, x in (("hides which computer", "VxWorks", -4.3), ("which operating system", "RTEMS", 0), ("An operating system", "Linux", 4.3)):
            t.at(cue, FadeIn(self.app(s, (x, -2.2), GREY_B, 3.4, 1.0, 40)), rt=.6)
        for cue, s, x in (("start this", "start this", -4.3), ("wait for that", "wait for that", 4.3)):
            t.at(cue, FadeIn(T(s, x, -1.15, 36, GREY_A)), rt=.6)
        t.at("This layer gives", FadeIn(self.app("one language for all", (0, .1), WATCH, 12.0, 1.1, 48)), FadeIn(T("the foundation", 0, 1.6, 48, WATCH)))

    SERV = (("starts and stops", "start and stop", "1"), ("carries messages", "messages", "2"), ("reports events", "events", "3"), ("looks after tables", "tables", "4"), ("what time it is", "time", "5"))

    def p_layers_4(self, t):
        self.show([], rt=.1)
        t.at("core Flight Executive", FadeIn(T("core Flight Executive: five services", 0, 2.2, 48, SENS)))
        for i, (cue, s, n) in enumerate(self.SERV):
            x, y = (-3.4 if i % 2 == 0 else 3.4, .9 - 1.35 * (i // 2)) if i < 4 else (0, -1.8)
            t.at(cue, FadeIn(self.app(f"{n}  {s}", (x, y), SENS, 5.4, 1.1, 44)), rt=.6)

    def p_layers_5(self, t):
        self.show([], rt=.1)
        t.at("called apps", FadeIn(T("apps", 0, 2.2, 56, CTRL)))
        t.at("One stores files", FadeIn(self.app("store files", (-4.2, .5), LOG_, 3.7, 1.4, 42)))
        t.at("One watches limits", FadeIn(self.app("watch limits", (0, .5), WATCH, 3.7, 1.4, 42)))
        t.at("your controller", FadeIn(self.app("your controller", (4.2, .5), CTRL, 3.9, 1.4, 42)), FadeIn(T("one app, one job", 0, -1.5, 48, GREY_A)))

    def p_layers_6(self, t):
        self.show([], rt=.1)
        t.at("on your laptop", FadeIn(self.app("your laptop", (-3.8, 1.0), SENS, 4.2, 1.4, 46)))
        t.at("a very different", FadeIn(self.arrow((-1.5, 1.0), (1.5, 1.0))), FadeIn(self.app("space computer", (3.8, 1.0), WATCH, 4.2, 1.4, 46)))
        t.at("Which layers", FadeIn(T("which layers change?", 0, -1.2, 58, CTRL)))

    def p_layers_7(self, t):
        self.show([], rt=.1)
        t.at("the ones at the bottom", FadeIn(self.house(names=("new", "new", "the same", "the same"), dim=())))
        t.at("never talks to the", FadeIn(T("the app talks", 3.6, 1.3, 42, CTRL)), FadeIn(T("only to the frame", 3.6, .5, 42, SENS)))
        t.at("source code of your", FadeIn(T("same source code", 3.6, -.9, 46, GOOD)))
        t.at("translated again", FadeIn(T("translated again", 3.6, -1.8, 46, GREY_A)))

    def p_layers_8(self, t):
        self.show([], rt=.1)
        t.at("a normal Linux", FadeIn(self.app("Linux: we ran it", (0, 1.4), GOOD, 7.0, 1.2, 48)))
        t.at("V X Works", FadeIn(self.app("VxWorks", (-3.2, -.3), GREY_B, 4.4, 1.2, 46)))
        t.at("R tems", FadeIn(self.app("RTEMS", (3.2, -.3), GREY_B, 4.4, 1.2, 46)))
        t.at("haven't run those", FadeIn(T("not run for this lecture", 0, -1.6, 46, WATCH)))

    def p_layers_9(self, t):
        self.show([], rt=.1)
        r = [("scheduler", "1"), ("gyro", "2"), ("controller", "3"), ("limit checker", "4")]
        a = self.slip([("app", "priority")] + r[:3], (-2.9, .3), 6.4, 42, SENS, {0: GREY_B})
        t.at("a short text file", FadeIn(a), FadeIn(T("the start file", 3.9, 2.4, 46, SENS)))
        self.rows(t, [("Its name", "name", WHITE), ("its file", "file", WHITE), ("its priority", "priority", WHITE), ("if it crashes", "what if it crashes?", BAD)], 3.9, 1.4, .8, 42)
        t.at("add a line", FadeOut(a), FadeIn(self.slip([("app", "priority")] + r, (-2.9, -.1), 6.4, 42, SENS, {0: GREY_B, 4: GOOD})), FadeIn(T("+ one line", 3.9, -2.3, 46, GOOD)), rt=.7)

    def p_layers_10(self, t):
        self.show([], rt=.1)
        t.at("The bottom fits", FadeIn(self.house()))
        self.rows(t, [("The frame gives", "five services", SENS), ("The apps do", "do the work", CTRL), ("just one app", "your control law:", GOOD)], 3.6, 1.2, 1.1, 42)
        t.do(FadeIn(T("one app", 3.6, -1.7, 46, GOOD)), rt=.4)

    # ============================================================ 3 - bus
    def p_bus_1(self, t):
        self.show([FadeIn(self.app("gyro app", (-4.0, .6), SENS, 3.6, 1.4, 46)), FadeIn(self.app("controller", (4.0, .6), CTRL, 3.6, 1.4, 46))], rt=.2)
        t.at("has a number", FadeIn(T("0.3 degrees per second", -3.4, -.7, 38, SENS)))
        t.at("a call from one", FadeIn(self.arrow((-2.1, .6), (2.1, .6))))
        t.at("Hello controller", FadeIn(T("hello!", 0, 1.2, 46)))

    def p_bus_2(self, t):
        self.show([FadeIn(self.app("gyro app", (-4.2, .2), SENS, 3.4, 1.4, 46)), FadeIn(self.app("controller", (3.8, 1.8), CTRL, 3.6, 1.1, 42)), FadeIn(self.arrow((-2.4, .5), (1.9, 1.8)))], rt=.2)
        t.at("a logger wants", FadeIn(self.app("logger", (3.8, .2), LOG_, 3.6, 1.1, 42)), FadeIn(self.arrow((-2.4, .2), (1.9, .2))))
        t.at("a third one", FadeIn(self.app("a third one", (3.8, -1.4), GREY_B, 3.6, 1.1, 42)), FadeIn(self.arrow((-2.4, -.1), (1.9, -1.4))))

    def paper(self, at, k=1.0, c=SENS):
        return ok(VGroup(Rectangle(width=1.7, height=2.1, color=WHITE, stroke_width=4, fill_color="#d9dde3", fill_opacity=1), Rectangle(width=1.4, height=.35, stroke_width=0, fill_color=c, fill_opacity=1).move_to([0, .75, 0]), *[Line([-.65, .35 - .3 * i, 0], [.65, .35 - .3 * i, 0], color=GREY_D, stroke_width=5) for i in range(5)]).scale(k).shift(pic(at)))

    def p_bus_3(self, t):
        self.show([], rt=.1)
        t.at("know all of them", FadeIn(T("each new listener:", 0, 2.1, 44, GREY_A)), FadeIn(T("change and test the gyro app", 0, 1.3, 46, BAD)))
        t.at("like a newspaper", FadeIn(self.paper((0, -.9))))
        t.at("It publishes", FadeIn(self.app("publish", (-4.2, -.9), SENS, 3.2, 1.2, 46)), FadeIn(self.arrow((-2.5, -.9), (-1.1, -.9), SENS)))
        t.at("has a subscription", FadeIn(self.arrow((1.1, -.9), (2.4, -.9), CTRL)), FadeIn(self.app("subscribe", (4.2, -.9), CTRL, 3.4, 1.2, 46)))

    def road(self, apps, y=-.5):
        """Apps above the bus: (name, x, colour)."""
        g = VGroup(self.bus(y))
        for s, x, c in apps:
            g.add(self.wire((x, y + .31), (x, y + 1.2), c), self.app(s, (x, y + 1.8), c, 3.2, 1.2, 42))
        return ok(g)

    def p_bus_4(self, t):
        self.show([], rt=.1)
        t.at("the software bus", FadeIn(self.bus(-.5)))
        t.at("The gyro app says", FadeIn(self.wire((-4.2, -.19), (-4.2, .7), SENS)), FadeIn(self.app("gyro app", (-4.2, 1.3), SENS, 3.2, 1.2, 42)))
        m = self.post((-4.2, .4), SENS)
        t.at("this is a message", FadeIn(m), FadeIn(T("number 950", -4.2, -1.4, 42, SENS)), rt=.5)
        t.do(self.moving(m, (-4.2, .4), (-4.2, -.5), lambda p: self.post(p)), rt=.5)
        t.do(self.moving(m, (-4.2, -.5), (4.6, -.5), lambda p: self.post(p)), rt=1.6)
        t.at("who should get it", FadeIn(T("to whom? it doesn't say", 1.6, 1.3, 46, WATCH)))

    def p_bus_5(self, t):
        self.show([FadeIn(self.bus(-1.6))], rt=.2)
        t.at("a mailbox", FadeIn(self.app("controller", (2.6, 2.0), CTRL, 3.4, 1.1, 44)), FadeIn(self.pipe((2.6, .4), 0)), FadeIn(self.arrow((2.6, .85), (2.6, 1.4), CTRL)))
        t.at("called a pipe", FadeIn(T("a pipe", 5.6, .4, 42)))
        t.at("please put every", FadeIn(T("please, all with 950", -3.6, .4, 44, CTRL)), FadeIn(self.arrow((-3.6, .0), (-3.6, -1.2), CTRL)))
        t.at("That's the subscription", FadeIn(self.arrow((2.6, -1.25), (2.6, -.05), SENS)), FadeIn(self.pipe((2.6, .4), 1)), FadeIn(T("a subscription", -3.6, 1.2, 48, GOOD)))

    HEAD = (("holds the number of", "number", "950"), ("a counter", "counter", "7"), ("the length", "length", "36"), ("also a time", "time", "12.3"))

    def letter(self, at=(0, .2), rows=None, colors=None, w=6.0):
        return self.slip(rows or [(b, c) for _, b, c in self.HEAD] + [("angle, rate", "...")], at, w, 42, SENS, colors or {4: CTRL})

    def p_bus_6(self, t):
        self.show([FadeIn(ok(Rectangle(width=7.0, height=5.0, color=SENS, stroke_width=6, fill_color=DARK_, fill_opacity=1).move_to([-2.2, -.1, 0])))], rt=.2)
        for i, (cue, a, b) in enumerate(self.HEAD):
            y = 1.75 - .8 * i
            t.at(cue, FadeIn(txt(a, 44).move_to([-5.2, y, 0], aligned_edge=LEFT)), FadeIn(txt(b, 44, SENS).move_to([.8, y, 0], aligned_edge=RIGHT)), rt=.5)
        t.at("After the header", FadeIn(self.wire((-5.5, -1.1), (1.1, -1.1), WHITE)), FadeIn(T("header", 4.1, .6, 48, SENS)))
        t.at("The angle", FadeIn(txt("angle, rate, momentum", 42, CTRL).move_to([-5.2, -1.8, 0], aligned_edge=LEFT)), FadeIn(T("content", 4.1, -1.8, 48, CTRL)))

    def p_bus_7(self, t):
        self.show([FadeIn(self.road((("gyro app", -4.2, SENS), ("controller", 0, CTRL))))], rt=.2)
        t.at("It wants the gyro", FadeIn(self.wire((4.2, -.19), (4.2, .7), LOG_)), FadeIn(self.app("logger", (4.2, 1.3), LOG_, 3.2, 1.2, 42)))
        t.at("How many lines", FadeIn(T("how many lines change in the gyro app?", 0, -2.0, 48, CTRL)))

    def p_bus_8(self, t):
        self.show([], rt=.1)
        t.at("in the controller", FadeIn(self.road((("gyro app", -4.2, SENS), ("controller", 0, CTRL), ("logger", 4.2, LOG_)))), FadeIn(T("0 lines", -4.2, 2.4, 40, GOOD)), FadeIn(T("0 lines", 0, 2.4, 40, GOOD)))
        a, b = self.post((-4.2, -.5)), self.post((-4.2, -.5))
        t.at("The logger subscribes", FadeIn(a), FadeIn(b), rt=.3)
        t.do(self.moving(a, (-4.2, -.5), (0, -.5), lambda p: self.post(p)), self.moving(b, (-4.2, -.5), (4.2, -.5), lambda p: self.post(p)), rt=1.2)
        t.do(self.moving(a, (0, -.5), (0, .4), lambda p: self.post(p)), self.moving(b, (4.2, -.5), (4.2, .4), lambda p: self.post(p)), rt=.5)
        t.at("depend on the message", FadeIn(T("they know the message, not each other", 0, -2.0, 48, GOOD)))

    def p_bus_9(self, t):
        self.show([], rt=.1)
        r = self.road((("real gyro", -3.6, SENS), ("controller", 3.6, CTRL)))
        t.at("Take away the app", FadeIn(r), rt=.4)
        t.at("Put a simulator", FadeOut(r), FadeIn(self.road((("simulator", -3.6, GOOD), ("controller", 3.6, CTRL)))), rt=.7)
        t.at("doesn't notice", FadeIn(T("same message, same controller", 0, -2.0, 50, GOOD)))

    def p_bus_10(self, t):
        self.show([FadeIn(self.craft((-3.8, .3), 0, 1.6))], rt=.2)
        t.at("One axis", FadeIn(T("one axis", 2.8, 1.9, 48)))
        t.at("twelve kilogram square", FadeIn(tex(r"J = 12\ \mathrm{kg\,m^2}", size=60, color=CTRL).move_to([2.8, .8, 0])))
        t.at("zero point zero one", FadeIn(tex(r"0.01\ \mathrm{N\,m}", size=60, color=BAD).move_to([2.8, -.4, 0])), FadeIn(ok(CurvedArrow([-2.2, 1.1, 0], [-5.4, 1.1, 0], angle=1.6, color=BAD, stroke_width=8))))
        t.at("on purpose", FadeIn(T("larger than real, on purpose", 0, -2.4, 44, WATCH)))

    def p_bus_11(self, t):
        self.show([FadeIn(self.road((("satellite", -3.8, SENS), ("controller", 3.8, CTRL))))], rt=.2)
        m = self.post((-3.8, -.5), SENS)
        t.at("it publishes the angle", FadeIn(m), FadeIn(T("10 times a second", -3.8, 2.4, 38, SENS)), rt=.3)
        t.do(self.moving(m, (-3.8, -.5), (3.8, -.5), lambda p: self.post(p)), rt=1.2)
        t.at("answers with a torque", self.moving(m, (3.8, -.5), (-3.8, -.5), lambda p: self.post(p, CTRL)), rt=1.4)
        t.at("one ten thousandth", FadeIn(T("about 0.0001 s for the answer", 0, -1.8, 50, GOOD)))
        t.at("On our Linux", FadeIn(T("on a Linux computer, not on a satellite", 0, -2.6, 38, WATCH)))

    def p_bus_12(self, t):
        self.show([], rt=.1)
        t.at("Publish and subscribe", FadeIn(T("publish and subscribe", 0, 1.5, 58, SENS)))
        t.at("doesn't know the receivers", FadeIn(T("the sender doesn't know the receivers", 0, .1, 48)))
        t.at("add, remove", FadeIn(T("add, remove, replace: the others stay", 0, -1.3, 48, GOOD)))

    # ============================================================ 4 - full
    def p_full_1(self, t):
        self.show([FadeIn(self.pipe((-1.0, .6), 3, w=1.3))], rt=.2)
        t.at("a mailbox has a size", FadeIn(T("a pipe for four messages", -1.0, 1.7, 44)))
        t.at("away for a month", FadeIn(self.pipe((-1.0, .6), 4, w=1.3)))
        t.at("one more letter", FadeIn(self.post((-5.2, .6), WATCH, 1.3)), FadeIn(self.arrow((-4.5, .6), (-3.8, .6), WATCH)))
        t.at("What does he do", FadeIn(T("and the fifth one?", 0, -1.2, 56, CTRL)))

    def p_full_2(self, t):
        self.show([], rt=.1)
        P1 = VGroup(*[self.post((-5.7 + .87 * i, .9), c) for i, c in enumerate((SENS, SENS, SENS, WATCH, WATCH, LOG_, SENS, WATCH, LOG_, LOG_))])
        t.at("The first one is", FadeIn(ok(P1)), FadeIn(T("1  all messages", 4.7, .9, 38)), rt=.7)
        t.at("The second one is", FadeIn(ok(VGroup(*[self.post((-5.7 + .87 * i, -.7), SENS) for i in range(4)]))), FadeIn(T("2  messages of one kind", 1.2, -.7, 40, SENS)))
        t.at("that second number is", FadeIn(T("not set: 4", 0, -2.1, 56, CTRL)))

    def p_full_3(self, t):
        self.show([FadeIn(self.road((("satellite", -4.2, SENS), ("controller", 0, CTRL))))], rt=.2)
        t.at("It's a logger", FadeIn(self.wire((4.2, -.19), (4.2, .7), LOG_)), FadeIn(self.app("logger", (4.2, 1.3), LOG_, 3.2, 1.2, 42)))
        t.at("half a second", FadeIn(T("0.5 s for each message", 3.5, -1.6, 40, LOG_)))
        t.at("ten messages in a", FadeIn(T("10 messages a second", -3.6, -1.6, 40, SENS)))

    def p_full_4(self, t):
        self.show([FadeIn(self.app("logger: slow", (0, 1.6), LOG_, 4.6, 1.2, 44))], rt=.2)
        t.at("slow down the gyro", FadeIn(self.app("gyro: slower?", (-3.4, -.6), SENS, 5.0, 1.2, 44)))
        t.at("slow down the controller", FadeIn(self.app("controller: slower?", (3.4, -.6), CTRL, 5.4, 1.2, 44)))

    def p_full_5(self, t):
        k = 9.6 / (GOT + LOST)
        self.show([], rt=.1)

        def bar(y, a, b, c):
            return ok(Rectangle(width=(b - a) * k, height=.9, stroke_width=0, fill_color=c, fill_opacity=.9).move_to([-4.8 + a * k, y, 0], aligned_edge=LEFT))
        t.at("two hundred and seventy", FadeIn(T("sent: 277", 0, 2.2, 48, SENS)), FadeIn(bar(1.2, 0, 277, SENS)), rt=.7)
        t.at("The logger read sixty", FadeIn(bar(-.3, 0, GOT, LOG_)), FadeIn(T("read: 60", -3.8, -1.1, 42, LOG_)), rt=.7)
        t.at("were lost", FadeIn(bar(-.3, GOT, GOT + LOST, BAD)), FadeIn(T("lost: 217", 1.4, -1.1, 42, BAD)), rt=.7)
        t.at("got every single one", FadeIn(T("the controller: all of them, on time", 0, -2.3, 48, GOOD)))

    def p_full_6(self, t):
        self.show([FadeIn(self.app("sender", (-5.0, .8), SENS, 2.6, 1.1, 42)), FadeIn(self.pipe((2.6, .8), 4, c=LOG_, w=1.1, color=BAD))], rt=.2)
        m = self.post((-3.2, .8), SENS)
        t.at("When a pipe is full", FadeIn(m), rt=.3)
        t.do(self.moving(m, (-3.2, .8), (-.2, .8), lambda p: self.post(p)), rt=.8)
        t.at("is dropped", self.moving(m, (-.2, .8), (-.2, -1.0), lambda p: self.post(p, BAD)), rt=.6)
        t.at("reports it as an error", FadeIn(T("event: pipe overflow", 3.4, -1.0, 44, BAD)))
        t.at("then it goes on", FadeIn(T("the sender never waits", 0, -2.3, 50, GOOD)))

    def p_full_7(self, t):
        self.show([], rt=.1)
        t.at("your controller is the", FadeIn(self.app("slow controller", (3.6, 1.6), CTRL, 4.6, 1.2, 42)))
        p = [self.pipe((-1.2, 0), n, w=1.3, c=WATCH) for n in (1, 2, 3, 4)]
        t.at("its pipe fills up", FadeIn(p[0]), rt=.25)
        for a, b in zip(p, p[1:]):
            t.do(FadeOut(a), FadeIn(b), rt=.25)
        t.at("doesn't get nothing", FadeIn(self.arrow((1.5, .2), (3.2, .9), WATCH)))
        t.at("gets old messages", FadeIn(T("old messages", 0, -1.6, 64, BAD)))

    def line_(self, x0=-4.6, y=.9, n=4, dx=1.15, c=GREY_B):
        def man(x, col):
            return VGroup(Circle(.24, color=col, stroke_width=6, fill_color=DARK_, fill_opacity=1).move_to([x, y + .75, 0]), Line([x, y + .5, 0], [x, y - .25, 0], color=col, stroke_width=7), Line([x, y - .25, 0], [x - .25, y - .8, 0], color=col, stroke_width=7), Line([x, y - .25, 0], [x + .25, y - .8, 0], color=col, stroke_width=7), Line([x - .32, y + .1, 0], [x + .32, y + .1, 0], color=col, stroke_width=7))
        return ok(VGroup(*[man(x0 + i * dx, c if i else WATCH) for i in range(n)]))

    def p_full_8(self, t):
        self.show([], rt=.1)
        shop = ok(VGroup(Rectangle(width=2.0, height=1.2, color=WATCH, stroke_width=6, fill_color=DARK_, fill_opacity=1).move_to([1.4, .7, 0]), T("bakery", 1.4, .7, 34, WATCH)))
        t.at("a small bakery", FadeIn(shop), rt=.4)
        t.at("room for four", FadeIn(self.line_(-3.6)))
        t.at("waits for all the others", FadeIn(self.arrow((-3.9, -.3), (-.2, -.3), WATCH)))
        t.at("about two seconds old", FadeIn(T("4 in line, 0.5 s each:", -2.0, -1.2, 42)), FadeIn(T("about 2 s old", 3.6, -1.2, 48, BAD)))
        t.at("steers by the past", FadeIn(T("it steers by the past", 0, -2.3, 50, WATCH)))
        t.at("Module six", FadeIn(T("delay:", 4.6, 1.5, 42)), FadeIn(T("Module 6", 4.6, .8, 42)))

    def p_full_9(self, t):
        self.show([FadeIn(self.app("sender", (-4.4, .8), SENS, 3.0, 1.2, 44)), FadeIn(self.app("receiver", (4.4, .8), CTRL, 3.0, 1.2, 44)), FadeIn(self.arrow((-2.8, 1.0), (2.8, 1.0), SENS))], rt=.2)
        t.at("There's no receipt", FadeIn(ok(DashedLine([2.8, .4, 0], [-2.8, .4, 0], color=BAD, stroke_width=6))), FadeIn(T("no receipt", 0, -.2, 48, BAD)))
        t.at("check that yourself", FadeIn(T("must it arrive? check it yourself", 0, -1.8, 50)))

    def p_full_10(self, t):
        self.show([], rt=.1)
        t.at("Look at the counter", FadeIn(T("counter", -4.6, 1.5, 46, SENS)), *[FadeIn(T(s, x, 1.5, 60, c)) for s, x, c in (("6", -1.6, WHITE), ("7", .2, WHITE))])
        t.at("from seven to nine", FadeIn(ok(DashedVMobject(Circle(.4, color=BAD, stroke_width=6).move_to([2.0, 1.5, 0]), num_dashes=10))), FadeIn(T("9", 3.8, 1.5, 60, WATCH)))
        t.at("Look at the time", FadeIn(T("time", -4.6, -.3, 46, SENS)), FadeIn(T("now: 14.3", -1.0, -.3, 44)), FadeIn(T("message: 12.4", 3.6, -.3, 44, WATCH)))
        t.at("don't believe it", FadeIn(T("too old", 3.6, -1.1, 48, BAD)))
        t.at("looks at both", FadeIn(T("check both, then calculate", 0, -2.3, 50, GOOD)))
        assert round(14.3 - 12.4, 1) == 1.9

    def p_full_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("A slow app hurts", "a slow app hurts only itself", GOOD), ("doesn't promise", "the bus promises no delivery", WATCH), ("check the counter", "check the counter and the age", CTRL)], 0, 1.3, 1.3, 52)

    # ============================================================ 5 - app

    def p_app_1(self, t):
        self.show([], rt=.1)
        t.at("a function in a loop", FadeIn(self.app("controller", (0, 1.0), CTRL, 3.8, 1.3, 46)))
        t.at("State in", FadeIn(self.arrow((-4.6, 1.0), (-2.1, 1.0))), FadeIn(T("state", -3.6, 1.6, 42, SENS)), rt=.5)
        t.at("torque out", FadeIn(self.arrow((2.1, 1.0), (4.6, 1.0))), FadeIn(T("torque", 3.6, 1.6, 42, GOOD)), rt=.5)
        t.at("Next step", FadeIn(ok(VMobject(color=GREY_B, stroke_width=7).set_points_as_corners([[4.8, 1.0, 0], [4.8, -.4, 0], [-4.8, -.4, 0], [-4.8, 1.0, 0]]))), FadeIn(T("the simulation loop", 0, -.9, 40, GREY_A)), rt=.5)
        t.at("there's no loop", FadeIn(T("on board: no loop of your own", 0, -2.2, 50, WATCH)))

    def p_app_2(self, t):
        self.show([], rt=.1)
        t.at("sets itself up", FadeIn(self.app("set up", (-4.2, 1.6), SENS, 3.6, 1.1, 46)))
        self.rows(t, [("opens its pipe", "open the pipe", WHITE), ("it subscribes", "subscribe", WHITE), ("loads its tables", "load the tables", WHITE)], -4.2, .3, .85, 42)
        t.at("into its main loop", FadeIn(self.arrow((-2.2, 1.6), (.6, 1.6))), FadeIn(ok(VGroup(RoundedRectangle(width=5.4, height=4.4, corner_radius=.3, color=CTRL, stroke_width=6).move_to([3.5, .1, 0]), T("main loop", 3.5, 1.7, 46, CTRL)))))
        t.at("goes to sleep", FadeIn(T("1  sleep", 3.5, .3, 60)))

    def p_app_3(self, t):
        self.show([FadeIn(self.app("controller", (0, .4), CTRL, 4.4, 1.6, 52))], rt=.2)
        t.at("wrong thing", FadeIn(T("z z z", 3.2, 1.7, 60, GREY_A)), FadeIn(T("asleep?", 0, -1.4, 56, WATCH)))

    def p_app_4(self, t):
        self.show([], rt=.1)
        t.at("until a message arrives", FadeIn(T("sleeps until a message arrives", 0, 2.1, 46, GOOD)))

        def strip(y, xs, c):
            return ok(VGroup(Line([-5.8, y - .4, 0], [5.8, y - .4, 0], color=GREY_B, stroke_width=5), *[Rectangle(width=w, height=.7, stroke_width=0, fill_color=c, fill_opacity=.9).move_to([x, y, 0], aligned_edge=LEFT) for x, w in xs]))
        t.at("has time for the other", FadeIn(strip(.9, [(-5.6 + 2.3 * i, .5) for i in range(5)], CTRL)), FadeIn(T("time for the others between", 0, 0, 40, GREY_A)))
        t.at("asks all the time", FadeIn(strip(-1.3, [(-5.6 + .36 * i, .3) for i in range(31)], BAD)), FadeIn(T("anything new? anything new?", 0, -2.2, 44, BAD)))

    def p_app_5(self, t):
        self.show([], rt=.1)
        t.at("called the scheduler", FadeIn(self.app("scheduler", (-3.6, 1.6), SAFE, 4.2, 1.3, 48)))
        t.at("conductor of an orchestra", FadeIn(T("the conductor", -3.6, .4, 44, GREY_A)))
        x = [-5.8 + .9 * i for i in range(6)]
        t.at("only gives the beat", FadeIn(ok(VGroup(*[Line([a, -1.5, 0], [a, -.6, 0], color=SAFE, stroke_width=9) for a in x]))))
        t.at("It has a list", FadeIn(self.slip([("satellite", "10 a second"), ("status", "1 a second")], (3.1, .9), 6.2, 40, SAFE)))

    def p_app_6(self, t):
        self.show([FadeIn(self.bus(-1.9))], rt=.2)
        t.at("The scheduler gives", FadeIn(self.app("scheduler", (-4.7, 1.0), SAFE, 3.0, 1.1, 40)), FadeIn(self.arrow((-3.1, 1.0), (-1.7, 1.0), SAFE)), FadeIn(T("beat", -2.4, 1.5, 36, SAFE)), rt=.6)
        t.at("moves the satellite", FadeIn(self.app("satellite", (0, 1.0), SENS, 3.0, 1.1, 40)))
        t.at("publishes the measurement", FadeIn(self.arrow((1.6, 1.0), (3.0, 1.0), SENS)), FadeIn(T("angle", 2.3, 1.5, 36, SENS)))
        t.at("wakes up the controller", FadeIn(self.app("controller", (4.7, 1.0), CTRL, 3.0, 1.1, 40)))
        t.at("publishes the torque", FadeIn(self.arrow((4.0, .35), (.6, .35), CTRL)), FadeIn(T("torque", 2.3, -.1, 36, CTRL)))
        t.at("goes back to sleep", FadeIn(T("z z z", 5.0, -.4, 44, GREY_A)), FadeIn(T("10 times a second, all over the bus", 0, -1.1, 40)))

    def p_app_7(self, t):
        self.show([], rt=.1)
        t.at("what's inside the controller", FadeIn(ok(RoundedRectangle(width=9.6, height=3.4, corner_radius=.3, color=SENS, stroke_width=6, fill_color=SENS, fill_opacity=.08).move_to([0, .1, 0]))))
        for cue, s, x, c in (("It's an error", "error", -3.0, CTRL), ("a rate", "rate", 0, GOOD), ("a sum over time", "sum", 3.0, WATCH)):
            t.at(cue, FadeIn(self.app(s, (x, .4), c, 2.6, 1.2, 44)), rt=.6)
        t.at("controller you know", FadeIn(T("the controller you know", 0, -.9, 46)))
        t.at("only the frame around", FadeIn(T("new: only the frame around it", 0, -2.3, 50, SENS)))

    def p_app_8(self, t):
        self.show([], rt=.1)
        t.at("a separate layer", FadeIn(self.app("frame: core Flight System", (0, -2.0), SENS, 9.4, 1.0, 42)))
        t.at("drew their controllers", FadeIn(self.app("model", (-4.4, 1.6), WATCH, 2.8, 1.1, 44)))
        t.at("into C code", FadeIn(self.arrow((-2.8, 1.6), (-1.5, 1.6))), FadeIn(self.app("C code", (0, 1.6), CTRL, 2.8, 1.1, 44)))
        t.at("written by hand", FadeIn(self.app("layer by hand", (0, -.2), GOOD, 9.4, .9, 42)), FadeIn(self.arrow((0, .95), (0, .35))), FadeIn(self.arrow((0, -.7), (0, -1.4))))
        self.rows(t, [("The state estimator", "estimator", LOG_), ("the attitude controller", "controller", CTRL), ("commands to the actuators", "actuators", GOOD)], 4.4, 2.2, .75, 40)

    def p_app_9(self, t):
        self.show([], rt=.1)
        t.at("the app that drives", FadeIn(self.app("wheel driver", (-4.0, 1.0), GOOD, 4.0, 1.3, 44)), FadeIn(self.clock((-4.0, -1.2), .5, .9)))
        t.at("If no torque command", FadeIn(T("no command for 0.5 s?", 2.4, 1.6, 46, WATCH)))
        t.at("sets the torque to zero", FadeIn(T("torque = 0", 2.4, .3, 60, GOOD)))
        t.at("doesn't keep the last", FadeIn(T("not: the last value", 2.4, -.9, 46, BAD)))

    def p_app_10(self, t):
        self.show([], rt=.1)
        W = [("Set up", "set up", SENS), ("sleep", "sleep", GREY_A), ("wake up", "wake up", SAFE), ("calculate", "calculate", CTRL), ("publish", "publish", GOOD)]
        X = np.linspace(-5.2, 5.2, 5)
        for i, ((cue, s, c), x) in enumerate(zip(W, X)):
            m = [FadeIn(ok(self.block(s, (x, .9), c, 2.1, 1.1, 36)))]
            if i:
                m.append(FadeIn(self.arrow((x - 1.55, .9), (x - 1.08, .9))))
            t.at(cue, *m, rt=.45)
        t.at("and sleep again", FadeIn(ok(VMobject(color=GREY_B, stroke_width=7).set_points_as_corners([[5.2, .3, 0], [5.2, -.5, 0], [-2.6, -.5, 0], [-2.6, .15, 0]]))), FadeIn(Triangle(color=GREY_B, fill_color=GREY_B, fill_opacity=1).scale(.15).move_to([-2.6, .2, 0])), rt=.5)
        t.at("small piece in the", FadeIn(T("your control law: only the middle", 0, -1.8, 48, CTRL)))

    # ============================================================ 6 - tables
    GAINS = [("angle", "3.0"), ("rate", "8.4"), ("sum", "0.3")]

    def p_tables_1(self, t):
        self.show([FadeIn(self.craft((-3.8, .1), 12, 1.8))], rt=.2)
        t.at("the gains aren't good", FadeIn(self.slip([("angle", "?"), ("rate", "?"), ("sum", "?")], (3.0, .9), 4.4, 44, WATCH)))
        t.at("What do you do", FadeIn(T("new numbers, but how?", 2.4, -1.6, 48, CTRL)))

    def p_tables_2(self, t):
        self.show([], rt=.1)
        X = (-4.8, -1.6, 1.6, 4.8)
        for i, (cue, s) in enumerate((("change the program", "change"), ("build it again", "build"), ("test it again", "test"), ("send it up", "send up"))):
            m = [FadeIn(self.app(s, (X[i], .9), WATCH, 2.4, 1.2, 44))]
            if i:
                m.append(FadeIn(self.arrow((X[i] - 1.95, .9), (X[i] - 1.25, .9))))
            t.at(cue, *m, rt=.5)
        t.at("For three numbers", FadeIn(T("for three numbers?", 0, -.7, 54)))
        t.at("a big risk", FadeIn(T("a big risk for a small change", 0, -1.9, 50, BAD)))

    def p_tables_3(self, t):
        self.show([FadeIn(self.app("program", (-3.8, .8), CTRL, 4.4, 2.2, 50))], rt=.2)
        t.at("belong into a table", FadeIn(self.slip([("gains", "")] + self.GAINS, (3.2, -.1), 4.6, 40, SENS, {0: SENS})), FadeIn(T("table", 3.2, 2.45, 46, SENS)))
        t.at("outside of the code", FadeIn(self.arrow((.8, .8), (-1.4, .8), SENS)))
        t.at("gains of an attitude", FadeIn(T("the handbook's example: attitude gains", 0, -2.4, 46, GOOD)))

    def p_tables_4(self, t):
        self.show([], rt=.1)
        t.at("reads this table ten", FadeIn(self.slip(self.GAINS, (-3.6, .15), 4.4, 46, SENS)), FadeIn(T("read 10 times a second", -3.6, 2.3, 40, SENS)))
        t.at("half old and half", FadeIn(self.slip([("angle", "1.5"), ("rate", "8.4"), ("sum", "0.3")], (3.6, .15), 4.4, 46, BAD, {0: WATCH})), FadeIn(T("half new, half old", 3.6, 2.3, 40, BAD)))
        t.at("How would you stop", FadeIn(T("how would you stop that?", 0, -2.1, 54, CTRL)))

    def stages(self, open_=0, y=0):
        """Two stages, one behind the curtain."""
        g = VGroup()
        for k, x in enumerate((-3.4, 3.4)):
            act = k == open_
            c = GOOD if act else GREY_B
            g.add(Rectangle(width=5.6, height=3.0, color=c, stroke_width=7, fill_color="#1d2430", fill_opacity=1).move_to([x, y, 0]))
            if not act:
                g.add(*[Rectangle(width=.62, height=2.85, stroke_width=0, fill_color="#8a2f3c" if i % 2 else "#a33a49", fill_opacity=.55).move_to([x - 2.48 + .62 * i, y, 0]) for i in range(9)])
        return ok(g)

    def p_tables_5(self, t):
        self.show([], rt=.1)
        s = self.stages(0, .2)
        t.at("two stages", FadeIn(s))
        a, b = self.app("scene 1", (-3.4, .2), GOOD, 3.2, 1.2, 46), self.app("scene 2", (3.4, .2), WATCH, 3.2, 1.2, 46)
        t.at("the play goes on", FadeIn(a))
        t.at("builds the next scene", FadeIn(b))
        s2 = self.stages(1, .2)
        t.at("the curtain moves", FadeOut(s), FadeIn(s2), FadeOut(a), FadeOut(b), FadeIn(self.app("scene 1", (-3.4, .2), GREY_B, 3.2, 1.2, 46)), FadeIn(self.app("scene 2", (3.4, .2), GOOD, 3.2, 1.2, 46)), rt=.8)
        t.at("an active table", FadeIn(T("active table", 3.4, 2.3, 44, GOOD)))
        t.at("a second copy behind", FadeIn(T("second copy", -3.4, 2.3, 44, GREY_A)))

    def three(self, y=.9, k=3):
        g = VGroup()
        for i, (s, c) in enumerate((("load", SENS), ("validate", WATCH), ("activate", GOOD))[:k]):
            x = -4.4 + 4.4 * i
            g.add(self.app(f"{i + 1}  {s}", (x, y), c, 3.4, 1.2, 46))
        return g

    def p_tables_6(self, t):
        self.show([], rt=.1)
        g = self.three(1.3)
        n = [T("second copy", -4.4, .2, 38), T("somebody checks", 0, .2, 38), T("take the place", 4.4, .2, 38)]
        for i, cue in enumerate(("Load. The new", "Validate. Somebody", "Activate. The new")):
            m = [FadeIn(g[i]), FadeIn(n[i])]
            if i:
                m.append(FadeIn(self.arrow((-4.4 + 4.4 * i - 2.65, 1.3), (-4.4 + 4.4 * i - 1.75, 1.3))))
            t.at(cue, *m, rt=.6)
        t.at("when the app says", FadeIn(T("only when the app isn't reading", 0, -1.6, 50, GOOD)))

    def p_tables_7(self, t):
        self.show([], rt=.1)
        t.at("You are", FadeIn(T("you check", 0, 2.2, 54, WATCH)))
        t.at("a short function", FadeIn(self.slip(self.GAINS, (-4.4, .3), 3.6, 42, SENS)), FadeIn(self.arrow((-2.5, .3), (-1.7, .3))), FadeIn(self.app("your check", (.2, .3), WATCH, 3.4, 1.4, 44)))
        t.at("says yes or no", FadeIn(self.arrow((2.0, .5), (3.6, 1.0), GOOD)), FadeIn(T("yes", 4.6, 1.1, 50, GOOD)), FadeIn(self.arrow((2.0, .1), (3.6, -.4), BAD)), FadeIn(T("no", 4.6, -.5, 50, BAD)))
        t.at("Is the gain positive", FadeIn(T("gain positive?", -3.0, -2.1, 44)))
        t.at("fastest turn rate", FadeIn(T("turn rate below the limit?", 3.0, -2.1, 44)))

    def p_tables_8(self, t):
        self.show([], rt=.1)
        a = self.slip(self.GAINS, (-3.8, .6), 4.4, 46, SENS)
        t.at("a table with a mistake", FadeIn(a))
        t.at("has the wrong sign", FadeOut(a), FadeIn(self.slip([("angle", "3.0"), ("rate", "-8.4"), ("sum", "0.3")], (-3.8, .6), 4.4, 46, BAD, {1: BAD})))
        w, v = 0.0, [0.0]
        for k in range(120):    # the wrong sign alone: J dw/dt = +8.4 w, started by the small steady torque; the wheel gives up to 0.1 N m
            w += (min(8.4 * w, .1) + .01) / 12 * .1
            v.append(np.degrees(w))
        g, P = self.graph((0, 12), (0, 6), (), "time", (.6, -1.9), 5.4, 3.6, "turn rate")
        assert 4 < v[-1] < 6
        t.at("faster and faster", FadeIn(g), rt=.3)
        self.draw(t, P, np.arange(121) * .1, v, BAD, rt=1.6)

    def p_tables_9(self, t):
        self.show([FadeIn(self.app("bad table", (-4.4, 1.4), BAD, 3.4, 1.2, 44))], rt=.2)
        t.at("and said no", FadeIn(self.arrow((-2.6, 1.4), (-1.6, 1.4))), FadeIn(self.app("check: no", (.2, 1.4), WATCH, 3.4, 1.2, 44)))
        t.at("activate the table anyway", FadeIn(self.arrow((2.0, 1.4), (3.0, 1.4))), FadeIn(self.app("activate?", (4.6, 1.4), GREY_B, 3.0, 1.2, 44)))
        t.at("It cannot be activated", FadeIn(self.app("cannot activate: not validated", (0, -.4), BAD, 8.6, 1.1, 44)))
        t.at("It kept its attitude", FadeIn(self.craft((-3.4, -2.0), 90, .9)), FadeIn(T("nothing happened", 1.4, -2.0, 48, GOOD)))

    def p_tables_10(self, t):
        self.show([], rt=.1)
        g, P = self.graph((0, 97), (0, 24), (0, 10, 20), "seconds", (-5.2, -2.2), 11.2, 4.2, "angle in degrees, measured")
        t.at("Look at the curve", FadeIn(g), rt=.4)
        self.draw(t, P, range(45), A_DEG[:45], CTRL, "The first turn is", 1.6)
        t.do(FadeIn(T("old table: 1 per second", 3.75, 1.95, 38, CTRL)), rt=.4)
        self.draw(t, P, range(44, 97), A_DEG[44:97], GOOD, "The second turn is", 1.8)
        t.do(FadeIn(T("new table: 0.5 per second", 3.75, 1.2, 34, GOOD)), rt=.4)
        t.at("No restart", FadeIn(T("no restart", -.2, -.6, 42)), FadeIn(T("no new program", -.2, -1.3, 42)))

    def p_tables_11(self, t):
        self.show([FadeIn(self.stages(0, .3))], rt=.2)
        t.do(FadeIn(T("active", -3.4, 2.4, 40, GOOD)), FadeIn(self.app("old table", (-3.4, .3), GOOD, 3.2, 1.2, 44)), rt=.3)
        t.at("loaded the good one", FadeIn(T("load the good one", 3.4, 2.4, 42, SENS)))
        t.at("already in progress", FadeIn(T("a load is already in progress", 0, -1.9, 46, WATCH)))
        t.at("still waiting behind", FadeIn(self.app("bad table", (3.4, .3), BAD, 3.2, 1.2, 44)))
        t.at("send it away first", FadeIn(self.x_((3.4, .3), WHITE, .5, 14)), FadeIn(T("first send the bad one away", 0, -2.7, 44, GOOD)))

    def p_tables_12(self, t):
        self.show([], rt=.1)
        t.at("loads the table from", FadeIn(self.slip([("in the file", ""), ("rate limit", "1.0")], (-3.6, .8), 4.8, 44, GREY_B, {0: GREY_A})))
        t.at("only in the memory", FadeIn(self.slip([("in the memory", ""), ("rate limit", "0.5")], (3.6, .8), 4.8, 44, GOOD, {0: GOOD})))
        t.at("change the file", FadeIn(self.arrow((1.0, .8), (-1.0, .8), GOOD)), FadeIn(T("to keep them: change the file, too", 0, -1.6, 50)))

    def p_tables_13(self, t):
        self.show([], rt=.1)
        t.at("belong into a table", FadeIn(T("numbers that may change: a table", 0, 2.1, 50, SENS)))
        g = self.three(.5)
        for i, cue in enumerate(("Load", "validate", "activate")):
            t.at(cue, FadeIn(g[i]), rt=.4)
        t.at("the check is yours", FadeIn(T("your check: make it a strict one", 0, -1.4, 50, WATCH)))

    # ============================================================ 7 - crash
    def p_crash_1(self, t):
        self.show([], rt=.1)
        t.at("Everybody writes bugs", FadeIn(self.app("controller", (0, .7), CTRL, 4.4, 1.6, 52)), FadeIn(T("bug", 3.4, 1.4, 60, BAD)))
        t.at("what this system does", FadeIn(T("what happens now?", 0, -1.4, 54)))

    def p_crash_2(self, t):
        r = self.road((("satellite", -4.2, SENS), ("logger", 4.2, LOG_)), -1.2)
        self.show([FadeIn(r)], rt=.2)
        c = ok(VGroup(self.wire((0, -.89), (0, 0), CTRL), self.app("controller", (0, .6), CTRL, 3.2, 1.2, 42)))
        t.do(FadeIn(c), rt=.2)
        t.at("restart the controller", FadeIn(T("command: restart", 0, 2.1, 44, WATCH)))
        t.at("it's cleaned away", FadeOut(c), FadeIn(ok(DashedVMobject(RoundedRectangle(width=3.2, height=1.2, corner_radius=.15, color=BAD, stroke_width=5).move_to([0, .6, 0]), num_dashes=24))))
        t.at("loads it again", FadeIn(ok(VGroup(self.wire((0, -.89), (0, 0), CTRL), self.app("controller", (0, .6), CTRL, 3.2, 1.2, 42)))))
        t.at("keep running", FadeIn(T("the others keep running", 0, -2.4, 48, GOOD)))

    def p_crash_3(self, t):
        self.show([FadeIn(self.clock((-4.0, 0), .25, 1.5))], rt=.2)
        t.at("A tenth of", FadeIn(T("0.1 seconds?", 2.4, 1.0, 56)))
        t.at("One second", FadeIn(T("1 second?", 2.4, -.8, 56)))

    def p_crash_4(self, t):
        self.show([], rt=.1)
        t.at("six seconds", FadeIn(T("6 s", -4.4, .4, 130, BAD)))
        t.at("once in a second", FadeIn(T("one look per second", 2.4, 1.9, 46, SENS)))
        g = VGroup(*[VGroup(Circle(.42, color=SENS, stroke_width=6, fill_color=DARK_, fill_opacity=1), txt(str(i + 1), 40, SENS)).move_to([-.4 + 1.3 * i, .5, 0]) for i in range(5)])
        t.at("up to five looks", FadeIn(ok(g)), FadeIn(T("5 looks to end in a clean way", 2.2, -.7, 42)))
        t.at("numbers are settings", FadeIn(T("settings: know them before the flight", 0, -2.2, 48, WATCH)))

    def tchart(self, hi, ticks, x=(20, 66), h=4.2, yname="angle in degrees, measured", lo=0):
        return self.graph(x, (lo, hi), ticks, "seconds", (-5.2, -2.2), 11.2, h, yname)

    def p_crash_5(self, t):
        g, P = self.tchart(11.6, (9, 10, 11), (30, 66), lo=8.6)
        self.show([FadeIn(g)], rt=.3)
        t.at("nobody controlled", FadeIn(self.zone(P, T_GONE, T_BACK, 8.6, 11.6, BAD, .2)), FadeIn(T("no controller", *P(49.2, 11.35)[:2], 34, BAD)), rt=.4)
        self.draw(t, P, range(30, 53), B_DEG[30:53], CTRL, "zero torque", 1.6)
        t.at("nine tenths", FadeIn(T("0.9 degrees", *P(60.5, 11.05)[:2], 42, WATCH)))
        self.draw(t, P, range(52, 67), B_DEG[52:67], GOOD, "brought the satellite", 1.6)

    def p_crash_6(self, t):
        self.show([FadeIn(self.app("controller, just started", (0, 1.4), CTRL, 7.0, 1.3, 46))], rt=.2)
        t.at("memory is gone", FadeIn(T("memory: empty", 0, 0, 52, BAD)))
        t.at("The target", FadeIn(T("target?", -3.2, -1.6, 54, SAFE)))
        t.at("the disturbance", FadeIn(T("disturbance?", 3.2, -1.6, 54, SAFE)))

    def p_crash_7(self, t):
        self.show([], rt=.1)
        s = self.safe((3.4, .3), 1.25, full=False)
        t.at("a small safe", FadeIn(s))
        t.at("Critical Data Store", FadeIn(T("Critical Data Store", 3.4, 2.2, 44, SAFE)))
        t.at("survives a restart", FadeIn(T("survives a restart", 3.4, -1.6, 40)))
        t.at("In every cycle", FadeIn(self.app("controller", (-4.0, .3), CTRL, 3.6, 1.3, 46)), FadeIn(self.arrow((-2.1, .6), (1.1, .6), SAFE)))
        t.at("The target, and", FadeIn(self.safe((3.4, .3), 1.25)))
        t.at("After the restart", FadeIn(self.arrow((1.1, 0), (-2.1, 0), GOOD)), FadeIn(T("restart", -.5, -.55, 38, GOOD)))

    def p_crash_8(self, t):
        self.show([], rt=.1)
        g, P = self.tchart(12, (0, 5, 10))
        t.at("without the safe", FadeIn(g), rt=.4)
        a = self.draw(t, P, range(20, 53), B0_DEG[20:53], CTRL, "target was ten", 1.4)
        t.at("The controller restarts", FadeIn(self.zone(P, T_GONE, T_BACK, 0, 12, BAD, .2)), rt=.5)
        t.at("the target is zero", FadeIn(T("target = 0", *P(61, 10.8)[:2], 42, BAD)))
        self.draw(t, P, range(52, 67), B0_DEG[52:67], BAD, "turns the satellite away", 1.8)
        t.at("no error message", FadeIn(T("no error message", *P(33, 5)[:2], 46, WATCH)))

    def p_crash_9(self, t):
        g, P = self.tchart(12, (0, 5, 10))
        self.show([FadeIn(g), FadeIn(self.zone(P, T_GONE, T_BACK, 0, 12, BAD, .2)), FadeIn(ok(self.curve(P, range(20, 67), B_DEG[20:67], GOOD, 7))), FadeIn(ok(self.curve(P, range(20, 67), B0_DEG[20:67], BAD, 7)))], rt=.4)
        t.at("did little harm", FadeIn(T("0.9 degrees", *P(61, 11.4)[:2], 42, GOOD)))
        t.at("forgotten its orders", FadeIn(T("10 degrees", *P(45, 4)[:2], 46, BAD)))

    def p_crash_10(self, t):
        self.show([], rt=.1)
        t.at("divide by zero", FadeIn(self.app("1 / 0", (-4.4, 1.2), BAD, 3.0, 1.4, 60)))
        t.at("stops it at once", FadeIn(self.arrow((-2.8, 1.2), (-1.8, 1.2))), FadeIn(self.app("stopped", (0, 1.2), WATCH, 3.2, 1.4, 46)))
        t.at("restart only this one", FadeIn(self.arrow((1.7, 1.2), (2.7, 1.2))), FadeIn(self.app("restart it", (4.4, 1.2), GOOD, 3.2, 1.4, 46)), FadeIn(T("start file: restart only this app", 0, -.4, 44, SENS)))
        t.at("about seven seconds", FadeIn(T("back after about 7 s, with its two numbers", 0, -1.9, 48, GOOD)))

    def p_crash_11(self, t):
        self.show([], rt=.1)
        t.at("never hurt the others", FadeIn(self.road((("satellite", -4.2, SENS), ("controller", 0, BAD), ("logger", 4.2, LOG_)))))
        t.at("What do you think", FadeIn(T("are the others safe?", 0, -2.0, 54, CTRL)))

    def p_crash_12(self, t):
        self.show([], rt=.1)
        t.at("It can", FadeIn(T("yes, it can", 0, 2.1, 56, BAD)), rt=.4)
        N = (("satellite", -4.2, SENS), ("controller", 0, CTRL), ("logger", 4.2, LOG_))
        box = ok(Rectangle(width=12.4, height=2.0, color=GREY_B, stroke_width=6).move_to([0, .1, 0]))
        a = VGroup(*[self.app(s, (x, .1), c, 3.2, 1.2, 42) for s, x, c in N])
        t.at("The controller writes", FadeIn(box), FadeIn(a), FadeIn(ok(CurvedArrow([.8, .82, 0], [2.75, .55, 0], angle=-.6, color=BAD, stroke_width=8))))
        t.at("everything was gone", box.animate.set_stroke(BAD, 10), a.animate.set_opacity(.25))
        t.at("They share one memory", FadeIn(T("one memory, no walls", 0, -1.6, 54, WATCH)))
        t.at("On many space", FadeIn(T("so it is on many space computers", 0, -2.5, 40, GREY_A)))

    def p_crash_13(self, t):
        self.show([], rt=.1)
        t.at("A soft one keeps", FadeIn(self.app("soft reset", (-3.6, 1.2), WATCH, 4.4, 1.2, 46)), FadeIn(self.safe((-3.6, -.7), .95)))
        t.at("A hard one", FadeIn(self.app("hard reset", (3.6, 1.2), BAD, 4.4, 1.2, 46)), FadeIn(self.safe((3.6, -.7), .95, full=False)), FadeIn(T("empty", 3.6, -.7, 40, GREY_A)))
        t.at("come too often", FadeIn(self.arrow((-1.3, 1.2), (1.3, 1.2), BAD)))
        t.at("the limit is two", FadeIn(T("after 2 soft ones: a hard one", 0, -2.5, 48)))

    def p_crash_14(self, t):
        self.show([], rt=.1)
        self.rows(t, [("A restart costs", "a restart costs seconds: a safe wheel", WATCH), ("Save the few numbers", "save the few numbers you need", SAFE), ("a bad pointer", "a bad pointer can stop everything", BAD)], 0, 1.3, 1.3, 50)

    # ============================================================ 8 - guard
    def earth_(self, at=(-3.6, -.1), r=1.3):
        return ok(VGroup(Circle(r, stroke_width=0, fill_color=EARTH, fill_opacity=1), Ellipse(width=r * .9, height=r * .5, stroke_width=0, fill_color=GROUND, fill_opacity=1).move_to([-.3 * r, .3 * r, 0]), Ellipse(width=r * .6, height=r * .7, stroke_width=0, fill_color=GROUND, fill_opacity=1).move_to([.35 * r, -.35 * r, 0])).shift(pic(at)))

    def p_guard_1(self, t):
        o, R = np.array([-3.4, -.3, 0]), 2.1
        self.show([FadeIn(self.earth_(o[:2])), FadeIn(ok(Circle(R, color=GREY_D, stroke_width=4).move_to(o)))], rt=.2)
        at = lambda q: tuple((o + R * np.array([np.cos(q), np.sin(q), 0]))[:2])
        m = self.craft(at(1.2), 0, .7)
        t.do(FadeIn(m), rt=.2)
        t.at("For most of an orbit", self.go(m, lambda s: self.craft(at(1.2 - 3.4 * s), 0, .7)), FadeIn(ok(Arc(R, .7, 1.4, color=GOOD, stroke_width=9, arc_center=o))), FadeIn(T("in contact", .6, 1.7, 40, GOOD)), rt=2.4)
        t.at("Who reacts", FadeIn(T("who reacts?", 3.4, 0, 60, CTRL)))

    def p_guard_2(self, t):
        self.show([], rt=.1)
        t.at("the Limit Checker", FadeIn(self.app("Limit Checker", (-3.6, 1.4), WATCH, 4.6, 1.3, 46)))
        t.at("and compares", FadeIn(T("reads and compares", -3.6, .2, 42)))
        t.at("called Stored Command", FadeIn(self.app("Stored Command", (3.6, 1.4), GOOD, 4.6, 1.3, 46)))
        t.at("small lists of commands", FadeIn(self.slip([("list 1", "..."), ("list 2", "..."), ("list 3", "...")], (3.6, -.9), 4.0, 42, GOOD)))
        t.at("When the guard calls", FadeIn(self.arrow((-1.2, 1.4), (1.2, 1.4), WATCH)))

    def p_guard_3(self, t):
        b, w = ValueTracker(0), ValueTracker(0)
        self.show([FadeIn(self.wheel_sat((-3.2, .3), b, w, .95))], rt=.2)
        t.at("A steady torque pushes", FadeIn(ok(CurvedArrow([-1.6, 1.9, 0], [-4.8, 1.9, 0], angle=1.0, color=BAD, stroke_width=8))), FadeIn(T("steady torque", 3.2, 1.8, 46, BAD)))
        t.at("faster and faster", w.animate(rate_func=lambda s: s * s).set_value(16), FadeIn(T("faster and faster", 3.2, .7, 46, GOOD)), rt=2.4)
        t.at("it's full", FadeIn(T("full", 3.2, -.4, 60, BAD)))
        t.at("magnetic coils", FadeIn(T("unload it before that", 3.2, -1.6, 46, SENS)))

    def p_guard_4(self, t):
        self.show([], rt=.1)
        t.at("what to watch", FadeIn(T("1  what to watch", 0, 2.1, 44, SENS)))
        t.at("larger than one newton", FadeIn(self.app("wheel momentum > 1 N m s ?", (0, 1.1), SENS, 9.6, 1.1, 48)))
        t.at("when to act", FadeIn(T("2  when to act", 0, -.3, 44, WATCH)))
        t.at("three times in a row", FadeIn(self.app("3 times in a row: run list 3", (0, -1.3), WATCH, 9.6, 1.1, 48)))

    def p_guard_5(self, t):
        self.show([], rt=.1)
        t.at("Why three times", FadeIn(T("why 3?", 0, .9, 110, CTRL)))
        t.at("Why not act at once", FadeIn(T("why not at once?", 0, -1.2, 54)))

    def p_guard_6(self, t):
        g, P = self.graph((0, 10), (0, 1.6), (), "samples", (-5.6, -1.5), 7.0, 3.6)
        self.show([FadeIn(g), FadeIn(self.level(P, 0, 10, 1.0))], rt=.2)
        t.at("one single number", *[FadeIn(ok(Dot(P(x, y), radius=.12, color=SENS))) for x, y in ((1, .5), (2, .52), (3, .54), (4, .56), (6, .6), (7, .62), (8, .64))], rt=.5)
        t.at("A bit can flip", FadeIn(ok(Dot(P(5, 1.4), radius=.17, color=BAD))), FadeIn(T("one bad sample", 4.2, 1.6, 42, BAD)))
        t.at("wait too long", FadeIn(T("too late?", 4.2, .3, 46, WATCH)))
        t.at("a decision for you", FadeIn(T("your decision", 4.2, -1.0, 50, CTRL)))

    def p_guard_7(self, t):
        g, P = self.graph((0, 160), (0, 1.25), (0, .5, 1), "seconds", (-5.2, -2.2), 11.2, 4.2, "momentum in N m s, measured")
        x = 2.0 * np.arange(len(E_H))
        self.show([FadeIn(g)], rt=.3)
        self.draw(t, P, x[:51], E_H[:51], SENS, "The momentum climbs", 2.6)
        t.at("crosses the line", FadeIn(self.level(P, 0, 160, 1.0)), rt=.4)
        t.at("one, two, three", FadeIn(T("1, 2, 3", *P(108, 1.18)[:2], 42, WATCH)))
        self.draw(t, P, x[50:78], E_H[50:78], GOOD, "Then the list starts", 2.0)
        t.at("held the satellite", FadeIn(T("angle: 0.5 degrees at most", *P(76, .16)[:2], 38, CTRL)))
        assert np.abs(E_DEG).max() <= .5

    def p_guard_8(self, t):
        self.show([], rt=.1)
        t.at("Our first try failed", FadeIn(T("first try: failed", 0, 2.1, 50, BAD)))
        t.at("a wrong checksum", FadeIn(self.slip([("list 3", "coils on"), ("checksum", "wrong")], (-3.4, .3), 5.6, 42, BAD, {1: BAD})))
        t.at("refused to send it", FadeIn(self.arrow((-.5, .3), (.9, .3))), FadeIn(self.app("refused", (3.2, .3), WATCH, 4.0, 1.3, 48)))
        t.at("the right thing", FadeIn(T("annoying, and right", 0, -1.8, 50, GOOD)))

    def p_guard_9(self, t):
        self.show([], rt=.1)
        t.at("the guard is switched off", FadeIn(T("1  after the start: off", -5.6 + 3.9, 1.5, 50, BAD)))
        t.at("switch it on", FadeIn(T("switch it on", 4.4, 1.5, 44, GOOD)))
        t.at("this rule only watches", FadeIn(T("2  after one action: only watching", -.6, .1, 50, BAD)))
        t.at("arm it again", FadeIn(T("arm it again", 0, -1.1, 46, GOOD)))
        t.at("one time", FadeIn(T("one time, not forever", 0, -2.3, 48, WATCH)))

    def p_guard_10(self, t):
        self.show([FadeIn(self.craft((-4.8, .6), 20, 1.5)), FadeIn(T("LADEE", -4.8, -1.9, 44, CTRL))], rt=.2)
        t.at("A rule in a table", FadeIn(self.app("rule in a table", (2.0, 1.5), SENS, 6.4, 1.1, 46)))
        t.at("The rule was wrong", FadeIn(T("the rule: wrong", 2.0, .2, 46, BAD)), FadeIn(T("the machine: fine", 2.0, -.7, 46, GOOD)))
        t.at("changed in flight", FadeIn(T("changed in flight", 2.0, -2.0, 52, GOOD)))

    def p_guard_11(self, t):
        self.show([], rt=.1)
        X = (-4.4, 0, 4.4)
        for i, (cue, s, c) in enumerate((("Watch a value", "watch", SENS), ("count to be sure", "count", WATCH), ("run a prepared list", "run a list", GOOD))):
            m = [FadeIn(self.app(s, (X[i], .8), c, 3.2, 1.3, 48))]
            if i:
                m.append(FadeIn(self.arrow((X[i] - 2.7, .8), (X[i] - 1.7, .8))))
            t.at(cue, *m, rt=.5)
        t.at("exactly as clever", FadeIn(T("only as clever as your limits", 0, -1.3, 52, CTRL)))

    # ============================================================ 9 - limits
    def p_limits_1(self, t):
        self.show([], rt=.1)
        for cue, s, x, c in (("you download it", "download", -4.4, SENS), ("add your controller", "add", 0, CTRL), ("and fly", "fly", 4.4, GOOD)):
            t.at(cue, FadeIn(self.app(s, (x, .9), c, 3.4, 1.3, 48)), rt=.5)
        t.at("what you don't get", FadeIn(self.x_((4.4, -.4), BAD, .4, 14)), FadeIn(T("what's missing?", 0, -1.4, 56)))

    def p_limits_2(self, t):
        self.show([], rt=.1)
        t.at("is an example", FadeIn(T("the package: an example", 0, 1.7, 54, SENS)))
        t.at("hasn't been fully checked", FadeIn(T("not fully checked for operations", 0, .5, 50, WATCH)))
        t.at("All the tests", FadeIn(T("the tests for your mission: your job", 0, -1.2, 50, CTRL)))

    def p_limits_3(self, t):
        self.show([], rt=.1)
        t.at("only for the lab", FadeIn(T("only for the lab", 0, 2.2, 48, WATCH)))
        t.at("receives commands", FadeIn(self.app("network", (-4.4, .8), GREY_B, 3.2, 1.2, 44)), FadeIn(self.arrow((-2.7, .8), (-1.7, .8))), FadeIn(self.app("commands in", (.3, .8), WATCH, 3.8, 1.2, 44)), FadeIn(self.arrow((2.3, .8), (3.3, .8))), FadeIn(self.app("bus", (4.6, .8), SENS, 2.4, 1.2, 44)))
        t.at("no radio in it", FadeIn(T("no radio, no protection", 0, -.7, 48, BAD)))
        t.at("write that part yourself", FadeIn(T("your part: for your radio", 0, -2.0, 50, CTRL)))

    def p_limits_4(self, t):
        self.show([], rt=.1)
        g = VGroup(*[Square(.26, stroke_width=0, fill_color=GOOD if i < 197 else BAD, fill_opacity=.95).move_to([-5.9 + .33 * (i % 22), 1.7 - .33 * (i // 22), 0]) for i in range(198)])
        t.at("almost two hundred", FadeIn(ok(g)), FadeIn(T("198 programs", 4.3, 1.5, 40)))
        t.at("all of them passed", FadeIn(T("197 passed", 4.3, .5, 46, GOOD)))
        t.at("That one needs", FadeIn(T("1: no such", 4.3, -.4, 40, BAD)), FadeIn(T("network here", 4.3, -.95, 40, BAD)))
        t.at("doesn't tell you", FadeIn(T("the parts work here. Your satellite?", 0, -2.2, 50, CTRL)))

    def p_limits_5(self, t):
        self.show([], rt=.1)
        t.at("your control law", FadeIn(self.app("your control law", (0, 1.5), CTRL, 5.6, 1.3, 50)))
        t.at("Is it stable", FadeIn(T("stable?", -3.0, -.7, 56)))
        t.at("point well enough", FadeIn(T("precise?", 3.0, -.7, 56)))

    def p_limits_6(self, t):
        self.show([], rt=.1)
        t.at("Nothing", FadeIn(T("nothing", 0, 2.0, 64, BAD)), rt=.4)
        t.at("carries the message", FadeIn(self.post((0, .7), SENS, 2.0)))
        t.at("what's in it", FadeIn(T("delivered, whatever is in it", 0, -.4, 46, SENS)))
        t.at("The gains", FadeIn(T("gains, margins, tests: yours", 0, -1.9, 52, CTRL)))

    def p_limits_7(self, t):
        self.show([], rt=.1)
        t.at("On one NASA satellite", FadeIn(T("a big satellite", -3.6, 2.2, 42, SENS)))
        t.at("less than half", FadeIn(T("a bit less than half", -3.6, 1.4, 38)), FadeIn(T("of the lines", -3.6, .85, 38)))
        o = -6.0
        t.at("a third of a memory", FadeIn(ok(VGroup(Rectangle(width=4.8, height=1.0, color=WHITE, stroke_width=5).move_to([o, -.4, 0], aligned_edge=LEFT), Rectangle(width=4.8 * .35, height=1.0, stroke_width=0, fill_color=SENS, fill_opacity=.8).move_to([o, -.4, 0], aligned_edge=LEFT)))), FadeIn(T("a third of 2 megabytes", -3.6, -1.3, 40)))
        t.at("The chip in our drone", FadeIn(T("our drone", 3.6, 2.2, 42, CTRL)), FadeIn(ok(Rectangle(width=2.4, height=1.0, color=CTRL, stroke_width=5).move_to([3.6, -.4, 0]))), FadeIn(T("1 megabyte in total", 3.6, -1.3, 40)))
        t.at("a simple loop", FadeIn(T("the drone: a simple loop", 0, -2.5, 46, GOOD)))

    def p_limits_8(self, t):
        self.show([], rt=.1)
        t.at("gives you the house", FadeIn(self.house(names=("the ground", "the foundation", "water and power", "your rooms"))))
        t.at("doesn't furnish it", FadeIn(T("no furniture", 3.5, .6, 46, WATCH)))
        t.at("if you can cook", FadeIn(T("can you cook?", 3.5, -.7, 50, CTRL)))

    # ============================================================ 10 - recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.bus(-1.2))], rt=.2)
        m = self.post((-5.0, -1.2), SENS, 1.4)
        t.at("one single measurement", FadeIn(m), rt=.4)
        t.do(self.moving(m, (-5.0, -1.2), (4.8, -1.2), lambda p: self.post(p, SENS, 1.4)), rt=1.6)

    def p_recap_2(self, t):
        self.show([FadeIn(self.bus(-1.8))], rt=.2)
        t.at("gives the beat", FadeIn(self.app("scheduler", (-4.7, 1.4), SAFE, 3.0, 1.1, 40)))
        t.at("reads the gyro", FadeIn(self.arrow((-3.1, 1.4), (-1.7, 1.4), SAFE)), FadeIn(self.app("gyro app", (0, 1.4), SENS, 3.0, 1.1, 40)))
        m = self.post((0, .5), SENS)
        t.at("publishes a message", FadeIn(m), rt=.3)
        t.do(self.moving(m, (0, .5), (0, -1.8), lambda p: self.post(p)), rt=.6)
        t.at("into the pipe", self.moving(m, (0, -1.8), (4.4, -1.8), lambda p: self.post(p)), FadeIn(self.pipe((4.4, -.4), 1)), rt=.9)
        t.at("your controller wakes up", FadeIn(self.arrow((4.4, .05), (4.4, .8), CTRL)), FadeIn(self.app("controller", (4.4, 1.4), CTRL, 3.0, 1.1, 40)))

    def p_recap_3(self, t):
        self.show([], rt=.1)
        P = ((-4.4, 1.4), (0, 1.4), (4.4, 1.4), (4.4, -.8), (0, -.8), (-4.4, -.8))
        W = (("the counter and the age", "counter, age", SENS), ("the gains from a table", "gains", WATCH), ("calculates the torque", "calculate", CTRL), ("publishes it", "publish", GOOD), ("into the safe", "safe", SAFE), ("back to sleep", "sleep", GREY_A))
        for i, ((cue, s, c), p) in enumerate(zip(W, P)):
            m = [FadeIn(self.app(s, p, c, 3.2, 1.2, 42))]
            if i:
                a, b = np.array(P[i - 1]), np.array(p)
                d = (b - a) / np.linalg.norm(b - a)
                m.append(FadeIn(self.arrow(a + d * (1.7 if d[0] else .7), b - d * (1.7 if d[0] else .7))))
            t.at(cue, *m, rt=.5)

    def p_recap_4(self, t):
        self.show([], rt=.1)
        self.rows(t, [("A slow logger", "slow logger: loses its own messages", LOG_), ("A guard watches", "guard: watches the wheel", WATCH), ("brings it back", "crash: back after a few seconds", GOOD)], 0, 1.4, 1.3, 50)

    def p_recap_5(self, t):
        self.show([], rt=.1)
        t.at("the C F S repository", FadeIn(self.mono("github.com/nasa/cFS", 0, 1.8, 46, SENS)))
        self.rows(t, [("Start with the start file", "1  the start file", WHITE), ("the messages that", "2  the messages on the screen", WHITE), ("stop one app", "3  stop one app, and watch", CTRL)], 0, .5, 1.1, 48)

    def p_recap_6(self, t):
        self.show([], rt=.1)
        t.at("you met Basilisk", FadeIn(self.app("Basilisk: design and test", (0, 1.7), WATCH, 9.0, 1.1, 46)))
        t.at("at the University", FadeIn(T("AVS Lab, University of Colorado Boulder", 0, .8, 36, GREY_A)))
        t.at("where it goes to work", FadeIn(self.app("core Flight System: at work", (0, -.4), SENS, 9.0, 1.1, 46)))
        t.at("the ground system", FadeIn(self.app("next: the ground system", (0, -2.0), GOOD, 9.0, 1.1, 46)))

    def p_recap_7(self, t):
        self.show([], rt=.1)
        t.at("had to restart right now", FadeIn(self.craft((-3.8, .2), 35, 2.0)))
        t.at("which numbers", FadeIn(self.safe((3.2, .3), 1.3, ("?", "?"))), FadeIn(T("your numbers", 3.2, -1.8, 46, SAFE)))

    def p_recap_8(self, t):
        self.show([], rt=.1)
        t.at("never fails", FadeIn(T("not: it never fails", 0, 1.7, 50, GREY_A)))
        t.at("a failure stays small", FadeIn(T("a failure stays small", 0, .2, 60, GOOD)))
        t.at("with a table", FadeIn(T("and a table can repair it", 0, -1.3, 60, SENS)))
