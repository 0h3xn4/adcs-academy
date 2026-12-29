"""m04.L1 Cowell's method and the J2 acceleration: the pictures (script: L1_cowell_and_j2.script.md).

The components of the J2 acceleration are a derivation of the course, so the pictures use the numerical gradient of the potential."""

from functools import lru_cache

from scipy.integrate import solve_ivp

from manim import Ellipse

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
MU, RE, J2 = 3.986004418e14, 6378137.0, 1.08262668e-3
A = RE + 550e3                                                             # low orbit of the examples
G = MU / A ** 2
T = 2 * np.pi * np.sqrt(A ** 3 / MU)
DAY = 86400.0
CC, CJ = CYAN, AMBER                                                       # point mass, J2


def u_j2(r):
    d = np.sqrt(r @ r)
    return -MU / d * J2 * (RE / d) ** 2 * 0.5 * (3 * (r[2] / d) ** 2 - 1)


def gradient(u, r, h=20.0):
    return np.array([(u(r + h * e) - u(r - h * e)) / (2 * h) for e in np.eye(3)])


def rate(t, x, flat=True):
    r = x[:3]
    return np.concatenate([x[3:], -MU / np.sqrt(r @ r) ** 3 * r + (gradient(u_j2, r) if flat else 0)])


def start(a, e, i, raan, argp):
    """State at the periapsis."""
    w = np.array([np.sin(i) * np.sin(raan), -np.sin(i) * np.cos(raan), np.cos(i)])
    n = np.array([np.cos(raan), np.sin(raan), 0.0])
    m = np.cross(w, n)
    p, q = np.cos(argp) * n + np.sin(argp) * m, -np.sin(argp) * n + np.cos(argp) * m
    return np.concatenate([a * (1 - e) * p, np.sqrt(MU / a * (1 + e) / (1 - e)) * q])


LOW = start(A, 1e-3, 97.6 * D, 30 * D, 40 * D)
COM = start(26560e3, 0.72, 63.4 * D, 40 * D, 270 * D)
TC = 2 * np.pi * np.sqrt(26560e3 ** 3 / MU)


@lru_cache(None)
def exact():
    return solve_ivp(rate, (0, DAY), LOW, method="DOP853", rtol=1e-11, atol=1e-5, dense_output=True).sol


@lru_cache(None)
def fixed(h):
    """Error after one day of the classical Runge-Kutta method with the step h."""
    x = LOW.copy()
    for _ in range(int(round(DAY / h))):
        a = rate(0, x)
        b = rate(0, x + h / 2 * a)
        c = rate(0, x + h / 2 * b)
        x = x + h / 6 * (a + 2 * b + 2 * c + rate(0, x + h * c))
    return float(np.linalg.norm(x[:3] - exact()(DAY)[:3]))


@lru_cache(None)
def controlled():
    s = solve_ivp(rate, (-TC / 2, TC / 2), solve_ivp(rate, (0, -TC / 2), COM, method="DOP853", rtol=1e-11, atol=1e-5).y[:, -1], method="DOP853", rtol=1e-10, atol=1e-4)
    return s.t, np.linalg.norm(s.y[:3], axis=0)


