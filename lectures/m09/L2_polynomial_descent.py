"""m09.L2 Powered descent guidance: the pictures (script: L2_polynomial_descent.script.md).

The profiles come from L2_profiles.csv and L2_times.csv. The file holds neither the coefficients of the two guidance laws nor a solver,
because they are exercises of the course.

Not shown: the coefficients of both laws, the initial acceleration as a vector, the profile with a constant error of the thrust, the
velocity change of a hover as a formula, the integral of a linear profile that changes its sign."""

from functools import lru_cache
from pathlib import Path

from manim import Polygon

from adcs_academy.lecture_pro import *  # noqa: F403

G, AMAX, AMIN = 1.62, 5.0, 2.0                                                                                    # m/s²
R0, V0, GATE, VGATE, T = np.array([3200., 2400]), np.array([-80., -55]), np.array([0, 25.]), np.array([0, -1.]), 57.5


@lru_cache
def case(k):
    """t, horizontal and vertical thrust acceleration, distance, altitude."""
    d = np.loadtxt(Path(__file__).with_name("L2_profiles.csv"), delimiter=",")
    return d[d[:, 0] == k][:, 1:].T


@lru_cache
def times():
    return np.loadtxt(Path(__file__).with_name("L2_times.csv"), delimiter=",").T


def size(k):
    d = case(k)
    return np.hypot(d[1], d[2])


