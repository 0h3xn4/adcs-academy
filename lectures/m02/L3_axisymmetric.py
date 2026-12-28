"""m02.L3 Axisymmetric torque-free motion: the pictures (script: L3_axisymmetric.script.md)."""

from functools import lru_cache

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
W = r"\boldsymbol\omega"
H = r"\mathbf H"
TAU = r"\boldsymbol\tau"
SAT, W_SAT = (12.0, 12.0, 16.0), (3 * D, 0.0, 30 * D)                     # science satellite after separation (oblate)
KICK, W_KICK = (90.0, 90.0, 24.0), (5 * D, 0.0, 360 * D)                  # satellite on its kick stage (prolate)
H_SAT = float(np.hypot(12 * 3 * D, 16 * 30 * D))


def norm(x):
    return np.linalg.norm(x, axis=-1)


def dcm(q):
    """Attitude matrices (n, 3, 3) of quaternions (n, 4), scalar last."""
    e, s = q[:, :3], q[:, 3]
    K = np.zeros((len(q), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -e[:, 2], e[:, 1], e[:, 2], -e[:, 0], -e[:, 1], e[:, 0]
    return (s * s - (e * e).sum(1))[:, None, None] * np.eye(3) + 2 * e[:, :, None] * e[:, None, :] - 2 * s[:, None, None] * K


@lru_cache(None)
def motion(J, w, T, h, sign=1, kicks=()):
    """Free motion with Runge-Kutta: time, body rates (n, 3), attitude (n, 3, 3).

    Without kicks H points along n3. kicks: ((step, change of H in the inertial frame), ...), the spin axis starts at n3.
    sign -1 is the wrong sign in the kinematic equation."""
    a, b, c = J
    x = np.array(w, float)
    q = np.array([0, 0, 0, 1.0])
    if not kicks:
        u = np.array(J) * x / norm(np.array(J) * x)
        q = np.array([*np.cross(u, [0, 0, 1]), 1 + u[2]])
        q /= norm(q)

    def f(y):
        w1, w2, w3, q1, q2, q3, q4 = y
        s = 0.5 * sign
        return np.array([(b - c) * w2 * w3 / a, (c - a) * w3 * w1 / b, (a - b) * w1 * w2 / c,
                         s * (q4 * w1 - w2 * q3 + w3 * q2), s * (q4 * w2 - w3 * q1 + w1 * q3), s * (q4 * w3 - w1 * q2 + w2 * q1), -s * (w1 * q1 + w2 * q2 + w3 * q3)])
    y, out = np.array([*x, *q]), []
    for i in range(int(round(T / h)) + 1):
        for k, dH in kicks:
            if k == i:
                y = np.array([*(y[:3] + dcm(y[None, 3:])[0] @ np.array(dH) / np.array(J)), *y[3:]])
        out.append(y)
        k1 = f(y)
        k2 = f(y + h / 2 * k1)
        k3 = f(y + h / 2 * k2)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + f(y + h * k3))
        y[3:] /= norm(y[3:])
    out = np.array(out)
    return np.arange(len(out)) * h, out[:, :3], dcm(out[:, 3:])


def between(A, B):
    """Rotation angle between two attitudes, deg."""
    return np.degrees(2 * np.arcsin(np.minimum(1, np.linalg.norm(A - B, axis=(-2, -1)) / np.sqrt(8))))


def turn(x, y):
    """Mean rate of the direction (x, y), deg/s per sample."""
    a = np.unwrap(np.arctan2(y, x))
    return np.degrees(a[-1] - a[0]) / (len(a) - 1)


def nutation(J, w):
    """Angle between the axis of symmetry and H, deg."""
    h = np.array(J) * w
    return np.degrees(np.arctan2(np.hypot(h[..., 0], h[..., 1]), h[..., 2]))


def tilt(a, phase=0.0):
    """Unit vector at the angle a from n3."""
    return np.array([np.sin(a) * np.cos(phase), np.sin(a) * np.sin(phase), np.cos(a)])


def drum(v, axis, r, half, color=DIM, fill=PANEL):
    """A cylinder around the origin."""
    axis = np.asarray(axis, float) / norm(axis)
    e = np.cross(axis, [0.3, 1, 0.2])
    e /= norm(e)
    f = np.cross(axis, e)
    s = np.linspace(0, 2 * np.pi, 121)
    ring = np.outer(np.cos(s), e) + np.outer(np.sin(s), f)
    near = half if axis @ v.toward > 0 else -half
    ends = [np.array([v.p(near2 * axis + r * x) for x in ring]) for near2 in (-near, near)]
    side = ring @ np.cross(axis, v.toward)
    i, j = int(np.argmax(side)), int(np.argmin(side))
    body = Polygon(ends[0][i], ends[1][i], ends[1][j], ends[0][j], stroke_width=0, fill_color=fill, fill_opacity=1)
    return VGroup(Polygon(*ends[0], color=color, stroke_width=3, fill_color=fill, fill_opacity=1), body,
                  Line(ends[0][i], ends[1][i], color=color, stroke_width=3), Line(ends[0][j], ends[1][j], color=color, stroke_width=3),
                  Polygon(*ends[1], color=color, stroke_width=3, fill_color="#1d3a5f", fill_opacity=1))


def ray(v, d, length, color, tex, size=34, off=0.28, sw=6):
    a, b = v.p(np.zeros(3)), v.p(length * np.asarray(d))
    u = (b - a) / norm(b - a)
    return VGroup(arrow2(a, b, color, sw), MathTex(tex, font_size=size, color=color).move_to(b + off * u))


def cone(v, axis, half, length, color):
    """A cone from the origin: rim and the two outer lines."""
    axis = np.asarray(axis, float) / norm(axis)
    e = np.cross(axis, [0.3, 1, 0.2])
    e /= norm(e)
    f = np.cross(axis, e)
    s = np.linspace(0, 2 * np.pi, 181)
    X = length * (np.cos(half) * axis + np.sin(half) * (np.outer(np.cos(s), e) + np.outer(np.sin(s), f)))
    P = np.array([v.p(x) for x in X])
    o = v.p(np.zeros(3))
    a = np.unwrap(np.arctan2(P[:, 1] - o[1], P[:, 0] - o[0]))
    i, j = sorted((int(np.argmax(a[:-1])), int(np.argmin(a[:-1]))))
    near = min(P[i:j + 1], np.concatenate([P[j:-1], P[:i + 1]]), key=lambda q: norm(q - o).mean())          # rim on the side of the apex
    return VGroup(Polygon(*P, color=color, stroke_width=3, fill_color=color, fill_opacity=0.18), Polygon(o, *near, stroke_width=0, fill_color=color, fill_opacity=0.10),
                  Line(o, P[i], color=color, stroke_width=3), Line(o, P[j], color=color, stroke_width=3))


class Lecture(ProLecture):

    FIG = (-6.75, 1.0, -3.2, 2.7)
    TXT = (1.8, 6.75, -3.0, 2.3)
    WIDE = (-6.0, 6.2, -2.8, 2.2)

    # -- introduction -------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 2   Attitude dynamics   |   Lecture 3", CYAN, 25), para("Axisymmetric torque-free motion", 8.6, 40, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.5, 0], aligned_edge=LEFT)
        e = MathTex(r"I = \mathrm{diag}(I_t,\ I_t,\ I_a)", font_size=56, color=AMBER).move_to([CX0, -0.5, 0], aligned_edge=LEFT)
        n = note("Closed solution for angular velocity and attitude", DIM, 27)(7.6).move_to([CX0, -1.7, 0], aligned_edge=LEFT)
        v = View(-30, 22).at((4.5, -0.3), 1.5)
        d = tilt(18 * D, -60 * D)
        self.show([head, drum(v, d, 0.95, 0.42), ray(v, d, 1.55, C3, r"\mathbf b_3"), ray(v, [0, 0, 1], 1.75, INK, H)])
        t.at("two equal principal", e)
        t.at("a closed solution", n)

    def p_open_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), label("Applications", CYAN, 28, weight="BOLD"), bullet("Spin-stabilised small satellites", size=28), bullet("Kick stages with a spin during the burn", size=28), bullet("Dual-spin satellites", size=28), bullet("Rotors of reaction wheels", size=28), gap=0.5)
        self.show([g[0]])
        t.at("Spin stabilisation was", g[1])
        t.at("A kick stage", g[2])
        t.at("dual-spin satellites", g[3])
        t.at("every reaction wheel", g[4])

    def p_open_3(self, t):
        v = View(-30, 12).at((-4.4, -0.9), 1.6)
        d = tilt(14 * D, -55 * D)
        led = self.ledger((-0.4, 6.75, -3.0, 2.3), label("Spin axis of a kick stage", CYAN, 27, weight="BOLD"), callout("0.8°", ERR, 30, head="Estimate from the gyro rates alone"), callout("3.0°", OKAY, 30, head="True value"), callout("26 m/s lateral velocity", AMBER, 28, head="Burn of 500 m/s"), gap=0.5)
        self.show([VGroup(DashedLine(v.p([0, 0, 0]), v.p([0, 0, 2.2]), color=DIM, stroke_width=3), drum(v, d, 0.42, 1.0)), ray(v, d, 1.9, C3, r"\mathbf b_3"), led[0]])
        t.at("An estimate from", led[1])
        t.at("The true error", led[2])
        t.at("in a burn of", led[3])

    def p_open_4(self, t):
        L, R = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumptions", CYAN, 27, weight="BOLD"), bullet("Rigid body"), bullet("Sections 1 to 5: no torque"), bullet("Sections 6 to 8: small torque"))
        b = self.ledger((R[0], R[1], -2.6, 1.9), label("Used from module 1", CYAN, 27, weight="BOLD"), bullet("Rotation matrices"), bullet("Kinematic equation"))
        self.show([a[0], a[1]])
        t.at("External torques", a[2])
        t.at("small in the last", a[3])
        t.at("Euler angles and", b[0], b[1], b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We define", "first in the body frame", "in the inertial frame", "Two cones", "the closed solution", "gyroscopic stiffness", "the response to", "nutation damping"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.7, 2.2), label("Objectives", CYAN, 28, weight="BOLD"), bullet("Describe nutation in the body frame and in the inertial frame", size=28), bullet("Compute the nutation angle from gyro data", size=28), bullet("Test a simulator with the closed solution", size=28), bullet("Estimate the reaction to a disturbance", size=28), gap=0.5)
        self.show([g[0]])
        t.at("describe nutation", g[1])
        t.at("compute the nutation angle", g[2])
        t.at("use the closed", g[3])
        t.at("estimate how", g[4])

    # -- 1 axisymmetric spacecraft ---------------------------------------------------------------------------------
    def p_axi_1(self, t):
        v = View(-35, 22).at((-4.0, -0.5), 1.7)
        led = self.ledger((-0.2, 6.75, -3.0, 2.3), eq(r"I = \begin{bmatrix} I_t & 0 & 0\\ 0 & I_t & 0\\ 0 & 0 & I_a \end{bmatrix}", size=50, color=AMBER), callout(MathTex("I_a", font_size=EQ, color=INK), C3, head="Axial moment"), callout(MathTex("I_t", font_size=EQ, color=INK), C1, head="Transverse moment"), gap=0.55)
        self.show([drum(v, [0, 0, 1], 0.8, 0.55), ray(v, [0, 0, 1], 1.7, C3, r"\mathbf b_3")])
        t.at("The inertia tensor", led[0])
        t.at("The moment about the axis", led[1])
        t.at("The moment about every", ray(v, [1, 0, 0], 1.7, C1, r"\mathbf b_1"), ray(v, [0, 1, 0], 1.7, C2, r"\mathbf b_2"), led[2])

    def p_axi_2(self, t):
        a, b = View(-35, 28).at((-4.6, 0.7), 1.5), View(-35, 28).at((0.2, 0.7), 1.5)
        ca = VGroup(drum(a, [0, 0, 1], 0.8, 0.5), label("Cylinder", DIM, 24).move_to([-4.6, -1.0, 0]))
        c = [np.array([x, y, z]) for x in (-0.65, 0.65) for y in (-0.65, 0.65) for z in (-0.45, 0.45)]
        f = [[0, 2, 6, 4], [1, 3, 7, 5], [0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6]]
        f.sort(key=lambda q: np.mean([c[i] for i in q], 0) @ b.toward)
        cb = VGroup(*[Polygon(*[b.p(c[i]) for i in q], color=DIM, stroke_width=3, fill_color=PANEL, fill_opacity=1) for q in f], label("Box, square base", DIM, 24).move_to([0.2, -1.0, 0]))
        led = self.ledger((2.7, 6.75, -3.0, 2.3), eq("I_1 = I_2 = I_t", size=46, color=AMBER), callout("Axes 1 and 2 can be chosen freely.", CYAN), gap=0.7)
        self.show([led[0], ca])
        t.at("The directions of", led[1])
        t.at("A square box", cb)

    def p_axi_3(self, t):
        a, b = View(-30, 20).at((-3.7, 0.0), 1.45), View(-30, 20).at((3.3, 0.0), 1.45)
        self.show([label("Oblate", OKAY, 30, weight="BOLD").move_to([-3.7, 2.45, 0]), label("Prolate", ERR, 30, weight="BOLD").move_to([3.3, 2.45, 0])])
        t.at("In an oblate body", drum(a, [0, 0, 1], 1.05, 0.3), ray(a, [0, 0, 1], 1.1, C3, r"\mathbf b_3"), MathTex("I_a > I_t", font_size=48, color=AMBER).move_to([-3.7, -1.85, 0]))
        t.at("In a prolate body", drum(b, [0, 0, 1], 0.35, 0.75), ray(b, [0, 0, 1], 1.3, C3, r"\mathbf b_3"), MathTex("I_a < I_t", font_size=48, color=AMBER).move_to([3.3, -1.85, 0]))
        t.at("a different sign", callout("Opposite signs in most results", CYAN, 26)(7.0).move_to([0, -2.75, 0]))

    def _cfg(self):
        return Table(["", "Satellite", "Satellite on kick stage"], [["Transverse moment", "12 kg m²", "90 kg m²"], ["Axial moment", "16 kg m²", "24 kg m²"], ["Class", "oblate", "prolate"], ["Spin rate", "30 °/s", "360 °/s"]], size=29, dy=0.88, width=12.4).move_to([-6.2, 2.3, 0], aligned_edge=UP + LEFT)

    def p_axi_4(self, t):
        self.tab = tab = self._cfg()
        first = [VGroup(*row[:2]) for row in tab.r]
        self.show([VGroup(*tab.head)])
        t.at("It is oblate", first[2])
        t.at("with a transverse", first[0])
        t.at("an axial moment", first[1])
        t.at("It spins with", first[3])

    def p_axi_5(self, t):
        r = self.tab.r
        t.at("The stack is", VGroup(*r[2][2:]))
        t.at("with a transverse", VGroup(*r[0][2:]))
        t.at("an axial moment", VGroup(*r[1][2:]))
        t.at("It spins with one", VGroup(*r[3][2:]))
        t.at("A single mission", callout("Different phases of one mission can be prolate and oblate.", CYAN, 27)(12.4).move_to([0, -2.85, 0]))

    def p_axi_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 2.0), eq(r"I = \mathrm{diag}(I_t,\ I_t,\ I_a)", size=60, color=AMBER), callout(MathTex(r"I_a > I_t", font_size=EQ, color=INK), OKAY, head="Oblate"), callout(MathTex(r"I_a < I_t", font_size=EQ, color=INK), ERR, head="Prolate"), gap=0.6)
        self.show([g[0]])
        t.at("It is oblate", g[1])
        t.at("prolate if", g[2])

    # -- 2 body frame -------------------------------------------------------------------------------------------------
    def p_body_1(self, t):
        self.g = self.ledger((-6.0, 6.2, -3.0, 2.3), eq(r"I_a\,\dot\omega_3 = (I_t - I_t)\,\omega_1\omega_2 = 0 \ \Rightarrow\ \omega_3 = \text{const.}", size=44), eq(r"\dot\omega_1 = -\lambda\,\omega_2,\qquad \dot\omega_2 = \lambda\,\omega_1", size=56, color=AMBER, cap="Transverse rates"), note("λ: constant from the two moments and the axial rate, derivation D5 of the lesson", DIM, 25), gap=0.85)
        self.show([])
        t.at("In the third equation", self.g[0])

    def p_body_2(self, t):
        t.at("The derivative of omega one", self.g[1])
        t.at("The constant lambda", self.g[2])

    def _circle(self):
        """Transverse rate of the satellite: hodograph."""
        p = Plot((-6.2, -0.9, -3.2, 2.7), (-4, 4), (-4, 4), "Rate about axis 1, deg/s", "Rate about axis 2, deg/s", [-3, 0, 3], [-3, 0, 3])
        return p

    def p_body_3(self, t):
        x, w, _ = motion(SAT, W_SAT, 60, 0.05)
        w = w / D
        p = self._circle()
        led = self.ledger((0.4, 6.75, -3.0, 2.3), eq(r"\omega_1^2 + \omega_2^2 = \text{const.}", size=EQ, cap="Magnitude of the transverse rate"), eq(r"\lambda", size=56, color=AMBER, cap="Body nutation rate"), callout("The angular momentum turns with the same rate.", CYAN), gap=0.6)
        k = int(9 / 0.05)
        self.show([p])
        t.at("The transverse rate keeps", Create(p.line(w[:721, 0], w[:721, 1], AMBER, 5)), led[0], rt=3)
        t.at("This rate is called", arrow2(p.at(0, 0), p.at(w[k // 2, 0], w[k // 2, 1]), INK, 5), led[1])
        t.at("The angular momentum turns", led[2])

    def p_body_4(self, t):
        x, w, _ = motion(SAT, W_SAT, 60, 0.05)
        per = 360 / abs(turn(w[:, 0], w[:, 1]) / 0.05)
        assert round(per, 2) == 36 and np.allclose(w[:, 2], 30 * D)
        w = w / D
        self.gp = p = Plot(self.FIG, (0, 60), (-4, 4), "Time, s", "Gyro rate, deg/s", [0, 12, 24, 36, 48, 60], [-3, 0, 3])
        led = self.ledger(self.TXT, label("Satellite after separation", CYAN, 26, weight="BOLD"), callout("3 °/s", INK, head="Transverse rate"), callout("36 s", AMBER, head="Period of the gyro signals"), callout("12 s", DIM, head="Period of the spin"), gap=0.5)
        self.show([p, led[0]])
        t.at("a transverse rate", led[1])
        t.at("Gyro one and gyro two", Create(p.line(x[::5], w[::5, 0], C1, 5)), p.tag("gyro 1", 38, 3.55, C1, RIGHT, 0.1, 22), Create(p.line(x[::5], w[::5, 1], C2, 5)), p.tag("gyro 2", 5, 3.55, C2, RIGHT, 0.1, 22), rt=2)
        t.at("The period is", led[2])
        t.at("one revolution", led[3])

    def p_body_5(self, t):
        a, b = motion(SAT, W_SAT, 60, 0.05), motion(KICK, W_KICK, 6, 0.01)
        assert turn(a[1][:, 0], a[1][:, 1]) > 0 > turn(b[1][:, 0], b[1][:, 1])
        pa = Plot((-6.75, -0.5, -2.0, 2.0), (0, 60), (-4, 4), "Time, s", "Gyro rate, deg/s", [0, 20, 40, 60], [-3, 0, 3], size=20)
        pb = Plot((0.4, 6.75, -2.0, 2.0), (0, 3), (-6.5, 6.5), "Time, s", "Gyro rate, deg/s", [0, 1, 2, 3], [-5, 0, 5], size=20)
        la, lb = label("Oblate: gyro 1 leads", OKAY, 26, weight="BOLD").move_to([-3.3, 2.5, 0]), label("Prolate: gyro 2 leads", ERR, 26, weight="BOLD").move_to([3.8, 2.5, 0])
        self.show([pa, pb])
        t.at("For the oblate", *[pa.line(a[0][::5], a[1][::5, i] / D, c, 5) for i, c in ((0, C1), (1, C2))])
        t.at("For the prolate", *[pb.line(b[0][:301:2], b[1][:301:2, i] / D, c, 5) for i, c in ((0, C1), (1, C2))])
        t.at("In the gyro data", la, lb, VGroup(label("gyro 1", C1, 24), label("gyro 2", C2, 24)).arrange(RIGHT, buff=0.8).move_to([0, -2.85, 0]))

    def p_body_6(self, t):
        tab = Table(["", "This course", "Markley and Crassidis"], [["Body nutation rate", r"$\lambda$", r"$\omega_p = -\lambda$"], ["Positive sense", "right-handed about +b₃", "left-handed about +b₃"], ["Motion", "identical", "identical"]], size=28, dy=1.0, width=13.0, colors={2: OKAY}).move_to([-6.3, 1.9, 0], aligned_edge=UP + LEFT)
        c = callout("Mixed conventions: attitude error that grows with time", ERR, 27)(12.6).move_to([0, -2.6, 0])
        self.show([tab.head])
        t.at("In this course", VGroup(*tab.r[0][:2]), VGroup(*tab.r[1][:2]))
        t.at("The reference book", VGroup(*tab.r[0][2:]), VGroup(*tab.r[1][2:]))
        t.at("Both descriptions are", tab.r[2])
        t.at("a mixed use", c)

    def p_body_7(self, t):
        a = [node(s, w, 1.15, c, at=(x, 0.9, 0), size=25) for s, w, c, x in (("Gyro telemetry", 2.9, FAINT, -5.25), ("Nutation period / spin period", 5.4, AMBER, -0.3), ("Inertia ratio", 2.6, OKAY, 5.1))]
        g = self.ledger((-6.0, 6.2, -2.9, -0.6), callout("Verification of the mass properties in orbit", CYAN, 28))
        self.show([a[0]])
        t.at("Their ratio depends", link(a[0], a[1]), a[1])
        t.at("the ratio of the two", link(a[1], a[2]), a[2])
        t.at("A few minutes", g[0])

    def p_body_8(self, t):
        J = (15.8, 15.8, 16.0)
        x, w, _ = motion(J, W_SAT, 60, 0.05)
        assert abs(turn(w[:, 0], w[:, 1])) / 0.05 < 0.5
        w = w / D
        p = Plot(self.FIG, (0, 60), (-4, 4), "Time, s", "Gyro rate, deg/s", [0, 12, 24, 36, 48, 60], [-3, 0, 3])
        led = self.ledger(self.TXT, eq(r"I_t = 15.8,\ \ I_a = 16", size=EQS, cap="Almost equal moments, kg m²"), callout("Transverse rate nearly constant", INK), callout("Risk: interpreted as gyro bias", ERR), gap=0.7)
        self.show([p, led[0]])
        t.at("The transverse rate is", Create(p.line(x[::5], w[::5, 0], C1, 5)), Create(p.line(x[::5], w[::5, 1], C2, 5)), p.tag("gyro 1", 3, 3.5, C1, RIGHT, 0.1, 22), p.tag("gyro 2", 3, -0.6, C2, RIGHT, 0.1, 22), led[1])
        t.at("can be confused", led[2])

    def p_body_9(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.0), eq(r"\omega_3 = \text{const.}", size=58, color=AMBER), eq(r"\dot\omega_1 = -\lambda\,\omega_2,\qquad \dot\omega_2 = \lambda\,\omega_1", size=58, color=AMBER), callout("Sign of λ: oblate or prolate", CYAN, 28), gap=0.75)
        self.show([g[0]])
        t.at("the transverse rate turns", g[1])
        t.at("Its sign", g[2])

    # -- 3 inertial frame -----------------------------------------------------------------------------------------------
    TH = 48 * D                                                                      # enlarged angles, prolate body
    BE = float(np.arctan(0.42 * np.tan(48 * DEGREES)))

    def _scene(self, at, scale, ph=-60 * DEGREES):
        v = View(-30, 14).at(at, scale)
        return v, tilt(self.TH, ph), tilt(self.TH - self.BE, ph)

    def p_space_1(self, t):
        v, b3, w = self._scene((-4.6, -1.9), 1.75)
        self.sv = v, b3, w
        plane = Polygon(v.p(np.zeros(3)), v.p([0, 0, 2.3]), v.p(2.3 * tilt(self.TH / 2, -60 * D)), v.p(2.3 * b3), stroke_width=0, fill_color=CYAN, fill_opacity=0.14)
        led = self.ledger((0.4, 6.75, -3.0, 2.3), eq(H + r"_N = \text{const.}", size=52, color=INK), callout(MathTex(r"\mathbf b_3,\ " + W + ",\\ " + H, font_size=EQ, color=INK), CYAN, head="Always in one plane"), note("Reason: question 1 of the lesson", DIM, 24), gap=0.6)
        self.show([])
        t.at("the motion of the spin axis", drum(v, b3, 0.3, 0.75), ray(v, b3, 2.3, C3, r"\mathbf b_3"))
        t.at("The angular momentum is", ray(v, [0, 0, 1], 2.4, INK, H), led[0])
        t.at("The axis of symmetry", ray(v, w, 2.2, AMBER, W), plane, led[1])
        t.at("The lesson asks", led[2])

    def p_space_2(self, t):
        v = View(-30, 14).at((-4.3, -2.3), 2.0)
        b3, w = tilt(self.TH, -60 * D), tilt(self.TH - self.BE, -60 * D)
        L = 2.1
        a = np.linalg.lstsq(np.stack([[0, 0, 1.0], b3], 1), L * w, rcond=None)[0]
        assert np.allclose(a[0] * np.array([0, 0, 1]) + a[1] * b3, L * w)
        o, h, c, e = v.p(np.zeros(3)), v.p([0, 0, a[0]]), v.p(a[1] * b3), v.p(L * w)
        led = self.ledger((0.4, 6.75, -3.0, 2.3), eq(W + r" = \dot\phi\,\hat{\mathbf h} + \dot\psi\,\mathbf b_3", size=56, color=AMBER), eq(r"\hat{\mathbf h} = " + H + r"/\|" + H + r"\|", size=EQ, cap="Direction of the angular momentum"), callout("Directions not perpendicular", ERR), gap=0.7)
        self.show([ray(v, [0, 0, 1], 2.35, INK, r"\hat{\mathbf h}"), ray(v, b3, 2.0, C3, r"\mathbf b_3"), ray(v, w, L, AMBER, W)])
        t.at("as a sum of two parts", led[0])
        t.at("The first part is", Line(o, h, color=CYAN, stroke_width=10), DashedLine(c, e, color=CYAN, stroke_width=3), led[1])
        t.at("the second part along", Line(o, c, color=OKAY, stroke_width=10), DashedLine(h, e, color=OKAY, stroke_width=3))
        t.at("The two directions are", led[2])

    def p_space_3(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(W + r" = \dot\phi\,\hat{\mathbf h} + \dot\psi\,\mathbf b_3", size=58, color=AMBER), callout("Motion of the axis of symmetry around H. Book: inertial nutation rate.", CYAN, 27, head="Inertial precession rate"), callout("Rotation of the body about its own axis", OKAY, 27, head="Relative spin rate"), note("Value of the precession rate: derivation D6 of the lesson", DIM, 25), gap=0.55)
        self.show([g[0]])
        t.at("The first is the rate", g[1])
        t.at("The second part", g[2], g[3])

    def p_space_4(self, t):
        v, b3, w = self._scene((-4.6, -1.9), 1.75)
        arc = VMobject(color=INK, stroke_width=4).set_points_as_corners([v.p(1.15 * tilt(a, -60 * D)) for a in np.linspace(0, self.TH, 30)])
        led = self.ledger((0.4, 6.75, -3.0, 2.3), eq(r"\cos\theta = \frac{I_a\,\omega_3}{\|" + H + r"\|}", size=60, color=AMBER, cap="Nutation angle"), eq(r"\sin\theta = \frac{I_t\,\omega_t}{\|" + H + r"\|}", size=46, cap="Transverse component"), callout("Constant", OKAY), gap=0.55)
        self.show([ray(v, [0, 0, 1], 2.4, INK, H), drum(v, b3, 0.3, 0.75), ray(v, b3, 2.3, C3, r"\mathbf b_3")])
        t.at("is the nutation angle", arc, MathTex(r"\theta", font_size=38, color=INK).move_to(v.p(1.42 * tilt(self.TH / 2, -60 * D))))
        t.at("The cosine of theta", led[0], led[1])
        t.at("All these quantities", led[2])

    def p_space_5(self, t):
        x, w, A = motion(SAT, W_SAT, 60, 0.05)
        th = nutation(SAT, w)
        b = A[:, 2]
        per = 360 / abs(turn(b[:, 0], b[:, 1]) / 0.05)
        h = np.array(SAT) * w[0]
        assert np.allclose(np.einsum("nji,nj->ni", A, np.array(SAT) * w), [0, 0, H_SAT], atol=1e-6)
        assert round(h[0], 2) == 0.63 and round(h[2], 2) == 8.38 and round(th[0], 1) == 4.3 and np.ptp(th) < 1e-6 and round(per) == 9
        p = Plot((-6.2, -0.9, -3.2, 2.7), (-6, 6), (-6, 6), "Direction along n₁, deg", "Direction along n₂, deg", [-4, 0, 4], [-4, 0, 4])
        X = np.degrees(np.arcsin(b[:, :2]))
        led = self.ledger((0.4, 6.75, -3.0, 2.3), eq(r"H_t = 0.63,\ \ H_3 = 8.38\ \mathrm{N\,m\,s}", size=EQS, cap="Oblate satellite"), eq(r"\theta = 4.3^\circ", size=54, color=AMBER), callout("9 s", CYAN, head="Period around H"), gap=0.65)
        n = int(9 / 0.05) + 1
        self.show([p, p.dots([0], [0], INK, 0.1), p.tag("H", 0, 0, INK, RIGHT, 0.2, 24)])
        t.at("The transverse component", led[0])
        t.at("The nutation angle is", led[1], p.dots([X[0, 0]], [X[0, 1]], C3, 0.1))
        t.at("The axis of symmetry", Create(p.line(X[:n, 0], X[:n, 1], C3, 5)), p.tag("spin axis", X[n // 8, 0], X[n // 8, 1], C3, UP + RIGHT, 0.15, 24), led[2], rt=2)

    def p_space_6(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout(MathTex(r"\tan\theta = \frac{I_t\,\omega_t}{I_a\,\omega_3}", font_size=50, color=INK), OKAY, head="Nutation angle: axis of symmetry and H"), callout(MathTex(r"\tan\beta = \frac{\omega_t}{\omega_3}", font_size=50, color=INK), ERR, head="Different angle: axis of symmetry and ω"), gap=0.8)
        self.show([g[0]])
        t.at("This second angle", g[1])

    def p_space_7(self, t):
        w = np.array(W_KICK)
        th, be = nutation(KICK, w), np.degrees(np.arctan2(w[0], w[2]))
        assert round(th, 1) == 3.0 and round(be, 1) == 0.8 and 3.6 < th / be < 4
        p = Plot(self.FIG, (0, 10), (0, 6.5), "Transverse rate, deg/s", "Angle from the axis of symmetry, deg", [0, 2, 4, 5, 6, 8, 10], [0, 1, 2, 3, 4, 5, 6])
        x = np.linspace(0, 10, 50)
        led = self.ledger(self.TXT, label("Kick stage, spin 360 °/s", CYAN, 26, weight="BOLD"), callout("0.8°", ERR, 30, head="Angular velocity, β"), callout("3.0°", OKAY, 30, head="Angular momentum, θ"), gap=0.65)
        self.show([p, led[0]])
        t.at("gives an angle of", Create(p.line(x, np.degrees(np.arctan(x / 360)), ERR, 5)), p.dots([5], [be], INK, 0.1), led[1])
        t.at("The nutation angle is", Create(p.line(x, nutation(KICK, np.stack([x, 0 * x, 360 + 0 * x], 1)), OKAY, 5)), p.dots([5], [th], INK, 0.1), led[2])

    def p_space_8(self, t):
        assert nutation(SAT, np.array([3 * D, 0, -30 * D])) > 90
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), callout(MathTex(r"\theta = \arccos\left(I_a\,\omega_3\,/\,\|" + H + r"\|\right)", font_size=42, color=INK), ERR, head="Inaccurate at small angles, argument can exceed 1"), callout(MathTex(r"\theta = \mathrm{atan2}\!\left(\sqrt{H_1^2 + H_2^2},\ H_3\right)", font_size=42, color=INK), OKAY, head="Accurate for all angles"), callout(MathTex(r"\omega_3 < 0 \ \Rightarrow\ \theta > 90^\circ", font_size=EQ, color=INK), CYAN, head="Negative spin rate"), gap=0.4)
        self.show([])
        t.at("the inverse cosine", g[0])
        t.at("A two-argument", g[1])
        t.at("a negative spin rate", g[2])

    def p_space_9(self, t):
        g = self.ledger((-5.8, 5.8, -2.5, 2.0), eq(W + r" = \dot\phi\,\hat{\mathbf h} + \dot\psi\,\mathbf b_3", size=60, color=AMBER), eq(r"\cos\theta = \frac{I_a\,\omega_3}{\|" + H + r"\|} = \text{const.}", size=60, color=AMBER), gap=0.9)
        self.show([g[0]])
        t.at("This angle follows", g[1])

    # -- 4 cones ------------------------------------------------------------------------------------------------------------
    def _cones(self, ph=-60 * DEGREES):
        v = View(-30, 14).at((-3.3, -2.4), 1.6)
        b3, w = tilt(self.TH, ph), tilt(self.TH - self.BE, ph)
        return v, b3, w, cone(v, b3, self.BE, 2.0, C3), cone(v, [0, 0, 1], self.TH - self.BE, 2.0, DIM)

    def p_cones_1(self, t):
        v, b3, w, cb, cs = self._cones()
        self.cb, self.cs = cb, cs
        self.cl = led = self.ledger((1.2, 6.75, -3.0, 2.3), callout("Path of ω in the body frame", C3, head="Body cone"), callout("Path of ω in the inertial frame", DIM, head="Space cone"), callout("Rolling without slipping", OKAY, head="Contact line: ω"), gap=0.6)
        self.show([ray(v, b3, 2.5, C3, r"\mathbf b_3"), ray(v, w, 2.35, AMBER, W)])
        t.at("It describes a cone", cb, led[0])

    def p_cones_2(self, t):
        v = View(-30, 14).at((-3.3, -2.4), 1.6)
        t.at("the angular velocity turns around the angular", ray(v, [0, 0, 1], 2.45, INK, H))
        t.at("It describes a second", self.cs, self.cl[1])

    def p_cones_3(self, t):
        t.at("The body cone therefore", self.cl[2])

    def p_cones_4(self, t):
        ph = ValueTracker(-60 * D)
        v = View(-30, 14).at((-3.3, -2.4), 1.6)

        def pic():
            _, b3, w, cb, cs = self._cones(ph.get_value())
            return VGroup(cs, ray(v, [0, 0, 1], 2.45, INK, H), cb, ray(v, b3, 2.5, C3, r"\mathbf b_3"), ray(v, w, 2.35, AMBER, W))
        m = always_redraw(pic)
        led = self.ledger((1.2, 6.75, -3.0, 2.3), label("Prolate body", CYAN, 27, weight="BOLD"), eq(r"\theta = \beta + \alpha", size=52, color=AMBER, cap="Nutation angle"), note("β: body cone, α: space cone", INK, 25), callout("Interactive figure of the lesson", DIM, head="Oblate body"), gap=0.55)
        self.show([led[0]])
        self.add(m)
        t.at("a prolate body", ph.animate.set_value(-60 * D + 1.6 * PI), rt=4)
        t.at("the axis of symmetry is farther", led[1], led[2])
        t.at("In the oblate case", led[3])
        m.clear_updaters()

    def p_cones_5(self, t):
        w = np.array(W_KICK)
        h = np.array(KICK) * w
        al = np.degrees(np.arccos(h @ w / norm(h) / norm(w)))
        be = np.degrees(np.arctan2(w[0], w[2]))
        assert round(al, 1) == 2.2 and round(be, 1) == 0.8 and np.isclose(al + be, nutation(KICK, w))
        tab = Table(["Kick stage", "Half angle"], [["Body cone", "0.8°"], ["Space cone", "2.2°"], ["Sum: nutation angle", "3.0°"]], size=31, dy=1.0, width=9.4, colors={2: OKAY}).move_to([-4.7, 1.8, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("the body cone has", tab.r[0])
        t.at("the space cone", tab.r[1])
        t.at("Their sum is", tab.r[2])

    def p_cones_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.5, 2.0), callout("Fixed in the spacecraft", C3, 29, head="Body cone"), callout("Fixed in inertial space", DIM, 29, head="Space cone"), callout("Contact along ω, no slipping", OKAY, 29), gap=0.65)
        self.show([g[0]])
        t.at("the space cone is", g[1])
        t.at("They touch along", g[2])

    # -- 5 closed form ----------------------------------------------------------------------------------------------------------
    def p_exact_1(self, t):
        self.g = self.ledger((-6.0, 6.2, -3.0, 2.3), eq(r"\Delta\phi = \dot\phi\,t,\qquad \Delta\psi = \dot\psi\,t", size=56, color=AMBER, cap="Angles linear in time"), label("Three factors of the attitude", CYAN, 27, weight="BOLD"), bullet("Initial attitude", size=28), bullet("Rotation about the angular momentum, fixed in the inertial frame", size=28), bullet("Rotation about the axis of symmetry, fixed in the body frame", size=28), callout("Order of the factors: task of the lesson", DIM, 27), gap=0.4)
        self.show([self.g[0]])

    def p_exact_2(self, t):
        t.at("a product of three", self.g[1])
        t.at("One is the initial", self.g[2])
        t.at("one is the rotation about the angular", self.g[3])
        t.at("one is the rotation about the axis", self.g[4])
        t.at("The order of", self.g[5])

    def p_exact_3(self, t):
        a = node("Simulator, general inertia tensor", 4.6, 1.1, at=(-4.2, 1.2, 0), size=24)
        b = node("Closed solution", 4.6, 1.1, OKAY, at=(-4.2, -0.8, 0), size=24)
        c = node("Attitude error", 3.0, 1.1, AMBER, at=(3.4, 0.2, 0), size=24)
        led = self.ledger((-6.5, 6.2, -3.0, -2.0), callout("Exact reference for the complete attitude", OKAY, 28))
        self.show([a])
        t.at("The axisymmetric free motion", b, link(a, c), link(b, c), c)
        t.at("with an exact reference", led[0])

    @staticmethod
    @lru_cache(None)
    def _errors():
        ref = motion(SAT, W_SAT, 1000, 0.1)[2][-1]
        return {h: float(between(motion(SAT, W_SAT, 1000, h)[2][-1], ref)) for h in (0.25, 0.5, 1.0, 2.0)}

    def p_exact_4(self, t):
        e = self._errors()
        assert round(e[1.0], 1) == 1.2 and round(e[0.5], 2) == 0.08
        self.ep = p = Plot(self.FIG, (-1, 1), (-3, 2), "Step size, s", "Attitude error after 1,000 s, deg", [-1, 0, 1], [-3, -2, -1, 0, 1, 2], logx=True, logy=True)
        self.el = led = self.ledger(self.TXT, label("Runge-Kutta, fourth order", CYAN, 26, weight="BOLD"), callout("1.2°", AMBER, head="Step 1 s"), callout("0.08°", AMBER, head="Step 0.5 s"), callout("Factor 16", OKAY, head="Step halved"), gap=0.5)
        self.show([p])
        t.at("A Runge-Kutta method", led[0], p.dots(list(e), list(e.values()), AMBER, 0.1))
        t.at("With a step of one", led[1])
        t.at("With half a second", led[2])

    def p_exact_5(self, t):
        e = self._errors()
        assert 15 < e[1.0] / e[0.5] < 17
        x = np.array([0.2, 3.0])
        t.at("as expected for", Create(self.ep.line(x, e[1.0] * x ** 4, OKAY, 4, dash=True)), self.el[3])

    def p_exact_6(self, t):
        a, b = motion(SAT, W_SAT, 10, 0.01), motion(SAT, W_SAT, 10, 0.01, -1)
        assert np.allclose(a[1], b[1])
        e = between(a[2], b[2])
        assert e[300] > 100
        p = Plot(self.FIG, (0, 10), (0, 180), "Time, s", "Error, deg", [0, 2, 4, 6, 8, 10], [0, 45, 90, 135, 180])
        led = self.ledger(self.TXT, label("Wrong sign in the kinematics", CYAN, 25, weight="BOLD"), callout("Correct", OKAY, head="Body rates, nutation angle"), callout("Wrong after a few seconds", ERR, head="Attitude"), gap=0.65)
        self.show([p])
        t.at("A simulator can have", led[0])
        t.at("The nutation angle and", Create(p.line(a[0][::10], np.abs(nutation(SAT, a[1]) - nutation(SAT, b[1]))[::10], OKAY, 6)), led[1])
        t.at("the attitude is completely", Create(p.line(a[0][::5], e[::5], ERR, 5)), led[2])

    def p_exact_7(self, t):
        tab = Table(["Principal moments", "Rates", "Nutation angle"], [["Two equal", "sine and cosine", "constant"], ["Three different", "Jacobian elliptic functions", "variable"]], size=29, dy=1.05, width=12.6, colors={0: OKAY, 1: AMBER}).move_to([-6.3, 1.5, 0], aligned_edge=UP + LEFT)
        self.show([tab.head, tab.r[0]])
        t.at("For three different", tab.r[1])

    def p_exact_8(self, t):
        J = (11.76, 12.24, 16.0)
        a, b = motion(J, W_SAT, 1000, 0.25), motion(SAT, W_SAT, 1000, 0.25)
        th, e = nutation(J, a[1]), between(a[2], b[2])
        assert round(th.min(), 1) == 4.2 and round(th.max(), 1) == 4.6 and round(e.max(), 1) == 2.7
        p = Plot(self.FIG, (0, 1000), (0, 5), "Time, s", "Angle, deg", [0, 250, 500, 750, 1000], [0, 1, 2, 3, 4, 5])
        led = self.ledger(self.TXT, eq(r"I_1 = 11.8,\ \ I_2 = 12.2", size=EQS, cap="Transverse moments, kg m²"), callout("4.2° to 4.6°", C3, head="Nutation angle"), callout("2.7° after 1,000 s", ERR, head="Attitude difference"), gap=0.65)
        self.show([p])
        t.at("so that the transverse", led[0])
        t.at("The nutation angle then", Create(p.line(a[0][::8], th[::8], C3, 2)), led[1])
        t.at("The attitude differs", Create(p.line(a[0][::8], e[::8], ERR, 3)), led[2])

    def p_exact_9(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 1.9), callout("Three rotations, angles linear in time", AMBER, 29, head="Closed-form attitude"), callout("Verification of an attitude simulator", OKAY, 29, head="Exact reference"), gap=0.7)
        self.show([g[0]])
        t.at("It is an exact", g[1])

    # -- 6 stiffness ----------------------------------------------------------------------------------------------------------------
    def p_stiff_1(self, t):
        o = np.array([-5.6, -2.3, 0])
        h0, h1 = o + np.array([0, 4.0, 0]), o + np.array([1.5, 3.9, 0])
        self.sled = led = self.ledger((-0.6, 6.75, -3.0, 2.3), eq(r"\left.\frac{d" + H + r"}{dt}\right|_N = " + TAU, size=56, color=AMBER), callout(MathTex(r"\Delta" + H + r" \parallel " + TAU, font_size=EQ, color=INK), CYAN, head="Direction of the torque vector"), eq(r"\dot\vartheta = \frac{\|" + TAU + r"\|}{\|" + H + r"\|}", size=56, color=AMBER, cap="Drift rate"), gap=0.55)
        self.show([VGroup(arrow2(o, h0, INK, 6), MathTex(H + "(t)", font_size=34, color=INK).next_to(h0, UP, buff=0.1))])
        t.at("The torque is", led[0])
        t.at("the angular momentum changes in", arrow2(h0, h1, AMBER, 6), MathTex(TAU + r"\,\Delta t", font_size=34, color=AMBER).move_to(h0 + np.array([1.0, 0.32, 0])), led[1])
        t.at("only the direction", arrow2(o, h1, C3, 6), MathTex(H + r"(t + \Delta t)", font_size=34, color=C3).next_to(h1, RIGHT, buff=0.12))

    def p_stiff_2(self, t):
        t.at("is the torque divided", self.sled[2])

    def p_stiff_3(self, t):
        x = np.linspace(0, 3600, 200)
        free = 0.5 * 1e-5 / 12 * x ** 2 / D
        self.drift = 1e-5 / H_SAT * x / D
        assert round(free[-1]) == 309 and round(self.drift[-1], 2) == 0.25
        self.sp = p = Plot(self.FIG, (0, 60), (-3, 3), "Time, min", "Angle, deg", [0, 15, 30, 45, 60], [-3, -2, -1, 0, 1, 2, 3], logy=True)
        self.sl = led = self.ledger(self.TXT, label("Disturbance torque 10 µN m", CYAN, 26, weight="BOLD"), callout("309° after one hour", ERR, head="No spin"), callout("0.25° after one hour", OKAY, head="Spin 30 °/s"), callout("5.9° after one day", OKAY), gap=0.5)
        self.show([p, led[0]])
        t.at("Without spin", Create(p.line(x[2:] / 60, free[2:], ERR, 5)))
        t.at("After one hour", led[1])

    def p_stiff_4(self, t):
        x = np.linspace(0, 3600, 200)
        assert round(1e-5 / H_SAT * 86400 / D, 1) == 5.9
        t.at("the direction of the angular", Create(self.sp.line(x[15:] / 60, self.drift[15:], OKAY, 5)), self.sl[2])
        t.at("it reaches", self.sl[3])

    def p_stiff_5(self, t):
        need = 1e-5 * 86400 / D
        assert 49 < need < 50 and 29 < need / 16 / D / 6 < 30
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"H \ \ge\ \frac{\tau\,T}{\vartheta_{\max}} = \frac{10^{-5} \cdot 86\,400}{\pi/180} = 50\ \mathrm{N\,m\,s}", size=52, color=AMBER, cap="Drift below 1° per day"), callout("30 revolutions per minute instead of 5", CYAN, 28, head="Required spin of the satellite"), gap=0.9)
        self.show([])
        t.at("If the drift", g[0])
        t.at("The oblate satellite", g[1])

    def p_stiff_6(self, t):
        T = np.pi / 2 * H_SAT / 0.01
        assert round(T / 60) == 22
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\Delta t = \frac{H\,\Delta\vartheta}{\tau} = \frac{8.4 \cdot \pi/2}{0.010} = 1\,320\ \mathrm s = 22\ \mathrm{min}", size=50, color=AMBER, cap="Rotation of the spin axis by 90° with 10 mN m"), callout("High spin rate or frequent pointing manoeuvres", ERR, 28, head="Conflicting requirements"), gap=0.9)
        self.show([])
        t.at("A thruster torque", g[0])
        t.at("A high spin rate", g[1])

    def p_stiff_7(self, t):
        tab = Table(["Design", "Rotating part", "Pointed part"], [["Spin-stabilised", "entire spacecraft", "none"], ["Dual-spin", "main body", "platform with antenna"], ["Momentum bias", "wheel", "main body"]], size=29, dy=1.0, width=12.4).move_to([-6.2, 1.9, 0], aligned_edge=UP + LEFT)
        c = callout("Drift relation: total angular momentum", CYAN, 27)(12.4).move_to([0, -2.6, 0])
        self.show([tab.head, tab.r[0]])
        t.at("In a dual-spin", tab.r[1])
        t.at("In a momentum-bias", tab.r[2])
        t.at("The drift relation", c)

    def p_stiff_8(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.1), eq(r"\Delta" + H + r"_N = " + TAU + r"_N\,\Delta t,\qquad \dot\vartheta = \frac{\|" + TAU + r"\|}{\|" + H + r"\|}", size=54, color=AMBER), callout("Stability against disturbances", OKAY, 28), callout("Slow manoeuvres", ERR, 28), gap=0.65)
        self.show([g[0]])
        t.at("This gives stability", g[1])
        t.at("makes manoeuvres", g[2])

    # -- 7 impulse ---------------------------------------------------------------------------------------------------------------------
    DH = (90 * 5 * DEGREES, 0.0, 0.0)
    HALF = 936                                                                         # steps of 2 ms: half a period

    @staticmethod
    def _track(kicks, T=8):
        x, w, A = motion(KICK, (0, 0, 360 * D), T, 0.002, 1, kicks)
        return x, w, np.degrees(np.arcsin(A[:, 2, :2])), np.degrees(np.arccos(np.clip(A[:, 2, 2], -1, 1)))

    def p_imp_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), label("Short transverse impulse", CYAN, 28, weight="BOLD"), callout("Angular momentum changes", AMBER, 28, head="During the impulse"), callout("Attitude unchanged", CYAN, 28, head="During the impulse"), callout("Spin axis and angular momentum differ in direction.", ERR, 28, head="After the impulse"), gap=0.5)
        self.show([g[0]])
        t.at("During the impulse", g[1])
        t.at("the attitude has no", g[2])
        t.at("After the impulse", g[3])

    def _map(self):
        return Plot((-6.75, -0.3, -3.2, 2.7), (-2, 8), (-4, 4), "Direction along n₁, deg", "Direction along n₂, deg", [0, 3, 6], [-3, 0, 3])

    def p_imp_2(self, t):
        x, w, X, a = self._track(((0, self.DH),))
        th = nutation(KICK, w)
        per = 360 / abs(turn(X[:, 0] - th[1], X[:, 1]) / 0.002)
        assert round(self.DH[0], 1) == 7.9 and round(th[1], 1) == 3.0 and round(per, 1) == 3.7 and round(a.max()) == 6
        n = int(per / 0.002) + 1
        self.ip = p = self._map()
        self.il = led = self.ledger((0.9, 6.75, -3.0, 2.3), callout("7.9 N m s", INK, head="Transverse impulse"), callout("3.0°", AMBER, head="Tilt of the angular momentum"), callout("3.7 s", C3, head="Period of the spin axis"), callout("6.0°", ERR, head="Maximum deviation"), gap=0.4)
        self.show([p, p.dots([0], [0], C3, 0.1), p.tag("start", 0, 0, C3, LEFT, 0.15, 23)])
        t.at("The kick stage", led[0])
        t.at("The angular momentum tilts", arrow2(p.at(0, 0), p.at(2.98, 0), AMBER, 5), p.dots([2.98], [0], AMBER, 0.1), p.tag("H", 2.98, 0, AMBER, UP, 0.2, 24), led[1])
        t.at("The spin axis then", Create(p.line(X[:n:10, 0], X[:n:10, 1], C3, 5)), led[2], rt=3)

    def p_imp_3(self, t):
        t.at("a maximum deviation", self.ip.dots([5.96], [0], ERR, 0.11), self.il[3])

    def p_imp_4(self, t):
        a = 2.98 * D
        assert round(500 * np.sin(a) * np.cos(a)) == 26 and 1 - np.cos(a) ** 2 < 0.01
        o = np.array([-6.0, -1.9, 0])
        e = o + 6.2 * RIGHT
        f = o + 6.2 * np.array([np.cos(12 * D), np.sin(12 * D), 0])
        led = self.ledger((1.6, 6.75, -3.0, 2.3), callout("26 m/s", ERR, 30, head="Lateral velocity"), callout("below 1 %", OKAY, 30, head="Loss in the intended direction"), callout("Correction with propellant of the satellite", AMBER), gap=0.6)
        self.show([VGroup(arrow2(o, e, DIM, 5), label("intended direction", DIM, 23).next_to(e, DOWN, buff=0.15).shift(1.4 * LEFT)), VGroup(arrow2(o, f, AMBER, 6), label("500 m/s along H", AMBER, 23).move_to(o + np.array([2.4, 1.05, 0])))])
        t.at("a lateral velocity", arrow2([f[0], o[1], 0], f, ERR, 5), led[0])
        t.at("The loss along", led[1])
        t.at("it has to be corrected", led[2])

    def p_imp_5(self, t):
        x, w, X, a = self._track(((0, self.DH), (self.HALF, self.DH)))
        k = self.HALF
        th = nutation(KICK, w)
        assert th[k + 1:].max() < 0.02 and 5.9 < a[k + 100:].min() and a.max() < 6
        p = self._map()
        led = self.ledger((0.9, 6.75, -3.0, 2.3), label("Two equal impulses", CYAN, 26, weight="BOLD"), callout("Half a period", INK, head="Interval"), callout("6.0°", AMBER, head="Rotation of the spin axis"), callout("removed", OKAY, head="Nutation"), gap=0.5)
        self.show([p, led[0], p.dots([0], [0], C3, 0.1), arrow2(p.at(0, 0), p.at(2.98, 0), AMBER, 5), p.dots([2.98], [0], AMBER, 0.1)])
        t.at("If a second equal", Create(p.line(X[:k:10, 0], X[:k:10, 1], C3, 5)), led[1])
        t.at("the angular momentum moves", arrow2(p.at(2.98, 0), p.at(5.96, 0), AMBER, 5), p.dots([5.96], [0], AMBER, 0.12), p.tag("H and spin axis", 5.6, 0, INK, UP, 0.25, 23))
        t.at("The spin axis has turned", led[2])
        t.at("the nutation is removed", led[3])

    def p_imp_6(self, t):
        f = np.array([0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3])
        r = [nutation(KICK, self._track(((0, self.DH), (int(round(q * self.HALF)), self.DH)), 3)[1])[-1] for q in f]
        assert r[3] < 0.02 and all(round(r[i], 1) == 0.9 for i in (2, 4))
        p = Plot(self.FIG, (0.7, 1.3), (0, 3), "Interval, relative to half a period", "Remaining nutation angle, deg", [0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3], [0, 1, 2, 3])
        led = self.ledger(self.TXT, callout("below 0.02°", OKAY, head="Correct interval"), callout("0.9°", ERR, head="Interval with 10 % error"), callout("Verify the inertia ratio in orbit", CYAN), gap=0.65)
        self.show([p])
        t.at("the remaining nutation", p.dots([1.0], [r[3]], OKAY, 0.12), led[0])
        t.at("With an error of", p.line(f[:4], r[:4], ERR, 4), p.line(f[3:], r[3:], ERR, 4), p.dots([0.9, 1.1], [r[2], r[4]], ERR, 0.12), led[1])
        t.at("This is another", led[2])

    def p_imp_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.5, 2.0), callout("Tilts the angular momentum and starts a nutation", AMBER, 29, head="Transverse impulse"), callout(MathTex(r"2\,\theta", font_size=50, color=INK), ERR, head="Peak deviation of the spin axis"), gap=0.8)
        self.show([g[0]])
        t.at("The peak deviation", g[1])

    # -- 8 damping -----------------------------------------------------------------------------------------------------------------------
    def p_damp_1(self, t):
        x = np.linspace(0, 90, 100)
        E = lambda J: (np.cos(x * D) ** 2 / J[2] + np.sin(x * D) ** 2 / J[0]) * J[2]                                    # noqa: E731
        self.dp = p = Plot(self.FIG, (0, 90), (0, 1.6), "Nutation angle, deg", "Energy relative to the pure spin", [0, 30, 60, 90], [0, 0.5, 1.0, 1.5])
        self.dE = x, E(SAT), E(KICK)
        self.dl = led = self.ledger(self.TXT, eq(r"T = \frac{H^2}{2}\left(\frac{\cos^2\theta}{I_a} + \frac{\sin^2\theta}{I_t}\right)", size=37, color=AMBER), callout("Nutation decreases", OKAY, head="Oblate, with dissipation"), callout("Nutation increases", ERR, head="Prolate, with dissipation"), gap=0.65)
        self.show([p])
        t.at("the kinetic energy depends", led[0])

    def p_damp_2(self, t):
        x, a, b = self.dE
        t.at("For an oblate", Create(self.dp.line(x, a, OKAY, 5)), self.dp.tag("oblate", 60, a[66], OKAY, UP, 0.2, 23))
        t.at("Dissipation therefore", self.dl[1])
        t.at("For a prolate", Create(self.dp.line(x, b, ERR, 5)), self.dp.tag("prolate", 60, b[66], ERR, UP + RIGHT, 0.15, 23))
        t.at("Dissipation increases", self.dl[2])

    def p_damp_3(self, t):
        T = 0.5 * float(np.array(SAT) @ np.array(W_SAT) ** 2)
        ex = T - H_SAT ** 2 / 2 / 16
        assert round(ex * 1e3) == 4 and round(T, 1) == 2.2
        tab = Table(["Oblate satellite, θ = 4.3°", "Energy"], [["Rotation, total", "2.2 J"], ["Share of the nutation", "0.004 J"]], size=31, dy=1.05, width=9.8, colors={1: AMBER}).move_to([-4.9, 1.6, 0], aligned_edge=UP + LEFT)
        c = callout("A small passive device is sufficient.", OKAY, 28)(9.8).move_to([0, -2.0, 0])
        self.show([tab.head])
        t.at("contains only four", tab.r[1])
        t.at("The total rotational", tab.r[0])
        t.at("A small passive device", c)

    def p_damp_4(self, t):
        c = np.array([-4.1, -0.2, 0])
        ring = VGroup(Circle(radius=2.0, color=DIM, stroke_width=4).move_to(c), Circle(radius=1.6, color=DIM, stroke_width=4).move_to(c))
        fluid = Circle(radius=1.8, color=C1, stroke_width=30, stroke_opacity=0.55).move_to(c)
        led = self.ledger((-0.4, 6.75, -3.0, 2.3), label("Viscous ring damper", CYAN, 27, weight="BOLD"), bullet("Nutation accelerates the ring."), bullet("The fluid lags behind."), bullet("Friction converts energy into heat."), callout("Space Technology 5 (NASA)", DIM, head="Example"), gap=0.5)
        self.show([ring, led[0]])
        t.at("completely filled", fluid, label("fluid", C1, 24).move_to(c))
        t.at("The nutation accelerates", led[1])
        t.at("the fluid lags", led[2])
        t.at("the friction converts", led[3])
        t.at("The Space Technology", led[4])

    def p_damp_5(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout("Surface tension holds the fluid, damping lost", ERR, 28, head="Gas bubble in the ring"), callout("Complete filling, bellows for the thermal expansion", OKAY, 28, head="Common design"), gap=0.8)
        self.show([])
        t.at("If a gas bubble", g[0])
        t.at("The ring is therefore", g[1])

    @staticmethod
    @lru_cache(None)
    def _sink(J, w, k, T, h=0.05):
        """Nutation angle with internal damping (|H| constant, energy decreases)."""
        J = np.array(J)
        y = J * np.array(w)

        def f(x):
            c = np.cross(x, x / J)
            return c + k * np.cross(x, c)
        out = []
        for _ in range(int(T / h) + 1):
            out.append(np.degrees(np.arctan2(np.hypot(y[0], y[1]), y[2])))
            a = f(y)
            b = f(y + h / 2 * a)
            c = f(y + h / 2 * b)
            y = y + h / 6 * (a + 2 * b + 2 * c + f(y + h * c))
        return np.arange(len(out)) * h, np.array(out)

    def p_damp_6(self, t):
        x, a = self._sink(KICK, W_KICK, 1e-5, 900, 0.03)
        assert a[0] < 3 and np.all(np.diff(a) > -1e-6) and a[-1] > 60
        p = Plot(self.FIG, (0, 15), (0, 95), "Time, min", "Nutation angle, deg", [0, 5, 10, 15], [0, 30, 60, 90])
        led = self.ledger(self.TXT, label("Kick stage, coast phase", CYAN, 26, weight="BOLD"), callout("Liquid propellant", ERR, head="Source of dissipation"), callout("Assumed damping", DIM, head="Time scale"), gap=0.65)
        self.show([p, led[0]])
        t.at("Liquid propellant is", led[1])
        t.at("The plot shows", Create(p.line(x[::100] / 60, a[::100], ERR, 5)))
        t.at("the time scale", led[2])

    def p_damp_7(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), label("Countermeasures", CYAN, 27, weight="BOLD"), bullet("Short coast phase", size=28), bullet("Active nutation control with thrusters", size=28), bullet("Larger axial moment", size=28), callout("Inertia ratio with uncertainty, all fill levels and deployment states", AMBER, 28, head="Review"), gap=0.45)
        self.show([g[0]])
        t.at("a short coast", g[1])
        t.at("an active nutation", g[2])
        t.at("a mass distribution", g[3])
        t.at("For the review", g[4])

    def p_damp_8(self, t):
        tab = Table(["Spacecraft", "Effect of energy dissipation", "Passive damper"], [["Oblate", "nutation decreases", "suitable"], ["Prolate", "nutation increases", "not suitable"]], size=30, dy=1.05, width=12.6, colors={0: OKAY, 1: ERR}).move_to([-6.3, 1.4, 0], aligned_edge=UP + LEFT)
        self.show([tab.head, tab.r[0]])
        t.at("increases the nutation", tab.r[1])

    # -- summary ----------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.sum = self.ledger((-6.75, 6.75, -3.2, 2.5), eq(r"\omega_3 = \text{const.},\qquad \dot\omega_1 = -\lambda\,\omega_2,\qquad \dot\omega_2 = \lambda\,\omega_1", size=38, cap="Body frame"), eq(W + r" = \dot\phi\,\hat{\mathbf h} + \dot\psi\,\mathbf b_3,\qquad \cos\theta = \frac{I_a\,\omega_3}{\|" + H + r"\|}", size=38, color=AMBER, cap="Inertial frame"), eq(r"\dot\vartheta = \frac{\|" + TAU + r"\|}{\|" + H + r"\|}", size=38, cap="Drift with a transverse torque"), note("Energy dissipation removes the nutation of an oblate body only.", INK, 26), gap=0.4)
        self.show([])
        t.at("the axial rate is", self.sum[0])

    def p_recap_2(self, t):
        t.at("the axis of symmetry moves", self.sum[1])

    def p_recap_3(self, t):
        t.at("A torque turns", self.sum[2])
        t.at("energy dissipation removes", self.sum[3])

    def p_recap_4(self, t):
        g = self.ledger((-5.8, 6.2, -2.8, 2.2), label("Work in the lesson", CYAN, 29, weight="BOLD"), bullet("Body nutation rate, precession rate, nutation angle", size=28), bullet("Closed solution for rates and attitude", size=28), bullet("Derivation D5: body nutation rate", size=28), bullet("Derivation D6: inertial precession rate", size=28), bullet("Automatic test over 1,000 s", size=28), gap=0.42)
        self.show([g[0]])
        t.at("you implement", g[1])
        t.at("the closed solution", g[2])
        t.at("The two paper", g[3], g[4])
        t.at("The automatic test", g[5])

    def p_recap_5(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 1.9), label("Next lecture", CYAN, 27, weight="BOLD"), note("2.4  Numerics and the gravity-gradient torque", size=36), bullet("Integration of rate and attitude", size=28), bullet("Step size", size=28), bullet("Gravity gradient torque", size=28), gap=0.45)
        self.show([g[0], g[1]])
        t.at("the numerical integration", g[2])
        t.at("the selection of", g[3])
        t.at("the gravity gradient", g[4])
