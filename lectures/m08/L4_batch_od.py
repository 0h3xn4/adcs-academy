"""m08.L4 Batch orbit determination: the pictures (script: L4_batch_od.script.md).

This file holds none of the functions of the lesson (gravity gradient, transition matrix, measurement partials, batch fit), because they
are exercises of the course. Their results are given as numbers. Only the orbit is integrated here.

Not shown: the elements of the gravity gradient, a partial derivative of the range rate, the product of two transition matrices, the
estimate from two sensors, and which direction is determined worst with one station."""

from functools import lru_cache

from manim import DashedLine, Ellipse, Square
from scipy.integrate import solve_ivp

from adcs_academy.lecture_pro import *  # noqa: F403

MU, RE, WE, J2, DEG = 398600.4418, 6378.137, 7.292115e-5, 1.0826e-3, np.pi / 180                                   # km, s
EPOCH = np.array([4350.090719331008, 2858.4713342032665, 4583.298183845568, -3.4072349088042446, -3.8385540734141186, 5.594129533162168])
LAT, LON = 52 * DEG, 0.3653349615                                    # station: latitude, inertial longitude at the epoch
# passes above 10 degrees: start (h), number of measurement times (every 30 s)
PASSES = ((0.0, 15), (1.6, 12), (13.1667, 15), (14.7583, 14))
# weighted RMS and position error (m) of the fit with two passes: initial estimate, then after each correction
RMS2 = (12190, 2400, 1856, 29.4, 1.74, .991)
ERR2 = (2375, 32190, 3812, 901, 136, 133)
# step (m) of the finite differences, relative difference of the position block after one orbit
STEP = 10.0 ** np.arange(-5, 6)
DIFF = (2.8e-4, 1.5e-5, 1.9e-6, 3.5e-7, 3.5e-8, 1.0e-8, 1.1e-8, 1.6e-8, 4.9e-7, 4.8e-5, 4.8e-3)
# 1000 simulated fits: normalised estimation error squared, bins of width 2 from 0
NEES = (72, 261, 224, 193, 126, 56, 31, 22, 10, 2, 1, 0, 1)
# range rate residuals divided by sigma, four passes: complete model, drag missing in the model
RES_OK = (-.2, 1.3, .1, .4, 1.5, -.2, -1.2, -.8, -1.7, 1.6, -.1, .8, 1.4, .5, -1.5, .4, .2, -1.0, -.7, 1.3, .1, .8, -.1, -.7, 1.2, 1.4, -.6, -.3, 1.3, -.8, -.6, .7, .4, .9, -.9, -.2, -.4, .0, .6, .9, .7, -.8, -.5, .3, -1.8, 1.3, -1.2, -.8, 1.2, .8, -.8, -1.8, -.1, -.9, .3, -.5)
RES_DRAG = (.8, 2.5, 1.8, 2.8, 4.6, 3.7, 3.0, 2.7, .6, 2.8, .4, .9, 1.3, .4, -1.7, -1.8, -2.5, -4.3, -4.6, -3.0, -4.4, -3.3, -3.6, -3.4, -.7, .1, -1.4, -.6, .8, -1.5, -1.7, -1.0, -2.2, -2.5, -5.0, -4.3, -3.9, -2.7, -1.5, -.6, -.4, -1.6, -.8, .3, -1.5, 2.1, .4, 1.7, 4.8, 5.1, 3.7, 2.3, 3.4, 2.0, 2.6, 1.4)


def force(_, y):
    r = y[:3]
    d = np.linalg.norm(r)
    k, s = 1.5 * J2 * MU * RE ** 2 / d ** 5, 5 * (r[2] / d) ** 2
    return np.r_[y[3:], -MU * r / d ** 3 - k * r * np.array([1 - s, 1 - s, 3 - s])]


@lru_cache
def flight(hours, shift=0.0):
    """Orbit every 10 s. shift: change of the initial position (km), equal parts in the three directions of the orbital frame."""
    y = EPOCH.copy()
    a = y[:3] / np.linalg.norm(y[:3])
    c = np.cross(y[:3], y[3:])
    c /= np.linalg.norm(c)
    y[:3] += shift * (a + c + np.cross(c, a)) / 3 ** .5
    t = np.arange(0, hours * 3600 + 1, 10.0)
    return t, solve_ivp(force, (0, t[-1]), y, t_eval=t, method="DOP853", rtol=1e-10, atol=1e-9).y.T


