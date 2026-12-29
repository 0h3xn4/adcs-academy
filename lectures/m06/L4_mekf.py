"""m06.L4 Multiplicative EKF for attitude: the pictures (script: L4_mekf.script.md).

Not shown, because they are exercises of the course: the attitude part of the measurement sensitivity matrix, the process noise of one
step, the matrices of the error equation, the size of the covariance between attitude and bias, a reset with numbers, the consequence of a
reset with the other order of the product, the behaviour with only one vector sensor, and the answers of "Check yourself"."""

from functools import lru_cache

from scipy.linalg import solve_discrete_are
from scipy.stats import chi2

from adcs_academy.lecture_pro import *  # noqa: F403

D = np.pi / 180
SEC, HOUR = D / 3600, 3600.0
MEMS = (0.15 * D / 60, 1.0 * D / 3600 / 60)                                        # rad/√s, rad/s^1.5 (0.15 °/√h, 1 °/h per √h)
FOG = (0.01 * D / 60, 0.02 * D / 3600 / 60)
SUN, MAG = 0.5 * D, 2.0 * D
REF = np.array([[1.0, 0, 0], [.5, 3 ** .5 / 2, 0]])                                # 60° apart
STAR = np.array([.7, .7, 8.0]) * SEC                                               # star tracker, boresight along axis 3
ORBIT = np.array([0, -np.sqrt(398600.4415 / 6928.137 ** 3), 0])                    # rad/s, orbit of 550 km
BIAS = 0.1 * D


def turn(v):
    """Quaternion (scalar last) of a rotation vector."""
    a = np.linalg.norm(v, axis=-1, keepdims=True)
    return np.concatenate([np.sinc(a / 2 / np.pi) * v / 2, np.cos(a / 2)], -1)


def mul(p, q):
    """Product with A(p ⊗ q) = A(p) A(q)."""
    pv, ps, qv, qs = p[..., :3], p[..., 3:], q[..., :3], q[..., 3:]
    return np.concatenate([ps * qv + qs * pv - np.cross(pv, qv), ps * qs - (pv * qv).sum(-1, keepdims=True)], -1)


def inv(q):
    return q * np.array([-1.0, -1, -1, 1])


def rotate(q, x):
    """A(q) x for vectors along the last axis."""
    v, s = q[..., :3], q[..., 3:]
    return x - 2 * s * np.cross(v, x) + 2 * np.cross(v, np.cross(v, x))


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def step_noise(dt, sv, su, n=400):
    """Covariance of (angle error, change of the bias) of one axis: sum over many short intervals, no formula on purpose."""
    h, Q = dt / n, np.zeros((2, 2))
    for i in range(n):
        a = np.array([dt - (i + .5) * h, 1.0])
        Q += np.diag([sv ** 2 * h, 0]) + np.outer(a, a) * su ** 2 * h
    return Q


def transition(w, dt, n=40):
    """The six unit errors, moved by the error equation of the lecture (Runge-Kutta)."""
    f = lambda x: np.concatenate([-np.cross(w, x[:, :3]) - x[:, 3:], 0 * x[:, 3:]], 1)             # noqa: E731
    x, h = np.eye(6), dt / n
    for _ in range(n):
        a = f(x)
        b = f(x + h / 2 * a)
        c = f(x + h / 2 * b)
        x = x + h / 6 * (a + 2 * b + 2 * c + f(x + h * c))
    return x.T


def noise6(dt, sv, su):
    q, Q = step_noise(dt, sv, su), np.zeros((6, 6))
    for i in range(3):
        Q[np.ix_([i, i + 3], [i, i + 3])] = q * np.array([[1, -1], [-1, 1]])
    return Q


def slope(b, e=1e-5):
    """Change of a direction with a small rotation, by differences."""
    return np.stack([(rotate(turn(e * v), b) - rotate(turn(-e * v), b)) / (2 * e) for v in np.eye(3)], -1)


def static(q):
    J = 0
    for r, s in zip(REF, (SUN, MAG)):
        b = rotate(q, r)
        J = J + (np.eye(3) - b[..., :, None] * b[..., None, :]) / s ** 2
    return np.linalg.inv(J)


def phases(k):
    return "" if k == 0 else "v" if k < 600 else "s" if k < 1200 or k >= 1800 else ""


def flight(T, runs, seed, mode, gyro=MEMS, used=None, b0=BIAS, start=None, w=lambda k: ORBIT, delay=0.0, limit=None, jump=None):
    """Simulated flights with one step per second: attitude errors, bias errors, sigmas, normalised errors, normalised innovations."""
    g = np.random.default_rng(seed)
    N = lambda s=1.0: s * g.standard_normal((runs, 3))                                             # noqa: E731
    q, beta, bh, P = turn(N(3.0)), N(b0), np.zeros((runs, 3)), np.zeros((runs, 6, 6))
    P[:, 3:, 3:] = np.eye(3) * b0 ** 2
    P[:, :3, :3] = static(q) if start is None else np.eye(3) * start ** 2
    e = np.einsum("nij,nj->ni", np.linalg.cholesky(P[:, :3, :3]), N())
    qh, L, Q = mul(inv(turn(e)), q), np.linalg.cholesky(step_noise(1.0, *gyro)), noise6(1.0, *(used or gyro))
    cache, out = {}, []

    def update(qh, bh, P, y, H, R, ok=1.0):
        Ht = np.swapaxes(H, -1, -2)
        K = P @ Ht @ np.linalg.inv(H @ P @ Ht + R) * np.reshape(ok, (-1, 1, 1))
        d, J = (K @ y[..., None])[..., 0], np.eye(6) - K @ H
        P = J @ P @ np.swapaxes(J, -1, -2) + K @ R @ np.swapaxes(K, -1, -2)
        return unit(mul(np.concatenate([d[:, :3] / 2, np.ones((runs, 1))], -1), qh)), bh + d[:, 3:], P
    for k in range(T + 1):
        wt = w(k)
        if k:
            z = np.einsum("ij,njm->nim", L, g.standard_normal((runs, 2, 3)))
            measured, beta = wt + beta + z[:, 0], beta + z[:, 1]
            q, qh = mul(turn(np.tile(wt, (runs, 1))), q), mul(turn(measured - bh), qh)
            F = cache.setdefault(tuple(wt), None)
            if F is None:
                F = cache[tuple(wt)] = transition(wt, 1.0)
            P = F @ P @ F.T + Q
        nis, m = np.full(runs, np.nan), mode(k)
        if m == "v":
            for r, s in zip(REF, (SUN, MAG)):
                y, p = unit(rotate(q, r) + N(s)), rotate(qh, r)
                qh, bh, P = update(qh, bh, P, y - p, np.concatenate([slope(p), np.zeros((runs, 3, 3))], -1), s * s * np.eye(3))
        elif m == "s":
            z = mul(turn(N() * STAR - delay * wt), q)
            if jump and jump[0] == k:
                z = mul(turn(np.tile(jump[1], (runs, 1))), z)
            r = mul(z, inv(qh))
            y, R = 2 * r[:, :3] / r[:, 3:], np.diag(STAR ** 2)
            nis = np.einsum("ni,ni->n", y, np.linalg.solve(P[:, :3, :3] + R, y[..., None])[..., 0])
            qh, bh, P = update(qh, bh, P, y, np.tile(np.eye(3, 6), (runs, 1, 1)), R, (nis < limit) if limit else 1.0)
        r = mul(q, inv(qh))
        r = r * np.sign(r[:, 3:])
        x = np.concatenate([2 * r[:, :3] / r[:, 3:], beta - bh], -1)
        out.append((x[:, :3], x[:, 3:], np.sqrt(np.diagonal(P, axis1=1, axis2=2)), np.einsum("ni,ni->n", x, np.linalg.solve(P, x[..., None])[..., 0]), nis))
    return [np.array(a) for a in zip(*out)]


@lru_cache
def main():
    return flight(2100, 100, 5, phases)


