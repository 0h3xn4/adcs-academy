"""m07.L4 Attitude control: the pictures (script: L4_attitude_control.script.md).

Not shown, because they are exercises of the course: the relation between the gains and the natural frequency or the damping ratio, the
derivative of the energy function, any gain as a number, the torque for a given quaternion, the update of the memory for given numbers, and
whether a limit per axis changes the path of a large turn."""

from functools import lru_cache

from adcs_academy.lecture_pro import *  # noqa: F403

BODY = np.array([24.0, 30.0, 12.0])                                                # kg m², satellite of module 2 and lectures 7.1 to 7.3
LIMIT, DEG = .02, np.pi / 180                                                      # N m


@lru_cache
def gains(w, z):
    """Gains per unit of inertia for the wanted poles, from the coefficients of the characteristic polynomial (solved numerically)."""
    slope = (np.sin(5e-7) - np.sin(-5e-7)) / 2e-6                                  # vector part per angle for small errors
    c = [np.poly(np.array([[0, 1], [-a * slope, -b]])) for a, b in ((1, 0), (0, 1), (0, 0))]
    want = np.poly(np.roots([1, 2 * z * w, w * w])).real - c[2]
    return np.linalg.solve(np.column_stack([c[0] - c[2], c[1] - c[2]])[1:], want[1:])


def turn(axis, angle):
    e = np.array(axis, float)
    return np.append(e / np.linalg.norm(e) * np.sin(angle * DEG / 2), np.cos(angle * DEG / 2))


def _rate(q, w, u):
    (x, y, z, s), (a, b, c), (h, k, m) = q, w, BODY * w
    return (.5 * np.array([s * a - b * z + c * y, s * b - c * x + a * z, s * c - a * y + b * x, -a * x - b * y - c * z]),
            (u - np.array([b * m - c * k, c * h - a * m, a * k - b * h])) / BODY)


@lru_cache
def run(angle, axis=(1, 1, 1), w=.05, end=300, mode="sign", width=0.0, limit=False, model=None, noise=0.0, seed=0, top=0.0, h=.1):
    """Turn to the identity quaternion. mode: none, sign or memory; model: factors on the inertia of the compensation; top: rate limit, deg/s.

    Columns: time, quaternion (4), rate (3), torque (3), sign."""
    kp, kd = gains(w, .8)
    q, v, mem, g, out = turn(axis, angle), np.zeros(3), 0.0, np.random.default_rng(seed), []
    for i in range(int(end / h)):
        m = q + noise * g.normal(size=4) if noise else q
        m = m / np.linalg.norm(m)
        now = 1.0 if m[3] >= 0 else -1.0
        mem = now if mem == 0 or mem * m[3] < -width else mem
        s = {"none": 1.0, "sign": now, "memory": mem}[mode]
        want = -kp / kd * s * m[:3]
        if top:
            want = want * min(1, top * DEG / max(np.linalg.norm(want), 1e-12))
        u = kd * BODY * (want - v)
        if model:
            u = u + np.cross(v, np.array(model) * BODY * v)
        if limit:
            u = u * min(1, LIMIT / max(np.linalg.norm(u), 1e-12))
        out.append([i * h, *q, *v, *u, s])
        a = _rate(q, v, u)
        b = _rate(q + h / 2 * a[0], v + h / 2 * a[1], u)
        c = _rate(q + h / 2 * b[0], v + h / 2 * b[1], u)
        d = _rate(q + h * c[0], v + h * c[1], u)
        q, v = q + h / 6 * (a[0] + 2 * b[0] + 2 * c[0] + d[0]), v + h / 6 * (a[1] + 2 * b[1] + 2 * c[1] + d[1])
        q = q / np.linalg.norm(q)
    return np.array(out)


def error(o):
    return 2 / DEG * np.arccos(np.clip(abs(o[:, 4]), 0, 1))


def full(o):
    return 2 / DEG * np.arccos(np.clip(o[:, 4], -1, 1))


def done(o, a=.1):
    return o[np.where(error(o) > a)[0][-1], 0] + .1


def size(o, k):
    return np.linalg.norm(o[:, k:k + 3], axis=1)


def signed(o, e=(1, 1, 1)):
    """Error angle about the axis of the turn, with its sign."""
    e = np.array(e, float) / np.linalg.norm(e)
    return 2 / DEG * np.arcsin(np.clip(o[:, 1:4] @ e, -1, 1))


