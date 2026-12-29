"""m08.L3 Initial orbit determination: the pictures (script: L3_initial_od.script.md).

This file holds none of the methods of the lesson (line of sight, Gibbs, Herrick-Gibbs, Gauss), because they are exercises of the course.
Their results are given as numbers. The positions are integrated numerically.

Not shown: the series of the Lagrange coefficients, the result of the scalar products, the coefficients of the polynomial, the formula of
the coplanarity angle, the error curves of both methods over the angle, and how to choose between several roots."""

from functools import lru_cache

from scipy.integrate import solve_ivp

from adcs_academy.lecture_pro import *  # noqa: F403

MU, RE, WE, DEG = 398600.4418, 6378.137, 7.292115e-5, np.pi / 180                                                 # km, s
# first example (radar), state at the middle time
RADAR = np.array([579.922833763, -709.612779704, 6867.814785253]), np.array([-5.817653686, -4.880466100, -0.006458675])
# second example (telescope), state at the middle time, latitude and inertial longitude of the telescope
BODY = np.array([6972.481174442, 1317.571647465, 2959.314372460]), np.array([-3.050489126, 2.665697195, 5.987253929])
LAT, LON = 28.3 * DEG, 16.7008541276 * DEG
# middle slant range minus the true value (km): first estimate, then each pass
PASS = (-12.571, 7.065, -3.956, 2.220, -1.244, 0.698, -0.391, 0.219, -0.123, 0.069, -0.039, 0.022, -0.012)
A1, B1 = -14.6000, 7.350470e14                    # motion: slant range = A1 + B1/r^3 (km)


@lru_cache
def state(k, t):
    """State of example k after t seconds, two-body motion."""
    r, v = (RADAR, BODY)[k]
    s = 1 if t >= 0 else -1
    y = solve_ivp(lambda _, y: np.r_[y[3:], -MU * y[:3] / np.linalg.norm(y[:3]) ** 3], (0, max(abs(t), 1e-9)), np.r_[r, s * v], method="DOP853", rtol=1e-12, atol=1e-10).y[:, -1]
    return y[:3], s * y[3:]


def tele(t):
    a = LON + WE * t
    return RE * np.array([np.cos(LAT) * np.cos(a), np.cos(LAT) * np.sin(a), np.sin(LAT)])


def sight(t):
    d = state(1, t)[0] - tele(t)
    return d / np.linalg.norm(d), np.linalg.norm(d)