def size(sig, a=0):
    """Root of the summed variances of three axes, averaged over the runs, in degrees."""
    return np.sqrt((sig[..., a:a + 3] ** 2).sum(-1).mean(-1)) / D


def settle(sensor, dt, gyro):
    """Steady state of one axis: angle error after the update and before it, arcsec, and bias error, °/h."""
    F, H, Q = np.array([[1.0, -dt], [0, 1]]), np.array([[1.0], [0]]), step_noise(dt, *gyro) * np.array([[1, -1], [-1, 1]])
    c = np.diag([1 / SEC, 1 / SEC * 60])                                              # better scaling
    F, Q = c @ F @ np.linalg.inv(c), c @ Q @ c
    M = solve_discrete_are(F.T, H, Q, np.array([[(sensor / SEC) ** 2]]))
    K = M[:, :1] / (M[0, 0] + (sensor / SEC) ** 2)
    P = M - K @ M[:1]
    return np.sqrt(P[0, 0]), np.sqrt(M[0, 0]), np.sqrt(P[1, 1]) / 60


def slew(k):
    return ORBIT + (np.array([0, .5 * D, 0]) - ORBIT) * np.clip(min((k - 300) / 10, (370 - k) / 10), 0, 1)


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 6   Nonlinear and attitude estimation   |   Lecture 4", CYAN, 24), para("Multiplicative EKF for attitude", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        g, s = node("Gyro", 3.4, 1.05, CYAN, sub="angular velocity", at=(-4.7, .1, 0), size=25), node("Attitude sensors", 3.4, 1.05, CYAN, sub="absolute attitude", at=(-4.7, -1.9, 0), size=25)
        f, o = node("Filter", 3.0, 1.3, AMBER, sub="multiplicative EKF", at=(0, -.9, 0), size=26), node("Attitude, gyro bias", 3.9, 1.3, OKAY, sub="with covariance", at=(4.7, -.9, 0), size=25)
        self.show([head])
        t.at("It combines a gyro", g, s, link(g, f), link(s, f), f)
        t.at("it estimates the attitude", link(f, o), o)

    def p_open_2(self, t):
        tab = self._table(["Source", "Advantage", "Disadvantage"], [["Integrated gyro", "smooth", "error grows without limit"], ["Static solution", "no drift", "noisy, two directions required"], ["Filter", "gyro: short term", "other sensors: long term"]], align="lll", size=28, dy=1.05, width=12.8, colors={2: OKAY}, at=(-6.4, 1.9))
        self.show([tab.head])
        t.at("The integral of the", tab.r[0])
        t.at("The static solution of", tab.r[1])
        t.at("A filter uses the", tab.r[2])

    def p_open_3(self, t):
        assert round(float(np.sqrt(np.trace(static(np.array([0, 0, 0, 1.0]))))) / D, 1) == 2.4
        self.steps(t, (("", label("Example: satellite after its restart", CYAN, 28, weight="BOLD")), ("The static solution has", callout("Total error 2.4°", AMBER, 28, head="Initial attitude")), ("The micromechanical gyro has", callout("Unknown bias, σ = 0.1°/s", ERR, 28, head="Gyro, MEMS")), ("For ten minutes only", callout("Sun sensor and magnetometer, then star tracker", CYAN, 28, head="Sensors"))), gap=0.45)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Extended Kalman filter, gyro model, quaternion product", CYAN, 28, head="Assumed")), ("the process noise of", bullet("Process noise of the attitude over one step", size=28)), ("the derivative of a", bullet("Derivative of a direction with respect to the attitude error", size=28)), ("These formulas aren't given", callout("Your derivations on paper", AMBER, 28, head="Not given here"))), gap=0.5)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("The first explains", "the second introduces", "Then follow the propagation", "the propagation of the covariance", "the measurement update", "and the reset", "The last two sections", "the monitoring in operation"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("define the error state", bullet("Define the error state", size=28)), ("propagate it with", bullet("Propagate it with gyro data", size=28)), ("update it with vector", bullet("Update it with vector sensors and a star tracker", size=28)), ("apply the reset correctly", bullet("Apply the reset correctly", size=28)), ("predict the accuracy", bullet("Predict the accuracy, check the consistency", size=28))), self.WIDE, 0.42)

    # -- 1 state --------------------------------------------------------------------------------------------------------------
    def p_state_1(self, t):
        self.steps(t, (("", eq(r"\mathbf x = \begin{bmatrix} \mathbf q \\ \boldsymbol\beta \end{bmatrix} \in \mathbb R^7", size=50, cap="Obvious state vector")), ("In the update", eq(r"\hat{\mathbf q}^+ = \hat{\mathbf q}^- + \mathbf K_q\,\boldsymbol\nu", size=54, color=AMBER, cap="Gain times innovation, added")), ("This addition is the", callout("Attitudes don't form a vector space", ERR, 28, head="Problem"))), gap=0.55)

    def p_state_2(self, t):
        o, R = np.array([-6.3, -2.7, 0]), 3.9
        a = 40 * D
        u, v = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0])
        assert round(float(np.hypot(1, .1)), 3) == 1.005
        arc = Arc(radius=R, start_angle=0, angle=92 * D, arc_center=o, color=DIM, stroke_width=4)
        led = self.ledger((0.2, 6.75, -3.0, 2.3), callout("Length of the sum: not 1", ERR, 28, head="Addition"), eq(r"\sqrt{1 + 0.1^2} = 1.005", size=46, color=AMBER, cap="Perpendicular correction of length 0.1"), callout("Justified only for a perpendicular correction", CYAN, 28, head="Normalisation afterwards"), gap=0.5)
        self.show([arc, label("length 1", DIM, 22).move_to(o + np.array([R + .2, .9, 0]), aligned_edge=LEFT), arrow2(o, o + R * u, CYAN, 6)])
        t.at("and the sum generally", arrow2(o + R * u, o + R * u + 1.7 * v, AMBER, 6), arrow2(o, o + R * u + 1.7 * v, ERR, 5), led[0])
        t.at("A correction of length", led[1])
        t.at("The result can be", led[2])

    def p_state_3(self, t):
        self.steps(t, (("", eq(r"E\{\hat{\mathbf q}\} = \mathbf q_{true}", size=52, cap="Estimate without bias")), ("The mean squared length", eq(r"E\{\|\hat{\mathbf q}\|^2\} = 1 + \operatorname{tr}(\mathbf P_{qq})", size=56, color=AMBER, cap="Mean squared length")), ("An unbiased estimate therefore", callout("Unbiased and of length 1: impossible with an error", ERR, 28, head="Contradiction"))), gap=0.55)

    @staticmethod
    @lru_cache
    def _ratio(s):
        q = turn(np.random.default_rng(1).standard_normal((100000, 3)) * s * D)
        w = np.linalg.eigvalsh(np.cov(q.T))
        return float(np.sqrt(w[-1] / w[0]))

    def p_state_4(self, t):
        r = [self._ratio(s) for s in (10, 1, .1)]
        assert round(r[0]) == 9 and round(r[1]) == 94 and 900 < r[2] < 960, r
        tab = self._table(["Attitude error per axis", "Largest σ / smallest σ"], [["10°", "9"], ["1°", "94"], ["0.1°", "940"]], align="lr", size=30, dy=.95, width=12.0, colors={2: ERR}, at=(-6.0, 2.2))
        self.show([callout("4 components, 3 degrees of freedom", CYAN, 28)(12.0).move_to([0, -2.4, 0])])
        t.at("so it hardly scatters", tab.head, tab.r[0])
        t.at("For an attitude error", tab.r[1])
        t.at("For a tenth of", tab.r[2])

    def p_state_5(self, t):
        s = np.logspace(-4, 1, 60)
        k = self._ratio(1)
        edge = k * np.sqrt(np.finfo(np.float32).eps)
        assert round(float(edge), 2) == .03, edge
        p = Plot(self.FIG, (-4, 1), (0, 13), "Attitude error per axis, °", "Ratio of the variances", [-4, -3, -2, -1, 0, 1], [0, 4, 8, 12], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("Ill conditioned, not exactly singular", ERR, 27, head="Covariance of q"), callout("Resolution exceeded below about 0.03°", AMBER, 27, head="Single precision"), callout("Far below this value", CYAN, 27, head="Star tracker"), gap=0.5)
        self.show([p, p.line(s, (k / s) ** 2, CYAN, 5), led[0]])
        t.at("For single precision numbers", p.line([1e-4, 10], [1 / np.finfo(np.float32).eps] * 2, AMBER, 3, dash=True), p.tag("single precision", 9, 1 / np.finfo(np.float32).eps * 6, AMBER, side=LEFT), led[1])
        t.at("A filter with a", led[2])

    def p_state_6(self, t):
        self.steps(t, (("", label("Methods for the additive form", CYAN, 28, weight="BOLD")), ("The quaternion is normalised", bullet("Normalise after each update", size=28)), ("or the constraint is", bullet("Include the constraint in the update", size=28)), ("or the attitude matrix", bullet("Define the attitude matrix independently of the length", size=28)), ("or the length is", bullet("Don't enforce the length", size=28)), ("None of them is", callout("None is completely satisfactory", ERR, 28))), gap=0.42)

    def p_state_7(self, t):
        self.steps(t, (("", callout("Additive correction: length violated", ERR, 29)), ("and the covariance of", callout("Covariance of four components: ill conditioned", ERR, 29)), ("The state of the", callout("Three components for three degrees of freedom", OKAY, 29))), self.KEY, 0.7)

    # -- 2 multiplicative error -----------------------------------------------------------------------------------------------
    def p_mult_1(self, t):
        e = eq(r"\mathbf q_{true} = \delta\mathbf q \otimes \hat{\mathbf q}", size=70, color=AMBER)(12).move_to([0, 1.5, 0])
        self.show([])
        t.at("The estimate is a", callout("Complete quaternion, every attitude", CYAN, 28, head="Estimate")(6.0).move_to([3.35, -.6, 0]))
        t.at("The deviation from it", callout("Small rotation", AMBER, 28, head="Error quaternion")(6.0).move_to([-3.35, -.6, 0]))
        t.at("The true quaternion is", e)
        t.at("A product of two", callout("Length of the product: always 1", OKAY, 28)(12.7).move_to([0, -2.3, 0]))

    def p_mult_2(self, t):
        self.steps(t, (("", eq(r"\delta\boldsymbol\theta = \begin{bmatrix} \delta\theta_1 & \delta\theta_2 & \delta\theta_3 \end{bmatrix}^T", size=50, cap="Error vector: rotation angles about three axes")), ("To first order", eq(r"\delta\mathbf q \approx \begin{bmatrix} \delta\boldsymbol\theta/2 \\ 1 \end{bmatrix}", size=56, color=AMBER)), ("This vector is estimated", callout("Estimated by the filter, no constraint", OKAY, 28))), gap=0.55)

    def p_mult_3(self, t):
        tab = self._table(["Definition", "Axes of the error", "Use"], [["δq on the left", "body axes", "most common, this course"], ["δq on the right", "reference system", "some authors"]], align="lll", size=29, dy=1.1, width=12.8, colors={0: OKAY}, at=(-6.4, 1.9))
        self.show([tab.head])
        t.at("With the error quaternion", tab.r[0])
        t.at("Some authors write", tab.r[1])
        t.at("An interface that contains", callout("State the definition with every covariance", AMBER, 28, head="Interface")(12.8).move_to([0, -1.9, 0]))

    def p_mult_4(self, t):
        self.steps(t, (("", eq(r"\Delta\mathbf x = \begin{bmatrix} \delta\boldsymbol\theta \\ \Delta\boldsymbol\beta \end{bmatrix} \in \mathbb R^6, \qquad \Delta\boldsymbol\beta = \boldsymbol\beta_{true} - \hat{\boldsymbol\beta}", size=50, color=AMBER, cap="Error state")), ("The covariance is a", eq(r"\mathbf P \in \mathbb R^{6 \times 6}", size=48, cap="Covariance")), ("Its first three diagonal", callout("Variances of the angles about the body axes", CYAN, 28, head="First three diagonal elements")), ("They can be compared", callout("Directly comparable with the requirement", OKAY, 28))), gap=0.36)

    def p_mult_5(self, t):
        a = np.linspace(-179.99, 179.99, 1441)
        y = 2 * np.tan(a * D / 2) / D
        p = Plot(self.FIG, (-180, 180), (-600, 600), "Rotation angle, °", "Twice the Rodrigues parameter, °", [-180, -90, 0, 90, 180], [-600, -300, 0, 300, 600])
        led = self.ledger(self.TXT, callout("In every three-parameter form", ERR, 27, head="Singularity"), callout("Only the small deviation", CYAN, 27, head="Use in the filter"), callout("Far away from the singularity", OKAY, 27, head="Reset to zero"), gap=0.5)
        self.show([p, p.line(a, y, CYAN, 5), led[0]])
        t.at("The three parameters describe", p.dots([0], [0], OKAY, .15), led[1])
        t.at("The filter therefore always", led[2])

    def p_mult_6(self, t):
        a = 10 * D
        d = (a - 2 * np.arctan(a / 2)) / D
        assert round(d, 3) == .025, d
        self.steps(t, (("", callout("Rotation vector ≈ 2 × vector part of q ≈ 4 × MRP", CYAN, 28, head="Equal to first order")), ("If a rotation vector", eq(r"\delta\theta = 10^\circ:\quad 2\arctan(\delta\theta/2) = 9.975^\circ", size=50, color=AMBER, cap="First order formula, normalised")), ("the resulting rotation is", callout("0.025° too small", OKAY, 28, head="Difference"))), gap=0.65)

    def p_mult_7(self, t):
        self.steps(t, (("", eq(r"A_{true} = A(\delta\mathbf q)\,A(\hat{\mathbf q})", size=58, color=AMBER, cap="The same separation with matrices")), ("It has four numbers", callout("4 numbers instead of 9", CYAN, 28, head="Reason 1")), ("rounding errors are removed", callout("Correction by a division by the length", CYAN, 28, head="Reason 2"))), gap=0.65)

    def p_mult_8(self, t):
        self.steps(t, (("", callout("Quaternion: complete attitude. Vector: small error", CYAN, 29)), ("The true attitude is", eq(r"\mathbf q_{true} = \delta\mathbf q(\delta\boldsymbol\theta) \otimes \hat{\mathbf q}", size=58, color=AMBER)), ("Together with the bias", callout("Six components, error in body axes", OKAY, 29))), self.KEY, 0.6)

    # -- 3 propagation --------------------------------------------------------------------------------------------------------
    def _cycle(self):
        return [node(s, 3.7, 1.35, c, sub=u, at=(x, y, 0), size=25) for s, u, c, x, y in (("Propagation", "to the next time", CYAN, -4.6, .7), ("Update", "error state", AMBER, 0, .7), ("Reset", "quaternion and bias", OKAY, 4.6, .7))]

    def p_prop_1(self, t):
        p, u, r = self._cycle()
        self.show([])
        t.at("The measurement update calculates", u)
        t.at("The reset transfers", link(u, r), r)
        t.at("The propagation moves", p, link(p, u), link(r, p, via=[(4.6, -1.0), (-4.6, -1.0)]))
        t.at("We begin with the", callout("Most frequent step", CYAN, 28)(12.9).move_to([0, -2.2, 0]))

    def p_prop_2(self, t):
        self.steps(t, (("", callout("Torques and inertia, often less accurate than the gyro", ERR, 28, head="Dynamic model")), ("The gyro therefore replaces", callout("Supplies the angular velocity for the propagation", OKAY, 28, head="Gyro")), ("This also reduces the", callout("Angular velocity isn't a state of the filter", CYAN, 28, head="Computing effort"))), gap=0.7)

    def p_prop_3(self, t):
        w = np.linalg.norm(ORBIT) / D
        assert round(w, 2) == .06
        self.steps(t, (("", eq(r"\hat{\boldsymbol\omega} = \tilde{\boldsymbol\omega} - \hat{\boldsymbol\beta}, \qquad \dot{\hat{\boldsymbol\beta}} = \mathbf 0", size=60, color=AMBER, cap="Measured rate minus estimated bias")), ("The satellite points to", callout("0.06°/s, pointing to the Earth", CYAN, 28, head="Rate of the satellite")), ("The unknown bias is", callout("σ = 0.1°/s, larger than the rate", ERR, 28, head="Bias at the start"))), gap=0.6)

    def p_prop_4(self, t):
        self.steps(t, (("", eq(r"\hat{\mathbf q}_{k+1} = \delta\mathbf q\big(\hat{\boldsymbol\omega}_k\,\Delta t\big) \otimes \hat{\mathbf q}_k", size=58, color=AMBER, cap="Exact solution for a constant rate")), ("It is evaluated for", callout("Every sample, for example at 10 Hz", CYAN, 28, head="Gyro samples")), ("The length of the", callout("Length preserved, apart from rounding", OKAY, 28))), gap=0.65)

    def p_prop_5(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf q}_{true} = \dot{\delta\mathbf q} \otimes \hat{\mathbf q} + \delta\mathbf q \otimes \dot{\hat{\mathbf q}}", size=50, cap="Derivative of the product")), ("Products of two small", callout("Products of two small quantities neglected", CYAN, 28)), ("The derivative of the", eq(r"\dot{\delta\boldsymbol\theta} = -\hat{\boldsymbol\omega} \times \delta\boldsymbol\theta + \delta\boldsymbol\omega", size=60, color=AMBER, cap="Error equation"))), gap=0.65)

    def p_prop_6(self, t):
        e = eq(r"\dot{\delta\boldsymbol\theta} = -\hat{\boldsymbol\omega} \times \delta\boldsymbol\theta - \Delta\boldsymbol\beta - \boldsymbol\eta_v", size=62, color=AMBER, cap="With the gyro model")(12.6).move_to([0, 1.5, 0])
        n = [callout(s, c, 27, head=h)(4.0).move_to([x, -1.2, 0]) for h, s, c, x in (("Rotation", "of the body axes", CYAN, -4.35), ("Drift", "by the wrong bias", ERR, 0), ("Noise", "of the gyro", DIM, 4.35))]
        self.show([])
        t.at("It is minus the", e)
        t.at("The first one describes", n[0])
        t.at("The second is the", n[1])
        t.at("the third is the", n[2])

    def p_prop_7(self, t):
        self.steps(t, (("", eq(r"E\{\boldsymbol\eta_v\} = \mathbf 0, \qquad E\{\Delta\boldsymbol\beta\} = \mathbf 0", size=50, cap="Expected values")), ("If the estimated error", eq(r"\Delta\hat{\mathbf x} = \mathbf 0 \quad \text{during the propagation}", size=50, color=AMBER)), ("The error state therefore", callout("No propagation of the error state in the program", OKAY, 28)), ("Only its covariance changes", callout("Only the covariance changes with time", CYAN, 28))), gap=0.5)

    def p_prop_8(self, t):
        self.steps(t, (("", callout("The gyro replaces the dynamic model", CYAN, 29)), ("The quaternion is propagated", eq(r"\hat{\boldsymbol\omega} = \tilde{\boldsymbol\omega} - \hat{\boldsymbol\beta}", size=54, color=AMBER)), ("The error follows a", callout("Error: rotation, bias error, gyro noise", OKAY, 29))), self.KEY, 0.6)

    # -- 4 covariance ---------------------------------------------------------------------------------------------------------
    def p_cov_1(self, t):
        self.steps(t, (("", eq(r"\mathbf P^- = \mathbf\Phi\,\mathbf P^+\,\mathbf\Phi^T + \mathbf Q", size=66, color=AMBER, cap="Propagation of the covariance")), ("Both matrices follow from", callout("From the linear equation of the error", CYAN, 28, head="Φ and Q")), ("They depend on the", callout("Angular velocity, time step, two noise densities", CYAN, 28, head="Input"))), gap=0.7)

    def p_cov_2(self, t):
        w = np.array([.1, .5, -.2]) * D
        w = w * .5 * D / np.linalg.norm(w)
        F = transition(w, 1.0)[:3, :3]
        C = np.array([np.cross(w, v) for v in np.eye(3)]).T
        d = np.linalg.norm(F - (np.eye(3) - C), 2)
        assert np.allclose(F @ F.T, np.eye(3), atol=1e-10) and 2e-5 < d < 1e-4, d
        self.steps(t, (("", callout("Attitude part: a rotation matrix", CYAN, 28, head="Closed form for a constant rate")), ("Often a first order", eq(r"\mathbf\Phi \approx \mathbf I + \mathbf F\,\Delta t", size=54, color=AMBER, cap="First order")), ("At half a degree", callout("Neglected part < 1/10 000", OKAY, 28, head="0.5°/s, step 1 s")), ("For faster rotations", callout("Faster rotation or longer step: closed form", ERR, 28))), gap=0.4)

    def p_cov_3(self, t):
        a, b = node("White noise", 3.6, 1.1, CYAN, sub="density σv", at=(-4.7, 1.2, 0), size=25), node("Bias noise", 3.6, 1.1, ERR, sub="density σu", at=(-4.7, -.9, 0), size=25)
        c, d = node("Attitude error", 3.6, 1.1, AMBER, at=(4.7, 1.2, 0), size=25), node("Bias error", 3.6, 1.1, AMBER, at=(4.7, -.9, 0), size=25)
        self.show([])
        t.at("The white noise sigma", a, link(a, c), c)
        t.at("sigma u acts on", b, link(b, d), d)
        t.at("the random change of", link(d, c, "integration", side=LEFT))
        t.at("The exact expression for", callout("Exact variance for one axis: your derivation", AMBER, 28)(12.9).move_to([0, -2.5, 0]))

    def p_cov_4(self, t):
        g = np.random.default_rng(4)
        L = np.linalg.cholesky(step_noise(30.0, *MEMS))
        b = 3.6 * D / HOUR * g.standard_normal(500)
        a = .005 * D * g.standard_normal(500)
        z = L @ g.standard_normal((2, 500))
        a1, b1 = a - 30 * b - z[0], b + z[1]
        assert abs(np.corrcoef(a, b)[0, 1]) < .1 and .8 < abs(np.corrcoef(a1, b1)[0, 1]) < .95
        f = lambda x: (x + 1e-300) / D * HOUR                                                      # noqa: E731
        P = [Plot(box, (-12, 12), (-.12, .12), "Bias error, °/h", "Attitude error, °", [-10, 0, 10], [-.1, 0, .1]) for box in ((-6.75, -.2, -2.1, 2.7), (.3, 6.75, -2.1, 2.7))]
        self.show([P[0], P[1]])
        t.at("The picture shows five", P[0].dots(f(b), a / D, CYAN, .035), label("at the beginning", DIM, 22).move_to([-3.0, 1.75, 0]))
        t.at("after thirty seconds", P[1].dots(f(b1), a1 / D, AMBER, .035), label("after 30 s", DIM, 22).move_to([5.3, 1.75, 0]))
        t.at("the attitude error now", callout("Attitude error contains information about the bias", OKAY, 27)(13.0).move_to([0, -2.75, 0]))

    def p_cov_5(self, t):
        n = [node(s, 3.7, 1.3, c, sub=u, at=(x, 1.1, 0), size=24) for s, u, c, x in (("Repeated deviation", "star tracker", CYAN, -4.6), ("Correlation", "from the propagation", AMBER, 0), ("Correction of the bias", "without a bias sensor", OKAY, 4.6))]
        self.show([])
        t.at("if the star tracker", n[0])
        t.at("the correlation assigns", link(n[0], n[1]), n[1], link(n[1], n[2]), n[2])
        t.at("If the program neglects", callout("Coupling block missing: the bias estimate never changes", ERR, 28, head="Program error")(12.9).move_to([0, -1.6, 0]))

    def p_cov_6(self, t):
        w = np.array([.1, .5, -.2]) * D
        P = np.diag([1e-8] * 3 + [1e-12] * 3)
        F, Q, a = transition(w, .1), noise6(.1, *MEMS), P
        for _ in range(10):
            a = F @ a @ F.T + Q
        F = transition(w, 1.0)
        # process noise of the whole interval with rotation, summed over 100 parts
        G, S = transition(w, .01), noise6(.01, *MEMS)
        R = np.zeros((6, 6))
        for _ in range(100):
            R = G @ R @ G.T + S
        b = F @ P @ F.T + R
        assert abs(a - b).max() < 1e-6 * abs(b).max(), abs(a - b).max() / abs(b).max()
        tab = self._table(["Quantity", "Propagation"], [["Quaternion", "every gyro sample, 0.1 s"], ["Covariance", "for example every 1 s"]], align="ll", size=30, dy=1.1, width=12.4, colors={1: OKAY}, at=(-6.2, 1.9))
        self.show([tab.head, tab.r[0]])
        t.at("the covariance can be", tab.r[1])
        t.at("ten steps of a", callout("Same matrix, if Q is calculated for the complete interval", CYAN, 28, head="10 × 0.1 s or 1 × 1 s")(12.4).move_to([0, -1.9, 0]))

    def p_cov_7(self, t):
        self.steps(t, (("", eq(r"\mathbf P^- = \mathbf\Phi\,\mathbf P^+\,\mathbf\Phi^T + \mathbf Q", size=58, color=AMBER)), ("The propagation creates", callout("Correlation between attitude error and bias error", CYAN, 29)), ("Only through this correlation", callout("The only way to estimate the bias", OKAY, 29))), self.KEY, 0.65)

    # -- 5 update -------------------------------------------------------------------------------------------------------------
    def p_meas_1(self, t):
        self.steps(t, (("", callout("One direction, or the complete attitude", CYAN, 28, head="Two kinds of sensors")), ("the estimated attitude matrix", eq(r"\hat{\mathbf b} = A(\hat{\mathbf q}^-)\,\mathbf r", size=50, cap="Predicted direction")), ("The innovation is the", eq(r"\boldsymbol\nu = \mathbf b - \hat{\mathbf b}", size=50, color=AMBER, cap="Innovation")), ("The sensitivity matrix is", callout("Derivative: your exercise", ERR, 28))), gap=0.4)

    def p_meas_2(self, t):
        self.steps(t, (("", eq(r"\mathbf H = \begin{bmatrix} \mathbf H_\theta & \mathbf 0_{3 \times 3} \end{bmatrix}", size=60, color=AMBER, cap="Attitude part and bias part")), ("The gain contains the", eq(r"\mathbf K = \mathbf P^-\,\mathbf H^T \big(\mathbf H\,\mathbf P^-\,\mathbf H^T + \mathbf R\big)^{-1}", size=50, cap="Gain with the complete covariance")), ("A measured attitude deviation", callout("Attitude and bias are corrected", OKAY, 28))), gap=0.65)

    def p_meas_3(self, t):
        self.steps(t, (("", callout("Error perpendicular to the vector: covariance singular", ERR, 28, head="Unit vector")), ("If the covariance is", eq(r"\mathbf R = \sigma^2\,\mathbf I_3", size=60, color=AMBER, cap="Replacement after Shuster")), ("the filter gives the", callout("Same result as with the two perpendicular components", OKAY, 28))), gap=0.7)

    def p_meas_4(self, t):
        self.steps(t, (("", eq(r"\delta\mathbf q_m = \mathbf q_m \otimes (\hat{\mathbf q}^-)^{-1}", size=54, cap="Measured quaternion times inverse estimate")), ("Twice its vector part", eq(r"\boldsymbol\nu = 2\,\frac{\delta\mathbf q_{m,1:3}}{\delta q_{m,4}}, \qquad \mathbf H = \begin{bmatrix} \mathbf I_3 & \mathbf 0 \end{bmatrix}", size=50, color=AMBER, cap="Innovation: three error angles")), ("The division also removes", callout("q and −q give the same innovation", OKAY, 28))), gap=0.55)

    def p_meas_5(self, t):
        self.steps(t, (("", eq(r"\sigma = 0.7'',\ 0.7'',\ 8''", size=54, color=AMBER, cap="Axes of the star tracker, the last one is the boresight")), ("If the boresight isn't", eq(r"\mathbf R_B = A_{BS}\,\mathbf R_S\,A_{BS}^T", size=56, cap="Rotation into body axes with the mounting matrix")), ("Otherwise the filter trusts", callout("Otherwise the filter trusts the wrong axis", ERR, 28))), gap=0.65)

    def p_meas_6(self, t):
        self.steps(t, (("", eq(r"\mathbf K = \mathbf P^-\,\mathbf H^T \big(\mathbf H\,\mathbf P^-\,\mathbf H^T + \mathbf R\big)^{-1}", size=50, cap="Gain")), ("Because the error state", eq(r"\Delta\hat{\mathbf x}^+ = \mathbf K\,\boldsymbol\nu", size=60, color=AMBER, cap="Error state, zero before the update")), ("The covariance is updated", callout("Joseph form", CYAN, 28, head="Covariance"))), gap=0.65)

    def p_meas_7(self, t):
        tab = self._table(["Ten stars", "Matrices to invert"], [["Common update", "1 × (30 × 30)"], ["Sequential update", "10 × (3 × 3)"]], align="lr", size=30, dy=1.1, width=12.0, colors={1: OKAY}, at=(-6.0, 1.9))
        self.show([callout("Independent errors", CYAN, 28, head="Condition")(12.0).move_to([0, -1.9, 0])])
        t.at("For ten stars", tab.head, tab.r[0])
        t.at("The sequential update needs", tab.r[1])

    def p_meas_8(self, t):
        self.steps(t, (("", callout("Innovation: difference of directions or small rotation", CYAN, 29)), ("The error state is", eq(r"\Delta\hat{\mathbf x}^+ = \mathbf K\,\boldsymbol\nu", size=60, color=AMBER)), ("The bias part of", callout("Correction of the bias: from the correlation alone", OKAY, 29))), self.KEY, 0.65)

    # -- 6 reset --------------------------------------------------------------------------------------------------------------
    def p_reset_1(self, t):
        tab = self._table(["", "After the update", "After the reset"], [["Quaternion", "old value", "corrected"], ["Bias", "old value", "corrected"], ["Error state", "correction", "zero"]], align="lll", size=30, dy=.95, width=12.4, colors={2: AMBER}, at=(-6.2, 2.1))
        self.show([])
        t.at("The quaternion and the", tab.head, tab.r[0])
        t.at("the error state contains", tab.r[1], tab.r[2])
        t.at("The estimate as a", callout("The estimate as a whole doesn't change", OKAY, 28)(12.4).move_to([0, -2.4, 0]))

    def p_reset_2(self, t):
        self.steps(t, (("", eq(r"\hat{\mathbf q}^+ = \frac{1}{\sqrt{1 + \|\delta\hat{\boldsymbol\theta}/2\|^2}} \begin{bmatrix} \delta\hat{\boldsymbol\theta}/2 \\ 1 \end{bmatrix} \otimes \hat{\mathbf q}^-", size=52, color=AMBER, cap="Correction times old estimate, normalised")), ("The result is exactly", callout("Exact rotation of a Rodrigues parameter vector", CYAN, 28)), ("the length is correct", callout("Length 1 after every update", OKAY, 28))), gap=0.65)

    def p_reset_3(self, t):
        self.steps(t, (("", eq(r"\hat{\boldsymbol\beta}^+ = \hat{\boldsymbol\beta}^- + \Delta\hat{\boldsymbol\beta}^+", size=58, color=AMBER, cap="Bias: ordinary vector, addition")), ("In many programs this", callout("Together with the update", CYAN, 28, head="Often in the program")), ("After that", eq(r"\Delta\hat{\mathbf x} \leftarrow \mathbf 0", size=52, color=OKAY, cap="First order formulas valid for the next step"))), gap=0.65)

    def p_reset_4(self, t):
        self.steps(t, (("", label("The same definition of the error in", CYAN, 28, weight="BOLD")), ("in the propagation of", bullet("Propagation of the covariance", size=28)), ("in the sensitivity matrix", bullet("Sensitivity matrix", size=28)), ("in the innovation of", bullet("Innovation of the star tracker", size=28)), ("and in the reset", bullet("Reset", size=28)), ("If you combine equations", callout("Check the definition first", ERR, 28, head="Equations from two publications"))), gap=0.36)

    @staticmethod
    @lru_cache
    def _known():
        """Test with a known error of 1° about one axis and perfect measurements: largest error after five updates, for each axis."""
        out = []
        for i in range(3):
            q = turn(np.array([[.4, -1.1, .7]]))
            qh = mul(inv(turn(D * np.eye(3)[i:i + 1])), q)
            P, h = np.eye(3) * (1 * D) ** 2, []
            for _ in range(5):
                q, qh = (mul(turn(np.array([[.01, .02, -.01]])), x) for x in (q, qh))
                for r, s in zip(REF, (SUN / 10, MAG / 10)):
                    p = rotate(qh, r)
                    H = slope(p)[0]
                    K = P @ H.T @ np.linalg.inv(H @ P @ H.T + s * s * np.eye(3))
                    d = K @ (rotate(q, r) - p)[0]
                    P = (np.eye(3) - K @ H) @ P
                    qh = unit(mul(np.r_[d / 2, 1][None], qh))
                h.append(2 * np.linalg.norm(mul(q, inv(qh))[0, :3]) / D)
            out.append(h)
        return np.array(out)

    def p_reset_5(self, t):
        e = self._known()
        assert e.max(0)[-1] < .02, e
        self.steps(t, (("", callout("Known error of 1° about one body axis, perfect measurements", CYAN, 28, head="Test")), ("The error must disappear", callout("Error close to zero after a few updates", OKAY, 28, head="Expected result")), ("Repeat the test", callout("Each axis, a rotated attitude, a turning vehicle", AMBER, 28, head="Cases"))), gap=0.7)

    def p_reset_6(self, t):
        self.steps(t, (("", eq(r"\mathbf P^{+}_{\text{after reset}} = \mathbf P^{+}", size=56, color=AMBER, cap="Covariance and reset")), ("The textbook argues that", callout("Mean correction zero, mean rotation of the axes zero", CYAN, 28, head="Argument")), ("A footnote adds that", callout("Not everyone agrees", ERR, 28, head="Footnote")), ("For small corrections", callout("Small corrections: difference negligible", OKAY, 28))), gap=0.36)

    def p_reset_7(self, t):
        tab = self._table(["Reset", "Predicted innovation"], [["After each measurement", "error state is zero"], ["After all measurements of one time", "must include the error state"]], align="ll", size=29, dy=1.1, width=12.8, colors={1: AMBER}, at=(-6.4, 1.9))
        self.show([tab.head, tab.r[0]])
        t.at("In the second case", tab.r[1])
        t.at("In both cases", callout("Always before the next propagation", ERR, 28)(12.8).move_to([0, -1.8, 0]))

    def p_reset_8(self, t):
        self.steps(t, (("", eq(r"\hat{\mathbf q}^+ = \delta\mathbf q(\delta\hat{\boldsymbol\theta}^+) \otimes \hat{\mathbf q}^-, \qquad \hat{\boldsymbol\beta}^+ = \hat{\boldsymbol\beta}^- + \Delta\hat{\boldsymbol\beta}^+", size=46, color=AMBER)), ("sets the error state", eq(r"\Delta\hat{\mathbf x} \leftarrow \mathbf 0", size=50)), ("It uses the same", callout("Same definition of the error in the whole filter", CYAN, 29)), ("The covariance remains", callout("Covariance unchanged", OKAY, 29))), self.KEY, 0.45)

    # -- 7 result -------------------------------------------------------------------------------------------------------------
    def p_res_1(self, t):
        tab = self._table(["Initial value", "Estimate", "σ"], [["Attitude", "static solution", "2.4° total"], ["Gyro bias", "0", "0.1°/s = 360°/h"]], align="lll", size=30, dy=1.1, width=12.4, colors={}, at=(-6.2, 1.9))
        self.show([tab.head])
        t.at("The initial attitude is", tab.r[0])
        t.at("The bias estimate starts", tab.r[1])
        t.at("To simplify", callout("Both reference directions constant, 60° apart", CYAN, 28, head="Simplification")(12.4).move_to([0, -1.8, 0]))

    def p_res_2(self, t):
        s = size(main()[2])
        assert round(s[0], 1) == 2.4 and round(s[60], 1) == .6 and round(s[599], 1) == .2, (s[0], s[60], s[599])
        real = np.sqrt((main()[0] ** 2).sum(-1).mean(-1)) / D
        assert all(.8 < real[k] / s[k] < 1.2 for k in (0, 60, 300, 599))
        x = np.arange(600) / 60
        p = Plot(self.FIG, (0, 10), (0, 2.6), "Time, min", "Total attitude error, 1σ, °", [0, 2, 4, 6, 8, 10], [0, 1, 2])
        led = self.ledger(self.TXT, callout("0.6°", CYAN, 28, head="After 1 minute"), callout("0.2°", OKAY, 28, head="After 10 minutes"), callout("2.4° for every measurement", ERR, 28, head="Static solution"), gap=0.6)
        self.show([p, p.line(x, s[:600], CYAN, 5)])
        t.at("to six tenths after", p.dots([1], [s[60]], CYAN, .12), led[0])
        t.at("and to two tenths", p.dots([9.98], [s[599]], OKAY, .12), led[1])
        t.at("The static solution would", p.line([0, 10], [s[0]] * 2, ERR, 3, dash=True), led[2])

    def p_res_3(self, t):
        _, eb, sg, _, _ = main()
        s = np.sqrt((sg[..., 3:] ** 2).mean((-1, -2))) / D * HOUR
        assert round(s[0]) == 360 and round(s[60]) == 36 and round(s[599], 1) == 1.2, (s[60], s[599])
        k = next(i for i in range(100) if (abs(eb[60:600, i, 0]) < 3 * sg[60:600, i, 3]).all() and abs(eb[0, i, 0]) > 300 * D / HOUR)
        x, e, b = np.arange(600) / 60, eb[:600, k, 0] / D * HOUR, 3 * sg[:600, k, 3] / D * HOUR
        assert (abs(e) <= b).all()
        p = Plot(self.FIG, (0, 10), (-200, 200), "Time, min", "Bias error, °/h", [0, 2, 4, 6, 8, 10], [-200, -100, 0, 100, 200])
        led = self.ledger(self.TXT, callout("360°/h", ERR, 28, head="σ at the start"), callout("36°/h", AMBER, 28, head="After 1 minute"), callout("1.2°/h", OKAY, 28, head="After 10 minutes"), gap=0.6)
        self.show([p, led[0]])
        t.at("to thirty-six after one", led[1])
        t.at("and to one point", led[2])
        t.at("The picture shows the", p.line(x, e, CYAN, 4), p.tag("error of one run", 9.8, -60, CYAN, side=LEFT))
        t.at("It remains inside the", p.line(x, b, AMBER, 3, dash=True), p.line(x, -b, AMBER, 3, dash=True), p.tag("3σ of the filter", 9.8, 60, AMBER, side=LEFT))

    def p_res_4(self, t):
        v = {g: [settle(s * SEC, 1.0, d) for s in (.7, 8)] for g, d in (("MEMS", MEMS), ("FOG", FOG))}
        s = np.sqrt((main()[2][1190, :, :3] ** 2).mean(0)) / SEC
        assert abs(s[2] - v["MEMS"][1][0]) < .05 and abs(s[0] - v["MEMS"][0][0]) < .02, s
        a = [x[0] for x in (*v["MEMS"], *v["FOG"])]
        assert [round(x, 1) for x in a] == [.7, 6.5, .5, 2.2] and round(v["MEMS"][0][1]) == 9, a
        tab = self._table(["Attitude error, 1σ", "Perpendicular", "About the boresight"], [["One star tracker image", "0.7″", "8″"], ["Filter with MEMS gyro", "0.7″", "6.5″"], ["Filter with fibre optic gyro", "0.5″", "2.2″"]], align="lrr", size=28, dy=.95, width=12.8, colors={2: OKAY}, at=(-6.4, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("the filter reduces the", tab.r[1])
        t.at("The gyro noise between", callout("9″, more than the noise of an image", ERR, 28, head="MEMS gyro between two images")(12.8).move_to([0, -2.4, 0]))
        t.at("With the fibre optic", tab.r[2])

    def p_res_5(self, t):
        x = np.logspace(-2, 1.3, 30)
        y = [settle(8 * SEC, v, FOG)[0] for v in x]
        a, b = settle(8 * SEC, .25, FOG)[0], settle(8 * SEC, 4.0, FOG)[0]
        assert 1.85 < b / a < 2.05, (a, b)
        led = self.ledger((-6.4, 6.4, 1.05, 2.45), eq(r"\sigma_\theta \approx \Delta t^{1/4}\,(\sigma_n\,\sigma_v)^{1/2}", size=52, color=AMBER))
        p = Plot((-6.75, .9, -3.2, 1.2), (-2, 1.3), (0, 6), "Time between two images, s", "Error about the boresight, ″", [-2, -1, 0, 1], [0, 2, 4, 6], logx=True)
        r = self.ledger((1.4, 6.75, -3.0, .9), callout("16 times more images: half the error", ERR, 27, head="4 s → 0.25 s"), callout("Better sensor or better gyro", OKAY, 27, head="More effective"), gap=0.5)
        self.show([led[0]])
        t.at("For the fibre optic", p, p.line(x, y, CYAN, 5), p.dots([.25, 4], [a, b], AMBER, .13), r[0])
        t.at("only halve the error", r[1])

    def p_res_6(self, t):
        s = np.sqrt((main()[2][..., :3] ** 2).mean((-1, -2))) / D
        k = int(np.argmax(s[1200:1800] > .02)) + 1
        F = np.array([[1.0, -600], [0, 1]])
        a, _, b = settle(.7 * SEC, 1.0, FOG)
        P = F @ np.diag([(a * SEC) ** 2, (b * D / HOUR) ** 2]) @ F.T + step_noise(600.0, *FOG) * np.array([[1, -1], [-1, 1]])
        f = lambda T: np.sqrt((a * SEC) ** 2 + (T * b * D / HOUR) ** 2 + step_noise(float(T), *FOG)[0, 0]) / D      # noqa: E731
        assert round(s[1799], 1) == .1 and 50 < k < 70 and round(float(np.sqrt(P[0, 0]) / D), 3) == .005 and abs(f(600) - np.sqrt(P[0, 0]) / D) < 1e-6, (s[1799], k)
        x = np.arange(1, 600, 5)
        p = Plot(self.FIG, (0, 10), (0, .1), "Time after the failure, min", "Error per axis, 1σ, °", [0, 2, 4, 6, 8, 10], [0, .02, .04, .06, .08, .1])
        led = self.ledger(self.TXT, callout("0.1° after 10 minutes", ERR, 28, head="MEMS gyro"), callout("0.02°, exceeded after 1 minute", AMBER, 28, head="Limit"), callout("0.005° after 10 minutes", OKAY, 28, head="Fibre optic gyro"), gap=0.6)
        self.show([p])
        t.at("With the micromechanical gyro", p.line(x / 60, s[1199 + x], ERR, 5), led[0])
        t.at("The limit of zero", p.line([0, 10], [.02, .02], AMBER, 3, dash=True), led[1])
        t.at("With the fibre optic", p.line(x / 60, [f(v) for v in x], OKAY, 5), led[2])

    @staticmethod
    @lru_cache
    def _far(s):
        e = flight(600, 200, 7, lambda k: "v" if k else "", start=s * D)[0]
        return 2 * np.arctan(np.linalg.norm(e, axis=-1) / 2) / D

    def p_res_7(self, t):
        a, b = self._far(10), self._far(30)
        assert a[600].max() < 1 and .25 < (b[600] > 1).mean() < .33, (a[600].max(), (b[600] > 1).mean())
        x = np.arange(0, 601, 5) / 60
        p = Plot(self.FIG, (0, 10), (-2, 2.3), "Time, min", "Attitude error of 40 runs, 30° per axis, °", [0, 2, 4, 6, 8, 10], [-2, -1, 0, 1, 2], logy=True)
        c = VGroup(*[p.line(x, np.maximum(b[::5, i], .011), ERR if b[600, i] > 1 else CYAN, 2) for i in range(40)])
        led = self.ledger(self.TXT, callout("All runs below 1° after 10 min", OKAY, 28, head="Start: 10° per axis"), callout("More than a quarter above 1°", ERR, 28, head="Start: 30° per axis"), callout("Doesn't show this", AMBER, 28, head="Covariance"), gap=0.6)
        self.show([p])
        t.at("With ten degrees per", led[0])
        t.at("With thirty degrees per", c, p.line([0, 10], [1, 1], AMBER, 3, dash=True), led[1])
        t.at("The covariance doesn't show", led[2])

    def p_res_8(self, t):
        n = [node(s, 3.7, 1.3, c, sub=u, at=(x, 1.1, 0), size=24) for s, u, c, x in (("Static solution", "attitude, covariance", CYAN, -4.6), ("Multiplicative EKF", "attitude and bias", AMBER, 0), ("Attitude control", "continuous attitude", OKAY, 4.6))]
        self.show([n[0], link(n[0], n[1]), n[1], link(n[1], n[2]), n[2]])
        t.at("If no static solution", callout("Unscented Kalman filter: more robust against initial errors", AMBER, 28, head="Without a static solution")(12.9).move_to([0, -1.6, 0]))

    def p_res_9(self, t):
        s = size(main()[2])
        assert 11.5 < s[0] / s[599] < 12.8
        self.steps(t, (("", callout("Static solution improved by a factor of 12, gyro calibrated", OKAY, 29)), ("The final accuracy depends", eq(r"\sigma_\theta \approx \Delta t^{1/4}\,(\sigma_n\,\sigma_v)^{1/2}", size=52, color=AMBER)), ("During a failure", callout("Failure: only the quality of the gyro counts", ERR, 29))), self.KEY, 0.6)

    # -- 8 consistency --------------------------------------------------------------------------------------------------------
    def p_cons_1(self, t):
        n = main()[3].mean(1)
        lo, hi = chi2.ppf([.025, .975], 600) / 100
        assert round(lo, 1) == 5.3 and round(hi, 1) == 6.7 and round(100 * ((n > lo) & (n < hi)).mean()) == 95 and round(n.mean(), 1) == 5.8, (((n > lo) & (n < hi)).mean(), n.mean())
        x = np.arange(0, 2101, 5)
        p = Plot(self.FIG, (0, 35), (4, 8), "Time, min", "Normalised error squared, 100 runs", [0, 10, 20, 30], [4, 5, 6, 7, 8])
        led = self.ledger(self.TXT, eq(r"\epsilon = \Delta\mathbf x^T\,\mathbf P^{-1}\,\Delta\mathbf x", size=42, color=AMBER), callout("5.3 to 6.7 for 100 runs", CYAN, 28, head="95 % interval"), callout("95 % inside, average 5.8", OKAY, 28, head="Example"), gap=0.6)
        self.show([led[0]])
        t.at("Its expected value is", p, p.line([0, 35], [6, 6], DIM, 3, dash=True))
        t.at("For the average of", p.line([0, 35], [lo, lo], AMBER, 3), p.line([0, 35], [hi, hi], AMBER, 3), led[1])
        t.at("In the example", p.line(x / 60, n[x], CYAN, 3), led[2])

    def p_cons_2(self, t):
        self.steps(t, (("", eq(r"\epsilon_\nu = \boldsymbol\nu^T\,\mathbf S^{-1}\,\boldsymbol\nu, \qquad \mathbf S = \mathbf H\,\mathbf P^-\,\mathbf H^T + \mathbf R", size=48, color=AMBER, cap="Normalised innovation squared")), ("The normalised innovation squared", callout("Average 3 for three components", CYAN, 28, head="Star tracker")), ("In addition", callout("Mean zero, no correlation in time", CYAN, 28, head="Innovations"))), gap=0.65)

    @staticmethod
    @lru_cache
    def _units():
        a = [flight(600, 60, 9, lambda k: "s" if k else "", used=(MEMS[0] / f, MEMS[1]), start=.01 * D, b0=.4 * D / HOUR) for f in (1, 60)]
        r = lambda x: float(np.sqrt((x[100:, :, 0] ** 2).mean()) / SEC)                            # noqa: E731
        return [(r(x[0]), r(x[2]), float(x[4][100:].mean())) for x in a]

    def p_cons_3(self, t):
        a, b = self._units()
        assert round(a[0], 1) == .7 and round(a[1], 1) == .7 and abs(a[2] - 3) < .1 and round(b[0]) == 10 and b[1] < .4 and 530 < b[2] < 580, (a, b)
        tab = self._table(["Noise density in the filter", "Real error", "Calculated σ", "Norm. innovation"], [["Correct", "0.7″", "0.7″", "3"], ["Too small by a factor of 60", "10″", "0.4″", "550"]], align="lrrr", size=27, dy=1.1, width=13.0, colors={0: OKAY, 1: ERR}, at=(-6.5, 1.9))
        self.show([tab.head, tab.r[0]])
        t.at("The attitude error rises", tab.r[1])
        t.at("so the error is", callout("Obvious in the innovations", OKAY, 28, head="Detection")(13.0).move_to([0, -1.8, 0]))

    @staticmethod
    @lru_cache
    def _late():
        return flight(430, 200, 8, lambda k: "s" if k else "", w=slew, delay=.1, start=.01 * D, b0=.4 * D / HOUR)

    def _slew(self):
        n = self._late()[4].mean(1)
        x = np.arange(240, 431)
        p = Plot(self.FIG, (0, 190), (0, 10), "Time, s", "Normalised innovation, 200 runs", [0, 60, 120, 180], [0, 3, 6, 9])
        return p, VGroup(p, p.line([0, 190], [3, 3], DIM, 3, dash=True)), p.line(x - 240, n[x], ERR, 4), n

    def p_cons_4(self, t):
        p, base, c, n = self._slew()
        e = self._late()[0][340, :, 1].mean() / SEC
        assert abs(e - 180) < 2 and 7.5 < n[301:311].mean() < 8.6 and abs(n[315:358].mean() - 3) < .15, (e, n[301:311].mean(), n[315:358].mean())
        led = self.ledger(self.TXT, callout("Time stamp wrong by 0.1 s", ERR, 28, head="Star tracker"), callout("0.5°/s × 0.1 s = 180″", AMBER, 28, head="Error during the slew"), callout("3 → 8, only while accelerating", CYAN, 28, head="Normalised innovation"), gap=0.6)
        self.show([led[0]])
        t.at("The attitude error is", led[1])
        t.at("But the normalised innovation", base, c, led[2])

    def p_cons_5(self, t):
        p, base, c, n = self._slew()
        led = self.ledger(self.TXT, callout("Error 180″, innovation normal", ERR, 28, head="Constant rate"), callout("Also invisible", ERR, 28, head="Mounting error"), callout("Second sensor, calibration, payload image", OKAY, 28, head="Detection"), gap=0.5)
        self.show([base, c, p.tag("constant rate", 96, 5.2, INK, side=ORIGIN), led[0]])
        t.at("For the same reason", led[1])
        t.at("Such errors require", led[2])

    @staticmethod
    @lru_cache
    def _wrong(limit):
        x = flight(620, 60, 10, lambda k: "s" if k else "", start=.01 * D, b0=.4 * D / HOUR, jump=(600, (.1 * D, 0, 0)), limit=limit)
        return float(x[4][600].mean()), float(abs(x[0][600, :, 0]).mean() / SEC)

    def p_cons_6(self, t):
        g = chi2.ppf(.999, 3)
        (v, a), (_, b) = self._wrong(None), self._wrong(g)
        assert round(g, 1) == 16.3 and 1550 < v < 1620 and round(a) == 358 and b < 9, (v, a, b)
        self.steps(t, (("", callout("16.3: exceeded by 0.1 % of the correct measurements", CYAN, 28, head="Limit for three components")), ("We test a wrong", callout("Error of 0.1°, value about 1600: rejected", OKAY, 28, head="Wrong star identification")), ("Without the limit", callout("Attitude shifted by 358″ by a single image", ERR, 28, head="Without the limit"))), gap=0.7)

    def p_cons_7(self, t):
        n = [node(s, 3.7, 1.3, c, sub=u, at=(x, 1.1, 0), size=24) for s, u, c, x in (("Rejected", "count the measurements", CYAN, -4.6), ("Limit reached", "estimate is suspect", ERR, 0), ("New start", "or larger covariance", OKAY, 4.6))]
        self.show([callout("The filter rejects all correct measurements", ERR, 28, head="Estimate wrong, covariance too small")(12.9).move_to([0, -1.6, 0])])
        t.at("The software must therefore", n[0])
        t.at("After a defined number", link(n[0], n[1]), n[1], link(n[1], n[2]), n[2])

    def p_cons_8(self, t):
        self.steps(t, (("", callout("Simulation: normalised error. Operation: normalised innovation", CYAN, 28)), ("An innovation test detects", callout("Detects wrong noise parameters and wrong measurements", OKAY, 28)), ("but no constant offset", callout("Doesn't detect a constant offset", ERR, 28)), ("A limit for the", callout("Limit: procedure for the rejection of all data", AMBER, 28))), self.KEY, 0.5)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", eq(r"\mathbf q_{true} = \delta\mathbf q(\delta\boldsymbol\theta) \otimes \hat{\mathbf q}, \qquad \Delta\mathbf x = \begin{bmatrix} \delta\boldsymbol\theta \\ \Delta\boldsymbol\beta \end{bmatrix}", size=52, color=AMBER)), ("The error state has", callout("3 + 3 components: attitude and gyro bias", CYAN, 28)), ("The covariance is well", callout("Well conditioned, angles about the body axes", OKAY, 28))), gap=0.7)

    def p_recap_2(self, t):
        p, u, r = self._cycle()
        self.show([p, link(p, u), u, link(u, r), r, link(r, p, via=[(4.6, -1.0), (-4.6, -1.0)])])
        t.at("The propagation connects", callout("Attitude measurements also correct the bias", CYAN, 28)(12.9).move_to([0, -1.75, 0]))
        t.at("The reset moves the", callout("One definition of the error in all steps", OKAY, 28)(12.9).move_to([0, -2.7, 0]))

    def p_recap_3(self, t):
        self.steps(t, (("", eq(r"\sigma_\theta \approx \Delta t^{1/4}\,(\sigma_n\,\sigma_v)^{1/2}", size=54, color=AMBER, cap="Accuracy: sensor and gyro together")), ("The filter should start", callout("Static solution with its covariance", CYAN, 28, head="Start")), ("The innovations must be", callout("Monitor continuously, not every error is visible", ERR, 28, head="Innovations"))), gap=0.6)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Propagation, sensitivity matrix, update, reset, consistency test", CYAN, 28, head="Lesson")), ("The next lecture treats", callout("Unscented Kalman filter", OKAY, 28, head="Next lecture")), ("It replaces the linearisation", callout("Selected points instead of derivatives", AMBER, 28))), gap=0.7)
