"""h01.L4 IMU logging and Allan deviation: the slides (script: L4_allan_deviation.script.md).

All curves are computed here: the analytic model, and simulated records with the noise density of the datasheet and an example
random walk. Nothing on the screen is a measurement. Sources: L4_allan_deviation.sources.md."""

from adcs_academy.lecture_hardware import *  # noqa: F403

N, K = N_GYRO, K_GYRO
TAUS = np.unique(np.geomspace(10, GYRO_T * GYRO_HZ / 10, 25).astype(int)) / GYRO_HZ
RNG = np.random.default_rng(5)
quiet_gyro(RNG)
VAL = adev(quiet_gyro(RNG), TAUS)
LOW = TAUS[VAL.argmin()]
_s = N * np.sqrt(GYRO_HZ) * RNG.standard_normal(int(GYRO_T * GYRO_HZ)) / 4                    # a quiet gyroscope with one spike
_s[40000] += 10.
SPIKE = adev(_s, TAUS[:-6])
MANY = [adev(quiet_gyro(np.random.default_rng(100 + i)), TAUS) for i in range(12)]
# the numbers that the voice says
assert abs(np.interp(100, TAUS, VAL) - N / 10) < 3e-5 and 230 < LOW < 270 and round(VAL.min(), 4) == .0003 and .05 / VAL.min() > 100
assert .3 < (1000 / 3) ** .05 - 1 < .36 and round(N * 60, 2) == .17 and round(N * np.sqrt(600), 2) == .07 and round(N * np.sqrt(600) * 60) == 4
assert abs(np.polyfit(np.log10(TAUS[:-6]), np.log10(SPIKE), 1)[0] + .5) < .03
assert round(100 / np.sqrt(2 * 9)) == 24 and 100 / np.sqrt(2 * 2) == 50 and 180 / 10 == 18
SPREAD = [np.std([m[np.abs(TAUS - x).argmin()] for m in MANY]) / np.mean([m[np.abs(TAUS - x).argmin()] for m in MANY]) for x in (60, 1080)]
assert SPREAD[0] < .05 and SPREAD[1] > .15, SPREAD

_f = 1000.                                                                                      # white noise behind a 42 Hz low pass
_a = np.exp(-2 * np.pi * 42 / _f)
_w = np.random.default_rng(4).standard_normal(400000) * N * np.sqrt(_f)
_k = (1 - _a) * _a ** np.arange(200)
FT = np.unique(np.geomspace(1, 2000, 24).astype(int)) / _f
FILT = adev(np.convolve(_w, _k, "valid"), FT, _f)
assert np.interp(.1, FT, FILT) / (N / np.sqrt(.1)) > .9 and FILT[0] < .5 * N / np.sqrt(FT[0])


def arw(tau):
    return N / np.sqrt(tau)


def rrw(tau):
    return K * np.sqrt(np.asarray(tau) / 3)


TMIN = np.sqrt(3) * N / K
assert round(TMIN / 60) == 4 and round(3 * TMIN / 60) == 12 and round(30 * TMIN / 3600) == 2 and abs(rrw(3 * TMIN) ** 2 / arw(3 * TMIN) ** 2 - 9) < 1e-9
assert abs(np.sqrt(2 * N * K / np.sqrt(3)) - np.hypot(arw(TMIN), rrw(TMIN))) < 1e-9


