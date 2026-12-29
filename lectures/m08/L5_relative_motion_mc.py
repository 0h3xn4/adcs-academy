"""m08.L5 Relative motion and Monte Carlo: the pictures (script: L5_relative_motion_mc.script.md).

All trajectories are integrated step by step. The file holds neither the closed solution and its transition matrix nor the calculation of
the two manoeuvres, because they are exercises of the course. The manoeuvres and the statistics are given as numbers.

Not shown: the solution x(t), the condition for a motion without drift, the drift for a given height, the cross-track solution, the
covariance of the execution errors, the standard error of a probability and the number of runs for zero failures."""

from functools import lru_cache
from pathlib import Path

from scipy.integrate import solve_ivp

from adcs_academy.lecture_pro import *  # noqa: F403

MU, A = 398600.4418e9, 6378137.0 + 520e3                                                                          # m, s
N = np.sqrt(MU / A ** 3)
T = 2 * np.pi / N
START, HOLD = -4000.0, -300.0                                                                                     # in-track, m
BURN = {2520: (-1.2615, .1163), T / 2: (-1.0193, 0.0), .8 * T: (-.2839, -.1948)}         # first manoeuvre (radial, in-track), m/s
SIGMA, CORR = (38.98, 81.43), -.8908                                                      # linear covariance: radial, in-track, m


@lru_cache
def path(x, y, vx, vy, end, m=241):
    """Relative motion in the orbital plane without thrust, integrated: in-track, radial (m)."""
    s = solve_ivp(lambda _, q: [q[2], q[3], 3 * N * N * q[0] + 2 * N * q[3], -2 * N * q[2]], (0, end), [x, y, vx, vy], t_eval=np.linspace(0, end, m), rtol=1e-10, atol=1e-8).y
    return s[1], s[0]


