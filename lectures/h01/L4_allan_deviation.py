"""h01.L4 - IMU logging and Allan deviation: the pictures.

The words are in L4_allan_deviation.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). No code is shown: the learner writes the analysis. All curves are simulated
and marked. Sources: L4_allan_deviation.sources.md.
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
RNG = np.random.default_rng(5)
quiet_gyro(RNG)                                                                    # the file of the lecture is the second one
FILE = quiet_gyro(RNG)
VAL = adev(FILE, TAUS)
LOW = TAUS[VAL.argmin()]
SPIKE = N * np.sqrt(GYRO_HZ) * RNG.standard_normal(int(GYRO_T * GYRO_HZ)) / 4                       # a quiet gyro and one spike
SPIKE[40000] += 10.
SVAL = adev(SPIKE, TAUS[:-6])
# the numbers that the voice says
assert abs(np.interp(100, TAUS, VAL) - N / 10) < 3e-5 and 230 < LOW < 270 and round(VAL.min(), 4) == .0003 and .05 / VAL.min() > 100
assert .3 < (1000 / 3) ** .05 - 1 < .36 and round(N * 60, 2) == .17 and round(N * np.sqrt(600), 2) == .07 and round(N * np.sqrt(600) * 60) == 4
assert abs(np.polyfit(np.log10(TAUS[:-6]), np.log10(SVAL), 1)[0] + .5) < .03                        # one spike looks like noise: slope -1/2
assert round(100 / np.sqrt(2 * 9)) == 24 and 100 / np.sqrt(2 * 2) == 50 and 180 / 10 == 18
_r = np.random.default_rng(3)
NOISE = np.convolve(_r.standard_normal(408), np.ones(9) / 3, "valid")


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {}

    # ------------------------------------------------------------------ helpers
    def line_(self, P, slope, tau0, s0, t0, t1, c, sw=7, dashed=True):
        """A straight line of the given slope through (tau0, s0) in the log-log picture."""
        m = Line(P(t0, s0 * (t0 / tau0) ** slope), P(t1, s0 * (t1 / tau0) ** slope), color=c, stroke_width=sw)
        return ok(DashedVMobject(m, num_dashes=24) if dashed else m)

    def curve_(self, vals=None, taus=None, color=KEY, **kw):
        g, P = self.allan_axes(**kw)
        return g, P, self.curve(P, TAUS if taus is None else taus, VAL if vals is None else vals, color, 7)

    def record(self, y, o=(-6.0, -1.6), w=12.0, h=3.4, color=SENSE, yr=(-1, 1)):
        g, P = self.chart(o, w, h, (0, 3), yr, None, "rate")
        g.add(T("3 h", o[0] + w - .3, o[1] - .25, 30, GREY_B))
        return g, P, self.curve(P, np.linspace(0, 3, len(y)), y, color, 4)

    @staticmethod
    def drift(x):
        return .45 * np.sin(1.3 * x + .4) + .2 * np.sin(3.1 * x + 2)

    # ============================================================ 0 - scope of the lab
    def p_open_1(self, t):
        self.top("Module 4: IMU logging and Allan deviation")
        self.flow(t, [("record the output", "record at rest, 1 to 3 h", SENSE), ("you determine its noise", "Allan deviation", KEY), ("from this log", "noise parameters", GOOD)], .2, -6.0, 6.0, 1.7, .9, 40)

    def p_open_2(self, t):
        self.top("two numbers per axis for the filter of Module 6")
        self.spec(t, [("The density of the white noise", "white noise density", "typical value in the datasheet", KEY), ("the strength of the bias drift", "bias drift", "often not specified", BAD)], -5.6, -.6, 5.8, .9, 1.3, 44)

    def p_open_3(self, t):
        self.top("contents")
        self.points(t, [("defines the Allan variance", "definition of the Allan variance"), ("the noise processes", "noise processes, extraction"), ("the validation", "validation of the software"), ("the setup", "setup, artefacts, confidence")], -4.4, 1.2, 1.05, 44)

    def p_open_4(self, t):
        self.top("example: attitude sensor of a balloon payload")
        self.spec(t, [("three to four hours", "flight duration", "3 to 4 h"), ("on an optical table", "test setup", "at rest on an optical table", SENSE), ("from the slope", "identification", "slope of the Allan deviation", KEY)], -5.4, -.8, 5.6, 1.0, 1.15, 44)
        t.at("from the slope", FadeIn(T("Nirmal et al. 2016", 0, -2.5, 32, GREY_B)), rt=.3)

    def p_open_5(self, t):
        self.top("objectives")
        self.points(t, [("explain what", "explain what the Allan deviation measures"), ("assign the slopes", "assign slopes to noise processes"), ("convert the parameters", "convert the parameters into other units"), ("plan a static", "plan a static measurement"), ("how reliable", "state the confidence of the result", GOOD)], -5.0, 1.4, .95, 42)

    # ============================================================ 1 - definition
    def p_def_1(self, t):
        x = np.linspace(0, 3, 400)
        g, P, c = self.record(.18 * NOISE)
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("the mean and the standard", FadeIn(ok(Line(P(0, 0), P(3, 0), color=KEY, stroke_width=7))), FadeIn(ok(DashedLine(P(0, .2), P(3, .2), color=KEY, stroke_width=5))), FadeIn(ok(DashedLine(P(0, -.2), P(3, -.2), color=KEY, stroke_width=5))), FadeIn(T("mean ± σ", -3.6, 2.4, 40, KEY)))
        t.at("a complete description", FadeIn(T("complete for white noise only", 0, -2.4, 38, GREY_A)))

    def p_def_2(self, t):
        x = np.linspace(0, 3, 400)
        y = self.drift(x) + .12 * NOISE
        g, P, c = self.record(y)
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        m1, m2 = y[x < 1].mean(), y[x > 2].mean()
        t.at("the mean of the first hour", FadeIn(ok(Line(P(0, m1), P(1, m1), color=KEY, stroke_width=10))))
        t.at("the second one", FadeIn(ok(Line(P(1, y[(x > 1) & (x < 2)].mean()), P(2, y[(x > 1) & (x < 2)].mean()), color=KEY, stroke_width=10))))
        t.at("depends on the length", FadeIn(T("σ depends on the length of the log", 0, -2.4, 40, BAD)))

    def p_def_3(self, t):
        self.top("David Allan, 1966: atomic frequency standards")
        self.spec(t, [("with the mean of the whole", "standard deviation", "sample against overall mean", GREY_A), ("averages over neighbouring", "Allan deviation", "average against next average", KEY)], -5.6, -.6, 5.8, .7, 1.3, 44)

    def clusters(self, at_y=.2, n=6, names=True):
        y = [.3, -.15, .1, .45, .2, -.2]
        g, h = VGroup(), VGroup()
        for k in range(n):
            x = -4.5 + 1.8 * k
            g.add(Rectangle(width=1.8, height=2.4, color=GREY_D, stroke_width=4).move_to([x, at_y, 0]))
            h.add(Line([x - .8, at_y + 1.6 * y[k], 0], [x + .8, at_y + 1.6 * y[k], 0], color=KEY, stroke_width=10))
        return ok(g), ok(h), y

    def p_def_4(self, t):
        g, h, y = self.clusters(1.0)
        r = np.random.default_rng(1)
        x = np.linspace(-5.4, 5.4, 360)
        w = np.array([1.0 + 1.6 * y[min(5, int((v + 5.4) / 1.8))] for v in x]) + .22 * r.standard_normal(360)
        s = ok(VMobject(color=SENSE, stroke_width=4).set_points_as_corners([[a, b, 0] for a, b in zip(x, w)]))
        self.show([FadeIn(s)], rt=.4)
        t.at("Divide the record", FadeIn(g), FadeIn(ok(DoubleArrow([-5.4, 2.45, 0], [-3.6, 2.45, 0], buff=0, color=WHITE, stroke_width=5, tip_length=.18))), FadeIn(tex(r"\tau", size=44).move_to([-4.5, 2.68, 0])))
        t.at("Average the angular rate", FadeIn(h))
        t.at("compute half of their mean", FadeIn(tex(r"\sigma^2(\tau) = \tfrac{1}{2}\left\langle(\bar\omega_{k+1}-\bar\omega_k)^2\right\rangle", size=62, color=KEY).move_to([0, -1.3, 0])))
        t.at("its square root", FadeIn(T("σ(τ): Allan deviation", 0, -2.5, 40)))

    def p_def_5(self, t):
        self.show([FadeIn(tex(r"\sigma^2(\tau) = \tfrac{1}{2}\left\langle(\bar\omega_{k+1}-\bar\omega_k)^2\right\rangle", size=66).move_to([0, .9, 0]))], rt=.3)
        t.at("factor of one half", FadeIn(T("why 1/2?", 0, -.9, 52, KEY)))

    def p_def_6(self, t):
        self.top("independent averages with equal variance")
        self.eqs(t, [("is twice as large", r"\mathrm{Var}(\bar\omega_{k+1}-\bar\omega_k) = 2\,\mathrm{Var}(\bar\omega)"), ("corrects this", r"\tfrac{1}{2}\cdot 2\,\mathrm{Var}(\bar\omega) = \mathrm{Var}(\bar\omega)", KEY)], 0, 1.0, 1.4, 60)
        t.at("for white noise", FadeIn(T("white noise: Allan deviation = σ of the average", 0, -1.8, 40, GOOD)))

    def p_def_7(self, t):
        self.top("constant bias")
        t.at("A constant bias", FadeIn(tex(r"(\bar\omega_{k+1} + b) - (\bar\omega_k + b) = \bar\omega_{k+1} - \bar\omega_k", size=60, color=KEY).move_to([0, .9, 0])))
        self.points(t, [("nothing about the initial bias", "initial bias: not visible in the curve", BAD), ("the filter has to estimate it", "estimated by the filter", GOOD)], -4.4, -.8, 1.05, 42)

    def p_def_8(self, t):
        g, P, c = self.curve_(w=8.4)
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("many values of tau", FadeIn(VGroup(*[Dot(P(a, b), radius=.09, color=KEY) for a, b in zip(TAUS, VAL)])), FadeIn(T("cluster time τ", 4.9, -2.0, 34, GREY_A)), FadeIn(T("σ(τ) in deg/s", -3.6, 2.4, 34, GREY_A)))
        t.at("The result is a curve", Create(c), rt=1.2)

    def p_def_9(self, t):
        self.top("key points")
        t.at("half the mean squared", FadeIn(tex(r"\sigma^2(\tau) = \tfrac{1}{2}\left\langle(\bar\omega_{k+1}-\bar\omega_k)^2\right\rangle", size=62, color=KEY).move_to([0, 1.3, 0])))
        self.points(t, [("It converges", "converges in the presence of a drift", GOOD), ("a constant bias cancels", "constant bias cancels"), ("it separates processes", "separates the time scales", GOOD)], -4.6, 0, 1.0, 42)

    # ============================================================ 2 - processes and slopes
    def p_proc_1(self, t):
        g, P = self.allan_axes(w=8.4)
        self.show([FadeIn(g), FadeIn(T("σ(τ) in deg/s", -3.6, 2.4, 34, GREY_A)), FadeIn(T("τ", 3.9, -2.2, 40, GREY_A))], rt=.4)
        t.at("Three of them", FadeIn(self.line_(P, -.5, 1, N, 1, 60, SENSE)), FadeIn(self.line_(P, 0, 1, N / 60 ** .5, 60, 300, KEY)), FadeIn(self.line_(P, .5, 300, N / 60 ** .5, 300, 1500, POWER)))

    def p_proc_2(self, t):
        g, P = self.allan_axes(w=7.0)
        self.show([FadeIn(g)], rt=.4)
        t.at("white noise of the", FadeIn(T("white noise", 4.4, 1.9, 42, SENSE)))
        t.at("The Allan deviation is", FadeIn(tex(r"\sigma = \frac{N}{\sqrt{\tau}}", size=64, color=SENSE).move_to([4.4, .6, 0])))
        t.at("a straight line", Create(self.line_(P, -.5, 1, N, 1, 780, SENSE, dashed=False)), FadeIn(T("slope −1/2", 4.4, -.8, 42)), rt=1.0)

    def p_proc_3(self, t):
        g, P = self.allan_axes(w=7.0)
        self.show([FadeIn(g), FadeIn(self.line_(P, -.5, 1, N, 1, 780, SENSE, dashed=False))], rt=.4)
        t.at("two point eight thousandths", FadeIn(Dot(P(1, N), radius=.15, color=KEY)), FadeIn(T("1 s: 0.0028 deg/s", 4.0, 1.5, 38, KEY)))
        t.at("ten times smaller", FadeIn(Dot(P(100, N / 10), radius=.15, color=KEY)), FadeIn(T("100 s: 0.00028 deg/s", 4.0, .5, 38, KEY)))

    def p_proc_4(self, t):
        g, P = self.allan_axes(w=7.0)
        self.show([FadeIn(g), FadeIn(self.line_(P, -.5, 1, N, 1, 780, SENSE, dashed=False))], rt=.3)
        t.at("white noise only", FadeIn(T("white noise only?", 4.2, .9, 42, KEY)))

    def p_proc_5(self, t):
        g, P, c = self.curve_(w=7.0)
        self.show([FadeIn(g), FadeIn(self.line_(P, -.5, 1, N, 1, 780, SENSE)), FadeIn(self.fake((5.0, 2.45)))], rt=.3)
        t.at("any accuracy", FadeIn(T("unlimited accuracy", 4.3, 1.2, 36, SENSE)))
        t.at("No real gyroscope", Create(c), FadeIn(T("real gyroscope", 4.3, .3, 38, KEY)), rt=1.0)

    def p_proc_6(self, t):
        g, P = self.allan_axes(w=7.0)
        self.show([FadeIn(g), FadeIn(self.line_(P, -.5, 1, N, 1, 780, SENSE))], rt=.4)
        t.at("the rate random walk", FadeIn(T("rate random walk", 4.3, 1.9, 40, POWER)))
        t.at("The Allan deviation increases", FadeIn(tex(r"\sigma = K\sqrt{\frac{\tau}{3}}", size=64, color=POWER).move_to([4.4, .5, 0])), Create(self.line_(P, .5, 3, K, 80, 1500, POWER, dashed=False)), rt=1.0)
        t.at("the slope is plus one half", FadeIn(T("slope +1/2", 4.4, -.9, 42)))

    def p_proc_7(self, t):
        g, P = self.allan_axes(w=7.0)
        tt = np.geomspace(1, 1500, 80)
        s = np.sqrt(N ** 2 / tt + (.664 * 6e-4) ** 2 + K ** 2 * tt / 3)
        self.show([FadeIn(g), FadeIn(self.curve(P, tt, s, KEY, 7))], rt=.4)
        t.at("a flat region", FadeIn(self.line_(P, 0, 1, s.min(), 40, 600, WHITE)), FadeIn(T("slope 0", 4.4, 1.6, 42)))
        t.at("bias instability", FadeIn(T("bias instability", 4.4, .7, 42, KEY)))
        t.at("one over the frequency", FadeIn(tex(r"S(f) \propto \frac{1}{f}", size=60).move_to([4.4, -.7, 0])))

    def p_proc_8(self, t):
        self.top("independent processes")
        t.at("The variances of", FadeIn(tex(r"\sigma^2(\tau) = \frac{N^2}{\tau} + (0.664\,B)^2 + \frac{K^2\,\tau}{3}", size=64, color=KEY).move_to([0, .9, 0])))
        t.at("one process dominates", FadeIn(T("each range of τ: one dominant process", 0, -.9, 42)))
        t.at("several parameters", FadeIn(T("several parameters from one record", 0, -1.8, 42, GOOD)))

    def p_proc_9(self, t):
        g, P, c = self.curve_(w=7.0)
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("it lies at about four", FadeIn(Dot(P(LOW, VAL.min()), radius=.17, color=GOOD)), FadeIn(T("about 4 min", 4.3, 1.2, 42, GOOD)))
        t.at("three ten thousandths", FadeIn(T("0.0003 deg/s", 4.3, .3, 42, GOOD)))
        t.at("the best that you can do", FadeIn(T("best average", 4.3, -.9, 40)))

    def p_proc_10(self, t):
        self.top("slopes")
        self.spec(t, [("White noise has", "white noise, N", "−1/2", SENSE), ("bias instability", "bias instability, B", "0", KEY), ("rate random walk", "rate random walk, K", "+1/2", POWER)], -4.0, 2.4, 4.0, 1.2, 1.1, 46)
        t.at("the best bias estimate", FadeIn(T("minimum = best bias estimate by averaging", 0, -2.2, 38, GOOD)))

    # ============================================================ 3 - reading the parameters
    def read_(self, w=7.0):
        g, P, c = self.curve_(w=w)
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        return P

    def p_read_1(self, t):
        P = self.read_()
        t.at("the angle random walk", FadeIn(T("angle random walk", 4.2, 1.5, 36, SENSE)))
        t.at("You fit a line", FadeIn(self.line_(P, -.5, 1, N, 1, 500, SENSE)))
        t.at("at one second", FadeIn(Dot(P(1, N), radius=.17, color=SENSE)), FadeIn(T("N = line at 1 s", 4.2, .7, 40)))

    def p_read_2(self, t):
        P = self.read_()
        t.at("The rate random walk", FadeIn(T("rate random walk", 4.2, 1.5, 36, POWER)))
        t.at("The line has a slope", FadeIn(self.line_(P, .5, 3, K, 75, 1300, POWER)))
        t.at("at three seconds", FadeIn(T("K = line at 3 s", 4.2, .7, 40)), FadeIn(T("(below this diagram)", 4.2, 0, 32, GREY_A)))

    def p_read_3(self, t):
        self.show([FadeIn(T("N: line at 1 s", 0, 1.3, 50, SENSE)), FadeIn(T("K: line at 3 s", 0, .2, 50, POWER))], rt=.3)
        t.at("Why one second", FadeIn(T("why these two times?", 0, -1.3, 48, KEY)))

    def p_read_4(self, t):
        g, P = self.allan_axes(w=7.0, yr=(-5, -2.3))
        self.show([FadeIn(g), FadeIn(self.curve(P, TAUS, VAL, KEY, 7)), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("The lab asks you", FadeIn(T("review question", 4.4, 1.6, 40, KEY)))
        t.at("far outside", FadeIn(self.line_(P, .5, 3, K, 3, 1300, POWER)), FadeIn(Dot(P(3, K), radius=.17, color=POWER)))
        t.at("an extrapolation", FadeIn(T("extrapolation", 4.4, .6, 42, POWER)))

    def p_read_5(self, t):
        g, P = self.allan_axes(w=7.0, yr=(-5, -2.3))
        self.show([FadeIn(g), FadeIn(self.line_(P, .5, 3, K, 3, 1300, POWER, dashed=False))], rt=.4)
        t.at("If you let the slope", FadeIn(self.line_(P, .45, 1000, K * np.sqrt(1000 / 3), 3, 1300, BAD)))
        t.at("five hundredths", FadeIn(T("slope error 0.05", 4.3, 1.2, 40, BAD)))
        t.at("about a third", FadeIn(tex(r"\left(\tfrac{1000}{3}\right)^{0.05} = 1.34", size=54, color=BAD).move_to([4.3, 0, 0])))

    def p_read_6(self, t):
        self.top("bias instability B")
        t.at("divided by zero point", FadeIn(tex(r"B = \frac{\sigma_{\min}}{0.664}", size=68, color=KEY).move_to([0, 1.0, 0])))
        self.spec(t, [("if the curve has a flat", "flat minimum", "B is identified", GOOD), ("only the intersection", "two crossing lines", "B is not identified", BAD)], -4.8, .4, 4.8, -.9, 1.1, 44)

    def p_read_7(self, t):
        self.top("units")
        self.spec(t, [("Datasheets use degrees", "", "SI                datasheet", GREY_A), ("The angle random walk", "N", "rad/√s          deg/√h", SENSE), ("the bias instability in", "B", "rad/s            deg/h", KEY)], -4.0, -2.2, 4.4, 1.0, 1.15, 46)

    def p_read_8(self, t):
        self.top("conversion of N")
        self.eqs(t, [("the square root is sixty", r"\sqrt{3600\ \mathrm{s}} = 60\ \sqrt{\mathrm{s}}"), ("zero point one seven", r"0.0028\ \frac{\mathrm{deg/s}}{\sqrt{\mathrm{Hz}}} \times 60 = 0.17\ \frac{\mathrm{deg}}{\sqrt{\mathrm{h}}}", KEY)], 0, 1.0, 1.7, 60)

    def p_read_9(self, t):
        g, P = self.chart((-5.6, -1.9), 6.6, 4.0, (0, 60), (0, .18), "min", "angle, 1σ (deg)")
        x = np.linspace(0, 60, 80)
        self.show([FadeIn(g)], rt=.4)
        t.at("If you integrate", FadeIn(tex(r"\sigma_\theta = N\sqrt{t}", size=62, color=KEY).move_to([4.2, 1.6, 0])), Create(self.curve(P, x, N * np.sqrt(60 * x), SENSE, 7)), rt=1.2)
        t.at("zero point one seven", FadeIn(Dot(P(60, N * 60), radius=.15, color=KEY)), FadeIn(T("1 h: 0.17 deg", 4.2, .3, 40)))
        t.at("seven hundredths", FadeIn(Dot(P(10, N * np.sqrt(600)), radius=.15, color=KEY)), FadeIn(T("10 min: 0.07 deg", 4.2, -.6, 40)))

    def p_read_10(self, t):
        self.top("star tracker outage of 10 min")
        self.spec(t, [("it's four minutes of arc", "white noise", "4 arcmin", SENSE), ("The error of the bias", "bias error", "in addition, usually larger", BAD)], -4.8, -.4, 5.4, .8, 1.2, 46)
        t.at("limits the design", FadeIn(T("shows which parameter limits the design", 0, -1.9, 40, GOOD)))

    def p_read_11(self, t):
        self.top("key points")
        self.points(t, [("Fit lines", "fit lines with a prescribed slope"), ("Read N at one", "N at 1 s, K at 3 s"), ("from a flat minimum", "B from a flat minimum"), ("in SI units and", "SI and datasheet units", GOOD)], -4.4, 1.6, 1.15, 46)

    # ============================================================ 4 - validation
    def p_val_1(self, t):
        self.top("your own implementation")
        self.spec(t, [("With real data", "real data", "correct result unknown", BAD), ("With synthetic data", "synthetic data", "correct result known", GOOD)], -4.8, -.6, 5.2, .7, 1.3, 46)

    def p_val_2(self, t):
        g, P = self.allan_axes(w=6.6)
        tt = TAUS[:-3]
        r = np.random.default_rng(12)
        m = int(GYRO_T * GYRO_HZ)
        a = adev(N * np.sqrt(GYRO_HZ) * r.standard_normal(m), tt)
        b = adev(np.cumsum(5 * K / np.sqrt(GYRO_HZ) * r.standard_normal(m)), tt)
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("The first one is white", Create(self.curve(P, tt, a, SENSE, 7)), FadeIn(T("white noise", 4.2, 1.4, 42, SENSE)), rt=1.0)
        q = b > 1.05e-4
        t.at("The second one is", Create(self.curve(P, tt[q], b[q], POWER, 7)), FadeIn(T("random walk", 4.2, .5, 42, POWER)), rt=1.0)
        t.at("Both have the length", FadeIn(T("same length, rate", 4.0, -.8, 36)), FadeIn(T("as the real log", 4.0, -1.4, 36)))

    def p_val_3(self, t):
        self.top("acceptance criteria")
        self.spec(t, [("within five hundredths", "slope", "±0.05", KEY), ("within five percent", "N and K", "±5 %", KEY)], -3.4, 1.6, 3.8, .7, 1.2, 50)

    def p_val_4(self, t):
        self.show([FadeIn(T("slope: correct", 0, 1.3, 50, GOOD)), FadeIn(T("parameter: wrong", 0, .2, 50, BAD))], rt=.3)
        t.at("What does that", FadeIn(T("what kind of error?", 0, -1.3, 48, KEY)))

    def p_val_5(self, t):
        g, P = self.allan_axes(w=6.0)
        self.show([FadeIn(g), FadeIn(self.line_(P, -.5, 1, N, 1, 780, SENSE, dashed=False))], rt=.4)
        t.at("an error in the scaling", FadeIn(self.line_(P, -.5, 1, N * 1.414, 1, 1300, BAD)), FadeIn(T("scaling error", 4.0, 1.9, 42, BAD)))
        self.points(t, [("a forgotten factor", "factor 1/2"), ("a confusion of variance", "variance, deviation"), ("a wrong relation", "density, one sample")], 1.7, 1.0, .9, 36)
        t.at("only shifts the curve", FadeIn(T("only a shift", 4.0, -2.0, 40, KEY)))

    def p_val_6(self, t):
        self.top("cross-check")
        t.at("Established libraries", FadeIn(self.block("own function", (-3.2, .8), KEY, 4.6, 1.2, 44)), FadeIn(self.block("library", (3.2, .8), SENSE, 4.6, 1.2, 44)))
        t.at("not as a replacement", FadeIn(T("a check, not a replacement", 0, -.9, 42)))
        t.at("strong evidence", FadeIn(T("same data, same result: strong evidence", 0, -1.8, 42, GOOD)))

    def p_val_7(self, t):
        self.top("overlapping clusters")
        t.at("The clusters start", FadeIn(self.lane(1.0, [(k / 6 + .005, (k + 1) / 6 - .005) for k in range(6)], color=GREY_B)), FadeIn(T("consecutive clusters", -4.0, 1.6, 32, GREY_A)))
        t.at("at every sample", FadeIn(VGroup(*[self.lane(-.1 - .4 * k, [(.03 * k, .03 * k + 1 / 6)], color=KEY, h=.26)[1] for k in range(5)])), FadeIn(T("start at every sample", 2.6, -.7, 38, KEY)))
        t.at("one of the questions", FadeIn(T("review question: what does this change?", 0, -2.6, 38)))

    def p_val_8(self, t):
        self.top("implementation")
        self.eqs(t, [("ten point eight million", r"3\ \mathrm{h} \times 1\ \mathrm{kHz} = 10.8\ \text{million samples}"), ("from the integrated signal", r"\bar\omega_k = \frac{\theta(t_k+\tau) - \theta(t_k)}{\tau}", KEY)], 0, 1.1, 1.7, 58)
        t.at("only two values", FadeIn(T("two values per average", 0, -2.0, 42, GOOD)))

    def p_val_9(self, t):
        self.top("key points")
        self.points(t, [("with white noise", "test signals of known strength"), ("Check the slope", "check slope and magnitude"), ("Keep these tests", "keep the tests in the repository", GOOD)], -4.8, 1.4, 1.3, 46)

    # ============================================================ 5 - setup
    def p_setup_1(self, t):
        self.show([FadeIn(self.board((-4.2, -.1), 1.0, on=("imu",)))], rt=.3)
        self.points(t, [("a heavy surface", "heavy surface, no vibration", GOOD), ("away from fans", "no fans, no doors", GOOD), ("foot traffic", "no foot traffic", GOOD)], -1.0, 1.2, 1.15, 44)

    def p_setup_2(self, t):
        self.top("unattended operation")
        self.points(t, [("U S B only", "supply over USB only", GOOD), ("A lithium battery", "no battery without supervision", BAD), ("doesn't burn", "surface that does not burn", GOOD), ("don't cover it", "not covered", GOOD)], -4.4, 1.2, 1.05, 46)

    def p_setup_3(self, t):
        g, P = self.chart((-5.6, -1.9), 7.0, 4.0, (0, 30), (20, 40), "min", "temperature (°C)")
        x = np.linspace(0, 30, 80)
        self.show([FadeIn(g), FadeIn(self.curve(P, x, 24 + 10 * (1 - np.exp(-x / 5)), POWER, 7)), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("fifteen minutes", FadeIn(ok(DashedLine(P(15, 20), P(15, 40), color=KEY, stroke_width=6))), FadeIn(T("start of the log", 4.4, 1.3, 40, KEY)), FadeIn(T("after ≥ 15 min", 4.4, .6, 40, KEY)))
        t.at("depends on the temperature", FadeIn(T("bias = f(T)", 4.4, -.8, 44, POWER)))

    def p_setup_4(self, t):
        self.show([FadeIn(T("thermal drift", -3.2, .8, 48, POWER)), FadeIn(T("noise to be measured", 3.2, .8, 44, SENSE))], rt=.3)
        t.at("How large", FadeIn(T("ratio?", 0, -.8, 52, KEY)))

    def p_setup_5(self, t):
        self.top("thermal drift against the noise")
        self.eqs(t, [("five hundredths of a degree", r"0.005\ \frac{\mathrm{deg/s}}{\mathrm{K}} \times 10\ \mathrm{K} = 0.05\ \mathrm{deg/s}", POWER), ("The minimum of our", r"\sigma_{\min} = 0.0003\ \mathrm{deg/s}", KEY)], 0, 1.0, 1.5, 60)
        t.at("you measure the temperature", FadeIn(T("without warm-up: temperature, not noise", 0, -2.0, 42, BAD)))

    def p_setup_6(self, t):
        self.top("log the temperature with the rates")
        self.spec(t, [("With this channel", "with this channel", "thermal cause can be checked", GOOD), ("Without it", "without it", "only a guess", BAD)], -5.0, -.6, 5.6, .7, 1.3, 46)

    def p_setup_7(self, t):
        g, P, c = self.curve_(w=7.0)
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("minutes are sufficient", FadeIn(T("N: minutes", 4.2, 1.3, 44, SENSE)), FadeIn(self.line_(P, -.5, 1, N, 1, 60, SENSE)))
        t.at("The rate random walk", FadeIn(T("K: hours", 4.2, .3, 44, POWER)), FadeIn(self.line_(P, .5, 3, K, 300, 1300, POWER)))
        t.at("it recommends three", FadeIn(T("≥ 1 h, better 3 h", 4.2, -1.0, 42, KEY)))

    def p_setup_8(self, t):
        self.top("data quality before the analysis")
        self.points(t, [("Count the missing", "missing sequence numbers"), ("one sample in one thousand", "loss: at most 0.1 %"), ("each gap is listed", "every gap listed with its time"), ("Don't interpolate", "no silent interpolation", BAD)], -4.4, 1.2, 1.05, 46)

    def p_setup_9(self, t):
        self.top("the same elements in a test campaign")
        self.spec(t, [("replaces the warm-up", "warm-up", "thermal chamber", POWER), ("a seismic block", "heavy table", "seismic block", SENSE), ("the test report", "lab log", "test report", KEY)], -4.0, .4, 4.2, 1.1, 1.1, 46)
        t.at("all deviations", FadeIn(T("setup, environment, configuration, deviations", 0, -2.3, 38, GREY_A)))

    def p_setup_10(self, t):
        self.top("key points")
        self.points(t, [("A stable surface", "stable surface, USB supply"), ("fifteen minutes", "15 min warm-up, temperature channel"), ("three hours", "3 h of data"), ("Check the completeness", "completeness first", GOOD)], -4.8, 1.6, 1.15, 46)

    # ============================================================ 6 - artefacts
    def p_art_1(self, t):
        self.top("Greenhall 1987: when the curve misleads")
        t.at("Two of them", FadeIn(self.block("spike", (-3.2, .2), BAD, 4.6, 1.4, 48)), FadeIn(self.block("linear drift", (3.2, .2), POWER, 4.6, 1.4, 48)))

    def spike_(self):
        y = .1 * NOISE.copy()
        y[150] = .9
        return y

    def p_art_2(self, t):
        x = np.linspace(0, 3, 400)
        g, P = self.chart((-5.8, -1.8), 5.0, 3.6, (0, 3), (-.6, 1), None, "rate")
        h, Q = self.chart((.8, -1.8), 5.0, 3.6, (0, 3), (-.6, 1), None, "angle")
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("a single spike", Create(self.curve(P, x, self.spike_(), BAD, 4)), rt=1.0)
        t.at("it's a step", FadeIn(h), Create(self.curve(Q, x, np.where(x > x[150], .6, 0) + .02 * NOISE, BAD, 5)), rt=1.0)
        t.at("a slope of minus", FadeIn(T("Allan deviation: slope −1/2, like white noise", 0, -2.5, 38, KEY)))

    def p_art_3(self, t):
        g, P = self.allan_axes(w=7.0, yr=(-4, -1.8))
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("a clean straight line", Create(self.curve(P, TAUS[:-6], SVAL, BAD, 7)), rt=1.2)
        t.at("a plausible value", FadeIn(T("plausible N", 4.3, 1.1, 42)))
        t.at("describes the spike", FadeIn(T("N of the spike,", 4.3, .1, 40, BAD)), FadeIn(T("not of the sensor", 4.3, -.6, 40, BAD)))

    def p_art_4(self, t):
        g, P = self.allan_axes(w=7.0, yr=(-4, -1.8))
        self.show([FadeIn(g), FadeIn(self.curve(P, TAUS[:-6], SVAL, BAD, 7))], rt=.3)
        t.at("detect", FadeIn(T("how to detect it?", 4.3, .8, 42, KEY)))

    def p_art_5(self, t):
        g, P, c = self.record(self.spike_(), o=(-6.0, -1.9), h=3.6, color=SENSE, yr=(-.5, 1.1))
        self.show([FadeIn(self.title_("raw data first")), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("Plot the rate", FadeIn(g), Create(c), rt=1.2)
        t.at("A spike is visible", FadeIn(ok(Circle(.45, color=BAD, stroke_width=7).move_to(P(150 * 3 / 399, .9)))))

    def p_art_6(self, t):
        g, P = self.allan_axes(w=7.0, yr=(-4, -2.0))
        d = VAL ** 2 + (2.5e-3 / 1500 * TAUS) ** 2 / 2
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("a linear drift", Create(self.curve(P, TAUS, np.sqrt(d), KEY, 7)), FadeIn(T("linear drift", 4.3, 1.4, 42, POWER)), rt=1.2)
        t.at("a slope of plus one at", FadeIn(self.line_(P, 1, 1000, 2.5e-3 / 1.5 / np.sqrt(2), 150, 1500, POWER)), FadeIn(T("slope +1", 4.3, .5, 42, POWER)))
        t.at("must not be fitted", FadeIn(T("no fit for K here", 4.3, -.8, 40, BAD)))

    def p_art_7(self, t):
        self.top("treatment of a trend")
        self.points(t, [("You repeat", "repeat in a stable environment", GOOD), ("you remove the trend", "remove it with the measured temperature", GOOD), ("document this step", "document the step", GOOD), ("without a physical reason", "no removal without a physical reason", BAD)], -5.0, 1.2, 1.05, 44)

    def lowpass(self):
        r = np.random.default_rng(9)
        w = N * np.sqrt(1000) * r.standard_normal(200000)
        a, y, f = 1 - np.exp(-TAU * 42 / 1000), 0., np.empty(200000)
        for i, x in enumerate(w):
            y += a * (x - y)
            f[i] = y
        tt = np.array([1, 2, 3, 5, 8, 12, 20, 32, 50, 80, 130, 200, 320, 500, 800, 1300, 2000]) / 1000
        v = adev(f, tt, 1000.)
        assert abs(np.interp(.1, tt, v * np.sqrt(tt)) / N - 1) < .1 and v[0] < .3 * N / np.sqrt(tt[0])
        return tt, v

    def p_art_8(self, t):
        g, P = self.allan_axes(w=7.0, xr=(-3, .5), yr=(-3, -.7))
        tt, v = self.lowpass()
        self.show([FadeIn(g), FadeIn(self.line_(P, -.5, 1, N, .001, 3, SENSE)), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("the curve lies below", Create(self.curve(P, tt, v, KEY, 7)), rt=1.0)
        t.at("the low-pass filter", FadeIn(T("low pass on the chip", 4.2, 1.0, 36, KEY)))
        t.at("aren't independent", FadeIn(T("correlated samples", 4.2, .1, 36, BAD)))

    def p_art_9(self, t):
        g, P = self.allan_axes(w=7.0, xr=(-3, .5), yr=(-3, -.7))
        tt, v = self.lowpass()
        self.show([FadeIn(g), FadeIn(self.line_(P, -.5, 1, N, .001, 3, SENSE)), FadeIn(self.curve(P, tt, v, KEY, 7)), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("one tenth of a second", FadeIn(ok(DashedLine(P(.1, 1e-3), P(.1, .1), color=GOOD, stroke_width=6))), FadeIn(T("example: 42 Hz", 4.2, 1.3, 38)), FadeIn(T("fit from 0.1 s", 4.2, .5, 40, GOOD)))
        t.at("the range of each fit", FadeIn(T("report the fit range", 4.2, -.7, 38, KEY)))

    def p_art_10(self, t):
        self.top("artefacts")
        self.spec(t, [("A spike looks", "spike", "slope −1/2", BAD), ("a linear drift", "linear drift", "slope +1", POWER), ("the filter on the chip", "chip filter", "below the line at short τ", KEY)], -4.6, -.6, 5.0, 1.2, 1.1, 46)
        t.at("Always look", FadeIn(T("raw data and temperature first", 0, -2.2, 42, GOOD)))

    # ============================================================ 7 - confidence
    def p_conf_1(self, t):
        g, P, c = self.curve_(w=8.4)
        b = [m / GYRO_T for m in TAUS]
        e = 1 / np.sqrt(2 * np.maximum(GYRO_T / TAUS - 1, 1))
        bars = VGroup(*[Line(P(a, s * (1 - .98 * d)), P(a, s * (1 + d)), color=SENSE, stroke_width=5) for a, s, d in zip(TAUS, VAL, e) if s * (1 - d) > 1e-4])
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("millions of differences", FadeIn(T("many clusters", -2.4, 2.2, 38, GOOD)))
        t.at("only a few clusters", FadeIn(ok(bars)), FadeIn(T("few clusters", 4.7, 1.0, 38, BAD)))

    def p_conf_2(self, t):
        self.top("relative error of the Allan deviation")
        t.at("one divided by", FadeIn(tex(r"\varepsilon \approx \frac{1}{\sqrt{2\,(n-1)}}", size=72, color=KEY).move_to([0, .7, 0])))
        t.at("Greenhall calls it naive", FadeIn(T("“naive”; not for n < 4", 0, -1.1, 42, BAD)), FadeIn(T("Greenhall 1987, Eq. (5)", 0, -2.1, 32, GREY_B)))

    def p_conf_3(self, t):
        self.top("independent clusters and error")
        self.spec(t, [("With ten clusters", "n = 10", "24 %", GOOD), ("With three clusters", "n = 3", "50 %", BAD)], -2.8, 1.0, 2.8, .7, 1.2, 50)
        t.at("the error bar itself", FadeIn(T("n = 3: the error bar has no meaning", 0, -1.7, 40, BAD)))

    def p_conf_4(self, t):
        g, P, c = self.curve_(w=8.4)
        self.show([FadeIn(g), FadeIn(c)], rt=.3)
        t.at("Up to which", FadeIn(T("largest useful τ?", 4.2, 1.6, 42, KEY)))

    def p_conf_5(self, t):
        self.top("common limit")
        self.eqs(t, [("one tenth of the length", r"\tau_{\max} = \frac{T}{10}", KEY), ("eighteen minutes", r"\frac{3\ \mathrm{h}}{10} = 18\ \mathrm{min}")], 0, .9, 1.7, 64)
        t.at("no parameter should", FadeIn(T("no parameter from beyond this limit", 0, -2.2, 40, BAD)))

    def p_conf_6(self, t):
        g, P = self.allan_axes(w=8.4)
        r = np.random.default_rng(21)
        tt = TAUS[::2]
        S = [np.maximum(adev(quiet_gyro(r), tt), 1.05e-4) for _ in range(12)]
        q = [np.interp(a, tt, np.std(S, 0) / np.mean(S, 0)) for a in (60, 1000)]
        assert q[0] < .06 and q[1] > .2, q
        self.show([FadeIn(g), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("twelve records", *[Create(self.curve(P, tt, s, SENSE, 4)) for s in S], rt=1.2)
        t.at("Up to one minute", FadeIn(T("1 min: equal", 1.0, 2.2, 38, GOOD)))
        t.at("At eighteen minutes", FadeIn(T("18 min: different", 4.4, 1.2, 38, BAD)))

    def p_conf_7(self, t):
        g, P = self.allan_axes(w=7.0)
        q = TAUS <= 200
        self.show([FadeIn(g), FadeIn(self.curve(P, TAUS[q], VAL[q], KEY, 7)), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        t.at("K can't be determined", FadeIn(T("no slope +1/2 visible", 4.2, 1.6, 36, BAD)))
        s = VAL[q][-1]
        t.at("an upper bound", FadeIn(self.line_(P, .5, TAUS[q][-1], s, 25, 1500, POWER)), FadeIn(Dot(P(TAUS[q][-1], s), radius=.15, color=POWER)), FadeIn(T("upper bound for K", 4.2, .6, 38, POWER)))

    def p_conf_8(self, t):
        self.top("statement in the report")
        self.spec(t, [("is a useful result", "“K ≤ …”", "conservative, verifiable", GOOD), ("A number without", "“K = …”", "no evidence without a slope", BAD)], -4.8, -1.6, 5.2, .7, 1.3, 46)

    def p_conf_9(self, t):
        self.top("key points")
        self.points(t, [("up to one tenth", "evaluate up to T/10"), ("draw the error bars", "draw the error bars"), ("give an upper bound", "slope +1/2 not visible: upper bound", GOOD)], -4.8, 1.4, 1.3, 46)

    # ============================================================ 8 - summary
    def p_recap_1(self, t):
        g, P, c = self.curve_(w=7.0)
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.fake((5.0, 2.45)))], rt=.4)
        for k, (w, s, col) in enumerate((("the white noise", "−1/2: white noise", SENSE), ("the bias instability", "0: bias instability", KEY), ("the rate random walk", "+1/2: random walk", POWER))):
            t.at(w, FadeIn(T(s, 4.2, 1.4 - .95 * k, 32, col)), rt=.5)

    def p_recap_2(self, t):
        self.top("a parameter is valid only with")
        self.points(t, [("the range of the fit", "range of the fit"), ("the temperature record", "temperature record"), ("the error bars", "error bars")], -3.0, 1.1, 1.15, 48)

    def p_recap_3(self, t):
        self.top("order of work")
        self.flow(t, [("the validated software", "validated software", KEY), ("the planned measurement", "planned test", SENSE), ("the check of the raw", "check of raw data", POWER), ("only then the curve", "Allan deviation", GOOD)], .3, -6.2, 6.2, 1.7, .6, 36)

    def p_recap_4(self, t):
        self.top("lab in Module 4")
        self.points(t, [("five to eight hours", "5 to 8 h, mostly unattended"), ("the synthetic tests", "start with the synthetic tests", GOOD)], -4.0, .8, 1.3, 48)

    def p_recap_5(self, t):
        self.top("next video: gyro noise model")
        self.points(t, [("the discretisation", "discretisation of the noise"), ("the comparison", "comparison of model and measurement"), ("the interface", "interface to the Kalman filter")], -4.6, 1.0, 1.15, 46)
