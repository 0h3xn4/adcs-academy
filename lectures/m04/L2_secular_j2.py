"""m04.L2 Secular J2 effects and Sun-synchronous orbits: the pictures (script: L2_secular_j2.script.md).

The rate of the node and the Sun-synchronous condition are derivations of the course, so the pictures average the potential
numerically and differentiate it numerically."""

from functools import lru_cache

from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from manim import Ellipse, Sector

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
MU, RE, J2, J3 = 3.986004418e14, 6378137.0, 1.08262668e-3, -2.5327e-6
A = RE + 550e3                                                             # reference orbit
INC, ECC = 97.6 * D, 1e-3
DAY, YEAR = 86400.0, 365.25
PD = DAY / D                                                               # rad/s -> deg/day
SUN = 360 / 365.2421897                                                    # mean Sun, deg/day
T = 2 * np.pi * np.sqrt(A ** 3 / MU)
SUNC = "#ffd166"


def pot(X, j3=0.0):
    d = np.sqrt((X ** 2).sum(0))
    x = X[2] / d
    return -MU / d * (J2 * (RE / d) ** 2 * (3 * x * x - 1) / 2 + j3 * (RE / d) ** 3 * (5 * x ** 3 - 3 * x) / 2)


def average(a, e, i, w, j3=0.0, N=128):
    """The disturbing function averaged over the mean anomaly (numerically)."""
    E = 2 * np.pi * np.arange(N) / N
    r, c, s = a * (1 - e * np.cos(E)), a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E)
    y = c * np.sin(w) + s * np.cos(w)
    return np.mean(pot(np.array([c * np.cos(w) - s * np.sin(w), y * np.cos(i), y * np.sin(i)]), j3) * r / a)


def rates(a, e, i, w=1.0, j3=0.0):
    """Node, perigee, mean anomaly (part of J2) and eccentricity from the planetary equations of Lagrange, rad/s."""
    n, q, x = np.sqrt(MU / a ** 3), np.sqrt(1 - e * e), (a, e, i, w)

    def d(k, h):
        return (average(*[v + h * (m == k) for m, v in enumerate(x)], j3) - average(*[v - h * (m == k) for m, v in enumerate(x)], j3)) / (2 * h)
    Ra, Re, Ri, Rw = d(0, 100.0), d(1, 1e-5), d(2, 1e-4), d(3, 1e-3)
    node = Ri / (n * a * a * q * np.sin(i))
    return node, q / (n * a * a * e) * Re - np.cos(i) * node, -(q * q) / (n * a * a * e) * Re - 2 / (n * a) * Ra, -q / (n * a * a * e) * Rw


@lru_cache(None)
def suninc(h):
    """Sun-synchronous inclination of a circular orbit (deg), found numerically."""
    return brentq(lambda i: rates(RE + h * 1e3, 1e-3, i)[0] * PD - SUN, 91 * D, 125 * D) / D


def rate(t, x):
    r, h = x[:3], 20.0
    P = np.repeat(r[:, None], 6, 1)
    P[[0, 1, 2], [0, 1, 2]] += h
    P[[0, 1, 2], [3, 4, 5]] -= h
    U = pot(P)
    return np.concatenate([x[3:], -MU / np.sqrt(r @ r) ** 3 * r + (U[:3] - U[3:]) / 2 / h])


@lru_cache(None)
def flight():
    """One day of the reference orbit: time, osculating node (deg), semi-major axis (m)."""
    W, w = 30 * D, 40 * D
    k = np.array([np.sin(INC) * np.sin(W), -np.sin(INC) * np.cos(W), np.cos(INC)])
    N = np.array([np.cos(W), np.sin(W), 0.0])
    M = np.cross(k, N)
    x = np.concatenate([A * (1 - ECC) * (np.cos(w) * N + np.sin(w) * M), np.sqrt(MU / A * (1 + ECC) / (1 - ECC)) * (np.cos(w) * M - np.sin(w) * N)])
    t = np.linspace(0, DAY, 6001)
    Y = solve_ivp(rate, (0, DAY), x, method="DOP853", rtol=1e-11, atol=1e-5, t_eval=t).y
    H = np.cross(Y[:3].T, Y[3:].T).T
    a = -MU / 2 / ((Y[3:] ** 2).sum(0) / 2 - MU / np.sqrt((Y[:3] ** 2).sum(0)))
    return t, np.degrees(np.unwrap(np.arctan2(H[0], -H[1]))), a


@lru_cache(None)
def frozen():
    return brentq(lambda e: rates(A, e, INC, np.pi / 2, J3)[1], 2e-4, 5e-3)


@lru_cache(None)
def loop(y0, days=106):
    """Mean eccentricity vector with J2 and J3."""
    def f(t, x):
        e, w = np.hypot(*x), np.arctan2(x[1], x[0])
        r = rates(A, e, INC, w, J3)
        return [r[3] * np.cos(w) - e * np.sin(w) * r[1], r[3] * np.sin(w) + e * np.cos(w) * r[1]]
    return solve_ivp(f, (0, days * DAY), [0.0, y0], rtol=1e-8, atol=1e-12, t_eval=np.linspace(0, days * DAY, 301)).y


@lru_cache(None)
def solar(ltan):
    """Change of the inclination by the Sun, averaged over the orbit and the year (deg per year), node locked to the Sun."""
    out, i, u = [], suninc(550) * D, np.linspace(0, 2 * np.pi, 65)[:-1]
    for L in np.linspace(0, 2 * np.pi, 73)[:-1]:
        s = np.array([np.cos(L), np.sin(L) * np.cos(23.44 * D), np.sin(L) * np.sin(23.44 * D)])
        W = L + (ltan - 12) * 15 * D
        k = np.array([np.sin(i) * np.sin(W), -np.sin(i) * np.cos(W), np.cos(i)])
        N = np.array([np.cos(W), np.sin(W), 0.0])
        r = A * (np.outer(np.cos(u), N) + np.outer(np.sin(u), np.cross(k, N)))
        q = np.cross(r, 1.32712e20 / 1.495979e11 ** 3 * (3 * np.outer(r @ s, s) - r)).mean(0)
        out.append(q @ np.array([np.cos(i) * np.sin(W), -np.cos(i) * np.cos(W), -np.sin(i)]) / np.sqrt(MU * A))
    return np.mean(out) / D * DAY * YEAR