def cloud():
    return np.loadtxt(Path(__file__).with_name("L5_monte_carlo.csv"), delimiter=",")


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 8   Flight dynamics   |   Lecture 5", CYAN, 24), para("Relative motion and Monte Carlo", 13, 40, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 2.9, 1.0, c, at=(x, -.6, 0), size=24) for s, c, x in (("Docking", CYAN, -5.0), ("Inspection", AMBER, -1.7), ("Formation", OKAY, 1.6), ("Debris removal", INK, 4.9))]
        self.show([head])
        t.at("for docking", b[0])
        t.at("for inspection and", b[1])
        t.at("for formation flying", b[2])
        t.at("for the removal", b[3])

    def p_open_2(self, t):
        self.steps(t, (("", callout("Correct, but it doesn't show the effect of a manoeuvre", ERR, 28, head="Two separate orbits")), ("The better way is", callout("Moves with one of the satellites", CYAN, 28, head="Relative coordinate system")), ("the motion follows from", callout("Linear equations with a simple solution", OKAY, 28))), gap=0.7)

    def p_open_3(self, t):
        self.steps(t, (("", callout("Never exactly the commanded velocity change", ERR, 28, head="Thruster")), ("We therefore need", callout("Probability of the results, not only one trajectory", AMBER, 28, head="Needed")), ("The standard tool is", callout("Monte Carlo simulation", OKAY, 28, head="Tool"))), gap=0.7)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Rotating axes, transition matrix, covariance", CYAN, 28, head="Assumed (modules 2 and 7, lecture 8.4)")), ("Two results are your", label("Your own work", AMBER, 28, weight="BOLD")), ("You derive the radial", bullet("Radial solution of the linear equations", size=28)), ("you find the initial", bullet("Initial velocity without a drift", size=28))), gap=0.55)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one defines", "Section two contains", "section three their", "Section four calculates", "Section five is", "Section six treats", "section seven the", "section eight the"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("plan a transfer", bullet("Relative trajectory, transfer to a hold point", size=28)), ("You can judge whether", bullet("Safety if a manoeuvre fails", size=28)), ("You can calculate the", bullet("Scatter of the result in two ways", size=28)), ("how certain your statistics", bullet("Uncertainty of the statistics", size=28))), self.WIDE, 0.5)

    # -- 1 frame --------------------------------------------------------------------------------------------------------------
    def _orbit(self):
        c, r = np.array([-3.6, -3.9, 0]), 5.0
        on = lambda a, q=r: c + q * np.array([np.cos(a * DEGREES), np.sin(a * DEGREES), 0])                                     # noqa: E731
        g = VGroup(VMobject(color="#3d6f9e", stroke_width=5).set_points_as_corners([on(a, 2.9) for a in np.linspace(35, 145, 60)]), VMobject(color=DIM, stroke_width=3).set_points_as_corners([on(a) for a in np.linspace(55, 127, 60)]))
        return on, g

    def p_frame_1(self, t):
        on, g = self._orbit()
        a, b = on(80), on(112, 5.45)
        led = self.ledger(self.TX, callout("Reference, target", CYAN, 28, head="Chief"), callout("Moves relative to it", AMBER, 28, head="Deputy, chaser"), callout("Chief → deputy", OKAY, 28, head="Relative position"), gap=0.6)
        self.show([g, Dot(a, .14, color=CYAN), label("chief", CYAN, 24).next_to(a, UP + RIGHT, .1), led[0]])
        t.at("The other one is", Dot(b, .14, color=AMBER), label("deputy", AMBER, 24).next_to(b, UP, .15), led[1])
        t.at("The relative position is", arrow2(a, b, OKAY, 6), MathTex(r"\boldsymbol\rho", font_size=40, color=OKAY).move_to((a + b) / 2 + DOWN * .4), led[2])

    def _axes(self, on, k=1.6):
        a = on(80)
        r = (a - on(80, 0)) / 5.0
        s = np.array([r[1], -r[0], 0])
        return a, r, s, k

    def p_frame_2(self, t):
        on, g = self._orbit()
        a, r, s, k = self._axes(on)
        led = self.ledger(self.TX, callout("Away from the Earth", CYAN, 28, head="x  radial"), callout("Angular momentum", OKAY, 28, head="z  cross-track"), callout("Direction of flight", AMBER, 28, head="y  in-track"), gap=0.6)
        self.show([g, Dot(a, .12, color=INK)])
        t.at("The first axis is", arrow2(a, a + k * r, CYAN, 6), MathTex("x", font_size=40, color=CYAN).move_to(a + (k - .2) * r + .3 * s), led[0])
        t.at("The third axis is", Circle(.24, color=OKAY, stroke_width=4).move_to(a - .55 * r - .3 * s), Line(a - .55 * r - .3 * s + .144 * (UP + RIGHT), a - .55 * r - .3 * s - .144 * (UP + RIGHT), color=OKAY, stroke_width=4), Line(a - .55 * r - .3 * s + .144 * (UP + LEFT), a - .55 * r - .3 * s - .144 * (UP + LEFT), color=OKAY, stroke_width=4), MathTex("z", font_size=40, color=OKAY).move_to(a - .55 * r - .8 * s), led[1])
        t.at("The second axis completes", arrow2(a, a + k * s, AMBER, 6), MathTex("y", font_size=40, color=AMBER).move_to(a + (k + .25) * s), led[2])

    def p_frame_3(self, t):
        tab = self._table(["Definition", "First axis", "Third axis"], [["This lecture", "away from the Earth", "angular momentum"], ["Space Shuttle", "direction of flight", "to the Earth"]], align="lll", size=28, dy=1.05, width=12.7, colors={0: CYAN, 1: AMBER}, at=(-6.35, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("The local vertical", tab.r[1])
        t.at("Clohessy and Wiltshire used", label("Clohessy and Wiltshire: another order again", DIM, 26).move_to([-6.35, -1.35, 0], aligned_edge=LEFT))
        t.at("so write the definition", callout("Definition of the axes in every interface document", OKAY, 28)(12.7).move_to([0, -2.4, 0]))

    def p_frame_4(self, t):
        self.steps(t, (("", callout("The axes rotate with the orbit", CYAN, 28)), ("The relative velocity in", eq(r"\dot{\boldsymbol\rho}\big|_{\mathrm{rot}} = \dot{\boldsymbol\rho}\big|_{\mathrm{inertial}} - \boldsymbol\omega\times\boldsymbol\rho", size=56, color=AMBER, cap="Relative velocity in the rotating system")), ("This correction is", callout("Transport theorem", OKAY, 28))), gap=0.7)

    def p_frame_5(self, t):
        v = 2 * N * A * np.sin(500 / A)
        assert round(v, 1) == 1.1, v
        on, g = self._orbit()
        led = self.ledger(self.TX, callout("Same orbit, 1 km apart", CYAN, 28, head="520 km"), callout("0", OKAY, 28, head="Rotating system"), callout("1.1 m/s", ERR, 28, head="Inertial difference"), gap=0.6)
        P = [on(x) for x in (72, 104)]
        d = [np.array([np.sin(x * DEGREES), -np.cos(x * DEGREES), 0]) * 1.5 for x in (72, 104)]
        self.show([g, *[Dot(p, .13, color=c) for p, c in zip(P, (CYAN, AMBER))], led[0]])
        t.at("so the relative velocity", led[1])
        t.at("The difference of the inertial", *[arrow2(p, p + q, c, 6) for p, q, c in zip(P, d, (CYAN, AMBER))], label("directions exaggerated", DIM, 22).move_to([-3.6, -2.6, 0]), led[2])

    def p_frame_6(self, t):
        self.steps(t, (("", callout("Every manoeuvre wrong by 1.1 m/s per kilometre", ERR, 28, head="Missing term")), ("The error grows with", callout("Not visible at a distance of a few metres", AMBER, 28, head="Dangerous")), ("Test the conversion with", callout("Two satellites on the same orbit: velocity zero", OKAY, 28, head="Test"))), gap=0.7)

    def p_frame_7(self, t):
        self.steps(t, (("", callout("Deputy relative to the chief: radial, in-track, cross-track", CYAN, 28)), ("The axes rotate", callout("Velocity with the term of the transport theorem", AMBER, 28)), ("Always document the", callout("Document the definition of the axes", OKAY, 28))), self.KEY, 0.7)

    # -- 2 equations ----------------------------------------------------------------------------------------------------------
    def p_cw_1(self, t):
        self.steps(t, (("", callout("Two-body motion of both satellites", CYAN, 28, head="Start")), ("The difference of the", callout("Distance much smaller than the orbital radius", AMBER, 28, head="Linearised gravity")), ("The orbit of the chief", callout("Circular", AMBER, 28, head="Orbit of the chief")), ("The result is known", label("Clohessy-Wiltshire equations, Hill's equations", OKAY, 28))), gap=0.42)

    def _eqs(self):
        e = [MathTex(*s, font_size=62, color=INK) for s in ((r"\ddot x", r"- 2n\dot y", r"- 3n^2 x", r"= 0"), (r"\ddot y", r"+ 2n\dot x", r"= 0"), (r"\ddot z", r"+ n^2 z", r"= 0"))]
        g = VGroup(*e).arrange(DOWN, buff=.55, aligned_edge=LEFT).move_to([-6.2, .1, 0], aligned_edge=LEFT)
        return e, g

    def p_cw_2(self, t):
        e, g = self._eqs()
        led = self.ledger(self.TX, eq(r"n = \sqrt{\mu/a^3}", size=48, color=INK, cap="Mean motion of the chief"), callout("Coupling x and y", AMBER, 28, head="2n: Coriolis"), callout("Position", CYAN, 28, head="Other terms"), gap=0.6)
        self.show([g])
        t.at("The only parameter is", led[0])
        t.at("The terms with two", e[0][1].copy().set_color(AMBER), e[1][1].copy().set_color(AMBER), led[1])
        t.at("The other terms are", e[0][2].copy().set_color(CYAN), e[2][1].copy().set_color(CYAN), led[2])

    def p_cw_3(self, t):
        assert round(3 * N * N * 1e6, 1) == 3.6
        self.steps(t, (("", eq(r"\ddot x = 3n^2 x + 2n\dot y", size=54, color=CYAN, cap="Radial")), ("A satellite above the chief", callout("Less gravity, larger centrifugal acceleration", AMBER, 28, head="Above the chief")), ("For one kilometre", callout("3.6 mm/s² for 1 km", OKAY, 28, head="Example")), ("In-track, there is", label("In-track: no term with the position", DIM, 28))), gap=0.42)

    def p_cw_4(self, t):
        P = Plot(self.FIG, (0, 2), (-1.3, 1.3), "Revolutions", "Cross-track position", [0, .5, 1, 1.5, 2], [-1, 0, 1], fy=lambda v: "0" if v == 0 else " ")
        x = np.linspace(0, 2, 160)
        led = self.ledger(self.TX, callout("Independent", CYAN, 28, head="Cross-track"), callout("One revolution", AMBER, 28, head="Period"), callout("Can be planned separately", OKAY, 28, head="Practice"), gap=0.6)
        self.show([P, led[0]])
        t.at("It describes a harmonic", P.line(x, np.sin(2 * np.pi * x + .6), CYAN, 5), led[1])
        t.at("This part can be", led[2])

    def p_cw_5(self, t):
        self.steps(t, (("", callout("Linear, constant coefficients", CYAN, 28, head="Equations")), ("So the state at", eq(r"\mathbf x(t) = \Phi(t)\,\mathbf x_0", size=58, color=AMBER, cap="State at any time")), ("It is known in", callout("Closed form with sines and cosines, first row: lesson", OKAY, 28, head="Transition matrix"))), gap=0.55)

    def p_cw_6(self, t):
        self.steps(t, (("", label("Assumptions", INK, 28, weight="BOLD")), ("The satellites are within", bullet("Distance of a few kilometres", size=28)), ("the orbit of the chief", bullet("Circular orbit of the chief", size=28)), ("no other forces", bullet("No other forces between the manoeuvres", size=28)), ("In section five", callout("Errors of the model: section 5", AMBER, 28))), gap=0.45)

    def p_cw_7(self, t):
        self.steps(t, (("", callout("Linear equations with constant coefficients", CYAN, 29)), ("The radial and the", callout("Radial and in-track coupled, cross-track independent", AMBER, 29)), ("The transition matrix gives", callout("Transition matrix: state at any time in one step", OKAY, 29))), self.KEY, 0.7)

    # -- 3 trajectories -------------------------------------------------------------------------------------------------------
    def _plane(self, xr, yr, xt, yt, box=(-6.5, 6.6, -2.9, 2.4)):
        P = Plot(box, xr, yr, "In-track, km  (direction of flight →)", "Radial, km", xt, yt)
        return P, VGroup(Dot(P.at(0, 0), .13, color=INK), label("chief", INK, 24).next_to(P.at(0, 0), UP, .15))

    def p_sol_1(self, t):
        P, c = self._plane((-3, 3), (-1, 1), [-3, -2, -1, 0, 1, 2, 3], [-1, 0, 1])
        self.show([P, c])
        t.at("A satellite on a", arrow2(P.at(-2, -.5), P.at(1.8, -.5), OKAY, 6), label("lower orbit: moves ahead", OKAY, 26).next_to(P.at(-.1, -.5), DOWN, .15))
        t.at("A satellite above the", arrow2(P.at(2, .5), P.at(-1.8, .5), AMBER, 6), label("higher orbit: falls behind", AMBER, 26).next_to(P.at(.1, .5), UP, .15))

    def p_sol_2(self, t):
        y, x = path(200, 0, 0, 0, T)
        assert round(y[-1] / 1e3, 1) == -7.5 and abs(x[-1] - 200) < 1
        P, c = self._plane((-8, 1), (-1, 2), [-8, -6, -4, -2, 0], [-1, 0, 1, 2])
        self.show([P, c.shift(DOWN * .75) if False else VGroup(c[0], label("chief", INK, 24).next_to(P.at(0, 0), DOWN, .15))])
        t.at("two hundred metres above", P.dots([0], [.2], AMBER, .1), P.tag("release, 200 m above", -.2, 1.45, AMBER, UP, .05, 23).shift(LEFT * .3))
        t.at("The radial term accelerates", P.line(y / 1e3, x / 1e3, AMBER, 5))
        t.at("After one revolution", P.dots([y[-1] / 1e3], [x[-1] / 1e3], ERR, .12), P.tag("after one revolution, 7.5 km behind", -5.6, -.45, ERR, DOWN, .05, 23))

    def p_sol_3(self, t):
        y, x = path(0, START, 0, .5, T)
        assert round(y.max() - START) == 217 and round((y[-1] - START) / 1e3, 1) == -8.6 or abs(y[-1] - START + 8553) < 2, (y.max(), y[-1])
        P, c = self._plane((-13, 1), (-1, 3), [-12, -8, -4, 0], [-1, 0, 1, 2, 3])
        self.show([P, VGroup(c[0], label("chief", INK, 24).next_to(P.at(0, 0), DOWN, .15))])
        t.at("The deputy is four", P.dots([-4], [0], CYAN, .12), P.tag("start, + 0.5 m/s forward", -4, 0, CYAN, DOWN, .2, 23))
        t.at("At first it approaches", P.line(y[:70] / 1e3, x[:70] / 1e3, CYAN, 5))
        t.at("After one revolution", P.line(y[69:] / 1e3, x[69:] / 1e3, CYAN, 5), P.dots([y[-1] / 1e3], [x[-1] / 1e3], ERR, .12), P.tag("8.5 km further away", y[-1] / 1e3, 0, ERR, DOWN, .2, 23).shift(RIGHT * 1.1))

    def p_sol_4(self, t):
        b = [node(s, 3.8, 1.2, c, sub=u, at=(x, 1.2, 0), size=24) for s, u, c, x in (("Forward manoeuvre", "more energy", CYAN, -4.6), ("Higher orbit", "longer period", AMBER, 0), ("Falls behind", None, ERR, 4.6))]
        self.show([b[0]])
        t.at("The manoeuvre raises", link(b[0], b[1]), b[1], link(b[1], b[2]), b[2])
        t.at("The crew of Gemini", callout("Tried to reach the upper stage of its launcher", CYAN, 28, head="Gemini 4, 1965")(12.9).move_to([0, -.8, 0]))
        t.at("To catch up", callout("To catch up, first go lower", OKAY, 28)(12.9).move_to([0, -2.2, 0]))

    def p_sol_5(self, t):
        P, c = self._plane((-2.4, 2.4), (-1.2, 1.2), [-2, -1, 0, 1, 2], [-1, 0, 1], box=self.FIG)
        a = np.linspace(0, 2 * np.pi, 120)
        led = self.ledger(self.TX, callout("Same period", CYAN, 28, head="Particular velocity"), callout("2 : 1, in-track : radial", AMBER, 28, head="Ellipse"), callout("Condition for the velocity", OKAY, 28, head="In the lesson"), gap=0.6)
        self.show([P, c])
        t.at("For one particular", led[0])
        t.at("the trajectory is an ellipse", P.line(2 * np.sin(a), np.cos(a), AMBER, 5), led[1])
        t.at("You find the condition", led[2])

    def p_sol_6(self, t):
        P, c = self._plane((-3, 3), (-1.2, 1.2), [-3, -2, -1, 0, 1, 2, 3], [-1, 0, 1])
        self.show([P, c])
        t.at("A deputy at rest", P.dots([-2, 2], [0, 0], OKAY, .14), label("natural hold points", OKAY, 26).next_to(P.at(-2, 0), UP, .3), label("same period", OKAY, 26).next_to(P.at(2, 0), UP, .3))
        t.at("A hold point above", P.dots([0, 0], [.95, -.95], ERR, .14), label("continuous thrust", ERR, 26).next_to(P.at(0, .95), RIGHT, .3), label("continuous thrust", ERR, 26).next_to(P.at(0, -.95), RIGHT, .3))

    def p_sol_7(self, t):
        self.steps(t, (("", callout("Lower orbit: ahead, higher orbit: behind", CYAN, 29)), ("Most initial states", callout("Usually a drift, one condition gives a closed ellipse", AMBER, 29)), ("Points on the orbit", callout("Hold points without thrust: on the orbit of the chief", OKAY, 29))), self.KEY, 0.7)

    # -- 4 transfer -----------------------------------------------------------------------------------------------------------
    def p_aim_1(self, t):
        assert round(T / 60) == 95
        P, c = self._plane((-4.5, .5), (-1.2, .8), [-4, -3, -2, -1, 0], [-1, -.5, 0, .5])
        self.show([label("Chief: 520 km, 95 min", INK, 26).move_to([-2.0, 2.2, 0], aligned_edge=LEFT)])
        t.at("The deputy waits", P, c, P.dots([-4], [0], CYAN, .13), P.tag("start, 4 km behind", -4, 0, CYAN, UP, .25, 24).shift(RIGHT * .9))
        t.at("three hundred metres behind", P.dots([-.3], [0], OKAY, .13), P.tag("hold point, 300 m behind", -.95, 0, OKAY, DOWN, .3, 24))

    def p_aim_2(self, t):
        self.steps(t, (("", eq(r"\Phi = \begin{bmatrix}\Phi_{rr} & \Phi_{rv}\\ \Phi_{vr} & \Phi_{vv}\end{bmatrix}", size=52, color=CYAN, cap="Four blocks, 3 × 3 each")), ("The final position is", eq(r"\mathbf r_f = \Phi_{rr}\,\mathbf r_0 + \Phi_{rv}\,\mathbf v_0^{+}", size=54, color=AMBER, cap="Final position")), ("So the required velocity", callout("Linear system for the velocity after the manoeuvre", OKAY, 28))), gap=0.55)

    def p_aim_3(self, t):
        self.steps(t, (("", eq(r"\Delta\mathbf v_1 = \mathbf v_0^{+} - \mathbf v_0", size=54, color=CYAN, cap="First manoeuvre")), ("the arrival velocity must", eq(r"\Delta\mathbf v_2 = -\mathbf v_f", size=54, color=AMBER, cap="Second manoeuvre, stop at the hold point")), ("Compared with the Lambert", callout("Linear equations: no iteration", OKAY, 28))), gap=0.6)

    def _transfer(self, P, k=2520, c=CYAN, end=None):
        y, x = path(0, START, *BURN[k], end or k)
        return y, x, P.line(y / 1e3, x / 1e3, c, 5)

    def p_aim_4(self, t):
        P, c = self._plane((-4.5, .5), (-1.2, .8), [-4, -3, -2, -1, 0], [-1, -.5, 0, .5])
        y, x, m = self._transfer(P)
        assert abs(y[-1] - HOLD) < 1 and abs(x[-1]) < 1 and round(np.hypot(*BURN[2520]), 2) == 1.27 and round(x.min(), -1) == -950, (y[-1], x[-1], x.min())
        self.show([P, c, P.dots([-4, -.3], [0, 0], OKAY, .11), P.tag("42 min", -4, .45, INK, RIGHT, .1, 26)])
        t.at("The first manoeuvre has", arrow2(P.at(-4, 0), P.at(-3.95, -.55), AMBER, 7), P.tag("1.27 m/s", -3.9, -.3, AMBER, RIGHT, .25, 25))
        t.at("The trajectory passes below", m, P.tag("950 m below", -2.15, -.93, CYAN, UP, .15, 25))
        t.at("ends at the hold", P.tag("hold point", -.55, 0, OKAY, UP, .3, 24).shift(LEFT * .3))

    def p_aim_5(self, t):
        for k, q in ((T / 2, 2.04), (.8 * T, .69), (2520, 2.53)):
            assert abs(2 * np.hypot(*BURN[k]) - q) < .01
        tab = self._table(["Transfer time", "Both manoeuvres"], [["19 min", "7.0 m/s"], ["42 min", "2.5 m/s"], ["76 min", "0.7 m/s"]], align="lr", size=30, dy=1.0, width=12.0, colors={0: ERR, 1: CYAN, 2: OKAY}, at=(-6.0, 2.2))
        self.show([tab.head])
        t.at("Nineteen minutes require", tab.r[0])
        t.at("forty-two minutes two", tab.r[1])
        t.at("seventy-six minutes only", tab.r[2])
        t.at("A longer transfer needs", callout("Less propellant, but not automatically better", AMBER, 28)(12.0).move_to([0, -2.4, 0]))

    def p_aim_6(self, t):
        self.steps(t, (("", callout("The block becomes singular: no solution", ERR, 28, head="Some transfer times")), ("One such time is", callout("One complete revolution", AMBER, 28, head="Example")), ("the required manoeuvres become", callout("Very large manoeuvres", ERR, 28, head="Near these times")), ("The lesson asks you", label("Which other times? See the lesson", OKAY, 28))), gap=0.42)

    def p_aim_7(self, t):
        self.steps(t, (("", callout("Two manoeuvres: from point to point in a given time", CYAN, 29)), ("The first one follows", callout("First: linear system, second: cancels the arrival velocity", AMBER, 28)), ("Avoid the times", callout("Avoid the singular transfer times", ERR, 29))), self.KEY, 0.7)

    # -- 5 safety -------------------------------------------------------------------------------------------------------------
    def p_safe_1(self, t):
        self.steps(t, (("", callout("Second manoeuvre fails, for example in safe mode", ERR, 28, head="Question")), ("The deputy then continues", callout("The deputy continues without control", AMBER, 28, head="Consequence")), ("A transfer is called", callout("The free trajectory keeps its distance for a specified time", OKAY, 28, head="Passively safe"))), gap=0.7)

    def p_safe_2(self, t):
        P, c = self._plane((-4.5, .5), (-1.2, 1.2), [-4, -3, -2, -1, 0], [-1, 0, 1])
        y, x, _ = self._transfer(P, T / 2, end=T)
        assert abs(y[-1] - START) < 1 and y.max() < HOLD + 1
        self.show([P, c, P.dots([-4, -.3], [0, 0], INK, .1)])
        t.at("Both manoeuvres are", P.line(y[:121] / 1e3, x[:121] / 1e3, CYAN, 5), P.tag("transfer, 48 min", -2.15, -.9, CYAN, UP, .12, 24))
        t.at("Without the second manoeuvre", P.line(y[120:] / 1e3, x[120:] / 1e3, OKAY, 5, dash=True), P.tag("without it: back to the start", -2.15, .55, OKAY, DOWN, .1, 23))

    def p_safe_3(self, t):
        P, c = self._plane((-4.5, 3.5), (-1.2, .8), [-4, -3, -2, -1, 0, 1, 2, 3], [-1, -.5, 0, .5])
        k = .8 * T
        y, x = path(0, START, *BURN[k], 2.1 * T, 505)
        i = np.where((y[1:] > 0) & (y[:-1] <= 0))[0][0]
        assert round(i / 240, 2) == 1.25 and 600 < -x[i] < 625 and 3300 < y[240] - START < 3400, (i / 240, x[i], y[240])
        self.show([P, c, P.dots([-4], [0], INK, .1)])
        t.at("Its first manoeuvre lowers", P.line(y[:193] / 1e3, x[:193] / 1e3, CYAN, 5), P.tag("transfer, 76 min", -2.4, -.95, CYAN, DOWN, .0, 23))
        t.at("Without the second manoeuvre", P.line(y[192:] / 1e3, x[192:] / 1e3, ERR, 5, dash=True), P.dots([0], [x[i] / 1e3], ERR, .12), P.tag("about 600 m below", .1, x[i] / 1e3, ERR, RIGHT, .3, 23).shift(UP * .3))

    def p_safe_4(self, t):
        P, c = self._plane((-2, 2), (-1.2, .6), [-2, -1, 0, 1, 2], [-1, -.5, 0, .5], box=self.FIG)
        led = self.ledger(self.TX, callout("From below", CYAN, 28, head="Approach along the radius"), callout("Brakes the deputy", OKAY, 28, head="Natural acceleration"), callout("Leads away from the chief", AMBER, 28, head="Failure of the thrusters"), gap=0.6)
        self.show([P, c])
        t.at("An approach from below", arrow2(P.at(0, -1.05), P.at(0, -.25), CYAN, 7), led[0])
        t.at("It brakes the deputy", arrow2(P.at(-.5, -.45), P.at(-.5, -.95), OKAY, 6), led[1])
        t.at("a failure of the", led[2])

    def p_safe_5(self, t):
        tab = self._table(["Start of the transfer", "Error of the linear model"], [["4 km behind", "14 m"], ["20 km behind", "340 m"]], align="lr", size=30, dy=1.1, width=12.2, colors={0: OKAY, 1: ERR}, at=(-6.1, 2.0))
        self.show([tab.head])
        t.at("The linear model is", tab.r[0])
        t.at("If the transfer starts", tab.r[1])
        t.at("It grows with", callout("Error grows with the square of the distance", CYAN, 28)(12.2).move_to([0, -1.9, 0]))

    def p_safe_6(self, t):
        tab = self._table(["Transfer from 4 km", "Error at the end"], [["Eccentricity 0.001", "up to 40 m"], ["Eccentricity 0.01", "up to 270 m"], ["Flattening of the Earth", "8 m"]], align="lr", size=30, dy=1.05, width=12.2, colors={0: AMBER, 1: ERR, 2: OKAY}, at=(-6.1, 2.1))
        self.show([tab.head])
        t.at("With an eccentricity of", tab.r[0])
        t.at("With one hundredth", tab.r[1])
        t.at("In comparison", tab.r[2])

    def p_safe_7(self, t):
        self.steps(t, (("", callout("Tschauner-Hempel equations, transition matrix known", CYAN, 28, head="Eccentric orbit")), ("For large distances", callout("Nonlinear propagation with all forces", AMBER, 28, head="Reference")), ("The linear model remains", callout("Design and onboard software", OKAY, 28, head="Use of the linear model"))), gap=0.7)

    def p_safe_8(self, t):
        self.steps(t, (("", callout("Check every transfer: the next manoeuvre fails", ERR, 29)), ("Compare the linear model", callout("Compare with a nonlinear model", CYAN, 29)), ("The propellant is", callout("Propellant is only one of several criteria", OKAY, 29))), self.KEY, 0.7)

    # -- 6 execution errors ---------------------------------------------------------------------------------------------------
    def p_exe_1(self, t):
        a = np.array([-5.8, -1.2, 0])
        d, e = np.array([.86, .5, 0]), np.array([-.5, .86, 0])
        led = self.ledger(self.TX, callout("Thrust, burn time", CYAN, 28, head="Magnitude"), callout("Alignment, attitude control", AMBER, 28, head="Direction"), callout("Normal distributions", OKAY, 28, head="Description"), gap=0.6)
        self.show([arrow2(a, a + 4 * d, INK, 7), label("commanded", INK, 24).move_to(a + 2 * d + .4 * e + LEFT * .5)])
        t.at("The magnitude is wrong", arrow2(a, a + 4.8 * d, CYAN, 4).set_z_index(-1), led[0])
        q = .16
        t.at("The direction is wrong", arrow2(a, a + 4 * (np.cos(q) * d - np.sin(q) * e), AMBER, 6), label("actual, exaggerated", AMBER, 24).move_to(a + 3.0 * d - 1.35 * e), led[1])
        t.at("We describe both", led[2])

    def p_exe_2(self, t):
        m = 1.267
        assert round(m * 10) == 13 and round(m * 1e3 * np.pi / 360) == 11
        tab = self._table(["Error (1σ)", "Setting", "Effect"], [["Magnitude", "1 %", "13 mm/s"], ["Direction, each axis", "0.5°", "11 mm/s"]], align="lrr", size=30, dy=1.1, width=12.2, colors={0: CYAN, 1: AMBER}, at=(-6.1, 1.9))
        self.show([tab.head])
        t.at("the standard deviation of", tab.r[0])
        t.at("it is half a degree", tab.r[1])
        t.at("One percent of one", callout("Manoeuvre of 1.27 m/s", OKAY, 28)(12.2).move_to([0, -1.9, 0]))

    def p_exe_3(self, t):
        self.steps(t, (("", callout("Small errors act for 42 min", CYAN, 28)), ("the velocity error becomes", eq(r"\delta\mathbf r_f = \Phi_{rv}\,\delta\mathbf v", size=54, color=AMBER, cap="Velocity error → position error")), ("In the same way", callout("Transformed in the same way, see lecture 8.4", OKAY, 28, head="Covariance")), ("This method is called", label("Linear covariance analysis", INK, 28, weight="BOLD"))), gap=0.42)

    def _ellipse(self, P, k, color, c=(HOLD, 0.0), dash=False):
        sr, si = SIGMA
        L = np.linalg.cholesky(np.array([[si * si, CORR * sr * si], [CORR * sr * si, sr * sr]]))
        a = np.linspace(0, 2 * np.pi, 121)
        q = np.array(c)[:, None] + k * L @ np.array([np.cos(a), np.sin(a)])
        return P.line(q[0], q[1], color, 4, dash=dash)

    def _near(self):
        P = Plot(self.FIG, (-650, 50), (-262, 262), "In-track, m", "Radial, m", [-600, -400, -200, 0], [-200, 0, 200])
        return P, VGroup(Dot(P.at(0, 0), .13, color=INK), label("chief", INK, 22).next_to(P.at(0, 0), UP, .15).shift(LEFT * .15))

    def p_exe_4(self, t):
        P, c = self._near()
        led = self.ledger(self.TX, callout("39 m", CYAN, 28, head="Radial (1σ)"), callout("81 m", AMBER, 28, head="In-track (1σ)"), callout("Correlated: inclined ellipse", OKAY, 28), gap=0.6)
        self.show([P, c, P.dots([HOLD], [0], OKAY, .1), self._ellipse(P, 1, AMBER), self._ellipse(P, 3, DIM), label("1σ and 3σ", DIM, 22).move_to([*P.at(-520, -150)[:2], 0])])
        t.at("Its standard deviations are", led[0], led[1])
        t.at("The two directions are", led[2])

    def _sphere(self, P):
        a = np.linspace(np.pi / 2, 3 * np.pi / 2, 90)
        return P.line(200 * np.cos(a), 200 * np.sin(a), ERR, 4)

    def p_exe_5(self, t):
        P, c = self._near()
        assert round(3 * SIGMA[1]) == 244
        led = self.ledger(self.TX, callout("300 m", OKAY, 28, head="Distance of the hold point"), callout("244 m", AMBER, 28, head="3σ in-track"), callout("Sphere of 200 m", ERR, 28, head="Forbidden without permission"), gap=0.6)
        self.show([P, c, P.dots([HOLD], [0], OKAY, .1), self._ellipse(P, 1, AMBER), self._ellipse(P, 3, DIM)])
        t.at("The hold point is", led[0])
        t.at("A deviation of three", led[1])
        t.at("the deputy never enters", self._sphere(P), led[2])

    def p_exe_6(self, t):
        self.steps(t, (("", callout("Errors of magnitude and direction", CYAN, 29)), ("The transition matrix converts", callout("Transition matrix: covariance of the final position", AMBER, 29)), ("This takes a fraction", callout("Very fast, suitable for comparing many designs", OKAY, 29))), self.KEY, 0.7)

    # -- 7 Monte Carlo --------------------------------------------------------------------------------------------------------
    def p_mc_1(self, t):
        b = [node(s, 3.7, 1.25, c, sub=u, at=(x, 1.1, 0), size=24) for s, u, c, x in (("Draw the errors", "from their distributions", CYAN, -4.6), ("Simulate", "complete trajectory", AMBER, 0), ("Store the result", None, OKAY, 4.6))]
        self.show([label("Process too complicated for a direct solution", INK, 28).move_to([-6.45, 2.4, 0], aligned_edge=LEFT)])
        t.at("Each run draws", b[0])
        t.at("simulates the complete", link(b[0], b[1]), b[1])
        t.at("stores the result", link(b[1], b[2]), b[2])
        t.at("Afterwards, the results", callout("Many runs, then statistics", INK, 28)(12.9).move_to([0, -1.2, 0]))

    def _cloud(self, P, color=CYAN):
        q = cloud()
        assert len(q) == 1000
        d = [Dot(p, radius=.022, color=color) for p in P.at(q[:, 0], q[:, 1])]
        return q, VGroup(*d)

    def p_mc_2(self, t):
        P, c = self._near()
        _, m = self._cloud(P)
        led = self.ledger(self.TX, callout("1000", CYAN, 28, head="Runs"), callout("Magnitude, direction", AMBER, 28, head="Random errors"), callout("Nonlinear, both orbits", OKAY, 28, head="Propagation"), gap=0.6)
        self.show([P, c, led[0]])
        t.at("Each run applies", led[1])
        t.at("Then it propagates", led[2])
        t.at("The points on the", m)
        t.at("the ellipse comes from", self._ellipse(P, 3, AMBER), label("3σ, linear", AMBER, 22).move_to([*P.at(-540, -140)[:2], 0]))

    def p_mc_3(self, t):
        q = cloud()
        s, m = q.std(0, ddof=1), q.mean(0)
        assert round(s[1]) == 38 and round(s[0]) == 79 and round(m[0]) == -316, (s, m)
        tab = self._table(["Final position", "Linear", "Monte Carlo"], [["Radial (1σ)", "39 m", "38 m"], ["In-track (1σ)", "81 m", "79 m"], ["Centre, in-track", "−300 m", "−316 m"]], align="lrr", size=30, dy=1.0, width=12.4, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("The standard deviations of", tab.r[0], tab.r[1])
        t.at("The centre of the cloud", tab.r[2])
        t.at("this is mostly", callout("Displacement: mostly the error of the linear model", ERR, 28)(12.4).move_to([0, -2.4, 0]))

    def p_mc_4(self, t):
        self.steps(t, (("", callout("Strong test for both", OKAY, 28, head="Two independent methods agree")), ("An error in the", callout("Transition matrix, random numbers", ERR, 28, head="Finds errors in")), ("Do this comparison first", callout("First a simple case, then further effects", CYAN, 28, head="Procedure"))), gap=0.7)

    def p_mc_5(self, t):
        P, c = self._near()
        q, m = self._cloud(P)
        i = np.where(np.linalg.norm(q, axis=1) < 200)[0]
        assert len(i) == 70, len(i)
        led = self.ledger(self.TX, callout("70 of 1000 runs", ERR, 28, head="Closer than 200 m"), callout("7 % isn't acceptable", AMBER, 28, head="Assessment"), callout("The first design has failed", ERR, 28), gap=0.6)
        self.show([P, c, m, self._sphere(P), VGroup(*[m[k].copy().set_color(ERR).scale(1.5) for k in i]), led[0]])
        t.at("A violation in seven", led[1])
        t.at("The first design has", led[2])

    def p_mc_6(self, t):
        P, c = self._plane((-4.5, .5), (-1.2, .8), [-4, -3, -2, -1, 0], [-1, -.5, 0, .5], box=self.FIG)
        y, x, m = self._transfer(P)
        led = self.ledger(self.TX, callout("After 21 min", AMBER, 28, head="Correction"), callout("5 cm/s", CYAN, 28, head="Mean size"), callout("2 corrections", OKAY, 28, head="Space Shuttle"), gap=0.6)
        self.show([P, c, m])
        t.at("After half of the", P.dots([y[120] / 1e3], [x[120] / 1e3], AMBER, .14), led[0])
        t.at("Its mean size is", led[1])
        t.at("The terminal phase of", led[2])

    def p_mc_7(self, t):
        tab = self._table(["Scatter at the hold point (1σ)", "Radial", "In-track"], [["No correction", "39 m", "81 m"], ["Correction, perfect measurement", "1 m", "1 m"], ["Correction, 5 m and 5 mm/s", "19 m", "15 m"]], align="lrr", size=29, dy=1.0, width=12.6, colors={0: ERR, 1: OKAY, 2: AMBER}, at=(-6.3, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("the correction reduces", tab.r[1])
        t.at("With a navigation error", tab.r[2])
        t.at("The accuracy is now", callout("Now the navigation determines the accuracy", CYAN, 28)(12.6).move_to([0, -2.4, 0]))

    def p_mc_8(self, t):
        self.steps(t, (("", callout("All effects that influence the result", OKAY, 28, head="The simulation must contain")), ("with realistic uncertainties", callout("Realistic uncertainties", CYAN, 28, head="Inputs")), ("the simulation gives a", callout("Precise but wrong, more runs don't help", ERR, 28, head="Missing effect"))), gap=0.7)

    def p_mc_9(self, t):
        self.steps(t, (("", callout("Random inputs, many repetitions, statistics", CYAN, 29)), ("Check it with", callout("Check with the linear covariance analysis", OKAY, 29)), ("Its quality depends first", callout("First the model and the inputs, then the number of runs", AMBER, 28))), self.KEY, 0.7)

    # -- 8 runs ---------------------------------------------------------------------------------------------------------------
    def p_runs_1(self, t):
        self.steps(t, (("", callout("Another campaign gives slightly different values", CYAN, 28, head="The result is random")), ("The error of a mean", eq(r"\sigma_{\mathrm{mean}} = \frac{\sigma}{\sqrt N}", size=54, color=AMBER, cap="Error of a mean value, N runs")), ("For half the error", callout("Half the error: four times the runs", OKAY, 28))), gap=0.55)

    def p_runs_2(self, t):
        P = Plot(self.FIG, (0, 4), (0, .7), "Deviation", "Frequency", [], [])
        x = np.linspace(0, 4, 160)
        f = x * np.exp(-x * x / 2)
        k = 3.03
        led = self.ledger(self.TX, callout("Not exceeded in 99 %", CYAN, 28, head="Requirement"), callout("Only a few runs at the edge", ERR, 28, head="Basis"), callout("State the uncertainty", OKAY, 28, head="Report"), gap=0.6)
        self.show([P, P.line(x, f, CYAN, 5)])
        t.at("the deviation that isn't", P.line([k, k], [0, .35], AMBER, 4), P.tag("99 %", k, .38, AMBER, UP, .05, 25), led[0])
        t.at("Such a value is", led[1])
        t.at("It should be reported", led[2])

    def p_runs_3(self, t):
        tab = self._table(["Runs per campaign", "99 % value, 9 of 10 campaigns"], [["100", "180 to 260 m"], ["1000", "213 to 245 m"], ["10 000", "224 to 234 m"]], align="rr", size=30, dy=1.0, width=12.2, colors={0: ERR, 1: AMBER, 2: OKAY}, at=(-6.1, 2.2))
        self.show([tab.head])
        t.at("The true value is", callout("True value: about 230 m", CYAN, 28)(12.2).move_to([0, -2.4, 0]))
        t.at("With one hundred runs", tab.r[0], tab.r[1])
        t.at("With ten thousand runs", tab.r[2])

    def p_runs_4(self, t):
        q = cloud()
        assert np.linalg.norm(q, axis=1).min() > 100
        tab = self._table(["Closer than 100 m", "Result"], [["1000 runs", "never"], ["2 million simplified runs", "2 in 10 000"]], align="lr", size=30, dy=1.1, width=12.2, colors={0: AMBER, 1: CYAN}, at=(-6.1, 2.0))
        self.show([tab.head, tab.r[0]])
        t.at("With two million", tab.r[1])
        t.at("In one thousand runs", callout("No failure in the campaign ≠ impossible", ERR, 28)(12.2).move_to([0, -1.9, 0]))

    def p_runs_5(self, t):
        self.steps(t, (("", callout("Only an upper limit of the probability", AMBER, 28, head="Zero failures")), ("For an assumed failure", callout("Assume a probability: how likely is it that all succeed?", CYAN, 28, head="Idea")), ("If this is very", callout("Very unlikely: the assumption was too high", ERR, 28)), ("You derive the number", label("Number of runs: see the lesson", OKAY, 28))), gap=0.42)

    def p_runs_6(self, t):
        self.steps(t, (("", callout("About 2000 runs", CYAN, 28, head="Launch vehicles at NASA")), ("It belongs to a", callout("Required success rate, risk of a wrong conclusion", AMBER, 28, head="Follows from")), ("Decide on both before", callout("Decide before the campaign", OKAY, 28, head="Rule"))), gap=0.7)

    def p_runs_7(self, t):
        self.steps(t, (("", label("Store for every campaign", INK, 28, weight="BOLD")), ("the start value of", bullet("Start value of the random number generator", size=28)), ("the version of the", bullet("Version of the software", size=28)), ("all input data", bullet("All input data", size=28)), ("Then a single suspicious", callout("Every single run can be repeated and examined", OKAY, 28))), gap=0.45)

    def p_runs_8(self, t):
        self.steps(t, (("", callout("Every result needs a statement about its uncertainty", CYAN, 29)), ("The error decreases with", callout("Error ∼ 1/√N, rare events need many runs", AMBER, 29)), ("Zero failures give", callout("Zero failures: only an upper limit", ERR, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Clohessy-Wiltshire equations, rotating axes", CYAN, 28, head="Relative motion")), ("Lower orbits move ahead", callout("Lower: ahead, higher: behind", AMBER, 28, head="Drift")), ("hold points without thrust", callout("On the orbit of the chief", OKAY, 28, head="Hold points"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Two manoeuvres from a linear system", CYAN, 28, head="Transfer")), ("Choose the transfer time", callout("Propellant and safety after a failure", AMBER, 28, head="Transfer time")), ("check the linear model", callout("Compare with a nonlinear model", OKAY, 28, head="Check"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Linear covariance and Monte Carlo agree", CYAN, 28, head="Scatter")), ("The input uncertainties must", callout("Complete", AMBER, 28, head="Input uncertainties")), ("the number of runs", callout("Limits the possible statements", OKAY, 28, head="Number of runs"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Frame, transition matrix, transfer, error analysis", CYAN, 28, head="Lesson")), ("In the project of", callout("Rendezvous plan, orbit from tracking data", AMBER, 28, head="Project")), ("The next module is", callout("Guidance for ascent and landing", OKAY, 28, head="Module 9"))), gap=0.7)
