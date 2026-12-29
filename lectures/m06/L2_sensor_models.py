"""m06.L2 Sensor models and Allan variance: the pictures (script: L2_sensor_models.script.md).

Not shown, because they are exercises of the course: the scatter of one sample and of one bias step as a function of the sampling interval,
the Allan variance of white noise and of a random walk, the place where the rate random walk is read, the numerical value of the rate random
walk of the example, the reading of a tilted accelerometer at rest, and the answers of "Check yourself"."""

from functools import lru_cache

from manim import DoubleArrow, Square

from adcs_academy.lecture_pro import *  # noqa: F403

HOUR = 3600.0
MEMS = dict(n=0.15, k=1.0, b=0.3)                                                 # °/√h, density of the bias noise in ° and h, °/h
FOG = dict(n=0.01, k=0.02, b=0.02)
START, LIMIT = 0.003, 0.02                                                        # °


def budget(g, minutes, steps=2000):
    """Standard deviations of the four parts of the angle error; the last one is summed in small steps, no formula on purpose."""
    t = np.asarray(minutes, float) / 60
    u = (np.arange(steps) + .5) / steps
    walk = np.array([g["k"] * np.sqrt(np.sum((x - u * x) ** 2) * x / steps) for x in np.atleast_1d(t)]).reshape(t.shape)
    parts = [START * np.ones_like(t), g["n"] * np.sqrt(t), g["b"] * t, walk]
    return parts, np.sqrt(sum(p ** 2 for p in parts))


def recording(r, hours=10, dt=0.1, g=MEMS):
    m, d = int(hours * HOUR / dt), dt / HOUR
    return np.cumsum(g["k"] * np.sqrt(d) * r.standard_normal(m)) + g["n"] / np.sqrt(d) * r.standard_normal(m)


def allan(y, sizes):
    c, out = np.concatenate([[0.0], np.cumsum(y)]), []
    for m in sizes:
        a = (c[m:] - c[:-m]) / m
        out.append(np.sqrt(np.mean((a[m:] - a[:-m]) ** 2) / 2))
    return np.array(out)


SIZES = np.unique(np.round(np.logspace(0, np.log10(72000), 46)).astype(int))


@lru_cache
def curves(n=12):
    r = np.random.default_rng(12)
    return np.array([allan(recording(r), SIZES) for _ in range(n)])


@lru_cache
def scatter(n=200):
    r = np.random.default_rng(3)
    a = np.array([allan(recording(r), (10, 10000, 36000)) for _ in range(n)])
    return 100 * a.std(0) / np.sqrt((a ** 2).mean(0))


@lru_cache
def failure(name, runs=20000, dt=1.0, seconds=600, ref=None, clean=False, seed=4, keep=False):
    """Angle error after a failure of the star tracker with the discrete gyro model. ref: fixed scatter that belongs to this interval."""
    g, r, d = {"MEMS": MEMS, "FOG": FOG}[name], np.random.default_rng(seed), dt / HOUR
    bias = 0.0 if clean else g["b"] * r.standard_normal(runs)
    angle = np.zeros(runs) if clean else START * r.standard_normal(runs)
    s, out = g["n"] / np.sqrt((ref or dt) / HOUR), [angle.copy()]
    for _ in range(int(round(seconds / dt))):
        angle = angle + (bias + s * r.standard_normal(runs)) * d
        if not clean:
            bias = bias + g["k"] * np.sqrt(d) * r.standard_normal(runs)
        if keep:
            out.append(angle.copy())
    return np.array(out) if keep else angle.std()


