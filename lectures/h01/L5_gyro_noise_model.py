"""h01.L5 - Gyro noise model: the pictures.

The words are in L5_gyro_noise_model.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). The scaling rules and the discrete process noise are left to the learner.
All curves are simulated and marked. Sources: L5_gyro_noise_model.sources.md.
"""

from manim import *
import numpy as np

from adcs_academy.lecture_bodies import *
from adcs_academy.lecture_control import *
from adcs_academy.lecture_estimate import *
from adcs_academy.lecture_hardware import *
from adcs_academy.lecture_kit import *

N, K = N_GYRO, K_GYRO
TAUS = np.unique(np.geomspace(10, GYRO_T * GYRO_HZ / 10, 25).astype(int)) / GYRO_HZ
_r = np.random.default_rng(5)
RUNS = np.array([adev(quiet_gyro(_r), TAUS) for _ in range(20)])                    # the twenty realisations
assert round(RUNS[:, 0].min(), 5) > .00276 and round(RUNS[:, 0].max(), 5) == .00284 and np.ptp(RUNS[:, 0]) / RUNS[:, 0].mean() < .03
assert round(RUNS[9, -1] / RUNS[10, -1], 1) == 2.5
assert RUNS[:, -1].max() > 2 * RUNS[:, -1].min()                                    # at 18 minutes: more than twice as high
_q = np.random.default_rng(5)
MANY = np.array([adev(quiet_gyro(_q), TAUS) for _ in range(60)])
LO, HI = np.percentile(MANY, [5, 95], axis=0)
REAL = MANY[23]                                                                      # one more record stands for the measurement
_s = np.random.default_rng(40)
NOK = np.array([adev(quiet_gyro(_s, N, 0), TAUS) for _ in range(20)])                # without the random walk
TWICE = np.array([adev(quiet_gyro(_s, 2 * N, K), TAUS) for _ in range(40)])          # the noise twice too large
LO2, HI2 = np.percentile(TWICE, [5, 95], axis=0)
LOK, HIK = np.percentile(NOK, [5, 95], axis=0)
assert MANY[:, -1].mean() > 2 * NOK[:, -1].mean()
assert .8 < np.mean((RUNS < LO2) | (RUNS > HI2)) < .96                                # almost ninety percent of the points are outside
# the numbers that the voice says
assert round(np.sqrt(1000 / 100), 1) == 3.2 and round(np.radians(N) * 1e5, 1) == 4.9 and round(100 * 19 / 21) == 90
assert round(N * np.sqrt(60), 2) == .02 and round(K * 60, 4) == .0012 and round(K * 60 * 3600) == 4 and .4 < .005 * 90 < .5
_d = np.random.default_rng(8)
ANG = np.cumsum(N / np.sqrt(.1) * _d.standard_normal((40, 600)) * .1, 1)
X3 = np.linspace(0, 3, 300)
WHITE_ = np.random.default_rng(3).standard_normal(300)
WALK = np.cumsum(np.random.default_rng(11).standard_normal(300)) / 9
GM = np.zeros(300)
_e = np.random.default_rng(6).standard_normal(300)
for _i in range(1, 300):
    GM[_i] = .93 * GM[_i - 1] + .25 * _e[_i]


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {}

    # ------------------------------------------------------------------ helpers
    def band(self, P, lo, hi, color=SENSE, op=.35):
        """The envelope between two curves."""
        p = [P(a, b) for a, b in zip(TAUS, hi)] + [P(a, b) for a, b in zip(TAUS[::-1], lo[::-1])]
        return ok(Polygon(*p, color=color, stroke_width=3, fill_color=color, fill_opacity=op))

    def axes_(self, *new, **kw):
        g, P = self.allan_axes(**{"w": 7.0, **kw})
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45))), *[FadeIn(f(P)) for f in new]], rt=.4)
        return P

    def runs(self, P, sw=4):
        return ok(VGroup(*[self.curve(P, TAUS, r, SENSE, sw) for r in RUNS]))

    def strip(self, y, s, color, name, h=1.2):
        """One signal over the time with its name on the left."""
        k = h / 2 / np.abs(s).max()
        return ok(VGroup(Line([-2.2, y, 0], [6.0, y, 0], color=GREY_D, stroke_width=3), VMobject(color=color, stroke_width=4).set_points_as_corners([[-2.2 + 8.2 * i / 299, y + k * v, 0] for i, v in enumerate(s)]), self.fit_(txt(name, 38, color), 3.6).move_to([-6.0, y, 0], aligned_edge=LEFT)))

    # ============================================================ 0 - scope of the lab
    def p_open_1(self, t):
        self.top("Module 5: gyro noise model")
        self.flow(t, [("recorded your gyroscope", "record at rest", SENSE), ("a simulation model", "simulation model", KEY), ("the model reproduces", "verification", GOOD)], .2, -6.0, 6.0, 1.6, .9, 40)

    def p_open_2(self, t):
        self.top("users of the model")
        self.spec(t, [("the simulation", "simulation", "tests of filter and controller", SENSE), ("the Kalman filter itself", "Kalman filter", "process noise matrix", KEY)], -5.2, -1.0, 5.6, .8, 1.3, 46)

    def p_open_3(self, t):
        self.top("contents")
        self.points(t, [("the structure of the model", "structure of the model"), ("the discretisation", "discretisation of the noise"), ("the comparison", "comparison and interpretation"), ("the limits", "limits of the model"), ("the transfer", "transfer to the filter")], -4.0, 1.3, .95, 44)

    def p_open_4(self, t):
        self.top("objectives")
        self.points(t, [("state the equations", "state the equations of the model"), ("a Monte Carlo comparison", "plan a Monte Carlo comparison"), ("assign a deviation", "assign a deviation to a cause"), ("which quantities the filter", "transfer and verify the filter inputs", GOOD)], -5.0, 1.2, 1.05, 44)

    # ============================================================ 1 - purpose
    def p_why_1(self, t):
        self.show([FadeIn(self.block("record, 3 h", (-3.6, .9), SENSE, 4.4, 1.2, 44)), FadeIn(self.block("simulation", (3.6, .9), KEY, 4.4, 1.2, 44))], rt=.3)
        t.at("directly", FadeIn(ok(arrow2([-1.3, .9, 0], [1.3, .9, 0], WHITE, sw=9, tip=.26))), FadeIn(T("directly?", 0, -.7, 48, KEY)))

    def p_why_2(self, t):
        self.top("one record")
        self.points(t, [("one realisation", "one realisation of a random process"), ("no statistical significance", "100 tests with it: one test case", BAD), ("a tuning on this record", "tuning adapts to this noise", BAD)], -4.8, 1.0, 1.15, 44)

    def p_why_3(self, t):
        self.top("a model")
        self.points(t, [("any number of independent", "any number of independent realisations", GOOD), ("a Monte Carlo analysis", "basis of a Monte Carlo analysis", GOOD), ("vary the parameters", "variation of the parameters: margin", GOOD)], -5.0, 1.0, 1.15, 44)

    def p_why_4(self, t):
        self.top("covariance propagation in the filter")
        t.at("The covariance matrix", FadeIn(tex(r"\mathbf{P}_{k+1}^- = \boldsymbol{\Phi}\,\mathbf{P}_k^+\,\boldsymbol{\Phi}^T + \mathbf{Q}_d", size=70).move_to([0, .8, 0])))
        t.at("with the assumed noise", FadeIn(T("assumed noise, not measured noise", 0, -.7, 42, KEY)))
        t.at("the reported accuracy", FadeIn(T("wrong model: wrong reported accuracy", 0, -1.7, 42, BAD)))

    def p_why_5(self, t):
        self.top("wrong process noise")
        self.spec(t, [("too small", "too small", "overconfident, ignores measurements", BAD), ("too large", "too large", "pessimistic, noisy estimate", BAD)], -5.4, -2.6, 5.8, .9, 1.25, 44)
        t.at("smooth and plausible", FadeIn(T("both look plausible", 0, -1.7, 44, KEY)))

    def p_why_6(self, t):
        self.top("key points")
        self.points(t, [("the statistics of the sensor", "model = statistics of the sensor"), ("independent test cases", "simulation: independent test cases"), ("for its covariance", "filter: the same parameters", GOOD)], -4.8, 1.0, 1.2, 46)

    # ============================================================ 2 - structure
    def p_mod_1(self, t):
        self.top("output equation, per axis")
        t.at("The measured rate is", FadeIn(tex(r"\omega_{\mathrm{meas}} = \omega + b + \eta_v", size=76, color=KEY).move_to([0, .8, 0])))
        self.spec(t, [("the true rate is practically", "at rest", "ω ≈ 0: bias and noise remain")], -4.2, -1.6, 4.8, -1.0, 1, 42)

    def p_mod_2(self, t):
        self.show([FadeIn(self.strip(1.1, WHITE_, SENSE, "white noise", 1.8))], rt=.4)
        t.at("no memory", FadeIn(self.at_line(txt("no memory", 34, GREY_A), -6.0, .1)))
        t.at("a spectral density", FadeIn(tex(r"\eta_v:\ \text{density}\ N^2", size=60, color=KEY).move_to([0, -1.2, 0])))
        t.at("the angle random walk", FadeIn(T("N: angle random walk", 0, -2.2, 38, GREY_A)))

    def p_mod_3(self, t):
        self.show([FadeIn(self.title_("bias equation"))], rt=.4)
        t.at("Its time derivative", FadeIn(tex(r"\dot b = \eta_u,\quad \eta_u:\ \text{density}\ K^2", size=60, color=KEY).move_to([0, 1.2, 0])))
        t.at("a random walk", FadeIn(self.strip(-.6, WALK, POWER, "bias", 2.0)))
        t.at("its variance increases", FadeIn(T("variance grows without limit", 1.9, -2.3, 38, BAD)))

    def p_mod_4(self, t):
        self.top("example: K = 0.00002 (deg/s)/√s")
        self.eqs(t, [("After one hour", r"\sigma_b = K\sqrt{3600\ \mathrm{s}} = 0.0012\ \mathrm{deg/s}", KEY), ("by four degrees", r"0.0012\ \mathrm{deg/s} \times 3600\ \mathrm{s} = 4.3^\circ", BAD)], 0, .9, 1.5, 60)

    def p_mod_5(self, t):
        self.top("parameters from the Allan deviation")
        self.spec(t, [("The Allan deviation gave", "N", "output equation", SENSE), ("three parameters", "K", "bias equation", POWER), ("Where does the third", "B", "?", KEY)], -3.0, -.6, 3.4, 1.0, 1.15, 50)

    def p_mod_6(self, t):
        tt = np.geomspace(1, 1500, 80)
        a = np.sqrt(N ** 2 / tt + K ** 2 * tt / 3)
        b = np.sqrt(N ** 2 / tt + (.664 * 6e-4) ** 2 + K ** 2 * tt / 3)
        P = self.axes_()
        t.at("With N and K only", Create(self.curve(P, tt, a, SENSE, 7)), FadeIn(T("N and K", 4.2, 1.3, 42, SENSE)), rt=.8)
        t.at("a wide flat region", Create(self.curve(P, tt, b, KEY, 7)), FadeIn(T("wide flat region", 4.2, .4, 40, KEY)), rt=.8)
        t.at("an optional third term", FadeIn(T("optional third term", 4.2, -.9, 36, GOOD)))

    def p_mod_7(self, t):
        self.show([FadeIn(self.title_("first-order Gauss–Markov process"))], rt=.4)
        t.at("a restoring term", FadeIn(tex(r"\dot b = -\frac{1}{T_B}\,b + \eta_B", size=62, color=KEY).move_to([0, 1.1, 0])))
        t.at("its variance remains finite", FadeIn(self.strip(-.6, GM, GOOD, "bias", 1.6)))
        t.at("a correlation time", FadeIn(tex(r"T_B:\ \text{correlation time}", size=48).move_to([0, -2.2, 0])))

    def p_mod_8(self, t):
        self.top("example: ADIS16465-1, X and Y gyro axes")
        self.spec(t, [("three degrees per hour", "bias instability B", "3 deg/h", KEY), ("one hundred and six seconds", "correlation time", "106 s", KEY)], -4.4, .9, 4.4, .9, 1.2, 46)
        t.at("it needs tuning", FadeIn(T("uncertain choice, needs tuning", 0, -1.6, 40, BAD)))
        t.at("it needs tuning", FadeIn(T("Hu et al. 2026", 0, -2.4, 32, GREY_B)))

    def p_mod_9(self, t):
        self.show([FadeIn(T("more terms?", 0, 1.0, 52, KEY))], rt=.3)
        t.at("every detail", FadeIn(T("until every detail fits", 0, -.4, 44)))

    def p_mod_10(self, t):
        self.top("cost of additional terms")
        self.points(t, [("a part of the detail is random", "random detail of this record", BAD), ("adds parameters", "more parameters to identify", BAD), ("costs computing time", "more states, more computing time", BAD), ("the smallest model", "smallest model within the confidence", GOOD)], -5.0, 1.2, 1.05, 44)

    def p_mod_11(self, t):
        self.top("key points")
        self.points(t, [("White noise and a bias", "standard: white noise, random walk"), ("A Gauss Markov process", "flat region: Gauss–Markov process"), ("The complexity is limited", "complexity limited by the data", GOOD)], -5.0, 1.0, 1.2, 46)

    # ============================================================ 3 - discretisation
    def p_disc_1(self, t):
        self.top("from the equations to the simulation")
        self.flow(t, [("continuous in time", "continuous", SENSE), ("discrete steps", "discrete, Δt", KEY)], .8, -4.6, 4.6, 1.3, 1.6, 44)
        t.at("the most frequent source", FadeIn(T("noise: most frequent source of errors", 0, -1.2, 42, BAD)))

    def p_disc_2(self, t):
        self.top("two different quantities")
        self.spec(t, [("are densities", "N and K", "densities, property of the sensor", GOOD), ("a standard deviation per sample", "σ per sample", "depends on the step size", KEY)], -5.4, -1.4, 5.8, .8, 1.3, 44)

    def p_disc_3(self, t):
        self.show([FadeIn(self.block("1000 Hz, σ", (-3.2, .9), SENSE, 4.6, 1.2, 46)), FadeIn(self.block("100 Hz, σ", (3.2, .9), KEY, 4.6, 1.2, 46))], rt=.3)
        t.at("the same sensor", FadeIn(T("the same sensor?", 0, -.8, 50, KEY)))

    def p_disc_4(self, t):
        self.top("average over 1 s, equal σ per sample")
        self.spec(t, [("one thousand independent", "1000 Hz", "1000 samples", SENSE), ("only one hundred", "100 Hz", "100 samples", KEY)], -3.4, .6, 3.8, 1.1, 1.05, 46)
        t.at("the square root of ten", FadeIn(tex(r"\frac{N_{100}}{N_{1000}} = \sqrt{10} = 3.2", size=64, color=BAD).move_to([0, -1.6, 0])))

    def p_disc_5(self, t):
        self.top("scaling with the step size")
        self.spec(t, [("the standard deviation of a sample", "σ per sample", "scaled, density constant", SENSE), ("The increments of the bias", "bias increments", "opposite direction", POWER)], -5.2, -.6, 5.6, .8, 1.25, 44)
        t.at("in the text of the lab", FadeIn(T("both rules: lab text, task 5", 0, -1.8, 40, GREY_A)))

    def p_disc_6(self, t):
        self.top("derivation: review question")
        self.points(t, [("is the reference", "reference: Markley and Crassidis, §4.7"), ("the limit", "check: limit for step size → 0", GOOD)], -5.0, .8, 1.3, 46)

    def p_disc_7(self, t):
        self.top("units")
        self.spec(t, [("radians per square root second", "N", "rad/√s", SENSE), ("the power of three halves", "K", "rad/√s³", POWER), ("a rate in radians per second", "σ, increments", "rad/s", GOOD)], -4.0, .6, 4.2, 1.1, 1.1, 46)
        t.at("Every other combination", FadeIn(T("wrong power of Δt: wrong unit", 0, -2.2, 40, BAD)))

    def p_disc_8(self, t):
        self.top("magnitude, datasheet value")
        self.eqs(t, [("four point nine times", r"0.0028\ \frac{\mathrm{deg}}{\sqrt{\mathrm{s}}} = 4.9 \times 10^{-5}\ \frac{\mathrm{rad}}{\sqrt{\mathrm{s}}}", KEY)], 0, .7, 1, 64)
        t.at("around one thousandth", FadeIn(T("about 0.001: conversion to rad missing", 0, -1.3, 42, BAD)))

    def p_disc_9(self, t):
        g, P = self.chart((-5.6, -2.0), 6.8, 4.2, (0, 60), (-.06, .06), None, "angle (deg)")
        x = np.linspace(0, 60, 600)
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45))), FadeIn(T("60 s", 1.2, -2.35, 30, GREY_B))], rt=.4)
        t.at("Over many runs", *[Create(self.curve(P, x[::6], a[::6], SENSE, 4)) for a in ANG], rt=1.2)
        t.at("the standard deviation", FadeIn(self.curve(P, x, N * np.sqrt(x), KEY, 7)), FadeIn(self.curve(P, x, -N * np.sqrt(x), KEY, 7)), FadeIn(tex(r"\sigma_\theta = N\sqrt{60\ \mathrm{s}}", size=52, color=KEY).move_to([4.2, .8, 0])))
        t.at("two hundredths of a degree", FadeIn(T("0.022 deg", 4.2, -.3, 44)))

    def p_disc_10(self, t):
        self.top("key points")
        self.points(t, [("are independent of the step", "N, K: independent of the step size"), ("The standard deviation per", "σ per sample: scaled"), ("with the units", "check 1: units", GOOD), ("with the integrated angle", "check 2: integrated angle", GOOD)], -4.8, 1.2, 1.05, 46)

    # ============================================================ 4 - Monte Carlo
    def p_mc_1(self, t):
        P = self.axes_()
        t.at("You compute its Allan", Create(self.curve(P, TAUS, RUNS[9], SENSE, 7)), FadeIn(T("simulated", 4.2, 1.3, 40, SENSE)), rt=1.0)
        t.at("over the measured one", Create(self.curve(P, TAUS, RUNS[10], KEY, 7)), FadeIn(T("“measured”", 4.2, .5, 40, KEY)), rt=1.0)
        t.at("On the right side", FadeIn(ok(DoubleArrow(P(1080, RUNS[10, -1]), P(1080, RUNS[9, -1]), buff=0, color=BAD, stroke_width=7, tip_length=.18))), FadeIn(T("factor 2.5", 4.2, -.7, 40, BAD)))

    def p_mc_2(self, t):
        P = self.axes_(lambda P: self.curve(P, TAUS, RUNS[9], SENSE, 7), lambda P: self.curve(P, TAUS, RUNS[10], KEY, 7))
        t.at("wrong", FadeIn(T("wrong model?", 4.2, .6, 44, KEY)))

    def p_mc_3(self, t):
        P = self.axes_(lambda P: self.curve(P, TAUS, RUNS[10], KEY, 7))
        t.at("a large random error", FadeIn(ok(Ellipse(width=1.4, height=2.2, color=BAD, stroke_width=6).move_to(P(800, 3.6e-4)))), FadeIn(T("few clusters", 4.2, 1.2, 40, BAD)))
        t.at("Even two records", Create(self.curve(P, TAUS, RUNS[1], GOOD, 7)), FadeIn(T("second record,", 4.2, 0, 36, GOOD)), FadeIn(T("same sensor", 4.2, -.6, 36, GOOD)), rt=1.0)

    def p_mc_4(self, t):
        P = self.axes_()
        t.at("twenty independent", FadeIn(T("20 realisations", 4.2, 1.3, 40, SENSE)))
        t.at("Each one has", FadeIn(T("same length, rate", 4.2, .5, 38)))
        t.at("a set of twenty curves", Create(self.runs(P), lag_ratio=.1), rt=1.6)

    def p_mc_5(self, t):
        P = self.axes_(self.runs)
        t.at("the values at one second", FadeIn(ok(Circle(.28, color=KEY, stroke_width=6).move_to(P(1, N)))), FadeIn(T("1 s: spread < 3 %", 4.0, 1.3, 38, KEY)))
        t.at("At eighteen minutes", FadeIn(ok(DoubleArrow(P(1300, RUNS[:, -1].min()), P(1300, RUNS[:, -1].max()), buff=0, color=BAD, stroke_width=7, tip_length=.18))), FadeIn(T("18 min: factor > 2", 4.2, .4, 38, BAD)))
        t.at("The parameters are the same", FadeIn(T("same parameters", 4.2, -.9, 40, GOOD)))

    def p_mc_6(self, t):
        P = self.axes_(self.runs)
        t.at("the range between", FadeIn(self.band(P, LO, HI)), FadeIn(T("5 to 95 %", 4.2, 1.3, 44, SENSE)), rt=.8)
        t.at("the measured curve over", Create(self.curve(P, TAUS, REAL, KEY, 7)), FadeIn(T("“measured”", 4.2, .4, 40, KEY)), rt=1.0)
        t.at("compatible with", FadeIn(T("compatible?", 4.2, -.8, 44)))

    def p_mc_7(self, t):
        self.top("number of realisations")
        t.at("the probability that", FadeIn(tex(r"p = \frac{n-1}{n+1}", size=66, color=KEY).move_to([-3.2, .7, 0])), FadeIn(T("between min and max", -3.2, -.6, 34, GREY_A)))
        t.at("nineteen divided by", FadeIn(tex(r"n = 20:\quad \frac{19}{21} = 90\,\%", size=60).move_to([3.0, .7, 0])))
        t.at("you'd need more runs", FadeIn(T("wider probability range: more runs", 0, -1.9, 40, BAD)))

    def p_mc_8(self, t):
        self.top("same processing")
        t.at("The measured and the", FadeIn(self.block("measured record", (-3.6, 1.0), KEY, 4.8, 1.0, 40)), FadeIn(self.block("simulated records", (-3.6, -.6), SENSE, 4.8, 1.0, 40)))
        t.at("with the same function", FadeIn(self.block("same function, same τ", (3.4, .2), GOOD, 5.4, 1.2, 40)), FadeIn(ok(arrow2([-1.1, 1.0, 0], [.6, .45, 0], WHITE, sw=7, tip=.2))), FadeIn(ok(arrow2([-1.1, -.6, 0], [.6, -.05, 0], WHITE, sw=7, tip=.2))))
        t.at("affects both sides equally", FadeIn(T("a bias of the function affects both", 0, -2.0, 40)))

    def p_mc_9(self, t):
        P = self.axes_()
        t.at("the distribution of the model", FadeIn(self.band(P, LO, HI)), Create(self.curve(P, TAUS, REAL, KEY, 7)), rt=1.0)
        t.at("Twenty realisations", FadeIn(T("20 realisations", 4.2, 1.2, 40, SENSE)))
        t.at("an envelope", FadeIn(T("5 to 95 %", 4.2, .4, 40, SENSE)))
        t.at("the same processing", FadeIn(T("same processing", 4.2, -.4, 40, GOOD)))

    # ============================================================ 5 - interpretation
    def p_diag_1(self, t):
        v = REAL.copy()
        v[16] = HI[16] * 1.015
        P = self.axes_(lambda P: self.band(P, LO, HI))
        t.at("the measured curve lies", Create(self.curve(P, TAUS, v, KEY, 7)), FadeIn(T("case 1", 4.2, 1.3, 46, KEY)), rt=1.0)
        t.at("a few points are outside", FadeIn(ok(Circle(.28, color=WHITE, stroke_width=6).move_to(P(TAUS[16], v[16])))), FadeIn(T("few points outside", 4.2, .4, 36)))

    def p_diag_2(self, t):
        self.top("case 1: expected for a correct model")
        self.points(t, [("one point in ten", "1 point in 10 outside on average", GOOD), ("the excursions occur in groups", "neighbours correlated: groups"), ("always in the centre", "always in the centre: suspicious", BAD)], -4.8, 1.0, 1.15, 44)

    def nok_(self, *new):
        return self.axes_(lambda P: self.band(P, np.maximum(LOK, 5.1e-5), HIK), *new, yr=(-4.3, -2.3))

    def p_diag_3(self, t):
        P = self.nok_()
        t.at("the measured curve rises", Create(self.curve(P, TAUS, REAL, KEY, 7)), FadeIn(T("case 2", 4.2, 1.3, 46, KEY)), rt=1.0)
        t.at("Which term", FadeIn(T("which term?", 4.2, .3, 42)))

    def p_diag_4(self, t):
        P = self.nok_(lambda P: self.curve(P, TAUS, REAL, KEY, 7))
        t.at("K is too small", FadeIn(T("K too small", 4.2, 1.3, 42, BAD)))
        t.at("by more than a factor", FadeIn(ok(DoubleArrow(P(1200, NOK[:, -1].mean()), P(1200, REAL[-1]), buff=0, color=BAD, stroke_width=7, tip_length=.18))), FadeIn(T("factor > 2", 4.2, .4, 42)))
        t.at("trust an old bias", FadeIn(T("bias trusted too long", 4.1, -.8, 34, GREY_A)))

    def p_diag_5(self, t):
        P = self.axes_(lambda P: self.band(P, LO2, HI2), yr=(-4, -2.2))
        t.at("runs parallel", Create(self.curve(P, TAUS, REAL, KEY, 7)), FadeIn(T("case 3", 4.2, 1.3, 46, KEY)), rt=1.0)
        t.at("Then N is too large", FadeIn(T("N too large", 4.2, .4, 42, BAD)))
        t.at("almost ninety percent", FadeIn(T("≈ 90 % outside", 4.2, -.6, 38)))

    def p_diag_6(self, t):
        g, P = self.allan_axes(w=7.0, xr=(-3, .5), yr=(-3, -.7))
        x = np.geomspace(.001, 3, 60)
        a = N / np.sqrt(x)
        p = ok(Polygon(*[P(u, 1.1 * v) for u, v in zip(x, a)], *[P(u, .9 * v) for u, v in zip(x[::-1], a[::-1])], color=SENSE, stroke_width=3, fill_color=SENSE, fill_opacity=.35))
        self.show([FadeIn(g), FadeIn(p), FadeIn(T("sketch", 5.0, 2.45, 32, GREY_B))], rt=.4)
        t.at("the deviation is limited", Create(self.curve(P, x, a / np.sqrt(1 + (.009 / x) ** 1.3), KEY, 7)), FadeIn(T("case 4", 4.2, 1.3, 46, KEY)), rt=1.0)
        t.at("Your configuration record", FadeIn(T("see configuration", 4.2, .3, 38)), FadeIn(T("of Module 3", 4.2, -.3, 38)))

    def p_diag_7(self, t):
        self.show([FadeIn(T("deviation without an explanation", 0, 1.1, 46, BAD))], rt=.3)
        t.at("be adjusted", FadeIn(T("adjust the parameters?", 0, -.4, 48, KEY)))

    def p_diag_8(self, t):
        self.top("acceptance criterion")
        self.points(t, [("Either the curve", "inside the envelope", GOOD), ("the report names the cause", "or: the report names the cause", GOOD), ("a curve fit", "adjustment without a cause: curve fit", BAD)], -5.0, 1.0, 1.2, 46)

    def p_diag_9(self, t):
        self.top("a testable cause")
        self.flow(t, [("If you suspect", "hypothesis: temperature", KEY), ("repeat the measurement", "check, repeat", SENSE), ("the hypothesis is confirmed", "confirmed or rejected", GOOD)], .3, -6.0, 6.0, 1.7, .8, 38)

    def p_diag_10(self, t):
        self.top("deviation and cause")
        self.spec(t, [("points to K", "long τ", "K", POWER), ("a parallel shift", "parallel shift, left", "N", SENSE), ("short cluster times", "very short τ", "sensor configuration", KEY)], -4.8, .4, 5.0, 1.1, 1.1, 46)
        t.at("a testable cause", FadeIn(T("every other excursion: testable cause", 0, -2.2, 40, GOOD)))

    # ============================================================ 6 - limits
    def p_lim_1(self, t):
        self.show([FadeIn(self.board((-4.2, -.1), 1.0, on=("imu",)))], rt=.3)
        self.points(t, [("for a sensor at rest", "verified at rest", GOOD), ("a constant temperature", "at constant temperature", GOOD), ("For the use in flight", "in flight: ?", KEY)], -1.0, 1.1, 1.15, 46)

    def p_lim_2(self, t):
        self.top("not in the model")
        self.spec(t, [("Scale factor errors", "scale factor, alignment", "proportional to the rate", BAD), ("The vibration of the motors", "vibration", "more noise, shifted bias", BAD), ("the temperature changes", "temperature", "changes in flight", BAD)], -5.8, -.2, 5.8, 1.1, 1.15, 42)

    def p_lim_3(self, t):
        self.top("slew of 90 deg in one minute")
        self.spec(t, [("almost half a degree", "scale factor error 0.5 %", "0.45 deg", BAD), ("a few hundredths", "white noise", "0.02 deg", GOOD)], -5.0, 1.8, 5.0, .8, 1.25, 46)

    def p_lim_4(self, t):
        self.show([FadeIn(T("test: at rest", 0, 1.1, 48, SENSE)), FadeIn(T("operation: in flight", 0, .1, 48, KEY))], rt=.3)
        t.at("the value of the static", FadeIn(T("value of the static model?", 0, -1.3, 46)))

    def p_lim_5(self, t):
        self.top("lower limit of the error")
        t.at("the lower limit", FadeIn(ok(Rectangle(width=1.6, height=.6, stroke_width=0, fill_color=SENSE, fill_opacity=1).move_to([-3.0, -1.5, 0]))), FadeIn(T("at rest", -3.0, -2.2, 36, SENSE)))
        t.at("five times larger", FadeIn(ok(Rectangle(width=1.6, height=.6, stroke_width=0, fill_color=SENSE, fill_opacity=1).move_to([.2, -1.5, 0]))), FadeIn(ok(Rectangle(width=1.6, height=2.4, stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([.2, 0, 0]))), FadeIn(T("in flight", .2, -2.2, 36)))
        t.at("from the vehicle", FadeIn(T("from the vehicle", 3.6, .1, 40, BAD)))
        t.at("not from the sensor", FadeIn(T("from the sensor", 3.6, -1.5, 40, SENSE)))

    def p_lim_6(self, t):
        self.top("constant bias after power-on")
        self.points(t, [("cancels in the Allan", "cancels in the Allan variance", BAD), ("the initial uncertainty", "filter: initial uncertainty of the bias", KEY), ("half a degree per second", "datasheet: ±0.5 deg/s")], -5.0, 1.0, 1.2, 46)

    def p_lim_7(self, t):
        self.top("difference from the datasheet")
        self.spec(t, [("first check the units", "first", "check the units", KEY), ("a typical value", "datasheet", "typical value of the product"), ("one device on one board", "your value", "one device on one board", GOOD)], -5.0, -1.4, 5.2, 1.0, 1.15, 44)

    def p_lim_8(self, t):
        self.top("value for the filter")
        self.points(t, [("use the measured value", "measured value of your device", GOOD), ("a margin is added", "flight project: plus margin"), ("The size of this margin", "document the size of the margin")], -4.6, 1.0, 1.2, 46)

    def p_lim_9(self, t):
        self.top("statement of validity")
        self.points(t, [("valid at rest", "at rest"), ("in the temperature range", "in the temperature range of the test"), ("up to one tenth", "for τ up to T/10")], -4.4, 1.0, 1.2, 46)

    # ============================================================ 7 - filter
    def p_qd_1(self, t):
        self.top("single-axis model")
        t.at("the angle and the bias", FadeIn(tex(r"\mathbf{x} = \begin{bmatrix} \theta \\ b \end{bmatrix}", size=64).move_to([-3.6, .3, 0])))
        t.at("The angle is propagated", FadeIn(tex(r"\dot{\hat\theta} = \omega_{\mathrm{meas}} - \hat b", size=66, color=KEY).move_to([2.4, .3, 0])))

    def qd_(self, corner=False, y=0.0):
        c = r"\blacksquare" if corner else r"\cdot"
        return ok(tex(r"\mathbf{Q}_d = \begin{bmatrix} \blacksquare & %s \\ %s & \blacksquare \end{bmatrix}" % (c, c), size=70, color=KEY).move_to([0, y, 0]))

    def p_qd_2(self, t):
        self.top("two noise sources")
        t.at("The white noise enters", FadeIn(self.block("white noise", (-4.2, 1.0), SENSE, 3.8, .9, 40)), FadeIn(ok(arrow2([-2.2, 1.0, 0], [-.6, 1.0, 0], WHITE, sw=7, tip=.2))), FadeIn(T("angle", .7, 1.0, 44)))
        t.at("the driving noise enters", FadeIn(self.block("driving noise", (-4.2, -.4), POWER, 3.8, .9, 40)), FadeIn(ok(arrow2([-2.2, -.4, 0], [-.6, -.4, 0], WHITE, sw=7, tip=.2))), FadeIn(T("bias", .7, -.4, 44)))
        t.at("more than two entries", FadeIn(self.qd_(True).scale(.8).move_to([4.2, .3, 0])))

    def p_qd_3(self, t):
        self.show([FadeIn(self.qd_(True, 1.0))], rt=.3)
        t.at("correlated", FadeIn(T("why are the errors correlated?", 0, -.9, 46)))

    def p_qd_4(self, t):
        self.top("the bias is integrated into the angle")
        self.flow(t, [("the bias is integrated", "bias changes", POWER), ("a part of this change", "part of it in the angle", SENSE), ("in both states", "correlated errors", KEY)], .6, -6.0, 6.0, 1.6, .8, 38)
        t.at("otherwise the filter", FadeIn(T("needed to estimate the bias from the angle", 0, -1.4, 40, GOOD)))

    def p_qd_5(self, t):
        self.top("numerical method: Van Loan")
        self.flow(t, [("the system matrix", "model, densities, Δt", SENSE), ("The output is", "Van Loan", KEY), ("the discrete process noise", "Q_d", GOOD)], .3, -6.0, 6.0, 1.6, .9, 42)

    def p_qd_6(self, t):
        self.top("two ways, one result")
        t.at("solved by hand", FadeIn(self.block("Van Loan", (-3.2, .9), SENSE, 4.4, 1.1, 44)), FadeIn(self.block("by hand", (3.2, .9), KEY, 4.4, 1.1, 44)))
        t.at("a relative error of ten", FadeIn(tex(r"\text{relative error} \le 10^{-12}", size=60, color=GOOD).move_to([0, -1.0, 0])))

    def p_qd_7(self, t):
        self.show([FadeIn(T("function: available", 0, 1.1, 48, GOOD))], rt=.3)
        t.at("a derivation by hand", FadeIn(T("why a derivation by hand?", 0, -.4, 48, KEY)))

    def p_qd_8(self, t):
        self.top("benefit of the derivation")
        self.points(t, [("an independent verification", "independent verification", GOOD), ("how each entry depends", "effect of the step size"), ("may be neglected", "terms that may be neglected")], -4.4, 1.0, 1.2, 46)

    def p_qd_9(self, t):
        self.top("configuration file for Module 6")
        self.flow(t, [("Per axis, it contains", "parameters, units", KEY), ("The filter reads", "filter", SENSE)], .8, -4.6, 4.6, 1.3, 1.4, 42)
        t.at("a new measurement updates", FadeIn(T("new sensor: new file, same software", 0, -1.2, 42, GOOD)))

    def p_qd_10(self, t):
        self.top("key points")
        self.points(t, [("determine the discrete", "N, K and Δt determine the matrix"), ("correlated entries", "correlated entries"), ("an independent derivation", "independent derivation", GOOD), ("a configuration file", "configuration file with units", GOOD)], -4.6, 1.2, 1.05, 46)

    # ============================================================ 8 - summary
    def p_recap_1(self, t):
        self.top("model")
        self.eqs(t, [("white noise and a bias", r"\omega_{\mathrm{meas}} = \omega + b + \eta_v,\qquad \dot b = \eta_u", KEY)], 0, .8, 1, 64)
        t.at("Gauss Markov", FadeIn(T("optional: Gauss–Markov process", 0, -.7, 42)))
        t.at("your own sensor", FadeIn(T("parameters: your own sensor", 0, -1.6, 42, GOOD)))

    def p_recap_2(self, t):
        P = self.axes_()
        t.at("twenty realisations", FadeIn(self.band(P, LO, HI)), Create(self.curve(P, TAUS, REAL, KEY, 7)), FadeIn(T("20 realisations", 4.2, 1.2, 40, SENSE)), rt=1.0)
        t.at("Every excursion", FadeIn(T("excursion: cause", 4.2, .2, 40, KEY)))

    def p_recap_3(self, t):
        self.top("additional items in the error budget")
        self.points(t, [("The initial bias", "initial bias"), ("the scale factor", "scale factor"), ("the vibration", "vibration"), ("the temperature in flight", "temperature in flight")], -3.0, 1.2, 1.05, 48)

    def p_recap_4(self, t):
        self.top("general procedure")
        self.flow(t, [("Identify the parameters", "identify", SENSE), ("simulate the model", "simulate", KEY), ("compare the distributions", "compare", GOOD)], .8, -5.4, 5.4, 1.2, .9, 44)
        t.at("a magnetometer", FadeIn(T("magnetometer, reaction wheel, star tracker", 0, -1.2, 40, GREY_A)))

    def p_recap_5(self, t):
        self.top("lab in Module 5")
        self.points(t, [("four to six hours", "4 to 6 h"), ("a table of the units", "start with a table of the units", GOOD), ("the integrated angle", "then the test with the integrated angle", GOOD)], -4.8, 1.0, 1.2, 46)

    def p_recap_6(self, t):
        self.top("next video: MEKF on a microcontroller")
        self.points(t, [("the port from Python", "port from Python to C"), ("the numerical verification", "numerical verification"), ("the processing time", "processing time"), ("the test of the accuracy", "accuracy against a reference")], -4.0, 1.2, 1.05, 46)
