"""h01.L6 MEKF on a microcontroller: the slides (script: L6_mekf_on_target.script.md).

The comparison of the numeric types and the innovation statistics are computed here and carry "simulated". No filter code and no list of the
critical quantities of the learner's filter are shown. Sources: L6_mekf_on_target.sources.md."""

from adcs_academy.lecture_hardware import *  # noqa: F403


def attitude(dtype, n=120000, every=1000):
    """A quaternion integrated at 1 kHz with small-angle steps, every sum in the numeric type dtype. One row per second."""
    t = np.arange(n) * 1e-3
    w = np.stack([2 * np.sin(2 * t), 1.5 * np.sin(3.1 * t + 1), .5 + np.sin(.7 * t)], 1).astype(dtype)
    a = w * dtype(1e-3) * dtype(.5)
    s = dtype(1) - (a[:, 0] * a[:, 0] + a[:, 1] * a[:, 1] + a[:, 2] * a[:, 2]) * dtype(.5)
    x, y, z, c = (dtype(v) for v in (0, 0, 0, 1))
    out = [(x, y, z, c)]
    for k in range(n):
        a0, a1, a2, sk = a[k, 0], a[k, 1], a[k, 2], s[k]
        x, y, z, c = (x * sk + c * a0 + y * a2 - z * a1, y * sk + c * a1 + z * a0 - x * a2, z * sk + c * a2 + x * a1 - y * a0, c * sk - x * a0 - y * a1 - z * a2)
        m = np.sqrt(x * x + y * y + z * z + c * c)
        x, y, z, c = x / m, y / m, z / m, c / m
        if (k + 1) % every == 0:
            out.append((x, y, z, c))
    q = np.array(out, float)
    return q / np.linalg.norm(q, axis=1)[:, None]


_a, _b = attitude(np.float32), attitude(np.float64)
_v = np.stack([_a[:, 3] * _b[:, i] - _b[:, 3] * _a[:, i] - np.cross(_a[:, :3], _b[:, :3])[:, i] for i in range(3)], 1)
DIFF = np.degrees(2 * np.linalg.norm(_v, axis=1))                                    # single against double precision, deg, one value per second
_r = np.random.default_rng(6)
NIS1, NIS2 = (_r.standard_normal((20000, 2)) ** 2).sum(1), 1.5 ** 2 * (_r.standard_normal((20000, 2)) ** 2).sum(1)
# the numbers that the voice says
assert .0075 < DIFF[-1] < .0085 and np.radians(DIFF[-1]) < 5e-4 / 3 and DIFF[-1] < N_GYRO * np.sqrt(120)
assert round(9.81 * np.sin(np.radians(1)), 2) == .17 and round(.5 * 9.81 * np.sin(np.radians(1)) * 25) == 2
assert round(.01 * 600) == 6 and abs(2e-7 * 5 / .02 * 1e6 - 50) < 1e-9
assert 2 ** 13 == 8192 == 2 * 3600 + 16 * 60 + 32 and round(np.spacing(np.float32(8200)) * 1e3, 2) == .98
assert round(np.degrees(5e-4), 2) == .03 and abs(2. ** -24 - 6e-8) < 1e-9
assert round(np.exp(-3), 2) == .05 and 2 * 1.5 ** 2 == 4.5 and round(np.exp(-6 / 4.5), 2) == .26 and abs((NIS2 > 6).mean() - .26) < .01
assert abs(NIS1.mean() - 2) < .05 and abs(NIS2.mean() - 4.5) < .1
assert round(200 * 1e-3, 1) == .2 and round(.01 * 90, 1) == .9
assert 168e6 / 1000 == 168000 and .3 * 168000 == 50400 and 2 * 6 ** 3 == 432 and 432 * 10 == 4320 < 5040 and 600 * 1000 == 600000


