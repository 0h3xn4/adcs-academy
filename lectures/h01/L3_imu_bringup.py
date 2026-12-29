"""h01.L3 IMU bring-up: the slides (script: L3 .script.md in this folder).

The numbers are computed from the values that the voice says; the histogram and the signals at rest are simulated."""

from adcs_academy.lecture_hardware import *  # noqa: F403

assert round(300 * 5e-6, 4) == .0015 and round(90 * .9) == 81
SPI_T = 15 * 8 / 10e6
LSB = [2000 / 2 ** 15, 15.625 / 2 ** 15]
DELAY = [1e3 / (2 * np.pi * b) for b in (100, 25)]
WRAP16, WRAP32 = 2 ** 16 * 1e-3, 2 ** 32 * 1e-6 / 60
RARE = np.sqrt(1e-5) * 1000
assert round(SPI_T * 1e6) == 12 and round(LSB[0], 3) == .061 and round(LSB[1], 5) == .00048
assert [round(d, 1) for d in DELAY] == [1.6, 6.4] and int(WRAP16) == 65 and int(WRAP32) == 71 and round(RARE, 1) == 3.2
assert round(12 / 168e6 * 1e9) == 71 and round(9.81 * np.sin(np.radians(1)), 2) == .17


def wave(y, segs, x0, h=.5, color=CYAN, unit=.5):
    """A digital signal: `segs` is a list of (level, length)."""
    x, p = x0, []
    for lv, n in segs:
        p += [[x, y + lv * h, 0], [x + n * unit, y + lv * h, 0]]
        x += n * unit
    return VMobject(color=color, stroke_width=3).set_points_as_corners(p)


def board(at=(0, 0), k=1.0, deg=0.0):
    """The flight controller in the side view, with the IMU on the top."""
    g = VGroup(Rectangle(width=2.2, height=.16, stroke_width=2, stroke_color=METAL, fill_color="#1f4f3b", fill_opacity=1),
               Rectangle(width=.42, height=.2, stroke_width=2, stroke_color=AMBER, fill_color=PANEL, fill_opacity=1).move_to([.3, .18, 0]))
    return g.scale(k).rotate(deg * DEGREES).move_to([*at, 0])


