"""m07.L2 PID and loop shaping: the pictures (script: L2_pid_loop_shaping.script.md).

Not shown, because they are exercises of the course: the gain crossover of the standard second-order loop, a pole mapped with Tustin or the
zero-order hold, the zero of a PI controller, the equation of the filter in discrete time, the formulas of the delay margin and of the
pre-warping, the block matrix for the zero-order hold, and the answers of "Check yourself"."""

from functools import lru_cache

from scipy.linalg import expm

from adcs_academy.lecture_pro import *  # noqa: F403

INERTIA, WHEEL, LIMIT = 30.0, 1.5, .02                                             # kg m², s, N m: satellite of lecture 7.1
KP, KI, KD, TF = .3, .006, 5.0, .5                                                 # gains of the example
AS = np.pi / 648000


def controller(s, tf=TF):
    return KP + KI / s + KD * s / (tf * s + 1)


def plant(s, flexible=False):
    return 1 / (INERTIA * s * s) / (WHEEL * s + 1) * (1 + (.4 * s * s / (s * s + .01 * s + 1) if flexible else 0))


def notch(s, w, a=.01, b=.05):
    return (s * s + 2 * a * w * s + w * w) / (s * s + 2 * b * w * s + w * w)


@lru_cache
def loop(kind="rigid", n=200001):
    """Frequencies in rad/s and the loop transfer function."""
    w = np.logspace(-3, 1, n)
    s = 1j * w
    k = notch(s, float(kind[5:])) if kind.startswith("notch") else 1
    return w, controller(s) * plant(s, kind != "rigid") * k


def model(h):
    A, B = np.array([[0, 1, 0], [0, 0, 1 / INERTIA], [0, 0, -1 / WHEEL]]), np.array([[0, 0], [0, 1 / INERTIA], [1 / WHEEL, 0]])
    E = expm(np.block([[A, B], [np.zeros((2, 5))]]) * h)
    return E[:3, :3], E[:3, 3:]


def sampled(h, late=0, n=20001):
    """Loop with the zero-order hold model of the plant and the discrete controller."""
    w = np.logspace(-2.5, np.log10(np.pi / h * .999), n)
    z = np.exp(1j * w * h)
    F, G = model(h)
    P = np.linalg.solve(z[:, None, None] * np.eye(3) - F, np.broadcast_to(G[:, :1], (n, 3, 1)))[:, 0, 0]
    return w, P * (KP + KI * h / (z - 1) + KD * (1 - 1 / z) / ((TF + h) - TF / z)) * z ** -late


def margins(w, L):
    """All gain crossovers, their phase margins, all factors at the phase crossovers, sensitivity peak and its frequency."""
    a = abs(L)
    k = np.where((a[:-1] >= 1) & (a[1:] < 1))[0]
    c = [i for i in np.where(np.diff(np.sign(L.imag)))[0] if L[i].real < 0]
    S = 1 / abs(1 + L)
    return w[k], np.degrees(np.angle(-L[k])), 1 / a[c], S.max(), w[S.argmax()]


