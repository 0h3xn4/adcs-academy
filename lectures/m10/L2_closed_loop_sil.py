"""m10.L2 Closed-loop software-in-the-loop: the pictures (script: L2_closed_loop_sil.script.md).

The curves come from the files L2_*.csv. This file holds no simulator and no controller, because they are an exercise of the course.

Not shown: gains, the altitude error as a function of the mass, the attitude error as a function of the gyro bias, the exact heading, the
behaviour of the attitude estimate during the acceleration."""

from functools import lru_cache
from pathlib import Path

from adcs_academy.lecture_pro import *  # noqa: F403

G, M = 9.80665, 1.6


@lru_cache
def data(name):
    f = Path(__file__).with_name(f"L2_{name}.csv")
    head = f.read_text().splitlines()[0].split(",")
    return dict(zip(head, np.loadtxt(f, delimiter=",", skiprows=1).T))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 10   Integration and verification   |   Lecture 2", CYAN, 24), para("Closed-loop software-in-the-loop", 13, 40, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        a, b = node("Flight software", 4.6, 1.2, CYAN, sub="under test", at=(-4.2, -.6, 0)), node("Vehicle model", 4.6, 1.2, AMBER, sub="six degrees of freedom", at=(4.2, -.6, 0))
        self.show([head])
        t.at("The flight software runs", a)
        t.at("the vehicle is replaced", b, link(a, b))
        t.at("This arrangement is called", callout("Software-in-the-loop (SIL)", INK, 28)(12.8).move_to([0, -2.5, 0]))

    def p_open_2(self, t):
        self.steps(t, (("", callout("Interaction of the parts", CYAN, 28, head="Purpose")), ("Does the control loop", bullet("Stability with noisy measurements", size=28)), ("What happens if", bullet("Mass different from the assumed value", size=28)), ("How much delay is", bullet("Permitted delay", size=28)), ("the errors usually occur", label("Errors usually occur at the interfaces", AMBER, 28))), gap=0.5)

    def p_open_3(self, t):
        self.steps(t, (("", label("Conditions for a useful result", CYAN, 28, weight="BOLD")), ("The software must not", callout("Only what is known in flight", AMBER, 28, head="Information")), ("its performance must be", callout("Numerical requirements", OKAY, 28, head="Evaluation"))), gap=0.7)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Model of lecture 1, error quaternion, cascade, PID", CYAN, 28, head="Assumed")), ("Two derivations are", label("Your own work", AMBER, 28, weight="BOLD")), ("the altitude error that", bullet("Altitude error with a wrong mass", size=28)), ("the attitude error that", bullet("Attitude error with a gyro bias", size=28))), gap=0.55)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one describes", "section two the cascade", "Sections three and four", "the commands for thrust", "Section five examines", "section six the attitude", "Section seven is", "section eight about"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("you can build a", bullet("Software-in-the-loop simulation of a quadrotor", size=28)), ("the purpose of each", bullet("Purpose of each control loop", size=28)), ("what an accelerometer", bullet("Measurement of an accelerometer in flight", size=28)), ("test the system against", bullet("Test against requirements, range of validity", size=28))), self.WIDE, 0.5)

    # -- 1 software in the loop -----------------------------------------------------------------------------------------------
    def _worlds(self, y=.6):
        a = node("Flight software", 4.7, 2.0, CYAN, sub="estimator, controllers, allocation", at=(-4.1, y, 0), size=26)
        b = node("Plant", 4.7, 2.0, AMBER, sub="true state, true parameters", at=(4.1, y, 0), size=26)
        u = arrow2([-1.7, y + .55, 0], [1.7, y + .55, 0], INK, 5)
        d = arrow2([1.7, y - .55, 0], [-1.7, y - .55, 0], INK, 5)
        return a, b, VGroup(u, label("rotor thrusts", INK, 22).next_to(u, UP, .12)), VGroup(d, label("measurements", INK, 22).next_to(d, DOWN, .12))

    def p_sil_1(self, t):
        a, b, u, d = self._worlds(.2)
        self.show([callout("Two parts, two interfaces", INK, 28)(12.8).move_to([0, 2.0, 0])])
        t.at("The first is the plant", b)
        t.at("The second is the flight", a)
        t.at("the sensor measurements", d)
        t.at("the rotor thrusts in", u)

    def p_sil_2(self, t):
        self.steps(t, (("", callout("Expensive, shared by several developers", ERR, 28, head="Test bed with the target processor")), ("Debugging tools are", callout("Often missing in such an environment", AMBER, 28, head="Debugging tools")), ("Most of the flight", callout("Runs on any workstation", OKAY, 28, head="Most of the flight software"))), gap=0.7)

    def p_sil_3(self, t):
        tab = self._table(["Question", "SIL"], [["Algorithms and their interaction", "yes"], ["Execution time", "no"], ["Hardware interfaces", "no"]], align="lc", size=30, dy=1.0, width=11.4, colors={0: OKAY, 1: ERR, 2: ERR}, at=(-5.7, 2.1))
        self.show([tab.head])
        t.at("The simulation doesn't", tab.r[1])
        t.at("It examines the algorithms", tab.r[0])
        t.at("Execution time and hardware", tab.r[2], callout("Later tests on the target computer", CYAN, 28)(11.4).move_to([0, -2.4, 0]))

    def p_sil_4(self, t):
        self.steps(t, (("", callout("Sensor outputs only, with noise and bias", CYAN, 28, head="Input of the flight software")), ("It never reads", callout("Never the true state", ERR, 28)), ("the nominal values", callout("Nominal values in the software, true values in the plant", AMBER, 28, head="Parameters")), ("The two sets are", label("Two separate objects in the program", OKAY, 28))), gap=0.42)

    def p_sil_5(self, t):
        tab = self._table(["", "Mass"], [["Flight software, nominal", "1.6 kg"], ["Plant, minimum", "1.41 kg"], ["Plant, maximum", "1.79 kg"]], align="lr", size=30, dy=1.0, width=11.4, colors={0: CYAN, 1: AMBER, 2: AMBER}, at=(-5.7, 2.1))
        assert round(M * .88, 2) == 1.41 and round(M * 1.12, 2) == 1.79
        self.show([tab.head, tab.r[0]])
        t.at("The plant may have", tab.r[1], tab.r[2])
        t.at("The software doesn't receive", callout("±12 %, unknown to the software", ERR, 28)(11.4).move_to([0, -2.4, 0]))

    def p_sil_6(self, t):
        tab = self._table(["Sensor", "Noise", "Bias"], [["Rate gyro", "white", "constant"], ["Accelerometer", "white", "constant"], ["Position, velocity", "white", "none"]], align="lll", size=30, dy=1.0, width=12.0, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-6.0, 2.1))
        self.show([tab.head])
        t.at("The rate gyro and", tab.r[0], tab.r[1])
        t.at("The position and the", tab.r[2])
        t.at("All sensors deliver", callout("One value every 4 ms, fixed seed, repeatable", INK, 28)(12.0).move_to([0, -2.4, 0]))

    def p_sil_7(self, t):
        self.steps(t, (("", callout("Plant and flight software are separated", CYAN, 28)), ("Only measurements and", callout("Boundary: measurements and commands only", AMBER, 28)), ("The simulation examines", callout("Algorithms, not execution times", OKAY, 28))), self.KEY, 0.7)

    # -- 2 cascade ------------------------------------------------------------------------------------------------------------
    LOOPS = (("Position", "acceleration", CYAN), ("Force", "thrust, attitude", AMBER), ("Attitude", "rate", CYAN), ("Rate", "torques", CYAN), ("Allocation", "rotor thrusts", OKAY))

    def _cascade(self, y=.8):
        n = [node(a, 2.25, 1.35, c, sub=b, at=(-5.5 + 2.75 * i, y, 0), size=23) for i, (a, b, c) in enumerate(self.LOOPS)]
        return n, [link(p, q) for p, q in zip(n, n[1:])]

    def p_casc_1(self, t):
        self.steps(t, (("", callout("Inclination first", ERR, 28, head="Horizontal acceleration")), ("The controller therefore follows", callout("Chain of the vehicle in the reverse direction", CYAN, 28, head="Structure")), ("each loop calculates", callout("Command for the next inner loop", OKAY, 28, head="Output of each loop"))), gap=0.7)

    def p_casc_2(self, t):
        n, k = self._cascade()
        self.show([n[0]])
        t.at("a geometric step", n[1], k[0])
        t.at("The attitude controller calculates", n[2], k[1])
        t.at("The rate controller calculates", n[3], k[2])
        t.at("Finally, the control", n[4], k[3], label("Second line: output of each block", DIM, 24).move_to([0, -1.2, 0]))

    def p_casc_3(self, t):
        b = [node("Outer controller", 3.5, 1.2, CYAN, at=(-4.6, .9, 0), size=24), node("Inner controller", 3.5, 1.2, AMBER, at=(0, .9, 0), size=24), node("Process", 3.5, 1.2, DIM, at=(4.6, .9, 0), size=24)]
        self.show([label("Cascade control", INK, 28, weight="BOLD").move_to([0, 2.2, 0]), b[2]])
        t.at("The outer controller doesn't", b[0])
        t.at("It changes the reference", b[1], link(b[0], b[1]), link(b[1], b[2]), callout("Sets the reference value of the inner controller", CYAN, 28, head="Outer controller")(12.8).move_to([0, -.75, 0]))
        t.at("The inner controller ensures", callout("Its own quantity follows this reference", AMBER, 28, head="Inner controller")(12.8).move_to([0, -2.3, 0]))

    def p_casc_4(self, t):
        self.steps(t, (("", callout("Disturbances and uncertain parameters reduced", CYAN, 28, head="Advantage 1")), ("It also simplifies", callout("Simpler design of the outer loop", CYAN, 28, head="Advantage 2")), ("The controllers are designed", callout("One after the other, innermost loop first", OKAY, 28, head="Order of the design"))), gap=0.7)

    def p_casc_5(self, t):
        tab = self._table(["Loop", "Bandwidth"], [["Position", "1 rad/s"], ["Inclination", "10 rad/s"]], align="lr", size=30, dy=1.05, width=11.4, colors={0: CYAN, 1: AMBER}, at=(-5.7, .75))
        self.show([callout("Inner loop clearly faster", OKAY, 28, head="Assumption")(11.4).move_to([0, 1.8, 0])])
        t.at("An example in the", tab.head)
        t.at("one radian per second", tab.r[0])
        t.at("ten radians per second", tab.r[1], label("Example: vectored-thrust aircraft, FBS", DIM, 24).move_to([0, -2.6, 0]))

    RATIO = (("ratio4", "4", CYAN), ("ratio1", "1", AMBER), ("ratio05", "1/2", ERR))

    def p_casc_6(self, t):
        d = data("runs")
        assert abs(d["ratio4"].max() - 2.236) < .01 and abs(d["ratio2"].max() - 2.236) < .01 and abs(d["ratio1"].max() - 2.40) < .01
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 8), (0, 3), "Time, s", "Position north, m", [0, 2, 4, 6, 8], [0, 1, 2, 3])
        n = d["t"] <= 8
        led = self.ledger(self.TX, callout("Attitude loop / position loop", INK, 27, head="Ratio of the speeds"), callout("Overshoot 24 cm", CYAN, 28, head="Ratio 4, also ratio 2"), callout("Overshoot 40 cm", AMBER, 28, head="Ratio 1"), gap=0.6)
        self.show([P, led[0]])
        t.at("The commanded step", P.line([0, 8], [2, 2], DIM, 3, dash=True))
        t.at("With an attitude loop", P.line(d["t"][n], d["ratio4"][n], CYAN, 5), led[1])
        t.at("With equal speeds", P.line(d["t"][n], d["ratio1"][n], AMBER, 5), led[2])

    def p_casc_7(self, t):
        d = data("runs")
        assert d["ratio05"][:120].max() > 5.6 and d["ratio05"].min() < -1.2
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 12), (-2, 7), "Time, s", "Position north, m", [0, 2, 4, 6, 8, 10, 12], [-2, 0, 2, 4, 6])
        led = self.ledger(self.TX, callout("Oscillation grows", ERR, 28, head="Ratio 1/2"), callout("Stable alone, unstable together", AMBER, 28, head="Cause"), gap=0.8)
        self.show([P, P.line([0, 12], [2, 2], DIM, 3, dash=True), P.line(d["t"], d["ratio4"], CYAN, 4), P.line(d["t"], d["ratio05"], ERR, 5), led[0]])
        t.at("Each controller would", led[1])

    def p_casc_8(self, t):
        self.steps(t, (("", callout("Each loop commands the next inner loop", CYAN, 28)), ("The inner loops must", callout("Inner loops faster than outer loops", AMBER, 28)), ("Design and test", callout("Design and test from the inside to the outside", OKAY, 28)), ("verify the assumption", callout("Verify the ratio in the complete simulation", INK, 28))), self.KEY, 0.45)

    # -- 3 position -----------------------------------------------------------------------------------------------------------
    def p_pos_1(self, t):
        self.steps(t, (("", callout("Position error → desired acceleration", CYAN, 28, head="PID on each world axis")), ("The proportional part", bullet("Proportional part: position error", size=28)), ("the derivative part to", bullet("Derivative part: velocity", size=28)), ("the integral part to", bullet("Integral part: errors that remain", size=28))), gap=0.55)

    def p_pos_2(self, t):
        self.steps(t, (("", callout("The command must be limited", INK, 28)), ("The horizontal limit", callout("6 m/s² in the example: moderate inclination", CYAN, 28, head="Horizontal limit")), ("The vertical limit", callout("Thrust remains positive", AMBER, 28, head="Vertical limit"))), gap=0.7)

    def p_pos_3(self, t):
        self.steps(t, (("", callout("Acceleration → force, with the nominal mass", CYAN, 28, head="Controller")), ("If the true mass", callout("Wrong force", ERR, 28, head="True mass different")), ("Without an integral part", callout("Constant altitude error remains", AMBER, 28, head="Without the integral part"))), gap=0.7)

    def _altitude(self):
        return Plot((-6.5, 1.4, -2.7, 2.4), (0, 12), (1.7, 2.3), "Time, s", "Altitude, m", [0, 2, 4, 6, 8, 10, 12], [1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3], fy=lambda v: f"{v:.1f}")

    def p_pos_4(self, t):
        d = data("runs")
        assert abs(d["heavy_p"][-1] - 1.757) < .003 and abs(d["light_p"][-1] - 2.244) < .003
        P = self._altitude()
        led = self.ledger(self.TX, callout("24 cm too low", ERR, 28, head="Mass +12 %"), callout("24 cm too high", AMBER, 28, head="Mass −12 %"), callout("Your derivation", CYAN, 28, head="Relation to the gain"), gap=0.6)
        self.show([P, P.line([0, 12], [2, 2], DIM, 3, dash=True)])
        t.at("Without the integral part", P.line(d["t"], d["heavy_p"], ERR, 5), led[0])
        t.at("With a plant that's", P.line(d["t"], d["light_p"], AMBER, 5), led[1])
        t.at("How this error depends", led[2])

    def p_pos_5(self, t):
        self.steps(t, (("", callout("Error returns to zero", OKAY, 28, head="With the integral part")), ("the integral is constant", eq(r"\frac{d}{dt}\int e\,dt = e = 0", size=58, color=AMBER, cap="In the steady state")), ("The proof doesn't need", callout("Mass not needed; a steady state must exist", CYAN, 28, head="Condition"))), gap=0.6)

    def p_pos_6(self, t):
        d = data("runs")
        assert abs(d["heavy_pi"].min() - 1.789) < .003 and abs(d["t"][d["heavy_pi"] < 1.9].max() - 6.5) < .11
        P = self._altitude()
        led = self.ledger(self.TX, callout("21 cm", ERR, 28, head="Largest error"), callout("After 6.5 s", AMBER, 28, head="Error below 10 cm"), callout("Overshoot, slow final approach", CYAN, 28, head="Price"), gap=0.6)
        self.show([P, P.line([0, 12], [2, 2], DIM, 3, dash=True), P.line(d["t"], d["heavy_p"], "#5c6878", 3)])
        t.at("the vehicle first sinks", P.line(d["t"], d["heavy_pi"], OKAY, 6), led[0])
        t.at("It takes six and", P.dots([6.5], [1.9], AMBER, .1), led[1])
        t.at("the integral part also", led[2])

    def p_pos_7(self, t):
        self.steps(t, (("", callout("Limited acceleration in the world frame", CYAN, 28)), ("The integral part removes", callout("Integral part removes the constant error", OKAY, 28)), ("It doesn't prevent", callout("Temporary error remains: requirements", AMBER, 28))), self.KEY, 0.7)

    # -- 4 attitude -----------------------------------------------------------------------------------------------------------
    def p_att_1(self, t):
        self.steps(t, (("", eq(r"\mathbf F = m\,(\mathbf a_{\mathrm{cmd}} - \mathbf g)", size=60, color=AMBER, cap="Force of the rotors, world frame, nominal mass")), ("Its magnitude is", callout("Total thrust", CYAN, 28, head="Magnitude")), ("its direction determines", callout("Inclination of the vehicle", OKAY, 28, head="Direction"))), gap=0.6)

    def p_att_2(self, t):
        self.steps(t, (("", callout("Opposite to the desired force", CYAN, 28, head="Third body axis")), ("The rotation about this", callout("Desired heading", AMBER, 28, head="Remaining rotation")), ("The three axes", eq(r"A_{\mathrm{cmd}} = \begin{bmatrix} \mathbf x_B & \mathbf y_B & \mathbf z_B \end{bmatrix}^T", size=50, color=OKAY, cap="Rows: body axes in the world frame"))), gap=0.6)

    def p_att_3(self, t):
        self.steps(t, (("", callout("Horizontal projection of the first body axis", CYAN, 28, head="Definition of the heading")), ("A simple cross product", callout("Slightly different heading when inclined", ERR, 28, head="Simple cross product")), ("Finding the exact", callout("Your exercise", AMBER, 28, head="Exact construction"))), gap=0.7)

    def p_att_4(self, t):
        self.steps(t, (("", eq(r"\delta\mathbf q = \hat{\mathbf q} \otimes \mathbf q_{\mathrm{cmd}}^{-1}", size=60, color=AMBER, cap="Error quaternion")), ("For small errors", eq(r"2\,\delta\mathbf q_{1:3} \approx \text{rotation angle}", size=54, color=CYAN, cap="About the three body axes")), ("The controller multiplies", callout("Multiplied by a gain: commanded rate", OKAY, 28))), gap=0.6)

    def p_att_5(self, t):
        c = np.array([-3.4, -.1, 0])
        R = 1.9
        led = self.ledger(self.TX, callout("Same attitude", CYAN, 28, head="δq and −δq"), callout("Long way round", ERR, 28, head="Negative scalar part"), callout("Sign of the scalar part", OKAY, 28, head="Remedy"), gap=0.6)
        a0, a1 = np.radians(20), np.radians(120)
        pt = lambda a: c + R * np.array([np.cos(a), np.sin(a), 0])                                                    # noqa: E731
        s = Arc(radius=R * .78, start_angle=a0, angle=a1 - a0, color=OKAY, stroke_width=6).move_arc_center_to(c)
        s.add_tip(tip_length=.2, tip_width=.2)
        g = Arc(radius=R * .78, start_angle=a0, angle=a1 - a0 - 2 * np.pi, color=ERR, stroke_width=6).move_arc_center_to(c)
        g.add_tip(tip_length=.2, tip_width=.2)
        self.show([Circle(radius=R, color=DIM, stroke_width=3).move_to(c), Line(c, pt(a0), color=INK, stroke_width=5), Line(c, pt(a1), color=AMBER, stroke_width=5), label("actual", INK, 23).next_to(pt(a0), RIGHT, .12), label("desired", AMBER, 23).next_to(pt(a1), UP, .22).shift(LEFT * .35), led[0]])
        t.at("the simple control law", g, led[1])
        t.at("The sign of the", s, led[2])

    def p_att_6(self, t):
        self.steps(t, (("", callout("Gyro measurement, directly", CYAN, 28, head="Input")), ("It's the innermost and", callout("Innermost and fastest loop, PID for each body axis", AMBER, 28, head="Rate controller")), ("The next lecture transfers", callout("Moves to C in the next lecture", OKAY, 28))), gap=0.7)

    def p_att_7(self, t):
        self.steps(t, (("", eq(r"\mathbf f = \mathrm{limit}\left(B^{-1} \begin{bmatrix} T & L & M & N \end{bmatrix}^T\right)", size=48, color=AMBER, cap="Between zero and the maximum")), ("If one rotor reaches", callout("Thrust and all three torques change", ERR, 28, head="One rotor at a limit")), ("The autopilot P X four", callout("Clipping, or sequential desaturation", CYAN, 28, head="Methods in PX4"))), gap=0.6)

    def p_att_8(self, t):
        self.steps(t, (("", callout("Both limits reached for 12 ms, stable", CYAN, 28, head="Step manoeuvre")), ("If the authority", callout("Reduce yaw first", AMBER, 28, head="Insufficient authority")), ("It has the smallest", callout("Smallest authority, not critical for a stable hover", OKAY, 28, head="Reason"))), gap=0.7)

    def p_att_9(self, t):
        self.steps(t, (("", callout("Force → thrust and inclination; heading → remaining rotation", CYAN, 27)), ("The error quaternion with", callout("Error quaternion with the correct sign", AMBER, 28)), ("The allocation inverts", callout("Allocation: inverse mixer matrix, limits of the rotors", OKAY, 28))), self.KEY, 0.7)

    # -- 5 specific force -----------------------------------------------------------------------------------------------------
    def p_spec_1(self, t):
        self.steps(t, (("", callout("Rate gyros and accelerometers", CYAN, 28, head="Inertial measurement unit")), ("An accelerometer doesn't", callout("Not the acceleration", ERR, 28, head="Accelerometer")), ("It measures the", callout("Sum of all external forces except gravity / mass", OKAY, 28, head="Specific force"))), gap=0.7)

    def p_spec_2(self, t):
        self.steps(t, (("", eq(r"\mathbf f = \mathbf a - \mathbf g", size=66, color=AMBER, cap="Specific force")), ("If the sensor lies", callout("a = 0, so f = −g: upward", CYAN, 28, head="On a table")), ("In free fall", callout("a = g, so f = 0", OKAY, 28, head="Free fall"))), gap=0.6)

    def p_spec_3(self, t):
        a = np.radians(20)
        assert round(G * np.sin(a), 1) == 3.4 and round(G * np.cos(a), 1) == 9.2
        c = np.array([-3.2, -.3, 0])
        r, u = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0])
        led = self.ledger(self.TX, callout("3.4 m/s²", CYAN, 28, head="First axis"), callout("−9.2 m/s²", AMBER, 28, head="Third axis"), callout("Ratio of the components", OKAY, 28, head="Angle"), gap=0.6)
        surface = VGroup(Line(c - 2.8 * r, c + 2.8 * r, color=DIM, stroke_width=6), DashedLine(c - 2.8 * r, c - 2.8 * r + RIGHT * 5.2, color=DIM, stroke_width=3), label("20°", DIM, 24).move_to(c - 2.8 * r + np.array([1.75, .27, 0])))
        box = Rectangle(width=1.3, height=.6, color=INK, fill_color=PANEL, fill_opacity=1, stroke_width=3).rotate(a).move_to(c + .32 * u)
        o = c + .32 * u
        self.show([surface, box, arrow2(o, o + UP * 2.2, OKAY, 6), label("f", OKAY, 26).move_to(o + UP * 2.2 + RIGHT * .3)])
        t.at("the first axis measures", arrow2(o, o + 2.2 * np.sin(a) * r, CYAN, 6), led[0])
        t.at("the third axis minus", arrow2(o, o + 2.2 * np.cos(a) * u, AMBER, 6), led[1])
        t.at("The ratio of the", led[2])

    def p_spec_4(self, t):
        self.steps(t, (("", callout("Accelerometer indicates the direction of gravity", CYAN, 28, head="Usual assumption")), ("According to Martin", callout("“Rather poor” approximation for a quadrotor", ERR, 28, head="Martin and Sarras 2016")), ("The reason is", callout("Force that acts on the vehicle", AMBER, 28, head="Reason"))), gap=0.7)

    def p_spec_5(self, t):
        self.steps(t, (("", callout("Thrust: the only force except gravity", CYAN, 28)), ("It always points", callout("Along the negative third body axis", AMBER, 28)), ("The specific force therefore", eq(r"\mathbf f_B = \begin{bmatrix} 0 & 0 & -T/m \end{bmatrix}^T", size=58, color=OKAY, cap="For every inclination"))), gap=0.6)

    def p_spec_6(self, t):
        assert round(G / np.cos(np.radians(20)), 1) == 10.4
        tab = self._table(["Case", "Inclination", "First axis", "Third axis"], [["At rest on a surface", "20°", "3.4 m/s²", "−9.2 m/s²"], ["Constant altitude", "20°", "0", "−10.4 m/s²"], ["Level flight", "0°", "0", "−9.8 m/s²"]], align="lrrr", size=29, dy=1.0, width=12.8, colors={0: CYAN, 1: AMBER, 2: DIM}, at=(-6.4, 2.1))
        self.show([tab.head, tab.r[0]])
        t.at("In flight at constant", tab.r[1])
        t.at("The sensor reports", tab.r[2])
        t.at("A single measurement contains", callout("No information about the inclination", ERR, 28)(12.8).move_to([0, -2.4, 0]))

    def p_spec_7(self, t):
        self.steps(t, (("", callout("Drag of the rotors, depends on the velocity", CYAN, 28, head="Real vehicle")), ("it dominates the first", callout("Dominates the first two components", AMBER, 28, head="Small, but")), ("Our model neglects", callout("Neglected here, listed as an assumption", OKAY, 28))), gap=0.7)

    def p_spec_8(self, t):
        self.steps(t, (("", callout("Mean acceleration is zero", CYAN, 28, head="Position held for a longer time")), ("The mean thrust is", callout("Mean thrust is vertical: level on average", AMBER, 28, head="Consequence")), ("The sensor therefore supplies", callout("Weak statement about the long-term mean", OKAY, 28, head="Accelerometer"))), gap=0.7)

    def p_spec_9(self, t):
        self.steps(t, (("", callout("Specific force = acceleration − gravity", CYAN, 28)), ("In an ideal quadrotor", callout("Only the thrust, always on the third body axis", ERR, 28)), ("The measurement indicates", callout("Vertical direction only on average", OKAY, 28))), self.KEY, 0.7)

    # -- 6 filter -------------------------------------------------------------------------------------------------------------
    def p_filt_1(self, t):
        tab = self._table(["", "Gyro, integrated", "Accelerometer"], [["Fast movements", "correct", "not valid"], ["Long time", "drifts", "no drift"], ["Noise", "small", "large"]], align="lll", size=30, dy=1.0, width=12.4, colors={}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("The integration of the", tab.r[0])
        t.at("the attitude error increases", tab.r[1])
        t.at("its statement is noisy", tab.r[2])
        t.at("The filter combines", callout("The filter combines the advantages of both", OKAY, 28)(12.4).move_to([0, -2.4, 0]))

    def _flow(self, y=.9):
        n = [node(a, 3.6, 1.3, c, sub=b, at=(x, y, 0), size=24) for a, b, c, x in (("Gyro", "angular velocity", CYAN, -4.6), ("Prediction", "rotate the estimate", CYAN, 0), ("Estimate", "quaternion", OKAY, 4.6))]
        return n, [link(n[0], n[1]), link(n[1], n[2])]

    def p_filt_2(self, t):
        n, k = self._flow()
        self.show([label("Step 1: prediction", CYAN, 28, weight="BOLD").move_to([-6.4, 2.25, 0], aligned_edge=LEFT)])
        t.at("The prediction rotates", *n, *k)
        t.at("For a constant rate", callout("Exact formula for a constant rate", CYAN, 28)(12.8).move_to([0, -.75, 0]))
        t.at("This part alone would", callout("Alone: integration of the gyro, including the bias", ERR, 28)(12.8).move_to([0, -2.1, 0]))

    def p_filt_3(self, t):
        self.steps(t, (("", callout("Measured and predicted vertical direction", AMBER, 28, head="Step 2: correction")), ("The estimate is rotated", callout("Rotation by a small fraction of the difference", CYAN, 28)), ("The correction is only", eq(r"\bigl|\,|\mathbf f| - g\,\bigr| < \text{limit}", size=54, color=OKAY, cap="Gate"))), gap=0.6)

    def p_filt_4(self, t):
        w = np.linspace(-2, 2, 90)
        s = 1j * 10 ** w
        lo, hi = np.abs(1 / (1 + s)), np.abs(s / (1 + s))
        assert np.allclose(1 / (1 + s) + s / (1 + s), 1)
        P = Plot((-6.5, 1.4, -2.7, 2.4), (-2, 2), (0, 1.2), "Frequency / crossover frequency", "Gain", [-2, -1, 0, 1, 2], [0, .5, 1], fx=lambda v: f"{10. ** v:g}")
        led = self.ledger(self.TX, callout("High-pass", CYAN, 28, head="Integrated gyro"), callout("Low-pass", AMBER, 28, head="Accelerometer"), callout("Correct signal unchanged", OKAY, 28, head="Sum of both = 1"), gap=0.6)
        self.show([P])
        t.at("The integrated gyro signal", P.line(w, hi, CYAN, 6), led[0])
        t.at("the accelerometer signal passes", P.line(w, lo, AMBER, 6), led[1])
        t.at("The sum of the", P.line(w, np.ones(90), OKAY, 5, dash=True), led[2])

    def _err(self):
        return Plot((-6.5, 1.4, -2.7, 2.4), (0, 60), (0, 20), "Time, s", "Error of the vertical direction, °", [0, 10, 20, 30, 40, 50, 60], [0, 5, 10, 15, 20])

    def p_filt_5(self, t):
        d = data("filter")
        assert abs(d["gyro_deg"][-1] - 17.2) < .3 and np.abs(d["x_gyro"]).max() < .1
        P = self._err()
        led = self.ledger(self.TX, callout("17° per minute", ERR, 28, head="Gyro only"), callout("Below 10 cm for 2 min", OKAY, 28, head="Position error"), callout("Unstable", ERR, 28, head="Afterwards"), gap=0.6)
        self.show([P])
        t.at("the software uses only", P.line(d["t"], d["gyro_deg"], ERR, 6), P.tag("gyro only", 34, 9.8, ERR, LEFT, .5, 23))
        t.at("The error of the", led[0])
        t.at("The position error nevertheless", led[1])
        t.at("Then the vehicle becomes", led[2])

    def p_filt_6(self, t):
        d = data("short")
        i = int(np.argmax(d["acc_deg"] > 60))
        assert 5 < d["t"][np.argmax(d["acc_deg"] > 50)] < 6 < d["t"][i] < 6.2 and abs(d["t"][-1] - 7.5) < .06
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 8), (0, 60), "Time, s", "Error of the vertical direction, °", [0, 2, 4, 6, 8], [0, 20, 40, 60])
        led = self.ledger(self.TX, callout("Always level", AMBER, 28, head="Estimate"), callout("Over 50° within 6 s", ERR, 28, head="Error"), callout("After 7.5 s", ERR, 28, head="Ground contact"), gap=0.6)
        self.show([P])
        t.at("The estimate always shows", led[0])
        t.at("Within six seconds", P.line(d["t"][:i], d["acc_deg"][:i], ERR, 5), led[1])
        t.at("The vehicle hits", P.line([7.5, 7.5], [0, 60], DIM, 3, dash=True), P.tag("ground", 7.5, 30, DIM, LEFT, .12, 22), led[2])

    def p_filt_7(self, t):
        d = data("filter")
        assert d["both_deg"].max() < 1
        P = self._err()
        led = self.ledger(self.TX, callout("Below 1°", OKAY, 28, head="Both sensors"), callout("0.2 °/s", CYAN, 28, head="Gyro bias"), callout("Your derivation", AMBER, 28, head="Remaining error"), gap=0.6)
        self.show([P, P.line(d["t"], d["gyro_deg"], ERR, 4), P.line(d["t"], d["both_deg"], OKAY, 6), P.tag("both sensors", 40, 1.2, OKAY, UP, .15, 23), P.tag("gyro only", 34, 9.8, ERR, LEFT, .5, 23), led[0]])
        t.at("The bias of our", led[1])
        t.at("How the remaining error", led[2])

    def p_filt_8(self, t):
        self.steps(t, (("", callout("Not corrected: 12° in one minute", ERR, 28, head="Heading")), ("In addition, the filter", callout("Not estimated", AMBER, 28, head="Gyro bias")), ("A Kalman filter can", callout("Kalman filter, with a model of the complete system", CYAN, 28, head="Alternative"))), gap=0.7)

    def p_filt_9(self, t):
        self.steps(t, (("", callout("Fast sensor with drift + noisy sensor without drift", CYAN, 28)), ("Neither of them", callout("Neither is sufficient alone", ERR, 28)), ("The heading needs", callout("Heading: additional sensor", AMBER, 28)), ("A small position error", callout("Small position error ≠ correct attitude", OKAY, 28))), self.KEY, 0.45)

    # -- 7 time ---------------------------------------------------------------------------------------------------------------
    def p_time_1(self, t):
        names = (("Sensors", AMBER), ("Filter", CYAN), ("Controllers", CYAN), ("Allocation", CYAN), ("Plant", AMBER))
        n = [node(a, 2.3, 1.1, c, at=(-5.5 + 2.75 * i, 1.0, 0), size=23) for i, (a, c) in enumerate(names)]
        k = [link(a, b) for a, b in zip(n, n[1:])]
        self.show([label("One cycle of 4 ms", INK, 28, weight="BOLD").move_to([0, 2.25, 0])])
        t.at("the sensors are sampled", n[0])
        t.at("The filter updates", n[1], k[0], n[2], k[1], n[3], k[2])
        t.at("Then the plant", n[4], k[3], callout("One interval with constant thrusts", AMBER, 28, head="Plant")(12.8).move_to([0, -.7, 0]))
        t.at("This order is part", callout("The order is part of the specification", OKAY, 28)(12.8).move_to([0, -2.2, 0]))

    def p_time_2(self, t):
        self.steps(t, (("", callout("The software still runs", AMBER, 28, head="Changed order")), ("the controllers use", callout("Attitude of the previous cycle: 4 ms of delay", ERR, 28, head="Filter after the controllers")), ("two implementations no longer", callout("Implementations no longer agree number for number", CYAN, 28, head="Consequence"))), gap=0.7)

    def p_time_3(self, t):
        self.steps(t, (("", callout("Mars helicopter Ingenuity, sixth flight", CYAN, 28)), ("one image of the", bullet("One image of the navigation camera lost", size=28)), ("All later images received", bullet("Wrong time stamps on all later images", size=28)), ("corrected the estimate", bullet("Estimate corrected with old information", size=28)), ("The vehicle began to", callout("Oscillation, more than 20°", ERR, 28))), gap=0.42)

    def p_time_4(self, t):
        self.steps(t, (("", callout("Safe, about 5 m from the planned position", OKAY, 28, head="Landing")), ("The error was only", callout("Relation between measurement and time", ERR, 28, head="Error")), ("one reason for the", callout("Stability margin of the controller", CYAN, 28, head="One reason for the safe landing"))), gap=0.7)

    def _tilt(self, hi, ticks):
        return Plot((-6.5, 1.4, -2.7, 2.4), (3, 7.5), (0, hi), "Time, s", "Inclination, °", [3, 4, 5, 6, 7], ticks)

    def p_time_5(self, t):
        tab = self._table(["Delay", "Largest inclination", "Position error"], [["0 ms", "0.3°", "1.5 cm"], ["80 ms", "0.7°", "1.5 cm"]], align="rrr", size=30, dy=1.05, width=11.8, colors={0: OKAY, 1: AMBER}, at=(-5.9, 2.1))
        self.show([tab.head, tab.r[0]])
        t.at("With eighty milliseconds", tab.r[1])
        t.at("The position error doesn't", callout("Position alone doesn't show the smaller margin", ERR, 28)(11.8).move_to([0, -1.9, 0]))

    def p_time_6(self, t):
        d = data("short")
        P = self._tilt(40, [0, 10, 20, 30, 40])
        led = self.ledger(self.TX, callout("Crash after 4 s", ERR, 28, head="150 ms"), callout("Crash after about 40 s", AMBER, 28, head="100 ms"), callout("Would have passed", CYAN, 28, head="Short test"), gap=0.6)
        n = d["t"] >= 3
        k = n & (d["t"] < d["t"][np.argmax(d["tilt150"] > 40)])
        assert k.sum() > 50
        self.show([P, P.line([4, 4], [0, 40], DIM, 3, dash=True), P.tag("delay starts", 4, 36, DIM, RIGHT, .15, 22), P.line(d["t"][n], d["tilt0"][n], OKAY, 4), P.line(d["t"][k], d["tilt150"][k], ERR, 5), P.tag("150 ms", 6.3, 20, ERR, LEFT, .2, 23), P.tag("0 ms", 3.4, 1.0, OKAY, UP, .15, 23)])
        t.at("The vehicle hits the", led[0])
        t.at("With one hundred milliseconds", led[1])
        t.at("A short test would", led[2])

    def p_time_7(self, t):
        self.steps(t, (("", callout("Every measurement with its time", CYAN, 28, head="Conclusion 1")), ("In addition, the permitted", callout("Permitted delay in the documentation", AMBER, 28, head="Conclusion 2")), ("You need to know", callout("Distance from instability, not only stability", OKAY, 28))), gap=0.7)

    def p_time_8(self, t):
        self.steps(t, (("", callout("Order and sampling interval are specified", CYAN, 28)), ("Delay reduces the stability", callout("Delay reduces the margin before it's visible", ERR, 28)), ("Increase the delay", callout("Increase it until the loop fails; record the limit", OKAY, 28))), self.KEY, 0.7)

    # -- 8 requirements -------------------------------------------------------------------------------------------------------
    def _req(self, vals=False):
        rows = [["Hover, position, t ≥ 3 s", "10 cm", "1.6 cm"], ["Hover, vertical direction", "1°", "0.8°"], ["Step of 2 m, within 25 cm", "3 s", "1.2 s"], ["Step of 2 m, overshoot", "25 cm", "19 cm"]]
        return self._table(["Requirement", "Limit", "Result" if vals else ""], [[a, b, c if vals else ""] for a, b, c in rows], align="lrr", size=28, dy=.8, width=12.4, colors={}, at=(-6.2, 2.2))

    def p_req_1(self, t):
        tab = self._req()
        self.show([callout("Number, time interval, conditions", CYAN, 28)(12.4).move_to([0, -2.5, 0]), tab.head])
        t.at("In hover, the position", tab.r[0])
        t.at("The estimated vertical", tab.r[1])

    def p_req_2(self, t):
        tab = self._req()
        self.show([tab.head, tab.r[0], tab.r[1]])
        t.at("After three seconds", tab.r[2])
        t.at("the overshoot must", tab.r[3])
        t.at("All three requirements are", callout("Evaluated with the recorded true state", CYAN, 28)(12.4).move_to([0, -2.5, 0]))

    def p_req_3(self, t):
        d = data("runs")
        i = d["t"][np.abs(d["step_north"] - 2) > .25].max()
        assert abs(d["step_north"].max() - 2.185) < .005 and 1.1 <= i <= 1.3
        tab = self._req(True)
        self.show([tab.head])
        t.at("the largest position error", tab.r[0])
        t.at("the largest direction error", tab.r[1])
        t.at("After the step, the", tab.r[2])
        t.at("the overshoot is", tab.r[3], callout("Nominal vehicle: all fulfilled", OKAY, 28)(12.4).move_to([0, -2.5, 0]))

    def p_req_4(self, t):
        tab = self._table(["Parameter", "Range"], [["Mass", "±12 %"], ["Moments of inertia", "±15 %"], ["Sensor biases", "±150 % of the nominal value"]], align="ll", size=30, dy=1.0, width=12.0, colors={0: ERR, 1: CYAN, 2: AMBER}, at=(-6.0, 2.1))
        self.show([callout("100 hover runs, random combinations", INK, 28)(12.0).move_to([0, -2.4, 0]), tab.head])
        t.at("We therefore vary", tab.r[0])
        t.at("the moments of inertia", tab.r[1])
        t.at("the sensor biases", tab.r[2])

    def p_req_5(self, t):
        d = data("montecarlo")
        m, w = d["mass_dev_pct"], d["worst_cm"]
        ok = w <= 10
        assert len(w) == 100 and ok.sum() == 45 and ok[abs(m) < 6].all() and not ok[abs(m) > 6.5].any()
        P = Plot((-6.5, 1.4, -2.7, 2.4), (-12, 12), (0, 20), "Deviation of the mass, %", "Largest error after 3 s, cm", [-12, -6, 0, 6, 12], [0, 5, 10, 15, 20])
        led = self.ledger(self.TX, callout("45 of 100", ERR, 28, head="Requirement fulfilled"), callout("Deviation of the mass", AMBER, 28, head="Reason"), callout("Between 6 and 6.5 %", CYAN, 28, head="Limit"), gap=0.6)
        self.show([P, P.line([-12, 12], [10, 10], INK, 3, dash=True), P.dots(m[ok], w[ok], OKAY, .06), P.dots(m[~ok], w[~ok], ERR, .06), led[0]])
        t.at("The error is determined", led[1])
        t.at("All runs with a", led[2])

    def p_req_6(self, t):
        self.steps(t, (("", callout("Changing the limit quietly until the test passes", ERR, 28, head="Not permitted")), ("The controller can be", bullet("Improve the controller", size=28)), ("the requirement can receive", bullet("Longer settling time, with a justification", size=28)), ("the permitted mass deviation", bullet("Limit the mass deviation to 5 %", size=28))), gap=0.55)

    def p_req_7(self, t):
        self.steps(t, (("", callout("100 of 100 runs pass, largest error 8 cm", OKAY, 28, head="Mass deviation up to 5 %")), ("The simulation has thus", callout("Requirement for the operation", CYAN, 28, head="New result")), ("The mass has to", callout("Measure the mass, update the parameter", AMBER, 28, head="Before the flight"))), gap=0.7)

    def p_req_8(self, t):
        self.steps(t, (("", label("Checks of the test environment", CYAN, 28, weight="BOLD")), ("The recorded states must", bullet("Recorded states satisfy the plant equations", size=28)), ("The software must not", bullet("No access to the true values", size=28)), ("a deliberately wrong controller", callout("Must fail", ERR, 28, head="Deliberately wrong controller"))), gap=0.55)

    def p_req_9(self, t):
        self.steps(t, (("", callout("Number, time interval, conditions", CYAN, 28)), ("One nominal run", callout("One nominal run isn't sufficient", ERR, 28)), ("Vary the parameters", callout("Vary the parameters, find and record the limit", OKAY, 28))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        a, b, u, d = self._worlds(.9)
        self.show([a, b])
        t.at("only measurements and commands", u, d)
        t.at("The controllers form", callout("Position → attitude → angular velocity", CYAN, 28, head="Cascade: every inner loop is faster")(12.8).move_to([0, -1.9, 0]))

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Measures the thrust, not the inclination", ERR, 28, head="Accelerometer")), ("The complementary filter therefore", callout("Gyro + long-term statement of the accelerometer", CYAN, 28, head="Complementary filter")), ("The integral part removes", callout("Removes constant errors, can hide a wrong attitude", AMBER, 28, head="Integral part"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", label("Your work", CYAN, 28, weight="BOLD")), ("you implement the controllers", bullet("Controllers, allocation, filter, simulation loop", size=28)), ("you select the gains", bullet("Selection of the gains", size=28)), ("You derive the altitude", bullet("Altitude error with a wrong mass", size=28)), ("the attitude error with", bullet("Attitude error with a gyro bias", size=28))), gap=0.5)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Flight code in C", CYAN, 28, head="Next lecture")), ("It treats the rules", bullet("Rules for flight code", size=28)), ("the behaviour with invalid", bullet("Behaviour with invalid inputs", size=28)), ("the comparison of the", bullet("Comparison with the design model", size=28))), gap=0.55)