class Lecture(HardwareProLecture):

    def mark(self, s, color=CYAN, y=-2.6, size=26):
        return callout(s, color, size)(13.5).move_to([0, y, 0])

    # -- introduction ---------------------------------------------------------------------------------
    def p_open_1(self, t):
        b = pcb((3.9, -.35), 1.15, on=["imu", "mcu"])
        r = self.cover(3, b, "Angular rate and specific force", "Time stamp for each sample", "1 kHz, logged on the computer")
        self.lines(t, [("the angular rate", r[0]), ("time stamped", r[1]), ("one kilohertz", r[2])])

    def p_open_2(self, t):
        a = node("IMU data path", 3.0, 1.1, CYAN, "this lab", at=(-5.0, .6))
        n = [node(s, 3.6, .85, at=(.2, y)) for s, y in (("Noise analysis", 2.0), ("Attitude filter", .6), ("Controllers", -.8))]
        e = [bullet(s, ERR, 24, ERR)(3.9).move_to([2.5, y, 0], aligned_edge=LEFT) for s, y in (("strange noise", 2.0), ("filter divergence", .6), ("loss of stability", -.8))]
        l = [link(a, m, via=[(-2.6, .6), (-2.6, m.get_y())] if m is not n[1] else None) for m in n]
        self.show([a])
        self.lines(t, [("The noise analysis", n[0], l[0]), ("the attitude filter", n[1], l[1]), ("the controllers", n[2], l[2]), ("a strange noise", e[0]), ("a filter divergence", e[1]), ("a loss of stability", e[2]),
                       ("expensive to find", self.mark("Errors in this layer are found late, at a high cost.", ERR))])

    def p_open_3(self, t):
        a, b = self.two(("Assumed", "Microcontroller at data sheet level", "Function of gyroscope and accelerometer"), ("Not covered", "Code and register values"))
        c = self.mark("Covered: architecture, design decisions, evidence for each stage", y=-1.6)
        self.show([a[0]])
        self.lines(t, [("the microcontroller at", a[1]), ("a gyroscope and", a[2]), ("no code", b[0], b[1]), ("the architecture", c)])

    def p_open_4(self, t):
        n = [node("Flight controller", 3.4, 1.1, CYAN, at=(-4.4, 1.5)), node("Computer", 3.0, 1.1, at=(3.8, 1.5))]
        l = Line(n[0].box.get_right(), n[1].box.get_left(), color=INK, stroke_width=4)
        ln = label("USB: supply and data", INK, 24).next_to(l, UP, .15)
        tab = self.table(["Item", "State"], [["Battery", "disconnected"], ["Speed controllers", "no power"], ["Propellers", "removed"]], (CX0 + .65, .1), width=9, dy=.7, size=25)
        self.show([])
        self.lines(t, [("a flight controller", n[0]), ("a U S B cable", l, ln), ("and a computer", n[1]), ("The battery stays", tab.head, tab.r[0]), ("the speed controllers", tab.r[1]), ("the propellers", tab.r[2])])

    def p_open_5(self, t):
        self.sections_(t, "the timing requirements", "the toolchain", "the interface to", "the sensor configuration", "the interrupt and", "the packet format", "the sensor frame", "the timing analysis", "the static check")

    def p_open_6(self, t):
        self.objectives(t, ("derive the timing", "Derive the timing requirements of an inertial sensor"), ("describe the path", "Describe the path from the data ready signal to the log file"), ("design a packet", "Design a packet format that detects lost data"),
                        ("verify the sampling", "Verify sampling and orientation with a static test"))

    # -- 1 timing -------------------------------------------------------------------------------------------
    def p_req_1(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), head("Attitude increment for one sample (one axis)"), eq(r"\Delta\theta_k = \omega_k\,\Delta t_k", size=52), eq(r"\frac{\delta(\Delta\theta)}{\Delta\theta} = \frac{\delta\omega}{\omega} + \frac{\delta(\Delta t)}{\Delta t}", size=46, color=AMBER, cap="Relative error"),
                        callout("An error of the interval has the effect of a scale factor error."), gap=.5)
        self.show([g[0]])
        self.lines(t, [("the rate, multiplied", g[1]), ("its relative error", g[2]), ("a scale factor error", g[3])])

    def p_req_2(self, t):
        x = np.linspace(0, 10, 60)
        p = Plot((CX0, .2, CY0, 2.6), (0, 10), (0, 1), "Time, s", "Error / error after 10 s", [0, 2, 4, 6, 8, 10], [0, .5, 1])
        tab = self.table(["Smartphone, 10 s at rest", "Error"], [["Orientation", "a few degrees"], ["Position", "several metres"]], (.9, 2.3), width=5.85, dy=.85, size=24)
        n = para("Growth with constant sensor errors: orientation ~ t, position ~ t²", 5.8, 23, DIM).move_to([.9, -.8, 0], aligned_edge=UP + LEFT)
        self.show([])
        self.lines(t, [("errors accumulate", p, p.line(x, x / 10, CYAN), p.line(x, x ** 2 / 100, AMBER), p.tag("orientation", 4.6, .56, CYAN, LEFT), p.tag("position", 7.3, .4, AMBER, RIGHT), n), ("ten seconds", tab.head), ("a few degrees", tab.r[0]), ("several metres", tab.r[1])])

    def p_req_3(self, t):
        self.tab = tab = self.table(["Error", "Example", "Effect", "Growth"], [["Jitter", "5 µs at 300 °/s", "0.0015°", "none"], ["Undetected loss", "1 sample in 10", "81° instead of 90°", "with the angle"]], dy=1.0, size=26, colors={0: OKAY, 1: ERR})
        self.g = tab.r[0][3]
        tab.r[0].remove(self.g)
        self.show([tab.head])
        t.at("The first one is jitter", tab.r[0])

    def p_req_4(self, t):
        e = MathTex(r"\sum_{k=1}^{N}\left(t_k - t_{k-1}\right) = t_N - t_0", font_size=46).move_to([-3.4, -1.5, 0])
        n = para("All time stamp errors between the first and the last one cancel.", 5.4, 25).move_to([.9, -1.5, 0], aligned_edge=LEFT)
        self.e = VGroup(e, n)
        self.lines(t, [("Jitter doesn't", self.g), ("The sum of the intervals", e), ("cancel", n)])

    def p_req_5(self, t):
        k = self.mark("Same signature as a scale factor error: the filter cannot distinguish the two.", ERR, y=-1.6)
        self.lines(t, [("The second error", FadeOut(self.e)), ("one sample in ten", self.tab.r[1]), ("a scale factor error", k)])

    def p_req_6(self, t):
        self.results(t, ("its own time stamp", "Requirement 1: own time stamp for every sample, close to the measurement", CYAN), ("every lost sample", "Requirement 2: every lost sample detected and counted", CYAN), ("A small known jitter", "Small known jitter: acceptable. Unknown loss: not acceptable", AMBER), title="Timing requirements")

    # -- 2 toolchain ------------------------------------------------------------------------------------------
    def p_tool_1(self, t):
        c = self.chain(["Compiler", "Linker script", "Start-up code", "Clock", "Pin", "Upload"], 1.6, h=1.0, gap=.5, size=22)
        led = Circle(.3, stroke_color=AMBER, stroke_width=3, fill_color=AMBER, fill_opacity=.9).move_to([-6.2, -.6, 0])
        w = wave(-.85, [(1, 2), (0, 2)] * 3, -5.0, .55, AMBER, .75)
        ax = label("LED: on and off once per second, 1 Hz", AMBER, 24).move_to([-5.0, -1.45, 0], aligned_edge=LEFT)
        self.led = VGroup(led, w, ax)
        self.show([])
        self.lines(t, [("at one hertz", self.led), ("the compiler", c[0]), ("the linker script", c[1]), ("the start up code", c[2]), ("the clock configuration", c[3]), ("the pin assignment", c[4]), ("the upload", c[5])])

    def p_tool_2(self, t):
        tab = self.table(["Source of the interval", "Depends on"], [["Counting loop", "compiler, clock, every interrupt"], ["Hardware timer", "clock"]], dy=.95, size=27, colors={0: ERR, 1: OKAY})
        k = self.mark("60 periods in 60 s: the clock configuration is verified as well.", OKAY, y=-1.6)
        self.show([tab.head])
        self.lines(t, [("a hardware timer generates", tab.r[1]), ("A loop depends", tab.r[0]), ("over one minute", k)])

    def p_tool_3(self, t):
        fl = RoundedRectangle(width=6.6, height=3.0, corner_radius=.1, stroke_color=CYAN, stroke_width=3).move_to([1.2, .9, 0])
        n = label("Microcontroller", CYAN, 24).move_to([-1.9, 2.1, 0], aligned_edge=LEFT)
        a, b = node("System memory", 5.6, .85, OKAY, "boot loader, from the factory", at=(1.2, 1.25)), node("Flash", 5.6, .85, AMBER, "application", at=(1.2, .1))
        u = node("USB", 1.8, .85, at=(-5.4, 1.25))
        bt = node("Boot button", 2.4, .85, at=(-5.4, .1))
        k = self.mark("The application cannot overwrite the boot loader. The board remains recoverable.", OKAY, y=-1.9)
        self.show([])
        self.lines(t, [("over U S B", u, fl, n), ("in its system memory", a, link(u, a)), ("The boot button", bt, link(bt, (-4.0, 1.25), via=[(-4.0, .1)])), ("A defective application", b), ("the board remains", k)])

    def p_tool_4(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.2), head("Before the first upload"), bullet("Save the delivered firmware, or note its version"), bullet("Reference configuration for a later comparison"), callout("Sensor without response: the original firmware shows whether the hardware is defective."), gap=.5)
        self.show([g[0]])
        self.lines(t, [("save the firmware", g[1]), ("your reference configuration", g[2]), ("the original firmware", g[3])])

    def p_tool_5(self, t):
        tab = self.table(["First program", "Possible causes of a failure"], [["with the sensor", "toolchain, clock, pins, wiring, interface mode, configuration, …"], ["LED only", "toolchain, clock, pin"]], dy=1.0, size=26, colors={0: ERR, 1: OKAY})
        k = self.mark("Change one unknown at a time.", AMBER, y=-1.5, size=28)
        self.show([tab.head])
        self.lines(t, [("one unknown", k), ("already used the sensor", tab.r[0]), ("The blinking diode", tab.r[1])])

    # -- 3 SPI -----------------------------------------------------------------------------------------------------
    def p_spi_1(self, t):
        m, s = Rectangle(width=2.6, height=3.6, stroke_color=CYAN, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([-5.3, .5, 0]), Rectangle(width=2.6, height=3.6, stroke_color=AMBER, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([5.3, .5, 0])
        nm, ns = para("Micro-controller", 2.2, 24, CYAN).move_to(m), label("IMU", AMBER, 26).move_to(s)
        rows = [("SCLK   clock", 1.7, 1), ("MOSI   data to the sensor", .9, 1), ("MISO   data from the sensor", .1, -1), ("CS   chip select", -.7, 1)]
        l = [VGroup(Arrow([-4.0 * d, y, 0], [4.0 * d, y, 0], buff=.05, stroke_width=3, color=INK, tip_length=.2), label(s_, INK, 23).move_to([0, y + .24, 0])) for s_, y, d in rows]
        k = self.mark("One bit in each direction per clock period", y=-2.4)
        self.show([])
        self.lines(t, [("a serial peripheral", m, s, nm, ns), ("namely a clock", l[0]), ("one data line in", l[1], l[2]), ("a chip select", l[3]), ("one bit moves", k)])

    def p_spi_2(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), head("Transfer time of one burst"), eq(r"\frac{15\ \text{bytes}\cdot 8}{10\ \mathrm{MHz}} = 12\ \mathrm{\mu s}", size=46, color=AMBER, cap="Address and 14 data bytes"), gap=.5)
        x0, x1, y = -6.3, 6.3, -1.2
        bar = Rectangle(width=x1 - x0, height=.5, stroke_color=DIM, stroke_width=2, fill_color=PANEL, fill_opacity=1).move_to([0, y, 0])
        b2 = Rectangle(width=(x1 - x0) * .012, height=.5, stroke_width=0, fill_color=AMBER, fill_opacity=1).move_to([x0 + (x1 - x0) * .006, y, 0])
        n = VGroup(label("sampling interval 1 ms", DIM, 23).move_to([0, y - .6, 0]), label("12 µs, 1.2 %", AMBER, 23).move_to([x0, y + .55, 0], aligned_edge=LEFT))
        mx = label("Maximum clock of the sensor: 24 MHz", INK, 24).move_to([CX1, 1.2, 0], aligned_edge=RIGHT)
        self.show([g[0]])
        self.lines(t, [("twenty four megahertz", mx), ("twelve microseconds", g[1], bar, n[0]), ("one percent of", b2, n[1])])

    def p_spi_3(self, t):
        g = self.ledger((CX0, -.6, CY0, 2.2), head("Sources of errors"), bullet("Polarity and phase of the clock"), bullet("Clock rate"), bullet("Timing of the chip select"), gap=.45)
        bits = "01000111"
        def row(b, y, hl, col):
            return VGroup(*[VGroup(Rectangle(width=.58, height=.58, stroke_color=col, stroke_width=2.5), label(c, INK, 26)).arrange(ORIGIN).move_to([1.6 + .62 * i, y, 0]) for i, c in enumerate(b)], label(hl, col, 23).move_to([1.3, y + .62, 0], aligned_edge=LEFT))
        a, b = row(bits, 1.3, "sent", OKAY), row(bits[1:] + "0", -.35, "wrong phase (example)", ERR)
        self.show([g[0]])
        self.lines(t, [("the polarity and phase", g[1]), ("the clock rate", g[2]), ("the timing of", g[3]), ("A wrong phase", a), ("shifted by one bit", b), ("plausible at first", self.mark("The error is systematic and looks plausible.", ERR))])

    def p_spi_4(self, t):
        a, b = self.nd = node("Read WHO_AM_I", 3.6, 1.05, CYAN, "constant in the datasheet", at=(-4.9, 1.7)), node("Match?", 2.2, 1.05, at=(-.3, 1.7))
        ok = node("Continue", 2.6, 1.05, OKAY, at=(4.6, 1.7))
        tab = self.table(["Verified in one step"], [["Wiring, clock mode, bit order, device type"]], (CX0, -1.0), width=9.5, dy=.75, size=25)
        self.ok = tab
        self.show([])
        self.lines(t, [("the identification register", a), ("If the value matches", b, link(a, b), ok, link(b, ok, "yes", OKAY)), ("the wiring", tab.head, tab.r[0])])

    def p_spi_5(self, t):
        b = self.nd[1]
        e = node("Error state", 3.4, 1.05, ERR, "code on the LED", at=(-.3, -.15))
        k = self.mark("No default values, no silent repetition: an intermittent identification is a fault.", ERR)
        self.lines(t, [("a defined error state", FadeOut(self.ok), e, link(b, e, "no", ERR, side=RIGHT)), ("doesn't continue with", k)])

    def p_spi_6(self, t):
        tab = self.table(["Test", "Proves"], [["Read the identification", "read direction, clock mode, device"], ["Write a register and read it back", "write direction, register bank"]], dy=1.0, size=27)
        self.show([tab.head])
        self.lines(t, [("only the read direction", tab.r[0]), ("A second test", tab.r[1])])

    def p_spi_7(self, t):
        self.results(t, ("Read a known", "1. Read a known constant", CYAN), ("then write", "2. Write a value and read it back", CYAN), ("Any mismatch", "Mismatch: visible error state, never a silent continuation", ERR), title="Verification of the interface")

    # -- 4 configuration ---------------------------------------------------------------------------------------------
    def p_conf_1(self, t):
        tab = self.table(["Parameter", "Selected from", "Value"], [["Output data rate", "requirement of the lab", "1 kHz"], ["Measurement range", "maximum rate, quantisation", "design decision"], ["Bandwidth on the chip", "aliasing, delay", "design decision"]], dy=.95, size=26)
        self.show([tab.head])
        self.lines(t, [("the output data rate", tab.r[0]), ("the measurement range", tab.r[1]), ("the bandwidth of", tab.r[2])])

    def p_conf_2(self, t):
        rows = [["± 2000 °/s", "0.061 °/s"], ["± 15.6 °/s", "0.00048 °/s"]]
        g = self.g = self.ledger((CX0, -.2, CY0, 2.2), eq(r"q = \frac{\omega_\mathrm{max}}{2^{15}}", size=48, cap="Step of a 16-bit output word"), eq(r"\sigma = N\,\sqrt{B_\mathrm{n}}", size=46, cap="Noise of one sample, bandwidth Bn"), callout("Finer than the noise: no benefit", AMBER), gap=.5)
        tab = self.tab = self.table(["Range", "Step q"], rows, (.8, 2.2), width=5.95, dy=.9, size=27)
        self.show([])
        self.lines(t, [("between about sixteen", tab.head), ("sixteen bits", g[0])])

    def p_conf_3(self, t):
        self.lines(t, [("sixty one", self.tab.r[0]), ("half a millidegree", self.tab.r[1])])

    def p_conf_4(self, t):
        tx = label("N = 0.0028 °/s/√Hz (datasheet)", AMBER, 25).move_to([.8, -1.0, 0], aligned_edge=LEFT)
        self.lines(t, [("two point eight", tx), ("the standard deviation of", self.g[1]), ("a finer step", self.g[2])])

    def p_conf_5(self, t):
        x = np.linspace(0, 1, 200)
        w = 700 * np.sin(2 * np.pi * x)
        p = Plot((CX0, .2, CY0, 2.6), (0, 1), (-800, 800), "Time, s", "Rate, °/s", [0, .25, .5, .75, 1], [-800, -500, 0, 500, 800])
        g = self.ledger((.9, CX1, CY0, 2.2), head("Example: range ± 500 °/s"), bullet("Saturated output: smooth, looks valid", ERR, mark=ERR), head("Sequence of the design"), bullet("Maximum rate of the vehicle"), bullet("Margin"), bullet("Check of the quantisation"), gap=.4)
        self.show([p, p.line(x, w, DIM, dash=True)])
        self.lines(t, [("the output saturates", p.line(x, np.clip(w, -500, 500), ERR), g[0]), ("the more dangerous", g[1]), ("The design therefore", g[2], g[3]), ("adds a margin", g[4]), ("checks the quantisation", g[5])])

    def p_conf_6(self, t):
        f = np.geomspace(1, 500, 100)
        self.p = p = Plot((CX0, .2, CY0, 2.6), (0, 2.7), (-1.3, .18), "Frequency, Hz", "Gain, first-order low pass", [0, 1, 2], [-1, 0], fx=lambda v: f"{10 ** v:g}", fy=lambda v: f"{10. ** v:g}", logx=True, logy=True)
        self.g = self.ledger((.9, CX1, CY0, 2.2), bullet("Low bandwidth: less aliasing of the vibration", OKAY, mark=OKAY), bullet("Low bandwidth: larger delay in the control loop", ERR, mark=ERR), eq(r"\tau = \frac{1}{2\pi B}", size=44, cap="Delay of slow signals"), eq(r"100\ \mathrm{Hz}:\ 1.6\ \mathrm{ms}\qquad 25\ \mathrm{Hz}:\ 6.4\ \mathrm{ms}", size=34, color=AMBER), gap=.42)
        self.f = f
        c = [p.line(f, 1 / np.sqrt(1 + (f / b) ** 2), col) for b, col in ((100, CYAN), (25, AMBER))]
        self.show([p])
        self.lines(t, [("the filter on the chip", c[0], c[1], p.tag("100 Hz", 150, .75, CYAN), p.tag("25 Hz", 25, .45, AMBER, LEFT)), ("prevents aliasing", self.g[0]), ("a larger group delay", self.g[1])])

    def p_conf_7(self, t):
        self.lines(t, [("one divided by two pi", self.g[2]), ("one point six", self.g[3])])

    def p_conf_8(self, t):
        tab = self.table(["Setting", "Value", "Reason", "Datasheet section"], [["Data rate", "…", "…", "…"], ["Range", "…", "…", "…"], ["Bandwidth", "…", "…", "…"]], dy=.85, size=26)
        k = self.mark("Configuration baseline of the unit: required for the interpretation of old log files", y=-1.9)
        self.show([tab.head])
        self.lines(t, [("each setting with", *tab.r), ("the configuration baseline", k)])

    def p_conf_9(self, t):
        self.results(t, ("The range follows", "Range: maximum rate of the vehicle, checked against the noise", CYAN), ("The bandwidth is", "Bandwidth: compromise between aliasing and delay", CYAN), ("Each setting", "Each setting recorded with its reason", CYAN), title="Configuration")

    # -- 5 interrupt ------------------------------------------------------------------------------------------------------
    def p_irq_1(self, t):
        x0 = -4.2
        dr = VGroup(label("Data ready", AMBER, 23).move_to([CX0, 2.0, 0], aligned_edge=LEFT), wave(1.75, [(0, 2), (1, .5), (0, 7.5), (1, .5), (0, 7.5), (1, .5), (0, 3.4)], x0, .5, AMBER))
        po = VGroup(label("Polling", CYAN, 23).move_to([CX0, .75, 0], aligned_edge=LEFT), *[Line([x0 + .5 * u, .5, 0], [x0 + .5 * u, 1.0, 0], color=CYAN, stroke_width=3) for u in (.6, 3.2, 5.1, 8.2, 11.6, 13.4, 16.9, 19.4)])
        ir = VGroup(label("Interrupt", OKAY, 23).move_to([CX0, -.4, 0], aligned_edge=LEFT), *[Rectangle(width=.5, height=.5, stroke_width=0, fill_color=OKAY, fill_opacity=1).move_to([x0 + .5 * u + .3, -.4, 0]) for u in (2, 10, 18)])
        self.tab = self.table(["Method", "Delay of the detection"], [["Polling", "0 to one loop period, varies with the load"], ["Interrupt", "set by the hardware, if no equal or higher priority is active"]], (CX0, -1.15), dy=.58, size=24)
        self.show([])
        self.lines(t, [("every millisecond", dr), ("With polling", po), ("With an interrupt", ir)])

    def p_irq_2(self, t):
        self.lines(t, [("With polling", self.tab.head, self.tab.r[0]), ("With an interrupt", self.tab.r[1])])

    def p_irq_3(self, t):
        g = self.g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"\frac{12\ \text{cycles}}{168\ \mathrm{MHz}} = 71\ \mathrm{ns}", size=46, cap="Interrupt latency of the Cortex-M4, memory without wait states"), callout("Wait states of the flash memory add to this value."), gap=.3)
        self.show([])
        self.lines(t, [("a latency of", g[0]), ("wait states of the flash", g[1])])

    def p_irq_4(self, t):
        g = self.ledger((CX0, CX1, CY0, -.75), head("Sources of a jitter of several µs"), bullet("Second interrupt with the same priority", ERR, mark=ERR), bullet("Section with disabled interrupts", ERR, mark=ERR), bullet("Typical for both: the USB stack", ERR, mark=ERR), gap=.3)
        self.lines(t, [("comes from the software", g[0]), ("A second interrupt", g[1]), ("disabled interrupts", g[2]), ("The U S B stack", g[3])])

    def p_irq_5(self, t):
        a = node("Data ready", 2.8, 1.05, AMBER, "interrupt", at=(-5.3, 1.5))
        h = RoundedRectangle(width=7.0, height=2.9, corner_radius=.1, stroke_color=CYAN, stroke_width=3).move_to([1.6, 1.1, 0])
        hn = label("Handler", CYAN, 24).move_to([-1.7, 2.25, 0], aligned_edge=LEFT)
        b, c = node("Latch the timer", 2.9, 1.0, at=(-.1, .9)), node("Burst read", 2.9, 1.0, AMBER, at=(3.3, .9))
        k = self.mark("Two actions. The order is specified in the lab, the justification is part of your report.", y=-1.7)
        self.show([])
        self.lines(t, [("a hardware timer", a, h, hn, link(a, (-1.9, 1.5))), ("The timer value is", b), ("the sample is read", c), ("prescribes the order", k)])

    def p_irq_6(self, t):
        tab = self.table(["Counter at 1 MHz", "Overflow after"], [["16 bit", "65 ms"], ["32 bit", "71 min"]], (CX0, 2.3), width=6.2, dy=.85, size=26, colors={0: AMBER, 1: OKAY})
        e = VGroup(label("Unsigned difference", DIM, 24).move_to([.6, 2.1, 0], aligned_edge=LEFT), MathTex(r"\Delta t = \left(t_k - t_{k-1}\right)\ \mathrm{mod}\ 2^{n}", font_size=40).move_to([.6, 1.35, 0], aligned_edge=LEFT))
        r = [bullet("Correct across one overflow", OKAY, mark=OKAY)(6).move_to([.6, .4, 0], aligned_edge=LEFT), bullet("Wrong across two overflows", ERR, mark=ERR)(6).move_to([.6, -.3, 0], aligned_edge=LEFT)]
        self.show([tab.head])
        self.lines(t, [("A sixteen bit", tab.r[0]), ("a thirty two bit", tab.r[1]), ("With unsigned arithmetic", e, r[0]), ("Across two overflows", r[1])])

    def p_irq_7(self, t):
        xs, w = -3.6, 3.0
        up = VGroup(*[Rectangle(width=w - .06, height=.5, stroke_width=2, stroke_color=c, fill_color=PANEL, fill_opacity=1).move_to([xs + w * (i + .5), 1.9, 0]) for i, c in enumerate((CYAN, AMBER, CYAN))],
                    *[label(f"sample {n}", INK, 22).move_to([xs + w * (i + .5), 1.9, 0]) for i, n in enumerate(("k", "k+1", "k+2"))], label("Sensor registers", DIM, 23).move_to([CX0, 1.9, 0], aligned_edge=LEFT))
        def reads(y, xx, col, name):
            return VGroup(label(name, col, 23).move_to([CX0, y, 0], aligned_edge=LEFT), *[VGroup(Rectangle(width=.44, height=.44, stroke_color=col, stroke_width=2.5), label(s, INK, 22)).arrange(ORIGIN).move_to([x, y, 0]) for s, x in zip("xyz", xx)])
        b, s = reads(.8, (-2.9, -2.45, -2.0), OKAY, "Burst"), reads(-.3, (-2.4, -1.0, .4), ERR, "One by one")
        k = self.mark("Mixed instants are wrong only during a motion. A static test does not reveal them.", ERR, y=-1.9)
        self.show([])
        self.lines(t, [("A burst read has", up, b), ("one by one", s), ("wrong only during", k)])

    def p_irq_8(self, t):
        self.results(t, ("The data ready", "Data ready interrupt: defines the instant", CYAN), ("The handler latches", "Handler: free running timer, one burst with all axes, return", CYAN), ("Everything else", "All other work outside of the handler", CYAN), title="Interrupt and time stamp")

    # -- 6 packet --------------------------------------------------------------------------------------------------------------
    def fields(self, y=1.7):
        f = [("Sync", 1.9, CYAN), ("Counter", 2.0, AMBER), ("Time stamp", 2.5, CYAN), ("Raw data, 7 × 16 bit", 5.0, CYAN), ("CRC", 2.1, OKAY)]
        x, out = CX0, []
        for s, w, c in f:
            out.append(VGroup(Rectangle(width=w, height=.9, stroke_color=c, stroke_width=3, fill_color=PANEL, fill_opacity=1), label(s, INK, 24)).arrange(ORIGIN).move_to([x + w / 2, y, 0]))
            x += w
        return out

    def p_pack_1(self, t):
        rng = np.random.default_rng(3)
        s = VGroup(*[label(f"{v:02X}", DIM, 24).move_to([CX0 + .3 + .63 * i, 1.9, 0]) for i, v in enumerate(rng.integers(0, 256, 21))])
        g = self.ledger((CX0, CX1, CY0, .8), bullet("Start in the middle of a sample", ERR, mark=ERR), bullet("Corrupted byte", ERR, mark=ERR), bullet("Missing sample", ERR, mark=ERR), callout("The packet format makes each event visible."), gap=.42)
        self.show([])
        self.lines(t, [("a stream of bytes", s), ("start in the middle", g[0]), ("a byte may be", g[1]), ("a whole sample", g[2]), ("each of these events", g[3])])

    def p_pack_2(self, t):
        f = self.f = self.fields()
        self.show([])
        self.lines(t, [("Synchronisation bytes", f[0]), ("A sequence counter", f[1]), ("the time stamp", f[2]), ("the raw values", f[3]), ("a cyclic redundancy", f[4])])

    def p_pack_3(self, t):
        self.tab = tab = self.table(["Field", "Detects"], [["Sync", "start of a packet in the stream"], ["Counter", "missing packet"], ["CRC, 16 bit", "all bursts up to 16 bit, other patterns except 1 in 65 536"]], (CX0, .75), dy=.75, size=25)
        self.lines(t, [("The synchronisation bytes", tab.head, tab.r[0]), ("The sequence counter", tab.r[1]), ("The C R C detects", tab.r[2])])

    def p_pack_4(self, t):
        a, b, c = node("Find the pattern", 3.3, 1.0, at=(-5.0, 1.5)), node("Check length", 3.0, 1.0, at=(-.8, 1.5)), node("Check the CRC", 3.0, 1.0, at=(3.0, 1.5))
        ok, no = node("Accept", 1.6, 1.0, OKAY, at=(5.95, 1.5)), node("Move on by one byte", 3.8, 1.0, ERR, at=(-.8, -.5))
        l = [link(a, b), link(b, c), link(c, ok), link(b, no, color=ERR), link(c, no, via=[(3.0, -.5)], color=ERR), link(no, a, via=[(-5.0, -.5)], color=ERR)]
        k = self.mark("Verification: test with artificially corrupted data", OKAY, y=-2.3)
        self.show([a])
        self.lines(t, [("the pattern, the length", b, c, l[0], l[1], ok, l[2]), ("moves on by one byte", no, *l[3:]), ("artificially corrupted", k)])

    def p_pack_5(self, t):
        a, r, u = node("Handler", 2.6, 1.1, CYAN, "strict timing", at=(-5.4, 1.4)), node("Ring buffer", 4.2, 1.1, AMBER, at=(-.6, 1.4)), node("Main loop, USB", 3.2, 1.1, CYAN, "irregular timing", at=(4.6, 1.4))
        self.show([])
        self.lines(t, [("a ring buffer", r), ("The handler writes", a, link(a, r, "write")), ("the main loop reads", u, link(r, u, "read"))])

    def p_pack_6(self, t):
        g = self.ledger((CX0, -.2, CY0, .3), eq(r"24\ \mathrm B\cdot 1\ \mathrm{kHz} = 24\ \tfrac{\mathrm{kB}}{\mathrm s}", size=38, cap="Data rate"), eq(r"24\ \tfrac{\mathrm{kB}}{\mathrm s}\cdot 0.1\ \mathrm s = 2.4\ \mathrm{kB}", size=38, color=AMBER, cap="Pause of 100 ms"), gap=.4)
        self.k = [bullet("Margin: the longest pause is not known")(6).move_to([.7, -.1, 0], aligned_edge=UP + LEFT), callout("Overflow: count the lost packets, report once per second", ERR, 24)(6).move_to([.7, -1.25, 0], aligned_edge=UP + LEFT)]
        self.lines(t, [("twenty four kilobytes", g[0]), ("two point four kilobytes", g[1]), ("A margin is", self.k[0])])

    def p_pack_7(self, t):
        t.at("counts the lost packets", self.k[1])

    def p_pack_8(self, t):
        c = self.chain([("Check", "sync, length, CRC"), ("Archive", "raw bytes, unchanged"), ("Convert", "rad/s and m/s²")], 1.4, h=1.2, gap=1.2, colors={1: OKAY})
        k = self.mark("Wrong scale factor: repeat the conversion. The measurement remains valid.", OKAY, y=-1.0)
        self.show([])
        self.lines(t, [("checks the packets", c[0]), ("stores the raw", c[1]), ("The conversion into", c[2]), ("the conversion is repeated", k)])

    def p_pack_9(self, t):
        self.results(t, ("The packet contains", "Packet: sync, counter, time stamp, raw data, CRC", CYAN), ("The ring buffer", "Ring buffer: sized for the longest pause of the receiver", CYAN), ("overflows are counted", "Overflows counted and reported", CYAN), ("the raw data are", "Raw data archived without conversion", CYAN), title="Packet format and logging")

    # -- 7 frames -------------------------------------------------------------------------------------------------------------------
    def p_frame_1(self, t):
        c = self.chain([("Sensor frame", "datasheet"), ("Board", "layout"), ("Body frame", "assembly")], 1.6, h=1.2, gap=1.2, colors={0: AMBER, 2: CYAN})
        self.show([])
        self.lines(t, [("in its own frame", c[0]), ("follows from the layout", c[1]), ("in the body frame", c[2])])

    def p_frame_2(self, t):
        e = MathTex(r"\mathbf v_b = A_{bs}\,\mathbf v_s", font_size=50, color=INK).move_to([-4.0, -.9, 0])
        o = np.array([1.6, -.6, 0])
        ax = VGroup(*[VGroup(Arrow(o, o + np.array(d), buff=0, color=CYAN, stroke_width=4, tip_length=.2), label(s, CYAN, 23).move_to(o + np.array(d) * 1.0 + np.array(p))) for d, s, p in (((1.7, .5, 0), "x  forward", (.95, .1, 0)), ((1.3, -.8, 0), "y  right", (.8, -.1, 0)), ((0, -1.6, 0), "z  down", (-.75, 0, 0)))])
        k = label("sensor frame (s) to body frame (b)", DIM, 23).move_to([-4.0, -1.75, 0])
        self.lines(t, [("x forward", ax[0]), ("y to the right", ax[1]), ("z down", ax[2]), ("a direction cosine", e, k)])

    def p_frame_3(self, t):
        A, B = [[0, 1, 0], [-1, 0, 0], [0, 0, 1]], [[0, 1, 0], [1, 0, 0], [0, 0, 1]]
        m = [MathTex(r"\begin{bmatrix}" + r"\\".join("&".join(str(v) for v in r) for r in M) + r"\end{bmatrix}", font_size=46) for M in (A, B)]
        assert round(np.linalg.det(A)) == 1 and round(np.linalg.det(B)) == -1
        m[0].move_to([-4.2, 1.0, 0]), m[1].move_to([2.8, 1.0, 0])
        d = [MathTex(r"\det = +1", font_size=42, color=OKAY).next_to(m[0], DOWN, .4), MathTex(r"\det = -1", font_size=42, color=ERR).next_to(m[1], DOWN, .4)]
        n = [label("rotation (example)", OKAY, 24).next_to(d[0], DOWN, .25), label("mirror image", ERR, 24).next_to(d[1], DOWN, .25)]
        self.show([])
        self.lines(t, [("each row and", m[0]), ("must be plus one", d[0], n[0]), ("A determinant of minus", m[1], d[1], n[1]), ("needs no hardware", self.mark("Analytical check, no hardware needed", OKAY))])

    def p_frame_4(self, t):
        k = label("24 orientations with det = +1. The reference is gravity.", INK, 26).move_to([CX0, 2.3, 0], aligned_edge=LEFT)
        self.b = [board((x, .6), 1.2, d) for x, d in ((-4.7, -90), (0, -90), (4.7, 180))]
        n = [label(s, INK, 24).move_to([x, -1.2, 0]) for s, x in (("Nose down", -4.7), ("Right side down", 0), ("Upside down", 4.7))]
        self.show([])
        self.lines(t, [("twenty four orientations", k), ("nose down", self.b[0], n[0]), ("right side down", self.b[1], n[1]), ("upside down", self.b[2], n[2])])

    def p_frame_5(self, t):
        a = [VGroup(Arrow([x + 1.0, -.2, 0], [x + 1.0, 1.5, 0], buff=0, color=AMBER, stroke_width=5, tip_length=.22), MathTex(r"\mathbf f", font_size=38, color=AMBER).move_to([x + 1.35, 1.2, 0])) for x in (-4.7, 0, 4.7)]
        k = self.k = self.mark("At rest: specific force 9.8 m/s², upwards. It is the force of the support divided by the mass.", AMBER, y=-2.3)
        t.at("the force of the support", *a, k)

    def p_frame_6(self, t):
        tab = self.table(["Orientation", "Predicted axis and sign", "Measured", "Result"], [["Nose down", "?", "", ""], ["Right side down", "?", "", ""], ["Upside down", "?", "", ""]], dy=.9, size=27)
        k = self.mark("Prediction before the measurement. Only a test that can fail has a value.", AMBER, y=-1.9)
        self.show([tab.head])
        self.lines(t, [("written down for each", *tab.r), ("only a test that", k)])

    def p_frame_7(self, t):
        self.results(t, ("A matrix connects", "One matrix from the sensor frame to the body frame", CYAN), ("The determinant excludes", "Determinant +1: no mirror image", CYAN), ("three static orientations", "Three static orientations with a prediction: right orientation", OKAY), title="Sensor frame and body frame")

    # -- 8 timing analysis ------------------------------------------------------------------------------------------------------------
    def p_tim_1(self, t):
        tab = self.tab = self.table(["Acceptance test: 10 min at rest, 600 000 samples", "Limit"], [["Lost samples, buffer overflows", "0"], ["Standard deviation of the interval", "≤ 5 µs"], ["Largest deviation from the mean interval", "≤ 20 %"]], dy=.95, size=27)
        self.show([])
        t.at("a log of ten minutes", tab.head)

    def p_tim_2(self, t):
        t.at("The sequence counter", self.tab.r[0])

    def p_tim_3(self, t):
        self.lines(t, [("The standard deviation", self.tab.r[1]), ("no interval may", self.tab.r[2])])

    def p_tim_4(self, t):
        rng = np.random.default_rng(5)
        n, N = 200, 600000
        d = rng.normal(0, 1.5, N)
        ed = np.linspace(-8, 8, 33)
        h = np.histogram(d, ed)[0]
        p = self.p = Plot((CX0, .6, CY0, 2.6), (.95, 2.05), (-.15, 6), "Interval, ms", "Number of samples", [1, 1.25, 1.5, 1.75, 2], [0, 2, 4, 6], fy={0: "1", 2: "100", 4: "10k", 6: "1M"}.get, logy=True)
        def bar(x, v, c):
            a, b = p.at(x, .7), p.at(x, v)
            return Line(a, b, color=c, stroke_width=7)
        main = VGroup(bar(1, N, CYAN), bar(1.006, 2e3, CYAN), bar(.994, 2e3, CYAN))
        self.rare = bar(2, N * 1e-5, ERR)
        self.bar = bar
        g = self.g = self.ledger((1.2, CX1, CY0, 2.2), eq(r"\sigma = \sqrt{10^{-5}}\cdot 1\ \mathrm{ms} = 3\ \mathrm{\mu s}", size=36, color=ERR, cap="1 interval in 100 000, late by 1 ms"), callout("The standard deviation passes, the histogram shows the event.", AMBER), callout("Real time: the worst case counts.", CYAN), gap=.45)
        self.show([p, main, self.simulated((.4, 2.55))])
        self.lines(t, [("late by one millisecond", self.rare), ("only three microseconds", g[0]), ("a separate group", g[1]), ("the worst case counts", g[2])])

    def p_tim_5(self, t):
        tab = self.table(["Shape of the histogram", "Cause"], [["Second peak at a fixed distance", "competing interrupt, constant run time"], ["Long tail", "section with disabled interrupts"], ["Twice the nominal interval", "missed sample"]], dy=.95, size=27)
        self.show([tab.head])
        self.lines(t, [("A second peak", tab.r[0]), ("A long tail", tab.r[1]), ("twice the nominal", tab.r[2])])

    def p_tim_6(self, t):
        n = [node("IMU oscillator", 3.4, 1.15, AMBER, "about ± 1 %", at=(-4.8, 1.5)), node("Microcontroller", 3.4, 1.15, CYAN, "own oscillator", at=(0, 1.5)), node("Computer", 3.4, 1.15, sub="third clock", at=(4.8, 1.5))]
        self.n = n
        e = MathTex(r"1\,\%\cdot 600\ \mathrm s = 6\ \mathrm s", font_size=44, color=AMBER).move_to([0, -.3, 0])
        self.show([])
        self.lines(t, [("its own oscillator", n[0]), ("the microcontroller uses", n[1]), ("six seconds", e)])

    def p_tim_7(self, t):
        self.lines(t, [("which of the two", self.mark("Question of the lab: which clock is the reference, and why?", AMBER, y=-1.8)), ("a third, independent", self.n[2])])

    def p_tim_8(self, t):
        self.results(t, ("a log of ten minutes", "Log of 10 minutes, no lost sample", CYAN), ("a standard deviation of", "Standard deviation of the interval ≤ 5 µs", CYAN), ("no interval outside", "No interval outside of ± 20 %", CYAN), ("The evidence is", "Evidence: the histogram, not only the statistics", AMBER), title="Acceptance of the timing")

    # -- 9 static check -----------------------------------------------------------------------------------------------------------------
    def p_stat_1(self, t):
        rng = np.random.default_rng(8)
        x = np.linspace(0, 10, 260)
        self.p = p = Plot((CX0, .4, CY0, 2.6), (0, 10), (-.1, .5), "Time, s", "Angular rate, °/s", [0, 2, 4, 6, 8, 10], [0, .1, .2, .3, .4])
        self.w = p.line(x, .25 + rng.normal(0, .04, x.size), CYAN, sw=2.5)
        z = p.line([0, 10], [0, 0], OKAY, dash=True)
        self.show([p, self.simulated((.2, 2.55))])
        self.lines(t, [("the true angular rate", z, p.tag("true value", 8.2, -.05, OKAY, ORIGIN)), ("Everything else", self.w)])

    def p_stat_2(self, t):
        g = self.g = self.ledger((1.0, CX1, CY0, 2.2), bullet("Bias: mean value", AMBER, mark=AMBER), bullet("Noise: random variation", CYAN), bullet("Report per axis"), eq(r"0.5\ \tfrac{^\circ}{\mathrm s}\cdot 60\ \mathrm s = 30^\circ", size=38, color=ERR, cap="Initial offset, integrated for one minute"), eq(r"\text{Earth: } 0.25^\circ\ \text{per minute}", size=34), gap=.4)
        self.lines(t, [("One is the bias", g[0], self.p.line([0, 10], [.25, .25], AMBER, sw=5)), ("The other one is", g[1]), ("report them per axis", g[2])])

    def p_stat_3(self, t):
        self.lines(t, [("thirty degrees", self.g[3]), ("a quarter of a degree", self.g[4])])

    def p_stat_4(self, t):
        g = self.ledger((CX0, -.2, CY0, 2.2), eq(r"\left|\frac{\|\bar{\mathbf f}\|}{9.81\ \mathrm{m/s^2}} - 1\right| \le 2\,\%", size=42, color=AMBER, cap="Acceptance criterion"), bullet("Verifies the scale factor"), gap=.5)
        tab = self.table(["Gravity", "m/s²"], [["Equator", "9.78"], ["Poles", "9.83"], ["Tolerance ± 2 %", "9.61 to 10.01"]], (.8, 2.3), width=5.95, dy=.8, size=25, colors={2: AMBER})
        self.show([])
        self.lines(t, [("The norm must agree", g[0], g[1]), ("nine point seven eight", tab.head, tab.r[0]), ("at the poles", tab.r[1]), ("well inside", tab.r[2])])

    def p_stat_5(self, t):
        a = [board((-4.2, .97), 1.5), board((2.8, .9), 1.5, 8)]
        l = [ground(-6.4, -2.0, .68), Line([.8, .45, 0], [5.0, 1.04, 0], color=DIM, stroke_width=4)]
        a[1].move_to([2.8, .98, 0])
        n = [label("sensor bias", AMBER, 25).move_to([-4.2, 2.1, 0]), label("inclined table (exaggerated)", AMBER, 25).move_to([2.8, 2.3, 0])]
        e = MathTex(r"g\sin 1^\circ = 0.17\ \tfrac{\mathrm m}{\mathrm s^2}", font_size=42, color=AMBER).move_to([2.8, -.8, 0])
        k = self.mark("One static orientation cannot separate bias and inclination.", ERR)
        self.show([])
        self.lines(t, [("a bias of the sensor", a[0], l[0], n[0]), ("an inclination of the table", a[1], l[1], n[1]), ("zero point one seven", e), ("can't separate", k)])

    def p_stat_6(self, t):
        x = np.linspace(0, 60, 120)
        rng = np.random.default_rng(11)
        b = .02 * np.cumsum(rng.normal(0, 1, x.size)) / np.sqrt(12)
        b -= b[0]
        p = Plot((CX0, .4, CY0, 2.6), (0, 60), (-.12, .12), "Time, min", "Remaining bias, °/s", [0, 15, 30, 45, 60], [-.1, 0, .1])
        g = self.ledger((1.0, CX1, CY0, 2.2), bullet("Constant subtracted at the start"), bullet("Bias changes at rest", ERR, mark=ERR), bullet("Causes: temperature, internal noise processes"), callout("Speed of the change: next lab"), gap=.5)
        self.show([p, self.simulated((.2, 2.55))])
        self.lines(t, [("subtracted as a constant", g[0]), ("had changed between", g[1], p.line(x, np.clip(b, -.118, .118), AMBER)), ("Temperature and the", g[2]), ("the next lab", g[3])])

    def p_stat_7(self, t):
        self.results(t, ("the gyroscope shows", "Gyroscope at rest: bias and noise", CYAN), ("the accelerometer shows", "Accelerometer at rest: reaction to gravity", CYAN), ("The norm verifies", "Norm of the mean: scale factor", CYAN), ("A constant correction", "Constant correction: removes the initial bias, not its variation", AMBER), title="Static check")

    # -- summary -----------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        s = [["Toolchain", "clock, upload", "LED at 1 Hz"], ["Interface", "SPI, configuration", "identification register"], ["Handler", "time stamp, burst read", "histogram of the intervals"], ["Packet, buffer, transfer", "counter, CRC", "counters at zero"], ["Sensor and body frame", "matrix", "three static orientations"]]
        c = self.chain(["Sensor", "Handler", "Packet", "Ring buffer", "Computer"], 2.1, h=.85, gap=.6)
        self.tab = tab = self.table(["Stage", "Content", "Evidence"], s, (CX0, 1.42), dy=.6, size=24)
        self.show([])
        self.lines(t, [("The sensor signals", c[0]), ("The handler latches", c[1]), ("The packet receives", c[2]), ("The ring buffer", c[3]), ("the computer checks", c[4])])

    def p_recap_2(self, t):
        r = self.tab.r
        self.lines(t, [("Each stage has", self.tab.head), ("The toolchain is", r[0]), ("the interface by", r[1]), ("the transfer by", r[3]), ("the frame by", r[4]), ("the timing by", r[2])])

    def p_recap_3(self, t):
        t.at("An angular rate", self.mark("An angular rate without a reliable time is no attitude information.", AMBER, y=-2.9, size=25))

    def p_recap_4(self, t):
        g = self.g = self.ledger((-5.8, 5.8, CY0, 2.2), head("Lab in Module 3"), bullet("Read the acceptance criteria first, plan backwards"), bullet("Effort: 6 to 10 hours"), bullet("Log of the datasheet sections"), callout("Next video: 3 hours at rest, Allan deviation, noise parameters of the gyroscope"), gap=.5)
        self.show([g[0]])
        self.lines(t, [("the acceptance criteria", g[1]), ("six to ten hours", g[2]), ("Keep a log", g[3])])

    def p_recap_5(self, t):
        t.at("The next video", self.g[4])