class Lecture(HardwareProLecture):

    def mark(self, s, color=CYAN, y=-2.6, size=26):
        return callout(s, color, size)(13.5).move_to([0, y, 0])

    def allan(self, box=(CX0, 1.0, CY0, 2.6), xr=(0, 4), yr=(-4, -2), xt=(0, 1, 2, 3, 4), yt=(-4, -3, -2)):
        return Plot(box, xr, yr, "Cluster time τ, s", "Allan deviation, °/s", xt, yt, logx=True, logy=True)

    def record(self, y, box=(CX0, 1.0, CY0, 2.6), color=CYAN, yr=(-.02, .02), yt=(-.02, -.01, 0, .01, .02), yname="Rate, °/s"):
        p = Plot(box, (0, 3), yr, "Time, h", yname, [0, 1, 2, 3], yt)
        return p, p.line(np.linspace(0, 3, len(y)), y, color, sw=2.5)

    # -- introduction ----------------------------------------------------------------------------------------
    def p_open_1(self, t):
        p = self.allan((.6, CX1, -2.6, 2.4))
        r = self.cover(4, VGroup(p, p.line(TAUS, VAL, CYAN)), "Log at rest, 1 to 3 h", "Noise parameters")
        self.lines(t, [("recorded at rest", r[0]), ("its noise parameters", r[1])])

    def p_open_2(self, t):
        a, b = node("Allan deviation", 3.6, 1.15, CYAN, "Module 4", at=(-4.8, 1.4)), node("Attitude filter", 3.6, 1.15, AMBER, "Module 6", at=(4.8, 1.4))
        l = link(a, b, "two numbers per axis")
        tab = self.table(["Parameter", "Datasheet"], [["Density of the white noise", "typical value"], ["Strength of the bias drift", "often not specified"]], (CX0, .1), dy=.85, size=26, colors={1: ERR})
        self.show([a])
        self.lines(t, [("The attitude filter", b, l), ("the density of", tab.head, tab.r[0]), ("the strength of", tab.r[1])])

    def p_open_3(self, t):
        tab = self.table(["Published example", "Balloon-borne telescope payload"], [["Duration of the flight", "3 to 4 h"], ["Test", "at rest on an optical table"], ["Identification", "slope of the Allan deviation"]], dy=.95, size=27)
        self.show([])
        self.lines(t, [("A published example", tab.head), ("three to four hours", tab.r[0]), ("on an optical table", tab.r[1]), ("from the slope", tab.r[2])])

    def p_open_4(self, t):
        a, b = self.two(("Assumed", "Variance, standard deviation, white noise", "Complete logs with time stamps"), ("In this video", "Simulated gyroscope, noise density of the datasheet", "Analysis software: not shown, part of the lab"))
        self.show([a[0]])
        self.lines(t, [("know variance", a[1]), ("complete logs", a[2]), ("a simulated gyroscope", b[0], b[1]), ("The analysis software", b[2])])

    def p_open_5(self, t):
        self.sections_(t, "the definition of", "the noise processes", "the extraction of", "the validation of", "the design of", "typical artefacts", "the confidence of")

    def p_open_6(self, t):
        self.objectives(t, ("explain what", "Explain what the Allan deviation measures"), ("assign the slopes", "Assign the slopes to noise processes"), ("convert the parameters", "Convert the parameters into datasheet units"), ("plan a static", "Plan a static measurement"), ("state how reliable", "State the confidence of the result"))

    # -- 1 definition ----------------------------------------------------------------------------------------------
    def p_def_1(self, t):
        rng = np.random.default_rng(1)
        y = .004 * rng.standard_normal(400)
        p, c = self.record(y)
        g = self.ledger((1.6, CX1, CY0, 2.2), eq(r"\bar\omega = \frac{1}{n}\sum\omega_k", size=36, cap="Mean"), eq(r"s^2 = \frac{1}{n-1}\sum(\omega_k-\bar\omega)^2", size=36, cap="Variance"), callout("Complete for white noise only", AMBER), gap=.5)
        self.show([p, c, self.simulated((.8, 2.55))])
        self.lines(t, [("the mean and", g[0], p.line([0, 3], [0, 0], AMBER)), ("the standard deviation of a log", g[1], *[p.line([0, 3], [s * .004] * 2, AMBER, dash=True) for s in (-1, 1)]), ("a complete description", g[2])])

    def p_def_2(self, t):
        rng = np.random.default_rng(2)
        x = np.linspace(0, 3, 400)
        d = .007 * np.cos(1.05 * x)
        y = d + .0025 * rng.standard_normal(400)
        p, c = self.record(y)
        m = [p.line([k, k + 1], [y[(x >= k) & (x <= k + 1)].mean()] * 2, AMBER, sw=7) for k in range(3)]
        g = self.ledger((1.6, CX1, CY0, 2.2), head("Slow change of the bias"), bullet("The mean depends on the interval", ERR, mark=ERR), bullet("The standard deviation depends on the length of the log", ERR, mark=ERR), callout("Not a property of the sensor", AMBER), gap=.5)
        self.show([p, c, self.simulated((.8, 2.55))])
        self.lines(t, [("The bias changes slowly", g[0]), ("the mean of the first", m[0], g[1]), ("the second one", *m[1:]), ("depends on the length", g[2]), ("not a property", g[3])])

    def p_def_3(self, t):
        tab = self.table(["Statistic", "Compares", "With drift"], [["Standard deviation", "sample and mean of the whole record", "does not converge"], ["Allan deviation (1966)", "averages over neighbouring intervals", "converges"]], dy=1.05, size=26, colors={0: DIM, 1: CYAN})
        self.show([tab.head])
        self.lines(t, [("David Allan proposed", tab.r[1]), ("the mean of the whole", tab.r[0])])

    def p_def_4(self, t):
        rng = np.random.default_rng(1)
        y = np.array([.3, -.15, .1, .45, .2, -.2])
        x0, w, yc = -5.4, 1.8, 1.45
        x = np.linspace(x0, -x0 - 1e-6, 420)
        s = VMobject(color=CYAN, stroke_width=2.5).set_points_as_corners([[a, yc + 1.3 * y[int((a - x0) / w)] + .17 * n, 0] for a, n in zip(x, rng.standard_normal(420))])
        g = VGroup(*[Line([x0 + w * k, .35, 0], [x0 + w * k, 2.35, 0], color=FAINT, stroke_width=3) for k in range(7)])
        d = VGroup(Line([x0, .2, 0], [x0 + w, .2, 0], color=INK, stroke_width=4), MathTex(r"\tau", font_size=38).move_to([x0 + w / 2, -.03, 0]))
        m = VGroup(*[Line([x0 + w * k + .06, yc + 1.3 * v, 0], [x0 + w * (k + 1) - .06, yc + 1.3 * v, 0], color=AMBER, stroke_width=7) for k, v in enumerate(y)])
        e = self.ledger((CX0, CX1, CY0, -.55), eq(r"\sigma^2(\tau) = \frac12\left\langle\left(\bar\omega_{k+1} - \bar\omega_k\right)^2\right\rangle", size=48, color=AMBER, cap="Allan variance"), bullet("Its square root is the Allan deviation"), gap=.4)
        self.show([s])
        self.lines(t, [("Divide the record", g, d), ("Average the angular", m), ("take the differences", e[0]), ("its square root", e[1])])

    def p_def_5(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.2), head("Independent averages with equal variance"), eq(r"\mathrm{Var}\left(\bar\omega_{k+1}-\bar\omega_k\right) = 2\,\mathrm{Var}\left(\bar\omega\right)", size=46), eq(r"\sigma^2(\tau) = \tfrac12\cdot 2\,\mathrm{Var}(\bar\omega) = \mathrm{Var}(\bar\omega)", size=46, color=AMBER), callout("White noise: Allan deviation = standard deviation of the cluster average"), gap=.55)
        self.show([])
        self.lines(t, [("two averages are independent", g[0]), ("twice as large", g[1]), ("the factor corrects", g[2]), ("For white noise", g[3])])

    def p_def_6(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.2), head("Constant bias b"), eq(r"\left(\bar\omega_{k+1}+b\right) - \left(\bar\omega_k+b\right) = \bar\omega_{k+1} - \bar\omega_k", size=46), callout("The Allan deviation contains no information about the initial bias.", AMBER), bullet("Separate specification of the initial bias"), bullet("Estimation in the filter"), gap=.5)
        self.show([g[0]])
        self.lines(t, [("contained in both", g[1]), ("says nothing about", g[2]), ("specified separately", g[3]), ("has to estimate it", g[4])])

    def p_def_7(self, t):
        self.p = p = self.allan()
        g = self.ledger((1.6, CX1, CY0, 2.2), bullet("Many cluster times, from one sampling interval to a fraction of the record"), bullet("Logarithmic axes"), callout("Point at τ: change of the average from one interval to the next", AMBER), gap=.5)
        i = np.abs(TAUS - 100).argmin()
        self.show([p])
        self.lines(t, [("for many values", g[0], p.dots(TAUS, VAL, CYAN, .06)), ("with logarithmic axes", g[1], p.line(TAUS, VAL, CYAN), self.simulated((.8, 2.55))), ("Each point states", g[2], p.dots(TAUS[i:i + 1], VAL[i:i + 1], AMBER, .11))])

    def p_def_8(self, t):
        self.results(t, ("half the mean squared", "Half the mean squared difference of consecutive cluster averages", CYAN), ("It converges in", "Converges in the presence of a drift", CYAN), ("a constant bias cancels", "Constant bias cancels", CYAN), ("it separates processes", "Separates processes with different time scales", CYAN), title="Allan variance")

    # -- 2 processes ----------------------------------------------------------------------------------------------------
    def rows(self):
        return [["White noise", "−1/2"], ["Bias instability", "0"], ["Rate random walk", "+1/2"]]

    def p_proc_1(self, t):
        self.p = p = self.allan()
        self.tab = tab = self.table(["Process", "Slope"], self.rows(), (1.6, 2.4), width=5.15, dy=.76, size=25)
        self.x = np.geomspace(1, 1e4, 60)
        self.show([p])
        t.at("Three of them", tab.head)

    def p_proc_2(self, t):
        p, x = self.p, self.x
        self.e1 = MathTex(r"\sigma = \frac{N}{\sqrt{\tau}}", font_size=40, color=CYAN).move_to([1.6, -1.3, 0], aligned_edge=LEFT)
        self.lines(t, [("white noise of the angular", self.tab.r[0]), ("the noise density, divided", self.e1), ("a straight line", p.line(x[x < 780], arw(x[x < 780]), CYAN))])

    def p_proc_3(self, t):
        self.v = g = VGroup(MathTex(r"\mathrm{Var}(\theta) = N^2\,\tau", font_size=36), MathTex(r"\mathrm{Var}(\bar\omega) = \frac{N^2\tau}{\tau^2} = \frac{N^2}{\tau}", font_size=36, color=AMBER)).arrange(DOWN, buff=.3, aligned_edge=LEFT).move_to([1.6, .1, 0], aligned_edge=LEFT)
        self.lines(t, [("has the variance", g[0]), ("Its variance is", g[1])])

    def p_proc_4(self, t):
        n = label("N = 0.0028 °/s/√Hz", CYAN, 23).move_to([3.7, -1.3, 0], aligned_edge=LEFT)
        d = self.p.dots([1, 100], arw(np.array([1, 100])), AMBER, .09)
        self.tg = VGroup(self.p.tag("0.0028", 1, .0028, AMBER, UP + RIGHT), self.p.tag("0.00028", 100, .00028, AMBER, UP + RIGHT))
        self.d = d
        self.lines(t, [("two point eight", FadeOut(self.v), n), ("ten times smaller", d, self.tg)])
        self.n1 = n

    def p_proc_5(self, t):
        k = callout("White noise only: any accuracy by averaging. Not a real sensor", AMBER, 24)(5.15).move_to([1.6, -2.55, 0], aligned_edge=LEFT)
        self.k = k
        t.at("any accuracy", k)

    def p_proc_6(self, t):
        p, x = self.p, self.x
        self.e2 = MathTex(r"\sigma = K\sqrt{\frac{\tau}{3}}", font_size=40, color=AMBER).move_to([4.4, -1.3, 0], aligned_edge=LEFT)
        self.lines(t, [("the rate random walk", FadeOut(self.k), FadeOut(self.n1), FadeOut(self.tg), FadeOut(self.d), self.tab.r[2]), ("The Allan deviation increases", self.e2, p.line(x[x > 80], rrw(x[x > 80]), AMBER))])

    def p_proc_7(self, t):
        p = self.p
        self.fl = VGroup(p.line([30, 2000], [6e-4] * 2, C3, dash=True), p.tag("bias instability (schematic)", 250, 6e-4, C3, UP))
        self.k = callout("Flicker noise in the electronics, power density 1/f", C3, 24)(5.15).move_to([1.6, -2.6, 0], aligned_edge=LEFT)
        self.lines(t, [("a flat region", self.fl), ("the bias instability", self.tab.r[1]), ("flicker noise in", self.k)])

    def p_proc_8(self, t):
        p, x = self.p, self.x
        k = MathTex(r"\sigma^2 = \sigma_N^2 + \sigma_B^2 + \sigma_K^2", font_size=38).move_to([1.6, -2.6, 0], aligned_edge=LEFT)
        c = p.line(x, np.sqrt(arw(x) ** 2 + rrw(x) ** 2), INK, sw=5)
        self.lines(t, [("The variances of", FadeOut(self.k), k), ("the root of the sum", FadeOut(self.fl), c, p.tag("sum of N and K", 1500, 1.15e-3, INK, ORIGIN))])

    def p_proc_9(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.2), eq(r"\sigma^2(\tau) = \frac{N^2}{\tau} + \frac{K^2\tau}{3}", size=46), eq(r"\frac{d\sigma^2}{d\tau} = -\frac{N^2}{\tau^2} + \frac{K^2}{3} = 0", size=46), eq(r"\tau_\mathrm{min} = \sqrt3\,\frac{N}{K},\qquad \sigma_\mathrm{min} = \sqrt{\frac{2NK}{\sqrt3}}", size=46, color=AMBER), callout("Consistency check for fitted values of N and K", OKAY), gap=.4)
        self.show([])
        self.lines(t, [("the two outer processes", g[0]), ("is set to zero", g[1]), ("The minimum then lies", g[2]), ("a consistency check", g[3])])

    def p_proc_10(self, t):
        p = self.allan()
        g = self.ledger((1.6, CX1, CY0, 2.2), head("Minimum of the simulated example"), eq(r"\tau \approx 4\ \mathrm{min},\quad \sigma \approx 0.0003\ \tfrac{^\circ}{\mathrm s}", size=36, color=AMBER), bullet("Best averaging time for the bias at rest"), callout("A longer average makes the estimate worse.", ERR), gap=.55)
        i = VAL.argmin()
        self.show([p, p.line(TAUS, VAL, CYAN), self.simulated((.8, 2.55))])
        self.lines(t, [("at about four minutes", g[0], g[1], p.dots([LOW], [VAL[i]], AMBER, .11)), ("the bias of this gyroscope", g[2]), ("A longer one", g[3])])

    def p_proc_11(self, t):
        tab = self.table(["Process", "Slope", "Allan deviation"], [["White noise", "−1/2", "N/√τ"], ["Bias instability", "0", "0.664 B"], ["Rate random walk", "+1/2", "K √(τ/3)"]], dy=.95, size=28)
        self.show([tab.head])
        self.lines(t, [("White noise has", tab.r[0]), ("bias instability a slope", tab.r[1]), ("rate random walk", tab.r[2]), ("The minimum is", self.mark("Minimum: best bias estimate that averaging can provide", AMBER, y=-1.9))])

    # -- 3 parameters --------------------------------------------------------------------------------------------------------
    def p_read_1(self, t):
        self.p = p = self.allan()
        self.g = g = self.ledger((1.6, CX1, CY0, 2.2), eq(r"N = \sigma_{-1/2}(1\ \mathrm s)", size=40, color=CYAN, cap="Angle random walk"), eq(r"K = \sigma_{+1/2}(3\ \mathrm s)", size=40, color=AMBER, cap="Rate random walk"), eq(r"B = \frac{\sigma_\mathrm{min}}{0.664}", size=40, color=C3, cap="Bias instability"), callout("Requires a flat region", C3, 24), gap=.4)
        x = np.geomspace(1, 40, 20)
        self.show([p, p.line(TAUS, VAL, DIM, sw=5), self.simulated((.8, 2.55))])
        self.lines(t, [("the symbol N", g[0]), ("exactly minus one half", p.line(x, arw(x), CYAN, sw=5)), ("at one second", p.dots([1], [N], CYAN, .1))])

    def p_read_2(self, t):
        p = self.p
        i = TAUS > 400
        k = np.exp(np.mean(np.log(VAL[i] * np.sqrt(3 / TAUS[i]))))                                 # fit with the slope +1/2 on the right side
        x = np.geomspace(60, 3000, 30)
        self.kl = p.line(x, k * np.sqrt(x / 3), AMBER, sw=5)
        self.lines(t, [("the symbol K", self.g[1]), ("exactly plus one half", self.kl)])

    def p_read_3(self, t):
        p = self.p
        n = VGroup(callout("K is an extrapolation, not a point of the measured curve.", AMBER, 25)(5.15)).move_to([1.6, -.9, 0], aligned_edge=LEFT)
        assert rrw(3.) == K
        self.n = n
        self.lines(t, [("an extrapolation", n)])

    def p_read_4(self, t):
        g = self.ledger((CX0, -.2, CY0, 2.2), head("Free slope: error of the extrapolation"), eq(r"\left(\frac{1000\ \mathrm s}{3\ \mathrm s}\right)^{0.05} = 1.34", size=46, color=ERR), callout("Slope error 0.05: K changes by one third.", ERR), gap=.55)
        d = np.linspace(0, .1, 40)
        p = Plot((.6, CX1, CY0, 2.6), (0, .1), (0, 90), "Error of the slope", "Error of K, %", [0, .025, .05, .075, .1], [0, 30, 60, 90])
        self.show([g[0]])
        self.lines(t, [("the slope is prescribed", p), ("multiplied by the distance", p.line(d, 100 * ((1000 / 3) ** d - 1), CYAN)), ("zero point zero five", g[1], p.dots([.05], [100 * ((1000 / 3) ** .05 - 1)], ERR, .1)), ("changes K by", g[2])])

    def p_read_5(self, t):
        p = self.allan()
        x = np.geomspace(1, 1e4, 60)
        B = 9e-4
        with_b, no_b = np.sqrt(arw(x) ** 2 + rrw(x) ** 2 + (.664 * B) ** 2), np.sqrt(arw(x) ** 2 + rrw(x) ** 2)
        g = self.ledger((1.6, CX1, CY0, 2.2), eq(r"B = \frac{\sigma_\mathrm{min}}{0.664}", size=42, color=C3, cap="Bias instability"), bullet("Flat region: B is identified", OKAY, mark=OKAY), bullet("Intersection of two lines: B is not identified", ERR, mark=ERR), gap=.6)
        self.show([p])
        self.lines(t, [("divided by zero point", g[0]), ("has a flat region", g[1], p.line(x, with_b, OKAY)), ("the intersection of", g[2], p.line(x, no_b, ERR))])

    def p_read_6(self, t):
        self.tab = tab = self.table(["Parameter", "SI", "Datasheet"], [["Angle random walk N", "rad/s/√Hz", "°/√h"], ["Bias instability B", "rad/s", "°/h"], ["Rate random walk K", "rad/s/√s", "rarely specified"]], dy=.75, size=26)
        self.show([])
        self.lines(t, [("The calculation uses", tab.head), ("The angle random walk", tab.r[0]), ("the bias instability in", tab.r[1])])

    def p_read_7(self, t):
        self.g = g = self.ledger((CX0, CX1, CY0, -1.0), eq(r"0.0028\ \tfrac{^\circ}{\mathrm s\,\sqrt{\mathrm{Hz}}} = 0.0028\ \tfrac{^\circ}{\sqrt{\mathrm s}}\cdot 60\ \tfrac{\sqrt{\mathrm s}}{\sqrt{\mathrm h}} = 0.17\ \tfrac{^\circ}{\sqrt{\mathrm h}}", size=42, color=AMBER, cap="Conversion for the white noise"), gap=.4)
        self.lines(t, [("the square root is sixty", g[0])])

    def p_read_8(self, t):
        x = np.linspace(0, 60, 80)
        self.p = p = Plot((CX0, .4, CY0, 2.6), (0, 60), (0, .2), "Integration time, min", "Standard deviation of the angle, °", [0, 10, 20, 30, 40, 50, 60], [0, .05, .1, .15, .2])
        self.g = g = self.ledger((1.0, CX1, CY0, 2.2), eq(r"\sigma_\theta = N\sqrt t", size=44, cap="Integrated white noise"), eq(r"1\ \mathrm h:\ 0.17^\circ", size=38), eq(r"10\ \mathrm{min}:\ 0.07^\circ = 4'", size=38, color=AMBER), bullet("Error of the bias in addition, usually larger", ERR, mark=ERR), gap=.5)
        self.show([p])
        self.lines(t, [("for one hour", p.line(x, N * np.sqrt(60 * x), CYAN), g[0]), ("zero point one seven", g[1]), ("After ten minutes", g[2], p.dots([10], [N * np.sqrt(600)], AMBER, .1))])

    def p_read_9(self, t):
        k = label("Outage of the star tracker", AMBER, 23).move_to(self.p.at(31, .02))
        self.lines(t, [("an outage of the star", k, self.p.line([10, 10], [0, N * np.sqrt(600)], AMBER, dash=True)), ("The error of the bias", self.g[3])])

    def p_read_10(self, t):
        self.results(t, ("a prescribed slope", "Lines with a prescribed slope, fitted in their valid range", CYAN), ("N is read", "N at 1 s, K at 3 s, B from a flat minimum", CYAN), ("in SI units", "Values in SI units and in datasheet units", CYAN), title="Extraction of the parameters")

    # -- 4 validation ----------------------------------------------------------------------------------------------------------
    def p_val_1(self, t):
        c = self.chain([("Synthetic data", "known parameters"), ("Allan function", "own implementation"), ("Comparison", "result known")], 1.5, h=1.2, gap=1.2, colors={1: CYAN, 2: OKAY})
        k = self.mark("Real data: the correct result is not known.", AMBER, y=-.9)
        self.show([])
        self.lines(t, [("your own implementation", c[1]), ("With real data", k), ("With synthetic data", c[0], c[2])])

    def p_val_2(self, t):
        rng = np.random.default_rng(9)
        w = rng.standard_normal(300)
        r = np.cumsum(rng.standard_normal(300))
        B = ((CX0, -.4, -1.3, 2.6), (.4, CX1, -1.3, 2.6))
        a = Plot(B[0], (0, 3), (-4, 4), "Time, h", "White noise, σ = 1", [0, 1, 2, 3], [-4, -2, 0, 2, 4])
        b = Plot(B[1], (0, 3), (-30, 30), "Time, h", "Random walk", [0, 1, 2, 3], [-30, 0, 30])
        r = np.clip(r - r[0], -29, 29)
        x = np.linspace(0, 3, 300)
        k = self.mark("Length and sampling rate of the planned measurement", y=-2.4)
        self.show([])
        self.lines(t, [("The first one is", a, a.line(x, w, CYAN, sw=2)), ("The second one is", b, b.line(x, r, AMBER, sw=2.5)), ("the length and", k)])

    def p_val_3(self, t):
        self.tab = tab = self.table(["Criterion", "Limit"], [["Fitted slope", "± 0.05"], ["Recovered parameters", "± 5 %"]], (CX0, 2.35), width=5.9, dy=.9, size=26)
        self.show([tab.head])
        self.lines(t, [("The fitted slope", tab.r[0]), ("the recovered parameters", tab.r[1])])

    def p_val_4(self, t):
        p = self.allan((.6, CX1, CY0, 2.6), (0, 3), (-4, -2), (0, 1, 2, 3))
        x = np.geomspace(1, 780, 20)
        g = self.ledger((CX0, -.2, CY0, -.35), head("Scaling errors: only a shift", ERR, 25), bullet("Forgotten factor 1/2", size=24), bullet("Density and σ of one sample", size=24), bullet("No square root: slope −1, no shift", AMBER, 24, mark=AMBER), gap=.26)
        self.lines(t, [("A correct slope", p, p.line(x, arw(x), OKAY), p.tag("correct", 30, 7e-4, OKAY, UP + RIGHT)), ("an error in the scaling", g[0], p.line(x[x < 390], arw(x[x < 390]) / np.sqrt(2), ERR, dash=True), p.tag("scaling error", 1.6, 1.6e-4, ERR, RIGHT)), ("a forgotten factor", g[1]), ("a wrong relation", g[2]), ("A forgotten square root", g[3])])

    def p_val_5(self, t):
        a, b, c = node("Own function", 3.4, 1.05, CYAN, at=(-4.6, 2.0)), node("Library", 3.4, 1.05, at=(-4.6, .4)), node("Agreement", 3.2, 1.05, OKAY, "strong evidence", at=(2.0, 1.2))
        self.show([a])
        self.lines(t, [("Established libraries", b), ("Two independent implementations", c, link(a, c, via=[(-1.0, 2.0), (-1.0, 1.2)]), link(b, c, via=[(-1.0, .4), (-1.0, 1.2)])), ("not as a replacement", self.mark("Library: cross-check, no replacement", y=-1.2))])

    def p_val_6(self, t):
        def bars(y, xs, col):
            return VGroup(*[Rectangle(width=1.9, height=.26, stroke_color=col, stroke_width=2, fill_color=PANEL, fill_opacity=1).move_to([x + .95, y - .32 * i * (len(xs) > 6), 0]) for i, x in enumerate(xs)])
        n = label("Clusters at the end of the previous one", DIM, 24).move_to([CX0, 2.35, 0], aligned_edge=LEFT)
        a = bars(1.85, [-6.2 + 1.96 * i for i in range(6)], DIM)
        m = label("Overlapping: a cluster starts at every sample", CYAN, 24).move_to([CX0, 1.1, 0], aligned_edge=LEFT)
        b = bars(.55, [-6.2 + .5 * i for i in range(8)], CYAN)
        k = self.mark("Review of the lab: what does this change, and what does it not change?", AMBER, y=-2.7)
        self.show([])
        self.lines(t, [("overlapping clusters", m), ("at every sample", b), ("at the end of", n, a), ("The review of", k)])

    def p_val_7(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.2), eq(r"3\ \mathrm h\cdot 1\ \mathrm{kHz} = 10.8\cdot 10^6\ \text{samples per axis}", size=42), eq(r"\theta_j = \Delta t\sum_{i\le j}\omega_i", size=42, cap="Integrated signal (angle)"), eq(r"\bar\omega = \frac{\theta_{j+m}-\theta_j}{m\,\Delta t}", size=44, color=AMBER, cap="Average over m samples: two values"), gap=.5)
        self.show([])
        self.lines(t, [("ten point eight million", g[0]), ("the integrated signal", g[1]), ("only two values", g[2])])

    def p_val_8(self, t):
        self.results(t, ("with white noise", "White noise and random walk of known strength", CYAN), ("The criteria are", "Criteria: slope and magnitude", CYAN), ("The tests stay", "Tests in the repository, repeated after every change", OKAY), title="Validation")

    # -- 5 measurement ------------------------------------------------------------------------------------------------------------
    def p_setup_1(self, t):
        self.tab = tab = self.table(["Item", "Requirement"], [["Surface", "heavy, no vibration, not combustible"], ["Location", "away from fans, doors and foot traffic"], ["Supply", "USB only, battery disconnected"], ["Warm-up", "≥ 15 min after power on"], ["Channels", "rates and chip temperature"], ["Duration", "1 h required, 3 h recommended"]], dy=.7, size=26)
        self.show([tab.head])
        self.lines(t, [("on a heavy surface", tab.r[0]), ("away from fans", tab.r[1])])

    def p_setup_2(self, t):
        t.at("The supply is", self.tab.r[2])

    def p_setup_3(self, t):
        t.at("at least fifteen minutes", self.tab.r[3])

    def p_setup_4(self, t):
        g = self.ledger((CX0, -.2, CY0, 2.2), eq(r"0.005\ \tfrac{^\circ/\mathrm s}{\mathrm K}\cdot 10\ \mathrm K = 0.05\ \tfrac{^\circ}{\mathrm s}", size=40, color=ERR, cap="Change of the bias (typical value)"), eq(r"\sigma_\mathrm{min} \approx 0.0003\ \tfrac{^\circ}{\mathrm s}", size=40, color=CYAN, cap="Minimum of the example curve"), callout("Factor > 100: without the warm-up, the log contains the temperature.", AMBER), gap=.55)
        x = np.linspace(0, 45, 90)
        y = np.exp(-x / 6)
        p = Plot((.6, CX1, CY0, 2.6), (0, 45), (0, .055), "Time after power on, min", "Bias relative to the warm state, °/s", [0, 15, 30, 45], [0, .01, .02, .03, .04, .05])
        self.show([])
        self.lines(t, [("The size of", p), ("warms up by ten", g[0], p.line(x, .05 * y, ERR), self.simulated((CX1 - .1, .9), "assumed time constant 6 min")), ("The minimum of", g[1]), ("Without the warm-up", g[2], p.line([15, 15], [0, .036], OKAY, dash=True))])

    def p_setup_5(self, t):
        self.show([self.tab.head, *self.tab.r[:4]])
        self.lines(t, [("a thermometer on", self.tab.r[4]), ("a thermal cause", self.mark("Slow change: thermal cause can be confirmed or excluded", OKAY, y=-2.95, size=25))])

    def p_setup_6(self, t):
        p = self.allan()
        x = np.geomspace(1, 1e4, 60)
        a, b = [Rectangle(width=p.at(v[1], 1e-3)[0] - p.at(v[0], 1e-3)[0], height=p.y1 - p.y0, stroke_width=0, fill_color=c, fill_opacity=.16).move_to([(p.at(v[1], 1e-3)[0] + p.at(v[0], 1e-3)[0]) / 2, (p.y0 + p.y1) / 2, 0]) for v, c in (((1, 60), CYAN), ((600, 1e4), AMBER))]
        g = self.ledger((1.6, CX1, CY0, 2.2), bullet("White noise: log of minutes", CYAN), bullet("Rate random walk: log of hours", AMBER, mark=AMBER), callout("1 h required, 3 h recommended"), gap=.55)
        self.show([p, p.line(x, np.sqrt(arw(x) ** 2 + rrw(x) ** 2), INK)])
        self.lines(t, [("For the white noise", a, g[0]), ("The rate random walk", b, g[1]), ("The lab requires", g[2])])

    def p_setup_7(self, t):
        p = self.allan()
        x = np.geomspace(1, 1e4, 60)
        q = 3 * TMIN
        g = self.ledger((1.6, CX1, CY0, 2.2), eq(r"\frac{\sigma_K^2}{\sigma_N^2} = \left(\frac{\tau}{\tau_\mathrm{min}}\right)^2 = 9", size=40, cap="Ratio of the variances"), eq(r"\tau = 3\cdot 4\ \mathrm{min} = 12\ \mathrm{min}", size=38, color=AMBER), callout("Limit 1/10 of the record: log ≥ 2 h", OKAY), gap=.55)
        self.show([p, p.line(x, np.sqrt(arw(x) ** 2 + rrw(x) ** 2), CYAN)])
        self.lines(t, [("At three times", p.dots([TMIN, q], [np.hypot(arw(v), rrw(v)) for v in (TMIN, q)], AMBER, .1)), ("nine times larger", g[0], p.line(x[x > 90], rrw(x[x > 90]), AMBER, dash=True)), ("twelve minutes", g[1]), ("at least two hours", g[2])])

    def p_setup_8(self, t):
        tab = self.table(["Check before the analysis", "Criterion"], [["Missing sequence numbers", "≤ 1 in 1000"], ["Gaps", "listed with their time"], ["Interpolation across a gap", "only with documentation"]], dy=.95, size=27)
        self.show([tab.head])
        self.lines(t, [("the missing sequence", tab.r[0]), ("each gap is listed", tab.r[1]), ("An interpolation across", tab.r[2])])

    def p_setup_9(self, t):
        tab = self.table(["Lab", "Qualification campaign"], [["Warm-up", "thermal chamber"], ["Heavy table", "seismic block"]], (CX0, 2.35), width=8.5, dy=.8, size=26)
        k = callout("Setup, environment, configuration of the unit, deviations from the plan", CYAN, 26, head="Content of the test report")(13.5).move_to([0, -1.5, 0])
        self.show([tab.head])
        self.lines(t, [("A thermal chamber", tab.r[0]), ("a seismic block", tab.r[1]), ("The test report", k)])

    def p_setup_10(self, t):
        self.results(t, ("a stable surface", "Stable surface, supply over USB", CYAN), ("fifteen minutes", "15 minutes of warm-up, temperature channel", CYAN), ("three hours of data", "3 hours of data", CYAN), ("The completeness of", "Completeness checked before any computation", AMBER), title="Measurement")

    # -- 6 artefacts ----------------------------------------------------------------------------------------------------------------
    def p_art_1(self, t):
        g = self.ledger((CX0, CX1, CY0, 2.0), callout("Compact statistic: different causes can give the same curve", AMBER), head("Two cases from Greenhall (1987)"), bullet("Single spike in the angular rate"), bullet("Linear drift of the angular rate"), gap=.45)
        self.show([])
        self.lines(t, [("compact statistic", g[0]), ("lists several cases", g[1]), ("Two of them are", g[2], g[3])])

    def p_art_2(self, t):
        x = np.linspace(0, 3, 300)
        y = np.zeros(300)
        y[111] = 1
        a = Plot((CX0, -.4, -1.3, 2.6), (0, 3), (0, 1.1), "Time, h", "Rate (scaled)", [0, 1, 2, 3], [0, 1])
        b = Plot((.4, CX1, -1.3, 2.6), (0, 3), (0, 1.1), "Time, h", "Angle (scaled)", [0, 1, 2, 3], [0, 1])
        k = self.mark("Allan deviation: slope −1/2, identical to white noise", ERR, y=-2.4)
        self.show([])
        self.lines(t, [("a single spike", a, a.line(x, y, ERR)), ("it's a step", b, b.line(x, np.cumsum(y), ERR)), ("a slope of minus one", k)])

    def p_art_3(self, t):
        p = self.allan(yr=(-4, -1), yt=(-4, -3, -2, -1))
        q = SPIKE[0] * np.sqrt(TAUS[0])
        x = np.geomspace(1, 1000, 10)
        self.g = g = self.ledger((1.6, CX1, CY0, 2.2), head("Quiet gyroscope, one spike in 3 h"), bullet("Straight line, plausible value of N", ERR, mark=ERR), bullet("N describes the spike, not the sensor", ERR, mark=ERR), callout("Not detectable in the curve: plot the rate over the whole record first.", OKAY), gap=.5)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("one large spike", g[0], p.dots(TAUS[:-6], SPIKE, ERR, .06)), ("a straight line", p.line(x, q / np.sqrt(x), DIM, dash=True), g[1]), ("This value describes", g[2])])

    def p_art_4(self, t):
        t.at("The paper recommends", self.g[3])

    def p_art_5(self, t):
        p = self.allan()
        D = 2e-6
        x = np.geomspace(1, 1e4, 60)
        th = np.sqrt(arw(x) ** 2 + (D * x) ** 2 / 2)
        s = x[(x > 400) & (x < 5000)]
        self.g = g = self.ledger((1.6, CX1, CY0, 2.2), eq(r"\omega = R\,t\ \Rightarrow\ \sigma = \frac{R\,\tau}{\sqrt2}", size=38, cap="Linear drift of the rate"), bullet("Slope +1, not a random process", AMBER, mark=AMBER), callout("No line with the slope +1/2 in this range", ERR), gap=.5)
        self.show([p])
        self.lines(t, [("a linear drift", p.line(x, th, CYAN)), ("a slope of plus one at", g[0], g[1], p.line(s, D * s / np.sqrt(2) * 1.35, AMBER, dash=True), p.tag("+1", 1500, 3.2e-3, AMBER, LEFT)), ("must therefore not", g[2])])

    def p_art_6(self, t):
        tab = self.table(["Treatment of a trend", ""], [["Repeat in a more stable environment", "legitimate"], ["Remove with the measured temperature, documented", "legitimate"], ["Remove without a physical reason", "not legitimate"]], dy=.95, size=27, colors={0: OKAY, 1: OKAY, 2: ERR})
        k = self.mark("The random walk itself looks like a trend.", AMBER, y=-1.9)
        self.show([tab.head])
        self.lines(t, [("the measurement is repeated", tab.r[0]), ("the trend is removed", tab.r[1]), ("without a physical reason", tab.r[2]), ("the random walk itself", k)])

    def p_art_7(self, t):
        self.p = p = Plot((CX0, 1.0, CY0, 2.6), (-3, .3), (-2.7, -.9), "Cluster time τ, s", "Allan deviation, °/s", [-3, -2, -1, 0], [-2, -1], logx=True, logy=True)
        self.g = g = self.ledger((1.6, CX1, CY0, 2.2), bullet("Curve below the line of the white noise", ERR, mark=ERR), bullet("Low pass: consecutive samples are not independent"), callout("Example, 42 Hz: fit for N from about 0.1 s", OKAY), bullet("Report the range of each fit"), gap=.5)
        x = np.geomspace(1.2e-3, 2, 30)
        self.show([p, p.line(x, arw(x), DIM, dash=True), self.simulated((.8, 2.55))])
        self.lines(t, [("the curve lies below", p.line(FT, FILT, CYAN), g[0]), ("The reason is", g[1])])

    def p_art_8(self, t):
        self.lines(t, [("about one tenth", self.g[2], self.p.line([.1, .1], [10 ** -2.7, 10 ** -.95], OKAY, dash=True)), ("The report has to", self.g[3])])

    def p_art_9(self, t):
        self.results(t, ("A spike looks", "Spike: looks like white noise", ERR), ("a linear drift", "Linear drift: slope +1", ERR), ("the filter on the chip", "Filter on the chip: bend at short cluster times", ERR), ("The raw data and", "Raw data and temperature first", OKAY), title="Artefacts")

    # -- 7 confidence ----------------------------------------------------------------------------------------------------------------
    def p_conf_1(self, t):
        p = self.p = self.allan()
        n = GYRO_T / TAUS
        e = 1 / np.sqrt(2 * (n - 1))
        self.band = VMobject(stroke_width=0, fill_color=CYAN, fill_opacity=.25).set_points_as_corners([*p.at(TAUS, VAL * (1 + e)), *p.at(TAUS, VAL / (1 + e))[::-1]])
        self.g = self.ledger((1.6, CX1, CY0, 2.2), bullet("Short τ: millions of differences", OKAY, mark=OKAY), bullet("Long τ: only a few clusters", ERR, mark=ERR), eq(r"\frac{\delta\sigma}{\sigma} \approx \frac{1}{\sqrt{2\,(n-1)}}", size=42, color=AMBER, cap="Relative error, n clusters"), callout("Not for n < 4 (Greenhall)", ERR, 24), gap=.42)
        self.show([p, p.line(TAUS, VAL, CYAN), self.simulated((.8, 2.55))])
        self.lines(t, [("millions of differences", self.g[0]), ("only a few clusters", self.g[1])])

    def p_conf_2(self, t):
        self.lines(t, [("one divided by", self.g[2], self.band), ("fewer than four", self.g[3])])

    def p_conf_3(self, t):
        n = np.arange(2, 41)
        self.p = p = Plot((CX0, .4, CY0, 2.6), (0, 40), (0, 75), "Number of clusters n", "Relative error, %", [0, 10, 20, 30, 40], [0, 25, 50, 75])
        e = lambda m: 100 / np.sqrt(2 * (m - 1))
        self.g = g = self.ledger((1.0, CX1, CY0, 2.2), eq(r"n = 10:\ 24\,\%", size=42, color=OKAY), eq(r"n = 3:\ 50\,\%", size=42, color=ERR), callout("n = 3: the error bar has no meaning.", ERR), callout("Limit: τ ≤ 1/10 of the record. 3 h: 18 min", AMBER), gap=.5)
        self.show([p, p.line(n[1:], e(n[1:]), CYAN)])
        self.lines(t, [("With ten clusters", g[0], p.dots([10], [e(10)], OKAY, .1)), ("With three clusters", g[1], p.dots([3], [e(3)], ERR, .1)), ("has no meaning", g[2])])

    def p_conf_4(self, t):
        self.lines(t, [("one tenth of", self.p.line([10, 10], [0, 75], AMBER, dash=True)), ("eighteen minutes", self.g[3])])

    def p_conf_5(self, t):
        self.p = p = self.allan()
        self.cs = VGroup(*[p.line(TAUS, m, CYAN, sw=2) for m in MANY])
        self.g = g = self.ledger((1.6, CX1, CY0, 2.2), head("12 records of 3 h, identical parameters"), bullet("60 s: practically identical", OKAY, mark=OKAY), bullet("18 min: large differences", ERR, mark=ERR), callout("A wave on the right side is not a feature of the sensor.", AMBER), gap=.5)
        self.show([p, self.simulated((.8, 2.55))])
        self.lines(t, [("twelve records", self.cs, g[0]), ("Up to one minute", g[1], p.line([60, 60], [1.2e-4, 8e-3], OKAY, dash=True)), ("At eighteen minutes", g[2], p.line([1080, 1080], [1.2e-4, 8e-3], ERR, dash=True)), ("A wave on", g[3])])

    def p_conf_6(self, t):
        p = self.allan()
        x = np.geomspace(1, 600, 40)
        y = np.sqrt(arw(x) ** 2 + (K / 3) ** 2 * x / 3)
        Ku = y[-1] / np.sqrt(600 / 3)
        z = np.geomspace(60, 1e4, 20)
        self.g = g = self.ledger((1.6, CX1, CY0, 2.2), head("No visible slope +1/2"), bullet("K cannot be determined", ERR, mark=ERR), eq(r"K \le \sigma(\tau_\mathrm{max})\sqrt{\frac{3}{\tau_\mathrm{max}}}", size=40, color=AMBER, cap="Upper bound"), callout("Conservative for the filter design", OKAY), gap=.5)
        self.show([p, p.line(x, y, CYAN), g[0]])
        self.lines(t, [("K can't be determined", g[1]), ("an upper bound", g[2]), ("a line through", p.line(z, Ku * np.sqrt(z / 3), AMBER, dash=True), p.dots(x[-1:], y[-1:], AMBER, .1))])

    def p_conf_7(self, t):
        t.at("it's conservative", self.g[3])

    def p_conf_8(self, t):
        self.results(t, ("The uncertainty increases", "Uncertainty increases with the cluster time", CYAN), ("up to one tenth", "Evaluation up to 1/10 of the record, with error bars", CYAN), ("If the slope of", "Slope +1/2 not visible: upper bound for K", AMBER), title="Confidence")

    # -- summary ------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.tab = tab = self.table(["Process", "Slope", "Parameter"], [["White noise", "−1/2", "N, line at 1 s"], ["Bias instability", "0", "B, flat minimum / 0.664"], ["Rate random walk", "+1/2", "K, line at 3 s"]], dy=.8, size=26)
        self.par = [tab.r[i][2] for i in range(3)] + [tab.head[2]]
        for i in range(3):
            tab.r[i].remove(self.par[i])
        tab.head.remove(self.par[3])
        self.show([tab.head])
        self.lines(t, [("the white noise", tab.r[0]), ("the bias instability", tab.r[1]), ("the rate random walk", tab.r[2])])

    def p_recap_2(self, t):
        t.at("The parameters N", *self.par)
        t.at("They're valid only", self.mark("Valid only with fit range, temperature record and error bars", AMBER, y=-1.25))

    def p_recap_3(self, t):
        c = self.chain(["Validated software", "Planned measurement", "Check of the raw data", "Curve"], -2.5, h=.95, gap=.6, size=22)
        self.lines(t, [("The validated software", c[0]), ("the planned measurement", c[1]), ("the check of", c[2]), ("only then the curve", c[3])])

    def p_recap_4(self, t):
        self.g = g = self.ledger((-5.8, 5.8, CY0, 2.2), head("Lab in Module 4"), bullet("Effort: 5 to 8 hours, mostly recording"), bullet("Synthetic tests first"), callout("Next video: simulation model of the gyroscope, discretisation, comparison with the measurement"), gap=.5)
        self.show([g[0]])
        self.lines(t, [("five to eight", g[1]), ("the synthetic tests", g[2])])

    def p_recap_5(self, t):
        t.at("The next video", self.g[3])
