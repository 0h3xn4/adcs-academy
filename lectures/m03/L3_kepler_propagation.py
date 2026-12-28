"""m03.L3 Kepler's equation and propagation: the pictures (script: L3_kepler_propagation.script.md)."""

from functools import lru_cache

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
MU, RE, J2 = 3.986004418e14, 6378137.0, 1.08262668e-3
A, ECC = 26560e3, 0.72                                                     # communication orbit of lecture 3.2
N = np.sqrt(MU / A ** 3)
T = 2 * np.pi / N
r_, v_ = r"\mathbf r", r"\mathbf v"
CM, CE, CN_ = CYAN, AMBER, C2                                              # mean, eccentric and true anomaly
assert round(T / 3600) == 12 and round(np.degrees(N) * 3600, 1) == 30.1


def root(f, a, b):
    """A zero of an increasing function by bisection (slow and safe, only for the pictures)."""
    for _ in range(200):
        m = (a + b) / 2
        a, b = (m, b) if f(m) < 0 else (a, m)
    return (a + b) / 2


def ecc_anomaly(M, e=ECC):
    k = np.floor(M / (2 * np.pi)) * 2 * np.pi
    return k + root(lambda E: E - e * np.sin(E) - (M - k), 0, 2 * np.pi)


def plane_xy(E, a=1.0, e=ECC):
    """Position in the orbital plane, measured from the focus."""
    return np.array([a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E)])


def true_anomaly(E, e=ECC):
    x, y = plane_xy(E, 1.0, e)
    return np.arctan2(y, x) % (2 * np.pi)


def after(t):
    """Eccentric and true anomaly t seconds after the periapsis."""
    E = ecc_anomaly(N * t)
    return E, true_anomaly(E)


def newton(M, e, E, tol=1e-12, most=2000):
    """Newton's method for a general function, here F = E - e sin E - M. Returns all estimates."""
    F, dF, out = (lambda E: E - e * np.sin(E) - M), (lambda E: 1 - e * np.cos(E)), [E]
    while len(out) <= most:
        step = F(out[-1]) / dF(out[-1])
        out.append(out[-1] - step)
        if abs(step) < tol:
            break
    return np.array(out)


@lru_cache(None)
def steps_needed(e):
    M = np.arange(0.5, 180, 0.5)
    return M, np.array([len(newton(m * D, e, m * D)) - 1 for m in M])


def start(a, e, i, raan, argp):
    """State at the periapsis."""
    w = np.array([np.sin(i) * np.sin(raan), -np.sin(i) * np.cos(raan), np.cos(i)])
    n = np.array([np.cos(raan), np.sin(raan), 0.0])
    m = np.cross(w, n)
    p, q = np.cos(argp) * n + np.sin(argp) * m, -np.sin(argp) * n + np.cos(argp) * m
    return p, q, a * (1 - e) * p, np.sqrt(MU / a * (1 + e) / (1 - e)) * q


@lru_cache(None)
def flight(el, step, flat, T_end=86400.0):
    """Numerical integration (Runge-Kutta) from the periapsis. flat: with the flattening of the Earth."""
    _, _, r, v = start(*el)

    def f(x):
        r = x[:3]
        d = np.sqrt(r @ r)
        g = -MU / d ** 3 * r
        if flat:
            z = 5 * r[2] ** 2 / d ** 2
            g = g - 1.5 * J2 * MU * RE ** 2 / d ** 5 * r * np.array([1 - z, 1 - z, 3 - z])
        return np.concatenate([x[3:], g])
    x, out, n = np.concatenate([r, v]), [], int(round(T_end / step))
    for _ in range(n + 1):
        out.append(x)
        a = f(x)
        b = f(x + step / 2 * a)
        c = f(x + step / 2 * b)
        x = x + step / 6 * (a + 2 * b + 2 * c + f(x + step * c))
    return np.arange(n + 1) * step, np.array(out)


def analytic(el, t):
    a, e = el[:2]
    p, q, _, _ = start(*el)
    x, y = plane_xy(ecc_anomaly(np.sqrt(MU / a ** 3) * t, e), a, e)
    return x * p + y * q