class Lecture(HardwareProLecture):

    def mark(self, s, color=CYAN, y=-2.6, size=26):
        return callout(s, color, size)(13.5).move_to([0, y, 0])

    def right(self, *items, gap=.5, x=1.6):
        return self.ledger((x, CX1, CY0, 2.2), *items, gap=gap)

    # -- introduction ------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        a, b = node("Reference", 2.5, 1.1, CYAN, "Python", at=(2.0, 1.4)), node("Target", 2.5, 1.1, AMBER, "C, microcontroller", at=(5.4, 1.4))
        r = self.cover(6, VGroup(a, b, link(a, b), pcb((3.7, -1.2), .72, names=False)), "Port from Python to C", "Tests on the computer, on the target, with sensors")
        self.lines(t, [("the port of an attitude", r[0]), ("the tests that prove", r[1])])

    def p_open_2(self, t):
        c = self.chain(["Filter", "Attitude controller", "Motors", "Vehicle"], 1.6, h=1.0, gap=.9, colors={0: CYAN})
        g = self.ledger((CX0, CX1, CY0, .4), eq(r"a = g\,\sin 1^\circ = 0.17\ \tfrac{\mathrm m}{\mathrm s^2}", size=40, cap="Attitude error of 1°, thrust equal to the weight"), eq(r"\Delta x = \tfrac12\,a\,t^2 = 2.1\ \mathrm m", size=40, color=ERR, cap="After 5 s, without position control"), gap=.45)
        self.show(c)
        self.lines(t, [("accelerates sideways with", g[0]), ("two metres away", g[1])])

    def p_open_3(self, t):
        a, b = self.two(("Assumed", "Filter in Python: simulation tests passed", "Sensor samples with time stamps (lab, Module 3)"), ("Safety", "No propellers", "USB power sufficient"))
        self.show([a[0]])
        self.lines(t, [("the filter in Python", a[1]), ("the inertial sensor delivers", a[2]), ("No propellers are", b[0], b[1]), ("power is sufficient", b[2])])

    def p_open_4(self, t):
        self.sections_(t, "the magnetometer", "the design for", "the port and its", "the back to back", "the live operation", "the timing budget", "the scope of")

    def p_open_5(self, t):
        tab = self.table(["Stage", "Algorithm", "Runs on", "Input"], [["Model in the loop", "Python", "computer", "simulation"], ["Software in the loop", "C", "computer", "simulation or record"], ["Processor in the loop", "C", "target processor", "record"], ["Hardware in the loop", "C", "target processor", "real sensors"]], dy=.85, size=26)
        self.show([tab.head])
        self.lines(t, [("tested in the simulation", tab.r[0]), ("as compiled code", tab.r[1]), ("on the target processor", tab.r[2]), ("with the real sensors", tab.r[3]), ("changes one element", self.mark("One change per stage: a fault can be assigned.", OKAY, y=-2.4))])

    def p_open_6(self, t):
        self.objectives(t, ("select the numeric", "Select the numeric type and the schedule of an embedded filter"), ("plan a back", "Plan a back-to-back test that localises a fault"), ("measure the worst", "Measure the worst-case execution time against a budget"), ("which test proves", "State which test proves which property"))

    # -- 1 magnetometer ----------------------------------------------------------------------------------------------
    def p_mag_1(self, t):
        self.tab = tab = self.table(["Sensor", "Contribution", "Roll, pitch", "Yaw"], [["Gyroscope", "propagation", "drifts", "drifts"], ["Accelerometer", "direction of gravity", "observable", "not observable"], ["Magnetometer", "direction of the field", "", "observable"]], dy=.95, size=28)
        self.show([tab.head])
        self.lines(t, [("The gyroscope propagates", tab.r[0]), ("the accelerometer provides", tab.r[1]), ("A second direction", tab.r[2])])

    def p_mag_2(self, t):
        a, b = self.two(("With magnetometer", "All three angles observable", "Calibration on the vehicle"), ("Without magnetometer", "Yaw drifts with the gyroscope", "Reported variance has to increase"))
        self.show([])
        self.lines(t, [("In the first one", a[0]), ("all three angles", a[1], a[2]), ("In the second one", b[0]), ("a yaw estimate that", b[1]), ("its reported variance", b[2])])

    def p_mag_3(self, t):
        p = Plot((CX0, 1.0, CY0, 2.6), (0, 10), (0, 8), "Time, min", "Yaw, °", [0, 2, 4, 6, 8, 10], [0, 2, 4, 6, 8])
        x = np.linspace(0, 10, 60)
        g = self.right(bullet("Yaw error with a residual bias of 0.01 °/s", ERR, 26, ERR), bullet("Reported standard deviation, inconsistent filter", CYAN, 26, CYAN), callout("The filter reports a certainty that it doesn't have.", ERR))
        self.show([p])
        self.lines(t, [("With a residual bias", p.line(x, .6 * x, ERR), g[0]), ("six degrees after", p.dots([10], [6], ERR, .09), p.tag("6°", 10, 6, ERR, UP + LEFT)), ("the reported standard", p.line(x, .25 * np.sqrt(x), CYAN), g[1]), ("the filter is inconsistent", g[2])])

    def p_mag_4(self, t):
        g = self.right(eq(r"B = \frac{\mu_0\, I}{2\pi r}", size=42, cap="Straight wire"), eq(r"B = 50\ \mathrm{\mu T}", size=40, color=ERR, cap="5 A at a distance of 2 cm"), bullet("Field of the Earth: 30 to 60 µT", CYAN, mark=CYAN))
        p = self.p = Plot((CX0, .8, CY0, 2.6), (0, 10), (0, 100), "Distance, cm", "Field, µT", [0, 2, 4, 6, 8, 10], [0, 25, 50, 75, 100])
        x = np.linspace(1.02, 10, 100)
        band = Polygon(*p.at([0, 10, 10, 0], [30, 30, 60, 60]), stroke_width=0, fill_color=CYAN, fill_opacity=.22)
        self.single = p.line(x, 100 / x, ERR)
        self.show([p])
        self.lines(t, [("A straight wire", g[0], self.single), ("fifty microtesla", g[1], p.dots([2], [50], ERR, .09)), ("The field of the Earth", g[2], band)])

    def p_mag_5(self, t):
        p = Plot((CX0, .8, CY0, 2.6), (0, 10), (0, 100), "Distance, cm", "Field, µT", [0, 2, 4, 6, 8, 10], [0, 25, 50, 75, 100])
        x = np.linspace(1.02, 10, 100)
        g = self.right(bullet("One wire: field decreases with 1/r", ERR, mark=ERR), bullet("Pair of wires, 5 mm apart: field decreases with 1/r²", OKAY, mark=OKAY), callout("Twisted wires, large distance"))
        self.show([p, p.line(x, 100 / x, ERR)])
        self.lines(t, [("most of their field", p.line(x, 50 / x ** 2, OKAY)), ("The field of a single", g[0]), ("the field of a pair", g[1], g[2])])

    def p_mag_6(self, t):
        d = quad_side((-3.6, .2), 1.15)
        s = Rectangle(width=.5, height=.22, stroke_color=AMBER, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([-3.6, 1.75, 0])
        g = self.right(bullet("On top of the frame", AMBER, mark=AMBER), bullet("Far from the battery line and the motors"), head("Satellite"), bullet("Boom"), bullet("Magnetic torque rods off during the measurement"), gap=.42)
        self.show([d])
        self.lines(t, [("mounted on top", s, Line([-3.6, 1.62, 0], [-3.6, .9, 0], color=DIM, stroke_width=3), g[0]), ("as far as possible", g[1]), ("Satellites solve", g[2], g[3]), ("switching the magnetic", g[4])])

    def p_mag_7(self, t):
        tab = self.table(["Disturbance", "Cause", "Treatment"], [["Constant", "magnetised and soft-magnetic parts", "calibration in the final configuration"], ["Variable", "motor current", "remains; distance, twisted wires"], ["Environment", "steel structures in a building", "remains; no absolute heading"]], dy=1.0, size=26, colors={1: AMBER, 2: AMBER})
        self.show([tab.head])
        self.lines(t, [("The constant part", tab.r[0]), ("The part that changes", tab.r[1]), ("steel structures also", tab.r[2])])

    def p_mag_8(self, t):
        a, b = node("Breakout board A", 4.2, 1.2, CYAN, "chip 1", at=(-4.4, 1.3)), node("Breakout board B", 4.2, 1.2, AMBER, "chip 2, other registers", at=(-4.4, -.6))
        c = node("Read the identification", 4.6, 1.2, OKAY, "before any other access", at=(3.4, .35))
        self.show([])
        self.lines(t, [("Two different magnetometer", a, b), ("The identification is read", c, link(a, c, via=[(-.6, 1.3), (-.6, .35)]), link(b, c, via=[(-.6, -.6), (-.6, .35)])), ("A driver for the wrong", self.mark("Wrong driver: plausible numbers without physical meaning", ERR, y=-2.5))])

    def p_mag_9(self, t):
        self.results(t, ("yaw is unobservable", "Without magnetometer: yaw unobservable, the variance has to show it", CYAN), ("With a magnetometer", "With magnetometer: position and calibration determine the quality", CYAN), ("The selected option", "Selected option documented in the report", AMBER), title="Magnetometer")

    # -- 2 design ------------------------------------------------------------------------------------------------------
    def p_des_1(self, t):
        tab = self.tab = self.table(["Decision", "Options", "Affects"], [["Numeric type", "single or double precision", "rounding error, speed"], ["Memory layout", "fixed or dynamic sizes", "predictable memory"], ["Schedule", "one rate or several rates", "computing load"]], dy=.95, size=28)
        self.show([tab.head])
        self.lines(t, [("the numeric type", tab.r[0]), ("the memory layout", tab.r[1]), ("the schedule", tab.r[2])])

    def p_des_2(self, t):
        tab = self.table(["Type", "Decimal digits", "On this processor"], [["Double precision", "about 16", "emulated in software, many times slower"], ["Single precision", "about 7", "floating-point unit"]], dy=1.0, size=28, colors={1: CYAN})
        self.show([tab.head])
        self.lines(t, [("Python calculates in", tab.r[0][0], tab.r[0][1]), ("supports single precision", tab.r[1]), ("emulated in software", tab.r[0][2:], self.mark("STM32F405: hardware support for single precision only", AMBER, y=-1.4))])

    def diff(self):
        return Plot((CX0, 1.0, CY0, 2.6), (0, 120), (0, 40), "Time, s", "Attitude, 0.001 °", [0, 30, 60, 90, 120], [0, 10, 20, 30, 40])

    def p_des_3(self, t):
        p = self.p = self.diff()
        self.g = g = self.right(bullet("Propagation at 1 kHz, identical input", INK), bullet("Difference between single and double precision", CYAN, mark=CYAN), bullet("Gyroscope noise, 1 σ, datasheet density", AMBER, mark=AMBER), callout("Single precision is sufficient for the propagation.", OKAY), gap=.45)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("A simulated motion", g[0]), ("the difference between", p.line(np.arange(121), DIFF * 1e3, CYAN), g[1])])

    def p_des_4(self, t):
        p, x = self.p, np.linspace(0, 120, 80)
        self.lines(t, [("less than ten", p.tag("0.008°", 120, DIFF[-1] * 1e3, CYAN, UP + LEFT)), ("The gyroscope noise", p.line(x, N_GYRO * np.sqrt(x) * 1e3, AMBER), p.tag("0.031°", 120, 30.7, AMBER, UP + LEFT), self.g[2]), ("single precision is", self.g[3])])

    def p_des_5(self, t):
        a, b = self.two(("Critical operations", "Difference of nearly equal numbers", "Very small number added to a large one"), ("In the filter", "Normalisation of the quaternion", "Symmetry of the covariance matrix", "Small terms of the process noise"))
        self.show([])
        self.lines(t, [("the subtraction of", a[0], a[1]), ("the addition of a", a[2]), ("the normalisation of", b[0], b[1]), ("the symmetry of", b[2]), ("the small terms", b[3])])

    def p_des_6(self, t):
        g = self.g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"x = m\cdot 2^{\,k-23},\qquad 2^{23}\le m < 2^{24}", size=44, cap="Single precision: significand of 24 bits"), eq(r"\Delta x = 2^{\,k-23}\qquad\text{for}\qquad 2^k \le x < 2^{k+1}", size=44, color=AMBER, cap="Spacing of neighbouring numbers"), bullet("Relative resolution constant"), bullet("Absolute resolution: worse with a larger number", ERR, mark=ERR), gap=.5)
        self.show([])
        self.lines(t, [("stores twenty four", g[0]), ("the spacing is two", g[1]), ("The relative resolution", g[2]), ("the absolute resolution", g[3])])

    def p_des_7(self, t):
        x = np.linspace(.02, 4, 2000)
        s = np.array([float(np.spacing(np.float32(v * 3600))) for v in x]) * 1e3
        p = Plot((CX0, 1.0, CY0, 2.6), (0, 4), (0, 1.25), "Time since the start, h", "Resolution, ms", [0, 1, 2, 3, 4], [0, .25, .5, .75, 1], fy=lambda v: f"{v:g}")
        g = self.right(eq(r"t \ge 2^{13}\ \mathrm s = 2\ \mathrm h\ 17\ \mathrm{min}", size=36), eq(r"\Delta t = 2^{-10}\ \mathrm s = 0.98\ \mathrm{ms}", size=36, color=ERR), bullet("Sampling interval: 1 ms"), callout("Time stamps as integers", OKAY))
        self.show([p])
        self.lines(t, [("in seconds", p.line(x, s, CYAN)), ("two hours and seventeen", g[0], p.dots([2 ** 13 / 3600], [.977], ERR, .09)), ("the spacing is", g[1]), ("the sampling interval itself", g[2]), ("stored as an integer", g[3])])

    def p_des_8(self, t):
        cells = VGroup(*[Rectangle(width=.5, height=.5, stroke_color=DIM, stroke_width=2, fill_color=PANEL, fill_opacity=1).move_to([-5.5 + .5 * j, 1.35 - .5 * i, 0]) for i in range(6) for j in range(6)])
        g = self.ledger((-.6, CX1, CY0, 2.2), bullet("All sizes known at compile time"), bullet("Covariance matrix: 6 × 6"), bullet("No dynamic memory allocation"), callout("No exhaustion, no fragmentation in operation", OKAY))
        self.show([])
        self.lines(t, [("a fixed size", g[0]), ("The covariance matrix", cells, label("6 × 6", CYAN, 24).move_to([-4.25, -1.95, 0]), g[1]), ("no dynamic memory", g[2]), ("the memory can't", g[3])])

    def p_des_9(self, t):
        self.v = v = VGroup()
        for y, n, c, s in ((1.7, 40, CYAN, "Propagation, 500 to 1000 Hz"), (.45, 4, AMBER, "Accelerometer update, 50 to 100 Hz"), (-.8, 4, C3, "Magnetometer update, 50 to 100 Hz")):
            v.add(VGroup(label(s, c, 25).move_to([CX0, y + .52, 0], aligned_edge=LEFT), Line([CX0, y - .3, 0], [CX1, y - .3, 0], color=DIM, stroke_width=2.5), *[Line([CX0 + .1 + 13.3 * i / n, y - .3, 0], [CX0 + .1 + 13.3 * i / n, y + .15, 0], color=c, stroke_width=3.5) for i in range(n)]))
        v.add(label("Time", DIM, 22).move_to([CX1, -1.4, 0], aligned_edge=RIGHT))
        self.show([])
        self.lines(t, [("The propagation runs", v[0], v[3]), ("The updates with", v[1], v[2])])

    def p_des_10(self, t):
        r = Rectangle(width=.4, height=3.5, stroke_color=ERR, stroke_width=3).move_to([CX0 + 6.75, .4, 0])
        self.lines(t, [("the average computing", self.mark("Lower update rate: lower average load", CYAN, y=-2.1, size=24)), ("It doesn't reduce", r, self.mark("Peak unchanged: all steps coincide in one cycle", ERR, y=-2.9, size=24))])

    def p_des_11(self, t):
        self.results(t, ("Single precision is", "Single precision, with a list of the critical operations", CYAN), ("All sizes are", "Sizes fixed at compile time, integer time stamps", CYAN), ("the fast propagation", "Fast propagation separated from the slow updates", CYAN), title="Design for the target")

    # -- 3 port --------------------------------------------------------------------------------------------------------
    def p_port_1(self, t):
        a, b = node("Python program", 2.75, 1.2, CYAN, "computer", at=(-5.38, .3)), node("Running board", 2.75, 1.2, AMBER, "flight controller", at=(5.38, .3))
        n = VGroup(*[callout(s, DIM, 24)(3.2).move_to([-1.75 + 3.5 * (i % 2), 1.6 - 1.3 * (i // 2), 0]) for i, s in enumerate(("Language", "Numeric type", "Compiler", "Processor", "Sensor", "Timing"))])
        self.show([a, b])
        self.lines(t, [("the language", n[0]), ("the numeric type", n[1]), ("the compiler", n[2]), ("the processor", n[3]), ("the sensor", n[4]), ("the timing", n[5]), ("the cause can be", self.mark("Six changes at once: the cause of a deviation can't be assigned.", ERR, y=-2.6))])

    def p_port_2(self, t):
        a = self.a = node("Filter in C", 3.8, 1.3, CYAN, "numbers in, numbers out", at=(-4.4, .7))
        b, c = node("Computer", 3.6, 1.1, OKAY, "test", at=(4.2, 1.7)), node("Flight controller", 3.6, 1.1, AMBER, "operation", at=(4.2, -.3))
        self.show([a])
        self.lines(t, [("compiled for the computer", b, link(a, b, via=[(-.2, .7), (-.2, 1.7)]), label("same source code", DIM, 23).move_to([-4.4, -.35, 0])), ("for the flight controller", c, link(a, c, via=[(-.2, .7), (-.2, -.3)]))])

    def p_port_3(self, t):
        self.lines(t, [("independent of the driver", self.mark("No dependency on driver, processor or operating system", CYAN, y=-1.8)), ("the verified core", self.mark("New hardware: the verified core remains unchanged.", OKAY, y=-2.75))])

    def p_port_4(self, t):
        i = node("Input", 2.4, 1.1, DIM, "random states", at=(-5.4, .5))
        a, b = node("Python function", 3.6, 1.1, CYAN, "double precision", at=(-.8, 1.6)), node("C function", 3.6, 1.1, AMBER, "single precision", at=(-.8, -.6))
        c = node("Comparison", 2.9, 1.1, OKAY, "numerical", at=(4.9, .5))
        self.show([])
        self.lines(t, [("Python calls the C", a, b), ("identical inputs", i, link(i, a, via=[(-3.4, .5), (-3.4, 1.6)]), link(i, b, via=[(-3.4, .5), (-3.4, -.6)])), ("the outputs are", c, link(a, c, via=[(2.2, 1.6), (2.2, .5)]), link(b, c, via=[(2.2, -.6), (2.2, .5)])), ("begins with single", self.mark("Order: one propagation, then one update", CYAN, y=-2.4))])

    def p_port_5(self, t):
        g = self.ledger((-6.0, 6.0, CY0, 2.2), head("Random inputs"), callout("A few thousand random states instead of a small number of examples", CYAN), callout("Seed of the generator recorded: each failure can be reproduced", OKAY))
        self.show([g[0]])
        self.lines(t, [("A few thousand", g[1]), ("The seed of the", g[2])])

    def p_port_6(self, t):
        tab = self.table(["Input", "Level vehicle, bias zero", "Suitable test"], [["Attitude", "level", "large rotations, all axes"], ["Bias", "0", "large"], ["Covariance", "diagonal", "all correlations"], ["Wrong sign or index", "no effect", "detected"]], dy=.9, size=28, colors={3: AMBER})
        self.show([tab.head])
        self.lines(t, [("a level vehicle", VGroup(*[r[1] for r in tab.r[:3]]), VGroup(*[r[0] for r in tab.r[:3]])), ("a wrong sign", tab.r[3][0], tab.r[3][1]), ("large rotations about", tab.r[0][2]), ("a large bias", tab.r[1][2]), ("a covariance matrix", tab.r[2][2:], tab.r[3][2:])])

    def p_port_7(self, t):
        p = Plot((CX0 + .3, .9, -1.9, 1.6), (-8, -2), (0, 1), "Relative difference in one step", "", (-8, -7, -6, -5, -4, -3, -2), [], logx=True)
        z = Polygon(*p.at([10 ** -6.7, 10 ** -5.4, 10 ** -5.4, 10 ** -6.7], [0, 0, 1, 1]), stroke_width=0, fill_color=OKAY, fill_opacity=.3)
        e = Polygon(*p.at([10 ** -3.5, 1e-2, 1e-2, 10 ** -3.5], [0, 0, 1, 1]), stroke_width=0, fill_color=ERR, fill_opacity=.3)
        g = self.right(eq(r"2^{-24} = 6\cdot10^{-8}", size=40, cap="One rounding error"), bullet("Rounding: around 10⁻⁶", OKAY, mark=OKAY), bullet("Mistake in the port: 10⁻³", ERR, mark=ERR), callout("Tolerance defined before the test", AMBER))
        self.show([p])
        self.lines(t, [("defined before the", g[3]), ("one rounding error", g[0], p.line([2. ** -24] * 2, [0, 1], AMBER, dash=True)), ("around ten to the", g[1], z), ("A difference of", g[2], e)])

    def p_port_8(self, t):
        self.results(t, ("independent of the hardware", "Filter independent of the hardware, first test on the computer", CYAN), ("Single functions are", "Single functions, random inputs that excite all elements", CYAN), ("with a tolerance", "Tolerance defined in advance", AMBER), title="Port and unit tests")

    # -- 4 back to back ------------------------------------------------------------------------------------------------
    def three(self, hi=None, y=(1.75, .25, -1.25)):
        i = node("Record", 2.7, 1.2, DIM, "raw data", at=(-5.35, .25))
        n = [node(s, 4.2, 1.1, ERR if k == hi else (OKAY if hi is not None else c), sub, at=(-.4, y[k])) for k, (s, sub, c) in enumerate((("A: Python", "reference, computer", CYAN), ("B: C code", "computer", CYAN), ("C: same C code", "flight controller, replay", AMBER)))]
        ln = [link(i, n[0], via=[(-3.4, .25), (-3.4, y[0])]), link(i, n[1]), link(i, n[2], via=[(-3.4, .25), (-3.4, y[2])])]
        return i, n, ln

    def p_btb_1(self, t):
        c = quad3d(View(-28, 26).at((-3.7, .2), 1.5), lambda: R1(205 * DEGREES), props=False)
        g = self.right(bullet("2 to 5 min, moved by hand"), bullet("All three axes, some fast rotations"), bullet("Raw data of all sensors, with time stamps"), callout("Input of all following tests"))
        self.show([c])
        self.lines(t, [("two to five", g[0]), ("all three axes", g[1]), ("records the raw", g[2], g[3])])

    def p_btb_2(self, t):
        i, n, ln = self.i, self.n, self.ln = self.three()
        self.show([i])
        self.lines(t, [("A is the reference", n[0], ln[0]), ("B is the C", n[1], ln[1]), ("C is the same", n[2], ln[2])])

    def p_btb_3(self, t):
        c = node("Comparison", 2.9, 1.2, OKAY, "every sample", at=(5.2, .25))
        self.lines(t, [("compared sample by", c, link(self.n[0], c, via=[(3, 1.75), (3, .25)]), link(self.n[1], c), link(self.n[2], c, via=[(3, -1.25), (3, .25)])), ("The time at which", self.mark("Start of a difference: the input at this time is known.", AMBER))])

    def case(self, bad, names):
        """A difference between two outputs against time for one bad implementation."""
        i, n, ln = self.three(bad)
        return VGroup(i, *n, *ln)

    def p_btb_4(self, t):
        g = self.case(2, None)
        r = self.r = self.ledger((2.5, CX1, CY0, 2.3), bullet("A and B agree", OKAY, mark=OKAY), bullet("C deviates", ERR, mark=ERR), callout("Port correct, cause in the target", ERR, 24), gap=.4)
        self.show([])
        self.lines(t, [("In the first case", g), ("A and B agree", r[0]), ("C deviates", r[1]), ("the cause is in", r[2])])

    def p_btb_5(self, t):
        tab = self.table(["Cause in the target", "Verification"], [["Compiler options", "options recorded in the build log"], ["Stack overflow", "stack limit monitored"], ["Variable changed by an interrupt", "consistent copy of the data"], ["Damaged samples", "checksum over the replayed data"]], dy=.9, size=28)
        self.show([tab.head])
        self.lines(t, [("the compiler options", tab.r[0]), ("a stack overflow", tab.r[1]), ("a variable that", tab.r[2]), ("samples that were", tab.r[3][0]), ("with a checksum", tab.r[3][1:])])

    def p_btb_6(self, t):
        g = self.case(0, None)
        r = self.ledger((2.5, CX1, CY0, 2.3), bullet("B and C agree", OKAY, mark=OKAY), bullet("A deviates", ERR, mark=ERR), callout("Target correct, cause in the port or the numeric type", ERR, 24), gap=.4)
        self.show([])
        self.lines(t, [("In the second case", g), ("B and C agree", r[0]), ("A deviates", r[1]), ("the port or the", r[2]), ("With only two", self.mark("Two implementations: detection. Three: localisation", AMBER))])

    def p_btb_7(self, t):
        self.tab = tab = self.table(["Pair", "Limit, attitude", "Reason"], [["A and B", "5 · 10⁻⁴ rad = 0.03°", "other language, other numeric type"], ["B and C", "1 · 10⁻⁴ rad", "same code, same numeric type"]], dy=1.0, size=28)
        self.show([tab.head])
        self.lines(t, [("Between Python and", tab.r[0]), ("Between the two versions", tab.r[1])])

    def p_btb_8(self, t):
        g = self.ledger((CX0, CX1, CY0, -.75), bullet("Rounding in our propagation test: less than a third of the first limit", CYAN, mark=CYAN), bullet("Steady increase: systematic term, e.g. a constant with too few digits", ERR, mark=ERR), gap=.45)
        self.lines(t, [("used less than a third", g[0]), ("If the difference increases", g[1])])

    def p_btb_9(self, t):
        self.results(t, ("uses one record", "One record, three implementations", CYAN), ("a comparison at", "Comparison at every sample", CYAN), ("The pair that", "The pair that disagrees: cause in the port or in the target", AMBER), title="Back-to-back test")

    # -- 5 live --------------------------------------------------------------------------------------------------------
    def p_live_1(self, t):
        self.c = c = self.chain(["Gyroscope sample", "Filter", "Telemetry"], 1.7, h=1.1, gap=1.6, colors={1: CYAN})
        g = self.g = self.ledger((CX0, CX1, CY0, .4), bullet("Algorithm: unchanged since the replay", OKAY, mark=OKAY), bullet("New: timing and real environment", AMBER, mark=AMBER), gap=.4)
        self.show([c[0]])
        self.lines(t, [("It runs in", c[1]), ("The algorithm hasn't", g[0]), ("The new elements", g[1])])

    def p_live_2(self, t):
        tab = self.table(["Data", "Rate", "Purpose"], [["Attitude, bias, variances, innovations", "50 Hz", "supervision"], ["Raw sensor data", "full rate, 1 kHz", "analysis, replay"]], (CX0, .5), dy=.8, size=26)
        self.show(self.chain(["Gyroscope sample", "Filter", "Telemetry"], 1.7, h=1.1, gap=1.6, colors={1: CYAN}))
        self.lines(t, [("The telemetry contains", tab.head, tab.r[0]), ("the raw sensor data", tab.r[1])])

    def p_live_3(self, t):
        a, b, c = node("Raw data", 3.0, 1.1, DIM, "full rate", at=(-5.2, 1.3)), node("Reference", 3.4, 1.1, CYAN, "Python, step by step", at=(0, 1.3)), node("Cause", 3.0, 1.1, OKAY, at=(5.2, 1.3))
        self.show([a])
        self.lines(t, [("the same record is", b, link(a, b), c, link(b, c)), ("only the symptom", self.mark("Without raw data: the symptom only", ERR, y=-.7)), ("satellites transmit raw", self.mark("Satellite: raw sensor data to the ground after an anomaly", CYAN, y=-1.75))])

    def p_live_4(self, t):
        d = quad_side((-3.7, .1), 1.1)
        A = lambda a, b, c: arrow2(a, b, c, 6)  # noqa: E731
        g = self.right(bullet("Motion sideways without a rotation"), bullet("Accelerometer: direction of gravity wrong", ERR, mark=ERR), callout("Measurement rejected: the estimated attitude stays constant.", OKAY))
        self.show([d, g[0]])
        self.lines(t, [("an acceleration in addition", A((-3.7, -.7, 0), (-2.0, -.7, 0), AMBER), label("a", AMBER, 26).move_to([-1.75, -.7, 0])), ("in addition to gravity", A((-3.7, -.7, 0), (-3.7, -2.5, 0), CYAN), label("g", CYAN, 26).move_to([-3.95, -2.4, 0])), ("its direction is wrong", A((-3.7, -.7, 0), (-5.4, -2.5, 0), ERR), label("measured", ERR, 23).move_to([-5.7, -2.85, 0]), g[1]), ("If the filter rejects", g[2])])

    def p_live_5(self, t):
        g = self.g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"\varepsilon = \boldsymbol\nu^{\mathsf T}\, S^{-1}\, \boldsymbol\nu", size=48, cap="Normalised innovation squared"), eq(r"\mathrm{E}(\varepsilon) = 2", size=46, color=OKAY, cap="Consistent filter, unit vector measurement, 2 degrees of freedom"), gap=.5)
        self.show([])
        self.lines(t, [("compares each innovation", g[0]), ("its average is close", g[1])])

    def p_live_6(self, t):
        e = self.ledger((CX0, CX1, CY0, -.7), eq(r"P(\varepsilon > x) = e^{-x/2} = 0.05 \quad\Rightarrow\quad x = -2\ln 0.05 = 5.99", size=44, color=AMBER, cap="Limit for a probability of 5 %"))
        self.lines(t, [("is the exponential function", e[0]), ("in one of twenty", self.mark("Consistent filter: value above 6 in one of 20 updates", OKAY, y=-2.75))])

    def p_live_7(self, t):
        p = Plot((CX0, 1.0, CY0, 2.6), (0, 16), (0, .5), "Normalised innovation squared", "Probability density", [0, 2, 4, 6, 8, 10, 12, 14, 16], [0, .1, .2, .3, .4, .5], fy=lambda v: f"{v:g}")
        ed = np.linspace(0, 16, 33)

        def steps(v, c):
            h = np.histogram(v, ed)[0] / len(v) / .5
            return p.line(np.repeat(ed, 2)[1:-1], np.repeat(h, 2), c, sw=3.5)
        g = self.right(bullet("Consistent: average 2, 5 % above the limit", CYAN, 25, CYAN), bullet("Noise 50 % larger than assumed: average 4.5, 26 % above the limit", ERR, 25, ERR), callout("Average far below 2: assumed noise too large", AMBER, 24))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("shows both cases", steps(NIS1, CYAN), p.line([6, 6], [0, .42], AMBER, dash=True), p.tag("limit 6", 6, .42, AMBER, UP), g[0]), ("fifty percent larger", steps(NIS2, ERR), g[1]), ("A much smaller average", g[2])])

    def p_live_8(self, t):
        tab = self.table(["Indicator, on board", "Required", "Drift means"], [["Norm of the quaternion", "1", "normalisation missing or damaged state"], ["Smallest eigenvalue of P", "positive", "covariance invalid, wrong gain"]], dy=1.05, size=27)
        self.show([tab.head])
        self.lines(t, [("The norm of the", tab.r[0]), ("the smallest eigenvalue", tab.r[1]), ("an early warning", self.mark("Drift: early warning before the estimate becomes invalid", AMBER, y=-1.3))])

    def p_live_9(self, t):
        self.results(t, ("The estimate is", "Estimate at a low rate, raw data at the full rate", CYAN), ("The normalised innovations", "Consistency verified with the normalised innovations", CYAN), ("The quaternion norm", "Quaternion norm and covariance monitored on board", AMBER), title="Live operation")

    # -- 6 timing ------------------------------------------------------------------------------------------------------
    def cycles(self, y=.6, miss=None):
        """Sample times as lines and the filter as blocks."""
        g = VGroup(Line([CX0, y, 0], [CX1, y, 0], color=DIM, stroke_width=3))
        for i in range(6):
            x = CX0 + .3 + 2.3 * i
            g.add(Line([x, y - .2, 0], [x, y + 1.2, 0], color=CYAN, stroke_width=3))
            w = .7 if i != miss else 2.75
            g.add(Rectangle(width=w, height=.6, stroke_color=ERR if i == miss else OKAY, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([x + w / 2, y + .32, 0]))
        return g

    def p_time_1(self, t):
        self.show([self.cycles(1.0), label("sample", CYAN, 23).move_to([-5.7, 2.35, 0]), label("filter", OKAY, 23).move_to([-5.45, .7, 0])])
        self.lines(t, [("A sample that is missed", self.cycles(-.9, 2), label("deadline missed", ERR, 24).move_to([.35, -1.35, 0])), ("at a rate of two", MathTex(r"200\ \tfrac{^\circ}{\mathrm s}\cdot 1\ \mathrm{ms} = 0.2^\circ", font_size=44, color=ERR).move_to([0, -2.5, 0]))])

    def p_time_2(self, t):
        a, b = self.two(("Nominal interval", "Real rate 1 % lower than nominal", eq(r"0.01\cdot 90^\circ = 0.9^\circ", size=40, color=ERR, cap="Error after a rotation of 90°")), ("Measured time stamps", "Real interval in every step", bullet("Missing sample bridged with the longer interval", OKAY, mark=OKAY)))
        self.show([a[0]])
        self.lines(t, [("by one percent", a[1]), ("a rotation of ninety", a[2]), ("uses the measured time", b[0], b[1]), ("it bridges a missing", b[2])])

    def p_time_3(self, t):
        g = self.g = self.ledger((CX0, CX1, .1, 2.4), eq(r"\frac{168\ \mathrm{MHz}}{1\ \mathrm{kHz}} = 168\,000\ \text{cycles per sample}", size=46), gap=.4)
        self.show([])
        t.at("with one thousand", g[0])

    def p_time_4(self, t):
        w = 13.0
        full = Rectangle(width=w, height=.8, stroke_color=DIM, stroke_width=3).move_to([0, -1.1, 0])
        f = Rectangle(width=.3 * w, height=.8, stroke_color=CYAN, stroke_width=3, fill_color=CYAN, fill_opacity=.3).move_to([-w / 2 + .15 * w, -1.1, 0])
        self.lines(t, [("at most thirty", full, f, label("Filter, 30 %", CYAN, 24).move_to([-w / 2 + .15 * w, -1.1, 0])), ("three hundred microseconds", label("50 400 cycles = 300 µs", CYAN, 25).move_to([-w / 2, -1.85, 0], aligned_edge=LEFT)), ("The other functions", label("Controller, radio link, recording, range sensor, reserve", INK, 24).move_to([.15 * w, -1.1, 0]), label("period 1 ms", DIM, 24).move_to([w / 2, -1.85, 0], aligned_edge=RIGHT))])

    def p_time_5(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.4), eq(r"P_{k+1} = \Phi\,P_k\,\Phi^{\mathsf T} + Q", size=44, cap="Propagation of the covariance matrix"), eq(r"2\cdot 6^3 = 432\ \text{products and additions}", size=42), eq(r"432\cdot 10\ \text{cycles} = 4320\ \text{cycles} = 26\ \mathrm{\mu s}", size=42, color=AMBER, cap="Assumption: 10 cycles per pair, with memory access"), callout("Less than a tenth of the budget", OKAY), gap=.38)
        self.show([])
        self.lines(t, [("a covariance matrix", g[0]), ("four hundred and", g[1]), ("With ten cycles", g[2]), ("less than a tenth", g[3])])

    def p_time_6(self, t):
        tab = self.table(["Resource", "Budget item", "Reserve for"], [["Processor load", "filter: 30 % of the period", "controller, radio, recording, range sensor, changes"], ["Mass", "component masses", "design changes"], ["Power", "consumers per mode", "degradation, design changes"]], dy=.95, size=26, colors={0: CYAN})
        self.show([tab.head])
        self.lines(t, [("contains a reserve", tab.r[0]), ("like mass and", tab.r[1]), ("and power", tab.r[2])])

    def p_time_7(self, t):
        self.tab = tab = self.table(["Step", "Mean, µs", "Worst case, µs", "Part of the period"], [["Propagation", "…", "…", "…"], ["Accelerometer update", "…", "…", "…"], ["Magnetometer update", "…", "…", "…"], ["Reset", "…", "…", "…"]], dy=.8, size=27)
        self.show([label("Report: cycle counter, at least 10 000 calls", CYAN, 25).move_to([CX0, -2.1, 0], aligned_edge=LEFT)])
        self.lines(t, [("The report contains", tab.head), ("for the propagation", tab.r[0]), ("each update", tab.r[1], tab.r[2]), ("the reset", tab.r[3])])

    def p_time_8(self, t):
        r = np.random.default_rng(9)
        k = np.arange(100)
        c = 60 + 3 * r.random(100) + np.where(k % 10 == 0, 110, 0) + np.where(r.random(100) < .08, 25, 0)
        p = Plot((CX0, 1.0, CY0, 2.6), (0, 100), (0, 320), "Cycle", "Execution time, µs", [0, 20, 40, 60, 80, 100], [0, 100, 200, 300])
        g = self.right(bullet("Most cycles: propagation only", CYAN, mark=CYAN), bullet("Updates coincide, interrupts, wait states", AMBER, mark=AMBER), bullet("Mean: processor load"), callout("Worst case: deadline", ERR))
        self.c, self.p = c, p
        bars = VGroup(*[Line(*p.at([i, i], [0, v]), color=AMBER if v > 100 else CYAN, stroke_width=3) for i, v in zip(k, c)])
        self.show([p, self.simulated((.8, 2.55), "example")])
        self.lines(t, [("In some cycles", bars, g[0]), ("all the updates", g[1]), ("The mean describes", p.line([0, 100], [c.mean()] * 2, INK, dash=True), g[2]), ("the deadline is", p.line([0, 100], [300, 300], ERR), p.tag("limit 300 µs", 50, 300, ERR, DOWN), g[3])])

    def p_time_9(self, t):
        a, b = self.two(("Measurement", "Largest value so far", "Not a proven upper limit", callout("Covered by the margin of the budget", AMBER)), ("Static analysis", "Safety-critical software", "Upper limit from the compiled code"))
        self.show([])
        self.lines(t, [("A measured maximum", a[0]), ("the largest value", a[1], a[2]), ("contains a margin", a[3]), ("For safety critical", b[0], b[1]), ("a static analysis", b[2])])

    def p_time_10(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.2), eq(r"600\ \mathrm s \cdot 1\ \mathrm{kHz} = 600\,000\ \text{cycles}", size=46, cap="Continuous run, at least 10 min"), eq(r"\text{missed samples} = 0", size=46, color=OKAY, cap="Acceptance criterion"), callout("Counter in the telemetry: a violation is detected during the run."), gap=.6)
        self.show([])
        self.lines(t, [("at least ten minutes", g[0]), ("must be zero", g[1]), ("part of the telemetry", g[2])])

    def p_time_11(self, t):
        tab = self.table(["Cause of an exceeded budget", "Indication"], [["Double-precision constant", "one step many times slower than estimated"], ["Matrix product with many zeros", "cycles far above the necessary products"], ["Update rate too high", "high mean, normal worst case"]], dy=1.0, size=27)
        self.show([tab.head])
        self.lines(t, [("an accidental double", tab.r[0]), ("a matrix product", tab.r[1]), ("an update rate", tab.r[2]), ("A change without", self.mark("Optimisation only on the basis of the measured table", AMBER, y=-2.2))])

    def p_time_12(self, t):
        self.results(t, ("the period is", "Period 1 ms at 1 kHz", CYAN), ("thirty percent of", "Filter: at most 30 % of the period in the worst case", CYAN), ("Each step is", "At least 10 000 calls per step, mean and maximum in the report", AMBER), title="Timing budget")

    # -- 7 evidence ----------------------------------------------------------------------------------------------------
    def p_val_1(self, t):
        i, n, ln = self.three()
        self.show([i, *n, *ln])
        g = self.ledger((2.5, CX1, CY0, 2.3), bullet("Embedded filter equals the reference", OKAY, mark=OKAY), bullet("Wrong sign in the reference: in all three", ERR, mark=ERR), gap=.5)
        self.lines(t, [("the embedded filter equals", g[0]), ("all three contain", g[1])])

    def p_val_2(self, t):
        a, b = self.two(("Verification", "Implementation equals the specification", "Back-to-back test"), ("Validation", "Filter meets its purpose on this vehicle", "Other tests necessary"))
        self.show([])
        self.lines(t, [("a verification of", a[0], a[1], a[2]), ("a validation of", b[0], b[1], b[2]), ("each statement needs", self.mark("Test report: each statement with the test that supports it", AMBER, y=-2.2))])

    def p_val_3(self, t):
        self.tab = tab = self.table(["Test", "True state", "Limit"], [["Monte Carlo simulation", "known", "modelled errors only"], ["Back-to-back test", "not necessary", "errors of the reference"], ["Physical reference", "independent angle", "few static cases"]], dy=.95, size=28)
        self.show([tab.head])
        self.lines(t, [("a Monte Carlo", tab.r[0][:2]), ("only the errors that", tab.r[0][2:], tab.r[1])])

    def p_val_4(self, t):
        g = self.mark("Rotation by 90° against a machinist's square, then back to the start position", CYAN, y=-2.05)
        self.lines(t, [("an independent physical", self.tab.r[2]), ("rotated by ninety", g), ("returned to the start", self.mark("Estimate compared with 90° and with the start value", OKAY, y=-2.9))])

    def p_val_5(self, t):
        a, b = self.two(("Found only with the physical reference", "Exchanged axis", "Sensor mounted differently than assumed", "Scale factor error"), ("Satellite, before the launch", "Alignment measurement", "End-to-end polarity test"))
        self.show([a[0]])
        self.lines(t, [("an exchanged axis", a[1]), ("a sensor that is", a[2]), ("a scale factor", a[3]), ("the alignment measurement", b[0], b[1]), ("polarity test", b[2])])

    def p_val_6(self, t):
        c = self.chain(["Constant filter error", "Attitude controller", "Constant attitude error"], 1.3, h=1.2, gap=1.0, colors={0: ERR, 2: ERR})
        self.show([])
        self.lines(t, [("the estimate controls", c[1]), ("A constant attitude", c[0]), ("becomes a constant", c[2]), ("the controller can't", self.mark("Not detectable by the controller", ERR, y=-.6)), ("The physical reference", self.mark("Physical reference: precondition for the first run with propellers", OKAY, y=-1.7))])

    def p_val_7(self, t):
        self.results(t, ("The back to back", "Back-to-back test: the implementation equals the reference", CYAN), ("The simulation shows", "Simulation: the filter is consistent", CYAN), ("The physical reference", "Physical reference: the filter matches this vehicle", CYAN), title="Scope of the evidence")

    # -- summary -------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.tab = tab = self.table(["Step", "Element changed", "Evidence"], [["Port", "language, numeric type", "unit tests, A against B"], ["Target", "processor", "B against C, 30 % budget"], ["Live operation", "sensors", "innovations, missed samples"], ["Validation", "physical reference", "angle of 90°"]], dy=.85, size=28)
        self.show([tab.head])
        self.lines(t, [("The first step", tab.r[0]), ("the second one the", tab.r[1]), ("the third one the", tab.r[2])])

    def p_recap_2(self, t):
        self.lines(t, [("Single precision is", self.mark("Single precision sufficient, critical operations known", CYAN, y=-2.4))])

    def p_recap_3(self, t):
        self.lines(t, [("doesn't replace a test", self.tab.r[3])])

    def p_recap_4(self, t):
        self.g = g = self.ledger((-5.8, 5.8, CY0, 2.2), head("Lab in Module 6"), bullet("Effort: 8 to 12 hours, over 1 to 2 weeks"), bullet("Design on paper first"), bullet("Tolerances defined before the first test"), callout("Next video: attitude control on a test stand, identification of the plant, step response"), gap=.45)
        self.show([g[0]])
        self.lines(t, [("eight to twelve", g[1]), ("the design on paper", g[2]), ("the tolerances defined", g[3])])

    def p_recap_5(self, t):
        t.at("The next video", self.g[4])
