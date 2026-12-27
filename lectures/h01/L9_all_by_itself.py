"""h01.L9 - All by itself: the pictures.

The words are in L9_all_by_itself.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). No code and no gains. Curves that look like a measurement are marked "simulated",
"a sketch" or "an example". Drawn propellers turn slowly, so that you can see them.
Sources: L9_all_by_itself.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

CLOTH, SHEET = "#3b4250", "#e9edf2"
assert 3.4 < 40 * 10 / 115200 * 1e3 < 3.5 and round(100 * (1 - (6 / 7) ** 2)) == 27                    # ms; % of the thrust
assert 7.0 < np.degrees(.1 / .8) < 7.3 and abs(.01 * 30 - .3) < 1e-9                                   # deg/s; m
MARS_T = np.array([0, 5.9, 35.9, 39.1])                                                          # s: up, 30 s of hovering, down


def tremble(n, seed, width):
    """Smooth noise with a deviation of about one."""
    w = np.random.default_rng(seed).standard_normal(n + 2 * width)
    y = np.convolve(w, np.hanning(width + 2)[1:-1], "same")[width:n + width]
    return y / y.std()


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {"open.3": "nobody could have helped", "chip.2": "is it fast enough?", "chip.5": "not equal", "dream.3": "what is new here?", "dream.10": "what would you try first?", "weigh.3": "the wind on the plate", "weigh.6": "full, and tired",
             "place.3": "what does the camera need?", "place.5": "a trick that fools the camera", "place.9": "white, or a pattern?", "rules.3": "turn off the motors?", "fly.3": "at this moment?", "fly.7": "why in a row?", "truth.4": "why?",
             "truth.7": "no reason found?", "truth.8": "“I don't know yet”", "open.6": "at the end you know", "dream.4": "the time, and the wires", "rules.5": "a contradiction?", "place.4": "the height", "place.10": "bright, with a pattern"}

    # ------------------------------------------------------------------ helpers
    def arrow_(self, a, b, c=WHITE, sw=9):
        return ok(arrow2(pic(a), pic(b), c, sw=sw, tip=.3))

    def both_(self, a, b, c=KEY):
        return ok(DoubleArrow(pic(a), pic(b), buff=0, color=c, stroke_width=7, tip_length=.22))

    def wall(self, y, x0, x1, c=SHEET, sw=26):
        return ok(Line([x0, y, 0], [x1, y, 0], color=c, stroke_width=sw))

    def rises(self, x, y0, y1, k=1.0, **kw):
        """alpha -> the drone on a soft way from y0 to y1."""
        return lambda a: self.whoop((x, y0 + (y1 - y0) * smooth(a)), k, **kw)

    def rig(self, at, v, k=1.0, out=0.0, spin=True):
        """The drone clamped to a post on a kitchen scale. out: how far the arm reaches beside the scale."""
        o = pic(at)
        g = VGroup(self.dial(at, v, .8 * k), Line(o + k * np.array([0, 1.4, 0]), o + k * np.array([0, 2.75, 0]), color="#8a5a2b", stroke_width=20 * k))
        if out:
            g.add(Line(o + k * np.array([.1, 2.75, 0]), o + k * np.array([-out, 2.75, 0]), color="#8a5a2b", stroke_width=20 * k))
        g.add(self.whoop((at[0] - k * out, at[1] + 3.0 * k), k, spin=spin))
        return ok(g)

    def linked(self, s="a world"):
        """The computer, the cable and the drone without propellers on the table."""
        return ok(VGroup(self.desk(-1.9), self.laptop((-3.6, -.35), .85, (s,), SENSE, 40), self.whoop((3.6, -1.35), 1.0, props=False), self.cord((-1.6, -1.55), (2.9, -1.35), KEY, .15)))

    def swing_(self, m, at, f, k):
        return self.go(m, lambda a: self.whoop(at, k, f(a), props=False))

    def dots_(self, x0, x1, y0, h, seed=3):
        """Dark marks on a bright floor, seen from above."""
        r = np.random.default_rng(seed)
        g = VGroup(Rectangle(width=x1 - x0, height=h, stroke_width=0, fill_color=SHEET, fill_opacity=1).move_to([(x0 + x1) / 2, y0, 0]))
        for _ in range(9):
            x, y, q, L = r.uniform(x0 + .5, x1 - .5), y0 + r.uniform(-.5, .5) * max(0, h - .6), r.uniform(0, PI) if h > .7 else 0, .32
            d = L * np.array([np.cos(q), np.sin(q), 0])
            g.add(Line([x, y, 0] - d, [x, y, 0] + d, color="#2c3440", stroke_width=13))
        return ok(g)

    def seen(self, at, shift, R=1.25, c=SENSE):
        """What the camera sees: a round picture of a pattern that has moved by shift."""
        r = np.random.default_rng(9)
        g = VGroup(Circle(R, color=c, stroke_width=8, fill_color=SHEET, fill_opacity=1))
        for x, y in r.uniform(-1, 1, (70, 2)) * [2.6, 1.0]:
            p = np.array([(x * R + shift + 2.6 * R) % (5.2 * R) - 2.6 * R, y * R, 0])
            if np.hypot(*p[:2]) < R - .17:
                g.add(Dot(p, radius=.085, color="#2c3440"))
        return ok(g.shift(pic(at)))

    # ============================================================ 0 - three hours of waiting
    def p_open_1(self, t):
        m = self.ingenuity((-3.2, -1.5), .9)
        self.show([FadeIn(self.floor(-2.45, color=MARS_)), FadeIn(m), FadeIn(T("Mars, 19 April 2021", 3.2, 2.2, 42, MARS_))], rt=.3)
        t.at("it takes off", self.go(m, lambda a: self.ingenuity((-3.2, -1.5 + 2.3 * smooth(a)), .9)), rt=1.6)
        t.at("three metres", FadeIn(self.both_((-5.3, -2.3), (-5.3, -.15))), FadeIn(T("3 m", -5.95, -1.1, 38, KEY)), FadeIn(T("30 s of hovering", 3.2, 1.0, 46)))
        t.at("and it lands", self.go(m, lambda a: self.ingenuity((-3.2, .8 - 2.3 * smooth(a)), .9)), rt=1.4)
        t.at("Thirty nine seconds", FadeIn(T("39 s", 3.2, -.3, 72, KEY)))

    def p_open_2(self, t):
        self.show([FadeIn(self.screen((0, .1), 9.6, 4.6)), FadeIn(self.person((-5.8, -1.7), .9)), FadeIn(self.person((5.8, -1.7), .9))], rt=.3)
        w = T("no news", 0, .2, 56, GREY_B)
        t.at("they know nothing", FadeIn(w))
        t.at("more than three hours", FadeOut(w), FadeIn(T("3 hours later", 0, 1.8, 44, KEY)))
        P = lambda a, b: np.array([-3.8 + 7.6 * a / 45, -1.5 + 2.4 * b / 3.3, 0])  # noqa: E731
        c = VMobject(color=GOOD, stroke_width=10).set_points_as_corners([P(0, 0), P(3, 0), *[P(3 + x, 3 * smooth(x / 5.9)) for x in np.linspace(0, 5.9, 20)], *[P(38.9 + x, 3 - 3 * smooth(x / 3.2)) for x in np.linspace(0, 3.2, 20)], P(45, 0)])
        t.at("a line that goes up", Create(ok(c), rate_func=linear), FadeIn(self.fake((3.7, 1.8), "a sketch")), rt=2.8)
        t.at("they cheer", FadeIn(self.person((-5.8, -1.7), .9, KEY, "up")), FadeIn(self.person((5.8, -1.7), .9, KEY, "up")))

    def p_open_3(self, t):
        self.show([], rt=.1)
        t.at("No joystick", FadeIn(self.remote((-3.4, .3), 1.1)), FadeIn(self.cross_((-3.4, .3), 4.2)))
        t.at("before the flight", FadeIn(T("solved before the flight,", 2.9, .7, 44, KEY)), FadeIn(T("by the machine itself", 2.9, .1, 44, KEY)))

    def p_open_4(self, t):
        m = self.tether((-3.2, -1.9), -2.4, eye=True)
        self.show([FadeIn(self.floor(-2.4)), FadeIn(m)], rt=.3)
        t.at("take off, hover", self.go(m, lambda a: self.tether((-3.2, -1.9 + 2.5 * smooth(a)), -2.4, eye=True)), rt=1.6)
        t.at("All by itself", FadeIn(self.block("your filter", (3.4, 1.9), SENSE, 4.2, .9, 42)), FadeIn(self.block("your controller", (3.4, .8), KEY, 4.2, .9, 42)), FadeIn(self.block("your code", (3.4, -.3), GOOD, 4.2, .9, 42)))
        t.at("eighty centimetres", FadeIn(self.both_((-5.8, -2.3), (-5.8, .2))), FadeIn(T("80 cm, 30 s", 3.4, -1.5, 48)))

    def p_open_5(self, t):
        self.show([FadeIn(T("the last drone lab, Module 10", 0, 2.2, 48, KEY))], rt=.3)
        m = self.path_(0, -.2)
        t.at("comes together", FadeIn(m), self.lit(m, 4, -.2), rt=.6)
        t.at("every old mistake", FadeIn(T("old mistakes come back", 0, 1.1, 44, BAD)))
        t.at("one thing at a time", self.lit(m, 5, -.2), FadeIn(T("let go of one thing at a time", 0, -2.1, 48, GOOD)))

    def p_open_6(self, t):
        self.show([], rt=.1)
        self.steps(t, [("moves onto the chip", "how your code moves onto the chip"), ("make the chip believe", "how the chip believes that it flies"), ("the rules for a drone", "the rules for a drone that decides"), ("told the truth", "did your simulation tell the truth?")], -5.6, 1.5, 1.15, 48)

    # ============================================================ 1 - moving in
    def p_chip_1(self, t):
        self.show([], rt=.1)
        t.at("without propellers", FadeIn(self.whoop((0, 1.7), .9, props=False)), FadeIn(T("no propellers", 0, .7, 40, GOOD)))
        t.at("a palace", FadeIn(self.block("computer: a palace", (-3.5, -1.0), SENSE, 5.4, 2.2, 50)))
        t.at("the small chip", FadeIn(self.chip((4.2, -1.0), "chip", 1.7, 1.1, KEY, 40)), FadeIn(self.arrow_((-.6, -1.0), (2.9, -1.0))))

    def times(self):
        """Many times of one round, in % of the time that there is: an example."""
        return np.clip(22 + 2.2 * np.random.default_rng(2).standard_normal(180), 16, 30)

    def rounds(self, long=False):
        g, P = self.chart((-6.0, -1.9), 8.2, 4.2, (0, 180), (0, 110))
        v = self.times()
        v[118] = 46
        bars = VGroup(*[Line(P(i + .5, 0), P(i + .5, y), color=BAD if y > 40 else SENSE, stroke_width=5) for i, y in enumerate(v) if long or y < 40])
        return VGroup(g, T("each round", -2.0, -2.35, 34, GREY_B)), P, ok(bars)

    def p_chip_2(self, t):
        self.show([], rt=.1)
        g, P, b = self.rounds()
        t.at("with a clock", FadeIn(g), FadeIn(self.fake((4.9, 2.4), "an example")))
        t.at("thousands of times", FadeIn(b), rt=1.4)
        t.at("The average", FadeIn(T("the average?", 4.4, .4, 46, KEY)))

    def p_chip_3(self, t):
        g, P, b = self.rounds(True)
        self.show([FadeIn(g), FadeIn(b), FadeIn(self.fake((4.9, 2.4), "an example")), FadeIn(self.arrow_((1.2, 1.4), P(120, 47), BAD, 11)), FadeIn(T("the longest", 4.4, 1.3, 44, BAD))], rt=.3)
        t.at("only use half", FadeIn(ok(DashedLine(P(0, 50), P(180, 50), color=KEY, stroke_width=8))), FadeIn(T("half of the time", 4.4, .05, 40, KEY)))
        t.at("your reserve", FadeIn(self.area(P, np.array([0, 180.]), [50, 50], [100, 100], GOOD, .25)), FadeIn(T("reserve", 4.4, -1.0, 44, GOOD)))

    def p_chip_4(self, t):
        self.show([], rt=.1)
        t.at("a recording", FadeIn(self.block("recording", (-4.6, .3), WHITE, 3.4, 1.2, 46)))
        t.at("to the chip", FadeIn(self.chip((.4, 1.5), "chip", 2.6, 1.1, KEY, 44)), FadeIn(self.arrow_((-2.7, .6), (-1.2, 1.3))))
        t.at("sends the answers back", FadeIn(self.arrow_((1.9, 1.4), (3.6, .7), KEY)))
        t.at("your computer calculates", FadeIn(self.block("computer", (.4, -.9), SENSE, 3.0, 1.1, 44)), FadeIn(self.arrow_((-2.7, 0), (-1.3, -.7))), FadeIn(self.arrow_((2.1, -.8), (3.6, -.1), SENSE)), FadeIn(T("= ?", 4.7, .3, 72, GOOD)))

    def p_chip_5(self, t):
        self.show([], rt=.1)
        t.at("the seventh place", FadeIn(self.mono("chip      1.234568", 0, .5, 52, KEY)), FadeIn(self.mono("computer  1.234567", 0, -.6, 52, SENSE)))
        t.at("Is that a mistake", FadeIn(T("a mistake?", 0, -2.0, 50, BAD)), FadeIn(self.fake((4.9, 2.0), "an example")))

    def p_chip_6(self, t):
        self.show([], rt=.1)
        t.at("the short numbers", FadeIn(self.block("chip: short numbers", (-3.3, 1.7), KEY, 5.4, 1.1, 46)))
        t.at("the long ones", FadeIn(self.block("computer: long numbers", (3.3, 1.7), SENSE, 5.8, 1.1, 44)))
        t.at("a small difference is normal", FadeIn(T("a small difference is normal", 0, .4, 46, GOOD)))
        t.at("You decide that before", FadeIn(T("the limit, and the reason: first", 0, -.9, 46, KEY)))
        t.at("decide afterwards", FadeIn(T("afterwards, everything looks fine", 0, -2.0, 42, BAD)))

    def p_chip_7(self, t):
        self.show([FadeIn(self.chip((0, .5), "chip", 3.0, 1.7, KEY, 54))], rt=.3)
        for i, (w, s) in enumerate((("nonsense", "“not a number”"), ("no sensor should", "10 000 °/s"))):
            t.at(w, FadeIn(T(s, -4.5, 1.2 - 1.3 * i, 40, BAD)), FadeIn(self.arrow_((-2.9, 1.0 - 1.1 * i), (-1.7, .7 - .5 * i), BAD)))
        t.at("It may refuse them", FadeIn(T("refuse, or keep the old value", 0, -1.4, 44, GOOD)))
        t.at("to the motors", FadeIn(self.motor((4.6, .4), 1.0)), FadeIn(self.arrow_((1.8, .5), (3.5, .5), GREY_B)), FadeIn(self.cross_((2.6, .5), 1.6)), FadeIn(T("never to the motors", 0, -2.4, 44, BAD)))

    def p_chip_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The slowest round", "the slowest round: half of the time", KEY), ("have to agree", "chip = computer, within your limit", SENSE), ("nonsense stays outside", "nonsense stays outside", BAD)], 0, 1.3, 1.4, 50)

    # ============================================================ 2 - the drone dreams
    def p_dream_1(self, t):
        self.show([FadeIn(self.linked(""))], rt=.3)
        t.at("without propellers", FadeIn(T("no propellers", 3.6, -.1, 40, GOOD)))
        t.at("believes that it's flying", FadeIn(ok(Ellipse(width=3.6, height=1.6, color=WHITE, stroke_width=5, fill_color="#22324a", fill_opacity=1).move_to([3.6, 1.7, 0]))), FadeIn(ok(VGroup(Dot([3.3, .75, 0], radius=.1), Dot([3.4, .5, 0], radius=.07)))), FadeIn(self.whoop((3.6, 1.6), .6)))
        t.at("hardware in the loop", FadeIn(T("hardware in the loop", -2.6, 2.1, 46, KEY)))
        t.at("a world that doesn't exist", FadeIn(T("a world", -3.6, -.35, 44, SENSE)))

    def p_dream_2(self, t):
        self.show([FadeIn(self.block("computer: the world", (-3.9, .3), SENSE, 4.8, 1.6, 44)), FadeIn(self.block("drone: your code", (3.9, .3), KEY, 4.8, 1.6, 44))], rt=.3)
        t.at("your gyro would say this", FadeIn(self.arrow_((-2.6, 1.4), (2.6, 1.4), SENSE, 11)), FadeIn(T("sensor values", 0, 1.9, 44, SENSE)))
        t.at("these four commands", FadeIn(self.arrow_((2.6, -.8), (-2.6, -.8), KEY, 11)), FadeIn(T("four motor commands", 0, -1.35, 44, KEY)))
        t.at("a little bit further", FadeIn(T("the world moves one small step", 0, -2.5, 44)))

    def p_dream_3(self, t):
        self.show([], rt=.1)
        t.at("a hundred times", FadeIn(self.laptop((-3.2, -.2), 1.0, ("100 flights",), GOOD, 42)))
        t.at("What's new", FadeIn(T("what is new here?", 3.0, -.1, 50, KEY)))

    def p_dream_4(self, t):
        self.show([], rt=.1)
        t.at("waited politely", FadeIn(self.block("before: the world waits", (0, 1.7), GOOD, 6.6, 1.0, 46)))
        t.at("two machines", FadeIn(self.block("computer", (-4.4, -.3), SENSE, 3.2, 1.2, 44)), FadeIn(self.block("drone", (4.4, -.3), KEY, 3.2, 1.2, 44)), FadeIn(ok(Line([-2.7, -.3, 0], [2.7, -.3, 0], color=GREY_B, stroke_width=10))))
        d = Square(.35, stroke_width=0, fill_color=KEY, fill_opacity=1).move_to([-2.4, -.3, 0])
        t.at("A message needs time", FadeIn(d), rt=.2)
        t.do(self.go(d, lambda a: Square(.35, stroke_width=0, fill_color=KEY, fill_opacity=1).move_to([-2.4 + 2.4 * a, -.3, 0])), FadeIn(T("time", -1.6, -1.4, 46, KEY)), rt=1.0)
        t.at("one gets lost", FadeIn(self.cross_((0, -.3), 1.5)), FadeIn(T("lost?", 1.6, -1.4, 46, BAD)))

    def p_dream_5(self, t):
        self.show([], rt=.1)
        t.at("forty bytes", FadeIn(ok(VGroup(*[Square(.27, color=DARK, stroke_width=2, fill_color=SENSE, fill_opacity=1).move_to([-5.4 + .277 * i, 1.4, 0]) for i in range(40)]))), FadeIn(T("one message: 40 bytes", 0, .7, 44, SENSE)))
        t.at("bits per second", FadeIn(T("115 200 bits per second", 0, -.5, 50, KEY)))
        t.at("Is it", FadeIn(T("a lot?", 0, -1.7, 50)))

    def p_dream_6(self, t):
        self.show([FadeIn(tex(r"\frac{40 \times 10\ \text{bits}}{115\,200\ \text{bits/s}} = 3.5\ \text{ms}", size=70).move_to([0, 1.5, 0]))], rt=.3)
        x = lambda v: -5.4 + 2.7 * v  # noqa: E731
        t.at("a thousand times per second", *[FadeIn(ok(Line([x(i), -.9, 0], [x(i), -.2, 0], color=GREY_B, stroke_width=6))) for i in range(5)], FadeIn(ok(Line([x(0), -.9, 0], [x(4), -.9, 0], color=GREY_B, stroke_width=5))), FadeIn(T("one round: 1 ms", 0, -1.5, 40, GREY_A)))
        t.at("three rounds late", GrowFromEdge(ok(Rectangle(width=2.7 * 3.47, height=.32, stroke_width=0, fill_color=BAD, fill_opacity=.9).move_to([x(0), -.6, 0], aligned_edge=LEFT)), LEFT), FadeIn(T("the message: over 3 rounds", 0, .2, 40, BAD)), rt=1.4)
        t.at("a faster line", FadeIn(T("a faster line, or something clever", 0, -2.5, 44, KEY)))

    def p_dream_7(self, t):
        self.show([], rt=.1)
        t.at("The world waits", FadeIn(T("the world waits", 0, 2.0, 52, GOOD)))
        t.at("sends one step", FadeIn(self.block("one step", (-3.6, .5), SENSE, 3.6, 1.1, 46)), FadeIn(self.arrow_((-1.6, .7), (1.6, .7), SENSE)))
        t.at("when the answer is there", FadeIn(self.block("answer", (3.6, .5), KEY, 3.6, 1.1, 46)), FadeIn(self.arrow_((1.6, .3), (-1.6, .3), KEY)))
        b = VGroup(*[Square(.42, stroke_width=0, fill_color=WHITE if (i + j) % 2 else "#5a6474", fill_opacity=1).move_to([-6.2 + .42 * i, -2.0 + .42 * j, 0]) for i in range(5) for j in range(3)])
        t.at("chess by post", FadeIn(ok(b)), FadeIn(T("like chess by post: slow, but correct", .8, -1.6, 40)))

    def p_dream_8(self, t):
        self.show([], rt=.1)
        t.at("a number that counts", FadeIn(self.block("17", (-4.3, 1.5), KEY, 1.8, 1.2, 50)), FadeIn(self.block("sensor values", (-.2, 1.5), SENSE, 5.4, 1.2, 46)))
        t.at("and a checksum", FadeIn(self.block("check", (4.3, 1.5), GOOD, 2.6, 1.2, 46)))
        t.at("if one is missing", FadeIn(T("16, 17, 19: one is missing", 0, 0, 46, KEY)))
        t.at("if one is broken", FadeIn(T("wrong checksum: one is broken", 0, -1.0, 46, GOOD)))
        t.at("one too many", FadeIn(T("lost, and no reason? one too many", 0, -2.3, 44, BAD)))

    def p_dream_9(self, t):
        self.show([], rt=.1)
        t.at("there and back", FadeIn(self.arrow_((-5.6, 2.1), (-2.0, 2.1), SENSE)), FadeIn(self.arrow_((-2.0, 1.6), (-5.6, 1.6), KEY)), FadeIn(T("measure this delay", 2.2, 1.85, 44, KEY)))
        x = np.linspace(0, 5, 200)
        g, P = self.chart((-6.0, -2.3), 7.4, 2.9, (0, 5), (0, 1.35))
        y = 1 - np.exp(-1.6 * x) * np.cos(2.4 * x)
        t.at("the same flights", FadeIn(g), Create(self.curve(P, x, y, SENSE, 9)), FadeIn(T("on the computer", 4.2, .3, 40, SENSE)), FadeIn(self.fake((4.4, -2.2), "a sketch")), rt=1.4)
        t.at("in both worlds", Create(self.curve(P, x, y + .012 * np.sin(4 * x), KEY, 4)), FadeIn(T("on the drone", 4.2, -.4, 40, KEY)), rt=1.4)
        t.at("live with the real timing", FadeIn(T("the timing is fine", 4.2, -1.3, 40, GOOD)))

    def p_dream_10(self, t):
        self.show([], rt=.1)
        t.at("never do in real life", FadeIn(T("things you never do in real life", 0, -.4, 46, KEY)))

    def p_dream_11(self, t):
        self.show([], rt=.1)
        m = self.whoop((-3.4, .8), 1.0)
        t.at("tilt the world", FadeIn(m), rt=.3)
        t.do(self.go(m, lambda a: self.whoop((-3.4, .8), 1.0, 40 * smooth(a), a < .85)), FadeIn(T("40°: motors off?", -3.4, -1.0, 44, BAD)), rt=1.4)
        q = self.whoop((3.4, 1.2), 1.0, eye=True)
        t.at("take away its eye", FadeIn(q), FadeIn(self.cross_((5.6, 1.6), 1.4)), rt=.5)
        t.at("comes down gently", self.go(q, lambda a: self.whoop((3.4, 1.2 - 1.0 * a), 1.0, eye=True)), FadeIn(T("no eye: gently down?", 3.4, -1.0, 44, KEY)), rt=1.6)
        t.at("Nobody gets hurt", FadeIn(T("in the dream, it may crash", 0, -2.5, 46, GOOD)))

    def p_dream_12(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The real board", "a real board, a calculated world", SENSE), ("That tests the timing", "tests the timing and the cable", KEY), ("all the bad days", "and all the bad days", BAD), ("only a model", "but the air is only a model", GREY_A)], 0, 1.6, 1.15, 50)

    # ============================================================ 3 - the kitchen scale
    def p_weigh_1(self, t):
        self.show([], rt=.1)
        t.at("a kitchen scale", FadeIn(self.dial((-3.8, -.4), .3, 1.15)))
        t.at("a motor pushes this hard", FadeIn(T("command: push", 2.8, 1.6, 48, KEY)))
        t.at("a number from a page", FadeIn(T("from a page, or a guess", 2.8, .3, 44, BAD)))
        t.at("Now you weigh it", FadeIn(T("now you weigh it", 2.8, -1.1, 50, GOOD)))

    def p_weigh_2(self, t):
        m = self.rig((-3.4, -1.2), .0, 1.0, spin=False)
        self.show([FadeIn(m), FadeIn(self.desk(-2.5, -6.2, -.6))], rt=.3)
        t.at("Really clamped", FadeIn(T("clamped, with screws", 3.0, 2.0, 44, GOOD)))
        t.at("put on the glasses", FadeIn(self.eye_((3.0, .5), .9, WHITE, True)))
        t.at("Nobody stands beside", FadeIn(ok(DashedLine([-6.4, 1.98, 0], [-.4, 1.98, 0], color=BAD, stroke_width=8))), FadeIn(T("nobody beside the propellers", 3.0, -1.0, 38, BAD)))
        t.at("the scale shows you", self.go(m, lambda a: self.rig((-3.4, -1.2), .28 * a, 1.0)), FadeIn(T("the scale shows the force", 3.0, -2.0, 38, KEY)), rt=1.4)

    def p_weigh_3(self, t):
        self.show([], rt=.1)
        t.at("blows air down", FadeIn(self.rig((0, -1.4), .15, .95)), *[FadeIn(self.arrow_((x, 1.1), (x, .1), SENSE, 9)) for x in (-1.25, -.8, .8, 1.25)])

    def p_weigh_4(self, t):
        self.show([FadeIn(self.rig((-4.3, -1.4), .15, .9))], rt=.3)
        t.at("The propeller pulls up", FadeIn(self.arrow_((-5.9, 1.4), (-5.9, 2.6), GOOD, 12)))
        t.at("the air pushes down", *[FadeIn(self.arrow_((x, .9), (x, .0), BAD, 9)) for x in (-5.4, -3.2)], FadeIn(T("too little", -1.7, .4, 42, BAD)))
        t.at("go past the scale", FadeIn(self.rig((4.6, -1.4), .28, .9, 3.0)), *[FadeIn(self.arrow_((x, .9), (x, -1.9), GOOD, 9)) for x in (.75, 3.0)])
        t.at("worth anything", FadeIn(T("the air has to pass the scale", 0, -2.85, 38, KEY)))

    def p_weigh_5(self, t):
        g, P = self.chart((-6.0, -2.1), 7.8, 4.2, (0, 1.05), (0, 1.1), "speed", "thrust")
        x = np.linspace(.15, 1, 9)
        y = x * x + .018 * tremble(9, 1, 1)
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5), "a sketch"))], rt=.3)
        t.at("at each step you write", LaggedStart(*[FadeIn(ok(Dot(P(a, b), radius=.12, color=KEY))) for a, b in zip(x, y)], lag_ratio=.4), rt=2.4)
        t.at("draw a curve", Create(self.curve(P, np.linspace(0, 1.02, 60), np.linspace(0, 1.02, 60) ** 2, GOOD, 7)), FadeIn(T("not a straight line", 4.3, 1.4, 38, GOOD)), rt=1.4)
        t.at("the square of the speed", FadeIn(tex(r"T \sim \Omega^2", size=72, color=KEY).move_to([4.3, .3, 0])))
        t.at("four times as much", FadeIn(T("2 × speed:", 4.3, -1.0, 42)), FadeIn(T("4 × thrust", 4.3, -1.6, 42)))

    def p_weigh_6(self, t):
        self.show([], rt=.1)
        t.at("a full battery", FadeIn(self.cell((-3.4, .3), 1.1, .97, GOOD)), FadeIn(T("full", -3.4, -1.0, 46, GOOD)))
        t.at("a tired one", FadeIn(self.cell((3.0, .3), 1.1, .3, BAD)), FadeIn(T("tired", 3.0, -1.0, 46, BAD)))
        t.at("the same curve", FadeIn(T("the same curve?", 0, -2.3, 48, KEY)))

    def p_weigh_7(self, t):
        g, P = self.chart((-6.0, -2.1), 7.6, 4.2, (0, 1.05), (0, 1.1), "command", "thrust")
        x = np.linspace(0, 1.02, 60)
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5), "a sketch")), FadeIn(self.curve(P, x, x ** 2, GOOD, 8)), FadeIn(T("full", 2.2, 1.7, 40, GOOD))], rt=.3)
        t.at("goes down by one seventh", FadeIn(T("voltage: −1/7", 4.4, .8, 42, BAD)))
        t.at("about a quarter", Create(self.curve(P, x, (6 / 7 * x) ** 2, BAD, 8)), FadeIn(tex(r"\left(\tfrac{6}{7}\right)^2 \approx 0.73", size=60).move_to([4.4, -.2, 0])), rt=1.4)
        t.at("a different drone", FadeIn(T("a different drone", 4.4, -1.2, 40, BAD)))
        t.at("write down the voltage", FadeIn(T("note the voltage", 4.4, -2.2, 40, KEY)))

    def p_weigh_8(self, t):
        self.show([], rt=.1)
        t.at("Your simulation says", FadeIn(self.bar(-4.6, -1.7, 3.0, SENSE, None, None, 1.3)), FadeIn(T("simulation", -4.6, -2.2, 40, SENSE)))
        t.at("Your curve says", FadeIn(self.bar(-2.0, -1.7, 3.5, KEY, None, None, 1.3)), FadeIn(T("scale", -2.0, -2.2, 40, KEY)))
        t.at("less than ten percent", FadeIn(T("under 10 %: fine", 3.4, 1.5, 44, GOOD)))
        t.at("you repair the model", FadeIn(T("more: repair the model,", 3.4, .1, 40, BAD)), FadeIn(T("and fly them all again", 3.4, -.5, 40, BAD)))
        t.at("The old ones", FadeIn(T("the old drone never existed", 3.4, -1.7, 36, GREY_A)))

    def p_weigh_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Weigh the thrust", "clamp the frame, weigh the thrust", GOOD), ("the air going past", "the air goes past the scale", SENSE), ("Write down the voltage", "write down the voltage, too", KEY), ("fly the simulation again", "wrong model? fly it all again", BAD)], 0, 1.6, 1.15, 50)

    # ============================================================ 4 - how it knows where it is
    def p_place_1(self, t):
        m = self.whoop((-4.4, .5), .9)
        self.show([FadeIn(self.floor(-1.9)), FadeIn(m)], rt=.3)
        t.at("slid slowly to the side", self.go(m, lambda a: self.whoop((-4.4 + 2.2 * a, .5), .9)), rt=2.0)
        t.at("fifteen centimetres", FadeIn(self.whoop((3.2, .5), .9, eye=True)), FadeIn(self.both_((2.3, -1.2), (4.1, -1.2))), FadeIn(T("about 15 cm", 3.2, -2.5, 44, GOOD)))
        t.at("the second eye", FadeIn(T("the second eye: a camera", 0, 2.1, 46, SENSE)))

    def p_place_2(self, t):
        self.show([FadeIn(self.whoop((-3.6, 1.2), 1.0, eye=True)), FadeIn(self.dots_(-6.0, -1.0, -1.6, 1.5))], rt=.3)
        q = self.seen((3.2, .4), 0)
        t.at("how does the picture move", FadeIn(q), rt=.4)
        t.do(self.go(q, lambda a: self.seen((3.2, .4), -2.4 * a)), rt=3.0)
        t.at("optical flow", FadeIn(T("optical flow", 3.2, 2.2, 50, KEY)))
        t.at("the train", FadeIn(T("like the window of a train", 3.0, -1.5, 40)))

    def p_place_3(self, t):
        self.show([], rt=.1)
        t.at("turn this movement into a speed", FadeIn(T("picture", -4.2, 0, 50, SENSE)), FadeIn(self.arrow_((-2.7, 0), (-1.4, 0))), FadeIn(T("× ?", 0, 0, 64, KEY)), FadeIn(self.arrow_((1.4, 0), (2.7, 0))), FadeIn(T("speed", 4.2, 0, 50, GOOD)))

    def p_place_4(self, t):
        self.show([], rt=.1)
        t.at("only sees an angle", FadeIn(self.whoop((-3.8, 1.6), .9, eye=True)), FadeIn(self.floor(-1.6, -6.2, -1.2, GREY_B)), FadeIn(self.beam((-3.15, 1.4), 2.95, 17, SENSE, .4)))
        t.at("by the height", FadeIn(tex(r"\text{speed} = \text{flow} \times h", size=66).move_to([2.9, 1.2, 0])), FadeIn(self.both_((-1.7, -1.5), (-1.7, 1.4))), FadeIn(T("h", -1.3, 0, 46, KEY)))
        t.at("sit next to each other", FadeIn(T("two eyes on one board", 3.0, .0, 42, SENSE)))
        t.at("by ten percent, your", FadeIn(T("height 10 % wrong: speed, too", 0, -2.6, 44, BAD)))

    def p_place_5(self, t):
        self.show([], rt=.1)
        m = self.whoop((-3.2, .2), 1.2, 0, eye=True)
        t.at("stays exactly", FadeIn(m), FadeIn(self.floor(-2.0, -6, -.4, GREY_B)), rt=.3)
        t.at("leans slowly", self.go(m, lambda a: self.whoop((-3.2, .2), 1.2, 16 * smooth(a), eye=True)), rt=2.0)
        t.at("What does the camera", FadeIn(T("what does it see?", 3.2, .2, 48, KEY)))

    def p_place_6(self, t):
        q = self.seen((-3.4, .5), 0, 1.6)
        self.show([FadeIn(q)], rt=.3)
        t.at("moves through the picture", self.go(q, lambda a: self.seen((-3.4, .5), -2.4 * a, 1.6)), rt=2.4)
        t.at("ten centimetres per second", FadeIn(T("at 80 cm: flying 10 cm/s", 3.0, 1.6, 42, GOOD)))
        t.at("seven degrees per second", FadeIn(T("=", 3.0, .7, 60)), FadeIn(T("turning 7°/s", 3.0, -.2, 42, BAD)))
        t.at("cannot tell the two apart", FadeIn(T("the camera cannot tell them apart", 0, -2.2, 46, KEY)))

    def p_place_7(self, t):
        self.show([], rt=.1)
        t.at("you have a gyro", FadeIn(self.chip((-4.6, 1.4), "gyro", 2.4, 1.2, SENSE, 44, 4)))
        t.at("subtract the turning", FadeIn(tex(r"\text{movement} = \text{picture} - \text{turning}", size=56).scale_to_fit_width(7.6).move_to([1.8, 1.4, 0])))
        t.at("the right sign", FadeIn(T("right sign, same moment", 0, -.2, 46, KEY)))
        t.at("Turn the drone without", FadeIn(self.whoop((-4.2, -1.8), .9, 14, props=False, eye=True)), FadeIn(T("turn it by hand: speed 0", 1.8, -1.8, 46, GOOD)))

    def p_place_8(self, t):
        self.show([], rt=.1)
        sun = VGroup(Circle(.45, stroke_width=0, fill_color=KEY, fill_opacity=1), *[Line(.62 * np.array([np.cos(a), np.sin(a), 0]), .9 * np.array([np.cos(a), np.sin(a), 0]), color=KEY, stroke_width=8) for a in np.arange(0, TAU, TAU / 8)]).move_to([-4.6, 1.4, 0])
        t.at("It needs light", FadeIn(ok(sun)), FadeIn(T("a normal, bright room", -.4, 1.4, 44, KEY)))
        t.at("a floor with something", FadeIn(self.dots_(-6.0, -3.2, -1.0, 1.7)), FadeIn(self.tick((-4.6, -2.4), 1.0)))
        t.at("our white sheet", FadeIn(ok(Rectangle(width=2.8, height=1.7, stroke_width=0, fill_color=SHEET, fill_opacity=1).move_to([3.4, -1.0, 0]))))
        t.at("The first eye loves it", FadeIn(T("eye 1: good", .4, -.6, 40, GOOD)))
        t.at("looking into fog", FadeIn(T("eye 2: fog", .4, -1.4, 40, BAD)), FadeIn(self.cross_((3.4, -2.4), 1.0)))

    def p_place_9(self, t):
        self.show([], rt=.1)
        t.at("a pattern", FadeIn(self.block("eye 1: white", (-3.3, .5), WHITE, 4.8, 1.3, 48)), FadeIn(self.block("eye 2: a pattern", (3.3, .5), SENSE, 4.8, 1.3, 46)))

    def p_place_10(self, t):
        self.show([], rt=.1)
        t.at("the white sheet", FadeIn(ok(Rectangle(width=6.0, height=3.4, stroke_width=0, fill_color=SHEET, fill_opacity=1).move_to([-3.0, .3, 0]))), FadeIn(T("a white sheet", 3.6, 1.6, 44)))
        r = np.random.default_rng(1)
        t.at("some dark tape", *[FadeIn(ok(Line([x, y, 0], [x + 1.3 * np.cos(q), y + 1.3 * np.sin(q), 0], color="#2c3440", stroke_width=18))) for x, y, q in zip(r.uniform(-5.3, -1.9, 9), r.uniform(-.2, .7, 9), r.uniform(-.8, .8, 9))], FadeIn(T("and dark tape", 3.6, .8, 44)))
        t.at("test it by hand", FadeIn(T("test it by hand", 3.6, -.5, 44, KEY)))
        t.at("have to be happy", FadeIn(T("both eyes have to be happy", 0, -2.4, 46, GOOD)))

    def p_place_11(self, t):
        self.show([FadeIn(T("it measures a speed, not a place", 0, 2.2, 46, KEY))], rt=.3)
        g, P = self.chart((-6.0, -2.2), 7.4, 3.3, (0, 30), (0, 34), "s", "drift, cm")
        t.at("one centimetre per second", FadeIn(g), FadeIn(T("wrong by 1 cm/s", 4.0, .8, 42, BAD)))
        t.at("thirty centimetres away", Create(ok(Line(P(0, 0), P(30, 30), color=BAD, stroke_width=9))), FadeIn(T("30 s: 30 cm", 4.0, 0, 46, BAD)), rt=1.8)
        t.at("Its own diary", Create(ok(Line(P(0, .6), P(30, .6), color=SENSE, stroke_width=8))), FadeIn(T("diary: “0 cm”", 4.0, -1.4, 42, SENSE)))

    def p_place_12(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The flow of the picture", "(flow − turning) × height = speed", SENSE), ("only added up", "the place is added up: it drifts", BAD), ("a mark on the floor", "a mark on the floor, and a phone", GOOD)], 0, 1.3, 1.4, 50)

    # ============================================================ 5 - who's allowed to switch off?
    def p_rules_1(self, t):
        self.show([], rt=.1)
        t.at("you decided everything", FadeIn(self.person((-3.8, .7), 1.1)), FadeIn(T("before: you", -3.8, -1.1, 44, GREY_A)))
        t.at("Now the drone decides", FadeIn(self.whoop((3.6, .7), 1.2)), FadeIn(T("now: the drone", 3.6, -1.1, 44, KEY)))
        t.at("When may it start", FadeIn(T("start? give up? how?", 0, -2.4, 50, BAD)))

    def p_rules_2(self, t):
        self.show([FadeIn(self.floor(-2.0, -6.2, -1.0)), FadeIn(self.whoop((-3.6, -1.5), 1.1, spin=False))], rt=.3)
        for i, (w, s) in enumerate((("stands on the floor", "on the floor"), ("when it's level", "level"), ("its filter is healthy", "healthy filter"))):
            t.at(w, FadeIn(self.tick((1.0, 1.8 - 1.0 * i), .9)), FadeIn(T(s, 1.7, 1.8 - 1.0 * i, 46).align_to([1.7, 0, 0], LEFT)))
        t.at("it says no", FadeIn(self.tag("no!", (-3.6, .5), BAD, 54)))
        t.at("where up is", FadeIn(T("one missing: no start", 2.9, -1.6, 44, BAD)))

    def p_rules_3(self, t):
        self.show([], rt=.1)
        t.at("the range sensor fails", FadeIn(self.block("no height", (-4.2, .8), SENSE, 3.6, 1.2, 46)))
        t.at("the radio is gone", FadeIn(self.block("no radio", (0, .8), POWER, 3.6, 1.2, 46)))
        t.at("climbs too high", FadeIn(self.block("too high", (4.2, .8), KEY, 3.6, 1.2, 46)))
        t.at("turn off the motors", FadeIn(T("motors off?", 0, -1.2, 60, BAD)))

    def p_rules_4(self, t):
        a, b = self.whoop((-3.6, 1.1), 1.0), self.whoop((3.6, 1.1), 1.0)
        self.show([FadeIn(self.floor(-2.0)), FadeIn(a), FadeIn(b)], rt=.3)
        t.at("motors off means", self.go(a, lambda s: self.whoop((-3.6, 1.1 - 2.6 * s * s), 1.0, props=s < .05)), FadeIn(T("motors off: a fall", -3.6, -2.6, 42, BAD)), rt=.8)
        t.at("holds itself level", FadeIn(T("level", 3.6, 2.2, 42, GOOD)))
        t.at("a fixed thrust", FadeIn(self.arrow_((5.8, .9), (5.8, 2.0), GOOD, 11)), FadeIn(T("fixed", 5.8, .5, 34, GOOD)))
        t.at("sinks gently", self.go(b, lambda s: self.whoop((3.6, 1.1 - 2.6 * s), 1.0)), FadeIn(T("it sinks gently", 3.6, -2.6, 42, GOOD)), rt=3.0)

    def p_rules_5(self, t):
        self.show([], rt=.1)
        t.at("the lab with the hinge", FadeIn(self.hinge((-3.6, .7), 0, .9, False)), FadeIn(T("hinge, no radio: off", -3.6, -2.0, 42, BAD)))
        t.at("now, they mustn't", FadeIn(self.whoop((3.6, .5), 1.0)), FadeIn(T("air, no radio: on", 3.6, -2.0, 42, GOOD)))

    def p_rules_6(self, t):
        self.show([], rt=.1)
        t.at("couldn't fall", FadeIn(self.block("hinge: off is safe", (-3.3, 1.5), GOOD, 5.2, 1.2, 46)))
        t.at("off is a crash", FadeIn(self.block("air: off is a crash", (3.3, 1.5), BAD, 5.2, 1.2, 46)))
        t.at("depends on where you are", FadeIn(T("the safe answer depends", 0, -.4, 54, KEY)), FadeIn(T("on where you are", 0, -1.2, 54, KEY)))

    def p_rules_7(self, t):
        self.show([FadeIn(T("really off: two cases", 0, 2.2, 48, KEY))], rt=.3)
        t.at("flip the kill switch", FadeIn(self.remote((-3.6, -.1), .9, True)), FadeIn(T("1. the kill switch", -3.6, -1.6, 44)))
        m = self.whoop((3.6, .1), 1.1, 0)
        t.at("thirty five degrees", FadeIn(m), FadeIn(T("2. more than 35°", 3.6, -1.6, 44)), rt=.3)
        t.do(self.go(m, lambda a: self.whoop((3.6, .1), 1.1, 38 * a * a)), rt=1.2)
        t.at("lost control", FadeIn(T("control is lost", 3.6, -2.4, 42, BAD)))

    def p_rules_8(self, t):
        self.show([FadeIn(self.remote((-3.6, .2), 1.35))], rt=.3)
        t.at("the old mode", FadeIn(T("a quiet switch: the old mode", 3.1, 1.8, 36, GOOD)))
        t.at("give the thrust by hand", FadeIn(T("thrust: your thumb", 3.0, .8, 42)), FadeIn(T("level: the drone", 3.0, .1, 42)))
        t.at("your thumb has two switches", FadeIn(T("strange: old mode", 3.0, -1.0, 42, GOOD)), FadeIn(T("dangerous: kill", 3.0, -1.7, 42, BAD)))
        t.at("eyes closed", FadeIn(T("find both with your eyes closed", 0, -2.7, 42, KEY)))

    def p_rules_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("starts only on the floor", "start: on the floor, level, healthy", GOOD), ("Motors off only", "off: the switch, or too much tilt", BAD), ("it sinks gently", "all the rest: sink gently", KEY), ("each rule has been tested", "each rule is tested before it flies", SENSE)], 0, 1.6, 1.15, 50)

    # ============================================================ 6 - let go
    def p_fly_1(self, t):
        m = self.tether((-3.2, -1.7), -2.3, eye=True)
        self.show([FadeIn(self.wall(-2.4, -5.6, -.8)), FadeIn(m)], rt=.3)
        for i, (w, s) in enumerate((("The string is fixed", "string, floor, circle"), ("written down", "your forecast on paper"), ("thumb on the switch", "thumb on the switch"))):
            t.at(w, FadeIn(self.tick((-.3, 1.9 - .95 * i), .8)), FadeIn(T(s, .4, 1.9 - .95 * i, 42).align_to([.3, 0, 0], LEFT)))
        t.at("you tell it, go", FadeIn(T("go!", 3.2, -1.5, 84, GOOD)))

    def p_fly_2(self, t):
        self.show([FadeIn(self.dots_(-6.4, .4, -2.5, .5)), FadeIn(self.whoop((-3.0, -1.5), 1.3, eye=True))], rt=.3)
        t.at("The air swirls", *[FadeIn(ok(ArcBetweenPoints(np.array([-3.0 + 1.9 * s, -1.7, 0]), np.array([-3.0 + 2.9 * s, -.9, 0]), angle=1.9 * s, color=SENSE, stroke_width=8))) for s in (-1, 1)], FadeIn(T("swirling air", 3.6, 1.6, 44, SENSE)))
        t.at("The range sensor", FadeIn(T("height: too close", 3.6, .5, 44, BAD)))
        t.at("the camera sees", FadeIn(T("camera: almost nothing", 3.7, -.6, 38, BAD)))
        t.at("it knows the least", FadeIn(T("the first centimetres", -3.0, 1.6, 42, KEY)))

    def p_fly_3(self, t):
        self.show([], rt=.1)
        t.at("a controller for the position", FadeIn(self.block("position controller", (0, -.2), KEY, 6.2, 1.4, 52)))

    def p_fly_4(self, t):
        self.show([], rt=.1)
        t.at("numbers that aren't true", FadeIn(T("all its strength, on wrong numbers", 0, 2.1, 44, BAD)))
        g, P = self.chart((-6.0, -2.4), 7.6, 3.6, (0, 1), (0, 1.1), "time", "height")
        x = np.linspace(0, 1, 100)
        t.at("the helicopter on Mars", FadeIn(g), FadeIn(self.fake((5.2, -2.2), "a sketch")))
        t.at("a fixed push", Create(self.curve(P, x[:26], 1.6 * x[:26] ** 1.2, MARS_, 10)), FadeIn(T("first: a fixed push", 4.0, .9, 40, MARS_)))
        y0 = 1.6 * x[25] ** 1.2
        t.at("the rest came on", Create(self.curve(P, x[25:], y0 + (.95 - y0) * (1 - np.exp(-5 * (x[25:] - x[25]))), GOOD, 10)), FadeIn(T("then: the position", 4.0, .1, 40, GOOD)), rt=1.4)
        t.at("come on softly", FadeIn(T("softly, no kick", 4.0, -1.0, 42, KEY)))

    def p_fly_5(self, t):
        g, P = self.chart((-6.0, -2.1), 7.8, 4.2, (0, 40), (0, 105), "s", "height, cm")
        x = np.linspace(0, 40, 400)
        plan = 80 * np.array([smooth(np.clip(v / 4, 0, 1)) for v in x])
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        t.at("a soft curve", Create(self.curve(P, x, plan, KEY, 6)), FadeIn(T("the order", 4.4, 1.5, 42, KEY)), rt=1.4)
        real = np.where(x > .5, np.interp(x - .25, x, plan) + 1.6 * tremble(400, 5, 20) * np.clip(x / 5, 0, 1), 0)
        t.at("And then it stands", Create(self.curve(P, x, real, GOOD, 6), rate_func=linear), FadeIn(T("the drone", 4.4, .8, 42, GOOD)), rt=3.4)
        t.at("Thirty.", FadeIn(T("30 s", 4.4, -.5, 72)))
        t.at("not doing anything", FadeIn(T("your hands: still", 4.4, -1.7, 40, GREY_A)))

    def p_fly_6(self, t):
        self.show([FadeIn(T("one new thing per flight", 0, 2.2, 46, KEY))], rt=.3)
        t.at("you still land it yourself", FadeIn(self.block("it hovers, you land", (-3.4, .8), SENSE, 5.4, 1.2, 46)))
        t.at("five times in a row", *[FadeIn(self.tick((-5.2 + .9 * i, -.6), .8)) for i in range(5)])
        t.at("give away the landing", FadeIn(self.arrow_((-.5, .8), (.6, .8))), FadeIn(self.block("it lands, too", (3.4, .8), GOOD, 5.0, 1.2, 46)))
        t.at("practised it", FadeIn(T("practised in the last lab", 3.4, -.6, 42)))

    def p_fly_7(self, t):
        self.show([], rt=.1)
        t.at("five good ones out of ten", *[FadeIn((self.tick if i in (0, 3, 4, 7, 9) else self.cross_)((-4.5 + i, .0), .9)) for i in range(10)], FadeIn(T("5 out of 10?", 0, -1.4, 50, KEY)))

    def p_fly_8(self, t):
        self.show([FadeIn(ok(VGroup(*[(self.tick if i in (0, 3, 4, 7, 9) else self.cross_)((-4.5 + i, 2.0), .8) for i in range(10)])))], rt=.3)
        t.at("every second flight", FadeIn(T("every second flight goes wrong", 0, 1.1, 44, BAD)))
        t.at("In a row means", FadeIn(T("in a row: no picking", 0, .1, 46, GOOD)))
        t.at("aren't a proof", FadeIn(T("5 good flights are no proof", 0, -.9, 46, KEY)))
        t.at("The hundreds of flights", FadeIn(self.specks([(-4.9 + .2 * (i % 50), -2.1 - .2 * (i // 50), 0) for i in range(250)], SENSE, .055)), FadeIn(T("hundreds at the desk", 0, -1.65, 38, SENSE)))

    def p_fly_9(self, t):
        self.show([FadeIn(self.floor(-2.4))], rt=.3)
        m = self.whoop((-3.4, -1.9), 1.0, eye=True)
        t.at("Take off", FadeIn(m), rt=.2)
        t.do(self.go(m, self.rises(-3.4, -1.9, .8, eye=True)), FadeIn(T("take off, hover", 3.2, 1.9, 46, KEY)), rt=1.0)
        t.at("motors off", self.go(m, self.rises(-3.4, .8, -1.9, eye=True)), FadeIn(T("land, motors off", 3.2, 1.1, 46, KEY)), rt=1.2)
        t.at("Five times", *[FadeIn(self.tick((1.2 + i, .1), .9)) for i in range(5)])
        f = VGroup(Circle(.8, color=KEY, stroke_width=8, fill_color=DARK, fill_opacity=1), Dot([-.28, .22, 0], radius=.09, color=KEY), Dot([.28, .22, 0], radius=.09, color=KEY), Arc(.45, 200 * DEGREES, 140 * DEGREES, color=KEY, stroke_width=8)).move_to([3.2, -1.2, 0])
        t.at("and grin", FadeIn(ok(f)))

    def p_fly_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Get away from the floor", "leave the floor quickly", KEY), ("come on later", "the position control comes later", SENSE), ("only the hover", "first hover, then the landing, too", WHITE), ("your thumb stays", "5 in a row, thumb on the switch", GOOD)], 0, 1.6, 1.15, 50)

    # ============================================================ 7 - did your simulation tell the truth?
    def overlay(self, real=True, sim=True):
        """The flight from the drone and the one from the simulation, one over the other."""
        x = np.linspace(0, 12, 420)
        g, P = self.chart((-6.0, -2.1), 7.8, 4.2, (0, 12), (0, 110), "s", "height, cm")
        plan = 80 * np.array([smooth(np.clip(v / 3.5, 0, 1)) for v in x])
        lag = lambda tau: np.interp(x - tau, x, plan)  # noqa: E731
        a = lag(.25) + 3 * np.exp(-((x - 4.1) / .7) ** 2) + .8 * tremble(420, 3, 14) * np.clip(x / 4, 0, 1)
        b = np.where(x > .4, lag(.5) + 9 * np.exp(-((x - 4.6) / .8) ** 2) + 2.4 * tremble(420, 8, 12) * np.clip(x / 4, 0, 1), 0)
        return g, self.curve(P, x, a, SENSE, 7), self.curve(P, x, b, KEY, 6)

    def p_truth_1(self, t):
        self.show([], rt=.1)
        t.at("It flies", FadeIn(self.whoop((-3.8, 1.0), 1.1)), FadeIn(self.tick((-1.4, 1.1), 1.2)))
        t.at("makes you an engineer", FadeIn(T("what makes you an engineer", 0, -.6, 50, KEY)))
        t.at("at the desk", FadeIn(self.laptop((3.8, 1.1), .7)))
        t.at("once more in the simulation", FadeIn(T("the same flight, once more, simulated", 0, -1.9, 44, SENSE)))

    def p_truth_2(self, t):
        g, a, b = self.overlay()
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.4), "an example"))], rt=.3)
        t.at("the same controller", Create(a, rate_func=linear), FadeIn(T("simulation", 4.4, 1.4, 42, SENSE)), rt=1.8)
        t.at("the measured thrust", FadeIn(T("measured thrust", 4.4, .6, 36, GREY_A)))
        t.at("on top of each other", Create(b, rate_func=linear), FadeIn(T("flight", 4.4, -.3, 42, KEY)), rt=1.8)
        t.at("the whole drone", FadeIn(T("the whole drone", 4.4, -1.5, 42, GOOD)))

    COLS = (-3.9, 1.6, 4.7)

    def heads(self, y=1.9):
        return ok(VGroup(T("simulation", self.COLS[1], y, 38, SENSE), T("flight", self.COLS[2], y, 38, KEY), Line([-6.3, y - .4, 0], [6.3, y - .4, 0], color=GREY_B, stroke_width=5)))

    def p_truth_3(self, t):
        self.show([], rt=.1)
        t.at("a small table", FadeIn(self.heads()), FadeIn(self.fake((-5.0, 2.0), "an example")))
        for i, (w, s, a, b) in enumerate((("thrust did it need", "hover thrust", "50 %", "53 %"), ("did it tremble", "trembling", "1 cm", "2.4 cm"), ("shoot beyond", "overshoot", "3 cm", "9 cm"), ("to calm down", "calm after", "4.5 s", "6 s"))):
            y = .85 - .95 * i
            t.at(w, FadeIn(T(s, self.COLS[0], y, 44)), FadeIn(T(a, self.COLS[1], y, 44, SENSE)), FadeIn(T(b, self.COLS[2], y, 44, KEY)))

    def p_truth_4(self, t):
        self.show([], rt=.1)
        x = np.linspace(-6.0, -.6, 260)
        t.at("trembles much more", *[FadeIn(ok(VMobject(color=c, stroke_width=6).set_points_as_corners([[u, y + s * v, 0] for u, v in zip(x, tremble(260, n, 9))]))) for y, s, c, n in ((.8, .1, SENSE, 2), (-1.2, .3, KEY, 4))], FadeIn(T("simulation", 2.6, .8, 44, SENSE)), FadeIn(T("flight", 2.6, -1.2, 44, KEY)), FadeIn(self.fake((5.2, 2.4), "an example")))

    def p_truth_5(self, t):
        self.show([FadeIn(T("the suspects", 0, 2.2, 50, KEY))], rt=.3)
        for w, s, x, y, c in (("The drag of the air", "drag of the air", -3.3, .8, SENSE), ("The motors, which need", "slow motors", 3.3, .8, POWER), ("The spinning propellers", "spinning propellers", -3.3, -.9, GOOD), ("the floor, which throws", "the floor", 3.3, -.9, BAD)):
            t.at(w, FadeIn(self.block(s, (x, y), c, 5.4, 1.2, 46)), rt=.5)
        t.at("its own trace", FadeIn(T("each one leaves its own trace", 0, -2.4, 44)))

    def p_truth_6(self, t):
        self.show([], rt=.1)
        t.at("isn't an answer", FadeIn(T("a suspicion is not an answer", 0, 2.1, 46, BAD)))
        t.at("a measurement that supports", FadeIn(T("each line needs a measurement", 0, 1.2, 46, KEY)))
        t.at("fly a bit higher", FadeIn(self.block("the floor?", (-3.6, -.2), BAD, 4.6, 1.1, 46)), FadeIn(T("fly higher: is it better?", -3.4, -1.4, 40)))
        t.at("the shaking of the motors", FadeIn(self.block("the motors?", (3.6, -.2), POWER, 4.6, 1.1, 46)), FadeIn(T("diary: which frequency?", 3.4, -1.4, 40)))

    def p_truth_7(self, t):
        self.show([], rt=.1)
        t.at("one of the differences", FadeIn(T("difference: 6 cm", -3.2, -.2, 48, KEY)), FadeIn(T("reason: ?", 3.2, -.2, 48, BAD)))

    def p_truth_8(self, t):
        self.show([], rt=.1)
        t.at("I don't know yet", FadeIn(self.card(["I don't know yet.", "Next, I would measure ..."], (0, 1.0, 0), 8.0, 46, KEY)))
        t.at("not a weakness", FadeIn(T("no weakness", 0, -.9, 48, GOOD)))
        t.at("look for this sentence", FadeIn(T("readers look for this sentence", 0, -2.0, 46)))

    def p_truth_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Fly the same flight", "the same flight, line by line", WHITE), ("gets a reason", "each difference gets a reason", KEY), ("gets a measurement", "each reason gets a measurement", SENSE), ("you write down", "unknown? write that down", BAD)], 0, 1.6, 1.15, 50)

    # ============================================================ 8 - what stays
    def p_recap_1(self, t):
        self.show([], rt=.1)
        self.rows(t, [("moved into the chip", "in the chip, and fast enough", KEY), ("the drone dreamed", "a dream in which it may crash", SENSE), ("a kitchen scale", "a scale that tells the truth", GOOD)], 0, 1.3, 1.4, 52)

    def p_recap_2(self, t):
        self.show([], rt=.1)
        self.rows(t, [("a second eye", "a second eye", SENSE), ("rules for bad days", "rules for bad days", BAD), ("you let go", "you let go, step by step", GOOD), ("compared the flight", "flight and forecast, compared", KEY)], 0, 1.6, 1.15, 52)

    def p_recap_3(self, t):
        self.show([FadeIn(T("your turn: lab, Module 10", 0, 2.2, 50, KEY))], rt=.3)
        self.steps(t, [("four to six sessions", "4 to 6 sessions of 2 to 3 hours"), ("four pages at most", "a report of 4 pages at most"), ("a reason behind", "a reason behind each difference"), ("no prize for being fast", "no prize for being fast")], -5.0, 1.0, 1.05, 46)

    def p_recap_4(self, t):
        self.show([], rt=.1)
        bar = VGroup(*[RoundedRectangle(width=.55, height=.55, corner_radius=.08, color="#3b2314", stroke_width=4, fill_color="#6b3f22", fill_opacity=1).move_to([.58 * i, .58 * j, 0]) for i in range(4) for j in range(3)]).move_to([-4.6, 1.4, 0])
        t.at("half a bar of chocolate", FadeIn(ok(bar)), FadeIn(T("50 g", -4.6, .1, 40)))
        t.at("careful with a battery", FadeIn(self.cell((-.4, 1.4), .85, .9, GOOD)))
        t.at("listened to a sensor", FadeIn(self.chip((4.0, 1.4), "gyro", 2.4, 1.3, SENSE, 44, 4)), FadeIn(T("3 hours", 4.0, .1, 40)))
        t.at("unmasked a forger", FadeIn(self.eye_((.2, -.05), .55)))
        for w, m in (("on a hinge", self.hinge((-4.4, -1.6), 0, .62)), ("on a ball", self.ballstand((0, -1.75), 0, .62)), ("on a string", self.tether((4.4, -1.4), -2.95, 0, .62))):
            t.at(w, FadeIn(m), rt=.4)

    def p_recap_5(self, t):
        m = self.path_(0, 1.4)
        self.show([FadeIn(m)], rt=.3)
        t.at("that's the secret", self.lit(m, 5, 1.4), FadeIn(T("small, boring steps", -3.0, -.1, 48, KEY)), rt=1.0)
        q = self.ingenuity((0, -1.7), .7)
        t.at("a helicopter on Mars", FadeIn(self.floor(-2.6, color=MARS_)), FadeIn(q))
        t.at("they could let go", self.go(q, lambda a: self.ingenuity((3.4 * smooth(a), -1.7 + .4 * np.sin(PI * a)), .7)), FadeIn(T("let go, and wait", -3.6, -1.6, 44, GOOD)), rt=2.4)

    def p_recap_6(self, t):
        m = self.whoop((0, 1.5), 1.2, eye=True)
        self.show([FadeIn(self.wall(-2.4, -3.0, 3.0)), FadeIn(m)], rt=.3)
        t.at("a soft landing", self.go(m, self.rises(0, 1.5, -1.65, 1.2, eye=True)), rt=2.6)
        t.at("take off the propellers", self.go(m, lambda a: self.whoop((0, -1.65), 1.2, props=False, eye=True)), FadeIn(T("propellers off!", 4.6, -.4, 42, BAD)), rt=.4)
        t.at("Goodbye", FadeIn(T("goodbye, and thank you", 0, 1.4, 54, KEY)))
