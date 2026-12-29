"""m10.L1 Quadrotor model with six degrees of freedom: the pictures (script: L1_sixdof_model.script.md).

The tumbling motion comes from L1_tumble.csv. The file holds no simulator, because it is an exercise of the course.

Not shown: the direction of the thrust transformation, the rows of the mixer matrix, the relation between inclination and acceleration."""

from functools import lru_cache
from pathlib import Path

from adcs_academy.lecture_pro import *  # noqa: F403

G, M, ARM, CTAU, J = 9.81, 1.6, .20, .016, (.014, .016, .026)
STEPS = [20, 10, 5, 2.5]                                                                                             # ms
RK4 = [1.375e-5, 8.80e-7, 5.56e-8, 3.49e-9]                                                                          # m after 2 s
EULER = [.1459, .07346, .03692, .01852]


@lru_cache
def tumble():
    return np.loadtxt(Path(__file__).with_name("L1_tumble.csv"), delimiter=",", skiprows=1).T


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 10   Integration and verification   |   Lecture 1", CYAN, 24), para("Quadrotor model with six degrees of freedom", 13, 38, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 3.8, 1.0, c, at=(x, -.4, 0), size=24) for s, c, x in (("Rotation", CYAN, -4.6), ("Control loops", AMBER, 0), ("Motion of a point", OKAY, 4.6))]
        self.show([head])
        t.at("The previous modules treated", *b)
        t.at("Flight software has to", callout("One model for all of them", INK, 28)(12.8).move_to([0, -2.2, 0]))

    def p_open_2(self, t):
        self.steps(t, (("", callout("Four fixed rotors, no other actuators", CYAN, 28, head="Vehicle")), ("translation and rotation are", callout("Coupled, unstable without control", ERR, 28, head="Properties")), ("The same model structure", callout("Landers, launch vehicles, satellites with thrusters", OKAY, 28, head="Same structure"))), gap=0.7)

    def p_open_3(self, t):
        self.steps(t, (("", callout("Convention, not physics", ERR, 28, head="Typical errors")), ("for example a wrong", bullet("Wrong sign, rotation in the wrong direction", size=28)), ("A model with such", callout("Looks plausible", AMBER, 28, head="Danger")), ("The second main topic", callout("Systematic verification", OKAY, 28, head="Remedy"))), gap=0.45)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Quaternions, Euler's equation, numerical integration", CYAN, 27, head="Assumed (modules 1 and 2)")), ("Two derivations are", label("Your own work", AMBER, 28, weight="BOLD")), ("These are one row", bullet("One row of the mixer matrix", size=28)), ("the horizontal acceleration", bullet("Horizontal acceleration of an inclined vehicle", size=28))), gap=0.55)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one defines", "section two the state", "Sections three and four", "describe the translation and", "Section five examines", "Section six covers", "Section seven is", "section eight about"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("write the equations of", bullet("Equations of motion with a quaternion", size=28)), ("You can describe how", bullet("Four thrusts: one force, three torques", size=28)), ("You can name five", bullet("Five tests for a simulator", size=28)), ("which errors each", bullet("Errors that each test detects", size=28))), self.WIDE, 0.5)

    # -- 1 frames -------------------------------------------------------------------------------------------------------------
    def _axes(self, o, names, c, s=1.0):
        """Oblique view: first axis up to the right, second to the right, third down."""
        o = np.array([*o, 0.0])
        d = [np.array([1.35, 1.0, 0]) * s, np.array([2.0, -.15, 0]) * s, np.array([0, -1.7, 0]) * s]
        e = [np.array([.3, .3, 0]), np.array([.35, 0, 0]), np.array([.0, -.3, 0])]
        return [VGroup(arrow2(o, o + v, c, 6), label(n, c, 23).move_to(o + v + q + (RIGHT * .12 * len(n) if i < 2 else 0))) for i, (v, n, q) in enumerate(zip(d, names, e))]

    def p_frames_1(self, t):
        ax = self._axes((-4.8, .6), ("north", "east", "down"), CYAN, 1.15)
        led = self.ledger(self.TX, callout("Fixed to the ground", CYAN, 28, head="World frame"), callout("North, east, down (NED)", AMBER, 28, head="Axes"), gap=0.8)
        self.show([Dot([-4.8, .6, 0], .1, color=INK), led[0]])
        t.at("The first axis points north", ax[0])
        t.at("the second axis east", ax[1])
        t.at("the third axis down", ax[2])
        t.at("The frame is called", led[1])

    def p_frames_2(self, t):
        tab = self._table(["Quantity", "In the NED frame"], [["Gravity", "positive third component"], ["Altitude", "negative third coordinate"], ["Altitude 10 m", "third coordinate −10 m"], ["Climb", "negative vertical velocity"]], align="ll", size=29, dy=.95, width=12.0, colors={0: AMBER, 1: CYAN}, at=(-6.0, 2.0))
        self.show([tab.head])
        t.at("Gravity acts in the", tab.r[0])
        t.at("The altitude is the", tab.r[1])
        t.at("A vehicle at an", tab.r[2])
        t.at("a climb means", tab.r[3])

    def _quad(self, c, s=1.0, spin=False, on=(1, 2, 3, 4), nums=True):
        """Top view, forward is up."""
        c = np.array([*c, 0.0])
        pos = {1: (1, 1), 2: (-1, -1), 3: (-1, 1), 4: (1, -1)}
        out = VGroup(*[Line(c, c + np.array([x, y, 0]) * s * .56, color="#5c6878", stroke_width=9) for x, y in pos.values()])
        out.add(Rectangle(width=.7 * s, height=.95 * s, color=INK, fill_color=PANEL, fill_opacity=1, stroke_width=3).move_to(c))
        for i, (x, y) in pos.items():
            col = (CYAN if i < 3 else AMBER) if i in on else "#5c6878"
            p = c + np.array([x, y, 0]) * s
            out.add(Circle(radius=.62 * s, color=col, stroke_width=4, fill_color=PANEL, fill_opacity=1).move_to(p))
            if nums:
                out.add(label(str(i), col, 28).move_to(p))
            if spin:
                a0, a = (np.radians(20), np.radians(250)) if i < 3 else (np.radians(160), -np.radians(250))
                arc = Arc(radius=.42 * s, start_angle=a0, angle=a, color=col, stroke_width=4).move_arc_center_to(p)
                arc.add_tip(tip_length=.16, tip_width=.16)
                out.add(arc)
        return out

    def p_frames_3(self, t):
        ax = self._axes((-4.8, .6), ("forward", "right", "down"), AMBER, 1.15)
        led = self.ledger(self.TX, callout("Centre of mass", CYAN, 28, head="Origin"), callout("Forward, right, down (FRD)", AMBER, 27, head="Axes"), callout("Roll, pitch, yaw", OKAY, 28, head="Rotations"), gap=0.6)
        self.show([Dot([-4.8, .6, 0], .1, color=INK)])
        t.at("Its origin is", led[0])
        t.at("The first axis points forward", *ax, led[1])
        t.at("Rotations about these axes", led[2])

    def p_frames_4(self, t):
        tab = self._table(["Rotation", "Axis", "Positive direction"], [["Roll", "forward", "right side down"], ["Pitch", "right", "nose up"], ["Yaw", "down", "nose to the right"]], align="lll", size=30, dy=1.0, width=12.4, colors={}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("positive roll lowers", tab.r[0])
        t.at("Positive pitch raises", tab.r[1])
        t.at("positive yaw turns", tab.r[2])
        t.at("They're the reference", callout("Reference for every sign check", OKAY, 28)(12.4).move_to([0, -2.4, 0]))

    def p_frames_5(self, t):
        tab = self._table(["Convention", "Third world axis", "Gravity", "Thrust"], [["This course", "down", "+", "−"], ["Faessler et al. 2018", "up", "−", "+"]], align="llll", size=29, dy=1.05, width=12.8, colors={0: CYAN, 1: AMBER}, at=(-6.4, 2.0))
        self.show([tab.head, tab.r[0]])
        t.at("whose third axis points", tab.r[1])
        t.at("Many robotics programs", callout("Forward, left, up", DIM, 28, head="Body frame of many robotics programs")(12.8).move_to([0, -1.9, 0]))

    def p_frames_6(self, t):
        self.steps(t, (("", callout("Equations from two conventions combined", ERR, 28, head="Problem")), ("Read the definitions", callout("Read the definitions first", CYAN, 28, head="Sources")), ("In software, state", callout("Frame and unit of every input and output", AMBER, 28, head="Interfaces")), ("A conversion belongs", label("Conversions in one place only", OKAY, 28))), gap=0.42)

    def p_frames_7(self, t):
        self.steps(t, (("", callout("World: north, east, down", CYAN, 28)), ("The body frame has", callout("Body: forward, right, down", AMBER, 28)), ("Altitude is the negative", callout("Altitude = −z", INK, 28)), ("The attitude describes", callout("Attitude: from the world frame into the body frame", OKAY, 28))), self.KEY, 0.45)

    # -- 2 state --------------------------------------------------------------------------------------------------------------
    def p_state_1(self, t):
        self.steps(t, (("", callout("Everything needed to predict the future motion", CYAN, 28, head="State")), ("the position and the", bullet("Position and velocity of the centre of mass", size=28)), ("the attitude, and the", bullet("Attitude and angular velocity", size=28)), ("The inputs are", callout("Thrusts of the four rotors", AMBER, 28, head="Inputs"))), gap=0.5)

    def _state(self):
        return self._table(["Quantity", "Symbol", "Frame", "Numbers"], [["Position", "p", "world", "3"], ["Velocity", "v", "world", "3"], ["Attitude", "q", "world → body", "4"], ["Angular velocity", "ω", "body", "3"]], align="lllr", size=30, dy=.95, width=12.8, colors={0: CYAN, 1: CYAN, 2: OKAY, 3: AMBER}, at=(-6.4, 2.0))

    def p_state_2(self, t):
        tab = self._state()
        self.show([tab.head])
        t.at("Position and velocity are", tab.r[0], tab.r[1])
        t.at("The quaternion transforms", tab.r[2])
        t.at("The angular velocity describes", tab.r[3])

    def p_state_3(self, t):
        self.steps(t, (("", callout("Measures the rates in the body frame", AMBER, 28, head="Rate gyro")), ("The first choice corresponds", callout("Reports the position relative to the ground", CYAN, 28, head="Navigation")), ("The state vector therefore", callout("State matches the inputs of the flight software", OKAY, 28, head="Result"))), gap=0.7)

    def p_state_4(self, t):
        self.steps(t, (("", eq(r"3 + 3 + 4 + 3 = 13", size=60, color=AMBER, cap="Components of the state")), ("But a rigid body", eq(r"2 \times 6 = 12", size=56, color=CYAN, cap="Six degrees of freedom, position and rate")), ("The quaternion contains", eq(r"|\mathbf q| = 1", size=56, color=OKAY, cap="One redundant component"))), gap=0.6)

    def p_state_5(self, t):
        self.steps(t, (("", callout("Constraint |q| = 1", CYAN, 28, head="To be maintained")), ("a numerical integration doesn't", callout("Exact in the equations, not in the integration", ERR, 28, head="Drift")), ("The quaternion is therefore", callout("Normalised after each step", OKAY, 28, head="Measure")), ("The order of the", label("One order of the 13 numbers in the complete program", AMBER, 27))), gap=0.42)

    def p_state_6(self, t):
        self.steps(t, (("", callout("13 components", CYAN, 28)), ("Position and velocity are", callout("p, v in the world frame; ω in the body frame", AMBER, 28)), ("The quaternion connects", callout("q connects the frames: 4 components, 1 constraint", OKAY, 28))), self.KEY, 0.7)

    # -- 3 translation --------------------------------------------------------------------------------------------------------
    def p_trans_1(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf p} = \mathbf v", size=60, color=CYAN, cap="Kinematics, both in the world frame")), ("The second equation is", eq(r"\dot{\mathbf v} = \frac{1}{m}\sum \mathbf F", size=60, color=AMBER, cap="Newton's law"))), gap=0.9)

    def p_trans_2(self, t):
        tab = self._table(["Frame", "Newton's law"], [["inertial", "simple form"], ["rotating", "additional terms"]], align="ll", size=30, dy=1.05, width=11.4, colors={0: OKAY, 1: ERR}, at=(-5.7, 2.0))
        self.show([tab.head, tab.r[0]])
        t.at("In a rotating frame", tab.r[1])
        t.at("We therefore write", callout("Translation in the world frame", CYAN, 28)(11.4).move_to([0, -2.1, 0]))

    def p_trans_3(self, t):
        c = 2 * 7.292e-5 * 15
        assert 2.1e-3 < c < 2.25e-3 and G / c > 4000
        self.steps(t, (("", callout("The world frame rotates with the Earth", CYAN, 28)), ("The Coriolis acceleration at", eq(r"2\,\Omega\,v = 2.2\ \mathrm{mm/s^2}", size=54, color=AMBER, cap="At 15 m/s")), ("four thousand times smaller", callout("Neglected and documented as an assumption", OKAY, 28, head="More than 4000 times smaller than gravity"))), gap=0.6)

    def _side(self, c, deg, s=1.0):
        """Rear view of an inclined quadrotor with thrust and weight."""
        c = np.array([*c, 0.0])
        r = np.array([np.cos(np.radians(deg)), -np.sin(np.radians(deg)), 0])
        u = np.array([np.sin(np.radians(deg)), np.cos(np.radians(deg)), 0])
        g = VGroup(Line(c - 1.7 * s * r, c + 1.7 * s * r, color=INK, stroke_width=9))
        for q in (-1, 1):
            m = c + q * 1.5 * s * r
            g.add(Line(m, m + .32 * s * u, color=INK, stroke_width=6), Line(m + .32 * s * u - .62 * s * r, m + .32 * s * u + .62 * s * r, color=CYAN, stroke_width=6))
        return g, arrow2(c, c + 2.1 * s * u, AMBER, 7), arrow2(c, c + DOWN * 2.1 * s, ERR, 7), u

    def p_trans_4(self, t):
        c = (-2.8, -.1)
        q, T, W, u = self._side(c, 22)
        led = self.ledger(self.TX, callout("Constant in the world frame", ERR, 28, head="Gravity"), callout("Constant direction in the body frame", AMBER, 28, head="Thrust"), gap=0.8)
        self.show([q])
        t.at("Gravity is constant", W, label("weight", ERR, 24).move_to([-3.7, -1.9, 0]), led[0])
        t.at("The thrust is the sum", T, label("thrust", AMBER, 24).move_to([-3.0, 1.75, 0]), led[1])

    def p_trans_5(self, t):
        n = [node(s, 3.7, 1.2, c, sub=u, at=(x, 1.0, 0), size=24) for s, u, c, x in (("Thrust", "body frame", AMBER, -4.6), ("Transformation", "attitude", CYAN, 0), ("Force", "world frame", OKAY, 4.6))]
        self.show([n[0], n[1], n[2], link(n[0], n[1]), link(n[1], n[2])])
        t.at("The attitude matrix from", eq(r"A(\mathbf q):\ \text{world} \to \text{body}", size=48, color=CYAN)(12.8).move_to([0, -.8, 0]))
        t.at("You have to decide", callout("The matrix or its transpose? Your decision", AMBER, 28)(12.8).move_to([0, -2.3, 0]))

    def p_trans_6(self, t):
        self.steps(t, (("", callout("Same force with both matrices, for every heading", ERR, 28, head="Level vehicle")), ("The hover test therefore", callout("Passes with the wrong matrix", AMBER, 28, head="Hover test")), ("Only a test with", callout("Known direction of motion", OKAY, 28, head="Test with an inclined vehicle"))), gap=0.7)

    def p_trans_7(self, t):
        self.steps(t, (("", callout("World frame, because Newton's law needs an inertial frame", CYAN, 27)), ("The thrust is constant", callout("Thrust transformed with the current attitude", AMBER, 28)), ("This transformation is", callout("Coupling between rotation and translation", OKAY, 28))), self.KEY, 0.7)

    # -- 4 rotation -----------------------------------------------------------------------------------------------------------
    def p_rot_1(self, t):
        tab = self._table(["Frame", "Inertia tensor"], [["body", "constant"], ["world", "changes with every rotation"]], align="ll", size=30, dy=1.05, width=11.4, colors={0: OKAY, 1: ERR}, at=(-5.7, 2.0))
        self.show([tab.head])
        t.at("Expressed in the body", tab.r[0])
        t.at("In the world frame it", tab.r[1])
        t.at("it would have to be", callout("Rotation in the body frame", CYAN, 28)(11.4).move_to([0, -2.1, 0]))

    def p_rot_2(self, t):
        self.steps(t, (("", eq(r"J\dot{\boldsymbol\omega} = \boldsymbol\tau - \boldsymbol\omega \times J\boldsymbol\omega", size=60, color=AMBER, cap="Euler's equation, body frame")), ("The derivative of the", callout("Torque of the rotors", CYAN, 28, head="τ")), ("This term is the", callout("Gyroscopic term, because the body frame rotates", ERR, 28, head="ω × Jω"))), gap=0.6)

    def p_rot_3(self, t):
        self.steps(t, (("", callout("Small: products of two rates", CYAN, 28, head="Slow flight")), ("In a fast manoeuvre", callout("Couples the three axes", AMBER, 28, head="Fast manoeuvre")), ("about its intermediate axis", callout("Turns the axis over, without any torque", ERR, 28, head="Rotation about the intermediate axis"))), gap=0.7)

    def p_rot_4(self, t):
        d = tumble()
        assert abs(d[2][0] - 8) < 1e-6 and (np.diff(np.sign(d[2])) != 0).sum() == 2 and d[0][-1] > 9.9 and J[0] < J[1] < J[2]
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 10), (-9, 9), "Time, s", "Angular velocity, rad/s", [0, 2, 4, 6, 8, 10], [-8, -4, 0, 4, 8])
        led = self.ledger(self.TX, callout("8 rad/s in pitch, small disturbance", AMBER, 28, head="Start"), callout("Zero", CYAN, 28, head="Torque"), callout("Two reversals in 10 s", ERR, 28, head="Pitch rate"), gap=0.6)
        self.show([P])
        t.at("At the start", led[0])
        t.at("There's no torque", led[1])
        t.at("The pitch rate changes", P.line(d[0], d[1], DIM, 3), P.line(d[0], d[3], "#7a879a", 3), P.line(d[0], d[2], AMBER, 6), P.tag("pitch", 1.0, 8, AMBER, DOWN, .3, 23), led[2])

    def p_rot_5(self, t):
        self.steps(t, (("", eq(r"\dot{\mathbf q} = \tfrac12 \begin{bmatrix} \boldsymbol\omega \\ 0 \end{bmatrix} \otimes \mathbf q", size=56, color=AMBER, cap="Kinematic equation of the quaternion")), ("The angular velocity is", callout("Scalar component last, zero for ω", CYAN, 28)), ("The order of the", callout("Order of the factors: product convention of module 1", ERR, 28))), gap=0.6)

    def p_rot_6(self, t):
        tab = self._table(["Equation", "Type", "Frame"], [["Position", "kinematic", "world"], ["Velocity", "dynamic", "world"], ["Quaternion", "kinematic", "world → body"], ["Angular velocity", "dynamic", "body"]], align="lll", size=28, dy=.78, width=12.0, colors={1: AMBER, 3: AMBER}, at=(-6.0, 2.3))
        self.show([tab.head, *tab.r])
        t.at("They need only the", callout("Mass, inertia tensor, gravity; thrust and torques", CYAN, 27, head="Parameters and inputs")(12.0).move_to([0, -2.6, 0]))

    def p_rot_7(self, t):
        self.steps(t, (("", callout("Body frame: constant inertia tensor", CYAN, 28)), ("The price is", callout("Price: gyroscopic term", ERR, 28)), ("The quaternion is integrated", callout("Quaternion from the angular velocity", AMBER, 28)), ("With the two translational", callout("Complete model of a rigid body", OKAY, 28))), self.KEY, 0.45)

    # -- 5 coupling -----------------------------------------------------------------------------------------------------------
    def _chain(self, y=.9):
        names = (("Torque", AMBER), ("Rate", CYAN), ("Attitude", CYAN), ("Velocity", OKAY), ("Position", OKAY))
        n = [node(s, 2.15, 1.0, c, at=(-5.45 + 2.725 * i, y, 0), size=23) for i, (s, c) in enumerate(names)]
        return n, [link(a, b) for a, b in zip(n, n[1:])]

    def p_couple_1(self, t):
        n, k = self._chain()
        self.show([callout("No influence in this model", DIM, 28, head="Translation on rotation")(12.8).move_to([0, -1.6, 0])])
        t.at("so the rotation influences", n[2], n[3], k[2])
        t.at("Torques change the rates", n[0], n[1], k[0], k[1], n[4], k[3])

    def p_couple_2(self, t):
        self.steps(t, (("", callout("6 degrees of freedom, 4 inputs: underactuated", ERR, 28)), ("There's no actuator", callout("No actuator", AMBER, 28, head="Horizontal force")), ("the vehicle must first", callout("Rotate first, then accelerate", CYAN, 28, head="Horizontal acceleration")), ("The attitude can't be", label("Attitude and trajectory aren't independent", DIM, 28))), gap=0.45)

    def p_couple_3(self, t):
        q, T, W, u = self._side((-2.8, -.1), 2)
        led = self.ledger(self.TX, callout("Equal to the weight", AMBER, 28, head="Thrust"), callout("2°, torques zero", CYAN, 28, head="Initial roll angle"), callout("Stays at 2°", ERR, 28, head="Result"), gap=0.6)
        self.show([q, T, W, led[0]])
        t.at("The initial roll angle", led[1])
        t.at("the angle stays", led[2])

    def p_couple_4(self, t):
        a, b = G * np.sin(np.radians(2)), G * (1 - np.cos(np.radians(2)))
        s = np.linspace(0, 5, 60)
        assert abs(a / 2 - .171) < .001 and abs(4.5 * a - 1.54) < .01 and abs(12.5 * a - 4.28) < .01 and abs(12.5 * b - .075) < .001
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 5), (0, 5), "Time, s", "Displacement, m", [0, 1, 2, 3, 4, 5], [0, 1, 2, 3, 4, 5])
        led = self.ledger(self.TX, callout("0.17 m, 1.5 m, 4.3 m", AMBER, 28, head="After 1 s, 3 s, 5 s"), callout("7 cm after 5 s", CYAN, 28, head="Loss of altitude"), gap=0.8)
        self.show([P, P.line(s, a / 2 * s ** 2, AMBER, 6), P.tag("horizontal", 3.4, a / 2 * 3.4 ** 2, AMBER, LEFT, .25, 23)])
        t.at("After one second", P.dots([1, 3, 5], [a / 2, 4.5 * a, 12.5 * a], INK, .1), led[0])
        t.at("Meanwhile, the altitude", P.line(s, b / 2 * s ** 2, CYAN, 5), P.tag("loss of altitude", 2.6, .02, CYAN, UP, .15, 23), led[1])

    def p_couple_5(self, t):
        n, k = self._chain(1.1)
        self.show([*n, *k])
        t.at("From the torque to", callout("Four integrations", AMBER, 28, head="Torque to position")(12.8).move_to([0, -.7, 0]))
        t.at("Such a chain isn't", callout("Unstable without feedback, not visible in the altitude", ERR, 28)(12.8).move_to([0, -2.2, 0]))

    def p_couple_6(self, t):
        self.steps(t, (("", label("Not in the model", ERR, 28, weight="BOLD")), ("There's no aerodynamic", bullet("Aerodynamic drag, delay of the motors", size=28)), ("no gyroscopic torque", bullet("Gyroscopic torque of the rotors, ground effect", size=28)), ("Keep the list", callout("Keep the list with the model", OKAY, 28))), gap=0.55)

    def p_couple_7(self, t):
        self.steps(t, (("", callout("Four inputs, six degrees of freedom", CYAN, 28)), ("Horizontal motion requires", callout("Horizontal motion requires an inclination", AMBER, 28)), ("The model is a", callout("Chain of integrators, unstable without control", ERR, 28))), self.KEY, 0.7)

    # -- 6 rotors -------------------------------------------------------------------------------------------------------------
    def p_rotor_1(self, t):
        led = self.ledger(self.TX, callout("Between two arms", CYAN, 28, head="Forward axis"), callout("PX4: 1 front right, 2 rear left, 3 front left, 4 rear right", AMBER, 28, head="Numbering"), gap=0.8)
        self.show([self._quad((-2.9, -.5), 1.45), arrow2([-2.9, .3, 0], [-2.9, 2.2, 0], INK, 5), label("forward", DIM, 23).move_to([-2.05, 2.0, 0])])
        t.at("The forward axis lies", led[0])
        t.at("We use the numbering", led[1])

    def p_rotor_2(self, t):
        led = self.ledger(self.TX, callout("Counter-clockwise", CYAN, 28, head="Rotors 1 and 2"), callout("Clockwise", AMBER, 28, head="Rotors 3 and 4"), callout("Reaction torques balanced", OKAY, 28, head="Purpose"), gap=0.6)
        self.show([self._quad((-2.9, -.3), 1.55, spin=True), label("seen from above", DIM, 22).move_to([-2.9, 2.35, 0])])
        t.at("Rotors one and two turn", led[0])
        t.at("Rotors three and four turn", led[1])
        t.at("This arrangement balances", led[2])

    def p_rotor_3(self, t):
        self.steps(t, (("", callout("Part of the total thrust", CYAN, 28, head="First effect")), ("It also produces a", eq(r"\boldsymbol\tau_i = \mathbf r_i \times \mathbf f_i", size=58, color=AMBER, cap="Lever arm of rotor i")), ("This lever arm generates", callout("Roll and pitch torques", OKAY, 28))), gap=0.6)

    def p_rotor_4(self, t):
        self.steps(t, (("", callout("Motor turns the propeller against the drag", CYAN, 28, head="Reaction torque")), ("In this model, it's", eq(r"|\tau_{\mathrm{yaw},i}| = c_\tau\,f_i", size=58, color=AMBER, cap="Proportional to the thrust")), ("The constant of", callout("Unit: metre", OKAY, 28, head="Constant"))), gap=0.6)

    def p_rotor_5(self, t):
        led = self.ledger(self.TX, callout("Negative (left)", CYAN, 28, head="Roll torque"), callout("Positive (nose up)", AMBER, 28, head="Pitch torque"), callout("Positive (nose right)", OKAY, 28, head="Yaw torque"), gap=0.6)
        self.show([self._quad((-2.9, -.3), 1.55, spin=True, on=(1,)), label("more thrust", CYAN, 24).move_to([-.55, 2.45, 0])])
        t.at("The vehicle rolls", led[0])
        t.at("the pitch torque is", led[1])
        t.at("With the third axis", led[2])

    def p_rotor_6(self, t):
        self.steps(t, (("", eq(r"\begin{bmatrix} T \\ L \\ M \\ N \end{bmatrix} = B \begin{bmatrix} f_1 \\ f_2 \\ f_3 \\ f_4 \end{bmatrix}", size=50, color=AMBER, cap="Mixer matrix, four rows and four columns")), ("The entries are your", callout("Your derivation, column by column", CYAN, 28, head="Entries of B"))), gap=0.8)

    def p_rotor_7(self, t):
        self.steps(t, (("", eq(r"\mathbf f = B^{-1} \begin{bmatrix} T & L & M & N \end{bmatrix}^T", size=54, color=AMBER, cap="Control allocation")), ("the inverse matrix supplies", callout("Thrusts of the individual rotors", CYAN, 28, head="Result")), ("It fails if", callout("Negative thrust or more than the maximum", ERR, 28, head="Not possible"))), gap=0.6)

    def p_rotor_8(self, t):
        a = ARM / 2 ** .5
        assert round(a * 100) == 14 and 8.5 < a / CTAU < 9
        tab = self._table(["Axis", "Lever per newton", "Ratio"], [["Roll, pitch", "14 cm", "1"], ["Yaw", "1.6 cm", "1 / 9"]], align="lrr", size=30, dy=1.1, width=11.4, colors={0: CYAN, 1: ERR}, at=(-5.7, 2.0))
        self.show([tab.head])
        t.at("the lever arm for", tab.r[0])
        t.at("The constant of the", tab.r[1])
        t.at("Yaw is therefore", callout("Yaw is the slowest axis", AMBER, 28)(11.4).move_to([0, -2.1, 0]))

    def p_rotor_9(self, t):
        self.steps(t, (("", callout("Thrust, torque from the lever arm, reaction torque", CYAN, 28)), ("The mixer matrix combines", callout("Mixer matrix; its inverse is the control allocation", AMBER, 28)), ("Verify every sign", callout("Check the signs with one rotor alone", OKAY, 28))), self.KEY, 0.7)

    # -- 7 integration --------------------------------------------------------------------------------------------------------
    def p_integ_1(self, t):
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 8), (0, 1), "Time (steps)", "Thrust of a rotor", [0, 2, 4, 6, 8], [], fy=str)
        v = [.5, .62, .7, .66, .55, .47, .45, .5]
        led = self.ledger(self.TX, callout("Fixed length", CYAN, 28, head="Steps"), callout("Constant in a step", AMBER, 28, head="Rotor thrusts"), callout("Digital controller", OKAY, 28, head="Reason"), gap=0.6)
        self.show([P, *[P.line([i, i], [0, 1], "#5c6878", 2) for i in range(1, 9)], led[0]])
        t.at("During a step", *[P.line([i, i + 1], [a, a], AMBER, 8) for i, a in enumerate(v)], led[1])
        t.at("This corresponds to", led[2])

    def p_integ_2(self, t):
        self.steps(t, (("", callout("Runge-Kutta, fourth order", CYAN, 28, head="Method")), ("the derivatives are evaluated", bullet("Beginning, twice in the middle, end", size=28)), ("The new state results", eq(r"\mathbf x_{k+1} = \mathbf x_k + \tfrac{h}{6}\,(\mathbf y_1 + 2\,\mathbf y_2 + 2\,\mathbf y_3 + \mathbf y_4)", size=50, color=AMBER, cap="Weighted mean of the four derivatives"))), gap=0.65)

    def p_integ_3(self, t):
        self.steps(t, (("", eq(r"\mathbf q \leftarrow \frac{\mathbf q}{|\mathbf q|}", size=56, color=AMBER, cap="After each step")), ("In our example, with", callout("2 · 10⁻⁸ after 30 s, step 10 ms", CYAN, 28, head="Error of the magnitude")), ("The normalisation prevents", callout("No accumulation, but no correction of the direction", OKAY, 28, head="Effect"))), gap=0.55)

    def p_integ_4(self, t):
        tab = self._table(["Order of the method", "Error with half of the step"], [["1 (Euler)", "1/2"], ["4 (Runge-Kutta)", "1/16"]], align="ll", size=30, dy=1.1, width=12.0, colors={0: ERR, 1: OKAY}, at=(-6.0, 2.0))
        self.show([tab.head])
        t.at("With a method of fourth", tab.r[1])
        t.at("With a method of first", tab.r[0])
        t.at("This property can be", callout("Can be measured: used for the verification", CYAN, 28)(12.0).move_to([0, -2.1, 0]))

    def p_integ_5(self, t):
        assert round(RK4[0] * 1e6) == 14 and round(EULER[0] * 100) == 15
        tab = self._table(["Method", "Position error after 2 s"], [["Runge-Kutta", "14 µm"], ["Euler", "15 cm"]], align="lr", size=31, dy=1.1, width=11.0, colors={0: OKAY, 1: ERR}, at=(-5.5, 2.0))
        self.show([tab.head])
        t.at("our example has a", tab.r[0])
        t.at("The simple Euler method", tab.r[1], callout("Step of 20 ms", DIM, 28)(11.0).move_to([0, -2.1, 0]))

    def p_integ_6(self, t):
        self.steps(t, (("", callout("Fastest dynamics in the system", CYAN, 28, head="Second criterion")), ("With a controller", callout("Reaction within some tens of milliseconds", AMBER, 28, head="Rates")), ("A step of four", callout("4 ms: 15 000 steps for one minute", OKAY, 28, head="Choice"))), gap=0.7)

    def p_integ_7(self, t):
        self.steps(t, (("", callout("Runge-Kutta, fourth order, constant inputs", CYAN, 28)), ("The quaternion is normalised", callout("Normalise the quaternion after each step", AMBER, 28)), ("The step follows", callout("Step: accuracy and fastest dynamics", OKAY, 28))), self.KEY, 0.7)

    # -- 8 verification -------------------------------------------------------------------------------------------------------
    def p_verif_1(self, t):
        tab = self._table(["", "Question", "Needs"], [["Verification", "Are the equations solved correctly?", "no flight data"], ["Validation", "Do the equations describe reality?", "measurements"]], align="lll", size=27, dy=1.1, width=12.8, colors={0: CYAN, 1: AMBER}, at=(-6.4, 1.9))
        self.show([tab.head])
        t.at("Verification asks", tab.r[0])
        t.at("Validation asks", tab.r[1])

    def p_verif_2(self, t):
        self.steps(t, (("", callout("Equilibrium", CYAN, 28, head="Test 1")), ("each rotor carries", eq(r"f_i = \tfrac14\,m g \;\Rightarrow\; \dot{\mathbf x} = 0", size=56, color=AMBER, cap="Level, at rest")), ("Repeat the test", callout("With several headings", OKAY, 28, head="Repeat"))), gap=0.6)

    def p_verif_3(self, t):
        self.steps(t, (("", callout("Free fall", CYAN, 28, head="Test 2")), ("The acceleration must be", eq(r"T = 0 \;\Rightarrow\; \dot{\mathbf v} = \mathbf g", size=56, color=AMBER, cap="For every attitude and angular velocity")), ("A dependence on the", callout("Gravity in the wrong frame", ERR, 28, head="Dependence on the attitude"))), gap=0.6)

    def p_verif_4(self, t):
        tab = self._table(["Condition", "Constant quantity"], [["equal thrusts", "angular momentum, world frame"], ["equal thrusts", "rotational energy"], ["no thrust", "kinetic + potential energy"]], align="ll", size=30, dy=1.0, width=12.4, colors={}, at=(-6.2, 1.55))
        self.show([label("Test 3: conservation laws", CYAN, 28, weight="BOLD").move_to([-6.2, 2.1, 0], aligned_edge=LEFT), tab.head])
        t.at("The angular momentum in", tab.r[0], tab.r[1])
        t.at("Without thrust, the sum", tab.r[2])

    def p_verif_5(self, t):
        r = [RK4[i] / RK4[i + 1] for i in range(3)]
        assert all(15 < x < 17 for x in r) and all(1.9 < EULER[i] / EULER[i + 1] < 2.1 for i in range(3))
        P = Plot((-6.5, 1.4, -2.7, 2.4), (np.log10(2), np.log10(25)), (-9, 0), "Step, ms", "Position error after 2 s, m", [np.log10(2.5), np.log10(5), 1, np.log10(20)], [-8, -6, -4, -2, 0], fx=lambda v: f"{10 ** v:g}", fy=lambda v: "1" if v == 0 else "10" + "".join("⁻" if c == "-" else "⁰¹²³⁴⁵⁶⁷⁸⁹"[int(c)] for c in f"{v:g}"))
        x = np.log10(STEPS)
        led = self.ledger(self.TX, callout("Order of the integration", CYAN, 28, head="Test 4"), callout("Factor 16", OKAY, 28, head="Runge-Kutta"), callout("Factor 2", ERR, 28, head="Euler"), gap=0.6)
        self.show([P, led[0]])
        t.at("The diagram shows", P.line(x, np.log10(RK4), OKAY, 5), P.dots(x, np.log10(RK4), OKAY, .1), led[1])
        t.at("The Euler method", P.line(x, np.log10(EULER), ERR, 5), P.dots(x, np.log10(EULER), ERR, .1), led[2])

    def p_verif_6(self, t):
        tab = self._table(["", "Simulator", "Independent model"], [["Attitude", "quaternion", "attitude matrix"], ["Integration", "fixed step", "variable step"]], align="lll", size=30, dy=1.05, width=12.4, colors={}, at=(-6.2, 1.5))
        self.show([label("Test 5: independent model", CYAN, 28, weight="BOLD").move_to([-6.2, 2.1, 0], aligned_edge=LEFT), tab.head])
        t.at("it uses the attitude", tab.r[0])
        t.at("another integration method", tab.r[1])
        t.at("Both programs must", callout("Same trajectory for a general manoeuvre", OKAY, 28)(12.4).move_to([0, -2.2, 0]))

    def _matrix(self):
        return self._table(["Inserted error", "Hover", "Free fall", "Conserv.", "Order", "Indep."], [["Thrust transformation", "–", "–", "–", "–", "found"], ["Gyroscopic term missing", "–", "–", "found", "–", "found"], ["Order of the product", "–", "–", "found", "–", "found"], ["Rate with first order", "–", "–", "found", "found", "found"], ["Reaction torque, sign", "–", "–", "–", "–", "found"]], align="lccccc", size=26, dy=.83, width=13.0, colors={}, at=(-6.5, 2.15))

    def p_verif_7(self, t):
        tab = self._matrix()
        self.show([tab.head])
        for s, i in (("a wrong direction of", 0), ("a missing gyroscopic", 1), ("a wrong order of", 2), ("a rate that's integrated", 3), ("a wrong sign of", 4)):
            t.at(s, tab.r[i][0])

    def p_verif_8(self, t):
        tab = self._matrix()
        self.show([tab.head, *[r[0] for r in tab.r]])
        t.at("find none of these", *[r[j] for r in tab.r for j in (1, 2)])
        t.at("The conservation test", *[r[3] for r in tab.r])
        t.at("The order test finds", *[r[4] for r in tab.r])

    def p_verif_9(self, t):
        tab = self._matrix()
        last = tab.r[4][5]
        self.show([tab.head, *[c for r in tab.r for c in r[:5]], *[r[5] for r in tab.r[:4]], last])
        t.at("remains hidden", label("hidden", ERR, 26).move_to(last), FadeOut(last))

    def p_verif_10(self, t):
        tab = self._table(["Error", "Difference after 2 s", "Effect"], [["Thrust transformation", "15 m", "wrong direction"], ["Reaction torque", "14 cm", "yaw control unstable"]], align="lrl", size=28, dy=1.1, width=12.8, colors={0: AMBER, 1: ERR}, at=(-6.4, 2.0))
        self.show([tab.head])
        t.at("the wrong direction of", tab.r[0])
        t.at("The wrong reaction torque", tab.r[1])
        t.at("The size of the", callout("The size isn't a measure of the severity", CYAN, 28)(12.8).move_to([0, -2.1, 0]))

    def p_verif_11(self, t):
        self.steps(t, (("", callout("Equilibrium, free fall, conservation, order, independent model", CYAN, 27)), ("Each test covers", callout("Each test covers a part of the equations", AMBER, 28)), ("Repeat all of them", callout("Repeat automatically after every change", OKAY, 28))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("13 components", CYAN, 28, head="State")), ("The translation is written", callout("Translation: world.  Rotation: body", AMBER, 28, head="Frames")), ("The attitude determines", callout("Direction of the thrust", OKAY, 28, head="Coupling"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("One force, three torques, mixer matrix", CYAN, 28, head="Rotors")), ("The vehicle is underactuated", callout("Underactuated, unstable without control", ERR, 28, head="Vehicle")), ("Most errors concern", callout("Signs and transformations: combine the tests", OKAY, 28, head="Verification"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Mixer matrix, derivatives, integration step, energy", CYAN, 28, head="Exercise")), ("you derive one row", callout("One row of the matrix, horizontal acceleration", AMBER, 28, head="Derivations")), ("The tests of section", callout("Tests of section 8", OKAY, 28, head="Your own checks"))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Closed control loops around this model", CYAN, 28, head="Next lecture")), ("It adds the measurements", callout("Sensors, filter for the attitude", AMBER, 28)), ("a cascade of controllers", callout("Cascade from the position to the angular velocity", OKAY, 28))), self.KEY, 0.7)