def tracking(hours=.15):
    """Time (s), range (km), its numerical rate (km/s) and elevation (deg)."""
    t, X = flight(hours)
    a = LON + WE * t
    R = RE * np.stack([np.cos(LAT) * np.cos(a), np.cos(LAT) * np.sin(a), np.sin(LAT) * np.ones_like(a)], 1)
    d = X[:, :3] - R
    q = np.linalg.norm(d, axis=1)
    return t, q, np.gradient(q, t, edge_order=2), np.degrees(np.arcsin(np.sum(d * R, 1) / q / RE))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 8   Flight dynamics   |   Lecture 4", CYAN, 24), para("Batch orbit determination", 13, 40, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.8, 1.2, c, sub=u, at=(x, -.9, 0), size=24) for s, u, c, x in (("Tracking data", "several passes", CYAN, -4.6), ("Least squares", "differential correction", AMBER, 0), ("Orbit", "best fit to all data", OKAY, 4.6))]
        self.show([head])
        t.at("A ground station has", b[0])
        t.at("The task is to calculate", link(b[0], b[1]), b[1], link(b[1], b[2]), b[2])

    def p_open_2(self, t):
        self.steps(t, (("", label("Use of the orbit", CYAN, 28, weight="BOLD")), ("point the antennas", bullet("Antenna pointing", size=28)), ("to plan manoeuvres", bullet("Manoeuvre planning", size=28)), ("assess close approaches", bullet("Assessment of close approaches", size=28)), ("We also need its", callout("Orbit and uncertainty: state and covariance matrix", AMBER, 28)), ("whether this matrix can", callout("Can this matrix be trusted?", ERR, 28))), gap=0.36)

    def p_open_3(self, t):
        x0 = -5.9
        ax = VGroup(Line([x0, 0, 0], [6.3, 0, 0], color=DIM, stroke_width=4), Dot([x0, 0, 0], .15, color=AMBER), label("epoch", AMBER, 26).move_to([x0, -.5, 0]))
        m = [VGroup(Dot([x, 0, 0], .12, color=CYAN)) for x in (-3.2, -.6, 2.6, 5.4)]
        arc = lambda x, h: VMobject(color=OKAY, stroke_width=4).set_points_smoothly([np.array([x0 + (x - x0) * u, .2 + 4 * h * u * (1 - u), 0]) for u in np.linspace(0, 1, 40)])                                            # noqa: E731
        self.show([ax, *m, label("measurements", CYAN, 26).move_to([1.0, -.5, 0])])
        t.at("the unknown is one", callout("Unknown: one state at the epoch", AMBER, 28)(6.2).move_to([-6.45, -1.7, 0], aligned_edge=LEFT))
        t.at("the effect of a small", *[arc(x, h) for x, h in ((-3.2, .5), (-.6, .95), (2.6, 1.45), (5.4, 1.9))])
        t.at("This connection is", callout("State transition matrix", OKAY, 28)(6.2).move_to([6.45, -1.7, 0], aligned_edge=RIGHT))

    def p_open_4(self, t):
        self.steps(t, (("", callout("Linear least squares, consistency test, transition matrix, initial orbit", CYAN, 27, head="Assumed (modules 5 and 7, lecture 8.3)")), ("Two results are your", label("Your own work", AMBER, 28, weight="BOLD")), ("You derive an element", bullet("An element of the gravity gradient", size=28)), ("a partial derivative of", bullet("A partial derivative of the range rate", size=28))), gap=0.55)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one describes", "Section two contains", "Section three explains", "section four the", "Section five derives", "section six the", "Section seven interprets", "section eight compares"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("formulate orbit determination", bullet("Formulate the least-squares problem", size=28)), ("You can run the", bullet("Run the iteration, recognise a failure", size=28)), ("You can read the", bullet("Read the covariance and test it", size=28))), self.WIDE, 0.6)

    # -- 1 task ---------------------------------------------------------------------------------------------------------------
    def p_task_1(self, t):
        self.steps(t, (("", eq(r"\mathbf x_0 = \begin{bmatrix}\mathbf r(t_0)\\ \mathbf v(t_0)\end{bmatrix}", size=54, color=AMBER, cap="Unknown: state at the epoch, six numbers")), ("The epoch is a", callout("Fixed time at the start or the end of the data", CYAN, 28, head="Epoch t₀")), ("the equations of motion give", callout("The equations of motion give every other time", OKAY, 28, head="Tracking arc"))), gap=0.55)

    def p_task_2(self, t):
        self.steps(t, (("", callout("Many more than six, all with errors", CYAN, 28, head="Measurements")), ("No orbit fits", callout("No orbit fits all of them exactly", ERR, 28, head="Consequence")), ("We search for", callout("Smallest weighted sum of squared residuals", OKAY, 28, head="Criterion")), ("These differences are", label("Residual = measurement − model", AMBER, 28))), gap=0.45)

    def p_task_3(self, t):
        tab = self._table(["Method", "Data", "Common use"], [["Batch", "all together, one state", "ground"], ["Kalman filter", "one after the other", "on board"]], align="lll", size=29, dy=1.1, width=12.4, colors={0: CYAN, 1: AMBER}, at=(-6.2, 1.8))
        self.show([tab.head, tab.r[0]])
        t.at("A Kalman filter, as", tab.r[1])

    def p_task_4(self, t):
        X = flight(.15)[1]
        h, c = np.linalg.norm(X[0, :3]) - RE, np.cross(X[0, :3], X[0, 3:])
        i = np.degrees(np.arccos(c[2] / np.linalg.norm(c)))
        assert 545 < h < 560 and abs(i - 97.6) < .05, (h, i)
        self.steps(t, (("", callout("Sun-synchronous, about 550 km, inclination 97.6°", CYAN, 28, head="Satellite")), ("One ground station", callout("One, latitude 52° north", AMBER, 28, head="Ground station")), ("The simulation includes", callout("Central gravity and flattening of the Earth", OKAY, 28, head="Forces")), ("The true orbit", label("The true orbit is known: errors can be calculated", DIM, 27))), gap=0.42)

    def p_task_5(self, t):
        tt, _, _, el = tracking(15.0)
        up = np.where(el > 10)[0]
        runs = np.split(up, np.where(np.diff(up) > 1)[0] + 1)
        s = [tt[r[0]] / 3600 for r in runs]
        assert len(runs) == 4 and np.allclose(s, [p[0] for p in PASSES], atol=.02), s
        assert all(5 <= (r[-1] - r[0]) / 6 <= 7.6 for r in runs) and 11.4 < s[2] - tt[runs[1][-1]] / 3600 < 11.6
        P = Plot((-6.5, 6.6, -1.5, 2.4), (0, 15), (0, 50), "Time, h", "Elevation, °", [0, 3, 6, 9, 12, 15], [0, 10, 20, 30, 40, 50])
        self.show([P])
        t.at("four times more than", P.line([0, 15], [10, 10], DIM, 3, dash=True), *[P.line(tt[max(r[0] - 12, 0):r[-1] + 13] / 3600, el[max(r[0] - 12, 0):r[-1] + 13], c, 5) for r, c in zip(runs, (CYAN, CYAN, AMBER, AMBER))])
        t.at("Each pass takes", callout("4 passes of 5 to 7 min", CYAN, 27)(6.2).move_to([-6.45, -2.3, 0], aligned_edge=LEFT))
        t.at("there is a gap", callout("Gap of 11.5 h", ERR, 27)(6.2).move_to([6.45, -2.3, 0], aligned_edge=RIGHT))

    def p_task_6(self, t):
        n = sum(p[1] for p in PASSES)
        assert n == 56
        tab = self._table(["Example", "Value"], [["Measurement times", "56, every 30 s"], ["Numbers", "112"], ["Error of the estimate, position", "2.4 km"], ["Error of the estimate, velocity", "11 m/s"]], align="lr", size=29, dy=.9, width=12.4, colors={0: CYAN, 1: CYAN, 2: ERR, 3: ERR}, at=(-6.2, 2.35))
        self.show([tab.head])
        t.at("which gives fifty-six", tab.r[0], tab.r[1])
        t.at("Its position is wrong", tab.r[2])
        t.at("its velocity by", tab.r[3])
        t.at("The epoch is the", callout("Epoch: start of the first pass", OKAY, 28)(12.4).move_to([0, -2.55, 0]))

    def p_task_7(self, t):
        self.steps(t, (("", callout("One state at the epoch from all measurements", CYAN, 29)), ("It minimises", callout("Minimum of the weighted squared residuals", OKAY, 29)), ("In our example", callout("Example: 112 measurements, 6 unknowns", AMBER, 29))), self.KEY, 0.7)

    # -- 2 measurement model --------------------------------------------------------------------------------------------------
    def _sketch(self):
        c, s, q = np.array([-4.7, -4.6, 0]), np.array([-4.2, -1.55, 0]), np.array([-1.6, 1.2, 0])
        g = VGroup(VMobject(color="#3d6f9e", stroke_width=5).set_points_as_corners([c + 3.09 * np.array([np.cos(a), np.sin(a), 0]) for a in np.linspace(.62, 2.1, 60)]), Square(.22, color=AMBER, fill_opacity=1).move_to(s), Dot(q, .13, color=INK), label("satellite", INK, 24).next_to(q, LEFT, .22), label("station", AMBER, 24).next_to(s, DOWN, .2))
        return s, q, g

    def p_meas_1(self, t):
        s, q, g = self._sketch()
        led = self.ledger(self.TX, eq(r"\boldsymbol\rho = \mathbf r - \mathbf R", size=52, color=INK, cap="Slant-range vector"), eq(r"\rho = |\boldsymbol\rho|", size=52, color=CYAN, cap="Range"), callout("Travel time of a signal", OKAY, 28, head="Measured with"), gap=0.6)
        self.show([g])
        t.at("The slant-range vector is", arrow2(s, q, CYAN, 6), led[0])
        t.at("Its length is", led[1])
        t.at("Radio stations determine", led[2])

    def p_meas_2(self, t):
        s, q, g = self._sketch()
        u = (q - s) / np.linalg.norm(q - s)
        v = np.array([2.3, .15, 0])
        led = self.ledger(self.TX, eq(r"\dot\rho = \frac{\boldsymbol\rho\cdot(\mathbf v - \dot{\mathbf R})}{\rho}", size=52, color=AMBER, cap="Range rate"), callout("Doppler shift of the carrier", OKAY, 28, head="Measured with"), callout("Only along the line of sight", ERR, 28), gap=0.6)
        self.show([g, Line(s, q, color=CYAN, stroke_width=5)])
        t.at("It follows from the", led[1])
        t.at("it is the projection", arrow2(q, q + v, INK, 6), arrow2(q, q + (v @ u) * u, AMBER, 6), DashedLine(q + v, q + (v @ u) * u, color=DIM, stroke_width=3), led[0])
        t.at("The component perpendicular", led[2])

    def p_meas_3(self, t):
        v = WE * RE * np.cos(LAT) * 1e3
        assert round(v) == 286 and v / .02 > 1e4
        self.steps(t, (("", eq(r"\dot{\mathbf R} = \boldsymbol\omega_E\times\mathbf R", size=54, color=AMBER, cap="Velocity of the station")), ("at our latitude its", callout("286 m/s at a latitude of 52°", CYAN, 28, head="Speed")), ("This is more than", callout("More than 10 000 times the noise of the range rate", ERR, 28, head="Comparison"))), gap=0.6)

    def _pass1(self):
        tt, q, d, _ = tracking()
        k = tt <= 420
        assert round(q[0], -2) == 1700 and round(q.min(), -1) == 800 and round(q[k][-1], -2) == 1800, (q[0], q.min())
        assert round(d[0], 1) == -6.4 and round(d[k][-1], 1) == 6.6, (d[0], d[k][-1])
        return tt[k], q[k], d[k]

    def p_meas_4(self, t):
        tt, q, _ = self._pass1()
        P = Plot((-6.5, 6.6, -2.9, 2.4), (0, 7), (600, 2000), "Time, min", "Range, km", range(8), [800, 1200, 1600, 2000])
        k = np.argmin(q)
        self.show([P])
        t.at("It decreases from about", P.line(tt / 60, q, CYAN, 5), P.dots(tt[::3] / 60, q[::3], CYAN, .07))
        t.at("its lowest point marks", P.dots([tt[k] / 60], [q[k]], AMBER, .13), P.tag("closest approach, 803 km", tt[k] / 60, q[k] + 380, AMBER, UP, .1, 25))

    def p_meas_5(self, t):
        tt, q, d = self._pass1()
        P = Plot((-6.5, 6.6, -2.9, 2.4), (0, 7), (-8, 8), "Time, min", "Range rate, km/s", range(8), [-8, -4, 0, 4, 8])
        k = np.interp(0, d, tt)
        self.show([P])
        t.at("starts at minus six", P.line(tt / 60, d, AMBER, 5), P.dots(tt[::3] / 60, d[::3], AMBER, .07))
        t.at("The steepness of this", P.dots([k / 60], [0], OKAY, .13), P.tag("closest approach: range rate zero", 3.7, -.9, OKAY, RIGHT, .1, 24))

    def p_meas_6(self, t):
        tab = self._table(["Measurement", "Standard deviation"], [["Range", "10 m"], ["Range rate", "2 cm/s"]], align="lr", size=30, dy=1.05, width=12.0, colors={0: CYAN, 1: AMBER}, at=(-6.0, 2.1))
        self.show([tab.head])
        t.at("the standard deviation is", *tab.r)
        t.at("Each residual is", callout("Residual / standard deviation: a pure number", OKAY, 28)(12.0).move_to([0, -1.7, 0]))

    def p_meas_7(self, t):
        self.steps(t, (("", label("Corrections in a real system", INK, 28, weight="BOLD")), ("The ionosphere and", bullet("Delay in the ionosphere and troposphere", size=28)), ("The electronics add", bullet("Bias of the electronics", size=28)), ("the position of the station", bullet("Error of the station position", size=28)), ("The orientation of", bullet("Precise orientation of the Earth", size=28)), ("we leave these effects", callout("Not included here, except for a bias in section 8", AMBER, 28))), gap=0.38)

    def p_meas_8(self, t):
        self.steps(t, (("", callout("Range and range rate from the relative motion", CYAN, 29)), ("The motion of the station", callout("The motion of the station belongs to the model", AMBER, 29)), ("Every residual is", callout("Residuals are scaled with their standard deviation", OKAY, 29))), self.KEY, 0.7)

    # -- 3 linearisation ------------------------------------------------------------------------------------------------------
    def p_stm_1(self, t):
        x = np.linspace(0, 1, 60)
        f = lambda k: [np.array([-6.0 + 7.0 * a, -1.9 + 2.0 * a + 1.0 * np.sin(2.6 * a) + k * (.35 + 1.25 * a ** 1.6), 0]) for a in x]                                   # noqa: E731
        a, b = f(0), f(1)
        led = self.ledger(self.TX, callout("Orbit of the current estimate", CYAN, 28, head="Reference"), callout("Reference + deviation", OKAY, 28, head="True orbit"), callout("Deviation at the epoch", AMBER, 28, head="Wanted"), gap=0.6)
        self.show([label("Nonlinear motion and measurements", INK, 26, weight="BOLD").move_to([-6.45, 2.35, 0], aligned_edge=LEFT)])
        t.at("linearise around a reference", VMobject(color=CYAN, stroke_width=5).set_points_smoothly(a), led[0])
        t.at("The true orbit is", VMobject(color=OKAY, stroke_width=5).set_points_smoothly(b), arrow2(a[42], b[42], DIM, 5), led[1])
        t.at("The task is now", arrow2(a[0], b[0], AMBER, 6), label("epoch", AMBER, 24).next_to(a[0], DOWN, .18), led[2])

    def p_stm_2(self, t):
        self.steps(t, (("", eq(r"\delta\mathbf x(t) = \Phi(t, t_0)\,\delta\mathbf x_0", size=56, color=AMBER, cap="Deviation at a later time")), ("It has six rows", callout("6 × 6", CYAN, 28, head="Size")), ("Each column describes", callout("Later effect of one component of the initial state", OKAY, 28, head="Column")), ("At the epoch itself", label("At the epoch: identity matrix", DIM, 28))), gap=0.42)

    def _after(self, d):
        T = 2 * np.pi * np.sqrt(6955.478 ** 3 / MU)
        assert round(T / 60) == 96
        k = round(T / 10)
        return np.linalg.norm(flight(1.7, d)[1][k, :3] - flight(1.7)[1][k, :3])

    def p_stm_3(self, t):
        q = self._after(1.0)
        assert 10 < q < 11, q
        b = [node(s, 4.1, 1.3, c, sub=u, at=(x, 1.2, 0), size=26) for s, u, c, x in (("1 km", "initial position", CYAN, -4.0), ("10.4 km", "after one orbit, 96 min", AMBER, 3.6))]
        self.show([label("Example", INK, 28, weight="BOLD").move_to([-6.45, 2.4, 0], aligned_edge=LEFT)])
        t.at("we change the initial", b[0])
        t.at("the two satellites are", link(b[0], b[1]), b[1])
        t.at("The change of the altitude", callout("Different altitude, different period: the distance accumulates", OKAY, 28)(12.4).move_to([0, -1.0, 0]))

    def p_stm_4(self, t):
        assert abs(self._after(10.0) - 104.5) < 1
        tab = self._table(["Initial deviation", "After one orbit", "Error of the prediction"], [["1 km", "10.4 km", "9 m"], ["10 km", "105 km", "0.9 km"], ["100 km", "1060 km", "91 km"]], align="rrr", size=29, dy=1.0, width=12.6, colors={0: OKAY, 1: AMBER, 2: ERR}, at=(-6.3, 2.2))
        self.show([tab.head])
        t.at("Its error is only", tab.r[0])
        t.at("For an initial deviation", tab.r[1])
        t.at("for one hundred kilometres", tab.r[2])
        t.at("The error grows with", callout("Error proportional to the square of the deviation", CYAN, 28)(12.6).move_to([0, -2.4, 0]))

    def p_stm_5(self, t):
        self.steps(t, (("", eq(r"\delta\mathbf z_k = \tilde H_k\,\delta\mathbf x(t_k)", size=56, color=CYAN, cap="Linearised measurement model")), ("contains the partial derivatives", callout("Derivatives of range and range rate", AMBER, 28, head="Content")), ("It has two rows", callout("2 rows (measurements) × 6 columns (state)", OKAY, 28, head="Size"))), gap=0.6)

    def p_stm_6(self, t):
        self.steps(t, (("", eq(r"H_k = \tilde H_k\,\Phi(t_k, t_0)", size=60, color=AMBER, cap="Residual at the time k ← deviation at the epoch")), ("The transition matrix handles", callout("Motion from the epoch to the measurement", CYAN, 28, head="Transition matrix")), ("the matrix with the", callout("Geometry of station and satellite", OKAY, 28, head="Measurement partials"))), gap=0.6)

    def p_stm_7(self, t):
        self.steps(t, (("", callout("Every residual is connected with the epoch", CYAN, 29)), ("The connection is", callout("Measurement partials × transition matrix", AMBER, 29)), ("It is valid only", callout("Valid only near the reference: several steps", ERR, 29))), self.KEY, 0.7)

    # -- 4 transition matrix --------------------------------------------------------------------------------------------------
    def p_var_1(self, t):
        self.steps(t, (("", eq(r"\dot\Phi(t, t_0) = A(t)\,\Phi(t, t_0),\quad \Phi(t_0, t_0) = I", size=52, color=AMBER, cap="Variational equation")), ("A contains the partial", eq(r"A(t) = \left.\frac{\partial\dot{\mathbf x}}{\partial\mathbf x}\right|_{\mathrm{ref}}", size=50, color=CYAN, cap="Derivatives of the equations of motion")), ("For an orbit", callout("A changes with time along the orbit", OKAY, 28))), gap=0.55)

    def p_var_2(self, t):
        m = MathTex(r"A = \begin{bmatrix} 0 & I \\ G & 0 \end{bmatrix}", font_size=80, color=INK).move_to([-3.6, .2, 0])
        led = self.ledger(self.TX, callout("Velocity", CYAN, 28, head="I: derivative of position"), callout("Gravity gradient, 3 × 3", AMBER, 28, head="G: acceleration"), callout("Exercise of the lesson", OKAY, 28, head="Elements of G"), gap=0.6)
        self.show([m])
        t.at("The upper right block", led[0])
        t.at("The lower left block", led[1])
        t.at("The other two blocks", led[2])

    def p_var_3(self, t):
        b = [node(s, 3.5, 1.2, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("State", "6 equations", CYAN, -4.6, 1.6), ("Transition matrix", "36 equations", AMBER, -4.6, -.2), ("Integrator", "42 equations", OKAY, .6, .7))]
        self.show([b[0]])
        t.at("The state has six", b[1])
        t.at("so the integrator handles", link(b[0], b[2]), link(b[1], b[2]), b[2])
        t.at("The accuracy of the matrix", callout("Orbit: high accuracy. Matrix: less critical", CYAN, 28)(12.8).move_to([0, -2.0, 0]))

    def p_var_4(self, t):
        self.steps(t, (("", callout("Contributes to A, long derivatives, many errors", ERR, 28, head="Every force")), ("A simple alternative needs", eq(r"\Phi\,\mathbf e_i \approx \frac{\mathbf x(t;\,\mathbf x_0 + h\,\mathbf e_i) - \mathbf x(t;\,\mathbf x_0 - h\,\mathbf e_i)}{2h}", size=46, color=AMBER, cap="Finite differences, column i, step h")), ("This is also the", callout("Standard test for the analytical version", OKAY, 28))), gap=0.55)

    def p_var_5(self, t):
        P = Plot((-6.5, 6.6, -2.9, 2.4), (-5, 5), (-9, -2), "Step of the position, m (velocity: the same number in mm/s)", "Relative difference after one orbit", [-5, -3, -1, 1, 3, 5], [-8, -6, -4, -2], logx=True, logy=True)
        self.show([P])
        t.at("The plot shows", P.line(STEP, DIFF, CYAN, 5), P.dots(STEP, DIFF, CYAN, .08))
        t.at("With large steps", P.tag("curvature", 3e3, 1e-4, ERR, RIGHT, .1, 25).move_to([*P.at(1.2e3, 2e-4)[:2], 0]))
        t.at("With very small steps", P.tag("numerical error", 1e-3, 1e-5, ERR, RIGHT, .1, 25).move_to([*P.at(6e-3, 1e-4)[:2], 0]))
        t.at("In our case", P.line([1, 100], [5e-9, 5e-9], OKAY, 8), P.tag("8 digits", 10, 1e-7, OKAY, UP, .05, 25))

    def p_var_6(self, t):
        e = VGroup(Circle(radius=1.0, color=CYAN, fill_opacity=.18, stroke_width=4).move_to([-5.0, .2, 0]))
        f = Ellipse(width=3.6, height=2 * 2 / 3.6, color=AMBER, fill_opacity=.18, stroke_width=4).rotate(.5).move_to([-.9, .2, 0])
        led = self.ledger(self.TX, eq(r"\Phi^{T} J\,\Phi = J", size=52, color=CYAN, cap="Symplectic matrix"), eq(r"\det\Phi = 1", size=52, color=AMBER, cap="Consequence"), callout("Volume stays the same", OKAY, 28), gap=0.6)
        self.show([label("Motion without dissipation", INK, 26, weight="BOLD").move_to([-6.45, 2.35, 0], aligned_edge=LEFT)])
        t.at("the transition matrix is", led[0])
        t.at("One consequence is", led[1])
        t.at("A cloud of initial", e, arrow2(np.array([-3.8, .2, 0]), np.array([-2.8, .2, 0]), DIM, 5), f, led[2])

    def p_var_7(self, t):
        self.steps(t, (("", callout("Differs from 1 by 2 · 10⁻¹⁰ after one orbit", OKAY, 28, head="Determinant in our example")), ("The test takes one", callout("One line of code, detects many errors", CYAN, 28, head="Benefit")), ("because a wrong matrix", callout("A wrong matrix can also have the determinant 1", ERR, 28, head="Limit"))), gap=0.7)

    def p_var_8(self, t):
        self.steps(t, (("", callout("State and transition matrix in one integration", CYAN, 29)), ("The gravity gradient is", callout("Gravity gradient: the only nontrivial block", AMBER, 29)), ("Test the matrix with", callout("Test: finite differences and determinant", OKAY, 29))), self.KEY, 0.7)

    # -- 5 normal equations ---------------------------------------------------------------------------------------------------
    def p_norm_1(self, t):
        self.steps(t, (("", callout("Measurement − model, for all times", CYAN, 28, head="Residual vector y")), ("The linear model says", eq(r"\mathbf y_k = H_k\,\delta\mathbf x_0 + \boldsymbol\epsilon_k", size=52, color=INK, cap="Linear model with noise")), ("We search for", eq(r"\min\,\sum_k(\mathbf y_k - H_k\,\delta\mathbf x_0)^T W_k(\mathbf y_k - H_k\,\delta\mathbf x_0)", size=46, color=AMBER, cap="Criterion"))), gap=0.5)

    def p_norm_2(self, t):
        self.steps(t, (("", eq(r"W_k = R_k^{-1} = \begin{bmatrix}1/\sigma_\rho^2 & 0\\ 0 & 1/\sigma_{\dot\rho}^2\end{bmatrix}", size=50, color=AMBER, cap="Weight matrix, independent measurements")), ("A precise measurement gets", callout("Precise measurement: large weight", CYAN, 28)), ("For our values", callout("2 cm/s counts as much as 10 m", OKAY, 28, head="Example"))), gap=0.6)

    def p_norm_3(self, t):
        self.steps(t, (("", eq(r"\Lambda\,\delta\hat{\mathbf x}_0 = \sum_k H_k^T W_k\,\mathbf y_k", size=54, color=AMBER, cap="Normal equations")), ("On the left is", eq(r"\Lambda = \sum_k H_k^T W_k H_k", size=54, color=CYAN, cap="6 × 6 matrix")), ("The solution is the", callout("Solution: correction of the state at the epoch", OKAY, 28))), gap=0.5)

    def p_norm_4(self, t):
        self.steps(t, (("", callout("Every measurement adds its contribution", CYAN, 28, head="Information matrix Λ")), ("It depends on the geometry", callout("Geometry, times, accuracy of the sensors", OKAY, 28, head="Depends on")), ("It doesn't contain", callout("Measured values", AMBER, 28, head="Doesn't depend on")), ("so it can be calculated", label("Can be calculated before the first pass", DIM, 28))), gap=0.42)

    def p_norm_5(self, t):
        self.steps(t, (("", callout("Kilometres and kilometres per second", CYAN, 28, head="Different sizes")), ("the scaled matrix H", callout("About 2 · 10⁶ with two passes", AMBER, 28, head="Condition number of H")), ("Its square appears", callout("The square: about 4 · 10¹²", ERR, 28, head="Normal equations"))), gap=0.7)

    def p_norm_6(self, t):
        tab = self._table(["Double precision, 16 digits", "Reliable digits"], [["Normal equations", "3 to 4"], ["QR or singular values of H", "about 10"]], align="lr", size=29, dy=1.1, width=12.4, colors={0: ERR, 1: OKAY}, at=(-6.2, 2.0))
        assert 3 < 16 - 2 * np.log10(1.9e6) < 4 and 9.5 < 16 - np.log10(1.9e6) < 10
        self.show([tab.head, tab.r[0]])
        t.at("The Q R decomposition", tab.r[1])
        t.at("Scaling the unknowns", callout("Scale the unknowns to a similar size", CYAN, 28)(12.4).move_to([0, -1.9, 0]))

    def p_norm_7(self, t):
        self.steps(t, (("", callout("All measurements in one 6 × 6 matrix", CYAN, 29)), ("The weights are", callout("Weights: inverse variances", AMBER, 29)), ("The information matrix is", callout("Information doesn't depend on the measured values", INK, 29)), ("Solve the system with", callout("Weak geometry: orthogonal decomposition", OKAY, 29))), self.KEY, 0.45)

    # -- 6 differential correction --------------------------------------------------------------------------------------------
    def p_iter_1(self, t):
        b = [node(s, 3.8, 1.25, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("State at the epoch", "estimate", CYAN, -4.2, 1.2), ("Integration", "orbit and Φ", INK, 3.4, 1.2), ("Residuals, partials", "for all measurements", AMBER, 3.4, -1.4), ("Linear solution", "correction", OKAY, -4.2, -1.4))]
        self.show([b[0]])
        t.at("integrate the orbit", link(b[0], b[1]), b[1])
        t.at("calculate new residuals", link(b[1], b[2]), b[2])
        t.at("Then we solve again", link(b[2], b[3]), b[3])
        t.at("This loop is", link(b[3], b[0], "correct", side=RIGHT))

    def p_iter_2(self, t):
        self.steps(t, (("", eq(r"\mathrm{RMS} = \sqrt{\frac{1}{2m}\sum_{k=1}^{m}\mathbf y_k^T W_k\,\mathbf y_k}", size=44, color=AMBER, cap="Weighted root mean square, m measurement times")), ("When its relative change", callout("Relative change below a limit", OKAY, 28, head="Stop")), ("Vallado recommends this", callout("Corrections rarely become exactly zero", CYAN, 28, head="Reason"))), gap=0.42)

    def p_iter_3(self, t):
        P = Plot(self.FIG, (0, 5), (-1, 5), "Corrections", "Weighted RMS", range(6), range(-1, 6), logy=True)
        led = self.ledger(self.TX, callout("12 000", ERR, 28, head="Initial estimate"), callout("0.99", OKAY, 28, head="After 5 corrections"), callout("Residuals as small as the noise", CYAN, 28), gap=0.6)
        self.show([P])
        t.at("With the initial estimate", P.dots([0], [RMS2[0]], AMBER, .11), led[0])
        t.at("The next values are", P.line(range(6), RMS2, AMBER, 4), P.dots(range(6), RMS2, AMBER, .11))
        t.at("After five corrections", P.line([0, 5], [1, 1], OKAY, 4, dash=True), led[1], led[2])

    def p_iter_4(self, t):
        P = Plot(self.FIG, (0, 5), (1, 5), "Corrections", "Position error, m", range(6), range(1, 6), logy=True)
        led = self.ledger(self.TX, callout("2.4 km", CYAN, 28, head="Initial estimate"), callout("32 km", ERR, 28, head="First correction"), callout("133 m", OKAY, 28, head="Result"), gap=0.6)
        self.show([P])
        t.at("It starts at two", P.dots([0], [ERR2[0]], CYAN, .11), led[0])
        t.at("after the first correction", P.line([0, 1], ERR2[:2], CYAN, 4), P.dots([1], [ERR2[1]], ERR, .13), led[1])
        t.at("Then it falls to", P.line(range(1, 6), ERR2[1:], CYAN, 4), P.dots(range(2, 6), ERR2[2:], CYAN, .11), led[2])

    def p_iter_5(self, t):
        self.steps(t, (("", callout("Seldom more than 6 or 7 iterations", OKAY, 28, head="Good initial estimate")), ("If the initial estimate", callout("Divergence or a wrong orbit", ERR, 28, head="Too far away")), ("In our example with", callout("Three times the initial error: divergence", AMBER, 28, head="Example, two passes"))), gap=0.7)

    def p_iter_6(self, t):
        tt, X = flight(13.2)
        y = EPOCH.copy()
        a = y[:3] / np.linalg.norm(y[:3])
        c = np.cross(y[:3], y[3:])
        c /= np.linalg.norm(c)
        Q = np.array([a, np.cross(c, a), c])
        y += np.r_[Q.T @ [1.0, -2.0, .8], Q.T @ [.008, .006, -.005]]
        q = np.linalg.norm(solve_ivp(force, (0, tt[-1]), y, method="DOP853", rtol=1e-10, atol=1e-9).y[:3, -1] - X[-1, :3])
        assert 950 < q < 1050, q
        self.steps(t, (("", callout("All four passes at once: divergence", ERR, 28, head="More data, harder start")), ("Until the third pass", callout("1000 km after 13 h", AMBER, 28, head="Error of the initial estimate")), ("the linear model is", callout("Outside the range of the linear model", CYAN, 28))), gap=0.7)

    def p_iter_7(self, t):
        b = [node(s, 3.7, 1.25, c, sub=u, at=(x, 1.0, 0), size=24) for s, u, c, x in (("2 passes", "5 corrections", CYAN, -4.6), ("3 passes", "3 corrections", AMBER, 0), ("4 passes", "2 corrections", OKAY, 4.6))]
        self.show([label("Extension of the arc", INK, 28, weight="BOLD").move_to([-6.45, 2.35, 0], aligned_edge=LEFT)])
        t.at("We fit the first", b[0])
        t.at("use the result as", link(b[0], b[1]), b[1])
        t.at("then for all four", link(b[1], b[2]), b[2])
        t.at("it also shows immediately", callout("Shows when a new pass doesn't fit to the old ones", CYAN, 28)(12.9).move_to([0, -1.2, 0]))

    def p_iter_8(self, t):
        self.steps(t, (("", callout("Diverges even with a good initial estimate", ERR, 28, head="First pass alone")), ("The pass supplies", callout("30 numbers, but only 7 min and one station", CYAN, 28, head="Data")), ("Some combinations of", callout("Some combinations have almost no influence", AMBER, 28, head="Unknowns")), ("The formal uncertainty of", label("Formal position uncertainty: more than 400 km", INK, 28))), gap=0.42)

    def p_iter_9(self, t):
        self.steps(t, (("", callout("Repeat until the weighted residuals stop changing", CYAN, 29)), ("It needs an initial", callout("Initial estimate inside the region of convergence", AMBER, 29)), ("Extend the arc step", callout("Extend the arc step by step", OKAY, 29))), self.KEY, 0.7)

    # -- 7 covariance ---------------------------------------------------------------------------------------------------------
    def p_cov_1(self, t):
        self.steps(t, (("", eq(r"P_0 = \Lambda^{-1}", size=62, color=AMBER, cap="Covariance of the estimated state")), ("Its diagonal contains", callout("Diagonal: variances, other entries: correlations", CYAN, 28)), ("The square root of", eq(r"\sigma_{\mathrm{pos}} = \sqrt{P_{11} + P_{22} + P_{33}}", size=48, color=OKAY, cap="Total position uncertainty"))), gap=0.55)

    def p_cov_2(self, t):
        tab = self._table(["Data", "Arc", "Total position uncertainty"], [["2 passes", "1.7 h", "152 m"], ["3 passes", "13.3 h", "3.2 m"], ["4 passes", "14.9 h", "2.5 m"]], align="lrr", size=29, dy=1.0, width=12.6, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-6.3, 2.2))
        self.show([tab.head])
        t.at("one hundred and fifty-two", tab.r[0])
        t.at("After three passes", tab.r[1])
        t.at("after four passes", tab.r[2])
        t.at("The long time base", callout("Long time base: precise orbital period", CYAN, 28)(12.6).move_to([0, -2.4, 0]))

    def p_cov_3(self, t):
        assert abs(151.8 / 47.8 - 10 ** .5) < .05
        tab = self._table(["First two passes", "Measurement times", "Position uncertainty"], [["Every 30 s", "27", "152 m"], ["Every 3 s", "266", "48 m"]], align="lrr", size=29, dy=1.1, width=12.6, colors={0: CYAN, 1: AMBER}, at=(-6.3, 2.0))
        self.show([tab.head])
        t.at("If the station measures", *tab.r)
        t.at("so roughly by", callout("10 times the data: factor √10 ≈ 3.2", OKAY, 28)(12.6).move_to([0, -1.9, 0]))

    def p_cov_4(self, t):
        tab = self._table(["Data of the first 1.7 h", "Position uncertainty"], [["52° north, two passes", "152 m"], ["and 35° south, one pass", "2.5 m"]], align="lr", size=29, dy=1.1, width=12.4, colors={0: CYAN, 1: OKAY}, at=(-6.2, 2.0))
        self.show([callout("A second station, southern hemisphere, 20° further east", AMBER, 28)(12.4).move_to([0, -1.9, 0])])
        t.at("It sees the satellite", tab.head, tab.r[0])
        t.at("With this single pass", tab.r[1])

    def p_cov_5(self, t):
        self.steps(t, (("", callout("No measured value was used", CYAN, 28, head="All these numbers")), ("The covariance depends", callout("Geometry, times, assumed noise", AMBER, 28, head="Covariance")), ("It answers how many", callout("Number of stations and passes, before any hardware", OKAY, 28, head="Mission planning"))), gap=0.7)

    def p_cov_6(self, t):
        c = np.array([-3.5, 0, 0])
        led = self.ledger(self.TX, callout("Axes of the ellipsoid", CYAN, 28, head="Eigenvectors"), callout("Square roots: lengths", OKAY, 28, head="Eigenvalues"), callout("Weak observability", ERR, 28, head="Very long axis"), gap=0.6)
        w = .42
        u, v = np.array([np.cos(w), np.sin(w), 0]), np.array([-np.sin(w), np.cos(w), 0])
        self.show([Ellipse(width=5.4, height=1.5, color=INK, fill_opacity=.12, stroke_width=4).rotate(w).move_to(c)])
        t.at("Its eigenvectors give", arrow2(c, c + 2.7 * u, ERR, 6), arrow2(c, c + .75 * v, CYAN, 6), led[0])
        t.at("the square roots of", led[1])
        t.at("A very long axis", led[2])
        t.at("In the project you", label("Schematic. Direction: see the project", DIM, 24).move_to([-3.5, -2.3, 0]))

    def p_cov_7(self, t):
        tab = self._table(["Four passes", "Position uncertainty"], [["At the epoch", "2.5 m"], ["After 1 day", "6 m"], ["After 2 days", "12 m"]], align="lr", size=28, dy=.95, width=6.5, colors={0: OKAY, 1: CYAN, 2: AMBER}, at=(-6.45, 2.1))
        e = eq(r"P(t) = \Phi\,P_0\,\Phi^T", size=48, color=AMBER, cap="Covariance at a later time")(5.4).move_to([.95, 1.6, 0], aligned_edge=LEFT)
        self.show([e])
        t.at("In our example with", tab)
        t.at("This prediction considers", callout("Only the error of the initial state, forces assumed exact", ERR, 28)(12.9).move_to([0, -2.4, 0]))

    def p_cov_8(self, t):
        self.steps(t, (("", callout("Covariance = inverse of the information matrix", CYAN, 29)), ("Long arcs and additional", callout("Long arcs and more stations help most", OKAY, 29)), ("It can be calculated", callout("Without data: good for planning, careful with trust", AMBER, 29))), self.KEY, 0.7)

    # -- 8 consistency --------------------------------------------------------------------------------------------------------
    def p_real_1(self, t):
        self.steps(t, (("", label("Weighted root mean square after convergence", INK, 28, weight="BOLD")), ("it is close to", callout("Expected for correct noise and force models", OKAY, 28, head="About 1")), ("In our example with", callout("0.99", CYAN, 28, head="Example, four passes")), ("A much larger value", callout("Model or assumed accuracy is wrong", ERR, 28, head="Much larger than 1"))), gap=0.5)

    def p_real_2(self, t):
        tab = self._table(["Fit without the flattening, two passes", "Value"], [["Weighted RMS", "16"], ["Formal position uncertainty", "76 m"], ["Real position error", "82 km"]], align="lr", size=29, dy=1.0, width=12.4, colors={0: AMBER, 1: CYAN, 2: ERR}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("the weighted root mean", tab.r[0])
        t.at("The formal uncertainty", tab.r[1])
        t.at("The real error", tab.r[2])
        t.at("The result fits badly", callout("Reject the result", ERR, 28)(12.4).move_to([0, -2.4, 0]))

    def p_real_3(self, t):
        self.steps(t, (("", callout("Repeat the fit with new noise", CYAN, 28, head="Simulation")), ("calculate the normalised estimation", eq(r"\epsilon = \mathbf e^T P_0^{-1}\,\mathbf e,\quad \mathbf e = \hat{\mathbf x}_0 - \mathbf x_{0}", size=50, color=AMBER, cap="Normalised estimation error squared")), ("the values follow", callout("Chi-square distribution, 6 degrees of freedom, mean 6", OKAY, 28, head="Covariance correct"))), gap=0.55)

    def p_real_4(self, t):
        n = np.array(NEES)
        assert n.sum() + 1 == 1000                                                             # one value lies outside of the plot
        P = Plot(self.FIG, (0, 24), (0, 300), "Normalised error squared", "Fits", [0, 4, 8, 12, 16, 20, 24], [0, 100, 200, 300])
        bars = VGroup(*[Polygon(P.at(2 * k + .1, 0), P.at(2 * k + 1.9, 0), P.at(2 * k + 1.9, v), P.at(2 * k + .1, v), color=CYAN, stroke_width=2, fill_opacity=.35) for k, v in enumerate(n[:12]) if v])
        x = np.linspace(0, 24, 100)
        led = self.ledger(self.TX, callout("6.1, theory 6", CYAN, 28, head="Mean value"), callout("94 %, theory 95 %", AMBER, 28, head="Below 12.6"), callout("Covariance consistent", OKAY, 28, head="Result"), gap=0.6)
        self.show([P, bars])
        t.at("together with the theoretical", P.line(x, 2000 * x ** 2 * np.exp(-x / 2) / 16, AMBER, 5))
        t.at("The mean value is", led[0])
        t.at("With a correct covariance", P.line([12.6, 12.6], [0, 200], DIM, 3, dash=True), led[1])
        t.at("Both deviations are", led[2])

    def p_real_5(self, t):
        self.steps(t, (("", callout("Gravity, flattening and drag", CYAN, 28, head="Simulated truth")), ("but not to the", callout("Gravity and flattening only", AMBER, 28, head="Model of the fit")), ("The deceleration is", callout("6.5 · 10⁻⁸ m/s²", INK, 28, head="Drag")), ("The iteration converges without", label("The iteration converges without a warning", ERR, 28))), gap=0.42)

    def p_real_6(self, t):
        r = np.array(RES_DRAG)
        assert len(r) == len(RES_OK) == 56
        P = Plot(self.FIG, (0, 57), (-6, 8), "Number of the measurement", "Range rate residual / σ", [1, 16, 28, 43, 56], [-6, -3, 0, 3, 6])
        k = np.arange(1, 57)
        led = self.ledger(self.TX, callout("2.1", AMBER, 28, head="Weighted RMS"), callout("15 m, expected 2.5 m", CYAN, 28, head="Error at the epoch"), callout("2 km, expected 12 m", ERR, 28, head="Error after 2 days"), gap=0.6)
        self.show([P, P.dots(k, RES_OK, DIM, .06), P.dots(k, r, AMBER, .08), led[0], label("amber: drag missing, grey: complete model", DIM, 21).move_to([-2.9, 1.72, 0])])
        t.at("the position error at", led[1])
        t.at("After two days", led[2])

    def p_real_7(self, t):
        tab = self._table(["Three passes", "No bias", "Bias of 20 m"], [["Weighted RMS", "0.9", "1.4"], ["Position error", "2 m", "12 m"]], align="lrr", size=29, dy=1.1, width=12.4, colors={0: CYAN, 1: AMBER}, at=(-6.2, 2.0))
        self.show([tab.head])
        t.at("the weighted root mean", tab.r[0])
        t.at("but the position error", tab.r[1])
        t.at("The orbit has absorbed", callout("The orbit absorbs a part of the bias", ERR, 28)(12.4).move_to([0, -1.7, 0]))
        t.at("Look at the residuals", callout("Check the residuals of each pass", OKAY, 28)(12.4).move_to([0, -2.6, 0]))

    def p_real_8(self, t):
        self.steps(t, (("", label("Remedies", INK, 28, weight="BOLD")), ("Missing forces can", callout("Add the missing forces", CYAN, 28, head="Model")), ("Uncertain quantities, such", callout("Drag coefficient or bias, if the data are sufficient", AMBER, 28, head="Estimate more parameters")), ("an independent orbit", callout("Navigation receiver or laser ranging", OKAY, 28, head="Independent orbit"))), gap=0.5)

    def p_real_9(self, t):
        self.steps(t, (("", callout("Realistic noise and force models", CYAN, 29)), ("Check the weighted root", callout("Check the RMS, patterns and the next pass", OKAY, 29)), ("A small formal uncertainty", callout("Small formal uncertainty: no proof of accuracy", ERR, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("State at the epoch from all measurements of an arc", CYAN, 28, head="Task")), ("The state transition matrix", callout("Transition matrix and measurement partials", AMBER, 28, head="Connection")), ("The matrix is integrated", callout("Integrated with the orbit, tested with finite differences", OKAY, 28, head="Calculation"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Normal equations, correction, repetition", CYAN, 28, head="Iteration")), ("It needs a good", callout("Good initial estimate, sufficient geometry", AMBER, 28, head="Conditions")), ("A step-by-step extension", callout("Extend the arc step by step", OKAY, 28, head="Procedure"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Inverse of the information matrix", CYAN, 28, head="Covariance")), ("Whether it is realistic", callout("Realistic only with correct models", AMBER, 28, head="Condition")), ("so test it with", callout("Residuals, simulations, new data", OKAY, 28, head="Test"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Gravity gradient, transition matrix, partials, batch fit", CYAN, 28, head="Lesson")), ("The next lecture is", callout("Relative motion, Monte Carlo of a rendezvous", OKAY, 28, head="Lecture 8.5"))), gap=0.9)
