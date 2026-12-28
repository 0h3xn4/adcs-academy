"""h01.L1 - Hardware architecture: the pictures.

The words are in L1_hardware_architecture.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). The parts are drawings (adcs_academy/lecture_hardware.py), not photos of products.
Sources: L1_hardware_architecture.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

# the numbers that the voice says
CYCLES = 168e6 / 1000
PHASE = np.degrees(100 * .005)
DRIFT = .005 * 10 * 60                      # deg per minute after a change of 10 K
MINUTES = 8 * 2 ** 20 / (20 * 1000) / 60    # 20 bytes per sample at 1 kHz
FRAME = 16 * 1.67                           # microseconds
RPM = 14000 * 3.8
HOVER = .050 * 9.81
AMPS = .58 / (4 / 60)
SAG = 8.7 * .020
CG = 5 * 20 / 50                            # mm
WIRE = 2e-7 * 9 / .03 * 1e6                 # microtesla
TOF1, TOF_CM = 2 * 1.0 / 2.998e8 * 1e9, 2 * .01 / 2.998e8 * 1e12
assert CYCLES == 168000 and round(PHASE, 1) == 28.6 and round(DRIFT, 1) == 3.0 and 6.9 < MINUTES < 7 and round(FRAME) == 27
assert round(RPM) == 53200 and round(RPM / 60) == 887 and round(HOVER, 2) == .49 and round(HOVER / 4, 2) == .12 and round(AMPS, 1) == 8.7 and round(AMPS / .58) == 15
assert round(SAG, 2) == .17 and round(CG) == 2 and round(WIRE) == 60 and round(TOF1, 1) == 6.7 and round(TOF_CM) == 67 and 2 ** 3 == 8


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {}

    # ============================================================ 0 - scope of the series
    def p_open_1(self, t):
        self.show([FadeIn(self.whoop_top((-3.7, -.1), 1.15))], rt=.3)
        t.at("guidance, navigation and control", FadeIn(T("GNC on a real vehicle", 2.9, 1.9, 40, KEY)))
        t.at("fifty grams", FadeIn(T("quadrotor, 50 g", 2.9, .8, 40)))
        self.points(t, [("takes off", "autonomous take-off"), ("holds its position", "position hold"), ("lands autonomously", "autonomous landing")], .5, -.4, .85, 38)

    def p_open_2(self, t):
        self.top("software written in this project")
        self.points(t, [("the sensor drivers", "sensor drivers", SENSE), ("the state estimator", "state estimator", GOOD), ("the controllers", "controllers", KEY), ("the mode logic", "mode logic, logging", POWER)], -5.9, 1.3, .95, 42, 6.0)
        t.at("No autopilot stack", FadeIn(self.tag("no autopilot stack", (3.2, .9), BAD, 34)))
        t.at("realistic enough", FadeIn(T("small: one person can follow it", 3.2, -.4, 32)), FadeIn(T("real: delays, noise, vibration", 3.2, -1.2, 32)))

    def p_open_3(self, t):
        self.top("the nine videos")
        self.spec(t, [("the hardware architecture", "1", "hardware architecture", KEY), ("the safety concept", "2", "safety concept", BAD), ("The remaining seven", "3 to 9", "drone labs, Modules 3 to 10", GOOD)], -5.6, -2.8, 5.8, 1.2, 1.1, 42)

    def p_open_4(self, t):
        self.top("prerequisites")
        self.points(t, [("a feedback loop", "feedback loops"), ("basic electronics", "basic electronics"), ("embedded software", "embedded software")], -5.9, 1.3, .95, 42, 6.0)
        t.at("comes from the course", FadeIn(self.tag("theory: course modules", (3.5, .9), GREY_A, 36)))
        t.at("what the hardware does", FadeIn(self.tag("here: hardware effects", (3.5, -.6), KEY, 36)))

    def p_open_5(self, t):
        self.top("objectives")
        self.points(t, [("draw the signal chain", "draw the signal chain"), ("the rate and the latency", "state rate and latency of each link"), ("the limits of each component", "name the limits of each component"), ("check an order", "check an order for incompatible variants")], -5.6, 1.3, 1.05, 42)

    # ============================================================ 1 - why a small quadrotor
    def p_why_1(self, t):
        self.show([FadeIn(self.whoop_top((0, .3), 1.1))], rt=.3)
        t.at("a quadrotor", FadeIn(T("test vehicle for spacecraft control?", 0, -2.4, 42, KEY)))

    def p_why_2(self, t):
        self.top("the same architecture as a lander")
        self.flow(t, [("inertial measurement unit", "IMU", SENSE), ("attitude estimator", "attitude estimator", GOOD), ("an attitude loop", "attitude loop", KEY), ("a rate loop", "rate loop", KEY), ("An allocator", "allocator", POWER)], -.65)
        t.at("a guidance law", FadeIn(self.block("guidance", (0, .95), WHITE, 2.4, .8, 34)), FadeIn(ok(arrow2([0, .52, 0], [0, .0, 0], WHITE, sw=6, tip=.16))))

    def p_why_3(self, t):
        self.top("unstable without control")
        tt = np.linspace(0, 1, 60)
        g, P = self.chart((-5.8, -2.3), 6.2, 3.9, (0, 1), (0, 60), "time", "tilt")
        self.points(t, [("A sign error", "sign error", BAD), ("a wrong time stamp", "wrong time stamp", BAD), ("a delay that nobody", "unmodelled delay", BAD)], 1.4, 1.2, .9, 38)
        t.at("a small residual", FadeIn(g), Create(self.curve(P, tt, 2 + 1.5 * np.sin(14 * tt), GREY_B, 5)), rt=.8)
        t.at("a loss of control", Create(self.curve(P, tt[:48], 1.2 * np.exp(5 * tt[:48]), BAD)), rt=1.2)

    def p_why_4(self, t):
        self.show([FadeIn(self.ingenuity((-3.6, -.5), 1.4)), FadeIn(self.floor(-2.0, -6.4, -.8, MARS_)), FadeIn(self.title_("precedent: Ingenuity"))], rt=.3)
        self.points(t, [("inertial measurement unit", "IMU", SENSE), ("a laser altimeter", "laser altimeter", BAD), ("a downward camera", "downward camera", GOOD), ("without a pilot", "no pilot in the loop")], .6, 1.2, .9, 40)

    def p_why_5(self, t):
        r = 1.05 * 1.05
        self.show([FadeIn(self.whoop_top((-3.4, 0), 1.05))], rt=.3)
        t.at("seventy five millimetre", FadeIn(T("ducted 75 mm frame", 3.2, 1.9, 42, KEY)))
        t.at("eighty millimetres apart", FadeIn(ok(DoubleArrow([-3.4 - r, -r, 0], [-3.4 + r, r, 0], buff=0, color=GOOD, stroke_width=9, tip_length=.28))), FadeIn(T("80 mm", 3.2, .8, 46, GOOD)))
        t.at("five inch quadrotor", FadeIn(T("5 inch class", 3.2, -.6, 42, GREY_A)))
        t.at("more than a thousand", FadeIn(T("> 1000 €, serious injuries", 3.2, -1.5, 36, BAD)))

    def p_why_6(self, t):
        self.top("consequences of the size")
        self.spec(t, [("The payload", "payload", "a few grams"), ("The endurance", "endurance", "3 to 4 min per battery"), ("the magnetometer", "magnetometer", "centimetres from several amperes", BAD)], -5.9, -2.3, 6.2, 1.2, 1.1, 40)

    def p_why_7(self, t):
        self.show([FadeIn(self.whoop((-4.2, .3), 1.05))], rt=.3)
        self.points(t, [("the control architecture", "architecture of a lander", GOOD), ("unstable in open loop", "unstable in open loop", GOOD), ("keeps the risk manageable", "manageable risk", GOOD), ("The price", "limits: payload, endurance, magnetics", BAD)], -1.6, 1.6, 1.05, 40)

    # ============================================================ 2 - signal chain and timing
    def p_chain_1(self, t):
        self.top("signal chain")
        self.flow(t, [("there are the sensors", "sensors", SENSE), ("one microcontroller", "estimator, controllers", KEY), ("the electronic speed controllers", "speed controllers", POWER), ("four motors", "motors", POWER)], .4, h=1.4, loop="close the loop", size=32)
        t.at("close the loop", FadeIn(T("vehicle dynamics", 0, -1.55, 34, GREY_A)), rt=.3)

    def p_chain_2(self, t):
        self.top("the IMU sets the pace")
        t.at("one kilohertz", FadeIn(self.lane(.9, [(k / 5, k / 5 + .012) for k in range(5)], color=SENSE)), FadeIn(T("data ready, 1 kHz", -4.4, 1.6, 34, SENSE)))
        t.at("triggers the processing", FadeIn(self.lane(-.6, [(k / 5 + .02, k / 5 + .1) for k in range(5)], color=KEY)), FadeIn(T("processing", -5.1, .05, 34, KEY)))
        t.at("one millisecond", FadeIn(ok(DoubleArrow([-6.0, -1.5, 0], [-3.6, -1.5, 0], buff=0, color=WHITE, stroke_width=6, tip_length=.2))), FadeIn(T("1 ms", -4.8, -2.1, 42)))

    def p_chain_3(self, t):
        self.top("budget per cycle")
        self.eqs(t, [("one hundred and sixty eight megahertz", r"168\,\mathrm{MHz} \times 1\,\mathrm{ms} = 168\,000\ \mathrm{cycles}", KEY)], 0, 1.3)
        t.at("Reading the sensor", FadeIn(self.lane(-.7, [(0, .10), (.11, .33), (.34, .46), (.47, .52), (.53, .60)], color=SENSE, h=.7)))
        for w, s, x in (("Reading the sensor", "read", .05), ("propagating the filter", "filter", .22), ("two control loops", "control", .40), ("mixing and logging", "mix, log", .555)):
            t.at(w, FadeIn(T(s, -6 + 12 * x, -1.5 if s != "mix, log" else -1.95, 30)), rt=.4)
        t.at("with margin", FadeIn(self.lane(-.7, [(.61, 1.0)], color=GREY_D, h=.7)), FadeIn(T("margin", 3.7, -1.5, 32, GOOD)))

    def p_chain_4(self, t):
        self.top("delay costs phase margin")
        t.at("A pure time delay", FadeIn(tex(r"e^{-sT} \quad\Rightarrow\quad \Delta\varphi = -\,\omega\,T", size=64, color=KEY).move_to([0, 1.1, 0])))
        g, P = self.chart((-5.4, -2.5), 10.2, 2.5, (0, 1), (-1, 0), "frequency", None)
        x = np.linspace(0, 1, 20)
        t.at("in proportion to the frequency", FadeIn(g), Create(self.curve(P, x, -.9 * x, BAD)), FadeIn(T("phase", -4.4, -2.2, 30, GREY_B)), rt=.8)

    def p_chain_5(self, t):
        self.top("example")
        self.eqs(t, [("one hundred radians", r"\omega_c = 100\ \mathrm{rad/s}"), ("five milliseconds", r"T = 5\ \mathrm{ms}"), ("zero point five radians", r"\omega_c T = 0.5\ \mathrm{rad}", KEY), ("twenty nine degrees", r"\Delta\varphi \approx 29^\circ", BAD)], 0, 1.4, 1.2, 60)

    def p_chain_6(self, t):
        self.show([FadeIn(T("which delays can be influenced?", 0, .6, 48, KEY))], rt=.3)

    def p_chain_7(self, t):
        self.show([FadeIn(self.title_("delays in the loop", 2.75))], rt=.1)
        self.spec(t, [("The motor and the propeller", "motor and propeller", "fixed by the parts", POWER), ("The sampling", "sampling", "design decision", GOOD), ("the on chip filter", "sensor filter", "design decision", GOOD), ("the computation time", "computation", "design decision", GOOD), ("the transmission", "transmission", "design decision", GOOD)], -5.7, .6, 6.0, 1.9, .85, 38)
        t.at("In Module seven", FadeIn(T("Module 7: measure the sum", 0, -2.5, 38, KEY)))

    def p_chain_8(self, t):
        self.top("two questions for each component")
        self.points(t, [("What information", "What information does it add?", GOOD), ("how much delay", "How much delay and uncertainty?", BAD)], -4.9, .8, 1.4, 48)

    # ============================================================ 3 - the flight controller
    def p_fc_1(self, t):
        self.show([FadeIn(self.board((-3.9, -.1), 1.1, on=()))], rt=.3)
        t.at("about five grams", FadeIn(T("all-in-one board, 5 g", 2.9, 2.2, 40, KEY)))
        for w, n, s, c, k in (("The microcontroller", "mcu", "microcontroller", KEY, 0), ("the inertial measurement unit", "imu", "inertial measurement unit", SENSE, 1), ("a flash memory", "log", "flash memory for logs", "#c792ea", 2), ("the radio receiver", "rx", "radio receiver", GOOD, 3), ("a speed controller", "esc", "speed controller, 4 motors", POWER, 4)):
            t.at(w, FadeIn(self.board((-3.9, -.1), 1.1, on=("mcu", "imu", "log", "rx", "esc")[:k + 1])), FadeIn(T(s, .1, 1.2 - .85 * k, 36, c).align_to([.1, 0, 0], LEFT)), rt=.5)

    def on_board(self, *on):
        self.show([FadeIn(self.board((-4.3, -.1), .98, on=on, names=True))], rt=.3)

    def p_fc_2(self, t):
        self.on_board("mcu")
        self.spec(t, [("F four oh five", "MCU", "STM32F405", KEY), ("Cortex M four", "core", "Cortex-M4"), ("one megabyte", "flash", "1 MB"), ("main memory", "SRAM", "192 KB")], -1.6, 1.4, 6.3, 1.9, .9, 38)
        t.at("Linux system", FadeIn(T("6-state filter: yes.  Linux: no", 2.4, -2.1, 34, GREY_A)))

    def p_fc_3(self, t):
        self.on_board("mcu")
        self.points(t, [("single precision", "FPU: single precision", GOOD), ("emulate it in software", "double: emulated in software", BAD), ("a real design decision", "numeric type: design decision"), ("Module six checks", "Module 6: check against double")], -1.5, 1.6, 1.1, 38)

    def p_fc_4(self, t):
        self.on_board("imu")
        self.spec(t, [("four two six eight eight", "IMU", "ICM-42688-P", SENSE), ("a three axis gyroscope", "gyroscope", "3 axes"), ("a three axis accelerometer", "accelerometer", "3 axes"), ("two thousand degrees", "gyro range", "15.6 to 2000 deg/s"), ("sixteen g", "accel range", "2 to 16 g")], -1.6, 1.9, 6.3, 2.0, .9, 36)

    def p_fc_5(self, t):
        self.top("two numbers for the estimator")
        t.at("two point eight millidegrees", FadeIn(tex(r"2.8\ \frac{\mathrm{mdeg/s}}{\sqrt{\mathrm{Hz}}}", size=64, color=SENSE).move_to([-3.2, .7, 0])), FadeIn(T("rate noise density", -3.2, -.8, 38)))
        t.at("five millidegrees", FadeIn(tex(r"\pm 5\ \frac{\mathrm{mdeg/s}}{^\circ\mathrm{C}}", size=64, color=BAD).move_to([3.2, .7, 0])), FadeIn(T("bias over temperature", 3.2, -.8, 38)))

    def p_fc_6(self, t):
        self.top("bias drift during warm-up")
        self.eqs(t, [("ten degrees", r"5\,\tfrac{\mathrm{mdeg/s}}{^\circ\mathrm{C}} \times 10\,^\circ\mathrm{C} = 0.05\ \mathrm{deg/s}"), ("three degrees", r"0.05\ \mathrm{deg/s} \times 60\ \mathrm{s} = 3^\circ", BAD)], 0, 1.2, 1.4, 58)
        t.at("a state of the filter", FadeIn(self.tag("the bias is a filter state", (0, -2.0), KEY, 40)))

    def p_fc_7(self, t):
        self.on_board("log")
        self.spec(t, [("eight megabytes", "log memory", "8 MB", "#c792ea"), ("about twenty bytes", "one sample", "20 bytes"), ("At one kilohertz", "data rate", "20 kB/s"), ("less than seven minutes", "full after", "< 7 min", KEY)], -1.6, 1.9, 6.3, 1.7, 1.0, 40)

    def p_fc_8(self, t):
        self.top("diagnosis on the target")
        self.points(t, [("no documented debug pads", "no documented debug pads", BAD), ("over U S B", "firmware upload over USB"), ("logs, counters", "logs, counters, status LED"), ("a separate evaluation board", "step debugging: evaluation board", GOOD)], -4.9, 1.2, 1.05, 42)

    def p_fc_9(self, t):
        self.show([FadeIn(self.board((-4.3, -.1), .98, names=True))], rt=.3)
        self.points(t, [("numeric precision", "numeric precision", BAD), ("bias drift", "bias drift with temperature", BAD), ("restricted debugging", "restricted debugging", BAD)], -1.0, 1.0, 1.1, 42)

    # ============================================================ 4 - speed controllers and DShot
    def p_esc_1(self, t):
        self.top("electronic speed controller (ESC)")
        self.flow(t, [("commutate them", "flight controller", KEY), ("the E S C", "ESC", POWER), ("three motor phases", "brushless motor", GREY_B)], .4, -5.6, 5.6, 1.3, 1.5, 36)
        t.at("a throttle command", FadeIn(T("throttle", -1.95, 1.45, 32, KEY)), rt=.4)
        t.at("the right rotor angle", FadeIn(T("3 phases, switched at the right rotor angle", 1.0, -1.4, 36, GREY_A)))

    def p_esc_2(self, t):
        self.top("key points")
        a = self.block("your firmware", (-3.4, .6), KEY, 4.2, 1.6, 42)
        t.at("the one place", FadeIn(a))
        t.at("keeps the software", FadeIn(self.block("stock ESC firmware", (3.4, .6), GREY_B, 4.6, 1.6, 40)))
        t.at("The boundary of your system", FadeIn(ok(DashedLine([-.15, 2.2, 0], [-.15, -1.4, 0], color=POWER, stroke_width=7))), FadeIn(T("interface: digital command", -.1, -2.1, 40, POWER)))

    def bits(self, on=0, y=.7, x0=-5.55):
        g = VGroup()
        for i in range(16):
            c = KEY if i < 11 else ("#c792ea" if i == 11 else GOOD)
            g.add(Rectangle(width=.66, height=.95, color=c if on > (0 if i < 11 else 1 if i == 11 else 2) else GREY_D, stroke_width=6, fill_color=DARK, fill_opacity=1).move_to([x0 + .74 * i, y, 0]))
        return ok(g)

    def p_esc_3(self, t):
        self.top("DShot frame")
        b = [self.bits(k) for k in range(4)]
        t.at("sixteen bits", FadeIn(b[0]))
        t.at("Eleven bits", FadeIn(b[1]), FadeIn(T("throttle, 11", -1.85, -.4, 38, KEY)))
        t.at("one bit requests", FadeIn(b[2]), FadeIn(T("telemetry", 2.3, -.4, 30, "#c792ea")))
        t.at("a checksum", FadeIn(b[3]), FadeIn(T("checksum, 4", 4.9, -.4, 34, GOOD)))
        t.at("discard the frame", FadeIn(T("checksum wrong: discard", 0, -1.9, 42, BAD)))

    def p_esc_4(self, t):
        self.top("transmission time at 600 kbit/s")
        self.eqs(t, [("one point six seven", r"16 \times 1.67\ \mu\mathrm{s}"), ("twenty seven microseconds", r"\approx 27\ \mu\mathrm{s}", KEY)], 0, 1.3, 1.1, 60)
        t.at("a control period", FadeIn(self.lane(-1.4, [(0, .027)], color=KEY, h=.6)), FadeIn(ok(DoubleArrow([-6, -2.1, 0], [6, -2.1, 0], buff=0, color=GREY_B, stroke_width=5, tip_length=.2))), FadeIn(T("1 ms", 0, -2.6, 34, GREY_A)))

    def p_esc_5(self, t):
        self.top("analogue pulse and digital frame")
        self.spec(t, [("the width of an analogue pulse", "pulse width", "analogue", GREY_A), ("a calibration", "", "calibration per ESC", BAD), ("no error detection", "", "no error detection", BAD), ("A digital protocol", "DShot", "no calibration, checksum", GOOD), ("reproducible", "", "same command for each motor", GOOD)], -5.6, -1.6, 5.9, 1.4, .85, 38)

    def p_esc_6(self, t):
        self.top("throttle values")
        self.spec(t, [("The value zero", "0", "disarmed", BAD), ("from one to forty seven", "1 to 47", "reserved for commands", GREY_A), ("starts at forty eight", "48 to 2047", "throttle", GOOD)], -4.8, -.6, 5.2, 1.2, 1.05, 44)
        t.at("off by one error", FadeIn(T("off by one: a different message", 0, -2.2, 42, KEY)))

    def p_esc_7(self, t):
        self.show([FadeIn(T("throttle command", 0, 1.6, 48, KEY))], rt=.3)
        self.lines(t, [("Is it thrust", T("thrust?", -3.6, -.2, 48)), ("torque", T("torque?", 0, -.2, 48)), ("or speed", T("speed?", 3.6, -.2, 48))])

    def p_esc_8(self, t):
        self.top("from command to thrust")
        self.flow(t, [("a share of the battery voltage", "share of battery voltage", POWER), ("The resulting speed", "motor speed", GREY_B), ("the thrust depends", "thrust", GOOD)], .6, -5.8, 5.8, 1.2, .9, 36)
        t.at("As the battery discharges", FadeIn(self.cell((-4.5, -1.6), .7, .35, POWER)))
        t.at("log the battery voltage", FadeIn(T("measure it, and log the voltage", 1.9, -1.6, 38, KEY)))

    def p_esc_9(self, t):
        self.top("key points")
        self.points(t, [("sixteen bit frame", "16-bit frame with a checksum"), ("Zero means disarmed", "0 = disarmed", BAD), ("not a thrust", "command is not thrust: measure the mapping")], -5.4, 1.4, 1.3, 46)

    # ============================================================ 5 - motors, propellers and battery
    def p_prop_1(self, t):
        self.show([FadeIn(self.motor((-4.2, -.1), 1.8))], rt=.3)
        self.spec(t, [("One one oh two", "size", "1102", KEY), ("eleven millimetres", "stator diameter", "11 mm"), ("two millimetres", "stator height", "2 mm"), ("the velocity constant", "KV", "rpm per volt, no load", POWER)], -1.6, 2.0, 6.3, 1.7, 1.0, 38)

    def p_prop_2(self, t):
        self.top("speed without load")
        self.eqs(t, [("fourteen thousand", r"14\,000\ \tfrac{\mathrm{rpm}}{\mathrm{V}} \times 3.8\ \mathrm{V}"), ("fifty three thousand", r"= 53\,200\ \mathrm{rpm}", KEY), ("nine hundred revolutions", r"\approx 890\ \mathrm{rev/s}", KEY)], 0, 1.2, 1.2, 62)
        t.at("With a propeller", FadeIn(T("with a propeller: well below", 0, -2.4, 38, GREY_A)))

    def p_prop_3(self, t):
        self.top("the same motor size, different KV")
        self.spec(t, [("fourteen thousand", "14 000 KV", "listed for 2 cells", SENSE), ("twenty one thousand", "21 000 KV", "used by the maker with 1 cell", POWER)], -5.4, -.9, 5.8, 1.2, 1.1, 42)
        t.at("the maximum thrust", FadeIn(T("KV too low on 1 cell:", 0, -1.2, 40)), FadeIn(T("less maximum thrust", 0, -2.0, 42, BAD)))
        t.at("the control authority", FadeIn(T("and less control authority", 0, -2.75, 38, BAD)))

    def p_prop_4(self, t):
        self.top("thrust in hover")
        self.eqs(t, [("fifty grams", r"0.050\ \mathrm{kg} \times 9.81\ \mathrm{m/s^2} = 0.49\ \mathrm{N}"), ("zero point one two", r"0.49\ \mathrm{N} / 4 = 0.12\ \mathrm{N\ per\ motor}", KEY)], 0, 1.2, 1.3, 56)
        t.at("needs headroom", FadeIn(T("headroom for control", 0, -1.3, 40, GOOD)))
        t.at("measure the maximum thrust", FadeIn(T("measure the maximum thrust first", 0, -2.2, 40)))

    def p_prop_5(self, t):
        self.show([FadeIn(self.whoop_top((-3.7, 0), 1.05))], rt=.3)
        t.at("forty five millimetres", FadeIn(T("3 blades, 45 mm", 2.9, 2.1, 40, KEY)))
        t.at("Two rotate clockwise", FadeIn(T("2 × CW", 1.6, 1.0, 42, SENSE)), FadeIn(T("2 × CCW", 4.4, 1.0, 42, POWER)))
        t.at("controls yaw", FadeIn(T("torque difference: yaw", 2.9, .1, 38)))
        t.at("A swapped propeller", FadeIn(self.motor((1.3, -1.7), .7, prop=True)), FadeIn(arrow2([1.3, -.85, 0], [1.3, -.35, 0], BAD, sw=9, tip=.22)))
        t.at("no test with", FadeIn(T("not detectable", 4.4, -1.4, 38, BAD)), FadeIn(T("without propellers", 4.4, -2.0, 34, BAD)))

    def p_prop_6(self, t):
        self.show([FadeIn(self.cell((-4.6, .3), .95))], rt=.3)
        self.spec(t, [("five hundred and eighty", "capacity", "580 mAh", GOOD), ("in four minutes", "flight time", "4 min"), ("eight point seven", "average current", "8.7 A", KEY), ("rate of fifteen", "discharge rate", "15 C", BAD)], -1.3, 2.2, 6.3, 1.7, 1.0, 40)

    def p_prop_7(self, t):
        self.top("voltage sag")
        self.eqs(t, [("twenty milliohms", r"R \approx 20\ \mathrm{m\Omega}\ \text{(assumed)}"), ("zero point one seven", r"8.7\ \mathrm{A} \times 20\ \mathrm{m\Omega} \approx 0.17\ \mathrm{V}", KEY)], 0, 1.3, 1.2, 56)
        self.points(t, [("a loss of thrust", "loss of thrust", BAD), ("a reset", "worst case: reset of the MCU", BAD)], -3.4, -1.1, 1.0, 40)

    def p_prop_8(self, t):
        d = self.whoop((-3.0, .4), 1.4)
        self.show([FadeIn(d)], rt=.3)
        self.spec(t, [("thirty grams", "without battery", "30 g"), ("about fifty with it", "with battery", "50 g", KEY)], .6, 4.4, 6.3, 1.9, .9, 38)
        t.at("the centre of mass", FadeIn(ok(Dot([-3.0, .05, 0], radius=.15, color=BAD))), FadeIn(tex(r"5\ \mathrm{mm} \times \tfrac{20\ \mathrm{g}}{50\ \mathrm{g}} = 2\ \mathrm{mm}", size=52, color=BAD).move_to([3.4, -.5, 0])))
        t.at("the integrator", FadeIn(T("the integrator compensates the offset", 0, -2.2, 38, GOOD)))

    def p_prop_9(self, t):
        self.top("key points")
        self.points(t, [("Match the K V", "KV matches the number of cells"), ("measure thrust", "thrust: measured, not assumed"), ("fix the battery", "battery in a reproducible position"), ("Voltage and centre of mass", "voltage and centre of mass: in the plant model", GOOD)], -5.6, 1.8, 1.15, 44)

    # ============================================================ 6 - additional sensors
    def p_sens_1(self, t):
        self.top("observability with gyroscope and accelerometer")
        self.spec(t, [("roll and pitch", "roll, pitch", "observable: gravity", GOOD), ("the heading remains", "heading", "unobservable", BAD), ("Height and horizontal position", "height, position", "no reference", BAD)], -5.4, -.4, 5.8, 1.2, 1.1, 44)

    def p_sens_2(self, t):
        self.top("three additional sensors")
        self.spec(t, [("A magnetometer", "magnetometer", "heading, Module 6", SENSE), ("A laser range sensor", "laser range", "height, Module 9", BAD), ("an optical flow sensor", "optical flow", "horizontal velocity, Module 9", GOOD)], -5.7, -1.7, 6.0, 1.2, 1.1, 42)

    def p_sens_3(self, t):
        self.show([FadeIn(self.chip((0, .9), "magnetometer", 3.4, 1.1, SENSE, 38, 4))], rt=.3)
        t.at("the field of the Earth", FadeIn(arrow2([-6.0, .9, 0], [-2.1, .9, 0], GOOD, sw=11, tip=.3)), FadeIn(T("Earth, tens of µT", -4.3, 1.6, 34, GOOD)))
        t.at("Currents in the wires", FadeIn(arrow2([6.0, 1.3, 0], [2.1, 1.05, 0], BAD, sw=11, tip=.3)), FadeIn(T("currents", 4.3, 1.75, 34, BAD)))
        t.at("magnetic material", FadeIn(arrow2([6.0, .3, 0], [2.1, .7, 0], BAD, sw=11, tip=.3)), FadeIn(T("motors", 4.3, 0, 34, BAD)))
        self.spec(t, [("On a satellite", "satellite", "sensor on a boom"), ("a few centimetres", "this vehicle", "a few centimetres", BAD)], -3.9, .3, 4.3, -1.3, .95, 38)

    def p_sens_4(self, t):
        self.top("field of a long straight wire")
        t.at("A long straight wire", FadeIn(tex(r"B = \frac{\mu_0 I}{2\pi r}", size=64).move_to([-3.2, .8, 0])))
        t.at("sixty microteslas", FadeIn(tex(r"\frac{\mu_0 \cdot 9\ \mathrm{A}}{2\pi \cdot 3\ \mathrm{cm}} = 60\ \mu\mathrm{T}", size=60, color=BAD).move_to([3.0, .8, 0])))
        t.at("as large as the field", FadeIn(T("as large as the field of the Earth", 0, -.9, 40)))
        t.at("partly cancel", FadeIn(T("supply and return close together: partial cancellation", 0, -2.0, 38, GOOD)))

    def p_sens_5(self, t):
        self.top("key points")
        g, P = self.chart((-6.1, -2.2), 5.2, 3.8, (0, 4), (0, 1.1), "distance", "dipole field")
        x = np.linspace(.98, 4, 60)
        t.at("a magnetic dipole", FadeIn(g), Create(self.curve(P, x, x ** -3., BAD)), rt=1.0)
        t.at("a factor of eight", FadeIn(Dot(P(1, 1), radius=.12)), FadeIn(Dot(P(2, 1 / 8), radius=.12)), FadeIn(tex(r"2r \;\Rightarrow\; B/8", size=56, color=KEY).move_to([3.0, 2.0, 0])))
        t.at("on top of the canopy", FadeIn(self.whoop((3.0, -.5), 1.2)), FadeIn(ok(VGroup(Line([3.0, .2, 0], [3.0, .75, 0], color=GREY_B, stroke_width=9), Square(.33, color=SENSE, fill_color=DARK, fill_opacity=1, stroke_width=6).move_to([3.0, .85, 0])))))
        t.at("on the complete vehicle", FadeIn(T("calibrate with the battery fitted", 2.9, -2.2, 34, GOOD)))

    def p_sens_6(self, t):
        self.show([FadeIn(self.whoop((-4.2, 1.4), .85, eye=True)), FadeIn(self.floor(-2.3, -6.4, -1.8))], rt=.3)
        t.at("infrared laser pulse", FadeIn(self.beam((-3.6, 1.25), 3.45, 6)))
        self.spec(t, [("class one", "laser", "class 1, eye-safe", GOOD), ("two metres", "range", "8 cm to 2 m", KEY), ("six point seven", "1 m height", "6.7 ns"), ("sixty seven", "1 cm resolution", "67 ps")], -1.0, 2.6, 6.3, 1.7, 1.0, 38)

    def p_sens_7(self, t):
        self.top("from optical flow to velocity")
        t.at("an angular rate", FadeIn(tex(r"v \;=\; (\,\dot\varphi_{\mathrm{flow}} \;-\; \omega_{\mathrm{gyro}}\,)\; h", size=72, color=KEY).move_to([0, .9, 0])))
        for w, s, x, c in (("subtract the rotation", "gyroscope", 0.0, SENSE), ("multiply by the height", "range sensor", 4.4, BAD)):
            t.at(w, FadeIn(self.tag(s, (x, -1.1), c, 38)))

    def p_sens_8(self, t):
        self.show([FadeIn(tex(r"v = (\dot\varphi - \omega)\, h", size=72).move_to([0, 1.2, 0]))], rt=.3)
        t.at("the error budget", FadeIn(T("error budget?", 0, -.6, 50, KEY)))

    def p_sens_9(self, t):
        self.top("one measurement system")
        t.at("the relative error", FadeIn(tex(r"\frac{\delta v}{v} = \frac{\delta h}{h}", size=72, color=KEY).move_to([-3.4, .5, 0])))
        t.at("five percent", FadeIn(T("5 % in height: 5 % in velocity", 2.9, 1.1, 36)))
        t.at("aren't independent", FadeIn(T("correlated errors", 2.9, .1, 38, BAD)))
        t.at("common time stamps", FadeIn(self.tag("common time stamps", (0, -1.9), GOOD, 42)))

    def p_sens_10(self, t):
        self.top("range and flow module, 2 g")
        self.spec(t, [("sixty lux", "illumination", "> 60 lux", KEY), ("two centimetres", "lens to ground at take-off", "> 2 cm", KEY)], -5.2, 1.6, 5.6, .9, 1.2, 44)

    def p_sens_11(self, t):
        self.top("key points")
        self.spec(t, [("The magnetometer", "magnetometer", "heading: layout and calibration", SENSE), ("The range sensor", "range", "height", BAD), ("optical flow", "range + gyroscope + flow", "horizontal velocity", GOOD)], -6.0, -.4, 6.3, 1.4, 1.2, 38)

    # ============================================================ 7 - radio link and kill switch
    def p_link_1(self, t):
        self.show([FadeIn(self.remote((-3.6, -.2), 1.25))], rt=.3)
        t.at("the kill switch", FadeIn(self.remote((-3.6, -.2), 1.25, kill=True)), FadeIn(T("kill switch", 2.9, 1.5, 54, BAD)))
        t.at("stops all four motors", FadeIn(T("stops all four motors", 2.9, .4, 40)))
        t.at("Without a working", FadeIn(self.tag("no kill switch, no test", (2.9, -1.2), KEY, 40)))

    def p_link_2(self, t):
        self.show([FadeIn(T("software can also stop the motors", 0, .9, 44))], rt=.3)
        t.at("Why isn't that enough", FadeIn(T("why is that not enough?", 0, -.4, 48, KEY)))

    def p_link_3(self, t):
        self.top("independence of the safety function")
        t.at("the item under test", FadeIn(self.block("estimator, controllers", (-.4, 1.0), GREY_B, 4.6, 1.0, 34)), FadeIn(T("item under test", 4.2, 1.0, 34, GREY_A)))
        y = -.7
        t.at("the receiver sits", FadeIn(self.block("receiver", (-4.6, y), GOOD, 2.5, 1.0, 36)))
        t.at("the path from the switch", FadeIn(self.block("disarm", (-.4, y), BAD, 2.5, 1.0, 36)), FadeIn(self.block("motors", (3.8, y), POWER, 2.5, 1.0, 36)), FadeIn(ok(arrow2([-3.3, y, 0], [-1.7, y, 0], BAD, sw=9, tip=.25))), FadeIn(ok(arrow2([.9, y, 0], [2.5, y, 0], BAD, sw=9, tip=.25))))
        t.at("test it at the beginning", FadeIn(T("short path, tested in every session", 0, -2.2, 40, KEY)))

    def p_link_4(self, t):
        self.top("ExpressLRS: conditions for binding")
        self.points(t, [("the same major firmware", "same major firmware version", GOOD), ("the same regulatory domain", "same regulatory domain", GOOD)], -4.6, .8, 1.3, 46)

    def p_link_5(self, t):
        self.top("European Union, 2.4 GHz")
        self.spec(t, [("listen before it transmits", "access", "listen before talk (LBT)", KEY), ("one hundred milliwatts", "power", "100 mW", KEY), ("the designation", "designation", "EU-LBT, both sides", GOOD)], -5.2, -1.2, 5.6, 1.2, 1.1, 42)
        t.at("you may not operate", FadeIn(T("other regions: not permitted here", 0, -2.4, 38, BAD)))

    def p_link_6(self, t):
        self.show([FadeIn(self.remote((-4.2, -.2), .95))], rt=.3)
        self.points(t, [("a safety component", "safety component", BAD), ("Keep the path", "short path to the motors"), ("test it before", "tested before every session"), ("the European version", "EU-LBT", GOOD)], -1.0, 1.5, 1.05, 42)

    # ============================================================ 8 - procurement checks
    def p_buy_1(self, t):
        self.top("complete kit")
        t.at("three hundred and seventy", FadeIn(T("≈ 375 € + shipping", 0, .9, 60, KEY)))
        t.at("The buying guide", FadeIn(T("sources and prices: buying guide, December 2026", 0, -.5, 38)))
        t.at("verify each item", FadeIn(T("verify price, stock and variant", 0, -1.6, 40, GOOD)))

    def check_(self, k, s):
        return VGroup(T(str(k), -5.7, 2.2, 56, KEY, weight="BOLD"), txt(s, 42).move_to([-5.0, 2.2, 0], aligned_edge=LEFT))

    def p_buy_2(self, t):
        self.top("key points")
        t.at("the variant of the flight", FadeIn(self.check_(1, "flight controller variant")))
        self.spec(t, [("four two six eight eight", "ICM-42688", "required", GOOD), ("six thousand", "MPU-6000", "older variant", BAD), ("the version with the receiver", "receiver", "included", GOOD)], -5.0, .4, 5.0, .9, 1.05, 42)

    def p_buy_3(self, t):
        self.top("key points")
        t.at("Second", FadeIn(self.check_(2, "propulsion")))
        self.spec(t, [("The K V", "KV", "suited to one cell", GOOD), ("the bore", "propeller bore", "1.5 mm, as the shaft", GOOD)], -5.0, .2, 5.4, .7, 1.1, 42)

    def p_buy_4(self, t):
        self.top("key points")
        t.at("Third", FadeIn(self.check_(3, "supply of the sensor module")))
        self.spec(t, [("four point five", "module", "4.5 to 5.5 V", KEY), ("A single cell", "one cell", "less over most of the discharge", BAD), ("the regulated five volt", "supply", "regulated 5 V output", GOOD)], -5.0, -1.2, 5.8, .9, 1.05, 42)

    def p_buy_5(self, t):
        self.top("key points")
        t.at("Fourth", FadeIn(self.check_(4, "radio domain: EU-LBT on both sides")))
        t.at("And fifth", FadeIn(self.check_(5, "charger").shift(1.6 * DOWN)))
        self.spec(t, [("four point three five", "high voltage LiPo", "4.35 V", KEY), ("instead of four point two", "standard LiPo", "4.20 V", GREY_A)], -5.0, 1.6, 4.6, -.7, 1.0, 42)

    def p_buy_6(self, t):
        self.top("on delivery: the magnetometer chip")
        self.lines(t, [("two different chips", [FadeIn(self.chip((-3.0, .5), "HMC5883L", 3.4, 1.4, GREY_B, 40, 5)), FadeIn(self.chip((3.0, .5), "QMC5883L", 3.4, 1.4, SENSE, 40, 5))]), ("aren't compatible", T("different register maps", 0, -1.2, 42, BAD)), ("Read the marking", T("read the marking on the chip", 0, -2.2, 40, KEY))])

    def p_buy_7(self, t):
        self.show([FadeIn(T("order everything at the beginning?", 0, .5, 48, KEY))], rt=.3)

    def p_buy_8(self, t):
        self.top("key points")
        self.spec(t, [("Modules three to five", "Modules 3 to 5", "flight controller, USB cable"), ("The magnetometer follows", "Module 6", "magnetometer"), ("the propulsion", "Module 7", "propulsion, radio, test stands"), ("in Module nine", "Module 9", "range and flow module")], -5.8, -1.6, 6.1, 1.9, .95, 40)
        t.at("end of life", FadeIn(self.tag("end of life: buy early", (0, -2.4), BAD, 40)))

    def p_buy_9(self, t):
        self.top("checklist")
        self.points(t, [("the sensor variant", "sensor variant and receiver"), ("the K V", "KV and shaft"), ("the five volt supply", "5 V supply"), ("the radio domain", "radio domain"), ("the charge voltage", "charge voltage")], -4.0, 1.4, .9, 42)

    # ============================================================ 9 - test sequence
    def p_plan_1(self, t):
        m = self.path_(0, .3)
        self.show([FadeIn(m)], rt=.3)
        t.at("five stages", self.lit(m, 5, .3), rt=1.0)
        t.at("a few additional degrees", FadeIn(T("each stage releases a few degrees of freedom", 0, -1.7, 40, KEY)))

    def p_plan_2(self, t):
        self.top("key points")
        t.at("Stage one is the bench", FadeIn(self.whoop((-4.5, -.3), .7, props=False, load=False)), FadeIn(self.desk(-.8, -6.0, -3.0)), FadeIn(T("1  bench", -4.5, 1.9, 38, KEY)), FadeIn(T("no propellers, USB", -4.5, -2.2, 32)))
        t.at("Stage two", FadeIn(self.hinge((0, .2), 0, .7)), FadeIn(T("2  hinge", 0, 1.9, 38, KEY)), FadeIn(T("1 rotation", 0, -2.2, 34)))
        t.at("Stage three", FadeIn(self.ballstand((4.5, -.1), 8, .7)), FadeIn(T("3  ball joint", 4.5, 1.9, 38, KEY)), FadeIn(T("3 rotations", 4.5, -2.2, 34)))

    def p_plan_3(self, t):
        self.top("key points")
        t.at("Stage four", FadeIn(self.floor(-1.4, -6.0, -.8)), FadeIn(self.tether((-3.4, .5), -1.4, 0, .75, .2)), FadeIn(T("4  tethered hover", -3.4, 1.9, 38, KEY)), FadeIn(T("6 DOF, limited range", -3.4, -2.2, 34)))
        t.at("Stage five", FadeIn(self.floor(-1.4, .8, 6.0)), FadeIn(self.whoop((3.4, .5), .75)), FadeIn(T("5  free flight", 3.4, 1.9, 38, KEY)))
        t.at("acceptance criteria", FadeIn(T("only after acceptance", 3.4, -2.2, 34, GOOD)))

    def p_plan_4(self, t):
        self.show([FadeIn(self.ingenuity((-4.3, -.6), 1.15)), FadeIn(self.title_("tests of the Mars helicopter"))], rt=.3)
        self.points(t, [("force and torque sensor", "force and torque sensor"), ("then on a gimbal", "gimbal"), ("a swing arm", "swing arm"), ("compared with the model", "identify, compare with the model", GOOD)], -1.3, 1.2, 1.0, 40)

    def p_plan_5(self, t):
        self.show([FadeIn(T("benefit compared with a careful first flight?", 0, .5, 44, KEY))], rt=.3)

    def p_plan_6(self, t):
        self.top("fault isolation")
        self.points(t, [("a sensor misalignment", "misalignment", BAD), ("a wrong mixer sign", "mixer sign", BAD), ("an unstable gain", "unstable gain", BAD), ("a swapped propeller", "wrong propeller", BAD)], -6.1, 1.3, .85, 36, 3.6)
        t.at("a crash after less", FadeIn(self.block("the same crash", (.1, 0), BAD, 3.4, 1.0, 34)))
        t.at("On the hinge", FadeIn(self.hinge((4.4, .5), 10, .75)), FadeIn(T("one active loop", 4.4, -1.6, 34, GOOD)), FadeIn(T("repeatable", 4.4, -2.3, 34, GOOD)))

    def p_plan_7(self, t):
        self.show([FadeIn(self.path_(5, .8))], rt=.3)
        t.at("acceptance criteria", FadeIn(T("acceptance criteria for each stage", 0, -1.2, 40, KEY)))
        t.at("validates a part", FadeIn(T("each stage validates a part of the model", 0, -2.1, 40, GOOD)))

    # ============================================================ 10 - summary
    def p_recap_1(self, t):
        self.top("key points")
        self.flow(t, [("a chain of sensors", "sensors", SENSE), ("one microcontroller", "MCU", KEY), ("speed controllers", "ESC", POWER), ("four motors", "motors", POWER)], .9, h=1.2, size=38)
        t.at("one kilohertz", FadeIn(T("1 kHz", -5.0, -.4, 40, SENSE)))
        t.at("The total delay", FadeIn(T("total delay limits the bandwidth", 0, -1.6, 44, BAD)))

    def p_recap_2(self, t):
        self.top("known limitations")
        self.points(t, [("Single precision arithmetic", "single precision", BAD), ("a bias that drifts", "bias drift with temperature", BAD), ("thrust that depends", "thrust depends on battery voltage", BAD), ("a magnetometer close", "magnetometer close to currents", BAD)], -4.9, 1.2, 1.05, 42)

    def p_recap_3(self, t):
        self.top("key points")
        self.points(t, [("Range, flow and gyroscope", "range + flow + gyroscope: velocity", SENSE), ("The remote control", "remote control: safety component", BAD), ("the test sequence", "test sequence: one stage after the other", GOOD)], -5.2, 1.4, 1.3, 44)

    def p_recap_4(self, t):
        self.top("preparation: interface list per item")
        self.points(t, [("its interface", "interface"), ("its supply voltage", "supply voltage"), ("its rate", "rate"), ("the failure", "failure if missing or wrong")], -3.6, 1.2, 1.0, 44)

    def p_recap_5(self, t):
        self.top("key points")
        t.at("the safety concept", FadeIn(T("next: safety concept", 0, 1.9, 50, KEY)))
        self.points(t, [("the hazards", "hazards: propellers, lithium batteries", BAD), ("the inhibits", "inhibits and failsafes", GOOD), ("the legal framework", "legal framework in Germany")], -4.4, .6, 1.1, 42)
