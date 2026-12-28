"""h01.L2 - Safety concept and failsafes: the pictures.

The words are in L2_safety_concept.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). The parts are drawings (adcs_academy/lecture_hardware.py), not photos of products.
Sources: L2_safety_concept.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

# the numbers that the voice says
WH = .58 * 3.8
SHORT = 3.8 / .020
TIP = np.pi * .045 * 40000 / 60
FALL, V, E_ = np.sqrt(2 * 1.2 / 9.81), np.sqrt(2 * 1.2 * 9.81), .05 * 9.81 * 1.2
T90 = np.sqrt(2 * np.radians(90) / 100)
assert round(WH, 1) == 2.2 and round(WH * 3.6) == 8 and SHORT == 190 and round(TIP) == 94 and 335 < TIP * 3.6 < 342
assert round(FALL, 1) == .5 and 4.8 < V < 5 and round(E_, 1) == .6 and .17 < T90 < .2
assert np.isclose(.5 * .5 * .1 ** 2, .0025) and np.isclose(.5 * .5 * 1, .25)


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {}

    def layers(self, n, y=.2, names=("passive", "operator", "firmware"), x=(-2.6, 0, 2.6), h=3.0, hole=None):
        """Barriers between a hazard and a person, seen from the side."""
        g = VGroup()
        for k in range(n):
            g.add(Rectangle(width=.42, height=h, color=(GOOD, KEY, SENSE)[k % 3], fill_color=(GOOD, KEY, SENSE)[k % 3], fill_opacity=.35, stroke_width=5).move_to([x[k], y, 0]))
            g.add(txt(names[k], 34, (GOOD, KEY, SENSE)[k % 3]).move_to([x[k], y - h / 2 - .4, 0]))
        return ok(g)

    # ============================================================ 0 - scope and method
    def p_open_1(self, t):
        self.show([FadeIn(self.title_("safety concept", 2.0, 48, WHITE))], rt=.3)
        self.flow(t, [("First the hazards", "hazards", BAD), ("then the barriers", "barriers", KEY), ("the proof", "verification", GOOD)], 0, -5.2, 5.2, 1.4, 1.1, 42)

    def p_open_2(self, t):
        self.show([FadeIn(self.whoop((-3.9, .2), 1.2))], rt=.3)
        t.at("run inside ducts", FadeIn(T("50 g, ducted", 2.6, 1.7, 44)))
        self.points(t, [("A lithium battery", "lithium battery: fire", BAD), ("propellers driven by", "propellers: new software", BAD)], -.4, .3, 1.2, 42)

    def p_open_3(self, t):
        self.top("the same reasoning in space projects")
        self.points(t, [("the thruster valves", "thruster valves"), ("the deployment of its antennas", "deployment of antennas"), ("a hot fire test", "hot fire test")], -4.4, 1.0, 1.1, 46)

    def p_open_4(self, t):
        self.top("contents")
        self.points(t, [("Hazards and their severity", "hazards and severity", BAD), ("independent barriers", "independent barriers"), ("the battery", "battery"), ("the propellers", "propellers")], -6.0, 1.2, .95, 38, 5.3)
        self.points(t, [("the kill switch", "kill switch"), ("automatic failure responses", "failure responses"), ("the test area", "test area"), ("the legal framework", "law, test procedure", GOOD)], .5, 1.2, .95, 38)

    def p_open_5(self, t):
        self.top("objectives")
        self.points(t, [("list the hazards", "list hazards and rate their severity"), ("what makes two barriers", "judge the independence of barriers"), ("define a failsafe", "define trigger, response and test"), ("write a procedure", "write the procedure of a session", GOOD)], -5.0, 1.2, 1.05, 42)

    # ============================================================ 1 - hazards and severity
    def p_haz_1(self, t):
        self.top("severity of the consequence")
        self.spec(t, [("A critical consequence", "critical", "temporarily disabling injury", KEY), ("major damage to property", "", "major damage to property", KEY), ("the loss of life", "catastrophic", "loss of life", BAD), ("a permanently disabling injury", "", "permanently disabling injury", BAD)], -5.6, -1.6, 5.6, 1.2, 1.0, 42)

    def p_haz_2(self, t):
        self.top("case report, 2021")
        self.points(t, [("an experienced racing pilot", "experienced pilot, own drone"), ("during the landing", "loss of control during the landing"), ("injured his face", "injuries of the face and one eye", BAD), ("remained impaired", "vision remained impaired", BAD)], -4.8, 1.2, 1.05, 42)

    def p_haz_3(self, t):
        self.top("drone injuries in US emergency rooms")
        b = Rectangle(width=9, height=.9, color=GREY_B, stroke_width=4).move_to([0, .6, 0])
        t.at("seventy two percent", FadeIn(b), FadeIn(ok(Rectangle(width=9 * .72, height=.9, stroke_width=0, fill_color=BAD, fill_opacity=.8).move_to([-4.5 + 4.5 * .72, .6, 0]))), FadeIn(T("lacerations: 72 %", 0, -.4, 42, BAD)))
        t.at("the fingers", FadeIn(T("most often affected: the fingers", 0, -1.5, 42, KEY)))

    def p_haz_4(self, t):
        self.show([FadeIn(T("fingers are not in the flight path", 0, .8, 44))], rt=.3)
        t.at("In which phase", FadeIn(T("in which phase does it occur?", 0, -.4, 46, KEY)))

    def p_haz_5(self, t):
        self.show([FadeIn(self.whoop((-4.0, .1), 1.0)), FadeIn(self.desk(-.6, -6.0, -2.0))], rt=.3)
        self.points(t, [("connects the battery", "connecting the battery"), ("corrects a cable", "correcting a cable"), ("picks up the vehicle", "picking up the vehicle"), ("a motor starts", "a motor starts", BAD)], -.9, 1.7, .95, 42)
        t.at("the bench is as relevant", FadeIn(T("the bench counts as much as the flight", 0, -2.4, 40, KEY)))

    def p_haz_6(self, t):
        self.top("hazard list")
        self.spec(t, [("A cut by a propeller", "cut", "propeller, handling", BAD), ("an ejected blade", "impact, blade", "flight, eye injury", BAD), ("A battery fire", "battery fire", "charging, storage, after a crash", BAD), ("an electrical short circuit", "short circuit", "burns", BAD)], -5.8, -2.2, 6.0, 1.2, 1.0, 40)

    def p_haz_7(self, t):
        self.show([FadeIn(T("worst credible consequence", 0, 1.8, 46, KEY))], rt=.3)
        self.points(t, [("a permanent eye injury", "permanent eye injury", BAD), ("a battery fire", "battery fire", BAD)], -3.4, .5, 1.1, 46)
        t.at("on the bench", FadeIn(T("on the bench and in flight", 0, -2.0, 42)))

    # ============================================================ 2 - independent barriers
    def p_ind_1(self, t):
        self.top("failure tolerance")
        self.spec(t, [("No single failure", "1 failure or error", "no critical, no catastrophic", KEY), ("no combination of two", "2 independent failures", "no catastrophic consequence", BAD)], -6.0, -.6, 6.2, .9, 1.3, 40)

    def p_ind_2(self, t):
        self.top("inhibits against an inadvertent start")
        t.at("Two independent inhibits", FadeIn(T("critical: 2 inhibits", -3.4, -1.9, 40, KEY)), FadeIn(self.gates(-3.4, 2, KEY)))
        t.at("three if it's catastrophic", FadeIn(T("catastrophic: 3 inhibits", 3.3, -1.9, 40, BAD)), FadeIn(self.gates(3.3, 3, BAD)))

    def gates(self, x, n, color, y=.2, w=4.6):
        """Open switches in series between a source and a load."""
        g = VGroup(Line([x - w / 2, y, 0], [x + w / 2, y, 0], color=GREY_B, stroke_width=6))
        for k in range(n):
            u = x - w / 2 + w * (k + 1) / (n + 1)
            g.add(Rectangle(width=.62, height=.2, stroke_width=0, fill_color="#0b1a2e", fill_opacity=1).move_to([u, y, 0]), Line([u - .3, y, 0], [u + .22, y + .5, 0], color=color, stroke_width=8), Dot([u - .3, y, 0], radius=.08, color=color), Dot([u + .3, y, 0], radius=.08, color=color))
        return ok(g)

    def p_ind_3(self, t):
        self.top("CubeSat Design Specification")
        self.spec(t, [("an inadvertent radio transmission", "radio transmission", "3 independent inhibits", KEY), ("an inadvertent deployment", "deployment", "3 independent inhibits", KEY), ("A timer", "a timer", "not an independent inhibit", BAD)], -5.9, -.7, 6.0, 1.1, 1.1, 42)

    def p_ind_4(self, t):
        self.show([FadeIn(T("why does a timer not count?", 0, .9, 46))], rt=.3)
        t.at("do two inhibits collapse", FadeIn(T("when do two inhibits become one?", 0, -.4, 46, KEY)))

    def p_ind_5(self, t):
        self.top("common cause")
        t.at("A timer and a mode check", FadeIn(self.block("timer", (-3.4, .9), KEY, 3.0, 1.0, 40)), FadeIn(self.block("mode check", (3.4, .9), KEY, 3.0, 1.0, 40)))
        t.at("the same clock", FadeIn(self.block("clock, supply, memory", (0, -1.0), BAD, 5.4, 1.0, 40)), FadeIn(ok(Line([-1.6, -.48, 0], [-3.4, .38, 0], color=BAD, stroke_width=7))), FadeIn(ok(Line([1.6, -.48, 0], [3.4, .38, 0], color=BAD, stroke_width=7))))
        t.at("a single failure", FadeIn(T("analysed as a single failure", 0, -2.3, 42, BAD)))

    def p_ind_6(self, t):
        self.show([FadeIn(RoundedRectangle(width=10.6, height=2.7, corner_radius=.1, color=GREY_B, stroke_width=5).move_to([0, .4, 0])), FadeIn(T("firmware", -4.0, 1.4, 34, GREY_A))], rt=.3)
        t.at("limits the throttle", FadeIn(self.block("throttle limit", (-2.6, .1), KEY, 4.0, 1.1, 40)))
        t.at("an emergency stop", FadeIn(self.block("emergency stop", (2.6, .1), KEY, 4.0, 1.1, 40)))
        t.at("If the scheduler hangs", FadeIn(T("scheduler hangs: both are lost", 0, -1.7, 42, BAD)))
        t.at("they're one barrier", FadeIn(T("= 1 barrier", 0, -2.5, 42, KEY)))

    def p_ind_7(self, t):
        self.show([FadeIn(self.title_("three layers with different causes of failure", 2.4))], rt=.3)
        a = self.layers(3, -.1)
        t.at("The first layer is passive", FadeIn(ok(VGroup(a[0], a[1]))), FadeIn(T("hazard", -5.0, -.1, 38, BAD)), FadeIn(T("person", 5.0, -.1, 38)))
        t.at("The second is the operator", FadeIn(ok(VGroup(a[2], a[3]))))
        t.at("The third is failure detection", FadeIn(ok(VGroup(a[4], a[5]))))

    def p_ind_8(self, t):
        self.top("properties of the layers")
        self.spec(t, [("without power", "passive", "no power, software or attention", GOOD), ("needs attention and time", "operator", "attention and time", KEY), ("it's also the item under test", "firmware", "fast, but under test", SENSE)], -5.7, -2.4, 6.0, 1.1, 1.1, 42)

    def p_ind_9(self, t):
        self.top("key points")
        self.points(t, [("Count causes", "count causes, not barriers"), ("one barrier", "same firmware: one barrier", BAD), ("Start with passive measures", "passive, then operator, then firmware", GOOD)], -4.9, 1.4, 1.3, 46)

    # ============================================================ 3 - battery
    def p_bat_1(self, t):
        self.show([FadeIn(self.cell((-4.5, .4), 1.0))], rt=.3)
        self.eqs(t, [("five hundred and eighty", r"0.58\ \mathrm{Ah} \times 3.8\ \mathrm{V}"), ("two point two watt hours", r"= 2.2\ \mathrm{Wh}", KEY), ("eight kilojoules", r"\approx 8\ \mathrm{kJ}", KEY)], 2.4, 1.6, 1.1, 58)
        t.at("the rate", FadeIn(T("the problem: the rate of the release", 0, -2.2, 42, BAD)))

    def p_bat_2(self, t):
        self.top("external short circuit")
        t.at("twenty milliohms", FadeIn(T("assumed: 20 mΩ", 0, -.3, 34, GREY_A)))
        self.eqs(t, [("one hundred and ninety", r"I = \frac{3.8\ \mathrm{V}}{20\ \mathrm{m\Omega}} \approx 190\ \mathrm{A}", BAD)], 0, .9)
        t.at("the first measurement", FadeIn(self.tag("first measurement: no short between the pads", (0, -1.8), GOOD, 40)))

    def p_bat_3(self, t):
        self.show([FadeIn(self.title_("thermal runaway"))], rt=.3)
        g, P = self.chart((-6.0, -2.3), 5.6, 3.9, (0, 1), (0, 1), "time", "temperature")
        x = np.linspace(0, 1, 70)
        y = .12 + .28 * x + .55 * np.maximum(0, x - .6) ** 2 / .16
        t.at("Above a certain temperature", FadeIn(g), Create(self.curve(P, x, y, BAD)), FadeIn(ok(DashedLine(P(0, .3), P(1, .3), color=GREY_B, stroke_width=4))), rt=1.2)
        self.points(t, [("exothermic reactions", "exothermic reactions", BAD), ("accelerates the reactions", "heat accelerates them", BAD), ("smoke or fire", "venting, smoke, fire", BAD), ("disconnecting the load", "disconnecting does not help")], .5, 1.1, .95, 36)

    def p_bat_4(self, t):
        self.top("initiators")
        self.spec(t, [("Overcharge", "overcharge", "wrong charger setting", BAD), ("an external or internal short", "short circuit", "external or internal", BAD), ("Mechanical damage has", "mechanical damage", "crash, pinch, puncture", BAD), ("hours or even days", "latency", "hours to days", KEY)], -5.8, -1.0, 5.8, 1.2, 1.0, 42)

    def p_bat_5(self, t):
        self.show([FadeIn(T("damage now, fire hours later", 0, .8, 46, BAD))], rt=.3)
        t.at("operational rule", FadeIn(T("which rule follows?", 0, -.4, 48, KEY)))

    def p_bat_6(self, t):
        self.top("key points")
        t.at("Quarantine", FadeIn(T("after an impact: quarantine", 0, 2.1, 46, KEY)))
        t.at("A swollen cell", FadeIn(self.cell((-4.6, -.3), .9, None, POWER, True)), FadeIn(T("swollen = failed", -4.4, -1.6, 36, BAD)))
        self.points(t, [("isn't charged again", "do not charge", BAD), ("isn't punctured", "do not puncture", BAD), ("isn't used for bench tests", "do not use on the bench", BAD)], -1.0, .6, 1.05, 42)

    def p_bat_7(self, t):
        self.top("charging")
        self.points(t, [("a safety bag", "safety bag", GOOD), ("a surface that can't burn", "surface that cannot burn", GOOD), ("keep combustible material", "no combustible material nearby", GOOD), ("stay present", "stay present", GOOD)], -4.2, 1.2, 1.05, 44)

    def p_bat_8(self, t):
        self.top("end of charge voltage")
        self.spec(t, [("four point three five", "high voltage LiPo", "4.35 V", KEY), ("four point two", "standard LiPo", "4.20 V"), ("one hundred and fifty", "wrong setting", "150 mV overcharge", BAD)], -5.0, .4, 5.2, 1.1, 1.1, 44)
        t.at("before each charge", FadeIn(T("check the setting before each charge", 0, -2.3, 40, GOOD)))

    def p_bat_9(self, t):
        self.show([FadeIn(self.cell((-4.5, .3), 1.0, .5, GOOD))], rt=.3)
        self.points(t, [("three point eight", "storage: about 3.8 V", GOOD), ("reduces both ageing", "less ageing, less energy", GOOD), ("Protect the contacts", "protect the contacts", KEY)], -1.0, 1.3, 1.1, 44)

    def p_bat_10(self, t):
        self.top("disposal")
        self.points(t, [("a collection point", "collection point for batteries"), ("a damaged cell", "declare damaged cells", BAD), ("hazardous waste", "handled as hazardous waste", BAD)], -4.2, 1.0, 1.1, 44)

    def p_bat_11(self, t):
        self.top("key points")
        t.at("The initiators", FadeIn(T("overcharge, short circuit, damage", 0, 2.1, 42, BAD)))
        self.points(t, [("the correct charger setting", "correct charger setting", GOOD), ("supervised charging", "supervised, on a fireproof surface", GOOD), ("a partial charge", "storage at a partial charge", GOOD), ("quarantine after an impact", "quarantine after an impact", GOOD)], -4.6, 1.0, 1.0, 42)

    # ============================================================ 4 - propellers
    def p_prop_1(self, t):
        self.show([FadeIn(self.motor((-4.4, -.2), 1.2, prop=True))], rt=.3)
        self.spec(t, [("forty five millimetres", "diameter", "45 mm"), ("forty thousand", "speed (assumed)", "40 000 rpm"), ("ninety four metres", "blade tip", "94 m/s", BAD), ("three hundred and forty", "", "340 km/h", BAD)], -1.7, 2.1, 5.9, 1.6, 1.0, 40)
        t.at("as a projectile", FadeIn(T("a broken piece becomes a projectile", 0, -2.4, 40, BAD)))

    def p_prop_2(self, t):
        self.show([FadeIn(self.whoop((-3.9, .3), 1.15, props=False)), FadeIn(self.desk(-.5, -6.2, -1.6))], rt=.3)
        t.at("elimination", FadeIn(T("elimination", 2.7, 1.5, 50, GOOD)))
        t.at("the propellers are removed", FadeIn(T("1. remove the propellers", 2.6, .3, 38)))
        t.at("before a battery", FadeIn(T("2. connect the battery", 2.4, -.5, 38)))

    def p_prop_3(self, t):
        self.top("order of the measures")
        self.flow(t, [("Elimination has the first", "eliminate", GOOD), ("is minimised", "minimise", KEY), ("is controlled", "control", POWER)], .5, -5.2, 5.2, 1.3, 1.1, 42)
        t.at("invert this order", FadeIn(T("not: software limit first", 0, -1.5, 42, BAD)))

    def p_prop_4(self, t):
        self.show([FadeIn(self.whoop((0, 1.2), 1.0, props=False))], rt=.3)
        t.at("the fault analysis", FadeIn(T("effect on the fault analysis of the firmware?", 0, -.8, 42, KEY)))

    def p_prop_5(self, t):
        self.top("bench without propellers")
        self.points(t, [("An uninitialised variable", "uninitialised variable", BAD), ("a wrong timer channel", "wrong timer channel", BAD), ("a stack overflow", "stack overflow", BAD)], -6.0, 1.1, 1.0, 38, 5.0)
        t.at("full throttle", FadeIn(self.block("full throttle", (3.2, .8), POWER, 3.8, 1.0, 40)))
        t.at("the consequence is noise", FadeIn(self.block("noise", (3.2, -1.0), GOOD, 3.8, 1.0, 40)), FadeIn(ok(arrow2([3.2, .25, 0], [3.2, -.45, 0], WHITE, sw=7, tip=.2))))
        t.at("have to prove", FadeIn(T("no proof of correct firmware needed", 0, -2.4, 40, KEY)))

    def p_prop_6(self, t):
        self.top("test coverage without propellers")
        self.spec(t, [("the motor number", "motor number", "verified", GOOD), ("the direction of rotation", "direction of rotation", "verified", GOOD), ("the right propeller", "propeller on its motor", "not verified", BAD), ("closed by an inspection", "", "inspection when mounted", KEY)], -5.6, .6, 5.8, 1.2, 1.0, 42)

    def p_prop_7(self, t):
        self.show([FadeIn(self.title_("propellers only on a constrained vehicle"))], rt=.3)
        t.at("on the hinge stand", FadeIn(self.hinge((-4.2, -.1), 0, .7)), FadeIn(T("hinge", -4.2, -2.2, 34)))
        t.at("on the ball joint", FadeIn(self.ballstand((0, -.3), 0, .7)), FadeIn(T("ball joint", 0, -2.2, 34)))
        t.at("on the tether", FadeIn(self.floor(-1.65, 2.6, 5.9)), FadeIn(self.tether((4.2, .3), -1.65, 0, .7)), FadeIn(T("tether", 4.2, -2.2, 34)))
        t.at("thirty percent", FadeIn(T("throttle limit: 30 %", 0, 1.55, 36, KEY)))

    def p_prop_8(self, t):
        self.top("eye protection")
        self.points(t, [("everybody in the room", "everybody in the room", GOOD), ("the highest severity", "addresses the highest severity", KEY), ("helmets or safety goggles", "case report: helmet or goggles")], -4.4, 1.0, 1.15, 44)

    def p_prop_9(self, t):
        self.top("key points")
        self.spec(t, [("On the bench", "bench", "propellers removed", GOOD), ("the vehicle is constrained", "powered test", "vehicle constrained", KEY), ("the throttle is limited", "", "throttle limited", KEY), ("eye protection", "", "eye protection", KEY)], -5.2, -.8, 5.2, 1.5, 1.05, 44)

    # ============================================================ 5 - kill switch
    def p_kill_1(self, t):
        self.show([FadeIn(self.remote((-4.0, -.1), 1.1, kill=True))], rt=.3)
        t.at("stops all motor outputs", FadeIn(T("stops all motor outputs", 2.4, 1.3, 42, KEY)))
        t.at("it will start to fall", FadeIn(self.whoop((2.4, -.2), .9)), FadeIn(arrow2([2.4, -.9, 0], [2.4, -2.2, 0], BAD, sw=12, tip=.32)))

    def p_kill_2(self, t):
        self.top("fall from 1.2 m, no drag")
        self.eqs(t, [("half a second", r"t = \sqrt{2h/g} = 0.49\ \mathrm{s}"), ("five metres per second", r"v = \sqrt{2gh} = 4.9\ \mathrm{m/s}", KEY), ("zero point six joules", r"E = mgh = 0.59\ \mathrm{J}", KEY)], 0, 1.3, 1.25, 56)

    def p_kill_3(self, t):
        self.top("asymmetric decision")
        self.spec(t, [("An unnecessary activation", "unnecessary activation", "one propeller", GOOD), ("comes too late", "late activation", "possibly an eye", BAD)], -5.4, .8, 5.4, 1.0, 1.2, 44)
        t.at("When in doubt", FadeIn(self.tag("when in doubt: activate", (0, -1.8), KEY, 46)))

    def p_kill_4(self, t):
        self.top("test at the start of every session")
        self.flow(t, [("the propellers removed", "propellers off", GOOD), ("the motors are armed", "arm", KEY), ("the switch is activated", "kill switch", BAD), ("must stop at once", "all four stop", GOOD)], .4, h=1.4, size=36)
        t.at("the session ends", FadeIn(T("one motor continues: end of the session", 0, -1.6, 42, BAD)))

    def p_kill_5(self, t):
        self.show([FadeIn(T("passed yesterday, hardware not touched", 0, .8, 44))], rt=.3)
        t.at("Is a new test", FadeIn(T("new test justified?", 0, -.4, 48, KEY)))

    def p_kill_6(self, t):
        self.top("what may have changed")
        self.points(t, [("may have been rebuilt", "firmware rebuilt", BAD), ("the transmitter may be low", "transmitter battery low", BAD), ("lost its binding", "receiver not bound", BAD)], -5.6, 1.2, 1.0, 42, 6.0)
        t.at("the complete path", FadeIn(self.tag("covers the path from switch to motor", (0, -2.0), GOOD, 40)))

    def p_kill_7(self, t):
        self.show([FadeIn(self.remote((-4.0, -.1), 1.1))], rt=.3)
        self.points(t, [("no other task", "holds the transmitter only"), ("the safety pilot", "safety pilot", BAD), ("analyse the data", "does not analyse data")], -.9, 1.2, 1.15, 42)

    def p_kill_8(self, t):
        self.top("limit of the operator")
        t.at("a good part of a second", FadeIn(T("perceive, decide, act: slower", 0, -1.3, 42, KEY)))
        self.eqs(t, [("one hundred radians", r"\alpha = 100\ \mathrm{rad/s^2}"), ("ninety degrees", r"t = \sqrt{2\,\tfrac{\pi}{2}/\alpha} = 0.18\ \mathrm{s}\quad\text{for } 90^\circ", BAD)], 0, 1.2, 1.3, 56)
        t.at("can't be the protection", FadeIn(T("needs an automatic response", 0, -2.2, 42, GOOD)))

    def p_kill_9(self, t):
        self.top("key points")
        self.points(t, [("removes the energy", "removes the energy, the vehicle falls", BAD), ("at the start of every session", "tested in every session", GOOD), ("assigned to one person", "assigned to one person", GOOD), ("it's too slow", "too slow for the attitude loop", KEY)], -4.8, 1.5, 1.1, 44)

    # ============================================================ 6 - failure detection and response
    def p_fdir_1(self, t):
        self.top("key points")
        t.at("automatic response", FadeIn(T("failsafe (drone)", -3.3, 2.0, 40, KEY)))
        t.at("failure detection, isolation", FadeIn(T("FDIR (spacecraft)", 3.3, 2.0, 40, SENSE)))
        self.flow(t, [("a trigger that can", "trigger", BAD), ("a defined response", "response", GOOD)], 0, -4.4, 4.4, 1.5, 1.8, 48)

    def p_fdir_2(self, t):
        self.show([FadeIn(self.hinge((-4.4, .2), 14, .9))], rt=.3)
        self.points(t, [("Loss of the radio link", "loss of the radio link", BAD), ("a fault of the estimator", "estimator fault", BAD), ("a tilt beyond a limit", "tilt beyond a limit", BAD)], -1.2, 1.7, 1.0, 42)
        t.at("The motors are switched off", FadeIn(self.tag("response: motors off", (2.0, -1.8), KEY, 42)))

    def p_fdir_3(self, t):
        self.show([FadeIn(self.whoop((0, 1.0), 1.1)), FadeIn(self.floor(-1.2, -4.5, 4.5))], rt=.3)
        t.at("the radio link is lost", FadeIn(T("radio link lost at 1 m", 3.9, 1.9, 34, BAD)))
        t.at("Is switching off", FadeIn(T("is off still the safe state?", 0, -2.1, 46, KEY)))

    def p_fdir_4(self, t):
        self.top("two classes in flight")
        self.spec(t, [("If control is lost", "control lost", "motors off", BAD), ("if the pilot demands it", "pilot demand", "motors off", BAD), ("For all other faults", "all other faults", "attitude hold, descent", GOOD)], -5.2, -.6, 5.4, 1.1, 1.1, 44)

    def p_fdir_5(self, t):
        self.top("satellites")
        self.spec(t, [("a safe mode", "in orbit", "safe mode: Sun, receiver on", GOOD), ("During a landing burn", "landing burn", "no safe mode: continue", BAD)], -5.4, -1.8, 5.8, .9, 1.3, 44)

    def p_fdir_6(self, t):
        self.top("triggers of the controlled descent")
        self.spec(t, [("one hundred milliseconds", "no new range", "100 ms", KEY), ("one point five metres", "height above", "1.5 m", KEY), ("loss of the radio link", "radio link", "lost", KEY)], -4.8, .4, 4.8, 1.2, 1.05, 44)
        t.at("A short time reacts", FadeIn(T("short: reacts to one lost sample", 0, -1.9, 38, GREY_A)))
        t.at("a long time lets", FadeIn(T("long: the error grows", 0, -2.6, 38, GREY_A)))

    def p_fdir_7(self, t):
        self.top("position error without a measurement")
        t.at("an acceleration error", FadeIn(tex(r"\delta h = \tfrac12\, \delta a\, t^2, \qquad \delta a = 0.5\ \mathrm{m/s^2}", size=54).move_to([0, 1.2, 0])))
        self.spec(t, [("two and a half millimetres", "after 0.1 s", "2.5 mm", GOOD), ("twenty five centimetres", "after 1 s", "25 cm", BAD)], -3.6, .8, 3.6, -.2, 1.1, 46)

    def p_fdir_8(self, t):
        self.show([FadeIn(self.whoop((-4.2, .9), .9)), FadeIn(self.floor(-1.8, -6.2, -2.2)), FadeIn(arrow2([-4.2, .1, 0], [-4.2, -1.4, 0], BAD, sw=12, tip=.3))], rt=.3)
        t.at("If the descent is too fast", FadeIn(T("descent too fast", 2.0, 1.7, 44)))
        t.at("the thrust must increase", FadeIn(T("more thrust", 2.0, .7, 50, GOOD)))
        t.at("reduce power on any", FadeIn(T("general rule: reduce power", 2.0, -.5, 38, BAD)))
        t.at("from the dynamics", FadeIn(T("derive it from the dynamics", 2.0, -1.9, 38, KEY)))

    def p_fdir_9(self, t):
        self.top("fault injection on the bench, no propellers")
        self.spec(t, [("Cover the range sensor", "range sensor", "cover it"), ("Switch off the transmitter", "radio link", "switch the transmitter off"), ("Tilt the vehicle", "attitude", "tilt beyond the limit")], -5.4, -1.4, 5.6, 1.2, 1.0, 42)
        t.at("record the motor commands", FadeIn(T("record and compare with the expected response", 0, -2.2, 40, GOOD)))

    def p_fdir_10(self, t):
        self.top("key points")
        self.points(t, [("a trigger, a threshold", "trigger, threshold, time, response"), ("depends on the mode", "safe state depends on the mode"), ("Loss of control", "control lost: motors off", BAD), ("a controlled descent", "other faults: controlled descent", GOOD)], -5.0, 1.6, 1.1, 44)

    # ============================================================ 7 - test area
    def p_area_1(self, t):
        self.show([FadeIn(ok(Square(3.9, color=GOOD, stroke_width=7).move_to([-3.6, -.1, 0]))), FadeIn(self.whoop_top((-3.6, -.1), .35))], rt=.3)
        t.at("three by three metres", FadeIn(T("3 m × 3 m", 2.6, 1.7, 48, GOOD)))
        t.at("a soft surface", FadeIn(T("indoors, soft surface", 2.6, .6, 40)))
        t.at("the radius of the tether", FadeIn(ok(DashedVMobject(Circle(1.3, color=BAD, stroke_width=6).move_to([-3.6, -.1, 0]), num_dashes=36))), FadeIn(T("nobody within the tether radius", 2.6, -.6, 36, BAD)))

    def dome(self, x=-3.6, y=-1.7, r=2.7):
        a = Arc(r, 0, np.pi, color=BAD, stroke_width=6).shift([x, y, 0])
        return VGroup(self.floor(y, x - 3.0, x + 3.0), ok(DashedVMobject(a, num_dashes=40)), self.tether((x, y + 2.0), y, 0, .65))

    def p_area_2(self, t):
        self.show([FadeIn(self.dome())], rt=.3)
        t.at("a hemisphere", FadeIn(T("hemisphere of motion", 3.0, 1.6, 42, BAD)))
        self.points(t, [("independent of power", "independent of power", GOOD), ("firmware and operator", "of firmware and operator", GOOD)], .7, .3, 1.0, 38)

    def p_area_3(self, t):
        self.show([FadeIn(self.dome(0, -1.2))], rt=.3)
        t.at("the length", FadeIn(T("length of the tether?", 0, -2.3, 46, KEY)))

    def p_area_4(self, t):
        self.show([FadeIn(self.dome())], rt=.3)
        self.points(t, [("The distance to persons", "distance to persons and walls"), ("the size of the vehicle", "minus vehicle and margin"), ("a keep out radius", "1 m tether: keep out 1.5 m", BAD), ("drives the vehicle upwards", "stuck throttle: upwards", BAD)], -.1, 1.6, 1.0, 38)

    def p_area_5(self, t):
        self.top("range sensor: specified range indoors")
        g, P = self.chart((-4.6, -2.2), 9.4, 3.6, (0, 9.4), (0, 2.2))
        t.at("For a white target", FadeIn(g), FadeIn(ok(self.bar(-2.5, -2.2, 3.6 * 2 / 2.2, SENSE, None, "2.0 m", 1.6, 38))), FadeIn(T("white", -2.5, -2.65, 34)))
        t.at("a minimum of", FadeIn(ok(DashedLine([-3.3, -2.2 + 3.6 * 1.2 / 2.2, 0], [-1.7, -2.2 + 3.6 * 1.2 / 2.2, 0], color=WHITE, stroke_width=6))), FadeIn(T("min. 1.2 m", -.45, -2.2 + 3.6 * 1.2 / 2.2, 32)))
        t.at("eighty centimetres", FadeIn(ok(self.bar(2.8, -2.2, 3.6 * .8 / 2.2, BAD, None, "0.8 m", 1.6, 38))), FadeIn(T("grey, 17 %", 2.8, -2.65, 34)))

    def p_area_6(self, t):
        self.top("requirement on the floor")
        self.spec(t, [("The planned hover height", "hover height", "0.8 m", KEY), ("On a dark surface", "typical range, grey floor", "0.8 m", BAD), ("a requirement with a number", "requirement", "light surface", GOOD)], -5.4, .9, 5.2, 1.1, 1.1, 44)

    def p_area_7(self, t):
        self.top("one floor for two sensors")
        rng = np.random.default_rng(3)
        f = VGroup(Rectangle(width=4.6, height=2.6, color=GREY_B, fill_color="#d8dde4", fill_opacity=1, stroke_width=4), *[Square(.28, stroke_width=0, fill_color="#4a5362", fill_opacity=1).move_to([x, y, 0]) for x, y in rng.uniform((-2, -1), (2, 1), (16, 2))]).move_to([-3.4, -.2, 0])
        t.at("A light surface", FadeIn(ok(f)))
        t.at("satisfies both sensors", FadeIn(T("light: range sensor", 2.9, .5, 40, SENSE)), FadeIn(T("textured: flow sensor", 2.9, -.5, 40, GOOD)))

    def p_area_8(self, t):
        self.show([FadeIn(T("one change per flight", 0, 1.2, 54, KEY))], rt=.3)
        t.at("If two parameters", FadeIn(T("two changes: no attribution", 0, -.2, 44, BAD)))
        t.at("no usable result", FadeIn(T("no usable result", 0, -1.2, 44, BAD)))

    def p_area_9(self, t):
        self.top("key points")
        self.points(t, [("A clear area", "clear area, 3 m × 3 m", GOOD), ("a tether that is shorter", "tether shorter than every distance", GOOD), ("a light and textured floor", "light and textured floor", GOOD), ("one change per flight", "one change per flight", GOOD)], -4.8, 1.5, 1.1, 44)

    # ============================================================ 8 - legal framework
    def p_law_1(self, t):
        self.top("legal framework: Germany, December 2026")
        self.points(t, [("indoors and on a tether", "project: indoors and tethered", GOOD), ("when you leave", "relevant outside this configuration"), ("It isn't legal advice", "not legal advice", BAD)], -5.0, 1.0, 1.15, 44)

    def p_law_2(self, t):
        self.top("registration of the operator")
        self.spec(t, [("two hundred and fifty grams", "take-off mass", "from 250 g", KEY), ("can record personal data", "sensor for personal data", "at any mass", KEY), ("This vehicle has", "this vehicle", "50 g", GOOD)], -5.4, .8, 5.2, 1.1, 1.1, 44)

    def p_law_3(self, t):
        self.show([FadeIn(self.whoop((0, 1.0), 1.1, eye=True)), FadeIn(self.floor(-1.3, -4.5, 4.5))], rt=.3)
        t.at("personal data", FadeIn(T("does the flow camera record personal data?", 0, -2.2, 42, KEY)))

    def p_law_4(self, t):
        self.top("optical flow sensor")
        self.flow(t, [("a small patch of the ground", "patch of the ground", SENSE), ("outputs a displacement", "displacement, no image", GOOD)], .6, -4.8, 4.8, 1.4, 1.6, 40)
        t.at("clarify it with the authority", FadeIn(T("not treated on the page: ask the authority", 0, -1.6, 40, KEY)))

    def p_law_5(self, t):
        self.top("liability insurance, § 43 LuftVG")
        self.points(t, [("Liability insurance is mandatory", "mandatory for the keeper", BAD), ("no lower limit", "no lower limit for the mass", BAD), ("Some private liability policies", "check your private policy")], -4.4, 1.0, 1.15, 46)

    def p_law_6(self, t):
        self.top("privately built drone: subcategory A1")
        self.spec(t, [("below two hundred and fifty", "mass", "< 250 g", KEY), ("nineteen metres per second", "maximum speed", "< 19 m/s", KEY), ("As the manufacturer", "evidence", "you are the manufacturer")], -5.0, -.2, 5.4, 1.1, 1.1, 44)

    def p_law_7(self, t):
        self.top("indoor flights")
        self.spec(t, [("The Estonian authority", "Estonia", "outside the EU drone rules", GOOD), ("For Germany", "Germany", "open, not verified", BAD)], -4.8, -1.4, 5.4, .9, 1.3, 46)

    def p_law_8(self, t):
        self.top("key points")
        self.points(t, [("Liability insurance", "insurance: no lower mass limit", BAD), ("Registration starts", "registration: 250 g or personal data"), ("read the official pages", "read the official pages again", GOOD)], -5.0, 1.3, 1.3, 46)

    # ============================================================ 9 - procedure
    def p_proc_1(self, t):
        self.top("procedure")
        self.points(t, [("steps, expected results", "steps"), ("expected results", "expected results"), ("stop criteria", "stop criteria", BAD)], -3.0, 1.0, 1.15, 48)

    def p_proc_2(self, t):
        self.top("1  inspection")
        self.points(t, [("The area is clear", "area clear, tether fixed", GOOD), ("The battery is flat", "battery flat, no marks", GOOD), ("The eye protection", "eye protection worn", GOOD), ("The firmware version", "firmware version recorded", GOOD)], -4.2, 1.2, 1.05, 44)

    def p_proc_3(self, t):
        self.top("2  function test without propellers")
        self.flow(t, [("Arm, observe", "arm, observe", KEY), ("activate the kill switch", "kill switch", BAD), ("disconnect the battery", "battery off", GREY_B), ("are the propellers mounted", "mount propellers", GOOD)], .3, h=1.4, size=36)

    def p_proc_4(self, t):
        self.show([FadeIn(self.whoop_top((-3.6, -.2), 1.0)), FadeIn(self.title_("3  propeller check", 2.5))], rt=.3)
        t.at("the type of the propeller", FadeIn(T("propeller type", 2.7, .8, 42, SENSE)))
        t.at("the direction of rotation", FadeIn(T("= direction of rotation", 2.7, 0, 42, POWER)))
        t.at("no test without propellers", FadeIn(T("only by inspection", 2.7, -1.2, 42, KEY)))

    def p_proc_5(self, t):
        self.top("4  prediction")
        g, P = self.chart((-5.6, -2.2), 6.6, 3.6, (0, 40), (0, 1.1), "time", "height")
        x = np.linspace(0, 40, 90)
        t.at("a climb to eighty", FadeIn(g), Create(self.curve(P, x, .8 * (1 - np.exp(-x / 2)) * (x < 34) + .8 * np.exp(-np.maximum(0, x - 34) / 1.5) * (x >= 34), KEY)), FadeIn(T("0.8 m", -3.0, .95, 34, KEY)), rt=1.2)
        t.at("thirty seconds", FadeIn(T("30 s", -2.4, -.3, 34)))
        t.at("a stop criterion", FadeIn(T("deviation: stop", 3.8, .3, 44, BAD)))

    def p_proc_6(self, t):
        self.show([FadeIn(self.whoop((0, .9), 1.1)), FadeIn(self.floor(.12, -4.0, 4.0))], rt=.3)
        t.at("after the landing", FadeIn(T("which step after the landing?", 0, -1.4, 46, KEY)))

    def p_proc_7(self, t):
        self.top("5  after the flight")
        self.points(t, [("Disconnect the battery", "disconnect the battery", BAD), ("the temperature of the cell", "check the cell temperature"), ("cool down before charging", "cool down before charging"), ("save the log", "save the log", GOOD)], -4.0, 1.2, 1.05, 44)

    def p_proc_8(self, t):
        self.show([FadeIn(T("one page", 0, 1.8, 50, KEY))], rt=.3)
        t.at("If a step is skipped", FadeIn(T("step skipped twice: decide", 0, .5, 44)))
        self.points(t, [("the step is unnecessary", "remove the step"), ("the procedure isn't followed", "or enforce the procedure")], -3.2, -.8, 1.05, 42)

    def p_proc_9(self, t):
        self.top("key points")
        self.points(t, [("Inspection", "inspection"), ("function test", "function test, no propellers"), ("propeller check", "propeller check"), ("prediction, flight", "prediction, flight"), ("battery disconnected", "battery off, log saved", GOOD)], -4.0, 1.9, .95, 42)
        t.at("Any deviation", FadeIn(T("any deviation stops the session", 0, -2.75, 38, BAD)))

    # ============================================================ 10 - summary
    def p_recap_1(self, t):
        self.top("key points")
        t.at("cuts, eye injuries", FadeIn(T("cuts, eye injuries, battery fire", 0, 2.1, 42, BAD)))
        t.at("different causes of failure", FadeIn(self.layers(3, .1, h=2.4)))

    def p_recap_2(self, t):
        self.top("key points")
        self.spec(t, [("the charger setting", "battery", "setting, supervision, quarantine", BAD), ("removed on the bench", "bench", "propellers removed", GOOD), ("the vehicle is constrained", "with propellers", "constrained, eye protection", KEY)], -5.8, -1.7, 6.0, 1.3, 1.2, 42)

    def p_recap_3(self, t):
        self.top("key points")
        self.spec(t, [("The kill switch", "kill switch", "falls, tested every session", BAD), ("Failsafes handle", "failsafes", "faster than the operator", KEY), ("depends on the mode", "response", "depends on the mode", KEY)], -5.4, -1.6, 5.6, 1.3, 1.2, 44)

    def p_recap_4(self, t):
        self.top("preparation: hazard table")
        self.points(t, [("the severity", "severity"), ("the barriers", "barriers"), ("the common causes", "common causes", BAD), ("the test that proves", "test that proves each barrier", GOOD)], -3.6, 1.2, 1.05, 44)

    def p_recap_5(self, t):
        self.top("key points")
        t.at("the inertial measurement unit", FadeIn(T("next: IMU bring-up", 0, 1.9, 50, KEY)))
        self.points(t, [("the serial interface", "serial interface", SENSE), ("the data ready interrupt", "data ready interrupt", SENSE), ("the time stamps", "time stamps", SENSE)], -3.0, .5, 1.1, 44)
