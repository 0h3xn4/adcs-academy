"""m03.L1 The two-body problem: the pictures (script: L1_two_body.script.md)."""

from functools import lru_cache

from adcs_academy.lecture_pro import *  # noqa: F403

MU, RE, J2 = 3.986004418e14, 6378137.0, 1.08262668e-3
LEO = RE + 550e3                                                       # radius of the circular example orbit
RP, RA = RE + 300e3, RE + 35786e3                                      # geostationary transfer orbit
VP = 10151.49                                                          # injection speed, m/s
r_, v_, h_, e_ = r"\mathbf r", r"\mathbf v", r"\mathbf h", r"\mathbf e"


def elements(r, v):
    """h, energy, a, e and p from a distance and a speed at a right angle to it."""
    h, eps = r * v, v * v / 2 - MU / r
    return h, eps, -MU / (2 * eps), abs(v * h / MU - 1), h * h / MU


HP, EPS, A, ECC, P = elements(RP, VP)
assert round(A / 1e3) == 24421 and round(ECC, 3) == 0.727 and round(P / 1e3) == 11530 and abs(A * (1 + ECC) - RA) < 1e3
assert round(HP / RA) == 1608 and round(EPS / 1e6, 1) == -8.2
T_GTO = 2 * np.pi * np.sqrt(A ** 3 / MU)
V_LEO, T_LEO = np.sqrt(MU / LEO), 2 * np.pi * np.sqrt(LEO ** 3 / MU)


def acc(x, ex=3.0):
    r = np.linalg.norm(x[:3])
    return np.r_[x[3:], -MU * RP ** (ex - 3) / r ** ex * x[:3]]


@lru_cache(None)
def run(step, revs=2, ex=3.0):
    """The transfer orbit with the Runge-Kutta method. A whole number of steps, so the end is the start point."""
    n = int(round(revs * T_GTO / step))
    h, x = revs * T_GTO / n, np.r_[RP, 0, 0, 0, VP, 0]
    out = [x]
    for _ in range(n):
        a = acc(x, ex)
        b = acc(x + h / 2 * a, ex)
        c = acc(x + h / 2 * b, ex)
        x = x + h / 6 * (a + 2 * b + 2 * c + acc(x + h * c, ex))
        out.append(x)
    return np.arange(n + 1) * h, np.array(out)


def energy(X):
    return np.sum(X[:, 3:] ** 2, 1) / 2 - MU / np.linalg.norm(X[:, :3], axis=1)


