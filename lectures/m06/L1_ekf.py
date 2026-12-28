"""m06.L1 Extended Kalman filter: the pictures (script: L1_ekf.script.md).

Not shown, because they are exercises of the course: the elements of the Jacobian matrix of distance and direction and the direction of its
rows, an element of the process noise matrix, the bias and the spread of a converted position, and the answers of "Check yourself"."""

from manim import Ellipse

from adcs_academy.lecture_pro import *  # noqa: F403

DT, N, SR, SB = 10.0, 60, 2.0, np.radians(0.1)                                     # s, steps, m, rad
X0 = np.array([-1000.0, 1500.0, 0.0, -5.0])                                        # asteroid relative to the spacecraft, m and m/s
P0 = np.diag([100.0 ** 2, 100.0 ** 2, 0.5 ** 2, 0.5 ** 2])
F = np.eye(4) + np.diag([DT, DT], 2)
TIME = DT / 60 * np.arange(N)                                                      # min
BAND = (3.6176, 4.4014)                                                            # 95 % for the average NEES, 200 runs, 4 states


def _noise(q=1e-7, n=400):
    """Process noise of one step: sum over many short intervals, no formula on purpose."""
    Q, h = np.zeros((4, 4)), DT / n
    for i in range(n):
        A = np.eye(4) + np.diag([DT - (i + .5) * h] * 2, 2)
        Q += A[:, 2:] @ A[:, 2:].T * q * h
    return Q


Q = _noise()


