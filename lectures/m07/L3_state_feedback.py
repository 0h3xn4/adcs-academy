"""m07.L3 State feedback: the pictures (script: L3_state_feedback.script.md).

Not shown, because they are exercises of the course: any gain as a number, the determinant of a controllability matrix, the solution of the
scalar LQR problem, the extended matrices of the integral action, the matrix of the loop with an observer, and the slowest pole of a loop
with an observer as a formula."""

from functools import lru_cache

from scipy.linalg import expm, solve_continuous_are, solve_continuous_lyapunov

from adcs_academy.lecture_pro import *  # noqa: F403

INERTIA, WHEEL, LIMIT, TORQUE = 30.0, 1.5, .02, 1e-4                               # kg m², s, N m, N m: satellite of lectures 7.1 and 7.2
DEG, AS = np.pi / 180, np.pi / 648000
A = np.array([[0, 1, 0], [0, 0, 1 / INERTIA], [0, 0, -1 / WHEEL]])
B = np.array([[0], [0], [1 / WHEEL]])
C = np.array([[1.0, 0, 0]])
SLOW = np.array([-.1 + .1j, -.1 - .1j, -.3])                                       # chosen poles of the example
Q, R = np.diag([1 / DEG ** 2, 0, 0]), 1 / LIMIT ** 2                               # Bryson: 1 degree, 20 mN m
START = np.array([DEG, 0, 0])


def place(p, a=A, b=B):
    n = len(a)
    W = np.column_stack([np.linalg.matrix_power(a, k) @ b for k in range(n)])
    c = np.poly(p)
    return (np.linalg.solve(W.T, np.eye(n)[-1]) @ sum(c[i] * np.linalg.matrix_power(a, n - i) for i in range(n + 1))).real[None]


@lru_cache
def regulator(scale=1.0):
    """Gain and Riccati solution. scale: factor on the weight of the command."""
    P = solve_continuous_are(A, B, Q, np.array([[R * scale]]))
    return B.T @ P / (R * scale), P


def motion(M, x, end, h=.02, bias=None):
    """Solution of dx/dt = M x + bias."""
    n = len(M)
    E = expm(np.block([[M, (np.zeros(n) if bias is None else bias)[:, None]], [np.zeros((1, n + 1))]]) * h)
    out = [np.append(x, 1.0)]
    for _ in range(int(round(end / h))):
        out.append(E @ out[-1])
    return np.arange(len(out)) * h, np.array(out)[:, :-1]


def decay(t, y, f=.02):
    return t[np.where(abs(y) > f * abs(y).max())[0][-1]]


def response(K, end=300):
    """Initial error of one degree: time, attitude in degrees, command in mN m, time to 2 %, largest command."""
    t, x = motion(A - B @ K, START, end)
    u = -1e3 * (x @ K.T)[:, 0]
    return t, x[:, 0] / DEG, u, decay(t, x[:, 0]), abs(u).max()


W = np.logspace(-2.3, 1.5, 20001)


def loop(K, L=None):
    """Loop transfer function at the input of the plant, with measured states or with an observer."""
    s = 1j * W[:, None, None] * np.eye(3)
    x = np.linalg.solve(s - A, np.broadcast_to(B, (len(W), 3, 1)))
    if L is None:
        return (K @ x)[:, 0, 0]
    return ((K @ np.linalg.solve(s - (A - B @ K - L @ C), np.broadcast_to(L, (len(W), 3, 1)))) @ (C @ x))[:, 0, 0]


def margins(G):
    a = abs(G)
    k = np.where((a[:-1] >= 1) & (a[1:] < 1))[0][-1]
    c = [i for i in np.where(np.diff(np.sign(G.imag)))[0] if -1 < G[i].real < -1e-3]
    pm = np.degrees(np.angle(-G[k]))
    return pm, (1 / a[c]).min() if c else np.inf, abs(1 + G).min(), np.radians(pm) / W[k]


@lru_cache
def observer(f):
    """Observer with f times the poles of the regulator: gain L and matrix of the closed loop in (x, error)."""
    K = regulator()[0]
    L = place(f * np.linalg.eigvals(A - B @ K), A.T, C.T).T
    return L, np.block([[A - B @ K, B @ K], [np.zeros((3, 3)), A - L @ C]])


@lru_cache
def noise(f):
    """1 sigma of the rate estimate in arcsec/s and of the command in mN m, star tracker 5 arcsec at 10 Hz."""
    L, M = observer(f)
    b = np.vstack([np.zeros((3, 1)), -L])
    X = solve_continuous_lyapunov(M, -b @ b.T * (5 * AS) ** 2 * .1)
    c = np.hstack([-regulator()[0], regulator()[0]])
    return np.sqrt(X[4, 4]) / AS, 1e3 * np.sqrt((c @ X @ c.T)[0, 0])


@lru_cache
def integral():
    a, b = np.block([[A, np.zeros((3, 1))], [C, np.zeros((1, 1))]]), np.vstack([B, [[0]]])
    q = np.diag([1 / DEG ** 2, 0, 0, 1 / (20 * DEG) ** 2])
    return a, b, b.T @ solve_continuous_are(a, b, q, np.array([[R]])) / R


def arrays(d):
    """Body 22 kg m² with two arrays of 4 kg m² (1 rad/s, damping 0.005), the second one stiffer by the factor 1 + d in frequency."""
    a, z = 4.0, .005
    M = np.linalg.inv(np.array([[30, a, a], [a, a, 0], [a, 0, a]]))
    k, c = np.diag([0, a, a * (1 + d) ** 2]), np.diag([0, 2 * z * a, 2 * z * a * (1 + d)])
    return np.block([[np.zeros((3, 3)), np.eye(3)], [-M @ k, -M @ c]]), np.append(np.zeros(3), M[:, 0])[:, None]


