"""h01.L6 - MEKF on a microcontroller: the pictures.

The words are in L6_mekf_on_target.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). No code is shown: the learner ports the filter. Curves that look like
measurements are simulated and marked. Sources: L6_mekf_on_target.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

# the numbers that the voice says
assert abs(4e-7 * np.pi * 5 / (2 * np.pi * .02) * 1e6 - 50) < 1e-6 and .01 * 600 == 6
assert np.spacing(np.float32(8192)) == 2 ** -10 and 8192 // 60 == 136 and round(8192 / 60) == 137 and round(2 ** -24 * 1e8) == 6
assert round(np.degrees(5e-4), 2) == .03 and .3 < 1.6e-4 / 5e-4 < .34 and 168e6 / 1000 == 168000 and .3 * 168000 == 50400
assert 2 * 6 ** 3 == 432 and 600 * 1000 == 600000


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {}

    # ------------------------------------------------------------------ helpers
    def abc_(self, y=.8, colors=(SENSE, KEY, GOOD), k=(0, 1, 2)):
        """The three implementations."""
        return ok(VGroup(*[self.block(("A: Python", "B: C, computer", "C: C, target")[i], (-4.2 + 4.2 * i, y), colors[i], 3.8, 1.2, 40) for i in k]))

    def rel_(self, i, s, color, y=.8):
        """The relation between the implementations i and i + 1."""
        x = -2.1 + 4.2 * i
        return ok(VGroup(Line([x - 1.4, y - .95, 0], [x + 1.4, y - .95, 0], color=color, stroke_width=6), txt(s, 38, color).move_to([x, y - 1.4, 0])))

    # ============================================================ 0 - scope of the lab
    def p_open_1(self, t):
        self.top("Module 6: MEKF on the flight controller")
        self.flow(t, [("as a Python program", "Python, simulation", SENSE), ("port it to C", "port to C", KEY), ("run it on the flight", "target, 1 kHz", GOOD)], .2, -6.0, 6.0, 1.6, .9, 42)

    def p_open_2(self, t):
        self.top("required evidence")
        self.points(t, [("gives the same result", "same result as the reference", KEY), ("meets its deadline", "deadline met in every cycle", KEY)], -4.6, .8, 1.3, 50)

    def p_open_3(self, t):
        self.top("contents")
        self.points(t, [("the magnetometer", "magnetometer"), ("the design for the target", "design for the target"), ("the port and its unit", "port, back-to-back test"), ("the live operation", "live operation, timing budget"), ("the scope of each piece", "scope of the evidence")], -4.2, 1.3, .95, 44)

    def p_open_4(self, t):
        self.top("verification sequence of flight software")
        self.flow(t, [("in the simulation", "model", SENSE), ("as compiled code", "software", KEY), ("on the target processor", "processor", POWER), ("with the real sensors", "hardware", GOOD)], .5, -6.2, 6.2, 1.3, .6, 42)
        t.at("in the loop", FadeIn(T("… in the loop", 0, -1.1, 44)))

    def p_open_5(self, t):
        self.top("objectives")
        self.points(t, [("select the numeric type", "select the numeric type and the schedule"), ("a back to back test", "plan a back-to-back test"), ("the worst case execution", "measure the worst-case execution time"), ("which test proves", "state which test proves which property", GOOD)], -5.2, 1.2, 1.05, 42)

    # ============================================================ 1 - magnetometer
    def p_mag_1(self, t):
        self.top("observability of the attitude")
        self.spec(t, [("propagates the attitude", "gyroscope", "propagation", SENSE), ("One direction determines", "accelerometer", "roll and pitch", GOOD), ("the yaw angle", "yaw", "not observable", BAD), ("a second direction", "magnetometer", "roll, pitch and yaw", KEY)], -4.8, .2, 5.0, 1.2, 1.0, 44)

    def p_mag_2(self, t):
        self.top("two options")
        self.spec(t, [("you add a magnetometer", "with magnetometer", "all angles observable", GOOD), ("you omit it", "without", "yaw drifts, variance increases", BAD)], -5.6, -.8, 5.8, .8, 1.3, 44)

    def p_mag_3(self, t):
        g, P = self.chart((-5.6, -1.9), 6.8, 4.0, (0, 10), (0, 7), "min", "yaw (deg)")
        x = np.linspace(0, 10, 60)
        self.show([FadeIn(g)], rt=.4)
        t.at("the yaw error reaches", Create(self.curve(P, x, .6 * x, BAD, 7)), FadeIn(T("10 min: 6 deg", 4.2, 1.4, 38, BAD)), rt=1.0)
        t.at("the reported standard deviation", Create(self.curve(P, x, .5 * np.sqrt(x), SENSE, 7)), FadeIn(T("reported σ", 4.0, .4, 38, SENSE)), rt=.8)
        t.at("the filter is inconsistent", FadeIn(T("inconsistent", 4.0, -.8, 44, KEY)))

    def p_mag_4(self, t):
        self.show([FadeIn(self.whoop_top((-3.6, -.2), 1.1))], rt=.3)
        t.at("how large are", FadeIn(T("disturbances?", 3.0, .3, 50, KEY)))

    def p_mag_5(self, t):
        self.top("supply line of the battery")
        t.at("A straight wire", FadeIn(tex(r"B = \frac{\mu_0 I}{2\pi r}", size=62).move_to([-3.4, .6, 0])))
        t.at("five amperes", FadeIn(tex(r"\frac{\mu_0 \cdot 5\ \mathrm{A}}{2\pi \cdot 2\ \mathrm{cm}} = 50\ \mu\mathrm{T}", size=60, color=BAD).move_to([2.6, .6, 0])))
        t.at("The field of the Earth", FadeIn(T("Earth: 30 to 60 µT", 0, -1.3, 46, GOOD)))

    def p_mag_6(self, t):
        self.top("reduction of the disturbance")
        g, P = self.chart((-5.6, -2.1), 6.2, 3.8, (1, 5), (0, 1.05), "distance", "field")
        x = np.linspace(1, 5, 60)
        self.points(t, [("both wires are close", "twisted pair", GOOD)], 1.6, 1.0, 1, 44)
        t.at("the field decreases", FadeIn(g), rt=.5)
        t.at("For a single wire", Create(self.curve(P, x, 1 / x, BAD, 7)), FadeIn(tex(r"\text{one wire: } 1/r", size=48, color=BAD).move_to([3.7, 0, 0])), rt=.8)
        t.at("for a pair of wires", Create(self.curve(P, x, 1 / x ** 2, GOOD, 7)), FadeIn(tex(r"\text{pair: } 1/r^2", size=48, color=GOOD).move_to([3.7, -1.0, 0])), rt=.8)

    def p_mag_7(self, t):
        self.show([FadeIn(self.whoop((-3.6, -.6), 1.15, props=False))], rt=.3)
        t.at("on top of the frame", FadeIn(ok(VGroup(Rectangle(width=.9, height=.22, color=KEY, stroke_width=4, fill_color=DARK, fill_opacity=1), Line(.11 * DOWN, .5 * DOWN, color=GREY_B, stroke_width=5)).move_to([-3.6, .5, 0]))), FadeIn(T("magnetometer", -3.6, 1.15, 36, KEY)))
        self.points(t, [("the battery line and the motors", "far from battery line and motors", GOOD), ("with a boom", "satellites: boom"), ("switching the magnetic torquers", "or torquers off while measuring")], -.6, .9, 1.15, 40)

    def p_mag_8(self, t):
        self.top("calibration")
        self.spec(t, [("hard iron and soft iron", "removes", "hard iron, soft iron", GOOD), ("in the final position", "condition", "final position, battery installed", KEY), ("steel structures", "remains", "field distortion of the building", BAD)], -5.2, -1.6, 5.6, 1.0, 1.15, 44)

    def p_mag_9(self, t):
        self.top("two chips, identical boards")
        t.at("Two different magnetometer", FadeIn(self.block("HMC5883L", (-3.2, 1.0), SENSE, 4.6, 1.1, 44)), FadeIn(self.block("QMC5883L", (3.2, 1.0), KEY, 4.6, 1.1, 44)))
        t.at("read the identification", FadeIn(T("read the identification first", 0, -.6, 44, GOOD)))
        t.at("they have no meaning", FadeIn(T("wrong driver: values without meaning", 0, -1.6, 42, BAD)))

    def p_mag_10(self, t):
        self.top("key points")
        self.points(t, [("yaw is unobservable", "without: yaw unobservable, variance grows"), ("the position on the vehicle", "with: position and calibration decide"), ("Document which option", "document the option", GOOD)], -5.4, 1.0, 1.2, 44)

    # ============================================================ 2 - design
    def p_des_1(self, t):
        self.top("decisions before the first line of code")
        self.points(t, [("The numeric type", "numeric type"), ("the memory layout", "memory layout"), ("the schedule", "schedule")], -3.0, .9, 1.2, 50)

    def p_des_2(self, t):
        self.top("numeric type")
        self.spec(t, [("in double precision", "double", "16 digits, emulated in software", BAD), ("single precision only", "single", "7 digits, in hardware", GOOD)], -5.2, -2.2, 5.6, .8, 1.3, 46)

    def p_des_3(self, t):
        self.show([FadeIn(T("single precision", 0, 1.0, 52, GOOD))], rt=.3)
        t.at("sufficient", FadeIn(T("sufficient for an attitude filter?", 0, -.4, 46, KEY)))

    def p_des_4(self, t):
        self.top("test of the propagation (simulated)")
        self.spec(t, [("A simulated motion", "motion", "2 min at 1 kHz"), ("one hundred and twenty thousand", "steps", "120 000"), ("one hundredth of a degree", "difference double, single", "0.01 deg", GOOD)], -5.4, 1.4, 5.4, 1.0, 1.15, 44)

    def p_des_5(self, t):
        self.top("critical operations")
        self.points(t, [("the subtraction of nearly", "difference of nearly equal numbers", BAD), ("the addition of a very small", "small number added to a large one", BAD)], -5.0, 1.3, .95, 42)
        self.points(t, [("the normalisation", "quaternion normalisation"), ("the symmetry", "symmetry of the covariance"), ("the small terms", "small terms in the process noise")], -5.0, -.6, .95, 42)

    def p_des_6(self, t):
        self.top("example: time in seconds, single precision")
        self.eqs(t, [("twenty four bits", r"\text{24-bit significand}"), ("two hours and seventeen", r"t \ge 2^{13}\ \mathrm{s} = 2\ \mathrm{h}\ 17\ \mathrm{min}:\quad \text{step} = 2^{-10}\ \mathrm{s} \approx 1\ \mathrm{ms}", BAD)], 0, 1.0, 1.3, 54)
        t.at("must be an integer", FadeIn(T("time stamp: integer", 0, -1.7, 46, GOOD)))

    def p_des_7(self, t):
        self.top("memory layout")
        t.at("The covariance matrix", FadeIn(ok(VGroup(*[Square(.42, color=SENSE, stroke_width=4, fill_color=SENSE, fill_opacity=.45 if i // 3 == j // 3 else .15).move_to([-5.0 + .46 * j, 1.0 - .46 * i, 0]) for i in range(6) for j in range(6)]))), FadeIn(T("covariance, 6 × 6", -3.85, -2.0, 36, SENSE)))
        self.points(t, [("no dynamic memory", "no dynamic memory", GOOD), ("can't run out", "cannot run out", GOOD), ("Coding rules", "usual rule for flight software")], -.8, .9, 1.1, 42)

    def p_des_8(self, t):
        self.top("schedule")
        t.at("The propagation runs", FadeIn(self.lane(.9, [(k / 20 + .008, k / 20 + .03) for k in range(20)], color=SENSE)), FadeIn(T("propagation, 500 to 1000 Hz", -3.0, 1.5, 34, SENSE)))
        t.at("run at a lower rate", FadeIn(self.lane(-.9, [(.03, .09), (.53, .59)], color=KEY)), FadeIn(T("vector updates, 50 to 100 Hz", -3.0, -.3, 34, KEY)), FadeIn(T("not to scale", 4.8, -1.6, 30, GREY_B)))

    def p_des_9(self, t):
        self.top("reason and effect")
        self.spec(t, [("only the gyroscope measures", "fast motion", "gyroscope, high rate", SENSE), ("The slow error of the bias", "slow bias error", "vector updates, low rate", KEY), ("reduces the computing load", "mean load", "reduced", GOOD), ("not the peak", "peak load", "unchanged", BAD)], -5.0, -.2, 5.4, 1.2, 1.0, 44)

    def p_des_10(self, t):
        self.top("key points")
        self.points(t, [("Select single precision", "single precision, list of critical operations"), ("Fix all sizes", "fixed sizes"), ("separate the fast", "fast propagation, slow updates", GOOD)], -5.4, 1.0, 1.2, 44)

    # ============================================================ 3 - port
    def p_port_1(self, t):
        self.top("a direct step to the board changes")
        self.points(t, [("The language", "language", BAD), ("the numeric type", "numeric type", BAD), ("the compiler", "compiler", BAD)], -4.6, 1.1, 1.05, 46, 4.4)
        self.points(t, [("the processor", "processor", BAD), ("the sensor", "sensor", BAD), ("the timing", "timing", BAD)], 1.0, 1.1, 1.05, 46)

    def p_port_2(self, t):
        self.top("filter without access to the hardware")
        t.at("in separate files", FadeIn(self.block("filter core (C)", (0, 1.0), KEY, 5.0, 1.2, 46)))
        t.at("for the computer", FadeIn(self.block("computer", (-3.2, -1.2), SENSE, 4.2, 1.1, 42)), FadeIn(ok(arrow2([-1.2, .35, 0], [-2.6, -.6, 0], WHITE, sw=7, tip=.2))))
        t.at("for the flight controller", FadeIn(self.block("flight controller", (3.2, -1.2), GOOD, 4.2, 1.1, 42)), FadeIn(ok(arrow2([1.2, .35, 0], [2.6, -.6, 0], WHITE, sw=7, tip=.2))))

    def p_port_3(self, t):
        self.top("an architecture decision")
        t.at("The estimator is independent", FadeIn(self.block("estimator", (0, 1.1), KEY, 8.4, 1.0, 46)))
        for w, s, x in (("of the driver", "driver", -3.0), ("the processor", "processor", 0), ("the operating system", "OS", 3.0)):
            t.at(w, FadeIn(self.block(s, (x, -.4), GREY_B, 2.7, 1.0, 40)), rt=.4)
        t.at("the verified core", FadeIn(T("new hardware: the core remains", 0, -1.9, 42, GOOD)))

    def p_port_4(self, t):
        self.top("test on the computer")
        t.at("receive identical inputs", FadeIn(self.block("input", (-4.8, .4), WHITE, 2.4, 1.0, 40)), FadeIn(self.block("Python", (-.6, 1.2), SENSE, 3.0, 1.0, 42)), FadeIn(self.block("C", (-.6, -.4), KEY, 3.0, 1.0, 42)), *[FadeIn(ok(arrow2([-3.5, .4, 0], [-2.2, y, 0], WHITE, sw=6, tip=.18))) for y in (1.2, -.4)])
        t.at("the outputs are compared", FadeIn(self.block("compare", (4.4, .4), GOOD, 2.8, 1.0, 42)), *[FadeIn(ok(arrow2([1.0, y, 0], [2.9, .4, 0], WHITE, sw=6, tip=.18))) for y in (1.2, -.4)])
        t.at("One propagation", FadeIn(T("1 propagation, then 1 update", 0, -2.1, 42, GREY_A)))

    def p_port_5(self, t):
        self.top("random inputs")
        self.points(t, [("A few thousand", "a few thousand random states"), ("far more cases", "more cases than manual examples", GOOD), ("with the seed", "reproducible with the seed", GOOD)], -4.8, 1.0, 1.2, 46)

    def p_port_6(self, t):
        self.show([FadeIn(T("random inputs", 0, 1.1, 50, SENSE))], rt=.3)
        t.at("Which properties", FadeIn(T("which properties?", 0, -.3, 50, KEY)))

    def mat_(self, x, full):
        r = np.random.default_rng(4)
        return ok(VGroup(*[Square(.5, color=GREY_B, stroke_width=4, fill_color=KEY if (full or i == j) else DARK, fill_opacity=(.35 + .5 * r.random()) if (full or i == j) else 1).move_to([x + .55 * (j - 2.5), .2 - .55 * (i - 2.5), 0]) for i in range(6) for j in range(6)]))

    def p_port_7(self, t):
        self.top("excitation of all elements")
        t.at("a level vehicle", FadeIn(self.mat_(-3.2, False)), FadeIn(T("level, no bias: errors hidden", -3.2, -2.0, 34, BAD)))
        t.at("Use large rotations", FadeIn(self.mat_(3.2, True)), FadeIn(T("large rotations, full matrix", 3.2, -2.0, 34, GOOD)))

    def p_port_8(self, t):
        self.top("tolerance of a single step")
        t.at("Define the tolerance", FadeIn(T("relative difference; define the limit before the test", 0, -2.0, 36, GREY_A)))
        self.spec(t, [("are normal", "≈ 0.000 001", "rounding, single precision", GOOD), ("isn't rounding", "≈ 0.001", "mistake in the port", BAD)], -4.8, -.8, 5.2, .7, 1.3, 46)

    def p_port_9(self, t):
        self.top("key points")
        self.points(t, [("independent of the hardware", "filter independent of the hardware"), ("test it on the computer", "test on the computer first"), ("with random inputs", "random inputs, full excitation"), ("with a tolerance", "tolerance defined in advance", GOOD)], -4.8, 1.2, 1.05, 44)

    # ============================================================ 4 - back to back
    def p_btb_1(self, t):
        self.show([FadeIn(self.whoop((-3.6, -.2), 1.1, 18, props=False))], rt=.3)
        self.points(t, [("two to five minutes", "2 to 5 min, moved by hand"), ("about all three axes", "all axes, some fast rotations"), ("the raw data", "raw data with time stamps", GOOD)], -.6, 1.0, 1.15, 42)

    def p_btb_2(self, t):
        self.top("one record, three implementations")
        t.at("A is the reference", FadeIn(self.abc_(k=(0,))))
        t.at("B is the C code", FadeIn(self.abc_(k=(1,))))
        t.at("And C is the same", FadeIn(self.abc_(k=(2,))))
        t.at("in a replay mode", FadeIn(T("target in replay mode: recorded samples as input", 0, -1.2, 38, GREY_A)))

    def p_btb_3(self, t):
        g, P = self.chart((-5.8, -2.0), 7.4, 4.0, (0, 5), (0, 1), "min", "difference")
        x = np.linspace(0, 5, 160)
        r = np.random.default_rng(2)
        y = .08 + .03 * r.standard_normal(160) + np.where(x > 3.1, .35 * (x - 3.1), 0)
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("sample by sample", Create(self.curve(P, x, y, SENSE, 4)), rt=1.4)
        t.at("The time at which", FadeIn(ok(DashedLine(P(3.1, 0), P(3.1, .95), color=KEY, stroke_width=6))), FadeIn(T("start of the", 4.3, .9, 40, KEY)), FadeIn(T("difference", 4.3, .3, 40, KEY)))

    def p_btb_4(self, t):
        self.show([FadeIn(self.abc_())], rt=.3)
        t.at("A and B agree", FadeIn(self.rel_(0, "equal", GOOD)))
        t.at("C deviates", FadeIn(self.rel_(1, "different", BAD)))
        t.at("What can you", FadeIn(T("conclusion?", 0, -2.0, 48, KEY)))

    def p_btb_5(self, t):
        self.top("port correct, cause in the target")
        self.points(t, [("the compiler options", "compiler options", BAD), ("a stack overflow", "stack overflow", BAD), ("changed by an interrupt", "variable changed by an interrupt", BAD), ("damaged in the transfer", "samples damaged in the transfer", BAD)], -4.8, 1.2, 1.05, 46)

    def p_btb_6(self, t):
        self.show([FadeIn(self.abc_(1.3)), FadeIn(self.rel_(0, "different", BAD, 1.3)), FadeIn(self.rel_(1, "equal", GOOD, 1.3))], rt=.4)
        t.at("the port or the numeric", FadeIn(T("cause: port or numeric type", 0, -1.3, 44, KEY)))
        t.at("it isn't localised", FadeIn(T("two versions detect, three localise", 0, -2.2, 42, GOOD)))

    def p_btb_7(self, t):
        self.show([FadeIn(self.abc_())], rt=.3)
        t.at("five times ten", FadeIn(self.rel_(0, "≤ 0.0005 rad", KEY)))
        t.at("three hundredths", FadeIn(T("0.03 deg", -2.1, -1.2, 36, GREY_A)))
        t.at("five times smaller", FadeIn(self.rel_(1, "≤ 0.0001 rad", GOOD)))

    def p_btb_8(self, t):
        self.top("tolerance A to B and rounding")
        t.at("about a third", FadeIn(ok(VGroup(Rectangle(width=10, height=.7, color=GREY_B, stroke_width=4).move_to([0, .7, 0]), Rectangle(width=3.2, height=.7, stroke_width=0, fill_color=SENSE, fill_opacity=.9).move_to([-3.4, .7, 0])))), FadeIn(T("rounding, propagation test", -2.2, 1.4, 34, SENSE)), FadeIn(T("0.0005 rad", 4.2, 1.4, 34, GREY_A)))
        t.at("increases steadily", FadeIn(T("steady increase: systematic term", 0, -.7, 44, BAD)))
        t.at("a constant that was", FadeIn(T("e.g. a constant with too few digits", 0, -1.6, 40)))

    def p_btb_9(self, t):
        self.show([FadeIn(self.abc_(1.2))], rt=.3)
        self.spec(t, [("The pair that disagrees", "A ≠ B", "port or numeric type", KEY), ("the port or the target", "B ≠ C", "target", GOOD)], -4.0, -.8, 4.4, -.6, 1.1, 46)

    # ============================================================ 5 - live operation
    def p_live_1(self, t):
        self.top("real sensor data")
        self.flow(t, [("receives the real sensor", "sensors", SENSE), ("in the cycle of the gyroscope", "filter, 1 kHz", KEY), ("New are the timing", "attitude", GOOD)], .5, -5.8, 5.8, 1.3, 1.0, 44)
        t.at("New are the timing", FadeIn(T("same algorithm; new: timing, environment", 0, -1.3, 40, GREY_A)))

    def p_live_2(self, t):
        self.top("two data streams")
        self.spec(t, [("The telemetry contains", "telemetry", "attitude, bias, covariance, innovations", SENSE), ("fifty hertz", "", "50 Hz", SENSE), ("the raw sensor data", "raw data", "full rate", GOOD)], -5.8, -2.6, 5.8, .9, 1.1, 44)

    def p_live_3(self, t):
        self.show([FadeIn(T("estimate: recorded", 0, 1.1, 48, GOOD))], rt=.3)
        t.at("Why are the raw", FadeIn(T("why also the raw data?", 0, -.3, 50, KEY)))

    def p_live_4(self, t):
        self.top("analysis of an event")
        self.spec(t, [("they make every event", "with raw data", "reproducible, step by step", GOOD), ("Without raw data", "without", "only the symptom", BAD)], -5.0, -.8, 5.2, .9, 1.25, 46)
        t.at("after an anomaly", FadeIn(T("satellites: raw data downlink after an anomaly", 0, -1.8, 38, GREY_A)))

    def p_live_5(self, t):
        self.show([FadeIn(self.whoop((-3.6, -.4), 1.0, props=False))], rt=.3)
        t.at("Move the vehicle", FadeIn(ok(arrow2([-4.6, -1.7, 0], [-2.4, -1.7, 0], KEY, sw=11, tip=.3))), FadeIn(T("acceleration", -3.5, -2.3, 34, KEY)))
        t.at("its direction is wrong", FadeIn(ok(arrow2([-3.6, .1, 0], [-2.9, 1.7, 0], BAD, sw=11, tip=.3))), FadeIn(ok(DashedLine([-3.6, .1, 0], [-3.6, 1.8, 0], color=GOOD, stroke_width=6))))
        self.points(t, [("rejects such measurements", "measurement rejected", KEY), ("stays constant", "attitude constant", GOOD)], .4, .7, 1.2, 46)

    def p_live_6(self, t):
        self.top("normalised innovation squared (NIS)")
        t.at("compares each innovation", FadeIn(tex(r"\epsilon_\nu = \boldsymbol{\nu}^T\,\mathbf{S}^{-1}\,\boldsymbol{\nu}", size=72, color=KEY).move_to([0, .8, 0])))
        t.at("two degrees of freedom", FadeIn(T("unit vector: 2 degrees of freedom", 0, -.8, 42)))
        t.at("close to two", FadeIn(T("consistent filter: average ≈ 2", 0, -1.7, 44, GOOD)))

    def p_live_7(self, t):
        r = np.random.default_rng(6)
        g, P = self.chart((-5.8, -2.0), 6.6, 4.0, (0, 60), (0, 12), "s", "NIS")
        x = np.linspace(0, 60, 150)
        self.show([FadeIn(g), FadeIn(self.curve(P, x, np.minimum(r.chisquare(2, 150), 12), SENSE, 4)), FadeIn(ok(Line(P(0, 2), P(60, 2), color=KEY, stroke_width=6))), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("A much larger average", FadeIn(T("≫ 2: noise larger", 4.0, 1.3, 38, BAD)))
        t.at("A much smaller one", FadeIn(T("≪ 2: noise smaller", 4.0, .4, 38, BAD)), FadeIn(T("than assumed", 4.0, -.2, 38, GREY_A)))
        t.at("state the fraction", FadeIn(T("state, explain", 4.0, -1.3, 40, KEY)))

    def p_live_8(self, t):
        self.top("health indicators on board")
        self.spec(t, [("The norm of the quaternion", "quaternion norm", "= 1", GOOD), ("the smallest eigenvalue", "smallest eigenvalue of P", "> 0", GOOD)], -5.2, 2.4, 5.0, .9, 1.25, 46)
        t.at("an early warning", FadeIn(T("drift: early warning", 0, -1.8, 44, KEY)))

    def p_live_9(self, t):
        self.top("key points")
        self.points(t, [("at a low rate", "estimate: low rate; raw data: full rate"), ("Verify the consistency", "consistency with the NIS"), ("monitor the quaternion", "quaternion norm, covariance on board", GOOD)], -5.2, 1.0, 1.2, 44)

    # ============================================================ 6 - timing
    def p_time_1(self, t):
        self.top("deadline")
        t.at("It must finish", FadeIn(self.lane(.6, [(k / 4 + .004, k / 4 + .09) for k in range(4)], color=KEY, h=.8)), *[FadeIn(ok(Line([-6 + 3 * k, -.1, 0], [-6 + 3 * k, 1.4, 0], color=SENSE, stroke_width=6))) for k in range(5)], FadeIn(T("sample", -5.3, 1.7, 32, SENSE)), FadeIn(T("filter", -5.4, -.5, 32, KEY)))
        t.at("in every cycle", FadeIn(T("before the next sample, in every cycle", 0, -1.7, 42)))

    def p_time_2(self, t):
        self.top("cycles per sample")
        self.eqs(t, [("one hundred and sixty eight thousand", r"\frac{168\ \mathrm{MHz}}{1\ \mathrm{kHz}} = 168\,000\ \mathrm{cycles}", KEY)], 0, .4, 1, 66)

    def bar_(self, y=.6, used=.3):
        return ok(VGroup(Rectangle(width=12, height=.9, color=GREY_B, stroke_width=4).move_to([0, y, 0]), Rectangle(width=12 * used, height=.9, stroke_width=0, fill_color=KEY, fill_opacity=.9).move_to([-6 + 6 * used, y, 0])))

    def p_time_3(self, t):
        self.top("one period: 1 ms")
        t.at("thirty percent", FadeIn(self.bar_()), FadeIn(T("filter ≤ 30 %, worst case", -3.0, -.3, 38, KEY)))
        t.at("fifty thousand cycles", FadeIn(T("50 000 cycles = 300 µs", 0, -1.6, 46)))

    def p_time_4(self, t):
        self.top("estimate for the covariance propagation")
        self.eqs(t, [("four hundred and thirty two", r"\boldsymbol\Phi\,\mathbf{P}\,\boldsymbol\Phi^T:\quad 2 \cdot 6^3 = 432\ \text{products}"), ("four thousand three hundred", r"432 \times 10\ \mathrm{cycles} \approx 4300\ \mathrm{cycles} = 26\ \mu\mathrm{s}", KEY)], 0, .9, 1.4, 56)
        t.at("the budget is realistic", FadeIn(T("assumption: 10 cycles per pair; single precision", 0, -1.9, 36, GREY_A)))

    def p_time_5(self, t):
        self.show([FadeIn(self.bar_(.9))], rt=.3)
        t.at("thirty percent", FadeIn(T("why only 30 %?", 0, -.7, 50, KEY)))

    def p_time_6(self, t):
        g = self.bar_(1.4)
        self.show([FadeIn(g)], rt=.3)
        self.points(t, [("The attitude controller", "attitude controller"), ("the radio link", "radio link, recording, range sensor"), ("A reserve is", "reserve for changes", GOOD)], -4.4, .2, 1.0, 44)
        t.at("like mass and power", FadeIn(T("a budget with a margin, like mass and power", 0, -2.8, 36, GREY_A)))

    def p_time_7(self, t):
        self.top("measurement with the cycle counter")
        self.points(t, [("before and after each step", "read before and after each step"), ("ten thousand calls", "≥ 10 000 calls"), ("the mean and the worst case", "mean and worst case"), ("separately for", "per step: propagation, updates, reset", GOOD)], -5.0, 1.2, 1.05, 44)

    def p_time_8(self, t):
        self.show([FadeIn(T("≥ 10 000 calls", 0, 1.0, 52, SENSE))], rt=.3)
        t.at("not one", FadeIn(T("why not one?", 0, -.4, 50, KEY)))

    def p_time_9(self, t):
        r = np.random.default_rng(3)
        v = np.concatenate([r.normal(60, 4, 9000), r.normal(150, 7, 900), r.normal(178, 5, 60)])
        h, e = np.histogram(v, np.arange(40, 200, 5))
        g, P = self.chart((-5.8, -2.0), 7.2, 3.9, (0, 220), (0, 4), "µs", "number (log)")
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        b = [Rectangle(width=.15, height=max(.02, 3.9 / 4 * np.log10(max(n, 1))), stroke_width=0, fill_color=SENSE, fill_opacity=.9).move_to(P(x + 2.5, .5 * np.log10(max(n, 1)))) for x, n in zip(e, h) if n > 0]
        t.at("only the propagation", FadeIn(ok(VGroup(*b))), rt=.8)
        t.at("The mean describes", FadeIn(T("mean: load", 4.2, .9, 42, SENSE)))
        t.at("the worst case", FadeIn(ok(DashedLine(P(195, 0), P(195, 3.6), color=BAD, stroke_width=6))), FadeIn(T("maximum: deadline", 4.2, 0, 38, BAD)))

    def p_time_10(self, t):
        self.top("measured maximum")
        self.points(t, [("a proven upper limit", "not a proven upper limit", BAD), ("a large margin", "therefore: a large margin", GOOD), ("a static analysis", "safety critical: static analysis in addition")], -5.0, 1.0, 1.2, 46)

    def p_time_11(self, t):
        self.top("continuous run")
        self.spec(t, [("ten minutes", "duration", "≥ 10 min"), ("six hundred thousand", "cycles", "600 000"), ("the counter of missed", "missed samples", "0", GOOD)], -4.4, 1.2, 4.4, 1.0, 1.15, 48)

    def p_time_12(self, t):
        self.top("if the budget is exceeded")
        self.points(t, [("an accidental double", "accidental double precision constant", BAD), ("with many zeros", "products with many zeros", BAD), ("an update rate", "update rate too high", BAD), ("A change without", "measure before each change", GOOD)], -5.0, 1.2, 1.05, 44)

    def p_time_13(self, t):
        self.show([FadeIn(self.bar_(1.5))], rt=.3)
        self.points(t, [("thirty percent", "worst case ≤ 30 % of 1 ms"), ("at least ten thousand", "≥ 10 000 calls per step"), ("the mean and the maximum", "report mean and maximum", GOOD)], -4.4, .1, 1.05, 46)

    # ============================================================ 7 - scope of the evidence
    def p_val_1(self, t):
        self.show([FadeIn(T("A = B = C", 0, 1.3, 52, GOOD)), FadeIn(T("timing correct", 0, .3, 48, GOOD))], rt=.3)
        t.at("Does this prove", FadeIn(T("attitude correct?", 0, -1.2, 50, KEY)))

    def p_val_2(self, t):
        self.top("a wrong sign in the reference")
        t.at("all three contain it", FadeIn(self.abc_(.9, (BAD, BAD, BAD))))
        t.at("verification of the implementation", FadeIn(T("verification of the implementation", 0, -.9, 44, GOOD)))
        t.at("not validation", FadeIn(T("not a validation of the filter", 0, -1.8, 44, BAD)))

    def p_val_3(self, t):
        self.top("Monte Carlo simulation (module project)")
        self.points(t, [("the true state is known", "true state known: consistency", GOOD), ("only the errors that", "only the modelled errors", BAD)], -4.6, .8, 1.3, 48)

    def p_val_4(self, t):
        self.show([FadeIn(ok(Line([-6.0, -1.6, 0], [-.6, -1.6, 0], color=GREY_B, stroke_width=8))), FadeIn(ok(Polygon([-4.9, -1.55, 0], [-4.9, 1.7, 0], [-4.5, 1.7, 0], [-4.5, -1.15, 0], [-1.6, -1.15, 0], [-1.6, -1.55, 0], color=GREY_B, stroke_width=4, fill_color=GREY_D, fill_opacity=.8)))], rt=.4)
        t.at("by ninety degrees", FadeIn(ok(ArcBetweenPoints([-2.0, -.8, 0], [-4.2, 1.3, 0], angle=1.2, color=KEY, stroke_width=9))), FadeIn(T("90 deg", -2.2, .9, 42, KEY)))
        self.points(t, [("compare the estimate", "compare the estimate"), ("return to the start", "return to the start position"), ("the estimate returns as well", "estimate returns?", GOOD)], .2, .9, 1.15, 40)

    def p_val_5(self, t):
        self.top("found only by this test")
        self.points(t, [("An exchanged axis", "exchanged axis", BAD), ("mounted differently", "different mounting", BAD), ("a scale factor error", "scale factor error", BAD)], -4.0, 1.1, 1.05, 46)
        t.at("polarity test", FadeIn(T("satellite: alignment, end-to-end polarity test", 0, -2.2, 40, GOOD)))

    def p_val_6(self, t):
        self.top("next lab: the estimate controls the motors")
        self.flow(t, [("A constant attitude error", "error of the filter", BAD), ("becomes a constant", "error of the vehicle", BAD), ("can't detect it", "not detected by the controller", KEY)], .2, -6.0, 6.0, 1.7, .8, 40)

    def p_val_7(self, t):
        self.top("three tests, three questions")
        self.spec(t, [("Back to back", "back to back", "equal to the reference?", SENSE), ("Simulation", "simulation", "filter consistent?", KEY), ("Physical reference", "physical reference", "matches this vehicle?", GOOD)], -5.0, -.2, 5.4, 1.0, 1.15, 46)

    # ============================================================ 8 - summary
    def p_recap_1(self, t):
        self.top("one change per step")
        self.flow(t, [("The language and", "language, numeric type", SENSE), ("then the processor", "processor", KEY), ("then the sensors", "sensors", GOOD)], .2, -6.0, 6.0, 1.6, .9, 42)

    def p_recap_2(self, t):
        self.top("results")
        self.points(t, [("Single precision", "single precision: sufficient"), ("localises a fault", "three implementations: fault localised"), ("the worst case execution", "worst case: measured", GOOD)], -4.8, 1.0, 1.2, 46)

    def p_recap_3(self, t):
        self.show([FadeIn(T("always record the raw data", 0, 1.0, 50, KEY))], rt=.3)
        t.at("a reproducible event", FadeIn(T("only a reproducible event can be analysed", 0, -.4, 42)))

    def p_recap_4(self, t):
        self.top("lab in Module 6")
        self.points(t, [("eight to twelve hours", "8 to 12 h over 1 to 2 weeks"), ("the design on paper", "start with the design on paper", GOOD), ("define the tolerances", "tolerances before the first test", GOOD)], -4.6, 1.0, 1.2, 46)

    def p_recap_5(self, t):
        self.top("next video: attitude control on a test stand")
        self.points(t, [("the identification", "identification of the plant"), ("the comparison", "step response: measurement, simulation")], -5.2, .8, 1.3, 46)
