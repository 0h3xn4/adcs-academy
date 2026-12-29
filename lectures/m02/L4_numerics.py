"""m02.L4 Numerics and the gravity-gradient torque: the pictures (script: L4_numerics.script.md)."""

from functools import lru_cache

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
W = r"\boldsymbol\omega"
H = r"\mathbf H"
TAU = r"\boldsymbol\tau"
J = np.array([24.0, 30.0, 12.0])                                                       # small Earth observation satellite
TUMBLE = (0.0, 0.0, 0.0, 1.0, 4 * D, 2 * D, 6 * D)                                     # after separation
SLOW = (0.0, 0.0, 0.0, 1.0, 0.02 * D, 0.03 * D, 0.08 * D)
MU, R = 3.986004418e14, 6378137.0 + 550e3
N = float(np.sqrt(MU / R ** 3))                                                        # mean motion
GG = 3 * MU / R ** 3
assert np.isclose(GG, 3 * N ** 2) and round(GG * 1e6, 1) == 3.6


def dcm(q):
    a, b, c, d = np.asarray(q, float).T
    M = np.array([[a * a - b * b - c * c + d * d, 2 * (a * b + c * d), 2 * (a * c - b * d)],
                  [2 * (a * b - c * d), -a * a + b * b - c * c + d * d, 2 * (b * c + a * d)],
                  [2 * (a * c + b * d), 2 * (b * c - a * d), -a * a - b * b + c * c + d * d]])
    return np.moveaxis(M, -1, 0) if M.ndim == 3 else M


def between(x, y):
    """Angle between two attitudes, deg."""
    return float(np.degrees(2 * np.arcsin(min(1, np.linalg.norm(dcm(x[:4]) - dcm(y[:4])) / np.sqrt(8)))))


def gravity(t, x):
    r = np.array([np.cos(N * t), np.sin(N * t), 0])
    n = dcm(x[:4]) @ r
    return GG * np.cross(n, J * n)


def unmodelled(t, x):
    return 0.0, 0.0, 1e-6


@lru_cache(None)
def run(x0, T, h, torque=None, frozen=False, single=False):
    """Runge-Kutta for (q, omega), every step. frozen: the torque of the step start for all stages (the error of the lecture)."""
    num = np.float32 if single else np.float64
    x, k = np.array(x0, num), num(h)

    def f(t, x, tau=None):
        q1, q2, q3, q4, a, b, c = x
        if tau is None:
            tau = torque(t, x) if torque else (0, 0, 0)
        return np.array([(q4 * a - b * q3 + c * q2) / 2, (q4 * b - c * q1 + a * q3) / 2, (q4 * c - a * q2 + b * q1) / 2, -(a * q1 + b * q2 + c * q3) / 2,
                         ((J[1] - J[2]) * b * c + tau[0]) / J[0], ((J[2] - J[0]) * c * a + tau[1]) / J[1], ((J[0] - J[1]) * a * b + tau[2]) / J[2]], num)
    out = [x]
    for i in range(int(round(T / h))):
        t = i * h
        tau = torque(t, x) if frozen else None
        a = f(t, x, tau)
        b = f(t + h / 2, x + k / 2 * a, tau)
        c = f(t + h / 2, x + k / 2 * b, tau)
        x = x + k / 6 * (a + 2 * b + 2 * c + f(t + h, x + k * c, tau))
        x[:4] /= np.sqrt(x[:4] @ x[:4])
        out.append(x)
    return np.array(out)


def drift(h, torque=None):
    X = run(TUMBLE, 300, h, torque)
    h_n = np.einsum("nji,nj->ni", dcm(X[:, :4]), J * X[:, 4:])
    return float(np.linalg.norm(h_n - h_n[0], axis=1).max() / np.linalg.norm(h_n[0]) * 1e6)


@lru_cache(None)
def mode(h, T=60, f=1.0):
    """Undamped oscillation with 1 Hz, integrated with steps of h seconds."""
    v = 2j * np.pi * f
    x, out = 1 + 0j, [1 + 0j]
    for _ in range(int(round(T / h))):
        a = v * x
        b = v * (x + h / 2 * a)
        c = v * (x + h / 2 * b)
        x = x + h / 6 * (a + 2 * b + 2 * c + v * (x + h * c))
        out.append(x)
    return np.arange(len(out)) * h, np.array(out)


@lru_cache(None)
def pitch(I, T, start=10 * DEGREES, e=0.0):
    """Pitch relative to the nadir direction, deg, Runge-Kutta with 5 s. e: small eccentricity."""
    I = np.array(I)

    def f(t, y):
        n = np.array([-np.sin(y[0]), 0, np.cos(y[0])])
        return np.array([y[1], GG * np.cross(n, I * n)[1] / I[1] + 2 * e * N ** 2 * np.sin(N * t)])
    y, out, h = np.array([start, 0.0]), [], 5.0
    for i in range(int(T / h) + 1):
        out.append(y[0])
        t = i * h
        a = f(t, y)
        b = f(t + h / 2, y + h / 2 * a)
        c = f(t + h / 2, y + h / 2 * b)
        y = y + h / 6 * (a + 2 * b + 2 * c + f(t + h, y + h * c))
    return np.arange(len(out)) * h, np.degrees(np.array(out))


