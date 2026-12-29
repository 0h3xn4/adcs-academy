"""m06.L3 Static attitude determination: the pictures (script: L3_wahba.script.md).

Not shown, because they are exercises of the course: how the attitude follows from the two triads, the components and the signs of the
vector z, the relation between the smallest loss and the largest eigenvalue, the meaning of the smallest eigenvalue, the error about the
axis perpendicular to two directions, and the answers of "Check yourself"."""

from functools import lru_cache

from manim import Ellipse
from scipy.spatial.transform import Rotation

from adcs_academy.lecture_pro import *  # noqa: F403

D = np.pi / 180
SUN, MAG = 0.5, 2.0                                                               # ° per axis
SEC = D / 3600


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def pair(angle):
    a = angle * D
    return np.array([[1.0, 0, 0], [np.cos(a), np.sin(a), 0]])


def frame(p, q):
    n = unit(np.cross(p, q))
    p = unit(p)
    return np.stack([p, n, np.cross(p, n)], -1)


def two_vector(b1, b2, r1, r2):
    return np.swapaxes(np.linalg.solve(np.broadcast_to(frame(r1, r2).T, b1.shape[:-1] + (3, 3)), np.swapaxes(frame(b1, b2), -1, -2)), -1, -2)


def davenport(b, r, w):
    """K from the values of the gain for single quaternions and for sums and differences of them, no formula on purpose."""
    B = np.einsum("i,...ij,ik->...jk", w, b, r)
    A = lambda q: Rotation.from_quat(q).as_matrix().T * (q @ q)                                    # noqa: E731
    g = lambda q: np.einsum("jk,...jk->...", A(q), B)                                              # noqa: E731
    e, K = np.eye(4), np.zeros(B.shape[:-2] + (4, 4))
    for i in range(4):
        for j in range(4):
            K[..., i, j] = (g(e[i] + e[j]) - g(e[i] - e[j])) / 4 if i != j else g(e[i])
    return K


def optimum(b, r, w):
    q = np.linalg.eigh(davenport(b, r, w))[1][..., -1]
    return np.swapaxes(Rotation.from_quat(q).as_matrix(), -1, -2)


def turn(A):
    """Small error angles of an attitude whose true value is the identity, rad."""
    return -np.stack([A[..., 2, 1] - A[..., 1, 2], A[..., 0, 2] - A[..., 2, 0], A[..., 1, 0] - A[..., 0, 1]], -1) / 2


def spread(b, s):
    return np.linalg.inv(sum((np.eye(3) - np.outer(v, v)) / (x * D) ** 2 for v, x in zip(b, s)))


def total(b, s):
    return np.sqrt(np.trace(spread(b, s))) / D


@lru_cache
def errors(runs=200000):
    g, r = np.random.default_rng(63), pair(60)
    b = [unit(v + s * D * g.standard_normal((runs, 3))) for v, s in zip(r, (SUN, MAG))]
    rms = lambda A: float(np.sqrt((turn(A) ** 2).sum(-1).mean()) / D)                              # noqa: E731
    e = turn(optimum(np.stack(b, 1)[:40000], r, np.array([1 / SUN ** 2, 1 / MAG ** 2])))
    return rms(two_vector(b[0], b[1], r[0], r[1])), rms(two_vector(b[1], b[0], r[1], r[0])), e.std(0) / D


STAR = 0.1 * 12 * D / 2048                                                        # error of one star, rad


