"""m05.L3 From continuous to discrete models: the pictures (script: L3_discretization.script.md).

Not shown, because they are exercises of the course: the process noise matrix of a double integrator or one of its elements, the exact
discrete Gauss-Markov step with its noise and its stationary variance, the extended matrix of the constant input, which block of Van
Loan's exponential is which, a converted datasheet value, and the answer about the change from 100 Hz to 400 Hz."""

from scipy.integrate import quad_vec
from scipy.linalg import expm

from adcs_academy.lecture_pro import *  # noqa: F403

A = np.array([[0, 1.0], [0, 0]])
G = np.array([[0], [1.0]])
SQ = 0.002                                                                         # deg/s per square root of a second
J, TW = 10.0, 0.020                                                                # kg m^2, N m
W0 = 2 * np.pi * 0.3                                                               # solar array, rad/s


def noise(dt, a=A, q=SQ ** 2):
    """Covariance of the discrete process noise: numerical integral of the definition."""
    return quad_vec(lambda s: expm(a * s) @ G @ G.T @ expm(a * s).T * q, 0, dt)[0]


def gamma(dt, a=A):
    return quad_vec(lambda s: expm(a * s) @ G, 0, dt)[0]


def sigma(Q, dt, T=100.0):
    """Standard deviation of the angle after T seconds without measurements."""
    P, F = np.zeros((2, 2)), expm(A * dt)
    for _ in range(round(T / dt)):
        P = F @ P @ F.T + Q
    return P[0, 0] ** .5


def van_loan(a, dt, q=SQ ** 2):
    n = len(a)
    E = expm(np.block([[-a, G @ G.T * q], [np.zeros((n, n)), a.T]]) * dt)
    return E[n:, n:].T @ E[:n, n:]


