"""m07.L5 Cascaded loops and allocation: the pictures (script: L5_cascade_allocation.script.md).

Not shown, because they are exercises of the course: the closed attitude loop with its damping ratio or natural frequency as a formula, the
mixer matrix or one of its rows, its inverse, the force of a motor from a formula, which motors speed up for a yaw torque, and the factor
by which the yaw torque is reduced."""

from functools import lru_cache

from manim import DoubleArrow

from adcs_academy.lecture_pro import *  # noqa: F403

DEG = np.pi / 180
MASS, ROLL, YAW, LAG = 1.5, .015, .027, .025                                        # kg, kg m², kg m², s: drone of this lecture
ARM, DRAG, LOW, HIGH = .22, .015, .2, 9.0                                           # m, m, N, N
FREQ = np.logspace(-1, 3, 40000)
S = 1j * FREQ


def inner(w=25.0, lag=LAG):
    """Gains of the PI rate controller for the crossover frequency w (corner frequency of the integral term w/10)."""
    kp = 1 / abs((1 + .1) / (1j * w * ROLL) / (1 + 1j * w * LAG) * (1 + .1 / 1j) / 1.1)
    return kp, .1 * w * kp


KP, KI = inner()


def rate_loop(lag=LAG):
    return (KP + KI / S) / (lag * S + 1) / (ROLL * S)


def cross(L):
    m = abs(L)
    k = np.where((m[:-1] > 1) & (m[1:] <= 1))[0][-1]
    return FREQ[k], 180 + np.degrees(np.unwrap(np.angle(L)))[k]


T_IN = rate_loop() / (1 + rate_loop())


def outer_gain(ratio):
    k = np.argmin(abs(FREQ - 25 / ratio))
    return FREQ[k] / abs(T_IN[k])


@lru_cache
def run(k, ref=1.0, end=3.0, dist=0.0, ki=KI, top=0.0, limit=0.0, hold=0.0, h=1e-3):
    """Step of the attitude. Columns: time, attitude, rate, torque, torque command, integrator. hold: the vehicle can't move until then."""
    th = om = tq = mem = 0.0
    out = []
    for i in range(int(end / h)):
        c = k * (ref - th)
        c = float(np.clip(c, -top, top)) if top else c
        e = c - om
        u = KP * e + mem
        v = float(np.clip(u, -limit, limit)) if limit else u
        if v == u:
            mem += ki * e * h
        out.append((i * h, th, om, tq, u, mem))
        for _ in range(4):
            tq += h / 4 * (v - tq) / LAG
            if i * h >= hold:
                om += h / 4 * (tq + dist) / ROLL
                th += h / 4 * om
    return np.array(out)


HOVER = MASS * 9.81 / 4
LEVER = ARM / 2 ** .5
FREE = min(HOVER - LOW, HIGH - HOVER)


def wheels():
    """Pyramid with four wheels, pitch is the preferred axis."""
    a, b = (2 / 3) ** .5, 3 ** -.5
    return np.array([[a, -a, 0, 0], [b, b, b, b], [0, 0, a, -a]])


def smallest(W, v):
    """Largest wheel torque of the best distribution (scan of the null space of four wheels)."""
    n = np.linalg.svd(W)[2][-1]
    x = np.linalg.pinv(W) @ v
    return abs(x[:, None] + np.outer(n, np.linspace(-3, 3, 6001))).max(axis=0).min()


