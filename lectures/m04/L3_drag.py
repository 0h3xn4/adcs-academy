"""m04.L3 Atmospheric drag and orbit lifetime: the pictures (script: L3_drag.script.md).

The decay rate and the lifetime of a circular orbit are derivations of the course, so the pictures use the loss of energy and a
numerical sum. The densities of NRLMSIS 2.1 were computed with pymsis 0.13.0 (mean over the globe, the day and four dates of
2027, Ap = 10); the check in the source repository repeats this."""

from functools import lru_cache

from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
MU, RE, WE = 3.986004418e14, 6378137.0, 7.292115e-5
DAY, YEAR = 86400.0, 365.25 * 86400
BC = 100.0                                                                 # reference satellite: 110 kg, 0.5 m2, CD 2.2
A = RE + 550e3
ATMO = np.array([(100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473), (130, 8.484e-9, 12.636), (140, 3.845e-9, 16.149),
                 (150, 2.070e-9, 22.523), (180, 5.464e-10, 29.740), (200, 2.789e-10, 37.105), (250, 7.248e-11, 45.546), (300, 2.418e-11, 53.628),
                 (350, 9.518e-12, 53.298), (400, 3.725e-12, 58.515), (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835),
                 (700, 3.614e-14, 88.667), (800, 1.170e-14, 124.64), (900, 5.245e-15, 181.05), (1000, 3.019e-15, 268.0)])
MSIS_H = np.arange(150, 801, 50.0)
MSIS = {70: [1.52e-09, 1.65e-10, 3.17e-11, 7.94e-12, 2.32e-12, 7.52e-13, 2.63e-13, 9.91e-14, 4.1e-14, 1.92e-14, 1.03e-14, 6.34e-15, 4.32e-15, 3.16e-15],
        200: [1.77e-09, 3.04e-10, 9.26e-11, 3.48e-11, 1.46e-11, 6.64e-12, 3.17e-12, 1.58e-12, 8.09e-13, 4.27e-13, 2.31e-13, 1.29e-13, 7.4e-14, 4.39e-14]}
# density at 550 km above the equator over the local time, 21 March, flux 120, in 1e-13 kg/m3
HOURS = [1.266, 1.270, 1.222, 1.121, 1.021, 0.982, 1.052, 1.254, 1.585, 2.009, 2.487, 3.004, 3.551, 4.085, 4.510, 4.696, 4.546, 4.069, 3.385, 2.662, 2.039, 1.597, 1.353, 1.266]


def rho(h):
    """Static model of the course, h in km, kg/m3."""
    k = np.clip(np.searchsorted(ATMO[:, 0], h, side="right") - 1, 0, len(ATMO) - 1)
    return ATMO[k, 1] * np.exp(-(h - ATMO[k, 0]) / ATMO[k, 2])


def msis(h, f):
    return np.exp(np.interp(h, MSIS_H, np.log(MSIS[f])))


def acc(h, r=None, b=BC):
    a = RE + h * 1e3
    return 0.5 * (rho(h) if r is None else r) / b * MU / a


def decay(h, r=None, b=BC):
    """Loss of altitude (m/s) of a circular orbit from the loss of energy."""
    a = RE + h * 1e3
    return acc(h, r, b) * np.sqrt(MU / a) / (MU / (2 * a * a))


def life(h, b=BC, end=120.0, f=None):
    """Lifetime (s): the sum of the steps in altitude."""
    x = np.arange(end, h + 0.05, 0.1)
    return np.trapezoid(1 / decay(x, None if f is None else msis(x, f), b), x) * 1e3


@lru_cache(None)
def profile():
    x = np.arange(120, 550.05, 0.1)
    s = np.concatenate([[0], np.cumsum((100 / decay(x))[::-1])[1:]])
    return s / YEAR, x[::-1]


def wind(i, n=720):
    """Factor of the drag power by the rotation, largest angle between flow and velocity (deg)."""
    u, v = np.linspace(0, 2 * np.pi, n, endpoint=False), np.sqrt(MU / A)
    r = A * np.array([np.cos(u), np.sin(u) * np.cos(i), np.sin(u) * np.sin(i)])
    w = v * np.array([-np.sin(u), np.cos(u) * np.cos(i), np.cos(u) * np.sin(i)])
    q = w - np.array([-WE * r[1], WE * r[0], 0 * u])
    m, p = np.sqrt((q ** 2).sum(0)), (q * w).sum(0)
    return (m * p).mean() / v ** 3, np.degrees(np.arccos(np.minimum(1, p / m / v)).max())


def turn(a, e, n=720):
    """Mean rates of a and e by drag in one revolution, loss of energy over the eccentric anomaly."""
    E = np.linspace(0, 2 * np.pi, n, endpoint=False)
    r = a * (1 - e * np.cos(E))
    v = np.sqrt(MU * (2 / r - 1 / a))
    d = 0.5 * rho((r - RE) / 1e3) / BC * v * v
    p = d * v * r / a
    c = (np.cos(E) - e) / (1 - e * np.cos(E))
    return -2 * a * a / MU * p.mean(), -(2 * (e + c) / v * d * r / a).mean(), E, p


