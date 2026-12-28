"""h01.L7 Attitude control on a test stand: the slides (script: L7_attitude_test_stand.script.md).

The responses are simulated here with an example vehicle and carry "simulated". The gains, the damping of the rate loop and the allocation
matrix aren't shown: they are the learner's design. Sources: L7_attitude_test_stand.sources.md."""

from adcs_academy.lecture_hardware import *  # noqa: F403

J, TM, M_, D_, G0 = 3e-5, .03, .05, .005, 9.81                    # kg m^2, s, kg, m, m/s^2: the example of the voice


def rate_loop(kp, cmd, T=.6, tm=TM, j=J, delay=0.0, p0=0.0, dt=5e-4):
    """The rate (deg/s) on the hinge stand with a proportional rate loop; cmd is a function of the time."""
    n, d = int(T / dt), int(delay / dt)
    p, m, out, u = p0, 0., np.zeros(n), np.zeros(n)
    for i in range(n):
        u[i] = kp * (cmd(i * dt) - p)
        m += dt / tm * ((u[i - d] if i >= d else 0.) - m)
        p += dt * m / j
        out[i] = p
    return np.arange(n) * dt, out


def att_loop(kr, ka, cmd, T=2.0, dist=lambda s: 0.0, ki=0.0, dt=1e-3, tm=TM, j=J):
    """The attitude (deg) with a cascade: rate gain kr, attitude gain ka, integral gain ki, disturbance torque dist (N m)."""
    n = int(T / dt)
    p, m, a, z, out = 0., 0., 0., 0., np.zeros(n)
    for i in range(n):
        e = cmd(i * dt) - a
        z += dt * e
        m += dt / tm * (kr * (ka * e + ki * z - p) - m)
        p += dt * (m + np.degrees(dist(i * dt))) / j
        a += dt * p
        out[i] = a
    return np.arange(n) * dt, out


_t, GOOD = rate_loop(14 * J, lambda s: 0., .3, p0=5.)
_t, WRONG = rate_loop(-14 * J, lambda s: 0., .3, p0=5.)
_x, _w = rate_loop(-14 * J, lambda s: 0., .6, p0=5.)
OFFSET = .002 * G0 * .04
# the numbers that the voice says
assert round(np.degrees(1e-3 * .1 / J)) == 191 and round(np.degrees(1e-3 * .01 / J)) == 19
assert round(np.degrees(np.arctan(20 * TM))) == 31 and 5.5 < np.degrees(20 * .005) < 6 and round(100 * .15) == 15
assert round(OFFSET * 1e4) == 8 and round(np.degrees(OFFSET / .01), 1) == 4.5
assert round(M_ * G0 * D_ * np.sin(np.radians(20)) * 1e4) == 8 and round(np.sqrt(J / (M_ * G0 * D_)), 1) == .1
assert round(1 - (3.5 / 4.2) ** 2, 2) == .31 and round(G0 * np.sin(np.radians(1)), 2) == .17 and round(.5 * G0 * np.radians(1) * 9, 2) == .77
assert WRONG[-1] / WRONG[-201] > 2 and .45 < _x[np.argmax(np.cumsum(_w) * 5e-4 > 90)] < .55


