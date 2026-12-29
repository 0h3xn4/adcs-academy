"""m09.L3 Fuel-optimal landing with convex optimisation: the pictures (script: L3_convex_descent.script.md).

The flights come from L3_flights.csv (1 optimum, 2 without glide slope, 3 without the lower thrust limit, 4 minimum energy, 5 twelve
intervals, 6 thrust 2 % low without feedback, 7 the same with repeated optimisation) and L3_times.csv. The file holds no solver.

Not shown: the Taylor polynomials, the reference mass, the two matrices of a step, a value of sigma, a height on the glide slope."""

from functools import lru_cache
from pathlib import Path

from manim import Annulus, DoubleArrow, Ellipse, Polygon

from adcs_academy.lecture_pro import *  # noqa: F403

R0, GATE, GS, LOW, HIGH = np.array([3200., 2000]), 25.0, np.tan(np.radians(30)), 8e3, 20e3


@lru_cache
def case(k):
    """t, distance, altitude, thrust, slack, mass, inclination of the thrust."""
    d = np.loadtxt(Path(__file__).with_name("L3_flights.csv"), delimiter=",", skiprows=1)
    return d[d[:, 0] == k][:, 1:].T


@lru_cache
def times():
    return np.loadtxt(Path(__file__).with_name("L3_times.csv"), delimiter=",", skiprows=1).T


def used(k):
    return 4000 - case(k)[5][-1]


