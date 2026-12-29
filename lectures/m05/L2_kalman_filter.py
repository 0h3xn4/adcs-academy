"""m05.L2 Recursive least squares and the Kalman filter: the pictures (script: L2_kalman_filter.script.md).

Not shown, because they are exercises of the course: a formula or a number for the Kalman gain, the covariance for an arbitrary gain (Joseph
form), the updated error in terms of the old one, the process noise matrix of a constant velocity model, and the answers of "Check
yourself"."""

from adcs_academy.lecture_pro import *  # noqa: F403

DT, SV, SR = 10.0, 0.005, 1.0                                                      # s, m/s per step, m
F = np.array([[1, DT], [0, 1]])
Q = np.diag([0, SV ** 2])
H = np.array([[1.0, 0.0]])
X0, P0 = np.array([200.0, -0.10]), np.diag([25.0, 0.05 ** 2])
LEAK = -5e-4                                                                       # m/s^2, not known to the filter
TIME = DT * np.arange(1, 61)


def update(x, P, z, a=1.0):
    """One measurement of the distance; a scales the gain. Returns innovation, its variance, estimate, true and short covariance."""
    S = P[0, 0] + SR ** 2
    k = a * P[:, 0] / S
    A = np.eye(2) - np.outer(k, H[0])
    return z - x[0], S, x + k * (z - x[0]), A @ P @ A.T + np.outer(k, k) * SR ** 2, A @ P


def run(leak=0.0, Q=Q, n=60, seed=2):
    """Simulated approach and filter: arrays of truth, measurement, prediction, sigmas and innovations."""
    r = np.random.default_rng(seed)
    true, x, P, out = np.array([203.0, -0.13]), X0, P0, []
    for _ in range(n):
        true = F @ true + np.array([DT ** 2 / 2, DT]) * leak + np.array([0, SV * r.normal()])
        z = true[0] + r.normal()
        xm, Pm = F @ x, F @ P @ F.T + Q
        nu, S, x, P, _ = update(xm, Pm, z)
        out.append([*true, z, nu / np.sqrt(S), *x, *np.sqrt(np.diag(P)), np.sqrt(Pm[0, 0]), *xm])
    return np.array(out), P


A, PE = run()
B, _ = run(LEAK)
E, EB = A[:, 4:6] - A[:, 0:2], B[:, 4:6] - B[:, 0:2]
SD = A[:, 6:8]


def rho(v):
    return (v[1:] * v[:-1]).sum() / (v * v).sum()


XM, PM = F @ X0, F @ P0 @ F.T + Q
FIRST = update(XM, PM, 201.0)
assert np.allclose(XM, [199, -.1]) and round(PM[0, 0], 2) == 25.25 and round(PM[0, 1], 3) == .025
assert abs(FIRST[0] - 2) < 1e-9 and round(FIRST[1] ** .5, 1) == 5.1 and round(FIRST[2][0], 1) == 200.9 and round(FIRST[3][0, 0] ** .5, 2) == .98
assert round(1e3 * (FIRST[2][1] - XM[1])) == 2 and round(FIRST[3][1, 1] ** .5, 3) == .05
assert round(SD[-1, 0], 2) == .52 and round(A[-1, 8], 2) == .61 and [round(100 * SD[k, 1], 1) for k in (3, 19)] == [3.4, 1.3]
assert (abs(E[:, 0]) < 2 * SD[:, 0]).sum() == 59 and (abs(A[:, 3]) < 2).sum() == 56 and round(rho(A[:, 3]), 2) == .08
assert round(100 * EB[20:, 1].mean(), 1) == 2.7 and round(B[:, 3].mean(), 1) == -.8 and round(rho(B[:, 3]), 2) == .43 and np.allclose(B[:, 6:9], A[:, 6:9])


