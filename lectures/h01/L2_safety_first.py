"""h01.L2 - Safety first: the pictures.

The words are in L2_safety_first.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). The accident is told with a stick figure and words only, without a picture of a wound.
Sources: L2_safety_first.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

WH = .58 * 3.8
JOULE = WH * 3600
LIFT = JOULE / (.050 * 9.81) / 1000                       # km
TIP = np.pi * .045 * 40000 / 60                           # m/s
FALL, HIT = np.sqrt(2 * 1.2 / 9.81), np.sqrt(2 * 9.81 * 1.2)
assert round(WH, 1) == 2.2 and round(JOULE, -3) == 8000 and round(LIFT) == 16 and round(TIP) == 94 and round(TIP * 3.6, -1) == 340
assert round(np.pi * 4.5) == 14 and round(40000 / 60) == 667 and round(FALL, 1) == .5 and 4.8 < HIT < 5


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {"open.4": "he knew", "swiss.4": "when do two walls depend on each other?", "battery.4": "what could start it?", "props.4": "why the fingers?", "room.3": "how long may the string be?",
             "alone.8": "a trap for beginners", "kill.6": "tested yesterday: test again?", "list.6": "the last point?", "law.3": "does the small camera count?", "swiss.1": "a child and a pond", "law.8": "rules change"}

    # ============================================================ 0 - one moment
    def p_open_1(self, t):
        self.show([FadeIn(self.floor()), FadeIn(self.person((-4.6, -.9), 1.35))], rt=.3)
        t.at("flies racing drones", FadeIn(self.whoop((3.4, 1.4), 1.0)))
        t.at("He isn't a beginner", FadeIn(T("not a beginner", -3.2, 2.0, 44, GOOD)))
        t.at("he wants to land", FadeIn(T("he wants to land", 3.4, -.6, 48, KEY)))

    def p_open_2(self, t):
        d = self.whoop((3.4, 1.4), 1.0)
        self.show([FadeIn(self.floor()), FadeIn(self.person((-4.6, -.9), 1.35)), FadeIn(d)], rt=.3)
        t.at("comes towards him", self.go(d, lambda a: self.whoop((3.4 - 5.2 * a, 1.4 - .6 * a), 1.0, -18 * a)), rt=1.6)
        t.at("no time to step", FadeIn(T("no time", 2.6, .2, 54, BAD)))
        t.at("They cut his forehead", FadeIn(T("forehead, eyelid, eye", 2.6, -1.1, 46, BAD)))

    def p_open_3(self, t):
        self.show([FadeIn(self.card(["a medical journal", "BMJ Case Reports, 2021"], (-3.4, 1.5, 0), 5.0, 36))], rt=.3)
        t.at("a hand was moving", FadeIn(self.eye_((3.4, 1.5), 1.0)), FadeIn(T("first: only moving hands", 3.4, .2, 36, GREY_A)))
        t.at("at six metres", FadeIn(T("later: 6 m instead of 30 m", 3.2, -.6, 38, GREY_A)))
        t.at("He knew the safe", FadeIn(T("he knew the safe distance", 0, -1.7, 48, KEY)))
        t.at("hadn't kept it", FadeIn(T("he had not kept it", 0, -2.5, 48, BAD)))

    def p_open_4(self, t):
        self.show([], rt=.1)
        t.at("Most accidents", FadeIn(self.tag("never heard of the danger", (-3.1, 1.0), GREY_B, 36)))
        t.at("They happen because", FadeIn(self.tag("just this once", (3.4, 1.0), BAD, 50)))
        t.at("seemed unnecessary", FadeIn(T("the rule seemed unnecessary", 0, -1.2, 48, KEY)))

    def p_open_5(self, t):
        self.show([FadeIn(self.whoop((-3.4, .7), 1.4))], rt=.3)
        t.at("fifty grams", FadeIn(T("50 g, plastic rings", -3.4, -1.0, 44, GOOD)))
        t.at("a battery that can burn", FadeIn(self.cell((2.6, 1.3), .9)), FadeIn(self.flame((2.6, 1.7), .55)))
        t.at("Software that you've", FadeIn(self.laptop((3.2, -1.3), .75, ("new software",), KEY, 40)))

    def p_open_6(self, t):
        self.show([FadeIn(T("no formulas", 0, 2.1, 50, GOOD))], rt=.3)
        t.at("what happens, and why", FadeIn(self.block("what and why", (-3.4, .3), KEY, 4.2, 1.4, 46)))
        t.at("make a habit", FadeIn(self.arrow_((-1.1, .3), (1.1, .3))), FadeIn(self.block("a habit", (3.4, .3), GOOD, 4.2, 1.4, 46)))
        t.at("when you're tired", FadeIn(T("it works when you are tired", 0, -1.6, 44)))

    def arrow_(self, a, b, c=WHITE):
        return ok(arrow2(pic(a), pic(b), c, sw=9, tip=.3))

    def p_open_7(self, t):
        self.show([FadeIn(T("at the end you know", 0, 2.4, 42, GREY_A))], rt=.3)
        self.steps(t, [("treat the battery", "how to treat the battery"), ("the propellers come off", "when the propellers come off"), ("the kill switch does", "what the kill switch does"), ("do alone", "what the drone does alone"), ("a short list", "a short list for each session")], -4.4, 1.5, .95, 44)

    # ============================================================ 1 - three walls
    def pond(self):
        return VGroup(self.floor(-2.2), ok(Ellipse(width=3.6, height=.5, stroke_width=0, fill_color="#3f7fb5", fill_opacity=1).move_to([4.0, -2.2, 0])), self.person((-4.2, -1.45), .65, KEY))

    def p_swiss_1(self, t):
        self.show([], rt=.1)
        t.at("a small child", FadeIn(self.pond()))
        t.at("don't go near", FadeIn(T("don't go near the water!", -2.2, .6, 46, KEY)))
        t.at("Is that enough", FadeIn(T("enough?", 3.8, .6, 52, BAD)))

    def wall(self, x, c, s, h=2.2, y=-1.0, size=36):
        g = VGroup(*[Rectangle(width=.42, height=.2, color="#0c1a2e", stroke_width=2, fill_color=c, fill_opacity=1).move_to([x + .1 * (-1) ** j, y - h / 2 + .1 + .2 * j, 0]) for j in range(int(h / .2))])
        return ok(VGroup(g, txt(s, size, c).move_to([x, y + h / 2 + .4, 0])))

    def p_swiss_2(self, t):
        self.show([FadeIn(self.pond())], rt=.3)
        t.at("build a fence", FadeIn(self.wall(.2, POWER, "a fence")))
        t.at("stay close", FadeIn(self.person((-2.4, -1.05), 1.0, GOOD)), FadeIn(T("you", -2.4, .5, 38, GOOD)))
        t.at("The child forgets", FadeIn(T("each one can fail", 0, 2.2, 46, BAD)))
        t.at("on the same afternoon", FadeIn(T("all three at once: rare", 0, 1.35, 46, KEY)))

    def three(self, names=("wall 1", "wall 2", "wall 3"), c=(SENSE, KEY, GOOD), h=3.0):
        return [self.wall(x, q, s, h, -.6, 40) for x, s, q in zip((-4.2, 0, 4.2), names, c)]

    def p_swiss_3(self, t):
        w = self.three()
        self.show([FadeIn(w[0])], rt=.3)
        t.at("one single wall", FadeIn(self.arrow_((-6.4, -.6), (-4.6, -.6), BAD)))
        t.at("You build several", FadeIn(w[1]), FadeIn(w[2]))
        t.at("depend on each other", FadeIn(T("independent walls", 0, -2.7, 46, KEY)))

    def p_swiss_4(self, t):
        self.show([], rt=.1)

    def p_swiss_5(self, t):
        self.show([], rt=.1)
        t.at("a limit for the motors", FadeIn(self.wall(-2.6, KEY, "motor limit", 2.6, -.3, 40)))
        t.at("an emergency stop", FadeIn(self.wall(2.6, KEY, "emergency stop", 2.6, -.3, 40)))
        t.at("if the code hangs", FadeIn(self.cross_((-2.6, -.3), 3.0)), FadeIn(self.cross_((2.6, -.3), 3.0)), FadeIn(T("the code hangs", 0, -2.2, 44, BAD)))
        t.at("painted twice", FadeIn(T("one wall, painted twice", 0, 2.3, 50)))

    def p_swiss_6(self, t):
        w = self.three(("plastic, distance", "your hand", "software"))
        self.show([], rt=.1)
        t.at("distance and plastic", FadeIn(w[0]))
        t.at("Rings, glasses", FadeIn(T("works without electricity", -3.8, 2.3, 34, SENSE)))
        t.at("your hand", FadeIn(w[1]))
        t.at("watches itself", FadeIn(w[2]))

    def p_swiss_7(self, t):
        w = self.three(("", "", ""))
        self.show([FadeIn(VGroup(*[x[0] for x in w]))], rt=.3)
        t.at("one mistake", FadeIn(self.arrow_((-6.4, -.6), (-4.6, -.6), BAD)), FadeIn(T("one mistake", -5.3, -1.2, 32, BAD)))
        t.at("The best walls", FadeIn(T("the best walls need no software", 0, 1.9, 48, KEY)))

    # ============================================================ 2 - the battery
    def p_battery_1(self, t):
        b = self.cell((0, -.1), 1.7)
        self.show([FadeIn(T("the strongest part?", 0, 2.2, 44, GREY_A))], rt=.3)
        t.at("It's silver", FadeIn(b))
        t.at("what's in there", FadeIn(T("what is in there?", 0, -2.2, 50, KEY)))

    def p_battery_2(self, t):
        self.show([], rt=.1)
        t.at("Five hundred and eighty", FadeIn(tex(r"0.58\ \mathrm{A\,h} \times 3.8\ \mathrm{V}", size=64).move_to([-3.2, 1.8, 0])))
        t.at("two point two watt", FadeIn(tex(r"= 2.2\ \mathrm{W\,h}", size=64, color=KEY).move_to([-3.2, .7, 0])))
        t.at("eight thousand joules", FadeIn(tex(r"\approx 8000\ \mathrm{J}", size=64, color=KEY).move_to([-3.2, -.4, 0])))
        d = self.whoop((3.6, -2.1), .7)
        t.at("lift the drone", FadeIn(d), FadeIn(ok(DoubleArrow([5.6, -2.5, 0], [5.6, 2.4, 0], buff=0, color=GOOD, stroke_width=8, tip_length=.28))), rt=.5)
        t.do(self.go(d, lambda a: self.whoop((3.6, -2.1 + 4.0 * a), .7)), rt=2.2)
        t.at("sixteen kilometres", FadeIn(T("16 km", 3.6, 0, 64, GOOD)))

    def p_battery_3(self, t):
        self.show([FadeIn(self.cell((-4.6, 1.2), .9))], rt=.3)
        t.at("gets damaged", FadeIn(self.cross_((-4.6, 1.2), 1.4)))
        t.at("The cell gets hot", FadeIn(self.block("hot", (0, 1.4), POWER, 2.6, 1.1, 46)))
        t.at("makes the reaction faster", FadeIn(self.block("faster", (3.4, -.6), KEY, 2.6, 1.1, 46)), FadeIn(self.arrow_((1.0, .75), (2.7, .05))))
        t.at("makes more heat", FadeIn(self.block("more heat", (-.2, -2.2), BAD, 2.9, 1.1, 46)), FadeIn(self.arrow_((2.6, -1.25), (1.3, -1.85))), FadeIn(self.arrow_((-.2, -1.55), (-.1, .75))), rt=.6)
        t.at("thermal runaway", FadeIn(T("thermal runaway", 3.9, 2.2, 42, BAD)))
        t.at("smoke, or fire", FadeIn(self.flame((-4.6, 1.75), .55)))

    def p_battery_4(self, t):
        self.show([], rt=.1)
        t.at("three reasons", FadeIn(VGroup(*[self.tag("?", (x, -1.2), KEY, 60) for x in (-2.4, 0, 2.4)])))

    def p_battery_5(self, t):
        self.show([], rt=.1)
        t.at("Too much charge", FadeIn(self.cell((-4.6, 1.6), .7, 1.0, BAD)), FadeIn(T("too much charge", -4.4, .5, 38, BAD)), rt=.5)
        t.at("A short circuit", FadeIn(self.cell((-.4, 1.6), .7)), FadeIn(ok(Line([.3, 2.3, 0], [1.5, 1.5, 0], color=GREY_A, stroke_width=16))), FadeIn(T("short circuit", 0, .5, 38, BAD)), rt=.5)
        t.at("damage from outside", FadeIn(self.cell((3.9, 1.6), .7)), FadeIn(self.cross_((3.9, 1.6), 1.0)), FadeIn(T("damage", 4.2, .5, 38, BAD)), rt=.5)
        t.at("you may see nothing", FadeIn(T("after a crash: nothing to see", 0, -1.0, 46)))
        t.at("hours later", FadeIn(T("fire hours or days later", 0, -2.0, 50, BAD)))

    def p_battery_6(self, t):
        b = self.cell((-2.6, .2), 1.5)
        self.show([FadeIn(b)], rt=.3)
        t.at("it can swell up", self.go(b, lambda a: self.cell((-2.6, .2), 1.5, fat=.45 * a)), rt=1.8)
        t.at("it's over", FadeIn(T("a pillow: it is over", 3.4, 2.0, 44, BAD)))
        t.at("You don't charge", FadeIn(self.cross_((1.9, .4), .9)), FadeIn(T("charge", 3.9, .4, 46)))
        t.at("you don't poke", FadeIn(self.cross_((1.9, -.8), .9)), FadeIn(T("open it", 3.9, -.8, 46)))

    def p_battery_7(self, t):
        self.show([], rt=.1)
        bag = ok(VGroup(RoundedRectangle(width=3.8, height=2.4, corner_radius=.2, color=WHITE, stroke_width=5, fill_color="#8d97a6", fill_opacity=1).move_to([-3.2, 0, 0]), Line([-5.0, .85, 0], [-1.4, .85, 0], color="#4b5563", stroke_width=10)))
        t.at("in the safety bag", FadeIn(bag), FadeIn(self.cell((-3.4, -.2), .8)), FadeIn(T("the bag", -3.2, 1.8, 42, GOOD)))
        t.at("something that cannot burn", FadeIn(ok(VGroup(*[Rectangle(width=1.0, height=.35, color="#3a4250", stroke_width=4, fill_color="#c9ced8", fill_opacity=1).move_to([-5.7 + 1.0 * i, -1.45, 0]) for i in range(6)]))), FadeIn(T("tiles or stone", -3.2, -2.3, 42, GOOD)))
        t.at("Never on a carpet", FadeIn(self.cross_((1.6, 1.4), .9)), FadeIn(T("carpet, sofa", 4.0, 1.4, 44, BAD)))
        t.at("stay in the room", FadeIn(self.person((2.2, -.9), .9, GOOD)), FadeIn(T("stay there", 4.6, -.7, 44, GOOD)))

    def volts(self, x, v, c, s):
        """A battery as a glass that is filled up to v volts (3 to 4.5 V)."""
        h = lambda q: 3.2 * (q - 3.0) / 1.5  # noqa: E731
        return ok(VGroup(Rectangle(width=1.5, height=3.2, color=WHITE, stroke_width=5).move_to([x, -.6, 0]), Rectangle(width=1.38, height=h(v), stroke_width=0, fill_color=c, fill_opacity=.9).move_to([x, -2.2, 0], aligned_edge=DOWN), txt(f"{v} V", 42, WHITE).move_to([x, 1.45, 0]), txt(s, 36, c).move_to([x, -2.65, 0])))

    def p_battery_8(self, t):
        self.show([FadeIn(T("full is not always the same", 0, 2.4, 44, GREY_A))], rt=.3)
        t.at("high voltage kind", FadeIn(self.volts(-4.4, 4.35, POWER, "ours: LiHV")))
        t.at("look at it every time", FadeIn(T("look at the switch", 0, .6, 42, KEY)), FadeIn(T("each time", 0, -.2, 42, KEY)))
        t.at("full at four point two", FadeIn(self.volts(4.4, 4.2, GREY_A, "normal")))
        t.at("is too much", FadeIn(self.cross_((2.9, .4), 1.0)))

    def p_battery_9(self, t):
        self.show([FadeIn(self.cell((-4.8, .3), .9, 1.0)), FadeIn(self.cell((-1.2, .3), .9, 1.0))], rt=.3)
        t.at("three weeks", FadeIn(T("3 weeks", 4.2, .3, 60, KEY)))
        t.at("What do you do", FadeIn(T("what do you do with them?", 0, -1.8, 48)))

    def p_battery_10(self, t):
        a = self.cell((-3.2, .8), 1.4, 1.0)
        self.show([FadeIn(a)], rt=.3)
        t.at("three point eight", self.go(a, lambda q: self.cell((-3.2, .8), 1.4, 1 - .5 * q)), rt=1.6)
        t.do(FadeIn(T("3.8 V for the shelf", 3.4, .9, 48, GOOD)), rt=.5)
        t.at("the contacts get a cover", FadeIn(self.tag("cover the contacts", (0, -1.6), KEY, 44)))

    def p_battery_11(self, t):
        bin_ = ok(VGroup(Polygon([-4.6, .9, 0], [-2.2, .9, 0], [-2.5, -1.6, 0], [-4.3, -1.6, 0], color=WHITE, stroke_width=5, fill_color="#4b5563", fill_opacity=1), Line([-4.8, 1.05, 0], [-2.0, 1.05, 0], color=WHITE, stroke_width=11)))
        self.show([FadeIn(bin_)], rt=.3)
        t.at("the normal waste", FadeIn(self.cross_((-3.4, -.3), 3.0)))
        t.at("a place that collects", FadeIn(self.tag("battery collection", (3.0, 1.0), GOOD, 46)))
        t.at("if it's damaged", FadeIn(self.tag("damaged? say so", (3.0, -.8), BAD, 46)))

    def p_battery_12(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Charge in the bag", "in the bag, on tiles", GOOD), ("the right setting", "the right setting", KEY), ("stay in the room", "stay in the room", SENSE), ("A swollen cell", "swollen: finished", BAD), ("half full", "shelf: half full", POWER)], 0, 2.0, 1.0, 50)

    # ============================================================ 3 - the propellers
    def p_props_1(self, t):
        m = self.blades((0, 0), 2.0)
        self.show([FadeIn(m)], rt=.3)
        t.at("weighs almost nothing", FadeIn(T("light", -4.6, .3, 54, GREY_A)))
        t.at("But it's fast", FadeIn(T("fast", 4.6, .3, 64, BAD)), Rotate(m, 3 * TAU, about_point=ORIGIN, rate_func=linear), rt=2.0)

    def p_props_2(self, t):
        self.show([FadeIn(self.blades((-4.6, .9), 1.2)), FadeIn(ok(Circle(1.25, color=GREY_B, stroke_width=5).move_to([-4.6, .9, 0])))], rt=.3)
        t.at("forty five millimetres", FadeIn(T("45 mm", -4.6, -.9, 44, KEY)))
        t.at("fourteen centimetres", FadeIn(tex(r"\pi \times 4.5\ \mathrm{cm} \approx 14\ \mathrm{cm}", size=58).move_to([1.9, 2.0, 0])))
        t.at("forty thousand times", FadeIn(tex(r"40\,000 / \mathrm{min} \approx 667 / \mathrm{s}", size=58).move_to([1.9, .8, 0])))
        t.at("ninety four metres", FadeIn(tex(r"0.14\ \mathrm{m} \times 667 / \mathrm{s} \approx 94\ \mathrm{m/s}", size=58, color=KEY).move_to([1.9, -.4, 0])))
        t.at("three hundred and forty", FadeIn(T("almost 340 km/h", 1.9, -1.9, 60, BAD)))

    def p_props_3(self, t):
        self.show([], rt=.1)
        t.at("is a knife", FadeIn(T("a knife", 0, 2.2, 56, BAD)))
        g = ok(VGroup(*[Rectangle(width=2.0, height=.36, color=WHITE, stroke_width=3, fill_color=BAD if i < 3 else GREY_D, fill_opacity=1).move_to([-3.6 + 2.4 * i, .4, 0]) for i in range(4)]))
        t.at("three quarters were cuts", FadeIn(g), FadeIn(T("almost 3 of 4 injuries: cuts", 0, -.4, 44)))
        t.at("The fingers", FadeIn(T("most often: the fingers", 0, -1.8, 54, KEY)))

    def p_props_4(self, t):
        self.show([], rt=.1)
        t.at("Why the fingers", FadeIn(self.palm((0, -1.2), 1.2)))

    def p_props_5(self, t):
        d = self.whoop((0, -.8), 1.5, spin=False)
        self.show([FadeIn(self.desk(-1.75)), FadeIn(d)], rt=.3)
        t.at("You pick it up", FadeIn(self.finger((-1.7, -.4), 1.0, -12)))
        t.at("a motor starts", FadeOut(d), FadeIn(self.whoop((0, -.8), 1.5)), FadeIn(self.alarm((4.6, .9), 1.0)), rt=.4)
        t.at("You were repairing", FadeIn(T("not flying: repairing", 0, 2.2, 50, KEY)))

    def p_props_6(self, t):
        d = self.whoop((-2.6, -.8), 1.5, spin=False)
        self.show([FadeIn(self.desk(-1.75, -6.3, 1.0)), FadeIn(d)], rt=.3)
        t.at("the propellers are off", FadeOut(d), FadeIn(self.whoop((-2.6, -.8), 1.5, props=False)), FadeIn(T("at the desk: propellers off", 0, 2.1, 54, KEY)), rt=.6)
        t.at("Always", FadeIn(T("always", 4.0, .6, 64, BAD)))
        t.at("When you connect a battery", FadeIn(self.cell((3.4, -1.0), .8)))

    def p_props_7(self, t):
        self.show([FadeIn(T("2 minutes, each time", 0, 2.2, 48, KEY))], rt=.3)
        t.at("a whole group of accidents", FadeIn(self.tag("a whole group of accidents", (0, .9), BAD, 44)), FadeIn(self.cross_((0, .9), 2.4)))
        t.at("start all the motors", FadeIn(VGroup(*[self.motor((-4.2 + 2.8 * i, -1.2), .9) for i in range(4)])))
        t.at("a small noise", FadeIn(T("only a small noise", 0, -2.6, 42, GOOD)))

    def p_props_8(self, t):
        self.show([FadeIn(T("when do they go on?", 0, 2.4, 44, KEY))], rt=.3)
        t.at("to the hinge", FadeIn(self.hinge((-4.5, .7), 0, .9)), FadeIn(T("hinge", -4.5, -1.9, 42, GOOD)), rt=.5)
        t.at("to the ball", FadeIn(self.ballstand((0, .4), 0, .9)), FadeIn(T("ball", 0, -2.2, 42, GOOD)), rt=.5)
        t.at("to the string", FadeIn(self.tether((4.5, .9), -1.4, 0, .9)), FadeIn(T("string", 4.5, -1.9, 42, GOOD)), rt=.5)

    def p_props_9(self, t):
        self.show([], rt=.1)
        t.at("the safety glasses", FadeIn(self.eye_((-3.0, .9), 1.5, goggles=True)))
        t.at("Everybody in the room", FadeIn(VGroup(*[self.person((1.4 + 1.7 * i, .8), .9) for i in range(3)])))
        t.at("where the piece will fly", FadeIn(ok(VGroup(*[arrow2([0, -1.7, 0], [2.0 * np.cos(a), -1.7 + 1.0 * np.sin(a), 0], BAD, sw=8, tip=.25) for a in np.radians((10, 50, 130, 170))]))))
        t.at("The doctors", FadeIn(T("for the pilot, and for people nearby", 0, -2.6, 42, GOOD)))

    def p_props_10(self, t):
        self.show([FadeIn(self.finger((-3.6, -.6), .9)), FadeIn(self.eye_((3.2, .5), 1.2))], rt=.3)
        t.at("A finger heals", FadeIn(self.tick((-3.6, -1.5), 1.3)))
        t.at("An eye often", FadeIn(self.cross_((3.2, -1.3), 1.3)))
        t.at("four euros", FadeIn(T("glasses: about 4 €", 0, -2.6, 48, KEY)))

    def p_props_11(self, t):
        self.show([], rt=.1)
        t.at("At the desk", FadeIn(self.block("at the desk", (-3.2, 1.2), GREY_A, 3.8, 1.2, 44)), FadeIn(self.block("off", (3.2, 1.2), BAD, 3.8, 1.2, 54)), FadeIn(self.arrow_((-1.1, 1.2), (1.1, 1.2))))
        t.at("only when the drone", FadeIn(self.block("fixed", (-3.2, -.8), GREY_A, 3.8, 1.2, 44)), FadeIn(self.block("on, with glasses", (3.2, -.8), GOOD, 3.8, 1.2, 44)), FadeIn(self.arrow_((-1.1, -.8), (1.1, -.8))))

    # ============================================================ 4 - the switch
    def p_kill_1(self, t):
        self.show([FadeIn(self.remote((-3.2, -.2), 1.5))], rt=.3)
        t.at("the motors stop", FadeIn(self.whoop((3.6, .8), 1.1, spin=False)))
        t.at("a perfect solution", FadeIn(T("perfect?", 3.6, -.7, 50, GREY_A)))
        t.at("It isn't", FadeIn(T("not for everything", 3.6, -1.7, 48, BAD)))

    def p_kill_2(self, t):
        self.show([FadeIn(self.floor()), FadeIn(self.whoop((-1.6, .7), 1.2)), FadeIn(ok(DoubleArrow([-4.4, -2.35, 0], [-4.4, .7, 0], buff=0, color=WHITE, stroke_width=8, tip_length=.26))), FadeIn(T("1.20 m", -5.5, -.8, 42))], rt=.3)
        t.at("You flip the switch", FadeIn(self.remote((4.2, -.6), .9, kill=True)))
        t.at("What happens next", FadeIn(T("what happens next?", 1.4, 2.3, 48, KEY)))

    def p_kill_3(self, t):
        d = self.whoop((-1.6, .7), 1.2, spin=False)
        self.show([FadeIn(self.floor()), FadeIn(d)], rt=.1)
        t.at("It falls", self.go(d, lambda a: self.whoop((-1.6, .7 - 2.45 * a * a), 1.2, spin=False)), rt=.5)
        t.at("an exclamation mark", FadeIn(T("“it will start to fall!”", 2.6, 1.9, 44, BAD)))
        t.at("After half a second", FadeIn(tex(r"0.5\ \mathrm{s}", size=70, color=KEY).move_to([3.6, .6, 0])))
        t.at("five metres per second", FadeIn(tex(r"\approx 5\ \mathrm{m/s}", size=70, color=KEY).move_to([3.6, -.6, 0])), FadeIn(T("like a bicycle", 3.6, -1.6, 40, GREY_A)))

    def p_kill_4(self, t):
        self.show([FadeIn(self.floor(color="#b98cc0")), FadeIn(self.whoop((-3.4, -1.65), 1.2, 180, spin=False)), FadeIn(T("50 g on a blanket: fine", -2.6, .3, 40, GOOD))], rt=.3)
        t.at("a drone that flies into", FadeIn(self.person((4.6, -1.0), 1.1)), FadeIn(self.whoop((2.6, -.1), .7)))
        t.at("in doubt, flip it", FadeIn(T("in doubt: flip it", 0, 2.2, 60, KEY)))
        t.at("buy a new one", FadeIn(T("a drone can be replaced", 0, 1.3, 42)))

    def p_kill_5(self, t):
        self.show([FadeIn(T("not tried: only a hope", 0, 2.3, 46, BAD))], rt=.3)
        X = (-4.8, -1.6, 1.6, 4.8)
        for w, s, x, c in zip(("take the propellers off", "arm the motors", "flip the switch", "stop at once"), ("props off", "arm, run", "flip", "all 4 stop"), X, (KEY, POWER, BAD, GOOD)):
            t.at(w, FadeIn(self.block(s, (x, .4), c, 2.8, 1.3, 40)), rt=.6)
        t.at("Only after that", FadeIn(T("then you begin", 0, -1.6, 50, GOOD)))

    def p_kill_6(self, t):
        self.show([], rt=.1)
        t.at("Do you really", FadeIn(self.remote((0, -1.6), .9)))

    def p_kill_7(self, t):
        self.show([FadeIn(T("yes", -5.0, 2.0, 70, GOOD))], rt=.3)
        self.rows(t, [("loaded new code", "new code, forgotten?", KEY), ("the battery of the remote", "remote battery low?", POWER), ("came loose", "something loose?", SENSE)], 1.4, 2.0, 1.1, 48)
        t.at("what has changed", FadeIn(T("you do not know what has changed", 0, -1.8, 46, BAD)))

    def p_kill_8(self, t):
        self.show([], rt=.1)
        t.at("No kill switch", FadeIn(self.tag("no kill switch, no test", (0, 1.2), BAD, 64)))
        t.at("the session is over", FadeIn(T("it fails? the session is over", 0, -.6, 48)))
        t.at("look for the reason", FadeIn(T("look for the reason", 0, -1.7, 46, KEY)))

    def p_kill_9(self, t):
        self.show([FadeIn(self.person((-3.6, -.1), 1.4, KEY)), FadeIn(self.remote((-3.6, .1), .5))], rt=.3)
        t.at("the safety pilot", FadeIn(T("safety pilot", -3.6, 2.2, 46, KEY)))
        t.at("don't look at the laptop", FadeIn(self.laptop((3.2, .5), .9)), FadeIn(self.cross_((3.2, .5), 2.4)))
        t.at("The diary writes", FadeIn(T("the diary writes it down", 3.0, -1.9, 42, GOOD)))

    def p_kill_10(self, t):
        d = self.whoop((-3.4, 1.2), 1.2, spin=False)
        self.show([FadeIn(self.floor(-2.4, -6.4, -.6)), FadeIn(d)], rt=.2)
        t.at("makes the drone fall", self.go(d, lambda a: self.whoop((-3.4, 1.2 - 2.95 * a * a), 1.2, spin=False)), rt=.6)
        t.at("when you're in doubt", FadeIn(T("in doubt: flip it", 3.0, 1.2, 50, KEY)))
        t.at("at the start of every", FadeIn(T("test it each session", 3.0, -.2, 46, GOOD)))
        t.at("without propellers", FadeIn(T("without propellers", 3.0, -1.2, 46, GOOD)))

    # ============================================================ 5 - when nobody has time
    def p_alone_1(self, t):
        self.show([], rt=.1)
        for w, s, x, c in (("to notice something", "notice", -4.4, SENSE), ("to understand it", "understand", -.4, KEY), ("to move your finger", "move", 3.6, POWER)):
            t.at(w, FadeIn(self.block(s, (x, 1.2), c, 3.4, 1.2, 46)), rt=.5)
        t.at("your hand is too slow", FadeIn(T("too slow for fast problems", 0, -.4, 48, BAD)))
        t.at("watch itself", FadeIn(T("the software watches itself", 0, -1.8, 50, GOOD)))

    def p_alone_2(self, t):
        self.show([], rt=.1)
        t.at("a failsafe", FadeIn(T("failsafe", 0, 2.0, 66, KEY)))
        t.at("something that you can detect", FadeIn(self.block("detect", (-3.4, 0), SENSE, 3.8, 1.4, 50)))
        t.at("what the drone does", FadeIn(self.block("react", (3.4, 0), POWER, 3.8, 1.4, 50)), FadeIn(self.arrow_((-1.3, 0), (1.3, 0))))
        t.at("a whole list of them", FadeIn(T("professional software: a whole list", 0, -1.8, 42, GREY_A)))

    def p_alone_3(self, t):
        self.show([FadeIn(self.hinge((-4.2, .6), 0, 1.0))], rt=.3)
        self.rows(t, [("The radio link is lost", "radio lost", SENSE), ("doesn't trust itself", "filter unsure", KEY), ("leans too far", "leans too far", POWER)], 2.8, 2.0, 1.0, 48)
        t.at("the motors go off", FadeIn(T("motors off", 2.8, -1.7, 62, BAD)))

    def p_alone_4(self, t):
        self.show([FadeIn(self.hinge((-4.2, .7), 0, .95)), FadeIn(self.tick((-4.2, -2.3), 1.0))], rt=.3)
        t.at("what about free flight", FadeIn(self.floor(-1.8, .4, 6.4)), FadeIn(self.whoop((3.2, .6), 1.1)))
        t.at("If the radio link breaks", FadeIn(T("radio lost", 3.2, 2.1, 46, BAD)))
        t.at("cut the motors", FadeIn(T("motors off?", 3.2, -.6, 50, KEY)))

    def p_alone_5(self, t):
        self.show([FadeIn(T("no", 0, 2.3, 60, BAD))], rt=.3)
        t.at("The drone is fine", FadeIn(T("the drone is fine", 0, 1.4, 44, GOOD)))
        t.at("control is really lost", FadeIn(self.block("control lost, or switch", (-3.3, .1), BAD, 5.4, 1.1, 42)), FadeIn(T("motors off", -3.3, -1.2, 50, BAD)))
        t.at("For everything else", FadeIn(self.block("everything else", (3.3, .1), GOOD, 5.4, 1.1, 42)))
        t.at("keeps itself level", FadeIn(T("level, less thrust, land", 3.3, -1.2, 44, GOOD)))

    def p_alone_6(self, t):
        plane = ok(VGroup(Ellipse(width=4.0, height=.6, stroke_width=0, fill_color=GREY_B, fill_opacity=1), Polygon([-.5, 0, 0], [.6, 0, 0], [-.7, -1.0, 0], [-1.1, -1.0, 0], stroke_width=0, fill_color=GREY_A, fill_opacity=1), Polygon([-1.9, .1, 0], [-1.4, .1, 0], [-1.9, .9, 0], [-2.2, .9, 0], stroke_width=0, fill_color=GREY_A, fill_opacity=1)).move_to([-3.6, 1.6, 0]))
        self.show([FadeIn(plane)], rt=.3)
        t.at("one instrument fails", FadeIn(T("one instrument fails", 2.8, 2.1, 46, BAD)))
        t.at("The crew lands", FadeIn(self.floor(-2.4, color=GREY_B)), plane.animate.shift(4.4 * RIGHT + 3.0 * DOWN), FadeIn(T("engines stay on", 2.8, 1.1, 46, GOOD)), rt=2.5)
        t.at("a reason to land", FadeIn(T("a reason to land", -3.4, .2, 50, KEY)))

    def p_alone_7(self, t):
        self.show([FadeIn(T("a reason to land", 0, 2.3, 46, GOOD))], rt=.3)
        self.rows(t, [("The laser sends no", "laser silent for 0.1 s", BAD), ("The drone climbs", "higher than 1.5 m", KEY), ("Or the radio link", "radio gone", SENSE)], -2.2, 1.2, 1.0, 46)
        t.at("with a cup of tea", FadeIn(self.cup((4.6, .3), .9)), FadeIn(T("decide at the desk", 0, -2.2, 48)))

    def p_alone_8(self, t):
        self.show([], rt=.1)
        d = self.whoop((-3.2, 1.2), 1.1)
        t.at("sinks too fast", FadeIn(d), FadeIn(self.floor()), FadeIn(self.arrow_((-5.4, 1.6), (-5.4, .2), BAD)), rt=.5)
        t.at("so less power", FadeIn(T("less power?", 2.8, 1.6, 50, KEY)))
        t.at("sink even faster", self.go(d, lambda a: self.whoop((-3.2, 1.2 - 2.9 * a * a), 1.1)), FadeIn(self.cross_((5.4, 1.6), 1.2)), rt=1.0)
        t.at("it needs more thrust", FadeIn(T("more thrust", 2.8, -.2, 62, GOOD)))

    def p_alone_9(self, t):
        self.show([FadeIn(T("test each one, without propellers", 0, 2.3, 44, KEY))], rt=.3)
        self.rows(t, [("cover the laser", "cover the laser", BAD), ("turn off the remote", "remote off", SENSE), ("tilt the drone", "tilt it by hand", POWER)], -3.4, 1.1, 1.0, 46)
        d = self.whoop((3.6, .3), .95, 0, spin=False, props=False)
        t.do(FadeIn(d), rt=.4)
        t.do(self.go(d, lambda a: self.whoop((3.6, .3), .95, 55 * a, spin=False, props=False)), rt=1.2)
        t.at("write down what they did", FadeIn(T("write it down", 3.6, -1.7, 44)))
        t.at("only a comment", FadeIn(T("not tested: only a comment in the code", 0, -2.6, 42, BAD)))

    def p_alone_10(self, t):
        self.show([], rt=.1)
        t.at("When control is lost", FadeIn(T("control lost: motors off", 0, 1.8, 54, BAD)))
        t.at("When only a part fails", FadeIn(T("a part fails: land gently", 0, .4, 54, GOOD)))
        t.at("Decide it at the desk", FadeIn(T("decide at the desk, test every case", 0, -1.2, 46, KEY)))

    # ============================================================ 6 - a room, a string, a blanket
    def p_room_1(self, t):
        self.show([], rt=.1)
        sq = ok(VGroup(Square(4.2, color=WHITE, stroke_width=6, fill_color="#33414f", fill_opacity=1).move_to([-3.2, -.1, 0])))
        t.at("a free area", FadeIn(sq))
        t.at("three by three metres", FadeIn(T("3 m", -3.2, -2.6, 44, KEY)), FadeIn(T("3 m", -5.95, -.1, 38, KEY)))
        t.at("something soft", FadeIn(T("soft", -3.2, -.1, 50, GOOD)))
        for w, s, y in (("No lamps", "lamps", 1.4), ("no glasses", "glasses", .2), ("no cat", "the cat", -1.0)):
            t.at(w, FadeIn(self.cross_((1.6, y), .9)), FadeIn(T(s, 3.8, y, 48)), rt=.5)

    def p_room_2(self, t):
        a = self.tether((-.6, .9), -2.4, 0, 1.0)
        self.show([FadeIn(self.floor()), FadeIn(a)], rt=.3)
        t.at("something heavy", FadeIn(T("heavy", -2.0, -1.9, 40, GREY_A)))
        t.at("an invisible bubble", FadeIn(ok(DashedVMobject(Arc(3.75, 0, PI, color=GOOD, stroke_width=6, arc_center=[-.6, -2.35, 0]), num_dashes=30))))
        t.at("you stand outside", FadeIn(self.person((5.2, -1.2), 1.0, KEY)), FadeIn(T("you", 5.2, .3, 42, KEY)))

    def p_room_3(self, t):
        self.show([], rt=.1)
        t.at("What does it depend", FadeIn(self.whoop((0, -.8), 1.0)))

    def p_room_4(self, t):
        self.show([FadeIn(self.floor()), FadeIn(self.tether((-3.4, -.1), -2.4, 0, .75))], rt=.3)
        t.at("one metre long", FadeIn(T("1 m", -4.2, -1.5, 42, GOOD)), FadeIn(ok(DashedVMobject(Arc(2.6, 0, PI, color=GOOD, stroke_width=6, arc_center=[-3.4, -2.35, 0]), num_dashes=24))))
        t.at("one metre and a half", FadeIn(self.person((2.0, -1.3), .95, KEY)), FadeIn(ok(DoubleArrow([-3.4, -2.75, 0], [2.0, -2.75, 0], buff=0, color=KEY, stroke_width=7, tip_length=.24))), FadeIn(T("1.5 m or more", 4.6, -1.4, 42, KEY)))
        t.at("also goes up", FadeIn(self.arrow_((-3.4, .6), (-3.4, 2.2), BAD)), FadeIn(T("also up", -1.9, 1.7, 44, BAD)))

    def p_room_5(self, t):
        self.show([], rt=.1)
        t.at("the colour of your blanket", FadeIn(ok(Line([-6.2, -2.0, 0], [.2, -2.0, 0], color=WHITE, stroke_width=22))), FadeIn(self.whoop((-3.6, 1.1), 1.1, eye=True)))
        t.at("The laser measures", FadeIn(self.beam((-2.8, .9), 2.8, 6)))
        t.at("sends back a lot", FadeIn(self.arrow_((-1.9, -1.7), (-1.9, .6), BAD)))
        t.at("one metre twenty", FadeIn(T("white, indoors", 3.6, 1.6, 42, GREY_A)), FadeIn(T("at least 1.20 m", 3.6, .5, 50, GOOD)))
        t.at("typically two metres", FadeIn(T("typically 2 m", 3.6, -.6, 50)))

    def p_room_6(self, t):
        self.show([FadeIn(ok(Line([-6.2, -2.0, 0], [.2, -2.0, 0], color="#3b3f46", stroke_width=22))), FadeIn(T("dark grey", -3.2, -2.6, 40, GREY_A))], rt=.3)
        t.at("only eighty centimetres", FadeIn(self.beam((-2.8, .3), 2.2, 6)), FadeIn(self.whoop((-3.6, .5), 1.1, eye=True)), FadeIn(T("typically 80 cm", 3.4, 1.5, 50, BAD)))
        t.at("hover exactly there", FadeIn(T("we hover at 80 cm", 3.4, .3, 48, KEY)))
        t.at("lose its height", FadeIn(T("the height is gone", 3.4, -1.1, 48, BAD)))

    def p_room_7(self, t):
        cl = ok(VGroup(Rectangle(width=5.6, height=3.6, stroke_width=0, fill_color="#eef1f5", fill_opacity=1).move_to([-3.0, 0, 0])))
        self.show([FadeIn(cl)], rt=.3)
        t.at("a soft blanket", FadeIn(T("a light sheet", 3.4, 1.6, 46, GOOD)), FadeIn(T("over a soft blanket", 3.4, .8, 40, GOOD)))
        r = np.random.default_rng(2).uniform(-1, 1, (16, 3))
        t.at("a few dark patches", FadeIn(ok(VGroup(*[Rectangle(width=.4 + .15 * c, height=.3, stroke_width=0, fill_color="#3b3f46", fill_opacity=1).rotate(3 * c).move_to([-3.0 + 2.4 * a, 1.45 * b, 0]) for a, b, c in r]))), FadeIn(T("dark patches: for the camera", 3.4, -.5, 34, SENSE)))
        t.at("in the lab for Module", FadeIn(T("you measure it: Module 9", 3.4, -1.8, 38, KEY)))

    def p_room_8(self, t):
        self.show([], rt=.1)
        t.at("One change per flight", FadeIn(T("one change per flight", 0, 2.1, 58, KEY)))
        for w, s, x, c in (("You change one number", "change 1", -4.4, POWER), ("you fly", "fly", 0, GOOD), ("you look at the diary", "look", 4.4, SENSE)):
            t.at(w, FadeIn(self.block(s, (x, .4), c, 3.2, 1.2, 46)), rt=.5)
        t.at("change three things", FadeIn(T("3 changes: you learn nothing", 0, -1.6, 48, BAD)))

    def p_room_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Three by three", "3 m by 3 m", KEY), ("a soft and light floor", "a soft, light floor", GOOD), ("a string that's", "a string shorter than your distance", SENSE), ("nobody inside", "nobody inside the bubble", BAD), ("only one change", "one change per flight", POWER)], 0, 2.0, 1.0, 48)

    # ============================================================ 7 - the law
    def p_law_1(self, t):
        self.show([FadeIn(self.tag("indoors, on a string", (-3.2, 1.2), GOOD, 46)), FadeIn(self.whoop((-3.2, -.8), 1.1))], rt=.3)
        door = ok(VGroup(Rectangle(width=2.0, height=3.6, color=WHITE, stroke_width=7, fill_color="#8a5a2b", fill_opacity=1).move_to([3.6, -.4, 0]), Dot([4.25, -.5, 0], radius=.1, color=KEY)))
        t.at("open the door", FadeIn(door))
        t.at("what changes then", FadeIn(T("what changes?", 3.6, 2.2, 48, KEY)))

    def p_law_2(self, t):
        self.show([FadeIn(T("registration in Germany", 0, 2.3, 46, GREY_A))], rt=.3)
        t.at("two hundred and fifty", FadeIn(self.tag("250 g or more", (-3.4, .8), KEY, 52)))
        t.at("a camera on board", FadeIn(self.tag("or a camera", (3.4, .8), KEY, 52)), FadeIn(T("or another sensor that records people", 0, -.4, 38, GREY_A)))
        t.at("Our drone weighs", FadeIn(self.whoop((-1.8, -1.9), .9)), FadeIn(T("50 g", 1.4, -1.9, 56, GOOD)))

    def p_law_3(self, t):
        self.show([], rt=.1)
        t.at("Does it count", FadeIn(self.whoop((0, -.9), 1.3, eye=True)))

    def p_law_4(self, t):
        self.show([], rt=.1)
        t.at("record personal data", FadeIn(self.block("a patch of floor", (-3.4, 1.3), SENSE, 4.4, 1.2, 44)))
        t.at("only a movement", FadeIn(self.block("a movement", (3.4, 1.3), GOOD, 4.4, 1.2, 44)), FadeIn(self.arrow_((-1.0, 1.3), (1.0, 1.3))))
        t.at("it doesn't count", FadeIn(T("probably does not count", 0, -.2, 48)))
        t.at("ask them", FadeIn(T("not sure: ask the authority", 0, -1.6, 50, KEY)))

    def p_law_5(self, t):
        self.show([], rt=.1)
        t.at("liability insurance", FadeIn(self.tag("liability insurance", (0, 1.8), BAD, 60)))
        t.at("no lower limit", FadeIn(T("no lower limit: 50 g, too", 0, .3, 50, KEY)))
        t.at("some don't", FadeIn(T("some contracts include drones, some do not", 0, -1.0, 40, GREY_A)))
        t.at("read yours", FadeIn(T("read yours, or call", 0, -2.1, 50, GOOD)))

    def p_law_6(self, t):
        self.show([FadeIn(T("you built it yourself", 0, 2.2, 48, GREY_A))], rt=.3)
        t.at("Below two hundred", FadeIn(self.tag("< 250 g", (-4.2, .7), GOOD, 54)))
        t.at("nineteen metres per second", FadeIn(self.tag("not faster than 19 m/s", (2.0, .7), KEY, 54)))
        t.at("nobody else can tell", FadeIn(T("nobody else can tell you how fast it is", 0, -1.2, 46, BAD)))

    def p_law_7(self, t):
        self.show([FadeIn(T("indoors?", 0, 2.2, 54, KEY))], rt=.3)
        t.at("The authority in Estonia", FadeIn(self.block("Estonia: not covered", (-3.4, .6), GOOD, 5.6, 1.3, 42)))
        t.at("For Germany", FadeIn(self.block("Germany: not verified", (3.4, .6), BAD, 5.6, 1.3, 42)))
        t.at("Ask your insurance", FadeIn(T("ask your insurance company", 0, -1.4, 50)))

    def p_law_8(self, t):
        self.show([], rt=.1)
        t.at("December twenty twenty six", FadeIn(T("found in December 2026", 0, 1.4, 54, GREY_A)))
        t.at("open them", FadeIn(T("read the links again on that day", 0, -.3, 52, KEY)))

    def p_law_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("You need insurance", "insurance: also for 50 g", BAD), ("Registration begins", "registration: 250 g, or a camera", KEY), ("before you fly outdoors", "outdoors: check the rules again", GOOD)], 0, 1.4, 1.4, 50)

    # ============================================================ 8 - one page
    def page(self, items=(), n=9):
        """The list on one page; items: (line number, words, colour)."""
        g = VGroup(Rectangle(width=6.6, height=5.6, stroke_width=0, fill_color="#f3f1e8", fill_opacity=1).move_to([-2.9, -.2, 0]))
        for k in range(n):
            g.add(Square(.3, color="#444", stroke_width=5).move_to([-5.7, 2.1 - .56 * k, 0]))
        return ok(g)

    def item(self, k, s, c="#1c2530"):
        y = 2.1 - .56 * k
        return ok(VGroup(txt(s, 32, c).move_to([-5.3, y, 0], aligned_edge=LEFT), VMobject(color="#2c8a3d", stroke_width=9).set_points_as_corners([[-5.82, y, 0], [-5.72, y - .12, 0], [-5.5, y + .2, 0]])))

    ITEMS = ("area free, nobody inside", "battery flat, no marks", "glasses on the nose", "switch test, no propellers", "battery out", "propellers on", "each shape right?", "say what you expect", "after: battery out")

    def filled(self, n):
        return [FadeIn(self.page())] + [FadeIn(self.item(k, self.ITEMS[k])) for k in range(n)]

    def p_list_1(self, t):
        self.show([], rt=.1)
        t.at("on one page", FadeIn(self.page()))
        t.at("Pilots have flown", FadeIn(self.person((3.6, .6), 1.3, KEY)))
        t.at("everybody forgets", FadeIn(T("everybody forgets", 3.6, -1.6, 46, BAD)))

    def p_list_2(self, t):
        self.show(self.filled(0), rt=.3)
        t.at("Is the area free", FadeIn(self.item(0, self.ITEMS[0])), rt=.5)
        t.at("Is the battery flat", FadeIn(self.item(1, self.ITEMS[1])), FadeIn(self.cell((3.4, .9), .9)), rt=.5)
        t.at("Are the glasses", FadeIn(self.item(2, self.ITEMS[2])), FadeIn(self.eye_((3.7, -1.2), 1.1, goggles=True)), rt=.5)

    def p_list_3(self, t):
        self.show(self.filled(3), rt=.3)
        t.at("the test without propellers", FadeIn(self.item(3, self.ITEMS[3])), rt=.5)
        t.at("you flip the switch", FadeIn(self.remote((3.8, .4), 1.0, kill=True)))
        t.at("disconnect the battery", FadeIn(self.item(4, self.ITEMS[4])), rt=.5)
        t.at("put the propellers on", FadeIn(self.item(5, self.ITEMS[5])), FadeIn(self.blades((3.8, -1.9), .9)), rt=.5)

    def p_list_4(self, t):
        self.show(self.filled(6), rt=.3)
        t.at("Is the shape right", FadeIn(self.item(6, self.ITEMS[6])), FadeIn(self.whoop_top((3.9, .5), .8)), rt=.5)
        t.at("this is the mistake", FadeIn(T("the switch test", 3.9, -1.7, 38, BAD)), FadeIn(T("cannot find this one", 3.9, -2.3, 38, BAD)))

    def p_list_5(self, t):
        self.show(self.filled(7), rt=.3)
        t.at("say out loud", FadeIn(self.item(7, self.ITEMS[7])), rt=.5)
        t.at("eighty centimetres", FadeIn(self.tag("80 cm, for 30 s", (3.8, 1.2), KEY, 46)))
        t.at("something else happens", FadeIn(T("something else?", 3.8, -.4, 46, BAD)))
        t.at("You flip the switch", FadeIn(T("flip the switch", 3.8, -1.3, 46, BAD)))

    def p_list_6(self, t):
        self.show([], rt=.1)
        t.at("People forget this", FadeIn(T("the most forgotten one", 0, -1.0, 46, BAD)))

    def p_list_7(self, t):
        self.show(self.filled(8), rt=.3)
        t.at("the drone is alive", FadeIn(self.item(8, self.ITEMS[8])), FadeIn(self.cell((3.5, 1.2), 1.0)), rt=.5)
        t.at("It may be warm", FadeIn(T("warm: fine", 3.8, -.3, 46, GOOD)), FadeIn(T("hot: not fine", 3.8, -1.1, 46, BAD)))
        t.at("let it cool down", FadeIn(T("cool, then charge", 3.8, -2.1, 44, SENSE)))

    def p_list_8(self, t):
        self.show(self.filled(9), rt=.3)
        t.at("on the wall", FadeIn(T("on the wall", 3.8, 1.8, 48, KEY)))
        t.at("just this once", FadeIn(T("“just this once”", 3.8, .2, 48, BAD)))
        t.at("He knew the rule", FadeIn(T("he knew the rule, too", 3.7, -1.3, 42)))

    def p_list_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Room, battery", "room, battery, glasses", SENSE), ("Switch test", "switch test without propellers", BAD), ("Then the propellers", "propellers, a look at each one", KEY), ("Say what you expect", "say what you expect", GOOD), ("battery out", "battery out", POWER)], 0, 2.0, 1.0, 48)

    # ============================================================ 9 - what stays
    def p_recap_1(self, t):
        w = self.three(("plastic, distance", "your hand", "software"))
        self.show([], rt=.1)
        t.at("You build several", FadeIn(VGroup(*[x[0] for x in w])))
        t.at("plastic and distance", FadeIn(w[0][1]), rt=.5)
        t.at("your hand", FadeIn(w[1][1]), rt=.5)
        t.at("the software", FadeIn(w[2][1]), rt=.5)

    def p_recap_2(self, t):
        self.show([FadeIn(self.cell((-3.6, .9), 1.2))], rt=.3)
        t.at("it gets a bag", FadeIn(T("a bag, the right charger, you", -3.1, -.9, 36, GOOD)))
        t.at("The propellers are knives", FadeIn(self.blades((3.6, .8), 1.3)))
        t.at("so they come off", FadeIn(T("not fixed: off", 3.6, -1.1, 46, BAD)))

    def p_recap_3(self, t):
        self.show([FadeIn(self.block("kill switch", (-3.4, 1.0), BAD, 4.2, 1.3, 46)), FadeIn(self.block("it falls", (3.4, 1.0), BAD, 4.2, 1.3, 46)), FadeIn(self.arrow_((-1.1, 1.0), (1.1, 1.0)))], rt=.3)
        t.at("a small failure", FadeIn(self.block("a small failure", (-3.4, -1.0), KEY, 4.2, 1.3, 46)))
        t.at("a reason to land", FadeIn(self.block("it lands", (3.4, -1.0), GOOD, 4.2, 1.3, 46)), FadeIn(self.arrow_((-1.1, -1.0), (1.1, -1.0))))

    def p_recap_4(self, t):
        self.show([FadeIn(T("your turn", 0, 2.3, 54, KEY))], rt=.3)
        self.steps(t, [("read the safety rules", "read the safety rules: lab, Module 7"), ("write your own list", "write your own list, one page"), ("show it to the people", "show it to the people at home")], -5.4, 1.0, 1.2, 46)

    def p_recap_5(self, t):
        self.show([FadeIn(T("next: the first heartbeat", 0, 2.1, 54, KEY))], rt=.3)
        t.at("one small board", FadeIn(self.desk(-2.2)), FadeIn(self.board((-2.4, -.7), .75)), FadeIn(self.cord((-2.3, -2.05), (3.4, -2.05), sag=0)))
        x = np.linspace(0, 6 * TAU, 200)
        beat = VMobject(color=GOOD, stroke_width=7).set_points_as_corners([[1.0 + 4.8 * s / x[-1], -.6 + 1.0 * np.exp(-((s % TAU - 2) / .25) ** 2) - .5 * np.exp(-((s % TAU - 2.7) / .3) ** 2), 0] for s in x])
        t.at("make its heart beat", Create(beat), rt=2.0)