def half_turn(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def measure(x):
    return np.stack([np.hypot(x[..., 0], x[..., 1]), np.arctan2(x[..., 1], x[..., 0])], -1)


def slopes(x, e=1e-2):
    """Jacobian matrix of the measurement by central differences, for all runs."""
    out = np.zeros(x.shape[:-1] + (2, 4))
    for j in range(2):
        d = measure(x + e * np.eye(4)[j]) - measure(x - e * np.eye(4)[j])
        d[..., 1] = half_turn(d[..., 1])
        out[..., j] = d / (2 * e)
    return out


def flyby(m=200, wrap=True, beta=0.0, iters=1, sr=SR, seed=8, steps=N):
    """m simulated flybys: NEES, NIS, error, sigmas, estimate and truth for every step."""
    r = np.random.default_rng(seed)
    x = X0 + r.normal(size=(m, 4)) * np.sqrt(np.diag(P0))
    P, true, R = np.tile(P0, (m, 1, 1)), np.tile(X0, (m, 1)), np.diag([sr ** 2, SB ** 2])
    L, out = np.linalg.cholesky(Q), [[] for _ in range(6)]
    T = lambda A: np.swapaxes(A, -1, -2)                                                          # noqa: E731
    for k in range(steps):
        if k:
            true, x, P = true @ F.T + r.normal(size=(m, 4)) @ L.T, x @ F.T, F @ P @ F.T + Q
        z = measure(true) + r.normal(size=(m, 2)) * [sr, SB]
        z[:, 1] = half_turn(z[:, 1])
        new = x
        for i in range(iters):
            H, nu = slopes(new), z - measure(new)
            if wrap:
                nu[:, 1] = half_turn(nu[:, 1])
            nu = nu - (H @ (x - new)[..., None])[..., 0]
            U = H @ P @ T(H)
            b = beta * (np.sqrt(P[:, 0, 0] + P[:, 1, 1]) > 10)
            S = U * (1 + b)[:, None, None] + R
            if i == 0:
                nis = np.einsum("mi,mi->m", nu, np.linalg.solve(S, nu[..., None])[..., 0])
            K = P @ T(H) @ np.linalg.inv(S)
            new = x + (K @ nu[..., None])[..., 0]
        A = np.eye(4) - K @ H
        x, P = new, A @ P @ T(A) + K @ R @ T(K)
        e = true - x
        for o, v in zip(out, (np.einsum("mi,mi->m", e, np.linalg.solve(P, e[..., None])[..., 0]), nis, e, np.sqrt(np.einsum("mii->mi", P)), x, true)):
            o.append(v)
    return [np.array(o) for o in out]


REF, UNDER, ITER, RAW = flyby(), flyby(beta=.2), flyby(iters=3), flyby(wrap=False)
MEAN = {k: v[0].mean(1) for k, v in (("ref", REF), ("under", UNDER), ("iter", ITER))}
ERRW, ERRG = np.hypot(RAW[2][..., 0], RAW[2][..., 1]), np.hypot(REF[2][..., 0], REF[2][..., 1])
JUMP = ERRW[25:].max(0) > 100
RUN = int(np.argmax(JUMP & (ERRW.max(0) > 2800)))
LOS = X0[:2] / np.hypot(*X0[:2])


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 6   Nonlinear and attitude estimation   |   Lecture 1", CYAN, 24), para("Extended Kalman filter", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Nonlinear models", "motion and sensors", CYAN, -4.6), ("Linearisation", "at the current estimate", AMBER, 0), ("Kalman filter", "prediction and update", OKAY, 4.6))]
        self.show([head])
        t.at("the motion of a satellite", b[0])
        t.at("The extended filter linearises", link(b[0], b[1]), b[1])
        t.at("keeps the structure", link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", callout("Standard method for navigation on board", CYAN, 28, head="Extended Kalman filter")), ("NASA has used it", callout("Gemini, Apollo, Space Shuttle, robotic missions", OKAY, 28, head="In use at NASA")), ("An engineer must know", callout("When is the linearisation valid, how is an invalid one recognised", AMBER, 27, head="Limits"))), gap=0.7)

    def _scene(self, x0=-5.9, y0=1.9):
        """Flyby in the plane: spacecraft at the origin, path of the asteroid at x = -1000 m."""
        S = lambda p: np.array([-1.6 + p[0] / 1000 * 2.9, -.35 + p[1] / 1500 * 2.1, 0])             # noqa: E731
        o = S((0, 0))
        path = Line(S((-1000, 1500)), S((-1000, -1500)), color=FAINT, stroke_width=4)
        craft = VGroup(Rectangle(width=.55, height=.4, color=CYAN, stroke_width=4).move_to(o), label("spacecraft", CYAN, 23).move_to(o + [.9, -.55, 0]))
        return S, o, path, craft

    def p_open_3(self, t):
        S, o, path, craft = self._scene()
        a = S((-1000, 1100))
        led = self.ledger(self.TX, callout("5 m/s", INK, 28, head="Relative speed"), callout("Laser: distance", AMBER, 28), callout("Camera: direction", AMBER, 28), callout("Position and velocity", OKAY, 28, head="Estimate"), gap=0.45)
        self.show([craft])
        t.at("A spacecraft passes it", path, Dot(a, radius=.16, color=INK), label("asteroid", INK, 23).move_to(a + [-.95, 0, 0]), arrow2(a, a + np.array([0, -1.0, 0]), INK, 4), led[0])
        t.at("A laser range finder", arrow2(o, a, AMBER, 4), led[1])
        t.at("a camera together with", led[2])
        t.at("The filter estimates", led[3])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumed", CYAN, 27, weight="BOLD"), bullet("Linear Kalman filter"), bullet("Process noise of a discrete model"), bullet("NEES and NIS"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Your tasks on paper", CYAN, 27, weight="BOLD"), bullet("Partial derivatives of the direction"), bullet("Process noise of the motion model"))
        self.show([a[0], a[1]])
        t.at("the process noise of a", a[2])
        t.at("the test values", a[3])
        t.at("The partial derivatives", b[0], b[1])
        t.at("the process noise of the", b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We start with nonlinear", "with the linearisation", "the equations of the", "the model of the", "Section five treats", "section six the", "the linearisation error and", "the verification of"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("write a nonlinear", bullet("Write a nonlinear model for a filter", size=28)), ("state the equations", bullet("State the equations of the extended Kalman filter", size=28)), ("verify partial derivatives", bullet("Verify partial derivatives numerically", size=28)), ("process angles", bullet("Process angles correctly", size=28)), ("estimate the size", bullet("Estimate the size of the linearisation error", size=28)), ("select a measure", bullet("Select a measure against an overconfident filter", size=28))), self.WIDE, 0.36)

    # -- 1 nonlinear models ---------------------------------------------------------------------------------------------------
    def p_model_1(self, t):
        self.steps(t, (("", eq(r"\mathbf x_{k+1} = \mathbf f(\mathbf x_k) + \mathbf w_k", size=60, color=AMBER, cap="Motion")), ("The function h", eq(r"\mathbf z_k = \mathbf h(\mathbf x_k) + \mathbf v_k", size=60, color=AMBER, cap="Measurement")), ("Now they can be", callout("f and h: differentiable functions instead of matrices", CYAN, 28))), gap=0.75)

    def p_model_2(self, t):
        self.steps(t, (("", label("Nonlinear functions in navigation", CYAN, 28, weight="BOLD")), ("The gravity of the", eq(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r", size=46, cap="Gravity")), ("A distance is", eq(r"r = \sqrt{x^2 + y^2 + z^2}", size=46, cap="Distance")), ("The equations of the attitude", eq(r"\dot{\mathbf q} = \tfrac{1}{2}\,\boldsymbol\Omega(\boldsymbol\omega)\,\mathbf q", size=46, cap="Attitude"))), gap=0.5)

    def p_model_3(self, t):
        x = np.linspace(-3, 3, 90)
        y = np.exp(-x * x / 2)
        u = np.linspace(-.6, 3.4, 90)
        w = np.exp(-((np.log(np.maximum(u + 1.0, 1e-6)) - .35) / .55) ** 2 / 2) / np.maximum(u + 1.0, .3) * 1.3
        c = lambda a, b, ox, sx, col: VGroup(Line([ox - 1.7, -.6, 0], [ox + 1.7, -.6, 0], color=DIM, stroke_width=3), VMobject(color=col, stroke_width=5).set_points_as_corners([[ox + sx * (p - a.mean()), -.6 + 1.9 * q, 0] for p, q in zip(a, b)]))      # noqa: E731
        f = node("nonlinear function", 3.3, 1.2, FAINT, at=(0, .3, 0), size=24)
        self.show([c(x, y, -4.7, .55, CYAN), label("normal distribution", CYAN, 23).move_to([-4.7, -1.1, 0])])
        t.at("If the state has", f, arrow2([-2.9, .3, 0], [-1.7, .3, 0], DIM, 4))
        t.at("the result in general", arrow2([1.7, .3, 0], [2.9, .3, 0], DIM, 4), c(u, w / w.max(), 4.7, .8, ERR), label("no normal distribution", ERR, 23).move_to([4.7, -1.1, 0]))
        t.at("The mean and the", callout("Mean and covariance don't describe it completely", ERR, 28)(12.4).move_to([0, -2.4, 0]))

    def p_model_4(self, t):
        d = np.linspace(-300, 300, 200)
        s = np.random.default_rng(3).normal(size=200000) * 100
        assert round((np.hypot(1800, s) - 1800).mean(), 1) == 2.8
        p = Plot(self.FIG, (-300, 300), (-2, 26), "Position across the line of sight, m", "Increase of the distance, m", [-300, -200, -100, 0, 100, 200, 300], [0, 10, 20])
        led = self.ledger(self.TXT, callout("1800 m", CYAN, 28, head="Distance"), callout("σ = 100 m", AMBER, 28, head="Across the line of sight"), callout("+2.8 m", ERR, 28, head="Mean increase"), gap=0.6)
        self.show([p])
        t.at("The asteroid is", led[0])
        t.at("its position across", p.dots(s[:150][abs(s[:150]) < 290], np.zeros(150)[abs(s[:150]) < 290], AMBER, .035), led[1])
        t.at("Every offset to", Create(p.line(d, np.hypot(1800, d) - 1800, CYAN, 5)))
        t.at("with a mean increase", p.line([-300, 300], [2.8, 2.8], ERR, 4), led[2])

    def p_model_5(self, t):
        self.steps(t, (("", eq(r"E[\,\mathbf f(\mathbf x)\,] \ne \mathbf f(E[\,\mathbf x\,])", size=62, color=AMBER, cap="In general")), ("An exact filter would", callout("Transform the complete distribution in every step", ERR, 28, head="Exact filter")), ("A practical filter", callout("Approximation", OKAY, 28, head="Practical filter"))), gap=0.75)

    def p_model_6(self, t):
        tab = self._table(["", "Linear filter", "Extended filter"], [["Models", "linear", "approximated"], ["Stored", "mean, covariance", "mean, covariance"], ["Convergence", "proven", "not guaranteed"]], align="lll", size=28, dy=.95, width=12.8, colors={}, at=(-6.4, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("keeps only the mean", tab.r[1])
        t.at("The linear filter converges", tab.r[2])
        t.at("with poor initial values", callout("Can diverge with poor initial values", ERR, 28, head="Extended filter")(12.8).move_to([0, -2.5, 0]))

    def p_model_7(self, t):
        self.steps(t, (("", eq(r"\mathbf x_{k+1} = \mathbf f(\mathbf x_k) + \mathbf w_k, \qquad \mathbf z_k = \mathbf h(\mathbf x_k) + \mathbf v_k", size=50, color=AMBER)), ("After a nonlinear", callout("Normal distribution generally not preserved", CYAN, 29)), ("The filter can therefore", callout("The filter is an approximation", ERR, 29))), self.KEY, 0.7)

    # -- 2 linearisation ------------------------------------------------------------------------------------------------------
    def p_lin_1(self, t):
        x = np.linspace(0, 4, 120)
        g = lambda v: .35 + .16 * v ** 2                                                            # noqa: E731
        p = Plot(self.FIG, (0, 4), (-.3, 3), "State", "Function", [], [])
        led = self.ledger(self.TXT, eq(r"\mathbf h(\mathbf x) \approx \mathbf h(\hat{\mathbf x}) + \mathbf H\,(\mathbf x - \hat{\mathbf x})", size=37, color=AMBER, cap="First-order Taylor series"), callout("Jacobian matrix: partial derivatives", CYAN, 27, head="H"), callout("Second and higher order", ERR, 27, head="Neglected"), gap=0.6)
        self.show([p, p.line(x, g(x), CYAN, 5), p.tag("function", 3.0, 2.35, CYAN, side=LEFT)])
        t.at("The function at the", p.dots([2], [g(2)], AMBER, .13), p.line(x, g(2) + .64 * (x - 2), AMBER, 4), p.tag("estimate", 2, .72, AMBER), led[0])
        t.at("This matrix is called", led[1])
        t.at("All terms of second", led[2])

    def p_lin_2(self, t):
        self.steps(t, (("", eq(r"\mathbf F = \frac{\partial \mathbf f}{\partial \mathbf x}\bigg|_{\hat{\mathbf x}^+}, \qquad \mathbf H = \frac{\partial \mathbf h}{\partial \mathbf x}\bigg|_{\hat{\mathbf x}^-}", size=54, color=AMBER, cap="Two Jacobian matrices")), ("Each row belongs", bullet("Row: component of the function", size=28)), ("each column to", bullet("Column: component of the state", size=28)), ("They have the same", callout("Same position in the equations as in the linear filter", OKAY, 28))), gap=0.6)

    def p_lin_3(self, t):
        x = np.linspace(-6.3, .9, 80)
        ref = lambda v: .3 + .10 * (v + 6.3) ** 1.3                                                 # noqa: E731
        real = lambda v: ref(v) - .028 * (v + 6.3) ** 2.1                                            # noqa: E731
        C = lambda f, c, sw=5: VMobject(color=c, stroke_width=sw).set_points_as_corners([[a, f(a), 0] for a in x])      # noqa: E731
        led = self.ledger(self.TX, callout("Current estimate", AMBER, 28, head="Linearisation point"), callout("Inaccurate if the motion differs", ERR, 28, head="Reference trajectory"), callout("Best available information", OKAY, 28, head="Estimate"), gap=0.6)
        pts = VGroup(*[Dot([a, real(a) + .06 * (-1) ** i, 0], radius=.1, color=AMBER) for i, a in enumerate(np.linspace(-5.6, .7, 8))])
        self.show([C(real, CYAN), label("real motion", CYAN, 23).move_to([-1.0, -.9, 0]), pts, led[0]])
        t.at("A reference trajectory", C(ref, ERR, 4), label("reference trajectory", ERR, 23).move_to([-2.2, 1.75, 0]), led[1])
        t.at("The estimate is updated", led[2])

    def p_lin_4(self, t):
        n = [node(s, 3.3, 1.2, c, at=(x, y, 0), size=25) for s, c, x, y in (("Measurements", CYAN, -4.8, 1.3), ("Estimate", AMBER, 0, 1.3), ("Matrices F, H", AMBER, 4.8, 1.3), ("Covariance, gain", ERR, 4.8, -.7))]
        self.show([callout("Covariance and gain calculated before the flight", DIM, 28, head="Linear filter")(9.4).move_to([-2.0, -.75, 0])])
        t.at("In the extended filter", n[0], link(n[0], n[1]), n[1], link(n[1], n[2]), n[2])
        t.at("The gain must be", link(n[2], n[3]), n[3], callout("Calculated on board, different in every flight", AMBER, 28, head="Extended filter")(12.8).move_to([0, -2.45, 0]))

    def p_lin_5(self, t):
        tab = self._table(["Curvature", "Uncertainty of the state", "Linearisation"], [["strong", "small", "good"], ["weak", "small", "good"], ["weak", "large, with a precise sensor", "critical"], ["strong", "large", "poor"]], align="lll", size=28, dy=.9, width=12.8, colors={0: OKAY, 1: OKAY, 2: AMBER, 3: ERR}, at=(-6.4, 2.2))
        self.show([tab.head])
        t.at("Both quantities are", tab.r[1], tab.r[3])
        t.at("A strongly curved", tab.r[0])
        t.at("A weakly curved", tab.r[2])

    def p_lin_6(self, t):
        S = np.array([-6.0, -1.2, 0])
        a = np.array([-.7, -1.2, 0])
        b = a + np.array([0, 2.3, 0])
        led = self.ledger(self.TX, callout("No change", CYAN, 28, head="Linear model"), callout("+2.8 m", ERR, 28, head="Real change"), callout("σ = 2 m", AMBER, 28, head="Noise of the range finder"), gap=0.6)
        self.show([Rectangle(width=.5, height=.4, color=CYAN, stroke_width=4).move_to(S), Line(S + [.25, 0, 0], a, color=CYAN, stroke_width=5), label("1800 m", CYAN, 23).move_to([-3.3, -1.55, 0]), Dot(a, radius=.12, color=CYAN)])
        t.at("For an offset of", arrow2(a, b, AMBER, 5), label("100 m", AMBER, 23).move_to(a + [.65, 1.1, 0]), Dot(b, radius=.12, color=AMBER))
        t.at("the linear model gives", led[0])
        t.at("the real change is", Line(S + [.25, .1, 0], b, color=ERR, stroke_width=5), led[1], label("not to scale", DIM, 20).move_to([-5.6, 2.2, 0]))
        t.at("This error is larger", led[2])

    def p_lin_7(self, t):
        self.steps(t, (("", eq(r"\mathbf h(\mathbf x) \approx \mathbf h(\hat{\mathbf x}) + \mathbf H\,(\mathbf x - \hat{\mathbf x})", size=56, color=AMBER)), ("The Jacobian matrices", callout("F and H: partial derivatives at the current estimate", CYAN, 29)), ("The approximation requires", callout("Small curvature over the range of the uncertainty", ERR, 29))), self.KEY, 0.7)

    # -- 3 equations ----------------------------------------------------------------------------------------------------------
    def p_eqs_1(self, t):
        self.steps(t, (("", eq(r"\hat{\mathbf x}^-_{k+1} = \mathbf f(\hat{\mathbf x}^+_k)", size=66, color=AMBER, cap="Prediction of the state")), ("For an orbit this", callout("Numerical integration of the equations of motion", CYAN, 28, head="Orbit")), ("The linear matrix F", callout("F isn't used for the state", ERR, 28))), gap=0.75)

    def p_eqs_2(self, t):
        self.steps(t, (("", eq(r"\mathbf P^-_{k+1} = \mathbf F_k\,\mathbf P^+_k\,\mathbf F_k^T + \mathbf Q_k", size=64, color=AMBER, cap="Prediction of the covariance")), ("The derivatives are evaluated", callout("At the estimate after the previous measurement", CYAN, 28, head="Derivatives in F")), ("If the step is long", callout("Integrate F along the trajectory", CYAN, 28, head="Long step"))), gap=0.7)

    def p_eqs_3(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\nu = \mathbf z - \mathbf h(\hat{\mathbf x}^-)", size=66, color=AMBER, cap="Innovation")), ("A frequent error in", eq(r"\mathbf z - \mathbf H\,\hat{\mathbf x}^-", size=54, color=ERR, cap="Frequent error")), ("because H describes only", callout("H describes only small changes of the state", CYAN, 28))), gap=0.75)

    def p_eqs_4(self, t):
        self.steps(t, (("", eq(r"\mathbf S = \mathbf H\,\mathbf P^-\,\mathbf H^T + \mathbf R", size=54, cap="H at the predicted state")), ("the gain are calculated", eq(r"\mathbf K = \mathbf P^-\,\mathbf H^T\,\mathbf S^{-1}", size=54)), ("The state is corrected", eq(r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + \mathbf K\,\boldsymbol\nu", size=54, color=AMBER)), ("If f and h are", callout("Linear f and h: linear Kalman filter", OKAY, 28))), gap=0.6)

    def p_eqs_5(self, t):
        self.steps(t, (("", eq(r"\mathbf P^+ = (\mathbf I - \mathbf K\mathbf H)\,\mathbf P^-\,(\mathbf I - \mathbf K\mathbf H)^T + \mathbf K\,\mathbf R\,\mathbf K^T", size=52, color=AMBER, cap="Joseph form")), ("In an extended filter", callout("Covariance approximate, gain not optimal", CYAN, 28, head="Extended filter")), ("The short form may", callout("Risk of negative eigenvalues", ERR, 28, head="Short form"))), gap=0.75)

    def p_eqs_6(self, t):
        x = [-5.6, -3.4, -1.9, 1.0, 3.2, 5.6]
        y = .8
        self.show([Line([-6.4, y, 0], [6.4, y, 0], color=DIM, stroke_width=3), label("time", DIM, 22).move_to([6.3, y - .4, 0])])
        t.at("The motion is given", *[arrow2([a + .12, y + .35, 0], [b - .12, y + .35, 0], CYAN, 5) for a, b in zip(x, x[1:])], label("integration of state and covariance", CYAN, 24).move_to([-.3, y + .9, 0]))
        t.at("The measurements arrive", *[VGroup(Line([a, y - .3, 0], [a, y + .3, 0], color=AMBER, stroke_width=6)) for a in x], label("measurements, not necessarily regular", AMBER, 24).move_to([-.3, y - .8, 0]))
        t.at("The textbooks call", callout("Continuous-discrete extended Kalman filter", OKAY, 28)(12.4).move_to([0, -2.0, 0]))

    def p_eqs_7(self, t):
        tab = self._table(["Quantity", "Uses"], [["Estimate, innovation", "functions f and h"], ["Covariance, gain", "Jacobian matrices F and H"], ["Covariance after the update", "Joseph form"]], align="ll", size=29, dy=1.0, width=12.4, colors={0: AMBER, 1: CYAN, 2: OKAY}, at=(-6.2, 1.8))
        self.show([tab.head, tab.r[0]])
        t.at("The covariance and the", tab.r[1])
        t.at("Everything else remains", tab.r[2])

    # -- 4 flyby --------------------------------------------------------------------------------------------------------------
    def p_fly_1(self, t):
        S, o, path, craft = self._scene()
        a = S((-1000, 1100))
        led = self.ledger(self.TX, callout("Spacecraft, inertial axes", CYAN, 28, head="Coordinate system"), eq(r"\mathbf x = \begin{bmatrix} x \\ y \\ v_x \\ v_y \end{bmatrix}", size=48, color=AMBER, cap="State of the asteroid"), gap=0.6)
        ax = VGroup(arrow2(o, o + np.array([2.2, 0, 0]), DIM, 4), arrow2(o, o + np.array([0, 2.2, 0]), DIM, 4), label("x", DIM, 25).move_to(o + [2.45, 0, 0]), label("y", DIM, 25).move_to(o + [.3, 2.2, 0]))
        self.show([craft])
        t.at("The coordinate system has", ax, led[0])
        t.at("The state has four", path, Dot(a, radius=.16, color=INK), label("asteroid", INK, 23).move_to(a + [-.95, 0, 0]), arrow2(a, a + np.array([0, -1.0, 0]), AMBER, 5), led[1])

    def p_fly_2(self, t):
        d = np.hypot(X0[0], X0[1] - 5 * 60 * TIME)
        assert round(d[0], -2) == 1800 and round(d.min()) == 1000
        p = Plot(self.FIG, (0, 10), (800, 2000), "Time, min", "Distance, m", [0, 2, 4, 6, 8, 10], [1000, 1500, 2000])
        led = self.ledger(self.TXT, callout("1000 m after 5 min", CYAN, 28, head="Smallest distance"), callout("σ = 100 m per axis", AMBER, 28, head="Initial position"), callout("σ = 0.5 m/s per axis", AMBER, 28, head="Initial velocity"), gap=0.6)
        self.show([p, Create(p.line(TIME, d, CYAN, 5))])
        t.at("the smallest distance of", p.dots([5], [1000], CYAN, .13), led[0])
        t.at("The initial position is", led[1])
        t.at("the velocity by half", led[2])

    def p_fly_3(self, t):
        self.steps(t, (("", eq(r"\mathbf x_{k+1} = \mathbf F\,\mathbf x_k + \mathbf w_k", size=60, color=AMBER, cap="Uniform motion, time step 10 s")), ("An asteroid with", callout("Below 1 µm/s² for a diameter of 100 m", CYAN, 28, head="Gravity of the asteroid")), ("The relative acceleration", callout("Even smaller", CYAN, 28, head="Orbits around the Sun"))), gap=0.7)

    def p_fly_4(self, t):
        n = [node(s, 3.8, 1.3, c, sub=u, at=(x, 1.2, 0), size=24) for s, u, c, x in (("Small accelerations", "solar pressure", CYAN, -4.7), ("Spectral density", "white noise", AMBER, 0), ("Matrix Q", "one step of 10 s", OKAY, 4.7))]
        self.show([n[0]])
        t.at("The process noise is", link(n[0], n[1]), n[1])
        t.at("converted into the matrix", link(n[1], n[2]), n[2])
        t.at("Noise that acts on", callout("Noise of the velocity also changes the position in the same step", AMBER, 27)(12.8).move_to([0, -1.2, 0]))
        t.at("The method was described", label("Method: lecture 5.3", DIM, 25).move_to([0, -2.4, 0]))

    def p_fly_5(self, t):
        self.steps(t, (("", eq(r"\mathbf h(\mathbf x) = \begin{bmatrix} \sqrt{x^2 + y^2} \\ \operatorname{atan2}(y, x) \end{bmatrix}\ \begin{matrix} \text{distance} \\ \text{direction} \end{matrix}", size=54, color=AMBER)), ("The range finder has", callout("σ = 2 m", CYAN, 28, head="Range finder")), ("The direction from", callout("σ = 0.1°, or 3 m at 1800 m", CYAN, 28, head="Camera and star tracker"))), gap=0.7)

    def p_fly_6(self, t):
        assert round(np.degrees(np.arctan2(1500, -1000)), 1) == 123.7 and round(np.degrees(np.arctan(1500 / -1000)), 1) == -56.3
        tab = self._table(["Function", "x = −1000 m, y = 1500 m", "Result"], [["atan2(y, x)", "123.7°", "correct"], ["atan(y / x)", "−56.3°", "opposite direction"]], align="lrl", size=28, dy=1.05, width=12.8, colors={0: OKAY, 1: ERR}, at=(-6.4, 2.0))
        self.show([tab.head])
        t.at("It uses both", tab.r[0])
        t.at("The simple arctangent", tab.r[1])
        t.at("it fails if x", callout("Division by zero for x = 0", ERR, 28)(12.8).move_to([0, -1.9, 0]))

    def p_fly_7(self, t):
        s = REF[3][:, 0]
        assert round(REF[3][0, :, :2].mean()) == 3 and round(s[-1, :2].mean(), 1) == .7 and round(1e3 * s[-1, 2:].mean()) == 5
        p = Plot(self.FIG, (0, 10), (-1, 2.2), "Time, min", "σ of the position, m", [0, 2, 4, 6, 8, 10], [-1, 0, 1, 2], logy=True, fy=lambda v: f"{10.0 ** v:g}")
        led = self.ledger(self.TXT, callout("100 m → 3 m", CYAN, 28, head="First measurement"), callout("From the change of the position", AMBER, 28, head="Velocity"), callout("0.7 m, 5 mm/s", OKAY, 28, head="At the end"), gap=0.6)
        self.show([p, p.dots([0], [100], CYAN, .1)])
        t.at("After the first measurement", Create(p.line(np.r_[0, TIME], np.r_[100, np.sqrt((s[:, :2] ** 2).mean(1))], CYAN, 5)), led[0])
        t.at("The velocity isn't", led[1])
        t.at("At the end the", led[2])

    def p_fly_8(self, t):
        self.steps(t, (("", callout("Motion linear, measurement nonlinear", CYAN, 29)), ("Distance and direction together", callout("Distance and direction: position, sequence: velocity", AMBER, 29)), ("Use the arctangent", callout("atan2 for every direction", OKAY, 29))), self.KEY, 0.7)

    # -- 5 Jacobian matrix ----------------------------------------------------------------------------------------------------
    def p_jac_1(self, t):
        m = matrix([[r"\ast", r"\ast", "0", "0"], [r"\ast", r"\ast", "0", "0"]], size=56, name=r"\mathbf H", dx=1.3, dy=1.1).move_to([-3.0, .9, 0])
        led = self.ledger(self.TX, callout("Distance", CYAN, 28, head="Row 1"), callout("Direction", CYAN, 28, head="Row 2"), callout("Zero", DIM, 28, head="Columns of the velocity"), gap=0.5)
        self.show([m])
        t.at("The first row contains", led[0])
        t.at("the second row", led[1])
        t.at("Two columns are", led[2])
        t.at("You derive the other", label("∗  your derivation on paper", AMBER, 26).move_to([-3.0, -1.4, 0]))

    def p_jac_2(self, t):
        tab = self._table(["Method", "Property", "Use"], [["Analytical derivation", "exact, sign errors possible", "flight software"], ["Automatic differentiation", "from the program code", "test"], ["Numerical differences", "need only the function", "test"]], align="lll", size=26, dy=1.05, width=13.0, colors={0: OKAY, 1: CYAN, 2: AMBER}, at=(-6.5, 2.0))
        self.show([tab.head])
        t.at("An analytical derivation", tab.r[0])
        t.at("Automatic differentiation", tab.r[1])
        t.at("numerical differences need", tab.r[2])

    def p_jac_3(self, t):
        self.steps(t, (("", label("Central difference", CYAN, 28, weight="BOLD")), ("The difference of the", eq(r"\frac{\partial \mathbf h}{\partial x_j} \approx \frac{\mathbf h(\mathbf x + \varepsilon\,\mathbf e_j) - \mathbf h(\mathbf x - \varepsilon\,\mathbf e_j)}{2\,\varepsilon}", size=58, color=AMBER)), ("The result is one", callout("One column of the Jacobian matrix", CYAN, 28, head="Result")), ("This is repeated", callout("Repeat for every component of the state", CYAN, 28))), gap=0.6)

    def _steps_error(self):
        """Relative error of the numerical derivative of the distance over the step; reference with a very accurate difference."""
        import mpmath as mp
        mp.mp.dps = 40
        ex = float(mp.diff(lambda v: mp.sqrt(v ** 2 + 1500 ** 2), -1000))
        e = 10.0 ** np.arange(-9, 2.6, .25)
        h = lambda v: np.hypot(v, 1500.0)                                                           # noqa: E731
        c = abs((h(-1000 + e) - h(-1000 - e)) / (2 * e) / ex - 1)
        o = abs((h(-1000 + e) - h(-1000)) / e / ex - 1)
        return e, np.maximum(c, 1e-14), np.maximum(o, 1e-14)

    def p_jac_4(self, t):
        e, c, o = self._steps_error()
        i = int(np.argmin(abs(e - 10)))
        assert .003 < o[i] < .0036 and c[i] < 2e-5
        tab = self._table(["Difference", "Evaluations", "Relative error, step 10 m"], [["one-sided", "1 per component", r"$3 \cdot 10^{-3}$"], ["central", "2 per component", r"$1 \cdot 10^{-5}$"]], align="lll", size=28, dy=1.05, width=12.6, colors={0: ERR, 1: OKAY}, at=(-6.3, 2.0))
        assert round(c[i] * 1e5) == 1
        k = lambda r, *j: VGroup(*[r[q] for q in j])                                               # noqa: E731
        self.show([tab.head, k(tab.r[0], 0, 1), tab.r[0][3:], k(tab.r[1], 0, 1), tab.r[1][3:]])
        t.at("the one-sided difference has", tab.r[0][2])
        t.at("The central difference reaches", tab.r[1][2])

    def p_jac_5(self, t):
        e, c, o = self._steps_error()
        p = Plot((-6.75, 2.2, -3.2, 2.7), (-9, 2.5), (-13, 0), "Step, m", "Relative error of the derivative", [-8, -6, -4, -2, 0, 2], [-12, -9, -6, -3, 0], logx=True, logy=True)
        led = self.ledger((2.7, 6.75, -3.0, 2.3), callout("Curvature", ERR, 27, head="Large step"), callout("Rounding errors", AMBER, 27, head="Small step"), callout("Error ∝ step²", OKAY, 27, head="Central difference"), gap=0.6)
        self.show([p, p.line(e, o, DIM, 4), p.line(e, c, CYAN, 5), p.tag("one-sided", 3e-3, 3e-5, DIM, side=LEFT), p.tag("central", 5.0, 2e-9, CYAN, side=RIGHT)])
        t.at("If the step is large", led[0])
        t.at("If it is very", led[1])
        t.at("For the central difference", led[2])

    def p_jac_6(self, t):
        self.steps(t, (("", callout("Different steps for metres and for quaternion components", CYAN, 28, head="Units")), ("A practical test calculates", callout("Difference decreases over a wide range of steps", OKAY, 28, head="Correct derivative")), ("A wrong sign gives", callout("Error doesn't change with the step", ERR, 28, head="Wrong sign"))), gap=0.65)

    def p_jac_7(self, t):
        self.steps(t, (("", callout("Many random states", CYAN, 28, head="Test points")), ("At special points", callout("Wrong terms can be zero by chance", ERR, 28, head="Special points")), ("It belongs in the", callout("Part of the automatic software tests", OKAY, 28)), ("a filter with a wrong", callout("Often converges, but slowly and with a wrong covariance", ERR, 27, head="Wrong Jacobian matrix"))), gap=0.4)

    def p_jac_8(self, t):
        self.steps(t, (("", callout("Analytical derivation, test with central differences", CYAN, 29)), ("Use several steps", callout("Several steps, suitable units, random states", AMBER, 29)), ("The error must", callout("Error decreases with the square of the step", OKAY, 29))), self.KEY, 0.7)

    # -- 6 angles -------------------------------------------------------------------------------------------------------------
    def p_ang_1(self, t):
        o = np.array([-3.0, -.4, 0])
        c = Circle(radius=1.9, color=FAINT, stroke_width=4).move_to(o)
        led = self.ledger(self.TX, callout("−180° to +180°", CYAN, 28, head="Range of atan2"), callout("Jump by a full turn", ERR, 28, head="At the limit"), callout("Crossed after 5 min", AMBER, 28, head="Flyby"), gap=0.6)
        self.show([c, Dot(o, radius=.08, color=INK), Line(o, o + [2.4, 0, 0], color=DIM, stroke_width=3), label("0°", DIM, 24).move_to(o + [2.75, 0, 0]), led[0]])
        t.at("At this limit the", Line(o, o + [-2.4, 0, 0], color=ERR, stroke_width=5), label("+180°", ERR, 24).move_to(o + [-2.75, .35, 0]), label("−180°", ERR, 24).move_to(o + [-2.75, -.35, 0]), led[1])
        w = lambda a: np.array([1.9 * np.cos(np.radians(a)), 1.9 * np.sin(np.radians(a)), 0])       # noqa: E731
        t.at("the asteroid crosses", Arc(radius=1.9, start_angle=np.radians(140), angle=np.radians(75), arc_center=o, color=AMBER, stroke_width=8), Dot(o + w(215), radius=.12, color=AMBER), led[2])

    def p_ang_2(self, t):
        tab = self._table(["Direction", "Value"], [["Predicted", "+179.99°"], ["Measured", "−179.95°"], ["Simple subtraction", "−359.94°"], ["Real difference", "a fraction of a degree"]], align="lr", size=29, dy=.95, width=12.0, colors={0: CYAN, 1: AMBER, 2: ERR, 3: OKAY}, at=(-6.0, 2.1))
        self.show([tab.head, tab.r[0]])
        t.at("the measured direction just", tab.r[1])
        t.at("The real difference is", tab.r[3])
        t.at("A simple subtraction gives", tab.r[2])

    def p_ang_3(self, t):
        y = ERRW[:, RUN]
        k = int(np.argmax(y > 100))
        assert y[k - 1] < 1.5 and 800 < y[k] < 1100 and 2800 < y.max() < 3000 and RAW[3][25:, RUN, :2].max() < 1
        p = Plot(self.FIG, (0, 10), (0, 3200), "Time, min", "Error of the position, m", [0, 2, 4, 6, 8, 10], [0, 1000, 2000, 3000])
        led = self.ledger(self.TXT, callout("More than 900 m", ERR, 28, head="After one step"), callout("Almost 3 km", ERR, 28, head="Maximum"), callout("Below 1 m", CYAN, 28, head="Calculated σ"), gap=0.6)
        self.show([p])
        t.at("In one step", Create(p.line(TIME, y, ERR, 5)), led[0])
        t.at("the maximum is almost", led[1])
        t.at("The calculated standard", led[2])

    def p_ang_4(self, t):
        self.steps(t, (("", eq(r"\nu_\theta = \theta_{\text{measured}} - \theta_{\text{predicted}}", size=54, cap="First the difference")), ("by adding or subtracting", eq(r"-180^\circ \le \nu_\theta + n \cdot 360^\circ < 180^\circ", size=58, color=AMBER, cap="Then full turns, n integer")), ("It must be applied", callout("Applied to the innovation, not to the angles", OKAY, 28))), gap=0.75)

    def p_ang_5(self, t):
        assert .33 < JUMP.mean() < .45 and ERRG[25:].max() < 4
        self.steps(t, (("", callout("Fault in about 4 of 10 flybys", ERR, 28, head="200 simulations without the correction")), ("In the others", callout("Prediction and measurement on the same side", DIM, 28, head="Other cases")), ("A single successful test", callout("One successful test proves nothing", ERR, 28)), ("The test case has", callout("Cross the limit in both directions", OKAY, 28, head="Test case"))), gap=0.42)

    def p_ang_6(self, t):
        assert RAW[1][:, RUN].max() > 1e7
        self.steps(t, (("", callout("More than 10 000 000 instead of 2", ERR, 28, head="NIS")), ("With the gating", callout("Limits the damage, hides the programming error", AMBER, 28, head="Gating")), ("The same rule applies", callout("Longitudes, right ascensions, all periodic quantities", CYAN, 28, head="Same rule"))), gap=0.65)

    def p_ang_7(self, t):
        self.steps(t, (("", callout("Angles jump at the limit of their range", ERR, 29)), ("Reduce the difference", callout("Difference reduced to ± half a turn before the update", OKAY, 29)), ("Test the filter", callout("Test with trajectories that cross the limit", CYAN, 29))), self.KEY, 0.7)

    # -- 7 linearisation error ------------------------------------------------------------------------------------------------
    def p_err_1(self, t):
        self.steps(t, (("", eq(r"\mathbf h(\mathbf x) = \mathbf h(\hat{\mathbf x}) + \mathbf H\,\mathbf e + \underbrace{\mathbf b(\mathbf e)}_{\text{second order}}", size=54, color=AMBER, cap="Neglected term")), ("The expected value", callout("Systematic error of the update", ERR, 28, head="Effect 1")), ("And the additional scatter", callout("Covariance too small", ERR, 28, head="Effect 2"))), gap=0.65)

    def _arc(self, deg=5.0):
        r = np.random.default_rng(6)
        n = 260
        R, a = 1800 + 12 * r.normal(size=n), np.radians(deg) * r.normal(size=n)
        S = lambda x, y: np.array([-2.6 + (x - 1790) * .045, y * .0066, 0])                         # noqa: E731
        pts = VGroup(*[Dot(S(u * np.cos(v), u * np.sin(v)), radius=.032, color=CYAN) for u, v in zip(R, a) if abs(u * np.sin(v)) < 420])
        el = Ellipse(width=4 * 12 * .045, height=4 * 1800 * np.radians(deg) * .0066, color=AMBER, stroke_width=5).move_to(S(1800, 0))
        return S, pts, el

    def p_err_2(self, t):
        S, pts, el = self._arc()
        led = self.ledger(self.TX, callout("Distance accurate, direction not", CYAN, 27, head="Points"), callout("Linearised, 2 σ", AMBER, 27, head="Ellipse"), callout("Curved arc", ERR, 27, head="Real positions"), gap=0.5)
        self.show([label("line of sight", DIM, 22).move_to([-5.6, -.35, 0]), arrow2([-6.6, 0, 0], [-4.9, 0, 0], DIM, 4)])
        t.at("The position is calculated", pts, led[0])
        t.at("The possible positions", led[2])
        t.at("The linearised covariance", el, led[1], label("scale enlarged along the line of sight", DIM, 20).move_to([-3.0, -3.0, 0]))

    def p_err_3(self, t):
        q, w = np.polynomial.hermite_e.hermegauss(60)
        g = np.array([.2, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5])
        q, v, w = q[:, None], q, np.outer(w, w) / (2 * np.pi)
        y = []
        for d in g:
            u, a = 1800 + 2 * q, np.radians(d) * v
            y.append((w * (((u * np.cos(a) - 1800) / 2) ** 2 + (u * np.sin(a) / (1800 * np.radians(d))) ** 2)).sum())
        assert [round(y[i], 1) for i in (2, 6)] == [2.1, 6.6] and round(y[-1]) == 37
        p = Plot(self.FIG, (0, 5), (0, 40), "σ of the direction, °", "Average NEES, 2 states", [0, 1, 2, 3, 4, 5], [0, 10, 20, 30, 40])
        led = self.ledger(self.TXT, callout("2.1", OKAY, 28, head="1°"), callout("6.6", AMBER, 28, head="3°"), callout("37", ERR, 28, head="5°"), gap=0.6)
        self.show([p, p.line([0, 5], [2, 2], OKAY, 3), p.tag("expected: 2", 4.9, 4.2, OKAY, side=LEFT)])
        t.at("the average NEES is", Create(p.line(g, y, ERR, 5)), led[0])
        t.at("For three degrees", led[1])
        t.at("for five degrees", led[2])

    def p_err_4(self, t):
        c = np.array([-6.2, -1.6, 0])
        R = 4.6
        a = np.linspace(-.12, .62, 50)
        arc = VMobject(color=CYAN, stroke_width=5).set_points_as_corners([c + [R * np.cos(v), R * np.sin(v), 0] for v in a])
        led = self.ledger((.4, 6.75, -3.0, 2.3), eq(r"\Delta \approx \frac{\sigma_\perp^2}{2\,r}", size=62, color=AMBER, cap="Distance between arc and tangent"), callout("Δ small compared with the noise of the precise measurement", OKAY, 27, head="Linearisation acceptable"), gap=0.8)
        b = np.arcsin(2.45 / R)
        q = c + np.array([R * np.cos(b), R * np.sin(b), 0])
        self.show([arc, Line(c + [R, -.5, 0], c + [R, 3.2, 0], color=DIM, stroke_width=4), Line(c, c + [R, 0, 0], color=FAINT, stroke_width=3), Dot(c, radius=.08, color=INK), label("r", INK, 25).move_to(c + [R / 2, -.3, 0]), label("tangent", DIM, 22).move_to(c + [R + .05, 3.45, 0])])
        t.at("It is approximately", Line(c + [R, 0, 0], c + [R, 2.45, 0], color=AMBER, stroke_width=5), Line(q, [c[0] + R, q[1], 0], color=ERR, stroke_width=6), label("Δ", ERR, 27).move_to([(q[0] + c[0] + R) / 2, q[1] + .35, 0]), label("σ⊥", AMBER, 25).move_to(c + [R + .42, 1.2, 0]), led[0])
        t.at("If it is small", led[1])

    def p_err_5(self, t):
        e = flyby(m=8000, steps=1)[2][0, :, :2] @ LOS
        rms = np.sqrt((e ** 2).mean())
        P = np.linalg.inv(np.linalg.inv(P0[:2, :2]) + slopes(X0)[:, :2].T @ np.diag([1 / SR ** 2, 1 / SB ** 2]) @ slopes(X0)[:, :2])
        assert 4.8 < rms < 5.4 and round((LOS @ P @ LOS) ** .5, 1) == 2.0
        self.steps(t, (("", eq(r"\Delta \approx \frac{(100\ \mathrm m)^2}{2 \cdot 1800\ \mathrm m} = 2.8\ \mathrm m \; > \; 2\ \mathrm m", size=54, color=AMBER, cap="Start of the flyby")), ("the filter calculates", callout("2 m", CYAN, 28, head="Calculated σ along the line of sight, after the first update")), ("The real error is", callout("5 m", ERR, 28, head="Real error"))), gap=0.7)

    def p_err_6(self, t):
        n = [node(s, 3.9, 1.25, c, at=(x, y, 0), size=24) for s, c, x, y in (("Large initial uncertainty", CYAN, -4.6, 1.8), ("Precise sensor", CYAN, -4.6, .1), ("Overconfident filter", ERR, .4, .95), ("Slow correction or divergence", ERR, 5.0, .95))]
        n[3] = node("Divergence", 3.0, 1.25, ERR, sub="or slow correction", at=(5.0, .95, 0), size=24)
        self.show([n[2]])
        t.at("It gives too little", link(n[2], n[3]), n[3])
        t.at("This combination of", n[0], n[1], link(n[0], n[2]), link(n[1], n[2]))
        t.at("It was also the", callout("Same problem in the development of the Shuttle navigation", DIM, 28)(12.6).move_to([0, -2.0, 0]))

    def p_err_7(self, t):
        a = [flyby(m=4000, sr=s, steps=1)[0][0].mean() for s in (.5, 2.0)]
        assert 90 < a[0] < 110 and 12 < a[1] < 14
        tab = self._table(["σ of the range finder", "Average NEES after the first update"], [["2 m", "13"], ["0.5 m", "about 100"], ["Expected value", "4"]], align="lr", size=29, dy=.95, width=12.4, colors={0: AMBER, 1: ERR, 2: OKAY}, at=(-6.2, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("If the range finder", tab.r[1])
        t.at("with an expected value", tab.r[2])
        t.at("A better sensor doesn't", callout("Model and initial uncertainty must match the sensor", CYAN, 27)(12.4).move_to([0, -2.4, 0]))

    def p_err_8(self, t):
        self.steps(t, (("", callout("Second-order terms: systematic error, covariance too small", ERR, 28)), ("Compare the square", eq(r"\frac{\sigma_\perp^2}{2\,r} \ \text{ compared with } \ \sigma_{\text{sensor}}", size=52, color=AMBER)), ("Large initial uncertainty", callout("Critical: large initial uncertainty and precise sensor", CYAN, 28))), self.KEY, 0.6)

    # -- 8 verification -------------------------------------------------------------------------------------------------------
    def _nees(self, hi=16):
        p = Plot(self.FIG, (0, 10), (0, hi), "Time, min", "Average NEES, 200 flybys", [0, 2, 4, 6, 8, 10], [0, 4, 8, 12, 16])
        a, b = p.at(0, BAND[0]), p.at(10, BAND[1])
        return p, Rectangle(width=b[0] - a[0], height=b[1] - a[1], color=OKAY, stroke_width=1.5, fill_color=OKAY, fill_opacity=.18).move_to((np.array(a) + np.array(b)) / 2)

    def p_ver_1(self, t):
        y = MEAN["ref"]
        ok = (y > BAND[0]) & (y < BAND[1])
        assert round(y[0]) == 13 and 4 < TIME[int(np.argmax(ok))] < 6 and ok[24:].mean() > .75
        p, band = self._nees()
        led = self.ledger(self.TXT, callout("3.6 to 4.4", OKAY, 28, head="95 % limits, 4 states"), callout("13", ERR, 28, head="After the first update"), callout("After about 5 min", OKAY, 28, head="Within the limits"), gap=0.6)
        self.show([p])
        t.at("the average NEES has", band, led[0])
        t.at("The simulated value starts", Create(p.line(TIME, y, ERR, 5)), led[1])
        t.at("needs about five minutes", led[2])

    def p_ver_2(self, t):
        self.steps(t, (("", callout("Reduces the weight of the measurement at the start", CYAN, 28, head="Underweighting")), ("A fraction of H", eq(r"\mathbf S = (1 + \beta)\,\mathbf H\,\mathbf P^-\,\mathbf H^T + \mathbf R", size=58, color=AMBER, cap="Covariance of the innovation")), ("For the Space Shuttle", callout("β = 0.2 above an uncertainty of 1000 m", DIM, 28, head="Space Shuttle"))), gap=0.65)

    def p_ver_3(self, t):
        y = MEAN["under"]
        s = np.sqrt((UNDER[3][0, :, :2] ** 2).mean())
        assert abs(y[0] - 4.1) < .35 and round(s) == 17 and abs(y[1:].mean() - 4) < .3
        p, band = self._nees()
        led = self.ledger(self.TXT, callout("4.1 instead of 13", OKAY, 28, head="After the first update"), callout("Slower start", AMBER, 28, head="Price"), callout("17 m instead of 3 m", AMBER, 28, head="Calculated σ, first update"), gap=0.6)
        self.show([p, band, p.line(TIME, MEAN["ref"], ERR, 3), p.tag("without", 1.1, 10.5, ERR)])
        t.at("The average NEES after", Create(p.line(TIME, y, CYAN, 5)), led[0])
        t.at("The price is a", led[1])
        t.at("After the first measurement, the", led[2])

    def p_ver_4(self, t):
        n = [node(s, 3.7, 1.25, c, sub=u, at=(x, 1.1, 0), size=24) for s, u, c, x in (("Linearise", "h and H at the estimate", CYAN, -4.7), ("Update", "from the original prediction", AMBER, 0), ("New estimate", "better linearisation point", OKAY, 4.7))]
        self.show([n[0], link(n[0], n[1]), n[1], link(n[1], n[2]), n[2]])
        t.at("so the measurement is", link(n[2], n[0], "repeat", via=[(4.7, -.6), (-4.7, -.6)], side=UP, size=22))
        t.at("It is the same", callout("Same principle as nonlinear least squares", DIM, 28)(12.6).move_to([0, -1.6, 0]))
        t.at("This version is", callout("Iterated extended Kalman filter", OKAY, 28)(12.6).move_to([0, -2.65, 0]))

    def p_ver_5(self, t):
        y = MEAN["iter"]
        e = np.sqrt((ITER[2][0, :, :2] ** 2).mean())
        assert abs(y[0] - 4) < .35 and e < 3.2
        tab = self._table(["After the first update", "Calculated σ", "Real error", "NEES"], [["Extended filter", "3 m", "6 m", "13"], ["Underweighting", "17 m", "17 m", "4.1"], ["Iterated, 3 iterations", "3 m", "3 m", "4"]], align="lrrr", size=28, dy=.95, width=12.8, colors={0: ERR, 1: AMBER, 2: OKAY}, at=(-6.4, 2.1))
        ONE = [flyby(m=8000, steps=1, **k) for k in ({}, {"beta": .2}, {"iters": 3})]
        rm = [np.sqrt((v[2][0, :, :2] ** 2).mean()) for v in ONE]
        sg = [np.sqrt((v[3][0, :, :2] ** 2).mean()) for v in ONE]
        assert [round(v) for v in rm] == [6, 17, 3] and [round(v) for v in sg] == [3, 17, 3], (rm, sg)
        self.show([tab.head, tab.r[0], tab.r[1]])
        t.at("With three iterations", tab.r[2])
        t.at("It doesn't help if", callout("No help if the prediction is the nonlinear part", ERR, 28)(12.8).move_to([0, -2.3, 0]))

    def p_ver_6(self, t):
        self.steps(t, (("", label("Without a new algorithm", CYAN, 28, weight="BOLD")), ("The filter can be", bullet("Initial position calculated from the first measurements", size=28)), ("The accurate sensor", bullet("Accurate sensor switched on later", size=28)), ("the state can be", bullet("Coordinates in which the measurement is linear", size=28)), ("Lecture five of", callout("Filter without Jacobian matrices", OKAY, 28, head="Lecture 6.5"))), gap=0.55)

    def p_ver_7(self, t):
        self.steps(t, (("", callout("Monitoring of the innovations", CYAN, 28, head="Flight")), ("Their calculated covariance", callout("Only approximately valid, small deviations are normal", AMBER, 28, head="Calculated covariance")), ("According to NASA", callout("No failure of a mission attributed to an extended Kalman filter", OKAY, 27, head="NASA"))), gap=0.65)

    def p_ver_8(self, t):
        self.steps(t, (("", callout("Average NEES with the largest initial uncertainty", CYAN, 29)), ("Underweighting and iterated", callout("Underweighting, iterated update", AMBER, 29)), ("A good initial", callout("Good initial estimate", OKAY, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("f and h for the estimate, F and H for covariance and gain", CYAN, 28)), ("The linearisation point", callout("Linearised at the current estimate", AMBER, 28)), ("The covariance therefore", callout("Covariance depends on the measurements, no guarantee of convergence", ERR, 27))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", label("Implementation", CYAN, 28, weight="BOLD")), ("Jacobian matrices are", bullet("Jacobian matrices tested with central differences", size=28)), ("Differences between angles", bullet("Angle differences reduced to half a turn", size=28)), ("the linearisation error is", bullet("Linearisation error compared with the sensor noise", size=28))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", label("Your work in the lesson", CYAN, 28, weight="BOLD")), ("you build an extended", bullet("Extended filter for distance and direction", size=28)), ("You derive the", bullet("Jacobian matrix and process noise on paper", size=28)), ("test the derivatives", bullet("Numerical test of the derivatives", size=28)), ("check the finished", bullet("NEES over many runs", size=28))), gap=0.6)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Sensors of attitude determination", CYAN, 28, head="Next: lecture 6.2")), ("the measurement models", bullet("Sun sensor, magnetometer, star tracker, gyro", size=28)), ("their typical errors", bullet("Typical errors", size=28)), ("the method that determines", bullet("Noise parameters of a gyro from a recording", size=28))), gap=0.6)
