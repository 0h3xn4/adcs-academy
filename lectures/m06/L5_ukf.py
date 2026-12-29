"""m06.L5 Unscented Kalman filter: the pictures (script: L5_ukf.script.md).

Not shown, because they are exercises of the course: the three weighted sums as formulas, the variance of a squared variable and the parameters
that make it exact, the values of the weights for usual parameters, the comparison of the notebook, and the answers of "Check yourself"."""

from functools import lru_cache

from adcs_academy.lecture_pro import *  # noqa: F403

D = np.pi / 180
USUAL = (1.0, 2.0, 0.0)                                                           # alpha, beta, kappa
DT, N, SR, SB = 10.0, 60, 2.0, 0.1 * D                                             # flyby of lecture 6.1: s, steps, m, rad
X0, P0 = np.array([-1000.0, 1500.0, 0.0, -5.0]), np.diag([1e4, 1e4, .25, .25])
F = np.eye(4) + np.diag([DT, DT], 2)
T = lambda A: np.swapaxes(A, -1, -2)                                              # noqa: E731


def points(x, P, par=USUAL):
    """Sigma points as rows, weights for the mean and for the covariance."""
    a, b, k = par
    n = x.shape[-1]
    lam = a * a * (n + k) - n
    L = T(np.linalg.cholesky((n + lam) * P))
    X = np.concatenate([x[..., None, :], x[..., None, :] + L, x[..., None, :] - L], -2)
    wm = np.full(2 * n + 1, .5 / (n + lam))
    wc = wm.copy()
    wm[0] = lam / (n + lam)
    wc[0] = wm[0] + 1 - a * a + b
    return X, wm, wc


def moments(Y, wm, wc):
    y = np.tensordot(Y, wm, (-2, 0))
    d = Y - y[..., None, :]
    return y, T(d * wc[:, None]) @ d, d


def noise(q=1e-7, n=400):
    """Process noise of one step: sum over many short intervals, no formula on purpose."""
    Q, h = np.zeros((4, 4)), DT / n
    for i in range(n):
        A = np.eye(4) + np.diag([DT - (i + .5) * h] * 2, 2)
        Q += A[:, 2:] @ A[:, 2:].T * q * h
    return Q