def between(a, b):
    return np.degrees(np.arccos(a @ b / np.linalg.norm(a) / np.linalg.norm(b)))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    @staticmethod
    def _earth(c, r):
        return Circle(radius=r, color="#3d6f9e", fill_opacity=.55, stroke_width=2).move_to(c)

    @staticmethod
    def _on(c, r, a, e=0.0):
        """Point of an orbit with the focus c."""
        q = r * (1 - e * e) / (1 + e * np.cos(a * DEG - .6))
        return c + q * np.array([np.cos(a * DEG), np.sin(a * DEG), 0])

    def _orbit(self, c, r, a0, a1, col, sw=4, e=0.0):
        return VMobject(color=col, stroke_width=sw).set_points_as_corners([self._on(c, r, a, e) for a in np.linspace(a0, a1, 140)])

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 8   Flight dynamics   |   Lecture 3", CYAN, 24), para("Initial orbit determination", 13, 40, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.8, 1.2, c, sub=u, at=(x, -.9, 0), size=24) for s, u, c, x in (("Observations", "a few", CYAN, -4.6), ("Position, velocity", "first estimate", AMBER, 0), ("Use", "launch, unknown object", OKAY, 4.6))]
        self.show([head])
        t.at("A sensor has observed", b[0])
        t.at("calculate a first position", link(b[0], b[1]), b[1])
        t.at("It is needed after", link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        b = [node(s, 3.8, 1.3, c, sub=u, at=(x, .9, 0), size=24) for s, u, c, x in (("Initial orbit", "this lecture", AMBER, -4.6), ("Least squares", "all data, all forces", CYAN, 0), ("Precise orbit", "with covariance", OKAY, 4.6))]
        self.show([b[0]])
        t.at("The precise orbit comes", link(b[0], b[1]), b[1], link(b[1], b[2]), b[2])
        t.at("Otherwise, it can", callout("Bad starting value: divergence or a wrong orbit", ERR, 28)(12.9).move_to([0, -1.4, 0]))

    def p_open_3(self, t):
        tab = self._table(["Sensor", "Supplies", "Missing"], [["Radar, navigation receiver", "three positions", "velocity"], ["Telescope", "three directions", "velocity, distance"]], align="lll", size=29, dy=1.1, width=12.7, colors={0: CYAN, 1: AMBER}, at=(-6.35, 1.9))
        self.show([tab.head])
        t.at("In the first one", tab.r[0])
        t.at("In the second one", tab.r[1])

    def p_open_4(self, t):
        self.steps(t, (("", callout("Two-body problem, Lagrange coefficients, universal variable", CYAN, 28, head="Assumed (module 3, lecture 8.2)")), ("Two results are your", label("Your own work", AMBER, 28, weight="BOLD")), ("You derive the first", bullet("First terms of the series for f", size=28)), ("you eliminate the unknown", bullet("Elimination of the unknown distances", size=28))), gap=0.6)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one describes", "Section two explains", "section three the", "Section four compares", "Section five is", "Section six describes", "section seven its", "section eight the"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("calculate the velocity from", bullet("Velocity from three positions, two methods", size=28)), ("You can explain how", bullet("Orbit from three directions", size=28)), ("You can judge", bullet("Judge the accuracy of the result", size=28))), self.WIDE, 0.55)

    # -- 1 task and data ------------------------------------------------------------------------------------------------------
    def p_task_1(self, t):
        self.steps(t, (("", callout("Six independent quantities", CYAN, 28, head="Motion of a satellite")), ("for example three components", bullet("Three components of position, three of velocity", size=28)), ("Six orbital elements", bullet("Or six orbital elements", size=28)), ("The observations must", callout("At least six independent numbers", AMBER, 28, head="Observations"))), gap=0.6)

    def p_task_2(self, t):
        self.steps(t, (("", callout("Distance and two angles: a complete position", CYAN, 28, head="Radar")), ("Some radars also", callout("Angle rates usually too noisy", ERR, 28, head="Rates")), ("With positions only", callout("Two are sufficient, the third simplifies and tests", OKAY, 28, head="Number of positions"))), gap=0.7)

    def p_task_3(self, t):
        self.steps(t, (("", callout("Image of the satellite between known stars", CYAN, 28, head="Telescope")), ("The distance remains", callout("Precise direction, no distance", AMBER, 28, head="Result")), ("Each observation contains", callout("2 numbers each: at least 3 observations", OKAY, 28, head="Number of observations"))), gap=0.7)

    def p_task_4(self, t):
        r, v = RADAR
        a = 1 / (2 / np.linalg.norm(r) - v @ v / MU)
        assert abs(a - 6945) < 1e-3
        c = np.array([-3.3, -.35, 0])
        s = 2.3 / 6945
        led = self.ledger(self.TX, callout("6945 km", CYAN, 28, head="Semi-major axis"), callout("Radar, 20 m per axis", AMBER, 28, head="Positions"), callout("Errors can be calculated", OKAY, 28, head="Simulation"), gap=0.6)
        w = np.linspace(0, 360, 160) * DEG
        self.show([self._earth(c, RE * s), label("Earth observation satellite", INK, 24).move_to([-6.45, 2.35, 0], aligned_edge=LEFT)])
        t.at("Its orbit has", VMobject(color=CYAN, stroke_width=4).set_points_as_corners([c + 6945 * s * np.array([np.cos(x), np.sin(x), 0]) for x in w]), led[0])
        t.at("A radar measures", VGroup(*[Dot(c + 6945 * s * np.array([np.cos(x * DEG), np.sin(x * DEG), 0]), .11, color=AMBER) for x in (60, 90, 120)]), led[1])
        t.at("so we can calculate", led[2])

    def p_task_5(self, t):
        self.steps(t, (("", callout("Dozens of satellites in similar orbits", CYAN, 28, head="Modern launch")), ("The observations must", callout("Assign the observations to one object", OKAY, 28, head="First task")), ("If two objects are", callout("The method gives a result, but no satellite flies there", ERR, 28, head="Mixed observations"))), gap=0.7)

    def p_task_6(self, t):
        self.steps(t, (("", callout("Six numbers from a few observations of one object", CYAN, 29)), ("Radars supply positions", callout("Radars: positions, telescopes: directions", OKAY, 29)), ("All methods of this", callout("Two-body motion, the result is a starting value", AMBER, 29))), self.KEY, 0.7)

    # -- 2 Gibbs --------------------------------------------------------------------------------------------------------------
    def _three(self, names=True):
        c = np.array([-3.4, -2.2, 0])
        P = [self._on(c, 3.7, a, .1) for a in (55, 90, 125)]
        g = VGroup(self._earth(c, .9), *[Line(c, p, color=DIM, stroke_width=3) for p in P], *[Dot(p, .11, color=INK) for p in P])
        if names:
            g.add(*[label(str(i + 1), INK, 24).next_to(p, d, .22) for i, (p, d) in enumerate(zip(P, (RIGHT, UP, LEFT)))])
        return c, P, g

    def p_gib_1(self, t):
        c, P, g = self._three()
        led = self.ledger(self.TX, callout("Three, in the order of time", CYAN, 28, head="Positions"), callout("Velocity at point 2", AMBER, 28, head="Wanted"), callout("Not needed", OKAY, 28, head="Times"), gap=0.6)
        self.show([g, led[0]])
        t.at("the velocity at the", arrow2(P[1], P[1] + np.array([-1.7, .08, 0]), AMBER, 6), led[1])
        t.at("determine an ellipse", self._orbit(c, 3.7, 32, 150, CYAN, 4, .1))
        t.at("The times of", led[2])

    def p_gib_2(self, t):
        self.steps(t, (("", callout("Three vectors in one plane with the Earth's centre", CYAN, 28, head="Test: coplanar")), ("We calculate the angle", callout("Angle of vector 1 to the plane of 2 and 3", OKAY, 28, head="Measure")), ("Set the tolerance", callout("Set before the calculation, real data: up to 3°", AMBER, 28, head="Tolerance"))), gap=0.7)

    def p_gib_3(self, t):
        a = (eq(r"\mathbf N = r_1(\mathbf r_2\times\mathbf r_3) + r_2(\mathbf r_3\times\mathbf r_1) + r_3(\mathbf r_1\times\mathbf r_2)", size=42, color=CYAN, cap="Perpendicular to the orbital plane"), eq(r"\mathbf D = \mathbf r_1\times\mathbf r_2 + \mathbf r_2\times\mathbf r_3 + \mathbf r_3\times\mathbf r_1", size=42, color=CYAN),
             eq(r"\mathbf S = \mathbf r_1(r_2 - r_3) + \mathbf r_2(r_3 - r_1) + \mathbf r_3(r_1 - r_2)", size=42, color=AMBER, cap="In the orbital plane"))
        self.steps(t, (("", label("Auxiliary vectors", INK, 28, weight="BOLD")), ("N and D are", a[0]), ("from the cross products", a[1]), ("S lies in the", a[2]), ("so it is zero", callout("S = 0 for a circular orbit", OKAY, 28))), gap=0.42)

    def p_gib_4(self, t):
        self.steps(t, (("", eq(r"\mathbf v_2 = \sqrt{\frac{\mu}{N D}}\left(\frac{\mathbf D\times\mathbf r_2}{r_2} + \mathbf S\right)", size=58, color=AMBER, cap="Velocity at the middle point")), ("The first term is", callout("Perpendicular to the middle position", CYAN, 28, head="First term")), ("the second term adds", callout("Influence of the shape", OKAY, 28, head="Second term"))), gap=0.6)

    def p_gib_5(self, t):
        a, b = state(0, -480)[0], state(0, 0)[0]
        assert round(between(a, b)) == 30 and round(np.linalg.norm(RADAR[1]) * 1e3) == 7594
        tab = self._table(["8 minutes, 30° between the positions", "Value"], [["True speed", "7594 m/s"], ["Error, perfect data", "0"], ["Error, 20 m noise", "0.1 m/s"]], align="lr", size=29, dy=1.0, width=12.4, colors={0: CYAN, 1: OKAY, 2: AMBER}, at=(-6.2, 2.0))
        self.show([tab.head])
        t.at("the method returns", tab.r[0], tab.r[1])
        t.at("With the error of", tab.r[2])
        t.at("the typical velocity error", callout("Point mass, typical value (root mean square)", DIM, 26)(12.4).move_to([0, -2.4, 0]))

    def p_gib_6(self, t):
        tab = self._table(["Order of the positions", "Result"], [["1, 2, 3", "correct"], ["3, 2, 1", "opposite sign"], ["2, 1, 3", "other position, wrong sign"]], align="ll", size=30, dy=1.0, width=12.0, colors={0: OKAY, 1: AMBER, 2: ERR}, at=(-6.0, 2.1))
        self.show([tab.head, tab.r[0]])
        t.at("If the first and the third", tab.r[1])
        t.at("If the first and the second", tab.r[2])
        t.at("A program should", callout("Sort the data by time", CYAN, 28)(12.0).move_to([0, -2.4, 0]))

    def p_gib_7(self, t):
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, .9, 0), size=24) for s, u, c, x in (("Three points", "curvature of the orbit", CYAN, -4.6), ("Gravity", "assumed point mass", ERR, 0), ("Speed", "without any time", OKAY, 4.6))]
        self.show([label("Where does the speed come from?", INK, 28, weight="BOLD").move_to([-6.45, 2.35, 0], aligned_edge=LEFT)])
        t.at("The three points show", b[0])
        t.at("the known gravity", link(b[0], b[1]), b[1], link(b[1], b[2]), b[2])
        t.at("but it assumes that", callout("Gravity must be exactly that of a point mass", AMBER, 28, head="Assumption, see section 4")(12.9).move_to([0, -1.6, 0]))

    def p_gib_8(self, t):
        self.steps(t, (("", callout("Velocity from three positions, vector products only", CYAN, 29)), ("The vectors must be", callout("Coplanar and sorted by time", OKAY, 29)), ("The method is exact", callout("Exact for two-body motion, needs sufficient angles", AMBER, 29))), self.KEY, 0.7)

    # -- 3 Herrick-Gibbs ------------------------------------------------------------------------------------------------------
    def p_hg_1(self, t):
        led = self.ledger(self.TX, callout("A few minutes", CYAN, 28, head="Radar pass, low orbit"), callout("Almost a straight line", AMBER, 28, head="Close points"), callout("Changes the curvature", ERR, 28, head="Small error"), gap=0.6)
        x = np.linspace(-2.6, 2.6, 60)
        f = lambda k, y: VMobject(color=y, stroke_width=4).set_points_smoothly([np.array([-3.3 + a, .5 - k * a * a, 0]) for a in x])                 # noqa: E731
        d = VGroup(*[Dot([-3.3 + a, .5 - .012 * a * a, 0], .11, color=INK) for a in (-.9, 0, .9)])
        self.show([led[0], label("true orbit", CYAN, 24).move_to([-3.3, 1.0, 0]), f(.012, CYAN)])
        t.at("The three points lie", d, led[1])
        t.at("a small measurement error", Dot([-3.3, .22, 0], .11, color=ERR), f(-.36, ERR).shift(DOWN * .28), label("with an error in point 2", ERR, 24).move_to([-3.3, -.35, 0]), led[2])

    def p_hg_2(self, t):
        tab = self._table(["Gibbs, 20 m noise", "Angle", "Velocity error"], [["8 min", "30°", "0.1 m/s"], ["1 min", "3.8°", "6 m/s"], ["15 s", "0.9°", "100 m/s"]], align="lrr", size=30, dy=1.0, width=12.0, colors={0: OKAY, 1: AMBER, 2: ERR}, at=(-6.0, 2.1))
        assert [round(between(state(0, -k)[0], state(0, 0)[0]), 1) for k in (60, 15)] == [3.8, .9]
        self.show([tab.head, tab.r[0]])
        t.at("With positions one minute", tab.r[1])
        t.at("With fifteen seconds", tab.r[2])
        t.at("The equations are still", callout("Exact equations, useless result", ERR, 28)(12.0).move_to([0, -2.4, 0]))

    def p_hg_3(self, t):
        a, b = state(0, -60)[0], state(0, 60)[0]
        d = 1e3 * (np.linalg.norm(b - a) / 120 - np.linalg.norm(RADAR[1]))
        assert round(d, 1) == -5.5, d
        c = np.array([-3.4, -4.2, 0])
        P = [self._on(c, 5.2, x) for x in (65, 90, 115)]
        led = self.ledger(self.TX, eq(r"\frac{\mathbf r_3 - \mathbf r_1}{t_3 - t_1}", size=52, color=AMBER, cap="First idea"), callout("5.5 m/s too small", ERR, 28, head="1 min, perfect data"), callout("The path is curved", CYAN, 28, head="Reason"), gap=0.6)
        self.show([self._orbit(c, 5.2, 55, 125, CYAN, 4), *[Dot(p, .11, color=INK) for p in P], *[label(str(i + 1), INK, 24).next_to(p, UP, .14) for i, p in enumerate(P)]])
        t.at("A first idea is", led[0])
        t.at("the average speed", Line(P[0], P[2], color=AMBER, stroke_width=5))
        t.at("the result is five", led[1])
        t.at("because the real path", led[2])

    def p_hg_4(self, t):
        self.steps(t, (("", callout("Taylor series around the middle position", CYAN, 28, head="Herrick")), ("The series contains higher", callout("Higher derivatives aren't measured", ERR, 28, head="Problem")), ("But the acceleration is", eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r", size=52, color=OKAY, cap="Known acceleration"))), gap=0.6)

    def p_hg_5(self, t):
        e = [eq(s, size=38, color=INK) for s in (r"\mathbf v_2 = -\Delta t_{32}\Big(\tfrac{1}{\Delta t_{21}\Delta t_{31}} + \tfrac{\mu}{12 r_1^3}\Big)\mathbf r_1", r"\qquad + (\Delta t_{32} - \Delta t_{21})\Big(\tfrac{1}{\Delta t_{21}\Delta t_{32}} + \tfrac{\mu}{12 r_2^3}\Big)\mathbf r_2", r"\qquad + \Delta t_{21}\Big(\tfrac{1}{\Delta t_{32}\Delta t_{31}} + \tfrac{\mu}{12 r_3^3}\Big)\mathbf r_3")]
        m = VGroup(*[x(12.4) for x in e]).arrange(DOWN, buff=.18, aligned_edge=LEFT).move_to([-6.2, 1.25, 0], aligned_edge=LEFT)
        m[1].shift(RIGHT * .9)
        m[2].shift(RIGHT * .9)
        self.show([m])
        t.at("The first part contains", callout("Time differences: numerical derivative", CYAN, 28)(12.4).move_to([0, -1.1, 0]))
        t.at("The second part contains", callout("Gravitational parameter: correction of the curvature", AMBER, 28)(12.4).move_to([0, -2.2, 0]))

    def p_hg_6(self, t):
        tab = self._table(["1 min, perfect data", "Velocity error"], [["Numerical derivative only", "5.5 m/s"], ["With the gravity terms", "0.003 m/s"]], align="lr", size=30, dy=1.1, width=12.0, colors={0: ERR, 1: OKAY}, at=(-6.0, 2.0))
        self.show([tab.head])
        t.at("the numerical derivative alone", tab.r[0])
        t.at("With the gravity terms", tab.r[1])
        t.at("The correction uses", callout("Same positions, a few multiplications", CYAN, 28)(12.0).move_to([0, -1.9, 0]))

    def p_hg_7(self, t):
        self.steps(t, (("", callout("Grows quickly with the angle", ERR, 28, head="Error of the series")), ("Vallado calls a separation", callout("3° acceptable, 70° wrong results", AMBER, 28, head="Vallado")), ("In our example with", callout("11 m/s with perfect data", CYAN, 28, head="8 min, 30°"))), gap=0.7)

    def p_hg_8(self, t):
        self.steps(t, (("", callout("Three positions and their times", CYAN, 29)), ("It is a numerical", callout("Numerical derivative with a correction for gravity", AMBER, 29)), ("It works well for", callout("Good for small angles, inaccurate for large ones", OKAY, 29))), self.KEY, 0.7)

    # -- 4 errors and selection -----------------------------------------------------------------------------------------------
    def p_sel_1(self, t):
        x = lambda v: -5.9 + 11.8 * (np.log10(v) + 1) / 3                                                                          # noqa: E731
        ax = VGroup(Line([x(.1), -.2, 0], [x(100), -.2, 0], color=DIM, stroke_width=3), *[VGroup(Line([x(v), -.1, 0], [x(v), -.3, 0], color=DIM, stroke_width=3), label(f"{v:g}°", DIM, 24).move_to([x(v), -.65, 0])) for v in (.1, 1, 5, 100)])
        bar = lambda a, b, c, s, k: VGroup(Rectangle(width=x(b) - x(a), height=.8, color=c, fill_opacity=.25, stroke_width=2).move_to([(x(a) + x(b)) / 2, .4, 0]), label(s, c, k).move_to([(x(a) + x(b)) / 2, .4, 0]))   # noqa: E731
        self.show([label("Angle between the positions (Vallado)", INK, 28, weight="BOLD").move_to([-6.45, 2.2, 0], aligned_edge=LEFT), ax])
        t.at("Below one degree", bar(.1, 1, CYAN, "Herrick-Gibbs", 26))
        t.at("Above five degrees", bar(5, 100, OKAY, "Gibbs", 26))
        t.at("The exact point", bar(1, 5, AMBER, "depends", 24), callout("Depends on the errors of the data, see the lesson", AMBER, 28)(12.4).move_to([0, -2.1, 0]))

    def p_sel_2(self, t):
        tab = self._table(["20 m noise, point mass", "Gibbs", "Herrick-Gibbs"], [["1 min, 3.8°", "6 m/s", "0.4 m/s"], ["8 min, 30°", "0.1 m/s", "11 m/s"]], align="lrr", size=30, dy=1.1, width=12.4, colors={0: CYAN, 1: AMBER}, at=(-6.2, 2.0))
        self.show([tab.head])
        t.at("For one minute", tab.r[0])
        t.at("For eight minutes", tab.r[1])
        t.at("In both cases", callout("Wrong choice: more than ten times the error", ERR, 28)(12.4).move_to([0, -1.9, 0]))

    def p_sel_3(self, t):
        tab = self._table(["Flattening of the Earth, 1 min", "Change of the result"], [["Gibbs, speed from the gravity", "10 m/s"], ["Herrick-Gibbs, speed from the times", "0.03 m/s"]], align="lr", size=29, dy=1.1, width=12.6, colors={0: ERR, 1: OKAY}, at=(-6.3, 1.2))
        self.show([callout("Both methods assume a point mass", CYAN, 28)(12.6).move_to([0, 2.0, 0])])
        t.at("In our example", tab.head, tab.r[0])
        t.at("With Herrick-Gibbs", tab.r[1])

    def p_sel_4(self, t):
        self.steps(t, (("", callout("Gibbs looks almost perfect", CYAN, 28, head="Simulation with a point mass")), ("With real data", callout("Up to 10 m/s, independent of the separation", ERR, 28, head="Real data, low orbit")), ("Always test a method", callout("Test with a realistic simulation", OKAY, 28, head="Rule"))), gap=0.7)

    def p_sel_5(self, t):
        self.steps(t, (("", callout("The time", CYAN, 28, head="Weak point of Herrick-Gibbs")), ("If one time tag", callout("0.1 s in one time tag: 6 m/s", ERR, 28, head="Example, 1 min")), ("The clocks of the", callout("Clocks and time scale of the data", OKAY, 28, head="Check first"))), gap=0.7)

    def p_sel_6(self, t):
        b = [node(s, 3.9, 1.3, c, sub=u, at=(x, 1.2, 0), size=24) for s, u, c, x in (("0.4 m/s", "velocity error", CYAN, -4.2), ("60 km", "position error after one day", AMBER, 3.6))]
        self.show([b[0]])
        t.at("becomes a position error", link(b[0], b[1]), b[1])
        t.at("This is sufficient to", callout("Sufficient to find the satellite again", OKAY, 28)(12.4).move_to([0, -.8, 0]))
        t.at("but not for collision", callout("Not sufficient for collision warnings", ERR, 28)(12.4).move_to([0, -2.0, 0]))

    def p_sel_7(self, t):
        self.steps(t, (("", callout("Small angles: Herrick-Gibbs, large angles: Gibbs", CYAN, 29)), ("Besides the measurement error", callout("Consider the flattening and the time tags", ERR, 29)), ("Calculate the expected position", callout("Calculate the error at the next observation", OKAY, 29))), self.KEY, 0.7)

    # -- 5 directions ---------------------------------------------------------------------------------------------------------
    def p_look_1(self, t):
        c, s, q = np.array([-4.6, -1.6, 0]), np.array([-3.75, -.1, 0]), np.array([-1.6, 1.7, 0])
        led = self.ledger(self.TX, callout("Right ascension, declination", CYAN, 28, head="Two angles"), callout("From the observer", AMBER, 28, head="Topocentric"), callout("Large difference to geocentric", ERR, 28, head="Low satellite"), gap=0.55)
        self.show([self._earth(c, 1.72), Dot(s, .11, color=AMBER), Dot(q, .12, color=INK), label("satellite", INK, 24).next_to(q, UP, .14), led[0]])
        t.at("They are measured from", Line(s, q, color=AMBER, stroke_width=5), label("observer", AMBER, 24).next_to(s, LEFT, .16), led[1])
        t.at("the difference to geocentric", Line(c, q, color=DIM, stroke_width=4), Dot(c, .08, color=DIM), led[2])

    def p_look_2(self, t):
        self.steps(t, (("", eq(r"\hat{\mathbf L} = \begin{bmatrix}\cos\delta\cos\alpha\\ \cos\delta\sin\alpha\\ \sin\delta\end{bmatrix}", size=48, color=AMBER, cap="Line of sight, α right ascension, δ declination")), ("It isn't a position", callout("Unit vector, not a position", ERR, 28)), ("This unknown distance is", callout("Unknown distance along the line", CYAN, 28, head="Slant range ρ"))), gap=0.55)

    def p_look_3(self, t):
        c, s, q = np.array([-4.6, -1.6, 0]), np.array([-3.75, -.1, 0]), np.array([-1.6, 1.7, 0])
        led = self.ledger(self.TX, eq(r"\mathbf r = \mathbf R + \rho\,\hat{\mathbf L}", size=54, color=INK, cap="Position of the satellite"), callout("Known", OKAY, 28, head="R: telescope"), callout("Only ρ is unknown", AMBER, 28, head="ρ L: line of sight"), gap=0.6)
        self.show([self._earth(c, 1.72), Dot(c, .08, color=INK), Dot(q, .12, color=INK), led[0]])
        t.at("The first one is", arrow2(c, s, OKAY, 6), MathTex(r"\mathbf R", font_size=40, color=OKAY).move_to((c + s) / 2 + LEFT * .4), led[1])
        t.at("The second one is", arrow2(s, q, AMBER, 6), MathTex(r"\rho\,\hat{\mathbf L}", font_size=40, color=AMBER).move_to((s + q) / 2 + UP * .45 + LEFT * .3), led[2])
        t.at("In this equation", arrow2(c, q, INK, 5), MathTex(r"\mathbf r", font_size=40, color=INK).move_to((c + q) / 2 + DOWN * .35 + RIGHT * .2))

    def p_look_4(self, t):
        d = np.linalg.norm(tele(180) - tele(0))
        assert round(d) == 74, d
        self.steps(t, (("", callout("One inertial system for all vectors", CYAN, 28, head="Coordinate system")), ("The telescope is fixed", callout("Moves with the rotation of the Earth", AMBER, 28, head="Telescope")), ("it moves by seventy-four", callout("74 km in 3 minutes, latitude 28°", ERR, 28, head="Example"))), gap=0.7)

    def p_look_5(self, t):
        alt, arc = np.linalg.norm(BODY[0]) - RE, between(state(1, -180)[0], state(1, 180)[0])
        assert round(alt, -1) == 1310 and round(arc) == 19, (alt, arc)
        tab = self._table(["Rocket body", "Value"], [["Altitude", "1300 km"], ["Images", "3, every 3 min"], ["Arc of the orbit", "19°"], ["Error of a direction", "2 arcseconds"]], align="lr", size=29, dy=.95, width=12.0, colors={0: CYAN, 1: CYAN, 2: OKAY, 3: AMBER}, at=(-6.0, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("takes three images", tab.r[1])
        t.at("During these six minutes", tab.r[2])
        t.at("The errors of the", tab.r[3])

    def p_look_6(self, t):
        self.steps(t, (("", callout("3 × 2 angles = 6 values", CYAN, 28, head="Known")), ("The unknowns are", callout("3 slant ranges + 3 velocity components = 6", AMBER, 28, head="Unknown")), ("The problem has a", callout("Solvable, but not linear", ERR, 28, head="Equations")), ("the most famous one", callout("Method of Gauss", OKAY, 28))), gap=0.42)

    def p_look_7(self, t):
        self.steps(t, (("", callout("Line of sight without a distance", CYAN, 29)), ("The position of the satellite", callout("Position = telescope + slant range · line of sight", AMBER, 29)), ("Three observations are", callout("Three observations, telescope position for each time", OKAY, 29))), self.KEY, 0.7)

    # -- 6 geometry of Gauss --------------------------------------------------------------------------------------------------
    def p_gau_1(self, t):
        self.steps(t, (("", callout("Minor planet Ceres", CYAN, 28, head="Gauss")), ("Giuseppe Piazzi had", callout("Observed along 9° of its orbit, then hidden by the Sun", AMBER, 28, head="Piazzi, 1801")), ("it was found again", callout("Found again at the end of the year", OKAY, 28, head="Prediction"))), gap=0.7)

    def p_gau_2(self, t):
        c, P, g = self._three()
        led = self.ledger(self.TX, callout("Contains all three", CYAN, 28, head="Orbital plane"), eq(r"\mathbf r_2 = c_1\mathbf r_1 + c_3\mathbf r_3", size=48, color=AMBER, cap="Combination"), callout("Known weights: nearly solved", OKAY, 28), gap=0.65)
        self.show([g, self._orbit(c, 3.7, 32, 150, CYAN, 4, .1), led[0]])
        k = np.linalg.solve(np.column_stack([(P[0] - c)[:2], (P[2] - c)[:2]]), (P[1] - c)[:2])
        a = c + k[0] * (P[0] - c)
        t.at("the middle position can", arrow2(c, a, AMBER, 6), arrow2(a, P[1], OKAY, 6), led[1])
        t.at("If they were known", led[2])

    def p_gau_3(self, t):
        a, b, r = state(1, -180)[0], state(1, 180)[0], BODY[0]
        k = np.linalg.lstsq(np.column_stack([a, b]), r, rcond=None)[0]
        assert np.allclose(k, .507, atol=5e-4), k
        self.steps(t, (("", eq(r"\mathbf r_i = f_i\,\mathbf r_2 + g_i\,\mathbf v_2", size=50, color=CYAN, cap="First and third position")), ("From this follow", eq(r"c_1 = \frac{g_3}{f_1 g_3 - f_3 g_1},\quad c_3 = \frac{-g_1}{f_1 g_3 - f_3 g_1}", size=48, color=AMBER, cap="Weights")), ("In our example", callout("Uniform motion: 0.5, example: 0.507", OKAY, 28))), gap=0.6)

    def p_gau_4(self, t):
        self.steps(t, (("", eq(r"c_1(\mathbf R_1 + \rho_1\hat{\mathbf L}_1) - (\mathbf R_2 + \rho_2\hat{\mathbf L}_2) + c_3(\mathbf R_3 + \rho_3\hat{\mathbf L}_3) = 0", size=44, color=AMBER, cap="Vector equation")), ("contains the three slant", callout("3 equations for 3 slant ranges", CYAN, 28, head="Three components")), ("it is a linear", callout("Linear, if the weights are known", OKAY, 28, head="System")), ("You solve it on", callout("Your own work: scalar products", AMBER, 28))), gap=0.5)

    def p_gau_5(self, t):
        L = [sight(k)[0] for k in (-180, 0, 180)]
        n = np.cross(L[0], L[2])
        w = abs(np.degrees(np.arcsin(L[1] @ n / np.linalg.norm(n))))
        assert round(w, 1) == .8, w
        self.steps(t, (("", callout("Lines of sight not in one plane", CYAN, 28, head="Condition")), ("the middle one is only", callout("Middle line 0.8° away from the plane", AMBER, 28, head="Example")), ("This small angle carries", callout("Complete information about the distance", OKAY, 28, head="Small angle")), ("so the method reacts", callout("Sensitive to measurement errors", ERR, 28))), gap=0.42)

    def p_gau_6(self, t):
        self.steps(t, (("", bullet("Orbit is curved by gravity", size=28)), ("and the telescope moves", bullet("Telescope moves with the Earth", size=28)), ("If the observer were", callout("All lines of sight in the orbital plane, no distance", ERR, 28, head="Observer at the centre of the Earth")), ("The method needs", callout("The method needs the offset of the observer", OKAY, 28))), gap=0.6)

    def p_gau_7(self, t):
        self.steps(t, (("", callout("Three positions of an orbit lie in one plane", CYAN, 29)), ("With known weights", callout("Known weights: ranges from a linear system", OKAY, 29)), ("The weights depend on", callout("Weights depend on the unknown motion", ERR, 29))), self.KEY, 0.7)

    # -- 7 iteration ----------------------------------------------------------------------------------------------------------
    def p_iter_1(self, t):
        self.steps(t, (("", callout("Series of the Lagrange coefficients", CYAN, 28, head="First approximation")), ("This series contains only", callout("Time differences, distance r₂", AMBER, 28, head="Content")), ("The velocity doesn't", callout("Velocity doesn't appear: fewer unknowns", OKAY, 28))), gap=0.7)

    def _curves(self):
        L, rho = sight(0)
        R = tele(0)
        y = np.linspace(1000, 2200, 80)
        r = np.array([np.linalg.norm(R + v * L) for v in y])
        P = Plot(self.FIG, (7.2, 8.2), (1, 2.2), "Distance from the Earth's centre, 1000 km", "Slant range, 1000 km", [7.2, 7.4, 7.6, 7.8, 8.0, 8.2], [1, 1.4, 1.8, 2.2])
        q = np.linspace(7200, 8200, 80)
        m = A1 + B1 / q ** 3
        root = np.interp(0, (np.interp(q, r, y) - m), q)
        assert round(root) == 7678 and 10 < np.linalg.norm(BODY[0]) - root < 11, root
        return P, P.line(q / 1e3, m / 1e3, AMBER, 5), P.line(r / 1e3, y / 1e3, CYAN, 5), P.dots([root / 1e3], [(A1 + B1 / root ** 3) / 1e3], OKAY, .13)

    def p_iter_2(self, t):
        P, a, b, d = self._curves()
        led = self.ledger(self.TX, callout("Contains the gravity", AMBER, 28, head="Motion"), callout("Triangle", CYAN, 28, head="Geometry"), callout("Intersection", OKAY, 28, head="Solution"), gap=0.6)
        self.show([P])
        t.at("The first one comes", a, led[0])
        t.at("The second one is", b, led[1])
        t.at("the solution is their", d, led[2])

    def p_iter_3(self, t):
        self.steps(t, (("", callout("Only the powers 8, 6, 3 and 0", CYAN, 28, head="Polynomial of degree eight in r₂")), ("only real positive values", callout("Real and positive", AMBER, 28, head="Possible roots")), ("For our rocket body", callout("7678 km, true value 7688 km", OKAY, 28, head="Rocket body: one root"))), gap=0.7)

    def p_iter_4(self, t):
        tab = self._table(["Inclined geosynchronous orbit", "Positive root"], [["First", "24 500 km"], ["Second", "41 800 km"], ["Third", "45 900 km"]], align="lr", size=30, dy=.95, width=12.0, colors={0: CYAN, 1: OKAY, 2: AMBER}, at=(-6.0, 2.1))
        self.show([tab.head])
        t.at("we found three positive", *tab.r)
        t.at("How you choose between", callout("Question of the lesson: which one?", AMBER, 28)(12.0).move_to([0, -2.3, 0]))

    def p_iter_5(self, t):
        rho = sight(0)[1]
        assert round(rho) == 1622 and round(PASS[0]) == -13, (rho, PASS[0])
        tab = self._table(["First estimate", "Error"], [["Middle slant range, 1622 km", "13 km"], ["Velocity", "54 m/s"]], align="lr", size=30, dy=1.1, width=12.0, colors={0: CYAN, 1: AMBER}, at=(-6.0, 2.0))
        self.show([callout("Useful already", OKAY, 28, head="First estimate")(12.0).move_to([0, -1.9, 0])])
        t.at("the middle slant range", tab.head, tab.r[0])
        t.at("the velocity an error", tab.r[1])

    def p_iter_6(self, t):
        b = [node(s, 3.7, 1.25, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("Position, velocity", "middle time", CYAN, -4.3, 1.2), ("Exact f and g", "universal variable", AMBER, 1.0, 1.2), ("Better weights", None, OKAY, 1.0, -1.4), ("Better ranges", None, OKAY, -4.3, -1.4))]
        self.show([callout("Truncated series", ERR, 27, head="Error")(3.1).move_to([5.1, 1.2, 0]), b[0]])
        t.at("so the exact Lagrange", link(b[0], b[1]), b[1])
        t.at("They give better weights", link(b[1], b[2]), b[2])
        t.at("and these give better", link(b[2], b[3]), b[3])
        t.at("This loop is repeated", link(b[3], b[0]))

    def p_iter_7(self, t):
        q = np.array(PASS[1:7]) / np.array(PASS[:6])
        assert np.allclose(q, -.56, atol=.01), q
        n = len(PASS)
        P = Plot(self.FIG, (0, n - 1), (-14, 8), "Pass", "Error of the slant range, km", [0, 2, 4, 6, 8, 10, 12], [-12, -8, -4, 0, 4, 8])
        led = self.ledger(self.TX, callout("Changes sign, 56 % left", CYAN, 28, head="Each pass"), callout("After 35 passes", OKAY, 28, head="Constant ranges"), callout("Diverged in our test", ERR, 28, head="Very eccentric orbit"), gap=0.6)
        self.show([P, P.line([0, n - 1], [0, 0], DIM, 3), P.line(range(n), PASS, CYAN, 4), P.dots(range(n), PASS, CYAN, .09)])
        t.at("each pass reduces it", led[0])
        t.at("After thirty-five passes", led[1])
        t.at("For a very eccentric", led[2])

    def p_iter_8(self, t):
        tab = self._table(["Angle between the observations", "Method of Gauss (Vallado)"], [["Below 10°", "very good"], ["Below 60°", "works best"], ["Arc over several days", "other method, double-r iteration"]], align="ll", size=28, dy=1.0, width=12.7, colors={0: OKAY, 1: CYAN, 2: AMBER}, at=(-6.35, 1.9))
        self.show([tab.head])
        t.at("the method works best", tab.r[1])
        t.at("very well below ten", tab.r[0])
        t.at("For arcs over several", tab.r[2])

    def p_iter_9(self, t):
        self.steps(t, (("", callout("Series, polynomial of degree eight, positive root", CYAN, 29)), ("An iteration with exact", callout("Iteration removes the error of the series", OKAY, 29)), ("Limit the number of", callout("Limit the passes, check the convergence", ERR, 29))), self.KEY, 0.7)

    # -- 8 quality ------------------------------------------------------------------------------------------------------------
    def p_qual_1(self, t):
        self.steps(t, (("", callout("Directions from the orbit against the measurements", CYAN, 28, head="Comparison")), ("They agree perfectly", callout("Perfect, even if the measurements are wrong", ERR, 28, head="Agreement")), ("Six numbers determine", callout("6 numbers, 6 unknowns: no redundancy", AMBER, 28, head="Reason"))), gap=0.7)

    def p_qual_2(self, t):
        self.steps(t, (("", callout("Needs a fourth observation", CYAN, 28, head="Real test")), ("the typical deviation is", callout("About 35 arcseconds, 6 minutes later", OKAY, 28, head="Example, errors of 2 arcseconds")), ("A much larger deviation", callout("Wrong root, wrong assignment, outlier", ERR, 28, head="Much larger deviation"))), gap=0.7)

    def p_qual_3(self, t):
        tab = self._table(["Time between the images", "Position error", "Velocity error"], [["3 min", "0.9 km", "4 m/s"], ["1 min", "8 km", "35 m/s"]], align="lrr", size=30, dy=1.1, width=12.5, colors={0: OKAY, 1: ERR}, at=(-6.25, 2.0))
        self.show([tab.head])
        t.at("With images three minutes", tab.r[0])
        t.at("With one minute", tab.r[1])
        t.at("A longer arc is", callout("A longer arc is worth more than a better camera", CYAN, 28)(12.5).move_to([0, -1.9, 0]))

    def p_qual_4(self, t):
        tab = self._table(["Length of the arc", "Error after one revolution"], [["6 min", "100 km"], ["2 min", "850 km"]], align="lr", size=30, dy=1.1, width=12.0, colors={0: OKAY, 1: ERR}, at=(-6.0, 2.0))
        self.show([tab.head])
        t.at("For the arc of six", tab.r[0])
        t.at("For the arc of two", tab.r[1])
        t.at("In the second case", callout("Object probably not found again", ERR, 28, head="Small field of view")(12.0).move_to([0, -1.9, 0]))

    def p_qual_5(self, t):
        self.steps(t, (("", label("Simple checks", CYAN, 28, weight="BOLD")), ("The slant range must", bullet("Slant range positive", size=28)), ("the lowest point of", bullet("Lowest point above the surface", size=28)), ("Compare the semi-major axis", bullet("Semi-major axis, inclination as expected", size=28)), ("Reject the result", callout("Check fails: reject automatically", ERR, 28))), gap=0.55)

    def p_qual_6(self, t):
        self.steps(t, (("", callout("All observations, complete force model", CYAN, 28, head="Least squares")), ("If several triples", callout("Several initial orbits, common time", OKAY, 28, head="Several triples")), ("Large differences indicate", callout("Large differences: outliers", ERR, 28, head="Comparison"))), gap=0.7)

    def p_qual_7(self, t):
        q = (("Collect, assign", CYAN, -4.6, 1.2), ("Select the method", CYAN, 0, 1.2), ("Initial orbit, checks", AMBER, 4.6, 1.2), ("Precise orbit", OKAY, 4.6, -1.2), ("Predict the pass", OKAY, 0, -1.2), ("Observe again", OKAY, -4.6, -1.2))
        b = [node(s, 3.7, 1.15, c, at=(x, y, 0), size=24) for s, c, x, y in q]
        self.show([label("Process for an unknown object", INK, 28, weight="BOLD").move_to([-6.45, 2.4, 0], aligned_edge=LEFT)])
        t.at("Collect the observations", b[0])
        t.at("Select the method", link(b[0], b[1]), b[1])
        t.at("Calculate the initial orbit", link(b[1], b[2]), b[2])
        t.at("determine the precise", link(b[2], b[3]), b[3])
        t.at("Then predict the", link(b[3], b[4]), b[4], link(b[4], b[5]), b[5], link(b[5], b[0]))

    def p_qual_8(self, t):
        self.steps(t, (("", callout("Three observations can't confirm the orbit", ERR, 29)), ("Use an additional observation", callout("Additional observation as a test", CYAN, 29)), ("The initial orbit is", callout("Starting value, never the final product", AMBER, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Geometry, for large angles", CYAN, 28, head="Gibbs")), ("the Herrick-Gibbs method", callout("Taylor series and times, for small angles", OKAY, 28, head="Herrick-Gibbs"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Slant ranges from three directions", CYAN, 28, head="Gauss")), ("It uses the common", bullet("Common plane of the positions", size=28)), ("a polynomial of degree", bullet("Polynomial of degree eight", size=28)), ("an iteration with", bullet("Iteration with the exact Lagrange coefficients", size=28))), gap=0.6)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Arc length, noise, time tags, neglected forces", AMBER, 28, head="Accuracy")), ("The result fits its", callout("Always perfect", ERR, 28, head="Fit of its own three observations")), ("so test it with", callout("Additional observation", OKAY, 28, head="Test"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Line of sight and three methods", CYAN, 28, head="Lesson")), ("you compare Gibbs", bullet("Gibbs and Herrick-Gibbs with noisy data", size=28)), ("The next lecture uses", callout("Least squares and covariance", OKAY, 28, head="Lecture 8.4: Batch orbit determination"))), gap=0.7)