class Lecture(ProLecture):

    ORB = (-6.75, 1.4, -3.2, 2.6)                                      # the transfer orbit to scale

    # -- figures ------------------------------------------------------------------------------------------------
    def _orbit(self, e=ECC, a=2.95, c=(-2.9, -0.1), color=AMBER, sw=4, earth=RE / A):
        """An ellipse with the Earth in the focus, periapsis on the right. Returns the parts and a function nu -> point."""
        f = np.array([c[0] + a * e, c[1], 0.0])

        def pt(nu):
            q = a * (1 - e * e) / (1 + e * np.cos(nu))
            return f + q * np.array([np.cos(nu), np.sin(nu), 0])
        path = VMobject(color=color, stroke_width=sw).set_points_as_corners([pt(x) for x in np.linspace(0, 2 * np.pi, 241)])
        ball = Circle(radius=a * earth, stroke_color=C3, stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(f)
        return path, ball, f, pt

    # -- introduction -------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 3   Orbital mechanics   |   Lecture 1", CYAN, 25), label("The two-body problem", INK, 44, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        q = eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r", size=64, color=AMBER)(6).move_to([CX0, -0.6, 0], aligned_edge=LEFT)
        path, ball, f, pt = self._orbit(0.45, 2.6, (3.5, -0.4), earth=0.2)
        self.show([head, path, ball])
        t.at("It is the starting point", arrow2(f, pt(1.9), INK, 5), Dot(pt(1.9), 0.09, color=INK), q)

    def p_open_2(self, t):
        a = node("Orbit propagator", 3.3, 1.2, AMBER, at=(-4.6, -0.2, 0), size=26)
        names = ("Gravity-gradient torque", "Magnetic field", "Direction of the nadir", "Eclipse", "Payload, ground contacts")
        ns = [node(s, 4.6, 0.8, at=(3.4, 2.0 - 1.1 * i, 0), size=25) for i, s in enumerate(names)]
        ls = [link(a, n, via=[(0.0, -0.2), (0.0, n.get_center()[1])]) for n in ns]
        self.show([a])
        t.at("The gravity-gradient torque", ns[0], ls[0])
        t.at("the magnetic field", ns[1], ls[1])
        t.at("the direction of the nadir", ns[2], ls[2])
        t.at("the eclipse", ns[3], ls[3])
        t.at("Payload operations and", ns[4], ls[4])

    def p_open_3(self, t):
        d = 1.5 * 10 / LEO * V_LEO * 86400
        assert round(d / 1e3, 1) == 1.4
        self.steps(t, (("If the semi-major", callout("10 m", CYAN, 32, head="Error of the semi-major axis, altitude 550 km")), ("the predicted position", callout("1.4 km", ERR, 32, head="Position error after one day")), ("The error grows", callout("The error grows with every revolution.", AMBER, 28))), gap=0.7)

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumptions", CYAN, 27, weight="BOLD"), bullet("Spherically symmetric bodies"), bullet("Negligible satellite mass"), bullet("No other forces"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Not covered", CYAN, 27, weight="BOLD"), bullet("Flattening of the Earth"), bullet("Atmosphere"), bullet("Moon and Sun"), note("Perturbations: module 4", DIM, 25))
        self.show([a[0], a[1]])
        t.at("the satellite has", a[2])
        t.at("no other forces", a[3])
        t.at("The flattening of", b[0], b[1])
        t.at("the atmosphere", b[2])
        t.at("the Moon and", b[3])
        t.at("They are treated", b[4])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("the equation of motion", "the angular momentum", "the energy", "the eccentricity vector", "the types of orbits", "the orbital period", "a numerical propagator"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("write the equation", bullet("Write the equation of motion for a simulator", size=28)), ("compute the size", bullet("Compute size and shape from position and velocity", size=28)), ("estimate speeds", bullet("Estimate speeds and periods", size=28)), ("verify a numerical", bullet("Verify a propagation without a reference", size=28))), self.KEY, 0.5)

    # -- 1 equation of motion -------------------------------------------------------------------------------------
    def p_eom_1(self, t):
        o, e, s = np.array([-6.1, -2.7, 0]), np.array([-2.6, -1.0, 0]), np.array([-1.2, 1.6, 0])
        ax = VGroup(*[arrow2(o, o + d, GREYN, 4) for d in (1.3 * RIGHT, 1.3 * UP)], label("inertial frame", GREYN, 22).move_to(o + np.array([1.2, -0.35, 0])))
        ball = Circle(radius=0.5, stroke_color=C3, stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(e)
        sat = Dot(s, 0.12, color=INK)
        self.ef = [ax, ball, sat, arrow2(o, e, DIM, 3), arrow2(o, s, DIM, 3), arrow2(e, s, AMBER, 7), MathTex(r_, font_size=44, color=AMBER).move_to((e + s) / 2 + np.array([0.4, -0.1, 0]))]
        led = self.ledger((1.4, 6.75, -3.0, 2.3), callout("Earth to satellite", AMBER, head="Vector r"), callout("Axes must not rotate", CYAN, head="Condition for the frame"), callout("Earth-centred inertial frame", DIM, head="ECI"), gap=0.6)
        self.show(self.ef[:5])
        t.at("The vector r points", *self.ef[5:], led[0])
        t.at("The frame may move", led[1])
        t.at("In the lectures of", led[2])

    def p_eom_2(self, t):
        self.steps(t, (("", eq(r"\mathbf F_{\mathrm{sat}} = -\frac{G\,m_E\,m_s}{r^2}\,\frac{\mathbf r}{r} = -\mathbf F_E", size=52, cap="Law of gravitation")), ("We divide each force", eq(r"\ddot{\mathbf r}_{\mathrm{sat}} = -\frac{G\,m_E}{r^2}\,\frac{\mathbf r}{r},\qquad \ddot{\mathbf r}_E = +\frac{G\,m_s}{r^2}\,\frac{\mathbf r}{r}", size=48, cap="Accelerations")), ("The result is", eq(r"\ddot{\mathbf r} = \ddot{\mathbf r}_{\mathrm{sat}} - \ddot{\mathbf r}_E", size=52, color=AMBER, cap="Relative motion"))), gap=0.55)

    def p_eom_3(self, t):
        self.steps(t, (("", eq(r"\ddot{\mathbf r} = -\frac{G\,(m_E + m_s)}{r^2}\,\frac{\mathbf r}{r}", size=56)), ("The mass of the satellite", eq(r"m_s \ll m_E", size=50, cap="Satellite mass neglected")), ("The product of", eq(r"\mu = G\,m_E = 3.986\,004\,418 \cdot 10^{14}\ \mathrm{m^3/s^2}", size=50, color=AMBER, cap="Gravitational parameter of the Earth"))), gap=0.7)

    def p_eom_4(self, t):
        self.steps(t, (("", eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r", size=72, color=AMBER, cap="Two-body equation")), ("The magnitude of", eq(r"\|\ddot{\mathbf r}\| = \frac{\mu}{r^2}", size=56, cap="Magnitude")), ("One power of", eq(r"\frac{\mu}{r^3}\,\mathbf r = \frac{\mu}{r^2}\cdot\frac{\mathbf r}{r}", size=50, cap="Unit vector"))), gap=0.45)

    def p_eom_5(self, t):
        self.steps(t, (("The state contains", eq(r"\mathbf x = \begin{bmatrix}\mathbf r\\ \mathbf v\end{bmatrix} \in \mathbb R^6", size=52, cap="State")), ("The derivative of", eq(r"\dot{\mathbf x} = \begin{bmatrix}\mathbf v\\ -\mu\,\mathbf r / r^3\end{bmatrix} = \mathbf f(t,\ \mathbf x)", size=54, color=AMBER, cap="First-order form")), ("This is the same", callout("The integrator of module 2 is used again.", CYAN, 28))), gap=0.6)

    def p_eom_6(self, t):
        g = MU / LEO ** 2
        assert round(g, 1) == 8.3 and round(g / (MU / RE ** 2) * 100) == 85
        h = np.linspace(0, 1000, 101)
        p = Plot(self.FIG, (0, 1000), (0, 10), "Altitude, km", "Gravitational acceleration, m/s²", [0, 250, 500, 750, 1000], [0, 2, 4, 6, 8, 10])
        led = self.ledger(self.TXT, callout("8.3 m/s²", AMBER, 32, head="Altitude 550 km"), callout("85 % of the value on the ground", CYAN), callout("The path follows the curvature of the Earth.", OKAY, head="Orbital speed"), gap=0.55)
        self.show([p, p.line(h, MU / (RE + 1e3 * h) ** 2, CYAN, 5)])
        t.at("the acceleration is eight", p.dots([550], [g], AMBER, 0.12), led[0])
        t.at("about eighty-five percent", led[1])
        t.at("Its speed is", led[2])

    def p_eom_7(self, t):
        a = 1.5 * J2 * MU * RE ** 2 / LEO ** 4
        assert round(a * 1e3) == 11 and round(a / (MU / LEO ** 2) * 100, 2) == 0.14
        tab = Table(["Acceleration, 550 km", "m/s²", "Relative"], [["Two-body term", "8.3", "1"], ["Flattening of the Earth", "0.011", "0.14 %"]], align="lrr", size=29, dy=0.95, width=11.6, colors={0: AMBER}).move_to([-5.8, 1.9, 0], aligned_edge=UP + LEFT)
        q = eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r + \mathbf a_{\mathrm{pert}}", size=54, cap="Precise propagator")(11).move_to([-5.8, -2.1, 0], aligned_edge=LEFT)
        self.show([tab.head, tab.r[0]])
        t.at("Its acceleration is", tab.r[1])
        t.at("In a precise", q)

    def p_eom_8(self, t):
        self.steps(t, (("", eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r", size=76, color=AMBER)), ("It is valid", callout("Inertial frame, negligible satellite mass, spherical Earth", CYAN, 28, head="Validity"))), self.KEY, 0.9)

    # -- 2 angular momentum -------------------------------------------------------------------------------------------
    def p_mom_1(self, t):
        self.steps(t, (("", eq(r"\ddot{\mathbf r} + \frac{\mu}{r^3}\,\mathbf r = 0", size=54, cap="Equation of motion")), ("We form the cross", eq(r"\mathbf r \times \ddot{\mathbf r} + \frac{\mu}{r^3}\,\mathbf r \times \mathbf r = 0", size=54, color=AMBER, cap="Cross product with the position"))), gap=0.9)

    def p_mom_2(self, t):
        self.steps(t, (("", eq(r"\mathbf r \times \ddot{\mathbf r} = 0", size=50, cap="Acceleration parallel to the position")), ("The left side", eq(r"\frac{d}{dt}\left(\mathbf r \times \mathbf v\right) = \mathbf v \times \mathbf v + \mathbf r \times \ddot{\mathbf r} = 0", size=50)), ("The vector h", eq(r"\mathbf h = \mathbf r \times \mathbf v = \text{const.}", size=60, color=AMBER, cap="Specific angular momentum"))), gap=0.6)

    def _plane(self):
        v = View(-50, 22).at((-3.4, -0.9), 2.7)
        a = np.linspace(0, 2 * np.pi, 91)
        X = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        disc = Polygon(*[v.p(x) for x in X[:-1]], color=AMBER, stroke_width=4, fill_color=AMBER, fill_opacity=0.10)
        g = globe(v, 0.42)
        r, w = np.array([np.cos(0.5), np.sin(0.5), 0]), np.array([-np.sin(0.5), np.cos(0.5), 0])
        return v, disc, g, r, w

    def p_mom_3(self, t):
        v, disc, g, r, w = self._plane()
        O = np.zeros(3)                                                                   # noqa: E741
        led = self.ledger((1.6, 6.75, -3.0, 2.3), eq(r"\mathbf h \cdot \mathbf r = 0,\quad \mathbf h \cdot \mathbf v = 0", size=EQ), callout("One plane through the centre of the Earth", AMBER, head="Orbital plane"), callout("Direction of h", CYAN, head="Orientation in space"), gap=0.65)
        z = np.array([0, 0, 1.05])
        self.show([disc, g, arrow2(v.p(O), v.p(z), CYAN, 7), MathTex(h_, font_size=44, color=CYAN).move_to(v.p(z) + np.array([0.35, 0, 0]))])
        t.at("Position and velocity", arrow2(v.p(O), v.p(r), INK, 6), MathTex(r_, font_size=40).move_to(v.p(0.7 * r) + np.array([0, -0.35, 0])), arrow2(v.p(r), v.p(r + 0.6 * w), OKAY, 6), MathTex(v_, font_size=40, color=OKAY).move_to(v.p(r + 0.7 * w)), led[0])
        t.at("This is the orbital", led[1])
        t.at("Its orientation in", led[2])

    def p_mom_4(self, t):
        path, ball, f, pt = self._orbit(0.55, 2.6, (-3.2, -0.7), earth=0.13)
        nu = 1.2
        c, rad = pt(nu), unit(pt(nu) - f)
        hor = np.array([-rad[1], rad[0], 0])
        vel = unit(pt(nu + 0.01) - pt(nu - 0.01))
        ang = np.degrees(np.arccos(vel @ hor))
        arc = Arc(radius=1.0, start_angle=np.arctan2(vel[1], vel[0]), angle=np.radians(ang), arc_center=c, color=AMBER, stroke_width=5)
        led = self.ledger((1.5, 6.75, -3.0, 2.3), eq(r"h = r\,v \cos\gamma", size=54, color=AMBER, cap="Flight-path angle γ"), eq(r"h = r_p\,v_p = r_a\,v_a", size=50, cap="Lowest and highest point"), gap=1.0)
        self.show([path, ball, arrow2(f, c, INK, 5), MathTex("r", font_size=38).move_to((f + c) / 2 + np.array([0.3, 0.1, 0]))])
        t.at("It is equal to", led[0], arrow2(c, c + 1.7 * vel, OKAY, 6), MathTex("v", font_size=38, color=OKAY).move_to(c + 1.95 * vel), DashedLine(c, c + 1.7 * hor, color=DIM, stroke_width=4), arc, MathTex(r"\gamma", font_size=38, color=AMBER).move_to(c + 1.05 * hor - 0.32 * rad))
        t.at("At the lowest", Dot(pt(0), 0.1, color=C2), Dot(pt(PI), 0.1, color=C1), led[1])

    def p_mom_5(self, t):
        path, ball, f, pt = self._orbit()
        self.of = VGroup(path, ball)
        led = self.ledger(self.TXT, label("Geostationary transfer orbit", CYAN, 25, weight="BOLD"), callout("300 km,  10.15 km/s", C2, head="Lowest point"), callout("35 786 km,  1.61 km/s", C1, head="Highest point"), eq(r"v_a = \frac{r_p\,v_p}{r_a}", size=EQ, color=AMBER), gap=0.5)
        self.show([path, ball, led[0]])
        t.at("It begins at", Dot(pt(0), 0.1, color=C2), led[1])
        t.at("The highest point", Dot(pt(PI), 0.1, color=C1))
        t.at("The constant h gives", led[2], led[3])

    def p_mom_6(self, t):
        path, ball, f, pt = self._orbit(0.6, 3.0, (-3.2, -0.1), earth=0.12)
        E = lambda M: self._kepler(M, 0.6)                                                 # noqa: E731
        nu = lambda M: 2 * np.arctan2(np.sqrt(1.6) * np.sin(E(M) / 2), np.sqrt(0.4) * np.cos(E(M) / 2))    # noqa: E731

        def sector(m0, m1, col):
            a = np.linspace(nu(m0), nu(m1), 40)
            return Polygon(f, *[pt(x) for x in a], color=col, stroke_width=2, fill_color=col, fill_opacity=0.45)
        led = self.ledger((1.5, 6.75, -3.0, 2.3), eq(r"\frac{dA}{dt} = \frac12\,r^2\,\dot\nu = \frac h2", size=52, color=AMBER, cap="Area per unit of time"), callout("Equal areas in equal times", CYAN, 28, head="Kepler's second law"), callout("Fast near the Earth, slow far away", OKAY), gap=0.65)
        self.show([path, ball])
        t.at("sweeps an area", sector(0, 0.45, C2), sector(PI - 0.225, PI + 0.225, C1), led[0])
        t.at("It is constant", led[1])
        t.at("The satellite is therefore", led[2])

    @staticmethod
    def _kepler(M, e):
        E = M
        for _ in range(50):
            E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        return E

    def p_mom_7(self, t):
        s, X = run(60)
        r = np.linalg.norm(X[:, :3], axis=1)
        n = len(s) // 2
        share = np.mean(r[:n] > RE + 20000e3)
        assert abs(share - 0.69) < 0.006
        p = Plot(self.FIG, (0, T_GTO / 3600), (0, 40000), "Time, h", "Altitude, km", [0, 2, 4, 6, 8, 10], [0, 10000, 20000, 30000, 40000], fy=lambda v: f"{v:,}")
        led = self.ledger(self.TXT, callout("69 % of the time", AMBER, 30, head="Above 20 000 km"), callout("a few minutes", ERR, 30, head="Lowest part"), callout("Power, temperature, manoeuvres", CYAN, head="Influence on"), gap=0.55)
        self.show([p, Create(p.line(s[:n] / 3600, (r[:n] - RE) / 1e3, INK, 5))])
        t.at("the satellite spends", p.line([0, T_GTO / 3600], [20000, 20000], AMBER, 4, dash=True), led[0])
        t.at("The passage through", led[1])
        t.at("For a power", led[2])

    def p_mom_8(self, t):
        self.steps(t, (("", eq(r"\mathbf h = \mathbf r \times \mathbf v = \text{const.}", size=68, color=AMBER, cap="Every central force")), ("Its direction defines", callout("Orbital plane", CYAN, 29, head="Direction")), ("its magnitude is", callout("Twice the area per unit of time", CYAN, 29, head="Magnitude"))), self.KEY, 0.55)

    # -- 3 energy ----------------------------------------------------------------------------------------------------------
    def p_ene_1(self, t):
        self.steps(t, (("We multiply", eq(r"\mathbf v \cdot \ddot{\mathbf r} + \frac{\mu}{r^3}\,\mathbf v \cdot \mathbf r = 0", size=52, cap="Dot product with the velocity")), ("The first term", eq(r"\mathbf v \cdot \dot{\mathbf v} = \frac{d}{dt}\,\frac{v^2}{2}", size=48)), ("The second term", eq(r"\frac{\mu}{r^2}\,\dot r = \frac{d}{dt}\left(-\frac{\mu}{r}\right)", size=48))), gap=0.55)

    def p_ene_2(self, t):
        self.steps(t, (("", eq(r"\varepsilon = \frac{v^2}{2} - \frac{\mu}{r} = \text{const.}", size=66, color=AMBER, cap="Specific mechanical energy")), ("The unit is", eq(r"\mathrm{J/kg} = \mathrm{m^2/s^2}", size=48, cap="Unit")), ("Vallado uses", eq(r"\varepsilon \equiv \xi", size=44, cap="Notation in Vallado"))), gap=0.6)

    def p_ene_3(self, t):
        x = np.linspace(RE / 1e3, 60000, 300)
        p = Plot(self.FIG, (0, 60000), (-70, 10), "Distance from the centre, km", "Energy, MJ/kg", [0, 20000, 40000, 60000], [-60, -40, -20, 0], fx=lambda v: f"{v:,}", fy=lambda v: str(v).replace("-", "−"))
        led = self.ledger(self.TXT, callout("Zero at an infinite distance", CYAN, head="Convention"), callout("Negative energy", AMBER, head="Closed orbit"), callout("Energy missing for an escape", ERR, head="Magnitude"), gap=0.6)
        self.show([p, p.line(x, -MU / (x * 1e3) / 1e6, C3, 5), p.tag("potential energy", 26000, -22, C3, RIGHT, 0.1, 22)])
        t.at("it is placed", led[0])
        t.at("The energy of", p.line([RP / 1e3, RA / 1e3], [EPS / 1e6] * 2, AMBER, 6), p.tag("transfer orbit", 23000, EPS / 1e6, AMBER, UP, 0.12, 22), led[1])
        t.at("The negative value", led[2])

    def p_ene_4(self, t):
        self.steps(t, (("If we insert", eq(r"\varepsilon = \frac{h^2}{2\,r_p^2} - \frac{\mu}{r_p},\quad r_p = a(1-e),\quad h^2 = \mu\,a(1-e^2)", size=44, cap="Lowest point")), ("The result is", eq(r"\varepsilon = -\frac{\mu}{2a}", size=70, color=AMBER, cap="Energy and semi-major axis")), ("half of the longest", note("a: half of the longest diameter", DIM, 26))), gap=0.65)

    def p_ene_5(self, t):
        k = [VP ** 2 / 2e6, MU / RP / 1e6, (HP / RA) ** 2 / 2e6, MU / RA / 1e6]
        assert [round(x, 1) for x in k] == [51.5, 59.7, 1.3, 9.5] and abs((k[0] - k[1]) - (k[2] - k[3])) < 0.01
        tab = Table(["Point", "Kinetic", "Potential", "Sum, MJ/kg"], [["Lowest, 300 km", "51.5", "−59.7", "−8.2"], ["Highest, 35 786 km", "1.3", "−9.5", "−8.2"]], align="lrrr", size=29, dy=1.05, width=12.2).move_to([-6.1, 1.6, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("At the lowest", VGroup(*tab.r[0][:3], tab.r[0][-1]))
        t.at("At the highest", VGroup(*tab.r[1][:3], tab.r[1][-1]))
        t.at("The sum is", tab.r[0][3].set_color(AMBER), tab.r[1][3].set_color(AMBER))

    def p_ene_6(self, t):
        a = node("Navigation receiver", 3.0, 1.2, C3, at=(-5.0, 0.8, 0), size=25)
        b = node("Position, velocity", 2.9, 1.2, at=(-1.3, 0.8, 0), size=25)
        c = node("Energy", 2.0, 1.2, AMBER, at=(2.0, 0.8, 0), size=26)
        d = node("Semi-major axis", 2.5, 1.2, OKAY, at=(5.2, 0.8, 0), size=26)
        g = callout("One measurement gives a first estimate of the orbit.", CYAN, 28)(12.2).move_to([0.0, -1.8, 0])
        self.show([b])
        t.at("give the energy", link(b, c), c)
        t.at("the energy gives", link(c, d), d)
        t.at("A navigation receiver", a, link(a, b))
        t.at("a single measurement", g)

    def p_ene_7(self, t):
        self.steps(t, (("", eq(r"\frac{v^2}{2} - \frac{\mu}{r} = -\frac{\mu}{2a}", size=62, cap="Two expressions for the energy")), ("The result is", callout("Speed at any distance for a known semi-major axis", AMBER, 28, head="Vis-viva equation")), ("You derive it", callout("Derivation D1", DIM, 28, head="Work in the lesson"))), gap=0.65)

    def p_ene_8(self, t):
        a2 = -MU / (2 * ((VP + 1) ** 2 / 2 - MU / RP))
        da = (a2 - A) / 1e3
        assert round(da) == 30 and round(2 * da) == 61 and round(10 / (2 * da) / VP * 1e5) == 2
        tab = Table(["Injection speed + 1 m/s", "Change"], [["Semi-major axis", "+ 30 km"], ["Highest point", "+ 61 km"]], align="lr", size=30, dy=1.0, width=10.6, colors={1: ERR}).move_to([-5.3, 2.0, 0], aligned_edge=UP + LEFT)
        g = callout("Speed error below 2 · 10⁻⁵ for 10 km at the highest point", AMBER, 28, head="Requirement for the launcher")(10.6).move_to([0, -2.0, 0])
        self.show([tab.head])
        t.at("the semi-major axis increases", tab.r[0])
        t.at("the highest point by", tab.r[1])
        t.at("An error of less", g)

    def p_ene_9(self, t):
        self.steps(t, (("", eq(r"\varepsilon = \frac{v^2}{2} - \frac{\mu}{r}", size=68, color=AMBER)), ("It is constant", eq(r"\varepsilon = -\frac{\mu}{2a} = \text{const.}", size=68, color=AMBER))), self.KEY, 0.8)

    # -- 4 eccentricity vector ------------------------------------------------------------------------------------------------
    def p_ecc_1(self, t):
        self.steps(t, (("We form the cross", eq(r"\mathbf v \times \mathbf h", size=54, cap="In the orbital plane")), ("The result is", eq(r"\mathbf e = \frac{\mathbf v \times \mathbf h}{\mu} - \frac{\mathbf r}{r}", size=72, color=AMBER, cap="Eccentricity vector"))), gap=0.9)

    def p_ecc_2(self, t):
        path, ball, f, pt = self._orbit(0.55, 3.0, (-3.2, -0.1), earth=0.13)
        self.show([path, ball])
        led = self.ledger((1.5, 6.75, -3.0, 2.3), callout("Points to the periapsis", AMBER, head="Direction"), callout("Eccentricity e", AMBER, head="Magnitude"), callout("Property of the inverse square law", CYAN, head="Constant"), gap=0.6)
        t.at("it points to the periapsis", arrow2(f, f + 1.1 * RIGHT + 1e-3 * UP, AMBER, 8), MathTex(e_, font_size=46, color=AMBER).move_to(f + np.array([0.75, 0.4, 0])), Dot(pt(0), 0.1, color=C2), label("periapsis", C2, 23).next_to(pt(0), RIGHT, buff=0.15), led[0])
        t.at("Its magnitude is", led[1])
        t.at("That the vector", led[2])

    def p_ecc_3(self, t):
        path, ball, f, pt = self._orbit(0.55, 3.0, (-3.2, -0.1), earth=0.13)
        nu = 2.0
        self.cl = led = self.ledger((1.2, 6.75, -3.2, 2.3), eq(r"\mathbf e \cdot \mathbf r = e\,r\cos\nu", size=46, cap="Left side"), eq(r"\frac{\mathbf r \cdot (\mathbf v \times \mathbf h)}{\mu} - \frac{\mathbf r \cdot \mathbf r}{r} = \frac{h^2}{\mu} - r", size=38, cap="Right side"), eq(r"r = \frac{p}{1 + e\cos\nu}", size=58, color=AMBER, cap="Orbit equation"), gap=0.5)
        self.show([path, ball, arrow2(f, f + 1.1 * RIGHT + 1e-3 * UP, AMBER, 7), MathTex(e_, font_size=42, color=AMBER).move_to(f + np.array([0.75, -0.4, 0]))])
        t.at("the position vector r", arrow2(f, pt(nu), INK, 6), MathTex(r_, font_size=42).move_to((f + pt(nu)) / 2 + np.array([-0.35, -0.2, 0])))
        t.at("the true anomaly", Arc(radius=0.75, start_angle=0, angle=nu, arc_center=f, color=CYAN, stroke_width=5), MathTex(r"\nu", font_size=42, color=CYAN).move_to(f + np.array([0.55, 0.85, 0])))
        t.at("The left side", led[0])

    def p_ecc_4(self, t):
        t.at("r dotted with", self.cl[1])
        t.at("The distance is p", self.cl[2])

    def p_ecc_5(self, t):
        path, ball, f, pt = self._orbit(0.55, 3.0, (-3.2, -0.1), earth=0.13)
        led = self.ledger((1.4, 6.75, -3.0, 2.3), eq(r"p = \frac{h^2}{\mu}", size=58, color=AMBER, cap="Parameter"), callout("Distance at ν = 90°", AMBER), callout("Conic section, Earth in one focus", CYAN, head="Kepler's first law"), gap=0.65)
        self.show([path, ball, led[0]])
        t.at("It is the distance", arrow2(f, pt(PI / 2), AMBER, 7), MathTex("p", font_size=44, color=AMBER).move_to((f + pt(PI / 2)) / 2 + np.array([0.35, 0.1, 0])), led[1])
        t.at("The equation describes", led[2])

    def p_ecc_6(self, t):
        self.steps(t, (("The smallest distance", eq(r"r_p = a\,(1 - e)", size=56, color=C2, cap="Periapsis")), ("the largest distance", eq(r"r_a = a\,(1 + e)", size=56, color=C1, cap="Apoapsis")), ("They are measured", callout(MathTex(r"\text{altitude} = r - R_E,\qquad R_E = 6\,378\ \mathrm{km}", font_size=EQ, color=INK), ERR, head="Distance is not altitude"))), gap=0.65)

    def p_ecc_7(self, t):
        path, ball, f, pt = self._orbit()
        led = self.ledger(self.TXT, label("From one position and velocity", CYAN, 24, weight="BOLD"), eq(r"a = 24\,421\ \mathrm{km}", size=46), eq(r"e = 0.727", size=46), eq(r"p = 11\,530\ \mathrm{km}", size=46), gap=0.6)
        self.show([led[0], ball, Create(path)])
        t.at("a semi-major axis", led[1])
        t.at("an eccentricity of", led[2])
        t.at("The parameter p is", led[3])
        t.at("The plot shows", label("Earth and orbit to scale", DIM, 23).move_to([-2.9, -2.9, 0]))

    def p_ecc_8(self, t):
        path, ball, f, pt = self._orbit(0.55, 2.7, (-3.4, -0.2), earth=0.13)
        led = self.ledger((1.6, 6.75, -3.0, 2.3), callout("No rotation in the plane", OKAY, head="Ideal model"), callout("The ellipse rotates.", ERR, head="Real Earth, flattened"), callout("Direction of e", AMBER, head="Indicator for perturbations"), gap=0.6)
        turned = [VMobject(color=ERR, stroke_width=3, stroke_opacity=0.75).set_points_as_corners([f + rz(x) @ (pt(n) - f) for n in np.linspace(0, 2 * np.pi, 181)]) for x in (0.18, 0.36)]
        ar = arrow2(f, f + 1.5 * RIGHT + 1e-3 * UP, AMBER, 7)
        self.show([path, ball, ar, led[0]])
        t.at("The flattening of", *turned, led[1])
        t.at("In a simulation", led[2])

    def p_ecc_9(self, t):
        self.steps(t, (("", eq(r"\mathbf e = \frac{\mathbf v \times \mathbf h}{\mu} - \frac{\mathbf r}{r}", size=64, color=AMBER, cap="Shape, direction of the periapsis")), ("The orbit is", eq(r"r = \frac{p}{1 + e\cos\nu}", size=64, color=AMBER, cap="Orbit equation"))), self.KEY, 0.7)

    # -- 5 types ------------------------------------------------------------------------------------------------------------------
    def p_typ_1(self, t):
        self.tt = tab = Table(["Orbit", "Eccentricity", "Energy", "Semi-major axis"], [["Circle", "$e = 0$", "negative", "$a = r$"], ["Ellipse", "$0 < e < 1$", "negative", "$a > 0$"], ["Parabola", "$e = 1$", "zero", "infinite"], ["Hyperbola", "$e > 1$", "positive", "$a < 0$"]], size=28, dy=0.88, width=12.6, colors={0: OKAY, 1: OKAY, 2: AMBER, 3: ERR}).move_to([-6.3, 2.35, 0], aligned_edge=UP + LEFT)
        part = lambda i: VGroup(*tab.r[i][:3], tab.r[i][-1])                               # noqa: E731
        self.show([VGroup(*tab.head[:3], tab.head[-1])])
        t.at("the orbit is a circle", part(0))
        t.at("it is an ellipse", part(1))
        t.at("The parabola has", part(2))
        t.at("the hyperbola has", part(3))

    def p_typ_2(self, t):
        t.at("It is positive", self.tt.head[3], self.tt.r[0][3], self.tt.r[1][3])
        t.at("infinite for the parabola", self.tt.r[2][3])
        t.at("negative for the hyperbola", self.tt.r[3][3])
        t.at("The angular momentum and", callout("h and e are defined for all types.", CYAN, 27)(12.6).move_to([0, -2.7, 0]))

    def p_typ_3(self, t):
        assert round(V_LEO / 1e3, 2) == 7.59
        self.steps(t, (("In a circular orbit", eq(r"r = a", size=52, cap="Circular orbit")), ("the speed is the square", eq(r"v_c = \sqrt{\frac{\mu}{r}}", size=68, color=AMBER, cap="Circular speed")), ("At an altitude", callout("7.59 km/s", AMBER, 32, head="Altitude 550 km"))), gap=0.6)

    def p_typ_4(self, t):
        v = np.sqrt(2 * MU / RP)
        assert round(v / 1e3, 2) == 10.93
        self.steps(t, (("", eq(r"\varepsilon = \frac{v^2}{2} - \frac{\mu}{r} = 0", size=52, cap="Limit case")), ("It is the square root", eq(r"v_{\mathrm{esc}} = \sqrt{\frac{2\mu}{r}} = \sqrt2\,v_c", size=54, color=AMBER, cap="Escape speed")), ("At three hundred", callout("10.93 km/s, independent of the direction", AMBER, 30, head="Altitude 300 km"))), gap=0.6)

    def p_typ_5(self, t):
        h = np.linspace(200, 2000, 120)
        r = RE + 1e3 * h
        vc, ve = np.sqrt(MU / r) / 1e3, np.sqrt(2 * MU / r) / 1e3
        assert round(np.sqrt(2 * MU / RP) - VP) == 774
        p = Plot(self.FIG, (0, 2000), (6, 12), "Altitude, km", "Speed, km/s", [0, 500, 1000, 1500, 2000], [6, 7, 8, 9, 10, 11, 12])
        led = self.ledger(self.TXT, callout("10.15 km/s", AMBER, 30, head="Injection at 300 km"), callout("774 m/s missing", ERR, 30, head="Escape"), callout("between the curves", OKAY, 28, head="Closed orbits"), gap=0.6)
        self.show([p, p.line(h, vc, CYAN, 5), p.tag("circular speed", 1250, 7.2, CYAN, DOWN, 0.2, 22), p.line(h, ve, ERR, 5), p.tag("escape speed", 1250, 10.2, ERR, UP, 0.2, 22)])
        t.at("The injection into", p.dots([300], [VP / 1e3], AMBER, 0.13), led[0])
        t.at("Only seven hundred", led[1])
        t.at("All closed orbits", p.line([300, 300], [np.sqrt(MU / RP) / 1e3, np.sqrt(2 * MU / RP) / 1e3], AMBER, 5), led[2])

    def p_typ_6(self, t):
        tab = Table(["Satellite", "Eccentricity"], [["International Space Station", "0.001"], ["Landsat 7", "0.0002"]], align="lr", size=30, dy=1.0, width=10.6).move_to([-5.3, 1.9, 0], aligned_edge=UP + LEFT)
        g = callout("Poorly defined, sensitive to small errors", ERR, 28, head="Direction of the periapsis")(10.6).move_to([0, -2.0, 0])
        self.show([tab.head])
        t.at("for the Space Station", tab.r[0])
        t.at("for Landsat seven", tab.r[1])
        t.at("In such cases", g)

    def p_typ_7(self, t):
        self.steps(t, (("", callout(MathTex(r"\varepsilon < 0\ \text{closed},\qquad \varepsilon = 0\ \text{limit},\qquad \varepsilon > 0\ \text{escape}", font_size=42, color=INK), CYAN, head="Sign of the energy")), ("The circular speed", eq(r"v_c = \sqrt{\frac{\mu}{r}},\qquad v_{\mathrm{esc}} = \sqrt2\,v_c", size=62, color=AMBER))), self.KEY, 0.9)

    # -- 6 period -------------------------------------------------------------------------------------------------------------------
    def p_per_1(self, t):
        path, ball, f, pt = self._orbit(0.55, 3.0, (-3.2, -0.1), earth=0.13)
        c, b = np.array([-3.2, -0.1, 0]), 3.0 * np.sqrt(1 - 0.55 ** 2)
        led = self.ledger((1.4, 6.75, -3.0, 2.3), eq(r"\frac{dA}{dt} = \frac h2", size=48, cap="Kepler's second law"), eq(r"A = \pi\,a\,b", size=48, cap="Area of the ellipse"), eq(r"T = \frac{2\pi\,a\,b}{h}", size=56, color=AMBER, cap="Period"), gap=0.5)
        self.show([path, ball])
        t.at("The area per unit", led[0])
        t.at("the complete area", path.copy().set_fill(AMBER, 0.12), Line(c, c + 3 * LEFT, color=INK, stroke_width=5), MathTex("a", font_size=40).move_to(c + np.array([-1.5, 0.3, 0])), Line(c, c + b * UP, color=CYAN, stroke_width=5), MathTex("b", font_size=40, color=CYAN).move_to(c + np.array([0.3, 1.2, 0])), led[1])
        t.at("The period is", led[2])

    def p_per_2(self, t):
        assert np.isclose(2 * np.pi * A ** 2 * np.sqrt(1 - ECC ** 2) / HP, T_GTO)
        self.steps(t, (("", eq(r"b = a\sqrt{1 - e^2},\qquad h = \sqrt{\mu\,a\,(1 - e^2)}", size=46)), ("The period is", eq(r"T = 2\pi\,\sqrt{\frac{a^3}{\mu}}", size=74, color=AMBER, cap="Kepler's third law")), ("Two orbits with", callout("Same semi-major axis: same period, for every shape", CYAN, 28))), gap=0.6)

    def p_per_3(self, t):
        self.steps(t, (("", eq(r"n = \frac{2\pi}{T} = \sqrt{\frac{\mu}{a^3}}", size=68, color=AMBER, cap="Mean motion")), ("In a circular orbit", callout("Actual angular rate", OKAY, 28, head="Circular orbit")), ("in an ellipse", callout("Average angular rate", CYAN, 28, head="Ellipse"))), gap=0.6)

    def p_per_4(self, t):
        geo = (MU * (86164.09 / 2 / np.pi) ** 2) ** (1 / 3)
        assert round(T_LEO / 60, 1) == 95.6 and round(86400 / T_LEO) == 15 and round(T_GTO / 3600, 1) == 10.6 and round(geo / 1e3) == 42164
        tab = Table(["Orbit", "Semi-major axis, km", "Period"], [["Altitude 550 km", "6 928", "95.6 min"], ["Transfer orbit", "24 421", "10.6 h"], ["Geosynchronous", "42 164", "23.93 h"]], align="lrr", size=30, dy=1.0, width=12.0).move_to([-6.0, 1.9, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("At five hundred", tab.r[0])
        t.at("The transfer orbit needs", tab.r[1])
        t.at("For a period", tab.r[2])

    def p_per_5(self, t):
        assert round(1.5 * 10 / LEO * T_LEO * 1e3) == 12
        self.steps(t, (("A relative error", eq(r"\frac{\Delta T}{T} = \frac32\,\frac{\Delta a}{a}", size=66, color=AMBER, cap="Derivative of the third law")), ("For ten metres", eq(r"\Delta a = 10\ \mathrm m \quad\Rightarrow\quad \Delta T = 12\ \mathrm{ms}", size=54, cap="Altitude 550 km"))), gap=1.0)

    def p_per_6(self, t):
        d = 1.5 * 10 / LEO * T_LEO * V_LEO
        assert round(d) == 94 and round(15 * d / 1e3, 1) == 1.4
        x = np.arange(0, 16)
        p = Plot(self.FIG, (0, 15), (0, 1600), "Revolutions", "Position error, m", [0, 5, 10, 15], [0, 400, 800, 1200, 1600])
        led = self.ledger(self.TXT, callout("94 m per revolution", AMBER, 29, head="Along the orbit"), callout("1.4 km", ERR, 32, head="After 15 revolutions"), callout("some metres", OKAY, 29, head="Altitude, across the orbit"), gap=0.6)
        self.show([p])
        t.at("the satellite moves", p.dots([1], [d], AMBER, 0.1), led[0])
        t.at("After fifteen revolutions", Create(p.line(x, d * x, ERR, 5)), led[1])
        t.at("the errors in altitude", p.line([0, 15], [12, 12], OKAY, 5), led[2])

    def p_per_7(self, t):
        self.steps(t, (("", callout("Prediction of the time", CYAN, 28, head="Ground contact")), ("the quality of", callout("Depends on the error of the semi-major axis", AMBER, 28, head="Interval between orbit determinations")), ("For a constellation", callout("Small change of altitude, shift along the orbit", OKAY, 28, head="Positions in a constellation"))), gap=0.6)

    def p_per_8(self, t):
        self.steps(t, (("", eq(r"T = 2\pi\,\sqrt{\frac{a^3}{\mu}}", size=74, color=AMBER)), ("A constant error", callout("Position error along the orbit, linear in time", ERR, 29, head="Constant error of the semi-major axis"))), self.KEY, 0.8)

    # -- 7 verification ----------------------------------------------------------------------------------------------------------------
    def p_num_1(self, t):
        self.steps(t, (("", callout("Needed for the perturbations", CYAN, 28, head="Numerical integration")), ("The integration has", callout("Truncation and rounding, accumulated with time", ERR, 28, head="Errors")), ("The three constants", eq(r"\varepsilon,\qquad \mathbf h,\qquad \mathbf e", size=62, color=AMBER, cap="Test without a reference solution"))), gap=0.6)

    def p_num_2(self, t):
        rows = []
        for s in (60, 10):
            _, X = run(s)
            E = energy(X)
            rows.append((np.abs(E / E[0] - 1).max(), np.linalg.norm(X[-1] - X[0])))
        assert round(rows[0][0] * 1e6) == 2 and round(np.linalg.norm(run(60)[1][-1, :3] - run(60)[1][0, :3]) / 1e3, 1) == 1.9 and rows[1][0] < 1.1e-9 and round(rows[1][1]) == 1
        tab = Table(["Step", "Energy error, relative", "Position error"], [["60 s", "2 · 10⁻⁶", "1.9 km"], ["10 s", "9 · 10⁻¹⁰", "1 m"]], align="lrr", size=30, dy=1.05, width=11.8, colors={0: ERR, 1: OKAY}).move_to([-5.9, 1.3, 0], aligned_edge=UP + LEFT)
        assert round(rows[1][0] * 1e10) == 9
        self.show([label("Transfer orbit, two revolutions, Runge-Kutta method", CYAN, 27, weight="BOLD").move_to([-5.9, 2.1, 0], aligned_edge=LEFT)])
        t.at("With a step of one", tab.head, tab.r[0])
        t.at("With ten seconds", tab.r[1])

    def p_num_3(self, t):
        s, X = run(60)
        E = (energy(X) / energy(X)[0] - 1) * 1e6
        x = s / 3600
        mid = (x > 2) & (x < T_GTO / 3600 - 2)
        assert np.ptp(E[mid]) < 0.02 * np.abs(E).max()
        p = Plot(self.FIG, (0, 21.5), (0, 2.5), "Time, h", "Energy error, parts per million", [0, 5, 10, 15, 20], [0, 0.5, 1, 1.5, 2, 2.5])
        led = self.ledger(self.TXT, callout("Constant", OKAY, head="Most of the orbit"), callout("Change of the error", ERR, head="Near the lowest point"), callout("Step control", CYAN, head="Eccentric orbits"), gap=0.6)
        self.show([p])
        t.at("It is constant", Create(p.line(x, E, AMBER, 4)), led[0], rt=2)
        t.at("it changes only", *[p.line([k * T_GTO / 3600] * 2, [0, 2.5], ERR, 3, dash=True) for k in (1, 2)], led[1])
        t.at("An integrator with", led[2])

    def p_num_4(self, t):
        tab = Table(["Wrong exponent in the acceleration", "Result of the test"], [["Angular momentum h", "constant, passes"], ["Energy", "not constant, fails"], ["Eccentricity vector e", "not constant, fails"]], size=29, dy=0.95, width=12.2, colors={0: ERR, 1: OKAY, 2: OKAY}).move_to([-6.1, 2.0, 0], aligned_edge=UP + LEFT)
        q = eq(r"\ddot{\mathbf r} = -k(r)\,\mathbf r \quad\Rightarrow\quad \mathbf h = \text{const.}", size=46, cap="Every central force")(11).move_to([-6.1, -2.4, 0], aligned_edge=LEFT)
        self.show([tab.head])
        t.at("The force still", q)
        t.at("so h remains", tab.r[0])
        t.at("The energy and", tab.r[1], tab.r[2])

    def p_num_5(self, t):
        _, X = run(10, 2, 3.01)
        h = np.cross(X[:, :3], X[:, 3:])[:, 2]
        E = energy(X)
        assert np.abs(h / h[0] - 1).max() < 1e-11 and 0.03 < np.abs(E / E[0] - 1).max() < 0.05
        self.steps(t, (("", eq(r"r^{-3.01}\ \text{instead of}\ r^{-3}", size=52, cap="Example")), ("the angular momentum", callout("Constant to 11 digits", ERR, 28, head="Angular momentum: error not detected")), ("the energy varies", callout("Variation of 4 %", OKAY, 28, head="Energy: error detected")), ("A test that", callout("Which errors can the test detect?", CYAN, 28, head="Verification"))), (-6.0, 6.2, -3.3, 2.65), 0.4)

    def p_num_6(self, t):
        d = 0.5e-6 * V_LEO * 86400
        assert round(d, -1) == 330
        self.steps(t, (("", callout("Not detected by ε, h and e", ERR, 28, head="Wrong value of μ in model and test")), ("A difference of", eq(r"\frac{\Delta\mu}{\mu} = 10^{-6} \ \Rightarrow\ 330\ \mathrm m\ \text{per day}", size=52, color=AMBER, cap="Altitude 550 km")), ("The constants have", callout("Independent source, one definition", OKAY, 28, head="Constants"))), gap=0.6)

    def p_num_7(self, t):
        self.steps(t, (("", eq(r"\mu = 3.986\,004\,418 \cdot 10^{14}\ \mathrm{m^3/s^2}", size=48, color=AMBER, cap="SI units")), ("in kilometres and", eq(r"\mu = 398\,600.4418\ \mathrm{km^3/s^2}", size=48, cap="Kilometres")), ("In this course", callout("SI units inside, conversion at the interfaces", OKAY, 28, head="Rule"))), gap=0.7)

    def p_num_8(self, t):
        ns = [node(s, 3.5, 1.3, c, at=(x, 0.4, 0), size=25) for s, x, c in (("Two-body motion, integrator test", -4.6, OKAY), ("First perturbation, own test", 0.0, AMBER), ("Next perturbation, own test", 4.6, AMBER))]
        a = callout("Energy no longer constant", ERR, 27, head="With perturbations")(12.4).move_to([0, -2.2, 0])
        self.show([a])
        t.at("The integrator is verified", ns[0])
        t.at("Then the perturbations", link(ns[0], ns[1]), ns[1])
        t.at("each receives its", link(ns[1], ns[2]), ns[2])

    def p_num_9(self, t):
        self.steps(t, (("", eq(r"\Delta\varepsilon,\qquad \Delta\mathbf h,\qquad \Delta\mathbf e", size=66, color=AMBER, cap="Measures of the numerical error")), ("Every propagation result", callout("Integrator, step or tolerance, drift", CYAN, 30, head="Report"))), self.KEY, 0.9)

    # -- summary ---------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r", size=54)), ("The angular momentum", eq(r"\mathbf h = \mathbf r \times \mathbf v \quad \text{orbital plane}", size=50, color=AMBER)), ("The specific energy", eq(r"\varepsilon = \frac{v^2}{2} - \frac{\mu}{r} = -\frac{\mu}{2a} \quad \text{size, period, type}", size=50, color=AMBER))), gap=0.75)

    def p_recap_2(self, t):
        self.steps(t, (("", eq(r"\mathbf e = \frac{\mathbf v \times \mathbf h}{\mu} - \frac{\mathbf r}{r} \quad \text{shape, periapsis}", size=48, color=AMBER)), ("The distance follows", eq(r"r = \frac{p}{1 + e\cos\nu}", size=48)), ("The period depends", eq(r"T = 2\pi\sqrt{a^3/\mu}", size=48))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", label("In the lesson", CYAN, 27, weight="BOLD")), ("the equation of motion", bullet("Equation of motion and the three constants", size=28)), ("the semi-major axis", bullet("Semi-major axis, period, speed, orbit equation", size=28)), ("The two paper", bullet("D1: vis-viva equation", size=28)), ("the relation between", bullet("D2: eccentricity from energy and angular momentum", size=28))), self.KEY, 0.5)

    def p_recap_4(self, t):
        self.steps(t, (("", eq(r"\mathbf r,\ \mathbf v: \ \text{6 numbers}", size=50)), ("The next lecture", note("3.2  Classical orbital elements", size=36)), ("size, shape and", bullet("Size, shape, orientation", size=28))), self.KEY, 0.8)


def rz(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
