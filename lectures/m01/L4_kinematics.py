"""m01.L4 Attitude kinematics and integration: the pictures (script: L4_kinematics.script.md)."""

from functools import lru_cache

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
AS = D / 3600
W = r"\boldsymbol\omega"


def quat(v):
    """Quaternion of a rotation vector v (rad)."""
    a = np.linalg.norm(v)
    return np.append(np.array(v) / a * np.sin(a / 2), np.cos(a / 2)) if a > 0 else np.array([0, 0, 0, 1.0])


def mul(q, p):                                                                              # M&C Eq. (2.82a)
    return np.append(q[3] * p[:3] + p[3] * q[:3] - np.cross(q[:3], p[:3]), q[3] * p[3] - q[:3] @ p[:3])


def mat(q):                                                                                 # M&C Eq. (2.125), first form
    v, s = q[:3], q[3]
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return (s * s - v @ v) * np.eye(3) - 2 * s * K + 2 * np.outer(v, v)


def diff(q, p):
    """Rotation from p to q as a vector, rad."""
    d = mul(q / np.linalg.norm(q), np.append(-p[:3], p[3]))
    d = d * np.sign(d[3])
    a = 2 * np.arctan2(np.linalg.norm(d[:3]), d[3])
    return 2 * d[:3] if a < 1e-6 else d[:3] / np.linalg.norm(d[:3]) * a


def rate(t):
    """The manoeuvre of section 5, rad/s."""
    a = 2 * np.pi * t / 60
    return np.array([1 - np.cos(a), 0.3 * np.sin(a), 0.2]) * D


def step(kind, q, t, h):
    f = lambda t, q: 0.5 * mul(np.append(rate(t), 0), q)                                            # noqa: E731
    if kind == "euler":
        return q + h * f(t, q)
    if kind == "start":
        return mul(quat(rate(t) * h), q)
    if kind == "middle":
        return mul(quat(rate(t + h / 2) * h), q)
    k1 = f(t, q)
    k2 = f(t + h / 2, q + h / 2 * k1)
    k3 = f(t + h / 2, q + h / 2 * k2)
    k4 = f(t + h, q + h * k3)
    return q + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


@lru_cache(None)
def manoeuvre(kind, h, every=1):
    """Attitudes every ``every`` steps over 60 s."""
    q, out = np.array([0, 0, 0, 1.0]), [np.array([0, 0, 0, 1.0])]
    for k in range(int(round(60 / h))):
        q = step(kind, q, k * h, h)
        if (k + 1) % every == 0:
            out.append(q)
    return np.array(out)


REF = manoeuvre("rk4", 0.02, 50)                                                             # one attitude per second
ERR1 = {k: np.array([np.linalg.norm(diff(a, b)) / AS for a, b in zip(manoeuvre(k, 1.0), REF)]) for k in ("euler", "start", "middle", "rk4")}
assert round(ERR1["euler"][-1]) == 363 and abs(ERR1["start"][-1] - 363) < 1 and round(ERR1["middle"][-1], 1) == 1.2 and 0.0009 < ERR1["rk4"][-1] < 0.0016
assert round(np.linalg.norm(manoeuvre("euler", 1.0)[-1]) - 1, 4) == 0.0036 and round(2 * np.degrees(np.arccos(REF[-1][3]))) == 61
assert round(550e3 * np.tan(D / 6), -2) == 1600
CONE, FREQ = 0.01 * D, 10.0                                                                  # section 6
DRIFT = np.degrees(2 * np.pi * FREQ * (1 - np.cos(CONE))) * 3600                              # deg/h
assert round(DRIFT, 1) == 0.2 and round(DRIFT * (1 - np.sinc(2 * FREQ / 100)), 3) == 0.013


