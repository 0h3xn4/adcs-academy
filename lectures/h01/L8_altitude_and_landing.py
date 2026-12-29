"""h01.L8 Altitude control and landing: the slides (script: L8_altitude_and_landing.script.md).

All flights are simulations of the vertical channel, computed here, and carry "simulated". The guidance law, the gains and the filter equations
aren't shown: they are the learner's work. Sources: L8_altitude_and_landing.sources.md."""

from adcs_academy.lecture_hardware import *  # noqa: F403

G0 = 9.81


def descent(tf, gain=1., stop=.5, step=.02):
    """The law alone, from 1.2 m to 5 cm and -0.1 m/s, evaluated at 50 Hz: (time, altitude, speed, thrust / weight)."""
    h, v, t, out, cmd = 1.2, 0., 0., [], G0
    while h > 0 and tf - t > 1e-6:
        go = tf - t
        if go > stop:
            c0, _ = np.linalg.solve([[go ** 2 / 2, go ** 3 / 6], [go, go ** 2 / 2]], [.05 - h - v * go, -.1 - v])
            cmd = c0 + G0
        out.append((t, h, v, cmd / G0))
        acc = gain * cmd - G0
        h, v, t = h + v * step + acc * step ** 2 / 2, v + acc * step, t + step
    out.append((t, max(h, 0), v, cmd / G0))
    return np.array(out).T


def reference(t, tf=6., h0=1.2):
    """Altitude, speed and acceleration of the planned descent, then -0.1 m/s."""
    c0, c1 = REF
    if t < tf:
        return h0 + c0 * t * t / 2 + c1 * t ** 3 / 6, c0 * t + c1 * t * t / 2, c0 + c1 * t
    return .05 - .1 * (t - tf), -.1, 0.


REF = np.linalg.solve([[18., 36.], [6., 18.]], [.05 - 1.2, -.1])


def flight(gain=1., rng=None, sr=.03, sa=.05, lag=.05, dt=.005, kp=9., kd=5., ki=6.):
    """Law and altitude controller on the states of a two-state filter: (time, altitude, speed, planned altitude)."""
    h, v, f, z, t, k = 1.2, 0., G0, 0., 0., 0
    x0, x1, p00, p01, p11 = 1.2, 0., 1e-4, 0., 1e-2
    n = rng.standard_normal((2000, 2)) if rng is not None else np.zeros((2000, 2))
    q, out = .3 ** 2, []
    while h > 0:
        r, rv, ra = reference(t)
        z += (r - x0) * dt
        f += dt / lag * (gain * max(0., G0 + ra + kp * (r - x0) + kd * (rv - x1) + ki * z) - f)
        a = f - G0
        h, v, t, m = h + v * dt + a * dt * dt / 2, v + a * dt, t + dt, a + sa * n[k, 0]
        x0, x1 = x0 + x1 * dt + m * dt * dt / 2, x1 + m * dt
        p00, p01, p11 = p00 + 2 * dt * p01 + dt * dt * p11 + q * dt ** 4 / 4, p01 + dt * p11 + q * dt ** 3 / 2, p11 + q * dt * dt + 1e-7
        k += 1
        if k % 7 == 0 and h > .08:                                               # range at about 30 Hz, no reading below 8 cm
            s = p00 + sr ** 2
            k0, k1, e = p00 / s, p01 / s, h + sr * n[k, 1] - x0
            x0, x1 = x0 + k0 * e, x1 + k1 * e
            p00, p01, p11 = p00 - k0 * p00, p01 - k0 * p01, p11 - k1 * p01
        out.append((t, h, v, r))
    return np.array(out).T


def hand(T=8., hz=30., s=.03, bias=.02, seed=4):
    """A hand moves the vehicle up and down: (time, true speed, speed from differences, speed from a two-state filter)."""
    rng, dt = np.random.default_rng(seed), 1 / hz
    t, w = np.arange(0, T, dt), 2 * PI / 4
    h, v, a = .6 + .3 * np.sin(w * t), .3 * w * np.cos(w * t), -.3 * w * w * np.sin(w * t)
    y, m = h + s * rng.standard_normal(len(t)), a + bias + .05 * rng.standard_normal(len(t))
    F, B = np.array([[1, dt], [0, 1]]), np.array([dt * dt / 2, dt])
    x, P, out = np.array([y[0], v[0]]), np.diag([s * s, .04]), []
    for k in range(len(t)):
        if k:
            x, P = F @ x + B * m[k - 1], F @ P @ F.T + np.outer(B, B) * .3 ** 2
        g = P[:, 0] / (P[0, 0] + s * s)
        x, P = x + g * (y[k] - x[0]), P - np.outer(g, P[0])
        out.append(x[1])
    return t, v, np.concatenate([[v[0]], np.diff(y) / dt]), np.array(out)


def takeoff(wait, T=6., dt=.002, lag=.05, kp=9., kd=5., ki=4., start=1.5, rate=.4):
    """Take-off to 0.8 m. The motors run from start on; with wait, the reference and the integrator wait for them."""
    h = v = z = f = 0.
    out = []
    for i in range(int(T / dt)):
        t = i * dt
        e = min(.8, rate * (max(0, t - start) if wait else t)) - h
        z += e * dt if h > .005 or not wait else 0.
        f += dt / lag * ((min(max(G0 + kp * e - kd * v + ki * z, 0.), 1.6 * G0) if t > start else 0.) - f)
        a = f - G0
        if h <= 0 and a < 0:
            a = v = 0.
        v += a * dt
        h = max(0., h + v * dt)
        out.append((t, h))
    return np.array(out).T


