"""m05.L4 Tuning, consistency and smoothing: the pictures (script: L4_consistency.script.md).

Not shown, because they are exercises of the course: a test value worked out from a given error and covariance, the number of degrees of
freedom of the sum over the runs, the rank or the null direction of a concrete state-space model, the steady-state variance of a random
walk, the numbers of a scalar smoother step, and the answers of "Check yourself"."""

from manim import Ellipse

from adcs_academy.lecture_pro import *  # noqa: F403

DT, SV, SR, N, M = 10.0, 0.005, 1.0, 60, 200                                       # s, m/s per step, m, steps, runs
F = np.array([[1, DT], [0, 1]])
Q = np.diag([0, SV ** 2])
X0, P0 = np.array([200.0, -0.10]), np.diag([25.0, 0.05 ** 2])
TIME = DT / 60 * np.arange(1, N + 1)                                               # min
BAND2, BAND1 = (1.7325, 2.2866), (0.8136, 1.2053)                                  # 95 %, 200 runs, 2 states and 1 measured value


def monte(fq=1.0, fr=1.0, bias=0.0):
    """200 runs; fq and fr scale the assumed Q and R. Returns NEES, NIS, errors, normalised innovations, covariances and the filter data."""
    r = np.random.default_rng(54)
    x, P = np.tile(X0, (M, 1)), P0.copy()
    true = x + r.normal(size=(M, 2)) * np.sqrt(np.diag(P0))
    out = [[] for _ in range(8)]
    for _ in range(N):
        true = true @ F.T
        true[:, 1] += SV * r.normal(size=M)
        z = true[:, 0] + r.normal(size=M) + bias
        xm, Pm = x @ F.T, F @ P @ F.T + Q * fq
        S = Pm[0, 0] + SR ** 2 * fr
        k, nu = Pm[:, 0] / S, z - xm[:, 0]
        x, A = xm + nu[:, None] * k, np.eye(2) - np.outer(k, [1, 0])
        P = A @ Pm @ A.T + np.outer(k, k) * SR ** 2 * fr
        e = true - x
        for o, v in zip(out, (np.einsum("mi,mi->m", e, np.linalg.solve(P, e.T).T), nu ** 2 / S, e, nu / S ** .5, P, x, xm, Pm)):
            o.append(v)
    return [np.array(o) for o in out]


def smooth(x, P, xm, Pm):
    """Backward pass of the smoother for all runs."""
    xs, Ps = [x[-1]], [P[-1]]
    for k in range(N - 2, -1, -1):
        C = np.linalg.solve(Pm[k + 1], F @ P[k]).T
        xs.insert(0, x[k] + (xs[0] - xm[k + 1]) @ C.T)
        Ps.insert(0, P[k] + C @ (Ps[0] - Pm[k + 1]) @ C.T)
    return np.array(xs), np.array(Ps)


def flight(dv, gate, seed=1):
    """One approach with an unknown velocity change after five minutes: accepted, NIS, error and sigma of the distance."""
    r = np.random.default_rng(seed)
    x, P, out = X0, P0, []
    true = x + r.normal(size=2) * np.sqrt(np.diag(P0))
    for k in range(N):
        true = F @ true + np.array([0, SV * r.normal() + dv * (k == 30)])
        z, x, P = true[0] + r.normal(), F @ x, F @ P @ F.T + Q
        S = P[0, 0] + SR ** 2
        nis = (z - x[0]) ** 2 / S
        if nis < gate:
            g = P[:, 0] / S
            x, P = x + g * (z - x[0]), P - np.outer(g, g) * S
        out.append([nis < gate, nis, true[0] - x[0], P[0, 0] ** .5])
    return np.array(out)


def rho(v):
    return (v[1:] * v[:-1]).sum() / (v * v).sum()


CASES = {"ref": monte(), "q-": monte(1 / 25), "q+": monte(25), "r-": monte(fr=.25), "r+": monte(fr=4), "bias": monte(bias=3)}


def numbers(c):
    """Average NEES, NIS, correlation, then real error and calculated sigma of distance (m) and velocity (mm/s), after 200 s."""
    a, b, e, v, P = CASES[c][:5]
    rms, sig = np.sqrt((e[20:] ** 2).mean((0, 1))), np.sqrt(np.diag(P[-1]))
    return a[20:].mean(), b[20:].mean(), rho(v), rms[0], sig[0], 1e3 * rms[1], 1e3 * sig[1]


