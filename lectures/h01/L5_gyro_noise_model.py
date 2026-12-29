"""h01.L5 Gyro noise model: the slides (script: L5_gyro_noise_model.script.md).

All curves are simulated here with the noise density of the datasheet and an example random walk. The scaling rules and the discrete
process noise aren't shown: they are the learner's work. Sources: L5_gyro_noise_model.sources.md."""

from adcs_academy.lecture_hardware import *  # noqa: F403

N, K = N_GYRO, K_GYRO
TAUS = np.unique(np.geomspace(10, GYRO_T * GYRO_HZ / 10, 25).astype(int)) / GYRO_HZ
_r = np.random.default_rng(5)
RUNS = np.array([adev(quiet_gyro(_r), TAUS) for _ in range(20)])                               # the twenty realisations
_q = np.random.default_rng(5)
MANY = np.array([adev(quiet_gyro(_q), TAUS) for _ in range(60)])
LO, HI = np.percentile(MANY, [5, 95], axis=0)
REAL = MANY[23]                                                                                # one more record stands for the measurement
_s = np.random.default_rng(40)
NOK = np.array([adev(quiet_gyro(_s, N, 0), TAUS) for _ in range(20)])                          # without the random walk
TWICE = np.array([adev(quiet_gyro(_s, 2 * N, K), TAUS) for _ in range(40)])                    # N twice too large
LO2, HI2 = np.percentile(TWICE, [5, 95], axis=0)
LOK, HIK = np.percentile(NOK, [5, 95], axis=0)
# the numbers that the voice says
assert round(RUNS[:, 0].min(), 5) > .00276 and round(RUNS[:, 0].max(), 5) == .00284 and np.ptp(RUNS[:, 0]) / RUNS[:, 0].mean() < .03
assert round(RUNS[9, -1] / RUNS[10, -1], 1) == 2.5 and RUNS[:, -1].max() > 2 * RUNS[:, -1].min()
assert MANY[:, -1].mean() > 2 * NOK[:, -1].mean() and .8 < np.mean((RUNS < LO2) | (RUNS > HI2)) < .96
assert round(np.sqrt(1000 / 100), 1) == 3.2 and round(np.radians(N) * 1e5, 1) == 4.9 and round(100 * 19 / 21) == 90
assert round(N * np.sqrt(60), 2) == .02 and round(K * 60, 4) == .0012 and round(K * 60 * 3600) == 4 and .4 < .005 * 90 < .5
_d = np.random.default_rng(8)
ANG = np.cumsum(N / np.sqrt(.1) * _d.standard_normal((40, 600)) * .1, 1)
FILTER = {"Correct": (.0050, .0050), "N / 10": (.0026, .0077)}                                  # degrees: reported, actual (separate computation)
BIAS = {"Correct": (.24, .24), "K / 10": (.075, .53)}                                           # 0.001 deg/s: reported, actual