class Lecture(ProLecture):

    # -- introduction ---------------------------------------------------------------------------------
    def p_open_1(self, t):
        v = View(-30, 20).at((3.6, -0.2), 1.8)
        head = VGroup(label("Module 1   Attitude representations   |   Lecture 4", CYAN, 25), para("Attitude kinematics and integration", 7.2, 44, weight="BOLD")
                      ).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.6, 0], aligned_edge=LEFT)
        rows = [bullet(s)(6.4) for s in ("Angular velocity to change of attitude", "No forces, no torques", "Valid for every rotating body")]
        VGroup(*rows).arrange(DOWN, buff=0.24, aligned_edge=LEFT).next_to(head, DOWN, buff=0.6, aligned_edge=LEFT)
        w = Vec3(v, lambda: np.array([0.5, 0.35, 1.45]), AMBER, W, size=EQ, sw=6, live=False)
        self.show([head, satellite(v, lambda: mat(quat([0.3, 0.2, 0.5])), live=False)])
        t.at("the angular velocity", rows[0], w)
        t.at("no forces or torques", rows[1])
        t.at("every rotating body", rows[2])

    def p_open_2(self, t):
        ya, yb = 1.6, -1.2
        a = [node(s, 2.9, 1.0, c, at=(x, ya), size=24) for s, c, x in (("Gyro", FAINT, -5.0), ("Propagation", AMBER, -0.6), ("Attitude filter", FAINT, 4.4))]
        s = node("Star tracker", 2.9, 0.8, at=(4.4, 0.35), size=24)
        b = [node(s_, 2.9, 1.0, c, at=(x, yb), size=24) for s_, c, x in (("Dynamics", FAINT, -5.0), ("Propagation", AMBER, -0.6), ("Simulated sensors", FAINT, 4.4))]
        la, lb = label("On board", CYAN, 23, weight="BOLD").move_to([-5.75, 2.45, 0]), label("Simulation", CYAN, 23, weight="BOLD").move_to([-5.65, -0.4, 0])
        c = callout("An error affects the flight software and the tool that verifies it.", ERR, 27)(13.0).move_to([0, -2.65, 0])
        self.show([])
        t.at("On board", la, a[0], link(a[0], a[1], "$" + W + "$"), a[1], link(a[1], a[2], "$q$"), a[2])
        t.at("star tracker measurements", s, link(s, a[2]))
        t.at("On the ground", lb, b[0], link(b[0], b[1], "$" + W + "$"), b[1], link(b[1], b[2], "$q$"), b[2])
        t.at("An error in its", c)

    def p_open_3(self, t):
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 12), (0, 12), "Time without star tracker, min", "Attitude error, arcmin", [0, 2, 4, 6, 8, 10, 12], [0, 3, 6, 9, 12])
        led = self.ledger((1.8, 6.75, -3, 2.5), eq(r"b = 1\,^\circ/\mathrm h", cap="Gyro bias"), eq(r"b\,t = 10\ \mathrm{arcmin}", color=ERR, cap="After 10 min"), eq(r"1.6\ \mathrm{km}", color=ERR, cap="On the ground, h = 550 km"),
                          callout("The integration should add nothing of similar size.", CYAN), gap=0.45)
        self.show([p])
        t.at("an uncorrected bias", led[0])
        t.at("ten arc minutes", Create(p.line([0, 12], [0, 12], AMBER, 5)), p.dots([10], [10], ERR, 0.1), led[1])
        t.at("one point six kilometres", led[2])
        t.at("The integration algorithm", led[3])

    def p_open_4(self, t):
        L, R = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("From lectures 1.1 to 1.3", CYAN, 27, weight="BOLD"), bullet("Small angle form of the matrix"), bullet("Quaternion product"), bullet("Newest rotation on the left"))
        b = self.ledger((R[0], R[1], -2.6, 1.9), label("Module 2", CYAN, 27, weight="BOLD"), bullet("Dynamics: torques change the angular velocity"))
        self.show([a[0]])
        t.at("the small angle form", a[1])
        t.at("the quaternion product", a[2])
        t.at("the newest rotation", a[3])
        t.at("The dynamics", *b)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We define", "the kinematic equation of the matrix", "that of the quaternion", "a constant rate", "numerical integration", "the effect of vibrations", "the verification"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.7, 2.2), label("Objectives", CYAN, 28, weight="BOLD"), bullet("Derive the quaternion kinematic equation", size=28), bullet("Propagate an attitude with gyro data", size=28),
                        bullet("Choose method and step size from an error requirement", size=28), bullet("Test the implementation independently", size=28), gap=0.5)
        self.show([g[0]])
        t.at("derive the quaternion", g[1])
        t.at("propagate an attitude", g[2])
        t.at("choose an integration", g[3])
        t.at("test the implementation", g[4])

    # -- 1 angular velocity ------------------------------------------------------------------------------
    def p_rate_1(self, t):
        v = View(-35, 22).at((-3.7, -0.6), 1.9)
        w = unit(np.array([0.35, 0.25, 1.0]))
        th = ValueTracker(0)
        sat = satellite(v, lambda: mat(quat(w * th.get_value())), 0.85)
        ax = Vec3(v, lambda: 1.6 * w, AMBER, W, size=EQ, sw=6, live=False)
        led = self.ledger((0.9, 6.75, -3, 2.4), callout("Instantaneous rotation axis", AMBER, 27, head="Direction"), callout("Rotation rate, rad/s", AMBER, 27, head="Magnitude"),
                          eq(W + r" = \lim_{\Delta t \to 0} \frac{\Delta\boldsymbol\varphi}{\Delta t}", size=46), gap=0.5)
        self.show([sat, ax])
        t.at("Its direction", th.animate.set_value(1.6), led[0], rt=2.5)
        t.at("its magnitude", led[1])
        t.at("the limit of", led[2])
        sat.clear_updaters()

    def p_rate_2(self, t):
        g = self.ledger((-6.0, 6.2, -3.0, 2.3), eq(W + r" = " + W + r"_{BN}^{\,B}", size=60, color=AMBER, cap="Body relative to the inertial frame, in body components"),
                        eq(W + r"_{NB} = -" + W + r"_{BN}", size=46, cap="Frames exchanged"), eq(r"\dot A = -[" + W + r"^{B}\times]\,A = -A\,[" + W + r"^{N}\times]", size=46, cap="Components in B or in N"), gap=0.65)
        self.show([])
        t.at("In this course omega", g[0])
        t.at("If the two frames", g[1])
        t.at("If the components", g[2])

    def p_rate_3(self, t):
        tab = Table(["Gyro type", "Output", "Meaning"], [["Rate gyro", r"$" + W + r"(t_k)$", "rate at one instant"], ["Rate integrating gyro", r"$\int_{t_{k-1}}^{t_k} " + W + r"\,dt$", "angle since the last sample"]], size=27, dy=1.25, width=13.0
                    ).move_to([-6.5, 1.9, 0], aligned_edge=UP + LEFT)
        c = callout("Strapdown: mounted rigidly, output in body components", CYAN, 27)(13.0).move_to([0, -2.4, 0])
        self.show([tab.head])
        t.at("mounted rigidly", c)
        t.at("A rate gyro reports", tab.r[0])
        t.at("A rate integrating", tab.r[1])

    def p_rate_4(self, t):
        e = MathTex(W + r"_m =", W, r"+\,\boldsymbol\beta", r"+\,\boldsymbol\eta_v", font_size=66, color=INK).move_to([0, 1.5, 0])
        w = [label(s, c, 24).next_to(m, DOWN, buff=0.4) for s, c, m in (("true rate", OKAY, e[1]), ("bias", ERR, e[2]), ("noise", ERR, e[3]))]
        w[0].shift([-0.5, 0, 0])
        w[2].shift([0.4, 0, 0])
        e2 = MathTex(W + r"_m = (I + S)\," + W + r" + \boldsymbol\beta + \boldsymbol\eta_v", font_size=46, color=INK).move_to([0, -0.7, 0])
        c = callout("Module 6: estimation of the errors. Here: corrected rates.", CYAN, 27)(12.0).move_to([0, -2.4, 0])
        self.show([e[0], e[1].set_color(OKAY), w[0]])
        t.at("a slowly varying bias", e[2].set_color(ERR), w[1])
        t.at("white noise", e[3].set_color(ERR), w[2])
        t.at("scale factor errors", e2)
        t.at("The estimation of", c)

    def p_rate_5(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(W + r"_{HF} = " + W + r"_{HG} + A_{HG}\," + W + r"_{GF}", size=52, cap="Successive frames, components in H"),
                        eq(W + r"_{BO} = " + W + r"_{BN} - A_{BO}\," + W + r"_{ON}", size=52, color=AMBER, cap="Rate relative to the orbit frame"), callout("Gyro rate minus the transformed orbital rate", CYAN, 27), gap=0.75)
        self.show([g[0]])
        t.at("A controller that points", g[1])
        t.at("It subtracts", g[2])

    def p_rate_6(self, t):
        L, R = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -3, 2.2), label("Fixed axis", OKAY, 28, weight="BOLD"), eq(r"\varphi = \int \omega\,dt", size=50), note("Correct"), gap=0.6)
        b = self.ledger((R[0], R[1], -3, 2.2), label("Variable axis", ERR, 28, weight="BOLD"), eq(r"\int " + W + r"\,dt", size=50), callout("No geometric meaning: finite rotations do not commute.", ERR, 27), gap=0.6)
        self.show([])
        t.at("one fixed axis", *a)
        t.at("If the axis changes", b[0], b[1])
        t.at("finite rotations", b[2])

    def p_rate_7(self, t):
        e = MathTex(W + r" = " + W + r"_{BN}^{\,B}", font_size=80, color=AMBER).move_to([0, 0.9, 0])
        c = callout("Body relative to inertial frame, in body components", CYAN, 28)(10.0).move_to([0, -1.3, 0])
        self.show([])
        t.at("In this course", e)
        t.at("in body components", c)

    # -- 2 matrix ---------------------------------------------------------------------------------------------
    def p_mat_1(self, t):
        a, b, c = node("N", 1.5, 1.1, at=(-5.2, 1.5), size=28), node("B(t)", 2.0, 1.1, at=(-0.4, 1.5), size=28), node("B(t + Δt)", 2.5, 1.1, at=(5.2, 1.5), size=28)
        l1, l2 = link(a, b, "$A(t)$", CYAN, size=27), link(b, c, r"$\delta A$", AMBER, size=27)
        e = MathTex(r"A(t+\Delta t) =", r"\delta A", r"\,A(t)", font_size=62, color=INK).move_to([0, -1.0, 0])
        e2 = MathTex(r"\Delta\boldsymbol\varphi = " + W + r"\,\Delta t", font_size=46, color=AMBER).move_to([2.2, 0.35, 0])
        self.show([a, l1, b])
        t.at("rotates by a small angle", l2, c)
        t.at("omega multiplied", e2)
        t.at("The attitude at the end", e[0], e[1].set_color(AMBER), e[2].set_color(CYAN))

    def p_mat_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), bullet("Latest rotation in the sequence", size=29), bullet("Components in the body frame", size=29), eq(r"\delta A \approx I - [\Delta\boldsymbol\varphi\times] = I - [" + W + r"\times]\,\Delta t", size=54, color=AMBER, cap="Small angle form"), gap=0.6)
        self.show([])
        t.at("It is the latest", g[0])
        t.at("its components are given", g[1])
        t.at("we know its approximation", g[2])

    def p_mat_3(self, t):
        g = self.ledger((-6.2, 6.4, -3.0, 2.3), eq(r"A(t+\Delta t) \approx \left(I - [" + W + r"\times]\,\Delta t\right) A(t)", size=46), eq(r"\frac{A(t+\Delta t) - A(t)}{\Delta t} \approx -[" + W + r"\times]\,A(t)", size=46),
                        eq(r"\dot A = -[" + W + r"\times]\,A", size=62, color=AMBER, cap="Limit"), gap=0.6)
        self.show([g[0]])
        t.at("subtract the initial", g[1])
        t.at("The derivative of", g[2])

    def p_mat_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\frac{d}{dt}\left(A\,A^T\right) = -[" + W + r"\times] + [" + W + r"\times] = 0", size=48, cap="Exact solution"), callout("Nine elements, orthogonality only approximate, errors accumulate", ERR, 28, head="Numerical integration"), gap=0.9)
        self.show([])
        t.at("it preserves orthogonality", g[0])
        t.at("A numerical integration", g[1])

    def p_mat_5(self, t):
        a = 40 * D
        v = View(-90, 90).at((-4.3, -1.6), 2.6)
        b = frame3(v, lambda: np.eye(3), [r"\mathbf b_1", r"\mathbf b_2", None], [C1, C2, C3], 1.1, sw=SW, size=EQS, live=False)
        th = ValueTracker(0)
        r = Vec3(v, lambda: 1.15 * np.array([np.cos(70 * D - th.get_value()), np.sin(70 * D - th.get_value()), 0]), GREYN, r"\mathbf r", size=EQ, sw=6)
        cap = label("Seen from the body, rotation about axis 3", size=22).move_to([CX0, 2.45, 0], aligned_edge=LEFT)
        led = self.ledger((0.7, 6.75, -3, 2.3), eq(r"\dot{\mathbf r}_B = -" + W + r" \times \mathbf r_B", size=50, color=AMBER, cap="Fixed inertial direction"), callout("Passive: minus sign (this course)", OKAY, 27), callout("Active: plus sign or exchanged factors", ERR, 27), gap=0.6)
        self.show([b[0], b[1], r, cap, led[1]])
        t.at("rotates in the opposite sense", th.animate.set_value(a), led[0], rt=3)
        t.at("with the active", led[2])
        r.clear_updaters()

    def p_mat_6(self, t):
        e = MathTex(r"\dot A = -[" + W + r"\times]\,A", font_size=80, color=AMBER).move_to([0, 0.8, 0])
        c = callout("Confirm sign and position with a known rotation.", CYAN, 28)(10.0).move_to([0, -1.4, 0])
        self.show([e])
        t.at("a test with", c)

    # -- 3 quaternion ---------------------------------------------------------------------------------------------
    def p_quat_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\delta q = \begin{bmatrix} \mathbf e\,\sin(\Delta\varphi/2)\\ \cos(\Delta\varphi/2)\end{bmatrix} \approx \begin{bmatrix}\tfrac12\," + W + r"\,\Delta t\\ 1\end{bmatrix}", size=56, color=AMBER, cap="Small rotation as a quaternion"),
                        bullet("Vector part: half of the angle vector", size=28), bullet("Scalar part: one, up to second order", size=28), gap=0.7)
        self.show([])
        t.at("The small rotation is", g[0])
        t.at("Its vector part", g[1])
        t.at("its scalar part", g[2])

    def p_quat_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"q(t+\Delta t) = \delta q \otimes q(t)", size=48), eq(r"\frac{q(t+\Delta t) - q(t)}{\Delta t} \approx \begin{bmatrix}\tfrac12\," + W + r"\\ 0\end{bmatrix} \otimes q(t)", size=48),
                        eq(r"\dot q = \tfrac12 \begin{bmatrix}" + W + r"\\ 0\end{bmatrix} \otimes q", size=60, color=AMBER, cap="Limit"), gap=0.45)
        self.show([g[0]])
        t.at("subtract the initial", g[1])
        t.at("one half of the product", g[2])

    def p_quat_3(self, t):
        q0, h = np.array([0, 0, 0, 1.0]), 1e-7
        w = np.array([1, 0, 0]) * D
        assert np.allclose((mul(quat(w * h), q0) - q0) / h, [0.00873, 0, 0, 0], atol=1e-5) and round(np.sin(D / 2), 4) == 0.0087
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"q = (0,\ 0,\ 0,\ 1),\qquad " + W + r" = (1,\ 0,\ 0)\,^\circ/\mathrm s", size=46, cap="Identity attitude, rate about axis 1"),
                        eq(r"\dot q = (0.0087,\ 0,\ 0,\ 0)\ \mathrm s^{-1}", size=50, color=AMBER), eq(r"q_1(1\,\mathrm s) \approx 0.0087 = \tfrac12 \cdot 1^\circ", size=46), gap=0.75)
        self.show([])
        t.at("At the identity", g[0])
        t.at("the derivative of", g[1])
        t.at("After one second", g[2])

    def p_quat_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\dot q = \tfrac12\,\Omega(" + W + r")\,q", size=54, cap="Linear in the quaternion"), eq(r"\dot q = \tfrac12\,\Xi(q)\," + W, size=54, cap="Linear in the rate"),
                        callout("Ξ(q): a matrix with 4 rows and 3 columns (exercise). Last row: derivation D6", CYAN, 26), gap=0.75)
        self.show([])
        t.at("linear in the quaternion", g[0])
        t.at("linear in the rate", g[1])
        t.at("You write this", g[2])

    def p_quat_5(self, t):
        tab = Table(["", "Euler angles", "Quaternion"], [["Functions", "sine, cosine", "products only"], ["Singularity", "gimbal lock", "none"], ["Constraint", "none", "unit norm"]], size=28, dy=0.95, width=12.4, colors={1: AMBER}).move_to([-6.2, 1.9, 0], aligned_edge=UP + LEFT)
        c = callout("Simulations integrate the quaternion.", OKAY, 28)(12.4).move_to([0, -2.4, 0])
        self.show([tab.head, tab.r[2]])
        t.at("trigonometric functions", tab.r[0])
        t.at("gimbal lock", tab.r[1])
        t.at("the main reason", c)

    def p_quat_6(self, t):
        c, k = np.array([-3.7, -0.4, 0]), 2.2
        P = lambda a, r=1.0: c + k * r * np.array([np.cos(a * D), np.sin(a * D), 0])                   # noqa: E731
        ci = Circle(radius=k, color=FAINT, stroke_width=4).move_to(c)
        q = VGroup(arrow2(c, P(35), INK, 5), MathTex("q", font_size=EQ, color=INK).move_to(P(48, 0.55)))
        tan = np.array([-np.sin(35 * D), np.cos(35 * D), 0])
        d = VGroup(arrow2(P(35), P(35) + 1.5 * tan, AMBER, 6), MathTex(r"\dot q\,\Delta t", font_size=EQ, color=AMBER).next_to(P(35) + 1.0 * tan, RIGHT, buff=0.2))
        end = P(35) + 1.5 * tan
        true = c + k * (end - c) / np.linalg.norm(end - c)
        gap = VGroup(Line(end, true, color=ERR, stroke_width=5), label("norm error", ERR, 23).next_to(end, UP, buff=0.15))
        led = self.ledger((0.9, 6.75, -3, 2.4), eq(r"q^T \dot q = 0", size=54, cap="Derivative perpendicular to q"), eq(r"\|q(t)\| = 1", size=50, cap="Exact solution"), callout("Finite step along the tangent: the norm indicates the quality of the integration.", ERR), gap=0.6)
        self.show([ci, q])
        t.at("always perpendicular", led[0], d[0], d[1])
        t.at("The exact solution", led[1])
        t.at("A numerical solution", gap, led[2])

    def p_quat_7(self, t):
        ph = ValueTracker(0)
        v = View(-60, 28).at((-4.6, 0.0), 1.35)
        sat = satellite(v, lambda: R3(ph.get_value() * D))
        c, k = np.array([0.2, 0.0, 0]), 1.5
        ci = Circle(radius=k, color=FAINT, stroke_width=4).move_to(c)
        ar = always_redraw(lambda: arrow2(c, c + k * np.array([np.cos(ph.get_value() * D / 2), np.sin(ph.get_value() * D / 2), 0]), AMBER, 6))
        la, lb = label("Body: angle φ", INK, 23).move_to([-4.6, -2.2, 0]), label("Quaternion: angle φ/2", AMBER, 23).move_to([0.2, -2.2, 0])
        led = self.ledger((2.9, 6.75, -3, 2.4), eq(r"\dot q = \tfrac12 (\ldots)", color=AMBER), callout("Factor ½ missing: the simulated satellite rotates twice as fast.", ERR), gap=0.9)
        self.show([sat, ci, la, lb])
        self.add(ar)
        t.at("for a rotation about", ph.animate.set_value(180), led[0], rt=5)
        t.at("A missing factor", led[1])
        for m in (sat, ar):
            m.clear_updaters()

    def p_quat_8(self, t):
        e = MathTex(r"\dot q = \tfrac12 \begin{bmatrix}" + W + r"\\ 0\end{bmatrix} \otimes q", font_size=76, color=AMBER).move_to([0, 0.8, 0])
        c = callout("No singular point, constant norm", CYAN, 28)(8.5).move_to([0, -1.5, 0])
        self.show([e])
        t.at("no singular point", c)

    # -- 4 constant rate ---------------------------------------------------------------------------------------------
    def p_const_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.3), eq(r"\mathbf e = \frac{" + W + r"}{\|" + W + r"\|},\qquad \Delta\varphi = \|" + W + r"\|\,\Delta t", size=50, cap="Fixed axis and angle"),
                        eq(r"\delta q = \begin{bmatrix}\mathbf e\,\sin(\Delta\varphi/2)\\ \cos(\Delta\varphi/2)\end{bmatrix}", size=58, color=AMBER, cap="Step quaternion"), gap=0.9)
        self.show([])
        t.at("The body rotates", g[0])
        t.at("the quaternion of such", g[1])

    def p_const_2(self, t):
        q = quat(np.array([0.1, 0, 0]) * D)
        assert round(q[0], 5) == 0.00087 and 0 < 1 - q[3] < 1e-6
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\omega_1 = 1\,^\circ/\mathrm s,\qquad \Delta t = 0.1\ \mathrm s", size=48, cap="Slew about the roll axis, software at 10 Hz"), eq(r"\Delta\varphi = 0.1^\circ", size=48),
                        eq(r"\delta q = (0.00087,\ 0,\ 0,\ 0.9999996)", size=52, color=AMBER), gap=0.75)
        assert f"{q[3]:.7f}" == "0.9999996"
        self.show([])
        t.at("one degree per second", g[0])
        t.at("The angle per step", g[1])
        t.at("The step quaternion", g[2])

    def p_const_3(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"q_{k+1} = \delta q \otimes q_k", size=68, color=AMBER), bullet("Unit norm, except for rounding", size=28), bullet("No truncation error", size=28), bullet("Assumption: constant rate within the step", INK, 28, AMBER), gap=0.6)
        self.show([g[0]])
        t.at("Both factors", g[1])
        t.at("No truncation", g[2])
        t.at("the assumption of", g[3])

    def p_const_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), callout(MathTex(r"\|" + W + r"\| = 0:\quad \delta q = (0,\ 0,\ 0,\ 1)", font_size=EQ, color=INK), ERR, head="No rotation"),
                        callout(MathTex(r"\frac{\sin(x)}{x} \approx 1 - \frac{x^2}{6} + \frac{x^4}{120}", font_size=EQ, color=INK), AMBER, head="Very small angle"), gap=0.7)
        self.show([])
        t.at("If the rate is zero", g[0])
        t.at("For very small", g[1])

    def p_const_5(self, t):
        tt = np.linspace(0, 10, 300)
        f = lambda x: 1 + 0.55 * np.sin(0.55 * x) + 0.1 * np.sin(2.1 * x)                                # noqa: E731
        p = Plot((-6.75, 1.6, -3.2, 2.7), (0, 10), (0, 2), "Time, samples", "Rate about one axis", [0, 2, 4, 6, 8, 10], [0, 0.5, 1, 1.5, 2])
        k = np.arange(10)
        st = VGroup(p.line(np.repeat(np.arange(11), 2)[1:-1], np.repeat(f(k), 2), AMBER, 4))
        led = self.ledger((2.2, 6.75, -3, 2.5), callout("Rate constant between two gyro samples", AMBER, head="Assumption of the filter"), note("Acceptable if the rate vector changes little within one interval"), gap=0.7)
        self.show([p, p.line(tt, f(tt), CYAN, 5)])
        t.at("as constant between", st, led[0])
        t.at("Whether this assumption", led[1])

    def p_const_6(self, t):
        e = MathTex(r"q_{k+1} = \delta q(" + W + r"\,\Delta t) \otimes q_k", font_size=72, color=AMBER).move_to([0, 0.8, 0])
        c = callout("Exact for a constant rate, norm preserved", CYAN, 28)(9.5).move_to([0, -1.4, 0])
        self.show([e])
        t.at("The solution is exact", c)

    # -- 5 numerical integration ----------------------------------------------------------------------------------------
    def p_num_1(self, t):
        x = np.linspace(0, 60, 300)
        w = np.array([rate(a) for a in x]) / D
        p = Plot((-6.75, 1.4, -3.2, 2.7), (0, 60), (-0.5, 2.2), "Time, s", "Body rate, deg/s", [0, 15, 30, 45, 60], [0, 0.5, 1, 1.5, 2])
        led = self.ledger((2.2, 6.75, -3, 2.5), label("Reference manoeuvre", CYAN, 27, weight="BOLD"), callout("0 → 2 → 0 °/s", C1, head="Roll"), callout("0.3 °/s, oscillating", C2, head="Pitch"), callout("0.2 °/s, constant", C3, head="Yaw"), eq(r"\varphi = 61^\circ", cap="Total rotation"), gap=0.3)
        self.show([p, led[0]])
        t.at("The roll rate", Create(p.line(x, w[:, 0], C1, 5)), led[1])
        t.at("a yaw rate", Create(p.line(x, w[:, 2], C3, 5)), led[3])
        t.at("the pitch rate", Create(p.line(x, w[:, 1], C2, 5)), led[2])
        t.at("The total rotation", led[4])

    def p_num_2(self, t):
        x = np.linspace(0, 1.35, 100)
        f = np.exp(x)
        p = Plot((-6.75, 0.2, -3.2, 2.7), (0, 1.35), (0.8, 3.6), "Time", "One element", [], [])
        led = self.ledger((1.0, 6.75, -3, 2.5), eq(r"q_{k+1} = q_k + \Delta t\;\dot q(t_k,\,q_k)", size=EQ, cap="Euler method, first order"), eq(r"363\ \mathrm{arcsec}", color=ERR, size=50, cap="Attitude error after 60 s, step 1 s"), eq(r"\|q\| - 1 = 0.0036", color=ERR, cap="Norm error"), gap=0.7)
        self.show([p, p.line(x, f, CYAN, 5), p.tag("exact", 1.2, 3.3, CYAN, LEFT, 0.15, 22)])
        t.at("evaluates the derivative", p.dots([0, 1], [1, 1], INK, 0.0), p.dots([0], [1], INK, 0.09), led[0])
        t.at("extrapolates along", p.line([0, 1], [1, 2], AMBER, 5), p.dots([1], [2], AMBER, 0.09), p.line([1, 1.0001], [2, np.e], ERR, 4), p.tag("error", 1, 2.3, ERR, RIGHT, 0.12, 22))
        t.at("the attitude error", led[1])
        t.at("the norm deviates", led[2])

    def _errplot(self, kinds):
        p = Plot((-6.75, 0.6, -3.2, 2.7), (0, 60), (-4, 4), "Time, s   (step 1 s)", "Attitude error, arcsec", [0, 15, 30, 45, 60], [-4, -2, 0, 2, 4], logy=True)
        x = np.arange(1, 61)
        return p, {k: p.line(x, np.maximum(ERR1[k][1:], 1.2e-6), c, 4, dash=d) for k, c, d in kinds}

    def p_num_3(self, t):
        p, ln = self._errplot((("euler", ERR, False), ("start", C3, True), ("middle", OKAY, False)))
        led = self.ledger((1.3, 6.75, -3, 2.5), callout("363 arcsec", ERR, head="Euler method"), callout("363 arcsec, norm preserved", C3, head="Closed, initial rate"), callout("1.2 arcsec", OKAY, head="Closed, middle rate"), gap=0.5)
        self.show([p, ln["euler"], led[0]])
        t.at("With the rate from the beginning", ln["start"], led[1])
        t.at("With the rate from the middle", ln["middle"], led[2])

    def p_num_4(self, t):
        g = self.ledger((-6.4, 1.2, -3.1, 2.4), eq(r"k_1 = f(t,\ x)", size=38), eq(r"k_2 = f(t + \tfrac h2,\ x + \tfrac h2 k_1)", size=38), eq(r"k_3 = f(t + \tfrac h2,\ x + \tfrac h2 k_2)", size=38), eq(r"k_4 = f(t + h,\ x + h\,k_3)", size=38),
                        eq(r"x_{+} = x + \tfrac h6\,(k_1 + 2k_2 + 2k_3 + k_4)", size=42, color=AMBER), gap=0.45)
        p = Plot((1.6, 6.75, -3.0, 2.2), (-0.1, 1.1), (0, 2.6), "Step", "Weight of the slope", [0, 0.5, 1], [0, 1, 2])
        bar = lambda x, h, c: VGroup(Rectangle(width=0.35, height=p.at(0, h)[1] - p.at(0, 0)[1], stroke_width=0, fill_color=c, fill_opacity=1).move_to((p.at(x, 0) + p.at(x, h)) / 2))   # noqa: E731
        self.show([p])
        t.at("at the beginning", g[0], bar(0, 1, CYAN))
        t.at("twice in the middle", g[1], g[2])
        t.at("at the end of the step", g[3], bar(1, 1, CYAN))
        t.at("The new value", g[4])
        t.at("the two middle slopes", bar(0.44, 2, AMBER), bar(0.56, 2, AMBER))

    def p_num_5(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\varepsilon \propto h^4", size=64, color=AMBER, cap="Global error of a fourth order method"), eq(r"h \to \tfrac h2:\quad \varepsilon \to \tfrac{\varepsilon}{16}", size=50), callout("Reference manoeuvre, step 1 s: 0.001 arcsec", OKAY, 28), gap=0.75)
        self.show([g[0]])
        t.at("Half the step", g[1])
        t.at("In our manoeuvre", g[2])

    def p_num_6(self, t):
        assert 280 < ERR1["euler"][-1] / ERR1["middle"][-1] < 310 and 2.5e5 < ERR1["euler"][-1] / ERR1["rk4"][-1] < 3e5
        p, ln = self._errplot((("euler", ERR, False), ("start", C3, True), ("middle", OKAY, False), ("rk4", AMBER, False)))
        led = self.ledger((1.3, 6.75, -3, 2.5), callout("Euler, closed solution with initial rate", ERR, 24), callout("Closed solution, middle rate", OKAY, 24), callout("Runge-Kutta, order 4", AMBER, 24), eq(r"363 \;:\; 1.2 \;:\; 0.001\ \mathrm{arcsec}", size=EQS), gap=0.5)
        self.show([p, ln["euler"], ln["start"], led[0]])
        t.at("The variant with", ln["middle"], led[1])
        t.at("the Runge Kutta method by", ln["rk4"], led[2], led[3])

    def p_num_7(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"q \leftarrow \frac{q}{\|q\|}", size=58, color=AMBER, cap="After each step"), callout("The length of the quaternion", OKAY, 28, head="Corrected"), callout("An error of the attitude. It is not visible in the norm.", ERR, 28, head="Not corrected"), gap=0.6)
        self.show([])
        t.at("The quaternion is therefore", g[0])
        t.at("removes the error", g[1])
        t.at("An error in the attitude", g[2])

    def p_num_8(self, t):
        tab = Table(["", "Simulation", "Gyro data"], [["Rate known", "at every time", "at the samples only"], ["Step size", "free", "sampling interval"], ["Formula", "with intermediate points", "with measured increments"]], size=28, dy=1.0, width=13.0).move_to([-6.5, 1.8, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("which a simulation can", tab.r[0])
        t.at("the sampling rate determines", tab.r[1])
        t.at("the measured increments", tab.r[2])

    def p_num_9(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 1.9), label("Two sources of error", CYAN, 28, weight="BOLD"), callout("Integration formula", AMBER, 29), callout("Representation of the rate within the step", AMBER, 29), gap=0.6)
        self.show([g[0]])
        t.at("the integration formula", g[1])
        t.at("the representation of", g[2])

    # -- 6 coning --------------------------------------------------------------------------------------------------------------
    def p_coning_1(self, t):
        A, B = R1(0.6) @ R2(0.6), R2(0.6) @ R1(0.6)
        assert not np.allclose(A, B)
        va, vb = View(-35, 22).at((-4.4, 0.2), 1.45), View(-35, 22).at((0.4, 0.2), 1.45)
        sa, sb = satellite(va, lambda: B, 0.9, live=False), satellite(vb, lambda: A, 0.9, live=False)
        la, lb = label("first axis 1, then axis 2", INK, 23).move_to([-4.4, -2.1, 0]), label("first axis 2, then axis 1", INK, 23).move_to([0.4, -2.1, 0])
        led = self.ledger((3.2, 6.75, -3, 2.3), callout("Equal increments", OKAY), callout("Different attitudes", ERR), gap=0.6)
        self.show([led[0]])
        t.at("Even with perfect", sa, la)
        t.at("the order of the partial", sb, lb, led[1])

    def p_coning_2(self, t):
        ph = ValueTracker(0)
        v = View(-35, 20).at((-4.7, -1.5), 1.7)
        a = 0.35
        rv = lambda: a * np.array([np.cos(ph.get_value()), np.sin(ph.get_value()), 0])                    # noqa: E731
        sat = satellite(v, lambda: mat(quat(rv())), 0.6)
        tip = lambda s: 1.9 * mat(quat(a * np.array([np.cos(s), np.sin(s), 0])))[2]                       # noqa: E731
        ring = VMobject(color=AMBER, stroke_width=4).set_points_as_corners([v.p(tip(s)) for s in np.linspace(0, 2 * np.pi, 61)])
        ax = Vec3(v, lambda: tip(ph.get_value()), C3, None, sw=6)
        b3 = MathTex(r"\mathbf b_3", font_size=EQS, color=C3).next_to(ring, UP, buff=0.12)
        s = np.linspace(0, 2, 300)
        p = Plot((-1.6, 6.75, -0.9, 2.6), (0, 2), (-1.2, 1.2), "Time, periods", "Rotation about axes 1 and 2", [0, 0.5, 1, 1.5, 2], [-1, 0, 1], size=20)
        c1, c2 = p.line(s, np.cos(2 * np.pi * s), C1, 4), p.line(s, np.sin(2 * np.pi * s), C2, 4)
        c = callout("Structures with rotating equipment: reaction wheels, cryocoolers", CYAN, 25)(8.2).move_to([2.6, -2.55, 0])
        self.show([sat, ax, b3, p])
        t.at("a phase shift", c1, c2)
        t.at("moves along the surface", ring, ph.animate.set_value(4 * np.pi), rt=6)
        t.at("rotating equipment", c)
        for m in (sat, ax):
            m.clear_updaters()

    def p_coning_3(self, t):
        th = lambda s: quat(CONE * np.array([np.cos(2 * np.pi * FREQ * s), np.sin(2 * np.pi * FREQ * s), 0]))   # noqa: E731
        w3 = [diff(th(s + 1e-5), th(s - 1e-5))[2] / 2e-5 / D * 3600 for s in np.linspace(0, 0.1, 7)]
        assert np.allclose(np.abs(w3), DRIFT, rtol=0.02)
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"a = 0.01^\circ,\qquad f = 10\ \mathrm{Hz}", size=48, cap="Amplitude and frequency"), eq(r"|\omega_3| = 2\pi f\,(1 - \cos a) = 0.2\,^\circ/\mathrm h", size=54, color=AMBER, cap="Constant rate about axis 3"),
                        callout("A correct measurement. The attitude is the same after each period.", OKAY, 28), gap=0.7)
        self.show([g[0]])
        t.at("measures a constant rate", g[1])
        t.at("This is a correct", g[2])

    @staticmethod
    def _cone_drift(h, T=1.0):
        """Drift about axis 3 (deg/h) when the software only gets the sums of the rates over h."""
        th = lambda s: quat(CONE * np.array([np.cos(2 * np.pi * FREQ * s), np.sin(2 * np.pi * FREQ * s), 0]))   # noqa: E731
        w = lambda s: diff(th(s + 1e-6), th(s - 1e-6)) / 2e-6                                             # noqa: E731
        q, n = th(0.0), int(round(T / h))
        for k in range(n):
            m = max(8, int(round(h * 400)))
            q = mul(quat(np.mean([w((k + (i + 0.5) / m) * h) for i in range(m)], axis=0) * h), q)
        return abs(diff(q, th(n * h))[2]) / D * 3600 / (n * h)

    def p_coning_4(self, t):
        slow = self._cone_drift(0.1)
        assert round(slow, 1) == 0.2
        p = Plot((-6.75, 1.4, -3.2, 2.7), (0, 5), (0, 1.1), "Time, h", "Computed attitude, deg", [0, 1, 2, 3, 4, 5], [0, 0.25, 0.5, 0.75, 1])
        led = self.ledger((2.1, 6.75, -3, 2.5), callout("Products of the axes 1 and 2 compensate the rate.", OKAY, head="Vibration resolved"), callout("Drift of 0.2 °/h", ERR, head="Sums over 0.1 s"), note("Looks like a gyro bias. A calibration at rest does not find it."), gap=0.55)
        self.show([p])
        t.at("compensates this rate", p.line([0, 5], [0, 0], OKAY, 6), led[0])
        t.at("the computed attitude drifts", Create(p.line([0, 5], [0, 5 * slow], ERR, 5)), led[1])
        t.at("looks exactly", led[2])

    def p_coning_5(self, t):
        f = np.logspace(1, np.log10(1000), 120)
        r = DRIFT * (1 - np.sinc(2 * FREQ / f))
        d10, d100 = self._cone_drift(0.1), self._cone_drift(0.01)
        assert np.isclose(d10, r[0], rtol=0.02) and round(d100, 3) == 0.013
        p = Plot((-6.75, 1.4, -3.2, 2.7), (1, 3), (-4, 0), "Attitude updates per second", "Remaining drift, deg/h", [1, 2, 3], [-4, -3, -2, -1, 0], logx=True, logy=True)
        led = self.ledger((2.1, 6.75, -3, 2.5), callout("0.2 °/h", ERR, head="10 updates per second"), callout("0.013 °/h", OKAY, head="100 updates per second"), note("Strapdown tests (Draper Laboratory): error grows with frequency × step size"), gap=0.55)
        self.show([p, p.line(f, r, AMBER, 5)])
        t.at("With one hundred", p.dots([10], [d10], ERR, 0.1), led[0])
        t.at("falls to zero", p.dots([100], [d100], OKAY, 0.1), led[1])
        t.at("Tests of a strapdown", led[2])

    def p_coning_6(self, t):
        f, h = (lambda x: np.array([1 + 0.5 * x, 2 * np.sin(x), x * x - 0.7])), 0.1                        # a general motion as a test
        inc = lambda x: sum(f(x + (i + 0.5) * h / 200) for i in range(200)) * h / 200                    # noqa: E731
        q = np.array([0, 0, 0, 1.0])
        for i in range(200):
            q = mul(quat(f(1 + (i + 0.5) * h / 200) * h / 200), q)
        e = [np.linalg.norm(diff(quat(inc(1) + c * np.cross(inc(1 - h), inc(1)) / 12), q)) for c in (0, 1, -1)]
        assert e[1] < 0.1 * e[0] < e[2]
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout("Attitude update in the gyro electronics or in a fast task", CYAN, 28, head="1.  Higher update rate"),
                        eq(r"\Delta\boldsymbol\varphi_k = \Delta\boldsymbol\theta_k + \tfrac1{12}\,\Delta\boldsymbol\theta_{k-1} \times \Delta\boldsymbol\theta_k", size=50, color=AMBER, cap="2.  Correction term with consecutive increments"), gap=0.9)
        self.show([])
        t.at("at a higher rate", g[0])
        t.at("a correction term", g[1])

    def p_coning_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 1.9), callout("Real motion, constant measured rate, mean rotation zero", CYAN, 28), callout("Update rate from the vibration spectrum, not only from the slew rate", AMBER, 28), gap=0.6)
        self.show([])
        t.at("a real motion", g[0])
        t.at("has to be chosen", g[1])

    # -- 7 verification ----------------------------------------------------------------------------------------------------------
    def p_test_1(self, t):
        assert round(0.01 * np.sqrt(1 / 6) * 3600) == 15
        fine = {k: np.linalg.norm(diff(manoeuvre(k, 0.1)[-1], REF[-1])) / AS for k in ("euler", "start", "middle", "rk4")}
        assert fine["middle"] < 1 and fine["rk4"] < 1 and fine["euler"] > 1 and fine["start"] > 1
        tab = Table(["Source, 10 min without star tracker", "Error, arcsec"], [["Gyro bias 1 °/h", "600"], ["Random walk 0.01 °/√h", "15"], ["Integration", "< 1"]], size=28, dy=0.95, width=11.6, colors={0: ERR, 1: AMBER, 2: OKAY}).move_to([-5.8, 1.9, 0], aligned_edge=UP + LEFT)
        c = callout("Ten steps per second, rate not from the beginning of the step", CYAN, 27)(11.6).move_to([0, -2.4, 0])
        self.show([tab.head])
        t.at("the gyro bias of", tab.r[0])
        t.at("A random walk", tab.r[1])
        t.at("The integration should", tab.r[2])
        t.at("all methods except", c)

    def p_test_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\Delta\varphi = \omega\,\Delta t_{\mathrm{tag}}", size=56, color=AMBER, cap="Error of the time tag"), eq(r"1\,^\circ/\mathrm s \times 10\ \mathrm{ms} = 0.01^\circ = 36\ \mathrm{arcsec}", size=48), callout("Time tags belong to the interface specification.", CYAN, 28), gap=0.8)
        self.show([])
        t.at("the attitude is correct", g[0])
        t.at("an error of ten", g[1])
        t.at("so the time tags", g[2])

    def p_test_3(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.3), callout("Compare with the closed solution.", CYAN, 28, head="Test 1: constant rate"), bullet("Axis not aligned with a body axis", size=28), bullet("More than one revolution", size=28), note("Shows errors in the sign and in the factor ½", AMBER, 28), gap=0.55)
        self.show([])
        t.at("The first test", g[0])
        t.at("Choose an axis", g[1])
        t.at("more than one revolution", g[2])
        t.at("errors in the sign", g[3])

    def p_test_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.3), callout("Manoeuvre with a variable axis", CYAN, 28, head="Test 2: order of the method"), eq(r"\frac{\varepsilon(h)}{\varepsilon(h/2)} = 2^{\,p}", size=56, color=AMBER, cap="Expected ratio for a method of order p"), note("Reference: the same function with a much smaller step", INK, 27), gap=0.7)
        self.show([g[0]])
        t.at("compare the errors", g[2])
        t.at("If the ratio", g[1])

    def p_test_5(self, t):
        a, b = node("Rate profile", 2.6, 1.0, at=(-5.2, 0.8), size=24), None
        u = node(r"$\dot q = \tfrac12\,[\,\boldsymbol\omega;\,0\,] \otimes q$", 4.2, 1.1, AMBER, at=(-0.6, 1.8), size=22)
        d = node(r"$\dot A = -[\boldsymbol\omega\times]\,A$", 4.2, 1.1, CYAN, at=(-0.6, -0.2), size=22)
        e = node("Compare A(q) with A", 3.0, 1.3, OKAY, at=(4.9, 0.8), size=24)
        c = callout("No common product convention, no common factor ½", CYAN, 28, head="Test 3: independent representation")(13.0).move_to([0, -2.3, 0])
        assert b is None
        self.show([a, link(a, u), u, c])
        t.at("Integrate the attitude matrix", link(a, d), d)
        t.at("convert the result", link(u, e), link(d, e), e)

    def p_test_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.8, 2.1), callout("Integration error compared with gyro and time tag errors", CYAN, 28), bullet("Closed solution", size=28), bullet("Order of the method", size=28), bullet("Independent representation", size=28), gap=0.5)
        self.show([g[0]])
        t.at("a closed solution", g[1])
        t.at("a test of the order", g[2])
        t.at("an independent", g[3])

    # -- summary -------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.sum = self.ledger((-6.75, 6.75, -3.2, 2.5), eq(W + r" = \lim_{\Delta t \to 0} \frac{\Delta\boldsymbol\varphi}{\Delta t}", size=36, cap="Angular velocity. The newest rotation stands on the left."),
                               eq(r"\dot A = -[" + W + r"\times]\,A,\qquad \dot q = \tfrac12 \begin{bmatrix}" + W + r"\\ 0\end{bmatrix} \otimes q", size=38, color=AMBER, cap="Kinematic equations"),
                               eq(r"q_{k+1} = \delta q(" + W + r"\,\Delta t) \otimes q_k", size=36, cap="Constant rate: exact step"), note("Variable rate: higher order needs the rate at intermediate points. Vibration: high update rate.", INK, 25), gap=0.5)
        self.show([])
        t.at("The angular velocity", self.sum[0])

    def p_recap_2(self, t):
        t.do(self.sum[1])

    def p_recap_3(self, t):
        t.at("the step is exact", self.sum[2])
        t.at("a method of higher", self.sum[3])

    def p_recap_4(self, t):
        g = self.ledger((-5.8, 6.2, -2.7, 2.2), label("Work in the lesson", CYAN, 29, weight="BOLD"), bullet("Derivative, exact step, Runge-Kutta method", size=28), bullet("Order of the methods, measured in the notebook", size=28), bullet("Automatic test with a coning motion", size=28), bullet("Derivation D6: derivative of the scalar part", size=28), gap=0.5)
        self.show([g[0]])
        t.at("you implement", g[1])
        t.at("you measure", g[2])
        t.at("The last automatic", g[3])
        t.at("The paper derivation", g[4])

    def p_recap_5(self, t):
        g = self.ledger((-5.8, 5.8, -2.3, 1.9), callout("Project: attitude library", OKAY, 28, head="End of module 1"), label("Next lecture", CYAN, 27, weight="BOLD"), note("2.1  The inertia tensor", size=36), gap=0.6)
        self.show([])
        t.at("In the project", g[0])
        t.at("Module two then", g[1], g[2])