class Lecture(HardwareProLecture):

    def mark(self, s, color=CYAN, y=-2.6, size=26):
        return callout(s, color, size)(13.5).move_to([0, y, 0])

    def right(self, *items, gap=.5, x=1.6):
        return self.ledger((x, CX1, CY0, 2.2), *items, gap=gap)

    def axes(self, T, yr, yname, xt, yt, box=(CX0, 1.0, CY0, 2.6), xname="Time, s"):
        return Plot(box, (0, T), yr, xname, yname, xt, yt, fx=lambda v: f"{v:g}", fy=lambda v: f"{v:g}")

    # -- introduction ------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        r = self.cover(7, VGroup(hinge((3.8, 1.6), 10, .72), ballstand((3.8, -1.2), -8, .72)), "Estimator and controller in a closed loop", "Hinge stand: one degree of freedom", "Ball-joint stand: three degrees of freedom")
        self.lines(t, [("The estimator and the", r[0]), ("on a hinge", r[1]), ("on a ball joint", r[2])])

    def p_open_2(self, t):
        g = self.right(head("Ingenuity, tests on the ground"), bullet("Force and torque sensor"), bullet("Gimbal, roll and pitch free"), bullet("Vacuum chamber, density of the Martian atmosphere"), bullet("Defined excitation"), gap=.42)
        self.show([ingenuity((-3.6, -.2), 1.45), g[0]])
        self.lines(t, [("on a force and torque", g[1]), ("on a gimbal", g[2]), ("in a vacuum chamber", g[3]), ("with defined commands", g[4])])

    def p_open_3(self, t):
        bars = VGroup(Rectangle(width=3.2, height=.8, stroke_color=CYAN, stroke_width=3, fill_color=CYAN, fill_opacity=.3).move_to([-3.2, 1.5, 0], aligned_edge=LEFT), Rectangle(width=8.0, height=.8, stroke_color=ERR, stroke_width=3, fill_color=ERR, fill_opacity=.3).move_to([-3.2, .3, 0], aligned_edge=LEFT))
        n = VGroup(label("Model", INK, 26).move_to([CX0, 1.5, 0], aligned_edge=LEFT), label("Measurement", INK, 26).move_to([CX0, .3, 0], aligned_edge=LEFT))
        v = VGroup(label("1", CYAN, 27).move_to([.35, 1.5, 0]), label("about 2.5", ERR, 27).move_to([5.7, .3, 0]))
        self.show([label("One rotor coefficient, relative to the model", DIM, 24).move_to([CX0, 2.35, 0], aligned_edge=LEFT)])
        self.lines(t, [("two and a half times", n[1], bars[1], v[1]), ("the value of the model", n[0], bars[0], v[0]), ("On the stand, this", self.mark("On the stand: a finding", OKAY, y=-1.3)), ("In flight, it can", self.mark("In flight: possible loss of the vehicle", ERR, y=-2.4))])

    def p_open_4(self, t):
        a, b = self.two(("Assumed", "Controller verified in the simulation", "Estimator on the flight controller", "Safety concept of video 2"), ("Not shown", "Gains of the controller", "Matrix of the control allocation"))
        self.show([a[0]])
        self.lines(t, [("the controller was verified", a[1]), ("the estimator of the", a[2]), ("the safety concept", a[3]), ("The gains of", b[0], b[1]), ("the matrix of", b[2])])

    def p_open_5(self, t):
        self.sections_(t, "the commissioning without", "the motor numbering", "the identification on", "the rate loop", "the attitude loop", "the ball joint", "the comparison with", "the hover on")

    def p_open_6(self, t):
        self.objectives(t, ("commission the drive", "Commission the drive system in a safe sequence"), ("identify the inertia", "Identify the inertia and the motor lag from a step response"), ("tune a cascaded", "Tune a cascaded controller in a defined order"), ("use a deviation", "Use a deviation from the simulation to improve the model"))

    # -- 1 commissioning -----------------------------------------------------------------------------------------------
    def p_com_1(self, t):
        tab = self.table(["Supply", "Current", "Short circuit"], [["USB", "limited", "harmless"], ["Lithium battery", "not limited", "board destroyed, fire possible"]], dy=1.05, size=28, colors={1: ERR})
        self.show([tab.head])
        self.lines(t, [("supplied over U S", tab.r[0]), ("A lithium battery", tab.r[1])])

    def p_com_2(self, t):
        self.show([pcb((-3.9, -.2), 1.25)])
        g = self.right(bullet("Resistance between the battery pads", CYAN, mark=CYAN), bullet("Solder bridge: short circuit", ERR, mark=ERR), callout("Before the first connection and after every change of the wiring", AMBER), x=-.4)
        self.lines(t, [("the resistance between", g[0]), ("A solder bridge", g[1]), ("The measurement is repeated", g[2])])

    def p_com_3(self, t):
        c = self.chain(["Controller", "Limit, 30 %", "Motors"], 1.4, h=1.15, gap=1.4, colors={1: AMBER})
        self.show([c[0]])
        self.lines(t, [("without propellers", self.mark("First tests with battery power: no propellers", ERR, y=-1.0)), ("the firmware limits", c[1], c[2]), ("independent of the controller", self.mark("Independent of the control law: an error can't exceed the limit.", OKAY, y=-2.1))])

    def p_com_4(self, t):
        tab = self.table(["Function", "Test", "Required reaction"], [["Kill switch", "switch on the remote control", "all motors stop"], ["Loss of the radio link", "remote control switched off", "all motors stop"], ["Tilt limit", "vehicle tilted by hand", "all motors stop"]], dy=.95, size=28)
        self.show([tab.head])
        self.lines(t, [("the kill switch on", tab.r[0]), ("the loss of the radio", tab.r[1]), ("the tilt limit", tab.r[2]), ("repeated and logged", self.mark("Repeated and logged in every session", AMBER, y=-2.2))])

    def p_com_5(self, t):
        d = VGroup(quad_top((-5.0, .9), .5), quad_top((-1.7, .9), .5, 180), arrow2([-3.75, .9, 0], [-2.95, .9, 0], DIM, 4))
        g = self.ledger((1.2, CX1, CY0, 2.2), bullet("Total attitude error 180°", ERR, mark=ERR), bullet("Tilt 0°: level and safe", OKAY, mark=OKAY), callout("Total error: not suitable for the shutdown", ERR))
        self.show([d, label("before", DIM, 23).move_to([-5.0, -.75, 0]), label("command: yaw 180°", DIM, 23).move_to([-1.7, -.75, 0])])
        self.lines(t, [("by one hundred and", g[0]), ("the vehicle is level", g[1], g[2])])

    def p_com_6(self, t):
        o = np.array([-3.7, -1.2, 0])
        a = np.radians(35)
        v = VGroup(arrow2(o, o + [0, 3.2, 0], DIM, 5), arrow2(o, o + [3.2 * np.sin(a), 3.2 * np.cos(a), 0], CYAN, 6), Arc(1.7, PI / 2 - a, a, arc_center=o, color=AMBER, stroke_width=4))
        n = VGroup(label("vertical", DIM, 23).move_to([-4.6, 1.8, 0]), label("thrust axis", CYAN, 23).move_to([-.9, 1.4, 0]), label("tilt", AMBER, 25).move_to([-3.1, .85, 0]))
        g = self.right(bullet("Criterion measures the hazard, not the control error"), bullet("Hinge stand: 45°", AMBER, mark=AMBER), bullet("Ball joint: 5° less than the mechanical limit", AMBER, mark=AMBER))
        self.show([quad_side((-3.7, -1.2), .95, 35)])
        self.lines(t, [("the angle between", v, n), ("A shutdown criterion", g[0]), ("forty five degrees", g[1]), ("five degrees less", g[2])])

    def p_com_7(self, t):
        self.results(t, ("The short circuit", "Short circuit excluded by a measurement", CYAN), ("the propellers are", "No propellers, motor commands limited", CYAN), ("The kill switch", "Kill switch, link loss and tilt limit verified in every session", AMBER), title="Commissioning")

    # -- 2 polarity ----------------------------------------------------------------------------------------------------
    def p_pol_1(self, t):
        a, b, c = node("Thrust, 3 torques", 3.6, 1.15, DIM, "commands", at=(-4.9, .9)), node("Control allocation", 3.8, 1.15, CYAN, at=(-.1, .9)), node("4 motor commands", 3.6, 1.15, DIM, at=(4.9, .9))
        g = self.ledger((CX0, CX1, CY0, -.4), head("Assumptions of the model"), bullet("Numbering and position of the motors"), bullet("Direction of rotation"), gap=.4)
        self.show([])
        self.lines(t, [("The control allocation", b), ("four motor commands", c, link(b, c)), ("from the thrust", a, link(a, b)), ("a certain numbering", g[0], g[1]), ("a direction of rotation", g[2])])

    def p_pol_2(self, t):
        g = self.right(bullet("One motor at a time, low command"), bullet("Correct motor?"), bullet("Correct direction of rotation?"), callout("Motor 1: front right, counterclockwise", AMBER))
        self.show([quad_top((-3.5, -.2), 1.12, num=True, turn=True, props=False, hi=(1,))])
        self.lines(t, [("started individually", g[0]), ("the correct motor", g[1]), ("its direction is", g[2]), ("motor one is", g[3])])

    def p_pol_3(self, t):
        d = quad_side((-3.6, .4), 1.35, 18)
        up = VGroup(arrow2([-2.1, -.2, 0], [-1.6, 1.4, 0], OKAY, 7), label("more thrust", OKAY, 24).move_to([-.75, .75, 0]))
        c = self.table(["Axis", "Motors that accelerate"], [["Roll, to the right", "right side"], ["Pitch, nose down", "front"], ["Yaw", "restoring pair"]], (.75, 2.35), dy=.85, size=24, width=6.1)
        self.show([d])
        self.lines(t, [("tilted by hand", c.head), ("The motors on the lower", up, c.r[0]), ("for pitch and", c.r[1], c.r[2])])

    def p_pol_4(self, t):
        c = self.chain(["Sensor", "Estimator", "Controller", "Allocation", "Motor"], 1.4, h=1.0, gap=.65)
        s = VGroup(*[label(v, e, 34, weight="BOLD").move_to([c[i].box.get_center()[0], .45, 0]) for i, v, e in ((1, "−", ERR), (3, "−", ERR))])
        self.show(c)
        self.lines(t, [("an even number of", s, self.mark("Two sign errors in the chain cancel.", AMBER, y=-.9)), ("A test of single", self.mark("Component tests: number of the remaining errors unknown", ERR, y=-1.9)), ("whether the remaining", self.mark("End-to-end test with a prediction for each axis", OKAY, y=-2.9))])

    def p_pol_5(self, t):
        p = self.axes(.3, (0, 100), "Roll rate, °/s", [0, .1, .2, .3], [0, 25, 50, 75, 100])
        g = self.g = self.right(bullet("Correct sign: disturbance decays", OKAY, mark=OKAY), bullet("Wrong sign: rate doubles in less than 0.1 s", ERR, mark=ERR), callout("No pilot can react in time.", ERR), callout("Effective barrier: shutdown at the tilt limit", AMBER))
        k = WRONG < 100
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("with the correct and", p.line(_t, np.clip(GOOD, 0, 100), OKAY), g[0]), ("with the wrong sign, after", p.line(_t[k], WRONG[k], ERR)), ("the rate doubles", g[1])])

    def p_pol_6(self, t):
        self.lines(t, [("a pilot can't", self.g[2]), ("The shutdown at the", self.g[3])])

    def p_pol_7(self, t):
        tab = self.table(["", "Correct propeller", "Wrong type"], [["Direction of the motor", "correct", "correct"], ["Direction of the thrust", "upwards", "downwards"], ["Test without propellers", "passed", "passed, error not detected"]], dy=.95, size=28)
        for r in tab.r[1:]:
            r[2].set_color(ERR)
        self.show([tab.head])
        self.lines(t, [("the motor turns", tab.r[0]), ("the thrust points", tab.r[1], tab.r[2]), ("each propeller is inspected", self.mark("Before the first run: type of each propeller compared with the direction", OKAY, y=-2.2))])

    def p_pol_8(self, t):
        self.results(t, ("The numbering", "Numbering, direction of rotation, polarity of the complete chain", CYAN), ("are verified without", "Verified without propellers, with a written prediction", CYAN), ("The type of each", "Type of each propeller inspected", AMBER), title="Polarity")

    # -- 3 identification ----------------------------------------------------------------------------------------------
    def p_idn_1(self, t):
        g = self.right(bullet("Steel rod, diameter 3 mm, along the longitudinal axis"), bullet("Two small ball bearings"), bullet("Roll free", OKAY, mark=OKAY), bullet("All other motions blocked", DIM))
        self.show([hinge((-3.6, .9), 12, 1.2)])
        self.lines(t, [("A steel rod", g[0]), ("in two small ball", g[1]), ("Only roll is", g[2]), ("All other motions", g[3])])

    def p_idn_2(self, t):
        g = self.right(callout("Propellers mounted for the first time", ERR), bullet("Stand screwed or clamped to a heavy base"), bullet("Eye protection"), bullet("Nobody in the plane or within reach of the propellers"))
        zone = Polygon([-6.7, 1.45, 0], [-.4, 1.45, 0], [-.4, .75, 0], [-6.7, .75, 0], stroke_color=ERR, stroke_width=3, fill_color=ERR, fill_opacity=.18)
        self.show([hinge((-3.6, .9), 0, 1.2), g[1]])
        self.lines(t, [("the propellers are mounted", g[0]), ("Eye protection is", g[2]), ("in the plane of", g[3], zone)])

    def p_idn_3(self, t):
        c = self.chain([("Motor", "first-order lag"), ("Inertia", "torque / inertia"), ("Integration", "roll rate")], 1.4, x0=-4.9, h=1.2, gap=1.1, colors={0: AMBER, 1: CYAN})
        i = VGroup(label("Torque\ncommand", INK, 24).move_to([-6.0, 2.05, 0]), arrow2([CX0, 1.4, 0], [-4.95, 1.4, 0], DIM, 4))
        g = self.ledger((CX0, CX1, CY0, -.2), eq(r"\tau_\mathrm m\,\dot T = T_\mathrm{cmd} - T, \qquad J_x\,\dot p = T", size=46), callout("Unknown parameters: inertia and time constant of the motor", AMBER), gap=.5)
        self.show([])
        self.lines(t, [("The torque command passes", i, c[0]), ("accelerates the inertia", c[1]), ("gives the roll rate", c[2], g[0]), ("The two unknown", g[1])])

    def p_idn_4(self, t):
        x = np.linspace(0, .2, 200)
        r = np.degrees(1e-3 / J) * (x - TM * (1 - np.exp(-x / TM)))
        p = self.axes(.2, (0, 400), "Roll rate, °/s", [0, .05, .1, .15, .2], [0, 100, 200, 300, 400])
        g = self.right(eq(r"\dot p = \frac{T}{J_x}", size=44, color=CYAN, cap="Slope after the transient"), eq(r"\Delta t = \tau_\mathrm m", size=44, color=AMBER, cap="Delay of the asymptote"))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("the rate is recorded", p.line(x, r, INK)), ("the slope of the rate", p.line([TM, .2], [0, np.degrees(1e-3 / J) * (.2 - TM)], CYAN, dash=True), g[0]), ("The delay at the", p.dots([TM], [0], AMBER, .09), p.tag("30 ms", .045, 18, AMBER, RIGHT), g[1])])

    def doublet(self):
        """Torque, rate and angle of an ideal doublet in one plot, each scaled to its own unit."""
        s = np.linspace(0, .3, 301)
        w = np.degrees(1e-3 / J) * np.clip(np.where(s < .1, s, .2 - s), 0, None)
        th = np.cumsum(w) * (s[1] - s[0])
        p = self.axes(.3, (-1.5, 2.5), "Torque, rate, angle, scaled", [0, .1, .2, .3], [-1, 0, 1, 2])
        return p, p.line([0, 0, .1, .1, .2, .2, .3], [0, 1, 1, -1, -1, 0, 0], AMBER), p.line(s, w / 100, CYAN), p.line(s, th / 10, OKAY)

    def p_idn_5(self, t):
        p, a, b, c = self.doublet()
        g = self.right(bullet("Single step: vehicle against the stop", ERR, 25, ERR), bullet("Torque of the doublet, mN m: two pulses, same duration", AMBER, 25, AMBER), bullet("Rate, 100 °/s: returns to zero", CYAN, 25, CYAN), bullet("Angle, 10°: limited change", OKAY, 25, OKAY))
        self.show([p, g[0]])
        self.lines(t, [("a doublet, which is", a, g[1]), ("the rate returns", b, g[2]), ("the angle has changed", c, g[3])])

    def p_idn_6(self, t):
        self.g = g = self.right(eq(r"p_\mathrm{max} = \frac{T\,\tau}{J_x}", size=42, color=CYAN, cap="Linear increase, first pulse"), eq(r"\varphi = \tfrac12\,(2\tau)\,p_\mathrm{max} = p_\mathrm{max}\,\tau", size=38, color=OKAY, cap="Area of the triangle"), gap=.55)
        self.show(self.doublet())
        self.lines(t, [("its maximum is", g[0]), ("the final angle is", g[1])])

    def p_idn_7(self, t):
        g = self.right(bullet("Inertia 3 · 10⁻⁵ kg m²"), bullet("Torque 10⁻³ N m, pulses of 0.1 s", AMBER, mark=AMBER), eq(r"p_\mathrm{max} = 191\ \tfrac{^\circ}{\mathrm s}", size=40, color=CYAN), eq(r"\varphi = 19^\circ", size=40, color=OKAY), callout("Travel of the stand larger than 19°", ERR), gap=.42)
        self.show(self.doublet())
        self.lines(t, [("the inertia is", g[0]), ("the torque is", g[1]), ("one hundred and ninety", g[2]), ("nineteen degrees", g[3]), ("The travel of the", g[4])])

    def p_idn_8(self, t):
        tab = self.table(["Element during the test", "Setting", "Reason"], [["Proportional rate loop", "active, low gain", "no slow drift against the stop"], ["Integral part", "off", "would counteract the excitation"], ["Input of the identification", "motor commands from the log", "feedback included in the data"]], dy=1.0, size=27)
        self.show([tab.head])
        self.lines(t, [("low proportional gain", tab.r[0]), ("The integral part", tab.r[1]), ("The identification uses", tab.r[2])])

    def p_idn_9(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), bullet("Inertia of the rod"), eq(r"J_\mathrm{stand} = J_x + J_\mathrm{rod} + m\,d^2", size=44, color=AMBER, cap="Parallel axis theorem, distance d between the hinge and the centre of mass"), bullet("Gravity acts as a spring if the hinge isn't at the centre of mass"), callout("After the correction: the measured value has priority.", OKAY), gap=.5)
        self.show([])
        self.lines(t, [("The rod adds", g[0]), ("the parallel axis", g[1]), ("gravity acts as", g[2]), ("the measured value has", g[3])])

    def p_idn_10(self, t):
        self.results(t, ("A doublet with", "Doublet with a known torque: inertia and motor lag", CYAN), ("The amplitude is", "Amplitude limited by the travel of the stand", AMBER), ("the effects of", "Effects of the stand corrected", CYAN), title="Identification")

    # -- 4 rate loop ---------------------------------------------------------------------------------------------------
    def cascade(self):
        a, b, c = node("Attitude loop", 3.0, 1.1, DIM, "outer loop", at=(-3.9, 1.2)), node("Rate loop", 3.0, 1.1, CYAN, "inner loop", at=(.5, 1.2)), node("Vehicle", 2.6, 1.1, DIM, at=(5.0, 1.2))
        f1 = VGroup(Line([6.55, 1.2, 0], [6.55, -.1, 0], color=DIM, stroke_width=3), Line([6.3, 1.2, 0], [6.55, 1.2, 0], color=DIM, stroke_width=3), Line([6.55, -.1, 0], [.5, -.1, 0], color=DIM, stroke_width=3), arrow2([.5, -.1, 0], [.5, .62, 0], DIM, 3))
        f2 = VGroup(Line([6.55, -.1, 0], [6.55, -.9, 0], color=DIM, stroke_width=3), Line([6.55, -.9, 0], [-3.9, -.9, 0], color=DIM, stroke_width=3), arrow2([-3.9, -.9, 0], [-3.9, .62, 0], DIM, 3))
        s = VGroup(label("rate command", DIM, 22).move_to([-1.65, 2.1, 0]), label("rate", DIM, 22).move_to([3.5, .15, 0]), label("attitude", DIM, 22).move_to([-1.0, -.65, 0]))
        return a, b, c, f1, f2, s

    def p_rat_1(self, t):
        a, b, c, f1, f2, s = self.cascade()
        self.show([c])
        self.lines(t, [("The inner loop controls", b, link(b, c), f1, s[1]), ("the outer loop gives", a, link(a, b), f2, s[0], s[2]), ("is tuned first", self.mark("Order: inner loop first, the outer loop relies on it", AMBER, y=-2.2))])

    def step(self, f, c, p, T=.4, **k):
        x, y = rate_loop(f * J, lambda s: 100., T, **k)
        return p.line(x, y, c)

    def p_rat_2(self, t):
        p = self.axes(.4, (0, 140), "Roll rate, °/s", [0, .1, .2, .3, .4], [0, 50, 100])
        self.g = g = self.right(bullet("Start: half of the designed gain", CYAN, mark=CYAN), bullet("Steps of 20 to 30 %", OKAY, mark=OKAY), bullet("Final adjustment: 5 to 10 %", AMBER, mark=AMBER), callout("The analysis is valid for the model.", INK), gap=.45)
        self.p = p
        self.show([p, self.simulated((.8, 2.55)), p.line([0, .4], [100, 100], DIM, dash=True)])
        self.lines(t, [("half of the designed", self.step(7, CYAN, p), g[0]), ("twenty to thirty", self.step(9, OKAY, p), self.step(11.5, OKAY, p), g[1]), ("five to ten", self.step(14, AMBER, p), g[2])])

    def p_rat_3(self, t):
        t.at("the analysis is valid", self.g[3])

    def p_rat_4(self, t):
        p = self.axes(.6, (-120, 320), "Roll rate, °/s", [0, .2, .4, .6], [-100, 0, 100, 200, 300])
        g = self.right(bullet("Too low: slow response", CYAN, mark=CYAN), bullet("Too high: growing oscillation, possible damage", ERR, mark=ERR), callout("From below: the limit is reached with a warning.", OKAY))
        x, y = rate_loop(103 * J, lambda s: 100., .6, delay=.012)
        n = np.argmax((y > 320) | (y < -120)) or len(y)
        self.show([p, self.simulated((.8, 2.55)), p.line([0, .6], [100, 100], DIM, dash=True)])
        self.lines(t, [("too low gives", self.step(4, CYAN, p, .6), g[0]), ("too high gives", p.line(x[:n], y[:n], ERR), g[1]), ("The approach from below", g[2])])

    def p_rat_5(self, t):
        w = np.linspace(0, 40, 100)
        p = self.axes(40, (0, 70), "Lost phase margin, °", [0, 10, 20, 30, 40], [0, 20, 40, 60], xname="Crossover frequency, rad/s")
        g = self.right(eq(r"\Delta\varphi = \arctan(\omega\,\tau_\mathrm m)", size=40, color=CYAN, cap="Motor lag, 30 ms"), eq(r"\Delta\varphi = \omega\,t_\mathrm d", size=40, color=AMBER, cap="Additional delay, 5 ms"), callout("At 20 rad/s: 31° and 6°", ERR))
        a, b = np.degrees(np.arctan(w * TM)), np.degrees(w * .005)
        self.show([p])
        self.lines(t, [("a phase equal to", p.line(w, a, CYAN), g[0]), ("thirty one degrees", p.dots([20], [31], CYAN, .09), p.tag("31°", 20, 31, CYAN, DOWN + RIGHT)), ("An additional delay", p.line(w, a + b, AMBER), g[1]), ("almost six degrees", p.dots([20], [36.7], AMBER, .09), g[2])])

    def p_rat_6(self, t):
        x, y = rate_loop(14 * J, lambda s: 100. if s < .15 else (-100. if s < .3 else 0.), .5)
        p = self.axes(.5, (-150, 150), "Roll rate, °/s", [0, .1, .2, .3, .4, .5], [-100, 0, 100])
        g = self.right(bullet("Command: ±100 °/s, at most 0.15 s each", DIM), bullet("Response, simulated", CYAN, mark=CYAN), eq(r"100\ \tfrac{^\circ}{\mathrm s}\cdot 0.15\ \mathrm s = 15^\circ", size=38, color=AMBER, cap="Largest angle"), bullet("Travel of the stand and tilt limit checked first"), gap=.42)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("one hundred degrees per", p.line([0, 0, .15, .15, .3, .3, .5], [0, 100, 100, -100, -100, 0, 0], DIM, dash=True), g[0], p.line(x, y, CYAN), g[1]), ("at most fifteen degrees", g[2]), ("The stand has to", g[3])])

    def p_rat_7(self, t):
        tab = self.table(["Observation", "Action"], [["Simulation and measurement agree", "next step of the gain"], ["Simulation and measurement diverge", "tuning stops at this gain"]], dy=1.05, size=29, colors={1: ERR})
        self.show([tab.head])
        self.lines(t, [("As long as both", tab.r[0]), ("If they diverge", tab.r[1]), ("the limit of the model", self.mark("Limit of the model, not only of the controller", AMBER, y=-1.7))])

    def p_rat_8(self, t):
        c = self.chain(["Measurement noise", "Rate loop, gain too high", "Fast motor commands"], 1.4, h=1.15, gap=1.0, colors={1: ERR})
        g = self.ledger((CX0, CX1, CY0, .1), bullet("Rough sound of the motors", ERR, mark=ERR), bullet("Motors hot after a short run", ERR, mark=ERR), callout("Motors stopped, gain reduced", OKAY), gap=.45)
        self.show([])
        self.lines(t, [("a rough sound", g[0]), ("they're hot after", g[1]), ("fast oscillations of", c[2], c[1]), ("amplified measurement noise", c[0]), ("The motors are stopped", g[2])])

    def p_rat_9(self, t):
        self.results(t, ("The inner loop", "Inner loop first", CYAN), ("The gain starts", "From half of the design gain, small steps, each compared with the simulation", CYAN), ("The motor lag", "Bandwidth limited by the motor lag and the delays", AMBER), title="Rate loop")

    # -- 5 attitude loop -----------------------------------------------------------------------------------------------
    def p_att_1(self, t):
        cmd = lambda s: 10. if s < 1 else (-10. if s < 2 else (20. if s < 3 else 0.))  # noqa: E731
        x, y = att_loop(14 * J, 4.5, cmd, 4.0)
        p = self.axes(4, (-25, 25), "Roll angle, °", [0, 1, 2, 3, 4], [-20, -10, 0, 10, 20])
        g = self.right(bullet("Command: steps of 10° and 20°", DIM), bullet("Response, simulated", CYAN, mark=CYAN), bullet("Rise time, overshoot, settling time compared with the simulation"))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("ten and twenty degrees", p.line([0, 0, 1, 1, 2, 2, 3, 3, 4], [0, 10, 10, -10, -10, 20, 20, 0, 0], DIM, dash=True), g[0], p.line(x, y, CYAN), g[1]), ("The rise time", g[2])])

    def p_att_2(self, t):
        x, y = att_loop(14 * J, 4.5, lambda s: 0., 2.0, dist=lambda s: 1.5e-3 if .3 < s < .4 else 0.)
        p = self.axes(2, (-5, 25), "Roll angle, °", [0, .5, 1, 1.5, 2], [0, 10, 20])
        g = self.right(bullet("Wooden stick, from outside the plane of the propellers", ERR, mark=ERR), bullet("Return to the command without a sustained oscillation", OKAY, mark=OKAY))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("pushed with a wooden", g[0], p.line([.3, .3], [-5, 25], AMBER, dash=True), p.tag("push", .36, 22, AMBER, RIGHT)), ("The vehicle has to", p.line(x, y, CYAN), g[1])])

    def p_att_3(self, t):
        m = VGroup(Rectangle(width=.42, height=.42, stroke_color=AMBER, stroke_width=3, fill_color=AMBER, fill_opacity=.4).move_to([-1.55, 1.65, 0]), label("2 g", AMBER, 24).move_to([-1.0, 1.95, 0]))
        d = VGroup(Line([-3.7, 2.35, 0], [-1.55, 2.35, 0], color=AMBER, stroke_width=3), label("4 cm", AMBER, 23).move_to([-2.65, 2.6, 0]))
        g = self.right(bullet("Motors disarmed: mass clamped to one arm", ERR, mark=ERR), bullet("Motors armed, command 0°"), callout("Constant torque about the roll axis", AMBER))
        self.show([hinge((-3.7, 1.0), 0, 1.15)])
        self.lines(t, [("a small known mass", m, d, g[0]), ("The motors are then", g[1]), ("The mass produces", g[2])])

    def offset(self):
        p = self.axes(3, (-8, 4), "Roll angle, °", [0, 1, 2, 3], [-8, -4, 0, 4])
        kr, ka = .0009, .01 / .0009
        s = lambda v: OFFSET * -1 if v > .3 else 0.  # noqa: E731
        return p, att_loop(kr, ka, lambda v: 0., 3.0, dist=s), att_loop(kr, ka, lambda v: 0., 3.0, dist=s, ki=3 * ka)

    def p_att_4(self, t):
        p, (x, a), (_, self.b) = self.offset()
        self.p = p
        self.x = x
        assert abs(a[-1] + 4.5) < .1 and abs(self.b[-1]) < .1
        self.g = g = self.right(eq(r"k\,\Delta\varphi = T_\mathrm d", size=42, cap="Equilibrium without integral part"), eq(r"T_\mathrm d = m\,g\,l = 8\cdot10^{-4}\ \mathrm{N\,m}", size=34), eq(r"\Delta\varphi = \frac{T_\mathrm d}{k} = 4.5^\circ", size=40, color=ERR, cap="k = 0.01 N m / rad"), gap=.45)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("a remaining error", p.line(x, a, ERR), p.tag("without integral part", 2.0, a[-1], ERR, DOWN)), ("the stiffness multiplied by", g[0]), ("A mass of two", g[1]), ("four and a half", g[2])])

    def p_att_5(self, t):
        p = self.p
        k = callout("Remaining error: limit or reset of the integrator", AMBER, 24)(5.15).move_to([1.6, -2.6, 0], aligned_edge=LEFT)
        self.lines(t, [("the error returns to", p.line(self.x, self.b, OKAY), p.tag("with integral part", 2.2, 0, OKAY, UP)), ("If an error remains", k)])

    def p_att_6(self, t):
        a, b = self.two(("Vehicle", "Battery not centred"), ("Satellite", "Solar pressure", "Offset of the centre of mass"))
        self.show([])
        self.lines(t, [("a battery that", a[0], a[1]), ("the solar pressure", b[0], b[1]), ("an offset of the", b[2]), ("the integral part of", self.mark("Constant disturbance torque: absorbed by the integral part", OKAY, y=-1.6))])

    def p_att_7(self, t):
        self.results(t, ("Attitude steps show", "Attitude steps: dynamics", CYAN), ("a push shows", "Push: disturbance rejection", CYAN), ("an offset mass", "Offset mass: integral action, steady-state error zero", OKAY), title="Attitude loop")

    # -- 6 ball joint --------------------------------------------------------------------------------------------------
    def p_bal_1(self, t):
        g = self.right(bullet("Ball joint, diameter 5 mm, on a post"), bullet("Below the centre of mass", AMBER, mark=AMBER), bullet("All three rotations free, tilt limited"), callout("Satellite: air bearing"))
        self.show([ballstand((-3.6, .5), 0, 1.25)])
        self.lines(t, [("a ball joint with", g[0]), ("below the centre", g[1]), ("All three rotations", g[2]), ("an air bearing", g[3])])

    def p_bal_2(self, t):
        o = np.array([-3.6, -.6, 0])
        a = np.radians(20)
        c = o + 2.3 * np.array([np.sin(a), np.cos(a), 0])
        self.v = v = VGroup(Dot(o, .12, color=AMBER), Line(o, c, color=DIM, stroke_width=4), Dot(c, .13, color=CYAN), arrow2(c, c + [0, -1.9, 0], ERR, 6), Line(o, o + [0, 2.6, 0], color=FAINT, stroke_width=3))
        n = VGroup(label("pivot", AMBER, 23).move_to([-4.3, -.6, 0]), label("centre of mass", CYAN, 23).move_to([-1.5, 1.75, 0]), label("weight", ERR, 23).move_to([-2.1, -.2, 0]), label("d", INK, 25).move_to([-3.55, .9, 0]))
        self.show([v[4], v[0], n[0]])
        self.lines(t, [("The pivot isn't", v[1], v[2], n[1], n[3]), ("gravity acts on", v[3], n[2])])

    def p_bal_3(self, t):
        g = self.g = self.right(bullet("Pivot below: torque in the direction of the tilt, destabilising", ERR, 25, ERR), bullet("Pivot above: torque against the tilt, controller seems better", AMBER, 25, AMBER), bullet("Free flight: no such torque", OKAY, 25, OKAY))
        self.lines(t, [("The torque acts in", g[0]), ("If the pivot were", g[1]), ("In free flight", g[2])])

    def p_bal_4(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"T_\mathrm g = m\,g\,d\,\sin 20^\circ = 8\cdot10^{-4}\ \mathrm{N\,m}", size=42, cap="Example: 50 g, d = 5 mm"), eq(r"J\,\ddot\varphi = m\,g\,d\;\varphi \quad\Rightarrow\quad \varphi(t) = \varphi_0\,\cosh(t/\tau)", size=42, cap="Small angles, no control, initial tilt at rest"), eq(r"\tau = \sqrt{\frac{J}{m\,g\,d}} = 0.11\ \mathrm s", size=42, color=ERR), callout("Control loops faster than this time constant", AMBER), gap=.36)
        self.show([])
        self.lines(t, [("a distance of five", g[0]), ("the inertia multiplied by", g[1]), ("a time constant of", g[2]), ("The control loops have", g[3])])

    def p_bal_5(self, t):
        tab = self.table(["Model", "Gravity torque", "Use"], [["Test stand", "m g d sin φ, distance measured", "comparison with the log"], ["Free flight", "0", "design of the gains"]], dy=1.0, size=28)
        self.show([tab.head])
        self.lines(t, [("the torque is added", tab.r[0]), ("If the gains are", self.mark("Tuning without this term: controller optimised for the stand", ERR, y=-1.5)), ("for the flight, the", tab.r[1])])

    def p_bal_6(self, t):
        c = self.chain([("Command", "large tilt and yaw step"), ("Allocation", "yaw reduced first"), ("Motors", "commands within the limits")], 1.3, h=1.25, gap=.9, colors={1: CYAN})
        self.show([])
        self.lines(t, [("A large tilt", c[0]), ("yaw is reduced first", c[1]), ("the direction of the thrust", self.mark("Roll and pitch determine the direction of the thrust.", CYAN, y=-.6)), ("no motor command may", c[2], self.mark("Evidence in the log: priority and limits", OKAY, y=-1.7))])

    def p_bal_7(self, t):
        a = np.radians(170)
        o = np.array([-3.6, -.2, 0])
        v = VGroup(Circle(1.9, stroke_color=FAINT, stroke_width=3).move_to(o), arrow2(o, o + [0, 1.9, 0], INK, 5), arrow2(o, o + 1.9 * np.array([np.sin(a), np.cos(a), 0]), AMBER, 5))
        s, l = Arc(2.2, PI / 2, -a, arc_center=o, color=OKAY, stroke_width=5), Arc(1.45, PI / 2, 2 * PI - a, arc_center=o, color=ERR, stroke_width=3.5)  # noqa: E741
        g = self.right(bullet("Yaw command close to 180°", AMBER, mark=AMBER), bullet("Shorter path: 170°", OKAY, mark=OKAY), bullet("Longer path: 190°", ERR, mark=ERR), callout("No switching between the two directions"))
        self.show([v[0], v[1]])
        self.lines(t, [("a yaw angle close", v[2], g[0]), ("take the shorter path", s, g[1], l, g[2]), ("it must not switch", g[3])])

    def p_bal_8(self, t):
        self.results(t, ("all axes are", "All axes active", CYAN), ("a gravity torque that", "Gravity torque of the pivot offset: part of the model", AMBER), ("The priority of", "Priority of the allocation and shortest path tested", CYAN), title="Ball-joint stand")

    # -- 7 comparison --------------------------------------------------------------------------------------------------
    def p_cmp_1(self, t):
        x, y = rate_loop(14 * J, lambda s: 100., .4)
        a, b = rate_loop(14 * J, lambda s: 100., .4, tm=.04, delay=.004)
        p = self.axes(.4, (0, 160), "Roll rate, °/s", [0, .1, .2, .3, .4], [0, 50, 100, 150])
        self.g = g = self.right(bullet("Simulation, model before the update", CYAN, 25, CYAN), bullet("Measurement (here: simulated with other parameters)", AMBER, 25, AMBER), callout("Difference above 20 %: explanation required", ERR, 24))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("the measurement and", p.line(a, b, AMBER), g[1]), ("the simulation are", p.line(x, y, CYAN), g[0])])

    def p_cmp_2(self, t):
        t.at("more than twenty", self.g[2])

    def p_cmp_3(self, t):
        tab = self.table(["Parameter", "Signature in the step response"], [["Delay", "curve shifted, slope unchanged"], ["Inertia larger", "slope lower from the beginning"], ["Motor lag larger", "start rounded, overshoot larger"], ["Thrust per command lower", "same effect as a lower gain"]], dy=.9, size=28)
        self.show([tab.head])
        self.lines(t, [("A delay shifts", tab.r[0]), ("A larger inertia", tab.r[1]), ("A larger motor lag", tab.r[2]), ("A lower thrust", tab.r[3])])

    def p_cmp_4(self, t):
        v = np.linspace(3.3, 4.2, 50)
        p = Plot((CX0, 1.0, CY0, 2.6), (3.3, 4.3), (50, 105), "Cell voltage, V", "Relative thrust, %", [3.3, 3.5, 3.7, 3.9, 4.1, 4.3], [60, 70, 80, 90, 100], fx=lambda q: f"{q:g}")
        g = self.right(eq(r"\frac{F}{F_0} \approx \left(\frac{U}{U_0}\right)^2", size=42), eq(r"\left(\tfrac{3.5}{4.2}\right)^2 = 0.69", size=42, color=ERR, cap="Thrust and loop gain"), callout("Battery voltage in every log", AMBER))
        self.show([p])
        self.lines(t, [("the thrust increases", p.line(v, 100 * (v / 4.2) ** 2, CYAN), g[0]), ("four point two to", p.dots([4.2, 3.5], [100, 69.4], ERR, .09), p.tag("69 %", 3.5, 69.4, ERR, UP + LEFT), g[1]), ("The voltage is therefore", g[2])])

    def p_cmp_5(self, t):
        c = self.c = self.chain(["Cause identified", "Parameter of the model updated", "Comparison repeated", "Independent manoeuvre"], 1.3, h=1.25, gap=.7, colors={1: CYAN, 3: OKAY})
        self.show([c[0]])
        self.lines(t, [("updated in the simulation", c[1]), ("The comparison is then", c[2]), ("wasn't used for", c[3]), ("the model is validated", self.mark("Prediction confirmed: model validated in this range", OKAY, y=-.6))])

    def p_cmp_6(self, t):
        t.at("without a physical reason", self.mark("Parameter without a physical reason: compensation of an unknown error", ERR, y=-1.7))

    def p_cmp_7(self, t):
        self.results(t, ("Every difference above", "Every difference above 20 % explained, model corrected", CYAN), ("it's validated with", "Validation with an independent manoeuvre", CYAN), ("After this step", "The simulation supports decisions for the flight.", OKAY), title="Comparison with the simulation")

    # -- 8 tether ------------------------------------------------------------------------------------------------------
    def p_tet_1(self, t):
        g = self.right(bullet("Attitude: controller", CYAN, mark=CYAN), bullet("Thrust: pilot", AMBER, mark=AMBER), bullet("Range: thin string to a heavy object"))
        self.show([ground(CX0, .6, -2.6), tether((-3.4, .6), -2.6, 1.1)])
        self.lines(t, [("the attitude controller", g[0]), ("the pilot controls", g[1]), ("A thin string", g[2])])

    def p_tet_2(self, t):
        d = quad_side((-3.4, -1.0), 1.2)
        fl = VGroup(*[arrow2([x, -1.35, 0], [x, -2.1, 0], CYAN, 4) for x in (-5.1, -4.4, -2.4, -1.7)], *[arrow2([x, -2.35, 0], [x + .9 * s, -2.35, 0], CYAN, 4) for x, s in ((-5.1, -1), (-1.7, 1))])
        g = self.right(bullet("Airflow deflected, lift changes"), bullet("Difficult to model, in particular for several rotors", ERR, mark=ERR), bullet("Helpful or disturbing, depending on the situation"))
        self.show([ground(CX0, .6, -2.6), d])
        self.lines(t, [("the airflow of the", fl, g[0]), ("difficult to model", g[1]), ("helpful or disturbing", g[2])])

    def p_tet_3(self, t):
        p = self.axes(3, (0, .7), "Height, m", [0, 1, 2, 3], [0, .25, .5])
        x = np.linspace(0, 3, 100)
        y = .5 * (1 - np.exp(-2.6 * np.clip(x - .3, 0, None) ** 1.4))
        z = Polygon(*p.at([0, 3, 3, 0], [0, 0, .1, .1]), stroke_width=0, fill_color=ERR, fill_opacity=.25)
        g = self.right(head("Ingenuity"), bullet("Fixed thrust command in the first centimetres, rates controlled only"), head("Tethered hover"), bullet("Clear command, height about 0.5 m", OKAY, mark=OKAY), bullet("No stop close to the floor", ERR, mark=ERR), gap=.4)
        self.show([p, self.simulated((.8, 2.55), "schematic")])
        self.lines(t, [("a fixed thrust command", z, g[0], g[1]), ("leaves the ground", p.line(x, y, CYAN), g[2]), ("about half a metre", g[3]), ("without a stop", g[4])])

    def p_tet_4(self, t):
        x = np.linspace(0, 3, 60)
        p = self.axes(3, (0, 1), "Lateral distance, m", [0, 1, 2, 3], [0, .25, .5, .75, 1])
        g = self.right(eq(r"a = g\,\sin 1^\circ = 0.17\ \tfrac{\mathrm m}{\mathrm s^2}", size=38), eq(r"x = \tfrac12\,a\,t^2 = 0.77\ \mathrm m", size=38, color=ERR, cap="After 3 s"), bullet("Position loop: Module 10"), bullet("Until then: pilot and tether", AMBER, mark=AMBER))
        self.show([p])
        self.lines(t, [("gives a lateral acceleration", g[0], p.line(x, .5 * G0 * np.sin(np.radians(1)) * x ** 2, ERR)), ("almost eighty", g[1], p.dots([3], [.77], ERR, .09)), ("The position loop", g[2]), ("the pilot and the", g[3])])

    def p_tet_5(self, t):
        tab = self.table(["Comparison after each flight", "Reference"], [["Measured attitude", "commanded attitude"], ["Hover thrust", "calculated value"]], dy=1.05, size=29)
        self.show([tab.head])
        self.lines(t, [("about ten seconds", self.mark("Duration of a flight: about 10 s", AMBER, y=-1.3)), ("The commanded attitude", tab.r[0]), ("the hover thrust", tab.r[1]), ("The next flight takes", self.mark("Next flight only if both comparisons are explained", OKAY, y=-2.4))])

    def p_tet_6(self, t):
        self.results(t, ("verifies the attitude", "Attitude control verified without the stand", CYAN), ("The ground effect", "Ground effect passed quickly, short flight", CYAN), ("a lateral drift", "Lateral drift expected", AMBER), title="Hover on a tether")

    # -- summary -------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.tab = tab = self.table(["Test", "Result"], [["Commissioning without propellers", "electrical system, shutdown, polarity"], ["Hinge stand", "inertia, motor lag, gains, integral part"], ["Ball-joint stand", "coupling, allocation, gravity torque of the stand"], ["Comparison with the simulation", "updated and validated model"], ["Hover on a tether", "attitude control without the stand"]], dy=.8, size=27)
        self.show([tab.head])
        self.lines(t, [("The commissioning without", tab.r[0]), ("The hinge stand", tab.r[1])])

    def p_recap_2(self, t):
        t.at("The ball joint adds", self.tab.r[2])

    def p_recap_3(self, t):
        self.lines(t, [("the updated model", self.tab.r[3], self.tab.r[4]), ("the basis for the decision", self.mark("Updated model: basis for the decision about the first flight", OKAY, y=-2.8))])

    def p_recap_4(self, t):
        self.g = g = self.ledger((-5.8, 5.8, CY0, 2.2), head("Lab in Module 7"), bullet("3 to 5 sessions of 2 to 3 hours"), bullet("Report: parameters before and after the update, diagrams, open issues"), bullet("The open issues determine whether the hover on a tether may begin"), callout("Next video: altitude control and landing"), gap=.45)
        self.show([g[0]])
        self.lines(t, [("three to five sessions", g[1]), ("a short report", g[2]), ("This list determines", g[3])])

    def p_recap_5(self, t):
        t.at("The next video", self.g[4])
