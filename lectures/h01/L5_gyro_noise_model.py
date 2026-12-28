"""h01.L5 - The forger: the pictures.

The words are in L5_the_forger.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see adcs_academy/lecture_kit.py). The "real" curve is one more file of the computer (another seed), so every curve is marked
"simulated". The two rules for the strength of the dice (dice.6), the reason of the fourth case (judge.6) and the entries of
the matrix (filter.4, filter.5) belong to the lab: the pictures name them and do not show them.
Sources: L5_the_forger.sources.md.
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
RUNS = np.array([adev(quiet_gyro(_r), TAUS) for _ in range(20)])                    # the twenty forgeries
assert round(RUNS[:, 0].min(), 5) > .00276 and round(RUNS[:, 0].max(), 5) == .00284 and np.ptp(RUNS[:, 0]) / RUNS[:, 0].mean() < .03
assert RUNS[:, -1].max() > 2 * RUNS[:, -1].min()                                    # at 18 minutes: more than twice as high
_q = np.random.default_rng(5)
MANY = np.array([adev(quiet_gyro(_q), TAUS) for _ in range(60)])
LO, HI = np.percentile(MANY, [5, 95], axis=0)                                        # the band: the middle ninety percent
REAL = MANY[23]                                                                      # one more file plays the real gyro
_s = np.random.default_rng(40)
NOK = np.array([adev(quiet_gyro(_s, N, 0), TAUS) for _ in range(20)])                # without the walk
TWICE = np.array([adev(quiet_gyro(_s, 2 * N, K), TAUS) for _ in range(40)])          # the noise twice too large
LO2, HI2 = np.percentile(TWICE, [5, 95], axis=0)
assert MANY[:, -1].mean() > 2 * NOK[:, -1].mean()
assert .8 < np.mean((RUNS < LO2) | (RUNS > HI2)) < .96                                # almost ninety percent of the points are outside
assert round(np.sqrt(1000 / 100), 1) == 3.2
_d = np.random.default_rng(8)
ANG = np.cumsum(N / np.sqrt(.1) * _d.standard_normal((60, 600)) * .1, 1)
assert abs(N * np.sqrt(60) - .02) < .002                                             # the angle after one minute
DICE = np.random.default_rng(3).standard_normal(300)
STEP = np.cumsum(np.random.default_rng(11).standard_normal(300)) / 9
BAND_ = np.zeros(300)
_e = np.random.default_rng(6).standard_normal(300)
for _i in range(1, 300):
    BAND_[_i] = .93 * BAND_[_i - 1] + .25 * _e[_i]


class Lecture(HardwarePictures, ControlPictures, EstimatePictures, BodyPictures, ScriptedLecture):
    LEADS = {"open.5": "no new hardware", "open.4": "now you are the forger", "open.3": "not the picture", "open.2": "what must the forger know?", "why.1": "why not the data?", "bricks.8": "why not ten?", "dice.3": "is it the same gyro?", "twenty.2": "is the model bad?",
             "judge.7": "may you turn the numbers?", "limits.3": "all for nothing?", "filter.3": "a third effect", "filter.7": "why by hand?", "bricks.5": "what about B?", "judge.3": "what did the forger forget?"}

    # ------------------------------------------------------------------ helpers
    def arrow_(self, a, b, c=WHITE, sw=9):
        return ok(arrow2(pic(a), pic(b), c, sw=sw, tip=.3))

    def picture_(self, at, k=1.0, seed=0, c=KEY):
        """A framed painting: hills and a sun, a bit different for each seed."""
        r = np.random.default_rng(seed)
        x = np.linspace(-1.25, 1.25, 40)
        y = -.35 + .28 * np.sin(2.2 * x + r.uniform(0, 6)) + .14 * np.sin(4.5 * x + r.uniform(0, 6))
        g = VGroup(Rectangle(width=2.9, height=2.2, stroke_width=0, fill_color="#b98a3e", fill_opacity=1), Rectangle(width=2.5, height=1.8, stroke_width=0, fill_color="#9cc4e4", fill_opacity=1),
                   Circle(.2, stroke_width=0, fill_color=c, fill_opacity=1).move_to([r.uniform(-.8, .8), r.uniform(.4, .6), 0]),
                   Polygon(*[[a, b, 0] for a, b in zip(x, y)], [1.25, -.9, 0], [-1.25, -.9, 0], stroke_width=0, fill_color="#5b8c5a", fill_opacity=1))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def signal(self, y, at, w=5.0, h=1.6, c=SENSE, sw=4):
        x = np.linspace(at[0] - w / 2, at[0] + w / 2, len(y))
        s = np.asarray(y) / max(1e-9, np.abs(y).max())
        return ok(VGroup(Line([at[0] - w / 2, at[1], 0], [at[0] + w / 2, at[1], 0], color=GREY_D, stroke_width=4), VMobject(color=c, stroke_width=sw).set_points_as_corners([[a, at[1] + h / 2 * b, 0] for a, b in zip(x, s)])))

    def die(self, at, n=5, k=1.0, c=WHITE):
        P = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}[n]
        g = VGroup(RoundedRectangle(width=1.1, height=1.1, corner_radius=.18, stroke_width=0, fill_color=c, fill_opacity=1), *[Dot([.28 * a, .28 * b, 0], radius=.09, color="#1c2530") for a, b in P])
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def band(self, P, lo, hi, c=SENSE):
        return self.area(P, TAUS, lo, hi, c, .35)

    def sheet(self, n=20):
        g, P = self.allan_axes()
        return g, P, ok(VGroup(*[self.curve(P, TAUS, v, SENSE, 4) for v in RUNS[:n]]))

    def case(self, n):
        return T(f"case {n}", 4.6, 1.6, 48, WHITE)

    # ============================================================ 0 - a painting that nobody can tell apart
    def p_open_1(self, t):
        self.show([FadeIn(self.picture_((-3.8, .4), 1.4, 1))], rt=.3)
        t.at("Copying one picture", FadeIn(self.picture_((3.8, .4), 1.4, 1)), FadeIn(T("a copy: easy", 3.8, -1.8, 44, GREY_A)))
        t.at("one that never existed", FadeIn(self.picture_((3.8, .4), 1.4, 5)), FadeOut(self.mobjects[-1]), FadeIn(T("a new one: hard", 3.8, -2.6, 44, KEY)))

    def p_open_2(self, t):
        self.show([FadeIn(self.picture_((-5.0, .2), .9, 1))], rt=.3)

    def p_open_3(self, t):
        self.show([], rt=.1)
        t.at("The painter", FadeIn(self.person((-4.2, -.4), 1.4, KEY)), FadeIn(T("the painter", -4.2, -2.4, 46, KEY)))
        t.at("How thick is the brush", FadeIn(T("the brush", -.4, 1.5, 44)))
        t.at("How fast is the hand", FadeIn(T("the hand", -.4, .4, 44)))
        t.at("Which mistakes", FadeIn(T("the mistakes", -.4, -.7, 44)))
        t.at("as many new pictures", *[FadeIn(self.picture_((4.6, y), .55, s)) for s, y in ((2, 1.7), (3, .2), (4, -1.3))])

    def p_open_4(self, t):
        self.show([], rt=.1)
        t.at("your old master is a gyro", FadeIn(self.chip((-3.6, .7), "real gyro", 3.4, 1.8, SENSE, 46, 5)))
        t.at("an artificial gyro", FadeIn(self.chip((3.6, .7), "your gyro", 3.4, 1.8, POWER, 46, 5)))
        t.at("Not the same errors", FadeIn(T("not the same errors", 0, -1.1, 46, GREY_A)))
        t.do(FadeIn(T("the same kind", 0, -2.1, 54, GOOD)), rt=.5)

    def p_open_5(self, t):
        self.show([], rt=.1)
        t.at("the long, quiet file", FadeIn(self.block("3 hours of data", (-3.3, 1.4), SENSE, 5.2, 1.2, 46)))
        t.at("the function that makes", FadeIn(self.block("the valley function", (-3.3, -.2), KEY, 5.2, 1.2, 46)))
        t.at("only at the computer", FadeIn(self.laptop((3.6, .6), .95)))
        t.at("sleep in its box", FadeIn(T("the drone sleeps", 0, -2.2, 46, GREY_A)))

    def p_open_6(self, t):
        self.show([FadeIn(T("what is it good for?", 0, 2.4, 44, GREY_A))], rt=.3)
        t.at("your filter comes", FadeIn(self.block("", (-2.6, .2), KEY, 6.2, 3.4)), FadeIn(T("filter", -4.6, 1.4, 48, KEY)))
        t.at("a small picture of the gyro", FadeIn(self.picture_((-1.8, -.2), .9, 1)), FadeIn(T("gyro", -4.4, -.2, 44, SENSE)))
        t.at("it won't tell you", FadeIn(T("wrong picture:", 3.9, 1.2, 42, BAD)), FadeIn(T("wrong filter", 3.9, .5, 42, BAD)))
        t.at("test the picture", FadeIn(T("so: test it first", 3.7, -1.0, 44, GOOD)))

    def p_open_7(self, t):
        self.show([FadeIn(T("at the end you know", 0, 2.4, 42, GREY_A))], rt=.3)
        self.steps(t, [("the few bricks", "the bricks of a gyro model"), ("in a way that's fair", "a fair check against real data"), ("the check fails", "what it means when the check fails"), ("your filter takes", "what your filter takes from it")], -5.0, 1.4, 1.1, 46)

    # ============================================================ 1 - a model isn't a copy
    def p_why_1(self, t):
        self.show([], rt=.1)
        t.at("three hours of real", FadeIn(self.signal(DICE * .5 + STEP, (0, -1.3), 8.0, 2.0)))

    def p_why_2(self, t):
        self.show([FadeIn(self.signal(DICE * .5 + STEP, (-3.2, 1.2), 5.4, 1.8)), FadeIn(T("one afternoon", -3.2, 2.5, 42, SENSE)), FadeIn(self.fake((5.0, 2.5)))], rt=.3)
        t.at("a hundred times", FadeIn(T("100 tests,", 3.2, 1.4, 48)), FadeIn(T("the same afternoon", 3.2, .6, 42)))
        t.at("bad on the next one", FadeIn(T("the next one may be bad", 0, -1.0, 46, BAD)))
        t.at("a forecast", FadeIn(T("one day says nothing about a forecast", 0, -2.2, 42, KEY)))

    def p_why_3(self, t):
        self.show([], rt=.1)
        r = np.random.default_rng(14)
        S = [r.standard_normal(120) * .35 + np.cumsum(r.standard_normal(120)) / 6 for _ in range(9)]
        t.at("a thousand afternoons", *[FadeIn(self.signal(s, (-4.2 + 4.2 * (i % 3), 1.8 - 1.25 * (i // 3)), 3.7, 1.0, sw=4)) for i, s in enumerate(S)], rt=1.2)
        t.at("twice as bad", FadeIn(T("or a gyro that is twice as bad", 0, -2.1, 48, KEY)))

    def p_why_4(self, t):
        self.show([], rt=.1)
        t.at("doesn't want a file", FadeIn(self.block("filter", (-4.2, .8), KEY, 3.4, 1.8, 56)))
        t.at("how strong is the noise", FadeIn(T("how strong is the noise?", 2.4, 1.6, 44, SENSE)))
        t.at("how fast does", FadeIn(T("how fast does it wander?", 2.4, .4, 44, POWER)))
        t.at("two numbers for each axis", FadeIn(T("2 numbers × 3 axes", 0, -1.4, 54, GOOD)))

    def p_why_5(self, t):
        self.show([], rt=.1)
        t.at("You know both cases", FadeIn(T("wrong numbers", 0, 2.1, 48, KEY)))
        t.at("better than it is", FadeIn(self.block("gyro too good", (-3.3, .8), SENSE, 4.8, 1.2, 46)))
        t.at("too sure of itself", FadeIn(T("the filter is too sure", -3.3, -.5, 42, BAD)))
        t.at("the gyro is worse", FadeIn(self.block("gyro too bad", (3.3, .8), POWER, 4.8, 1.2, 46)))
        t.at("too scared", FadeIn(T("the filter is too scared", 3.3, -.5, 42, BAD)))
        t.at("on its own", FadeIn(T("it cannot notice that", 0, -2.0, 46)))

    def p_why_6(self, t):
        self.show([], rt=.1)
        t.at("A file is one afternoon", FadeIn(T("file: one afternoon", 0, 1.4, 54, SENSE)))
        t.at("A model is the character", FadeIn(T("model: the character", 0, .1, 54, KEY)))
        t.at("The filter needs", FadeIn(T("the filter needs the character", 0, -1.4, 50, GOOD)))

    # ============================================================ 2 - two bricks, and maybe a third
    def brick(self, s, at, c, w=3.4):
        return self.block(s, at, c, w, 1.2, 46)

    def p_bricks_1(self, t):
        self.show([], rt=.1)
        t.at("very few bricks", *[FadeIn(self.brick(s, (x, .9), c)) for s, x, c in (("1", -3.9, SENSE), ("2", 0, POWER), ("3?", 3.9, GOOD))])
        t.at("to stop at the right", FadeIn(T("the art: stop at the right moment", 0, -1.2, 50, KEY)))

    def p_bricks_2(self, t):
        self.show([], rt=.1)
        truth = None
        X = {"what it says": (-4.9, KEY, r"\tilde\omega"), "truth": (-1.6, GOOD, r"= \omega"), "zero point": (1.6, POWER, r"+\, b"), "noise": (4.7, SENSE, r"+\, \eta")}
        for w, (s, (x, c, f)) in zip(("What the gyro says", "is the truth", "plus the zero point", "plus some noise"), X.items()):
            m = tex(f, size=100, color=c).move_to([x, 1.1, 0])
            truth = m if s == "truth" else truth
            t.at(w, FadeIn(m), FadeIn(T(s, x, -.2, 40, c)), rt=.5)
        t.at("so the truth is zero", FadeOut(truth), FadeIn(tex(r"= 0", size=100, color=GOOD).move_to([-1.6, 1.1, 0])), rt=.5)
        t.at("the two errors", FadeIn(T("left: two errors, added together", 0, -1.9, 48)))

    def p_bricks_3(self, t):
        self.show([FadeIn(T("brick 1: noise", 0, 2.2, 50, SENSE)), FadeIn(self.fake((5.2, 2.5)))], rt=.3)
        m = self.die((-4.6, .1), 5, 1.3)
        t.at("you throw dice", FadeIn(m), rt=.3)
        t.do(UpdateFromAlphaFunc(m, lambda q, a: q.become(self.die((-4.6, .1), 1 + int(a * 12.9) * 5 % 6, 1.3))), Create(self.signal(DICE[:120], (1.6, .1), 8.0, 2.6)[1]), rt=3.0)
        t.at("nothing to do with", FadeIn(T("no memory", 1.6, -1.8, 46)))
        t.at("that's your number N", FadeIn(T("strength: N", -4.2, -1.8, 48, KEY)))

    def p_bricks_4(self, t):
        self.show([FadeIn(T("brick 2: the zero point", 0, 2.2, 50, POWER)), FadeIn(self.fake((5.2, 2.5)))], rt=.3)
        t.at("a tiny random step", FadeIn(self.die((-4.6, .1), 3, 1.0)), Create(self.signal(STEP[:60], (1.6, .1), 8.0, 2.6, POWER, 7)[1]), rt=2.4)
        t.at("goes for a walk", FadeIn(T("the last value + a tiny step", 1.6, -1.8, 42)))
        t.at("that's your number K", FadeIn(T("steps: K", -4.4, -1.8, 48, KEY)))

    def p_bricks_5(self, t):
        self.show([], rt=.1)
        t.at("three numbers", FadeIn(T("N", -2.6, -1.2, 90, SENSE)), FadeIn(T("K", 0, -1.2, 90, POWER)), FadeIn(T("B ?", 2.8, -1.2, 90, GOOD)))

    def p_bricks_6(self, t):
        g, P = self.allan_axes()
        x = np.geomspace(1, 1500, 80)
        two = np.sqrt(N ** 2 / x + K ** 2 * x / 3)
        flat = np.sqrt(two ** 2 + 3.6e-4 ** 2 * np.exp(-(np.log10(x / 180) / .75) ** 4))
        self.show([FadeIn(g)], rt=.3)
        t.at("Two bricks alone", Create(self.curve(P, x, two, SENSE, 8)), FadeIn(T("2 bricks: narrow", 4.4, .9, 40, SENSE)), rt=1.4)
        t.at("a long, flat floor", Create(self.curve(P, x, flat, GOOD, 8)), FadeIn(T("a flat floor:", 4.4, 0, 40, GOOD)), FadeIn(T("a third brick", 4.4, -.6, 40, GOOD)), rt=1.4)
        t.at("optional", FadeIn(T("(a sketch)", 4.4, 2.2, 36, GREY_B)))

    def p_bricks_7(self, t):
        self.show([FadeIn(T("brick 3: a walk with a rubber band", 0, 2.2, 48, GOOD)), FadeIn(self.fake((5.2, -1.7)))], rt=.3)
        t.at("takes its random steps", Create(self.signal(BAND_, (.4, .1), 11.0, 2.2, GOOD, 5)), rt=2.4)
        t.at("back to zero", FadeIn(self.arrow_((-4.4, 1.4), (-4.4, .3), KEY)), FadeIn(self.arrow_((-4.4, -1.2), (-4.4, -.1), KEY)), FadeIn(T("pulled back to zero", 0, -1.7, 44, KEY)))
        t.at("the Gauss Markov", FadeIn(T("Gauss-Markov process", 0, -2.6, 44)))

    def p_bricks_8(self, t):
        self.show([], rt=.1)
        t.at("ten bricks", *[FadeIn(self.block(str(i + 1), (-5.4 + 1.2 * i, -1.2), GREY_A, 1.05, 1.0, 40)) for i in range(10)])

    def p_bricks_9(self, t):
        self.show([FadeIn(T("ten bricks: a mistake", 0, 2.1, 50, BAD))], rt=.3)
        t.at("only chance", FadeIn(T("many bumps are only chance", 0, .8, 46)))
        t.at("copy the picture", FadeIn(self.picture_((-4.6, -1.1), .8, 1)), FadeIn(T("you copy the picture", 2.0, -.7, 44, GREY_A)))
        t.at("somebody has to measure", FadeIn(T("more numbers, more errors", 2.0, -1.8, 44, BAD)))

    def p_bricks_10(self, t):
        self.show([], rt=.1)
        t.at("Noise without memory", FadeIn(self.brick("noise: N", (-3.9, .9), SENSE)))
        t.at("a zero point that goes", FadeIn(self.brick("walk: K", (0, .9), POWER)))
        t.at("add a third brick", FadeIn(self.brick("band: B", (3.9, .9), GOOD)), FadeIn(T("only for a flat floor", 3.9, -.2, 36, GOOD)))
        t.at("And then stop", FadeIn(T("then stop", 0, -1.7, 60, KEY)))

    # ============================================================ 3 - how strong are the dice
    def p_dice_1(self, t):
        self.show([FadeIn(self.laptop((-3.0, .3), 1.05)), FadeIn(self.die((-3.0, .5), 5, 1.2))], rt=.3)
        t.at("get caught", FadeIn(self.alarm((3.2, .8), 1.2)), FadeIn(T("here most forgers get caught", 0, -2.5, 44, BAD)))

    def p_dice_2(self, t):
        self.show([], rt=.1)
        t.at("belongs to the gyro", FadeIn(self.chip((-3.8, 1.0), "gyro: N", 3.4, 1.6, SENSE, 48, 5)))
        t.at("your program", FadeIn(self.block("program", (3.4, 1.0), KEY, 3.6, 1.6, 52)))
        t.at("Maybe one thousand", FadeIn(T("1000 or 100 per second", 3.2, -.5, 42)))
        t.at("one single throw", FadeIn(T("how strong is one throw?", 0, -1.9, 50, KEY)))

    def throws(self, n, y, c, seed=1):
        h = np.random.default_rng(seed).standard_normal(n)
        x = np.linspace(-6, 3.0, n)
        return ok(VGroup(Line([-6, y, 0], [3.0, y, 0], color=GREY_D, stroke_width=3), *[Line([a, y, 0], [a, y + .32 * b, 0], color=c, stroke_width=max(2, 260 / n)) for a, b in zip(x, h)]))

    def p_dice_3(self, t):
        self.show([], rt=.1)
        t.at("a thousand times", FadeIn(T("1000 ×", -2.6, -1.0, 60, SENSE)), FadeIn(self.die((-4.8, -1.0), 5, 1.0)))
        t.at("a hundred times", FadeIn(T("100 ×", 3.2, -1.0, 60, POWER)), FadeIn(self.die((1.2, -1.0), 5, 1.0)))

    def p_dice_4(self, t):
        self.show([], rt=.1)
        t.at("a thousand throws", FadeIn(self.throws(200, 1.4, SENSE)), FadeIn(T("1000 per s", 4.9, 1.4, 42, SENSE)))
        t.at("only a hundred", FadeIn(self.throws(20, -.2, POWER)), FadeIn(T("100 per s", 4.9, -.2, 42, POWER)))
        t.at("the slow one looks worse", FadeIn(T("the average of 1 s: worse", 0, -1.6, 46, BAD)))
        t.at("three point two", FadeIn(tex(r"\sqrt{1000/100} = 3.2", size=72, color=KEY).move_to([0, -2.6, 0])))

    def p_dice_5(self, t):
        self.show([], rt=.1)
        t.at("asked it less often", FadeIn(T("the gyro is the same", 0, 1.9, 50, SENSE)))
        t.at("changes the strength", FadeIn(self.block("noise", (-3.4, .3), SENSE, 4.0, 1.2, 50)), FadeIn(T("adapt the dice", -3.4, -.9, 44, KEY)))
        t.at("the steps of the zero point", FadeIn(self.block("walk", (3.4, .3), POWER, 4.0, 1.2, 50)), FadeIn(T("adapt the steps", 3.4, -.9, 44, KEY)))
        t.at("the other way round", FadeIn(T("but the other way round", 0, -2.2, 48)))

    def p_dice_6(self, t):
        self.show([FadeIn(self.tag("a question for your sheet of paper", (0, 2.0), KEY, 46))], rt=.3)
        t.at("Which one gets larger", FadeIn(T("which one gets larger?", 0, .6, 50)), rt=.5)
        t.at("in the text of the lab", FadeIn(T("the rules: in the lab", -3.2, -.9, 42, SENSE)))
        t.at("explain to yourself", FadeIn(T("the reason: from you", 3.2, -.9, 42, GOOD)))
        t.at("with the bucket", FadeIn(ok(VGroup(Polygon([-.7, -1.7, 0], [.7, -1.7, 0], [.5, -2.8, 0], [-.5, -2.8, 0], color=WHITE, stroke_width=6, fill_color=SENSE, fill_opacity=.5), *[Line([x, -1.35, 0], [x - .06, -1.55, 0], color=SENSE, stroke_width=6) for x in (-.4, 0, .4)]))))

    def p_dice_7(self, t):
        self.show([], rt=.1)
        t.at("a square root of seconds", FadeIn(tex(r"\sqrt{\mathrm s}", size=100, color=KEY).move_to([-4.0, 1.4, 0])))
        t.at("plain radians per second", FadeIn(tex(r"\rightarrow\ \mathrm{rad/s}", size=90).move_to([2.6, 1.4, 0])))
        t.at("Most of the mistakes", FadeIn(T("most mistakes: units", 0, 0, 50, BAD)))
        for w, f, x in (("Degrees and radians", r"{}^\circ\ \ \mathrm{rad}", -4.2), ("Hours and seconds", r"\mathrm h\ \ \mathrm s", 0), ("the root of an hour", r"\sqrt{\mathrm h}", 4.2)):
            t.at(w, FadeIn(self.block("$" + f, (x, -1.8), BAD, 3.4, 1.3, 64)), rt=.4)

    def p_dice_8(self, t):
        g, P = self.chart((-6.0, -2.2), 7.8, 4.4, (0, 60), (-.07, .07), None, "angle")
        x = np.linspace(0, 60, 601)[::6]
        self.show([FadeIn(g), FadeIn(T("after 1 minute", 4.3, 1.2, 40)), FadeIn(self.fake((4.9, 2.5)))], rt=.3)
        A = np.c_[np.zeros(60), ANG][:, ::6]
        t.at("a few hundred times", Create(ok(VGroup(*[self.curve(P, x, a, SENSE, 4) for a in A[:26]])), lag_ratio=.05), rt=2.6)
        s = N * np.sqrt(60)
        t.at("zero point zero two", FadeIn(ok(DoubleArrow(P(61, -s), P(61, s), buff=0, color=KEY, stroke_width=8, tip_length=.2))), FadeIn(tex(r"\pm 0.02^\circ", size=70, color=KEY).move_to([3.9, 0, 0])))
        t.at("lost a unit", FadeIn(T("1° or nothing:", 4.3, -1.3, 42, BAD)), FadeIn(T("a lost unit", 4.3, -1.95, 42, BAD)))

    def p_dice_9(self, t):
        self.show([], rt=.1)
        t.at("belong to the gyro", FadeIn(T("N and K: the gyro", 0, 1.6, 54, SENSE)))
        t.at("also on your time step", FadeIn(T("each throw: N, K and the time step", 0, .2, 50, KEY)))
        t.at("another gyro", FadeIn(T("change only the rate: another gyro", 0, -1.4, 48, BAD)))

    # ============================================================ 4 - twenty forgeries
    def p_twenty_1(self, t):
        g, P = self.allan_axes()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("calculate its valley", Create(self.curve(P, TAUS, RUNS[9], SENSE, 7)), FadeIn(T("made up", 4.6, 1.4, 44, SENSE)), rt=1.4)
        t.at("on top of the real one", Create(self.curve(P, TAUS, RUNS[10], KEY, 7)), FadeIn(T("real", 4.6, .5, 44, KEY)), rt=1.4)
        t.at("a clear gap", FadeIn(ok(DoubleArrow(P(1080, RUNS[10, -1]), P(1080, RUNS[9, -1]), buff=0, color=BAD, stroke_width=8, tip_length=.2))), FadeIn(T("a gap", 3.4, -.7, 46, BAD)))

    def p_twenty_2(self, t):
        self.show([], rt=.1)

    def p_twenty_3(self, t):
        g, P = self.allan_axes()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5))), FadeIn(self.curve(P, TAUS, RUNS[10], KEY, 7))], rt=.3)
        t.at("the curve is wild", FadeIn(ok(Ellipse(width=1.5, height=2.3, color=BAD, stroke_width=6).move_to(P(800, 3.6e-4)))), FadeIn(T("few windows", 4.5, .1, 42, BAD)))
        t.at("again tomorrow", Create(self.curve(P, TAUS, RUNS[1], GOOD, 7)), FadeIn(T("tomorrow", 4.5, 1.2, 42, GOOD)), rt=1.2)
        t.at("one throw of the dice", FadeIn(self.die((4.0, -1.4), 5, .9)), FadeIn(self.die((5.4, -1.4), 2, .9)))

    def p_twenty_4(self, t):
        g, P, m = self.sheet()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("twenty times", FadeIn(T("20 files", 4.6, 1.4, 52, KEY)))
        t.at("Each one gives a valley", Create(m, lag_ratio=.3), rt=3.4)
        t.at("like a broom", FadeIn(T("like a broom", 4.4, -.4, 44, SENSE)))

    def p_twenty_5(self, t):
        g, P, m = self.sheet()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5))), FadeIn(m)], rt=.3)
        t.at("at one second", FadeIn(ok(Circle(.3, color=KEY, stroke_width=7).move_to(P(1, N)))), FadeIn(T("0.00277 to 0.00284", -1.6, 2.2, 42, KEY)))
        t.at("At eighteen minutes", FadeIn(ok(DoubleArrow(P(1250, RUNS[:, -1].min()), P(1250, RUNS[:, -1].max()), buff=0, color=BAD, stroke_width=8, tip_length=.2))), FadeIn(T("more than × 2", 4.6, -.3, 42, BAD)))
        t.at("the same gyro", FadeIn(T("the same gyro!", 4.4, 1.3, 42, GOOD)))

    def p_twenty_6(self, t):
        g, P, m = self.sheet()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5))), FadeIn(m)], rt=.3)
        t.at("the middle ninety percent", FadeOut(m), FadeIn(self.band(P, LO, HI)), FadeIn(T("90 %", 4.6, 1.3, 54, SENSE)), rt=1.0)
        t.at("the real curve", Create(self.curve(P, TAUS, REAL, KEY, 7)), FadeIn(T("real", 4.6, .3, 46, KEY)), rt=1.2)
        t.at("Could this curve", FadeIn(T("from my model?", 4.4, -.9, 42, WHITE)))

    def p_twenty_7(self, t):
        self.show([], rt=.1)
        t.at("the same function", FadeIn(self.block("the same function", (0, 1.5), KEY, 5.6, 1.2, 48)), FadeIn(T("real", -5.0, 1.5, 46, SENSE)), FadeIn(T("made up", 4.9, 1.5, 46, POWER)))
        for w, s, x in (("The same length", "length", -4.0), ("the same rate", "rate", 0), ("the same windows", "windows", 4.0)):
            t.at(w, FadeIn(self.block("same " + s, (x, -.4), SENSE, 3.7, 1.1, 42)), rt=.4)
        t.at("it cancels", FadeIn(T("a weakness on both sides cancels", 0, -2.0, 46, GOOD)))

    def p_twenty_8(self, t):
        self.show([], rt=.1)
        t.at("the new picture", FadeIn(self.picture_((-4.4, .3), 1.2, 9)))
        t.at("everything that the master", *[FadeIn(self.picture_((.6 + 2.3 * (i % 3), 1.4 - 1.9 * (i // 3)), .7, 20 + i)) for i in range(6)], FadeIn(T("all that the master could have painted", 0, -2.3, 42, KEY)), rt=1.0)

    def p_twenty_9(self, t):
        g, P = self.allan_axes()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("draw a band", FadeIn(self.band(P, LO, HI)), FadeIn(T("20 files: a band", 4.2, 1.3, 40, SENSE)))
        t.at("inside the band", Create(self.curve(P, TAUS, REAL, KEY, 7)), FadeIn(T("inside?", 4.6, .4, 48, GOOD)), rt=1.0)
        t.at("in the middle", FadeIn(T("not: in the middle", 4.3, -.7, 38, GREY_A)))

    # ============================================================ 5 - the judge has a question
    def judge_(self, vals, lo=LO, hi=HI, n=1):
        g, P = self.allan_axes(yr=(-4, -2.2))
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5))), FadeIn(self.band(P, lo, hi)), FadeIn(self.case(n))], rt=.3)
        return P, self.curve(P, TAUS, vals, KEY, 7)

    def p_judge_1(self, t):
        self.show([], rt=.1)
        t.at("the detective", FadeIn(ok(VGroup(Circle(1.0, color=WHITE, stroke_width=12, fill_color=SENSE, fill_opacity=.15).move_to([-.6, .9, 0]), Line([.15, .15, 0], [1.4, -1.1, 0], color="#8a5a2b", stroke_width=26)))))
        t.at("four cases", FadeIn(T("4 cases", 0, -2.1, 60, KEY)))

    def p_judge_2(self, t):
        v = REAL.copy()
        i = 16
        v[i] = HI[i] * 1.015
        P, c = self.judge_(v)
        t.at("stays inside the band", Create(c), rt=1.4)
        t.at("touches the edge", FadeIn(ok(Circle(.3, color=WHITE, stroke_width=6).move_to(P(TAUS[i], v[i])))))
        t.at("Yes", FadeIn(self.tick((4.6, .4), 1.5)))
        t.at("only ninety percent", FadeIn(T("small excursions", 4.4, -.6, 40, GOOD)), FadeIn(T("are normal", 4.4, -1.15, 40, GOOD)))

    def p_judge_3(self, t):
        lo, hi = np.percentile(NOK, [5, 95], axis=0)
        g, P = self.allan_axes(yr=(-4.3, -2.3))
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5))), FadeIn(self.band(P, np.maximum(lo, 5.1e-5), hi)), FadeIn(self.case(2))], rt=.3)
        t.at("the real one goes up", Create(self.curve(P, TAUS, REAL, KEY, 7)), FadeIn(T("real", 3.2, -.3, 44, KEY)), rt=1.4)
        t.at("keep falling", FadeIn(T("made up", 3.4, -1.6, 44, SENSE)))

    def p_judge_4(self, t):
        lo, hi = np.percentile(NOK, [5, 95], axis=0)
        g, P = self.allan_axes(yr=(-4.3, -2.3))
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5))), FadeIn(self.band(P, np.maximum(lo, 5.1e-5), hi)), FadeIn(self.curve(P, TAUS, REAL, KEY, 7))], rt=.3)
        t.at("K is too small", FadeIn(T("K is missing", 4.4, 1.4, 48, BAD)))
        t.at("at least twice as good", FadeIn(ok(DoubleArrow(P(1080, NOK[:, -1].mean()), P(1080, REAL[-1]), buff=0, color=BAD, stroke_width=8, tip_length=.2))), FadeIn(T("too good to be true", 4.2, .3, 36, GREY_A)))
        t.at("the one in your hand", FadeIn(T("not your gyro", 4.4, -.8, 42, KEY)))

    def p_judge_5(self, t):
        P, c = self.judge_(REAL, LO2, HI2, 3)
        t.at("lies below the band", Create(c), rt=1.4)
        t.at("Then N is too large", FadeIn(T("N is too large", 4.4, .6, 44, BAD)))
        t.at("almost ninety percent", FadeIn(T("almost 90 %", 4.4, -.5, 44)), FadeIn(T("outside", 4.4, -1.1, 44)))

    def p_judge_6(self, t):
        g, P = self.allan_axes(xr=(-3, .5), yr=(-3, -.7))
        x = np.geomspace(.001, 3, 60)
        a = N / np.sqrt(x)
        self.show([FadeIn(g), FadeIn(self.case(4)), FadeIn(T("(a sketch)", 4.6, 2.4, 36, GREY_B))], rt=.3)
        t.at("the curve leaves", FadeIn(self.area(P, x, a * .9, a * 1.1, SENSE, .35)), Create(self.curve(P, x, a / np.sqrt(1 + (.009 / x) ** 1.3), KEY, 7)), rt=1.4)
        t.at("told the sensor yourself", FadeIn(T("your own setting", 4.3, .4, 42, KEY)))
        t.at("your notes", FadeIn(T("see your notes", 4.3, -.5, 42)), FadeIn(T("from Module 3", 4.3, -1.1, 42)))

    def p_judge_7(self, t):
        self.show([], rt=.1)
        t.at("on the right side", FadeIn(self.knob((0, -1.5), .2, 1.1)))

    def p_judge_8(self, t):
        self.show([], rt=.1)
        t.at("gives you a choice", FadeIn(self.block("inside the band", (-3.3, 1.5), GOOD, 5.0, 1.2, 46)), FadeIn(T("or", 0, 1.5, 44)))
        t.at("you name the reason", FadeIn(self.block("a named reason", (3.3, 1.5), KEY, 5.0, 1.2, 46)))
        for w, s, x in (("A ramp of the temperature", "temperature", 1.0), ("a step", "a step", 3.6), ("a door", "a door", 5.6)):
            t.at(w, FadeIn(T(s, x, .3, 38, GREY_A)), rt=.3)
        t.at("you've hidden a question", FadeIn(T("turned until it is nice:", 0, -1.1, 46, BAD)), FadeIn(T("a hidden question", 0, -1.9, 46, BAD)))

    def p_judge_9(self, t):
        self.show([FadeIn(T("a good reason: you can test it", 0, 2.1, 48, KEY))], rt=.3)
        t.at("look at the temperature", FadeIn(self.block("the temperature in the file", (0, .8), SENSE, 7.4, 1.1, 46)))
        t.at("measure again", FadeIn(self.block("a night without heating", (0, -.6), POWER, 7.4, 1.1, 46)))
        t.at("If the bump is gone", FadeIn(T("bump gone: right", -3.3, -2.1, 44, GOOD)))
        t.at("still there", FadeIn(T("still there: something new", 3.1, -2.1, 42, SENSE)))

    def p_judge_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("On the right and too low", "right side, too low: the walk is missing", POWER), ("Shifted on the left", "left side, shifted: the noise is wrong", SENSE), ("a reason that you can test", "the rest: a reason that you can test", KEY)], 0, 1.4, 1.4, 48)

    # ============================================================ 6 - what the forgery doesn't show
    def p_limits_1(self, t):
        g, P = self.allan_axes()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5))), FadeIn(self.band(P, LO, HI)), FadeIn(self.curve(P, TAUS, REAL, KEY, 7)), FadeIn(self.tick((4.6, 1.2), 1.4))], rt=.3)
        t.at("what have we left out", FadeIn(T("what is missing?", 4.3, -.2, 40, BAD)))

    def p_limits_2(self, t):
        self.show([FadeIn(self.desk(-1.7, -6.2, -1.6)), FadeIn(self.board((-3.9, -.4), .65))], rt=.3)
        for w, s, y in (("It didn't turn", "no turning", 2.0), ("it didn't shake", "no shaking", 1.1), ("it didn't get warm", "no heat", .2)):
            t.at(w, FadeIn(T(s, 2.0, y, 44, GREY_A)), rt=.3)
        t.at("On the drone", FadeIn(T("in flight: all three", 2.0, -1.0, 48, BAD)))
        t.at("A small error in the scale", FadeIn(T("a scale error: only when it turns", 0, -2.5, 42, POWER)))

    def p_limits_3(self, t):
        self.show([], rt=.1)

    def p_limits_4(self, t):
        self.show([FadeIn(self.floor(-1.6, -6.2, 6.2, GOOD))], rt=.3)
        t.at("You have a floor", FadeIn(T("the noise on the table: your floor", 0, -2.2, 44, GOOD)))
        t.at("If you see more noise", FadeIn(self.bar(-2.6, -1.6, 1.0, SENSE, None, None, 1.5)), FadeIn(ok(Rectangle(width=1.5, height=2.0, stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([-2.6, .4, 0]))))
        t.at("comes from the flight", FadeIn(T("from the flight", 1.4, .6, 46, BAD)), FadeIn(T("from the gyro", 1.4, -1.0, 46, SENSE)))

    def p_limits_5(self, t):
        self.show([], rt=.1)
        t.at("The fixed zero point", FadeIn(self.block("the fixed zero point", (0, 1.8), POWER, 6.0, 1.2, 48)))
        t.at("It cancels", FadeIn(T("the curve does not show it, but it is large", 0, .6, 42)))
        t.at("and I'm sure", FadeIn(T("“it is zero, I'm sure”", 0, -.8, 46, BAD)), FadeIn(self.cross_((4.8, -.8), 1.0)))
        t.at("I don't know it yet", FadeIn(T("“I don't know it yet”", 0, -2.1, 46, GOOD)), FadeIn(self.tick((4.8, -2.1), 1.0)))

    def p_limits_6(self, t):
        self.show([], rt=.1)
        t.at("next to the numbers", FadeIn(self.block("your numbers", (-3.2, .9), KEY, 4.8, 1.3, 48)), FadeIn(self.block("the datasheet", (3.2, .9), SENSE, 4.8, 1.3, 48)))
        t.at("don't agree", FadeIn(T("not equal?", 0, -1.0, 54, BAD)))

    def p_limits_7(self, t):
        self.show([], rt=.1)
        self.rows(t, [("check the units", "1. the units", BAD), ("a typical sensor", "2. the datasheet: a typical sensor", SENSE), ("A small difference", "small difference: normal", GOOD), ("A large one is a clue", "large difference: a clue", POWER), ("take your own number", "the filter gets your number", KEY)], 0, 2.0, 1.1, 48)

    def p_limits_8(self, t):
        self.show([], rt=.1)
        t.at("a gyro that lies still", FadeIn(self.tag("valid for a gyro that lies still", (0, 1.0), KEY, 50)))
        t.at("a known edge", FadeIn(T("a model with a known edge", 0, -.8, 50, GOOD)))

    # ============================================================ 7 - what the filter takes from it
    def p_filter_1(self, t):
        self.show([FadeIn(self.block("your filter", (0, .8), KEY, 5.0, 1.6, 56))], rt=.3)
        t.at("What does it want", FadeIn(T("what does it want to know?", 0, -1.2, 50)))

    def p_filter_2(self, t):
        self.show([], rt=.1)
        t.at("An angle", FadeIn(self.block("angle", (-3.3, 1.5), SENSE, 4.0, 1.2, 52)))
        t.at("the zero point of the gyro", FadeIn(self.block("zero point", (3.3, 1.5), POWER, 4.0, 1.2, 52)))
        a, b = Circle(.35, color=SENSE, stroke_width=7), Circle(.35, color=POWER, stroke_width=7)
        ok(a.move_to([-3.3, -.8, 0])), ok(b.move_to([3.3, -.8, 0]))
        t.at("a bit more unsure", FadeIn(a), FadeIn(b), rt=.3)
        t.at("the noise walks into it", a.animate.scale(2.8), FadeIn(T("noise", -5.4, -2.2, 42, SENSE)), rt=1.2)
        t.at("small random steps", b.animate.scale(2.8), FadeIn(T("steps", 5.4, -2.2, 42, POWER)), rt=1.2)

    def p_filter_3(self, t):
        self.show([], rt=.1)

    def p_filter_4(self, t):
        self.show([FadeIn(self.block("zero point", (-4.2, 1.5), POWER, 3.8, 1.2, 50))], rt=.3)
        t.at("the angle gets more", FadeIn(self.arrow_((-2.2, 1.5), (2.2, 1.5), BAD, 12)), FadeIn(T("leaks into", 0, 2.1, 42, BAD)), FadeIn(self.block("angle", (4.2, 1.5), SENSE, 3.8, 1.2, 50)))
        t.at("They belong together", FadeIn(T("they belong together", 0, .2, 48, KEY)))
        t.at("a small matrix", FadeIn(self.two_by_two((0, -1.6))))

    def two_by_two(self, at, k=1.0):
        c = [[SENSE, BAD], [BAD, POWER]]
        g = VGroup(*[Square(.85, color=c[i][j], stroke_width=6, fill_color=c[i][j], fill_opacity=.3).move_to([(j - .5) * 1.0, (.5 - i) * 1.0, 0]) for i in range(2) for j in range(2)])
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def p_filter_5(self, t):
        self.show([], rt=.1)
        t.at("it was called Q d", FadeIn(tex(r"Q_d", size=120, color=KEY).move_to([4.2, 1.6, 0])))
        t.at("you put in N and K", FadeIn(T("N, K, time step", -4.5, -.4, 40, SENSE)), FadeIn(self.arrow_((-2.2, -.4), (-1.5, -.4))), FadeIn(self.block("your function", (.3, -.4), KEY, 3.4, 1.3, 42)))
        t.at("you get the matrix", FadeIn(self.arrow_((2.1, -.4), (2.9, -.4))), FadeIn(self.two_by_two((4.2, -.4))))
        t.at("your filter can use", FadeIn(T("a quiet night becomes process noise", 0, -2.2, 46, GOOD)))

    def p_filter_6(self, t):
        self.show([], rt=.1)
        t.at("with pencil and paper", FadeIn(self.block("your function", (-3.3, 1.2), KEY, 4.6, 1.3, 48)), FadeIn(self.block("pencil and paper", (3.3, 1.2), WHITE, 4.6, 1.3, 48)))
        t.at("twelve digits", FadeIn(T("equal in the first 12 digits", 0, -.8, 52, GOOD)))

    def p_filter_7(self, t):
        self.show([], rt=.1)

    def p_filter_8(self, t):
        self.show([], rt=.1)
        t.at("are independent", FadeIn(self.block("way 1", (-3.6, 1.2), KEY, 3.4, 1.3, 50)), FadeIn(self.block("way 2", (3.6, 1.2), SENSE, 3.4, 1.3, 50)))
        t.at("the same number", FadeIn(self.arrow_((-2.4, .4), (-.6, -.7))), FadeIn(self.arrow_((2.4, .4), (.6, -.7))), FadeIn(T("the same number", 0, -1.2, 50, GOOD)))
        t.at("two walls", FadeIn(T("like the two walls in safety", 0, -2.4, 42, GREY_A)))

    def p_filter_9(self, t):
        self.show([], rt=.1)
        t.at("into a small file", FadeIn(self.card(["axis    N, unit    K, unit", "1        …              …", "2        …              …", "3        …              …"], (-2.8, .7, 0), 6.2, 40, GOOD)))
        t.at("on the drone will read", FadeIn(self.arrow_((.6, .7), (2.2, .7))), FadeIn(self.board((4.2, .7), .7)))
        t.at("a new board", FadeIn(T("a new board: a new night, a new file", 0, -2.2, 44, KEY)))

    def p_filter_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("go through your function", "N and K go through your function", SENSE), ("the process noise", "out comes the process noise", KEY), ("by hand", "check it by hand", GOOD), ("one small file", "one small file, with units", WHITE)], 0, 1.7, 1.2, 50)

    # ============================================================ 8 - what stays
    def p_recap_1(self, t):
        self.show([FadeIn(self.picture_((-4.6, .6), 1.0, 1))], rt=.3)
        t.at("copies one picture", FadeIn(T("a copy", -4.6, -1.0, 42, GREY_A)))
        t.at("a thousand new ones", *[FadeIn(self.picture_((.9 + 2.1 * (i % 3), 1.5 - 1.6 * (i // 3)), .62, 31 + i)) for i in range(6)], FadeIn(T("the painter", 3.0, -1.4, 42, KEY)), rt=1.0)
        t.at("a file and a model", FadeIn(T("file", -4.6, -2.2, 52, SENSE)), FadeIn(T("model", 3.0, -2.2, 52, KEY)))

    def p_recap_2(self, t):
        self.show([], rt=.1)
        t.at("Noise without a memory", FadeIn(self.brick("noise: N", (-3.9, 1.2), SENSE)))
        t.at("goes for a walk", FadeIn(self.brick("walk: K", (0, 1.2), POWER)))
        t.at("a third one", FadeIn(self.brick("band: B", (3.9, 1.2), GOOD)))
        t.at("depends on your time step", FadeIn(self.die((-3.6, -1.1), 5, 1.0)), FadeIn(T("the dice depend on the time step", 1.8, -1.1, 42, KEY)))

    def p_recap_3(self, t):
        g, P, m = self.sheet()
        self.show([FadeIn(g), FadeIn(self.fake((5.3, 2.5)))], rt=.3)
        t.at("You make twenty", Create(m, lag_ratio=.2), rt=2.2)
        t.at("draw a band", FadeOut(m), FadeIn(self.band(P, LO, HI)), FadeIn(self.curve(P, TAUS, REAL, KEY, 7)), rt=.8)
        t.at("It's a question", FadeIn(T("outside: a question", 4.2, .6, 38, KEY)))

    def p_recap_4(self, t):
        self.show([FadeIn(T("your turn: lab, Module 5", 0, 2.2, 50, KEY))], rt=.3)
        self.steps(t, [("four to six hours", "4 to 6 hours"), ("Begin with the units", "first a table of the units"), ("save the small file", "keep the small file")], -4.6, .9, 1.2, 48)

    def p_recap_5(self, t):
        self.show([FadeIn(T("next: your filter on the chip", 0, 2.1, 52, KEY))], rt=.3)
        t.at("the comfortable world", FadeIn(self.laptop((-3.4, .0), .9, ("Python",), SENSE, 48)))
        t.at("moves to a chip", FadeIn(self.arrow_((-1.0, 0), (1.4, 0))), FadeIn(self.chip((3.4, 0), "C", 1.8, 1.6, GOOD, 60, 5)))
        t.at("two twins compete", FadeIn(T("the same answers?", 0, -2.3, 46)))
