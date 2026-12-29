"""m05.L1 Random vectors and least squares: the pictures (script: L1_least_squares.script.md).

Not shown, because they are exercises of the course: the variance of a linear combination, the best combination of two measurements, the
map from normal random numbers to N(m, P), a numerical Cholesky factor, the variance of a fitted slope and of an average, the
condition number of H'H for a given one of H, and the triangular system of the QR solution with its covariance."""

from fractions import Fraction

from manim import Ellipse

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
T = np.arange(-20, 61, 10.0)                                                       # deg C
S = 0.05                                                                           # deg/h
Y = np.array([0.86, 0.98, 1.19, 1.37, 1.56, 1.66, 1.77, 1.91, 2.14])               # deg/h, own example
Y2 = np.array([1.05, 1.03, 1.14, 1.26, 1.43, 1.55, 1.72, 1.96, 2.33])              # second gyro with a quadratic term
H1, H2 = np.c_[np.ones(9), T], np.c_[np.ones(9), T, T ** 2]


def fit(H, y, s=S):
    """Weighted least squares: estimate, covariance, normalised residuals."""
    s = np.ones(len(y)) * s
    x, *_ = np.linalg.lstsq(H / s[:, None], y / s, rcond=None)
    return x, np.linalg.inv((H / s[:, None]).T @ (H / s[:, None])), (y - H @ x) / s


X, P, R = fit(H1, Y)
X2, _, Q2 = fit(H1, Y2)
X3, _, Q3 = fit(H2, Y2)
assert round(X[0], 2) == 1.18 and round(X[1], 4) == 0.0156 and round(np.abs(R).max(), 1) == 1.3 and round(R.min(), 1) == -1.0
assert round(R @ R, 1) == 4.9 and round(Q2 @ Q2) == 43 and round(Q3 @ Q3, 1) == 4.2


def band(t):
    h = np.array([1, t])
    return np.sqrt(h @ P @ h)


def tags(t0, dt, n=11, a=12.0, b=0.002):
    """Line through n samples with time tags t0 + i dt, one operation after the other in double precision.

    Returns the determinant of the normal equations, its exact value, their slope and the slope with orthogonal columns."""
    t = [t0 + dt * i for i in range(n)]
    y = [a + b * dt * i for i in range(n)]
    s1 = s2 = sy = sty = 0.0
    for u, v in zip(t, y):
        s1, s2, sy, sty = s1 + u, s2 + u * u, sy + v, sty + u * v
    det = n * s2 - s1 * s1
    e = [Fraction(u) for u in t]
    q, v = [n ** -0.5] * n, t[:]
    for _ in range(2):
        c = sum(x * w for x, w in zip(q, v))
        v = [w - c * x for w, x in zip(v, q)]
    return det, int(n * sum(x * x for x in e) - sum(e) ** 2), (n * sty - s1 * sy) / det if det else None, sum(x * w for x, w in zip(v, y)) / sum(w * w for w in v)


SITES = np.array([[0, 0], [10, 0], [3, 8.0]])
LINE = np.array([[0, 0], [10, 0], [5, 1.0]])


def gauss(sites, d, x, n=8):
    """Position from distances (km): the estimates of all iterations."""
    out = [np.array(x, float)]
    for _ in range(n):
        e = out[-1] - sites
        r = np.linalg.norm(e, axis=1)
        out.append(out[-1] + np.linalg.lstsq(e / r[:, None], d - r, rcond=None)[0])
    return np.array(out)