SLOW6, FAST2, WEAK, HELD = descent(6.), descent(2.), descent(6., .95), flight(.95)
_g = np.random.default_rng(8)
SPEED = np.array([-flight(_g.uniform(.95, 1.05), _g)[2][-1] for _ in range(100)]) * 100         # cm/s, one hundred landings
HAND, UP0, UP1 = hand(), takeoff(False), takeoff(True)
# the numbers that the voice says
assert round(3 * 30.48) in (91, 90) and 6.6 < 2 / 299792458 * 1e9 < 6.75 and round(.02 / 299792458 * 1e12) == 67
assert round(100 * (1 / np.cos(np.radians(10)) - 1), 1) == 1.5 and round(100 * (1 / np.cos(np.radians(20)) - 1)) == 6
assert round(np.sqrt(2) * .03 * 30, 1) == 1.3 and round(.5 * .01 * G0 * 100) == 5 and round(np.sqrt(2 * 1.2 / (.05 * G0)), 1) == 2.2
assert round(np.sqrt(2 * G0 * .8)) == 4 and round(1000 * .3 ** 2 / 2 / G0) == 5
assert 98 < 100 * SLOW6[3].min() < 98.6 and 100.9 < 100 * SLOW6[3].max() < 101.2 and round(-100 * SLOW6[2].min()) == 27
assert round(100 * FAST2[3][0]) == 83 and 2.8 < FAST2[2].min() / SLOW6[2].min() < 3.2 and WEAK[0][-1] < 3 and WEAK[2][-1] < -.5
assert np.abs(HELD[1] - HELD[3]).max() < .05 and round(-100 * HELD[2][-1]) == 10
assert 7.5 < np.percentile(SPEED, 5) < 8.5 and 12 < np.percentile(SPEED, 95) < 14.5 and 13 < SPEED.max() < 17 and ((SPEED > 8) & (SPEED < 14)).sum() >= 95
assert round(100 * UP0[1].max()) == 80 + 33 and round(100 * UP1[1].max()) == 80 + 13


