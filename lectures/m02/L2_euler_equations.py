"""m02.L2 Euler's equations and spin stability: the pictures (script: L2_euler_equations.script.md)."""

from functools import lru_cache

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
W = r"\boldsymbol\omega"
H = r"\mathbf H"
TAU = r"\boldsymbol\tau"
INERTIA = np.array([[143.6, 0, 0], [0, 36.2, -24], [0, -24, 132.8]])                    # satellite of lecture 2.1
J = np.array([10.0, 14.0, 18.0])                                                       # small spinning spacecraft
SPIN = 30 * D


def rk4(f, y, h):
    a = f(y)
    b = f(y + h / 2 * a)
    c = f(y + h / 2 * b)
    return y + h / 6 * (a + 2 * b + 2 * c + f(y + h * c))


@lru_cache(None)
def free(axis, eps=0.01, T=240, h=0.1):
    """Body rates of the free motion (n, 3), one row every h seconds."""
    w = np.full(3, eps * SPIN)
    w[axis] = SPIN
    out = [w]
    for _ in range(int(round(T / h))):
        out.append(rk4(lambda x: np.cross(J * x, x) / J, out[-1], h))
    return np.array(out)


@lru_cache(None)
def damped(k, T=1500, h=0.25):
    """Unit angular momentum in the body frame, spin about the minor axis with 2 deg deviation, damping constant k."""
    H0 = J[0] * SPIN
    y = H0 * np.array([np.cos(2 * D), 0.6 * np.sin(2 * D), 0.8 * np.sin(2 * D)])

    def f(x):
        c = np.cross(x, x / J)
        return c + k * np.cross(x, c)
    out = [y]
    for _ in range(int(round(T / h))):
        out.append(rk4(f, out[-1], h))
    return np.array(out) / H0


def cross_h(w, axis):
    """Angle between a principal axis and the angular momentum, deg."""
    h = J * w
    return np.degrees(np.arccos(np.clip(h[:, axis] / np.linalg.norm(h, axis=1), -1, 1)))


MID = free(1)
ZERO = np.where(np.diff(np.sign(MID[:, 1])))[0] * 0.1
assert round(ZERO[0]) == 44 and round(ZERO[1] - ZERO[0]) == 76
assert cross_h(free(0), 0).max() < 2 and cross_h(free(2), 2).max() < 2
assert round(1 / (SPIN * np.sqrt((J[1] - J[0]) * (J[2] - J[1]) / (J[0] * J[2]))), 1) == 6.4


def sphere(v, levels=(10.6, 11.6, 12.8, 14.0, 15.2, 16.6, 17.6), r=1.0):
    """The momentum sphere with the curves of constant energy. levels: H squared by twice the energy."""
    g = VGroup(Circle(radius=r * v.s, color=FAINT, stroke_width=3, fill_color=PANEL, fill_opacity=0.6).move_to(v.p(np.zeros(3))))
    s = np.linspace(0, 2 * np.pi, 400)
    for L in levels:
        for sign in (1, -1):
            if L < 14:                                                                    # around the minor axis
                a = (1 / L - 1 / J[0]) / (1 / J[1] - 1 / J[0]), (1 / L - 1 / J[0]) / (1 / J[2] - 1 / J[0])
                y, z = np.sqrt(a[0]) * np.cos(s), np.sqrt(a[1]) * np.sin(s)
                X, c = np.stack([sign * np.sqrt(np.maximum(1 - y * y - z * z, 0)), y, z], 1), C1
            elif L > 14:
                a = (1 / L - 1 / J[2]) / (1 / J[0] - 1 / J[2]), (1 / L - 1 / J[2]) / (1 / J[1] - 1 / J[2])
                x, y = np.sqrt(a[0]) * np.cos(s), np.sqrt(a[1]) * np.sin(s)
                X, c = np.stack([x, y, sign * np.sqrt(np.maximum(1 - x * x - y * y, 0))], 1), C3
            else:                                                                         # separatrix: a great circle
                q = np.sqrt(J[2] * (J[1] - J[0]) / (J[0] * (J[2] - J[1])))                    # H3 / H1
                e = np.array([1, 0, sign * q]) / np.hypot(1, q)
                X, c = np.outer(np.cos(s), [0, 1, 0]) + np.outer(np.sin(s), e), AMBER
            assert np.allclose((X ** 2 / J).sum(1), 1 / L) and np.allclose((X ** 2).sum(1), 1)
            run = []
            for x, front in [*zip(X, X @ v.toward > 0), (None, False)]:
                if front:
                    run.append(v.p(r * x))
                else:
                    if len(run) > 2:
                        g.add(VMobject(color=c, stroke_width=5 if L == 14 else 3).set_points_as_corners(run))
                    run = []
    return g


def path(v, X, color=INK, sw=5):
    """The visible part of a path on the sphere."""
    g, run = VGroup(), []
    for x, front in [*zip(X, X @ v.toward > -0.02), (None, False)]:
        if front:
            run.append(v.p(x))
        else:
            if len(run) > 2:
                g.add(VMobject(color=color, stroke_width=sw).set_points_as_corners(run))
            run = []
    return g


