"""m09.L1 Ascent guidance: the pictures (script: L1_ascent_guidance.script.md).

The steering parameters and the results of the closed-loop guidance are given as numbers. The file holds no solver for the targeting and no
gravity turn equations (those flights come from L1_flights.csv), because they are exercises of the course.

Not shown: the rate of turn over a round planet, the tangent in terms of the costates, the history of Newton's method, the results of a
constant or a linear pitch angle with the burn time of the optimum, the difference of ideal and final velocity."""

from functools import lru_cache
from pathlib import Path

from manim import DoubleArrow
from scipy.integrate import solve_ivp

from adcs_academy.lecture_pro import *  # noqa: F403

MU, R = 4902.8e9, 1738e3                                                                                          # the Moon
G = MU / R ** 2
M0, F, VE = 6000.0, 20e3, 320 * 9.80665                                                                           # kg, N, m/s
MDOT = F / VE
FLAT = (.8621469, 1.9103564e-3, 419.48817)                                    # initial tangent, rate, burn time: flat Moon
ROUND = (.92100223, 2.65607443e-3, 416.60204)                                                                     # round Moon
GUESS = (1.0, 1e-3, 1685 / (F / M0))
TWO = (30.8279, 327.3739, 423.3788)                                           # angle, change to horizontal thrust, cutoff
FREE = (40.3, 39.4, 38.5, 37.6, 36.6, 35.6, 34.6, 33.5, 32.4, 31.3, 30.2, 29.0, 27.9, 26.6, 25.4, 24.1, 22.8, 21.5, 20.2, 18.8, 17.5, 16.0, 14.6,
        13.2, 11.7, 10.2, 8.8, 7.2, 5.7, 4.2)                                 # angles of the direct optimisation, burn time 419.495 s


def pitch(p, t):
    if p is TWO:
        return np.where(np.asarray(t) < TWO[1], np.radians(TWO[0]), 0.0)
    return np.arctan(p[0] - p[1] * np.asarray(t, float))


@lru_cache
def flight(name, bend=False, f=1.0, m=241):
    """Powered flight with a given pitch programme: t, distance, altitude, horizontal and vertical velocity. f: factor of the thrust."""
    p = {"flat": FLAT, "round": ROUND, "guess": GUESS, "two": TWO}[name]

    def rate(t, y):
        a, q = F * f / (M0 - MDOT * f * t), float(pitch(p, t))
        if not bend:
            return [y[2], y[3], a * np.cos(q), a * np.sin(q) - G]
        r = R + y[1]
        return [y[2] * R / r, y[3], a * np.cos(q) - y[2] * y[3] / r, a * np.sin(q) - MU / r ** 2 + y[2] ** 2 / r]
    t = np.linspace(0, p[2], m)
    return t, solve_ivp(rate, (0, p[2]), [0, 0, 0, 0], t_eval=t, rtol=1e-9, atol=1e-6, max_step=1.0).y


def lowest(h, u, w):
    """Lowest and highest altitude (km) of the orbit after cutoff."""
    r = R + h
    e = (u * u + w * w) / 2 - MU / r
    a = -MU / 2 / e
    k = np.sqrt(1 + 2 * e * (r * u) ** 2 / MU ** 2)
    return (a * (1 - k) - R) / 1e3, (a * (1 + k) - R) / 1e3


