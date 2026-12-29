"""m08.L2 Lambert's problem: the pictures (script: L2_lambert.script.md).

This file holds no Lambert solver, no propagator with the universal variable and no series for the Stumpff functions, because they are
exercises of the course. The transfers are drawn from start velocities that are given as numbers, and each one is integrated numerically
and compared with the target. The map of the transfer to Mars is a table of numbers (L2_earth_mars_2028.csv).

Not shown: the semi-major axis of the transfer with minimum energy, the terms of the series, the step from f and g to the two velocities,
the injection from a parking orbit, and the valleys and the ridge of the map in the notebook."""

from functools import lru_cache
from pathlib import Path

import contourpy
from scipy.integrate import solve_ivp

from adcs_academy.lecture_pro import *  # noqa: F403

MU, RE, DEG = 398600.4418, 6378.137, np.pi / 180                                                                  # km, s
A, B, ANG = RE + 560, RE + 2000, 120 * DEG
P1, P2 = np.array([A, 0, 0]), B * np.array([np.cos(ANG), np.sin(ANG), 0])
S35 = (.01602233259701375, 8.049930182842056)
# time of flight in minutes: start velocity in km/s
SHORT = {20: (-5.066241, 9.874524), 25: (-2.752163, 9.002272), 30: (-1.156665, 8.441086), 35: S35, 60: (3.121703, 7.101417)}
LONG = {35: (-4.557444, -6.705172), 90: (.273661, -8.144869)}
# z and the time of flight in minutes, short way
CURVE = ((-6.95, 1.03), (-6.8, 2.23), (-6.5, 3.64), (-6, 5.33), (-5.5, 6.73), (-5, 8.02), (-4, 10.46), (-3, 12.88), (-2, 15.38), (-1, 18.03), (0, 20.88), (1, 23.97),
         (2, 27.37), (3, 31.13), (4, 35.3), (5, 39.97), (6, 45.23), (7, 51.16), (8, 57.9), (9, 65.59), (10, 74.41), (11, 84.58), (12, 96.37), (13, 110.11), (14, 126.22))


def fly(r, v, seconds, j2=0.0, n=160):
    """Numerical integration; states at n equal times (columns). The last row is the universal variable, from its rate."""
    def f(t, x):
        d = np.linalg.norm(x[:3])
        k = 1.5 * j2 * MU * RE ** 2 / d ** 5
        s = 5 * x[2] ** 2 / d ** 2
        return np.r_[x[3:6], -MU * x[:3] / d ** 3 - k * x[:3] * np.array([1 - s, 1 - s, 3 - s]), np.sqrt(MU) / d]
    return solve_ivp(f, (0, seconds), np.r_[r, v, 0], method="DOP853", rtol=1e-11, atol=1e-9, t_eval=np.linspace(0, seconds, n)).y


@lru_cache
def arc(minutes, way=1):
    """The arc, the lowest altitude (km) and both burns (km/s) from and to the circular orbits with the same sense of motion."""
    v = np.array([*(SHORT if way > 0 else LONG)[minutes], 0])
    x = fly(P1, v, 60 * minutes)
    assert np.linalg.norm(x[:3, -1] - P2) < .05, (minutes, way)
    c1, c2 = np.array([0, np.sqrt(MU / A), 0]), np.sqrt(MU / B) * np.array([-np.sin(ANG), np.cos(ANG), 0])
    return x, np.linalg.norm(x[:3], axis=0).min() - RE, np.linalg.norm(v - way * c1), np.linalg.norm(x[3:6, -1] - way * c2)


def alpha(v):
    return 2 / A - np.dot(v, v) / MU


def closed(z):
    """C(z) from its closed equation."""
    return (1 - np.cos(np.sqrt(z))) / z if z > 0 else (np.cosh(np.sqrt(-z)) - 1) / -z


def closed_s(z):
    return (np.sqrt(z) - np.sin(np.sqrt(z))) / z ** 1.5 if z > 0 else (np.sinh(np.sqrt(-z)) - np.sqrt(-z)) / (-z) ** 1.5