class Lecture(ProLecture):

    # -- introduction -------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 2   Attitude dynamics   |   Lecture 2", CYAN, 25), para("Euler's equations and spin stability", 7.4, 44, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.5, 0], aligned_edge=LEFT)
        e = MathTex("I\\,\\dot{" + W + "} = " + TAU + " - " + W + r" \times I\," + W, font_size=60, color=AMBER).move_to([CX0, -0.5, 0], aligned_edge=LEFT)
        n = note("Rotation of a rigid spacecraft", DIM, 27)(7).move_to([CX0, -1.6, 0], aligned_edge=LEFT)
        self.show([head, satellite(View(-30, 20).at((4.2, -0.2), 1.7), lambda: R3(0.5) @ R1(0.2), live=False)])
        t.at("the equation of motion", n)
        t.at("the torque to the rate", e)

    def p_open_2(self, t):
        n = [node(s, w, 1.1, c, at=(x, 1.2, 0), size=25) for s, w, c, x in (("Torque", 2.2, FAINT, -5.4), ("Euler's equation", 3.2, AMBER, -1.5), ("Kinematics", 2.6, FAINT, 3.2))]
        out = arrow2(n[2].get_right(), n[2].get_right() + 1.4 * RIGHT, DIM, 3)
        q = MathTex("q", font_size=EQS, color=INK).next_to(out, UP, buff=0.1)
        rows = self.ledger((-6.5, 6.2, -3.0, -0.2), bullet("Controller design", size=27), bullet("Feedforward torque of a slew manoeuvre", size=27), bullet("Motion after separation from the launcher", size=27), gap=0.35)
        self.show([n[2]])
        t.at("The torque changes", n[0], link(n[0], n[1], "$" + TAU + "$"), n[1])
        t.at("the angular velocity changes", link(n[1], n[2], "$" + W + "$"), out, q)
        t.at("in the design of the", rows[0])
        t.at("in the feedforward torque", rows[1])
        t.at("in the prediction", rows[2])

    def _slender(self, c, tilt, k=1.0):
        """A slender satellite with four wire antennas, side view, long axis at the angle tilt."""
        b = RoundedRectangle(width=3.4 * k, height=0.5 * k, corner_radius=0.12 * k, color=DIM, stroke_width=3, fill_color=PANEL, fill_opacity=1)
        nose = Polygon([1.7 * k, 0.2 * k, 0], [2.3 * k, 0, 0], [1.7 * k, -0.2 * k, 0], color=DIM, stroke_width=3, fill_color=PANEL, fill_opacity=1)
        w = VGroup(Line([-0.3 * k, 0.25 * k, 0], [-0.3 * k, 1.0 * k, 0], color=DIM, stroke_width=3), Line([-0.3 * k, -0.25 * k, 0], [-0.3 * k, -1.0 * k, 0], color=DIM, stroke_width=3))
        return VGroup(w, b, nose).rotate(tilt, about_point=np.zeros(3)).shift(np.array([*c, 0.0]))

    def p_open_3(self, t):
        a, b = self._slender((-4.9, 0.6), 0.0, 0.75), self._slender((0.4, 0.6), 0.0, 0.75)
        ha = VGroup(DashedLine([-6.6, 0.6, 0], [-2.6, 0.6, 0], color=AMBER, stroke_width=3), CurvedArrow([-2.85, 0.25, 0], [-2.85, 0.95, 0], angle=2.6, color=AMBER, stroke_width=4))
        hb = VGroup(DashedLine([0.4, -0.9, 0], [0.4, 2.1, 0], color=ERR, stroke_width=3), CurvedArrow([0.05, 1.85, 0], [0.75, 1.85, 0], angle=2.6, color=ERR, stroke_width=4))
        la, lb = label("Intended spin axis", AMBER, 23).move_to([-4.8, -1.5, 0]), label("Rotation in orbit", ERR, 23).move_to([0.4, -1.5, 0])
        led = self.ledger((3.0, 6.75, -3, 2.3), label("Explorer 1, 1958", CYAN, 27, weight="BOLD"), note("Schematic drawing", DIM, 23), callout("No external torque", ERR), callout("Predictable from the moments of inertia", OKAY), gap=0.55)
        self.show([led[0]])
        t.at("was intended to spin", a, ha, la, led[1])
        t.at("In orbit it changed", b, hb, lb)
        t.at("without any external", led[2])
        t.at("you can predict", led[3])

    def p_open_4(self, t):
        L, R = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumptions", CYAN, 27, weight="BOLD"), bullet("Rigid body, known mass properties"), bullet("External torques given"))
        b = self.ledger((R[0], R[1], -2.6, 1.9), label("Lecture 2.4", CYAN, 27, weight="BOLD"), bullet("Gravity gradient torque"), bullet("Numerical simulation"))
        self.show([a[0], a[1]])
        t.at("External torques", a[2])
        t.at("The gravity gradient torque", b[0], b[1])
        t.at("the numerical simulation", b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("the angular momentum in", "with derivatives", "we obtain", "we extend it", "the conserved quantities", "the geometry", "the stability", "the effect of energy"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.7, 2.2), label("Objectives", CYAN, 28, weight="BOLD"), bullet("Derive the equation of motion, also with reaction wheels", size=28), bullet("Test a simulation with the conserved quantities", size=28), bullet("Decide about which axis a spin is stable", size=28), gap=0.55)
        self.show([g[0]])
        t.at("derive the equation", g[1])
        t.at("use the conserved", g[2])
        t.at("decide about", g[3])

    # -- 1 torque and angular momentum ------------------------------------------------------------------------------
    def p_mom_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\left.\frac{d" + H + r"}{dt}\right|_N = " + TAU, size=66, color=AMBER, cap="Balance of angular momentum about the centre of mass"), eq(TAU + r" = 0 \ \Rightarrow\ " + H + r"_N = \text{const.}", size=50, cap="Without external torque"), gap=0.8)
        self.show([])
        t.at("the rate of change", g[0])
        t.at("Without external torque", g[1])

    def p_mom_2(self, t):
        a, b = node("Body", 2.4, 1.3, at=(-5.0, 0.6, 0), size=26), node("Wheel", 2.4, 1.3, at=(-0.6, 0.6, 0), size=26)
        ab = arrow2(a.get_right() + 0.25 * UP, b.get_left() + 0.25 * UP, AMBER, 5)
        ba = arrow2(b.get_left() + 0.25 * DOWN, a.get_right() + 0.25 * DOWN, AMBER, 5)
        l1, l2 = MathTex(r"\mathbf T", font_size=EQS, color=AMBER).next_to(ab, UP, buff=0.1), MathTex(r"-\mathbf T", font_size=EQS, color=AMBER).next_to(ba, DOWN, buff=0.1)
        fr = RoundedRectangle(width=7.6, height=3.0, corner_radius=0.15, color=FAINT, stroke_width=3).move_to([-2.8, 0.6, 0])
        led = self.ledger((1.9, 6.75, -3, 2.2), label("Internal torques", CYAN, 27, weight="BOLD"), bullet("Reaction wheel"), bullet("Moving antenna"), bullet("Sloshing propellant"), callout("The total H is unchanged.", OKAY), gap=0.45)
        self.show([fr, a, b])
        t.at("The forces between", ab, ba, l1, l2, led[0])
        t.at("A reaction wheel", led[1])
        t.at("a moving antenna", led[2])
        t.at("sloshing propellant", led[3])
        t.at("never change", led[4])

    def p_mom_3(self, t):
        g = self.ledger((-6.0, 6.2, -2.6, 2.1), callout("Valid. Orbit and attitude can be treated separately.", OKAY, 28, head="Accelerated centre of mass"), callout("Not valid", ERR, 28, head="Rotating frame"), gap=0.8)
        self.show([g[0]])
        t.at("does not hold", g[1])

    def p_mom_4(self, t):
        th = ValueTracker(0)
        v = View(-35, 22).at((-5.35, 0.2), 1.05)
        sat = satellite(v, lambda: R1(th.get_value()))

        def inN():
            A = R1(th.get_value())
            M = A.T @ INERTIA @ A
            return matrix([[f"{x:.0f}".replace("-0", "0") if abs(x) < 0.5 else f"{x:.0f}" for x in r] for r in M], size=34, name="I_N", dx=1.05, dy=0.62).move_to([-0.75, 0.9, 0])
        mN = always_redraw(inN)
        mB = matrix([[f"{x:.0f}" for x in r] for r in INERTIA], size=34, name="I_B", dx=1.05, dy=0.62).move_to([4.45, 0.9, 0])
        cN, cB = callout("Inertial frame: changes", ERR, 24)(4.6).move_to([-0.6, -1.4, 0]), callout("Body frame: constant", OKAY, 24)(4.4).move_to([4.5, -1.4, 0])
        self.show([sat])
        self.add(mN)
        t.at("In the inertial frame", th.animate.set_value(2.6), cN, rt=4)
        t.at("In the body frame", mB, cB)
        for m in (sat, mN):
            m.clear_updaters()

    def p_mom_5(self, t):
        g = self.ledger((-5.8, 5.8, -2.4, 1.9), callout("Balance of angular momentum", AMBER, 29, head="Inertial frame"), callout("Constant inertia tensor", CYAN, 29, head="Body frame"), gap=0.7)
        self.show([])
        t.at("is valid in", g[0])
        t.at("the inertia tensor is", g[1])

    # -- 2 rotating frame ----------------------------------------------------------------------------------------------
    def p_trans_1(self, t):
        self.g = self.ledger((-6.0, 6.2, -3.0, 2.3), eq(r"\mathbf v_B = A\,\mathbf v_N", size=50), eq(r"\dot{\mathbf v}_B = A\,\dot{\mathbf v}_N + \dot A\,\mathbf v_N", size=50), eq(r"\dot A = -[" + W + r"\times]\,A \ \Rightarrow\ \dot{\mathbf v}_B = A\,\dot{\mathbf v}_N - " + W + r" \times \mathbf v_B", size=46), eq(r"\left.\frac{d\mathbf v}{dt}\right|_N = \left.\frac{d\mathbf v}{dt}\right|_B + " + W + r" \times \mathbf v", size=54, color=AMBER, cap="Transport theorem"), gap=0.42)
        self.show([])
        t.at("The components of a vector", self.g[0])
        t.at("We differentiate", self.g[1])

    def p_trans_2(self, t):
        t.at("It is minus the cross", self.g[2])

    def p_trans_3(self, t):
        t.at("It is the derivative", self.g[3])

    def p_trans_4(self, t):
        x = np.linspace(0, 360, 200)
        assert round(40 * D, 1) == 0.7
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 360), (-50, 50), "Time, s", "Measured field, µT", [0, 90, 180, 270, 360], [-40, -20, 0, 20, 40])
        led = self.ledger((1.8, 6.75, -3, 2.3), eq(r"\|\mathbf B\| = 40\ \mathrm{\mu T},\ \ \omega = 1\,^\circ/\mathrm s", size=EQS), eq(r"\left.\frac{d\mathbf B}{dt}\right|_N = 0", size=EQ), eq(r"\left\|\frac{d\mathbf B}{dt}\right\|_B = 0.7\ \mathrm{\mu T/s}", size=EQ, color=AMBER), gap=0.7)
        self.show([p])
        t.at("the field is constant", led[1])
        t.at("the satellite rotates", led[0], Create(p.line(x, 40 * np.cos(x * D), C1, 5)), Create(p.line(x, -40 * np.sin(x * D), C2, 5)))
        t.at("The measured vector", led[2])

    def p_trans_5(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\left.\frac{d\mathbf B}{dt}\right|_B = \left.\frac{d\mathbf B}{dt}\right|_N - " + W + r" \times \mathbf B", size=54), eq(r"\left.\frac{d\mathbf B}{dt}\right|_N \approx 0", size=50, color=AMBER, cap="Assumption of the detumbling controller"), gap=0.8)
        self.show([])
        t.at("They estimate the angular", g[0])
        t.at("The estimate assumes", g[1])

    def p_trans_6(self, t):
        self.show([MathTex(r"\left.\frac{d\mathbf v}{dt}\right|_N = \left.\frac{d\mathbf v}{dt}\right|_B + " + W + r" \times \mathbf v", font_size=80, color=AMBER).move_to([0, 0.2, 0])])

    # -- 3 Euler's equation -------------------------------------------------------------------------------------------------
    def p_euler_1(self, t):
        self.g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(TAU + r" = \left.\frac{d" + H + r"}{dt}\right|_B + " + W + r" \times " + H, size=52), eq(H + " = I\\," + W + r",\qquad \left.\frac{d" + H + r"}{dt}\right|_B = I\,\dot{" + W + "}", size=48), eq(r"I\,\dot{" + W + "} = " + TAU + " - " + W + r" \times I\," + W, size=64, color=AMBER, cap="Euler's equation"), gap=0.6)
        self.show([])
        t.at("The external torque", self.g[0])

    def p_euler_2(self, t):
        t.at("H is the constant", self.g[1])
        t.at("The inertia times", self.g[2])

    def p_euler_3(self, t):
        w = np.logspace(-2, 2, 60)
        k = np.linalg.norm(np.cross([0, 1, 0], INERTIA @ [0, 1, 0])) * D ** 2 * 1e3
        p = Plot((-6.75, 1.0, -3.2, 2.7), (-2, 2), (-3, 5), "Angular velocity, deg/s", "Gyroscopic torque, mN m", [-2, -1, 0, 1, 2], [-2, 0, 2, 4], logx=True, logy=True)
        led = self.ledger((1.8, 6.75, -3, 2.3), eq(W + r" \times I\," + W, size=54, color=AMBER, cap="Gyroscopic torque"), bullet("Caused by the rotating frame"), bullet("Quadratic in the angular velocity"), gap=0.6)
        self.show([led[0], p])
        t.at("because the equation", led[1])
        t.at("The term is quadratic", led[2], Create(p.line(w, k * w ** 2, AMBER, 5)))
        t.at("small for slow", p.dots([0.05], [k * 0.05 ** 2], INK, 0.1), p.tag("slow manoeuvre", 0.05, k * 0.05 ** 2, INK, RIGHT, 0.2, 21))
        t.at("dominant for", p.dots([30], [k * 900], INK, 0.1), p.tag("spin", 30, k * 900, INK, LEFT, 0.2, 21))

    def p_euler_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout(MathTex(H + r" \parallel " + W + r":\quad " + W + r" \times I\," + W + " = 0", font_size=EQ, color=INK), OKAY, head="Rotation about a principal axis"), callout(MathTex(r"\dot{" + W + "} = 0:\\quad " + TAU + " = " + W + r" \times I\," + W + r" \neq 0", font_size=EQ, color=INK), ERR, head="Constant rate about any other axis"), gap=0.8)
        self.show([g[0]])
        t.at("For every other axis", g[1])

    def p_euler_5(self, t):
        w = np.array([0, 0.5 * D, 0])
        T = np.cross(w, INERTIA @ w) * 1e3
        assert np.allclose(T, [-1.8, 0, 0], atol=0.05)
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(W + r" = (0,\ 0.5,\ 0)\,^\circ/\mathrm s", size=46), eq(H + r" = I\," + W + r",\qquad I_{23} = -24\ \mathrm{kg\,m^2}", size=46), eq(TAU + r" = " + W + r" \times " + H + r" = (-1.8,\ 0,\ 0)\ \mathrm{mN\,m}", size=54, color=AMBER, cap="Holding torque"), gap=0.75)
        self.show([])
        t.at("a product of inertia", g[1])
        t.at("A slew with", g[0])
        t.at("needs a holding torque", g[2])

    def p_euler_6(self, t):
        def f(y):
            return np.linalg.solve(INERTIA, -np.cross(y, INERTIA @ y))
        y, out = np.array([0, 0.5 * D, 0]), []
        for _ in range(121):
            out.append(y / D)
            y = rk4(f, y, 1.0)
        out = np.array(out)
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 120), (-0.1, 0.6), "Time, s", "Body rate, deg/s", [0, 30, 60, 90, 120], [0, 0.2, 0.4, 0.6])
        led = self.ledger((1.8, 6.75, -3, 2.3), label("Without holding torque", CYAN, 26, weight="BOLD"), callout("Axis 1: not commanded", C1), callout("Axis 2", C2), callout("Feedforward and feedback", OKAY), gap=0.5)
        assert out[-1, 0] > 0.05
        self.show([p, led[0]])
        t.at("In an open loop", Create(p.line(range(121), out[:, 1], C2, 5)), Create(p.line(range(121), out[:, 0], C1, 5)), led[1], led[2])
        t.at("In flight the feedback", led[3])

    def p_euler_7(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\dot{" + W + "} = I^{-1} \\left( " + TAU + " - " + W + r" \times I\," + W + r" \right)", size=60, color=AMBER), bullet("Full matrix: linear system with three equations", size=28), bullet("Inverse computed once in advance", size=28), bullet("No transformation to principal axes", size=28), gap=0.6)
        self.show([g[0]])
        t.at("a linear system", g[1])
        t.at("The inverse of", g[2])
        t.at("A transformation into", g[3])

    def p_euler_8(self, t):
        a = np.linalg.solve(INERTIA, [0, 0.0126, 0]) / D
        assert round(a[1], 3) == 0.023 and round(a[2], 3) == 0.004 and round(0.0126 / 36.2 / D, 2) == 0.02
        tab = Table(["Angular acceleration, deg/s²", "Axis 1", "Axis 2", "Axis 3"], [["Linear system solved", "0", "0.023", "0.004"], ["Division by the diagonal", "0", "0.020", "0"]], size=28, dy=1.0, width=12.6, colors={0: OKAY, 1: ERR}).move_to([-6.3, 1.0, 0], aligned_edge=UP + LEFT)
        e = MathTex(TAU + r" = (0,\ 12.6,\ 0)\ \mathrm{mN\,m}", font_size=EQ, color=INK).move_to([-6.3, 1.9, 0], aligned_edge=LEFT)
        self.show([e])
        t.at("In our example", tab.head)
        t.at("gives zero point zero two three", tab.r[0])
        t.at("The division by the diagonal", tab.r[1])

    def p_euler_9(self, t):
        e = MathTex(r"I\,\dot{" + W + "} = " + TAU + " - " + W + r" \times I\," + W, font_size=84, color=AMBER).move_to([0, 0.8, 0])
        c = callout("Full inertia matrix: coupled linear system", CYAN, 28)(9.6).move_to([0, -1.3, 0])
        self.show([e])
        t.at("With a full inertia", c)

    # -- 4 reaction wheels ------------------------------------------------------------------------------------------------------
    def p_wheel_1(self, t):
        v = View(-35, 25).at((-4.0, -0.4), 1.9)
        box = [np.array([x, y, z]) for x in (-0.75, 0.75) for y in (-0.6, 0.6) for z in (-0.6, 0.6)]
        ed = VGroup(*[Line(v.p(a), v.p(b), color=DIM, stroke_width=3) for i, a in enumerate(box) for b in box[i + 1:] if np.sum(np.abs(a - b) > 1e-9) == 1])
        s = np.linspace(0, 2 * np.pi, 60)
        rim = lambda x: [v.p(np.array([x, 0.36 * np.cos(a), 0.36 * np.sin(a)])) for a in s]                      # noqa: E731
        wh = VGroup(Polygon(*rim(-0.08), color=AMBER, stroke_width=3, fill_color="#3a2f17", fill_opacity=1), Polygon(*rim(0.08), color=AMBER, stroke_width=3, fill_color="#5a4820", fill_opacity=1))
        h = Vec3(v, lambda: np.array([1.75, 0, 0]), AMBER, r"\mathbf h", size=EQ, sw=6, live=False)
        led = self.ledger((0.4, 6.75, -3, 2.2), eq(H + " = I\\," + W + r" + \mathbf h", size=62, color=AMBER, cap="Total angular momentum"), callout("Entire satellite with locked wheels", CYAN, head="Inertia I"), gap=0.8)
        self.show([ed])
        t.at("A wheel stores", wh, h)
        t.at("the sum of two parts", led[0])
        t.at("The inertia is that", led[1])

    def p_wheel_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(H + " = I\\," + W + r" + \mathbf h", size=48), eq(TAU + r" = \left.\frac{d}{dt}\left(I\," + W + r" + \mathbf h\right)\right|_B + " + W + r" \times \left(I\," + W + r" + \mathbf h\right)", size=48), eq(r"I\,\dot{" + W + "} = " + TAU + " - " + W + r" \times \left(I\," + W + r" + \mathbf h\right) - \dot{\mathbf h}", size=58, color=AMBER, cap="Equation of motion with reaction wheels"), gap=0.7)
        self.show([g[0]])
        t.at("We insert the sum", g[1])
        t.at("Two new terms", g[2])

    def p_wheel_3(self, t):
        assert round(0.05 / 143.6 / D, 2) == 0.02
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout("Rotor and body are accelerated in opposite directions.", CYAN, 28, head="Control torque"), eq(r"\dot h_1 = 50\ \mathrm{mN\,m}", size=48), eq(r"\dot\omega_1 = -\frac{0.050}{143.6} = -0.02\,^\circ/\mathrm s^2", size=50, color=AMBER), gap=0.75)
        self.show([])
        t.at("If the motor accelerates", g[0])
        t.at("A change of the wheel", g[1])
        t.at("accelerates our satellite", g[2])

    def p_wheel_4(self, t):
        T = np.cross([0, 0.5 * D, 0], [4, 0, 0]) * 1e3
        assert np.allclose(T, [0, 0, -34.9], atol=0.05) and 18 < 34.9 / 1.83 < 20
        self.g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq("-" + W + r" \times \mathbf h", size=54, cap="Coupling, also at constant wheel speed"), eq(r"\mathbf h = (4,\ 0,\ 0)\ \mathrm{N\,m\,s}", size=46), eq(W + r" = (0,\ 0.5,\ 0)\,^\circ/\mathrm s", size=46), eq(W + r" \times \mathbf h = (0,\ 0,\ -35)\ \mathrm{mN\,m}", size=54, color=AMBER), callout("From the inertia tensor alone: 1.8 mN m", CYAN, 28), gap=0.45)
        self.show([self.g[0]])
        t.at("Suppose that", self.g[1])
        t.at("the satellite rotates", self.g[2])

    def p_wheel_5(self, t):
        t.at("The gyroscopic torque", self.g[3])
        t.at("almost twenty times", self.g[4])

    def p_wheel_6(self, t):
        tab = Table(["", "This course", "Markley and Crassidis, main text"], [["Wheel momentum", "relative to the body", "relative to inertial space"], ["Inertia tensor", "with locked rotors", "without the axial rotor inertia"], ["Motion", "identical", "identical"]], size=26, dy=0.95, width=13.2, colors={2: OKAY}).move_to([-6.6, 1.9, 0], aligned_edge=UP + LEFT)
        c = callout("Never combine the inertia of one form with the momentum of the other.", ERR, 27)(13.2).move_to([0, -2.4, 0])
        self.show([tab.head])
        t.at("There the wheel momentum", tab.r[0])
        t.at("the axial inertia", tab.r[1])
        t.at("Both forms describe", tab.r[2])
        t.at("their inertia values", c)

    def p_wheel_7(self, t):
        a, b = node("Gyro rates", 2.7, 0.95, at=(-5.2, 1.7, 0), size=24), node("Wheel speeds", 2.7, 0.95, at=(-5.2, 0.1, 0), size=24)
        s, d = node("Total momentum", 3.0, 1.0, AMBER, at=(-0.8, 0.9, 0), size=24), node("Unexplained torque", 3.3, 1.0, ERR, at=(4.3, 0.9, 0), size=24)
        k = node("Known torques", 2.8, 0.9, at=(4.3, -0.9, 0), size=24)
        c = callout("Large value: failure of a gyro or of a wheel tachometer", ERR, 27, head="Hubble Space Telescope")(12.8).move_to([0, -2.4, 0])
        self.show([label("Failure detection", CYAN, 26, weight="BOLD").move_to([-6.55, 2.55, 0], aligned_edge=LEFT)])
        t.at("computes the total", a, b, link(a, s), link(b, s), s)
        t.at("The known torques", k, link(k, d), link(s, d), d)
        t.at("A large unexplained", c)

    def p_wheel_8(self, t):
        g = self.ledger((-6.0, 6.2, -2.7, 2.0), eq(r"I\,\dot{" + W + "} = " + TAU + " - " + W + r" \times \left(I\," + W + r" + \mathbf h\right) - \dot{\mathbf h}", size=62, color=AMBER), callout(MathTex(r"-\dot{\mathbf h}", font_size=EQ, color=INK), OKAY, head="Control torque"), callout(MathTex("-" + W + r" \times \mathbf h", font_size=EQ, color=INK), ERR, head="Gyroscopic torque at constant wheel speed"), gap=0.55)
        self.show([g[0]])
        t.at("the control torque", g[1])
        t.at("is a gyroscopic torque", g[2])

    # -- 5 conserved quantities -----------------------------------------------------------------------------------------------------
    def p_inv_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(H + r"_N = A^T I\," + W + r" = \text{const.}", size=56, color=AMBER, cap="Angular momentum, inertial frame"), eq(r"T = \tfrac12\," + W + r"^T I\," + W + r" = \text{const.}", size=56, color=AMBER, cap="Kinetic energy"), gap=0.9)
        self.show([])
        t.at("The first is", g[0])
        t.at("The second is", g[1])

    def p_inv_2(self, t):
        w = free(1)[:1201]
        h = J * w / np.linalg.norm(J * w[0])
        x = np.arange(len(h)) * 0.1
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 120), (-1.2, 1.4), "Time, s", "Relative angular momentum, body frame", [0, 30, 60, 90, 120], [-1, 0, 1])
        led = self.ledger((1.8, 6.75, -3, 2.3), callout("Components change", CYAN), callout("Magnitude constant", OKAY), eq(r"H_1^2 + H_2^2 + H_3^2 = H^2", size=EQS, cap="Sphere"), gap=0.6)
        self.show([p])
        t.at("the direction of the", *[Create(p.line(x[::5], h[::5, i], c, 4)) for i, c in enumerate(AXES)], led[0])
        t.at("Its magnitude remains", p.line(x[::50], np.linalg.norm(h, axis=1)[::50], INK, 5), led[1])
        t.at("move on a sphere", led[2])

    def p_inv_3(self, t):
        w = free(1)
        h, e = np.linalg.norm(J * w, axis=1), (J * w * w).sum(1)
        x, a, b = np.arange(len(w)) * 0.1, np.abs(h / h[0] - 1), np.abs(e / e[0] - 1)
        assert max(a.max(), b.max()) < 1e-8
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 240), (-16, -6), "Time, s", "Relative error", [0, 60, 120, 180, 240], [-16, -14, -12, -10, -8, -6], logy=True)
        led = self.ledger((1.8, 6.75, -3, 2.3), label("Runge-Kutta, step 0.1 s", CYAN, 26, weight="BOLD"), callout("Magnitude of H", C1), callout("Kinetic energy", AMBER), callout("Growing error: smaller step", ERR), gap=0.55)
        self.show([p])
        t.at("The plot shows", Create(p.line(x[10::20], np.maximum(a[10::20], 1e-16), C1, 4)), Create(p.line(x[10::20], np.maximum(b[10::20], 1e-16), AMBER, 4)), led[0], led[1], led[2])
        t.at("A growing error", led[3])

    @staticmethod
    @lru_cache(None)
    def _signs(sign, T=10, h=0.02):
        """(H in the inertial frame, energy, |H|) of a free motion; sign -1 is the error of the lecture."""
        w, A, out = np.array([0.3, 0.2, 0.4]), np.eye(3), []
        for _ in range(int(T / h) + 1):
            out.append(np.concatenate([A.T @ (J * w), [(J * w * w).sum() / 2, np.linalg.norm(J * w)]]))
            m = rk4(lambda x: sign * np.cross(J * x, x) / J, w, h / 2)
            a = np.linalg.norm(m) * h
            e = m / np.linalg.norm(m)
            K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]])
            A = (np.eye(3) - np.sin(a) * K + (1 - np.cos(a)) * K @ K) @ A
            w = rk4(lambda x: sign * np.cross(J * x, x) / J, w, h)
        return np.array(out)

    def p_inv_4(self, t):
        b = self._signs(-1)
        assert np.ptp(b[:, 3]) / b[0, 3] < 1e-6 and np.ptp(b[:, 4]) / b[0, 4] < 1e-6
        x = np.linspace(0, 10, len(b))
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 10), (0, 1.3), "Time, s", "Relative value", [0, 2, 4, 6, 8, 10], [0, 0.25, 0.5, 0.75, 1])
        led = self.ledger((1.8, 6.75, -3, 2.3), callout(MathTex(r"I\,\dot{" + W + "} = +" + W + r" \times I\," + W, font_size=EQS, color=INK), ERR, head="Wrong sign"), note("Magnitude of H and energy constant", INK, 26), callout("Test passed, motion wrong", ERR), gap=0.6)
        self.show([p])
        t.at("A wrong sign", led[0])
        t.at("leaves the magnitude", Create(p.line(x[::25], b[::25, 3] / b[0, 3], AMBER, 6)), Create(p.line(x[::25], b[::25, 4] / b[0, 4], C1, 3, dash=True)), led[1])
        t.at("The resulting motion", led[2])

    def p_inv_5(self, t):
        a, b = self._signs(1), self._signs(-1)
        ang = lambda M: np.degrees(np.arccos(np.clip(M[:, :3] @ M[0, :3] / np.linalg.norm(M[:, :3], axis=1) / np.linalg.norm(M[0, :3]), -1, 1)))     # noqa: E731
        A, B, x = ang(a), ang(b), np.linspace(0, 10, len(a))
        assert A.max() < 0.02 and B[int(3 / 0.02)] > 10
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 10), (0, 90), "Time, s", "Direction error of H in the inertial frame, deg", [0, 2, 4, 6, 8, 10], [0, 30, 60, 90])
        led = self.ledger((1.8, 6.75, -3, 2.3), eq(H + r"_N = A^T I\," + W, size=50, color=AMBER, cap="At every step"), callout("Constant", OKAY, head="Correct sign"), callout("Changes within seconds", ERR, head="Wrong sign"), gap=0.6)
        self.show([p])
        t.at("the angular momentum is transformed", led[0])
        t.at("All three components", Create(p.line(x[::10], A[::10], OKAY, 6)), led[1])
        t.at("With the wrong sign", Create(p.line(x[::10], B[::10], ERR, 5)), led[2])

    def p_inv_6(self, t):
        g = self.ledger((-6.0, 6.2, -2.6, 2.0), eq(r"T = \text{const.},\qquad " + H + r"_N = \text{const.}", size=62, color=AMBER), callout("Test with the complete vector", CYAN, 28), gap=0.9)
        self.show([g[0]])
        t.at("A simulator has", g[1])

    # -- 6 geometry ----------------------------------------------------------------------------------------------------------------------
    V = View(42, 24)

    def _axes(self, v):
        out = VGroup()
        for i, c in enumerate(AXES):
            e = np.eye(3)[i]
            out.add(arrow2(v.p(e), v.p(1.38 * e), c, 5), MathTex("H_%d" % (i + 1), font_size=32, color=c).move_to(v.p(1.58 * e)))
        return out

    def p_pol_1(self, t):
        g = self.ledger((-6.0, 6.2, -3.1, 1.95), eq(r"H_1^2 + H_2^2 + H_3^2 = H^2", size=54, cap="Sphere"), eq(r"\frac{H_1^2}{I_1} + \frac{H_2^2}{I_2} + \frac{H_3^2}{I_3} = 2T", size=54, cap="Ellipsoid"), callout("Motion along the curve of intersection", AMBER, 28), gap=0.6)
        self.show([label("Principal axes, body frame", CYAN, 26, weight="BOLD").move_to([-5.95, 2.5, 0], aligned_edge=LEFT)])
        t.at("The constant magnitude", g[0])
        t.at("the constant energy", g[1])
        t.at("The angular momentum satisfies", g[2])

    def p_pol_2(self, t):
        v = self.V.at((-3.6, -0.45), 2.0)
        led = self.ledger((0.9, 6.75, -3, 2.3), eq(r"I_1,\ I_2,\ I_3 = 10,\ 14,\ 18\ \mathrm{kg\,m^2}", size=EQS), callout("Curves around the minor axis", C1), callout("Curves around the major axis", C3), callout("Separatrix through the intermediate axis", AMBER), gap=0.5)
        s = sphere(v)
        self.show([s[0], self._axes(v)])
        t.at("with the principal moments", led[0])
        t.at("Every curve belongs", *s[1:])
        t.at("Around the minor axis", led[1])
        t.at("around the major axis", led[2])
        self.pled = led

    def p_pol_3(self, t):
        v = self.V.at((-3.6, -0.45), 2.0)
        h = J * free(1) / np.linalg.norm(J * free(1)[0])
        t.at("They are called separatrices", self.pled[3])
        t.at("A state near", Create(path(v, h[:600:4], INK, 6)), rt=3)

    def p_pol_4(self, t):
        tab = Table(["", "Momentum sphere", "Energy ellipsoid"], [["Variable", "$" + H + "$", "$" + W + "$"], ["Curve", "intersection", "polhode"], ["Size", "constant radius", "depends on the energy"]], size=28, dy=1.0, width=12.4).move_to([-6.2, 1.8, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("the word polhode", tab.r[1])
        t.at("of the angular velocity", tab.r[0])
        t.at("For the analysis", tab.r[2])

    def p_pol_5(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"I_1 \ \le\ \frac{H^2}{2T}\ \le\ I_3", size=66, color=AMBER), callout("Compared with a principal moment, it gives the family of curves (question of the lesson).", CYAN, 27), gap=0.9)
        self.show([])
        t.at("The square of the momentum", g[0])
        t.at("The lesson asks", g[1])

    def p_pol_6(self, t):
        v = self.V.at((-3.6, -0.45), 2.0)
        led = self.ledger((0.9, 6.75, -3, 2.0), callout("Closed curves", OKAY, head="Minor and major axis"), callout("No closed curve", ERR, head="Intermediate axis"), gap=0.7)
        self.show([sphere(v), self._axes(v)])
        t.at("The curves surround", led[0])
        t.at("never the intermediate", led[1])

    # -- 7 stability --------------------------------------------------------------------------------------------------------------------------
    def p_stab_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\vartheta = \frac{\tau\,\Delta t}{H}", size=66, color=AMBER, cap="Rotation of the momentum by a transverse torque"), callout("Requirement: small deviations remain small.", CYAN, 28), gap=0.9)
        self.show([])
        t.at("the smaller is", g[0])
        t.at("The method requires", g[1])

    def p_stab_2(self, t):
        self.g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(W + r" = (\Omega,\ \omega_2,\ \omega_3),\qquad |\omega_2|,\ |\omega_3| \ll \Omega", size=46, cap="Spin about one principal axis with small disturbances"), note("Products of small quantities neglected", INK, 27), eq(r"\ddot\omega_2 = -k\,\omega_2", size=64, color=AMBER, cap="Equation of the disturbance"), gap=0.7)
        self.show([])
        t.at("a spin with", self.g[0])
        t.at("We insert this", self.g[1])

    def p_stab_3(self, t):
        t.do(self.g[2])

    def p_stab_4(self, t):
        x = np.linspace(0, 10, 200)
        a = Plot((-6.75, -0.6, -1.6, 2.5), (0, 10), (-1.5, 1.5), "Time", "k > 0", [], [0])
        b = Plot((0.6, 6.75, -1.6, 2.5), (0, 10), (-1.5, 9), "Time", "k < 0", [], [0])
        ca, cb = callout("Nutation: major and minor axis", OKAY, 26)(6.1).move_to([-3.7, -2.55, 0]), callout("Growth: intermediate axis", ERR, 26)(6.1).move_to([3.7, -2.55, 0])
        self.show([a, b])
        t.at("the disturbance is a harmonic", Create(a.line(x, np.cos(2 * x), OKAY, 5)))
        t.at("the disturbance grows", Create(b.line(x, 0.1 * np.exp(0.45 * x), ERR, 5)))
        t.at("A spin about the major", ca)
        t.at("a spin about the intermediate", cb)

    def _angles(self):
        return Plot((-6.75, 1.0, -3.2, 2.7), (0, 200), (0, 180), "Time, s", "Angle between spin axis and H, deg", [0, 50, 100, 150, 200], [0, 45, 90, 135, 180])

    def p_stab_5(self, t):
        self.p = p = self._angles()
        x = np.arange(0, 200.05, 0.5)
        n = len(x)
        self.sled = led = self.ledger((1.8, 6.75, -3, 2.3), label("Spin 30 °/s, disturbance 1 %", CYAN, 24, weight="BOLD"), callout("below 2°", C1, head="Minor axis"), callout("below 2°", C3, head="Major axis"), callout("reversal every 76 s", C2, head="Intermediate axis"), gap=0.45)
        self.show([p, led[0]])
        t.at("For the minor", p.line(x, cross_h(free(0)[::5], 0)[:n], C1, 6), p.line(x, cross_h(free(2)[::5], 2)[:n], C3, 4), led[1], led[2])

    def p_stab_6(self, t):
        x = np.arange(0, 200.05, 0.5)
        t.at("the disturbance grows", Create(self.p.line(x, cross_h(MID[::5], 1)[:len(x)], C2, 5)), self.sled[3], rt=2)

    def p_stab_7(self, t):
        a, b = cross_h(free(1, 0.01), 1)[:1001], cross_h(free(1, 0.001), 1)[:1001]
        x = np.arange(1001) * 0.1
        z = [np.where(np.diff(np.sign(free(1, e)[:, 1])))[0][0] * 0.1 for e in (0.01, 0.001)]
        assert round(z[1] - z[0]) == 15
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 100), (0, 180), "Time, s", "Angle between spin axis and H, deg", [0, 25, 50, 75, 100], [0, 45, 90, 135, 180])
        led = self.ledger((1.8, 6.75, -3, 2.3), callout("90° after 44 s", C2, head="Disturbance 1 %"), callout("90° after 59 s", AMBER, head="Disturbance 0.1 %"), callout("Not usable without active control", ERR), gap=0.6)
        self.show([p, p.line(x[::5], a[::5], C2, 5), led[0]])
        t.at("ten times smaller", Create(p.line(x[::5], b[::5], AMBER, 5)), led[1])
        t.at("An unstable equilibrium", led[2])

    def p_stab_8(self, t):
        g = self.ledger((-6.0, 6.2, -2.7, 2.1), callout("Rotating wing nut in orbit, sudden reversal after a number of turns", CYAN, 28, head="V. Dzhanibekov, 1985"), bullet("Dzhanibekov effect", size=28), bullet("Tennis racket effect", size=28), gap=0.6)
        self.show([])
        t.at("The cosmonaut", g[0])
        t.at("the Dzhanibekov effect", g[1])
        t.at("the tennis racket", g[2])

    def p_stab_9(self, t):
        tab = Table(["Spin axis", "Rigid body"], [["Minor axis", "stable"], ["Intermediate axis", "unstable"], ["Major axis", "stable"]], size=31, dy=1.0, width=9.4, colors={0: OKAY, 1: ERR, 2: OKAY}).move_to([-4.7, 1.8, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("a spin about the major", tab.r[2], tab.r[0])
        t.at("A spin about the intermediate", tab.r[1])

    # -- 8 dissipation ---------------------------------------------------------------------------------------------------------------------------
    def p_diss_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), bullet("Flexible antennas and solar panels", size=28), bullet("Propellant in the tanks", size=28), callout(MathTex(r"\dot T < 0,\qquad " + H + r"_N = \text{const.}", font_size=46, color=INK), AMBER, head="Internal forces"), gap=0.65)
        self.show([])
        t.at("Antennas and solar", g[0])
        t.at("propellant moves", g[1])
        t.at("The forces are internal", g[2])

    def p_diss_2(self, t):
        x = np.linspace(9, 19, 100)
        p = Plot((-6.75, 1.0, -3.2, 2.7), (9, 19), (0.4, 1.2), "Moment of inertia of the spin axis, kg m²", "Relative energy", [10, 14, 18], [0.4, 0.6, 0.8, 1.0])
        led = self.ledger((1.8, 6.75, -3, 2.3), eq(r"T = \frac{H^2}{2 I}", size=56, color=AMBER, cap="Pure spin"), callout("Highest energy", ERR, head="Minor axis"), callout("Lowest energy", OKAY, head="Major axis"), gap=0.6)
        self.show([p])
        t.at("the energy is", led[0], Create(p.line(x, 10 / x, AMBER, 5)))
        t.at("the spin about the minor", p.dots([10], [1], ERR, 0.11), led[1])
        t.at("the spin about the major", p.dots([18], [10 / 18], OKAY, 0.11), led[2])

    def p_diss_3(self, t):
        h = damped(0.006)
        x = np.arange(len(h)) * 0.25 / 60
        a = np.degrees(np.arccos(np.clip(h[:, 0], -1, 1)))
        E = (h ** 2 / J).sum(1) * J[0]
        t45, tend = x[np.argmax(a > 45)], x[np.argmax(E < 0.57)]
        assert round(t45) == 9 and round(tend) == 17 and abs(E[-1] - 10 / 18) < 0.001 and np.isclose(np.linalg.norm(h[-1]), 1)
        self.d = (x, E)
        v = self.V.at((-4.3, -0.4), 1.65)
        p = Plot((-0.9, 6.75, -3.2, 2.7), (0, 25), (0, 120), "Time, min", "Angle between minor axis and H, deg", [0, 5, 10, 15, 20, 25], [0, 30, 60, 90, 120], size=20)
        self.show([sphere(v, (10.6, 12.2, 14.0, 16.0, 17.6)), self._axes(v)])
        t.at("The spacecraft begins", Create(path(v, h[:int(17 * 240):4], INK, 3)), p, rt=2)
        t.at("The deviation grows", Create(p.line(x[::8], a[::8], AMBER, 3)), rt=3)
        t.at("After about nine", p.dots([t45], [45], INK, 0.1))

    def p_diss_4(self, t):
        x, E = self.d
        assert round(10 / 18 * 100) == 56 and round(30 * 10 / 18) == 17
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 25), (0, 1.15), "Time, min", "Relative value", [0, 5, 10, 15, 20, 25], [0, 0.25, 0.5, 0.75, 1])
        led = self.ledger((1.8, 6.75, -3, 2.3), callout("56 %", AMBER, head="Kinetic energy"), callout("30 → 17 °/s", CYAN, head="Rotation rate"), callout("unchanged", OKAY, head="Angular momentum"), note("Time scale: assumed damping", DIM, 24), gap=0.45)
        self.show([p, p.line(x[::20], E[::20], AMBER, 5), led[0]])
        t.at("The rotation rate", led[1])
        t.at("The angular momentum is", p.line([0, 25], [1, 1], OKAY, 5), led[2])
        t.at("The time scale", led[3])

    def p_diss_5(self, t):
        a = self._slender((-3.7, 0.6), 0.0, 1.05)
        ax = VGroup(DashedLine([-6.5, 0.6, 0], [-0.7, 0.6, 0], color=C1, stroke_width=3), label("minor axis", C1, 23).move_to([-5.9, 1.25, 0]))
        w = VGroup(DashedLine([-3.7, -1.3, 0], [-3.7, 2.4, 0], color=ERR, stroke_width=3), CurvedArrow([-4.05, 2.15, 0], [-3.35, 2.15, 0], angle=2.6, color=ERR, stroke_width=4))
        led = self.ledger((0.6, 6.75, -3, 2.2), label("Explorer 1, schematic", CYAN, 26, weight="BOLD"), callout("Four flexible wire antennas", AMBER, head="Energy loss"), callout("Rotation about a transverse axis", ERR, head="Flat spin"), gap=0.6)
        self.show([a, led[0]])
        t.at("its longitudinal axis", ax)
        t.at("The energy loss", led[1])
        t.at("The satellite entered", w, led[2])

    def p_diss_6(self, t):
        a, b = damped(0.004, 2400), damped(0.006)
        assert a[-1, 2] > 0.99 and b[-1, 2] < -0.99
        xa, xb = np.arange(len(a)) * 0.25 / 60, np.arange(len(b)) * 0.25 / 60
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 40), (-1.2, 1.2), "Time, min", "Momentum along the major axis, relative", [0, 10, 20, 30, 40], [-1, 0, 1])
        led = self.ledger((1.8, 6.75, -3, 2.3), callout("ends at −1", AMBER, head="Damping as before"), callout("ends at +1", CYAN, head="One third less damping"), callout("Final direction not predictable in practice", ERR), gap=0.6)
        self.show([p])
        t.at("small differences decide", led[2])
        t.at("In our simulation", p.line(xb[::4], b[::4, 2], AMBER, 2), p.line(xa[::4], a[::4, 2], CYAN, 2), led[0], led[1])

    def p_diss_7(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout("Spin about the major axis: flat shape, not slender", OKAY, 28, head="Spin stabilisation without control"), callout("Short duration, or active nutation control", AMBER, 28, head="Spin about the minor axis"), gap=0.8)
        self.show([])
        t.at("A spacecraft that relies", g[0])
        t.at("If a spin", g[1])

    def p_diss_8(self, t):
        g = self.ledger((-6.0, 6.2, -2.7, 2.1), label("Passive nutation damper", CYAN, 28, weight="BOLD"), callout("Nutation decreases", OKAY, 28, head="Spin about the major axis"), callout("Nutation increases", ERR, 28, head="Spin about the minor axis"), gap=0.6)
        self.show([])
        t.at("the dissipation is helpful", g[1])
        t.at("passive nutation dampers", g[0])
        t.at("The same device", g[2])

    def p_diss_9(self, t):
        tab = Table(["Spin axis", "Rigid body", "With energy dissipation"], [["Minor axis", "stable", "unstable"], ["Intermediate axis", "unstable", "unstable"], ["Major axis", "stable", "stable"]], size=30, dy=1.0, width=12.4, colors={0: ERR, 1: ERR, 2: OKAY}).move_to([-6.2, 1.8, 0], aligned_edge=UP + LEFT)
        c = callout("Final state: flat spin", ERR, 28)(12.4).move_to([0, -2.75, 0])
        self.show([tab.head, tab.r[1]])
        t.at("only the spin about", tab.r[2])
        t.at("A spacecraft that spins", tab.r[0], c)

    # -- summary ------------------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.sum = self.ledger((-6.75, 6.75, -3.2, 2.5), eq(r"\left.\frac{d" + H + r"}{dt}\right|_N = " + TAU + r",\qquad \left.\frac{d\mathbf v}{dt}\right|_N = \left.\frac{d\mathbf v}{dt}\right|_B + " + W + r" \times \mathbf v", size=36, cap="Balance and transport theorem"),
                               eq(r"I\,\dot{" + W + "} = " + TAU + " - " + W + r" \times \left(I\," + W + r" + \mathbf h\right) - \dot{\mathbf h}", size=40, color=AMBER, cap="Euler's equation with reaction wheels"),
                               eq(r"T = \text{const.},\qquad " + H + r"_N = \text{const.}", size=36, cap="Free motion"), note("Stable spin: major or minor axis. With energy dissipation: major axis only.", INK, 26), gap=0.45)
        self.show([])
        t.at("The external torque", self.sum[0])
        t.at("the result is", self.sum[1])

    def p_recap_2(self, t):
        t.at("In a free motion", self.sum[2])

    def p_recap_3(self, t):
        t.do(self.sum[3])

    def p_recap_4(self, t):
        g = self.ledger((-5.8, 6.2, -2.7, 2.2), label("Work in the lesson", CYAN, 29, weight="BOLD"), bullet("Equation of motion with wheels, energy, momentum, stability", size=28), bullet("Automatic test with the inertial momentum vector", size=28), bullet("Derivation D3: the constant k", size=28), bullet("Derivation D4: first axis with constant wheel momentum", size=28), gap=0.5)
        self.show([g[0]])
        t.at("you implement", g[1])
        t.at("The automatic test", g[2])
        t.at("The two paper", g[3])
        t.at("the equation for the first", g[4])

    def p_recap_5(self, t):
        g = self.ledger((-5.8, 5.8, -2.3, 1.9), label("Next lecture", CYAN, 27, weight="BOLD"), note("2.3  Axisymmetric spacecraft", size=36), bullet("Closed solution of the equation of motion", size=28), bullet("Nutation and precession", size=28), gap=0.55)
        self.show([g[0], g[1]])
        t.at("a closed solution", g[2])
        t.at("the nutation and", g[3])