PICK = int(np.argmin([abs(np.log(np.interp(900, SIZES * .1, y) / .42)) + abs(np.log(SIZES[y.argmin()] * .1 / 900)) for y in curves()]))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 6   Nonlinear and attitude estimation   |   Lecture 2", CYAN, 24), para("Sensor models and Allan variance", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Sensor model", "measurement and error", CYAN, -4.6), ("Parameters", "laboratory, Allan variance", AMBER, 0), ("Selection", "error budget", OKAY, 4.6))]
        self.show([head])
        t.at("A filter needs an equation", b[0])
        t.at("how their parameters are", link(b[0], b[1]), b[1])
        t.at("how they decide on", link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", callout("Covariances Q and R known", CYAN, 28, head="Assumption of the filter")), ("Data sheets use different", callout("Different units, errors that aren't noise", AMBER, 28, head="Data sheets")), ("With wrong parameters", callout("Wrong gain, calculated accuracy without meaning", ERR, 28, head="Wrong parameters"))), gap=0.7)

    def p_open_3(self, t):
        X = lambda m: -4.4 + m * .165                                                               # noqa: E731
        bar = lambda a, b, y, c: Rectangle(width=X(b) - X(a), height=.5, color=c, stroke_width=3, fill_color=c, fill_opacity=.3).move_to([(X(a) + X(b)) / 2, y, 0])      # noqa: E731
        led = self.ledger(self.TX, callout("Up to 10 min", ERR, 28, head="Failure"), callout("0.02° per axis, 1 σ", AMBER, 28, head="Limit for the attitude error"), callout("Micromechanical or fibre optic", CYAN, 28, head="Two gyros"), gap=0.6)
        self.show([label("Star tracker", INK, 24).move_to([-6.65, 1.3, 0], aligned_edge=LEFT), bar(0, 12, 1.3, OKAY), bar(22, 34, 1.3, OKAY), label("Gyro", INK, 24).move_to([-6.65, .2, 0], aligned_edge=LEFT), bar(0, 34, .2, CYAN), arrow2([X(0), -.7, 0], [X(34.5), -.7, 0], DIM, 3), label("time", DIM, 22).move_to([X(32.5), -1.05, 0])])
        t.at("When the Sun or", DoubleArrow([X(12), 1.3, 0], [X(22), 1.3, 0], color=ERR, buff=0, stroke_width=4, tip_length=.2), label("no data", ERR, 22).move_to([X(17), 1.75, 0]), led[0])
        t.at("During this time", led[1])
        t.at("Two gyros are", led[2])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumed", CYAN, 27, weight="BOLD"), bullet("White noise"), bullet("Spectral density"), bullet("Random walk"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Your tasks on paper", CYAN, 27, weight="BOLD"), bullet("Scatter of a single gyro sample"), bullet("Allan variance of the two noise processes"))
        self.show([a[0], a[1]])
        t.at("its spectral density", a[2])
        t.at("the random walk from", a[3])
        t.at("The scatter of a", b[0], b[1])
        t.at("the Allan variance of", b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We start with the role", "with the model of", "the noise densities", "the discrete simulation", "the Allan variance", "Section six treats", "section seven the", "The last section"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("write the measurement", bullet("Write the measurement model of a gyro and of a vector sensor", size=28)), ("convert the units", bullet("Convert the units of data sheets", size=28)), ("verify a sensor", bullet("Verify a sensor simulation", size=28)), ("read an Allan", bullet("Read an Allan deviation plot", size=28)), ("predict the attitude", bullet("Predict the attitude error during a failure of the star tracker", size=28))), self.WIDE, 0.42)

    # -- 1 role ---------------------------------------------------------------------------------------------------------------
    def p_role_1(self, t):
        self.steps(t, (("", eq(r"\mathbf z = \mathbf h(\mathbf x) + \text{error}", size=62, color=AMBER, cap="Sensor model")), ("The first is a", callout("Ideal measurement: mounting matrix, reference direction", CYAN, 28, head="Function h")), ("The second part describes", callout("Real minus ideal measurement", ERR, 28, head="Error"))), gap=0.7)

    def p_role_2(self, t):
        tab = self._table(["Error", "Behaviour", "Averaging"], [["Noise", "changes from sample to sample", "helps"], ["Bias", "constant or slowly variable", "no effect"], ["Scale factor, misalignment", "grows with the quantity", "no effect"], ["Time stamp", "acts only during a rotation", "no effect"]], align="lll", size=27, dy=1.0, width=13.0, colors={0: OKAY, 1: AMBER, 2: AMBER, 3: ERR}, at=(-6.5, 2.0))
        self.show([tab.head])
        t.at("Noise changes from", tab.r[0])
        t.at("A bias is constant", tab.r[1])
        t.at("Scale factor errors and", tab.r[2])
        t.at("A delay of the", tab.r[3])

    def p_role_3(self, t):
        tab = self._table(["Error", "Treatment"], [["Noise", "covariance Q or R"], ["Observable bias", "additional state of the filter"], ["Scale factor, misalignment", "calibration"], ["Time stamp", "correction in the software"]], align="ll", size=28, dy=.9, width=12.4, colors={0: OKAY, 1: AMBER, 2: AMBER, 3: ERR}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("Noise is described by", tab.r[0])
        t.at("A bias that can", tab.r[1])
        t.at("Scale factors and misalignments", tab.r[2])
        t.at("the time stamp is", tab.r[3])
        t.at("If a bias is described", callout("Bias described as noise: overconfident filter", ERR, 28)(12.4).move_to([0, -2.65, 0]))

    def p_role_4(self, t):
        n = [node(s, 3.6, 1.2, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("Gyro", "measured rate", AMBER, -4.7, 1.3), ("Prediction", "replaces the dynamics", CYAN, 0, 1.3), ("Star tracker", "attitude", AMBER, -4.7, -.8), ("Update", "corrects attitude and bias", CYAN, 0, -.8), ("Estimate", "attitude, bias", OKAY, 4.7, -.8))]
        self.show([n[2], link(n[2], n[3], "R", CYAN), n[3], link(n[3], n[4]), n[4]])
        t.at("They use it in", n[0], link(n[0], n[1]), n[1], link(n[1], n[3]))
        t.at("It determines the process", callout("Process noise Q", AMBER, 28, head="Noise of the gyro")(12.4).move_to([0, -2.5, 0]))

    def p_role_5(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -1.4, 2.0), label("Model in the simulation", CYAN, 27, weight="BOLD"), bullet("All known effects"), bullet("Also those that the filter can't estimate"))
        b = self.ledger((R_[0], R_[1], -1.4, 2.0), label("Model in the filter", CYAN, 27, weight="BOLD"), bullet("Simpler"), bullet("Only observable and relevant effects"))
        self.show([a[0]])
        t.at("contains all known effects", a[1], a[2])
        t.at("The model in the filter", b[0], b[1], b[2])
        t.at("If both were identical", callout("Identical models: no test of effects that aren't modelled", ERR, 28)(12.8).move_to([0, -2.2, 0]))

    def p_role_6(self, t):
        self.steps(t, (("", callout("Ideal measurement and description of the error", CYAN, 29)), ("Noise belongs in", callout("Noise: covariance, bias: state, scale factor: calibration", AMBER, 29)), ("The gyro usually replaces", callout("Gyro noise becomes process noise", OKAY, 29))), self.KEY, 0.7)

    # -- 2 gyro ---------------------------------------------------------------------------------------------------------------
    def p_gyro_1(self, t):
        tab = self._table(["Principle", "Measured effect"], [["Mechanical", "spinning mass"], ["Optical", "light in opposite directions on a closed path"], ["Vibrating", "Coriolis force on an oscillating structure"]], align="ll", size=28, dy=1.0, width=12.8, colors={}, at=(-6.4, 2.0))
        self.show([tab.head])
        t.at("Mechanical gyros use", tab.r[0])
        t.at("Optical gyros compare", tab.r[1])
        t.at("Vibrating gyros measure", tab.r[2])
        t.at("micromechanical gyros belong", callout("Micromechanical gyros (MEMS): vibrating gyros", CYAN, 28)(12.8).move_to([0, -2.4, 0]))

    def p_gyro_2(self, t):
        tab = self._table(["Type", "Accuracy, typical"], [["Ring laser gyro", "0.001 °/h"], ["Fibre optic gyro", "0.1 °/h"], ["Micromechanical gyro", "lower, but cheap, light, little power"]], align="ll", size=28, dy=1.1, width=12.8, colors={0: OKAY, 1: CYAN, 2: AMBER}, at=(-6.4, 1.9))
        self.show([tab.head])
        t.at("for ring laser gyros", tab.r[0])
        t.at("for fibre optic gyros", tab.r[1])
        t.at("Micromechanical gyros are", tab.r[2])

    def p_gyro_3(self, t):
        self.steps(t, (("", eq(r"\omega = \omega^{\text{true}} + \beta + \eta_v", size=68, color=AMBER, cap="One axis")), ("The bias is the", callout("Mean output at rest in inertial space", CYAN, 28, head="Bias β")), ("The noise is denoted", callout("White noise of the rate", CYAN, 28, head="Noise η"))), gap=0.7)

    def p_gyro_4(self, t):
        self.steps(t, (("", eq(r"\dot\beta = \eta_u", size=62, color=AMBER, cap="The bias is a random walk")), ("the density sigma v", eq(r"E[\eta_v(t)\,\eta_v(s)] = \sigma_v^2\,\delta(t-s)", size=46, cap="Rate noise")), ("the density sigma u", eq(r"E[\eta_u(t)\,\eta_u(s)] = \sigma_u^2\,\delta(t-s)", size=46, cap="Bias noise")), ("The two noise processes", callout("Independent of each other and on the three axes", CYAN, 28))), gap=0.5)

    def p_gyro_5(self, t):
        assert round(np.degrees(2 * np.sin(np.radians(15)) * 1e-3), 2) == .03
        self.steps(t, (("", eq(r"\boldsymbol\omega = (\mathbf I + \mathbf S)\,\boldsymbol\omega^{\text{true}} + \boldsymbol\beta + \boldsymbol\eta_v", size=54, color=AMBER, cap="S: scale factors and misalignments")), ("A scale factor error", callout("0.001 × 30° = 0.03°", ERR, 28, head="Scale factor, slew of 30°")), ("A misalignment of", callout("1 mrad: also 0.03°, about another axis", ERR, 28, head="Misalignment"))), gap=0.65)

    def p_gyro_6(self, t):
        w = np.degrees(7.292115e-5) * HOUR
        assert round(w) == 15 and round(w * np.sin(np.radians(50)), 1) == 11.5
        o, R = np.array([-3.4, -.4, 0]), 2.0
        n = np.array([np.cos(np.radians(50)), np.sin(np.radians(50)), 0])
        led = self.ledger(self.TX, callout("15 °/h", CYAN, 28, head="Rotation of the Earth"), callout("11.5 °/h", AMBER, 28, head="Vertical axis, latitude 50°"), callout("Subtract it before the evaluation", ERR, 28), gap=0.6)
        self.show([Circle(radius=R, color=FAINT, stroke_width=4).move_to(o), Line(o - [R, 0, 0], o + [R, 0, 0], color=FAINT, stroke_width=3), label("equator", DIM, 21).move_to(o + [-1.1, -.25, 0])])
        t.at("measures the rotation of", arrow2(o, o + np.array([0, 2.75, 0]), CYAN, 5), led[0])
        t.at("At a latitude of", Line(o, o + R * n, color=DIM, stroke_width=3), arrow2(o + R * n, o + (R + 1.0) * n, AMBER, 5), label("50°", DIM, 22).move_to(o + [.75, .35, 0]), led[1])
        t.at("This is a large", led[2])

    def p_gyro_7(self, t):
        self.steps(t, (("", label("Not contained in the model", CYAN, 28, weight="BOLD")), ("Many sensors also show", bullet("Flicker noise, between white noise and random walk", size=28)), ("The drift of a", bullet("Real drift is bounded, a random walk isn't", size=28)), ("the bias depends on", bullet("Dependence of the bias on the temperature", size=28)), ("These effects are covered", callout("Larger noise parameters or calibration", OKAY, 28, head="Treatment"))), gap=0.5)

    def p_gyro_8(self, t):
        self.steps(t, (("", eq(r"\omega = \omega^{\text{true}} + \beta + \eta_v, \qquad \dot\beta = \eta_u", size=54, color=AMBER)), ("Two densities, sigma v", callout("Two densities per axis", CYAN, 29)), ("For large slews", callout("Large slews: scale factors and misalignments", AMBER, 29))), self.KEY, 0.7)

    # -- 3 densities ----------------------------------------------------------------------------------------------------------
    def p_dens_1(self, t):
        self.steps(t, (("", callout("Not the standard deviation of the measured rate", ERR, 28, head="Density of the rate noise")), ("Continuous white noise has", callout("No correlation in time, infinite variance", CYAN, 28, head="Continuous white noise")), ("A finite value results", callout("Average over an interval, integral over time", OKAY, 28, head="Finite variance"))), gap=0.7)

    def p_dens_2(self, t):
        a = failure("MEMS", runs=30, dt=5.0, clean=True, keep=True, seed=9)
        m, u = np.arange(len(a)) * 5 / 60, np.linspace(0, 10, 100)
        s = MEMS["n"] * np.sqrt(u / 60)
        p = Plot(self.FIG, (0, 10), (-.2, .2), "Time, min", "Error of the angle, °", [0, 2, 4, 6, 8, 10], [-.2, -.1, 0, .1, .2])
        led = self.ledger(self.TXT, callout("Variance ∝ time", CYAN, 28), eq(r"\sigma_\theta = \sigma_v\,\sqrt{t}", size=50, color=AMBER, cap="Angle error"), callout("Angle random walk (ARW)", AMBER, 27, head="Name"), gap=0.6)
        self.show([p])
        t.at("The variance of the angle", led[0])
        t.at("its standard deviation grows", led[1])
        t.at("The first parameter is", led[2])
        t.at("The picture shows simulated", VGroup(*[p.line(m, v, CYAN, 2) for v in np.clip(a.T, -.2, .2)]), p.line(u, s, AMBER, 5), p.line(u, -s, AMBER, 5), p.tag("± 1 σ", 1.6, .09, AMBER))

    def p_dens_3(self, t):
        self.steps(t, (("", eq(r"[\sigma_v] = \frac{^\circ}{\sqrt{\text{h}}} \quad \text{or} \quad \frac{\text{rad}}{\sqrt{\text{s}}}", size=56, color=AMBER, cap="Unit")), ("The micromechanical gyro has", callout("0.15 °/√h", CYAN, 28, head="Micromechanical gyro")), ("After one hour", callout("σ = 0.15° from this noise", CYAN, 28, head="After one hour"))), gap=0.7)

    def p_dens_4(self, t):
        assert round(.15 * 60, 6) == 9 and round(.6 / 60, 6) == .01
        tab = self._table(["Gyro", "°/√h", "(°/h)/√Hz"], [["Micromechanical", "0.15", "9"], ["Fibre optic", "0.01", "0.6"]], align="lrr", size=30, dy=1.05, width=12.4, colors={0: AMBER, 1: CYAN}, at=(-6.2, 2.0))
        c = lambda r, *j: VGroup(*[r[k] for k in j])                                               # noqa: E731
        self.show([tab.head, c(tab.r[0], 0, 1), tab.r[0][3:], c(tab.r[1], 0), tab.r[1][3:]])
        t.at("Because one hour has", eq(r"\sqrt{1\,\text{h}} = 60\,\sqrt{\text{s}}", size=44, cap="Factor 60")(12.4).move_to([-3.2, -1.5, 0]))
        t.at("The micromechanical gyro has", tab.r[0][2])
        t.at("The fibre optic gyro", tab.r[1][2])
        t.at("which is one hundredth", tab.r[1][1])
        t.at("A comparison without", callout("Convert before the comparison", ERR, 28)(6.0).move_to([3.4, -1.6, 0]))

    def p_dens_5(self, t):
        self.steps(t, (("", eq(r"\Delta\theta = \Delta\beta \cdot t", size=62, color=AMBER, cap="Constant error of the bias")), ("The filter estimates the", callout("A residual error of the bias remains", CYAN, 28, head="After the estimation")), ("We assume a residual", callout("0.3 °/h × 10 min = 0.05°", ERR, 28, head="Micromechanical gyro"))), gap=0.7)

    def p_dens_6(self, t):
        self.steps(t, (("", eq(r"[\sigma_u] = \frac{^\circ/\text{h}}{\sqrt{\text{h}}} \quad \text{or} \quad \frac{\text{rad}/\text{s}}{\sqrt{\text{s}}}", size=54, color=AMBER, cap="Rate random walk (RRW)")), ("It moves the bias", callout("Bias moves away from the estimated value", CYAN, 28)), ("The integral of this", callout("Grows faster than linearly", ERR, 28, head="Angle error")), ("In a short failure", callout("Short failure: hardly visible, long failure: dominant", AMBER, 28))), gap=0.5)

    def p_dens_7(self, t):
        u = np.linspace(0, 20, 121)
        (s0, n, b, w), _ = budget(MEMS, u)
        at = lambda m: [round(float(v[0]), 2) for v in budget(MEMS, np.array([float(m)]))[0][1:]]     # noqa: E731
        one = budget(MEMS, np.array([1.0]))[0]
        assert at(10) == [.06, .05, .04] and at(20) == [.09, .1, .11] and 3.5 < float(one[1][0] / one[2][0]) < 4.4
        p = Plot(self.FIG, (0, 20), (0, .12), "Time without star tracker, min", "σ of the angle, °", [0, 5, 10, 15, 20], [0, .04, .08, .12])
        led = self.ledger(self.TXT, callout("Noise dominates", AMBER, 28, head="1 min"), callout("0.06°, 0.05°, 0.04°", CYAN, 28, head="10 min"), callout("Order reversed", ERR, 28, head="20 min"), gap=0.6)
        self.show([p, p.line(u, n, AMBER, 5), p.line(u, b, CYAN, 5), p.line(u, w, ERR, 5), p.tag("noise", 7.5, .062, AMBER, side=LEFT), p.tag("bias", 14.6, .083, CYAN, side=LEFT), p.tag("random walk", 13.2, .042, ERR, side=RIGHT)])
        t.at("After one minute", led[0])
        t.at("After ten minutes", led[1])
        t.at("After twenty minutes", led[2])

    def p_dens_8(self, t):
        self.steps(t, (("", callout("Noise: angle error ∝ √t", AMBER, 29)), ("the error from a constant", callout("Constant bias: angle error ∝ t", CYAN, 29)), ("the error from the rate", callout("Rate random walk: faster than t", ERR, 29)), ("Convert all data", callout("One unit for all data sheets", OKAY, 29))), self.KEY, 0.5)

    # -- 4 discrete simulation ------------------------------------------------------------------------------------------------
    def p_disc_1(self, t):
        self.steps(t, (("", eq(r"\omega_{k+1} \approx \frac{1}{\Delta t}\int_{t_k}^{t_k + \Delta t} \omega(t)\,\mathrm dt", size=54, color=AMBER, cap="One sample: mean over the interval")), ("Many sensors deliver", eq(r"\Delta\theta_{k+1} = \Delta t\;\omega_{k+1}", size=50, cap="Angle increment")), ("The simulation must", callout("Produce the average of the noise", CYAN, 28, head="Simulation"))), gap=0.6)

    def p_disc_2(self, t):
        self.steps(t, (("", label("Two random numbers per step", CYAN, 28, weight="BOLD")), ("The first represents", eq(r"\frac{1}{\Delta t}\int \eta_v\,\mathrm dt \qquad \sigma = \;?", size=52, cap="Average of the rate noise")), ("The second represents", eq(r"\int \eta_u\,\mathrm dt \qquad \sigma = \;?", size=52, cap="Change of the bias")), ("Derive the two laws", callout("Your derivation on paper", AMBER, 28))), gap=0.55)

    def _rates(self):
        ok = [failure("MEMS", n, dt, clean=True, seed=s) for n, dt, s in ((20000, 1.0, 1), (6000, .1, 2), (2500, .01, 3))]
        bad = [failure("MEMS", n, dt, clean=True, ref=.1, seed=s) for n, dt, s in ((20000, 1.0, 1), (6000, .1, 2), (2500, .01, 3))]
        assert [round(v, 2) for v in ok] == [.06] * 3 and [round(v, 2) for v in bad] == [.19, .06, .02], (ok, bad)
        assert 3 < bad[0] / ok[0] < 3.3 and 3 < ok[2] / bad[2] < 3.3

    def _ratetab(self, i):
        self._rates()
        return self._table(["Sampling rate", "Fixed scatter per sample", "Correct scaling"], [["1 Hz", "0.19°", "0.06°"], ["10 Hz", "0.06°", "0.06°"], ["100 Hz", "0.02°", "0.06°"]], align="lrr", size=28, dy=.95, width=12.8, colors={}, at=(-6.4, 1.6))

    def p_disc_3(self, t):
        tab = self._ratetab(0)
        c = lambda r: VGroup(r[0], r[1], r[3:])                                                    # noqa: E731
        self.show([label("Angle error after 10 min, 1 σ", CYAN, 27, weight="BOLD").move_to([-6.4, 2.35, 0], aligned_edge=LEFT), VGroup(tab.head)])
        t.at("The scatter was adjusted", c(tab.r[1]))
        t.at("At one hertz the", c(tab.r[0]))
        t.at("at one hundred hertz", c(tab.r[2]))

    def p_disc_4(self, t):
        tab = self._ratetab(1)
        assert abs(100 / np.sqrt(2 * 2000) - 1.6) < .05
        self.show([label("Angle error after 10 min, 1 σ", CYAN, 27, weight="BOLD").move_to([-6.4, 2.35, 0], aligned_edge=LEFT), tab.head, *[VGroup(r[0], r[1], r[3:]) for r in tab.r]])
        t.at("With the correct scaling", *[r[2] for r in tab.r])
        t.at("The test needs many", callout("σ known to 1.6 %", OKAY, 28, head="2000 runs")(12.8).move_to([0, -2.5, 0]))

    def p_disc_5(self, t):
        d = .1 / HOUR
        assert round((MEMS["k"] * d) ** 2 / 12 / MEMS["n"] ** 2 * 1e9) == 3
        self.steps(t, (("", label("Exact discrete model", CYAN, 28, weight="BOLD")), ("It uses the average", callout("Average of the old and the new bias", CYAN, 28)), ("it adds a small", callout("Additional term in the variance of the noise", CYAN, 28)), ("For the micromechanical gyro", callout(r"3 billionths of the total at 10 Hz", OKAY, 28, head="Size of the term"))), gap=0.6)

    def p_disc_6(self, t):
        q = 500 / 2 ** 16 * HOUR
        assert round(q) == 27 and round(q / np.sqrt(12)) == 8
        x = np.linspace(0, 6, 400)
        p = Plot((-6.75, .6, -3.2, 2.7), (0, 6), (0, 6), "True rate, steps", "Output, steps", [0, 2, 4, 6], [0, 2, 4, 6])
        led = self.ledger((1.3, 6.75, -3.0, 2.3), callout("16 bit, ± 250 °/s", CYAN, 28, head="Sensor"), callout("27 °/h", AMBER, 28, head="Step"), callout("σ = 8 °/h", ERR, 28, head="Rounding error"), callout("Range, bandwidth, delay", DIM, 28), gap=0.4)
        self.show([p, p.line([0, 6], [0, 6], DIM, 3), p.line(x, np.clip(np.round(x), 0, 6), AMBER, 5)])
        t.at("A sensor with sixteen", led[0])
        t.at("has a step of", led[1])
        t.at("The rounding error has", led[2])
        t.at("The range, the bandwidth", led[3])

    def p_disc_7(self, t):
        self.steps(t, (("", label("Structure of the random numbers", CYAN, 28, weight="BOLD")), ("A fixed seed makes", bullet("Fixed seed: every run repeatable", size=28)), ("Each axis and each", bullet("Independent sequence for each axis and each sensor", size=28)), ("Then a change to", callout("Change of one sensor doesn't change the others", OKAY, 28, head="Result")), ("two versions of the", callout("Two filters compared with the same data", OKAY, 28))), gap=0.5)

    def p_disc_8(self, t):
        self.steps(t, (("", callout("One sample: average over the interval", CYAN, 29)), ("The scatter per sample", callout("Angle error after a fixed time: independent of the rate", AMBER, 29)), ("Test every simulation", callout("Test with at least three rates", OKAY, 29))), self.KEY, 0.7)

    # -- 5 Allan variance -----------------------------------------------------------------------------------------------------
    def p_allan_1(self, t):
        self.steps(t, (("", callout("Recording of the sensor at rest", CYAN, 28, head="Data")), ("The ordinary standard deviation", callout("Mixes all processes, grows with the length of the recording", ERR, 28, head="Standard deviation")), ("The Allan variance separates", callout("Separates the processes by their time scale", OKAY, 28, head="Allan variance")), ("It was originally", note("Developed for frequency standards"))), gap=0.5)

    def p_allan_2(self, t):
        r = np.random.default_rng(21)
        y = np.cumsum(r.normal(size=120)) * .09 + r.normal(size=120) * .45
        x = np.arange(120)
        p = Plot((-6.75, .6, -3.2, 2.7), (0, 120), (-2.2, 2.2), "Time", "Measured rate", [], [])
        y = np.clip(y - y.mean(), -2.1, 2.1)
        led = self.ledger((1.3, 6.75, -3.0, 2.3), callout("Mean of each section of length τ", AMBER, 27), eq(r"\sigma^2(\tau) = \tfrac{1}{2}\,E\!\left[(\bar y_{i+1} - \bar y_i)^2\right]", size=42, color=AMBER, cap="Allan variance"), callout("σ(τ)", CYAN, 27, head="Allan deviation"), callout("For many values of τ", OKAY, 27), gap=0.45)
        self.show([p, p.line(x, y, DIM, 2.5)])
        k = [slice(i, i + 24) for i in range(0, 120, 24)]
        t.at("the mean of each", *[p.line([s.start + 1, s.stop - 1], [y[s].mean()] * 2, AMBER, 7) for s in k], led[0])
        t.at("The Allan variance is", led[1])
        t.at("Its square root is", led[2])
        t.at("The calculation is repeated", led[3])

    def p_allan_3(self, t):
        self.steps(t, (("", callout("Every constant part cancels", OKAY, 28, head="Difference of two means")), ("for example the constant", callout("Constant bias, rotation of the Earth", CYAN, 28, head="Not contained in the result")), ("The Allan variance therefore", callout("The constant bias needs a separate measurement", ERR, 28))), gap=0.7)

    def p_allan_4(self, t):
        n, m = 360000, 10000
        assert n // m - 1 == 35 and n - 2 * m + 1 == 340001
        tab = self._table(["Recording 10 h at 10 Hz, τ = 1000 s", "Differences"], [["Without overlap", "35"], ["With overlap, every start", "340 001"]], align="lr", size=29, dy=1.1, width=12.0, colors={0: ERR, 1: OKAY}, at=(-6.0, 1.9))
        self.show([])
        t.at("A recording of ten", tab.head)
        t.at("give thirty-five", tab.r[0])
        t.at("With overlap there", tab.r[1])
        t.at("They aren't independent", callout("Not independent, but all data are used", CYAN, 28)(12.0).move_to([0, -1.7, 0]))

    def _adev(self, box=None):
        return Plot(box or self.FIG, (-1, 4), (-1, 1.7), "Averaging time τ, s", "Allan deviation, °/h", [-1, 0, 1, 2, 3, 4], [-1, 0, 1], logx=True, logy=True, fx=lambda v: f"{10.0 ** v:g}", fy=lambda v: f"{10.0 ** v:g}")

    def p_allan_5(self, t):
        T, c = SIZES * .1, curves()
        rms = np.sqrt((c ** 2).mean(0))
        k = int(rms.argmin())
        assert .38 < rms[k] < .45 and 600 < T[k] < 1500, (rms[k], T[k])
        y = c[PICK]
        p = self._adev()
        led = self.ledger(self.TXT, callout("Slope −1/2", AMBER, 28, head="White noise"), callout("Slope +1/2", ERR, 28, head="Rate random walk"), callout("0.4 °/h at 15 min", OKAY, 28, head="Minimum"), gap=0.6)
        self.show([p, Create(p.line(T, y, CYAN, 5))])
        a, b = np.array([.15, 80]), np.array([700., 7500.])
        t.at("White noise gives a", p.line(a, 6.2 / np.sqrt(a), AMBER, 4, dash=True), led[0])
        t.at("The rate random walk", p.line(b, .36 * np.sqrt(b / 2500), ERR, 4, dash=True), led[1])
        t.at("The minimum lies", p.dots([900], [rms[k]], OKAY, .13), led[2])

    def p_allan_6(self, t):
        T, y = SIZES * .1, curves()[PICK]
        assert round(float(np.interp(1.0, T, y))) == 9
        p = self._adev()
        led = self.ledger(self.TXT, callout("9 °/h at τ = 1 s", AMBER, 28, head="Falling line"), callout("9 (°/h)/√Hz = 0.15 °/√h", AMBER, 25, head="Angle random walk"), callout("Height of the rising line, reading point: your derivation", ERR, 26, head="Rate random walk"), gap=0.5)
        self.show([p, p.line(T, y, CYAN, 5)])
        t.at("at an averaging time", p.line([1, 1], [.1, 9], AMBER, 3, dash=True), p.line([.1, 1], [9, 9], AMBER, 3, dash=True), p.dots([1], [9], AMBER, .13), led[0])
        t.at("so the density is", led[1])
        t.at("The rate random walk", led[2])

    def p_allan_7(self, t):
        T = np.logspace(-1, 5, 200)
        p = Plot(self.FIG, (-1, 5), (-1, 1.7), "Averaging time τ", "Allan deviation", [], [], logx=True, logy=True)
        n, fl, tc = 8.0, .55, 3e3
        g = np.sqrt(n * n / T + fl ** 2 + .0006 * tc ** 2 / T * (1 - tc / (2 * T) * (3 - 4 * np.exp(-T / tc) + np.exp(-2 * T / tc))))
        led = self.ledger(self.TXT, callout("Horizontal section", AMBER, 28, head="Flicker noise"), callout("Curve falls again", CYAN, 28, head="Bounded drift"), callout("Not sufficient as a measure of the drift", ERR, 28, head="Minimum alone"), gap=0.55)
        self.show([p, Create(p.line(T, g, CYAN, 5)), label("sketch", DIM, 21).move_to([-5.0, -2.2, 0])])
        t.at("Flicker noise gives", led[0])
        t.at("If the drift is bounded", led[1])
        t.at("The minimum alone is", led[2])

    def p_allan_8(self, t):
        s = scatter()
        assert .2 < s[0] < .4 and 8.5 < s[1] < 11.5 and 21 < s[2] < 28, s
        p = self._adev()
        led = self.ledger(self.TXT, callout("0.3 %", OKAY, 28, head="Scatter at 1 s"), callout("10 %", AMBER, 28, head="At 1000 s"), callout("Almost 25 %", ERR, 28, head="At 1 h"), callout("Long recordings", CYAN, 28), gap=0.45)
        self.show([p])
        t.at("We simulated two hundred", VGroup(*[p.line(SIZES * .1, y, CYAN, 2) for y in np.maximum(curves(), .101)]), label("12 of 200 recordings", CYAN, 21).move_to([-2.6, 1.7, 0]))
        t.at("At one second", led[0])
        t.at("At one thousand", led[1])
        t.at("at one hour it", led[2])
        t.at("The recording must", led[3])

    def p_allan_9(self, t):
        self.steps(t, (("", label("Measurement in the laboratory", CYAN, 28, weight="BOLD")), ("The sensor stands", bullet("Base without vibration, constant temperature, warmed up", size=28)), ("A slow change of", callout("Looks like a rate random walk", ERR, 28, head="Slow change of temperature")), ("The raw data must", callout("Record raw data: a low-pass filter changes the left part", AMBER, 28))), gap=0.6)

    def p_allan_10(self, t):
        self.steps(t, (("", eq(r"\sigma^2(\tau) = \tfrac{1}{2}\,E\!\left[(\bar y_{i+1} - \bar y_i)^2\right]", size=50, color=AMBER)), ("White noise falls with", callout("White noise: −1/2, rate random walk: +1/2", CYAN, 29)), ("The value at one", callout("Value at 1 s: angle random walk", AMBER, 29)), ("The right part", callout("Right part: long recordings", ERR, 29))), self.KEY, 0.45)

    # -- 6 vector sensors -----------------------------------------------------------------------------------------------------
    def p_vect_1(self, t):
        self.steps(t, (("", callout("Changes of the attitude", DIM, 28, head="Gyro")), ("An absolute attitude requires", callout("Directions with known components in a reference system", CYAN, 28, head="Vector sensors")), ("The attitude matrix transforms", eq(r"\mathbf b = A_{BN}\,\mathbf r + \text{error}", size=52, color=AMBER, cap="Body axes and reference")), ("One direction fixes", callout("2 of 3 degrees of freedom per direction", ERR, 28))), gap=0.45)

    def p_vect_2(self, t):
        self.steps(t, (("", eq(r"\mathbf f_B = A_{BN}\,(\mathbf a_N - \mathbf g_N) + \mathbf b + \boldsymbol\eta", size=58, color=AMBER, cap="Accelerometer: specific force")), ("The bias and the", callout("b: bias, η: noise, as for the gyro", CYAN, 28)), ("If the vehicle stands", callout("Only the support force: direction of the vertical", OKAY, 28, head="At rest"))), gap=0.7)

    def p_vect_3(self, t):
        self.steps(t, (("", eq(r"\mathbf a_N \approx \mathbf g_N \quad \Rightarrow \quad \mathbf f_B \approx \mathbf 0", size=56, color=AMBER, cap="Free fall in orbit")), ("so the accelerometer gives", callout("No information about the attitude", ERR, 28, head="In orbit")), ("It is useful there", callout("Measurement of a manoeuvre", CYAN, 28)), ("As an attitude sensor", callout("Drones, aircraft, launch vehicles before lift-off", OKAY, 28, head="Attitude sensor for"))), gap=0.45)

    def p_vect_4(self, t):
        assert round(np.degrees(np.arctan(2 / 9.81)), 1) == 11.5 and round(100 * (np.hypot(2, 9.81) / 9.81 - 1)) == 2
        o = np.array([-3.6, -2.0, 0])
        S = .36
        f = np.array([2 * S, 9.81 * S, 0])
        led = self.ledger(self.TX, callout("2 m/s² horizontal", CYAN, 28, head="Acceleration"), callout("11.5°", ERR, 28, head="Error of the vertical"), callout("Magnitude + 2 %", AMBER, 28), callout("Treated as noise", DIM, 27, head="Low-cost filters"), gap=0.35)
        self.show([arrow2(o, o + np.array([0, f[1], 0]), DIM, 5), label("vertical", DIM, 22).move_to(o + [-.75, f[1] - .3, 0]), Dot(o, radius=.1, color=INK)])
        t.at("A drone with a", arrow2(o + np.array([0, f[1], 0]), o + f, CYAN, 5), led[0])
        t.at("has an error of", arrow2(o, o + f, ERR, 6), label("measured", ERR, 22).move_to(o + [1.45, f[1] * .75, 0]), led[1])
        t.at("The magnitude of the", led[2])
        t.at("Low-cost filters simply", led[3])

    def p_vect_5(self, t):
        self.steps(t, (("", eq(r"\mathbf m_B = A_{BN}\,\mathbf m_N + \mathbf b + \boldsymbol\eta", size=58, color=AMBER, cap="Magnetometer")), ("The reference vector comes", callout("Model of the Earth's field, for example IGRF", CYAN, 28, head="Reference vector")), ("The sensor also measures", callout("Constant part of the field of the satellite", ERR, 28, head="Offset b")), ("The field model limits", callout("Attitude determination in low orbits", AMBER, 28, head="Use"))), gap=0.4)

    def p_vect_6(self, t):
        B = lambda r: 2e-7 * 10 / r ** 3 * 1e6                                                     # noqa: E731
        assert round(np.degrees(np.arcsin(1 / 40)), 1) == 1.4 and round(B(.5)) == 16 and round(B(1.0)) == 2
        r = np.linspace(.4, 2, 120)
        p = Plot(self.FIG, (0, 2), (0, 32), "Distance from the torquer, m", "Magnetic field, µT", [0, .5, 1, 1.5, 2], [0, 10, 20, 30])
        led = self.ledger(self.TXT, callout("1 µT in 40 µT: up to 1.4°", ERR, 27, head="Offset"), callout("0.5 m: 16 µT,  1 m: 2 µT", AMBER, 26, head="Torquer with 10 A m²"), callout("Torquers off", OKAY, 28, head="During the measurement"), gap=0.5)
        self.show([p])
        t.at("In a field of", led[0])
        t.at("A magnetic torquer with", p.line(r, B(r), AMBER, 5), p.dots([.5, 1], [16, 2], AMBER, .12), led[1])
        t.at("the torquers are switched", led[2])

    def p_vect_7(self, t):
        self.steps(t, (("", eq(r"\|A_{BN}\,\mathbf m_N\| = \|\mathbf m_N\|", size=58, color=AMBER, cap="Magnitude: independent of the attitude")), ("The difference between the", callout("Depends only on the errors of the sensor", CYAN, 28, head="Measured minus calculated magnitude")), ("The offsets, the scale", callout("Offsets, scale factors, non-orthogonality", OKAY, 28, head="Estimated from many directions"))), gap=0.65)

    def p_vect_8(self, t):
        self.steps(t, (("", callout("Each direction: two degrees of freedom", CYAN, 29)), ("Accelerometers show the", callout("Accelerometer: vertical only without acceleration, not in orbit", AMBER, 28)), ("Magnetometers need a", callout("Magnetometer: field model and calibration", OKAY, 29))), self.KEY, 0.7)

    # -- 7 Sun sensor and star tracker ----------------------------------------------------------------------------------------
    def p_opt_1(self, t):
        o = np.array([-4.2, -1.5, 0])
        a = np.radians(35)
        s = np.array([np.sin(a), np.cos(a), 0])
        led = self.ledger(self.TX, eq(r"I = I_{\max}\,\mathbf n \cdot \mathbf s", size=50, color=AMBER, cap="Current of a cell"), callout("Current zero", DIM, 28, head="Cell faces away"), callout("Three components of the direction", OKAY, 27, head="Six cells on three axes"), gap=0.55)
        self.show([Rectangle(width=2.2, height=.35, color=CYAN, stroke_width=4).move_to(o - [0, .18, 0]), label("photocell", CYAN, 22).move_to(o + [0, -.75, 0])])
        t.at("The current of a", arrow2(o, o + np.array([0, 2.6, 0]), CYAN, 5), label("n", CYAN, 27).move_to(o + [-.3, 2.5, 0]), arrow2(o, o + 3.4 * s, AMBER, 5), label("s, to the Sun", AMBER, 23).move_to(o + 3.4 * s + [.5, .3, 0]), Arc(radius=1.2, start_angle=np.pi / 2 - a, angle=a, arc_center=o, color=DIM, stroke_width=4), led[0])
        t.at("If the cell faces", led[1])
        t.at("Six cells on", led[2])

    def p_opt_2(self, t):
        e = lambda x: np.degrees(.01 / np.sin(np.radians(x)))                                       # noqa: E731
        assert round(e(10), 1) == 3.3 and round(e(60), 1) == .7
        x = np.linspace(6, 90, 200)
        p = Plot(self.FIG, (0, 90), (0, 6), "Angle of incidence, °", "Angle error for a current error of 1 % of I max, °", [0, 30, 60, 90], [0, 2, 4, 6])
        led = self.ledger(self.TXT, callout("3.3° at 10°, 0.7° at 60°", AMBER, 27, head="Error of 1 % of I max"), callout("Up to 20°", ERR, 28, head="Light from the Earth"), callout("1° to better than 1′", OKAY, 28, head="Fine Sun sensors"), gap=0.6)
        self.show([p])
        t.at("An error of one percent", p.line(x, e(x), CYAN, 5), p.dots([10, 60], [e(10), e(60)], AMBER, .12), led[0])
        t.at("Light reflected from", led[1])
        t.at("Fine Sun sensors reach", led[2])

    def p_opt_3(self, t):
        r = np.random.default_rng(2)
        c, s = np.array([2.35, 2.7]), .62
        px = VGroup()
        for i in range(6):
            for j in range(6):
                v = np.exp(-((i - c[0]) ** 2 + (j - c[1]) ** 2) / (2 * .8 ** 2)) + .05 * r.random()
                px.add(Square(side_length=s, color=FAINT, stroke_width=2, fill_color=AMBER, fill_opacity=float(min(1, v))).move_to([-5.6 + i * s, -1.7 + j * s, 0]))
        led = self.ledger((-1.2, 6.75, -3.0, 2.3), callout("Slightly defocused, several pixels", CYAN, 28, head="Image of a star"), callout("Accurate to 0.1 pixel", AMBER, 28, head="Centre"), callout("Identification with the catalogue, complete attitude", OKAY, 28, head="Software"), gap=0.55)
        self.show([px])
        t.at("The image of a", led[0])
        t.at("so its centre can", Dot([-5.6 + c[0] * s, -1.7 + c[1] * s, 0], radius=.1, color=ERR), led[1])
        t.at("The software identifies", led[2])

    def p_opt_4(self, t):
        a = np.degrees(1) * 3600
        c, r = 2 * .1 * np.radians(6) / (2048 * 3) * a, np.sqrt(6) * .1 / (2048 * 3) * a
        assert round(c, 1) == .7 and round(r) == 8 and 11.5 < r / c < 12
        tab = self._table(["Star tracker of the example", ""], [["Field of view", "12° × 12°"], ["Detector", "2048 × 2048 pixels, 9 stars"], ["Perpendicular to the boresight", "0.7″"], ["About the boresight", "8″"]], align="ll", size=28, dy=.88, width=12.6, colors={2: OKAY, 3: ERR}, at=(-6.3, 2.3))
        self.show([tab.head])
        t.at("We assume a field", tab.r[0])
        t.at("two thousand and forty-eight", tab.r[1])
        t.at("Perpendicular to the boresight", tab.r[2])
        t.at("About the boresight it", tab.r[3])
        t.at("because the stars have", callout("Short lever arm for the rotation about the boresight", CYAN, 28)(12.6).move_to([0, -2.65, 0]))

    def p_opt_5(self, t):
        self.steps(t, (("", eq(r"\mathbf q_{\text{measured}} = \delta\mathbf q \otimes \mathbf q_{\text{true}}", size=58, color=AMBER, cap="Error: small rotation in sensor axes")), ("The three standard deviations", eq(r"\operatorname{diag}(\sigma_1^2,\ \sigma_2^2,\ \sigma_3^2) \quad \text{in sensor axes}", size=44, cap="Covariance")), ("In the opposite order", callout("Large error about an axis of the reference system", ERR, 28, head="Opposite order"))), gap=0.65)

    def p_opt_6(self, t):
        c, r = .703125, 8.223365
        both = (1 / c ** 2 + 1 / r ** 2) ** -.5
        assert round(both, 1) == .7 and round(c / np.sqrt(2), 1) == .5
        tab = self._table(["Axis", "Tracker 1", "Tracker 2", "Combined"], [["1, boresight of tracker 1", "8″", "0.7″", "0.7″"], ["2, boresight of tracker 2", "0.7″", "8″", "0.7″"], ["3", "0.7″", "0.7″", "0.5″"]], align="lrrr", size=28, dy=1.0, width=12.8, colors={}, at=(-6.4, 2.0))
        k = lambda q: VGroup(q[0], q[1], q[2], q[4:])                                              # noqa: E731
        self.show([tab.head, *[k(q) for q in tab.r]])
        t.at("the combined random error", *[q[3].set_color(OKAY) for q in tab.r])
        t.at("The two units also", callout("Rarely lose their stars at the same time", CYAN, 28)(12.8).move_to([0, -2.3, 0]))

    def p_opt_7(self, t):
        a = np.degrees(1) * 3600
        assert round(29.7847 / 299792.458 * a) == 20 and round(np.sqrt(398600.4415 / 6928.137) / 299792.458 * a) == 5
        self.steps(t, (("", callout("Motion of the observer shifts the apparent position of a star", CYAN, 27, head="Aberration of starlight")), ("The motion of the Earth", callout("20″: motion of the Earth around the Sun", AMBER, 28)), ("the motion in a low", callout("5″: motion in a low orbit", AMBER, 28)), ("This aberration is", callout("Calculated and corrected, not part of the noise", OKAY, 28))), gap=0.32)

    def p_opt_8(self, t):
        w = 360 / (2 * np.pi * np.sqrt(6928.137 ** 3 / 398600.4415))
        assert round(w, 2) == .06 and round(w * .1 * 3600) == 23 and w * 360 / .703 > 30
        self.steps(t, (("", callout("0.06 °/s", CYAN, 28, head="Earth-pointing satellite in a low orbit")), ("An error of one tenth", eq(r"0.063\,^\circ/\text{s} \cdot 0.1\,\text{s} = 23''", size=50, color=ERR, cap="Error of the time stamp: 0.1 s")), ("This is more than", callout("More than 30 times the random error of 0.7″", ERR, 28, head="Comparison"))), gap=0.7)

    def p_opt_9(self, t):
        self.steps(t, (("", callout("Error in sensor axes, much larger about the boresight", CYAN, 29)), ("Aberration and time delay", callout("Aberration, delay: systematic, larger than the noise", ERR, 29)), ("Correct them before", callout("First correct them, then select the covariance", OKAY, 29))), self.KEY, 0.7)

    # -- 8 budget -------------------------------------------------------------------------------------------------------------
    def p_bud_1(self, t):
        self.steps(t, (("", label("Failure of the star tracker", CYAN, 28, weight="BOLD")), ("Four errors contribute", callout("Initial error, angle random walk, residual bias, rate random walk", CYAN, 27, head="Four errors")), ("They are independent", eq(r"\sigma^2 = \sigma_0^2 + \sigma_{\text{ARW}}^2 + \sigma_{\text{bias}}^2 + \sigma_{\text{RRW}}^2", size=50, color=AMBER, cap="Sum of the variances")), ("The initial error is", callout("0.003° for both gyros", CYAN, 28, head="Initial error"))), gap=0.45)

    def p_bud_2(self, t):
        f = lambda g: [float(v[0]) for v in (*budget(g, np.array([10.0]))[0], budget(g, np.array([10.0]))[1])]      # noqa: E731
        m, o = f(MEMS), f(FOG)
        assert [round(v, 3) for v in m] == [.003, .061, .05, .039, .088] and [round(v, 4) for v in o] == [.003, .0041, .0033, .0008, .0061]
        assert m[4] / LIMIT > 4 and .72 < (o[1] ** 2 + o[2] ** 2) / o[4] ** 2 < .77
        tab = self._table(["After 10 min, 1 σ", "Micromechanical", "Fibre optic"], [["Initial error", "0.003°", "0.003°"], ["Angle random walk", "0.061°", "0.004°"], ["Residual bias", "0.050°", "0.003°"], ["Rate random walk", "0.039°", "0.001°"], ["Total, limit 0.02°", "0.088°", "0.006°"]], align="lrr", size=28, dy=.86, width=12.8, colors={}, at=(-6.4, 2.3))
        k = lambda r, *j: VGroup(*[r[q] for q in j])                                               # noqa: E731
        self.show([tab.head, *[k(r, 0) for r in tab.r], *[r[3:] for r in tab.r], *[k(r, 1) for r in tab.r[:4]]])
        t.at("about zero point zero nine", tab.r[4][1].set_color(ERR))
        t.at("For the fibre optic", *[k(r, 2) for r in tab.r[:4]], tab.r[4][2].set_color(OKAY))

    def p_bud_3(self, t):
        u = np.linspace(0, 60, 601)
        m, o = budget(MEMS, u)[1], budget(FOG, u)[1]
        assert .9 < u[np.argmax(m > LIMIT)] <= 1.1 and 45 < u[np.argmax(o > LIMIT)] < 49
        p = Plot(self.FIG, (0, 60), (-3, 0), "Time without star tracker, min", "σ of the angle, °", [0, 10, 20, 30, 40, 50, 60], [-3, -2, -1, 0], logy=True, fy=lambda v: f"{10.0 ** v:g}")
        led = self.ledger(self.TXT, callout("Limit after 1 min", ERR, 28, head="Micromechanical"), callout("Limit after 47 min", OKAY, 28, head="Fibre optic"), callout("Second star tracker", CYAN, 28, head="Alternative"), gap=0.6)
        self.show([p, p.line([0, 60], [LIMIT, LIMIT], AMBER, 4, dash=True), p.tag("limit 0.02°", 59, .031, AMBER, side=LEFT)])
        t.at("The micromechanical gyro exceeds", p.line(u, m, ERR, 5), led[0])
        t.at("The fibre optic gyro", p.line(u, o, OKAY, 5), led[1])
        t.at("or a second star", led[2])

    def p_bud_4(self, t):
        a, b = failure("MEMS", seed=6), failure("FOG", seed=7)
        assert abs(a / budget(MEMS, np.array([10.0]))[1][0] - 1) < .01 and abs(b / budget(FOG, np.array([10.0]))[1][0] - 1) < .01, (a, b)
        assert round(a, 3) == .088 and round(b, 4) == .0061, (a, b)
        tab = self._table(["20 000 simulated failures", "Budget", "Simulation"], [["Micromechanical", "0.088°", "0.088°"], ["Fibre optic", "0.0061°", "0.0061°"]], align="lrr", size=29, dy=1.0, width=12.6, colors={}, at=(-6.3, 2.0))
        self.show([tab.head, tab.r[0], tab.r[1]])
        t.at("This agreement shows", callout("Units and scaling are correct", OKAY, 28, head="Shown")(6.0).move_to([-3.2, -1.7, 0]))
        t.at("It doesn't show that", callout("Parameters are correct", ERR, 28, head="Not shown")(6.0).move_to([3.3, -1.7, 0]))

    def p_bud_5(self, t):
        real = budget(MEMS, np.array([10.0]))[1][0]
        pred = np.hypot(START, MEMS["n"] * np.sqrt(1 / 6))
        assert round(pred, 2) == .06 and 1.4 < real / pred < 1.5 and round((real / pred) ** 2, 1) == 2.1
        self.steps(t, (("", callout("Only the angle random walk", CYAN, 28, head="Model of the filter")), ("it predicts zero point zero six", callout("Predicted 0.06°, real 0.09°", ERR, 28, head="Micromechanical gyro")), ("The average NEES", callout("2.1 instead of 1", ERR, 28, head="Average NEES of one axis")), ("After the failure", callout("New star tracker data: too little weight", AMBER, 28))), gap=0.42)

    def p_bud_6(self, t):
        n = [node(s, 3.7, 1.3, c, sub=u, at=(x, 1.1, 0), size=24) for s, u, c, x in (("Measured value", "Allan deviation", CYAN, -4.6), ("Process noise", "starting value", AMBER, 0), ("Selected value", "acceptable performance", OKAY, 4.6))]
        self.show([n[0], link(n[0], n[1]), n[1]])
        t.at("The process noise is", link(n[1], n[2]), n[2])
        t.at("Record the measured", callout("Measured value, selected value, reason", CYAN, 28, head="Documentation")(12.6).move_to([0, -1.6, 0]))

    def p_bud_7(self, t):
        self.steps(t, (("", callout("Predicted attitude minus star tracker measurement", CYAN, 28, head="Noise model")), ("Slews in several", callout("Slews in several directions", AMBER, 28, head="Scale factors, misalignments")), ("Such calibrations are", callout("Repeated during the mission", OKAY, 28, head="Calibration"))), gap=0.7)

    def p_bud_8(self, t):
        self.steps(t, (("", callout("Budget: which parameter limits the accuracy", CYAN, 29)), ("Verify it with", callout("Monte Carlo simulation, laboratory data, flight data", OKAY, 29)), ("Select the covariance of", callout("Larger covariance if effects are missing in the model", AMBER, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", eq(r"\omega = \omega^{\text{true}} + \beta + \eta_v, \qquad \dot\beta = \eta_u", size=52, color=AMBER)), ("The parameters are densities", callout("Densities: scatter of a sample depends on the rate", CYAN, 27)), ("A simulation is correct", callout("Correct simulation: angle error independent of the rate", OKAY, 27))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Falling line: angle random walk", AMBER, 28, head="Allan deviation")), ("the rate random walk", callout("Rising line: rate random walk", ERR, 28)), ("The recording must", callout("Recording much longer than the averaging times", CYAN, 28)), ("A constant bias", callout("Constant bias not visible", DIM, 28))), gap=0.55)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Absolute reference", CYAN, 28, head="Vector sensors")), ("One direction gives", callout("Direction: 2 degrees of freedom, star tracker: 3", AMBER, 28)), ("Offsets, aberration and", callout("Calibrated or corrected, not hidden in the noise", OKAY, 28, head="Systematic errors"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("From the sensor parameters to the requirement", CYAN, 28, head="Error budget")), ("In our example", callout("Decision between two gyros", OKAY, 28)), ("The next lecture", callout("Attitude from several directions: TRIAD, Wahba's problem", AMBER, 28, head="Next lecture"))), gap=0.7)
