"""m07.L1 Linear systems: the pictures (script: L1_linear_systems.script.md).

Not shown, because they are exercises of the course: the linearised cart with the pendulum and its eigenvalues, the Jacobian of a simple
pendulum, the formula of the overshoot and its value for a damping ratio, the formula for the time of the peak, a good step for the central
difference, the identity for the numerator, and the answers of "Check yourself"."""

from functools import lru_cache

from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.signal import TransferFunction, step

from adcs_academy.lecture_pro import *  # noqa: F403

NM = np.sqrt(398600.4415 / 6928.137 ** 3)                                          # mean motion, 550 km
JX, JY, JZ, DAMP = 24.0, 30.0, 12.0, 0.01                                          # kg m², N m s
KG = 3 * NM ** 2 * (JX - JZ)                                                       # stiffness, N m/rad
WN, TOP = np.sqrt(KG / JY), KG / 2
ZETA = DAMP / (2 * JY * WN)
AP = np.array([[0, 1], [-KG / JY, -DAMP / JY]])
DEG = np.degrees
assert round(TOP * 1e6) == 22 and round(KG * 1e6) == 43 and round(DEG(TOP / KG)) == 29
LOOP = lambda kd: [JY * 1.5, JY, kd, .3]                                          # attitude loop with a wheel delay of 1.5 s     # noqa: E731


def real(u):
    return DEG(.5 * np.arcsin(2 * u / KG))


@lru_cache
def pitch(u, hours=3.0):
    """Pitch angle after a sudden constant torque u in N m, nonlinear model: minutes, degrees."""
    t = np.linspace(0, hours * 3600, 361)
    s = solve_ivp(lambda _, x: [x[1], (u - DAMP * x[1] - TOP * np.sin(2 * x[0])) / JY], (0, t[-1]), [0, 0], t_eval=t, rtol=1e-8, atol=1e-11)
    return t / 60, DEG(s.y[0])


def characteristic(t, y, final=1.0):
    out = np.where(abs(y - final) > .02 * final)[0]
    return t[np.argmax(y >= .9 * final)] - t[np.argmax(y >= .1 * final)], 100 * (y.max() / final - 1), t[min(out[-1] + 1, len(t) - 1)]