class Lecture(HardwareProLecture):

    def mark(self, s, color=CYAN, y=-2.6, size=26):
        return callout(s, color, size)(13.5).move_to([0, y, 0])

    def right(self, *items, gap=.5, x=1.6):
        return self.ledger((x, CX1, CY0, 2.2), *items, gap=gap)

    def axes(self, xr, yr, xname, yname, xt, yt, box=(CX0, 1.0, CY0, 2.6)):
        return Plot(box, xr, yr, xname, yname, xt, yt, fx=lambda v: f"{v:g}", fy=lambda v: f"{v:g}")

    def altitude(self, T=7):
        return self.axes((0, T), (0, 1.3), "Time, s", "Altitude, m", range(T + 1), [0, .25, .5, .75, 1, 1.25])

    # -- introduction ------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        d = VGroup(ground(1.0, CX1, -2.5), quad_side((3.9, 1.2), 1.0, sensor=True), dimline((3.2, -2.45), (3.2, .85), "h", LEFT))
        r = self.cover(8, d, "Altitude loop with a range sensor", "Guided descent", "Landing")
        self.lines(t, [("the altitude control of", r[0]), ("a guided descent", r[1]), ("ends with a landing", r[2])])

    def p_open_2(self, t):
        c = self.chain([("Approach", "polynomial law"), ("Vertical descent", "0.9 m/s, constant"), "Touchdown"], 1.4, h=1.2, gap=1.3, colors={1: AMBER})
        self.show([])
        self.lines(t, [("a polynomial law", c[0]), ("Ten seconds before", c[1], self.mark("Hand-over 10 s before the end of the approach phase", AMBER, y=-.5)), ("used the simpler control", c[2], self.mark("Constant rate: insensitive to a small remaining time", CYAN, y=-1.6))])

    def p_open_3(self, t):
        p = self.altitude(6)
        g = self.right(bullet("Requirement: touchdown below 0.3 m/s", OKAY, mark=OKAY), bullet("Plan, 6 s", CYAN, mark=CYAN), bullet("Law alone, thrust −5 %: floor after 2.6 s, 0.54 m/s", ERR, mark=ERR), callout("Design of this video: 0.1 m/s", OKAY))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("a touchdown speed below", g[0], p.line(SLOW6[0], SLOW6[1], CYAN), g[1]), ("our simulation reaches", p.line(WEAK[0], WEAK[1], ERR), g[2]), ("the elements that reduce", g[3])])

    def p_open_4(self, t):
        a, b = self.two(("Assumed", "Attitude controller tested on stand and tether", "Guidance law tested in the module"), ("Scope", "Vertical channel only", "Lateral drift limited by the tether", "Guidance law not derived here"))
        self.show([a[0]])
        self.lines(t, [("the attitude controller has", a[1]), ("the guidance law has", a[2]), ("Only the vertical channel", b[0], b[1]), ("the tether limits", b[2]), ("isn't derived here", b[3])])

    def p_open_5(self, t):
        self.sections_(t, "the range sensor", "the correction for", "the estimation of", "the simulation campaign", "the altitude hold", "the guided descent", "the touchdown")

    def p_open_6(self, t):
        self.objectives(t, ("state the limits", "State the limits of an optical range sensor"), ("compute the influence", "Compute the influence of the tilt"), ("justify the fusion", "Justify the fusion of range and acceleration"), ("plan a simulation", "Plan a simulation campaign with a pass criterion"), ("design the hand", "Design the hand-over from guidance to touchdown"))

    # -- 1 range sensor ------------------------------------------------------------------------------------------------
    def p_rng_1(self, t):
        g = self.right(bullet("Mass 2 g, lower side of the vehicle"), bullet("Camera: optical flow, next video", DIM), bullet("Range sensor: this lab", CYAN, mark=CYAN))
        self.show([ground(CX0, .6, -2.6), quad_side((-3.4, .6), 1.4, sensor=True)])
        self.lines(t, [("mounted on the lower", g[0]), ("a camera for", g[1]), ("a range sensor", g[2], cone((-2.36, .3), 2.9, 12.5, CYAN))])

    def p_rng_2(self, t):
        s = node("Range sensor", 3.4, .9, CYAN, at=(-3.7, 2.0))
        g = self.g = self.right(bullet("Infrared pulse"), bullet("Reflection at the floor"), eq(r"d = \frac{c\,t}{2}", size=50, color=CYAN))
        self.show([ground(CX0, -.6, -2.2), s])
        self.lines(t, [("an infrared pulse", arrow2([-4.3, 1.5, 0], [-4.0, -2.1, 0], AMBER, 5), g[0]), ("a detector receives", arrow2([-3.6, -2.1, 0], [-3.1, 1.5, 0], ERR, 5), g[1]), ("the speed of light", g[2])])

    def p_rng_3(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"t = \frac{2\,d}{c} = \frac{2\ \mathrm m}{3\cdot10^{8}\ \mathrm{m/s}} = 6.7\ \mathrm{ns}", size=46, cap="Range 1 m"), eq(r"\Delta t = \frac{2\,\Delta d}{c} = 67\ \mathrm{ps}", size=46, color=AMBER, cap="Resolution 1 cm"), callout("Averaging of a large number of pulses in each measurement"), gap=.5)
        self.show([])
        self.lines(t, [("the light needs six", g[0]), ("sixty seven picoseconds", g[1]), ("the sensor averages", g[2])])

    def p_rng_4(self, t):
        p = self.p = self.axes((0, 3), (0, 1.5), "", "Specified range indoors, m", [], [0, .4, .8, 1.2])
        a, b = p.at([.5, 1.5], [0, 1.2]), p.at([1.9, 2.9], [0, .7])
        w = Rectangle(width=1.9, height=a[1][1] - a[0][1], stroke_color=INK, stroke_width=3, fill_color=INK, fill_opacity=.35).move_to([(a[0][0] + a[1][0]) / 2, a[0][1], 0], aligned_edge=DOWN)
        k = Rectangle(width=1.9, height=b[1][1] - b[0][1], stroke_color=DIM, stroke_width=3, fill_color=DIM, fill_opacity=.35).move_to([(b[0][0] + b[1][0]) / 2, b[0][1], 0], aligned_edge=DOWN)
        n = VGroup(label("white, 1.2 m", INK, 24).next_to(w, UP, buff=.12), label("0.7 m", INK, 24).next_to(k.get_top(), DOWN, buff=.15), label("dark grey", INK, 24).next_to(k.get_top(), DOWN, buff=.55))
        self.g = g = self.right(bullet("Range limited by the received light"), bullet("Start of the descent: 1.2 m", AMBER, mark=AMBER), bullet("Hover: 0.8 m", CYAN, mark=CYAN), callout("Dark floor: measurement lost during the climb", ERR), gap=.5)
        self.show([p, g[0]])
        self.lines(t, [("On a white target", w, n[0]), ("On a dark grey", k, n[1:])])

    def p_rng_5(self, t):
        p = self.p
        self.lines(t, [("The vehicle hovers at", p.line([0, 3], [.8, .8], CYAN, dash=True), self.g[2]), ("the descent begins at", p.line([0, 3], [1.2, 1.2], AMBER, dash=True), self.g[1]), ("Over a dark floor", self.g[3])])

    def p_rng_6(self, t):
        g = self.ledger((-6.0, 6.0, CY0, 2.2), head("Floor as part of the system"), callout("Bright surface with a visible pattern", CYAN), callout("Range verified by hand at the maximum altitude, before the first flight", OKAY))
        self.show([g[0]])
        self.lines(t, [("A bright surface", g[1]), ("the range is verified", g[2])])

    def p_rng_7(self, t):
        g = self.right(bullet("Minimum range 8 cm", ERR, mark=ERR), bullet("No valid reading below it"), callout("Last part of every landing without a range measurement", AMBER))
        z = Polygon([CX0, -2.6, 0], [.6, -2.6, 0], [.6, -1.5, 0], [CX0, -1.5, 0], stroke_width=0, fill_color=ERR, fill_opacity=.25)
        self.show([ground(CX0, .6, -2.6), quad_side((-3.4, -.6), 1.4, sensor=True)])
        self.lines(t, [("a minimum of eight", z, dimline((-6.0, -2.55), (-6.0, -1.5), "8 cm", RIGHT, ERR), g[0]), ("no valid reading", g[1]), ("The last part of", g[2])])

    def p_rng_8(self, t):
        r = np.random.default_rng(3)
        x = np.arange(0, 60, .1)
        y = 80 + 2.4 * r.standard_normal(600)
        p = self.axes((0, 60), (65, 95), "Time, s", "Range, cm", [0, 15, 30, 45, 60], [70, 80, 90])
        g = self.right(bullet("Fixed height, no propellers, 60 s"), bullet("Standard deviation σ", AMBER, mark=AMBER), head("Use of σ"), bullet("Filter"), bullet("Simulation"), bullet("Comparison with the flight"), gap=.4)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("a record of sixty", p.line(x, y, CYAN, sw=2), g[0]), ("The standard deviation", p.line([0, 60], [82.4, 82.4], AMBER, dash=True), p.line([0, 60], [77.6, 77.6], AMBER, dash=True), g[1]), ("in the filter", g[2], g[3]), ("in the simulation", g[4]), ("in the comparison", g[5])])

    def p_rng_9(self, t):
        self.results(t, ("The maximum range", "Maximum range: depends on the reflectance of the floor", CYAN), ("the minimum range", "Minimum range: about 8 cm", ERR), ("The noise is", "Noise measured at rest, range verified over the real floor", CYAN), title="Range sensor")

    # -- 2 tilt --------------------------------------------------------------------------------------------------------
    def tilted(self, deg=20):
        o = np.array([-3.6, 1.2, 0])
        a = np.radians(deg)
        f = o + 3.4 * np.array([-np.tan(a), -1, 0])
        return o, f, VGroup(ground(CX0, .6, -2.2), quad_side(o, 1.0, deg))

    def p_tilt_1(self, t):
        o, f, d = self.tilted()
        self.show([d])
        self.g = g = self.right(bullet("Altitude h: constant", CYAN, mark=CYAN), bullet("Measured distance d: longer with a tilt", ERR, mark=ERR), eq(r"h = d\,\cos\varphi\,\cos\vartheta", size=46, color=AMBER, cap="Flat floor, roll φ and pitch ϑ"), bullet("Element of the attitude matrix"), gap=.5)
        self.lines(t, [("not along the local", Line(o, [o[0], -2.2, 0], color=CYAN, stroke_width=4), label("h", CYAN, 27).move_to([-3.3, -.7, 0]), g[0]), ("the measured distance to", Line(o, f, color=ERR, stroke_width=4), label("d", ERR, 27).move_to([-4.75, -.8, 0]), g[1])])

    def p_tilt_2(self, t):
        self.lines(t, [("the altitude is the", self.g[2]), ("one element of", self.g[3])])

    def p_tilt_3(self, t):
        x = np.linspace(0, 25, 60)
        p = self.axes((0, 25), (0, 12), "Tilt, °", "Error at 1 m, cm", [0, 5, 10, 15, 20, 25], [0, 2, 4, 6, 8, 10, 12])
        f = lambda a: 100 * (1 / np.cos(np.radians(a)) - 1)  # noqa: E731
        g = self.right(eq(r"\frac{\Delta h}{h} = \frac{1}{\cos\alpha} - 1", size=44), bullet("10°: 1.5 cm", CYAN, mark=CYAN), bullet("20°: 6 cm", ERR, mark=ERR), callout("Limit of the lab in hover: 5 cm on average", AMBER))
        self.show([p])
        self.lines(t, [("the inverse of the", p.line(x, f(x), CYAN), g[0]), ("a tilt of ten", p.dots([10], [f(10)], CYAN, .09), g[1]), ("A tilt of twenty", p.dots([20], [f(20)], ERR, .09), g[2]), ("an average deviation of", p.line([0, 25], [5, 5], AMBER, dash=True), g[3])])

    def p_tilt_4(self, t):
        c = self.chain(["Tilt", "Altitude estimate too high", "Thrust reduced", "Vehicle descends"], 1.4, h=1.2, gap=.8, colors={1: ERR, 3: ERR})
        self.show([c[0]])
        self.lines(t, [("seems to be too", c[1]), ("reduces the thrust", c[2]), ("the vertical component", self.mark("At the same time: vertical component of the thrust reduced by the tilt", AMBER, y=-.6)), ("Both effects act", c[3], self.mark("Both effects act downwards.", ERR, y=-1.7))])

    def p_tilt_5(self, t):
        tab = self.table(["Observation at a tilt of 20°, constant height", "Conclusion"], [["Raw distance increases", "expected"], ["Corrected altitude constant", "correction verified"], ["Corrected altitude changes twice as much", "divided by the cosine"], ["Wrong sign of the angle", "not detected: cos(−φ) = cos(φ)"]], dy=1.0, size=27)
        self.show([tab.head])
        self.lines(t, [("The raw distance increases", tab.r[0]), ("has to remain constant", tab.r[1]), ("changes twice as much", tab.r[2]), ("A wrong sign", tab.r[3])])

    def p_tilt_6(self, t):
        o, f, d = self.tilted()
        g = self.g = self.right(bullet("Field of view: cone of about 25°", CYAN, mark=CYAN), bullet("Tilt 20°: edge 7.5° from the vertical", AMBER, mark=AMBER), bullet("Raw distance increases less than 1/cos", ERR, mark=ERR), callout("Measured at 10° and 20°, documented", OKAY))
        e = np.radians(7.5)
        self.show([d])
        self.lines(t, [("The field of view", Polygon(o, *[o + 3.4 * np.array([-np.tan(np.radians(k)), -1, 0]) for k in (7.5, 32.5)], stroke_width=0, fill_color=CYAN, fill_opacity=.22), g[0]), ("one edge of the", Line(o, o + 3.4 * np.array([-np.tan(e), -1, 0]), color=AMBER, stroke_width=4), g[1]), ("the raw distance can", g[2])])

    def p_tilt_7(self, t):
        t.at("it's measured at ten", self.g[3])

    def p_tilt_8(self, t):
        self.results(t, ("The distance along", "Distance along the body axis, converted with the estimated attitude", CYAN), ("The conversion is", "Verification: tilt at a constant height", CYAN), ("the wide field", "Wide field of view: limited validity of the cosine", AMBER), title="Tilt correction")

    # -- 3 estimation --------------------------------------------------------------------------------------------------
    def p_est_1(self, t):
        tab = self.table(["Quantity", "Measured by"], [["Altitude", "range sensor, corrected with the attitude"], ["Vertical speed", "no sensor"]], dy=1.0, size=29, colors={1: ERR})
        e = eq(r"\dot h \approx \frac{h_k - h_{k-1}}{\Delta t}", size=46, cap="Difference of two measurements")(8).move_to([CX0, -1.7, 0], aligned_edge=LEFT)
        self.show([tab.head])
        self.lines(t, [("the altitude and", tab.r[0]), ("No sensor of", tab.r[1]), ("as the difference of", e)])

    def p_est_2(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"\sigma_{\dot h} = \frac{\sqrt2\;\sigma_h}{\Delta t}", size=48, cap="Two independent measurements"), eq(r"\sigma_{\dot h} = \sqrt2\cdot 0.03\ \mathrm m\cdot 30\ \mathrm{Hz} = 1.3\ \tfrac{\mathrm m}{\mathrm s}", size=46, color=ERR, cap="Example: 3 cm, 30 measurements per second"), callout("Four times the permitted touchdown speed of 0.3 m/s", ERR), gap=.5)
        self.show([])
        self.lines(t, [("The variance of the", g[0]), ("one point three metres", g[1]), ("four times the permitted", g[2])])

    def p_est_3(self, t):
        x = np.linspace(0, 10, 60)
        p = self.axes((0, 10), (0, 6), "Time, s", "Altitude error, m", [0, 2, 4, 6, 8, 10], [0, 1, 2, 3, 4, 5, 6])
        g = self.right(bullet("Integral of the acceleration: little noise, small delay", CYAN, mark=CYAN), eq(r"\Delta h = \tfrac12\,\Delta a\,t^2", size=44, cap="Constant error of the acceleration"), eq(r"0.01\,g:\quad 5\ \mathrm m\ \text{after}\ 10\ \mathrm s", size=36, color=ERR))
        self.show([p])
        self.lines(t, [("its integral is", g[0]), ("a constant error is", g[1], p.line(x, .5 * .01 * G0 * x ** 2, ERR)), ("five metres after", p.dots([10], [4.905], ERR, .09), g[2])])

    def p_est_4(self, t):
        tab = self.table(["Sensor", "Short time", "Long time"], [["Range", "noisy", "accurate"], ["Integrated acceleration", "accurate", "diverges"], ["Star tracker", "noisy", "accurate"], ["Integrated gyroscope", "accurate", "diverges"]], dy=.88, size=28)
        self.show([tab.head])
        self.lines(t, [("The range is accurate", tab.r[0]), ("The integrated acceleration", tab.r[1]), ("the gyroscope and the", tab.r[2], tab.r[3]), ("a Kalman filter with", self.mark("Kalman filter: prediction and correction", OKAY, y=-2.6))])

    def p_est_5(self, t):
        a, b = node("Accelerometer", 3.4, 1.1, CYAN, "high rate", at=(-4.9, 1.6)), node("Range, corrected", 3.4, 1.1, AMBER, "about 30 Hz", at=(-4.9, -.4))
        c, d = node("Prediction", 3.0, 1.1, CYAN, at=(.2, 1.6)), node("Correction", 3.0, 1.1, AMBER, at=(.2, -.4))
        s = node("Altitude, vertical speed", 4.0, 1.1, OKAY, "state of the filter", at=(4.6, .6))
        self.show([])
        self.lines(t, [("the altitude and the", s), ("The accelerometer is", a, c, link(a, c), link(c, s, via=[(4.6, 1.6)])), ("Each new range", b, d, link(b, d), link(d, s, via=[(4.6, -.4)])), ("The measurement noise is", self.mark("Measurement noise: value from the test at rest, not a tuning parameter", AMBER, y=-2.3))])

    def p_est_6(self, t):
        x, v, d, f = HAND
        p = self.axes((0, 8), (-3, 3), "Time, s", "Vertical speed, m/s", [0, 2, 4, 6, 8], [-3, -2, -1, 0, 1, 2, 3])
        g = self.g = self.right(bullet("Hand motion, amplitude 30 cm", INK), bullet("Difference of two ranges", DIM), bullet("Filter with two states", CYAN, mark=CYAN), bullet("Bench test: 60 s, reference is the difference"), callout("Criterion: no visible lag", AMBER), gap=.45)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("a hand motion", p.line(x, v, INK, sw=5), g[0]), ("from the differences", p.line(x, np.clip(d, -3, 3), DIM, sw=2), g[1]), ("The speed from the filter", p.line(x, f, CYAN, sw=3), g[2])])

    def p_est_7(self, t):
        self.lines(t, [("by hand for sixty", self.g[3]), ("without a visible lag", self.g[4])])

    def p_est_8(self, t):
        x, v, d, f = HAND
        p = self.axes((0, 8), (-3, 3), "Time, s", "Vertical speed, m/s", [0, 2, 4, 6, 8], [-3, -2, -1, 0, 1, 2, 3])
        g = self.right(bullet("Filter with a lag of 0.3 s", ERR, mark=ERR), bullet("Cause: too much trust in the prediction, or delay of the sensor"), callout("Closed loop: lower phase margin, altitude oscillates", ERR))
        self.show([p, self.simulated((.8, 2.55)), p.line(x, np.clip(d, -3, 3), DIM, sw=2)])
        self.lines(t, [("A lag indicates that", p.line(x[9:], v[:-9], ERR), g[0]), ("trusts the prediction", g[1]), ("a lag of the speed", g[2])])

    def p_est_9(self, t):
        self.results(t, ("Range and acceleration", "Range and acceleration fused, two states", CYAN), ("The measurement noise", "Measurement noise from a test", CYAN), ("the vertical speed is", "Vertical speed verified against the derivative of the range, no lag", AMBER), title="Vertical state estimation")

    # -- 4 simulation --------------------------------------------------------------------------------------------------
    def p_sil_1(self, t):
        c = self.chain([("Controller", "flight code"), ("Motor", "first-order lag"), ("Vehicle", "thrust and gravity"), ("Sensors", "noise")], 1.7, h=1.15, gap=.8, colors={0: CYAN})
        e = eq(r"\ddot h = \frac{T}{m} - g", size=52, cap="One degree of freedom")(8).move_to([CX0, -.2, 0], aligned_edge=LEFT)
        self.show([])
        self.lines(t, [("in a simulation on", c[0]), ("The acceleration is", c[2], c[3], e), ("The motor is", c[1], self.mark("Time constant from the identification on the hinge stand", CYAN, y=-2.6))])

    def p_sil_2(self, t):
        tab = self.table(["Error", "Size", "Represents"], [["Range noise", "standard deviation of the test at rest", "real sensor"], ["Thrust, constant error", "up to ±5 %", "battery, uncertain thrust curve"]], dy=1.05, size=27)
        self.show([tab.head])
        self.lines(t, [("The range noise", tab.r[0][:2]), ("the thrust has", tab.r[1][:2]), ("This error represents", tab.r[1][2:], tab.r[0][2:])])

    def p_sil_3(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"a = 0.05\,g = 0.49\ \tfrac{\mathrm m}{\mathrm s^2}", size=46, cap="Thrust 5 % below the weight"), eq(r"t = \sqrt{\frac{2\,h}{a}} = \sqrt{\frac{2\cdot 1.2\ \mathrm m}{0.49\ \mathrm{m/s^2}}} = 2.2\ \mathrm s", size=46, color=ERR, cap="Time to the floor"), callout("A constant thrust command can't hold an altitude.", ERR), gap=.5)
        self.show([])
        self.lines(t, [("five percent below", g[0]), ("after two point two", g[1]), ("A constant thrust command", g[2])])

    def p_sil_4(self, t):
        p = self.p = self.axes((0, 35), (0, 30), "Touchdown speed, cm/s", "Number of landings", [0, 5, 10, 15, 20, 25, 30, 35], [0, 10, 20, 30])
        self.g = g = self.right(bullet("100 descents, random errors"), bullet("Limit 30 cm/s in all runs", ERR, mark=ERR), bullet("Example design: > 90 % between 8 and 14 cm/s", CYAN, mark=CYAN), callout("Margin: largest value about half of the limit", OKAY))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("one hundred descents", g[0]), ("below thirty centimetres", p.line([30, 30], [0, 30], ERR, dash=True), g[1])])

    def p_sil_5(self, t):
        p = self.p
        n, e = np.histogram(SPEED, np.arange(5, 17, 1))
        w = p.at([1], [0])[0][0] - p.at([0], [0])[0][0]
        b = VGroup(*[Rectangle(width=.9 * w, height=p.at([0], [k])[0][1] - p.at([0], [0])[0][1], stroke_color=CYAN, stroke_width=2, fill_color=CYAN, fill_opacity=.4).move_to(p.at([x + .5], [0])[0], aligned_edge=DOWN) for k, x in zip(n, e) if k])
        self.lines(t, [("The diagram shows", b), ("between eight and fourteen", self.g[2]), ("about half of the", self.g[3])])

    def p_sil_6(self, t):
        c = self.chain(["Violation of the criterion", "Same random numbers, repeated", "Cause found", "Design corrected"], 1.4, h=1.2, gap=.75, colors={0: ERR, 3: OKAY})
        self.show([c[0]])
        self.lines(t, [("it can be repeated", c[1]), ("examined step by step", c[2]), ("corrected in the design", c[3]), ("Changing the criterion", self.mark("Not permitted: change of the criterion or of the random numbers", ERR, y=-.7))])

    def p_sil_7(self, t):
        a, b, c = node("Source file", 3.2, 1.15, CYAN, "guidance, control", at=(-4.9, .6)), node("Simulation", 3.6, 1.1, OKAY, "computer", at=(3.4, 1.6)), node("Flight controller", 3.6, 1.1, AMBER, "vehicle", at=(3.4, -.4))
        self.show([])
        self.lines(t, [("the same source file", a, b, c, link(a, b, via=[(-.8, .6), (-.8, 1.6)]), link(a, c, via=[(-.8, .6), (-.8, -.4)])), ("A separate version", self.mark("Separate version: only after a back-to-back test", AMBER, y=-2.2))])

    def p_sil_8(self, t):
        self.results(t, ("a simple model", "Simple model, realistic errors, code of the flight", CYAN), ("The criterion is", "Criterion defined in advance", CYAN), ("all one hundred runs", "All 100 runs have to meet it", OKAY), title="Simulation campaign")

    # -- 5 hold --------------------------------------------------------------------------------------------------------
    def p_hold_1(self, t):
        g = self.right(bullet("Tether, soft and bright surface"), bullet("3 m × 3 m clear, nobody within the radius of the tether", ERR, mark=ERR), bullet("Kill switch tested in every session", AMBER, mark=AMBER), callout("Three fault reactions tested without propellers"))
        self.show([ground(CX0, .6, -2.6), tether((-3.4, .4), -2.6, 1.1, sensor=True)])
        self.lines(t, [("over a soft and", g[0]), ("An area of three", g[1]), ("The kill switch is", g[2]), ("Three fault reactions", g[3])])

    def p_hold_2(self, t):
        self.tab = tab = self.table(["Condition", "Reaction", "Test on the bench"], [["Altitude above 1.5 m", "gentle descent", "vehicle lifted by hand"], ["No range for 100 ms", "fixed thrust, landing", "sensor covered"], ["Descent too fast", "thrust increased", "simulated descent rate"]], dy=1.0, size=27)
        self.show([tab.head])
        self.lines(t, [("If the altitude exceeds", tab.r[0]), ("no new range", tab.r[1])])

    def p_hold_3(self, t):
        self.lines(t, [("the thrust has to be", self.tab.r[2]), ("Switching the motors off", self.mark("Motors off at 0.8 m: free fall, 4 m/s at the floor", ERR, y=-2.3))])

    def p_hold_4(self, t):
        r, c, s = node("Reference", 2.6, 1.05, DIM, at=(-5.4, .9)), node("Feedback", 3.0, 1.05, CYAN, "altitude, speed", at=(-1.4, .9)), node("Sum", 1.7, 1.05, DIM, at=(2.3, .9))
        f, v = node("Hover thrust", 3.0, 1.05, AMBER, "feedforward", at=(-1.4, 2.25)), node("Vehicle", 2.3, 1.05, DIM, "and filter", at=(5.5, .9))
        b = VGroup(Line([5.5, .35, 0], [5.5, -.8, 0], color=DIM, stroke_width=3), Line([5.5, -.8, 0], [-1.4, -.8, 0], color=DIM, stroke_width=3), arrow2([-1.4, -.8, 0], [-1.4, .35, 0], DIM, 3))
        self.show([v])
        self.lines(t, [("The feedforward is", f, s, link(s, v), link(f, s, via=[(2.3, 2.25)])), ("The feedback uses", c, r, link(r, c), link(c, s), b), ("It only has to", self.mark("Feedback: corrects deviations, small commands", CYAN, y=-2.0))])

    def p_hold_5(self, t):
        x = np.linspace(0, 4, 60)
        p = self.axes((0, 4), (.85, 1.15), "Time, min", "Relative to the start", [0, 1, 2, 3, 4], [.9, 1, 1.1])
        k = 1 - .1 * x / 4
        g = self.right(bullet("Thrust per command decreases with the battery voltage", ERR, mark=ERR), bullet("Command with an integral part increases", CYAN, mark=CYAN), callout("Without it: altitude decreases during the flight", AMBER))
        self.show([p, self.simulated((.8, 2.55), "example")])
        self.lines(t, [("the battery voltage decreases", p.line(x, k, ERR), g[0]), ("The integral part compensates", p.line(x, 1 / k, CYAN), g[1]), ("the altitude would", g[2])])

    def up(self):
        return self.axes((0, 6), (0, 1.3), "Time, s", "Altitude, m", range(7), [0, .2, .4, .6, .8, 1, 1.2])

    def p_hold_6(self, t):
        p = self.p = self.up()
        self.g = g = self.right(bullet("Vehicle on the floor: integrator increases", ERR, mark=ERR), bullet("Overshoot 33 cm", ERR, mark=ERR), bullet("Integrator waits for the motors: 13 cm", OKAY, mark=OKAY), callout("Additional measure: limit of the integrator"))
        z = Polygon(*p.at([0, 1.5, 1.5, 0], [0, 0, 1.3, 1.3]), stroke_width=0, fill_color=ERR, fill_opacity=.16)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("the vehicle stands", p.line([0, 2, 6], [0, .8, .8], DIM, dash=True), z), ("the integrator increases", g[0]), ("the vehicle overshoots", p.line(*UP0, ERR), g[1])])

    def p_hold_7(self, t):
        self.lines(t, [("the reference and the", self.p.line(*UP1, OKAY), self.g[2]), ("A limit of the", self.g[3])])

    def p_hold_8(self, t):
        tab = self.table(["Quantity", "Limit"], [["RMS error, hover at 0.8 m for 30 s", "5 cm"], ["Largest error", "15 cm"], ["Step from 0.8 m to 1.0 m", "settled in less than 3 s"], ["Oscillation", "not growing"]], dy=.9, size=28)
        self.show([tab.head])
        self.lines(t, [("The root mean square", tab.r[0]), ("the largest error", tab.r[1]), ("A step to one", tab.r[2]), ("no oscillation may", tab.r[3])])

    def p_hold_9(self, t):
        self.results(t, ("The controller consists", "Hover thrust, feedback, integral part inactive on the ground", CYAN), ("A fault of the", "Sensor fault: gentle descent", AMBER), ("If the descent is", "Descent too fast: thrust increased", ERR), title="Altitude hold")

    # -- 6 descent -----------------------------------------------------------------------------------------------------
    def p_desc_1(self, t):
        p = self.altitude(6)
        g = self.right(bullet("Start: hover at 1.2 m"), bullet("Target: 5 cm, −0.1 m/s", AMBER, mark=AMBER), bullet("Time of flight: 6 s"), bullet("Law evaluated at about 50 Hz"))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("at one hundred and twenty", p.dots([0], [1.2], CYAN, .09), g[0]), ("The target of the", p.dots([6], [.05], AMBER, .09), g[1]), ("The time of flight", p.line(SLOW6[0], SLOW6[1], CYAN), g[2]), ("about fifty times", g[3])])

    def p_desc_2(self, t):
        c = self.chain([("State", "altitude, speed"), ("Prediction", "without command"), ("Two misses", "position, velocity"), ("Command", "acceleration")], 1.4, h=1.2, gap=.75, colors={3: CYAN})
        self.show([c[0]])
        self.lines(t, [("assuming that no further", c[1]), ("The differences to the", c[2], self.mark("Zero-effort miss, zero-effort velocity", CYAN, y=-.6)), ("The acceleration command is", c[3]), ("the remaining time", self.mark("Third input: remaining time", AMBER, y=-1.7))])

    def p_desc_3(self, t):
        tab = self.table(["Law", "Output", "Added in the controller"], [["Gravity in the prediction", "total thrust acceleration", "nothing"], ["Prediction without gravity", "change of the motion only", "hover thrust"]], dy=1.05, size=27)
        self.show([tab.head])
        self.lines(t, [("If gravity is included", tab.r[0]), ("gravity is counted twice", self.mark("Gravity counted twice: the vehicle climbs.", ERR, y=-1.3)), ("The interface document", tab.r[1], self.mark("Interface document: who compensates gravity", AMBER, y=-2.4))])

    def thrust(self, yr=(75, 125)):
        return self.axes((0, 6), yr, "Time, s", "Thrust, % of the weight", range(7), [80, 90, 100, 110, 120], (CX0, 1.0, -2.3, 2.6))

    def p_desc_4(self, t):
        p = self.p = self.thrust()
        n = SLOW6[0] <= 5.52
        self.g = g = self.right(bullet("6 s: 98 % to 101 %, at most 0.27 m/s", CYAN, mark=CYAN), bullet("2 s: starts at 83 %, at most 0.84 m/s", AMBER, mark=AMBER), callout("Thrust error: ±5 %, larger than the command of the slow descent", ERR), gap=.5)
        self.show([p, self.simulated((.8, 2.55)), p.line([0, 6], [100, 100], DIM, dash=True)])
        self.lines(t, [("the thrust begins two", p.line(SLOW6[0][n], 100 * SLOW6[3][n], CYAN), g[0])])

    def p_desc_5(self, t):
        n = FAST2[0] <= 1.52
        t.at("eighty three percent", self.p.line(FAST2[0][n], 100 * FAST2[3][n], AMBER), self.g[1])

    def p_desc_6(self, t):
        band = Polygon(*self.p.at([0, 6, 6, 0], [95, 95, 105, 105]), stroke_width=0, fill_color=ERR, fill_opacity=.2)
        self.lines(t, [("the thrust error of", band, self.g[2]), ("the vehicle is on", self.mark("Law alone, −5 %: floor after 2.6 s with 0.54 m/s", ERR, y=-2.92, size=22))])

    def p_desc_7(self, t):
        a, b = node("Guidance law", 3.2, 1.15, CYAN, "plan", at=(-5.0, 1.2)), node("Altitude controller", 3.6, 1.15, OKAY, "feedback", at=(.4, 1.2))
        c, d = node("Vehicle", 2.8, 1.15, DIM, at=(5.2, 1.2)), node("Filter", 2.8, 1.0, DIM, "altitude, speed", at=(2.9, -.9))
        s = VGroup(label("trajectory,", DIM, 22).move_to([-2.45, 1.85, 0]), label("feedforward", DIM, 22).move_to([-2.45, 1.5, 0]))
        self.show([c, d, link(c, d, via=[(5.2, -.9)])])
        self.lines(t, [("The guidance law provides", a), ("the reference trajectory", s, link(a, b)), ("The controller compares", b, link(b, c), link(d, b, via=[(.4, -.9)])), ("The guidance plans", self.mark("Guidance: plan. Feedback: suppression of the disturbances", AMBER, y=-2.4))])

    def p_desc_8(self, t):
        p = self.altitude(7)
        g = self.right(bullet("Plan", DIM), bullet("Law alone, thrust −5 %", ERR, mark=ERR), bullet("With the altitude controller, thrust −5 %", OKAY, mark=OKAY), bullet("Deviation below 5 cm, limit 10 cm"), callout("Touchdown with 0.1 m/s", OKAY), gap=.42)
        self.show([p, self.simulated((.8, 2.55)), p.line(HELD[0], np.clip(HELD[3], 0, 2), DIM, dash=True), g[0], p.line(WEAK[0], WEAK[1], ERR), g[1]])
        self.lines(t, [("with this structure", p.line(HELD[0], np.clip(HELD[1], 0, 2), OKAY), g[2]), ("The largest deviation", g[3]), ("the touchdown speed is", g[4])])

    def p_desc_9(self, t):
        x = np.linspace(.06, 2, 200)
        p = self.axes((0, 2), (0, 40), "Remaining time, s", "Command per error, relative to 2 s", [0, .5, 1, 1.5, 2], [0, 10, 20, 30, 40])
        y = (2 / x) ** 2
        z = Polygon(*p.at([0, .5, .5, 0], [0, 0, 40, 40]), stroke_width=0, fill_color=ERR, fill_opacity=.18)
        g = self.right(bullet("Remaining time in the denominator: command grows without limit", ERR, mark=ERR), bullet("Below 0.5 s: command frozen", AMBER, mark=AMBER), callout("Then: descent with a constant rate until the contact", OKAY))
        k = y <= 40
        self.show([p])
        self.lines(t, [("it divides by the", p.line(x[k], y[k], ERR), g[0]), ("the command is frozen", z, g[1]), ("a constant rate until", g[2])])

    def p_desc_10(self, t):
        self.results(t, ("The guidance law", "Law: trajectory and feedforward", CYAN), ("the altitude controller", "Altitude controller: holds the vehicle on the trajectory", CYAN), ("Gravity is compensated", "Gravity compensated exactly once", AMBER), ("Half a second before", "Last 0.5 s: descent with a constant rate", OKAY), title="Guided descent")

    # -- 7 touchdown ---------------------------------------------------------------------------------------------------
    def p_td_1(self, t):
        tab = self.table(["Loss of the range", "Interpretation", "Reaction"], [["At 1 m", "fault", "fixed descent thrust after 100 ms"], ["Below 8 cm, during the landing", "expected", "landing continued"]], dy=1.1, size=27)
        self.show([tab.head])
        self.lines(t, [("This conflicts with", self.mark("Range not valid below 8 cm: conflict with the fault reaction", ERR, y=-1.5)), ("The loss at one", tab.r[0]), ("the loss close to", tab.r[1])])

    def p_td_2(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"t = \frac{8\ \mathrm{cm}}{10\ \mathrm{cm/s}} = 0.8\ \mathrm s", size=48, cap="Duration without a range measurement"), bullet("Filter: prediction only"), callout("Descent commanded as a rate: no absolute altitude required", OKAY), gap=.6)
        self.show([])
        self.lines(t, [("a descent rate of", g[0]), ("the filter only predicts", g[1]), ("commanded as a rate", g[2])])

    def p_td_3(self, t):
        tab = self.table(["Sign of the contact", "Source"], [["No descent, although commanded", "filter"], ["Thrust command low", "controller"], ["Vertical speed close to zero", "filter"], ["Impact", "accelerometer"]], dy=.9, size=28)
        self.show([tab.head])
        self.lines(t, [("The vehicle doesn't descend", tab.r[0]), ("The thrust command is", tab.r[1]), ("the vertical speed is", tab.r[2]), ("shows the impact", tab.r[3])])

    def p_td_4(self, t):
        c = self.c = self.chain(["In flight", "Ground contact", "Maybe landed", "Landed"], 1.4, h=1.15, gap=1.0, colors={3: OKAY})
        self.show([c[0]])
        self.lines(t, [("which are ground", c[1]), ("maybe landed", c[2]), ("and landed", c[3]), ("must hold for", self.mark("Each condition must hold for a minimum time.", CYAN, y=-.5))])

    def p_td_5(self, t):
        self.lines(t, [("If the detection occurs", self.mark("Too early: motors stop in the air, the vehicle falls.", ERR, y=-1.55)), ("the parameter for the", self.mark("Possible cause: wrong parameter for the hover thrust", AMBER, y=-2.6))])

    def p_td_6(self, t):
        a, b = self.two(("Detection too early", bullet("Motors off in the air", ERR, mark=ERR), bullet("Vehicle falls", ERR, mark=ERR)), ("Detection too late", bullet("Propellers run on the ground", AMBER, mark=AMBER), bullet("Bounce, slide, tip over", AMBER, mark=AMBER), bullet("Integrator accumulates an error", AMBER, mark=AMBER)))
        self.show(a)
        self.lines(t, [("the propellers continue", b[0], b[1]), ("can bounce", b[2]), ("the integrator accumulates", b[3]), ("The thresholds are therefore", self.mark("Thresholds from recorded landings", OKAY, y=-2.3))])

    def p_td_7(self, t):
        tab = self.table(["Acceptance test, 5 consecutive landings", "Limit"], [["Touchdown speed", "below 0.3 m/s"], ["Bounce", "none"], ["Motors off after the contact", "within 1 s"]], dy=.92, size=28)
        e = eq(r"h = \frac{v^2}{2\,g} = 5\ \mathrm{mm}", size=44, color=CYAN, cap="Free fall with the same impact speed")(9).move_to([CX0, -2.35, 0], aligned_edge=LEFT)
        self.show([tab.head])
        self.lines(t, [("The touchdown speed is", tab.r[0]), ("there's no bounce", tab.r[1]), ("the motors are off", tab.r[2]), ("a free fall from", e)])

    def p_td_8(self, t):
        a, b = self.two(("Report", "One diagram for each stage", "Altitude, reference, command"), ("Remaining differences", "Effects missing in the model", bullet("Candidate: ground effect", AMBER, mark=AMBER)))
        self.show([a[0]])
        self.lines(t, [("one diagram for", a[1]), ("the altitude, the reference", a[2]), ("The remaining differences", b[0], b[1]), ("The ground effect", b[2])])

    def p_td_9(self, t):
        self.results(t, ("The last eight", "Last 8 cm without a range measurement, expected by the software", CYAN), ("The touchdown is", "Several conditions, each with a minimum time", CYAN), ("An early detection", "Early detection more dangerous than a late one", ERR), title="Touchdown")

    # -- summary -------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.tab = tab = self.table(["Element", "Solution", "Evidence"], [["Altitude", "range, corrected with the attitude", "tilt of 20° at a constant height"], ["Vertical speed", "filter, range and acceleration", "comparison with the derivative"], ["Descent", "law and altitude controller", "100 simulated landings"], ["Final phase", "constant rate", "touchdown below 0.3 m/s"]], dy=.85, size=27)
        self.show([tab.head])
        self.lines(t, [("measured with an optical", tab.r[0]), ("The filter provides", tab.r[1])])

    def p_recap_2(self, t):
        self.lines(t, [("a trajectory, and the", self.tab.r[2]), ("A constant descent rate", self.tab.r[3])])

    def p_recap_3(self, t):
        t.at("Each fault has a", self.mark("Fault reactions depend on the phase of the flight.", AMBER, y=-2.5))

    def p_recap_4(self, t):
        self.g = g = self.ledger((-5.8, 5.8, CY0, 2.2), head("Lab in Module 9"), bullet("3 to 4 sessions of 2 to 3 hours"), bullet("One parameter changed per flight, all data recorded"), bullet("First flight after 100 of 100 simulated landings"), callout("Next video: optical flow, hardware in the loop, autonomous hover"), gap=.45)
        self.show([g[0]])
        self.lines(t, [("three to four sessions", g[1]), ("Only one parameter", g[2]), ("The first flight", g[3])])

    def p_recap_5(self, t):
        t.at("The next video", self.g[4])