def tilt(k):
    d = case(k)
    return np.degrees(np.arctan2(d[1], d[2]))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 9   Guidance   |   Lecture 2", CYAN, 24), para("Powered descent guidance", 13, 40, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.4, 1.0, c, at=(x, -.8, 0), size=24) for s, c, x in (("Moon", CYAN, -4.6), ("Mars", AMBER, 0), ("Rocket stages", OKAY, 4.6))]
        self.show([head])
        t.at("landings on the Moon", b[0])
        t.at("on Mars", b[1])
        t.at("the return of rocket", b[2])

    def p_open_2(self, t):
        tab = self._table(["", "Ascent", "Landing"], [["Position", "altitude", "all components"], ["Velocity", "all components", "all components"], ["Command", "direction", "direction, magnitude"]], align="lll", size=29, dy=1.0, width=12.4, colors={}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("The orbit could be", tab.r[0], tab.r[1])
        t.at("so the guidance now", tab.r[2])

    def p_open_3(self, t):
        self.steps(t, (("", callout("Command from state, target and remaining time", CYAN, 28, head="Closed form")), ("Laws of this kind", callout("Apollo landings, new vehicles", AMBER, 28, head="Use")), ("because they are simple", callout("Simple, robust, nearly optimal in propellant", OKAY, 28, head="Reasons"))), gap=0.7)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Ascent guidance, velocity change, feedback control", CYAN, 27, head="Assumed (modules 7 and 8, lecture 9.1)")), ("Two derivations are", label("Your own work", AMBER, 28, weight="BOLD")), ("They supply the numerical", bullet("Coefficients of both guidance laws", size=28))), gap=0.65)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one describes", "Section two defines", "Section three introduces", "section four the", "Section five uses", "Section six prescribes", "Section seven selects", "section eight examines"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("two error vectors", bullet("Two error vectors, structure of the law", size=28)), ("You can explain why", bullet("Feedback, behaviour before the end", size=28)), ("You can select the", bullet("Selection of the time-to-go", size=28)), ("you can name the", bullet("Constraints that aren't guaranteed", size=28))), self.WIDE, 0.5)

    # -- 1 phases -------------------------------------------------------------------------------------------------------------
    def _phases(self):
        return self._table(["Phase", "Objective", "Planned altitude", "Duration"], [["Braking", "reduce the orbital velocity", "15 km to 2.3 km", "8 min 26 s"], ["Approach", "view of the landing area", "2.3 km to 150 m", "1 min 40 s"], ["Landing", "reach the surface", "150 m to 0", "1 min 48 s"]], align="lllr", size=26, dy=1.0, width=13.0, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-6.5, 2.0))

    def p_phase_1(self, t):
        self.steps(t, (("", label("Apollo 11", CYAN, 28, weight="BOLD")), ("The braking phase reduced", callout("Reduce the orbital velocity efficiently", CYAN, 28, head="Braking")), ("The approach phase gave", callout("View of the landing area", AMBER, 28, head="Approach")), ("The landing phase brought", callout("To the surface", OKAY, 28, head="Landing"))), gap=0.42)

    def p_phase_2(self, t):
        assert abs(48814 * .3048 - 14.9e3) < 50 and abs(5375 / 6775 - .79) < .005 and round(512 * .3048) == 156
        tab = self._phases()
        self.show([tab.head])
        t.at("The braking phase began", tab.r[0])
        t.at("It needed almost", callout("Braking: 79 % of the total velocity change", CYAN, 28)(12.8).move_to([0, -2.45, 0]))
        t.at("The approach phase took", tab.r[1], tab.r[2])

    def p_phase_3(self, t):
        self.steps(t, (("", callout("Maximum thrust, efficient", CYAN, 28, head="Most of the braking phase")), ("In the last two", callout("Throttled", AMBER, 28, head="Last two minutes")), ("Only then could the", callout("Final position and velocity controlled", OKAY, 28, head="Purpose"))), gap=0.7)

    def p_phase_4(self, t):
        n = [node(s, 3.6, 1.2, c, sub=u, at=(x, .7, 0), size=25) for s, u, c, x in (("Braking", "targets 1", CYAN, -4.6), ("Approach", "targets 2", AMBER, 0), ("Vertical descent", "velocity only", OKAY, 4.6))]
        self.show([n[0], n[1], callout("Quadratic acceleration, only the targets differ", CYAN, 28, head="Same guidance law")(12.8).move_to([0, -1.2, 0])])
        t.at("When the remaining time", link(n[0], n[1]), label("60 s", DIM, 22).move_to([-2.3, 1.05, 0]))
        t.at("A complex trajectory", n[2], link(n[1], n[2]))

    def p_phase_5(self, t):
        P, d = self._path(), case(1)
        led = self.ledger(self.TX, callout("Approach", CYAN, 28, head="Segment"), callout("Slightly above the landing site", AMBER, 28, head="Gate"), callout("Vertical, simpler law", OKAY, 28, head="After the gate"), gap=0.6)
        self.show([P, P.line(d[3], d[4], CYAN, 5), led[0]])
        t.at("The target of the", P.dots([0], [25], AMBER, .12), P.tag("gate", 0, 25, AMBER, UP, .2, 24), led[1])
        t.at("A simpler law then", led[2])

    def p_phase_6(self, t):
        self.steps(t, (("", callout("Phases with their own objectives", CYAN, 28)), ("The same guidance law", callout("Same guidance law, different targets", AMBER, 28)), ("The target contains", callout("Target: position, velocity and time", OKAY, 28))), self.KEY, 0.7)

    # -- 2 model --------------------------------------------------------------------------------------------------------------
    def _path(self, w=7.9, yr=(0, 2500), xr=(-100, 3300)):
        return Plot((-6.5, -6.5 + w, -2.7, 2.4), xr, yr, "Distance to the landing site, m", "Altitude, m", [0, 1000, 2000, 3000], [0, 500, 1000, 1500, 2000, 2500])

    def p_model_1(self, t):
        led = self.ledger(self.TX, callout("Fixed to the landing site", CYAN, 28, head="Axes"), callout("Flat", DIM, 28, head="Ground"), callout("Constant vector", AMBER, 28, head="Gravity"), gap=0.6)
        o = np.array([-3.2, -1.2, 0])
        self.show([Polygon([-6.6, -2.4, 0], [-.6, -2.4, 0], [1.1, -.2, 0], [-4.4, -.2, 0], color="#5c6878", fill_color="#1b2533", fill_opacity=1, stroke_width=2), Dot(o, .1, color=INK), led[0]])
        t.at("The first two axes", arrow2(o, o + RIGHT * 2.2, CYAN, 6), arrow2(o, o + np.array([.95, .75, 0]), CYAN, 6), MathTex("1", font_size=36, color=CYAN).move_to(o + np.array([2.45, 0, 0])), MathTex("2", font_size=36, color=CYAN).move_to(o + np.array([1.2, .85, 0])))
        t.at("the third axis points", arrow2(o, o + UP * 2.6, CYAN, 6), MathTex("3", font_size=36, color=CYAN).move_to(o + np.array([-.3, 2.5, 0])))
        t.at("At this scale", led[1])
        t.at("gravity is a constant", arrow2([-5.4, 2.0, 0], [-5.4, .8, 0], AMBER, 6), MathTex(r"\mathbf g", font_size=38, color=AMBER).move_to([-5.0, 1.4, 0]), led[2])

    def p_model_2(self, t):
        self.steps(t, (("", eq(r"\ddot{\mathbf r} = \mathbf a + \mathbf g", size=60, color=AMBER, cap="Point mass: thrust acceleration plus gravity")), ("The guidance commands the", callout("Thrust acceleration a = thrust / mass", CYAN, 28, head="Command")), ("The thrust follows afterwards", callout("Present mass × command", OKAY, 28, head="Thrust"))), gap=0.6)

    def p_model_3(self, t):
        n = [node(s, 3.6, 1.2, c, at=(x, y, 0), size=25) for s, c, x, y in (("Command a", AMBER, -4.4, .3), ("Attitude", CYAN, 1.8, 1.4), ("Throttle setting", OKAY, 1.8, -.8))]
        self.show([callout("Engine fixed to the vehicle, small gimbal angle", DIM, 27)(12.8).move_to([0, -2.4, 0]), n[0]])
        t.at("The direction of the", n[1], link(n[0].box.get_right(), n[1].box.get_left(), via=[(-1.4, .3), (-1.4, 1.4)]), label("direction", DIM, 23).move_to([-2.2, 1.4, 0]))
        t.at("Its magnitude determines", n[2], link(n[0].box.get_right(), n[2].box.get_left(), via=[(-1.4, .3), (-1.4, -.8)]), label("magnitude", DIM, 23).move_to([-2.3, -.8, 0]))

    def p_model_4(self, t):
        P = self._path()
        led = self.ledger(self.TX, callout("2400 m", CYAN, 28, head="Altitude"), callout("3200 m", CYAN, 28, head="Distance"), callout("80 horizontal, 55 down", AMBER, 28, head="Velocity, m/s"), gap=0.6)
        p = P.at(*R0)
        self.show([P])
        t.at("The segment begins", P.dots([R0[0]], [R0[1]], CYAN, .12), led[0], led[1])
        t.at("The lander approaches", arrow2(p, p + np.array([-1.6, -1.1 * 1.15, 0]), AMBER, 6), led[2])

    def p_model_5(self, t):
        assert 20e3 / 4000 == AMAX and round(AMAX / G) == 3
        tab = self._table(["Quantity", "Value"], [["Altitude of the gate", "25 m"], ["Velocity at the gate", "1 m/s downwards"], ["Mass", "4000 kg"], ["Largest thrust", "20 kN"], ["Largest acceleration", "5 m/s²"]], align="lr", size=29, dy=.82, width=11.0, colors={4: AMBER}, at=(-5.5, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("with a downward velocity", tab.r[1])
        t.at("The mass is four", tab.r[2])
        t.at("the engine delivers", tab.r[3])
        t.at("The largest thrust acceleration", tab.r[4])

    def p_model_6(self, t):
        self.steps(t, (("", eq(r"\Delta v = \int_0^{t_f} |\mathbf a(t)|\,dt", size=56, color=AMBER, cap="Measure of the propellant")), ("It isn't the difference", callout("Not the difference of the velocities", ERR, 28)), ("Thrust that only holds", callout("Thrust against gravity counts too", CYAN, 28))), gap=0.6)

    def p_model_7(self, t):
        self.steps(t, (("", callout("Position and velocity relative to the landing site", CYAN, 28)), ("The command is", callout("Command: thrust acceleration, constant gravity", AMBER, 28)), ("The initial state", callout("Given: initial state, final state, flight time", OKAY, 28))), self.KEY, 0.7)

    # -- 3 zero-effort errors -------------------------------------------------------------------------------------------------
    def p_zero_1(self, t):
        self.steps(t, (("", callout("Difference between state and target", DIM, 28, head="Natural answer")), ("But the vehicle moves", callout("Vehicle moves, gravity acts", ERR, 28, head="Not sufficient")), ("A more useful question", callout("Where at the final time without thrust?", OKAY, 28, head="Better question"))), gap=0.7)

    def _sketch(self):
        s = np.linspace(0, 1, 60)
        a, b, c = np.array([-6.0, 2.0, 0]), np.array([-2.7, -.9, 0]), np.array([.4, -2.4, 0])
        fall = [np.array([a[0] + (c[0] - a[0]) * u, a[1] - .6 * u - (a[1] - .6 - c[1]) * u * u, 0]) for u in s]
        return a, b, c, VMobject(color=DIM, stroke_width=4).set_points_as_corners(fall)

    def p_zero_2(self, t):
        a, b, c, f = self._sketch()
        led = self.ledger(self.TX, callout("Ballistic trajectory", DIM, 28, head="Prediction"), eq(r"\mathbf{z}_r = \mathbf r_f - \mathbf r_{\mathrm{pred}}", size=46, color=AMBER, cap="Zero-effort miss"), gap=0.8)
        self.show([DashedVMobject(f, num_dashes=30), Dot(a, .13, color=CYAN), label("now", CYAN, 23).next_to(a, UP, .12), Dot(b, .13, color=OKAY), label("target", OKAY, 23).next_to(b, LEFT, .2), led[0]])
        t.at("The difference between", Dot(c, .11, color=DIM), arrow2(c, b, AMBER, 7), label("zero-effort miss", AMBER, 23).move_to([-2.2, -2.2, 0]), led[1])

    def p_zero_3(self, t):
        self.steps(t, (("", eq(r"\mathbf z_v = \mathbf v_f - \mathbf v_{\mathrm{pred}}", size=56, color=AMBER, cap="Zero-effort velocity error")), ("Gravity also changes", eq(r"\mathbf v_{\mathrm{pred}} = \mathbf v + \mathbf g\,t_{go}", size=52, color=INK, cap="Velocity without thrust")), ("this effect is included", callout("Gravity is included in the prediction", OKAY, 28))), gap=0.6)

    def p_zero_4(self, t):
        z = GATE - (R0 + V0 * T + np.array([0, -G]) * T * T / 2)
        h = (V0[1] + np.sqrt(V0[1] ** 2 + 2 * G * R0[1])) / G
        assert round(z[0]) == 1400 and round(z[1]) == 3466 and 30 < abs(h) < 30.5, (z, h)
        P = Plot((-6.5, 1.4, -2.7, 2.4), (-1600, 3400), (-3600, 2600), "Distance, m", "Altitude, m", [-1000, 0, 1000, 2000, 3000], [-3000, -2000, -1000, 0, 1000, 2000])
        s = np.linspace(0, T, 80)
        x, y = R0[0] + V0[0] * s, R0[1] + V0[1] * s - G * s * s / 2
        led = self.ledger(self.TX, callout("After 30 s", ERR, 28, head="Impact without thrust"), callout("1400 m beyond and 3466 m below", AMBER, 28, head="Miss after 57.5 s"), gap=0.8)
        self.show([P, P.line([-1600, 3400], [0, 0], "#5c6878", 5), P.dots([R0[0], 0], [R0[1], 25], CYAN, .1), P.tag("target", 0, 25, CYAN, UP, .12, 23)])
        t.at("would hit the ground", P.line(x, y, DIM, 4, dash=True), P.dots([R0[0] + V0[0] * abs(h)], [0], ERR, .1), led[0])
        t.at("It lies one thousand", P.dots([x[-1]], [y[-1]], AMBER, .1), arrow2(P.at(x[-1], y[-1]), P.at(-60, -120), AMBER, 5), led[1])

    def p_zero_5(self, t):
        self.steps(t, (("", callout("All information that the guidance needs", CYAN, 28, head="Two vectors")), ("If both are zero", callout("Target reached without thrust", OKAY, 28, head="Both zero")), ("A law that uses", callout("Commands nothing that would happen anyway", AMBER, 28, head="Consequence"))), gap=0.7)

    def p_zero_6(self, t):
        self.steps(t, (("", callout("Contained in both vectors", CYAN, 28, head="Time-to-go")), ("The effect of gravity", callout("Grows with the square of the time", AMBER, 28, head="Gravity in the position")), ("An error in the", callout("Changes the command immediately", ERR, 28, head="Error in the time"))), gap=0.7)

    def p_zero_7(self, t):
        self.steps(t, (("", callout("Errors at the final time without further thrust", CYAN, 28)), ("They follow from", callout("From a ballistic prediction", AMBER, 28)), ("They contain the state", callout("Contain state, target, gravity and time-to-go", OKAY, 28))), self.KEY, 0.7)

    # -- 4 law ----------------------------------------------------------------------------------------------------------------
    def p_law_1(self, t):
        self.steps(t, (("", callout("Many thrust profiles lead to the target", CYAN, 28)), ("The classical choice is", eq(r"J = \tfrac12\int_0^{t_f} \mathbf a^T \mathbf a\;dt", size=54, color=AMBER, cap="Minimum energy, minimum control effort")), ("The flight time is", callout("Fixed at first", DIM, 28, head="Flight time"))), gap=0.55)

    def p_law_2(self, t):
        tab = self._table(["Quantity", "Function of time"], [["Thrust acceleration", "linear"], ["Velocity", "quadratic"], ["Position", "third degree"]], align="ll", size=30, dy=1.0, width=12.0, colors={0: AMBER}, at=(-6.0, 2.2))
        self.show([tab.head])
        t.at("Each component of the", tab.r[0])
        t.at("The velocity is then", tab.r[1])
        t.at("the position is a polynomial", tab.r[2])
        t.at("Because of this", callout("Polynomial guidance", OKAY, 28)(12.0).move_to([0, -2.45, 0]))

    def p_law_3(self, t):
        self.steps(t, (("", callout("Initial value and slope", AMBER, 28, head="Two coefficients for each axis")), ("There are also two", callout("Final position and final velocity", CYAN, 28, head="Two conditions for each axis")), ("The coefficients therefore", callout("Two linear equations, no iteration, axes separate", OKAY, 28, head="Solution"))), gap=0.7)

    def p_law_4(self, t):
        self.steps(t, (("", callout("Only the value at the present time", CYAN, 28, head="Command")), ("It can be written", eq(r"\mathbf a = k_1\,\frac{\mathbf z_r}{t_{go}^2} + k_2\,\frac{\mathbf z_v}{t_{go}}", size=56, color=AMBER, cap="Miss and velocity error")), ("which you derive in", callout("k₁ and k₂: derivation in the lesson", OKAY, 28))), gap=0.55)

    def p_law_5(self, t):
        x = np.linspace(4, 60, 100)
        P = Plot((-6.5, 1.2, -2.7, 2.4), (60, 0), (0, 1), "Time-to-go, s", "Gain of the miss (relative)", [60, 40, 20, 0], [], fy=str)
        led = self.ledger(self.TX, callout("E-guidance", AMBER, 28, head="Name"), callout("Proportional and derivative term", CYAN, 27, head="Structure"), callout("Grow towards the end", ERR, 28, head="Gains"), gap=0.6)
        self.show([P, led[0]])
        t.at("It has the structure", led[1])
        t.at("They increase as", P.line(x, (6.5 / x) ** 2, AMBER, 5), led[2])

    def p_law_6(self, t):
        d, z = case(1), tilt(1)
        assert round(z[-1]) in (37, 38) and size(1).max() < AMAX and size(1).argmin() == 0
        P = self._path()
        led = self.ledger(self.TX, callout("Grows towards the end", AMBER, 28, head="Thrust"), callout("Changes continuously", CYAN, 28, head="Direction"), callout("37° from the vertical", ERR, 28, head="At the gate"), gap=0.6)
        self.show([P, P.line(d[3], d[4], CYAN, 5)])
        k = [0, 16, 32, 48, 64, 80]
        t.at("The thrust is small", *[arrow2(P.at(d[3][i], d[4][i]), P.at(d[3][i], d[4][i]) + .27 * np.array([d[1][i], d[2][i], 0]), AMBER, 5) for i in k], led[0])
        t.at("The direction of the", led[1])
        t.at("At the gate", led[2])

    def p_law_7(self, t):
        tt, dv, am = times()
        x = np.interp(57.5, tt, dv)
        assert abs(x - 170.2) < .2 and abs(x / 164.89 - 1.032) < .002, x
        tab = self._table(["Guidance", "Velocity change"], [["Minimum energy", "170 m/s"], ["Numerical optimum", "165 m/s"]], align="lr", size=30, dy=1.05, width=11.0, colors={0: AMBER, 1: OKAY}, at=(-5.5, 2.1))
        self.show([tab.head])
        t.at("In our example", tab.r[0])
        t.at("A numerical optimisation", tab.r[1])
        t.at("The simple law costs", callout("3 % more, same thrust limit of 5 m/s²", CYAN, 28)(11.0).move_to([0, -2.1, 0]))

    def p_law_8(self, t):
        self.steps(t, (("", callout("Minimum energy, fixed time: linear acceleration", CYAN, 28)), ("The present command is", callout("Miss and velocity error, gains depend on the time-to-go", AMBER, 28)), ("It's not optimal", callout("Close to the least propellant", OKAY, 28))), self.KEY, 0.7)

    # -- 5 feedback -----------------------------------------------------------------------------------------------------------
    def p_loop_1(self, t):
        n = [node(s, 3.6, 1.15, c, sub=u, at=(x, y, 0), size=24) for s, u, c, x, y in (("Navigation", "position, velocity", CYAN, -4.6, 1.1), ("Zero-effort errors", "target, time-to-go", AMBER, 0, 1.1), ("Command", "first moment only", OKAY, 4.6, 1.1), ("Lander", "with disturbances", INK, 0, -1.1))]
        self.show([n[3], callout("Profile calculated once and stored", DIM, 27, head="Alternative")(12.8).move_to([0, -2.65, 0])])
        t.at("In every cycle", n[0], n[1], link(n[3], n[0], via=[(-4.6, -1.1)]), link(n[0], n[1]))
        t.at("applies only the first", n[2], link(n[1], n[2]), link(n[2], n[3], via=[(4.6, -1.1)]))

    def p_loop_2(self, t):
        self.steps(t, (("", callout("Same trajectory with both methods", CYAN, 28, head="Without disturbances")), ("The reason is", callout("The rest of an optimal profile is optimal again", AMBER, 28, head="Reason")), ("You verify this", callout("Good test of your program", OKAY, 28, head="Use"))), gap=0.7)

    def p_loop_3(self, t):
        self.steps(t, (("", callout("The normal case", ERR, 28, head="Disturbances")), ("Navigation with inertial sensors", callout("No information about the terrain", AMBER, 28, head="Inertial navigation")), ("a radar measures", callout("Measures the altitude close to the surface", CYAN, 28, head="Radar")), ("Then the estimated", label("The estimated altitude changes suddenly", ERR, 28))), gap=0.42)

    def p_loop_4(self, t):
        d, e = case(1), case(7)
        P = Plot((-6.5, 1.4, -2.7, 2.4), (-30, 620), (-70, 500), "Distance to the landing site, m", "Altitude, m", [0, 200, 400, 600], [0, 100, 200, 300, 400, 500])
        led = self.ledger(self.TX, callout("60 m lower than assumed", ERR, 28, head="After 20 s"), callout("Hits the ground", ERR, 28, head="Stored profile"), callout("Reaches the gate", OKAY, 28, head="Feedback"), gap=0.6)
        k = d[4] - 60 > 0
        self.show([P, P.line([-30, 620], [0, 0], "#5c6878", 5), P.line(d[3], d[4], DIM, 4, dash=True), P.tag("planned", 330, 330, DIM, LEFT, .1, 23), P.dots([0], [25], OKAY, .11)])
        t.at("After twenty seconds", led[0])
        t.at("If it follows the", P.line(d[3][k], d[4][k] - 60, ERR, 5), P.tag("stored profile", 330, 175, ERR, RIGHT, .1, 23), led[1])
        t.at("With the feedback law", P.line(e[3], e[4], CYAN, 5), led[2])

    def p_loop_5(self, t):
        d, a, b = case(8), size(8), size(1)
        i = int(np.argmin(np.abs(d[0] - 50)))
        assert abs(a[i - 1] - 4.4) < .05 and 10.2 < a[i] < 10.4, (a[i - 1], a[i])
        P = Plot((-6.5, 1.4, -2.7, 2.4), (30, 57.5), (0, 12), "Time, s", "Thrust acceleration, m/s²", [30, 40, 50], [0, 2, 4, 6, 8, 10, 12])
        led = self.ledger(self.TX, callout("7.5 s before the gate", AMBER, 28, head="Late correction"), callout("4.4 → 10.3 m/s²", ERR, 28, head="Jump of the command"), callout("5 m/s²", CYAN, 28, head="Engine limit"), gap=0.6)
        k = case(1)[0] >= 30
        self.show([P, P.line(case(1)[0][k], b[k], DIM, 4)])
        t.at("If the same information", led[0])
        t.at("the commanded acceleration jumps", P.line(d[0][d[0] >= 30], a[d[0] >= 30], ERR, 5), led[1])
        t.at("This is twice", P.line([30, 57.5], [5, 5], CYAN, 4, dash=True), led[2])

    def p_loop_6(self, t):
        self.steps(t, (("", eq(r"|\mathbf a| \sim \frac{1}{t_{go}^2}", size=54, color=AMBER, cap="Command for a position error")), ("With half of the", callout("Four times the acceleration for the same error", ERR, 28, head="Half of the time")), ("At zero", callout("Infinite command, noise is amplified", ERR, 28, head="Time-to-go zero"))), gap=0.55)

    def p_loop_7(self, t):
        self.steps(t, (("", callout("End the law before the time-to-go is zero", CYAN, 28)), ("Apollo placed the target", callout("Desired conditions reached earlier", AMBER, 28, head="Target (Apollo)")), ("After that, another mode", callout("Velocity only, vertical descent at constant speed", OKAY, 28, head="Next mode")), ("This mode has", label("No position target, no singularity", DIM, 28))), gap=0.42)

    def p_loop_8(self, t):
        self.steps(t, (("", callout("Repeated from the present state: feedback", CYAN, 28)), ("The gains grow", callout("Gains grow, corrections must come early", AMBER, 28)), ("the law must be", callout("Replace the law before the time-to-go is zero", ERR, 28))), self.KEY, 0.7)

    # -- 6 final attitude -----------------------------------------------------------------------------------------------------
    def _lander(self, at, deg, c=CYAN):
        u = np.array([np.sin(np.radians(deg)), np.cos(np.radians(deg)), 0])
        r = np.array([u[1], -u[0], 0])
        at = np.array([*at, 0.0])
        body = Polygon(*[at + x * r + y * u for x, y in ((-.7, -.35), (.7, -.35), (.5, .5), (-.5, .5))], color=c, fill_color=PANEL, fill_opacity=1, stroke_width=4)
        legs = [Line(at + s * .6 * r - .35 * u, at + s * 1.0 * r - 1.0 * u, color=c, stroke_width=4) for s in (-1, 1)]
        return VGroup(*legs, body, arrow2(at + .5 * u, at + 1.7 * u, AMBER, 6))

    def p_final_1(self, t):
        g = Line([-6.6, -2.4, 0], [1.1, -2.4, 0], color="#5c6878", stroke_width=5)
        led = self.ledger(self.TX, callout("A result, not a condition", ERR, 28, head="Final acceleration"), callout("37°", AMBER, 28, head="Linear profile"), callout("Upright", OKAY, 28, head="Needed"), gap=0.6)
        self.show([g, led[0]])
        t.at("the lander would arrive", self._lander((-4.7, -.6), 37), label("37°", AMBER, 25).move_to([-5.2, 1.0, 0]), led[1])
        t.at("it should already be", self._lander((-1.0, -.6), 0, OKAY), label("upright", OKAY, 25).move_to([.1, .6, 0]), led[2])

    def p_final_2(self, t):
        tab = self._table(["Profile", "Conditions for each axis", "Position"], [["linear", "position, velocity", "third degree"], ["quadratic", "position, velocity, acceleration", "fourth degree"]], align="lll", size=28, dy=1.1, width=12.8, colors={0: DIM, 1: AMBER}, at=(-6.4, 1.9))
        self.show([tab.head, tab.r[0]])
        t.at("the acceleration at", tab.r[1][1])
        t.at("The acceleration profile becomes", tab.r[1][0], tab.r[1][2])

    def p_final_3(self, t):
        self.steps(t, (("", callout("Structure unchanged", CYAN, 28)), ("The command contains", eq(r"\mathbf a = k_3\,\frac{\mathbf z_r}{t_{go}^2} + k_4\,\frac{\mathbf z_v}{t_{go}} + \mathbf a_f", size=54, color=AMBER, cap="With the desired final thrust acceleration")), ("If the final acceleration", callout("Upwards, slightly larger than gravity: upright", OKAY, 28, head="Final acceleration"))), gap=0.55)

    def p_final_4(self, t):
        self.steps(t, (("", callout("View of the landing site", CYAN, 28, head="Second purpose for Apollo")), ("so that the crew", callout("Attitude keeps the site in the window", AMBER, 28, head="Targets of the approach phase")), ("The guidance also displayed", callout("Angle to the site shown, target shifted by hand", OKAY, 28, head="Commander"))), gap=0.7)

    def p_final_5(self, t):
        a, b = case(1), case(2)
        assert abs(tilt(2)[-1]) < .5
        x = lambda k: case(k)[0][-1] - case(k)[0]                                                                               # noqa: E731
        P = Plot((-6.5, 1.2, -2.7, 2.4), (30, 0), (0, 50), "Time to the gate, s", "Inclination of the thrust, °", [30, 20, 10, 0], [0, 10, 20, 30, 40, 50])
        led = self.ledger(self.TX, callout("170 m/s", DIM, 28, head="Linear"), callout("188 m/s (+ 11 %)", AMBER, 28, head="Quadratic"), callout("Final attitude", OKAY, 28, head="Reason for the choice"), gap=0.6)
        k, m = x(1) <= 30, x(2) <= 30
        self.show([P, P.line(x(1)[k], tilt(1)[k], DIM, 5), P.tag("linear", 5, 37, DIM, UP, .2, 23)])
        t.at("With the best flight", P.line(x(2)[m], tilt(2)[m], AMBER, 5), P.tag("quadratic", 12, 26, AMBER, LEFT, .35, 23).shift(DOWN * .3), led[1], led[0])
        t.at("It's chosen because", led[2])

    def p_final_6(self, t):
        n = [node(s, 3.6, 1.2, c, sub=u, at=(x, .8, 0), size=25) for s, u, c, x in (("Linear", "less propellant", CYAN, -4.6), ("Compromise", "gain in between", AMBER, 0), ("Quadratic", "final attitude", OKAY, 4.6))]
        self.show([label("One family, one free gain", CYAN, 28, weight="BOLD").move_to([-6.4, 2.1, 0], aligned_edge=LEFT)])
        t.at("One value gives", n[0], n[2])
        t.at("values between them", n[1], link(n[0], n[1]), link(n[1], n[2]))
        t.at("This parameter is", callout("Selected with simulations", DIM, 28, head="Gain")(12.8).move_to([0, -1.4, 0]))

    def p_final_7(self, t):
        self.steps(t, (("", callout("Condition for the final acceleration: final attitude fixed", CYAN, 28)), ("The profile becomes", callout("Quadratic profile, same structure", AMBER, 28)), ("The price is", callout("More propellant, compromise with a free gain", ERR, 28))), self.KEY, 0.7)

    # -- 7 time ---------------------------------------------------------------------------------------------------------------
    def p_time_1(self, t):
        self.steps(t, (("", callout("Free parameter with a large influence", CYAN, 28, head="Flight time")), ("We calculate the profile", callout("Profile for many flight times", AMBER, 28, head="Search")), ("the velocity change and", callout("Velocity change, largest acceleration", OKAY, 28, head="Recorded"))), gap=0.7)

    def _times(self, dv=True, am=True):
        tt, d, a = times()
        A = Plot((-6.6, -.1, -2.6, 2.4), (30, 120), (140, 280), "Flight time, s", "Velocity change, m/s", [40, 60, 80, 100], [140, 180, 220, 260])
        B = Plot((.3, 6.8, -2.6, 2.4), (30, 120), (0, 16), "Flight time, s", "Largest acceleration, m/s²", [40, 60, 80, 100], [0, 5, 10, 15])
        k = d <= 280
        return A, B, A.line(tt[k], d[k], CYAN, 5), B.line(tt[a <= 16], a[a <= 16], AMBER, 5), VGroup(B.line([30, 120], [5, 5], ERR, 4, dash=True), B.tag("engine limit", 88, 5, ERR, UP, .1, 22))

    def _val(self, x):
        tt, d, a = times()
        return np.interp(x, tt, d), np.interp(x, tt, a)

    def p_time_2(self, t):
        d, a = self._val(35)
        assert abs(a - 14.9) < .1 and abs(d - 224) < 1, (d, a)
        A, B, c1, c2, lim = self._times()
        self.show([B, c2, lim])
        t.at("For thirty-five seconds", B.dots([35], [a], ERR, .11), B.tag("35 s: 14.9 m/s²", 35, a, ERR, RIGHT, .2, 22))
        t.at("The velocity change is", A, c1, A.dots([35], [d], ERR, .11), A.tag("224 m/s", 35, d, ERR, RIGHT, .2, 22))

    def p_time_3(self, t):
        d, a = self._val(100)
        s = (self._val(105)[0] - self._val(95)[0]) / 10
        assert round(d) == 231 and 1.45 < s < 1.65, (d, s)
        A, B, c1, c2, lim = self._times()
        self.show([A, c1, B, c2, lim])
        t.at("For one hundred seconds", B.dots([100], [a], CYAN, .11), B.tag("2.7 m/s²", 100, a, CYAN, DOWN, .15, 22), A.dots([100], [d], ERR, .11), A.tag("231 m/s", 100, d, ERR, LEFT, .2, 22))
        t.at("Every additional second", A.tag("+ 1.5 m/s for each second", 60, 152, ERR, RIGHT, .1, 21).shift(DOWN * .1))

    def p_time_4(self, t):
        tt, d, a = times()
        i = int(np.argmin(d))
        assert tt[i] == 52 and round(d[i]) == 167 and 6 < a[i] < 6.5, (tt[i], d[i], a[i])
        A, B, c1, c2, lim = self._times()
        self.show([A, c1])
        t.at("it's at fifty-two", A.dots([52], [d[i]], OKAY, .11), A.tag("52 s: 167 m/s", 52, d[i], OKAY, DOWN, .15, 22).shift(RIGHT * .5))
        t.at("But the largest", B, c2, lim, B.dots([52], [a[i]], ERR, .11), B.tag("52 s: 6.2 m/s²", 52, a[i], ERR, UP, .15, 22).shift(RIGHT * .9))

    def p_time_5(self, t):
        d, a = self._val(57.5)
        assert 4.9 < a <= 5.03 and abs(d - 170.2) < .3, (d, a)
        A, B, c1, c2, lim = self._times()
        self.show([A, c1, B, c2, lim, B.dots([57.5], [a], OKAY, .11), B.tag("57.5 s", 57.5, a, OKAY, LEFT, .15, 22).shift(DOWN * .3)])
        t.at("It costs only", A.dots([57.5], [d], OKAY, .11), A.tag("57.5 s: 170 m/s", 57.5, d, OKAY, DOWN, .15, 22).shift(RIGHT * .5))
        t.at("a few additional seconds", A.tag("margin", 66, 179, AMBER, RIGHT, .25, 22), A.line(times()[0][28:39], times()[1][28:39], AMBER, 8))

    def p_time_6(self, t):
        self.steps(t, (("", callout("Linear components, but the engine sees the magnitude", AMBER, 28, head="Largest acceleration")), ("Check the magnitude over", callout("Over the complete flight, not only at the beginning", CYAN, 28, head="Check")), ("The velocity change also", callout("Integral of the magnitude, not of the components", OKAY, 28, head="Velocity change"))), gap=0.7)

    def p_time_7(self, t):
        self.steps(t, (("", callout("Methods in flight", CYAN, 28)), ("The time can be", callout("From an optimality condition, then counted down", AMBER, 28, head="Calculated once")), ("It can be determined", callout("From simulations before the flight", AMBER, 28, head="Loaded parameter")), ("the guidance must also", callout("Works for other initial states too", OKAY, 28, head="Required"))), gap=0.35)

    def p_time_8(self, t):
        self.steps(t, (("", callout("Short: thrust limit.   Long: propellant", CYAN, 28)), ("Select the time", callout("Least velocity change within the limit, whole profile", AMBER, 28)), ("Because the minimum", callout("Flat minimum: a margin costs little", OKAY, 28))), self.KEY, 0.7)

    # -- 8 constraints --------------------------------------------------------------------------------------------------------
    def p_limits_1(self, t):
        self.steps(t, (("", callout("Final conditions only", CYAN, 28, head="Satisfied")), ("They must be checked", callout("Check every trajectory afterwards", AMBER, 28, head="All other constraints")), ("Three of them are", bullet("Lower thrust limit", size=28)), ("the ground and the", bullet("Ground, attitude", size=28))), gap=0.5)

    def p_limits_2(self, t):
        assert .4 * AMAX == AMIN
        tab = self._table(["Engine", "Throttle range"], [["Apollo descent engine", "10 to 60 %, or maximum"], ["Our lander", "40 to 100 %"], ["", "2 to 5 m/s²"]], align="ll", size=29, dy=1.0, width=12.0, colors={0: CYAN, 1: AMBER, 2: AMBER}, at=(-6.0, 2.0))
        self.show([callout("Not to arbitrarily small thrust", ERR, 28)(12.0).move_to([0, -2.45, 0]), tab.head])
        t.at("The engine of Apollo", tab.r[0])
        t.at("Assume that our", tab.r[1])
        t.at("This is two", tab.r[2])

    def p_limits_3(self, t):
        d, a = case(1), size(1)
        x = float(np.interp(AMIN, a, d[0]))
        assert abs(x - 15.1) < .2 and abs(a[0] - 1.2) < .02, (x, a[0])
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 57.5), (0, 6), "Time, s", "Thrust acceleration, m/s²", [0, 10, 20, 30, 40, 50], [0, 1, 2, 3, 4, 5, 6])
        led = self.ledger(self.TX, callout("Below 2 m/s² for 15 s", ERR, 28, head="Violation"), callout("Brakes too much", AMBER, 28, head="Real engine"), callout("Corrects, at a price", CYAN, 28, head="Feedback"), gap=0.6)
        k = d[0] <= x
        self.show([P, P.line([0, 57.5], [5, 5], DIM, 3, dash=True), P.line([0, 57.5], [2, 2], DIM, 3, dash=True), P.line(d[0], a, CYAN, 5)])
        t.at("At the beginning", P.line(d[0][k], a[k], ERR, 7), led[0])
        t.at("The real engine", led[1])
        t.at("The feedback would correct", led[2])

    def _divert(self):
        P = Plot((-6.5, 1.4, -2.7, 2.4), (-400, 420), (-50, 300), "Distance to the first target, m", "Altitude, m", [-300, 0, 300], [0, 100, 200, 300])
        d = case(1)
        k = d[0] >= 42.5
        return P, VGroup(P, P.line([-400, 420], [0, 0], "#5c6878", 5), P.line(d[3][k], d[4][k], DIM, 4), P.dots([0], [25], DIM, .09))

    def p_limits_4(self, t):
        P, g = self._divert()
        e = case(6)
        led = self.ledger(self.TX, callout("300 m further", CYAN, 28, head="New target"), callout("+ 9 m/s", AMBER, 28, head="25 s left"), callout("+ 16 m/s", ERR, 28, head="15 s left"), gap=0.6)
        self.show([g])
        t.at("the target is moved", P.dots([-300], [25], CYAN, .11), led[0])
        t.at("with twenty-five seconds", led[1])
        t.at("With fifteen seconds", P.line(e[3], e[4], CYAN, 5), led[2])

    def p_limits_5(self, t):
        P, g = self._divert()
        led = self.ledger(self.TX, callout("300 m closer", AMBER, 28, head="New target"), callout("+ 58 m/s", ERR, 28, head="15 s left"), callout("Easier to land further away", DIM, 28, head="Apollo"), gap=0.6)
        self.show([g, P.dots([300], [25], AMBER, .11), led[0]])
        t.at("With fifteen seconds", led[1])
        t.at("During Apollo, too", led[2])

    def p_limits_6(self, t):
        P, g = self._divert()
        e = case(5)
        i = int(np.argmin(e[4]))
        assert -18 < e[4][i] < -16, e[4][i]
        led = self.ledger(self.TX, callout("Satisfied", OKAY, 28, head="Final conditions"), callout("17 m below the surface", ERR, 28, head="On the way"), callout("Doesn't know the ground", AMBER, 28, head="Polynomial"), gap=0.6)
        self.show([g, P.dots([300], [25], AMBER, .11), P.line(e[3], e[4], AMBER, 5)])
        t.at("passes seventeen metres", P.dots([e[3][i]], [e[4][i]], ERR, .11), led[1])
        t.at("The final conditions", led[0])
        t.at("The polynomial doesn't", led[2])

    def p_limits_7(self, t):
        self.steps(t, (("", callout("Check every new target before it's accepted", CYAN, 28)), ("Calculate the complete", callout("Thrust: both limits.   Altitude: terrain", AMBER, 28, head="Complete trajectory")), ("If a check fails", callout("Another flight time, or reject the target", ERR, 28, head="Failed")), ("This calculation is cheap", label("Cheap, because the trajectory is a polynomial", OKAY, 28))), gap=0.42)

    def p_limits_8(self, t):
        self.steps(t, (("", callout("Precise landing with little propellant", CYAN, 28, head="Not sufficient for")), ("The constraints should be", callout("Constraints inside the optimisation", AMBER, 28, head="Better")), ("The next lecture formulates", callout("Convex problem with thrust limits and approach cone", OKAY, 28, head="Lecture 9.3"))), gap=0.7)

    def p_limits_9(self, t):
        self.steps(t, (("", callout("Guaranteed: the final state only", OKAY, 28)), ("Check them for", callout("Check thrust limits, ground and attitude for every target", ERR, 28)), ("If the constraints determine", callout("Constraints decisive: numerical optimisation", CYAN, 28))), self.KEY, 0.7)

    # -- recap ----------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Zero-effort miss, zero-effort velocity error", CYAN, 28, head="What remains to be corrected")), ("The minimum-energy law", callout("Gains depend on the time-to-go", AMBER, 28, head="Minimum energy")), ("The result is", callout("Linear acceleration profile", OKAY, 28, head="Result"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Corrects disturbances, ends before the time-to-go is zero", CYAN, 28, head="Feedback")), ("A quadratic profile also", callout("Fixes the final attitude, more propellant", AMBER, 28, head="Quadratic profile"))), gap=0.9)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Compromise: thrust limit and propellant", CYAN, 28, head="Time-to-go")), ("All other constraints have", callout("Checked separately for every trajectory", ERR, 28, head="Other constraints"))), gap=0.9)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Coefficients, profile, velocity change, flight time", CYAN, 28, head="Lesson")), ("The next lecture", callout("Fuel-optimal landing with convex optimisation", AMBER, 28, head="Lecture 9.3"))), gap=0.9)