@lru_cache(None)
def default():
    s = solve_ivp(rate, (0, 4 * T), LOW, dense_output=True)
    t = np.linspace(0, 200 * 60, 401)
    return t / 60, np.linalg.norm(s.sol(t)[:3], axis=0) / 1e3 - RE / 1e3


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)
    O = (-3.3, -0.3)

    # -- the flattened Earth ----------------------------------------------------------------------------------------------
    def _bulge(self, a=1.45, f=0.22, o=None):
        o = np.array([*(o or self.O), 0.0])
        g = VGroup(Ellipse(width=2 * a, height=2 * a * (1 - f), stroke_color="#3d6f9e", stroke_width=4, fill_color="#12304d", fill_opacity=1).move_to(o))
        g.add(Line(o + a * LEFT, o + a * RIGHT, color="#3d6f9e", stroke_width=3))
        g.o, g.a, g.b = o, a, a * (1 - f)
        g.axis = VGroup(DashedLine(o + (g.b + 1.35) * DOWN, o + (g.b + 1.35) * UP, color=DIM, stroke_width=3), MathTex(r"\hat{\mathbf z}", font_size=34, color=DIM).move_to(o + (g.b + 1.3) * UP + 0.3 * RIGHT))
        return g

    # -- introduction -------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 4   Perturbations and special orbits   |   Lecture 1", CYAN, 24), para("Cowell's method and the J2 acceleration", 6.8, 42, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.6, 0], aligned_edge=LEFT)
        q = eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r + \mathbf a_{\text{pert}}", size=54, color=AMBER)(6.6).move_to([CX0, -1.3, 0], aligned_edge=LEFT)
        g = self._bulge(1.5, 0.22, (3.9, -0.4))
        orb = Ellipse(width=5.0, height=1.5, color=AMBER, stroke_width=4).rotate(35 * D).move_to(g.o)
        self.show([head, g, g.axis, orb])
        t.at("because the Earth isn't", q)

    def p_open_2(self, t):
        d = np.linalg.norm(exact()(DAY)[:3] - solve_ivp(rate, (0, DAY), LOW, args=(False,), method="DOP853", rtol=1e-11, atol=1e-5).y[:3, -1]) / 1e3
        assert 600 < d < 650
        self.steps(t, (("", callout("Two-body prediction, altitude 550 km", CYAN, 29, head="Result of module 3")), ("more than six hundred", callout("More than 600 km", ERR, 34, head="Position error after one day")), ("neither the pointing", bullet("Antenna pointing, image planning: not possible", size=28))), gap=0.6)

    def p_open_3(self, t):
        a = node("Numerical\npropagator", 3.4, 1.6, AMBER, at=(-4.4, 0.3, 0), size=28)
        b = node("Analytical models\nLectures 4.2 to 4.4", 4.4, 1.2, CYAN, at=(3.6, 1.5, 0), size=26)
        c = node("Simulation of the\nattitude control", 4.4, 1.2, CYAN, at=(3.6, -0.9, 0), size=26)
        self.show([a])
        t.at("Analytical models of", link(a, b, "reference"), b)
        t.at("the simulation of the attitude", link(a, c, "environment"), c)
        t.at("Its own errors", callout("Own errors known and smaller than the effects", ERR, 28)(11.0).move_to([0, -2.6, 0]))

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Model", CYAN, 27, weight="BOLD"), bullet("Point mass and J2"), bullet("Rotation axis fixed in space"), bullet("No other forces"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Not in this lecture", CYAN, 27, weight="BOLD"), bullet("Drag (lecture 4.3)"), bullet("Components of the acceleration (your derivation)"))
        self.show([a[0], a[1]])
        t.at("The rotation axis", a[2])
        t.at("other forces are", a[3])
        t.at("Drag follows in", b[0], b[1])
        t.at("The components of", b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We compare the", "we formulate the", "its numerical integration", "the control of the error", "the gravitational potential", "the J two term", "the reference frame", "the quantities that are"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("name the dominant", bullet("Name the dominant perturbations for an orbit", size=28)), ("write the equation", bullet("Write the equation of motion with perturbations", size=28)), ("select and control", bullet("Select and control a numerical integrator", size=28)), ("derive the J two", bullet("Derive the J2 acceleration from its potential", size=28)), ("verify a propagator", bullet("Verify a propagator without a reference solution", size=28))), self.WIDE, 0.42)

    # -- 1 perturbations ------------------------------------------------------------------------------------------------------
    def p_pert_1(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.8, 1.9), bullet("Shape of the Earth", size=29), bullet("Atmosphere", size=29), bullet("Sun and Moon", size=29), gap=0.5)
        b = self.ledger((R_[0], R_[1], -2.8, 1.9), bullet("Solar radiation pressure", size=29), bullet("Thrust", size=29), bullet("Tides, relativistic effects", DIM, 29), gap=0.5)
        self.show([])
        for s, m in zip(("the shape of the Earth", "the atmosphere", "the attraction of the Sun", "the pressure of the", "the thrust of", "Tides and relativistic"), [*a, *b]):
            t.at(s, m)

    def _sizes(self):
        mm, dm, ms, ds = 4.9028e12, 3.844e8, 1.32712e20, 1.495979e11
        rng = np.random.default_rng(1).normal(size=(3000, 3))
        n = A * rng / np.linalg.norm(rng, axis=1)[:, None]
        k22, j3 = np.hypot(1.57446e-6, 9.038e-7), 2.5327e-6

        def higher(r):
            d, x = np.sqrt(r @ r), r[2] / np.sqrt(r @ r)
            return MU / d * (3 * (RE / d) ** 2 * (r[0] ** 2 - r[1] ** 2) / d ** 2 * k22 + j3 * (RE / d) ** 3 * (5 * x ** 3 - 3 * x) / 2)
        rho = 6.967e-13 * np.exp(-50 / 63.822)
        big = [max(np.linalg.norm(gradient(u, x)) for x in n) / G for u in (u_j2, higher)]
        return big + [rho * MU / A / 2 * 2.2 * 0.01 / G, 2 * mm * A / dm ** 3 / G, 2 * ms * A / ds ** 3 / G, 4.56e-6 * 1.5 * 0.01 / G]

    def p_pert_2(self, t):
        self.sz = s = self._sizes()
        assert 0.0026 < s[0] < 0.0029 and 1e-5 < s[1] < 3e-5 and round(s[2] * 1e8, 1) == 2.4 and round(s[3] * 1e7, 1) == 1.4 and s[4] < 1e-7 and s[5] < 1e-8
        nm = ("J2", "Other gravity terms", "Drag", "Moon", "Sun", "Solar pressure")
        x0, x1 = -2.7, 6.3
        X = lambda v: x0 + (np.log10(v) + 9) / 7 * (x1 - x0)                                      # noqa: E731
        ax = VGroup(*[Line([X(10.0 ** k), -2.35, 0], [X(10.0 ** k), 1.95, 0], color=FAINT, stroke_width=2) for k in range(-9, -1)],
                    *[MathTex(rf"10^{{{k}}}", font_size=30, color=DIM).move_to([X(10.0 ** k), -2.7, 0]) for k in range(-9, -1)],
                    label("Largest acceleration at 550 km relative to the central attraction", DIM, 22).move_to([x0, 2.35, 0], aligned_edge=LEFT))
        self.pb = []
        for i, (n, v) in enumerate(zip(nm, s)):
            y = 1.55 - 0.69 * i
            c = (AMBER, CYAN, ERR, GREYN, GREYN, GREYN)[i]
            self.pb.append(VGroup(label(n, INK, 25).move_to([-6.6, y, 0], aligned_edge=LEFT), Rectangle(width=X(v) - x0, height=0.38, stroke_width=0, fill_color=c, fill_opacity=0.85).move_to([x0, y, 0], aligned_edge=LEFT)))
        self.show([ax])
        t.at("The flattening is about", self.pb[0])
        t.at("The next terms of", self.pb[1])

    def p_pert_3(self, t):
        assert self.sz[0] > 100 * self.sz[1]
        t.at("Drag is then about", self.pb[2])
        assert round(self.sz[4] / self.sz[2]) == 3 and round(self.sz[3] / self.sz[2]) == 6 and self.sz[5] < self.sz[2]
        t.at("The attraction of the Sun", self.pb[4])
        t.at("the attraction of the Moon", self.pb[3])
        t.at("The solar pressure is", self.pb[5])
        t.at("The flattening is more", label("J2: > 100 × all others", AMBER, 22).move_to([2.9, 0.86, 0], aligned_edge=LEFT))

    def p_pert_4(self, t):
        tab = Table(["Region", "Order of the perturbations"], [["Low orbit", "Flattening, drag"], ["Shortly before re-entry", "Drag, flattening"], ["Geostationary orbit", "Flattening, Moon, Sun"], ["Farther out", "Moon and Sun, flattening"]], align="ll", size=28, dy=1.05, width=13.0, colors={0: CYAN, 1: ERR, 2: AMBER, 3: AMBER}).move_to([-6.5, 2.0, 0], aligned_edge=UP + LEFT)
        geo, moon = 42164e3, 4.9028e12 * (1 / (384400e3 - 42164e3) ** 2 - 1 / 384400e3 ** 2)
        assert 0.95 < moon / (1.5 * J2 * MU * RE ** 2 / geo ** 4) < 1.1
        self.show([tab.head])
        t.at("In a low orbit drag", tab.r[0])
        t.at("shortly before re-entry", tab.r[1])
        t.at("In the geostationary orbit", tab.r[2])
        t.at("still farther out", tab.r[3])

    def p_pert_5(self, t):
        x = np.linspace(0, 6, 400)
        p = Plot(self.FIG, (0, 6), (-3, 3), "Revolutions", "Change of an element, principle", [0, 1, 2, 3, 4, 5, 6], [])
        led = self.ledger(self.TXT, callout("Always against the motion: accumulates", ERR, head="Drag"), callout("Can cancel over one revolution", CYAN, head="Periodic acceleration"), callout("Decided by drag", AMBER, head="Lifetime of the orbit"), gap=0.6)
        self.show([p])
        t.at("Drag always acts", p.line(x, -0.45 * x, ERR, 5), led[0])
        t.at("A periodic acceleration", p.line(x, 1.6 * np.sin(2 * np.pi * x), CYAN, 5), led[1])
        t.at("Drag therefore decides", led[2])

    def p_pert_6(self, t):
        tab = Table(["", "Analytical", "Numerical"], [["Result", "Formulas for the elements", "States at discrete times"], ["Advantage", "Fast, shows the structure", "General, accurate"], ["Limit", "Simplified forces", "One set of initial conditions"]], align="lll", size=26, dy=1.05, width=13.3).move_to([-6.65, 1.8, 0], aligned_edge=UP + LEFT)
        self.show([tab.head[0], tab.head[-1], *[tab.r[i][0] for i in range(3)], *[m for i in range(3) for m in tab.r[i][3:]]])
        t.at("Analytical methods give", tab.head[1], tab.r[0][1])
        t.at("They are fast", tab.r[1][1], tab.r[2][1])
        t.at("Numerical methods integrate", tab.head[2], tab.r[0][2])
        t.at("They are general", tab.r[1][2], tab.r[2][2])

    def p_pert_7(self, t):
        self.steps(t, (("", callout("Largest perturbation in a low orbit", AMBER, 30, head="Flattening")), ("Drag is much smaller", callout("Much smaller, but accumulates", ERR, 30, head="Drag"))), self.KEY, 0.9)

    # -- 2 Cowell --------------------------------------------------------------------------------------------------------------------
    def p_cow_1(self, t):
        self.steps(t, (("", eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r + \mathbf a_{J_2} + \mathbf a_{\text{drag}} + \ldots", size=62, color=AMBER, cap="Cowell's formulation")), ("The equation is written", bullet("Inertial frame, Cartesian coordinates", size=29)), ("Each perturbation is", bullet("One additional term for each perturbation", size=29))), gap=0.8)

    def p_cow_2(self, t):
        self.steps(t, (("", eq(r"\mathbf x = \begin{bmatrix} \mathbf r \\ \mathbf v \end{bmatrix}", size=56, cap="State, 6 components")), ("The derivative of the position", eq(r"\dot{\mathbf x} = \begin{bmatrix} \mathbf v \\ -\mu\,\mathbf r/r^3 + \sum \mathbf a_k \end{bmatrix}", size=56, color=AMBER, cap="System of first order"))), gap=0.9)

    def p_cow_3(self, t):
        a = node("Derivative\nof the state", 3.0, 1.5, AMBER, at=(-4.8, 0.2, 0), size=27)
        f = [node(s, 3.4, 0.85, c, at=(0.6, y, 0), size=26) for s, c, y in (("Point mass", CYAN, 1.8), ("J2", CYAN, 0.75), ("Drag", CYAN, -0.3), ("Sun, Moon, …", GREYN, -1.35))]
        self.show([a])
        t.at("It calls one function", *[link(a, x) for x in f], *f)
        t.at("Every force model has", callout(MathTex(r"(t,\ \mathbf r,\ \mathbf v) \ \to\ \mathbf a", font_size=38, color=INK), OKAY, head="Interface")(3.5).move_to([4.95, 0.8, 0]))
        t.at("A configuration decides", callout("Configuration: active models", CYAN, 28)(9.0).move_to([0, -2.6, 0]))

    def p_cow_4(self, t):
        self.steps(t, (("", callout("Inertial frame", CYAN, 29, head="Integration")), ("A detailed gravity model", callout("Position in the Earth-fixed frame, acceleration transformed back", AMBER, 29, head="Detailed gravity model")), ("For the J two term", callout("No transformation (section 7)", OKAY, 29, head="J2 alone"))), gap=0.6)

    def p_cow_5(self, t):
        tab = Table(["Formulation", "Integrated quantity"], [["Cowell", "Position and velocity"], ["Encke", "Deviation from a two-body orbit"], ["Variation of parameters", "Orbital elements"]], align="ll", size=29, dy=1.0, width=12.4, colors={0: AMBER}).move_to([-6.2, 1.9, 0], aligned_edge=UP + LEFT)
        self.show([tab.head, tab.r[0]])
        t.at("Encke's method integrates", tab.r[1])
        t.at("Other methods integrate", tab.r[2])
        t.at("With modern computers", callout("Usual choice today: Cowell", OKAY, 28)(12.4).move_to([0, -2.55, 0]))

    def p_cow_6(self, t):
        self.steps(t, (("", callout("State changes completely within one revolution", AMBER, 29, head="Many steps")), ("For one satellite over", callout("Less than a second of computing time", OKAY, 29, head="One satellite, one day")), ("For the analysis of", callout("Relevant", ERR, 29, head="Constellation, several years"))), gap=0.6)

    def p_cow_7(self, t):
        self.steps(t, (("", eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r + \sum \mathbf a_k", size=72, color=AMBER)), ("Perturbations are added", callout("Position and velocity, inertial frame, separate accelerations", CYAN, 29))), self.KEY, 0.9)

    # -- 3 integration ---------------------------------------------------------------------------------------------------------------
    def p_num_1(self, t):
        self.steps(t, (("", label("Classical Runge-Kutta method", CYAN, 28, weight="BOLD")), ("evaluates the derivative", eq(r"\mathbf k_1,\ \mathbf k_2,\ \mathbf k_3,\ \mathbf k_4 = \text{derivatives at } t,\ t + \tfrac h2,\ t + \tfrac h2,\ t + h", size=44)), ("combines the values", eq(r"\mathbf x(t + h) = \mathbf x(t) + \tfrac h6\,(\mathbf k_1 + 2\mathbf k_2 + 2\mathbf k_3 + \mathbf k_4)", size=48, color=AMBER)), ("It agrees with", callout("Taylor series up to the fourth order in h", CYAN, 29))), gap=0.7)

    def p_num_2(self, t):
        h = np.linspace(-3, 0, 200)
        p = Plot(self.FIG, (-3, 0), (-9, 1), "Step size (logarithmic)", "Error (logarithmic), principle", [], [])
        a, b = 4 * h + 0.5, -h - 9.6 + 0.3
        led = self.ledger(self.TXT, callout("Terms of the series that are left out", AMBER, head="Truncation error"), callout("Finite number of digits", ERR, head="Rounding error"), callout("Best step between both", OKAY, head="Sum"), gap=0.6)
        self.show([p])
        k = a > -8.9
        t.at("The truncation error results", p.line(h[k], a[k], AMBER, 5), led[0])
        t.at("The rounding error results", p.line(h, b, ERR, 5), led[1])
        t.at("A very small step", p.line(h, np.log10(10 ** a + 10 ** b) + 0.12, OKAY, 5), led[2])

    def p_num_3(self, t):
        e = [fixed(x) for x in (120.0, 60.0, 30.0)]
        assert round(e[0] / 1e3) == 55 and round(e[1] / 1e3, 1) == 1.8 and round(e[2]) == 66 and all(27 < a / b < 30 for a, b in zip(e, e[1:]))
        tab = Table(["Step", "Steps per revolution", "Position error after one day"], [["120 s", "48", "55 km"], ["60 s", "96", "1.8 km"], ["30 s", "191", "66 m"]], align="lrr", size=29, dy=1.0, width=12.6, colors={0: ERR, 1: AMBER, 2: OKAY}).move_to([-6.3, 1.9, 0], aligned_edge=UP + LEFT)
        assert [round(T / x) for x in (120, 60, 30)] == [48, 96, 191]
        self.show([tab.head])
        t.at("With two minutes", tab.r[0])
        t.at("With one minute", tab.r[1])
        t.at("with thirty seconds", tab.r[2])
        t.at("A step of half", callout("Half the step: error almost 30 times smaller", CYAN, 28)(12.6).move_to([0, -2.6, 0]))

    def p_num_4(self, t):
        self.steps(t, (("", callout("100 steps per revolution", CYAN, 30, head="Rule of thumb")), ("In our orbit this", callout("Step of about 1 minute", CYAN, 30, head="Orbit at 550 km")), ("After one day the", callout("Almost 2 km", ERR, 30, head="Error after one day")), ("The requirement of", note("The requirement of the application decides.", INK, 28))), gap=0.42)

    def p_num_5(self, t):
        s = exact()
        x = LOW.copy()
        h, q, w = 60.0, [], [0.0]
        q.append(np.zeros(3))
        for k in range(1, 1441):
            a = rate(0, x)
            b = rate(0, x + h / 2 * a)
            c = rate(0, x + h / 2 * b)
            x = x + h / 6 * (a + 2 * b + 2 * c + rate(0, x + h * c))
            if k % 5 == 0:
                y = s(k * h)
                u = y[:3] / np.linalg.norm(y[:3])
                n = np.cross(y[:3], y[3:])
                n /= np.linalg.norm(n)
                d = x[:3] - y[:3]
                q.append([d @ u, d @ np.cross(n, u), d @ n])
                w.append(k * h / 3600)
        q = np.array(q)
        assert np.abs(q[:, 1]).max() > 1700 and np.abs(q[:, [0, 2]]).max() < 30
        q = q * np.sign(q[-1, 1])
        p = Plot(self.FIG, (0, 24), (-500, 2000), "Time, h", "Error with a step of 60 s, m", [0, 6, 12, 18, 24], [-500, 0, 500, 1000, 1500, 2000])
        led = self.ledger(self.TXT, callout("Energy error changes the period", AMBER, head="Cause"), callout("Accumulates", ERR, head="Along the track"), callout("Below 30 m", OKAY, head="Radial, cross-track"), gap=0.6)
        self.show([p])
        t.at("A small error in", led[0])
        t.at("the difference in time", p.line(w, q[:, 1], ERR, 5), led[1])
        t.at("The radial and the", p.line(w, q[:, 0], OKAY, 4), p.line(w, q[:, 2], C3, 4), led[2])

    def p_num_6(self, t):
        assert round((1.72 / 0.28) ** 2) == 38
        a, e = 2.75, 0.72
        c = np.array([-3.35, -0.3, 0])
        f = c + a * e * RIGHT
        g = VGroup(Ellipse(width=2 * a, height=2 * a * np.sqrt(1 - e * e), color=INK, stroke_width=4).move_to(c), Circle(radius=0.2, stroke_color=C3, stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(f))
        led = self.ledger(self.TX, callout("38 times larger than at the apogee", ERR, head="Acceleration at the perigee"), callout("Too large for the perigee", ERR, head="Step suitable for the apogee"), callout("Waste of time at the apogee", AMBER, head="Step suitable for the perigee"), gap=0.6)
        self.show([g])
        t.at("the acceleration at the perigee", Dot(c + a * RIGHT, 0.11, color=ERR), Dot(c + a * LEFT, 0.11, color=AMBER), label("perigee", ERR, 22).move_to(c + a * RIGHT + np.array([0.65, 0.35, 0])), label("apogee", AMBER, 22).move_to(c + a * LEFT + np.array([0.75, 0, 0])), led[0])
        t.at("A step that is", led[1])
        t.at("the reverse is", led[2])

    def p_num_7(self, t):
        self.steps(t, (("", callout("Smaller truncation error until rounding dominates", CYAN, 30, head="Smaller step")), ("A fixed step is", callout("Almost circular orbits only", AMBER, 30, head="Fixed step"))), self.KEY, 0.9)

    # -- 4 error control ------------------------------------------------------------------------------------------------------------------
    def p_tol_1(self, t):
        a = node("Step h", 2.2, 1.0, CYAN, at=(-5.4, 0.8, 0), size=27)
        b = node("Two formulas of\ndifferent order", 3.4, 1.3, CYAN, at=(-1.6, 0.8, 0), size=26)
        c = node("Difference =\nestimate of the error", 3.9, 1.3, AMBER, at=(3.2, 0.8, 0), size=26)
        self.show([a])
        t.at("They compute each step", link(a, b), b)
        t.at("The difference of the two", link(b, c), c)
        t.at("If it is larger", callout("Repeat with a smaller step", ERR, 27, head="Larger than the tolerance")(5.9).move_to([-3.3, -1.7, 0]))
        t.at("If it is much", callout("Next step larger", OKAY, 27, head="Much smaller")(5.9).move_to([3.3, -1.7, 0]))

    def p_tol_2(self, t):
        x, r = controlled()
        h = np.diff(x) / 60
        m = (x[1:] + x[:-1]) / 2 / 3600
        k = np.abs(m) < 0.35
        assert 60 < h[1:-1].max() < 75 and 2.5 < h[k].min() < 3.5 and len(h) == 45
        p = Plot(self.FIG, (-6, 6), (-0.5, 2), "Time from the perigee, h", "Step size, min", [-6, -4, -2, 0, 2, 4, 6], [0, 1, 2], logy=True)
        led = self.ledger(self.TXT, callout("About 3 minutes", ERR, 29, head="Perigee"), callout("More than 1 hour", OKAY, 29, head="Apogee"), callout("45 steps", AMBER, 30, head="One revolution, 12 h"), gap=0.6)
        self.show([p, p.dots(m[h > 1], h[h > 1], AMBER, 0.06)])
        t.at("Near the perigee", led[0])
        t.at("near the apogee", led[1])
        t.at("The complete revolution", led[2])

    def p_tol_3(self, t):
        self.steps(t, (("", eq(r"|\text{local error}_k| \le \texttt{atol} + \texttt{rtol} \cdot |x_k|", size=54, color=AMBER, cap="solve_ivp (SciPy)")), ("The state has mixed", label("Magnitude of the components", CYAN, 26, weight="BOLD")), ("A position is of", eq(r"\text{Position: } 7 \cdot 10^6\ \mathrm m", size=46)), ("a velocity of the", eq(r"\text{Velocity: } 7 \cdot 10^3\ \mathrm{m/s}", size=46))), gap=0.6)

    def p_tol_4(self, t):
        assert round(1e-3 * A / 1e3, 1) == 6.9
        self.steps(t, (("", eq(r"\texttt{rtol} = 10^{-3},\qquad \texttt{atol} = 10^{-6}", size=54, cap="Default values")), ("For a position this", eq(r"10^{-3} \cdot 6928\ \mathrm{km} = 6.9\ \mathrm{km}", size=54, color=ERR, cap="Permitted local error of a position")), ("The default values are", callout("Default values: general problems, not orbits", AMBER, 29))), gap=0.75)

    def p_tol_5(self, t):
        x, h = default()
        k = np.interp(0, -h[(x > 100)], x[x > 100])
        assert round(k) == 142
        p = Plot(self.FIG, (0, 180), (-600, 800), "Time, min", "Altitude, km", [0, 30, 60, 90, 120, 150, 180], [-600, -400, -200, 0, 200, 400, 600, 800])
        led = self.ledger(self.TXT, callout("Default tolerances", AMBER, head="Setting"), callout("142 min", ERR, 31, head="Below the surface after"), callout("Requested tolerance met, no warning", DIM, head="Integrator"), gap=0.6)
        m = (x <= 180) & (h > -600)
        self.show([p, p.line([0, 180], [0, 0], C3, 4), p.tag("surface", 25, 0, C3, DOWN, 0.15, 21), led[0]])
        t.at("the propagated altitude", Create(p.line(x[m], h[m], ERR, 5)), p.dots([k], [0], INK, 0.1), led[1], rt=1.5)
        t.at("No warning appears", led[2])

    def p_tol_6(self, t):
        self.steps(t, (("", callout("Error of one step", CYAN, 30, head="Limited by the tolerance")), ("The errors of thousands", callout("Sum over thousands of steps", ERR, 30, head="Error of the result")), ("It has to be", callout("Separate test (task of the lesson)", AMBER, 30, head="Final error"))), gap=0.6)

    def p_tol_7(self, t):
        tab = Table(["", "Flight software", "Ground"], [["Step", "Often fixed", "Variable"], ["Reason", "Constant execution time", "Efficiency, error control"], ["Condition", "Almost circular, new orbit data", "—"]], align="lll", size=27, dy=1.05, width=13.2).move_to([-6.6, 1.8, 0], aligned_edge=UP + LEFT)
        self.show([tab.head[0], tab.head[1], tab.head[-1], *[tab.r[i][0] for i in range(3)], tab.r[0][1], *[m for i in range(3) for m in tab.r[i][3:]]])
        t.at("The reason is the", tab.r[1][1])
        t.at("The orbits are usually", tab.r[2][1])
        t.at("On the ground a", tab.head[2], *[tab.r[i][2] for i in range(3)])

    def p_tol_8(self, t):
        self.steps(t, (("", callout("Controlled by an estimate of the local error", CYAN, 30, head="Variable step")), ("Default tolerances aren't", callout("Not suitable for orbits", ERR, 30, head="Default tolerances")), ("the final error needs", note("The final error needs its own test.", INK, 28))), self.KEY, 0.6)

    # -- 5 potential --------------------------------------------------------------------------------------------------------------------------
    def p_pot_1(self, t):
        self.steps(t, (("", eq(r"U = U(x, y, z)", size=56, cap="Gravitational potential: one number for each point")), ("The acceleration is", eq(r"\mathbf a = \nabla U = \begin{bmatrix} \partial U/\partial x \\ \partial U/\partial y \\ \partial U/\partial z \end{bmatrix}", size=56, color=AMBER, cap="Acceleration")), ("it points in the", note("Direction of the steepest increase of U", DIM, 26))), gap=0.55)

    def p_pot_2(self, t):
        o = np.array([-3.4, -0.3, 0])
        rings = VGroup(*[Circle(radius=x, color=CYAN, stroke_width=3).move_to(o) for x in (0.9, 1.25, 1.8, 2.6)])
        ar = VGroup(*[arrow2(o + x * np.array([np.cos(a), np.sin(a), 0]), o + (x - 0.55 * (1.5 / x) ** 2) * np.array([np.cos(a), np.sin(a), 0]), AMBER, 5) for a in np.arange(8) * PI / 4 for x in (2.55, 1.75)])
        led = self.ledger(self.TX, eq(r"U_0 = \frac{\mu}{r}", size=54, cap="Point mass"), eq(r"\nabla U_0 = -\frac{\mu}{r^3}\,\mathbf r", size=54, color=AMBER, cap="Acceleration"), callout("Spheres of constant potential", CYAN), gap=0.6)
        self.show([Circle(radius=0.35, stroke_color=C3, stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(o), led[0]])
        t.at("The derivative with", led[1])
        t.at("The surfaces of", rings, led[2])
        t.at("the acceleration is perpendicular", ar)

    def p_pot_3(self, t):
        tab = Table(["Convention", "Point mass", "Acceleration"], [["Physics", r"$U = -\mu/r$", r"$\mathbf a = -\nabla U$"], ["Geodesy, Vallado, this course", r"$U = +\mu/r$", r"$\mathbf a = +\nabla U$"]], align="lll", size=29, dy=1.15, width=12.8, colors={1: AMBER}).move_to([-6.4, 1.7, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("In physics the", tab.r[0])
        t.at("This lecture uses the", tab.r[1])
        t.at("a mixture of formulas", callout("Mixture of both conventions: wrong sign", ERR, 28)(12.8).move_to([0, -2.1, 0]))

    def p_pot_4(self, t):
        self.steps(t, (("", label("Advantages of the potential", CYAN, 28, weight="BOLD")), ("The contributions of", callout("Contributions of the mass elements are added as numbers", CYAN, 29, head="Sum")), ("a scalar function shows", callout("No dependence on a coordinate: no acceleration in its direction", AMBER, 29, head="Symmetry"))), gap=0.75)

    def p_pot_5(self, t):
        self.steps(t, (("", label("Test of an acceleration function", CYAN, 28, weight="BOLD")), ("The gradient can be", eq(r"a_x \approx \frac{U(x + \delta) - U(x - \delta)}{2\,\delta}", size=58, color=AMBER, cap="Numerical gradient")), ("The test finds an", callout("Error in any component, no reference data", OKAY, 29, head="Detects")), ("We use a step", note("Step of a few metres", DIM, 26))), gap=0.55)

    def p_pot_6(self, t):
        self.steps(t, (("", eq(r"\mathbf a = \nabla U", size=76, color=AMBER)), ("For the point mass", eq(r"U_0 = \frac{\mu}{r}", size=60))), self.KEY, 0.9)

    # -- 6 J2 ------------------------------------------------------------------------------------------------------------------------------------
    def p_jtwo_1(self, t):
        g = self._bulge(1.9, 0.2)
        led = self.ledger(self.TX, eq(r"a - b = 21\ \mathrm{km}", size=52, color=AMBER, cap="Equatorial minus polar radius"), callout("Additional mass at the equator", CYAN, head="Equatorial bulge"), callout("First term after the point mass", CYAN, head="Potential"), gap=0.6)
        self.show([g, g.axis, label("Flattening drawn too large", DIM, 21).move_to([-3.3, -3.05, 0]), led[0]])
        t.at("The additional mass", Circle(radius=g.b, color=AMBER, stroke_width=3).move_to(g.o), led[1])
        t.at("Its effect on", led[2])

    def _uj2(self, y=1.2, size=62):
        return MathTex(r"U_{J_2} = -", r"\frac{\mu}{r}", r"\,J_2", r"\left(\frac{R}{r}\right)^{2}", r"P_2\!\left(\frac{z}{r}\right)", font_size=size).move_to([0, y, 0])

    def p_jtwo_2(self, t):
        q = self._uj2()
        n = [callout(s, c, 24)(3.05).move_to([-4.95 + 3.3 * i, -1.3, 0]) for i, (s, c) in enumerate((("Point mass", CYAN), ("Size of the flattening", AMBER), ("Distance", OKAY), ("Latitude", ERR)))]
        self.show([q])
        for i, s in enumerate(("The first is the potential", "The second is the", "The third is the", "The fourth is a")):
            t.at(s, q[i + 1].animate.set_color((CYAN, AMBER, OKAY, ERR)[i]), n[i])

    def p_jtwo_3(self, t):
        self.steps(t, (("", eq(r"J_2 = 1.082\,63 \cdot 10^{-3}", size=66, color=AMBER)), ("It is determined from", callout("Observed motion of satellites", CYAN, 29, head="Source")), ("The coefficient and the radius", callout("Coefficient and radius from the same gravity model", ERR, 29, head="Consistency"))), gap=0.75)

    def p_jtwo_4(self, t):
        x = np.linspace(-90, 90, 181)
        y = 1.5 * np.sin(x * D) ** 2 - 0.5
        z = np.degrees(np.arcsin(1 / np.sqrt(3)))
        assert round(z) == 35
        p = Plot(self.FIG, (-90, 90), (-1, 1.5), "Geocentric latitude, deg", "P₂", [-90, -60, -30, 0, 30, 60, 90], [-1, -0.5, 0, 0.5, 1, 1.5])
        led = self.ledger(self.TXT, eq(r"P_2(s) = \tfrac12\,(3 s^2 - 1)", size=42, color=AMBER), eq(r"s = \sin\varphi = z/r", size=42), callout("Equator −½, poles 1", CYAN), callout("Zero at 35°", OKAY), gap=0.55)
        self.show([p, Create(p.line(x, y, AMBER, 5)), led[0]])
        t.at("Its argument is", led[1])
        t.at("At the equator its", p.dots([0, -90, 90], [-0.5, 1, 1], INK, 0.1), led[2])
        t.at("It vanishes at", p.dots([-z, z], [0, 0], OKAY, 0.1), led[3])

    def _field(self, g, r=2.05, k=None):
        """Direction and relative size of the J2 acceleration in a meridian plane (numerical gradient)."""
        out = []
        for a in np.arange(16) * PI / 8:
            u = np.array([np.cos(a), 0, np.sin(a)])
            v = gradient(u_j2, A * u) / G / 0.0027505 * 0.85
            p = g.o + r * np.array([u[0], u[2], 0])
            out.append((a, p, np.array([v[0], v[2], 0])))
        return out

    def p_jtwo_5(self, t):
        self.jb = g = self._bulge(1.35, 0.2)
        F = self._field(g)
        e, p = np.linalg.norm(F[0][2]), np.linalg.norm(F[4][2])
        assert np.isclose(p / e, 2, atol=0.01) and F[0][2][0] < 0 < F[4][2][1] and F[2][2][1] < 0
        self.jl = led = self.ledger(self.TX, callout("Towards the Earth", CYAN, head="Above the equator"), callout("Away from the Earth, twice as large", ERR, head="Above the poles"), callout("Component towards the equatorial plane", AMBER, head="In between"), gap=0.6)
        ar = lambda ks, c: VGroup(*[arrow2(F[k][1], F[k][1] + F[k][2], c, 6) for k in ks])        # noqa: E731
        self.show([g, g.axis])
        t.at("Above the equator", ar((0, 8), CYAN), led[0])
        t.at("Above the poles", ar((4, 12), ERR), led[1])
        t.at("In between it", ar((1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15), AMBER), led[2])

    def p_jtwo_6(self, t):
        self.steps(t, (("", callout("Not to the centre of the Earth", ERR, 30, head="Direction of the attraction")), ("The force has a torque", eq(r"\dot{\mathbf h} = \mathbf r \times \mathbf a_{J_2} \ne \mathbf 0", size=60, color=AMBER, cap="Angular momentum")), ("The orbital plane rotates", callout("Slow rotation (lecture 4.2)", CYAN, 30, head="Orbital plane"))), gap=0.65)

    def p_jtwo_7(self, t):
        q = lambda r: np.linalg.norm(gradient(u_j2, np.array([r, 0, 0]))) / (MU / r ** 2)         # noqa: E731
        assert round(q(A) * 1e3, 1) == 1.4 and round(q(42164e3) * 1e6) == 37
        tab = Table(["Above the equator", "J2 / central attraction"], [["Altitude 550 km", "0.0014"], ["Geostationary orbit", "0.000 037"]], align="lr", size=30, dy=1.15, width=11.6, colors={0: AMBER, 1: CYAN}).move_to([-5.8, 1.7, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("the additional acceleration", tab.r[0])
        t.at("The ratio decreases", eq(r"\text{Ratio} \sim (R/r)^2", size=48)(5).move_to([0, -2.4, 0]))
        t.at("In the geostationary orbit", tab.r[1])

    def p_jtwo_8(self, t):
        assert 400 < 1.08262668e-3 / 2.5327e-6 < 440
        self.steps(t, (("", callout("Latitude only", CYAN, 29, head="Zonal terms")), ("others also on the", callout("Latitude and longitude", CYAN, 29, head="Sectoral and tesseral terms")), ("The next zonal coefficient", eq(r"J_2 / |J_3| \approx 430", size=54, color=AMBER)), ("Operational orbit determination", bullet("Operational models: degree 50 and more", size=28))), gap=0.5)

    def p_jtwo_9(self, t):
        q = self._uj2(1.0, 66).set_color(AMBER)
        self.show([q])
        t.at("Its gradient points", callout("Inwards above the equator, outwards above the poles, in general not to the centre", CYAN, 28)(11.6).move_to([0, -1.4, 0]))

    # -- 7 symmetry -------------------------------------------------------------------------------------------------------------------------------
    def p_sym_1(self, t):
        v = View(-20, 22).at((-3.4, -0.5), 1.5)
        r = VMobject(color=AMBER, stroke_width=5).set_points_as_corners([v.p([1.5 * np.cos(a), 1.5 * np.sin(a), 0.0]) for a in np.linspace(0, 2 * np.pi, 90)])
        led = self.ledger(self.TX, eq(r"U_{J_2} = U_{J_2}(r, z)", size=50, color=AMBER), callout("No dependence on the longitude", CYAN, head="Symmetry about the axis"), callout("Constant in time", OKAY, head="Potential in the inertial frame"), gap=0.6)
        self.show([globe(v, 1.0), Vec3(v, lambda: np.array([0, 0, 1.6]), INK, r"\hat{\mathbf z}", live=False), led[0]])
        t.at("It doesn't depend on", r, led[1])
        t.at("In the inertial frame", led[2])

    def p_sym_2(self, t):
        a = node("Inertial\nposition", 2.8, 1.4, CYAN, at=(-4.6, 0.8, 0), size=27)
        b = node("J2 acceleration", 3.2, 1.4, AMBER, at=(0, 0.8, 0), size=27)
        c = node("Inertial\nacceleration", 3.0, 1.4, CYAN, at=(4.7, 0.8, 0), size=27)
        self.show([a])
        t.at("The acceleration can be", link(a, b), b, link(b, c), c)
        t.at("Neither the sidereal", label("no sidereal time, no rotation matrix", DIM, 25).move_to([0, -0.5, 0]))
        t.at("The only condition", callout("z axis of the frame = rotation axis of the Earth", ERR, 28, head="Condition")(11.4).move_to([0, -2.0, 0]))

    TILT = 50 / 3600 * D * 27.45 * np.sin(23.44 * D)

    def p_sym_3(self, t):
        assert round(np.degrees(self.TILT), 2) == 0.15
        o, a = np.array([-3.4, -1.6, 0]), 14 * D
        led = self.ledger(self.TX, callout("Precession and nutation", CYAN, head="Rotation axis"), callout("0.15°", AMBER, 32, head="Deviation in 2027"), callout("Wrong orientation of the bulge", ERR, head="J2 model in the J2000 frame"), gap=0.6)
        g = Ellipse(width=2.9, height=2.2, stroke_color="#3d6f9e", stroke_width=4, fill_color="#12304d", fill_opacity=1).move_to(o + 0.6 * UP).rotate(-a)
        c = o + 0.6 * UP
        self.show([g, arrow2(c, c + 2.9 * UP, CYAN, 5), label("z axis, J2000", CYAN, 22).move_to(c + np.array([-1.15, 2.7, 0]))])
        t.at("The rotation axis moves", arrow2(c, c + 2.9 * np.array([np.sin(a), np.cos(a), 0]), AMBER, 5), label("rotation axis", AMBER, 22).move_to(c + np.array([1.75, 2.65, 0])), led[0], label("Angle drawn too large", DIM, 21).move_to([-3.4, -2.9, 0]))
        t.at("it deviates from", led[1])
        t.at("the bulge has a", led[2])

    def p_sym_4(self, t):
        c, s = np.cos(self.TILT), np.sin(self.TILT)
        M = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])

        def tilted(t_, x):
            y = rate(t_, np.concatenate([M @ x[:3], M @ x[3:]]))
            return np.concatenate([M.T @ y[:3], M.T @ y[3:]])
        d = np.linalg.norm(solve_ivp(tilted, (0, DAY), LOW, method="DOP853", rtol=1e-11, atol=1e-5).y[:3, -1] - exact()(DAY)[:3]) / 1e3
        assert round(d) == 7, d
        self.steps(t, (("", callout("Two propagations over one day: correct axis, inclined axis", CYAN, 29, head="Comparison")), ("The positions differ", callout("7 km", AMBER, 34, head="Difference of the positions")), ("For a study this", callout("Acceptable for studies, not for operational predictions", ERR, 29))), gap=0.65)

    def p_sym_5(self, t):
        self.steps(t, (("", callout("Elliptical shape of the equator, for example", CYAN, 29, head="Terms that depend on the longitude")), ("They rotate with", callout("Potential changes with time", ERR, 29, head="Inertial frame")), ("the transformation into", callout("Transformation into the Earth-fixed frame required", AMBER, 29))), gap=0.65)

    def p_sym_6(self, t):
        self.steps(t, (("", callout("Symmetric about the rotation axis", CYAN, 30, head="J2 field")), ("It can be evaluated", callout("Inertial frame, z axis = rotation axis", OKAY, 30, head="Evaluation"))), self.KEY, 0.9)

    # -- 8 constants --------------------------------------------------------------------------------------------------------------------------------
    @lru_cache(None)
    def _run(self):
        t = np.linspace(0, 4 * T, 1200)
        X = exact()(t)
        r = np.linalg.norm(X[:3], axis=0)
        e2 = np.sum(X[3:] ** 2, axis=0) / 2 - MU / r
        e = e2 - np.array([u_j2(x) for x in X[:3].T])
        return t / T, e2, e, X[0] * X[4] - X[1] * X[3]

    def p_con_1(self, t):
        tab = Table(["Quantity", "Two bodies", "With J2"], [["Two-body energy", "constant", "varies"], ["Direction of the angular momentum", "constant", "varies"], ["Eccentricity vector", "constant", "varies"]], align="lrr", size=28, dy=0.98, width=12.6).move_to([-6.3, 2.0, 0], aligned_edge=UP + LEFT)
        self.show([tab.head[0], tab.head[1], tab.head[-1], *[m for i in range(3) for m in (tab.r[i][0], tab.r[i][1], *tab.r[i][3:])]])
        t.at("With J two most", tab.head[2])
        t.at("all vary with time", *[tab.r[i][2].set_color(ERR) for i in range(3)])
        t.at("we need quantities", callout("Required: constants with this perturbation", CYAN, 28)(12.6).move_to([0, -2.6, 0]))

    def p_con_2(self, t):
        self.steps(t, (("", callout("Total energy", OKAY, 30, head="First constant")), ("It contains the kinetic", eq(r"E = \tfrac12 v^2 - U_0 - U_{J_2}", size=66, color=AMBER)), ("In the lesson you", callout("Derivation D2: J2 part, proof that E is constant", DIM, 29))), gap=0.8)

    def p_con_3(self, t):
        self.steps(t, (("", callout("z component of the angular momentum", OKAY, 30, head="Second constant")), ("The field has no", eq(r"\frac{\partial U}{\partial \lambda} = 0 \quad\Rightarrow\quad \dot h_z = (\mathbf r \times \mathbf a)_z = 0", size=58, color=AMBER)), ("The two other components", callout("Vary: rotation of the orbital plane", ERR, 29, head="Other components"))), gap=0.75)

    def p_con_4(self, t):
        x, e2, e, hz = self._run()
        s = np.ptp(e2) / abs(e2[0]) * 1e3
        assert 2.6 < s < 2.8 and np.ptp(e) / abs(e[0]) < 1e-9
        k = lambda y: (y - np.mean(y)) / abs(y[0]) * 1e3                                           # noqa: E731
        p = Plot(self.FIG, (0, 4), (-2, 2), "Revolutions", "Relative variation, 1/1000", [0, 1, 2, 3, 4], [-2, -1, 0, 1, 2])
        led = self.ledger(self.TXT, callout("Almost 0.3 %, twice per revolution", ERR, head="Two-body energy"), callout("Constant", OKAY, head="Total energy"), callout("3 · 10⁻¹² in one day", CYAN, head="Numerical variation"), gap=0.6)
        self.show([p])
        t.at("The two-body energy oscillates", Create(p.line(x, k(e2), ERR, 5)), led[0])
        t.at("The total energy is", Create(p.line(x, k(e), OKAY, 5)), led[1])
        t.at("In the numerical solution", led[2])

    def p_con_5(self, t):
        x, e2, _, _ = self._run()
        a = -MU / 2 / e2 / 1e3
        assert round(np.ptp(a)) == 19, np.ptp(a)
        p = Plot(self.FIG, (0, 4), (6910, 6940), "Revolutions", "Osculating semi-major axis, km", [0, 1, 2, 3, 4], [6910, 6920, 6930, 6940])
        assert 6910 < a.min() and a.max() < 6940
        led = self.ledger(self.TXT, callout("19 km", AMBER, 32, head="Oscillation"), callout("Not an error of the propagator", OKAY), callout("Ellipse of the present state", CYAN, head="Osculating elements"), gap=0.6)
        self.show([p, Create(p.line(x, a, AMBER, 5))])
        t.at("by nineteen kilometres", led[0])
        t.at("This is not an", led[1])
        t.at("The osculating elements", led[2])

    def p_con_6(self, t):
        self.steps(t, (("", label("Limit of the test", CYAN, 28, weight="BOLD")), ("A wrong value of", callout("Wrong J2 or wrong radius in both functions", ERR, 29, head="Not detected")), ("the energy is then", bullet("Energy constant for the wrong field", size=28)), ("Constants need a", callout("Comparison with a published value", OKAY, 29, head="Constants"))), gap=0.6)

    def p_con_7(self, t):
        tab = Table(["Test", "Detects"], [["Numerical gradient", "Errors in the acceleration"], ["Conserved quantities", "Errors of the integration"], ["Independent program", "Wrong constants and units"], ["J2 = 0, analytical solution", "Errors in the two-body part"]], align="ll", size=28, dy=0.92, width=12.6, colors={0: CYAN, 1: OKAY, 2: AMBER, 3: GREYN}).move_to([-6.3, 2.1, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        for i, s in enumerate(("The acceleration is compared", "The conserved quantities show", "A comparison with an", "a test without J two")):
            t.at(s, tab.r[i])

    def p_con_8(self, t):
        self.steps(t, (("", callout(MathTex(r"E \ \ \text{and} \ \ h_z", font_size=50, color=INK), OKAY, head="Constant with J2")), ("The two-body energy and", callout("Two-body energy, osculating semi-major axis", ERR, 30, head="Oscillate"))), self.KEY, 0.9)

    # -- summary --------------------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Flattening of the Earth", AMBER, 29, head="Largest perturbation in a low orbit")), ("Cowell's formulation adds", eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r + \mathbf a_{J_2} + \ldots", size=54, color=AMBER)), ("The step is controlled", callout("Tolerances selected for the problem", CYAN, 29, head="Step size control"))), gap=0.6)

    def p_recap_2(self, t):
        self.steps(t, (("", eq(r"\mathbf a_{J_2} = \nabla U_{J_2}(r, z)", size=60, color=AMBER)), ("It is symmetric about", callout("Symmetric about the rotation axis", CYAN, 29)), ("The total energy and", callout("Total energy, z component of the angular momentum", OKAY, 29, head="First test"))), gap=0.75)

    def p_recap_3(self, t):
        self.steps(t, (("", label("In the lesson", CYAN, 27, weight="BOLD")), ("both accelerations", bullet("Accelerations, energy, derivative, propagator", size=28)), ("You investigate the", bullet("Effect of the tolerances", size=28)), ("you derive the z", bullet("D1: z component of the acceleration", size=28)), ("the J two part", bullet("D2: J2 part of the energy", size=28))), self.KEY, 0.5)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Shows what happens, not why", GREYN, 29, head="Numerical propagation")), ("averages the effect of", callout("Average over one revolution", AMBER, 29, head="Next step")), ("The result is a", note("4.2  Secular J2 effects and Sun-synchronous orbits", size=34))), self.KEY, 0.7)