def shadow(ltan):
    """Minutes of eclipse in each revolution over one year (cylindrical shadow)."""
    out = []
    for L in np.linspace(0, 2 * np.pi, 366)[:-1]:
        s, W = np.array([np.cos(L), np.sin(L) * np.cos(23.44 * D), np.sin(L) * np.sin(23.44 * D)]), L + (ltan - 12) * 15 * D
        b = np.arcsin(np.array([np.sin(INC) * np.sin(W), -np.sin(INC) * np.cos(W), np.cos(INC)]) @ s)
        out.append(np.arccos(min(1.0, np.sqrt(A * A - RE * RE) / A / np.cos(b))) / np.pi * T / 60)
    return np.array(out)


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _view(self, i=52, raan=40, s=2.45, az=20, el=22, c=(-3.2, -0.45), argp=0, e=0.0):
        return OrbitView(View(az, el).at(c, s), 1.0, e, i * D, raan * D, argp * D)

    def _base(self, o, r=1.0, g=0.45):
        return [o.equator(r), globe(o.v, g), o.path(AMBER, 5, g)]

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 4   Perturbations and special orbits   |   Lecture 2", CYAN, 24), para("Secular J2 effects and Sun-synchronous orbits", 6.8, 42, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.3, 0], aligned_edge=LEFT)
        q = eq(r"\dot\Omega,\ \dot\omega,\ \dot M", size=62, color=AMBER)(6).move_to([CX0, -1.6, 0], aligned_edge=LEFT)
        o = self._view(c=(4.0, -0.4), s=2.3)
        self.show([head, *self._base(o)])
        t.at("a small set of", q)

    def p_open_2(self, t):
        self.steps(t, (("", label("Typical design questions", CYAN, 28, weight="BOLD")), ("the inclination that keeps", bullet("Inclination for constant lighting of the images", size=28)), ("the distance between two", bullet("Distance between two orbital planes after three months", size=28)), ("A numerical search needs", callout("Many long propagations", ERR, 29, head="Numerical search")), ("A formula gives", callout("First answer in one line, shows the relevant parameter", OKAY, 29, head="Formula"))), gap=0.45)

    def p_open_3(self, t):
        w = rates(A, ECC, 53 * D)[0] * PD
        assert round(w, 1) == -4.5 and round(360 / -w) == 80
        o = self._view(i=53)
        led = self.ledger(self.TX, callout("550 km, 53°", CYAN, 29, head="Orbit"), callout("4.5° per day", ERR, 34, head="Rotation of the plane"), callout("80 days", AMBER, 34, head="One full turn"), gap=0.6)
        self.show([*self._base(o), led[0]])
        t.at("the plane rotates by", Transform(o.path(AMBER, 5, 0.45).set_stroke(opacity=0.5), self._view(i=53, raan=5).path(ERR, 5, 0.45)), led[1], rt=1.5)
        t.at("After eighty days", led[2])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Model", CYAN, 27, weight="BOLD"), bullet("J2 term, first order"), bullet("Higher terms, drag, Sun and Moon neglected"), bullet("Two marked extensions"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Not shown: your derivation", CYAN, 27, weight="BOLD"), bullet("Formula of the node rate"), bullet("Condition for the Sun-synchronous inclination"))
        self.show([a[0], a[1]])
        t.at("Higher terms of", a[2])
        t.at("except in two places", a[3])
        t.at("The formula for the rate", b[0], b[1])
        t.at("the condition for the", b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We define osculating", "we average the potential", "the motion of the node", "the sun-synchronous orbit", "the choice and maintenance", "treat the perigee", "frozen orbits", "the measurement of"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("distinguish osculating", bullet("Distinguish osculating and mean elements", size=28)), ("compute the secular", bullet("Compute the secular rates of an orbit", size=28)), ("design a sun-synchronous", bullet("Design a Sun-synchronous orbit", size=28)), ("explain the critical", bullet("Explain the critical inclination and the frozen orbit", size=28)), ("verify the rates", bullet("Verify the rates with a numerical propagation", size=28))), self.WIDE, 0.42)

    # -- 1 elements --------------------------------------------------------------------------------------------------------------
    def p_osc_1(self, t):
        self.steps(t, (("", eq(r"(\mathbf r, \mathbf v)\ \longrightarrow\ (a,\ e,\ i,\ \Omega,\ \omega,\ \nu)", size=60, color=AMBER, cap="Conversion with the two-body formulas")), ("They describe the orbit", callout("Orbit without perturbations from this instant on", CYAN, 29, head="Osculating elements")), ("In a perturbed orbit", callout("A different set at every instant", ERR, 29, head="Perturbed orbit"))), gap=0.75)

    def p_osc_2(self, t):
        x, om, _ = flight()
        c = np.polyfit(x, om, 1)
        w = np.ptp(om - np.polyval(c, x))
        assert 0.98 < c[0] * DAY < 0.99 and 0.009 < w < 0.012
        k = x <= 4 * T
        p = Plot(self.FIG, (0, 4), (0, 0.3), "Revolutions", "Osculating node, change in degrees", [0, 1, 2, 3, 4], [0, 0.1, 0.2, 0.3])
        led = self.ledger(self.TXT, callout("550 km, 97.6°", CYAN, 28, head="Reference orbit"), callout("Almost 1° per day", AMBER, 28, head="Increase"), callout("0.01°, twice per revolution", OKAY, 28, head="Oscillation"), gap=0.6)
        self.show([p, Create(p.line(x[k] / T, om[k] - om[0], CYAN, 5)), led[0]])
        t.at("The increase is almost", p.line(x[k] / T, c[0] * x[k] + c[1] - om[0], AMBER, 3, dash=True), led[1])
        t.at("The oscillation repeats", led[2])

    def _kinds(self):
        x = np.linspace(0, 10, 900)
        s, l = 0.42 * x, 0.42 * x + 0.75 * np.sin(2 * np.pi * x / 5)
        return x, s, l, l + 0.28 * np.sin(2 * np.pi * x * 2.4)

    def p_osc_3(self, t):
        x, s, l, a = self._kinds()
        p = Plot(self.FIG, (0, 10), (-0.6, 5), "Time", "Orbital element, principle", [], [])
        led = self.ledger(self.TXT, callout("About one revolution", CYAN, head="Short-periodic"), callout("Weeks to months", OKAY, head="Long-periodic"), callout("Grows with time", AMBER, head="Secular"), gap=0.6)
        self.show([p])
        t.at("Short-periodic changes repeat", p.line(x, a, CYAN, 3), led[0])
        t.at("Long-periodic changes take", p.line(x, l, OKAY, 5), led[1])
        t.at("Secular changes grow", p.line(x, s, AMBER, 5), led[2])

    def p_osc_4(self, t):
        q = MathTex(r"c(t) =", r"\,c_0", r"+\,\dot c\,(t - t_0)", r"+\,K_1 \cos 2\omega", r"+\,K_2 \sin(2\nu + \omega) + K_3 \cos 2\nu", font_size=44).move_to([0, 1.0, 0])
        n = [callout(s, c, 25)(w).move_to([x, -1.2, 0]) for s, c, w, x in (("Constant", INK, 2.6, -5.2), ("Secular", AMBER, 2.6, -2.35), ("Long-periodic", OKAY, 3.0, 0.7), ("Short-periodic", CYAN, 3.2, 4.1))]
        self.show([q])
        t.at("a constant part", n[0])
        t.at("a part that is", q[2].animate.set_color(AMBER), n[1])
        t.at("Terms with the argument", q[3].animate.set_color(OKAY), n[2])
        t.at("Terms that contain", q[4].animate.set_color(CYAN), n[3])

    def p_osc_5(self, t):
        x, s, l, a = self._kinds()
        p = Plot(self.FIG, (0, 10), (-0.6, 5), "Time", "Orbital element, principle", [], [])
        led = self.ledger(self.TXT, callout("Without periodic changes: mission planning", AMBER, head="Mean elements"), callout("True position: pointing, tracking", CYAN, head="Osculating elements"), gap=0.7)
        self.show([p, p.line(x, a, CYAN, 3)])
        t.at("They are averaged", p.line(x, s, AMBER, 5))
        t.at("They describe the long-term", led[0])
        t.at("Osculating elements describe", led[1])

    def p_osc_6(self, t):
        self.steps(t, (("", callout("One definition of the average for each theory", AMBER, 30, head="Mean elements")), ("A set of mean", callout("Valid only together with its theory", ERR, 30, head="Consequence")), ("This is important for", note("Published orbital data: lecture 4.4", DIM, 27))), gap=0.7)

    def p_osc_7(self, t):
        x, _, a = flight()
        d = a[0] - a[x <= 15 * T].mean()
        err = 1.5 * np.sqrt(MU / A ** 3) * d * DAY / 1e3
        assert round(d / 1e3, 1) == 1.6 and 228 < err < 232
        self.steps(t, (("", callout("Osculating semi-major axis used as a mean value", ERR, 30, head="Error of the interface")), ("In our reference orbit", eq(r"a_{\text{osc}}(0) - \bar a = 1.6\ \mathrm{km}", size=54, cap="Reference orbit")), ("the computed period", callout("Wrong", ERR, 29, head="Period")), ("The error along the", eq(r"\text{230 km after one day}", size=54, color=AMBER, cap="Error along the track"))), gap=0.5)

    def p_osc_8(self, t):
        tab = self._table(["Method", "Required input"], [["Numerical propagator", "Osculating elements or state vector"], ["Analytical theory", "Mean elements of the same theory"]], align="ll", size=29, dy=1.05, width=12.6, colors={0: CYAN, 1: AMBER}, at=(-6.3, 2.0))
        self.show([tab.head])
        t.at("A numerical propagator needs", tab.r[0])
        t.at("An analytical theory needs", tab.r[1])
        t.at("The documentation of", callout("Type of the elements, theory, reference frame, epoch", OKAY, 28, head="Interface documentation")(12.6).move_to([0, -2.1, 0]))

    def p_osc_9(self, t):
        self.steps(t, (("", callout("State at one instant", CYAN, 30, head="Osculating elements")), ("Mean elements are", callout("Averaged, show the secular change", AMBER, 30, head="Mean elements")), ("must not be exchanged", note("The two types must not be exchanged.", INK, 28))), self.KEY, 0.6)

    # -- 2 averaging ----------------------------------------------------------------------------------------------------------------
    def p_avg_1(self, t):
        self.steps(t, (("", eq(r"U = \frac{\mu}{r} + R", size=60, cap="Potential")), ("The part of it", eq(r"R = -\frac{\mu J_2 R_E^2}{r^3}\cdot\frac{3\sin^2\varphi - 1}{2}", size=60, color=AMBER, cap="Disturbing function of J2")), ("it depends on the", bullet("Distance r and latitude φ change during the revolution", size=28))), gap=0.7)

    def p_avg_2(self, t):
        o = self._view(i=52, raan=30, az=15, el=20)
        u = 65 * D
        led = self.ledger(self.TX, eq(r"r = \frac{a(1 - e^2)}{1 + e\cos\nu}", size=48, cap="Distance"), eq(r"\sin\varphi = \sin i\,\sin(\omega + \nu)", size=46, color=AMBER, cap="Latitude"), callout("Angle from the ascending node", OKAY, head="ω + ν"), gap=0.6)
        self.show([*self._base(o)])
        t.at("The distance follows", o.arrow(o.pt(u), CYAN, r"\mathbf r"), led[0])
        t.at("The sine of the latitude", led[1])
        t.at("This angle is", o.arrow(1.0 * o.N, GREYN, r"\hat{\mathbf n}"), o.arc(o.N, o.M, 0, u, 0.7, OKAY), label("ω + ν", OKAY, 24).move_to(o.v.p(o.pt(0.5 * u)) + np.array([0.55, -0.1, 0])), led[2])

    def p_avg_3(self, t):
        self.steps(t, (("", eq(r"\bar R = \frac{1}{2\pi}\int_0^{2\pi} R\ \mathrm dM", size=68, color=AMBER, cap="Average over one revolution")), ("The average is taken", callout("Over time, not over the true anomaly", CYAN, 29, head="Average")), ("The mean anomaly grows", callout("Uniform in time: correct variable of integration", OKAY, 29, head="Mean anomaly M"))), gap=0.7)

    def p_avg_4(self, t):
        q = (np.sin(INC), 0.3)
        form = MU * J2 * RE ** 2 / (4 * A ** 3 * (1 - q[1] ** 2) ** 1.5) * (2 - 3 * q[0] ** 2)
        assert abs(average(A, q[1], INC, 0.7) / form - 1) < 1e-9
        self.steps(t, (("", eq(r"\bar R = \frac{\mu J_2 R_E^2}{4\,a^3 (1 - e^2)^{3/2}}\,\left(2 - 3\sin^2 i\right)", size=64, color=AMBER, cap="Averaged disturbing function")), ("It contains the semi-major", callout("a, e, i", CYAN, 31, head="Contained")), ("It doesn't contain", callout("M, ω, Ω", ERR, 31, head="Not contained"))), gap=0.7)

    def p_avg_5(self, t):
        self.steps(t, (("", label("Planetary equations of Lagrange, structure", CYAN, 28, weight="BOLD")), ("The rates of semi-major", eq(r"\dot a,\ \dot e,\ \dot i\ \ \leftarrow\ \ \frac{\partial R}{\partial M},\ \frac{\partial R}{\partial \omega},\ \frac{\partial R}{\partial \Omega}", size=58, color=AMBER, cap="Size, shape and inclination")), ("only derivatives with", callout("Only derivatives with respect to the three angles", CYAN, 29))), gap=0.8)

    def p_avg_6(self, t):
        self.steps(t, (("", eq(r"\frac{\partial \bar R}{\partial M} = \frac{\partial \bar R}{\partial \omega} = \frac{\partial \bar R}{\partial \Omega} = 0", size=58)), ("J two causes no", eq(r"\dot a_{\text{sec}} = \dot e_{\text{sec}} = \dot i_{\text{sec}} = 0", size=62, color=AMBER, cap="First result")), ("The flattening doesn't", callout("Orbit isn't lowered; a, e, i only oscillate", OKAY, 29))), gap=0.7)

    def p_avg_7(self, t):
        self.steps(t, (("", eq(r"\dot\Omega,\ \dot\omega,\ \dot M\ \ \leftarrow\ \ \frac{\partial \bar R}{\partial a},\ \frac{\partial \bar R}{\partial e},\ \frac{\partial \bar R}{\partial i}\ \ne 0", size=60, color=AMBER, cap="Three angles")), ("The three angles therefore", callout("Secular change of the node, the perigee and the mean anomaly", ERR, 29)), ("Because size, shape", callout("a, e, i constant on average: constant rates", OKAY, 29))), gap=0.8)

    def p_avg_8(self, t):
        self.steps(t, (("", callout("Terms with J2² neglected, smaller by about 1000", CYAN, 29, head="First-order theory")), ("In this order it", callout("Mean or osculating values: same order of accuracy", OKAY, 29, head="Inserted in the rates")), ("The equations are singular", callout("Circular and equatorial orbits: angles not defined", ERR, 29, head="Singularity"))), gap=0.6)

    def p_avg_9(self, t):
        self.steps(t, (("", eq(r"\bar R = \bar R(a, e, i)", size=66, color=AMBER)), ("These three have", eq(r"a,\ e,\ i:\ \text{no secular change}", size=52)), ("The node, the perigee", eq(r"\Omega,\ \omega,\ M:\ \text{constant rates}", size=52, color=CYAN))), self.KEY, 0.7)

    # -- 3 node ------------------------------------------------------------------------------------------------------------------------
    def p_node_1(self, t):
        o = np.array([-3.3, -0.3, 0])
        g = VGroup(Ellipse(width=2.5, height=2.0, stroke_color="#3d6f9e", stroke_width=4, fill_color="#12304d", fill_opacity=1).move_to(o), Line(o + 2.9 * LEFT, o + 2.9 * RIGHT, color=GREYN, stroke_width=3))
        u = np.array([np.cos(40 * D), np.sin(40 * D), 0])
        a, b = o + 2.6 * u, o - 2.6 * u
        orb = Line(b, a, color=AMBER, stroke_width=5)
        led = self.ledger(self.TX, callout("Pulls towards the equatorial plane", CYAN, head="Equatorial bulge"), callout("Towards the equator on both halves", ERR, head="Force component"), callout("Torque about the line of nodes", AMBER, head="Average"), gap=0.4)
        self.show([orb, g, Dot(a, 0.1, color=AMBER), Dot(b, 0.1, color=AMBER), label("equator", GREYN, 20).move_to(o + np.array([-1.82, 0.22, 0])), label("orbit seen from the side", AMBER, 21).move_to(a + np.array([-0.3, 0.4, 0])), led[0]])
        t.at("pulls the satellite towards", *[arrow2(o + np.array([x, 0.75 * y, 0]), o + np.array([x, 0.12 * y, 0]), CYAN, 4) for x in (-2.4, 2.35) for y in (1.6, -1.6)])
        t.at("On the northern half", arrow2(a, a + 1.1 * DOWN, ERR, 6), arrow2(b, b + 1.1 * UP, ERR, 6), led[1])
        t.at("this is a torque", Arc(radius=1.75, start_angle=62 * D, angle=-45 * D, arc_center=o, color=INK, stroke_width=5).add_tip(tip_length=0.22, tip_width=0.2), led[2])

    def _precess(self, i, sgn, c, names=True):
        """Orbit, angular momentum on its cone, motion of the node."""
        o = self._view(i=i, raan=40, s=2.2, c=c, az=20, el=25)
        k = np.array([0, 0, 1.0])
        L = 1.25
        cone = VMobject(color=DIM, stroke_width=2.5).set_points_as_corners([o.v.p(L * (R3(-x) @ o.W)) for x in np.linspace(0, 2 * np.pi, 90)])
        path = [o.v.p(L * (R3(-sgn * x) @ o.W)) for x in np.linspace(0, 0.9, 30)]
        nod = [o.v.p(1.0 * (R3(-sgn * x) @ o.N)) for x in np.linspace(0.08, 0.7, 30)]
        def mk(P, col):
            d = (P[-1] - P[-4]) / np.linalg.norm(P[-1] - P[-4])
            n = np.array([-d[1], d[0], 0])
            return VGroup(VMobject(color=col, stroke_width=6).set_points_as_corners(P), Polygon(P[-1] + 0.3 * d, P[-1] + 0.14 * n, P[-1] - 0.14 * n, stroke_width=0, fill_color=col, fill_opacity=1))
        base = [*self._base(o), o.arrow(1.35 * k, GREYN, r"\hat{\mathbf z}", sw=4)]
        return o, base, [o.arrow(L * o.W, CYAN, r"\mathbf h")], cone, mk(path, CYAN), mk(nod, ERR)

    def p_node_2(self, t):
        o, base, h, cone, ph, pn = self._precess(50, -1, (-3.2, -0.7))
        led = self.ledger(self.TX, callout("Changes the direction of h only", CYAN, 25, head="Torque"), callout("Cone about the axis of the Earth", CYAN, 25, head="Angular momentum"), callout("Node moves, i constant", ERR, 25, head="Orbital plane"), gap=0.5)
        self.show([*base, *h])
        t.at("The torque is", led[0])
        t.at("The angular momentum moves", cone, ph, led[1])
        t.at("The inclination remains", pn, led[2])

    def p_node_3(self, t):
        a = self._precess(50, -1, (-3.9, -0.4))
        b = self._precess(115, 1, (3.2, -0.4))
        self.show([])
        t.at("In a prograde orbit", *a[1], a[5], callout("Prograde: node moves west", ERR, 26)(5.6).move_to([-3.6, -2.9, 0]))
        t.at("In a retrograde orbit", *b[1], b[5], callout("Retrograde: node moves east", OKAY, 26)(5.6).move_to([3.3, -2.9, 0]))
        t.at("In an exactly polar", label("Polar: no motion", AMBER, 26, weight="BOLD").move_to([0, 2.5, 0]))

    def p_node_4(self, t):
        self.steps(t, (("", eq(r"\dot\Omega = \frac{1}{n a^2 \sqrt{1 - e^2}\,\sin i}\ \frac{\partial \bar R}{\partial i}", size=66, color=AMBER, cap="Lagrange equation of the node")), ("In the lesson you", callout("Derivation D3: derivative and simplification", CYAN, 29, head="Your task")), ("The curves on the next", note("Next slides: numerical differentiation of the averaged function", DIM, 26))), gap=0.7)

    def p_node_5(self, t):
        x = np.linspace(2, 178, 89)
        p = Plot(self.FIG, (0, 180), (-9, 9), "Inclination, deg", "Rate of the node, deg/day", [0, 30, 60, 90, 120, 150, 180], [-9, -6, -3, 0, 3, 6, 9])
        ln = {h: p.line(x, [rates(RE + h * 1e3, ECC, i * D)[0] * PD for i in x], c, 4) for h, c in ((300, ERR), (550, AMBER), (1200, CYAN))}
        led = self.ledger(self.TXT, callout("Close to the equator", AMBER, head="Largest magnitude"), callout("90°, antisymmetric", OKAY, head="Zero"), callout("Smaller rate", CYAN, head="Higher orbit"), gap=0.6)
        nm = VGroup(*[label(f"{h} km", c, 22, weight="BOLD") for h, c in ((300, ERR), (550, AMBER), (1200, CYAN))]).arrange(DOWN, buff=0.13, aligned_edge=LEFT).move_to(p.at(22, 6.2))
        self.show([p, *[Create(m) for m in ln.values()], nm])
        t.at("The magnitude is largest", led[0])
        t.at("zero at ninety", p.dots([90], [0], OKAY, 0.1), led[1])
        t.at("A higher orbit has", led[2])

    def p_node_6(self, t):
        v = [[rates(RE + h * 1e3, ECC, i * D)[0] * PD for i in (53, 97.6)] for h in (550, 1200)]
        assert [round(x, 2) for x in v[0]] == [-4.49, 0.99] and [round(x, 1) for x in v[1]] == [-3.3, 0.7] and all(0.72 < b / a < 0.74 for a, b in zip(*v))
        tab = self._table(["Altitude", "i = 53°", "i = 97.6°"], [["550 km", "−4.5° per day", "+0.99° per day"], ["1200 km", "−3.3° per day", "+0.72° per day"]], align="lrr", size=30, dy=1.15, width=12.4, colors={0: AMBER, 1: CYAN}, at=(-6.2, 1.7))
        self.show([tab.head[0], tab.head[-1], tab.r[0][0], *tab.r[0][3:]])
        t.at("At five hundred and", tab.head[1], tab.r[0][1])
        t.at("At ninety-seven point six", tab.head[2], tab.r[0][2])
        t.at("At twelve hundred", tab.r[1])

    def _sep(self):
        d = (rates(A, ECC, 53 * D)[0] - rates(RE + 350e3, ECC, 53 * D)[0]) * PD
        assert round(d, 2) == 0.48 and round(60 / d) == 124
        return d

    def p_node_7(self, t):
        d = self._sep()
        w = [rates(RE + h * 1e3, ECC, 53 * D)[0] * PD for h in (350, 550)]
        x = np.array([0, 124])
        p = Plot(self.FIG, (0, 150), (-800, 0), "Time, days", "Change of the node, deg", [0, 30, 60, 90, 120, 150], [-800, -600, -400, -200, 0])
        led = self.ledger(self.TXT, callout("Launch to 350 km, 53°", CYAN, head="All satellites"), callout("Raised to 550 km", AMBER, head="Group 1"), callout("Waits at 350 km", ERR, head="Group 2"), eq(r"\Delta\dot\Omega = 0.48^\circ/\text{day}", size=40), gap=0.5)
        self.show([p, led[0]])
        t.at("One group is raised", p.line(x, w[1] * x, AMBER, 5), led[1])
        t.at("The other group waits", p.line(x, w[0] * x, ERR, 5), led[2])
        t.at("The nodes separate", led[3])
        assert d > 0

    def p_node_8(self, t):
        r1, v = RE + 350e3, np.sqrt(MU / A)
        at = (r1 + A) / 2
        up = np.sqrt(MU * (2 / r1 - 1 / at)) - np.sqrt(MU / r1) + v - np.sqrt(MU * (2 / A - 1 / at))
        an = np.arccos(np.cos(53 * D) ** 2 + np.sin(53 * D) ** 2 * np.cos(60 * D))
        assert round(up) == 112 and round(2 * v * np.sin(an / 2), -2) == 6100 and self._sep()
        tab = self._table(["Separation of the planes by 60°", "Velocity change", "Time"], [["Drift, then raising of group 2", "112 m/s", "124 days"], ["Direct change of the plane", "6100 m/s", "—"]], align="lrr", size=29, dy=1.15, width=12.8, colors={0: OKAY, 1: ERR}, at=(-6.4, 1.8))
        self.show([tab.head])
        t.at("the second group is raised", tab.r[0])
        t.at("A direct change", tab.r[1])
        t.at("The drift replaces", callout("Waiting time instead of propellant (plus compensation of drag)", CYAN, 28)(12.8).move_to([0, -2.1, 0]))

    def p_node_9(self, t):
        self.steps(t, (("", callout("Torque of the equatorial bulge rotates the plane", AMBER, 30, head="Cause")), ("The node moves to", callout("West", ERR, 30, head="Prograde orbit")), ("to the east in", callout("East", OKAY, 30, head="Retrograde orbit"))), self.KEY, 0.5)

    # -- 4 Sun-synchronous ---------------------------------------------------------------------------------------------------------
    def _year(self, turn, o=(-3.3, -0.3), R=2.1):
        """Sun in the centre, the Earth at four times; the orbital plane is a line. turn: angle of the plane after one revolution."""
        o = np.array([*o, 0.0])
        g = [Circle(radius=R, color=FAINT, stroke_width=3).move_to(o), Circle(radius=0.3, stroke_width=0, fill_color=SUNC, fill_opacity=1).move_to(o), label("Sun", SUNC, 22).move_to(o + 0.55 * DOWN)]
        out = []
        for k in range(4):
            a = k * PI / 2
            c = o + R * np.array([np.cos(a), np.sin(a), 0])
            b = 25 * D + turn * a / (2 * PI)
            u = np.array([np.cos(b), np.sin(b), 0])
            out.append(VGroup(Line(c - 0.68 * u, c + 0.68 * u, color=AMBER, stroke_width=6), Circle(radius=0.27, stroke_color="#3d6f9e", stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(c)))
        return g, out

    def p_sun_1(self, t):
        g, e = self._year(0)
        led = self.ledger(self.TX, callout("Fixed in space", AMBER, head="Orbital plane"), callout("Changes by 90° in three months", ERR, head="Angle to the Sun"), callout("Shadows, brightness, power, temperature", CYAN, head="Affected"), gap=0.6)
        self.show([*g, e[0], led[0]])
        t.at("After three months", *e[1:], led[1])
        t.at("For an imaging mission", led[2])

    def p_sun_2(self, t):
        g, e = self._year(2 * PI)
        assert round(SUN, 4) == 0.9856
        led = self.ledger(self.TX, eq(r"\dot\Omega = \frac{360^\circ}{365.2422\ \mathrm{d}}", size=50, color=AMBER, cap="Condition"), eq(r"= 0.9856^\circ/\text{day}", size=50, color=AMBER), callout("Constant on average", OKAY, head="Angle between node and Sun"), gap=0.6)
        self.show([*g, e[0]])
        t.at("Seen from the Earth", label("One year: 360°", SUNC, 23).move_to([-5.6, 2.4, 0]))
        t.at("the Sun moves to the east", led[0])
        t.at("This is zero point", led[1])
        t.at("If the node moves", *e[1:], led[2])

    def _dial(self, o=(-3.3, -0.3), R=2.0):
        """View from the north: Sun to the right, local times around the Earth."""
        o = np.array([*o, 0.0])
        hrs = VGroup(*[label(s, DIM, 24).move_to(o + (R + 0.42) * np.array([np.cos(a), np.sin(a), 0])) for s, a in (("12 h", 0), ("18 h", PI / 2), ("0 h", PI), ("6 h", -PI / 2))])
        night = Sector(radius=0.85, start_angle=PI / 2, angle=PI, stroke_width=0, fill_color="#0a1622", fill_opacity=0.9).shift(o)
        rays = VGroup(*[arrow2(o + np.array([3.55, y, 0]), o + np.array([2.85, y, 0]), SUNC, 4) for y in (-0.5, 0, 0.5)])
        earth = VGroup(Circle(radius=0.85, stroke_color="#3d6f9e", stroke_width=4, fill_color="#1d4a73", fill_opacity=1).move_to(o), night)
        return o, [Circle(radius=R, color=FAINT, stroke_width=3).move_to(o), earth, hrs, rays, label("Sun", SUNC, 22).move_to(o + np.array([3.2, 0.95, 0]))]

    def _node(self, o, h, color, R=2.0, name=None):
        a = (h - 12) * 15 * D
        u = np.array([np.cos(a), np.sin(a), 0])
        g = VGroup(Line(o - R * u, o + R * u, color=color, stroke_width=5), Dot(o + R * u, 0.11, color=color))
        if name:
            g.add(label(name, color, 23, weight="BOLD").move_to(o + 1.42 * u + 0.3 * np.array([np.sin(a), -np.cos(a), 0])))
        return g

    def p_sun_3(self, t):
        o, b = self._dial()
        led = self.ledger(self.TX, callout("Local time of the ascending node", CYAN, 25), callout("Sun above the node", SUNC, head="12 h"), eq(r"1\ \mathrm h = 15^\circ", size=52, color=AMBER), callout("Same time for every revolution", OKAY, 25, head="Sun-synchronous"), gap=0.45)
        self.show(b)
        t.at("The local time of", self._node(o, 10.5, AMBER), led[0])
        t.at("Twelve o'clock means", led[1])
        t.at("Each hour of", led[2])
        t.at("In a sun-synchronous orbit this", led[3])

    def p_sun_4(self, t):
        self.steps(t, (("", callout("Mean Sun", CYAN, 30, head="Reference")), ("The true Sun deviates", callout("Up to 16 minutes", AMBER, 30, head="Deviation of the true Sun")), ("its declination changes", callout("±23.4° over the year", AMBER, 30, head="Declination")), ("The orbit removes", note("The orbit removes the drift, not the seasons.", INK, 28))), gap=0.45)

    def p_sun_5(self, t):
        o, b = self._dial()
        led = self.ledger(self.TX, callout("Plane almost perpendicular to the Sun: continuous power", CYAN, 27, head="6 h or 18 h"), callout("Crossing in daylight: optical images", AMBER, 27, head="Example 10:30"), gap=0.7)
        self.show(b)
        t.at("With a node at six", self._node(o, 18, CYAN), led[0])
        t.at("For optical images", self._node(o, 10.5, AMBER), led[1])

    def p_sun_6(self, t):
        d = np.arange(365) / 30.4375
        a, b = shadow(10.5), shadow(6)
        assert 34 < a.min() and a.max() < 35.2 and round(b.max()) == 22 and 255 < (b < 0.01).sum() < 275
        p = Plot(self.FIG, (0, 12), (0, 40), "Months from the March equinox", "Eclipse per revolution, min", [0, 2, 4, 6, 8, 10, 12], [0, 10, 20, 30, 40])
        led = self.ledger(self.TXT, callout("About 35 min, whole year", AMBER, 28, head="Node at 10:30"), callout("None for 9 months", CYAN, 28, head="Node at 6 h"), callout("22 min", CYAN, 28, head="Longest eclipse at 6 h"), gap=0.6)
        self.show([p])
        t.at("With a node at half", p.line(d, a, AMBER, 5), led[0])
        t.at("With a node at six", p.line(d, b, CYAN, 5), led[1])
        t.at("at most twenty-two", led[2])

    def p_sun_7(self, t):
        w = rates(A, ECC, 53 * D)[0] * PD - SUN
        assert round(w, 1) == -5.5 and round(-360 / w) == 66
        self.steps(t, (("", callout("550 km, 53°", CYAN, 29, head="Orbit that isn't Sun-synchronous")), ("The relative rate is", eq(r"\dot\Omega - \dot\Omega_\odot = -5.5^\circ/\text{day}", size=56, color=AMBER, cap="Relative to the mean Sun")), ("the local time passes", callout("All local times in 66 days", ERR, 30, head="Local time of the node")), ("Thermal and power design", note("Thermal and power design for all directions of the Sun", INK, 27))), gap=0.45)

    def p_sun_8(self, t):
        self.steps(t, (("", eq(r"\dot\Omega = +0.9856^\circ/\text{day}", size=70, color=AMBER, cap="Sun-synchronous orbit")), ("The local time of", callout("Constant on average", OKAY, 30, head="Local time of the node"))), self.KEY, 0.9)

    # -- 5 inclination ------------------------------------------------------------------------------------------------------------------
    def p_dsg_1(self, t):
        a = node("Resolution, coverage,\nlifetime", 4.0, 1.3, CYAN, at=(-4.6, 1.2, 0), size=26)
        b = node("a, e", 1.8, 1.0, AMBER, at=(0.3, 1.2, 0), size=30)
        c = node("i", 1.4, 1.0, OKAY, at=(4.9, 1.2, 0), size=30)
        d = node("Time of the launch", 4.0, 1.0, CYAN, at=(-4.6, -1.4, 0), size=26)
        f = node("Initial node,\nlocal time", 3.0, 1.2, OKAY, at=(0.7, -1.4, 0), size=26)
        self.show([])
        t.at("In practice the", a, link(a, b), b)
        t.at("The condition is then", link(b, c, "condition"), c)
        t.at("The initial node", d, link(d, f), f)

    def p_dsg_2(self, t):
        h = np.arange(300, 1201, 50)
        y = [suninc(x) for x in h]
        k = [round(suninc(x), 1) for x in (300, 550, 1200)]
        assert k == [96.7, 97.6, 100.4]
        p = Plot(self.FIG, (300, 1200), (96, 101), "Altitude, km", "Inclination, deg", [300, 500, 700, 900, 1100], [96, 97, 98, 99, 100, 101])
        led = self.ledger(self.TXT, callout("Retrograde orbits", CYAN, 28), callout("96.7°", OKAY, 30, head="300 km"), callout("97.6°", AMBER, 30, head="550 km"), callout("100.4°", ERR, 30, head="1200 km"), gap=0.4)
        self.show([p, Create(p.line(h, y, INK, 5))])
        t.at("all of these orbits", led[0])
        t.at("At three hundred", p.dots([300], y[:1], OKAY, 0.11), led[1])
        t.at("at five hundred and", p.dots([550], [suninc(550)], AMBER, 0.11), led[2])
        t.at("at twelve hundred", p.dots([1200], y[-1:], ERR, 0.11), led[3])

    def p_dsg_3(self, t):
        o = np.array([-3.3, -0.4, 0])
        u = np.array([np.cos(82.4 * D), np.sin(82.4 * D), 0])
        g = VGroup(Circle(radius=1.75, stroke_color="#3d6f9e", stroke_width=4, fill_color="#12304d", fill_opacity=1).move_to(o), Line(o + 1.75 * LEFT, o + 1.75 * RIGHT, color=GREYN, stroke_width=3), DashedLine(o + 2.6 * DOWN, o + 2.6 * UP, color=DIM, stroke_width=3))
        w = np.array([-u[0], u[1], 0])
        led = self.ledger(self.TX, eq(r"180^\circ - 97.6^\circ = 82.4^\circ", size=44, color=AMBER, cap="Highest latitude of the track"), callout("Never crossed", ERR, head="Poles"), callout("Swath width or lateral pointing", OKAY, head="If required"), gap=0.6)
        self.show([g, Line(o - 2.2 * w, o + 2.2 * w, color=AMBER, stroke_width=5), label("orbit from the side", AMBER, 21).move_to(o + np.array([-1.9, 2.1, 0])), led[0]])
        t.at("The area directly", led[1])
        t.at("a sufficient swath", led[2])

    def _k(self):
        return (rates(A, ECC, (suninc(550) + 0.1) * D)[0] * PD - SUN) * YEAR

    def p_dsg_4(self, t):
        k, h = self._k(), (rates(A - 1e4, ECC, suninc(550) * D)[0] * PD - SUN) * YEAR
        assert round(k, 1) == 4.7 and round(h, 1) == 1.8
        tab = self._table(["Deviation", "Drift of the node relative to the Sun"], [["Inclination +0.1°", "4.7° per year"], ["Altitude −10 km", "1.8° per year"]], align="lr", size=30, dy=1.15, width=12.4, colors={0: ERR, 1: AMBER}, at=(-6.2, 1.8))
        self.show([tab.head])
        t.at("An error of one", tab.r[0])
        t.at("A loss of ten", tab.r[1])
        t.at("The injection accuracy", callout("Injection accuracy is a requirement for the launcher", CYAN, 28)(12.4).move_to([0, -2.1, 0]))

    def p_dsg_5(self, t):
        self.steps(t, (("", callout("Attraction of the Sun: small torque on the orbit", CYAN, 29, head="First extension of the model")), ("In most orbits it", callout("Cancels over time", OKAY, 29, head="Most orbits")), ("In a sun-synchronous", callout("Geometry always the same: inclination changes in one direction", ERR, 29, head="Sun-synchronous orbit"))), gap=0.6)

    def p_dsg_6(self, t):
        s, k = solar(22.5), self._k() * 10
        y = lambda x: -0.5 * k * s * x ** 2                                                      # noqa: E731
        assert round(s, 2) == -0.03 and round(y(1), 1) == 0.7 and round(y(2)) == 3 and 6.5 < y(3) < 7
        x = np.linspace(0, 3, 100)
        p = Plot(self.FIG, (0, 3), (-8, 0), "Time without correction, years", "Deviation of the node, deg", [0, 1, 2, 3], [-8, -6, -4, -2, 0])
        led = self.ledger(self.TXT, callout("Node at 22:30, 550 km", CYAN, head="Orbit"), eq(r"\frac{\mathrm di}{\mathrm dt} = -0.03^\circ/\text{year}", size=46, color=AMBER), callout("0.7°, 3°, almost 7°", ERR, 28, head="After 1, 2, 3 years"), gap=0.6)
        self.show([p, led[0]])
        t.at("we compute a decrease", led[1])
        t.at("the node itself quadratically", Create(p.line(x, -y(x), ERR, 5)))
        t.at("The deviation is", p.dots([1], [-y(1)], AMBER, 0.1), led[2])
        t.at("three degrees after two", p.dots([2], [-y(2)], AMBER, 0.1))
        t.at("almost seven degrees", p.dots([3], [-y(3)], AMBER, 0.1))

    def p_dsg_7(self, t):
        q = self._k() * 10 * solar(22.5)                                                    # deg / year^2
        T2 = np.sqrt(2 * 3.0 / -q)
        assert round(2 * T2) == 4
        x = np.linspace(0, 2 * T2, 200)
        y = 1.5 + 0.5 * q * (x - T2) ** 2
        p = Plot(self.FIG, (0, 8), (-3, 3), "Time, years", "Deviation of the node, deg", [0, 2, 4, 6, 8], [-3, -1.5, 0, 1.5, 3])
        led = self.ledger(self.TXT, callout("Window ±1.5°", CYAN, 26), callout("At the edge, beyond nominal", ERR, 24, head="Correction"), callout("To the other edge and back", AMBER, 24, head="Drift"), callout("About 4 years", OKAY, 27, head="One cycle"), gap=0.3)
        self.show([p, p.line([0, 8], [1.5, 1.5], CYAN, 3, dash=True), p.line([0, 8], [-1.5, -1.5], CYAN, 3, dash=True), led[0]])
        t.at("When the node reaches", p.dots([0], [-1.5], ERR, 0.12), led[1])
        t.at("The node then drifts", Create(p.line(x, y, AMBER, 5)), led[2])
        t.at("With a window of", Create(p.line(x[x + 2 * T2 <= 8] + 2 * T2, y[x + 2 * T2 <= 8], AMBER, 5)), p.dots([2 * T2], [-1.5], ERR, 0.12), led[3])

    def p_dsg_8(self, t):
        v = np.sqrt(MU / A) * abs(solar(22.5)) * D
        assert round(v, 1) == 4.2
        self.steps(t, (("", callout("Perpendicular to the plane, at the equator", CYAN, 29, head="Thrust")), ("the compensation of the solar", eq(r"\Delta v \approx v\,\Delta i = 4\ \mathrm{m/s}\ \text{per year}", size=52, color=AMBER, cap="Compensation of the solar effect")), ("A satellite without", callout("Launch with a selected offset of the inclination", OKAY, 29, head="Without propulsion"))), gap=0.6)

    def p_dsg_9(self, t):
        self.steps(t, (("", callout("Follows from the altitude: 97° to 100° in low orbits", AMBER, 30, head="Inclination")), ("The inclination has", callout("Required, because small errors accumulate in the node", ERR, 30, head="Maintenance"))), self.KEY, 0.8)

    # -- 6 perigee -------------------------------------------------------------------------------------------------------------------------
    def p_per_1(self, t):
        q = MathTex(r"\dot\omega =", r"\frac{\sqrt{1 - e^2}}{n a^2 e}\,\frac{\partial \bar R}{\partial e}", r"-", r"\cos i\ \dot\Omega", font_size=60).move_to([0, 1.1, 0])
        self.show([q[0]])
        t.at("The first part is", q[1].set_color(CYAN), callout("Rotation of the ellipse in its plane", CYAN, 27)(5.9).move_to([-3.3, -1.3, 0]))
        t.at("The second part results", q[2], q[3].set_color(AMBER), callout("Motion of the node, reference of ω", AMBER, 27)(5.9).move_to([3.3, -1.3, 0]))

    @staticmethod
    def _w(i, a=A, e=ECC):
        return 0.75 * np.sqrt(MU / a ** 3) * J2 * (RE / a / (1 - e * e)) ** 2 * (5 * np.cos(i) ** 2 - 1) * PD

    def p_per_2(self, t):
        assert all(abs(self._w(i * D) - rates(A, ECC, i * D)[1] * PD) < 1e-3 for i in (20, 53, 97.6))
        self.steps(t, (("", eq(r"\dot\omega = \frac34\, n\, J_2 \left(\frac{R_E}{p}\right)^{2} \left(5\cos^2 i - 1\right)", size=58, color=AMBER, cap="Secular rate of the argument of perigee")), ("It is proportional to", eq(r"p = a(1 - e^2)", size=48, cap="Semi-latus rectum")), ("The sign is determined", callout("Determined by the inclination alone", CYAN, 29, head="Sign")), ("The book writes", eq(r"5\cos^2 i - 1 = 4 - 5\sin^2 i", size=42, color=DIM))), gap=0.42)

    def p_per_3(self, t):
        x = np.linspace(0, 180, 181)
        z = np.degrees(np.arccos(np.sqrt(0.2)))
        assert round(z, 1) == 63.4 and round(self._w(0)) == 15 and round(self._w(90 * D), 1) == -3.7
        p = Plot(self.FIG, (0, 180), (-5, 15), "Inclination, deg", "Rate of the argument of perigee, deg/day", [0, 30, 60, 90, 120, 150, 180], [-5, 0, 5, 10, 15])
        led = self.ledger(self.TXT, callout("+15° per day", OKAY, 29, head="Close to the equator"), callout("−3.7° per day", ERR, 29, head="Polar orbit"), callout("63.4° and 116.6°", AMBER, 29, head="Zero"), gap=0.6)
        self.show([p, Create(p.line(x, [self._w(i * D) for i in x], CYAN, 5))])
        t.at("In an orbit close", led[0])
        t.at("In a polar orbit", p.dots([90], [self._w(90 * D)], ERR, 0.1), led[1])
        t.at("The curve crosses", p.dots([z, 180 - z], [0, 0], AMBER, 0.11), led[2])

    def p_per_4(self, t):
        self.steps(t, (("", eq(r"5\cos^2 i = 1 \quad\Rightarrow\quad i = 63.4^\circ,\ 116.6^\circ", size=58, color=AMBER, cap="Critical inclination")), ("It doesn't depend", callout("Altitude, eccentricity, value of J2", CYAN, 29, head="Independent of")), ("It is a property", callout("The same for every flattened planet (J2 only)", OKAY, 29))), gap=0.7)

    def _heo(self, turn=0.0, i=63.4, color=AMBER, c=(-3.6, -1.6), s=1.55):
        return OrbitView(View(-50, 8).at(c, s), 1.72, 0.72, i * D, 0.0, (270 + turn) * D), color

    def p_per_5(self, t):
        o, c = self._heo(s=1.35, c=(-3.2, -1.7))
        ap = o.pt(np.pi)
        led = self.ledger(self.TX, callout("About 12 h", CYAN, 28, head="Period"), callout("Northern hemisphere", AMBER, 27, head="Apogee"), callout("Many hours", OKAY, 27, head="Visibility"), callout("Example: Molniya", DIM, 26), gap=0.35)
        self.show([o.path(c, 5, 0.38), globe(o.v, 0.38)])
        t.at("The satellite has", led[0])
        t.at("the apogee lies", Dot(o.v.p(ap), 0.11, color=AMBER), led[1])
        t.at("The satellite moves slowly", led[2])
        t.at("The Molniya satellites", led[3])

    def p_per_6(self, t):
        w = rates(26560e3, 0.72, 55 * D)[1] * PD * YEAR
        x = np.linspace(0, 2, 100)
        f = lambda y: np.degrees(np.arcsin(np.sin(55 * D) * np.cos(w * y * D)))                                              # noqa: E731
        assert round(w) == 34 and round(f(1)) == 43 and round(f(2)) == 17
        w2 = rates(26560e3, 0.72, 63.4 * D)[1] * PD * YEAR
        assert 0.05 < w2 < 0.15
        self.pp = p = Plot(self.FIG, (0, 2), (0, 80), "Time, years", "Latitude of the apogee, deg", [0, 0.5, 1, 1.5, 2], [0, 20, 40, 60, 80])
        self.pl = led = self.ledger(self.TXT, callout("26 560 km, e = 0.72", CYAN, 26), callout("Perigee 34° per year", ERR, 26, head="i = 55°"), callout("55°, 43°, 17°", ERR, 26, head="After 0, 1, 2 years"), callout("Perigee 0.1° per year", OKAY, 26, head="i = 63.4°"), gap=0.3)
        self.pf = (x, np.degrees(np.arcsin(np.sin(63.4 * D) * np.cos(w2 * x * D))))
        self.show([p, led[0]])
        t.at("At fifty-five degrees", led[1])
        t.at("The latitude of the", Create(p.line(x, f(x), ERR, 5)), p.dots([0, 1, 2], [55, f(1), f(2)], ERR, 0.1), led[2])

    def p_per_7(self, t):
        t.at("The apogee remains", Create(self.pp.line(*self.pf, OKAY, 5)), self.pl[3])
        t.at("In reality the Sun", label("Sun and Moon neglected", DIM, 21).move_to([-2.4, 1.72, 0]))

    def p_per_8(self, t):
        r = rates(A, ECC, INC)
        assert round(r[2] * PD, 1) == -3.5 and round(r[1] * PD, 1) == -3.4 and 6.9 < -(r[1] + r[2]) * PD < 7
        n = np.sqrt(MU / A ** 3)
        assert abs(0.75 * n * J2 * (RE / A / (1 - 1e-6)) ** 2 * np.sqrt(1 - 1e-6) * (3 * np.cos(INC) ** 2 - 1) / r[2] - 1) < 1e-3
        self.steps(t, (("", eq(r"\dot M = n\left[1 + \frac34\,J_2\left(\frac{R_E}{p}\right)^{2}\sqrt{1 - e^2}\,\left(3\cos^2 i - 1\right)\right]", size=54, color=AMBER, cap="Mean anomaly")), ("In our reference orbit", eq(r"\Delta\dot M = -3.5^\circ/\text{day},\qquad \dot\omega = -3.4^\circ/\text{day}", size=50, cap="Reference orbit, part of J2")), ("Together the satellite", callout("Almost 7° behind after one day", ERR, 30, head="Compared with a two-body orbit"))), gap=0.7)

    def p_per_9(self, t):
        r, n = rates(A, ECC, INC), np.sqrt(MU / A ** 3)
        s, dt = -(r[1] + r[2]) * DAY * A / 1e3, 2 * np.pi / (n + r[1] + r[2]) - T
        assert round(s, -1) == 840 and round(dt, 1) == 7.4
        self.steps(t, (("", callout("840 km after one day", ERR, 31, head="Distance along the track")), ("The time from one", eq(r"T_{\text{node}} = \frac{2\pi}{\dot M + \dot\omega} = T + 7.4\ \mathrm s", size=58, color=AMBER, cap="Nodal period")), ("This nodal period is", callout("Relevant for ground tracks: crossing of the equator", OKAY, 29))), gap=0.7)

    def p_per_10(self, t):
        self.steps(t, (("", eq(r"\dot\omega = 0:\quad i = 63.4^\circ,\ 116.6^\circ", size=62, color=AMBER, cap="Critical inclinations")), ("J two also changes", callout("Changed as well, and with it the nodal period", CYAN, 30, head="Mean anomaly"))), self.KEY, 0.9)

    # -- 7 frozen -----------------------------------------------------------------------------------------------------------------------------
    def p_frz_1(self, t):
        w = abs(rates(A, ECC, INC)[1] * PD)
        assert round(360 / w) == 106 and round(2 * A * ECC / 1e3) == 14
        self.steps(t, (("", callout("Inclination fixed by other requirements", CYAN, 29, head="Low orbit")), ("The perigee of our", callout("One turn in 106 days", AMBER, 30, head="Perigee of the reference orbit")), ("the altitude above", eq(r"2\,a\,e = 14\ \mathrm{km}", size=56, color=ERR, cap="Change of the altitude above a given latitude"))), gap=0.6)

    def p_frz_2(self, t):
        assert 400 < J2 / -J3 < 430
        th = np.linspace(0, 2 * PI, 240)
        o = np.array([-3.3, -0.3, 0])
        P3 = lambda s: (5 * s ** 3 - 3 * s) / 2                                                                                  # noqa: E731
        sh = VMobject(color=AMBER, stroke_width=5).set_points_as_corners([o + 2.0 * (1 + 0.09 * P3(np.sin(x))) * np.array([np.cos(x), np.sin(x), 0]) for x in th])
        led = self.ledger(self.TX, eq(r"J_3 = -2.53 \cdot 10^{-6}", size=48, color=AMBER, cap="Second extension of the model"), callout("North and south", CYAN, head="Difference"), callout("About 400 times smaller", DIM, head="Compared with J2"), callout("Divided by e", ERR, head="Effect on the perigee"), gap=0.35)
        self.show([Circle(radius=2.0, color=GREYN, stroke_width=3).move_to(o), Line(o + 2.5 * LEFT, o + 2.5 * RIGHT, color=GREYN, stroke_width=3), led[0]])
        t.at("describes a small difference", sh, label("Contribution of J3, drawn too large", DIM, 21).move_to(o + 2.75 * DOWN), led[1])
        t.at("It is about four", led[2])
        t.at("because its effect", led[3])

    def _evec(self):
        """Axes of the eccentricity vector in units of 0.001: (origin, scale)."""
        o, s = np.array([-3.3, -1.75, 0]), 1.35
        g = VGroup(arrow2(o + 2.9 * LEFT, o + 2.9 * RIGHT, DIM, 3), arrow2(o + 1.1 * DOWN, o + 4.0 * UP, DIM, 3), MathTex(r"e\cos\omega", font_size=32, color=DIM).move_to(o + np.array([2.6, -0.35, 0])), MathTex(r"e\sin\omega", font_size=32, color=DIM).move_to(o + np.array([-0.75, 3.85, 0])))
        return o, s, g

    def p_frz_3(self, t):
        o, s, g = self._evec()
        c = o + s * 1.07 * UP
        w = 50 * D
        led = self.ledger(self.TX, callout("Length e, angle ω", CYAN, 28, head="Eccentricity vector"), callout("Circle about the origin", OKAY, 28, head="J2 alone"), callout("Centre displaced to ω = 90°", AMBER, 28, head="J2 and J3"), gap=0.6)
        self.show([g])
        t.at("Its length is", arrow2(o, o + 0.7 * s * np.array([np.cos(w), np.sin(w), 0]), CYAN, 6), led[0])
        t.at("With J two alone", Circle(radius=0.7 * s, color=OKAY, stroke_width=4).move_to(o), led[1])
        t.at("J three displaces", Circle(radius=0.9 * s, color=AMBER, stroke_width=5).move_to(c), Dot(c, 0.1, color=AMBER), led[2])

    def p_frz_4(self, t):
        e = frozen()
        assert round(e, 4) == 0.0011
        self.steps(t, (("", callout("No secular and no long-periodic change of e and ω", OKAY, 29, head="Centre of the circle")), ("This is the frozen", eq(r"\omega = 90^\circ,\qquad e = 0.0011", size=62, color=AMBER, cap="Frozen orbit, 550 km, 97.6° (mean elements)")), ("The perigee is above", callout("Above the northernmost point of the orbit", CYAN, 29, head="Perigee"))), gap=0.7)

    def p_frz_5(self, t):
        e = frozen() * 1e3
        p = Plot((-6.75, 0.2, -3.2, 2.7), (-1.6, 1.6), (0, 2.6), "e cos ω, 10⁻³", "e sin ω, 10⁻³", [-1, 0, 1], [0, 0.5, 1, 1.5, 2, 2.5])
        led = self.ledger(self.TXT, callout("e = 0.0011, ω = 90°", AMBER, 27, head="Frozen point"), callout("About 100 days", CYAN, 26, head="One turn"), callout("Smaller circle", OKAY, 26, head="Closer start"), callout("Remains constant", ERR, 26, head="Injection error"), gap=0.3)
        self.show([p, p.dots([0], [e], AMBER, 0.12), led[0]])
        a, b = loop(0.0020) * 1e3, loop(0.0015) * 1e3
        assert np.hypot(a[0, -1] - a[0, 0], a[1, -1] - a[1, 0]) < 0.15
        t.at("In about one hundred", Create(p.line(a[0], a[1], CYAN, 5)), led[1], rt=1.5)
        t.at("The closer the start", Create(p.line(b[0], b[1], OKAY, 5)), led[2])
        t.at("An injection error", led[3])

    def p_frz_6(self, t):
        self.steps(t, (("", callout("Same altitude above the same latitude in every revolution", AMBER, 29, head="Constant geometry")), ("For an instrument the", callout("Constant scale of the images, constant overlap of the tracks", CYAN, 29, head="Camera")), ("An altimeter or a radar", callout("Smaller range of distances", OKAY, 29, head="Altimeter, radar"))), gap=0.6)

    def p_frz_7(self, t):
        self.steps(t, (("", callout("Mean elements: add the short-periodic part for the initial state", ERR, 29, head="Frozen values")), ("And the two zonal", callout("J2 and J3 give a first estimate", CYAN, 29, head="Accuracy")), ("In a published example", callout("About 10 % in a published example, numerical refinement", AMBER, 29, head="Higher harmonics"))), gap=0.6)

    def p_frz_8(self, t):
        self.steps(t, (("", callout("Effects of J2 and J3 on the perigee cancel", CYAN, 30, head="Frozen orbit")), ("The mean eccentricity", eq(r"\bar e \approx 0.001,\qquad \bar\omega = 90^\circ", size=62, color=AMBER)), ("the altitude over", callout("Constant altitude over each latitude", OKAY, 30))), self.KEY, 0.6)

    # -- 8 measurement ----------------------------------------------------------------------------------------------------------------------------
    def p_ver_1(self, t):
        a = node("Formula", 3.2, 1.1, AMBER, at=(-4.4, 1.2, 0), size=28)
        b = node("Numerical propagator\nwith the same J2 model", 4.6, 1.3, CYAN, at=(3.6, 1.2, 0), size=26)
        self.show([a])
        t.at("The reference is", b, link(a, b, "comparison"))
        t.at("The comparison detects", callout("Sign, units, factors", OKAY, 28, head="Detected")(5.9).move_to([-3.3, -1.4, 0]))
        t.at("It doesn't test", callout("Model itself: same physics", ERR, 28, head="Not detected")(5.9).move_to([3.3, -1.4, 0]))

    def p_ver_2(self, t):
        nm = ("Propagation over\nseveral revolutions", "Osculating\nelements", "Continuous\nangle", "Fit of a\nstraight line")
        bx = [node(s, 2.95, 1.35, c, at=(-5.0 + 3.34 * i, 0.9, 0), size=24) for i, (s, c) in enumerate(zip(nm, (CYAN, CYAN, ERR, AMBER)))]
        self.show([])
        t.at("The orbit is propagated", bx[0])
        t.at("Every state is", link(bx[0], bx[1]), bx[1])
        t.at("The angle is made", link(bx[1], bx[2]), bx[2])
        t.at("Then a straight line", link(bx[2], bx[3]), bx[3])
        t.at("its slope is", callout("Slope = secular rate,   residuals = short-periodic part", OKAY, 28)(12.6).move_to([0, -1.6, 0]))

    def p_ver_3(self, t):
        x = np.linspace(0, 5, 251)
        y = 358 + rates(A, ECC, INC)[0] * PD * x
        w = np.where(y >= 360, y - 360, y)
        c = np.polyfit(x, w, 1)
        assert c[0] < -80
        p = Plot(self.FIG, (0, 5), (-100, 500), "Time, days", "Node, deg", [0, 1, 2, 3, 4, 5], [0, 100, 200, 300, 400])
        led = self.ledger(self.TXT, callout("Jump from 360° to 0°", ERR, 28, head="Interval of the angle"), callout("Meaningless slope", ERR, 28, head="Fit through the jump"), callout("Remove differences above half a turn", OKAY, 28, head="First step"), gap=0.6)
        self.show([p])
        t.at("An angle between zero", p.dots(x[::6], w[::6], CYAN, 0.055), led[0])
        t.at("A fit through this", p.line(x, np.polyval(c, x), ERR, 4, dash=True), led[1])
        t.at("Differences of more", p.dots(x[::6], y[::6], OKAY, 0.055), led[2])

    def p_ver_4(self, t):
        x, om, _ = flight()
        q = np.array([0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 5, 6, 7, 8])
        f = np.array([np.polyfit(x[x <= k * T], om[x <= k * T], 1)[0] * DAY for k in q])
        v = rates(A, ECC, INC)[0] * PD
        assert 1.7 < f[0] / v < 1.85 and abs(f[8] / v - 1) < 1e-3
        p = Plot(self.FIG, (0, 8), (0.8, 1.8), "Length of the interval, revolutions", "Fitted rate, deg/day", [0, 1, 2, 3, 4, 5, 6, 7, 8], [0.8, 1.0, 1.2, 1.4, 1.6, 1.8])
        led = self.ledger(self.TXT, callout("Formula", OKAY, 28, head="Dashed line"), callout("Wrong by almost a factor of 2", ERR, 28, head="A quarter of a revolution"), callout("Deviation below 0.1 %", AMBER, 28, head="From 5 revolutions"), gap=0.6)
        self.show([p, p.line([0, 8], [v, v], OKAY, 4, dash=True), led[0]])
        t.at("The plot shows", p.line(q, f, CYAN, 3), p.dots(q, f, CYAN, 0.075))
        t.at("With a quarter", led[1])
        t.at("After five revolutions", led[2])

    def p_ver_5(self, t):
        x, om, _ = flight()
        k = x <= 15 * T
        f, v = np.polyfit(x[k], om[k], 1)[0] * DAY, rates(A, ECC, INC)[0] * PD
        assert round(f, 4) == 0.9867 and round(v, 4) == 0.9866 and abs(f / v - 1) < 3e-4
        tab = self._table(["Rate of the node", "deg/day"], [["Fit, 15 revolutions", "0.9867"], ["Formula, first order", "0.9866"]], align="lr", size=30, dy=1.1, width=11.0, colors={0: CYAN, 1: AMBER}, at=(-5.5, 1.9))
        self.show([tab.head, tab.r[0], tab.r[1]])
        t.at("A larger difference", callout("Indicates an error", ERR, 27, head="Larger difference")(5.4).move_to([-2.8, -2.2, 0]))
        t.at("A small remaining", callout("Expected: question in the lesson", OKAY, 27, head="Small difference")(5.4).move_to([2.8, -2.2, 0]))

    def p_ver_6(self, t):
        self.steps(t, (("", callout("Average over complete revolutions: no trend", OKAY, 29, head="Semi-major axis, J2 alone")), ("If it decreases", callout("Integrator loses energy: smaller tolerance", ERR, 29, head="Trend")), ("This separates a", note("Separates a numerical error from a physical effect", INK, 27))), gap=0.65)

    def p_ver_7(self, t):
        a = [node(s, w, 1.3, c, at=(x, 0.8, 0), size=25) for s, w, c, x in (("Node of the satellite,\ndaily", 3.7, CYAN, -4.7), ("Slope compared with\nthe required rate", 3.9, AMBER, 0.0), ("Date of the\nnext correction", 3.3, OKAY, 4.75))]
        self.show([])
        t.at("The node of an", a[0])
        t.at("its slope is compared", link(a[0], a[1]), a[1])
        t.at("it gives the date", link(a[1], a[2]), a[2])
        t.at("before the limit", callout("Correction before the limit of the window is reached", CYAN, 28)(12.4).move_to([0, -1.7, 0]))

    def p_ver_8(self, t):
        self.steps(t, (("", callout("Continuous angle, linear fit, several complete revolutions", AMBER, 30, head="Secular rate")), ("The comparison with", callout("Verifies the implementation, not the model", CYAN, 30, head="Comparison with the formula"))), self.KEY, 0.9)

    # -- summary ----------------------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Separates secular and periodic changes", CYAN, 30, head="Average over one revolution")), ("Semi-major axis, eccentricity", eq(r"a,\ e,\ i:\ \text{no secular change}", size=52)), ("The node, the argument", eq(r"\Omega,\ \omega,\ M:\ \text{constant rates, mean elements}", size=52, color=AMBER))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Node follows the mean Sun: 0.9856° per day, 97° to 100°", AMBER, 29, head="Sun-synchronous orbit")), ("At the critical inclination", callout("Perigee doesn't move: 63.4° and 116.6°", CYAN, 29, head="Critical inclination")), ("In a frozen orbit", callout("J3 compensates the motion of the perigee", OKAY, 29, head="Frozen orbit"))), gap=0.6)

    def p_recap_3(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Implementation", CYAN, 27, weight="BOLD"), bullet("Secular rates"), bullet("Sun-synchronous inclination"), bullet("Fit of a rate"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Derivation", CYAN, 27, weight="BOLD"), bullet("Rate of the node"), bullet("Condition for the inclination"), bullet("Ratio of the two rates"))
        self.show([a[0]])
        t.at("the secular rates", a[1])
        t.at("the sun-synchronous inclination", a[2])
        t.at("the fit of a rate", a[3])
        t.at("On paper you derive", b[0], b[1])
        t.at("the inclination condition", b[2])
        t.at("the ratio of", b[3])

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Conservative forces: constant mean size of the orbit", CYAN, 29, head="This lecture")), ("The next lecture adds", callout("Drag: loss of energy, lower orbit, limited lifetime", ERR, 29, head="Next lecture")), ("It is also the", note("4.3  Atmospheric drag and orbit lifetime", size=36))), gap=0.7)