@lru_cache
def stop(d, end=60.0, n=1200):
    """Rank of the controllability matrix and largest command (minimum energy) that stops an opposite deflection of 0.1 degrees."""
    a, b = arrays(d)
    r = np.linalg.matrix_rank(np.column_stack([np.linalg.matrix_power(a, k) @ b for k in range(6)]))
    if r < 6:
        return r, np.inf
    h = end / n
    E = expm(a * h)
    v = [expm(a * h / 2) @ b]
    for _ in range(n - 1):
        v.append(E @ v[-1])
    v = np.array(v)[:, :, 0]
    x = np.linalg.solve(v.T @ v * h, -expm(a * end) @ np.array([0, .1 * DEG, -.1 * DEG, 0, 0, 0]))
    return r, 1e3 * abs(v @ x).max()


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)
    RX = (.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    def _nyquist(self):
        return Plot((-6.7, .3, -2.7, 2.3), (-2.9, 1.35), (-1.9, .6), "Re L", "Im L", [-2, -1, 0, 1], [-1, 0])

    @staticmethod
    def _path(p, G, c, sw=5):
        k = np.where((G.real > -2.9) & (G.real < 1.35) & (G.imag > -1.9) & (G.imag < .6))[0]
        k = k[np.unique(np.linspace(0, len(k) - 1, 700).astype(int))]
        return p.line(G[k].real, G[k].imag, c, sw)

    @staticmethod
    def _arc(p, r, c, sw=3):
        a = np.linspace(0, 2 * np.pi, 361)
        x, y = -1 + r * np.cos(a), r * np.sin(a)
        k = np.where((y < .6) & (x > -2.9))[0]
        k = np.roll(k, -(np.where(np.diff(k) > 1)[0][0] + 1)) if (np.diff(k) > 1).any() else k
        return p.line(x[k], y[k], c, sw)

    def _poles(self, x=(-1.1, .3), y=(-.6, .6)):
        return Plot(self.FIG, x, y, "Real part, 1/s", "Imaginary part, rad/s", [-1, -.5, 0], [-.5, 0, .5])

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 7   Control   |   Lecture 3", CYAN, 24), para("State feedback", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Controllability", "test", CYAN, -4.6), ("Gains", "two methods", AMBER, 0), ("Observer", "missing states", OKAY, 4.6))]
        self.show([head])
        t.at("We treat the test", b[0])
        t.at("two methods to calculate", link(b[0], b[1]), b[1])
        t.at("and the estimation of", link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", callout("Three gains for one loop", CYAN, 28, head="PID controller")), ("A satellite with several", callout("Several axes, actuator dynamics, flexible modes", ERR, 28, head="Satellite")), ("State feedback treats all", callout("All states in one calculation", OKAY, 28, head="State feedback")), ("The model of the", label("The model is an essential part of the design", AMBER, 28))), gap=0.45)

    def p_open_3(self, t):
        self.steps(t, (("", callout("Precise pointing, formation flight, landing", CYAN, 28, head="State feedback")), ("The same mathematics leads", callout("Same mathematics", AMBER, 28, head="Kalman filter")), ("The combination of both", callout("Basis of many flight control systems", OKAY, 28, head="Combination"))), gap=0.7)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Eigenvalues, stability margins (7.2), Kalman filter (module 5)", CYAN, 28, head="Assumed")), ("One result is your", label("Your own work", AMBER, 28, weight="BOLD")), ("You solve the optimal", bullet("Optimal control of a system with a single state", size=28))), gap=0.6)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one defines", "section two controllability", "Section three treats", "section four the", "Section five compares", "Section six adds", "Section seven describes", "section eight the"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("test the controllability", bullet("Test the controllability of a system", size=28)), ("You can calculate gains", bullet("Calculate gains with two methods and add an integral state", size=28)), ("You can design an", bullet("Design an observer", size=28)), ("and you know which", bullet("Know the limits of the separation principle", size=28))), self.WIDE, 0.45)

    # -- 1 state --------------------------------------------------------------------------------------------------------------
    def p_state_1(self, t):
        self.steps(t, (("", callout("Everything that is necessary to predict the future", CYAN, 28, head="State x")), ("A linear controller therefore", eq(r"\mathbf u = -\mathbf K\,\mathbf x", size=62, color=AMBER, cap="State feedback")), ("Some publications use the", callout("Sign convention: check before you copy a gain", ERR, 28))), gap=0.7)

    def p_state_2(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf x} = \mathbf A\,\mathbf x + \mathbf B\,\mathbf u", size=54, cap="Plant")), ("The closed loop is", eq(r"\dot{\mathbf x} = (\mathbf A - \mathbf B\,\mathbf K)\,\mathbf x", size=60, color=AMBER, cap="Closed loop")), ("The eigenvalues of this", callout("Eigenvalues of A − BK", OKAY, 28, head="Poles of the closed loop"))), gap=0.7)

    def p_state_3(self, t):
        tab = self._table(["State", "Unit"], [["Attitude", "rad"], ["Rate", "rad/s"], ["Torque of the wheel", "N·m"]], align="ll", size=30, dy=.95, width=8.4, colors={0: CYAN, 1: OKAY, 2: AMBER}, at=(-1.6, 2.2))
        self.show([])
        t.at("The inertia is thirty", callout("30 kg·m²", CYAN, 28, head="Inertia")(4.0).move_to([-6.4, 2.1, 0], aligned_edge=UP + LEFT))
        t.at("the wheel follows a", callout("1.5 s", AMBER, 28, head="Wheel")(4.0).move_to([-6.4, .4, 0], aligned_edge=UP + LEFT))
        t.at("The state has three", tab.head)
        t.at("the attitude, the rate", tab.r[0], tab.r[1])
        t.at("the torque of the wheel", tab.r[2])

    def p_state_4(self, t):
        p = self._poles()
        assert np.allclose(sorted(np.linalg.eigvals(A).real), [-1 / WHEEL, 0, 0])
        led = self.ledger(self.TXT, callout("Double pole at 0", ERR, 28, head="Rotation"), callout("−0.67 per second", CYAN, 28, head="Wheel"), callout("Keeps every rotation", AMBER, 28, head="Without control"), gap=0.6)
        self.show([p, p.line([0, 0], [-.6, .6], DIM, 3), p.dots([0], [0], ERR, .15), p.dots([-1 / WHEEL], [0], CYAN, .13)])
        t.at("The double pole at", led[0])
        t.at("the third pole to", led[1])
        t.at("The satellite keeps every", led[2])

    def p_state_5(self, t):
        self.steps(t, (("", callout("Proportional and derivative term", CYAN, 28, head="First two gains")), ("The third gain uses", callout("Torque that the wheel already produces", AMBER, 28, head="Third gain")), ("A PID design accepts", bullet("PID: lag of the wheel is a loss of phase", size=28)), ("State feedback includes the", bullet("State feedback: wheel is part of the model", size=28))), gap=0.55)

    def p_state_6(self, t):
        self.steps(t, (("", eq(r"\mathbf u = -\mathbf K\,\mathbf x + k_f\,r", size=58, color=AMBER, cap="With a feedforward term")), ("Its gain is calculated", callout("Output equal to the reference in the steady state", CYAN, 28, head="Calculated from the model")), ("If the model is", callout("Constant error with a wrong model", ERR, 28))), gap=0.7)

    def p_state_7(self, t):
        self.steps(t, (("", callout("Complete state times a gain matrix", CYAN, 29)), ("The poles of the", callout("Poles: eigenvalues of A − BK", AMBER, 29)), ("Two questions remain", callout("Can all poles be moved? Which values?", OKAY, 29))), self.KEY, 0.7)

    # -- 2 reachability -------------------------------------------------------------------------------------------------------
    def p_reach_1(self, t):
        self.steps(t, (("", callout("Any initial value to any final value in finite time", CYAN, 28, head="Controllable")), ("Åström and Murray use", callout("Word in the book of Åström and Murray", AMBER, 28, head="Reachable")), ("For a linear system", callout("Same meaning for linear systems in continuous time", OKAY, 28))), gap=0.7)

    def p_reach_2(self, t):
        self.steps(t, (("", eq(r"\mathbf W_c = \begin{bmatrix}\mathbf B & \mathbf{AB} & \mathbf A^2\mathbf B & \cdots & \mathbf A^{n-1}\mathbf B\end{bmatrix}", size=54, color=AMBER, cap="Controllability matrix")), ("The system is controllable", eq(r"\operatorname{rank}\mathbf W_c = n", size=56, color=OKAY, cap="Controllable exactly if")), ("has the full rank n", callout("n: number of states", DIM, 28))), gap=0.8)

    def p_reach_3(self, t):
        n = [node(s, 2.95, 1.3, c, at=(x, .9, 0), size=23) for s, c, x in (("Command", AMBER, -5.1), ("Wheel torque", CYAN, -1.7), ("Rate", CYAN, 1.7), ("Attitude", CYAN, 5.1))]
        assert np.linalg.matrix_rank(np.column_stack([B, A @ B, A @ A @ B])) == 3
        self.show([n[0]])
        t.at("changes first the torque", link(n[0], n[1]), n[1])
        t.at("then the rate", link(n[1], n[2]), n[2])
        t.at("and then the attitude", link(n[2], n[3]), n[3])
        t.at("The matrix has rank", callout("Rank 3 of 3: controllable with one wheel", OKAY, 28)(12.9).move_to([0, -1.5, 0]))

    @staticmethod
    def _satellite(x, y, a, b, k=1.0):
        """Body with two arrays, bent by a and b (exaggerated)."""
        s = np.linspace(0, 1, 30)
        r = [np.array([[x + d * (.45 * k + 2.0 * k * q), y + v * k * q * q, 0] for q in s]) for d, v in ((-1, a), (1, b))]
        return VGroup(*[VMobject(color=CYAN, stroke_width=7).set_points_smoothly(list(q)) for q in r], Rectangle(width=.9 * k, height=1.0 * k, color=AMBER, stroke_width=4, fill_color="#0b1624", fill_opacity=1).move_to([x, y, 0]))

    def p_reach_4(self, t):
        self.show([VGroup(self._satellite(-3.5, .9, -.7, .7), label("Both arrays together", OKAY, 26, weight="BOLD").move_to([-3.5, 2.15, 0]))])
        t.at("The torque on the", callout("Moved by the torque on the body", OKAY, 27)(5.8).move_to([-3.5, -1.2, 0]))
        t.at("If the arrays vibrate", self._satellite(3.5, .9, .7, .7), label("Against each other", ERR, 26, weight="BOLD").move_to([3.5, 2.15, 0]))
        t.at("and no command can", callout("Body at rest, no influence", ERR, 27)(5.8).move_to([3.5, -1.2, 0]))

    def p_reach_5(self, t):
        assert stop(0)[0] == 4
        tab = self._table(["Model", "Value"], [["Body 22 kg·m², two arrays of 4 kg·m²", "6 states"], ["Input", "torque on the body"], ["Rank of the controllability matrix", "4"], ["Vibration against each other", "2 states missing"]], align="ll", size=29, dy=1.0, width=12.8, colors={2: AMBER, 3: ERR}, at=(-6.4, 2.2))
        self.show([tab.head])
        t.at("It has six states", tab.r[0])
        t.at("one torque acts on", tab.r[1])
        t.at("With two equal arrays", tab.r[2])
        t.at("The two missing states", tab.r[3])

    def p_reach_6(self, t):
        self.steps(t, (("", callout("Poles can't be changed by state feedback", ERR, 28, head="Uncontrollable part")), ("If they are stable", callout("Uncontrollable part stable", OKAY, 28, head="Stabilizable")), ("The arrays have a", callout("Small damping, vibration decays", CYAN, 28, head="Solar arrays")), ("If the uncontrollable part", callout("Unstable part: no state feedback helps", ERR, 28))), gap=0.35)

    def p_reach_7(self, t):
        d = np.array([.02, .023, .026, .03, .035, .04, .05, .06, .07, .08, .1, .12, .14, .16, .18, .2])
        u = np.array([stop(float(v))[1] for v in d])
        assert stop(.1)[0] == 6 and round(stop(.1)[1]) == 6 and round(stop(.02)[1]) == 26, u
        p = Plot(self.FIG, (0, 20), (0, 30), "Difference of the array frequencies, %", "Largest torque, mN·m", [0, 5, 10, 15, 20], [0, 10, 20, 30])
        led = self.ledger(self.TXT, callout("Rank 6, 6 mN·m", OKAY, 28, head="Difference 10 %"), callout("Rank 6, 26 mN·m", ERR, 28, head="Difference 2 %"), callout("20 mN·m", AMBER, 28, head="Limit of the wheel"), gap=0.6)
        self.show([p])
        t.at("We calculate the torque", p.line(100 * d, u, CYAN, 5))
        t.at("It is six millinewton", p.dots([10], [stop(.1)[1]], OKAY, .13), led[0])
        t.at("With a difference of", p.dots([2], [u[0]], ERR, .13), led[1])
        t.at("more than the wheel", p.line([0, 20], [20, 20], AMBER, 3, dash=True), led[2])

    def p_reach_8(self, t):
        self.steps(t, (("", callout("Rank: yes or no", CYAN, 28)), ("The size of the", callout("Can be very large, especially in a short time", ERR, 28, head="Input")), ("The singular values of", callout("More informative", OKAY, 28, head="Singular values")), ("but they depend on", callout("Scale the states first", AMBER, 28, head="Units"))), gap=0.35)

    def p_reach_9(self, t):
        self.steps(t, (("", callout("Rank: does the input reach all states", CYAN, 29)), ("An uncontrollable part must", callout("Uncontrollable part must be stable", ERR, 29)), ("A system close to", callout("Almost uncontrollable: very large commands", AMBER, 29))), self.KEY, 0.7)

    # -- 3 pole placement -----------------------------------------------------------------------------------------------------
    def p_place_1(self, t):
        p = self._poles()
        led = self.ledger(self.TXT, callout("Controllable, one input", CYAN, 28, head="Condition"), callout("Complex poles in conjugate pairs", AMBER, 28, head="Restriction"), callout("List of desired poles", OKAY, 28, head="Start of the design"), gap=0.55)
        z = np.array([-.5 + .35j, -.5 - .35j, -.85])
        self.show([p, p.line([0, 0], [-.6, .6], DIM, 3), led[0]])
        t.at("so complex poles must", p.dots(z[:2].real, z[:2].imag, AMBER, .13), led[1])
        t.at("The design begins with", p.dots([z[2].real], [0], OKAY, .13), led[2])

    def p_place_2(self, t):
        self.steps(t, (("", callout("Exactly one gain matrix for these poles", CYAN, 28, head="One input")), ("Ackermann's formula calculates it", eq(r"\mathbf K = \begin{bmatrix}0 & \cdots & 0 & 1\end{bmatrix}\,\mathbf W_c^{-1}\,\alpha(\mathbf A)", size=56, color=AMBER, cap="Ackermann's formula")), ("the desired polynomial", eq(r"\alpha(s) = (s - p_1)(s - p_2)\cdots(s - p_n)", size=50, cap="Desired polynomial"))), gap=0.6)

    def p_place_3(self, t):
        self.steps(t, (("", callout("Inverse only for a controllable system", CYAN, 28)), ("For systems of high", callout("Columns almost parallel, inaccurate", ERR, 28, head="High order")), ("Numerical libraries contain better", callout("scipy.signal.place_poles", OKAY, 28, head="Better algorithm")), ("Always calculate the eigenvalues", callout("Eigenvalues of the result", AMBER, 28, head="Check"))), gap=0.35)

    def p_place_4(self, t):
        x, y, _, s, u = response(place(SLOW))
        assert round(s) == 45 and round(u) == 5, (s, u)
        p = Plot(self.FIG, (0, 60), (-.2, 1.1), "Time, s", "Attitude error, °", [0, 15, 30, 45, 60], [0, .5, 1])
        led = self.ledger(self.TXT, callout("−0.1 ± 0.1j, −0.3", CYAN, 28, head="Poles, 1/s"), callout("Below 2 % after 45 s", OKAY, 28, head="Error of 1°"), callout("5 mN·m of 20 mN·m", AMBER, 28, head="Largest command"), gap=0.6)
        self.show([p, led[0]])
        k = slice(0, 3001, 15)
        t.at("An initial error of", p.line(x[k], y[k], CYAN, 5), led[1])
        t.at("The largest command is", led[2])

    def p_place_5(self, t):
        a, b = response(place(SLOW)), response(place(2 * SLOW))
        assert round(b[3] * 2 / a[3], 2) == 1 and round(b[4]) == 38 and round(b[4] / a[4]) == 7, b[3:]
        p = Plot(self.FIG, (0, 60), (-42, 22), "Time, s", "Command, mN·m", [0, 15, 30, 45, 60], [-40, -20, 0, 20])
        led = self.ledger(self.TXT, callout("Twice as fast, 23 s", OKAY, 28, head="Poles × 2"), callout("38 mN·m, 7 times larger", ERR, 28, head="Largest command"), callout("20 mN·m", AMBER, 28, head="Limit of the wheel"), gap=0.6)
        k = slice(0, 3001, 10)
        self.show([p, p.line(a[0][k], a[2][k], CYAN, 5)])
        t.at("The response is exactly", led[0])
        t.at("The largest command", p.line(b[0][k], b[2][k], ERR, 5), led[1])
        t.at("almost twice the limit", p.line([0, 60], [-20, -20], AMBER, 3, dash=True), led[2])

    def p_place_6(self, t):
        self.steps(t, (("", label("Selection of the poles", CYAN, 28, weight="BOLD")), ("For a model with", bullet("Many states: effect of a single pole not obvious", size=28)), ("with several inputs", bullet("Several inputs: gain matrix not unique", size=28)), ("The method also gives", callout("No information about robustness", ERR, 28))), gap=0.6)

    def p_place_7(self, t):
        self.steps(t, (("", label("Typical use", CYAN, 28, weight="BOLD")), ("for small systems", bullet("Small systems, observers", size=28)), ("if a specification prescribes", bullet("Poles prescribed by a specification", size=28)), ("A practical rule is", callout("Change the poles only as much as necessary", AMBER, 28, head="Practical rule"))), gap=0.6)

    def p_place_8(self, t):
        self.steps(t, (("", callout("Exactly the desired poles", OKAY, 29)), ("The size of the", callout("Command and margins are a result, not an input", ERR, 29)), ("Both must be verified", callout("Verify both after the design", AMBER, 29))), self.KEY, 0.7)

    # -- 4 LQR ----------------------------------------------------------------------------------------------------------------
    def p_lqr_1(self, t):
        self.steps(t, (("", eq(r"J = \int_0^\infty \left(\mathbf x^T\mathbf Q\,\mathbf x + \mathbf u^T\mathbf R\,\mathbf u\right)dt", size=56, color=AMBER, cap="Cost function")), ("The matrix Q weights", bullet("Q: weight of the deviation of the state", size=28)), ("the matrix R weights", bullet("R: weight of the command", size=28)), ("The controller with the", callout("Best compromise for these weights", OKAY, 28, head="Minimum cost"))), gap=0.55)

    def p_lqr_2(self, t):
        self.steps(t, (("", eq(r"\mathbf K = \mathbf R^{-1}\,\mathbf B^T\,\mathbf P", size=56, color=AMBER, cap="Constant gain")), ("which solves the algebraic", eq(r"\mathbf A^T\mathbf P + \mathbf P\mathbf A - \mathbf P\mathbf B\mathbf R^{-1}\mathbf B^T\mathbf P + \mathbf Q = \mathbf 0", size=52, cap="Algebraic Riccati equation")), ("The correct one is", callout("Solution that makes the closed loop stable", OKAY, 28))), gap=0.7)

    def p_lqr_3(self, t):
        self.steps(t, (("", label("Conditions for a unique stabilising solution", CYAN, 28, weight="BOLD")), ("The first is that", bullet("A and B stabilizable", size=28)), ("The second is that", bullet("Q and A detectable", size=28)), ("It means that no", callout("No unstable motion is invisible for the cost", AMBER, 28)), ("R must be positive", bullet("R positive definite", size=28))), gap=0.45)

    def p_lqr_4(self, t):
        self.steps(t, (("", eq(r"J_{\min} = \mathbf x_0^T\,\mathbf P\,\mathbf x_0", size=58, color=AMBER, cap="Minimum cost")), ("For any other stable", eq(r"\mathbf A_{cl}^T\mathbf P_K + \mathbf P_K\mathbf A_{cl} + \mathbf Q + \mathbf K^T\mathbf R\,\mathbf K = \mathbf 0", size=50, cap="Any other stable gain: Lyapunov equation")), ("so two controllers can", callout("Comparison without a simulation", OKAY, 28))), gap=0.7)

    def p_lqr_5(self, t):
        self.steps(t, (("", callout("Bryson's rule", CYAN, 28, head="First choice")), ("Both matrices are diagonal", eq(r"Q_{ii} = \frac{1}{x_{i,\max}^2} \qquad R_{jj} = \frac{1}{u_{j,\max}^2}", size=56, color=AMBER, cap="Largest acceptable values")), ("After that, all terms", callout("No unit, similar size, then adjust with simulations", OKAY, 28))), gap=0.6)

    def p_lqr_6(self, t):
        x, y, u, s, m = response(regulator()[0])
        assert round(s) == 32 and round(m, 3) == 20, (s, m)
        p = Plot(self.FIG, (0, 60), (-.2, 1.1), "Time, s", "Attitude error, °", [0, 15, 30, 45, 60], [0, .5, 1])
        led = self.ledger(self.TXT, callout("1° and 20 mN·m", CYAN, 28, head="Accepted values"), callout("20 mN·m", AMBER, 28, head="Largest command"), callout("Below 2 % after 32 s", OKAY, 28, head="Error of 1°"), gap=0.6)
        self.show([p, led[0]])
        k = slice(0, 3001, 15)
        t.at("For an initial error", p.line(x[k], y[k], CYAN, 5))
        t.at("the largest command is", led[1])
        t.at("the error decays to", led[2])

    def p_lqr_7(self, t):
        f = 10.0 ** np.arange(-3, 4.1, .5)
        q = [response(regulator(float(v))[0], 400)[3:] for v in f]
        a, b, c = (response(regulator(float(v))[0], 400)[3:] for v in (.01, 1, 100))
        assert round(c[1]) == 2 and round(a[1]) == 200 and round(c[0] / b[0], 1) == 3.0, (a, b, c)
        p = Plot(self.FIG, (0, 3), (0, 3), "Largest command, mN·m", "Time to 2 %, s", [0, 1, 2, 3], [0, 1, 2, 3], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("2 mN·m, 98 s", CYAN, 28, head="R × 100"), callout("200 mN·m, 12 s", ERR, 28, head="R / 100"), callout("One number", OKAY, 28, head="Design parameter"), gap=0.6)
        k = [i for i, v in enumerate(q) if v[1] >= 1 and v[1] <= 1000]
        self.show([p, p.line([q[i][1] for i in k], [q[i][0] for i in k], DIM, 5), p.dots([b[1]], [b[0]], AMBER, .13)])
        t.at("If R is one", p.dots([c[1]], [c[0]], CYAN, .13), led[0])
        t.at("the command is ten", p.dots([a[1]], [a[0]], ERR, .13), led[1])
        t.at("The engineer changes one", led[2])

    @staticmethod
    def _cost(K):
        M = A - B @ K
        return START @ solve_continuous_lyapunov(M.T, -(Q + K.T @ K * R)) @ START / (START @ regulator()[1] @ START)

    def p_lqr_8(self, t):
        x = np.linspace(.7, 2.3, 60)
        y = [self._cost(place(v * SLOW)) for v in x]
        a, b = self._cost(place(SLOW)), self._cost(place(1.5 * SLOW))
        assert round(a, 2) == 1.25 and 1 < b < 1.01, (a, b)
        p = Plot(self.FIG, (.7, 2.3), (.9, 1.7), "Factor on the poles", "Cost / minimum cost", [1, 1.5, 2], [1, 1.2, 1.4, 1.6])
        led = self.ledger(self.TXT, callout("25 % more", ERR, 28, head="Poles of section 3"), callout("Less than 1 % more", OKAY, 28, head="Poles × 1.5"), callout("Small effect of the gains", AMBER, 28, head="Flat optimum"), gap=0.6)
        self.show([p, p.line([.7, 2.3], [1, 1], DIM, 3, dash=True), p.line(x, y, CYAN, 5)])
        t.at("The poles of the", p.dots([1], [a], ERR, .13), led[0])
        t.at("With all poles faster", p.dots([1.5], [b], OKAY, .13), led[1])
        t.at("The optimum is flat", led[2])

    def p_lqr_9(self, t):
        self.steps(t, (("", callout("Only for this cost function", CYAN, 28, head="Optimal")), ("Q and R are", callout("Chosen by the designer", AMBER, 28, head="Weights")), ("the limits of the", callout("Not part of the problem", ERR, 28, head="Limits of the actuator")), ("it can still violate", callout("Optimal design can violate requirements", ERR, 28))), gap=0.4)

    def p_lqr_10(self, t):
        self.steps(t, (("", callout("Weighted sum of deviation and effort", CYAN, 29)), ("The gain follows from", callout("Stabilising solution of the Riccati equation", AMBER, 29)), ("Begin with Bryson's rule", callout("Bryson's rule, variation, check", OKAY, 29))), self.KEY, 0.7)

    # -- 5 robustness ---------------------------------------------------------------------------------------------------------
    def p_robust_1(self, t):
        a, b = node("Plant", 3.2, 1.3, AMBER, sub="command to states", at=(.6, .9, 0), size=25), node("Gain K", 3.2, 1.3, CYAN, sub="states to command", at=(.6, -1.6, 0), size=25)
        ln = lambda *q: VMobject(color=DIM, stroke_width=3).set_points_as_corners([[*v, 0] for v in q])       # noqa: E731
        self.show([a, b, arrow2(np.array([-3.4, .9, 0]), np.array([-1.0, .9, 0]), DIM, 3), VGroup(ln((2.2, .9), (4.4, .9), (4.4, -1.6)), arrow2(np.array([4.4, -1.6, 0]), np.array([2.2, -1.6, 0]), DIM, 3)), ln((-1.0, -1.6), (-4.6, -1.6), (-4.6, .9), (-4.0, .9)),
                   VGroup(Dot([-3.4, .9, 0], .08, color=ERR), Dot([-4.0, .9, 0], .08, color=ERR), label("loop opened here", ERR, 24).move_to([-3.7, 1.5, 0]))])
        t.at("The loop transfer function", MathTex(r"L(s) = \mathbf K\,(s\mathbf I - \mathbf A)^{-1}\,\mathbf B", font_size=46, color=AMBER).move_to([.6, 2.2, 0]))
        t.at("For one input this", label("one input: a single function", OKAY, 26).move_to([.6, -2.75, 0]))

    def p_robust_2(self, t):
        G = loop(regulator()[0])
        assert margins(G)[2] > .9999
        p = self._nyquist()
        led = self.ledger(self.RX, eq(r"|1 + L(j\omega)| \ge 1", size=50, color=OKAY, cap="Kalman inequality"), callout("Curve outside the circle", CYAN, 28, head="Nyquist plot"), callout("No amplification at the input of the plant", AMBER, 28, head="|S| ≤ 1"), gap=0.6)
        self.show([p, p.dots([-1], [0], ERR, .14)])
        t.at("the Nyquist curve never", self._path(p, G, CYAN), self._arc(p, 1, OKAY), led[0], led[1])
        t.at("The sensitivity function is", led[2])

    def p_robust_3(self, t):
        assert round(margins(loop(regulator()[0]))[0]) == 65
        tab = self._table(["Property", "Guaranteed", "Example"], [["Phase margin", "at least 60°", "65°"], ["Increase of the gain", "no limit", "no limit"], ["Decrease of the gain", "to 1/2", "no limit"]], align="lll", size=30, dy=1.0, width=12.6, colors={0: OKAY}, at=(-6.3, 2.2))
        assert all(np.linalg.eigvals(A - k * B @ regulator()[0]).real.max() < 0 for k in (1e-4, .01, .5, 10, 1e4))
        self.show([tab.head])
        t.at("The phase margin is", tab.r[0])
        t.at("The gain may increase", tab.r[1])
        t.at("or decrease to one", tab.r[2])
        t.at("With several inputs", callout("Several inputs: for each channel if R is diagonal", AMBER, 28)(12.6).move_to([0, -2.4, 0]))

    def p_robust_4(self, t):
        a, b = margins(loop(place(SLOW))), margins(loop(place(SLOW / 2)))
        assert round(a[0]) == 38 and round(b[0]) == 22 and round(b[1], 1) == 1.5, (a, b)
        p = self._nyquist()
        led = self.ledger(self.RX, callout("No guarantee", ERR, 28, head="Pole placement"), callout("Phase margin 38°", AMBER, 28, head="Poles of section 3"), callout("Phase margin 22°, gain margin 1.5", ERR, 28, head="All poles divided by 2"), gap=0.6)
        self.show([p, p.dots([-1], [0], ERR, .14), self._arc(p, 1, DIM, 2), led[0]])
        t.at("The design with the", self._path(p, loop(place(SLOW)), AMBER), led[1])
        t.at("If we divide all", self._path(p, loop(place(SLOW / 2)), ERR), led[2])

    def p_robust_5(self, t):
        e = np.linalg.eigvals(A - B @ regulator()[0])
        assert round(min(e.real), 2) == -.67
        p = self._poles()
        led = self.ledger(self.TXT, callout("Stable pole at −0.67", CYAN, 28, head="Wheel"), callout("Wheel slowed down artificially", ERR, 28, head="Pole placement"), callout("Pole not moved", OKAY, 28, head="Optimal regulator"), gap=0.55)
        self.show([p, p.line([0, 0], [-.6, .6], DIM, 3), p.dots([-1 / WHEEL], [0], CYAN, .19), led[0]])
        t.at("The list of desired", p.dots(SLOW.real, SLOW.imag, ERR, .11), led[1])
        t.at("The optimal regulator leaves", p.dots(e.real, e.imag, OKAY, .11), led[2])

    def p_robust_6(self, t):
        a, b = margins(loop(regulator()[0]))[3], margins(loop(regulator(.01)[0]))[3]
        assert round(a, 1) == 3.8 and round(b, 1) == 1.3, (a, b)
        self.steps(t, (("", callout("Continuous controller, all states measured, correct order", CYAN, 28, head="Conditions of the guarantee")), ("In our example", callout("3.8 s", OKAY, 28, head="Tolerated delay")), ("With a weight R", callout("1.3 s", ERR, 28, head="Tolerated delay with R / 100"))), gap=0.7)

    def p_robust_7(self, t):
        self.steps(t, (("", callout("Regulator, measured states: at least 60°", OKAY, 29)), ("Pole placement can give", callout("Pole placement: stable but possibly fragile", ERR, 29)), ("Calculate the margins", callout("Margins for every design", AMBER, 29))), self.KEY, 0.7)

    # -- 6 integral -----------------------------------------------------------------------------------------------------------
    def p_integ_1(self, t):
        x, y = motion(A - B @ regulator()[0], np.zeros(3), 100, bias=np.array([0, TORQUE / INERTIA, 0]))
        y = y[:, 0] / AS
        assert round(y[-1]) == 25, y[-1]
        p = Plot(self.FIG, (0, 100), (0, 30), "Time, s", "Attitude error, arcsec", [0, 25, 50, 75, 100], [0, 10, 20, 30])
        led = self.ledger(self.TXT, callout("100 µN·m", CYAN, 28, head="Disturbance torque"), callout("25 arcsec", ERR, 28, head="Remaining error"), callout("Only with an exact model", AMBER, 28, head="Feedforward"), gap=0.6)
        self.show([p])
        t.at("a constant disturbance torque", led[0])
        t.at("leaves an attitude error", p.line(x[::50], y[::50], ERR, 5), led[1])
        t.at("A feedforward term could", led[2])

    def p_integ_2(self, t):
        self.steps(t, (("", callout("Additional state in the controller", CYAN, 28, head="Integral")), ("It is the integral", eq(r"\dot z = y - r", size=60, color=AMBER, cap="Difference between output and reference")), ("The state vector of", callout("Extended system, same design method", OKAY, 28)), ("You write the extended", callout("Extended matrices: your own work", AMBER, 28))), gap=0.45)

    def p_integ_3(self, t):
        self.steps(t, (("", eq(r"\mathbf u = -\mathbf K\,\mathbf x - \mathbf k_i\,z", size=58, color=AMBER, cap="Control law")), ("If the closed loop", eq(r"\text{stable} \;\Rightarrow\; \dot z = 0 \;\Rightarrow\; y = r", size=54, color=OKAY, cap="Steady state"))), gap=1.0)

    def p_integ_4(self, t):
        a, b, K = integral()
        for f in (.8, 1.2):
            q = a.copy()
            q[1, 2] /= f
            assert np.linalg.eigvals(q - b @ K).real.max() < 0
            assert abs(np.linalg.solve(q - b @ K, [0, -TORQUE / INERTIA / f, 0, 0])[0]) < 1e-15
        self.steps(t, (("", callout("Values of the matrices, size of the disturbance", CYAN, 28, head="Not used in the argument")), ("The only condition is", callout("Stability", AMBER, 28, head="Only condition")), ("The inertia may be", callout("Error in the steady state is still zero", OKAY, 28, head="Inertia wrong by 20 %"))), gap=0.7)

    def p_integ_5(self, t):
        a, b, K = integral()
        x, y = motion(a - b @ K, np.zeros(4), 150, bias=np.array([0, TORQUE / INERTIA, 0, 0]))
        _, z = motion(A - B @ regulator()[0], np.zeros(3), 150, bias=np.array([0, TORQUE / INERTIA, 0]))
        y = y[:, 0] / AS
        assert round(y.max()) == 18 and 88 < decay(x, y) < 96, (y.max(), decay(x, y))
        p = Plot(self.FIG, (0, 150), (0, 30), "Time, s", "Attitude error, arcsec", [0, 50, 100, 150], [0, 10, 20, 30])
        led = self.ledger(self.TXT, callout("20 °·s", CYAN, 28, head="Accepted integral"), callout("18 arcsec", AMBER, 28, head="Largest error"), callout("Below 2 % after 90 s", OKAY, 28, head="Error removed"), gap=0.6)
        self.show([p, p.line(x[::50], z[::50, 0] / AS, DIM, 3, dash=True)])
        t.at("We accept an integral", led[0])
        t.at("the attitude error rises", p.line(x[::50], np.maximum(y[::50], 0), CYAN, 5), led[1])
        t.at("it is below two", led[2])

    def p_integ_6(self, t):
        a, b, K = integral()
        x, y = motion(a - b @ K, np.append(START, 0), 150)
        _, z = motion(A - B @ regulator()[0], START, 150)
        y, z = y[:, 0] / DEG, z[:, 0] / DEG
        assert round(-100 * y.min()) == 30 and round(-100 * z.min()) == 5
        p = Plot(self.FIG, (0, 150), (-.4, 1.1), "Time, s", "Attitude error, °", [0, 50, 100, 150], [0, .5, 1])
        led = self.ledger(self.TXT, callout("5 % → 30 %", ERR, 28, head="Overshoot"), callout("Protection against windup", AMBER, 28, head="Saturation"), callout("Smooth reference profile", OKAY, 28, head="Improvement"), gap=0.6)
        self.show([p, p.line(x[::25], z[::25], OKAY, 4)])
        t.at("The overshoot after an", p.line(x[::25], y[::25], ERR, 5), led[0])
        t.at("Protection against windup", led[1])
        t.at("A smooth reference profile", led[2])

    def p_integ_7(self, t):
        self.steps(t, (("", callout("No constant error, if the loop is stable", OKAY, 29)), ("The extended system is", callout("Extended system, same methods", CYAN, 29)), ("The additional weight determines", callout("Weight: how fast the error disappears", AMBER, 29))), self.KEY, 0.7)

    # -- 7 observer -----------------------------------------------------------------------------------------------------------
    def p_obs_1(self, t):
        self.steps(t, (("", callout("Attitude", OKAY, 28, head="Measured by the star tracker")), ("but not the rate", callout("Rate, torque of the wheel", ERR, 28, head="Not measured")), ("The missing states must", callout("Calculated from output and command", CYAN, 28, head="Observer"))), gap=0.7)

    def p_obs_2(self, t):
        self.steps(t, (("", callout("Copy of the model in the flight computer", CYAN, 28, head="Observer")), ("In addition, the difference", eq(r"\dot{\hat{\mathbf x}} = \mathbf A\,\hat{\mathbf x} + \mathbf B\,\mathbf u + \mathbf L\,(\mathbf y - \mathbf C\,\hat{\mathbf x})", size=56, color=AMBER, cap="Model and correction")), ("Without this correction", callout("Estimate of an unstable plant diverges", ERR, 28, head="Without correction"))), gap=0.6)

    def p_obs_3(self, t):
        self.steps(t, (("", eq(r"\mathbf e = \mathbf x - \hat{\mathbf x}", size=54, cap="Estimation error")), ("the matrix of the", eq(r"\dot{\mathbf e} = (\mathbf A - \mathbf L\,\mathbf C)\,\mathbf e", size=60, color=AMBER)), ("the error decays", callout("Decays for every initial value and every command", OKAY, 28, head="Negative real parts"))), gap=0.8)

    def p_obs_4(self, t):
        tab = self._table(["State feedback", "Observer"], [["A", "A transposed"], ["B", "C transposed"], ["K", "L transposed"], ["Controllability", "Observability"]], align="ll", size=29, dy=.85, width=10.6, colors={3: OKAY}, at=(-5.3, 2.3))
        self.show([tab.head])
        t.at("The matrix A transposed", tab.r[0])
        t.at("and C transposed replaces", tab.r[1])
        t.at("The property is called", tab.r[2], callout("Duality: one program for both gains", AMBER, 28)(10.6).move_to([0, -2.6, 0]))
        t.at("The counterpart of controllability", tab.r[3])

    def p_obs_5(self, t):
        a, _ = arrays(0)
        c = np.eye(6)[:1]
        assert np.linalg.matrix_rank(np.vstack([c @ np.linalg.matrix_power(a, k) for k in range(6)])) == 4
        self.steps(t, (("", callout("State can be calculated from output and input", CYAN, 28, head="Observable")), ("The observability matrix must", eq(r"\operatorname{rank}\begin{bmatrix}\mathbf C\\ \mathbf{CA}\\ \vdots\\ \mathbf{CA}^{n-1}\end{bmatrix} = n", size=38, color=AMBER)), ("For the satellite with", callout("Vibration against each other not visible, rank 4 of 6", ERR, 28, head="Two equal arrays"))), gap=0.4)

    def p_obs_6(self, t):
        out = []
        for f in (3, 6):
            x, e = motion(observer(f)[1][3:, 3:], np.array([0, .05 * DEG, 0]), 60, .01)
            out.append((x, e[:, 1] / .05 / DEG, decay(x, e[:, 1])))
        assert round(out[0][2]) == 10 and round(out[1][2]) == 5, [o[2] for o in out]
        p = Plot(self.FIG, (0, 15), (-.4, 1.1), "Time, s", "Error of the rate / initial error", [0, 5, 10, 15], [0, .5, 1])
        led = self.ledger(self.TXT, callout("2 to 6 times the controller", AMBER, 28, head="Usual start"), callout("2 % after 10 s", CYAN, 28, head="Factor 3"), callout("2 % after 5 s", OKAY, 28, head="Factor 6"), gap=0.55)
        k = slice(0, 1501, 10)
        self.show([p])
        t.at("two to six times", led[0])
        t.at("An initial error of", p.line(out[0][0][k], out[0][1][k], CYAN, 5), led[1])
        t.at("With a factor of", p.line(out[1][0][k], out[1][1][k], OKAY, 5), led[2])

    def p_obs_7(self, t):
        f = np.append(np.arange(1, 10, .5), 10)
        y = np.array([noise(float(v))[0] for v in f])
        assert round(y[4], 1) == .5 and round(y[-1] / y[4]) == 13, y
        p = Plot(self.FIG, (0, 10), (-2, 1), "Speed of the observer / controller", "Noise of the rate, arcsec/s", [0, 2, 4, 6, 8, 10], [-2, -1, 0, 1], logy=True)
        led = self.ledger(self.TXT, callout("5 arcsec, 10 per second", CYAN, 28, head="Star tracker"), callout("0.5 arcsec/s", OKAY, 28, head="Factor 3"), callout("13 times larger", ERR, 28, head="Factor 10"), gap=0.6)
        self.show([p, p.line(f, y, DIM, 5)])
        t.at("With a star tracker", led[0])
        t.at("the noise of the rate", p.dots([3], [y[4]], OKAY, .13), led[1])
        t.at("For a factor of ten", p.dots([10], [y[-1]], ERR, .13), led[2])

    def p_obs_8(self, t):
        self.steps(t, (("", callout("Same structure as this observer", CYAN, 28, head="Kalman filter")), ("It is calculated from", callout("Noise of the sensor and of the process", AMBER, 28, head="Gain")), ("and it minimises the", callout("Smallest variance of the estimate", OKAY, 28)), ("The selection of poles", callout("Noise model instead of a list of poles", OKAY, 28))), gap=0.5)

    def p_obs_9(self, t):
        d = np.array([0, TORQUE / INERTIA, 0])
        b = np.linalg.solve(observer(3)[1], -np.concatenate([d, d]))[0] / AS
        assert round(b) == 35, b
        self.steps(t, (("", callout("Disturbance torque not part of the model", ERR, 28, head="Constant error of the estimate")), ("In our example with", callout("25 arcsec → 35 arcsec", AMBER, 28, head="Attitude error under the constant torque")), ("A usual remedy is", callout("Disturbance as an additional state of the observer", OKAY, 28, head="Remedy"))), gap=0.7)

    def p_obs_10(self, t):
        self.steps(t, (("", callout("Model with a correction from the measurement", CYAN, 29)), ("Its error decays with", callout("Eigenvalues of A − LC", AMBER, 29)), ("The speed of the", callout("Compromise: convergence and noise", OKAY, 29))), self.KEY, 0.7)

    # -- 8 separation ---------------------------------------------------------------------------------------------------------
    def p_sep_1(self, t):
        a, o, k = (node(s, 3.0, 1.3, c, sub=u, at=(x, y, 0), size=25) for s, c, u, x, y in (("Plant", AMBER, "3 states", 2.6, 1.0), ("Observer", CYAN, "3 states", 2.6, -1.6), ("Gain K", OKAY, "uses the estimate", -3.2, -1.6)))
        ln = lambda *q: VMobject(color=DIM, stroke_width=3).set_points_as_corners([[*v, 0] for v in q])       # noqa: E731
        ar = lambda p, q: arrow2(np.array([*p, 0.0]), np.array([*q, 0.0]), DIM, 3)                            # noqa: E731
        self.show([k])
        t.at("The controller uses the", link(o, k, "estimate"), o)
        t.at("The closed loop contains", a, VGroup(ln((-5.6, -1.6), (-5.6, 1.0)), ln((-4.7, -1.6), (-5.6, -1.6)), ar((-5.6, 1.0), (1.1, 1.0))), VGroup(ln((-.4, 1.0), (-.4, -.65), (2.0, -.65)), ar((2.0, -.65), (2.0, -.95))), VGroup(ln((4.1, 1.0), (5.6, 1.0), (5.6, -1.6)), ar((5.6, -1.6), (4.1, -1.6))),
             VGroup(label("command u", INK, 24).move_to([-3.2, 1.35, 0]), label("output y", INK, 24).move_to([5.55, 1.4, 0])))
        t.at("so the number of", label("6 states", AMBER, 28, weight="BOLD").move_to([-3.2, .2, 0]))

    def p_sep_2(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf x} = (\mathbf A - \mathbf{BK})\,\mathbf x + \mathbf{BK}\,\mathbf e", size=54, color=AMBER, cap="State")), ("but the plant doesn't", eq(r"\dot{\mathbf e} = (\mathbf A - \mathbf{LC})\,\mathbf e", size=54, color=CYAN, cap="Error, without x")), ("The poles of the", callout("Poles of A − BK together with poles of A − LC", OKAY, 28, head="Complete system"))), gap=0.7)

    def p_sep_3(self, t):
        self.steps(t, (("", label("Separation principle", AMBER, 30, weight="BOLD")), ("The gain K depends", callout("K from A and B, L from A and C", CYAN, 28, head="Gains")), ("Two teams can design", callout("Independent design", OKAY, 28, head="Controller and estimator")), ("The combination of an", callout("Optimal regulator with a Kalman filter: LQG", CYAN, 28))), gap=0.45)

    def p_sep_4(self, t):
        L, M = observer(3)
        K = regulator()[0]
        a = np.linalg.eigvals(A - B @ K)
        full = np.linalg.eigvals(np.block([[A, -B @ K], [L @ C, A - B @ K - L @ C]]))
        want = np.concatenate([a, 3 * a])
        assert max(abs(full - v).min() for v in want) < 1e-6
        p = Plot(self.FIG, (-2.3, .3), (-.8, .8), "Real part, 1/s", "Imaginary part, rad/s", [-2, -1, 0], [-.5, 0, .5])
        led = self.ledger(self.TXT, callout("3 poles", OKAY, 28, head="Regulator"), callout("3 times these values", CYAN, 28, head="Observer"), callout("All well damped", AMBER, 28, head="Impression"), gap=0.6)
        self.show([p, p.line([0, 0], [-.8, .8], DIM, 3), p.dots(a.real, a.imag, OKAY, .13), led[0]])
        t.at("three times these values", p.dots(3 * a.real, 3 * a.imag, CYAN, .13), led[1])
        t.at("The poles alone suggest", led[2])

    def p_sep_5(self, t):
        self.steps(t, (("", callout("Only for measured states", CYAN, 28, head="Guarantee of the optimal regulator")), ("With an observer in", callout("No guaranteed margin", ERR, 28, head="Observer in the loop")), ("John Doyle showed this", callout("Counterexample of J. C. Doyle, 1978", AMBER, 28, head="Optimal regulator and optimal filter"))), gap=0.7)

    def p_sep_6(self, t):
        K = regulator()[0]
        a, b = margins(loop(K, observer(3)[0])), margins(loop(K, observer(1)[0]))
        assert round(a[0]) == 39 and round(a[1], 1) == 3.3 and round(b[0]) == 30, (a, b)
        p = self._nyquist()
        led = self.ledger(self.RX, callout("Phase margin 65°", OKAY, 28, head="States measured"), callout("Phase margin 39°, gain margin 3.3", AMBER, 28, head="Observer, factor 3"), callout("Phase margin 30°", ERR, 28, head="Observer, factor 1"), gap=0.55)
        self.show([p, p.dots([-1], [0], ERR, .14)])
        t.at("With complete state measurement", self._path(p, loop(K), OKAY), led[0])
        t.at("With an observer that", self._path(p, loop(K, observer(3)[0]), AMBER), led[1])
        t.at("With a factor of", self._path(p, loop(K, observer(1)[0]), ERR), led[2])

    def p_sep_7(self, t):
        K = regulator()[0]
        q = {f: (margins(loop(K, observer(f)[0]))[0], noise(float(f))[1]) for f in (1, 3, 6, 10)}
        assert round(q[10][0]) == 53 and round(q[3][1], 2) in (.04, .05) and round(q[10][1], 1) == .7, q
        tab = self._table(["Observer / regulator", "Phase margin", "Noise of the command"], [[str(f), f"{v[0]:.0f}°", f"{v[1]:.2g} mN·m" if f != 1 else f"{v[1]:.3f} mN·m"] for f, v in q.items()], align="lrr", size=28, dy=.85, width=12.8, colors={1: AMBER, 3: OKAY}, at=(-6.4, 2.3))
        self.show([tab.head, tab.r[0], tab.r[1], tab.r[2]])
        t.at("With a factor of", tab.r[3])
        t.at("The design therefore has", callout("Compromise between robustness and noise", AMBER, 28)(12.8).move_to([0, -2.6, 0]))

    def p_sep_8(self, t):
        self.steps(t, (("", callout("Poles and margins with observer, sampling, delays", CYAN, 28, head="1  Complete loop")), ("Vary the parameters of", callout("Plant varied, observer keeps its nominal model", AMBER, 28, head="2  Variations")), ("Then simulate the nonlinear", callout("Saturation, realistic initial error of the estimate", OKAY, 28, head="3  Simulation"))), gap=0.65)

    def p_sep_9(self, t):
        self.steps(t, (("", callout("Guaranteed: poles of the nominal system", OKAY, 29)), ("It doesn't guarantee robustness", callout("Not guaranteed: robustness", ERR, 29)), ("The margins of the", callout("Calculate the margins with the observer", AMBER, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Poles of a controllable system", CYAN, 28, head="State feedback")), ("The rank of the", callout("Rank of the controllability matrix", AMBER, 28, head="Test")), ("Ackermann's formula gives", callout("Gain for one input, no effort, no robustness", CYAN, 28, head="Ackermann's formula"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Deviation against effort", CYAN, 28, head="Linear quadratic regulator")), ("With measured states", callout("Phase margin at least 60°", OKAY, 28, head="Measured states")), ("An integral state removes", callout("No error under a constant disturbance", AMBER, 28, head="Integral state"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Estimates the states that aren't measured", CYAN, 28, head="Observer")), ("Regulator and observer can", callout("Separate design, same poles", OKAY, 28, head="Separation principle")), ("The margins of the", callout("Verify separately", ERR, 28, head="Margins"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("All functions, applied to an unstable system", CYAN, 28, head="Lesson")), ("The next lecture returns", callout("Attitude in three dimensions", OKAY, 28, head="Lecture 7.4")), ("It treats the quaternion", callout("Quaternion controller, unwinding, gyroscopic torque", AMBER, 28))), gap=0.7)
