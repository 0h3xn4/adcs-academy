"""h01.L7 - On the hinge: the pictures.

The words are in L7_on_the_hinge.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). No code and no gains. The step responses are second-order curves and small simulations, and
they are marked "simulated". Drawn propellers turn slowly, so that you can see them.
Sources: L7_on_the_hinge.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_drone import DronePictures
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

G0 = 9.81
assert round(100 * .15) == 15 and .05 * G0 * .005 * np.sin(np.radians(20)) < 1e-3               # degrees; newton metres
assert .75 < .5 * G0 * np.tan(np.radians(1)) * 3 ** 2 < .8                                     # metres after 3 s


def hinge_run(ki, load=480., kp=60., kd=12., T=4., on=.5, dt=.002):
    """Angle (deg) on the hinge under a load (deg/s^2) that starts at the time on: (t, angle)."""
    t = np.arange(0, T, dt)
    y, w, s, out = 0., 0., 0., []
    for x in t:
        u = -kp * y - kd * w - ki * s
        w += (u + (load if x > on else 0)) * dt
        y += w * dt
        s += y * dt
        out.append(y)
    return t, np.array(out)


TIME, SAG = hinge_run(0.)
_, CURE = hinge_run(110.)
assert abs(SAG[-1] - 8) < .1 and abs(CURE[-1]) < .3 and CURE.max() > 4                            # an error of 8 deg stays; the integral part removes it


def double_push(tau=.03, h=.1, T=.5, dt=.0005):
    """(t, torque ordered, torque that comes, rate, angle) for a doublet; all with a peak near one."""
    t = np.arange(0, T, dt)
    c = np.where((t > .05) & (t < .05 + h), 1., 0.) - np.where((t >= .05 + h) & (t < .05 + 2 * h), 1., 0.)
    m = np.zeros_like(t)
    for i in range(1, len(t)):
        m[i] = m[i - 1] + (c[i] - m[i - 1]) * dt / tau
    w = np.cumsum(m) * dt / h
    a = np.cumsum(w) * dt / h
    return t, c, m, w, a


DP = double_push()
assert abs(DP[3][-1]) < .01 and DP[4][-1] > .5                                                 # at the end: no rate, but another angle


class Lecture(HardwarePictures, DronePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {"differ.6": "you have found the reason", "open.2": "first: not flying", "open.3": "why all of that?", "wake.5": "a small trap", "signs.7": "one wrong sign?", "door.3": "how to weigh the inertia?", "inner.3": "why not the full numbers?", "inner.7": "it sounds rough",
             "hold.4": "what will it do?", "ball.3": "the pencil and the lamp", "differ.3": "always too late", "string.4": "is the controller bad?", "signs.4": "how do you see it?"}

    # ------------------------------------------------------------------ helpers
    def arrow_(self, a, b, c=WHITE, sw=9):
        return ok(arrow2(pic(a), pic(b), c, sw=sw, tip=.3))

    def meter(self, at, s="0.0", c=WHITE, k=1.0):
        """A multimeter with two test leads."""
        g = VGroup(RoundedRectangle(width=1.9, height=2.8, corner_radius=.2, stroke_width=0, fill_color="#d9a441", fill_opacity=1), Rectangle(width=1.5, height=.75, stroke_width=0, fill_color="#c5d3bd", fill_opacity=1).move_to([0, .8, 0]),
                   txt(s, 40, "#1c2530").move_to([0, .8, 0]), Circle(.45, color=DARK, stroke_width=8, fill_color="#3a424f", fill_opacity=1).move_to([0, -.35, 0]), Line([0, -.35, 0], [.2, -.05, 0], color=WHITE, stroke_width=8))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def stick(self, a, b):
        return ok(Line(pic(a), pic(b), color="#c89b5a", stroke_width=20))

    def two_lines(self, real, sim, xr, yr, x, names=("drone", "simulation"), o=(-6.0, -2.0), w=8.0, h=4.2, yname=None):
        g, P = self.chart(o, w, h, xr, yr, "time", yname)
        return g, P, self.curve(P, x, sim, SENSE, 7), self.curve(P, x, real, KEY, 7)

    def swing(self, m, at, f, k=1.0, stand="hinge", **kw):
        return self.go(m, lambda a: getattr(self, stand)(at, f(a), k, **kw))

    def pencil_(self, at, deg=0.0):
        g = VGroup(Rectangle(width=.22, height=2.2, stroke_width=0, fill_color=KEY, fill_opacity=1).move_to([0, 1.4, 0]), Polygon([-.11, .3, 0], [.11, .3, 0], [0, 0, 0], stroke_width=0, fill_color="#e9d3a8", fill_opacity=1))
        return ok(g.rotate(-np.radians(deg), about_point=ORIGIN).shift(pic(at)))

    def lamp_(self, at, deg=0.0):
        g = VGroup(Line(ORIGIN, 1.7 * DOWN, color=GREY_B, stroke_width=6), Polygon([-.3, -1.6, 0], [.3, -1.6, 0], [.75, -2.3, 0], [-.75, -2.3, 0], stroke_width=0, fill_color=POWER, fill_opacity=1), Dot(ORIGIN, radius=.1))
        return ok(g.rotate(np.radians(deg), about_point=ORIGIN).shift(pic(at)))

    # ============================================================ 0 - a helicopter that couldn't fly away
    def chamber(self):
        return ok(VGroup(Circle(2.45, color=GREY_B, stroke_width=16, fill_color="#3a2016", fill_opacity=1).move_to([-3.4, -.2, 0])))

    def p_open_1(self, t):
        self.show([FadeIn(self.chamber())], rt=.3)
        t.at("twenty five feet", FadeIn(ok(DoubleArrow([-5.8, -.9, 0], [-1.0, -.9, 0], buff=0, color=WHITE, stroke_width=6, tip_length=.22))), FadeIn(T("25 feet", -3.4, -1.35, 40)))
        t.at("almost all the air", FadeIn(T("almost no air", 3.2, 1.4, 46, MARS_)), FadeIn(T("like Mars", 3.2, .7, 46, MARS_)))
        t.at("a small helicopter", FadeIn(self.ingenuity((-3.4, .5), .8)), FadeIn(T("the Mars helicopter", 3.2, -.8, 44)))

    def p_open_2(self, t):
        self.show([], rt=.1)
        t.at("They bolted it", FadeIn(self.block("force sensor", (-3.4, -1.6), SENSE, 3.8, .9, 40)), FadeIn(self.ingenuity((-3.4, -.1), .9)), FadeIn(T("1. bolted down", -3.4, 2.0, 44, SENSE)))
        t.at("on a joint", FadeIn(ok(VGroup(Line([3.4, -2.05, 0], [3.4, -1.3, 0], color=GREY_B, stroke_width=16), Dot([3.4, -1.2, 0], radius=.17, color=BAD)))))
        m = self.ingenuity((3.4, -.1), .9)
        t.at("roll and pitch", FadeIn(m), FadeIn(T("2. on a joint", 3.4, 2.0, 44, KEY)), rt=.4)
        t.at("they shook it", self.go(m, lambda a: self.ingenuity((3.4 + .28 * np.sin(4 * TAU * a), -.1), .9, 9 * np.sin(4 * TAU * a))), rt=3.0)

    def p_open_3(self, t):
        self.show([], rt=.1)
        t.at("calculated everything", FadeIn(self.block("a model", (-3.0, -1.2), SENSE, 3.8, 1.3, 48)), FadeIn(self.ingenuity((3.0, -1.2), .8)))

    def p_open_4(self, t):
        self.show([FadeIn(T("the machine does not read the paper", 0, 2.1, 46, KEY)), FadeIn(self.floor(-1.6, -5, 5, GREY_B))], rt=.3)
        t.at("one effect of the wind", FadeIn(self.bar(-2.4, -1.6, 1.1, SENSE, None, None, 1.5)), FadeIn(T("model: 1", -2.4, -2.1, 42, SENSE)))
        t.at("two and a half times", FadeIn(self.bar(2.4, -1.6, 2.75, BAD, None, None, 1.5)), FadeIn(T("measured: 2.5", 2.4, -2.1, 42, BAD)))
        t.at("on the stand", FadeIn(T("found on the stand, not in the air", 0, -2.8, 40, GOOD)))

    def p_open_5(self, t):
        self.show([FadeIn(T("lab 5 of the drone, Module 7", 0, 2.2, 48, KEY))], rt=.3)
        a = self.hinge((-3.4, .2), 0, .95)
        t.at("First on a hinge", FadeIn(a), FadeIn(T("hinge: only roll", -3.4, -2.5, 42)), rt=.4)
        t.do(self.swing(a, (-3.4, .2), lambda q: 18 * np.sin(TAU * q), .95), rt=2.0)
        b = self.ballstand((3.4, -.2), 0, .85)
        t.at("on a small ball", FadeIn(b), FadeIn(T("ball: all directions", 3.4, -2.5, 42)), rt=.4)
        t.do(self.swing(b, (3.4, -.2), lambda q: 12 * np.sin(TAU * q), .85, "ballstand"), rt=2.0)

    def p_open_6(self, t):
        self.show([FadeIn(self.whoop_top((-4.0, -.2), .85))], rt=.3)
        t.at("please stop here", FadeIn(self.alarm((3.0, 1.0), 1.4)), FadeIn(T("first: video 2, safety", 2.8, -.9, 48, KEY)))
        t.at("with the rules", FadeIn(T("the rules first, then the fun", 2.6, -2.1, 40)))

    def p_open_7(self, t):
        self.show([FadeIn(T("at the end you know", 0, 2.4, 42, GREY_A))], rt=.3)
        self.steps(t, [("wake up the motors", "how to wake up the motors safely"), ("check every sign", "how to check every sign"), ("two loops", "how to tune two loops on a stand"), ("doesn't agree", "what to do when the lines differ")], -5.0, 1.4, 1.1, 46)

    # ============================================================ 1 - the first time with a battery
    def p_wake_1(self, t):
        self.show([], rt=.1)
        t.at("a thin straw", FadeIn(ok(Line([-6, 1.3, 0], [.4, 1.3, 0], color=SENSE, stroke_width=8))), FadeIn(T("USB: a thin straw", 3.6, 1.3, 42, SENSE)))
        t.at("a fire hose", FadeIn(ok(Line([-6, -.3, 0], [.4, -.3, 0], color=BAD, stroke_width=60))), FadeIn(T("battery: a fire hose", 3.6, -.3, 40, BAD)))
        t.at("The battery doesn't", FadeIn(T("the battery does not switch off", 0, -2.1, 48, BAD)))

    def p_wake_2(self, t):
        self.show([FadeIn(self.board((3.2, .2), .9, on=("esc",)))], rt=.3)
        t.at("the multimeter", FadeIn(self.meter((-4.2, .2), "∞")))
        t.at("between the two contacts", FadeIn(self.cord((-4.5, -1.2), (2.5, -.75), BAD, .8)), FadeIn(self.cord((-3.9, -1.2), (3.9, -.75), GREY_B, 1.3)))
        t.at("ten seconds", FadeIn(T("a hidden connection? 10 seconds", 0, 2.4, 44, KEY)))

    def p_wake_3(self, t):
        self.show([FadeIn(self.whoop_top((-4.2, .2), .8, props=False)), FadeIn(T("no propellers", -4.2, -2.2, 42, GOOD))], rt=.3)
        t.at("thirty percent", FadeIn(ok(VGroup(Rectangle(width=1.4, height=3.8, color=WHITE, stroke_width=5).move_to([.6, .1, 0]), Rectangle(width=1.4, height=1.14, stroke_width=0, fill_color=GOOD, fill_opacity=1).move_to([.6, -1.8, 0], aligned_edge=DOWN), DashedLine([-.4, -.66, 0], [1.7, -.66, 0], color=BAD, stroke_width=8)))), FadeIn(T("limit: 30 %", 3.9, -.66, 44, BAD)))
        t.at("a young dog", FadeIn(T("like a young dog", 4.2, 1.4, 40, KEY)), FadeIn(T("on the leash", 4.2, .8, 40, KEY)))

    def p_wake_4(self, t):
        self.show([], rt=.1)
        t.at("kill switch", FadeIn(self.remote((-4.4, .3), .85, kill=True)), FadeIn(T("kill switch", -4.4, -1.6, 42, BAD)))
        t.at("Turn off the remote", FadeIn(self.remote((0, .3), .85)), FadeIn(self.cross_((0, .3), 3.0)), FadeIn(T("no radio", 0, -1.6, 42, BAD)))
        t.at("Tilt the drone", FadeIn(self.whoop((4.4, .3), .9, 55, props=False)), FadeIn(T("too much tilt", 4.4, -1.6, 42, BAD)))
        t.at("Do they stop", FadeIn(T("each time: all four stop?", 0, -2.6, 46, KEY)))

    def p_wake_5(self, t):
        self.show([], rt=.1)
        t.at("the attitude error", FadeIn(self.tag("attitude error?", (0, -1.2), KEY, 50)))

    def p_wake_6(self, t):
        m = self.whoop_top((-4.0, .1), .75, 0)
        self.show([FadeIn(m)], rt=.3)
        t.at("in the opposite direction", FadeIn(self.arrow_((-4.0, -1.0), (-4.0, -2.6), GOOD, 12)), FadeIn(T("wanted", -2.7, -2.2, 38, GOOD)))
        t.at("one hundred and eighty", FadeIn(T("error 180°: nothing wrong", 2.6, 2.0, 40, SENSE)))
        t.at("you use the tilt", FadeIn(ok(DashedLine([2.8, -2.4, 0], [2.8, 1.2, 0], color=GREY_B, stroke_width=6))), FadeIn(self.whoop((2.8, -.8), 1.0, 30)), FadeIn(ok(Line([2.8, -.8, 0], [2.8 + 1.8 * np.sin(np.radians(30)), -.8 + 1.8 * np.cos(np.radians(30)), 0], color=BAD, stroke_width=8))), FadeIn(T("tilt", 4.6, .9, 46, BAD)))

    def p_wake_7(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Multimeter", "multimeter, no propellers, a limit", KEY), ("Then the kill switch", "kill switch, lost radio, tilt", BAD), ("at every session", "at every session", GOOD)], 0, 1.3, 1.4, 54)

    # ============================================================ 2 - which one is number one
    def p_signs_1(self, t):
        self.show([FadeIn(self.whoop_top((-3.4, -.2), .95, props=False))], rt=.3)
        t.at("The signs", FadeIn(T("+ or − ?", 3.0, .2, 84, KEY)))

    def p_signs_2(self, t):
        self.show([FadeIn(self.whoop_top((3.4, -.2), .95, props=False))], rt=.3)
        t.at("Motor one, motor two", *[FadeIn(self.block(str(i + 1), (-5.0, 1.7 - 1.2 * i), SENSE, 1.2, .9, 44)) for i in range(4)])
        t.at("there's a wire", FadeIn(self.cord((-4.3, 1.7), (1.6, -1.3), BAD, .3)), FadeIn(self.cord((-4.3, .5), (1.6, 1.0), SENSE, .3)), FadeIn(self.cord((-4.3, -.7), (1.8, 1.4), POWER, .5)), FadeIn(self.cord((-4.3, -1.9), (2.0, -1.6), GOOD, .5)))
        t.at("nobody guarantees", FadeIn(T("which goes where?", 0, -2.7, 46, KEY)))

    def p_signs_3(self, t):
        m = self.whoop_top((-3.2, -.2), .95, on=(), lab=True)
        self.show([FadeIn(m)], rt=.3)
        t.at("one after the other", FadeIn(T("one after the other", 3.2, 1.8, 44)))
        t.at("at the front right", FadeOut(m), FadeIn(self.whoop_top((-3.2, -.2), .95, on=(1,), lab=True)), FadeIn(T("motor 1: front right", 3.2, .6, 42, POWER)))
        c = pic((-3.2 + .95 * 1.05, -.2 + .95 * 1.05))
        t.at("counter clockwise", FadeIn(ok(Arc(.98, .2, 1.5 * PI, arc_center=c, color=GOOD, stroke_width=9).add_tip(tip_length=.25))), FadeIn(T("counter clockwise", 3.2, -.3, 42, GOOD)))
        t.at("You check all four", FadeIn(T("check all four, write it down", 3.1, -2.6, 36, KEY)))

    def p_signs_4(self, t):
        self.show([], rt=.1)
        a = self.motor((-3.4, -.3), 1.5)
        t.at("a small piece of tape", FadeIn(a), FadeIn(ok(Rectangle(width=.9, height=.35, stroke_width=0, fill_color=KEY, fill_opacity=1).move_to([-2.4, .45, 0]))), FadeIn(T("a flag of tape", -3.4, -2.2, 42, KEY)))
        t.at("a strip of paper", FadeIn(self.motor((3.4, -.3), 1.5)), FadeIn(ok(Line([5.6, 1.7, 0], [4.3, .2, 0], color="#f3f1e8", stroke_width=22))), FadeIn(T("a strip of paper", 3.4, -2.2, 42)))

    def p_signs_5(self, t):
        self.show([], rt=.1)
        m = self.whoop((-2.6, .2), 1.4, 0, props=False)
        t.at("take the drone in your hand", FadeIn(m), FadeIn(T("order: stay level", 3.6, 1.8, 42, KEY)), rt=.4)
        t.at("tilt it to the right", self.go(m, lambda a: self.whoop((-2.6, .2), 1.4, 22 * a, props=False)), rt=1.2)
        t.at("which motors have", FadeIn(T("which motors", 3.6, .3, 44)), FadeIn(T("speed up?", 3.6, -.4, 44)))

    def p_signs_6(self, t):
        self.show([FadeIn(self.whoop((-2.6, .2), 1.4, 22, props=False))], rt=.3)
        t.at("that should go up", FadeIn(self.arrow_((-1.0, .1), (-1.0, 1.7), GOOD, 14)), FadeIn(T("faster", .2, 1.3, 44, GOOD)))
        t.at("the other directions", FadeIn(T("pitch and yaw too", 3.8, .6, 42)))
        t.at("what do I expect", FadeIn(T("first: what do I expect?", 0, -1.9, 48, KEY)))
        t.at("only then", FadeIn(T("then tilt", 0, -2.7, 42, GREY_A)))

    def p_signs_7(self, t):
        self.show([], rt=.1)
        t.at("were wrong", FadeIn(T("+   →   −", 0, -1.0, 80, BAD)))

    def p_signs_8(self, t):
        self.show([], rt=.1)
        m = self.hinge((-3.2, .2), 0, 1.15)
        t.at("The drone tilts a bit", FadeIn(m), FadeIn(ok(Rectangle(width=.5, height=.5, stroke_width=0, fill_color=GREY_B, fill_opacity=1).move_to([-1.0, -2.1, 0]))), rt=.3)
        t.at("The more it tilts", self.swing(m, (-3.2, .2), lambda a: 42 * (np.exp(4 * a) - 1) / (np.exp(4) - 1), 1.15), FadeIn(T("more tilt, more push", 3.0, 1.6, 42, BAD)), rt=2.0)
        t.at("against the stop", FadeIn(T("stand: against the stop", 3.0, .1, 42, GOOD)))
        t.at("half a second", FadeIn(T("in the air: half a second", 3.0, -1.1, 42, BAD)))

    def p_signs_9(self, t):
        self.show([FadeIn(self.whoop_top((-3.6, .1), .85, on=(1, 2, 3)))], rt=.3)
        t.at("the wrong propeller", FadeIn(ok(Circle(.95, color=BAD, stroke_width=9).move_to([-3.6 + .89, .1 - .89, 0]))), FadeIn(T("wrong shape here", 3.0, 1.6, 44, BAD)))
        t.at("blows in the wrong", FadeIn(T("it blows upwards", 3.0, .6, 44, BAD)))
        t.at("you look at each one", FadeIn(self.eye_((3.0, -.8), .8)), FadeIn(T("compare shape and direction", 0, -2.6, 44, KEY)))

    def p_signs_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Number, direction", "number, direction, mixer: no propellers", SENSE), ("Say what you expect", "say what you expect, then look", KEY), ("the shape of each", "at the end: the shape of each propeller", GOOD)], 0, 1.3, 1.4, 48)

    # ============================================================ 3 - a drone like a door
    def p_door_1(self, t):
        self.show([], rt=.1)
        t.at("a small wooden block", FadeIn(self.block("wooden block", (-4.2, 1.8), "#c89b5a", 4.0, .9, 40)))
        t.at("two tiny ball bearings", FadeIn(self.block("2 bearings", (0, 1.8), GREY_A, 3.4, .9, 40)))
        t.at("a thin steel rod", FadeIn(self.block("steel rod", (4.0, 1.8), SENSE, 3.4, .9, 40)))
        m = self.hinge((0, -.3), 0, 1.1)
        t.at("goes through the drone", FadeIn(m), rt=.4)
        t.at("roll to the left", self.swing(m, (0, -.3), lambda a: -25 * np.sin(1.5 * TAU * a), 1.1), rt=3.0)
        t.at("Like a door", FadeIn(T("like a door", 4.4, -.3, 44, KEY)))

    def p_door_2(self, t):
        self.show([FadeIn(self.hinge((-3.6, .3), 0, 1.05))], rt=.3)
        t.at("screwed or clamped", FadeIn(self.desk(-2.05, -6.2, -1.0)), FadeIn(ok(VGroup(*[Rectangle(width=.28, height=.7, stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([x, -1.9, 0]) for x in (-4.75, -2.45)]))), FadeIn(T("fixed, not held", 2.8, 1.9, 46, GOOD)))
        t.at("The glasses go on", FadeIn(self.eye_((2.8, .4), .9, WHITE, True)))
        t.at("Nobody is near", FadeIn(self.palm((1.3, -1.5), .5)), FadeIn(self.cross_((1.3, -1.5), 2.0)), FadeIn(T("no hands here", 4.6, -1.0, 38, BAD)))

    def p_door_3(self, t):
        self.show([], rt=.1)
        t.at("the inertia of a drone", FadeIn(tex(r"J = \ ?", size=110, color=KEY).move_to([0, -1.2, 0])))

    def p_door_4(self, t):
        self.show([], rt=.1)
        t.at("how quickly it reacts", FadeIn(tex(r"J = \frac{\text{torque}}{\text{angular acceleration}}", size=68).move_to([0, 1.6, 0])))
        t.at("something light", FadeIn(self.block("light: fast", (-3.3, -.1), GOOD, 4.4, 1.1, 46)))
        t.at("something heavy", FadeIn(self.block("heavy: slow", (3.3, -.1), POWER, 4.4, 1.1, 46)))
        t.at("your code has ordered", FadeIn(T("torque: from your code", -3.3, -1.7, 40, SENSE)))
        t.at("the gyro measures it", FadeIn(T("reaction: from the gyro", 3.3, -1.7, 40, SENSE)))

    def p_door_5(self, t):
        g, P = self.chart((-6.0, -2.0), 8.0, 4.2, (0, 1), (0, 1.15), "time", "thrust")
        x = np.linspace(0, 1, 200)
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5))), FadeIn(ok(VMobject(color=GREY_B, stroke_width=7).set_points_as_corners([P(0, 0), P(.1, 0), P(.1, 1), P(1, 1)]))), FadeIn(T("ordered", 4.2, 1.6, 40, GREY_A))], rt=.3)
        t.at("doesn't come at once", Create(self.curve(P, x, np.where(x > .1, 1 - np.exp(-(x - .1) / .17), 0), KEY, 8)), FadeIn(T("comes", 4.2, .7, 40, KEY)), rt=1.6)
        t.at("the time constant", FadeIn(ok(DoubleArrow(P(.1, .63), P(.27, .63), buff=0, color=BAD, stroke_width=8, tip_length=.2))), FadeIn(ok(DashedLine(P(.27, .63), P(.27, 0), color=BAD, stroke_width=6))), FadeIn(T("time constant", 4.3, -.4, 40, BAD)))

    def p_door_6(self, t):
        g, P = self.chart((-6.0, -1.9), 7.6, 4.2, (0, .5), (-1.3, 1.6), "time")
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        x = DP[0][::10]
        t.at("a double push", Create(self.curve(P, x, DP[1][::10], GREY_B, 6)), FadeIn(T("push: right, left", 4.2, 1.5, 40, GREY_A)), rt=1.4)
        t.at("a doublet", FadeIn(T("a doublet", 4.2, .6, 48, KEY)))
        t.at("has moved a bit", Create(self.curve(P, x, DP[4][::10], KEY, 8)), FadeIn(T("angle: moved a bit", 4.3, -.5, 38, KEY)), rt=1.4)
        t.at("standing still again", FadeIn(T("and still again", 4.3, -1.1, 38, KEY)))

    def p_door_7(self, t):
        self.show([], rt=.1)
        t.at("a very soft controller", FadeIn(self.block("a soft controller", (0, 1.5), SENSE, 6.0, 1.2, 48)), FadeIn(T("it cannot run away between two pushes", 0, .3, 42)))
        t.at("without the part that adds", FadeIn(self.block("the adding part", (0, -1.1), BAD, 6.0, 1.2, 48)), FadeIn(self.cross_((4.2, -1.1), 1.4)))
        t.at("exactly what you want", FadeIn(T("it would hide what you want to see", 0, -2.4, 42, BAD)))

    def p_door_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("only one axis", "one axis", WHITE), ("the inertia", "a double push shows the inertia", KEY), ("the delay of the motor", "and the delay of the motor", POWER), ("real numbers", "now your model has real numbers", GOOD)], 0, 1.7, 1.2, 50)

    # ============================================================ 4 - the inner loop first
    def p_inner_1(self, t):
        self.show([], rt=.1)
        t.at("a captain and a helmsman", FadeIn(self.block("captain", (-3.3, 1.2), POWER, 4.2, 1.3, 50)), FadeIn(self.block("helmsman", (3.3, 1.2), KEY, 4.2, 1.3, 50)), FadeIn(self.arrow_((-1.1, 1.2), (1.1, 1.2))))
        t.at("turn with this rate", FadeIn(T("“turn with this rate”", 3.3, -.1, 42, KEY)))
        t.at("the first one that you tune", FadeIn(T("tune the inner loop first", 0, -1.7, 52, GOOD)))

    def p_inner_2(self, t):
        self.show([FadeIn(self.floor(-1.8, -5.8, 6, GREY_B)), FadeIn(ok(DashedLine([-5.8, 1.5, 0], [6, 1.5, 0], color=GREY_B, stroke_width=6))), FadeIn(T("from the simulation", 0, 1.95, 38, GREY_A))], rt=.3)
        h = [1.65]
        for f in (1.28, 1.25, 1.1, 1.08):
            h.append(h[-1] * f)
        t.at("Take half of them", FadeIn(self.bar(-4.6, -1.8, h[0], GOOD, None, None, 1.4)), FadeIn(T("half", -4.6, -2.3, 42, GOOD)))
        t.at("in small steps", *[FadeIn(self.bar(-2.3 + 2.3 * i, -1.8, q, KEY, None, None, 1.4)) for i, q in enumerate(h[1:3])])
        t.at("twenty or thirty percent", FadeIn(T("+ 20 to 30 %", -1.1, -2.3, 40, KEY)))
        t.at("by five or ten", *[FadeIn(self.bar(2.3 + 2.3 * i, -1.8, q, POWER, None, None, 1.4)) for i, q in enumerate(h[3:])], FadeIn(T("+ 5 to 10 %", 3.5, -2.3, 40, POWER)))

    def p_inner_3(self, t):
        self.show([], rt=.1)

    def p_inner_4(self, t):
        x = np.linspace(0, 1, 240)
        g, P = self.chart((-6.2, -1.6), 5.4, 3.4, (0, 1), (0, 2))
        h, Q = self.chart((.8, -1.6), 5.4, 3.4, (0, 1), (0, 2))
        self.show([FadeIn(g), FadeIn(h), FadeIn(self.fake((0, 2.5)))], rt=.3)
        t.at("the drone is lazy", Create(self.curve(P, x, 1 - np.exp(-2.2 * x), GOOD, 8)), FadeIn(T("too low: lazy", -3.5, -2.2, 44, GOOD)), rt=1.2)
        t.at("it begins to swing", Create(self.curve(Q, x, 1 + .12 * np.exp(2.0 * x) * np.sin(50 * x) - np.exp(-14 * x), BAD, 7)), FadeIn(T("too high: it swings", 3.5, -2.2, 44, BAD)), rt=1.8)
        t.at("from the harmless side", FadeIn(T("come from the harmless side", 0, -2.9, 40, KEY)))

    def p_inner_5(self, t):
        g, P = self.chart((-6.0, -.5), 6.6, 2.5, (0, .6), (-130, 130), None, "°/s")
        c = lambda y: ok(VMobject(color=KEY, stroke_width=8).set_points_as_corners([P(a, b) for a, b in y]))  # noqa: E731
        self.show([FadeIn(g)], rt=.3)
        t.at("Turn to the right", Create(c([(0, 0), (.05, 0), (.05, 100), (.2, 100), (.2, 0)])), FadeIn(T("+100 °/s, 0.15 s", 3.9, 1.8, 42, KEY)), rt=.9)
        t.at("the same to the left", Create(c([(.2, 0), (.2, -100), (.35, -100), (.35, 0), (.6, 0)])), FadeIn(T("−100 °/s, 0.15 s", 3.9, 1.0, 42, KEY)), rt=.9)
        t.at("fifteen degrees", FadeIn(tex(r"100 \times 0.15 = 15^\circ", size=64, color=GOOD).move_to([3.6, -.1, 0])))
        t.at("has enough room", FadeIn(T("enough room? tilt limit far enough?", 0, -1.7, 46, BAD)))

    def p_inner_6(self, t):
        x = np.linspace(0, .5, 200)
        r, s = 100 * second_order(.55, 26, x), 100 * second_order(.7, 32, x)
        g, P, a, b = self.two_lines(r, s, (0, .5), (0, 130), x, yname="°/s")
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        t.at("How quickly does it", Create(b), FadeIn(T("drone", 4.2, 1.5, 44, KEY)), rt=1.4)
        t.at("How far does it go", FadeIn(ok(Circle(.35, color=BAD, stroke_width=7).move_to(P(x[r.argmax()], r.max())))), FadeIn(T("overshoot", 4.2, -.6, 42, BAD)))
        t.at("the curve from your simulation", Create(a), FadeIn(T("simulation", 4.2, .7, 44, SENSE)), rt=1.4)
        t.at("Two lines in one", FadeIn(T("2 lines, 1 picture", 4.2, -1.6, 40)))

    def p_inner_7(self, t):
        self.show([], rt=.1)
        x = np.linspace(-5, 5, 260)
        y = -1.3 + .5 * np.sin(60 * x) * (.3 + .7 * np.random.default_rng(2).random(260))
        t.at("Rough", Create(ok(VMobject(color=BAD, stroke_width=5).set_points_as_corners([[a, b, 0] for a, b in zip(x, y)]))), rt=1.0)

    def p_inner_8(self, t):
        self.show([], rt=.1)
        t.at("You flip the switch", FadeIn(self.remote((-4.0, .8), .95, kill=True)), FadeIn(T("kill switch, one step back", 2.4, 1.6, 44, BAD)))
        t.at("Your ears", FadeIn(T("you hear a fast swing before you see it", 0, -1.2, 44, SENSE)))
        t.at("feel the motors", FadeIn(T("hot motors: they fought themselves", 0, -2.3, 44, POWER)))

    def p_inner_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Begin with half", "begin with half", GOOD), ("go up in small steps", "small steps up", KEY), ("with the simulation", "compare with the simulation", SENSE), ("sounds rough", "rough sound: go back", BAD)], 0, 1.7, 1.2, 52)

    # ============================================================ 5 - hold still
    def p_hold_1(self, t):
        self.show([], rt=.1)
        t.at("you add the captain", FadeIn(self.block("captain: angle", (3.2, 1.9), POWER, 5.2, 1.0, 46)))
        m = self.hinge((-3.2, .3), 0, 1.15)
        t.at("but an angle", FadeIn(m), rt=.4)
        d = T("10°", 3.2, .2, 70, KEY)
        t.at("Lean ten degrees", self.swing(m, (-3.2, .3), lambda a: 10 * second_order(.7, 7, a), 1.15), FadeIn(d), rt=1.2)
        e = T("20°", 3.2, .2, 70, KEY)
        t.at("Then twenty", self.swing(m, (-3.2, .3), lambda a: 10 + 10 * second_order(.7, 7, a), 1.15), FadeOut(d), FadeIn(e), rt=1.0)
        t.at("back to zero", self.swing(m, (-3.2, .3), lambda a: 20 - 20 * second_order(.7, 7, a), 1.15), FadeOut(e), FadeIn(T("0°", 3.2, .2, 70, GOOD)), rt=1.2)

    def p_hold_2(self, t):
        m = self.hinge((-2.4, .2), 0, 1.2)
        self.show([FadeIn(m)], rt=.3)
        s = self.stick((-6.4, 2.4), (-4.15, .75))
        t.at("Take a wooden stick", FadeIn(s), FadeIn(T("a stick, never a finger", 3.4, 1.8, 42, BAD)))
        t.at("push gently", self.swing(m, (-2.4, .2), lambda a: -9 * np.sin(PI * a), 1.2), rt=1.4)
        t.at("comes back to its place", FadeOut(s), FadeIn(T("it comes back", 3.4, .6, 46, GOOD)))
        t.at("far away from the propellers", FadeIn(T("from outside, far from the propellers", 0, -2.8, 40, KEY)))

    def loaded(self, at, deg, k=1.2):
        """The hinge with a coin on the right arm."""
        q = np.radians(deg)
        c = np.array([1.75 * np.cos(q) + .2 * np.sin(q), -1.75 * np.sin(q) + .2 * np.cos(q), 0]) * k
        return ok(VGroup(self.hinge(at, deg, k), Circle(.24, color=WHITE, stroke_width=4, fill_color=KEY, fill_opacity=1).move_to(pic(at) + c)))

    def p_hold_3(self, t):
        self.show([FadeIn(self.hinge((-2.6, .2), 0, 1.2, False))], rt=.3)
        t.at("clamp a small weight", FadeIn(T("motors off, then the coin", 3.6, 1.8, 38, BAD)))
        t.at("A coin", FadeIn(Circle(.24, color=WHITE, stroke_width=4, fill_color=KEY, fill_opacity=1).move_to([-2.6 + 2.1, .2 + .24, 0])), FadeIn(T("a coin", 1.0, .75, 42, KEY)))
        t.at("you order zero", FadeIn(T("order: 0°", 3.6, -.6, 56, GOOD)))

    def p_hold_4(self, t):
        self.show([], rt=.1)
        t.at("the present error", FadeIn(self.loaded((0, -.6), 0, .8)))

    def p_hold_5(self, t):
        m = self.loaded((-3.0, .3), 0, 1.1)
        self.show([FadeIn(m)], rt=.3)
        t.at("hang a bit lower", self.go(m, lambda a: self.loaded((-3.0, .3), 8 * a, 1.1)), FadeIn(T("a small error stays", 3.2, 1.8, 42, BAD)), rt=1.0)
        t.at("only from an error", FadeIn(T("no error, no torque", 3.2, .9, 42)))
        t.at("The integral part", FadeIn(T("cure: the integral part", 3.2, -.3, 42, GOOD)))
        t.at("until the error is gone", self.go(m, lambda a: self.loaded((-3.0, .3), 8 * (1 - a), 1.1)), rt=2.0)

    def p_hold_6(self, t):
        g, P = self.chart((-6.0, -2.0), 8.0, 4.0, (0, 4), (-10, 3), "s", "angle, °")
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        t.at("It dips for a moment", Create(self.curve(P, TIME[::12], -CURE[::12], GOOD, 8)), FadeIn(T("with the coin:", 4.3, 1.4, 40, GOOD)), FadeIn(T("back to zero", 4.3, .8, 40, GOOD)), rt=2.4)
        t.at("If it doesn't", Create(self.curve(P, TIME[::12], -SAG[::12], BAD, 8)), FadeIn(T("no integral part", 4.3, -.5, 38, BAD)), rt=1.2)
        t.at("But there'll be a battery", FadeIn(T("in the air: the battery is the coin", 0, -2.8, 40, KEY)))

    def p_hold_7(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Order angles", "order angles", POWER), ("with a stick", "disturb it with a stick", "#c89b5a"), ("a small weight", "hang a small weight on one side", KEY), ("exactly zero", "good: exactly zero, with the weight too", GOOD)], 0, 1.7, 1.2, 50)

    # ============================================================ 6 - on the ball
    def p_ball_1(self, t):
        self.show([], rt=.1)
        m = self.ballstand((-3.0, -.2), 0, 1.15)
        t.at("a small ball", FadeIn(m), FadeIn(T("ball: 5 mm", 3.0, 1.8, 46, SENSE)), rt=.4)
        t.at("roll, pitch, and turn", self.swing(m, (-3.0, -.2), lambda a: 14 * np.sin(1.5 * TAU * a), 1.15, "ballstand"), FadeIn(T("roll, pitch and yaw", 3.0, .6, 46, KEY)), rt=3.0)
        t.at("cannot fly away", FadeIn(T("but it cannot fly away", 3.0, -.8, 42, GOOD)))

    def p_ball_2(self, t):
        m = self.ballstand((0, .0), 0, 1.2)
        self.show([FadeIn(m)], rt=.3)
        t.at("behaves a bit differently", FadeIn(T("a bit different", -4.2, 1.6, 44, KEY)))
        t.at("It leans", self.swing(m, (0, .0), lambda a: 11 * a, 1.2, "ballstand"), rt=1.4)
        t.at("somebody was pulling", FadeIn(self.arrow_((2.8, .9), (4.6, -.1), BAD, 14)), FadeIn(T("who is pulling?", 4.2, 1.6, 42, BAD)))

    def p_ball_3(self, t):
        self.show([], rt=.1)
        t.at("a pencil", FadeIn(self.pencil_((-3.4, -2.6))))
        t.at("a lamp", FadeIn(self.lamp_((3.4, -.3))))

    def p_ball_4(self, t):
        p, q = self.pencil_((-4.4, -1.4)), self.lamp_((-.6, 1.6))
        self.show([FadeIn(p), FadeIn(q)], rt=.3)
        t.at("gravity tips it over", self.go(p, lambda a: self.pencil_((-4.4, -1.4), 60 * a * a)), FadeIn(T("tips over", -3.9, -2.1, 42, BAD)), rt=1.4)
        t.at("gravity brings it back", self.go(q, lambda a: self.lamp_((-.6, 1.6), 28 * np.cos(2 * TAU * a) * np.exp(-2 * a))), FadeIn(T("comes back", -.6, -2.1, 42, GOOD)), rt=2.0)
        t.at("Your ball isn't", FadeIn(self.ballstand((4.0, .4), 6, .85)), FadeIn(T("gravity plays along", 4.0, -2.1, 40, KEY)))

    def p_ball_5(self, t):
        self.show([FadeIn(self.ballstand((-3.6, -.3), 20, 1.1))], rt=.3)
        t.at("five millimetres", FadeIn(T("5 mm, 20°", 3.0, 2.0, 46)))
        t.at("less than zero point", FadeIn(tex(r"m g h \sin 20^\circ < 0.001\ \mathrm{N\,m}", size=60, color=KEY).move_to([2.9, .9, 0])))
        t.at("our drone is tiny", FadeIn(T("tiny, but so is the drone", 3.0, -.3, 40)))
        t.at("you put it into", FadeIn(T("measure it, and put it", 3.0, -1.4, 40, GOOD)), FadeIn(T("into the simulation", 3.0, -2.0, 40, GOOD)))

    def p_ball_6(self, t):
        self.show([FadeIn(self.floor(-1.6, -6, 0.2, GREY_B)), FadeIn(ok(DashedLine([-6, 1.4, 0], [.2, 1.4, 0], color=BAD, stroke_width=8))), FadeIn(T("limit", -5.4, 1.85, 40, BAD))], rt=.3)
        t.at("a large tilt, and a turn", FadeIn(self.block("large tilt + turn", (3.6, 1.7), KEY, 5.0, 1.1, 44)), *[FadeIn(self.bar(-5.2 + 1.5 * i, -1.6, q, SENSE, None, None, 1.0)) for i, q in enumerate((3.0, .9, 2.0, 1.8))])
        t.at("The yaw goes first", FadeIn(T("give up yaw first", 3.6, .2, 46, POWER)))
        t.at("look at the log", FadeIn(T("did it happen like that?", 3.6, -.9, 38)))
        t.at("beyond its limit", FadeIn(T("no motor beyond its limit?", 0, -2.5, 44, BAD)))

    def p_ball_7(self, t):
        m = self.whoop_top((-3.0, -.1), .9)
        self.show([FadeIn(m)], rt=.3)
        t.at("almost exactly backwards", FadeIn(self.arrow_((-3.0, -1.2), (-2.6, -2.7), GOOD, 12)), FadeIn(T("almost backwards", 3.0, 1.8, 46, KEY)))
        t.at("two ways to get there", FadeIn(T("left or right?", 3.0, .7, 46)))
        t.at("take the short one", self.go(m, lambda a: self.whoop_top((-3.0, -.1), .9, 166 * a)), FadeIn(T("the short way", 3.0, -.5, 46, GOOD)), rt=2.0)
        t.at("change its mind", FadeIn(T("without changing its mind", 3.0, -1.6, 38, BAD)))

    def p_ball_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("all three axes are free", "three free axes", WHITE), ("a bit of gravity", "the stand adds gravity: measure it", KEY), ("cannot do everything", "test when the motors reach the limit", BAD)], 0, 1.3, 1.4, 52)

    # ============================================================ 7 - when the two lines don't agree
    def pair(self, x, real, sim, yr=(0, 1.35), names=True):
        g, P, a, b = self.two_lines(real, sim, (0, x[-1]), yr, x)
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        return P, a, b

    def p_differ_1(self, t):
        x = np.linspace(0, .6, 220)
        P, a, b = self.pair(x, second_order(.45, 20, np.maximum(x - .02, 0)), second_order(.7, 26, x))
        t.at("One from the drone", Create(b), FadeIn(T("drone", 4.3, 1.4, 44, KEY)), rt=1.2)
        t.at("one from the simulation", Create(a), FadeIn(T("simulation", 4.3, .6, 44, SENSE)), rt=1.2)
        t.at("learn the most", FadeIn(T("here you", 4.3, -.6, 42, GOOD)), FadeIn(T("learn the most", 4.3, -1.2, 42, GOOD)))

    def p_differ_2(self, t):
        self.show([FadeIn(T("compare for each step", 0, 2.1, 46, GREY_A))], rt=.3)
        for w, s, x, c in (("how quickly it goes up", "rise", -4.2, SENSE), ("how far it goes beyond", "overshoot", 0, POWER), ("how long it takes", "settling", 4.2, GOOD)):
            t.at(w, FadeIn(self.block(s, (x, .7), c, 3.7, 1.3, 48)), rt=.4)
        t.at("twenty percent", FadeIn(T("more than 20 %: explain it", 0, -1.4, 54, BAD)))

    def p_differ_3(self, t):
        self.show([], rt=.1)
        g, P = self.chart((-4.2, -2.9), 8.4, 2.6, (0, .6), (0, 1.2))
        x = np.linspace(0, .6, 200)
        t.at("later than the simulated", FadeIn(g), FadeIn(self.fake((5.2, -1.6))), FadeIn(self.curve(P, x, second_order(.9, 26, x), SENSE, 7)), FadeIn(self.curve(P, x, second_order(.9, 26, np.maximum(x - .06, 0)), KEY, 7)))

    def p_differ_4(self, t):
        self.show([FadeIn(T("something costs time", 0, 2.1, 50, KEY))], rt=.3)
        self.rows(t, [("The motor might be slower", "a slower motor?", POWER), ("a delay in the loop", "a delay in the loop?", SENSE), ("the inertia is larger", "a larger inertia?", GOOD)], 0, 1.0, .95, 48)
        t.at("one by one", FadeIn(T("test them one by one in the simulation", 0, -2.3, 44)))

    def p_differ_5(self, t):
        g, P = self.chart((-6.0, -2.0), 7.6, 3.8, (0, 3), (0, 1.2), "minutes", "voltage")
        x = np.linspace(0, 3, 120)
        self.show([FadeIn(g), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        t.at("Look at the battery", FadeIn(self.cell((4.4, 1.0), .8, .4, BAD)))
        t.at("its voltage goes down", Create(self.curve(P, x, 1.05 - .09 * x - .02 * np.exp(1.1 * x), BAD, 8)), rt=1.6)
        t.at("less thrust", FadeIn(T("the same order,", 4.3, -.2, 38)), FadeIn(T("less thrust", 4.3, -.8, 38)))
        t.at("into the log as well", FadeIn(T("log the voltage", 4.3, -1.9, 42, KEY)))

    def p_differ_6(self, t):
        self.show([], rt=.1)
        t.at("you change the model", FadeIn(T("change the model, not the gains", 0, 2.1, 48, KEY)))
        for w, s, x in (("the real inertia", "inertia", -4.2), ("the real motor", "motor", 0), ("the real delay", "delay", 4.2)):
            t.at(w, FadeIn(self.block("real " + s, (x, .8), SENSE, 3.7, 1.1, 42)), rt=.4)
        x = np.linspace(0, .6, 200)
        g, P = self.chart((-3.0, -2.7), 6.0, 2.3, (0, .6), (0, 1.3))
        t.at("lie close together", FadeIn(g), FadeIn(self.curve(P, x, second_order(.52, 21, x), SENSE, 7)), FadeIn(self.curve(P, x, second_order(.5, 20, x), KEY, 7)))
        t.at("it has met reality", FadeIn(T("now you", 4.8, -1.2, 40, GOOD)), FadeIn(T("may trust it", 4.8, -1.8, 40, GOOD)))

    def p_differ_7(self, t):
        self.show([FadeIn(self.knob((-3.6, .2), .4, 1.7))], rt=.3)
        t.at("until the lines fit", FadeIn(T("turned until it fits", 2.6, 1.4, 46, BAD)))
        t.at("only painted", FadeIn(T("only painted to look right", 2.6, .2, 42, BAD)))
        t.at("the paint comes off", FadeIn(T("next manoeuvre: the paint is off", 2.4, -1.3, 36, GREY_A)))

    def p_differ_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("A difference isn't", "a difference is no failure", GOOD), ("Find the reason", "find the reason", KEY), ("put it into the model", "put it into the model", SENSE), ("compare again", "compare again", WHITE)], 0, 1.7, 1.2, 52)

    # ============================================================ 8 - the first few seconds in the air
    def p_string_1(self, t):
        m = self.path_(3)
        self.show([FadeIn(m)], rt=.3)
        d = self.whoop((-2.8, .9), 1.0)
        t.at("on a string", self.lit(m, 4), FadeIn(d), FadeIn(ok(Line([-2.8, .45, 0], [-2.8, -1.7, 0], color="#c89b5a", stroke_width=6))), rt=.8)
        t.at("holds itself level", FadeIn(T("level: the drone", 2.8, 1.6, 44, GOOD)))
        t.at("You give the thrust", FadeIn(T("thrust: your thumb", 2.8, .5, 44, KEY)))

    def p_string_2(self, t):
        self.show([FadeIn(self.floor(-1.6)), FadeIn(self.whoop((0, -.5), 1.4))], rt=.3)
        t.at("nowhere to go", *[FadeIn(self.arrow_((s * 1.55, -.7), (s * 1.75, -1.45), SENSE, 9)) for s in (-1, 1)], *[FadeIn(self.arrow_((s * 1.9, -1.4), (s * 3.6, -1.3), SENSE, 9)) for s in (-1, 1)])
        t.at("more lift than usual", FadeIn(self.arrow_((0, .5), (0, 1.8), GOOD, 14)), FadeIn(T("more lift", 1.7, 1.4, 44, GOOD)))
        t.at("hard to calculate", FadeIn(T("near the floor: hard to calculate", 0, -2.4, 44, BAD)))

    def p_string_3(self, t):
        self.show([FadeIn(self.floor(-2.2)), FadeIn(ok(DashedLine([-6, .8, 0], [6, .8, 0], color=KEY, stroke_width=6))), FadeIn(T("half a metre", 4.6, 1.3, 42, KEY))], rt=.3)
        t.at("It gave a strong push", FadeIn(self.ingenuity((-4.4, -1.2), .75)), FadeIn(self.arrow_((-2.5, -1.7), (-2.5, .2), GOOD, 14)))
        m = self.whoop((.6, -1.8), 1.0)
        t.at("Do the same", FadeIn(m), rt=.3)
        t.at("Go up to half a metre", self.go(m, lambda a: self.whoop((.6, -1.8 + 2.6 * a), 1.0)), rt=1.0)
        t.do(FadeIn(T("do not creep", 4.4, -.8, 44, BAD)), rt=.4)

    def p_string_4(self, t):
        m = self.whoop((-4.0, -1.2), .9)
        self.show([FadeIn(m), FadeIn(ok(Rectangle(width=.5, height=3.0, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to([5.6, -1.3, 0])))], rt=.3)
        t.at("it slides slowly", self.go(m, lambda a: self.whoop((-4.0 + 6.5 * a, -1.2), .9)), rt=3.0)

    def p_string_5(self, t):
        self.show([FadeIn(self.floor(-2.0))], rt=.3)
        t.at("holds the attitude", FadeIn(T("it knows the attitude, not the place", 0, 2.1, 44, KEY)))
        m = self.whoop((-3.6, .1), 1.0, 1)
        t.at("only one degree", FadeIn(m), FadeIn(T("1°", -3.6, 1.1, 46, BAD)), rt=.3)
        t.at("almost eighty centimetres", self.go(m, lambda a: self.whoop((-3.6 + 4.6 * a * a, .1), 1.0, 1)), FadeIn(ok(DoubleArrow([-3.6, -1.2, 0], [1.0, -1.2, 0], buff=0, color=BAD, stroke_width=8, tip_length=.25))), FadeIn(T("3 s: almost 80 cm", 3.9, -1.2, 40, BAD)), rt=2.0)
        t.at("with your thumbs", FadeIn(T("for now, you hold the position", 0, -2.6, 42, GOOD)))

    def p_string_6(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Ten seconds are enough", "10 seconds are enough", KEY), ("Then you land", "land, turn it off", SENSE), ("read the diary", "read the diary", WHITE), ("If it was calm", "calm, and close to the order: good", GOOD)], 0, 1.7, 1.2, 50)

    def p_string_7(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Leave the floor quickly", "leave the floor quickly", GOOD), ("hover for ten seconds", "hover 10 seconds, and land", KEY), ("It will drift", "it drifts: that is normal", SENSE)], 0, 1.3, 1.4, 54)

    # ============================================================ 9 - what stays
    def p_recap_1(self, t):
        self.show([], rt=.1)
        self.rows(t, [("with a multimeter", "multimeter, limit, no propellers", KEY), ("every number, and every sign", "every number, every sign", SENSE), ("each propeller", "each propeller, with your eyes", GOOD)], 0, 1.3, 1.4, 52)

    def p_recap_2(self, t):
        a = self.hinge((-3.6, .5), 0, .95)
        self.show([FadeIn(a)], rt=.3)
        t.at("tuned the inner loop", self.swing(a, (-3.6, .5), lambda q: 18 * np.sin(TAU * q), .95), FadeIn(T("inertia, motor, two loops", -3.4, -2.4, 40)), rt=2.0)
        b = self.ballstand((3.6, .1), 0, .85)
        t.at("And on the ball", FadeIn(b), FadeIn(T("all three axes", 3.6, -2.4, 42)), rt=.4)
        t.do(self.swing(b, (3.6, .1), lambda q: 12 * np.sin(TAU * q), .85, "ballstand"), rt=1.8)

    def p_recap_3(self, t):
        x = np.linspace(0, .6, 200)
        g, P = self.chart((-6.0, -1.6), 5.6, 3.4, (0, .6), (0, 1.35))
        self.show([FadeIn(g), FadeIn(self.curve(P, x, second_order(.52, 21, x), SENSE, 7)), FadeIn(self.curve(P, x, second_order(.5, 20, x), KEY, 7)), FadeIn(self.fake((-2.0, 2.5)))], rt=.3)
        t.at("with their helicopter", FadeIn(ok(Line([1.0, -1.6, 0], [6.4, -1.6, 0], color=MARS_, stroke_width=16))), FadeIn(self.ingenuity((3.8, -.6), .9)))
        t.at("flew on Mars", FadeIn(T("it flew on Mars", 3.8, 1.6, 46, GOOD)))

    def p_recap_4(self, t):
        self.show([FadeIn(T("your turn: lab, Module 7", 0, 2.2, 50, KEY))], rt=.3)
        self.steps(t, [("three to five sessions", "3 to 5 sessions of 2 to 3 hours"), ("late at night", "not late at night, not alone"), ("a short report", "a short report"), ("your ticket", "then: the first hover on the string")], -5.0, 1.1, 1.05, 46)

    def p_recap_5(self, t):
        self.show([FadeIn(T("next: the last metre", 0, 2.1, 54, KEY)), FadeIn(self.floor(-2.4))], rt=.3)
        m = self.whoop((0, -2.0), 1.0, 0, eye=True)
        t.at("an eye for the height", FadeIn(m), rt=.4)
        t.at("leave the ground", self.go(m, lambda a: self.whoop((0, -2.0 + 2.6 * smooth(a)), 1.0, 0, eye=True)), rt=1.6)
        t.at("come down on a path", self.go(m, lambda a: self.whoop((0, .6 - 2.6 * smooth(a)), 1.0, 0, eye=True)), rt=2.4)