def half(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def measure(x):
    return np.stack([np.hypot(x[..., 0], x[..., 1]), np.arctan2(x[..., 1], x[..., 0])], -1)


def slopes(x, e=1e-2):
    out = np.zeros(x.shape[:-1] + (2, 4))
    for j in range(2):
        d = measure(x + e * np.eye(4)[j]) - measure(x - e * np.eye(4)[j])
        d[..., 1] = half(d[..., 1])
        out[..., j] = d / (2 * e)
    return out


@lru_cache
def flyby(kind="ukf", par=USUAL, sr=SR, m=200, seed=8, steps=N):
    """m flybys with the random numbers of lecture 6.1. NEES, position error and calculated sigma of the position for every step."""
    r, Q, R = np.random.default_rng(seed), noise(), np.diag([sr ** 2, SB ** 2])
    x = X0 + r.normal(size=(m, 4)) * np.sqrt(np.diag(P0))
    P, true, L, out = np.tile(P0, (m, 1, 1)), np.tile(X0, (m, 1)), np.linalg.cholesky(Q), []
    for k in range(steps):
        if k:
            true, x, P = true @ F.T + r.normal(size=(m, 4)) @ L.T, x @ F.T, F @ P @ F.T + Q
        z = measure(true) + r.normal(size=(m, 2)) * [sr, SB]
        if kind == "ukf":
            X, wm, wc = points(x, P, par)
            Y = measure(X)
            Y[..., 1] = Y[:, :1, 1] + half(Y[..., 1] - Y[:, :1, 1])
            y, S, dY = moments(Y, wm, wc)
            S, dX = S + R, X - np.tensordot(X, wm, (-2, 0))[:, None]
            K = T(dX * wc[:, None]) @ dY @ np.linalg.inv(S)
            nu = z - y
            nu[:, 1] = half(nu[:, 1])
            x, P = x + (K @ nu[..., None])[..., 0], P - K @ S @ T(K)
            P = (P + T(P)) / 2
        else:
            new = x
            for _ in range(3 if kind == "iterated" else 1):
                H, nu = slopes(new), z - measure(new)
                nu[:, 1] = half(nu[:, 1])
                nu = nu - (H @ (x - new)[..., None])[..., 0]
                K = P @ T(H) @ np.linalg.inv(H @ P @ T(H) + R)
                new = x + (K @ nu[..., None])[..., 0]
            A = np.eye(4) - K @ H
            x, P = new, A @ P @ T(A) + K @ R @ T(K)
        e = true - x
        out.append((np.einsum("mi,mi->m", e, np.linalg.solve(P, e[..., None])[..., 0]), np.hypot(e[:, 0], e[:, 1]), np.sqrt(P[:, 0, 0] + P[:, 1, 1])))
    return [np.array(o) for o in zip(*out)]


# -- attitude: the satellite of lecture 6.4 -------------------------------------------------------------------------------------
SV, SU, BIAS = 0.15 * D / 60, 1.0 * D / 3600 / 60, 0.1 * D
REF, SUN, MAG = np.array([[1.0, 0, 0], [.5, 3 ** .5 / 2, 0]]), 0.5 * D, 2.0 * D
ORBIT = np.array([0, -np.sqrt(398600.4415 / 6928.137 ** 3), 0])


def turn(v):
    a = np.linalg.norm(v, axis=-1, keepdims=True)
    return np.concatenate([np.sinc(a / 2 / np.pi) * v / 2, np.cos(a / 2)], -1)


def mul(p, q):
    pv, ps, qv, qs = p[..., :3], p[..., 3:], q[..., :3], q[..., 3:]
    return np.concatenate([ps * qv + qs * pv - np.cross(pv, qv), ps * qs - (pv * qv).sum(-1, keepdims=True)], -1)


def inv(q):
    return q * np.array([-1.0, -1, -1, 1])


def rotate(q, x):
    v, s = q[..., :3], q[..., 3:]
    return x - 2 * s * np.cross(v, x) + 2 * np.cross(v, np.cross(v, x))


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def vec(q):
    """Error vector: four times the modified Rodrigues parameters."""
    q = q * np.where(q[..., 3:] < 0, -1, 1)
    return 4 * q[..., :3] / (1 + q[..., 3:])


def quat(e):
    s = (e * e).sum(-1, keepdims=True) / 16
    return np.concatenate([e / 2, 1 - s], -1) / (1 + s)


@lru_cache
def attitude(start=30.0, seconds=600, runs=200, seed=7):
    """Unscented attitude filter with Sun sensor, magnetometer and gyro: rotation angle of the error for every second, in degrees."""
    g = np.random.default_rng(seed)
    M = lambda s=1.0: s * g.standard_normal((runs, 3))                                             # noqa: E731
    h = 1 / 400
    q1 = sum((np.diag([SV ** 2 * h, 0]) + np.outer(a, a) * SU ** 2 * h for a in ([1 - (i + .5) * h, 1.0] for i in range(400))), np.zeros((2, 2)))
    L, Q = np.linalg.cholesky(q1), np.kron(q1 * np.array([[1, -1], [-1, 1]]), np.eye(3))
    q, beta = turn(M(3.0)), M(BIAS)
    qh, bh = mul(inv(turn(M(start * D))), q), np.zeros((runs, 3))
    P, R = np.tile(np.diag([(start * D) ** 2] * 3 + [BIAS ** 2] * 3), (runs, 1, 1)), np.diag([SUN ** 2] * 3 + [MAG ** 2] * 3)
    angle = lambda: 2 * np.arccos(np.clip(abs(mul(q, inv(qh))[:, 3]), 0, 1)) / D                    # noqa: E731
    out = [angle()]
    for _ in range(seconds):
        z = np.einsum("ij,njm->nim", L, g.standard_normal((runs, 2, 3)))
        gyro, beta, q = ORBIT + beta + z[:, 0], beta + z[:, 1], mul(turn(np.tile(ORBIT, (runs, 1))), q)
        X, wm, wc = points(np.concatenate([np.zeros((runs, 3)), bh], -1), P)
        p = mul(turn(gyro[:, None] - X[..., 3:]), mul(quat(X[..., :3]), qh[:, None]))
        x, P, _ = moments(np.concatenate([vec(mul(p, inv(p[:, :1]))), X[..., 3:]], -1), wm, wc)
        P, q0 = P + Q, p[:, 0]
        X, wm, wc = points(x, P)
        p = mul(quat(X[..., :3]), q0[:, None])
        y, S, dY = moments(np.concatenate([rotate(p, r) for r in REF], -1), wm, wc)
        S, dX = S + R, X - x[:, None]
        K = T(dX * wc[:, None]) @ dY @ np.linalg.inv(S)
        b = np.concatenate([unit(rotate(q, r) + M(s)) for r, s in zip(REF, (SUN, MAG))], -1)
        x, P = x + (K @ (b - y)[..., None])[..., 0], P - K @ S @ T(K)
        P, qh, bh = (P + T(P)) / 2, unit(mul(quat(x[:, :3]), q0)), x[:, 3:]
        out.append(angle())
    return np.array(out)


# -- distance and direction to a position ---------------------------------------------------------------------------------------
POLAR, SPREAD = np.array([1800.0, 0.0]), np.diag([4.0, (5 * D) ** 2])


def place(p):
    return np.stack([p[..., 0] * np.cos(p[..., 1]), p[..., 0] * np.sin(p[..., 1])], -1)


@lru_cache
def arc(n=400000):
    return place(POLAR + np.random.default_rng(65).normal(size=(n, 2)) * np.sqrt(np.diag(SPREAD)))


def nees(Z, m, C):
    e = Z - m
    return float(np.einsum("ij,ij->i", e @ np.linalg.inv(C), e).mean())


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 6   Nonlinear and attitude estimation   |   Lecture 5", CYAN, 24), para("Unscented Kalman filter", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Selected points", "instead of a tangent", CYAN, -4.6), ("Nonlinear function", "exact", AMBER, 0), ("Mean and covariance", "of the results", OKAY, 4.6))]
        self.show([head])
        t.at("Instead", b[0], link(b[0], b[1]), b[1])
        t.at("calculates the mean", link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", callout("Uncertainty larger than the range of the linear model", ERR, 28, head="Problem at the start")), ("In the flyby of", callout("Overconfident for almost 5 minutes", AMBER, 28, head="Flyby, lecture 6.1")), ("In the attitude filter", callout("More than a quarter not converged after 10 minutes", AMBER, 28, head="Attitude, lecture 6.4"))), gap=0.7)

    def p_open_3(self, t):
        self.steps(t, (("", label("Applications", CYAN, 28, weight="BOLD")), ("for example for orbit", bullet("Orbit determination, attitude estimation", size=28)), ("relative navigation", bullet("Relative navigation", size=28)), ("the reconstruction of", bullet("Reconstruction of trajectories", size=28)), ("We use the two", callout("Flyby of an asteroid, attitude after the restart", OKAY, 28, head="Examples"))), gap=0.45)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Extended Kalman filter, consistency test, multiplicative error", CYAN, 28, head="Assumed")), ("Two things are your", label("Your own work", AMBER, 28, weight="BOLD")), ("You write the weighted", bullet("Weighted sums of the transform as formulas", size=28)), ("you derive the variance", bullet("Variance for the square of a random variable", size=28))), gap=0.5)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("The first explains", "the sigma points", "their weights", "the unscented transform", "Section five treats", "section six the", "The last two sections", "discuss the implementation"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("construct sigma points", bullet("Construct sigma points, select the parameters", size=28)), ("transform a mean", bullet("Transform a mean and a covariance", size=28)), ("state when the result", bullet("State when the result is exact", size=28)), ("write the equations", bullet("Write the equations of the filter", size=28)), ("decide whether it has", bullet("Decide whether it has an advantage", size=28))), self.WIDE, 0.42)

    # -- 1 idea ---------------------------------------------------------------------------------------------------------------
    def _curve(self, box=None):
        f = lambda x: .35 * x ** 2 + .5 * x                                                        # noqa: E731
        p = Plot(box or self.FIG, (-3, 3), (-3, 5), "State", "Measurement", [], [])
        x = np.linspace(-3, 3, 121)
        return p, f, p.line(x, f(x), CYAN, 5)

    def p_idea_1(self, t):
        p, f, c = self._curve()
        x = np.array([-3, 2.6])
        s = lambda a: f(a) + (.7 * a + .5) * (x - a)                                               # noqa: E731
        led = self.ledger(self.TXT, callout("Tangent at the estimate", AMBER, 28, head="Approximation"), callout("Depends on the curvature", CYAN, 28, head="Quality"), callout("Wrong place, wrong slope", ERR, 28, head="Poor estimate"), gap=0.5)
        self.show([p, c])
        t.at("the function is replaced", p.line(x, s(1.5), AMBER, 4), p.dots([1.5], [f(1.5)], AMBER, .13), led[0])
        t.at("The quality of this", led[1])
        t.at("If the estimate is", p.dots([-.6], [f(-.6)], ERR, .13), p.tag("true state", -.6, f(-.6), ERR, side=DOWN, buff=.2), led[2])

    def p_idea_2(self, t):
        assert 4 + 4 * 5 // 2 == 14
        self.steps(t, (("", callout("Approximate the distribution, not the function", OKAY, 29, head="Unscented filter")), ("A normal distribution is", callout("Mean and covariance", CYAN, 28, head="Normal distribution")), ("For four states these", eq(r"4 + 10 = 14 \text{ numbers}", size=52, color=AMBER, cap="Four states: mean and symmetric covariance"))), gap=0.65)

    def p_idea_3(self, t):
        n = [node(s, 3.7, 1.35, c, sub=u, at=(x, .9, 0), size=25) for s, u, c, x in (("Points", "same mean and covariance", CYAN, -4.6), ("Exact function", "for each point", AMBER, 0), ("Result", "mean and covariance", OKAY, 4.6))]
        self.show([n[0]])
        t.at("Each point is transformed", link(n[0], n[1]), n[1])
        t.at("The mean and the covariance", link(n[1], n[2]), n[2])
        t.at("The function itself", callout("The function isn't changed or simplified", CYAN, 28)(12.9).move_to([0, -1.6, 0]))

    @staticmethod
    @lru_cache
    def _range():
        u, w = np.polynomial.hermite_e.hermegauss(60)
        w = w / w.sum()
        G = np.hypot(1800 + 100 * u[:, None], 100 * u[None])
        m = (w[:, None] * w * G).sum()
        X, a, b = points(POLAR, np.eye(2) * 1e4)
        return m - 1800, float(np.sqrt((w[:, None] * w * (G - m) ** 2).sum())), float(a @ np.hypot(X[:, 0], X[:, 1]) - 1800)

    def p_idea_4(self, t):
        m, s, u = self._range()
        assert round(m, 2) == 2.78 and round(u, 2) == 2.77 and .095 < s / 1000 < .105, (m, s, u)
        tab = self._table(["Mean of the distance", "Function calls", "Increase"], [["Exact", "", "2.78 m"], ["Tangent", "1", "0 m"], ["Random samples", "1 000 000", "2.8 ± 0.1 m"], ["Sigma points", "5", "2.77 m"]], align="lrr", size=28, dy=.88, width=12.8, colors={1: ERR, 3: OKAY}, at=(-6.4, 2.3))
        self.show([callout("Distance 1800 m, uncertainty 100 m per axis", CYAN, 27)(12.8).move_to([0, -2.65, 0])])
        t.at("The mean of the", tab.head, tab.r[0], tab.r[1])
        t.at("Random samples need one", tab.r[2])
        t.at("Five selected points", tab.r[3])

    def p_idea_5(self, t):
        self.steps(t, (("", callout("No derivatives", OKAY, 29, head="Requirement for the function")), ("The function can be", bullet("Table of an atmosphere model", size=28)), ("an existing simulation program", bullet("Existing simulation program", size=28)), ("or a branch in", bullet("Branch in the software", size=28)), ("This removes the derivation", callout("No derivation and no test of Jacobian matrices", CYAN, 28))), gap=0.45)

    def p_idea_6(self, t):
        self.steps(t, (("", callout("Only mean and covariance, correction linear in the innovation", ERR, 28, head="Still a Kalman filter")), ("The method improves the", callout("Better calculation of mean and covariance", OKAY, 28, head="Improvement")), ("It doesn't turn", callout("No exact solution of the nonlinear problem", AMBER, 28))), gap=0.7)

    def p_idea_7(self, t):
        self.steps(t, (("", callout("Distribution approximated, function exact", OKAY, 29)), ("Selected points represent", callout("Points represent mean and covariance", CYAN, 29)), ("Derivatives aren't necessary", callout("No derivatives", CYAN, 29))), self.KEY, 0.7)

    # -- 2 sigma points -------------------------------------------------------------------------------------------------------
    def p_points_1(self, t):
        tab = self._table(["Filter", "States n", "Points 2n + 1"], [["Flyby", "4", "9"], ["Attitude", "6", "13"], ["Navigation", "15", "31"]], align="lrr", size=30, dy=1.05, width=12.0, colors={}, at=(-6.0, 2.0))
        self.show([tab.head])
        t.at("The flyby with four", tab.r[0])
        t.at("the attitude filter with", tab.r[1])
        t.at("A navigation filter", tab.r[2])

    def p_points_2(self, t):
        x = np.linspace(-3.6, 3.6, 181)
        y = np.exp(-x * x / 2) / np.sqrt(2 * np.pi)
        p = Plot(self.FIG, (-3.6, 3.6), (0, .5), "Deviation from the mean in σ", "Probability density", [-3, -2, -1, 0, 1, 2, 3], [])
        c = 1.5
        led = self.ledger(self.TXT, eq(r"\bar x \pm \sqrt{n + \lambda}\;\sigma", size=48, color=AMBER, cap="Outer points"), callout("Parameter, next section", CYAN, 28, head="λ"), callout("Points further outside", ERR, 28, head="Larger factor"), gap=0.6)
        self.show([p, p.line(x, y, CYAN, 5), p.dots([0], [0], OKAY, .14)])
        t.at("the two outer points", p.dots([-c, c], [0, 0], AMBER, .14))
        t.at("The factor is", led[0])
        t.at("lambda is a parameter", led[1])
        t.at("A larger factor", p.dots([-2.4, 2.4], [0, 0], ERR, .1), led[2])

    def p_points_3(self, t):
        self.steps(t, (("", eq(r"\mathbf L\,\mathbf L^T = (n + \lambda)\,\mathbf P", size=60, color=AMBER, cap="Square root of the scaled covariance")), ("Every column of L", eq(r"\boldsymbol{\mathcal X}_0 = \bar{\mathbf x}, \qquad \boldsymbol{\mathcal X}_i = \bar{\mathbf x} + \mathbf L_{:,i}, \qquad \boldsymbol{\mathcal X}_{n+i} = \bar{\mathbf x} - \mathbf L_{:,i}", size=46, cap="Mean, plus and minus each column")), ("This gives two points", callout("Two points per column", CYAN, 28))), gap=0.65)

    def p_points_4(self, t):
        P = np.array([[1.6, .9], [.9, 1.0]])
        L = np.linalg.cholesky(P) * np.sqrt(2)
        w, V = np.linalg.eigh(P)
        E = V * np.sqrt(w * 2)
        assert np.allclose(L @ L.T, E @ E.T)
        c, k = np.array([-3.6, -.35, 0]), 1.15
        S = lambda v: c + k * np.array([v[0], v[1], 0])                                            # noqa: E731
        a = np.linspace(0, 2 * np.pi, 121)
        ring = VMobject(color=DIM, stroke_width=4).set_points_as_corners([S(np.sqrt(2) * np.linalg.cholesky(P) @ [np.cos(q), np.sin(q)]) for q in a])
        dots = lambda M, col: VGroup(*[Dot(S(s * M[:, i]), radius=.13, color=col) for i in range(2) for s in (1, -1)])      # noqa: E731
        led = self.ledger(self.TX, callout("Triangular, quick to calculate", CYAN, 28, head="Cholesky factor"), callout("Main axes of the ellipse", AMBER, 28, head="Eigenvectors"), callout("Mean and covariance", OKAY, 28, head="Equal for both sets"), gap=0.6)
        self.show([ring, Dot(c, radius=.13, color=OKAY)])
        t.at("Usually the Cholesky factor", dots(L, CYAN), led[0])
        t.at("Another possibility uses", dots(E, AMBER), led[1])
        t.at("The points are different", led[2])

    def p_points_5(self, t):
        self.steps(t, (("", callout("Slightly different results of the two sets", CYAN, 28, head="After a nonlinear function")), ("The order of the", callout("Influences the Cholesky factor", AMBER, 28, head="Order of the states")), ("If you compare your", callout("Same square root, here the lower Cholesky factor", OKAY, 28, head="Comparison with a reference"))), gap=0.7)

    def p_points_6(self, t):
        n = np.arange(1, 21)
        assert 3.8 < np.sqrt(15) < 4
        p = Plot(self.FIG, (0, 20), (0, 5), "Number of states", "Distance of the points in σ", [0, 5, 10, 15, 20], [0, 1, 2, 3, 4, 5])
        led = self.ledger(self.TXT, eq(r"\sqrt{n}\;\sigma", size=54, color=AMBER, cap="Scaling one"), callout("Almost 4 σ", ERR, 28, head="15 states"), callout("Parameter for the distance", OKAY, 28, head="Consequence"), gap=0.6)
        self.show([p, p.dots(n, np.sqrt(n), CYAN, .07), led[0]])
        t.at("For fifteen states", p.dots([15], [np.sqrt(15)], ERR, .14), led[1])
        t.at("This is the reason", led[2])

    def p_points_7(self, t):
        self.steps(t, (("", callout("Only for a positive definite covariance", CYAN, 28, head="Cholesky factor")), ("If rounding errors", callout("Calculation stops, software must react", ERR, 28, head="Rounding errors")), ("a symmetric matrix after", bullet("Symmetric matrix after each step", size=28)), ("filters that propagate", bullet("Filter that propagates the square root", size=28))), gap=0.55)

    def p_points_8(self, t):
        self.steps(t, (("", callout("Mean and two points per state", CYAN, 29)), ("The offsets are", eq(r"\mathbf L\,\mathbf L^T = (n + \lambda)\,\mathbf P", size=54, color=AMBER)), ("The calculation requires", callout("Positive definite covariance required", ERR, 29))), self.KEY, 0.65)

    # -- 3 weights ------------------------------------------------------------------------------------------------------------
    def p_weights_1(self, t):
        self.steps(t, (("All outer points have", eq(r"W_i = \frac{1}{2(n + \lambda)}", size=52, cap="Outer points")), ("The centre has the", eq(r"W_0^m = \frac{\lambda}{n + \lambda}", size=52, color=AMBER, cap="Centre, for the mean")), ("a correction with", eq(r"W_0^c = W_0^m + 1 - \alpha^2 + \beta", size=52, color=AMBER, cap="Centre, for the covariance"))), gap=0.55, show=())

    def p_weights_2(self, t):
        g = np.random.default_rng(3)
        for par in ((.3, 1.2, .4), (1e-3, 2, 0), (1, .5, 3)):
            A = g.normal(size=(4, 4))
            X, wm, wc = points(np.arange(4.0), A @ A.T, par)
            y, C, _ = moments(X, wm, wc)
            assert abs(wm.sum() - 1) < 1e-8 and np.allclose(y, np.arange(4), atol=1e-6) and np.allclose(C, A @ A.T, atol=1e-4)
        self.steps(t, (("", eq(r"\sum_j W_j^m = 1", size=52, color=AMBER, cap="Weights for the mean")), ("The weighted mean of", callout("Original mean and original covariance", OKAY, 28, head="Weighted points")), ("This is valid for", callout("For every choice of the parameters", CYAN, 28)), ("it is the first", callout("First test of the program", AMBER, 28))), gap=0.45)

    def p_weights_3(self, t):
        self.steps(t, (("", eq(r"\lambda = \alpha^2\,(n + \kappa) - n", size=62, color=AMBER)), ("Alpha determines the distance", callout("Distance of the points from the mean", CYAN, 28, head="α")), ("Kappa is a second", callout("Second scaling parameter, usually zero", CYAN, 28, head="κ"))), gap=0.7)

    def p_weights_4(self, t):
        _, wm, _ = points(np.zeros(4), np.eye(4), (1e-3, 2, 0))
        assert abs(wm[0] / -1e6 - 1) < 1e-5 and abs(wm.sum() - 1) < 1e-6
        self.steps(t, (("", callout("Points very close to the mean", CYAN, 28, head="α = 0.001")), ("the method behaves like", callout("Similar to a numerical differentiation", CYAN, 28)), ("The centre has a", eq(r"W_0^m \approx -10^6", size=56, color=ERR, cap="Weight of the centre")), ("The sum is still", callout("Sum 1: difference between very large numbers", ERR, 28))), gap=0.5)

    def p_weights_5(self, t):
        X, wm, _ = points(X0, P0, (1e-3, 2, 0))
        Y, f = np.hypot(X[:, 0], X[:, 1]), np.float32
        s = f(0)
        for w, x in zip(wm, X):
            s = f(s + f(w) * f(np.hypot(f(x[0]), f(x[1]))))
        import math
        exact = math.fsum(wm * Y)
        assert round(exact) == 1806 and round(float(s)) == 1824 and abs(wm @ Y - exact) < 1e-6, (exact, s)
        tab = self._table(["Arithmetic, α = 0.001", "Expected distance"], [["Correct value", "1806 m"], ["Single precision", "1824 m"], ["Double precision", "1806 m"]], align="lr", size=30, dy=.95, width=12.0, colors={1: ERR, 2: OKAY}, at=(-6.0, 2.2))
        self.show([tab.head])
        t.at("The correct value is", tab.r[0])
        t.at("The program gives", tab.r[1])
        t.at("With double precision", tab.r[2])
        t.at("On a processor with", callout("Single precision: larger α", AMBER, 28)(12.0).move_to([0, -2.5, 0]))

    def p_weights_6(self, t):
        self.steps(t, (("", callout("Weighted sum of squares with a negative weight", ERR, 28, head="Covariance")), ("rounding errors can give", callout("Not positive definite: no Cholesky factor", ERR, 28, head="Rounding errors")), ("The report describes", callout("Covariance around the central point", OKAY, 28, head="Modified form"))), gap=0.7)

    def p_weights_7(self, t):
        self.steps(t, (("", callout("Only in the covariance weight of the centre", CYAN, 28, head="β")), ("For a normal distribution", eq(r"\beta = 2", size=60, color=AMBER, cap="Suggested for a normal distribution")), ("In your derivation", callout("Variance of a squared variable: α, β, κ", ERR, 28, head="Your derivation"))), gap=0.7)

    def p_weights_8(self, t):
        a = [flyby("ukf", (v, 2.0, 0.0), steps=1)[0][0].mean() for v in (1.0, .5, 1e-3)]
        assert [round(v, 1) for v in a] == [3.5, 4.9, 7.8], a
        tab = self._table(["α, with β = 2, κ = 0", "Average NEES after the first measurement"], [["1", "3.5"], ["0.5", "4.9"], ["0.001", "7.8"]], align="lr", size=28, dy=.95, width=12.8, colors={0: OKAY, 2: ERR}, at=(-6.4, 2.2))
        self.show([])
        t.at("With a beta of", tab.head)
        t.at("It is three and", tab.r[0])
        t.at("four point nine for", tab.r[1])
        t.at("seven point eight for", tab.r[2])
        t.at("The choice therefore belongs", callout("Document and test the parameters", CYAN, 28)(12.8).move_to([0, -2.5, 0]))

    def p_weights_9(self, t):
        self.steps(t, (("", callout("Mean and covariance correct for all parameters", OKAY, 29)), ("Alpha controls the distance", callout("α: distance. β: distribution. κ: usually 0", CYAN, 29)), ("A very small alpha", callout("Very small α: double precision", ERR, 29))), self.KEY, 0.7)

    # -- 4 transform ----------------------------------------------------------------------------------------------------------
    def p_trans_1(self, t):
        n = [node(s, 3.7, 1.35, c, sub=u, at=(x, .9, 0), size=25) for s, u, c, x in (("1  Sigma points", "mean and covariance", CYAN, -4.6), ("2  Function", "at each point", AMBER, 0), ("3  Weighted sums", "mean and covariance", OKAY, 4.6))]
        self.show([])
        t.at("First", n[0])
        t.at("Second", link(n[0], n[1]), n[1])
        t.at("Third", link(n[1], n[2]), n[2])
        t.at("The function can change", callout("4 states → 2 measured quantities", CYAN, 28, head="Dimension")(12.9).move_to([0, -1.6, 0]))

    def p_trans_2(self, t):
        self.steps(t, (("", callout("Weighted sum of the transformed points", CYAN, 28, head="Mean")), ("For the new covariance", callout("Weighted sum of deviation times transposed deviation", CYAN, 28, head="Covariance")), ("You write these sums", callout("Formulas: your work. Program: matrix products, no loop", AMBER, 28))), gap=0.7)

    def p_trans_3(self, t):
        self.steps(t, (("", eq(r"\mathbf P_{xy} \in \mathbb R^{n \times m}", size=54, color=AMBER, cap="Cross covariance: n states, m outputs")), ("In the extended filter", eq(r"\mathbf P\,\mathbf H^T", size=54, cap="Same role in the extended filter")), ("The cross covariance therefore", callout("Average slope over the range of the points", CYAN, 28))), gap=0.6)

    def _arc(self, box=None):
        """Lateral position to the right, position along the line of sight upwards (scale enlarged)."""
        return Plot(box or self.FIG, (-600, 600), (1690, 1825), "Lateral position, m", "Position along the line of sight, m", [-500, 0, 500], [1700, 1750, 1800])

    def _cloud(self, p, n=2000):
        Z = arc()[:6000]
        Z = Z[(abs(Z[:, 1]) < 600) & (Z[:, 0] > 1690) & (Z[:, 0] < 1825)][:n]
        return p.dots(Z[:, 1], Z[:, 0], DIM, .02)

    def p_trans_4(self, t):
        p = self._arc()
        led = self.ledger(self.TXT, callout("1800 m, σ = 2 m", CYAN, 28, head="Distance"), callout("σ = 5°", CYAN, 28, head="Direction"), callout("Curved arc", ERR, 28, head="Possible positions"), gap=0.6)
        self.show([])
        t.at("The position is calculated", led[0])
        t.at("a direction with an", led[1])
        t.at("The figure shows two", p, self._cloud(p))
        t.at("They lie on", led[2])

    def _ut(self):
        X, wm, wc = points(POLAR, SPREAD)
        Y = place(X)
        m, C, _ = moments(Y, wm, wc)
        return Y, m, C

    def p_trans_5(self, t):
        Y, m, _ = self._ut()
        true = 1800 * np.exp(-(5 * D) ** 2 / 2)
        assert abs(arc()[:, 0].mean() - true) < .06 and round(1800 - true, 1) == 6.8 and abs(m[0] - true) < .01, (true, m)
        p = self._arc()
        led = self.ledger(self.TXT, callout("End of the measured line", ERR, 28, head="Mean, extended filter"), callout("6.8 m closer to the sensor", AMBER, 28, head="True mean"), callout("Error < 1 cm with 5 points", OKAY, 28, head="Unscented transform"), gap=0.6)
        self.show([p, self._cloud(p)])
        t.at("at the end of", p.dots([0], [1800], ERR, .13), led[0])
        t.at("The true mean lies", p.dots([0], [true], AMBER, .13), led[1])
        t.at("The unscented transform with", p.dots(Y[:, 1], Y[:, 0], OKAY, .1), led[2])

    def p_trans_6(self, t):
        _, _, C = self._ut()
        a, b = arc()[:, 0].std(), np.sqrt(C[0, 0])
        assert round(a) == 10 and round(b) == 12, (a, b)
        tab = self._table(["Standard deviation along the line of sight", ""], [["Linear model", "2 m"], ["Real value", "10 m"], ["Unscented transform, α = 1", "12 m"]], align="lr", size=30, dy=.95, width=12.4, colors={0: ERR, 2: OKAY}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("the linear model gives", tab.r[0])
        t.at("the real value is", tab.r[1])
        t.at("The unscented transform with", tab.r[2])
        t.at("This is a little", callout("Slightly too large: on the safe side", CYAN, 28)(12.4).move_to([0, -2.5, 0]))

    def p_trans_7(self, t):
        Y, m, C = self._ut()
        lin = np.diag([4.0, (1800 * 5 * D) ** 2])
        a, b = nees(arc(), POLAR, lin), nees(arc(), m, C)
        assert round(a) == 37 and round(b, 1) == 1.7, (a, b)
        p = self._arc()
        q = np.linspace(0, 2 * np.pi, 181)
        ring = lambda c, S, col, sw: p.line(c[1] + 2 * np.sqrt(S[1, 1]) * np.cos(q), c[0] + 2 * np.sqrt(S[0, 0]) * np.sin(q), col, sw)      # noqa: E731
        led = self.ledger(self.TXT, callout("Average NEES 37", ERR, 28, head="Linearisation"), callout("Average NEES 1.7", OKAY, 28, head="Unscented transform"), callout("2", CYAN, 28, head="Expected value"), gap=0.6)
        self.show([p, self._cloud(p), ring(POLAR, lin, ERR, 4), led[0]])
        t.at("with an expected value", led[2])
        t.at("The unscented transform gives", ring(m, C, OKAY, 5), led[1])

    def p_trans_8(self, t):
        self.steps(t, (("", callout("Points, function, weighted sums", CYAN, 29)), ("It supplies the mean", callout("Mean, covariance, cross covariance", CYAN, 29)), ("In the example", callout("No systematic error, realistic uncertainty", OKAY, 29))), self.KEY, 0.7)

    # -- 5 accuracy -----------------------------------------------------------------------------------------------------------
    def p_exact_1(self, t):
        self.steps(t, (("", eq(r"\mathbf y = \mathbf M\,\mathbf x + \mathbf c", size=58, cap="Linear function")), ("The mean", callout("Mean, covariance and cross covariance exact", OKAY, 28, head="Result")), ("for every choice", callout("For every choice of the parameters", CYAN, 28)), ("In this case", callout("Equal to the linear Kalman filter", CYAN, 28))), gap=0.5)

    def p_exact_2(self, t):
        e = eq(r"E\{y\} = h(\bar{\mathbf x}) + \frac{1}{2} \sum_{i,j} \frac{\partial^2 h}{\partial x_i\,\partial x_j}\,P_{ij} + \dots", size=56, color=AMBER, cap="Taylor series of the mean")(12.4).move_to([0, 1.4, 0])
        tab = self._table(["", "First term", "Second term"], [["Extended filter", "yes", "no"], ["Unscented transform", "yes", "yes"]], align="lll", size=28, dy=.85, width=12.4, colors={0: ERR, 1: OKAY}, at=(-6.2, -.4))
        self.show([e])
        t.at("The unscented transform reproduces", tab.head, tab.r[1])
        t.at("The extended filter contains", tab.r[0])

    def p_exact_3(self, t):
        m = self._range()[0]
        s = 100 ** 2 / (2 * 1800)
        assert round(s, 2) == 2.78 and 1.5e-3 < m - s < 2.5e-3, (m, s)
        self.steps(t, (("", eq(r"\frac{\sigma_\perp^2}{2\,r} = \frac{(100\,\mathrm m)^2}{2 \cdot 1800\,\mathrm m} = 2.78\ \mathrm m", size=54, color=AMBER, cap="Second term for a distance")), ("This is the systematic", callout("Systematic error of the extended filter", ERR, 28)), ("The terms of higher", callout("Terms of higher order: 2 mm", OKAY, 28))), gap=0.65)

    def p_exact_4(self, t):
        g = np.random.default_rng(8)
        for par in (USUAL, (.4, 1, .7)):
            A, M, x = g.normal(size=(3, 3)), g.normal(size=(3, 3)), g.normal(size=3)
            X, wm, _ = points(x, A @ A.T, par)
            assert abs(wm @ np.einsum("ij,jk,ik->i", X, M, X) - x @ M @ x - np.trace(M @ A @ A.T)) < 1e-9
        self.steps(t, (("", eq(r"y = \mathbf x^T\,\mathbf M\,\mathbf x", size=54, cap="Quadratic function")), ("The mean from the", callout("Exact for all parameters", OKAY, 28, head="Mean of the unscented transform")), ("The exact value contains", eq(r"E\{y\} = \bar{\mathbf x}^T\,\mathbf M\,\bar{\mathbf x} + \operatorname{tr}(\mathbf M\,\mathbf P)", size=54, color=AMBER, cap="Exact value for the test"))), gap=0.6)

    def p_exact_5(self, t):
        self.steps(t, (("", callout("Symmetric points: all odd moments are zero", CYAN, 28, head="Moments")), ("For a skewed distribution", callout("Wrong for a skewed distribution", ERR, 28)), ("The covariance is also", callout("Accurate up to the second order, depends on the parameters", AMBER, 28, head="Covariance"))), gap=0.7)

    def p_exact_6(self, t):
        self.steps(t, (("", callout("Mean and covariance, not the shape", CYAN, 28, head="Result of the transform")), ("If the next step", callout("Normal distribution assumed again: approximation", AMBER, 28, head="Next step")), ("Several strongly nonlinear steps", callout("Several nonlinear steps without a measurement: critical", ERR, 28))), gap=0.7)

    def p_exact_7(self, t):
        tab = self._table(["Test", "Checks"], [["Linear function", "points and weights"], ["Quadratic function", "mean"], ["Real function", "comparison with random samples"]], align="ll", size=30, dy=.95, width=12.4, colors={}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("A linear function", tab.r[0])
        t.at("A quadratic function", tab.r[1])
        t.at("Finally", tab.r[2])
        t.at("Do this with", callout("Use the largest covariance of the application", AMBER, 28)(12.4).move_to([0, -2.5, 0]))

    def p_exact_8(self, t):
        self.steps(t, (("", callout("Linear function: exact", OKAY, 29)), ("The mean is correct", callout("Mean up to the second order, quadratic functions exact", OKAY, 29)), ("Errors of higher order", callout("Higher orders and the shape aren't transferred", ERR, 29))), self.KEY, 0.7)

    # -- 6 filter -------------------------------------------------------------------------------------------------------------
    def p_filter_1(self, t):
        self.steps(t, (("In the prediction", eq(r"\boldsymbol{\mathcal X}_j^- = f(\boldsymbol{\mathcal X}_j)", size=54, color=AMBER, cap="Prediction of every point")), ("For an orbit", callout("One numerical integration for each point", CYAN, 28, head="Orbit")), ("The weighted mean is", callout("Weighted mean, weighted covariance + Q", OKAY, 28, head="Predicted state"))), gap=0.65)

    def p_filter_2(self, t):
        self.steps(t, (("", callout("Prediction of the Kalman filter already exact", OKAY, 28, head="Linear motion model")), ("The transform would give", callout("Same result with more effort", CYAN, 28, head="Unscented prediction")), ("a filter can combine", callout("Linear prediction, unscented update", AMBER, 28, head="Combination, used in the lesson"))), gap=0.7)

    def p_filter_3(self, t):
        n = [node(s, 2.95, 1.35, c, sub=u, at=(x, .9, 0), size=23) for s, u, c, x in (("Prediction", "with Q", CYAN, -5.1), ("New points", "from mean, P", AMBER, -1.7), ("Function h", "at each point", AMBER, 1.7), ("Result", "ẑ, covariances", OKAY, 5.1))]
        self.show([n[0], link(n[0], n[1]), n[1]])
        t.at("This is necessary because", callout("The old points don't contain the process noise", ERR, 28)(12.9).move_to([0, -1.6, 0]))
        t.at("The points are transformed", link(n[1], n[2]), n[2])
        t.at("The result is", link(n[2], n[3]), n[3])

    def p_filter_4(self, t):
        self.steps(t, (("", eq(r"\mathbf S = \mathbf P_{zz} + \mathbf R", size=54, cap="Covariance of the innovation")), ("The gain is", eq(r"\mathbf K = \mathbf P_{xz}\,\mathbf S^{-1}", size=56, color=AMBER, cap="Gain")), ("The state is corrected", eq(r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + \mathbf K\,(\mathbf z - \hat{\mathbf z})", size=54, cap="Correction"))), gap=0.55)

    def p_filter_5(self, t):
        self.steps(t, (("", eq(r"\mathbf P^+ = \mathbf P^- - \mathbf K\,\mathbf S\,\mathbf K^T", size=60, color=AMBER, cap="Covariance after the update")), ("The Joseph form", callout("No Jacobian matrix, no Joseph form", CYAN, 28)), ("The result should therefore", callout("Make symmetric, monitor the eigenvalues", OKAY, 28, head="Rounding errors"))), gap=0.7)

    def p_filter_6(self, t):
        tab = self._table(["Extended filter", "Unscented filter"], [["h(x) at the estimate", "weighted mean of the points"], ["H P Hᵀ", "weighted covariance"], ["P Hᵀ", "cross covariance"]], align="ll", size=29, dy=.95, width=12.6, colors={}, at=(-6.3, 2.2))
        self.show([tab.head])
        t.at("The products with the", *tab.r)
        t.at("For a linear measurement", callout("Same result as the linear Kalman filter: first test", OKAY, 28, head="Linear measurement")(12.6).move_to([0, -2.4, 0]))

    def p_filter_7(self, t):
        self.steps(t, (("", callout("Repeat the update at the improved estimate", CYAN, 28, head="Iterated form")), ("The report uses this", callout("Reconstruction of trajectories, with a smoother", CYAN, 28, head="Application")), ("The gain is recalculated", callout("New points and new gain until the change is small", AMBER, 28, head="Iteration"))), gap=0.7)

    def p_filter_8(self, t):
        self.steps(t, (("", callout("Points through f, add Q. New points through h, add R", CYAN, 29)), ("The gain is", eq(r"\mathbf K = \mathbf P_{xz}\,\mathbf S^{-1}", size=56, color=AMBER)), ("for linear models", callout("Linear models: result of the linear Kalman filter", OKAY, 29))), self.KEY, 0.65)

    # -- 7 comparison ---------------------------------------------------------------------------------------------------------
    def p_comp_1(self, t):
        a, b = flyby("ekf")[0].mean(1), flyby()[0].mean(1)
        assert round(a[0]) == 13 and round(b[0], 1) == 3.5, (a[0], b[0])
        tab = self._table(["After the first measurement", "Average NEES"], [["Expected value", "4"], ["Extended filter", "13"], ["Unscented filter", "3.5"]], align="lr", size=30, dy=.95, width=12.0, colors={1: ERR, 2: OKAY}, at=(-6.0, 2.2))
        self.show([callout("200 flybys, same random numbers", CYAN, 28, head="Simulation of lecture 6.1")(12.0).move_to([0, -2.4, 0])])
        t.at("the average NEES of", tab.head, tab.r[0], tab.r[1])
        t.at("The unscented filter has", tab.r[2])

    def p_comp_2(self, t):
        a, b = flyby("ekf")[0].mean(1), flyby()[0].mean(1)
        x = np.arange(N) * DT / 60
        k = int(np.argmax(a < 4.4014))
        assert 4.5 <= x[k] < 5 and b.min() > 3.45 and b.max() < 4.25 and abs(a[37:] - b[37:]).max() < .1, (x[k], b.min(), b.max(), abs(a[37:] - b[37:]).max())
        p = Plot(self.FIG, (0, 10), (0, 14), "Time, min", "Average NEES of 200 flybys", [0, 2, 4, 6, 8, 10], [0, 4, 8, 12])
        led = self.ledger(self.TXT, callout("Correct after almost 5 minutes", ERR, 28, head="Extended filter"), callout("3.5 to 4.2 all the time", OKAY, 28, head="Unscented filter"), callout("No difference", CYAN, 28, head="After 6 minutes"), gap=0.6)
        self.show([p, p.line([0, 10], [4, 4], DIM, 3, dash=True)])
        t.at("The extended filter needs", p.line(x, a, ERR, 5), led[0])
        t.at("The unscented filter remains", p.line(x, b, OKAY, 5), led[1])
        t.at("After six minutes", led[2])

    def p_comp_3(self, t):
        a, b = (flyby(k, sr=.5)[0][0].mean() for k in ("ekf", "ukf"))
        assert 90 < a < 97 and round(b, 1) == 3.5, (a, b)
        tab = self._table(["Noise of the range finder", "Extended filter", "Unscented filter"], [["2 m", "13", "3.5"], ["0.5 m", "93", "3.5"]], align="lrr", size=29, dy=1.1, width=12.8, colors={1: AMBER}, at=(-6.4, 1.9))
        self.show([tab.head, tab.r[0]])
        t.at("With a noise of", tab.r[1])
        t.at("The method therefore tolerates", callout("Large initial uncertainty and precise sensor: tolerated", OKAY, 28)(12.8).move_to([0, -1.8, 0]))

    def p_comp_4(self, t):
        r = lambda v: float(np.sqrt((v[0] ** 2).mean()))                                           # noqa: E731
        v = {k: (r(flyby(k)[1]), r(flyby(k)[2])) for k in ("ekf", "ukf", "iterated")}
        assert round(v["ekf"][0]) == 8 and round(v["ukf"][0]) == 8 and round(v["ekf"][1], 1) == 3.7 and round(v["ukf"][1], 1) == 9.5 and round(v["iterated"][0], 1) == 3.6 and round(v["iterated"][1], 1) == 3.7, v
        tab = self._table(["Position after the first measurement", "Real error", "Calculated σ"], [["Extended filter", "8.5 m", "3.7 m"], ["Unscented filter", "8.1 m", "9.5 m"], ["Iterated extended filter", "3.6 m", "3.7 m"]], align="lrr", size=28, dy=.95, width=12.8, colors={0: ERR, 2: OKAY}, at=(-6.4, 2.2))
        assert round(v["ekf"][0], 2) in (8.45, 8.46) and round(v["ukf"][0], 1) == 8.1, v
        self.show([tab.head])
        t.at("both filters have a", tab.r[0], tab.r[1])
        t.at("The iterated extended filter", tab.r[2])

    def p_comp_5(self, t):
        self.steps(t, (("", callout("Three-component attitude error", CYAN, 28, head="State")), ("Crassidis and Markley", callout("Unscented quaternion estimator, USQUE", AMBER, 28, head="Published filter")), ("The sigma points are", callout("Small rotations, multiplied into the estimate", CYAN, 28, head="Sigma points")), ("After the update", callout("Error reset to zero", OKAY, 28))), gap=0.42)

    def p_comp_6(self, t):
        e = attitude()
        s = (e[600] > 1).mean()
        assert .01 <= s <= .03, s
        x = np.arange(0, 601, 5) / 60
        p = Plot(self.FIG, (0, 10), (-2, 2.3), "Time, min", "Attitude error of 40 runs, °", [0, 2, 4, 6, 8, 10], [-2, -1, 0, 1, 2], logy=True)
        c = VGroup(*[p.line(x, np.maximum(e[::5, i], .011), ERR if e[600, i] > 1 else OKAY, 2) for i in range(40)])
        led = self.ledger(self.TXT, callout("30° per axis", CYAN, 28, head="Initial error"), callout("28 % above 1°", ERR, 28, head="Extended, 10 min"), callout("2 % above 1°", OKAY, 28, head="Unscented, 10 min"), gap=0.6)
        self.show([p])
        t.at("The initial error is", led[0])
        t.at("After ten minutes", led[1])
        t.at("With the unscented filter", c, p.line([0, 10], [1, 1], AMBER, 3, dash=True), led[2])

    def p_comp_7(self, t):
        tab = self._table(["Initial error", "Extended filter", "Unscented filter"], [["Up to 160°, time to 0.1°", "almost 8 h", "< 30 min"], ["Small", "same result", "same result"]], align="lll", size=29, dy=1.1, width=12.8, colors={}, at=(-6.4, 1.9))
        self.show([tab.head])
        t.at("The extended filter needed", tab.r[0])
        t.at("With good initial values", tab.r[1], callout("Difference below 1 µrad", OKAY, 28, head="Good initial values")(12.8).move_to([0, -1.8, 0]))

    def p_comp_8(self, t):
        self.steps(t, (("", callout("Only with a large uncertainty", CYAN, 28, head="Advantage of the unscented filter")), ("In normal operation", callout("Same result", CYAN, 28, head="Normal operation")), ("According to this survey", callout("Multiplicative extended filter for the great majority", OKAY, 28, head="Attitude applications"))), gap=0.7)

    def p_comp_9(self, t):
        self.steps(t, (("", callout("Consistent with a large initial uncertainty", OKAY, 29)), ("With small errors", callout("Small errors: no difference", CYAN, 29)), ("Consistency doesn't mean", callout("Compare consistency and accuracy", AMBER, 29))), self.KEY, 0.7)

    # -- 8 implementation -----------------------------------------------------------------------------------------------------
    def p_impl_1(self, t):
        tab = self._table(["15 states, per cycle", "Function calls"], [["Prediction", "31 integrations of the orbit"], ["Update", "31 evaluations of h"], ["Cholesky factor", "small in comparison"]], align="ll", size=30, dy=.95, width=12.4, colors={0: AMBER}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("With fifteen states", tab.r[0])
        t.at("each update needs", tab.r[1])
        t.at("The Cholesky factor is", tab.r[2])
        t.at("If the function is", callout("Expensive function: check the feasibility on board", ERR, 28)(12.4).move_to([0, -2.5, 0]))

    @staticmethod
    def _limit():
        X, wm, wc = points(np.array([-1000.0, 0, 0, -5]), np.diag([1.0, 1, 1e-4, 1e-4]))
        a = measure(X)[:, 1:]
        y, C, _ = moments(a, wm, wc)
        b = a[:1] + half(a - a[:1])
        z, B, _ = moments(b, wm, wc)
        return y[0] / D, np.sqrt(C[0, 0]) / D, z[0] / D, np.sqrt(B[0, 0]) / D

    def p_impl_2(self, t):
        m, s, *_ = self._limit()
        assert round(m) == 135 and s > 100, (m, s)
        c = np.array([-4.0, -.3, 0])
        ray = lambda a, col, r=2.1: arrow2(c, c + r * np.array([np.cos(a * D), np.sin(a * D), 0]), col, 5)      # noqa: E731
        led = self.ledger((-.8, 6.75, -3.0, 2.3), callout("Almost +180° and almost −180°", CYAN, 28, head="Directions of the points"), callout("135°", ERR, 28, head="Weighted mean"), callout("More than 100°", ERR, 28, head="Standard deviation"), gap=0.6)
        self.show([Circle(radius=2.1, color=FAINT, stroke_width=3).move_to(c), label("±180°", DIM, 22).move_to(c + np.array([-1.5, -.45, 0]))])
        t.at("Some points then have", ray(176, CYAN), ray(184, CYAN), led[0])
        t.at("The weighted sum gives", ray(m, ERR), led[1])
        t.at("a standard deviation", led[2])

    def p_impl_3(self, t):
        *_, m, s = self._limit()
        assert abs(m - 180) < .01 and s < .1, (m, s)
        self.steps(t, (("", callout("Measurement ignored, uncertainty far too large", ERR, 28, head="Effect")), ("The solution uses", callout("Direction of the central point", OKAY, 28, head="Reference")), ("All other directions", callout("Difference, reduce to half a turn, average", CYAN, 28, head="Other points")), ("The innovation must", callout("Same reduction for the innovation", CYAN, 28))), gap=0.4)

    def p_impl_4(self, t):
        q = [np.array([0, 0, np.sin(a * D / 2), np.cos(a * D / 2)]) for a in (-30, 30)]
        assert round(float(np.linalg.norm(sum(q) / 2)), 3) == .966
        self.steps(t, (("", eq(r"\Big\|\tfrac{1}{2}(\mathbf q_1 + \mathbf q_2)\Big\| = 0.966", size=56, color=AMBER, cap="Attitudes that differ by 60°")), ("The filter should therefore", callout("Error vectors, quaternion only as the reference", OKAY, 28, head="Attitude")), ("The same applies", callout("Every state with a constraint", CYAN, 28))), gap=0.65)

    def p_impl_5(self, t):
        self.steps(t, (("", label("Points outside the valid range", ERR, 28, weight="BOLD")), ("A mass can become", bullet("Negative mass", size=28)), ("an altitude can be", bullet("Altitude below the surface", size=28)), ("or a friction coefficient", bullet("Friction coefficient with the wrong sign", size=28)), ("The function must handle", callout("Handle such inputs or reduce the distance", OKAY, 28, head="Measure"))), gap=0.42)

    def p_impl_6(self, t):
        x = np.linspace(-4, 4, 241)
        g = lambda m, s: np.exp(-(x - m) ** 2 / 2 / s ** 2) / s                                    # noqa: E731
        y = g(-2, .55) + g(2, .55)
        p = Plot(self.FIG, (-4, 4), (0, 2.4), "State", "Probability density", [], [])
        led = self.ledger(self.TXT, callout("One mean, one covariance", CYAN, 28, head="Filter"), callout("Mean between the peaks: wrong", ERR, 28, head="Two peaks"), callout("Many random samples", AMBER, 28, head="Particle filter"), gap=0.6)
        self.show([p, led[0]])
        t.at("If a distribution has", p.line(x, y, CYAN, 5))
        t.at("the mean lies between", p.line([0, 0], [0, 2.1], ERR, 4, dash=True), p.tag("mean", 0, 2.1, ERR), led[1])
        t.at("Particle filters represent", led[2])

    def p_impl_7(self, t):
        self.steps(t, (("", label("Not corrected by the method", ERR, 28, weight="BOLD")), ("A bias that isn't", bullet("Bias that isn't in the state", size=28)), ("a wrong time stamp", bullet("Wrong time stamp, mounting error", size=28)), ("The normalised innovations must", callout("Monitor the innovations, reject wrong measurements", OKAY, 28, head="Still necessary"))), gap=0.55)

    def p_impl_8(self, t):
        self.steps(t, (("", callout("Effort: number of function calls", CYAN, 29)), ("Average angles relative", callout("Angles: reference. Attitudes: error vectors", CYAN, 29)), ("The distribution must have", callout("One peak, correct models and noise parameters", ERR, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("No Jacobian matrices", OKAY, 28, head="Unscented transform")), ("Two n plus one", callout("2n + 1 points through the exact function", CYAN, 28, head="Sigma points")), ("Alpha controls their distance", callout("Very small α: double precision", ERR, 28, head="Distance α"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Linear: exact. Quadratic: mean exact", OKAY, 28, head="Accuracy")), ("The filter keeps", callout("Prediction and update as before", CYAN, 28, head="Structure")), ("The cross covariance takes", eq(r"\mathbf P_{xz} \;\text{ instead of }\; \mathbf P\,\mathbf H^T", size=52, color=AMBER))), gap=0.65)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Large uncertainty, precise sensors, start of the filter", OKAY, 28, head="Advantage")), ("With small errors", callout("Extended filter: same result, less effort", CYAN, 28, head="Small errors")), ("Angles and quaternions", callout("Reference for the average", AMBER, 28, head="Angles and quaternions"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Points, transform, update, comparison", CYAN, 28, head="Lesson")), ("This completes module six", callout("Module 6 complete", OKAY, 28)), ("Module seven uses", callout("Control: linear systems, stability, transfer functions", AMBER, 28, head="Module 7"))), gap=0.7)