@lru_cache
def mars():
    d = np.loadtxt(Path(__file__).with_name("L2_earth_mars_2028.csv"), delimiter=",")
    x, y = np.unique(d[:, 0]), np.unique(d[:, 1])
    return x, y, d[:, 2].reshape(len(y), len(x)), d[:, 3].reshape(len(y), len(x))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)
    O, S = np.array([-3.3, -.75]), 2.3 / 10300

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    def _q(self, r):
        return np.array([self.O[0] + self.S * r[0], self.O[1] + self.S * r[1], 0])

    def _earth(self):
        return Circle(radius=RE * self.S, color="#3d6f9e", fill_opacity=.55, stroke_width=2).move_to([*self.O, 0])

    def _ring(self, r, c=FAINT, sw=3):
        return Circle(radius=r * self.S, color=c, stroke_width=sw).move_to([*self.O, 0])

    def _path(self, x, c, sw=5):
        return VMobject(color=c, stroke_width=sw).set_points_as_corners([self._q(p) for p in x[:3].T])

    def _points(self, names=True):
        g = VGroup(Dot(self._q(P1), .11, color=INK), Dot(self._q(P2), .11, color=INK))
        if names:
            g.add(label("1", INK, 24).next_to(self._q(P1), RIGHT, .16), label("2", INK, 24).next_to(self._q(P2), UP + LEFT, .1))
        return g

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 8   Flight dynamics   |   Lecture 2", CYAN, 24), para("Lambert's problem", 13, 40, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.6, 1.2, c, at=(x, y, 0), size=24) for s, c, x, y in (("Two positions", CYAN, -4.7, -.4), ("Time of flight", AMBER, -4.7, -2.1), ("Orbit", OKAY, 2.2, -1.25))]
        self.show([head])
        t.at("Two positions and the", b[0])
        t.at("the time of flight", b[1])
        t.at("the orbit that connects", link(b[0], b[2]), link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", label("Applications", CYAN, 28, weight="BOLD")), ("used for rendezvous", bullet("Rendezvous and intercept", size=28)), ("for transfers to other", bullet("Transfers to other planets", size=28)), ("for the determination of", bullet("Orbit from two measured positions", size=28)), ("In all these cases", callout("The time of flight is given, not calculated", AMBER, 28))), gap=0.55)

    def p_open_3(self, t):
        self.steps(t, (("", callout("Many thousands of calls", CYAN, 28, head="Planning tool")), ("Each call must return", callout("Correct result or clear error message", AMBER, 28, head="Each call")), ("The numerical properties", callout("Equations and numerical properties", OKAY, 28, head="This lecture"))), gap=0.7)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Kepler's equation, conservation laws, velocity changes", CYAN, 28, head="Assumed (module 3, lecture 8.1)")), ("Three results are", label("Your own work", AMBER, 28, weight="BOLD")), ("You derive the semi-major", bullet("Semi-major axis of the transfer with minimum energy", size=28)), ("a series for a", bullet("Series for a function", size=28)), ("the step to the", bullet("Step to the two velocities", size=28))), gap=0.5)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one states", "section two describes", "Section three introduces", "section four its", "Section five uses", "Section six solves", "Section seven is", "section eight about"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("propagate every type", bullet("Propagate every type of orbit with one set of equations", size=28)), ("You can explain which", bullet("Explain the solutions and how a solver finds them", size=28)), ("You can read a", bullet("Read a map of departure and arrival dates", size=28)), ("you can check whether", bullet("Check whether a solution is a possible flight", size=28))), self.WIDE, 0.45)

    # -- 1 problem statement --------------------------------------------------------------------------------------------------
    def p_prob_1(self, t):
        b = [node(s, 3.5, 1.1, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("Position 1", "from the centre", CYAN, -4.7, 1.5), ("Position 2", "from the centre", CYAN, -4.7, 0), ("Time of flight", None, AMBER, -4.7, -1.5), ("Lambert solver", None, INK, 0, 0), ("Velocity 1", "at the departure", OKAY, 4.7, .75), ("Velocity 2", "at the arrival", OKAY, 4.7, -.75))]
        L = lambda i, j: link(b[i], b[j])                                                                                           # noqa: E731
        self.show([b[0], b[1]])
        t.at("and a time of flight", b[2])
        t.at("The result consists", b[3], L(0, 3), L(1, 3), L(2, 3), L(3, 4), L(3, 5), b[4], b[5])

    def p_prob_2(self, t):
        tab = self._table(["", "Propagation", "Lambert's problem"], [["Given", "position, velocity, time", "two positions, time"], ["Unknown", "later state", "two velocities"], ["Type", "initial value problem", "boundary value problem"]], align="lll", size=28, dy=1.0, width=12.7, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-6.35, 2.2))
        self.show([tab.head])
        t.at("position and velocity are", tab.r[0])
        t.at("the state at a", tab.r[1])
        t.at("This is an initial", tab.r[2])
        t.at("always needs an iteration", callout("Always needs an iteration", AMBER, 28, head="Lambert's problem")(12.7).move_to([0, -2.4, 0]))

    def _case(self):
        return [self._earth(), self._ring(A), self._ring(B)]

    def p_prob_3(self, t):
        led = self.ledger(self.TX, callout("Circular orbit, 560 km", CYAN, 28, head="Departure"), callout("2000 km, 120° ahead", OKAY, 28, head="Target point"), callout("Only the time of flight", AMBER, 28, head="Varied"), gap=0.6)
        w = np.linspace(0, ANG, 40)
        c = np.array([*self.O, 0])
        self.show([*self._case(), Dot(self._q(P1), .11, color=INK), label("1", INK, 24).next_to(self._q(P1), RIGHT, .16), led[0]])
        t.at("It has to reach", Dot(self._q(P2), .11, color=INK), label("2", INK, 24).next_to(self._q(P2), UP + LEFT, .1), Line(c, self._q(P1), color=DIM, stroke_width=3), Line(c, self._q(P2), color=DIM, stroke_width=3),
             VMobject(color=AMBER, stroke_width=4).set_points_as_corners([c + .5 * np.array([np.cos(x), np.sin(x), 0]) for x in w]), label("120°", AMBER, 24).move_to(c + np.array([.55, .75, 0])), led[1])
        t.at("We vary only the", led[2])

    def p_prob_4(self, t):
        assert alpha(SHORT[20]) < 0 and all(alpha(SHORT[k]) > 0 for k in (25, 35, 60))
        up = np.linalg.norm(arc(60)[0][:3], axis=0).max()
        assert up > B + 1000
        led = self.ledger(self.TX, callout("20 min", ERR, 28, head="Hyperbola"), callout("25, 35, 60 min", OKAY, 28, head="Ellipses"), callout("Climbs above the target", CYAN, 28, head="Longer time"), gap=0.6)
        self.show([*self._case(), self._points()])
        t.at("For twenty minutes", self._path(arc(20)[0], ERR), led[0])
        t.at("For twenty-five", self._path(arc(25)[0], AMBER), self._path(arc(35)[0], OKAY), self._path(arc(60)[0], CYAN), led[1])
        t.at("With a longer time", led[2])

    def p_prob_5(self, t):
        v = {k: arc(k)[2] + arc(k)[3] for k in (20, 35, 60)}
        assert round(v[20], 1) == 11.7 and round(v[35], 2) == 1.29 and round(v[60], 1) == 5.8, v
        tab = self._table(["Time of flight", "Orbit", "Sum of both burns"], [["20 min", "hyperbola", "11.7 km/s"], ["35 min", "ellipse", "1.29 km/s"], ["60 min", "ellipse", "5.8 km/s"]], align="llr", size=30, dy=1.0, width=12.4, colors={0: ERR, 1: OKAY, 2: CYAN}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("eleven point seven", tab.r[0])
        t.at("one point two nine", tab.r[1])
        t.at("five point eight", tab.r[2])
        t.at("A time that differs", callout("Some minutes away from the best value are expensive", AMBER, 28)(12.4).move_to([0, -2.4, 0]))

    def p_prob_6(self, t):
        self.steps(t, (("", label("Assumptions", CYAN, 28, weight="BOLD")), ("The motion follows", callout("Only the central gravity", CYAN, 28, head="Two-body dynamics")), ("The burns are", callout("Instant change of the velocity", AMBER, 28, head="Impulsive burns")), ("the arc isn't checked", callout("Not checked by the solver", ERR, 28, head="Collision with the Earth"))), gap=0.42)

    def p_prob_7(self, t):
        self.steps(t, (("", callout("Orbit between two positions in a given time", CYAN, 29)), ("The results are the", callout("Results: velocities at both ends", OKAY, 29)), ("The time of flight", callout("The time selects the orbit and determines the cost", AMBER, 29))), self.KEY, 0.7)

    # -- 2 geometry -----------------------------------------------------------------------------------------------------------
    def p_geo_1(self, t):
        self.steps(t, (("", eq(r"\cos\Delta\nu = \frac{\mathbf r_1\cdot\mathbf r_2}{r_1\,r_2}", size=62, color=AMBER, cap="Transfer angle")), ("This equation gives", callout("Only from 0° to 180°", ERR, 28, head="Result of this equation")), ("although the spacecraft", callout("Can be larger than 180°", CYAN, 28, head="Real angle"))), gap=0.65)

    def p_geo_2(self, t):
        led = self.ledger(self.TX, callout("Angle below 180°", OKAY, 28, head="Short way"), callout("Angle above 180°", CYAN, 28, head="Long way"), callout("Exactly one solution", AMBER, 28, head="Way specified, no revolution"), gap=0.6)
        self.show([self._earth(), self._points()])
        t.at("The short way", self._path(arc(35)[0], OKAY), led[0])
        t.at("The long way", self._path(arc(90, -1)[0], CYAN), led[1])
        t.at("If the way is", led[2])

    def p_geo_3(self, t):
        self.steps(t, (("", callout("The user specifies the direction of motion", CYAN, 28, head="In practice")), ("A prograde orbit moves", eq(r"\text{prograde:}\quad h_z > 0", size=48, color=OKAY)), ("The cross product of", callout("Sign of the z component of r₁ × r₂", AMBER, 28, head="Direction of the short way")), ("If not", callout("Otherwise the long way is prograde", CYAN, 28))), gap=0.5)

    def p_geo_4(self, t):
        x, low, a, b = arc(35, -1)
        y, low2, c, d = arc(90, -1)
        assert -3000 < low < -2850 and low2 > 500 and round(c + d, 1) == 1.7, (low, low2, c + d)
        led = self.ledger(self.TX, callout("120° or 240°", CYAN, 28, head="Transfer angle"), callout("Through the Earth", ERR, 28, head="Long way, 35 min"), callout("1.7 km/s", OKAY, 28, head="Long way, 90 min"), gap=0.6)
        self.show([self._earth(), self._points(), led[0]])
        t.at("In thirty-five minutes", self._path(x, ERR), led[1])
        t.at("It needs about ninety", self._path(y, OKAY), led[2])

    def p_geo_5(self, t):
        led = self.ledger(self.TX, callout("Defined by both vectors", CYAN, 28, head="Transfer plane"), callout("Every plane is possible", ERR, 28, head="Exactly 180°"), callout("Exactly this case", AMBER, 28, head="Hohmann transfer"), gap=0.6)
        c = np.array([-3.3, -.35, 0])
        p, q = c + RIGHT * 2.1, c + LEFT * 2.5

        def plane(k, col):
            w = np.linspace(0, np.pi, 60)
            rr = 2.1 * (1 + w / np.pi * (2.5 / 2.1 - 1))
            return VMobject(color=col, stroke_width=4).set_points_as_corners([c + np.array([r * np.cos(x), k * r * np.sin(x), 0]) for r, x in zip(rr, w)])
        self.show([Circle(radius=.75, color="#3d6f9e", fill_opacity=.55, stroke_width=2).move_to(c), led[0]])
        t.at("This fails if the", Line(p, q, color=DIM, stroke_width=3), Dot(p, .11, color=INK), Dot(q, .11, color=INK), label("1", INK, 24).next_to(p, RIGHT, .16), label("2", INK, 24).next_to(q, LEFT, .16), led[1])
        t.at("and every plane through", plane(1, AMBER), plane(.6, CYAN), plane(.25, OKAY), plane(-.5, ERR))
        t.at("Most solvers", led[2])

    def p_geo_6(self, t):
        tab = self._table(["Angle 179°, 45 min", "Target in the plane", "0.5° outside"], [["Tilt of the transfer plane", "0°", "27°"], ["Departure burn", "1.3 km/s", "3.8 km/s"]], align="lrr", size=28, dy=1.1, width=12.7, colors={0: AMBER, 1: ERR}, at=(-6.35, 2.0))
        self.show([tab.head])
        t.at("The transfer plane is", tab.r[0])
        t.at("the departure burn", tab.r[1])
        t.at("from one point three", callout("A small change of the target causes a large change of the burn", ERR, 28)(12.7).move_to([0, -1.9, 0]))

    def p_geo_7(self, t):
        c = np.array([*self.O, 0])
        a, b = self._q(P1), self._q(P2)
        led = self.ledger(self.TX, callout("Semi-major axis", CYAN, 28, head="1"), callout("Sum of the distances", OKAY, 28, head="2"), callout("Chord", AMBER, 28, head="3"), gap=0.6)
        self.show([self._earth(), self._points(), label("Time depends on:", INK, 26, weight="BOLD").move_to([-6.45, 2.35, 0], aligned_edge=LEFT)])
        t.at("the semi-major axis", self._path(arc(35)[0], CYAN), led[0])
        t.at("the sum of the", Line(c, a, color=OKAY, stroke_width=5), Line(c, b, color=OKAY, stroke_width=5), led[1])
        t.at("the chord", Line(a, b, color=AMBER, stroke_width=5), led[2])

    def p_geo_8(self, t):
        self.steps(t, (("", callout("Energy depends only on the semi-major axis", CYAN, 28, head="Ellipse")), ("below a certain value", callout("Below it, no ellipse reaches both points", ERR, 28, head="Smallest semi-major axis")), ("This limit is the", callout("Exercise: use the distances to the two foci", AMBER, 28, head="Transfer with minimum energy"))), gap=0.7)

    def p_geo_9(self, t):
        self.steps(t, (("", callout("Angle from the scalar product, way from the direction", CYAN, 29)), ("At one hundred and", callout("180°: the plane is undefined", ERR, 29)), ("Close to this angle", callout("Near 180°: large changes of the velocity", AMBER, 29))), self.KEY, 0.7)

    # -- 3 universal variable -------------------------------------------------------------------------------------------------
    def p_uni_1(self, t):
        self.steps(t, (("", callout("Ellipse, parabola, hyperbola", CYAN, 28, head="Types of orbits")), ("The classical form", callout("Different equation for each type", ERR, 28, head="Classical form")), ("During an iteration", callout("Type can change from step to step", AMBER, 28, head="Iteration")), ("Therefore we need one", callout("One formulation for all orbits", OKAY, 28))), gap=0.42)

    def p_uni_2(self, t):
        self.steps(t, (("", callout("New independent variable instead of the time", CYAN, 28, head="Sundman, 1912")), ("Its rate of change", eq(r"\frac{d\chi}{dt} = \frac{\sqrt\mu}{r}", size=62, color=AMBER, cap="Universal variable")), ("Close to the Earth", callout("Quick close to the Earth, slow far away", OKAY, 28))), gap=0.6)

    def p_uni_3(self, t):
        c = 2 * np.pi * np.sqrt(A)
        assert round(c) == 523 and abs(fly(P1, np.array([0, np.sqrt(MU / A), 0]), 2 * np.pi * np.sqrt(A ** 3 / MU))[6, -1] - c) < 1e-3
        self.steps(t, (("", eq(r"\chi = \sqrt a\,\Delta E", size=66, color=AMBER, cap="Ellipse")), ("It starts at zero", callout("Same increase in every revolution", CYAN, 28, head="Revolutions")), ("In our circular orbit", callout("523 √km per revolution", OKAY, 28, head="Orbit at 560 km"))), gap=0.6)

    def p_uni_4(self, t):
        e = eq(r"\alpha = \frac1a = \frac{2}{r_0} - \frac{v_0^2}{\mu}", size=54, color=AMBER)(8).move_to([-6.2, 1.75, 0], aligned_edge=LEFT)
        tab = self._table(["Orbit", "Alpha", "Semi-major axis"], [["Ellipse", "positive", "positive"], ["Parabola", "zero", "infinite"], ["Hyperbola", "negative", "negative"]], align="lll", size=28, dy=.85, width=12.4, colors={0: OKAY, 1: AMBER, 2: ERR}, at=(-6.2, .7))
        self.show([e])
        t.at("Alpha is positive for", tab.head, tab.r[0])
        t.at("zero for a parabola", tab.r[1])
        t.at("negative for a hyperbola", tab.r[2])

    def p_uni_5(self, t):
        assert round(4 * np.pi ** 2, 1) == 39.5
        self.steps(t, (("", eq(r"z = \alpha\,\chi^2", size=66, color=AMBER, cap="Number without a unit")), ("For an ellipse", eq(r"z = \Delta E^2", size=50, color=OKAY, cap="Ellipse")), ("One complete revolution", callout("4π² = 39.5", CYAN, 28, head="One revolution")), ("For a hyperbola", callout("z is negative", ERR, 28, head="Hyperbola"))), gap=0.42)

    def p_uni_6(self, t):
        a = eq(r"C = \frac{1-\cos\sqrt z}{z},\quad S = \frac{\sqrt z-\sin\sqrt z}{\sqrt{z^3}}", size=42, color=OKAY, cap="z > 0")(12.4)
        b = eq(r"C = \frac{\cosh\sqrt{-z}-1}{-z},\quad S = \frac{\sinh\sqrt{-z}-\sqrt{-z}}{\sqrt{(-z)^3}}", size=42, color=ERR, cap="z < 0")(12.4)
        c = eq(r"C(0) = \tfrac12,\quad S(0) = \tfrac16", size=42, color=AMBER, cap="z = 0")(12.4)
        for m, y in ((a, 2.2), (b, .4), (c, -1.5)):
            m.move_to([-6.2, y, 0], aligned_edge=UP + LEFT)
        self.show([label("Stumpff functions", CYAN, 28, weight="BOLD").move_to([6.4, 2.1, 0], aligned_edge=RIGHT)])
        t.at("For positive values", a)
        t.at("for negative values", b)
        t.at("At zero they have", c)

    def p_uni_7(self, t):
        x = np.r_[np.linspace(-20, -.05, 90), np.linspace(.05, 40, 120)]
        P = Plot(self.FIG, (-20, 40), (0, 2.2), "z", "Stumpff functions", [-20, -10, 0, 10, 20, 30, 40], [0, .5, 1, 1.5, 2])
        led = self.ledger(self.TX, callout("Smooth", OKAY, 28, head="Transition at z = 0"), callout("One program, no separate case", CYAN, 28, head="All types of orbits"), gap=0.8)
        self.show([P, P.line(x, [closed(v) for v in x], CYAN, 5), P.tag("C", -16, closed(-16), CYAN, UP + RIGHT), P.line(x, [closed_s(v) for v in x], AMBER, 5), P.tag("S", -16, closed_s(-16), AMBER, UP)])
        t.at("They pass smoothly", P.line([0, 0], [0, 2.2], DIM, 3, dash=True), P.dots([0, 0], [.5, 1 / 6], INK, .1), led[0])
        t.at("This smooth transition is", led[1])

    def p_uni_8(self, t):
        self.steps(t, (("", callout("χ replaces the eccentric anomaly for all orbits", CYAN, 29)), ("Alpha is the reciprocal", callout("Sign of α: type of the orbit", AMBER, 29)), ("The Stumpff functions C", callout("C and S depend only on z, smooth at the parabola", OKAY, 29))), self.KEY, 0.7)

    # -- 4 numerical evaluation -----------------------------------------------------------------------------------------------
    def p_num_1(self, t):
        self.steps(t, (("", eq(r"C = \frac{1-\cos\sqrt z}{z}", size=62, color=AMBER, cap="Closed equation, small z")), ("The cosine of a", callout("Almost one", CYAN, 28, head="Cosine of a small angle")), ("Two nearly equal numbers", callout("Two nearly equal numbers: most digits cancel", ERR, 28, head="Loss of significance"))), gap=0.6)

    def p_num_2(self, t):
        v = {k: closed(10.0 ** -k) for k in (8, 12, 16)}
        assert 1e-9 < abs(v[8] / .5 - 1) < 1e-8 and 5e-5 < abs(v[12] / .5 - 1) < 1e-4 and v[16] == 0, v
        tab = self._table(["z", "C, double precision", "Correct digits"], [["$10^{-8}$", f"{v[8]:.12f}", "8"], ["$10^{-12}$", f"{v[12]:.12f}", "4"], ["$10^{-16}$", "0", "none"]], align="lrr", size=30, dy=1.0, width=12.0, colors={0: OKAY, 1: AMBER, 2: ERR}, at=(-6.0, 2.1))
        self.show([tab.head])
        t.at("ten to the minus eight", tab.r[0])
        t.at("ten to the minus twelve", tab.r[1])
        t.at("ten to the minus sixteen", tab.r[2])
        t.at("although the correct value", callout("Correct value: 0.5", CYAN, 28)(12.0).move_to([0, -2.4, 0]))

    def p_num_3(self, t):
        assert round(MU / A ** 3 * 1e6, 1) == 1.2
        self.steps(t, (("", label("Where small values of z occur", CYAN, 28, weight="BOLD")), ("A time step of", callout("Time step of 1 s: z of about 10⁻⁶", AMBER, 28, head="Low orbit")), ("Orbits close to", callout("Small z for every time step", CYAN, 28, head="Orbits close to a parabola")), ("every iteration that crosses", callout("From hyperbola to ellipse", ERR, 28, head="Iteration"))), gap=0.42)

    def p_num_4(self, t):
        import math
        q = 2 * math.sin(5e-4) ** 2 / 1e-6                    # without cancellation
        assert 7e-8 < 1 - q / .5 < 9e-8
        self.steps(t, (("", callout("Constants ½ and ⅙ if |z| < 10⁻⁶", CYAN, 28, head="Vallado, Algorithm 1")), ("but at the limit", callout("About 7 correct digits at the limit", AMBER, 28, head="Accuracy")), ("A general library should", callout("Accurate for every argument", OKAY, 28, head="General library"))), gap=0.7)

    def p_num_5(self, t):
        self.steps(t, (("", callout("Taylor series close to zero", OKAY, 28, head="Better solution")), ("You derive the first", label("Your own work", AMBER, 28, weight="BOLD")), ("Then you decide", bullet("Number of terms", size=28)), ("where the program changes", bullet("Point of change to the closed equation", size=28)), ("Both errors must be", callout("Both errors must be small at this point", ERR, 28))), gap=0.5)

    def p_num_6(self, t):
        self.steps(t, (("", callout("Calculation in higher precision", CYAN, 28, head="Reference")), ("Use arguments on both", bullet("Both sides of the change", size=28)), ("on a logarithmic scale", bullet("Logarithmic scale, positive and negative", size=28)), ("A test at a", callout("A few round values wouldn't find the error", ERR, 28))), gap=0.6)

    def p_num_7(self, t):
        with np.errstate(over="ignore"):
            assert np.isfinite(np.cosh(710.0)) and np.isinf(np.cosh(711.0))
        self.steps(t, (("", callout("Hyperbolic functions grow exponentially", CYAN, 28, head="Negative z")), ("the largest double precision", eq(r"\sqrt{-z} > 710", size=56, color=ERR, cap="Overflow in double precision")), ("A solver that searches", callout("Restrict the search interval", OKAY, 28, head="Solver"))), gap=0.6)

    def p_num_8(self, t):
        self.steps(t, (("", callout("Closed equations lose digits close to zero", ERR, 29)), ("Use a series there", callout("Series, tested against higher precision", OKAY, 29)), ("The same loss of", callout("Avoid the subtraction of nearly equal numbers", AMBER, 29))), self.KEY, 0.7)

    # -- 5 propagation --------------------------------------------------------------------------------------------------------
    def p_prop_1(self, t):
        self.steps(t, (("", callout("Position, velocity, time step", CYAN, 28, head="Given")), ("The equation connects", eq(r"\sqrt\mu\,\Delta t = \frac{r_0 v_{r0}}{\sqrt\mu}\,\chi^2 C + (1-\alpha r_0)\,\chi^3 S + r_0\,\chi", size=46, color=AMBER, cap="Kepler's equation in universal form")), ("It contains the initial", callout("Initial distance, radial speed, α, C and S", OKAY, 28, head="Known quantities"))), gap=0.6)

    def p_prop_2(self, t):
        x = arc(35)[0]
        P = Plot(self.FIG, (0, 190), (0, 37), "χ, √km", "Time, min", [0, 50, 100, 150], [0, 10, 20, 30])
        led = self.ledger(self.TX, eq(r"\sqrt\mu\,\frac{dt}{d\chi} = r", size=46, color=AMBER, cap="Slope"), callout("Always positive", OKAY, 28, head="Distance r"), callout("Exactly one", CYAN, 28, head="Solutions"), gap=0.5)
        self.show([P, P.line(x[6], np.linspace(0, 35, x.shape[1]), CYAN, 5)])
        t.at("It is the distance", led[0])
        t.at("The distance is always", led[1])
        t.at("there is exactly one", P.line([0, x[6, -1]], [35, 35], DIM, 3, dash=True), P.dots([x[6, -1]], [35], AMBER, .12), led[2])

    def p_prop_3(self, t):
        first = np.sqrt(MU) * alpha(S35) * 2100
        end = fly(P1, np.array([*S35, 0]), 2100)[6, -1]
        assert round(first) == 167 and abs(end - 176.854035) < 2e-5, (first, end)
        tab = self._table(["Newton's method", "χ, √km"], [["First estimate", "166.642262"], ["Step 1", "176.921591"], ["Step 2", "176.854038"], ["Step 3", "176.854035"]], align="lr", size=29, dy=.9, width=11.6, colors={0: DIM, 1: AMBER, 2: CYAN, 3: OKAY}, at=(-5.8, 2.2))
        self.show([tab.head])
        t.at("The first estimate assumes", tab.r[0])
        t.at("The first Newton step", tab.r[1])
        t.at("the next one", tab.r[2])
        t.at("The third step changes", tab.r[3])

    def p_prop_4(self, t):
        x = arc(35)[0]
        f, g = np.linalg.solve(np.column_stack([P1[:2], S35]), x[:2, -1])
        assert round(f, 2) == -.61 and round(g) == 901, (f, g)
        self.steps(t, (("", eq(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0", size=62, color=AMBER, cap="New position")), ("In our example", callout("f = −0.61,  g = 901 s", CYAN, 28, head="Lagrange coefficients, 35 min")), ("The motion stays in", callout("Two vectors are sufficient in one plane", OKAY, 28))), gap=0.65)

    def p_prop_5(self, t):
        self.steps(t, (("", eq(r"\mathbf v = \dot f\,\mathbf r_0 + \dot g\,\mathbf v_0", size=56, color=CYAN, cap="New velocity")), ("The four coefficients", eq(r"f\,\dot g - \dot f\,g = 1", size=56, color=AMBER, cap="Condition")), ("This follows from", callout("From the constant angular momentum, a cheap test", OKAY, 28))), gap=0.6)

    def p_prop_6(self, t):
        self.steps(t, (("", callout("Numerical integration", CYAN, 28, head="Reference")), ("The difference is below", callout("Below 1 mm", OKAY, 28, head="Ellipse, 35 min")), ("also for the hyperbola", callout("Below 1 mm", OKAY, 28, head="Hyperbola, 20 min")), ("The same program calculated", callout("Same program for both types", AMBER, 28))), gap=0.45)

    def p_prop_7(self, t):
        tab = self._table(["", "Universal variable", "Integration"], [["Effort", "nearly constant", "grows with the time"], ["Forces", "central gravity only", "all relevant forces"], ["Use", "planning tools", "precise predictions"]], align="lll", size=28, dy=1.0, width=12.7, colors={0: OKAY, 1: ERR, 2: CYAN}, at=(-6.35, 2.0))
        self.show([tab.head])
        t.at("the constant effort", tab.r[0])
        t.at("The disadvantage is", tab.r[1])
        t.at("For precise predictions", tab.r[2])

    def p_prop_8(self, t):
        self.steps(t, (("", callout("Time as a function of χ", CYAN, 29)), ("Newton's method solves it", callout("Newton's method, the derivative is the distance", OKAY, 29)), ("The Lagrange coefficients", callout("f and g give the new position and velocity", AMBER, 29))), self.KEY, 0.7)

    # -- 6 solution -----------------------------------------------------------------------------------------------------------
    def p_sol_1(self, t):
        self.steps(t, (("", callout("Initial velocity and α", ERR, 28, head="Unknown")), ("The two positions are", callout("Two positions, transfer angle", OKAY, 28, head="Known")), ("express everything else", callout("Everything else is a function of z", AMBER, 28, head="Idea")), ("Every value of z", callout("One z: one orbit with its own time of flight", CYAN, 28))), gap=0.42)

    def p_sol_2(self, t):
        self.steps(t, (("", eq(r"A = \sin\Delta\nu\,\sqrt{\frac{r_1 r_2}{1-\cos\Delta\nu}}", size=50, color=CYAN, cap="Constant")), ("It is positive for", callout("Short way: A > 0, long way: A < 0", CYAN, 28)), ("The second one", eq(r"y = r_1 + r_2 + A\,\frac{z\,S - 1}{\sqrt C}", size=50, color=AMBER, cap="Depends on z"))), gap=0.5)

    def _time(self):
        P = Plot(self.FIG, (-10, 15), (0, 130), "z", "Time of flight, min", [-10, -5, 0, 5, 10, 15], [0, 30, 60, 90, 120])
        z, m = zip(*CURVE)
        return P, P.line(z, m, CYAN, 5, smooth=True)

    def p_sol_3(self, t):
        P, c = self._time()
        x = arc(20)[0]                                  # z of the hyperbola from the integration lies on the curve
        assert abs(np.interp(alpha(SHORT[20]) * x[6, -1] ** 2, *zip(*CURVE)) - 20) < .1
        led = self.ledger(self.TX, callout("20.9 min", AMBER, 28, head="Parabola, z = 0"), callout("Hyperbolas, faster", ERR, 28, head="Left"), callout("Ellipses, slower", OKAY, 28, head="Right"), gap=0.6)
        self.show([P, c])
        t.at("The parabola needs", P.dots([0], [20.88], AMBER, .13), led[0])
        t.at("Faster transfers are", P.tag("hyperbolas", -5, 27, ERR, UP), led[1])
        t.at("Slower ones are", P.tag("ellipses", 5, 62, OKAY, UP), led[2])

    def p_sol_4(self, t):
        P, c = self._time()
        x = arc(35)[0]
        z = alpha(S35) * x[6, -1] ** 2
        assert round(z, 2) == 3.93, z
        led = self.ledger(self.TX, callout("Increases everywhere", CYAN, 28, head="Curve"), callout("z = 3.93", AMBER, 28, head="35 min"), callout("Search for one number", OKAY, 28, head="Main idea"), gap=0.6)
        self.show([P, c, led[0]])
        t.at("for thirty-five minutes", P.line([-10, z], [35, 35], AMBER, 3, dash=True), P.line([z, z], [0, 35], AMBER, 3, dash=True), P.dots([z], [35], AMBER, .13), led[1])
        t.at("The solution of a", led[2])

    def p_sol_5(self, t):
        P, c = self._time()
        led = self.ledger(self.TX, callout("Mustn't be negative", CYAN, 28, head="Quantity y"), callout("z above −7.0", ERR, 28, head="Short way, example"), callout("No such limit", OKAY, 28, head="Long way"), gap=0.6)
        w = P.at(-10, 0), P.at(-6.99, 125)
        bad = Rectangle(width=w[1][0] - w[0][0], height=w[1][1] - w[0][1], color=ERR, fill_opacity=.22, stroke_width=0).move_to((w[0] + w[1]) / 2)
        self.show([P, c])
        t.at("The quantity y", led[0])
        t.at("In our example", bad, led[1])
        t.at("On the long way", led[2])

    def p_sol_6(self, t):
        tab = self._table(["35 min, accuracy 1 µs", "Steps", "Property"], [["Bisection", "33", "always converges"], ["Newton, start at z = 0", "4", "fast"]], align="lrl", size=29, dy=1.0, width=12.6, colors={0: OKAY, 1: AMBER}, at=(-6.3, 2.1))
        self.show([tab.head])
        t.at("The interval is divided", callout("Keep the half that contains the solution", CYAN, 28, head="Bisection")(12.6).move_to([0, -1.9, 0]))
        t.at("our example needs", tab.r[0])
        t.at("Newton's method needs", tab.r[1])

    def p_sol_7(self, t):
        self.steps(t, (("", callout("Can fail for difficult hyperbolic cases", ERR, 28, head="Newton's method")), ("If we require a", callout("1 min: step 2 leaves the valid range", AMBER, 28, head="Example")), ("A robust solver therefore", callout("Newton step inside the interval, otherwise bisection", OKAY, 28, head="Robust solver"))), gap=0.7)

    def p_sol_8(self, t):
        self.steps(t, (("", label("Other solvers", CYAN, 28, weight="BOLD")), ("An example is the", callout("Izzo, 2015", CYAN, 28, head="Example")), ("It uses a different", bullet("Different variable, very good first estimate", size=28)), ("it converges in only", callout("Two iterations without complete revolutions", OKAY, 28))), gap=0.55)

    def p_sol_9(self, t):
        tab = self._table(["Short way, 3 hours", "Semi-major axis", "Lowest point of the orbit"], [["No revolution", "11 624 km", "inside the Earth"], ["One revolution, first", "9345 km", "285 km altitude"], ["One revolution, second", "7576 km", "inside the Earth"]], align="lrl", size=28, dy=.95, width=12.8, colors={0: CYAN, 1: OKAY, 2: AMBER}, at=(-6.4, 1.7))
        self.show([label("Time long enough: complete revolutions possible", INK, 26, weight="BOLD").move_to([-6.45, 2.2, 0], aligned_edge=LEFT)])
        t.at("one complete revolution is", callout("Possible above 145 min", CYAN, 28, head="One revolution")(12.8).move_to([0, -2.6, 0]))
        t.at("For three hours", tab.head, tab.r[0])
        t.at("two with a complete", tab.r[1], tab.r[2])

    def p_sol_10(self, t):
        self.steps(t, (("", eq(r"f = 1 - \frac{y}{r_1},\quad g = A\sqrt{\frac{y}{\mu}},\quad \dot g = 1 - \frac{y}{r_2}", size=48, color=AMBER, cap="Lagrange coefficients")), ("They connect the two", callout("Step to both velocities", CYAN, 28, head="Your own work")), ("Check afterwards", callout("Same angular momentum at both ends", OKAY, 28, head="Check"))), gap=0.65)

    def p_sol_11(self, t):
        self.steps(t, (("", callout("Search for one number z", CYAN, 29)), ("Keep y positive", callout("Keep y positive, protect Newton's method", ERR, 29)), ("remember that longer times", callout("Longer times: also complete revolutions", AMBER, 29))), self.KEY, 0.7)

    # -- 7 porkchop plots -----------------------------------------------------------------------------------------------------
    def p_map_1(self, t):
        c = np.array([-3.3, -.35, 0])
        k = 2.3 / 1.62
        w = np.linspace(0, 1, 90)
        led = self.ledger(self.TX, callout("Position of the Earth", CYAN, 28, head="Departure date"), callout("Position of the planet", ERR, 28, head="Arrival date"), callout("Around the Sun", AMBER, 28, head="Lambert's problem"), gap=0.6)
        th = 160 * DEG * w
        rr = k * (1 + .52 * w ** 1.5)
        p, q = c + np.array([k, 0, 0]), c + 1.52 * k * np.array([np.cos(160 * DEG), np.sin(160 * DEG), 0])
        self.show([Dot(c, .17, color=AMBER), label("Sun", AMBER, 24).next_to(c, DOWN, .2)])
        t.at("from the position of", Circle(radius=k, color=CYAN, stroke_width=3).move_to(c), Dot(p, .11, color=CYAN), label("Earth", CYAN, 24).next_to(p, LEFT, .16), led[0])
        t.at("to the position of", Circle(radius=1.52 * k, color=ERR, stroke_width=3).move_to(c), Dot(q, .11, color=ERR), label("planet", ERR, 24).next_to(q, UP + LEFT, .08), led[1])
        t.at("Lambert's problem gives", VMobject(color=AMBER, stroke_width=5).set_points_smoothly([c + r * np.array([np.cos(x), np.sin(x), 0]) for r, x in zip(rr, th)]), led[2])

    def p_map_2(self, t):
        self.steps(t, (("", eq(r"\mathbf v_\infty = \mathbf v_{\text{spacecraft}} - \mathbf v_{\text{planet}}", size=52, color=CYAN, cap="Velocity relative to the planet, large distance")), ("At departure", eq(r"C_3 = v_\infty^2", size=60, color=AMBER, cap="Departure")), ("the payload tables of", callout("Payload tables of launch vehicles use C₃", OKAY, 28))), gap=0.6)

    def p_map_3(self, t):
        P = Plot(self.FIG, (0, 10), (0, 10), "Departure date", "Arrival date", [2, 4, 6, 8], [2, 4, 6, 8], fx=lambda v: " ", fy=lambda v: " ")
        led = self.ledger(self.TX, callout("Departure date", CYAN, 28, head="Horizontal axis"), callout("Arrival date", OKAY, 28, head="Vertical axis"), callout("One Lambert solution", AMBER, 28, head="Each point"), gap=0.6)
        self.show([P])
        t.at("The departure date is", led[0])
        t.at("the arrival date on", led[1])
        t.at("Each point is the", P.dots(*(v.ravel() for v in np.meshgrid(np.arange(1, 10), np.arange(1, 10))), AMBER, .06), led[2])

    MON = {17: "Nov", 47: "Dec", 78: "Jan"}
    ARR = {0: "Jun 2029", 61: "Aug", 122: "Oct", 183: "Dec", 245: "Feb 2030"}

    def _map(self, levels, arrival=False):
        """Contours; the line breaks where the two regions meet. Returns the axes, the lines and their names."""
        x, y, c3, vi = mars()
        P = Plot(self.FIG, (0, 100), (0, 256), "Departure 2028–2029", "Arrival", [*self.MON], [*self.ARR], fx=self.MON.get, fy=self.ARR.get)
        g = VGroup()
        cs = contourpy.contour_generator(x, y, vi if arrival else c3)
        for v, col in levels:
            for q in cs.lines(v):
                if len(q) > 4:
                    g.add(P.line(q[:, 0], q[:, 1], col, 4))
        return P, g

    LV = ((9.5, OKAY), (12, CYAN), (16, AMBER), (25, ERR))

    def p_map_4(self, t):
        P, g = self._map(self.LV)
        led = self.ledger(self.TX, VGroup(*[VGroup(Line(ORIGIN, RIGHT * .7, color=c, stroke_width=6), label(f"{v:g} km²/s²", c, 24)).arrange(RIGHT, buff=.25) for v, c in self.LV]).arrange(DOWN, buff=.18, aligned_edge=LEFT), callout("Short way", CYAN, 28, head="Lower region"), callout("Long way", OKAY, 28, head="Upper region"), gap=0.55)
        self.show([P])
        t.at("The lines show C three", g, led[0])
        t.at("The lower one belongs", led[1])
        t.at("the upper one to", led[2])

    def p_map_5(self, t):
        x, y, c3, vi = mars()
        assert 8.9 < c3.min() < 9.1 and all(abs(c3[np.argmin(abs(y - q)), np.argmin(abs(x - p))] - 9) < .1 for p, q in ((56, 49), (45, 131)))
        P, g = self._map(self.LV)
        a, b = (56, 49), (45, 131)                      # 2028-12-10 to 2029-07-20 and 2028-11-29 to 2029-10-10
        led = self.ledger(self.TX, callout("10 December, 222 days", CYAN, 28, head="Short way: 9.0 km²/s²"), callout("29 November, 315 days", OKAY, 28, head="Long way: 9.0 km²/s²"), callout("Why is there a ridge?", AMBER, 28, head="Question of the lesson"), gap=0.6)
        self.show([P, g])
        t.at("The short way starts", P.dots([a[0]], [a[1]], INK, .11), led[0])
        t.at("The long way starts", P.dots([b[0]], [b[1]], INK, .11), led[1])
        t.at("The lesson asks you", led[2])

    def p_map_6(self, t):
        tab = self._table(["Transfer", "Departure", "Arrival", "C₃, km²/s²", "Arrival speed"], [["Short way", "10 Dec", "20 Jul", "9.0", "4.9 km/s"], ["Long way", "29 Nov", "10 Oct", "9.0", "3.2 km/s"], ["Long way", "20 Nov", "17 Sep", "9.3", "3.0 km/s"]], align="lllrr", size=27, dy=.95, width=12.9, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-6.45, 2.1))
        self.show([tab.head])
        t.at("On the short way", tab.r[0])
        t.at("on the long way", tab.r[1])
        t.at("If it leaves nine", tab.r[2])
        t.at("This saves propellant", callout("Lower arrival speed: less propellant at Mars", OKAY, 28)(12.9).move_to([0, -2.3, 0]))

    def p_map_7(self, t):
        d, v = np.arange(26, 58, 2), [11.0, 10.6, 10.1, 9.8, 9.5, 9.3, 9.1, 9.1, 9.1, 9.2, 9.4, 9.8, 10.2, 10.9, 11.8, 13.1]
        x, y, c3, vi = mars()
        row = c3[np.argmin(abs(y - 112))]                                                       # 2029-09-21
        assert y[np.argmin(abs(y - 112))] == 112 and np.allclose(np.interp(x[9:19], d, v), row[9:19], atol=.12), (x, row)
        P = Plot(self.FIG, (24, 58), (8, 14), "Departure 2028", "C₃, km²/s²", [27, 37, 47, 57], [8, 10, 12, 14], fx={27: "11 Nov", 37: "21 Nov", 47: "1 Dec", 57: "11 Dec"}.get)
        led = self.ledger(self.TX, callout("Weather, technical delays", CYAN, 28, head="Launch period"), callout("14 November to 4 December", OKAY, 28, head="20 days below 10.3"), callout("For the largest value", AMBER, 28, head="Launch vehicle"), gap=0.6)
        self.show([P, P.line(d, v, CYAN, 5, smooth=True), led[0]])
        t.at("C three stays below", P.line([30, 50], [10.3, 10.3], OKAY, 5), P.dots([30, 50], [10.1, 10.2], OKAY, .11), led[1])
        t.at("The launch vehicle is", led[2])

    def p_map_8(self, t):
        assert 101 * 257 > 20000
        self.steps(t, (("", callout("More than 20 000 points", CYAN, 28, head="Resolution of one day")), ("The solver must therefore", callout("Fast, and never fails silently", AMBER, 28, head="Solver")), ("Mark a point without", callout("Mark as invalid, not as zero", ERR, 28, head="Point without a solution"))), gap=0.7)

    def p_map_9(self, t):
        self.steps(t, (("", callout("Map of Lambert solutions over two dates", CYAN, 29)), ("C three determines", callout("C₃: launch vehicle, arrival speed: braking burn", AMBER, 29)), ("Their minima are at", callout("Different dates: a compromise", OKAY, 29))), self.KEY, 0.7)

    # -- 8 verification -------------------------------------------------------------------------------------------------------
    def p_ver_1(self, t):
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, .7, 0), size=24) for s, u, c, x in (("Lambert solver", "initial velocity", CYAN, -4.6), ("Integration", "independent method", AMBER, 0), ("Final position", "equal to the target?", OKAY, 4.6))]
        x = fly(P1, np.array([*S35, 0]), 2100)
        assert np.linalg.norm(x[:3, -1] - P2) < 1e-6
        self.show([b[0]])
        t.at("propagate it over", link(b[0], b[1]), b[1])
        t.at("The final position must", link(b[1], b[2]), b[2])
        t.at("the difference is", callout("Difference far below 1 mm", OKAY, 28, head="Example, 35 min")(12.9).move_to([0, -1.7, 0]))

    def p_ver_2(self, t):
        self.steps(t, (("", callout("Two points on a circle: circular speed", CYAN, 28, head="Known result")), ("Exchange the two points", callout("Same velocities, opposite sign", OKAY, 28, head="Backwards")), ("Test short and long", callout("Both ways, hyperbolas, angles near 0° and 180°", AMBER, 28, head="Special cases"))), gap=0.7)

    def p_ver_3(self, t):
        v = {k: arc(k)[1] for k in (20, 25, 30, 35)}
        assert round(v[20]) == -812 and round(v[25]) == -244 and round(v[30]) == 270 and round(v[35]) == 560, v
        tab = self._table(["Time of flight", "Lowest altitude on the arc", "Flight"], [["20 min", "−812 km", "impossible"], ["25 min", "−244 km", "impossible"], ["30 min", "270 km", "possible"], ["35 min", "560 km", "possible"]], align="lrl", size=28, dy=.85, width=12.5, colors={0: ERR, 1: ERR, 2: OKAY, 3: OKAY}, at=(-6.25, 2.25))
        self.show([tab.head])
        t.at("For twenty minutes", tab.r[0])
        t.at("for twenty-five minutes", tab.r[1])
        t.at("For thirty minutes", tab.r[2], tab.r[3])
        t.at("so check the path", callout("The solver reports all of them as valid", AMBER, 28)(12.5).move_to([0, -2.65, 0]))

    def p_ver_4(self, t):
        a = (A + B) / 2
        d = np.sqrt(MU * (2 / A - 1 / a)) - np.sqrt(MU / A) + np.sqrt(MU / B) - np.sqrt(MU * (2 / B - 1 / a))
        T = np.pi * np.sqrt(a ** 3 / MU) / 60
        assert round(d, 2) == .68 and round(T) == 56 and 1.8 < (arc(35)[2] + arc(35)[3]) / d < 2, (d, T)
        tab = self._table(["560 km to 2000 km", "Velocity change", "Time"], [["Hohmann transfer", "0.68 km/s", "56 min"], ["Lambert, 35 min", "1.29 km/s", "35 min"]], align="lrr", size=30, dy=1.05, width=12.4, colors={0: OKAY, 1: AMBER}, at=(-6.2, 2.0))
        self.show([tab.head])
        t.at("The Hohmann transfer between", tab.r[0])
        t.at("Our best case", tab.r[1])
        t.at("The difference is the", callout("Price of the condition on the time", CYAN, 28)(12.4).move_to([0, -1.9, 0]))

    @staticmethod
    @lru_cache
    def _real():
        """The 35-minute solution on an orbit with 50 degrees of inclination, with the flattening of the Earth: miss in km."""
        i = 50 * DEG
        R = np.array([[1, 0, 0], [0, np.cos(i), -np.sin(i)], [0, np.sin(i), np.cos(i)]])
        return np.linalg.norm(fly(R @ P1, R @ np.array([*S35, 0]), 2100, 1.08262668e-3)[:3, -1] - R @ P2)

    def p_ver_5(self, t):
        assert round(self._real()) == 18, self._real()
        self.steps(t, (("", callout("Central gravity", CYAN, 28, head="Lambert's model")), ("the spacecraft misses the", callout("18 km from the target point after 35 min", ERR, 28, head="With the flattening, inclination 50°")), ("For flights over many", callout("Only a first estimate", AMBER, 28, head="Many revolutions"))), gap=0.7)

    def p_ver_6(self, t):
        tab = self._table(["Accurate model", "Miss"], [["Lambert's solution", "18 km"], ["First correction", "20 m"], ["Second correction", "below 1 mm"]], align="lr", size=30, dy=.9, width=12.0, colors={0: ERR, 1: AMBER, 2: OKAY}, at=(-6.0, 1.7))
        self.show([label("Propagate, measure the miss, correct the velocity", CYAN, 26, weight="BOLD").move_to([-6.0, 2.2, 0], aligned_edge=LEFT)])
        t.at("In our example", tab.head, tab.r[0], tab.r[1])
        t.at("the second one to", tab.r[2])
        t.at("The total change is", callout("10.5 m/s in total", OKAY, 28, head="Change of the velocity")(12.0).move_to([0, -2.45, 0]))

    def p_ver_7(self, t):
        v = np.array([*S35, 0])
        J = np.array([(fly(P1, v + 1e-3 * e, 2100)[:3, -1] - fly(P1, v - 1e-3 * e, 2100)[:3, -1]) / 2e-3 for e in np.eye(3)]).T
        assert round(np.linalg.svd(J)[1][0] / 1e3, 1) == 4.9, np.linalg.svd(J)[1]
        self.steps(t, (("", callout("Up to 4.9 km after 35 min", ERR, 28, head="Error of 1 m/s at departure")), ("No thruster is perfect", callout("At least one correction burn", AMBER, 28, head="Real transfer")), ("its propellant must be", callout("Include its propellant", OKAY, 28, head="Budget"))), gap=0.7)

    def p_ver_8(self, t):
        self.steps(t, (("", callout("Propagate, check the lowest altitude", CYAN, 29)), ("Use Lambert's solution as", callout("First estimate for a model with all relevant forces", OKAY, 29)), ("Then correct it in", callout("Correct in a few steps, plan a correction burn", AMBER, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Orbit between two positions in a given time", CYAN, 28, head="Lambert's problem")), ("The direction of motion", callout("Selects the short or the long way", OKAY, 28, head="Direction of motion")), ("At a transfer angle", callout("Plane isn't defined", ERR, 28, head="180°"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Same equations for all types of orbits", CYAN, 28, head="Universal variable")), ("The solver searches one", callout("One number with the correct time of flight", OKAY, 28, head="Solver")), ("Close to zero", callout("Series close to zero", AMBER, 28, head="Stumpff functions"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Best dates for departure and arrival", CYAN, 28, head="Porkchop plot")), ("A mathematical solution must", label("Verification", OKAY, 28, weight="BOLD")), ("verified by propagation", bullet("Propagation, lowest altitude", size=28)), ("with an accurate model", bullet("Accurate model of the forces", size=28))), gap=0.6)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Stumpff functions, propagation, Lambert solver", CYAN, 28, head="Lesson")), ("you create a map", bullet("Map of the velocity change", size=28)), ("The next lecture is", callout("Orbit from a few positions or directions", OKAY, 28, head="Lecture 8.3: Initial orbit determination"))), gap=0.7)