class Lecture(ProLecture):

    FIG = (-6.75, 1.0, -3.2, 2.7)
    TXT = (1.8, 6.75, -3.0, 2.3)

    # -- introduction -------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 2   Attitude dynamics   |   Lecture 4", CYAN, 25), para("Numerics and the gravity-gradient torque", 7.8, 42, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.5, 0], aligned_edge=LEFT)
        a = eq(r"\mathbf x_{k+1} = \mathbf x_k + \frac{h}{6}\left(\mathbf k_1 + 2\mathbf k_2 + 2\mathbf k_3 + \mathbf k_4\right)", size=44)(7.6).move_to([CX0, -0.6, 0], aligned_edge=LEFT)
        b = eq(TAU + r"_{gg} = \frac{3\mu}{R^3}\,\hat{\mathbf n} \times I\,\hat{\mathbf n}", size=48, color=AMBER)(7.6).move_to([CX0, -2.1, 0], aligned_edge=LEFT)
        self.show([head, satellite(View(-30, 20).at((4.5, -0.2), 1.6), lambda: R3(0.5) @ R1(0.2), live=False)])
        t.at("the numerical integration", a)
        t.at("the gravity gradient", b)

    def p_open_2(self, t):
        led = self.ledger((-6.0, 0.2, -3.0, 2.3), label("Use of a simulator", CYAN, 27, weight="BOLD"), bullet("Controller design"), bullet("Verification of flight software"), bullet("Analysis of flight data"), gap=0.5)
        tab = Table(["Fixed step", "Orbit error"], [["1 min", "47 m"], ["3 min", "936 m"]], size=29, dy=1.0, width=5.8, colors={0: OKAY, 1: ERR}).move_to([0.9, 1.3, 0], aligned_edge=UP + LEFT)
        self.show([led[0]])
        t.at("the design of controllers", led[1])
        t.at("the verification of", led[2])
        t.at("the analysis of", led[3])
        t.at("For the orbits of", label("Landsat 4 and Landsat 6", CYAN, 27, weight="BOLD").move_to([0.9, 2.05, 0], aligned_edge=LEFT), tab.head)
        t.at("gave an error", tab.r[0])
        t.at("With three minutes", tab.r[1])

    def p_open_3(self, t):
        assert round(936 / 47) == 20
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout("Step × 3, error × 20", ERR, 30), callout("Not visible in a plot of the orbit", DIM, 28), callout("Measurement of the error", OKAY, 28, head="Subject of this lecture"), gap=0.7)
        self.show([g[0]])
        t.at("A plot of such", g[1])
        t.at("has to be measured", g[2])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumptions", CYAN, 27, weight="BOLD"), bullet("Rigid body, known inertia"), bullet("Spherical gravity field"), bullet("Known orbit"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Not covered", CYAN, 27, weight="BOLD"), bullet("Torque from drag"), bullet("Torque from solar radiation"))
        self.show([a[0], a[1]])
        t.at("The gravity field", a[2])
        t.at("the orbit is known", a[3])
        t.at("Other disturbance", b[0], b[1], b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We define", "we integrate it", "the step size", "numerical stability", "error estimation", "conservation tests", "the gravity-gradient torque", "the motion that"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.7, 2.2), label("Objectives", CYAN, 28, weight="BOLD"), bullet("Write an attitude simulator", size=28), bullet("Select the step size from a measured error", size=28), bullet("Recognise typical implementation errors", size=28), bullet("Estimate the effect of the gravity gradient", size=28), gap=0.5)
        self.show([g[0]])
        t.at("write a simulator", g[1])
        t.at("select the step", g[2])
        t.at("recognise typical", g[3])
        t.at("estimate the effect", g[4])

    # -- 1 state vector ----------------------------------------------------------------------------------------------
    def p_state_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\dot q = \tfrac12\,[" + W + r";\,0] \otimes q", size=54, cap="Kinematic equation"), eq(r"\dot{" + W + "} = I^{-1}\\left(" + TAU + " - " + W + r" \times I\," + W + r"\right)", size=54, cap="Euler's equation"), callout(MathTex(W + r"(t)", font_size=EQ, color=INK), AMBER, head="Result of the simulation"), gap=0.65)
        self.show([])
        t.at("The first gives", g[0])
        t.at("The second is", g[1])
        t.at("Now it is", g[2])

    def p_state_2(self, t):
        a = node("Euler's equation", 3.4, 1.2, AMBER, at=(-3.6, 1.2, 0), size=26)
        b = node("Kinematics", 3.4, 1.2, C1, at=(3.0, 1.2, 0), size=26)
        c = node("Torque model", 3.4, 1.2, OKAY, at=(-0.3, -1.6, 0), size=26)
        self.show([a, b])
        t.at("The angular velocity changes", link(a, b, "$" + W + "$"))
        t.at("The attitude determines", c, link(b, c, "$q$"))
        t.at("The torque in turn", link(c, a, "$" + TAU + "$"))

    def p_state_3(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\mathbf x = \begin{bmatrix} q\\ " + W + r"\end{bmatrix} \in \mathbb R^7", size=52, color=AMBER, cap="State vector"), eq(r"\dot{\mathbf x} = \mathbf f(t,\ \mathbf x)", size=54, color=AMBER, cap="One function"), callout("Inertia tensor, torque model", CYAN, 27, head="Parameters"), gap=0.55)
        self.show([])
        t.at("one state vector", g[0])
        t.at("The simulator needs", g[1])
        t.at("The inertia tensor", g[2])

    def p_state_4(self, t):
        a = node("Integrator", 3.6, 1.3, CYAN, at=(-4.0, 0.9, 0), size=27)
        b = node("Physical model", 3.6, 1.3, AMBER, at=(3.6, 0.9, 0), size=27)
        up = VGroup(arrow2(a.get_right() + 0.3 * UP, b.get_left() + 0.3 * UP, DIM, 4), MathTex(r"t,\ \mathbf x", font_size=EQS, color=INK).move_to([-0.2, 1.65, 0]))
        dn = VGroup(arrow2(b.get_left() + 0.3 * DOWN, a.get_right() + 0.3 * DOWN, DIM, 4), MathTex(r"\dot{\mathbf x}", font_size=EQS, color=INK).move_to([-0.2, 0.15, 0]))
        g = self.ledger((-6.0, 6.2, -3.0, -0.6), bullet("Separate tests of model and method", size=27), bullet("Reaction wheels: more elements, same integrator", size=27), gap=0.45)
        self.show([a, b, up, dn])
        t.at("Both parts can", g[0])
        t.at("Reaction wheels add", g[1])

    def p_state_5(self, t):
        rate = np.linalg.norm([4, 2, 6])
        assert round(rate, 1) == 7.5 and round(360 / rate) == 48
        v = View(-30, 20).at((-4.0, -0.2), 1.7)
        th = ValueTracker(0)
        w = np.array([4, 2, 6]) / rate

        def att():
            a, K = th.get_value(), np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
            return np.eye(3) - np.sin(a) * K + (1 - np.cos(a)) * K @ K
        sat = satellite(v, att)
        led = self.ledger((0.0, 6.75, -3.0, 2.3), eq(r"I = \mathrm{diag}(24,\ 30,\ 12)\ \mathrm{kg\,m^2}", size=EQ), eq(W + r"_0 = (4,\ 2,\ 6)\,^\circ/\mathrm s", size=EQ), callout("7.5 °/s", AMBER, 30, head="Rotation after separation"), gap=0.7)
        self.show([sat])
        t.at("Its principal moments", led[0])
        t.at("After separation", led[1], led[2])
        t.at("about an axis", th.animate.set_value(1.6), rt=4)
        sat.clear_updaters()

    def p_state_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 2.0), eq(r"\mathbf x = \begin{bmatrix} q\\ " + W + r"\end{bmatrix}", size=60, color=AMBER), eq(r"\dot{\mathbf x} = \mathbf f(t,\ \mathbf x)", size=64, color=AMBER), gap=0.8)
        self.show([g[0]])
        t.at("One function returns", g[1])

    # -- 2 Runge-Kutta -------------------------------------------------------------------------------------------------
    @staticmethod
    def _stages():
        """One large step for dy/dt = 1.3 - 0.9 y (illustration): stage points and slopes."""
        f, h = lambda y: 1.3 - 0.9 * y, 1.6                                              # noqa: E731
        k1 = f(0)
        k2 = f(h / 2 * k1)
        k3 = f(h / 2 * k2)
        k4 = f(h * k3)
        return h, [(0, 0, k1), (h / 2, h / 2 * k1, k2), (h / 2, h / 2 * k2, k3), (h, h * k3, k4)], h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

    def p_rk_1(self, t):
        h, st, _ = self._stages()
        self.rp = p = Plot(self.FIG, (0, 1.9), (0, 2.2), "Time", "State", [], [])
        x = np.linspace(0, 1.75, 80)
        self.rl = led = self.ledger(self.TXT, callout("One derivative", DIM, head="Euler"), callout("Four derivatives", AMBER, head="Runge-Kutta, fourth order"), eq(r"\frac{h}{6}\left(\mathbf k_1 + 2\mathbf k_2 + 2\mathbf k_3 + \mathbf k_4\right)", size=EQ, color=AMBER, cap="Weighted average"), gap=0.6)

        def slope(i):
            X, Y, k = st[i]
            d = 0.22
            return VGroup(p.line([X - d * (i > 0), X + d], [Y - d * k * (i > 0), Y + d * k], C[i], 7), p.dots([X], [Y], C[i], 0.09), MathTex(r"\mathbf k_%d" % (i + 1), font_size=32, color=C[i]).move_to(p.at(X, Y) + np.array(off[i])))
        C, off = (AMBER, C1, C2, C3), ((1.15, 0.4, 0), (-0.1, 0.5, 0), (0.5, -0.1, 0), (0.45, -0.25, 0))
        self.show([p, p.line(x, 1.3 / 0.9 * (1 - np.exp(-0.9 * x)), INK, 4), p.tag("exact", 1.2, 1.3 / 0.9 * (1 - np.exp(-1.08)), INK, DOWN, 0.35, 22)])
        t.at("extrapolates along", p.line([0, h], [0, h * st[0][2]], DIM, 4, dash=True), led[0])
        t.at("evaluates the derivative four", led[1])
        t.at("once at the beginning", slope(0))
        t.at("twice in the middle", slope(1), slope(2))
        t.at("once at the end", slope(3))

    def p_rk_2(self, t):
        h, _, y = self._stages()
        t.at("The new state is", self.rl[2], self.rp.dots([h], [y], INK, 0.11))

    def p_rk_3(self, t):
        g = self.ledger((-6.0, 6.2, -2.7, 2.1), eq(r"\mathcal O(h^5)", size=60, cap="Local error, one step"), eq(r"\mathcal O(h^4)", size=60, color=AMBER, cap="Global error, fixed final time"), gap=0.9)
        self.show([g[0]])
        t.at("the error at a fixed", g[1])

    def p_rk_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\mathbf k_i = \mathbf f\left(t_i,\ \mathbf x_i,\ " + TAU + r"(t_i,\ \mathbf x_i)\right),\qquad i = 1 \ldots 4", size=50, color=AMBER, cap="Torque at every stage"), callout(MathTex(TAU + r"(t_1,\ \mathbf x_1)\ \text{for all four stages}", font_size=EQ, color=INK), ERR, head="Common shortcut"), gap=0.9)
        self.show([g[0]])
        t.at("A common shortcut", g[1])

    def p_rk_5(self, t):
        T = 5760
        ref = run(SLOW, T, 5, gravity)[-1]
        good, bad = between(run(SLOW, T, 10, gravity)[-1], ref), between(run(SLOW, T, 10, gravity, True)[-1], ref)
        assert good < 1e-6 and round(bad, 2) == 0.75 and 1e6 < bad / good < 1e7
        tab = Table(["Step 10 s, one orbit", "Attitude error"], [["Torque at every stage", "below 0.000001°"], ["Torque constant in the step", "0.75°"]], size=30, dy=1.05, width=11.6, colors={0: OKAY, 1: ERR}).move_to([-5.8, 1.5, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("With the torque at", tab.r[0])
        t.at("With the constant torque", tab.r[1])

    def p_rk_6(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout("After each complete step, not inside the step", CYAN, 28, head="Normalisation of the quaternion"), callout("Constant between two samples: the step ends at every sample time", AMBER, 28, head="Torque of a digital controller"), gap=0.8)
        self.show([g[0]])
        t.at("A torque from a digital", g[1])

    def p_rk_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.5, 2.0), eq(r"\mathbf x_{k+1} = \mathbf x_k + \frac{h}{6}\left(\mathbf k_1 + 2\mathbf k_2 + 2\mathbf k_3 + \mathbf k_4\right)", size=54, color=AMBER), callout("Time and state of each stage", CYAN, 28, head="Torque"), gap=0.9)
        self.show([g[0]])
        t.at("The torque is evaluated", g[1])

    # -- 3 step size --------------------------------------------------------------------------------------------------------
    def p_step_1(self, t):
        w = 360 / np.linalg.norm([4, 2, 6])
        tab = Table(["Motion", "Period in our examples"], [["Flexible mode, 1 Hz", "1 s"], ["Rotation after separation", f"{w:.0f} s"], ["Orbit, 550 km", f"{2 * np.pi / N / 60:.0f} min"]], size=30, dy=1.0, width=11.0).move_to([-5.5, 1.8, 0], aligned_edge=UP + LEFT)
        c = callout("The most rapid relevant motion determines the step.", AMBER, 28)(11.0).move_to([0, -2.6, 0])
        self.show([tab.head])
        t.at("the rotation of the body", tab.r[1])
        t.at("a flexible mode", tab.r[0])
        t.at("The orbital motion is", tab.r[2], c)

    def p_step_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"h_0 \approx \tfrac{1}{10}\,T_{\min}", size=58, color=AMBER, cap="Common starting value"), eq(r"T_{\min} = \frac{360^\circ}{7.5\,^\circ/\mathrm s} = 48\ \mathrm s \ \Rightarrow\ h_0 \approx 5\ \mathrm s", size=50, cap="Tumbling satellite"), gap=0.9)
        self.show([])
        t.at("A step of one tenth", g[0])
        t.at("For our tumbling", g[1])

    @staticmethod
    @lru_cache(None)
    def _errors(single=False):
        ref = run(TUMBLE, 1000, 0.1)[-1]
        return {h: between(run(TUMBLE, 1000, h, None, False, single)[-1], ref) for h in (0.25, 0.5, 1, 2, 4, 5)}

    def p_step_3(self, t):
        e = self._errors()
        assert round(e[4], 1) == 1.1 and round(e[2], 2) == 0.05 and round(e[1], 3) == 0.003 and round(e[5]) == 3
        self.sp = p = Plot(self.FIG, (-1, 1), (-6, 2), "Step size, s", "Attitude error after 1,000 s, deg", [-1, 0, 1], [-6, -4, -2, 0, 2], logx=True, logy=True)
        self.sl = led = self.ledger((1.8, 6.75, -3.3, 2.55), callout("4 s: 1.1°,  1 s: 0.003°", OKAY, head="Double precision"), callout("3°, not acceptable", ERR, head="Starting value 5 s"), callout("Half the step: 1/16", AMBER, head="Slope 4"), callout("Limit: some 0.001°", C1, head="Single precision"), gap=0.27)
        self.show([p])
        t.at("With a step of four", p.dots([4, 2, 1], [e[4], e[2], e[1]], OKAY, 0.1), led[0])
        t.at("The guess of five", p.dots([5], [e[5]], ERR, 0.12), led[1])

    def p_step_4(self, t):
        e = self._errors()
        assert 16 < e[0.5] / e[0.25] < 18.5
        x = np.array([0.2, 6.0])
        t.at("the points approach", Create(self.sp.line(x, e[0.5] * (x / 0.5) ** 4, AMBER, 4, dash=True)), self.sp.dots([0.5, 0.25], [e[0.5], e[0.25]], OKAY, 0.1), self.sl[2])

    def p_step_5(self, t):
        s = self._errors(True)
        assert all(0.001 < s[h] < 0.01 for h in (0.25, 0.5, 1))
        h = [0.25, 0.5, 1, 2, 4]
        t.at("the upper curve uses", Create(self.sp.line(h, [s[x] for x in h], C1, 5)), self.sp.dots([0.25, 0.5, 1], [s[x] for x in h[:3]], C1, 0.09), self.sl[3])

    def p_step_6(self, t):
        a = Rectangle(width=11.6, height=0.5, color=DIM, stroke_width=2, fill_color=PANEL, fill_opacity=1).move_to([0, 0.5, 0])
        part = lambda x0, x1, c: Rectangle(width=x1 - x0, height=0.5, stroke_width=0, fill_color=c, fill_opacity=0.55).move_to([(x0 + x1) / 2, 0.5, 0])      # noqa: E731
        ax = VGroup(arrow2(np.array([-5.8, -0.2, 0]), np.array([5.8, -0.2, 0]), DIM, 3), label("Step size", DIM, 24).move_to([4.9, -0.6, 0]))
        self.show([a, ax])
        t.at("In single precision", part(-5.8, -2.4, C1), label("rounding", C1, 25).move_to([-4.1, 1.2, 0]))
        t.at("The useful range", part(-2.4, 2.2, OKAY), label("useful range", OKAY, 25).move_to([-0.1, 1.2, 0]), part(2.2, 5.8, ERR), label("integration error", ERR, 25).move_to([4.0, 1.2, 0]))
        t.at("both limits are", callout("Both limits are measured.", CYAN, 28)(8.0).move_to([0, -2.0, 0]))

    def p_step_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.5, 2.0), callout("Fastest motion and required accuracy", CYAN, 29, head="Step size"), eq(r"h \to \tfrac h2 \quad\Rightarrow\quad \text{error} \to \tfrac{1}{16}\,\text{error}", size=54, color=AMBER, cap="Fourth-order method"), callout("Rounding errors", ERR, 29, head="Lower limit"), gap=0.6)
        self.show([g[0]])
        t.at("For a fourth-order", g[1])
        t.at("until rounding", g[2])

    # -- 4 stability --------------------------------------------------------------------------------------------------------------
    def p_stab_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\dot x = a\,x \quad\Rightarrow\quad x_{k+1} = P(a h)\,x_k", size=54, cap="One step of the method"), eq(r"|P(a h)| \le 1", size=60, color=AMBER, cap="Stability"), note("P: derivation D8 of the lesson", DIM, 25), gap=0.7)
        self.show([])
        t.at("each step multiplies", g[0])
        t.at("The method is stable", g[1])
        t.at("You derive the", g[2])

    def p_stab_2(self, t):
        x = np.linspace(0, 5, 501)
        p = Plot(self.FIG, (0, 5), (-1.5, 1.5), "Time, s", "Amplitude", [0, 1, 2, 3, 4, 5], [-1, 0, 1])
        led = self.ledger(self.TXT, label("Flexible mode of a panel", CYAN, 26, weight="BOLD"), eq(r"f = 1\ \mathrm{Hz}", size=46), callout("Constant amplitude", OKAY, head="Exact, no damping"), gap=0.65)
        self.show([p, led[0]])
        t.at("a frequency of one", led[1])
        t.at("The exact solution", Create(p.line(x, np.cos(2 * PI * x), INK, 4)), led[2])

    def p_stab_3(self, t):
        x, y = mode(0.5, 2)
        assert round(abs(y[-1])) == 17
        s = np.linspace(0, 2, 300)
        p = Plot(self.FIG, (0, 2), (-20, 20), "Time, s", "Amplitude", [0, 0.5, 1, 1.5, 2], [-20, -10, 0, 10, 20])
        led = self.ledger(self.TXT, callout("Factor 17 in 2 s", ERR, 30, head="Step 0.5 s"), callout("Numerical instability", ERR), callout("Easy to detect", OKAY), gap=0.65)
        self.show([p, p.line(s, np.cos(2 * PI * s), INK, 3)])
        t.at("the amplitude grows", Create(p.line(x, np.abs(y), ERR, 5)), p.dots(x, np.abs(y), ERR, 0.09), led[0])
        t.at("The simulation diverges", led[1])
        t.at("This error is easy", led[2])

    def _amp(self, T, ticks):
        return Plot(self.FIG, (0, T), (0, 1.1), "Time, s", "Amplitude", ticks, [0, 0.25, 0.5, 0.75, 1])

    def p_stab_4(self, t):
        x, y = mode(0.25, 10)
        assert round(abs(y[-1]) * 100) == 4
        p = self._amp(10, [0, 2, 4, 6, 8, 10])
        led = self.ledger(self.TXT, callout("4 % after 10 s", ERR, 30, head="Step 0.25 s"), callout("Artificial damping", ERR), callout("Wrong conclusion about the settling time", AMBER), gap=0.65)
        self.show([p, p.line([0, 10], [1, 1], INK, 4), p.tag("exact", 7.6, 1, INK, DOWN, 0.25, 22)])
        t.at("After ten seconds", Create(p.line(x, np.abs(y), ERR, 5)), led[0])
        t.at("The method has introduced", led[1])
        t.at("An engineer could", led[2])

    def p_stab_5(self, t):
        a, b = mode(0.1), mode(0.05)
        assert round(abs(a[1][100]) * 100) == 96 and round(abs(a[1][-1]) * 100) == 78 and abs(b[1][-1]) > 0.99
        p = self._amp(60, [0, 10, 20, 30, 40, 50, 60])
        led = self.ledger(self.TXT, callout("96 % after 10 s, 78 % after 1 min", AMBER, head="One tenth of the period"), callout("above 99 % after 1 min", OKAY, head="One twentieth of the period"), gap=0.8)
        self.show([p])
        t.at("the amplitude is ninety-six", Create(p.line(a[0][::5], np.abs(a[1])[::5], AMBER, 5)), led[0])
        t.at("With one twentieth", Create(p.line(b[0][::10], np.abs(b[1])[::10], OKAY, 5)), led[1])

    def p_stab_6(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout("Limits the step of the entire simulation", ERR, 28, head="Fast mode"), callout("Not relevant for the question", CYAN, 28, head="Remove the mode"), callout("Longer computing time", CYAN, 28, head="Accept the small step"), gap=0.6)
        self.show([g[0]])
        t.at("The mode is removed", g[1])
        t.at("the simulation accepts", g[2])

    def p_stab_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 2.0), callout("Growth or artificial damping", ERR, 30, head="Step too large for a fast mode"), callout("Find the fastest mode of the model.", OKAY, 30, head="Before the choice of the step"), gap=0.8)
        self.show([g[0]])
        t.at("The model has", g[1])

    # -- 5 error estimation -----------------------------------------------------------------------------------------------------------
    def p_err_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.6, 2.1), callout("Reference with a much smaller step", OKAY, 28, head="Examples so far"), callout("No reference, estimate from the simulation itself", AMBER, 28, head="New simulation"), gap=0.8)
        self.show([g[0]])
        t.at("In a new simulation", g[1])

    def p_err_2(self, t):
        a = node("Case", 1.9, 1.1, at=(-5.6, 0.6, 0), size=26)
        b = node("Run with step h", 3.2, 1.0, C1, at=(-2.0, 1.6, 0), size=25)
        c = node("Run with step h/2", 3.2, 1.0, OKAY, at=(-2.0, -0.4, 0), size=25)
        d = node("Difference", 2.6, 1.1, AMBER, at=(2.0, 0.6, 0), size=26)
        e = node("Tolerance", 2.4, 1.1, at=(5.5, 0.6, 0), size=26)
        g = self.ledger((-6.0, 6.2, -3.0, -1.5), callout("The difference is a measure of the remaining error.", CYAN, 28))
        self.show([a])
        t.at("The same case", link(a, b), b, link(a, c), c)
        t.at("If both results", link(b, d), link(c, d), d, link(d, e), e)
        t.at("The difference also", g[0])

    def p_err_3(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\mathbf x_h - \mathbf x \approx C\,h^4", size=54, cap="Error model"), eq(r"\mathbf x_{h/2} - \mathbf x \approx \tfrac{1}{16}\,C\,h^4", size=54), callout("Factor between difference and error, step for a tolerance", DIM, 27, head="Work in the lesson"), gap=0.7)
        self.show([g[0]])
        t.at("sixteen times", g[1])
        t.at("You derive the factor", g[2])

    def p_err_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), callout(MathTex(r"h,\quad h/2,\quad h/4", font_size=46, color=INK), OKAY, head="Three runs: verification of the order"), label("Causes of a wrong ratio", ERR, 27, weight="BOLD"), bullet("Step outside the asymptotic range", size=28), bullet("Discontinuity inside a step, for example a thruster", size=28), gap=0.6)
        self.show([])
        t.at("A third run", g[0])
        t.at("the step is outside", g[1], g[2])
        t.at("a discontinuity", g[3])

    def p_err_5(self, t):
        a = node("Step h", 2.2, 1.1, at=(-5.4, 0.8, 0), size=26)
        b = node("Two results, order 4 and 5", 4.6, 1.1, C1, at=(-1.2, 0.8, 0), size=25)
        c = node("Difference", 2.6, 1.1, AMBER, at=(3.4, 0.8, 0), size=26)
        back = VGroup(Line(c.get_bottom(), [3.4, -0.7, 0], color=DIM, stroke_width=4), Line([3.4, -0.7, 0], [-5.4, -0.7, 0], color=DIM, stroke_width=4), arrow2(np.array([-5.4, -0.7, 0]), a.get_bottom(), DIM, 4), label("new step", DIM, 24).move_to([-1.0, -1.0, 0]))
        g = self.ledger((-6.0, 6.2, -3.1, -1.5), callout("Eccentric orbits", OKAY, 28, head="Runge-Kutta-Fehlberg, efficient for"))
        self.show([a])
        t.at("computes two results", link(a, b), b)
        t.at("compares them", link(b, c), c)
        t.at("The step is reduced", back)
        t.at("This is efficient", g[0])

    def p_err_6(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), label("Fixed step in this course", CYAN, 28, weight="BOLD"), callout("Regular output times, exact repetition", OKAY, 28, head="Advantage"), callout("Verification of the step for each type of manoeuvre", AMBER, 28, head="Consequence"), gap=0.6)
        self.show([g[0]])
        t.at("The results are then", g[1])
        t.at("The price is", g[2])

    def p_err_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 1.9), callout("Error estimate without a reference", OKAY, 30, head="Step doubling"), eq(r"\left\|\mathbf x_{h/2} - \mathbf x_h\right\| \ \leftrightarrow\ \text{tolerance}", size=54, color=AMBER), gap=0.9)
        self.show([g[0]])
        t.at("The case is computed", g[1])

    # -- 6 conservation ----------------------------------------------------------------------------------------------------------------
    def p_cons_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(H + r"_N = A(q)^T I\," + W + r" = \text{const.},\qquad T = \tfrac12\," + W + r"^T I\," + W + r" = \text{const.}", size=42, color=AMBER, cap="Free motion"), eq(r"\delta H = \max_k \frac{\|" + H + r"_N(t_k) - " + H + r"_N(0)\|}{\|" + H + r"_N(0)\|}", size=52, cap="Relative drift"), gap=0.9)
        self.show([])
        t.at("the angular momentum vector", g[0])
        t.at("The largest relative", g[1])

    def p_cons_2(self, t):
        self.good = [drift(h) for h in (2, 1, 0.5)]
        assert round(self.good[0]) == 21 and round(self.good[1], 1) == 1.3 and round(self.good[2], 2) == 0.08 and self.good[0] / self.good[1] > 15 and self.good[1] / self.good[2] > 15
        self.cp = p = Plot(self.FIG, (-1, 1), (-2, 3), "Step size, s", "Momentum drift in 5 min, parts per million", [-1, 0, 1], [-2, -1, 0, 1, 2, 3], logx=True, logy=True)
        self.cl = led = self.ledger(self.TXT, callout("21,  1.3,  0.08 ppm", OKAY, head="Steps 2 s, 1 s, 0.5 s"), callout("about 70 ppm for all steps", ERR, head="With a torque of 1 µN m"), callout("Drift constant: error in the model", AMBER), gap=0.65)
        self.show([p])
        t.at("With a step of two", p.dots([2], self.good[:1], OKAY, 0.1), led[0])
        t.at("With one second", p.dots([1], self.good[1:2], OKAY, 0.1), p.line([2, 1], self.good[:2], OKAY, 5))
        t.at("with half a second", p.dots([0.5], self.good[2:], OKAY, 0.1), p.line([1, 0.5], self.good[1:], OKAY, 5))

    def p_cons_3(self, t):
        bad = [drift(h, unmodelled) for h in (2, 1, 0.5)]
        assert all(68 < b < 72 for b in bad)
        t.at("The drift is about", self.cp.line([2, 1, 0.5], bad, ERR, 5), self.cp.dots([2, 1, 0.5], bad, ERR, 0.1), self.cl[1])
        t.at("A smaller step", self.cl[2])

    def p_cons_4(self, t):
        tab = Table(["Drift with a smaller step", "Cause"], [["decreases", "integration"], ["does not decrease", "model"]], size=30, dy=0.95, width=10.6, colors={0: OKAY, 1: ERR}).move_to([-5.3, 2.3, 0], aligned_edge=UP + LEFT)
        g = self.ledger((-5.3, 6.2, -3.2, -0.75), bullet("Wrong sign", size=27), bullet("Inertia tensor in the wrong frame", size=27), bullet("Active disturbance torque", size=27), gap=0.35)
        self.show([tab.head])
        t.at("A drift that decreases", tab.r[0])
        t.at("A drift that doesn't", tab.r[1])
        t.at("a wrong sign", g[0])
        t.at("an inertia tensor in", g[1])
        t.at("a disturbance torque", g[2])

    def p_cons_5(self, t):
        tab = Table(["Quantity", "Contains", "Detects errors in"], [["Energy", "$" + W + "$", "rate"], ["Inertial momentum", "$" + W + r",\ A(q)$", "rate and attitude"]], size=30, dy=1.05, width=12.4, colors={}).move_to([-6.2, 1.6, 0], aligned_edge=UP + LEFT)
        c = callout("Monitor both quantities.", OKAY, 28)(12.4).move_to([0, -2.0, 0])
        self.show([tab.head])
        t.at("The energy contains", tab.r[0])
        t.at("The inertial momentum vector", tab.r[1])
        t.at("A simulator therefore", c)

    def p_cons_6(self, t):
        g = self.ledger((-6.0, 6.2, -2.7, 2.1), eq(H + r"_N(t) - " + H + r"_N(0) = \int_0^t A(q)^T\," + TAU + r"\,ds", size=56, color=AMBER, cap="Momentum balance with external torque"), callout("Active in every simulation", OKAY, 28), gap=1.0)
        self.show([])
        t.at("The test still works", g[0])
        t.at("This balance can", g[1])

    def p_cons_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 2.0), eq(H + r"_N = \text{const.},\qquad T = \text{const.}", size=60, color=AMBER, cap="Free motion"), callout("Error in the model", ERR, 30, head="Drift independent of the step size"), gap=0.9)
        self.show([g[0]])
        t.at("A drift that", g[1])

    # -- 7 gravity gradient ---------------------------------------------------------------------------------------------------------------
    def _dumbbell(self, tilt, c=(-3.9, 0.1)):
        """Two masses on a rod above the Earth, tilt from the vertical."""
        c = np.array([*c, 0.0])
        d = 1.55 * np.array([np.sin(tilt), np.cos(tilt), 0])
        earth = Arc(radius=9, start_angle=PI / 2 - 0.31, angle=0.62, color=C3, stroke_width=5).shift([c[0], -11.75, 0])
        return earth, VGroup(Line(c - d, c + d, color=DIM, stroke_width=6), Dot(c - d, 0.2, color=INK), Dot(c + d, 0.2, color=INK), Dot(c, 0.07, color=AMBER)), c, d

    def p_grav_1(self, t):
        e, b, c, d = self._dumbbell(0.0)
        led = self.ledger((0.2, 6.75, -3.0, 2.3), eq(r"\mathbf g(\mathbf r) = -\frac{\mu}{r^3}\,\mathbf r", size=54, color=AMBER, cap="Spherical gravity field"), callout("Stronger attraction", C1, head="Side near the Earth"), callout("Weaker attraction", C2, head="Side away from the Earth"), gap=0.6)
        self.show([e, b, label("Earth", C3, 24).move_to([c[0] - 2.2, -2.55, 0])])
        t.at("The gravitational acceleration", led[0])
        t.at("The part of a satellite", arrow2(c - d + 0.45 * RIGHT, c - d + 0.45 * RIGHT + 1.0 * DOWN, C1, 7), led[1])
        t.at("than the part that", arrow2(c + d + 0.45 * RIGHT, c + d + 0.45 * RIGHT + 0.6 * DOWN, C2, 7), led[2])

    def p_grav_2(self, t):
        F = MU * 2 * (1 / (R - 3) ** 2 - 1 / (R + 3) ** 2)
        assert round(F * 1e6) == 29
        e, b, c, d = self._dumbbell(0.0)
        led = self.ledger((0.2, 6.75, -3.0, 2.3), eq(r"m = 2\ \mathrm{kg},\quad \rho = \pm 3\ \mathrm m", size=EQ, cap="Altitude 550 km"), callout("29 µN", AMBER, 32, head="Difference of the two forces"), callout("Permanent, fixed relative to the Earth", CYAN), gap=0.7)
        self.show([e, b])
        t.at("Two masses of two", led[0])
        t.at("differ by only", led[1])
        t.at("The force acts permanently", led[2])

    def p_grav_3(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\mathbf g(\mathbf r_c + \boldsymbol\rho) \approx \mathbf g(\mathbf r_c) + G\,\boldsymbol\rho", size=52, color=AMBER, cap="First order in the distance from the centre of mass"), eq(r"\sum m_i\,\boldsymbol\rho_i \times \mathbf g(\mathbf r_c) = 0", size=46, cap="Constant term"), eq(TAU + r"_{gg} = \sum m_i\,\boldsymbol\rho_i \times G\,\boldsymbol\rho_i", size=46, cap="Linear term: gravity gradient"), gap=0.5)
        self.show([])
        t.at("the acceleration is expanded", g[0])
        t.at("The constant term", g[1])
        t.at("The linear term", g[2])

    def p_grav_4(self, t):
        e, b, c, d = self._dumbbell(0.5)
        led = self.ledger((-0.6, 6.75, -3.0, 2.3), eq(TAU + r"_{gg} = \frac{3\mu}{R^3}\;\hat{\mathbf n} \times I\,\hat{\mathbf n}", size=58, color=AMBER, cap="Gravity-gradient torque"), note("μ: gravitational parameter, R: distance from the centre", INK, 25), note("n: unit vector to the nadir, body components", INK, 25), gap=0.65)
        self.show([e, b])
        t.at("The torque is three mu", led[0])
        t.at("Here mu is", led[1])
        t.at("The unit vector n", arrow2(c, c + 1.7 * DOWN, CYAN, 6), MathTex(r"\hat{\mathbf n}", font_size=38, color=CYAN).move_to(c + np.array([0.35, -1.6, 0])), led[2])

    def p_grav_5(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), callout(MathTex(TAU + r"_{gg} \propto 1/R^3", font_size=EQ, color=INK), CYAN, head="Distance"), callout(MathTex(TAU + r"_{gg} \perp \hat{\mathbf n}", font_size=EQ, color=INK), CYAN, head="Direction: no rotation about the vertical"), callout(MathTex(r"I\,\hat{\mathbf n} \parallel \hat{\mathbf n} \ \Rightarrow\ " + TAU + r"_{gg} = 0", font_size=EQ, color=INK), OKAY, head="Principal axis along the nadir"), gap=0.55)
        self.show([])
        t.at("The torque decreases", g[0])
        t.at("It is perpendicular", g[1])
        t.at("it is zero", g[2])

    def p_grav_6(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\frac{3\mu}{R^3} = 3\,n_0^2", size=60, color=AMBER, cap="Circular orbit, mean motion"), eq(r"R = 6\,928\ \mathrm{km}: \quad \frac{3\mu}{R^3} = 3.6 \cdot 10^{-6}\ \mathrm{s^{-2}}", size=50, cap="Altitude 550 km"), gap=1.0)
        self.show([g[0]])
        t.at("At an altitude", g[1])

    @staticmethod
    def _tau(a):
        n = np.array([-np.sin(a), 0, np.cos(a)])
        return GG * np.cross(n, J * n)[1] * 1e6

    def p_grav_7(self, t):
        x = np.linspace(0, 90, 181)
        y = np.array([abs(self._tau(a * D)) for a in x])
        assert round(y[20], 1) == 7.4 and round(y.max()) == 22 and x[y.argmax()] == 45
        p = Plot(self.FIG, (0, 90), (0, 25), "Pitch deviation from the nadir, deg", "Torque, µN m", [0, 10, 45, 90], [0, 5, 10, 15, 20, 25])
        led = self.ledger(self.TXT, eq(r"I = \mathrm{diag}(24,\ 30,\ 12)", size=EQS), callout("7.4 µN m", AMBER, 30, head="10°"), callout("22 µN m", ERR, 30, head="45°, maximum"), gap=0.65)
        self.show([p, led[0]])
        t.at("The torque is seven", Create(p.line(x, y, AMBER, 5)), p.dots([10], [y[20]], INK, 0.11), led[1])
        t.at("The maximum value", p.dots([45], [y[90]], ERR, 0.11), led[2])

    def p_grav_8(self, t):
        tau = abs(self._tau(10 * D)) * 1e-6
        day = tau * 86400
        assert round(day, 2) == 0.64
        p = Plot(self.FIG, (0, 7), (0, 5), "Time, days", "Wheel momentum, N m s", [0, 1, 2, 3, 4, 5, 6, 7], [0, 1, 2, 3, 4, 5])
        led = self.ledger(self.TXT, label("Attitude 10° from the nadir", CYAN, 26, weight="BOLD"), callout("0.64 N m s per day", ERR, 28, head="Accumulated momentum"), callout("Magnetic torquers", OKAY, head="Desaturation"), gap=0.65)
        self.show([p, led[0]])
        t.at("the torque always has", Create(p.line([0, 7], [0, 7 * day], ERR, 5)))
        t.at("The wheels then", led[1])
        t.at("The desaturation with", led[2])

    def p_grav_9(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 2.0), eq(TAU + r"_{gg} = \frac{3\mu}{R^3}\;\hat{\mathbf n} \times I\,\hat{\mathbf n}", size=68, color=AMBER), callout("Zero for a principal axis along the nadir", OKAY, 29), gap=0.9)
        self.show([g[0]])
        t.at("zero if a", g[1])

    # -- 8 libration -----------------------------------------------------------------------------------------------------------------------------
    def p_lib_1(self, t):
        def box(c, w, h, a):
            b = Rectangle(width=w, height=h, color=DIM, stroke_width=3, fill_color=PANEL, fill_opacity=1).rotate(a).move_to([*c, 0])
            return VGroup(DashedLine([c[0], c[1] + 1.7, 0], [c[0], c[1] - 1.7, 0], color=FAINT, stroke_width=3), b)
        a, b = box((-3.6, 0.5), 0.8, 2.6, -0.3), box((3.4, 0.5), 2.6, 0.8, -0.3)
        up = lambda c, s, col: CurvedArrow([c[0] + 0.6 * s, c[1] + 1.65, 0], [c[0] - 0.6 * s, c[1] + 1.65, 0], angle=0.9 * s, color=col, stroke_width=5)     # noqa: E731
        ca, cb = callout("Restoring torque: stable", OKAY, 26)(5.6).move_to([-3.6, -2.4, 0]), callout("Deviation increases: unstable", ERR, 26)(5.6).move_to([3.4, -2.4, 0])
        la, lb = label("Minor axis to the nadir", OKAY, 26, weight="BOLD").move_to([-3.6, -1.6, 0]), label("Major axis to the nadir", ERR, 26, weight="BOLD").move_to([3.4, -1.6, 0])
        self.show([a, b])
        t.at("If the minor axis", la, up((-3.6, 0.5), 1, OKAY), ca)
        t.at("If the major axis", lb, up((3.4, 0.5), -1, ERR), cb)

    def p_lib_2(self, t):
        T = 3 * 2 * np.pi / N
        x, a = pitch((24.0, 30.0, 12.0), T)
        _, b = pitch((12.0, 30.0, 24.0), T)
        k = int(2 * np.pi / N / 5)
        assert np.abs(a).max() < 10.01 and b[:k].max() > 90
        p = Plot(self.FIG, (0, 3), (-30, 190), "Time, orbits", "Pitch angle, deg", [0, 1, 2, 3], [0, 45, 90, 135, 180])
        led = self.ledger(self.TXT, callout("Oscillation of ±10°", OKAY, head="Minor axis along the vertical"), callout("Reversal in the first orbit", ERR, head="Moments exchanged"), gap=0.8)
        s = x * N / 2 / np.pi
        self.show([p])
        t.at("the satellite oscillates", Create(p.line(s[::10], a[::10], OKAY, 5)), led[0], rt=2)
        t.at("the satellite turns over", Create(p.line(s[::10], b[::10], ERR, 5)), led[1], rt=2)

    def p_lib_3(self, t):
        w = N * np.sqrt(3 * (J[0] - J[2]) / J[1])
        assert round(2 * np.pi / w / 60) == 87 and round(2 * np.pi / N / 60) == 96
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\omega_{\mathrm{lib}} = n_0\,\sqrt{\frac{3\,(I_1 - I_3)}{I_2}}", size=60, color=AMBER, cap="Libration in pitch, small angles"), callout("87 min", AMBER, 30, head="Period of the libration"), callout("96 min", DIM, 30, head="Period of the orbit"), gap=0.55)
        self.show([])
        t.at("For small angles", g[0])
        t.at("For our satellite", g[1])
        t.at("One orbit takes", g[2])

    @staticmethod
    def _forced(r, e=1e-3):
        """Amplitude of the forced libration, deg; r: libration frequency by mean motion."""
        return np.degrees(2 * e / np.abs(1 - r ** 2))

    def p_lib_4(self, t):
        self.fp = p = Plot(self.FIG, (0, 1.8), (0, 1.5), "Libration frequency / mean motion", "Forced amplitude, deg", [0, 0.5, 1.0, 1.5], [0, 0.5, 1.0, 1.5])
        self.fl = led = self.ledger(self.TXT, eq(r"\hat\theta = \frac{2\,e\,n_0^2}{\left|n_0^2 - \omega_{\mathrm{lib}}^2\right|}", size=48, color=AMBER, cap="Forced libration"), callout("0.57°", ERR, 30, head="Our satellite, e = 0.001"), callout("0.06°", OKAY, 30, head="Much smaller nadir moment"), gap=0.55)
        a, b = np.linspace(0, 0.957, 80), np.linspace(1.04, 1.75, 120)
        self.show([p])
        t.at("this variation excites", led[0])
        t.at("The amplitude becomes", Create(p.line(a, self._forced(a), AMBER, 5)), Create(p.line(b, self._forced(b), AMBER, 5)))

    def p_lib_5(self, t):
        r = np.sqrt(3 * 12 / 30)
        assert round(float(self._forced(r)), 2) == 0.57 and round(float(self._forced(np.sqrt(3))), 2) == 0.06
        t.at("the forced oscillation", self.fp.dots([r], [self._forced(r)], ERR, 0.12), self.fl[1])
        t.at("A design with", self.fp.dots([np.sqrt(3)], [self._forced(np.sqrt(3))], OKAY, 0.12), self.fl[2])

    def p_lib_6(self, t):
        c = np.array([-4.2, -1.0, 0])
        body = Rectangle(width=1.3, height=1.0, color=DIM, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to(c)
        boom = VGroup(Line(c + 0.5 * UP, c + 3.1 * UP, color=INK, stroke_width=4), Dot(c + 3.15 * UP, 0.17, color=AMBER))
        led = self.ledger((-1.0, 6.75, -3.0, 2.3), label("Gravity-gradient boom", CYAN, 27, weight="BOLD"), bullet("Larger moments about roll and pitch"), bullet("No fuel, no computer"), callout("The inverted attitude is stable as well.", ERR, head="Deployment time"), callout("Removes the libration", OKAY, head="Damper"), gap=0.45)
        self.show([VGroup(body, arrow2(c + 0.5 * DOWN, c + 1.7 * DOWN, C3, 5), label("nadir", C3, 23).move_to(c + np.array([0.75, -1.4, 0]))), led[0]])
        t.at("A boom with", boom, label("tip mass", AMBER, 23).move_to(c + np.array([1.05, 3.15, 0])), led[1])
        t.at("without fuel", led[2])
        t.at("The deployment time", led[3])
        t.at("Dampers remove", led[4])

    def p_lib_7(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout("Not controlled by the gravity gradient. Solution: momentum wheel along the pitch axis", ERR, 28, head="Rotation about the vertical"), eq(r"I_{\text{nadir}} < I_{\text{roll}} < I_{\text{pitch}}", size=60, color=AMBER, cap="Order of the moments in almost all designs"), gap=0.9)
        self.show([g[0]])
        t.at("a certain order", g[1])

    def p_lib_8(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 2.0), callout("Axis of minimum inertia along the nadir", OKAY, 30, head="Stable attitude"), callout("Period of the order of the orbital period", AMBER, 30, head="Libration"), gap=0.8)
        self.show([g[0]])
        t.at("The satellite oscillates", g[1])

    # -- summary ----------------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.sum = self.ledger((-6.75, 6.75, -3.2, 2.5), eq(r"\dot{\mathbf x} = \mathbf f(t,\ \mathbf x),\qquad \mathbf x_{k+1} = \mathbf x_k + \frac{h}{6}\left(\mathbf k_1 + 2\mathbf k_2 + 2\mathbf k_3 + \mathbf k_4\right)", size=38, cap="State vector and Runge-Kutta method"), note("Step size: fastest motion, step doubling, conservation tests", INK, 26), eq(TAU + r"_{gg} = \frac{3\mu}{R^3}\;\hat{\mathbf n} \times I\,\hat{\mathbf n}", size=42, color=AMBER, cap="Gravity-gradient torque"), note("Stable: axis of minimum inertia along the nadir", INK, 26), gap=0.55)
        self.show([])
        t.at("The quaternion and", self.sum[0])

    def p_recap_2(self, t):
        t.do(self.sum[1])

    def p_recap_3(self, t):
        t.at("depends on the inertia", self.sum[2])
        t.at("It aligns", self.sum[3])

    def p_recap_4(self, t):
        g = self.ledger((-5.8, 6.2, -2.8, 2.2), label("Work in the lesson", CYAN, 29, weight="BOLD"), bullet("State derivative, propagation, drift", size=28), bullet("Error estimate, step for a tolerance", size=28), bullet("Gravity-gradient torque", size=28), bullet("Derivation D7: first component of the torque", size=28), bullet("Derivation D8: factor of one Runge-Kutta step", size=28), gap=0.42)
        self.show([g[0]])
        t.at("the state derivative", g[1])
        t.at("the error estimate", g[2])
        t.at("the gravity-gradient torque", g[3])
        t.at("The two paper", g[4])
        t.at("the factor of one", g[5])

    def p_recap_5(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 1.9), label("Next", CYAN, 27, weight="BOLD"), bullet("Project of module 2: simulator for a tumbling satellite", size=28), note("3.1  The two-body problem", size=36), bullet("Position vector for the gravity-gradient torque", size=28), gap=0.55)
        self.show([g[0]])
        t.at("In the project", g[1])
        t.at("Module three treats", g[2])
        t.at("which gives the", g[3])