@lru_cache
def simulate(step=0.0, torque=0.0, end=600, h=.1, kaw=0.0, limited=False, error=False, noise=0.0, ki=KI, tf=TF, kd=KD):
    """Attitude after a step of the reference (degrees) or a torque (N m): times, attitude in degrees, torque command in N m."""
    F, G = model(h)
    g, x, r = np.random.default_rng(1), np.zeros(3), np.radians(step)
    I = D = old = 0.0                                                              # noqa: E741
    out = []
    for _ in range(int(end / h)):
        m = x[0] + noise * g.normal()
        e = r - m
        v = e if error else -m
        D, old = (tf * D + kd * (v - old)) / (tf + h), v
        u = KP * e + I + D
        c = min(max(u, -LIMIT), LIMIT) if limited else u
        I += h * (ki * e + kaw * (c - u))                                          # noqa: E741
        out.append((x[0], c))
        x = F @ x + G @ [c, torque]
    y = np.array(out)
    return np.arange(len(y)) * h, np.degrees(y[:, 0]), y[:, 1]


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    def _bode(self, yr=(-3, 3), name="Magnitude of L"):
        t = [v for v in range(yr[0], yr[1] + 1)]
        return Plot(self.FIG, (-3, 1), yr, "Frequency, rad/s", name, [-3, -2, -1, 0, 1], t, logx=True, logy=True)

    @staticmethod
    def _curve(p, w, y, c, sw=5, n=400):
        lo, hi = (10.0 ** v for v in p.yr) if hasattr(p, "yr") else (0, np.inf)
        k = np.unique(np.linspace(0, len(w) - 1, n).astype(int))
        k = k[(y[k] >= lo) & (y[k] <= hi)]
        return p.line(w[k], y[k], c, sw)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 7   Control   |   Lecture 2", CYAN, 24), para("PID and loop shaping", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Loop shaping", "selects the gains", CYAN, -4.6), ("PID controller", "three terms", AMBER, 0), ("Flight computer", "discrete time", OKAY, 4.6))]
        self.show([head])
        t.at("PID control is the", b[1])
        t.at("Loop shaping is the", b[0], link(b[0], b[1]))
        t.at("We treat the design", link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", callout("One line", CYAN, 28, head="Equation of the controller")), ("The derivative amplifies", label("Practical problems", ERR, 28, weight="BOLD")), ("amplifies sensor noise", bullet("Derivative: sensor noise", size=28)), ("the integral grows", bullet("Integral: saturated actuator", size=28)), ("the sampling adds", bullet("Sampling: additional delay", size=28))), gap=0.45)

    def p_open_3(self, t):
        self.steps(t, (("", label("Loops in a satellite", CYAN, 28, weight="BOLD")), ("the wheel speed", bullet("Wheel speed, temperature, solar array drive", size=28)), ("often also the attitude", bullet("Attitude", size=28)), ("the design documents must", callout("Stability margins with delays and flexible structures", AMBER, 28, head="Design documents"))), gap=0.5)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Transfer functions, poles, step response (7.1)", CYAN, 28, head="Assumed")), ("Two results are your", label("Your own work", AMBER, 28, weight="BOLD")), ("You derive the gain", bullet("Gain crossover of the second-order loop", size=28)), ("you map a continuous", bullet("Continuous pole mapped with Tustin", size=28))), gap=0.5)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one describes", "section two the PID", "section three its", "Section four treats", "section five the", "Section six defines", "The last two sections", "and flexible structures"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("write a PID controller", bullet("Write a PID controller with protection against windup", size=28)), ("convert it to discrete", bullet("Convert it to discrete time", size=28)), ("determine the gain margin", bullet("Determine the margins and the sensitivity peak", size=28)), ("explain which limits", bullet("Explain the limits of the design", size=28))), self.WIDE, 0.45)

    # -- 1 loop ---------------------------------------------------------------------------------------------------------------
    def p_loop_1(self, t):
        y = .9
        s1, s2, s3 = (Circle(radius=.26, color=INK, stroke_width=3).move_to([x, y, 0]) for x in (-5.0, .55, 4.6))
        c, g = node("Controller C", 2.6, 1.1, CYAN, at=(-2.35, y, 0), size=24), node("Plant G", 2.2, 1.1, AMBER, at=(2.55, y, 0), size=24)
        ar = lambda a, b, col=DIM: arrow2(np.array([*a, 0.0]), np.array([*b, 0.0]), col, 3)        # noqa: E731
        loop = VGroup(ar((-6.4, y), (-5.26, y)), ar((-4.74, y), (-3.65, y)), ar((-1.05, y), (.29, y)), ar((.81, y), (1.45, y)), ar((3.65, y), (4.34, y)), ar((4.86, y), (6.4, y)),
                      Line([5.6, y, 0], [5.6, -.9, 0], color=DIM, stroke_width=3), Line([5.6, -.9, 0], [-5, -.9, 0], color=DIM, stroke_width=3), ar((-5, -.9), (-5, y - .26)))
        tx = VGroup(label("r", INK, 24).move_to([-6.2, y + .35, 0]), label("e", INK, 24).move_to([-4.2, y + .35, 0]), label("u", INK, 24).move_to([-.5, y + .35, 0]), label("y", INK, 24).move_to([6.1, y + .35, 0]), label("−", INK, 28).move_to([-5.3, y - .5, 0]))
        self.show([VGroup(s1, s2, s3), c, loop, tx])
        t.at("The plant contains the", g)
        t.at("A load disturbance", ar((.55, y + 1.4), (.55, y + .26), ERR), label("torque", ERR, 24).move_to([1.3, y + 1.2, 0]))
        t.at("the sensor noise is", ar((4.6, y + 1.4), (4.6, y + .26), ERR), label("noise", ERR, 24).move_to([5.3, y + 1.2, 0]))

    def p_loop_2(self, t):
        self.steps(t, (("", eq(r"L(s) = C(s)\,G(s)", size=62, color=AMBER, cap="Loop transfer function")), ("It describes what happens", callout("One pass around the opened loop", CYAN, 28)), ("All important properties", callout("Closed loop can be calculated from L", OKAY, 28))), gap=0.65)

    def p_loop_3(self, t):
        self.steps(t, (("", eq(r"S(s) = \frac{1}{1 + L(s)}", size=58, color=AMBER, cap="Sensitivity function")), ("If the magnitude of", callout("Disturbance attenuated", OKAY, 28, head="|S| < 1")), ("If it is greater", callout("Disturbance amplified", ERR, 28, head="|S| > 1"))), gap=0.6)

    def p_loop_4(self, t):
        self.steps(t, (("", eq(r"T(s) = \frac{L(s)}{1 + L(s)}", size=56, color=AMBER, cap="Complementary sensitivity: reference and noise to the output")), ("The sum of S", eq(r"S(s) + T(s) = 1", size=56, color=CYAN)), ("At a given frequency", callout("Disturbance and noise not attenuated at the same frequency", ERR, 28))), gap=0.65)

    def p_loop_5(self, t):
        w, L = loop()
        p = self._bode((-4, 6))
        led = self.ledger(self.TXT, callout("|L| large: disturbances, reference", OKAY, 28, head="Low frequency"), callout("|L| small: noise, unknown dynamics", ERR, 28, head="High frequency"), callout("|L| = 1", AMBER, 28, head="Between"), gap=0.5)
        a = abs(L)
        self.show([p, p.line([1e-3, 10], [1, 1], DIM, 3, dash=True)])
        lo, hi = w < .1, w > .3
        t.at("Disturbance torques and references", self._curve(p, w[lo], a[lo], OKAY), led[0])
        t.at("Sensor noise and unknown", self._curve(p, w[hi], a[hi], ERR), led[1])
        m = (w >= .1) & (w <= .3)
        t.at("In between", self._curve(p, w[m], a[m], AMBER), led[2])

    def p_loop_6(self, t):
        w, L = loop()
        S, T = 1 / abs(1 + L), abs(L / (1 + L))
        at = lambda y, f: y[abs(w - f).argmin()]                                                   # noqa: E731
        assert round(at(S, .01), 3) == .005 and round(at(S, .3), 2) == 1.35 and round(at(T, 2), 2) == .02
        p = self._bode((-4, 1), "Magnitude")
        led = self.ledger(self.TXT, callout("0.5 % at 0.01 rad/s", OKAY, 28, head="S, attenuation"), callout("1.35 at 0.3 rad/s", ERR, 28, head="S, amplification"), callout("2 % at 2 rad/s", CYAN, 28, head="T, sensor noise"), gap=0.6)
        self.show([p, p.line([1e-3, 10], [1, 1], DIM, 2, dash=True)])
        t.at("At a frequency of", self._curve(p, w, S, OKAY), p.dots([.01], [at(S, .01)], OKAY, .12), led[0])
        t.at("At zero point three", p.dots([.3], [at(S, .3)], ERR, .12), led[1])
        t.at("At two radians per", self._curve(p, w, T, CYAN), p.dots([2], [at(T, 2)], CYAN, .12), led[2])

    def p_loop_7(self, t):
        self.steps(t, (("", callout("L determines the closed loop", CYAN, 29)), ("S describes the effect", callout("S: disturbances. T: reference and noise", CYAN, 29)), ("Because their sum is", callout("S + T = 1: separate the tasks by frequency", AMBER, 29))), self.KEY, 0.7)

    # -- 2 PID ----------------------------------------------------------------------------------------------------------------
    def p_pid_1(self, t):
        self.steps(t, (("", eq(r"u = k_p\,e + k_i \int e\,dt + k_d\,\dot e", size=60, color=AMBER, cap="Command")), ("The proportional term multiplies", callout("Error, sum of the error, rate of change", CYAN, 28, head="Three terms")), ("In the transfer function", eq(r"C(s) = k_p + \frac{k_i}{s} + k_d\,s", size=56, cap="Transfer function"))), gap=0.6)

    def p_pid_2(self, t):
        x, y, _ = simulate(1, end=200, ki=0, kd=0)
        x2, y2, _ = simulate(1, end=200, ki=0)
        p = Plot(self.FIG, (0, 200), (-1.5, 3.5), "Time, s", "Attitude, °", [0, 50, 100, 150, 200], [-1, 0, 1, 2, 3])
        led = self.ledger(self.TXT, callout("Torsion spring", CYAN, 28, head="Proportional term"), callout("Damper", OKAY, 28, head="Derivative term"), callout("Oscillation grows", ERR, 28, head="Without damping"), gap=0.6)
        self.show([p, led[0]])
        t.at("the derivative term like", led[1])
        t.at("With the proportional term", p.line(x[::10], y[::10], ERR, 4), led[2])
        t.at("The derivative term is", p.line(x2[::10], y2[::10], OKAY, 5))

    def p_pid_3(self, t):
        assert round(1e-4 / KP / AS) == 69 and round(simulate(torque=1e-4, ki=0)[1][-1] * 3600) == 69
        self.steps(t, (("", callout("Torque only with a deflection", CYAN, 28, head="Spring")), ("A constant disturbance torque", eq(r"\theta = \frac{M_d}{k_p} = \frac{100\ \mathrm{\mu N\,m}}{0.3\ \mathrm{N\,m/rad}}", size=54, cap="Remaining error")), ("the controller holds", callout("69 arcsec", ERR, 32)), ("A higher gain reduces", callout("Higher gain: smaller error, never zero", AMBER, 28))), gap=0.42)

    def p_pid_4(self, t):
        self.steps(t, (("", callout("Changes as long as an error exists", CYAN, 28, head="Integral")), ("A steady state is", eq(r"\text{steady state} \;\Rightarrow\; e = 0", size=52, color=AMBER)), ("This is valid also", callout("Also for a nonlinear plant and an unknown disturbance", OKAY, 28)), ("provided that the loop", callout("Conditions: stable loop, actuator not saturated", ERR, 28))), gap=0.45)

    def p_pid_5(self, t):
        x, y, _ = simulate(torque=1e-4)
        _, z, _ = simulate(torque=1e-4, ki=0)
        assert round(y.max() * 3600) == 57 and abs(y[3000:]).max() * 3600 < .1
        p = Plot(self.FIG, (0, 400), (0, 80), "Time, s", "Attitude error, arcsec", [0, 100, 200, 300, 400], [0, 20, 40, 60, 80])
        led = self.ledger(self.TXT, callout("57 arcsec", AMBER, 28, head="Largest error"), callout("After 300 s", OKAY, 28, head="Error removed"), callout("Proportional to 1/kᵢ", CYAN, 28, head="Accumulated error"), gap=0.6)
        k = np.arange(0, 4001, 20)
        self.show([p, p.line(x[k], z[k] * 3600, DIM, 3, dash=True)])
        t.at("the error rises to", p.line(x[k], y[k] * 3600, CYAN, 5), led[0])
        t.at("disappears within three hundred", led[1])
        t.at("The accumulated error is", led[2])

    def p_pid_6(self, t):
        x, y, _ = simulate(1)
        _, z, _ = simulate(1, ki=0)
        assert round(100 * (y.max() - 1)) == 24 and z.max() < 1.0001
        p = Plot(self.FIG, (0, 300), (0, 1.5), "Time, s", "Attitude, °", [0, 100, 200, 300], [0, .5, 1])
        led = self.ledger(self.TXT, callout("Positive error accumulated", AMBER, 28, head="Integral"), callout("No overshoot", OKAY, 28, head="Without integral"), callout("24 % overshoot", ERR, 28, head="With integral"), gap=0.6)
        k = np.arange(0, 3001, 15)
        self.show([p, p.line([0, 300], [1, 1], DIM, 2, dash=True)])
        t.at("the integral has accumulated", led[0])
        t.at("Without the integral term", p.line(x[k], z[k], OKAY, 4), led[1])
        t.at("With it the overshoot", p.line(x[k], y[k], ERR, 5), led[2])

    def p_pid_7(self, t):
        tab = self._table(["Element", "Phase"], [["Integral term", "lag at low frequency"], ["Derivative term", "lead at high frequency"], ["Torque to angle", "−180°"]], align="ll", size=30, dy=.95, width=12.0, colors={1: OKAY, 2: ERR}, at=(-6.0, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("and the derivative term", tab.r[1])
        t.at("The double integration of", tab.r[2])
        t.at("Only the derivative term", callout("Lead of the derivative term necessary for stability", AMBER, 28)(12.0).move_to([0, -2.5, 0]))

    def p_pid_8(self, t):
        tab = self._table(["Term", "Task", "Disadvantage"], [["Proportional", "stiffness", "remaining error"], ["Integral", "constant disturbances", "overshoot"], ["Derivative", "damping", "noise"]], align="lll", size=30, dy=1.0, width=12.4, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-6.2, 2.0))
        self.show([tab.head, tab.r[0]])
        t.at("the derivative term the", tab.r[2])
        t.at("the integral term removes", tab.r[1])

    # -- 3 practical form -----------------------------------------------------------------------------------------------------
    def p_prac_1(self, t):
        w = np.logspace(-2, 2, 200)
        g = lambda tf: abs(KD * 1j * w / (tf * 1j * w + 1))                                        # noqa: E731
        p = Plot(self.FIG, (-2, 2), (-2, 3), "Frequency, rad/s", "Gain of the derivative term", [-2, -1, 0, 1, 2], [-2, -1, 0, 1, 2, 3], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("Gain without limit", ERR, 28, head="Ideal derivative"), eq(r"\frac{k_d\,s}{T_f\,s + 1}", size=48, color=OKAY, cap="With a low-pass filter"), eq(r"T_f = \frac{k_d/k_p}{5 \dots 20}", size=44, cap="Usual time constant"), gap=0.5)
        self.show([p, p.line(w, g(0), ERR, 4), led[0]])
        t.at("In the practical form", p.line(w, g(TF), OKAY, 5), led[1])
        t.at("Its time constant is", led[2])

    def p_prac_2(self, t):
        a, b = (simulate(noise=5 * AS, end=1000, tf=v) for v in (1e-9, TF))
        r, q = 1e3 * a[2][1000:].std(), 1e3 * b[2][1000:].std()
        assert round(r, 1) == 1.7 and round(q, 2) in (.21, .22, .23) and abs(a[1][1000:].std() / b[1][1000:].std() - 1) < .1, (r, q)
        p = Plot(self.FIG, (0, 20), (-6, 6), "Time, s", "Torque command, mN·m", [0, 5, 10, 15, 20], [-5, 0, 5])
        led = self.ledger(self.TXT, callout("5 arcsec, 10 per second", CYAN, 28, head="Star tracker"), callout("1.7 mN·m (1σ)", ERR, 28, head="Simple difference"), callout("0.22 mN·m (1σ)", OKAY, 28, head="Filter 0.5 s"), gap=0.6)
        k = np.arange(1000, 1201)
        self.show([p, led[0]])
        t.at("The derivative as a", p.line((k - 1000) / 10, 1e3 * a[2][k], ERR, 2.5), led[1])
        t.at("With a filter of", p.line((k - 1000) / 10, 1e3 * b[2][k], OKAY, 4), led[2])

    def p_prac_3(self, t):
        self.steps(t, (("", label("Noise in the command", ERR, 28, weight="BOLD")), ("produces wear in the", bullet("Wear in the actuator", size=28)), ("costs electrical power", bullet("Electrical power", size=28)), ("can excite vibrations", bullet("Vibrations", size=28)), ("A specification therefore also", callout("Small fraction of the available range", OKAY, 28, head="Specification"))), gap=0.42)

    def p_prac_4(self, t):
        x, y, u = simulate(1, error=True)
        assert .148 < u.max() < .1515, u.max()
        p = Plot(self.FIG, (0, 10), (-50, 160), "Time, s", "Torque command, mN·m", [0, 2, 4, 6, 8, 10], [0, 50, 100, 150])
        led = self.ledger(self.TXT, callout("Reference + 1°", CYAN, 28, head="Step"), callout("150 mN·m", ERR, 28, head="Peak in the command"), callout("20 mN·m", OKAY, 28, head="Limit of the wheel"), gap=0.6)
        self.show([p])
        t.at("a sudden change of", led[0])
        t.at("For a step of", p.line(x[:101], 1e3 * u[:101], ERR, 5), led[1])
        t.at("The wheel can only", p.line([0, 10], [20, 20], OKAY, 4, dash=True), led[2])

    def p_prac_5(self, t):
        _, _, u = simulate(1)
        assert round(u[0] * 1e3) == 5
        self.steps(t, (("", eq(r"D(s) = -\frac{k_d\,s}{T_f\,s + 1}\,Y(s)", size=56, color=AMBER, cap="Derivative of the measurement")), ("The first command is", callout("5 mN·m instead of 150 mN·m", OKAY, 28, head="First command")), ("The response to disturbances", callout("Unchanged for disturbances and noise", CYAN, 28)), ("Only the response to", callout("Only the response to the reference changes", CYAN, 28))), gap=0.42)

    def p_prac_6(self, t):
        self.steps(t, (("", callout("Measures the rate directly, no differentiation", OKAY, 28, head="Gyro")), ("And the reference isn't", callout("Smooth manoeuvre instead of a step", CYAN, 28, head="Reference")), ("the necessary torque is", callout("Known torque added to the command", AMBER, 28, head="Feedforward"))), gap=0.7)

    def p_prac_7(self, t):
        self.steps(t, (("", callout("Filtered derivative of the measurement", OKAY, 29)), ("The filter limits the", callout("Less noise in the command, small phase lag", CYAN, 29)), ("A smooth reference and", callout("Smooth reference, rate sensor", CYAN, 29))), self.KEY, 0.7)

    # -- 4 windup -------------------------------------------------------------------------------------------------------------
    def p_wind_1(self, t):
        x = np.array([-60, -20, 20, 60])
        p = Plot(self.FIG, (-60, 60), (-30, 30), "Command, mN·m", "Torque of the wheel, mN·m", [-60, -40, -20, 0, 20, 40, 60], [-20, 0, 20])
        led = self.ledger(self.TXT, callout("20 mN·m", ERR, 28, head="Limit"), callout("No influence on the plant", ERR, 28, head="Larger command"), callout("Open during this time", AMBER, 28, head="Feedback loop"), gap=0.6)
        self.show([p, p.line(x, np.clip(x, -20, 20), CYAN, 6), led[0]])
        t.at("If the command is", p.line([20, 60], [20, 20], ERR, 7), led[1])
        t.at("The feedback loop is", led[2])

    def p_wind_2(self, t):
        self.steps(t, (("", callout("The integral term doesn't know the limit", CYAN, 28)), ("The error remains large", callout("Grows beyond the possible torque", ERR, 28, head="Integral")), ("This is called integrator", label("Integrator windup", AMBER, 30, weight="BOLD")), ("When the error changes", callout("Actuator remains at the wrong limit", ERR, 28, head="Error changes its sign"))), gap=0.5)

    def _slew(self, top, end, r):
        return Plot(self.FIG, (0, end), top, "Time, s", "Attitude, °", [v for v in range(0, end + 1, end // 4)], r)

    def p_wind_3(self, t):
        x, y, u = simulate(30, limited=True)
        assert round(y.max()) == 53 and round(100 * (y.max() / 30 - 1)) in (76, 77) and 98 < (abs(u) >= LIMIT - 1e-9).sum() / 10 < 102, y.max()
        p = self._slew((0, 60), 400, [0, 15, 30, 45, 60])
        led = self.ledger(self.TXT, callout("30°", CYAN, 28, head="Step"), callout("About 100 s in total", AMBER, 28, head="Saturated"), callout("53°, overshoot 76 %", ERR, 28, head="Maximum"), gap=0.6)
        k = np.arange(0, 4001, 20)
        self.show([p, p.line([0, 0, 400], [0, 30, 30], CYAN, 3), led[0]])
        t.at("The command is saturated", led[1])
        t.at("The satellite moves to", p.line(x[k], y[k], ERR, 5), led[2])

    def p_wind_4(self, t):
        x, y, _ = simulate(60, end=1200, limited=True)
        assert y.max() > 600 and y.min() < -2 * y.max()
        p = self._slew((-1000, 1000), 1000, [-720, -360, 0, 360, 720])
        led = self.ledger(self.TXT, callout("60°", CYAN, 28, head="Step"), callout("Several revolutions, growing", ERR, 28, head="Satellite"), callout("Limited torque and integral", AMBER, 28, head="Cause"), gap=0.6)
        k = np.arange(0, 10001, 40)
        k = k[y[k] > -1000]
        self.show([p, led[0]])
        t.at("It rotates several times", p.line(x[k], y[k], ERR, 5), led[1])
        t.at("A controller that is", led[2])

    def p_wind_5(self, t):
        self.steps(t, (("", callout("Model of the limit in the software", CYAN, 28, head="Back-calculation")), ("This difference", eq(r"\dot I = k_i\,e + k_{aw}\,(u_{\mathrm{limited}} - u)", size=56, color=AMBER, cap="Input of the integrator")), ("The command then stays", callout("Stays close to the limit, leaves it without a long delay", OKAY, 28, head="Command"))), gap=0.65)

    def p_wind_6(self, t):
        x, a, _ = simulate(30, limited=True, kaw=.1)
        _, b, _ = simulate(60, limited=True, kaw=.1)
        assert a.max() < 30.2 and b.max() < 60.2 and abs(b[-1] - 60) < .01, (a.max(), b.max())
        p = self._slew((0, 80), 200, [0, 30, 60])
        led = self.ledger(self.TXT, callout("30°: no visible overshoot", OKAY, 28, head="With correction"), callout("60°: stable", OKAY, 28, head="Larger step"), eq(r"k_{aw} = 0.1\ \mathrm{1/s}", size=44, color=AMBER, cap="Follows the limit in 10 s"), gap=0.55)
        k = np.arange(0, 2001, 10)
        self.show([p])
        t.at("the step of thirty", p.line(x[k], a[k], OKAY, 5), led[0])
        t.at("the step of sixty", p.line(x[k], b[k], CYAN, 5), led[1])
        t.at("The gain has a", led[2])

    def p_wind_7(self, t):
        self.steps(t, (("", callout("Integrator stopped", CYAN, 28, head="Clamping")), ("while the command is", bullet("Command saturated", size=28)), ("the error would increase", bullet("Error would increase it further", size=28)), ("In both cases", callout("Real limit, lower at a high wheel speed", AMBER, 28, head="Limit in the software"))), gap=0.5)

    def p_wind_8(self, t):
        self.steps(t, (("", callout("Saturation opens the loop, the integral grows", ERR, 29)), ("Every integrator in flight", callout("Every integrator needs protection", OKAY, 29)), ("Test it with commands", callout("Test with commands that saturate", AMBER, 29))), self.KEY, 0.7)

    # -- 5 discrete -----------------------------------------------------------------------------------------------------------
    def p_disc_1(self, t):
        n = [node(s, 2.95, 1.3, c, at=(x, .9, 0), size=23) for s, c, x in (("1  Read sensor", CYAN, -5.1), ("2  Command", AMBER, -1.7), ("3  Send", OKAY, 1.7), ("4  Update states", CYAN, 5.1))]
        self.show([])
        t.at("It reads the sensor", n[0])
        t.at("calculates the command", link(n[0], n[1]), n[1])
        t.at("sends it to the", link(n[1], n[2]), n[2])
        t.at("updates the integral", link(n[2], n[3]), n[3])
        t.at("This order keeps", callout("Shortest delay between measurement and command", AMBER, 28)(12.9).move_to([0, -1.5, 0]))

    def p_disc_2(self, t):
        tab = self._table(["Rule", "Substitution for s"], [["Forward Euler", ""], ["Backward Euler", ""], ["Tustin", ""]], align="ll", size=30, dy=1.15, width=11.0, colors={0: ERR, 1: CYAN, 2: OKAY}, at=(-5.5, 2.2))
        f = [MathTex(x, font_size=42, color=c) for x, c in ((r"\frac{z - 1}{T}", ERR), (r"\frac{1 - z^{-1}}{T}", CYAN), (r"\frac{2}{T}\,\frac{z - 1}{z + 1}", OKAY))]
        for m, r in zip(f, tab.r):
            m.move_to([1.6, r.get_center()[1] + .1, 0], aligned_edge=LEFT)
        self.show([tab.head])
        t.at("They are forward Euler", tab.r[0], f[0])
        t.at("backward Euler", tab.r[1], f[1])
        t.at("the Tustin rule", tab.r[2], f[2])

    def p_disc_3(self, t):
        self.show([])
        out = []
        for i, (h, c) in enumerate((("Forward Euler", ERR), ("Backward Euler", CYAN), ("Tustin", OKAY))):
            o = np.array([-4.55 + 4.6 * i, .1, 0])
            r = 1.05
            if i == 0:
                area = Rectangle(width=2.15 + r - .1, height=3.3, stroke_width=0, fill_color=c, fill_opacity=.3).move_to(o + RIGHT * r, aligned_edge=RIGHT)
            elif i == 1:
                area = Circle(radius=r / 2, stroke_width=0, fill_color=c, fill_opacity=.4).move_to(o + RIGHT * r / 2)
            else:
                area = Circle(radius=r, stroke_width=0, fill_color=c, fill_opacity=.4).move_to(o)
            ax = VGroup(Line(o + LEFT * 2.0, o + RIGHT * 1.7, color=FAINT, stroke_width=2), Line(o + DOWN * 1.65, o + UP * 1.65, color=FAINT, stroke_width=2), Circle(radius=r, color=INK, stroke_width=4).move_to(o))
            out.append((area, ax, label(h, c, 26, weight="BOLD").move_to(o + UP * 2.2)))
        self.show([VGroup(a[1], a[2]) for a in out])
        t.at("With forward Euler it", out[0][0])
        t.at("With backward Euler it", out[1][0])
        t.at("Only the Tustin rule", out[2][0], callout("Colour: image of the left half plane. White: unit circle", DIM, 26)(12.9).move_to([0, -2.6, 0]))

    def p_disc_4(self, t):
        assert 1 - 1 / TF == -1
        k = np.arange(11)
        p = Plot(self.FIG, (-.6, 10), (-1.5, 1.5), "Cycle", "Output of the filter", [0, 2, 4, 6, 8, 10], [-1, 0, 1])
        led = self.ledger(self.TXT, callout("0.5 s", CYAN, 28, head="Time constant"), callout("1 s", CYAN, 28, head="Control cycle"), callout("Pole −1, never decays", ERR, 28, head="Forward Euler"), gap=0.6)
        self.show([p, led[0]])
        t.at("the control cycle is", led[1])
        t.at("With forward Euler the", p.line(k, (-1.0) ** k, ERR, 4), p.dots(k, (-1.0) ** k, ERR, .09), led[2])
        y = np.linalg.matrix_power(np.array([[TF / (TF + 1)]]), 1)[0, 0] ** k
        t.at("Backward Euler gives a", p.line(k, y, OKAY, 4), p.dots(k, y, OKAY, .09))

    def p_disc_5(self, t):
        self.steps(t, (("", callout("Forward Euler", CYAN, 28, head="Integral")), ("and backward Euler for", callout("Backward Euler", OKAY, 28, head="Filtered derivative")), ("The integral used in", eq(r"I_{k+1} = I_k + T\,k_i\,e_k", size=52, color=AMBER, cap="Only errors of earlier cycles")), ("You derive the equation", callout("Equation of the filter: your own work", AMBER, 28))), gap=0.42)

    def p_disc_6(self, t):
        assert round(2 * np.arctan(.5), 2) == .93
        x = np.linspace(0, 8, 200)
        p = Plot(self.FIG, (0, 8), (0, 4), "Frequency in the design, rad/s", "Discrete frequency, rad/s", [0, 2, 4, 6, 8], [0, 1, 2, 3])
        led = self.ledger(self.TXT, callout("1 s", CYAN, 28, head="Cycle"), callout("1 rad/s → 0.93 rad/s", ERR, 28, head="Shift"), callout("Design corrected in advance", OKAY, 28, head="Pre-warping"), gap=0.6)
        self.show([p, p.line([0, 4], [0, 4], DIM, 3, dash=True)])
        t.at("appears at a lower", p.line(x, 2 * np.arctan(x / 2), AMBER, 5))
        t.at("For a cycle of", p.dots([1], [2 * np.arctan(.5)], ERR, .13), led[0], led[1])
        t.at("If one frequency is", led[2])

    def p_disc_7(self, t):
        self.steps(t, (("", callout("Exact, command constant during a cycle", OKAY, 28, head="Plant")), ("the discrete model can", eq(r"\mathbf x_{k+1} = e^{\mathbf A T}\,\mathbf x_k + \int_0^T e^{\mathbf A \sigma}\,d\sigma\;\mathbf B\,u_k", size=54, color=AMBER, cap="Zero-order hold model")), ("The stability of the", callout("This plant model with the discrete controller", CYAN, 28, head="Stability analysis"))), gap=0.6)

    def p_disc_8(self, t):
        x = np.linspace(0, 8, 200)
        f = lambda v: np.sin(v * .8) + 1.5                                                         # noqa: E731
        p = Plot(self.FIG, (0, 8), (0, 3), "Time, cycles", "Command", [0, 2, 4, 6, 8], [])
        led = self.ledger(self.TXT, callout("Outdated between samples", CYAN, 28, head="Command"), callout("Larger with a long cycle", ERR, 28, head="Phase lag"), callout("Larger effect than the rule", AMBER, 28, head="NASA study"), gap=0.5)
        k = np.repeat(np.arange(9), 2)
        self.show([p, p.line(x, f(x), CYAN, 4)])
        t.at("Between two samples the", p.line(k[1:], f(k[:-1]), AMBER, 5), led[0])
        t.at("The phase lag becomes", p.line(x, f(x - .5), ERR, 3, dash=True), led[1])
        t.at("According to an early", led[2])

    def p_disc_9(self, t):
        self.steps(t, (("", callout("Command first, states afterwards", CYAN, 29)), ("Select a conversion rule", callout("Rule that keeps the filter stable", OKAY, 29)), ("Model the plant with", callout("Verify the loop in its discrete form", AMBER, 29))), self.KEY, 0.7)

    # -- 6 margins ------------------------------------------------------------------------------------------------------------
    def _nyquist(self, box=None):
        return Plot(box or (-6.7, .3, -2.7, 2.3), (-2.9, 1.35), (-1.25, 1.25), "Re L", "Im L", [-2, -1, 0, 1], [-1, 0, 1])

    @staticmethod
    def _path(p, L, c, sw=5, r=(-2.9, 1.35, -1.25, 1.25), n=1600):
        k = np.where((L.real > r[0]) & (L.real < r[1]) & (L.imag > r[2]) & (L.imag < r[3]))[0]
        k = k[np.unique(np.linspace(0, len(k) - 1, n).astype(int))]
        cut = np.where(np.diff(k) > 3 * np.median(np.diff(k)) + 5)[0] + 1
        return VGroup(*[p.line(L[q].real, L[q].imag, c, sw) for q in np.split(k, cut) if len(q) > 1])

    def _circle(self, p, r=1.0, at=0.0, c=DIM, sw=3):
        a = np.linspace(0, 2 * np.pi, 181)
        return p.line(at + r * np.cos(a), r * np.sin(a), c, sw)

    RX = (.7, 6.75, -3.0, 2.3)

    def p_marg_1(self, t):
        w, L = loop()
        p = self._nyquist()
        led = self.ledger(self.RX, eq(r"L(j\omega) = -1", size=50, color=ERR, cap="Critical value"), callout("Same amplitude and phase after one pass", AMBER, 28, head="Oscillation"), callout("Distance from −1", OKAY, 28, head="Nyquist plot"), gap=0.6)
        self.show([p])
        t.at("The critical value of", p.dots([-1], [0], ERR, .14), led[0])
        t.at("A signal with this", led[1])
        t.at("The curve of L", self._path(p, L, CYAN), led[2])

    def p_marg_2(self, t):
        w, L = loop()
        g = max(margins(w, L)[2])
        assert round(g, 1) == 13.7, g
        p = Plot((-6.7, .3, -2.7, 2.3), (-1.2, .3), (-.5, .5), "Re L", "Im L", [-1, -.5, 0], [-.4, 0, .4])
        led = self.ledger(self.RX, callout("Phase of L is −180°", CYAN, 28, head="Phase crossover"), eq(r"GM = \frac{1}{|L(j\omega_{pc})|}", size=50, color=AMBER, cap="Gain margin"), callout("13.7", OKAY, 28, head="Example"), gap=0.55)
        self.show([p, self._path(p, L, CYAN, 5, (-1.2, .3, -.5, .5)), p.dots([-1], [0], ERR, .14), led[0]])
        t.at("The gain margin is", p.dots([-1 / g], [0], AMBER, .13), led[1])
        t.at("In our example the", led[2])

    def p_marg_3(self, t):
        w, L = loop()
        c, pm, *_ = margins(w, L)
        assert round(c[0], 2) == .17 and round(pm[0]) == 51 and len(c) == 1, (c, pm)
        p = self._nyquist()
        q = np.exp(1j * (np.pi + np.radians(pm[0])))
        led = self.ledger(self.RX, callout("|L| = 1, here 0.17 rad/s", CYAN, 28, head="Gain crossover"), eq(r"PM = 180^\circ + \angle L(j\omega_{gc})", size=44, color=AMBER, cap="Phase margin"), callout("51°", OKAY, 28, head="Example"), gap=0.6)
        self.show([p, self._path(p, L, CYAN), self._circle(p), p.dots([-1], [0], ERR, .14), p.dots([q.real], [q.imag], AMBER, .13), led[0]])
        a = np.linspace(np.pi, np.pi + np.radians(pm[0]), 40)
        t.at("The phase margin is", p.line([0, q.real], [0, q.imag], AMBER, 3), p.line(.6 * np.cos(a), .6 * np.sin(a), AMBER, 5), led[1])
        t.at("the phase margin is fifty-one", led[2])

    def p_marg_4(self, t):
        w, L = loop()
        g = min(margins(w, L)[2])
        assert round(g, 2) == .13, g
        x = np.logspace(-2, 2, 400)

        def worst(k):
            den = np.polymul(np.polymul([INERTIA, 0, 0], [WHEEL, 1]), [TF, 1, 0])
            return np.roots(np.polyadd(den, k * np.polyadd(np.polymul([KP, KI], [TF, 1]), [KD, 0, 0]))).real.max()
        assert worst(.128) > 0 > worst(.134) and worst(13.6) < 0 < worst(13.8)
        y = np.array([worst(k) for k in x])
        p = Plot(self.FIG, (-2, 2), (-.1, .2), "Gain / nominal gain", "Largest real part, 1/s", [-2, -1, 0, 1, 2], [-.1, 0, .1, .2], logx=True)
        led = self.ledger(self.TXT, callout("Lag of 270° at low frequency", CYAN, 28, head="Integral + plant"), callout("Unstable below 13 %", ERR, 28, head="Lower limit"), callout("Lower effective gain", AMBER, 28, head="Saturation"), gap=0.55)
        k = y < .2
        self.show([p, p.line([.01, 100], [0, 0], DIM, 3)])
        t.at("The integral term and", led[0])
        t.at("If the gain falls", p.line(x[k], y[k], CYAN, 5), p.dots([.131], [0], ERR, .13), led[1])
        t.at("A saturated actuator reduces", led[2])

    def p_marg_5(self, t):
        w, L = loop()
        *_, m, f = margins(w, L)
        q = L[abs(w - f).argmin()]
        p = self._nyquist()
        led = self.ledger(self.RX, callout("Only two directions", AMBER, 28, head="GM and PM"), callout("Shortest distance to −1", OKAY, 28, head="Stability margin"), eq(r"s_m = \frac{1}{\max|S|} = \frac{1}{M_s}", size=50, color=OKAY, cap="Sensitivity peak"), gap=0.55)
        self.show([p, self._path(p, L, CYAN), p.dots([-1], [0], ERR, .14), led[0]])
        t.at("The shortest distance between", self._circle(p, 1 / m, -1, OKAY, 4), p.line([-1, q.real], [0, q.imag], OKAY, 5), led[1])
        t.at("It is equal to", led[2])

    def p_marg_6(self, t):
        w, L = loop()
        assert round(margins(w, L)[3], 2) == 1.35
        tab = self._table(["Value", "Common range", "Example"], [["Phase margin", "30° to 60°", "51°"], ["Gain margin", "2 to 5", "13.7"], ["Stability margin", "0.5 to 0.8", "0.74"], ["Sensitivity peak", "1.25 to 2", "1.35"]], align="lrr", size=30, dy=.95, width=12.4, colors={3: OKAY}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("a phase margin of", tab.r[0])
        t.at("a gain margin of", tab.r[1])
        t.at("and a stability margin", tab.r[2])
        t.at("The last range corresponds", tab.r[3])

    def p_marg_7(self, t):
        x = np.linspace(0, 1, 50)
        p = Plot(self.FIG, (0, 1), (-120, 0), "Frequency, rad/s", "Phase of a delay, °", [0, .25, .5, .75, 1], [-120, -80, -40, 0])
        led = self.ledger(self.TXT, eq(r"|e^{-j\omega\tau}| = 1", size=46, cap="Magnitude"), eq(r"\angle = -\omega\,\tau", size=50, color=AMBER, cap="Phase"), callout("Smallest delay that makes the loop unstable", OKAY, 28, head="Delay margin"), gap=0.55)
        self.show([p, led[0]])
        t.at("but it adds a", p.line(x, -np.degrees(x), AMBER, 5), p.tag("delay 1 s", .8, -40, AMBER, side=UP), p.line(x, -np.degrees(2 * x), ERR, 5), p.tag("delay 2 s", .6, -88, ERR, side=LEFT), led[1])
        t.at("The delay margin is", led[2])

    def p_marg_8(self, t):
        self.steps(t, (("", callout("No poles of L in the right half plane", CYAN, 28, head="Usual interpretation")), ("Poles at the origin", bullet("Poles at the origin are permitted", size=28)), ("For an unstable plant", callout("Count the encirclements of −1", ERR, 28, head="Unstable plant")), ("The eigenvalues of the", callout("Eigenvalues of the closed loop", OKAY, 28, head="Independent check"))), gap=0.45)

    def p_marg_9(self, t):
        self.steps(t, (("", callout("GM: gain. PM: lag. Mₛ: both together", CYAN, 29)), ("State all three values", callout("Three values and the lower gain limit", AMBER, 29)), ("and confirm the result", callout("Confirm with the poles of the closed loop", OKAY, 29))), self.KEY, 0.7)

    # -- 7 loop shaping -------------------------------------------------------------------------------------------------------
    def p_shape_1(self, t):
        w, L = loop()
        p = self._bode((-4, 6))
        self.show([p, self._curve(p, w, abs(L), CYAN), p.line([1e-3, 10], [1, 1], DIM, 2, dash=True)])
        led = self.ledger(self.TXT, callout("Large: attenuation", OKAY, 28, head="Low frequency"), callout("Small: noise, unknown dynamics", ERR, 28, head="High frequency"), callout("Enough phase margin", AMBER, 28, head="Gain crossover"), gap=0.6)
        t.at("L is large at", p.dots([.005], [np.interp(.005, w, abs(L))], OKAY, .14), led[0])
        t.at("It is small at", p.dots([3], [np.interp(3, w, abs(L))], ERR, .14), led[1])
        t.at("Near the gain crossover", p.dots([.169], [1], AMBER, .14), led[2])

    def p_shape_2(self, t):
        self.steps(t, (("", callout("Most important design parameter", AMBER, 28, head="Gain crossover frequency")), ("It determines approximately how", bullet("Speed of the closed loop", size=28)), ("up to which frequency", bullet("Range in which disturbances are attenuated", size=28)), ("but it brings the", callout("Closer to the effects neglected in the model", ERR, 28, head="Higher value"))), gap=0.5)

    def p_shape_3(self, t):
        self.steps(t, (("", callout("Requirement for the pointing accuracy", OKAY, 28, head="Lower limit of the crossover")), ("The upper limit has", label("Upper limit", ERR, 28, weight="BOLD")), ("These are the delay", bullet("Wheel, cycle time, computation", size=28)), ("the noise in the", bullet("Noise in the command, maximum torque", size=28)), ("and the first flexible", bullet("First flexible mode", size=28))), gap=0.42)

    @staticmethod
    @lru_cache
    def _computer():
        return [margins(*sampled(h, k)) for h, k in ((1.0, 0), (1.0, 1), (2.0, 1))]

    def p_shape_4(self, t):
        a, b, _ = self._computer()
        assert round(a[1][0]) == 42 and round(b[1][0]) == 32 and round(b[3], 1) == 2.2, (a[1], b[1], b[3])
        tab = self._table(["Implementation", "Phase margin", "Sensitivity peak"], [["Continuous", "51°", "1.35"], ["Cycle 1 s", "42°", f"{a[3]:.2f}"], ["Cycle 1 s, sent one cycle later", "32°", "2.2"]], align="lrr", size=29, dy=1.05, width=12.8, colors={0: OKAY, 2: ERR}, at=(-6.4, 2.0))
        self.show([tab.head])
        t.at("The continuous design has", tab.r[0])
        t.at("With a cycle of", tab.r[1])
        t.at("If the command is", tab.r[2])

    def p_shape_5(self, t):
        c = self._computer()[2]
        g = min(v for v in c[2] if v > 1)
        assert round(c[1][0]) == 13 and round(g, 1) == 1.4 and round(c[3], 1) == 5.7, (c[1], g, c[3])
        _, L = sampled(2.0, 1, 100001)
        p = self._nyquist()
        led = self.ledger(self.RX, callout("13°", ERR, 28, head="Phase margin"), callout("Gain margin 1.4, Mₛ 5.7", ERR, 28, head="Other values"), callout("Unstable", ERR, 28, head="Inertia a third lower"), gap=0.6)
        self.show([p, self._path(p, loop()[1], DIM, 3), p.dots([-1], [0], ERR, .14)])
        t.at("leaves thirteen degrees", self._path(p, L, ERR), led[0])
        t.at("The gain margin decreases", led[1])
        t.at("but an inertia that", led[2])
        k = 1.5 * L
        i = np.where(np.diff(np.sign(k.imag)))[0]
        assert min(k[i].real) < -1

    def p_shape_6(self, t):
        tab = self._table(["Step", "Selection", "Rule"], [["1", "Crossover frequency", "requirements"], ["2", "Gains kd and kp", "crossover, phase margin"], ["3", "Integral term, filter", "far below, far above"], ["4", "All margins", "complete model"]], align="lll", size=29, dy=1.0, width=12.6, colors={0: CYAN, 3: OKAY}, at=(-6.3, 2.0))
        self.show([tab.head])
        t.at("Select the crossover frequency", tab.r[0])
        t.at("Set the derivative and", tab.r[1])
        t.at("Add the integral term", tab.r[2])
        t.at("Then calculate all margins", tab.r[3])

    def p_shape_7(self, t):
        s = .1692j
        a = lambda v: np.degrees(np.angle(v))                                                      # noqa: E731
        pd, pi = KP + KD * s, KP + KI / s + KD * s
        v = [a(pi / pd), a(controller(s) / pi), a(1 / (WHEEL * s + 1)), self._computer()[1][1][0] - margins(*loop())[1][0]]
        assert [round(x) for x in v] == [-1, -4, -14, -19] and round(a(pd)) == 70 and round(a(pd) + sum(v)) == 32, (v, a(pd))
        tab = self._table(["Phase budget at the crossover", "Phase"], [["Lead of proportional and derivative term", "+70°"], ["Integral term", "−1°"], ["Filter", "−4°"], ["Wheel", "−14°"], ["Computer, 1 s with delay", "−19°"], ["Phase margin", "32°"]], align="lr", size=27, dy=.72, width=12.4, colors={5: AMBER}, at=(-6.2, 2.3))
        self.show([tab.head, tab.r[0]])
        t.at("The integral term takes", tab.r[1])
        t.at("the filter four", tab.r[2])
        t.at("the wheel fourteen", tab.r[3])
        t.at("the computer nineteen", tab.r[4])
        t.at("A phase budget lists", tab.r[5])

    def p_shape_8(self, t):
        self.steps(t, (("", callout("Crossover between accuracy and the limits", CYAN, 29)), ("A phase budget contains", callout("Phase budget with all contributions", AMBER, 29)), ("The controller gains follow", callout("Gains follow from this choice", OKAY, 29))), self.KEY, 0.7)

    # -- 8 flexible structures ------------------------------------------------------------------------------------------------
    def p_flex_1(self, t):
        w = np.logspace(-1, 1, 1201)
        p = Plot(self.FIG, (-1, 1), (-4, 1), "Frequency, rad/s", "Magnitude of the plant, rad/(N·m)", [-1, 0, 1], [-4, -3, -2, -1, 0, 1], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("Low damping", CYAN, 28, head="Solar array"), callout("Narrow peak", ERR, 28, head="Vibration mode"), callout("1 rad/s, 6 times the crossover", AMBER, 28, head="Example"), gap=0.6)
        k = lambda y: (y > 1e-4) & (y < 10)                                                        # noqa: E731
        a, b = abs(plant(1j * w)), abs(plant(1j * w, True))
        self.show([p, p.line(w[k(a)], a[k(a)], DIM, 4), led[0]])
        t.at("In the frequency response", p.line(w[k(b)], b[k(b)], CYAN, 4), led[1])
        t.at("We add one mode", led[2])

    @staticmethod
    @lru_cache
    def _flexible(kind="flexible"):
        return margins(*loop(kind))

    def p_flex_2(self, t):
        c, pm, g, *_ = self._flexible()
        assert round(pm[0]) == 51 and len(c) == 2 and round(min(v for v in g if v > 1), 1) == 5.0, (c, pm, g)
        w, L = loop("flexible")
        k = (w > .03) & (w < 5)
        p = Plot(self.FIG, (-1.5, .7), (-3, 1.5), "Frequency, rad/s", "Magnitude of L", [-1, 0], [-3, -2, -1, 0, 1], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("|L| > 1 again", ERR, 28, head="Peak"), callout("Phase margin 51°, gain margin 5", AMBER, 28, head="First crossing"), callout("“Good design”", ERR, 28, head="Simple program"), gap=0.6)
        self.show([p, p.line([.0317, 5], [1, 1], DIM, 3, dash=True), p.line(w[k][::60], abs(L)[k][::60], CYAN, 4), led[0]])
        t.at("The phase margin at", p.dots([c[0]], [1], AMBER, .13), led[1])
        t.at("A program that evaluates", led[2])

    def p_flex_3(self, t):
        c, pm, _, m, f = self._flexible()
        assert round(m, 1) == 3.6 and round(1 / m, 2) == .28 and round(pm[1]) == 18, (m, pm)
        w, L = loop("flexible")
        p = Plot((-6.7, .3, -2.7, 2.3), (-2.9, 1.35), (-1.9, .6), "Re L", "Im L", [-2, -1, 0, 1], [-1, 0])
        led = self.ledger(self.RX, callout("3.6, distance 0.28", ERR, 28, head="Sensitivity peak"), callout("Phase margin 18°", ERR, 28, head="Last crossing"), callout("Visible for several minutes", AMBER, 28, head="Vibration"), gap=0.6)
        self.show([p, self._path(p, L, CYAN, 4, (-2.9, 1.35, -1.9, .6), 6000), p.dots([-1], [0], ERR, .14)])
        t.at("It is three point", self._circle(p, 1 / m, -1, ERR, 4), led[0])
        t.at("At the last crossing", led[1])
        t.at("An attitude step excites", led[2])

    def p_flex_4(self, t):
        m = self._flexible("notch1.0")
        assert round(m[3], 1) == 1.4 and len(m[0]) == 1, m
        self.steps(t, (("The crossover frequency can", bullet("Lower crossover frequency", size=28)), ("a low-pass filter can", bullet("Low-pass filter: smaller magnitude at the mode", size=28)), ("or a notch filter", bullet("Notch filter: cancels the peak", size=28)), ("A notch at the", callout("3.6 → 1.4", OKAY, 30, head="Sensitivity peak with a notch"))), gap=0.55, show=())

    def p_flex_5(self, t):
        m = self._flexible("notch0.927")
        assert len(m[0]) == 2, m
        p = Plot(self.FIG, (-.25, .25), (-3, 1), "Frequency, rad/s", "Magnitude of L", [-.2, 0, .2], [-3, -2, -1, 0, 1], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("1 rad/s, exact", OKAY, 28, head="Notch"), callout("Shifted, peak above 1", ERR, 28, head="Tustin, cycle 1 s"), callout("Same effect", AMBER, 28, head="Error of the model"), gap=0.6)

        def c(kind, col):
            w, L = loop(kind)
            k = np.where((w > .5624) & (w < 1.778))[0][::40]
            return p.line(w[k], np.clip(abs(L[k]), 1e-3, 10), col, 4)
        self.show([p, p.line([.5624, 1.778], [1, 1], DIM, 3, dash=True), c("notch1.0", OKAY), led[0]])
        t.at("it moves to zero", c("notch0.927", ERR), led[1])
        t.at("An error in the", led[2])

    def p_flex_6(self, t):
        self.steps(t, (("", label("Variations within the tolerances", CYAN, 28, weight="BOLD")), ("The inertia", bullet("Inertia", size=28)), ("the frequencies and the", bullet("Frequency and damping of the modes", size=28)), ("and the delays are", bullet("Delays", size=28)), ("and the margins are", callout("Margins for every combination", AMBER, 28, head="Result"))), gap=0.42)

    def p_flex_7(self, t):
        self.steps(t, (("", callout("Saturation, sampling, quantisation, flight code", CYAN, 28, head="Nonlinear simulation")), ("Finally the loop is", callout("Test with the real computer", CYAN, 28, head="Hardware in the loop")), ("Measured delays often differ", callout("Update with the measured delays", AMBER, 28, head="Phase budget"))), gap=0.7)

    def p_flex_8(self, t):
        self.steps(t, (("", callout("Flexible mode close to −1, GM and PM look good", ERR, 29)), ("Check all crossings", callout("Check all crossings and Mₛ", AMBER, 29)), ("Verify the design with", callout("Variations, discrete controller", OKAY, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Stiffness, damping, constant disturbances", CYAN, 28, head="PID controller")), ("The flight version filters", callout("Filtered derivative of the measurement", OKAY, 28, head="Flight version")), ("protects the integral against", callout("Protected against windup", OKAY, 28, head="Integral"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Difference equation, stable filter", CYAN, 28, head="Conversion")), ("The cycle time and", callout("Reduce the phase margin", ERR, 28, head="Cycle time and computation delay")), ("so they belong in", callout("Part of the analysis from the beginning", AMBER, 28))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Selects the frequency at which |L| = 1", CYAN, 28, head="Loop shaping")), ("The gain margin", callout("GM, PM, sensitivity peak", CYAN, 28, head="Distance to instability")), ("Flexible structures require", callout("Check all crossings", AMBER, 28, head="Flexible structures"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("PID controller, conversion, margins", CYAN, 28, head="Lesson")), ("The next lecture uses", callout("Complete state instead of one output", OKAY, 28, head="Lecture 7.3")), ("It treats controllability", callout("Controllability, pole placement, LQR, estimator", AMBER, 28))), gap=0.7)