@lru_cache
def response(kd, zero=False, end=200):
    return step(TransferFunction([kd, .3] if zero else [.3], LOOP(kd)), T=np.linspace(0, end, 100 * end + 1))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 7   Control   |   Lecture 1", CYAN, 24), para("Linear systems", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.7, 1.3, c, sub=u, at=(x, -.9, 0), size=25) for s, u, c, x in (("Nonlinear model", "equations of motion", AMBER, -4.6), ("Linear model", "at an operating point", CYAN, 0), ("Evaluation", "stability, response", OKAY, 4.6))]
        self.show([head])
        t.at("We derive such a", b[0], link(b[0], b[1]), b[1])
        t.at("evaluate it with", link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", callout("Torque depends on the sine of the angle, actuators are limited", AMBER, 28, head="Real plant")), ("A linear model describes", callout("Only near an operating point", CYAN, 28, head="Linear model")), ("An engineer must know", callout("Model and valid range", OKAY, 28, head="Necessary knowledge"))), gap=0.7)

    def p_open_3(self, t):
        self.steps(t, (("", label("Linear model", CYAN, 28, weight="BOLD")), ("The gains are calculated", bullet("Calculate the gains", size=28)), ("the stability margins are", bullet("Verify the stability margins", size=28)), ("the requirements for the", bullet("Define the speed and accuracy of the response", size=28)), ("The nonlinear simulation then", callout("Confirms the result with the complete equations", OKAY, 28, head="Nonlinear simulation"))), gap=0.42)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Taylor series, matrices, eigenvalues, gravity gradient (2.4)", CYAN, 28, head="Assumed")), ("Two results are your", label("Your own work", AMBER, 28, weight="BOLD")), ("You linearise the equations", bullet("Linearise a cart with an inverted pendulum", size=28)), ("you derive the overshoot", bullet("Overshoot as a function of the damping ratio", size=28))), gap=0.5)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("The first two treat", "and their linearisation", "Section three calculates", "Section four treats", "section five discrete-time", "Section six introduces", "The last two sections", "for second-order systems"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("linearise a nonlinear", bullet("Linearise a model, analytically and numerically", size=28)), ("decide on stability", bullet("Decide on stability, continuous and discrete", size=28)), ("calculate a transfer function", bullet("Calculate a transfer function from a state space model", size=28)), ("read the characteristic", bullet("Read the values of a step response", size=28))), self.WIDE, 0.45)

    # -- 1 model --------------------------------------------------------------------------------------------------------------
    def p_model_1(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf x} = \mathbf f(\mathbf x, \mathbf u)", size=62, color=AMBER, cap="Derivative of the state")), ("The state contains all", callout("Summary of the past for the prediction of the future", CYAN, 28, head="State x")), ("A second function h", eq(r"\mathbf y = \mathbf h(\mathbf x, \mathbf u)", size=58, cap="Measured output"))), gap=0.6)

    def _satellite(self, angle, c=(-3.6, -.1, 0), k=1.0):
        """Satellite as two masses on a rod, angle of the rod from the direction to the Earth in degrees, positive to the right."""
        c, d = np.array(c, float), np.array([np.sin(angle * DEGREES), -np.cos(angle * DEGREES), 0]) * 1.55 * k
        rod = Line(c - d, c + d, color=INK, stroke_width=5)
        return VGroup(rod, Dot(c - d, radius=.13, color=AMBER), Dot(c + d, radius=.13, color=AMBER), RoundedRectangle(corner_radius=.06, width=.8 * k, height=.8 * k, color=CYAN, stroke_width=3, fill_color=PANEL, fill_opacity=1).rotate(angle * DEGREES).move_to(c))

    def p_model_2(self, t):
        c = np.array([-3.6, -.1, 0])
        down = arrow2(c, c + np.array([0, -2.5, 0]), DIM, 3)
        a = Arc(radius=1.9, start_angle=-PI / 2, angle=25 * DEGREES, arc_center=c, color=AMBER, stroke_width=4)
        led = self.ledger(self.TXT, callout("550 km", CYAN, 28, head="Altitude"), callout("Axis normal to the orbital plane", CYAN, 28, head="Pitch angle θ"), eq(r"M_G = -M_{\max} \sin 2\theta", size=46, color=AMBER, cap="Gravity gradient torque"), gap=0.55)
        self.show([down, label("Earth", DIM, 24).move_to([-4.4, -2.45, 0]), self._satellite(25), led[0]])
        t.at("We consider the pitch", a, MathTex(r"\theta", font_size=44, color=AMBER).move_to(c + np.array([.55, -2.2, 0])), led[1])
        t.at("The gravity gradient torque", led[2])

    def p_model_3(self, t):
        x = np.linspace(-90, 90, 181)
        p = Plot(self.FIG, (-90, 90), (-25, 25), "Pitch angle, °", "Gravity gradient torque, µN·m", [-90, -45, 0, 45, 90], [-20, -10, 0, 10, 20])
        led = self.ledger(self.TXT, callout("24, 30, 12 kg·m²", CYAN, 28, head="Moments of inertia"), callout("22 µN·m at 45°", AMBER, 28, head="Largest torque"), callout("Proportional to the rate", CYAN, 28, head="Damper"), gap=0.6)
        self.show([p, led[0]])
        t.at("The largest gravity gradient", p.line(x, -TOP * 1e6 * np.sin(2 * np.radians(x)), AMBER, 5), led[1])
        t.at("A damper produces a", led[2])

    def p_model_4(self, t):
        self.steps(t, (("", eq(r"\mathbf x = \begin{bmatrix} \theta \\ \omega \end{bmatrix}", size=48, cap="State: angle and rate")), ("The derivative of the", eq(r"\dot\theta = \omega", size=52, cap="First equation")), ("The derivative of the rate", eq(r"\dot\omega = \frac{1}{I_y}\left(-M_{\max} \sin 2\theta - d\,\omega + u\right)", size=52, color=AMBER, cap="Second equation"))), gap=0.42)

    def p_model_5(self, t):
        self.steps(t, (("", eq(r"\mathbf f(\mathbf x_e, \mathbf u_e) = \mathbf 0", size=62, color=AMBER, cap="Equilibrium: state and input")), ("The satellite then remains", callout("The state remains constant", CYAN, 28)), ("The input belongs to", callout("Constant torque: different equilibrium", AMBER, 28))), gap=0.65)

    def p_model_6(self, t):
        assert round(real(10e-6), 1) == 13.8
        g, x = VGroup(), (-5.0, -1.75, 1.5, 4.75)
        for a, u in zip((0, 90, 180, 270), x):
            s = self._satellite(a, (u, .2, 0), .8)
            s[2].set_color(CYAN)
            g.add(VGroup(s, label(f"{a}°", INK, 27).move_to([u, -1.55, 0])))
        self.show([])
        t.at("the pitch rate must", callout("ω = 0 and sin 2θ = 0", CYAN, 27)(12.6).move_to([0, 2.25, 0]))
        t.at("This gives four equilibria", g)
        t.at("With a constant torque", callout("10 µN·m: first equilibrium at 13.8° instead of 0°", AMBER, 28)(12.6).move_to([0, -2.5, 0]))

    def p_model_7(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf x} = \mathbf f(\mathbf x, \mathbf u)", size=54, color=AMBER)), ("An equilibrium is a", eq(r"\mathbf f(\mathbf x_e, \mathbf u_e) = \mathbf 0", size=54, color=AMBER)), ("A nonlinear system can", callout("Several equilibria, position depends on the input", CYAN, 29))), self.KEY, 0.65)

    # -- 2 linearisation ------------------------------------------------------------------------------------------------------
    def p_lin_1(self, t):
        self.steps(t, (("", eq(r"\delta\mathbf x = \mathbf x - \mathbf x_e, \qquad \delta\mathbf u = \mathbf u - \mathbf u_e", size=56, color=AMBER, cap="Deviations from the equilibrium")), ("Near the equilibrium both", callout("Small near the equilibrium", CYAN, 28)), ("All linear models in", callout("Linear models calculate with deviations, not absolute values", OKAY, 28))), gap=0.7)

    def p_lin_2(self, t):
        self.steps(t, (("", eq(r"\mathbf f(\mathbf x, \mathbf u) = \underbrace{\mathbf f(\mathbf x_e, \mathbf u_e)}_{\mathbf 0} + \mathbf A\,\delta\mathbf x + \mathbf B\,\delta\mathbf u + \dots", size=50, cap="Taylor series")), ("We keep the terms", callout("Terms of higher order neglected", ERR, 28)), ("The result is a", eq(r"\delta\dot{\mathbf x} = \mathbf A\,\delta\mathbf x + \mathbf B\,\delta\mathbf u", size=58, color=AMBER, cap="Linear model"))), gap=0.6)

    def p_lin_3(self, t):
        a = eq(r"\mathbf A = \left.\frac{\partial \mathbf f}{\partial \mathbf x}\right|_{e}", size=54, color=AMBER, cap="One column per state")(5).move_to([-5.9, 1.1, 0], aligned_edge=LEFT)
        b = eq(r"\mathbf B = \left.\frac{\partial \mathbf f}{\partial \mathbf u}\right|_{e}", size=54, color=AMBER, cap="One column per input")(5).move_to([.6, 1.1, 0], aligned_edge=LEFT)
        c = eq(r"\mathbf C = \left.\frac{\partial \mathbf h}{\partial \mathbf x}\right|_{e}, \qquad \mathbf D = \left.\frac{\partial \mathbf h}{\partial \mathbf u}\right|_{e}", size=46, cap="Output")(12).move_to([-5.9, -1.1, 0], aligned_edge=LEFT)
        self.show([a])
        t.at("A column of B", b)
        t.at("The output function gives", c)
        t.at("All derivatives are taken", callout("All derivatives at the equilibrium", CYAN, 28)(12.6).move_to([0, -2.6, 0]))

    def p_lin_4(self, t):
        self.steps(t, (("", eq(r"\mathbf A = \begin{bmatrix} 0 & 1 \\ -k/I_y & -d/I_y \end{bmatrix}, \qquad \mathbf B = \begin{bmatrix} 0 \\ 1/I_y \end{bmatrix}", size=52, color=AMBER, cap="Equilibrium θ = 0")), ("The second row contains", callout("Stiffness k, damping d, divided by the moment of inertia", CYAN, 28, head="Second row")), ("The stiffness has the", eq(r"k = 2\,M_{\max} = 43\ \mathrm{\mu N\,m/rad}", size=50, cap="Gravity gradient"))), gap=0.55)

    def p_lin_5(self, t):
        x = np.linspace(-30, 120, 151)
        f = lambda v: -TOP * 1e6 * np.sin(2 * np.radians(v))                                       # noqa: E731
        p = Plot(self.FIG, (-30, 120), (-25, 25), "Pitch angle, °", "Gravity gradient torque, µN·m", [0, 45, 90], [-20, -10, 0, 10, 20])
        sl = KG * 1e6 * np.pi / 180
        led = self.ledger(self.TXT, callout("Negative slope: restoring", OKAY, 28, head="0°"), callout("Positive slope: away from the equilibrium", ERR, 28, head="90°"), callout("Same equations, different A", CYAN, 28), gap=0.6)
        self.show([p, p.line(x, f(x), DIM, 4), p.dots([90], [0], ERR, .12)])
        t.at("The first attitude has", p.line([-18, 18], [18 * sl, -18 * sl], OKAY, 6), p.dots([0], [0], OKAY, .12), led[0])
        t.at("while the second one", p.line([72, 108], [-18 * sl, 18 * sl], ERR, 6), led[1])
        t.at("torque that increases", led[2])

    def p_lin_6(self, t):
        assert [round(DEG(u / KG), 1) for u in (1e-5, 2e-5)] == [13.3, 26.6] and round(real(2e-5)) == 34
        tab = self._table(["Constant torque", "Linear model", "Correct angle"], [["5 µN·m", f"{DEG(5e-6 / KG):.1f}°", f"{real(5e-6):.1f}°"], ["10 µN·m", "13.3°", "13.8°"], ["20 µN·m", "26.6°", "34.0°"]], align="lrr", size=30, dy=1.0, width=12.4, colors={2: ERR}, at=(-6.2, 2.1))
        self.show([])
        t.at("With a constant torque", tab.head, tab.r[0], tab.r[1])
        t.at("With twenty micronewton", tab.r[2])

    def p_lin_7(self, t):
        a = np.linspace(0, 90, 91)
        p = Plot(self.FIG, (0, 60), (0, 40), "Pitch angle, °", "Torque, µN·m", [0, 15, 30, 45, 60], [0, 10, 20, 30, 40])
        led = self.ledger(self.TXT, callout("Limit 22 µN·m", ERR, 28, head="Real torque"), callout("No equilibrium above it: rotation", ERR, 28, head="Satellite"), callout("No limit, no warning", AMBER, 28, head="Linear model"), gap=0.6)
        self.show([p, p.line(a[:61], TOP * 1e6 * np.sin(2 * np.radians(a[:61])), CYAN, 5), led[0]])
        t.at("The satellite starts to", led[1])
        t.at("The linear model gives", p.line([0, 50], [0, KG * 1e6 * np.radians(50)], AMBER, 5), led[2])

    def p_lin_8(self, t):
        assert pitch(18.3e-6, 6)[1].max() < 60 and pitch(18.6e-6, 6)[1].max() > 90 and round(18.5e-6 / TOP, 2) == .86
        p = Plot(self.FIG, (0, 180), (0, 120), "Time, min", "Pitch angle, °", [0, 60, 120, 180], [0, 30, 60, 90, 120])
        led = self.ledger(self.TXT, callout("Moves beyond the equilibrium", AMBER, 28, head="Sudden torque"), callout("18.5 µN·m, 86 % of the static limit", ERR, 28, head="Dynamic limit"), callout("Time-dependent inputs", OKAY, 28, head="Test"), gap=0.6)
        self.show([p])
        x, y = pitch(18e-6)
        t.at("If the torque is", p.line(x, y, OKAY, 5), p.tag("18 µN·m", 178, y[-1] - 2, OKAY, side=UP + LEFT, buff=.15), led[0])
        x, y = pitch(18.6e-6)
        k = y < 120
        t.at("In the simulation it", p.line(x[k], y[k], ERR, 5), p.tag("18.6 µN·m", 92, 74, ERR, side=UP), led[1])
        t.at("The valid range must", led[2])

    def p_lin_9(self, t):
        self.steps(t, (("", callout("Only about a solution of the nonlinear model", CYAN, 28, head="Linearisation")), ("At any other point", callout("Constant term not zero, state moves away", ERR, 28, head="Other points")), ("If the solution changes", eq(r"\delta\dot{\mathbf x} = \mathbf A(t)\,\delta\mathbf x + \mathbf B(t)\,\delta\mathbf u", size=54, color=AMBER, cap="Planned slew: matrices depend on time"))), gap=0.6)

    def p_lin_10(self, t):
        self.steps(t, (("", eq(r"\delta\dot{\mathbf x} = \mathbf A\,\delta\mathbf x + \mathbf B\,\delta\mathbf u", size=56, color=AMBER)), ("Each equilibrium has its", callout("One set of matrices for each equilibrium", CYAN, 29)), ("The model doesn't contain", callout("Determine the limits with the nonlinear equations", ERR, 29))), self.KEY, 0.65)

    # -- 3 numerical derivatives ----------------------------------------------------------------------------------------------
    def p_diff_1(self, t):
        self.steps(t, (("", callout("Aerodynamics, flexible parts, tables", CYAN, 28, head="Large simulation")), ("the matrices are calculated", callout("Finite differences from the existing program", AMBER, 28, head="Matrices")), ("Finite differences are also", callout("Independent of the derivation on paper", OKAY, 28, head="Test"))), gap=0.7)

    def p_diff_2(self, t):
        self.steps(t, (("", eq(r"\frac{f(x + h) - f(x)}{h}", size=54, color=AMBER, cap="Forward difference")), ("The central difference uses", eq(r"\frac{f(x + h) - f(x - h)}{2h}", size=54, color=CYAN, cap="Central difference")), ("For n states", callout("n + 1 calls for the forward, 2n for the central difference", CYAN, 28, head="n states"))), gap=0.5)

    def p_diff_3(self, t):
        self.steps(t, (("", callout("Higher terms of the Taylor series neglected", CYAN, 28, head="Truncation error")), ("For the forward difference", eq(r"\text{forward: } \sim h", size=52, color=AMBER)), ("For the central difference", eq(r"\text{central: } \sim h^2", size=52, color=CYAN))), gap=0.7)

    def p_diff_4(self, t):
        self.steps(t, (("", callout("Difference of two almost equal numbers", ERR, 28, head="Rounding error")), ("This part is inversely", eq(r"\sim \frac{\varepsilon}{h}", size=58, color=ERR, cap="ε: error of the calculated function")), ("A smaller step therefore", callout("Smaller step: first error decreases, second increases", AMBER, 28))), gap=0.6)

    def _errors(self, digits=None):
        te = .5 * np.arcsin(2 * 8e-6 / KG)
        q = lambda v: np.round(np.sin(2 * v), digits) if digits else np.sin(2 * v)                 # noqa: E731
        h = 10.0 ** np.arange(-15, -.9, .25)
        return h, np.array([max(abs((q(te + s) - q(te)) / s / (2 * np.cos(2 * te)) - 1), 1e-10) for s in h])

    def p_diff_5(self, t):
        h, e = self._errors()
        k = int(e.argmin())
        assert 1e-9 < np.median(e[(h > 3e-9) & (h < 3e-8)]) < 3e-8 and -9 < np.log10(h[k]) < -7, (h[k], e[k])
        p = Plot(self.FIG, (-15, 0), (-10, 0), "Step h, rad", "Relative error of the stiffness", [-15, -12, -9, -6, -3, 0], [-10, -8, -6, -4, -2, 0], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("Forward difference, double precision", CYAN, 28, head="Calculation"), callout("Relative error about 10⁻⁸", OKAY, 28, head="Step of 10⁻⁸"), callout("Error increases again", ERR, 28, head="Much smaller steps"), gap=0.6)
        self.show([p, led[0]])
        right = h > 1e-8 * .99
        t.at("The error first decreases", p.line(h[right], e[right], AMBER, 5))
        t.at("At a step of ten", p.dots([1e-8], [1e-8], OKAY, .14), led[1])
        t.at("With much smaller steps", p.line(h[h < 1.01e-8], e[h < 1.01e-8], ERR, 5), led[2])

    def p_diff_6(self, t):
        self.steps(t, (("", eq(r"h_{\mathrm{opt}} \sim \sqrt{\varepsilon}", size=62, color=AMBER, cap="Forward difference")), ("If the function contains", callout("Iterations that stop early, tables with few digits", ERR, 28, head="Larger error of the function")), ("the step must be", callout("Larger step necessary", OKAY, 28))), gap=0.65)

    def p_diff_7(self, t):
        h, e = self._errors(6)
        k = (h > 3e-4) & (h < 3e-3)
        assert 2e-4 < e[k].min() < 2e-3 and e[abs(h / 1e-8 - 1) < .01][0] > .9, (e[k], h[e.argmin()])
        p = Plot(self.FIG, (-9, 0), (-4, 1), "Step h, rad", "Relative error of the stiffness", [-9, -6, -3, 0], [-4, -3, -2, -1, 0, 1], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("Six decimal places", CYAN, 28, head="Function"), callout("10⁻³, error of order 10⁻³", OKAY, 28, head="Best step"), callout("Useless result", ERR, 28, head="Step of 10⁻⁸"), gap=0.6)
        k = h >= .99e-9
        self.show([p, led[0]])
        t.at("The best step is", p.line(h[k], np.clip(e[k], 1e-4, 10), AMBER, 5), led[1])
        t.at("A step of ten", p.dots([1e-8], [1], ERR, .14), led[2])

    def p_diff_8(self, t):
        assert round(np.spacing(6.928e6) * 1e9, 1) == .9 and round(np.spacing(6.928e6) / 2 / 1e-8, 2) == .05
        tab = self._table(["Orbit radius in metres", ""], [["Value", "6 928 000 m"], ["Distance between two numbers", "0.9 nm"], ["Step h", "10 nm"], ["Error of the step", "up to 5 %"]], align="lr", size=29, dy=.85, width=12.4, colors={3: ERR}, at=(-6.2, 2.3))
        self.show([tab.head])
        t.at("An orbit radius in", tab.r[0])
        t.at("Double precision numbers of", tab.r[1])
        t.at("If the step is", tab.r[2], tab.r[3])
        t.at("Each state therefore needs", callout("One step for each state", OKAY, 28)(12.4).move_to([0, -2.65, 0]))

    def p_diff_9(self, t):
        self.steps(t, (("", callout("Large h: truncation. Small h: rounding", CYAN, 29)), ("Select the step", callout("One step per state, check with a second step", OKAY, 29)), ("You determine a good", callout("Step for the central difference: your work", AMBER, 29))), self.KEY, 0.7)

    # -- 4 stability ----------------------------------------------------------------------------------------------------------
    def p_stab_1(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf x} = \mathbf A\,\mathbf x", size=60, cap="Without an input")), ("If A has different", callout("Change of coordinates separates the equations", CYAN, 28, head="Different eigenvalues")), ("Each coordinate then follows", eq(r"z_i(t) = e^{\lambda_i t}\,z_i(0)", size=58, color=AMBER, cap="One term for each eigenvalue"))), gap=0.6)

    def p_stab_2(self, t):
        x = np.linspace(0, 12, 241)
        out = []
        for i, (s, c, h) in enumerate(((-.25, OKAY, "Re λ < 0"), (0, AMBER, "Re λ = 0"), (.15, ERR, "Re λ > 0"))):
            p = Plot((-6.7 + 4.55 * i, -2.6 + 4.55 * i, -1.7, 1.7), (0, 12), (-6, 6), "Time", "", [], [])
            out.append(VGroup(p, p.line(x, (1 if s else .6) * (4 if s < 0 else 1 if s else 4) * np.exp(s * x) * np.cos(2 * x), c, 4), label(h, c, 27).move_to([-4.65 + 4.55 * i, 2.3, 0])))
        self.show(out)
        t.at("The imaginary part gives", callout("Angular frequency of the oscillation", CYAN, 28, head="Im λ")(12.9).move_to([0, -2.45, 0]))

    def p_stab_3(self, t):
        self.steps(t, (("", eq(r"\operatorname{Re} \lambda_i < 0 \quad \text{for all } i", size=60, color=OKAY, cap="Asymptotically stable")), ("all deviations decay", callout("All deviations decay to zero", CYAN, 28)), ("If one eigenvalue has", callout("One positive real part is sufficient", ERR, 28, head="Unstable"))), gap=0.65)

    def p_stab_4(self, t):
        a, b = np.linalg.eigvals(AP), np.linalg.eigvals([[0, 1], [KG / JY, -DAMP / JY]]).real
        m = 1e3
        assert round(2 * np.pi / abs(a[0].imag) / 60) == 88 and round(-1 / a[0].real / 60) == 100 and round(1 / b.max() / 60) == 16
        p = Plot((-6.6, .6, -2.6, 2.2), (-1.6, 1.6), (-1.6, 1.6), "Re λ, 10⁻³ 1/s", "Im λ, 10⁻³ 1/s", [-1, 0, 1], [-1, 0, 1])
        led = self.ledger((1.5, 6.75, -3.0, 2.3), callout("Period 88 min, decay 100 min", OKAY, 28, head="θ = 0"), callout("Growth by a factor of e in 16 min", ERR, 28, head="θ = 90°"), gap=0.8)
        self.show([p, p.line([0, 0], [-1.6, 1.6], DIM, 4)])
        t.at("our satellite has a", p.dots(a.real * m, a.imag * m, OKAY, .13), led[0])
        t.at("At the equilibrium at", p.dots(b * m, [0, 0], ERR, .13), led[1])

    def p_stab_5(self, t):
        self.steps(t, (("", callout("Oscillation with a constant amplitude", AMBER, 28, head="Single pair on the imaginary axis")), ("A rigid satellite without", eq(r"\mathbf A = \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix}: \quad \theta(t) = \theta_0 + \omega_0\,t", size=50, color=ERR, cap="Free rigid satellite: two eigenvalues at zero")), ("A real part of zero", callout("Re λ = 0 isn't sufficient for bounded motion", ERR, 28))), gap=0.55)

    def p_stab_6(self, t):
        tab = self._table(["Linear model", "Nonlinear system"], [["All real parts negative", "asymptotically stable, locally"], ["One real part positive", "unstable"]], align="ll", size=28, dy=1.05, width=12.6, colors={0: OKAY, 1: ERR}, at=(-6.3, 1.9))
        self.show([tab.head])
        t.at("If all eigenvalues of", tab.r[0])
        t.at("If one real part", tab.r[1])
        t.at("The theorem gives no", callout("No information about the size of the region", AMBER, 28)(12.8).move_to([0, -1.8, 0]))

    def p_stab_7(self, t):
        self.steps(t, (("", callout("Linear model doesn't decide", AMBER, 28, head="Real part exactly zero")), ("The neglected terms can", callout("Neglected terms stabilise or destabilise", CYAN, 28)), ("Without the damper this", callout("Satellite without the damper", CYAN, 28, head="Example")), ("In practice", callout("Small effects decide, for example propellant motion", ERR, 28, head="Practice"))), gap=0.42)

    def p_stab_8(self, t):
        self.steps(t, (("", eq(r"\operatorname{Re} \lambda_i < 0", size=58, color=OKAY)), ("The largest real part", callout("Largest real part: slowest decay", CYAN, 29)), ("For the nonlinear system", callout("Locally valid. Imaginary axis: separate analysis", AMBER, 29))), self.KEY, 0.65)

    # -- 5 discrete time ------------------------------------------------------------------------------------------------------
    def p_disc_1(self, t):
        self.steps(t, (("", callout("State only at the sampling times", CYAN, 28, head="Flight computer")), ("the next state is", eq(r"\mathbf x_{k+1} = \boldsymbol\Phi\,\mathbf x_k + \boldsymbol\Gamma\,\mathbf u_k", size=60, color=AMBER, cap="Discrete-time model")), ("The input is usually", callout("Constant between two samples", CYAN, 28, head="Input"))), gap=0.65)

    def p_disc_2(self, t):
        c = np.array([-3.7, -.3, 0])
        r = 1.7
        pts = lambda l, n: VGroup(*[Dot(c + r * np.array([(l ** k).real, (l ** k).imag, 0]), radius=.07, color=OKAY if abs(l) < 1 else ERR) for k in range(n)])      # noqa: E731
        led = self.ledger((.4, 6.75, -3.0, 2.3), eq(r"\mathbf x_k = \boldsymbol\Phi^k\,\mathbf x_0", size=50, cap="After k steps"), eq(r"z_k = \lambda^k\,z_0", size=50, cap="Each part"), eq(r"|\lambda_i| < 1", size=54, color=OKAY, cap="Stable: inside the unit circle"), gap=0.55)
        ax = VGroup(Line(c + LEFT * 2.6, c + RIGHT * 2.6, color=FAINT, stroke_width=2), Line(c + DOWN * 2.4, c + UP * 2.4, color=FAINT, stroke_width=2))
        self.show([ax, Circle(radius=r, color=DIM, stroke_width=4).move_to(c), led[0]])
        t.at("Each part of the", led[1])
        t.at("The system is stable", pts(.9 * np.exp(.45j), 22), led[2])
        t.at("which means that", pts(1.04 * np.exp(-.5j), 9))

    def p_disc_3(self, t):
        self.steps(t, (("", eq(r"\boldsymbol\Phi = e^{\mathbf A\,\Delta t}", size=60, color=AMBER, cap="Constant system")), ("An eigenvalue lambda in", eq(r"\lambda \;\longrightarrow\; e^{\lambda\,\Delta t}", size=58, cap="Eigenvalues")), ("The left half plane", callout("Left half plane → unit circle, stability unchanged", OKAY, 28, head="Exact conversion"))), gap=0.6)

    def p_disc_4(self, t):
        A = AP * [[1, 1], [1, 0]]
        m = abs(np.linalg.eigvals(np.eye(2) + 60 * A))[0]
        g = m ** (2 * np.pi / NM / 60)
        assert round(m, 4) == 1.0026 and round(g, 2) == 1.28 and np.allclose(abs(np.linalg.eigvals(expm(60 * A))), 1)
        x, X = np.array([1.0, 0]), []
        for _ in range(288):
            X.append(x[0]); x = x + 60 * A @ x
        k = np.arange(288)
        p = Plot(self.FIG, (0, 288), (-2.5, 2.5), "Time, min", "Pitch angle, °", [0, 96, 192, 288], [-2, -1, 0, 1, 2])
        led = self.ledger(self.TXT, eq(r"\boldsymbol\Phi \approx \mathbf I + \mathbf A\,\Delta t", size=46, color=AMBER, cap="Euler method"), eq(r"|\lambda| = 1.0026", size=46, color=ERR, cap="Step of one minute"), callout("+28 % per orbit", ERR, 28, head="Amplitude"), gap=0.6)
        self.show([p, p.line(k, np.cos(WN * 60 * k), OKAY, 3)])
        t.at("The Euler method uses", led[0])
        t.at("The eigenvalues then have", led[1])
        t.at("The simulated amplitude grows", p.line(k, X, ERR, 4), led[2])

    def p_disc_5(self, t):
        assert np.allclose([1 - 1.5, 1 - 2.25], [-.5, -1.25])
        out, axes = [], []
        for i, (h, c) in enumerate(((.1, OKAY), (.15, ERR))):
            y = (1 - 15 * h) ** np.arange(7)
            p = Plot((-6.2 + 6.6 * i, -.5 + 6.6 * i, -2.5, 1.5), (0, 6), (-4, 4), "Step number", "Speed error", [0, 2, 4, 6], [-4, -2, 0, 2, 4])
            axes.append(p)
            out.append(VGroup(p.line(range(7), y, c, 4), p.dots(range(7), y, c, .09), label(f"Δt = {h} s, λ = {1 - 15 * h:.2f}".rstrip("0").replace("-", "−"), c, 26).move_to([-3.35 + 6.6 * i, 2.45, 0])))
        self.show(axes)
        t.at("With a step of", out[0])
        t.at("With zero point one five", out[1])

    def p_disc_6(self, t):
        self.steps(t, (("", callout("System or numerical method", ERR, 28, head="Two causes of a divergence")), ("Repeat the calculation with", callout("Half the step: different behaviour means the method", AMBER, 28, head="Test")), ("The eigenvalues of the", callout("Eigenvalues of the discrete matrix, without a simulation", OKAY, 28, head="Alternative"))), gap=0.7)

    def p_disc_7(self, t):
        tab = self._table(["Matrix gives", "Stable if"], [["Derivative, continuous time", "Re λ < 0"], ["Next state, discrete time", "|λ| < 1"]], align="ll", size=31, dy=1.1, width=11.8, colors={0: CYAN, 1: AMBER}, at=(-5.9, 1.9))
        self.show([tab.head, tab.r[0]])
        t.at("In discrete time", tab.r[1])
        t.at("The same number can", callout("Check the type of the matrix first", ERR, 29)(11.8).move_to([0, -1.8, 0]))

    # -- 6 transfer functions -------------------------------------------------------------------------------------------------
    def p_tf_1(self, t):
        n = [node(s, w, 1.35, c, at=(x, .9, 0), size=28) for s, w, c, x in (("e^{st}", 2.8, CYAN, -4.6), ("Linear system", 3.8, AMBER, 0), ("G(s) e^{st}", 3.2, OKAY, 4.6))]
        n[0][1].become(MathTex(r"e^{st}", font_size=44, color=INK).move_to([-4.6, .9, 0]))
        n[2][1].become(MathTex(r"G(s)\,e^{st}", font_size=44, color=INK).move_to([4.6, .9, 0]))
        self.show([])
        t.at("If the input is", n[0], link(n[0], n[1]), n[1])
        t.at("the output of a", link(n[1], n[2]), n[2])
        t.at("This factor depends on", callout("Factor G(s): one input, one output", AMBER, 28, head="Transfer function")(12.9).move_to([0, -1.5, 0]))

    def p_tf_2(self, t):
        self.steps(t, (("", eq(r"G(s) = \mathbf C\,(s\,\mathbf I - \mathbf A)^{-1}\,\mathbf B + D", size=60, color=AMBER, cap="From the state space model")), ("It is equal to", eq(r"G(s) = \frac{Y(s)}{U(s)}", size=54, cap="Laplace transforms, zero initial state")), ("The initial state itself", callout("Initial state not contained", ERR, 28))), gap=0.55)

    def p_tf_3(self, t):
        self.steps(t, (("", eq(r"G(s) = \frac{b(s)}{a(s)}", size=56, cap="Ratio of two polynomials")), ("The roots of the denominator", callout("Roots of a(s): eigenvalues of A", AMBER, 28, head="Poles")), ("The roots of the numerator", callout("Roots of b(s): no output of the same form", CYAN, 28, head="Zeros"))), gap=0.6)

    def p_tf_4(self, t):
        self.steps(t, (("", eq(r"G_\theta(s) = \frac{1}{I_y s^2 + d\,s + k}", size=58, color=AMBER, cap="Torque to angle")), ("If the rate is", eq(r"G_\omega(s) = \frac{s}{I_y s^2 + d\,s + k}", size=58, color=CYAN, cap="Torque to rate")), ("This is a zero", callout("Zero at the origin", CYAN, 28))), gap=0.6)

    def p_tf_5(self, t):
        assert round(DEG(1e-6 / KG), 1) == 1.3
        self.steps(t, (("", eq(r"G(0) = D - \mathbf C\,\mathbf A^{-1}\,\mathbf B", size=58, color=AMBER, cap="Zero frequency gain, DC gain")), ("For the angle it", callout("1.3° per µN·m", OKAY, 28, head="Angle")), ("For the rate it", callout("0: constant angle in the new equilibrium", CYAN, 28, head="Rate"))), gap=0.6)

    def p_tf_6(self, t):
        g = lambda w: abs(KG / (JY * (1j * w) ** 2 + DAMP * 1j * w + KG))                          # noqa: E731
        assert round(g(NM), 1) == 3.3
        x = np.linspace(.02, 3, 300)
        p = Plot(self.FIG, (0, 3), (0, 4), "Frequency / orbital frequency", "Amplitude / static value", [0, 1, 2, 3], [0, 1, 2, 3, 4])
        led = self.ledger(self.TXT, eq(r"s = j\,\omega", size=50, color=AMBER, cap="Sine function"), callout("Close to the natural frequency", CYAN, 28, head="Orbital frequency"), callout("3.3 times the static value", ERR, 28, head="Effect"), gap=0.6)
        self.show([p, led[0], p.line(x, g(x * NM), CYAN, 5)])
        t.at("A disturbance torque that", p.line([1, 1], [0, 4], DIM, 3, dash=True), led[1])
        t.at("Its effect is", p.dots([1], [g(NM)], ERR, .14), led[2])

    def p_tf_7(self, t):
        self.steps(t, (("", callout("Fewer poles than states", AMBER, 28, head="Pole and zero cancel")), ("The missing motion still", callout("Still in the system, not visible in G(s)", ERR, 28, head="Missing motion")), ("The reason is a", callout("Lack of controllability or observability (7.3)", CYAN, 28, head="Reason"))), gap=0.7)

    def p_tf_8(self, t):
        A, B, C = np.zeros((2, 2)), np.array([[-1 / JY], [1 / .01]]), np.array([[1.0, 0]])
        s = np.array([.1, .2, .4])
        G = np.array([(C @ np.linalg.solve(v * np.eye(2) - A, B))[0, 0] for v in s])
        assert np.allclose(G * s, -1 / JY)
        self.steps(t, (("", eq(r"\mathbf x = \begin{bmatrix} \omega_{\mathrm{sat}} \\ \omega_{\mathrm{wheel}} \end{bmatrix}", size=46, cap="Satellite with one wheel: two states")), ("The transfer function from", eq(r"G(s) = -\frac{1}{I\,s}", size=54, color=AMBER, cap="Motor torque to satellite rate: one pole")), ("The motor can't change", callout("Total angular momentum: not visible", ERR, 28, head="Missing pole"))), gap=0.45)

    def p_tf_9(self, t):
        self.steps(t, (("", callout("All internal variables, several inputs and outputs", CYAN, 28, head="State space model")), ("A transfer function describes", callout("One path, frequency methods", CYAN, 28, head="Transfer function")), ("In software it is", callout("Eigenvalues of A, not the roots of a polynomial", OKAY, 28, head="Calculation of the poles"))), gap=0.7)

    def p_tf_10(self, t):
        self.steps(t, (("", eq(r"G(s) = \mathbf C\,(s\,\mathbf I - \mathbf A)^{-1}\,\mathbf B + D", size=54, color=AMBER)), ("The poles are eigenvalues", callout("Poles: eigenvalues of A. G(0): final values", CYAN, 29)), ("If fewer poles than", callout("Fewer poles than states: hidden part", ERR, 29))), self.KEY, 0.65)

    # -- 7 step response ------------------------------------------------------------------------------------------------------
    def _loop(self, box=None, end=100, top=1.4):
        return Plot(box or self.FIG, (0, end), (0, top), "Time, s", "Attitude, °", [v for v in range(0, end + 1, 20)], [0, .5, 1])

    def _curve(self, p, kd, c, w=5, zero=False, end=100):
        x, y = response(kd, zero)
        k = np.arange(0, end * 100 + 1, 25)
        return p.line(x[k], y[k], c, w)

    def p_step_1(self, t):
        p = self._loop()
        led = self.ledger(self.TXT, callout("Sudden change", AMBER, 28, head="Input"), callout("Recorded from the equilibrium", CYAN, 28, head="Output"), callout("Reached if the system is stable", OKAY, 28, head="Final value"), gap=0.5)
        self.show([p])
        t.at("The input changes suddenly", p.line([0, 0, 100], [0, 1, 1], AMBER, 4), led[0])
        t.at("the output is recorded", self._curve(p, 3.5, CYAN), led[1])
        t.at("For a stable system", led[2])

    def p_step_2(self, t):
        p = self._loop()
        x, y = response(3.5)
        a, b = x[np.argmax(y >= .1)], x[np.argmax(y >= .9)]
        _, o, s = characteristic(x, y)
        led = self.ledger(self.TXT, callout("10 % to 90 %", CYAN, 28, head="Rise time"), callout("Peak above the final value, %", ERR, 28, head="Overshoot"), callout("Remains within ± 2 %", OKAY, 28, head="Settling time"), gap=0.6)
        self.show([p, self._curve(p, 3.5, INK, 4), p.line([0, 100], [1, 1], DIM, 2, dash=True)])
        t.at("The rise time is", p.line([a, a], [0, .1], CYAN, 4), p.line([b, b], [0, .9], CYAN, 4), p.line([a, b], [.05, .05], CYAN, 6), led[0])
        t.at("The overshoot is", p.line([x[y.argmax()]] * 2, [1, 1 + o / 100], ERR, 6), led[1])
        t.at("The settling time is", p.line([s, s], [0, 1.02], OKAY, 4), p.line([0, 100], [1.02, 1.02], OKAY, 2), p.line([0, 100], [.98, .98], OKAY, 2), led[2])

    def p_step_3(self, t):
        r, o, s = characteristic(*response(3.5))
        assert round(r) == 16 and round(o) == 13 and round(s) == 55, (r, o, s)
        p = self._loop()
        led = self.ledger(self.TXT, callout("16 s", CYAN, 28, head="Rise time"), callout("13 %", ERR, 28, head="Overshoot"), callout("55 s", OKAY, 28, head="Settling time"), gap=0.6)
        self.show([p, p.line([0, 0, 100], [0, 1, 1], AMBER, 3)])
        t.at("The command is a", self._curve(p, 3.5, CYAN))
        t.at("The rise time is", led[0])
        t.at("the overshoot thirteen percent", led[1])
        t.at("and the settling time", led[2])

    def p_step_4(self, t):
        self.steps(t, (("", callout("Values independent of the size of the step", CYAN, 28, head="Linear system")), ("If a step of", callout("Step of 1° and of 10°: compare the overshoot", AMBER, 28, head="Test")), ("the system isn't linear", callout("Frequent reason: saturated actuator", ERR, 28, head="Different result"))), gap=0.7)

    def p_step_5(self, t):
        a, b = characteristic(*response(3.5)), characteristic(*response(3.29))
        assert round(b[2]) == 75 and round(1 - 3.29 / 3.5, 2) == .06 and abs(a[0] - b[0]) < 1 and b[1] - a[1] < 3.1, (a, b)
        p = Plot(self.FIG, (30, 100), (.92, 1.08), "Time, s", "Attitude, °", [40, 60, 80, 100], [.94, .98, 1.02, 1.06])
        led = self.ledger(self.TXT, callout("Damping gain − 6 %", CYAN, 28, head="Change"), callout("Almost the same", CYAN, 28, head="Rise, overshoot"), callout("55 s → 75 s", ERR, 28, head="Settling time"), gap=0.6)
        self.show([p, p.line([30, 100], [1.02] * 2, OKAY, 2), p.line([30, 100], [.98] * 2, OKAY, 2)])

        def c(kd, col):
            x, y = response(kd)
            k = np.arange(3000, 10001, 20)
            k = k[y[k] < 1.08]
            return p.line(x[k], y[k], col, 4)
        t.at("We reduce the damping", c(3.5, CYAN), led[0])
        t.at("The rise time and", c(3.29, AMBER), led[1])
        t.at("but the settling time", p.dots([a[2], b[2]], [1.02, .98], ERR, .12), led[2])

    def p_step_6(self, t):
        x, y = response(3.5)
        k = x <= 36
        assert abs(characteristic(x[k], y[k], y[k][-1])[1]) < .01
        p = self._loop()
        led = self.ledger(self.TXT, callout("Last sample used as the final value", AMBER, 28, head="End after 36 s"), callout("0 %", ERR, 28, head="Reported overshoot"), callout("G(0) or a long simulation", OKAY, 28, head="Correct final value"), gap=0.5)
        self.show([p, p.line(x[k][::25], y[k][::25], CYAN, 5)])
        t.at("If the simulation ends", p.line([36, 36], [0, 1.4], AMBER, 3, dash=True), led[0])
        t.at("This sample is the", p.dots([36], [y[3600]], ERR, .13), led[1])
        t.at("Calculate the final value", led[2])

    def p_step_7(self, t):
        x, y = response(3.5)
        g = np.random.default_rng(71)
        k = np.arange(0, 10001, 50)
        z = y[k] + g.normal(size=k.size) * .012
        p = self._loop()
        led = self.ledger(self.TXT, callout("One sample outside: longer time", ERR, 28, head="Settling time"), callout("Always too large", ERR, 28, head="Peak"), callout("Filter, sampling rate, size of the step", OKAY, 28, head="Requirement"), gap=0.5)
        self.show([p, p.dots(x[k], np.maximum(z, 0), CYAN, .035)])
        t.at("A single noisy sample", p.line([0, 100], [1.02, 1.02], OKAY, 2), p.line([0, 100], [.98, .98], OKAY, 2), led[0])
        t.at("the largest sample is", led[1])
        t.at("The requirement should therefore", led[2])

    def p_step_8(self, t):
        self.steps(t, (("", callout("Rise time, overshoot, settling time", CYAN, 29)), ("They need a correct", callout("Correct final value required", ERR, 29)), ("The settling time isn't", callout("Settling time can jump: clear margin", AMBER, 29))), self.KEY, 0.7)

    # -- 8 second-order systems -----------------------------------------------------------------------------------------------
    def p_second_1(self, t):
        self.steps(t, (("", eq(r"G(s) = \frac{\omega_n^2}{s^2 + 2\,\zeta\,\omega_n\,s + \omega_n^2}", size=58, color=AMBER, cap="Standard form, final value 1")), ("The natural frequency omega", callout("Speed of the response", CYAN, 28, head="Natural frequency")), ("the damping ratio zeta", callout("Shape of the response", CYAN, 28, head="Damping ratio ζ"))), gap=0.6)

    def p_second_2(self, t):
        z, c, r = .5, np.array([-2.7, -.2, 0]), 2.2
        q = c + r * np.array([-z, np.sqrt(1 - z * z), 0])
        ax = VGroup(Line(c + LEFT * 3.0, c + RIGHT * 1.3, color=FAINT, stroke_width=3), Line(c + DOWN * 2.5, c + UP * 2.5, color=FAINT, stroke_width=3), label("Re", DIM, 22).move_to(c + np.array([1.6, 0, 0])), label("Im", DIM, 22).move_to(c + np.array([.4, 2.4, 0])))
        led = self.ledger((.6, 6.75, -3.0, 2.3), eq(r"|\lambda| = \omega_n", size=50, color=CYAN, cap="Distance from the origin"), eq(r"\operatorname{Re} \lambda = -\zeta\,\omega_n", size=50, color=AMBER, cap="Real part"), eq(r"\zeta = \frac{-\operatorname{Re} \lambda}{|\lambda|}", size=50, color=OKAY, cap="Damping ratio"), gap=0.5)
        self.show([ax, Dot(q, radius=.13, color=INK), Dot([q[0], 2 * c[1] - q[1], 0], radius=.13, color=INK), Line(c, q, color=CYAN, stroke_width=5), led[0]])
        t.at("The real part is", Line([c[0], q[1], 0], q, color=AMBER, stroke_width=5), led[1])
        t.at("Zeta is therefore the", led[2])

    def p_second_3(self, t):
        x = np.linspace(0, 20, 401)
        p = Plot(self.FIG, (0, 20), (0, 2), "Time × natural frequency", "Output", [0, 5, 10, 15, 20], [0, 1, 2])
        led = self.ledger(self.TXT, callout("Long oscillation", ERR, 28, head="ζ = 0.1"), callout("Critically damped", OKAY, 28, head="ζ = 1"), callout("Both poles real, slower", CYAN, 28, head="ζ = 2"), gap=0.6)
        self.show([p])
        c = lambda z, col, w=5: p.line(x, step(TransferFunction([1], [1, 2 * z, 1]), T=x)[1], col, w)      # noqa: E731
        t.at("For small values the", c(.1, ERR), c(.4, AMBER, 4), led[0])
        t.at("With a damping ratio", c(1, OKAY), led[1])
        t.at("Above one", c(2, CYAN), led[2])

    def p_second_4(self, t):
        x = np.linspace(0, 12, 401)
        p = Plot(self.FIG, (0, 12), (0, 1.6), "Time, s", "Output", [0, 3, 6, 9, 12], [0, 1])
        c = lambda w, col: p.line(x, step(TransferFunction([w * w], [1, .8 * w, w * w]), T=x)[1], col, 5)      # noqa: E731
        led = self.ledger(self.TXT, callout("Same ζ, same peak", OKAY, 28, head="Overshoot"), callout("Stretches the time axis", CYAN, 28, head="Natural frequency"), callout("Formula of the overshoot", AMBER, 28, head="Your own work"), gap=0.6)
        self.show([p, c(1, CYAN), led[0]])
        t.at("The natural frequency stretches", c(2, AMBER), led[1])
        t.at("You derive the formula", led[2])

    @staticmethod
    @lru_cache
    def _ratio():
        z, x = np.linspace(.05, .9, 86), np.linspace(0, 100, 20001)
        return z, np.array([characteristic(x, step(TransferFunction([1], [1, 2 * v, 1]), T=x)[1])[2] * v / 4 for v in z])

    def p_second_5(self, t):
        z, r = self._ratio()
        assert .695 < r.min() < .71 and 1.07 < r.max() < 1.085, (r.min(), r.max())
        p = Plot(self.FIG, (0, 1), (0, 1.4), "Damping ratio ζ", "Exact settling time / estimate", [0, .25, .5, .75, 1], [0, .5, 1])
        led = self.ledger(self.TXT, eq(r"T_s \approx \frac{4}{\zeta\,\omega_n}", size=50, color=AMBER, cap="Estimate"), callout("Decay of the envelope", CYAN, 28, head="Basis"), callout("70 % to 108 % of the estimate", OKAY, 28, head="Exact value"), gap=0.5)
        self.show([p, led[0]])
        t.at("This estimate uses only", p.line([0, 1], [1, 1], AMBER, 4), led[1])
        t.at("We compare it with", p.line(z, r, OKAY, 5))
        t.at("The exact value lies", led[2])

    def p_second_6(self, t):
        s = 4 / (ZETA * WN)
        assert round(s / 1000) == 24 and 6.5 < s / 3600 < 6.8 and 4.1 < s * NM / 2 / np.pi < 4.3
        x = np.linspace(0, 8, 401)
        y = step(TransferFunction([WN ** 2], [1, 2 * ZETA * WN, WN ** 2]), T=x * 3600)[1]
        p = Plot(self.FIG, (0, 8), (0, 2), "Time, h", "Pitch angle / final value", [0, 2, 4, 6, 8], [0, 1, 2])
        led = self.ledger(self.TXT, callout("24 000 s, 4 orbits", ERR, 28, head="Settling time"), callout("Meets a motion that hasn't decayed", AMBER, 28, head="Disturbance in every orbit"), callout("Slow", ERR, 28, head="Passive damping"), gap=0.5)
        self.show([p, p.line(x, y, CYAN, 5)])
        t.at("This is almost seven", p.line([s / 3600] * 2, [0, 2], ERR, 3, dash=True), led[0])
        t.at("A disturbance that returns", led[1])
        t.at("Passive damping alone", led[2])

    def p_second_7(self, t):
        q = np.roots(LOOP(3.5))
        a = max(q.real)
        assert round(a, 2) == -.06 and round(min(q.real) / a) == 9, q
        p = Plot((-6.6, .6, -2.6, 2.2), (-.6, .1), (-.25, .25), "Re λ, 1/s", "Im λ, 1/s", [-.6, -.4, -.2, 0], [-.2, 0, .2])
        led = self.ledger((1.5, 6.75, -3.0, 2.3), callout("Closest to the imaginary axis", CYAN, 28, head="Dominant poles"), callout("Re λ = −0.06 1/s", OKAY, 28, head="Dominant pair"), callout("9 times further to the left", AMBER, 28, head="Third pole"), gap=0.6)
        self.show([p, p.line([0, 0], [-.25, .25], DIM, 4), led[0]])
        k = abs(q.imag) > 0
        t.at("In our attitude control", p.dots(q[k].real, q[k].imag, OKAY, .13), led[1])
        t.at("The third pole lies", p.dots(q[~k].real, [0], AMBER, .13), led[2])

    def p_second_8(self, t):
        a, b = characteristic(*response(3.5))[1], characteristic(*response(3.5, True))[1]
        assert round(a) == 13 and round(b) == 33, (a, b)
        p = self._loop()
        led = self.ledger(self.TXT, callout("13 %", OKAY, 28, head="Damping on the rate"), callout("33 %, one more zero", ERR, 28, head="Damping on the error"), callout("Formula not valid", AMBER, 28, head="Same poles"), gap=0.6)
        self.show([p, self._curve(p, 3.5, OKAY), led[0]])
        t.at("This adds a zero", self._curve(p, 3.5, ERR, zero=True), led[1])
        t.at("although all poles are", led[2])

    def p_second_9(self, t):
        self.steps(t, (("", callout("ζ: overshoot. ζ ωₙ: decay", CYAN, 29)), ("Use these relations for", callout("First design with the second-order relations", OKAY, 29)), ("Then measure the characteristic", callout("Measure the complete system: poles, zeros, limits", AMBER, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", eq(r"\delta\dot{\mathbf x} = \mathbf A\,\delta\mathbf x + \mathbf B\,\delta\mathbf u", size=52, color=AMBER, cap="Linear model at an equilibrium")), ("They can be calculated", callout("On paper or with finite differences, balanced step", CYAN, 28, head="Derivatives")), ("The valid range must", callout("Test with the nonlinear model", ERR, 28, head="Valid range"))), gap=0.6)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Eigenvalues", CYAN, 28, head="Stability")), ("In continuous time", eq(r"\operatorname{Re} \lambda_i < 0 \qquad |\lambda_i| < 1", size=56, color=AMBER, cap="Continuous time, discrete time")), ("For the nonlinear system", callout("Locally valid", ERR, 28, head="Nonlinear system"))), gap=0.6)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("One input, one output. Poles: eigenvalues of A", CYAN, 28, head="Transfer function")), ("The step response is", callout("Rise time, overshoot, settling time", CYAN, 28, head="Step response")), ("Second-order systems give", callout("First estimate; zeros and more poles change it", AMBER, 28, head="Second-order system"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Cart with an inverted pendulum, analytical and numerical", CYAN, 28, head="Lesson")), ("The next lecture closes", callout("Closed loop", OKAY, 28, head="Lecture 7.2")), ("It treats the PID", callout("PID controller, stability margins, flight computer", AMBER, 28))), gap=0.7)
