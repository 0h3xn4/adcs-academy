"""m01.L3 Quaternions: the pictures (script: L3_quaternions.script.md)."""

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
AS = D / 3600


def quat(e, deg):
    e = np.array(e, float) / np.linalg.norm(e)
    return np.append(e * np.sin(deg * D / 2), np.cos(deg * D / 2))


def mat(q):                                                                                 # M&C Eq. (2.125), first form
    v, s = q[:3], q[3]
    return (s * s - v @ v) * np.eye(3) - 2 * s * cross_m(v) + 2 * np.outer(v, v)


def cross_m(v):
    return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


def mul(q, p):                                                                              # M&C Eq. (2.82a)
    return np.append(q[3] * p[:3] + p[3] * q[:3] - np.cross(q[:3], p[:3]), q[3] * p[3] - q[:3] @ p[:3])


def inv(q):
    return np.append(-q[:3], q[3])


def between(q, p):
    """Angle between two attitudes, deg."""
    d = mul(q, inv(p) / (p @ p)) / np.linalg.norm(q) * np.linalg.norm(p)
    return np.degrees(2 * np.arctan2(np.linalg.norm(d[:3]), abs(d[3])))


Q0 = mul(mul(quat([1, 0, 0], 30), quat([0, 1, 0], 10)), quat([0, 0, 1], 4))                  # roll 30, pitch 10, yaw 4 deg (lecture 1.2)
assert np.allclose(np.round(Q0, 3), [0.255, 0.093, 0.011, 0.962]) and round(np.degrees(2 * np.arccos(Q0[3])), 1) == 31.5
assert np.allclose(mat(Q0), R1(30 * D) @ R2(10 * D) @ R3(4 * D)) and round(2 * Q0[3], 1) == 1.9
CAM, YAW = quat([1, 0, 0], 20), quat([0, 0, 1], 40)                                          # section 5
RIGHT_Q, WRONG_Q = mul(CAM, YAW), mul(YAW, CAM)
assert np.allclose(mat(RIGHT_Q), R1(20 * D) @ R3(40 * D)) and round(between(RIGHT_Q, WRONG_Q), 1) == 13.6
assert np.sum(~np.isclose(RIGHT_Q, WRONG_Q)) == 1
BORE = np.degrees(np.arccos(np.clip(mat(RIGHT_Q)[2] @ mat(WRONG_Q)[2], -1, 1)))
QV = r"\mathbf q_v"


def shortcut(M):
    """Quaternion from a matrix, always starting with the scalar part (section 4)."""
    s = np.sqrt(max(0, 1 + np.trace(M))) / 2
    return np.append(np.array([M[1, 2] - M[2, 1], M[2, 0] - M[0, 2], M[0, 1] - M[1, 0]]) / (4 * s), s)


def largest(M):
    K = np.eye(4)
    K[:3, :3] += M + M.T - np.trace(M) * np.eye(3)
    K[3, 3] += np.trace(M)
    K[:3, 3] = K[3, :3] = [M[1, 2] - M[2, 1], M[2, 0] - M[0, 2], M[0, 1] - M[1, 0]]
    r = K[np.argmax(np.diag(K))]
    return r / np.linalg.norm(r)


QT = quat([2, -1, 2], 179.9)
M6 = np.round(mat(QT), 6)
QS, QB = shortcut(M6), largest(M6)
assert round(np.linalg.norm(QS), 2) == 0.87 and round(between(QS, QT) * 3600) == 126 and round(between(QB, QT) * 3600, 2) == 0.15


def axis_sim(x0, sign, kp=0.2, kd=2.0, J=10.0, T=250, dt=0.02):
    """One axis with the law of section 6. Returns time, angle and rate in s, deg and deg/s."""
    x, w, out = x0 * D, 0.0, [(0, x0, 0)]
    for k in range(int(T / dt)):
        s = np.sign(np.cos(x / 2)) if sign else 1.0
        w += (-kp * s * np.sin(x / 2) - kd * w) / J * dt
        x += w * dt
        out.append(((k + 1) * dt, x / D, w / D))
    return np.array(out).T


def qcol(q, d=3, name=None, size=EQS, color=INK):
    return matrix(np.array(q).reshape(4, 1), size, d=d, name=name, dy=0.5, colors=[color] * 4 if color != INK else None, by="row") if color != INK else matrix(
        np.array(q).reshape(4, 1), size, d=d, name=name, dy=0.5)