STEPS = (0.1, 1.0, 10.0)
FIX = [sigma(noise(1.0), d) for d in STEPS]
HELD = [sigma(gamma(d) @ gamma(d).T * SQ ** 2, d) for d in STEPS]
TRUE = [sigma(noise(d), d) for d in STEPS]
assert [round(v, 1) for v in FIX] == [3.7, 1.2, .3] and round(FIX[2], 2) == .34 and [round(v, 2) for v in TRUE] == [1.15] * 3
assert round(HELD[0], 2) == .37 and round(HELD[1], 2) == 1.15 and round(HELD[2], 1) == 3.6


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 5   Estimation: least squares and the Kalman filter   |   Lecture 3", CYAN, 24), para("From continuous to discrete models", 12.8, 44, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.6, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Physics", "differential equation", CYAN, -4.7), ("Conversion", "matrices F, Q", AMBER, 0), ("Kalman filter", "discrete steps", OKAY, 4.7))]
        self.show([head])
        t.at("The physics gives", b[0])
        t.at("The Kalman filter of", b[2])
        t.at("We calculate these matrices", link(b[0], b[1]), b[1], link(b[1], b[2]))

    def p_open_2(self, t):
        self.steps(t, (("", label("Errors in the conversion", CYAN, 28, weight="BOLD")), ("A filter with a", callout("The filter still runs and returns plausible values", ERR, 28)), ("If the matrix was", callout("Adjusted by hand: valid for one time step", AMBER, 28)), ("A correct conversion makes", callout("Correct conversion: independent of the step", OKAY, 28))), gap=0.6)

    def _axis(self, x=-4.0, y=.1):
        body = Rectangle(width=2.2, height=1.5, color=INK, stroke_width=4)
        pan = VGroup(*[Rectangle(width=1.5, height=.5, color=CYAN, stroke_width=3).move_to([s * 1.9, 0, 0]) for s in (-1, 1)])
        wheel = Circle(radius=.42, color=AMBER, stroke_width=4)
        g = VGroup(body, pan, wheel).rotate(20 * DEGREES).move_to([x, y, 0])
        ref = DashedLine([x, y, 0], [x + 2.6, y, 0], color=DIM, stroke_width=3)
        ax = Line([x, y, 0], [x + 2.6 * np.cos(20 * DEGREES), y + 2.6 * np.sin(20 * DEGREES), 0], color=INK, stroke_width=3)
        arc = Arc(radius=2.3, start_angle=0, angle=20 * DEGREES, color=INK, stroke_width=3, arc_center=[x, y, 0])
        return g, VGroup(ref, ax, arc, MathTex(r"\theta", font_size=40, color=INK).move_to([x + 2.75, y + .42, 0]))

    def p_open_3(self, t):
        g, a = self._axis()
        led = self.ledger(self.TX, callout("Angle and rate", CYAN, 28, head="State"), callout("Reaction wheel", AMBER, 28, head="Known torque"), callout("Disturbance torques", ERR, 28, head="Noise"), callout(MathTex(r"J = 10\ \mathrm{kg\,m^2}", font_size=38, color=INK), DIM), gap=0.3)
        self.show([g])
        t.at("The state consists of", a, led[0])
        t.at("A reaction wheel produces", led[1])
        t.at("small disturbance torques", led[2])
        t.at("The moment of inertia", led[3])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumed", CYAN, 27, weight="BOLD"), bullet("Linear differential equations"), bullet("Transformation of a covariance"), bullet("Kalman filter"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Your derivations on paper", CYAN, 27, weight="BOLD"), bullet("Process noise matrix of the example"), bullet("Discrete Gauss–Markov process"))
        self.show([a[0], a[1]])
        t.at("the transformation of a", a[2])
        t.at("the Kalman filter from", a[3])
        t.at("The process noise matrix", b[0], b[1])
        t.at("the discrete form of", b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We start with the continuous", "the transition matrix", "Then we treat constant", "continuous white noise", "the process noise covariance", "Section six describes", "models for sensor errors", "the verification of"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("calculate the transition matrix", bullet("Calculate the transition matrix and the input matrix", size=28)), ("explain spectral densities", bullet("Explain spectral densities and their units", size=28)), ("calculate the process noise", bullet("Calculate the process noise covariance", size=28)), ("select a model", bullet("Select a model for sensor errors", size=28)), ("verify a discrete model", bullet("Verify a discrete model", size=28))), self.WIDE, 0.45)

    # -- 1 continuous model ---------------------------------------------------------------------------------------------------
    def p_cont_1(self, t):
        q = MathTex(r"\dot{\mathbf x}", "=", r"\mathbf A\,\mathbf x", "+", r"\mathbf B\,\mathbf u", "+", r"\mathbf G\,\mathbf w", font_size=80).move_to([0, 1.3, 0])
        n = [callout(s, c, 25, head=h)(3.9).move_to([x, -1.0, 0]) for s, c, h, x in (("A", CYAN, "Dynamics", -4.3), ("B, input u known", AMBER, "Actuators", 0), ("G, noise w", ERR, "Disturbances", 4.3))]
        self.show([q])
        t.at("The matrix A describes", q[2].animate.set_color(CYAN), n[0])
        t.at("B the effect of", q[4].animate.set_color(AMBER), n[1])
        t.at("G the points where", q[6].animate.set_color(ERR), n[2])
        t.at("All matrices are constant", label("constant during one step", DIM, 27).move_to([0, -2.6, 0]))

    def p_cont_2(self, t):
        self.steps(t, (("", eq(r"\dot\theta = \omega, \qquad \dot\omega = \frac{\tau}{J}", size=54, cap="Satellite axis")), ("The matrix A has", eq(r"\begin{bmatrix} \dot\theta \\ \dot\omega \end{bmatrix} = \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix} \begin{bmatrix} \theta \\ \omega \end{bmatrix} + \begin{bmatrix} 0 \\ 1/J \end{bmatrix} \tau + \begin{bmatrix} 0 \\ 1 \end{bmatrix} w", size=50, color=AMBER)), ("The torque of the", callout("Wheel and disturbance act only on the rate", CYAN, 28))), gap=0.75)

    def p_cont_3(self, t):
        b = [node(s, 2.9, 1.2, c, sub=u, at=(x, y, 0), size=25) for s, u, c, x, y in (("Satellite", "continuous", INK, 0, 1.7), ("A/D converter", "measurements", CYAN, 4.4, .5), ("Computer", "every Δt", AMBER, 0, -.7), ("D/A converter", "command", OKAY, -4.4, .5))]
        self.show([b[2]])
        t.at("An analogue to digital", b[0], link(b[0], b[1], via=[(4.4, 1.7)]), b[1], link(b[1], b[2], via=[(4.4, -.7)]))
        t.at("a digital to analogue", link(b[2], b[3], via=[(-4.4, -.7)]), b[3], link(b[3], b[0], via=[(-4.4, 1.7)]))
        t.at("The discrete model must", callout("Describes exactly what happens between two sampling times", AMBER, 27, head="Discrete model")(12.6).move_to([0, -2.5, 0]))

    def p_cont_4(self, t):
        self.steps(t, (("", eq(r"\mathbf x_{k+1} = \mathbf F\,\mathbf x_k + \boldsymbol\Gamma\,\mathbf u_k + \mathbf w_k", size=62, color=AMBER, cap="Discrete model")), ("F is also written", note("Also written as Φ in the literature: F = Φ", DIM, 27)), ("We need three matrices", eq(r"\mathbf F, \qquad \boldsymbol\Gamma, \qquad \mathbf Q_d = E[\mathbf w_k\,\mathbf w_k^T]", size=52, color=CYAN))), gap=0.8)

    def p_cont_5(self, t):
        tab = self._table(["Error in", "Effect", "Visible in the estimate"], [[r"$\mathbf F$", "wrong prediction", "yes"], [r"$\boldsymbol\Gamma$", "error at every command", "yes"], [r"$\mathbf Q_d$", "wrong covariance and gain", "hardly"]], align="llr", size=29, dy=1.05, width=12.6, colors={0: CYAN, 1: AMBER, 2: ERR}, at=(-6.3, 1.8))
        self.show([tab.head])
        t.at("A wrong F shifts", tab.r[0])
        t.at("A wrong Gamma gives", tab.r[1])
        t.at("A wrong Q d", tab.r[2])

    def p_cont_6(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf x} = \mathbf A\,\mathbf x + \mathbf B\,\mathbf u + \mathbf G\,\mathbf w", size=56, color=CYAN, cap="Continuous")), ("The discrete model needs", eq(r"\mathbf x_{k+1} = \mathbf F\,\mathbf x_k + \boldsymbol\Gamma\,\mathbf u_k + \mathbf w_k", size=56, color=AMBER, cap="Discrete")), ("The conversion has to", callout("Behaviour between the sampling times", OKAY, 29))), self.KEY, 0.6)

    # -- 2 transition matrix --------------------------------------------------------------------------------------------------
    def p_phi_1(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf x} = \mathbf A\,\mathbf x \quad\Rightarrow\quad \mathbf x(\Delta t) = e^{\mathbf A\,\Delta t}\ \mathbf x(0)", size=54)), ("This matrix exponential is", eq(r"\mathbf F = e^{\mathbf A\,\Delta t}", size=72, color=AMBER, cap="Transition matrix")), ("It is the exact", callout("Exact for constant A and any length of the step", OKAY, 28))), gap=0.8)

    def p_phi_2(self, t):
        self.steps(t, (("", eq(r"e^{\mathbf A\,\Delta t} = \mathbf I + \mathbf A\,\Delta t + \tfrac12\,\mathbf A^2 \Delta t^2 + \tfrac16\,\mathbf A^3 \Delta t^3 + \dots", size=50, color=AMBER, cap="Matrix exponential")), ("The exponential of a", callout("Not the exponentials of the elements", ERR, 28)), ("In NumPy, the function", code("F = scipy.linalg.expm(A * dt)   # not np.exp"))), gap=0.85)

    def p_phi_3(self, t):
        self.steps(t, (("", eq(r"\mathbf A^2 = \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix}^2 = \mathbf 0", size=48, cap="Satellite axis")), ("The series ends after", eq(r"\mathbf F = \mathbf I + \mathbf A\,\Delta t = \begin{bmatrix} 1 & \Delta t \\ 0 & 1 \end{bmatrix}", size=58, color=AMBER)), ("The new angle is", eq(r"\theta_{k+1} = \theta_k + \omega_k\,\Delta t", size=50, color=CYAN))), gap=0.7)

    def _vib(self, n=100, dt=.1):
        O = np.array([[0, W0], [-W0, 0]])
        a, b = [np.array([1.0, 0])], [np.array([1.0, 0])]
        F1, F2 = np.eye(2) + O * dt, expm(O * dt)
        for _ in range(n):
            a.append(F1 @ a[-1])
            b.append(F2 @ b[-1])
        return dt * np.arange(n + 1), np.array(a)[:, 0], np.array(b)[:, 0], np.linalg.norm(a[-1]), (1 + (W0 * dt) ** 2) ** .5

    def p_phi_4(self, t):
        x = np.linspace(0, 10, 400)
        p = Plot(self.FIG, (0, 10), (-6, 6), "Time, s", "Deflection / initial value", [0, 2, 4, 6, 8, 10], [-6, -4, -2, 0, 2, 4, 6])
        led = self.ledger(self.TXT, callout(MathTex(r"\mathbf F \approx \mathbf I + \mathbf A\,\Delta t", font_size=42, color=INK), ERR, head="First order"), callout("0.3 Hz, no damping", CYAN, 28, head="Solar array"), callout("Constant amplitude", OKAY, 28, head="Exact solution"), gap=0.6)
        self.show([p, led[0]])
        t.at("A solar array with", led[1])
        t.at("the amplitude of its", Create(p.line(x, np.cos(W0 * x), CYAN, 4)), led[2])

    def p_phi_5(self, t):
        x, a, b, amp, g = self._vib()
        assert round(amp, 1) == 5.7 and round(100 * (g - 1), 1) == 1.8 and abs(np.abs(b).max() - 1) < 1e-9
        p = Plot(self.FIG, (0, 10), (-6, 6), "Time, s", "Deflection / initial value", [0, 2, 4, 6, 8, 10], [-6, -4, -2, 0, 2, 4, 6])
        led = self.ledger(self.TXT, callout("+1.8 % per step", ERR, 28, head="First order, Δt = 0.1 s"), callout("5.7 times the initial value", ERR, 27, head="After 10 s"), callout("Constant for every step size", OKAY, 27, head="Matrix exponential"), gap=0.6)
        self.show([p])
        t.at("the first-order approximation increases", Create(p.line(x, a, ERR, 4)), led[0])
        t.at("the calculated amplitude", led[1])
        t.at("The matrix exponential keeps", p.dots(x, b, CYAN, .04), led[2])

    def p_phi_6(self, t):
        tab = self._table(["Method", "Largest step"], [["First order", "0.125 s"], ["Second order, A constant", "1 s"], ["Second order, with the change of A", "16 s"]], align="lr", size=30, dy=1.0, width=12.0, colors={0: ERR, 2: OKAY}, at=(-6.0, 2.0))
        self.show([tab.head, tab.r[1]])
        t.at("The first-order approximation needs", tab.r[0])
        t.at("A second-order method with", tab.r[2])
        t.at("the number of steps", callout("Covariance over one revolution, 1 % error: 128 times fewer steps", CYAN, 27)(12.0).move_to([0, -2.4, 0]))

    def p_phi_7(self, t):
        self.steps(t, (("", label("Tests for a transition matrix", CYAN, 28, weight="BOLD")), ("For a step of", eq(r"\mathbf F(0) = \mathbf I", size=56, color=AMBER)), ("And the matrix for", eq(r"\mathbf F(2\,\Delta t) = \mathbf F(\Delta t)\ \mathbf F(\Delta t)", size=56, color=AMBER)), ("The first-order approximation of", callout("First order fails the second test for the vibration", ERR, 28)), ("Such tests don't need", note("No reference solution necessary", DIM, 27))), gap=0.5)

    def p_phi_8(self, t):
        self.steps(t, (("", eq(r"\mathbf F = e^{\mathbf A\,\Delta t}", size=70, color=AMBER)), ("The first-order approximation is", callout("First order: only for steps short compared with the dynamics", ERR, 28)), ("Check the identity", callout("Tests: identity for a step of zero, product rule", OKAY, 28))), self.KEY, 0.65)

    # -- 3 zero-order hold ----------------------------------------------------------------------------------------------------
    def _stairs(self, p, f, n=8):
        pts = []
        for k in range(n):
            pts += [p.at(k, f(k)), p.at(k + 1, f(k))]
        return VMobject(color=AMBER, stroke_width=5).set_points_as_corners(pts)

    def p_zoh_1(self, t):
        f = lambda x: 14 * np.sin(.75 * x) + 3                                                     # noqa: E731
        x = np.linspace(0, 8, 200)
        p = Plot(self.FIG, (0, 8), (-20, 20), "Step", "Torque, mN m", [0, 2, 4, 6, 8], [-20, -10, 0, 10, 20])
        led = self.ledger(self.TXT, callout("Calculated once per step, then held", AMBER, 27, head="Command"), callout("Zero-order hold", CYAN, 28, head="Name"), callout("Constant input in a step: exact solution possible", OKAY, 27, head="Advantage"), gap=0.6)
        self.show([p, p.line(x, f(x), FAINT, 4)])
        t.at("then held until", Create(self._stairs(p, f)), led[0])
        t.at("This behaviour is called", led[1])
        t.at("Within one step", led[2])

    def p_zoh_2(self, t):
        self.steps(t, (("", callout("Early torque: more time to change the angle", CYAN, 28)), ("For each short interval", eq(r"e^{\mathbf A\,(\Delta t - \tau)}\ \mathbf B\,\mathbf u\ d\tau", size=52, cap="Contribution of a short interval at the time τ")), ("Gamma is the integral", eq(r"\boldsymbol\Gamma = \int_0^{\Delta t} e^{\mathbf A s}\, ds\ \mathbf B", size=66, color=AMBER, cap="Input matrix"))), gap=0.65)

    def p_zoh_3(self, t):
        al = np.degrees(TW / J)
        x = expm(A) @ [.5, -.1] + gamma(1.0)[:, 0] * al
        assert round(al, 3) == .115 and [round(v, 3) for v in x] == [.457, .015]
        tab = self._table(["", "Start", "After 1 s"], [["Angle", "0.500°", "0.457°"], ["Rate", "−0.100 °/s", "+0.015 °/s"]], align="lrr", size=31, dy=1.1, width=12.0, colors={0: CYAN, 1: AMBER}, at=(-6.0, .7))
        k = lambda r, *j: VGroup(*[r[i] for i in j])                                               # noqa: E731
        q = MathTex(r"\frac{\tau}{J} = \frac{0.020\ \mathrm{N\,m}}{10\ \mathrm{kg\,m^2}} = 0.115\ {}^\circ\!/\mathrm{s}^2", font_size=46, color=INK).move_to([-1.5, 1.75, 0])
        self.show([k(tab.head, 0, 1), k(tab.r[0], 0, 1), k(tab.r[1], 0, 1)])
        t.at("The wheel produces", q)
        t.at("After one second", tab.head[2:], tab.r[0][2:], tab.r[1][2:])

    def p_zoh_4(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\Gamma \approx \mathbf B\,\Delta t", size=54, color=ERR, cap="Simplification: no effect on the angle in the same step")), ("The calculated angle is", eq(r"0.400^\circ\ \ \text{instead of}\ \ 0.457^\circ", size=52)), ("The error of almost", callout("0.057° with every command", ERR, 29, head="Error")), ("For a fine-pointing satellite", note("More than the error budget of a fine-pointing satellite", DIM, 27))), gap=0.6)

    def p_zoh_5(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\Gamma = \mathbf A^{-1}\,(\mathbf F - \mathbf I)\,\mathbf B", size=56, color=ERR, cap="Only if the inverse of A exists")), ("For the satellite axis", eq(r"\mathbf A = \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix}, \qquad \det \mathbf A = 0", size=50)), ("the same is true", callout("Singular for every model that contains an integration", AMBER, 28))), gap=0.75)

    def p_zoh_6(self, t):
        b = [node(s, 3.7, 1.35, c, sub=u, at=(x, 1.0, 0), size=24) for s, u, c, x in (("Extended state", "x and u, derivative of u = 0", CYAN, -4.7), ("One matrix exponential", None, AMBER, 0), ("F and Γ", "blocks of the result", OKAY, 4.7))]
        self.show([b[0]])
        t.at("a single matrix exponential", link(b[0], b[1]), b[1], link(b[1], b[2]), b[2])
        t.at("No inverse and no", callout("No inverse, no numerical integration", OKAY, 28)(12.4).move_to([0, -1.1, 0]))
        t.at("You develop this matrix", label("The extended matrix: your task in the lesson", DIM, 26).move_to([0, -2.4, 0]))

    def p_zoh_7(self, t):
        self.steps(t, (("", callout("Command constant during a step", CYAN, 29, head="Zero-order hold")), ("Gamma is the integral", eq(r"\boldsymbol\Gamma = \int_0^{\Delta t} e^{\mathbf A s}\, ds\ \mathbf B", size=56, color=AMBER)), ("Calculate it with one", callout("One matrix exponential of the extended system", OKAY, 29))), self.KEY, 0.5)

    # -- 4 white noise --------------------------------------------------------------------------------------------------------
    def p_psd_1(self, t):
        self.steps(t, (("", callout("Mean of zero, no correlation between different times", CYAN, 28, head="Continuous white noise")), ("Its strength is given", eq(r"E[\mathbf w(t)\,\mathbf w(\tau)^T] = \mathbf Q_c\ \delta(t - \tau)", size=58, color=AMBER, cap="Power spectral density")), ("This matrix is not", callout("Not a covariance", ERR, 29))), gap=0.75)

    def p_psd_2(self, t):
        self.steps(t, (("", callout("No finite variance", ERR, 28, head="Single value of white noise")), ("No physical signal has", callout("Limited bandwidth", CYAN, 28, head="Real signals")), ("White noise is a", callout("Disturbances much faster than the system", AMBER, 28, head="Purpose of the model")), ("Only its integral", callout("The integral has a finite variance", OKAY, 28))), gap=0.42)

    def _walks(self, n=5, T=100, seed=8):
        r = np.random.default_rng(seed)
        return np.c_[np.zeros(n), np.cumsum(SQ * r.normal(size=(n, T)), 1)]

    def p_psd_3(self, t):
        self.steps(t, (("", eq(r"\omega(t) = \int_0^t w(\tau)\, d\tau", size=54, cap="Integral of white noise: random walk")), ("Its variance is the", eq(r"\operatorname{var}\,\omega(t) = Q_c\, t", size=62, color=AMBER)), ("If the time is", callout("Four times the time: twice the standard deviation", CYAN, 28))), gap=0.8)

    def p_psd_4(self, t):
        tab = self._table(["Quantity", "Unit"], [["Variance of the rate", r"$(^\circ\!/\mathrm s)^2 = {}^{\circ 2}/\mathrm s^2$"], [r"$Q_c$", r"${}^{\circ 2}/\mathrm s^3$"], [r"$\sqrt{Q_c}$", r"$(^\circ\!/\mathrm s)/\sqrt{\mathrm s}$"]], align="lr", size=31, dy=1.0, width=11.6, colors={1: AMBER, 2: CYAN}, at=(-5.8, 2.3))
        self.show([tab.head])
        t.at("The variance of the", tab.r[0])
        t.at("So the spectral density", tab.r[1])
        t.at("Its square root has", tab.r[2])
        t.at("If a square root", callout("Square root of a time in the unit: root of a spectral density", OKAY, 28, head="Datasheet")(12.2).move_to([0, -2.6, 0]))

    def p_psd_5(self, t):
        w = self._walks()
        x = np.arange(101)
        p = Plot(self.FIG, (0, 100), (-.05, .05), "Time, s", "Rate, °/s", [0, 20, 40, 60, 80, 100], [-.04, -.02, 0, .02, .04])
        b = 2 * SQ * np.sqrt(np.linspace(0, 100, 120))
        assert (np.abs(w[:, 1:]) < 2 * SQ * np.sqrt(x[1:])).mean() > .9
        led = self.ledger(self.TXT, callout(MathTex(r"0.002\ (^\circ\!/\mathrm s)/\sqrt{\mathrm s}", font_size=40, color=INK), CYAN, head="Root of the density"), callout("0.02 °/s", AMBER, 30, head="σ after 100 s"), callout("Two standard deviations", DIM, 27, head="Grey lines"), gap=0.6)
        self.show([p, led[0]])
        t.at("the standard deviation of", VGroup(*[p.line(np.linspace(0, 100, 120), s * b, DIM, 4) for s in (1, -1)]), led[1], led[2])
        t.at("The five curves show", *[Create(p.line(x, v, c, 3)) for v, c in zip(w, (CYAN, AMBER, OKAY, ERR, INK))])

    def p_psd_6(self, t):
        self.steps(t, (("", callout("Mean value of the rate during one interval", CYAN, 28, head="Sample of a gyro")), ("The mean value of", eq(r"\operatorname{var} = \frac{Q_c}{\Delta t}", size=60, color=AMBER, cap="Mean value of white noise")), ("A datasheet with a", callout("Incomplete without bandwidth or sampling interval", ERR, 28, head="Noise in °/s"))), gap=0.7)

    def p_psd_7(self, t):
        self.steps(t, (("", label("Frequent error in simulations", ERR, 28, weight="BOLD")), ("The program draws", callout("Random number with the σ of the datasheet in every step", ERR, 28)), ("If the step is", callout("Another step: better or worse sensor", AMBER, 28, head="Effect")), ("The spectral density must", callout("Store the density, calculate the variance with the current step", OKAY, 28, head="Remedy"))), gap=0.55)

    def p_psd_8(self, t):
        self.steps(t, (("", eq(r"E[\mathbf w(t)\,\mathbf w(\tau)^T] = \mathbf Q_c\ \delta(t - \tau)", size=52)), ("The variance of its integral", eq(r"\text{integral:}\quad Q_c\, t", size=54, color=AMBER)), ("The variance of its mean", eq(r"\text{mean value:}\quad \frac{Q_c}{t}", size=54, color=CYAN))), self.KEY, 0.75)

    # -- 5 discrete process noise ---------------------------------------------------------------------------------------------
    def p_qd_1(self, t):
        self.steps(t, (("", callout("The noise acts continuously during the step", CYAN, 28)), ("Every small contribution", eq(r"\mathbf w_k = \int_0^{\Delta t} e^{\mathbf A\,(\Delta t - \tau)}\ \mathbf G\,\mathbf w(\tau)\ d\tau", size=60, color=AMBER, cap="Random vector at the end of the step")), ("We need the covariance", eq(r"\mathbf Q_d = E[\mathbf w_k\,\mathbf w_k^T]", size=52))), gap=0.75)

    def p_qd_2(self, t):
        self.steps(t, (("", eq(r"\iint e^{\mathbf A(\Delta t - \tau)}\,\mathbf G\ E[\mathbf w(\tau)\,\mathbf w(\tau')^T]\ \mathbf G^T e^{\mathbf A^T(\Delta t - \tau')}\ d\tau\, d\tau'", size=42, cap="Double integral")), ("The noise at two", callout("Only the contributions with equal times remain", CYAN, 28)), ("The result is a", eq(r"\mathbf Q_d = \int_0^{\Delta t} e^{\mathbf A s}\ \mathbf G\,\mathbf Q_c\,\mathbf G^T\ e^{\mathbf A^T s}\ ds", size=62, color=AMBER))), gap=0.75)

    def p_qd_3(self, t):
        dt = 10.0
        Q = noise(dt)
        r = np.random.default_rng(1)
        n = 100
        w = SQ * np.sqrt(dt / n) * r.normal(size=(400, n))
        om = w.sum(1)
        th = (w * (dt - (np.arange(n) + .5) * dt / n)).sum(1)
        assert abs(th.std() / Q[0, 0] ** .5 - 1) < .08 and abs(om.std() / Q[1, 1] ** .5 - 1) < .08 and np.corrcoef(th, om)[0, 1] > .8
        p = Plot(self.FIG, (-.12, .12), (-.02, .02), "Angle, °", "Rate, °/s", [-.1, -.05, 0, .05, .1], [-.02, -.01, 0, .01, .02])
        e, V = np.linalg.eigh(Q)
        a = np.linspace(0, 2 * PI, 90)
        c = 2 * V @ (np.sqrt(e)[:, None] * np.array([np.cos(a), np.sin(a)]))
        led = self.ledger(self.TXT, callout("Only on the rate", CYAN, 28, head="Noise"), callout("Random as well", AMBER, 28, head="Angle"), callout("Rate and angle correlated", OKAY, 27, head="Early disturbance"), gap=0.6)
        k = (np.abs(th) < .12) & (np.abs(om) < .02)
        self.show([p, p.dots(th[k], om[k], GREYN, .035)])
        t.at("The noise acts only", led[0])
        t.at("Nevertheless the angle", p.line(c[0], c[1], AMBER, 5), led[1])
        t.at("A disturbance early", led[2])

    def p_qd_4(self, t):
        self.steps(t, (("", eq(r"\mathbf Q_d \approx \mathbf G\,\mathbf Q_c\,\mathbf G^T\,\Delta t", size=60, color=AMBER, cap="First order")), ("For the satellite axis", callout("Only the variance of the rate", CYAN, 26, head="Satellite axis")), ("For short steps this", callout("Often adequate", OKAY, 26, head="Short steps")), ("For a long step", callout("Not adequate", ERR, 26, head="Long step, gap between measurements"))), gap=0.3)

    def p_qd_5(self, t):
        self.steps(t, (("", callout("Constant within a step, random from step to step", CYAN, 28, head="Assumed disturbance")), ("It gives Gamma W", eq(r"\mathbf Q_d = \boldsymbol\Gamma\,\mathbf W\,\boldsymbol\Gamma^T", size=60, color=AMBER)), ("The covariance W is", callout("Only valid for the step for which it was determined", ERR, 28, head="Covariance W"))), gap=0.75)

    def _cmp(self, all_):
        f = lambda v: f"{v:.2f}°" if v < 2 else f"{v:.1f}°"                                         # noqa: E731
        rows = [["Fixed matrix Q", *map(f, FIX)], ["Constant within a step", *map(f, HELD)], ["Integral", *map(f, TRUE)]]
        return self._table(["σ of the angle after 100 s", "Δt = 0.1 s", "1 s", "10 s"], rows, align="lrrr", size=28, dy=1.0, width=12.8, colors={0: ERR, 1: AMBER, 2: OKAY}, at=(-6.4, 2.1))

    def p_qd_6(self, t):
        tab = self._cmp(False)
        self.show([VGroup(tab.head[0], tab.head[-1]), *[r[0] for r in tab.r]])
        t.at("For a step of", tab.head[2], *[r[2] for r in tab.r])
        t.at("This result alone", callout("All models agree for the step of the adjustment", CYAN, 28)(12.8).move_to([0, -2.65, 0]))

    def p_qd_7(self, t):
        tab = self._cmp(True)
        self.show([VGroup(tab.head[0], tab.head[2], tab.head[-1]), *[VGroup(r[0], r[2], r[-1]) for r in tab.r]])
        t.at("With a fixed matrix", tab.head[1], tab.head[3], tab.r[0][1], tab.r[0][3])
        t.at("The model with constant", tab.r[1][1], tab.r[1][3])
        t.at("Only the integral returns", tab.r[2][1], tab.r[2][3], callout("The physics doesn't depend on the step", OKAY, 28)(12.8).move_to([0, -2.65, 0]))

    def p_qd_8(self, t):
        self.steps(t, (("", eq(r"\mathbf Q_d = \int_0^{\Delta t} e^{\mathbf A s}\ \mathbf G\,\mathbf Q_c\,\mathbf G^T\ e^{\mathbf A^T s}\ ds", size=58, color=AMBER)), ("Only this integral gives", callout("Independent of the step size", OKAY, 29, head="Integral")), ("A fixed matrix must", callout("New adjustment after every change of the step", ERR, 29, head="Fixed matrix"))), self.KEY, 0.6)

    # -- 6 Van Loan -----------------------------------------------------------------------------------------------------------
    def p_loan_1(self, t):
        self.steps(t, (("", callout("Integral solved by hand", CYAN, 28, head="Small systems")), ("For a filter with", callout("Not practical", ERR, 28, head="Filter with 15 states")), ("Van Loan published a", callout("One matrix exponential for F and the noise covariance", OKAY, 28, head="Van Loan, 1978"))), gap=0.7)

    def p_loan_2(self, t):
        q = matrix([[r"-\mathbf A", r"\mathbf G\,\mathbf Q_c\,\mathbf G^T"], [r"\mathbf 0", r"\mathbf A^T"]], size=54, name=r"\mathbf M", dx=3.4, dy=1.35).move_to([-1.6, .7, 0])
        g = q.g
        for r in g.e:
            for m in r:
                m.set_opacity(0)
        self.show([q])
        for s, (i, j), c in (("The upper left block", (0, 0), CYAN), ("the upper right block", (0, 1), AMBER), ("the lower left block", (1, 0), DIM), ("the lower right block", (1, 1), CYAN)):
            t.at(s, g.e[i][j].animate.set_opacity(1).set_color(c))
        t.at("Everything is multiplied", MathTex(r"\cdot\ \Delta t", font_size=54, color=INK).next_to(q, RIGHT, buff=.3))
        t.at("Then the matrix exponential", MathTex(r"e^{\mathbf M\,\Delta t}", font_size=62, color=OKAY).move_to([-4.4, -2.2, 0]), label("size 2n × 2n", DIM, 26).move_to([-1.6, -2.2, 0]))

    def p_loan_3(self, t):
        q = matrix([[r"\mathbf E_{11}", r"\mathbf E_{12}"], [r"\mathbf 0", r"\mathbf E_{22}"]], size=50, name=r"e^{\mathbf M\,\Delta t}", dx=1.6, dy=1.2).move_to([-3.6, .4, 0])
        led = self.ledger(self.TX, callout(MathTex(r"\mathbf F^T", font_size=46, color=INK), CYAN, head="One block"), callout(MathTex(r"\mathbf F^{-1}\,\mathbf Q_d", font_size=46, color=INK), AMBER, head="Another block"), callout("Product of the two suitable blocks, no inverse", OKAY, 27, head="Result"), gap=0.5)
        self.show([q])
        t.at("One block is the", led[0])
        t.at("Another block is", led[1])
        t.at("The product of the", led[2])
        t.at("In the lesson you", label("Which block is which: your task", DIM, 25).move_to([-3.6, -2.2, 0]))

    def p_loan_4(self, t):
        self.steps(t, (("", callout("A, G and the spectral density constant during the step", CYAN, 28, head="Assumption")), ("In attitude filters A", callout("A contains the angular rate, which changes slowly", AMBER, 28, head="Attitude filters")), ("For strongly variable systems", callout("Divide the step, combine the covariances", OKAY, 28, head="Strongly variable systems"))), gap=0.7)

    def p_loan_5(self, t):
        self.steps(t, (("", eq(r"\mathbf Q_d \leftarrow \tfrac12\,(\mathbf Q_d + \mathbf Q_d^T)", size=56, color=AMBER, cap="Rounding errors: make the result symmetric")), ("With very different units", callout("Accuracy decreases", ERR, 28, head="Very different units, very long steps")), ("Several shorter steps are", callout("Several shorter steps", OKAY, 28, head="Remedy"))), gap=0.75)

    def p_loan_6(self, t):
        a = np.array([[0, 1], [-W0 ** 2, -2 * .005 * W0]])
        d = np.abs(van_loan(a, .5) / noise(.5, a) - 1).max()
        assert d < 1e-10
        self.steps(t, (("", callout("0.3 Hz, small damping, step 0.5 s", CYAN, 28, head="Solar array")), ("the integral was calculated", callout("Van Loan against a numerical integral", AMBER, 28, head="Comparison")), ("The relative difference to", eq(r"\text{relative difference} < 10^{-10}", size=50, color=OKAY)), ("A test of this", note("Finds an exchanged block immediately", DIM, 27))), gap=0.6)

    def p_loan_7(self, t):
        self.steps(t, (("", callout("F and the noise covariance from one matrix exponential", AMBER, 28, head="Van Loan's method")), ("The matrices must be", callout("Matrices constant during the step", CYAN, 28, head="Condition")), ("Make the result symmetric", callout("Symmetric result, comparison with a numerical integral", OKAY, 28, head="Software"))), self.KEY, 0.5)

    # -- 7 sensor errors ------------------------------------------------------------------------------------------------------
    def p_err_1(self, t):
        self.steps(t, (("", callout("The same mathematics", CYAN, 28, head="Sensor errors that change with time")), ("The measured rate is", eq(r"\omega_m = \omega + \beta + \eta_v", size=62, color=AMBER, cap="Gyro: true rate + bias + white noise")), ("Its derivative is a", eq(r"\dot\beta = \eta_u", size=62, color=CYAN, cap="Bias: second white noise")), ("The two spectral densities", note("Two spectral densities characterise the instrument.", DIM, 27))), gap=0.6)

    def p_err_2(self, t):
        self.steps(t, (("", callout("White noise", CYAN, 28, head="1")), ("The second is the", callout("Random walk", AMBER, 28, head="2")), ("Its variance grows", eq(r"\operatorname{var}\,\beta(t) = \operatorname{var}\,\beta(0) + Q_u\, t", size=52, color=INK)), ("In a filter with", callout("The measurements limit the uncertainty", OKAY, 28, head="With regular measurements"))), gap=0.5)

    def p_err_3(self, t):
        self.steps(t, (("", callout("Unlimited growth of the variance", ERR, 28, head="Without measurements")), ("the variance reaches values", callout("Larger than any real instrument", AMBER, 28, head="Variance")), ("The next measurement is", callout("Wrong weight, in the extreme case overflow", ERR, 28, head="Next measurement")), ("A model with a", note("A limited variance is preferable.", OKAY, 27))), gap=0.42)

    def p_err_4(self, t):
        x = np.linspace(0, 4, 100)
        p = Plot(self.FIG, (0, 4), (0, 1.05), "Time difference / τ", "Correlation", [0, 1, 2, 3, 4], [0, .5, 1])
        led = self.ledger(self.TXT, callout(MathTex(r"\dot b = -\frac{1}{\tau}\,b + w", font_size=44, color=INK), AMBER, head="First-order Gauss–Markov"), callout("Pulls the value back to zero", CYAN, 27, head="Additional term"), callout("37 % after the time τ", OKAY, 28, head="Correlation"), gap=0.55)
        self.show([led[0]])
        t.at("Its derivative contains", led[1])
        t.at("A deviation at one", p, Create(p.line(x, np.exp(-x), AMBER, 5)))
        t.at("thirty-seven percent", p.dots([1], [np.exp(-1)], OKAY, .12), led[2])

    def _proc(self, n=5, seed=293):
        r = np.random.default_rng(seed)
        dt, tau, N = .25, 10.0, 240                                                          # min
        w = np.sqrt(dt) * r.normal(size=(n, N))
        a = np.c_[np.zeros(n), np.cumsum(w, 1)]
        g = np.zeros((n, N + 1))
        for k in range(N):                                                                  # many short steps, first order
            g[:, k + 1] = g[:, k] * (1 - dt / tau) + w[:, k]
        return dt * np.arange(N + 1), a, g

    def p_err_5(self, t):
        x, a, g = self._proc()
        m = 1.05 * max(np.abs(a).max(), 15.5)
        ps = [Plot((x0, x0 + 6.0, -1.7, 2.35), (0, 60), (-m, m), "Time, min", s, [0, 20, 40, 60], [0]) for x0, s in ((-6.4, "Random walk"), (.5, "Gauss–Markov, τ = 10 min"))]
        col = (CYAN, AMBER, OKAY, ERR, INK)
        q = [callout(s, c, 24)(5.8).move_to([z, -2.6, 0]) for s, c, z in (("continues to spread", ERR, -3.35), ("stays within constant limits", OKAY, 3.55))]
        self.show([*ps])
        t.at("At the beginning they", *[p.line(x[:41], v[:41], c, 3) for p, d in zip(ps, (a, g)) for v, c in zip(d, col)])
        t.at("After one hour", *[p.line(x[40:], v[40:], c, 3) for p, d in zip(ps, (a, g)) for v, c in zip(d, col)], q[0])
        t.at("the Gauss Markov process stays", q[1])

    def p_err_6(self, t):
        self.steps(t, (("", callout("Gauss–Markov process for biases", OKAY, 28, head="Recommendation, NASA/TP-2018-219822")), ("The stationary standard deviation", callout("Instability of the bias, from datasheet or test", CYAN, 28, head="Stationary standard deviation")), ("The time constant is", callout("Time over which the bias remains about the same", AMBER, 28, head="Time constant"))), gap=0.65)

    def p_err_7(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf x} = \mathbf A\,\mathbf x + \mathbf G\,\mathbf w", size=58, color=AMBER, cap="All three building blocks")), ("A bias is added", callout("Additional state, own row in A, own spectral density", CYAN, 28, head="Bias")), ("The method of the", callout("Van Loan's method for the complete model", OKAY, 28, head="Discrete model"))), gap=0.75)

    def p_err_8(self, t):
        tab = self._table(["Building block", "Variance"], [["White noise, mean value over a step", r"$Q_c / \Delta t$"], ["Random walk", "no limit"], ["First-order Gauss–Markov", "limited"]], align="lr", size=30, dy=1.05, width=12.0, colors={0: CYAN, 1: ERR, 2: OKAY}, at=(-6.0, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("The variance of the random", tab.r[1])
        t.at("the variance of the Gauss", tab.r[2])
        t.at("All of them become", callout("Additional states of the model", AMBER, 29)(12.0).move_to([0, -2.6, 0]))

    # -- 8 verification -------------------------------------------------------------------------------------------------------
    def p_ver_1(self, t):
        self.steps(t, (("", callout("Separate verification before the use in a filter", CYAN, 28, head="Discrete model")), ("Four tests are sufficient", callout("Four tests, no reference data", AMBER, 28)), ("A failed test therefore", callout("Points to the conversion, not to the tuning", OKAY, 28, head="Failed test"))), gap=0.7)

    def p_ver_2(self, t):
        F, P = expm(A), np.zeros((2, 2))
        for _ in range(10):
            P = F @ P @ F.T + noise(1.0)
        assert np.allclose(P, noise(10.0), rtol=1e-9)
        self.steps(t, (("", eq(r"1\ \text{step of}\ 10\ \mathrm s \ \ \text{and}\ \ 10\ \text{steps of}\ 1\ \mathrm s", size=48, color=INK, cap="Test 1: divide the step")), ("The recursion is F", eq(r"\mathbf P_{k+1} = \mathbf F\,\mathbf P_k\,\mathbf F^T + \mathbf Q_d", size=58, color=AMBER)), ("This test finds", callout("Fixed Q, wrong unit, missing correlation", ERR, 28, head="Finds"))), gap=0.75)

    def p_ver_3(self, t):
        self.steps(t, (("", callout("Numerical integration of the definition", CYAN, 28, head="Test 2")), ("The third test checks", eq(r"\Delta t = 0:\quad \mathbf F = \mathbf I, \quad \mathbf Q_d = \mathbf 0", size=52, color=AMBER, cap="Test 3")), ("For a stable system", eq(r"\Delta t \rightarrow \infty:\quad \mathbf Q_d \rightarrow \mathbf P_\infty", size=52, color=AMBER, cap="Stable system: stationary covariance"))), gap=0.75)

    def p_ver_4(self, t):
        e = 1 / np.sqrt(2 * 400)
        assert round(100 * e, 1) == 3.5
        self.steps(t, (("", callout("Simulation with random samples", CYAN, 28, head="Test 4")), ("the statistics of many", callout("Statistics of many runs against the calculated covariance", AMBER, 28)), ("For four hundred runs", eq(r"\frac{1}{\sqrt{2 \cdot 400}} = 3.5\,\%", size=52, cap="Statistical error of the standard deviation")), ("Larger differences indicate", note("Larger differences: error in the code", ERR, 27))), gap=0.55)

    def p_ver_5(self, t):
        self.steps(t, (("", label("Rules for projects", CYAN, 28, weight="BOLD")), ("The configuration contains", callout("Densities and time constants with units", CYAN, 28, head="Configuration")), ("The time step is", callout("Variable, read from the clock", AMBER, 28, head="Time step")), ("simulation and filter use", callout("Same function, documented own parameters", OKAY, 28, head="Simulation and filter"))), gap=0.42)

    def p_ver_6(self, t):
        self.steps(t, (("", callout("Usually larger than the noise in the simulation", CYAN, 28, head="Process noise of the filter")), ("It also has to", callout("Errors of the model, for example the moment of inertia", AMBER, 28, head="Also covers")), ("How large it must", callout("Choice and test of the process noise", OKAY, 28, head="Lecture 4"))), gap=0.7)

    def p_ver_7(self, t):
        self.steps(t, (("", callout("Before the filter", CYAN, 28, head="Verification")), ("Divide the step", callout("Divide the step, integrate, check the limits, simulate", AMBER, 28, head="Four tests")), ("Store spectral densities", callout("Densities with units, matrices from the actual step", OKAY, 28, head="Configuration"))), self.KEY, 0.5)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", eq(r"\mathbf F = e^{\mathbf A\,\Delta t}", size=60, color=AMBER)), ("A constant input during", eq(r"\boldsymbol\Gamma = \int_0^{\Delta t} e^{\mathbf A s}\, ds\ \mathbf B", size=56, color=AMBER)), ("The first-order approximation needs", callout("First order: only for short steps", ERR, 28))), gap=0.75)

    def p_recap_2(self, t):
        self.steps(t, (("", eq(r"\mathbf Q_d = \int_0^{\Delta t} e^{\mathbf A s}\ \mathbf G\,\mathbf Q_c\,\mathbf G^T\ e^{\mathbf A^T s}\ ds", size=56, color=AMBER)), ("Van Loan's method", callout("One matrix exponential", CYAN, 29, head="Van Loan's method")), ("Only this covariance", callout("Independent of the step size", OKAY, 29, head="Result"))), gap=0.65)

    def p_recap_3(self, t):
        self.steps(t, (("", label("In the lesson", CYAN, 28, weight="BOLD")), ("the conversion for a", bullet("Conversion for a constant input", size=28)), ("Van Loan's method and", bullet("Van Loan's method, two noise models", size=28)), ("On paper you derive", bullet("On paper: position variance of a double integrator", size=28)), ("the exact discrete form", bullet("On paper: discrete Gauss–Markov process", size=28))), self.WIDE, 0.45)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Is the covariance true?", CYAN, 29, head="Remaining question")), ("The next lecture treats", callout("Tests for the consistency", AMBER, 29, head="Lecture 4")), ("the systematic choice of", callout("Choice of Q and R, smoothing", OKAY, 29))), gap=0.65)
