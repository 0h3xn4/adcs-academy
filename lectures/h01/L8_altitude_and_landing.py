"""h01.L8 - The last metre: the pictures.

The words are in L8_the_last_metre.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). No code and no gains. The landings are small simulations of one direction, and they are
marked "simulated". Drawn propellers turn slowly, so that you can see them.
Sources: L8_the_last_metre.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *
from adcs_academy.lecture_landing import LandingPictures

G0 = 9.81
CLOTH, SHEET = "#3b4250", "#e9edf2"
FALL = np.sqrt(2 * 1.2 / (.05 * G0))                                                          # s, with 5 % too little thrust
assert 6.6 < 2 / 299792458 * 1e9 < 6.7 and 2.1 < FALL < 2.3 and 3.9 < np.sqrt(2 * G0 * .8) < 4.0
assert round(100 * (1 / np.cos(np.radians(10)) - 1), 1) == 1.5 and round(100 * (1 / np.cos(np.radians(20)) - 1)) == 6
assert 1.2 < np.sqrt(2) * .03 * 30 < 1.3 and 4.9 < .5 * .01 * G0 * 10 ** 2 < 5 and .4 < 100 * .3 ** 2 / 2 / G0 < .5


def descent(tf, gain=1., stop=.5, step=.02):
    """The law from 1.2 m to 5 cm and -0.1 m/s, asked again 50 times per second: (t, height, speed, thrust / weight)."""
    h, v, t, out, cmd = 1.2, 0., 0., [(0., 1.2, 0., np.nan)], G0
    while h > 0 and tf - t > 1e-6:
        go = tf - t
        if go > stop:
            c0, _ = np.linalg.solve([[go ** 2 / 2, go ** 3 / 6], [go, go ** 2 / 2]], [.05 - h - v * go, -.1 - v])
            cmd = c0 + G0
        acc = gain * cmd - G0
        h, v, t = h + v * step + acc * step ** 2 / 2, v + acc * step, t + step
        out.append((t, h, v, cmd / G0))
    out[0] = (0., 1.2, 0., out[1][3])
    return np.array(out).T


SLOW6, FAST2, WEAK = descent(6.), descent(2.), descent(6., .95)
assert 98 < 100 * SLOW6[3].min() < 98.6 and 100.9 < 100 * SLOW6[3].max() < 101.2 and round(-100 * SLOW6[2].min()) == 27
assert round(100 * FAST2[3][0]) == 83 and 2.8 < FAST2[2].min() / SLOW6[2].min() < 3.2 and WEAK[0][-1] < 3 and WEAK[2][-1] < -.5


def small_filter(T=8., hz=30., s=.03, bias=.02, seed=4):
    """A hand moves the drone up and down. (t, height, seen height, speed, speed from differences, speed from a filter of two numbers)."""
    rng, dt = np.random.default_rng(seed), 1 / hz
    t = np.arange(0, T, dt)
    w = TAU / 4
    h, v, a = .6 + .3 * np.sin(w * t), .3 * w * np.cos(w * t), -.3 * w * w * np.sin(w * t)
    z = h + s * rng.standard_normal(len(t))
    f = a + bias + .05 * rng.standard_normal(len(t))
    F, B = np.array([[1, dt], [0, 1]]), np.array([dt * dt / 2, dt])
    x, P, out = np.array([z[0], v[0]]), np.diag([s * s, .04]), []
    for k in range(len(t)):
        if k:
            x, P = F @ x + B * f[k - 1], F @ P @ F.T + np.outer(B, B) * .3 ** 2
        K = P[:, 0] / (P[0, 0] + s * s)
        x, P = x + K * (z[k] - x[0]), P - np.outer(K, P[0])
        out.append(x[1])
    return t, h, z, v, np.gradient(z, dt) * np.sqrt(2), np.array(out)


TF, HF, ZF, VF, DF, KF = small_filter()
assert np.std((KF - VF)[60:]) < .06 and .9 < np.std(np.diff(ZF - HF) * 30) < 1.6                   # m/s: the filter, and the difference


class Lecture(HardwarePictures, LandingPictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {"open.3": "why a simple helper?", "lean.6": "how do you check it?", "blend.2": "two heights, one speed", "blend.6": "do you know this story?", "eye.3": "how long does light need?", "eye.6": "a dark blanket",
             "desk.3": "is 5 % a lot?", "desk.6": "98 good, 2 bad", "stay.3": "turn it off?", "stay.7": "it waits on the floor", "path.3": "do you add the two?", "path.5": "how strong is the push?", "path.8": "2 % and 5 %",
             "touch.2": "a perfect landing", "touch.7": "why so careful?", "touch.5": "am I on the floor?", "open.6": "at the end you know"}

    # ------------------------------------------------------------------ helpers
    def arrow_(self, a, b, c=WHITE, sw=9):
        return ok(arrow2(pic(a), pic(b), c, sw=sw, tip=.3))

    def both_(self, a, b, c=KEY):
        return ok(DoubleArrow(pic(a), pic(b), buff=0, color=c, stroke_width=7, tip_length=.22))

    def eyed(self, at, y0, k=1.0, deg=0.0, cone=False, color=BAD, spin=True, floor=True):
        """The drone over a floor at y0. A ray, or a cone, goes from its eye along the body to the floor."""
        q = np.radians(deg)
        o = pic(at) + k * np.array([.72 * np.cos(q) - .2 * np.sin(q), -.72 * np.sin(q) - .2 * np.cos(q), 0])

        def hit(d):
            return np.array([o[0] - (o[1] - y0) * np.tan(q + d), y0, 0])
        c = np.radians(12.5)
        g = VGroup(Polygon(o, hit(c), hit(-c), stroke_width=0, fill_color=color, fill_opacity=.4) if cone else Line(o, hit(0), color=color, stroke_width=8), self.whoop(at, k, deg, spin, eye=True))
        return ok(g)

    def sheet(self, y, x0, x1, bright=True):
        return ok(Line([x0, y, 0], [x1, y, 0], color=SHEET if bright else CLOTH, stroke_width=26))

    def flight(self, runs, T, w=8.0, h=4.2, o=(-6.0, -2.1), names=("s", "height, m")):
        """A chart of height over time with the lines in runs: ((run, colour), ...). Returns the axes, P and the lines."""
        g, P = self.chart(o, w, h, (0, T), (0, 1.35), *names)
        return g, P, [self.curve(P, r[0], np.maximum(r[1], 0), c, 8) for r, c in runs]

    def fly(self, m, x, y0, k, scale, run, eye=True):
        """The drone m follows the heights of a run over the floor y0."""
        T = run[0][-1]
        return self.go(m, lambda a: self.whoop((x, y0 + .5 * k + scale * max(0, np.interp(a * T, run[0], run[1]))), k, eye=eye))

    # ============================================================ 0 - three feet per second
    def p_open_1(self, t):
        m = self.lm((-5.2, 2.0), 25, .9, .7)
        self.show([FadeIn(self.land_(-2.5)), FadeIn(m)], rt=.3)
        t.at("a lander comes down", self.go(m, lambda a: self.lm((-5.2 + 5.2 * a, 2.0 - 2.2 * a * (2 - a)), 25 * (1 - a), .9, .7)), rt=4.0)
        t.at("followed a clever law", FadeIn(self.block("a clever law", (4.1, 1.7), KEY, 4.0, 1.0, 44)))
        t.at("ten seconds before", FadeIn(T("10 s before the end", 4.1, .6, 38)))
        t.at("it throws the clever law away", FadeIn(self.cross_((4.1, 1.7), 2.4)))

    def p_open_2(self, t):
        m = self.lm((-3.0, 1.6), 0, .9, .6)
        self.show([FadeIn(self.land_(-2.5)), FadeIn(m)], rt=.3)
        t.at("Go straight down", FadeIn(self.arrow_((-1.4, 1.6), (-1.4, -.6), GOOD, 12)), FadeIn(T("straight down", 3.0, 1.6, 48, GOOD)))
        t.at("not quite one metre", FadeIn(T("3 feet per second", 3.0, .5, 48, KEY)), FadeIn(T("about 0.9 m/s", 3.0, -.3, 48, KEY)))
        t.at("Just down", self.go(m, lambda a: self.lm((-3.0, 1.6 - 3.2 * a), 0, .9, .6)), rt=3.0)

    def p_open_3(self, t):
        self.show([], rt=.1)
        t.at("a stupid helper", FadeIn(self.block("clever law", (-3.3, -.2), KEY, 4.4, 1.3, 50)), FadeIn(self.block("simple helper", (3.3, -.2), GOOD, 4.4, 1.3, 50)), FadeIn(self.arrow_((-1.0, -.2), (1.0, -.2))))

    def p_open_4(self, t):
        self.show([FadeIn(T("lab 6 of the drone, Module 9", 0, 2.3, 46, KEY)), FadeIn(self.floor(-2.4))], rt=.3)
        m = self.whoop((-3.6, .6), 1.0, eye=True)
        t.at("will stand in the air", FadeIn(m), FadeIn(T("1. stand still", 2.8, 1.0, 44)), rt=.5)
        t.at("your own guidance law", self.go(m, lambda a: self.whoop((-3.6, .6 - 2.0 * smooth(a)), 1.0, eye=True)), FadeIn(T("2. your law brings it down", 2.8, 0, 44)), rt=2.0)
        t.at("a simple helper", self.go(m, lambda a: self.whoop((-3.6, -1.4 - .45 * a), 1.0, eye=True)), FadeIn(T("3. a helper puts it down", 2.8, -1.0, 44)), rt=1.5)

    def p_open_5(self, t):
        m = self.tether((-2.8, .4), -2.4, eye=True)
        self.show([FadeIn(self.floor(-2.4)), FadeIn(m)], rt=.3)
        t.at("keeps the drone level", FadeIn(T("level: the last lab", 3.0, 1.5, 44, SENSE)))
        t.at("the string makes sure", FadeIn(T("sideways: the string", 3.0, .5, 44, GOOD)))
        t.at("up and down", FadeIn(self.both_((-5.4, -1.6), (-5.4, 2.0))), FadeIn(T("today: up and down", 3.0, -.7, 48, KEY)))

    def p_open_6(self, t):
        self.show([], rt=.1)
        self.steps(t, [("measures its height", "how it measures its height"), ("how to hold a height", "how to hold a height"), ("on a calculated path", "how to fly down on a path"), ("the eye goes blind", "how to land when the eye is blind")], -5.0, 1.5, 1.15, 48)

    # ============================================================ 1 - an eye that looks down
    def p_eye_1(self, t):
        self.show([], rt=.1)
        t.at("a small board", FadeIn(ok(RoundedRectangle(width=5.0, height=2.6, corner_radius=.2, color=WHITE, stroke_width=4, fill_color=PCB, fill_opacity=1).move_to([-2.8, .5, 0]))), FadeIn(T("2 grams", 3.4, 1.7, 46, KEY)))
        t.at("a camera for movement", FadeIn(ok(VGroup(Circle(.7, color=WHITE, stroke_width=6, fill_color="#111", fill_opacity=1), Circle(.32, color=GREY_B, stroke_width=5)).move_to([-4.0, .5, 0]))), FadeIn(T("camera: next video", 3.4, .6, 42, GREY_A)))
        t.at("measures distance", FadeIn(ok(VGroup(RoundedRectangle(width=1.7, height=.8, corner_radius=.1, color=BAD, stroke_width=6, fill_color="#111", fill_opacity=1), Dot([-.45, 0, 0], radius=.14, color=BAD), Dot([.45, 0, 0], radius=.14, color=GREY_B)).move_to([-1.7, .5, 0]))), FadeIn(T("distance: today", 3.4, -.3, 44, BAD)))
        t.at("straight down", FadeIn(T("it looks straight down", 0, -2.0, 46)))

    def flash(self, a):
        """The light on its way: down in the first half of a, up in the second."""
        y = 1.5 - 3.6 * (2 * a if a < .5 else 2 - 2 * a)
        return ok(Dot([-3.0 + (.22 if a > .5 else -.22), y, 0], radius=.17, color=BAD))

    def p_eye_2(self, t):
        self.show([FadeIn(self.floor(-2.3, -6, 0, GREY_B)), FadeIn(self.chip((-3.0, 2.0), "eye", 2.2, .8, BAD, 40, 4))], rt=.3)
        d = self.flash(0)
        t.at("a flash of infrared", FadeIn(d), FadeIn(T("infrared light", 3.2, 1.7, 44, BAD)), rt=.4)
        t.at("The light hits the floor", self.go(d, self.flash), rt=2.6)
        t.at("time of flight", FadeIn(T("time of flight", 3.2, .6, 54, KEY)))
        t.at("an echo", FadeIn(T("an echo, with light", 3.2, -.6, 44)), self.go(d, lambda a: self.flash((2 * a) % 1)), rt=3.0)

    def p_eye_3(self, t):
        self.show([], rt=.1)
        t.at("so two metres", FadeIn(self.floor(-2.3, -5.5, -1.5, GREY_B)), FadeIn(self.arrow_((-3.9, 1.6), (-3.9, -2.1), BAD, 9)), FadeIn(self.arrow_((-3.1, -2.1), (-3.1, 1.6), BAD, 9)), FadeIn(T("1 m + 1 m", 2.6, 1.2, 50)))
        t.at("three hundred thousand kilometres", FadeIn(T("300 000 km in 1 second", 2.6, -.2, 46, KEY)))

    def p_eye_4(self, t):
        self.show([FadeIn(tex(r"\frac{2\ \mathrm{m}}{3 \times 10^{8}\ \mathrm{m/s}} = 6.7\ \mathrm{ns}", size=72).move_to([0, 1.5, 0]))], rt=.3)
        t.at("divided by a billion", FadeIn(T("7 billionths of a second", 0, .2, 46, KEY)))
        t.at("to one centimetre", FadeIn(T("for 1 cm: 100 times smaller", 0, -.8, 46, BAD)))
        r = np.random.default_rng(3)
        t.at("sends very many", FadeIn(self.specks([(x, -2.5 + .2 * np.clip(y, -2, 2), 0) for x, y in zip(r.uniform(-5, 5, 170), r.standard_normal(170))], BAD, .05)), FadeIn(T("many flashes, one answer", 0, -1.7, 40)))

    def p_eye_5(self, t):
        self.show([FadeIn(T("more light back: better", 0, 2.2, 46, KEY))], rt=.3)
        t.at("On a white surface", FadeIn(self.sheet(-2.2, -5.4, -1.2)), FadeIn(self.beam((-3.3, 1.3), 3.4, 12.5, BAD, .45)), FadeIn(T("white: 1.2 m", -3.3, -2.8, 42)))
        t.at("On a dark grey one", FadeIn(self.sheet(-2.2, 1.2, 5.4, False)), FadeIn(self.beam((3.3, -.2), 1.98, 12.5, BAD, .2)), FadeIn(T("dark grey: 0.7 m", 3.3, -2.8, 42, GREY_A)))
        t.at("a different floor", FadeIn(self.both_((-5.4, -2.1), (-5.4, 1.3))), FadeIn(self.both_((1.2, -2.1), (1.2, -.2))))

    def p_eye_6(self, t):
        self.show([], rt=.1)
        t.at("hover at eighty", FadeIn(ok(DashedLine([-5.5, .2, 0], [2.0, .2, 0], color=KEY, stroke_width=6))), FadeIn(T("hover: 80 cm", 4.2, .2, 42, KEY)))
        t.at("one metre twenty", FadeIn(ok(DashedLine([-5.5, 1.5, 0], [2.0, 1.5, 0], color=SENSE, stroke_width=6))), FadeIn(T("landing: 1.2 m", 4.2, 1.5, 42, SENSE)))
        t.at("dark blanket", FadeIn(self.sheet(-2.4, -5.5, 2.0, False)), FadeIn(T("dark blanket", 4.2, -2.4, 42, GREY_A)))

    def p_eye_7(self, t):
        y0, s = -2.3, 3.6
        self.show([FadeIn(self.sheet(y0, -6.2, -.4, False))], rt=.3)
        m = self.eyed((-3.6, -1.6), y0, .9, cone=True)
        t.at("The drone climbs", FadeIn(m), rt=.3)
        t.do(self.go(m, lambda a: self.eyed((-3.6, -1.6 + s * .5 * a), y0, .9, cone=True)), rt=1.6)
        t.at("doesn't see the floor", self.go(m, lambda a: self.eyed((-3.6, -1.6 + s * (.5 + .3 * a)), y0, .9, cone=True, color=GREY_D)), FadeIn(T("the light is gone", 3.0, 1.8, 44, BAD)), rt=1.2)
        t.at("soft, but bright", FadeIn(self.sheet(y0 + .2, -6.2, -.4)), FadeIn(self.beam((-2.95, 1.1), 3.2, 12.5, BAD, .45)), FadeIn(T("a white sheet on top", 3.0, .5, 44, GOOD)))
        t.at("you test it", FadeIn(T("test it by hand,", 3.0, -.8, 42, KEY)), FadeIn(T("at the full height", 3.0, -1.4, 42, KEY)))

    def p_eye_8(self, t):
        self.show([FadeIn(self.floor(-1.9)), FadeIn(ok(Rectangle(width=13, height=1.3, stroke_width=0, fill_color=BAD, fill_opacity=.25).move_to([0, -1.25, 0])))], rt=.3)
        t.at("Below about eight", FadeIn(T("below 8 cm: blind", 3.6, -1.25, 46, BAD)))
        t.at("remember this number", FadeIn(self.tag("8 cm", (3.6, 1.2), KEY, 72)))
        m = self.whoop((-3.0, 1.3), 1.0, eye=True)
        t.at("your drone will be blind", FadeIn(m), rt=.4)
        t.do(self.go(m, lambda a: self.whoop((-3.0, 1.3 - 2.6 * a), 1.0, eye=True)), rt=2.4)

    def p_eye_9(self, t):
        self.show([FadeIn(self.desk(-2.2, -6.2, -1.2)), FadeIn(ok(VGroup(*[Rectangle(width=.5, height=2.2, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to([x, -1.05, 0]) for x in (-5.0, -2.4)]))), FadeIn(self.whoop((-3.7, .5), .95, props=False, eye=True))], rt=.3)
        t.at("for one minute", FadeIn(T("1 minute, at rest", 3.2, 2.0, 44, KEY)))
        g, P = self.chart((.4, -1.5), 5.8, 2.8, (0, 60), (-1, 1))
        r = np.random.default_rng(6).standard_normal(150) * .3
        t.at("The numbers will dance", FadeIn(g), Create(self.curve(P, np.linspace(0, 60, 150), np.clip(r, -.95, .95), SENSE, 4)), FadeIn(self.fake((3.2, -2.0))), rt=2.0)
        t.at("the first result", FadeIn(T("how much it dances: write it down", .6, -2.8, 40, GOOD)))

    def p_eye_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("how long light needs", "it measures how long light needs", WHITE), ("likes bright floors", "it likes bright floors", KEY), ("very close to the ground", "it is blind close to the ground", BAD), ("check your own floor", "check your floor, at your height", GOOD)], 0, 1.6, 1.15, 50)

    # ============================================================ 2 - when the drone leans
    def p_lean_1(self, t):
        self.show([FadeIn(self.floor(-2.4, -6.4, 1.6, GREY_B))], rt=.3)
        m = self.eyed((-2.8, .5), -2.35, 1.1, 0)
        t.at("doesn't look down", FadeIn(m), rt=.5)
        t.at("where the belly points", self.go(m, lambda a: self.eyed((-2.8, .5), -2.35, 1.1, 22 * smooth(a))), FadeIn(T("it looks where", 4.2, 1.5, 42, BAD)), FadeIn(T("the belly points", 4.2, .9, 42, BAD)), rt=1.8)
        t.at("never quite level", self.go(m, lambda a: self.eyed((-2.8, .5), -2.35, 1.1, 22 * np.cos(1.5 * PI * a))), FadeIn(T("never quite level", 4.0, -.6, 42, KEY)), rt=2.4)

    def torch(self, deg):
        """A torch at one height that shines on the floor, leaned by deg."""
        q, o = np.radians(deg), np.array([1.6, 1.7, 0])
        e = o + 3.9 * np.array([-np.tan(q), -1, 0])
        b = VGroup(Rectangle(width=.5, height=1.0, stroke_width=0, fill_color=GREY_B, fill_opacity=1).move_to([0, .6, 0]), Polygon([-.25, .15, 0], [.25, .15, 0], [.38, -.1, 0], [-.38, -.1, 0], stroke_width=0, fill_color=KEY, fill_opacity=1)).rotate(-q, about_point=ORIGIN).shift(o)
        return ok(VGroup(Line(o, e, color=KEY, stroke_width=11), b))

    def p_lean_2(self, t):
        self.show([FadeIn(self.floor(-2.2, -6, 6, GREY_B))], rt=.3)
        m = self.torch(0)
        t.at("Take a torch", FadeIn(m))
        t.at("tilt your hand", self.go(m, lambda a: self.torch(30 * smooth(a))), rt=1.4)
        t.at("longer or shorter", FadeIn(T("longer or shorter?", 4.0, -.6, 40, KEY)))

    def p_lean_3(self, t):
        m = self.eyed((-2.2, .7), -2.35, 1.1, 0)
        self.show([FadeIn(self.floor(-2.4, -6.4, 1.6, GREY_B)), FadeIn(m)], rt=.3)
        t.at("goes down at an angle", self.go(m, lambda a: self.eyed((-2.2, .7), -2.35, 1.1, 25 * smooth(a))), FadeIn(T("longer", 4.0, 1.8, 50, BAD)), rt=1.4)
        t.at("I'm higher", FadeIn(T("“I am too high!”", 4.0, .8, 42, KEY)))
        t.at("it goes down", self.go(m, lambda a: self.eyed((-2.2, .7 - .8 * smooth(a)), -2.35, 1.1, 25)), rt=1.4)
        t.at("only leaned", FadeIn(T("no, it only leaned", 4.1, -.6, 42, BAD)))

    def p_lean_4(self, t):
        g = [self.eyed((x, 1.0), -1.45, .85, d) for x, d in ((-4.0, 10), (3.0, 20))]
        self.show([FadeIn(self.floor(-1.5, -6.4, 6.4, GREY_B)), FadeIn(T("height 1 m", 0, 2.3, 44))], rt=.3)
        t.at("With ten degrees", FadeIn(g[0]), FadeIn(T("10°: +1.5 cm", -4.0, -2.0, 44, GOOD)))
        t.at("with twenty degrees", FadeIn(g[1]), FadeIn(T("20°: +6 cm", 3.0, -2.0, 44, BAD)))
        t.at("allows you five", FadeIn(T("allowed on average: 5 cm", 0, -2.8, 40, KEY)))

    def p_lean_5(self, t):
        self.show([], rt=.1)
        t.at("Your own attitude filter", FadeIn(self.block("attitude filter", (-3.4, 1.8), SENSE, 4.6, 1.1, 44)), FadeIn(self.block("eye", (3.4, 1.8), BAD, 3.0, 1.1, 44)))
        t.at("you take the measured distance", FadeIn(tex(r"\text{height} = \text{distance}\cdot\cos(\text{roll})\cdot\cos(\text{pitch})", size=58).move_to([0, .3, 0])))
        t.at("one single element", FadeIn(ok(VGroup(*[Square(.55, color=GREY_B, stroke_width=4, fill_color=KEY if (i, j) == (2, 2) else DARK, fill_opacity=1).move_to([-3.4 + .62 * j, -1.3 - .62 * i, 0]) for i in range(3) for j in range(3)]))), FadeIn(T("one element of", 2.0, -1.5, 42, KEY)), FadeIn(T("the attitude matrix", 2.0, -2.1, 42, KEY)))

    def p_lean_6(self, t):
        self.show([], rt=.1)
        t.at("before you start", FadeIn(T("a test with a known answer", 0, -.2, 52, KEY)))

    def p_lean_7(self, t):
        self.show([FadeIn(self.floor(-2.4, -6.4, -.6, GREY_B))], rt=.3)
        m = self.eyed((-3.0, .4), -2.35, 1.0, 0, spin=False)
        t.at("over the floor", FadeIn(m), rt=.4)
        t.at("twenty degrees", self.go(m, lambda a: self.eyed((-3.0, .4), -2.35, 1.0, 20 * smooth(a), spin=False)), rt=1.4)
        g, P = self.chart((.9, -1.3), 5.2, 3.2, (0, 1), (.85, 1.14))
        x = np.linspace(0, 1, 100)
        y = 1 / np.cos(np.radians(20 * np.clip((x - .3) / .2, 0, 1)))
        t.at("The raw distance", FadeIn(g), Create(self.curve(P, x, y, BAD, 8)), FadeIn(T("raw", 5.6, 1.7, 42, BAD)), FadeIn(self.fake((2.6, 2.4), "a sketch")), rt=1.4)
        t.at("The corrected height", Create(self.curve(P, x, 0 * x + 1, GOOD, 8)), FadeIn(T("height", 5.4, -.1, 42, GOOD)), rt=1.2)
        t.at("something is wrong", FadeIn(T("it moves? check the angle", 3.3, -2.3, 38, KEY)))

    def p_lean_8(self, t):
        self.show([FadeIn(self.floor(-2.4, -6.4, 1.6, GREY_B))], rt=.3)
        a = self.eyed((-2.8, .6), -2.35, 1.1, 0)
        t.at("isn't a thin beam", FadeIn(a), FadeIn(T("not a thin beam", 4.2, 1.8, 42, GREY_A)))
        b = self.eyed((-2.8, .6), -2.35, 1.1, 0, cone=True)
        t.at("It's a cone", FadeOut(a), FadeIn(b), FadeIn(T("a cone: 25°", 4.2, .9, 50, BAD)))
        t.at("when the drone leans", self.go(b, lambda s: self.eyed((-2.8, .6), -2.35, 1.1, 12.5 * smooth(s), cone=True)), rt=1.4)
        o = pic((-2.8, .6)) + 1.1 * np.array([.72 * np.cos(np.radians(12.5)) - .2 * np.sin(np.radians(12.5)), -.72 * np.sin(np.radians(12.5)) - .2 * np.cos(np.radians(12.5)), 0])
        t.at("one edge of the cone", FadeIn(ok(Line(o, [o[0], -2.35, 0], color=KEY, stroke_width=9))), FadeIn(T("this edge still", 4.2, -.6, 38, KEY)), FadeIn(T("looks straight down", 4.2, -1.15, 38, KEY)))

    def p_lean_9(self, t):
        self.show([FadeIn(self.eyed((-3.6, .9), -1.75, .9, 12, cone=True)), FadeIn(self.floor(-1.8, -6.4, 0, GREY_B))], rt=.3)
        t.at("as much as the cosine", FadeIn(T("as much, or less?", 3.2, 1.8, 48, KEY)))
        t.at("Write down your guess", FadeIn(T("1. guess", 3.2, .6, 46)))
        t.at("then measure it", FadeIn(T("2. measure: 10°, 20°", 3.2, -.3, 46)))
        t.at("trust the measurement", FadeIn(T("the measurement wins, not the rule", 0, -2.6, 44, GOOD)))

    def p_lean_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("fixed to the body", "the eye measures along the body", WHITE), ("into a height", "the attitude makes a height of it", SENSE), ("with a tilt", "test it: the real eye sees a cone", KEY)], 0, 1.3, 1.4, 50)

    # ============================================================ 3 - two liars, one truth
    def p_blend_1(self, t):
        self.show([], rt=.1)
        t.at("you have a height", FadeIn(self.block("height", (-3.3, 1.2), GOOD, 4.4, 1.3, 52)), FadeIn(self.tick((-3.3, 0), 1.2)))
        t.at("how fast you're going down", FadeIn(self.block("speed", (3.3, 1.2), KEY, 4.4, 1.3, 52)), FadeIn(T("?", 3.3, 0, 70, KEY)))
        t.at("no sensor", FadeIn(T("no sensor measures the speed", 0, -1.7, 48, BAD)))

    def p_blend_2(self, t):
        self.show([], rt=.1)
        t.at("Take the height now", FadeIn(tex(r"\text{speed} = \frac{\text{height now} - \text{height before}}{\text{time}}", size=68).move_to([0, .6, 0])))
        t.at("What's wrong", FadeIn(T("what is wrong with that?", 0, -1.6, 46, KEY)))

    def p_blend_3(self, t):
        g, P = self.chart((-6.0, -2.4), 7.8, 4.6, (0, 4), (-3.4, 3.4), None, "speed, m/s")
        n = TF < 4
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        t.at("by three centimetres", FadeIn(T("each height: 3 cm", 4.3, 1.5, 40)))
        t.at("thirty times per second", FadeIn(T("30 per second", 4.3, .8, 40)))
        raw = np.diff(ZF[n]) * 30
        t.at("a very short time", Create(self.curve(P, TF[n][1:], np.clip(raw, -3.3, 3.3), BAD, 5)), rt=2.0)
        t.at("more than one metre per second", FadeIn(T("error: over 1 m/s", 4.3, -.4, 40, BAD)))
        t.at("less than a third", FadeIn(ok(VGroup(*[DashedLine(P(0, v), P(4, v), color=GOOD, stroke_width=7) for v in (-.3, .3)]))), FadeIn(T("your limit: 0.3", 4.3, -1.6, 40, GOOD)))

    def p_blend_4(self, t):
        self.show([], rt=.1)
        t.at("The accelerometer", FadeIn(self.chip((-4.0, 1.0), "accelerometer", 3.8, 1.5, SENSE, 40)), rt=.6)
        t.at("without any delay", FadeIn(T("feels each push, at once", 2.6, 1.0, 44)))
        g, P = self.chart((-3.4, -2.5), 7.0, 2.4, (0, 4), (-.7, .7))
        n = TF < 4
        t.at("you get a speed", FadeIn(g), Create(self.curve(P, TF[n], VF[n], SENSE, 8)), FadeIn(self.fake((5.3, -1.0))), FadeIn(T("smooth", 5.2, -2.0, 44, SENSE)), rt=2.0)

    def p_blend_5(self, t):
        g, P = self.chart((-6.0, -2.1), 7.6, 4.2, (0, 10), (0, 5.4), "s", "height, m")
        self.show([FadeIn(g)], rt=.3)
        t.at("one percent of gravity", FadeIn(T("error: 1 % of g", 4.2, 1.8, 44, KEY)))
        x = np.linspace(0, 10, 90)
        t.at("You add it up twice", Create(self.curve(P, x, .5 * .01 * G0 * x * x, BAD, 9)), rt=2.4)
        t.at("five metres", FadeIn(T("10 s: 5 m", 4.2, .8, 54, BAD)))
        t.at("under the roof", FadeIn(self.whoop((-2.2, 1.6), .6)), rt=.5)
        t.at("lying on the floor", FadeIn(self.whoop((3.9, -1.7), .7, props=False)), FadeIn(self.floor(-2.15, 2.4, 6.2, GREY_B)))

    def p_blend_6(self, t):
        self.show([], rt=.1)
        t.at("but it's nervous", FadeIn(self.block("eye: right, but nervous", (-3.3, .2), BAD, 5.6, 1.3, 42)))
        t.at("The other one is calm", FadeIn(self.block("push: calm, but drifts", (3.3, .2), SENSE, 5.6, 1.3, 42)))

    def p_blend_7(self, t):
        self.show([FadeIn(T("the same story, a third time", 0, 2.3, 44, GREY_A))], rt=.3)
        t.at("The fast sensor", FadeIn(self.block("accelerometer: carries", (-3.5, 1.1), SENSE, 5.2, 1.1, 42)))
        t.at("the slow one corrects", FadeIn(self.block("eye: corrects", (-3.5, -.7), BAD, 5.2, 1.1, 42)))
        t.at("your Kalman filter", FadeIn(self.block("Kalman filter", (3.6, .2), KEY, 4.4, 1.4, 48)), FadeIn(self.arrow_((-.8, 1.0), (1.3, .5))), FadeIn(self.arrow_((-.8, -.6), (1.3, -.1))))
        t.at("The height, and the speed", FadeIn(T("only two numbers: height and speed", 0, -2.3, 46, GOOD)))

    def p_blend_8(self, t):
        x = np.linspace(-5.6, -.6, 130)
        self.show([FadeIn(ok(VMobject(color=SENSE, stroke_width=4).set_points_as_corners([[a, .8 + b, 0] for a, b in zip(x, .35 * np.random.default_rng(6).standard_normal(130).clip(-2.4, 2.4))]))), FadeIn(T("one quiet minute", -3.1, -.7, 42, SENSE))], rt=.3)
        t.at("How much does the eye", FadeIn(self.arrow_((-.3, .8), (1.3, .8))), FadeIn(self.block("filter", (3.4, .8), KEY, 3.4, 1.3, 50)))
        t.at("don't have to guess", FadeIn(T("measured, not guessed", 0, -2.0, 50, GOOD)))

    def p_blend_9(self, t):
        m = self.whoop((-3.0, 0), 1.0, props=False, eye=True)
        self.show([FadeIn(m), FadeIn(self.floor(-2.4, -6, 0, GREY_B))], rt=.3)
        t.at("move it up and down", self.go(m, lambda a: self.whoop((-3.0, 1.2 * np.sin(2 * TAU * a)), 1.0, props=False, eye=True)), FadeIn(T("1 minute, by hand", 3.2, 1.4, 44)), rt=3.0)
        t.at("What must it not do", FadeIn(T("the filter must not ...?", 3.2, 0, 44, KEY)))

    def p_blend_10(self, t):
        g, P = self.chart((-6.0, -2.4), 7.8, 4.6, (0, 6), (-1.9, 1.9), None, "speed, m/s")
        n = TF < 6
        soft = np.convolve(np.diff(ZF, append=ZF[-1]) * 30, [.25, .5, .25], "same")
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        t.at("that nervous line", Create(self.curve(P, TF[n], np.clip(soft[n], -1.85, 1.85), GREY_D, 4)), FadeIn(T("from the height", 4.3, 1.4, 38, GREY_A)), rt=1.8)
        t.at("Your smooth line", Create(self.curve(P, TF[n], KF[n], GOOD, 9)), FadeIn(T("filter: in the middle", 4.3, .5, 36, GOOD)), rt=2.0)
        t.at("runs behind", Create(self.curve(P, TF[n], np.interp(TF[n] - .7, TF, VF, left=VF[0]), BAD, 7)), FadeIn(T("too late: asleep", 4.3, -.4, 38, BAD)), rt=1.6)
        t.at("lands hard", FadeIn(T("a hard landing", 4.3, -1.6, 40, BAD)))

    def p_blend_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The eye knows", "eye: right, but nervous", BAD), ("The accelerometer is calm", "accelerometer: calm, but drifts", SENSE), ("one good height", "filter: a good height, a good speed", GOOD), ("must not be late", "and never late", KEY)], 0, 1.6, 1.15, 50)

    # ============================================================ 4 - a hundred landings at the desk
    def p_desk_1(self, t):
        self.show([], rt=.1)
        t.at("a very small world", FadeIn(self.laptop((-2.9, .1), 1.25)), FadeIn(self.whoop((-2.9, .2), .55)))
        t.at("Thrust pushes up", FadeIn(self.arrow_((-2.9, .65), (-2.9, 1.65), GOOD, 12)), FadeIn(T("thrust", 2.9, 1.5, 46, GOOD)))
        t.at("gravity pulls down", FadeIn(self.arrow_((-2.9, -.15), (-2.9, -1.15), BAD, 12)), FadeIn(T("gravity", 2.9, .5, 46, BAD)))
        t.at("the motor reacts", FadeIn(T("a slow motor", 2.9, -.5, 46, POWER)))

    def p_desk_2(self, t):
        self.show([FadeIn(T("not too friendly", 0, 2.2, 48, KEY))], rt=.3)
        t.at("The eye dances", FadeIn(self.block("the eye dances", (-3.3, .7), SENSE, 5.0, 1.3, 46)))
        t.at("five percent", FadeIn(self.block("thrust: 5 % wrong", (3.3, .7), BAD, 5.4, 1.3, 46)))
        t.at("the battery gets weaker", FadeIn(self.cell((1.2, -1.4), .7, .35, BAD)), FadeIn(T("or the model", 4.8, -1.4, 40, GREY_A)))

    def p_desk_3(self, t):
        self.show([], rt=.1)
        t.at("stand in the air", FadeIn(self.floor(-2.5)), FadeIn(self.whoop((-2.4, .2), 1.1)))
        t.at("too little", FadeIn(self.arrow_((-2.4, 1.0), (-2.4, 2.4), GOOD, 12)), FadeIn(T("95 % of the thrust", 3.0, .9, 46, BAD)))
        t.at("Nobody corrects", FadeIn(T("nobody corrects it", 3.0, -.2, 44)))

    def p_desk_4(self, t):
        x = np.linspace(0, FALL, 80)
        g, P = self.chart((-6.0, -2.1), 6.4, 4.2, (0, 3), (0, 1.35), "s", "height, m")
        m = self.whoop((3.4, 1.7), .8)
        self.show([FadeIn(g), FadeIn(self.fake((-1.0, 2.5))), FadeIn(m), FadeIn(self.floor(-2.35, 1.6, 5.4))], rt=.3)
        t.at("Slowly at first", Create(self.curve(P, x, 1.2 - .025 * G0 * x * x, BAD, 9), rate_func=linear), self.go(m, lambda a: self.whoop((3.4, 1.7 - 3.65 * a * a), .8)), rt=3.0)
        t.at("after a bit more than two seconds", FadeIn(T("2.2 s", -.2, -1.5, 48, BAD)))
        t.at("cannot hold a height", FadeIn(T("thrust alone holds no height", 3.1, 1.6, 38, KEY)))

    def hits(self, bad=2, seed=8):
        """A hundred touchdown speeds in cm/s: an example."""
        r = np.random.default_rng(seed)
        v = np.clip(r.normal(17, 4.5, 100), 6, 28.5)
        v[[31, 77]] = (33.5, 36.5) if bad else (20, 14)
        return v

    def landings(self, v, y=-1.8):
        """The speeds as a heap of dots over an axis from 0 to 40 cm/s."""
        P = lambda s: -5.6 + 8.4 * s / 40  # noqa: E731
        g, heap = VGroup(), {}
        for s in v:
            b = int(s // 1.5)
            heap[b] = heap.get(b, 0) + 1
            g.add(Dot([P(1.5 * b + .75), y + .1 + .235 * heap[b], 0], radius=.105, color=BAD if s > 30 else GOOD))
        a = ok(VGroup(Line([-5.6, y, 0], [2.8, y, 0], color=GREY_B, stroke_width=5), *[T(str(s), P(s), y - .38, 32, GREY_B) for s in (0, 10, 20, 30, 40)], T("cm/s at touchdown", -1.4, y - .85, 36, GREY_B)))
        return a, ok(g), ok(DashedLine([P(30), y, 0], [P(30), 2.3, 0], color=BAD, stroke_width=8))

    def p_desk_5(self, t):
        a, d, lim = self.landings(self.hits(0))
        self.show([FadeIn(a), FadeIn(self.fake((4.9, 2.4), "an example"))], rt=.3)
        t.at("a hundred times", LaggedStart(*[FadeIn(q) for q in d], lag_ratio=.03), FadeIn(T("100 landings", 4.7, 1.3, 42, KEY)), rt=3.0)
        t.at("All hundred", FadeIn(T("all 100, not 99", 4.7, .4, 40, GOOD)))
        t.at("less than thirty", FadeIn(lim), FadeIn(T("limit: 30 cm/s", 4.7, -.6, 40, BAD)))

    def p_desk_6(self, t):
        a, d, lim = self.landings(self.hits())
        self.show([], rt=.1)
        t.at("two are too fast", FadeIn(a), FadeIn(d), FadeIn(lim), FadeIn(self.fake((4.9, 2.4), "an example")), FadeIn(T("2 too fast", 4.7, .6, 46, BAD)))

    def p_desk_7(self, t):
        self.show([FadeIn(T("the two bad ones", 0, 2.2, 48, KEY))], rt=.3)
        t.at("You know their dice", *[FadeIn(self.die((x, .7), n)) for x, n in ((-4.6, 3), (-3.1, 5))], FadeIn(T("play them again", 1.8, .7, 48)))
        t.at("At the desk", FadeIn(T("at the desk: an evening", 0, -1.1, 46, GOOD)))
        t.at("In the air", FadeIn(T("in the air: a propeller, and no reason", 0, -2.2, 46, BAD)))

    def die(self, at, n):
        s = {3: ((-1, 1), (0, 0), (1, -1)), 5: ((-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1))}[n]
        return ok(VGroup(RoundedRectangle(width=1.1, height=1.1, corner_radius=.18, stroke_width=0, fill_color=WHITE, fill_opacity=1), *[Dot([.28 * x, .28 * y, 0], radius=.1, color=DARK) for x, y in s]).move_to(pic(at)))

    def p_desk_8(self, t):
        self.show([], rt=.1)
        t.at("The code that flies", FadeIn(self.laptop((-4.2, .2), .8)), FadeIn(self.whoop((4.2, .2), .95)))
        t.at("The same file", FadeIn(self.block("one file", (0, 1.7), KEY, 3.4, 1.0, 46)), FadeIn(self.arrow_((-1.8, 1.5), (-2.9, .9))), FadeIn(self.arrow_((1.8, 1.5), (2.9, .9))))
        t.at("tested its cousin", FadeIn(T("a similar file is only a cousin", 0, -2.1, 46, BAD)))

    def p_desk_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("one direction is enough", "one direction is enough", WHITE), ("unfriendly", "as unfriendly as the real world", BAD), ("a hundred times", "100 landings, all soft", GOOD), ("to the string", "then: to the string", KEY)], 0, 1.6, 1.15, 52)

    # ============================================================ 5 - stand still in the air
    def p_stay_1(self, t):
        self.show([], rt=.1)
        t.at("hangs on its string", FadeIn(self.tether((0, .9), -1.6, eye=True)), FadeIn(self.sheet(-1.7, -2.2, 2.2)))
        t.at("three metres of free space", FadeIn(self.both_((-6.0, -2.3), (0, -2.3))), FadeIn(self.both_((0, -2.3), (6.0, -2.3))), FadeIn(T("3 m", -3.0, -2.8, 42, KEY)), FadeIn(T("3 m", 3.0, -2.8, 42, KEY)))
        t.at("tested the kill switch", FadeIn(self.remote((-4.6, .8), .7, True)), FadeIn(self.tick((-4.6, -.6), 1.1)))
        t.at("three more things", FadeIn(T("3 more tests", 4.4, 1.0, 46)))

    def p_stay_2(self, t):
        y0 = -2.4
        self.show([FadeIn(self.floor(y0))], rt=.3)
        t.at("above one metre and fifty", FadeIn(ok(DashedLine([-6.2, 1.9, 0], [0, 1.9, 0], color=BAD, stroke_width=9))), FadeIn(T("ceiling: 1.5 m", -4.4, 2.4, 40, BAD)))
        m = self.whoop((-3.0, 1.2), .9, eye=True)
        t.at("comes down gently", FadeIn(m), rt=.3)
        t.do(self.go(m, lambda a: self.whoop((-3.0, 1.2 - 2.0 * a), .9, eye=True)), rt=2.0)
        t.at("a tenth of a second", FadeIn(self.whoop((3.6, .8), 1.1, props=False, eye=True)), FadeIn(T("eye silent for 0.1 s", 3.4, 2.2, 42, BAD)))
        t.at("covering the sensor", FadeIn(self.palm((4.5, .52), .55)), FadeIn(T("test: cover the eye", 3.4, -1.2, 42, GOOD)))

    def p_stay_3(self, t):
        self.show([], rt=.1)
        m = self.whoop((-3.0, 1.6), 1.0)
        t.at("comes down too fast", FadeIn(m), FadeIn(self.floor(-2.5)), rt=.3)
        t.do(self.go(m, lambda a: self.whoop((-3.0, 1.6 - 2.4 * a), 1.0)), rt=1.4)
        t.at("turn it off", FadeIn(self.remote((3.2, .6), 1.0, True)))

    def p_stay_4(self, t):
        self.show([FadeIn(self.floor(-2.3)), FadeIn(self.whoop((-4.0, .4), 1.0))], rt=.3)
        t.at("it needs more thrust", FadeIn(self.arrow_((-4.0, 1.1), (-4.0, 2.4), GOOD, 14)), FadeIn(T("more thrust", -1.6, 1.8, 46, GOOD)))
        t.at("somebody is in danger", FadeIn(T("off: for danger,", 3.8, 1.9, 40, BAD)), FadeIn(T("or lost control", 3.8, 1.3, 40, BAD)))
        m = self.whoop((3.6, .2), .9, props=False)
        t.at("From eighty centimetres", FadeIn(m), rt=.3)
        t.do(self.go(m, lambda a: self.whoop((3.6, .2 - 2.05 * a * a), .9, props=False)), FadeIn(T("80 cm: 4 m/s", .4, -.8, 48, BAD)), rt=.9)

    def p_stay_5(self, t):
        self.show([], rt=.1)
        t.at("your starting value", FadeIn(self.block("hover thrust", (-3.6, 1.7), POWER, 4.4, 1.1, 46)))
        t.at("there's a controller", FadeIn(T("+", -.6, 1.7, 60)), FadeIn(self.block("controller", (2.4, 1.7), KEY, 4.2, 1.1, 46)))
        t.at("at the height and at the speed", FadeIn(T("height", 1.2, .5, 42, GOOD)), FadeIn(T("speed", 3.7, .5, 42, SENSE)))
        t.at("A bit too low", FadeIn(T("too low: more thrust", 0, -.9, 46, GOOD)))
        t.at("on the way up", FadeIn(T("already rising: less", 0, -1.9, 46, SENSE)))

    def p_stay_6(self, t):
        g, P = self.chart((-6.0, -2.1), 7.8, 4.0, (0, 1), (.9, 1.25), "flight time", "command for hovering")
        x = np.linspace(0, 1, 100)
        y = 1 + .1 * x + .06 * x ** 4
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5), "a sketch"))], rt=.3)
        t.at("the battery gets empty", FadeIn(self.cell((4.2, 1.2), .8, .3, BAD)))
        t.at("the right starting value", FadeIn(ok(DashedLine(P(0, 1), P(1, 1), color=POWER, stroke_width=7))), Create(self.curve(P, x, y, BAD, 8)), FadeIn(T("start value", -4.4, -1.55, 38, POWER)), rt=1.8)
        t.at("follows it", FadeIn(self.area(P, x, np.ones(100), y, GOOD, .4)), FadeIn(T("integral part", 4.2, -.4, 44, GOOD)))

    def p_stay_7(self, t):
        self.show([], rt=.1)
        t.at("sits on the floor", FadeIn(self.floor(-2.4)), FadeIn(self.whoop((-2.8, -1.9), 1.0, spin=False)))
        t.at("eighty centimetres above", FadeIn(ok(DashedLine([-5.6, 1.4, 0], [0, 1.4, 0], color=KEY, stroke_width=7))), FadeIn(self.both_((-5.0, -2.2), (-5.0, 1.4))), FadeIn(T("target: 80 cm", 2.6, 1.4, 44, KEY)))
        t.at("the integral part", FadeIn(T("the integral part ...?", 3.2, -.6, 46, GOOD)))

    def tank(self, v):
        return ok(VGroup(Rectangle(width=1.3, height=3.8, color=WHITE, stroke_width=6).move_to([5.4, -.4, 0]), Rectangle(width=1.2, height=max(.02, 3.7 * v), stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([5.4, -2.25, 0], aligned_edge=DOWN)))

    def p_stay_8(self, t):
        q, m = self.tank(.05), self.whoop((-2.6, -1.9), 1.0)
        self.show([FadeIn(self.floor(-2.4, -6.5, 4.0)), FadeIn(ok(DashedLine([-5.6, .4, 0], [1.0, .4, 0], color=KEY, stroke_width=6))), FadeIn(m), FadeIn(q)], rt=.3)
        t.at("More and more", self.go(q, lambda a: self.tank(.05 + .9 * a)), rt=2.2)
        t.at("it shoots up", self.go(m, lambda a: self.whoop((-2.6, -1.9 + 3.7 * smooth(a)), 1.0)), rt=1.2)
        t.at("has to come out again", self.go(q, lambda a: self.tank(.95 - .8 * a)), self.go(m, lambda a: self.whoop((-2.6, 1.8 - 1.4 * smooth(a)), 1.0)), rt=2.2)
        t.at("It's called windup", FadeIn(T("windup", 2.4, 1.5, 56, BAD)))
        t.at("only let it add up", FadeIn(T("add up only", 2.4, -.5, 42, GOOD)), FadeIn(T("in the air", 2.4, -1.1, 42, GOOD)))

    def p_stay_9(self, t):
        x = np.linspace(0, 34, 340)
        r = np.random.default_rng(5)
        n = np.convolve(r.standard_normal(420), np.hanning(26) / np.hanning(26).sum(), "same")[:340]
        y = .8 + .2 * second_order(.75, 2.6, np.maximum(x - 26, 0)) + .055 * n
        assert np.abs(y[:255] - .8).mean() < .05 and np.abs(y[x > 29] - 1.0).max() < .06
        g, P = self.chart((-6.0, -2.1), 8.0, 4.2, (0, 34), (0, 1.35), "s", "height, m")
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        t.at("Eighty centimetres above", Create(self.curve(P, x[:260], y[:260], GOOD, 7)), FadeIn(ok(DashedLine(P(0, .8), P(26, .8), color=KEY, stroke_width=5))), rt=2.6)
        t.at("less than five", FadeIn(T("under 5 cm", 4.3, 1.3, 44, KEY)), FadeIn(T("on average", 4.3, .7, 40, KEY)))
        t.at("order one metre", Create(self.curve(P, x[259:], y[259:], GOOD, 7)), FadeIn(T("80 cm to 1 m:", 4.3, -.5, 40, SENSE)), FadeIn(T("under 3 s", 4.3, -1.1, 44, SENSE)), rt=1.6)

    def p_stay_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Hover thrust as a start", "start with the hover thrust", POWER), ("a controller on top", "a controller on top", KEY), ("not add up on the floor", "do not add up on the floor", BAD), ("more thrust, and never less", "too fast? more thrust, never less", GOOD)], 0, 1.6, 1.15, 50)

    # ============================================================ 6 - down on a calculated path
    def p_path_1(self, t):
        self.show([FadeIn(self.floor(-2.3))], rt=.3)
        t.at("at one metre and twenty", FadeIn(self.whoop((-3.3, 1.6), .9)), FadeIn(T("1.2 m", -5.8, 1.6, 40, SENSE)))
        t.at("five centimetres", FadeIn(ok(DashedLine([-5.4, -1.75, 0], [-1.2, -1.75, 0], color=KEY, stroke_width=7))), FadeIn(T("5 cm above the floor", 2.6, -1.5, 42, KEY)))
        t.at("ten centimetres per second", FadeIn(self.arrow_((-3.4, .9), (-3.4, -1.4), GOOD, 11)), FadeIn(T("still sinking: 10 cm/s", 2.6, -.4, 42, GOOD)))
        t.at("six seconds", FadeIn(self.clock((2.6, 1.4), .25, .8)), FadeIn(T("6 s", 4.4, 1.4, 54)))

    def p_path_2(self, t):
        g, P, (c,) = self.flight(((SLOW6, GOOD),), 6)
        k = 100
        s = SLOW6[:, k]
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5))), FadeIn(self.curve(P, SLOW6[0][:k + 1], SLOW6[1][:k + 1], GOOD, 8)), FadeIn(ok(Dot(P(s[0], s[1]), radius=.17, color=KEY)))], rt=.3)
        x = np.array([s[0], min(6., s[0] - s[1] / s[2])])
        t.at("if I did nothing", Create(ok(DashedVMobject(self.curve(P, x, s[1] + s[2] * (x - s[0]), BAD, 7), 14))), FadeIn(T("nothing more?", 4.4, 1.5, 40, BAD)), rt=1.2)
        t.at("How far away", FadeIn(ok(self.x_(P(6, .05), KEY, .2))), FadeIn(T("1. miss in height", 4.4, .5, 38, KEY)))
        t.at("how wrong would my speed", FadeIn(T("2. miss in speed", 4.4, -.2, 38, KEY)))
        t.at("fifty times per second", FadeIn(T("50 times", 4.4, -1.3, 42, GOOD)), Create(self.curve(P, SLOW6[0][k:], SLOW6[1][k:], GOOD, 8)), rt=1.4)

    def p_path_3(self, t):
        self.show([], rt=.1)
        t.at("gives you an acceleration", FadeIn(self.block("law: acceleration", (-3.3, .2), KEY, 5.2, 1.3, 46)))
        t.at("already has a thrust", FadeIn(self.block("hover: balances gravity", (3.3, .2), POWER, 5.6, 1.3, 42)))
        t.at("Do you add the two", FadeIn(T("+ ?", 0, -1.6, 70, BAD)))

    def p_path_4(self, t):
        self.show([], rt=.1)
        t.at("already knows about gravity", FadeIn(self.block("law, with gravity", (-3.4, 1.7), KEY, 5.0, 1.1, 44)), FadeIn(self.tick((.2, 1.7), 1.1)))
        t.at("add the gravity again", FadeIn(self.block("+ gravity again", (3.6, 1.7), BAD, 4.6, 1.1, 44)))
        m = self.whoop((0, -1.6), 1.0)
        t.at("twice as much", FadeIn(m), rt=.3)
        t.at("like a rocket", self.go(m, lambda a: self.whoop((0, -1.6 + 1.7 * a * a), 1.0)), rt=1.0)
        t.at("who pays for gravity", FadeIn(T("who pays for gravity?", -3.6, -1.4, 42, KEY)))
        t.at("Exactly one", FadeIn(T("exactly one", 4.0, -1.4, 46, GOOD)))

    def p_path_5(self, t):
        self.show([], rt=.1)
        t.at("Take a guess", FadeIn(T("hovering: 100 %", 0, .6, 50)), FadeIn(T("this landing: ? %", 0, -.7, 50, KEY)))

    def thrusts(self, run, T_, yr, c):
        g, P = self.chart((-6.0, -2.1), 8.0, 4.2, (0, T_), yr, None, "thrust, % of hovering")
        g.add(txt("s", 30, GREY_B).move_to([1.9, -2.42, 0]))
        return g, P, self.curve(P, run[0], 100 * run[3], c, 9)

    def p_path_6(self, t):
        g, P, c = self.thrusts(SLOW6, 6, (97, 102.4), GOOD)
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5))), FadeIn(ok(DashedLine(P(0, 100), P(6, 100), color=GREY_B, stroke_width=5))), FadeIn(T("hovering", 4.0, .23, 38, GREY_A))], rt=.3)
        t.at("less than two percent", Create(c, rate_func=linear), FadeIn(T("start: −1.6 %", -3.3, -1.45, 42, GOOD)), rt=2.6)
        t.at("one percent above", FadeIn(T("end: +1 %", .6, 1.7, 42, GOOD)))
        t.at("twenty seven centimetres", FadeIn(T("at most 27 cm/s", 4.4, -.9, 40, KEY)))
        t.at("a sleeping cat", FadeIn(T("the cat sleeps on", 4.4, -1.9, 38)))

    def p_path_7(self, t):
        g, P, c = self.thrusts(FAST2, 6, (78, 122), BAD)
        assert 78 < 100 * FAST2[3].min() and 100 * FAST2[3].max() < 122
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5))), FadeIn(self.curve(P, SLOW6[0], 100 * SLOW6[3], GOOD, 8)), FadeIn(T("6 s: gentle", 4.4, .2, 42, GOOD))], rt=.3)
        t.at("eighty three percent", Create(c, rate_func=linear), FadeIn(T("2 s: starts at 83 %", -2.0, -1.5, 40, BAD)), rt=1.8)
        t.at("three times as fast", FadeIn(T("sinks 3 times as fast", 4.0, -1.0, 38, BAD)))
        t.at("the time is your knob", FadeIn(self.knob((4.4, 1.25), .3, .65)), FadeIn(T("your knob: the time", -1.7, -2.8, 42, KEY)))

    def p_path_8(self, t):
        self.show([], rt=.1)
        t.at("take away two percent", FadeIn(self.bar(-2.6, -2.0, 1.2, GOOD, None, None, 1.6)), FadeIn(T("the law: −2 %", -2.6, -2.5, 42, GOOD)))
        t.at("wrong by five", FadeIn(self.bar(2.6, -2.0, 3.0, BAD, None, None, 1.6)), FadeIn(T("the motors: −5 %", 2.6, -2.5, 42, BAD)))

    def p_path_9(self, t):
        g, P, (a, b) = self.flight(((SLOW6, GOOD), (WEAK, BAD)), 6)
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5))), FadeIn(a), FadeIn(T("as planned: 6 s", 4.3, 1.4, 40, GOOD))], rt=.3)
        t.at("With five percent too little", Create(b, rate_func=linear), FadeIn(T("5 % too little:", 4.3, .4, 40, BAD)), rt=2.6)
        t.at("more than half a metre", FadeIn(T("2.6 s, over 0.5 m/s", 4.4, -.2, 36, BAD)))
        t.at("it's patient", FadeIn(T("much time left:", 4.3, -1.3, 38, KEY)), FadeIn(T("it corrects little", 4.3, -1.8, 38, KEY)))

    def p_path_10(self, t):
        self.show([], rt=.1)
        t.at("The law draws the path", FadeIn(self.block("law: the plan", (-3.6, 1.6), KEY, 4.8, 1.2, 48)))
        t.at("your controller for the height", FadeIn(self.block("controller: holds it", (3.4, 1.6), GOOD, 5.2, 1.2, 46)))
        g, P, (a,) = self.flight(((SLOW6, KEY),), 6, 9.0, 2.9, (-4.5, -2.6), (None, None))
        x = SLOW6[0]
        t.at("on this path", FadeIn(g), FadeIn(a), Create(self.curve(P, x, np.maximum(SLOW6[1] + .09 * np.sin(2.6 * x) * np.exp(-.35 * x), 0), GOOD, 5)), FadeIn(self.fake((5.5, -1.0), "a sketch")), rt=2.4)

    def p_path_11(self, t):
        g, P, (c,) = self.flight(((SLOW6, KEY),), 6)
        x = np.linspace(5.5, 6.3, 30)
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5))), FadeIn(self.curve(P, SLOW6[0][:276], SLOW6[1][:276], KEY, 8))], rt=.3)
        t.at("half a second is left", FadeIn(ok(DashedLine(P(5.5, 0), P(5.5, 1.3), color=BAD, stroke_width=7))), FadeIn(T("stop: 0.5 s to go", 4.5, 1.4, 38, BAD)))
        t.at("the time to go in the fraction", FadeIn(tex(r"\frac{\text{miss}}{\text{time to go}^2}", size=60).move_to([4.6, .1, 0])))
        t.at("a kick for the motors", FadeIn(T("tiny time, big kicks", 4.4, -1.1, 36, BAD)))
        t.at("Slowly down", FadeIn(ok(Line(P(5.5, .1), P(6.3, 0), color=GOOD, stroke_width=11))), FadeIn(T("the helper: slowly down", -1.3, -2.85, 40, GOOD)))

    def p_path_12(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The law draws", "the law draws the path", KEY), ("the controller holds", "the controller holds the drone on it", SENSE), ("Count gravity", "count gravity exactly once", BAD), ("half a second before", "0.5 s before the end: slowly down", GOOD)], 0, 1.6, 1.15, 50)

    # ============================================================ 7 - the blind centimetres
    def p_touch_1(self, t):
        y = -1.9
        m = self.whoop((-2.6, 1.0), 1.1, eye=True)
        self.show([FadeIn(self.floor(y)), FadeIn(ok(Rectangle(width=13, height=1.3, stroke_width=0, fill_color=BAD, fill_opacity=.25).move_to([0, y + .65, 0]))), FadeIn(m)], rt=.3)
        t.at("Eight centimetres", self.go(m, lambda a: self.whoop((-2.6, 1.0 - 2.1 * a), 1.1, eye=True)), rt=2.4)
        t.at("goes blind", FadeIn(self.eye_((3.4, 1.0), 1.1)), FadeIn(self.cross_((3.4, 1.0), 3.4)))
        t.at("asked you to remember", FadeIn(T("8 cm", 3.4, -1.2, 60, KEY)))

    def p_touch_2(self, t):
        self.show([], rt=.1)
        t.at("No measurement", FadeIn(self.tag("no measurement for 0.1 s: a fault", (0, 1.2), BAD, 46)))
        t.at("in the middle of", FadeIn(self.floor(-2.4)), FadeIn(self.whoop((0, -1.5), 1.1, eye=True)))

    def p_touch_3(self, t):
        self.show([FadeIn(self.floor(-2.0))], rt=.3)
        t.at("A blind eye at one metre", FadeIn(self.whoop((-3.4, .8), 1.0, eye=True)), FadeIn(T("at 1 m: a problem", -3.4, 2.1, 42, BAD)), FadeIn(self.alarm((-5.9, .8), .6)))
        t.at("just above the floor", FadeIn(self.whoop((3.4, -1.3), 1.0, eye=True)), FadeIn(T("in the landing: expected", 3.4, .2, 38, GOOD)))
        t.at("plan this before", FadeIn(T("plan it before the flight", 0, -2.65, 44, KEY)))

    def p_touch_4(self, t):
        self.show([FadeIn(T("the last centimetres", 0, 2.2, 46, GREY_A))], rt=.3)
        t.at("the accelerometer alone", FadeIn(self.block("filter: accelerometer alone", (-3.3, 1.0), SENSE, 6.0, 1.1, 42)), FadeIn(T("for a moment", 3.4, 1.0, 44)))
        m = self.whoop((0, -.8), 1.0, eye=True)
        t.at("doesn't even need", FadeIn(self.floor(-2.6)), FadeIn(m), FadeIn(T("no height needed", 4.3, -1.0, 38, GOOD)), rt=.4)
        t.at("It only goes down", self.go(m, lambda a: self.whoop((0, -.8 - 1.25 * a), 1.0, eye=True)), rt=2.2)

    def p_touch_5(self, t):
        self.show([], rt=.1)
        t.at("standing on the floor", FadeIn(self.floor(-2.0)), FadeIn(self.whoop((0, -1.45), 1.2)))
        t.at("what changes", FadeIn(T("what changes?", -3.6, .8, 46, KEY)))
        t.at("what it can feel", FadeIn(T("what can it feel?", 3.6, .8, 46, SENSE)))

    def p_touch_6(self, t):
        self.show([], rt=.1)
        t.at("doesn't sink any more", FadeIn(T("“sink!”, but it does not sink", 0, 2.1, 44, KEY)))
        t.at("The thrust is low", FadeIn(T("low thrust, no speed", -3.4, 1.1, 42)))
        t.at("the small bump", FadeIn(T("a small bump", 3.6, 1.1, 42, SENSE)))
        for i, (w, s, c) in enumerate((("ground contact", "contact", POWER), ("maybe landed", "maybe", KEY), ("only then", "landed", GOOD))):
            t.at(w, FadeIn(self.block(s, (-4.2 + 4.2 * i, -.6), c, 3.2, 1.2, 46)), *([FadeIn(self.arrow_((-6.7 + 4.2 * i, -.6), (-5.9 + 4.2 * i, -.6)))] if i else []))
        t.at("hold for a moment", FadeIn(T("each step has to hold for a moment", 0, -2.2, 44)))

    def p_touch_7(self, t):
        self.show([], rt=.1)
        t.at("the worst thing", FadeIn(self.alarm((0, -.4), 1.6)))

    def p_touch_8(self, t):
        m = self.whoop((-3.2, 1.2), 1.0)
        self.show([FadeIn(self.floor(-2.4)), FadeIn(m)], rt=.3)
        t.at("believes it has landed", FadeIn(T("“landed!”", -.6, 1.9, 46, BAD)))
        t.at("turns off the motors", self.go(m, lambda a: self.whoop((-3.2, 1.2 - 3.05 * a * a), 1.0, 14 * a * (1 - a), False)), rt=.9)
        t.at("the value for the hover thrust", FadeIn(self.block("wrong hover thrust", (3.6, .6), POWER, 5.2, 1.1, 44)))
        t.at("on the ground", FadeIn(T("“ground”, in the air", 3.6, -.8, 42, BAD)))

    def p_touch_9(self, t):
        m = self.whoop((-3.4, -1.9), 1.0)
        self.show([FadeIn(self.floor(-2.4, -6.5, 0)), FadeIn(m)], rt=.3)
        t.at("notices the floor too late", FadeIn(T("too late", -3.4, 1.8, 46, BAD)))
        t.at("it hops", self.go(m, lambda a: self.whoop((-3.4 + .8 * a, -1.9 + .9 * abs(np.sin(1.5 * PI * a)) * (1 - .3 * a)), 1.0, 10 * a)), rt=1.2)
        t.at("it tips over", self.go(m, lambda a: self.whoop((-2.6 + .3 * a, -1.9 + 1.15 * a), 1.0, 10 + 55 * a)), rt=.7)
        t.at("costs you a fall", FadeIn(T("too early: a fall", 3.4, 1.2, 44, BAD)))
        t.at("the other one a propeller", FadeIn(T("too late: a propeller", 3.4, .3, 44, BAD)))
        t.at("a good place in between", FadeIn(T("in between: your logs", 3.4, -1.0, 44, GOOD)))

    def p_touch_10(self, t):
        self.show([FadeIn(self.floor(-2.2))], rt=.3)
        t.at("thirty centimetres per second", FadeIn(T("limit: 30 cm/s", 3.2, 1.9, 48, KEY)))
        m = self.whoop((-3.0, -1.7), 1.1, spin=False)
        t.at("Lift your drone", FadeIn(m), rt=.3)
        t.at("half a centimetre", self.go(m, lambda a: self.whoop((-3.0, -1.7 + .35 * a), 1.1, spin=False)), FadeIn(T("lift it by half a cm", 3.2, .8, 44)), rt=.8)
        t.at("let it fall", self.go(m, lambda a: self.whoop((-3.0, -1.35 - .35 * a * a), 1.1, spin=False)), rt=.3)
        t.at("Five times in a row", *[FadeIn(self.tick((1.0 + 1.1 * i, -.4), .9)) for i in range(5)])
        t.at("within one second", FadeIn(T("motors off within 1 s", 3.2, -1.4, 42, GOOD)))

    def p_touch_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("are blind", "blind at the end: that is the plan", KEY), ("by several signs", "several signs, each for a moment", SENSE), ("Too early", "too early: a fall", BAD), ("too late", "too late: a hop", BAD)], 0, 1.6, 1.15, 50)

    # ============================================================ 8 - what stays
    def p_recap_1(self, t):
        self.show([], rt=.1)
        t.at("an eye that looks down", FadeIn(self.eyed((-3.8, .9), -2.1, .95, 8, cone=True)), FadeIn(self.sheet(-2.2, -6.0, -1.4)))
        t.at("There's the attitude", FadeIn(T("distance, attitude: height", 2.9, 1.3, 42, SENSE)))
        t.at("a small filter", FadeIn(T("two sensors: a calm speed", 2.9, -.1, 42, GOOD)))

    def p_recap_2(self, t):
        self.show([], rt=.1)
        self.rows(t, [("landed a hundred times", "100 landings at the desk", SENSE), ("stood in the air", "hovering on the string", GOOD), ("drew a path", "a path, and a controller on it", KEY), ("Gravity was counted once", "gravity: once", BAD)], 0, 1.6, 1.15, 52)

    def p_recap_3(self, t):
        m = self.lm((-3.2, 1.2), 0, 1.0, .6)
        self.show([FadeIn(self.land_(-2.5)), FadeIn(m)], rt=.3)
        t.at("let go of its clever law", FadeIn(self.block("clever law", (3.2, 1.5), KEY, 4.0, 1.1, 46)), FadeIn(self.cross_((3.2, 1.5), 2.2)))
        t.at("too little time left", self.go(m, lambda a: self.lm((-3.2, 1.2 - 2.7 * a), 0, 1.0, .6)), FadeIn(T("too little time", 3.2, .1, 44)), rt=3.0)
        t.at("something simple", FadeIn(T("simple, never nervous", 3.2, -1.0, 42, GOOD)))

    def p_recap_4(self, t):
        self.show([FadeIn(T("your turn: lab, Module 9", 0, 2.2, 50, KEY))], rt=.3)
        self.steps(t, [("three to four sessions", "3 to 4 sessions of 2 to 3 hours"), ("only one thing", "one change per flight"), ("next to the one", "compare desk and drone"), ("the model has missed", "what did the model miss?")], -5.0, 1.0, 1.05, 46)

    def p_recap_5(self, t):
        self.show([FadeIn(T("next: all by itself", 0, 2.1, 54, KEY)), FadeIn(self.floor(-2.4))], rt=.3)
        m = self.whoop((0, -1.9), 1.0, eye=True)
        t.at("It takes off", FadeIn(m), rt=.3)
        t.do(self.go(m, lambda a: self.whoop((0, -1.9 + 2.5 * smooth(a)), 1.0, eye=True)), rt=1.2)
        t.at("it lands", self.go(m, lambda a: self.whoop((0, .6 - 2.5 * smooth(a)), 1.0, eye=True)), rt=1.8)
        t.at("your finger on the switch", FadeIn(self.remote((4.4, .2), .8)))
