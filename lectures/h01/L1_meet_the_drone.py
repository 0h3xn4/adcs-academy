"""h01.L1 - Meet the drone: the pictures.

The words are in L1_meet_the_drone.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). The parts are drawings (adcs_academy/lecture_hardware.py), not photos of products.
Sources: L1_meet_the_drone.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

RPM = 14000 * 3.8
AMPS = .58 / (4 / 60)
NS = 2 * 1.0 / 2.998e8 * 1e9
assert round(RPM, -2) == 53200 and round(RPM / 60) == 887 and round(AMPS, 1) == 8.7 and round(NS, 1) == 6.7 and 2 ** 3 == 8
PARTS = (("board", (-4.7, 1.2)), ("motors", (-1.6, 1.2)), ("battery", (1.6, 1.2)), ("compass", (4.7, 1.2)), ("laser", (-4.7, -1.4)), ("camera", (-1.6, -1.4)), ("frame", (1.6, -1.4)), ("remote", (4.7, -1.4)))


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {"hand.6": "the region matters", "open.6": "watch it early", "small.8": "what is the price?", "brain.8": "the motor part, too?", "brain.11": "what does zero mean?", "path.5": "why so slowly?"}

    # ============================================================ 0 - half a bar of chocolate
    def choc(self, at, n=4, k=1.0):
        g = VGroup(*[RoundedRectangle(width=.7, height=.7, corner_radius=.08, color="#3a2113", stroke_width=4, fill_color="#6b3f22", fill_opacity=1).move_to([.72 * (i - (n - 1) / 2), .72 * (j - 1), 0]) for i in range(n) for j in range(3)])
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def p_open_1(self, t):
        a, b = self.choc((-1.45, .6)), self.choc((1.45, .6))
        self.show([FadeIn(a), FadeIn(b)], rt=.3)
        t.at("break it in half", a.animate.shift(1.8 * LEFT), FadeOut(b, shift=2 * RIGHT), rt=.8)
        t.at("fifty grams", FadeIn(T("50 g", -3.25, -1.5, 72, KEY)))
        t.at("our drone weighs", FadeIn(self.whoop((3.2, .5), 1.5)), FadeIn(T("50 g", 3.2, -1.5, 72, KEY)))

    def p_open_2(self, t):
        d = self.whoop((-3.0, .3), 1.4)
        self.show([FadeIn(d), FadeIn(self.floor())], rt=.3)
        t.at("how it turns", self.go(d, lambda a: self.whoop((-3.0, .3), 1.4, 16 * np.sin(TAU * a))), rt=1.8)
        t.at("where up is", FadeIn(arrow2([-3.0, 1.35, 0], [-3.0, 2.5, 0], GOOD, sw=11, tip=.3)), FadeIn(T("up", -2.3, 2.1, 44, GOOD)))
        self.rows(t, [("what to do about it", "decide", KEY), ("take off", "take off", WHITE), ("stand still", "stand still", WHITE), ("and land", "land", WHITE)], 3.6, 2.0, 1.0, 50)
        t.at("without a pilot", FadeIn(T("alone", 3.6, -2.0, 50, KEY)))

    def p_open_3(self, t):
        self.show([FadeIn(self.whoop((0, -.6), 1.6))], rt=.3)
        t.at("Who tells it", FadeIn(T("who tells it how?", 0, 1.7, 64, KEY)))

    def p_open_4(self, t):
        self.show([FadeIn(self.person((-5.0, .4), 1.6, KEY)), FadeIn(T("you", -5.0, -2.0, 50, KEY))], rt=.3)
        self.rows(t, [("reads the sensors", "read the sensors", SENSE), ("write the filter", "the filter", GOOD), ("the controllers", "the controllers", POWER)], -.4, 1.7, 1.2, 46)
        t.at("When it flies", FadeIn(self.whoop((4.5, .5), 1.0)), FadeIn(T("your numbers", 4.5, -1.2, 46, KEY)))

    def p_open_5(self, t):
        self.show([FadeIn(self.laptop((-4.0, .5), .85, ("theory",), KEY, 44)), FadeIn(T("the course", -4.0, -1.7, 40, GREY_A))], rt=.3)
        t.at("the other half", FadeIn(T("this series", 2.4, 2.2, 46, KEY)))
        c = VGroup(*[self.tag(s, (0, 0), c, 38) for s, c in (("1  the parts", KEY), ("2  safety", BAD), ("3 to 9  the seven labs", GOOD))]).arrange(DOWN, buff=.5).move_to([2.4, -.2, 0])
        for w, m in zip(("the parts", "about safety", "seven drone labs"), c):
            t.at(w, FadeIn(m))

    def p_open_6(self, t):
        self.show([], rt=.1)
        t.at("before you've bought", FadeIn(self.tag("first: this video", (-3.4, 1.0), GOOD, 46)))
        t.at("the best moment", FadeIn(arrow2([-.8, 1.0, 0], [.8, 1.0, 0], WHITE, sw=9, tip=.3)), FadeIn(self.tag("then: the shop", (3.6, 1.0), POWER, 46)))
        t.at("the mistakes", FadeIn(T("some mistakes happen in the shop", 0, -1.1, 46, BAD)))

    def p_open_7(self, t):
        self.show([FadeIn(T("no electronics needed", 0, 2.0, 50, KEY))], rt=.3)
        t.at("what a battery is", FadeIn(self.cell((-3.2, -.2), 1.1)))
        t.at("a motor turns", FadeIn(self.motor((3.2, -.6), 1.4, prop=True)))
        t.at("Every other word", FadeIn(T("the rest is explained on the way", 0, -2.4, 42)))

    def p_open_8(self, t):
        self.show([FadeIn(T("at the end you know", 0, 2.2, 46, GREY_A))], rt=.3)
        self.steps(t, [("every part of the drone", "every part, and what it is for"), ("which part talks", "which part talks to which"), ("what to check", "what to check before you order")], -4.6, 1.0, 1.3, 48)

    # ============================================================ 1 - why such a small one
    def p_small_1(self, t):
        self.show([FadeIn(self.craft_((-3.6, .3)))], rt=.3)
        t.at("build a drone", FadeIn(T("?", 0, .3, 110, KEY)), FadeIn(self.whoop((3.6, .3), 1.2)))

    def craft_(self, at, k=1.3):
        g = VGroup(*[Rectangle(width=1.4, height=.55, color=WHITE, stroke_width=3, fill_color="#2f5fb3", fill_opacity=1).move_to([1.35 * s, 0, 0]) for s in (-1, 1)], RoundedRectangle(width=1.1, height=1.3, corner_radius=.1, color=WHITE, stroke_width=4, fill_color="#c9a24a", fill_opacity=1), Circle(.25, color=WHITE, fill_color=DARK, fill_opacity=1, stroke_width=4).move_to([0, .2, 0]))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def lander(self, at, k=1.0, fire=True):
        g = VGroup()
        if fire:
            g.add(Polygon([-.24, -.42, 0], [.24, -.42, 0], [0, -1.3, 0], stroke_width=0, fill_color=POWER, fill_opacity=.95))
        g.add(Polygon([-.6, .1, 0], [-.45, .75, 0], [.45, .75, 0], [.6, .1, 0], color=WHITE, fill_color="#c9ced8", fill_opacity=1, stroke_width=3), Rectangle(width=1.5, height=.5, color=WHITE, fill_color="#c89b3c", fill_opacity=1, stroke_width=3).move_to([0, -.17, 0]), Line([-.7, -.3, 0], [-1.1, -.95, 0], color=WHITE, stroke_width=5), Line([.7, -.3, 0], [1.1, -.95, 0], color=WHITE, stroke_width=5))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def p_small_2(self, t):
        self.show([FadeIn(self.lander((-5.2, 1.2), 1.0)), FadeIn(self.floor(-2.6, color="#8a93a6"))], rt=.3)
        for w, s, x, y, c in (("feels its motion", "feel", -2.6, 1.6, SENSE), ("works out its attitude", "estimate", .8, 1.6, GOOD), ("one inside the other", "control", 4.3, 1.6, KEY), ("brings it down", "land", 4.3, -.3, POWER)):
            t.at(w, FadeIn(self.block(s, (x, y), c, 2.7, 1.1, 42)))
        t.at("exactly the same chain", FadeIn(self.whoop((-.9, -1.2), 1.0)), FadeIn(T("the same chain", 3.0, -1.85, 40)))

    def p_small_3(self, t):
        d = self.whoop((0, .8), 1.5)
        self.show([FadeIn(d), FadeIn(self.floor())], rt=.3)
        t.at("It's unstable", FadeIn(T("unstable", -4.6, 2.1, 50, BAD)))
        t.at("It falls over", self.crash(d, (0, .8), 2.6, 1.5), rt=1.6)
        t.at("cannot hide", FadeIn(T("a mistake shows at once", -3.4, .5, 40, KEY)))

    def p_small_4(self, t):
        m = self.ingenuity((-3.4, -.9), 1.35)
        self.show([FadeIn(self.floor(color=MARS_)), FadeIn(m)], rt=.3)
        self.rows(t, [("with rotors", "two rotors", WHITE), ("measured its height", "a small laser", BAD), ("a computer", "a computer, alone", KEY)], 3.4, 1.7, 1.1, 46)
        t.at("the same problems as you", FadeIn(T("the same problems as you", 3.0, -1.6, 40, GOOD)))

    def p_small_5(self, t):
        self.show([FadeIn(self.whoop_top((3.8, .3), .5, props=True))], rt=.3)
        b = self.whoop_top((-2.8, 0), 1.25)
        t.at("propellers of five inches", FadeIn(b))
        t.at("more than a thousand", FadeIn(T("> 1000 €", 3.8, 2.2, 48, POWER)))
        t.at("hurt you badly", FadeIn(T("dangerous", 3.8, -2.2, 50, BAD)))

    def p_small_6(self, t):
        self.show([FadeIn(self.whoop_top((-2.2, .1), 1.2))], rt=.3)
        t.at("call it a whoop", FadeIn(T("whoop", 4.0, 1.8, 64, KEY)))
        t.at("a ring of plastic", FadeIn(T("a ring around each", 4.0, .5, 40)))
        r = 1.2 * 1.05
        a, b = np.array([-2.2 - r, .1 - r, 0]), np.array([-2.2 + r, .1 + r, 0])
        t.at("From motor to motor", FadeIn(ok(DoubleArrow(a, b, buff=0, color=GOOD, stroke_width=9, tip_length=.3))))
        t.at("eight centimetres", FadeIn(T("8 cm", 4.0, -1.0, 72, GOOD)))

    def p_small_7(self, t):
        d = self.whoop((-1.5, .4), 1.5)
        self.show([FadeIn(d), FadeIn(ok(Rectangle(width=.5, height=4.6, stroke_width=0, fill_color="#7a6a58", fill_opacity=1).move_to([5.0, .1, 0])))], rt=.3)
        t.at("hits a wall", self.go(d, lambda a: self.whoop((-1.5 + 3.75 * a, .4), 1.5)), rt=.9)
        t.at("the ring touches", FadeIn(T("the ring touches", 0, 2.2, 46, GOOD)))
        t.at("a chair", self.go(d, lambda a: self.whoop((2.25 - 2.5 * a, .4), 1.5, -8 * np.sin(PI * a))), rt=1.0)
        t.at("just a noise", FadeIn(T("a crash is a noise", 0, -2.0, 46, KEY)))

    def p_small_8(self, t):
        self.show([], rt=.1)
        t.at("There's always a price", FadeIn(T("there is always a price", 0, -.6, 50, BAD)))

    def p_small_9(self, t):
        self.show([], rt=.1)
        self.steps(t, [("cannot carry much", "it carries only a few grams"), ("three or four minutes", "3 to 4 minutes per battery"), ("very close together", "everything sits close together")], -5.6, 1.7, 1.3, 50)
        t.at("bad for one sensor", FadeIn(T("one sensor suffers", 0, -2.2, 42, BAD)))

    def p_small_10(self, t):
        self.show([FadeIn(self.whoop((0, 1.5), 1.1))], rt=.3)
        X = (-4.8, -1.6, 1.6, 4.8)
        for w, s, x, c in zip(("Sense", "estimate", "decide", "and push"), ("sense", "estimate", "decide", "push"), X, (SENSE, GOOD, KEY, POWER)):
            t.at(w, FadeIn(self.block(s, (x, -.4), c, 2.6, 1.1, 42)), rt=.5)
        t.at("shows you every mistake", FadeIn(T("cheap, unstable, honest", 0, -2.0, 50)))

    # ============================================================ 2 - one long line
    def p_line_1(self, t):
        p = VGroup(self.person((-4.0, -.3), 1.6), self.cup((-2.6, .5), .6))
        self.show([FadeIn(self.floor(-2.2)), FadeIn(p)], rt=.3)
        t.at("a full cup of tea", p.animate.shift(4.0 * RIGHT), rt=3.0)
        t.at("What happens in", FadeIn(T("what happens inside?", 3.4, 2.4, 44, KEY)))

    def ring_(self, names, colors, R=(4.2, 1.75), o=(0, -.1), w=2.3, h=1.0, size=40):
        """Boxes on a ring, clockwise from the left top."""
        A = np.radians([155, 90, 25, -45, -135][:len(names)])
        P = [np.array([o[0] + R[0] * np.cos(a), o[1] + R[1] * np.sin(a), 0]) for a in A]
        b = [self.block(s, p, c, w, h, size) for s, p, c in zip(names, P, colors)]
        ar = []
        for p, q in zip(P, P[1:] + P[:1]):
            d = (q - p) / np.linalg.norm(q - p)
            f = lambda v: min((w / 2 + .12) / max(abs(v[0]), 1e-6), (h / 2 + .12) / max(abs(v[1]), 1e-6))  # noqa: E731
            ar.append(ok(arrow2(p + f(d) * d, q - f(d) * d, WHITE, sw=7, tip=.25)))
        return b, ar

    def p_line_2(self, t):
        b, a = self.ring_(("ears", "nerve", "brain", "nerve", "legs"), (SENSE, GREY_A, KEY, GREY_A, POWER))
        self.show([], rt=.1)
        for w, m in (("Your ears", [b[0]]), ("A nerve carries", [a[0], b[1]]), ("Your brain decides", [a[1], b[2]]), ("Another nerve", [a[2], b[3]]), ("The muscles pull", [a[3], b[4]]), ("it all starts again", [a[4]])):
            t.at(w, *[FadeIn(x) for x in m], rt=.6)

    def p_line_3(self, t):
        self.show([FadeIn(self.whoop((-3.6, .2), 1.4))], rt=.3)
        self.rows(t, [("There are senses", "senses", SENSE), ("there's a brain", "a brain", KEY), ("there are nerves", "nerves", GREY_A), ("there are muscles", "muscles", POWER), ("And there's blood", "blood: the battery", BAD)], 3.2, 2.0, 1.0, 50)

    def p_line_4(self, t):
        self.show([FadeIn(self.whoop((-4.6, 1.5), .8, -14)), FadeIn(arrow2([-2.1, 1.9, 0], [-3.1, 1.9, 0], SENSE, sw=11, tip=.3))], rt=.3)
        b, a = self.chain_(("sensor", "chip", "your code", "wire", "motors"), -.5, (SENSE, GREY_A, KEY, GREY_A, POWER))
        for i, w in enumerate(("feels the turn", "reads the number", "four new commands", "through a wire", "change their speed")):
            t.at(w, FadeIn(b[i]), *([FadeIn(a[i - 1])] if i else []), rt=.6)
        t.at("comes back", FadeIn(self.whoop((4.6, 1.5), .8)), FadeIn(self.tick((2.6, 1.6), 1.0)))

    def chain_(self, names, y, colors, w=2.4, h=1.1, size=34, x0=-5.4, x1=5.4):
        X = np.linspace(x0, x1, len(names))
        return ([self.block(s, (x, y), c, w, h, size) for s, x, c in zip(names, X, colors)],
                [ok(arrow2([p + w / 2 + .04, y, 0], [q - w / 2 - .04, y, 0], WHITE, sw=7, tip=.2)) for p, q in zip(X, X[1:])])

    def p_line_5(self, t):
        self.show([FadeIn(T("1000 times per second", 0, 2.1, 54, SENSE))], rt=.3)
        t.at("one millisecond", FadeIn(T("1 millisecond for one loop", 0, .9, 48, KEY)))
        t.at("While you blink", FadeIn(self.eye_((-4.4, -1.2), 1.1)))
        t.at("more than a hundred", FadeIn(ok(VGroup(*[Rectangle(width=.1, height=.5, stroke_width=0, fill_color=KEY, fill_opacity=1).move_to([-2.4 + .17 * (i % 50), -.55 - .65 * (i // 50), 0]) for i in range(100)]))), FadeIn(T("more than 100 loops", 1.8, -2.1, 42)))

    def p_line_6(self, t):
        b, a = self.chain_(("sensor", "chip", "your code", "wire", "motors"), .9, (SENSE, GREY_A, KEY, GREY_A, POWER))
        self.show([FadeIn(VGroup(*b, *a))], rt=.3)
        t.at("one wire to one motor", FadeIn(self.cross_((2.7, .9), 2.2)))
        t.at("What would the drone", FadeIn(T("what would the drone do?", 0, -1.2, 52, KEY)))

    def p_line_7(self, t):
        d = self.whoop((-1.0, .9), 1.4)
        self.show([FadeIn(d), FadeIn(self.floor())], rt=.2)
        t.at("tip over", self.crash(d, (-1.0, .9), 1.0, 1.4), rt=1.5)
        t.at("Three good motors", FadeIn(T("3 good motors are not enough", 0, 2.3, 44, BAD)))
        t.at("its weakest piece", FadeIn(T("so: every part counts", 0, .9, 44, KEY)))

    def p_line_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Senses", "senses", SENSE), ("brain", "brain", KEY), ("nerves", "nerves", GREY_A), ("muscles", "muscles", POWER), ("and blood", "blood", BAD)], -3.4, 2.1, 1.0, 54, rt=.3)
        t.at("which of these it is", FadeIn(self.palm((3.2, -.9), 1.1)), FadeIn(self.motor((2.9, -.2), .8)), FadeIn(T("what are you?", 3.0, 1.7, 48, KEY)))

    # ============================================================ 3 - one board, five jobs
    def p_brain_1(self, t):
        self.show([FadeIn(self.board((-2.9, -.1), 1.25, on=()))], rt=.3)
        t.at("about five grams", FadeIn(T("5 g", 3.6, 1.8, 64, KEY)))
        t.at("the flight controller", FadeIn(T("flight controller", 3.6, .5, 48)))
        t.at("five different things", FadeIn(self.board((-2.9, -.1), 1.25)), FadeIn(T("5 things on it", 3.6, -.8, 48, GOOD)))

    def on_board(self, *on):
        self.show([FadeIn(self.board((-4.1, -.1), 1.05, on=on, names=True))], rt=.2)

    def p_brain_2(self, t):
        self.on_board("mcu")
        t.at("The chip has a long name", FadeIn(self.chip((2.6, 1.3), "STM32F405", 4.4, 1.5, KEY, 52, 8)))
        t.at("your code lives", FadeIn(T("your code lives here", 2.6, -.5, 44)))
        t.at("one hundred and sixty eight", FadeIn(T("168 million steps per second", 2.4, -1.8, 42, KEY)))

    def p_brain_3(self, t):
        self.on_board("mcu")
        ph = self.phone((4.9, .3), .95)
        t.at("Compared to your phone", FadeIn(ph))
        t.at("No messages", FadeIn(self.cross_((4.9, .4), 2.0)), FadeIn(T("nothing else", 1.3, 1.7, 46, GOOD)), rt=.6)
        t.at("When it's time", FadeIn(T("always on time", 1.3, .5, 46, GOOD)))
        t.at("with decimal numbers", FadeIn(T("decimals in hardware", 1.0, -.7, 36, KEY)))
        t.at("For a filter", FadeIn(tex(r"3.14 \times 2.72", size=60, color=KEY).move_to([1.0, -1.8, 0])))

    def p_brain_4(self, t):
        self.on_board("imu")
        t.at("called the I M U", FadeIn(T("IMU", 2.6, 2.1, 66, SENSE)))
        t.at("inertial measurement unit", FadeIn(T("inertial measurement unit", 2.6, 1.2, 38, GREY_A)))
        t.at("Three gyros", FadeIn(T("3 gyros: how fast it turns", 2.6, -.2, 40, KEY)))
        t.at("three accelerometers", FadeIn(T("3 accelerometers: the push", 2.6, -1.4, 40, POWER)))

    def p_brain_5(self, t):
        self.on_board("log")
        t.at("eight megabytes", FadeIn(T("8 megabytes", 2.8, 2.0, 54, "#c792ea")))
        t.at("there's no cable", FadeIn(self.whoop((.9, .3), .75)), FadeIn(T("in flight: write", 4.5, .3, 38)))
        t.at("you read it afterwards", FadeIn(self.laptop((2.6, -1.6), .68, ("your flight",), "#c792ea", 38)))

    def p_brain_6(self, t):
        self.on_board("rx")
        r = self.remote((4.0, -.4), 1.1)
        t.at("remote control", FadeIn(r))
        t.at("already on the board", FadeIn(T("already there", 1.0, 2.1, 46, GOOD)))
        waves = VGroup(*[Arc(.5 + .4 * j, 150 * DEGREES, 60 * DEGREES, color=GOOD, stroke_width=7, arc_center=[1.9, 1.0, 0]) for j in range(3)])
        t.at("don't have to solder", FadeIn(ok(waves)))

    def p_brain_7(self, t):
        self.on_board("esc")
        t.at("It's called the E S C", FadeIn(T("ESC", 2.6, 2.1, 66, POWER)))
        t.at("electronic speed controller", FadeIn(T("electronic speed controller", 2.6, 1.2, 38, GREY_A)))
        t.at("The brain only whispers", FadeIn(self.block("a bit more", (.7, -.6), KEY, 2.4, 1.0, 36)))
        t.at("into real power", FadeIn(arrow2([2.1, -.6, 0], [3.2, -.6, 0], POWER, sw=22, tip=.4)), FadeIn(self.motor((4.4, -.7), 1.1, prop=True)))

    def p_brain_8(self, t):
        self.show([], rt=.1)

    def p_brain_9(self, t):
        self.show([FadeIn(T("no", 0, 2.0, 80, GOOD))], rt=.3)
        c = np.array([-3.6, -.4, 0])
        coils = lambda a: ok(VGroup(Circle(1.5, color=GREY_B, stroke_width=6).move_to(c), *[Dot(c + 1.05 * np.array([np.cos(j * TAU / 6), np.sin(j * TAU / 6), 0]), radius=.27, color=POWER if j == int(11.99 * a) % 6 else GREY_D) for j in range(6)]))  # noqa: E731
        m = coils(0)
        t.at("switch its coils", FadeIn(m), rt=.4)
        t.do(self.go(m, coils), rt=2.4)
        t.at("a science of its own", FadeIn(T("a science of its own", 2.9, .2, 46)))
        t.at("keeps the software", FadeIn(T("its software stays", 2.9, -1.2, 50, KEY)))

    def bits(self, x0=-5.6, y=.6, on=0):
        g = VGroup()
        for i in range(16):
            c = KEY if i < 11 else ("#c792ea" if i == 11 else GOOD)
            g.add(Rectangle(width=.62, height=.95, color=c if on > (0 if i < 11 else 1 if i == 11 else 2) else GREY_D, stroke_width=6, fill_color=DARK, fill_opacity=1).move_to([x0 + .74 * i, y, 0]))
        return ok(g)

    def p_brain_10(self, t):
        self.show([FadeIn(T("DShot", 0, 2.2, 60, KEY))], rt=.3)
        b = [self.bits(on=k) for k in range(4)]
        t.at("sixteen bits", FadeIn(b[0]))
        t.at("Eleven of them", FadeIn(b[1]), FadeIn(T("how strong", -1.9, -.5, 44, KEY)))
        t.at("a small question", FadeIn(b[2]), FadeIn(T("?", 2.54, -.5, 54, "#c792ea")))
        t.at("a checksum", FadeIn(b[3]), FadeIn(T("checksum", 4.6, -.5, 40, GOOD)))
        t.at("better thrown away", FadeIn(T("damaged? throw it away", 0, -2.0, 48, BAD)))

    def p_brain_11(self, t):
        self.show([], rt=.1)
        t.at("A zero doesn't mean", FadeIn(T("0", -3.6, .5, 150, KEY)))
        t.at("turn very slowly", FadeIn(T("very slowly", 2.4, 1.5, 54, GREY_B)), rt=.6)
        t.at("It means, off", FadeIn(self.cross_((2.4, 1.5), 1.6)), FadeIn(T("off", 2.4, -.2, 84, BAD)))
        t.at("The motor is disarmed", FadeIn(T("disarmed", 2.4, -1.6, 50, GOOD)))

    def p_brain_12(self, t):
        self.show([FadeIn(self.board((-3.4, -.1), 1.25, names=True))], rt=.3)
        t.at("Your code runs", FadeIn(self.tag("brain: your code", (3.3, 1.0), KEY, 44)))
        t.at("The software in", FadeIn(self.tag("ESC: stays as it is", (3.3, -.9), POWER, 44)))

    # ============================================================ 4 - four muscles and some blood
    def p_muscle_1(self, t):
        self.show([FadeIn(self.motor((-3.6, -.2), 2.3))], rt=.3)
        t.at("one one oh two", FadeIn(T("1102", 3.0, 1.9, 90, KEY)))
        t.at("Eleven millimetres", FadeIn(T("11 mm wide", 3.0, .3, 52)))
        t.at("Two millimetres", FadeIn(T("2 mm high", 3.0, -.8, 52)))
        t.at("a small coin", FadeIn(ok(Circle(.55, color="#b5703a", fill_color="#b5703a", fill_opacity=1).move_to([1.5, -2.2, 0]))), FadeIn(T("a small coin", 4.0, -2.2, 42, GREY_A)))

    def p_muscle_2(self, t):
        self.show([FadeIn(self.motor((-3.6, -.3), 2.0))], rt=.3)
        t.at("called K V", FadeIn(T("KV", 3.0, 1.6, 100, POWER)))
        t.at("for each volt", FadeIn(T("turns per minute, for each volt", 2.9, -.1, 36)))
        t.at("no propeller", FadeIn(T("without a propeller", 2.9, -1.1, 40, GREY_A)))

    def p_muscle_3(self, t):
        self.show([], rt=.1)
        t.at("fourteen thousand", FadeIn(tex(r"14\,000", size=84, color=POWER).move_to([-4.3, 1.4, 0])))
        t.at("three point eight", FadeIn(tex(r"\times\ 3.8\ \mathrm{V}", size=84, color=GOOD).move_to([-1.0, 1.4, 0])))
        t.at("fifty three thousand", FadeIn(tex(r"\approx 53\,000", size=84, color=KEY).move_to([3.2, 1.4, 0])), FadeIn(T("turns per minute", 3.4, .4, 40, GREY_A)))
        m = self.blades((-2.6, -1.4), 1.1)
        t.at("nine hundred turns", FadeIn(m), FadeIn(T("900 per second", 2.4, -1.4, 56, KEY)), rt=.5)
        t.do(Rotate(m, 10 * TAU, about_point=np.array([-2.6, -1.4, 0]), rate_func=linear), rt=1.8)

    def p_muscle_4(self, t):
        self.show([FadeIn(self.motor((-3.2, .3), 1.7)), FadeIn(self.motor((3.2, .3), 1.7))], rt=.3)
        t.at("with fourteen thousand", FadeIn(T("14 000", -3.2, -1.6, 56, SENSE)))
        t.at("more than twenty thousand", FadeIn(T("20 000 and more", 3.2, -1.6, 50, POWER)))
        t.at("Does it matter", FadeIn(T("the same?", 0, .3, 40, KEY)))

    def p_muscle_5(self, t):
        self.show([], rt=.1)
        t.at("two battery cells", FadeIn(self.cell((-5.0, 1.6), .6)), FadeIn(self.cell((-5.0, .7), .6)), FadeIn(T("14 000", -1.5, 1.2, 60, SENSE)))
        t.at("one single cell", FadeIn(self.cell((-5.0, -1.0), .6)))
        t.at("twenty one thousand", FadeIn(T("21 000", -1.5, -1.0, 60, POWER)))
        d = self.whoop((3.9, .8), 1.0)
        t.at("too weak to climb", FadeIn(d), FadeIn(self.floor(-1.6, 2.0, 6.3)), FadeIn(T("too weak?", 4.1, 2.2, 44, BAD)), rt=.4)
        t.do(self.go(d, lambda a: self.whoop((3.9, .8 - 1.85 * a), 1.0)), rt=1.2)
        t.at("before you pay", FadeIn(self.tag("check it before you pay", (0, -2.5), KEY, 42)))

    def p_muscle_6(self, t):
        self.show([FadeIn(self.blades((-3.4, 0), 1.9))], rt=.3)
        t.at("forty five millimetres", FadeIn(T("45 mm", 3.0, 1.7, 72, KEY)))
        t.at("more than one set", *[FadeIn(self.blades((1.4 + 1.6 * i, -.1), .65, GREY_A, 25 * i)) for i in range(3)])
        t.at("part of the plan", FadeIn(T("breaking some is part of the plan", 2.0, -2.2, 36, GOOD)))

    def p_muscle_7(self, t):
        self.show([FadeIn(self.whoop_top((-3.6, 0), 1.0))], rt=.3)
        t.at("two turn to the right", FadeIn(T("2 to the left", 3.0, 2.0, 46, POWER)), FadeIn(T("2 to the right", 3.0, 1.1, 46, SENSE)))
        m = self.motor((3.0, -1.7), 1.0, prop=True)
        t.at("on the wrong motor", FadeIn(m))
        t.at("up instead of down", *[FadeIn(arrow2([3.0 + x, -.5, 0], [3.0 + x, .4, 0], BAD, sw=9, tip=.25)) for x in (-1.2, 0, 1.2)], FadeIn(T("wrong", 5.4, -1.2, 46, BAD)))
        t.at("can find this mistake", FadeIn(T("remember this one", -3.6, -2.7, 40, KEY)))

    def p_muscle_8(self, t):
        self.show([FadeIn(self.cell((-3.6, .4), 1.4))], rt=.3)
        t.at("five hundred and eighty", FadeIn(T("580 mAh", 3.2, 1.6, 68, KEY)))
        t.at("You buy four", *[FadeIn(self.cell((1.2 + 3.1 * (i % 2), -.3 - 1.4 * (i // 2)), .7)) for i in range(4)])

    def p_muscle_9(self, t):
        self.show([], rt=.1)
        t.at("in four minutes", FadeIn(T("empty in 4 minutes", -3.3, 1.8, 46)))
        t.at("almost nine amperes", FadeIn(tex(r"\frac{0.58\ \mathrm{A\,h}}{4\ \mathrm{min}} \approx 9\ \mathrm{A}", size=70, color=KEY).move_to([-3.3, 0, 0])))
        t.at("Your phone charger", FadeIn(self.bar(2.6, -1.8, 2.5 * .4, GREY_A, "charger", "2 to 3 A", 1.3)), FadeIn(self.bar(5.2, -1.8, 8.7 * .4, BAD, "drone", "9 A", 1.3)))
        t.at("a whole chapter", FadeIn(T("its own chapter: next video", -3.0, -2.2, 38, GOOD)))

    def p_muscle_10(self, t):
        self.show([FadeIn(self.whoop((-2.6, .5), 1.6))], rt=.3)
        t.at("thirty grams", FadeIn(T("30 g without", 4.2, 2.0, 42)))
        t.at("about fifty with it", FadeIn(T("50 g with it", 4.2, 1.1, 42, KEY)))
        t.at("the centre of mass", FadeIn(Dot([-2.6, .1, 0], radius=.17, color=BAD)), FadeIn(T("centre of mass", -2.6, -1.4, 42, BAD)))
        t.at("slides forward", FadeIn(arrow2([-1.5, -.65, 0], [.1, -.65, 0], BAD, sw=10, tip=.28)))
        t.at("work harder", FadeIn(T("front motors work harder", 2.9, -2.3, 40, POWER)))

    def p_muscle_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("A motor has a size", "motor: a size and a KV", POWER), ("fit to the battery", "the KV fits the battery", KEY), ("Two propellers turn left", "2 left, 2 right", SENSE), ("empty after a few minutes", "the battery: small, strong, soon empty", GOOD)], 0, 1.8, 1.25, 48)

    # ============================================================ 5 - three more senses
    def p_senses_1(self, t):
        d = self.whoop((-2.8, .4), 1.4)
        self.show([FadeIn(d), FadeIn(self.floor())], rt=.3)
        t.at("closed eyes", FadeIn(T("eyes closed", 3.6, 1.9, 48, BAD)))
        t.at("feels every movement", self.go(d, lambda a: self.whoop((-2.8 + .4 * np.sin(TAU * a), .4), 1.4, 12 * np.sin(2 * TAU * a))), rt=1.8)
        t.at("three more senses", FadeIn(T("+ 3 senses", 3.6, .5, 56, GOOD)))
        t.at("a different question", FadeIn(T("3 questions", 3.6, -.8, 48, KEY)))

    def p_senses_2(self, t):
        d = self.whoop_top((-3.2, -.2), .9)
        self.show([FadeIn(d), FadeIn(T("where is north?", -3.2, 2.3, 50, KEY))], rt=.3)
        t.at("Gravity tells", FadeIn(T("gravity: down", 3.4, 1.9, 44, GOOD)))
        t.at("You can turn on", self.go(d, lambda a: self.whoop_top((-3.2, -.2), .9, 200 * a)), rt=2.2)
        t.at("a magnetometer", FadeIn(self.chip((3.4, .3), "magnetometer", 3.6, 1.2, SENSE, 40, 4)))
        t.at("an electronic compass", FadeIn(T("a compass", 3.4, -1.1, 46)))
        t.at("a cup of coffee", FadeIn(self.cup((3.4, -2.2), .6, tea="#3b2414")))

    def p_senses_3(self, t):
        self.show([FadeIn(self.chip((0, -.2), "compass", 2.6, 1.1, SENSE, 42, 4))], rt=.3)
        t.at("all magnetic fields", FadeIn(T("hears all fields together", 0, 2.2, 46)))
        t.at("The field of the Earth", FadeIn(arrow2([-5.4, -.2, 0], [-1.6, -.2, 0], GOOD, sw=12, tip=.35)), FadeIn(T("Earth", -4.6, .5, 42, GOOD)))
        t.at("a wire with a current", FadeIn(ok(VGroup(Line([4.8, 1.8, 0], [4.8, -2.4, 0], color=BAD, stroke_width=14), *[Circle(r, color=BAD, stroke_width=5).move_to([4.8, -.3, 0]) for r in (.6, 1.1, 1.6)]))))
        t.at("so does a motor", FadeIn(self.motor((0, -2.2), .8)), rt=.6)

    def p_senses_4(self, t):
        self.show([], rt=.1)
        t.at("On a satellite", FadeIn(self.craft_((-4.0, 1.3), .9)), rt=.6)
        t.at("a long arm", FadeIn(ok(Line([-3.4, 1.3, 0], [4.2, 1.3, 0], color=GREY_B, stroke_width=9))), FadeIn(ok(Square(.5, color=SENSE, fill_color=DARK, fill_opacity=1, stroke_width=6).move_to([4.4, 1.3, 0]))))
        t.at("a few centimetres", FadeIn(self.whoop((-1.6, -1.3), 1.0)), FadeIn(T("a few cm", 1.9, -1.3, 46, BAD)))
        t.at("what can we do", FadeIn(T("?", 4.6, -1.3, 90, KEY)))

    def p_senses_5(self, t):
        self.show([], rt=.1)
        g, P = self.chart((-6.0, -2.0), 5.2, 3.6, (0, 4), (0, 1.1), "distance", "field")
        x = np.linspace(.98, 4, 60)
        t.at("weaker very quickly", FadeIn(g), Create(self.curve(P, x, x ** -3., BAD)), rt=1.2)
        t.at("eight times weaker", FadeIn(Dot(P(1, 1), radius=.12)), FadeIn(Dot(P(2, 1 / 8), radius=.12)), FadeIn(T("2 × as far: 8 × weaker", 3.2, 2.0, 40, KEY)))
        t.at("on top", FadeIn(self.whoop((3.2, -.6), 1.3)), FadeIn(ok(VGroup(Line([3.2, .15, 0], [3.2, .75, 0], color=GREY_B, stroke_width=9), Square(.35, color=SENSE, fill_color=DARK, fill_opacity=1, stroke_width=6).move_to([3.2, .85, 0])))))
        t.at("with the battery fitted", FadeIn(T("calibrate with the battery in", 3.0, -2.2, 36, GOOD)))

    def p_senses_6(self, t):
        d = self.whoop((-3.2, 1.2), 1.1, eye=True)
        self.show([FadeIn(d), FadeIn(self.floor()), FadeIn(T("how high am I?", 3.2, 2.2, 48, KEY))], rt=.3)
        t.at("a tiny laser", FadeIn(self.beam((-2.4, 1.0), 3.35, 6)))
        t.at("to the floor and back", FadeIn(arrow2([-3.0, .5, 0], [-3.0, -2.2, 0], WHITE, sw=8, tip=.25)), FadeIn(arrow2([-1.7, -2.2, 0], [-1.7, .5, 0], WHITE, sw=8, tip=.25)))
        t.at("safe for the eyes", FadeIn(T("safe for the eyes", 3.2, .7, 42, GOOD)))
        t.at("about two metres", FadeIn(T("8 cm to 2 m", 3.2, -.7, 56, KEY)))

    def p_senses_7(self, t):
        self.show([FadeIn(self.whoop((-4.2, 1.4), .8, eye=True)), FadeIn(self.floor(-1.9, -6.5, -2.0)), FadeIn(ok(DoubleArrow([-4.2, .85, 0], [-4.2, -1.8, 0], buff=0, color=WHITE, stroke_width=8, tip_length=.25))), FadeIn(T("1 m", -3.4, -.4, 44))], rt=.3)
        t.at("less than seven", FadeIn(T("7 ns", 2.4, 1.7, 84, KEY)), FadeIn(T("seven billionths of a second", 2.4, .7, 38, GREY_A)))
        t.at("only thirty centimetres", FadeIn(ok(Line([-.2, -.6, 0], [5.0, -.6, 0], color=BAD, stroke_width=12))), FadeIn(T("light in 1 ns: 30 cm", 2.4, -1.2, 42)))
        t.at("a grain of rice", FadeIn(ok(Ellipse(width=.75, height=.28, stroke_width=0, fill_color="#efe9da", fill_opacity=1).move_to([.4, -2.4, 0]))), FadeIn(T("the size of rice", 3.2, -2.4, 40)))

    def ground_dots(self, s, x0=-5.6, x1=-.4, y=-2.1):
        r = np.random.default_rng(3).uniform(size=(26, 3))
        w = x1 - x0
        return ok(VGroup(*[Dot([x0 + (a * w + s) % w, y + .5 * b, 0], radius=.05 + .06 * c, color="#b9a27a") for a, b, c in r]))

    def p_senses_8(self, t):
        self.show([FadeIn(self.whoop((-3.0, 1.2), 1.1, eye=True)), FadeIn(T("am I sliding away?", 3.2, 2.2, 44, KEY))], rt=.3)
        m = self.ground_dots(0)
        t.at("a small camera", FadeIn(m), FadeIn(self.beam((-2.3, 1.0), 2.6, 25, SENSE, .2)))
        t.at("the pattern of the floor", self.go(m, lambda a: self.ground_dots(-2.4 * a)), rt=2.4)
        t.at("moves to the back", FadeIn(arrow2([4.4, .3, 0], [2.0, .3, 0], "#b9a27a", sw=10, tip=.3)), FadeIn(T("floor: back", 3.2, .9, 40, "#b9a27a")))
        t.at("flying forward", FadeIn(arrow2([2.0, -1.4, 0], [4.4, -1.4, 0], GOOD, sw=10, tip=.3)), FadeIn(T("drone: forward", 3.2, -.8, 40, GOOD)))

    def window_(self, a):
        near, far = VGroup(), Polygon([-1.6 - .25 * a, -.3, 0], [.4 - .25 * a, 1.5, 0], [2.4 - .25 * a, -.3, 0], stroke_width=0, fill_color="#6d7d96", fill_opacity=1)
        for j in range(3):
            x = -3.6 + (3.0 * j - 9.0 * a + 18) % 7.2 + .4
            near.add(Line([x, -1.6, 0], [x, -.5, 0], color="#8a5a2b", stroke_width=14), Circle(.42, stroke_width=0, fill_color="#5b8c5a", fill_opacity=1).move_to([x, -.2, 0]))
        return ok(VGroup(far, Line([-3.8, -1.6, 0], [4.0, -1.6, 0], color="#5b8c5a", stroke_width=8), near, RoundedRectangle(width=9.0, height=4.2, corner_radius=.4, color=WHITE, stroke_width=14).move_to([0, .1, 0])))

    def p_senses_9(self, t):
        w = self.window_(0)
        self.show([FadeIn(w)], rt=.3)
        t.at("race past", self.go(w, self.window_), rt=3.2)
        t.at("what does the camera", FadeIn(T("what must the camera know?", 0, -2.6, 48, KEY)))

    def p_senses_10(self, t):
        self.show([], rt=.1)
        t.at("The height", FadeIn(T("the height", 0, 2.2, 60, KEY)), rt=.6)
        t.at("near the floor", FadeIn(self.whoop((-3.6, -1.0), .8, eye=True)), FadeIn(arrow2([-2.0, -1.0, 0], [-1.0, -1.0, 0], GOOD, sw=9, tip=.25)), FadeIn(self.floor(-1.9)), FadeIn(T("low, slow", -3.6, -.2, 38)))
        t.at("a fast flight", FadeIn(self.whoop((1.6, 1.0), .8, eye=True)), FadeIn(arrow2([3.2, 1.0, 0], [6.0, 1.0, 0], GOOD, sw=9, tip=.25)), FadeIn(T("high, fast", 4.6, .4, 38)))
        t.at("belong together", FadeIn(T("camera + laser: one part, 2 g", 0, -2.6, 42, SENSE)))

    def p_senses_11(self, t):
        self.show([FadeIn(T("two small wishes", 0, 2.2, 48, KEY))], rt=.3)
        sun = VGroup(Circle(.5, stroke_width=0, fill_color=KEY, fill_opacity=1), *[Line(.7 * np.array([np.cos(a), np.sin(a), 0]), 1.0 * np.array([np.cos(a), np.sin(a), 0]), color=KEY, stroke_width=8) for a in np.arange(0, TAU, TAU / 8)]).move_to([-3.4, .5, 0])
        t.at("It needs light", FadeIn(ok(sun)), FadeIn(T("60 lux", -3.4, -1.2, 56)))
        t.at("two centimetres", FadeIn(self.floor(-1.2, 1.0, 6.2, "#7a4b62")), FadeIn(self.whoop((3.6, .3), 1.2, eye=True)), FadeIn(T("2 cm", 5.4, -.65, 44, GOOD)))
        t.at("on the carpet", FadeIn(T("not on the carpet", 3.6, -2.0, 42, BAD)))

    def p_senses_12(self, t):
        self.show([], rt=.1)
        self.rows(t, [("where north is", "compass: north, and every wire", SENSE), ("The laser knows", "laser: the height", BAD), ("sees you slide", "camera: sliding, with the height", GOOD)], 0, 1.4, 1.4, 50)

    # ============================================================ 6 - the wire to your hand
    def p_hand_1(self, t):
        self.show([FadeIn(self.remote((-3.2, -.2), 1.6))], rt=.3)
        t.at("fly on its own", FadeIn(self.whoop((3.8, 1.2), 1.0)))
        t.at("save this money", FadeIn(T("save the money?", 3.8, -.5, 44, GREY_A)))
        t.at("Please don't", FadeIn(self.cross_((3.8, -.5), 1.6)), FadeIn(T("please don't", 3.8, -1.7, 50, BAD)))

    def p_hand_2(self, t):
        r = self.remote((-3.2, -.2), 1.6)
        self.show([FadeIn(r)], rt=.3)
        t.at("the kill switch", FadeIn(T("kill switch", 3.4, 2.0, 56, BAD)))
        d = self.whoop((3.4, .4), 1.1)
        t.at("When you flip it", FadeOut(r), FadeIn(self.remote((-3.2, -.2), 1.6, kill=True)), FadeIn(d), rt=.4)
        t.at("all four motors stop", FadeOut(d), FadeIn(self.whoop((3.4, .4), 1.1, spin=False)), rt=.4)
        t.at("No kill switch", FadeIn(T("no kill switch, no test", 3.0, -1.6, 44, KEY)))

    def p_hand_3(self, t):
        self.show([FadeIn(self.block("your code", (-3.6, .8), KEY, 3.4, 1.4, 48))], rt=.3)
        t.at("a switch in a human", FadeIn(self.palm((3.0, -.6), 1.0)), FadeIn(self.remote((2.8, .4), .75)))
        t.at("a human hand", FadeIn(T("why a hand, too?", 0, -2.3, 48, BAD)), rt=.6)

    def p_hand_4(self, t):
        self.show([FadeIn(self.block("your code", (-3.6, 1.0), KEY, 3.4, 1.4, 48))], rt=.3)
        t.at("what we're testing", FadeIn(T("under test", -3.6, -.2, 42, BAD)))
        t.at("doesn't depend", FadeIn(T("the stop: a separate way", 2.9, 2.0, 40, GOOD)))
        t.at("a red button", FadeIn(ok(VGroup(RoundedRectangle(width=2.2, height=.7, corner_radius=.1, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to([2.9, -1.2, 0]), RoundedRectangle(width=1.4, height=.6, corner_radius=.25, stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([2.9, -.65, 0])))), FadeIn(self.finger((2.9, -.3), .75)))

    def p_hand_5(self, t):
        self.show([FadeIn(self.remote((-4.2, .2), 1.05)), FadeIn(self.board((4.4, .1), .75, on=("rx",)))], rt=.3)
        t.at("express long range", FadeIn(T("ELRS", 0, 2.2, 60, GOOD)))
        t.at("called binding", FadeIn(ok(DoubleArrow([-1.9, .2, 0], [2.6, .2, 0], buff=0, color=GOOD, stroke_width=9, tip_length=.3))), FadeIn(T("binding", .3, .8, 46)))
        t.at("same major version", FadeIn(T("the same version", 0, -1.4, 44, KEY)))
        t.at("the same region", FadeIn(T("the same region", 0, -2.2, 44, KEY)))

    def p_hand_6(self, t):
        self.show([], rt=.1)
        t.at("E U and L B T", FadeIn(self.tag("EU  LBT", (0, 1.9), GOOD, 60)))
        t.at("The radio first listens", FadeIn(self.block("1  listen", (-3.0, 0), SENSE, 3.4, 1.2, 46)))
        t.at("then it talks", FadeIn(self.block("2  talk", (3.0, 0), KEY, 3.4, 1.2, 46)), FadeIn(arrow2([-1.1, 0, 0], [1.1, 0, 0], WHITE, sw=8, tip=.28)), rt=.6)
        t.at("one hundred milliwatts", FadeIn(T("below 100 mW", 0, -1.4, 46)))
        t.at("you aren't allowed", FadeIn(T("other regions: not allowed here", 0, -2.4, 42, BAD)))

    def p_hand_7(self, t):
        self.show([FadeIn(self.remote((-3.4, -.1), 1.5))], rt=.3)
        t.at("to stop it", FadeIn(T("it is there to stop", 3.2, 1.5, 48, BAD)))
        t.at("the European version", FadeIn(T("the European version", 3.2, .2, 44, GOOD)))
        t.at("under your finger", FadeIn(self.finger((-1.45, 1.95), .4, 25)), FadeIn(T("finger on the switch", 3.2, -1.1, 44, KEY)))

    # ============================================================ 7 - before you press buy
    def p_shop_1(self, t):
        g = VGroup(*[self.tag(s, p, GREY_A, 40) for s, p in PARTS])
        self.show([FadeIn(g)], rt=.4)
        t.at("three hundred and seventy five", FadeIn(self.tag("about 375 €, plus shipping", (0, -.1), KEY, 50)))
        t.at("a German shop", FadeIn(T("shop, link and price for every part", 0, -2.6, 40, GOOD)))

    def p_shop_2(self, t):
        self.show([FadeIn(T("prices: December 2026", 0, 2.1, 46, GREY_A))], rt=.3)
        t.at("from a search engine", FadeIn(T("they can be wrong today", 0, 1.1, 46, BAD)))
        for w, s, x, c in (("The price", "the price", -4.2, KEY), ("the stock", "the stock", 0, SENSE), ("the exact version", "the version", 4.2, GOOD)):
            t.at(w, FadeIn(self.block(s, (x, -.9), c, 3.5, 1.3, 44)), rt=.6)

    def p_shop_3(self, t):
        self.show([FadeIn(T("the version", 0, 2.0, 60, KEY))], rt=.3)
        t.at("the five points", *[FadeIn(self.tag(str(i), (-4 + 2 * (i - 1), .2), KEY, 60)) for i in range(1, 6)])
        t.at("tick them off", *[FadeIn(self.tick((-4 + 2 * i, -1.3), 1.2)) for i in range(5)])

    def point(self, n, s):
        return [FadeIn(self.tag(str(n), (-5.7, 2.1), KEY, 54)), FadeIn(txt(s, 46, KEY).move_to([-4.9, 2.1, 0], aligned_edge=LEFT))]

    def p_shop_4(self, t):
        self.show(self.point(1, "the motion sensor"), rt=.3)
        t.at("two different sensors", FadeIn(self.board((-4.0, -.7), .85, on=("imu",))))
        t.at("four two six eight eight", FadeIn(self.chip((2.6, .6), "42688", 3.2, 1.2, GOOD, 50, 6)), FadeIn(self.tick((5.4, .6), 1.4)))
        t.at("M P U six thousand", FadeIn(self.chip((2.6, -1.0), "MPU6000", 3.2, 1.2, BAD, 50, 6)), FadeIn(self.cross_((5.4, -1.0), 1.4)))
        t.at("with a radio receiver", FadeIn(self.tag("with receiver", (2.6, -2.5), GOOD, 44)))
        t.at("Take it with", FadeIn(self.tick((5.4, -2.4), 1.2)))

    def p_shop_5(self, t):
        self.show(self.point(2, "the KV, and the shaft"), rt=.3)
        t.at("You know this trap", FadeIn(self.motor((-3.4, -.9), 1.9)))
        t.at("one and a half millimetres", FadeIn(T("1.5 mm", -1.2, .6, 50, KEY)))
        t.at("a hole of the", FadeIn(self.blades((3.6, -.6), 1.6)), FadeIn(ok(Circle(.12, color=BLACK, fill_color=BLACK, fill_opacity=1).move_to([3.6, -.6, 0]))), FadeIn(T("the same: 1.5 mm", 3.6, -2.5, 40, KEY)))

    def p_shop_6(self, t):
        self.show(self.point(3, "five volts for laser and camera"), rt=.3)
        t.at("about five volts", FadeIn(self.block("laser + camera", (4.2, 0), SENSE, 3.8, 1.3, 42)), FadeIn(T("wants 5 V", 4.2, -1.2, 44, SENSE)))
        t.at("four and a half", FadeIn(self.cell((-5.0, 0), .8)), FadeIn(T("< 4.5 V", -5.0, -1.2, 44, BAD)))
        t.at("the board has to", FadeIn(self.board((-.6, -.1), .55, on=("esc",))), FadeIn(arrow2([-2.8, 0, 0], [-1.8, 0, 0], WHITE, sw=8, tip=.25)), FadeIn(arrow2([.6, 0, 0], [2.1, 0, 0], WHITE, sw=8, tip=.25)))
        t.at("find a place", FadeIn(self.tag("a pin with 5 V?", (-.6, -2.2), KEY, 44)))

    def p_shop_7(self, t):
        self.show(self.point(4, "the radio"), rt=.3)
        t.at("on both sides", FadeIn(self.tag("EU LBT", (-3.6, .7), GOOD, 46)), FadeIn(self.tag("EU LBT", (-.8, .7), GOOD, 46)))
        t.at("point five", FadeIn(self.tag("5", (1.4, 2.1), KEY, 54)), FadeIn(txt("the charger", 46, KEY).move_to([2.1, 2.1, 0], aligned_edge=LEFT)))
        t.at("L I H V", FadeIn(T("LiHV", 4.2, .7, 64, POWER)))
        t.at("four point three five", FadeIn(self.bar(-3.4, -2.5, 1.6, POWER, None, "4.35 V", 1.6, 44)), rt=.6)
        t.at("four point two", FadeIn(self.bar(-.6, -2.5, 1.2, GREY_A, None, "4.2 V", 1.6, 44)), rt=.6)
        t.at("must know this kind", FadeIn(T("charger: LiHV", 4.4, -1.6, 44, GOOD)))

    def p_shop_8(self, t):
        self.show([FadeIn(T("when the parcel arrives", 0, 2.2, 46, GREY_A))], rt=.3)
        t.at("two different chips", FadeIn(self.chip((-3.4, 0), "chip A", 3.0, 1.3, SENSE, 46, 5)), FadeIn(self.chip((3.4, 0), "chip B", 3.0, 1.3, POWER, 46, 5)))
        t.at("different languages", FadeIn(T("the same look, another language", -1.9, -1.5, 42)))
        t.at("a magnifying glass", FadeIn(ok(VGroup(Circle(1.0, color=WHITE, stroke_width=11).move_to([3.4, 0, 0]), Line([4.1, -.72, 0], [5.3, -2.0, 0], color=WHITE, stroke_width=20)))), FadeIn(T("read the print", -1.9, -2.5, 46, KEY)))

    def p_shop_9(self, t):
        self.show([FadeIn(VGroup(*[self.tag(s, (.8 * p[0], .7 * p[1] + .4), GREY_B, 32) for s, p in PARTS]))], rt=.3)
        t.at("all of this at once", FadeIn(T("all at once?", 0, -2.2, 54, KEY)))

    def p_shop_10(self, t):
        self.show([FadeIn(T("no: in steps", 0, 2.3, 50, GOOD))], rt=.3)
        for i, (w, a, b, c) in enumerate((("the board and a U S B", "Modules 3, 4, 5", "board, USB cable", KEY), ("The compass comes", "Module 6", "compass", SENSE), ("come in Module seven", "Module 7", "motors, battery, remote control", POWER), ("until Module nine", "Module 9", "laser and camera", BAD))):
            t.at(w, FadeIn(txt(a, 40, c).move_to([-6.4, 1.4 - .95 * i, 0], aligned_edge=LEFT)), FadeIn(txt(b, 40).move_to([-1.6, 1.4 - .95 * i, 0], aligned_edge=LEFT)))
        t.at("stopped building it", FadeIn(self.tag("no longer made: buy it early", (0, -2.6), BAD, 44)))

    def p_shop_11(self, t):
        self.show([FadeIn(self.desk(-1.9)), FadeIn(self.board((-1.6, -.6), .6)), FadeIn(self.cord((-1.6, -1.7), (3.0, -1.7), sag=.0))], rt=.3)
        t.at("months of work", FadeIn(self.laptop((4.0, -.4), .8, ("your code",), KEY, 42)), FadeIn(T("enough for months", 0, 1.9, 50, GOOD)))
        t.at("you haven't lost much", FadeIn(T("little to lose", -4.6, .4, 42, GREY_A)))

    def p_shop_12(self, t):
        self.show([FadeIn(T("check:", 4.0, 2.0, 50, GREY_A))], rt=.3)
        for i, (w, s) in enumerate((("version of the sensor", "the sensor: 42688"), ("the K V", "the KV"), ("the five volts", "5 V on the board"), ("the radio", "the radio: EU LBT"), ("the charger", "the charger: LiHV"))):
            t.at(w, FadeIn(self.tick((-5.6, 2.0 - .95 * i), .9)), FadeIn(txt(s, 46).move_to([-4.8, 2.0 - .95 * i, 0], aligned_edge=LEFT)), rt=.5)
        t.at("buy in steps", FadeIn(T("buy in steps", 4.0, .1, 54, KEY)))

    # ============================================================ 8 - from the desk to the air
    def p_path_1(self, t):
        self.show([FadeIn(VGroup(self.motor((-5.4, .6), .7), self.cell((-4.2, -.3), .5), self.board((-3.2, .8), .35)))], rt=.3)
        t.at("something that flies", FadeIn(self.whoop((4.6, 1.4), 1.0)), FadeIn(T("?", 0, 1.0, 100, KEY)))
        m = self.path_(0)
        t.at("There are five steps", FadeIn(m), rt=.6)
        t.at("a little bit more", self.lit(m, 5), rt=.6)

    def p_path_2(self, t):
        m = self.path_(1)
        self.show([FadeIn(m)], rt=.3)
        t.at("without propellers", FadeIn(self.desk(-.9, -6.3, -1.4)), FadeIn(self.whoop((-3.9, -.1), 1.0, props=False)), FadeIn(T("no propellers", -3.9, 1.6, 42, GOOD)))
        t.at("hangs on a hinge", self.lit(m, 2), rt=.3)
        h = self.hinge((3.4, 1.0), 0, 1.0)
        t.do(FadeIn(h), rt=.5)
        t.at("around one axis", self.go(h, lambda a: self.hinge((3.4, 1.0), 25 * np.sin(TAU * a), 1.0)), rt=2.0)

    def p_path_3(self, t):
        m = self.path_(3)
        self.show([FadeIn(m)], rt=.3)
        h = self.ballstand((-4.2, .7), 0, .95)
        t.at("on a small ball", FadeIn(h))
        t.at("all three axes", self.go(h, lambda a: self.ballstand((-4.2, .7), 22 * np.sin(TAU * a), .95)), rt=1.8)
        t.at("on a string", self.lit(m, 4), FadeIn(self.tether((.4, 1.3), -1.2, 0, .95)))
        t.at("it flies free", self.lit(m, 5), FadeIn(self.whoop((4.6, 1.6), .95)))

    def p_path_4(self, t):
        self.show([FadeIn(self.floor(-1.9, color=GREY_B)), FadeIn(self.ingenuity((-4.6, -.75), .95))], rt=.3)
        t.at("measures forces", FadeIn(T("bolted down", -4.6, -2.5, 40, KEY)))
        g = self.ingenuity((0, -.3), .95, legs=False)
        t.at("a joint", FadeIn(g), FadeIn(ok(Line([0, -1.8, 0], [0, -.6, 0], color=GREY_B, stroke_width=16))), FadeIn(T("a joint", 0, -2.5, 40, KEY)), rt=.5)
        t.do(self.go(g, lambda a: self.ingenuity((0, -.3), .95, 14 * np.sin(TAU * a), legs=False)), rt=1.4)
        t.at("a long arm", FadeIn(ok(Line([2.6, -1.8, 0], [2.6, .2, 0], color=GREY_B, stroke_width=16))), FadeIn(ok(Line([2.6, .1, 0], [4.9, .1, 0], color=GREY_B, stroke_width=12))), FadeIn(self.ingenuity((4.9, .1), .8, legs=False)), FadeIn(T("a long arm", 4.2, -2.5, 40, KEY)))
        t.at("let one thing free", FadeIn(T("one thing free, all others held", 0, 2.4, 44, GOOD)))

    def p_path_5(self, t):
        self.show([], rt=.1)
        t.at("carefully try to fly", FadeIn(self.whoop((0, -1.2), 1.2, 8)))

    def p_path_6(self, t):
        d = self.whoop((-3.4, 1.4), 1.0)
        self.show([FadeIn(d), FadeIn(self.floor(-2.4, -6.4, -.6))], rt=.3)
        t.at("crashes after one second", self.crash(d, (-3.4, 1.4), -2.6), rt=1.0)
        for w, s, y in (("the sensor", "sensor?", 2.2), ("the filter", "filter?", 1.3), ("the controller", "controller?", .4), ("the wrong motor", "propeller?", -.5)):
            t.at(w, FadeIn(T(s, -4.8, y, 42, BAD)), rt=.4)
        t.at("On the hinge", FadeIn(self.hinge((3.2, .5), 12, 1.0)))
        t.at("only one thing", FadeIn(T("one suspect", 3.2, 2.2, 48, GOOD)))

    def p_path_7(self, t):
        m = self.path_(0, .6)
        self.show([FadeIn(m)], rt=.3)
        for i, w in enumerate(("Desk", "hinge", "ball", "string", "free"), 1):
            t.at(w, self.lit(m, i, .6), rt=.3)
        t.at("only one new thing", FadeIn(T("one new thing at each step", 0, -1.6, 52, KEY)))

    # ============================================================ 9 - what stays
    def p_recap_1(self, t):
        self.show([FadeIn(self.whoop((-3.4, .3), 1.5))], rt=.3)
        self.rows(t, [("a brain", "a brain", KEY), ("a motion sensor", "a motion sensor", SENSE), ("It has a diary", "a diary", "#c792ea"), ("four muscles", "four muscles", POWER), ("a battery that", "a battery", BAD)], 3.4, 2.0, 1.0, 48)

    def p_recap_2(self, t):
        self.show([FadeIn(self.whoop((-3.4, 1.0), 1.3, eye=True))], rt=.3)
        self.rows(t, [("a compass", "a compass", SENSE), ("a laser", "a laser", BAD), ("a small camera", "a small camera", GOOD)], 3.6, 2.0, 1.0, 48)
        t.at("a wire to your hand", FadeIn(self.remote((-3.4, -1.7), .8)), FadeIn(T("the last word", 3.6, -1.7, 50, KEY)))

    def p_recap_3(self, t):
        self.show([FadeIn(T("the shop", 0, 2.2, 54, KEY))], rt=.3)
        for w, s, p in (("The version of", "sensor", (-4.2, .4)), ("the K V", "KV", (0, .4)), ("the five volts", "5 V", (4.2, .4)), ("the radio", "radio", (-2.1, -1.4)), ("the charger", "charger", (2.1, -1.4))):
            t.at(w, FadeIn(self.block(s, p, GOOD, 3.4, 1.3, 48)), rt=.5)

    def p_recap_4(self, t):
        self.show([], rt=.1)
        t.at("the hardware guide", FadeIn(self.card(["hardware guide", "the table of parts"], (-3.3, .6, 0), 5.4, 44, KEY)))
        t.at("what would go wrong", FadeIn(T("what goes wrong", 3.4, 1.0, 46, BAD)), FadeIn(T("without this part?", 3.4, .2, 46, BAD)))
        t.at("all of them", FadeIn(T("all lines: you understand this drone", 0, -2.0, 44, GOOD)))

    def p_recap_5(self, t):
        self.show([FadeIn(T("next: safety first", 0, 2.1, 56, KEY))], rt=.3)
        t.at("A man with a lot", FadeIn(self.person((-3.4, -.4), 1.4)), FadeIn(self.whoop((-.6, .8), .8)))
        t.at("It took one moment", FadeIn(T("one moment", 3.8, .7, 50, BAD)))
        t.at("the sight in one eye", FadeIn(self.eye_((3.8, -1.3), 1.1)))