W = {c: numbers(c) for c in CASES}
INSIDE = [int(((y > lo) & (y < hi)).sum()) for y, (lo, hi) in ((CASES["ref"][0].mean(1), BAND2), (CASES["ref"][1].mean(1), BAND1))]
assert INSIDE == [57, 59]
assert [round(float(v), 1) for v in W["ref"][:3]] == [2.0, 1.0, 0] and abs(W["ref"][3] - .52) < .015 and round(W["ref"][4], 2) == .52 and round(W["ref"][5]) == round(W["ref"][6]) == 13
assert round(W["q-"][0]) == 25 and round(W["q-"][1], 1) == 1.7 and round(W["q-"][2], 1) == .3 and round(W["q-"][4], 2) == .36
assert round(W["q+"][0], 1) == 1.0 and round(W["q+"][2], 1) == -.2 and round(W["q+"][6]) == 43
assert round(W["r-"][1], 1) == 3.7 and round(W["r+"][1], 1) == .3 and max(abs(W[c][2]) for c in ("r-", "r+")) < .15
assert round(W["bias"][0]) == 59 and round(W["bias"][1], 1) == 1.0 and abs(W["bias"][2]) < .05
NOGATE, GATE = flight(.3, np.inf), flight(.3, 9.0)
assert round(abs(NOGATE[30:, 2]).max()) == 5 and abs(NOGATE[-1, 2]) < .5 and int((GATE[:, 0] == 0).sum()) == int((GATE[30:, 0] == 0).sum()) == 28
assert round(GATE[-1, 2]) == 83 and round(GATE[-1, 3], 1) == 5.7
SIG = np.sqrt(np.array([np.diag(P) for P in CASES["ref"][4]]))
XS, PS = smooth(CASES["ref"][5], *(CASES["ref"][i] for i in (4, 6, 7)))
SIGS = np.sqrt(np.array([np.diag(P) for P in PS]))
ES = XS - (CASES["ref"][5] + CASES["ref"][2])
assert round(SIGS[29, 0], 2) == .28 and round(1e3 * SIGS[29, 1]) == 6 and round(1e3 * SIG[29, 1]) == 13
assert (abs(SIG / SIG[-1] - 1).max(1) < .01).argmax() + 1 == 18
assert round(np.einsum("kmi,kij,kmj->km", ES, np.linalg.inv(PS), ES).mean(), 1) == 2.0 and abs(np.sqrt((ES[10:50, :, 0] ** 2).mean()) / .285 - 1) < .02


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    def _band(self, p, lim, name="95 %"):
        a, b = p.at(0, lim[0]), p.at(10, lim[1])
        return Rectangle(width=b[0] - a[0], height=b[1] - a[1], color=OKAY, stroke_width=1.5, fill_color=OKAY, fill_opacity=.18).move_to((np.array(a) + np.array(b)) / 2)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 5   Estimation: least squares and the Kalman filter   |   Lecture 4", CYAN, 24), para("Tuning, consistency and smoothing", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Consistency", "covariance and real errors", CYAN, -4.6), ("Tuning", "noise parameters", AMBER, 0), ("Smoothing", "all data afterwards", OKAY, 4.6))]
        self.show([head])
        t.at("We therefore need tests", b[0])
        t.at("a systematic way", b[1])
        t.at("a method that uses", b[2])

    def p_open_2(self, t):
        b = [node(s, 4.0, 1.35, c, sub=u, at=(x, y, 0), size=25) for s, u, c, x, y in (("Kalman filter", "estimate and covariance", CYAN, -4.3, .7), ("Collision avoidance", "safety distances", AMBER, 3.6, 1.7), ("Measurement editing", "rejection of outliers", AMBER, 3.6, -.3))]
        self.show([b[0]])
        t.at("A collision avoidance function", link(b[0], b[1]), b[1])
        t.at("The filter itself", link(b[0], b[2]), b[2])
        t.at("If the covariance is", callout("Covariance too small: wrong decisions, although the estimate looks plausible", ERR, 27)(12.8).move_to([0, -2.3, 0]))

    def p_open_3(self, t):
        y = .9
        sat = Rectangle(width=.8, height=.8, color=CYAN, stroke_width=4).move_to([-5.6, y, 0])
        tgt = Rectangle(width=.8, height=.8, color=AMBER, stroke_width=4).move_to([.6, y, 0])
        led = self.ledger(self.TX, callout("200 m", CYAN, 28, head="Initial distance"), callout("Every 10 s, σ = 1 m", AMBER, 28, head="Range finder"), callout("5 mm/s per step", ERR, 28, head="Process noise, velocity"), gap=0.6)
        self.show([sat, tgt, label("servicing satellite", CYAN, 23).move_to([-5.3, y - .8, 0]), label("target", AMBER, 23).move_to([.6, y - .8, 0])])
        t.at("The approach starts", arrow2([-5.1, y, 0], [.1, y, 0], INK, 4), led[0])
        t.at("a range finder with", led[1])
        t.at("Unknown accelerations", led[2])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumed", CYAN, 27, weight="BOLD"), bullet("Prediction and update"), bullet("Process noise of a discrete model"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Your task on paper", CYAN, 27, weight="BOLD"), bullet("Steady-state variance of a random walk"))
        self.show([a[0], a[1]])
        t.at("the calculation of the", a[2])
        t.at("The steady-state variance", b[0], b[1])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We define consistency", "one for the estimation", "one for the innovation", "Section four shows", "section five describes", "Then follow divergence", "and observability", "The last two"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("define the consistency", bullet("Define the consistency of a filter", size=28)), ("evaluate a Monte Carlo", bullet("Evaluate a Monte Carlo simulation with statistical limits", size=28)), ("monitor a filter with", bullet("Monitor a filter with its innovations", size=28)), ("tune the noise", bullet("Tune the noise covariances in a systematic order", size=28)), ("recognise divergence", bullet("Recognise divergence and unobservable states", size=28)), ("decide when a", bullet("Decide when a smoother is useful", size=28))), self.WIDE, 0.36)

    # -- 1 consistency --------------------------------------------------------------------------------------------------------
    def p_cons_1(self, t):
        self.steps(t, (("", callout("Statistics of the filter agree with reality", CYAN, 28, head="Consistent filter")), ("Its mean is zero", eq(r"E[\,\mathbf x_k - \hat{\mathbf x}_k\,] = \mathbf 0", size=54, cap="No systematic error")), ("the covariance of the real", eq(r"E[\,(\mathbf x_k - \hat{\mathbf x}_k)(\mathbf x_k - \hat{\mathbf x}_k)^T\,] = \mathbf P_k", size=54, color=AMBER, cap="Real covariance = calculated covariance"))), gap=0.7)

    def p_cons_2(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\nu_k = \mathbf z_k - \mathbf H\,\hat{\mathbf x}^-_k", size=52, cap="Innovation")), ("They have a mean", eq(r"\boldsymbol\nu_k \sim N(\mathbf 0, \mathbf S_k)", size=54, color=AMBER, cap="Mean of zero, calculated covariance")), ("they are white", eq(r"E[\,\boldsymbol\nu_k\,\boldsymbol\nu_j^T\,] = \mathbf 0 \quad \text{for } k \ne j", size=54, color=AMBER, cap="White"))), gap=0.65)

    def _bar(self, y, real, calc, c):
        x0, u = -2.9, 2.5
        return [VGroup(Rectangle(width=u * v, height=.42, color=col, stroke_width=0, fill_color=col, fill_opacity=o).move_to([x0, y + d, 0], aligned_edge=LEFT), label(s, col, 22).move_to([x0 + u * v + .2, y + d, 0], aligned_edge=LEFT)) for v, d, col, o, s in ((real, .27, INK, .8, "real error"), (calc, -.27, c, .8, "calculated σ"))]

    def p_cons_3(self, t):
        a, b = self._bar(1.7, 2.0, 2.0, OKAY), self._bar(-.1, 1.0, .25, ERR)
        self.show([label("Filter 1, poor sensor", OKAY, 25).move_to([-6.7, 1.7, 0], aligned_edge=LEFT)])
        t.at("A filter with a poor", *a)
        t.at("A second filter can", label("Filter 2, good sensor", ERR, 25).move_to([-6.7, -.1, 0], aligned_edge=LEFT), *b)
        t.at("the first filter is the safer", callout("Filter 1 is the safer one: its error budget is valid", OKAY, 28, head="For the system")(12.6).move_to([0, -2.2, 0]))

    def p_cons_4(self, t):
        self.steps(t, (("", callout("F, H, Q and R exactly known: consistent automatically", OKAY, 28, head="Theory")), ("In a real project", label("Real project", CYAN, 28, weight="BOLD")), ("Accelerations are unknown", bullet("Unknown accelerations", size=28)), ("sensors have offsets", bullet("Sensor offsets", size=28)), ("nonlinear models are", bullet("Linearised models", size=28)), ("Consistency therefore has", callout("Demonstrate it by a test", AMBER, 28))), gap=0.36)

    def p_cons_5(self, t):
        self.steps(t, (("", callout("No evidence", ERR, 28, head="Single error")), ("An error of one", callout("Occurs in 5 % of all cases, also in a correct filter", DIM, 28, head="Error 1 m, σ = 0.5 m")), ("so the test needs", callout("Many simulated runs, or a long series of measurements", OKAY, 28, head="Necessary"))), gap=0.7)

    def p_cons_6(self, t):
        tab = self._table(["State", "Unit"], [["Distance", "m"], ["Velocity", "m/s"]], align="ll", size=29, dy=.95, width=5.2, colors={0: CYAN, 1: AMBER}, at=(-6.3, 1.9))
        led = self.ledger((.2, 6.75, -3.0, 2.2), callout("Ignores the correlation", ERR, 28, head="Separate tests"), label("Required", CYAN, 28, weight="BOLD"), bullet("One number without units", size=28), bullet("Known distribution", size=28), gap=0.5)
        self.show([tab])
        t.at("Testing each component", led[0])
        t.at("We need one number", led[1], led[2])
        t.at("whose distribution is", led[3])

    def p_cons_7(self, t):
        self.steps(t, (("", callout("Mean of the errors: zero", CYAN, 29)), ("if their covariance is", callout("Covariance of the errors: calculated P", CYAN, 29)), ("the innovations are white", callout("Innovations: white with the calculated S", CYAN, 29)), ("It is a property", note("A property of the statistics, not of a single estimate.", DIM, 27))), self.KEY, 0.55)

    # -- 2 NEES ---------------------------------------------------------------------------------------------------------------
    def p_nees_1(self, t):
        self.steps(t, (("", eq(r"\mathbf e_k = \mathbf x_k - \hat{\mathbf x}_k", size=52, cap="Error = true state − estimate")), ("The value is the", eq(r"\epsilon_k = \mathbf e_k^T\,\mathbf P_k^{-1}\,\mathbf e_k", size=66, color=AMBER, cap="Normalised estimation error squared (NEES)")), ("For a single state", eq(r"\epsilon = \frac{e^2}{\sigma^2}", size=54, cap="Single state"))), gap=0.6)

    def p_nees_2(self, t):
        w = np.linspace(0, 2 * PI, 80)
        A = np.array([[1.35, 0], [.75, .55]])
        c1, c2 = np.array([-5.0, .3]), np.array([-1.0, .3])
        e = np.array([-.8, .95])
        ax = lambda c: VGroup(Line([c[0] - 1.6, c[1], 0], [c[0] + 1.6, c[1], 0], color=FAINT, stroke_width=2), Line([c[0], c[1] - 1.6, 0], [c[0], c[1] + 1.6, 0], color=FAINT, stroke_width=2))      # noqa: E731
        el = Polygon(*[[*(c1 + A @ [np.cos(a), np.sin(a)]), 0] for a in w], color=CYAN, stroke_width=4, fill_opacity=.1, fill_color=CYAN)
        ci = Polygon(*[[*(c2 + .9 * np.array([np.cos(a), np.sin(a)])), 0] for a in w], color=OKAY, stroke_width=4, fill_opacity=.1, fill_color=OKAY)
        p = c1 + A @ e
        led = self.ledger(self.TX, eq(r"\mathbf b = \mathbf P^{-1/2}\,\mathbf e", size=50, color=AMBER, cap="Whitening"), eq(r"\epsilon = b_1^2 + b_2^2 + \dots + b_n^2", size=46, color=AMBER, cap="Sum of squares"), callout("Length in standard deviations", OKAY, 27, head="Meaning"), gap=0.6)
        self.show([ax(c1), el, arrow2([*c1, 0], [*p, 0], AMBER, 5), label("error and covariance", CYAN, 22).move_to([c1[0], -1.75, 0])])
        t.at("A square root of", ax(c2), ci, arrow2([*c2, 0], [*(c2 + .9 * e), 0], AMBER, 5), label("variance of one", OKAY, 22).move_to([c2[0], -1.75, 0]), led[0])
        t.at("the sum of the", led[1])
        t.at("It measures the length", led[2])

    def p_nees_3(self, t):
        self.steps(t, (("", eq(r"\epsilon_k \sim \chi^2_n", size=66, color=AMBER, cap="Chi-square distribution, n degrees of freedom")), ("Its mean is", eq(r"E[\,\epsilon_k\,] = n", size=60, color=AMBER, cap="Number of states")), ("This result doesn't depend", callout("Independent of the units, the sensor and the mission", OKAY, 28))), gap=0.7)

    def p_nees_4(self, t):
        x = np.linspace(0, 10, 200)
        y = .5 * np.exp(-x / 2)
        assert round(np.exp(-3), 2) == .05
        p = Plot(self.FIG, (0, 10), (0, .55), "NEES", "Probability density", [0, 2, 4, 6, 8, 10], [0, .25, .5])
        led = self.ledger(self.TXT, callout("2 states", CYAN, 28, head="Distribution"), callout("5 % of the values above 6", ERR, 28, head="Long tail"), callout("Average many values", OKAY, 28, head="Consequence"), gap=0.6)
        k = x >= 6
        tail = Polygon(*[[*p.at(a, b)[:2], 0] for a, b in zip(x[k], y[k])], [*p.at(10, 0)[:2], 0], [*p.at(6, 0)[:2], 0], color=ERR, stroke_width=2, fill_color=ERR, fill_opacity=.5)
        self.show([p, Create(p.line(x, y, CYAN, 5)), led[0]])
        t.at("Five percent of all", tail, led[1])
        t.at("A single large value", led[2])

    def p_nees_5(self, t):
        n = [node(s, 3.7, 1.25, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("Simulated reality", "true state", CYAN, -4.7, 1.6), ("Filter", "estimate and P", AMBER, .1, 1.6), ("NEES", "per run and time step", OKAY, 4.8, 1.6))]
        led = self.ledger((-6.75, 6.75, -3.0, .4), label("New random numbers in each run", CYAN, 26, weight="BOLD"), bullet("Initial errors, process noise, measurement noise", size=26), eq(r"\bar\epsilon_k = \frac{1}{M}\sum_{i=1}^{M} \epsilon_k^{(i)}", size=46, color=AMBER, cap="Average over M runs at every time step"), gap=0.3)
        self.show([n[0]])
        t.at("In a Monte Carlo", link(n[0], n[1]), n[1], link(n[1], n[2]), n[2])
        t.at("Each run has new", led[0], led[1])
        t.at("At every time step", led[2])

    def p_nees_6(self, t):
        # limits of the average for two states: chi-square quantiles
        tab = self._table(["Runs", "Lower limit", "Upper limit"], [["10", "0.96", "3.42"], ["50", "1.48", "2.59"], ["200", "1.73", "2.29"], ["1000", "1.88", "2.13"]], align="rrr", size=28, dy=.8, width=12.0, colors={2: AMBER}, at=(-6.0, 2.2))
        self.show([callout("Limits for the average with a chosen probability", CYAN, 28)(12.0).move_to([0, -2.6, 0])])
        t.at("usually ninety-five percent", tab.head)
        t.at("For two states and", tab.r[2])
        t.at("More runs make the", tab.r[0], tab.r[1], tab.r[3])

    def _nees(self, c, hi, ticks, color=AMBER, i=0, lim=BAND2, name="Average NEES, 200 runs"):
        p = Plot(self.FIG, (0, 10), (0, hi), "Time, min", name, [0, 2, 4, 6, 8, 10], ticks)
        return p, self._band(p, lim), p.line(TIME, np.clip(CASES[c][i].mean(1), 0, hi), color, 4)

    def p_nees_7(self, t):
        p, band, li = self._nees("ref", 4, [0, 1, 2, 3, 4])
        led = self.ledger(self.TXT, callout("57 of 60 steps", OKAY, 28, head="Within the limits"), callout("3 values = 5 %, as expected", CYAN, 28, head="Outside"), callout("Covariance confirmed", OKAY, 28, head="Result"), gap=0.6)
        self.show([p, band, Create(li)])
        t.at("within the limits", led[0])
        t.at("Three values are", led[1])
        t.at("The covariance of this", led[2])

    def p_nees_8(self, t):
        self.steps(t, (("", eq(r"\mathbf P\,\mathbf y = \mathbf e, \qquad \epsilon = \mathbf e^T\,\mathbf y", size=56, color=AMBER, cap="Linear system instead of the inverse")), ("The random numbers", callout("Stored seed: every run can be repeated", CYAN, 28, head="Random numbers")), ("a conspicuous run", callout("Examine conspicuous runs afterwards", OKAY, 28))), gap=0.7)

    def p_nees_9(self, t):
        self.steps(t, (("", eq(r"\epsilon = \mathbf e^T\,\mathbf P^{-1}\,\mathbf e, \qquad E[\epsilon] = n", size=56, color=AMBER)), ("Average it over many", callout("Average over many simulated runs, chi-square limits", CYAN, 29)), ("It needs the true", callout("Needs the true state", ERR, 29))), self.KEY, 0.7)

    # -- 3 NIS ----------------------------------------------------------------------------------------------------------------
    def p_nis_1(self, t):
        self.steps(t, (("", eq(r"\mathbf S = \mathbf H\,\mathbf P^-\,\mathbf H^T + \mathbf R", size=48, color=DIM, cap="Covariance of the innovation")), ("The normalised innovation", eq(r"\epsilon_\nu = \boldsymbol\nu^T\,\mathbf S^{-1}\,\boldsymbol\nu", size=66, color=AMBER, cap="Normalised innovation squared (NIS)")), ("All these quantities", callout("Only quantities of the filter, no true state", OKAY, 28))), gap=0.7)

    def p_nis_2(self, t):
        tab = self._table(["Test value", "Compares", "Mean value"], [["NEES", "estimation error and P", "number of states"], ["NIS", "innovation and S", "number of measured values"]], align="lll", size=28, dy=1.05, width=12.8, colors={0: CYAN, 1: AMBER}, at=(-6.4, 2.0))
        self.show([tab.head, tab.r[0]])
        t.at("The number of degrees", tab.r[1])
        t.at("For our range finder", callout("One measured value: average NIS close to 1", OKAY, 28, head="Range finder")(12.8).move_to([0, -2.0, 0]))

    def p_nis_3(self, t):
        self.steps(t, (("", callout("Only one run", CYAN, 28, head="Flight")), ("The average over many", eq(r"\bar\epsilon_\nu = \frac{1}{T}\sum_{k=1}^{T} \epsilon_{\nu,k}", size=50, color=AMBER, cap="Average over time")), ("For one approach with", callout("0.68 to 1.39", OKAY, 28, head="95 % limits for 60 measurements"))), gap=0.6)

    def p_nis_4(self, t):
        v = CASES["ref"][3][:, 1]
        p = Plot(self.FIG, (0, 10), (-3, 3), "Time, min", "Normalised innovation, one run", [0, 2, 4, 6, 8, 10], [-3, -2, -1, 0, 1, 2, 3])
        led = self.ledger(self.TXT, eq(r"\rho = \frac{\sum \nu_k\,\nu_{k+1}}{\sum \nu_k^2}", size=46, color=AMBER, cap="Correlation of neighbours"), callout("−0.25 to +0.25", OKAY, 28, head="95 % limits, 60 values"), gap=0.8)
        assert round(1.96 / np.sqrt(60), 2) == .25
        self.show([p, p.line(TIME, v, FAINT, 2), p.dots(TIME, v, CYAN, .06)])
        t.at("the correlation between", led[0])
        t.at("it should be between", led[1])

    def p_nis_5(self, t):
        n = [node(s, 3.5, 1.3, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("New measurement", None, CYAN, -4.9, 1.0), ("NIS < 9 ?", "threshold", AMBER, -.2, 1.0), ("Update", None, OKAY, 4.8, 1.9), ("Rejected", None, ERR, 4.8, .1))]
        self.show([n[0]])
        t.at("Before each update", link(n[0], n[1]), n[1])
        t.at("a measurement above", link(n[1], n[2], "yes", size=21), n[2], link(n[1], n[3], "no", side=DOWN, size=21), n[3])
        t.at("A threshold of nine", callout("9 = three standard deviations, one measured value", CYAN, 28, head="Threshold")(12.6).move_to([0, -2.0, 0]))

    def p_nis_6(self, t):
        tab = self._table(["Setting", "Effect"], [["accept", "use the measurement if it passes the test"], ["inhibit", "reject the measurement in any case"], ["force", "use the measurement regardless of the test"]], align="ll", size=29, dy=1.0, width=12.4, colors={0: OKAY, 1: ERR, 2: AMBER}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("Accept uses the test", tab.r[0])
        t.at("Inhibit rejects", tab.r[1])
        t.at("Force uses them", tab.r[2])
        t.at("We will see in", callout("Reason for the third setting: section 6", CYAN, 28)(12.4).move_to([0, -2.5, 0]))

    def p_nis_7(self, t):
        self.steps(t, (("", callout("Only errors that are visible in the measurements", ERR, 28, head="Limitation of the NIS")), ("If the range finder", eq(r"z = d + b + v", size=56, color=AMBER, cap="Range finder with a constant offset b")), ("the filter estimates a", callout("Estimate with the same offset, normal innovations", ERR, 28))), gap=0.7)

    def p_nis_8(self, t):
        self.steps(t, (("", eq(r"\epsilon_\nu = \boldsymbol\nu^T\,\mathbf S^{-1}\,\boldsymbol\nu, \qquad E[\epsilon_\nu] = m", size=56, color=AMBER)), ("It is available in", callout("Available in flight", OKAY, 29)), ("together with the correlation", callout("Monitoring: average NIS and correlation in time", CYAN, 29))), self.KEY, 0.7)

    # -- 4 wrong covariances --------------------------------------------------------------------------------------------------
    def p_err_1(self, t):
        tab = self._table(["Assumed by the filter", "Reality"], [["process noise: 1 mm/s or 25 mm/s", "5 mm/s"], ["measurement noise: 0.5 m or 2 m", "1 m"], ["offset of the range finder: none", "3 m"]], align="ll", size=28, dy=.85, width=12.4, colors={}, at=(-6.2, 2.3))
        self.show([tab])
        t.at("Each case is simulated", callout("200 runs, average after the first 200 s", CYAN, 28, head="Every case")(6.0).move_to([-3.2, -2.35, 0]))
        t.at("The reference is", callout("NEES 2, NIS 1", OKAY, 28, head="Reference")(6.0).move_to([3.2, -2.35, 0]))

    def p_err_2(self, t):
        p, band, li = self._nees("q-", 40, [0, 10, 20, 30, 40], ERR)
        led = self.ledger(self.TXT, callout("1 instead of 5 mm/s", CYAN, 28, head="Assumed process noise"), callout("25 instead of 2", ERR, 28, head="Average NEES"), callout("Overconfident, optimistic", ERR, 28, head="Filter"), gap=0.6)
        self.show([p, band, led[0]])
        t.at("The average NEES rises", Create(li), led[1])
        t.at("The filter is overconfident", led[2])

    def p_err_3(self, t):
        self._cmp(t, "q-", 3, "m", "%.2f", (("is zero point three six", 1), ("the real error is", 0), ("The filter with the", 2)), ("The wrong parameter has", "Less accurate, but a better reported accuracy", ERR), 1.0, 8.5)

    def _cmp(self, t, c, i, unit_, f, cues, end, top, u):
        r = [("Real error", W[c][i], ERR), ("Calculated σ", W[c][i + 1], CYAN), ("Correct filter", W["ref"][i + 1], OKAY)]
        order = dict((j, s) for s, j in cues)
        self.show([label({3: "Distance", 5: "Velocity"}[i], DIM, 25).move_to([-6.7, 2.45, 0], aligned_edge=LEFT)])
        g = []
        for j, (s, v, col) in enumerate(r):
            y = 1.7 - 1.1 * j
            w = u * v / top
            g.append(VGroup(label(s, col, 25).move_to([-6.7, y, 0], aligned_edge=LEFT), Rectangle(width=w, height=.55, color=col, stroke_width=0, fill_color=col, fill_opacity=.75).move_to([-3.9, y, 0], aligned_edge=LEFT), label(f"{f % v} {unit_}", col, 25).move_to([-3.7 + w, y, 0], aligned_edge=LEFT)))
        for j, s in sorted(order.items(), key=lambda q: [k for _, k in cues].index(q[0])):
            t.at(s, g[j])
        t.at(end[0], callout(end[1], end[2], 28)(12.6).move_to([0, -2.4, 0]))

    def p_err_4(self, t):
        assert round(W["q+"][5]) == 22
        self._cmp(t, "q+", 5, "mm/s", "%.0f", (("The filter is underconfident", 2), ("The error of the", 0), ("The calculated standard deviation", 1)), ("is forty-three", "NEES 1.0: underconfident, follows the noise of every measurement", AMBER), 50, 8.5)

    def p_err_5(self, t):
        tab = self._table(["Process noise", "Average NIS", "Correlation ρ"], [["too small", "1.7", "+0.3"], ["correct", "1.0", "0.0"], ["too large", "0.8", "−0.2"]], align="lrr", size=29, dy=.95, width=12.0, colors={0: ERR, 1: OKAY, 2: AMBER}, at=(-6.0, 2.1))
        assert round(W["q+"][1], 1) == .8
        self.show([tab.head, tab.r[1]])
        t.at("With too little process", tab.r[0])
        t.at("The filter corrects too", callout("Correction too slow: the same error appears again", ERR, 28, head="Positive correlation")(12.0).move_to([0, -2.4, 0]))
        t.at("With too much process", tab.r[2])

    def p_err_6(self, t):
        tab = self._table(["Assumed σ of the sensor", "Average NIS", "Correlation ρ"], [["0.5 m (half)", "3.7", "−0.1"], ["1 m (correct)", "1.0", "0.0"], ["2 m (double)", "0.3", "+0.1"]], align="lrr", size=29, dy=.95, width=12.4, colors={0: ERR, 1: OKAY, 2: AMBER}, at=(-6.2, 2.1))
        assert round(W["r-"][2], 1) == -.1 and round(W["r+"][2], 1) == .1
        self.show([tab.head, tab.r[1]])
        t.at("If the assumed standard", tab.r[0])
        t.at("If it is twice", tab.r[2])
        t.at("The two test values", callout("NIS and correlation together separate Q and R", CYAN, 28)(12.4).move_to([0, -2.4, 0]))

    def p_err_7(self, t):
        tab = self._table(["Range finder, offset 3 m", "Result"], [["Average NEES", "59"], ["Calculated σ", "0.5 m"], ["Average NIS", "1.0"], ["Correlation ρ", "0.0"]], align="lr", size=29, dy=.8, width=12.0, colors={0: ERR, 2: OKAY, 3: OKAY}, at=(-6.0, 2.3))
        self.show([tab.head])
        t.at("The average NEES is", tab.r[0])
        t.at("the calculated standard", tab.r[1])
        t.at("But the NIS is", tab.r[2])
        t.at("the innovations are white", tab.r[3])
        t.at("No test with the", callout("Independent sensor or calibration", AMBER, 28, head="Not visible in the innovations")(12.0).move_to([0, -2.55, 0]))

    def p_err_8(self, t):
        self.steps(t, (("", callout("Much less statistical power than 200 simulated runs", CYAN, 28, head="Single flight")), ("the two innovation tests", callout("Detected in 6 of 10 flights", ERR, 28, head="Process noise five times too small, 60 measurements")), ("In-flight monitoring therefore", callout("In addition to the simulation, not instead of it", OKAY, 28, head="In-flight monitoring"))), gap=0.65)

    def p_err_9(self, t):
        tab = self._table(["Observation", "Meaning"], [["above the limits", "overconfident"], ["below the limits", "pessimistic"], ["correlation in time", "wrong process noise"], ["constant offset", "invisible in the innovations"]], align="ll", size=29, dy=.85, width=12.0, colors={0: ERR, 1: AMBER, 2: CYAN, 3: DIM}, at=(-6.0, 2.0))
        self.show([tab.head, tab.r[0]])
        t.at("a value below", tab.r[1])
        t.at("The correlation of the", tab.r[2])
        t.at("Constant sensor offsets", tab.r[3])

    # -- 5 tuning -------------------------------------------------------------------------------------------------------------
    def _seq(self, hot=None):
        d = (("1  R", "sensor data", CYAN), ("2  First Q", "physics", CYAN), ("3  Monte Carlo", "NEES and NIS", AMBER), ("4  Real data", "NIS, correlation", OKAY))
        n = [node(s, 2.75, 1.2, c if hot in (None, i) else FAINT, sub=u, at=(-5.2 + 3.45 * i, 1.75, 0), size=23) for i, (s, u, c) in enumerate(d)]
        return n, [link(a, b) for a, b in zip(n, n[1:])]

    def _low(self, *items, gap=.45):
        return self.ledger((-6.6, 6.6, -3.1, .7), *items, gap=gap)

    def p_tune_1(self, t):
        n, a = self._seq()
        led = self._low(callout("Adjust the parameters until the required performance is reached", CYAN, 27, head="Tuning"), callout("Real noise: not exactly known, not exactly white", AMBER, 27, head="Reason"))
        self.show([led[0]])
        t.at("It is necessary because", led[1])
        t.at("We describe a sequence", *n, *a)

    def p_tune_2(self, t):
        n, a = self._seq(0)
        led = self._low(callout("Measured in the laboratory, then held fixed", CYAN, 27, head="Measurement noise R"), callout("Different conditions in space, for example the temperature", ERR, 27, head="Limit"))
        self.show([*n, *a])
        t.at("It is a property", led[0])
        t.at("Laboratory data have", led[1])

    def p_tune_3(self, t):
        n, a = self._seq(1)
        led = self._low(callout("Disturbance torques, drift of a gyro", CYAN, 27, head="Physics"), callout("Larger than the physical noise, because it covers model errors", AMBER, 27, head="Process noise Q"))
        self.show([*n, *a])
        t.at("It is derived from", led[0])
        t.at("The process noise also", led[1])

    def p_tune_4(self, t):
        n, a = self._seq(2)
        led = self._low(callout("Adjust Q until NEES and NIS are within the limits", AMBER, 27), callout("Offsets, delays, nonlinear dynamics", CYAN, 27, head="Simulation contains more than the filter model"), callout("Identical models: only the code is verified", ERR, 27), gap=.35)
        self.show([*n, *a])
        t.at("The process noise is", led[0])
        t.at("The simulation should contain", led[1])
        t.at("If simulation and filter", led[2])

    def p_tune_5(self, t):
        n, a = self._seq(3)
        led = self._low(callout("NIS and correlation from recorded measurements", OKAY, 27, head="Test or flight"), callout("Find the cause first, then change the covariance", ERR, 27, head="Difference from the simulation"))
        self.show([*n, *a])
        t.at("The NIS and the", led[0])
        t.at("If they differ from", led[1])

    def p_tune_6(self, t):
        n = [node(s, 3.7, 1.3, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("Parameters", "Q, R", CYAN, -4.8, 1.2), ("Simulations", "NEES, NIS", AMBER, 0, 1.2), ("Objective", "consistency", OKAY, 4.8, 1.2))]
        self.show([n[0], link(n[0], n[1]), n[1], link(n[1], n[2]), n[2]])
        t.at("Automatic methods use", link(n[2], n[0], "optimiser", via=[(4.8, -.6), (-4.8, -.6)], side=UP, size=22))
        t.at("The papers behind", callout("Bayesian optimisation: same objective, automated search", CYAN, 28, head="Automatic tuning")(12.6).move_to([0, -2.2, 0]))

    def p_tune_7(self, t):
        self.steps(t, (("", callout("Can hide a fault", ERR, 28, head="Average over all states")), ("A filter can be", callout("Velocity overconfident, distance pessimistic", AMBER, 28, head="Example")), ("the NEES should therefore", callout("Position, velocity, sensor offsets", OKAY, 28, head="Review: NEES for groups of states"))), gap=0.7)

    def p_tune_8(self, t):
        self.steps(t, (("", callout("R from sensor data, first Q from the physics", CYAN, 28)), ("Adjust Q with Monte", callout("Monte Carlo simulations with realistic model errors", AMBER, 28)), ("confirm the result", callout("Confirmation with recorded measurements", OKAY, 28)), ("Document the reason", note("Document the reason for every value.", DIM, 27))), self.KEY, 0.55)

    # -- 6 divergence ---------------------------------------------------------------------------------------------------------
    def p_div_1(self, t):
        n = [node(s, 3.6, 1.2, c, at=(x, y, 0), size=25) for s, c, x, y in (("Small covariance", CYAN, -4.6, 1.8), ("Small gain", AMBER, 0, 1.8), ("Model error not corrected", ERR, 4.75, 1.8))]
        self.show([callout("Real error grows, calculated covariance stays small", ERR, 28, head="Divergence")(12.8).move_to([0, -1.7, 0])])
        t.at("A small covariance leads", n[0], link(n[0], n[1]), n[1])
        t.at("the filter gives little", link(n[1], n[2]), n[2])

    def p_div_2(self, t):
        self.steps(t, (("", label("Navigation of the Space Shuttle", CYAN, 28, weight="BOLD")), ("Large initial errors", bullet("Large initial errors", size=28)), ("very precise measurements", bullet("Very precise measurements", size=28)), ("the measurement equations", bullet("Nonlinear measurement equations", size=28)), ("The covariance decreased faster", callout("Covariance decreases faster than the real error", ERR, 28, head="Effect")), ("the filter began to", callout("New measurements are ignored", ERR, 28))), gap=0.36)

    def p_div_3(self, t):
        self.steps(t, (("", callout("Less weight than the optimal gain", CYAN, 28, head="Underweighting")), ("the covariance decreases more", callout("Covariance decreases more slowly", CYAN, 28)), ("The method isn't", callout("Not derived from an optimality criterion", DIM, 28)), ("it was used successfully", callout("Space Shuttle, first test flight of Orion", OKAY, 28, head="In use"))), gap=0.5)

    def p_div_4(self, t):
        p = Plot(self.FIG, (0, 10), (-3, 6), "Time, min", "Error of the distance, m", [0, 2, 4, 6, 8, 10], [-2, 0, 2, 4, 6])
        led = self.ledger(self.TXT, callout("+0.3 m/s after 5 min", ERR, 28, head="Unknown manoeuvre"), callout("Up to 5 m", AMBER, 28, head="Error without gating"), callout("Corrected within a few minutes", OKAY, 28), gap=0.6)
        self.show([p, p.line([5, 5], [-3, 6], ERR, 3, dash=True)])
        t.at("a thruster changes", led[0])
        t.at("the error of the", Create(p.line(TIME, NOGATE[:, 2], AMBER, 4)), led[1])
        t.at("the following measurements correct", led[2])

    def p_div_5(self, t):
        p = Plot(self.FIG, (0, 10), (-5, 90), "Time, min", "Distance, m", [0, 2, 4, 6, 8, 10], [0, 20, 40, 60, 80])
        led = self.ledger(self.TXT, callout("28 of 30 measurements", ERR, 28, head="Rejected"), callout("83 m", ERR, 28, head="Error at the end"), callout("5.7 m", CYAN, 28, head="Calculated σ"), gap=0.6)
        self.show([p, p.line([5, 5], [-5, 90], ERR, 3, dash=True)])
        t.at("The filter rejects", led[0])
        t.at("At the end the", Create(p.line(TIME, GATE[:, 2], ERR, 5)), led[1], p.tag("error", 7.2, 52, ERR, side=LEFT))
        t.at("the calculated standard", p.line(TIME, GATE[:, 3], CYAN, 4), led[2])

    def p_div_6(self, t):
        self.steps(t, (("", callout("Input of the filter, with additional process noise", CYAN, 28, head="Known manoeuvre")), ("The software counts", callout("Count them and raise an alarm", AMBER, 28, head="Consecutive rejections")), ("the operators can force", callout("Force measurements, or initialise the filter again", OKAY, 28, head="Commands"))), gap=0.65)

    def p_div_7(self, t):
        self.steps(t, (("", callout("Small covariance → small gain → rejected measurements → divergence", ERR, 27)), ("Provide sufficient process", bullet("Sufficient process noise", size=28)), ("report manoeuvres", bullet("Manoeuvres reported to the filter", size=28)), ("count the rejected", bullet("Counter for rejected measurements", size=28)), ("plan a method", bullet("Method to restart the filter", size=28))), self.KEY, 0.42)

    # -- 7 observability ------------------------------------------------------------------------------------------------------
    def p_obs_1(self, t):
        self.steps(t, (("", callout("Some states can't be determined from the measurements", ERR, 28)), ("A linear system is observable", callout("State calculated from inputs and outputs over a finite time", CYAN, 28, head="Observable")), ("This property depends", callout("Depends only on F and H, not on the noise", AMBER, 28))), gap=0.75)

    def p_obs_2(self, t):
        o = MathTex(r"\mathcal O = \begin{bmatrix} \mathbf H \\ \mathbf H\mathbf F \\ \mathbf H\mathbf F^2 \\ \vdots \\ \mathbf H\mathbf F^{n-1} \end{bmatrix}", font_size=50, color=AMBER).move_to([-4.0, -.55, 0])
        led = self.ledger((.2, 6.75, -3.0, 2.2), callout("One measurement each", CYAN, 28, head="Blocks"), eq(r"\operatorname{rank}\,\mathcal O = n", size=56, color=OKAY, cap="Condition for observability"), gap=0.9)
        self.show([callout("Constant matrices", CYAN, 27)(4.2).move_to([-4.0, 2.4, 0])])
        t.at("The rows of H", o)
        t.at("Each block describes", led[0])
        t.at("The system is observable", led[1])

    def p_obs_3(self, t):
        self.steps(t, (("", callout("Directions in the state space without any output", ERR, 28, head="Rank smaller than n")), ("They form the null", eq(r"\mathcal O\,\mathbf v = \mathbf 0", size=56, color=AMBER, cap="Null space")), ("Two states that differ", eq(r"\mathbf x \ \text{ and }\ \mathbf x + \mathbf v:\ \text{ same measurements}", size=46)), ("Better accuracy or", callout("More measurements of the same kind don't help", ERR, 27))), gap=0.45)

    def p_obs_4(self, t):
        o = np.array([-3.6, -.5, 0])
        s = o + np.array([1.9, 2.2, 0])
        u = (s - o) / np.linalg.norm(s - o)
        led = self.ledger(self.TX, callout("2 of 3 angles", CYAN, 28, head="One vector"), callout("Rotation about the vector", ERR, 28, head="Not observable"), callout("Eigenvalue of zero", AMBER, 28, head="Information matrix"), gap=0.6)
        self.show([Rectangle(width=1.3, height=.9, color=INK, stroke_width=4).move_to(o), arrow2(o, s, AMBER, 6), label("direction to the Sun", AMBER, 23).move_to(s + [0, .35, 0])])
        t.at("It determines two", led[0])
        e = Ellipse(width=1.5, height=.5, color=ERR, stroke_width=5).rotate(np.arctan2(u[1], u[0]) - PI / 2).move_to(o + 1.7 * u)
        t.at("A rotation about this", e, label("free rotation", ERR, 22).move_to(o + 1.7 * u + [-1.9, .1, 0]), led[1])
        t.at("The information matrix has", led[2])

    def p_obs_5(self, t):
        a = np.arange(2, 91.0)
        y = 1 / np.sqrt(1 - np.cos(np.radians(a)))
        assert round(1 / np.sqrt(1 - np.cos(np.radians(5)))) == 16
        p = Plot(self.FIG, (0, 90), (0, 1.7), "Angle between the two vectors, °", "Uncertainty, weakest direction (90° = 1)", [0, 30, 60, 90], [0, 1, 1.4771], logy=True, fy=lambda v: f"{round(10 ** v)}")
        led = self.ledger(self.TXT, callout("Observable", OKAY, 28, head="Two different directions"), callout("16 times the uncertainty", ERR, 28, head="5° apart"), callout("Same positive answer", DIM, 28, head="Rank test"), gap=0.6)
        self.show([p, led[0]])
        t.at("The separation between", Create(p.line(a, y, AMBER, 5)))
        t.at("If they are five", p.dots([5], [1 / np.sqrt(1 - np.cos(np.radians(5)))], ERR, .13), led[1])
        t.at("The rank test gives", led[2])

    def p_obs_6(self, t):
        self.steps(t, (("", callout("More useful than the rank", CYAN, 28, head="Singular values of the observability matrix")), ("The states should be", callout("Scale the states first", AMBER, 28, head="Units")), ("A very small singular", callout("Formally observable, practically unknown", ERR, 28, head="Very small singular value")), ("The covariance from a", callout("Covariance: same information in physical units", OKAY, 28))), gap=0.42)

    def p_obs_7(self, t):
        self.steps(t, (("", callout("Changes during the mission", CYAN, 28, head="Observability")), ("It depends on the", bullet("Geometry of the sensors", size=28)), ("on eclipses", bullet("Eclipses and manoeuvres", size=28)), ("it must be checked", callout("Check along the complete orbit", AMBER, 28)), ("a gyro and the", callout("Gyro and motion can replace a second sensor", OKAY, 28, head="Attitude filter"))), gap=0.42)

    def p_obs_8(self, t):
        self.steps(t, (("", label("Unobservable state", CYAN, 28, weight="BOLD")), ("Add a measurement", callout("Contains this state", CYAN, 28, head="1  Additional measurement")), ("Change the motion", callout("Measurements then depend on the state", AMBER, 28, head="2  Different motion")), ("treat it as a", callout("Not estimated, but included in the covariance", OKAY, 28, head="3  Consider state"))), gap=0.45)

    def p_obs_9(self, t):
        self.steps(t, (("", callout("Property of F and H, not of the tuning", CYAN, 29)), ("Check the rank", callout("Check the rank and the singular values", AMBER, 29)), ("Unobservable states need", callout("Measurement, motion or consider state", OKAY, 29))), self.KEY, 0.7)

    # -- 8 steady state and smoothing -----------------------------------------------------------------------------------------
    def p_smooth_1(self, t):
        p = Plot(self.FIG, (0, 10), (0, 1.2), "Time, min", "σ of the distance after the update, m", [0, 2, 4, 6, 8, 10], [0, .5, 1])
        led = self.ledger(self.TXT, callout("Prediction + Q, measurement −", CYAN, 27, head="Balance"), callout("Riccati equation, constant gain", AMBER, 27, head="Steady state"), callout("After 18 measurements, 3 min", OKAY, 27, head="Approach"), gap=0.6)
        self.show([p, led[0]])
        t.at("both effects reach", Create(p.line(TIME, SIG[:, 0], AMBER, 5)))
        t.at("the solution of the", led[1])
        t.at("For the approach", p.dots([3], [SIG[17, 0]], OKAY, .13), led[2])

    def p_smooth_2(self, t):
        self.steps(t, (("", callout("Accuracy of a sensor before the filter exists", CYAN, 28, head="Design")), ("A small processor can", callout("Constant gain, no covariance", AMBER, 28, head="Small processor")), ("This is only valid", callout("System constant, no measurement missing", ERR, 28, head="Condition"))), gap=0.7)

    def p_smooth_3(self, t):
        x0, x1, y1, y2 = -4.0, 6.0, 1.3, -.4
        X = lambda k: x0 + (x1 - x0) * k / 10                                                      # noqa: E731
        dots = lambda y, n, c: VGroup(*[Dot([X(k), y, 0], radius=.09, color=c if k <= n else FAINT) for k in range(11)])      # noqa: E731
        now = lambda y: VGroup(Line([X(5), y - .4, 0], [X(5), y + .4, 0], color=AMBER, stroke_width=5))                      # noqa: E731
        self.show([label("Filter", CYAN, 27).move_to([-6.6, y1, 0], aligned_edge=LEFT), dots(y1, 5, CYAN), now(y1), label("estimated time", AMBER, 22).move_to([X(5), y1 + .75, 0])])
        t.at("the later measurements are", label("available after the test", DIM, 22).move_to([X(8), y1 + .75, 0]))
        t.at("A smoother uses all", label("Smoother", OKAY, 27).move_to([-6.6, y2, 0], aligned_edge=LEFT), dots(y2, 10, OKAY), now(y2))
        t.at("The most common type", callout("Processes a complete recorded interval", OKAY, 28, head="Fixed-interval smoother")(12.6).move_to([0, -2.3, 0]))

    def p_smooth_4(self, t):
        n = [node(s, 6.0, 1.2, c, sub=u, at=(x, 2.0, 0), size=24) for s, u, c, x in (("Forward pass", "stores estimates and covariances", CYAN, -3.5), ("Backward pass", "starts at the last estimate", AMBER, 3.5))]
        led = self.ledger((-6.6, 6.6, -3.1, .9), eq(r"\hat{\mathbf x}^s_k = \hat{\mathbf x}^+_k + \mathbf C_k\,(\hat{\mathbf x}^s_{k+1} - \hat{\mathbf x}^-_{k+1})", size=54, color=AMBER, cap="Smoothed estimate"), label("Rauch, Tung and Striebel (RTS)", DIM, 25), gap=0.7)
        self.show([led[1]])
        t.at("The forward pass is", n[0])
        t.at("The backward pass starts", link(n[0], n[1]), n[1])
        t.at("it corrects the filtered", led[0])

    def p_smooth_5(self, t):
        self.steps(t, (("", eq(r"\mathbf C_k = \mathbf P^+_k\,\mathbf F^T\,(\mathbf P^-_{k+1})^{-1}", size=52, color=AMBER, cap="Gain of the backward pass")), ("The covariance of the smoother", eq(r"\mathbf P^s_k = \mathbf P^+_k - \mathbf C_k\,(\mathbf P^-_{k+1} - \mathbf P^s_{k+1})\,\mathbf C_k^T", size=52, color=AMBER, cap="Covariance, never larger than the filter's")), ("At the last time", callout("Smoother and filter equal", OKAY, 28, head="Last time step"))), gap=0.6)

    def p_smooth_6(self, t):
        p = Plot(self.FIG, (0, 10), (0, 1.0), "Time, min", "σ of the distance, m", [0, 2, 4, 6, 8, 10], [0, .5, 1])
        led = self.ledger(self.TXT, callout("0.52 m → 0.28 m", OKAY, 28, head="Distance"), callout("13 mm/s → 6 mm/s", OKAY, 28, head="Velocity"), callout("Average NEES 2.0", CYAN, 28, head="200 simulated runs"), gap=0.6)
        self.show([p, p.line(TIME, SIG[:, 0], AMBER, 5), p.tag("filter", 6, .62, AMBER)])
        t.at("the standard deviation of the distance", Create(p.line(TIME, SIGS[:, 0], OKAY, 5)), p.tag("smoother", 6, .2, OKAY), led[0])
        t.at("The standard deviation of the velocity", led[1])
        t.at("The errors of the", led[2])

    def p_smooth_7(self, t):
        self.steps(t, (("", callout("Needs future measurements, not for control loops", ERR, 28, head="Smoother")), ("Its applications are", bullet("Reconstruction of a trajectory on the ground", size=28)), ("the calibration of", bullet("Calibration of sensors", size=28)), ("the tuning of the", bullet("Tuning of the filter", size=28)), ("The smoothed trajectory", callout("Best available substitute for the truth", OKAY, 28))), gap=0.45)

    def p_smooth_8(self, t):
        self.steps(t, (("", callout("Wrong model isn't corrected", ERR, 28, head="Limit of the smoother")), ("the constant offset", callout("Still 3 m after smoothing", ERR, 28, head="Range finder with an offset of 3 m")), ("Only states that are", callout("Only states with process noise benefit", CYAN, 28)), ("The consistency tests are", callout("Consistency tests also for the smoother", OKAY, 28))), gap=0.45)

    def p_smooth_9(self, t):
        self.steps(t, (("", callout("Constant matrices: steady state of covariance and gain", CYAN, 28)), ("The smoother combines", callout("Forward and backward pass, all measurements", AMBER, 28, head="Smoother")), ("It is more accurate", callout("More accurate, but only available afterwards", OKAY, 28))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        tab = self._table(["", "Tests", "Mean", "Where"], [["NEES", "estimation error", "n states", "simulation"], ["NIS", "innovation", "m measured values", "simulation and flight"]], align="llll", size=27, dy=1.0, width=12.8, colors={0: CYAN, 1: AMBER}, at=(-6.4, 2.0))
        self.show([tab.head])
        t.at("The NEES tests", tab.r[0])
        t.at("the NIS tests", tab.r[1])
        t.at("Both have a", callout("Chi-square limits for the averages, white innovations", OKAY, 28)(12.8).move_to([0, -2.0, 0]))

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Too small: rejected measurements, divergence", ERR, 28, head="Covariance")), ("R comes from sensor", callout("R from sensor data, Q from physics and simulation", CYAN, 28, head="Tuning")), ("Offsets and unobservable states", callout("Offsets, unobservable states", AMBER, 28, head="Not repaired by tuning"))), gap=0.65)

    def p_recap_3(self, t):
        self.steps(t, (("", label("Your work in the lesson", CYAN, 28, weight="BOLD")), ("both test values, the", bullet("Implement NEES, NIS and the limits", size=28)), ("the observability matrix and", bullet("Implement the observability matrix and the smoother", size=28)), ("You repeat the Monte", bullet("Repeat the Monte Carlo test with your own filter", size=28)), ("On paper you derive", bullet("Derive the steady-state variance on paper", size=28))), gap=0.6)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Complete and tested linear filter", OKAY, 28, head="Module 5")), ("Real navigation systems are", callout("Ranges, angles and directions", AMBER, 28, head="Nonlinear measurements")), ("Module six starts with", callout("Extended Kalman filter", CYAN, 28, head="Next: module 6, lecture 1"))), gap=0.7)