def coast(n=60):
    P, out = PE, []
    for _ in range(n):
        P = F @ P @ F.T + Q
        out.append(P[0, 0] ** .5)
    return np.array(out)


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    def _cycle(self, hot=None):
        n = [node(s, 3.3, 1.35, c if hot in (None, i) else FAINT, sub=u, at=(x, 1.1, 0), size=26) for i, (s, u, c, x) in enumerate((("Prediction", "model F, Q", CYAN, -2.3), ("Update", "measurement z, H, R", AMBER, 2.9)))]
        back = link(n[1], n[0], "next time step", via=[(2.9, -.6), (-2.3, -.6)], side=UP, size=22)
        return n, link(n[0], n[1]), back

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 5   Estimation: least squares and the Kalman filter   |   Lecture 2", CYAN, 24), para("Recursive least squares and the Kalman filter", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.5, 1.3, c, at=(x, -.9, 0), size=25) for s, c, x in (("Individual measurements", CYAN, -4.8), ("Kalman filter", AMBER, -.2), ("State and covariance", OKAY, 4.4))]
        self.show([head])
        t.at("It estimates quantities", b[1])
        t.at("from measurements that", b[0], link(b[0], b[1]))
        t.at("because the control needs", b[2], link(b[1], b[2]))

    def p_open_2(self, t):
        b = [node(s, 3.0, 1.4, c, sub=u, at=(x, .9, 0), size=23) for s, u, c, x in (("Least squares", "lecture 1", DIM, -4.8), ("Recursive least squares", "constant unknowns", CYAN, -.1), ("Kalman filter", "varying state", AMBER, 4.6))]
        self.show([b[0], callout("Two restrictions: constant unknowns, complete set of measurements", DIM, 27)(12.6).move_to([0, -1.6, 0])])
        t.at("so we first make", link(b[0], b[1], "recursive", side=UP, size=20), b[1])
        t.at("Then we add a", link(b[1], b[2], "+ model", side=UP, size=20), b[2])

    def p_open_3(self, t):
        y = .9
        sat = Rectangle(width=.8, height=.8, color=CYAN, stroke_width=4).move_to([-5.6, y, 0])
        tgt = Rectangle(width=.8, height=.8, color=AMBER, stroke_width=4).move_to([.6, y, 0])
        led = self.ledger(self.TX, callout("200 m, 0.1 m/s", CYAN, 28, head="Start"), callout("Every 10 s, σ = 1 m", AMBER, 28, head="Range finder"), callout("Distance and velocity", OKAY, 28, head="State"), gap=0.6)
        self.show([sat, tgt, label("servicing satellite", CYAN, 23).move_to([-5.3, y - .8, 0]), label("target", AMBER, 23).move_to([.6, y - .8, 0])])
        t.at("Two hundred metres remain", arrow2([-5.1, y, 0], [.1, y, 0], INK, 4), led[0])
        t.at("A range finder", led[1])
        t.at("The filter has to", led[2])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumed", CYAN, 27, weight="BOLD"), bullet("Covariance of a linear transformation"), bullet("Weighted least squares"), bullet("Matrices of the model"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Your tasks on paper", CYAN, 27, weight="BOLD"), bullet("Optimal gain"), bullet("Covariance for an arbitrary gain"))
        self.show([a[0], a[1], a[2]])
        t.at("The matrices of the", a[3])
        t.at("The derivation of the", b[0], b[1])
        t.at("the covariance for an", b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We start with recursive", "the model of the system", "Then follow the prediction", "the correction with", "the optimal gain", "Section six shows", "the numerical form", "the verification of"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("derive recursive least", bullet("Derive recursive least squares", size=28)), ("state the model", bullet("State the model and the assumptions of the filter", size=28)), ("explain prediction and", bullet("Explain prediction and update with their covariances", size=28)), ("interpret the results", bullet("Interpret the results of a filter", size=28)), ("select a robust", bullet("Select a robust covariance update", size=28)), ("verify an implementation", bullet("Verify an implementation", size=28))), self.WIDE, 0.36)

    # -- 1 recursive least squares --------------------------------------------------------------------------------------------
    def p_rls_1(self, t):
        self.steps(t, (("", label("Batch solution", CYAN, 28, weight="BOLD")), ("With one measurement", callout("86 400 rows of H per day with one measurement per second", AMBER, 28)), ("The memory and the", callout("Memory and calculation time increase with every measurement", ERR, 28)), ("An on-board computer", callout("Constant memory, constant calculation time per step", OKAY, 28, head="Requirement on board"))), gap=0.6)

    def p_rls_2(self, t):
        b = [node(s, 3.6, 1.3, c, sub=u, at=(x, y, 0), size=25) for s, u, c, x, y in (("Previous estimate", "covariance P⁻", CYAN, -4.6, 1.5), ("New measurement", "covariance R", AMBER, -4.6, -.5), ("Small least squares problem", None, FAINT, .2, .5), ("New estimate", "covariance P⁺", OKAY, 4.8, .5))]
        self.show([b[0]])
        t.at("Together with the new", b[1], link(b[0], b[2]), link(b[1], b[2]), b[2])
        t.at("The previous estimate contains", link(b[2], b[3]), b[3], callout("The old data aren't needed any more", OKAY, 28)(12.4).move_to([0, -2.4, 0]))

    def p_rls_3(self, t):
        tab = self._table(["", "Matrix", "Covariance", "Information"], [["Previous estimate", r"$\mathbf I$", r"$\mathbf P^-$", r"$(\mathbf P^-)^{-1}$"], ["New measurement", r"$\mathbf H$", r"$\mathbf R$", r"$\mathbf H^T \mathbf R^{-1} \mathbf H$"]], align="lccc", size=28, dy=.95, width=12.6, colors={0: CYAN, 1: AMBER}, at=(-6.3, 2.2))
        self.show([tab.head])
        t.at("The first has the", tab.r[0])
        t.at("The second has the", tab.r[1])
        t.at("The new information matrix", MathTex(r"(\mathbf P^+)^{-1} = (\mathbf P^-)^{-1} + \mathbf H^T \mathbf R^{-1} \mathbf H", font_size=58, color=OKAY).move_to([0, -1.5, 0]))
        t.at("The superscripts", label("−  before the measurement        +  after the measurement", DIM, 25).move_to([0, -2.7, 0]))

    def p_rls_4(self, t):
        self.steps(t, (("", eq(r"(\mathbf P^+)^{-1} = (\mathbf P^-)^{-1} + \mathbf H^T \mathbf R^{-1} \mathbf H", size=48)), ("The information matrix times", eq(r"(\mathbf P^+)^{-1}\,\hat{\mathbf x}^+ = (\mathbf P^-)^{-1}\,\hat{\mathbf x}^- + \mathbf H^T \mathbf R^{-1}\, \mathbf z", size=54, color=AMBER)), ("Each contribution has", callout("Weight: inverse of its own covariance", CYAN, 28)), ("This is the information", callout("Inverse with the size of the state, n × n", ERR, 28, head="Information form"))), gap=0.6)

    def p_rls_5(self, t):
        tab = self._table(["Form", "Inverse", "15 states, 1 distance"], [["Information form", "n × n", "15 × 15"], ["Covariance form", "m × m", "1 division"]], align="lcr", size=29, dy=1.05, width=12.0, colors={0: DIM, 1: OKAY}, at=(-6.0, 2.0))
        self.show([tab.head, tab.r[0]])
        t.at("In this form", tab.r[1])
        t.at("This is the reason", callout("Covariance form", OKAY, 29, head="Usual in on-board software")(12.0).move_to([0, -1.9, 0]))

    def p_rls_6(self, t):
        self.steps(t, (("", callout("Rearrangements of the batch solution", CYAN, 28, head="Both forms")), ("No information is lost", callout("No loss of information, no approximation", CYAN, 28)), ("the recursive result is", eq(r"\hat{\mathbf x}_{\text{recursive}} = \hat{\mathbf x}_{\text{batch}}", size=56, color=AMBER, cap="After the last measurement")), ("We will use this", callout("Test for the software, section 8", OKAY, 28))), gap=0.6)

    def p_rls_7(self, t):
        self.steps(t, (("", callout("The previous estimate is a measurement", CYAN, 30)), ("The information of the", eq(r"(\mathbf P^+)^{-1} = (\mathbf P^-)^{-1} + \mathbf H^T \mathbf R^{-1} \mathbf H", size=56, color=AMBER)), ("The covariance form", callout("Covariance form: inverse with the size of the measurement", OKAY, 29))), self.KEY, 0.7)

    # -- 2 state-space model --------------------------------------------------------------------------------------------------
    def p_model_1(self, t):
        self.steps(t, (("", callout("Everything that is necessary to predict the future", CYAN, 28, head="State vector")), ("For the approach these", eq(r"\mathbf x = \begin{bmatrix} d \\ v \end{bmatrix}\ \begin{matrix} \text{distance} \\ \text{velocity} \end{matrix}", size=52, color=AMBER)), ("If the state is", callout("The past contains no further information about the future", OKAY, 28, head="Markov property"))), gap=0.7)

    def p_model_2(self, t):
        self.steps(t, (("", eq(r"\mathbf x_{k+1} = \mathbf F\,\mathbf x_k + \mathbf w_k", size=62, color=AMBER, cap="From one time step to the next")), ("In our example the", eq(r"\begin{bmatrix} d_{k+1} \\ v_{k+1} \end{bmatrix} = \begin{bmatrix} 1 & 10\,\mathrm{s} \\ 0 & 1 \end{bmatrix} \begin{bmatrix} d_k \\ v_k \end{bmatrix} + \mathbf w_k", size=50, cap="Approach, time step 10 s")), ("The velocity remains", note("The velocity changes only by the process noise.", DIM, 27))), gap=0.65)

    def p_model_3(self, t):
        self.steps(t, (("", callout("Everything that the model doesn't contain", CYAN, 28, head="Process noise w, covariance Q")), ("For a satellite these", callout("Thrusters, atmospheric density, gravity model", AMBER, 28, head="Sources")), ("In the example, unknown", eq(r"\mathbf Q = \begin{bmatrix} 0 & 0 \\ 0 & (0.005\ \mathrm{m/s})^2 \end{bmatrix}", size=50, color=INK, cap="Approach: velocity, 5 mm/s per step"))), gap=0.65)

    def p_model_4(self, t):
        self.steps(t, (("", eq(r"\mathbf z_k = \mathbf H\,\mathbf x_k + \mathbf v_k", size=62, color=AMBER)), ("For the range finder", eq(r"\mathbf H = [\,1\ \ \ 0\,], \qquad \mathbf R = (1\ \mathrm{m})^2", size=52, cap="Range finder")), ("The filter obtains no", callout("No direct information about the velocity", ERR, 28))), gap=0.75)

    def p_model_5(self, t):
        self.steps(t, (("", label("Assumptions for w and v", CYAN, 28, weight="BOLD")), ("have a mean of", bullet("Mean of zero", size=28)), ("They are white", bullet("White: no correlation in time", size=28)), ("They aren't correlated with each", bullet("No correlation between w and v", size=28)), ("the error of the", bullet("No correlation with the error of the initial state", size=28)), ("normal distributions are added", callout("Normal distribution", AMBER, 27, head="For probabilities"))), gap=0.42)

    def p_model_6(self, t):
        self.steps(t, (("", label("Real sensors", CYAN, 28, weight="BOLD")), ("A star tracker has", callout("Errors change slowly over the field of view", ERR, 28, head="Star tracker")), ("a magnetometer has errors", callout("Errors with the orbital period", ERR, 28, head="Magnetometer")), ("They must be included", callout("Additional states or tuning", OKAY, 28, head="Consequence"))), gap=0.5)

    def p_model_7(self, t):
        self.steps(t, (("", eq(r"\mathbf x_{k+1} = \mathbf F\,\mathbf x_k + \mathbf w_k, \qquad \mathbf w_k \sim N(\mathbf 0, \mathbf Q)", size=50, color=AMBER)), ("the measurement matrix H", eq(r"\mathbf z_k = \mathbf H\,\mathbf x_k + \mathbf v_k, \qquad \mathbf v_k \sim N(\mathbf 0, \mathbf R)", size=50, color=AMBER)), ("The noises are assumed", callout("Zero mean, white, not correlated", CYAN, 29))), self.KEY, 0.75)

    # -- 3 prediction ---------------------------------------------------------------------------------------------------------
    def p_pred_1(self, t):
        n, a, b = self._cycle()
        self.show([n[0], a, n[1], b])
        t.at("The best prediction of", MathTex(r"\hat{\mathbf x}^-_{k+1} = \mathbf F\,\hat{\mathbf x}^+_k", font_size=62, color=CYAN).move_to([0, -1.65, 0]))
        t.at("The process noise doesn't", label("no process noise: its mean value is zero", DIM, 26).move_to([0, -2.75, 0]))

    def p_pred_2(self, t):
        self.steps(t, (("", eq(r"\mathbf P_y = \mathbf A\,\mathbf P\,\mathbf A^T", size=44, color=DIM, cap="Lecture 1")), ("The error of the previous", eq(r"\mathbf F\,\mathbf P^+_k\,\mathbf F^T", size=54, color=CYAN, cap="Error of the previous estimate")), ("The process noise is", eq(r"\mathbf P^-_{k+1} = \mathbf F\,\mathbf P^+_k\,\mathbf F^T + \mathbf Q", size=66, color=AMBER, cap="Prediction of the covariance"))), gap=0.7)

    def p_pred_3(self, t):
        tab = self._table(["", "Start", "After 10 s"], [["Distance", "200 m", "199 m"], ["Variance of the distance", r"$25\ \mathrm{m^2}$", r"$25.25\ \mathrm{m^2}$"], ["Velocity", "−0.10 m/s", "−0.10 m/s"], ["Standard deviation", "0.050 m/s", "0.050 m/s"]], align="lrr", size=29, dy=.95, width=12.0, colors={}, at=(-6.0, 1.9))
        k = lambda r, *j: VGroup(*[r[i] for i in j])                                               # noqa: E731
        self.show([k(tab.head, 0, 1), tab.head[3:], *[k(r, 0, 1) for r in tab.r], *[r[3:] for r in tab.r]])
        t.at("the predicted distance", tab.head[2], tab.r[0][2].set_color(CYAN), tab.r[2][2].set_color(CYAN))
        t.at("The variance of the", tab.r[1][2].set_color(AMBER), tab.r[3][2].set_color(AMBER))

    def _cloud(self, P, c, k, color):
        w, V = np.linalg.eigh(np.diag(k) @ P @ np.diag(k))
        a = np.linspace(0, 2 * PI, 90)
        q = 2 * (V @ (np.sqrt(w)[:, None] * np.array([np.cos(a), np.sin(a)]))).T + c
        return Polygon(*[[*p, 0] for p in q], color=color, stroke_width=5, fill_color=color, fill_opacity=.12)

    def p_pred_4(self, t):
        # sketch with a long prediction: the correlation of one step (0.10) isn't visible
        a = np.diag([.3, 1.0])
        G = np.array([[1, 1.0], [0, 1]])
        c = [np.array([-4.9, .1]), np.array([-1.2, .1])]
        ax = lambda p: VGroup(Line([p[0] - 1.7, p[1], 0], [p[0] + 1.7, p[1], 0], color=FAINT, stroke_width=2), Line([p[0], p[1] - 1.9, 0], [p[0], p[1] + 1.9, 0], color=FAINT, stroke_width=2))      # noqa: E731
        led = self.ledger(self.TX, callout("Not correlated", CYAN, 27, head="Before"), callout("Faster also means farther", AMBER, 27, head="After"), callout("From a measured to an unmeasured quantity", OKAY, 27, head="Relation"), gap=0.6)
        s = np.array([.75, .75])
        self.show([ax(c[0]), self._cloud(a, c[0], s, CYAN), label("velocity error", DIM, 21).move_to([-4.9, 2.25, 0]), label("distance error", DIM, 21).move_to([-3.95, -1.75, 0]), label("before", CYAN, 23).move_to([-4.9, -2.3, 0]), led[0]])
        t.at("If the true velocity", ax(c[1]), self._cloud(G @ a @ G.T, c[1], s * .95, AMBER), label("after, principle", AMBER, 23).move_to([-1.2, -2.3, 0]), led[1])
        t.at("The prediction has created", led[2])

    def p_pred_5(self, t):
        y = coast()
        assert [round(v, 1) for v in (y[0], y[29], y[59])] == [.6, 6.2, 15.4]
        p = Plot(self.FIG, (0, 10), (0, 18), "Time without measurements, min", "σ of the distance, m", [0, 2, 4, 6, 8, 10], [0, 5, 10, 15])
        x = np.r_[0, np.arange(1, 61) / 6]
        led = self.ledger(self.TXT, callout("0.6 m", CYAN, 30, head="After 10 s"), callout("6 m", AMBER, 30, head="After 5 min"), callout("15 m", ERR, 30, head="After 10 min"), gap=0.6)
        self.show([p, Create(p.line(x, np.r_[PE[0, 0] ** .5, y], AMBER, 5))])
        t.at("The standard deviation is", p.dots([1 / 6], [y[0]], CYAN, .1), led[0])
        t.at("six metres after", p.dots([5], [y[29]], AMBER, .1), led[1])
        t.at("fifteen metres after", p.dots([10], [y[59]], ERR, .1), led[2])

    def p_pred_6(self, t):
        self.steps(t, (("", eq(r"\hat{\mathbf x}^-_{k+1} = \mathbf F\,\hat{\mathbf x}^+_k", size=60, color=AMBER)), ("transforms the covariance", eq(r"\mathbf P^-_{k+1} = \mathbf F\,\mathbf P^+_k\,\mathbf F^T + \mathbf Q", size=60, color=AMBER)), ("The uncertainty of the", callout("Uncertainty increases, distance and velocity correlated", CYAN, 29))), self.KEY, 0.75)

    # -- 4 update -------------------------------------------------------------------------------------------------------------
    def p_upd_1(self, t):
        self.steps(t, (("", eq(r"\mathbf H\,\hat{\mathbf x}^-", size=52, cap="Expected measurement")), ("The difference between", eq(r"\boldsymbol\nu = \mathbf z - \mathbf H\,\hat{\mathbf x}^-", size=64, color=AMBER, cap="Innovation")), ("In the example", eq(r"\nu = 201\ \mathrm m - 199\ \mathrm m = 2\ \mathrm m", size=50, color=CYAN))), gap=0.75)

    def p_upd_2(self, t):
        self.steps(t, (("", callout("2 m", CYAN, 30, head="Innovation")), ("It is H P H", eq(r"\mathbf S = \mathbf H\,\mathbf P^-\,\mathbf H^T + \mathbf R", size=62, color=AMBER, cap="Covariance of the innovation")), ("In the example", eq(r"\sqrt{S} = \sqrt{25.25 + 1}\ \mathrm m = 5.1\ \mathrm m", size=50)), ("The innovation is well", callout("Within the expected range", OKAY, 28))), gap=0.55)

    def p_upd_3(self, t):
        q = MathTex(r"\hat{\mathbf x}^+", "=", r"\hat{\mathbf x}^-", "+", r"\mathbf K", r"\boldsymbol\nu", font_size=80).move_to([0, 1.4, 0])
        self.show([q])
        t.at("This part is determined", q[4].animate.set_color(AMBER), callout("n rows for the states, m columns for the measurements", AMBER, 28, head="Gain matrix K")(12.2).move_to([0, -.5, 0]))
        t.at("The unmeasured velocity", callout("Corrected through the correlation with the distance", OKAY, 28, head="Velocity")(12.2).move_to([0, -2.2, 0]))

    def p_upd_4(self, t):
        tab = self._table(["Prediction", "Sensor", "Result"], [["much less accurate", "accurate", "follows the measurement"], ["much more accurate", "inaccurate", "changes only slightly"]], align="lll", size=28, dy=1.05, width=12.4, colors={0: AMBER, 1: CYAN}, at=(-6.2, 2.0))
        self.show([tab.head])
        t.at("If the prediction is much less", tab.r[0])
        t.at("If the prediction is much more", tab.r[1])
        t.at("In a system with", callout("Different for every state and every direction", OKAY, 28, head="Several states")(12.4).move_to([0, -2.0, 0]))

    def _bars(self, rows, x0=-3.6, k=None, y0=1.6, dy=1.35, lim=(194, 206)):
        """Values with one standard deviation on a common scale."""
        X = lambda v: x0 + (v - lim[0]) / (lim[1] - lim[0]) * 9.6                                  # noqa: E731
        axis = VGroup(Line([X(lim[0]), -2.25, 0], [X(lim[1]), -2.25, 0], color=DIM, stroke_width=3), *[VGroup(Line([X(v), -2.25, 0], [X(v), y0 + .5, 0], color=FAINT, stroke_width=1.5), label(str(v), DIM, 22).move_to([X(v), -2.55, 0])) for v in range(int(lim[0]), int(lim[1]) + 1, 2)], label("Distance, m", DIM, 22).move_to([X(lim[1]) - .7, -2.95, 0]))
        out = []
        for i, (s, v, e, c) in enumerate(rows):
            y = y0 - i * dy
            a, b = max(X(v - e), X(lim[0])), min(X(v + e), X(lim[1]))
            out.append(VGroup(label(s, c, 25).move_to([-6.7, y, 0], aligned_edge=LEFT), Line([a, y, 0], [b, y, 0], color=c, stroke_width=9, stroke_opacity=.55), Dot([X(v), y, 0], radius=.12, color=c), label(f"{v:.1f} m,  σ = {e:.2f} m", c, 23).move_to([X(v), y + .42, 0])))
        return axis, out

    def p_upd_5(self, t):
        ax, r = self._bars([("Prediction", 199.0, PM[0, 0] ** .5, CYAN), ("Measurement", 201.0, 1.0, AMBER), ("Estimate", FIRST[2][0], FIRST[3][0, 0] ** .5, OKAY)])
        self.show([ax, r[0]])
        t.at("the sensor one of", r[1])
        t.at("The new distance is", r[2])

    def p_upd_6(self, t):
        tab = self._table(["Velocity", "Before", "After the first update"], [["Estimate", "−0.100 m/s", "−0.098 m/s"], ["Standard deviation", "0.050 m/s", "0.050 m/s"]], align="lrr", size=29, dy=1.05, width=12.0, colors={0: CYAN, 1: AMBER}, at=(-6.0, 2.2))
        assert round(FIRST[2][1], 3) == -.098 and abs(PM[0, 1] / np.sqrt(PM[0, 0] * PM[1, 1]) - .1) < .005
        self.show([tab])
        t.at("The correlation after", callout("0.1: small effect of a single distance", ERR, 28, head="Correlation of the errors")(12.0).move_to([0, -1.55, 0]))
        t.at("The covariance contains", callout("No separate logic for the start", OKAY, 28)(12.0).move_to([0, -2.75, 0]))

    def p_upd_7(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\nu = \mathbf z - \mathbf H\,\hat{\mathbf x}^-", size=56, color=AMBER)), ("Its covariance is", eq(r"\mathbf S = \mathbf H\,\mathbf P^-\,\mathbf H^T + \mathbf R", size=56, color=AMBER)), ("The update adds", eq(r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + \mathbf K\,\boldsymbol\nu", size=56, color=CYAN))), self.KEY, 0.8)

    # -- 5 gain ---------------------------------------------------------------------------------------------------------------
    def p_gain_1(self, t):
        self.steps(t, (("", callout("Works with any gain, but not with the same accuracy", CYAN, 28, head="Update")), ("Kalman's criterion is", callout("Smallest mean squared error of the updated estimate", AMBER, 28, head="Criterion")), ("The mean squared errors", eq(r"\operatorname{tr}\,\mathbf P^+ = \sigma_1^2 + \sigma_2^2 + \dots \ \rightarrow\ \min", size=56, color=INK))), gap=0.8)

    def p_gain_2(self, t):
        self.steps(t, (("", label("Derivation", CYAN, 28, weight="BOLD")), ("First, the error", callout("Error after the update from error before the update and noise", CYAN, 28, head="1")), ("Second, the covariance", callout("Covariance of this expression for an arbitrary gain", AMBER, 28, head="2")), ("Third, the trace", callout("Minimum of the trace", OKAY, 28, head="3"))), gap=0.5)

    def _bowl(self):
        q = A[-1, 8] ** 2
        x = np.linspace(-.05, 1.05, 80)
        y = (1 - x) ** 2 * q + x * x
        p = Plot(self.FIG, (0, 1.1), (0, 1.2), "Gain", "Variance after the update, m²", [0, 1], [0, .5, 1])
        k = x >= 0
        return p, x[k], y[k], q

    def p_gain_3(self, t):
        p, x, y, q = self._bowl()
        assert round(q, 2) == .37
        led = self.ledger(self.TXT, callout("Variance of the prediction, 0.37 m²", CYAN, 27, head="Gain 0"), callout("Variance of the sensor, 1 m²", AMBER, 27, head="Gain 1"), gap=0.8)
        self.show([p, Create(p.line(x, y, INK, 5))])
        t.at("With a gain of zero", p.dots([0], [q], CYAN, .12), led[0])
        t.at("With a gain of one", p.dots([1], [1], AMBER, .12), led[1])

    def p_gain_4(self, t):
        p, x, y, q = self._bowl()
        i = y.argmin()
        led = self.ledger(self.TXT, callout("Exactly one", OKAY, 28, head="Minimum"), callout("Costs little accuracy", CYAN, 28, head="Small error of the gain"), callout("Must match the gain in use", ERR, 28, head="Covariance"), gap=0.6)
        self.show([p, p.line(x, y, INK, 5)])
        t.at("exactly one minimum", p.dots([x[i]], [y[i]], OKAY, .13), led[0])
        t.at("A small error of", led[1])
        t.at("The calculation of the", led[2])

    def p_gain_5(self, t):
        b = [node(s, 4.4, 1.3, c, sub=u, at=(x, y, 0), size=25) for s, u, c, x, y in (("Recursive least squares", "weights", CYAN, -4.3, 1.7), ("Smallest trace", "mean squared error", AMBER, -4.3, .1), ("Same gain", None, OKAY, 2.0, .9))]
        self.show([b[0], b[1]])
        t.at("Two different derivations", link(b[0], b[2]), link(b[1], b[2]), b[2])
        t.at("For normally distributed", callout("No better estimator", OKAY, 27, head="Normal distribution")(6.0).move_to([-3.3, -2.1, 0]))
        t.at("For other distributions", callout("Best linear estimator", CYAN, 27, head="Other distributions")(6.0).move_to([3.3, -2.1, 0]))

    def p_gain_6(self, t):
        self.steps(t, (("", callout("Covariance and gain without measured values", CYAN, 28, head="Before the flight")), ("This is called linear", callout("Linear covariance analysis", AMBER, 28, head="Method")), ("for example which sensor", bullet("Selection of the sensor", size=27)), ("how often it must", bullet("Interval between the measurements", size=27)), ("how accurate the velocity", bullet("Accuracy at a certain time", size=27))), gap=0.42)

    def p_gain_7(self, t):
        p = Plot(self.FIG, (0, 10), (0, 1.2), "Time, min", "σ of the distance after the update, m", [0, 2, 4, 6, 8, 10], [0, .5, 1])
        led = self.ledger(self.TXT, callout("F, H, Q, R constant, system observable", CYAN, 27, head="Condition"), callout("Discrete algebraic Riccati equation", AMBER, 27, head="Steady state"), callout("Constant gain on board", OKAY, 27, head="Application"), gap=0.55)
        self.show([p, led[0]])
        t.at("the covariance converges", Create(p.line(TIME / 60, SD[:, 0], AMBER, 5)))
        t.at("The steady-state value", p.line([0, 10], [SD[-1, 0]] * 2, CYAN, 3), led[1])
        t.at("Simple systems use", led[2])

    def p_gain_8(self, t):
        self.steps(t, (("", eq(r"\operatorname{tr}\,\mathbf P^+ \rightarrow \min", size=62, color=AMBER, cap="Kalman gain")), ("It depends on F", callout("Depends on F, H, Q, R and the initial covariance", CYAN, 29)), ("So the accuracy of", callout("Accuracy analysed before the flight", OKAY, 29))), self.KEY, 0.65)

    # -- 6 example ------------------------------------------------------------------------------------------------------------
    def _err(self, j, e, s, hi, name, ticks, k=1.0):
        p = Plot(self.FIG, (0, 10), (-hi, hi), "Time, min", name, [0, 2, 4, 6, 8, 10], ticks)
        x = TIME / 60
        lim = VGroup(*[p.line(x, np.clip(q * 2 * k * s, -hi, hi), DIM, 3) for q in (1, -1)])
        return p, lim, p.line(x, k * e, CYAN if j == 0 else AMBER, 4)

    def p_exa_1(self, t):
        p = Plot(self.FIG, (0, 10), (110, 210), "Time, min", "Distance, m", [0, 2, 4, 6, 8, 10], [120, 140, 160, 180, 200])
        x = TIME / 60
        led = self.ledger(self.TXT, callout("60 in 10 min", CYAN, 28, head="Measurements"), callout("True distance and velocity known", OKAY, 27, head="Simulation"), callout("Smaller error than a measurement", AMBER, 27, head="Estimate"), gap=0.6)
        self.show([p, led[0]])
        t.at("The simulation knows", led[1])
        t.at("The measurements scatter", p.dots(x, A[:, 2], CYAN, .05))
        t.at("the estimate follows", p.line(x, A[:, 4], AMBER, 4), led[2])

    def p_exa_2(self, t):
        p, lim, li = self._err(0, E[:, 0], SD[:, 0], 2.5, "Error of the distance, m", [-2, -1, 0, 1, 2])
        led = self.ledger(self.TXT, callout("Two standard deviations", DIM, 27, head="Grey lines"), callout("0.52 m", CYAN, 30, head="σ, steady state"), callout("Half of the sensor's σ", OKAY, 27, head="Accuracy"), gap=0.6)
        self.show([p, li])
        t.at("the limits of two", lim, led[0])
        t.at("The standard deviation decreases", led[1])
        t.at("The filter is twice", led[2])

    def p_exa_3(self, t):
        p, lim, li = self._err(1, E[:, 1], SD[:, 1], 11, "Error of the velocity, cm/s", [-10, -5, 0, 5, 10], 100)
        led = self.ledger(self.TXT, callout("5.0 cm/s", CYAN, 29, head="σ at the start"), callout("3.4 cm/s,  1.3 cm/s", AMBER, 28, head="After 4 and 20 values"), callout("Never measured", OKAY, 28, head="Velocity"), gap=0.6)
        self.show([p, lim, li])
        t.at("The initial standard", led[0])
        t.at("After four measurements", led[1])
        t.at("The velocity was never", led[2])

    def p_exa_4(self, t):
        x = np.linspace(0, 4, 5)
        a, b = SD[-1, 0], A[-1, 8]
        p = Plot(self.FIG, (0, 4), (.4, .7), "Step", "σ of the distance, m", [0, 1, 2, 3, 4], [.4, .5, .6, .7])
        up = VGroup(*[Line(p.at(v, a), p.at(v + 1, b), color=CYAN, stroke_width=5) for v in x[:-1]])
        dn = VGroup(*[Line(p.at(v + 1, b), p.at(v + 1, a), color=AMBER, stroke_width=5) for v in x[:-1]])
        led = self.ledger(self.TXT, callout("0.52 m to 0.61 m", CYAN, 28, head="Prediction"), callout("0.61 m to 0.52 m", AMBER, 28, head="Update"), callout("Process noise, sensor, interval", OKAY, 27, head="Influences"), gap=0.6)
        self.show([p])
        t.at("The prediction increases", up, led[0])
        t.at("the update decreases", dn, led[1])
        t.at("A lower process noise", led[2])

    def p_exa_5(self, t):
        p, lim, li = self._err(0, E[:, 0], SD[:, 0], 2.5, "Error of the distance, m", [-2, -1, 0, 1, 2])
        led = self.ledger(self.TXT, callout("59 of 60 inside two σ", CYAN, 28, head="Result"), callout("95 %, 57 of 60", AMBER, 28, head="Expected"), callout("Not assumed, tested", ERR, 28, head="In flight"), gap=0.6)
        self.show([p, lim, li, led[0]])
        t.at("about ninety-five percent", led[1])
        t.at("In flight this agreement", led[2])

    def p_exa_6(self, t):
        p, lim, li = self._err(1, EB[:, 1], SD[:, 1], 11, "Error of the velocity, cm/s", [-10, -5, 0, 5, 10], 100)
        li.set_color(ERR)
        led = self.ledger(self.TXT, callout("0.5 mm/s², not in the model", ERR, 27, head="Leaking valve"), callout("2.7 cm/s, about two σ", AMBER, 27, head="Mean error of the velocity"), callout("The same as before", CYAN, 28, head="Covariance"), gap=0.6)
        self.show([p, lim])
        t.at("A leaking valve", led[0])
        t.at("The error of the", li, led[1])
        t.at("The covariance is exactly", led[2])

    def p_exa_7(self, t):
        self.steps(t, (("", callout("Estimated through the model", CYAN, 29, head="Unmeasured states")), ("reaches a steady state", callout("Balance of prediction and update", AMBER, 29, head="Steady state")), ("Its covariance is only", callout("Only valid for a correct model", ERR, 29, head="Covariance"))), self.KEY, 0.55)

    # -- 7 numerics -----------------------------------------------------------------------------------------------------------
    def p_num_1(self, t):
        self.steps(t, (("", eq(r"\mathbf P^+ = (\mathbf I - \mathbf K\,\mathbf H)\,\mathbf P^-", size=64, color=AMBER, cap="Short form")), ("Many textbooks and programs", callout("Few operations", CYAN, 28, head="Advantage")), ("It has a hidden", callout("Only for the optimal gain of exactly this covariance", ERR, 28, head="Condition"))), gap=0.7)

    def p_num_2(self, t):
        u = update(XM, PM, 201.0, 1.1)
        assert round(u[3][0, 0], 1) == 1.2 and round(u[4][0, 0], 1) == -1.5
        tab = self._table(["Gain 10 % too large", "Variance of the distance"], [["True value", r"$1.2\ \mathrm{m^2}$"], ["Short form", r"$-1.5\ \mathrm{m^2}$"]], align="lr", size=31, dy=1.1, width=11.6, colors={0: OKAY, 1: ERR}, at=(-5.8, 2.0))
        self.show([tab.head])
        t.at("The true variance of", tab.r[0])
        t.at("The short form gives", tab.r[1])
        t.at("With this value", callout("Wrong sign or arbitrary size", ERR, 28, head="Next gain")(11.6).move_to([0, -2.1, 0]))

    def p_num_3(self, t):
        self.steps(t, (("", callout("Stored gain, limited gain, extended filter", AMBER, 28, head="Gains that aren't optimal")), ("The alternative is", callout("Covariance for an arbitrary gain", OKAY, 28, head="Joseph form")), ("It consists of", callout("Sum of two symmetric, positive semi-definite terms", CYAN, 28, head="Structure")), ("You derive and implement", note("Derivation and implementation: your task in the lesson", DIM, 27))), gap=0.42)

    def p_num_4(self, t):
        f = np.float32
        p = f(1e8)
        k = p / (p + f(1))
        assert (f(1) - k) * p == 0 and abs((f(1) - k) * p * (f(1) - k) + k * k - 1) < 1e-6
        tab = self._table(["Single precision", ""], [["Initial uncertainty", "10 km"], ["Sensor", "1 m"], ["Short form", r"$0\ \mathrm{m^2}$"], ["Joseph form", r"$1\ \mathrm{m^2}$"]], align="lr", size=30, dy=.95, width=11.6, colors={2: ERR, 3: OKAY}, at=(-5.8, 1.9))
        self.show([tab.head, tab.r[0]])
        t.at("the sensor has one", tab.r[1])
        t.at("the short form returns", tab.r[2])
        t.at("The Joseph form returns", tab.r[3])

    def p_num_5(self, t):
        self.steps(t, (("", callout("Reduces the risk, doesn't exclude it", AMBER, 28, head="Joseph form")), ("Many programs also set", eq(r"\mathbf P \leftarrow \tfrac12\,(\mathbf P + \mathbf P^T)", size=56, cap="Removes an asymmetry")), ("it doesn't guarantee positive", callout("No guarantee of positive eigenvalues", ERR, 28)), ("The software should therefore", callout("Check the diagonal elements, report an error", OKAY, 28, head="Software"))), gap=0.5)

    def p_num_6(self, t):
        self.steps(t, (("", eq(r"\mathbf P = \mathbf U\,\mathbf D\,\mathbf U^T", size=62, color=AMBER, cap="Factorised filter: P is positive by construction")), ("The Apollo navigation", callout("Square root filter", CYAN, 28, head="Apollo")), ("the absolute navigation of", callout("U D form", CYAN, 28, head="Orion")), ("The effort is only", note("For large states or limited precision", DIM, 27))), gap=0.55)

    def p_num_7(self, t):
        self.steps(t, (("", callout("Only for the optimal gain", ERR, 28, head="Short form")), ("The Joseph form is", callout("For every gain", OKAY, 28, head="Joseph form")), ("Factorised filters guarantee", callout("Positive covariance guaranteed", CYAN, 28, head="Factorised filters"))), self.KEY, 0.5)

    # -- 8 verification -------------------------------------------------------------------------------------------------------
    def p_ver_1(self, t):
        b = [node(s, 3.6, 1.25, c, sub=u, at=(x, y, 0), size=25) for s, u, c, x, y in (("Same data", "Q = 0", DIM, -4.8, .9), ("Kalman filter", "step by step", CYAN, -.2, 1.8), ("Batch least squares", "all at once", AMBER, -.2, 0), ("Same result", "estimate, covariance", OKAY, 4.6, .9))]
        self.show([b[0], link(b[0], b[1]), b[1], link(b[0], b[2]), b[2]])
        t.at("Without process noise", MathTex(r"\mathbf x_k = \mathbf F^k\,\mathbf x_0", font_size=54, color=INK).move_to([0, -1.9, 0]))
        t.at("The filter must return", link(b[1], b[3]), link(b[2], b[3]), b[3])

    def p_ver_2(self, t):
        a, P = run(Q=np.zeros((2, 2)))
        M = np.vstack([np.diag([1 / 5, 1 / .05]), *[H @ np.linalg.matrix_power(F, k) for k in range(1, 61)]])
        x0 = np.linalg.lstsq(M, np.r_[200 / 5, -.1 / .05, a[:, 2]], rcond=None)[0]
        x, N = np.linalg.matrix_power(F, 60) @ x0, np.linalg.matrix_power(F, 60)
        assert np.abs(x / a[-1, 4:6] - 1).max() < 1e-10 and np.abs(N @ np.linalg.inv(M.T @ M) @ N.T / P - 1).max() < 1e-9
        self.steps(t, (("", callout(f"{x[0]:.1f} m from both solutions", CYAN, 29, head="Distance after 60 measurements")), ("the relative difference is", eq(r"\text{relative difference} < 10^{-10}", size=48, color=OKAY)), ("This test finds", callout("Wrong signs, transposed matrices, wrong order of the steps", ERR, 28, head="Finds")), ("It uses an independent", note("Independent algorithm, no reference data", DIM, 27))), gap=0.55)
        assert round(x[0], 1) == 137.8

    def p_ver_3(self, t):
        self.steps(t, (("", label("Innovations of a correct filter", CYAN, 28, weight="BOLD")), ("For a correct filter", callout("Mean of zero", CYAN, 28)), ("the calculated covariance S", callout("Calculated covariance S", AMBER, 28)), ("they are white", callout("White: no correlation in time", OKAY, 28)), ("All information has been", note("All information has been used.", DIM, 27))), gap=0.45)

    def p_ver_4(self, t):
        out = []
        for c, x0, d, s in ((CYAN, -6.4, A[:, 3], "Correct model"), (ERR, .45, B[:, 3], "Leaking valve")):
            p = Plot((x0, x0 + 6.1, -1.75, 2.4), (0, 10), (-4, 4), "Time, min", s + ": innovation / σ", [0, 5, 10], [-2, 0, 2])
            out.append((p, VGroup(*[p.line([0, 10], [v, v], DIM, 3) for v in (-2, 2)]), p.dots(TIME / 60, d, c, .06)))
        q = [callout(s, c, 24)(5.9).move_to([x, -2.6, 0]) for s, c, x in (("56 of 60 inside, correlation 0.08", CYAN, -3.3), ("mean −0.8, correlation 0.43", ERR, 3.5))]
        self.show([out[0][0], out[0][1], out[0][2]])
        t.at("Fifty-six of sixty", q[0])
        t.at("The right plot shows", *out[1])
        t.at("The mean is minus", q[1])

    def p_ver_5(self, t):
        self.steps(t, (("", callout("Processed later than made: sensor, data bus", AMBER, 28, head="Measurement")), ("A satellite in a", eq(r"7.5\ \mathrm{km/s} \cdot 1\ \mathrm{ms} = 7.5\ \mathrm m", size=56, color=ERR, cap="Low orbit")), ("The filter must use", callout("Time of the measurement, not of its arrival", OKAY, 28, head="Filter"))), gap=0.75)

    def p_ver_6(self, t):
        self.steps(t, (("", callout("Initial estimate and honest initial covariance", CYAN, 28, head="Start")), ("A value that is", callout("The filter ignores the first measurements", ERR, 28, head="Covariance too small")), ("In operation, telemetry", callout("State, diagonal of P, innovations with their σ", OKAY, 28, head="Telemetry"))), gap=0.6)

    def p_ver_7(self, t):
        self.steps(t, (("", callout("Filter without process noise against batch", CYAN, 29, head="Implementation")), ("Verify the model with", callout("Mean, covariance and whiteness of the innovations", AMBER, 29, head="Model")), ("Send them to the", callout("Innovations in the telemetry", OKAY, 29, head="Operation"))), self.KEY, 0.55)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        n, a, b = self._cycle()
        self.show([callout("The previous estimate is a measurement", DIM, 26)(12.4).move_to([0, -2.8, 0])])
        t.at("The Kalman filter adds", n[0], a, n[1], b)
        t.at("The prediction transforms", MathTex(r"\mathbf F\,\mathbf P^+ \mathbf F^T + \mathbf Q", font_size=44, color=CYAN).move_to([-3.3, -1.45, 0]))
        t.at("The update corrects", MathTex(r"\hat{\mathbf x}^- + \mathbf K\,\boldsymbol\nu", font_size=48, color=AMBER).move_to([3.3, -1.45, 0]))

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Smallest trace, independent of the measured values", CYAN, 29, head="Kalman gain")), ("The short covariance update", callout("Only valid for this gain", ERR, 29, head="Short covariance update")), ("the innovations have to", callout("Test with real data", OKAY, 29, head="Innovations"))), gap=0.6)

    def p_recap_3(self, t):
        self.steps(t, (("", label("In the lesson", CYAN, 28, weight="BOLD")), ("implement prediction, update", bullet("Prediction, update, Joseph form", size=28)), ("combine them into", bullet("Complete filter", size=28)), ("compare it with batch", bullet("Comparison with batch least squares", size=28)), ("On paper you derive", bullet("On paper: optimal gain, covariance for an arbitrary gain", size=28))), self.WIDE, 0.45)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Differential equations with continuous noise", CYAN, 29, head="Real models")), ("The next lecture shows", callout("F and Q from the differential equation", AMBER, 29, head="Lecture 3")), ("how the units", callout("Units of noise densities in datasheets", OKAY, 29))), gap=0.65)