def forces(cmd):
    """Forces of the four rotors, from the geometry of the lesson (solved numerically)."""
    p = LEVER * np.array([[1, 1, 0], [-1, -1, 0], [1, -1, 0], [-1, 1, 0]])
    spin = [1, 1, -1, -1]
    M = np.array([[1, *(np.cross(r, [0, 0, -1]) + [0, 0, DRAG * s])] for r, s in zip(p, spin)]).T
    return M, np.linalg.solve(M, np.array(cmd, float))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    def _chain(self, y=.9):
        a, b, c = (node(s, 2.9, 1.2, col, sub=u, at=(x, y, 0), size=24) for s, u, col, x in (("Attitude control", "outer loop", AMBER, -4.9), ("Rate control", "inner loop", CYAN, -.6), ("Vehicle", "actuators, body", OKAY, 3.7)))
        return a, b, c

    def _back(self, x0, x1, y, dy, lab, c):
        z = [np.array([x, v, 0]) for x, v in ((x0, y - .6), (x0, y - dy), (x1, y - dy), (x1, y - .62))]
        return VGroup(VMobject(color=c, stroke_width=3).set_points_as_corners(z[:3]), arrow2(z[2], z[3], c, 3), label(lab, c, 24).move_to([(x0 + x1) / 2, y - dy - .3, 0]))

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 7   Control   |   Lecture 5", CYAN, 24), para("Cascaded loops and allocation", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.3, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Outer loop", "attitude", AMBER, -5.0), ("Inner loop", "rate", CYAN, -.6), ("Allocation", "wheels or rotors", OKAY, 3.8))]
        self.show([head])
        t.at("A cascade divides the", b[1], link(b[0], b[1]), b[0])
        t.at("The allocation then distributes", link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", callout("One law from attitude and rate to torque", CYAN, 28, head="Lecture 7.4")), ("Real vehicles need more", label("Real vehicles", AMBER, 28, weight="BOLD")), ("The torque comes from", bullet("Four rotors or four reaction wheels", size=28)), ("each of them has", bullet("Limits of each actuator", size=28)), ("several disturbances and delays", bullet("Disturbances and delays at different places", size=28))), gap=0.45)

    def p_open_3(self, t):
        self.steps(t, (("", callout("Four rotors, strongly coupled, saturate often", CYAN, 28, head="Drone")), ("The second is a", callout("Four reaction wheels, more actuators than axes", AMBER, 28, head="Satellite")), ("Both use the same", callout("Cascade and allocation", OKAY, 28, head="Common ideas"))), gap=0.7)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Crossover frequency, phase margin, integral action, quaternion controller", CYAN, 28, head="Assumed (lectures 7.2 and 7.4)")), ("Two results are your", label("Your own work", AMBER, 28, weight="BOLD")), ("You derive the inverse", bullet("Inverse of the mixer matrix", size=28)), ("and the damping ratio", bullet("Damping ratio of a simple cascade", size=28))), gap=0.55)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one explains", "section two the", "and section three the", "Section four treats", "Section five describes", "and section six redundant", "Section seven is", "and section eight about"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("design a rate loop", bullet("Design a rate loop and an attitude loop", size=28)), ("You can describe how", bullet("Describe actuators and invert the relation", size=28)), ("You can define what", bullet("Define and verify the behaviour at the limits", size=28))), self.WIDE, 0.55)

    # -- 1 cascade ------------------------------------------------------------------------------------------------------------
    def p_chain_1(self, t):
        a, b, c = self._chain()
        self.show([a])
        t.at("calculates a rate command", link(a, b, "rate"), b)
        t.at("The rate controller compares", self._back(3.2, -.6, .9, 1.35, "measured rate", CYAN))
        t.at("calculates a torque command", link(b, c, "torque"), c)
        t.at("The output of one", self._back(4.2, -4.9, .9, 2.55, "measured attitude", AMBER))

    def p_chain_2(self, t):
        self.steps(t, (("", callout("Same torque as the law of lecture 7.4", CYAN, 28, head="Both controllers proportional, no limits")), ("Only the grouping of", callout("Different grouping of the terms", AMBER, 28)), ("The advantages appear when", callout("Integral action, limits, different cycle times", OKAY, 28, head="Advantages of the cascade"))), gap=0.7)

    def p_chain_3(self, t):
        tab = self._table(["System", "Loops, from the outside to the inside"], [["Electrical drive", "position, velocity, current"], ["PX4 (drones)", "position, velocity, attitude, rate"], ["Satellite", "attitude, rate, often wheel electronics"]], align="ll", size=29, dy=1.05, width=12.6, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-6.3, 1.9))
        self.show([tab.head])
        t.at("An electrical drive uses", tab.r[0])
        t.at("The flight software P", tab.r[1])
        t.at("In a satellite", tab.r[2])

    def p_chain_4(self, t):
        assert round(.03 * 2 ** .5 * 250, 1) == 10.6
        self.steps(t, (("", callout("The gyro measures the rate directly", OKAY, 28, head="Reason 1: measurement")), ("The difference of two", callout("Amplifies the noise", ERR, 28, head="Difference of two attitudes")), ("With zero point zero", eq(r"\sqrt2 \cdot 0.03^\circ \cdot 250\ \mathrm{s^{-1}} = 10.6\ ^\circ/\mathrm{s}", size=50, color=AMBER, cap="Noise of the difference"))), gap=0.7)

    def p_chain_5(self, t):
        self.steps(t, (("", callout("Torque changes the rate first, the attitude later", CYAN, 28, head="Reason 2: disturbances")), ("The rate loop reacts", callout("Reacts immediately", OKAY, 28, head="Rate loop")), ("A controller that uses", callout("Must wait for the error", ERR, 28, head="Control with the attitude only"))), gap=0.7)

    def p_chain_6(self, t):
        self.steps(t, (("", callout("One loop after another, inner loop first", CYAN, 28, head="Reason 3: design process")), ("If a motor is", callout("Design only the rate controller again", AMBER, 28, head="New motor")), ("the attitude controller remains", callout("Attitude controller unchanged", OKAY, 28))), gap=0.7)

    def p_chain_7(self, t):
        self.steps(t, (("", callout("Outer controller sets the reference of the inner", CYAN, 29)), ("The inner loop uses", callout("Inner loop: direct measurement, early reaction", OKAY, 29)), ("Each loop has a", callout("Clear interfaces for design, limits and tests", AMBER, 29))), self.KEY, 0.7)

    # -- 2 rate loop ----------------------------------------------------------------------------------------------------------
    def p_rate_1(self, t):
        n = [node(s, 3.0, 1.2, c, sub=u, at=(x, 1.0, 0), size=25) for s, u, c, x in (("Motors", "lag of first order", AMBER, -4.6), ("Inertia", "integral", CYAN, .2))]
        r = label("rate", OKAY, 27).move_to([3.7, 1.0, 0])
        e = eq(r"\frac{1}{T_m s + 1}\cdot\frac{1}{J s}", size=62, color=CYAN, cap="Controlled system")(6)
        e.move_to([-6.1, -1.5, 0], aligned_edge=LEFT)
        self.show([label("Roll axis of a drone", CYAN, 28, weight="BOLD").move_to([-6.1, 2.35, 0], aligned_edge=LEFT)])
        t.at("The motors follow a", n[0])
        t.at("The torque then accelerates", link(n[0], n[1], "torque"), n[1])
        t.at("so the rate is", arrow2(n[1].get_right() + RIGHT * .1, r.get_left() + LEFT * .15, OKAY, 3), r, e)

    def p_rate_2(self, t):
        tab = self._table(["Drone", "Value"], [["Mass", "1.5 kg"], ["Roll inertia", "0.015 kg·m²"], ["Time constant of the motors", "25 ms"], ["Force of a rotor", "0.2 to 9 N"]], align="ll", size=30, dy=1.0, width=11.6, colors={1: CYAN, 2: AMBER, 3: OKAY}, at=(-5.8, 2.2))
        self.show([tab.head])
        t.at("has a mass of", tab.r[0])
        t.at("and a roll inertia", tab.r[1])
        t.at("The time constant of", tab.r[2])
        t.at("Each rotor produces", tab.r[3])

    def p_rate_3(self, t):
        assert round(np.degrees(np.arctan(.1))) == 6
        self.steps(t, (("", eq(r"\tau = \left(k_p + \frac{k_i}{s}\right)(\omega_{\mathrm{cmd}} - \omega)", size=54, color=AMBER, cap="Rate controller")), ("The integral term compensates", callout("Constant torque, for example from the centre of mass", CYAN, 28, head="Integral term")), ("Its corner frequency is", callout("Corner frequency: 1/10 of the crossover, costs 6°", OKAY, 28))), gap=0.65)

    def p_rate_4(self, t):
        L = rate_loop()
        w, p = cross(L)
        assert round(w) == 25 and round(p) == 52, (w, p)
        P = Plot(self.FIG, (0, 3), (-3, 3), "Frequency, rad/s", "Magnitude of the open loop", [0, 1, 2, 3], [-2, 0, 2], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("25 rad/s", CYAN, 28, head="Crossover"), callout("Steeper curve", AMBER, 28, head="Motor lag"), callout("52°", OKAY, 28, head="Phase margin"), gap=0.6)
        k = np.where((FREQ >= 1) & (abs(L) > 1e-3))[0][::150]
        self.show([P, P.line([1, 1000], [1, 1], DIM, 2, dash=True)])
        t.at("The figure shows the", P.line(FREQ[k], abs(L)[k], CYAN, 5), P.dots([w], [1], CYAN, .13), led[0])
        t.at("the motor lag makes", led[1])
        t.at("The phase margin is", led[2])

    def p_rate_5(self, t):
        w, p = cross(rate_loop())
        assert round(1e3 * p * DEG / w) in (36, 37) and round(5e-3 * w / DEG) == 7, p * DEG / w
        tab = self._table(["Additional delay", "Phase margin"], [["0", "52°"], ["5 ms", "45°"], ["37 ms", "0"]], align="lr", size=30, dy=1.0, width=11.6, colors={0: OKAY, 1: AMBER, 2: ERR}, at=(-5.8, 2.2))
        assert round(p - 5e-3 * w / DEG) == 45
        self.show([tab.head, tab.r[0]])
        t.at("together easily need five", tab.r[1])
        t.at("The complete margin is", tab.r[2])
        t.at("The inner loop is", callout("Rate loop: most time-critical part of the software", CYAN, 28)(11.6).move_to([0, -2.5, 0]))

    def p_rate_6(self, t):
        m = abs(T_IN)
        assert round(np.interp(5, FREQ, m), 2) == 1.08 and 40 < FREQ[np.where(m > 2 ** -.5)[0][-1]] < 42
        P = Plot(self.FIG, (0, 2.3), (0, 1.3), "Frequency, rad/s", "Rate / commanded rate", [0, 1, 2], [0, .5, 1], logx=True)
        led = self.ledger(self.TXT, callout("Follows the command", OKAY, 28, head="Low frequencies"), callout("Deviation 8 %", AMBER, 28, head="5 rad/s"), callout("Can't follow", ERR, 28, head="Above 40 rad/s"), gap=0.6)
        k = np.where((FREQ >= 1) & (FREQ < 199))[0][::100]
        self.show([P, P.line([1, 199], [1, 1], DIM, 2, dash=True), P.line(FREQ[k], m[k], CYAN, 5)])
        t.at("At low frequencies the", led[0])
        t.at("At five radians per", P.dots([5], [np.interp(5, FREQ, m)], AMBER, .13), led[1])
        t.at("Above about forty", P.dots([41], [np.interp(41, FREQ, m)], ERR, .13), led[2])

    def p_rate_7(self, t):
        self.steps(t, (("", callout("Rate loop alone, attitude loop switched off", CYAN, 28, head="First test")), ("a small step of", bullet("Small step of the rate command", size=28)), ("The response must agree", bullet("Compare sign, rise time and overshoot", size=28)), ("An error at this", callout("Outer loop can't correct an error at this level", ERR, 28))), gap=0.6)

    def p_rate_8(self, t):
        self.steps(t, (("", callout("As fast as actuators and delays permit", CYAN, 29)), ("Its integral term removes", callout("Integral term: no effect of constant torques", AMBER, 29)), ("Below its bandwidth", callout("Closed loop: almost an ideal actuator for the rate", OKAY, 29))), self.KEY, 0.7)

    # -- 3 attitude loop ------------------------------------------------------------------------------------------------------
    def p_att_1(self, t):
        n = [node(s, 3.2, 1.2, c, sub=u, at=(x, 1.0, 0), size=25) for s, u, c, x in (("Attitude control", "one gain", AMBER, -4.8), ("Closed rate loop", "almost 1", CYAN, -.2), ("Integrator", "attitude", OKAY, 4.4))]
        self.show([n[1]])
        t.at("the attitude is simply", link(n[1], n[2]), n[2])
        t.at("An integrator needs only", link(n[0], n[1]), n[0])
        t.at("The attitude loop therefore", callout("A single gain for each axis", AMBER, 28, head="Attitude loop")(11.8).move_to([0, -1.5, 0]))

    def p_att_2(self, t):
        assert round(100 * (5 / outer_gain(5) - 1)) == 8
        self.steps(t, (("", callout("Crossover frequency equals the gain", CYAN, 28, head="Ideal rate loop")), ("Our design value is", callout("5 rad/s, one fifth of the inner crossover", AMBER, 28, head="Design value")), ("The real rate loop", callout("Changes the gain by 8 %, use it in the calculation", OKAY, 28, head="Real rate loop"))), gap=0.7)

    def _step(self, P, r, c, sw=5):
        o = run(outer_gain(r))
        k = slice(0, 2000, 8)
        return P.line(o[k, 0], o[k, 1], c, sw)

    def p_att_3(self, t):
        o = run(outer_gain(5))
        e = o[np.where(abs(o[:, 1] - 1) > .02)[0][-1], 0]
        assert o[:, 1].max() < 1.001 and round(e, 2) == .85, e
        P = Plot(self.FIG, (0, 2), (0, 1.6), "Time, s", "Attitude / reference", [0, .5, 1, 1.5, 2], [0, .5, 1, 1.5])
        led = self.ledger(self.TXT, callout("5", CYAN, 28, head="Ratio of the crossovers"), callout("No overshoot", OKAY, 28, head="Response"), callout("0.85 s to 2 %", AMBER, 28, head="Settling time"), gap=0.6)
        self.show([P, P.line([0, 2], [1, 1], DIM, 2, dash=True)])
        t.at("With a ratio of", self._step(P, 5, CYAN), led[0])
        t.at("without overshoot", led[1])
        t.at("It is within two", led[2])

    def p_att_4(self, t):
        v = [100 * run(outer_gain(r))[:, 1].max() - 100 for r in (2, 1)]
        assert round(v[0], 1) == 6.5 and round(v[1]) == 45, v
        P = Plot(self.FIG, (0, 2), (0, 1.6), "Time, s", "Attitude / reference", [0, .5, 1, 1.5, 2], [0, .5, 1, 1.5])
        led = self.ledger(self.TXT, callout("Overshoot 6.5 %", AMBER, 28, head="Ratio 2"), callout("Overshoot 45 %", ERR, 28, head="Ratio 1"), callout("Worse response", CYAN, 28, head="Higher gain"), gap=0.6)
        self.show([P, P.line([0, 2], [1, 1], DIM, 2, dash=True), self._step(P, 5, CYAN, 4)])
        t.at("With a ratio of", self._step(P, 2, AMBER), led[0])
        t.at("With equal crossover frequencies", self._step(P, 1, ERR), led[1])
        t.at("The higher gain has", led[2])

    def p_att_5(self, t):
        v = [cross(outer_gain(r) * T_IN / S)[1] for r in (5, 2, 1)]
        assert [round(x) for x in v] == [82, 64, 26], v
        tab = self._table(["Inner / outer crossover", "Phase margin, attitude loop"], [["5", "82°"], ["2", "64°"], ["1", "26°"]], align="lr", size=30, dy=1.0, width=12.4, colors={0: OKAY, 1: AMBER, 2: ERR}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("It is eighty-two degrees", tab.r[0])
        t.at("sixty-four degrees for two", tab.r[1])
        t.at("only twenty-six degrees for", tab.r[2])
        t.at("Without separation", callout("Without separation: no ideal actuator", CYAN, 28)(12.4).move_to([0, -2.5, 0]))

    def p_att_6(self, t):
        self.steps(t, (("", label("How large must the ratio be?", CYAN, 28, weight="BOLD")), ("In an example of", callout("Ratio 10, vertical take-off aircraft", AMBER, 28, head="Åström and Murray")), ("Smaller ratios are possible", callout("Verification with the complete model", OKAY, 28, head="Smaller ratios"))), gap=0.7)

    def p_att_7(self, t):
        a, b = run(outer_gain(5), ref=0.0, dist=.05, end=4.0), run(outer_gain(5), ref=0.0, dist=.05, end=4.0, ki=0.0)
        x = abs(a[:, 1]) / DEG
        assert round(x.max(), 1) == .8 and round(a[np.where(x > .1)[0][-1], 0], 1) == 1.3 and round(b[-1, 1] / DEG, 1) == 1.4
        P = Plot(self.FIG, (0, 3), (0, 1.6), "Time, s", "Attitude error, °", [0, 1, 2, 3], [0, .5, 1, 1.5])
        led = self.ledger(self.TXT, callout("0.05 N·m, constant", CYAN, 28, head="Disturbance torque"), callout("0.8°, then back to 0", OKAY, 28, head="With integral term"), callout("1.4° remain", ERR, 28, head="Without"), gap=0.6)
        k = slice(0, 3000, 12)
        self.show([P, led[0]])
        t.at("The attitude deviates by", P.line(a[k, 0], x[k], OKAY, 5), led[1])
        t.at("Without the integral term", P.line(b[k, 0], b[k, 1] / DEG, ERR, 5), led[2])

    def p_att_8(self, t):
        self.steps(t, (("", eq(r"\operatorname{sign}(\delta q_4)\,\delta\mathbf q_v", size=60, color=AMBER, cap="Attitude error in three dimensions")), ("The rate command is", callout("Proportional to this vector, opposite sign", CYAN, 28, head="Rate command")), ("Remember the factor", callout("If it is forgotten: attitude loop slower by a factor of 2", ERR, 28, head="Factor 1/2"))), gap=0.7)

    def p_att_9(self, t):
        self.steps(t, (("", callout("Proportional gain, if the rate loop is much faster", CYAN, 29)), ("If the crossover frequencies", callout("Close crossover frequencies: oscillation", ERR, 29)), ("Select the separation", callout("Select the separation, verify with the real loop", OKAY, 29))), self.KEY, 0.7)

    # -- 4 limits -------------------------------------------------------------------------------------------------------------
    def p_limits_1(self, t):
        self.steps(t, (("", callout("Internal signals have a physical meaning", CYAN, 28, head="Advantage of the cascade")), ("The rate command can", bullet("Limit the rate command directly", size=28)), ("for example to protect", bullet("Protect the structure, stay in the range of the gyro", size=28)), ("P X four limits", callout("Limits for the commanded velocity and rate", OKAY, 28, head="PX4"))), gap=0.6)

    def p_limits_2(self, t):
        top = 4 * LEVER * FREE
        k = outer_gain(5)
        a, b = run(k, ref=60 * DEG, limit=top), run(k, ref=60 * DEG, limit=top, top=220 * DEG)
        T = [abs(o[:, 4]).max() for o in (a, b)]
        E = [o[np.where(abs(o[:, 1] / DEG - 60) > 1.2)[0][-1], 0] for o in (a, b)]
        assert round(60 * k) == 277 and [round(x, 1) for x in (*T, top)] == [2.1, 1.7, 2.2] and max(E) - min(E) < .02 and .2 < 1 - T[1] / top < .23, (T, E, top)
        tab = self._table(["Step of 60°", "Rate command", "Torque command"], [["Without a limit", "277 °/s", "2.1 N·m"], ["With a limit", "220 °/s", "1.7 N·m"], ["Available", "", "2.2 N·m"]], align="lrr", size=30, dy=1.0, width=12.4, colors={0: ERR, 1: OKAY, 2: DIM}, at=(-6.2, 2.2))
        self.show([tab.head, tab.r[2]])
        t.at("Without a limit", tab.r[0])
        t.at("With a limit of", tab.r[1])
        t.at("the turn takes nearly", callout("Time to 2 %: 0.85 s and 0.87 s", CYAN, 28)(12.4).move_to([0, -2.5, 0]))
        assert [round(x, 2) for x in E] == [.85, .87], E

    def p_limits_3(self, t):
        self.steps(t, (("", label("Windup", ERR, 28, weight="BOLD")), ("If the actuator is", bullet("Saturated actuator or blocked vehicle: error remains", size=28)), ("the integral term continues", bullet("Integral term continues to increase", size=28)), ("When the vehicle is", callout("Stored value must be reduced first: overshoot", ERR, 28, head="Free again"))), gap=0.65)

    def p_limits_4(self, t):
        a, b = run(outer_gain(5), ref=3 * DEG, end=4.0, hold=2.0), run(outer_gain(5), ref=3 * DEG, end=2.0)
        assert round(a[:, 1].max() / DEG) == 10 and b[:, 1].max() / DEG < 3.01
        P = Plot(self.FIG, (0, 4), (0, 12), "Time, s", "Roll angle, °", [0, 1, 2, 3, 4], [0, 3, 6, 9, 12])
        led = self.ledger(self.TXT, callout("Error of 3° for 2 s", CYAN, 28, head="On the ground"), callout("10° instead of 3°", ERR, 28, head="Take-off"), callout("No overshoot", OKAY, 28, head="Empty integrator"), gap=0.6)
        k = slice(0, 4000, 14)
        self.show([P, P.line([0, 4], [3, 3], DIM, 2, dash=True)])
        t.at("The drone stands on", P.line([0, 2], [0, 0], CYAN, 6), led[0])
        t.at("After take-off", P.line(a[2000::12, 0], a[2000::12, 1] / DEG, ERR, 5), led[1])
        t.at("A start with an", P.line(b[k, 0] + 2, b[k, 1] / DEG, OKAY, 4), led[2])

    def p_limits_5(self, t):
        self.steps(t, (("", label("Measures against windup", CYAN, 28, weight="BOLD")), ("The integrator is stopped", bullet("Stop during saturation in the same direction", size=28)), ("Its value is limited", bullet("Limit the value of the integrator", size=28)), ("And it is held", callout("On the ground, before separation from the launcher", OKAY, 28, head="Held at zero"))), gap=0.65)

    def p_limits_6(self, t):
        self.steps(t, (("", callout("Rate doesn't follow its command", ERR, 28, head="Inner loop saturated")), ("the design of the", callout("Design not valid", ERR, 28, head="Attitude loop")), ("The limits of the", callout("Limit the commands, keep a reserve in the inner loop", OKAY, 28))), gap=0.7)

    def p_limits_7(self, t):
        self.steps(t, (("", callout("Limit rate and torque where they occur", CYAN, 29)), ("Every integrator needs", callout("Integrator: protection and defined initial state", AMBER, 29)), ("Limit the outer command", callout("Normal operation without saturation of the inner loop", OKAY, 29))), self.KEY, 0.7)

    # -- 5 mixer --------------------------------------------------------------------------------------------------------------
    def _drone(self, o=(-3.4, -.35), s=1.35):
        o = np.array([*o, 0.0])
        g, r = VGroup(), []
        for x, y in ((1, 1), (-1, -1), (-1, 1), (1, -1)):
            p = o + np.array([x * s, y * s, 0])
            g.add(Line(o, p, color=DIM, stroke_width=5))
            r.append(p)
        g.add(*[Circle(radius=.62, color=CYAN, stroke_width=3).move_to(p) for p in r], Dot(o, .14, color=AMBER))
        return g, r, o

    def p_mixer_1(self, t):
        a = node("Mixer", 2.6, 2.6, AMBER, at=(0, 0, 0), size=29)
        L = VGroup(*[label(s, CYAN, 26) for s in ("total thrust", "roll torque", "pitch torque", "yaw torque")]).arrange(DOWN, buff=.38, aligned_edge=RIGHT).move_to([-4.4, 0, 0])
        R = VGroup(*[label(f"motor {k}", OKAY, 26) for k in (1, 2, 3, 4)]).arrange(DOWN, buff=.38, aligned_edge=LEFT).move_to([4.4, 0, 0])
        go = lambda x0, x1, g, c: VGroup(*[arrow2(np.array([x0, m.get_center()[1], 0]), np.array([x1, m.get_center()[1], 0]), c, 3) for m in g])  # noqa: E731
        self.show([])
        t.at("A quadrotor has four", R)
        t.at("These are the total", L)
        t.at("The software that converts", go(-3.1, -1.45, L, CYAN), a, go(1.45, 3.4, R, OKAY))

    def p_mixer_2(self, t):
        o = np.array([-3.5, -.9, 0])
        bar = Line(o + LEFT * 2.2, o + RIGHT * 2.2, color=DIM, stroke_width=6)
        up = lambda x, h, c: arrow2(o + RIGHT * x + UP * .08, o + RIGHT * x + UP * h, c, 5)                                       # noqa: E731
        led = self.ledger(self.TXT, callout("Perpendicular to the rotor plane", CYAN, 28, head="Force"), callout("Position × force", AMBER, 28, head="Torque"), callout("More force on one side", OKAY, 28, head="Roll and pitch"), gap=0.5)
        self.show([bar, Dot(o, .13, color=AMBER), label("centre of mass", AMBER, 23).move_to(o + DOWN * .45), up(-2.2, 1.5, CYAN), led[0]])
        t.at("The rotor has a", DoubleArrow(o + DOWN * 1.0 + LEFT * 2.25, o + DOWN * 1.0 + RIGHT * .05, color=AMBER, stroke_width=3, buff=0, tip_length=.18), label("lever arm", AMBER, 24).move_to(o + DOWN * 1.35 + LEFT * 1.1), led[1])
        t.at("More force on one", up(2.2, .85, CYAN), led[2])

    def p_mixer_3(self, t):
        g, r, o = self._drone()
        led = self.ledger(self.TXT, callout("Opposite to the rotation of the rotor", CYAN, 28, head="Reaction torque"), callout("Two pairs cancel", OKAY, 28, head="Hover"), callout("Difference of the pairs", AMBER, 28, head="Yaw torque"), gap=0.5)

        def turn(p, s, c):
            a = np.radians(np.linspace(100, 380, 60)[::s])
            q = np.array([p + .82 * np.array([np.cos(v), np.sin(v), 0]) for v in a])
            return VGroup(VMobject(color=c, stroke_width=4).set_points_as_corners(q[:-3]), arrow2(q[-8], q[-1], c, 4))
        self.show([g])
        t.at("The air resists", led[0])
        t.at("Two rotors turn clockwise", *[turn(p, 1, OKAY) for p in r[:2]], *[turn(p, -1, AMBER) for p in r[2:]], led[1])
        t.at("A difference between the", led[2])

    def p_mixer_4(self, t):
        assert round(LEVER, 3) == .156
        self.steps(t, (("", callout("Increase with the square of the rotor speed", CYAN, 28, head="Force and reaction torque")), ("Their ratio is therefore", callout("Constant ratio, unit metre", AMBER, 28, head="Yaw coefficient")), ("For our drone it", bullet("Yaw coefficient: 0.015 m", size=28)), ("and the lever arm", bullet("Lever arm for roll and pitch: 0.156 m", size=28))), gap=0.6)

    def p_mixer_5(self, t):
        self.steps(t, (("", eq(r"\begin{bmatrix} T\\ \boldsymbol\tau\end{bmatrix} = \mathbf M \begin{bmatrix} T_1\\ T_2\\ T_3\\ T_4\end{bmatrix}", size=48, color=CYAN, cap="Mixer matrix M, 4 × 4")), ("Its inverse gives the", callout("Forces for any command", OKAY, 28, head="Inverse")), ("You derive both from", callout("Both matrices with signs: your own work", AMBER, 28))), gap=0.5)

    def p_mixer_6(self, t):
        self.steps(t, (("", callout("Signs, numbers of the motors", ERR, 28, head="Common errors")), ("Equal forces must give", bullet("Equal forces: no torque", size=28)), ("Each torque command alone", bullet("Torque command alone: total thrust unchanged", size=28)), ("And the matrix multiplied", bullet("Matrix times inverse: identity matrix", size=28))), gap=0.6)

    def p_mixer_7(self, t):
        M, _ = forces([1, 0, 0, 0])
        a, b = 4 * LEVER * FREE, 4 * DRAG * FREE
        assert round(HOVER, 1) == 3.7 and round(a, 1) == 2.2 and round(b, 2) == .21 and round(a / b) == 10 and np.allclose(abs(M[1]), LEVER)
        tab = self._table(["Hover, constant total thrust", "Largest torque"], [["Roll", "2.2 N·m"], ["Pitch", "2.2 N·m"], ["Yaw", "0.21 N·m"]], align="lr", size=30, dy=1.0, width=12.4, colors={0: CYAN, 1: CYAN, 2: ERR}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("the largest roll torque", tab.r[0], tab.r[1])
        t.at("and the largest yaw", tab.r[2])
        t.at("Yaw is weaker by", callout("Yaw is weaker by a factor of 10", AMBER, 28)(12.4).move_to([0, -2.5, 0]))

    def p_mixer_8(self, t):
        self.steps(t, (("", callout("Four forces: total thrust and three torques", CYAN, 29)), ("Roll and pitch use", callout("Lever arm for roll and pitch, reaction torque for yaw", AMBER, 29)), ("The relation is linear", callout("Linear, invertible, simple checks for the signs", OKAY, 29))), self.KEY, 0.7)

    # -- 6 wheels -------------------------------------------------------------------------------------------------------------
    def p_wheels_1(self, t):
        self.steps(t, (("", callout("Torque and momentum along the spin axis", CYAN, 28, head="Reaction wheel")), ("The unit vectors of", eq(r"\mathbf W = [\,\mathbf w_1\ \mathbf w_2\ \cdots\ \mathbf w_n\,]", size=52, color=AMBER, cap="Distribution matrix: spin axes as columns")), ("This matrix multiplied by", eq(r"\boldsymbol\tau_{\mathrm{body}} = \mathbf W\,\boldsymbol\tau_{\mathrm{wheels}}", size=52, color=OKAY, cap="Torque on the body"))), gap=0.6)

    def p_wheels_2(self, t):
        self.steps(t, (("", callout("Matrix can be inverted, one solution", CYAN, 28, head="Three wheels")), ("Many satellites carry a", callout("Mission continues after a failure", OKAY, 28, head="Fourth wheel")), ("With four wheels", callout("Infinitely many combinations, software must select", AMBER, 28, head="Solution with four wheels"))), gap=0.7)

    def p_wheels_3(self, t):
        W = wheels()
        P = np.linalg.pinv(W)
        v = [20 / abs(P[:, k]).max() for k in range(3)]
        assert [round(x) for x in v] == [33, 46, 33] and all(abs(20 * np.linalg.norm(v) - 0) > 0 for v in np.eye(3)), v
        led = self.ledger(self.TXT, callout("20 mN·m", CYAN, 28, head="Each wheel"), callout("33 mN·m", OKAY, 28, head="Roll, yaw"), callout("46 mN·m", AMBER, 28, head="Pitch, preferred axis"), gap=0.6)
        o = np.array([-3.6, -.9, 0])
        q = lambda x: o + np.array([1.9 * (x[0] * .95 - x[2] * .55), 2.6 * x[1] + 1.9 * (-x[0] * .22 - x[2] * .34), 0])           # noqa: E731
        base = [q(W[:, k] * 1.0) for k in range(4)]
        axes = VGroup(*[arrow2(o, b, CYAN, 5) for b in base])
        names = VGroup(*[label(str(k + 1), CYAN, 26).move_to(b + np.array([.28 * np.sign(b[0] - o[0]), .2, 0])) for k, b in enumerate(base)])
        pitch = VGroup(arrow2(o, o + UP * 2.9, AMBER, 4), label("pitch", AMBER, 25).move_to(o + UP * 3.1 + RIGHT * .6))
        self.show([axes, names])
        t.at("In our example", led[0])
        t.at("Together they produce", led[1])
        t.at("The preferred axis", pitch, led[2])

    def p_wheels_4(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\tau_{\mathrm{wheels}} = \mathbf W^T(\mathbf W\,\mathbf W^T)^{-1}\,\boldsymbol\tau_{\mathrm{body}}", size=52, color=AMBER, cap="Pseudoinverse")), ("It produces the required", callout("Smallest sum of the squares of the wheel torques", CYAN, 28, head="Property")), ("The calculation is", callout("Multiplication with a constant matrix", OKAY, 28, head="Flight software"))), gap=0.7)

    def p_wheels_5(self, t):
        W = wheels()
        P = np.linalg.pinv(W)
        g = np.random.default_rng(0).normal(size=(600, 3))
        g = np.vstack([g / np.linalg.norm(g, axis=1)[:, None], P / np.linalg.norm(P, axis=1)[:, None], [[1, 1, 0] / np.sqrt(2)]])
        a, b = min(1 / abs(P @ v).max() for v in g), min(1 / smallest(W, v) for v in g)
        assert round(a, 2) == 1.33 and 1.63 <= round(b, 2) <= 1.66, (a, b)
        tab = self._table(["Least favourable direction", "Capacity / one wheel"], [["Pseudoinverse", "1.33"], ["Minimax", "1.63"]], align="lr", size=30, dy=1.0, width=12.4, colors={0: CYAN, 1: OKAY}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("increases from one point", tab.r[0])
        t.at("to one point six", tab.r[1])
        t.at("The price is a", callout("More complicated algorithm", AMBER, 28, head="Price")(12.4).move_to([0, -1.9, 0]))

    def p_wheels_6(self, t):
        n = np.linalg.svd(wheels())[2][-1]
        assert np.allclose(wheels() @ n, 0) and np.allclose(abs(n), .5)
        self.steps(t, (("", eq(r"\mathbf W\,\mathbf n = \mathbf 0", size=60, color=AMBER, cap="Null space")), ("It changes the speeds", callout("Wheel speeds change, no torque on the body", CYAN, 28)), ("The software uses it", bullet("Move wheels away from zero speed (friction)", size=28)), ("or away from a", bullet("Move wheels away from the frequency of a vibration", size=28))), gap=0.55)

    def p_wheels_7(self, t):
        f = 1 / np.linalg.norm(np.linalg.inv(wheels()[:, 1:]), axis=1).max()
        assert round(f, 2) == .82 and round(20 * f) == 16 and round(20 * 4 / 3) == 27
        tab = self._table(["Least favourable direction", "Capacity", "Torque"], [["Four wheels", "1.33", "27 mN·m"], ["One wheel failed", "0.82", "16 mN·m"]], align="lrr", size=30, dy=1.0, width=12.4, colors={0: OKAY, 1: ERR}, at=(-6.2, 2.1))
        self.show([tab.head, tab.r[0]])
        t.at("The capacity in the", tab.r[1])
        t.at("The limits of the", callout("Change the limits of the turn planning", AMBER, 28, head="After the failure")(12.4).move_to([0, -1.9, 0]))

    def p_wheels_8(self, t):
        self.steps(t, (("", callout("Four wheels: redundancy and one degree of freedom", CYAN, 29)), ("The null space controls", callout("Null space: wheel speeds without torque", AMBER, 29)), ("Verify the performance with", callout("Case with one failed wheel determines the size", ERR, 29))), self.KEY, 0.7)

    # -- 7 allocation ---------------------------------------------------------------------------------------------------------
    CMD = (24.0, .8, -.5, .1)

    def p_alloc_1(self, t):
        self.steps(t, (("", eq(r"0.2\ \mathrm N \le T_i \le 9\ \mathrm N", size=56, color=AMBER, cap="Force of each rotor")), ("A combination of total", callout("Can require a force outside this range", ERR, 28, head="Total thrust and torque")), ("The allocation must then", callout("Which part of the command isn't fulfilled?", CYAN, 28, head="Decision"))), gap=0.7)

    def p_alloc_2(self, t):
        f = np.sort(forces(self.CMD)[1])[::-1]
        assert round(f[0], 1) == 9.8 and f[1] < HIGH and f[-1] > LOW, f
        o, w, u = np.array([-6.0, -2.3, 0]), 1.0, .42
        g = VGroup()
        for k, v in enumerate(f):
            r = Rectangle(width=w, height=u * v, color=ERR if v > HIGH else CYAN, fill_opacity=.35, stroke_width=3)
            r.move_to(o + np.array([.8 + 1.55 * k, u * v / 2, 0]))
            g.add(r, label(f"{v:.1f} N", INK, 24).move_to(r.get_top() + UP * .24))
        base = Line(o, o + RIGHT * 6.3, color=DIM, stroke_width=3)
        top = VGroup(DashedLine(o + UP * u * 9, o + UP * u * 9 + RIGHT * 6.3, color=AMBER, stroke_width=3))
        led = self.ledger(self.TXT, callout("Thrust 24 N, three torques", CYAN, 28, head="Command"), callout("9.8 N", ERR, 28, head="One motor"), callout("Set it to 9 N", AMBER, 28, head="Simplest reaction"), gap=0.6)
        self.show([base, led[0]])
        t.at("The mixer requires", g, top, led[1])
        t.at("The simplest reaction is", led[2])

    def p_alloc_3(self, t):
        M, f = forces(self.CMD)
        got = M @ np.clip(f, LOW, HIGH)
        pct = 100 * got / np.array(self.CMD)
        assert [round(x) for x in pct] == [97, 85, 76, 89], pct
        tab = self._table(["Motor limited to 9 N", "Achieved"], [["Total thrust", "97 %"], ["Roll torque", "85 %"], ["Pitch torque", "76 %"], ["Yaw torque", "89 %"]], align="lr", size=29, dy=.85, width=12.4, colors={0: CYAN, 1: ERR, 2: ERR, 3: AMBER}, at=(-6.2, 2.3))
        self.show([tab.head])
        t.at("The thrust falls by", tab.r[0])
        t.at("Only eighty-five percent of", tab.r[1])
        t.at("and seventy-six percent", tab.r[2])
        t.at("but eighty-nine percent", tab.r[3])
        t.at("The tilt axis has", callout("Tilt axis changed, accidental result", ERR, 28)(12.4).move_to([0, -2.65, 0]))

    def p_alloc_4(self, t):
        self.steps(t, (("", callout("Points along the vertical axis of the body", CYAN, 28, head="Thrust")), ("Roll and pitch determine", callout("Direction of the thrust, acceleration of the drone", OKAY, 28, head="Roll and pitch")), ("A rotation about the", callout("Direction unchanged, reduced first", AMBER, 28, head="Yaw"))), gap=0.7)

    def p_alloc_5(self, t):
        self.steps(t, (("", label("Attitude controller of PX4", CYAN, 28, weight="BOLD")), ("Its documentation says", bullet("Yaw has much less control authority", size=28)), ("isn't critical for", bullet("Not critical for stable hovering or navigation", size=28)), ("A parameter reduces", callout("Lower weight of yaw", AMBER, 28, head="Parameter"))), gap=0.65)

    def p_alloc_6(self, t):
        M, f = forces(self.CMD)
        base = forces((*self.CMD[:3], 0))[1]
        a = max(x for x in np.linspace(0, 1, 2001) if (base + x * (f - base)).max() <= HIGH)
        assert .5 < a < .6 and (base + a * (f - base)).min() > LOW, a
        tab = self._table(["Priority", "Achieved"], [["Total thrust", "100 %"], ["Roll, pitch", "100 %"], ["Yaw", "about one half"]], align="lr", size=30, dy=1.0, width=12.4, colors={0: OKAY, 1: OKAY, 2: AMBER}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("keeps thrust", tab.r[0], tab.r[1])
        t.at("reduces the yaw torque", tab.r[2])
        t.at("The heading reacts more", callout("Slower heading, flight path unaffected", CYAN, 28)(12.4).move_to([0, -2.5, 0]))

    def p_alloc_7(self, t):
        self.steps(t, (("", callout("Two options", CYAN, 28, head="Roll and pitch don't fit without yaw")), ("Both torques are reduced", bullet("Reduce both torques by the same factor", size=28)), ("or the total thrust", bullet("Change the total thrust to make room", size=28)), ("More thrust at low", callout("Attitude control remains active, drone can climb", AMBER, 28, head="More thrust at low throttle"))), gap=0.6)

    def p_alloc_8(self, t):
        self.steps(t, (("", callout("Different answer", CYAN, 28, head="Satellite")), ("The torque vector is", callout("Scale the torque vector, keep the axis of the turn", OKAY, 28, head="Normal case")), ("If the mission needs", callout("Lower priority for the rotation about the line of sight", AMBER, 28, head="Only the direction of a camera"))), gap=0.7)

    def p_alloc_9(self, t):
        self.steps(t, (("", callout("Limit for each actuator: accidental result", ERR, 29)), ("A good allocation defines", callout("Define what is kept and what is reduced first", OKAY, 29)), ("This order depends on", callout("The order is a requirement of the mission", AMBER, 29))), self.KEY, 0.7)

    # -- 8 verification -------------------------------------------------------------------------------------------------------
    def p_verify_1(self, t):
        tab = self._table(["Part", "Cycle"], [["Rate loop", "rate of the gyro"], ["Attitude loop", "can be slower"], ["Allocation", "every cycle of the rate loop"]], align="ll", size=30, dy=1.05, width=11.8, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-5.9, 1.9))
        self.show([tab.head])
        t.at("The rate loop runs", tab.r[0])
        t.at("The attitude loop can", tab.r[1])
        t.at("The allocation belongs to", tab.r[2])

    def p_verify_2(self, t):
        a, b = node("Rate control", 3.3, 1.2, CYAN, at=(-4.2, 1.2, 0), size=25), node("Allocation", 3.3, 1.2, AMBER, at=(3.2, 1.2, 0), size=25)
        z = [np.array(p) for p in ((3.2, .55, 0), (3.2, -.45, 0), (-4.2, -.45, 0), (-4.2, .57, 0))]
        self.show([a, b, link(a, b, "commanded torque")])
        t.at("This information is important", VMobject(color=OKAY, stroke_width=3).set_points_as_corners(z[:3]), arrow2(z[2], z[3], OKAY, 3), label("achieved torque", OKAY, 25).move_to([-.5, -.8, 0]))
        t.at("A saturation flag without", callout("Integrator may still move away from the limit", CYAN, 28, head="Direction of the saturation is necessary")(12.0).move_to([0, -2.2, 0]))

    def p_verify_3(self, t):
        self.steps(t, (("", callout("One actuator at a time", CYAN, 28, head="First test on the hardware")), ("Each motor or wheel", bullet("Small command, compare rotation and torque", size=28)), ("This finds exchanged", bullet("Finds exchanged connectors and wrong signs", size=28)), ("For a drone, the", callout("Remove the propellers first", ERR, 28, head="Drone"))), gap=0.6)

    def p_verify_4(self, t):
        self.steps(t, (("", callout("From the inside to the outside", CYAN, 28, head="Closing the loops")), ("The rate loop is", bullet("Rate loop on a stand, one axis", size=28)), ("then the attitude loop", bullet("Then the attitude loop", size=28)), ("Differences are explained", callout("Explain differences before the next step", AMBER, 28))), gap=0.6)

    def p_verify_5(self, t):
        v = [cross(rate_loop(x))[1] for x in (.025, .05)]
        L = rate_loop(.05)
        w = [cross(outer_gain(5) * x / (1 + x) / S)[1] for x in (rate_loop(), L)]
        assert [round(x) for x in v] == [52, 37] and [round(x) for x in w] == [82, 82], (v, w)
        tab = self._table(["Phase margin", "Motors 25 ms", "Motors 50 ms"], [["Rate loop", "52°", "37°"], ["Attitude loop", "82°", "82°"]], align="lrr", size=30, dy=1.0, width=12.4, colors={0: ERR, 1: OKAY}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("the phase margin of", tab.r[0])
        t.at("The attitude loop hardly", tab.r[1])
        t.at("because the separation is", callout("Separation is still sufficient", CYAN, 28)(12.4).move_to([0, -1.9, 0]))

    def p_verify_6(self, t):
        self.steps(t, (("", label("Further cases", CYAN, 28, weight="BOLD")), ("a constant disturbance torque", bullet("Saturation with commands on all axes, constant torque", size=28)), ("a release from the", bullet("Release from the ground, failure of one wheel", size=28)), ("For each case", callout("Permitted error, duration, axis with priority", AMBER, 28, head="Requirement"))), gap=0.65)

    def p_verify_7(self, t):
        self.steps(t, (("", callout("Actuators, rate loop, attitude loop", CYAN, 29)), ("Return the achieved torque", callout("Return the achieved torque", OKAY, 29)), ("Verify saturation and failures", callout("Saturation and failures are normal cases", ERR, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Fast rate loop, slower attitude loop", CYAN, 28, head="Cascade")), ("The rate loop uses", callout("Gyro, removes disturbances", OKAY, 28, head="Rate loop")), ("The attitude loop needs", callout("Proportional gain, sufficient separation", AMBER, 28, head="Attitude loop"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Force and torque to commands for the actuators", CYAN, 28, head="Allocation")), ("For a quadrotor it", callout("Inverse of the mixer matrix", OKAY, 28, head="Quadrotor")), ("For redundant wheels", callout("Pseudoinverse and null space", AMBER, 28, head="Redundant wheels"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Limits need a decision", ERR, 28)), ("Stop the integrators during", bullet("Stop the integrators, limit the rate command", size=28)), ("define which quantity is", bullet("Define which quantity is given up first", size=28)), ("For a drone this", callout("Drone: yaw. Satellite: depends on the mission", OKAY, 28))), gap=0.6)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Cascade, mixer, allocation with limits", CYAN, 28, head="Lesson")), ("The next module treats", callout("Orbital manoeuvres and navigation", OKAY, 28, head="Module 8")), ("Its first lecture explains", callout("Impulsive manoeuvres, budget of velocity changes", AMBER, 28, head="Lecture 8.1"))), gap=0.7)
