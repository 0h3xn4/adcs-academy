"""m01.L2 Euler angles and gimbal lock: the pictures (script: L2_euler_angles.script.md)."""

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
AS = D / 3600
H = 550.0                                                       # km, altitude
RO, PI_, YA = 30, 10, 4                                         # deg, the imaging attitude
A321, A123 = R1(RO * D) @ R2(PI_ * D) @ R3(YA * D), R3(YA * D) @ R2(PI_ * D) @ R1(RO * D)


def size(A):
    """The angle of a rotation matrix, deg."""
    s = np.linalg.norm([A[1, 2] - A[2, 1], A[2, 0] - A[0, 2], A[0, 1] - A[1, 0]]) / 2
    return np.degrees(np.arctan2(s, (np.trace(A) - 1) / 2))


def ground(A):
    """Where the line of sight (body axis 3) meets a flat ground, km."""
    return H * A[2, :2] / A[2, 2]


MISS = np.linalg.norm(ground(A321) - ground(A123))
assert round(size(A321 @ A123.T), 1) == 5.6 and round(MISS, 1) == 7.7 and round(np.degrees(np.arccos(A321[2, 2])), 1) == 31.5


def rate_matrix(ph, th):
    """omega = M (yaw rate, pitch rate, roll rate); angles in rad."""
    return np.column_stack([R1(ph) @ R2(th) @ [0, 0, 1], R1(ph) @ [0, 1, 0], [1, 0, 0]])