COM = (A, ECC, 63.4 * D, 40 * D, 270 * D)
LOW = (RE + 550e3, 1e-3, 97.6 * D, 30 * D, 40 * D)


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    # -- the ellipse with its auxiliary circle ---------------------------------------------------------------------
    def _geo(self, a=2.75, c=(-3.35, -0.35), e=0.6):
        c = np.array([*c, 0.0])
        b = a * np.sqrt(1 - e * e)
        o = VGroup()
        o.a, o.b, o.c, o.e = a, b, c, e
        o.f = c + a * e * RIGHT
        o.el = lambda E: c + np.array([a * np.cos(E), b * np.sin(E), 0])
        o.ci = lambda E: c + a * np.array([np.cos(E), np.sin(E), 0])
        s = np.linspace(0, 2 * np.pi, 181)
        o.ellipse = VMobject(color=INK, stroke_width=4).set_points_as_corners([o.el(x) for x in s])
        o.circle = DashedVMobject(Circle(radius=a, color=DIM, stroke_width=3).move_to(c), num_dashes=70)
        o.earth = Circle(radius=0.2, stroke_color=C3, stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(o.f)
        return o

    # -- introduction -------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 3   Orbital mechanics   |   Lecture 3", CYAN, 25), para("Kepler's equation and propagation", 7.0, 42, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.7, 0], aligned_edge=LEFT)
        q = eq(r"M = E - e\sin E", size=54, color=AMBER)(6).move_to([CX0, -0.8, 0], aligned_edge=LEFT)
        z = eq(r"\mathbf r(t) = f\,\mathbf r_0 + g\,\mathbf v_0", size=54, color=AMBER)(6.4).move_to([CX0, -2.1, 0], aligned_edge=LEFT)
        o = self._geo(2.3, (4.1, -0.5), ECC)
        dots = VGroup(*[Dot(o.el(ecc_anomaly(x)), 0.06, color=AMBER) for x in np.arange(0, 24) * PI / 12])
        self.show([head, o.ellipse, o.earth, dots])
        t.at("derives Kepler's equation", q)
        t.at("to propagate a state vector", z)

    def p_open_2(self, t):
        self.steps(t, (("", label("Position at a given time", CYAN, 28, weight="BOLD")), ("Ground contacts, eclipses", bullet("Ground contacts, eclipses", size=28)), ("manoeuvre times", bullet("Manoeuvre times, pointing commands", size=28)), ("The analytical solution", callout("Direct result for any time", OKAY, 29, head="Analytical solution"))), gap=0.6)

    def p_open_3(self, t):
        tab = Table(["One day in orbit", "Computation"], [["Numerical integration, step 10 s", "34 560 accelerations"], ["Analytical solution", "about 5 iterations"]], align="lr", size=29, dy=1.05, width=12.0, colors={0: ERR, 1: OKAY}).move_to([-6.0, 1.5, 0], aligned_edge=UP + LEFT)
        assert 4 * 86400 // 10 == 34560
        self.show([tab.head])
        t.at("needs more than thirty-four", tab.r[0])
        t.at("The analytical solution needs", tab.r[1])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumptions", CYAN, 27, weight="BOLD"), bullet("Two-body problem"), bullet("Known initial state"), bullet("Ellipse or hyperbola"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Not derived", CYAN, 27, weight="BOLD"), bullet("Parabola"), bullet("Universal variables"), bullet("Perturbations (module 4)"))
        self.show([a[0], a[1], a[2]])
        t.at("The orbit may be", a[3])
        t.at("The parabola and", b[0], b[1], b[2])
        t.at("Perturbations follow", b[3])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("the motion in an eccentric", "the mean anomaly", "the eccentric anomaly", "Kepler's equation", "solve it numerically", "The hyperbola follows", "the propagation of a state", "its verification"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("compute the time", bullet("Compute time from position and position from time", size=28)), ("implement a solver", bullet("Implement a solver for all eccentricities", size=28)), ("propagate a state", bullet("Propagate a state with the Lagrange coefficients", size=28)), ("state the limits", bullet("State the limits of the result", size=28))), self.KEY, 0.5)

    # -- 1 motion -----------------------------------------------------------------------------------------------------
    def p_mot_1(self, t):
        self.steps(t, (("", eq(r"h = r^2\,\dot\nu = \text{const.}", size=56, cap="Angular momentum")), ("The rate is therefore", eq(r"\dot\nu = \frac{h}{r^2}", size=64, color=AMBER, cap="Rate of the true anomaly")), ("In a circular orbit", callout("Circle: constant", CYAN, 28)), ("In an ellipse", callout("Ellipse: largest at the periapsis, smallest at the apoapsis", CYAN, 28))), gap=0.45)

    def p_mot_2(self, t):
        p = A * (1 - ECC ** 2)
        rate = [np.degrees(np.sqrt(MU * p) / x ** 2) * 60 for x in (A * (1 - ECC), A * (1 + ECC))]
        assert round(rate[0], 1) == 4.4 and round(rate[1], 2) == 0.12 and round(rate[0] / rate[1]) == 38
        o = self._geo(2.75, (-3.35, -0.35), ECC)
        led = self.ledger(self.TX, eq(r"a = 26\,560\ \mathrm{km},\quad e = 0.72", size=38), callout("12 h", CYAN, 29, head="Period"), callout("4.4° per minute", ERR, 29, head="Periapsis"), callout("0.12° per minute", OKAY, 29, head="Apoapsis"), gap=0.4)
        dots = VGroup(*[Dot(o.el(ecc_anomaly(x)), 0.06, color=AMBER) for x in np.arange(0, 24) * PI / 12])
        self.show([o.ellipse, o.earth, dots, label("Dots: every 30 minutes", DIM, 22).move_to([-3.35, -2.95, 0])])
        t.at("The semi-major axis is", led[0])
        t.at("the period is", led[1])
        t.at("four point four", Dot(o.el(0), 0.11, color=ERR), led[2])
        t.at("zero point one two", Dot(o.el(PI), 0.11, color=OKAY), led[3])

    def _nu_plot(self):
        h = np.linspace(0, 12, 361)
        nu = np.degrees([after(x * 3600)[1] if x * 3600 < T else 2 * np.pi for x in h])
        p = Plot(self.FIG, (0, 12), (0, 360), "Time since the periapsis, h", "Angle, deg", [0, 2, 4, 6, 8, 10, 12], [0, 90, 180, 270, 360])
        return p, h, nu

    def p_mot_3(self, t):
        nu = np.degrees([after(x * 3600)[1] for x in (1, 2, 3)])
        assert [round(x) for x in (nu[0], nu[1] - nu[0], nu[2] - nu[1])] == [119, 24, 13]
        p, h, y = self._nu_plot()
        assert 85 < np.abs(y - 30.085 * h).max() < 92
        led = self.ledger(self.TXT, callout("119°", CN_, 30, head="First hour"), callout("24°", CN_, 30, head="Second hour"), callout("13°", CN_, 30, head="Third hour"), callout("Error up to 90°", ERR, head="Constant rate"), gap=0.3)
        self.show([p, Create(p.line(h, y, CN_, 5))])
        t.at("After one hour", p.dots([1], [nu[0]], INK, 0.1), led[0])
        t.at("In the second hour", p.dots([2], [nu[1]], INK, 0.1), led[1])
        t.at("in the third by", p.dots([3], [nu[2]], INK, 0.1), led[2])
        t.at("An assumption of", p.line([0, 11.96], [0, 360], ERR, 4, dash=True), led[3])

    def p_mot_4(self, t):
        M = np.linspace(0, 2 * np.pi, 2001)[:-1]
        r = np.array([A * (1 - ECC * np.cos(ecc_anomaly(x))) for x in M])
        assert abs(np.mean(r > RE + 2e7) - 0.73) < 0.005
        self.steps(t, (("", callout("Long time over the northern hemisphere", CYAN, 28, head="Purpose of the orbit")), ("The satellite is above", callout("73 % of the time", AMBER, 31, head="Above 20 000 km")), ("A nadir-pointing satellite", callout("Pitch rate varies by a factor of 38", ERR, 29, head="Nadir-pointing attitude"))), gap=0.6)

    def _swept(self, o, E, color=AMBER):
        return Polygon(o.f, *[o.el(x) for x in np.linspace(0, E, 60)], color=color, stroke_width=2, fill_color=color, fill_opacity=0.35)

    def p_mot_5(self, t):
        o = self._geo()
        E = 1.75
        led = self.ledger(self.TX, eq(r"\nu(t) = \,?", size=54, cap="No closed formula"), eq(r"\frac{\text{area}}{\pi\,a\,b} = \frac{t - t_p}{T}", size=48, color=AMBER, cap="Second law"), callout("Problem of areas", CYAN, 28), gap=0.7)
        self.show([o.ellipse, o.earth, led[0]])
        t.at("The area that is", self._swept(o, E), Dot(o.el(E), 0.1, color=INK), led[1])
        t.at("the time problem becomes", led[2])

    def p_mot_6(self, t):
        self.steps(t, (("", callout("Not uniform in time", ERR, 30, head="True anomaly")), ("The swept area does", callout("Uniform in time", OKAY, 30, head="Swept area"))), self.KEY, 0.9)

    # -- 2 mean anomaly ---------------------------------------------------------------------------------------------------
    def p_mean_1(self, t):
        self.steps(t, (("The mean anomaly M", eq(r"M = n\,(t - t_p)", size=72, color=CM, cap="Mean anomaly")), ("The mean motion is", eq(r"n = \sqrt{\frac{\mu}{a^3}} = \frac{2\pi}{T}", size=54, cap="Mean motion")), ("as derived in", note("t with index p: time of the periapsis passage", DIM, 25))), gap=0.75)

    def p_mean_2(self, t):
        o = self._geo()
        th = ValueTracker(0.0)
        far = o.c
        sat = always_redraw(lambda: Dot(o.el(ecc_anomaly(th.get_value(), o.e)), 0.12, color=CN_))
        mean = always_redraw(lambda: VGroup(Line(far, far + o.a * np.array([np.cos(th.get_value()), np.sin(th.get_value()), 0]), color=CM, stroke_width=4), Dot(far + o.a * np.array([np.cos(th.get_value()), np.sin(th.get_value()), 0]), 0.12, color=CM)))
        led = self.ledger(self.TX, callout("Uniform on a circle, same period", CM, head="Mean anomaly"), callout("Satellite on the ellipse", CN_, head="Real motion"), callout("360° or 2π per revolution", INK, head="Time in the unit of an angle"), gap=0.6)
        self.show([o.ellipse, o.circle, o.earth, sat, mean, led[0], led[1]])
        t.at("It has no direct", th.animate(rate_func=lambda x: x).set_value(2 * np.pi), rt=7)
        t.at("One revolution corresponds", led[2])
        sat.clear_updaters()
        mean.clear_updaters()

    def p_mean_3(self, t):
        tab = Table(["Point", "$M$", "$E$", r"$\nu$"], [["Periapsis", "0°", "0°", "0°"], ["Apoapsis", "180°", "180°", "180°"], ["Between", "same half of the orbit", "", ""]], size=30, dy=1.0, width=10.5, colors={2: OKAY}).move_to([-5.2, 2.0, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("At the periapsis they", tab.r[0])
        t.at("at the apoapsis they", tab.r[1])
        t.at("Between these points", tab.r[2])
        t.at("This property is", callout("Test for an implementation", CYAN, 28)(10.5).move_to([0.05, -2.6, 0]))

    def p_mean_4(self, t):
        p, h, y = self._nu_plot()
        e = 0.01
        d = max(abs((true_anomaly(E, e) - (E - e * np.sin(E)))) for E in np.linspace(0, 6.28, 400))
        assert abs(d / (2 * e) - 1) < 0.01
        led = self.ledger(self.TXT, callout("30.1° per hour", CM, 28, head="Mean motion"), callout("M = 30°,  ν = 119°", CN_, 28, head="After one hour"), eq(r"|\nu - M| \lesssim 2\,e", size=44, cap="Small eccentricity, radians"), gap=0.6)
        self.show([p, p.line(h, y, CN_, 5), p.tag("true anomaly", 3.4, 200, CN_, UP, 0.25, 22)])
        t.at("the mean motion is", Create(p.line([0, 11.96], [0, 360], CM, 5)), p.tag("mean anomaly", 6.9, 290, CM, UP, 0.0, 22), led[0])
        t.at("After one hour", p.dots([1, 1], [30.1, 119], INK, 0.1), led[1])
        t.at("For small eccentricities", led[2])

    def p_mean_5(self, t):
        self.steps(t, (("", callout("Mean anomaly in the two-line element sets", CYAN, 28, head="Orbit data")), ("The mean anomaly can", eq(r"M(t) = M_0 + n\,(t - t_0)", size=56, color=CM, cap="Extrapolation in time")), ("An interface has", callout("Name of the anomaly, unit", ERR, 28, head="Interface document"))), gap=0.6)

    def p_mean_6(self, t):
        self.steps(t, (("", eq(r"M = n\,(t - t_p)", size=76, color=CM)), ("It increases uniformly", callout("Time, not a direction in space", CYAN, 30))), self.KEY, 0.9)

    # -- 3 eccentric anomaly ----------------------------------------------------------------------------------------------------
    def p_ecc_1(self, t):
        self.o = o = self._geo()
        self.show([o.ellipse, o.earth])
        t.at("We draw a circle", o.circle, label("auxiliary circle", DIM, 23).move_to([-0.05, 2.0, 0]))
        t.at("It has the same", Dot(o.c, 0.08, color=INK), Line(o.c, o.ci(2.4), color=INK, stroke_width=4), MathTex("a", font_size=38).move_to((o.c + o.ci(2.4)) / 2 + np.array([-0.2, -0.25, 0])))

    E0 = 1.05

    def _angles(self, o, E=None):
        E = self.E0 if E is None else E
        nu = np.arctan2(*(o.el(E) - o.f)[[1, 0]])
        proj = VGroup(DashedLine([o.ci(E)[0], o.c[1], 0], o.ci(E), color=DIM, stroke_width=3), Dot(o.el(E), 0.11, color=CN_), Dot(o.ci(E), 0.11, color=CE))
        aE = VGroup(Line(o.c, o.ci(E), color=CE, stroke_width=5), Arc(radius=0.75, start_angle=0, angle=E, arc_center=o.c, color=CE, stroke_width=5), MathTex("E", font_size=40, color=CE).move_to(o.c + 1.05 * np.array([np.cos(E / 2), np.sin(E / 2), 0])))
        an = VGroup(Line(o.f, o.el(E), color=CN_, stroke_width=5), Arc(radius=0.5, start_angle=0, angle=nu, arc_center=o.f, color=CN_, stroke_width=5), MathTex(r"\nu", font_size=40, color=CN_).move_to(o.f + 0.75 * np.array([np.cos(nu / 2), np.sin(nu / 2), 0])))
        axis = Line(o.c, o.c + o.a * RIGHT, color=DIM, stroke_width=3)
        return axis, proj, aE, an

    def p_ecc_2(self, t):
        self.o = o = self._geo()
        ax, pr, aE, an = self._angles(o)
        led = self.ledger(self.TX, callout("Vertex: centre of the ellipse", CE, head="Eccentric anomaly E"), callout("Vertex: Earth, focus", CN_, head="True anomaly ν"), gap=0.8)
        self.show([o.ellipse, o.circle, o.earth, Dot(o.c, 0.08, color=INK), ax, pr])
        t.at("The angle at the centre", aE, led[0])
        t.at("The true anomaly is", an, led[1])

    def p_ecc_3(self, t):
        self.o = o = self._geo()
        ax, pr, aE, an = self._angles(o)
        self.el = led = self.ledger((1.4, 6.75, -3.0, 2.3), eq(r"x = a\,(\cos E - e)", size=48, color=C1, cap="From the focus, major axis"), eq(r"y = a\sqrt{1 - e^2}\,\sin E", size=48, color=C3, cap="Perpendicular"), eq(r"r = a\,(1 - e\cos E)", size=52, color=AMBER, cap="Distance"), gap=0.65)
        P = o.el(self.E0)
        self.show([o.ellipse, o.circle, o.earth, ax, pr, aE])
        t.at("The first coordinate", Line(o.f + 0.02 * DOWN, [P[0], o.f[1] - 0.02, 0], color=C1, stroke_width=9), led[0])
        t.at("The second coordinate", Line([P[0], o.f[1], 0], P, color=C3, stroke_width=9), led[1])

    def p_ecc_4(self, t):
        o = self.o
        t.at("It is a times one", Line(o.f, o.el(self.E0), color=AMBER, stroke_width=6), self.el[2])

    def p_ecc_5(self, t):
        self.steps(t, (("", callout("Half-angle formula, derivation D5", DIM, 28, head="Relation of E and ν")), ("For the implementation", eq(r"\cos\nu = \frac{x}{r},\qquad \sin\nu = \frac{y}{r}", size=54, cap="Implementation")), ("a function with two", eq(r"\nu = \mathrm{atan2}\,(y,\ x)", size=56, color=OKAY, cap="Correct quadrant"))), gap=0.65)

    def p_ecc_6(self, t):
        E = PI / 2
        tt = (E - ECC) / N / 3600
        assert round(np.degrees(true_anomaly(E))) == 136 and round(tt, 1) == 1.6 and np.isclose(np.hypot(*plane_xy(E)), 1)
        o = self._geo(2.75, (-3.35, -0.35), ECC)
        ax, pr, aE, an = self._angles(o, E)
        led = self.ledger(self.TX, eq(r"E = 90^\circ", size=48, color=CE), eq(r"r = a", size=48), eq(r"\nu = 136^\circ", size=48, color=CN_), callout("1.6 h", CYAN, 30, head="Time since the periapsis"), gap=0.5)
        self.show([o.ellipse, o.circle, o.earth, ax, pr, aE, led[0]])
        t.at("The distance is equal", led[1])
        t.at("The true anomaly is", an, led[2])
        t.at("the satellite arrives", led[3])

    def p_ecc_7(self, t):
        self.steps(t, (("", callout("Angle at the centre, on the auxiliary circle", CE, 30, head="Eccentric anomaly")), ("Position and distance", eq(r"x = a(\cos E - e),\quad y = a\sqrt{1 - e^2}\sin E,\quad r = a(1 - e\cos E)", size=42, color=AMBER))), self.KEY, 0.9)

    # -- 4 Kepler's equation ------------------------------------------------------------------------------------------------------
    def p_kep_1(self, t):
        o = self._geo()
        led = self.ledger(self.TX, callout("Area since the periapsis", AMBER, head="Required"), eq(r"\frac{b}{a} = \sqrt{1 - e^2}", size=50, cap="Compression of the circle"), gap=0.8)
        self.show([o.ellipse, o.earth, self._swept(o, self.E0), Dot(o.el(self.E0), 0.1, color=INK), led[0]])
        t.at("The ellipse is a circle", o.circle, led[1])
        t.at("the area on the circle", Polygon(o.f, *[o.ci(x) for x in np.linspace(0, self.E0, 60)], color=CYAN, stroke_width=3, fill_opacity=0))

    def p_kep_2(self, t):
        self.o = o = self._geo()
        E = self.E0
        self.kl = led = self.ledger((1.5, 6.75, -3.2, 2.3), eq(r"\text{sector} = \tfrac12\,a^2 E", size=46, color=CE), eq(r"\text{triangle} = \tfrac12\,(a e)(a \sin E)", size=46, color=ERR), eq(r"\text{area} = \tfrac12\,a^2\,(E - e\sin E)", size=46, color=OKAY, cap="On the circle"), gap=0.75)
        self.show([o.circle, o.earth, Dot(o.c, 0.08, color=INK), Line(o.c, o.c + o.a * RIGHT, color=DIM, stroke_width=3), Dot(o.ci(E), 0.1, color=CE)])
        t.at("the sector between", Polygon(o.c, *[o.ci(x) for x in np.linspace(0, E, 60)], color=CE, stroke_width=3, fill_color=CE, fill_opacity=0.22), led[0])
        t.at("The difference is", Polygon(o.c, o.f, o.ci(E), color=ERR, stroke_width=3, fill_color=ERR, fill_opacity=0.4))

    def p_kep_3(self, t):
        o, E = self.o, self.E0
        t.at("The base of the triangle", MathTex("a e", font_size=36, color=ERR).move_to((o.c + o.f) / 2 + 0.3 * DOWN))
        t.at("Its height is", DashedLine([o.ci(E)[0], o.c[1], 0], o.ci(E), color=INK, stroke_width=3), MathTex(r"a \sin E", font_size=34).move_to([o.ci(E)[0] - 0.62, o.c[1] + 0.62, 0]).shift(1.25 * RIGHT + 0.5 * UP), self.kl[1])
        t.at("The remaining area", self.kl[2])

    def p_kep_4(self, t):
        self.steps(t, (("", eq(r"\frac{\tfrac12\,a^2\,(E - e\sin E)\,\tfrac ba}{\pi\,a\,b} = \frac{t - t_p}{T}", size=54, cap="Second law")), ("The factor b over a", eq(r"E - e\sin E = \frac{2\pi}{T}\,(t - t_p)", size=52)), ("The mean anomaly is", eq(r"M = E - e\sin E", size=68, color=AMBER, cap="Kepler's equation"))), gap=0.6)

    def p_kep_5(self, t):
        a = node("Position: E", 3.2, 1.2, CE, at=(-4.4, 0.7, 0), size=28)
        b = node("Time: M", 3.2, 1.2, CM, at=(4.4, 0.7, 0), size=28)
        up = VGroup(arrow2(np.array([-2.7, 1.0, 0]), np.array([2.7, 1.0, 0]), OKAY, 5), label("formula", OKAY, 26).move_to([0, 1.4, 0]))
        dn = VGroup(arrow2(np.array([2.7, 0.4, 0]), np.array([-2.7, 0.4, 0]), ERR, 5), label("iteration", ERR, 26).move_to([0, 0.0, 0]))
        g = callout("Transcendental equation, no exact algebraic solution", ERR, 28)(12.0).move_to([0, -2.1, 0])
        self.show([a, b])
        t.at("the formula is evaluated", up)
        t.at("the equation has to", dn)
        t.at("This is a transcendental", g)

    def p_kep_6(self, t):
        M = PI / 2 - 0.72
        assert round(M, 3) == 0.851 and round(M / N / 3600, 2) == 1.62
        self.steps(t, (("", eq(r"E = 90^\circ = 1.571\ \mathrm{rad}", size=52, color=CE)), ("the mean anomaly is", eq(r"M = 1.571 - 0.72 \cdot \sin 90^\circ = 0.851\ \mathrm{rad} = 48.7^\circ", size=50, color=CM)), ("Divided by the", eq(r"t - t_p = \frac{M}{n} = 1.62\ \mathrm h", size=56, color=AMBER))), gap=0.85)

    def p_kep_7(self, t):
        assert round(90 - 0.72, 1) == 89.3 and round(np.degrees(PI / 2 - 0.72), 1) == 48.7
        tab = Table([r"$E - e\sin E$", "Result"], [["Radians", "0.851 rad = 48.7°"], ["Degrees", "90 − 0.72 = 89.3"]], align="lr", size=30, dy=1.05, width=10.6, colors={0: OKAY, 1: ERR}).move_to([-5.3, 1.8, 0], aligned_edge=UP + LEFT)
        self.show([tab.head, tab.r[0]])
        t.at("With degrees the", tab.r[1])
        t.at("the value looks reasonable", callout("Plausible value, wrong result", ERR, 28)(10.6).move_to([0, -2.1, 0]))

    def p_kep_8(self, t):
        self.steps(t, (("", eq(r"M = E - e\sin E", size=80, color=AMBER)), ("From position to time", callout("Formula", OKAY, 29, head="Position to time")), ("From time to position", callout("Iteration", ERR, 29, head="Time to position"))), self.KEY, 0.55)

    # -- 5 Newton ----------------------------------------------------------------------------------------------------------------------
    def _F(self, M, e, xr, yr, xt, yt):
        p = Plot(self.FIG, xr, yr, "E, deg", "F(E), rad", xt, yt)
        F = lambda E: E * D - e * np.sin(E * D) - M                                         # noqa: E731
        x = np.linspace(*xr, 300)
        return p, F, p.line(x, F(x), INK, 5)

    def _tangent(self, p, x0, x1, F, color):
        return VGroup(p.line([x0, x0], [0, F(x0)], color, 3, dash=True), p.line([x0, x1], [F(x0), 0], color, 5), p.dots([x0], [F(x0)], color, 0.1), p.dots([x1], [0], color, 0.1))

    def p_newt_1(self, t):
        x = np.degrees(newton(60 * D, ECC, 60 * D))
        self.nx = x
        self.np_, self.nF, curve = self._F(60 * D, ECC, (0, 180), (-1.2, 2.2), [0, 45, 90, 135, 180], [-1, 0, 1, 2])
        self.nl = led = self.ledger(self.TXT, eq(r"F(E) = E - e\sin E - M = 0", size=36), callout("Tangent at the current estimate", CE, head="Newton's method"), eq(r"60^\circ \to 115.8^\circ \to 101.6^\circ \to \ldots", size=36, color=CE, cap="Estimates"), callout("Error below 10⁻⁸ rad", OKAY, head="After four steps"), gap=0.45)
        self.show([self.np_, self.np_.line([0, 180], [0, 0], DIM, 3), led[0]])
        t.at("a function F of E", Create(curve))
        t.at("The method replaces", self._tangent(self.np_, x[0], x[1], self.nF, CE), led[1])

    def p_newt_2(self, t):
        x = self.nx
        err = np.abs(x - x[-1]) * D
        assert round(x[1]) == 116 and round(x[2]) == 102 and err[4] < 1e-8 < err[3]
        t.at("The first step goes", self.nl[2])
        t.at("the second to", self._tangent(self.np_, x[1], x[2], self.nF, C1))
        t.at("After four steps", self.nl[3])

    def p_newt_3(self, t):
        e, M = 0.98, 3 * D
        x = np.degrees(newton(M, e, M))
        assert x[1] > 140
        p, F, curve = self._F(M, e, (0, 180), (-0.6, 2.6), [0, 45, 90, 135, 180], [0, 1, 2])
        led = self.ledger(self.TXT, eq(r"F'(E) = 1 - e\cos E", size=42, color=AMBER), callout("Almost zero for small E and e ≈ 1", ERR, head="Derivative"), callout("Zero of the tangent far away", ERR, head="Consequence"), gap=0.65)
        self.show([p, p.line([0, 180], [0, 0], DIM, 3), curve, p.tag("e = 0.98, M = 3°", 60, 2.2, DIM, RIGHT, 0.1, 22)])
        t.at("The derivative of", led[0])
        t.at("the derivative is almost", led[1])
        t.at("The tangent is nearly", self._tangent(p, x[0], x[1], F, ERR), led[2])

    def p_newt_4(self, t):
        d = {e: steps_needed(e) for e in (0.5, 0.9, 0.99)}
        assert d[0.5][1].max() == 5 and d[0.9][1].max() == 8 and round(np.mean(d[0.99][1] > 10) * 100) == 11 and 1 < np.sum(d[0.99][1] > 100) < 10
        p = Plot(self.FIG, (0, 60), (0, 3), "Mean anomaly, deg", "Number of steps", [0, 15, 30, 45, 60], [0, 1, 2, 3], logy=True)
        led = self.ledger(self.TXT, callout("at most 5 steps", OKAY, 28, head="e = 0.5"), callout("at most 8 steps", AMBER, 28, head="e = 0.9"), callout("11 % above 10 steps, maximum above 100", ERR, head="e = 0.99"), gap=0.6)
        self.show([p])
        for s, e, c, i in (("With an eccentricity", 0.5, OKAY, 0), ("With zero point nine the", 0.9, AMBER, 1), ("With zero point nine nine", 0.99, ERR, 2)):
            M, k = d[e]
            m = M <= 60
            t.at(s, p.line(M[m], k[m], c, 4), led[i])

    def p_newt_5(self, t):
        self.steps(t, (("", callout("Better start value", OKAY, 30, head="Solution")), ("The shape of the function", callout("Side of the root without overshoot", CYAN, 29, head="Shape of the function F")), ("In the lesson", callout("Safe start value for every M and every e < 1", DIM, 29, head="Task of the lesson"))), gap=0.65)

    def p_newt_6(self, t):
        self.steps(t, (("", label("Details of the solver", CYAN, 28, weight="BOLD")), ("The mean anomaly is reduced", eq(r"M = M_1 + 2\pi k,\quad 0 \le M_1 < 2\pi \ \Rightarrow\ E = E_1 + 2\pi k", size=46, cap="Complete revolutions")), ("The iteration ends", eq(r"|E_{k+1} - E_k| < 10^{-8}", size=52, color=AMBER, cap="End of the iteration"))), gap=0.8)

    def p_newt_7(self, t):
        self.steps(t, (("", callout("Upper bound of the execution time", CYAN, 29, head="Requirement of flight software")), ("The solver therefore", callout("Maximum number of steps", AMBER, 29, head="Solver")), ("If it is reached", callout("Error report instead of the last estimate", ERR, 29, head="Limit reached"))), gap=0.6)

    def p_newt_8(self, t):
        self.steps(t, (("", label("Test on a grid", CYAN, 28, weight="BOLD")), ("The eccentricity goes", eq(r"0 \le e \le 0.99,\qquad 0 \le M < 2\pi", size=52)), ("the mean anomaly covers", bullet("High density of points near M = 0", size=28)), ("The residual must", eq(r"|E - e\sin E - M| \approx 10^{-16}", size=54, color=OKAY, cap="Residual"))), gap=0.7)

    def p_newt_9(self, t):
        self.steps(t, (("", callout("Few steps with a suitable start value", OKAY, 30, head="Newton's method")), ("Small mean anomalies", callout("Small M and e close to 1", ERR, 30, head="Critical region"))), self.KEY, 0.9)

    # -- 6 hyperbola -----------------------------------------------------------------------------------------------------------------------
    def p_hyp_1(self, t):
        e, a = 1.6, 1.15
        c = np.array([-2.6, -0.2, 0])
        b = a * np.sqrt(e * e - 1)
        H = np.linspace(-1.75, 1.75, 121)
        cur = VMobject(color=AMBER, stroke_width=5).set_points_as_corners([c + np.array([-a * np.cosh(x) + a * e, b * np.sinh(x), 0]) for x in H if abs(b * np.sinh(x)) < 2.75])
        f = c + 0 * RIGHT
        led = self.ledger(self.TX, eq(r"\varepsilon > 0,\qquad a < 0", size=48, color=AMBER), callout("Equilateral hyperbola instead of a circle", CYAN, head="Auxiliary curve"), callout("Measure of an area, not an angle", ERR, head="Hyperbolic anomaly H"), gap=0.6)
        self.show([cur, Circle(radius=0.3, stroke_color=C3, stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(f), led[0]])
        t.at("Its role is", led[1])
        t.at("It is a measure", led[2])

    def p_hyp_2(self, t):
        tab = Table(["", "Ellipse", "Hyperbola"], [["Kepler's equation", r"$M = E - e\sin E$", r"$M = e\sinh H - H$"], ["Distance", r"$r = a\,(1 - e\cos E)$", r"$r = a\,(1 - e\cosh H)$"]], size=30, dy=1.2, width=13.0).move_to([-6.5, 1.5, 0], aligned_edge=UP + LEFT)
        self.show([tab.head[0], tab.head[-1], *[VGroup(tab.r[i][0], tab.r[i][1], tab.r[i][-1]) for i in (0, 1)]])
        t.at("Sine and cosine are", tab.head[1])
        t.at("The mean anomaly is", tab.r[0][2].set_color(AMBER))
        t.at("The distance is", tab.r[1][2].set_color(AMBER))

    def p_hyp_3(self, t):
        self.steps(t, (("", eq(r"M = n\,(t - t_p),\qquad n = \sqrt{\frac{\mu}{(-a)^3}}", size=58, color=AMBER)), ("There is no period", callout("No reduction to an interval", ERR, 29, head="No period")), ("It can have any", eq(r"-\infty < M < \infty,\qquad M < 0:\ \text{approach}", size=46))), gap=0.75)

    def p_hyp_4(self, t):
        a = -MU / 3000.0 ** 2
        e = 1 - (RE + 200e3) / a
        M = np.sqrt(MU / (-a) ** 3) * 86400
        H = root(lambda x: e * np.sinh(x) - x - M, 0, 10)
        r = a * (1 - e * np.cosh(H))
        assert round(e, 2) == 1.15 and round(M, 2) == 5.85 and round(H, 2) == 2.71 and round(r / 1e6) == 338
        tab = Table(["Departure with 3 km/s excess speed", "Value"], [["Eccentricity", "1.15"], ["Mean anomaly after one day", "5.85"], ["Hyperbolic anomaly", "2.71"], ["Distance", "338 000 km"]], align="lr", size=29, dy=0.95, width=11.6, colors={3: AMBER}).move_to([-5.8, 2.2, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("The eccentricity is", tab.r[0])
        t.at("After one day", tab.r[1])
        t.at("the hyperbolic anomaly is", tab.r[2])
        t.at("the distance is", tab.r[3])

    def p_hyp_5(self, t):
        x = np.linspace(0, 12, 121)
        p = Plot(self.FIG, (0, 12), (-1, 5), "H", "sinh H", [0, 3, 6, 9, 12], [0, 1, 2, 3, 4, 5], logy=True)
        led = self.ledger(self.TXT, callout("Many small steps", AMBER, head="Start value too large"), callout("Overflow of the number format", ERR, head="Start value much too large"), callout("Suitable start value", DIM, head="Task of the lesson"), gap=0.6)
        self.show([p, Create(p.line(x[1:], np.sinh(x[1:]), CYAN, 5))])
        t.at("a start value that", led[0])
        t.at("a very large one", led[1])
        t.at("The choice of", led[2])

    def p_hyp_6(self, t):
        self.steps(t, (("", eq(r"M = e\sinh H - H", size=80, color=AMBER)), ("The mean anomaly isn't", callout("Not periodic, separate start value", CYAN, 30))), self.KEY, 0.9)

    # -- 7 propagation ------------------------------------------------------------------------------------------------------------------------
    def p_prop_1(self, t):
        s = (("State at t₀", AMBER), ("Elements", CYAN), ("New mean anomaly", CYAN), ("Kepler's equation", CYAN), ("State at t", AMBER))
        ns = [node(x, 2.2, 1.4, c, at=(-5.6 + 2.8 * i, 0.8, 0), size=24) for i, (x, c) in enumerate(s)]
        g = callout("Singular cases of the elements", ERR, 28, head="Disadvantage")(13.2).move_to([0, -2.0, 0])
        self.show([ns[0]])
        t.at("converts the state", link(ns[0], ns[1]), ns[1])
        t.at("advances the mean", link(ns[1], ns[2]), ns[2])
        t.at("solves Kepler's equation", link(ns[2], ns[3]), ns[3])
        t.at("converts back", link(ns[3], ns[4]), ns[4])
        t.at("it inherits the", g)

    def p_prop_2(self, t):
        o = self._geo(3.0, (-3.4, -0.3), 0.5)
        E = 1.9
        r0, vd = o.el(0.35), o.el(0.36) - o.el(0.34)
        x = o.el(E)
        v = 1.5 * unit(vd)
        k = np.linalg.solve(np.array([(r0 - o.f)[:2], v[:2]]).T, (x - o.f)[:2])
        led = self.ledger((1.4, 6.75, -3.0, 2.3), eq(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0", size=52, color=AMBER, cap="Position"), eq(r"\mathbf v = \dot f\,\mathbf r_0 + \dot g\,\mathbf v_0", size=52, color=AMBER, cap="Velocity"), callout("Lagrange coefficients", CYAN, head="f and g"), gap=0.65)
        self.show([o.ellipse, o.earth, arrow2(o.f, r0, INK, 6), MathTex(r_ + "_0", font_size=36).move_to((o.f + r0) / 2 + np.array([0.1, -0.35, 0])), arrow2(r0, r0 + v, C2, 6), MathTex(v_ + "_0", font_size=36, color=C2).move_to(r0 + v + np.array([0.35, 0.1, 0]))])
        c = o.f + k[0] * (r0 - o.f)
        t.at("Every later position", arrow2(o.f, x, AMBER, 6), MathTex(r_, font_size=38, color=AMBER).move_to((o.f + x) / 2 + np.array([-0.3, -0.25, 0])), DashedLine(o.f, c, color=INK, stroke_width=4), DashedLine(c, x, color=C2, stroke_width=4), led[0])
        t.at("The scalar factors", led[2])
        t.at("The velocity uses", led[1])

    def p_prop_3(self, t):
        self.steps(t, (("", eq(r"f = 1 - \frac{r}{p}\,(1 - \cos\Delta\nu),\qquad g = \frac{r\,r_0\sin\Delta\nu}{\sqrt{\mu\,p}}", size=50, color=AMBER, cap="Change of the true anomaly")), ("For a short time", eq(r"f \approx 1,\quad g \approx \Delta t \quad\Rightarrow\quad \mathbf r \approx \mathbf r_0 + \mathbf v_0\,\Delta t", size=50, cap="Short time interval"))), gap=1.0)

    def p_prop_4(self, t):
        v0 = np.sqrt(MU / A * (1 + ECC) / (1 - ECC))

        def fg(s):
            x, y = plane_xy(ecc_anomaly(N * s), A)
            return x / (A * (1 - ECC)), y / v0
        a, b = fg(600), fg(3600)
        assert round(a[0], 2) == 0.84 and round(a[1]) == 569 and b[0] < 0 and np.degrees(after(3600)[1]) > 90
        m = np.linspace(0, 120, 121)
        F = np.array([fg(60 * x) for x in m])
        p = Plot(self.FIG, (0, 120), (-4, 2), "Time, min", "f,  g in 1,000 s", [0, 30, 60, 90, 120], [-4, -3, -2, -1, 0, 1, 2])
        led = self.ledger(self.TXT, callout("f = 0.84,  g = 569 s", AMBER, 28, head="After 10 minutes"), callout("f negative", CYAN, 28, head="After 1 hour"), callout("No singularities", OKAY, 28), gap=0.7)
        self.show([p, Create(p.line(m, F[:, 0], AMBER, 5)), p.tag("$f$", 100, F[100, 0], AMBER, UP, 0.2, 26), Create(p.line(m, F[:, 1] / 1e3, C2, 5)), p.tag("$g$", 40, F[40, 1] / 1e3, C2, UP, 0.2, 26)])
        t.at("After ten minutes", p.dots([10, 10], [a[0], a[1] / 1e3], INK, 0.1), led[0])
        t.at("After one hour", p.dots([60], [b[0]], INK, 0.1), led[1])
        t.at("The coefficients are", led[2])

    def p_prop_5(self, t):
        self.steps(t, (("", callout(MathTex(r"a,\quad r_0,\quad r,\quad \Delta E", font_size=48, color=INK), AMBER, head="Form with the eccentric anomaly")), ("It is the better", callout("E is the result of the solver, no true anomaly", OKAY, 28, head="Advantage in a propagator")), ("You derive f", callout("Derivation D7: coefficient f", DIM, 28, head="Work in the lesson"))), gap=0.65)

    def p_prop_6(self, t):
        self.steps(t, (("", label("Algorithm", CYAN, 28, weight="BOLD")), ("The state gives", eq(r"(\mathbf r_0,\ \mathbf v_0) \ \to\ a,\ e,\ E_0 \ \to\ M_0", size=46, cap="1  Initial anomaly")), ("The mean anomaly is", eq(r"M = M_0 + n\,\Delta t", size=46, cap="2  Time")), ("Kepler's equation gives", eq(r"M \ \to\ E", size=46, cap="3  Kepler's equation")), ("The coefficients then", eq(r"f,\ g,\ \dot f,\ \dot g \ \to\ \mathbf r,\ \mathbf v", size=46, color=AMBER, cap="4  New state"))), gap=0.35)

    def p_prop_7(self, t):
        self.steps(t, (("", callout("Ellipse or hyperbola", CYAN, 29, head="Case distinction")), ("Close to the parabola", callout("Loss of precision in both forms", ERR, 29, head="Close to the parabola")), ("The formulation with", callout("One set of equations for all conic sections (optional)", OKAY, 29, head="Universal variables"))), gap=0.6)

    def p_prop_8(self, t):
        self.steps(t, (("", eq(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0,\qquad \mathbf v = \dot f\,\mathbf r_0 + \dot g\,\mathbf v_0", size=58, color=AMBER)), ("The Lagrange coefficients follow", callout("From Kepler's equation, without angles of the orbital elements", CYAN, 29))), self.KEY, 0.9)

    # -- 8 verification ----------------------------------------------------------------------------------------------------------------------------
    def p_ver_1(self, t):
        self.steps(t, (("", label("Test 1: identity", CYAN, 28, weight="BOLD")), ("The product of f", eq(r"f\,\dot g - \dot f\,g = 1", size=76, color=AMBER)), ("It detects an error", callout("Error in a single coefficient", OKAY, 29, head="Detects"))), gap=0.8)

    def p_ver_2(self, t):
        a = node("Initial state", 3.2, 1.2, AMBER, at=(-4.2, 1.3, 0), size=27)
        b = node("State after Δt", 3.2, 1.2, CYAN, at=(4.2, 1.3, 0), size=27)
        up = VGroup(arrow2(np.array([-2.5, 1.6, 0]), np.array([2.5, 1.6, 0]), DIM, 5), MathTex(r"+\Delta t", font_size=40).move_to([0, 2.0, 0]))
        dn = VGroup(arrow2(np.array([2.5, 1.0, 0]), np.array([-2.5, 1.0, 0]), DIM, 5), MathTex(r"-\Delta t", font_size=40).move_to([0, 0.6, 0]))
        g = callout(MathTex(r"\varepsilon,\quad \mathbf h,\quad \mathbf e \ \ \text{constant}", font_size=44, color=INK), OKAY, head="Test 3: constants of the motion")(11.6).move_to([0, -1.8, 0])
        self.show([label("Test 2: reversibility", CYAN, 27, weight="BOLD").move_to([-5.8, 2.45, 0], aligned_edge=LEFT), a])
        t.at("A propagation by", up, b)
        t.at("followed by a propagation", dn)
        t.at("The third test", g)

    def p_ver_3(self, t):
        self.steps(t, (("", callout("Correct orbit, wrong time", ERR, 30, head="Error of the mean motion: not detected")), ("Only a comparison with", callout("Numerical integration of the equation of motion", OKAY, 30, head="Test 4: independent method")), ("The two methods have", bullet("No common code", size=29))), gap=0.75)

    def p_ver_4(self, t):
        k = analytic(COM, 86400.0)
        d = [np.linalg.norm(flight(COM, s, False)[1][-1, :3] - k) for s in (60.0, 10.0)]
        assert round(d[0], -1) == 980 and 0.4 < d[1] < 0.65
        tab = Table(["Step of the integration", "Difference after one day"], [["60 s", "980 m"], ["10 s", "0.5 m"]], align="lr", size=30, dy=1.05, width=11.0, colors={0: ERR, 1: OKAY}).move_to([-5.5, 1.9, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("With a fixed step", tab.r[0])
        t.at("With ten seconds", tab.r[1])
        t.at("It decreases with", callout("Error of the integration, not of the propagator", CYAN, 28)(11.0).move_to([0, -2.1, 0]))

    def p_ver_5(self, t):
        x, X = flight(LOW, 60.0, True)
        d = np.array([np.linalg.norm(b[:3] - analytic(LOW, s)) for s, b in zip(x[::20], X[::20])]) / 1e3
        P = 2 * np.pi * np.sqrt(LOW[0] ** 3 / MU)
        one = np.interp(P, x[::20], d)
        assert abs(one - 42) < 1.5 and 600 < d[-1] < 650
        p = Plot(self.FIG, (0, 24), (0, 700), "Time, h", "Position difference, km", [0, 6, 12, 18, 24], [0, 100, 200, 300, 400, 500, 600, 700])
        led = self.ledger(self.TXT, callout("Flattening of the Earth", CYAN, head="Included in the integration"), callout("42 km", AMBER, 30, head="After one revolution"), callout("more than 600 km", ERR, 30, head="After one day"), gap=0.6)
        self.show([p])
        t.at("include the flattening", led[0])
        t.at("The deviation is", Create(p.line(x[::20] / 3600, d, ERR, 5)), led[1], rt=1.5)
        t.at("more than six hundred", led[2])

    def p_ver_6(self, t):
        self.steps(t, (("", label("Use of the analytical solution", CYAN, 28, weight="BOLD")), ("design studies", bullet("Design studies, short predictions", size=28)), ("for initial values", bullet("Initial values, reference for tests", size=28)), ("The on-board prediction", callout("At least the main effect of the flattening (module 4)", ERR, 28, head="On-board prediction for pointing"))), gap=0.6)

    def p_ver_7(self, t):
        self.steps(t, (("", callout("Identity, reversibility, constants, independent integration", OKAY, 29, head="Verification")), ("Its accuracy for", callout("Missing perturbations", ERR, 29, head="Limit for a real satellite"))), self.KEY, 0.9)

    # -- summary --------------------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Time", CM, 30, head="Mean anomaly M")), ("the eccentric anomaly", callout("Auxiliary angle", CE, 30, head="Eccentric anomaly E")), ("the true anomaly is", callout("Direction to the satellite", CN_, 30, head="True anomaly ν")), ("Kepler's equation connects", eq(r"M = E - e\sin E", size=50, color=AMBER))), gap=0.4)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Safe start value", CYAN, 29, head="Newton's method")), ("The Lagrange coefficients", eq(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0", size=58, color=AMBER)), ("Hyperbolic orbits use", callout("Same structure, hyperbolic functions", CYAN, 29, head="Hyperbola"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", label("In the lesson", CYAN, 27, weight="BOLD")), ("both solvers", bullet("Solvers, conversions, propagator, comparison", size=28)), ("the half-angle formula", bullet("D5: half-angle formula", size=28)), ("the Newton step", bullet("D6: Newton step", size=28)), ("the coefficient f", bullet("D7: Lagrange coefficient f", size=28))), self.KEY, 0.5)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Inertial frame", GREYN, 29, head="So far")), ("A ground station", callout("Frame that rotates with the Earth", AMBER, 29, head="Ground station, map, navigation receiver")), ("The next lecture", note("3.4  Reference frames and time systems", size=36))), self.KEY, 0.7)
