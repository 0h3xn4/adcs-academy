"""h01.L9 Autonomous hover: the slides (script: L9_autonomous_hover.script.md).

Curves that look like measurements are simulated here and marked. Flight code, gains and the statistics formula of Module 10 aren't shown:
they are the learner's work. Sources: L9_autonomous_hover.sources.md."""

from adcs_academy.lecture_hardware import *  # noqa: F403

G0, J, TM = 9.81, 3e-5, .03


def rate_loop(kp, delay, T=.6, dt=5e-4):
    """The step response of a rate loop (100 deg/s) with a pure delay in the loop."""
    n, d = int(T / dt), int(delay / dt)
    p, m, out, u = 0., 0., np.zeros(n), np.zeros(n)
    for i in range(n):
        u[i] = kp * (100. - p)
        m += dt / TM * ((u[i - d] if i >= d else 0.) - m)
        p += dt * m / J
        out[i] = p
    return np.arange(n) * dt, out


def altitude(mass=1., lag=.05, noise=0., T=8., dt=.002):
    """Take-off to 0.8 m along a smooth reference: (time, reference, altitude)."""
    rng = np.random.default_rng(3)
    r1 = r2 = h = v = z = 0.
    f, w, out = G0, 0., []
    for i in range(int(T / dt)):
        t = i * dt
        s = np.clip((t - .5) / 2.5, 0, 1)
        r = .8 * (10 * s ** 3 - 15 * s ** 4 + 6 * s ** 5)
        z += (r - h) * dt
        vr, ar, r2, r1 = (r - r1) / dt, (r - 2 * r1 + r2) / dt ** 2, r1, r
        w += dt / .4 * (-w) + noise * np.sqrt(dt) * rng.standard_normal()
        f += dt / lag * (max(0, G0 + ar + 9 * (r - h) + 6 * (vr - v) + 6 * z) / mass - f)
        a = f - G0 + w
        v += a * dt
        h += v * dt
        if h < 0:
            h = v = 0.
        out.append((t, r, h))
    return np.array(out).T


SIM, FLY = altitude(), altitude(1.06, .08, .35)
assert max(abs(SIM[1] - SIM[2])) < .05  # the tracking error stays small
# the numbers that the voice says
assert round(np.sqrt(2 * .8 / G0), 1) == .4 and round(np.sqrt(2 * G0 * .8)) == 4 and (6 * 60 + 46 - 3 * 60 - 34) / 60 > 3
assert round(40 * 10 / 115200 * 1e3, 1) == 3.5 and round(np.degrees(20 * .007)) == 8
assert round(1 - (6 / 7) ** 2, 2) == .27 and round(100 * (7 / 6 - 1)) == 17
assert round(np.degrees(.1 / .8)) == 7 and round(100 * .01 * 30) == 30 and round(.55 ** 5, 2) == .05


