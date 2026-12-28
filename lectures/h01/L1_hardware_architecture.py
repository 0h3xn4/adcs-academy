"""h01.L1 Hardware architecture: the slides (script: L1_hardware_architecture.script.md).

The parts are drawings of a generic vehicle (adcs_academy/lecture_hardware.py). Sources: L1_hardware_architecture.sources.md."""

from adcs_academy.lecture_hardware import *  # noqa: F403

# -- the numbers of the video, computed from the values that the voice says ------------------------------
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
assert round(RPM) == 53200 and round(RPM / 60) == 887 and round(HOVER, 2) == .49 and round(HOVER / 4, 2) == .12
assert round(AMPS, 1) == 8.7 and round(AMPS / .58) == 15 and round(SAG, 2) == .17 and round(CG) == 2 and round(WIRE) == 60
assert round(TOF1, 1) == 6.7 and round(TOF_CM) == 67 and 2 ** 3 == 8
TILT = R1(180 * DEGREES)                    # body axis 3 points down


class Lecture(HardwareProLecture):

    # -- introduction ------------------------------------------------------------------------------
    def p_open_1(self, t):
        v = View(-28, 26).at((3.7, -0.2), 1.75)
        r = self.cover(1, quad3d(v, lambda: TILT), "Own guidance, navigation and control software", "Quadrotor, mass about 50 g", "Stepwise tests up to autonomous hover and landing")
        self.lines(t, [("guidance, navigation", r[0]), ("a quadrotor", r[1]), ("step by step", r[2])])

    def p_open_2(self, t):
        a = self.chain(["Sensor drivers", "State estimator", "Controllers", "Mode logic", "Logging"], 1.2, -6.4, 6.4, gap=0.45)
        b = Rectangle(width=13.5, height=1.9, stroke_color=CYAN, stroke_width=2.5).move_to([0, 1.2, 0])
        c = label("Your flight software", CYAN, 25, weight="BOLD").move_to([CX0 + 0.1, 2.5, 0], aligned_edge=LEFT)
        g = self.ledger((-5.9, 5.9, -3, -0.5), callout("No autopilot stack runs underneath", AMBER), bullet("Small enough to be understood completely"),
                        bullet("Realistic enough to show what a simulation hides"))
        self.show([c, b])
        self.lines(t, [("the sensor drivers", a[0]), ("the state estimator", a[1]), ("the controllers", a[2]), ("the mode logic", a[3]), ("the logging", a[4]),
                       ("No autopilot stack", g[0]), ("small enough", g[1]), ("realistic enough", g[2])])

    def p_open_3(self, t):
        rows = [["1", "Hardware architecture", "Components, interfaces, timing"], ["2", "Safety concept", "Hazards, failsafes, regulations"], ["3 to 5", "Sensor", "Modules 3 to 5: driver, noise analysis, model"],
                ["6 and 7", "Estimation and attitude control", "Modules 6 and 7: MEKF, test stands"], ["8 and 9", "Flight", "Modules 9 and 10: landing, autonomous hover"]]
        tab = self.table(["Video", "Subject", "Content"], rows, dy=0.8, colors={0: AMBER})
        self.show([tab.head])
        self.lines(t, [("The second video", tab.r[1]), ("The remaining seven", tab.r[2], tab.r[3], tab.r[4]), ("This one provides", tab.r[0])])

    def p_open_4(self, t):
        a, b = self.two(("Assumed", "Feedback loops", "Basic electronics", "Embedded software", "Theory from the course modules"), ("Subject: effects of the hardware", "Delay", "Noise", "Limited precision", "Limited power"))
        self.show([a[0]])
        self.lines(t, [("feedback loops", a[1]), ("basic electronics", a[2]), ("embedded software", a[3]), ("comes from the course", a[4]), ("The subject here", b[0]),
                       ("through delay", b[1]), ("noise", b[2]), ("limited precision", b[3]), ("limited power", b[4])])

    def p_open_5(self, t):
        self.sections_(t, "the choice of the vehicle", "the signal chain", "the flight controller", "the speed controllers", "the propulsion", "The additional sensors", "the radio link", "the procurement", "the test sequence")

    def p_open_6(self, t):
        self.objectives(t, ("draw the signal chain", "Draw the signal chain from the sensors to the propellers"), ("the rate and the latency", "State the rate and the latency of each link"),
                        ("the limits of each component", "Name the limits of each component"), ("check an order", "Check an order for incompatible variants"))

    # -- 1 choice of the test vehicle --------------------------------------------------------------
    def p_why_1(self, t):
        c = self.chain(["IMU", "Attitude estimator", "Attitude loop", "Rate loop", "Allocator"], 0.1, gap=0.6)
        g = node("Guidance law", 2.6, 0.9, AMBER, at=(c[2].box.get_x(), 1.8))
        q = label("Quadrotor: six degrees of freedom, control architecture of a lander", INK, 27).move_to([CX0, 2.5, 0], aligned_edge=LEFT)
        u = label("Four motors: force and torque", DIM, 24).move_to([CX1, -0.95, 0], aligned_edge=RIGHT)
        self.show([q])
        self.lines(t, [("inertial measurement unit", c[0]), ("an attitude estimator", c[1]), ("an attitude loop", c[2]), ("a rate loop", c[3]), ("An allocator", c[4], u),
                       ("a guidance law", g, link(g, c[2].box))])
        self.why = u

    def p_why_2(self, t):
        x = np.linspace(0, 1, 90)
        p = Plot((CX0, 0.9, CY0, 2.6), (0, 1), (0, 60), "Time, s", "Tilt, deg", [0, .25, .5, .75, 1], [0, 20, 40, 60])
        led = self.ledger((1.6, CX1, CY0, 1.7), bullet("Sign error", ERR, mark=ERR), bullet("Wrong time stamp", ERR, mark=ERR), bullet("Unmodelled delay", ERR, mark=ERR),
                          callout("Errors in the software cannot remain hidden.", OKAY))
        self.show([p, self.simulated()])
        self.lines(t, [("A sign error", led[0]), ("a wrong time stamp", led[1]), ("an unmodelled delay", led[2]), ("a small residual", p.line(x, 2 + 1.5 * np.sin(14 * x), DIM), p.tag("stable vehicle", .55, 6, DIM, UP)),
                       ("a loss of control", p.line(x, 1.2 * np.exp(5 * x), ERR), p.tag("quadrotor", .72, 50, ERR, LEFT)), ("an advantage", led[3])])

    def p_why_3(self, t):
        d = ingenuity((-4.3, -0.4), 1.15)
        n = label("Ingenuity (schematic)", DIM).move_to([-4.3, -2.4, 0])
        tab = self.table(["Function", "Ingenuity", "This vehicle"], [["Inertial sensing", "IMU", "IMU"], ["Height", "Laser altimeter", "Laser range sensor"], ["Horizontal motion", "Downward camera", "Optical flow sensor"],
                                                                 ["Pilot in the loop", "No", "No"]], (-1.3, 1.9), width=8.0, dy=0.8, size=24)
        self.show([d, n, tab.head])
        self.lines(t, [("inertial measurement unit", tab.r[0]), ("a laser altimeter", tab.r[1]), ("a downward camera", tab.r[2]), ("without a pilot", tab.r[3])])

    def p_why_4(self, t):
        k = 1.3
        q = quad_top((-4.2, -0.2), k)
        tab = self.table(["", "75 mm ducted", "5 inch"], [["Propellers", "ducted", "open"], ["Cost", "about 375 €", "> 1000 €"], ["Injury risk", "low", "serious injuries"], ["Control problem", "same", "same"]], (-0.6, 1.9), width=7.3, dy=0.8)
        self.show([q])
        self.lines(t, [("seventy five millimetre", tab.head, tab.r[0]), ("eighty millimetres apart", dimline((-4.2 - k, -.2 - k), (-4.2 + k, -.2 + k), " "), label("80 mm", AMBER, 24).move_to([-6.0, -.2, 0])), ("more than a thousand", tab.r[1]),
                       ("serious injuries", tab.r[2]), ("The control problem", tab.r[3])])

    def p_why_5(self, t):
        tab = self.table(["Property", "Value", "Consequence"], [["Payload", "a few grams", "Choice of the sensors"], ["Endurance", "3 to 4 min per battery", "Short tests, several batteries"],
                                                              ["Magnetometer", "centimetres from several amperes", "Calibration on the vehicle (Module 6)"]], dy=0.95, colors={2: AMBER})
        self.show([tab.head])
        self.lines(t, [("The payload", tab.r[0]), ("the endurance", tab.r[1]), ("the magnetometer", tab.r[2])])

    def p_why_6(self, t):
        self.results(t, ("the control architecture", "Control architecture of a lander", OKAY), ("unstable in open loop", "Unstable in open loop: errors become visible", OKAY),
                     ("its small mass", "Small mass: manageable risk", OKAY), ("The price", "Price: payload, endurance, magnetic cleanliness", AMBER), title="Choice of the vehicle")

    # -- 2 signal chain and timing ----------------------------------------------------------------------
    def loop_(self):
        c = self.chain([("Sensors", "IMU, range, flow"), ("Microcontroller", "estimator, control"), ("Speed controllers", "4 × ESC"), ("Motors", "and propellers")], 1.5, h=1.15, gap=0.9)
        dyn = node("Vehicle dynamics", 3.2, 0.9, at=(0, -0.2))
        back = VGroup(link(c[3].box, dyn, via=[(c[3].box.get_x(), -0.2)]), link(dyn, c[0].box, via=[(c[0].box.get_x(), -0.2)]))
        return c, dyn, back

    def p_chain_1(self, t):
        self.c, dyn, back = self.loop_()
        self.show([])
        self.lines(t, [("The sensors are", self.c[0]), ("One microcontroller", self.c[1]), ("the electronic speed controllers", self.c[2]), ("four motors", self.c[3]), ("the vehicle dynamics", dyn, back)])

    def p_chain_2(self, t):
        y0, w = -2.6, 2.4
        ax = VGroup(*[Line([-5.4 + w * i, y0 - 0.1, 0], [-5.4 + w * i, y0 + 1.55, 0], color=FAINT, stroke_width=2) for i in range(6)])
        irq = VGroup(*[Rectangle(width=0.06, height=0.5, stroke_width=0, fill_color=AMBER, fill_opacity=1).move_to([-5.4 + w * i, y0 + 1.2, 0]) for i in range(6)])
        job = VGroup(*[Rectangle(width=1.35, height=0.5, stroke_width=0, fill_color=CYAN, fill_opacity=.85).move_to([-5.32 + w * i + .675, y0 + 0.4, 0]) for i in range(5)])
        n = VGroup(label("Interrupt", AMBER, 21).move_to([-6.7, y0 + 1.2, 0], aligned_edge=LEFT), label("Task", CYAN, 21).move_to([-6.7, y0 + 0.4, 0], aligned_edge=LEFT))
        d = dimline((-5.4, y0 - .3), (-5.4 + w, y0 - .3), "1 ms", DOWN, INK, 21, .08)
        t.at("one kilohertz", ax, irq, n[0])
        t.at("triggers the processing", job, n[1])
        t.at("one millisecond", d)

    def p_chain_3(self, t):
        parts = [("Read", .10, C3), ("Filter", .24, OKAY), ("Control", .13, CYAN), ("Mix", .06, AMBER), ("Log", .08, DIM), ("Margin", .39, FAINT)]
        e = MathTex(r"168\ \mathrm{MHz}\times 1\ \mathrm{ms} = 168\,000\ \mathrm{cycles}", font_size=48, color=INK).move_to([0, 1.7, 0])
        x, bars = -6.5, []
        for s, w, c in parts:
            b = Rectangle(width=13 * w, height=0.95, stroke_color=INK, stroke_width=2, fill_color=c, fill_opacity=.55).move_to([x + 6.5 * w, -0.3, 0])
            bars.append(VGroup(b, label(s, INK, 22).move_to([x + 6.5 * w, -1.15 if s not in ("Mix",) else 0.5, 0])))
            x += 13 * w
        d = dimline((-6.5, -1.9), (6.5, -1.9), "one control cycle, 1 ms (schematic division)", DOWN, DIM, 22)
        self.show([])
        self.lines(t, [("one hundred and sixty eight megahertz", e), ("Reading the sensor", bars[0], d), ("propagating the filter", bars[1]), ("two control loops", bars[2]), ("mixing", bars[3]), ("logging", bars[4]), ("with margin", bars[5])])

    def p_chain_4(self, t):
        w = np.linspace(0, 200, 60)
        p = Plot((CX0, 0.6, CY0, 2.6), (0, 200), (-60, 0), "Frequency, rad/s", "Phase of a pure delay, deg", [0, 50, 100, 150, 200], [-60, -40, -20, 0])
        self.led = self.ledger((1.3, CX1, CY0, 2.3), eq(r"G(s) = e^{-sT}", cap="Pure time delay"), eq(r"\Delta\varphi = -\,\omega\,T", cap="Phase", color=AMBER),
                               eq(r"\omega_c T = 100\ \tfrac{\mathrm{rad}}{\mathrm{s}}\times 5\ \mathrm{ms} = 0.5\ \mathrm{rad}", size=36, cap="Example"), callout(f"{PHASE:.0f}° of phase margin are lost.", ERR), gap=0.42)
        self.p = p
        self.show([p])
        self.lines(t, [("A pure time delay", self.led[0], p.line(w, -np.degrees(w * .005), CYAN), p.tag("5 ms", 150, -39, CYAN, UP + RIGHT)), ("in proportion to", self.led[1])])

    def p_chain_5(self, t):
        self.lines(t, [("one hundred radians", self.p.dots([100], [-PHASE], AMBER, .09)), ("zero point five radians", self.led[2]), ("twenty nine degrees", self.led[3], self.p.tag(f"−{PHASE:.0f}°", 100, -PHASE, AMBER, LEFT + DOWN))])

    def p_chain_6(self, t):
        tab = self.table(["Contribution", "Determined by", "Influence"], [["Motor and propeller", "Time constant of the parts", "fixed"], ["Sampling", "Output data rate", "design"], ["Sensor filter", "Bandwidth setting", "design"],
                                                                      ["Computation", "Code, numeric type", "design"], ["Motor command", "Protocol, order of the tasks", "design"]], dy=0.68, colors={0: AMBER})
        c = callout("Module 7: measure the sum, and compare it with the simulation.")(13.5).move_to([0, -2.7, 0])
        self.show([tab.head])
        self.lines(t, [("The motor and the propeller", tab.r[0]), ("The sampling", tab.r[1]), ("the on chip filter", tab.r[2]), ("the computation time", tab.r[3]), ("the transmission", tab.r[4]), ("In Module seven", c)])

    def p_chain_7(self, t):
        self.results(t, ("what information", "Which information does the component add to the loop?", CYAN), ("how much delay", "How much delay and uncertainty does it add?", AMBER), title="Criteria for each component")

    # -- 3 flight controller ------------------------------------------------------------------------------
    def p_fc_1(self, t):
        self.pcb = pcb((-4.3, -0.3), 1.2, on=(), names=False)
        a = self.ledger((-1.2, CX1, CY0, 2.2), head("All-in-one flight controller, about 5 g"), bullet("Microcontroller (MCU)"), bullet("Inertial measurement unit (IMU)"), bullet("Flash memory for logs"),
                        bullet("Radio receiver (RX)"), bullet("Speed controller for four motors (ESC)"), gap=0.42)
        on = pcb((-4.3, -0.3), 1.2)
        self.show([self.pcb])
        self.lines(t, [("about five grams", a[0]), ("the microcontroller", a[1], on.unit["mcu"]), ("the inertial measurement unit", a[2], on.unit["imu"]), ("a flash memory", a[3], on.unit["log"]),
                       ("the radio receiver", a[4], on.unit["rx"]), ("a speed controller", a[5], on.unit["esc"])])

    def part(self, *on):
        self.show([pcb((-4.3, -0.3), 1.2, on=on)])

    def p_fc_2(self, t):
        self.part("mcu")
        tab = self.tab = self.table(["Microcontroller", ""], [["Type", "STM32F405"], ["Core", "Arm Cortex-M4"], ["Flash", "up to 1 MB"], ["Main memory", "192 KB"], ["Floating point unit", "single precision"]], (-1.2, 2.3), width=7.9, dy=0.62)
        self.c = callout("Sufficient for a filter with six states. Too small for Linux or a large flight software framework.")(7.9).move_to([2.75, -2.5, 0])
        self.lines(t, [("The microcontroller is", tab.head), ("F four oh five", tab.r[0]), ("an Arm Cortex", tab.r[1]), ("one megabyte", tab.r[2]), ("main memory", tab.r[3]), ("That's generous", self.c)])

    def p_fc_3(self, t):
        d = callout("Double precision is emulated in software. The numeric type of the filter is a design decision (Module 6).", AMBER)(7.9).move_to(self.c)
        self.lines(t, [("single precision", self.tab.r[4]), ("Double precision is", FadeOut(self.c), d)])

    def p_fc_4(self, t):
        self.part("imu")
        tab = self.tab = self.table(["Inertial measurement unit", "ICM-42688-P"], [["Gyroscope", "3 axes, ±15.6 to ±2000 °/s"], ["Accelerometer", "3 axes, ±2 to ±16 g"], ["Rate noise density", "2.8 mdps/√Hz"], ["Bias over temperature", "±5 mdps/°C"]], (-1.2, 2.3), width=7.9, dy=0.68)
        self.lines(t, [("four two six eight eight", tab.head), ("two thousand degrees", tab.r[0]), ("sixteen g", tab.r[1])])

    def p_fc_5(self, t):
        self.lines(t, [("two point eight millidegrees", self.tab.r[2]), ("five millidegrees", self.tab.r[3])])

    def p_fc_6(self, t):
        g = self.ledger((-1.2, CX1, CY0, -1.0), eq(r"5\,\tfrac{\mathrm{mdeg/s}}{^\circ\mathrm C}\times 10\,^\circ\mathrm C = 0.05\,\tfrac{\mathrm{deg}}{\mathrm s} \;\Rightarrow\; 3\,\tfrac{\mathrm{deg}}{\mathrm{min}}", size=38, color=AMBER),
                        callout("The gyro bias is a state of the filter.", OKAY), gap=0.4)
        self.lines(t, [("zero point zero five", g[0]), ("a state of the filter", g[1])])

    def p_fc_7(self, t):
        self.part("log")
        tab = self.table(["Log memory", ""], [["Size", "8 MB"], ["Sample", "time, 6 values, counter, CRC"], ["Size of a sample", "about 20 bytes"], ["Data rate at 1 kHz", "20 kB/s"], ["Memory full after", "7.0 min"]], (-1.2, 2.3), width=7.9, dy=0.68, size=23, colors={4: AMBER})
        c = callout("Longer than a flight. The log content has to be planned.")(7.9).move_to([2.75, -2.65, 0])
        self.lines(t, [("eight megabytes", tab.head, tab.r[0]), ("A sample with", tab.r[1]), ("about twenty bytes", tab.r[2]), ("At one kilohertz", tab.r[3]), ("less than seven minutes", tab.r[4]), ("longer than a flight", c)])

    def p_fc_8(self, t):
        a, b = self.two(("On the vehicle", bullet("No documented debug pads", ERR, mark=ERR), "Firmware over USB", "Diagnosis: logs, counters, status LED"), ("Driver development", "Separate evaluation board", "Debugger, single steps"))
        self.show([a[0]])
        self.lines(t, [("no documented debug pads", a[1]), ("over U S B", a[2]), ("logs, counters", a[3]), ("To step through code", b[0], b[2]), ("a separate evaluation board", b[1])])

    def p_fc_9(self, t):
        self.results(t, ("numeric precision", "Numeric precision: single precision arithmetic", AMBER), ("bias drift", "Bias drift with temperature", AMBER), ("restricted debugging", "Restricted debugging on the vehicle", AMBER), title="Limits of the flight controller")

    # -- 4 speed controllers --------------------------------------------------------------------------------
    def p_esc_1(self, t):
        c = self.c = self.chain([("Flight controller", "your firmware"), ("ESC", "stock firmware"), ("Brushless motor", "3 phases")], 1.6, -6.3, 6.3, 1.2, 1.5)
        n = [label("throttle", AMBER, 23).next_to(c[1][0], UP, buff=.15), label("phase currents", DIM, 23).move_to([(c[1].box.get_right()[0] + c[2].box.get_left()[0]) / 2, 2.35, 0])]
        self.show([])
        self.lines(t, [("The motors are brushless", c[2].box), ("the E S C", c[1].box), ("a throttle command", c[0], c[1][0], n[0]), ("the three motor phases", c[2][0], n[1])])
        t.do(c[1], c[2], rt=.3)

    def p_esc_2(self, t):
        x = (self.c[0].box.get_right()[0] + self.c[1].box.get_left()[0]) / 2
        cut = DashedLine([x, 0.75, 0], [x, -0.7, 0], color=AMBER, stroke_width=4)
        a = label("Your system", CYAN, 25).move_to([x - 0.4, -0.2, 0], aligned_edge=RIGHT)
        b = label("Supplied component: motor commutation", DIM, 25).move_to([x + 0.4, -0.2, 0], aligned_edge=LEFT)
        c = callout("Interface: digital command", AMBER)(6.0).move_to([0, -1.8, 0])
        self.lines(t, [("the software that", b), ("The boundary of your system", cut, a), ("the digital command", c)])

    def p_esc_3(self, t):
        x0, w = -6.4, .8
        f = [VGroup(*[Rectangle(width=w, height=.85, stroke_color=c, stroke_width=3, fill_color=c, fill_opacity=.18).move_to([x0 + w * (i + .5), 1.5, 0]) for i in r]) for r, c in ((range(11), CYAN), ([11], C3), (range(12, 16), AMBER))]
        n = [label(s, c, 24).next_to(g, DOWN, buff=.2) for s, c, g in (("Throttle, 11 bits", CYAN, f[0]), ("Telemetry", C3, f[1]), ("Checksum, 4 bits", AMBER, f[2]))]
        n[1].shift([-.45, 0, 0])
        self.cap = label("DShot frame, 16 bits", INK, 26).move_to([x0, 2.4, 0], aligned_edge=LEFT)
        self.led = self.ledger((-6.4, 6.4, CY0, -.2), eq(r"16 \times 1.67\ \mu\mathrm s \approx 27\ \mu\mathrm s", cap="Transmission time at 600 kbit/s"), callout("Checksum error: the frame can be discarded.", OKAY), callout("Negligible compared with the control period of 1 ms", OKAY), gap=.35)
        self.led[0].move_to([-6.4, -.9, 0], aligned_edge=LEFT)
        self.led[1].move_to([0, -2.6, 0])
        self.led[2].move_to(self.led[1])
        self.show([self.cap])
        self.lines(t, [("sixteen bits", *[Line([x0 + w * i, 1.075, 0], [x0 + w * i, 1.925, 0], color=DIM, stroke_width=2) for i in (0, 16)]), ("Eleven bits", f[0], n[0]), ("one bit requests", f[1], n[1]), ("four bits are", f[2], n[2]), ("discard the frame", self.led[1])])

    def p_esc_4(self, t):
        self.lines(t, [("one point six seven", self.led[0]), ("the transmission delay", FadeOut(self.led[1]), self.led[2])])

    def p_esc_5(self, t):
        tab = self.table(["", "Analogue pulse", "DShot"], [["Throttle", "Pulse width", "11-bit value"], ["Calibration", "for each ESC", "none"], ["Error detection", "none", "checksum"], ["Reproducibility", "limited by the calibration", "same command for each motor"]], dy=0.85)
        self.show([tab.head])
        self.lines(t, [("An older interface", tab.r[0]), ("a calibration", tab.r[1]), ("no error detection", tab.r[2]), ("it makes the command reproducible", tab.r[3])])

    def p_esc_6(self, t):
        tab = self.table(["Value", "Meaning"], [["0", "Disarmed"], ["1 to 47", "Reserved for commands"], ["48 to 2047", "Throttle"]], (-5.5, 2.2), width=11, size=28, dy=.95, colors={0: ERR, 2: OKAY})
        c = callout("Off by one at the low end: a different message, not a small thrust error", ERR)(11).move_to([0, -2.4, 0])
        self.show([tab.head])
        self.lines(t, [("The value zero", tab.r[0]), ("from one to forty seven", tab.r[1]), ("starts at forty eight", tab.r[2]), ("An off by one error", c)])

    def p_esc_7(self, t):
        c = self.chain([("Throttle", "share of the voltage"), ("Motor speed", "depends on load"), ("Thrust", "depends on speed")], 1.0, -6.2, 6.2, 1.2, 1.4)
        u = node("Battery voltage", 3.0, .9, AMBER, at=(c[1].box.get_x(), -1.0))
        k = callout("Measure the relation, and log the battery voltage with every run.", OKAY)(12.4).move_to([0, -2.6, 0])
        self.show([])
        self.lines(t, [("The throttle command", c[0]), ("The resulting speed", c[1]), ("on the battery", u, link(u, c[1].box, color=AMBER)), ("the thrust depends", c[2]), ("The relation is", k)])

    def p_esc_8(self, t):
        self.results(t, ("sixteen bit frame", "Interface: 16-bit frame with a checksum", CYAN), ("Zero means disarmed", "Zero means disarmed", ERR), ("not a thrust", "The command is not a thrust: measure the mapping", AMBER), title="Speed controller")

    # -- 5 propulsion ---------------------------------------------------------------------------------------
    def p_prop_1(self, t):
        c = np.array([-4.6, .1, 0])
        st = VGroup(Circle(1.75, stroke_color=METAL, stroke_width=4, fill_color=PANEL, fill_opacity=1).move_to(c), Circle(1.45, stroke_color=CYAN, stroke_width=4).move_to(c),
                    *[Line(c + .45 * np.array([np.cos(a), np.sin(a), 0]), c + 1.35 * np.array([np.cos(a), np.sin(a), 0]), color=AMBER, stroke_width=14) for a in np.arange(9) * 2 * PI / 9],
                    Circle(.45, stroke_color=DIM, stroke_width=3, fill_color=STEEL, fill_opacity=1).move_to(c))
        n = label("Motor from above (schematic)", DIM, 22).move_to([-4.6, 2.35, 0])
        self.led = self.ledger((-1.6, CX1, CY0, 2.2), head("Motor 1102"), bullet("11: stator diameter, 11 mm"), bullet("02: stator height, 2 mm"), eq(r"K_V = n_0 / U\quad [\mathrm{rpm/V}]", cap="Velocity constant (no load)"),
                               eq(r"14\,000 \times 3.8\ \mathrm V = 53\,200\ \mathrm{rpm} \approx 890\ \mathrm{s}^{-1}", size=38, color=AMBER, cap="Example, one cell"), gap=.42)
        self.show([st, n])
        self.lines(t, [("One one oh two", self.led[0]), ("eleven millimetres", self.led[1], dimline((-6.05, -2.0), (-3.15, -2.0), "11 mm", DOWN)), ("two millimetres", self.led[2]), ("the velocity constant", self.led[3])])

    def p_prop_2(self, t):
        t.at("fifty three thousand", self.led[4])

    def p_prop_3(self, t):
        tab = self.table(["Variant", "Offered for", "Speed without load, one cell"], [["14 000 KV", "two cells in series", f"{RPM:,.0f} rpm".replace(",", " ")], ["about 21 000 KV", "one cell (vehicle of the manufacturer)", f"{21000 * 3.8:,.0f} rpm".replace(",", " ")]], dy=.95)
        g = self.ledger((CX0, CX1, CY0, -.6), callout("Low KV on one cell: less maximum thrust, less control authority", ERR))
        self.show([tab.head])
        self.lines(t, [("The variant with", tab.r[0]), ("twenty one thousand", tab.r[1]), ("the maximum thrust", g[0])])

    def p_prop_4(self, t):
        d = quad_side((-4.2, .2), 1.15)
        up = VGroup(*[arrow2([-4.2 + s * 1.31, .6, 0], [-4.2 + s * 1.31, 1.7, 0], OKAY, 5) for s in (-1, 1)], label("0.12 N per motor", OKAY, 23).move_to([-4.2, 2.15, 0]))
        dn = VGroup(arrow2([-4.2, -.35, 0], [-4.2, -1.9, 0], AMBER, 5), label("0.49 N", AMBER, 23).move_to([-3.4, -1.6, 0]))
        g = self.ledger((-.9, CX1, CY0, 2.1), eq(r"m\,g = 0.050\ \mathrm{kg}\times 9.81\ \tfrac{\mathrm m}{\mathrm s^2} = 0.49\ \mathrm N", size=37, cap="Weight"), eq(r"T_\mathrm{hover} = m\,g/4 = 0.12\ \mathrm N", size=37, cap="Each motor in hover"),
                        bullet("Headroom above hover for each correction"), callout("Measure the maximum thrust of one motor before you fix the limits of the allocator.", OKAY), gap=.42)
        self.show([d])
        self.lines(t, [("zero point four nine", dn, g[0]), ("zero point one two", up, g[1]), ("needs headroom", g[2]), ("Measure the maximum", g[3])])

    def p_prop_5(self, t):
        q, r = quad_top((-4.2, -.3), 1.2), quad_top((-4.2, -.3), 1.2, turn=True)
        g = self.ledger((-1.0, CX1, CY0, 2.1), head("Propellers: 3 blades, 45 mm"), bullet("Two clockwise", AMBER, mark=AMBER), bullet("Two counter-clockwise", CYAN), bullet("Reaction torques cancel in hover"), bullet("Their difference controls yaw"),
                        callout("A swapped propeller pushes air upwards. Not detectable without propellers.", ERR), gap=.38)
        self.show([q])
        self.lines(t, [("forty five millimetres", g[0]), ("Two rotate clockwise", FadeOut(q), r, g[1]), ("two counter clockwise", g[2]), ("their reaction torques", g[3]), ("controls yaw", g[4]), ("A swapped propeller", g[5])])

    def p_prop_6(self, t):
        self.tab = tab = self.table(["Battery", ""], [["Type", "one lithium polymer cell"], ["Capacity", "580 mAh"], ["Flight time", "4 min"], ["Average current", "0.58 Ah / (4/60 h) = 8.7 A"], ["Discharge rate", "15 C"]], (CX0, 2.4), width=6.6, dy=.72, size=23, colors={3: AMBER})
        self.show([tab.head])
        self.lines(t, [("one lithium polymer cell", tab.r[0]), ("five hundred and eighty", tab.r[1]), ("in four minutes", tab.r[2]), ("eight point seven", tab.r[3]), ("rate of fifteen", tab.r[4])])

    def p_prop_7(self, t):
        g = self.ledger((.5, CX1, CY0, 2.3), eq(r"R_i \approx 20\ \mathrm{m\Omega}", cap="Resistance with connector (assumed)"), eq(r"\Delta U = 8.7\ \mathrm A\times 20\ \mathrm{m\Omega} \approx 0.17\ \mathrm V", size=37, color=AMBER, cap="Voltage sag"),
                        bullet("Loss of thrust"), callout("Worst case: reset of the microcontroller", ERR), gap=.42)
        self.lines(t, [("twenty milliohms", g[0]), ("zero point one seven", g[1]), ("a loss of thrust", g[2]), ("a reset", g[3])])

    def p_prop_8(self, t):
        d = quad_side((-4.0, .4), 1.35, hi="battery")
        cg = VGroup(Dot([-3.7, .15, 0], radius=.1, color=ERR), label("centre of mass", ERR, 22).move_to([-3.7, -1.0, 0]), Line([-3.7, -.8, 0], [-3.7, .02, 0], color=ERR, stroke_width=2))
        g = self.ledger((-.6, CX1, CY0, 2.1), bullet("Mass without battery: 30 g"), bullet("Mass with battery: 50 g"), eq(r"\Delta x_\mathrm{CoM} = 5\ \mathrm{mm}\times \frac{20\ \mathrm g}{50\ \mathrm g} = 2\ \mathrm{mm}", size=37, color=AMBER, cap="Battery moved by 5 mm"),
                        bullet("Different speeds of front and rear motors"), callout("The integrator of the controller compensates for the offset."), gap=.42)
        self.show([d])
        self.lines(t, [("thirty grams", g[0]), ("about fifty with it", g[1]), ("moves the centre of mass", g[2], cg), ("The front and rear", g[3]), ("the integrator", g[4])])

    def p_prop_9(self, t):
        self.results(t, ("Match the K V", "Match the KV to the number of cells", CYAN), ("measure thrust", "Measure the thrust", CYAN), ("fix the battery", "Fix the battery in a reproducible position", CYAN), ("Voltage and centre of mass", "Voltage and centre of mass belong in the plant model", AMBER), title="Propulsion")

    # -- 6 additional sensors ----------------------------------------------------------------------------------
    def p_sens_1(self, t):
        tab = self.tab = self.table(["State", "Reference", "Additional sensor", ""], [["Roll, pitch", "Gravity", "", ""], ["Heading", "None", "", ""], ["Height", "None", "", ""], ["Horiz. velocity", "None", "", ""]], dy=.9, colors={0: OKAY})
        self.add_ = []
        for i, s in ((1, "Magnetometer (Module 6)"), (2, "Laser range sensor (Module 9)"), (3, "Optical flow sensor (Module 9)")):
            x = tab.head[2].get_left()[0]
            self.add_.append(label(s, AMBER, 24).move_to([x, tab.r[i][0].get_y(), 0], aligned_edge=LEFT))
        self.show([tab.head])
        self.lines(t, [("a reference for roll", tab.r[0]), ("the heading remains", tab.r[1]), ("Height and horizontal", tab.r[2], tab.r[3])])

    def p_sens_2(self, t):
        self.lines(t, [("A magnetometer", self.add_[0]), ("A laser range sensor", self.add_[1]), ("an optical flow sensor", self.add_[2])])

    def p_sens_3(self, t):
        m = node("Magnetometer", 2.8, 1.0, CYAN, at=(-.3, 1.0))
        src = [node(s, 3.9, .85, c, sub, at=(-4.8, y)) for s, sub, c, y in (("Field of the Earth", "a few tens of µT", OKAY, 2.2), ("Currents in the wires", None, ERR, 1.0), ("Magnetic material", "in the motors", ERR, -.2))]
        ls = [link(s, m, via=[(-2.2, s.get_y()), (-2.2, 1.0)] if s.get_y() != 1.0 else None, color=c) for s, c in zip(src, (OKAY, ERR, ERR))]
        tab = self.table(["Platform", "Distance to the disturbance"], [["Satellite", "Sensor on a boom"], ["This vehicle", "A few centimetres"]], (-6.0, -1.2), width=12, dy=.66, colors={1: AMBER})
        self.show([m])
        self.lines(t, [("the field of the Earth", src[0], ls[0]), ("Currents in the wires", src[1], ls[1]), ("magnetic material", src[2], ls[2]), ("On a satellite", tab.head, tab.r[0]), ("a few centimetres", tab.r[1])])

    def p_sens_4(self, t):
        r = np.linspace(1, 10, 120)
        p = self.p = Plot((CX0, .5, CY0, 2.6), (0, 10), (0, 120), "Distance, cm", "Field of a straight wire with 9 A, µT", [0, 2, 4, 6, 8, 10], [0, 30, 60, 90, 120])
        g = self.led = self.ledger((1.2, CX1, CY0, 2.3), eq(r"B = \frac{\mu_0 I}{2\pi r}", cap="Long straight wire"), eq(r"B(3\ \mathrm{cm}) = 60\ \mu\mathrm T", color=AMBER, cap="9 A"), bullet("As large as the field of the Earth", ERR, mark=ERR),
                            callout("Route the supply and return wires close together: their fields partly cancel.", OKAY), gap=.42)
        self.show([p])
        self.lines(t, [("A long straight wire", g[0], p.line(r, 2e-7 * 9 / (r / 100) * 1e6, CYAN)), ("sixty microteslas", g[1], p.dots([3], [WIRE], AMBER, .09)), ("as large as", g[2]), ("partly cancel", g[3])])

    def p_sens_5(self, t):
        r = np.linspace(.9, 4, 90)
        p = Plot((CX0, .5, CY0, 2.6), (0, 4), (0, 1.2), "Distance, relative", "Field of a dipole, relative", [0, 1, 2, 3, 4], [0, .5, 1])
        g = self.ledger((1.2, CX1, CY0, 2.3), eq(r"B \propto \frac{1}{r^3}", cap="Magnetic dipole"), eq(r"2r \;\Rightarrow\; B/8", color=AMBER), bullet("Mounting on top of the canopy"), callout("Calibrate on the complete vehicle with the battery fitted.", OKAY), gap=.45)
        self.show([p])
        self.lines(t, [("a magnetic dipole", p.line(r, r ** -3., CYAN)), ("the third power", g[0]), ("a factor of eight", g[1], p.dots([1, 2], [1, 1 / 8], AMBER, .09)), ("on top of the canopy", g[2]), ("on the complete vehicle", g[3])])

    def p_sens_6(self, t):
        d = quad_side((-4.5, 1.5), 1.0, sensor=True)
        o = (-3.76, 1.27)
        fl = ground(CX0, -2.0, -2.5)
        b, h = cone(o, 3.77, 9, CYAN), dimline((-2.4, 1.27), (-2.4, -2.5), "h", RIGHT, INK, 26)
        tab = self.table(["Laser range sensor", ""], [["Principle", "time of flight, infrared"], ["Laser class", "1 (safe for the eyes)"], ["Range of the module", "8 cm to 2 m"], ["Time for h = 1 m", "2h/c = 6.7 ns"], ["Time for 1 cm", "67 ps"]], (-1.2, 2.2), width=7.9, dy=.78, colors={2: AMBER})
        self.show([d, fl])
        self.lines(t, [("infrared laser pulse", b, h, tab.head, tab.r[0]), ("class one", tab.r[1]), ("two metres", tab.r[2]), ("six point seven", tab.r[3]), ("sixty seven", tab.r[4])])

    def p_sens_7(self, t):
        f = node("Flow sensor", 3.0, .95, C3, "angular rate", at=(-5.0, 1.8))
        w = node("Gyroscope", 3.0, .95, CYAN, "rotation", at=(-5.0, .3))
        h = node("Range sensor", 3.0, .95, AMBER, "height", at=(-5.0, -1.2))
        su, mu, v = node("−", .8, .8, size=32, at=(-1.4, 1.8)), node("×", .8, .8, size=32, at=(1.6, 1.8)), node("Velocity", 2.6, .95, OKAY, at=(5.1, 1.8))
        e = self.e = MathTex(r"v = (\dot\varphi_\mathrm{flow}-\omega_\mathrm{gyro})\,h", font_size=50, color=INK).move_to([4.2, .2, 0])
        self.show([])
        self.lines(t, [("a small camera", f), ("subtract the rotation", w, su, link(f, su), link(w, su, via=[(-1.4, .3)])), ("multiply by the height", h, mu, v, link(su, mu), link(h, mu, via=[(1.6, -1.2)]), link(mu, v), e)])

    def p_sens_8(self, t):
        g = MathTex(r"\frac{\delta v}{v} = \frac{\delta h}{h}", font_size=46, color=AMBER).move_to([4.2, -1.1, 0])
        c = callout("Correlated errors: treat the three sensors as one measurement system with common time stamps.", AMBER)(13.5).move_to([0, -2.65, 0])
        self.lines(t, [("the relative error", g), ("aren't independent", c)])

    def p_sens_9(self, t):
        tab = self.table(["Range and flow module", ""], [["Mass", "2 g"], ["Illumination of the scene", "> 60 lux"], ["Lens to ground at take-off", "> 2 cm"]], (-5.5, 2.0), width=11, dy=.95, size=27)
        c = callout("The mounting has to provide the distance to the ground.")(11).move_to([0, -2.4, 0])
        self.show([tab.head])
        self.lines(t, [("two grams", tab.r[0]), ("sixty lux", tab.r[1]), ("two centimetres", tab.r[2]), ("affects the mounting", c)])

    def p_sens_10(self, t):
        self.results(t, ("The magnetometer", "Magnetometer: heading. Layout, calibration on the vehicle", CYAN), ("The range sensor", "Range sensor: height", CYAN), ("optical flow", "Range, gyroscope and optical flow: horizontal velocity", CYAN), title="Additional sensors")

    # -- 7 radio link --------------------------------------------------------------------------------------------
    def p_link_1(self, t):
        c = self.chain([("Kill switch", "remote control"), ("Receiver", "on the board"), ("Disarm command", "your firmware"), ("Four motors", "stop")], 1.6, colors={0: ERR}, h=1.2)
        self.c = c
        r = self.rule = callout("No test without a working kill switch", ERR, 29)(13.5).move_to([0, -2.6, 0])
        self.show([])
        self.lines(t, [("the remote control", c[0]), ("stops all four motors", c[1], c[2], c[3]), ("no test takes place", r)])

    def p_link_2(self, t):
        x = (self.c[1].box.get_x() + self.c[3].box.get_x()) / 2
        n = node("Flight software", 3.6, .9, at=(self.c[2].box.get_x(), -.3), sub="item under test")
        l = link(n, self.c[2].box, dash=True)
        g = label("The safety function must not depend on this logic.", INK, 25).move_to([CX0, -1.45, 0], aligned_edge=LEFT)
        self.lines(t, [("the item under test", n, l), ("must not depend", g), ("the receiver sits", SurroundingRectangle(self.c[1].box, color=AMBER, stroke_width=4, buff=.1)), ("as short as possible", FadeOut(self.rule),
                       callout("Short path from the switch to the motors. Test at the beginning of every session.", OKAY)(13.5).move_to([0, -2.6, 0]))])

    def p_link_3(self, t):
        a, b = self.two(("Binding (ExpressLRS)", "Same major firmware version", "Same regulatory domain"), ("European Union, 2.4 GHz", "Listen before transmission", "Power up to 100 mW", callout("Designation EU LBT on both sides", AMBER)))
        self.b = b
        self.show([a[0]])
        self.lines(t, [("firmware version", a[1]), ("regulatory domain", a[2])])

    def p_link_4(self, t):
        b = self.b
        self.lines(t, [("In the European Union", b[0]), ("listen before", b[1]), ("one hundred milliwatts", b[2]), ("the designation", b[3])])

    def p_link_5(self, t):
        self.results(t, ("a safety component", "The remote control is a safety component", CYAN), ("Keep the path", "Short path from the switch to the motors", CYAN), ("test it before", "Test before every session", CYAN), ("the European version", "European version (EU LBT)", CYAN), title="Radio link")

    # -- 8 procurement --------------------------------------------------------------------------------------------
    def p_buy_1(self, t):
        rows = [["1", "Flight controller", "ICM-42688, with receiver", "older MPU-6000"], ["2", "Propulsion", "KV for one cell, 1.5 mm shaft", "KV for two cells"], ["3", "Sensor module", "4.5 to 5.5 V, regulated output", "supply from the cell"],
                ["4", "Radio", "EU LBT on both sides", "other region"], ["5", "Charger", "LiHV, 4.35 V", "4.2 V only"], ["+", "Magnetometer", "marking of the chip", "other register map"]]
        self.tab = self.table(["", "Item", "Required", "Typical mistake"], rows, (CX0, 1.75), dy=.62, size=24)
        c = VGroup(label("Complete kit: about 375 € plus shipping", INK, 26), label("Prices: buying guide, December 2026", DIM, 22)).arrange(RIGHT, buff=.6).move_to([CX0, 2.4, 0], aligned_edge=LEFT)
        self.show([c])
        t.at("verify each item", self.tab.head)

    def p_buy_2(self, t):
        t.at("The first one", self.tab.r[0])

    def p_buy_3(self, t):
        t.at("the propulsion", self.tab.r[1])

    def p_buy_4(self, t):
        t.at("The third check", self.tab.r[2])

    def p_buy_5(self, t):
        self.lines(t, [("the radio domain", self.tab.r[3]), ("The fifth one", self.tab.r[4])])

    def p_buy_6(self, t):
        t.at("The common magnetometer", self.tab.r[5])

    def p_buy_7(self, t):
        mods = ["3", "4", "5", "6", "7", "9", "10"]
        x0, w, y0 = -1.2, 1.12, 1.6
        hd = VGroup(label("Module", DIM, 23, weight="BOLD").move_to([CX0, y0 + .5, 0], aligned_edge=LEFT), *[label(m, DIM, 23, weight="BOLD").move_to([x0 + w * (i + .5), y0 + .5, 0]) for i, m in enumerate(mods)])
        out = []
        for j, (s, a, c) in enumerate((("Flight controller, USB cable", 0, CYAN), ("Magnetometer", 3, CYAN), ("Propulsion, radio, test stands", 4, CYAN), ("Range and flow module", 5, AMBER))):
            y = y0 - .25 - .72 * j
            out.append(VGroup(label(s, INK, 24).move_to([CX0, y, 0], aligned_edge=LEFT), Rectangle(width=w * (7 - a) - .1, height=.42, stroke_width=0, fill_color=c, fill_opacity=.7).move_to([x0 + w * (a + 7) / 2, y, 0])))
        c = callout("Range and flow module: end of life. Buy it early if you plan to complete the series.", AMBER)(13.5).move_to([0, -2.4, 0])
        self.show([hd])
        self.lines(t, [("only the flight controller", out[0]), ("The magnetometer follows", out[1]), ("the propulsion", out[2]), ("the range and flow module", out[3]), ("end of life", c)])

    def p_buy_8(self, t):
        self.results(t, ("the sensor variant", "Sensor variant and receiver; KV and shaft", CYAN), ("the five volt supply", "5 V supply, radio domain, charge voltage", CYAN), ("For the first three", "Modules 3 to 5: one board and one cable", OKAY), title="Checks before the order")

    # -- 9 test sequence ---------------------------------------------------------------------------------------------
    def p_plan_1(self, t):
        rows = [["1", "Bench, no propellers", "0", "drivers, logging, estimator, timing"], ["2", "Hinge", "1 rotation", "roll loop"], ["3", "Ball joint", "3 rotations", "attitude control, allocation"],
                ["4", "Tethered hover, indoors", "6, limited range", "altitude, landing"], ["5", "Free flight", "6", "autonomous hover"]]
        self.tab = self.table(["Stage", "Configuration", "Degrees of freedom", "Verified"], rows, dy=.78)
        self.show([])
        t.at("five stages", self.tab.head)

    def p_plan_2(self, t):
        self.lines(t, [("Stage one", self.tab.r[0]), ("Stage two", self.tab.r[1]), ("Stage three", self.tab.r[2])])

    def p_plan_3(self, t):
        c = callout("Free flight only after the acceptance criteria of all previous stages", AMBER)(13.5).move_to([0, -2.75, 0])
        self.lines(t, [("Stage four", self.tab.r[3]), ("Stage five", self.tab.r[4]), ("the previous stages", c)])

    def p_plan_4(self, t):
        d = ingenuity((-4.8, -.2), 1.05)
        c = [node(s, 6.6, .9, sub=u, at=(2.6, y), size=25) for s, u, y in (("Force and torque sensor", "no motion", 1.7), ("Gimbal", "rotation", .1), ("Swing arm", "translation", -1.5))]
        self.show([d])
        self.lines(t, [("a force and torque sensor", c[0]), ("on a gimbal", c[1], link(c[0], c[1])), ("on a swing arm", c[2], link(c[1], c[2]))])

    def p_plan_5(self, t):
        a, b = self.two(("Free flight", "Sensor misalignment", "Wrong mixer sign", "Unstable gain", "Swapped propeller", callout("One symptom: crash in less than 1 s", ERR)), ("Hinge stand", "Only one loop is active", "The test can be repeated", "The log is long enough", callout("The cause can be isolated", OKAY)))
        self.show([])
        self.lines(t, [("In free flight", a[0]), ("a sensor misalignment", a[1]), ("a wrong mixer sign", a[2]), ("an unstable gain", a[3]), ("a swapped propeller", a[4]), ("in a crash", a[5]), ("On the hinge", b[0], b[1]),
                       ("can be repeated", b[2]), ("the log is long", b[3], b[4])])

    def p_plan_6(self, t):
        c = self.chain(["Bench", "Hinge", "Ball joint", "Tether", "Free flight"], 1.0, colors={4: AMBER}, gap=.6)
        k = callout("Each stage validates a part of the model that the next stage relies on.")(13.5).move_to([0, -1.2, 0])
        self.show([])
        self.lines(t, [("The sequence is", c[0]), ("hinge", c[1]), ("ball joint", c[2]), ("tether", c[3]), ("free flight", c[4]), ("Each stage has", k)])

    # -- summary ----------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        c, dyn, back = self.loop_()
        k = callout("Pace: IMU at 1 kHz. The total delay limits the bandwidth.")(13.5).move_to([0, -2.0, 0])
        self.show([])
        self.lines(t, [("a chain of sensors", c[0]), ("one microcontroller", c[1]), ("speed controllers", c[2]), ("four motors", c[3], dyn, back), ("The inertial sensor", k)])

    def p_recap_2(self, t):
        tab = self.table(["Limitation", "Addressed in"], [["Single precision arithmetic", "Module 6"], ["Bias drift with temperature", "Modules 4 to 6"], ["Thrust depends on the battery voltage", "Module 7"], ["Magnetometer close to strong currents", "Module 6"]], (-5.8, 2.2), width=11.6, dy=.9, size=27)
        self.show([tab.head])
        self.lines(t, [("single precision arithmetic", tab.r[0]), ("a bias that drifts", tab.r[1]), ("thrust that depends", tab.r[2]), ("a magnetometer close", tab.r[3])])

    def p_recap_3(self, t):
        self.results(t, ("Range, flow and", "Range, flow and gyroscope: horizontal velocity", CYAN), ("a safety component", "Remote control: safety component", CYAN), ("The test sequence", "Additional degrees of freedom only after a passed stage", CYAN), title="Design rules")

    def p_recap_4(self, t):
        tab = self.table(["Item", "Interface", "Supply", "Rate", "Failure"], [["IMU", "?", "?", "?", "?"], ["Range sensor", "?", "?", "?", "?"], ["…", "", "", "", ""]], (-5.8, 1.7), width=11.6, dy=.85, size=26)
        h = label("Preparation: your own interface document", CYAN, 27, weight="BOLD").move_to([-5.8, 2.4, 0], aligned_edge=LEFT)
        self.show([h])
        self.lines(t, [("the bill of materials", tab.head), ("For each item", *tab.r)])

    def p_recap_5(self, t):
        g = self.ledger((-5.8, 5.8, CY0, 1.9), head("Next video: safety concept"), bullet("Hazards of propellers and lithium batteries"), bullet("Inhibits and failsafes before the first powered test"), bullet("Legal framework in Germany"), gap=.5)
        self.show([g[0]])
        self.lines(t, [("the hazards", g[1]), ("the inhibits", g[2]), ("the legal framework", g[3])])