@lru_cache
def stored(k):
    d = np.loadtxt(Path(__file__).with_name("L1_flights.csv"), delimiter=",")
    return d[d[:, 0] == k][:, 1:].T


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 9   Guidance   |   Lecture 1", CYAN, 24), para("Ascent guidance", 13, 40, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        n = [node(s, 3.3, 1.1, c, sub=u, at=(x, -.8, 0), size=25) for s, u, c, x in (("Navigation", "present state", CYAN, -4.7), ("Guidance", "thrust direction", AMBER, 0), ("Control", "attitude", OKAY, 4.7))]
        self.show([head])
        t.at("Guidance is the part", n[1])
        t.at("Navigation supplies", n[0], link(n[0], n[1]))
        t.at("and control turns", n[2], link(n[1], n[2]))

    def p_open_2(self, t):
        self.steps(t, (("", callout("Position and velocity at engine cutoff", CYAN, 28, head="Start of every satellite orbit")), ("An error at this", callout("Corrected with the propellant of the satellite", ERR, 28, head="Error")), ("The ascent also determines", callout("Mass that can be launched, loads on the structure", AMBER, 28, head="Ascent"))), gap=0.7)

    def p_open_3(self, t):
        self.steps(t, (("", callout("Optimisation with exact final conditions", CYAN, 28, head="Problem")), ("only its direction", callout("Thrust direction as a function of time", AMBER, 28, head="Unknown")), ("reaches the target", callout("Least propellant", OKAY, 28, head="Objective"))), gap=0.7)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Equations of motion, exhaust velocity, Newton's method", CYAN, 27, head="Assumed (modules 3 and 8)")), ("Two derivations are", label("Your own work", AMBER, 28, weight="BOLD")), ("One is the rate", bullet("Rate of turn over a round planet", size=28)), ("the other one is", bullet("Steering law in terms of the costates", size=28))), gap=0.55)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one describes", "Section two defines", "Section three treats", "section four optimal", "section five the", "Section six determines", "Section seven closes", "section eight shows"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("why a launcher flies", bullet("Gravity turn first, optimised path later", size=28)), ("You can state the", bullet("Assumptions of linear tangent steering", size=28)), ("You can formulate the", bullet("Targeting as a system of equations", size=28)), ("you can judge what", bullet("What closed-loop guidance corrects", size=28))), self.WIDE, 0.5)

    # -- 1 phases -------------------------------------------------------------------------------------------------------------
    def _phases(self):
        c = np.array([-3.2, -9.6, 0])
        on = lambda a, q: c + q * np.array([np.cos(a * DEGREES), np.sin(a * DEGREES), 0])                                       # noqa: E731
        arc = lambda q, col, w: VMobject(color=col, stroke_width=w).set_points_as_corners([on(a, q) for a in np.linspace(68, 112, 80)])   # noqa: E731
        x = np.linspace(0, 1, 80)
        P = [on(111 - 37 * u ** 1.9, 7.3 + 3.9 * np.sin(np.pi / 2 * u) ** 1.05) for u in x]
        return VGroup(arc(7.3, "#3d6f9e", 6), arc(8.6, FAINT, 3)), P, on

    def p_phase_1(self, t):
        g, P, on = self._phases()
        k = 26
        led = self.ledger(self.TX, callout("Table, made before the launch", CYAN, 27, head="Open loop"), callout("Algorithm, from the present state", AMBER, 27, head="Closed loop"), gap=0.7)
        self.show([g, label("top of the dense atmosphere", DIM, 21).move_to([-1.55, -.7, 0])])
        t.at("In the first phase", VMobject(color=CYAN, stroke_width=6).set_points_as_corners(P[:k]))
        t.at("This is called open-loop", led[0])
        t.at("In the second phase", VMobject(color=AMBER, stroke_width=6).set_points_as_corners(P[k - 1:]), Dot(P[-1], .11, color=AMBER))
        t.at("This is closed-loop", led[1])

    def p_phase_2(self, t):
        self.steps(t, (("", callout("Loads on the structure", ERR, 28, head="Limit in the atmosphere")), ("The table is optimised", callout("Forecast wind, expected density, load limits", CYAN, 28, head="Table from the ground")), ("Closed-loop guidance in", callout("No advantage in the studies of NASA", DIM, 28, head="Closed loop in this phase"))), gap=0.7)

    def p_phase_3(self, t):
        self.steps(t, (("", callout("Only the target counts", OKAY, 28, head="Above the dense atmosphere")), ("Now the deviations of", callout("Wind, thrust of the boosters", AMBER, 28, head="Deviations are corrected")), ("The best known algorithms", callout("Iterative Guidance Mode (Saturn)", CYAN, 28)), ("the Powered Explicit Guidance", callout("Powered Explicit Guidance, PEG (Space Shuttle)", CYAN, 28))), gap=0.42)

    def p_phase_4(self, t):
        tab = self._table(["Programme", "Use of the algorithm"], [["Space Shuttle", "ascent, aborts, orbit insertion"], ["Space Launch System", "core stage and upper stage"], ["Orion", "manoeuvres in space"]], align="ll", size=29, dy=.95, width=12.4, colors={0: DIM, 1: CYAN, 2: CYAN}, at=(-6.2, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("The Space Launch System", tab.r[1])
        t.at("The Orion spacecraft", tab.r[2])
        t.at("All of them contain", callout("All contain the steering law of this lecture", AMBER, 28)(12.4).move_to([0, -2.45, 0]))

    def p_phase_5(self, t):
        self.steps(t, (("", callout("No phase for the atmosphere", CYAN, 28, head="Ascent from the Moon")), ("rose vertically for", callout("10 s vertical, to clear the terrain", AMBER, 28, head="Lunar module")), ("The trajectory with the", callout("Would start along the surface", OKAY, 28, head="Least propellant"))), gap=0.7)

    def p_phase_6(self, t):
        self.steps(t, (("", callout("Atmosphere: optimised table, the loads dominate", CYAN, 28)), ("In vacuum", callout("Vacuum: thrust direction calculated again and again", AMBER, 28)), ("It minimises the propellant", callout("Least propellant, deviations corrected", OKAY, 28))), self.KEY, 0.7)

    # -- 2 model --------------------------------------------------------------------------------------------------------------
    def p_model_1(self, t):
        o = np.array([-4.9, -1.0, 0])
        ray = lambda a, k: o + k * np.array([np.cos(a * DEGREES), np.sin(a * DEGREES), 0])                                      # noqa: E731
        sweep = lambda a, k, c: VMobject(color=c, stroke_width=4).set_points_as_corners([ray(x, k) for x in np.linspace(0, a, 30)])     # noqa: E731
        led = self.ledger(self.TX, callout("s, h, vₓ, vₕ", CYAN, 28, head="State"), callout("Direction of the thrust", AMBER, 28, head="Pitch angle θ"), callout("Direction of the velocity", OKAY, 28, head="Flight-path angle γ"), gap=0.6)
        self.show([Line([-6.7, -2.6, 0], [1.0, -2.6, 0], color="#3d6f9e", stroke_width=6), Dot(o, .14, color=INK), DashedLine(o, ray(0, 5.2), color=DIM, stroke_width=3), label("local horizontal", DIM, 21).move_to(ray(0, 4.2) + DOWN * .28)])
        t.at("The state consists of", DoubleArrow([o[0], -2.6, 0], o, buff=.08, color=CYAN, stroke_width=4, tip_length=.18), MathTex("h", font_size=38, color=CYAN).move_to([o[0] - .35, -1.8, 0]), led[0])
        t.at("The pitch angle theta", arrow2(o, ray(48, 3.9), AMBER, 7), sweep(48, 2.6, AMBER), MathTex(r"\theta", font_size=42, color=AMBER).move_to(ray(38, 2.95)), led[1])
        t.at("the flight-path angle gamma", arrow2(o, ray(23, 4.6), OKAY, 7), sweep(23, 1.6, OKAY), MathTex(r"\gamma", font_size=42, color=OKAY).move_to(ray(11, 1.95)), led[2])

    def p_model_2(self, t):
        self.steps(t, (("", callout("Flat planet, constant gravity, no atmosphere", CYAN, 28)), ("The horizontal acceleration", eq(r"\dot v_x = a(t)\cos\theta", size=52, color=INK, cap="Horizontal")), ("The vertical acceleration", eq(r"\dot v_h = a(t)\sin\theta - g", size=52, color=AMBER, cap="Vertical"))), gap=0.6)

    def p_model_3(self, t):
        tt = np.linspace(0, 420, 80)
        P = Plot((-6.5, 1.2, -2.7, 2.4), (0, 420), (0, 7), "Time, s", "Thrust acceleration, m/s²", [0, 100, 200, 300, 400], [0, 2, 4, 6])
        led = self.ledger(self.TX, eq(r"\dot m = -\frac{F}{v_e}", size=50, color=CYAN, cap="Constant mass flow"), eq(r"a(t) = \frac{F}{m(t)}", size=50, color=AMBER, cap="Known function"), gap=0.7)
        self.show([P])
        t.at("The engine consumes", led[0])
        t.at("The vehicle becomes", P.line(tt, F / (M0 - MDOT * tt), AMBER, 5), led[1])

    def p_model_4(self, t):
        a0, a1 = F / M0, F / (M0 - MDOT * 420)
        assert 2.0 < a0 / G < 2.1 and 1.75 < a1 / a0 < 1.9, (a0 / G, a1 / a0)
        tab = self._table(["Quantity", "Value"], [["Mass at lift-off", "6000 kg"], ["Thrust", "20 kN"], ["Specific impulse", "320 s"], ["Acceleration", "3.3 to 6.0 m/s²"], ["Lunar gravity", "1.62 m/s²"]], align="lr", size=29, dy=.82, width=11.0, colors={3: AMBER, 4: DIM}, at=(-5.5, 2.2))
        self.show([tab.head])
        t.at("It has a mass", tab.r[0])
        t.at("a thrust of", tab.r[1])
        t.at("a specific impulse", tab.r[2])
        t.at("The initial acceleration", tab.r[4])
        t.at("After seven minutes", tab.r[3])

    def p_model_5(self, t):
        a, b = lowest(25e3, 1685, 0)
        assert abs(a - 25) < .01 and abs(b - 100) < 1, (a, b)
        c = np.array([-3.4, -.35, 0])
        e = [c + np.array([(1.7 + .55 * (1 - np.cos(q)) / 2 + .22) * np.sin(q), -(1.7 + .55 * (1 - np.cos(q)) / 2 + .22) * np.cos(q), 0]) for q in np.linspace(0, 2 * np.pi, 120)]
        led = self.ledger(self.TX, callout("25 km", CYAN, 28, head="Altitude"), callout("1685 m/s", AMBER, 28, head="Horizontal velocity"), callout("0", OKAY, 28, head="Vertical velocity"), gap=0.6)
        self.show([Circle(1.7, color="#5c6878", fill_color="#26313f", fill_opacity=1, stroke_width=3).move_to(c), label("Moon", DIM, 24).move_to(c), VMobject(color=CYAN, stroke_width=4).set_points_as_corners(e), label("100 km", CYAN, 22).next_to(e[60], UP, .1), label("altitudes exaggerated", DIM, 21).move_to([-3.4, -2.95, 0])])
        t.at("the vehicle enters it", Dot(e[0], .11, color=AMBER), label("25 km", CYAN, 22).move_to(e[0] + np.array([-1.35, .0, 0])), led[0])
        t.at("the velocity must be", arrow2(e[0], e[0] + RIGHT * 1.7, AMBER, 6), led[1], led[2])

    def p_model_6(self, t):
        self.steps(t, (("", callout("Free: the same orbit, entered earlier or later", CYAN, 28, head="Distance along the ground")), ("the time of the launch", callout("Adjusted by the time of the launch", DIM, 28, head="Phase in the orbit")), ("the engine needs no", callout("No throttle needed, simpler steering law", OKAY, 28, head="Consequence"))), gap=0.7)

    def p_model_7(self, t):
        self.steps(t, (("", callout("Known thrust acceleration, constant gravity, free angle", CYAN, 28)), ("The target prescribes", callout("Prescribed: altitude, both velocity components", AMBER, 28)), ("The distance along", callout("Free: distance along the ground", OKAY, 28))), self.KEY, 0.7)

    # -- 3 gravity turn -------------------------------------------------------------------------------------------------------
    def p_turn_1(self, t):
        self.steps(t, (("", eq(r"q\,\alpha = \tfrac12\,\rho V^2\,\alpha", size=54, color=AMBER, cap="Load on the structure: dynamic pressure × angle of attack")), ("The dynamic pressure is", callout("Given by the trajectory", CYAN, 28, head="Dynamic pressure q")), ("The simplest solution", callout("Thrust along the velocity", OKAY, 28, head="Keep α small"))), gap=0.6)

    def p_turn_2(self, t):
        _, s, h, V, ga, _ = stored(1)
        w = 3.6 / 73
        o = np.array([-6.0, -2.7, 0])
        P = [o + np.array([x / 1e3 * w * 1.35, y / 1e3 * w * 1.35, 0]) for x, y in zip(s, h)]
        led = self.ledger(self.TX, callout("Along the velocity", AMBER, 28, head="Thrust"), callout("Turns the velocity", CYAN, 28, head="Gravity"), callout("Zero (without wind)", OKAY, 28, head="Angle of attack"), gap=0.6)
        self.show([Line([-6.7, -2.7, 0], [1.0, -2.7, 0], color="#3d6f9e", stroke_width=5), VMobject(color=DIM, stroke_width=4).set_points_as_corners(P), led[0]])
        i = [38, 52, 62]
        d = lambda j: np.array([np.cos(np.radians(ga[j])), np.sin(np.radians(ga[j])), 0])                                       # noqa: E731
        t.at("of the engine turns", *[arrow2(P[j], P[j] + .95 * d(j), AMBER, 6) for j in i])
        t.at("Only gravity does", *[arrow2(P[j], P[j] + DOWN * .6, CYAN, 5) for j in i], led[1])
        t.at("without lift", led[2])

    def p_turn_3(self, t):
        self.steps(t, (("", callout("Thrust along the velocity, flat planet, no drag", CYAN, 28)), ("The speed increases", eq(r"\dot V = a - g\sin\gamma", size=54, color=INK, cap="Speed")), ("The flight-path angle decreases", eq(r"\dot\gamma = -\,\frac{g\cos\gamma}{V}", size=54, color=AMBER, cap="Flight-path angle: no thrust in this equation"))), gap=0.5)

    def p_turn_4(self, t):
        v = np.linspace(90, 2000, 120)
        P = Plot((-6.5, 1.2, -2.7, 2.4), (0, 2000), (0, 3), "Speed, m/s", "Rate of turn at γ = 60°, °/s", [0, 500, 1000, 1500, 2000], [0, 1, 2, 3])
        led = self.ledger(self.TX, callout("Remains vertical", CYAN, 28, head="γ = 90°"), callout("Small pitch manoeuvre", AMBER, 28, head="After lift-off"), callout("Most of the turn", OKAY, 28, head="At low speed"), gap=0.6)
        self.show([P])
        t.at("An exactly vertical", led[0])
        t.at("The launcher therefore", led[1])
        t.at("the rate decreases", P.line(v, np.degrees(9.81 * np.cos(np.radians(60)) / v), AMBER, 5), led[2])

    def p_turn_5(self, t):
        k = 420e3 / 30e3 / 9.80665
        assert round(k, 1) == 1.4, k
        self.steps(t, (("", callout("30 t, thrust 1.4 times the weight", CYAN, 28, head="Small launcher")), ("it rises vertically", callout("10 s", DIM, 28, head="Vertical rise")), ("Then it's tilted", callout("0.5°, 1.0° or 1.5°, then thrust along the velocity", AMBER, 28, head="Pitch manoeuvre")), ("The simulation contains", label("Simulated with drag and the round Earth", DIM, 27))), gap=0.42)

    def p_turn_6(self, t):
        E = {k: stored(k)[:, -1] for k in (.5, 1, 1.5)}
        assert all(abs(E[k][0] - 140) < .1 for k in E) and [round(E[k][2] / 1e3) for k in E] == [81, 62, 41] and round(E[.5][4]) == 53 and round(E[1.5][4]) == 9, E
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 100), (0, 100), "Distance, km", "Altitude, km", [0, 20, 40, 60, 80, 100], [0, 20, 40, 60, 80, 100])
        led = self.ledger(self.TX, callout("81 km, climbs with 53°", CYAN, 28, head="0.5°"), callout("62 km, climbs with 27°", DIM, 28, head="1.0°"), callout("41 km, climbs with 9°", AMBER, 28, head="1.5°"), gap=0.6)
        cur = lambda k, c: VGroup(P.line(stored(k)[1] / 1e3, stored(k)[2] / 1e3, c, 5), P.dots([E[k][1] / 1e3], [E[k][2] / 1e3], c, .09))           # noqa: E731
        self.show([P, cur(1, DIM)])
        t.at("With half a degree", cur(.5, CYAN), P.tag("0.5°", E[.5][1] / 1e3, E[.5][2] / 1e3, CYAN, UP, .12, 23), led[0])
        t.at("With one and a half", cur(1.5, AMBER), P.tag("1.5°", E[1.5][1] / 1e3, E[1.5][2] / 1e3, AMBER, DOWN, .15, 23), led[2])
        t.at("One degree in the", P.tag("1.0°", E[1][1] / 1e3, E[1][2] / 1e3, INK, UP, .12, 23), led[1])

    def p_turn_7(self, t):
        T_, s, h, V, ga, q = stored(1)
        i = int(np.argmax(q))
        g, v = np.radians(ga[i]), V[i]
        al = np.degrees(np.arctan2(v * np.sin(g), v * np.cos(g) - 30)) - ga[i]
        assert 60 <= T_[i] <= 64 and 10.3 < h[i] / 1e3 < 10.8 and 400 < v < 450 and 3.4 < al < 3.7, (T_[i], h[i], v, al)
        P = Plot((-6.5, 1.2, -2.7, 2.4), (0, 140), (0, 30), "Time, s", "Dynamic pressure, kPa", [0, 20, 40, 60, 80, 100, 120, 140], [0, 10, 20, 30])
        led = self.ledger(self.TX, callout("10.5 km, 427 m/s", AMBER, 28, head="Highest pressure"), callout("3.5° angle of attack", ERR, 28, head="Wind of 30 m/s"), callout("Path for the forecast", OKAY, 28, head="Remedy"), gap=0.6)
        self.show([P, P.line(T_, q / 1e3, CYAN, 5)])
        t.at("the dynamic pressure is highest", P.dots([T_[i]], [q[i] / 1e3], AMBER, .1), led[0])
        t.at("A horizontal wind", led[1])
        t.at("The trajectory is therefore", led[2])

    def p_turn_8(self, t):
        _, s, h, V, ga, _ = stored(0)
        assert round(h[-1] / 1e3) == 59 and abs(V[-1] - 1685) < 1 and abs(ga[-1]) < .01, (h[-1], V[-1])
        f = flight("flat")[1]
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 310), (0, 70), "Distance, km", "Altitude, km", [0, 100, 200, 300], [0, 25, 59], fy=lambda v: f"{v:g}")
        led = self.ledger(self.TX, callout("Time and size of the first pitch manoeuvre", CYAN, 27, head="Free parameters"), callout("59 km at 1685 m/s", ERR, 28, head="Gravity turn"), callout("25 km", OKAY, 28, head="Target"), gap=0.6)
        self.show([P, P.dots([f[0, -1] / 1e3], [25], OKAY, .11), P.tag("target", f[0, -1] / 1e3, 25, OKAY, LEFT, .15, 23)])
        t.at("It has only a few", led[0])
        t.at("When the path becomes", P.line(s / 1e3, h / 1e3, AMBER, 5), P.tag("gravity turn", 95, 55, AMBER, LEFT, .1, 23), led[1])
        t.at("instead of twenty-five", led[2])

    def p_turn_9(self, t):
        self.steps(t, (("", callout("Thrust along the velocity, gravity turns the path", CYAN, 28)), ("This keeps the angle", callout("Small angle of attack, small loads", OKAY, 28)), ("The result depends", callout("Sensitive to the first seconds, no arbitrary target", ERR, 28))), self.KEY, 0.7)

    # -- 4 optimal steering ---------------------------------------------------------------------------------------------------
    def p_best_1(self, t):
        self.steps(t, (("", callout("Any thrust direction is allowed", CYAN, 28, head="Vacuum")), ("The objective is", callout("Largest mass at cutoff", AMBER, 28, head="Objective")), ("If the mass flow", callout("Shortest burn", OKAY, 28, head="Identical for constant mass flow"))), gap=0.7)

    def _angle(self, w=7.7):
        return Plot((-6.5, -6.5 + w, -2.7, 2.4), (0, 440), (0, 50), "Time, s", "Pitch angle, °", [0, 100, 200, 300, 400], [0, 10, 20, 30, 40, 50])

    def p_best_2(self, t):
        y = flight("two")[1][:, -1]
        assert np.allclose(y[1:], [25e3, 1685, 0], atol=[60, 1, 1.5]), y
        P = self._angle()
        led = self.ledger(self.TX, callout("31°, then 0°", AMBER, 28, head="Two directions"), callout("Reached after 423 s", OKAY, 28, head="Target"), callout("Feasible, not optimal", ERR, 28, head="Judgement"), gap=0.6)
        self.show([P])
        t.at("The vehicle climbs with", P.line([0, TWO[1]], [TWO[0]] * 2, AMBER, 6), led[0])
        t.at("it turns the thrust", P.line([TWO[1]] * 2, [TWO[0], 0], AMBER, 6), P.line([TWO[1], TWO[2]], [0, 0], AMBER, 6))
        t.at("It arrives exactly", P.dots([TWO[2]], [0], OKAY, .1), led[1])
        t.at("The plan is feasible", led[2])

    def p_best_3(self, t):
        self.steps(t, (("", callout("Part of the thrust works against gravity, longer burn costs more", ERR, 27, head="Effort")), ("If the vehicle climbs", callout("Climb early, use the thrust for the speed later", CYAN, 28, head="Idea")), ("How much it should", callout("Condition for the optimum", OKAY, 28, head="Needed"))), gap=0.7)

    def p_best_4(self, t):
        self.steps(t, (("", callout("Optimal control theory", CYAN, 28)), ("Each component of the", eq(r"\mathbf r,\ \mathbf v \;\rightarrow\; \boldsymbol\lambda_r,\ \boldsymbol\lambda_v", size=52, color=AMBER, cap="One costate for each component of the state")), ("It describes how much", callout("Change of the cost, if the component changes a little", AMBER, 28, head="Meaning")), ("The costates are combined", label("Combined in the Hamiltonian function H", OKAY, 28))), gap=0.45)

    def p_best_5(self, t):
        self.steps(t, (("", callout("The control minimises H at every moment", CYAN, 28, head="Pontryagin's principle")), ("The unit vector of", eq(r"\hat{\mathbf u} = -\,\frac{\boldsymbol\lambda_v}{|\boldsymbol\lambda_v|}", size=56, color=AMBER, cap="Direction of the thrust")), ("This turns the search", callout("How does the costate change with time?", OKAY, 28, head="Remaining question"))), gap=0.5)

    def p_best_6(self, t):
        self.steps(t, (("", callout("The same at every position", CYAN, 28, head="Gravity in the simple model")), ("As a consequence", eq(r"\boldsymbol\lambda_r = \mathrm{const.}", size=54, color=AMBER, cap="Costate of the position")), ("This is exact only", callout("Only for a flat planet with uniform gravity", ERR, 28, head="Condition"))), gap=0.6)

    def p_best_7(self, t):
        self.steps(t, (("", callout("Not prescribed, no influence on the cost", CYAN, 28, head="Distance along the ground")), ("The horizontal costate", eq(r"\lambda_{x} = 0", size=54, color=AMBER, cap="Horizontal costate of the position")), ("With these facts", callout("Direction known except for a few constants", OKAY, 28, head="Result (derivation in the lesson)"))), gap=0.6)

    def p_best_8(self, t):
        self.steps(t, (("", callout("Least propellant = shortest burn", CYAN, 28)), ("The optimal thrust is", callout("Thrust opposite to the costate of the velocity", AMBER, 28)), ("Uniform gravity makes", callout("Uniform gravity and free distance: simple costates", OKAY, 28))), self.KEY, 0.7)

    # -- 5 linear tangent law -------------------------------------------------------------------------------------------------
    def p_law_1(self, t):
        self.steps(t, (("", callout("Simple result", CYAN, 28)), ("The tangent of the", eq(r"\tan\theta(t) = \tan\theta_0 - c\,t", size=60, color=AMBER, cap="Linear tangent law")), ("It's optimal for", callout("Optimal in vacuum over a flat planet", OKAY, 28))), gap=0.7)

    def p_law_2(self, t):
        a = np.degrees(pitch(FLAT, np.array([0, 100, 200, 300, 400, FLAT[2]])))
        assert round(a[0]) == 41 and round(a[5]) == 3 and round(a[0] - a[1]) == 7 and abs(a[3] - a[4] - 10.5) < .1, a
        tt = np.linspace(0, FLAT[2], 100)
        A = Plot((-6.6, -.1, -2.6, 2.4), (0, 440), (0, 1), "Time, s", "Tangent of the pitch angle", [0, 100, 200, 300, 400], [0, .2, .4, .6, .8, 1])
        B = Plot((.3, 6.8, -2.6, 2.4), (0, 440), (0, 50), "Time, s", "Pitch angle, °", [0, 100, 200, 300, 400], [0, 10, 20, 30, 40, 50])
        self.show([B, B.line(tt, np.degrees(pitch(FLAT, tt)), AMBER, 5), B.tag("41°", 0, a[0], AMBER, RIGHT, .25, 23).shift(UP * .15), B.tag("3°", FLAT[2], a[5], AMBER, UP, .25, 23)])
        t.at("The tangent is a", A, A.line(tt, np.tan(pitch(FLAT, tt)), CYAN, 5))
        t.at("It decreases by seven", B.tag("0 to 100 s:  − 7°", 5, 14, INK, RIGHT, .1, 22))
        t.at("ten and a half degrees", B.tag("300 to 400 s:  − 10.5°", 5, 6, INK, RIGHT, .1, 22))

    def p_law_3(self, t):
        a, b = MDOT * FLAT[2], MDOT * TWO[2]
        assert round(a) == 2673 and round(b - a) == 25 and .008 < (b - a) / a < .011, (a, b)
        tab = self._table(["Steering", "Burn time", "Propellant"], [["Two directions", "423.4 s", "2698 kg"], ["Linear tangent", "419.5 s", "2673 kg"]], align="lrr", size=30, dy=1.05, width=12.0, colors={0: DIM, 1: AMBER}, at=(-6.0, 2.0))
        self.show([tab.head, tab.r[1]])
        t.at("This is twenty-five", tab.r[0])
        t.at("The saving is one", callout("25 kg less, 1 % of the propellant", OKAY, 28)(12.0).move_to([0, -2.0, 0]))

    def p_law_4(self, t):
        x = (np.arange(30) + .5) * 419.495 / 30
        assert np.abs(np.degrees(pitch(FLAT, x)) - FREE).max() < .1
        tt = np.linspace(0, FLAT[2], 100)
        P = self._angle()
        led = self.ledger(self.TX, callout("30 free angles", CYAN, 28, head="Numerical optimiser"), callout("Within 0.01 s", OKAY, 28, head="Burn time"), callout("On the same curve", OKAY, 28, head="Angles"), gap=0.6)
        self.show([P])
        t.at("We divided the burn", led[0])
        t.at("Its best burn time", P.dots(x, FREE, CYAN, .06), led[1])
        t.at("its angles lie", P.line(tt, np.degrees(pitch(FLAT, tt)), AMBER, 3), led[2])

    def p_law_5(self, t):
        self.steps(t, (("", callout("Not contained in the condition for the direction", CYAN, 28, head="Thrust acceleration")), ("The law is therefore", callout("Every known thrust history, also several stages", OKAY, 28, head="Valid for")), ("Only the two parameters", callout("Two parameters and the burn time", AMBER, 28, head="What changes"))), gap=0.7)

    def p_law_6(self, t):
        tab = self._table(["Distance", "Tangent of the angle", "Use"], [["free", "linear in time", "ascent to orbit"], ["prescribed", "linear / linear", "precise landing, abort"]], align="lll", size=29, dy=1.1, width=12.6, colors={0: OKAY, 1: AMBER}, at=(-6.3, 1.8))
        self.show([tab.head, tab.r[0]])
        t.at("the tangent is the quotient", tab.r[1])
        t.at("the law is called", label("Bilinear tangent law", AMBER, 28).move_to([-6.2, -2.0, 0], aligned_edge=LEFT))

    def p_law_7(self, t):
        self.steps(t, (("", callout("Tangent of the pitch angle: linear in time", CYAN, 28)), ("Two numbers describe", callout("Two numbers for the complete programme", OKAY, 28)), ("The law needs vacuum", callout("Needs vacuum, uniform gravity, free distance", AMBER, 28))), self.KEY, 0.7)

    # -- 6 targeting ----------------------------------------------------------------------------------------------------------
    def p_aim_1(self, t):
        tab = self._table(["Unknown", "Condition at cutoff"], [["Initial tangent", "altitude 25 km"], ["Rate of change", "horizontal velocity 1685 m/s"], ["Burn time", "vertical velocity 0"]], align="ll", size=29, dy=.95, width=12.4, at=(-6.2, 2.2))
        self.show([tab.head, VGroup(*[r[0] for r in tab.r])])
        t.at("The target supplies", VGroup(*[r[1] for r in tab.r]))
        t.at("In mathematics", callout("Boundary value problem", AMBER, 28)(12.4).move_to([0, -2.45, 0]))

    def p_aim_2(self, t):
        a, b = flight("guess")[1], flight("flat")[1]
        assert abs(a[1, -1] - 25e3 - 100e3) < 1e3 and 275 < a[2, -1] - 1685 < 290, a[:, -1]
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 450), (0, 150), "Distance, km", "Altitude, km", [0, 100, 200, 300, 400], [0, 50, 100, 150])
        led = self.ledger(self.TX, callout("45°, 0.001 per s, 505 s", CYAN, 27, head="First guess"), callout("100 km too high", ERR, 28, head="Altitude"), callout("280 m/s too fast", ERR, 28, head="Speed"), gap=0.6)
        self.show([P, P.dots([b[0, -1] / 1e3], [25], OKAY, .11), P.tag("target", b[0, -1] / 1e3, 25, OKAY, UP, .12, 23)])
        t.at("We choose an initial", led[0])
        t.at("The simulated flight", P.line(a[0] / 1e3, a[1] / 1e3, ERR, 5), P.dots([a[0, -1] / 1e3], [a[1, -1] / 1e3], ERR, .1), led[1])
        t.at("too fast", led[2])

    def p_aim_3(self, t):
        n = [node(s, 3.5, 1.1, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("Parameters", "tangent, rate, time", CYAN, -4.4, 1.2), ("Simulated flight", "to the cutoff", INK, .5, 1.2), ("Errors", "three numbers", AMBER, .5, -1.0), ("Newton step", "with the derivatives", OKAY, -4.4, -1.0))]
        self.show([n[0], n[1], link(n[0], n[1])])
        t.at("at the end form", n[2], link(n[1], n[2]))
        t.at("Newton's method is", n[3], link(n[2], n[3]), link(n[3], n[0]))
        t.at("They are obtained", callout("Repeat the flight with slightly changed values", DIM, 27, head="Derivatives")(12.4).move_to([0, -2.65, 0]))

    def p_aim_4(self, t):
        tab = self._table(["Change", "Altitude", "Horizontal", "Vertical"], [["Initial angle + 1°", "+ 7.0 km", "− 17 m/s", "+ 43 m/s"], ["Burn time + 1 s", "0.0 km", "+ 6.0 m/s", "− 1.3 m/s"]], align="lrrr", size=28, dy=1.05, width=12.6, colors={0: CYAN, 1: AMBER}, at=(-6.3, 2.1))
        self.show([tab.head])
        t.at("If the initial angle", tab.r[0])
        t.at("If the burn is", tab.r[1])
        t.at("The first unknown mainly", callout("Angle → altitude,  burn time → speed", OKAY, 28)(12.4).move_to([0, -2.2, 0]))

    def p_aim_5(self, t):
        self.steps(t, (("", callout("Numerical details", CYAN, 28)), ("The errors have different", callout("Scale the errors to a similar size", AMBER, 28, head="Units")), ("The first steps can", callout("Limit the step if the error doesn't decrease", AMBER, 28, head="Step size")), ("the integration must be", callout("Much more accurate than the desired result", AMBER, 28, head="Integration"))), gap=0.35)

    def p_aim_6(self, t):
        self.steps(t, (("", callout("Another integrator, smaller step size", CYAN, 28, head="Fly the solution again")), ("Repeat the solution", callout("Several first guesses", AMBER, 28, head="Repeat")), ("If all of them", callout("Same parameters each time", OKAY, 28, head="Expected"))), gap=0.7)

    def p_aim_7(self, t):
        self.steps(t, (("", callout("Three equations: initial tangent, rate, burn time", CYAN, 28)), ("It's solved with", callout("Newton's method with simulated flights", AMBER, 28)), ("Scale the errors", callout("Scale, limit the steps, verify independently", OKAY, 28))), self.KEY, 0.7)

    # -- 7 closed loop --------------------------------------------------------------------------------------------------------
    def p_loop_1(self, t):
        self.steps(t, (("", callout("Calculated once before the launch", CYAN, 28, head="Until now")), ("In reality, the thrust", callout("Thrust, mass, navigation not exactly known", ERR, 28, head="Reality")), ("We now examine", callout("Thrust 2 % lower than expected", AMBER, 28, head="Test case")), ("From here on", label("Simulated over the round Moon, with a solution for it", DIM, 27))), gap=0.42)

    def _rows(self, *rows, **k):
        return self._table(["Thrust − 2 %", "Table followed", "Repeated every 2 s"], [list(r) for r in rows], align="lrr", size=28, width=12.6, colors={}, **k)

    def p_loop_2(self, t):
        a, b = flight("round", True)[1], flight("round", True, .98)[1]
        d = b[1:, -1] - np.array([25e3, 1685, 0])
        lo = lowest(*b[1:, -1])[0]
        assert np.allclose(a[1:, -1], [25e3, 1685, 0], atol=[5, .1, .1]) and abs(d[0] + 4200) < 20 and round(d[1]) == -44 and round(d[2]) == -20 and -100 < lo < -95, (a[:, -1], d, lo)
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 300), (0, 30), "Distance, km", "Altitude, km", [0, 100, 200, 300], [0, 10, 20, 30])
        led = self.ledger(self.TX, callout("4 km low, 44 m/s slow", ERR, 27, head="At cutoff"), callout("20 m/s downwards", ERR, 28, head="Vertical velocity"), callout("97 km below the surface", ERR, 28, head="Lowest point"), gap=0.55)
        self.show([P, P.line(a[0] / 1e3, a[1] / 1e3, DIM, 4), P.tag("planned", 200, 25.5, DIM, UP, .1, 23)])
        t.at("it arrives four", P.line(b[0] / 1e3, b[1] / 1e3, ERR, 5), P.tag("thrust − 2 %", 210, 17, ERR, DOWN, .1, 23), led[0])
        t.at("it descends with", led[1])
        t.at("The lowest point", led[2])

    def p_loop_3(self, t):
        n = [node(s, 3.6, 1.15, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("Navigation", "position, velocity", CYAN, -4.6, 1.1), ("Targeting", "from the present state", AMBER, 0, 1.1), ("Steering", "angle, rate, time", OKAY, 4.6, 1.1), ("Vehicle", "with unknown errors", INK, 0, -1.1))]
        self.show([n[3], link(n[2], n[3], via=[(4.6, -1.1)]), n[2]])
        t.at("the navigation supplies", n[0], link(n[3], n[0], via=[(-4.6, -1.1)]))
        t.at("the guidance solves the", n[1], link(n[0], n[1]), link(n[1], n[2]))
        t.at("The Space Shuttle did", callout("Every 1.94 s (Space Shuttle)", DIM, 28, head="Cycle")(12.4).move_to([0, -2.65, 0]))

    def p_loop_4(self, t):
        tab = self._rows(["Altitude", "− 4200 m", "+ 0.8 m"], ["Horizontal velocity", "− 44 m/s", "− 1.1 m/s"], ["Vertical velocity", "− 20 m/s", "+ 0.2 m/s"], dy=.9, at=(-6.3, 2.3))
        self.show([tab.head, tab.r[2], ])
        t.at("The burn becomes", callout("Burn 9 s longer, 3 kg more propellant", OKAY, 28)(12.6).move_to([0, -2.4, 0]))
        t.at("The altitude error is", tab.r[0])
        t.at("about one metre per", tab.r[1])

    def p_loop_5(self, t):
        self.steps(t, (("", callout("Little time left, small errors need very large angles", ERR, 28, head="Shortly before cutoff")), ("The parameters are therefore", callout("Parameters constant, here for the last 8 s", AMBER, 28, head="Remedy")), ("Real systems then end", callout("When the measured velocity is reached", OKAY, 28, head="Cutoff"))), gap=0.7)

    def p_loop_6(self, t):
        a = np.linspace(-1.5, 1.5, 61)
        y = np.array([lowest(25e3, 1685 * np.cos(np.radians(x)), 1685 * np.sin(np.radians(x)))[0] for x in a])
        assert round(y[50]) == 14 and round(y[10]) == 14, y[[10, 50]]
        P = Plot((-6.5, 1.2, -2.7, 2.4), (-1.5, 1.5), (0, 30), "Flight-path angle at cutoff, °", "Lowest altitude of the orbit, km", [-1, 0, 1], [0, 10, 20, 30])
        led = self.ledger(self.TX, callout("25 km → 14 km", ERR, 28, head="Error of 1°"), callout("Separate condition", OKAY, 28, head="Vertical velocity"), gap=0.8)
        self.show([P])
        t.at("If the velocity at", P.line(a, y, AMBER, 5), P.dots([-1, 1], [y[10], y[50]], ERR, .1), led[0])
        t.at("For this reason", led[1])

    def p_loop_7(self, t):
        self.steps(t, (("", callout("Only with enough propellant and time", AMBER, 28, head="Correction")), ("It relies on the", callout("An error of the navigation goes into the orbit", ERR, 28, head="Navigation")), ("The margin for propellant", callout("From a Monte Carlo simulation (lecture 8.5)", OKAY, 28, head="Propellant margin"))), gap=0.7)

    def p_loop_8(self, t):
        self.steps(t, (("", callout("Targeting repeated in every cycle from the measured state", CYAN, 28)), ("It corrects errors", callout("Corrects errors of the thrust and of the model", OKAY, 28)), ("Keep the parameters constant", callout("Constant before cutoff, navigation error included", AMBER, 28))), self.KEY, 0.7)

    # -- 8 round --------------------------------------------------------------------------------------------------------------
    def p_round_1(self, t):
        c = np.array([-3.4, -8.2, 0])
        on = lambda a, q: c + q * np.array([np.cos(a * DEGREES), np.sin(a * DEGREES), 0])                                       # noqa: E731
        p = on(98, 8.3)
        led = self.ledger(self.TX, eq(r"\frac{v_x^2}{r}", size=54, color=AMBER, cap="Needed to bend the path"), eq(r"g - \frac{v_x^2}{r}", size=54, color=ERR, cap="Effective gravity"), gap=0.8)
        self.show([VMobject(color="#5c6878", stroke_width=6).set_points_as_corners([on(a, 6.6) for a in np.linspace(66, 114, 60)]), DashedVMobject(VMobject(color=DIM, stroke_width=3).set_points_as_corners([on(a, 8.3) for a in np.linspace(72, 110, 60)]), num_dashes=40), Dot(p, .13, color=INK)])
        t.at("If a vehicle moves", arrow2(p, p + 2.4 * np.array([np.sin(98 * DEGREES), -np.cos(98 * DEGREES), 0]), CYAN, 6), MathTex("v_x", font_size=38, color=CYAN).move_to(p + np.array([2.2, .75, 0])))
        t.at("This part is", arrow2(p, p + .9 * (c - p) / 8.3, AMBER, 6), led[0])
        t.at("Only the rest", led[1])

    def p_round_2(self, t):
        v = np.linspace(0, 1800, 90)
        q = [x * x / R / G * 100 for x in (500, 1000, 1685)]
        assert [round(x) for x in q] == [9, 35, 101], q
        P = Plot((-6.5, 1.2, -2.7, 2.4), (0, 1800), (0, 120), "Horizontal velocity, m/s", "Part of the lunar gravity, %", [0, 500, 1000, 1500], [0, 25, 50, 75, 100])
        led = self.ledger(self.TX, callout("9 %", CYAN, 28, head="500 m/s"), callout("35 %", CYAN, 28, head="1000 m/s"), callout("100 %: in orbit", AMBER, 28, head="1685 m/s"), gap=0.6)
        self.show([P, P.line(v, v * v / R / G * 100, AMBER, 5), P.dots([500], [q[0]], CYAN, .1), led[0]])
        t.at("At one thousand", P.dots([1000], [q[1]], CYAN, .1), led[1])
        t.at("At our final speed", P.dots([1685], [q[2]], AMBER, .11), led[2])

    def p_round_3(self, t):
        a, b = flight("flat")[1], flight("flat", True)[1]
        d = b[1:, -1] - np.array([25e3, 1685, 0])
        assert 17e3 < d[0] < 17.6e3 and round(d[2]) == 187, d
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 310), (0, 50), "Distance, km", "Altitude, km", [0, 100, 200, 300], [0, 10, 20, 30, 40, 50])
        led = self.ledger(self.TX, callout("17 km too high", ERR, 28, head="Altitude"), callout("187 m/s upwards", ERR, 28, head="Vertical velocity"), callout("Optimal, for the wrong problem", AMBER, 27, head="Judgement"), gap=0.6)
        self.show([P, P.line(a[0] / 1e3, a[1] / 1e3, DIM, 4), P.tag("flat model", 235, 23, DIM, DOWN, .15, 23)])
        t.at("If we fly it", P.line(b[0] / 1e3, b[1] / 1e3, ERR, 5), P.tag("round Moon", 170, 32, ERR, LEFT, .1, 23), led[0])
        t.at("climbs with almost", led[1])
        t.at("The solution was optimal", led[2])

    def _limits(self):
        return self._table(["Guidance model", "Altitude", "Vertical", "Extra propellant"], [["Flat, used once", "+ 17 km", "+ 187 m/s", "–"], ["Flat, repeated", "+ 61 m", "+ 14 m/s", "26 kg"], ["Corrected gravity, repeated", "+ 1 m", "+ 0.4 m/s", "0.4 kg"]], align="lrrr", size=27, dy=.95, width=12.8, colors={0: DIM, 1: AMBER, 2: OKAY}, at=(-6.4, 2.2))

    def p_round_4(self, t):
        tab = self._limits()
        self.show([tab.head, tab.r[0]])
        t.at("the altitude error shrinks", tab.r[1])
        t.at("The feedback hides", callout("The feedback hides the model error, not its cost", ERR, 28)(12.6).move_to([0, -2.45, 0]))

    def p_round_5(self, t):
        tab = self._limits()
        self.show([tab.head, tab.r[0], tab.r[1]])
        t.at("the guidance reduces gravity", callout("Gravity reduced by the effect of the present speed", CYAN, 28)(12.6).move_to([0, -2.45, 0]))
        t.at("The altitude error is", tab.r[2])

    def p_round_6(self, t):
        self.steps(t, (("", callout("Simple steering law, better prediction", CYAN, 28, head="Operational algorithms")), ("linear tangent steering with", callout("Linear tangent steering with the round model", AMBER, 28, head="Example")), ("needs only a tenth", callout("0.1 kg more than the best general programme", OKAY, 28, head="Cost"))), gap=0.7)

    def p_round_7(self, t):
        self.steps(t, (("", callout("Detailed simulation that the guidance doesn't know", CYAN, 28, head="Compare with")), ("Examine the final errors", callout("Final errors and propellant", AMBER, 28, head="Examine")), ("Vary the thrust", callout("Thrust, mass, initial state", OKAY, 28, head="Vary"))), gap=0.7)

    def p_round_8(self, t):
        self.steps(t, (("", callout("Flat model: effective gravity too large near orbital speed", ERR, 28)), ("The steering law remains", callout("Round planet in the prediction, repeated calculation", CYAN, 28)), ("Judge guidance by", callout("Judge by final errors and propellant", OKAY, 28))), self.KEY, 0.7)

    # -- recap ----------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Small angle of attack, optimised table, gravity turn", CYAN, 28, head="Atmosphere")), ("Above the atmosphere", callout("Closed-loop guidance aims at the orbit", AMBER, 28, head="Vacuum"))), gap=0.9)

    def p_recap_2(self, t):
        self.steps(t, (("", eq(r"\tan\theta(t) = \tan\theta_0 - c\,t", size=56, color=AMBER, cap="Optimal in vacuum over a flat planet")), ("Its two parameters", callout("Two parameters and the burn time", CYAN, 28, head="Unknowns")), ("follow from three", callout("Three final conditions, Newton's method", OKAY, 28, head="Targeting"))), gap=0.6)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Corrects errors of the thrust and of the model", CYAN, 28, head="Repetition")), ("A better prediction", callout("Saves propellant", OKAY, 28, head="Better prediction")), ("The end of the", callout("Sensitive, keep the parameters constant", AMBER, 28, head="End of the burn"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Two derivations, gravity turn, steering law, targeting", CYAN, 28, head="Lesson")), ("The next lecture", callout("Powered descent guidance", AMBER, 28, head="Lecture 9.2")), ("There, the vehicle", label("Prescribed landing point, zero velocity", DIM, 28))), gap=0.7)
