"""h01.L6 - Your filter on the chip: the pictures.

The words are in L6_twins.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it (see adcs_academy/lecture_kit.py).
No code and no register values. The turning drone on the screen and the clouds of points are drawn, not measured; curves
are marked "simulated".
Sources: L6_twins.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

assert abs(4e-7 * np.pi * 5 / (2 * np.pi * .02) * 1e6 - 50) < 1e-6                    # 5 A at 2 cm: 50 microtesla
assert round(np.degrees(5e-4), 2) == .03 and 120 * 1000 == 120000 and 168e6 / 1000 == 168000
assert abs(.3 * 168000 - 50000) < 500 and 10 * 60 * 1000 == 600000
R_ = np.random.default_rng(12)


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {"compass.2": "why a compass at all?", "port.1": "a classic mistake", "open.2": "ask the translator?", "compass.3": "a wire next to the compass", "compass.8": "without a compass?", "desk.4": "are 7 digits enough?", "port.4": "what do you gain?",
             "three.4": "the chip is different", "three.6": "the other way round", "live.3": "why keep the raw data?", "budget.4": "only 30 %?", "budget.7": "why so many times?", "budget.10": "a faster chip?", "trust.2": "a mistake in the letter?"}

    # ------------------------------------------------------------------ helpers
    def arrow_(self, a, b, c=WHITE, sw=9):
        return ok(arrow2(pic(a), pic(b), c, sw=sw, tip=.3))

    def page(self, at, s, lines=5, k=1.0, bad=None):
        """A letter: a title and grey lines."""
        g = VGroup(Rectangle(width=2.8, height=3.2, stroke_width=0, fill_color="#f3f1e8", fill_opacity=1), txt(s, 40, "#1c2530").move_to([0, 1.15, 0]))
        for i in range(lines):
            g.add(Line([-1.05, .6 - .38 * i, 0], [1.05 - .35 * (i % 3), .6 - .38 * i, 0], color=BAD if i == bad else "#8b93a0", stroke_width=9 if i == bad else 7))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def needle(self, at, deg=0.0, k=1.0):
        """A compass; the needle is turned to the right by deg."""
        g = VGroup(Circle(1.1, color=WHITE, stroke_width=7, fill_color=DARK, fill_opacity=1), txt("N", 38, GREY_A).move_to([0, .83, 0]))
        q = VGroup(Polygon([-.15, 0, 0], [.15, 0, 0], [0, .62, 0], stroke_width=0, fill_color=BAD, fill_opacity=1), Polygon([-.15, 0, 0], [.15, 0, 0], [0, -.62, 0], stroke_width=0, fill_color=GREY_B, fill_opacity=1)).rotate(-np.radians(deg), about_point=ORIGIN)
        return ok(VGroup(g, q).scale(k, about_point=ORIGIN).shift(pic(at)))

    def three(self, y=.9, c3=GOOD, names=("Python", "C, computer", "C, chip"), colors=None):
        return [self.block(s, (x, y), c, 3.7, 1.3, 46) for s, x, c in zip(names, (-4.2, 0, 4.2), colors or (SENSE, KEY, c3))]

    def mirror(self, at, deg, k=1.0):
        """The screen with the picture of the drone, leaning by deg."""
        g = VGroup(self.laptop(at, k))
        d = self.whoop((at[0], at[1] + .1), .55 * k, deg)
        return ok(VGroup(g, d))

    # ============================================================ 0 - the same letter, twice
    def p_open_1(self, t):
        self.show([FadeIn(self.page((-4.0, .3), "Brief"))], rt=.3)
        t.at("translates it", FadeIn(self.arrow_((-2.2, .3), (.2, .3))))
        t.at("into Japanese", FadeIn(self.page((2.0, .3), "手紙")))
        t.at("find out if it's right", FadeIn(T("right?", 5.0, .3, 54, KEY)))

    def p_open_2(self, t):
        self.show([], rt=.1)
        t.at("the translator say", FadeIn(self.person((0, -1.2), .9, KEY)))

    def p_open_3(self, t):
        self.show([FadeIn(self.page((-5.0, .3), "Brief", k=.8)), FadeIn(self.page((5.0, .3), "手紙", k=.8))], rt=.3)
        for w, s, y in (("Who's coming", "who is coming?", 1.6), ("When", "when?", .5), ("how many people", "how many people?", -.6)):
            t.at(w, FadeIn(T(s, 0, y, 46, KEY)), rt=.4)
        t.at("the translation is good", FadeIn(T("the same answers: a good translation", 0, -2.2, 44, GOOD)))

    def p_open_4(self, t):
        self.show([FadeIn(T("lab 4 of the drone, Module 6", 0, 2.2, 48, KEY))], rt=.3)
        t.at("in Python", FadeIn(self.block("Python", (-4.0, .4), SENSE, 3.4, 1.5, 54)))
        t.at("the chip speaks C", FadeIn(self.arrow_((-2.0, .4), (1.8, .4))), FadeIn(self.chip((4.0, .4), "C", 2.4, 1.8, GOOD, 64, 5)))
        t.at("prove that nothing", FadeIn(T("and prove that nothing got lost", 0, -1.6, 46, GOOD)))

    def p_open_5(self, t):
        self.show([FadeIn(self.desk(-2.0)), FadeIn(self.mirror((3.4, .1), 0, .9))], rt=.3)
        d = self.whoop((-3.4, .2), 1.0, 0, props=False)
        t.at("You take it in your hand", FadeIn(d), rt=.3)
        s = self.mirror((3.4, .1), 0, .9)
        ang = lambda a: 28 * np.sin(2.5 * TAU * a)  # noqa: E731
        t.at("you turn it", FadeIn(s), self.go(d, lambda a: self.whoop((-3.4, .2), 1.0, ang(a), props=False)), self.go(s, lambda a: self.mirror((3.4, .1), ang(a), .9)), rt=5.0)

    def p_open_6(self, t):
        self.show([FadeIn(T("at the end you know", 0, 2.4, 42, GREY_A))], rt=.3)
        self.steps(t, [("move a filter", "how to move a filter to a small chip"), ("three twins", "how three twins check each other"), ("in one millisecond", "what a chip can do in 1 ms"), ("the difficult one", "why the compass is difficult")], -5.0, 1.4, 1.1, 46)

    # ============================================================ 1 - the witness with a bad reputation
    def p_compass_1(self, t):
        m = self.needle((-3.2, .2), 0, 1.5)
        self.show([FadeIn(m)], rt=.3)
        t.at("the small magnetometer", FadeIn(self.chip((3.0, .5), "compass", 3.2, 1.6, POWER, 48, 5)), rt=.5)
        t.at("needs more attention", self.go(m, lambda a: self.needle((-3.2, .2), 40 * np.sin(3 * TAU * a) * (1 - a), 1.5)), FadeIn(T("needs the most attention", 3.0, -1.3, 42, BAD)), rt=3.0)

    def p_compass_2(self, t):
        self.show([], rt=.1)
        t.at("The gyro carries", FadeIn(self.block("gyro", (-4.4, 1.6), SENSE, 3.2, 1.1, 46)), FadeIn(T("from moment to moment", 1.6, 1.6, 42)))
        t.at("The accelerometer says", FadeIn(self.block("down", (-4.4, .1), GOOD, 3.2, 1.1, 46)), FadeIn(T("roll and pitch", 1.6, .1, 42)))
        t.at("down stays down", FadeIn(T("turning on the spot: down stays down", 0, -2.6, 40, BAD)))
        t.at("And that's north", FadeIn(self.block("north", (-4.4, -1.4), POWER, 3.2, 1.1, 46)), FadeIn(T("the heading", 1.6, -1.4, 42)))

    def p_compass_3(self, t):
        self.show([], rt=.1)
        t.at("a wire to the battery", FadeIn(ok(Line([-6, -.9, 0], [6, -.9, 0], color=BAD, stroke_width=22))), FadeIn(self.needle((4.6, 1.1), 0, .8)))
        t.at("two centimetres away", FadeIn(ok(DoubleArrow([4.6, -.8, 0], [4.6, .25, 0], buff=0, color=WHITE, stroke_width=6, tip_length=.2))), FadeIn(T("2 cm", 5.7, -.3, 44)))
        t.at("five amperes", FadeIn(T("5 A", -3.4, -1.7, 54, BAD)))

    def p_compass_4(self, t):
        self.show([FadeIn(self.floor(-1.6, -5.0, 5.0, GREY_B))], rt=.3)
        t.at("about fifty microtesla", FadeIn(self.bar(-2.6, -1.6, 2.5, BAD, None, None, 1.5)), FadeIn(T("wire: 50 µT", -2.6, -2.2, 44, BAD)))
        t.at("between thirty and sixty", FadeIn(self.bar(2.6, -1.6, 1.5, SENSE, None, None, 1.5)), FadeIn(ok(DashedVMobject(Rectangle(width=1.5, height=1.5, color=SENSE, stroke_width=6).move_to([2.6, .65, 0]), num_dashes=22))), FadeIn(T("Earth: 30 to 60 µT", 2.6, -2.2, 44, SENSE)))
        t.at("the whole planet", FadeIn(T("one wire = the whole planet", 0, 2.1, 50, KEY)))

    def twist(self, x0, x1, y, n=6, h=.22):
        x = np.linspace(x0, x1, 160)
        s = np.sin(np.linspace(0, n * PI, 160))
        return ok(VGroup(*[VMobject(color=c, stroke_width=13).set_points_smoothly([[a, y + q * h * b, 0] for a, b in zip(x, s)]) for q, c in ((1, BAD), (-1, GREY_A))]))

    def p_compass_5(self, t):
        self.show([], rt=.1)
        t.at("flow back", FadeIn(self.arrow_((-5.6, 1.9), (0, 1.9), BAD, 14)), FadeIn(self.arrow_((0, .9), (-5.6, .9), GREY_A, 14)), FadeIn(T("there and back", 3.2, 1.4, 46)))
        t.at("nearly cancel", FadeIn(T("close together: the fields cancel", 0, -.3, 46, GOOD)))
        t.at("So twist them", FadeIn(self.twist(-5, 5, -1.7)), FadeIn(T("twist them", 0, -2.6, 46, KEY)))

    def p_compass_6(self, t):
        self.show([FadeIn(self.whoop((-3.2, -.6), 1.5))], rt=.3)
        t.at("on the top of the drone", FadeIn(self.chip((-3.2, 1.7), "", .9, .5, POWER, 30, 3)), FadeIn(ok(Line([-3.2, 1.4, 0], [-3.2, .1, 0], color=GREY_B, stroke_width=7))), FadeIn(T("on the top", -.7, 1.7, 42, POWER)))
        t.at("as far away", FadeIn(T("far from the wires", 3.4, .8, 42)))
        t.at("in its final place", FadeIn(T("calibrate it here,", 3.4, -.5, 42, KEY)), FadeIn(T("battery fitted", 3.4, -1.2, 42, KEY)))

    def p_compass_7(self, t):
        r = np.random.default_rng(4)
        a = r.uniform(0, TAU, 80)
        p = 1.45 * np.c_[np.cos(a), np.sin(a)] + .05 * r.standard_normal((80, 2))
        cross = lambda x: ok(VGroup(Line([x - 2.1, 0, 0], [x + 2.1, 0, 0], color=GREY_B, stroke_width=4), Line([x, -2.0, 0], [x, 2.0, 0], color=GREY_B, stroke_width=4)))  # noqa: E731
        dots = lambda x, d, c: ok(VGroup(*[Dot([x + d[0] + u, d[1] + v, 0], radius=.055, color=c) for u, v in p]))  # noqa: E731
        self.show([FadeIn(cross(-3.6)), FadeIn(self.fake((5.2, 2.5)))], rt=.3)
        t.at("You turn the drone", Create(dots(-3.6, (.75, .45), BAD), lag_ratio=.4), rt=2.0)
        t.at("the iron on board", FadeIn(T("shifted: iron on board", -3.6, -2.5, 38, BAD)))
        t.at("you subtract it", FadeIn(self.arrow_((-.9, 0), (.6, 0))), FadeIn(cross(3.0)), FadeIn(dots(3.0, (0, 0), GOOD)), FadeIn(T("subtracted", 3.0, -2.5, 38, GOOD)))
        t.at("steel in the walls", FadeIn(T("indoors: north may be wrong", 0, 2.4, 36, KEY)))

    def p_compass_8(self, t):
        self.show([], rt=.1)
        t.at("Is there a way", FadeIn(self.needle((0, -1.3), 0, 1.0)), FadeIn(self.cross_((0, -1.3), 1.3)))

    def p_compass_9(self, t):
        g, P = self.chart((-6.0, -2.0), 7.6, 4.0, (0, 10), (-10, 10), "minutes", "heading")
        x = np.linspace(0, 10, 200)
        w = np.cumsum(np.random.default_rng(2).standard_normal(200)) * .12 + .35 * x
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        t.at("Then roll and pitch", FadeIn(T("roll, pitch: good", 4.4, 1.3, 40, GOOD)))
        t.at("It slowly runs away", Create(self.curve(P, x, w, KEY, 8)), FadeIn(T("heading: runs away", 4.4, .4, 34, KEY)), rt=2.0)
        t.at("grows and grows", FadeIn(self.area(P, x, w - .3 - .6 * x, w + .3 + .6 * x, SENSE, .35)), FadeIn(T("and the filter", 4.4, -.7, 38, SENSE)), FadeIn(T("knows it", 4.4, -1.25, 38, SENSE)))

    def p_compass_10(self, t):
        self.show([], rt=.1)
        t.at("Ask for its name", FadeIn(self.tag("who are you?", (0, 2.0), KEY, 50)))
        t.at("two different chips", FadeIn(self.board((-3.4, -.1), .6, on=())), FadeIn(self.board((3.4, -.1), .6, on=())), FadeIn(T("chip A", -3.4, -1.9, 44, SENSE)), FadeIn(T("chip B", 3.4, -1.9, 44, POWER)))
        t.at("the same", FadeIn(T("look the same", 0, 0, 40, GREY_A)))
        t.at("they're nonsense", FadeIn(T("no error, only nonsense numbers", 0, -2.8, 42, BAD)))

    def p_compass_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("far away from the power", "far from the power wires", POWER), ("in its final place", "calibrated in its final place", SENSE), ("Or leave it out", "or without it: nobody watches the heading", WHITE), ("Write down which way", "write down which way you took", KEY)], 0, 1.7, 1.2, 46)

    # ============================================================ 2 - think before you type
    def p_desk_1(self, t):
        self.show([FadeIn(self.desk(-1.9))], rt=.3)
        t.at("Not at the keyboard", FadeIn(self.laptop((3.6, -.35), .75)), FadeIn(self.cross_((3.6, -.2), 1.6)))
        t.at("a sheet of paper", FadeIn(self.page((-3.4, -.1), "Plan", 0, 1.1)))
        t.at("three questions", *[FadeIn(T(f"{i + 1}.", -4.4, .5 - .75 * i, 44, "#1c2530")) for i in range(3)])

    def p_desk_2(self, t):
        self.show([FadeIn(T("1. how many digits?", 0, 2.1, 52, KEY))], rt=.3)
        t.at("about sixteen", FadeIn(T("Python: 16", -4.0, .6, 46, SENSE)), FadeIn(T("3.141592653589793", 2.2, .6, 56, SENSE)))
        t.at("with only about seven", FadeIn(T("small: 7", -4.0, -1.0, 46, POWER)), FadeIn(T("3.141593", .55, -1.0, 56, POWER)))

    def p_desk_3(self, t):
        self.show([], rt=.1)
        t.at("handles the small size", FadeIn(self.chip((-3.4, .9), "7 digits", 3.6, 1.7, GOOD, 48, 5)), FadeIn(T("in the hardware: fast", -3.4, -.7, 42, GOOD)))
        t.at("The large size", FadeIn(self.block("16 digits", (3.4, .9), BAD, 3.6, 1.7, 48)), FadeIn(T("many small steps: slow", 3.4, -.7, 42, BAD)))
        t.at("takes much longer", *[FadeIn(ok(Rectangle(width=.42, height=.3, stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([1.3 + .52 * i, -1.7, 0]))) for i in range(9)], FadeIn(ok(Rectangle(width=.42, height=.3, stroke_width=0, fill_color=GOOD, fill_opacity=1).move_to([-3.4, -1.7, 0]))))

    def p_desk_4(self, t):
        self.show([], rt=.1)
        t.at("the attitude of a drone", FadeIn(self.whoop((0, -1.2), 1.0, 12)))

    def p_desk_5(self, t):
        self.show([], rt=.1)
        m = self.whoop((-3.4, .8), 1.2)
        t.at("a drone that swings", FadeIn(m), rt=.3)
        t.do(self.go(m, lambda a: self.whoop((-3.4, .8), 1.2, 30 * np.sin(1.5 * TAU * a))), rt=3.2)
        t.at("one thousand times", FadeIn(T("16 digits and 7 digits", 3.0, 1.8, 42)))
        t.at("one hundred and twenty thousand", FadeIn(T("120 000 steps", 3.0, .7, 52, SENSE)))
        t.at("zero point zero one", FadeIn(tex(r"\text{difference} \approx 0.01^\circ", size=76, color=GOOD).move_to([0, -1.6, 0])))

    def p_desk_6(self, t):
        self.show([FadeIn(T("where 7 digits can hurt", 0, 2.1, 50, BAD))], rt=.3)
        t.at("almost the same", FadeIn(T("1.000001 − 1.000000", 0, .9, 54, SENSE)))
        t.at("something tiny", FadeIn(T("large + tiny", 0, -.3, 54, POWER)))
        t.at("has to stay symmetric", FadeIn(tex(r"P = P^{\mathsf T}\ ?", size=80, color=KEY).move_to([0, -1.6, 0])))
        t.at("to write them down", FadeIn(T("find them in your own filter", 0, -2.7, 42)))

    def grid(self, at, n=6, s=.42, c=SENSE, zero=False):
        r = np.random.default_rng(3)
        return ok(VGroup(*[Square(s, color=c, stroke_width=4, fill_color=c if not (zero and r.random() < .5) else DARK, fill_opacity=.45).move_to([at[0] + (i - (n - 1) / 2) * s, at[1] + (j - (n - 1) / 2) * s, 0]) for i in range(n) for j in range(n)]))

    def p_desk_7(self, t):
        self.show([FadeIn(T("2. how large is everything?", 0, 2.1, 52, KEY))], rt=.3)
        t.at("you don't ask for memory", FadeIn(T("no new memory", 3.2, .8, 44)), FadeIn(T("while it runs", 3.2, .1, 44)))
        t.at("six rows and six", FadeIn(self.grid((-3.4, -.5))), FadeIn(T("6 × 6, for ever", -3.4, -2.3, 44, SENSE)))
        t.at("nothing can run out", FadeIn(T("nothing runs out in flight", 3.2, -1.3, 42, GOOD)))

    def p_desk_8(self, t):
        self.show([FadeIn(T("3. who works when?", 0, 2.1, 52, KEY))], rt=.3)
        ticks = lambda y, n, c: ok(VGroup(*[Line([-3 + 9 * i / n, y - .3, 0], [-3 + 9 * i / n, y + .3, 0], color=c, stroke_width=6) for i in range(n + 1)]))  # noqa: E731
        t.at("with every sample", FadeIn(T("gyro", -4.9, .6, 46, SENSE)), FadeIn(ticks(.6, 60, SENSE)))
        t.at("may come less often", FadeIn(T("down", -4.9, -.7, 46, GOOD)), FadeIn(ticks(-.7, 5, GOOD)), FadeIn(T("north", -4.9, -1.9, 46, POWER)), FadeIn(ticks(-1.9, 5, POWER)))
        t.at("fifty or a hundred", FadeIn(T("50 to 100 per second", 1.5, -2.7, 40)))

    def p_desk_9(self, t):
        self.show([], rt=.1)
        for w, s, x, c in (("How many digits", "digits", -4.2, SENSE), ("how large", "sizes", 0, POWER), ("how often", "rates", 4.2, GOOD)):
            t.at(w, FadeIn(self.block(s, (x, .9), c, 3.6, 1.5, 54)), rt=.5)
        t.at("on paper", FadeIn(T("first on paper, then type", 0, -1.2, 52, KEY)))

    # ============================================================ 3 - one room at a time
    def p_port_1(self, t):
        self.show([], rt=.1)
        t.at("in one weekend", FadeIn(self.block("the whole filter", (-3.4, .9), SENSE, 5.0, 1.5, 50)), FadeIn(T("in one weekend", -3.4, -.5, 42, GREY_A)))
        t.at("onto the chip", FadeIn(self.arrow_((-.7, .9), (1.7, .9))), FadeIn(self.chip((3.8, .9), "chip", 2.8, 1.6, KEY, 50, 5)))
        t.at("it doesn't work", FadeIn(self.cross_((3.8, .9), 2.2)), FadeIn(T("and now?", 0, -1.9, 56, BAD)))

    def p_port_2(self, t):
        self.show([], rt=.1)
        for w, s, x, y in (("In the mathematics", "mathematics", -4.2, 1.8), ("in the language", "language", 0, 1.8), ("in the sensor", "sensor", 4.2, 1.8), ("in the cable", "cable", -2.1, .6), ("in the clock", "clock", 2.1, .6)):
            t.at(w, FadeIn(self.block(s + "?", (x, y), BAD, 3.7, .95, 40)), rt=.3)
        t.at("a house where the light", FadeIn(ok(VGroup(Polygon([-4.7, -1.6, 0], [-2.1, -1.6, 0], [-3.4, -.6, 0], stroke_width=0, fill_color="#8a5a2b", fill_opacity=1), Rectangle(width=2.2, height=1.2, stroke_width=0, fill_color=FRAME_, fill_opacity=1).move_to([-3.4, -2.2, 0]), *[Square(.45, stroke_width=0, fill_color=DARK, fill_opacity=1).move_to([x, -2.15, 0]) for x in (-3.95, -2.85)]))))
        t.at("the bulb", FadeIn(T("bulb, switch or power station?", 2.0, -2.0, 42, GREY_A)))

    def p_port_3(self, t):
        self.show([], rt=.1)
        t.at("It stays on your computer", FadeIn(self.laptop((-4.0, .7), .85)))
        t.at("in files of its own", FadeIn(self.block("C files", (0, .9), KEY, 2.8, 1.5, 50)))
        t.at("Only numbers in", FadeIn(T("numbers in, numbers out", 2.0, -.6, 42)))
        t.at("run in both worlds", FadeIn(self.chip((4.4, .9), "chip", 2.4, 1.5, GOOD, 48, 5)), FadeIn(T("the same files in both worlds", 0, -2.0, 48, GOOD)))

    def p_port_4(self, t):
        self.show([], rt=.1)
        t.at("the wrong computer", FadeIn(self.laptop((0, -1.3), .75, ("C",), KEY, 60)))

    def p_port_5(self, t):
        self.show([FadeIn(T("changed: only the language", 0, 2.1, 50, KEY))], rt=.3)
        t.at("it's the translation", FadeIn(T("a difference? then it is the translation", 0, -2.5, 42, BAD)))
        t.at("the same numbers to both", FadeIn(T("the same", -5.0, .1, 40)), FadeIn(T("numbers", -5.0, -.5, 40)), FadeIn(self.arrow_((-3.8, 0), (-2.4, .6))), FadeIn(self.arrow_((-3.8, -.4), (-2.4, -1.0))), FadeIn(self.block("Python", (-.4, .7), SENSE, 3.4, 1.1, 48)), FadeIn(self.block("C", (-.4, -1.1), POWER, 3.4, 1.1, 48)))
        t.at("you compare", FadeIn(self.arrow_((1.5, .6), (3.1, 0))), FadeIn(self.arrow_((1.5, -1.0), (3.1, -.4))), FadeIn(T("equal?", 4.6, -.2, 54, GOOD)))

    def p_port_6(self, t):
        self.show([FadeIn(ok(Line([-6, -1.2, 0], [6, -1.2, 0], color="#8a5a2b", stroke_width=18)))], rt=.3)
        t.at("one step of the gyro", FadeIn(self.block("gyro step", (-4.1, -.5), SENSE, 3.4, 1.1, 44)))
        t.at("only one correction", FadeIn(self.block("correction", (-.3, -.5), GOOD, 3.4, 1.1, 44)))
        t.at("a few thousand", FadeIn(T("a few thousand random inputs", 0, 1.8, 46, KEY)))
        t.at("on the shelf", FadeIn(self.tick((-4.1, .7), 1.1)), FadeIn(self.tick((-.3, .7), 1.1)), FadeIn(T("right: on the shelf", 0, -2.2, 46, GOOD)))
        t.at("the next one", FadeIn(self.block("next", (3.5, -.5), GREY_B, 3.4, 1.1, 44)))

    def p_port_7(self, t):
        self.show([FadeIn(T("ugly random numbers", 0, 2.2, 50, KEY))], rt=.3)
        t.at("Large angles", FadeIn(self.whoop((-4.2, .7), .75, 65)))
        t.at("upside down", FadeIn(self.whoop((0, .7), .75, 180)))
        t.at("standing level", FadeIn(self.whoop((4.2, .7), .75, 0)), FadeIn(T("only level?", 4.2, -.4, 40, BAD)))
        t.at("half of your matrix", FadeIn(self.grid((-3.4, -1.7), 6, .3, SENSE, True)), FadeIn(T("half of it is zero", .6, -1.4, 40)))
        t.at("invisible", FadeIn(tex(r"-0 = +0", size=66, color=BAD).move_to([1.0, -2.3, 0])))

    def p_port_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("only one thing", "change one thing at a time", KEY), ("First the language", "first the language, on your computer", SENSE), ("in small pieces", "in small pieces, ugly random inputs", POWER), ("The chip comes later", "the chip comes later", GOOD)], 0, 1.7, 1.2, 50)

    # ============================================================ 4 - three twins
    def p_three_1(self, t):
        m = self.whoop((-3.4, .4), 1.2, props=False)
        self.show([FadeIn(m)], rt=.3)
        t.at("record a file", FadeIn(T("one file, 2 to 5 minutes", 2.8, 1.6, 44, KEY)))
        t.at("You turn it slowly", self.go(m, lambda a: self.whoop((-3.4, .4), 1.2, 30 * np.sin(TAU * a), props=False)), rt=3.2)
        t.at("around all three axes", FadeIn(T("slow, fast, all 3 axes", 2.8, .4, 44)))
        t.at("the raw numbers", FadeIn(T("raw numbers and their times", 0, -1.9, 46, SENSE)))

    def p_three_2(self, t):
        self.show([FadeIn(self.block("one file", (0, 2.0), WHITE, 3.4, 1.0, 46))], rt=.3)
        B = self.three(-.4)
        for w, b, x in zip(("in Python", "on your computer", "but on the chip"), B, (-4.2, 0, 4.2)):
            t.at(w, FadeIn(self.arrow_((x * .3, 1.4), (x * .95, .4))), FadeIn(b), rt=.6)
        t.at("the board pretends", FadeIn(T("the board pretends: it happens now", 0, -2.1, 44, GOOD)))

    def p_three_3(self, t):
        B = self.three(.9)
        self.show([FadeIn(b) for b in B], rt=.3)
        t.at("the same input", FadeIn(T("the same input, the same start", 0, 2.3, 42)))
        t.at("the same thing", *[FadeIn(T("=", x, .9, 60)) for x in (-2.1, 2.1)], FadeIn(T("the same answer, sample for sample", 0, -.8, 46, GOOD)))

    def p_three_4(self, t):
        self.show([], rt=.1)
        t.at("the third one is different", *[FadeIn(b) for b in self.three(-1.2, BAD)])

    def p_three_5(self, t):
        B = self.three(1.2, BAD)
        self.show([FadeIn(b) for b in B], rt=.3)
        t.at("the same code", FadeIn(T("the same code", 2.1, .1, 40)), FadeIn(ok(Brace(Line([-1.7, .5, 0], [5.9, .5, 0]), DOWN, color=GREY_B).scale(1).move_to([2.1, .42, 0]))))
        for w, s, x in (("the compiler", "compiler", -3.9), ("in the cable", "cable", 0), ("a piece of memory", "memory", 3.9)):
            t.at(w, FadeIn(self.block(s + "?", (x, -1.2), BAD, 3.4, 1.0, 42)), rt=.4)
        t.at("cut the house in half", FadeIn(T("one question cuts the house in half", 0, -2.5, 42, KEY)))

    def p_three_6(self, t):
        self.show([], rt=.1)
        t.at("the first one doesn't", *[FadeIn(b) for b in self.three(-1.2, colors=(BAD, KEY, GOOD))])

    def p_three_7(self, t):
        self.show([FadeIn(b) for b in self.three(1.2, colors=(BAD, KEY, GOOD))], rt=.3)
        t.at("the chip is innocent", FadeIn(self.tick((4.2, -.1), 1.2)))
        t.at("it's the translation", FadeIn(T("translation or digits", -2.4, -.2, 46, BAD)))
        t.at("on your own computer", FadeIn(T("you find it at your desk, without a cable", 0, -1.5, 44)))
        t.at("three, and not two", FadeIn(T("that is why there are three", 0, -2.6, 46, KEY)))

    def p_three_8(self, t):
        self.show([FadeIn(b) for b in self.three(1.4)], rt=.3)
        t.at("five times ten to", FadeIn(tex(r"5 \times 10^{-4}\ \mathrm{rad} \approx 0.03^\circ", size=60, color=SENSE).move_to([-3.0, -.2, 0])))
        t.at("seven digits instead", FadeIn(T("the price for 7 digits", -3.0, -1.2, 40, GREY_A)))
        t.at("five times stricter", FadeIn(tex(r"10^{-4}\ \mathrm{rad}", size=60, color=GOOD).move_to([3.6, -.2, 0])), FadeIn(T("5 times stricter", 3.6, -1.2, 40, GOOD)))

    def p_three_9(self, t):
        self.show([FadeIn(self.floor(-1.7, -5.2, 5.2, GREY_B))], rt=.3)
        t.at("less than half", FadeIn(self.bar(-3.0, -1.7, 1.2, GOOD, None, None, 1.6)), FadeIn(T("7 digits cost", -3.0, -2.2, 40, GOOD)))
        t.at("So the limit is fair", FadeIn(ok(DashedLine([-5.2, 1.0, 0], [5.2, 1.0, 0], color=KEY, stroke_width=8))), FadeIn(T("limit", -4.6, 1.5, 42, KEY)))
        t.at("far above it", FadeIn(self.bar(2.8, -1.7, 4.0, BAD, None, None, 1.6)), FadeIn(T("a mistake", 2.8, -2.2, 40, BAD)))

    def p_three_10(self, t):
        self.show([FadeIn(self.block("one file", (0, 1.9), WHITE, 3.4, 1.0, 46))], rt=.3)
        t.at("Python, C on your", *[FadeIn(b) for b in self.three(.2)])
        t.at("Whoever disagrees", FadeIn(T("who disagrees tells you where to look", 0, -1.6, 48, KEY)))

    # ============================================================ 5 - the first time it's alive
    def p_live_1(self, t):
        self.show([FadeIn(self.chip((-4.4, .8), "sensor", 2.6, 1.5, SENSE, 46, 5))], rt=.3)
        t.at("the bell rings", FadeIn(self.arrow_((-2.8, .8), (-1.4, .8), KEY)), FadeIn(T("the bell", -2.1, 1.5, 38, KEY)))
        t.at("takes one step", FadeIn(self.block("filter", (.6, .8), GOOD, 3.2, 1.5, 52)))
        t.at("again", *[FadeIn(ok(Line([-5 + 1.0 * i, -1.6, 0], [-5 + 1.0 * i, -.9, 0], color=KEY, stroke_width=9))) for i in range(11)], FadeIn(T("every millisecond", 0, -2.3, 44)), rt=1.0)

    def p_live_2(self, t):
        self.show([FadeIn(self.board((-4.2, .4), .75)), FadeIn(self.laptop((4.0, .4), .85))], rt=.3)
        t.at("The attitude", FadeIn(T("attitude", 0, 2.1, 42, SENSE)))
        t.at("the zero point, and", FadeIn(T("zero point", 0, 1.4, 42, POWER)), FadeIn(T("how sure", 0, .7, 42, GOOD)), FadeIn(self.arrow_((-2.0, .1), (1.8, .1))))
        t.at("Fifty times", FadeIn(T("50 per second", -.1, -.5, 36, KEY)))
        t.at("The raw sensor data", FadeIn(T("log: raw data, full speed", 0, -2.3, 46, SENSE)))

    def p_live_3(self, t):
        self.show([], rt=.1)
        t.at("The filter works", FadeIn(self.tick((0, -1.0), 1.6)))

    def p_live_4(self, t):
        g, P = self.chart((-6.0, -1.6), 12.0, 3.2, (0, 1), (-1.4, 1.4), "time")
        x = np.linspace(0, 1, 300)
        y = .25 * np.sin(20 * x) + .06 * R_.standard_normal(300) + 1.1 * np.exp(-((x - .62) / .02) ** 2)
        self.show([FadeIn(g), FadeIn(self.curve(P, x, y, SENSE, 5)), FadeIn(self.fake((5.2, 2.5)))], rt=.3)
        t.at("something strange", FadeIn(ok(Circle(.7, color=BAD, stroke_width=8).move_to(P(.62, .7)))), FadeIn(T("strange!", 3.6, 1.6, 44, BAD)))
        t.at("You can stop it", FadeIn(T("stop, look inside, go back", -2.6, 2.0, 44, KEY)))
        t.at("a piece of work", FadeIn(T("in a file: you can work on it", 0, -2.5, 46, GOOD)))

    def p_live_5(self, t):
        self.show([FadeIn(self.desk(-1.9))], rt=.3)
        m = self.whoop((-4.2, -1.4), .9, props=False)
        t.at("Lay the drone", FadeIn(m), rt=.3)
        q = Circle(1.1, color=SENSE, stroke_width=7).move_to([4.2, .8, 0])
        ok(q)
        t.at("the uncertainty shrink", FadeIn(q), FadeIn(T("how unsure", 4.2, -.8, 40, SENSE)), rt=.3)
        t.do(q.animate.scale(.35), rt=1.6)
        t.at("Move it quickly", self.go(m, lambda a: self.whoop((-4.2 + 3.6 * a, -1.4), .9, props=False)), FadeIn(self.arrow_((-3.0, 0), (.2, 0), BAD, 12)), rt=.9)
        t.at("the horizon stays", FadeIn(T("the horizon stays", -2.6, 1.4, 48, GOOD)))

    def p_live_6(self, t):
        self.show([FadeIn(T("a good feeling is no proof", 0, 2.2, 46, GREY_A))], rt=.3)
        t.at("what the filter expected", FadeIn(self.block("expected", (-3.2, .9), KEY, 3.8, 1.2, 48)))
        t.at("what came", FadeIn(self.block("came", (3.2, .9), SENSE, 3.8, 1.2, 48)), FadeIn(self.arrow_((-1.1, .9), (1.1, .9), BAD)), FadeIn(T("surprise", 0, .2, 40, BAD)))
        t.at("as large as the filter says", FadeIn(T("as large as the filter says?", 0, -1.0, 50, KEY)))
        t.at("where, and why", FadeIn(T("if not: where, and why?", 0, -2.2, 46)))

    def p_live_7(self, t):
        self.show([FadeIn(T("two signs of health", 0, 2.2, 48, GOOD))], rt=.3)
        t.at("The length of the quaternion", FadeIn(tex(r"|q| = 1", size=96, color=SENSE).move_to([-3.4, .5, 0])))
        t.at("the smallest eigenvalue", FadeIn(tex(r"\lambda_{\min}(P) > 0", size=84, color=KEY).move_to([3.0, .5, 0])))
        t.at("creep away", FadeIn(T("creeping away: soon nonsense", 0, -1.3, 46, BAD)))
        t.at("the temperature of a patient", FadeIn(T("like the temperature of a patient", 0, -2.4, 42, GREY_A)))

    def p_live_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Send a little", "to the screen: a little", SENSE), ("save everything", "to the log: everything raw", GOOD), ("play every strange moment", "play strange moments again", KEY), ("the health of the matrix", "watch the quaternion and the matrix", POWER)], 0, 1.7, 1.2, 50)

    # ============================================================ 6 - one millisecond is a budget
    def day(self, parts, y=.2, h=1.3, skip=0):
        """A bar for one millisecond: parts = (share, name, colour). The first ones (skip) are already there."""
        g, x = VGroup(), -6. + 12 * sum(p[0] for p in parts[:skip])
        if not skip:
            g.add(Rectangle(width=12, height=h, color=WHITE, stroke_width=6).move_to([0, y, 0]))
        for f, s, c in parts[skip:]:
            w = 12 * f
            g.add(Rectangle(width=w, height=h, stroke_width=0, fill_color=c, fill_opacity=.85).move_to([x + w / 2, y, 0]))
            if s:
                g.add(txt(s, 34, "#10141b").move_to([x + w / 2, y, 0]))
            x += w
        return ok(g)

    def p_budget_1(self, t):
        self.show([], rt=.1)
        t.at("Is it fast enough", FadeIn(T("fast enough?", 0, .5, 76, KEY)))

    def p_budget_2(self, t):
        self.show([FadeIn(T("168 million steps per second", 0, 2.0, 50, SENSE))], rt=.3)
        t.at("one thousand samples", FadeIn(T("÷ 1000 samples per second", 0, 1.0, 50, POWER)))
        t.at("one hundred and sixty eight thousand", FadeIn(T("= 168 000 steps per sample", 0, -.2, 58, KEY)))
        t.at("six rows and six", FadeIn(self.grid((0, -1.9), 6, .3)))

    def p_budget_3(self, t):
        self.show([FadeIn(self.day([])), FadeIn(T("1 ms", 0, 1.5, 50))], rt=.3)
        t.at("only thirty percent", FadeIn(self.day([(.3, "filter: 30 %", GOOD)])))
        t.at("fifty thousand", FadeIn(T("about 50 000 steps", -3.4, -1.1, 46, GOOD)))

    def p_budget_4(self, t):
        self.show([], rt=.1)
        t.at("the other seventy", FadeIn(self.day([(.3, "30 %", GOOD)], -1.2)))

    def p_budget_5(self, t):
        P = [(.3, "filter", GOOD), (.15, "control", SENSE), (.1, "radio", POWER), (.1, "log", "#c792ea"), (.08, "laser", BAD)]
        self.show([FadeIn(self.day(P[:1], .6)), FadeIn(T("(an example)", 4.9, 1.9, 36, GREY_B))], rt=.3)
        for w, n in (("The controllers", 2), ("The radio wants", 3), ("the diary wants", 4), ("the laser sends", 5)):
            t.at(w, FadeIn(self.day(P[:n], .6, skip=n - 1)), rt=.4)
        t.at("has to stay free", FadeIn(T("free", 4.4, .6, 44, WHITE)))
        t.at("late every evening", FadeIn(T("100 % planned: late every evening", 0, -1.6, 46, BAD)))

    def p_budget_6(self, t):
        self.show([], rt=.1)
        t.at("counts its own steps", FadeIn(T("the chip counts its steps", 0, 2.0, 48, KEY)))
        t.at("You read it before", FadeIn(self.block("filter", (0, .3), GOOD, 4.0, 1.5, 54)), FadeIn(self.arrow_((-3.4, -1.2), (-2.1, -.3))), FadeIn(T("read", -4.2, -1.5, 44)))
        t.at("and after it", FadeIn(self.arrow_((3.4, -1.2), (2.1, -.3))), FadeIn(T("read", 4.2, -1.5, 44)))
        t.at("ten thousand times", FadeIn(T("10 000 times or more", 0, -2.5, 48, SENSE)))

    def p_budget_7(self, t):
        self.show([], rt=.1)
        t.at("One measurement", FadeIn(T("1 ×  or  10 000 ×", 0, -1.0, 56, KEY)))

    def p_budget_8(self, t):
        r = np.random.default_rng(17)
        v = np.concatenate([14 + .5 * np.abs(r.standard_normal(700)), 22 + .8 * np.abs(r.standard_normal(200)), 30 + 1.2 * np.abs(r.standard_normal(40))])
        n, e = np.histogram(v, np.arange(12, 36, .8))
        o, dx = (-6.0, -1.6), 12 / len(n)
        h = 3.2 * np.sqrt(n / n.max())
        self.show([FadeIn(ok(Line([-6, -1.6, 0], [6, -1.6, 0], color=GREY_B, stroke_width=5))), FadeIn(self.fake((5.2, 2.5))), FadeIn(T("time per step", 4.4, -2.05, 34, GREY_B))], rt=.3)
        part = lambda a, b, c: ok(VGroup(*[Rectangle(width=.8 * dx, height=q, stroke_width=0, fill_color=c, fill_opacity=1).move_to([o[0] + dx * (i + .5), o[1], 0], aligned_edge=DOWN) for i, q in enumerate(h) if q > 0 and a <= e[i] < b]))  # noqa: E731
        t.at("only the gyro step", FadeIn(part(0, 20, SENSE)), FadeIn(T("only gyro", -4.7, 2.1, 38, SENSE)))
        t.at("all come together", FadeIn(part(20, 28, POWER)), FadeIn(T("all together", .6, .6, 40, POWER)))
        t.at("right in the middle", FadeIn(part(28, 99, BAD)), FadeIn(T("and a bell", 4.2, -.2, 40, BAD)))
        t.at("The average is nice", FadeIn(ok(DashedLine([o[0] + (v.mean() - 12) / .8 * dx, -1.6, 0], [o[0] + (v.mean() - 12) / .8 * dx, 1.3, 0], color=WHITE, stroke_width=6))), FadeIn(T("average", -2.3, 1.2, 38)))
        t.at("because of the worst case", FadeIn(T("the worst case counts", 0, -2.7, 46, BAD)))

    def p_budget_9(self, t):
        self.show([], rt=.1)
        t.at("ten minutes", FadeIn(T("10 minutes", 0, 1.9, 56, KEY)))
        t.at("six hundred thousand", FadeIn(T("600 000 steps", 0, .7, 60, SENSE)))
        t.at("is zero", FadeIn(T("missed: 0", 0, -1.0, 80, GOOD)))

    def p_budget_10(self, t):
        self.show([], rt=.1)
        t.at("a faster chip", FadeIn(self.chip((0, -1.2), "faster?", 3.0, 1.6, KEY, 46, 5)))

    def p_budget_11(self, t):
        self.show([FadeIn(T("usually not", 0, 2.2, 50, GOOD))], rt=.3)
        t.at("the step that eats", FadeIn(T("1. find the largest eater", 1.6, 1.0, 42, KEY)))
        t.at("Often, half of the numbers", FadeIn(self.grid((-4.8, -.2), 6, .36, SENSE, True)), FadeIn(T("2. do not multiply with zeros", 1.6, .1, 42, SENSE)))
        t.at("something works with sixteen", FadeIn(T("3. a hidden 16-digit step?", 1.6, -.8, 42, POWER)))
        t.at("can come less often", FadeIn(T("4. corrections less often", 1.6, -1.7, 42)))
        t.at("If you guess", FadeIn(T("measure first, never guess", 0, -2.7, 44, BAD)))

    def p_budget_12(self, t):
        self.show([FadeIn(self.day([(.3, "filter: 30 %", GOOD)], 1.0)), FadeIn(T("1 ms", 3.2, 1.0, 50))], rt=.3)
        t.at("Measure the worst case", FadeIn(T("measure the worst case", 0, -.9, 56, BAD)))
        t.at("only the average", FadeIn(T("not only the average", 0, -2.0, 44, GREY_A)))

    # ============================================================ 7 - when is it good enough
    def p_trust_1(self, t):
        self.show([], rt=.1)
        t.at("The twins agree", FadeIn(T("the twins agree", -.6, 1.6, 50)), FadeIn(self.tick((3.6, 1.6), 1.2)))
        t.at("fast enough", FadeIn(T("fast enough", -.6, .3, 50)), FadeIn(self.tick((3.6, .3), 1.2)))
        t.at("Is the filter right", FadeIn(T("is the filter right?", 0, -1.6, 58, KEY)))

    def p_trust_2(self, t):
        self.show([], rt=.1)
        t.at("has a mistake", FadeIn(self.page((-3.6, -1.0), "Brief", 5, .85, 2)))
        t.at("in the Japanese one", FadeIn(self.page((3.6, -1.0), "手紙", 0, .85)), FadeIn(T("?", 3.6, -1.2, 70, BAD)))

    def p_trust_3(self, t):
        self.show([FadeIn(self.page((-5.0, .8), "Brief", 5, .75, 2)), FadeIn(self.page((-2.4, .8), "手紙", 5, .75, 2))], rt=.3)
        t.at("both do the same", FadeIn(self.block("twin test", (3.0, 1.7), KEY, 4.4, 1.0, 46)), FadeIn(T("both do the same", 3.0, .8, 40)))
        t.at("a hundred simulated", FadeIn(self.block("simulation", (3.0, -.4), SENSE, 4.4, 1.0, 46)), FadeIn(T("the thing is good", 3.0, -1.3, 40)))
        t.at("you need both", FadeIn(T("two questions: you need both", 0, -2.6, 46, GOOD)))

    def p_trust_4(self, t):
        self.show([FadeIn(self.desk(-1.9, -6.2, .4)), FadeIn(ok(Rectangle(width=.6, height=2.6, stroke_width=0, fill_color="#7a4b9a", fill_opacity=1).move_to([-1.2, -.55, 0]))), FadeIn(T("book", -1.2, 1.2, 38, GREY_A))], rt=.3)
        m = self.whoop((-3.6, -1.4), .9, props=False)
        t.at("Put the drone on a table", FadeIn(m), rt=.3)
        t.at("by ninety degrees", self.go(m, lambda a: self.whoop((-3.6 + 1.6 * a, -1.4 + .75 * a), .9, 90 * a, props=False)), FadeIn(tex(r"90^\circ\ ?", size=80, color=KEY).move_to([3.6, 1.0, 0])), rt=1.6)
        t.at("Turn it back", self.go(m, lambda a: self.whoop((-2.0 - 1.6 * a, -.65 - .75 * a), .9, 90 - 90 * a, props=False)), FadeIn(tex(r"0^\circ\ ?", size=80, color=GOOD).move_to([3.6, -.3, 0])), rt=1.6)
        t.at("the wrong way round", FadeIn(T("finds a wrong mounting", 3.6, -1.2, 36, BAD)))

    def p_trust_5(self, t):
        self.show([FadeIn(self.floor(-2.4))], rt=.3)
        m = self.whoop((-3.2, .3), 1.2)
        t.at("gets its propellers", FadeIn(m), rt=.3)
        t.at("how hard the motors", FadeIn(T("filter: decides about the motors", 2.6, 1.8, 36, KEY)))
        t.at("wrong by ten degrees", self.go(m, lambda a: self.whoop((-3.2, .3), 1.2, 10 * a)), FadeIn(T("filter wrong by 10°", 3.0, .5, 42, BAD)), rt=1.0)
        t.at("With full conviction", FadeIn(T("drone wrong by 10°", 3.0, -.5, 42, BAD)), FadeIn(T("with full conviction", 3.0, -1.4, 40, GREY_A)))

    def p_trust_6(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The twins prove", "twins: the translation is right", KEY), ("The simulation proves", "simulation: the filter is good", SENSE), ("the book on the table", "book: it fits this drone", GOOD), ("you want all three", "all three, before a propeller goes on", BAD)], 0, 1.7, 1.2, 50)

    # ============================================================ 8 - what stays
    def p_recap_1(self, t):
        self.show([], rt=.1)
        t.at("from one world into another", FadeIn(self.laptop((-4.2, .8), .75, ("Python",), SENSE, 44)), FadeIn(self.arrow_((-2.0, .9), (2.2, .9))), FadeIn(self.chip((4.2, .9), "C", 2.0, 1.6, GOOD, 60, 5)))
        self.rows(t, [("First the language", "language", KEY), ("then the chip", "chip", GOOD), ("then the real sensors", "sensors", SENSE)], 0, -.7, .85, 46)

    def p_recap_2(self, t):
        self.show([], rt=.1)
        self.rows(t, [("as strong as the Earth", "a wire can be as strong as the Earth", BAD), ("seven digits are enough", "7 digits are enough, if you take care", SENSE), ("has a budget", "a chip has a budget", KEY)], 0, 1.4, 1.4, 50)

    def p_recap_3(self, t):
        self.show([FadeIn(T("save the raw data, always", 0, 1.4, 56, KEY))], rt=.3)
        t.at("time machine", FadeIn(T("your time machine", 0, -.4, 52, GOOD)))

    def p_recap_4(self, t):
        self.show([FadeIn(T("your turn: lab, Module 6", 0, 2.2, 50, KEY))], rt=.3)
        self.steps(t, [("eight to twelve hours", "8 to 12 hours, 1 or 2 weeks"), ("the sheet of paper", "start with the sheet of paper"), ("enjoy the moment", "enjoy the first turning picture")], -4.6, .9, 1.2, 48)

    def p_recap_5(self, t):
        self.show([FadeIn(T("next: on the hinge", 0, 2.1, 54, KEY))], rt=.3)
        m = self.hinge((-3.0, -.2), 0, 1.0)
        t.at("hang on a hinge", FadeIn(m), rt=.3)
        t.do(self.go(m, lambda a: self.hinge((-3.0, -.2), 25 * np.cos(2 * TAU * a) * (1 - a), 1.0)), rt=3.0)
        t.at("Bring your glasses", FadeIn(self.eye_((3.4, .3), 1.0, WHITE, True)), FadeIn(T("glasses on", 3.4, -1.0, 44)))