class Lecture(HardwareProLecture):

    def mark(self, s, color=CYAN, y=-2.6, size=26):
        return callout(s, color, size)(13.5).move_to([0, y, 0])

    def allan(self, box=(CX0, 1.0, CY0, 2.6)):
        return Plot(box, (0, 3.3), (-4, -2), "Cluster time τ, s", "Allan deviation, °/s", (0, 1, 2, 3), (-4, -3, -2), logx=True, logy=True)

    def band(self, p, lo, hi, c=CYAN, op=.3):
        return VMobject(stroke_color=c, stroke_width=2, fill_color=c, fill_opacity=op).set_points_as_corners([*p.at(TAUS, hi), *p.at(TAUS, lo)[::-1], p.at(TAUS[0], hi[0])])

    def right(self, *items, gap=.5):
        return self.ledger((1.6, CX1, CY0, 2.2), *items, gap=gap)

    # -- introduction --------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        p = Plot((.6, CX1, -2.6, 2.4), (0, 3.3), (-4, -2), "Cluster time τ, s", "Allan deviation, °/s", (0, 1, 2, 3), (-4, -3, -2), logx=True, logy=True)
        r = self.cover(5, VGroup(p, self.band(p, LO, HI), p.line(TAUS, REAL, AMBER)), "Simulation model", "Verification with the measured statistics")
        self.lines(t, [("a simulation model", r[0]), ("the model reproduces", r[1])])

    def p_open_2(self, t):
        a, b, c = node("Noise parameters", 3.6, 1.15, AMBER, "N, K per axis", at=(-4.8, .8)), node("Simulation", 4.2, 1.15, CYAN, "test of filter and controller", at=(3.2, 1.8)), node("Kalman filter", 4.2, 1.15, CYAN, "process noise matrix", at=(3.2, -.2))
        self.show([a])
        self.lines(t, [("the simulation, in which", b, link(a, b, via=[(-1.4, .8), (-1.4, 1.8)])), ("the Kalman filter itself", c, link(a, c, via=[(-1.4, .8), (-1.4, -.2)])), ("a wrong parameter leads", self.mark("Wrong parameter: wrong statement about the accuracy", ERR, y=-2.0))])

    def p_open_3(self, t):
        a, b = self.two(("Assumed", "Three slopes of the Allan deviation", "State equation of a Kalman filter"), ("In this video", "Simulated curves", "Derivation of the discrete noise: not shown, part of your report"))
        self.show([a[0]])
        self.lines(t, [("the three slopes", a[1]), ("the state equation", a[2]), ("The curves in", b[0], b[1]), ("The derivation of", b[2])])

    def p_open_4(self, t):
        self.sections_(t, "the purpose of", "its structure", "the discretisation of", "the Monte Carlo", "the interpretation of", "the limits of", "the transfer to")

    def p_open_5(self, t):
        self.objectives(t, ("state the equations", "State the equations of a gyroscope model"), ("plan a Monte", "Plan a statistically sound Monte Carlo comparison"), ("assign a deviation", "Assign a deviation to a cause"), ("list the quantities", "List the quantities for the filter and their verification"))

    # -- 1 purpose ---------------------------------------------------------------------------------------------------
    def p_why_1(self, t):
        self.tab = tab = self.table(["", "One static record", "Model"], [["Realisations", "1", "any number, independent"], ["100 tests", "one case, 100 times", "100 cases"], ["Parameters", "fixed", "variable, e.g. 2 N"], ["Use", "identification", "Monte Carlo, margin"]], dy=.85, size=27)
        self.mod = [r[2] for r in tab.r] + [tab.head[2]]
        for r, m in zip([*tab.r, tab.head], self.mod):
            r.remove(m)
        k = self.k = self.mark("Tuning on one record adapts the filter to its particular noise.", ERR, y=-2.4)
        self.show([tab.head])
        self.lines(t, [("one realisation of", tab.r[0]), ("one hundred times", tab.r[1], tab.r[2], tab.r[3]), ("a tuning on this", k)])

    def p_why_2(self, t):
        m = self.mod
        self.lines(t, [("any number of", m[4], m[0]), ("a Monte Carlo", m[1], m[3]), ("can also be varied", m[2])])

    def p_why_3(self, t):
        a = [node("Assumed noise", 3.2, 1.1, AMBER, "model", at=(-5.0, 1.4)), node("Covariance", 3.4, 1.1, CYAN, "propagated in the filter", at=(-.4, 1.4)), node("Reported accuracy", 3.6, 1.1, CYAN, at=(4.7, 1.4))]
        b = node("Actual noise", 3.2, 1.1, ERR, "sensor", at=(-5.0, -.7))
        c = node("Actual error", 3.6, 1.1, ERR, at=(4.7, -.7))
        k = self.mark("The covariance does not contain the measured noise. A wrong model reports a wrong accuracy.", AMBER)
        self.show([])
        self.lines(t, [("The covariance matrix", a[1]), ("with the assumed noise", a[0], link(a[0], a[1])), ("not with the measured", b, c, link(b, c)), ("how accurate it is", a[2], link(a[1], a[2])), ("If the model is wrong", k)])

    def p_why_4(self, t):
        tab = self.table(["Assumed process noise", "Behaviour of the filter", "Output"], [["Too small", "overconfident, ignores valid measurements", "smooth, plausible"], ["Too large", "pessimistic, passes the measurement noise", "plausible"]], dy=1.05, size=26, colors={0: ERR, 1: AMBER})
        self.show([tab.head])
        self.lines(t, [("becomes overconfident", tab.r[0]), ("the filter is pessimistic", tab.r[1])])

    def bars(self, box, data, ymax, ticks, name):
        p = Plot(box, (0, 4), (0, ymax), " ", name, [], ticks)
        out = [p]
        for i, (s, (a, b)) in enumerate(data.items()):
            g = VGroup()
            for x, v, c in ((.55 + 2 * i, a, CYAN), (1.25 + 2 * i, b, AMBER)):
                q, r = p.at(x, 0), p.at(x, v)
                g.add(Rectangle(width=.55, height=r[1] - q[1], stroke_width=0, fill_color=c, fill_opacity=1).move_to((q + r) / 2))
            g.add(label(s, INK, 23).move_to(p.at(.9 + 2 * i, 0) + np.array([0, -.3, 0])))
            out.append(g)
        return out

    def p_why_5(self, t):
        g = self.ledger((CX0, -3.1, CY0, 2.2), head("One axis"), bullet("Angle measurement: 0.01°, 1 Hz", size=24), bullet("Reported", CYAN, 24), bullet("Actual", AMBER, 24, AMBER), gap=.45)
        a = self.a = self.bars((-2.7, 1.9, -1.6, 2.6), FILTER, .009, [0, .003, .006, .009], "Angle error, 1σ, °")
        self.b = self.bars((2.3, CX1, -1.6, 2.6), BIAS, .6, [0, .2, .4, .6], "Bias error, 1σ, 0.001 °/s")
        self.show([g[0]])
        self.lines(t, [("an angle measurement", g[1]), ("With correct parameters", g[2], g[3], a[0], a[1])])

    def p_why_6(self, t):
        a, b = self.a, self.b
        self.lines(t, [("If N is ten times", a[2]), ("If K is ten times", b[0], b[1], b[2]), ("No measured signal", self.mark("Error 3 times and 7 times larger than reported. No signal shows this directly.", ERR, y=-2.6))])

    def p_why_7(self, t):
        self.results(t, ("The model describes", "Model: statistics of the sensor, not one record", CYAN), ("The simulation uses", "Simulation: independent test cases", CYAN), ("the filter uses", "Filter: same parameters for the covariance", CYAN), title="Purpose of the model")

    # -- 2 structure --------------------------------------------------------------------------------------------------
    def p_mod_1(self, t):
        e = self.e = VGroup(MathTex(r"\omega_\mathrm{meas}", r"=", r"\omega", r"+", r"b", r"+", r"\eta_v", font_size=56), MathTex(r"\dot b", r"=", r"\eta_u", font_size=56))
        e[0].move_to([CX0, 2.0, 0], aligned_edge=LEFT)
        e[1].move_to([1.6, 2.0, 0], aligned_edge=LEFT)
        e[0][4].set_color(AMBER), e[0][6].set_color(CYAN), e[1][0].set_color(AMBER), e[1][2].set_color(C3)
        self.tab = self.table(["Term", "Meaning", "Density"], [["ω", "true rate, zero at rest", ""], ["b", "bias, random walk", ""], ["ηᵥ", "white noise of the rate", "N²"], ["ηᵤ", "white noise of the bias rate", "K²"]], (CX0, 1.1), dy=.7, size=26)
        r = self.tab.r
        self.show([])
        self.lines(t, [("The measured rate is", e[0]), ("the true rate, plus", self.tab.head, r[0]), ("plus the bias", r[1]), ("plus white noise", r[2])])

    def p_mod_2(self, t):
        k = self.k = self.mark("White noise: no memory. N is the angle random walk.", y=-2.7)
        t.at("has no memory", k)

    def p_mod_3(self, t):
        self.lines(t, [("Its time derivative", self.e[1], self.tab.r[3]), ("without limit", FadeOut(self.k), self.mark("Bias: no preferred value, variance K² t increases without limit", AMBER, y=-2.85, size=24))])

    def p_mod_4(self, t):
        rng = np.random.default_rng(11)
        x = np.linspace(0, 60, 361)
        p = Plot((CX0, 1.0, CY0, 2.6), (0, 60), (-3.2, 3.2), "Time, min", "Change of the bias, 0.001 °/s", [0, 15, 30, 45, 60], [-3, -2, -1, 0, 1, 2, 3])
        w = VGroup(*[p.line(x, np.clip(np.concatenate([[0], np.cumsum(K * np.sqrt(10) * rng.standard_normal(360))]) * 1e3, -3.1, 3.1), DIM, sw=2) for _ in range(8)])
        s = K * np.sqrt(60 * x) * 1e3
        g = self.right(eq(r"K = 2\cdot10^{-5}\ \tfrac{^\circ}{\mathrm s\,\sqrt{\mathrm s}}", size=36, cap="Example value"), eq(r"\sigma_b = K\sqrt t = 0.0012\ \tfrac{^\circ}{\mathrm s}", size=36, color=AMBER, cap="After 1 h"), eq(r"0.0012\ \tfrac{^\circ}{\mathrm s}\cdot 3600\ \mathrm s = 4^\circ", size=36, color=ERR, cap="Not tracked during the next hour"))
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("two times ten", g[0], w), ("sixty times larger", g[1], p.line(x, s, AMBER), p.line(x, -s, AMBER)), ("by four degrees", g[2])])

    def p_mod_5(self, t):
        x = np.geomspace(1, 1900, 60)
        f = np.sqrt(N ** 2 / x + K ** 2 * x / 3)
        self.p = p = self.allan()
        self.g = g = self.right(bullet("N and K only: narrow minimum", CYAN), bullet("Wide flat region: errors underestimated by the model", ERR, mark=ERR), callout("Optional third term", AMBER), gap=.55)
        self.show([p])
        self.lines(t, [("a narrow minimum", p.line(x, f, CYAN), g[0]), ("a wide flat region", p.line(x, np.sqrt(f ** 2 + (.664 * 9e-4) ** 2), ERR), g[1]), ("an optional third", g[2])])

    def p_mod_6(self, t):
        tm, x, p = np.sqrt(3) * N / K, np.geomspace(1, 1900, 60), self.allan()
        self.show([p, p.line(x, np.sqrt(N ** 2 / x + K ** 2 * x / 3), CYAN)])
        g = self.right(eq(r"\tau_\mathrm{min} = \sqrt3\,\frac{N}{K}", size=44, color=AMBER, cap="Position of the minimum"), bullet("Agreement with the measured minimum: fit consistent", OKAY, mark=OKAY), bullet("Clear difference: wrong parameter or third process", ERR, mark=ERR), gap=.55)
        self.lines(t, [("the position of the minimum", g[0], p.dots([tm], [np.sqrt(N ** 2 / tm + K ** 2 * tm / 3)], AMBER, .1)), ("a first check", g[1]), ("differ clearly", g[2])])

    def p_mod_7(self, t):
        g = self.g = self.ledger((CX0, CX1, CY0, 2.3), head("First-order Gauss-Markov process"), eq(r"\dot b_g = -\frac{1}{T}\,b_g + \eta_g", size=50, color=AMBER), bullet("Restoring term: finite variance"), bullet("Two parameters: correlation time T and driving noise"), callout("Approximation of flicker noise, which has no state equation of finite order"), gap=.45)
        self.show([])
        self.lines(t, [("is flicker noise", g[4]), ("a first order Gauss", g[0], g[1]), ("a restoring term", g[2]), ("a correlation time", g[3])])

    def p_mod_8(self, t):
        tab = self.table(["ADIS16465, two gyro axes", "Value (Hu et al.)"], [["Bias instability", "3 °/h"], ["Correlation time", "106 s"], ["Status", "uncertain, needs tuning"]], dy=.95, size=28)
        self.show([tab.head])
        self.lines(t, [("three degrees per hour", tab.r[0]), ("one hundred and six", tab.r[1]), ("this choice is uncertain", tab.r[2])])

    def p_mod_9(self, t):
        tab = self.table(["Additional term", "Consequence"], [["Random detail of this record", "does not appear in the next one"], ["More parameters", "identification required"], ["More states in the filter", "computing time"]], dy=.95, size=27)
        k = self.mark("Smallest model that explains the data within their confidence interval", OKAY, y=-1.9)
        self.show([tab.head])
        self.lines(t, [("a part of the detail", tab.r[0]), ("adds parameters", tab.r[1]), ("every state in", tab.r[2]), ("the smallest model", k)])

    def p_mod_10(self, t):
        self.results(t, ("White noise and", "Standard model: white noise and bias random walk", CYAN), ("A Gauss Markov process", "Wide flat region: additional Gauss-Markov process", CYAN), ("The complexity is", "Complexity limited by the support of the data", AMBER), title="Structure of the model")

    # -- 3 discretisation ------------------------------------------------------------------------------------------------
    def p_disc_1(self, t):
        a, b = node("Continuous model", 3.8, 1.15, CYAN, "differential equations", at=(-4.6, 1.4)), node("Simulation", 3.8, 1.15, CYAN, "steps Δt", at=(4.6, 1.4))
        tab = self.table(["Part", "Discretisation"], [["Deterministic", "routine task"], ["Noise", "most frequent source of errors"]], (CX0, .1), dy=.85, size=27, colors={1: ERR})
        self.show([a])
        self.lines(t, [("works with discrete steps", b, link(a, b)), ("For the deterministic part", tab.head, tab.r[0]), ("For the noise", tab.r[1])])

    def p_disc_2(self, t):
        a, b = self.two(("Densities N, K", "Property of the sensor", "Independent of the program"), ("Standard deviation per sample", "Input of the random number generator", bullet("Depends on the step size", ERR, mark=ERR)))
        self.show([])
        self.lines(t, [("are densities", a[0]), ("properties of the sensor", a[1]), ("don't depend on", a[2]), ("A random number generator", b[0], b[1]), ("does depend on", b[2])])

    def p_disc_3(self, t):
        x = np.linspace(0, 1, 100, endpoint=False)
        rng = np.random.default_rng(12)
        a = Plot((CX0, -.4, -1.2, 2.6), (0, 1), (-4, 4), "Time, s", "1000 Hz, σ = 1", [0, .5, 1], [-4, 0, 4])
        b = Plot((.4, CX1, -1.2, 2.6), (0, 1), (-4, 4), "Time, s", "100 Hz, σ = 1", [0, .5, 1], [-4, 0, 4])
        e1, e2 = MathTex(r"\sigma(1\ \mathrm s) = \frac{\sigma}{\sqrt{1000}}", font_size=38, color=CYAN).move_to([-3.5, -1.75, 0]), MathTex(r"\sigma(1\ \mathrm s) = \frac{\sigma}{\sqrt{100}}", font_size=38, color=AMBER).move_to([3.6, -1.75, 0])
        k = self.mark("Same σ per sample: N differs by a factor √10 = 3.2.", ERR, y=-2.85)
        self.show([])
        self.lines(t, [("at one thousand hertz", a, a.line(np.linspace(0, 1, 1000, endpoint=False), np.clip(rng.standard_normal(1000), -3.9, 3.9), CYAN, sw=2)), ("at one hundred hertz", b, b.line(x, np.clip(rng.standard_normal(100), -3.9, 3.9), AMBER, sw=2.5)), ("one thousand independent", e1), ("only one hundred", e2), ("three point two", k)])

    def p_disc_4(self, t):
        tab = self.table(["Quantity per sample", "Scaling with the step size"], [["White noise of the rate", "required, rule in the lab"], ["Increment of the bias", "required, opposite direction"]], dy=1.0, size=28)
        self.tab = tab
        k = self.k = self.mark("Condition: the density remains constant.", AMBER, y=-1.4)
        self.show([tab.head])
        self.lines(t, [("The standard deviation of", tab.r[0]), ("the density remains", k), ("The increments of", tab.r[1])])

    def p_disc_5(self, t):
        t.at("The derivation has to", FadeOut(self.k), callout("Derivation from the continuous model (M&C §4.7), with the limit of each quantity for a step size approaching zero", AMBER, 26, head="Your report")(13.5).move_to([0, -1.6, 0]))

    def p_disc_6(self, t):
        tab = self.table(["Quantity", "Unit"], [["N", "rad / √s"], ["K", "rad / (s √s)"], ["Result per sample", "rad / s"]], dy=.9, size=29, colors={2: AMBER})
        self.show([tab.head])
        self.lines(t, [("radians per square root", tab.r[0]), ("the power of three", tab.r[1]), ("the result is a rate", tab.r[2]), ("Every other combination", self.mark("Only the correct power of the step size gives a rate.", OKAY, y=-1.7))])

    def p_disc_7(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.2), eq(r"0.0028\ \tfrac{^\circ}{\sqrt{\mathrm s}}\cdot\frac{\pi}{180} = 4.9\cdot10^{-5}\ \tfrac{\mathrm{rad}}{\sqrt{\mathrm s}}", size=50, color=AMBER, cap="Datasheet value in SI units"), callout("Value near 0.003, 57 times larger: the conversion from degrees to radians is missing.", ERR), gap=.8)
        self.show([])
        self.lines(t, [("four point nine", g[0]), ("about sixty times", g[1])])

    def p_disc_8(self, t):
        x = np.linspace(0, 60, 601)
        p = Plot((CX0, 1.0, CY0, 2.6), (0, 60), (-.07, .07), "Time, s", "Integrated angle, °", [0, 15, 30, 45, 60], [-.06, -.03, 0, .03, .06])
        w = VGroup(*[p.line(x[::5], np.concatenate([[0], a])[::5], DIM, sw=2) for a in ANG])
        s = N * np.sqrt(x)
        g = self.right(bullet("White noise only, 60 s, many runs"), eq(r"\sigma_\theta = N\sqrt{t}", size=44, color=AMBER, cap="Closed form"), eq(r"0.0028\cdot\sqrt{60} = 0.02^\circ", size=38), gap=.6)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("integrate it for", w, g[0]), ("must be N", g[1], p.line(x, s, AMBER), p.line(x, -s, AMBER)), ("zero point zero two", g[2])])

    def p_disc_9(self, t):
        self.results(t, ("N and K are", "N, K: independent of the step size", CYAN), ("the standard deviation per", "Standard deviation per sample: depends on the step size", AMBER), ("The implementation is", "Verification: units, magnitudes, integrated angle", OKAY), title="Discretisation of the noise")

    # -- 4 Monte Carlo -------------------------------------------------------------------------------------------------------
    def p_mc_1(self, t):
        self.p = p = self.allan()
        self.g = g = self.right(bullet("Model, one realisation", CYAN), bullet("Measurement (here: simulated)", AMBER, mark=AMBER), callout("18 min: factor 2.5", ERR), bullet("Few independent clusters: large random error"), gap=.55)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("a record of three", p.line(TAUS, RUNS[10], CYAN), g[0]), ("over the measured one", p.line(TAUS, RUNS[9], AMBER), g[1]), ("two point five", g[2])])

    def p_mc_2(self, t):
        t.at("only a few independent", self.g[3])

    def p_mc_3(self, t):
        p = self.allan()
        self.g = g = self.right(bullet("20 realisations, identical parameters", CYAN), bullet("Length and sampling rate of the measurement"), eq(r"1\ \mathrm s:\ \text{spread} < 3\,\%", size=36, color=OKAY), eq(r"18\ \mathrm{min}:\ \text{max/min} > 2", size=36, color=ERR), gap=.55)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("twenty independent", g[0], VGroup(*[p.line(TAUS, r, CYAN, sw=2) for r in RUNS])), ("the same length", g[1])])

    def p_mc_4(self, t):
        self.lines(t, [("the values at one", self.g[2]), ("At eighteen minutes", self.g[3])])

    def p_mc_5(self, t):
        p = self.allan()
        self.g = g = self.right(bullet("Envelope: 5th to 95th percentile", CYAN), bullet("Measured curve (here: simulated)", AMBER, mark=AMBER), callout("Is the measurement compatible with a realisation of this model?", AMBER), gap=.55)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("between the fifth", self.band(p, LO, HI), g[0]), ("the measured curve is drawn", p.line(TAUS, REAL, AMBER), g[1]), ("compatible with", g[2])])

    def p_mc_6(self, t):
        n = np.arange(2, 101)
        p = Plot((CX0, .4, CY0, 2.6), (0, 100), (0, 100), "Number of realisations n", "New value inside the range, %", [0, 20, 40, 60, 80, 100], [0, 25, 50, 75, 90, 100])
        g = self.ledger((1.0, CX1, CY0, 2.2), eq(r"P = \frac{n-1}{n+1}", size=48, cap="New value inside the range"), eq(r"n = 20:\ \tfrac{19}{21} = 90\,\%", size=42, color=AMBER), callout("Just sufficient for an envelope of 90 %"), gap=.6)
        self.show([p])
        self.lines(t, [("the probability that", p.line(n, 100 * (n - 1) / (n + 1), CYAN), g[0]), ("nineteen divided", g[1], p.dots([20], [100 * 19 / 21], AMBER, .1)), ("just large enough", g[2])])

    def p_mc_7(self, t):
        a, b = node("Measured record", 3.6, 1.0, AMBER, at=(-4.9, 1.9)), node("20 simulated records", 3.6, 1.0, CYAN, at=(-4.9, .3))
        c = node("Comparison", 3.0, 1.15, OKAY, at=(5.1, 1.1))
        f = node("Allan function", 3.6, 1.15, INK, "same code, same τ", at=(.1, 1.1))
        self.show([a, b])
        self.lines(t, [("with the same function", f, link(a, f, via=[(-2.4, 1.9), (-2.4, 1.1)]), link(b, f, via=[(-2.4, .3), (-2.4, 1.1)])), ("the comparison remains", c, link(f, c)), ("affects both sides", self.mark("A bias of the function affects both sides equally.", y=-1.7))])

    def p_mc_8(self, t):
        self.results(t, ("with the distribution of", "Comparison with the distribution of the model, not with one run", CYAN), ("twenty realisations", "20 realisations, envelope from the 5th to the 95th percentile", CYAN), ("the same processing", "Same processing for measurement and simulation", CYAN), title="Monte Carlo comparison")

    # -- 5 deviations ----------------------------------------------------------------------------------------------------------
    def case(self, lo, hi, items, y=None, gap=.55):
        p = self.allan()
        g = self.right(*items, gap=gap)
        self.show([p, self.simulated((.8, 2.55))])
        return p, g, self.band(p, lo, hi), p.line(TAUS, REAL if y is None else y, AMBER)

    def p_diag_1(self, t):
        p, self.g, b, c = self.case(LO, HI, [head("Case 1: inside the envelope", OKAY), bullet("10 % of the points outside on average"), bullet("Neighbouring points correlated: excursions in groups"), callout("Always in the centre: suspicious", AMBER)])
        t.at("the measured curve lies", b, c, self.g[0])

    def p_diag_2(self, t):
        self.lines(t, [("one point in ten", self.g[1]), ("are correlated", self.g[2]), ("always in the centre", self.g[3])])

    def p_diag_3(self, t):
        p, g, b, c = self.case(np.maximum(LOK, 1e-4), np.maximum(HIK, 1.1e-4), [head("Case 2: deviation at long τ", ERR), bullet("K too small or missing", ERR, mark=ERR), bullet("Model better than the reference by a factor > 2 at 18 min"), callout("The filter trusts an old bias estimate for too long.", AMBER)], MANY.mean(0))
        self.lines(t, [("rises at long", b, c, g[0]), ("K is too small", g[1]), ("more than a factor of two", g[2]), ("trust an old bias", g[3])])

    def p_diag_4(self, t):
        p, g, b, c = self.case(LO2, HI2, [head("Case 3: parallel shift on the left", ERR), bullet("N too large, here by a factor of 2", ERR, mark=ERR), callout("Almost 90 % of the points outside: reliable detection", OKAY)])
        self.lines(t, [("runs parallel", b, c, g[0]), ("Then N is too", g[1]), ("almost ninety percent", g[2])])

    def p_diag_5(self, t):
        tab = self.table(["Case", "Position of the deviation", "Points to"], [["2", "long cluster times", "K"], ["3", "parallel shift on the left", "N"], ["4", "very short cluster times", "setting of the sensor from Module 3"]], dy=.95, size=27, colors={2: AMBER})
        self.show([tab.head, tab.r[0], tab.r[1]])
        self.lines(t, [("very short cluster", tab.r[2]), ("the explanation belongs", self.mark("Explanation: part of your report, from your configuration record", AMBER, y=-1.9))])

    def p_diag_6(self, t):
        a = node("Curve inside the envelope?", 4.6, 1.05, CYAN, at=(-3.6, 1.8))
        b, c = node("Model accepted", 3.6, 1.05, OKAY, at=(3.8, 1.8)), node("Cause named in the report", 4.4, 1.05, AMBER, at=(-3.6, -.2))
        x = node("Adjust until it fits", 3.6, 1.05, ERR, "not permitted", at=(3.8, -.2))
        self.show([a])
        self.lines(t, [("may not be adjusted", x), ("Either the curve", b, link(a, b, "yes", OKAY)), ("names the cause", c, link(a, c, "no", AMBER, side=RIGHT)), ("An adjustment without", self.mark("Adjustment without a cause: a curve fit that hides an effect", ERR, y=-2.2))])

    def p_diag_7(self, t):
        tab = self.table(["Excursion at the same τ", "Points to"], [["in all three axes", "environment or processing"], ["in one axis", "mechanical element of this axis"]], dy=1.0, size=28)
        k = self.mark("Shared by the axes: temperature, supply, software", y=-1.4)
        self.show([tab.head])
        self.lines(t, [("share the temperature", k), ("in all axes", tab.r[0]), ("in one axis", tab.r[1])])

    def p_diag_8(self, t):
        c = self.chain(["Deviation", "Hypothesis", "Test", "Deviation disappears"], 1.6, h=1.15, gap=.7, colors={0: ERR, 3: OKAY})
        g = self.ledger((CX0, CX1, CY0, .2), head("Example: temperature"), bullet("Check of the temperature channel for this period"), bullet("Repetition in a stable environment"), callout("Same procedure as for an anomaly in a satellite test"), gap=.42)
        self.show([c[0]])
        self.lines(t, [("must be testable", c[1], c[2]), ("the temperature is suspected", g[0]), ("check the temperature", g[1]), ("repeat the measurement", g[2]), ("If the deviation disappears", c[3]), ("the same procedure", g[3])])

    def p_diag_9(self, t):
        self.results(t, ("A deviation at", "Long cluster times: K", CYAN), ("a parallel shift", "Parallel shift on the left: N", CYAN), ("short cluster times", "Short cluster times: configuration of the sensor", CYAN), ("Every remaining", "Every remaining excursion: testable cause", AMBER), title="Interpretation of deviations")

    # -- 6 limits -----------------------------------------------------------------------------------------------------------------
    def p_lim_1(self, t):
        self.tab = tab = self.table(["Effect", "At rest, constant temperature", "In flight"], [["White noise, bias random walk", "verified", "present"], ["Scale factor, misalignment", "invisible", "proportional to the rate"], ["Vibration of the motors", "absent", "more noise, shift of the bias"], ["Temperature", "constant", "changes"]], dy=.85, size=26, colors={0: OKAY})
        self.show([tab.head])
        t.at("at a constant temperature", tab.r[0])

    def p_lim_2(self, t):
        r = self.tab.r
        self.lines(t, [("Scale factor errors", r[1]), ("The vibration of", r[2]), ("the temperature changes", r[3])])

    def p_lim_3(self, t):
        x = np.linspace(0, 60, 121)
        p = Plot((CX0, 1.0, CY0, 2.6), (0, 60), (0, .5), "Time, s", "Attitude error during a slew of 90° in 60 s, °", [0, 15, 30, 45, 60], [0, .1, .2, .3, .4, .5])
        g = self.right(eq(r"0.5\,\%\cdot 90^\circ = 0.45^\circ", size=40, color=ERR, cap="Scale factor error (assumed)"), eq(r"N\sqrt{60\ \mathrm s} = 0.02^\circ", size=40, color=CYAN, cap="White noise, 1σ"), callout("Agile vehicle: the static noise is not the dominant term.", AMBER), gap=.6)
        self.show([p])
        self.lines(t, [("almost half a degree", g[0], p.line(x, .005 * 1.5 * x, ERR)), ("about twenty", g[1], p.line(x, N * np.sqrt(x), CYAN)), ("For an agile vehicle", g[2])])

    def p_lim_4(self, t):
        p = Plot((CX0, .4, CY0, 2.6), (0, 3), (0, 30), " ", "Noise variance, at rest = 1 (example)", [], [0, 5, 10, 15, 20, 25])
        def bar(x, a, b, c, s):
            q, r = p.at(x, a), p.at(x, b)
            return VGroup(Rectangle(width=1.3, height=r[1] - q[1], stroke_width=0, fill_color=c, fill_opacity=1).move_to((q + r) / 2), label(s, INK, 22).move_to(p.at(x, 0) + np.array([0, -.3, 0])))
        g = self.ledger((1.0, CX1, CY0, 2.2), bullet("Static model: lower limit of the error", CYAN), bullet("5 times the noise: 25 times the variance, additional part from the vehicle", ERR, mark=ERR), head("Investigation"), bullet("Damping of the board"), bullet("Balance of the propellers"), gap=.5)
        self.show([p])
        self.lines(t, [("the lower limit of", g[0], bar(.8, 0, 1, CYAN, "at rest")), ("five times larger", bar(2.1, 0, 1, CYAN, "in flight"), bar(2.1, 1, 25, ERR, " ")), ("comes from the vehicle", g[1]), ("the damping of", g[2], g[3]), ("the balance of", g[4])])

    def p_lim_5(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.2), head("Constant bias after power on"), bullet("Cancels in the Allan variance: not visible in this method", ERR, mark=ERR), eq(r"\left|b_0\right| \le 0.5\ \tfrac{^\circ}{\mathrm s}", size=48, color=AMBER, cap="Datasheet"), callout("Separate treatment: initial uncertainty of the bias state in the filter", OKAY), gap=.55)
        self.show([g[0]])
        self.lines(t, [("cancels in the Allan", g[1]), ("the initial uncertainty", g[3]), ("half a degree", g[2])])

    def p_lim_6(self, t):
        self.tab = tab = self.table(["Value", "Describes", "Use"], [["Datasheet", "typical value of the product", "plausibility"], ["Your measurement", "one device on one board", "filter"]], dy=1.0, size=27, colors={1: AMBER})
        self.k = self.mark("Difference: check the units first, then the conditions.", y=-1.2)
        self.show([tab.head])
        self.lines(t, [("first check the units", self.k), ("a typical value", tab.r[0]), ("one device on", tab.r[1])])

    def p_lim_7(self, t):
        t.at("a margin is added", self.mark("Flight project: documented margin for ageing and for the environment in orbit", AMBER, y=-2.3))

    def p_lim_8(self, t):
        self.results(t, ("The model is valid", "At rest", CYAN), ("in the temperature range", "In the temperature range of the test", CYAN), ("for cluster times", "For cluster times up to 1/10 of the record", CYAN), title="Validity of the model")

    # -- 7 transfer -------------------------------------------------------------------------------------------------------------------
    def p_qd_1(self, t):
        g = self.g = self.ledger((CX0, CX1, CY0, 2.3), eq(r"\mathbf x = \begin{bmatrix}\theta\\ b\end{bmatrix}", size=44, cap="State of a single axis"), eq(r"\dot\theta = \omega_\mathrm{meas} - b - \eta_v,\qquad \dot b = \eta_u", size=44, cap="Model"), gap=.4)
        self.show([])
        self.lines(t, [("the state has two", g[0]), ("The angle is propagated", g[1])])

    def p_qd_2(self, t):
        a, b = node("White noise", 2.8, .85, CYAN, at=(-5.3, -1.4)), node("Driving noise", 2.8, .85, C3, at=(-5.3, -2.7))
        c, d = node("Angle", 2.4, .85, at=(-.6, -1.4)), node("Bias", 2.4, .85, AMBER, at=(-.6, -2.7))
        self.n = (a, b, c, d)
        self.lines(t, [("The white noise enters", a, c, link(a, c)), ("the driving noise enters", b, d, link(b, d))])

    def p_qd_3(self, t):
        _, _, c, d = self.n
        k = callout("Same random contribution in both states: the matrix has correlated entries.", AMBER, 25)(5.6).move_to([3.9, -2.05, 0])
        self.lines(t, [("the bias is integrated", link(d, c, "∫", AMBER, side=RIGHT)), ("The same random contribution", k)])

    def p_qd_4(self, t):
        rows = ["System matrix", "Noise input", "Densities", "Step size"]
        a = [node(s, 3.0, .75, at=(-5.2, 2.1 - 1.05 * i)) for i, s in enumerate(rows)]
        m, q = node("Van Loan method", 3.6, 1.3, CYAN, "own function, Module 5", at=(.2, .55)), node("Discrete process noise", 3.8, 1.3, AMBER, "covariance matrix", at=(4.8, .55))
        bus = Line([-3.0, 2.1, 0], [-3.0, -1.05, 0], color=DIM, stroke_width=3)
        l = [Line(x.box.get_right(), [-3.0, x.get_y(), 0], color=DIM, stroke_width=3) for x in a]
        self.m, self.q = m, q
        self.show([])
        self.lines(t, [("the method of Charles", m), ("the system matrix", a[0], bus, l[0], link((-3.0, .55), m)), ("the noise input", a[1], l[1]), ("the densities and", a[2], l[2]), ("and the step size", a[3], l[3]), ("The output is", q, link(m, q))])

    def p_qd_5(self, t):
        h = node("Derivation by hand", 3.6, .9, OKAY, at=(.2, -1.9))
        e = MathTex(r"\text{relative error} \le 10^{-12}", font_size=36, color=OKAY).move_to([4.8, -2.55, 0])
        self.lines(t, [("solved by hand", h), ("they must agree", link(h, self.q, via=[(4.8, -1.9)], color=OKAY)), ("ten to the minus twelve", e)])

    def p_qd_6(self, t):
        a, b = self.two(("Independent verification", "Error in the function, e.g. a wrong transposition", "Does not appear in the derivation"), ("Closed form", "Dependence of each entry on the step size", "Terms that may be neglected on a small processor"))
        self.show([])
        self.lines(t, [("an independent verification", a[0]), ("An error in the function", a[1]), ("doesn't appear", a[2]), ("the closed form shows", b[0], b[1]), ("may be neglected", b[2])])

    def p_qd_7(self, t):
        a, b, c = node("Measurement", 3.2, 1.1, AMBER, "new sensor", at=(-5.0, 1.4)), node("Configuration file", 4.0, 1.1, CYAN, "N, K per axis, with units", at=(.2, 1.4)), node("Filter software", 3.2, 1.1, OKAY, "unchanged", at=(5.1, 1.4))
        k = self.mark("No sensor parameters in the source code", y=-.7)
        self.show([])
        self.lines(t, [("a configuration file", b), ("The filter reads", c, link(b, c)), ("aren't written into", k), ("If the sensor is", a, link(a, b))])

    def p_qd_8(self, t):
        self.results(t, ("N, K and the step", "Discrete process noise: determined by N, K and the step size", CYAN), ("The matrix has", "Matrix with correlated entries", CYAN), ("It's verified by", "Verification by an independent derivation", OKAY), ("the parameters are", "Transfer in a configuration file with units", CYAN), title="Transfer to the filter")

    # -- summary ------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.tab = tab = self.table(["Step", "Result", "Evidence"], [["Model", "white noise and random walk", "Allan deviation"], ["Discrete form", "scaled standard deviation per sample", "units, integrated angle"], ["Comparison", "20 realisations, envelope", "cause of each excursion"], ["Scope", "sensor at rest", "separate error budget"], ["Transfer", "discrete process noise", "derivation by hand"]], dy=.78, size=26)
        self.show([tab.head])
        t.at("The model consists", tab.r[0])

    def p_recap_2(self, t):
        self.lines(t, [("The densities are", self.tab.r[1]), ("with twenty realisations", self.tab.r[2])])

    def p_recap_3(self, t):
        self.lines(t, [("The scope is", self.tab.r[3]), ("additional items in", self.tab.r[4], self.mark("In addition: initial bias, scale factor, vibration, temperature", AMBER, y=-2.85, size=25))])

    def p_recap_4(self, t):
        c = self.chain(["Identify parameters", "Simulate many times", "Compare distributions"], 1.6, h=1.15, gap=1.0, colors={2: OKAY})
        g = self.ledger((CX0, CX1, CY0, .1), head("Other sensors and actuators of a satellite"), bullet("Magnetometer"), bullet("Reaction wheel"), bullet("Star tracker"), gap=.42)
        self.show([])
        self.lines(t, [("The parameters are identified", c[0]), ("is simulated many", c[1]), ("the distributions are", c[2]), ("the same steps", g[0]), ("a magnetometer", g[1]), ("a reaction wheel", g[2]), ("a star tracker", g[3])])

    def p_recap_5(self, t):
        self.g = g = self.ledger((-5.8, 5.8, CY0, 2.2), head("Lab in Module 5"), bullet("Effort: 4 to 6 hours"), bullet("Table of the units first"), bullet("Test with the integrated angle before any comparison"), callout("Next video: the filter on the microcontroller, port from Python to C, verification, processing time"), gap=.45)
        self.show([g[0]])
        self.lines(t, [("four to six", g[1]), ("a table of the units", g[2]), ("the integrated angle", g[3])])

    def p_recap_6(self, t):
        t.at("The next video", self.g[4])