class Lecture(HardwareProLecture):

    def mark(self, s, color=CYAN, y=-2.6, size=26):
        return callout(s, color, size)(13.5).move_to([0, y, 0])

    def right(self, *items, gap=.5, x=1.6):
        return self.ledger((x, CX1, CY0, 2.2), *items, gap=gap)

    def axes(self, xr, yr, xname, yname, xt, yt, box=(CX0, 1.0, CY0, 2.6)):
        return Plot(box, xr, yr, xname, yname, xt, yt, fx=lambda v: f"{v:g}", fy=lambda v: f"{v:g}")

    # -- introduction ------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        d = VGroup(ground(.8, CX1, -2.5), quad_side((3.8, 1.0), .95, sensor=True), Line([1.4, -2.4, 0], [1.4, 1.0, 0], color=DIM, stroke_width=3), arrow2([1.4, -2.4, 0], [1.4, 1.0, 0], DIM, 3), Line([1.4, 1.0, 0], [2.0, 1.0, 0], color=DIM, stroke_width=3), arrow2([6.2, 1.0, 0], [6.2, -2.4, 0], DIM, 3))
        r = self.cover(9, d, "Test of the flight code on the target", "Take-off, hover, landing without a pilot", "Estimator, controller and guidance together")
        self.lines(t, [("the test of the flight", r[0]), ("a take off", r[1]), ("The estimator, the controller", r[2])])

    def p_open_2(self, t):
        x, y = [0, 6, 36, 39.1], [0, 3, 3, 0]
        p = self.axes((0, 45), (0, 4), "Time, s", "Height, m", [0, 10, 20, 30, 40], [0, 1, 2, 3, 4])
        g = self.right(head("Ingenuity, 19 April 2021"), bullet("Height 3 m"), bullet("Hover 30 s"), bullet("Total 39.1 s"), callout("Data on Earth after more than 3 h: no intervention possible", AMBER))
        self.show([p, self.simulated((.8, 2.55), "schematic"), g[0]])
        self.lines(t, [("three metres", p.line(x, y, CYAN), g[1]), ("for thirty seconds", g[2]), ("thirty nine seconds", g[3]), ("more than three hours", g[4])])

    def p_open_3(self, t):
        x = np.linspace(0, .4037, 60)
        p = self.axes((0, .5), (0, 1), "Time, s", "Altitude, m", [0, .1, .2, .3, .4, .5], [0, .2, .4, .6, .8, 1])
        g = self.right(eq(r"t = \sqrt{\frac{2h}{g}} = 0.4\ \mathrm s", size=44, color=ERR, cap="Free fall from 0.8 m"), eq(r"v = \sqrt{2gh} = 4\ \tfrac{\mathrm m}{\mathrm s}", size=44, color=ERR), callout("Fault reactions: defined, implemented and tested before the flight", AMBER))
        self.show([p])
        self.lines(t, [("In a free fall", p.line(x, .8 - G0 * x ** 2 / 2, ERR)), ("four tenths of a", g[0]), ("four metres per second", g[1]), ("Every reaction to a", g[2])])

    def p_open_4(self, t):
        a, b = self.two(("Assumed", "Altitude hold and landing of video 8", "Simulation campaign of Module 10 passed"), ("Scope", "Indoors, on the tether", "Controller equations and flight code not shown"))
        self.show([a[0]])
        self.lines(t, [("the altitude hold and", a[1]), ("the simulation campaign", a[2]), ("indoors and on", b[0], b[1]), ("The equations of the", b[2])])

    def p_open_5(self, t):
        self.sections_(t, "the flight code on", "the test with hardware", "the thrust measurement", "the position from", "the modes and", "the flight sequence", "the comparison with")

    def p_open_6(self, t):
        self.objectives(t, ("state the evidence", "State the evidence required before an autonomous flight"), ("plan a test", "Plan a test with hardware in the loop, with its latency"), ("explain the error", "Explain the error sources of an optical flow sensor"), ("define the reactions", "Define the reactions to faults"), ("compare a flight", "Compare a flight with its simulation in a verifiable form"))

    # -- 1 target ------------------------------------------------------------------------------------------------------
    def p_tgt_1(self, t):
        a, b = node("Flight code in C", 3.8, 1.2, CYAN, "tested on the computer", at=(-4.6, 1.2)), node("Flight controller", 3.8, 1.2, AMBER, "bench, no propellers", at=(4.0, 1.2))
        g = self.ledger((CX0, CX1, CY0, -.1), bullet("Same compiler warnings"), bullet("Same rate as in the simulation"), gap=.4)
        self.show([])
        self.lines(t, [("The flight code has", a), ("compiled for the flight", b, link(a, b)), ("the same compiler warnings", g[0]), ("at the rate that", g[1])])

    def bar(self, y=.3):
        w = 13.0
        o = Rectangle(width=w, height=.9, stroke_color=DIM, stroke_width=3).move_to([0, y, 0])
        f = Rectangle(width=w / 2, height=.9, stroke_color=CYAN, stroke_width=3, fill_color=CYAN, fill_opacity=.3).move_to([-w / 4, y, 0])
        return o, f, label("Flight code, at most 50 %", CYAN, 25).move_to([-w / 4, y, 0]), label("Interrupts, telemetry, later changes", INK, 25).move_to([w / 4, y, 0])

    def p_tgt_2(self, t):
        o, f, a, b = self.bar()
        self.show([label("Period at 1 kHz: 1 ms", DIM, 25).move_to([-6.5, 1.2, 0], aligned_edge=LEFT)])
        self.lines(t, [("the worst case is", self.mark("Hardware timer, 60 s: the worst case counts", AMBER, y=-1.7)), ("below fifty percent", o, f, a), ("five hundred microseconds", label("500 µs", CYAN, 25).move_to([0, -.5, 0])), ("The remaining half", b)])

    def p_tgt_3(self, t):
        i = node("Recorded samples", 3.2, 1.25, DIM, "gyro, accelerometer", at=(-5.1, .5))
        a, b = node("Flight controller", 3.5, 1.1, AMBER, "over USB", at=(-.6, 1.6)), node("Python functions", 3.5, 1.1, CYAN, "computer", at=(-.6, -.6))
        c = node("Comparison", 2.9, 1.25, OKAY, at=(4.9, .5))
        self.show([])
        self.lines(t, [("Recorded samples of", i), ("sent to the flight", a, link(i, a, via=[(-3.0, .5), (-3.0, 1.6)])), ("the outputs of the", b, c, link(i, b, via=[(-3.0, .5), (-3.0, -.6)]), link(a, c, via=[(2.3, 1.6), (2.3, .5)]), link(b, c, via=[(2.3, -.6), (2.3, .5)])), ("processor in the loop", self.mark("Processor in the loop", CYAN, y=-2.3))])

    def p_tgt_4(self, t):
        self.results(t, ("uses single precision", "Processor: single precision. Python: double precision", CYAN), ("The tolerance is derived", "Tolerance derived from this fact, before the comparison", OKAY), ("A tolerance that is", "Tolerance selected after the comparison: not evidence", ERR), title="Numerical comparison")

    def p_tgt_5(self, t):
        c = self.c = self.chain([("Input", "not a number"), ("Input check", "before use"), ("Filter, controller", "integrators"), ("Motor commands", "within the limits")], 1.4, h=1.25, gap=.5, colors={0: ERR, 1: OKAY})
        self.show([])
        self.lines(t, [("on the target", c[0]), ("must remain finite", c[2][-1], c[3]), ("enters an integrator", self.mark("Invalid number in an integrator: permanent", ERR, y=-.7))])

    def p_tgt_6(self, t):
        self.lines(t, [("a check of each", self.c[1], self.c[2][:-1]), ("to skip the sample", self.mark("Reaction: sample skipped, event counted", OKAY, y=-1.8))])

    def p_tgt_7(self, t):
        self.results(t, ("The worst case", "Worst case of the execution time below half of the period", CYAN), ("The outputs agree", "Agreement with the reference, tolerance justified in advance", CYAN), ("Invalid inputs don't", "No propagation of invalid inputs to the motors", OKAY), title="Flight code on the target")

    # -- 2 hardware in the loop ------------------------------------------------------------------------------------------
    def loop(self):
        a, b = node("Computer", 4.4, 1.9, CYAN, "model of the vehicle, sensors", at=(-4.4, .9)), node("Flight controller", 4.4, 1.9, AMBER, "estimator, controller, allocation", at=(4.4, .9))
        u = VGroup(arrow2([-2.15, 1.4, 0], [2.15, 1.4, 0], CYAN, 5), label("gyro, accelerometer,", CYAN, 23).move_to([0, 2.12, 0]), label("range, flow", CYAN, 23).move_to([0, 1.75, 0]))
        d = VGroup(arrow2([2.15, .4, 0], [-2.15, .4, 0], AMBER, 5), label("4 motor commands", AMBER, 23).move_to([0, 0, 0]))
        return a, b, u, d

    def p_hil_1(self, t):
        a, b, self.u, self.d = self.loop()
        self.show([])
        self.lines(t, [("The board runs", b), ("The motors are off", self.mark("Motors off", ERR, y=-1.4)), ("only as a model", a)])

    def p_hil_2(self, t):
        self.lines(t, [("the simulated measurements", self.u), ("returns four motor", self.d), ("The model applies", self.mark("Each step: measurements, commands, next state", CYAN, y=-2.4))])

    def p_hil_3(self, t):
        tab = self.table(["Element", "Simulation on the computer", "Hardware in the loop"], [["Algorithms", "tested", "tested"], ["Processor", "computer", "flight controller"], ["Timing", "model waits", "two devices in parallel"], ["Communication", "function call", "messages"]], dy=.9, size=28)
        self.show([tab.head])
        self.lines(t, [("The algorithms were", tab.r[0]), ("the real processor", tab.r[1]), ("the real timing", tab.r[2]), ("the communication", tab.r[3])])

    def p_hil_4(self, t):
        g = self.g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"n = 40\ \text{bytes}\cdot 10\ \tfrac{\text{bits}}{\text{byte}} = 400\ \text{bits}", size=46, cap="Message with start and stop bits"), eq(r"t = \frac{400\ \text{bits}}{115\,200\ \text{bits/s}} = 3.5\ \mathrm{ms}", size=46, color=AMBER, cap="Serial line"), callout("At a loop rate of 1 kHz: 3.5 periods, in one direction only", ERR), gap=.5)
        self.show([])
        self.lines(t, [("about forty bytes", g[0]), ("one hundred fifteen thousand", g[1]), ("three and a half milliseconds", g[2])])

    def p_hil_5(self, t):
        p = self.axes((0, .6), (0, 150), "Time, s", "Roll rate, °/s", [0, .1, .2, .3, .4, .5, .6], [0, 50, 100, 150])
        (x, a), (_, b), (_, c) = rate_loop(20 * J, 0.), rate_loop(20 * J, .007), rate_loop(20 * J, .02)
        g = self.right(eq(r"\Delta\varphi = \omega\,t_\mathrm d = 20\cdot 0.007 = 8^\circ", size=35, color=ERR, cap="Phase margin, round trip 7 ms"), bullet("No delay", CYAN, mark=CYAN), bullet("Delay 7 ms", AMBER, mark=AMBER), bullet("Delay 20 ms", ERR, mark=ERR))
        self.show([p, self.simulated((.8, 2.55)), p.line([0, .6], [100, 100], DIM, dash=True)])
        self.lines(t, [("three and a half periods", p.line(x, a, CYAN), g[1]), ("a round trip of", p.line(x, b, AMBER), g[2]), ("eight degrees of", g[0]), ("The latency isn't", p.line(x, c, ERR), g[3])])

    def p_hil_6(self, t):
        a, b = self.two(("Faster connection", "Transmission time below one period", "Real time possible"), ("Protocol locked to the steps", "Model waits for the answer", "Slower than real time", "Result independent of the transmission time"))
        self.show([])
        self.lines(t, [("a faster connection", *a), ("locked to the steps", b[0]), ("waits for the answer", b[1]), ("slower than real", b[2]), ("the result doesn't", b[3])])

    def p_hil_7(self, t):
        x, w = CX0, (2.2, 5.6, 2.6)
        c = VGroup()
        for s, k, col in (("Number", w[0], AMBER), ("Measurements", w[1], CYAN), ("Checksum", w[2], AMBER)):
            c.add(VGroup(Rectangle(width=k, height=1.0, stroke_color=col, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([x + k / 2, 1.5, 0]), label(s, INK, 25).move_to([x + k / 2, 1.5, 0])))
            x += k
        g = self.ledger((CX0, CX1, CY0, .4), bullet("Sequence number: lost message", AMBER, mark=AMBER), bullet("Checksum: damaged message", AMBER, mark=AMBER), bullet("Latency of the round trip recorded for every message"), callout("No loss without an explanation", OKAY), gap=.4)
        self.show([c[1]])
        self.lines(t, [("a sequence number", c[0]), ("a checksum", c[2]), ("shows a lost message", g[0]), ("a damaged one", g[1]), ("The latency of", g[2]), ("The lab permits", g[3])])

    def p_hil_8(self, t):
        c = self.chain([("Latency measured", "hardware in the loop"), ("Added to the model", "simulation"), ("Hover, step", "same seeds"), ("Comparison", "predicted tolerance")], 1.4, h=1.25, gap=.5, colors={3: OKAY})
        self.show([c[0]])
        self.lines(t, [("added to the simulation", c[1]), ("The hover and", c[2]), ("must agree within", c[3]), ("the difference is caused", self.mark("Remaining difference: target or interface", AMBER, y=-.7))])

    def p_hil_9(self, t):
        tab = self.table(["Injected fault", "Required reaction"], [["Loss of the range sensor in flight", "gentle descent"], ["Tilt of 40°", "motors disarmed"]], dy=1.05, size=29)
        self.show([tab.head])
        self.lines(t, [("The loss of the", tab.r[0][0]), ("change to the gentle", tab.r[0][1:]), ("A tilt of forty", tab.r[1][0]), ("have to be disarmed", tab.r[1][1:]), ("With the real vehicle, these", self.mark("Not possible safely with the real vehicle", AMBER, y=-1.6))])

    def p_hil_10(self, t):
        a, b = self.two(("Verified", "Processor, timing, communication", "Fault reactions"), ("Still a model", "Dynamics, noise, aerodynamics", bullet("Thrust: largest uncertainty", ERR, mark=ERR)))
        self.show(a)
        self.lines(t, [("are still models", b[0], b[1]), ("If the simulated thrust", b[2]), ("The next stage", self.mark("Next stage: thrust measurement", CYAN, y=-1.6))])

    def p_hil_11(self, t):
        self.results(t, ("verifies the timing", "Verified: timing, communication, fault reactions on the real board", OKAY), ("The latency is", "Latency measured and included in the simulation", CYAN), ("The physical model", "Not verified: physical model", ERR), title="Hardware in the loop")

    # -- 3 thrust ------------------------------------------------------------------------------------------------------
    def p_thr_1(self, t):
        c = self.chain([("Controller", "force"), ("Inverse thrust curve", "assumption so far"), ("Motor", "command")], 1.4, h=1.25, gap=1.2, colors={1: AMBER})
        self.show([])
        self.lines(t, [("The controller computes", c[0]), ("the hardware receives", c[2][-1]), ("The relation between", c[1], c[2][:-1]), ("it's measured for", self.mark("Measured for each motor, model updated", OKAY, y=-.7))])

    def stand(self):
        """The vehicle clamped, one arm on a scale."""
        s = VGroup(Rectangle(width=2.0, height=.28, stroke_color=METAL, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([-1.75, -1.55, 0]), Rectangle(width=2.6, height=.55, stroke_color=METAL, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([-1.75, -2.0, 0]), label("scale", CYAN, 23).move_to([-1.75, -2.0, 0]))
        c = VGroup(Rectangle(width=.3, height=2.45, stroke_color=DIM, stroke_width=2.5, fill_color=STEEL, fill_opacity=1).move_to([-4.6, -1.05, 0]), Rectangle(width=.22, height=1.45, stroke_color=DIM, stroke_width=2.5, fill_color=STEEL, fill_opacity=1).move_to([-1.75, -.65, 0]))
        return VGroup(ground(CX0, .6, -2.3, False), c, quad_side((-3.2, .2), 1.25), s)

    def p_thr_2(self, t):
        g = self.right(bullet("Frame clamped, scale under the arm"), bullet("Command check without propellers first"), bullet("Nobody in the plane of the propellers", ERR, mark=ERR), bullet("Eye protection", ERR, mark=ERR))
        self.show([self.stand()])
        self.lines(t, [("The frame is clamped", g[0]), ("first checked without", g[1]), ("nobody may be", g[2]), ("Eye protection is", g[3])])

    def p_thr_3(self, t):
        a = VGroup(*[arrow2([x, .05, 0], [x, -1.3, 0], ERR, 4) for x in (-2.35, -2.1, -1.4, -1.15)])
        g = self.right(bullet("Air accelerated downwards", CYAN, mark=CYAN), bullet("Flow on the plate: force in the opposite direction", ERR, mark=ERR), bullet("Measured thrust too small", ERR, mark=ERR), callout("Air has to pass beside the scale.", OKAY))
        self.show([self.stand()])
        self.lines(t, [("accelerates air downwards", a, g[0]), ("hits the plate", g[1]), ("the measured thrust is", g[2]), ("The arrangement has", g[3])])

    def p_thr_4(self, t):
        x = np.linspace(0, 100, 80)
        p = self.axes((0, 100), (0, 105), "Rotor speed, %", "Thrust, %", [0, 25, 50, 75, 100], [0, 25, 50, 75, 100])
        r = np.random.default_rng(2)
        k = np.arange(20, 101, 10)
        g = self.right(bullet("Command increased in steps", AMBER, mark=AMBER), eq(r"F \propto n^2", size=48, color=CYAN), bullet("Speed doubled: thrust four times larger"), callout("Inverse of the fitted curve: used in the allocation"))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("increased in steps", p.dots(k, k ** 2 / 100 + 1.2 * r.standard_normal(len(k)), AMBER, .08), g[0]), ("proportional to the square", g[1]), ("If the speed is", p.line([50, 50, 0], [0, 25, 25], DIM, dash=True), g[2]), ("A curve is fitted", p.line(x, x ** 2 / 100, CYAN), g[3])])

    def p_thr_5(self, t):
        g = self.g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"n \propto U,\qquad F \propto n^2 \quad\Rightarrow\quad \frac{F}{F_0} = \left(\tfrac{6}{7}\right)^2 = 0.73", size=44, color=ERR, cap="Constant command, voltage lower by one seventh"), eq(r"n_\mathrm{hover} = \text{const} \quad\Rightarrow\quad \frac{u}{u_0} = \frac{7}{6} = 1.17", size=44, color=AMBER, cap="Command for the hover"), callout("Voltage recorded with every point", OKAY), gap=.5)
        self.show([])
        self.lines(t, [("the speed of the rotors", g[0])])

    def p_thr_6(self, t):
        self.lines(t, [("the command has to", self.g[1]), ("A measurement without", self.g[2])])

    def p_thr_7(self, t):
        a, b, c = node("Hover command", 3.4, 1.2, DIM, "measured and predicted", at=(-5.0, .7)), node("Model accepted", 3.6, 1.1, OKAY, "within 10 %", at=(1.6, 1.8)), node("Model updated", 3.6, 1.1, ERR, "more than 10 %", at=(1.6, -.4))
        d = node("Campaign repeated", 3.0, 1.1, AMBER, at=(5.2, -2.1))
        self.show([a])
        self.lines(t, [("within ten percent", b, link(a, b, via=[(-1.8, .7), (-1.8, 1.8)])), ("the model is updated", c, link(a, c, via=[(-1.8, .7), (-1.8, -.4)])), ("the complete simulation", d, link(c, d, via=[(5.2, -.4)]))])

    def p_thr_8(self, t):
        self.results(t, ("The relation between", "Command and thrust measured for each motor", CYAN), ("together with", "Battery voltage recorded", CYAN), ("more than ten percent", "Deviation above 10 %: model updated, campaign repeated", AMBER), title="Thrust measurement")

    # -- 4 flow --------------------------------------------------------------------------------------------------------
    def p_flow_1(self, t):
        r = np.random.default_rng(5)
        n = np.cumsum(r.standard_normal((2, 330)), 1)
        n = np.array([np.convolve(a - np.linspace(a[0], a[-1], 330), np.ones(31) / 31, "valid") for a in n])
        n = .1 * (n - n.mean(1, keepdims=True)) / np.sqrt(np.mean(np.sum((n - n.mean(1, keepdims=True)) ** 2, 0)))  # RMS 10 cm
        p = Plot((CX0, -.6, CY0, 2.6), (-.35, .35), (-.35, .35), "x, m", "y, m", [-.3, -.15, 0, .15, .3], [-.3, -.15, 0, .15, .3], fx=lambda v: f"{v:g}", fy=lambda v: f"{v:g}")
        a = np.linspace(0, 2 * PI, 80)
        g = self.right(bullet("Hover for 30 s"), bullet("Horizontal RMS error below 15 cm", AMBER, mark=AMBER), callout("Requires a measurement of the horizontal motion"), x=.4)
        self.show([p, self.simulated((-.8, 2.55), "example"), g[0]])
        self.lines(t, [("hold its position", p.line(n[0], n[1], CYAN, sw=3)), ("below fifteen centimetres", p.line(.15 * np.cos(a), .15 * np.sin(a), AMBER, dash=True), g[1]), ("This requires", g[2])])

    def view(self):
        o = np.array([-3.4, 1.0, 0])
        g = VGroup(ground(CX0, .6, -2.2), quad_side(o, 1.0, sensor=True))
        c = o + [.74, -.25, 0]
        f = np.array([-3.7, -2.2, 0])
        return g, c, f

    def p_flow_2(self, t):
        d, c, f = self.view()
        g = self.g = self.right(bullet("Displacement between consecutive images"), bullet("Result: angular rate Ω, the optical flow", CYAN, mark=CYAN), bullet("No objects, no position", ERR, mark=ERR))
        self.show([d])
        self.lines(t, [("the camera on the", cone(c[:2], 2.95, 21, CYAN)), ("compares consecutive images", g[0]), ("an angular rate", g[1]), ("doesn't recognise objects", g[2])])

    def p_flow_3(self, t):
        d, c, f = self.view()
        g = self.right(eq(r"\Omega = \frac{v}{h}", size=48, cap="Rotation of the line of sight"), eq(r"v = h\,\Omega", size=48, color=CYAN), callout("Range sensor on the same board: altitude h", AMBER))
        self.show([d])
        self.lines(t, [("with the speed v", arrow2([-3.4, 1.9, 0], [-1.9, 1.9, 0], CYAN, 6), label("v", CYAN, 27).move_to([-1.65, 1.9, 0])), ("the direction to the", Line(c, [c[0], -2.2, 0], color=DIM, stroke_width=3), Line(c, f, color=AMBER, stroke_width=4), Dot(f, .1, color=AMBER), label("h", INK, 27).move_to([c[0] + .3, -1.0, 0])), ("v divided by h", g[0]), ("the flow multiplied by", g[1]), ("the reason for the", g[2])])

    def p_flow_4(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"\frac{\Delta v}{v} = \frac{\Delta h}{h}", size=50, cap="Relative errors"), bullet("Altitude +10 %: speed +10 %", ERR, mark=ERR), callout("The gain of the position loop changes by the same factor.", AMBER), gap=.55)
        self.show([])
        self.lines(t, [("the influence of the", g[0]), ("ten percent in the speed", g[1]), ("the gain of the", g[2])])

    def p_flow_5(self, t):
        o = np.array([-3.4, 1.0, 0])
        q = np.radians(14)
        a = VGroup(DashedLine(o + [0, -.6, 0], [o[0], -2.2, 0], color=DIM, stroke_width=3), Line(o - .6 * np.array([np.sin(q), np.cos(q), 0]), [o[0] - 3.2 * np.tan(q), -2.2, 0], color=ERR, stroke_width=4), Dot([o[0] - 3.2 * np.tan(q), -2.2, 0], .1, color=ERR))
        g = self.g = self.right(bullet("Rotation without a displacement also gives a flow", ERR, mark=ERR), eq(r"\frac{0.1\ \mathrm{m/s}}{0.8\ \mathrm m} = 7\ \tfrac{^\circ}{\mathrm s}", size=42, cap="Same flow: 0.1 m/s or 7 °/s"), eq(r"v = h\,(\Omega - \omega)", size=46, color=CYAN, cap="Correction, gyroscope rate ω"))
        self.show([ground(CX0, .6, -2.2), quad_side(o, 1.0, 14, sensor=True)])
        self.lines(t, [("If the vehicle tilts", a, g[0]), ("a rotation of seven", g[1])])

    def p_flow_6(self, t):
        self.lines(t, [("it can be subtracted", self.g[2]), ("the right sign", self.mark("Required: right sign, same units, same time interval", AMBER, y=-2.85, size=25))])

    def p_flow_7(self, t):
        x = np.linspace(0, 6, 200)
        w = 40 * np.sin(2 * PI * x / 3) * np.exp(-.5 * ((x - 3) / 1.6) ** 2)
        r = np.random.default_rng(1)
        p = self.axes((0, 6), (-90, 90), "Time, s", "Angular rate, °/s", [0, 1, 2, 3, 4, 5, 6], [-80, -40, 0, 40, 80])
        g = self.right(bullet("Rotation by hand, no displacement"), bullet("Corrected flow: close to zero", OKAY, mark=OKAY), bullet("Wrong sign: apparent speed doubled", ERR, mark=ERR), bullet("Raw flow", DIM))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("rotated about its", g[0]), ("The raw flow", p.line(x, w, DIM), g[3]), ("the corrected speed has", p.line(x, 1.5 * r.standard_normal(200), OKAY, sw=3), g[1]), ("A wrong sign", p.line(x, 2 * w, ERR, dash=True), g[2])])

    def p_flow_8(self, t):
        tab = self.table(["Floor", "Range sensor", "Camera"], [["Dark blanket", "range too short", "low contrast"], ["White sheet", "suitable", "no features"], ["Bright surface with dark tape", "suitable", "suitable"]], dy=.95, size=28, colors={2: OKAY})
        self.show([tab.head])
        self.lines(t, [("needs a bright surface", tab.r[0]), ("more than sixty lux", self.mark("Camera: texture and more than 60 lux", AMBER, y=-2.2)), ("A white sheet", tab.r[1]), ("A bright surface with", tab.r[2])])

    def p_flow_9(self, t):
        x = np.linspace(0, 30, 40)
        p = self.axes((0, 30), (0, 35), "Time, s", "Position error, cm", [0, 5, 10, 15, 20, 25, 30], [0, 10, 20, 30])
        g = self.right(bullet("Constant speed error 1 cm/s", ERR, mark=ERR), bullet("After 30 s: 30 cm, twice the permitted error", ERR, mark=ERR), callout("Not detectable by the estimator: no sensor for the absolute position", AMBER))
        self.show([p])
        self.lines(t, [("an error of the speed", p.line(x, x, ERR), g[0]), ("thirty centimetres after", p.dots([30], [30], ERR, .09), p.line([0, 30], [15, 15], AMBER, dash=True), p.tag("limit 15 cm", 5, 15, AMBER, UP), g[1]), ("The estimator can't", g[2])])

    def p_flow_10(self, t):
        tab = self.table(["Evidence", "Shows"], [["Estimated position", "controller follows the estimate"], ["Mark on the floor and video", "vehicle remains in place"]], dy=1.05, size=29, colors={1: OKAY})
        self.show([tab.head])
        self.lines(t, [("A mark on the", tab.r[1]), ("The estimated position alone", tab.r[0]), ("the vehicle remains", self.mark("External reference required for the position", AMBER, y=-1.5))])

    def p_flow_11(self, t):
        self.results(t, ("The speed is", "Speed: flow, corrected by the rotation, multiplied by the altitude", CYAN), ("The position is", "Position: integrated, drifts", ERR), ("The accuracy is", "Accuracy verified with an external reference", OKAY), title="Position from optical flow")

    # -- 5 faults ------------------------------------------------------------------------------------------------------
    def machine(self):
        a, b, c, d = node("Disarmed", 2.6, 1.1, DIM, "on the ground", at=(-5.4, 1.5)), node("Autonomous flight", 3.5, 1.1, CYAN, at=(.6, 1.5)), node("Gentle descent", 3.2, 1.1, AMBER, "attitude hold", at=(.6, -1.2)), node("Motors off", 2.4, 1.1, ERR, at=(5.5, 1.5))
        return a, b, c, d

    def p_fdir_1(self, t):
        self.m = a, b, c, d = self.machine()
        self.l = link(a, b), link(b, d), link(b, c)
        self.show([])
        self.lines(t, [("the start, the abort", a, b), ("as a state machine", c, d), ("fault detection, isolation", self.mark("Satellite: fault detection, isolation and recovery (FDIR)", CYAN, y=-2.75))])

    def p_fdir_2(self, t):
        self.lines(t, [("on the ground and", self.l[0], VGroup(label("ground, level,", DIM, 22).move_to([-2.65, 2.55, 0]), label("estimator healthy", DIM, 22).move_to([-2.65, 2.2, 0]))), ("the motors don't start", VGroup(*[label(s, DIM, 22).move_to([-6.35, y, 0], aligned_edge=LEFT) for s, y in (("condition not met:", .55), ("start refused", .2))]))])

    def p_fdir_3(self, t):
        self.lines(t, [("the loss of the range", self.l[2], VGroup(*[label(s, DIM, 22).move_to([.85, y, 0], aligned_edge=LEFT) for s, y in (("range lost for 100 ms", .55), ("radio link lost", .2), ("above the ceiling", -.15))]))])

    def p_fdir_4(self, t):
        self.lines(t, [("the kill switch of", self.l[1], label("kill switch,", DIM, 22).move_to([3.3, 2.55, 0])), ("more than thirty five", label("tilt > 35°", DIM, 22).move_to([3.3, 2.2, 0]))])

    def p_fdir_5(self, t):
        tab = self.table(["Loss of the radio link", "Reaction", "Reason"], [["Hinge stand, Module 7", "motors off", "vehicle can't fall"], ["Flight, Module 10", "gentle descent", "motors off means a fall"]], dy=1.05, size=28)
        self.show([tab.head])
        self.lines(t, [("the loss of the radio", tab.r[0][:2]), ("it starts a descent", tab.r[1][:2]), ("the safe state depends", self.mark("The safe state depends on the situation.", AMBER, y=-1.5)), ("On the stand", tab.r[0][2:]), ("in the air, it can", tab.r[1][2:])])

    def p_fdir_6(self, t):
        a, b = self.two(("Satellite, normal operation", "Serious fault: safe mode"), ("Satellite, critical manoeuvre", "Safe mode could cause the loss of the mission", "Continuation with redundant units"))
        self.show([])
        self.lines(t, [("a normal operation phase", a[0]), ("leads to a safe", a[1]), ("During a critical manoeuvre", b[0]), ("could cause the loss", b[1]), ("continues with redundant", b[2])])

    def p_fdir_7(self, t):
        tab = self.table(["Switch", "Effect", "Use"], [["Kill switch", "motors off", "danger, loss of control"], ["Mode switch", "manual attitude mode, Module 7", "unusual behaviour, no danger"]], dy=1.05, size=28)
        self.show([tab.head, tab.r[0]])
        self.lines(t, [("A mode switch", tab.r[1][:2]), ("the behaviour is unusual", tab.r[1][2:]), ("The pilot has to", self.mark("Position of both switches known without looking", AMBER, y=-1.5))])

    def p_fdir_8(self, t):
        tab = self.table(["Condition", "Expected", "Observed", "Time"], [["Range lost", "gentle descent", "…", "…"], ["Radio link lost", "gentle descent", "…", "…"], ["Altitude above the ceiling", "gentle descent", "…", "…"], ["Tilt above 35°", "motors off", "…", "…"]], dy=.85, size=27)
        self.show([tab.head])
        self.lines(t, [("first with hardware", tab.r[0], tab.r[1], tab.r[2], tab.r[3]), ("A reaction that was", self.mark("A reaction that was never triggered in a test isn't a barrier.", ERR, y=-2.4))])

    def p_fdir_9(self, t):
        self.results(t, ("Arming requires", "Arming: on the ground, level, estimator healthy", CYAN), ("The kill switch", "Kill switch, large tilt: motors off", ERR), ("the other faults", "Other faults: gentle descent", AMBER), ("Each reaction is", "Each reaction tested before the flight", OKAY), title="Modes and fault reactions")

    # -- 6 flight ------------------------------------------------------------------------------------------------------
    def p_fly_1(self, t):
        g = self.right(bullet("Tether, surface, clear area, kill switch checked", AMBER, mark=AMBER), bullet("Expected result written down"), callout("One parameter changed between two flights"))
        self.show([ground(CX0, .6, -2.6), tether((-3.4, .4), -2.6, 1.1, sensor=True)])
        self.lines(t, [("The tether, the surface", g[0]), ("The expected result", g[1]), ("Only one parameter", g[2])])

    def p_fly_2(self, t):
        tab = self.table(["Close to the floor", "State"], [["Range", "not valid below 8 cm"], ["Optical flow", "not reliable"], ["Thrust", "deviates, ground effect"]], dy=1.0, size=29, colors={0: ERR, 1: ERR, 2: ERR})
        self.show([tab.head])
        self.lines(t, [("The range isn't valid", tab.r[0]), ("the camera is too", tab.r[1]), ("The airflow of the", tab.r[2])])

    def phases(self):
        x, r, h = SIM
        p = self.axes((0, 4), (0, 1), "Time, s", "Altitude, m", [0, 1, 2, 3, 4], [0, .2, .4, .6, .8, 1])
        k = x <= 4
        t1 = x[np.argmax(r > .08)]
        return p, p.line(x[k], r[k], CYAN), t1

    def p_fly_3(self, t):
        p, c, t1 = self.phases()
        z = Polygon(*p.at([0, t1, t1, 0], [0, 0, 1, 1]), stroke_width=0, fill_color=ERR, fill_opacity=.18)
        self.p, self.t1 = p, t1
        self.g = g = self.right(bullet("First phase: fixed thrust, angular rates only", ERR, mark=ERR), bullet("Range valid: altitude loop", OKAY, mark=OKAY), bullet("Flow valid: position loop", OKAY, mark=OKAY), callout("Reference initialised with the estimate: no step in the command", AMBER))
        self.show([p, self.simulated((.8, 2.55), "example"), c])
        self.lines(t, [("During the first centimetres", z, g[0])])

    def p_fly_4(self, t):
        t2 = self.t1 + .35
        self.lines(t, [("The altitude loop starts", self.p.line([self.t1] * 2, [0, 1], OKAY, dash=True), self.g[1]), ("the position loop starts", self.p.line([t2, t2], [0, 1], AMBER, dash=True), self.g[2]), ("At each transition", self.g[3])])

    def p_fly_5(self, t):
        x, r, h = SIM
        p = self.axes((0, 8), (0, 1), "Time, s", "Altitude, m", [0, 2, 4, 6, 8], [0, .2, .4, .6, .8, 1])
        g = self.right(bullet("Smooth reference to 0.8 m", DIM), bullet("Altitude", CYAN, mark=CYAN), bullet("Hover: 30 s"), callout("First flights: landing by the safety pilot", AMBER))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("a smooth reference", p.line(x, r, DIM, dash=True), g[0]), ("The error of the", p.line(x, h, CYAN), g[1]), ("The hover then lasts", g[2]), ("the safety pilot performs", g[3])])

    def p_fly_6(self, t):
        tab = self.table(["Step", "Criterion", "Repetitions"], [["Hover, 30 s", "altitude RMS below 5 cm", "5 in a row"], ["", "horizontal RMS below 15 cm", ""], ["Take-off, hover, landing", "no intervention", "5 in a row"]], dy=.95, size=28)
        self.show([tab.head])
        self.lines(t, [("five consecutive flights", tab.r[0][0], tab.r[0][2]), ("The altitude error is", tab.r[0][1], tab.r[0][3:]), ("the horizontal error below", tab.r[1]), ("five full cycles", tab.r[2])])

    def p_fly_7(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"0.55^5 = 0.05", size=56, color=ERR, cap="Five consecutive successes with a success probability of 55 %"), bullet("Five flights: confirm that the simulation describes the vehicle", CYAN, mark=CYAN), callout("Probability of success: from the hundreds of simulated flights", OKAY), gap=.6)
        self.show([])
        self.lines(t, [("only fifty five", g[0]), ("The five flights", g[1]), ("The probability of", g[2])])

    def p_fly_8(self, t):
        self.results(t, ("The loops are", "Loops activated when their measurements are valid", CYAN), ("without a step", "No step in the command", CYAN), ("The hover is", "Hover first, then the complete cycle, five consecutive flights each", OKAY), title="Flight sequence")

    # -- 7 comparison --------------------------------------------------------------------------------------------------
    def p_cmp_1(self, t):
        x, r, h = SIM
        p = self.axes((0, 8), (0, 1), "Time, s", "Altitude, m", [0, 2, 4, 6, 8], [0, .2, .4, .6, .8, 1])
        g = self.right(bullet("Simulation: same reference and gains, measured mass and thrust curve", CYAN, 25, CYAN), bullet("Flight (here: simulated with other parameters)", AMBER, 25, AMBER))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("repeated in the simulation", p.line(x, h, CYAN), g[0]), ("The records are drawn", p.line(FLY[0], np.clip(FLY[2], 0, 1), AMBER), g[1])])

    def p_cmp_2(self, t):
        tab = self.table(["Quantity", "Simulation", "Flight", "Difference", "Cause"], [["Hover command", "…", "…", "…", "…"], ["Attitude noise", "…", "…", "…", "…"], ["Altitude overshoot", "…", "…", "…", "…"], ["Settling time", "…", "…", "…", "…"]], dy=.85, size=27)
        self.show([tab.head])
        self.lines(t, [("the hover command", tab.r[0]), ("the noise of the", tab.r[1]), ("the overshoot of", tab.r[2]), ("the settling time", tab.r[3])])

    def p_cmp_3(self, t):
        tab = self.table(["Neglected effect", "Trace in the data"], [["Aerodynamic drag", "tilt necessary at a constant speed"], ["Motor dynamics", "delay, larger overshoot"], ["Gyroscopic torque of the rotors", "coupling of roll and pitch at a high rate"], ["Ground effect", "lower hover command close to the floor"]], dy=.9, size=27)
        self.show([tab.head])
        self.lines(t, [("the aerodynamic drag", tab.r[0]), ("the dynamics of the motors", tab.r[1]), ("the gyroscopic torque", tab.r[2]), ("the ground effect", tab.r[3])])

    def p_cmp_4(self, t):
        tab = self.table(["Hypothesis", "Measurement"], [["Ground effect", "same flight at a larger altitude"], ["Vibration of the motors", "spectrum of the noise and rotor speed"]], dy=1.05, size=29)
        self.show([tab.head])
        self.lines(t, [("If the ground effect", tab.r[0]), ("If the vibration", tab.r[1]), ("One experiment tests", self.mark("One experiment tests one hypothesis.", AMBER, y=-1.4))])

    def p_cmp_5(self, t):
        tab = self.table(["Possible cause", "Test"], [["Larger mass", "scale"], ["Lower voltage", "prediction corrected with the recorded voltage"], ["Different thrust curve", "new measurement on the stand"]], dy=.95, size=28)
        self.show([tab.head])
        self.lines(t, [("five percent higher", self.mark("Example: hover command 5 % above the prediction", AMBER, y=-2.0)), ("a larger mass", tab.r[0][0]), ("a lower voltage", tab.r[1][0]), ("The mass is verified", tab.r[0][1:]), ("The voltage is in", tab.r[1][1:]), ("the thrust curve has", tab.r[2])])

    def p_cmp_6(self, t):
        g = self.ledger((-6.0, 6.0, CY0, 2.2), head("Open point in the report"), bullet("Difference with numbers"), bullet("Excluded causes"), bullet("Next measurement"), callout("Open point with a plan: acceptable", OKAY), callout("Difference not mentioned: finding of the review", ERR), gap=.38)
        self.show([g[0]])
        self.lines(t, [("It lists the difference", g[1]), ("the excluded causes", g[2]), ("the next measurement", g[3]), ("an open point with", g[4]), ("An unexplained difference", g[5])])

    def p_cmp_7(self, t):
        self.results(t, ("The flight is", "Flight repeated in the simulation with the measured parameters", CYAN), ("the differences are", "Differences listed with numbers", CYAN), ("Each explanation is", "Explanations supported by measurements, open points documented", OKAY), title="Comparison with the simulation")

    # -- summary -------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.tab = tab = self.table(["Stage", "New element", "Evidence"], [["Target", "processor", "50 % of the period, tolerance"], ["Hardware in the loop", "interface, latency", "fault reactions"], ["Thrust measurement", "real motors", "hover command within 10 %"], ["Flight", "physical environment", "5 flights in a row"]], dy=.8, size=27)
        self.show([tab.head])
        self.lines(t, [("verified on the target", tab.r[0]), ("in a closed loop", tab.r[1]), ("finally in flight", tab.r[3])])

    def p_recap_2(self, t):
        self.lines(t, [("The thrust measurement", self.tab.r[2]), ("The fault reactions depend", self.mark("Fault reactions triggered in a test before the first take-off", AMBER, y=-2.85))])

    def p_recap_3(self, t):
        g = self.ledger((-5.8, 5.8, CY0, 2.2), head("Lab in Module 10"), bullet("4 to 6 sessions of 2 to 3 hours"), bullet("Report: at most 4 pages, one diagram for each stage"), bullet("Results of the safety tests"), bullet("Table of differences between simulation and flight"), gap=.5)
        self.show([g[0]])
        self.lines(t, [("four to six sessions", g[1]), ("at most four pages", g[2]), ("the results of the", g[3]), ("the table of differences", g[4])])

    def p_recap_4(self, t):
        n = [("Hardware", "video 1"), ("Safety", "video 2"), ("Sensors", "videos 3 to 5"), ("Estimation", "video 6"), ("Control", "videos 7, 8"), ("Autonomous flight", "video 9")]
        c = self.chain(n[:3], 1.6, h=1.2, gap=1.0) + self.chain(n[3:], -.5, h=1.2, gap=1.0, colors={2: OKAY})
        self.show([])
        self.lines(t, [("the selection of the", c[0]), ("the safety concept", c[1]), ("the sensor characterisation", c[2]), ("the estimation", c[3]), ("the control", c[4]), ("the autonomous flight", c[5]), ("The same sequence", self.mark("Same verification steps: attitude control system of a satellite", CYAN, y=-2.4))])
