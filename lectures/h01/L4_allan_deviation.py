"""h01.L4 - Three quiet hours: the pictures.

The words are in L4_three_quiet_hours.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). The valley is the Allan deviation of a gyro that the computer plays (quiet_gyro), so it is
marked "simulated". The reason for the reading times (read.5) and the gain of the overlap (first.7) are questions of the
lab: the pictures ask them and do not answer them.
Sources: L4_three_quiet_hours.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

N, K = N_GYRO, K_GYRO
TAUS = np.unique(np.geomspace(10, GYRO_T * GYRO_HZ / 10, 25).astype(int)) / GYRO_HZ
RNG = np.random.default_rng(5)
quiet_gyro(RNG)                                                                    # the file of the lecture is the second one
FILE = quiet_gyro(RNG)
VAL = adev(FILE, TAUS)
LOW = TAUS[VAL.argmin()]
assert abs(VAL[0] - N) < 5e-5 and abs(np.interp(100, TAUS, VAL) - N / 10) < 3e-5                    # 0.0028, and ten times less at 100 s
assert 230 < LOW < 270 and round(VAL.min(), 4) == .0003 and .05 / VAL.min() > 100                # the bottom: about 4 minutes
assert round(N * 60, 2) == .17 and round(3 * 3600 * 1000 / 1e6) == 11 and 180 / 10 == 18
assert round(100 / np.sqrt(2 * 9)) == 24 and 100 / np.sqrt(2 * 2) == 50                          # error bars of 10 and of 3 windows
JUMP = N * np.sqrt(GYRO_HZ) * RNG.standard_normal(int(GYRO_T * GYRO_HZ)) / 4                       # a quiet gyro and one kick
JUMP[40000] += 10.
JVAL = adev(JUMP, TAUS[:-6])
assert abs(np.polyfit(np.log10(TAUS[:-6]), np.log10(JVAL), 1)[0] + .5) < .03                        # one kick looks like noise: slope -1/2
_x = np.linspace(0, 1, 400)
WALK = .9 * np.sin(2.6 * _x) + .5 * np.sin(6.3 * _x + 1) + 2.6 * _x                                   # the person
_r = np.random.default_rng(3)
DOG = np.convolve(_r.standard_normal((400 + 8)), np.ones(9) / 3, "valid")
DOG2 = np.convolve(_r.standard_normal((400 + 8)), np.ones(9) / 3, "valid")


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {"open.4": "they test it first", "open.3": "what do you do first?", "mix.3": "two unknowns", "mix.6": "the standard deviation?", "allan.5": "why divide by 2?", "allan.8": "one more gift",
             "valley.4": "why only ten times?", "valley.9": "a practical question", "read.4": "isn't that odd?", "first.2": "nobody knows the answer",
             "setup.4": "why wait?", "fool.4": "how do you protect yourself?", "sure.2": "count the windows"}

    # ------------------------------------------------------------------ helpers
    def arrow_(self, a, b, c=WHITE, sw=9):
        return ok(arrow2(pic(a), pic(b), c, sw=sw, tip=.3))

    def line_(self, P, slope, tau0, s0, t0, t1, c, sw=8, dashed=True):
        """A straight line of the given slope through (tau0, s0) in the log-log picture."""
        m = Line(P(t0, s0 * (t0 / tau0) ** slope), P(t1, s0 * (t1 / tau0) ** slope), color=c, stroke_width=sw)
        return ok(DashedVMobject(m, num_dashes=24) if dashed else m)

    def valley(self, vals=None, taus=None, color=KEY, **kw):
        g, P = self.allan_axes(**kw)
        return g, P, self.curve(P, TAUS if taus is None else taus, VAL if vals is None else vals, color, 8)

    def raw(self, o=(-6.0, -1.4), w=7.6, h=3.2, spike=False):
        """The plain line over the time (thinned out): a middle that wanders, and noise."""
        g, P = self.chart(o, w, h, (0, 3), (-1, 1), "hours")
        x = np.linspace(0, 3, 400)
        y = .1 * np.convolve(DOG, np.ones(1), "same")
        if spike:
            y = y.copy()
            y[150] = .95
        return g, P, self.curve(P, x, y, SENSE, 4)

    def balloon(self, at, k=1.0, deg=0.0):
        """A balloon; the box below it swings by deg."""
        box = VGroup(Line(ORIGIN, 1.5 * DOWN, color=GREY_B, stroke_width=4), Rectangle(width=.7, height=.55, color=WHITE, stroke_width=4, fill_color=FRAME_, fill_opacity=1).move_to([0, -1.75, 0]),
                     Line([.2, -1.55, 0], [.75, -1.2, 0], color=KEY, stroke_width=13)).rotate(np.radians(deg), about_point=ORIGIN)
        g = VGroup(box, Ellipse(width=2.2, height=2.4, stroke_width=4, color=WHITE, fill_color="#d8dde6", fill_opacity=1).move_to([0, 1.2, 0]))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def stars(self, n=26, seed=2, y0=-2.6):
        r = np.random.default_rng(seed)
        return ok(VGroup(*[Dot([a, b, 0], radius=c, color=GREY_B) for a, b, c in zip(r.uniform(-6.4, 6.4, n), r.uniform(y0, 2.7, n), r.uniform(.02, .05, n))]))

    # ============================================================ 0 - a balloon with a telescope
    def p_open_1(self, t):
        self.show([FadeIn(self.stars(y0=-1.2))], rt=.3)
        m = self.balloon((-3, -1.2), .9)
        t.at("sends balloons into", FadeIn(m), rt=.4)
        t.do(self.go(m, lambda a: self.balloon((-3, -1.2 + 1.2 * a), .9)), rt=2.2)
        t.at("a cheap way", FadeIn(T("much cheaper than a satellite", 2.4, -2.2, 42, GOOD)))

    def p_open_2(self, t):
        m = self.balloon((-3.6, .5), .9)
        self.show([FadeIn(m)], rt=.3)
        t.at("swings and turns", self.go(m, lambda a: self.balloon((-3.6, .5), .9, 22 * np.sin(4 * PI * a))), rt=3.6)
        t.at("a tiny motion sensor", FadeIn(self.chip((2.6, 1.4), "sensor", 2.4, 1.2, SENSE, 44, 4)))
        t.at("three to four hours", FadeIn(T("3 to 4 hours", 2.6, -.2, 50, KEY)))
        t.at("they add up", FadeIn(T("small errors add up", 2.6, -1.5, 44, BAD)))

    def p_open_3(self, t):
        self.show([FadeIn(self.balloon((-4.6, -.2), .9))], rt=.3)

    def p_open_4(self, t):
        self.show([], rt=.1)
        t.at("They put the sensor on", FadeIn(ok(VGroup(Rectangle(width=4.4, height=.8, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to([-3.6, -1.2, 0])))), FadeIn(self.chip((-3.6, -.35), "sensor", 1.9, .8, SENSE, 34, 4)))
        t.at("do nothing", FadeIn(T("do nothing", -3.6, 1.0, 46, GREY_A)))
        t.at("wrote down what", FadeIn(self.card(["what it said:", "0.02", "0.01", "0.03"], (2.6, 1.0, 0), 3.6, 40, WHITE)))
        t.at("one by one", FadeIn(self.block("error 1", (1.2, -1.6), SENSE, 2.5, 1.0, 40)), FadeIn(self.block("error 2", (4.2, -1.6), POWER, 2.5, 1.0, 40)))

    def p_open_5(self, t):
        self.show([FadeIn(T("lab 2 of the drone, Module 4", 0, 2.2, 48, KEY))], rt=.3)
        t.at("Now you let it run", FadeIn(self.desk(-1.9, -6.2, -.4)), FadeIn(self.board((-3.3, -.6), .65)), FadeIn(T("3 hours", 3.2, .8, 64, SENSE)))
        t.at("you do nothing", FadeIn(T("you do nothing", 3.2, -.3, 44, GREY_A)))
        t.at("better than its maker", FadeIn(T("you know your gyro", 3.2, -1.5, 46, GOOD)))

    def p_open_6(self, t):
        self.show([FadeIn(self.block("filter", (-4.0, .4), KEY, 3.2, 1.7, 56))], rt=.3)
        t.at("How much does it tremble", FadeIn(T("how much does it tremble?", 2.3, 1.7, 44, SENSE)))
        t.at("wander", FadeIn(T("how fast does it wander?", 2.3, .4, 44, POWER)))
        t.at("believes your guess", FadeIn(T("a guess is believed", 2.3, -1.0, 44, BAD)))
        t.at("better to measure", FadeIn(T("so: measure", 0, -2.4, 50, GOOD)))

    def p_open_7(self, t):
        self.show([FadeIn(T("at the end you know", 0, 2.4, 42, GREY_A))], rt=.3)
        self.steps(t, [("take a log", "how to take a log that you can trust"), ("the Allan deviation", "what the Allan deviation is"), ("looks like a valley", "why it looks like a valley"), ("what can fool you", "what can fool you")], -5.0, 1.4, 1.1, 46)

    # ============================================================ 1 - two errors in one line
    def p_mix_1(self, t):
        g, P = self.chart((-6.0, -2.0), 8.4, 4.2, (0, 1), (-1.6, 4.6), "time")
        mid = WALK / 1.3 + .6
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.4)))], rt=.3)
        t.at("It trembles", Create(self.curve(P, _x, mid + .55 * DOG, SENSE, 4)), FadeIn(T("trembles", 4.8, 1.0, 44, SENSE)), rt=1.4)
        t.at("wanders slowly", Create(self.curve(P, _x, mid, POWER, 10)), FadeIn(T("wanders", 4.8, -.1, 44, POWER)), rt=1.4)

    def track(self, a, light=False, k=1.0):
        """The walker and the dog at the part a of the way."""
        i = int(np.clip(a, 0, 1) * 399)
        p = np.array([-4.6 + 2.5 * WALK[i] * k, -.6 + .8 * np.sin(5 * _x[i]), 0])
        d = p + np.array([1.0 * DOG[i], float(np.clip(.65 * DOG2[i], -1.3, 1.6)) - .2, 0])
        if light:
            return ok(VGroup(Dot(d, radius=.32, color=KEY, fill_opacity=.3), Dot(d, radius=.14, color=KEY)))
        c = Line(p + .1 * UP, d, color=GREY_B, stroke_width=4)
        dog = VGroup(Ellipse(width=.62, height=.3, stroke_width=0, fill_color="#c89b5a", fill_opacity=1), Circle(.15, stroke_width=0, fill_color="#c89b5a", fill_opacity=1).move_to([.36, .16, 0]),
                     *[Line([x, 0, 0], [x, -.32, 0], color="#c89b5a", stroke_width=6) for x in (-.22, .2)]).shift(d)
        return ok(VGroup(c, self.person((p[0], p[1]), .55, POWER), dog))

    def p_mix_2(self, t):
        m = self.track(0)
        self.show([FadeIn(m)], rt=.3)
        t.at("walks slowly through", self.go(m, lambda a: self.track(.6 * a)), rt=5.5)
        t.at("runs around like crazy", self.go(m, lambda a: self.track(.6 + .4 * a)), rt=2.6)
        q = self.track(0, True)
        t.at("now it's night", FadeOut(m), FadeIn(q), rt=.4)
        t.at("You see only the light", self.go(q, lambda a: self.track(.4 * a, True)), FadeIn(T("your gyro", 0, 2.2, 50, KEY)), rt=2.4)

    def p_mix_3(self, t):
        q = self.track(.3, True)
        self.show([FadeIn(q)], rt=.3)
        t.at("How wild is the dog", self.go(q, lambda a: self.track(.3 + .3 * a, True)), FadeIn(T("how wild is the dog?", -3.5, 2.2, 42, SENSE)), rt=1.6)
        t.at("how fast does", FadeIn(T("how fast is the person?", 3.3, 2.2, 42, POWER)))

    def p_mix_4(self, t):
        pts = lambda a, b, n: VGroup(*[Dot(self.track(x, True)[1].get_center(), radius=.08, color=SENSE) for x in np.linspace(a, b, n)])  # noqa: E731
        self.show([], rt=.1)
        t.at("only for one second", FadeIn(ok(pts(.0, .06, 24))), FadeIn(T("1 second: the dog", -4.0, 2.2, 42, SENSE)))
        way = VMobject(color=POWER, stroke_width=11).set_points_as_corners([[-4.6 + 2.5 * w, -.6 + .8 * np.sin(5 * x), 0] for w, x in zip(WALK, _x)])
        t.at("over ten minutes", FadeIn(ok(pts(.06, 1, 180))), FadeIn(T("10 minutes: the person", 3.2, 2.2, 42, POWER)))
        t.at("What's left", Create(ok(way)), rt=1.6)

    def p_mix_5(self, t):
        g, P = self.chart((-6.0, -.9), 12.0, 3.2, (0, 1), (-1.4, 4.6))
        self.show([FadeIn(g), FadeIn(self.curve(P, _x, WALK / 1.3 + .6 + .5 * DOG, SENSE, 4)), FadeIn(self.fake((-4.8, 2.4)))], rt=.3)
        win = lambda a, b, c: ok(Rectangle(width=12 * (b - a), height=2.9, color=c, stroke_width=6, fill_color=c, fill_opacity=.15).move_to([-6 + 6 * (a + b), .5, 0]))  # noqa: E731
        t.at("a window of a different", FadeIn(win(.10, .14, WHITE)), FadeIn(win(.2, .32, WHITE)), FadeIn(win(.45, .9, WHITE)), rt=.8)
        t.at("Short windows", FadeIn(T("short: the noise", -3.4, -1.9, 46, SENSE)))
        t.at("Long windows", FadeIn(T("long: the wandering", 3.0, -1.9, 46, POWER)))

    def p_mix_6(self, t):
        self.show([], rt=.1)
        t.at("That's one number", FadeIn(tex(r"\sigma = \ ?", size=110, color=KEY).move_to([0, -1.2, 0])))

    def p_mix_7(self, t):
        self.show([], rt=.1)
        t.at("in one pot", FadeIn(self.cup((-4.4, .2), 1.5, 0, POWER)), FadeIn(T("both in one pot", -4.0, 2.0, 42, BAD)))
        s1, s3 = np.std(WALK[:133]), np.std(WALK)
        assert s3 > 2 * s1
        t.at("keeps growing", FadeIn(self.floor(-1.6, .2, 6.2, GREY_B)))
        t.at("for one hour", FadeIn(self.bar(1.8, -1.6, 3.0 * s1 / s3, SENSE, None, None, 1.2)), FadeIn(T("1 hour", 1.8, -2.1, 40)))
        t.at("or for three", FadeIn(self.bar(4.6, -1.6, 3.0, BAD, None, None, 1.2)), FadeIn(T("3 hours", 4.6, -2.1, 40)))

    def p_mix_8(self, t):
        self.show([], rt=.1)
        t.at("a fast error", FadeIn(self.block("fast error", (-3.2, 1.2), SENSE, 4.6, 1.4, 52)))
        t.at("a slow error", FadeIn(self.block("slow error", (3.2, 1.2), POWER, 4.6, 1.4, 52)))
        t.at("by the time", FadeIn(T("separated by the averaging time", 0, -.6, 50, KEY)))
        t.at("One single number", FadeIn(T("one number for all: not enough", 0, -1.9, 44, BAD)))

    # ============================================================ 2 - ask the neighbour
    def watch(self, at, share, R=1.2):
        a = PI / 2 - TAU * share
        return ok(VGroup(Circle(R, color=WHITE, stroke_width=7, fill_color=DARK, fill_opacity=1), *[Line(.85 * R * np.array([np.cos(q), np.sin(q), 0]), .95 * R * np.array([np.cos(q), np.sin(q), 0]), color=GREY_B, stroke_width=5) for q in np.arange(0, TAU, TAU / 12)], Line(ORIGIN, .75 * R * np.array([np.cos(a), np.sin(a), 0]), color=KEY, stroke_width=9), Dot(radius=.09)).shift(pic(at)))

    def p_allan_1(self, t):
        self.show([FadeIn(T("Allan variance", 0, 2.1, 60, KEY))], rt=.3)
        m = self.watch((-3.4, -.6), 0, 1.5)
        t.at("It was made for clocks", FadeIn(m), FadeIn(T("made for clocks", 2.8, .3, 48)), rt=.5)
        t.do(self.go(m, lambda a: self.watch((-3.4, -.6), .4 * a, 1.5)), rt=2.0)
        t.at("David Allan", FadeIn(T("David Allan, 1966", 2.8, -1.1, 48, SENSE)))

    def p_allan_2(self, t):
        self.show([FadeIn(self.watch((-4.2, .8), .1, 1.2)), FadeIn(self.chip((4.2, .8), "gyro", 2.4, 1.8, SENSE, 52, 4)), FadeIn(T("=", 0, .8, 90))], rt=.3)
        t.at("cannot compare it", FadeIn(T("nothing better to compare with", 0, -1.2, 46, BAD)))
        t.at("compares it with itself", FadeIn(T("now against a moment ago", 0, -2.3, 48, GOOD)))

    def pieces(self, y0=-1.6):
        """A noisy line, cut into six windows, and the average of each window."""
        r = np.random.default_rng(8)
        n, q = 6, 26
        m = np.array([.5, 1.1, .8, 1.5, 1.2, 1.9])
        g, bars, av = VGroup(), VGroup(), VGroup()
        for i in range(n):
            x = np.linspace(-6 + 2 * i, -4 + 2 * i, q)
            e = r.standard_normal(q)
            y = y0 + m[i] + .45 * (e - e.mean())
            g.add(VMobject(color=SENSE, stroke_width=5).set_points_as_corners([[a, b, 0] for a, b in zip(x, y)]))
            bars.add(Line([-6 + 2 * i, y0 - .8, 0], [-6 + 2 * i, y0 + 3.2, 0], color=GREY_B, stroke_width=4))
            av.add(Line([-5.95 + 2 * i, y0 + m[i], 0], [-4.05 + 2 * i, y0 + m[i], 0], color=KEY, stroke_width=13))
        bars.add(Line([6, y0 - .8, 0], [6, y0 + 3.2, 0], color=GREY_B, stroke_width=4))
        return ok(g), ok(bars), ok(av), m

    def p_allan_3(self, t):
        g, bars, av, _ = self.pieces()
        self.show([FadeIn(g), FadeIn(self.fake((5.2, 2.5)))], rt=.3)
        t.at("ten seconds", FadeIn(T("window: 10 s", -3.6, 2.3, 46, WHITE)))
        t.at("Cut the file", Create(bars), rt=1.0)
        t.at("Take the average", Create(av), FadeIn(T("averages", 1.2, 2.3, 46, KEY)), rt=1.4)

    def p_allan_4(self, t):
        g, bars, av, m = self.pieces(-.6)
        y = -.6 + m
        self.show([FadeIn(bars), FadeIn(av)], rt=.3)
        st = lambda i: ok(VGroup(Line([-4 + 2 * i, y[i], 0], [-4 + 2 * i, y[i + 1], 0], color=BAD, stroke_width=11)))  # noqa: E731
        t.at("the one next to it", *[FadeIn(st(i)) for i in range(5)], rt=.8)
        t.at("square the result", FadeIn(tex(r"(\bar\omega_{k+1}-\bar\omega_k)^2", size=60, color=BAD).move_to([-3.6, -2.2, 0])))
        t.at("take the mean", FadeIn(tex(r"\text{mean}", size=54, color=WHITE).move_to([-.1, -2.2, 0])))
        t.at("divide it by two", FadeIn(tex(r"/\,2", size=60, color=KEY).move_to([1.4, -2.2, 0])))
        t.at("the Allan variance", FadeIn(tex(r"=\ \sigma^2(\tau)", size=64, color=KEY).move_to([3.5, -2.2, 0])))

    def p_allan_5(self, t):
        self.show([], rt=.1)
        t.at("a bit like magic", FadeIn(tex(r"\frac{1}{2}\ ?", size=120, color=KEY).move_to([0, -1.3, 0])))

    def p_allan_6(self, t):
        self.show([], rt=.1)
        t.at("two numbers that both", FadeIn(self.block("trembles", (-4.4, 1.3), SENSE, 3.2, 1.2, 46)), FadeIn(self.block("trembles", (-.4, 1.3), SENSE, 3.2, 1.2, 46)), FadeIn(T("−", -2.4, 1.3, 80)))
        t.at("twice as large", FadeIn(self.arrow_((1.4, 1.3), (2.6, 1.3))), FadeIn(T("variance × 2", 4.5, 1.3, 46, BAD)))
        t.at("takes this back", FadeIn(T("so: divide by 2", 0, -.5, 54, KEY)))
        t.at("For pure noise", FadeIn(T("= the variance of one average", 0, -1.9, 46, GOOD)))

    def p_allan_7(self, t):
        self.show([], rt=.1)
        y = -1.6 + 1.05 * (WALK - WALK.min())
        x = -6 + 12 * _x
        t.at("the whole park", Create(ok(VMobject(color=POWER, stroke_width=9).set_points_as_corners([[a, b, 0] for a, b in zip(x, y)]))), FadeIn(T("3 hours", 3.6, -2.2, 42, GREY_A)), rt=1.8)
        i, j = 190, 215
        t.at("from one ten second", FadeIn(ok(Circle(.75, color=KEY, stroke_width=8).move_to([(x[i] + x[j]) / 2, (y[i] + y[j]) / 2, 0]))), FadeIn(T("only a few steps", -3.2, 1.9, 46, KEY)))
        t.at("stays small", FadeIn(T("the difference stays small", 3.0, -1.2, 40, GOOD)))

    def p_allan_8(self, t):
        self.show([], rt=.1)
        bar = lambda x, h0, h1: ok(VGroup(Rectangle(width=1.5, height=h0, stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([x, -1.8, 0], aligned_edge=DOWN), Rectangle(width=1.5, height=h1, stroke_width=0, fill_color=SENSE, fill_opacity=1).move_to([x, -1.8 + h0, 0], aligned_edge=DOWN)))  # noqa: E731
        t.at("a fixed error", FadeIn(T("fixed error", -4.9, -1.0, 38, BAD)), FadeIn(bar(-2.6, 1.6, .7)))
        t.at("Both neighbours have it", FadeIn(bar(-.4, 1.6, 1.3)))
        t.at("it's gone", FadeIn(T("subtract:", 3.4, 1.0, 44)), FadeIn(ok(Rectangle(width=1.5, height=.6, stroke_width=0, fill_color=GOOD, fill_opacity=1).move_to([3.4, -1.8, 0], aligned_edge=DOWN))))
        t.at("only looks at what", FadeIn(T("only what changes", 3.4, -.1, 44, GOOD)))

    def p_allan_9(self, t):
        self.show([], rt=.1)
        t.at("average for this long", FadeIn(T("average for this long:", 0, 1.0, 54, KEY)))
        t.at("neighbours still disagree", FadeIn(T("how much do two neighbours disagree?", 0, -.6, 50)))

    # ============================================================ 3 - down the hill, and up again
    def p_valley_1(self, t):
        g, P, _ = self.valley()
        self.show([FadeIn(g)], rt=.3)
        dots = [Dot(P(a, np.interp(a, TAUS, VAL)), radius=.15, color=KEY) for a in (10, 1, 100, 1000)]
        for w, d in zip(("for ten seconds", "for one second", "for a hundred", "for a thousand"), dots):
            t.at(w, FadeIn(d), rt=.3)
        t.at("the length of the window", FadeIn(T("window length", 4.6, -2.3, 38, WHITE)))
        t.at("the disagreement", FadeIn(T("disagreement, °/s", 4.4, 2.2, 38, WHITE)))
        t.at("powers of ten", FadeIn(T("steps of × 10", 4.4, .8, 42, SENSE)))

    def p_valley_2(self, t):
        self.show([FadeIn(self.laptop((-3.4, .3), 1.1)), FadeIn(self.fake((-3.4, 2.4)))], rt=.3)
        t.at("with the noise", FadeIn(T("noise: from the datasheet", 3.0, 1.4, 42, SENSE)))
        t.at("a slow wandering", FadeIn(T("wandering: made up", 3.0, .2, 42, POWER)))
        t.at("three hours long", FadeIn(T("3 hours", 3.0, -1.2, 56, KEY)))

    def p_valley_3(self, t):
        g, P, _ = self.valley()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("the neighbours disagree", FadeIn(Dot(P(1, VAL[0]), radius=.17, color=KEY)), FadeIn(T("1 s: 0.0028 °/s", -2.7, 2.3, 44, KEY)))
        t.at("a hundred seconds", Create(self.curve(P, TAUS[TAUS < 110], VAL[TAUS < 110], SENSE, 8)), FadeIn(Dot(P(100, np.interp(100, TAUS, VAL)), radius=.17, color=KEY)), rt=1.4)
        t.at("ten times less", FadeIn(T("100 s: 0.00028 °/s", 3.0, .1, 44, KEY)))

    def p_valley_4(self, t):
        self.show([], rt=.1)
        t.at("a hundred times longer", FadeIn(T("window × 100", -3.4, .9, 52)))
        t.at("ten times smaller", FadeIn(T("error ÷ 10", 3.4, .9, 52, KEY)))

    def p_valley_5(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5))), FadeIn(self.curve(P, TAUS[TAUS < 110], VAL[TAUS < 110], SENSE, 8))], rt=.3)
        t.at("the square root", FadeIn(tex(r"\frac{1}{\sqrt{100}} = \frac{1}{10}", size=64, color=KEY).move_to([4.6, 1.0, 0])))
        t.at("a straight line that", FadeIn(self.line_(P, -.5, 1, N, 1, 700, WHITE)))
        t.at("minus one half", FadeIn(tex(r"-\tfrac12", size=84, color=SENSE).move_to([-1.0, 1.4, 0])))

    def p_valley_6(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("the line stops falling", Create(c), rt=3.0)
        t.at("the person has moved", FadeIn(T("the person", 5.0, 1.2, 42, POWER)), FadeIn(T("has moved", 5.0, .55, 42, POWER)))
        t.at("makes it worse", FadeIn(T("longer = worse", .4, 1.2, 44, BAD)))

    def p_valley_7(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5))), FadeIn(c)], rt=.3)
        t.at("plus one half", FadeIn(self.line_(P, .5, 3, K, 200, 1500, POWER)), FadeIn(tex(r"+\tfrac12", size=84, color=POWER).move_to([3.4, .3, 0])))
        t.at("On the left side", FadeIn(self.line_(P, -.5, 1, N, 1, 400, SENSE)), FadeIn(T("noise", -1.4, 1.5, 50, SENSE)))
        t.at("On the right side", FadeIn(T("wandering", 4.6, -.8, 46, POWER)))

    def p_valley_8(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5))), FadeIn(c)], rt=.3)
        t.at("the bottom of the valley", FadeIn(Dot(P(LOW, VAL.min()), radius=.19, color=GOOD)), FadeIn(T("the best", .35, -1.85, 38, GOOD)))
        t.at("a shorter time", FadeIn(T("too much noise", -.6, 1.6, 42, SENSE)))
        t.at("it wanders away", FadeIn(T("wanders away", 4.5, .5, 40, POWER)))
        t.at("the bias instability", FadeIn(T("bias instability", 4.4, 1.7, 44, GOOD)))

    def p_valley_9(self, t):
        self.show([FadeIn(self.floor(-1.9)), FadeIn(self.whoop((-2.8, -1.5), .9))], rt=.3)
        t.at("How long do you leave", FadeIn(T("how long?", 3.0, -.6, 60, KEY)))

    def p_valley_10(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("the bottom of the valley", FadeIn(Dot(P(LOW, VAL.min()), radius=.19, color=GOOD)), FadeIn(T("4 minutes", 4.6, .2, 44, GOOD)))
        t.at("After ten seconds", FadeIn(Dot(P(10, np.interp(10, TAUS, VAL)), radius=.19, color=BAD)), FadeIn(T("10 s: still noisy", -.2, .9, 40, BAD)))
        t.at("half an hour", FadeIn(T("30 min: not better", 4.4, -.8, 36, BAD)))
        t.at("what this costs you", FadeIn(T("shorter: you know the price", 3.2, 1.7, 36, KEY)))

    def p_valley_11(self, t):
        self.show([], rt=.1)
        t.at("Noise goes down", FadeIn(self.block("noise", (-4.3, .9), SENSE, 3.4, 1.5, 54)), FadeIn(tex(r"-\tfrac12", size=90, color=SENSE).move_to([-4.3, -.8, 0])))
        t.at("The wandering goes up", FadeIn(self.block("wandering", (4.3, .9), POWER, 3.4, 1.5, 50)), FadeIn(tex(r"+\tfrac12", size=90, color=POWER).move_to([4.3, -.8, 0])))
        t.at("the flat bottom", FadeIn(self.block("bottom", (0, .9), GOOD, 3.4, 1.5, 54)), FadeIn(T("the best", 0, -.8, 48, GOOD)))

    # ============================================================ 4 - three numbers from one curve
    def wide(self):
        """The valley in a picture that has room for the long line of K."""
        return self.valley(o=(-4.8, -2.3), w=7.4, h=4.7, yr=(-5, -2.4))

    def p_read_1(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("three numbers", FadeIn(T("3 numbers", 4.8, 1.4, 50)))
        t.at("called N", FadeIn(T("N", 4.8, .3, 90, SENSE)), FadeIn(self.line_(P, -.5, 1, N, 1, 100, SENSE)))
        t.at("The angle random walk", FadeIn(T("angle random walk", 4.4, -.9, 34, SENSE)))

    def p_read_2(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        m = self.line_(P, -.5, 1, 1.45 * N, 1, 600, WHITE)
        t.at("a slope of exactly", FadeIn(m), FadeIn(T("the slope is fixed", 4.2, 1.5, 40)))
        t.at("only shift the line", self.go(m, lambda a: self.line_(P, -.5, 1, N * 1.45 ** (1 - a), 1, 600, WHITE)), rt=1.8)
        t.at("read its height", FadeIn(Dot(P(1, N), radius=.18, color=KEY)), FadeIn(T("at 1 s: N", 4.2, .4, 52, KEY)))

    def p_read_3(self, t):
        g, P, c = self.wide()
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("the strength of the wandering", FadeIn(T("K", 4.8, 1.3, 90, POWER)))
        t.at("rate random walk", FadeIn(T("rate random walk", 4.5, .2, 34, POWER)))
        t.at("plus one half", FadeIn(self.line_(P, .5, 3, K, 100, 1100, POWER)), rt=.6)
        t.at("at three seconds", Create(self.line_(P, .5, 3, K, 100, 3, POWER)), FadeIn(Dot(P(3, K), radius=.18, color=KEY)), FadeIn(T("at 3 s: K", 4.6, -.9, 50, KEY)), rt=1.2)

    def p_read_4(self, t):
        self.show([], rt=.1)
        t.at("At one second", FadeIn(T("N: at 1 s", -3.0, .8, 60, SENSE)))
        t.at("at three seconds", FadeIn(T("K: at 3 s", 3.0, .8, 60, POWER)))

    def p_read_5(self, t):
        self.show([FadeIn(self.tag("a question for your review", (0, 2.0), KEY, 48))], rt=.3)
        t.at("the two formulas", FadeIn(self.card(["the table in the lab"], (0, .5, 0), 6.0, 46, WHITE)))
        t.at("at which time", FadeIn(T("when does only the letter remain?", 0, -1.2, 48, SENSE)))

    def p_read_6(self, t):
        g, P, c = self.wide()
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("the real curve is nowhere", FadeIn(Dot(P(3, np.interp(3, TAUS, VAL)), radius=.17, color=SENSE)), FadeIn(self.line_(P, .5, 3, K, 100, 1100, POWER)), FadeIn(Dot(P(3, K), radius=.17, color=KEY)))
        t.at("You read the line", FadeIn(ok(DashedLine(P(3, K * 1.4), P(3, np.interp(3, TAUS, VAL) / 1.25), color=BAD, stroke_width=6))), FadeIn(T("read the line,", 4.6, 1.2, 42, KEY)), FadeIn(T("not the curve", 4.6, .5, 42, BAD)))
        t.at("You make the line longer", Create(self.line_(P, .5, 3, K, 100, 3, POWER)), rt=1.4)

    def p_read_7(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("for the flat bottom", FadeIn(T("B", 4.8, 1.3, 90, GOOD)))
        t.at("the lowest value", FadeIn(Dot(P(LOW, VAL.min()), radius=.19, color=GOOD)))
        t.at("divide it by", FadeIn(tex(r"B = \frac{\text{lowest}}{0.664}", size=60, color=GOOD).move_to([4.6, -.3, 0])))

    def p_read_8(self, t):
        self.show([FadeIn(T("the units", 0, 2.2, 52, KEY))], rt=.3)
        t.at("wants radians", FadeIn(self.block("computer", (-3.4, .8), SENSE, 4.4, 1.2, 46)), FadeIn(T("rad, s", -3.4, -.3, 50, SENSE)))
        t.at("speaks in degrees", FadeIn(self.block("datasheet", (3.4, .8), POWER, 4.4, 1.2, 46)), FadeIn(T("°, h", 3.4, -.3, 50, POWER)))
        t.at("a square root", FadeIn(tex(r"N:\ \ {}^\circ/\sqrt{\mathrm h}", size=72).move_to([0, -1.2, 0])))
        t.at("most of the mistakes", FadeIn(T("most mistakes happen here", 0, -2.6, 42, BAD)))

    def p_read_9(self, t):
        self.show([FadeIn(T("the noise of our gyro", 0, 2.4, 42, GREY_A))], rt=.3)
        t.at("two point eight thousandths", FadeIn(tex(r"N = 0.0028\ \frac{{}^\circ/\mathrm s}{\sqrt{\mathrm{Hz}}}", size=68, color=SENSE).move_to([0, 1.0, 0])))
        t.at("per root of an hour", FadeIn(tex(r"\sqrt{3600\ \mathrm s} = 60", size=64).move_to([0, -.4, 0])))
        t.at("So we multiply", FadeIn(tex(r"0.0028 \times 60 = 0.17\ {}^\circ/\sqrt{\mathrm h}", size=72, color=KEY).move_to([0, -1.9, 0])))

    def p_read_10(self, t):
        self.show([], rt=.1)
        t.at("for one hour", FadeIn(T("1 hour of noise:", -3.0, 1.2, 50)), FadeIn(tex(r"0.17^\circ", size=100, color=GOOD).move_to([3.0, 1.2, 0])))
        t.at("surprisingly little", FadeIn(T("little!", 5.6, .1, 44, GOOD)))
        t.at("The zero point is", FadeIn(T("the zero point is the big problem", 0, -1.4, 50, BAD)))

    def p_read_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("N from the left side", "N: left side", SENSE), ("K from the right side", "K: right side", POWER), ("B from the bottom", "B: bottom", GOOD), ("the fitted line", "read the line, not the curve", WHITE), ("write the unit", "write the unit", KEY)], 0, 2.0, 1.0, 50)

    # ============================================================ 5 - test the ruler first
    def p_first_1(self, t):
        self.show([], rt=.1)
        t.at("a small function", FadeIn(self.block("your function", (0, .9), KEY, 4.6, 1.5, 50)))
        t.at("your precious data", FadeIn(T("data", -5.0, .9, 48, SENSE)), FadeIn(self.arrow_((-4.1, .9), (-2.5, .9))), FadeIn(self.arrow_((2.5, .9), (4.1, .9))), FadeIn(T("curve", 5.2, .9, 48, GOOD)))
        t.at("Test the function first", FadeIn(T("first: test it", 0, -1.2, 56, BAD)))

    def p_first_2(self, t):
        self.show([FadeIn(self.chip((0, -1.2), "?", 2.2, 1.8, SENSE, 80, 4))], rt=.3)

    def p_first_3(self, t):
        g, P = self.allan_axes(w=6.4, xr=(0, 2.8), yr=(-4, -2.3))
        tt = TAUS[TAUS < 600]
        r = np.random.default_rng(21)
        w0, w1 = adev(quiet_gyro(r, N, 0), tt), adev(quiet_gyro(r, 0, 1e-4), tt)
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("One that you've invented", FadeIn(T("an invented gyro", 4.2, 1.6, 44, KEY)))
        t.at("make pure noise", Create(self.curve(P, tt, w0, SENSE, 8)), rt=1.4)
        t.at("a slope of minus", FadeIn(T("noise: −1/2, N back", 4.1, .5, 38, SENSE)))
        keep = w1 > 1.05e-4
        t.at("a pure random walk", Create(self.curve(P, tt[keep], w1[keep], POWER, 8)), rt=1.4)
        t.at("K has to come back", FadeIn(T("walk: +1/2, K back", 4.1, -.5, 38, POWER)))

    def p_first_4(self, t):
        self.show([FadeIn(self.desk(-1.9, -6.0, 0))], rt=.3)
        sc = ok(VGroup(RoundedRectangle(width=3.4, height=.9, corner_radius=.12, color=WHITE, stroke_width=5, fill_color="#2c3440", fill_opacity=1).move_to([-3.0, -1.42, 0]), Rectangle(width=2.8, height=.14, stroke_width=0, fill_color=GREY_B, fill_opacity=1).move_to([-3.0, -.88, 0])))
        t.at("a kitchen scale", FadeIn(sc))
        t.at("a bag of sugar", FadeIn(ok(VGroup(RoundedRectangle(width=1.5, height=1.9, corner_radius=.1, stroke_width=0, fill_color="#f3f1e8", fill_opacity=1).move_to([-3.0, .15, 0]), txt("1 kg", 44, "#1c2530").move_to([-3.0, .15, 0])))))
        t.at("says one kilo and", FadeIn(T("1.30", -3.0, -1.42, 44, BAD)), FadeIn(T("1.3 kg?", 3.2, .8, 64, BAD)))
        t.at("before the cake", FadeIn(T("good to know before the cake", 3.1, -.6, 36, GOOD)))

    def p_first_5(self, t):
        self.show([], rt=.1)
        t.at("five percent", FadeIn(T("allowed: 5 %", 0, 2.0, 58, KEY)))
        t.at("the same length", FadeIn(self.block("same length", (-3.2, .4), SENSE, 4.6, 1.2, 46)), FadeIn(self.block("same rate", (3.2, .4), SENSE, 4.6, 1.2, 46)))
        t.at("your file is too short", FadeIn(T("K is bad even here: the file is too short", 0, -1.2, 44, BAD)))
        t.at("the fault of your gyro", FadeIn(T("not the fault of your gyro", 0, -2.3, 42, GOOD)))

    def p_first_6(self, t):
        self.show([], rt=.1)
        t.at("finished libraries", FadeIn(self.block("finished library", (-3.2, 1.0), GREY_A, 4.8, 1.3, 46)))
        t.at("only at the end", FadeIn(T("at the end,", 3.2, 1.4, 46, GOOD)), FadeIn(T("to compare", 3.2, .7, 46, GOOD)))
        t.at("what it means", FadeIn(T("a curve without a meaning", 0, -1.0, 48, BAD)))
        t.at("what you're here for", FadeIn(T("you are here to understand it", 0, -2.2, 46, KEY)))

    def p_first_7(self, t):
        self.show([FadeIn(ok(Line([-6, 1.9, 0], [6, 1.9, 0], color=SENSE, stroke_width=9)))], rt=.3)
        t.at("one next to the other", FadeIn(ok(VGroup(*[Rectangle(width=2.9, height=.4, color=WHITE, stroke_width=4, fill_color=FRAME_, fill_opacity=1).move_to([-4.5 + 3 * i, 1.2, 0]) for i in range(4)]))))
        t.at("a new piece at every", Create(ok(VGroup(*[Rectangle(width=2.9, height=.2, stroke_width=0, fill_color=KEY, fill_opacity=1).move_to([-4.5 + .75 * i, .5 - .24 * (i % 4) , 0]) for i in range(13)]))), rt=2.2)
        t.at("the curve gets calmer", FadeIn(T("overlapping: a calmer curve", 0, -1.4, 48, GOOD)))
        t.at("a question for your review", FadeIn(self.tag("how much? a question for your review", (0, -2.5), KEY, 40)))

    def p_first_8(self, t):
        self.show([], rt=.1)
        self.steps(t, [("First pure noise", "pure noise"), ("then a pure random walk", "a pure random walk"), ("your own gyro", "your own gyro")], -2.8, 1.3, 1.3, 56)

    # ============================================================ 6 - how to do nothing properly
    def p_setup_1(self, t):
        g, P, _ = self.raw((-6.0, -1.8), 12.0, 3.0)
        n = len(_x)
        y = .035 * DOG
        for i, w, a in ((90, 60, .32), (220, 5, .8), (320, 30, .45)):
            y = y + a * np.exp(-((np.arange(n) - i) / w * 2) ** 2) * np.sin(np.arange(n) * 2.1)
        self.show([FadeIn(g), FadeIn(self.fake((5.2, 2.5)))], rt=.3)
        t.at("your home isn't quiet", Create(self.curve(P, 3 * _x, y, SENSE, 4)), rt=1.6)
        for w, s, i in (("washing machine", "washing machine", 90), ("closes a door", "door", 220), ("A truck goes by", "truck", 320)):
            t.at(w, FadeIn(T(s, -6 + 12 * i / 400, 1.5, 38, BAD)), rt=.4)

    def p_setup_2(self, t):
        self.show([], rt=.1)
        t.at("something heavy", FadeIn(ok(Rectangle(width=5.0, height=.7, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to([-3.4, -1.6, 0]))), FadeIn(self.board((-3.4, -.2), .55)))
        t.at("Not next to a fan", FadeIn(T("fan", 1.6, 1.8, 46)), FadeIn(self.cross_((1.6, .9), .9)), rt=.5)
        t.at("not in the sun", FadeIn(T("sun", 3.7, 1.8, 46)), FadeIn(self.cross_((3.7, .9), .9)), rt=.5)
        t.at("The night is", FadeIn(T("at night", -3.4, 1.9, 46, GOOD)))
        t.at("there's no battery", FadeIn(T("battery", 5.65, 1.8, 38)), FadeIn(self.cross_((5.7, .9), .9)))
        t.at("that can burn", FadeIn(T("nothing near it that can burn", 2.6, -2.5, 40, KEY)))

    def p_setup_3(self, t):
        m = self.watch((-3.0, .1), 0, 1.7)
        self.show([FadeIn(m)], rt=.3)
        t.at("For fifteen minutes", FadeIn(T("15 minutes", 3.0, .9, 62, KEY)), self.go(m, lambda a: self.watch((-3.0, .1), .25 * a, 1.7)), rt=1.8)
        t.at("warm up", FadeIn(T("warm up, no record", 3.0, -.5, 46, POWER)))

    def p_setup_4(self, t):
        self.show([], rt=.1)
        t.at("doesn't get hot", FadeIn(self.board((0, -1.1), .8)))

    def p_setup_5(self, t):
        self.show([FadeIn(T("the zero point moves with the temperature", 0, 2.2, 44, KEY))], rt=.3)
        t.at("for each degree", FadeIn(tex(r"0.005\ {}^\circ/\mathrm s\ \text{ per }\ {}^\circ\mathrm C", size=72, color=SENSE).move_to([0, .7, 0])))
        t.at("by ten degrees", FadeIn(tex(r"0.005 \times 10 = 0.05\ {}^\circ/\mathrm s", size=76, color=BAD).move_to([0, -1.2, 0])))

    def p_setup_6(self, t):
        self.show([FadeIn(T("bottom of the valley: 0.0003", 0, 2.1, 46, GOOD)), FadeIn(ok(Rectangle(width=.07, height=.7, stroke_width=0, fill_color=GOOD, fill_opacity=1).move_to([-6.2, 1.1, 0])))], rt=.3)
        t.at("these ten degrees", FadeIn(T("10 degrees: 0.05", 0, .1, 46, BAD)), GrowFromEdge(ok(Rectangle(width=12.4, height=.7, stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([0, -.9, 0])), LEFT), rt=1.4)
        t.at("You'd see your heating", FadeIn(T("you would see your heating", 0, -2.2, 48, POWER)))

    def p_setup_7(self, t):
        g, P = self.chart((-6.0, -2.0), 7.6, 4.0, (0, 60), (20, 40), "minutes", "°C")
        x = np.linspace(0, 60, 200)
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.4)))], rt=.3)
        t.at("a small thermometer", Create(self.curve(P, x, 24 + 11 * (1 - np.exp(-x / 5)), POWER, 9)), rt=2.0)
        t.at("is flat", FadeIn(ok(DashedLine(P(15, 20), P(15, 38), color=GOOD, stroke_width=7))), FadeIn(T("flat: begin", 4.4, .8, 46, GOOD)))
        t.at("it really stayed flat", FadeIn(T("check it again later", 4.2, -.5, 36, KEY)))

    def p_setup_8(self, t):
        self.show([], rt=.1)
        t.at("Three hours at one", FadeIn(T("3 h × 1000 per second", 0, 2.0, 50)))
        t.at("almost eleven million", FadeIn(T("almost 11 million", 0, .9, 64, SENSE)))
        t.at("It's the counter", FadeIn(self.tag("first look: the counter", (0, -.6), KEY, 50)))
        t.at("Were any samples lost", FadeIn(T("lost? when? how many?", 0, -2.0, 48, BAD)))

    def p_setup_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("A heavy place", "heavy place, no sun, no fan, no battery", WHITE), ("Fifteen minutes", "warm up 15 minutes", POWER), ("Write down the temperature", "write down the temperature", SENSE), ("check the counter", "check the counter first", KEY)], 0, 1.8, 1.2, 48)

    # ============================================================ 7 - how the curve can fool you
    def p_fool_1(self, t):
        self.show([FadeIn(self.watch((-3.8, .2), .15, 1.6))], rt=.3)
        t.at("used this method", FadeIn(T("atomic clocks, NASA", 2.4, 1.6, 48, SENSE)))
        t.at("how you can be fooled", FadeIn(T("a list of traps", 2.4, .4, 48, BAD)))
        t.at("two of his warnings", FadeIn(T("two of them are yours", 2.4, -.9, 48, KEY)))

    def p_fool_2(self, t):
        g, P, _ = self.raw((-6.0, -1.9), 12.0, 4.0)
        y = .05 * DOG
        z = y.copy()
        z[150] = .9
        m = self.curve(P, 3 * _x, y, SENSE, 4)
        self.show([FadeIn(g), FadeIn(m), FadeIn(self.fake((5.2, 2.5)))], rt=.3)
        t.at("one single jump", FadeOut(m), FadeIn(self.curve(P, 3 * _x, z, SENSE, 4)), rt=.5)
        t.at("bumped into the table", FadeIn(T("a kick against the table", 1.8, 1.6, 40, BAD)))
        t.at("samples were lost", FadeIn(T("or lost samples", 1.8, .9, 40, BAD)))

    def p_fool_3(self, t):
        g, P = self.allan_axes(yr=(-4, -1.8))
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("a clean line", Create(self.curve(P, TAUS[:-6], JVAL, BAD, 9)), rt=1.6)
        t.at("minus one half", FadeIn(tex(r"-\tfrac12", size=84, color=BAD).move_to([.4, 1.2, 0])))
        t.at("Exactly like noise", FadeIn(T("looks like noise", 4.3, .9, 44, KEY)))
        t.at("one kick against", FadeIn(T("but it is one kick", 4.3, -.2, 42, BAD)))

    def p_fool_4(self, t):
        self.show([], rt=.1)

    def p_fool_5(self, t):
        g, P, _ = self.raw((-6.0, -1.9), 9.0, 4.0)
        z = .05 * DOG
        z[150] = .9
        self.show([FadeIn(g), FadeIn(self.fake((5.2, 2.5)))], rt=.3)
        t.at("the plain line", Create(self.curve(P, 3 * _x, z, SENSE, 4)), rt=1.2)
        t.at("Your eye finds", FadeIn(self.eye_((4.8, .9), .8)), FadeIn(ok(Circle(.45, color=KEY, stroke_width=8).move_to(P(3 * _x[150], .85)))))
        t.at("Look at the raw data", FadeIn(T("raw data", 4.8, -.4, 44, GOOD)), FadeIn(T("first", 4.8, -1.05, 44, GOOD)))

    def p_fool_6(self, t):
        g, P = self.chart((-6.2, -1.9), 5.0, 3.6, (0, 3), (0, 1), "hours", "bias")
        self.show([FadeIn(g)], rt=.3)
        t.at("the room gets warmer", Create(self.curve(P, [0, 3], [.1, .9], POWER, 10)), FadeIn(T("steady drift", -3.6, 2.4, 42, POWER)), rt=1.4)
        h, Q = self.allan_axes(o=(1.2, -1.9), w=4.8, h=3.6, xr=(0, 3.2), yr=(-6, -2), size=30)
        t.at("In the curve", FadeIn(h))
        t.at("slope of plus one", Create(ok(Line(Q(1, 3e-6), Q(1000, 3e-3), color=BAD, stroke_width=10))), FadeIn(tex(r"+1", size=80, color=BAD).move_to([2.6, .9, 0])))

    def p_fool_7(self, t):
        g, P = self.allan_axes(xr=(1.5, 3.2), yr=(-4, -2.3))
        self.show([FadeIn(g)], rt=.3)
        t.at("Plus one half", FadeIn(self.line_(P, .5, 100, 2.2e-4, 40, 1500, GOOD, 10, False)), FadeIn(T("+1/2: a walk", 4.4, -.6, 44, GOOD)))
        t.at("Plus one is a ramp", FadeIn(self.line_(P, 1, 100, 2.2e-4, 48, 1500, BAD, 10, False)), FadeIn(T("+1: a ramp", 4.4, 1.5, 44, BAD)))
        t.at("your K is much too large", FadeIn(T("mixed up: K too large", -1.6, 1.9, 40, KEY)))

    def p_fool_8(self, t):
        r = np.random.default_rng(4)
        w = N * np.sqrt(1000 / 2) * r.standard_normal(200000) * np.sqrt(2)
        a = 1 - np.exp(-TAU * 42 / 1000)
        f = np.empty_like(w)
        y = 0.
        for i, x in enumerate(w):
            y += a * (x - y)
            f[i] = y
        tt = np.array([1, 2, 3, 5, 8, 12, 20, 32, 50, 80, 130, 200, 320, 500, 800, 1300, 2000]) / 1000
        v = adev(f, tt, 1000.)
        assert v[0] < .5 * N / np.sqrt(tt[0]) and abs(v[-1] / (N / np.sqrt(2.)) - 1) < .15
        g, P = self.allan_axes(xr=(-3, .5), yr=(-3, -.7))
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("at the far left", Create(self.curve(P, tt, v, KEY, 9)), rt=1.4)
        t.at("not follow the line", FadeIn(self.line_(P, -.5, 1, N, .001, 3, SENSE)))
        t.at("to smooth its signal", FadeIn(T("the smoothing", 4.4, 1.3, 42, KEY)), FadeIn(T("that you set", 4.4, .65, 42, KEY)))
        t.at("an answer from the filter", FadeIn(T("the filter answers,", 4.3, -.6, 36, BAD)), FadeIn(T("not the gyro", 4.3, -1.2, 36, BAD)))

    def p_fool_9(self, t):
        self.show([], rt=.1)
        t.at("a witness", FadeIn(T("the curve is a witness", 0, 2.0, 54, KEY)))
        t.at("You still have to look", FadeIn(T("look at:", 0, .9, 42, GREY_A)))
        for w, s, x, c in (("at the raw data", "raw data", -4.2, SENSE), ("at the temperature", "temperature", 0, POWER), ("at the settings", "settings", 4.2, GOOD)):
            t.at(w, FadeIn(self.block(s, (x, -.6), c, 3.7, 1.4, 46)), rt=.4)

    # ============================================================ 8 - how sure is the right side
    def p_sure_1(self, t):
        g, P = self.allan_axes(xr=(0, 3.8))
        r = np.random.default_rng(9)
        tt = np.geomspace(1, 5000, 60)
        v = np.array([np.sqrt(np.mean(np.diff(w[:len(w) // m * m].reshape(-1, m).mean(1)) ** 2) / 2) for w in [quiet_gyro(r)] for m in (tt * GYRO_HZ).astype(int)])
        v = np.clip(v, 1.1e-4, 4e-3)
        self.show([FadeIn(g), FadeIn(self.curve(P, tt[tt < 500], v[tt < 500], KEY, 7)), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("looks wild", Create(self.curve(P, tt[tt > 480], v[tt > 480], BAD, 8)), FadeIn(T("wild", 4.6, 1.2, 52, BAD)), rt=1.4)
        t.at("want to tell you", FadeIn(T("what does it say?", 4.2, .2, 42, KEY)))

    def p_sure_2(self, t):
        self.show([], rt=.1)
        t.at("Mostly nothing", FadeIn(T("mostly nothing", 0, -.9, 60, BAD)))

    def p_sure_3(self, t):
        self.show([], rt=.1)
        t.at("more than ten thousand", FadeIn(ok(VGroup(*[Line([-6 + .06 * i, 1.0, 0], [-6 + .06 * i, 1.7, 0], color=SENSE, stroke_width=3) for i in range(201)]))), FadeIn(T("1 s: more than 10 000 windows", 0, 2.3, 44, SENSE)))
        t.at("eighteen minutes", FadeIn(ok(VGroup(*[Rectangle(width=1.1, height=.7, color=POWER, stroke_width=5, fill_color=DARK, fill_opacity=1).move_to([-5.4 + 1.2 * i, -.9, 0]) for i in range(10)]))), FadeIn(T("18 min: 10 windows", 0, -.1, 44, POWER)))
        t.at("nine differences", FadeIn(T("9 differences", 0, -1.8, 46, BAD)))
        t.at("a football team", FadeIn(T("a team after 9 matches", 0, -2.7, 40, GREY_A)))

    def p_sure_4(self, t):
        self.show([], rt=.1)
        t.at("a simple formula", FadeIn(tex(r"\pm\,\frac{100\,\%}{\sqrt{2\,(n-1)}}", size=80, color=KEY).move_to([-3.4, .8, 0])))
        t.at("For ten windows", FadeIn(tex(r"n = 10:\ \pm 24\,\%", size=64).move_to([3.2, 1.6, 0])))
        t.at("For three windows", FadeIn(tex(r"n = 3:\ \pm 50\,\%", size=64, color=BAD).move_to([3.2, .3, 0])))
        t.at("fewer than four", FadeIn(T("the author: naive, never below n = 4", 0, -1.6, 46, BAD)))

    def p_sure_5(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("one tenth of the file", FadeIn(ok(DashedLine(P(1080, 1e-4), P(1080, 4e-3), color=BAD, stroke_width=7))), FadeIn(T("stop: 18 min", 4.4, 1.7, 44, BAD)))
        t.at("the same limit", FadeIn(T("1/10 of the file", 4.4, .9, 40, GREY_A)))
        t.at("after a minute", FadeIn(T("noise: seen after 1 min", -.5, 1.9, 38, SENSE)))
        t.at("for the right side", FadeIn(T("the long file is", 4.5, -.6, 38, POWER)), FadeIn(T("for this side", 4.5, -1.2, 38, POWER)))

    def p_sure_6(self, t):
        g, P = self.allan_axes()
        r = np.random.default_rng(30)
        v = np.maximum(adev(quiet_gyro(r, N, 0), TAUS), 1.05e-4)
        self.show([FadeIn(g), FadeIn(self.curve(P, TAUS, v, SENSE, 8)), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("you cannot measure K", FadeIn(T("K = ?", 4.6, 1.2, 60, BAD)))
        t.at("smaller than this", FadeIn(T("K smaller than …", 4.3, .1, 40, GOOD)))
        t.at("An honest limit", FadeIn(T("an honest limit", 4.3, -1.0, 44, KEY)))

    def p_sure_7(self, t):
        g, P, c = self.valley()
        n = GYRO_T / TAUS
        e = 1 / np.sqrt(2 * (n - 1))
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("draw the error bars", Create(ok(VGroup(*[Line(P(a, v * (1 - q)), P(a, v * (1 + q)), color=WHITE, stroke_width=5) for a, v, q in zip(TAUS[::2], VAL[::2], e[::2])]))), FadeIn(T("error bars", 4.6, 1.4, 44)), rt=1.0)
        t.at("stop at one tenth", FadeIn(ok(DashedLine(P(1080, 1e-4), P(1080, 4e-3), color=BAD, stroke_width=7))), FadeIn(T("stop at 1/10", 4.6, .4, 44, BAD)))
        t.at("say so", FadeIn(T("no slope? say so", 4.5, -.7, 38, KEY)))

    # ============================================================ 9 - what stays
    def p_recap_1(self, t):
        m = self.track(.2)
        self.show([FadeIn(m)], rt=.3)
        t.at("the dog and the walker", self.go(m, lambda a: self.track(.2 + .5 * a)), rt=3.0)
        t.at("windows of different lengths", FadeIn(T("windows of different lengths", 0, 2.2, 46, KEY)))
        t.at("two neighbours disagree", FadeIn(T("how much do two neighbours disagree?", 0, -2.6, 42)))

    def p_recap_2(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), Create(c), FadeIn(self.fake((5.3, 2.5)))], rt=.8)
        t.at("On the left", FadeIn(T("noise", -1.4, 1.5, 50, SENSE)))
        t.at("On the right", FadeIn(T("wandering", 4.4, .3, 46, POWER)))
        t.at("at the bottom", FadeIn(Dot(P(LOW, VAL.min()), radius=.19, color=GOOD)), FadeIn(T("the best", .35, -1.85, 38, GOOD)))

    def p_recap_3(self, t):
        self.show([], rt=.1)
        self.rows(t, [("test your function", "test the function", KEY), ("warm up", "let it warm up", POWER), ("check the counter", "check the counter", SENSE), ("with your own eyes", "look at the raw data", GOOD), ("the last few points", "do not trust the last points", BAD)], 0, 2.0, 1.0, 50)

    def p_recap_4(self, t):
        self.show([FadeIn(T("your turn: lab, Module 4", 0, 2.2, 50, KEY))], rt=.3)
        self.steps(t, [("Write the function", "write the function, and test it"), ("find a quiet night", "find a quiet night"), ("five to eight hours", "5 to 8 hours of work")], -4.4, .9, 1.2, 50)

    def p_recap_5(self, t):
        self.show([FadeIn(T("next: the forger", 0, 2.1, 56, KEY))], rt=.3)
        t.at("an artificial gyro", FadeIn(self.chip((-3.0, -.4), "real", 2.8, 1.8, SENSE, 54, 4)), FadeIn(self.chip((3.0, -.4), "made up", 2.8, 1.8, POWER, 50, 4)))
        t.at("nobody will be able", FadeIn(T("who can tell them apart?", 0, -2.3, 46)))