N0 = np.degrees(np.sqrt(398600.4418 / (6378.137 + H) ** 3))    # deg/s, orbital rate
assert round(360 / N0 / 60, 1) == 95.6 and round(N0, 3) == 0.063 and round(N0 * np.sin(5 * D), 4) == 0.0055
W = np.array([0.1, 0.1, 0.1])                                   # deg/s, constant body rate of section 5
NN_, BB_ = [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"]
ROT = r"R_1(\phi)\,R_2(\theta)\,R_3(\psi)"


class Lecture(ProLecture):

    # -- introduction ---------------------------------------------------------------------------------
    def p_open_1(self, t):
        v = View(-20, 20).at((3.7, -0.2), 1.9)
        head = VGroup(label("Module 1   Attitude representations   |   Lecture 2", CYAN, 25), para("Euler angles and gimbal lock", 7.0, 46, weight="BOLD")
                      ).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.6, 0], aligned_edge=LEFT)
        rows = [bullet(s)(6.4) for s in ("Requirements", "Operator displays", "Test reports")]
        VGroup(*rows).arrange(DOWN, buff=0.24, aligned_edge=LEFT).next_to(head, DOWN, buff=0.6, aligned_edge=LEFT)
        sat = satellite(v, lambda: np.eye(3), live=False)
        ax = frame3(v, lambda: np.eye(3), [r"\text{roll } \phi", r"\text{pitch } \theta", r"\text{yaw } \psi"], AXES, 1.05, sw=SW, size=EQS, live=False,
                    loffs=[(0, 0, 0), (-0.3, 0.45, 0), (0.75, -0.25, 0)])
        self.show([head, sat])
        t.at("three successive rotations", ax)
        t.at("requirements", rows[0])
        t.at("operator displays", rows[1])
        t.at("test reports", rows[2])

    def p_open_2(self, t):
        a = callout("roll = 10°,  pitch = 5°,  yaw = 3°", AMBER, 32)(8.0).move_to([0, 1.9, 0])
        q = self.ledger((-4.0, 6.0, -3.0, 0.8), label("Missing information", ERR, 27, weight="BOLD"), bullet("Rotation sequence (12 possibilities)", INK, 28, ERR),
                        bullet("Assignment of the symbols to the axes", INK, 28, ERR), bullet("The two frames", INK, 28, ERR), gap=0.42)
        self.show([])
        t.at("twelve different", q[0], q[1])
        t.at("different symbols", q[2])
        t.at("ten degrees roll", a)
        t.at("not a complete statement", q[3])

    def p_open_3(self, t):
        th = np.linspace(-89.6, 89.6, 400)
        p = Plot((-6.75, 1.4, -3.2, 2.7), (-90, 90), (0, 30), "Middle angle, deg", "Amplification of the angle rates", [-90, -45, 0, 45, 90], [0, 10, 20, 30])
        c = p.line(th, 1 / np.cos(th * D), AMBER, 5)
        led = self.ledger((2.0, 6.75, -3, 2.5), label("Three parameters", CYAN, 27, weight="BOLD"), bullet("Numbers not unique at singular points"), bullet("Rates unbounded"),
                          callout("Gimbal lock: a property of the description, not of the spacecraft", ERR), gap=0.5)
        self.show([p])
        t.at("by three numbers", led[0])
        t.at("not unique", led[1])
        t.at("become unbounded", led[2], Create(c))
        t.at("gimbal lock", led[3])

    def p_open_4(self, t):
        L, R = self.split(0.5)
        g1, g2 = ground(A321), ground(A123)
        x0, y0, k = -5.9, 1.4, 0.0112
        P = lambda g, z=0.0: np.array([x0 - k * g[1], y0 - 3.9 + k * g[0], 0])                     # noqa: E731
        sat = np.array([x0, y0 + 0.5, 0])
        body = satellite(View(-55, 10).at(sat, 0.42), lambda: np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1.0]]), live=False)
        gl = Line([L[0], y0 - 4.15, 0], [-0.7, y0 - 4.15, 0], color=DIM, stroke_width=4)
        A, B = np.array([x0 - k * g1[1], y0 - 4.15, 0]), np.array([x0 - k * g2[1] + 0.55, y0 - 4.15, 0])
        l1, l2 = Line(sat - [0, 0.3, 0], A, color=OKAY, stroke_width=4), Line(sat - [0, 0.3, 0], B, color=ERR, stroke_width=4)
        nad = DashedLine(sat - [0, 0.3, 0], [x0, y0 - 4.15, 0], color=DIM, stroke_width=3, dash_length=0.12)
        ta, tb = label("target", OKAY, 21).next_to(A, DOWN, buff=0.12).shift([-0.5, 0, 0]), label("received", ERR, 21).next_to(B, DOWN, buff=0.12).shift([0.5, 0, 0])
        nt = label("Not to scale", size=20).move_to([L[1] - 0.6, 2.4, 0])
        tab = Table(["Angle", "Value"], [["Roll φ", f"{RO}°"], ["Pitch θ", f"{PI_}°"], ["Yaw ψ", f"{YA}°"]], size=27, dy=0.68, width=5.0)
        tab.move_to([R[0] + 0.3, 2.2, 0], aligned_edge=UP + LEFT)
        c = callout(f"Reverse sequence at the receiver: {MISS:.1f} km from the target", ERR, 27)(6.2).move_to([R[0] + 0.3, -1.9, 0], aligned_edge=LEFT)
        self.show([body, gl, nad, nt])
        t.at("a target to the side", l1, ta)
        t.at("thirty degrees of roll", tab.head, tab.r[0])
        t.at("ten degrees of pitch", tab.r[1])
        t.at("four degrees of yaw", tab.r[2])
        t.at("the reverse sequence", l2, tb)
        t.at("almost eight", c)

    def p_open_5(self, t):
        L, R = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("From lecture 1.1", CYAN, 27, weight="BOLD"), bullet("Elementary rotations"),
                        bullet("Passive convention"), bullet("First rotation on the right"))
        b = self.ledger((R[0], R[1], -2.6, 1.9), label("Next lecture", CYAN, 27, weight="BOLD"), bullet("1.3  Quaternions: no singularity"))
        self.show([a[0]])
        t.at("the elementary rotations", a[1])
        t.at("the passive convention", a[2])
        t.at("the first rotation", a[3])
        t.at("Quaternions", *b)

    def p_open_6(self, t):
        rows = self.agenda()
        self.show([])
        t.at("We define", rows[0])
        t.at("compare the twelve", rows[1])
        t.at("extract the angles", rows[2])
        t.at("the angle rates", rows[3])
        t.at("the singularity", rows[4])
        t.at("recommendations", rows[5])

    def p_open_7(self, t):
        g = self.ledger((-5.6, 5.6, -2.7, 2.2), label("Objectives", CYAN, 28, weight="BOLD"), bullet("Convert between Euler angles and the attitude matrix", size=29),
                        bullet("Relate angle rates to gyro measurements", size=29), bullet("Explain gimbal lock from the rate equation", size=29),
                        bullet("Decide where Euler angles belong in a system", size=29), gap=0.5)
        self.show([g[0]])
        t.at("convert between", g[1])
        t.at("relate angle rates", g[2])
        t.at("explain gimbal lock", g[3])
        t.at("decide where", g[4])

    # -- 1 the 3-2-1 sequence ---------------------------------------------------------------------------
    def p_seq_1(self, t):
        xs, ns = (-5.4, -1.8, 1.8, 5.4), ("N", "N'", "N''", "B")
        n = [node(k, 1.5, 1.1, at=(x, 0.9), size=28, color=CYAN if k in "NB" else FAINT) for k, x in zip(ns, xs)]
        l = [link(a, b, s, AMBER, size=25) for a, b, s in zip(n, n[1:], ("$R_3(\\psi)$", "$R_2(\\theta)$", "$R_1(\\phi)$"))]          # noqa: E741
        w = [label(s, INK, 24).move_to([x, -0.35, 0]) for s, x in (("yaw", -3.6), ("pitch", 0.0), ("roll", 3.6))]
        c = callout("Each rotation axis belongs to the frame that the previous rotation has reached.")(13.0).move_to([0, -2.2, 0])
        self.show([n[0], n[3]])
        t.at("three elementary rotations", l[0], l[1], l[2], *w)
        t.at("the previous rotation", c)
        t.at("two intermediate frames", n[1], n[2])

    def p_seq_2(self, t):
        v = View(-30, 20).at((-3.6, -0.3), 2.0)
        sat = satellite(v, lambda: np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1.0]]), live=False)
        ax = [Vec3(v, lambda d=d: np.array(d) * 1.15, c, s, size=EQ, sw=6, live=False) for d, c, s in (
            ((1, 0, 0), C1, "1"), ((0, -1, 0), C2, "2"), ((0, 0, -1), C3, "3"))]
        tab = Table(["Index", "Name", "Axis closest to"], [["1", "Roll", "direction of motion"], ["2", "Pitch", "(remaining axis)"], ["3", "Yaw", "local vertical"]],
                    size=27, dy=0.85, width=6.6).move_to([0.2, 1.7, 0], aligned_edge=UP + LEFT)
        self.show([sat, tab.head])
        t.at("Roll is", ax[0], tab.r[0])
        t.at("Yaw is", ax[2], tab.r[2])
        t.at("Pitch is", ax[1], tab.r[1])

    def p_seq_3(self, t):
        psi, th, ph = ValueTracker(0), ValueTracker(0), ValueTracker(0)
        Rn = np.diag([1.0, -1, -1])                                               # orbit frame: axis 3 points down
        A = lambda: R1(ph.get_value() * D) @ R2(th.get_value() * D) @ R3(psi.get_value() * D) @ Rn        # noqa: E731
        v = self.v3 = View(-35, 24).at((-3.6, -0.2), 1.9)
        ref = frame3(v, lambda: Rn, [None] * 3, NNN, 1.0, sw=4, live=False)
        sat, ax = satellite(v, A), frame3(v, A, BB_, AXES, 1.05, sw=SW, size=EQS)
        led = self.ledger((0.8, 6.75, -3, 2.4), callout("Yaw ψ about axis 3", C3, 28, head="First rotation"), callout("Pitch θ about the new axis 2", C2, 28, head="Second rotation"),
                          callout("Roll φ about the new axis 1", C1, 28, head="Third rotation"), gap=0.4)
        self.show([ref, sat, ax])
        t.at("the yaw angle psi", led[0], psi.animate.set_value(35), rt=1.6)
        t.at("the pitch angle theta", led[1], th.animate.set_value(20), rt=1.6)
        t.at("the roll angle phi", led[2], ph.animate.set_value(30), rt=1.6)
        for m in (sat, *ax):
            m.clear_updaters()

    def p_seq_4(self, t):
        e = MathTex(r"A_{BN} =", r"R_1(\phi)", r"\,R_2(\theta)", r"\,R_3(\psi)", font_size=62, color=INK).move_to([0, 1.4, 0])
        w = [label(s, c, 24).next_to(m, DOWN, buff=0.35) for s, c, m in (("third: roll", C1, e[1]), ("second: pitch", C2, e[2]), ("first: yaw", C3, e[3]))]
        w[0].shift([-0.35, 0, 0])
        w[2].shift([0.35, 0, 0])
        ar = VGroup(arrow2([3.4, -0.75, 0], [-2.0, -0.75, 0], AMBER, 4, 0.18), label("order of the rotations", AMBER, 23).move_to([0.7, -1.1, 0]))
        c = callout("Exercise D2: multiply the three matrices and note which elements are short.", AMBER, 27)(12.5).move_to([0, -2.4, 0])
        self.show([])
        t.at("the composition rule", e[0])
        t.at("R one of roll", e[1], w[0], rt=0.5)
        t.at("times R two", e[2], w[1], rt=0.5)
        t.at("times R three", e[3], w[2], ar, rt=0.5)
        t.at("a paper exercise", c)

    def p_seq_5(self, t):
        tab = Table(["Reference frame", "Nominal Earth pointing", "Angles over one orbit"], [["Orbit frame (LVLH)", "roll = pitch = yaw = 0", "constant"],
                    ["Inertial frame", "depends on the position", "change continuously"]], size=26, dy=0.9, width=13.2, colors={0: OKAY})
        tab.move_to([-6.6, 1.9, 0], aligned_edge=UP + LEFT)
        c = callout(MathTex(r"A_{BO}:\ \text{relative to the orbit frame},\qquad A_{BN}:\ \text{relative to the inertial frame}", font_size=EQS, color=INK), CYAN)(13.2).move_to([0, -1.9, 0])
        self.show([tab.head])
        t.at("relative to the orbit frame", tab.r[0])
        t.at("Relative to the inertial", tab.r[1])
        t.do(c)

    def p_seq_6(self, t):
        m = matrix(A321, EQ, name=r"A_{BO}", dx=1.75).move_to([-3.2, 0.9, 0])
        led = self.ledger((0.9, 6.75, -3, 2.3), Table(["Angle", "Value"], [["Yaw ψ", f"{YA}°"], ["Pitch θ", f"{PI_}°"], ["Roll φ", f"{RO}°"]], size=26, dy=0.62, width=4.6),
                          callout("Line of sight, 31.5° from the vertical", AMBER, 26, head="Row 3"), gap=0.6)
        self.show([led[0]])
        t.at("The product gives", m)
        t.at("Its third row", m.g.row(2).animate.set_color(AMBER), led[1])

    def p_seq_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.0), eq(r"(\psi,\ \theta,\ \phi)_{321} \;\leftrightarrow\; " + ROT, size=50),
                        callout("Transmit the numbers together with the sequence, the axes and the signs.", AMBER, 28), gap=0.7)
        self.show([])
        t.at("a compact notation", g[0])
        t.at("The sequence", g[1])

    # -- 2 sequences and naming conventions -----------------------------------------------------------------
    def p_names_1(self, t):
        self.show([])
        x, seqs = (-4.6, 0.0, 4.6), []
        first = [node(str(i + 1), 0.9, 0.7, AXES[i], at=(q, 2.1), size=28) for i, q in enumerate(x)]
        second, third, l2, l3 = [], [], [], []
        for i, q in enumerate(x):
            for j2, d in zip([j for j in range(3) if j != i], (-1.15, 1.15)):
                s = node(str(j2 + 1), 0.8, 0.65, AXES[j2], at=(q + d, 0.45), size=26)
                second.append(s)
                l2.append(link(first[i], s, sw=2.5))
                for j3, e in zip([j for j in range(3) if j != j2], (-0.52, 0.52)):
                    k = node(str(j3 + 1), 0.7, 0.6, AXES[j3], at=(q + d + e, -1.1), size=25)
                    third.append(k)
                    l3.append(link(s, k, sw=2.5))
                    seqs.append(f"{i + 1}{j2 + 1}{j3 + 1}")
        assert len(set(seqs)) == 12
        c = MathTex(r"3 \times 2 \times 2 = 12", font_size=50, color=AMBER).move_to([0, -2.5, 0])
        t.at("The first rotation", *first)
        t.at("The second axis", *l2, *second)
        t.at("the third must", *l3, *third)
        t.at("twelve valid", c)

    def p_names_2(self, t):
        L, R = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -3, 2.3), label("Asymmetric (Tait-Bryan angles)", CYAN, 27, weight="BOLD"), note("123   132   213   231   312   321", INK, 28),
                        bullet("Three different axes"), bullet("321: Earth pointing spacecraft"), gap=0.5)
        b = self.ledger((R[0], R[1], -3, 2.3), label("Symmetric (proper Euler angles)", CYAN, 27, weight="BOLD"), note("121   131   212   232   313   323", INK, 28),
                        bullet("First index = last index"), bullet("313: spinning spacecraft"), bullet("313: orbital plane (Ω, i, ω)"), gap=0.5)
        self.show([])
        t.at("In an asymmetric", *a[:3])
        t.at("three, two, one", a[3])
        t.at("In a symmetric", *b[:3])
        t.at("spinning spacecraft", b[3])
        t.at("the orbital plane", b[4])

    def p_names_3(self, t):
        g1, g2 = ground(A321), ground(A123)
        p = Plot((-6.75, 0.6, -3.2, 2.7), (-10, 10), (-14, 6), "Cross track, km", "Along track, km  (relative to the target)", [-10, -5, 0, 5, 10], [-10, -5, 0, 5])
        rel = g2 - g1
        a, b = p.dots([0], [0], OKAY, 0.1), p.dots([-rel[1]], [rel[0]], ERR, 0.1)
        ta, tb = p.tag("3-2-1", 0, 0, OKAY, UP, 0.2, 25), p.tag("1-2-3", -rel[1], rel[0], ERR, DOWN, 0.2, 25)
        ln = p.line([0, -rel[1]], [0, rel[0]], AMBER, 4)
        q = np.array([-rel[1], rel[0], 0])                                # the image of 10 km x 10 km around the received point
        a0, a1 = p.at(q[0] - 5, q[1] - 5), p.at(q[0] + 5, q[1] + 5)
        sw = Rectangle(width=a1[0] - a0[0], height=a1[1] - a0[1], stroke_color=CYAN, stroke_width=3, fill_color=CYAN, fill_opacity=0.12).move_to((a0 + a1) / 2)
        assert abs(rel[0]) > 6
        led = self.ledger((1.3, 6.75, -3, 2.5), eq(r"\Delta\varphi = 5.6^\circ", cap="Between the two attitudes"), eq(r"\Delta s = 7.7\ \mathrm{km}", color=AMBER, cap="On the ground, h = 550 km"),
                          callout("The target is outside of an image of 10 km × 10 km.", ERR), gap=0.6)
        self.show([p, a, ta])
        t.at("one, two, three", b, tb)
        t.at("five point six", led[0])
        t.at("seven point seven", led[1], ln)
        t.at("an image of ten", sw, led[2])

    def p_names_4(self, t):
        a = np.logspace(-2, np.log10(30), 50)
        d = [size((R1(x * D) @ R2(x * D) @ R3(x * D)) @ (R3(x * D) @ R2(x * D) @ R1(x * D)).T) * 3600 for x in a]
        one, tenth = np.interp(0, np.log10(a), np.log10(d)), np.interp(-1, np.log10(a), np.log10(d))
        assert round(10 ** one) == 109 and round(10 ** tenth, 1) == 1.1
        p = Plot((-6.75, 1.4, -3.2, 2.7), (-2, 1.5), (-2, 6), "Each angle, deg", "Difference between 3-2-1 and 1-2-3, arcsec", [-2, -1, 0, 1], [-2, 0, 2, 4, 6], logx=True, logy=True)
        c = p.line(a, d, AMBER, 5)
        led = self.ledger((1.9, 6.75, -3, 2.5), eq(r"A \approx I - [\boldsymbol\varphi\times]"), eq(r"\boldsymbol\varphi = \begin{bmatrix}\phi\\ \theta\\ \psi\end{bmatrix}", cap="Roll, pitch, yaw"),
                          callout("First order: every sequence gives the same matrix.", OKAY), gap=0.5)
        self.show([p])
        t.at("To first order", led[0], led[1])
        t.at("With one degree", Create(c), p.dots([1], [109], INK, 0.08), p.tag("1°: 109 arcsec", 1, 60, INK, RIGHT, 0.15, 23))
        t.at("zero point one degrees", p.dots([0.1], [1.09], INK, 0.08), p.tag("0.1°: 1 arcsec", 0.1, 0.6, INK, RIGHT, 0.15, 23), led[2])

    def p_names_5(self, t):
        tab = Table(["Rotation (3-2-1)", "This course", "Markley & Crassidis"], [["First: axis 3, yaw", r"$\psi$", r"$\phi$"], ["Second: axis 2, pitch", r"$\theta$", r"$\theta$"],
                    ["Third: axis 1, roll", r"$\phi$", r"$\psi$"]], size=28, dy=0.9, width=12.4, colors={0: INK})
        tab.move_to([-6.2, 2.0, 0], aligned_edge=UP + LEFT)
        c = callout("Check the assignment before a formula is copied from another text.", ERR, 28)(12.4).move_to([0, -2.3, 0])
        self.show([tab.head])
        t.at("phi for roll", *tab.r)
        t.at("their phi is our yaw", SurroundingRectangle(VGroup(tab.r[0][1], tab.r[0][2]), color=AMBER, stroke_width=3, buff=0.14))
        t.at("A formula that", c)

    def p_names_6(self, t):
        g = self.ledger((-6.0, 6.0, -3.1, 2.4), label("Interface with Euler angles: five items", CYAN, 28, weight="BOLD"), bullet("Both frames, for example O and B", size=28),
                        bullet("Sequence", size=28), bullet("Assignment of the symbols to the axes", size=28), bullet("Unit", size=28), bullet("Range of each angle", size=28), gap=0.45)
        self.show([g[0]])
        t.at("the two frames", g[1])
        t.at("the sequence", g[2])
        t.at("the assignment", g[3])
        t.at("the unit", g[4])
        t.at("the range", g[5])

    # -- 3 from the matrix to the angles ------------------------------------------------------------------------
    def p_extract_1(self, t):
        a = node("Attitude estimate", 3.2, 1.1, sub="matrix", at=(-4.9, 1.4), size=26)
        b = node("Extraction", 3.0, 1.1, CYAN, at=(0, 1.4), size=26)
        c = node("Operator display", 3.2, 1.1, sub="ψ, θ, φ", at=(4.9, 1.4), size=26)
        led = self.ledger((-6.2, 6.4, -3.1, 0.2), label("Structure of the product", CYAN, 27, weight="BOLD"), bullet("One element: pitch only", size=28),
                          bullet("One pair of elements for yaw, one pair for roll", size=28), bullet("Common factor in each pair: cos θ", AMBER, 28, AMBER), gap=0.4)
        self.show([a, link(a, b), b])
        t.at("the three angles", link(b, c), c)
        t.at("The product of the three", led[0])
        t.at("One element depends", led[1])
        t.at("a pair of elements", led[2])
        t.at("a common factor", led[3])

    def p_extract_2(self, t):
        tab = Table(["Angle", "Function", "Input"], [["Pitch θ", "arcsin", "one element"], ["Yaw ψ", "atan2", "two elements"], ["Roll φ", "atan2", "two elements"]],
                    size=28, dy=0.85, width=12.0)
        tab.move_to([-6.0, 2.1, 0], aligned_edge=UP + LEFT)
        e = MathTex(r"\operatorname{atan2}(\cos\theta\,\sin\psi,\ \cos\theta\,\cos\psi) = \psi,\qquad \cos\theta > 0", font_size=EQ, color=AMBER).move_to([0, -1.9, 0])
        self.show([tab.head, tab.r[0]])
        t.at("The yaw angle and", tab.r[1], tab.r[2])
        t.at("the common factor cancels", e)
        t.at("part of the exercise", label("Which elements: exercise D2", DIM, 25).move_to([0, -2.8, 0]))

    def p_extract_3(self, t):
        c, k = np.array([-3.7, -0.35, 0]), 2.1
        P = lambda a: c + k * np.array([np.cos(a * D), np.sin(a * D), 0])                          # noqa: E731
        ci = Circle(radius=k, color=FAINT, stroke_width=3).move_to(c)
        ax = VGroup(arrow2(c - [2.7, 0, 0], c + [2.75, 0, 0], DIM, 3, 0.16), arrow2(c - [0, 2.6, 0], c + [0, 2.75, 0], DIM, 3, 0.16),
                    label("cos", size=21).move_to(c + [2.75, -0.3, 0]), label("sin", size=21).move_to(c + [0.4, 2.6, 0]))
        a, b = arrow2(c, P(150), OKAY, 6), arrow2(c, P(-30), ERR, 6)
        ta, tb = label("150°", OKAY, 27).next_to(P(150), UP, buff=0.12), label("−30°", ERR, 27).next_to(P(-30), RIGHT, buff=0.12)
        assert np.isclose(np.degrees(np.arctan(np.sin(150 * D) / np.cos(150 * D))), -30) and np.isclose(np.degrees(np.arctan2(np.sin(150 * D), np.cos(150 * D))), 150)
        led = self.ledger((0.6, 6.75, -3, 2.4), eq(r"\frac{\sin 150^\circ}{\cos 150^\circ} = \frac{\sin(-30^\circ)}{\cos(-30^\circ)}", size=EQS, cap="Equal quotients"),
                          eq(r"\arctan(y/x) = -30^\circ", color=ERR), eq(r"\operatorname{atan2}(y,\,x) = 150^\circ", color=OKAY), gap=0.6)
        self.show([ci, ax])
        t.at("one hundred and fifty", a, ta)
        t.at("minus thirty degrees", b, tb, led[0])
        t.at("a simple arc tangent", led[1])
        t.at("The two-argument function", led[2])

    def p_extract_4(self, t):
        x = np.linspace(-1, 1, 201)
        p = Plot((-6.75, 0.4, -3.2, 2.7), (-1.3, 1.3), (-90, 90), "Matrix element", "arcsin, deg", [-1, -0.5, 0, 0.5, 1], [-90, -45, 0, 45, 90])
        c = p.line(x, np.degrees(np.arcsin(x)), CYAN, 5)
        z = []
        for a in (-1.3, 1.0):
            q0, q1 = p.at(a, -90), p.at(a + 0.3, 90)
            z.append(Rectangle(width=q1[0] - q0[0], height=q1[1] - q0[1], stroke_width=0, fill_color=ERR, fill_opacity=0.25).move_to((q0 + q1) / 2))
        led = self.ledger((1.0, 6.75, -3, 2.5), callout("Element = 1.0000000000000002  →  arcsin = NaN", ERR, 25, head="Rounding near θ = ±90°"),
                          code("s = min(1.0, max(-1.0, s))\ntheta = asin(s)", 23, hi=(0,)), callout("NaN propagates through all following calculations.", AMBER), gap=0.5)
        assert np.nextafter(1, 2) > 1
        self.show([p, c])
        t.at("slightly above one", *z)
        t.at("not a number", led[0])
        t.at("this value propagates", led[2])
        t.at("must be limited", led[1])

    def p_extract_5(self, t):
        tab = Table(["Angle", "Range"], [["Pitch θ", r"$-90^\circ \ldots +90^\circ$"], ["Yaw ψ", r"$-180^\circ \ldots +180^\circ$"], ["Roll φ", r"$-180^\circ \ldots +180^\circ$"]],
                    size=27, dy=0.8, width=8.0).move_to([-6.2, 2.3, 0], aligned_edge=UP + LEFT)
        y, p, r = 20, 35, -15
        f = lambda y, p, r: R1(r * D) @ R2(p * D) @ R3(y * D)                                         # noqa: E731
        assert np.allclose(f(y, p, r), f(y + 180, 180 - p, r + 180))
        c = callout(MathTex(r"(\psi,\ \theta,\ \phi) \;\equiv\; (\psi + 180^\circ,\ 180^\circ - \theta,\ \phi + 180^\circ)", font_size=EQ, color=INK), ERR,
                    head="Without the agreement: two sets for every attitude")(12.4).move_to([0, -2.1, 0])
        self.show([tab.head])
        t.at("Pitch is the principal", tab.r[0])
        t.at("Yaw and roll cover", tab.r[1], tab.r[2])
        t.at("two sets of angles", c)

    def p_extract_6(self, t):
        tt = np.linspace(0, 100, 401)
        y = 150 + 0.6 * tt
        wr = (y + 180) % 360 - 180
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 100), (-180, 240), "Time, s", "Yaw, deg  (rate 0.6 °/s)", [0, 25, 50, 75, 100], [-180, -90, 0, 90, 180])
        a, b = p.line(tt[y <= 180], wr[y <= 180], CYAN, 5), p.line(tt[y > 180.01], wr[y > 180.01], CYAN, 5)
        real = p.line(tt, y, GREYN, 3, dash=True)
        led = self.ledger((1.8, 6.75, -3, 2.5), eq(r"\Delta\psi = \operatorname{wrap}(\psi_{k+1} - \psi_k)", size=EQS, cap="Difference modulo 360°"),
                          callout("A plain difference reports a jump of 360° in one sample.", ERR, head="False alarm"), gap=0.6)
        self.show([p])
        t.at("one hundred and eighty degrees", a, b)
        t.at("moves smoothly", real, p.tag("true motion", 60, 200, GREYN, LEFT, 0.5, 22))
        t.at("A monitoring function", led[1])
        t.at("modulo a full turn", led[0])

    def p_extract_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.8, 2.0), callout("Pitch: arcsin with a limited argument", CYAN, 29), callout("Yaw and roll: atan2", CYAN, 29),
                        callout("Unique only within the agreed ranges and for θ ≠ ±90°", AMBER, 29), gap=0.5)
        self.show([])
        t.at("one inverse sine", g[0])
        t.at("two evaluations", g[1])
        t.at("unique only", g[2])

    # -- 4 angle rates and body rates ------------------------------------------------------------------------------
    def _raxes(self, v, th, ph, length=1.0):
        """The three rotation axes of the 3-2-1 sequence in the frame N."""
        e3, e2 = np.array([0, 0, 1.0]), R3(0)[1]
        e1 = (R2(th) @ np.eye(3))[0]
        return e3, e2, e1

    def p_rates_1(self, t):
        v = View(-58, 22).at((-3.9, 0.0), 1.75)
        e3, e2, e1 = self._raxes(v, 40 * D, 0)
        sat = satellite(v, lambda: R2(40 * D), 0.7, live=False)
        ax = [Vec3(v, lambda d=d: 1.25 * d, c, s, size=EQ, sw=6, live=False) for d, c, s in ((e3, C3, r"\dot\psi"), (e2, C2, r"\dot\theta"), (e1, C1, r"\dot\phi"))]
        led = self.ledger((0.9, 6.75, -3, 2.4), callout("ω: three components along the body axes", CYAN, 27, head="Gyros"),
                          callout("Rates about three axes that are not mutually perpendicular", AMBER, 27, head="Euler angles"), eq(r"\boldsymbol\omega \neq (\dot\phi,\ \dot\theta,\ \dot\psi)", color=ERR), gap=0.5)
        self.show([sat, led[0]])
        t.at("rotates about its own axis", *ax, led[1])
        t.at("The relation between", led[2])

    def p_rates_2(self, t):
        e = MathTex(r"\boldsymbol\omega_B =", r"\begin{bmatrix}\dot\phi\\0\\0\end{bmatrix}", r"+\,R_1(\phi)\begin{bmatrix}0\\ \dot\theta\\0\end{bmatrix}",
                    r"+\,R_1(\phi)\,R_2(\theta)\begin{bmatrix}0\\0\\ \dot\psi\end{bmatrix}", font_size=50, color=INK).move_to([0, 0.9, 0])
        for m, c in zip(e[1:], (C1, C2, C3)):
            m.set_color(c)
        w = [label(s, c, 24).next_to(m, DOWN, buff=0.35) for s, c, m in (("roll", C1, e[1]), ("pitch", C2, e[2]), ("yaw", C3, e[3]))]
        c = callout("Every rate passes through the rotations that come after it.", AMBER, 28)(12.4).move_to([0, -2.3, 0])
        self.show([e[0]])
        t.at("The roll rate", e[1], w[0])
        t.at("The pitch rate", e[2], w[1])
        t.at("the yaw rate", e[3], w[2])
        t.at("Every rate", c)

    def p_rates_3(self, t):
        g = self.ledger((-6.2, 6.2, -3.1, 2.4), eq(r"\boldsymbol\omega_B = M(\theta,\phi)\begin{bmatrix}\dot\psi\\ \dot\theta\\ \dot\phi\end{bmatrix}", size=42, cap="From the angle rates to the gyro rates"),
                        eq(r"\begin{bmatrix}\dot\psi\\ \dot\theta\\ \dot\phi\end{bmatrix} = M^{-1}(\theta,\phi)\,\boldsymbol\omega_B", size=42, color=AMBER, cap="For simulation"),
                        callout("Exercise D3: the yaw rate as a function of the body rates", CYAN, 27), gap=0.5)
        self.show([])
        t.at("a matrix M", g[0])
        t.at("the inverse of M", g[1])
        t.at("the second paper exercise", g[2])

    def p_rates_4(self, t):
        w = rate_matrix(20 * D, 30 * D) @ [1, 0, 0]
        assert np.allclose(np.round(w, 2), [-0.5, 0.3, 0.81]) and np.isclose(np.linalg.norm(w), 1)
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 3), (-1, 1), "", "Gyro output, deg/s", [], [-1, -0.5, 0, 0.5, 1])
        bars = []
        for i, (h, c, n) in enumerate(zip(w, AXES, ("axis 1 (roll)", "axis 2 (pitch)", "axis 3 (yaw)"))):
            a, b = p.at(i + 0.22, min(0, h)), p.at(i + 0.78, max(0, h))
            r = Rectangle(width=b[0] - a[0], height=b[1] - a[1], stroke_width=0, fill_color=c, fill_opacity=1).move_to((a + b) / 2)
            bars.append(VGroup(r, label(f"{h:+.2f}".replace("-", "−"), c, 25).next_to(r, UP if h > 0 else DOWN, buff=0.12), label(n, INK, 21).move_to([(a + b)[0] / 2, -3.05, 0])))
        led = self.ledger((1.8, 6.75, -3, 2.5), eq(r"\theta = 30^\circ,\quad \phi = 20^\circ", size=EQS), eq(r"\dot\psi = 1\,^\circ/\mathrm s", size=EQS), eq(r"\dot\theta = \dot\phi = 0", size=EQS),
                          callout("The vector has a length of 1 °/s in body axes as well.", OKAY), gap=0.5)
        self.show([p])
        t.at("a pitch of thirty", led[0])
        t.at("only the yaw angle", led[1], led[2])
        t.at("about the roll axis", bars[0])
        t.at("about the pitch axis", bars[1])
        t.at("about the yaw axis", bars[2])
        t.at("A pure yaw motion", led[3])

    def _orb(self, c, R, rs, n=None):
        """The orbit seen along its normal: the Earth, the orbit and the satellite at one place."""
        return Circle(radius=rs, color=DIM, stroke_width=3).move_to(c)

    def p_rates_5(self, t):
        c, rs = np.array([-3.7, -0.3, 0]), 2.35
        g = globe(View(-90, 0).at(c, 1.55), 1.0)
        orb = Circle(radius=rs, color=DIM, stroke_width=3).move_to(c)
        sats = VGroup()
        for a in (90, 30, -30, -90, -150, 150):
            u = np.array([np.cos(a * D), np.sin(a * D), 0])
            sats.add(VGroup(Rectangle(width=0.62, height=0.16, stroke_width=0, fill_color=C3, fill_opacity=1), Rectangle(
                width=0.2, height=0.28, stroke_width=0, fill_color=GREYN, fill_opacity=1), Line([0, -0.14, 0], [0, -0.42, 0], color=AMBER, stroke_width=5)).rotate(
                (a - 90) * D, about_point=ORIGIN).shift(c + rs * u))
        led = self.ledger((0.6, 6.75, -3, 2.4), eq(r"T = 95.6\ \mathrm{min}", cap="Circular orbit, h = 550 km"), eq(r"\omega_O = \frac{360^\circ}{T} = 0.063\,^\circ/\mathrm s", color=AMBER, cap="Rotation of the orbit frame"),
                          callout("Constant Euler angles relative to the orbit frame still mean a body rate of 0.063 °/s.", CYAN), gap=0.6)
        self.show([g, orb, sats[0]])
        t.at("one revolution", led[0])
        t.at("To follow the vertical", *sats[1:])
        t.at("zero point zero six three", led[1])
        t.at("even when all three", led[2])

    def p_rates_6(self, t):
        w = R3(5 * D) @ [0, -N0, 0]
        assert round(abs(w[0]), 4) == 0.0055
        c, k = np.array([-3.6, -0.6, 0]), 2.4
        P = lambda a, r=1.0: c + k * r * np.array([np.cos(a * D), np.sin(a * D), 0])                     # noqa: E731
        ang = 16                                                                                          # drawn larger than 5 deg
        o = VGroup(arrow2(c, P(0), GREYN, SW), MathTex(r"\mathbf o_1", font_size=EQS, color=GREYN).next_to(P(0), DOWN, buff=0.12),
                   arrow2(c, P(90), GREYN, SW), MathTex(r"\mathbf o_2", font_size=EQS, color=GREYN).next_to(P(90), RIGHT, buff=0.12))
        b = VGroup(arrow2(c, P(ang), C1, SW), MathTex(r"\mathbf b_1", font_size=EQS, color=C1).next_to(P(ang), RIGHT, buff=0.12),
                   arrow2(c, P(90 + ang), C2, SW), MathTex(r"\mathbf b_2", font_size=EQS, color=C2).next_to(P(90 + ang), LEFT, buff=0.12))
        om = VGroup(arrow2(c, P(-90, 0.9), AMBER, 7), MathTex(r"\boldsymbol\omega_O", font_size=EQ, color=AMBER).next_to(P(-90, 0.9), LEFT, buff=0.15))
        nt = label("Yaw error drawn larger than 5°", size=20).move_to([CX0, 2.5, 0], aligned_edge=LEFT)
        led = self.ledger((0.9, 6.75, -3, 2.4), eq(r"\omega_{O,\mathrm{roll}} = -\omega_O \sin 5^\circ = -0.0055\,^\circ/\mathrm s", size=EQS, color=AMBER, cap="Component on the roll axis"),
                          eq(r"\boldsymbol\omega_{BO} = \boldsymbol\omega_{\mathrm{gyro}} - A_{BO}\,\boldsymbol\omega_O", cap="Rate relative to the orbit frame"),
                          callout("Without this correction the controller sees a roll motion that does not exist.", ERR), gap=0.6)
        self.show([o, om])
        t.at("a constant yaw error", b, nt)
        t.at("appears on the roll axis", led[0])
        t.at("A controller", led[2])
        t.at("must be transformed", led[1])

    def p_rates_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.0), eq(r"\boldsymbol\omega_B = M(\theta,\phi)\,(\dot\psi,\ \dot\theta,\ \dot\phi)^T", size=50),
                        callout("Body rate = angle rate only for small pitch and roll", AMBER, 28), callout("First subtract the rate of the reference frame", CYAN, 28), gap=0.55)
        self.show([])
        t.at("related by a matrix", g[0])
        t.at("equal only when", g[1])
        t.at("the rate of the reference frame", g[2])

    # -- 5 gimbal lock --------------------------------------------------------------------------------------------------
    def p_lock_1(self, t):
        th = np.linspace(-120, 120, 241)
        for x in (0, 35, 80):
            assert np.isclose(abs(np.linalg.det(rate_matrix(0.3, x * D))), np.cos(x * D))
        p = Plot((-6.75, 1.2, -3.2, 2.7), (-90, 90), (0, 1.1), "Pitch, deg", "|det M|", [-90, -60, -30, 0, 30, 60, 90], [0, 0.25, 0.5, 0.75, 1])
        c = p.line(th, np.abs(np.cos(th * D)), CYAN, 5)
        led = self.ledger((1.9, 6.75, -3, 2.5), eq(r"|\det M| = \cos\theta", size=50, color=AMBER), eq(r"\theta = \pm 90^\circ:\ \det M = 0", color=ERR),
                          callout("The angle rates cannot be computed from the body rates.", ERR), gap=0.6)
        self.show([p])
        t.at("the magnitude of the determinant", led[0], Create(c))
        t.at("the determinant vanishes", led[1], p.dots([-90, 90], [0, 0], ERR, 0.1))
        t.at("can no longer", led[2])

    def p_lock_2(self, t):
        th = ValueTracker(25)
        v = View(-68, 16).at((-3.7, -1.5), 2.2)
        e1 = lambda: R2(th.get_value() * D)[0]                                                          # noqa: E731
        z = Vec3(v, lambda: np.array([0, 0, 1.65]), C3, r"\text{yaw}", size=EQS, sw=6, live=False, loff=(-0.1, 0, 0))
        x = Vec3(v, lambda: 1.45 * np.array([e1()[0], e1()[1], -e1()[2]]), C1, r"\text{roll}", size=EQS, sw=6, loff=(0.65, -0.35, 0))
        led = self.ledger((0.9, 6.75, -3, 2.4), callout("Yaw: vertical axis", C3, 27), callout("Roll: longitudinal axis of the body", C1, 27),
                          callout("θ = 90°: both axes are collinear. Yaw and roll describe the same motion.", ERR, 27), gap=0.45)
        sat2 = satellite(v, lambda: R2(-th.get_value() * D), 0.75)
        self.show([sat2])
        t.at("Yaw rotates about", z, led[0])
        t.at("roll about", x, led[1])
        t.at("As pitch approaches", th.animate.set_value(89.5), rt=4)
        t.at("are collinear", led[2])
        for m in (sat2, x):
            m.clear_updaters()

    def p_lock_3(self, t):
        g = self.ledger((-6.2, 6.2, -3.1, 2.3), eq(r"\theta = 90^\circ:\quad A_{BN} = A(\text{one combination of } \psi \text{ and } \phi)", size=44),
                        callout("Assign a value to one angle and compute the other one.", CYAN, 28, head="Extraction at the singularity"),
                        callout("Which combination remains observable: see the notebook.", AMBER, 28), gap=0.6)
        self.show([])
        t.at("one combination", g[0])
        t.at("has to assign", g[1])
        t.at("a good question", g[2])

    def p_lock_4(self, t):
        th = np.linspace(0, 89.95, 1500)
        y = np.array([np.linalg.solve(rate_matrix(20 * D, x * D), W)[0] for x in th])
        q = [abs(np.linalg.solve(rate_matrix(20 * D, x * D), W)[0]) for x in (60, 89, 89.9)]
        assert [round(q[0], 2), round(q[1], 1), round(q[2])] == [0.26, 7.3, 73]
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 90), (-2, 2.2), "Pitch, deg", "Yaw rate, deg/s", [0, 15, 30, 45, 60, 75, 90], [-2, -1, 0, 1, 2], logy=True)
        c = p.line(th, y, AMBER, 5)
        lim = p.line([0, 90], [0.1, 0.1], GREYN, 3, dash=True)
        tab = Table(["Pitch", "Yaw rate"], [["60°", f"{q[0]:.2f} °/s"], ["89°", f"{q[1]:.1f} °/s"], ["89.9°", f"{q[2]:.0f} °/s"]], size=26, dy=0.72, width=4.7)
        tab.move_to([1.9, 2.3, 0], aligned_edge=UP + LEFT)
        c2 = callout("Body rate: constant 0.1 °/s on each axis", CYAN)(4.85).move_to([1.9, -1.9, 0], aligned_edge=LEFT)
        self.show([p])
        t.at("a constant body rate", lim, p.tag("body rate per axis", 3, 0.1, GREYN, DOWN + RIGHT, 0.08, 22), c2)
        t.at("At sixty degrees", Create(c), tab.head, tab.r[0])
        t.at("At eighty-nine degrees", tab.r[1])
        t.at("seventy-three", tab.r[2])

    def p_lock_5(self, t):
        th = np.linspace(0, 89.5, 400)
        k = np.array([np.linalg.cond(rate_matrix(20 * D, x * D)) for x in th])
        a, b = np.linalg.cond(rate_matrix(20 * D, 80 * D)), np.linalg.cond(rate_matrix(20 * D, 89 * D))
        assert round(a) == 11 and round(b) == 115
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 90), (0, 2.5), "Pitch, deg", "Condition number of M", [0, 15, 30, 45, 60, 75, 90], [0, 1, 2], logy=True)
        led = self.ledger((1.9, 6.75, -3, 2.5), eq(r"\kappa(80^\circ) = 11"), eq(r"\kappa(89^\circ) = 115", color=AMBER), callout("Gyro noise is amplified in the angle rates.", ERR),
                          callout("The spacecraft itself still turns slowly.", OKAY), gap=0.5)
        self.show([p])
        t.at("Only the description", led[3])
        t.at("The condition number", Create(p.line(th, k, AMBER, 5)))
        t.at("eighty degrees", led[0], p.dots([80], [a], INK, 0.08))
        t.at("eighty-nine degrees", led[1], p.dots([89], [b], INK, 0.08))
        t.at("gyro noise", led[2])

    def p_lock_6(self, t):
        rng = np.random.default_rng(3)
        n = 200
        amp = 10 / np.cos(89.9 * D) / 3600
        assert round(amp, 1) == 1.6
        e = rng.normal(size=n)
        a = Plot((-6.75, -0.25, -3.2, 1.75), (0, n), (-60, 60), "Sample", "Attitude error about one body axis, arcsec", [0, 50, 100, 150, 200], [-60, -30, 0, 30, 60], size=20)
        b = Plot((0.35, 6.75, -3.2, 1.75), (0, n), (-6, 6), "Sample", "Yaw angle, deg  (deviation)", [0, 50, 100, 150, 200], [-6, -3, 0, 3, 6], size=20)
        ha, hb = label("Attitude: 10 arcsec (1σ)", OKAY, 26, weight="BOLD").move_to([-6.7, 2.45, 0], aligned_edge=LEFT), label("Yaw at 89.9° pitch: 1.6° (1σ)", ERR, 26, weight="BOLD").move_to([0.4, 2.45, 0], aligned_edge=LEFT)
        x = np.arange(n)
        self.show([a])
        t.at("ten arc seconds", ha, a.line(x, 10 * e, OKAY, 3))
        t.at("At a pitch of", b)
        t.at("in the yaw angle", hb, b.line(x, amp * e, ERR, 3))

    def _flyby(self, dt=1.0, T=120):
        """Integration of the Euler angles (RK4) past the singularity against the exact attitude."""
        w = np.array([0, 0.5, 0.0016]) * D
        f = lambda x: np.linalg.solve(rate_matrix(x[2], x[1]), w)                                        # noqa: E731
        at = lambda x: R1(x[2]) @ R2(x[1]) @ R3(x[0])                                                    # noqa: E731
        x, tt, err, near = np.array([0, 60, 0]) * D, [0], [1e-9], []
        A, dA = at(x), A_ax(w, np.linalg.norm(w) * dt)
        for k in range(int(T / dt)):
            a = f(x)
            b = f(x + dt / 2 * a)
            c = f(x + dt / 2 * b)
            d = f(x + dt * c)
            x, A = x + dt / 6 * (a + 2 * b + 2 * c + d), dA @ A
            tt.append((k + 1) * dt)
            err.append(size(at(x) @ A.T))
            near.append(np.degrees(np.arccos(np.clip(abs(A[0, 2]), 0, 1))))
        return np.array(tt), np.array(err), min(near)

    def p_lock_7(self, t):
        x, e, near = self._flyby()
        assert round(near, 1) == 0.1 and round(e[-1], 2) == 0.65 and e[50] < 1e-6
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 120), (-9, 1), "Time, s   (step 1 s, body rate 0.5 °/s)", "Attitude error of the integration, deg", [0, 30, 60, 90, 120], [-9, -6, -3, 0], logy=True)
        led = self.ledger((1.9, 6.75, -3, 2.5), label("Integration of ψ, θ, φ", CYAN, 27, weight="BOLD"), bullet("Runge-Kutta, order 4"), bullet("Closest approach 0.1°"),
                          eq(r"0.65^\circ", size=54, color=ERR, cap="Permanent error"), gap=0.5)
        self.show([p, led[0]])
        t.at("the true attitude passes", led[2], p.line([60, 60.01], [2e-9, 9], FAINT, 4), p.tag("closest approach", 60, 3e-9, DIM, RIGHT, 0.12, 21))
        t.at("a fourth order method", led[1])
        t.at("Shortly before", Create(p.line(x, np.maximum(e, 1.1e-9), AMBER, 5)), rt=2.5)
        t.at("zero point six five", led[3])

    def p_lock_8(self, t):
        tab = Table(["", "Strapdown spacecraft", "Gimballed platform"], [["Euler angles are", "a description", "the gimbal angles"], ["At the singularity", "only the numbers fail", "motors cannot follow"],
                    ["Remedy", "other parameters", "avoid the attitude, or a 4th gimbal"]], size=25, dy=0.82, width=13.3)
        tab.move_to([-6.65, 2.4, 0], aligned_edge=UP + LEFT)
        c = callout("Three gimbals, for lower mass and complexity. Procedures and a warning kept the platform away from the singularity.", AMBER, 26, head="Apollo guidance system")(13.3).move_to([0, -2.2, 0])
        self.show([tab.head])
        t.at("the angles of the gimbals", tab.r[0])
        t.at("no motor can follow", tab.r[1])
        t.at("The guidance system of", c)
        t.at("were avoided", tab.r[2])

    def p_lock_9(self, t):
        g = self.ledger((-5.8, 5.8, -2.9, 2.1), label("Signs of gimbal lock", CYAN, 28, weight="BOLD"), callout("Undetermined combination of two angles", ERR, 28), callout("Unbounded angle rates", ERR, 28),
                        callout("Amplified noise", ERR, 28), note("The effects begin well before 90°.", AMBER, 28), gap=0.4)
        self.show([])
        t.at("a singularity of the description", g[0])
        t.at("an undetermined combination", g[1])
        t.at("unbounded angle rates", g[2])
        t.at("amplified noise", g[3])
        t.at("begin well before", g[4])

    # -- 6 Euler angles in flight systems ------------------------------------------------------------------------------------
    def p_use_1(self, t):
        tab = Table(["Parameters", "Constraints", "Singular points"], [["3   Euler angles, all 12 sequences", "0", "yes"], ["3   any other set", "0", "yes"], ["4   quaternion", "1", "none"]],
                    size=28, dy=0.9, width=12.6, colors={2: OKAY})
        tab.move_to([-6.3, 1.9, 0], aligned_edge=UP + LEFT)
        c = callout("Another sequence moves the singularity. It does not remove it.", AMBER, 28)(12.6).move_to([0, -2.4, 0])
        self.show([tab.head])
        t.at("Each of the twelve", tab.r[0])
        t.at("only moves it", c)
        t.at("no set of three", tab.r[1])
        t.at("a fourth parameter", tab.r[2])

    def p_use_2(self, t):
        a = node("Estimation", 2.7, 1.0, CYAN, at=(-5.0, 1.8), size=25)
        b = node("Control", 2.7, 1.0, CYAN, at=(-1.0, 1.8), size=25)
        p = node("Propagation", 2.7, 1.0, CYAN, at=(-3.0, 0.2), size=25)
        box = panel((-6.75, 0.85, -0.7, 2.75))
        q = label("Quaternion, on board", CYAN, 25, weight="BOLD").move_to([-2.95, -1.05, 0])
        c = node("Conversion", 2.3, 1.0, AMBER, at=(2.6, 0.9), size=25)
        d = node("Displays, plots, reports", 2.6, 1.3, at=(5.4, 0.9), size=24)
        e = callout("Convert to Euler angles as late as possible.", AMBER, 28)(13.2).move_to([0, -2.4, 0])
        self.show([box, a, b, p, q])
        t.at("Euler angles are used", link((0.85, 0.9), c), c, link(c, d), d)
        t.at("as late as possible", e)

    def p_use_3(self, t):
        L, R = self.split(0.5)
        c = np.array([-3.8, 0.9, 0])
        v = View(-30, 18).at(c, 1.75)
        Rn = np.diag([1.0, -1, -1])
        small = R1(6 * D) @ R2(5 * D) @ R3(-6 * D) @ Rn
        o, b = frame3(v, lambda: Rn, [r"\mathbf o_1", r"\mathbf o_2", r"\mathbf o_3"], NNN, 1.3, sw=4, size=EQS, live=False, loffs=[(0, 0.3, 0), (0, -0.3, 0), (-0.35, 0, 0)]), frame3(
            v, lambda: small, [None] * 3, AXES, 1.3, sw=SW, live=False)
        led = self.ledger(R, eq(r"A_{BO} \approx I - [\boldsymbol\varphi\times],\quad \boldsymbol\varphi = (\phi,\ \theta,\ \psi)^T", size=EQS, cap="Small deviation from the orbit frame"), bullet("Singularity far away"),
                          bullet("Sequence has no influence to first order"), bullet("Three independent errors"), callout("Basis of linear control design", OKAY, 27), gap=0.4)
        self.show([o, b])
        t.at("relative to that frame", led[0])
        t.at("The singularity is far", led[1])
        t.at("the sequence hardly", led[2])
        t.at("independent errors", led[3])
        t.at("Linear control design", led[4])

    def p_use_4(self, t):
        assert round(H * 1e3 * np.tan(0.1 * D), -1) == 960 and round(20e3 * 0.1 * D) == 35
        tab = Table(["Error of 0.1° in", "Effect on the image", "Displacement"], [["Roll", "shift across track", "960 m"], ["Pitch", "shift along track", "960 m"], ["Yaw", "rotation about the centre", "35 m at the edge"]],
                    size=26, dy=0.8, width=13.2, colors={2: OKAY})
        tab.move_to([-6.6, 2.4, 0], aligned_edge=UP + LEFT)
        g = VGroup()
        for i, (x, dx, dy, a) in enumerate(((-4.6, 0.5, 0, 0), (0.0, 0, 0.35, 0), (4.6, 0, 0, 9))):
            r = Rectangle(width=2.6, height=1.2, color=GREYN, stroke_width=3).move_to([x, -2.2, 0])
            m = Rectangle(width=2.6, height=1.2, color=AMBER, stroke_width=4).move_to([x + dx, -2.2 + dy, 0]).rotate(a * D)
            g.add(VGroup(r, m, label(("Roll", "Pitch", "Yaw")[i], INK, 22).move_to([x, -2.2, 0])))
        self.show([tab.head])
        t.at("of roll or pitch", tab.r[0], tab.r[1], g[0], g[1])
        t.at("only rotates the image", g[2])
        t.at("thirty-five metres", tab.r[2])

    def p_use_5(self, t):
        L, R = self.split(0.5, 0.7)
        def rocket(c, col):
            return VGroup(Rectangle(width=0.42, height=2.0, stroke_width=0, fill_color=col, fill_opacity=1).move_to(c), Polygon(
                c + np.array([-0.21, 1.0, 0]), c + np.array([0.21, 1.0, 0]), c + np.array([0, 1.5, 0]), stroke_width=0, fill_color=col, fill_opacity=1))
        a, b = np.array([-4.8, 0.0, 0]), np.array([2.4, 0.0, 0])
        ga = VGroup(Line(a + [-1.3, -1.1, 0], a + [2.4, -1.1, 0], color=DIM, stroke_width=4), rocket(a, GREYN), arrow2(a + [0, -1.1, 0], a + [2.2, -1.1, 0], CYAN, 4, 0.16),
                    Arc(1.4, 0, PI / 2, arc_center=a + [0, -1.1, 0], color=ERR, stroke_width=4), label("θ = 90°", ERR, 26).move_to(a + [1.75, 0.3, 0]))
        gb = VGroup(Line(b + [-1.3, -1.1, 0], b + [2.4, -1.1, 0], color=DIM, stroke_width=4), rocket(b, GREYN), arrow2(b + [0.45, -1.1, 0], b + [0.45, 1.4, 0], CYAN, 4, 0.16),
                    label("θ = 0°", OKAY, 26).move_to(b + [1.6, 0.3, 0]))
        ha, hb = label("Reference: local horizontal", ERR, 25, weight="BOLD").move_to([a[0] + 0.55, 2.35, 0]), label("Reference: local vertical", OKAY, 25, weight="BOLD").move_to([b[0] + 0.8, 2.35, 0])
        c = callout("The middle angle should have the smallest excursion of the mission.", CYAN, 28)(13.2).move_to([0, -2.4, 0])
        self.show([])
        t.at("choose the sequence", c)
        t.at("a launch vehicle", ga, ha)
        t.at("A reference frame", gb, hb)

    def p_use_6(self, t):
        g = self.ledger((-6.2, 6.4, -3.1, 2.4), label("Test cases for a conversion library", CYAN, 28, weight="BOLD"), bullet("Random attitudes: matrix, angles, matrix", size=28),
                        callout("Compare the matrices, not the angles.", AMBER, 28), bullet("Pitch of exactly ±90°", size=28), bullet("Pitch one rounding error away from ±90°", size=28),
                        bullet("Yaw and roll on both sides of ±180°", size=28), gap=0.42)
        self.show([g[0]])
        t.at("Convert random", g[1])
        t.at("compare the matrices", g[2])
        t.at("exactly ninety", g[3])
        t.at("one rounding error", g[4])
        t.at("the range limits", g[5])

    def p_use_7(self, t):
        tab = Table(["Task", "Representation"], [["Computation on board", "quaternion"], ["Communication with people", "Euler angles"], ["Small errors about a reference", "roll, pitch, yaw"]], size=29, dy=0.95, width=12.0)
        tab.move_to([-6.0, 1.9, 0], aligned_edge=UP + LEFT)
        c = callout("State the frames, the sequence, the symbols, the units and the ranges.", AMBER, 28)(12.0).move_to([0, -2.5, 0])
        self.show([tab.head, tab.r[0]])
        t.at("for communication", tab.r[1])
        t.at("for small errors", tab.r[2])
        t.at("When you exchange", c)

    # -- summary ----------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.sum = self.ledger((-6.75, 6.75, -3.1, 2.5), eq(r"A_{BN} = " + ROT, cap="3-2-1 sequence: yaw, pitch, roll"),
                               eq(r"\theta:\ \arcsin \text{ with limited argument},\qquad \psi,\ \phi:\ \operatorname{atan2}", cap="Extraction"),
                               eq(r"\boldsymbol\omega_B = M(\theta,\phi)\,(\dot\psi,\ \dot\theta,\ \dot\phi)^T", cap="Rates"),
                               eq(r"|\det M| = \cos\theta \;\rightarrow\; 0 \quad\text{at}\quad \theta = \pm 90^\circ", color=ERR, cap="Gimbal lock"), gap=0.5)
        self.show([])
        t.at("a product of three", self.sum[0])

    def p_recap_2(self, t):
        t.at("one inverse sine", self.sum[1])
        t.at("The body rates", self.sum[2])

    def p_recap_3(self, t):
        t.at("The determinant", self.sum[3])

    def p_recap_4(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.2), label("Work in the lesson", CYAN, 29, weight="BOLD"), bullet("Derivation D2: one element of the product matrix", size=28), bullet(
            "Derivation D3: the yaw rate from the body rates", size=28), bullet("Implementation of the conversions and of the rate equation", size=28), bullet("Automatic tests, also at the singularity", size=28), gap=0.5)
        self.show([g[0]])
        t.at("you implement", g[3])
        t.at("automatic tests", g[4])
        t.at("one element of", g[1])
        t.at("the yaw rate", g[2])

    def p_recap_5(self, t):
        g = self.ledger((-5.8, 5.8, -2.2, 1.8), label("Next lecture", CYAN, 27, weight="BOLD"), note("1.3  Quaternions", size=38), bullet("Four parameters, one constraint", size=28),
                        bullet("No singularity", size=28), gap=0.5)
        self.show([g[0], g[1]])
        t.at("four parameters", g[2])
        t.at("no singularity", g[3])