@lru_cache(None)
def shrink():
    r1, r2 = RE + 250e3, RE + 1500e3
    stop = lambda t, x: x[0] * (1 - x[1]) - RE - 150e3                                             # noqa: E731
    stop.terminal = True
    s = solve_ivp(lambda t, x: turn(x[0], max(x[1], 1e-6))[:2], (0, 3 * YEAR), [(r1 + r2) / 2, (r2 - r1) / (r2 + r1)], rtol=1e-7, atol=[1, 1e-9], events=stop, max_step=4 * DAY)
    return s.t / DAY, (s.y[0] * (1 - s.y[1]) - RE) / 1e3, (s.y[0] * (1 + s.y[1]) - RE) / 1e3


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    def _box(self, c, turn=0.0):
        """Body of a satellite in the flow, its height perpendicular to the flow."""
        g = Rectangle(width=1.9, height=0.75, stroke_color=INK, stroke_width=3, fill_color=PANEL, fill_opacity=1).rotate(turn).move_to([*c, 0])
        return g, 0.95 * abs(np.sin(turn)) + 0.375 * abs(np.cos(turn))

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        assert 1e5 < 1.5 * 1.08262668e-3 * (RE / A) ** 2 * MU / A ** 2 / acc(550) < 1.4e5  # above the equator; twice as much above the poles
        head = VGroup(label("Module 4   Perturbations and special orbits   |   Lecture 3", CYAN, 24), para("Atmospheric drag and orbit lifetime", 6.4, 42, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.5, 0], aligned_edge=LEFT)
        q = eq(r"\mathbf a_D = -\frac12\,\frac{\rho}{B}\,v_{\text{rel}}\,\mathbf v_{\text{rel}}", size=56, color=AMBER)(6).move_to([CX0, -1.4, 0], aligned_edge=LEFT)
        o = np.array([4.0, -0.4, 0])
        th = np.linspace(0, 10 * PI, 900)
        r = 1.15 + 1.15 * np.sqrt(1 - th / th[-1])
        spiral = VMobject(color=AMBER, stroke_width=3).set_points_as_corners([o + x * np.array([np.cos(a), np.sin(a), 0]) for x, a in zip(r, th)])
        self.show([head, Circle(radius=1.0, stroke_color="#3d6f9e", stroke_width=4, fill_color="#12304d", fill_opacity=1).move_to(o)])
        t.at("It removes energy", Create(spiral), q, label("not to scale", DIM, 20).move_to(o + 2.65 * DOWN), rt=2.0)

    def p_open_2(self, t):
        self.steps(t, (("", label("Engineering tasks", CYAN, 28, weight="BOLD")), ("The propellant budget", callout("Maintenance of the altitude", AMBER, 29, head="Propellant budget")), ("The prediction of", callout("Limited by the uncertainty of the drag", ERR, 29, head="Position, collision avoidance")), ("the regulations for", callout("Proof that the satellite leaves its orbit in time", OKAY, 29, head="Space debris"))), gap=0.5)

    def p_open_3(self, t):
        assert abs(110 / 2.2 / 0.5 - BC) < 1e-9
        tab = self._table(["Reference satellite", "Value"], [["Mass", "110 kg"], ["Cross-section", "0.5 m²"], ["Drag coefficient", "2.2"], ["Orbit", "circular, 550 km"]], align="lr", size=29, dy=0.95, width=10.6, at=(-5.3, 2.0))
        self.show([tab.head])
        for i, s in enumerate(("It has a mass", "a cross-section of", "a drag coefficient of", "Its orbit is")):
            t.at(s, tab.r[i])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Model", CYAN, 27, weight="BOLD"), bullet("Rotating atmosphere, no winds"), bullet("Density depends only on the altitude"), bullet("Comparison with a time-varying model"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Not shown: your derivation", CYAN, 27, weight="BOLD"), bullet("Decay rate of a circular orbit"), bullet("Lifetime for one exponential law"))
        self.show([a[0], a[1]])
        t.at("a density that depends", a[2])
        t.at("A time-varying model", a[3])
        t.at("The formulas for", b[0], b[1])
        t.at("for its lifetime", b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We begin with", "the velocity relative to", "Two sections treat", "its variability", "we use the energy", "eccentric orbits", "The last sections calculate", "discuss its uncertainty"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("formulate the drag", bullet("Formulate the drag acceleration", size=28)), ("use an exponential", bullet("Use an exponential density model and state its limits", size=28)), ("explain the decay", bullet("Explain the decay with the orbital energy", size=28)), ("calculate the lifetime", bullet("Calculate the lifetime of a circular orbit", size=28)), ("justify a range", bullet("Justify a range for the result", size=28))), self.WIDE, 0.42)

    # -- 1 acceleration -----------------------------------------------------------------------------------------------------------
    def p_acc_1(self, t):
        q = MathTex(r"\mathbf a_D = -\frac12", r"\frac{C_D A}{m}", r"\,\rho", r"\,v_{\text{rel}}^2", r"\,\hat{\mathbf v}_{\text{rel}}", font_size=68).move_to([0, 1.2, 0])
        n = [callout(s, c, 25)(w).move_to([x, -1.2, 0]) for s, c, w, x in (("Satellite", CYAN, 2.7, -5.0), ("Density", AMBER, 2.7, -1.95), ("Square of the relative velocity", OKAY, 3.3, 1.4), ("Against the relative velocity", ERR, 3.2, 4.95))]
        self.show([q])
        t.at("proportional to the density", q[2].animate.set_color(AMBER), n[1])
        t.at("to the square of", q[3].animate.set_color(OKAY), n[2])
        t.at("It acts against", q[4].animate.set_color(ERR), n[3])
        t.at("The properties of", q[1].animate.set_color(CYAN), n[0])

    def p_acc_2(self, t):
        self.steps(t, (("", callout("Exchange of momentum between molecules and surface", CYAN, 29, head="Drag coefficient")), ("For satellites a value", eq(r"C_D \approx 2.2", size=60, color=AMBER, cap="Satellites, flat plate model")), ("for spheres two", eq(r"C_D \approx 2.0 \text{ to } 2.1", size=50, cap="Spheres")), ("It is rarely known", note("Rarely known to more than three digits", DIM, 26))), gap=0.55)

    def p_acc_3(self, t):
        def flow(y, turn):
            g, h = self._box((-3.6, y), turn)
            return VGroup(g, *[arrow2(np.array([-6.5, y + q * h, 0]), np.array([-5.2, y + q * h, 0]), GREYN, 4) for q in (-1, -1 / 3, 1 / 3, 1)]), Line([-1.9, y - h, 0], [-1.9, y + h, 0], color=AMBER, stroke_width=6)
        a, la = flow(1.3, 0.0)
        b, lb = flow(-1.6, 50 * D)
        led = self.ledger(self.TX, callout("Cross-section perpendicular to the flow", CYAN, head="Area A"), callout("Attitude simulation", AMBER, head="Precise model"), callout("Mean area over the attitude profile", OKAY, head="First estimate"), gap=0.6)
        self.show([a, la, label("area", AMBER, 22).move_to([-1.25, 1.3, 0]), led[0]])
        t.at("it depends on the attitude", b, lb, label("area", AMBER, 22).move_to([-1.25, -1.6, 0]))
        t.at("A precise model", led[1])
        t.at("For a first estimate", led[2])

    def p_acc_4(self, t):
        self.steps(t, (("", eq(r"B = \frac{m}{C_D\,A}", size=58, color=AMBER, cap="Ballistic coefficient in this course, kg/m²")), ("A large value means", callout("Small influence of drag", OKAY, 29, head="Large value")), ("Many organisations use", callout(MathTex(r"C_D\,A / m\ \ \text{in}\ \mathrm{m^2/kg}", font_size=38, color=INK), ERR, head="Other definition")), ("An interface document", note("State the definition and the unit in every interface.", INK, 27))), gap=0.45)

    def p_acc_5(self, t):
        a = acc(550)
        assert round(a * 1e8, 1) == 9.2 and round(a * YEAR, 1) == 2.9
        self.steps(t, (("", eq(r"B = 100\ \mathrm{kg/m^2}", size=54, cap="Reference satellite")), ("the acceleration is", eq(r"a_D = 9 \cdot 10^{-8}\ \mathrm{m/s^2}", size=60, color=AMBER, cap="At 550 km")), ("Added up over", callout("Almost 3 m/s", ERR, 30, head="Velocity change in one year"))), gap=0.7)

    def p_acc_6(self, t):
        q, v = acc(350) / acc(550), np.sqrt(A / (RE + 350e3))
        assert 30 < q < 31.5 and round(acc(350) * YEAR) == 89 and 1.01 < v < 1.02
        tab = self._table(["Altitude", "Acceleration", "Per year"], [["550 km", r"$9 \cdot 10^{-8}\ \mathrm{m/s^2}$", "3 m/s"], ["350 km", r"$2.8 \cdot 10^{-6}\ \mathrm{m/s^2}$", "89 m/s"]], align="lrr", size=30, dy=1.15, width=12.2, colors={0: CYAN, 1: ERR}, at=(-6.1, 1.9))
        assert round(acc(350) * 1e6, 1) == 2.8
        self.show([tab.head, tab.r[0]])
        t.at("has an acceleration", tab.r[1])
        t.at("The difference between", callout("Reason: density. Difference of the orbital velocity below 2 %", AMBER, 28)(12.2).move_to([0, -2.1, 0]))

    def p_acc_7(self, t):
        self.steps(t, (("", eq(r"a_D = \frac{\rho\, v_{\text{rel}}^2}{2 B}", size=72, color=AMBER)), ("The ballistic coefficient", callout("Mass, drag coefficient and area; state the definition", CYAN, 30, head="Ballistic coefficient B"))), self.KEY, 0.9)

    # -- 2 relative velocity --------------------------------------------------------------------------------------------------------
    def p_rel_1(self, t):
        self.steps(t, (("", callout("Rotates approximately with the Earth", CYAN, 29, head="Atmosphere")), ("The relative velocity", eq(r"\mathbf v_{\text{rel}} = \mathbf v - \boldsymbol\omega_E \times \mathbf r", size=66, color=AMBER, cap="Relative velocity")), ("Both vectors have", callout("Both vectors in the same inertial frame", ERR, 29, head="Frame"))), gap=0.75)

    def p_rel_2(self, t):
        v, w = np.sqrt(MU / A), WE * A
        assert round(w) == 505 and round(v) == 7585 and round(w / v, 2) == 0.07
        k = 11.0 / 7585
        led = self.ledger((-6.0, 6.2, -2.9, -0.4), callout("505 m/s : 7585 m/s = 7 % of the velocity", CYAN, 29), callout("Effect on the drag: about twice as large", ERR, 29), gap=0.4)
        a = np.array([-5.6, 1.3, 0])
        self.show([label("Above the equator, 550 km, orbit to the east", DIM, 23).move_to([-5.6, 2.3, 0], aligned_edge=LEFT)])
        t.at("the air moves", arrow2(a + 0.75 * DOWN, a + 0.75 * DOWN + w * k * RIGHT, CYAN, 7), label("air 505 m/s", CYAN, 23).move_to(a + np.array([1.95, -0.75, 0])))
        t.at("The satellite moves", arrow2(a, a + v * k * RIGHT, AMBER, 7), label("satellite 7585 m/s", AMBER, 23).move_to(a + np.array([5.5, 0.38, 0])))
        t.at("The correction is", led[0])
        t.at("Because of the square", led[1])

    def p_rel_3(self, t):
        q = [wind(i * D)[0] for i in (0, 53, 97.6)]
        assert [round(x, 2) for x in q] == [0.87, 0.92, 1.02]
        x = np.linspace(0, 100, 51)
        p = Plot(self.FIG, (0, 100), (0.8, 1.05), "Inclination, deg", "Drag power relative to an atmosphere at rest", [0, 20, 40, 60, 80, 100], [0.8, 0.85, 0.9, 0.95, 1, 1.05])
        led = self.ledger(self.TXT, callout("0.87", CYAN, 31, head="Equator, to the east"), callout("0.92", OKAY, 31, head="53°"), callout("1.02", ERR, 31, head="97.6°"), gap=0.6)
        self.show([p, Create(p.line(x, [wind(i * D, 180)[0] for i in x], AMBER, 5))])
        t.at("For an equatorial orbit", p.dots([0], q[:1], CYAN, 0.11), led[0])
        t.at("At fifty-three degrees", p.dots([53], q[1:2], OKAY, 0.11), led[1])
        t.at("In the sun-synchronous", p.dots([97.6], q[2:], ERR, 0.11), led[2])

    def p_rel_4(self, t):
        g = wind(90 * D)[1]
        assert 3.7 < g < 3.9
        o = np.array([-3.0, -2.5, 0])
        s = 12 * D
        led = self.ledger(self.TX, callout("Almost 4° above the equator", ERR, 28, head="Angle of the flow, polar orbit"), callout("Side surfaces also in the flow", AMBER, 28, head="Attitude control"), gap=0.7)
        self.show([arrow2(o, o + 4.6 * UP, AMBER, 7), label("orbital velocity", AMBER, 22).move_to(o + np.array([1.25, 4.3, 0])), Line(o + 1.5 * LEFT, o + 3.2 * RIGHT, color=GREYN, stroke_width=3), label("equator", GREYN, 22).move_to(o + np.array([2.6, 0.28, 0]))])
        t.at("the air comes from", arrow2(o, o + 4.5 * np.array([-np.sin(s), np.cos(s), 0]), CYAN, 6), label("relative velocity", CYAN, 22).move_to(o + np.array([-1.85, 2.4, 0])), label("angle drawn too large", DIM, 20).move_to(o + np.array([1.7, 2.3, 0])))
        t.at("the angle between the", led[0])
        t.at("This matters for", led[1])

    def p_rel_5(self, t):
        self.steps(t, (("", label("Limits of the model", CYAN, 28, weight="BOLD")), ("The upper atmosphere", bullet("Upper atmosphere: rotation not exactly that of the Earth", size=28)), ("winds are superimposed", bullet("Winds superimposed, usually neglected", size=28)), ("The error is smaller", callout("Smaller than the uncertainty of the density", OKAY, 29, head="Error"))), gap=0.6)

    def p_rel_6(self, t):
        self.steps(t, (("", eq(r"\mathbf v_{\text{rel}} = \mathbf v - \boldsymbol\omega_E \times \mathbf r", size=70, color=AMBER)), ("The rotation changes", callout("Up to 13 % (orbit to the east), flow tilted by some degrees", CYAN, 30, head="Effect of the rotation"))), self.KEY, 0.9)

    # -- 3 density ------------------------------------------------------------------------------------------------------------------------
    def p_atm_1(self, t):
        self.steps(t, (("", callout("Pressure carries the weight of the air above", CYAN, 29, head="Balance of forces")), ("this leads to an", eq(r"\rho(h) = \rho_0\, \exp\!\left(-\frac{h - h_0}{H}\right)", size=66, color=AMBER, cap="Exponential model")), ("a base altitude, the density", callout("Base altitude h₀, base density ρ₀, scale height H", OKAY, 29, head="Parameters"))), gap=0.7)

    def p_atm_2(self, t):
        x = np.linspace(0, 5, 200)
        assert round(np.exp(-1), 2) == 0.37 and round(np.exp(-10) * 1e5) == 5
        p = Plot(self.FIG, (0, 5), (0, 1), "Altitude above the base, in scale heights", "Density relative to the base", [0, 1, 2, 3, 4, 5], [0, 0.2, 0.4, 0.6, 0.8, 1])
        led = self.ledger(self.TXT, callout("Decrease to 37 %", AMBER, 28, head="One scale height"), eq(r"e^{-10} = 5 \cdot 10^{-5}", size=44, cap="Ten scale heights"), callout("Steep decrease", ERR, 28, head="Small scale height"), gap=0.6)
        self.show([p, p.line(x, np.exp(-x), CYAN, 5)])
        t.at("over which the density", p.dots([1], [np.exp(-1)], AMBER, 0.12), led[0])
        t.at("After ten scale", led[1])
        t.at("A small scale height", led[2])
        t.at("The parameter is therefore", p.line(x, np.exp(-2 * x), ERR, 4, dash=True))

    def p_atm_3(self, t):
        p = Plot(self.FIG, (0, 300), (100, 1000), "Scale height, km", "Altitude, km", [0, 50, 100, 150, 200, 250, 300], [100, 200, 400, 600, 800, 1000])
        led = self.ledger(self.TXT, callout("Causes: temperature, mass of the molecules", CYAN, 25), callout("6 km", ERR, 27, head="At 100 km"), callout("64 km", AMBER, 27, head="At 500 km"), callout("268 km", OKAY, 27, head="At 1000 km"), gap=0.3)
        self.show([p, p.line(ATMO[:, 2], ATMO[:, 0], CYAN, 3), p.dots(ATMO[:, 2], ATMO[:, 0], CYAN, 0.06)])
        t.at("It increases with", led[0])
        for s, k, c, m in (("it is about six", 0, ERR, led[1]), ("sixty-four at", 13, AMBER, led[2]), ("two hundred and sixty-eight", 18, OKAY, led[3])):
            t.at(s, p.dots([ATMO[k, 2]], [ATMO[k, 0]], c, 0.12), m)

    def p_atm_4(self, t):
        assert len(ATMO) == 19 and all(abs(ATMO[k, 1] * np.exp(-(ATMO[k + 1, 0] - ATMO[k, 0]) / ATMO[k, 2]) / ATMO[k + 1, 1] - 1) < 0.004 for k in range(18))
        f = lambda x: rf"${x / 10 ** np.floor(np.log10(x)):.3f} \cdot 10^{{{int(np.floor(np.log10(x)))}}}$"                                                           # noqa: E731
        rows = [[f"{int(ATMO[k, 0])}", f(ATMO[k, 1]), f"{ATMO[k, 2]:g}"] for k in (0, 7, 11, 13, 18)]
        tab = self._table(["Base altitude, km", "Base density, kg/m³", "Scale height, km"], rows, align="lrr", size=26, dy=0.68, width=12.0, at=(-6.0, 2.4))
        self.show([tab.head])
        t.at("Each band has", *tab.r)
        t.at("The table has nineteen", callout("19 rows from 100 to 1000 km, 5 of them shown", CYAN, 27)(5.8).move_to([-3.1, -2.6, 0]))
        t.at("The parameters are", callout("Almost continuous at the limits of the bands", OKAY, 27)(5.8).move_to([3.1, -2.6, 0]))

    def p_atm_5(self, t):
        h = np.arange(100, 1001, 5.0)
        r = rho(150) / rho(1000)
        assert 6e5 < r < 7e5
        p = Plot(self.FIG, (-15, -6), (100, 1000), "Density, kg/m³", "Altitude, km", [-15, -13, -11, -9, -7], [100, 200, 400, 600, 800, 1000], logx=True)
        led = self.ledger(self.TXT, callout("Straight line in each band", CYAN, head="Logarithmic axis"), callout("Scale height", AMBER, head="Slope"), callout("Almost six orders of magnitude", ERR, head="150 to 1000 km"), gap=0.6)
        self.show([p, p.line(rho(h), h, CYAN, 5)])
        t.at("In each band the curve", p.dots(ATMO[:, 1], ATMO[:, 0], AMBER, 0.06), led[0])
        t.at("its slope belongs", led[1])
        t.at("Between one hundred", led[2], p.dots([rho(150), rho(1000)], [150, 1000], ERR, 0.12))

    def p_atm_6(self, t):
        assert round(np.exp(21.385 / 63.822), 1) == 1.4
        tab = self._table(["Definition of the altitude", "Reference"], [["Original model", "Above the ellipsoid"], ["This course", "Distance from the centre minus R"]], align="ll", size=27, dy=1.0, width=13.0, colors={0: CYAN, 1: AMBER}, at=(-6.5, 2.0))
        self.show([tab.head])
        t.at("The original model uses", tab.r[0])
        t.at("The course uses", tab.r[1])
        t.at("Above the poles the", callout("21 km", ERR, 30, head="Difference above the poles")(6.0).move_to([-3.45, -1.8, 0]))
        t.at("this corresponds to", callout("Factor of 1.4 in the density", ERR, 28, head="At 550 km")(6.0).move_to([3.45, -1.8, 0]))

    def p_atm_7(self, t):
        self.steps(t, (("", label("Typical errors of an implementation", CYAN, 28, weight="BOLD")), ("Altitude and scale height", bullet("Altitude and scale height in kilometres, state in metres", size=28)), ("The search for the", bullet("Search for the band at the limits and outside the table", size=28)), ("And a table with", bullet("Unit of the density: factor of 1000", size=28)), ("A unit test covers", callout("Unit test for all three cases", OKAY, 29))), gap=0.55)

    def p_atm_8(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.8, 1.9), label("Advantages", OKAY, 27, weight="BOLD"), bullet("No input data, fast"), bullet("Analytical integrals in special cases"), bullet("Design studies, tests of software"))
        b = self.ledger((R_[0], R_[1], -2.8, 1.9), label("Not contained", ERR, 27, weight="BOLD"), bullet("Time and season"), bullet("Latitude"), bullet("Solar activity"))
        self.show([a[0]])
        t.at("It needs no input", a[1])
        t.at("its integrals can be", a[2])
        t.at("It is suitable for", a[3])
        t.at("It contains no dependence", b[0], b[1])
        t.at("on latitude or", b[2], b[3])

    def p_atm_9(self, t):
        self.steps(t, (("", eq(r"\rho(h) = \rho_0\, e^{-(h - h_0)/H}", size=72, color=AMBER)), ("The scale height describes", callout("6 km at 100 km altitude, 268 km at 1000 km", CYAN, 30, head="Scale height")), ("The course uses", callout("Static, 19 bands", DIM, 30, head="Model of the course"))), self.KEY, 0.6)

    # -- 4 variability --------------------------------------------------------------------------------------------------------------------------
    def p_var_1(self, t):
        a = node("Extreme ultraviolet\nradiation", 3.7, 1.2, AMBER, at=(-4.7, 1.4, 0), size=25)
        b = node("Charged particles,\nmagnetic field", 3.7, 1.2, ERR, at=(-4.7, -0.7, 0), size=25)
        c = node("Warmer\natmosphere", 2.8, 1.3, INK, at=(0.3, 0.35, 0), size=26)
        d = node("Higher density at\na fixed altitude", 3.5, 1.3, CYAN, at=(4.85, 0.35, 0), size=25)
        self.show([])
        t.at("Extreme ultraviolet radiation", a, link(a, c, via=None), c)
        t.at("Charged particles heat", b, link(b, c))
        t.at("A warmer atmosphere", callout("Expansion raises denser layers", AMBER, 28)(8.5).move_to([0, -2.4, 0]))
        t.at("At a fixed altitude", link(c, d), d)

    def p_var_2(self, t):
        self.steps(t, (("", callout("Absorbed before it reaches the ground", ERR, 29, head="Ultraviolet radiation")), ("A substitute is", eq(r"F_{10.7}", size=62, color=AMBER, cap="Solar radio flux, wavelength 10.7 cm")), ("is given in solar flux", eq(r"1\ \text{SFU} = 10^{-22}\ \mathrm{W/(m^2\,Hz)}", size=42, cap="Unit")), ("Typical values range", callout("70 (low activity) to more than 300 (very high activity)", CYAN, 29, head="Typical values, solar flux units"))), gap=0.4)

    def p_var_3(self, t):
        h = np.arange(150, 801, 10.0)
        p = Plot(self.FIG, (-15, -8), (100, 800), "Density, kg/m³", "Altitude, km", [-15, -13, -11, -9], [100, 200, 300, 400, 500, 600, 700, 800], logx=True)
        assert np.all((msis(h[h >= 200], 70) < rho(h[h >= 200])) & (rho(h[h >= 200]) < msis(h[h >= 200], 200)))
        led = self.ledger(self.TXT, callout("Static model of the course", CYAN, 25), callout("NRLMSIS 2.1, global mean", DIM, 25), callout("70 units, low activity", OKAY, 25, head="Left curve"), callout("200 units, high activity", ERR, 25, head="Right curve"), gap=0.35)
        self.show([p, p.line(rho(h), h, CYAN, 4), led[0]])
        t.at("an empirical model", led[1])
        t.at("The two outer curves", p.line(msis(h, 70), h, OKAY, 5), p.line(msis(h, 200), h, ERR, 5), led[2], led[3])

    def p_var_4(self, t):
        q = {h: msis(h, 200) / msis(h, 70) for h in (300, 400, 550)}
        assert round(q[300]) == 4 and round(q[400]) == 9 and round(q[550]) == 20
        x = np.arange(150, 801, 10.0)
        p = Plot(self.FIG, (0, 25), (100, 800), "Density at 200 units / density at 70 units", "Altitude, km", [0, 5, 10, 15, 20, 25], [100, 200, 300, 400, 500, 600, 700, 800])
        led = self.ledger(self.TXT, callout("Factor 4", OKAY, 29, head="300 km"), callout("Factor 9", AMBER, 29, head="400 km"), callout("Factor 20", ERR, 29, head="550 km"), callout("Always state the activity", CYAN, 25), gap=0.4)
        self.show([p, Create(p.line(msis(x, 200) / msis(x, 70), x, CYAN, 5))])
        for s, k, c, m in (("At three hundred", 300, OKAY, led[0]), ("at four hundred", 400, AMBER, led[1]), ("at five hundred", 550, ERR, led[2])):
            t.at(s, p.dots([q[k]], [k], c, 0.12), m)
        t.at("A statement about", led[3])

    def p_var_5(self, t):
        x = np.linspace(0, 22, 400)
        y = 70 + 85 * (1 - np.cos(2 * np.pi * (x / 11) ** 1.0)) / 1 * (0.75 + 0.25 * (x < 11))
        p = Plot(self.FIG, (0, 22), (50, 300), "Time, years", "Solar flux, principle", [0, 5, 10, 15, 20], [50, 100, 150, 200, 250, 300])
        led = self.ledger(self.TXT, callout("About 11 years, differs from cycle to cycle", AMBER, head="Cycle"), callout("Maximum or minimum", ERR, head="Mission of five years"), callout("Input parameter of the analysis", CYAN, head="Start date"), gap=0.6)
        self.show([p, Create(p.line(x, y, AMBER, 5)), led[0]])
        t.at("The length and the maximum", p.tag("cycle 1", 5.5, 252, AMBER, UP, 0.1, 21), p.tag("cycle 2", 16.5, 210, AMBER, UP, 0.1, 21))
        P = lambda a: Rectangle(width=p.at(a + 5, 0)[0] - p.at(a, 0)[0], height=p.y1 - p.y0, stroke_width=0, fill_color=ERR if a == 3 else OKAY, fill_opacity=0.18).move_to([(p.at(a, 0)[0] + p.at(a + 5, 0)[0]) / 2, (p.y0 + p.y1) / 2, 0])                                   # noqa: E731
        t.at("A mission of five", P(3), P(8.6), led[1])
        t.at("The start date", led[2])

    def p_var_6(self, t):
        r = max(HOURS) / min(HOURS)
        assert 4.7 < r < 4.9 and HOURS.index(max(HOURS)) == 15
        p = Plot(self.FIG, (0, 24), (0, 5), "Local time, h", "Density at 550 km, 10⁻¹³ kg/m³", [0, 4, 8, 12, 16, 20, 24], [0, 1, 2, 3, 4, 5])
        led = self.ledger(self.TXT, callout("Afternoon, 14 to 15 h", ERR, 27, head="Maximum"), callout("Early morning", OKAY, 27, head="Minimum"), callout("Almost 5", AMBER, 28, head="Ratio, 550 km, equator"), callout("Once per revolution", CYAN, 25), gap=0.4)
        self.show([p, Create(p.line(range(25), HOURS + HOURS[:1], CYAN, 5))])
        t.at("The maximum is", p.dots([15], [max(HOURS)], ERR, 0.12), led[0])
        t.at("the minimum in the", p.dots([5], [min(HOURS)], OKAY, 0.12), led[1])
        t.at("the empirical model gives", led[2])
        t.at("A satellite crosses", led[3])

    def p_var_7(self, t):
        self.steps(t, (("", callout("Magnetic storm: effect within hours", ERR, 29)), ("In February twenty", callout("49 satellites launched into a very low initial orbit", CYAN, 29, head="February 2022")), ("Thirty-eight of them", callout("38 satellites", ERR, 30, head="Lost")), ("Simulations of this", callout("+50 % to +125 % between 200 and 400 km", AMBER, 29, head="Density in simulations"))), gap=0.4)

    def p_var_8(self, t):
        tab = self._table(["Task", "Density model"], [["Concept study, comparison of variants", "Static"], ["Operations", "Time-varying, with indices"]], align="ll", size=28, dy=1.1, width=13.0, colors={0: CYAN, 1: AMBER}, at=(-6.5, 1.8))
        self.show([tab.head])
        t.at("A static model is", tab.r[0])
        t.at("For operations a", tab.r[1])
        t.at("Even then the density", callout("Density: largest source of error in both cases", ERR, 28)(13.0).move_to([0, -2.1, 0]))

    def p_var_9(self, t):
        self.steps(t, (("", callout("Heated by solar radiation and magnetic storms: density increases", AMBER, 30, head="Upper atmosphere")), ("At five hundred", callout("More than a factor of 10 at 550 km", ERR, 30, head="Solar cycle"))), self.KEY, 0.8)

    # -- 5 energy -------------------------------------------------------------------------------------------------------------------------------------
    def p_ene_1(self, t):
        self.steps(t, (("", eq(r"\dot E = \mathbf v \cdot \mathbf a_D < 0", size=74, color=AMBER, cap="Power of the drag per unit of mass")), ("The drag acts", callout("Almost exactly against the velocity", CYAN, 29, head="Direction")), ("The total energy of", callout("No longer constant, decreases continuously", ERR, 29, head="Total energy"))), gap=0.7)

    def p_ene_2(self, t):
        self.steps(t, (("", eq(r"E = -\frac{\mu}{2a}", size=70, cap="Two-body orbit")), ("Less energy means", callout("Less energy: smaller semi-major axis", AMBER, 30)), ("If the power is known", eq(r"\dot E \ \longrightarrow\ \dot a", size=60, color=AMBER)), ("In the lesson you", callout("Derivation D6: decay rate of a circular orbit", CYAN, 29, head="Your task"))), gap=0.55)

    def p_ene_3(self, t):
        x = np.arange(200, 801, 5.0)
        v = [decay(h) * DAY for h in (300, 400, 550)]
        assert round(v[0], -2) == 1100 and round(v[1], -1) == 170 and round(v[2]) == 14
        p = Plot(self.FIG, (200, 800), (-1, 5), "Altitude, km", "Decay, m/day", [200, 300, 400, 500, 600, 700, 800], [-1, 0, 1, 2, 3, 4, 5], logy=True)
        led = self.ledger(self.TXT, callout("About 1 km per day", ERR, 28, head="300 km"), callout("170 m per day", AMBER, 28, head="400 km"), callout("14 m per day", OKAY, 28, head="550 km"), gap=0.6)
        self.show([p, Create(p.line(x, decay(x) * DAY, CYAN, 5))])
        for s, h, y, c, m in zip(("At three hundred", "at four hundred", "at five hundred"), (300, 400, 550), v, (ERR, AMBER, OKAY), led):
            t.at(s, p.dots([h], [y], c, 0.12), m)

    def p_ene_4(self, t):
        d = np.sqrt(MU / (RE + 400e3)) - np.sqrt(MU / A)
        assert round(d) == 83
        x = np.arange(300, 601, 5.0)
        p = Plot(self.FIG, (300, 600), (7500, 7800), "Altitude, km", "Velocity in a circular orbit, m/s", [300, 400, 500, 600], [7500, 7600, 7700, 7800])
        led = self.ledger(self.TXT, callout("83 m/s faster", AMBER, 30, head="400 km against 550 km"), callout("Force against the motion, higher velocity", ERR, head="Drag paradox"), callout("Energy balance", OKAY, head="Explanation"), gap=0.6)
        self.show([p, p.line(x, np.sqrt(MU / (RE + x * 1e3)), CYAN, 5)])
        t.at("A satellite at four", p.dots([400, 550], [np.sqrt(MU / (RE + 400e3)), np.sqrt(MU / A)], AMBER, 0.12), led[0])
        t.at("A force against", led[1])
        t.at("the energy balance", led[2])

    def p_ene_5(self, t):
        o = np.array([-5.6, -0.2, 0])
        def bar(x, h, c, s, v):
            r = Rectangle(width=1.05, height=abs(h), stroke_width=0, fill_color=c, fill_opacity=0.85).move_to(o + np.array([x, h / 2, 0]))
            return VGroup(r, label(v, c, 28, weight="BOLD").move_to(o + np.array([x, h + 0.35 * np.sign(h), 0])), label(s, INK, 23).move_to(o + np.array([x, -0.32 * np.sign(h), 0])))
        led = self.ledger(self.TX, eq(r"E_{\text{pot}} = -2\,E_{\text{kin}}", size=52, color=AMBER, cap="Circular orbit"), callout("Twice the energy that the drag removes", OKAY, head="Loss of altitude provides"), gap=0.8)
        self.show([Line(o + 0.9 * LEFT, o + 5.7 * RIGHT, color=DIM, stroke_width=3), led[0]])
        t.at("If the total energy", bar(0, -1.0, ERR, "total", "−1"))
        t.at("the potential energy decreases", bar(2.4, -2.0, CYAN, "potential", "−2"))
        t.at("the kinetic energy increases", bar(4.8, 1.0, OKAY, "kinetic", "+1"))
        t.at("The loss of altitude", led[1])

    def p_ene_6(self, t):
        o, g = np.array([-3.4, 0.6, 0]), 12 * D
        u, n = np.array([np.cos(g), -np.sin(g), 0]), np.array([-np.sin(g), -np.cos(g), 0])
        led = self.ledger(self.TX, callout("Very flat spiral, slightly downwards", CYAN, head="Path"), eq(r"g_\parallel = 2\,a_D", size=54, color=OKAY, cap="Gravity along the path"), callout("Acceleration by the difference", AMBER, head="Result"), gap=0.6)
        self.show([DashedLine(o - 2.9 * u, o + 2.9 * u, color=CYAN, stroke_width=3), Dot(o, 0.14, color=INK), label("path, inclination drawn too large", DIM, 20).move_to([-3.4, 2.1, 0]), led[0]])
        t.at("Gravity then has", arrow2(o, o + 2.6 * DOWN, GREYN, 6), label("gravity", GREYN, 23).move_to(o + np.array([0.75, -2.3, 0])), arrow2(o, o + 2.0 * u, OKAY, 7), label("component of gravity", OKAY, 22).move_to(o + np.array([1.75, 0.25, 0])))
        t.at("this component is exactly", arrow2(o, o - 1.0 * u, ERR, 7), label("drag", ERR, 23).move_to(o + np.array([-0.95, 0.65, 0])), led[1])
        t.at("The satellite is accelerated", led[2])

    def _ahead(self, h, d, f=1.0):
        a = RE + h * 1e3
        return f * 0.5 * 1.5 * np.sqrt(MU / a ** 3) * decay(h) * (d * DAY) ** 2 / 1e3

    def p_ene_7(self, t):
        assert round(self._ahead(400, 1)) == 12 and round(self._ahead(400, 7), -1) == 600
        x = np.linspace(0, 7, 100)
        p = Plot(self.FIG, (0, 7), (0, 600), "Time, days", "Position ahead of the orbit without drag, km", [0, 1, 2, 3, 4, 5, 6, 7], [0, 100, 200, 300, 400, 500, 600])
        led = self.ledger(self.TXT, callout("Shorter period: satellite moves ahead", CYAN, head="Lower orbit"), callout("Square of the time", AMBER, 28, head="Growth"), callout("12 km after 1 day, 600 km after 1 week", ERR, 27, head="400 km"), gap=0.6)
        self.show([p])
        t.at("A lower orbit has", led[0])
        t.at("This deviation grows", Create(p.line(x[x < 6.98], self._ahead(400, x[x < 6.98]), AMBER, 5)), led[1])
        t.at("At four hundred", led[2])

    def p_ene_8(self, t):
        self.steps(t, (("", eq(r"E(t_2) - E(t_1) = \int_{t_1}^{t_2} \mathbf v \cdot \mathbf a_D\ \mathrm dt", size=62, color=AMBER, cap="Test of the implementation")), ("The test contains", callout("Direction of the drag, relative velocity, units", OKAY, 29, head="Contained in the test")), ("It fails if", callout("Wrong sign, energy without the J2 part", ERR, 29, head="Fails with"))), gap=0.7)

    def p_ene_9(self, t):
        self.steps(t, (("", callout("Semi-major axis decreases, velocity of a circular orbit increases", AMBER, 30, head="Drag removes energy")), ("The deviation along", callout("Grows with the square of the time", ERR, 30, head="Deviation along the track"))), self.KEY, 0.8)

    # -- 6 eccentric orbits -----------------------------------------------------------------------------------------------------------------------------
    def _ellipse(self, ra, rp, col, sw=5, k=1.0, o=(-1.75, -0.4), op=1.0):
        a, e = (ra + rp) / 2, (ra - rp) / (ra + rp)
        th = np.linspace(0, 2 * PI, 181)
        r = a * (1 - e * e) / (1 + e * np.cos(th))
        return VMobject(color=col, stroke_width=sw, stroke_opacity=op).set_points_as_corners([np.array([o[0] + k * x * np.cos(y), o[1] + k * x * np.sin(y), 0]) for x, y in zip(r, th)])

    def p_ecc_1(self, t):
        a, e = RE + 875e3, 625e3 / (RE + 875e3)
        _, _, E, w = turn(a, e)
        s = w[(E < PI / 6) | (E > 11 * PI / 6)].sum() / w.sum()
        assert 0.91 < s < 0.94
        x = np.degrees(np.where(E > PI, E - 2 * PI, E))
        j = np.argsort(x)
        p = Plot(self.FIG, (-180, 180), (0, 1), "Eccentric anomaly from the perigee, deg", "Loss of energy relative to the maximum", [-180, -90, 0, 90, 180], [0, 0.25, 0.5, 0.75, 1])
        led = self.ledger(self.TXT, callout("Largest density and velocity", ERR, head="Perigee"), callout("250 km × 1500 km", CYAN, 28, head="Orbit"), callout("More than 90 % in one sixth of the orbit", AMBER, head="Loss of energy"), gap=0.6)
        self.show([p])
        t.at("The density and the", led[0])
        t.at("We take an orbit", Create(p.line(x[j], (w / w.max())[j], CYAN, 5)), led[1])
        b = Rectangle(width=p.at(30, 0)[0] - p.at(-30, 0)[0], height=p.y1 - p.y0, stroke_width=0, fill_color=AMBER, fill_opacity=0.2).move_to([p.at(0, 0)[0], (p.y0 + p.y1) / 2, 0])
        t.at("More than ninety", b, led[2])

    def p_ecc_2(self, t):
        o = np.array([-1.75, -0.4, 0])
        led = self.ledger(self.TX, callout("Lowers the apogee", AMBER, 28, head="Braking at the perigee"), callout("Almost unchanged", OKAY, 28, head="Perigee"), callout("Circular orbit, then fast decay", ERR, 28, head="Result"), gap=0.6)
        self.show([Circle(radius=0.95, stroke_color="#3d6f9e", stroke_width=4, fill_color="#12304d", fill_opacity=1).move_to(o), self._ellipse(4.3, 1.25, CYAN), label("not to scale", DIM, 20).move_to([-3.6, -3.05, 0])])
        t.at("lowers the opposite side", arrow2(o + 1.25 * RIGHT, o + 1.25 * RIGHT + 0.9 * DOWN, ERR, 6), *[self._ellipse(r, 1.25, CYAN, 3, op=0.65) for r in (3.4, 2.6)], led[0])
        t.at("The perigee itself", Dot(o + 1.25 * RIGHT, 0.11, color=OKAY), led[1])
        t.at("Only when it is", self._ellipse(1.3, 1.25, ERR, 4), led[2])

    def p_ecc_3(self, t):
        x, lo, hi = shrink()
        k = np.argmin(abs(x - x[-1] / 2))
        assert 770 < x[-1] < 785 and round(hi[k], -2) == 1100 and 7 < 250 - lo[k] < 10
        p = Plot(self.FIG, (0, 800), (0, 1600), "Time, days", "Altitude, km", [0, 200, 400, 600, 800], [0, 400, 800, 1200, 1600])
        led = self.ledger(self.TXT, callout("780 days", AMBER, 29, head="Lifetime"), callout("1500 to 1100 km", CYAN, 27, head="Apogee after half the time"), callout("Lower by 8 km", OKAY, 28, head="Perigee after half the time"), callout("Last weeks: steep fall", ERR, 25), gap=0.35)
        self.show([p, Create(p.line(x, hi, CYAN, 5)), Create(p.line(x, lo, OKAY, 5)), p.tag("apogee", 210, hi[np.argmin(abs(x - 210))], CYAN, UP, 0.2, 22), p.tag("perigee", 210, 245, OKAY, DOWN, 0.15, 22)])
        t.at("The lifetime is about", led[0])
        t.at("the apogee has decreased", p.dots([x[k]], [hi[k]], CYAN, 0.12), led[1])
        t.at("but the perigee by", p.dots([x[k]], [lo[k]], OKAY, 0.12), led[2])
        t.at("In the last weeks", led[3])

    def p_ecc_4(self, t):
        self.steps(t, (("", callout("Determines the lifetime, and is variable", CYAN, 29, head="Altitude of the perigee")), ("In orbits with a high", callout("Periodic change by the Sun and the Moon", AMBER, 29, head="High apogee")), ("The initial orientation", callout("Can shorten the lifetime or extend it", ERR, 29, head="Initial orientation")), ("A model with drag", note("Drag alone isn't sufficient for these orbits.", INK, 27))), gap=0.45)

    def p_ecc_5(self, t):
        self.steps(t, (("", label("Deliberate use of the effect", CYAN, 28, weight="BOLD")), ("A rocket stage in", callout("Low perigee: removal without further propellant", OKAY, 29, head="Rocket stage in a transfer orbit")), ("A spacecraft can", callout("Apogee lowered in the upper atmosphere: time instead of propellant", AMBER, 29, head="Aerobraking"))), gap=0.7)

    def p_ecc_6(self, t):
        self.steps(t, (("", callout("Acts near the perigee, lowers the apogee", AMBER, 30, head="Drag in an eccentric orbit")), ("The orbit becomes circular", callout("Circular first, then rapid decay", ERR, 30, head="Sequence"))), self.KEY, 0.8)

    # -- 7 lifetime -----------------------------------------------------------------------------------------------------------------------------------------
    def p_life_1(self, t):
        self.steps(t, (("", callout("Slow compared with one revolution", CYAN, 29, head="Decay")), ("The orbit can therefore", callout("Circular at every moment, slowly decreasing radius", OKAY, 29, head="Approximation")), ("The sum over all", eq(r"t_{\text{life}} = \int_{a_{\text{end}}}^{a_0} \frac{\mathrm da}{|\dot a(a)|}", size=64, color=AMBER, cap="Lifetime"))), gap=0.6)

    def p_life_2(self, t):
        x, h = profile()
        k = np.argmin(abs(x - x[-1] / 2))
        assert round(x[-1], 1) == 11.7 and round(h[k]) == 508
        p = Plot(self.FIG, (0, 12), (100, 600), "Time, years", "Altitude, km", [0, 2, 4, 6, 8, 10, 12], [100, 200, 300, 400, 500, 600])
        led = self.ledger(self.TXT, callout("11.7 years", AMBER, 31, head="Lifetime, static model"), callout("Flat, then very steep", CYAN, 27, head="Curve"), callout("508 km", OKAY, 31, head="After half the lifetime"), gap=0.6)
        j = np.unique(np.concatenate([np.arange(0, len(x), 15), [len(x) - 1]]))
        self.show([p, Create(p.line(x[j], h[j], CYAN, 5))])
        t.at("The lifetime with", p.dots([x[-1]], [h[-1]], ERR, 0.11), led[0])
        t.at("The curve is", led[1])
        t.at("After half of", p.dots([x[k]], [h[k]], OKAY, 0.12), led[2])

    def p_life_3(self, t):
        v = [life(h) for h in (300, 400, 500, 600, 700)]
        assert round(v[0] / DAY) == 39 and round(v[1] / DAY / 30.4) == 10 and [round(x / YEAR) for x in v[2:]] == [5, 26, 115]
        tab = self._table(["Initial altitude", "Lifetime"], [["300 km", "39 days"], ["400 km", "10 months"], ["500 km", "5 years"], ["600 km", "26 years"], ["700 km", "115 years"]], align="lr", size=30, dy=0.82, width=10.4, colors={0: ERR, 1: ERR, 2: AMBER, 3: CYAN, 4: OKAY}, at=(-5.2, 2.2))
        self.show([tab.head])
        for i, s in enumerate(("At three hundred", "at four hundred", "at five hundred", "at six hundred", "at seven hundred")):
            t.at(s, tab.r[i])
        t.at("Each step of", note("Reference satellite, static model", DIM, 24)(10.0).move_to([-5.2, -2.95, 0], aligned_edge=LEFT))

    def p_life_4(self, t):
        assert round(life(200) / DAY) == 2
        self.steps(t, (("", callout("Almost irrelevant for the lifetime", CYAN, 29, head="Final altitude")), ("From two hundred", callout("2 days", AMBER, 31, head="From 200 km to the end")), ("For this reason the", note("Simplifications at the end of the decay have little influence.", DIM, 26)), ("The error of the", callout("From the first years near the initial altitude", ERR, 29, head="Error of the result"))), gap=0.6)

    def p_life_5(self, t):
        d = decay(550) * DAY
        assert round(d, 1) == 14.5 and round(63822 / d / 365.25) == 12
        self.steps(t, (("", eq(r"t_{\text{life}} \approx \frac{H}{|\dot a_0|}", size=56, color=AMBER, cap="Estimate")), ("For the reference satellite", eq(r"\frac{63.8\ \mathrm{km}}{14.5\ \mathrm{m/day}} = 12\ \text{years}", size=50, cap="Reference satellite")), ("The numerical integration", callout("11.7 years", OKAY, 30, head="Numerical integration"))), gap=0.6)

    def p_life_6(self, t):
        assert abs(life(550, 200) / life(550) - 2) < 1e-9
        self.steps(t, (("", eq(r"t_{\text{life}} \sim \frac{B}{\rho}", size=74, color=AMBER, cap="Proportionality")), ("A satellite with twice", callout("Lifetime × 2", OKAY, 30, head="Twice the mass, same area")), ("If the density is twice", callout("Lifetime ÷ 2", ERR, 30, head="Twice the density at all altitudes"))), gap=0.6)

    def p_life_7(self, t):
        self.steps(t, (("", label("Verification", CYAN, 28, weight="BOLD")), ("For a single exponential", callout("Analytical solution (derivation D7)", AMBER, 29, head="One exponential law")), ("For the full table", callout("Numerical propagation over a few days", CYAN, 29, head="Full table")), ("The step in altitude", callout("Reduced until the result no longer changes", OKAY, 29, head="Step in altitude"))), gap=0.45)

    def p_life_8(self, t):
        self.steps(t, (("", eq(r"t_{\text{life}} = \int \frac{\mathrm da}{|\dot a|} \approx \frac{H}{|\dot a_0|}", size=70, color=AMBER)), ("Most of the time", callout("Most of the time near the initial altitude", CYAN, 30))), self.KEY, 0.9)

    # -- 8 design -----------------------------------------------------------------------------------------------------------------------------------------------
    def p_dsg_1(self, t):
        self.steps(t, (("", label("Sources of the uncertainty", CYAN, 28, weight="BOLD")), ("The largest contribution", callout("Prediction of the solar flux, density model", ERR, 29, head="Largest contribution")), ("The drag coefficient and", callout("Drag coefficient, mean area", AMBER, 29, head="Further contributions")), ("Near the end", callout("Tumbling, unknown area", DIM, 29, head="Last phase"))), gap=0.5)

    def p_dsg_2(self, t):
        q = [life(550, f=f, end=150) / YEAR for f in (200, 70)]
        assert round(q[0]) == 5 and round(q[1]) == 79
        tab = self._table(["Reference satellite, 550 km", "Lifetime"], [["NRLMSIS 2.1, 200 units", "5 years"], ["Static model of the course", "12 years"], ["NRLMSIS 2.1, 70 units", "79 years"]], align="lr", size=30, dy=0.98, width=12.0, colors={0: ERR, 1: CYAN, 2: OKAY}, at=(-6.0, 2.1))
        self.show([tab.head, tab.r[1]])
        t.at("At high activity", tab.r[0])
        t.at("at low activity", tab.r[2])
        t.at("The report must", callout("Report: assumed activity and range", AMBER, 28)(12.0).move_to([0, -2.4, 0]))

    def p_dsg_3(self, t):
        self.steps(t, (("", label("Time in orbit after the end of the mission, below 2000 km", CYAN, 27, weight="BOLD")), ("For many years twenty-five", callout("25 years", AMBER, 32, head="Earlier guideline")), ("In the United States", callout("5 years", ERR, 32, head="FCC, United States, since 2024"))), gap=0.75)

    def p_dsg_4(self, t):
        q = [brentq(lambda h: life(h, b) - 5 * YEAR, 350, 750) for b in (50, 100, 200)]
        assert [round(x) for x in q] == [540, 499, 459]
        tab = self._table(["Ballistic coefficient", "Altitude for 5 years"], [["50 kg/m²", "540 km"], ["100 kg/m² (reference)", "499 km"], ["200 kg/m²", "459 km"]], align="lr", size=30, dy=0.98, width=12.0, colors={0: OKAY, 1: AMBER, 2: ERR}, at=(-6.0, 2.1))
        self.show([tab.head])
        t.at("five years correspond", tab.r[1])
        t.at("With half the", tab.r[0])
        t.at("with twice the value", tab.r[2])
        t.at("Our satellite at", callout("Reference satellite at 550 km: further measure required", ERR, 28)(12.0).move_to([0, -2.4, 0]))

    def p_dsg_5(self, t):
        r2 = RE + 400e3
        at = (A + r2) / 2
        dv = np.sqrt(MU / A) - np.sqrt(MU * (2 / A - 1 / at)) + np.sqrt(MU * (2 / r2 - 1 / at)) - np.sqrt(MU / r2)
        assert round(dv) == 83 and round(life(400) / DAY / 30.4) == 10
        self.steps(t, (("", callout("Manoeuvre at the end of the mission", CYAN, 30, head="Measure 1")), ("Lowering the circular", eq(r"550\ \mathrm{km} \to 400\ \mathrm{km}:\quad \Delta v = 83\ \mathrm{m/s}", size=54, color=AMBER)), ("The remaining lifetime", callout("10 months", OKAY, 30, head="Remaining lifetime")), ("The propellant has", callout("Propellant reserved, propulsion still working", ERR, 29, head="Condition"))), gap=0.42)

    def p_dsg_6(self, t):
        q = [life(550, 110 / 2.2 / x) / YEAR for x in (0.5, 2, 4)]
        assert [round(x, 1) for x in q] == [11.7, 2.9, 1.5]
        tab = self._table(["Area", "Lifetime from 550 km"], [["0.5 m²", "11.7 years"], ["2 m²", "2.9 years"], ["4 m²", "1.5 years"]], align="lr", size=30, dy=0.98, width=12.0, colors={0: ERR, 1: AMBER, 2: OKAY}, at=(-6.0, 2.1))
        self.show([tab.head])
        t.at("A drag sail is", tab.r[0])
        t.at("With an area of", tab.r[1])
        t.at("with four square metres", tab.r[2])
        t.at("It needs no propellant", callout("Drag sail: no propellant, reliable deployment required", CYAN, 28, head="Measure 2")(12.0).move_to([0, -2.45, 0]))

    def p_dsg_7(self, t):
        v = [acc(h) * YEAR for h in (350, 450, 550)]
        assert [round(x) for x in v] == [89, 15, 3] and round(msis(550, 200) / rho(550), 1) == 2.5
        x = np.arange(300, 701, 5.0)
        p = Plot(self.FIG, (300, 700), (-1, 3), "Altitude, km", "Velocity change per year, m/s", [300, 400, 500, 600, 700], [-1, 0, 1, 2, 3], logy=True)
        led = self.ledger(self.TXT, callout("89 m/s", ERR, 29, head="350 km"), callout("15 m/s", AMBER, 29, head="450 km"), callout("3 m/s", OKAY, 29, head="550 km"), callout("High activity: × 2.5 at 550 km", CYAN, 24), gap=0.4)
        self.show([p, Create(p.line(x, acc(x) * YEAR, CYAN, 5))])
        for s, h, y, c, m in zip(("eighty-nine metres", "fifteen at four", "three at five"), (350, 450, 550), v, (ERR, AMBER, OKAY), led):
            t.at(s, p.dots([h], [y], c, 0.12), m)
        t.at("At high solar", led[3])

    def p_dsg_8(self, t):
        q = [self._ahead(400, d, 0.2) for d in (1, 3)]
        assert round(q[0], 1) == 2.5 and round(q[1]) == 22
        self.steps(t, (("", callout("Density wrong by 20 %, orbit at 400 km", CYAN, 29, head="Example")), ("the predicted position", eq(r"\text{1 day: } 2.5\ \mathrm{km}, \qquad \text{3 days: } 22\ \mathrm{km}", size=54, color=ERR, cap="Error of the predicted position")), ("The ballistic coefficient", callout("Estimated from tracking data, updated regularly", OKAY, 29, head="Ballistic coefficient"))), gap=0.7)

    def p_dsg_9(self, t):
        self.steps(t, (("", callout("Depends mainly on the solar activity: report a range", ERR, 30, head="Lifetime")), ("The altitude, the", callout("Altitude, ballistic coefficient, disposal measure", AMBER, 30, head="Limit of five years"))), self.KEY, 0.8)

    # -- summary ----------------------------------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", eq(r"\mathbf a_D = -\frac12\,\frac{\rho}{B}\,v_{\text{rel}}\,\mathbf v_{\text{rel}}", size=62, color=AMBER)), ("The ballistic coefficient", callout("Ballistic coefficient B", CYAN, 29, head="Satellite")), ("The density decreases", callout("Exponential with the altitude; solar activity changes it by more than a factor of 10", ERR, 29, head="Density"))), gap=0.6)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Shrinks and becomes faster", AMBER, 30, head="Circular orbit")), ("An eccentric orbit", callout("Loses altitude at the apogee first", CYAN, 30, head="Eccentric orbit")), ("The lifetime is", callout("Time near the initial altitude, uncertainty of the density", ERR, 30, head="Lifetime"))), gap=0.6)

    def p_recap_3(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.8, 1.9), label("Implementation", CYAN, 27, weight="BOLD"), bullet("Density, drag acceleration"), bullet("Derivative function with J2 and drag"), bullet("Decay rate, lifetime"))
        b = self.ledger((R_[0], R_[1], -2.8, 1.9), label("Derivation", CYAN, 27, weight="BOLD"), bullet("Decay rate"), bullet("Analytical lifetime"), bullet("Comparison with the propagator"))
        self.show([a[0]])
        t.at("you implement the density", a[1])
        t.at("the extended derivative", a[2])
        t.at("the decay rate and the lifetime", a[3])
        t.at("On paper you derive", b[0], b[1])
        t.at("the analytical lifetime", b[2])
        t.at("Then you compare", b[3])

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Perturbations of the low orbit complete", CYAN, 29, head="This module so far")), ("The next lecture treats", callout("Published orbital data of real satellites", AMBER, 29, head="Next lecture")), ("They contain mean", note("4.4  TLEs, SGP4 and ground tracks", size=36))), gap=0.7)