@lru_cache
def images(shift=0.0, runs=1500, stars=9, seed=5):
    """Test value (twice the smallest loss) and error about the boresight, arcsec."""
    g, h, T, E = np.random.default_rng(seed), np.tan(6 * D), [], []
    w = np.full(stars, 1 / stars)
    for _ in range(runs):
        r = unit(np.c_[g.uniform(-h, h, (stars, 2)), np.ones(stars)])
        b = r + STAR * g.standard_normal((stars, 3))
        b[0, 0] += shift * SEC
        b = unit(b)
        A = optimum(b, r, w)
        T.append(((b - r @ A.T) ** 2).sum() / STAR ** 2)
        E.append(turn(A)[2] / SEC)
    return np.array(T), np.array(E)


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 6   Nonlinear and attitude estimation   |   Lecture 3", CYAN, 24), para("Static attitude determination", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Directions", "measured at one time", CYAN, -4.6), ("Static method", "no model, no earlier data", AMBER, 0), ("Attitude", "matrix or quaternion", OKAY, 4.6))]
        self.show([head])
        t.at("only from directions", b[0])
        t.at("The method needs no", link(b[0], b[1]), b[1])
        t.at("Its result is", link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", label("Use", CYAN, 28, weight="BOLD")), ("After separation from", callout("Attitude unknown, a filter could diverge", ERR, 28, head="After separation or a restart")), ("Inside every star tracker", callout("The same calculation several times per second", CYAN, 28, head="Inside a star tracker"))), gap=0.6)

    def _sky(self, o, sun=2.9, field=2.6):
        a, b = 25 * D, 85 * D
        s, m = np.array([np.cos(a), np.sin(a), 0]), np.array([np.cos(b), np.sin(b), 0])
        o = np.array([*o, 0])
        return o, s, m, arrow2(o, o + sun * s, AMBER, 6), arrow2(o, o + field * m, CYAN, 6)

    def p_open_3(self, t):
        o, s, m, S, M = self._sky((-4.9, -1.6))
        led = self.ledger(self.TX, callout("0.5° per axis", AMBER, 28, head="Sun sensor"), callout("2° per axis", CYAN, 28, head="Magnetometer"), callout("60°", INK, 28, head="Angle between them"), callout("Later: star tracker", OKAY, 28), gap=0.42)
        self.show([Rectangle(width=.7, height=.5, color=INK, stroke_width=4).move_to(o)])
        t.at("It has a Sun", S, label("Sun", AMBER, 24).move_to(o + 3.3 * s), led[0])
        t.at("a magnetometer with an", M, label("magnetic field", CYAN, 24).move_to(o + 2.95 * m), led[1])
        t.at("are sixty degrees", Arc(radius=1.3, start_angle=25 * D, angle=60 * D, arc_center=o, color=DIM, stroke_width=4), label("60°", DIM, 24).move_to(o + 1.7 * np.array([np.cos(55 * D), np.sin(55 * D), 0])), led[2])
        t.at("Later we add", led[3])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumed", CYAN, 27, weight="BOLD"), bullet("Attitude matrix"), bullet("Quaternion"), bullet("Least squares"), bullet("Covariance matrix"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Your tasks on paper", CYAN, 27, weight="BOLD"), bullet("Last step of the TRIAD method"), bullet("Signs in Davenport's matrix"), bullet("Error of two perpendicular directions"))
        self.show([a[0], a[1]])
        t.at("the quaternion, least squares", a[2], a[3])
        t.at("and the covariance matrix", a[4])
        t.at("The last step of", b[0], b[1])
        t.at("the signs in Davenport's", b[2])
        t.at("the error of two", b[3])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("The first explains", "The second and the third", "and its accuracy", "Then follow Wahba's problem", "Davenport's method and", "the numerical implementation", "the covariance of the", "the check of the"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("decide whether a set", bullet("Decide whether a set of directions determines the attitude", size=28)), ("calculate it with", bullet("Calculate the attitude with two methods", size=28)), ("choose the weights", bullet("Choose the weights", size=28)), ("predict the accuracy", bullet("Predict the accuracy from the geometry", size=28)), ("detect faulty measurements", bullet("Detect faulty measurements", size=28))), self.WIDE, 0.42)

    # -- 1 pairs --------------------------------------------------------------------------------------------------------------
    def p_pairs_1(self, t):
        self.steps(t, (("", callout("The same direction twice", CYAN, 28, head="Vector pair")), ("The vector b has", eq(r"\mathbf b_i", size=54, color=AMBER, cap="Measured by the sensor, body axes B")), ("The vector r has", eq(r"\mathbf r_i", size=54, color=AMBER, cap="Known from a model, reference system N")), ("Only the direction is", eq(r"\|\mathbf b_i\| = \|\mathbf r_i\| = 1", size=48))), gap=0.45)

    def p_pairs_2(self, t):
        tab = self._table(["Reference vector", "Depends on"], [["Direction to the Sun", "date and time"], ["Magnetic field", "time and position"], ["Stars", "catalogue"]], align="ll", size=29, dy=.95, width=12.4, colors={}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("The direction to the Sun", tab.r[0])
        t.at("The magnetic field also", tab.r[1])
        t.at("The method therefore requires", tab.r[2])
        t.at("An error in the", callout("Same effect as an error of the sensor", ERR, 28, head="Error in the reference vector")(12.4).move_to([0, -2.3, 0]))

    def p_pairs_3(self, t):
        self.steps(t, (("", eq(r"A_{BN}\,\mathbf r_i = \mathbf b_i, \qquad i = 1, \dots, N", size=62, color=AMBER, cap="Attitude matrix")), ("It transforms the components", callout("From the reference system into body axes", CYAN, 28)), ("The task is to", callout("One matrix for all pairs", OKAY, 28, head="Task"))), gap=0.75)

    def p_pairs_4(self, t):
        o = np.array([-3.9, -1.9, 0])
        n = np.array([.35, .94, 0]) / np.hypot(.35, .94)
        led = self.ledger(self.TX, callout("3 degrees of freedom", CYAN, 28, head="Attitude"), callout("2 independent numbers", AMBER, 28, head="One direction"), callout("Rotation about the direction", ERR, 28, head="Remains free"), gap=0.6)
        self.show([])
        t.at("An attitude has three", led[0])
        t.at("A unit vector has", arrow2(o, o + 3.7 * n, AMBER, 6), label("b", AMBER, 27).move_to(o + 3.95 * n), led[1])
        ring = Ellipse(width=2.6, height=.9, color=ERR, stroke_width=5).rotate(-20 * D).move_to(o + 2.0 * n)
        t.at("The satellite could still", ring, Rectangle(width=.9, height=.6, color=INK, stroke_width=4).rotate(-20 * D).move_to(o), led[2])

    def p_pairs_5(self, t):
        self.steps(t, (("", callout("4 numbers for 3 degrees of freedom", CYAN, 28, head="Two pairs")), ("It must be equal", eq(r"\mathbf b_1 \cdot \mathbf b_2 = \mathbf r_1 \cdot \mathbf r_2", size=54, color=AMBER, cap="Condition: same angle")), ("With real sensors", callout("Condition not satisfied exactly, no exact solution", ERR, 28, head="Real sensors")), ("The methods differ", note("The methods differ in the way they treat this contradiction."))), gap=0.45)

    def p_pairs_6(self, t):
        self.steps(t, (("", callout("Rotation about the common axis remains free", ERR, 28, head="Parallel or opposite directions")), ("In the shadow of", callout("No Sun, only one direction", ERR, 28, head="Shadow of the Earth")), ("Then a static method", callout("No static solution, the filter bridges the gap", AMBER, 28, head="Consequence"))), gap=0.7)

    def p_pairs_7(self, t):
        self.steps(t, (("", callout("Pair: one direction in body and in reference axes", CYAN, 29)), ("Each pair gives two", callout("2 degrees of freedom per pair, 3 are necessary", AMBER, 29)), ("At least two directions", callout("At least two directions, not parallel, not opposite", ERR, 29))), self.KEY, 0.7)

    # -- 2 TRIAD --------------------------------------------------------------------------------------------------------------
    def p_triad_1(self, t):
        self.steps(t, (("", callout("Harold Black, 1964", CYAN, 28, head="First published method")), ("uses exactly two", callout("Exactly two directions", AMBER, 28, head="TRIAD")), ("Its advantages are", callout("Small effort, result easy to verify", OKAY, 28, head="Advantages"))), gap=0.7)

    def p_triad_2(self, t):
        o = np.array([-4.3, -1.2, 0])
        x, y, z = np.array([2.7, -.25, 0]), np.array([0, 2.7, 0]), np.array([-.95, -1.45, 0])                  # z towards the viewer
        v2 = .62 * x - .85 * z
        led = self.ledger((1.0, 6.75, -3.0, 2.3), eq(r"\mathbf t_1 = \mathbf v_1", size=46, color=AMBER, cap="First axis"), eq(r"\mathbf t_2 = \frac{\mathbf v_1 \times \mathbf v_2}{\|\mathbf v_1 \times \mathbf v_2\|}", size=46, color=AMBER, cap="Second axis"), eq(r"\mathbf t_3 = \mathbf t_1 \times \mathbf t_2", size=46, color=AMBER, cap="Third axis"), gap=0.5)
        L = lambda s, p, c: MathTex(s, color=c, font_size=40).move_to(p)                            # noqa: E731
        self.show([arrow2(o, o + x, CYAN, 6), L(r"\mathbf v_1", o + x + [.35, .1, 0], CYAN), arrow2(o, o + v2, CYAN, 6), L(r"\mathbf v_2", o + v2 + [.4, -.05, 0], CYAN)])
        t.at("The first axis is", L(r"\mathbf t_1", o + .75 * x + [0, -.35, 0], AMBER), led[0])
        t.at("The second axis is", arrow2(o, o + y, AMBER, 6), L(r"\mathbf t_2", o + y + [.4, 0, 0], AMBER), led[1])
        t.at("The third axis is", arrow2(o, o + .95 * z, AMBER, 6), L(r"\mathbf t_3", o + .95 * z + [-.35, .1, 0], AMBER), led[2])

    def p_triad_3(self, t):
        self.steps(t, (("", label("The same construction twice", CYAN, 28, weight="BOLD")), ("The first system uses", eq(r"\mathbf b_1,\ \mathbf b_2 \ \rightarrow\ \mathbf M_b = [\,\mathbf t_1\ \ \mathbf t_2\ \ \mathbf t_3\,]_{\text{body}}", size=48, color=AMBER, cap="Measured vectors")), ("the second one the", eq(r"\mathbf r_1,\ \mathbf r_2 \ \rightarrow\ \mathbf M_r = [\,\mathbf t_1\ \ \mathbf t_2\ \ \mathbf t_3\,]_{\text{reference}}", size=48, color=AMBER, cap="Reference vectors")), ("Both are orthogonal", callout("Both orthogonal, regardless of the errors", OKAY, 28))), gap=0.5)

    def p_triad_4(self, t):
        self.steps(t, (("", callout("The same three axes in two systems", CYAN, 28, head="Both matrices")), ("The attitude matrix must", eq(r"A_{BN}\,\mathbf M_r = \mathbf M_b", size=62, color=AMBER, cap="Condition for all three axes")), ("The solution takes one", callout("Solve for the attitude matrix: your exercise", OKAY, 28))), gap=0.75)

    def p_triad_5(self, t):
        self.steps(t, (("", label("Numerical properties", CYAN, 28, weight="BOLD")), ("It needs two cross", bullet("Two cross products per system", size=28)), ("no iteration and no", bullet("No iteration, no initial value", size=28)), ("The result is an", bullet("Orthogonal matrix with determinant +1", size=28)), ("A separate normalisation", callout("No separate normalisation necessary", OKAY, 28))), gap=0.5)

    def p_triad_6(self, t):
        tab = self._table(["Data", "Available", "Used"], [["First direction", "2", "2"], ["Second direction", "2", "1"], ["Total", "4", "3"]], align="lrr", size=29, dy=.95, width=12.4, colors={}, at=(-6.2, 2.1))
        c = lambda r, *j: VGroup(*[r[k] for k in j])                                               # noqa: E731
        self.show([tab.head, *[VGroup(c(r, 0, 1), r[3:]) for r in tab.r]])
        t.at("The first direction contributes", tab.r[0][2])
        t.at("The second contributes one", tab.r[1][2].set_color(ERR), tab.r[2][2])
        t.at("The measured angle between", callout("Not used, available as a check", AMBER, 28, head="Angle between the directions")(12.4).move_to([0, -2.3, 0]))

    def p_triad_7(self, t):
        self.steps(t, (("", callout("The same coordinate system in body and reference axes", CYAN, 29)), ("The attitude matrix transforms", eq(r"A_{BN}\,\mathbf M_r = \mathbf M_b", size=52, color=AMBER)), ("The method is exact", callout("Exact, simple, limited to two directions", OKAY, 29))), self.KEY, 0.65)

    # -- 3 accuracy -----------------------------------------------------------------------------------------------------------
    def p_acc_1(self, t):
        self.steps(t, (("", eq(r"A\,\mathbf r_1 = \mathbf b_1", size=56, color=AMBER, cap="First direction: exact")), ("The complete error of", callout("The complete error of sensor 1 enters the attitude", ERR, 28)), ("The second measurement only", callout("Only the rotation about the first direction", CYAN, 28, head="Second direction"))), gap=0.7)

    def p_acc_2(self, t):
        self.steps(t, (("", callout("The more accurate sensor comes first", OKAY, 29, head="Rule")), ("The derivation of the", callout("First vector much more accurate than the second", CYAN, 28, head="Assumption")), ("If both sensors have", callout("Information is lost", ERR, 28, head="Similar accuracy"))), gap=0.7)

    def p_acc_3(self, t):
        a, b, _ = errors()
        assert round(a, 1) == 2.4 and round(b, 1) == 3.1 and 1.25 < b / a < 1.3, (a, b)
        tab = self._table(["Order in the TRIAD method", "Total error, RMS"], [["Sun sensor first", "2.4°"], ["Magnetometer first", "3.1°"]], align="lr", size=30, dy=1.1, width=12.0, colors={0: OKAY, 1: ERR}, at=(-6.0, 1.9))
        self.show([tab.head])
        t.at("With the Sun sensor", tab.r[0])
        t.at("With the magnetometer first", tab.r[1])
        t.at("The change of the", callout("Almost 30 % larger with the same hardware", ERR, 28)(12.0).move_to([0, -1.7, 0]))

    def p_acc_4(self, t):
        P = spread(pair(60), (SUN, MAG))
        s = np.sqrt(np.diag(P)) / D
        assert round(s[0], 1) == 2.3 and round(s[1], 1) == .5 and round(s[2], 1) == .5, s
        o, u, m, S, M = self._sky((-5.2, -1.9))
        c = o + 2.1 * u
        led = self.ledger(self.TX, callout("0.5°, two axes", OKAY, 28, head="Perpendicular to the Sun"), callout("2.3°", ERR, 28, head="About the Sun direction"), callout("Directions not perpendicular", AMBER, 27, head="Larger than 2°"), gap=0.55)
        self.show([S, M, label("Sun", AMBER, 24).move_to(o + 3.3 * u), label("magnetic field", CYAN, 24).move_to(o + 2.95 * m)])
        t.at("Perpendicular to the Sun", led[0])
        t.at("The rotation about the Sun", Ellipse(width=.7, height=1.9, color=ERR, stroke_width=5).rotate(25 * D).move_to(c), led[1])
        t.at("This value is larger", led[2])

    def _stars(self, n=4000):
        g, h, a, b = np.random.default_rng(8), np.tan(6 * D), [], []
        for _ in range(n):
            v = unit(np.c_[g.uniform(-h, h, (9, 2)), np.ones(9)])
            f = lambda u: np.sqrt(np.linalg.inv(len(u) * np.eye(3) - u.T @ u)[2, 2])                # noqa: E731
            a.append(f(v[:2]))
            b.append(f(v))
        return np.median(a) / np.median(b)

    def p_acc_5(self, t):
        assert 2.8 < self._stars() < 3.5
        self.steps(t, (("", label("Limits of the method", CYAN, 28, weight="BOLD")), ("It accepts no weights", callout("No weights", ERR, 28)), ("it accepts only two", callout("Only two directions", ERR, 28)), ("In our simulation", callout("2 of 9 stars: 3 times the error about the boresight", AMBER, 28, head="Star tracker"))), gap=0.6)

    def p_acc_6(self, t):
        self.steps(t, (("", eq(r"\|\mathbf v_1 \times \mathbf v_2\| = \sin\theta \rightarrow 0", size=54, color=AMBER, cap="Almost parallel directions")), ("small errors are then", callout("Small errors are strongly amplified", ERR, 28)), ("If the angle is", callout("Angle below the limit, for example 15°: attitude invalid", OKAY, 28, head="Test in the program"))), gap=0.7)

    def p_acc_7(self, t):
        self.steps(t, (("", callout("First direction exact, second only for the rotation", CYAN, 29)), ("The more accurate sensor", callout("The more accurate sensor comes first", OKAY, 29)), ("The method has no", callout("No weights, two directions, test of the angle", ERR, 29))), self.KEY, 0.7)

    # -- 4 Wahba --------------------------------------------------------------------------------------------------------------
    def p_wahba_1(self, t):
        self.steps(t, (("", callout("Grace Wahba, 1965", CYAN, 28, head="General problem")), ("Given is any number", eq(r"\mathbf b_i,\ \mathbf r_i,\ w_i, \qquad i = 1, \dots, N", size=50, color=AMBER, cap="Given: vector pairs with weights")), ("The rotation is wanted", callout("The rotation that fits all pairs best", OKAY, 28, head="Wanted"))), gap=0.7)

    def p_wahba_2(self, t):
        self.steps(t, (("", eq(r"L(A) = \tfrac{1}{2} \sum_{i=1}^{N} w_i\,\|\mathbf b_i - A\,\mathbf r_i\|^2", size=60, color=AMBER, cap="Criterion")), ("The attitude matrix is", callout("Minimum of L", OKAY, 28)), ("In addition, the matrix", eq(r"A^T A = \mathbf I, \qquad \det A = +1", size=50, cap="Constraint"))), gap=0.7)

    def p_wahba_3(self, t):
        self.steps(t, (("", eq(r"w_i = \frac{1}{\sigma_i^2}", size=58, color=AMBER, cap="Weight")), ("the Sun sensor is", eq(r"\frac{w_{\text{Sun}}}{w_{\text{field}}} = \left(\frac{2^\circ}{0.5^\circ}\right)^2 = 16", size=50, cap="Example")), ("Only the ratio of", callout("A common factor cancels", CYAN, 28))), gap=0.6)

    def p_wahba_4(self, t):
        self.steps(t, (("", callout("Distributed symmetrically about the true direction", CYAN, 28, head="Errors")), ("Wahba's criterion with", callout("Maximum likelihood estimate", OKAY, 28, head="Weights 1/σ²")), ("With arbitrary weights", callout("A valid rotation, but not the best one", ERR, 28, head="Other weights"))), gap=0.7)

    def p_wahba_5(self, t):
        self.steps(t, (("", eq(r"\|\mathbf b - A\,\mathbf r\|^2 = 2 - 2\;\mathbf b \cdot (A\,\mathbf r)", size=56, cap="Unit vectors")), ("The constant part", callout("Constant part: no influence", DIM, 28)), ("Therefore, minimising the", eq(r"\min L(A) \quad \Leftrightarrow \quad \max \sum_i w_i\,\mathbf b_i \cdot (A\,\mathbf r_i)", size=54, color=AMBER, cap="Equivalent problem"))), gap=0.7)

    def p_wahba_6(self, t):
        self.steps(t, (("", eq(r"\mathbf B = \sum_i w_i\,\mathbf b_i\,\mathbf r_i^T", size=56, color=AMBER, cap="All measurements in one matrix")), ("The quantity to be", eq(r"\sum_i w_i\,\mathbf b_i \cdot (A\,\mathbf r_i) = \operatorname{tr}(A\,\mathbf B^T)", size=54, cap="Quantity to be maximised")), ("The further effort", callout("Further effort independent of the number of directions", OKAY, 28))), gap=0.6)

    def p_wahba_7(self, t):
        self.steps(t, (("", callout("Not orthogonal, not an attitude matrix", ERR, 28, head="Matrix B")), ("The solution is the", eq(r"\min_A \|A - \mathbf B\|_F^2", size=52, color=AMBER, cap="Rotation closest to B")), ("An ordinary least squares", callout("Nine free elements: not a rotation", ERR, 28, head="Ordinary least squares")), ("This constraint makes", note("The constraint makes the problem nonlinear."))), gap=0.42)

    def p_wahba_8(self, t):
        g, r = np.random.default_rng(4), pair(60)
        b = [unit(v + D * g.standard_normal((200000, 3))) for v in r]
        e = np.sqrt((turn(two_vector(b[0], b[1], r[0], r[1])) ** 2).sum(-1).mean()) / D
        assert round(100 * (1 - total(r, (1, 1)) / e)) == 7 and abs(errors()[0] / total(pair(60), (SUN, MAG)) - 1) < .01
        tab = self._table(["Sensors, 60° apart", "Advantage over TRIAD"], [["Example, 0.5° and 2°", "hardly measurable"], ["Two equal sensors", "7 % smaller error"], ["More than two directions", "all data are used"]], align="ll", size=29, dy=1.05, width=12.4, colors={0: DIM, 1: CYAN, 2: OKAY}, at=(-6.2, 1.9))
        self.show([tab.head])
        t.at("In our example it", tab.r[0])
        t.at("For two sensors with", tab.r[1])
        t.at("The real advantage is", tab.r[2])

    def p_wahba_9(self, t):
        self.steps(t, (("", eq(r"L(A) = \tfrac{1}{2} \sum_i w_i\,\|\mathbf b_i - A\,\mathbf r_i\|^2, \qquad w_i = 1/\sigma_i^2", size=46, color=AMBER)), ("All data are contained", eq(r"\mathbf B = \sum_i w_i\,\mathbf b_i\,\mathbf r_i^T", size=46)), ("the solution maximises", callout("Solution: maximum of tr(A Bᵀ)", OKAY, 29))), self.KEY, 0.55)

    # -- 5 Davenport ----------------------------------------------------------------------------------------------------------
    def p_dav_1(self, t):
        tab = self._table(["Representation", "Numbers", "Constraints"], [["Attitude matrix", "9", "6"], ["Quaternion", "4", "1"]], align="lrr", size=30, dy=1.05, width=12.4, colors={0: ERR, 1: OKAY}, at=(-6.2, 2.0))
        self.show([tab.head])
        t.at("The nine elements of", tab.r[0])
        t.at("become four components", tab.r[1])
        t.at("The orthogonality is", callout("Orthogonality satisfied automatically", OKAY, 28)(12.4).move_to([0, -1.6, 0]))

    def p_dav_2(self, t):
        self.steps(t, (("", callout("Sums of products of two components of q", CYAN, 28, head="Elements of A(q)")), ("Together this gives", eq(r"\operatorname{tr}\!\big(A(\mathbf q)\,\mathbf B^T\big) = \mathbf q^T\,\mathbf K\,\mathbf q", size=62, color=AMBER, cap="Quadratic form")), ("The symmetric matrix K", callout("Symmetric, 4 × 4, contains all measurements", CYAN, 28, head="Matrix K"))), gap=0.7)

    def p_dav_3(self, t):
        self.steps(t, (("", eq(r"\mathbf K = \begin{bmatrix} \mathbf B + \mathbf B^T - \operatorname{tr}(\mathbf B)\,\mathbf I_3 & \mathbf z \\ \mathbf z^T & \operatorname{tr}(\mathbf B) \end{bmatrix}", size=54, color=AMBER, cap="Quaternion with the scalar part last")), ("The vector z contains", eq(r"B_{ij} - B_{ji}", size=46, cap="Vector z: differences across the diagonal")), ("Its signs depend on", callout("Depend on the convention: your exercise", ERR, 28, head="Signs of z"))), gap=0.6)

    def p_dav_4(self, t):
        n = [node(s, 3.9, 1.2, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("Random q, random B", "many cases", CYAN, -4.6, .5), ("Attitude matrix", "trace of A Bᵀ", AMBER, 0, 1.4), ("Matrix K", "quadratic form", AMBER, 0, -.4), ("Equal", "to rounding accuracy", OKAY, 4.6, .5))]
        self.show([n[0]])
        t.at("Calculate the trace directly", link(n[0], n[1]), n[1])
        t.at("then the quadratic form", link(n[0], n[2]), n[2])
        t.at("Both numbers must agree", link(n[1], n[3]), link(n[2], n[3]), n[3])
        t.at("A correct result for", callout("One example with a small angle isn't sufficient", ERR, 28)(12.8).move_to([0, -2.2, 0]))

    def p_dav_5(self, t):
        r = pair(60)
        l = np.linalg.eigvalsh(davenport(r, r, np.array([16.0, 1.0]) / 17))                         # noqa: E741
        a = np.linspace(-90, 90, 181)
        c = lambda k: l[-1] * np.cos(a * D) ** 2 + l[k] * np.sin(a * D) ** 2                        # noqa: E731
        p = Plot((-6.45, .9, -3.2, 2.7), (-90, 90), (-1.3, 1.3), "Direction of q from the first eigenvector, °", "Quadratic form", [-90, -45, 0, 45, 90], [])
        led = self.ledger((1.5, 6.75, -3.0, 2.3), eq(r"\mathbf q = \sum_i c_i\,\mathbf q_i, \quad \sum_i c_i^2 = 1", size=39, cap="Four eigenvectors"), eq(r"\mathbf q^T \mathbf K\,\mathbf q = \sum_i \lambda_i\,c_i^2", size=42, color=AMBER, cap="Average of the eigenvalues"), callout("Eigenvector of the largest eigenvalue", OKAY, 27, head="Maximum"), gap=0.6)
        self.show([])
        t.at("We express q in", led[0])
        t.at("The value of the form", p, p.line(a, c(2), CYAN, 5), p.line(a, c(1), DIM, 4), p.tag("to eigenvector 2", 88, .72, CYAN, side=LEFT), p.tag("to eigenvector 3", 30, -.75, DIM, side=LEFT), led[1])
        t.at("it reaches this value", p.dots([0], [l[-1]], OKAY, .14), led[2])

    def p_dav_6(self, t):
        self.steps(t, (("", callout("Eigenvalue problem, no initial value, no local minimum", OKAY, 28, head="Result")), ("The sign of the", callout("q and −q: the same attitude", CYAN, 28, head="Sign of the eigenvector")), ("For a continuous output", callout("Select the sign closer to the previous quaternion", AMBER, 28, head="Continuous output"))), gap=0.65)

    def p_dav_7(self, t):
        w = np.array([16.0, 1.0]) / 17
        e = lambda v, k: np.linalg.eigvalsh(davenport(v, v, k))[::-1]                               # noqa: E731
        one, a, b = [x / x[0] for x in (e(pair(60), np.array([1.0, 0.0])), e(pair(60), w), e(pair(10), w))]
        assert abs(one[1] - 1) < 1e-9 and round(100 * (1 - a[1])) == 9 and round(100 * (1 - b[1]), 1) == .3
        tab = self._table(["Data", "Second eigenvalue / largest", "Attitude"], [["One direction", "1.000", "not determined"], ["Two directions, 60°", "0.913", "determined"], ["Two directions, 10°", "0.997", "inaccurate"]], align="lrl", size=28, dy=1.0, width=12.8, colors={0: ERR, 1: OKAY, 2: AMBER}, at=(-6.4, 2.0))
        self.show([tab.head])
        t.at("the two largest eigenvalues", tab.r[0])
        t.at("The method hasn't failed", callout("The data are insufficient, the method works", CYAN, 28)(12.8).move_to([0, -2.3, 0]))
        t.at("In the example with", tab.r[1])
        t.at("At ten degrees", tab.r[2])

    def p_dav_8(self, t):
        self.steps(t, (("", eq(r"\max_{\|\mathbf q\| = 1}\ \mathbf q^T\,\mathbf K\,\mathbf q", size=54, color=AMBER)), ("The optimal quaternion", callout("Eigenvector of K for the largest eigenvalue", OKAY, 29)), ("If the two largest", callout("Two largest eigenvalues equal: attitude not determined", ERR, 29))), self.KEY, 0.65)

    # -- 6 implementation -----------------------------------------------------------------------------------------------------
    def p_impl_1(self, t):
        y = .9
        X = lambda v: -6.0 + (v - 1963) * .72                                                       # noqa: E731
        ev = ((1964, "TRIAD", CYAN), (1965, "Wahba's problem", CYAN), (1978, "HEAO-B: q method", AMBER), (1979, "MAGSAT: QUEST", OKAY))
        mark = lambda v, s, c, d: VGroup(Line([X(v), y - .2, 0], [X(v), y + .2, 0], color=c, stroke_width=6), label(f"{v}  {s}", c, 24).move_to([X(v) + (.0 if v > 1970 else -.1), y + d, 0], aligned_edge=LEFT if v < 1970 else RIGHT))      # noqa: E731
        self.show([Line([-6.4, y, 0], [6.4, y, 0], color=DIM, stroke_width=3), mark(*ev[0], .7), mark(*ev[1], -.7)])
        t.at("Davenport's method was used", mark(*ev[2], .7))
        t.at("The satellite MAGSAT", mark(*ev[3], -.7))
        t.at("For this purpose", callout("Same problem, faster calculation, most widely used", OKAY, 28, head="QUEST: quaternion estimator")(12.6).move_to([0, -1.9, 0]))

    def p_impl_2(self, t):
        n = [node(s, 3.7, 1.3, c, sub=u, at=(x, 1.0, 0), size=24) for s, u, c, x in (("Starting value", "known, very good", CYAN, -4.6), ("Newton's method", "largest eigenvalue", AMBER, 0), ("Linear system", "quaternion", OKAY, 4.6))]
        self.show([])
        t.at("It searches only for", n[1])
        t.at("A very good starting", n[0], link(n[0], n[1]))
        t.at("The quaternion then follows", link(n[1], n[2]), n[2])
        t.at("The solved problem is", callout("Same problem, same solution as the q method", CYAN, 28)(12.6).move_to([0, -1.5, 0]))

    def p_impl_3(self, t):
        self.steps(t, (("", callout("In principle less robust than an eigenvalue routine", AMBER, 28, head="Roots of the characteristic polynomial")), ("the formulas lose their", callout("Rotation by 180°: loss of accuracy", ERR, 28, head="Singular case")), ("The remedy is a", callout("Method of sequential rotations: change of the reference axes", OKAY, 27, head="Remedy"))), gap=0.65)

    def p_impl_4(self, t):
        tab = self._table(["Method", "Calculation", "Result"], [["q method", "eigenvalues of K, 4 × 4", "quaternion"], ["SVD", "singular values of B, 3 × 3", "attitude matrix"], ["QUEST", "Newton's method, linear system", "quaternion"]], align="lll", size=28, dy=.95, width=12.8, colors={0: OKAY, 1: OKAY, 2: AMBER}, at=(-6.4, 2.1))
        self.show([tab.head, tab.r[2], tab.r[0]])
        t.at("An alternative is", tab.r[1])
        t.at("All methods must give", callout("Same attitude within the numerical accuracy", CYAN, 28)(12.8).move_to([0, -2.2, 0]))

    def p_impl_5(self, t):
        self.steps(t, (("", code("Rotation.align_vectors(b, r, weights)", 27)), ("the returned matrix is", callout("as_matrix(): attitude matrix A", OKAY, 28, head="Matrix")), ("The returned quaternion", callout("as_quat(): conjugate of the quaternion of this course", ERR, 28, head="Quaternion")), ("Therefore, compare matrices", callout("Compare matrices, not quaternions", CYAN, 28))), gap=0.5)

    def p_impl_6(self, t):
        assert 9 < 1 / STAR ** 2 / 1e9 < 10 and round(STAR / SEC) == 2
        self.steps(t, (("", eq(r"\sigma = 2'' \approx 10^{-5}\,\text{rad} \quad \Rightarrow \quad w = \frac{1}{\sigma^2} \approx 10^{10}", size=50, cap="Star tracker")), ("In single precision", callout("Possible loss of accuracy", ERR, 28, head="Single precision")), ("Divide all weights", eq(r"w_i \rightarrow \frac{w_i}{\sum_j w_j}", size=48, color=AMBER, cap="Normalised weights: same attitude"))), gap=0.55)

    def p_impl_7(self, t):
        g = np.random.default_rng(2)
        r = unit(g.standard_normal((5, 3)))
        for q in [*unit(g.standard_normal((40, 4))), np.array([1.0, 0, 0, 0]), np.array([0, 0, 0, 1.0])]:
            A = Rotation.from_quat(q).as_matrix().T
            assert abs(optimum(r @ A.T, r, np.ones(5)) - A).max() < 1e-12
        self.steps(t, (("", label("Test of the implementation", CYAN, 28, weight="BOLD")), ("The calculated attitude", bullet("Thousands of random attitudes without noise", size=28)), ("Rotations of one hundred", bullet("Rotations of 180° and almost 0°", size=28)), ("Then follow a permutation", bullet("Permutation of the pairs, common factor on the weights", size=28)), ("a comparison with", bullet("Comparison with a second method", size=28))), gap=0.5)

    def p_impl_8(self, t):
        self.steps(t, (("", callout("QUEST and q method: the same problem", CYAN, 29)), ("Today a robust", callout("Robust eigenvalue routine", OKAY, 29)), ("Check the conventions", callout("Check conventions, normalise weights, test 180°", AMBER, 29))), self.KEY, 0.7)

    # -- 7 covariance ---------------------------------------------------------------------------------------------------------
    def p_cov_1(self, t):
        o = np.array([-3.9, -2.2, 0])
        a = o + np.array([0, 3.0, 0])
        g = np.random.default_rng(7).standard_normal((70, 2)) * [.55, .17]
        led = self.ledger(self.TX, callout("QUEST measurement model", CYAN, 28, head="Model"), callout("Same σ in both axes of the plane", AMBER, 28, head="Error"), callout("No error, length is 1", DIM, 28, head="Along the direction"), gap=0.55)
        self.show([arrow2(o, a, CYAN, 6), label("true direction", CYAN, 23).move_to(o + [1.35, 1.2, 0])])
        t.at("the QUEST measurement model", led[0])
        t.at("The error lies in", Ellipse(width=3.6, height=1.1, color=AMBER, stroke_width=4).move_to(a), VGroup(*[Dot(a + np.array([x, y, 0]), radius=.04, color=AMBER) for x, y in g]), led[1])
        t.at("There is no error", led[2])

    def p_cov_2(self, t):
        self.steps(t, (("", eq(r"\mathbf F = \sum_i \frac{1}{\sigma_i^2}\,\big(\mathbf I - \mathbf b_i\,\mathbf b_i^T\big)", size=56, color=AMBER, cap="Information of all directions")), ("The inverse of the", eq(r"\mathbf P = \mathbf F^{-1}", size=56, color=AMBER, cap="Covariance of the attitude error, body axes")), ("Only the directions", callout("Only directions and σ, no measured values", CYAN, 28))), gap=0.6)

    def p_cov_3(self, t):
        self.steps(t, (("", eq(r"\big(\mathbf I - \mathbf b\,\mathbf b^T\big)\,\mathbf b = \mathbf 0", size=58, color=AMBER, cap="Projection perpendicular to b")), ("so the direction gives", callout("No information about the rotation about b", ERR, 28)), ("For the two axes", callout("Full information 1/σ² for the two axes perpendicular to b", OKAY, 28))), gap=0.75)

    def p_cov_4(self, t):
        s, e = np.sqrt(np.diag(spread(pair(60), (SUN, MAG)))) / D, errors()[2]
        assert np.all(abs(e / s - 1) < .012) and round(total(pair(60), (SUN, MAG)), 1) == 2.4, (e, s)
        tab = self._table(["Error, 1 σ", "Formula", "Simulation"], [["About the Sun direction", f"{s[0]:.1f}°", f"{e[0]:.1f}°"], ["Perpendicular to the Sun, two axes", "0.5°", "0.5°"], ["Total", f"{total(pair(60), (SUN, MAG)):.1f}°", f"{np.sqrt((e ** 2).sum()):.1f}°"]], align="lrr", size=28, dy=.95, width=12.6, colors={0: ERR}, at=(-6.3, 2.1))
        assert all(round(v, 1) == .5 for v in (*s[1:], *e[1:]))
        c = lambda r, *j: VGroup(*[r[k] for k in j])                                               # noqa: E731
        self.show([tab.head, *[VGroup(c(r, 0, 1), r[3:]) for r in tab.r]])
        t.at("A simulation with", *[r[2] for r in tab.r])
        t.at("The covariance can therefore", callout("Calculated before the mission, without measured data", OKAY, 28)(12.6).move_to([0, -2.2, 0]))

    def p_cov_5(self, t):
        a = np.linspace(8, 172, 165)
        y = np.array([total(pair(v), (SUN, MAG)) for v in a])
        f = lambda v: total(pair(v), (SUN, MAG))                                                   # noqa: E731
        assert round(f(90), 1) == 2.1 and 1.9 < f(30) / f(90) < 2.05 and 11.7 < f(10) < 12
        p = Plot(self.FIG, (0, 180), (0, 15), "Angle between Sun and magnetic field, °", "Total attitude error, °", [0, 30, 60, 90, 120, 150, 180], [0, 5, 10, 15])
        led = self.ledger(self.TXT, callout("2.1°", OKAY, 28, head="At 90°"), callout("4.2°", AMBER, 28, head="At 30°"), callout("Almost 12°", ERR, 28, head="At 10°"), gap=0.6)
        self.show([p, p.line(a, y, CYAN, 5)])
        t.at("At ninety degrees", p.dots([90], [f(90)], OKAY, .13), led[0])
        t.at("At thirty degrees", p.dots([30], [f(30)], AMBER, .13), led[1])
        t.at("at ten degrees", p.dots([10], [f(10)], ERR, .13), led[2])

    def p_cov_6(self, t):
        self.steps(t, (("", callout("Rotation about the common direction of the vectors", ERR, 28, head="Largest error for a small angle")), ("It is inversely proportional", eq(r"\sigma \propto \frac{1}{\sin\theta}", size=54, color=AMBER)), ("A specification must therefore", callout("State the geometry or the percentage of the time", CYAN, 28, head="Specification"))), gap=0.6)

    def p_cov_7(self, t):
        g, h, P = np.random.default_rng(11), np.tan(6 * D), []
        for _ in range(3000):
            v = unit(np.c_[g.uniform(-h, h, (9, 2)), np.ones(9)])
            P.append(np.diag(np.linalg.inv(9 * np.eye(3) - v.T @ v)))
        s = np.sqrt(np.median(P, 0)) * STAR / SEC
        assert round(s[0], 1) == .7 and 7.5 < s[2] < 9.2, s
        v = g.uniform(-1, 1, (9, 2)) * 1.35
        c = np.array([-4.2, .1, 0])
        led = self.ledger((-1.2, 6.75, -3.0, 2.3), callout("9 stars, 12° field of view, σ = 2″ per star", CYAN, 27, head="Star tracker"), callout("0.7″", OKAY, 28, head="Perpendicular to the boresight"), callout("About 8″: all stars in a narrow cone", ERR, 28, head="About the boresight"), gap=0.55)
        self.show([Rectangle(width=3.2, height=3.2, color=FAINT, stroke_width=4).move_to(c), *[Dot(c + np.array([x, y, 0]), radius=.07, color=AMBER) for x, y in v]])
        t.at("Nine stars in a", led[0])
        t.at("give seven tenths", led[1])
        t.at("and about eight arcseconds", led[2])

    def p_cov_8(self, t):
        self.steps(t, (("", eq(r"\sigma_i^2 = \sigma_{b,i}^2 + \sigma_{r,i}^2", size=58, color=AMBER, cap="Sensor and reference vector")), ("For the magnetometer", callout("Errors of the field model and of the position", CYAN, 28, head="Magnetometer")), ("A constant offset", callout("Not reduced by averaging, needs a calibration", ERR, 28, head="Constant offset"))), gap=0.65)

    def p_cov_9(self, t):
        self.steps(t, (("", eq(r"\mathbf P = \Big[\sum_i \sigma_i^{-2}\,(\mathbf I - \mathbf b_i\,\mathbf b_i^T)\Big]^{-1}", size=50, color=AMBER)), ("Each direction determines", callout("Each direction determines two axes", CYAN, 29)), ("A small angle between", callout("Small angle: large error, regardless of the sensors", ERR, 29))), self.KEY, 0.6)

    # -- 8 check --------------------------------------------------------------------------------------------------------------
    def p_ver_1(self, t):
        self.steps(t, (("", eq(r"2\,L_{\min} \sim \chi^2_{\,2N-3}", size=64, color=AMBER, cap="Weights 1/σ²")), ("The number of degrees", callout("2 numbers per direction, 3 used by the attitude", CYAN, 28, head="2N − 3 degrees of freedom")), ("A value that is", callout("Error in the data", ERR, 28, head="Value much too large"))), gap=0.7)

    def p_ver_2(self, t):
        from scipy.stats import chi2
        T = images()[0]
        assert abs(T.mean() - 15) < .5 and round(chi2.ppf(.95, 15)) == 25 and round(chi2.ppf(.999, 15)) == 38
        x = np.linspace(0, 45, 200)
        p = Plot(self.FIG, (0, 45), (0, .09), "Test value", "Probability density", [0, 15, 25, 38], [])
        h, e = np.histogram(T, bins=np.arange(0, 46, 2.5), density=True)
        bars = VGroup(*[Rectangle(width=p.at(b, 0)[0] - p.at(a, 0)[0], height=max(.01, p.at(a, v)[1] - p.at(a, 0)[1]), stroke_width=2, color=FAINT, fill_color=FAINT, fill_opacity=.5).move_to((p.at(a, 0) + p.at(b, v)) / 2) for v, a, b in zip(h, e, e[1:])])
        led = self.ledger(self.TXT, callout("15 degrees of freedom", CYAN, 28, head="9 stars"), callout("Mean 15, 95 % < 25", AMBER, 28, head="Correct data"), callout("0.1 % exceed it", ERR, 28, head="Limit 38"), gap=0.6)
        self.show([p, bars, p.line(x, chi2.pdf(x, 15), CYAN, 5), led[0]])
        t.at("The average of the", led[1])
        t.at("Only one of one", p.line([38, 38], [0, .07], ERR, 4), led[2])

    def p_ver_3(self, t):
        T, E = images(20.0, 800, seed=6)
        T0, E0 = images()
        r = np.sqrt((E ** 2).mean()) / np.sqrt((E0 ** 2).mean())
        assert 84 < np.median(T) < 94 and (T > 38).mean() > .985 and 2.05 < r < 2.8, (np.median(T), (T > 38).mean(), r)
        self.steps(t, (("", callout("Position shifted by 20″, about 10 σ", ERR, 28, head="Faulty star")), ("The typical test value", callout("Almost 90, limit 38: detected", OKAY, 28, head="Test value")), ("Without the test", callout("Error about the boresight more than doubled, result plausible", ERR, 27, head="Without the test"))), gap=0.7)

    def p_ver_4(self, t):
        s = np.hypot(SUN, MAG)
        assert round(s, 1) == 2.1 and round(3 * s) == 6
        self.steps(t, (("", callout("Angle between the vectors", CYAN, 28, head="Two directions: 1 degree of freedom")), ("the difference between the", eq(r"\sigma = \sqrt{0.5^2 + 2^2}\,^\circ = 2.1^\circ", size=50, color=AMBER, cap="Measured minus calculated angle")), ("A limit of three", callout("3 σ = 6°", AMBER, 28, head="Limit")), ("An error that doesn't", callout("Errors that don't change the angle remain undetected", ERR, 28))), gap=0.42)

    def _field(self):
        """Direction change of a dipole field in 10 s over the latitude, polar orbit 550 km."""
        f = lambda u: 3 * (-np.sin(u)) * np.array([np.cos(u), np.sin(u)]) + np.array([0, 1])       # noqa: E731
        h = 10 * np.sqrt(398600.4415 / 6928.137 ** 3)
        g = lambda u: abs((np.diff([np.arctan2(*f(u)[::-1]), np.arctan2(*f(u + h)[::-1])])[0] + np.pi) % (2 * np.pi) - np.pi) / D      # noqa: E731
        x = np.linspace(-90, 90, 181)
        return x, np.array([g(v * D) for v in x])

    def p_ver_5(self, t):
        x, y = self._field()
        assert .9 < y.min() < 1.02 and 1.8 < y.max() < 1.95, (y.min(), y.max())
        p = Plot(self.FIG, (-90, 90), (0, 2.5), "Magnetic latitude, °", "Rotation of the field in 10 s, °", [-90, -45, 0, 45, 90], [0, 1, 2])
        led = self.ledger(self.TXT, callout("1° to 2° in 10 s", ERR, 28, head="Polar orbit, 550 km"), callout("σ = 2°", CYAN, 28, head="Magnetometer"), callout("Transform to one time with the gyro", OKAY, 28, head="Different times"), gap=0.6)
        self.show([p])
        t.at("In a polar low", p.line(x, y, CYAN, 5), led[0])
        t.at("Data of this age", p.line([-90, 90], [2, 2], AMBER, 3, dash=True), led[1])
        t.at("If the sensors are", led[2])

    def p_ver_6(self, t):
        self.steps(t, (("", label("Conditions for a valid attitude", CYAN, 28, weight="BOLD")), ("At least two directions", bullet("At least two valid directions", size=28)), ("The angle between them", bullet("Angle between them large enough", size=28)), ("The two largest eigenvalues", bullet("Two largest eigenvalues clearly different", size=28)), ("The test value lies", bullet("Test value below the limit", size=28)), ("Otherwise the status", callout("Status invalid, safe mode", ERR, 28, head="Otherwise"))), gap=0.32)

    def p_ver_7(self, t):
        n = [node(s, 3.7, 1.3, c, sub=u, at=(x, 1.1, 0), size=24) for s, u, c, x in (("Static solution", "attitude, covariance", CYAN, -4.6), ("Filter", "initial value", AMBER, 0), ("Comparison", "independent monitor", OKAY, 4.6))]
        self.show([n[0], link(n[0], n[1]), n[1]])
        t.at("After the start", link(n[1], n[2]), n[2])
        t.at("If the difference between", callout("Difference larger than expected: one solution is wrong", ERR, 28)(12.6).move_to([0, -1.5, 0]))

    def p_ver_8(self, t):
        self.steps(t, (("", callout("Twice the minimum of L: chi-square test", CYAN, 29)), ("It needs correct weights", callout("Correct weights, more than two directions", AMBER, 29)), ("Use only simultaneous", callout("Simultaneous data, attitude with covariance to the filter", OKAY, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("At least two directions that aren't parallel", CYAN, 28, head="Attitude")), ("TRIAD constructs a", callout("Two directions, the first one exact", AMBER, 28, head="TRIAD")), ("It is suitable for", callout("Simple systems, the more accurate sensor first", OKAY, 28))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", eq(r"L(A) = \tfrac{1}{2} \sum_i w_i\,\|\mathbf b_i - A\,\mathbf r_i\|^2", size=48, color=AMBER, cap="Wahba's problem")), ("Davenport's method condenses", callout("Eigenvector of K for the largest eigenvalue", CYAN, 28, head="q method")), ("QUEST solves the same", callout("The same problem with less computing time", OKAY, 28, head="QUEST"))), gap=0.6)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("From directions and sensor errors alone", CYAN, 28, head="Covariance")), ("The geometry is as", callout("As important as the quality of the sensors", AMBER, 28, head="Geometry")), ("The minimum value of", callout("Are the data consistent with the assumed errors?", OKAY, 28, head="Minimum of the criterion"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Only the data of one moment", CYAN, 28, head="Static solution")), ("It ignores the gyro", callout("Gyro and earlier measurements not used", ERR, 28)), ("The next lecture combines", callout("Multiplicative extended Kalman filter: attitude and gyro bias", OKAY, 28, head="Next lecture"))), gap=0.7)
