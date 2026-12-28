"""h01.L3 - IMU bring-up: the pictures.

The words are in L3_imu_bringup.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). No code and no register values are shown: the learner writes the firmware.
Curves that look like measurements are simulated and marked. Sources: L3_imu_bringup.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

# the numbers that the voice says
LSB_MAX, LSB_MIN = 2000 / 2 ** 15, 15.625 / 2 ** 15
DELAY = [1e3 / (2 * np.pi * f) for f in (100, 25)]
assert np.isclose(300 * 5e-6, .0015) and round(LSB_MAX, 3) == .061 and .0004 < LSB_MIN < .0005
assert [round(x, 1) for x in DELAY] == [1.6, 6.4] and round(15 * 8 / 10e6 * 1e6) == 12 and round(12 / 168e6 * 1e9) == 71
assert round(2 ** 16 / 1e3) == 66 and int(2 ** 32 / 6e7) == 71 and round(np.sqrt(1e-5) * 1e3, 1) == 3.2
assert round(360 / 86164 * 60, 2) == .25 and round(9.81 * np.sin(np.radians(1)), 2) == .17


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {}

    # ============================================================ 0 - scope of the lab
    def p_open_1(self, t):
        self.show([FadeIn(self.board((-4.2, -.1), 1.05, on=("imu",), names=True))], rt=.3)
        t.at("bring up the inertial", FadeIn(T("Module 3: IMU bring-up", 2.4, 1.9, 42, KEY)))
        self.points(t, [("time stamped samples", "time-stamped samples"), ("the angular rate", "angular rate, specific force", SENSE), ("at one kilohertz", "1 kHz, into a log file", GOOD)], -.9, .8, 1.05, 40)

    def p_open_2(self, t):
        self.top("users of the data path")
        self.points(t, [("The noise analysis", "noise analysis", SENSE), ("the attitude filter", "attitude filter", GOOD), ("the controllers", "controllers", KEY)], -6.0, 1.1, 1.0, 40, 4.6)
        t.at("An error that you leave", FadeIn(T("an error here appears as", 3.0, 1.1, 36, GREY_A)))
        self.points(t, [("a strange noise", "strange noise", BAD), ("a filter divergence", "filter divergence", BAD), ("a loss of stability", "loss of stability", BAD)], .9, .2, .9, 38)

    def p_open_3(self, t):
        self.top("contents")
        t.at("no code", FadeIn(T("no code, no register values", 0, 1.3, 40, BAD)))
        self.points(t, [("the architecture", "architecture of the data path"), ("the design decisions", "design decisions at each stage"), ("the evidence", "evidence that a stage works", GOOD)], -4.4, .2, 1.05, 44)

    def p_open_4(self, t):
        self.show([FadeIn(self.board((-4.2, -.1), 1.0))], rt=.3)
        self.points(t, [("a U S B cable", "power over USB only", GOOD), ("The battery stays", "no battery", GOOD), ("the speed controllers stay", "speed controllers without power", GOOD), ("the propellers stay off", "no propellers", GOOD)], -1.2, 1.6, 1.05, 40)

    def p_open_5(self, t):
        self.top("objectives")
        self.points(t, [("derive the timing", "derive the timing requirements"), ("describe the path", "describe the path to the log file"), ("design a packet format", "design a packet format"), ("verify the sampling", "verify sampling and orientation", GOOD)], -5.0, 1.2, 1.05, 42)

    # ============================================================ 1 - timing requirements
    def p_req_1(self, t):
        self.top("attitude increment of one sample")
        t.at("the increment is the rate", FadeIn(tex(r"\Delta\boldsymbol{\theta}_k = \boldsymbol{\omega}_k\,(t_{k+1}-t_k)", size=68, color=KEY).move_to([0, 1.0, 0])))
        t.at("its relative error", FadeIn(tex(r"\frac{\delta(\Delta\theta)}{\Delta\theta} = \frac{\delta\omega}{\omega} + \frac{\delta(\Delta t)}{\Delta t}", size=60).move_to([0, -1.0, 0])))

    def p_req_2(self, t):
        self.top("phone at rest, integrated for 10 s")
        self.spec(t, [("by a few degrees", "orientation error", "a few degrees", KEY), ("by several metres", "position error", "several metres", BAD)], -4.8, .4, 4.8, .9, 1.2, 46)

    def ticks(self, y, dt, color, h=.5, x0=-5.6, k=2.2):
        return ok(VGroup(Line([x0, y - h / 2, 0], [x0 + 5.2 * k, y - h / 2, 0], color=GREY_D, stroke_width=3), *[Line([x0 + k * (i + d), y - h / 2, 0], [x0 + k * (i + d), y + h / 2, 0], color=color, stroke_width=9) for i, d in enumerate(dt)]))

    def p_req_3(self, t):
        self.top("jitter")
        t.at("The first one is jitter", FadeIn(self.ticks(1.0, [0] * 6, GREY_B, .5)), FadeIn(T("true", -5.3, 1.6, 30, GREY_A)))
        t.at("The time stamp varies", FadeIn(self.ticks(-.1, [.05, -.07, .1, -.04, .08, -.06], KEY)), FadeIn(T("time stamp", -4.9, .55, 30, KEY)))
        t.at("At a rate of three hundred", FadeIn(tex(r"300\ \mathrm{deg/s} \times 5\ \mu\mathrm{s} = 0.0015^\circ", size=58).move_to([0, -1.6, 0])))

    def p_req_4(self, t):
        self.show([FadeIn(self.ticks(1.0, [.05, -.07, .1, -.04, .08, -.06], KEY))], rt=.3)
        t.at("accumulate", FadeIn(T("does the error accumulate?", 0, -.6, 48, KEY)))

    def p_req_5(self, t):
        self.top("sum of the intervals")
        t.at("The sum of the intervals", FadeIn(tex(r"\sum_{k=0}^{N-1} (t_{k+1}-t_k) = t_N - t_0", size=68, color=KEY).move_to([0, .8, 0])))
        t.at("cancel", FadeIn(T("the errors in between cancel", 0, -.8, 42, GOOD)))
        t.at("moderate jitter", FadeIn(T("moderate jitter: acceptable, if measured", 0, -1.9, 40)))

    def p_req_6(self, t):
        self.top("undetected loss: 1 of 10 samples")
        b = [k for k in range(10)]
        t.at("one sample in ten is lost", FadeIn(self.lane(1.1, [(k / 10 + .01, k / 10 + .08) for k in b if k != 6], color=SENSE)), FadeIn(ok(DashedVMobject(Rectangle(width=.84, height=.5, color=BAD, stroke_width=6).move_to([-6 + 12 * .645, 1.1, 0]), num_dashes=16))))
        t.at("eighty one degrees", FadeIn(tex(r"90^\circ \;\to\; 0.9 \times 90^\circ = 81^\circ", size=64, color=BAD).move_to([0, -.4, 0])))
        t.at("a scale factor error", FadeIn(T("looks like a scale factor error", 0, -1.8, 42, KEY)))

    def p_req_7(self, t):
        self.top("requirements")
        self.points(t, [("Every sample carries", "own time stamp for every sample", GOOD), ("every lost sample", "every loss detected and counted", GOOD), ("an unknown loss", "small known jitter: acceptable")], -5.0, 1.0, 1.2, 46)

    # ============================================================ 2 - toolchain
    def p_tool_1(self, t):
        self.top("what the first program exercises")
        self.points(t, [("The compiler", "compiler"), ("the linker script", "linker script"), ("the start up code", "start-up code")], -5.4, 1.2, 1.0, 42, 4.6)
        self.points(t, [("the clock configuration", "clock configuration"), ("the pin assignment", "pin assignment"), ("the upload", "upload")], .5, 1.2, 1.0, 42)
        t.at("the upload", FadeIn(T("LED, 1 Hz", 0, -2.0, 44, KEY)), rt=.3)

    def p_tool_2(self, t):
        self.top("source of the interval")
        self.spec(t, [("A loop depends", "counting loop", "compiler, clock, interrupts", BAD), ("The timer depends", "hardware timer", "clock only", GOOD), ("measure the period", "period over 1 min", "verifies the clock", KEY)], -5.4, -.6, 5.6, 1.1, 1.1, 42)

    def p_tool_3(self, t):
        self.show([FadeIn(self.board((-4.2, -.1), 1.0, on=("mcu",), names=True))], rt=.3)
        self.points(t, [("loaded over U S B", "upload over USB"), ("in its system memory", "boot loader in system memory"), ("The boot button", "boot button selects it"), ("remains recoverable", "always recoverable", GOOD)], -1.2, 1.6, 1.05, 40)

    def p_tool_4(self, t):
        self.top("before the first upload")
        self.points(t, [("save the firmware", "save the original firmware"), ("note its version", "or note its version"), ("your reference configuration", "reference configuration", GOOD), ("the hardware is defective", "separates hardware and software faults", GOOD)], -4.8, 1.1, 1.05, 44)

    def p_tool_5(self, t):
        self.show([FadeIn(T("change one unknown at a time", 0, 1.0, 50, KEY))], rt=.3)
        t.at("ten causes", FadeIn(T("sensor first: many possible causes", 0, -.4, 42, BAD)))
        t.at("The blinking diode", FadeIn(T("LED first: most are removed", 0, -1.4, 42, GOOD)))

    # ============================================================ 3 - SPI
    def p_spi_1(self, t):
        self.show([FadeIn(self.block("MCU", (-4.4, 0), KEY, 2.6, 3.8, 44)), FadeIn(self.block("IMU", (4.4, 0), SENSE, 2.6, 3.8, 44))], rt=.3)
        for c, s, y, d in (("A clock", "clock", 1.35, 1), ("one data line in each direction", "data to the sensor", .45, 1), ("one data line in each direction", "data from the sensor", -.45, -1), ("a chip select", "chip select", -1.35, 1)):
            a, b = [-3.0, y, 0], [3.0, y, 0]
            t.at(c, FadeIn(ok(arrow2(a, b, WHITE, sw=6, tip=.2) if d > 0 else arrow2(b, a, WHITE, sw=6, tip=.2))), FadeIn(T(s, 0, y + .3, 30, GREY_A)), rt=.4)

    def p_spi_2(self, t):
        self.top("burst read of all axes")
        self.spec(t, [("twenty four megahertz", "maximum clock", "24 MHz"), ("one hundred and twenty bits", "burst", "15 bytes = 120 bits"), ("twelve microseconds", "at 10 MHz", "12 µs", KEY), ("one percent", "share of 1 ms", "1.2 %", GOOD)], -4.8, -.2, 5.0, 1.2, 1.0, 44)

    def wave(self, y, n=9, x0=-5.0, k=1.1, h=.6, phase=0.0, color=KEY):
        p = []
        for i in range(n):
            a = x0 + k * (i + phase)
            p += [[a, y, 0], [a, y + h, 0], [a + k / 2, y + h, 0], [a + k / 2, y, 0]]
        return VMobject(color=color, stroke_width=6).set_points_as_corners([*p, [x0 + k * (n + phase), y, 0]])

    def p_spi_3(self, t):
        self.top("typical errors")
        self.points(t, [("The polarity and phase", "polarity and phase of the clock", BAD), ("the clock rate", "clock rate", BAD), ("the timing of the chip select", "timing of the chip select", BAD)], -4.8, 1.2, .95, 42)
        t.at("shifted by one bit", FadeIn(self.bits_("0 1 0 0 1 1 1 0", -1.55, GREY_A)), FadeIn(self.bits_("1 0 0 1 1 1 0 x", -2.35, BAD)))

    def bits_(self, s, y, color):
        return ok(VGroup(*[VGroup(Square(.62, color=color, stroke_width=4).move_to([-2.5 + .72 * k, y, 0]), txt(c, 34, color).move_to([-2.5 + .72 * k, y, 0])) for k, c in enumerate(s.split())]))

    def p_spi_4(self, t):
        self.top("identification register")
        t.at("who am I", FadeIn(self.block("WHO_AM_I = constant", (0, 1.0), KEY, 6.4, 1.1, 44)))
        self.points(t, [("the wiring", "wiring, clock mode", GOOD), ("the bit order", "bit order, device type", GOOD)], -3.0, -.6, 1.05, 44)

    def p_spi_5(self, t):
        self.show([FadeIn(self.block("WHO_AM_I: wrong value", (0, 1.0), BAD, 7.0, 1.2, 46))], rt=.3)
        t.at("What should", FadeIn(T("reaction of the firmware?", 0, -.8, 48, KEY)))

    def p_spi_6(self, t):
        self.top("wrong identification")
        self.points(t, [("a defined error state", "defined error state, LED code", GOOD), ("with default values", "no default values", BAD), ("repeat the access", "no silent repetition", BAD), ("a hardware or timing fault", "intermittent = hardware or timing fault")], -4.8, 1.2, 1.05, 44)

    def p_spi_7(self, t):
        self.top("second test: write and read back")
        self.flow(t, [("writes a configuration register", "write", KEY), ("reads it back", "read back", SENSE), ("the write direction works", "equal: verified", GOOD)], .3, -5.0, 5.0, 1.3, 1.2, 40)

    def p_spi_8(self, t):
        self.top("verification of the interface")
        self.points(t, [("Read a known constant", "1. read a known constant"), ("write a value", "2. write a value and read it back"), ("Any mismatch", "mismatch: visible error state", BAD)], -4.8, 1.0, 1.2, 46)

    # ============================================================ 4 - configuration
    def p_conf_1(self, t):
        self.top("three parameters")
        self.spec(t, [("The output data rate", "output data rate", "1 kHz, given by the lab", GOOD), ("the measurement range", "measurement range", "to be selected", KEY), ("the bandwidth", "filter bandwidth", "to be selected", KEY)], -5.6, -.2, 5.8, 1.1, 1.1, 42)

    def p_conf_2(self, t):
        self.top("range of the gyroscope")
        self.spec(t, [("between about sixteen", "range", "±15.6 to ±2000 deg/s", KEY), ("sixteen bits", "output word", "16 bits in each case")], -4.8, -1.0, 5.4, .9, 1.2, 46)

    def p_conf_3(self, t):
        self.top("quantisation step")
        self.eqs(t, [("sixty one thousandths", r"\frac{2000\ \mathrm{deg/s}}{2^{15}} = 0.061\ \mathrm{deg/s}", BAD), ("half a thousandth", r"\frac{15.6\ \mathrm{deg/s}}{2^{15}} \approx 0.0005\ \mathrm{deg/s}", GOOD)], 0, .9, 1.9, 58)

    def quant(self, P, step, color):
        rng = np.random.default_rng(5)
        x = np.linspace(0, 1, 160)
        y = .5 + .09 * rng.standard_normal(160)
        q = np.round(y / step) * step
        return self.curve(P, x, q, color, 4)

    def p_conf_4(self, t):
        g, P = self.chart((-5.6, -1.6), 5.2, 3.6, (0, 1), (0, 1))
        h, Q = self.chart((.6, -1.6), 5.2, 3.6, (0, 1), (0, 1))
        self.show([FadeIn(g), FadeIn(h), FadeIn(self.quant(P, .01, SENSE)), FadeIn(self.quant(Q, .22, BAD)), FadeIn(T("fine step", -3.0, -2.0, 32, SENSE)), FadeIn(T("coarse step", 3.2, -2.0, 32, BAD)), FadeIn(self.fake((5.2, 2.5)))], rt=.4)
        t.at("matters", FadeIn(T("does the step matter?", -.6, 2.5, 38, KEY)))

    def p_conf_5(self, t):
        self.top("comparison with the noise")
        t.at("The noise density", FadeIn(tex(r"N = 0.0028\ \frac{\mathrm{deg/s}}{\sqrt{\mathrm{Hz}}}", size=54).move_to([-3.2, 1.0, 0])))
        t.at("Multiplied by", FadeIn(tex(r"\sigma = N\sqrt{B_n}", size=62, color=KEY).move_to([3.2, 1.0, 0])))
        self.spec(t, [("much larger than this value", "step ≫ σ", "hides the noise", BAD), ("comparable or smaller", "step ≤ σ", "finer step brings little", GOOD)], -4.2, -.8, 4.6, -.7, 1.1, 44)

    def p_conf_6(self, t):
        self.top("saturation")
        x = np.linspace(0, 1, 120)
        y = np.sin(np.pi * x) ** 2
        g, P = self.chart((-6.0, -2.2), 6.0, 3.7, (0, 1), (0, 1.1), "time", "rate")
        t.at("If the true rate exceeds", FadeIn(g), Create(self.curve(P, x, y, GREY_B, 4)), rt=.8)
        t.at("the output saturates", Create(self.curve(P, x, np.minimum(y, .6), BAD, 8)), rt=.8)
        self.points(t, [("the maximum rate", "1. maximum rate"), ("add a margin", "2. margin"), ("check the quantisation", "3. check the quantisation")], 1.0, .9, 1.0, 40)

    def p_conf_7(self, t):
        self.top("filter on the chip")
        self.spec(t, [("prevents aliasing", "benefit", "less aliasing", GOOD), ("a larger group delay", "cost", "group delay", BAD), ("the budget of the control loop", "", "part of the loop budget", BAD)], -4.4, -.8, 4.8, 1.1, 1.1, 46)

    def p_conf_8(self, t):
        self.top("delay of a first-order low pass, slow signals")
        t.at("one divided by two pi", FadeIn(tex(r"\tau = \frac{1}{2\pi f_c}", size=64, color=KEY).move_to([0, 1.1, 0])))
        self.spec(t, [("At one hundred hertz", "100 Hz", "1.6 ms", GOOD), ("At twenty five hertz", "25 Hz", "6.4 ms", BAD)], -2.8, .6, 2.8, -.5, 1.0, 46)
        t.at("from the datasheet", FadeIn(T("chip filter: take the delay from the datasheet", 0, -2.5, 36, GREY_A)))

    def p_conf_9(self, t):
        self.top("configuration baseline")
        self.points(t, [("Document each setting", "setting"), ("with its reason", "reason"), ("the section of the datasheet", "section of the datasheet"), ("an old log file", "needed to interpret old logs", GOOD)], -3.6, 1.2, 1.05, 44)

    def p_conf_10(self, t):
        self.top("key points")
        self.points(t, [("The range follows", "range: maximum rate, then noise"), ("The bandwidth", "bandwidth: aliasing or delay"), ("Each setting", "record each setting with its reason", GOOD)], -5.0, 1.4, 1.3, 46)

    # ============================================================ 5 - interrupt and time stamp
    def p_irq_1(self, t):
        self.top("detection of a new sample")
        self.spec(t, [("With polling", "polling", "software reads a flag in a loop", KEY), ("With an interrupt", "interrupt", "hardware calls a handler", GOOD)], -5.6, -2.2, 5.8, .9, 1.3, 44)

    def p_irq_2(self, t):
        self.top("uncertainty in time")
        ev = [.08, .28, .48, .68, .88]
        t.at("With polling", FadeIn(self.lane(1.2, [(e, e + .01) for e in ev], color=SENSE)), FadeIn(T("sample ready", -4.7, 1.85, 30, SENSE)), FadeIn(self.lane(.1, [(e + d, e + d + .05) for e, d in zip(ev, (.07, .02, .1, .04, .06))], color=BAD)), FadeIn(T("polling", -5.3, .7, 30, BAD)))
        t.at("With an interrupt", FadeIn(self.lane(-1.1, [(e + .012, e + .062) for e in ev], color=GOOD)), FadeIn(T("interrupt", -5.1, -.5, 30, GOOD)))
        t.at("the same or a higher priority", FadeIn(T("unless a handler with the same or higher priority runs", 0, -2.3, 36, GREY_A)))

    def p_irq_3(self, t):
        self.top("interrupt latency, Cortex-M4")
        self.eqs(t, [("twelve clock cycles", r"12\ \mathrm{cycles}\quad\text{(no wait states)}"), ("seventy nanoseconds", r"\frac{12}{168\ \mathrm{MHz}} = 71\ \mathrm{ns}", KEY)], 0, 1.2, 1.6, 58)
        t.at("wait states of the flash", FadeIn(T("wait states of the flash add to it", 0, -2.2, 38, GREY_A)))

    def p_irq_4(self, t):
        self.show([FadeIn(T("latency: below 1 µs", 0, 1.3, 46, GOOD)), FadeIn(T("observed jitter: several µs", 0, .2, 46, BAD))], rt=.3)
        t.at("where does", FadeIn(T("where does it come from?", 0, -1.2, 48, KEY)))

    def p_irq_5(self, t):
        self.top("blocked by your own software")
        t.at("A second interrupt", FadeIn(self.lane(1.2, [(.2, .45)], color=BAD)), FadeIn(T("other handler", -5.0, 1.85, 30, BAD)), FadeIn(self.lane(0, [(.3, .308)], color=SENSE)), FadeIn(T("sample ready", -4.9, .6, 30, SENSE)))
        t.at("delays the handler", FadeIn(self.lane(-1.2, [(.45, .62)], color=GOOD)), FadeIn(T("IMU handler", -4.95, -.6, 30, GOOD)), FadeIn(ok(DoubleArrow([-6 + 12 * .304, -1.8, 0], [-6 + 12 * .45, -1.8, 0], buff=0, color=WHITE, stroke_width=6, tip_length=.2))), FadeIn(T("delay", -1.5, -2.2, 32)))
        t.at("the priority scheme", FadeIn(T("jitter = property of the priority scheme", 0, -2.8, 38, KEY)))

    def p_irq_6(self, t):
        self.show([FadeIn(self.title_("in the handler"))], rt=.3)
        t.at("a hardware timer", FadeIn(self.block("timer, 1 MHz, never reset", (0, 1.0), KEY, 7.2, 1.0, 42)))
        t.at("is latched", FadeIn(self.block("latch the timer", (-3.2, -.6), GOOD, 4.8, 1.0, 42)))
        t.at("a single burst", FadeIn(self.block("read all axes", (3.2, -.6), SENSE, 4.8, 1.0, 42)))
        t.at("justify it", FadeIn(T("report: justify the order", 0, -2.1, 42, KEY)))

    def p_irq_7(self, t):
        self.top("overflow of a 1 MHz counter")
        self.spec(t, [("sixty five milliseconds", "16 bits", "65 ms", BAD), ("seventy one minutes", "32 bits", "71 min", GOOD)], -3.2, .4, 3.2, 1.1, 1.1, 48)
        t.at("With unsigned arithmetic", FadeIn(T("unsigned difference: correct across one overflow", 0, -1.4, 38)))
        t.at("Across two overflows", FadeIn(T("not across two", 0, -2.2, 38, BAD)))

    def p_irq_8(self, t):
        self.top("one sampling instant for all axes")
        t.at("All axes must belong", FadeIn(self.block("x, y, z: instant k", (0, 1.0), GOOD, 6.4, 1.0, 42)))
        t.at("If the axes are read", FadeIn(self.block("x: k", (-3.0, -.5), GOOD, 2.4, 1.0, 40)), FadeIn(self.block("y: k", (0, -.5), GOOD, 2.4, 1.0, 40)), FadeIn(self.block("z: k + 1", (3.0, -.5), BAD, 2.4, 1.0, 40)))
        t.at("only during a motion", FadeIn(T("visible only during a motion", 0, -2.0, 42, KEY)))

    def p_irq_9(self, t):
        self.top("key points")
        self.points(t, [("defines the instant", "data ready defines the instant", SENSE), ("latches a free running timer", "latch, burst read, return", GOOD), ("Everything else", "all other work outside the handler", KEY)], -5.0, 1.4, 1.3, 46)

    # ============================================================ 6 - packet format
    def p_pack_1(self, t):
        self.top("stream of bytes without structure")
        self.points(t, [("start in the middle", "start in the middle of a sample", BAD), ("a byte may be corrupted", "corrupted byte", BAD), ("a whole sample may", "missing sample", BAD)], -4.8, 1.0, 1.15, 46)

    PKT = (("sync", 1.6, KEY), ("counter", 2.1, BAD), ("time", 1.7, GOOD), ("gyro, accel (raw)", 4.6, SENSE), ("CRC", 1.6, POWER))

    def packet(self, n=5, y=.8):
        g, x = VGroup(), -5.8
        for k, (s, w, c) in enumerate(self.PKT):
            if k < n:
                g.add(VGroup(Rectangle(width=w, height=1.0, color=c, stroke_width=5, fill_color=DARK, fill_opacity=1).move_to([x + w / 2, y, 0]), self.fit_(txt(s, 38, c), w - .2).move_to([x + w / 2, y, 0])))
            x += w
        return ok(g)

    def p_pack_2(self, t):
        self.top("packet format")
        g = self.packet()
        for k, c in enumerate(("Synchronisation bytes", "A sequence counter", "the time stamp", "the raw values", "a cyclic redundancy check")):
            t.at(c, FadeIn(g[k]), rt=.4)
        t.at("Telemetry packets", FadeIn(T("satellite telemetry uses the same elements", 0, -1.2, 40, GREY_A)))

    def p_pack_3(self, t):
        self.show([FadeIn(self.packet(5, 1.6))], rt=.3)
        self.spec(t, [("solve the start", "sync", "start inside the stream", KEY), ("detects a missing packet", "counter", "missing packet", BAD), ("detects corrupted data", "CRC", "corrupted data", POWER), ("sixty five thousand", "CRC-16", "random error passes: 1 / 65 536", GREY_A)], -5.2, -2.4, 5.6, .3, .9, 38)

    def p_pack_4(self, t):
        self.show([FadeIn(self.packet(5, 1.2))], rt=.3)
        t.at("How does the receiver", FadeIn(T("sync pattern inside the data?", 0, -.6, 48, KEY)))

    def p_pack_5(self, t):
        self.top("receiver")
        self.points(t, [("a hypothesis only", "sync pattern: hypothesis"), ("the C R C agree", "accept: pattern, length and CRC", GOOD), ("moves on by one byte", "otherwise: move on by one byte", BAD), ("artificially corrupted data", "test with corrupted data", GOOD)], -4.8, 1.2, 1.05, 44)

    def ring(self, at=(-3.6, -.2), r=1.7, a=2, b=6):
        g = VGroup()
        for k in range(12):
            on = a <= k < b
            g.add(AnnularSector(inner_radius=r * .62, outer_radius=r, angle=np.radians(27), start_angle=np.radians(90 - 30 * k - 27), color=SENSE if on else GREY_D, fill_color=SENSE if on else DARK, fill_opacity=.85 if on else 1, stroke_width=3, stroke_color=GREY_B))
        return ok(g.move_to([*at, 0]))

    def p_pack_6(self, t):
        self.top("ring buffer")
        t.at("sits a ring buffer", FadeIn(self.ring()))
        t.at("The handler writes", FadeIn(T("handler writes, 1 kHz", 2.6, .9, 42, SENSE)))
        t.at("the main loop reads", FadeIn(T("main loop reads, irregular", 2.6, -.1, 42, KEY)))
        t.at("That decouples", FadeIn(T("decouples the two timings", 2.6, -1.4, 40, GOOD)))

    def p_pack_7(self, t):
        self.top("size of the buffer")
        self.eqs(t, [("twenty four kilobytes per second", r"24\ \mathrm{bytes} \times 1\ \mathrm{kHz} = 24\ \mathrm{kB/s}"), ("two point four kilobytes", r"24\ \mathrm{kB/s} \times 100\ \mathrm{ms} = 2.4\ \mathrm{kB}", KEY)], 0, 1.1, 1.3, 58)
        t.at("Then add a margin", FadeIn(T("+ margin: the longest pause is unknown", 0, -1.6, 40, BAD)))

    def p_pack_8(self, t):
        self.top("overflow")
        self.points(t, [("counts the lost packets", "count the lost packets"), ("once per second", "status packet, 1 Hz"), ("A counter that reads zero", "counter = 0: evidence", GOOD), ("A missing counter", "no counter: no evidence", BAD)], -4.2, 1.1, 1.05, 46)

    def p_pack_9(self, t):
        self.top("computer")
        self.flow(t, [("checks the packets", "check", KEY), ("stores the raw bytes", "archive raw data", GOOD), ("The conversion", "convert to SI", SENSE)], .6, -5.2, 5.2, 1.4, 1.1, 40)
        t.at("the conversion is repeated", FadeIn(T("wrong scale factor: repeat the conversion only", 0, -1.6, 40)))

    def p_pack_10(self, t):
        self.show([FadeIn(self.packet(5, 1.7))], rt=.3)
        self.points(t, [("The ring buffer is sized", "buffer for the longest pause"), ("overflows are counted", "overflows counted", GOOD), ("the raw data are archived", "raw data archived", GOOD)], -4.2, .2, 1.05, 44)

    # ============================================================ 7 - frames
    def triad(self, at, k=1.0, names=("x", "y", "z"), dirs=((1, 0), (0, -1), None), colors=(BAD, GOOD, SENSE)):
        g, o = VGroup(), np.array([*at, 0.0])
        for n, d, c in zip(names, dirs, colors):
            if d is None:
                g.add(Circle(.17 * k, color=c, stroke_width=6).move_to(o), Line(o + .1 * k * UL, o + .1 * k * DR, color=c, stroke_width=5), Line(o + .1 * k * UR, o + .1 * k * DL, color=c, stroke_width=5), txt(n, 34, c).move_to(o + k * np.array([-.4, .35, 0])))
            else:
                v = np.array([*d, 0.0])
                g.add(arrow2(o, o + 1.3 * k * v, c, sw=9, tip=.24), txt(n, 34, c).move_to(o + 1.62 * k * v))
        return ok(g)

    def p_frame_1(self, t):
        self.show([FadeIn(self.whoop_top((-3.6, -.3), 1.0))], rt=.3)
        t.at("in its own frame", FadeIn(self.block("sensor frame", (3.0, 1.5), SENSE, 4.4, .95, 40)))
        t.at("the orientation of the board", FadeIn(self.block("board, assembly", (3.0, .1), GREY_B, 4.4, .95, 40)), FadeIn(ok(arrow2([3.0, 1.0, 0], [3.0, .62, 0], WHITE, sw=7, tip=.2))))
        t.at("the body frame of the vehicle", FadeIn(self.block("body frame", (3.0, -1.3), KEY, 4.4, .95, 40)), FadeIn(ok(arrow2([3.0, -.4, 0], [3.0, -.78, 0], WHITE, sw=7, tip=.2))))

    def p_frame_2(self, t):
        self.show([FadeIn(self.title_("body frame, seen from above"))], rt=.3)
        t.at("x forward", FadeIn(self.whoop_top((-3.8, -.5), .9, board=False)), FadeIn(self.triad((-3.8, -.5), 1.25, dirs=((0, 1), (1, 0), None))))
        t.at("a direction cosine matrix", FadeIn(tex(r"\mathbf{v}_B = \mathbf{A}_{BS}\,\mathbf{v}_S", size=72, color=KEY).move_to([2.9, .2, 0])))

    def p_frame_3(self, t):
        self.top("example of the form")
        t.at("a single entry", FadeIn(tex(r"\begin{bmatrix} 0 & \pm1 & 0 \\ \pm1 & 0 & 0 \\ 0 & 0 & \pm1 \end{bmatrix}", size=62).move_to([-3.2, 0, 0])))
        t.at("must be plus one", FadeIn(tex(r"\det \mathbf{A} = +1", size=60, color=GOOD).move_to([3.0, .8, 0])))
        t.at("a mirror image", FadeIn(tex(r"\det \mathbf{A} = -1", size=60, color=BAD).move_to([3.0, -.5, 0])), FadeIn(T("mirror image", 3.0, -1.4, 38, BAD)))

    def p_frame_4(self, t):
        self.show([FadeIn(tex(r"\det \mathbf{A} = +1", size=76, color=GOOD).move_to([0, 1.0, 0]))], rt=.3)
        t.at("Is the matrix correct", FadeIn(T("is the matrix correct?", 0, -.7, 48, KEY)))

    def p_frame_5(self, t):
        self.show([FadeIn(self.title_("24 orientations with determinant +1", 2.5))], rt=.3)
        for x, c, d, s, v in ((-4.4, "Nose down", -90, "nose down", "side view"), (0, "right side down", -90, "right side down", "from behind"), (4.4, "upside down", 180, "upside down", "side view")):
            t.at(c, FadeIn(self.whoop((x, .2), .85, d, props=False, load=False)), FadeIn(T(s, x, -2.0, 36)), FadeIn(T(v, x, -2.55, 30, GREY_A)))

    def p_frame_6(self, t):
        self.show([FadeIn(self.whoop((-3.6, -.2), 1.1, props=False, load=False)), FadeIn(self.desk(-.6, -6.0, -1.2))], rt=.3)
        t.at("the specific force", FadeIn(tex(r"\mathbf{f} = \mathbf{a} - \mathbf{g}", size=68, color=KEY).move_to([2.9, 1.2, 0])))
        t.at("it points upwards", FadeIn(ok(arrow2([-3.6, .3, 0], [-3.6, 2.2, 0], GOOD, sw=13, tip=.34))), FadeIn(T("at rest: 9.8 m/s², upwards", 2.9, -.1, 40, GOOD)))
        t.at("sign errors", FadeIn(T("a source of sign errors", 2.9, -1.4, 38, BAD)))

    def p_frame_7(self, t):
        self.top("prediction before measurement")
        self.flow(t, [("Write down the expected", "predict axis, sign", KEY), ("before you measure", "measure", SENSE), ("the test can fail", "compare", GOOD)], .4, -5.0, 5.0, 1.4, 1.1, 40)

    def p_frame_8(self, t):
        self.top("key points")
        self.points(t, [("A matrix connects", "matrix: sensor frame to body frame"), ("The determinant", "determinant: no mirror image", GOOD), ("three static orientations", "3 orientations with a prediction", GOOD)], -5.0, 1.4, 1.3, 46)

    # ============================================================ 8 - timing analysis
    def p_tim_1(self, t):
        self.top("acceptance test at rest")
        self.eqs(t, [("six hundred thousand", r"600\ \mathrm{s} \times 1\ \mathrm{kHz} = 600\,000\ \mathrm{samples}", KEY)], 0, .4, 1, 64)

    def p_tim_2(self, t):
        self.top("criterion 1: completeness")
        self.spec(t, [("The sequence counter", "gaps in the counter", "0", GOOD), ("the overflow counter", "buffer overflows", "0", GOOD)], -4.4, 2.6, 4.4, 1.0, 1.15, 48)
        t.at("the design has no margin", FadeIn(T("one loss: no margin in the design", 0, -1.6, 42, BAD)))

    def p_tim_3(self, t):
        self.top("criterion 2: jitter")
        self.spec(t, [("five microseconds", "standard deviation", "≤ 5 µs", GOOD), ("twenty percent", "each interval", "within ±20 % of the mean", GOOD)], -5.0, -.4, 5.4, .9, 1.2, 46)

    def hist(self, extra=(), o=(-5.6, -2.1), w=11.0, h=3.6):
        g, P = self.chart(o, w, h, (0, 10), (0, 1.05), "interval", "number of samples (log scale)")
        for k in range(-3, 4):
            g.add(Rectangle(width=.4, height=h * np.exp(-k * k / 4.5) / 1.05, stroke_width=0, fill_color=SENSE, fill_opacity=.85).move_to(P(2.6 + .42 * k, 0), aligned_edge=DOWN))
        for x, y in extra:
            g.add(Rectangle(width=.4, height=h * y / 1.05, stroke_width=0, fill_color=BAD, fill_opacity=.9).move_to(P(x, 0), aligned_edge=DOWN))
        return ok(g), P

    def p_tim_4(self, t):
        self.show([FadeIn(T("standard deviation and maximum error", 0, .8, 44))], rt=.3)
        t.at("Why are two", FadeIn(T("why two criteria?", 0, -.5, 48, KEY)))

    def p_tim_5(self, t):
        self.top("key points")
        g, P = self.hist()
        t.at("hides rare events", FadeIn(g), FadeIn(self.fake((5.0, 2.5))))
        t.at("late by one millisecond", FadeIn(ok(Rectangle(width=.4, height=.45, stroke_width=0, fill_color=BAD, fill_opacity=.9).move_to(P(8.2, 0), aligned_edge=DOWN))), FadeIn(T("+1 ms, 1 of 100 000", 3.2, -.9, 34, BAD)))
        t.at("only three microseconds", FadeIn(tex(r"\sigma = \sqrt{10^{-5}} \times 1\ \mathrm{ms} = 3.2\ \mu\mathrm{s}", size=48, color=KEY).move_to([2.9, 1.0, 0])))

    def p_tim_6(self, t):
        self.top("patterns in the histogram")
        self.spec(t, [("A second peak", "second peak", "competing interrupt", KEY), ("A long tail", "long tail", "interrupts disabled", KEY), ("Intervals of twice", "2 × nominal", "missed sample", BAD)], -4.8, -.8, 5.2, 1.1, 1.1, 46)

    def p_tim_7(self, t):
        self.top("mean rate: two oscillators")
        t.at("The sensor uses", FadeIn(self.block("sensor, ±1 %", (-3.4, .9), SENSE, 4.6, 1.1, 42)))
        t.at("the microcontroller uses", FadeIn(self.block("microcontroller", (3.4, .9), KEY, 4.6, 1.1, 42)))
        t.at("six seconds", FadeIn(tex(r"1\,\% \times 600\ \mathrm{s} = 6\ \mathrm{s}", size=62, color=BAD).move_to([0, -1.1, 0])))

    def p_tim_8(self, t):
        self.show([FadeIn(T("which clock is the reference?", 0, 1.6, 46, KEY))], rt=.3)
        self.points(t, [("Compare the specified accuracy", "compare the specified accuracy"), ("a third, independent clock", "computer: third, independent clock")], -4.4, .1, 1.2, 44)

    def p_tim_9(self, t):
        self.top("key points")
        self.points(t, [("no lost sample", "10 min, no lost sample", GOOD), ("at most five microseconds", "standard deviation ≤ 5 µs", GOOD), ("twenty percent", "each interval within ±20 %", GOOD), ("Read the histogram", "read the histogram")], -4.4, 1.5, 1.1, 46)

    # ============================================================ 9 - static check
    def p_stat_1(self, t):
        self.show([FadeIn(self.board((-4.3, -.1), .95, on=("imu",), names=True))], rt=.3)
        t.at("The board is at rest", FadeIn(T("at rest: true rate ≈ 0", 2.3, .8, 44)))
        t.at("Everything else", FadeIn(T("everything else is an error", 2.3, -.4, 42, BAD)))

    def p_stat_2(self, t):
        rng = np.random.default_rng(2)
        g, P = self.chart((-5.8, -2.0), 7.0, 3.9, (0, 1), (-.2, 1), "time", "gyroscope, one axis")
        x = np.linspace(0, 1, 260)
        self.show([FadeIn(g), Create(self.curve(P, x, .55 + .09 * rng.standard_normal(260), SENSE, 4)), FadeIn(self.fake((5.2, 2.5)))], rt=.8)
        t.at("the bias", FadeIn(ok(DashedLine(P(0, .55), P(1, .55), color=BAD, stroke_width=7))), FadeIn(T("mean: bias", 3.9, .7, 42, BAD)))
        t.at("the noise", FadeIn(T("variation: noise", 3.9, -.3, 42, SENSE)))

    def p_stat_3(self, t):
        self.top("initial offset")
        self.eqs(t, [("half a degree per second", r"\pm 0.5\ \mathrm{deg/s}\quad\text{(datasheet)}"), ("thirty degrees", r"0.5\ \mathrm{deg/s} \times 60\ \mathrm{s} = 30^\circ", BAD), ("a quarter of a degree", r"\text{Earth: } 0.25^\circ\ \text{per minute}", GOOD)], 0, 1.2, 1.25, 56)

    def p_stat_4(self, t):
        self.top("norm of the mean specific force")
        self.eqs(t, [("The norm must agree", r"\|\bar{\mathbf{f}}\| = 9.81\ \mathrm{m/s^2} \pm 2\,\%", KEY)], 0, 1.1, 1, 60)
        self.spec(t, [("at the equator", "equator", "9.780 m/s²"), ("at the poles", "poles", "9.832 m/s²")], -3.2, .2, 3.4, -.4, 1.0, 44)

    def p_stat_5(self, t):
        self.top("horizontal axes")
        self.spec(t, [("a bias of the sensor", "bias", "sensor", KEY), ("an inclination of the table", "inclination", "table: 1° = 0.17 m/s²", KEY)], -4.8, -1.4, 5.2, 1.0, 1.15, 46)
        t.at("can't separate", FadeIn(T("not separable in one orientation", 0, -1.7, 42, BAD)))

    def p_stat_6(self, t):
        self.show([FadeIn(T("bias known", 0, 1.0, 46))], rt=.3)
        t.at("Can it be subtracted", FadeIn(T("subtract it once, as a constant?", 0, -.4, 48, KEY)))

    def p_stat_7(self, t):
        g, P = self.chart((-5.8, -2.0), 7.0, 3.9, (0, 1), (0, 1), "time, 1 h", "bias")
        rng = np.random.default_rng(11)
        x = np.linspace(0, 1, 200)
        y = np.cumsum(rng.standard_normal(200)) * .012
        self.show([FadeIn(g), FadeIn(self.fake((5.2, 2.5)))], rt=.4)
        t.at("the bias had changed", Create(self.curve(P, x, .45 + y - y[0], BAD)), rt=1.4)
        self.points(t, [("Temperature", "temperature"), ("the internal noise processes", "internal noise")], 1.7, .8, 1.0, 40)

    def p_stat_8(self, t):
        self.top("key points")
        self.points(t, [("shows bias and noise", "gyroscope: bias and noise", SENSE), ("the reaction to gravity", "accelerometer: reaction to gravity", SENSE), ("The norm verifies", "norm: verifies the scale factor", GOOD), ("A constant correction", "constant correction: initial bias only", KEY)], -5.0, 1.6, 1.1, 44)

    # ============================================================ 10 - summary
    def p_recap_1(self, t):
        self.top("key points")
        self.flow(t, [("signals a new sample", "data ready", SENSE), ("latches the timer", "latch, read", KEY), ("receives a sequence counter", "packet, CRC", POWER), ("The ring buffer", "ring buffer", GREY_B), ("checks and archives", "archive", GOOD)], .3, h=1.4, size=36)

    def p_recap_2(self, t):
        self.top("evidence per stage")
        self.spec(t, [("The blinking diode", "toolchain", "blinking LED"), ("the identification register", "interface", "identification register"), ("the counters for", "transfer", "counters"), ("three orientations", "frame", "three orientations"), ("the histogram", "timing", "histogram")], -4.6, -1.0, 4.8, 1.4, .9, 40)

    def p_recap_3(self, t):
        self.show([FadeIn(tex(r"\Delta\theta = \omega\,\Delta t", size=84, color=KEY).move_to([0, .8, 0]))], rt=.3)
        t.at("without a reliable time", FadeIn(T("no reliable time: no attitude information", 0, -.9, 44)))

    def p_recap_4(self, t):
        self.top("lab, Module 3")
        self.points(t, [("the acceptance criteria", "acceptance criteria first"), ("six to ten hours", "6 to 10 hours"), ("Keep a log", "log of the datasheet sections")], -4.0, 1.0, 1.15, 46)

    def p_recap_5(self, t):
        self.top("key points")
        t.at("three hours at rest", FadeIn(T("next: 3 h at rest", 0, .9, 50, KEY)))
        t.at("the Allan deviation", FadeIn(T("noise parameters from the Allan deviation", 0, -.4, 42)))