class Lecture(ProLecture):

    # -- introduction ---------------------------------------------------------------------------------
    def p_open_1(self, t):
        v = View(-30, 20).at((3.7, -0.2), 1.9)
        head = VGroup(label("Module 1   Attitude representations   |   Lecture 3", CYAN, 25), label("Quaternions", INK, 46, weight="BOLD")
                      ).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.75, 0], aligned_edge=LEFT)
        rows = [bullet(s)(6.4) for s in ("Star tracker outputs", "Attitude filters", "Controllers", "Simulation tools")]
        VGroup(*rows).arrange(DOWN, buff=0.24, aligned_edge=LEFT).next_to(head, DOWN, buff=0.6, aligned_edge=LEFT)
        self.show([head, satellite(v, lambda: mat(Q0), live=False)])
        t.at("star tracker outputs", rows[0])
        t.at("attitude filters", rows[1])
        t.at("in controllers", rows[2])
        t.at("simulation tools", rows[3])

    def p_open_2(self, t):
        tab = Table(["Representation", "Numbers", "Constraints", "Singular points"], [["Attitude matrix", "9", "6", "none"], ["Euler angles", "3", "0", "yes"], ["Quaternion", "4", "1", "none"]],
                    size=28, dy=0.95, width=12.6, colors={2: AMBER}).move_to([-6.3, 1.8, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("nine elements", tab.r[0])
        t.at("Euler angles need", tab.r[1])
        t.at("The quaternion uses", tab.r[2])

    def p_open_3(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.1), callout(MathTex(r"q \ \text{ and } -q \ \text{ describe the same attitude}", font_size=EQ, color=INK), AMBER, head="Sign"),
                        callout(MathTex(r"q \otimes p \ \text{ or } \ q \odot p", font_size=EQ, color=INK), AMBER, head="Product definition"),
                        callout("Consequences in interfaces and control laws", ERR, 28), gap=0.5)
        self.show([])
        t.at("two quaternions with", g[0])
        t.at("two different definitions", g[1])
        t.at("have consequences", g[2])

    def p_open_4(self, t):
        L, R = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("From lectures 1.1 and 1.2", CYAN, 27, weight="BOLD"), bullet("Axis angle form of the matrix"), bullet("First rotation on the right"), bullet("Passive convention"))
        b = self.ledger((R[0], R[1], -2.6, 1.9), label("Next lecture", CYAN, 27, weight="BOLD"), bullet("1.4  Attitude kinematics and integration"))
        self.show([a[0]])
        t.at("the axis angle form", a[1])
        t.at("the composition rule", a[2])
        t.at("the passive convention", a[3])
        t.at("Kinematics", *b)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We define", "derive the attitude matrix", "the two signs", "extract the quaternion", "compare the product", "the attitude error", "the implementation"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.7, 2.2), label("Objectives", CYAN, 28, weight="BOLD"), bullet("Convert between quaternion, axis and angle, and matrix", size=28), bullet("Compose rotations in a stated convention", size=28),
                        bullet("Compute an attitude error that is independent of the sign", size=28), bullet("Review a quaternion interface", size=28), gap=0.5)
        self.show([g[0]])
        t.at("convert between", g[1])
        t.at("compose rotations", g[2])
        t.at("an attitude error", g[3])
        t.at("review a quaternion", g[4])

    # -- 1 definition -------------------------------------------------------------------------------------
    def p_def_1(self, t):
        v = View(-35, 20).at((-3.6, -0.4), 2.2)
        e = Q0[:3] / np.linalg.norm(Q0[:3])
        o = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], NNN, 1.0, sw=4, size=EQS, live=False)
        b = frame3(v, lambda: mat(Q0), [None] * 3, AXES, 1.0, sw=SW, live=False)
        ev = Vec3(v, lambda: 1.35 * e, AMBER, r"\mathbf e,\ \varphi", size=EQ, sw=6, live=False, loff=(-0.2, -0.2, 0))
        led = self.ledger((0.9, 6.75, -3, 2.4), eq(r"A_{BN} = A(\mathbf e,\ \varphi)", cap="Euler's theorem"),
                          eq(r"q = \begin{bmatrix} \mathbf e\,\sin(\varphi/2)\\ \cos(\varphi/2)\end{bmatrix}", size=54, color=AMBER, cap="Unit quaternion"), gap=0.8)
        self.show([o])
        t.at("a single rotation", b, led[0])
        t.at("a unit vector", ev)
        t.at("The quaternion contains", led[1])

    def p_def_2(self, t):
        e = MathTex(r"q =", r"\begin{bmatrix} q_1\\ q_2\\ q_3\\ q_4\end{bmatrix}", r"= \begin{bmatrix}" + QV + r"\\ q_4\end{bmatrix}", font_size=50, color=INK).move_to([-3.6, 0.2, 0])
        led = self.ledger((0.6, 6.75, -3, 2.4), callout(MathTex(r"q_1,\ q_2,\ q_3", font_size=EQ, color=INK), CYAN, head="Vector part"), callout(MathTex(r"q_4", font_size=EQ, color=INK), AMBER, head="Scalar part: here the last element"),
                          callout(MathTex(r"(q_0,\ q_1,\ q_2,\ q_3)", font_size=EQ, color=INK), ERR, head="Other sources: scalar part first"), gap=0.45)
        self.show([e])
        t.at("the vector part", led[0])
        t.at("the scalar part is", led[1])
        t.at("Other sources", led[2])

    def p_def_3(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.2), eq(r"\|q\|^2 = \|\mathbf e\|^2 \sin^2(\varphi/2) + \cos^2(\varphi/2) = 1", size=50),
                        eq(r"4 \text{ numbers} - 1 \text{ constraint} = 3 \text{ degrees of freedom}", size=44), callout("Attitude quaternions are always unit quaternions.", OKAY, 28), gap=0.75)
        self.show([g[0]])
        t.at("Four numbers with", g[1])
        t.at("always unit", g[2])

    def p_def_4(self, t):
        v = View(-30, 20).at((-4.3, -0.4), 1.9)
        e = Q0[:3] / np.linalg.norm(Q0[:3])
        assert np.allclose(np.round(e, 2), [0.94, 0.34, 0.04])
        sat = satellite(v, lambda: mat(Q0), live=False)
        ax = Vec3(v, lambda: 1.5 * e, AMBER, r"\mathbf e", size=EQ, sw=6, live=False)
        tab = Table(["Roll", "Pitch", "Yaw"], [["30°", "10°", "4°"]], size=27, dy=0.7, width=5.4).move_to([-0.2, 2.2, 0], aligned_edge=UP + LEFT)
        ea = MathTex(r"\varphi = 31.5^\circ,\quad \mathbf e = (0.94,\ 0.34,\ 0.04)", font_size=EQ, color=AMBER).move_to([-0.2, 0.15, 0], aligned_edge=LEFT)
        m = qcol(Q0, name="q").move_to([1.3, -1.8, 0])
        self.show([sat, tab])
        t.at("As a single rotation", ax, ea)
        t.at("The quaternion is", m)

    def p_def_5(self, t):
        p = Plot((-6.75, 0.7, -3.2, 2.7), (0, 360), (-1, 1), "Rotation angle, deg", "Quaternion elements", [0, 90, 180, 270, 360], [-1, -0.5, 0, 0.5, 1])
        x = np.linspace(0, 360, 200)
        a, b = p.line(x, np.cos(x * D / 2), AMBER, 5), p.line(x, np.sin(x * D / 2), CYAN, 5)
        ta, tb = p.tag("scalar part", 205, -0.55, AMBER, LEFT, 0.05, 23), p.tag("vector part (size)", 185, 0.78, CYAN, DOWN, 0.05, 21)
        led = self.ledger((1.3, 6.75, -3, 2.5), eq(r"q_4 \approx 1:\ \text{small rotation}", size=EQS, color=AMBER), eq(r"q_4 = 0:\ \varphi = 180^\circ", size=EQS, color=AMBER),
                          eq(QV + r" \parallel \mathbf e:\ \text{rotation axis}", size=EQS, color=CYAN), callout(MathTex(r"q_1 = 0.255 \gg q_2,\ q_3", font_size=EQS, color=INK), OKAY, head="Mainly a roll rotation"), gap=0.55)
        self.show([p])
        t.at("The scalar part gives", a, ta)
        t.at("If it is close to one", led[0])
        t.at("one hundred and eighty degrees", led[1])
        t.at("The vector part gives", b, tb, led[2])
        t.at("Here the first element", led[3])

    def p_def_6(self, t):
        assert round(np.degrees(0.002), 2) == 0.11
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(QV + r" \approx \tfrac12\,\varphi\,\mathbf e", size=54, color=AMBER, cap="Small rotation"),
                        eq(r"q_1 = 0.001 \;\rightarrow\; \varphi_1 = 0.002\ \mathrm{rad} = 0.11^\circ", size=46, cap="Telemetry"), callout("Error state of attitude filters", CYAN, 28), gap=0.7)
        self.show([])
        t.at("half of the rotation vector", g[0])
        t.at("An element of", g[1])
        t.at("the error state", g[2])

    def p_def_7(self, t):
        e = MathTex(r"q = \begin{bmatrix} \mathbf e\,\sin(\varphi/2)\\ \cos(\varphi/2)\end{bmatrix},\qquad \|q\| = 1", font_size=62, color=AMBER).move_to([0, 0.7, 0])
        c = callout("Scalar part last", CYAN, 29)(8.0).move_to([0, -1.6, 0])
        self.show([])
        t.at("contains the axis", e)
        t.at("the last element", c)

    # -- 2 the attitude matrix -------------------------------------------------------------------------------
    def p_mat_1(self, t):
        e = MathTex(r"A(\mathbf e,\varphi) =", r"\cos\varphi", r"\,I -", r"\sin\varphi", r"\,[\mathbf e\times] + (1-", r"\cos\varphi", r")\,\mathbf e\,\mathbf e^T", font_size=54, color=INK).move_to([0, 0.5, 0])
        c = callout("Replace the full angle by half angles.", CYAN, 28)(9.0).move_to([0, -1.6, 0])
        f = MathTex(r"\mathbf v_B = A(q)\,\mathbf v_N", font_size=EQ, color=INK).move_to([0, 2.2, 0])
        self.show([f])
        t.at("the axis angle form", e)
        t.at("the cosine and the sine", *[e[i].animate.set_color(AMBER) for i in (1, 3, 5)])
        t.at("We now replace", c)

    def p_mat_2(self, t):
        g = self.ledger((-6.2, 6.4, -2.9, 2.3), eq(r"\cos\varphi = \cos^2(\varphi/2) - \sin^2(\varphi/2) = q_4^2 - \|" + QV + r"\|^2", size=46),
                        eq(r"\sin\varphi\;\mathbf e = 2\cos(\varphi/2)\,\sin(\varphi/2)\;\mathbf e = 2\,q_4\," + QV, size=46),
                        eq(r"(1-\cos\varphi)\;\mathbf e\,\mathbf e^T = 2\sin^2(\varphi/2)\;\mathbf e\,\mathbf e^T = 2\," + QV + QV + "^T", size=46), gap=0.8)
        self.show([g[0]])
        t.at("The sine of phi", g[1])
        t.at("products of quaternion elements", g[2])

    def p_mat_3(self, t):
        e = MathTex(r"A(q) =", r"\left(q_4^2 - \|" + QV + r"\|^2\right) I", r"\;-\; 2\,q_4\,[" + QV + r"\times]", r"\;+\; 2\," + QV + QV + r"^T", font_size=58, color=INK).move_to([0, 1.2, 0])
        w = [label(s, c, 23).next_to(m, DOWN, buff=0.4) for s, c, m in (("diagonal", C1, e[1]), ("antisymmetric", C2, e[2]), ("symmetric", C3, e[3]))]
        c = callout("Exercise D4: one element of this matrix, written out", AMBER, 28)(11.0).move_to([0, -2.0, 0])
        self.show([e[0]])
        t.at("The first is", e[1].set_color(C1), w[0])
        t.at("the second is", e[2].set_color(C2), w[1])
        t.at("the third is", e[3].set_color(C3), w[2])
        t.at("the first paper exercise", c)

    def p_mat_4(self, t):
        g = self.ledger((-5.8, 6.2, -2.8, 2.2), eq(r"[A(q)]_{ij} = \text{sum of products } q_k\,q_l", size=50, color=AMBER), bullet("No sine, cosine or square root", size=28), bullet("No special cases", size=28),
                        bullet("Constant execution time", size=28), gap=0.55)
        self.show([g[0]])
        t.at("No sine", g[1])
        t.at("no special cases", g[2])
        t.at("constant execution time", g[3])

    def p_mat_5(self, t):
        r = np.array([0.3, -0.5, 0.8])
        x = mul(mul(Q0, np.append(r, 0)), inv(Q0))
        assert np.allclose(x, np.append(mat(Q0) @ r, 0))
        tab = Table(["Task", "Computation"], [["One vector", r"$\begin{bmatrix}\mathbf r_B\\ 0\end{bmatrix} = q \otimes \begin{bmatrix}\mathbf r_N\\ 0\end{bmatrix} \otimes q^{*}$"], ["Many vectors", r"$A = A(q),\qquad \mathbf r_{B,k} = A\,\mathbf r_{N,k}$"]],
                    size=28, dy=1.35, width=12.0, colors={1: OKAY}).move_to([-6.0, 1.9, 0], aligned_edge=UP + LEFT)
        c = callout("Example: all stars of one image", CYAN, 28)(12.0).move_to([0, -2.4, 0])
        self.show([tab.head])
        t.at("without the matrix", tab.r[0])
        t.at("If many vectors", c)
        t.at("compute the matrix once", tab.r[1])

    def p_mat_6(self, t):
        A = mat(1.001 * Q0)
        assert np.isclose(np.linalg.norm(A @ [0, 0, 1]), 1.002001) and np.allclose(A, 1.001 ** 2 * mat(Q0))
        g = self.ledger((-6.0, 6.2, -2.9, 2.2), eq(r"A(k\,q) = k^2\,A(q)", size=54, color=AMBER), eq(r"\|q\| = 1.001 \;\rightarrow\; \|A\,\mathbf r\| = 1.002\,\|\mathbf r\|", size=46),
                        callout("The matrix is no longer orthogonal, and every number looks plausible.", ERR, 28), gap=0.7)
        self.show([])
        t.at("multiplied by a factor", g[0])
        t.at("A norm error", g[1])
        t.at("no longer orthogonal", g[2])

    def p_mat_7(self, t):
        e = MathTex(r"A(q) = \left(q_4^2 - \|" + QV + r"\|^2\right) I - 2\,q_4\,[" + QV + r"\times] + 2\," + QV + QV + r"^T", font_size=54, color=AMBER).move_to([0, 0.9, 0])
        c = callout(MathTex(r"A\,A^T = I \quad\text{only for}\quad \|q\| = 1", font_size=EQ, color=INK), CYAN)(8.6).move_to([0, -1.5, 0])
        self.show([])
        t.at("a quadratic function", e)
        t.at("it is orthogonal", c)

    # -- 3 two quaternions ------------------------------------------------------------------------------------
    def p_sign_1(self, t):
        assert np.allclose(mat(-Q0), mat(Q0))
        a, b = qcol(Q0, name="q", color=OKAY).move_to([-5.6, 0.7, 0]), qcol(-Q0, name="-q", color=ERR).move_to([-2.5, 0.7, 0])
        m = matrix(mat(Q0), EQS, name="A(q) = A(-q)", dx=1.2, dy=0.55).move_to([3.3, 0.7, 0])
        c = callout("Double cover of the rotation group", CYAN, 28)(13.2).move_to([0, -2.4, 0])
        self.show([a])
        t.at("when all four elements", b)
        t.at("the same attitude", m)
        t.at("the double cover", c)

    def p_sign_2(self, t):
        ph = ValueTracker(0)
        v = View(-60, 28).at((-4.6, -0.1), 1.45)
        sat = satellite(v, lambda: R3(ph.get_value() * D))
        p = Plot((-1.6, 6.75, -3.2, 2.7), (0, 720), (-1, 1), "Rotation about axis 3, deg", "Quaternion elements", [0, 180, 360, 540, 720], [-1, -0.5, 0, 0.5, 1])
        x = np.linspace(0, 720, 300)
        c3, c4 = p.line(x, np.sin(x * D / 2), C3, 3), p.line(x, np.cos(x * D / 2), AMBER, 3)
        t3, t4 = p.tag("q₃", 180, 0.93, C3, DOWN, 0.2, 24), p.tag("q₄", 330, -0.75, AMBER, LEFT, 0.6, 24)
        d3 = always_redraw(lambda: p.dots([ph.get_value()], [np.sin(ph.get_value() * D / 2)], C3, 0.1))
        d4 = always_redraw(lambda: p.dots([ph.get_value()], [np.cos(ph.get_value() * D / 2)], AMBER, 0.1))
        self.show([sat, p, c3, c4, t3, t4])
        self.add(d3, d4)
        t.at("Rotate the body", ph.animate.set_value(360), rt=5)
        t.at("changed their signs", p.line([360, 360.1], [-1, 1], INK, 3), para("360°: same attitude, opposite sign", 3.6, 22).move_to([-4.6, -2.6, 0]))
        t.at("The quaternion returns", ph.animate.set_value(720), rt=4)
        for m in (sat, d3, d4):
            m.clear_updaters()

    def p_sign_3(self, t):
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 360), (-1, 1), "Rotation about axis 3, deg", "Elements with the rule: scalar part ≥ 0", [0, 90, 180, 270, 360], [-1, -0.5, 0, 0.5, 1])
        x1, x2 = np.linspace(0, 180, 100), np.linspace(180, 360, 100)
        a = VGroup(p.line(x1, np.sin(x1 * D / 2), C3, 5), p.line(x2, -np.sin(x2 * D / 2), C3, 5), p.line(x1, np.cos(x1 * D / 2), AMBER, 5), p.line(x2, -np.cos(x2 * D / 2), AMBER, 5))
        j = VGroup(p.line([180, 180.1], [1, -1], ERR, 4), p.tag("jump", 180, -0.3, ERR, LEFT, 0.12, 24))
        led = self.ledger((1.9, 6.75, -3, 2.5), callout(MathTex(r"q_4 < 0:\ \text{use } -q", font_size=EQS, color=INK), CYAN, head="Common rule"), bullet("Useful for telemetry and comparison"),
                          bullet("Jump at a rotation of 180°", ERR, mark=ERR), gap=0.6)
        self.show([p])
        t.at("never negative", led[0], a)
        t.at("The rule is common", led[1])
        t.at("produces a jump", led[2], j)

    def p_sign_4(self, t):
        a, b = quat([0, 0, 1], 50), -quat([0, 0, 1], 60)
        s = np.linspace(0, 1, 201)
        n = [np.linalg.norm((1 - k) * a + k * b) for k in s]
        assert min(n) < 0.05
        n2 = [np.linalg.norm((1 - k) * a - k * b) for k in s]
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 1), (0, 1.1), "Position between the two samples", "Norm of the interpolated quaternion", [0, 0.25, 0.5, 0.75, 1], [0, 0.25, 0.5, 0.75, 1])
        led = self.ledger((1.9, 6.75, -3, 2.5), callout("The elements cancel. The normalised result is arbitrary.", ERR, head="Opposite signs"), callout("Interpolation works.", OKAY, head="Equal signs"),
                          bullet("Applies to interpolation, averaging and filtering"), gap=0.5)
        self.show([p])
        t.at("you interpolate linearly", p.line(s, n, ERR, 5))
        t.at("the elements almost cancel", led[0])
        t.at("Before any interpolation", led[2])
        t.at("compare the signs", led[1], p.line(s, n2, OKAY, 5))

    def p_sign_5(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"c = q_k \cdot q_{k+1}", size=50, cap="Scalar product of two neighbouring samples"), code("if dot(q[k], q[k+1]) < 0:\n    q[k+1] = -q[k+1]", 28, hi=(1,)),
                        callout("Continuous elements, unchanged attitude", OKAY, 28), gap=0.65)
        self.show([])
        t.at("the scalar product", g[0])
        t.at("If it is negative", g[1])
        t.at("The sequence is then", g[2])

    def p_sign_6(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"|q \cdot p| = \cos(\Delta\varphi/2)", size=54, color=AMBER, cap="Angle between two attitudes"),
                        eq(r"|q \cdot (-q)| = 1 \;\rightarrow\; \Delta\varphi = 0", size=46), callout("Comparison by element: difference of up to 1.9 for the same attitude", ERR, 28), gap=0.7)
        assert np.isclose(abs(Q0 @ CAM), np.cos(between(Q0, CAM) * D / 2))
        self.show([])
        t.at("The magnitude of the scalar", g[0])
        t.at("For the two quaternions", g[1])
        t.at("A comparison of the elements", g[2])

    def p_sign_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.0), eq(r"A(q) = A(-q)", size=60, color=AMBER), callout("Treat q and −q as equal.", CYAN, 28), callout("Check the sign before you use the elements as a continuous signal.", CYAN, 28), gap=0.5)
        self.show([])
        t.at("represent the same", g[0])
        t.at("must treat them", g[1])
        t.at("must not assume", g[2])

    # -- 4 extraction ------------------------------------------------------------------------------------------
    def p_ext_1(self, t):
        n = [node(s, 3.1, 0.95, at=(-4.9, y), size=25) for s, y in (("TRIAD solution", 1.6), ("Sensor alignment", 0.1))]
        a, q = node("A", 1.6, 1.3, CYAN, at=(-0.8, 0.85), size=32), node("q", 1.6, 1.3, AMBER, at=(3.4, 0.85), size=32)
        c = callout(MathTex(r"\text{The matrix contains all products } q_i\,q_j.", font_size=EQ, color=INK), CYAN)(12.4).move_to([0, -2.2, 0])
        self.show([a, link(a, q), q])
        t.at("a TRIAD solution", n[0], link(n[0], a))
        t.at("a sensor alignment", n[1], link(n[1], a))
        t.at("all information", c)

    def p_ext_2(self, t):
        m = matrix([[r"\bullet" if i == j else r"\circ" for j in range(3)] for i in range(3)], 56, name="A", dx=1.1, dy=0.85).move_to([-4.2, 0.2, 0])
        led = self.ledger((-0.6, 6.75, -3, 2.4), callout(MathTex(r"q_1^2,\ q_2^2,\ q_3^2,\ q_4^2", font_size=EQ, color=INK), AMBER, head="Diagonal: squares"),
                          callout(MathTex(r"q_i\,q_j \quad (i \neq j)", font_size=EQ, color=INK), CYAN, head="Beside the diagonal: products"), callout(MathTex(r"q_j = \frac{q_i\,q_j}{q_i}", font_size=EQ, color=INK), OKAY, head="Start with one element"), gap=0.4)
        self.show([m])
        t.at("the squares of the four", *[m.g.e[i][i].animate.set_color(AMBER) for i in range(3)], led[0])
        t.at("The elements beside", *[m.g.e[i][j].animate.set_color(CYAN) for i in range(3) for j in range(3) if i != j], led[1])
        t.at("One element is therefore", led[2])

    def p_ext_3(self, t):
        x = np.linspace(90, 180, 300)
        p = Plot((-6.75, 1.2, -3.2, 2.7), (90, 180), (0, 0.8), "Rotation angle, deg", "Scalar part = divisor of the shortcut", [90, 120, 150, 180], [0, 0.2, 0.4, 0.6, 0.8])
        led = self.ledger((1.9, 6.75, -3, 2.5), callout(MathTex(r"\text{always divide by } q_4", font_size=EQ, color=INK), ERR, head="Shortcut"), eq(r"\varphi = 180^\circ:\ q_4 = 0", color=ERR, size=EQS),
                          note("Near 180°: difference of nearly equal numbers, large relative error"), gap=0.6)
        self.show([p])
        t.at("A common shortcut", led[0], p.line(x, np.cos(x * D / 2), AMBER, 5))
        t.at("the scalar part is zero", led[1], p.dots([180], [0], ERR, 0.1))
        t.at("Near this angle", led[2])

    def p_ext_4(self, t):
        tab = Table(["", "Exact", "Shortcut"], [[f"$q_{i + 1}$", f"{a:.4f}".replace("-", "−"), f"{b:.4f}".replace("-", "−")] for i, (a, b) in enumerate(zip(QT, QS))] + [["norm", "1.0000", f"{np.linalg.norm(QS):.4f}"]],
                    size=27, dy=0.72, width=6.0, align="lrr").move_to([-6.6, 2.4, 0], aligned_edge=UP + LEFT)
        led = self.ledger((0.6, 6.75, -3, 2.4), eq(r"\varphi = 179.9^\circ", cap="Matrix rounded to six decimal places"), eq(r"\|q\| = 0.87", color=ERR, size=50), eq(r"126\ \mathrm{arcsec}", color=ERR, size=50, cap="Attitude error after normalisation"), gap=0.7)
        self.show([tab.head, led[0], *[r[0] for r in tab.r], *[r[1] for r in tab.r]])
        t.at("The computed quaternion", *[r[2] for r in tab.r], led[1])
        t.at("After normalisation", led[2])

    def p_ext_5(self, t):
        x = np.linspace(0, 360, 721)
        e = np.array([2, -1, 2]) / 3
        q = np.array([np.append(e * np.sin(a * D / 2), np.cos(a * D / 2)) for a in x])
        m = np.abs(q).max(axis=1)
        assert m.min() >= 0.5
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 360), (0, 1.05), "Rotation angle, deg", "Divisor", [0, 90, 180, 270, 360], [0, 0.25, 0.5, 0.75, 1])
        led = self.ledger((1.9, 6.75, -3, 2.5), eq(r"\sum q_i^2 = 1 \;\Rightarrow\; \max|q_i| \ge \tfrac12", size=EQS, color=AMBER), callout("Shortcut: 126 arcsec", ERR), callout("Largest element: 0.15 arcsec", OKAY), gap=0.6)
        self.show([p, p.line(x, np.abs(q[:, 3]), ERR, 3, dash=True), p.tag("scalar part", 205, 0.12, ERR, RIGHT, 0.3, 22)])
        t.at("the largest of the four", p.line(x, m, OKAY, 5), p.tag("largest element", 180, 0.67, OKAY, UP, 0.25, 22))
        t.at("The four squares", led[0], p.line([0, 360], [0.5, 0.5], GREYN, 3, dash=True))
        t.at("In our test", led[1], led[2])

    def p_ext_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 1.9), callout("1.  Largest element from its square", CYAN, 29), callout("2.  Other elements from the products", CYAN, 29), callout("3.  Overall sign by a rule or from the previous sample", AMBER, 29), gap=0.5)
        self.show([])
        t.at("the largest magnitude", g[0])
        t.at("derive the others", g[1])
        t.at("The overall sign", g[2])

    # -- 5 composition --------------------------------------------------------------------------------------------
    def p_prod_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"A(q \otimes p) = A(q)\,A(p)", size=60, color=AMBER, cap="Definition of the product in this course"), eq(r"q_{CN} = q_{CB} \otimes q_{BN}", size=50), callout("The first rotation stands on the right, as for matrices.", CYAN, 28), gap=0.7)
        self.show([])
        t.at("written with a circled", g[0])
        t.at("The first rotation", g[1], g[2])

    def p_prod_2(self, t):
        tab = Table(["Composition", "Multiplications", "Constraints to restore"], [["Quaternion product", "16", "1"], ["Matrix product", "27", "6"]], size=29, dy=1.0, width=12.4, colors={0: OKAY}).move_to([-6.2, 1.7, 0], aligned_edge=UP + LEFT)
        c = callout(MathTex(r"4 \times 4 = 16,\qquad 3 \times 3 \times 3 = 27", font_size=EQ, color=INK), CYAN)(12.4).move_to([0, -2.0, 0])
        self.show([tab.head])
        t.at("sixteen multiplications", tab.r[0])
        t.at("twenty-seven", tab.r[1], c)

    def p_prod_3(self, t):
        a, b, c = node("N", 1.6, 1.1, at=(-5.2, 1.2), sub="inertial", size=28), node("S", 1.6, 1.1, at=(0, 1.2), sub="sensor", size=28), node("B", 1.6, 1.1, at=(5.2, 1.2), sub="body", size=28)
        l1, l2 = link(a, b, "$q_{SN}$", AMBER, size=27), link(b, c, "$q_{BS}$", CYAN, size=27)
        w = [label("star tracker measurement", AMBER, 23).move_to([-2.6, 0.45, 0]), label("alignment", CYAN, 23).move_to([2.6, 0.45, 0])]
        e = MathTex(r"q_{BN} =", r"q_{BS}", r"\otimes", r"q_{SN}", font_size=64, color=INK).move_to([0, -1.7, 0])
        e[1].set_color(CYAN)
        e[3].set_color(AMBER)
        self.show([a, b, c])
        t.at("It delivers the attitude", l1, w[0])
        t.at("The alignment of", l2, w[1])
        t.at("The body attitude", e)

    def p_prod_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), callout("Product of Hamilton, 1844", AMBER, 28), eq(r"q \odot p = p \otimes q", size=60, color=AMBER, cap="Reversed order of the factors"), callout("The two formulas differ in a single place. Finding it is part of the lesson.", CYAN, 28), gap=0.7)
        self.show([])
        t.at("goes back to Hamilton", g[0])
        t.at("in a single place", g[2])
        t.at("the order of the factors", g[1])

    def p_prod_5(self, t):
        tab = Table(["Convention", "Mainly used in", "Scalar part"], [["Hamilton", "robotics: Eigen, ROS, Ceres", "first"], ["JPL", "aerospace", "last"]], size=28, dy=1.0, width=12.6).move_to([-6.3, 1.8, 0], aligned_edge=UP + LEFT)
        c = callout("Flight software and analysis tools can use different conventions.", ERR, 28)(12.6).move_to([0, -2.0, 0])
        self.show([tab.head])
        t.at("the Hamilton convention", tab.r[0])
        t.at("the other one", tab.r[1])
        t.at("A satellite project", c)

    def p_prod_6(self, t):
        v = View(-50, 24).at((-3.6, 0.2), 1.5)
        Rn = np.diag([1.0, -1, -1])                                               # axis 3 of the satellite points down
        los = lambda q: 1.75 * (mat(q) @ Rn)[2]                                                          # noqa: E731
        assert np.isclose(np.degrees(np.arccos(los(RIGHT_Q) @ los(WRONG_Q) / 1.75 ** 2)), BORE)
        sat = satellite(v, lambda: mat(YAW) @ Rn, 0.8, live=False)
        a = Vec3(v, lambda: los(RIGHT_Q), OKAY, r"\text{correct}", size=EQS, sw=6, live=False, loff=(0.55, 0.2, 0))
        b = Vec3(v, lambda: los(WRONG_Q), ERR, r"\text{reversed}", size=EQS, sw=6, live=False, loff=(-0.65, 0.2, 0))
        led = self.ledger((0.6, 6.75, -3, 2.4), Table(["Rotation", "Angle"], [["Satellite, yaw", "40°"], ["Camera, roll", "20°"]], size=27, dy=0.72, width=5.4),
                          eq(r"\Delta\varphi = 13.6^\circ", size=56, color=ERR, cap="Difference of the camera attitudes"), callout("Unit norm in both cases", AMBER), gap=0.6)
        self.show([sat, led[0]])
        t.at("With the correct order", a)
        t.at("with the reversed order", b)
        t.at("thirteen point six", led[1])
        t.at("Both quaternions have", led[2])

    def p_prod_7(self, t):
        g = self.ledger((-6.0, 6.2, -3.0, 2.3), label("Cases that do not reveal the error", ERR, 27, weight="BOLD"), bullet("Norm check", size=28, mark=ERR), bullet("One rotation is the identity", size=28, mark=ERR), bullet("Both rotations about the same axis", size=28, mark=ERR),
                        callout(MathTex(r"A(q \otimes p) = A(q)\,A(p) \quad\text{for two large rotations, different axes}", font_size=EQS, color=INK), OKAY, head="Test"), gap=0.45)
        self.show([g[0], g[1]])
        t.at("is the identity", g[2])
        t.at("have the same axis", g[3])
        t.at("A test must", g[4])

    def p_prod_8(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"q^{-1} = q^{*} = \begin{bmatrix} -" + QV + r"\\ q_4 \end{bmatrix}", size=54, color=AMBER, cap="Inverse of a unit quaternion"), eq(r"A(q^{-1}) = A(q)^T", size=50), eq(r"q_{NB} = q_{BN}^{-1}", size=50), gap=0.65)
        assert np.allclose(mat(inv(Q0)), mat(Q0).T)
        self.show([])
        t.at("the inverse is", g[0])
        t.at("the transpose", g[1])
        t.at("exchanges the two frames", g[2])

    def p_prod_9(self, t):
        g = self.ledger((-5.8, 5.8, -2.8, 2.1), label("Before you use a formula", CYAN, 28, weight="BOLD"), bullet("Position of the scalar part", size=29), bullet("Product definition", size=29), bullet("The two frames", size=29), bullet("Direction of the transformation", size=29), gap=0.5)
        self.show([g[0]])
        t.at("the position of", g[1])
        t.at("the product definition", g[2])
        t.at("the frames", g[3])
        t.at("the direction", g[4])

    # -- 6 attitude error --------------------------------------------------------------------------------------------
    def p_err_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\delta q = q \otimes q_c^{-1}", size=62, color=AMBER, cap="Current attitude, inverse of the commanded attitude"), eq(r"A(\delta q) = A(q)\,A(q_c)^T", size=48, cap="Commanded frame to body frame"),
                        callout(MathTex(r"q - q_c \ \text{ is not a rotation.}", font_size=EQ, color=INK), ERR), gap=0.6)
        assert np.allclose(mat(mul(Q0, inv(CAM))), mat(Q0) @ mat(CAM).T)
        self.show([])
        t.at("The error quaternion is", g[0])
        t.at("It describes", g[1])
        t.at("A difference of", g[2])

    def p_err_2(self, t):
        assert round(4e-4 / AS) == 83
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\delta\boldsymbol\varphi \approx 2\,\delta" + QV, size=56, color=AMBER, cap="Small error angles about the body axes"),
                        eq(r"\delta q_1 = 0.0002 \;\rightarrow\; 0.4\ \mathrm{mrad} = 83\ \mathrm{arcsec}", size=46, cap="Roll error"), callout("Exercise D5: the scalar part of a small error, to second order", CYAN, 28), gap=0.65)
        self.show([])
        t.at("twice the vector part", g[0])
        t.at("An error quaternion with", g[1])
        t.at("How far it deviates", g[2])

    def p_err_3(self, t):
        tab = Table(["Task", "Left factor", "Right factor (inverse)"], [["Control", "current attitude", "commanded attitude"], ["Estimation", "true attitude", "estimated attitude"]], size=28, dy=0.95, width=12.8).move_to([-6.4, 2.0, 0], aligned_edge=UP + LEFT)
        c = self.ledger((-6.4, 6.4, -3.0, -0.9), callout("Exchanged factors give the inverse error: every correction has the wrong sign.", ERR, 28))[0]
        self.show([tab.head, tab.r[0]])
        t.at("the true attitude", tab.r[1])
        t.at("If the two factors", c)

    def p_err_4(self, t):
        e = MathTex(r"\mathbf L = -", r"k_p\,\delta" + QV, r"\;-\;", r"k_d\,\boldsymbol\omega", font_size=66, color=INK).move_to([0, 1.7, 0])
        w = [label(s, c, 25).next_to(m, DOWN, buff=0.35) for s, c, m in (("attitude: spring", AMBER, e[1]), ("rate: damper", CYAN, e[3]))]
        w[0].shift([-0.4, 0, 0])
        w[1].shift([0.4, 0, 0])
        n = [node(s, 2.6, 0.95, c, at=(x, -1.7), size=24) for s, c, x in (("Error quaternion", INK, -5.2), ("Control law", CYAN, -1.2), ("Actuators", INK, 2.4), ("Spacecraft", INK, 5.4))]
        self.show([n[0], link(n[0], n[1]), n[1], link(n[1], n[2]), n[2], link(n[2], n[3]), n[3]])
        t.at("commands a torque", e[0])
        t.at("the vector part of", e[1].set_color(AMBER))
        t.at("a second gain", e[2], e[3].set_color(CYAN))
        t.at("The first term acts", w[0])
        t.at("the second one as", w[1])

    def p_err_5(self, t):
        c, k = np.array([-3.7, -0.3, 0]), 2.2
        P = lambda a, r=1.0: c + k * r * np.array([np.cos(a * D), np.sin(a * D), 0])                   # noqa: E731
        ci = Circle(radius=k, color=FAINT, stroke_width=3).move_to(c)
        a, b = arrow2(c, P(0), OKAY, 6), arrow2(c, P(30), INK, 6)
        ta, tb = label("command", OKAY, 24).next_to(P(0), RIGHT, buff=0.12), label("current", INK, 24).next_to(P(30), RIGHT, buff=0.12)
        s1 = CurvedArrow(P(28, 0.62), P(3, 0.62), color=OKAY, stroke_width=5, angle=-25 * D, tip_length=0.2)
        s2 = CurvedArrow(P(33, 0.45), P(-3, 0.45), color=ERR, stroke_width=5, angle=324 * D, tip_length=0.2)
        led = self.ledger((1.2, 6.75, -3, 2.4), callout(MathTex(r"\delta q_4 > 0", font_size=EQ, color=INK), OKAY, head="Short way"), callout(MathTex(r"\delta q_4 < 0", font_size=EQ, color=INK), ERR, head="Long way round"),
                          note("Same attitude error, different path"), gap=0.5)
        self.show([ci, a, b, ta, tb, s1, led[0]])
        t.at("If the scalar part", s2, led[1])
        t.at("The controller still", led[2])

    def p_err_6(self, t):
        a, b = axis_sim(350, False), axis_sim(350, True)
        ta, tb = [x[0][np.abs(x[1] - x[1][-1]) > 1][-1] for x in (a, b)]
        assert round(ta) == 154 and round(tb) == 39 and round(np.abs(a[2]).max(), 1) == 5.6 and abs(a[1][-1]) < 0.1 and abs(b[1][-1] - 360) < 0.1
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 200), (0, 380), "Time, s", "Rotation angle of the error, deg", [0, 50, 100, 150, 200], [0, 90, 180, 270, 360])
        k = slice(None, 10001, 40)
        led = self.ledger((1.9, 6.75, -3, 2.5), callout("−10° = +350°", CYAN, head="Initial error"), eq(r"5.6\,^\circ/\mathrm s", color=ERR, cap="Peak rate"), eq(r"154\ \mathrm s", color=ERR, cap="Settling time (1°)"), note("Short way: 39 s", OKAY), gap=0.45)
        self.show([p, led[0]])
        t.at("The satellite rotates", Create(p.line(a[0][k], a[1][k], ERR, 5)), rt=3)
        t.at("five point six", led[1])
        t.at("one hundred and fifty-four", led[2])
        t.at("thirty-nine", led[3], p.line(b[0][k], b[1][k], OKAY, 5))

    def p_err_7(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), callout("A pointing constraint can be violated, the wheels can saturate.", ERR, 28, head="Unwinding"),
                        eq(r"\mathbf L = -k_p\,\operatorname{sign}(\delta q_4)\,\delta" + QV + r" - k_d\,\boldsymbol\omega", size=54, color=AMBER, cap="Remedy"), callout("Feedback along the shorter rotation", OKAY, 28), gap=0.7)
        self.show([])
        t.at("known as unwinding", g[0])
        t.at("one factor in", g[1])
        t.at("The feedback then", g[2])

    def p_err_8(self, t):
        rng = np.random.default_rng(5)
        n = 160
        x = np.linspace(0, 1, n)
        y = 0.06 - 0.12 * x + rng.normal(size=n) * 0.012
        h, s = [1], 1
        for v in y[1:]:
            s = -1 if (s > 0 and v < -0.04) else (1 if (s < 0 and v > 0.04) else s)
            h.append(s)
        flips = int(np.sum(np.diff(np.sign(y)) != 0))
        assert flips > 5 and int(np.sum(np.diff(h) != 0)) == 1
        p = Plot((-6.75, 0.9, 0.0, 2.6), (0, 1), (-0.1, 0.1), "", "Scalar part with noise, near 180°", [], [-0.1, 0, 0.1], size=20)
        q = Plot((-6.75, 0.9, -3.2, -0.9), (0, 1), (-1.3, 1.3), "Time", "Sign used by the controller", [], [-1, 0, 1], size=20)
        st = lambda v: (np.repeat(x, 2)[1:], np.repeat(v, 2)[:-1])                                        # noqa: E731
        led = self.ledger((1.6, 6.75, -3, 2.5), callout("Noise switches the direction.", ERR, head="Sign function"), callout("Keep the previous sign until the scalar part has clearly crossed zero.", OKAY, head="Hysteresis"), gap=0.7)
        self.show([p, q, p.line(x, y, INK, 3)])
        t.at("can switch the sign", q.line(*st(np.sign(y)), ERR, 3), led[0])
        t.at("A hysteresis", q.line(*st(np.array(h, float)), OKAY, 5), led[1])

    def p_err_9(self, t):
        g = self.ledger((-5.8, 5.8, -2.5, 1.9), eq(r"\delta q = q \otimes q_c^{-1}", size=62, color=AMBER), callout("Same result for δq and −δq: control law and monitoring", CYAN, 28), gap=0.8)
        self.show([g[0]])
        t.at("must give the same", g[1])

    # -- 7 implementation ----------------------------------------------------------------------------------------------
    def p_impl_1(self, t):
        tab = Table(["Drift", "Correction", "Effort"], [["Quaternion: norm", "division by the norm", "1 square root, 4 divisions"], ["Matrix: orthogonality", "orthogonalisation", "complete matrix algorithm"]], size=26, dy=1.0, width=13.2, colors={0: OKAY}).move_to([-6.6, 1.8, 0], aligned_edge=UP + LEFT)
        e = MathTex(r"q \leftarrow \frac{q}{\|q\|}", font_size=54, color=AMBER).move_to([0, -2.1, 0])
        self.show([tab.head])
        t.at("The correction is", tab.r[0], e)
        t.at("a drifting matrix", tab.r[1])

    def p_impl_2(self, t):
        g = self.ledger((-6.0, 6.2, -3.0, 2.3), code("n = norm(q)\nif abs(n - 1) > LIMIT:\n    reject(q)\nelse:\n    q = q / n", 26, hi=(1, 2)), label("Causes of a large deviation", ERR, 26, weight="BOLD"), bullet("Corrupted data", mark=ERR), bullet("Missing update", mark=ERR), bullet("Wrong element order", mark=ERR), gap=0.35)
        self.show([])
        t.at("A large deviation", g[1])
        t.at("corrupted data", g[2])
        t.at("a missing update", g[3])
        t.at("a wrong element order", g[4])
        t.at("check the norm", g[0])

    def p_impl_3(self, t):
        rng = np.random.default_rng(1)
        X = rng.normal(size=(20000, 4))
        X /= np.linalg.norm(X, axis=1)[:, None]

        def err(Y):
            Y = Y / np.linalg.norm(Y, axis=1)[:, None]
            d = np.linalg.norm(X - Y, axis=1)                                                             # chord; rotation = 2 x arc on the unit sphere
            return 4 * np.arcsin(d / 2) / AS
        i16, f32 = err(np.round(X * 32767) / 32767), err(X.astype(np.float32).astype(float))
        assert round(i16.max()) == 12 and round(i16.mean()) == 6 and round(f32.max(), 2) == 0.02
        p = Plot((-6.75, 0.6, -3.2, 2.7), (0, 14), (0, 0.25), "Attitude error, arcsec", "Distribution of the rounding error, 16 bit", [0, 2, 4, 6, 8, 10, 12, 14], [0, 0.1, 0.2])
        hh, ed = np.histogram(i16, bins=28, range=(0, 14), density=True)
        bars = VGroup()
        for h, x0, x1 in zip(hh, ed, ed[1:]):
            if h > 0:
                a, b = p.at(x0, 0), p.at(x1, h)
                bars.add(Rectangle(width=(b - a)[0] * 0.92, height=(b - a)[1], stroke_width=0, fill_color=AMBER, fill_opacity=1).move_to((a + b) / 2))
        tab = Table(["Format", "Mean", "Maximum"], [["int16", "6″", "12″"], ["float32", "0.006″", "0.02″"]], size=26, dy=0.78, width=5.4, colors={0: AMBER}).move_to([1.3, 2.3, 0], aligned_edge=UP + LEFT)
        c = callout("The format is part of the pointing budget.", ERR, 27)(5.45).move_to([1.3, -1.3, 0], aligned_edge=LEFT)
        self.show([p, tab.head])
        t.at("sixteen bit integer", bars, tab.r[0])
        t.at("In single precision", tab.r[1])
        t.at("For a precise payload", c)

    def _lerp(self, step):
        s = np.linspace(0, 1, 201)
        a, b = quat([0, 0, 1], 0), quat([0, 0, 1], step)
        return s, np.array([2 * np.arctan2(*((1 - k) * a + k * b)[[2, 3]]) / D - k * step for k in s])

    def p_impl_4(self, t):
        s, e60 = self._lerp(60)
        _, e10 = self._lerp(10)
        assert round(np.abs(e60).max(), 2) == 0.27 and np.abs(e10).max() * 3600 < 5
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 1), (-0.3, 0.3), "Position between the samples", "Error of the linear interpolation, deg", [0, 0.25, 0.5, 0.75, 1], [-0.3, -0.15, 0, 0.15, 0.3])
        tab = Table(["Step", "Maximum error"], [["10°", "4.4 arcsec"], ["60°", "0.27°"]], size=27, dy=0.8, width=4.9).move_to([1.8, 2.2, 0], aligned_edge=UP + LEFT)
        assert round(np.abs(e10).max() * 3600, 1) == 4.4
        self.show([p, tab.head])
        t.at("ten degrees apart", p.line(s, e10, OKAY, 5), tab.r[0])
        t.at("sixty degrees apart", p.line(s, e60, ERR, 5), tab.r[1])

    def p_impl_5(self, t):
        a, b = quat([1, 2, 0], 30), quat([1, 0, 2], 80)
        d = mul(b, inv(a))
        ph = 2 * np.arctan2(np.linalg.norm(d[:3]), d[3])
        f = lambda s: mul(quat(d[:3], s * ph / D), a)                                                    # noqa: E731
        assert np.allclose(f(1), b) and np.isclose(between(f(0.3), a), 0.3 * ph / D)
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\delta q = q_2 \otimes q_1^{-1} = q(\mathbf e,\ \varphi)", size=48, cap="1.  Relative rotation"), eq(r"q(\mathbf e,\ s\,\varphi),\quad 0 \le s \le 1", size=48, cap="2.  Scaled angle"),
                        eq(r"q(s) = q(\mathbf e,\ s\,\varphi) \otimes q_1", size=48, color=AMBER, cap="3.  Product with the first sample"), gap=0.6)
        self.show([])
        t.at("Compute the relative", g[0])
        t.at("scale its angle", g[1])
        t.at("multiply it with", g[2])
        t.at("spherical linear", label("Spherical linear interpolation (SLERP)", CYAN, 26).move_to([3.4, -2.6, 0]))

    def p_impl_6(self, t):
        tab = Table(["Item", "Example"], [["Order of the elements", "vector part, then scalar part"], ["Frames", "from J2000 to body"], ["Direction", r"$\mathbf r_B = A(q)\,\mathbf r_N$"], ["Sign rule", r"$q_4 \ge 0$"],
                    ["Numerical example", "rotation of 30° about axis 1, one test vector"]], size=26, dy=0.85, width=13.0, colors={4: AMBER}).move_to([-6.5, 2.4, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("the order of", tab.r[0])
        t.at("the two frames", tab.r[1])
        t.at("the direction of", tab.r[2])
        t.at("the sign rule", tab.r[3])
        t.at("one numerical example", tab.r[4])

    def p_impl_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.8, 2.0), callout("Check the norm, then normalise.", CYAN, 28), callout("Number format from the pointing budget", CYAN, 28), callout("Compare signs before interpolation.", CYAN, 28), callout("Convention with a numerical example", AMBER, 28), gap=0.4)
        self.show([g[0]])
        t.at("Choose the number", g[1])
        t.at("compare signs", g[2])
        t.at("document the convention", g[3])

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.sum = self.ledger((-6.75, 6.75, -3.2, 2.5), eq(r"q = \begin{bmatrix} \mathbf e\,\sin(\varphi/2)\\ \cos(\varphi/2)\end{bmatrix},\qquad A(q) = \left(q_4^2 - \|" + QV + r"\|^2\right) I - 2\,q_4\,[" + QV + r"\times] + 2\," + QV + QV + r"^T", size=36, cap="Definition and matrix"),
                               eq(r"A(-q) = A(q),\qquad \text{extraction: start with } \max |q_i|", size=36, cap="Sign"), eq(r"A(q \otimes p) = A(q)\,A(p),\qquad q \odot p = p \otimes q", size=36, cap="Product"),
                               eq(r"\delta q = q \otimes q_c^{-1},\qquad \mathbf L = -k_p\,\operatorname{sign}(\delta q_4)\,\delta" + QV + r" - k_d\,\boldsymbol\omega", size=36, color=AMBER, cap="Error and control"), gap=0.5)
        self.show([])
        t.at("A unit quaternion", self.sum[0])

    def p_recap_2(self, t):
        t.do(self.sum[1])

    def p_recap_3(self, t):
        t.at("the product has", self.sum[2])
        t.at("The attitude error", self.sum[3])

    def p_recap_4(self, t):
        g = self.ledger((-5.8, 6.2, -2.7, 2.2), label("Work in the lesson", CYAN, 29, weight="BOLD"), bullet("Conversions, product, inverse and attitude error", size=28), bullet("Automatic tests: 180° and both signs", size=28), bullet("Derivation D4: one element of A(q)", size=28), bullet("Derivation D5: the scalar part of a small error", size=28), gap=0.5)
        self.show([g[0]])
        t.at("the conversions", g[1])
        t.at("The automatic tests", g[2])
        t.at("one element of", g[3])
        t.at("the scalar part of", g[4])

    def p_recap_5(self, t):
        g = self.ledger((-5.8, 5.8, -2.2, 1.8), label("Next lecture", CYAN, 27, weight="BOLD"), note("1.4  Attitude kinematics and integration", size=36), bullet("From body rates to the quaternion", size=28), bullet("Numerical integration", size=28), gap=0.5)
        self.show([g[0], g[1]])
        t.at("It connects", g[2])
        t.at("how the equation", g[3])
