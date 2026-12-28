"""h01.L2 Safety concept and failsafes: the slides (script: L2_safety_concept.script.md).

The numbers are computed from the values that the voice says. Sources: L2_safety_concept.sources.md."""

from adcs_academy.lecture_hardware import *  # noqa: F403

ENERGY_WH = .580 * 3.8
SHORT = 3.8 / .020
TIP = np.pi * .045 * 40000 / 60
FALL_T, FALL_V = np.sqrt(2 * 1.2 / 9.81), np.sqrt(2 * 9.81 * 1.2)
FALL_E = .5 * .050 * FALL_V ** 2
FLIP = np.sqrt(2 * np.radians(90) / 100)
assert round(ENERGY_WH, 1) == 2.2 and round(ENERGY_WH * 3.6) == 8 and round(SHORT) == 190 and round(TIP) == 94 and round(TIP * 3.6) == 339
assert round(FALL_T, 1) == .5 and round(FALL_V, 1) == 4.9 and round(FALL_E, 1) == .6 and FLIP < .2
assert .5 * .5 * .1 ** 2 == .0025000000000000005 and .5 * .5 == .25 and round(4.35 - 4.20, 2) == .15


class Lecture(HardwareProLecture):

    # -- introduction ------------------------------------------------------------------------------
    def p_open_1(self, t):
        v = View(-28, 26).at((3.8, -.3), 1.65)
        r = self.cover(2, quad3d(v, lambda: R1(180 * DEGREES)), "Hazards", "Barriers", "Proof that each barrier works")
        self.lines(t, [("The hazards come", r[0]), ("the barriers against", r[1]), ("the proof that", r[2])])

    def p_open_2(self, t):
        a, b = self.two(("Limited by the design", "Small mass, about 50 g", "Propellers inside ducts"), ("Remaining hazards", bullet("Lithium battery that can burn", ERR, mark=ERR), bullet("Propellers, driven by software under development", ERR, mark=ERR)))
        self.show([a[0]])
        self.lines(t, [("The vehicle is small", a[1]), ("inside ducts", a[2]), ("Two hazards remain", b[0]), ("a lithium battery", b[1]), ("a set of propellers", b[2])])

    def p_open_3(self, t):
        c = self.chain(["Single failure", "Harm"], 1.7, -5.0, 5.0, 1.1, 4.4, {1: ERR})
        x = [-1.5, 0, 1.5]
        bars = VGroup(*[Line([q, 1.0, 0], [q, 2.4, 0], color=CYAN, stroke_width=8) for q in x])
        n = label("Barriers", CYAN, 25).move_to([0, .6, 0])
        g = self.ledger((-5.0, 6.0, CY0, -.3), head("The same method in space projects"), bullet("Thruster valves of a satellite"), bullet("Deployment of the antennas"), bullet("Hot fire test"), gap=.38)
        self.show([])
        self.lines(t, [("which single failure", c[0]), ("cause harm", c[1]), ("which barriers stop", bars, n), ("The same reasoning", g[0]), ("the thruster valves", g[1]), ("the deployment", g[2]), ("a hot fire test", g[3])])

    def p_open_4(self, t):
        a, b = self.two(("Assumed", "Architecture from video 1"), ("Limits of the content", "Method and example for this vehicle", "Instructions of the manufacturers still apply", "No certification"))
        self.show([a[0]])
        self.lines(t, [("the architecture from", a[1]), ("a method and an example", b[0], b[1]), ("the instructions", b[2]), ("a certification", b[3])])

    def p_open_5(self, t):
        self.sections_(t, "the hazards and", "independent barriers", "the battery", "the propellers", "the kill switch", "automatic failure", "the test area", "the legal framework", "the test procedure")

    def p_open_6(self, t):
        self.objectives(t, ("list the hazards", "List the hazards of the vehicle and rate their severity"), ("what makes two barriers", "Explain what makes two barriers independent"), ("define a failsafe", "Define a failsafe by trigger, response and test"),
                        ("write a procedure", "Write a procedure for a test session"))

    # -- 1 hazards -----------------------------------------------------------------------------------
    def p_haz_1(self, t):
        tab = self.table(["Severity", "Injury", "Other consequences"], [["Critical", "temporarily disabling", "major damage to property"], ["Catastrophic", "permanently disabling", "loss of life"]], dy=1.0, size=27, colors={0: AMBER, 1: ERR})
        self.show([tab.head])
        self.sev = tab
        self.lines(t, [("A critical consequence", tab.r[0]), ("A catastrophic consequence", tab.r[1])])

    def p_haz_2(self, t):
        self.g = [callout("Racing drone, loss of control during the landing. Injury of face and eye, vision remained impaired", ERR, 24, head="Case report 2021")(6.5),
                  callout("72 % of the drone injuries were lacerations. Fingers were affected most often.", AMBER, 24, head="Emergency rooms, United States")(6.5)]
        for m, x in zip(self.g, (CX0, .25)):
            m.move_to([x, -.95, 0], aligned_edge=UP + LEFT)
        g = self.g
        t.at("A medical case report", g[0])

    def p_haz_3(self, t):
        t.at("seventy two percent", self.g[1])

    def p_haz_4(self, t):
        rows = [["Battery connected", "bench", "motor starts"], ["Cable corrected", "bench", "motor starts"], ["Vehicle picked up", "bench", "motor starts"], ["Flight", "test area", "loss of control"]]
        tab = self.table(["Activity", "Place", "Fault with exposure"], rows, dy=.82, colors={3: DIM})
        c = callout("The bench is as relevant as the flight.", AMBER)(13.5).move_to([0, -2.6, 0])
        self.show([tab.head])
        self.lines(t, [("connects the battery", tab.r[0]), ("corrects a cable", tab.r[1]), ("picks up the vehicle", tab.r[2]), ("the bench is therefore", c), ("covers only the flight", tab.r[3])])

    def p_haz_5(self, t):
        rows = [["1", "Cut by a propeller", "handling", "critical"], ["2", "Impact, ejected blade", "flight", "catastrophic (eye)"], ["3", "Battery fire", "charging, storage, after a crash", "catastrophic"], ["4", "Short circuit, burns", "assembly, bench", "critical"]]
        self.tab = tab = self.table(["", "Hazard", "Phase", "Worst case"], rows, dy=.85, colors={1: ERR, 2: ERR})
        self.show([tab.head])
        self.lines(t, [("a cut by", tab.r[0]), ("an impact or", tab.r[1]), ("a battery fire", tab.r[2]), ("an electrical short", tab.r[3])])

    def p_haz_6(self, t):
        c = callout("Worst credible consequences: permanent eye injury, battery fire. Both also on the bench.", ERR)(13.5).move_to([0, -2.6, 0])
        t.at("a permanent eye injury", c)

    # -- 2 barriers -------------------------------------------------------------------------------------
    def p_ind_1(self, t):
        tab = self.tab = self.table(["Consequence", "Tolerance", "Inhibits"], [["Critical", "one failure or operator error", "2"], ["Catastrophic", "two failures or errors", "3"]], dy=1.0, size=27, colors={0: AMBER, 1: ERR})
        self.n = [tab.r[i][2] for i in (0, 1)]
        for i in (0, 1):
            tab.r[i].remove(self.n[i])
        self.show([tab.head])
        self.lines(t, [("No single failure", tab.r[0]), ("no combination of two", tab.r[1])])

    def p_ind_2(self, t):
        c = callout("Inhibit: a barrier against the inadvertent start of a function")(13.5).move_to([0, -1.6, 0])
        self.c = c
        self.lines(t, [("the term inhibit", c), ("Two independent inhibits", self.n[0]), ("three if", self.n[1])])

    def p_ind_3(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), head("CubeSat Design Specification"), bullet("Three independent inhibits against inadvertent radio transmission"), bullet("Three independent inhibits against inadvertent deployment"),
                        callout("A timer is not considered an independent inhibit.", ERR), gap=.5)
        self.show([g[0]])
        self.lines(t, [("an inadvertent radio", g[1]), ("an inadvertent deployment", g[2]), ("A timer isn't", g[3])])

    def p_ind_4(self, t):
        a, b = node("Timer", 3.2, 1.0, at=(1.0, 2.0)), node("Mode check", 3.2, 1.0, at=(1.0, .3))
        src = [node(s, 2.7, .75, AMBER, at=(-5.2, y)) for s, y in (("Clock", 2.2), ("Supply", 1.15), ("Memory", .1))]
        bus = Line([-3.3, 2.2, 0], [-3.3, .1, 0], color=AMBER, stroke_width=3)
        l = VGroup(bus, *[Line(s.box.get_right(), [-3.3, s.get_y(), 0], color=AMBER, stroke_width=3) for s in src], link((-3.3, 2.0), a, color=AMBER), link((-3.3, .3), b, color=AMBER))
        out = node("One inhibit", 3.0, 1.0, ERR, at=(5.2, 1.15))
        g = VGroup(link(a, out, via=[(3.2, 2.0), (3.2, 1.15)]), link(b, out, via=[(3.2, .3), (3.2, 1.15)]))
        c = callout("Failures with a common cause are analysed as a single failure. Count independent causes.", AMBER)(13.5).move_to([0, -1.9, 0])
        self.show([])
        self.lines(t, [("A timer and", a), ("a mode check", b), ("the same clock", src[0], l), ("the same supply", src[1]), ("the same memory", src[2]), ("a single failure", out, g), ("the number of independent", c)])

    def p_ind_5(self, t):
        fw = RoundedRectangle(width=8.4, height=2.6, corner_radius=.1, stroke_color=CYAN, stroke_width=3).move_to([-.6, 1.1, 0])
        n = label("Firmware", CYAN, 25).move_to([-4.6, 2.65, 0], aligned_edge=LEFT)
        a, b, s = node("Throttle limit", 3.2, .9, at=(-2.8, .6)), node("Emergency stop", 3.2, .9, at=(1.4, .6)), node("Scheduler", 3.2, .8, AMBER, at=(-.7, 1.85))
        c = callout("The scheduler hangs: both functions are lost. One barrier in the analysis", ERR)(13.5).move_to([0, -1.6, 0])
        self.show([fw, n.shift([0, -.02, 0])])
        self.lines(t, [("limits the throttle", a), ("an emergency stop", b), ("the scheduler hangs", s, link(s, a, color=AMBER), link(s, b, color=AMBER)), ("one barrier", c)])

    def p_ind_6(self, t):
        rows = [["1  Passive", "propellers off, stand, tether, clear zone, eye protection", "none"], ["2  Operator", "kill switch", "attention, time"], ["3  Firmware", "failure detection", "item under test"]]
        self.tab = tab = self.table(["Layer", "Measures", "Depends on"], rows, dy=1.0, size=26)
        self.dep = [tab.r[i][2] for i in range(3)] + [tab.head[2]]
        for i in range(3):
            tab.r[i].remove(self.dep[i])
        tab.head.remove(self.dep[3])
        self.show([tab.head])
        self.lines(t, [("The first layer", tab.r[0]), ("The second layer", tab.r[1]), ("The third layer", tab.r[2])])

    def p_ind_7(self, t):
        self.lines(t, [("The order is", self.dep[3]), ("works without power", self.dep[0]), ("needs attention", self.dep[1]), ("the item under test", self.dep[2])])

    def p_ind_8(self, t):
        t.at("Two protections", callout("Count causes, not barriers. Two protections in the same firmware are one barrier.", AMBER)(13.5).move_to([0, -2.4, 0]))

    # -- 3 battery -----------------------------------------------------------------------------------------
    def p_bat_1(self, t):
        g = self.g = self.ledger((CX0, -.3, CY0, 2.3), eq(r"0.58\ \mathrm{Ah}\times 3.8\ \mathrm V = 2.2\ \mathrm{Wh} \approx 8\ \mathrm{kJ}", size=38, cap="Stored energy"), eq(r"I_\mathrm{sc} \approx \frac{3.8\ \mathrm V}{20\ \mathrm{m\Omega}} = 190\ \mathrm A", size=40, color=AMBER, cap="Short circuit (resistance assumed)"),
                                 bullet("Welded contacts, burns, fast heating", ERR, mark=ERR), callout("Check for a short circuit between the battery pads before a battery is connected.", OKAY), gap=.45)
        self.show([])
        self.lines(t, [("two point two watt", g[0])])

    def p_bat_2(self, t):
        b = Rectangle(width=2.2, height=1.1, stroke_color=METAL, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([2.2, .4, 0])
        cl = label("Cell 3.8 V", INK, 23).move_to(b)
        r = Rectangle(width=1.3, height=.42, stroke_color=AMBER, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([4.2, 1.7, 0])
        w = VMobject(color=INK, stroke_width=3).set_points_as_corners([[2.2, .95, 0], [2.2, 1.7, 0], [3.55, 1.7, 0]])
        w2 = VMobject(color=INK, stroke_width=3).set_points_as_corners([[4.85, 1.7, 0], [6.0, 1.7, 0], [6.0, -.9, 0], [2.2, -.9, 0], [2.2, -.15, 0]])
        sc = Line([6.0, .9, 0], [6.0, -.1, 0], color=ERR, stroke_width=8)
        n = VGroup(label("20 mΩ", AMBER, 23).move_to([4.2, 2.2, 0]), label("short circuit", ERR, 23).move_to([4.9, .4, 0]))
        self.lines(t, [("an internal resistance", b, cl, r, w, w2, n[0]), ("A short circuit across", sc, n[1]), ("one hundred and ninety", self.g[1]), ("to weld a contact", self.g[2]), ("The first measurement", self.g[3])])

    def p_bat_3(self, t):
        a, b, c = node("Temperature", 3.0, 1.0, AMBER, at=(-4.6, 1.2)), node("Exothermic reactions", 3.6, 1.0, ERR, at=(.4, 1.2)), node("Venting, smoke, fire", 3.2, 1.0, ERR, at=(5.1, 1.2))
        l1, l2 = link(a, b), link(b, a, "heat", via=[(.4, -.3), (-4.6, -.3)], color=ERR, side=DOWN)
        k = callout("Thermal runaway cannot be stopped by disconnecting the load.", ERR)(13.5).move_to([0, -2.2, 0])
        self.show([])
        self.lines(t, [("a certain temperature", a), ("exothermic reactions", b, l1), ("the higher temperature", l2), ("venting", c, link(b, c)), ("It can't be stopped", k)])

    def p_bat_4(self, t):
        rows = [["Overcharge", "charger setting, supervision"], ["Short circuit", "check before connection, protected contacts"], ["Mechanical damage", "quarantine after an impact"]]
        self.tab = tab = self.table(["Initiator", "Control"], rows, dy=.9, size=27)
        self.ctl = [tab.r[i][1] for i in range(3)]
        for i in range(3):
            tab.r[i].remove(self.ctl[i])
        self.lat = callout("Latency: failure hours or days after a crash", ERR)(13.5).move_to([0, -1.9, 0])
        self.show([tab.head])
        self.lines(t, [("They are overcharge", tab.r[0]), ("internal short circuit", tab.r[1]), ("and mechanical damage", tab.r[2]), ("hours or even days", self.lat)])

    def p_bat_5(self, t):
        c = callout("A swollen cell is a failed cell: no charging, no puncture, no bench tests.", ERR)(13.5).move_to(self.lat)
        self.lines(t, [("is quarantine", self.ctl[2]), ("A swollen cell", FadeOut(self.lat), c)])

    def p_bat_6(self, t):
        a, b = self.two(("Charging", "Safety bag, fireproof surface", "No combustible material nearby", "Supervision"), ("Charger setting", "LiHV cell: 4.35 V", "Standard LiPo cell: 4.20 V", callout("Wrong setting: overcharge by 150 mV. Check before each charge.", ERR)))
        self.b = b
        self.show([a[0]])
        self.lines(t, [("in a safety bag", a[1]), ("combustible material", a[2]), ("stay present", a[3])])

    def p_bat_7(self, t):
        b = self.b
        self.lines(t, [("a configuration item", b[0]), ("four point three five", b[1]), ("a standard lithium polymer", b[2]), ("The wrong setting", b[3])])

    def p_bat_8(self, t):
        a, b = self.c = self.two(("Storage", "About 3.8 V per cell", "Less ageing", "Less energy in a failure", "Contacts protected against metal"), ("Disposal", "Collection point", "Damaged cell: declared as damaged, hazardous waste"))
        self.show([a[0]])
        self.lines(t, [("three point eight", a[1]), ("ageing", a[2]), ("the energy that", a[3]), ("Protect the contacts", a[4])])

    def p_bat_9(self, t):
        b = self.c[1]
        self.lines(t, [("Disposal is", b[0]), ("a collection point", b[1]), ("a damaged cell", b[2])])

    def p_bat_10(self, t):
        self.results(t, ("the correct charger", "Overcharge: correct charger setting, supervised charging", CYAN), ("a fireproof surface", "Fire: fireproof surface, no combustible material", CYAN), ("storage at", "Storage at a partial charge", CYAN), ("quarantine after", "Mechanical damage: quarantine", CYAN), title="Battery controls")

    # -- 4 propellers -----------------------------------------------------------------------------------------
    def p_prop_1(self, t):
        r = np.linspace(0, 22.5, 50)
        p = Plot((CX0, .2, CY0, 2.6), (0, 25), (0, 100), "Radius, mm", "Blade speed at 40 000 rpm, m/s", [0, 5, 10, 15, 20, 25], [0, 25, 50, 75, 100])
        g = self.ledger((.9, CX1, CY0, 2.2), eq(r"v_\mathrm{tip} = \pi\,D\,n", cap="Tip speed"), eq(r"\pi\cdot 45\ \mathrm{mm}\cdot 667\ \mathrm{s}^{-1} = 94\ \tfrac{\mathrm m}{\mathrm s} \approx 340\ \tfrac{\mathrm{km}}{\mathrm h}", size=34, color=AMBER), callout("Cuts, and broken pieces that leave the duct", ERR), gap=.5)
        self.show([p])
        self.lines(t, [("forty thousand", p.line(r, r * 1e-3 * 40000 / 60 * 2 * np.pi, CYAN), g[0]), ("ninety four metres", g[1], p.dots([22.5], [TIP], AMBER, .09)), ("it cuts", g[2])])

    def p_prop_2(self, t):
        rows = [["1", "Eliminate", "propellers removed on the bench"], ["2", "Minimise", "ducts, small mass, limited throttle"], ["3", "Control", "stand, tether, eye protection, kill switch"]]
        tab = self.tab = self.table(["Priority", "Principle", "This vehicle"], rows, dy=.95, size=27)
        self.c = callout("Propellers are removed before a battery is connected.", OKAY)(13.5).move_to([0, -2.1, 0])
        self.show([tab.head])
        self.lines(t, [("elimination", tab.r[0]), ("the propellers are removed", self.c)])

    def p_prop_3(self, t):
        c = callout("A concept that starts with a software limit inverts the order.", ERR)(13.5).move_to(self.c)
        self.lines(t, [("is minimised", self.tab.r[1]), ("is controlled", self.tab.r[2]), ("a software limit", FadeOut(self.c), c)])

    def p_prop_4(self, t):
        c = self.chain(["Software fault", "Full throttle on four motors", "Consequence"], 1.6, gap=.9, h=1.15, colors={0: ERR})
        g = self.ledger((CX0, 4.0, CY0, .3), bullet("Uninitialised variable"), bullet("Wrong timer channel"), bullet("Stack overflow"), gap=.36)
        k = callout("Without propellers: noise. No proof of the firmware is needed for work next to it.", OKAY)(13.5).move_to([0, -2.4, 0])
        self.show([])
        self.lines(t, [("An uninitialised variable", c[0], g[0]), ("a wrong timer", g[1]), ("a stack overflow", g[2]), ("full throttle", c[1]), ("the consequence is", c[2], k)])

    def p_prop_5(self, t):
        tab = self.table(["Property", "Bench test without propellers"], [["Motor number", "verified"], ["Direction of rotation", "verified"], ["Right propeller on the right motor", "not verified: inspection"]], dy=.95, size=27, colors={0: OKAY, 1: OKAY, 2: ERR})
        k = callout("The inspection is a line in the procedure.")(13.5).move_to([0, -2.1, 0])
        self.show([tab.head])
        self.lines(t, [("the motor number", tab.r[0]), ("the direction of rotation", tab.r[1]), ("It can't verify", tab.r[2]), ("a line in the procedure", k)])

    def p_prop_6(self, t):
        d = [hinge((-4.6, .6), 10, .8), ballstand((0, .4), 8, .8), tether((4.6, .8), -1.45, .8)]
        n = [label(s, INK, 24).move_to([x, -1.9, 0]) for s, x in (("Hinge stand", -4.6), ("Ball joint", 0), ("Tether", 4.6))]
        self.d = VGroup(*d, *n)
        self.show([])
        self.lines(t, [("on the hinge stand", d[0], n[0]), ("on the ball joint", d[1], n[1]), ("on the tether", d[2], n[2]), ("limits the throttle", self.mark("First powered tests: throttle limited, e.g. to 30 % of full thrust"))])

    def mark(self, s, color=AMBER):
        self.m = callout(s, color)(13.5).move_to([0, -2.85, 0])
        return self.m

    def p_prop_7(self, t):
        old = self.m
        t.at("eye protection", FadeOut(old), self.mark("Mounted propellers: eye protection for everybody in the room", ERR))

    def p_prop_8(self, t):
        self.results(t, ("by removing the propellers", "Bench: hazard eliminated, propellers removed", OKAY), ("the vehicle is constrained", "With propellers: vehicle constrained", CYAN), ("the throttle is limited", "Throttle limited", CYAN), ("wears eye protection", "Eye protection for everybody", CYAN), title="Propeller controls")

    # -- 5 kill switch -------------------------------------------------------------------------------------------
    def p_kill_1(self, t):
        x = np.linspace(0, FALL_T, 60)
        self.p = p = Plot((CX0, .2, CY0, 2.6), (0, .6), (0, 1.4), "Time after the activation, s", "Height, m", [0, .1, .2, .3, .4, .5, .6], [0, .4, .8, 1.2])
        self.g = self.ledger((.9, CX1, CY0, 2.2), head("Effect in flight"), bullet("All motor outputs stop, the vehicle falls"), eq(r"t = \sqrt{2h/g} = 0.5\ \mathrm s,\quad v = 4.9\ \tfrac{\mathrm m}{\mathrm s}", size=36), eq(r"E = \tfrac12 m v^2 = 0.6\ \mathrm J", size=38, color=AMBER, cap="Impact energy"),
                             callout("Acceptable over a soft surface", OKAY), gap=.42)
        self.show([p])
        self.lines(t, [("Its effect in flight", self.g[0]), ("it will start to fall", self.g[1], p.line(x, 1.2 - .5 * 9.81 * x ** 2, CYAN))])

    def p_kill_2(self, t):
        self.lines(t, [("just under five", self.g[2]), ("The impact energy", self.g[3]), ("an acceptable outcome", self.g[4])])

    def p_kill_3(self, t):
        tab = self.table(["Decision", "Consequence of the error"], [["Unnecessary activation", "a propeller"], ["Activation too late", "an eye"]], dy=1.05, size=28, colors={1: ERR})
        k = callout("In case of doubt: activate.", AMBER, 30)(13.5).move_to([0, -1.7, 0])
        self.show([tab.head])
        self.lines(t, [("An unnecessary activation", tab.r[0]), ("An activation that comes", tab.r[1]), ("In case of doubt", k)])

    def p_kill_4(self, t):
        c = self.c = self.chain(["Propellers removed", "Motors armed", "Switch activated", "All four motors stop"], 1.6, h=1.15, gap=.6, colors={3: OKAY})
        k = self.k = callout("If one motor does not stop, the session ends.", ERR)(13.5).move_to([0, .1, 0])
        self.show([])
        self.lines(t, [("with the propellers", c[0]), ("are armed", c[1]), ("the switch is activated", c[2]), ("must stop at once", c[3]), ("the session ends", k)])

    def p_kill_5(self, t):
        g = self.ledger((CX0, CX1, CY0, -.9), head("Reasons for a test in every session"), bullet("New firmware build"), bullet("Low battery of the transmitter"), bullet("Lost binding of the receiver"), gap=.36)
        self.lines(t, [("The test is repeated", g[0]), ("been rebuilt", g[1]), ("may be low", g[2]), ("lost its binding", g[3])])

    def p_kill_6(self, t):
        a, b = self.two(("Safety pilot", "Holds the transmitter", "No other task", "Can stop the test"), ("Test engineer", "Runs the procedure", "Analyses the data"))
        self.show([])
        self.lines(t, [("One person holds", a[0], a[1]), ("no other task", a[2]), ("who can stop", a[3]), ("doesn't analyse the data", *b)])

    def p_kill_7(self, t):
        x = np.linspace(0, .3, 80)
        p = Plot((CX0, .2, CY0, 2.6), (0, .8), (0, 180), "Time after the fault, s", "Tilt, deg", [0, .2, .4, .6, .8], [0, 45, 90, 135, 180])
        ytop = np.degrees(.5 * 100 * x ** 2)
        band = Rectangle(width=p.at(.8, 0)[0] - p.at(.4, 0)[0], height=p.y1 - p.y0, stroke_width=0, fill_color=AMBER, fill_opacity=.16).move_to([(p.at(.4, 0)[0] + p.at(.8, 0)[0]) / 2, (p.y0 + p.y1) / 2, 0])
        bn = label("operator (schematic)", AMBER, 22).move_to([(p.at(.4, 0)[0] + p.at(.8, 0)[0]) / 2, p.at(0, 157)[1], 0])
        g = self.ledger((.9, CX1, CY0, 2.2), eq(r"\varphi = \tfrac12\,\dot\omega\,t^2", cap="Constant angular acceleration"), eq(r"t_{90^\circ} = \sqrt{\frac{\pi}{100\ \mathrm{s^{-2}}}} = 0.18\ \mathrm s", size=38, color=AMBER), callout("Too fast for an operator", ERR), gap=.5)
        self.show([p])
        self.lines(t, [("a good part of a second", band, bn), ("one hundred radians", g[0], p.line(x, ytop, ERR)), ("by ninety degrees", g[1], p.dots([FLIP], [90], AMBER, .09)), ("The operator can't", g[2])])

    def p_kill_8(self, t):
        self.results(t, ("removes the energy", "Removes the energy: the vehicle falls", CYAN), ("tested at the start", "Tested at the start of every session", CYAN), ("assigned to one person", "Assigned to one person", CYAN), ("too slow for faults", "Too slow for faults in the attitude loop", AMBER), title="Kill switch")

    # -- 6 FDIR -----------------------------------------------------------------------------------------------------
    def p_fdir_1(self, t):
        c = self.c = self.chain([("Trigger", "measurable"), ("Threshold", "and time"), ("Response", "defined")], 1.6, -5.6, 5.6, 1.15, 1.3)
        tab = self.table(["Field", "Name of the function"], [["Drones", "failsafe"], ["Spacecraft", "failure detection, isolation and recovery (FDIR)"]], (-5.6, .1), width=11.2, dy=.8, size=26)
        self.show([tab.head])
        self.lines(t, [("In drones", tab.r[0]), ("In spacecraft", tab.r[1]), ("a trigger that", c[0], c[1]), ("a defined response", c[2])])

    def p_fdir_2(self, t):
        rows = [["Test stand", "link loss, estimator fault, tilt limit", "motors off"], ["Free flight", "control lost, command of the pilot", "motors off"], ["Free flight", "all other faults", "hold attitude, descend"]]
        self.tab = tab = self.table(["Mode", "Trigger", "Response"], rows, dy=.95, size=26, colors={0: INK, 1: ERR, 2: OKAY})
        self.show([tab.head])
        t.at("the loss of the radio", tab.r[0])

    def p_fdir_3(self, t):
        k = callout("The safe state depends on the mode.", AMBER)(13.5).move_to([0, -2.2, 0])
        self.lines(t, [("a different one", k), ("If control is lost", self.tab.r[1]), ("For all other faults", self.tab.r[2])])

    def p_fdir_4(self, t):
        rows = [["Normal orbit", "safe mode: arrays to the Sun, receiver on", "yes"], ["Landing burn", "continue through the failure", "none"]]
        tab = self.table(["Mode of a spacecraft", "Reaction to a failure", "Safe mode"], rows, dy=1.05, size=26, colors={1: AMBER})
        self.show([tab.head])
        self.lines(t, [("a safe mode that", tab.r[0]), ("During a landing burn", tab.r[1])])

    def p_fdir_5(self, t):
        tab = self.table(["Trigger", "Threshold"], [["No new range measurement", "100 ms"], ["Height above the ceiling", "e.g. 1.5 m"], ["Loss of the radio link", "time limit"]], (CX0, 2.3), width=6.7, dy=.8, size=24)
        g = self.ledger((CX0, -.2, CY0, -1.2), bullet("Short time: reaction to a single lost sample"), bullet("Long time: the error grows"), gap=.35)
        x = np.linspace(0, 1, 60)
        self.p = Plot((.8, CX1, CY0, 2.6), (0, 1), (0, 30), "Time without measurement, s", "Position error, cm", [0, .25, .5, .75, 1], [0, 10, 20, 30])
        self.err = self.p.line(x, 25 * x ** 2, CYAN)
        self.show([tab.head])
        self.lines(t, [("one hundred milliseconds", tab.r[0]), ("a height above", tab.r[1]), ("the loss of the radio", tab.r[2]), ("A short time", g[0]), ("a long time", g[1])])

    def p_fdir_6(self, t):
        p = self.p
        e = MathTex(r"\tfrac12\cdot 0.5\ \tfrac{\mathrm m}{\mathrm s^2}\cdot t^2", font_size=34, color=CYAN).move_to(p.at(.38, 21))
        self.lines(t, [("An upper limit", p), ("an acceleration error", self.err, e), ("two and a half millimetres", p.dots([.1], [.25], AMBER, .09), p.tag("2.5 mm", .1, 1.2, AMBER, UP)), ("twenty five centimetres", p.dots([1], [25], ERR, .09), p.tag("25 cm", 1, 25, ERR, UP + LEFT))])

    def p_fdir_7(self, t):
        x = np.linspace(0, .6, 50)
        p = Plot((CX0, .2, CY0, 2.6), (0, .6), (-6, 1), "Time, s", "Vertical speed, m/s", [0, .2, .4, .6], [-6, -4, -2, 0])
        g = self.ledger((.9, CX1, CY0, 2.2), head("Trigger: descent too fast"), bullet("Motors off: speed increases", ERR, mark=ERR), bullet("Thrust increased by 30 %: speed decreases", OKAY, mark=OKAY), callout("Derive the response for each trigger from the dynamics.", AMBER), gap=.45)
        self.show([p])
        self.lines(t, [("the descent is too fast", g[0]), ("the thrust must increase", g[2], p.line(x, -1 + .3 * 9.81 * x, OKAY)), ("a reduction of power", g[1], p.line(x, -1 - 9.81 * x, ERR)), ("derived for each trigger", g[3])])

    def p_fdir_8(self, t):
        rows = [["Range measurement", "cover the sensor", "descent"], ["Radio link", "switch off the transmitter", "descent, or motors off on the stand"], ["Tilt limit", "tilt the vehicle by hand", "motors off"]]
        tab = self.table(["Trigger", "Fault injection on the bench", "Expected response"], rows, dy=.95, size=25)
        k = callout("Record the motor commands, and compare them with the expected response.", OKAY)(13.5).move_to([0, -2.2, 0])
        self.show([tab.head])
        self.lines(t, [("Cover the range sensor", tab.r[0]), ("switch off the transmitter", tab.r[1]), ("tilt the vehicle", tab.r[2]), ("record the motor", k)])

    def p_fdir_9(self, t):
        self.results(t, ("consists of a trigger", "Failsafe: trigger, threshold, time, response", CYAN), ("The safe state depends", "The safe state depends on the mode", CYAN), ("Loss of control", "Loss of control: motors off. Other faults: controlled descent", CYAN), ("verified by fault injection", "Verification by fault injection", OKAY), title="Failure detection and response")

    # -- 7 test area ------------------------------------------------------------------------------------------------
    def p_area_1(self, t):
        c = np.array([-3.7, -.3, 0])
        sq = Rectangle(width=5.0, height=5.0, stroke_color=CYAN, stroke_width=3).move_to(c)
        self.sq = VGroup(sq, dimline((c[0] - 2.5, 2.42), (c[0] + 2.5, 2.42), " ", UP), label("≥ 3 m", AMBER, 23).move_to([c[0] - 1.95, 1.88, 0]))
        self.circ = VGroup(Circle(5 / 3, stroke_color=AMBER, stroke_width=3).move_to(c), quad_top(c[:2], .16), Dot(c, radius=.05, color=AMBER))
        self.keep = VGroup(DashedVMobject(Circle(2.48, stroke_color=ERR, stroke_width=3).move_to(c), num_dashes=40))
        g = self.g = self.ledger((0, CX1, CY0, 2.3), head("Test area, indoors"), bullet("Clear area 3 m × 3 m, soft surface"), bullet("Tether, 1 m (amber)", AMBER, mark=AMBER), bullet("Keep-out radius 1.5 m (red)", ERR, mark=ERR), callout("The tether is independent of power, firmware and operator.", OKAY), bullet("Include the ceiling: a stuck throttle drives the vehicle upwards"), gap=.36)
        self.show([g[0]])
        self.lines(t, [("a clear area", self.sq, g[1])])

    def p_area_2(self, t):
        self.lines(t, [("The tether is a thin", self.circ, self.g[2]), ("a barrier that is", self.g[4])])

    def p_area_3(self, t):
        self.lines(t, [("a keep out radius", self.keep, self.g[3]), ("The vertical direction", self.g[5])])

    def p_area_4(self, t):
        rows = [["White, 88 %", "2.0 m", "1.2 m"], ["Grey, 17 %", "0.8 m", "0.7 m"]]
        self.tab = tab = self.table(["Target, reflectance", "Typical range", "Minimum range"], rows, dy=.95, size=27, colors={1: ERR})
        self.show([tab.head])
        self.lines(t, [("For a white target", tab.r[0]), ("For a grey target", tab.r[1])])

    def p_area_5(self, t):
        k = self.k = callout("Hover height 0.8 m: on a dark floor, the range sensor is at its limit, and the failsafe is triggered.", ERR)(13.5).move_to([0, -1.1, 0])
        t.at("also eighty centimetres", k)

    def p_area_6(self, t):
        t.at("A light surface", callout("Requirement for the floor: light surface with a pattern", OKAY)(13.5).move_to([0, -2.45, 0]))

    def p_area_7(self, t):
        tab = self.table(["Changes per flight", "Attribution of a new behaviour"], [["one parameter", "unambiguous"], ["two parameters", "impossible"]], dy=1.0, size=27, colors={0: OKAY, 1: ERR})
        self.show([tab.head])
        self.lines(t, [("Only one change", tab.r[0]), ("If two parameters", tab.r[1])])

    def p_area_8(self, t):
        self.results(t, ("a clear space", "Clear space 3 m × 3 m", CYAN), ("a tether that is", "Tether shorter than the distance to persons, walls and ceiling", CYAN), ("a light and textured", "Light, textured floor", CYAN), ("Only one change", "One change per flight", CYAN), title="Test area")

    # -- 8 law ---------------------------------------------------------------------------------------------------------
    def p_law_1(self, t):
        rows = [["Registration", "from 250 g, or with a sensor for personal data", "50 g, see below"], ["Liability insurance", "mandatory, no lower mass limit", "applies"], ["Subcategory A1, privately built", "below 250 g and below 19 m/s", "speed must be known"], ["Indoor flight", "no clear statement for Germany", "open point"]]
        self.tab = self.table(["Subject", "Rule (Germany, December 2026)", "This vehicle"], rows, (CX0, 2.45), dy=.8, size=25, colors={3: AMBER})
        self.k = label("Not legal advice", AMBER, 24).move_to([CX1, -2.95, 0], aligned_edge=RIGHT)
        self.show([])
        self.lines(t, [("The legal framework", self.tab.head), ("It isn't legal advice", self.k)])

    def p_law_2(self, t):
        t.at("In Germany", self.tab.r[0])

    def p_law_3(self, t):
        k = self.c = callout("Optical flow sensor: outputs a displacement, not an image. Clarify with the authority before outdoor flights.", CYAN, 24)(13.5).move_to([0, -2.1, 0])
        t.at("a small patch", k)

    def p_law_4(self, t):
        t.at("Liability insurance", self.tab.r[1])

    def p_law_5(self, t):
        t.at("the subcategory A one", self.tab.r[2])

    def p_law_6(self, t):
        t.at("The Estonian authority", self.tab.r[3])

    def p_law_7(self, t):
        t.at("Rules change", FadeOut(self.c), callout("Read the official pages again before an outdoor flight.", AMBER)(13.5).move_to([0, -2.1, 0]))

    # -- 9 procedure -----------------------------------------------------------------------------------------------------
    def p_proc_1(self, t):
        rows = [["1", "Inspection", "area, tether, battery, eye protection, firmware version"], ["2", "Function test", "no propellers: arm, kill switch, all four motors stop"], ["3", "Propeller check", "type and direction of rotation for each motor"], ["4", "Prediction", "expected behaviour with numbers"], ["5", "Flight", "stop at any deviation from the prediction"], ["6", "Shutdown", "battery off, cell temperature, log saved"]]
        self.tab = self.table(["", "Block", "Content"], rows, (CX0, 2.5), dy=.66, size=25)
        self.show([])
        t.at("a short document", self.tab.head)

    def p_proc_2(self, t):
        t.at("The first block", self.tab.r[0])

    def p_proc_3(self, t):
        t.at("The second block", self.tab.r[1])

    def p_proc_4(self, t):
        t.at("The third block", self.tab.r[2])

    def p_proc_5(self, t):
        self.lines(t, [("The fourth block", self.tab.r[3]), ("A deviation from", self.tab.r[4])])

    def p_proc_6(self, t):
        t.at("Disconnect the battery", self.tab.r[5])

    def p_proc_7(self, t):
        self.k = callout("One page. A step that is skipped twice requires a decision.")(13.5).move_to([0, -2.75, 0])
        t.at("one page", self.k)

    def p_proc_8(self, t):
        t.at("Any deviation", FadeOut(self.k), callout("Any deviation from the prediction stops the session.", ERR)(13.5).move_to(self.k))

    # -- summary -----------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        rows = [["Cuts", "critical", "propellers off, stand, tether"], ["Eye injury", "catastrophic", "eye protection, tether, clear zone"], ["Battery fire", "catastrophic", "charger setting, supervision, quarantine"]]
        self.tab = tab = self.table(["Hazard", "Severity", "Barriers"], rows, dy=.95, size=26, colors={1: ERR, 2: ERR})
        self.bar = [tab.r[i][2] for i in range(3)] + [tab.head[2]]
        for i in range(3):
            tab.r[i].remove(self.bar[i])
        tab.head.remove(self.bar[3])
        self.show([tab.head])
        self.lines(t, [("are cuts", tab.r[0]), ("eye injuries", tab.r[1]), ("a battery fire", tab.r[2]), ("the number of barriers", self.bar[3])])

    def p_recap_2(self, t):
        self.lines(t, [("The battery is controlled", self.bar[2]), ("The propellers are removed", self.bar[0]), ("wears eye protection", self.bar[1])])

    def p_recap_3(self, t):
        g = self.ledger((CX0, CX1, CY0, -1.05), callout("Kill switch: the vehicle falls. Tested in every session", size=25), callout("Failsafes: for faults faster than the operator, response depends on the mode", size=25), gap=.2)
        self.lines(t, [("The kill switch", g[0]), ("Failsafes handle", g[1])])

    def p_recap_4(self, t):
        h = label("Preparation for Module 7: your own hazard table", CYAN, 27, weight="BOLD").move_to([CX0, 2.4, 0], aligned_edge=LEFT)
        tab = self.table(["Hazard", "Severity", "Barriers", "Common causes", "Test"], [["?", "?", "?", "?", "?"], ["…", "", "", "", ""]], (CX0, 1.6), dy=.9, size=26)
        k = callout("Derive a procedure of one page from the table.")(13.5).move_to([0, -1.8, 0])
        self.show([h])
        self.lines(t, [("For each hazard", tab.head, *tab.r), ("derive your procedure", k)])

    def p_recap_5(self, t):
        g = self.ledger((-5.8, 5.8, CY0, 1.9), head("Next video: IMU bring-up"), bullet("Serial interface"), bullet("Data ready interrupt"), bullet("Time stamps"), callout("No propellers are involved.", OKAY), gap=.5)
        self.show([g[0]])
        self.lines(t, [("the serial interface", g[1]), ("the data ready", g[2]), ("the time stamps", g[3]), ("No propellers", g[4])])