RANGES = np.array([7.3, 5.6, 5.1])
WAY = gauss(SITES, RANGES, (2, 1))
STEP = np.linalg.norm(np.diff(WAY, axis=0), axis=1) * 1e3                          # m
assert round(STEP[0], -2) == 4100 and round(STEP[1], -2) == 1100 and round(STEP[2]) == 34 and round(STEP[3], 2) == 0.35
assert 4.9 < np.linalg.norm(WAY[-1] - WAY[0]) < 5.2
D2 = np.array([7.21, 5.66, 3.16])
GOOD, BAD = gauss(LINE, D2, (5, 2)), gauss(LINE, D2, (5, -3))
RG, RB = [np.abs(D2 - np.linalg.norm(w[-1] - LINE, axis=1)) * 1e3 for w in (GOOD, BAD)]
assert RG.max() < 5 and 200 < RB.min() and RB.max() < 1200 and 6.6 < np.linalg.norm(GOOD[-1] - BAD[-1]) < 7
assert (round(RB.min(), -2), round(RB.max(), -2)) == (600, 800)


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    def _plot(self, hi=60, y1=2.6):
        x = [-20, 0, 20, 40, 60, 80]
        return Plot(self.FIG, (-30, hi + 10), (0.6, y1), "Temperature, °C", "Bias, deg/h", [v for v in x if v <= hi], [1, 1.5, 2, 2.5])

    def _ellipse(self, C, k, c, color=AMBER):
        """One-sigma ellipse of a 2 x 2 covariance, scale k."""
        w, V = np.linalg.eigh(C)
        return Ellipse(width=2 * k * np.sqrt(w[1]), height=2 * k * np.sqrt(w[0]), color=color, stroke_width=5, fill_color=color, fill_opacity=.12).rotate(np.arctan2(V[1, 1], V[0, 1])).move_to([*c, 0])

    def _sites(self, sites, k, o):
        q = lambda p: np.array([o[0] + k * p[0], o[1] + k * p[1], 0])                              # noqa: E731
        return q, VGroup(*[Rectangle(width=.26, height=.26, stroke_width=0, fill_color=CYAN, fill_opacity=1).move_to(q(s)) for s in sites])

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 5   Estimation: least squares and the Kalman filter   |   Lecture 1", CYAN, 24), para("Random vectors and least squares", 12.5, 44, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.0, 1.2, c, at=(x, -.9, 0), size=25) for s, c, x in (("Measurements with errors", CYAN, -5.0), ("Least squares", AMBER, -.6))]
        o = [node(s, 3.4, 1.0, OKAY, at=(4.6, y, 0), size=25) for s, y in (("Estimated value", -.2), ("Uncertainty", -1.6))]
        self.show([head])
        t.at("Every sensor on a", b[0])
        t.at("both are calculated from", link(b[0], b[1]), b[1])
        t.at("The result has two", o[0], link(b[1], o[0]))
        t.at("and its uncertainty", o[1], link(b[1], o[1]))

    def p_open_2(self, t):
        self.steps(t, (("", label("Use of the uncertainty", CYAN, 28, weight="BOLD")), ("A calibration constant without", callout("Calibration constants in the error budget", AMBER, 28)), ("A state vector without", callout("State vectors for the avoidance of collisions", ERR, 28)), ("The covariance also shows", callout("Planning of tests before the measurement", OKAY, 28)), ("it is the input", callout("Input of the Kalman filter", CYAN, 28))), gap=0.45)

    def p_open_3(self, t):
        p = self._plot()
        led = self.ledger(self.TXT, callout("9 temperatures, −20 °C to +60 °C", CYAN, 27, head="Thermal chamber"), callout("0.05 deg/h", AMBER, 29, head="Standard deviation"), callout("Bias at 0 °C, temperature coefficient", OKAY, 27, head="Unknowns"), gap=0.6)
        self.show([p])
        t.at("the bias is measured", p.dots(T, Y, AMBER, .08), led[0])
        t.at("Each measurement has", VGroup(*[Line(p.at(a, b - S), p.at(a, b + S), color=AMBER, stroke_width=3) for a, b in zip(T, Y)]), led[1])
        t.at("We look for a", led[2])

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumed", CYAN, 27, weight="BOLD"), bullet("Linear algebra"), bullet("Elementary statistics"), bullet("Constant unknowns"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Your tasks in the lesson", CYAN, 27, weight="BOLD"), bullet("Correlated samples"), bullet("Orthogonal decomposition"), bullet("Covariance from it"))
        self.show([a[0], a[1], a[2]])
        t.at("The quantities to be", a[3])
        t.at("The generation of", b[0], b[1])
        t.at("the solution with the", b[2])
        t.at("its covariance are", b[3])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("The first three introduce", "the covariance and", "its transformation", "Then we derive", "its covariance", "Section six treats", "the validation with", "the extension to"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("formulate a linear", bullet("Formulate a linear measurement model", size=28)), ("interpret and transform", bullet("Interpret and transform a covariance matrix", size=28)), ("derive the weighted", bullet("Derive the weighted least squares estimate and its covariance", size=28)), ("select a numerically", bullet("Select a numerically stable solution", size=28)), ("detect a wrong", bullet("Detect a wrong model from the residuals", size=28)), ("extend the method", bullet("Extend the method to nonlinear measurements", size=28))), self.WIDE, 0.36)

    # -- 1 measurements -------------------------------------------------------------------------------------------------------
    def _errors(self, all_=False):
        y = -.2
        a = Line([-6.2, y, 0], [6.2, y, 0], color=DIM, stroke_width=3)
        pts = {"true": (-4.0, OKAY, "true value"), "est": (-1.0, AMBER, "estimated value"), "meas": (4.2, CYAN, "measured value")}
        out = {k: VGroup(Dot([x, y, 0], radius=.12, color=c), label(s, c, 25).move_to([x, y - .5, 0])) for k, (x, c, s) in pts.items()}
        out["axis"] = a
        out["err"] = VGroup(arrow2([-4.0, 1.75, 0], [4.2, 1.75, 0], ERR, 5), *[Line([x, y, 0], [x, 1.95, 0], color=FAINT, stroke_width=2) for x in (-4.0, 4.2)], label("measurement error, unknown", ERR, 25).move_to([.1, 2.15, 0]))
        out["res"] = VGroup(arrow2([-1.0, .75, 0], [4.2, .75, 0], AMBER, 5), Line([-1.0, y, 0], [-1.0, .95, 0], color=FAINT, stroke_width=2), label("residual, known", AMBER, 25).move_to([1.6, 1.12, 0]))
        return out

    def p_meas_1(self, t):
        g = self._errors()
        self.show([g["axis"]])
        t.at("The true value is", g["true"])
        t.at("The measured value is", g["meas"], g["err"])
        t.at("The estimated value is", g["est"])
        t.at("The measurement error is", callout("The measurement error is as unknown as the true value", ERR, 27)(12.2).move_to([0, -2.2, 0]))

    def p_meas_2(self, t):
        g = self._errors()
        self.show([g["axis"], g["true"], g["meas"], g["err"], g["est"]])
        t.at("minus the estimated value", g["res"])
        n = [callout(s, c, 26, head=h)(5.9).move_to([x, -2.2, 0]) for s, c, h, x in (("Quality of the model for the data", AMBER, "Residuals show", -3.2), ("Distance to the truth", ERR, "Residuals don't show", 3.2))]
        t.at("The residuals show how", n[0])
        t.at("They don't directly show", n[1])

    def p_meas_3(self, t):
        x = np.linspace(0, 10, 81)
        w = np.random.default_rng(3).normal(0, .35, 81)
        p = Plot(self.FIG, (0, 10), (-2, 5), "Time", "Error, principle", [], [])
        led = self.ledger(self.TXT, callout("Random scatter", CYAN, 27, head="Noise"), callout("Constant offset", AMBER, 27, head="Bias"), callout("Slow, unpredictable", ERR, 27, head="Drift"), callout("Reduces only the noise", OKAY, 27, head="Least squares"), gap=0.35)
        self.show([p, Line(p.at(0, 0), p.at(10, 0), color=DIM, stroke_width=3)])
        t.at("Noise is the", p.line(x, w, CYAN, 3), led[0])
        t.at("A bias is", p.line(x, 1.7 + w * 0, AMBER, 4), led[1])
        t.at("A drift is", p.line(x, 1.7 + .9 * np.sin(.33 * x) + .013 * x ** 2.1, ERR, 4), led[2])
        t.at("Least squares reduces", led[3])

    def p_meas_4(self, t):
        q = MathTex(r"\mathbf y", "=", r"\mathbf H", r"\,\mathbf x", "+", r"\mathbf v", font_size=84).move_to([0, 1.3, 0])
        n = [callout(s, c, 24, head=h)(3.0).move_to([x, -1.3, 0]) for s, c, h, x in (("m elements", CYAN, "Measurements", -4.95), ("m × n, known", AMBER, "Model", -1.65), ("n elements", OKAY, "Unknowns", 1.65), ("mean 0, covariance R", ERR, "Noise", 4.95))]
        self.show([q])
        t.at("all measurements are", q[0].animate.set_color(CYAN), n[0])
        t.at("It is the matrix", q[2].animate.set_color(AMBER), n[1])
        t.at("the vector of the", q[3].animate.set_color(OKAY), n[2])
        t.at("plus the noise vector", q[5].animate.set_color(ERR), n[3])
        t.at("The noise has a", MathTex(r"E[\mathbf v] = \mathbf 0, \qquad E[\mathbf v\,\mathbf v^T] = \mathbf R", font_size=44, color=ERR).move_to([0, -2.75, 0]))

    def p_meas_5(self, t):
        a = matrix([["0.86"], ["0.98"], [r"\vdots"], ["2.14"]], size=38, dy=.62)
        b = matrix([["1", "-20"], ["1", "-10"], [r"\vdots", r"\vdots"], ["1", "60"]], size=38, dy=.62, dx=1.0)
        c = matrix([["x_1"], ["x_2"]], size=40, dy=.7)
        d = MathTex(r"+\ \mathbf v", font_size=46, color=INK)
        g = VGroup(a, MathTex("=", font_size=46), b, c, d).arrange(RIGHT, buff=.35).move_to([-2.6, .5, 0])
        led = self.ledger(self.TX, callout("Bias at 0 °C, deg/h", OKAY, 26, head="x₁"), callout("Coefficient, deg/h per °C", OKAY, 26, head="x₂"), callout(MathTex(r"\mathbf R = (0.05)^2\ \mathbf I_9", font_size=42, color=INK), ERR, head="Noise"), gap=0.55)
        self.show([VGroup(a, g[1]), label("deg/h", DIM, 22).next_to(a, DOWN, buff=.25)])
        t.at("Every row of H", b, label("temperature in °C", DIM, 22).next_to(b, DOWN, buff=.25))
        t.at("The vector x contains", c, d, led[0])
        t.at("the temperature coefficient", led[1])
        t.at("The noise matrix R", led[2])

    def p_meas_6(self, t):
        self.steps(t, (("", callout("Linear in the unknowns, not in the temperature", CYAN, 28, head="Meaning of linear")), ("A model with the", eq(r"y = x_1 + x_2\,T + x_3\,T^2", size=54, color=AMBER, cap="Still a linear problem")), ("It has a third", eq(r"\text{row of } \mathbf H:\ \ [\,1\ \ \ T\ \ \ T^2\,]", size=42)), ("This covers polynomials", callout("Polynomials, scale factors, misalignments", OKAY, 28, head="Applications"))), gap=0.5)

    def p_meas_7(self, t):
        self.steps(t, (("", eq(r"\mathbf y = \mathbf H\,\mathbf x + \mathbf v", size=68, color=AMBER)), ("with zero-mean noise", eq(r"E[\mathbf v] = \mathbf 0, \quad E[\mathbf v\,\mathbf v^T] = \mathbf R", size=46)), ("The residual is known", callout("Residual: known. Measurement error: unknown", ERR, 29))), self.KEY, 0.7)

    # -- 2 covariance ---------------------------------------------------------------------------------------------------------
    def p_cov_1(self, t):
        self.steps(t, (("", eq(r"\mathbf m = E[\mathbf x]", size=54, cap="Mean")), ("Its covariance matrix is", eq(r"\mathbf P = E\big[(\mathbf x - \mathbf m)(\mathbf x - \mathbf m)^T\big]", size=58, color=AMBER, cap="Covariance")), ("The matrix is symmetric", callout("Symmetric, positive semi-definite", CYAN, 29, head="Properties"))), gap=0.7)

    def p_cov_2(self, t):
        g = matrix([[r"\sigma_1^2", r"\rho\,\sigma_1\sigma_2"], [r"\rho\,\sigma_1\sigma_2", r"\sigma_2^2"]], size=50, name=r"\mathbf P", dx=2.2, dy=1.2).move_to([-3.2, .2, 0])
        led = self.ledger(self.TX, callout("Squares of the standard deviations", CYAN, 27, head="Diagonal"), callout("Covariances", AMBER, 27, head="Outside the diagonal"), callout("−1 to +1; 0: not correlated", OKAY, 27, head="Correlation coefficient ρ"), gap=0.6)
        c = g.g
        self.show([g])
        t.at("the squares of the standard", c.e[0][0].animate.set_color(CYAN), c.e[1][1].animate.set_color(CYAN), led[0])
        t.at("The elements outside", c.e[0][1].animate.set_color(AMBER), c.e[1][0].animate.set_color(AMBER), led[1])
        t.at("This coefficient is", led[2])

    def p_cov_3(self, t):
        g = Table(["", "Position", "Velocity"], [["Position", r"$\mathrm{m^2}$", r"$\mathrm{m^2/s}$"], ["Velocity", r"$\mathrm{m^2/s}$", r"$\mathrm{m^2/s^2}$"]], align="lcc", size=30, dy=1.05, width=10.4, colors={0: INK, 1: INK}).move_to([0, 1.0, 0])
        self.show([g])
        t.at("A conversion from kilometres", callout("km to m: position block × 1 000 000", ERR, 28)(12.2).move_to([0, -1.35, 0]))
        t.at("An interface must therefore", callout("State the units and the order of the elements", OKAY, 28)(12.2).move_to([0, -2.5, 0]))

    def p_cov_4(self, t):
        C = np.array([[4, .8 * 2 * 1.2], [.8 * 2 * 1.2, 1.44]])
        w, V = np.linalg.eigh(C)
        o, k = np.array([-3.1, -.2]), 1.15
        z = np.random.default_rng(5).multivariate_normal([0, 0], C, 260, method="eigh")
        z = z[(np.abs(z[:, 0]) < 3) & (np.abs(z[:, 1]) < 2.2)]
        a = [np.append(o, 0) + k * np.sqrt(w[i]) * np.append(V[:, i] * np.sign(V[0, i]), 0) for i in (1, 0)]
        c = np.append(o, 0)
        led = self.ledger(self.TX, callout("Mean and covariance", CYAN, 27, head="Normal distribution"), callout("Directions of the axes", AMBER, 27, head="Eigenvectors"), callout("Square roots: standard deviations along the axes", OKAY, 27, head="Eigenvalues"), gap=0.55)
        self.show([Line([-6.7, o[1], 0], [.5, o[1], 0], color=FAINT, stroke_width=2), Line([o[0], -3.1, 0], [o[0], 2.6, 0], color=FAINT, stroke_width=2), VGroup(*[Dot(c + k * np.append(q, 0), radius=.035, color=GREYN) for q in z]), led[0]])
        t.at("we draw the covariance", self._ellipse(C, k, o), label("ρ = 0.8, one sigma", AMBER, 23).move_to([-5.2, 2.2, 0]))
        t.at("The eigenvectors give", *[arrow2(c, q, INK, 5) for q in a], led[1])
        t.at("the square roots of", led[2])

    def p_cov_5(self, t):
        from scipy.stats import chi2
        q = [[f"{100 * chi2.cdf(s * s, n):.1f} %" for s in (1, 2, 3)] for n in (1, 3)]
        assert q[0][0] == "68.3 %" and q[1][0] == "19.9 %"
        tab = self._table(["Dimensions", "1 σ", "3 σ"], [["1", q[0][0], q[0][2]], ["3", q[1][0], q[1][2]]], align="lrr", size=32, dy=1.1, width=11.0, colors={0: CYAN, 1: AMBER}, at=(-5.5, 2.0))
        self.show([tab.head])
        t.at("In one dimension", tab.r[0])
        t.at("In three dimensions", tab.r[1])
        t.at("A requirement for", callout("State the number of dimensions and the probability", ERR, 29, head="Requirement")(12.2).move_to([0, -2.25, 0]))

    def p_cov_6(self, t):
        self.steps(t, (("", eq(r"\bar{\mathbf x} = \frac1N \sum_i \mathbf x_i", size=46, cap="Sample mean")), ("the sample covariance", eq(r"\hat{\mathbf P} = \frac{1}{N-1} \sum_i (\mathbf x_i - \bar{\mathbf x})(\mathbf x_i - \bar{\mathbf x})^T", size=46, color=AMBER, cap="Sample covariance")), ("With few samples", callout("The result is itself uncertain: include this in the comparison", ERR, 27, head="Few samples"))), gap=0.55)

    def p_cov_7(self, t):
        self.steps(t, (("", callout("Variances on the diagonal, correlations outside", CYAN, 29, head="Covariance matrix")), ("Its eigenvectors and", callout("Eigenvectors and eigenvalues", AMBER, 29, head="Error ellipsoid")), ("State the units", callout("Units, order of the elements, number of dimensions", ERR, 29, head="Interface"))), self.KEY, 0.55)

    # -- 3 linear transformations ---------------------------------------------------------------------------------------------
    def p_map_1(self, t):
        self.steps(t, (("", label("Use of estimated quantities", CYAN, 28, weight="BOLD")), ("A position is rotated", bullet("Rotation into another frame", size=28)), ("a bias is converted", bullet("Conversion of a unit", size=28)), ("a prediction is calculated", bullet("Prediction from constants", size=28)), ("All these operations", eq(r"\mathbf y = \mathbf A\,\mathbf x + \mathbf b", size=60, color=AMBER))), gap=0.5)

    def p_map_2(self, t):
        self.steps(t, (("", eq(r"\mathbf y = \mathbf A\,\mathbf x + \mathbf b", size=48)), ("So the mean of", eq(r"\mathbf m_y = \mathbf A\,\mathbf m + \mathbf b", size=52, color=AMBER, cap="Mean")), ("If we subtract", eq(r"\mathbf y - \mathbf m_y = \mathbf A\,(\mathbf x - \mathbf m)", size=52, color=CYAN, cap="Deviation, b cancels"))), gap=0.8)

    def p_map_3(self, t):
        self.steps(t, (("", eq(r"\mathbf P_y = E\big[(\mathbf y - \mathbf m_y)(\mathbf y - \mathbf m_y)^T\big]", size=44)), ("The known matrix A", eq(r"= \mathbf A\ E\big[(\mathbf x - \mathbf m)(\mathbf x - \mathbf m)^T\big]\ \mathbf A^T", size=44)), ("The covariance of y", eq(r"\mathbf P_y = \mathbf A\,\mathbf P\,\mathbf A^T", size=66, color=AMBER)), ("The derivation doesn't", callout("Valid for every distribution with a finite covariance", OKAY, 28))), gap=0.5)

    def _rot(self):
        a = 40 * D
        A = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        C = np.diag([10.0 ** 2, 60.0 ** 2])
        Q = A @ C @ A.T
        s = np.sqrt(np.diag(Q))
        assert [round(x) for x in s] == [39, 46] and round(Q[0, 1] / s[0] / s[1], 2) == .94 and np.allclose(np.linalg.eigvalsh(Q), [100, 3600])
        return A, C, Q

    def p_map_4(self, t):
        A, C, Q = self._rot()
        o, k = np.array([-3.2, -.4]), .037
        c = np.append(o, 0)
        e1 = [np.append(v, 0) for v in np.eye(2)]
        e2 = [np.append(v, 0) for v in A]
        led = self.ledger(self.TX, callout("Radial 10 m, along the track 60 m, ρ = 0", GREYN, 27, head="Orbital frame"), callout("Rotation by 40°", CYAN, 27, head="A"), callout("39 m, 46 m, ρ = 0.94", AMBER, 26, head="Frame of the instrument"), gap=0.6)
        self.show([self._ellipse(C, k, o), *[arrow2(c, c + 2.7 * v, GREYN, 4) for v in e1], label("radial", GREYN, 22).move_to(c + np.array([2.6, -.35, 0])), label("along the track", GREYN, 22).move_to(c + np.array([1.35, 2.6, 0])), led[0]])
        t.at("We rotate the matrix", *[arrow2(c, c + 2.4 * v, CYAN, 5) for v in e2], label("instrument", CYAN, 22).move_to(c + 2.75 * e2[1] + .1 * UP), led[1])
        t.at("The standard deviations become", led[2])

    def p_map_5(self, t):
        A, C, Q = self._rot()
        L, R_ = np.array([-3.6, .2]), np.array([3.4, .2])
        k = .03
        box = Rectangle(width=2 * k * np.sqrt(Q[0, 0]), height=2 * k * np.sqrt(Q[1, 1]), color=ERR, stroke_width=3).move_to([*R_, 0])
        self.show([self._ellipse(Q, k, L), label("complete matrix", OKAY, 25).move_to([L[0], 2.4, 0])])
        t.at("If only the two", self._ellipse(np.diag(np.diag(Q)), k, R_, ERR), box, label("only the standard deviations", ERR, 25).move_to([R_[0], 2.4, 0]))
        t.at("The error in one", label("short axis 10 m", OKAY, 24).move_to([L[0], -1.75, 0]), label("39 m instead of 10 m", ERR, 24).move_to([R_[0], -1.75, 0]))
        t.at("A covariance is therefore", callout("Always transfer the complete matrix", OKAY, 28)(12.2).move_to([0, -2.65, 0]))

    def p_map_6(self, t):
        b = [node(s, w, 1.3, c, sub=u, at=(x, 1.0, 0), size=24) for s, u, c, x, w in (("Random numbers", "independent, variance 1", CYAN, -4.7, 3.7), ("Linear transformation", None, AMBER, 0, 3.0), ("Samples of x", "covariance P", OKAY, 4.7, 3.0))]
        q = self.ledger((-6.0, 6.2, -2.9, -.5), eq(r"\mathbf P = \mathbf L\,\mathbf L^T,\quad \mathbf L\ \text{lower triangular}", size=48, color=AMBER, cap="Cholesky factor"), note("The transformation itself: your derivation in the lesson", DIM, 26), gap=.5)
        self.show([b[0]])
        t.at("A linear transformation gives", link(b[0], b[1]), b[1], link(b[1], b[2]), b[2])
        t.at("for example the Cholesky", q[0])
        t.at("In the lesson you", q[1])

    def p_map_7(self, t):
        self.steps(t, (("", callout("Only for a positive definite P", CYAN, 26, head="Cholesky factor")), ("If one direction is", callout("One variance zero: the function reports an error", AMBER, 26, head="Semi-definite P")), ("A decomposition into", eq(r"\mathbf P = \mathbf V\,\mathbf D\,\mathbf V^T", size=44, color=OKAY, cap="Eigenvectors and eigenvalues: works in this case")), ("A negative eigenvalue", callout("Defect in the software", ERR, 26, head="Negative eigenvalue"))), gap=0.4)

    def p_map_8(self, t):
        self.steps(t, (("", eq(r"\mathbf m_y = \mathbf A\,\mathbf m + \mathbf b", size=56)), ("the covariance becomes", eq(r"\mathbf P_y = \mathbf A\,\mathbf P\,\mathbf A^T", size=66, color=AMBER)), ("Always transfer the", callout("Always transfer the complete matrix", OKAY, 29))), self.KEY, 0.7)

    # -- 4 least squares ------------------------------------------------------------------------------------------------------
    def p_ls_1(self, t):
        p = self._plot()
        led = self.ledger(self.TXT, callout("9 measurements, 2 unknowns", CYAN, 27, head="Overdetermined"), callout("Smallest sum of the squared residuals", AMBER, 27, head="Criterion"), callout("Legendre, Gauss", OKAY, 27, head="Origin"), gap=0.6)
        x = np.array([-28.0, 68.0])
        self.show([p, p.dots(T, Y, AMBER, .08), led[0]])
        t.at("Least squares selects", p.line(x, 1.45 + .008 * x, GREYN, 4), VGroup(*[Line(p.at(a, b), p.at(a, 1.45 + .008 * a), color=ERR, stroke_width=4) for a, b in zip(T, Y)]), led[1])
        t.at("Legendre and Gauss", led[2])

    def p_ls_2(self, t):
        self.steps(t, (("", callout("Divide each residual by its standard deviation", CYAN, 28, head="Weights")), ("In matrix form", eq(r"J = (\mathbf y - \mathbf H\,\mathbf x)^T\ \mathbf W\ (\mathbf y - \mathbf H\,\mathbf x)", size=54, color=AMBER, cap="Cost function")), ("The weight matrix is", eq(r"\mathbf W = \mathbf R^{-1}", size=54)), ("This form also includes", note("Also for correlated errors", DIM, 27))), gap=0.6)

    def p_ls_3(self, t):
        self.steps(t, (("", eq(r"J = (\mathbf y - \mathbf H\,\mathbf x)^T\, \mathbf W\, (\mathbf y - \mathbf H\,\mathbf x)", size=42, color=DIM)), ("The derivative of the", eq(r"\frac{\partial J}{\partial \mathbf x} = -2\,\mathbf H^T \mathbf W\, (\mathbf y - \mathbf H\,\hat{\mathbf x}) = \mathbf 0", size=48)), ("The result is the", eq(r"\mathbf H^T \mathbf W\, \mathbf H\ \hat{\mathbf x} = \mathbf H^T \mathbf W\, \mathbf y", size=60, color=AMBER, cap="Normal equations")), ("It has as many", callout("n equations, independent of the number of measurements", CYAN, 27))), gap=0.45)

    def p_ls_4(self, t):
        self.steps(t, (("", eq(r"\frac{\partial^2 J}{\partial \mathbf x^2} = 2\,\mathbf H^T \mathbf W\, \mathbf H", size=50)), ("This matrix is positive", callout("Columns of H linearly independent: one minimum", OKAY, 28, head="Condition")), ("The condition has", callout("Information about every unknown in the measurements", CYAN, 28, head="Observability"))), gap=0.7)

    def p_ls_5(self, t):
        g = matrix([["1", "20"], ["1", "20"], [r"\vdots", r"\vdots"], ["1", "20"]], size=42, name=r"\mathbf H", dy=.65, dx=1.1).move_to([-3.6, .2, 0])
        assert np.linalg.matrix_rank(np.c_[np.ones(9), 20 * np.ones(9)]) == 1
        led = self.ledger(self.TX, callout("Columns proportional: no separate estimates", ERR, 27, head="Test at only 20 °C"), callout("One short pass over one station", AMBER, 27, head="Orbit determination"), callout("Change the geometry, not the amount of data", OKAY, 27, head="Remedy"), gap=0.5)
        self.show([g])
        t.at("The two columns of", led[0])
        t.at("The same occurs", led[1])
        t.at("More data doesn't help", led[2])

    def p_ls_6(self, t):
        p = self._plot()
        x = np.array([-28.0, 68.0])
        led = self.ledger(self.TXT, callout("1.18 deg/h", CYAN, 29, head="Bias at 0 °C"), callout("0.0156 deg/h per °C", AMBER, 28, head="Temperature coefficient"), callout("1.3 standard deviations", OKAY, 28, head="Largest residual"), gap=0.6)
        self.show([p, p.dots(T, Y, AMBER, .08), Create(p.line(x, X[0] + X[1] * x, CYAN, 5)), led[0]])
        t.at("a coefficient of", led[1])
        t.at("The largest residual is", led[2])

    def p_ls_7(self, t):
        y = Y.copy()
        y[7] = 1.41
        s = S * np.ones(9)
        s[7] = .25
        a, b = fit(H1, y)[0], fit(H1, y, s)[0]
        assert round(a[1], 4) == .0131 and round(b[1], 4) == .0158 and abs(b[0] - X[0]) < .002
        p = self._plot()
        x = np.array([-28.0, 68.0])
        led = self.ledger(self.TXT, callout("Wrong by 0.5 deg/h, σ = 0.25 deg/h", ERR, 27, head="Point at 50 °C"), callout("0.0131 deg/h per °C", ERR, 28, head="Equal weights"), callout("0.0158 deg/h per °C", OKAY, 28, head="Correct weights"), gap=0.6)
        k = np.arange(9) != 7
        self.show([p, p.dots(T[k], Y[k], AMBER, .08), p.line(x, X[0] + X[1] * x, FAINT, 5)])
        t.at("The value at fifty", p.dots([50], [1.41], ERR, .12), Line(p.at(50, 1.16), p.at(50, 1.66), color=ERR, stroke_width=3), led[0])
        t.at("With equal weights", p.line(x, a[0] + a[1] * x, ERR, 4), led[1])
        t.at("With the correct weights", p.line(x, b[0] + b[1] * x, OKAY, 4), led[2])

    def p_ls_8(self, t):
        self.steps(t, (("", eq(r"\hat{\mathbf x} = (\mathbf H^T \mathbf W \mathbf H)^{-1}\, \mathbf H^T \mathbf W\, \mathbf y, \quad \mathbf W = \mathbf R^{-1}", size=56, color=AMBER)), ("It follows from", callout("Unique if the columns of H are linearly independent", CYAN, 29))), self.KEY, 0.9)

    # -- 5 covariance of the estimate -----------------------------------------------------------------------------------------
    def p_acc_1(self, t):
        self.steps(t, (("", callout("Linear function of measurements with random errors", CYAN, 28, head="The estimate is a random vector")), ("We insert the measurement", eq(r"\hat{\mathbf x} = (\mathbf H^T \mathbf W \mathbf H)^{-1} \mathbf H^T \mathbf W\, (\mathbf H\,\mathbf x + \mathbf v)", size=48)), ("The estimate is the", eq(r"\hat{\mathbf x} = \mathbf x + (\mathbf H^T \mathbf W \mathbf H)^{-1} \mathbf H^T \mathbf W\ \mathbf v", size=54, color=AMBER))), gap=0.8)

    def p_acc_2(self, t):
        self.steps(t, (("", eq(r"E[\hat{\mathbf x}] = \mathbf x", size=62, color=AMBER, cap="Unbiased")), ("This is valid for", callout("For every choice of the weights", OKAY, 28)), ("They make the estimate", callout("No systematic error, but a less accurate estimate and a wrong covariance", ERR, 28, head="Wrong weights"))), gap=0.7)

    def p_acc_3(self, t):
        self.steps(t, (("", eq(r"\hat{\mathbf x} - \mathbf x = \mathbf A\,\mathbf v, \quad \mathbf A = (\mathbf H^T \mathbf W \mathbf H)^{-1} \mathbf H^T \mathbf W", size=46)), ("The matrix in front", eq(r"\mathbf P = \mathbf A\,\mathbf R\,\mathbf A^T", size=50, color=CYAN, cap="Rule of section 3")), ("The covariance of the", eq(r"\mathbf P = (\mathbf H^T \mathbf R^{-1} \mathbf H)^{-1}", size=66, color=AMBER, cap="With W equal to the inverse of R"))), gap=0.65)

    def p_acc_4(self, t):
        b = [node(s, 3.1, 1.2, c, at=(x, y, 0), size=24) for s, c, x, y in (("Geometry of the test: H", CYAN, -5.0, 1.6), ("Quality of the sensor: R", CYAN, -5.0, -.2), ("Covariance P", AMBER, -.6, .7), ("Requirement fulfilled?", OKAY, 4.0, .7))]
        self.show([b[0], b[1], link(b[0], b[2]), link(b[1], b[2]), b[2]])
        t.at("The accuracy can therefore", callout("No measured values in the formula: calculate it before the test", CYAN, 27)(12.8).move_to([0, -2.4, 0]))
        t.at("The number of temperatures", link(b[2], b[3]), b[3], link(b[3], b[0], "change the plan", via=[(4.0, 2.6), (-5.0, 2.6)], side=DOWN, size=22))

    def p_acc_5(self, t):
        assert [round(band(x), 3) for x in (60, 80)] == [.031, .042]
        p = self._plot(80, 2.7)
        x = np.linspace(-29, 88, 60)
        m, s = X[0] + X[1] * x, 3 * np.array([band(v) for v in x])
        led = self.ledger(self.TXT, callout("3 standard deviations of the line", CYAN, 27, head="Band"), callout("0.031 deg/h", AMBER, 29, head="60 °C"), callout("0.042 deg/h", ERR, 29, head="80 °C, extrapolation"), gap=0.6)
        self.show([p, p.dots(T, Y, AMBER, .07), p.line(x, m, CYAN, 4)])
        t.at("The plot shows a", Polygon(*p.at(x, m + s), *p.at(x[::-1], (m - s)[::-1]), stroke_width=0, fill_color=CYAN, fill_opacity=.3), led[0])
        t.at("At sixty degrees", Dot(p.at(60, X[0] + X[1] * 60), radius=.09, color=INK), led[1])
        t.at("at eighty degrees", Dot(p.at(80, X[0] + X[1] * 80), radius=.09, color=ERR), led[2])

    def p_acc_6(self, t):
        self.steps(t, (("", eq(r"\mathbf F = \mathbf P^{-1} = \mathbf H^T \mathbf R^{-1} \mathbf H", size=56, color=AMBER, cap="Information matrix")), ("For independent measurements", eq(r"\mathbf F = \mathbf F_{\text{old}} + \mathbf H_{\text{new}}^T\, \mathbf R_{\text{new}}^{-1}\, \mathbf H_{\text{new}}", size=54, color=CYAN, cap="Independent groups of measurements")), ("the old data aren't", callout("The old data aren't needed again", OKAY, 29, head="Recursive estimation, lecture 2"))), gap=0.7)

    def p_acc_7(self, t):
        self.steps(t, (("", eq(r"\mathbf P \geq \mathbf F^{-1}", size=62, color=AMBER, cap="Cramér–Rao bound for unbiased estimators")), ("For normally distributed", callout("Least squares reaches the bound", OKAY, 28, head="Normally distributed noise")), ("If the accuracy isn't", callout("Better sensors, more measurements, better geometry", ERR, 28, head="Accuracy not sufficient"))), gap=0.7)

    def p_acc_8(self, t):
        self.steps(t, (("", label("Assumptions of the formula", CYAN, 28, weight="BOLD")), ("It assumes that", bullet("Complete model", size=28)), ("that the noise has", bullet("Noise with a mean of zero", size=28)), ("that R is correct", bullet("Correct R", size=28)), ("A bias common to", callout("Not included: add it separately in the error budget", ERR, 28, head="Bias common to all measurements"))), gap=0.45)

    def p_acc_9(self, t):
        self.steps(t, (("", eq(r"E[\hat{\mathbf x}] = \mathbf x, \qquad \mathbf P = (\mathbf H^T \mathbf R^{-1} \mathbf H)^{-1}", size=60, color=AMBER)), ("It doesn't depend", callout("Independent of the measured values: a tool for the design of the test", CYAN, 29))), self.KEY, 0.9)

    # -- 6 numerics -----------------------------------------------------------------------------------------------------------
    def p_num_1(self, t):
        self.steps(t, (("", callout("Don't calculate the inverse in the software", ERR, 28)), ("It is the ratio", eq(r"\operatorname{cond}(\mathbf H) = \frac{\sigma_{\max}}{\sigma_{\min}}", size=54, cap="Ratio of the singular values: sensitivity to rounding errors")), ("its condition number is", eq(r"\operatorname{cond}(\mathbf H^T \mathbf H) = \operatorname{cond}(\mathbf H)^2", size=58, color=AMBER, cap="Normal equations"))), gap=0.7)

    def p_num_2(self, t):
        self.steps(t, (("", callout("About 16 decimal digits", CYAN, 28, head="Double precision")), ("If the condition number", eq(r"\operatorname{cond}(\mathbf H) \geq 10^7:\ \ \text{normal equations numerically singular}", size=44, color=ERR)), ("The recommended methods", callout("QR decomposition, singular value decomposition", OKAY, 28, head="Recommended")), ("Both work with H", note("Both work with H and don't form the product.", DIM, 27))), gap=0.55)

    def p_num_3(self, t):
        d = tags(851731200.0, 1.0)
        assert d[0] == 0.0 and d[1] == 1210
        tab = self._table(["Example", ""], [["Samples", "11, every second"], ["Time tag", "851 731 200 s since 2000"], ["Determinant, exact", "1210"], ["Determinant, double precision", "0"]], align="lr", size=29, dy=.95, width=12.0, colors={2: OKAY, 3: ERR}, at=(-6.0, 1.9))
        self.show([tab.head])
        t.at("we fit a line", tab.r[0])
        t.at("The time tags are", tab.r[1])
        t.at("The determinant of", tab.r[2])
        t.at("In double precision", tab.r[3])

    def p_num_4(self, t):
        a, b, c = (tags(851731200.0, x) for x in (1.0, 2.0, 5.0))
        assert a[2] is None and round(b[2], 4) == -.0006 and round(c[2], 5) == .00185 and all(abs(x[3] / .002 - 1) < 1e-12 for x in (a, b, c))
        tab = self._table(["Interval", "Normal equations", "Orthogonal columns"], [["1 s", "division by zero", "0.0020000"], ["2 s", "−0.0006", "0.0020000"], ["5 s", "0.00185", "0.0020000"]], align="lrr", size=28, dy=1.0, width=12.4, colors={}, at=(-6.2, 1.5))
        for r in tab.r:
            r[1].set_color(ERR)
            r[2].set_color(OKAY)
        k = lambda r: VGroup(r[0], r[1], r[-1])                                                    # noqa: E731
        self.show([label("Calculated slope, true value 0.002 per second", CYAN, 26, weight="BOLD").move_to([-6.2, 2.25, 0], aligned_edge=LEFT), k(tab.head)])
        t.at("The program stops", k(tab.r[0]))
        t.at("with slightly different data", k(tab.r[2]))
        t.at("For samples every two", k(tab.r[1]))
        t.at("The decomposition with orthogonal", tab.head[2], *[r[2] for r in tab.r])

    def p_num_5(self, t):
        self.steps(t, (("", eq(r"\mathbf H = \mathbf Q_1\,\mathbf R_1", size=62, color=AMBER, cap="QR decomposition")), ("an upper triangular matrix", eq(r"\mathbf Q_1^T\,\mathbf Q_1 = \mathbf I, \qquad \mathbf R_1\ \text{upper triangular}", size=44)), ("the condition number of", eq(r"\operatorname{cond}(\mathbf R_1) = \operatorname{cond}(\mathbf H)", size=50, color=OKAY)), ("The final system is", callout("Back substitution; complete derivation in the lesson", CYAN, 27))), gap=0.55)

    def p_num_6(self, t):
        k = np.arange(11.0)
        a, b = np.linalg.cond(np.c_[np.ones(11), 851731200.0 + k]), np.linalg.cond(np.c_[np.ones(11), k])
        assert a > 1e15 and round(b) == 11 and tags(0.0, 1.0)[0] == 1210
        tab = self._table(["Time", "Condition number of H"], [["Seconds since 2000", r"$> 10^{15}$"], ["Seconds since the first sample", "11"]], align="lr", size=30, dy=1.05, width=11.6, colors={0: ERR, 1: OKAY}, at=(-5.8, 2.0))
        self.show([tab.head, tab.r[0]])
        t.at("If the time is", tab.r[1])
        t.at("Unknowns with very different", callout("Scale to similar magnitudes, convert back at the end", CYAN, 28, head="Different units")(11.6).move_to([0, -2.0, 0]))

    def p_num_7(self, t):
        self.steps(t, (("", label("Questions for a review", CYAN, 28, weight="BOLD")), ("Does the code form", callout(MathTex(r"\mathbf H^T \mathbf H\ \ \text{or an explicit inverse?}", font_size=42, color=INK), ERR)), ("Is the condition number", callout("Condition number calculated and compared with a limit?", AMBER, 28)), ("is there a test", callout("Test with a badly conditioned problem and a known solution?", OKAY, 28)), ("A test with exact", note("Exact data must return the exact parameters up to rounding.", DIM, 26))), gap=0.45)

    def p_num_8(self, t):
        self.steps(t, (("", callout("Square the condition number", ERR, 28, head="Normal equations")), ("Shift and scale", callout("Shift and scale, then QR", OKAY, 28, head="Solution")), ("Monitor the condition", callout("Condition number, test with a badly conditioned problem", CYAN, 28, head="Verification"))), self.KEY, 0.45)

    # -- 7 residuals ----------------------------------------------------------------------------------------------------------
    def _res(self, r, box=None, color=AMBER):
        p = Plot(box or self.FIG, (-30, 70), (-5, 5), "Temperature, °C", "Residual divided by σ", [-20, 0, 20, 40, 60], [-4, -2, 0, 2, 4])
        return p, VGroup(Line(p.at(-30, 0), p.at(70, 0), color=DIM, stroke_width=3), *[Line(p.at(a, 0), p.at(a, b), color=color, stroke_width=4) for a, b in zip(T, r)]), p.dots(T, r, color, .09)

    def p_res_1(self, t):
        self.steps(t, (("", callout("A result also for a wrong model", ERR, 28, head="Least squares")), ("The validation is therefore", callout("A separate step after the calculation", CYAN, 28, head="Validation")), ("It uses the residuals", eq(r"r_i = \frac{y_i - \hat y_i}{\sigma_i}", size=52, color=AMBER, cap="Normalised residual")), ("For a correct model", note("Correct model: of the order of one, no pattern", OKAY, 28))), gap=0.4)

    def p_res_2(self, t):
        self.show([*self._res(R)])
        led = self.ledger(self.TXT, callout("−1.0 to +1.3, no clear pattern", OKAY, 27, head="Residuals"), callout("4.9", AMBER, 31, head="Sum of the squares"), callout("9 − 2 = 7", CYAN, 31, head="Expected value m − n"), gap=0.6)
        t.at("They are between", led[0])
        t.at("The sum of their", led[1])
        t.at("Its expected value is", led[2])

    def p_res_3(self, t):
        p, l, d = self._res(Q2, color=ERR)
        assert abs(X2[1] - X[1]) < 1e-4 and abs(X2[0] - X[0]) < .01 and Q2[0] > 3 and Q2[-1] > 4 and Q2[2:7].max() < -.8
        led = self.ledger(self.TXT, callout("Quadratic term in the bias", CYAN, 27, head="Second gyro"), callout("Arc: a term is missing", ERR, 27, head="Pattern"), callout("43 instead of 7", ERR, 30, head="Sum of the squares"), gap=0.6)
        self.show([p, led[0]])
        t.at("But the residuals form", l, d, led[1])
        t.at("The sum of the", led[2])

    def p_res_4(self, t):
        a, b = X2 @ [1, 80], X3 @ [1, 80, 6400]
        assert round(a, 1) == 2.4 and 2.9 < b < 3.0 and round(band(80), 2) == .04
        p = Plot(self.FIG, (-30, 90), (0.6, 3.2), "Temperature, °C", "Bias of the second gyro, deg/h", [-20, 0, 20, 40, 60, 80], [1, 1.5, 2, 2.5, 3])
        x = np.linspace(-28, 86, 60)
        led = self.ledger(self.TXT, callout("Sum of the squares 4.2", OKAY, 28, head="Quadratic model"), callout("2.4 against 2.95 deg/h", ERR, 28, head="Prediction for 80 °C"), callout("0.04 deg/h", AMBER, 28, head="Calculated σ of the line"), gap=0.6)
        self.show([p, p.dots(T, Y2, AMBER, .08), p.line(x, X2[0] + X2[1] * x, ERR, 4)])
        t.at("the sum decreases", p.line(x, X3[0] + X3[1] * x + X3[2] * x * x, OKAY, 4), led[0])
        t.at("At eighty degrees", p.dots([80], [a], ERR, .1), p.dots([80], [b], OKAY, .1), led[1])
        t.at("The calculated standard", led[2])

    def p_res_5(self, t):
        c = np.polynomial.Polynomial.fit(T, Y, 8)
        assert np.abs(c(T) - Y).max() < 1e-6
        x = np.linspace(-23, 64, 300)
        p = self._plot()
        led = self.ledger(self.TXT, callout("Always reduce the sum", ERR, 27, head="More unknowns"), callout("Residuals zero, no value for prediction", ERR, 27, head="Polynomial of degree 8"), callout("Physical reason, new measurements", OKAY, 27, head="New term"), gap=0.55)
        y = np.where((c(x) > .62) & (c(x) < 2.58), c(x), np.nan)
        k = np.isfinite(y)
        self.show([p, p.dots(T, Y, AMBER, .08), p.line([-28, 68], [X[0] - 28 * X[1], X[0] + 68 * X[1]], CYAN, 4), led[0]])
        t.at("A polynomial of", p.line(x[k], y[k], ERR, 4), led[1])
        t.at("A new term needs", led[2])

    def p_res_6(self, t):
        self.steps(t, (("", callout("Large influence, because the residuals are squared", ERR, 28, head="Outliers")), ("They can be rejected", callout("Limit of several standard deviations", CYAN, 28, head="Rejection")), ("With few data this", callout("Dangerous with few data; don't repeat it until everything fits", AMBER, 28, head="Risk")), ("Every rejected value", callout("Document every rejected value, examine the cause", OKAY, 28))), gap=0.35)

    def p_res_7(self, t):
        self.steps(t, (("", callout("Pattern: a term is missing", ERR, 29, head="Normalised residuals")), ("the weighted sum of", callout("Near m − n", AMBER, 29, head="Weighted sum of squares")), ("The covariance doesn't", callout("Doesn't contain errors of the model", CYAN, 29, head="Covariance"))), self.KEY, 0.6)

    # -- 8 nonlinear ----------------------------------------------------------------------------------------------------------
    def p_nonl_1(self, t):
        self.steps(t, (("", callout("Distances, directions", CYAN, 28, head="Nonlinear measurements")), ("The model is then", eq(r"\mathbf y = \mathbf h(\mathbf x) + \mathbf v", size=60, color=AMBER, cap="Model")), ("The cost function has", eq(r"J = [\mathbf y - \mathbf h(\mathbf x)]^T\, \mathbf R^{-1}\, [\mathbf y - \mathbf h(\mathbf x)]", size=48, cap="Cost function, in general without a closed solution"))), gap=0.75)

    def p_nonl_2(self, t):
        b = [node(s, 2.75, 1.45, c, at=(x, 1.35, 0), size=21) for s, c, x in (("First estimate", CYAN, -5.3), ("Predicted measurement, H", FAINT, -1.75), ("Linear solution: correction", AMBER, 1.8), ("Change small?", OKAY, 5.3))]
        q = self.ledger((-6.3, 6.3, -3.0, -.85), eq(r"\mathbf H = \frac{\partial \mathbf h}{\partial \mathbf x}\bigg|_{\mathbf x_c}, \qquad \Delta\mathbf y = \mathbf y - \mathbf h(\mathbf x_c)", size=40), eq(r"\Delta\mathbf x = (\mathbf H^T \mathbf R^{-1} \mathbf H)^{-1}\, \mathbf H^T \mathbf R^{-1}\, \Delta\mathbf y", size=44, color=AMBER), gap=.35)
        self.show([b[0]])
        t.at("The function h is", link(b[0], b[1]), b[1])
        t.at("The matrix H now", q[0])
        t.at("The linear solution gives", link(b[1], b[2]), b[2], q[1])
        t.at("This is repeated", link(b[2], b[3]), b[3], link(b[3], b[1], "no", via=[(5.3, 0.1), (-1.75, 0.1)], side=UP, size=22))

    def p_nonl_3(self, t):
        q, g = self._sites(SITES, .58, (-6.2, -2.4))
        led = self.ledger(self.TX, callout("Unit vector from the station to the object", CYAN, 26, head="Derivative of a distance"), callout("4.1 km,  1.1 km", AMBER, 28, head="Corrections 1 and 2"), callout("34 m,  0.35 m", OKAY, 28, head="Corrections 3 and 4"), gap=0.55)
        self.show([g, label("station", CYAN, 22).move_to(q(SITES[0]) + np.array([.55, -.35, 0]))])
        t.at("A distance has", *[arrow2(q(s), q(s) + 1.0 * unit(q(WAY[-1]) - q(s)), CYAN, 5) for s in SITES], led[0])
        t.at("The first estimate is", Dot(q(WAY[0]), radius=.11, color=ERR), label("first estimate", ERR, 22).move_to(q(WAY[0]) + np.array([.95, -.28, 0])))
        t.at("The corrections are", arrow2(q(WAY[0]), q(WAY[1]), AMBER, 5), Dot(q(WAY[1]), radius=.08, color=AMBER), led[1])
        t.at("thirty-four metres and", arrow2(q(WAY[1]), q(WAY[2]), AMBER, 5), Dot(q(WAY[-1]), radius=.11, color=OKAY), led[2])

    def p_nonl_4(self, t):
        self.steps(t, (("", eq(r"\mathbf P \approx (\mathbf H^T \mathbf R^{-1} \mathbf H)^{-1}", size=62, color=AMBER, cap="H at the last estimate")), ("Its result is", callout("True value unknown, function only locally linear", ERR, 28, head="Approximation")), ("The approximation is good", callout("Uncertainty small compared with the region of constant derivatives", OKAY, 28, head="Valid if"))), gap=0.7)

    def _mirror(self):
        return self._sites(LINE, .56, (-6.2, .3))

    def p_nonl_5(self, t):
        q, g = self._mirror()
        led = self.ledger(self.TX, callout("Almost on one line", CYAN, 27, head="Stations"), callout("Correct position", OKAY, 27, head="First estimate above"), callout("Mirrored position, almost 7 km away", ERR, 27, head="First estimate below"), gap=0.6)
        path = lambda w, c: VGroup(VMobject(color=c, stroke_width=4).set_points_as_corners([q(x) for x in w[:4]]), Dot(q(w[0]), radius=.07, color=c), Dot(q(w[-1]), radius=.13, color=c))      # noqa: E731
        self.show([g])
        t.at("We place the three", led[0])
        t.at("A first estimate on the correct", path(GOOD, OKAY), led[1])
        t.at("A first estimate on the other", path(BAD, ERR), led[2])

    def p_nonl_6(self, t):
        q, g = self._mirror()
        self.show([g, Dot(q(GOOD[-1]), radius=.13, color=OKAY), Dot(q(BAD[-1]), radius=.13, color=ERR)])
        led = self.ledger(self.TX, callout("Below 5 m against 600 to 800 m", AMBER, 27, head="Residuals of the two solutions"), callout("Several first estimates", CYAN, 27, head="Protection"), callout("Stations not on one line", OKAY, 27, head="Remedy"), gap=0.6)
        t.at("In the correct case", label("below 5 m", OKAY, 23).move_to(q(GOOD[-1]) + np.array([-1.1, .1, 0])), label(f"{round(RB.min(), -2):.0f} to {round(RB.max(), -2):.0f} m", ERR, 23).move_to(q(BAD[-1]) + np.array([-1.5, -.1, 0])), led[0])
        t.at("A second protection", led[1])
        t.at("A better geometry", led[2])

    def p_nonl_7(self, t):
        self.steps(t, (("", callout("The full correction can increase the cost", ERR, 28, head="Poor first estimate")), ("The Levenberg Marquardt", eq(r"\Delta\mathbf x = (\mathbf H^T \mathbf R^{-1} \mathbf H + \lambda\,\mathbf D)^{-1}\, \mathbf H^T \mathbf R^{-1}\, \Delta\mathbf y", size=48, color=AMBER, cap="Levenberg–Marquardt; D: diagonal of the first term")), ("It is more robust", callout("More robust, but also only the next minimum", CYAN, 28))), gap=0.75)

    def p_nonl_8(self, t):
        self.steps(t, (("", callout("Linearise, solve for a correction, repeat", CYAN, 30, head="Method")), ("It needs a good", callout("Good first estimate", AMBER, 30, head="Condition")), ("the residuals must be", callout("Check the residuals after the convergence", ERR, 30, head="Validation"))), self.KEY, 0.6)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", eq(r"\mathbf y = \mathbf H\,\mathbf x + \mathbf v", size=50)), ("The weighted least squares", eq(r"\hat{\mathbf x} = (\mathbf H^T \mathbf R^{-1} \mathbf H)^{-1}\, \mathbf H^T \mathbf R^{-1}\, \mathbf y", size=54, color=AMBER)), ("Its covariance depends", eq(r"\mathbf P = (\mathbf H^T \mathbf R^{-1} \mathbf H)^{-1}", size=54, color=CYAN))), gap=0.85)

    def p_recap_2(self, t):
        self.steps(t, (("", eq(r"\mathbf P_y = \mathbf A\,\mathbf P\,\mathbf A^T", size=54, color=AMBER)), ("The software shifts", callout("Shift, scale, orthogonal decomposition", OKAY, 29, head="Software")), ("The normalised residuals", callout("Normalised residuals", ERR, 29, head="Validation of the model"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", label("In the lesson", CYAN, 28, weight="BOLD")), ("the sample statistics", bullet("Sample mean and covariance, transformation", size=28)), ("the generation of", bullet("Correlated samples", size=28)), ("the least squares solver", bullet("Least squares: normal equations, then QR", size=28)), ("On paper you derive", bullet("On paper: variance of a linear combination, best combination of two measurements", size=28))), self.WIDE, 0.45)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Measurements one after the other, without the old data", CYAN, 29, head="Recursive least squares")), ("Together with a model", callout("Plus a model for the change of the state", AMBER, 29, head="Kalman filter")), ("this leads to", label("Lecture 2", DIM, 27))), gap=0.7)