def aside(o, e=(1, 1, 1)):
    """Deviation from the shortest path in degrees."""
    e = np.array(e, float) / np.linalg.norm(e)
    return 2 / DEG * np.arcsin(np.linalg.norm(o[:, 1:4] - np.outer(o[:, 1:4] @ e, e), axis=1))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)
    RX = (.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    @staticmethod
    def _arc(o, r, a, b, c, sw=5, tip=True):
        """Arc from the angle a to b (degrees), with a tip."""
        q = np.radians(np.linspace(a, b, 90))
        p = np.array([[o[0] + r * np.cos(v), o[1] + r * np.sin(v), 0] for v in q])
        g = VGroup(VMobject(color=c, stroke_width=sw).set_points_as_corners(list(p[:-3] if tip else p)))
        if tip:
            g.add(arrow2(p[-9], p[-1], c, sw))
        return g

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 7   Control   |   Lecture 4", CYAN, 24), para("Attitude control", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Error quaternion", "attitude", CYAN, -4.6), ("Controller", "torque", AMBER, 0), ("Flight software", "limits, noise", OKAY, 4.6))]
        self.show([head])
        t.at("The controller turns", b[0], link(b[0], b[1]), b[1])
        t.at("the effects that must", link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", callout("Linear models for one axis", CYAN, 28, head="Lectures 7.1 to 7.3")), ("A turn over a", label("Turn over a large angle", AMBER, 28, weight="BOLD")), ("The equations of motion", bullet("Nonlinear equations, coupled axes", size=28)), ("the actuators have limits", bullet("Actuators with limits", size=28)), ("and the attitude itself", bullet("Property of the attitude that no linear model contains", size=28))), gap=0.45)

    def p_open_3(self, t):
        self.steps(t, (("", callout("Ground station, Sun, orbit manoeuvre", CYAN, 28, head="Use")), ("The basic law has", callout("Two terms", OKAY, 28, head="Basic law")), ("Errors in practice usually", callout("Sign conventions, two quaternions, limited torque", ERR, 28, head="Common causes of errors"))), gap=0.7)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Quaternions, rigid body, second-order system", CYAN, 28, head="Assumed (modules 1 and 2, lecture 7.1)")), ("One result is your", label("Your own work", AMBER, 28, weight="BOLD")), ("You derive how the", bullet("Gains and damping ratio for small errors", size=28))), gap=0.6)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one defines", "section two the", "Section three explains", "Section four describes", "section five its", "Section six treats", "section seven the", "Section eight describes"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("write a quaternion controller", bullet("Write a quaternion controller and select its gains", size=28)), ("You can explain unwinding", bullet("Prevent unwinding in a robust way", size=28)), ("You can judge the", bullet("Judge the gyroscopic torque and limited actuators", size=28))), self.WIDE, 0.55)

    # -- 1 error --------------------------------------------------------------------------------------------------------------
    def p_error_1(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf q} = \tfrac12\begin{bmatrix}\boldsymbol\omega\\ 0\end{bmatrix}\otimes\mathbf q", size=52, color=CYAN, cap="Kinematics")), ("The second is Euler's", eq(r"\mathbf J\,\dot{\boldsymbol\omega} = -\boldsymbol\omega\times(\mathbf J\,\boldsymbol\omega) + \boldsymbol\tau", size=54, color=AMBER, cap="Euler's equation")), ("The control torque appears", callout("Torque changes the rate, rate changes the attitude", OKAY, 28))), gap=0.65)

    def p_error_2(self, t):
        self.steps(t, (("", callout("Difference of two quaternions isn't a rotation", ERR, 28, head="Wrong")), ("The correct error is", callout("Rotation from desired to actual attitude", OKAY, 28, head="Correct")), ("the operation that corresponds", callout("Multiplication with the inverse", CYAN, 28, head="Operation"))), gap=0.7)

    def p_error_3(self, t):
        self.steps(t, (("", eq(r"\delta\mathbf q = \mathbf q\otimes\mathbf q_{\mathrm{ref}}^{-1} = \begin{bmatrix}\delta\mathbf q_v\\ \delta q_4\end{bmatrix}", size=58, color=AMBER, cap="Error quaternion")), ("with the scalar part", callout("Scalar part is the fourth element", CYAN, 28, head="Convention of module 1")), ("If both attitudes are", callout("Vector part 0, scalar part 1", OKAY, 28, head="Equal attitudes"))), gap=0.6)

    def p_error_4(self, t):
        self.steps(t, (("", eq(r"\delta\mathbf q_v = \mathbf e\,\sin\frac{\phi}{2}", size=62, color=AMBER, cap="Vector part")), ("It points along the", bullet("e: axis of the error, in body axes", size=28)), ("Its length is the", bullet("φ: angle of the error", size=28)), ("The vector part therefore", callout("Axis of the correction and size of the error", OKAY, 28))), gap=0.6)

    def p_error_5(self, t):
        x = np.linspace(0, 360, 181)
        p = Plot(self.FIG, (0, 360), (0, 1.1), "Error angle, °", "Length of the vector part", [0, 90, 180, 270, 360], [0, .5, 1])
        led = self.ledger(self.TXT, callout("Increases up to 180°", CYAN, 28, head="Length"), callout("Almost linear", OKAY, 28, head="Below 60°"), callout("No angle, no singularity", AMBER, 28, head="Calculation"), gap=0.6)
        assert np.sin(np.radians(30)) / np.radians(30) > .95
        self.show([p])
        t.at("It increases up to", p.line(x, np.sin(np.radians(x / 2)), CYAN, 5), led[0])
        t.at("is almost linear below", p.line([0, 126], [0, 1.1], OKAY, 3, dash=True), led[1])
        t.at("No angle has to", led[2])

    def p_error_6(self, t):
        self.steps(t, (("", eq(r"\delta\mathbf q \approx \begin{bmatrix}\delta\boldsymbol\theta/2\\ 1\end{bmatrix}", size=56, color=AMBER, cap="Small errors")), ("The factor one half", callout("Common source of design errors", ERR, 28, head="Factor 1/2")), ("has only half of", bullet("Half of the intended proportional gain", size=28)), ("its natural frequency is", bullet("Natural frequency too low by a factor of 1.4", size=28))), gap=0.5)

    def p_error_7(self, t):
        self.steps(t, (("", callout("Error: quaternion product", CYAN, 29)), ("Its vector part gives", callout("Vector part: axis and size", OKAY, 29)), ("Verify the order", callout("Verify the order and the position of the scalar part", ERR, 29))), self.KEY, 0.7)

    # -- 2 law ----------------------------------------------------------------------------------------------------------------
    def p_law_1(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\tau = -k_p\,\delta\mathbf q_v - k_d\,\boldsymbol\omega", size=64, color=AMBER, cap="Control torque")), ("The first is proportional", callout("Turns the spacecraft back", CYAN, 28, head="Proportional term")), ("The second is proportional", callout("Damps the motion", OKAY, 28, head="Derivative term"))), gap=0.7)

    def p_law_2(self, t):
        self.steps(t, (("", callout("Gyro or attitude filter, no differentiation", OKAY, 28, head="Rate")), ("In Markley and Crassidis", callout("Positive numbers", CYAN, 28, head="Gains in the book")), ("In practice, they are", callout("Diagonal matrices for different principal inertias", AMBER, 28, head="Gains in practice"))), gap=0.7)

    def p_law_3(self, t):
        self.steps(t, (("", callout("Three independent systems of second order", CYAN, 28, head="Small errors")), ("Select a natural frequency", bullet("Select natural frequency and damping ratio", size=28)), ("calculate the two gains", bullet("Calculate the gains with the inertia of the axis", size=28)), ("You derive this relation", callout("Relation: your own work", AMBER, 28))), gap=0.6)

    def p_law_4(self, t):
        tab = self._table(["Satellite", "Value"], [["Inertias", "24, 30, 12 kg·m²"], ["Natural frequency", "0.05 rad/s"], ["Damping ratio", "0.8"], ["Limit of the wheels", "20 mN·m"]], align="ll", size=30, dy=1.0, width=11.6, colors={1: CYAN, 2: OKAY, 3: AMBER}, at=(-5.8, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("We select a natural", tab.r[1])
        t.at("and a damping ratio", tab.r[2])
        t.at("The gains of an", tab.r[3])

    def p_law_5(self, t):
        o = run(10)
        assert round(done(o)) == 127 and round(1e3 * size(o, 8).max()) == 10, (done(o), size(o, 8).max())
        p = Plot(self.FIG, (0, 150), (0, 11), "Time, s", "Attitude error, °", [0, 50, 100, 150], [0, 5, 10])
        led = self.ledger(self.TXT, callout("10° about the diagonal", CYAN, 28, head="Turn"), callout("Below 0.1° after 127 s", OKAY, 28, head="Result"), callout("10 mN·m of 20 mN·m", AMBER, 28, head="Largest torque"), gap=0.6)
        k = slice(0, 1501, 10)
        self.show([p, led[0], p.line(o[k, 0], error(o)[k], CYAN, 5)])
        t.at("ends below zero point", led[1])
        t.at("The largest torque is", led[2])

    def p_law_6(self, t):
        self.steps(t, (("", label("Upper limit of the natural frequency", ERR, 28, weight="BOLD")), ("These are the delay", bullet("Delay of computer and wheels", size=28)), ("flexible structures", bullet("Flexible structures, sensor noise, maximum torque", size=28)), ("The lower limit is", callout("Settling time and disturbance torques", OKAY, 28, head="Lower limit"))), gap=0.6)

    def p_law_7(self, t):
        self.steps(t, (("", callout("No integral term", CYAN, 28, head="Controller")), ("A constant disturbance torque", callout("Constant pointing error", ERR, 28, head="Constant disturbance torque")), ("Common remedies are", label("Remedies", OKAY, 28, weight="BOLD")), ("an estimate of the", bullet("Estimate of the torque added to the command", size=28)), ("or an integral term", bullet("Limited integral term for small errors", size=28))), gap=0.4)

    def p_law_8(self, t):
        self.steps(t, (("", callout("Vector part of the error and rate", CYAN, 29)), ("For small errors it", callout("Small errors: three damped oscillators", OKAY, 29)), ("The gains follow from", callout("Gains: frequency, damping, inertia, factor 1/2", AMBER, 29))), self.KEY, 0.7)

    # -- 3 stability ----------------------------------------------------------------------------------------------------------
    def p_stab_1(self, t):
        self.steps(t, (("", callout("Valid only near the target", ERR, 28, head="Poles of the linear model")), ("Simulations of single cases", callout("No proof", ERR, 28, head="Simulations of single cases")), ("We need an argument", callout("All initial attitudes and rates", OKAY, 28, head="Required argument"))), gap=0.7)

    def p_stab_2(self, t):
        self.steps(t, (("", callout("Scalar function V of the state, similar to an energy", CYAN, 28, head="Lyapunov's direct method")), ("The function is zero", eq(r"V = 0 \ \text{at the target}, \qquad V > 0 \ \text{elsewhere}", size=46, color=AMBER)), ("If the controller makes", eq(r"\dot V \le 0 \ \text{along every motion}", size=46, color=OKAY))), gap=0.8)

    def p_stab_3(self, t):
        self.steps(t, (("", eq(r"V = \tfrac14\,\boldsymbol\omega^T\mathbf J\,\boldsymbol\omega + \tfrac12 k_p\,\delta\mathbf q_v^T\delta\mathbf q_v + \tfrac12 k_p\,(1 - \delta q_4)^2", size=50, color=AMBER, cap="Function for the controller")), ("The first contains the", bullet("First term: kinetic energy", size=28)), ("The second contains the", bullet("Other terms: error, like the energy of a spring", size=28)), ("It is zero only", callout("Zero only at the target at rest", OKAY, 28))), gap=0.6)

    def p_stab_4(self, t):
        self.steps(t, (("", callout("Never positive", OKAY, 28, head="Derivative of V")), ("The proportional term only", bullet("Proportional term: exchange between both parts", size=28)), ("The gyroscopic torque disappears", bullet("Gyroscopic torque: no work", size=28)), ("Only the damping term", bullet("Damping term: removes energy", size=28)), ("You verify this calculation", callout("Calculation: your own work", AMBER, 28))), gap=0.45)

    def p_stab_5(self, t):
        self.steps(t, (("", callout("Derivative is zero at rest, also at a wrong attitude", ERR, 28, head="Gap")), ("LaSalle's theorem closes this", callout("Proportional torque isn't zero, rotation starts again", CYAN, 28, head="LaSalle's theorem")), ("It can stay at", callout("Rest only at the target", OKAY, 28))), gap=0.7)

    def p_stab_6(self, t):
        o = run(150, model=(1, 1, 1))
        c = gains(.05, .8)[0]
        V = .5 * (o[:, 5:8] ** 2).sum(1) + 2 * c * (1 - o[:, 4])
        assert (np.diff(V) < 1e-12).all() and round(done(o)) == 184, done(o)
        p = Plot(self.FIG, (0, 200), (0, 1.1), "Time, s", "Value / largest value", [0, 50, 100, 150, 200], [0, .5, 1])
        led = self.ledger(self.TXT, callout("150°, no torque limit", CYAN, 28, head="Initial error"), callout("Decreases in every moment", OKAY, 28, head="Function V"), callout("Increases at first", AMBER, 28, head="Rate"), gap=0.6)
        k = slice(0, 2001, 10)
        self.show([p, led[0]])
        t.at("The function decreases in", p.line(o[k, 0], (V / V[0])[k], OKAY, 5), led[1])
        t.at("although the rate increases", p.line(o[k, 0], (size(o, 5) / size(o, 5).max())[k], AMBER, 4), led[2])

    def p_stab_7(self, t):
        self.steps(t, (("", label("Assumptions of the proof", CYAN, 28, weight="BOLD")), ("The body is rigid", bullet("Rigid body, exact measurements", size=28)), ("the torque has no", bullet("Torque without delay and without limit", size=28)), ("the proportional gain is", bullet("Same proportional gain for all axes", size=28)), ("With gains proportional to", callout("With compensation of the gyroscopic torque", AMBER, 28, head="Gains proportional to the inertia"))), gap=0.42)

    def p_stab_8(self, t):
        self.steps(t, (("", callout("Stable for every initial attitude", OKAY, 29)), ("The proof uses an", callout("Energy function decreases by damping", CYAN, 29)), ("It doesn't cover torque", callout("Limits, delays, noise, flexibility: separate analysis", ERR, 29))), self.KEY, 0.7)

    # -- 4 unwinding ----------------------------------------------------------------------------------------------------------
    def p_unwind_1(self, t):
        self.steps(t, (("", eq(r"\mathbf q \ \text{and} \ -\mathbf q", size=62, color=AMBER, cap="Same attitude")), ("For the controller it", callout("Vector part changes its sign", ERR, 28, head="Controller")), ("and with it the", callout("Direction of the torque changes", ERR, 28))), gap=0.7)

    def p_unwind_2(self, t):
        x = np.linspace(-60, 420, 300)
        p = Plot(self.FIG, (-60, 420), (-1.2, 1.2), "Angle of the error quaternion, °", "Torque / largest torque", [0, 90, 180, 270, 360], [-1, 0, 1])
        led = self.ledger(self.TXT, callout("Stable", OKAY, 28, head="Scalar part +1"), callout("Unstable", ERR, 28, head="Scalar part −1"), callout("Turned away from the correct attitude", AMBER, 28, head="Close to −1"), gap=0.55)
        self.show([p, p.line([-60, 420], [0, 0], DIM, 2), p.line(x, -np.sin(np.radians(x / 2)), CYAN, 5)])
        t.at("The one with a", p.dots([0], [0], OKAY, .15), led[0])
        t.at("The one with minus", p.dots([360], [0], ERR, .15), led[1])
        t.at("If the error quaternion", led[2])

    def p_unwind_3(self, t):
        o = np.array([-3.6, -.35])
        ring = Circle(radius=1.75, color=FAINT, stroke_width=3).move_to([*o, 0])
        z = lambda a, r=1.75: np.array([o[0] + r * np.cos(np.radians(a)), o[1] + r * np.sin(np.radians(a)), 0])                # noqa: E731
        led = self.ledger(self.RX, callout("Almost a full rotation", ERR, 28, head="Unwinding"), callout("Reaches the target", OKAY, 28, head="Stability proof"), callout("Says nothing about the path", AMBER, 28, head="Limit of the proof"), gap=0.6)
        self.show([ring, Dot(z(90), .13, color=OKAY), label("target", OKAY, 24).move_to(z(90) + UP * .4), Dot(z(55), .13, color=AMBER), label("start", AMBER, 24).move_to(z(55) + np.array([.6, .15, 0]))])
        t.at("makes almost a full", self._arc(o, 1.35, 55, -262, ERR), led[0])
        t.at("the spacecraft reaches the", led[1])
        t.at("The proof just doesn't", led[2])

    def p_unwind_4(self, t):
        a, b = run(350, mode="none", end=400), run(350, end=400)
        E = [np.trapezoid(size(o, 8), o[:, 0]) for o in (a, b)]
        assert round(done(a)) == 327 and round(done(b)) == 127 and round(E[0] / E[1]) == 22 and size(a, 5).max() / DEG > 3, (done(a), done(b), E)
        p = Plot(self.FIG, (0, 350), (0, 190), "Time, s", "Attitude error, °", [0, 100, 200, 300], [0, 60, 120, 180])
        led = self.ledger(self.TXT, callout("10°, scalar part negative", CYAN, 28, head="Start"), callout("350° in 327 s", ERR, 28, head="Turn"), callout("22 times larger", AMBER, 28, head="Torque impulse"), gap=0.6)
        k = slice(0, 3501, 20)
        self.show([p, led[0], p.line(b[k, 0], error(b)[k], OKAY, 4)])
        t.at("The satellite turns by", p.line(a[k, 0], error(a)[k], ERR, 5), led[1])
        t.at("The total torque impulse", led[2])

    def p_unwind_5(self, t):
        self.steps(t, (("", label("Sources of the other sign", CYAN, 28, weight="BOLD")), ("A star tracker or", bullet("Star tracker or attitude filter", size=28)), ("The reference from a", bullet("Reference from a mission planning tool", size=28)), ("The satellite then starts", callout("Full turn without any visible reason", ERR, 28, head="Result"))), gap=0.6)

    def p_unwind_6(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\tau = -k_p\,\operatorname{sign}(\delta q_4)\,\delta\mathbf q_v - k_d\,\boldsymbol\omega", size=58, color=AMBER, cap="With the sign of the scalar part")), ("If the scalar part", callout("Torque changes its direction, shorter path", OKAY, 28, head="Negative scalar part")), ("Both quaternions of the", callout("Same torque for both quaternions", CYAN, 28))), gap=0.7)

    def p_unwind_7(self, t):
        self.steps(t, (("", callout("Error quaternion with a positive scalar part", CYAN, 28, head="Alternative in the error module")), ("Both implementations are equivalent", callout("Same result", OKAY, 28, head="Both implementations")), ("but one of them", callout("Define it in the interface document and test it", AMBER, 28))), gap=0.7)

    def p_unwind_8(self, t):
        self.steps(t, (("", callout("Two quaternions for each attitude", CYAN, 29)), ("A controller that ignores", callout("Without the sign: turn of up to 360°", ERR, 29)), ("The sign of the", callout("Sign of the scalar part: shorter path", OKAY, 29))), self.KEY, 0.7)

    # -- 5 hysteresis ---------------------------------------------------------------------------------------------------------
    def p_hyst_1(self, t):
        a, b = np.linspace(90, 179.9, 80), np.linspace(180.1, 270, 80)
        p = Plot(self.FIG, (90, 270), (-1.2, 1.2), "Error angle, °", "Torque / largest torque", [90, 135, 180, 225, 270], [-1, 0, 1])
        led = self.ledger(self.TXT, callout("Both directions equally long", CYAN, 28, head="At 180°"), callout("Torque jumps", ERR, 28, head="Sign function"), callout("Noise changes the sign again and again", AMBER, 28, head="Chattering"), gap=0.55)
        self.show([p, p.line([90, 270], [0, 0], DIM, 2)])
        t.at("At an error of", led[0])
        t.at("the torque changes its", p.line(a, -np.sin(np.radians(a / 2)), CYAN, 5), p.line(b, np.sin(np.radians(b / 2)), CYAN, 5), p.line([180, 180], [-1, 1], ERR, 3, dash=True), led[1])
        t.at("small measurement noise is", led[2])

    @staticmethod
    def _noisy(mode):
        return run(180, mode=mode, width=.1 if mode == "memory" else 0, noise=.01, end=130)

    def p_hyst_2(self, t):
        o = self._noisy("sign")
        n = (np.diff(o[:, 11]) != 0).sum()
        assert n == 30 and 2 * .01 / DEG < 1.2, n
        p = Plot(self.FIG, (0, 15), (-160, 160), "Time, s", "Torque, mN·m", [0, 5, 10, 15], [-100, 0, 100])
        led = self.ledger(self.TXT, callout("Noise of about 1°", CYAN, 28, head="Coarse sensors"), callout("30 in the first seconds", ERR, 28, head="Changes of direction"), callout("Heat, vibrations, delay", AMBER, 28, head="Consequences"), gap=0.6)
        e = np.ones(3) / 3 ** .5
        self.show([p, led[0]])
        t.at("In the first seconds", p.line(o[:151, 0], 1e3 * o[:151, 8:11] @ e, ERR, 2.5), led[1])
        t.at("This heats the wheels", led[2])

    def p_hyst_3(self, t):
        self.steps(t, (("", callout("Effect is rare", CYAN, 28, head="Very small noise")), ("For any noise level", callout("Sequence of errors that keeps the system near 180°", ERR, 28, head="Theory, for any noise level")), ("The simple sign function", callout("Sign function isn't robust", AMBER, 28))), gap=0.7)

    def p_hyst_4(self, t):
        self.steps(t, (("", callout("Closed, like the surface of a sphere", CYAN, 28, head="Set of all attitudes")), ("It is proven that", callout("Can't stabilise one attitude from all initial attitudes", ERR, 28, head="Continuous feedback of the attitude")), ("A continuous law always", callout("At least one more rest position", AMBER, 28))), gap=0.7)

    def p_hyst_5(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\tau = -k_p\,h\,\delta\mathbf q_v - k_d\,\boldsymbol\omega, \qquad h \in \{-1, +1\}", size=54, color=AMBER, cap="Memory h instead of the sign")), ("It changes only if", callout("Scalar part has crossed zero by more than δ", CYAN, 28, head="Change of h")), ("The controller decides once", callout("One decision, then the same direction", OKAY, 28))), gap=0.7)

    def p_hyst_6(self, t):
        o = self._noisy("memory")
        assert (np.diff(o[:, 11]) == 0).all()
        d = .25
        p = Plot(self.FIG, (-1, 1), (-1.5, 1.5), "Scalar part of the error", "Memory h", [-1, -.5, 0, .5, 1], [-1, 0, 1])
        led = self.ledger(self.TXT, eq(r"h\,\delta q_4 \ge -\delta", size=46, color=OKAY, cap="Keeps its value while"), callout("No change of h", OKAY, 28, head="Simulation, δ = 0.1"), callout("Immediately", CYAN, 28, head="Start of the turn"), gap=0.6)
        self.show([p, p.line([-1, d], [-1, -1], CYAN, 5), p.line([-d, 1], [1, 1], CYAN, 5)])
        t.at("The memory keeps its", VGroup(arrow2(p.at(d, -1), p.at(d, .98), AMBER, 4), arrow2(p.at(-d, 1), p.at(-d, -.98), AMBER, 4)), p.tag("−δ", -d, 0, AMBER, side=LEFT), p.tag("+δ", d, 0, AMBER, side=RIGHT), led[0])
        t.at("In our simulation with", led[1])
        t.at("the satellite starts the", led[2])

    def p_hyst_7(self, t):
        x = np.linspace(0, 1, 101)
        far = 180 + 2 / DEG * np.arcsin(x)
        a = 180 + 2 / DEG * np.arcsin(.1)
        assert round(a) == 191 and round(360 - a) == 169
        p = Plot(self.FIG, (0, 1), (180, 370), "Width δ", "Longest turn, °", [0, .25, .5, .75, 1], [180, 240, 300, 360])
        led = self.ledger(self.TXT, callout("191° instead of 169°", AMBER, 28, head="δ = 0.1"), callout("Simple sign", CYAN, 28, head="δ = 0"), callout("Full unwinding", ERR, 28, head="δ ≥ 1"), gap=0.6)
        self.show([p, p.line(x, far, CYAN, 5)])
        t.at("it can turn up", p.dots([.1], [a], AMBER, .13), led[0])
        t.at("gives the simple sign", led[1])
        t.at("and a width of", p.dots([1], [360], ERR, .13), led[2])

    def p_hyst_8(self, t):
        self.steps(t, (("", callout("Several times the noise of the scalar part", CYAN, 28, head="Width")), ("For a star tracker", bullet("Star tracker: very small value", size=28)), ("When the controller is", callout("Sign of the first scalar part", OKAY, 28, head="Initial value of h")), ("otherwise an unnecessary long", callout("Wrong initial value: long turn possible", ERR, 28))), gap=0.5)

    def p_hyst_9(self, t):
        self.steps(t, (("", callout("Sign without memory: chattering near 180°", ERR, 29)), ("No continuous law avoids", callout("No continuous law solves the problem", CYAN, 29)), ("A memory variable with", callout("Hysteresis: clear decision, slightly longer path", OKAY, 29))), self.KEY, 0.7)

    # -- 6 gyroscopic ---------------------------------------------------------------------------------------------------------
    def p_gyro_1(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\omega\times(\mathbf J\,\boldsymbol\omega)", size=66, color=AMBER, cap="Gyroscopic torque")), ("It is zero if", callout("Zero", OKAY, 28, head="Rotation about a principal axis")), ("For any other axis", callout("Direction of the rotation changes", ERR, 28, head="Any other axis"))), gap=0.7)

    def p_gyro_2(self, t):
        g = lambda r: 1e3 * np.linalg.norm(np.cross(np.ones(3), BODY)) / 3 * (r * DEG) ** 2            # noqa: E731
        orb = 360 / 95.6 / 60
        assert round(1e3 * g(orb)) == 9 and round(g(1), 1) == 2.3 and round(g(3)) == 21, (g(orb), g(1), g(3))
        x = np.array([.03, 10 ** .7])
        p = Plot(self.FIG, (-1.5, .7), (-3, 2), "Rate, °/s", "Gyroscopic torque, mN·m", [-1, 0], [-3, -2, -1, 0, 1, 2], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("9 µN·m", OKAY, 28, head="Orbital rate"), callout("2.3 mN·m", CYAN, 28, head="1 °/s"), callout("About 20 mN·m, the limit", ERR, 28, head="3 °/s"), gap=0.6)
        x = np.array([10 ** -1.5, 10 ** .7])
        self.show([p, p.line(x, g(x), DIM, 4)])
        t.at("it is only nine", p.dots([orb], [g(orb)], OKAY, .13), led[0])
        t.at("At one degree per", p.dots([1], [g(1)], CYAN, .13), led[1])
        t.at("at three degrees per", p.dots([3], [g(3)], ERR, .13), p.line(x, [20, 20], AMBER, 3, dash=True), led[2])

    def p_gyro_3(self, t):
        o = run(150)
        d = aside(o)
        assert round(d.max()) == 11 and round(size(o, 5).max() / DEG, 1) == 2.7, d.max()
        p = Plot(self.FIG, (0, 200), (0, 12), "Time, s", "Deviation from the shortest path, °", [0, 50, 100, 150, 200], [0, 4, 8, 12])
        led = self.ledger(self.TXT, callout("Equal gains: no influence", OKAY, 28, head="Stability"), callout("2.7 °/s", CYAN, 28, head="Largest rate"), callout("Up to 11°", ERR, 28, head="Deviation"), gap=0.6)
        k = slice(0, 2001, 10)
        self.show([p, led[0]])
        t.at("the rate reaches two", led[1])
        t.at("the satellite deviates by", p.line(o[k, 0], d[k], ERR, 5), led[2])

    def p_gyro_4(self, t):
        self.steps(t, (("", callout("Deviation can violate a constraint (camera and Sun)", ERR, 28, head="Path")), ("It calculates the cross", eq(r"\boldsymbol\tau = \boldsymbol\omega\times(\mathbf J\,\boldsymbol\omega) - k_p\,h\,\delta\mathbf q_v - k_d\,\boldsymbol\omega", size=52, color=AMBER, cap="Compensation")), ("This also completes the", callout("Completes the proof for gains proportional to J", OKAY, 28))), gap=0.7)

    def p_gyro_5(self, t):
        a, b, c = run(150), run(150, model=(1, 1, 1)), run(150, model=(1.05, .95, 1.05))
        assert aside(b).max() < .1 and round(aside(c).max(), 1) == 2.5, (aside(b).max(), aside(c).max())
        p = Plot(self.FIG, (0, 200), (0, 12), "Time, s", "Deviation from the shortest path, °", [0, 50, 100, 150, 200], [0, 4, 8, 12])
        led = self.ledger(self.TXT, callout("Below 0.1°", OKAY, 28, head="Exact inertia"), callout("2.5°", AMBER, 28, head="Inertia wrong by 5 %"), callout("Improves the path only", CYAN, 28, head="Compensation"), gap=0.6)
        k = slice(0, 2001, 10)
        self.show([p, p.line(a[k, 0], aside(a)[k], DIM, 3, dash=True), p.line(b[k, 0], aside(b)[k], OKAY, 5), led[0]])
        t.at("If the assumed inertias", p.line(c[k, 0], aside(c)[k], AMBER, 5), led[1])
        t.at("The compensation is therefore", led[2])

    def p_gyro_6(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\omega\times(\mathbf J\,\boldsymbol\omega + \mathbf h)", size=62, color=AMBER, cap="With reaction wheels, h: momentum of the wheels")), ("For a fast wheel", callout("Can be larger than the part of the body", ERR, 28, head="Fast wheel")), ("The compensation must then", callout("Total momentum, needs the measured wheel speed", OKAY, 28, head="Compensation"))), gap=0.7)

    def p_gyro_7(self, t):
        self.steps(t, (("", callout("Couples the axes, square of the rate", CYAN, 29)), ("A regulation controller with", callout("Equal gains: stable without compensation", OKAY, 29)), ("The compensation keeps the", callout("Compensation: shortest path, needs J and h", AMBER, 29))), self.KEY, 0.7)

    # -- 7 limits -------------------------------------------------------------------------------------------------------------
    def p_limit_1(self, t):
        o = run(150)
        assert round(1e3 * size(o, 8).max()) == 112
        p = Plot(self.FIG, (0, 150), (0, 120), "Time, s", "Torque, mN·m", [0, 50, 100, 150], [0, 40, 80, 120])
        led = self.ledger(self.TXT, callout("112 mN·m at the start", ERR, 28, head="Turn of 150°"), callout("20 mN·m", AMBER, 28, head="Wheels"), callout("Not valid", CYAN, 28, head="Stability proof"), gap=0.6)
        k = slice(0, 1501, 8)
        self.show([p, p.line(o[k, 0], 1e3 * size(o, 8)[k], ERR, 5), led[0]])
        t.at("The wheels produce twenty", p.line([0, 150], [20, 20], AMBER, 4, dash=True), led[1])
        t.at("The command is saturated", led[2])

    def p_limit_2(self, t):
        a = np.array([30.0, 18, 6])
        b = np.minimum(a, 20)
        w = np.degrees(np.arccos(a @ b / np.linalg.norm(a) / np.linalg.norm(b)))
        assert round(w) == 11
        tab = self._table(["Torque, mN·m", "x", "y", "z"], [["Command", "30", "18", "6"], ["Limit for each axis", "20", "18", "6"]], align="lrrr", size=30, dy=1.0, width=11.6, colors={0: CYAN, 1: ERR}, at=(-5.8, 2.1))
        self.show([tab.head])
        t.at("A command of thirty", tab.r[0])
        t.at("becomes twenty", tab.r[1])
        t.at("The direction differs by", callout("Direction changed by 11°", AMBER, 28, head="Result")(11.6).move_to([0, -1.9, 0]))

    def p_limit_3(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\tau_{\mathrm{limited}} = \boldsymbol\tau\,\min\!\left(1, \frac{\tau_{\max}}{|\boldsymbol\tau|}\right)", size=54, color=AMBER, cap="Scaling of the vector")), ("The direction remains correct", callout("Correct direction", OKAY, 28, head="Advantage")), ("but the available torque", callout("Available torque not fully used", ERR, 28, head="Disadvantage"))), gap=0.6)

    def p_limit_4(self, t):
        self.steps(t, (("", callout("Braking starts when damping exceeds the proportional term", CYAN, 28, head="Controller")), ("This moment was selected", callout("Selected for unlimited torque", AMBER, 28, head="Moment of braking")), ("With limited torque the", callout("Can't stop in time, passes the target, returns", ERR, 28, head="Limited torque"))), gap=0.7)

    def p_limit_5(self, t):
        a, b = run(150, limit=True, end=350), run(150, w=.1, limit=True, end=350)
        assert signed(a).min() > -2 and round(-signed(b).min()) == 49 and done(b) > done(a), (signed(a).min(), signed(b).min(), done(a), done(b))
        p = Plot(self.FIG, (0, 300), (-60, 160), "Time, s", "Attitude error, °", [0, 100, 200, 300], [-50, 0, 50, 100, 150])
        led = self.ledger(self.TXT, callout("Overshoot below 2°", OKAY, 28, head="0.05 rad/s"), callout("Overshoot 49°", ERR, 28, head="0.1 rad/s"), callout("Slower large turns", AMBER, 28, head="Higher gains"), gap=0.6)
        k = slice(0, 3001, 15)
        self.show([p, p.line([0, 300], [0, 0], DIM, 2), p.line(a[k, 0], signed(a)[k], OKAY, 5), led[0]])
        t.at("If we double the", p.line(b[k, 0], signed(b)[k], ERR, 5), led[1])
        t.at("Higher gains make a", led[2])

    def p_limit_6(self, t):
        o = run(150, limit=True, end=450, top=.5)
        assert size(o, 8).max() < LIMIT and -.5 < signed(o).min() and 395 < done(o) < 410, (size(o, 8).max(), signed(o).min(), done(o))
        p = Plot(self.FIG, (0, 450), (-10, 160), "Time, s", "Attitude error, °", [0, 100, 200, 300, 400], [0, 50, 100, 150])
        led = self.ledger(self.TXT, callout("Error → desired rate → torque", CYAN, 28, head="Sequence"), callout("0.5 °/s", AMBER, 28, head="Rate limit"), callout("No saturation, 400 s", OKAY, 28, head="Result"), gap=0.6)
        k = slice(0, 4500, 20)
        self.show([p, led[0]])
        t.at("With zero point five", p.line(o[k, 0], signed(o)[k], OKAY, 5), led[1])
        t.at("the overshoot is below", led[2])

    def p_limit_7(self, t):
        a, b = (abs(run(150, limit=True, end=e, top=v)[:, 6]).max() * BODY[1] for e, v in ((350, 0.0), (450, .5)))
        assert round(a, 1) == .8 and round(b, 2) == .16, (a, b)
        tab = self._table(["Turn of 150°", "Largest momentum, pitch wheel"], [["Without a rate limit", "0.79 N·m·s"], ["Rate limit 0.5 °/s", "0.16 N·m·s"]], align="lr", size=30, dy=1.0, width=12.4, colors={0: ERR, 1: OKAY}, at=(-6.2, 2.1))
        assert round(a, 2) == .79
        self.show([tab.head])
        t.at("Without a rate limit", tab.r[0])
        t.at("with the limit only", tab.r[1])
        t.at("The wheel size therefore", callout("Wheel size determines the possible speed of a turn", AMBER, 28)(12.4).move_to([0, -1.9, 0]))

    def p_limit_8(self, t):
        self.steps(t, (("", callout("Attitude, rate and torque within all limits", CYAN, 28, head="Planned profile")), ("The controller only corrects", callout("Corrects small deviations", OKAY, 28, head="Controller")), ("An open-loop profile alone", callout("Sensitive to model errors", ERR, 28, head="Profile without feedback"))), gap=0.7)

    def p_limit_9(self, t):
        self.steps(t, (("", callout("Limited torque changes large turns", ERR, 29)), ("Preserve the direction of", callout("Keep the direction, limit the rate, plan", OKAY, 29)), ("Higher gains don't make", callout("Higher gains don't help in saturation", AMBER, 29))), self.KEY, 0.7)

    # -- 8 verification -------------------------------------------------------------------------------------------------------
    def p_verify_1(self, t):
        n = [node(s, 2.95, 1.15, c, at=(x, y, 0), size=22) for s, c, x, y in (("1  Attitude, rate", CYAN, -5.0, 1.2), ("2  Error", CYAN, -1.65, 1.2), ("3  Memory h", AMBER, 1.7, 1.2), ("4  Torque", AMBER, 5.05, 1.2), ("5  Limit", ERR, 5.05, -.9), ("6  Wheels", OKAY, 1.7, -.9))]
        self.show([])
        t.at("it reads the estimated", n[0])
        t.at("calculates the error quaternion", link(n[0], n[1]), n[1])
        t.at("updates the memory variable", link(n[1], n[2]), n[2])
        t.at("calculates the torque", link(n[2], n[3]), n[3])
        t.at("limits it", link(n[3], n[4]), n[4])
        t.at("distributes it to the", link(n[4], n[5]), n[5])
        t.at("Between two cycles the", callout("Torque constant between cycles", CYAN, 27)(6.6).move_to([-3.3, -.9, 0]))

    def p_verify_2(self, t):
        self.steps(t, (("", callout("Same sequence as the software", CYAN, 28, head="Simulation")), ("The controller is called", bullet("Controller with the cycle of the software", size=28)), ("the torque is held", bullet("Constant torque, smaller integration step", size=28)), ("A simulation with a", callout("Continuous controller hides the effect of the cycle", ERR, 28))), gap=0.6)

    def p_verify_3(self, t):
        self.steps(t, (("", callout("Sign test", AMBER, 28, head="Test 1")), ("Start with a small", bullet("Small positive error: negative torque, same axis", size=28)), ("Then repeat the test", bullet("Opposite sign of the quaternion: same result", size=28)), ("This test takes minutes", callout("Finds the most frequent errors", OKAY, 28))), gap=0.6)

    def p_verify_4(self, t):
        self.steps(t, (("", callout("Small turns and linear theory", AMBER, 28, head="Test 2")), ("The measured frequency and", callout("Frequency and damping of each axis", CYAN, 28, head="Comparison")), ("A frequency that is", callout("Frequency wrong by 1.4: error with the factor 1/2", ERR, 28))), gap=0.7)

    def p_verify_5(self, t):
        self.steps(t, (("", callout("Difficult cases, with noise and delays", AMBER, 28, head="Test 3")), ("These are errors close", bullet("Error close to 180°", size=28)), ("an initial rate in", bullet("Initial rate in the wrong direction", size=28)), ("a reference with the", bullet("Reference with the opposite sign", size=28)), ("saturated wheels", bullet("Saturated wheels, high momentum in one wheel", size=28))), gap=0.45)

    def p_verify_6(self, t):
        self.steps(t, (("", callout("Initial attitude, inertia, wheels, sensor errors", CYAN, 28, head="Monte Carlo analysis")), ("The result is a", callout("Settling time, torque, deviation from the path", AMBER, 28, head="Distributions")), ("These numbers are compared", callout("Comparison with the requirements", OKAY, 28))), gap=0.7)

    def p_verify_7(self, t):
        self.steps(t, (("", callout("Real cycle and real limits", CYAN, 29)), ("Check the signs first", callout("Signs, linear behaviour, difficult cases", OKAY, 29)), ("A quaternion controller has", callout("Some errors are invisible for small angles", ERR, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Quaternion product", CYAN, 28, head="Attitude error")), ("The controller uses its", callout("Vector part and rate", AMBER, 28, head="Controller")), ("It is stable for", callout("All initial attitudes; second order for small errors", OKAY, 28, head="Stability"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Two signs for each attitude", CYAN, 28, head="Quaternion")), ("The sign of the", callout("Prevents unwinding", OKAY, 28, head="Sign of the scalar part")), ("and a memory with", callout("Prevents chattering close to 180°", OKAY, 28, head="Hysteresis"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Influences the path of a large turn", CYAN, 28, head="Gyroscopic torque")), ("Limited torque requires a", callout("Limited rate or planned profile", AMBER, 28, head="Limited torque")), ("The verification must include", callout("Cycle time, noise, all limits", OKAY, 28, head="Verification"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Controller, hysteresis, torque limit, simulation", CYAN, 28, head="Lesson")), ("The next lecture divides", callout("Inner loop for the rate, outer loop for the attitude", OKAY, 28, head="Lecture 7.5")), ("It then distributes force", callout("Force and torque for several actuators", AMBER, 28))), gap=0.7)
