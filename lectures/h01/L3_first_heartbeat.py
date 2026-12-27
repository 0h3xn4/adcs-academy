"""h01.L3 - The first heartbeat: the pictures.

The words are in L3_first_heartbeat.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). No code, no register values, and no answers to the review questions of the lab:
the order at the door (bell.5 to bell.7) and the better clock (ten.8, ten.9) stay open on purpose.
The curves are random numbers with a fixed seed, and each one is marked "simulated".
Sources: L3_first_heartbeat.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_drone import DronePictures
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

assert round(300 * .001, 3) == .3 and 90 * .9 == 81 and 10 * 60 * 1000 == 600000 and .01 * 600 == 6 and .5 * 60 == 30
assert 71 < 2 ** 32 / 1e6 / 60 < 72 and round(2 ** 16 / 1000) == 66                      # minutes; milliseconds (65.5)
RNG = np.random.default_rng(7)
JIT = np.clip(np.round(1000 + 1.1 * RNG.standard_normal(4000)), 996, 1004)               # intervals in microseconds
NOISE = RNG.standard_normal(260)
BUMP = np.where(np.arange(1000) % 100 == 99, 3000., 1000.)                                # every hundredth one: three times too long
assert BUMP.mean() == 1020


class Lecture(HardwarePictures, DronePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {"open.6": "you write the code", "pack.7": "a waiting line", "ten.6": "not exactly 1000?", "time.6": "0.3 degrees: why care?", "talk.4": "the first question", "setup.4": "why not the largest one?", "alive.2": "a joke?", "ten.4": "why a picture?", "bell.6": "why does the order matter?",
             "axes.4": "are you sure?", "still.7": "why not subtract it once?", "pack.5": "what is the counter for?"}

    def arrow_(self, a, b, c=WHITE, sw=9):
        return ok(arrow2(pic(a), pic(b), c, sw=sw, tip=.3))

    def table_(self, y=-1.6, x0=-6.2, x1=-.8):
        return self.desk(y, x0, x1)

    def flow_(self, names, y, colors, w=2.4, h=1.1, size=38, x0=-5.3, x1=5.3):
        """Boxes in a row and the arrows between them."""
        X = np.linspace(x0, x1, len(names))
        return ([self.block(s, (x, y), c, w, h, size) for s, x, c in zip(names, X, colors)],
                [self.arrow_((p + w / 2 + .04, y), (q - w / 2 - .04, y), sw=7) for p, q in zip(X, X[1:])])

    # ============================================================ 0 - a phone on the table
    def flat_phone(self, at, k=1.0):
        return ok(VGroup(RoundedRectangle(width=2.6 * k, height=.28 * k, corner_radius=.1 * k, color=WHITE, stroke_width=5, fill_color="#2c3440", fill_opacity=1).move_to(pic(at))))

    def p_open_1(self, t):
        self.show([FadeIn(self.table_(-1.2)), FadeIn(self.flat_phone((-3.5, -.95)))], rt=.3)
        t.at("a motion sensor", FadeIn(self.chip((-3.5, .7), "sensor", 2.2, 1.0, SENSE, 40, 4)))
        t.at("they ask a computer", FadeIn(self.laptop((3.5, .3), 1.05)))
        t.at("where the phone is", FadeIn(T("where is it?", 3.5, .3, 48, KEY)))

    def p_open_2(self, t):
        a = self.flat_phone((-3.5, -.95))
        self.show([FadeIn(self.table_(-1.2)), FadeIn(a), FadeIn(T("after 10 s", 3.4, 2.1, 46, GREY_A))], rt=.3)
        ghost = self.flat_phone((-3.5, -.95)).set_opacity(.45)
        t.at("a few degrees", FadeIn(T("turned by a few degrees", 3.4, 1.0, 40, POWER)))
        t.at("several metres", FadeIn(ghost), FadeIn(T("moved by several metres", 3.3, .1, 38, BAD)), rt=.3)
        t.do(ghost.animate.rotate(.12).shift(4.4 * RIGHT + 2.9 * UP), rt=1.4)
        t.at("still lying on", FadeOut(ghost), FadeIn(T("in truth: still there", -3.5, .4, 44, GOOD)))

    def p_open_3(self, t):
        self.show([FadeIn(T("nothing was broken", 0, 2.2, 48, GOOD))], rt=.3)
        g = ok(VGroup(*[Rectangle(width=.2, height=.07 * (i + 1), stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([-5.0 + .25 * i, -1.4, 0], aligned_edge=DOWN) for i in range(36)]))
        t.at("add up small errors", Create(g), rt=2.0)
        t.at("know it very well", FadeIn(T("know the sensor", -3.4, 1.0, 44)))
        t.at("when did it say", FadeIn(T("first question: when did it say that?", 0, -2.3, 48, KEY)))

    def p_open_4(self, t):
        self.show([FadeIn(T("Module 3", 0, 2.2, 52, KEY))], rt=.3)
        b, a = self.flow_(("sensor", "code", "cable", "file"), .5, (SENSE, KEY, GREY_A, GOOD), 2.6, 1.2, 46)
        for i, w in enumerate(("From the sensor", "your own code", "through a cable", "into a file")):
            t.at(w, FadeIn(b[i]), *([FadeIn(a[i - 1])] if i else []), rt=.6)
        t.at("the very end", FadeIn(T("you use this line until the end", 0, -1.4, 46)))

    def p_open_5(self, t):
        self.show([FadeIn(self.desk(-1.9)), FadeIn(self.board((-4.0, -.55), .65)), FadeIn(self.cord((-3.9, -1.75), (1.2, -1.75), sag=0))], rt=.3)
        for w, s, x in (("No battery", "battery", -3.6), ("no motor", "motor", .2), ("no propeller", "propeller", 4.0)):
            t.at(w, FadeIn(T(s, x, 1.9, 44, GREY_A)), FadeIn(self.cross_((x, 1.9), 1.2)), rt=.4)
        t.at("a cup of tea", FadeIn(self.cup((4.4, -1.1), .9)))

    def p_open_6(self, t):
        self.show([], rt=.1)
        t.at("in the language C", FadeIn(self.laptop((-3.4, .4), 1.1, ("your code, in C",), KEY, 44)))
        t.at("won't show you", FadeIn(T("no code here", 3.4, 2.0, 46, BAD)))
        t.at("the datasheet will", FadeIn(T("the datasheet tells you", 3.4, 1.1, 42)))
        t.at("show you the map", FadeIn(T("here: the map", 3.4, -.2, 58, GOOD)))
        t.at("What comes first", FadeIn(T("the order, the reasons, the traps", 0, -2.3, 42)))

    def p_open_7(self, t):
        self.show([FadeIn(T("at the end you know", 0, 2.4, 42, GREY_A))], rt=.3)
        self.steps(t, [("the whole path", "the path of one measurement"), ("what an interrupt is", "what an interrupt is"), ("why every number", "why every number needs a time"), ("a file can prove", "how a file proves that nothing is lost"), ("which way your sensor", "which way your sensor is mounted")], -5.0, 1.5, .95, 44)

    # ============================================================ 1 - why the time matters
    def p_time_1(self, t):
        self.show([FadeIn(self.side_car((-3.6, -.8), 1.6)), FadeIn(self.road(-1.1))], rt=.3)
        t.at("cannot see out", FadeIn(T("no windows", -3.6, 1.7, 44, GREY_A)))
        for w, s, y in (("Fifty", "50", 1.6), ("Eighty", "80", -.4)):
            t.at(w, FadeIn(T(s, 3.4, y, 90, KEY)), *([FadeIn(T("50", 3.4, .6, 90, KEY))] if s == "80" else []), rt=.4)

    def p_time_2(self, t):
        self.show([FadeIn(T("50   50   80", 0, 1.2, 80, KEY))], rt=.2)
        t.at("How far", FadeIn(T("how far?", 0, -.9, 64)))

    def p_time_3(self, t):
        self.show([], rt=.1)
        t.at("Fifty for one minute", FadeIn(T("50 km/h for 1 minute", -3.3, 1.3, 42)), FadeIn(ok(Line([-5.4, .4, 0], [-5.4 + 6 / 60, .4, 0], color=KEY, stroke_width=22))))
        t.at("fifty for one hour", FadeIn(T("50 km/h for 1 hour", -3.3, -.5, 42)), FadeIn(ok(Line([-5.4, -1.4, 0], [.6, -1.4, 0], color=KEY, stroke_width=22))))
        t.at("worth nothing", FadeIn(T("no time:", 4.1, .5, 50, BAD)), FadeIn(T("worth nothing", 4.1, -.4, 46, BAD)))

    def p_time_4(self, t):
        self.show([], rt=.1)
        t.at("a turning speed", FadeIn(tex(r"\omega", size=110, color=SENSE).move_to([-4.0, .7, 0])), FadeIn(T("rate", -4.0, -.5, 42, SENSE)))
        t.at("the time between", FadeIn(tex(r"\times\ \Delta t", size=110, color=KEY).move_to([-1.3, .7, 0])), FadeIn(T("time", -1.0, -.5, 42, KEY)))
        t.at("add up all", FadeIn(tex(r"\rightarrow\ \sum \omega\,\Delta t", size=100, color=GOOD).move_to([3.4, .6, 0])), FadeIn(T("angle", 3.8, -.8, 42, GOOD)))
        t.at("If the time is wrong", FadeIn(T("wrong time, wrong angle", 0, -2.1, 48, BAD)))

    def p_time_5(self, t):
        self.show([], rt=.1)
        t.at("three hundred degrees", FadeIn(tex(r"300\ {}^\circ/\mathrm{s}", size=80, color=SENSE).move_to([-4.0, 1.7, 0])))
        t.at("one millisecond has", FadeIn(T("believed: 1 ms", 2.6, 1.9, 48)), FadeIn(tex(r"0.3^\circ", size=70).move_to([5.7, 1.9, 0])))
        t.at("it was two", FadeIn(T("in truth: 2 ms", 2.6, .7, 48, GOOD)), FadeIn(tex(r"0.6^\circ", size=70, color=GOOD).move_to([5.7, .7, 0])))
        t.at("lost zero point three", FadeIn(tex(r"\text{lost: } 0.3^\circ", size=88, color=BAD).move_to([0, -1.2, 0])))

    def p_time_6(self, t):
        self.show([], rt=.1)
        t.at("Why should you", FadeIn(self.whoop((0, -1.0), 1.2)))

    def p_time_7(self, t):
        g = lambda miss: ok(VGroup(*[Rectangle(width=.42, height=.9, stroke_width=0, fill_color=BAD if (i % 10 == 6 and miss) else SENSE, fill_opacity=.25 if (i % 10 == 6 and miss) else 1).move_to([-5.7 + .6 * i, 1.7, 0]) for i in range(20)]))  # noqa: E731
        m = g(False)
        self.show([FadeIn(m)], rt=.3)
        t.at("one sample in ten", FadeOut(m), FadeIn(g(True)), rt=.4)
        o = np.array([-3.2, -2.3, 0])
        t.at("You turn by ninety", FadeIn(ok(VGroup(Line(o, o + 2.8 * RIGHT, color=GREY_B, stroke_width=6), Line(o, o + 2.8 * UP, color=GOOD, stroke_width=10)))), FadeIn(tex(r"90^\circ", size=60, color=GOOD).move_to([-4.0, 0, 0])))
        a = np.radians(81)
        t.at("believes in eighty one", FadeIn(ok(Line(o, o + 2.8 * np.array([np.cos(a), np.sin(a), 0]), color=BAD, stroke_width=10))), FadeIn(tex(r"81^\circ", size=60, color=BAD).move_to([-1.9, 0, 0])))
        t.at("no filter in the world", FadeIn(T("no filter can guess this", 3.3, -1.0, 42, KEY)))

    def p_time_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("gives you a speed", "gyro + time = angle", SENSE), ("its own time", "every sample: its own time", KEY), ("without a trace", "no sample lost without a trace", GOOD)], 0, 1.3, 1.4, 54)

    # ============================================================ 2 - is anybody there
    def lamp(self, on, at=(0, 0), k=1.0):
        g = VGroup(Circle(.45, color=WHITE, stroke_width=5, fill_color=GOOD if on else "#1e2a22", fill_opacity=1))
        if on:
            g.add(Circle(.8, stroke_width=0, fill_color=GOOD, fill_opacity=.25))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def blink(self, at, n, k=1.0):
        """(lamp, an animation in which it blinks n times)."""
        m = self.lamp(False, at, k)
        return m, UpdateFromAlphaFunc(m, lambda q, a: q.become(self.lamp((a * n) % 1 > .5, at, k)), rate_func=linear)

    def p_alive_1(self, t):
        self.show([FadeIn(self.board((-3.0, -.1), 1.2, on=()))], rt=.3)
        t.at("nothing to do with", FadeIn(T("not the sensor yet", 3.4, 2.0, 44, GREY_A)))
        m, a = self.blink((3.4, .2), 4, 1.4)
        t.at("a small light blink", FadeIn(m), rt=.3)
        t.do(a, rt=3.5)

    def p_alive_2(self, t):
        self.show([], rt=.1)
        t.at("land a drone", FadeIn(self.whoop((-2.6, -1.3), 1.0)))
        t.at("a blinking light", FadeIn(self.lamp(True, (2.8, -1.3))))

    def p_alive_3(self, t):
        self.show([FadeIn(self.lamp(True, (4.6, .3), 1.6))], rt=.3)
        self.rows(t, [("The compiler makes code", "compiler", KEY), ("through the cable", "cable", GREY_A), ("The chip starts", "chip and its clock", SENSE), ("the right pin", "the right pin", POWER)], -2.6, 1.8, 1.0, 50)
        t.at("it stays dark", FadeIn(T("one is missing: dark", 0, -2.4, 48, BAD)))

    def p_alive_4(self, t):
        self.show([FadeIn(self.lamp(True, (-4.6, 1.7))), FadeIn(T("tests the whole workshop", .6, 1.7, 48, GOOD))], rt=.3)
        t.at("from a timer in the hardware", FadeIn(self.block("timer", (-3.0, -.3), GOOD, 3.6, 1.3, 50)), FadeIn(self.tick((-3.0, -1.7), 1.3)))
        t.at("not from a loop", FadeIn(self.block("counting loop", (3.0, -.3), BAD, 3.6, 1.3, 46)), FadeIn(self.cross_((3.0, -1.7), 1.3)))
        t.at("You'll need exactly", FadeIn(T("you need this clock again soon", 0, -2.6, 38, KEY)))

    def p_alive_5(self, t):
        self.show([FadeIn(self.board((-3.4, .1), 1.1, on=("mcu",)))], rt=.3)
        t.at("a small program inside", FadeIn(T("from the factory: it can load", 3.1, 2.0, 36, KEY)))
        t.at("over U S B", FadeIn(self.cord((-3.3, -1.95), (2.2, -2.2), sag=.3)), FadeIn(self.laptop((3.6, -1.0), .75, ("new code",), GOOD, 40)))
        t.at("hold down a button", FadeIn(self.finger((-4.75, 1.35), .5)), FadeIn(T("hold the button", 3.2, 1.1, 42)))
        t.at("always get back in", FadeIn(T("you always get back in", 0, -2.8, 40, GOOD)))

    def p_alive_6(self, t):
        self.show([FadeIn(self.board((-3.6, .2), 1.0, on=("mcu",)))], rt=.3)
        t.at("already some software", FadeIn(self.tag("the first software", (2.8, 1.6), SENSE, 46)))
        t.at("Save it", FadeIn(self.arrow_((2.8, .9), (2.8, .1))), FadeIn(self.tag("save it, or note the version", (2.8, -.6), GOOD, 38)))
        t.at("back to the first day", FadeIn(T("then you can always go back", 0, -2.5, 44, KEY)))

    def p_alive_7(self, t):
        m, a = self.blink((0, .4), 4, 2.2)
        self.show([FadeIn(m)], rt=.2)
        t.at("Enjoy it", a, rt=2.8)
        t.do(FadeIn(T("this chip does what you say", 0, -2.0, 48, KEY)), rt=.5)

    # ============================================================ 3 - asking for a name
    def two(self, y=.3):
        return VGroup(self.chip((-4.6, y), "brain", 2.4, 2.4, KEY, 46, 4), self.chip((4.6, y), "sensor", 2.4, 2.4, SENSE, 46, 4))

    def p_talk_1(self, t):
        self.show([FadeIn(self.two())], rt=.3)
        t.at("four thin lines", *[FadeIn(ok(Line([-3.4, .95 - .43 * i, 0], [3.4, .95 - .43 * i, 0], color="#d9a441", stroke_width=9))) for i in range(4)])
        t.at("called S P I", FadeIn(T("SPI", 0, 2.1, 70, KEY)))

    def p_talk_2(self, t):
        self.show([FadeIn(self.two())], rt=.2)
        x = np.linspace(-3.2, 3.2, 17)
        clk = VMobject(color=WHITE, stroke_width=7).set_points_as_corners([p for i, (a, b) in enumerate(zip(x, x[1:])) for p in ([a, 1.2 + .4 * (i % 2), 0], [b, 1.2 + .4 * (i % 2), 0])])
        t.at("The brain beats", Create(clk), FadeIn(T("the beat", 0, 2.2, 42)), rt=1.2)
        t.at("over to the sensor", FadeIn(self.arrow_((-3.2, .4), (3.2, .4), KEY)))
        t.at("one bit back", FadeIn(self.arrow_((3.2, -.4), (-3.2, -.4), SENSE)))
        t.at("The fourth line", FadeIn(ok(Line([-3.4, -1.2, 0], [3.4, -1.2, 0], color=GOOD, stroke_width=9))), FadeIn(T("now I mean you", 0, -1.8, 42, GOOD)))

    def boxes(self, n=6, x0=-3.0, w=1.2, y=.4, hot=()):
        return ok(VGroup(*[VGroup(Square(w, color=KEY if i in hot else SENSE, stroke_width=6, fill_color=DARK, fill_opacity=1).move_to([x0 + w * i, y, 0]), txt(str(i), 32, GREY_B).move_to([x0 + w * i, y - w / 2 - .32, 0])) for i in range(n)]))

    def p_talk_3(self, t):
        self.show([FadeIn(T("inside the sensor", 0, 2.2, 44, SENSE))], rt=.3)
        t.at("a long list", FadeIn(self.boxes(9, -4.8, 1.2)))
        t.at("called registers", FadeIn(T("registers", 0, 1.4, 48, KEY)), rt=.6)
        t.at("you write what", FadeIn(self.arrow_((-3.6, -1.9), (-3.6, -.9), GOOD)), FadeIn(T("write: what to do", -3.4, -2.3, 40, GOOD)))
        t.at("you read what", FadeIn(self.arrow_((3.6, -.9), (3.6, -1.9), SENSE)), FadeIn(T("read: measurements", 3.4, -2.3, 40, SENSE)))

    def p_talk_4(self, t):
        self.show([], rt=.1)
        t.at("never met", FadeIn(self.person((-1.6, -1.4), .85, KEY)), FadeIn(self.person((1.6, -1.4), .85, SENSE)))

    def p_talk_5(self, t):
        self.show([FadeIn(self.two(-.2))], rt=.3)
        t.at("one box that always", FadeIn(self.arrow_((-3.2, .5), (3.2, .5), KEY)))
        t.at("who am I", FadeIn(self.tag("WHO_AM_I", (0, 1.5), KEY, 56)))
        t.at("You read this box", FadeIn(self.arrow_((3.2, -.9), (-3.2, -.9), SENSE)), FadeIn(T("a fixed number", 0, -1.4, 42, SENSE)))
        t.at("you compare it", FadeIn(T("= the number in the datasheet?", 0, -2.6, 42, GOOD)))

    def p_talk_6(self, t):
        self.show([], rt=.1)
        t.at("If the right number", FadeIn(self.tick((-5.4, 1.4), 1.3)), FadeIn(T("the right number", -2.3, 1.4, 46, GOOD)))
        self.rows(t, [("the wires are right", "wires", GOOD), ("the beat is right", "beat", GOOD), ("the right chip", "chip", GOOD)], 3.8, 2.0, .8, 46)
        t.at("only zeros", FadeIn(self.cross_((-5.4, -1.5), 1.3)), FadeIn(T("000000 or 111111", -2.2, -1.5, 46, BAD)))
        t.at("nobody has answered", FadeIn(T("nobody there", 3.8, -1.5, 46, BAD)))

    def p_talk_7(self, t):
        self.show([], rt=.1)
        t.at("if the name is wrong", FadeIn(self.block("wrong name", (-3.8, 1.2), BAD, 4.0, 1.3, 48)))
        t.at("It stops", FadeIn(self.arrow_((-1.6, 1.2), (1.6, 1.2))), FadeIn(self.block("stop", (3.8, 1.2), BAD, 4.0, 1.3, 56)))
        m = self.lamp(False, (-3.8, -.9), 1.2)
        pat = lambda a: (a * 6) % 2 < 1 and int(a * 18) % 2 == 0  # noqa: E731
        t.at("an error with the light", FadeIn(m), rt=.3)
        t.do(UpdateFromAlphaFunc(m, lambda q, a: q.become(self.lamp(pat(a), (-3.8, -.9), 1.2)), rate_func=linear), rt=3.0)
        t.at("must never start", FadeIn(T("not sure? never start", 2.4, -.9, 48, KEY)))

    def p_talk_8(self, t):
        m = self.boxes(1, 0, 2.0, .2, hot=(0,))[0][0]
        self.show([FadeIn(m)], rt=.3)
        t.at("You write a number", FadeIn(self.arrow_((-4.6, .2), (-1.3, .2), KEY)), FadeIn(T("write 7", -3.2, .9, 46, KEY)), FadeIn(T("7", 0, .2, 80, KEY)))
        t.at("read it back", FadeIn(self.arrow_((1.3, .2), (4.6, .2), SENSE)), FadeIn(T("read 7", 3.2, .9, 46, SENSE)))
        t.at("It also listens", FadeIn(T("it talks, and it listens", 0, -1.9, 50, GOOD)))

    def p_talk_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("ask for the name", "ask for the name", KEY), ("stop, and show it", "wrong? stop, and show it", BAD), ("read it back", "write, then read it back", GOOD)], 0, 1.3, 1.3, 54)

    # ============================================================ 4 - how would you like it
    def p_setup_1(self, t):
        self.show([], rt=.1)
        for w, s, x, c in (("How often", "how often?", -4.3, SENSE), ("How wide", "how wide?", 0, KEY), ("how much should it", "how smooth?", 4.3, GOOD)):
            t.at(w, FadeIn(self.block(s, (x, .6), c, 3.7, 1.7, 50)), rt=.6)

    def p_setup_2(self, t):
        self.show([], rt=.1)
        t.at("one thousand", FadeIn(T("1000 per second", 0, 1.2, 72, SENSE)))
        t.at("for the gyro", FadeIn(T("gyro", -2.4, -.7, 52, KEY)), FadeIn(self.tick((-2.4, -1.7), 1.2)))
        t.at("for the accelerometer", FadeIn(T("accelerometer", 2.6, -.7, 52, POWER)), FadeIn(self.tick((2.6, -1.7), 1.2)))

    def ruler(self, x0, x1, y, n, c):
        return ok(VGroup(Rectangle(width=x1 - x0, height=.8, color=c, stroke_width=5, fill_color=DARK, fill_opacity=1).move_to([(x0 + x1) / 2, y, 0]), *[Line([x, y + .4, 0], [x, y + (.05 if i % 5 else -.2), 0], color=c, stroke_width=4) for i, x in enumerate(np.linspace(x0 + .1, x1 - .1, n))]))

    def p_setup_3(self, t):
        self.show([FadeIn(T("the scale of the gyro", 0, 2.2, 46, KEY))], rt=.3)
        t.at("about sixteen degrees", FadeIn(self.ruler(-6.0, -4.6, .5, 21, SENSE)), FadeIn(T("16 °/s", -3.3, .5, 48, SENSE)))
        t.at("up to two thousand", FadeIn(self.ruler(-6.0, 3.4, -1.1, 21, POWER)), FadeIn(T("2000 °/s", 5.0, -1.1, 48, POWER)))

    def p_setup_4(self, t):
        self.show([], rt=.1)
        t.at("always safe", FadeIn(self.ruler(-4.7, 4.7, -1.2, 21, POWER)))

    def p_setup_5(self, t):
        self.show([], rt=.1)
        t.at("one hundred lines", FadeIn(T("always the same number of lines", 0, 2.1, 46)))
        t.at("ten centimetres long", FadeIn(self.ruler(-6.0, -3.0, .6, 31, SENSE)), FadeIn(T("10 cm: you read 1 mm", 2.0, .6, 44, SENSE)))
        t.at("over ten metres", FadeIn(self.ruler(-6.0, 6.0, -.9, 31, POWER)), FadeIn(T("10 m: you read 10 cm", 0, -1.8, 44, POWER)))
        t.at("A wide scale", FadeIn(T("wide = coarse", 0, -2.7, 46, KEY)))

    def p_setup_6(self, t):
        g, P = self.chart((-6.0, -2.0), 7.4, 4.2, (0, 1), (0, 330), None, "°/s")
        x = np.linspace(0, 1, 120)
        y = 300 * np.exp(-((x - .5) / .16) ** 2)
        self.show([FadeIn(g)], rt=.3)
        t.at("a quick move", Create(self.curve(P, x, y, GOOD)), rt=1.2)
        t.at("the end of its scale", Create(self.curve(P, x, np.minimum(y, 16), BAD, 9)), FadeIn(T("sensor: 16, 16, 16", 4.2, -1.4, 40, BAD)), rt=1.0)
        t.at("with three hundred", FadeIn(T("truth: 300", 4.2, 1.6, 46, GOOD)))
        t.at("add some room", FadeIn(T("fastest turn + room", 4.1, .2, 38, KEY)))

    def p_setup_7(self, t):
        g, P = self.chart((-6.0, -2.0), 8.0, 3.8, (0, 1), (-.25, 1.25), "time")
        x = np.linspace(0, 1, 260)
        true = np.clip((x - .3) / .02, 0, 1)
        raw = true + .09 * NOISE
        sm = np.zeros_like(raw)
        for i in range(1, len(x)):
            sm[i] = sm[i - 1] + (x[1] / .045) * (raw[i] - sm[i - 1])
        self.show([FadeIn(g), FadeIn(self.fake((4.6, 2.4)))], rt=.3)
        t.at("the motors will shake", Create(self.curve(P, x, raw, GREY_B, 4)), FadeIn(T("raw", 4.6, 1.2, 42, GREY_A)), rt=1.0)
        t.at("takes time", Create(self.curve(P, x, sm, KEY, 8)), FadeIn(T("smooth", 4.6, .3, 42, KEY)), rt=1.2)
        t.at("always a bit late", FadeIn(T("and late", 4.6, -.5, 46, BAD)))

    def p_setup_8(self, t):
        self.show([FadeIn(T("a choice, and a reason", 0, 2.2, 52, KEY))], rt=.3)
        t.at("Write down which", FadeIn(self.card(["my setting", "why", "datasheet, page"], (0, .0, 0), 5.6, 46, WHITE)))
        t.at("In three months", FadeIn(T("in 3 months you will be glad", 0, -2.5, 44, GOOD)))

    def p_setup_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("How often", "how often, how wide, how smooth", WHITE), ("A wide scale", "wide: coarse", POWER), ("a narrow scale", "narrow: hits the wall", BAD), ("comes late", "smooth: late", KEY)], 0, 1.8, 1.2, 52)

    # ============================================================ 5 - the bell at the door
    def door(self, x=4.4, k=1.0, ring=False):
        g = VGroup(Rectangle(width=1.8, height=3.4, color=WHITE, stroke_width=7, fill_color="#8a5a2b", fill_opacity=1), Dot([.6, 0, 0], radius=.1, color=KEY))
        if ring:
            g.add(VGroup(Arc(.42, 0, PI, color=KEY, stroke_width=0, fill_color=KEY, fill_opacity=1).move_to([-1.6, 1.2, 0]), Dot([-1.6, .92, 0], radius=.1, color=KEY), *[Arc(r, q, .8, color=KEY, stroke_width=6, arc_center=[-1.6, 1.1, 0]) for r in (.65, .9) for q in (-.4, PI - .4)]))
        return ok(g.scale(k, about_point=ORIGIN).shift([x, -.7, 0]))

    def p_bell_1(self, t):
        x = np.linspace(-5.6, 5.6, 12)
        self.show([FadeIn(ok(VGroup(Line([-6.2, 0, 0], [6.2, 0, 0], color=GREY_B, stroke_width=5), *[Line([q, -.35, 0], [q, .35, 0], color=SENSE, stroke_width=10) for q in x])))], rt=.3)
        t.at("every millisecond", FadeIn(T("1 ms", (x[5] + x[6]) / 2, .8, 44, SENSE)))
        t.at("the right moment", FadeIn(T("how do we catch each one?", 0, -1.6, 50, KEY)))

    def p_bell_2(self, t):
        d = self.door(4.4)
        p = self.person((-4.2, -1.1), 1.1, KEY)
        self.show([FadeIn(self.floor(-2.4)), FadeIn(d), FadeIn(p)], rt=.3)
        t.at("every ten seconds", p.animate.shift(6.6 * RIGHT), FadeIn(T("look every 10 s?", -2.2, 2.1, 44, BAD)), rt=1.4)
        t.do(p.animate.shift(6.6 * LEFT), rt=1.4)
        t.at("read a book", FadeIn(T("or read a book", -2.2, 1.3, 44, GOOD)))
        t.at("the bell rings", FadeOut(d), FadeIn(self.door(4.4, ring=True)), rt=.4)

    def p_bell_3(self, t):
        self.show([], rt=.1)
        t.at("an interrupt", FadeIn(T("interrupt", 0, 2.2, 62, KEY)), rt=.7)
        t.at("one extra line", FadeIn(self.chip((-5.0, .3), "sensor", 2.2, 1.4, SENSE, 44, 4)), FadeIn(self.arrow_((-3.7, .3), (-2.2, .3), KEY)))
        seg = lambda a, b, y, c: ok(Line([a, y, 0], [b, y, 0], color=c, stroke_width=26))  # noqa: E731
        t.at("drops whatever", FadeIn(seg(-1.8, 1.0, -.6, GREY_B)), FadeIn(T("its work", -.4, -1.2, 38, GREY_A)))
        t.at("a small piece of", FadeIn(seg(1.1, 2.7, .3, KEY)), FadeIn(T("your code", 1.9, .95, 38, KEY)))
        t.at("back to its book", FadeIn(seg(2.8, 6.2, -.6, GREY_B)), FadeIn(T("the same place", 4.5, -1.2, 38, GREY_A)))

    def p_bell_4(self, t):
        self.show([FadeIn(ok(Line([-6, 0, 0], [6, 0, 0], color=GREY_B, stroke_width=5)))], rt=.2)
        t.at("the bell", FadeIn(ok(Line([-3.6, -.5, 0], [-3.6, .8, 0], color=KEY, stroke_width=11))), FadeIn(T("the bell", -3.6, 1.3, 44, KEY)))
        t.at("before your code", FadeIn(ok(Rectangle(width=2.6, height=.8, stroke_width=0, fill_color=GOOD, fill_opacity=1).move_to([2.2, 0, 0]))), FadeIn(T("your code", 2.2, 1.0, 44, GOOD)))
        t.at("called the latency", FadeIn(ok(DoubleArrow([-3.6, -.9, 0], [.9, -.9, 0], buff=0, color=BAD, stroke_width=8, tip_length=.26))), FadeIn(T("latency", -1.3, -1.5, 52, BAD)))
        t.at("a little longer", FadeIn(T("busy: a little longer", 2.6, -2.3, 42, GREY_A)))

    def p_bell_5(self, t):
        self.show([FadeIn(self.door(5.0, .85, True))], rt=.3)
        t.at("You look at the clock", FadeIn(self.block("look at the clock", (-2.8, 1.5), KEY, 5.4, 1.2, 46)))
        t.at("take the parcel", FadeIn(self.block("take the parcel", (-2.8, -.1), SENSE, 5.4, 1.2, 46)))
        t.at("The lab tells you", FadeIn(T("the clock comes first", -2.8, -1.8, 50, GOOD)))

    def p_bell_6(self, t):
        self.show([], rt=.1)

    def p_bell_7(self, t):
        self.show([FadeIn(self.tag("a question for your report", (0, 1.9), KEY, 50))], rt=.3)
        t.at("Play it through", FadeIn(self.block("clock, parcel", (-3.2, 0), KEY, 5.0, 1.2, 46)), FadeIn(self.block("parcel, clock", (3.2, 0), SENSE, 5.0, 1.2, 46)))
        t.at("on your piece", FadeIn(T("what is on your paper?", 0, -1.8, 50)))

    def p_bell_8(self, t):
        self.show([], rt=.1)
        t.at("one million steps", FadeIn(T("1 million steps per second", 0, 2.0, 52, KEY)))
        t.at("thirty two bits", FadeIn(ok(VGroup(*[Rectangle(width=.2, height=.6, stroke_width=0, fill_color=GOOD, fill_opacity=1).move_to([-5.9 + .23 * i, .5, 0]) for i in range(32)]))), FadeIn(T("more than an hour", 4.1, .5, 40, GOOD)))
        t.at("With sixteen bits", FadeIn(ok(VGroup(*[Rectangle(width=.2, height=.6, stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([-5.9 + .23 * i, -.8, 0]) for i in range(16)]))), FadeIn(T("65 ms", 4.2, -.8, 44, BAD)))
        t.at("asks for the long", FadeIn(T("take the long one", 0, -2.2, 48)))

    def p_bell_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The sensor rings", "the sensor rings", SENSE), ("you look at the clock", "first the clock", KEY), ("read all the values", "then all values at once", GOOD), ("the work at the door", "short work at the door", POWER)], 0, 1.8, 1.2, 52)

    # ============================================================ 6 - a letter that cannot lie
    def p_pack_1(self, t):
        b, a = self.flow_(("chip", "cable", "computer"), 1.0, (KEY, GREY_A, GOOD), 3.0, 1.3, 48, -4.6, 4.6)
        self.show([FadeIn(b[0])], rt=.3)
        t.at("through the cable", FadeIn(VGroup(b[1], a[0])))
        t.at("your computer", FadeIn(VGroup(b[2], a[1])))
        t.at("what could go wrong", FadeIn(T("what could go wrong?", 0, -1.3, 52, BAD)))

    def river(self, y=1.0, bad=(), gone=(), s=0):
        r = np.random.default_rng(1).integers(0, 256, 14)
        return ok(VGroup(*[T(f"{v:02x}", -5.85 + .9 * i, y, 44, BAD if i in bad else GREY_A) for i, v in enumerate(r) if i not in gone]))

    def p_pack_2(self, t):
        m = self.river()
        self.show([FadeIn(m)], rt=.3)
        t.at("Where does a measurement", FadeIn(T("where does it begin?", 0, -.2, 48, KEY)))
        t.at("one byte gets damaged", FadeOut(m), FadeIn(self.river(bad=(4,))), FadeIn(T("a damaged byte", 0, -1.2, 44, BAD)), rt=.6)
        t.at("a whole measurement", FadeIn(self.cross_((2.7, 1.0), 2.4)), FadeIn(T("a lost measurement", 0, -2.1, 44, BAD)))

    def letter(self, n, y=.6, w=(1.8, 2.3, 1.7, 3.0, 2.8)):
        """The parts of a letter; n: how many are shown."""
        names, c = ("start", "counter", "time", "data", "checksum"), (GREY_A, "#c792ea", KEY, SENSE, GOOD)
        x, g = -sum(w) / 2, []
        for i, (s, q, b) in enumerate(zip(names, c, w)):
            g.append(self.block(s, (x + b / 2, y), q, b - .1, 1.4, 34))
            x += b
        return g[:n]

    def p_pack_3(self, t):
        p = self.letter(5)
        self.show([FadeIn(T("an envelope", 0, 2.2, 50, KEY))], rt=.3)
        for w, m in zip(("here begins", "Then comes a counter", "Then the time", "Then the measurements", "a checksum"), p):
            t.at(w, FadeIn(m), rt=.5)
        t.do(FadeIn(T("here begins a new letter", -3.0, -.9, 38, GREY_A)), rt=.4)

    def p_pack_4(self, t):
        self.show([], rt=.1)
        t.at("Take all the bytes", FadeIn(T("12 + 7 + 30 + 1", -3.2, 1.9, 54)))
        t.at("calculate one number", FadeIn(self.arrow_((-.3, 1.9), (1.0, 1.9))), FadeIn(T("50", 2.0, 1.9, 70, GOOD)))
        t.at("The receiver", FadeIn(T("12 + 8 + 30 + 1", -3.2, .3, 54)), FadeIn(self.arrow_((-.3, .3), (1.0, .3))), FadeIn(T("51", 2.0, .3, 70, BAD)))
        t.at("something changed", FadeIn(T("50 is not 51", 4.8, 1.1, 40, BAD)))
        t.at("into the bin", FadeIn(T("into the bin", 0, -1.2, 54, BAD)))
        t.do(FadeIn(T("(a simple rule, only as an example)", 0, -2.4, 34, GREY_B)), rt=.4)

    def p_pack_5(self, t):
        self.show([], rt=.1)
        t.at("one page is missing", FadeIn(VGroup(*[self.sheet_(x, s) for x, s in ((-2.6, "40"), (0, "41"), (2.6, "43"))])))

    def sheet_(self, x, s, y=-1.2, c="#1c2530"):
        return ok(VGroup(Rectangle(width=1.7, height=2.2, stroke_width=0, fill_color="#f3f1e8", fill_opacity=1).move_to([x, y, 0]), txt(s, 48, c).move_to([x, y - .6, 0])))

    def p_pack_6(self, t):
        self.show([FadeIn(VGroup(*[self.sheet_(x, s, .9) for x, s in ((-3.6, "40"), (-1.2, "41"), (3.6, "43"))])), FadeIn(ok(DashedVMobject(Rectangle(width=1.7, height=2.2, color=BAD, stroke_width=6).move_to([1.2, .9, 0]), num_dashes=20)))], rt=.3)
        t.at("doesn't bring the lost", FadeIn(T("42 stays lost", 1.2, -.8, 42, BAD)))
        t.at("But it tells you", FadeIn(T("but you know it", 0, -1.7, 46, GOOD)))
        t.at("can prove it", FadeIn(T("a file that can prove it", 0, -2.6, 46, KEY)))

    def ring_(self, fill, start=0, at=(0, -.1), R=1.75, n=12, over=False):
        """A ring buffer with n places."""
        g = VGroup()
        for i in range(n):
            a = PI / 2 - TAU * i / n
            busy = (i - start) % n < fill
            g.add(AnnularSector(inner_radius=R - .55, outer_radius=R, angle=-TAU / n * .9, start_angle=a, color=(BAD if over else SENSE) if busy else GREY_D, fill_opacity=1, stroke_width=0))
        return ok(g.shift(pic(at)))

    def p_pack_7(self, t):
        self.show([], rt=.1)
        m = self.ring_(0)
        t.at("a waiting line", FadeIn(m), rt=.5)
        t.at("New ones come in", FadeIn(self.arrow_((-5.0, .8), (-2.2, .8), KEY)), FadeIn(T("the bell", -4.6, 1.4, 42, KEY)), self.go(m, lambda a: self.ring_(int(5.9 * a))), rt=1.4)
        t.at("takes them from", FadeIn(self.arrow_((2.2, .8), (5.0, .8), GOOD)), FadeIn(T("the cable", 4.4, 1.4, 42, GOOD)), self.go(m, lambda a: self.ring_(5, int(6.9 * a))), rt=1.8)
        t.at("a ring buffer", FadeIn(T("ring buffer", 0, 2.3, 50)))

    def p_pack_8(self, t):
        m = self.ring_(6, at=(-4.0, .2))
        self.show([FadeIn(m)], rt=.2)
        t.at("the ring is full", self.go(m, lambda a: self.ring_(6 + int(6.01 * a), at=(-4.0, .2), over=a > .97)), rt=1.0)
        t.at("you must count it", FadeIn(T("count what is lost", 2.6, 2.0, 48, KEY)))
        t.at("a small report", FadeIn(self.tag("lost: 3", (2.6, .7), SENSE, 54)))
        t.at("an honest three", FadeIn(T("an honest 3", 2.6, -.8, 50, GOOD)), FadeIn(T("not a silent 0", 2.6, -1.8, 50, BAD)))

    def p_pack_9(self, t):
        b, a = self.flow_(("cable", "check", "raw file", "rad/s"), .9, (GREY_A, KEY, GOOD, SENSE), 2.6, 1.2, 42)
        self.show([FadeIn(b[0])], rt=.3)
        t.at("a small program", FadeIn(VGroup(a[0], b[1])), FadeIn(T("Python", -1.77, 2.0, 42, KEY)))
        t.at("just as it came", FadeIn(VGroup(a[1], b[2])))
        t.at("in a second step", FadeIn(VGroup(a[2], b[3])))
        t.at("fix a mistake", FadeIn(T("a mistake here: no new measurement", 1.4, -.8, 42, GOOD)))

    def p_pack_10(self, t):
        self.show([], rt=.1)
        p = self.letter(5, 1.2)
        for w, m in zip(("a beginning", "a counter", "a time", "the data", "a checksum"), p):
            t.at(w, FadeIn(m), rt=.4)
        t.at("keep the raw file", FadeIn(T("keep the raw file", 0, -.6, 50, GOOD)))
        t.at("is counted", FadeIn(T("count everything that is lost", 0, -1.8, 50, KEY)))

    # ============================================================ 7 - which way is forward
    def p_axes_1(self, t):
        self.show([FadeIn(self.whoop_top((-3.0, -.2), .95, 0))], rt=.3)
        t.at("Which way is forward", FadeIn(T("which way is forward?", 3.0, .6, 48, KEY)))

    def p_axes_2(self, t):
        self.show([], rt=.1)
        t.at("its own three axes", FadeIn(self.chip((-4.6, -.4), "", 1.6, 1.6, SENSE, 40, 4)), FadeIn(self.tri((-4.6, -.4), ("x", "y", "z"), SENSE, 1.6, 42)))
        t.at("somebody has soldered", FadeIn(self.board((-.2, -.1), .85, on=("imu",))))
        t.at("into the drone", FadeIn(self.whoop_top((4.4, -.1), .75)))
        t.at("point to the left", FadeIn(self.arrow_((4.4, -.1), (2.3, -.1), SENSE, 12)), FadeIn(T("x?", 2.4, .6, 50, SENSE)))

    def p_axes_3(self, t):
        self.show([], rt=.1)
        t.at("forward, right, and down", FadeIn(self.tri((-5.4, .7), ("forward", "right", "down"), KEY, 1.8, 36)))
        t.at("a matrix", FadeIn(tex(r"\mathbf v_B = A_{BS}\,\mathbf v_S", size=88).move_to([2.8, 1.2, 0])))
        t.at("the axes of the sensor", FadeIn(T("S: sensor", 2.8, -.5, 46, SENSE)))
        t.at("axes of the body", FadeIn(T("B: body", 2.8, -1.4, 46, KEY)))

    def p_axes_4(self, t):
        self.show([], rt=.1)
        t.at("made your matrix", FadeIn(tex(r"A_{BS}\ ?", size=110, color=KEY).move_to([0, -1.2, 0])))

    def p_axes_5(self, t):
        self.show([], rt=.1)
        t.at("one sign wrong", FadeIn(tex(r"+1", size=100, color=GOOD).move_to([-4.6, 1.3, 0])), FadeIn(tex(r"-1", size=100, color=BAD).move_to([-2.4, 1.3, 0])), FadeIn(T("both look neat", -3.5, .1, 42)))
        t.at("we ask nature", FadeIn(self.desk(-1.4, .4, 6.4)), FadeIn(self.board((3.4, -.2), .55)))
        t.at("where up is", FadeIn(self.arrow_((3.4, .9), (3.4, 2.5), GOOD, 13)), FadeIn(T("up", 4.2, 1.9, 54, GOOD)))

    def side_board(self, at, deg=0.0, k=1.0):
        return ok(VGroup(RoundedRectangle(width=2.6, height=.22, corner_radius=.05, color=WHITE, stroke_width=4, fill_color=PCB, fill_opacity=1), Rectangle(width=.6, height=.18, stroke_width=0, fill_color="#15181d", fill_opacity=1).move_to([0, .2, 0])).scale(k, about_point=ORIGIN).rotate(-np.radians(deg), about_point=ORIGIN).shift(pic(at)))

    def nose_board(self, at, deg):
        """The board from above with an arrow for the nose, turned to the right by deg."""
        g = VGroup(self.board((0, 0), .5, on=()), Triangle(color=KEY, fill_color=KEY, fill_opacity=1, stroke_width=0).scale(.25).move_to([0, 1.2, 0]))
        return ok(g.rotate(-np.radians(deg), about_point=ORIGIN).shift(pic(at)))

    def p_axes_6(self, t):
        self.show([FadeIn(self.desk(-1.2, -6.2, -1.0)), FadeIn(self.side_board((-3.6, -.95)))], rt=.3)
        t.at("You'd think, nothing", FadeIn(T("nothing?", 2.8, 2.0, 50, GREY_A)))
        t.at("the push of the table", FadeIn(self.arrow_((-3.6, -.6), (-3.6, 1.9), GOOD, 14)), FadeIn(T("the push of the table", 2.8, 1.0, 46, GOOD)))
        t.at("except gravity itself", FadeIn(T("everything except gravity", 2.8, 0, 42)))
        t.at("nine point eight", FadeIn(T("up, about 9.8 m/s²", 2.8, -1.4, 52, KEY)))

    def p_axes_7(self, t):
        self.show([], rt=.1)
        t.at("the nose down", FadeIn(self.nose_board((-4.4, 1.2), 180)), FadeIn(T("nose down", -4.4, -.5, 40)), rt=.6)
        t.at("the right side down", FadeIn(self.nose_board((0, 1.2), 90)), FadeIn(T("right side down", 0, -.5, 40)), rt=.6)
        t.at("upside down", FadeIn(self.side_board((4.4, 1.2), 180, .8)), FadeIn(T("upside down", 4.4, -.5, 40)), rt=.6)
        t.at("you write on paper", FadeIn(self.card(["my forecast: axis, sign"], (0, -1.65, 0), 6.0, 42, KEY)))
        t.at("only then do you", FadeIn(T("then look", 0, -2.75, 46, GOOD)))

    def p_axes_8(self, t):
        self.show([FadeIn(self.block("write", (-3.4, 1.0), GOOD, 3.4, 1.4, 54)), FadeIn(self.arrow_((-1.5, 1.0), (1.5, 1.0))), FadeIn(self.block("look", (3.4, 1.0), KEY, 3.4, 1.4, 54))], rt=.3)
        t.at("If you look first", FadeIn(T("look first: your head finds a reason", 0, -1.0, 46, BAD)))

    def p_axes_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("A matrix connects", "a matrix connects the axes", KEY), ("three tilts", "test: three tilts", SENSE), ("write down what", "write down first, then look", GOOD)], 0, 1.3, 1.3, 52)

    # ============================================================ 8 - ten quiet minutes
    def p_ten_1(self, t):
        self.show([FadeIn(self.desk(-1.6, -6.2, -1.0)), FadeIn(self.board((-3.6, -.35), .65))], rt=.3)
        t.at("ten minutes", FadeIn(T("10 minutes", 2.8, 1.9, 58, KEY)))
        t.at("nobody touches it", FadeIn(T("nobody touches it", 2.8, .8, 44)))
        t.at("six hundred thousand", FadeIn(T("600 000", 2.8, -.7, 84, SENSE)), FadeIn(T("measurements", 2.8, -1.8, 42, SENSE)))

    def p_ten_2(self, t):
        self.show([FadeIn(T("missing letters", 0, 2.1, 48, GREY_A))], rt=.3)
        t.at("Zero", FadeIn(T("0", 0, .5, 170, GOOD)))
        t.at("the ring was never", FadeIn(self.ring_(3, at=(-4.4, .1), R=1.3)), FadeIn(T("never full", -4.4, -1.8, 42)))

    def hist(self, data, o, w, h, lo, hi, step, color=SENSE, log=False):
        """Bars for how often each interval was seen. log: the height is the logarithm of the count."""
        e = np.arange(lo, hi + step, step)
        n, _ = np.histogram(data, e)
        n = np.log10(np.maximum(n, 1)) if log else n
        n = n / n.max()
        dx = w / len(n)
        return ok(VGroup(Line([o[0], o[1], 0], [o[0] + w, o[1], 0], color=GREY_B, stroke_width=5), *[Rectangle(width=.8 * dx, height=max(.02, h * q), stroke_width=0, fill_color=color, fill_opacity=1).move_to([o[0] + dx * (i + .5), o[1], 0], aligned_edge=DOWN) for i, q in enumerate(n) if q]))

    def p_ten_3(self, t):
        self.show([], rt=.1)
        t.at("one thousand microseconds", FadeIn(T("wanted: 1000 µs", -3.4, 2.2, 46, KEY)))
        t.at("nine hundred and ninety eight", FadeIn(self.hist(JIT, (-6.0, -1.8), 7.2, 3.4, 995.5, 1004.5, 1)), FadeIn(T("1000", -2.4, -2.25, 38, GREY_B)), FadeIn(T("996", -5.6, -2.25, 38, GREY_B)), FadeIn(T("1004", .8, -2.25, 38, GREY_B)), FadeIn(self.fake((4.4, 2.3))))
        t.at("called jitter", FadeIn(T("jitter", 4.2, .8, 64, BAD)))
        t.at("five microseconds", FadeIn(T("spread: 5 µs at most", 4.0, -.6, 38, GOOD)))

    def p_ten_4(self, t):
        self.show([], rt=.1)
        t.at("Isn't the average", FadeIn(T("isn't the average enough?", 0, -.8, 48, KEY)))

    def p_ten_5(self, t):
        self.show([FadeIn(self.fake((5.0, 2.3)))], rt=.2)
        t.at("nearly all of them", FadeIn(self.hist(BUMP, (-6.0, -1.8), 12.0, 3.2, 750, 3250, 100, log=True)), FadeIn(T("how often (logarithmic)", -3.4, 2.3, 34, GREY_B)), FadeIn(T("1000 µs", -4.5, -2.25, 38, GREY_B)))
        t.at("The average looks", FadeIn(T("average: 1020 µs", .6, 1.2, 46, GREY_A)))
        t.at("a second small hill", FadeIn(ok(Circle(.55, color=BAD, stroke_width=8).scale(1.6).move_to([-6 + 12 * (3000 - 750 + 50) / 2600, -1.3, 0]))), FadeIn(T("3000 µs", 4.7, -2.45, 38, BAD)))
        t.at("Something blocks", FadeIn(T("something blocks the chip", .9, .2, 46, BAD)))

    def p_ten_6(self, t):
        self.show([], rt=.1)
        t.at("one thousand and six", FadeIn(T("1006 per second?", 0, 2.0, 60, KEY)))
        t.at("Did you make a mistake", FadeIn(T("no mistake: two clocks", 0, .9, 48, GOOD)))
        t.at("a clock of its own", FadeIn(self.watch((-3.2, -1.1), .2)), FadeIn(T("sensor", -5.4, -1.1, 42, SENSE)))
        t.at("the chip has another", FadeIn(self.watch((3.2, -1.1), .27)), FadeIn(T("chip", 5.2, -1.1, 42, KEY)))
        t.at("about one percent", FadeIn(T("± 1 %", 0, -1.1, 52, SENSE)))

    def watch(self, at, share, R=1.15, c=WHITE):
        a = PI / 2 - TAU * share
        return ok(VGroup(Circle(R, color=c, stroke_width=7, fill_color=DARK, fill_opacity=1), *[Line(.85 * R * np.array([np.cos(q), np.sin(q), 0]), .95 * R * np.array([np.cos(q), np.sin(q), 0]), color=GREY_B, stroke_width=5) for q in np.arange(0, TAU, TAU / 12)], Line(ORIGIN, .75 * R * np.array([np.cos(a), np.sin(a), 0]), color=KEY, stroke_width=9), Dot(radius=.09)).shift(pic(at)))

    def p_ten_7(self, t):
        self.show([], rt=.1)
        t.at("One percent", FadeIn(tex(r"0.01 \times 600\ \mathrm{s} = 6\ \mathrm{s}", size=88, color=KEY).move_to([0, 1.8, 0])))
        a, b = self.watch((-3.0, -.9), 0, 1.4), self.watch((3.0, -.9), 0, 1.4)
        t.at("the two clocks", FadeIn(a), FadeIn(b), rt=.5)
        t.do(self.go(a, lambda q: self.watch((-3.0, -.9), .9 * q, 1.4)), self.go(b, lambda q: self.watch((3.0, -.9), 1.0 * q, 1.4)), rt=2.6)
        t.at("sure of themselves", FadeIn(T("6 s apart", 0, -.9, 46, BAD)))

    def p_ten_8(self, t):
        self.show([FadeIn(self.watch((-3.0, -.2), .9, 1.5)), FadeIn(self.watch((3.0, -.2), 1.0, 1.5)), FadeIn(T("which one is right?", 0, 2.0, 52, KEY))], rt=.3)

    def p_ten_9(self, t):
        self.show([FadeIn(self.tag("a question for your report", (0, 2.0), KEY, 48))], rt=.3)
        t.at("What are the two", FadeIn(T("what are they made of?", 0, .5, 50)))
        t.at("a third one somewhere", FadeIn(T("is there a third clock?", 0, -.8, 50, SENSE)))

    def p_ten_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Ten minutes", "10 minutes", KEY), ("no lost sample", "0 lost", GOOD), ("a spread below", "spread below 5 µs", SENSE), ("the picture of the intervals", "look at the picture", WHITE), ("two clocks never", "two clocks never agree", BAD)], 0, 2.0, 1.0, 50)

    # ============================================================ 9 - what a sensor says when nothing happens
    def p_still_1(self, t):
        self.show([FadeIn(self.desk(-1.4, -6.2, -1.0)), FadeIn(self.board((-3.6, -.15), .65))], rt=.3)
        t.at("we know the truth", FadeIn(T("the truth: 0", 2.8, 1.6, 58, GOOD)))
        t.at("is an error", FadeIn(T("the rest: error", 2.8, .1, 58, BAD)))

    def noise_(self, P, b=.5, s=.12):
        x = np.linspace(0, 1, len(NOISE))
        return self.curve(P, x, b + s * NOISE, SENSE, 4)

    def p_still_2(self, t):
        g, P = self.chart((-6.0, -2.0), 8.2, 4.0, (0, 1), (-.4, 1.1), "time", "°/s")
        self.show([FadeIn(g), FadeIn(self.fake((4.8, 2.4)))], rt=.3)
        t.at("should say zero", FadeIn(T("should: 0", 4.4, -1.05, 42, GOOD)))
        t.at("It trembles", Create(self.noise_(P)), rt=1.2)
        t.at("The trembling is", FadeIn(T("trembling: noise", 4.5, 1.3, 38, SENSE)))
        t.at("the wrong middle", FadeIn(ok(Line(P(0, .5), P(1, .5), color=BAD, stroke_width=9))), FadeIn(T("middle: bias", 4.6, .4, 42, BAD)))

    def p_still_3(self, t):
        self.show([FadeIn(self.chip((-3.4, .3), "gyro", 3.0, 2.0, SENSE, 60, 5))], rt=.3)
        t.at("about half a degree", FadeIn(T("bias: up to about", 2.8, 1.4, 44)), FadeIn(tex(r"\pm 0.5\ {}^\circ/\mathrm{s}", size=96, color=BAD).move_to([2.8, .1, 0])))
        t.at("in one minute", FadeIn(T("after one minute?", 2.8, -1.6, 48, KEY)))

    def p_still_4(self, t):
        self.show([FadeIn(tex(r"0.5\ {}^\circ/\mathrm{s} \times 60\ \mathrm{s}", size=84).move_to([-2.4, 1.8, 0]))], rt=.3)
        t.at("thirty degrees", FadeIn(tex(r"= 30^\circ", size=96, color=BAD).move_to([3.6, 1.8, 0])))
        d = self.whoop((-3.2, -1.0), 1.1)
        t.at("would believe", FadeIn(d), FadeIn(T("truth", -3.2, -2.4, 40, GOOD)), rt=.4)
        e = self.whoop((3.2, -1.0), 1.1)
        t.do(FadeIn(e), FadeIn(T("belief", 3.2, -2.6, 40, BAD)), rt=.4)
        t.do(self.go(e, lambda a: self.whoop((3.2, -1.0), 1.1, 30 * a)), rt=1.8)

    def p_still_5(self, t):
        self.show([FadeIn(self.desk(-1.7, -6.2, -1.0)), FadeIn(self.side_board((-3.6, -1.45)))], rt=.3)
        t.at("the length of this arrow", FadeIn(self.arrow_((-3.6, -1.1), (-3.6, 1.6), GOOD, 14)), FadeIn(T("9.81 m/s²", -3.6, 2.1, 46, GOOD)))
        t.at("one of the flat axes", FadeIn(self.arrow_((-3.6, -1.1), (-2.4, -1.1), BAD, 12)), FadeIn(T("not zero?", 2.8, 2.0, 46, BAD)))
        t.at("The sensor has a bias", FadeIn(self.block("a bias", (1.4, .4), SENSE, 2.8, 1.2, 46)))
        t.at("your desk isn't level", FadeIn(self.block("the desk", (4.8, .4), POWER, 2.8, 1.2, 46)))
        t.at("you cannot tell", FadeIn(T("this test cannot tell", 3.1, -1.2, 44, KEY)))

    def p_still_6(self, t):
        self.show([FadeIn(T("the lab allows 2 %", 0, 2.3, 46, KEY))], rt=.3)
        c = np.array([-3.4, -.4, 0])
        t.at("the Earth itself", FadeIn(ok(VGroup(Ellipse(width=4.2, height=3.9, color=SENSE, stroke_width=6, fill_color="#17345a", fill_opacity=1).move_to(c), Line(c + 2.1 * LEFT, c + 2.1 * RIGHT, color=GREY_B, stroke_width=5)))))
        t.at("at the equator", FadeIn(T("equator: 9.78", 2.9, -.3, 50, POWER)))
        t.at("at the poles", FadeIn(T("poles: 9.83", 2.9, 1.0, 50, GOOD)))
        t.at("for the middle", FadeIn(T("9.81: a good middle", 2.9, -1.9, 46)))

    def p_still_7(self, t):
        self.show([], rt=.1)
        t.at("once and for all", FadeIn(tex(r"\omega - b\ ?", size=100, color=KEY).move_to([0, -1.2, 0])))

    def p_still_8(self, t):
        g, P = self.chart((-6.0, -2.0), 8.2, 4.0, (0, 60), (0, 1), "minutes", "bias")
        x = np.linspace(0, 60, 200)
        w = np.cumsum(np.random.default_rng(1).standard_normal(200))
        w = .35 + .3 * (w - w[0]) / np.ptp(w) * np.sign(w[-1] - w[0])
        self.show([FadeIn(g), FadeIn(self.fake((4.8, 2.4)))], rt=.3)
        t.at("the first minute", FadeIn(Dot(P(.5, w[1]), radius=.17, color=GOOD)))
        t.at("the last minute", FadeIn(Dot(P(59.5, w[-2]), radius=.17, color=BAD)))
        t.at("the bias had moved", Create(self.curve(P, x, w, KEY)), rt=1.4)
        t.at("the next lab", FadeIn(T("next lab:", 4.6, .4, 44)), FadeIn(T("how it wanders", 4.5, -.4, 40)))

    def p_still_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("noise and a bias", "gyro: noise and a bias", SENSE), ("the bias wanders", "the bias wanders", BAD), ("the push of the table", "accelerometer: 9.8 upwards", GOOD)], 0, 1.3, 1.3, 54)

    # ============================================================ 10 - what stays
    def p_recap_1(self, t):
        names = ("sensor", "clock", "letter", "ring", "cable", "check")
        b, a = self.flow_(names, .9, (SENSE, KEY, "#c792ea", POWER, GREY_A, GOOD), 1.85, 1.1, 36, -5.6, 5.6)
        self.show([], rt=.1)
        for i, w in enumerate(("The sensor finishes", "looks at the clock", "go into a letter", "waits in the ring", "through the cable", "is checked on")):
            t.at(w, FadeIn(b[i]), *([FadeIn(a[i - 1])] if i else []), rt=.5)
        t.do(FadeIn(T("from birth to the file", 0, -1.2, 48)), rt=.4)

    def p_recap_2(self, t):
        self.show([FadeIn(T("build it so that you can see it fail", 0, 2.1, 48, KEY))], rt=.3)
        for w, s, x, y in (("The name of the chip", "the name", -3.2, .5), ("The counter", "the counter", 3.2, .5), ("The checksum", "the checksum", -3.2, -1.2), ("The three tilts", "three tilts", 3.2, -1.2)):
            t.at(w, FadeIn(self.block(s, (x, y), GOOD, 4.6, 1.3, 48)), rt=.4)

    def p_recap_3(self, t):
        self.show([], rt=.1)
        t.at("time is a measurement", FadeIn(self.watch((0, .7), .15, 1.5)), FadeIn(T("time is a measurement, too", 0, -1.6, 52, KEY)))

    def p_recap_4(self, t):
        self.show([FadeIn(T("your turn: lab, Module 3", 0, 2.2, 50, KEY))], rt=.3)
        self.steps(t, [("read the list at the end", "read the list at the end"), ("start with the light", "start with the light"), ("six to ten hours", "6 to 10 hours, in small pieces"), ("which page of the datasheet", "note the pages of the datasheet")], -4.6, 1.1, 1.05, 46)

    def p_recap_5(self, t):
        self.show([FadeIn(T("next: three quiet hours", 0, 2.1, 54, KEY)), FadeIn(self.desk(-1.8, -6.2, 6.2)), FadeIn(self.board((-3.4, -.55), .65))], rt=.3)
        t.at("for three hours", FadeIn(self.watch((3.2, -.3), .25, 1.1)))
        t.at("the character of", FadeIn(T("the character of your gyro", 0, -2.6, 42, SENSE)))
