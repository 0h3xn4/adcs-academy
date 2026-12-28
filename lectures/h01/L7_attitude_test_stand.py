"""h01.L7 - Attitude control on a test stand: the pictures.

The words are in L7_attitude_test_stand.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). No gains and no mixer matrix are shown: the learner designs them. Curves that
look like measurements are simulated and marked. Sources: L7_attitude_test_stand.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

J, TM, M_, D_ = 3e-5, .03, .05, .005                                                    # kg m^2, s, kg, m: the example of the voice
assert round(np.degrees(1e-3 * .1 / J)) == 191 and round(np.degrees(1e-3 * .01 / J)) == 19
assert round(np.degrees(np.arctan(20 * TM))) == 31 and 5.5 < np.degrees(20 * .005) < 6 and round(100 * .15) == 15
assert round(.002 * 9.81 * .04 * 1e4) == 8 and round(np.degrees(.002 * 9.81 * .04 / .01), 1) == 4.5
assert round(M_ * 9.81 * D_ * np.sin(np.radians(20)) * 1e4) == 8 and round(np.sqrt(J / (M_ * 9.81 * D_)), 1) == .1
assert round(1 - (3.5 / 4.2) ** 2, 2) == .31 and round(9.81 * np.sin(np.radians(1)), 2) == .17 and round(.5 * 9.81 * np.radians(1) * 9, 2) == .77


def rate_loop(kp, cmd, T=.6, tm=TM, j=J, delay=0.0, dt=5e-4):
    """The rate (deg/s) of a hinge stand with a proportional rate loop; cmd is a function of the time."""
    n, d = int(T / dt), int(delay / dt)
    p, m, out, u = 0., 0., np.zeros(n), np.zeros(n)
    for i in range(n):
        u[i] = kp * (cmd(i * dt) - p)
        m += dt / tm * ((u[i - d] if i >= d else 0.) - m)
        p += dt * m / j
        out[i] = p
    return np.arange(n) * dt, out


def att_loop(kr, ka, cmd, T=2.0, dist=0.0, ki=0.0, dt=1e-3, tm=TM, j=J):
    """The attitude (deg) with a cascade: rate gain kr, attitude gain ka, integral gain ki, a torque dist from t = 0.3 s."""
    n = int(T / dt)
    p, m, a, z, out = 0., 0., 0., 0., np.zeros(n)
    for i in range(n):
        e = cmd(i * dt) - a
        z += dt * e
        m += dt / tm * (kr * (ka * e + ki * z - p) - m)
        p += dt * (m + (dist if i * dt > .3 else 0.)) / j
        a += dt * p
        out[i] = a
    return np.arange(n) * dt, out


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {}

    # ------------------------------------------------------------------ helpers
    def plot(self, xr, yr, xname, yname, *curves, o=(-5.8, -2.0), w=7.0, h=4.0):
        """Axes and curves (x, y, colour) that are there from the start."""
        g, P = self.chart(o, w, h, xr, yr, xname, yname)
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45))), *[FadeIn(self.curve(P, x, y, c, 6)) for x, y, c in curves]], rt=.4)
        return P

    # ============================================================ 0 - scope of the lab
    def p_open_1(self, t):
        self.show([FadeIn(self.title_("Module 7: attitude control on a test stand"))], rt=.4)
        t.at("on a hinge", FadeIn(self.hinge((-3.4, .3), 12, .9)), FadeIn(T("hinge: 1 axis", -3.4, -2.6, 38, KEY)))
        t.at("on a ball joint", FadeIn(self.ballstand((3.4, -.1), 10, .9)), FadeIn(T("ball joint: 3 axes", 3.4, -2.6, 38, KEY)))

    def p_open_2(self, t):
        self.show([FadeIn(self.title_("Ingenuity, tests on the ground"))], rt=.4)
        t.at("The engineers of", FadeIn(self.ingenuity((-3.8, -.5), .95)))
        self.points(t, [("on a force and torque", "force and torque sensor"), ("on a gimbal", "gimbal, roll and pitch free"), ("in a vacuum chamber", "chamber at Mars density"), ("with defined commands", "defined excitation", GOOD)], -.8, 1.2, 1.0, 40)

    def p_open_3(self, t):
        self.top("one rotor coefficient")
        self.spec(t, [("two and a half times larger", "model", "1.0", SENSE), ("than the value of the model", "measured", "≈ 2.5", BAD)], -3.4, .8, 3.4, 1.0, 1.15, 50)
        t.at("On the stand, this", FadeIn(T("on the stand: a finding", 0, -1.4, 44, GOOD)))
        t.at("In flight", FadeIn(T("in flight: a possible loss", 0, -2.3, 44, BAD)))

    def p_open_4(self, t):
        self.top("contents")
        self.points(t, [("the commissioning", "commissioning, polarity"), ("the identification", "identification of the plant"), ("the tuning", "rate loop, attitude loop"), ("the ball joint", "ball joint, comparison"), ("the first hover", "first hover on a tether")], -4.0, 1.3, .95, 44)

    def p_open_5(self, t):
        self.show([FadeIn(self.whoop_top((-3.6, -.2), 1.1))], rt=.3)
        t.at("the propellers are mounted", FadeIn(T("propellers mounted", 2.6, 1.0, 44, BAD)))
        t.at("The safety concept", FadeIn(T("precondition:", 2.6, -.2, 40, GREY_A)), FadeIn(T("video 2, safety concept", 2.6, -.9, 42, KEY)))

    def p_open_6(self, t):
        self.top("objectives")
        self.points(t, [("commission the drive", "safe commissioning sequence"), ("identify the inertia", "identify inertia and motor lag"), ("tune a cascaded", "tune a cascaded controller"), ("improve the model", "improve the model with deviations", GOOD)], -4.8, 1.2, 1.05, 44)

    # ============================================================ 1 - commissioning
    def p_com_1(self, t):
        self.top("supply")
        self.spec(t, [("the current is limited", "USB", "current limited", GOOD), ("without any limitation", "lithium battery", "not limited", BAD)], -4.4, .2, 4.6, .9, 1.25, 48)
        t.at("A short circuit", FadeIn(T("short circuit: board destroyed, fire", 0, -1.8, 42, BAD)))

    def p_com_2(self, t):
        self.show([FadeIn(self.board((-4.2, -.1), 1.0))], rt=.3)
        self.points(t, [("measure the resistance", "resistance between the battery pads", KEY), ("A solder bridge", "a solder bridge is sufficient", BAD), ("after every change", "after every change of the wiring", GOOD)], -1.2, 1.0, 1.2, 40)

    def p_com_3(self, t):
        self.top("first tests with battery power")
        self.points(t, [("without propellers", "no propellers", GOOD), ("the firmware limits", "motor commands limited, e.g. 30 %", GOOD), ("independent of the controller", "limit independent of the controller", GOOD)], -5.0, 1.0, 1.2, 46)

    def p_com_4(self, t):
        self.top("shutdown functions, tested in every session")
        self.spec(t, [("The kill switch", "kill switch", "switch on the remote control", KEY), ("The loss of the radio", "loss of the link", "remote control off", KEY), ("the tilt limit", "tilt limit", "tilt the vehicle by hand", KEY)], -5.2, -.6, 5.6, 1.0, 1.15, 44)
        t.at("repeated and logged", FadeIn(T("logged", 0, -2.3, 42, GOOD)))

    def p_com_5(self, t):
        self.show([FadeIn(T("trigger of the shutdown", 0, 1.1, 48, WHITE))], rt=.3)
        t.at("the total attitude error", FadeIn(T("total attitude error?", 0, -.3, 50, KEY)))

    def p_com_6(self, t):
        self.top("yaw command of 180 deg")
        t.at("because it also contains", FadeIn(self.whoop_top((-4.0, -.5), .7)), FadeIn(ok(Arc(radius=2.15, start_angle=PI / 2, angle=PI, arc_center=[-4.0, -.5, 0], color=KEY, stroke_width=8))))
        self.spec(t, [("the error is large", "attitude error", "180 deg", BAD), ("the vehicle is level", "tilt", "0 deg", GOOD)], -.9, 2.9, 5.8, .6, 1.15, 42)
        t.at("has to measure the hazard", FadeIn(T("measure the hazard: tilt", 2.4, -1.9, 42, GOOD)))

    def p_com_7(self, t):
        self.top("key points")
        self.points(t, [("Check for a short", "short circuit check"), ("remove the propellers", "no propellers, limited commands"), ("the kill switch", "kill switch, link loss, tilt limit", GOOD)], -4.6, 1.0, 1.2, 46)

    # ============================================================ 2 - polarity
    def p_pol_1(self, t):
        self.top("allocation")
        self.flow(t, [("from the thrust and three", "thrust, 3 torques", KEY), ("It assumes a certain", "allocation", SENSE), ("a direction of rotation", "4 motor commands", GOOD)], .8, -5.8, 5.8, 1.4, .9, 40)
        t.at("a direction of rotation", FadeIn(T("assumes: number, position, direction", 0, -1.0, 42)))

    def p_pol_2(self, t):
        self.show([FadeIn(self.whoop_top((-3.6, -.4), 1.1, props=False))], rt=.3)
        self.points(t, [("started individually", "one motor at a time, low command"), ("the correct motor turns", "position"), ("its direction is", "direction of rotation"), ("motor one is at", "motor 1: front right, CCW", GOOD)], -.9, 1.3, 1.0, 38)

    def p_pol_3(self, t):
        self.show([FadeIn(self.whoop((-3.4, -.2), 1.2, 18, props=False))], rt=.3)
        t.at("you tilt the vehicle", FadeIn(T("tilted by hand", -3.4, -2.2, 36, GREY_A)))
        t.at("The motors on the lower", FadeIn(ok(arrow2([-2.0, -.7, 0], [-2.0, 1.0, 0], GOOD, sw=12, tip=.3))), FadeIn(T("lower side: faster", 2.6, .9, 44, GOOD)))
        t.at("for pitch and for yaw", FadeIn(T("then pitch and yaw", 2.6, -.2, 42)))

    def p_pol_4(self, t):
        self.top("polarity test, end to end")
        self.flow(t, [("the polarity test", "sensor", SENSE), ("end to end", "software", KEY), ("sign errors in the chain", "actuator", GOOD)], .9, -5.6, 5.6, 1.2, .9, 44)
        t.at("cancels", FadeIn(T("even number of sign errors: cancels", 0, -.7, 40, GREY_A)))
        t.at("a test of single components", FadeIn(T("test of single components: not sufficient", 0, -1.6, 40, BAD)))

    def p_pol_5(self, t):
        self.show([FadeIn(T("one wrong sign, undetected", 0, 1.0, 50, BAD))], rt=.3)
        t.at("remains undetected", FadeIn(T("consequence?", 0, -.4, 50, KEY)))

    def p_pol_6(self, t):
        x = np.linspace(0, .6, 120)
        P = self.plot((0, .6), (0, 60), "s", "tilt (deg)")
        t.at("the motion diverges", Create(self.curve(P, x, np.minimum(1.0 * np.cosh(x / .11), 60), BAD, 7)), FadeIn(T("positive feedback", 4.2, 1.2, 40, BAD)), rt=1.4)
        t.at("the mechanical stop", FadeIn(T("stand: stop", 4.2, .2, 42)))
        t.at("a fraction of a second", FadeIn(T("flight: no time to react", 4.0, -.8, 34, BAD)))

    def p_pol_7(self, t):
        self.show([FadeIn(self.whoop_top((-3.6, -.2), 1.15))], rt=.3)
        t.at("of the wrong type", FadeIn(ok(Circle(.85, color=BAD, stroke_width=9).move_to([-2.35, 1.05, 0]))))
        self.points(t, [("the thrust points", "wrong type: thrust reversed", BAD), ("inspect each propeller", "inspect each propeller", KEY), ("Document how", "document the method", GOOD)], -.6, .9, 1.2, 42)

    def p_pol_8(self, t):
        self.top("key points")
        self.points(t, [("Verify the numbering", "numbering, direction, polarity"), ("without propellers", "without propellers, with a prediction"), ("inspect the type", "then: type of each propeller", GOOD)], -4.8, 1.0, 1.2, 46)

    # ============================================================ 3 - identification
    def p_idn_1(self, t):
        self.show([FadeIn(self.hinge((-3.6, .4), 10, 1.0))], rt=.4)
        self.points(t, [("three millimetres", "steel rod, 3 mm"), ("small ball bearings", "two ball bearings"), ("Only roll is free", "only roll is free", GOOD), ("are blocked", "no translation")], -.4, 1.4, 1.0, 42)

    def p_idn_2(self, t):
        self.show([FadeIn(self.hinge((-3.6, .4), 0, 1.0))], rt=.4)
        self.points(t, [("clamped to a heavy base", "clamped to a heavy base", GOOD), ("Wear eye protection", "eye protection", GOOD), ("the plane of the propellers", "propeller plane: keep clear", GOOD)], -1.0, 1.0, 1.2, 40)

    def p_idn_3(self, t):
        self.top("plant of the roll axis")
        t.at("the motor lag", FadeIn(self.block("motor lag", (-3.6, 1.0), POWER, 3.6, 1.0, 40)), FadeIn(tex(r"\frac{1}{\tau_m s + 1}", size=60, color=POWER).move_to([-3.6, -.5, 0])))
        t.at("accelerates the inertia", FadeIn(self.block("inertia", (1.0, 1.0), SENSE, 3.6, 1.0, 40)), FadeIn(tex(r"\frac{1}{J s}", size=60, color=SENSE).move_to([1.0, -.5, 0])), FadeIn(ok(arrow2([-1.75, 1.0, 0], [-.85, 1.0, 0], WHITE, sw=7, tip=.2))))
        t.at("the roll rate", FadeIn(ok(arrow2([2.85, 1.0, 0], [3.8, 1.0, 0], WHITE, sw=7, tip=.2))), FadeIn(T("roll rate", 5.0, 1.0, 38)))
        t.at("two parameters", FadeIn(T("two parameters: inertia, time constant", 0, -2.0, 40, KEY)))

    def p_idn_4(self, t):
        x = np.linspace(0, .2, 200)
        y = np.degrees(1e-3 / J * (x - TM * (1 - np.exp(-x / TM))))
        P = self.plot((0, .2), (0, 340), "s", "rate (deg/s)")
        t.at("you record the rate", Create(self.curve(P, x, y, SENSE, 7)), rt=1.2)
        t.at("the slope of the rate", FadeIn(ok(DashedLine(P(TM, 0), P(.2, np.degrees(1e-3 / J * (.2 - TM))), color=KEY, stroke_width=6))), FadeIn(tex(r"\text{slope} = \frac{\tau}{J}", size=54, color=KEY).move_to([4.2, .9, 0])))
        t.at("The delay at the beginning", FadeIn(Dot(P(TM, 0), radius=.15, color=POWER)), FadeIn(T("start: motor lag", 4.1, -.6, 38, POWER)))

    def p_idn_5(self, t):
        x = np.linspace(0, .35, 400)
        u = np.where(x < .1, 1., np.where(x < .2, -1., 0.))
        m = np.zeros(400)
        for i in range(1, 400):
            m[i] = m[i - 1] + (x[1] - x[0]) / TM * (u[i] - m[i - 1])
        r = np.cumsum(m) * (x[1] - x[0])
        a = np.cumsum(r)
        self.show([FadeIn(self.fake((5.0, 2.45)))], rt=.3)
        for c, y, v, s, col in (("a doublet", 1.7, u, "torque command", KEY), ("the rate returns to zero", .1, r / r.max(), "rate", SENSE), ("the angle has changed", -1.9, a / a.max(), "angle", GOOD)):
            t.at(c, FadeIn(ok(VGroup(Line([-2.0, y, 0], [5.8, y, 0], color=GREY_D, stroke_width=3), VMobject(color=col, stroke_width=6).set_points_as_corners([[-2.0 + 7.8 * p / .35, y + .6 * q, 0] for p, q in zip(x, v)]), self.fit_(txt(s, 36, col), 3.7).move_to([-6.0, y, 0], aligned_edge=LEFT)))), rt=.7)

    def p_idn_6(self, t):
        self.top("example: J = 0.000 03 kg m², 0.001 N m, pulses of 0.1 s")
        self.eqs(t, [("the maximum rate", r"\frac{\tau\,T}{J} = 190\ \mathrm{deg/s}", KEY), ("the final angle", r"\frac{\tau\,T^2}{J} = 19\ \mathrm{deg}", KEY)], 0, .9, 1.6, 60)
        t.at("check the travel", FadeIn(T("check the travel of the stand", 0, -2.2, 42, GOOD)))

    def p_idn_7(self, t):
        self.top("controller during the test")
        self.spec(t, [("a low proportional gain", "proportional part", "low gain, against drift", GOOD), ("The integral part", "integral part", "off", BAD), ("the actual motor commands", "identification", "uses the logged commands", KEY)], -5.2, -.6, 5.8, 1.0, 1.2, 44)

    def p_idn_8(self, t):
        self.show([FadeIn(T("J identified ≠ J calculated", 0, 1.0, 50, SENSE))], rt=.3)
        t.at("differs", FadeIn(T("which value for the design?", 0, -.4, 48, KEY)))

    def p_idn_9(self, t):
        self.top("effects of the stand")
        self.points(t, [("The rod adds inertia", "inertia of the rod"), ("the parallel axis theorem", "axis outside the centre of mass"), ("gravity acts as a spring", "gravity acts as a spring"), ("Then the measured value", "corrected: measured value has priority", GOOD)], -5.0, 1.2, 1.05, 44)

    def p_idn_10(self, t):
        self.top("key points")
        self.points(t, [("A doublet with", "doublet: inertia and motor lag"), ("The amplitude is limited", "amplitude within the travel"), ("the effects of the stand", "correct the effects of the stand", GOOD)], -4.6, 1.0, 1.2, 46)

    # ============================================================ 4 - rate loop
    def cascade(self, y=.9, on=(1, 1)):
        g = VGroup()
        for i, (s, x, c) in enumerate((("attitude loop", -4.2, KEY), ("rate loop", 0, SENSE), ("vehicle", 4.2, WHITE))):
            g.add(self.block(s, (x, y), c if i == 2 or on[i] else GREY_D, 3.4, 1.1, 40))
        g.add(arrow2([-2.45, y, 0], [-1.75, y, 0], WHITE, sw=7, tip=.2), arrow2([1.75, y, 0], [2.45, y, 0], WHITE, sw=7, tip=.2))
        for x, h, c, o in ((0, 1.1, SENSE, on[1]), (-4.2, 1.9, KEY, on[0])):
            if o:
                z = 3.9 if x == 0 else 4.7
                g.add(Line([z, y - .55, 0], [z, y - h, 0], color=c, stroke_width=6), Line([z, y - h, 0], [x, y - h, 0], color=c, stroke_width=6), arrow2([x, y - h, 0], [x, y - .58, 0], c, sw=6, tip=.2))
        return ok(g)

    def p_rat_1(self, t):
        self.show([FadeIn(self.title_("cascade"))], rt=.3)
        g = self.cascade(.8)
        t.at("The inner loop controls", FadeIn(ok(VGroup(*g[1:3], g[4], *g[5:8]))))
        t.at("the outer loop gives", FadeIn(ok(VGroup(g[0], g[3], *g[8:]))))
        t.at("is tuned first", FadeIn(T("inner loop first", 0, -2.2, 44, GOOD)))

    def p_rat_2(self, t):
        self.top("increase of the gain")
        self.spec(t, [("half of the designed gain", "start", "50 % of the design", GOOD), ("twenty to thirty percent", "steps", "+20 to 30 %", KEY), ("five to ten percent", "final adjustment", "+5 to 10 %", KEY)], -4.6, .8, 4.8, 1.0, 1.15, 46)

    def p_rat_3(self, t):
        self.show([FadeIn(T("design with margins", 0, 1.0, 50, GOOD))], rt=.3)
        t.at("the full value", FadeIn(T("why not the full gain?", 0, -.4, 50, KEY)))

    def step_(self, f, T=.6):
        """Rate response to a step of 100 deg/s with the gain f J/s."""
        x, y = rate_loop(f * J, lambda s: 100., T)
        return x[::6], y[::6]

    def p_rat_4(self, t):
        P = self.plot((0, .6), (0, 200), "s", "rate (deg/s)")
        t.at("A gain that is too low", Create(self.curve(P, *self.step_(5), GOOD, 7)), FadeIn(T("too low: slow", 4.2, 1.2, 40, GOOD)), rt=1.0)
        x, y = rate_loop(38 * J, lambda s: 100., .6, delay=.012)
        t.at("A gain that is too high", Create(self.curve(P, x[::4], np.clip(y[::4], 0, 200), BAD, 7)), FadeIn(T("too high: oscillation", 4.0, .3, 36, BAD)), rt=1.0)
        t.at("whether the model is valid", FadeIn(T("test of the model", 4.2, -.9, 40, KEY)))

    def p_rat_5(self, t):
        self.top("phase at the crossover, 20 rad/s")
        self.eqs(t, [("thirty one degrees", r"\text{motor lag 30 ms:}\quad \arctan(20 \cdot 0.03) = 31^\circ", BAD), ("almost six degrees", r"\text{delay 5 ms:}\quad 20 \cdot 0.005\ \mathrm{rad} = 5.7^\circ", BAD)], 0, 1.0, 1.4, 56)
        t.at("Both increase", FadeIn(T("both increase with the crossover frequency", 0, -1.8, 40, KEY)))

    def p_rat_6(self, t):
        x, y = rate_loop(14 * J, lambda s: 100. if s < .15 else (-100. if s < .3 else 0.), .6)
        P = self.plot((0, .6), (-140, 140), None, "rate (deg/s)")
        t.at("one hundred degrees per second", FadeIn(self.curve(P, [0, 0, .15, .15, .3, .3, .6], [0, 100, 100, -100, -100, 0, 0], GREY_B, 5)), Create(self.curve(P, x[::5], y[::5], SENSE, 7)), rt=1.2)
        t.at("at most fifteen degrees", FadeIn(T("≤ 0.15 s: ≤ 15 deg", 4.1, .9, 38, KEY)))
        t.at("the tilt limit", FadeIn(T("travel, tilt limit", 4.2, -.2, 38, GOOD)))

    def p_rat_7(self, t):
        x, y = rate_loop(14 * J, lambda s: 100., .6)
        a, b = rate_loop(14 * J, lambda s: 100., .6, tm=.04, delay=.004)
        r = np.random.default_rng(4)
        P = self.plot((0, .6), (0, 160), "s", "rate (deg/s)")
        t.at("Compare the rise time", Create(self.curve(P, x[::6], y[::6], SENSE, 7)), FadeIn(T("simulation", 4.2, 1.2, 40, SENSE)), rt=.8)
        t.at("using the same gain", Create(self.curve(P, a[::12], b[::12] + 1.5 * r.standard_normal(len(a[::12])), KEY, 5)), FadeIn(T("“measured”", 4.2, .4, 40, KEY)), rt=.8)
        t.at("the limit of the model", FadeIn(T("limit of the model", 4.2, -.8, 38, BAD)))

    def p_rat_8(self, t):
        self.top("indications of a gain that is too high")
        self.points(t, [("A rough sound", "rough sound of the motors", BAD), ("motors that are hot", "hot motors after a short run", BAD), ("amplified measurement noise", "cause: amplified measurement noise"), ("reduce the gain", "stop, reduce the gain", GOOD)], -4.8, 1.2, 1.05, 46)

    def p_rat_9(self, t):
        self.top("key points")
        self.points(t, [("the inner loop first", "inner loop first"), ("half of the design gain", "from half of the design gain, small steps"), ("compare each step", "compare each step with the simulation", GOOD), ("limit the achievable", "motor lag and delays limit the bandwidth")], -5.2, 1.2, 1.05, 44)

    # ============================================================ 5 - attitude loop
    def p_att_1(self, t):
        x, y = att_loop(14 * J, 4.5, lambda s: 10. if s < 1 else (20. if s < 2 else 0.), 3.0)
        P = self.plot((0, 3), (-4, 26), None, "roll (deg)")
        t.at("ten and twenty degrees", FadeIn(self.curve(P, [0, 0, 1, 1, 2, 2, 3], [0, 10, 10, 20, 20, 0, 0], GREY_B, 5)), Create(self.curve(P, x[::10], y[::10], KEY, 7)), rt=1.6)
        for k, (c, s) in enumerate((("the rise time", "rise time"), ("the overshoot", "overshoot"), ("the settling time", "settling time"))):
            t.at(c, FadeIn(T(s, 4.2, 1.1 - .9 * k, 40)), rt=.4)

    def p_att_2(self, t):
        self.show([FadeIn(self.hinge((-3.2, .4), -8, 1.0))], rt=.4)
        t.at("with a wooden stick", FadeIn(ok(arrow2([-6.4, 1.5, 0], [-5.1, .5, 0], "#b98a4e", sw=16, tip=.3))))
        self.points(t, [("never with the hand", "never with the hand", BAD), ("return to the commanded", "return to the command", GOOD), ("a sustained oscillation", "no sustained oscillation", GOOD)], .2, 1.0, 1.2, 42)

    def p_att_3(self, t):
        self.show([FadeIn(self.hinge((-3.4, .4), 0, 1.0, spin=False))], rt=.4)
        t.at("clamp a small known mass", FadeIn(ok(Rectangle(width=.5, height=.36, color=WHITE, stroke_width=4, fill_color=KEY, fill_opacity=1).move_to([-2.1, .05, 0]))), FadeIn(ok(arrow2([-2.1, -.2, 0], [-2.1, -1.4, 0], KEY, sw=10, tip=.28))))
        t.at("command zero degrees", FadeIn(T("command: 0 deg", 3.0, .8, 44)))
        t.at("a constant torque", FadeIn(T("constant torque", 3.0, -.3, 44, KEY)))

    def p_att_4(self, t):
        self.show([FadeIn(T("constant torque", 0, 1.0, 50, KEY))], rt=.3)
        t.at("without an integral", FadeIn(T("without an integral part?", 0, -.4, 50)))

    def p_att_5(self, t):
        self.top("proportional controller: remaining error")
        self.eqs(t, [("two grams", r"\tau_d = 2\ \mathrm{g}\cdot g \cdot 4\ \mathrm{cm} = 7.8 \times 10^{-4}\ \mathrm{N\,m}"), ("four and a half degrees", r"\Delta\varphi = \frac{\tau_d}{k} = \frac{7.8 \times 10^{-4}}{0.01}\ \mathrm{rad} = 4.5^\circ", BAD)], 0, 1.0, 1.6, 56)

    def p_att_6(self, t):
        tau = .002 * 9.81 * .04
        kr = 14 * J
        d = -np.degrees(tau)                                                              # the model counts in degrees
        x, a = att_loop(kr, .01 / kr, lambda s: 0., 3.0, dist=d)
        x, b = att_loop(kr, .01 / kr, lambda s: 0., 3.0, dist=d, ki=90.)
        assert abs(a[-1] + 4.5) < .1 and abs(b[-1]) < .1, (a[-1], b[-1])
        P = self.plot((0, 3), (-7, 3), None, "roll (deg)", (x[::10], a[::10], BAD))
        t.at("the error returns to zero", Create(self.curve(P, x[::10], b[::10], GOOD, 7)), FadeIn(T("with integral part", 4.1, 1.2, 36, GOOD)), FadeIn(T("without", 4.1, .4, 36, BAD)), rt=1.4)
        t.at("the disturbance torque", FadeIn(T("integrator =", 4.1, -.6, 36)), FadeIn(T("disturbance torque", 4.1, -1.2, 36)))

    def p_att_7(self, t):
        self.top("the same effect")
        self.spec(t, [("a battery that isn't centred", "drone in flight", "battery not centred", KEY), ("the solar pressure", "satellite", "solar pressure, offset of the CoM", SENSE)], -5.2, -1.2, 5.6, .9, 1.3, 44)
        t.at("absorbs them", FadeIn(T("absorbed by the integral part", 0, -1.8, 42, GOOD)))

    def p_att_8(self, t):
        self.top("three tests")
        self.spec(t, [("Attitude steps", "attitude steps", "dynamics", SENSE), ("a push shows", "push", "disturbance rejection", KEY), ("an offset mass shows", "offset mass", "integral action, error zero", GOOD)], -4.8, -.4, 5.0, 1.0, 1.15, 46)

    # ============================================================ 6 - ball joint
    def p_bal_1(self, t):
        self.show([FadeIn(self.ballstand((-3.6, 0), 12, 1.0))], rt=.4)
        self.points(t, [("five millimetres", "ball joint, 5 mm"), ("All three rotations", "three rotations free", GOOD), ("a mechanical limit", "limit of the tilt"), ("an air bearing", "satellites: air bearing", SENSE)], -.4, 1.4, 1.05, 42)

    def pend(self, at, up=True, k=1.0):
        """The pivot, the centre of mass and the weight, tilted by 20 degrees."""
        o = pic(at)
        d = 1.7 * k * np.array([np.sin(np.radians(20)), np.cos(np.radians(20)), 0]) * (1 if up else -1)
        return ok(VGroup(DashedLine(o + 2.0 * k * UP, o + 2.0 * k * DOWN, color=GREY_D, stroke_width=4), Line(o, o + d, color=WHITE, stroke_width=10), Dot(o, radius=.17, color=GREY_B), Dot(o + d, radius=.22, color=KEY), arrow2(o + d, o + d + 1.0 * k * DOWN, BAD, sw=10, tip=.26)))

    def p_bal_2(self, t):
        self.show([FadeIn(self.title_("pivot and centre of mass"))], rt=.3)
        t.at("the stand itself adds", FadeIn(self.pend((-3.4, -.8))), FadeIn(T("centre of mass", -.7, 1.0, 34, KEY)), FadeIn(T("pivot", -4.4, -.8, 34, GREY_A)))
        t.at("with a lever arm", FadeIn(tex(r"\tau_g = m\,g\,d\,\sin\varphi", size=62, color=BAD).move_to([3.2, .2, 0])))

    def p_bal_3(self, t):
        self.show([FadeIn(self.pend((-3.2, -.6)))], rt=.3)
        t.at("stabilise", FadeIn(T("stabilising or destabilising?", 2.8, .4, 38, KEY)))

    def p_bal_4(self, t):
        self.show([], rt=.1)
        t.at("It destabilises it", FadeIn(self.pend((-3.2, -.2), True, .85)), FadeIn(T("pivot below: unstable", -3.2, -2.5, 38, BAD)))
        t.at("above the centre of mass", FadeIn(self.pend((3.2, .4), False, .85)), FadeIn(T("pivot above: optimistic", 3.2, -2.5, 38, KEY)))
        t.at("neither effect", FadeIn(T("free flight: none", 0, 2.3, 38, GOOD)))

    def p_bal_5(self, t):
        self.top("50 g, 5 mm, 20 deg")
        self.eqs(t, [("eight ten thousandths", r"\tau_g = m\,g\,d\,\sin\varphi = 8 \times 10^{-4}\ \mathrm{N\,m}", BAD), ("one tenth of a second", r"T = \sqrt{\frac{J}{m\,g\,d}} \approx 0.1\ \mathrm{s}", KEY)], 0, 1.1, 1.6, 58)
        t.at("faster than that", FadeIn(T("the loops have to be faster", 0, -2.1, 42, GOOD)))

    def p_bal_6(self, t):
        self.top("gravity torque in the model")
        self.points(t, [("measure the distance", "stand: distance measured"), ("add the torque", "stand: torque in the model", KEY), ("optimise the controller", "otherwise: a controller for the stand", BAD), ("for the flight", "flight: torque = 0", GOOD)], -4.8, 1.2, 1.05, 46)

    def p_bal_7(self, t):
        self.top("large tilt and yaw step at the same time")
        self.points(t, [("exceeds the capability", "demand above the capability", BAD), ("yaw is reduced first", "yaw is reduced first", KEY), ("The log must show", "priority visible in the log", GOOD), ("may exceed its limits", "all commands within the limits", GOOD)], -4.8, 1.2, 1.05, 46)

    def p_bal_8(self, t):
        o = np.array([-3.2, -.2, 0])
        self.show([FadeIn(self.whoop_top((-3.2, -.2), .8))], rt=.3)
        t.at("one hundred and eighty", FadeIn(T("yaw command near 180 deg", 2.6, 1.4, 40)))
        t.at("take the shorter path", FadeIn(ok(Arc(radius=2.1, start_angle=PI / 2, angle=-np.radians(172), arc_center=o, color=GOOD, stroke_width=9))), FadeIn(T("shorter path", 2.6, .4, 42, GOOD)))
        t.at("must not switch", FadeIn(ok(DashedVMobject(Arc(radius=2.1, start_angle=PI / 2, angle=np.radians(186), arc_center=o, color=BAD, stroke_width=6)))), FadeIn(T("no switching", 2.6, -.5, 42, BAD)))
        t.at("the sign logic", FadeIn(T("sign of the quaternion error", 2.6, -1.6, 38, KEY)))

    def p_bal_9(self, t):
        self.top("key points")
        self.points(t, [("all axes are active", "all axes active"), ("adds a gravity torque", "gravity torque of the stand in the model"), ("Test the priority", "priority of the allocation, shortest path", GOOD)], -5.2, 1.0, 1.2, 44)

    # ============================================================ 7 - comparison
    def two(self, T_=.6, tm=.03, j=J, delay=0., gain=1.0):
        x, y = rate_loop(14 * J, lambda s: 100., T_)
        a, b = rate_loop(14 * J * gain, lambda s: 100., T_, tm=tm, j=j, delay=delay)
        return (x[::6], y[::6], SENSE), (a[::6], b[::6], KEY)

    def p_cmp_1(self, t):
        P = self.plot((0, .6), (0, 160), "s", "rate (deg/s)")
        s, m = self.two(tm=.042, delay=.005)
        t.at("the measurement and the", Create(self.curve(P, *s, 7)), Create(self.curve(P, *m, 7)), FadeIn(T("simulation", 4.2, 1.2, 40, SENSE)), FadeIn(T("“measured”", 4.2, .4, 40, KEY)), rt=1.4)
        t.at("the same gains", FadeIn(T("same command, gains", 4.0, -.8, 34)))

    def p_cmp_2(self, t):
        self.top("criterion")
        self.points(t, [("The rise time", "rise time"), ("the overshoot", "overshoot"), ("the settling time", "settling time")], -5.0, 1.1, 1.05, 46, 4.4)
        t.at("more than twenty percent", FadeIn(T("difference > 20 %:", 3.0, .7, 44, BAD)), FadeIn(T("explain it", 3.0, -.3, 48, KEY)))

    def p_cmp_3(self, t):
        s, m = self.two(gain=.62)
        P = self.plot((0, .6), (0, 160), "s", "rate (deg/s)", s, m)
        t.at("slower", FadeIn(T("“measured”: slower", 4.0, 1.2, 36, KEY)))
        t.at("Which parameters", FadeIn(T("which parameter?", 4.1, .1, 40)))

    def p_cmp_4(self, t):
        x = np.linspace(0, .2, 200)
        f = lambda tm, j, d: np.degrees(1e-3 / j * np.where(x > d, (x - d) - tm * (1 - np.exp(-np.maximum(x - d, 0) / tm)), 0.))
        P = self.plot((0, .2), (0, 340), "s", "rate, constant torque", (x, f(TM, J, 0.), GREY_B))
        t.at("A delay shifts", Create(self.curve(P, x, f(TM, J, .02), GOOD, 6)), FadeIn(T("delay: shift", 4.2, 1.3, 38, GOOD)), rt=.8)
        t.at("A larger inertia", Create(self.curve(P, x, f(TM, 1.5 * J, 0.), BAD, 6)), FadeIn(T("inertia: slope", 4.2, .5, 38, BAD)), rt=.8)
        t.at("A larger motor lag", Create(self.curve(P, x, f(2.4 * TM, J, 0.), POWER, 6)), FadeIn(T("motor lag: start", 4.2, -.3, 38, POWER)), rt=.8)

    def p_cmp_5(self, t):
        g, P = self.chart((-5.6, -1.9), 6.4, 4.0, (3.5, 4.2), (.5, 1.05), None, "thrust, relative")
        x = np.linspace(3.5, 4.2, 40)
        self.show([FadeIn(g), FadeIn(T("3.5 V", -5.5, -2.25, 32, GREY_B)), FadeIn(T("4.2 V", .7, -2.25, 32, GREY_B))], rt=.4)
        t.at("the square of the voltage", Create(self.curve(P, x, (x / 4.2) ** 2, SENSE, 8)), FadeIn(tex(r"T \propto U^2", size=60, color=SENSE).move_to([4.0, 1.3, 0])), rt=1.0)
        t.at("about thirty percent", FadeIn(Dot(P(3.5, (3.5 / 4.2) ** 2), radius=.16, color=BAD)), FadeIn(T("−30 %", 4.0, .1, 50, BAD)))
        t.at("the voltage is part", FadeIn(T("log the voltage", 4.0, -1.1, 42, GOOD)))

    def p_cmp_6(self, t):
        self.top("validation")
        self.flow(t, [("update the parameter", "update the model", KEY), ("repeat the comparison", "compare again", SENSE), ("use a manoeuvre", "new manoeuvre", POWER), ("the model is validated", "validated", GOOD)], .3, -6.2, 6.2, 1.6, .6, 38)

    def p_cmp_7(self, t):
        self.show([FadeIn(T("parameter without a physical reason", 0, 1.1, 46, BAD))], rt=.3)
        t.at("a compensation", FadeIn(T("compensates an unknown error", 0, -.1, 44)))
        t.at("with the next manoeuvre", FadeIn(T("fails with the next manoeuvre", 0, -1.1, 44, BAD)))

    def p_cmp_8(self, t):
        self.top("key points")
        self.points(t, [("Explain every difference", "explain differences above 20 %"), ("correct the model", "correct the model, not the gain"), ("an independent manoeuvre", "validate with an independent manoeuvre", GOOD)], -5.0, 1.0, 1.2, 46)

    # ============================================================ 8 - tethered hover
    def p_tet_1(self, t):
        self.show([FadeIn(self.floor(-2.4, -6.2, -.8)), FadeIn(self.tether((-3.5, .6)))], rt=.4)
        self.points(t, [("keeps it level", "attitude: controller", GOOD), ("the thrust manually", "thrust: manual", KEY), ("A thin string", "tether limits the range", GOOD)], .2, 1.0, 1.2, 44)

    def p_tet_2(self, t):
        self.show([FadeIn(self.floor(-1.9, -6.2, -.8)), FadeIn(self.whoop((-3.5, -.7), 1.0))], rt=.4)
        t.at("the airflow of the rotors", *[FadeIn(ok(CurvedArrow([-3.5 + s * 1.2, -.9, 0], [-3.5 + s * 2.5, -1.6, 0], angle=s * .9, color=SENSE, stroke_width=7, tip_length=.22))) for s in (-1, 1)])
        self.points(t, [("difficult to model", "difficult to model", BAD), ("for several rotors", "in particular with several rotors"), ("helpful or disturbing", "helpful or disturbing")], -.2, .9, 1.15, 42)

    def p_tet_3(self, t):
        self.top("take-off sequence of the Mars helicopter")
        self.flow(t, [("with a fixed thrust command", "fixed thrust, rates only", KEY), ("Do the same in principle", "clear of the ground", SENSE), ("half a metre", "hover at 0.5 m", GOOD)], .3, -6.0, 6.0, 1.6, .8, 40)

    def p_tet_4(self, t):
        self.show([FadeIn(self.floor(-2.4, -6.2, 6.2)), FadeIn(self.tether((-2.5, .3), sag=.2))], rt=.4)
        t.at("moves slowly sideways", FadeIn(ok(arrow2([-1.2, .3, 0], [.4, .3, 0], BAD, sw=11, tip=.3))))
        t.at("Is this an error", FadeIn(T("controller error?", 3.6, .3, 44, KEY)))

    def p_tet_5(self, t):
        self.top("tilt error of 1 deg")
        self.eqs(t, [("seventeen hundredths", r"a = g\,\sin 1^\circ = 0.17\ \mathrm{m/s^2}"), ("almost eighty centimetres", r"s = \tfrac{1}{2}\,a\,t^2 = 0.77\ \mathrm{m}\quad (t = 3\ \mathrm{s})", BAD)], 0, 1.0, 1.4, 58)
        t.at("The position loop follows", FadeIn(T("position loop: Module 10", 0, -1.9, 42, KEY)))

    def p_tet_6(self, t):
        self.top("procedure")
        self.points(t, [("about ten seconds", "flights of about 10 s"), ("evaluate the log", "evaluate the log after each flight"), ("the commanded with the", "attitude: commanded, measured"), ("the hover thrust", "hover thrust: measured, calculated", GOOD)], -5.0, 1.2, 1.05, 44)

    def p_tet_7(self, t):
        self.top("key points")
        self.points(t, [("without the stand", "attitude control without the stand"), ("Pass the ground effect", "pass the ground effect quickly"), ("expect a lateral drift", "expect a lateral drift", KEY)], -4.8, 1.0, 1.2, 46)

    # ============================================================ 9 - summary
    def p_recap_1(self, t):
        self.top("results of the stages")
        self.spec(t, [("The commissioning without", "without propellers", "supply, shutdown, polarity", GOOD), ("The hinge stand", "hinge stand", "inertia, motor lag", SENSE)], -5.2, -.4, 5.4, .9, 1.25, 46)

    def p_recap_2(self, t):
        self.top("order of the control tests")
        self.flow(t, [("The rate loop is tuned", "rate loop", SENSE), ("the attitude loop is closed", "attitude loop", KEY), ("the offset mass", "integral part", POWER), ("The ball joint adds", "ball joint", GOOD)], .3, -6.2, 6.2, 1.6, .6, 40)

    def p_recap_3(self, t):
        self.show([FadeIn(T("updated model", 0, 1.0, 54, KEY))], rt=.3)
        t.at("It predicts", FadeIn(T("predicts tests that have not been done", 0, -.4, 44, GOOD)))

    def p_recap_4(self, t):
        self.top("lab in Module 7")
        self.points(t, [("three to five sessions", "3 to 5 sessions of 2 to 3 h"), ("the parameters before", "parameters before and after"), ("the list of open issues", "list of open issues", GOOD)], -4.4, 1.0, 1.2, 46)

    def p_recap_5(self, t):
        self.top("next video: altitude control and landing")
        self.points(t, [("controls its altitude", "altitude control"), ("a landing trajectory", "landing trajectory, computed on board")], -5.0, .8, 1.3, 46)