def margin(k):
    """Smallest height above the glide slope, without the last eight seconds."""
    d = case(k)
    i = d[0] < d[0][-1] - 8
    return (d[2] - GS * np.abs(d[1]))[i].min()


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 9   Guidance   |   Lecture 3", CYAN, 24), para("Fuel-optimal landing with convex optimisation", 13, 38, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.8, 1.0, c, at=(x, -.8, 0), size=24) for s, c, x in (("Least propellant", CYAN, -4.6), ("All constraints", AMBER, 0), ("Numerical solution", OKAY, 4.6))]
        self.show([head])
        t.at("The guidance law of the", b[0])
        t.at("Here we state", b[1])
        t.at("solve it numerically", b[2])

    def p_open_2(self, t):
        self.steps(t, (("", callout("Can a flight computer solve this in time?", CYAN, 28, head="Practical question")), ("For general nonlinear", callout("Nonlinear problem: no.  Convex problem: yes", AMBER, 28, head="Guarantee")), ("Methods of this kind", callout("Test rockets, landing of the Falcon 9", OKAY, 28, head="In use"))), gap=0.7)

    def p_open_3(self, t):
        n = [node(s, 3.7, 1.2, c, at=(x, .9, 0), size=24) for s, c, x in (("Original problem", ERR, -4.6), ("Reformulations", AMBER, 0), ("Convex problem", OKAY, 4.6))]
        self.show([n[0]])
        t.at("The main topic", n[1], n[2], link(n[0], n[1]), link(n[1], n[2]))
        t.at("The solution of the", callout("The solution also solves the original problem", OKAY, 28, head="Lossless")(12.8).move_to([0, -1.5, 0]))

    def p_open_4(self, t):
        self.steps(t, (("", callout("Minimum-energy law, thrust and propellant, discretisation", CYAN, 27, head="Assumed (modules 7 to 9)")), ("Two derivations are", label("Your own work", AMBER, 28, weight="BOLD")), ("They concern the", bullet("Approximation of the thrust limits", size=28))), gap=0.65)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one states", "section two explains", "Section three relaxes", "Section four changes", "section five approximates", "Section six discretises", "Section seven searches", "section eight examines"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("you can explain why", bullet("Convex formulation, purpose of each step", size=28)), ("You can explain what", bullet("Lossless: meaning and check", size=28)), ("You can interpret", bullet("Optimal thrust profile", size=28)), ("you know what the", bullet("Limits of the method", size=28))), self.WIDE, 0.5)

    # -- 1 problem ------------------------------------------------------------------------------------------------------------
    def _path(self, w=7.9, xr=(-100, 3400), yr=(0, 2100)):
        return Plot((-6.5, -6.5 + w, -2.7, 2.4), xr, yr, "Distance to the landing site, m", "Altitude, m", [0, 1000, 2000, 3000], [0, 500, 1000, 1500, 2000])

    def _slope(self, P, x=3400):
        return P.line([0, x], [0, GS * x], ERR, 4, dash=True)

    def p_prob_1(self, t):
        self.steps(t, (("", eq(r"\ddot{\mathbf r} = \frac{\mathbf T}{m} + \mathbf g", size=58, color=AMBER, cap="Point mass, constant gravity")), ("The control is now", callout("Thrust vector T", CYAN, 28, head="Control")), ("The mass is a state", callout("Decreases, because propellant is consumed", OKAY, 28, head="Mass m, a state"))), gap=0.6)

    def p_prob_2(self, t):
        self.steps(t, (("", eq(r"\dot m = -\alpha\,|\mathbf T|", size=54, color=CYAN, cap="Mass flow")), ("The constant of", eq(r"\alpha = \frac{1}{I_{sp}\,g_0}", size=48, color=INK, cap="From the specific impulse")), ("This integral is the", eq(r"\min \int_0^{t_f} |\mathbf T|\,dt", size=52, color=AMBER, cap="Objective"))), gap=0.5)

    def p_prob_3(self, t):
        self.steps(t, (("", eq(r"\rho_1 \le |\mathbf T| \le \rho_2", size=58, color=AMBER, cap="Limits of the thrust")), ("The upper limit is", callout("Performance of the engine", CYAN, 28, head="Upper limit")), ("The lower limit exists", callout("Unstable combustion at small thrust, engine always on", ERR, 28, head="Lower limit"))), gap=0.55)

    def p_prob_4(self, t):
        P = self._path()
        led = self.ledger(self.TX, callout("Cone above the site", ERR, 28, head="Glide slope"), callout("Altitude in the approach, distance from terrain", CYAN, 28, head="Purpose"), callout("From the horizontal", DIM, 28, head="Angle"), gap=0.6)
        a = Polygon(P.at(0, 0), P.at(3400, 0), P.at(3400, GS * 3400), stroke_width=0, fill_color=ERR, fill_opacity=.16)
        self.show([P, a, self._slope(P), label("not permitted", ERR, 24).move_to(P.at(2350, 450)), led[0]])
        t.at("This ensures sufficient", led[1])
        t.at("In this lecture", led[2])

    def p_prob_5(self, t):
        P = self._path()
        led = self.ledger(self.TX, callout("2000 m high, 3200 m away", CYAN, 27, head="Start"), callout("35 horizontal, 45 down", AMBER, 28, head="Velocity, m/s"), callout("25 m high, 1 m/s down", OKAY, 28, head="Gate, as before"), gap=0.6)
        p = P.at(*R0)
        self.show([P])
        t.at("It starts at", P.dots([R0[0]], [R0[1]], CYAN, .12), led[0])
        t.at("It approaches with", arrow2(p, p + np.array([-.9, -1.15 * 1.35, 0]), AMBER, 6), led[1])
        t.at("The gate is unchanged", P.dots([0], [GATE], OKAY, .12), led[2])

    def p_prob_6(self, t):
        w = 4000 * 1.62 / 1e3
        assert 6.4 < w < 6.55 and w < LOW / 1e3
        x = lambda f: -5.6 + f * .52                                                                                            # noqa: E731
        bar = Rectangle(width=x(20) - x(8), height=.8, color=AMBER, fill_color=AMBER, fill_opacity=.35, stroke_width=3).move_to([(x(8) + x(20)) / 2, 1.2, 0])
        ax = VGroup(Line([x(0), .6, 0], [x(21), .6, 0], color=DIM, stroke_width=3), *[VGroup(Line([x(f), .6, 0], [x(f), .45, 0], color=DIM, stroke_width=3), label(str(f), DIM, 23).move_to([x(f), .15, 0])) for f in (0, 5, 10, 15, 20)], label("Thrust, kN", DIM, 23).move_to([x(20) + .2, -.4, 0]))
        self.show([ax])
        t.at("the thrust can be", bar, label("available", AMBER, 25).move_to([(x(8) + x(20)) / 2, 1.95, 0]))
        t.at("The weight on the", Line([x(w), .6, 0], [x(w), 1.7, 0], color=ERR, stroke_width=6), label("weight 6.5 kN", ERR, 25).move_to([x(w) - .7, 2.0, 0]))
        t.at("It can't hover", callout("No hover: braking ends exactly at the gate", ERR, 28, head="Minimum thrust larger than the weight")(12.8).move_to([0, -1.9, 0]))

    def p_prob_7(self, t):
        el = np.degrees(np.arctan2(R0[1], R0[0]))
        assert abs(el - 32) < .1
        tab = self._table(["Quantity", "Value"], [["Glide slope", "30° above the horizontal"], ["Elevation of the start", "32°"], ["Specific impulse", "320 s"], ["Initial and final state", "fixed"], ["Flight time", "free"]], align="lr", size=29, dy=.82, width=11.4, colors={0: ERR, 4: OKAY}, at=(-5.7, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("The start lies", tab.r[1])
        t.at("The specific impulse is", tab.r[2])
        t.at("The initial and the", tab.r[3])
        t.at("The flight time is", tab.r[4])

    def p_prob_8(self, t):
        self.steps(t, (("", callout("Find: thrust as a function of time, flight time", CYAN, 28)), ("so that the propellant", callout("Minimise: propellant consumption", AMBER, 28)), ("The equations of motion", callout("Subject to: motion, thrust limits, glide slope, both boundary states", OKAY, 27))), self.KEY, 0.7)

    # -- 2 convexity ----------------------------------------------------------------------------------------------------------
    def p_convex_1(self, t):
        led = self.ledger(self.TX, callout("Contains the line between any two points", CYAN, 28, head="Convex set"), callout("Convex", OKAY, 28, head="Disc"), callout("Not convex", ERR, 28, head="Ring"), gap=0.6)
        a, b = np.array([-4.8, .2, 0]), np.array([-.9, .2, 0])
        disc = Circle(radius=1.6, color=OKAY, fill_color=OKAY, fill_opacity=.25, stroke_width=4).move_to(a)
        ring = Annulus(inner_radius=.75, outer_radius=1.6, color=ERR, fill_opacity=.3, stroke_width=3).move_to(b)

        def chord(c, col, d):
            return VGroup(Line(c + d[0], c + d[1], color=INK, stroke_width=4), Dot(c + d[0], .09, color=INK), Dot(c + d[1], .09, color=INK), *([] if col is None else [Line(c + LEFT * .75, c + RIGHT * .75, color=col, stroke_width=7)]))
        self.show([led[0]])
        t.at("A disc is convex", disc, chord(a, None, (np.array([-1.0, -.7, 0]), np.array([.9, .8, 0]))), led[1])
        t.at("A ring isn't", ring, chord(b, ERR, (LEFT * 1.2, RIGHT * 1.2)), led[2])

    def p_convex_2(self, t):
        P = Plot((-6.5, 1.2, -2.7, 2.4), (-2, 2), (0, 4), "Variable", "Function", [], [])
        x = np.linspace(-1.9, 1.9, 80)
        led = self.ledger(self.TX, callout("Graph below every chord", CYAN, 28, head="Convex function"), callout("Parabola, magnitude of a vector", AMBER, 28, head="Examples"), callout("Limiting case", DIM, 28, head="Linear function"), gap=0.6)
        self.show([P, P.line(x, .3 + .9 * x ** 2, AMBER, 6), P.line([-1.3, 1.7], [.3 + .9 * 1.69, .3 + .9 * 2.89], INK, 4), P.dots([-1.3, 1.7], [.3 + .9 * 1.69, .3 + .9 * 2.89], INK, .1), led[0]])
        t.at("A parabola that opens", led[1])
        t.at("A linear function", led[2])

    def p_convex_3(self, t):
        self.steps(t, (("", callout("Convex function", CYAN, 28, head="Objective")), ("subject to convex", callout("Convex sets", AMBER, 28, head="Inequality constraints")), ("Equality constraints must", callout("Linear, apart from an offset", ERR, 28, head="Equality constraints")), ("They must therefore", label("The equations of motion must be linear in the unknowns", OKAY, 27))), gap=0.42)

    def p_convex_4(self, t):
        x = np.linspace(-1.95, 1.95, 160)
        A = Plot((-6.4, -.5, -1.9, 2.2), (-2, 2), (-1.4, 3.2), "", "Nonconvex", [], [])
        B = Plot((.7, 6.6, -1.9, 2.2), (-2, 2), (-.4, 4.2), "", "Convex", [], [])
        f = x ** 4 - 2.2 * x ** 2 + .5 * x + .6
        i = [j for j in range(1, 159) if f[j] < f[j - 1] and f[j] < f[j + 1]]
        assert len(i) == 2
        self.show([A, B, A.line(x, f, ERR, 5), B.line(x, x ** 2, OKAY, 5)])
        t.at("Every local minimum", B.dots([0], [0], OKAY, .12), A.dots(x[i], f[i], ERR, .12))
        t.at("its result doesn't depend", callout("Independent of the initial guess, infeasibility detected", OKAY, 28)(12.8).move_to([0, -2.75, 0]))

    def p_convex_5(self, t):
        self.steps(t, (("", callout("A few tens of iterations", CYAN, 28, head="Interior-point methods")), ("For a required accuracy", callout("Polynomial of the problem size", AMBER, 28, head="Bound for the number of operations")), ("A flight computer can", callout("Computer dimensioned for the worst case", OKAY, 28, head="Consequence"))), gap=0.7)

    def _ring(self, c, k=.1):
        return Annulus(inner_radius=8 * k, outer_radius=20 * k, color=AMBER, fill_opacity=.3, stroke_width=3).move_to(c)

    def p_convex_6(self, t):
        c = np.array([-3.0, -.2, 0])
        led = self.ledger(self.TX, callout("Shell, ring in the plane", AMBER, 28, head="Admissible thrust"), callout("Both admissible", CYAN, 28, head="8 kN left, 8 kN right"), callout("Not admissible", ERR, 28, head="Mean value: 0"), gap=0.6)
        self.show([self._ring(c, .115)])
        t.at("The admissible thrust vectors", led[0])
        t.at("Eight kilonewtons to the left", arrow2(c, c + LEFT * .92, CYAN, 7), arrow2(c, c + RIGHT * .92, CYAN, 7), led[1])
        t.at("Their mean value", Dot(c, .13, color=ERR), led[2])

    def p_convex_7(self, t):
        tab = self._table(["Element", "Convex?"], [["Division by the mass, T/m", "no"], ["Lower thrust limit", "no"], ["Upper thrust limit", "yes"], ["Glide slope", "yes"]], align="ll", size=30, dy=.95, width=11.0, colors={0: ERR, 1: ERR, 2: OKAY, 3: OKAY}, at=(-5.5, 2.0))
        self.show([tab.head, tab.r[0]])
        t.at("The upper thrust limit", tab.r[2], tab.r[3], tab.r[1])

    def p_convex_8(self, t):
        self.steps(t, (("", callout("One global minimum, limited computing time", CYAN, 28)), ("The landing problem has", callout("Two nonconvex elements: lower thrust limit, division by the mass", ERR, 27)), ("The next sections", callout("Removed one after the other", OKAY, 28))), self.KEY, 0.7)

    # -- 3 relaxation ---------------------------------------------------------------------------------------------------------
    def _thrust(self, yr=(0, 22)):
        return Plot((-6.5, 1.4, -2.7, 2.4), (0, 66), yr, "Time, s", "Thrust, kN", [0, 10, 20, 30, 40, 50, 60], [0, 5, 10, 15, 20])

    def p_relax_1(self, t):
        d = case(3)
        off = (d[3][:-1] < 100) @ np.diff(d[0])
        assert abs(off - 28.4) < .6 and abs(used(3) - 214.9) < .2, (off, used(3))
        P = self._thrust()
        led = self.ledger(self.TX, callout("Lower limit omitted", CYAN, 28, head="Simplest approach"), callout("215 kg", OKAY, 28, head="Propellant"), callout("Off for 28 s", ERR, 28, head="Engine"), gap=0.6)
        self.show([P, P.line([0, 66], [8, 8], AMBER, 4, dash=True), P.tag("lower limit", 8, 8, AMBER, UP, .12, 23), led[0]])
        t.at("the solution then needs", P.line(d[0], d[3] / 1e3, CYAN, 5), led[1])
        t.at("But the engine is", led[2])

    def p_relax_2(self, t):
        self.steps(t, (("", callout("Additional variable Γ", CYAN, 28, head="Slack variable")), ("The lower and the", eq(r"\rho_1 \le \Gamma \le \rho_2", size=56, color=AMBER, cap="Limits apply to the slack")), ("The magnitude of the", eq(r"|\mathbf T| \le \Gamma", size=56, color=OKAY, cap="Thrust limited by the slack"))), gap=0.6)

    def p_relax_3(self, t):
        self.steps(t, (("", eq(r"\dot m = -\alpha\,\Gamma, \qquad \min \int_0^{t_f} \Gamma\,dt", size=54, color=AMBER, cap="Slack in the mass equation and in the objective")), ("The vehicle pays", callout("Propellant is paid for Γ, not for |T|", CYAN, 28)), ("If the thrust is", callout("Difference Γ − |T|: propellant without effect", ERR, 28))), gap=0.6)

    def _cone(self, c=(-3.4, -2.55, 0), s=.2, k=.115, sq=.3):
        """Truncated cone in oblique view: radius = slack, height = slack."""
        c = np.array(c)
        e = lambda g, **kw: Ellipse(width=2 * g * k, height=2 * g * k * sq, stroke_width=4, **kw).move_to(c + UP * g * s)      # noqa: E731
        side = Polygon(c + np.array([-20 * k, 20 * s, 0]), c + np.array([-8 * k, 8 * s, 0]), c + np.array([8 * k, 8 * s, 0]), c + np.array([20 * k, 20 * s, 0]), stroke_width=0, fill_color=AMBER, fill_opacity=.22)
        lines = [Line(c + np.array([q * 8 * k, 8 * s, 0]), c + np.array([q * 20 * k, 20 * s, 0]), color=AMBER, stroke_width=5) for q in (-1, 1)]
        rest = [DashedLine(c, c + np.array([q * 8 * k, 8 * s, 0]), color=DIM, stroke_width=3) for q in (-1, 1)]
        ax = arrow2(c, c + UP * (20 * s + .95), DIM, 4)
        return c, VGroup(side, *rest, e(8, color=AMBER, fill_color=AMBER, fill_opacity=.25), e(20, color=AMBER, fill_color=AMBER, fill_opacity=.12), *lines, ax), s, k

    def p_relax_4(self, t):
        c, g, s, k = self._cone()
        led = self.ledger(self.TX, callout("Thrust in the plane: horizontal", CYAN, 27, head="Axes"), callout("|T| ≤ Γ", AMBER, 28, head="Cone"), callout("Solid body, convex", OKAY, 28, head="Truncated cone"), gap=0.6)
        self.show([g, label("Γ", DIM, 28).move_to(c + np.array([.4, 20 * s + .62, 0])), led[0]])
        t.at("The condition describes", led[1])
        t.at("the two limits cut", label("20 kN", AMBER, 24).move_to(c + np.array([3.05, 20 * s, 0])), label("8 kN", AMBER, 24).move_to(c + np.array([1.75, 8 * s, 0])))
        t.at("The result is a", led[2])

    def p_relax_5(self, t):
        c, g, s, k = self._cone()
        led = self.ledger(self.TX, callout("Larger than the original one", CYAN, 27, head="New set"), callout("T = 0, Γ = 8 kN", ERR, 28, head="Interior point"), callout("|T| = Γ, admissible", OKAY, 28, head="Lateral surface"), gap=0.6)
        self.show([g, led[0]])
        t.at("It contains points", Dot(c + UP * 8 * s, .13, color=ERR), led[1])
        t.at("Only the points", *[Line(c + np.array([q * 8 * k, 8 * s, 0]), c + np.array([q * 20 * k, 20 * s, 0]), color=OKAY, stroke_width=10) for q in (-1, 1)], led[2])

    def p_relax_6(self, t):
        self.steps(t, (("", callout("Γ costs propellant, only T changes the trajectory", CYAN, 28, head="Reason")), ("Açıkmeşe and Ploen", callout("Maximum principle (Açıkmeşe and Ploen, 2007)", AMBER, 28, head="Proof")), ("The relaxation is", eq(r"|\mathbf T| = \Gamma", size=58, color=OKAY, cap="Lossless: valid for the optimal solution"))), gap=0.55)

    def p_relax_7(self, t):
        P = self._path()
        led = self.ledger(self.TX, callout("To be verified for each problem", CYAN, 27, head="Conditions"), callout("Permitted", OKAY, 28, head="Contact at an instant"), callout("Proof doesn't apply", ERR, 28, head="Path follows the limit"), gap=0.6)
        x = np.linspace(500, 3200, 60)
        self.show([P, self._slope(P), led[0]])
        t.at("The path may touch", P.line(x, GS * x + 120 * ((x - 1850) / 800) ** 2, OKAY, 5), led[1])
        t.at("it must not follow", P.line([900, 2700], [GS * 900 + 20, GS * 2700 + 20], ERR, 9))
        t.at("Otherwise the proof", led[2])

    def p_relax_8(self, t):
        d = case(1)
        assert np.abs(d[3] - d[4]).max() < .11, np.abs(d[3] - d[4]).max()
        P = self._thrust()
        led = self.ledger(self.TX, callout("|T| and Γ in every interval", CYAN, 28, head="Check"), callout("Less than 0.1 N", AMBER, 28, head="Largest difference"), callout("Original limits satisfied", OKAY, 28, head="Result"), gap=0.6)
        self.show([P, led[0]])
        t.at("We compare the thrust", P.line(d[0], d[4] / 1e3, AMBER, 10), P.line(d[0], d[3] / 1e3, CYAN, 4), P.tag("|T| and Γ", 28, 8, INK, UP, .15, 24))
        t.at("the two values differ", led[1])
        t.at("The solution therefore satisfies", led[2])

    def p_relax_9(self, t):
        self.steps(t, (("", callout("Slack variable: ring becomes a convex body", CYAN, 28)), ("The body contains", callout("Additional points, never used by the optimum", AMBER, 28)), ("Check the equality", callout("Check |T| = Γ in every solution", OKAY, 28))), self.KEY, 0.7)

    # -- 4 change of variables ------------------------------------------------------------------------------------------------
    def p_mass_1(self, t):
        assert 5 < used(1) / 40 < 6.1
        self.steps(t, (("", eq(r"\frac{\mathbf T}{m}", size=60, color=ERR, cap="Second nonconvex element")), ("The mass changes during", callout("About 6 % in the example", AMBER, 28, head="Change of the mass")), ("there's an exact alternative", callout("New variables make the equations linear", OKAY, 28, head="No approximation needed"))), gap=0.6)

    def p_mass_2(self, t):
        self.steps(t, (("", eq(r"\mathbf u = \frac{\mathbf T}{m}", size=58, color=AMBER, cap="Thrust acceleration")), ("The equation of motion", eq(r"\ddot{\mathbf r} = \mathbf u + \mathbf g", size=58, color=OKAY, cap="Linear")),), gap=0.8)

    def p_mass_3(self, t):
        self.steps(t, (("", eq(r"\sigma = \frac{\Gamma}{m}", size=58, color=AMBER, cap="Slack divided by the mass")), ("The condition that", eq(r"|\mathbf T| \le \Gamma \;\Longleftrightarrow\; |\mathbf u| \le \sigma", size=54, color=OKAY, cap="Same positive divisor on both sides")), ("The cone from the", callout("The cone remains a cone", CYAN, 28))), gap=0.6)

    def p_mass_4(self, t):
        self.steps(t, (("", eq(r"\dot m = -\alpha\,\sigma\,m", size=54, color=ERR, cap="Product of two unknowns")), ("If we divide", eq(r"\frac{\dot m}{m} = \frac{d}{dt}\ln m = -\alpha\,\sigma", size=50, color=AMBER, cap="Divided by the mass")), ("It's called z", eq(r"z = \ln m", size=54, color=OKAY, cap="Third new variable"))), gap=0.5)

    def p_mass_5(self, t):
        tab = self._table(["Role", "Variables", "Equation"], [["State", "r, v", "linear in u"], ["State", "z = ln m", "linear in σ"], ["Control", "u, σ", ""]], align="lll", size=30, dy=1.0, width=12.0, colors={0: CYAN, 1: CYAN, 2: AMBER}, at=(-6.0, 2.2))
        self.show([tab.head])
        t.at("All equations of motion", callout("Linear without approximation", OKAY, 28)(12.0).move_to([0, -2.45, 0]))
        t.at("Position, velocity and z", tab.r[0], tab.r[1])
        t.at("The thrust acceleration and", tab.r[2])

    def p_mass_6(self, t):
        self.steps(t, (("", callout("Least propellant = largest final mass = largest final z", CYAN, 27)), ("The final value of z", eq(r"z(t_f) = z(0) - \alpha \int_0^{t_f} \sigma\,dt", size=50, color=INK, cap="Integral of the mass equation")), ("Minimising the integral", eq(r"\min \int_0^{t_f} \sigma\,dt", size=52, color=AMBER, cap="New objective, same solution"))), gap=0.5)

    def p_mass_7(self, t):
        self.steps(t, (("", callout("Limits of σ depend on the mass", ERR, 28, head="Price")), ("in terms of z they", eq(r"\rho_1\,e^{-z} \le \sigma \le \rho_2\,e^{-z}", size=56, color=AMBER, cap="Thrust limits in the new variables")), ("The nonlinearity has moved", callout("From the equations of motion into the inequalities", CYAN, 28, head="Nonlinearity"))), gap=0.55)

    def p_mass_8(self, t):
        self.steps(t, (("", callout("T, Γ, m  →  u, σ, z", CYAN, 28)), ("The equations of motion", callout("Equations of motion exactly linear", OKAY, 28)), ("Only the thrust limits", callout("Still nonlinear: thrust limits", ERR, 28))), self.KEY, 0.7)

    # -- 5 bounds -------------------------------------------------------------------------------------------------------------
    def _exp(self, cap):
        P = Plot((-6.5, 1.2, -2.7, 2.4), (0, 2), (0, 1.15), "z = ln m (exaggerated)", cap, [], [])
        x = np.linspace(0, 2, 80)
        return P, x, np.exp(-x)

    def p_bounds_1(self, t):
        P, x, y = self._exp("σ")
        led = self.ledger(self.TX, callout("Decreasing and convex", AMBER, 28, head="Exponential function"), callout("Above the curve", CYAN, 28, head="Lower limit"), callout("Convex, admissible", OKAY, 28, head="Region"), gap=0.6)
        area = Polygon(*[P.at(a, b) for a, b in zip(x, y)], P.at(2, 1.15), P.at(0, 1.15), stroke_width=0, fill_color=OKAY, fill_opacity=.22)
        self.show([P])
        t.at("The exponential function decreases", P.line(x, y, AMBER, 6), led[0])
        t.at("For the lower limit", area, led[1])
        t.at("so the lower limit", led[2])

    def p_bounds_2(self, t):
        P, x, y = self._exp("σ")
        led = self.ledger(self.TX, callout("Below the curve", CYAN, 28, head="Upper limit"), callout("Not convex", ERR, 28, head="Region"), callout("Straight line", OKAY, 28, head="Replacement"), gap=0.6)
        area = Polygon(*[P.at(a, b) for a, b in zip(x, y)], P.at(2, 0), P.at(0, 0), stroke_width=0, fill_color=ERR, fill_opacity=.2)
        self.show([P, P.line(x, y, AMBER, 6), area, led[0]])
        t.at("because the straight line", P.line([.15, 1.7], [np.exp(-.15), np.exp(-1.7)], INK, 4), P.dots([.15, 1.7], [np.exp(-.15), np.exp(-1.7)], INK, .1), led[1])
        t.at("The natural replacement", led[2])

    def p_bounds_3(self, t):
        tab = self._table(["Constraint", "Second-order cone program"], [["linear", "yes"], ["thrust cone", "yes"], ["quadratic function", "yes"], ["exponential function", "no"]], align="ll", size=29, dy=.95, width=11.4, colors={0: OKAY, 1: OKAY, 2: OKAY, 3: ERR}, at=(-5.7, 2.0))
        self.show([tab.head])
        t.at("In a second-order cone", tab.r[0], tab.r[1])
        t.at("An exponential function isn't", tab.r[3])
        t.at("but a quadratic function", tab.r[2])

    def p_bounds_4(self, t):
        tab = self._table(["Limit", "Taylor polynomial", "Constraint"], [["Lower", "second order", "quadratic, convex"], ["Upper", "first order", "linear"]], align="lll", size=30, dy=1.05, width=12.4, colors={0: CYAN, 1: AMBER}, at=(-6.2, 2.0))
        self.show([tab.head])
        t.at("The lower limit receives", tab.r[0])
        t.at("the upper limit one", tab.r[1])
        t.at("Both are expanded", callout("Reference mass as a known function of time: your derivation", OKAY, 27)(12.4).move_to([0, -2.1, 0]))

    def p_bounds_5(self, t):
        self.steps(t, (("", callout("No thrust that the engine can't deliver", ERR, 28, head="Requirement")), ("The choice of the", callout("Suitable reference, mass within its possible range", CYAN, 28, head="Measures")), ("Both approximations then", callout("Both limits on the safe side: conservative", OKAY, 28, head="Result"))), gap=0.7)

    def p_bounds_6(self, t):
        tab = self._table(["Limit", "Largest error"], [["Upper", "0.13 %"], ["Lower", "0.002 %"]], align="lr", size=31, dy=1.1, width=10.0, colors={0: AMBER, 1: CYAN}, at=(-5.0, 1.9))
        self.show([tab.head])
        t.at("the approximation reduces", tab.r[0])
        t.at("The error of the", tab.r[1])
        t.at("Compared with the uncertainty", callout("Negligible compared with a real engine", OKAY, 28)(10.0).move_to([0, -2.0, 0]))

    def p_bounds_7(self, t):
        self.steps(t, (("", callout("Lower limit quadratic, upper limit linear", CYAN, 28)), ("Both are conservative", callout("Conservative, small loss", AMBER, 28)), ("The result is a", callout("Convex problem in continuous time", OKAY, 28))), self.KEY, 0.7)

    # -- 6 discretisation -----------------------------------------------------------------------------------------------------
    def p_disc_1(self, t):
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 8), (0, 1), "Time (intervals)", "Control", [0, 2, 4, 6, 8], [], fy=str)
        v = [.8, .8, .45, .3, .3, .35, .8, .8]
        led = self.ledger(self.TX, callout("Equal length", CYAN, 28, head="Intervals"), callout("u and σ constant", AMBER, 28, head="Zero-order hold"), callout("Values in the intervals, states at the nodes", OKAY, 28, head="Unknowns"), gap=0.6)
        self.show([P])
        t.at("We therefore divide", *[P.line([i, i], [0, 1], "#5c6878", 2) for i in range(1, 9)], led[0])
        t.at("In each interval", *[P.line([i, i + 1], [a, a], AMBER, 8) for i, a in enumerate(v)], led[1])
        t.at("The unknowns are", led[2])

    def p_disc_2(self, t):
        self.steps(t, (("", eq(r"\mathbf x_{k+1} = A\,\mathbf x_k + B\,(\mathbf u_k + \mathbf g)", size=54, color=AMBER, cap="State x: position and velocity")), ("without numerical integration", callout("Exact at the nodes, no numerical integration", OKAY, 28)), ("The derivation of the", callout("A and B: exercise", CYAN, 28)), ("The equations of motion", label("Linear equality constraints", DIM, 28))), gap=0.45)

    def p_disc_3(self, t):
        tab = self._table(["Intervals", "Unknowns", "Iterations", "Time (server)"], [["20", "165", "14", "3 ms"], ["60", "485", "about 20", "10 ms"], ["160", "1285", "19", "28 ms"]], align="rrrr", size=30, dy=1.0, width=12.4, colors={1: AMBER}, at=(-6.2, 2.0))
        assert [8 * n + 5 for n in (20, 60, 160)] == [165, 485, 1285]
        self.show([tab.head, tab.r[1][0], tab.r[1][1]])
        t.at("The solver needs about", tab.r[1][2])
        t.at("On a server", tab.r[1][3])
        t.at("The size grows", tab.r[0])
        t.at("With one hundred and sixty", tab.r[2])

    def p_disc_4(self, t):
        a, b = used(5), used(1)
        assert abs(a - 224.2) < .1 and abs(b - 223.4) < .1 and round((a / b - 1) * 1000) == 3, (a, b)
        P = self._thrust()
        led = self.ledger(self.TX, callout("+ 0.3 %", ERR, 28, head="12 intervals"), callout("Difference negligible", OKAY, 28, head="40 intervals"), callout("Not the critical point", CYAN, 28, head="Propellant"), gap=0.6)
        d, e = case(1), case(5)
        self.show([P, P.line(d[0], d[3] / 1e3, DIM, 4)])
        t.at("With only twelve intervals", P.line(e[0], e[3] / 1e3, ERR, 5), led[0])
        t.at("With forty intervals", led[1])
        t.at("The accuracy of the", led[2])

    def p_disc_5(self, t):
        d = case(5)
        h = d[0][-1] / 12
        m = d[2] - GS * np.abs(d[1])
        nodes = [int(np.argmin(np.abs(d[0] - k * h))) for k in range(13)]
        assert -1.9 < margin(5) < -1.7 and min(m[nodes[:-1]]) > -.05, (margin(5), m[nodes])
        P = Plot((-6.5, 1.4, -2.7, 2.4), (9, 33), (-3, 14), "Time, s", "Height above the glide slope, m", [10, 15, 20, 25, 30], [0, 5, 10])
        k = (d[0] > 9) & (d[0] < 33) & (m < 14)
        led = self.ledger(self.TX, callout("Enforced at the nodes", CYAN, 28, head="Constraints"), callout("Nodes satisfied, path 1.8 m too low", ERR, 28, head="12 intervals"), callout("Clipping", AMBER, 28, head="Name"), gap=0.6)
        q = [i for i in nodes if 9 < d[0][i] < 33 and m[i] < 14]
        self.show([P, P.line([9, 33], [0, 0], ERR, 4, dash=True)])
        t.at("The solver enforces", P.dots(d[0][q], m[q], CYAN, .12), led[0])
        t.at("but the path between", P.line(d[0][k], m[k], AMBER, 5), led[1])
        t.at("This effect is called", led[2])

    def p_disc_6(self, t):
        assert -.06 < margin(1) < 0, margin(1)
        self.steps(t, (("", callout("80 intervals: violation 4 cm", CYAN, 28, head="More nodes")), ("Alternatively, the constraint", callout("Limit moved to the safe side", AMBER, 28, head="Margin")), ("In both cases", callout("Integrate with small steps, check the complete path", OKAY, 28, head="Verification"))), gap=0.7)

    def p_disc_7(self, t):
        self.steps(t, (("", callout("Constant controls: exact discrete equations", CYAN, 28)), ("The result is a", callout("Second-order cone program, a few hundred unknowns", AMBER, 28)), ("The constraints hold only", callout("Constraints only at the nodes: verify the path", ERR, 28))), self.KEY, 0.7)

    # -- 7 flight time --------------------------------------------------------------------------------------------------------
    def p_time_1(self, t):
        n = [node(s, 4.0, 1.25, c, sub=u, at=(x, .9, 0), size=25) for s, u, c, x in (("Search", "flight time", AMBER, -3.8), ("Convex problem", "fixed flight time", CYAN, 3.8))]
        self.show([n[1], callout("Would multiply other unknowns: not convex", ERR, 28, head="Flight time as an unknown")(12.8).move_to([0, -2.1, 0])])
        t.at("in an outer loop", n[0], link(n[0].box.get_right() + UP * .25, n[1].box.get_left() + UP * .25), label("candidate", DIM, 23).move_to([0, 1.5, 0]))
        t.at("For each candidate", link(n[1].box.get_left() + DOWN * .25, n[0].box.get_right() + DOWN * .25), label("propellant", DIM, 23).move_to([0, .3, 0]))

    def _curve(self):
        return Plot((-6.5, 1.4, -2.7, 2.4), (40, 104), (210, 310), "Flight time, s", "Propellant, kg", [40, 50, 60, 70, 80, 90, 100], [220, 240, 260, 280, 300])

    def p_time_2(self, t):
        T, m = times()
        assert abs(T[m.argmin()] - 64) < 1.1 and round(m.min()) == 223 and abs(np.interp(55, T, m) - m.min() - 10.4) < .3, (T[m.argmin()], m.min())
        P = self._curve()
        led = self.ledger(self.TX, callout("64 s, 223 kg", OKAY, 28, head="Minimum"), callout("+ 10 kg", AMBER, 28, head="55 s"), callout("Small errors cost little", CYAN, 28, head="Flat near the minimum"), gap=0.6)
        self.show([P, P.line(T, m, AMBER, 5)])
        t.at("The minimum lies", P.dots([64], [m.min()], OKAY, .12), led[0])
        t.at("At fifty-five seconds", P.dots([55], [np.interp(55, T, m)], AMBER, .1), led[1])
        t.at("The curve is flat", led[2])

    def p_time_3(self, t):
        T, m = times()
        assert T[0] == 48.5
        P = self._curve()
        a = Rectangle(width=P.at(48.5, 210)[0] - P.at(40, 210)[0], height=P.at(48.5, 310)[1] - P.at(40, 210)[1], stroke_width=0, fill_color=ERR, fill_opacity=.2).move_to((P.at(40, 210) + P.at(48.5, 310)) / 2)
        led = self.ledger(self.TX, callout("No solution", ERR, 28, head="Below 48.5 s"), callout("Information about the vehicle", CYAN, 27, head="Infeasible"), callout("Steep increase", AMBER, 28, head="Shortly above"), gap=0.6)
        self.show([P, P.line(T, m, AMBER, 5)])
        t.at("The solver reports", a, led[0])
        t.at("This isn't a failure", led[1])
        t.at("Shortly above the limit", led[2])

    def p_time_4(self, t):
        T, m = times()
        assert abs(m[-1] - m.min() - 44.7) < .3 and T[-1] == 100, m[-1] - m.min()
        P = self._curve()
        led = self.ledger(self.TX, callout("Minimum thrust consumes propellant every second", CYAN, 28, head="Long flight"), callout("+ 45 kg", ERR, 28, head="100 s"), gap=0.8)
        self.show([P, P.line(T, m, AMBER, 5), led[0]])
        t.at("At one hundred seconds", P.dots([100], [m[-1]], ERR, .12), led[1])

    def p_time_5(self, t):
        self.steps(t, (("", callout("One minimum over the flight time", CYAN, 28, head="Property")), ("The golden-section search", callout("Starts with an interval around the minimum", AMBER, 28, head="Golden-section search")), ("It removes about", callout("Interval shorter by 38 % with every solution", OKAY, 28, head="Progress"))), gap=0.7)

    def p_time_6(self, t):
        g = (5 ** .5 - 1) / 2
        n, w = 2, 30.
        while w > .5:
            w *= g
            n += 1
        assert n == 11, n
        tab = self._table(["Search", "Value"], [["First interval", "50 s to 80 s"], ["Last interval", "0.5 s"], ["Solutions", "11"]], align="lr", size=30, dy=1.0, width=11.0, colors={2: AMBER}, at=(-5.5, 2.1))
        self.show([tab.head, tab.r[0]])
        t.at("stop at an interval", tab.r[1])
        t.at("This requires eleven", tab.r[2])
        t.at("For the computing time", callout("Count the complete search, infeasible candidates included", ERR, 27)(11.0).move_to([0, -2.4, 0]))

    def p_time_7(self, t):
        self.steps(t, (("", callout("Flight time: outer search", CYAN, 28)), ("The consumption has one", callout("One minimum, a lower limit, slow increase for long flights", AMBER, 28)), ("The number of solutions", callout("Number of solutions determines the computing time", OKAY, 28))), self.KEY, 0.7)

    # -- 8 solution -----------------------------------------------------------------------------------------------------------
    def p_sol_1(self, t):
        d = case(1)
        up = d[3] > 14e3
        s = d[0][1:][np.diff(up.astype(int)) != 0]
        assert len(s) == 2 and abs(s[0] - 3.4) < .7 and abs(s[1] - 51.5) < .7, s
        P = self._thrust()
        led = self.ledger(self.TX, callout("0 to 3.5 s", AMBER, 28, head="Maximum"), callout("3.5 s to 51.5 s", CYAN, 28, head="Minimum"), callout("51.5 s to 63.9 s", AMBER, 28, head="Maximum"), gap=0.6)
        k = [d[0] <= s[0], (d[0] >= s[0]) & (d[0] <= s[1]), d[0] >= s[1]]
        L = [P.line(d[0][i], d[3][i] / 1e3, c, 6) for i, c in zip(k, (AMBER, CYAN, AMBER))]
        self.show([P])
        t.at("The engine runs", L[0], led[0])
        t.at("then at minimum", L[1], led[1])
        t.at("at maximum thrust until", L[2], led[2])

    def _arrows(self, P, k, ts, f=.075):
        d = case(k)
        out = []
        for s in ts:
            i = int(np.argmin(np.abs(d[0] - s)))
            a = np.radians(d[6][i])
            p = P.at(d[1][i], d[2][i])
            out.append(arrow2(p, p + f * d[3][i] / 1e3 * np.array([np.sin(a), np.cos(a), 0]), AMBER, 5))
        return out

    def p_sol_2(self, t):
        P, d = self._path(), case(1)
        led = self.ledger(self.TX, callout("Towards the site", AMBER, 28, head="First phase"), callout("Lowest consumption", CYAN, 28, head="Middle phase"), callout("As late as possible", OKAY, 28, head="Braking"), gap=0.6)
        self.show([P, P.line(d[1], d[2], CYAN, 5)])
        t.at("The first phase", *self._arrows(P, 1, (1.5,)), led[0])
        t.at("During the long", *self._arrows(P, 1, (12, 24, 36, 47)), led[1])
        t.at("The velocity is then", *self._arrows(P, 1, (55, 61)), led[2])

    def p_sol_3(self, t):
        d, e = case(1), case(2)
        m = d[2] - GS * np.abs(d[1])
        i = np.where(d[0] < 55)[0][m[d[0] < 55].argmin()]
        assert 18.5 < d[0][i] < 21 and abs(margin(2) + 47.2) < 1 and abs(used(1) - used(2) - .7) < .05, (d[0][i], margin(2), used(1) - used(2))
        P = Plot((-6.5, 1.4, -2.7, 2.4), (1000, 3300), (500, 2050), "Distance to the landing site, m", "Altitude, m", [1500, 2000, 2500, 3000], [500, 1000, 1500, 2000])
        led = self.ledger(self.TX, callout("Once, after 20 s", OKAY, 28, head="Contact"), callout("About 50 m too low", ERR, 28, head="Without glide slope"), callout("0.7 kg", CYAN, 28, head="Cost of the constraint"), gap=0.6)
        k, q = (d[1] > 1000), (e[1] > 1000)
        self.show([P, P.line([1000, 3300], [GS * 1000, GS * 3300], ERR, 4, dash=True), P.line(d[1][k], d[2][k], CYAN, 5)])
        t.at("The proof of the lossless", P.dots([d[1][i]], [d[2][i]], OKAY, .12), led[0])
        t.at("Without the glide slope", P.line(e[1][q], e[2][q], DIM, 4), led[1])
        t.at("the lander would save", led[2])
        t.at("Safety is inexpensive", label("0.3 % of the propellant", DIM, 24).move_to([4.2, -2.75, 0]))

    def p_sol_4(self, t):
        assert abs(used(4) - 228.6) < .1 and abs(margin(4) + 118) < 1 and case(4)[3].min() > LOW and case(4)[3].max() < HIGH and abs(used(4) - used(1) - 5.2) < .1, (used(4), margin(4))
        tab = self._table(["", "Minimum energy", "Optimisation"], [["Propellant", "228.6 kg", "223.4 kg"], ["Thrust limits", "satisfied", "guaranteed"], ["Glide slope", "almost 120 m too low", "guaranteed"]], align="lll", size=30, dy=1.05, width=12.4, colors={}, at=(-6.2, 2.0))
        self.show([tab.head])
        t.at("It needs two hundred", tab.r[0])
        t.at("Its thrust remains", tab.r[1])
        t.at("But its path runs", tab.r[2])
        t.at("the law can't know", callout("The simple law contains no constraints", ERR, 28)(12.4).move_to([0, -2.5, 0]))

    def p_sol_5(self, t):
        assert 46 < np.abs(case(1)[6]).max() < 47.6, np.abs(case(1)[6]).max()
        self.steps(t, (("", eq(r"T_{\mathrm{up}} \ge \Gamma \cos\gamma_{\max}", size=54, color=AMBER, cap="Limit of the inclination of the thrust")), ("which is unlimited so far", callout("Up to 47°", CYAN, 28, head="Without this limit")), ("With a limit of", callout("+ 4.5 kg, + 6 s", OKAY, 28, head="Limit of 35°"))), gap=0.6)

    def p_sol_6(self, t):
        d, e = case(1), case(6)
        assert abs(e[2][-1] - GATE + 84) < .5, e[2][-1]
        P = Plot((-6.5, 1.4, -2.7, 2.4), (-30, 500), (-70, 500), "Distance to the landing site, m", "Altitude, m", [0, 100, 200, 300, 400, 500], [0, 100, 200, 300, 400, 500])
        led = self.ledger(self.TX, callout("2 % below the command", ERR, 28, head="Real thrust"), callout("About 85 m too low", ERR, 28, head="Stored profile"), callout("Ground hit before the gate", AMBER, 28, head="Consequence"), gap=0.6)
        k, q = d[1] < 500, (e[1] < 500) & (e[2] > 0)
        self.show([P, P.line([-30, 500], [0, 0], "#5c6878", 5), P.line(d[1][k], d[2][k], DIM, 4, dash=True), P.tag("planned", 150, 330, DIM, LEFT, .1, 23), P.dots([0], [GATE], OKAY, .11)])
        t.at("Assume that the real", led[0])
        t.at("If the lander follows", P.line(e[1][q], e[2][q], ERR, 5), led[1])
        t.at("It would hit", led[2])

    def p_sol_7(self, t):
        d, e = case(1), case(7)
        miss = np.hypot(e[1][-1], e[2][-1] - GATE)
        assert miss < 3.2 and e[3][1:].max() < 19.5e3, (miss, e[3].max())
        P = self._path()
        led = self.ledger(self.TX, callout("New solution every 5 s", CYAN, 28, head="Feedback"), callout("Gate reached within 3 m", OKAY, 28, head="Simulation"), callout("95 % of the thrust, reserve for corrections", AMBER, 28, head="Plan"), gap=0.6)
        t0 = [int(np.argmin(np.abs(e[0] - 5 * i))) for i in range(13)]
        self.show([P, self._slope(P)])
        t.at("About every five seconds", P.line(e[1], e[2], CYAN, 5), P.dots(e[1][t0], e[2][t0], AMBER, .08), led[0])
        t.at("the lander then reaches", P.dots([0], [GATE], OKAY, .12), led[1])
        t.at("The plan must use", led[2])

    def p_sol_8(self, t):
        self.steps(t, (("", callout("Seven flights in three years", CYAN, 28, head="Experimental rocket Xombie")), ("flew trajectories that", callout("Trajectories optimised on board", AMBER, 28, head="Demonstration")), ("The algorithm calculated", callout("100 ms on a processor with 1.4 GHz", OKAY, 28, head="Computing time"))), gap=0.7)

    def p_sol_9(self, t):
        self.steps(t, (("", callout("Only through the direction of the thrust", CYAN, 28, head="Attitude")), ("so the rotation has", callout("Separate simulation of the rotation", AMBER, 28, head="Verification")), ("If the attitude dynamics", callout("Not convex: sequence of convex approximations", ERR, 28, head="With attitude dynamics"))), gap=0.7)

    def p_sol_10(self, t):
        self.steps(t, (("", callout("Maximum, minimum, maximum", CYAN, 28)), ("the gain in propellant", callout("Small gain in propellant, constraints guaranteed at the nodes", AMBER, 28)), ("In flight, the solution", callout("Repeat the solution, keep a reserve of thrust", OKAY, 28))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Landing with least propellant", CYAN, 28, head="Problem")), ("A slack variable removed", callout("Slack variable for the lower limit, without loss", AMBER, 28, head="Relaxation")), ("new variables made the", callout("Linear equations of motion, conservative limits", OKAY, 28, head="New variables"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Second-order cone program, search over the flight time", CYAN, 27, head="Solution")), ("The solution has one", callout("Global minimum, limited computing time", AMBER, 28, head="Properties")), ("The equality of thrust", callout("|T| = Γ, constraints between the nodes", OKAY, 28, head="Checks"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Discrete equations, cone program, search, two derivations", CYAN, 27, head="Exercise")), ("In the project of", callout("Convex guidance and minimum-energy law for a Mars lander, with dispersions", AMBER, 27, head="Project"))), gap=0.8)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Module 9 completed", DIM, 28)), ("The next module turns", callout("A complete vehicle", CYAN, 28, head="Module 10")), ("a simulation model of", callout("Model of a quadrotor with six degrees of freedom", OKAY, 28, head="First lecture"))), self.KEY, 0.7)
