"""m01.L1 Frames and direction cosine matrices: the pictures (script: L1_frames_and_dcms.script.md)."""

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
AS = D / 3600

# -- the numbers of the lecture, computed from the values that the voice says -------------------------
H = 550e3                                                       # m, altitude
A60 = R3(60 * D)                                                # the example attitude
EPS, LAM = 23.4393 * D, 40 * D                                  # obliquity, ecliptic longitude of the Sun (late April)
S_N = np.array([np.cos(LAM), np.cos(EPS) * np.sin(LAM), np.sin(EPS) * np.sin(LAM)])
S_B = A60 @ S_N
assert np.allclose(np.round(S_N, 3), [0.766, 0.590, 0.256]) and np.allclose(np.round(S_B, 3), [0.894, -0.369, 0.256])
INC = np.degrees(np.arccos(S_B[0]))
assert round(INC) == 27 and round(100 * S_B[0]) == 89 and np.isclose(np.linalg.norm(S_B), 1)
assert round(H * np.tan(D / 60), -1) == 160 and round(H * np.tan(0.1 * D), -1) == 960
SAT = R2(-28 * D) @ R1(22 * D)                                    # attitude of the satellite in the title picture
R0 = R1(-18 * D) @ R3(38 * D) @ R2(14 * D)                       # a general attitude for the figures

NLAB_, BLAB_ = [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"]


class Lecture(ProLecture):

    # -- shared figures ----------------------------------------------------------------------------
    def axes_n(self, v, length=1.0, **kw):
        return frame3(v, lambda: np.eye(3), NLAB_, NNN, length, sw=SW, size=EQS, live=False, **kw)

    def axes_b(self, v, R, length=1.0, labels=BLAB_, **kw):
        return frame3(v, R if callable(R) else (lambda: R), labels, AXES, length, sw=SW, size=EQS, live=callable(R), **kw)

    # -- introduction ------------------------------------------------------------------------------
    def p_open_1(self, t):
        v = View(-20, 20).at((3.7, -0.1), 2.0)
        sat = satellite(v, lambda: SAT, live=False)
        kicker = label("Module 1   Attitude representations   |   Lecture 1", CYAN, 25)
        title = para("Frames and direction cosine matrices", 7.0, 46, weight="BOLD")
        rows = [bullet(s)(6.4) for s in ("Measurements", "Actuator commands", "Pointing requirements")]
        head = VGroup(kicker, title).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.75, 0], aligned_edge=LEFT)
        VGroup(*rows).arrange(DOWN, buff=0.24, aligned_edge=LEFT).next_to(head, DOWN, buff=0.5, aligned_edge=LEFT)
        c = callout("Each quantity belongs to a reference frame. The flight software converts between them.")(7.0)
        c.next_to(rows[-1], DOWN, buff=0.42).align_to(head, LEFT)
        self.show([head, sat])
        t.at("every measurement", rows[0])
        t.at("every command", rows[1])
        t.at("every pointing requirement", rows[2])
        t.at("some reference frame", c)

    def p_open_2(self, t):
        L, _ = self.split(0.64)
        v = View(-20, 20).at((4.75, -0.2), 1.25)
        sat = lambda hi=None: satellite(v, lambda: SAT, live=False, hi=hi)                       # noqa: E731
        tab = Table(["Quantity", "Source", "Given in"],
                    [["Star directions", "Star tracker", "Sensor frame S"], ["Reference stars", "Star catalog", "Inertial frame N"],
                     ["Angular rate", "Gyro unit", "Gyro frame G"], ["Target position", "Ground segment", "Earth-fixed frame E"],
                     ["Control torque", "Reaction wheels", "Body frame B"]], size=24, dy=0.78, width=8.8, gap=0.3)
        tab.move_to([L[0], 1.95, 0], aligned_edge=UP + LEFT)
        s0, s1 = sat(), sat("tracker")
        self.show([tab.head, s0])
        t.at("star tracker", tab.r[0], FadeIn(s1), FadeOut(s0))
        t.at("a catalog", tab.r[1])
        t.at("Gyros measure", tab.r[2], FadeIn(sat()), FadeOut(s1))
        t.at("payload target", tab.r[3])
        t.at("reaction wheels", tab.r[4])

    def p_open_3(self, t):
        a = node("Reference frame N", 3.5, 1.15, sub="fixed in space", at=(-4.6, 1.3), size=26)
        b = node("Body frame B", 3.5, 1.15, sub="fixed in the spacecraft", at=(4.6, 1.3), size=26)
        m = node("$A_{BN}$", 2.0, 1.15, CYAN, at=(0, 1.3), size=30)
        l1, l2 = link(a, m, r"$\mathbf r_N$"), link(m, b, r"$\mathbf r_B$")
        e = MathTex(r"\mathbf r_B = A_{BN}\,\mathbf r_N", font_size=54, color=INK).move_to([0, -0.55, 0])
        c = MathTex(r"A_{BN}^{\vphantom{T}} A_{BN}^{T} = I,\qquad \det A_{BN} = +1", font_size=40, color=DIM).move_to([0, -1.6, 0])
        w = label("Attitude determination: estimate this matrix from measurements", INK, 27).move_to([0, -2.6, 0])
        self.show([a, b])
        t.at("The attitude of the spacecraft", m, l1, l2, e)
        t.at("the task of attitude determination", w)
        t.at("Its definition and its", c)

    def p_open_4(self, t):
        L, R = self.split(0.44)
        x, y0, y1 = -4.2, -2.6, 1.5
        ground = Line([L[0], y0, 0], [L[1], y0, 0], color=DIM, stroke_width=4)
        hatch = VGroup(*[Line([q, y0, 0], [q - 0.16, y0 - 0.2, 0], color=FAINT, stroke_width=2) for q in np.arange(L[0] + 0.3, L[1], 0.3)])
        v = View(0, 0).at((x, y1 + 0.42), 0.62)
        sat = satellite(v, lambda: np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1.0]]), live=False)
        nadir = Line([x, y1 - 0.18, 0], [x, y0, 0], color=DIM, stroke_width=3)
        off = Line([x, y1 - 0.18, 0], [x + 1.35, y0, 0], color=AMBER, stroke_width=3)
        ang = Arc(1.5, -PI / 2, np.arctan2(1.35, y1 - 0.18 - y0), arc_center=[x, y1 - 0.18, 0], color=AMBER, stroke_width=3)
        th = MathTex(r"\delta\theta", font_size=EQS, color=AMBER).move_to([x + 0.36, y1 - 2.05, 0])
        hh = label("h = 550 km").move_to([x - 1.2, -0.4, 0])
        dx = VGroup(arrow2([x, y0 + 0.16, 0], [x + 1.3, y0 + 0.16, 0], AMBER, 4, 0.16),
                    MathTex(r"h\,\delta\theta", font_size=EQS, color=AMBER).move_to([x + 2.05, y0 + 0.35, 0]))
        tab = Table(["Attitude error", "Ground shift"],
                    [["1 arcsec", f"{H * AS:.1f} m"], ["1 arcmin", f"{H * np.tan(D / 60):.0f} m"], ["0.1°", f"{H * np.tan(0.1 * D):.0f} m"],
                     ["Wrong sign, transpose", "target lost"]], size=26, dy=0.78, colors={3: ERR}, width=7.2)
        tab.move_to([R[0], 1.9, 0], aligned_edge=UP + LEFT)
        self.show([ground, hatch, sat, nadir, hh])
        t.at("a pointing error", off, ang, th, tab.head)
        t.at("one hundred and sixty metres", dx, tab.r[1])
        t.do(tab.r[0], tab.r[2])
        t.at("completely different direction", tab.r[3])

    def p_open_5(self, t):
        L, R = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumed", CYAN, 27, weight="BOLD"), bullet("Vectors, matrices, eigenvalues"),
                        bullet("Dot product and cross product"), bullet("Basic trigonometry and programming"))
        b = self.ledger((R[0], R[1], -2.6, 1.9), label("Later in this module", CYAN, 27, weight="BOLD"),
                        bullet("1.2  Euler angles and gimbal lock"), bullet("1.3  Quaternions"),
                        bullet("1.4  Attitude kinematics and integration"))
        self.show([a[0]])
        t.at("linear algebra", *a[1:])
        t.at("Euler angles", b[0], b[1])
        t.at("quaternions", b[2])
        t.at("kinematic equations", b[3])

    def p_open_6(self, t):
        rows = self.agenda()
        self.show([])
        t.at("eight sections", rows[0])
        t.at("derive the direction", rows[1])
        t.at("separate passive", rows[2])
        t.at("consistency checks", rows[3])
        t.at("elementary rotations", rows[4])
        t.at("the composition", rows[5])
        t.at("Euler's theorem", rows[6])
        t.at("the numerical computation", rows[7])

    def p_open_7(self, t):
        g = self.ledger((-5.6, 5.6, -2.7, 2.2), label("Objectives", CYAN, 28, weight="BOLD"),
                        bullet("State what an attitude matrix does to vector components", size=29),
                        bullet("Build it from elementary rotations in the correct order", size=29),
                        bullet("Verify it in software", size=29),
                        bullet("Extract angle and axis without loss of precision", size=29), gap=0.5)
        self.show([g[0]])
        t.at("state what", g[1])
        t.at("build it", g[2])
        t.at("verify it", g[3])
        t.at("extract the", g[4])

    # -- 1 reference frames and notation ---------------------------------------------------------------
    def p_frames_1(self, t):
        fig, right = self.split(0.46)
        v = View(28, 22).at((-4.0, -1.0), 2.3)
        ax = self.axes_n(v, 1.2)
        o = Dot(v.p([0, 0, 0]), radius=0.09, color=INK)
        ol = label("Origin", INK).next_to(o, LEFT, buff=0.2)
        led = self.ledger(right, eq(r"\mathbf n_i\cdot\mathbf n_j = \begin{cases}1 & i=j\\ 0 & i\neq j\end{cases}", cap="Orthonormal axes"),
                          eq(r"\mathbf n_1\times\mathbf n_2 = \mathbf n_3", cap="Right-handed set"),
                          bullet("Attitude: orientation of the axes only"), bullet("Position: origin and orientation"), gap=0.5)
        self.show([])
        t.at("an origin", o, ol)
        t.at("three orthogonal", ax, led[0])
        t.at("right-handed set", led[1])
        t.at("only the orientation", led[2])
        t.at("The origin becomes", led[3])

    def _table(self):
        """The table of the reference frames, one row per passage."""
        rows = [["N", "Inertial (ICRF)", "Distant radio sources"], ["E", "Earth-fixed", "Pole, prime meridian"],
                ["O", "Orbit (LVLH)", "Nadir, orbit normal"], ["B", "Body", "Navigation base"],
                ["S, G", "Sensors, gyros", "Mounting surface"]]
        tab = Table(["", "Frame", "Axes defined by"], rows, size=23, dy=0.62, width=7.5, gap=0.3)
        return tab.move_to([-0.75, 2.45, 0], aligned_edge=UP + LEFT)

    def p_frames_2(self, t):
        self.tab = self._table()
        v = self.vo = View(35, 24).at((-3.95, -0.35), 1.42)
        self.earth = globe(v, 0.85)
        stars = VGroup(*[Dot([x, y, 0], radius=0.03, color=GREYN) for x, y in (
            (-6.5, 2.4), (-5.6, 1.6), (-6.4, 0.2), (-2.6, 2.3), (-1.5, 1.6), (-1.3, -2.7), (-6.3, -2.9), (-2.4, -2.2))])
        self.nax = self.axes_n(v, 1.6)
        self.show([stars, self.tab.head])
        t.at("an inertial frame", self.nax)
        t.at("International Celestial", self.tab.r[0])
        t.at("the centre of the Earth", self.earth)
        self.stars = stars

    def p_frames_3(self, t):
        v, th = self.vo, ValueTracker(-25 * D)
        e = frame3(v, lambda: R3(th.get_value()), [r"\mathbf e_1", r"\mathbf e_2", None], [CYAN, CYAN, CYAN], 1.12, sw=SW, size=EQS)
        t.at("The Earth fixed frame", e, self.tab.r[1])
        t.at("it rotates", th.animate.set_value(40 * D), rt=3)
        for m in e:
            m.clear_updaters()
        self.eax = e

    def p_frames_4(self, t):
        v = self.vo
        inc, u, ro = 68 * D, 62 * D, 1.35
        P, Q = R3(-20 * D)[0], np.cos(inc) * R3(-20 * D)[1] + np.array([0, 0, np.sin(inc)])
        at = lambda a: ro * (np.cos(a) * P + np.sin(a) * Q)                                       # noqa: E731
        orb = VMobject(color=DIM, stroke_width=3).set_points_smoothly([v.p(at(a)) for a in np.linspace(-0.6, 2.0, 40)])
        pos = unit(at(u))
        o3, o2 = -pos, -np.cross(P, Q)
        R = np.array([np.cross(o2, o3), o2, o3])
        fr = frame3(v, lambda: R, [r"\mathbf o_1", r"\mathbf o_2", r"\mathbf o_3"], [AMBER] * 3, 0.8, sw=SW, size=EQS, live=False,
                    base=lambda: at(u), loffs=[(0, 0, 0), (0, 0, 0), (-0.28, 0.12, 0)])
        eqs = VGroup(MathTex(r"\mathbf o_3 = -\mathbf r/\|\mathbf r\|", font_size=EQS, color=AMBER), MathTex(
            r"\mathbf o_2 = -(\mathbf r\times\mathbf v)/\|\mathbf r\times\mathbf v\|", font_size=EQS, color=AMBER),
            MathTex(r"\mathbf o_1 = \mathbf o_2\times\mathbf o_3", font_size=EQS, color=AMBER)).arrange(DOWN, buff=0.24, aligned_edge=LEFT)
        eqs.move_to([-0.7, -2.3, 0], aligned_edge=LEFT)
        t.at("a frame that moves", FadeOut(self.eax), FadeOut(self.nax), FadeOut(self.stars), orb, self.tab.r[2])
        t.at("the third axis", fr[2], eqs[0])
        t.at("the second axis", fr[1], eqs[1])
        t.at("the first axis", fr[0], eqs[2])

    def p_frames_5(self, t):
        v = self.vs = View(-20, 20).at((-3.95, 0.0), 1.75)
        sat = satellite(v, lambda: np.eye(3), live=False)
        self.bax1 = frame3(v, lambda: np.eye(3), BLAB_, AXES, 1.1, sw=SW, size=EQS, live=False,
                           loffs=[(0, 0, 0), (0.1, 0.42, 0), (0.35, -0.25, 0)])
        nb = callout("Navigation base: stiff structure that carries the critical attitude sensors and the payload", CYAN, 24)(7.5)
        nb.move_to([-0.75, -2.3, 0], aligned_edge=LEFT)
        self.show([sat, self.bax1], keep=[self.tab.head, *self.tab.r[:3]])
        t.at("fixed in the spacecraft", self.tab.r[3])
        t.at("a navigation base", nb)
        self.nb = nb

    def p_frames_6(self, t):
        v = self.vs
        hi = satellite(v, lambda: np.eye(3), live=False, hi="tracker")
        z = TRACKER
        x = unit(np.cross([0, 1, 0], z))
        R = np.array([x, np.cross(z, x), z])
        fr = frame3(v, lambda: R, [r"\mathbf s_1", r"\mathbf s_2", r"\mathbf s_3"], [AMBER] * 3, 0.55, sw=SW, size=EQS, live=False,
                    base=lambda: np.array([-0.12, 0.12, -0.43]) + 0.26 * z)
        m = callout(MathTex(r"\mathbf r_S = A_{SB}\,\mathbf r_B", font_size=EQ, color=INK), AMBER, head="Mounting matrix")(7.5)
        m.move_to(self.nb)
        t.at("its own unit frame", hi, FadeOut(self.bax1), fr, self.tab.r[4])
        t.at("a mounting matrix", FadeOut(self.nb), m)

    def p_frames_7(self, t):
        g = self.ledger((-6.0, 6.4, -3.0, 2.4), label("Content of an interface document for each frame and matrix", CYAN, 27, weight="BOLD"),
                        bullet("Origin", size=28), bullet("Physical feature that realises each axis", size=28), bullet("Handedness", size=28),
                        bullet("Celestial frames: standard and epoch", size=28),
                        bullet("Matrices: direction of the transformation, e.g. from N to B", AMBER, 27, AMBER), gap=0.48)
        self.show([g[0]])
        t.at("the origin", g[1])
        t.at("the physical feature", g[2])
        t.at("the handedness", g[3])
        t.at("the standard", g[4])
        t.at("the direction of the transformation", g[5])

    def p_frames_8(self, t):
        e = MathTex(r"\mathbf r_B", "=", r"A_{", "B", "N", r"}", r"\mathbf r_N", font_size=80, color=INK).move_to([0, 1.2, 0])
        n = callout("N: inertial reference frame", GREYN, 28)(5.9).move_to([-3.2, -1.0, 0])
        b = callout("B: body frame", OKAY, 28)(5.9).move_to([3.2, -1.0, 0])
        r = label("Subscripts are read from right to left: from N to B", AMBER, 28).move_to([0, -2.3, 0])
        self.show([])
        t.at("N is the inertial", n)
        t.at("B is the body", b)
        t.at("The attitude matrix", e)
        t.at("from right to left", r)

    # -- 2 the direction cosine matrix ----------------------------------------------------------------
    def p_dcm_1(self, t):
        fig, right = self.split(0.46)
        self.v = v = View(28, 22).fit([[0, 0, 0], [1.25, 0, 0], [0, 1.25, 0], [0, 0, 1.25]], fig, pad=0.75)
        r = np.array([0.55, 0.78, 0.72])
        self.rvec = Vec3(v, lambda: r, AMBER, r"\mathbf r", size=EQ, sw=6, live=False)
        self.nax = self.axes_n(v, 1.2)
        box = VGroup(*[DashedLine(v.p(a), v.p(b), color=AMBER, stroke_width=2.5, dash_length=0.09) for a, b in (
            (r, r * [1, 1, 0]), (r * [1, 1, 0], r * [1, 0, 0]), (r * [1, 1, 0], r * [0, 1, 0]), (r, r * [0, 0, 1]))])
        self.eqs = self.ledger(right, eq(r"r_{N,j} = \mathbf n_j\cdot\mathbf r", cap="Component = projection on an axis"),
                               eq(r"\mathbf r = \sum_{j=1}^{3} r_{N,j}\,\mathbf n_j", cap="Expansion in inertial axes"),
                               eq(r"r_{B,i} = \mathbf b_i\cdot\mathbf r = \sum_{j=1}^{3}(\mathbf b_i\cdot\mathbf n_j)\,r_{N,j}",
                                  cap="Projection on a body axis"),
                               eq(r"\left[A_{BN}\right]_{ij} = \mathbf b_i\cdot\mathbf n_j = \cos\theta_{ij}", color=AMBER,
                                  cap="Direction cosine matrix (DCM)"), gap=0.36)
        self.show([])
        t.at("A physical vector", self.rvec, rt=0.5)
        t.at("three components", self.nax)
        t.at("the projection", box, self.eqs[0])
        self.box = box

    def p_dcm_2(self, t):
        t.at("as a sum", self.eqs[1])
        self.bax = self.axes_b(self.v, R0, 1.0)
        t.at("the body axis", self.bax, FadeOut(self.box))
        t.at("the body component", self.eqs[2])

    def p_dcm_3(self, t):
        t.at("are the elements", self.eqs[3])
        a = arc3(self.v, R0[0], [1, 0, 0], 0.8, AMBER, 4)
        m = MathTex(r"\theta_{11}", font_size=EQS, color=AMBER)
        p = self.v.p(0.98 * slerp(R0[0], [1, 0, 0], 0.5))
        t.at("the cosine", a, m.move_to(p))

    def p_dcm_4(self, t):
        rows = [[rf"\mathbf b_{i}\!\cdot\!\mathbf n_{j}" for j in (1, 2, 3)] for i in (1, 2, 3)]
        m = matrix(rows, 40, name="A_{BN}", dx=1.5, dy=0.95).move_to([-3.75, 0.95, 0])
        g = m.g
        rl = VGroup(*[MathTex(rf"\mathbf b_{i + 1}^T", font_size=EQS, color=AXES[i]).next_to(g.br[1], RIGHT, buff=0.3)
                      .set_y(g.row(i).get_y()) for i in range(3)])
        c1 = callout("Row i: body axis i in inertial components", OKAY)(5.7).move_to([3.9, 1.75, 0])
        c2 = callout("Column j: inertial axis j in body components", GREYN)(5.7).move_to([3.9, 0.15, 0])
        use = callout("Instrument along body axis 3: row 3 of the telemetered matrix is the line of sight in inertial axes.", AMBER,
                      head="Use in operations")(13.5).move_to([0, -2.1, 0])
        self.show([m])
        t.at("Row i contains", c1, rl, *[g.row(i).animate.set_color(AXES[i]) for i in range(3)])
        frame = SurroundingRectangle(g.col(0), color=GREYN, stroke_width=3, buff=0.12)
        t.at("Column j contains", c2, frame)
        t.at("the third body axis", use, FadeOut(frame), g.row(0).animate.set_color(DIM), g.row(1).animate.set_color(DIM))

    def _example(self, right):
        """The slide of the numerical example."""
        self.exm = matrix(A60, EQS, name="A_{BN}", colors=AXES)
        s1, s2 = matrix([[x] for x in S_N], EQS, name=r"\mathbf s_N", color=AMBER), matrix([[x] for x in S_B], EQS, name=r"\mathbf s_B", color=AMBER)
        sv = VGroup(s1, MathTex(r"\longrightarrow", font_size=EQ, color=DIM), s2).arrange(RIGHT, buff=0.3)
        chk = VGroup(MathTex(r"\|\mathbf s_N\| = \|\mathbf s_B\| = 1", font_size=EQS, color=OKAY),
                     MathTex(r"s_{N,3} = s_{B,3}", font_size=EQS, color=OKAY)).arrange(RIGHT, buff=0.7)
        return self.ledger(right, self.exm, sv, chk, gap=0.42)

    def p_dcm_5(self, t):
        fig, right = self.split(0.46)
        self.ex = self._example(right)
        c, k = np.array([-3.95, -0.55, 0]), 2.55
        P = lambda a: c + k * np.array([np.cos(a), np.sin(a), 0])                               # noqa: E731
        self.c0, self.k0, self.P = c, k, P
        n = VGroup(arrow2(c, P(0), GREYN, SW), arrow2(c, P(PI / 2), GREYN, SW),
                   MathTex(r"\mathbf n_1", font_size=EQS, color=GREYN).next_to(P(0), DOWN, buff=0.12),
                   MathTex(r"\mathbf n_2", font_size=EQS, color=GREYN).next_to(P(PI / 2), LEFT, buff=0.12))
        a = 60 * D
        b = VGroup(arrow2(c, P(a), C1, SW), arrow2(c, P(a + PI / 2), C2, SW),
                   MathTex(r"\mathbf b_1", font_size=EQS, color=C1).next_to(P(a), UP + RIGHT, buff=0.05),
                   MathTex(r"\mathbf b_2", font_size=EQS, color=C2).next_to(P(a + PI / 2), LEFT, buff=0.12))
        arc = VGroup(Arc(0.9, 0, a, arc_center=c, color=INK, stroke_width=3), label("60°", INK).move_to(c + 1.28 * np.array([np.cos(a / 4), np.sin(a / 4), 0])))
        cap = label("View along the polar axis").move_to([fig[0], 2.5, 0], aligned_edge=LEFT)
        self.fig2 = VGroup(n, b, arc, cap)
        self.show([n, cap])
        t.at("rotated by sixty degrees", b, arc)
        g = self.exm.g
        t.at("The first body axis", FadeIn(self.exm.name_tex), FadeIn(g.br), FadeIn(g.row(0)))
        t.at("The second row", FadeIn(g.row(1)))
        t.at("the third axis", FadeIn(g.row(2)))

    def p_dcm_6(self, t):
        c, k = self.c0, self.k0
        s1, ar, s2 = self.ex[1]
        s = c + k * np.array([S_N[0], S_N[1], 0])
        self.sun = VGroup(arrow2(c, s, AMBER, 6), MathTex(r"\mathbf s", font_size=EQ, color=AMBER).next_to(s, RIGHT, buff=0.12))
        t.at("forty degrees", self.sun)
        t.at("In inertial axes", s1)
        t.at("Multiplication by", ar, s2)

    def p_dcm_7(self, t):
        a, b = self.ex[2]
        t.at("The length", a)
        t.at("the third component", b)

    def p_dcm_8(self, t):
        fig, right = self.split(0.46)
        c, P = self.c0, self.P
        a = 60 * D
        n, u = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0])
        arr = VGroup(Line(c - 1.5 * u, c + 1.5 * u, color=C3, stroke_width=11), Line(c - 1.5 * u - 0.1 * n, c + 1.5 * u - 0.1 * n, color=DIM, stroke_width=4))
        nn = VGroup(arrow2(c, P(a), C1, SW), MathTex(r"\mathbf b_1 \text{ (array normal)}", font_size=EQS, color=C1).next_to(P(a), UP, buff=0.12))
        phi = np.arctan2(S_N[1], S_N[0])
        inc = VGroup(Arc(1.35, phi, a - phi, arc_center=c, color=INK, stroke_width=3), MathTex(r"\theta", font_size=EQS, color=INK)
                     .move_to(c + 1.68 * np.array([np.cos((a + phi) / 2), np.sin((a + phi) / 2), 0])))
        cap = label("Solar array, seen along its rotation axis").move_to([fig[0], 2.5, 0], aligned_edge=LEFT)
        led = self.ledger(right, eq(r"\cos\theta = \mathbf b_1\cdot\mathbf s = s_{B,1} = 0.894", cap="Angle of incidence"),
                          eq(rf"\theta = {INC:.1f}^\circ"), eq(r"A_\mathrm{proj} = 0.89\,A_\mathrm{array}", cap="Projected area", color=AMBER),
                          callout("One element of the transformed vector is the input of the power budget."), gap=0.42)
        self.show([cap, arr, self.sun], keep=[self.sun])
        t.at("the solar array", nn)
        t.at("The first component", led[0], inc)
        t.at("twenty-seven degrees", led[1])
        t.at("The projected", led[2])
        t.at("the power budget", led[3])

    def p_dcm_9(self, t):
        e = MathTex(r"\left[A_{BN}\right]_{ij} = \mathbf b_i\cdot\mathbf n_j", font_size=56, color=INK).move_to([0, 1.5, 0])
        g = self.ledger((-5.2, 5.2, -2.6, 0.6), callout("Rows: body axes in inertial components", OKAY, 29), callout(
            "Columns: inertial axes in body components", GREYN, 29))
        self.show([])
        t.at("the attitude matrix", e)
        t.at("Its rows", g[0])
        t.at("its columns", g[1])

    # -- 3 passive and active rotations -----------------------------------------------------------------
    def _plane(self, c, k, active):
        """The same rotation by 35 degrees, once of the frame (passive) and once of the vector (active)."""
        a, r = 35 * D, 0.95 * np.array([np.cos(62 * D), np.sin(62 * D)])
        P = lambda x, y: np.array([c[0] + k * x, c[1] + k * y, 0])                               # noqa: E731
        g = VGroup()
        for i, q in enumerate((0, PI / 2)):
            tip = P(np.cos(q), np.sin(q))
            g.add(arrow2(P(0, 0), tip, GREYN, SW), MathTex(NLAB_[i], font_size=EQS, color=GREYN).next_to(tip, DOWN if i == 0 else LEFT, buff=0.12))
        u = r if not active else np.array([np.cos(-a) * r[0] - np.sin(-a) * r[1], np.sin(-a) * r[0] + np.cos(-a) * r[1]])
        if active:
            old = DashedLine(P(0, 0), P(*r), color=AMBER, stroke_width=4, dash_length=0.12)
            g.add(old, MathTex(r"\mathbf r", font_size=EQS, color=AMBER).next_to(P(*r), UP, buff=0.1),
                  arrow2(P(0, 0), P(*u), AMBER, 6), MathTex(r"\mathbf r'", font_size=EQ, color=AMBER).next_to(P(*u), RIGHT, buff=0.12),
                  Arc(0.75, 62 * D, -a, arc_center=P(0, 0), color=INK, stroke_width=3))
        else:
            for i, q in enumerate((a, a + PI / 2)):
                tip = P(np.cos(q), np.sin(q))
                g.add(arrow2(P(0, 0), tip, AXES[i], SW), MathTex(BLAB_[i], font_size=EQS, color=AXES[i]).next_to(tip, RIGHT if i == 0 else UP, buff=0.1))
            g.add(arrow2(P(0, 0), P(*r), AMBER, 6), MathTex(r"\mathbf r", font_size=EQ, color=AMBER).next_to(P(*r), UP, buff=0.1),
                  Arc(0.75, 0, a, arc_center=P(0, 0), color=INK, stroke_width=3))
        return g

    def p_passive_1(self, t):
        ha = label("Passive: the frame rotates", CYAN, 27, weight="BOLD").move_to([-6.6, 2.4, 0], aligned_edge=LEFT)
        hb = label("Active: the vector rotates", CYAN, 27, weight="BOLD").move_to([0.9, 2.4, 0], aligned_edge=LEFT)
        A, B = self._plane((-4.2, -1.35), 2.6, False), self._plane((2.6, -1.35), 2.6, True)
        ea = MathTex(r"\mathbf r_B = A_{BN}\,\mathbf r_N", font_size=EQ, color=INK).move_to([-3.9, -2.75, 0])
        eb = MathTex(r"\mathbf r'_N = A_{BN}\,\mathbf r_N", font_size=EQ, color=INK).move_to([3.4, -2.75, 0])
        self.show([])
        t.at("two ways", ha, hb)
        t.at("the vector is fixed", A)
        t.at("converts components", ea)
        t.at("only one frame", B)
        t.at("a new vector", eb)

    def p_passive_2(self, t):
        p = matrix([[r"\cos\alpha", r"\sin\alpha", "0"], [r"-\sin\alpha", r"\cos\alpha", "0"], ["0", "0", "1"]], EQS, name=r"R_3(\alpha)", dx=1.5, dy=0.75)
        q = matrix([[r"\cos\alpha", r"-\sin\alpha", "0"], [r"\sin\alpha", r"\cos\alpha", "0"], ["0", "0", "1"]], EQS, name=r"R_3^T(\alpha)", dx=1.5, dy=0.75)
        p.move_to([-3.5, 0.9, 0])
        q.move_to([3.5, 0.9, 0])
        hp = label("Passive (this course)", OKAY, 26, weight="BOLD").next_to(p.g, UP, buff=0.35)
        hq = label("Active", CYAN, 26, weight="BOLD").next_to(q.g, UP, buff=0.35)
        c = callout("Same axis, same angle: the two matrices differ only in the sign of two elements.", ERR, 27)(12.6).move_to([0, -1.9, 0])
        self.show([])
        t.at("both interpretations", p, hp)
        t.at("The active matrix", q, hq)
        t.at("the sign of two", c, p.g.e[0][1].animate.set_color(AMBER), p.g.e[1][0].animate.set_color(AMBER),
             q.g.e[0][1].animate.set_color(AMBER), q.g.e[1][0].animate.set_color(AMBER))

    def p_passive_3(self, t):
        L, R = self.split(0.62)
        src = ("from scipy.spatial.transform import Rotation\n\nr = Rotation.from_euler('z', 90, degrees=True)\nr.as_matrix()\n"
               "# [[0, -1, 0],\n#  [1,  0, 0],\n#  [0,  0, 1]]\nr.apply([1, 0, 0])\n# [0, 1, 0]")
        c = self.ledger(L, label("SciPy", CYAN, 27, weight="BOLD"), code(src, 20), gap=0.3)
        led = self.ledger(R, eq(r"\mathbf n_1 \;\mapsto\; \mathbf n_2", cap="The vector rotates"),
                          eq(r"M_\mathrm{SciPy} = A_{BN}^T", color=AMBER, cap="In our convention"),
                          callout("Transpose at the interface, in one place, and test it.", OKAY), gap=0.6)
        self.show([c[0]])
        t.at("As an example", c[1])
        t.at("maps the first", led[0])
        t.at("an active rotation", led[1])
        t.do(led[2])

    def p_passive_4(self, t):
        L, R = self.split(0.47)
        v = 29.78e3
        self.ab = ab = np.degrees(v / 299792458) * 3600
        assert round(ab, 1) == 20.5 and round(2 * ab, 1) == 41.0
        s0, vc = R0[2], np.array([0.6, -0.8, 0]) * v / 299792458            # check of the sign: M&C Eqs. (4.13), (4.14), (4.16)
        th, sa = np.cross(vc, s0), s0 + vc - (s0 @ vc) * s0
        assert np.allclose(sa, s0 - np.cross(th, s0), atol=1e-12) and np.allclose(sa + np.cross(th, sa), s0, atol=2e-8)
        c = np.array([-5.2, -2.5, 0])
        true, app = c + np.array([0, 4.5, 0]), c + 4.5 * np.array([np.sin(20 * D), np.cos(20 * D), 0])
        g1 = VGroup(DashedLine(c, true, color=GREYN, stroke_width=4, dash_length=0.14), label("True direction").next_to(true, UP, buff=0.12).shift([0.35, 0, 0]))
        g2 = VGroup(arrow2(c, app, AMBER, 6), label("Apparent direction", AMBER).next_to(app, RIGHT, buff=0.15))
        g3 = VGroup(arrow2(c, c + [2.6, 0, 0], CYAN, 6), MathTex(r"\mathbf v", font_size=EQ, color=CYAN).next_to(c + [2.6, 0, 0], RIGHT, buff=0.12))
        an = VGroup(Arc(2.6, PI / 2, -20 * D, arc_center=c, color=INK, stroke_width=3), MathTex(r"v/c", font_size=EQS, color=INK).move_to(c + np.array([0.5, 2.95, 0])))
        nt = label("Angle not to scale", size=20).move_to([L[0] + 3.6, -3.1, 0], aligned_edge=LEFT)
        self.led4 = self.ledger(R, eq(r"\mathbf s_\mathrm{app}\approx \mathbf s_\mathrm{true} + \frac{\mathbf v}{c} - \left(\mathbf s_\mathrm{true}\cdot\frac{\mathbf v}{c}\right)\mathbf s_\mathrm{true}",
                                      size=EQS, cap="Stellar aberration, first order"),
                                eq(rf"\frac{{v}}{{c}} = \frac{{29.8\ \mathrm{{km/s}}}}{{299\,792\ \mathrm{{km/s}}}} = {ab:.1f}''", size=EQS, cap="Motion of the Earth around the Sun"),
                                eq(r"A_\mathrm{true} = e^{[\boldsymbol\theta_\mathrm{aber}\times]}\,A_\mathrm{aber},\quad \boldsymbol\theta_\mathrm{aber} = \frac{\mathbf v}{c}\times\mathbf s_\mathrm{true}", size=EQS, cap="Correction in flight software"), gap=0.5)
        self.show([g1])
        t.at("the apparent direction", g3, g2, an, nt)
        t.at("This velocity aberration", self.led4[0])
        t.at("twenty arc seconds", self.led4[1])
        t.at("corrects for it", self.led4[2])

    def p_passive_5(self, t):
        box = (-6.75, 0.6, -3.1, 2.6)
        p = Plot(box, (0, 3), (0, 50), "", "Residual error, arcsec", [], [0, 10, 20, 30, 40, 50])
        bars, x = VGroup(), [0.5, 1.5, 2.5]
        for q, h, n, n2, c in zip(x, (0.0, self.ab, 2 * self.ab), ("Correct sign", "No correction", "Wrong sign"), ("0", "20.5", "41.0"), (OKAY, GREYN, ERR)):
            a, b = p.at(q - 0.3, 0.0), p.at(q + 0.3, max(h, 0.25))
            r = Rectangle(width=b[0] - a[0], height=b[1] - a[1], stroke_width=0, fill_color=c, fill_opacity=1).move_to((a + b) / 2)
            bars.add(VGroup(r, label(n2, c, 25).next_to(r, UP, buff=0.12), label(n, INK, 21).move_to([(a + b)[0] / 2, box[2] + 0.12, 0])))
        led = self.ledger((1.3, 6.75, -3, 2.5), callout("WMAP: the sign of the aberration correction was wrong. The error was easily corrected in flight software.",
                                                        ERR, 25, head="Flight case"), callout("A wrong sign doubles the error that the correction should remove.", AMBER, 25), gap=0.5)
        self.show([p])
        t.at("this correction", led[0])
        t.at("the original error", bars[0], bars[1])
        t.at("It doubles it", bars[2], led[1])

    def p_passive_6(self, t):
        tab = Table(["Test case", "Error from a transposed matrix", "Detected"],
                    [["Identity", "0°", "no"], ["Rotation by 0.01°", "0.02°", "within noise"], ["Rotation by 90° about axis 1", "180°", "yes"],
                     ["Rotation by 90° about axis 2", "180°", "yes"], ["Rotation by 90° about axis 3", "180°", "yes"]],
                    size=25, dy=0.78, width=13.0, colors={0: ERR, 1: ERR})
        tab.move_to([-6.3, 2.2, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("the identity matrix", tab.r[0])
        t.at("very small angles", tab.r[1])
        t.at("A useful unit test", tab.r[2])
        t.at("all three axes", tab.r[3], tab.r[4])

    def p_passive_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.0), eq(r"\mathbf r_B = A_{BN}\,\mathbf r_N", size=56), callout(
            "Convention of this course: passive. The matrix converts components, the physical vector is unchanged.", OKAY, 28), callout(
            "External code: establish the convention with a test before use.", AMBER, 28), gap=0.55)
        self.show([])
        t.at("every attitude matrix", g[0])
        t.at("It converts", g[1])
        t.at("When you connect", g[2])

    # -- 4 orthogonality and consistency checks -----------------------------------------------------------
    def p_orth_1(self, t):
        L, R = self.split(0.46)
        m = matrix(A60, EQS, name="A_{BN}", colors=AXES).move_to([-3.75, 0.9, 0])
        led = self.ledger(R, eq(r"\mathbf b_i\cdot\mathbf b_i = 1", cap="Unit length of each row"), eq(r"\mathbf b_i\cdot\mathbf b_j = 0,\quad i\neq j", cap="Rows perpendicular"),
                          eq(r"A\,A^T = I", size=56, color=AMBER, cap="Orthogonal matrix"), gap=0.6)
        ck = VGroup(MathTex(r"0.500^2 + 0.866^2 = 1", font_size=EQS, color=OKAY), MathTex(r"0.500\cdot(-0.866) + 0.866\cdot 0.500 = 0", font_size=EQS, color=OKAY)
                    ).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([-3.8, -1.6, 0])
        self.show([m])
        t.at("unit length", led[0], ck[0])
        t.at("perpendicular", led[1], ck[1])
        t.at("A times A transpose", led[2])

    def p_orth_2(self, t):
        a = node("N", 1.7, 1.2, at=(-4.4, 1.0), size=30)
        b = node("B", 1.7, 1.2, at=(4.4, 1.0), size=30)
        up = link((-3.55, 1.25), (3.55, 1.25), r"$A_{BN}$", CYAN, size=27)
        dn = link((3.55, 0.75), (-3.55, 0.75), r"$A_{NB} = A_{BN}^{-1} = A_{BN}^{T}$", AMBER, side=DOWN, size=27)
        c = self.ledger((-5.3, 5.3, -2.9, -0.9), bullet("No matrix inversion, no arithmetic operations", size=28), bullet("No division, therefore no numerical failure", size=28))
        self.show([a, b, up])
        t.at("is its transpose", dn)
        t.at("no arithmetic operations", c[0])
        t.at("fail numerically", c[1])

    def p_orth_3(self, t):
        L, R = self.split(0.5)
        v1, v2 = View(28, 22).at((-5.1, -0.9), 1.65), View(28, 22).at((-1.7, -0.9), 1.65)
        good = frame3(v1, lambda: np.eye(3), [f"{i}" for i in "123"], AXES, 1.0, sw=SW, size=EQS, live=False)
        bad = frame3(v2, lambda: np.diag([1.0, -1, 1]), [f"{i}" for i in "123"], AXES, 1.0, sw=SW, size=EQS, live=False)
        lg = MathTex(r"\det A = +1", font_size=EQS, color=OKAY).move_to([-4.9, 1.9, 0])
        lb = MathTex(r"\det A = -1", font_size=EQS, color=ERR).move_to([-1.7, 1.9, 0])
        led = self.ledger(R, eq(r"\det(A A^T) = (\det A)^2 = 1"), bullet("+1: rotation", OKAY, 28, OKAY), bullet("−1: right-handed becomes left-handed", ERR, 27, ERR),
                          callout("Look for one wrong sign or two exchanged axes in the mounting matrix.", AMBER, head="Typical cause"), gap=0.5)
        self.show([])
        t.at("plus one or minus one", led[0])
        t.do(good, lg, led[1])
        t.at("The value minus one", bad, lb, led[2])
        t.at("In practice", led[3])

    def p_orth_4(self, t):
        rows = [[("" if j < i else r"\bullet") for j in range(3)] for i in range(3)]
        g = matrix([[x or r"\circ" for x in r] for r in rows], 46, name=r"A A^T", dx=0.95, dy=0.8).move_to([-3.6, 0.9, 0])
        for i in range(3):
            for j in range(3):
                g.g.e[i][j].set_color(AMBER if j >= i else FAINT)
        cap = label("Symmetric: 6 independent equations", AMBER, 24).next_to(g, DOWN, buff=0.4)
        tab = Table(["", ""], [["Elements", "9"], ["Constraints", "− 6"], ["Degrees of freedom", "3"]], size=29, dy=0.85, width=5.6, align="lr", colors={2: CYAN})
        tab.move_to([1.0, 2.2, 0], aligned_edge=UP + LEFT)
        c = callout("Redundancy costs telemetry volume, and it allows error detection.")(12.4).move_to([0, -2.3, 0])
        self.show([g])
        t.at("six independent", cap)
        t.at("Nine elements", tab.r[0])
        t.at("with six constraints", tab.r[1])
        t.at("three degrees", tab.r[2])
        t.at("a redundant description", c)

    def p_orth_5(self, t):
        T32, E32, T64, E64 = _drift()
        p = Plot((-6.75, 6.75, -3.2, 2.7), (0, 24), (-16, 0), "Time, h   (10 updates per second, 0.62 °/s)", "Largest element of |A Aᵀ − I|",
                 [0, 4, 8, 12, 16, 20, 24], [-16, -12, -8, -4, 0], logy=True)
        a, b = p.line(T32, E32, ERR, 5), p.line(T64, E64, CYAN, 5)
        la, lb = p.tag("single precision", 15, E32[-1], ERR, UP, 0.12, 24), p.tag("double precision", 15, E64[-1], CYAN, UP, 0.12, 24)
        va = p.tag(f"{100 * E32[-1]:.1f} %", 22, E32[-1], ERR, DOWN, 0.3, 24)
        vb = p.tag("4 × 10⁻¹¹", 21.6, E64[-1], CYAN, DOWN, 0.3, 24)
        self.show([p])
        t.at("ten times per second", Create(a), Create(b), rt=2.5)
        t.at("single precision", la)
        t.at("two percent", va)
        t.at("In double precision", lb, vb)

    def p_orth_6(self, t):
        L, R = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -3, 2.2), label("Direction cosine matrix", CYAN, 28, weight="BOLD"), bullet("9 elements, 6 constraints"),
                        bullet("Orthogonalisation of three rows"), gap=0.5)
        b = self.ledger((R[0], R[1], -3, 2.2), label("Quaternion (lecture 1.3)", CYAN, 28, weight="BOLD"), bullet("4 elements, 1 constraint"),
                        bullet("Division by one norm"), bullet("No singularity"), gap=0.5)
        c = callout("Defect of orthogonality: lengths change and angles are distorted.", ERR, 28)(13.5).move_to([0, -2.2, 0])
        self.show([a[0], a[1]])
        t.at("changes the length", c)
        t.at("must be orthogonalised", a[2])
        t.at("The quaternion", b[0], b[1])
        t.at("one scalar", b[2])
        t.at("without a singularity", b[3])

    def p_orth_7(self, t):
        g = self.ledger((-6.0, 6.0, -3.1, 2.4), label("Validity check", CYAN, 28, weight="BOLD"), eq(r"\max_{i,j}\left|\,A A^T - I\,\right|_{ij} < \varepsilon"),
                        eq(r"\left|\det A - 1\right| < \varepsilon"), gap=0.5)
        tab = Table(["Data", "Example of a tolerance"], [["Double precision, computed", r"$10^{-12}$"], ["Single precision, computed", r"$10^{-6}$"],
                                                    ["Typed with four decimals", r"$10^{-3}$"]], size=26, dy=0.68, width=9.8)
        tab.move_to([-6.0, -0.55, 0], aligned_edge=UP + LEFT)
        self.show([g[0]])
        t.at("The largest element", g[1])
        t.at("the determinant", g[2])
        t.at("The tolerance", tab.head, tab.r[0], tab.r[1])
        t.at("four decimals", tab.r[2])

    def p_orth_8(self, t):
        tab = Table(["Defect", "Orthogonality", "Determinant", "90° test"],
                    [["Corrupted element", "detected", "in general", "detected"], ["Two axes exchanged", "passes", "detected", "detected"],
                     ["Transposed matrix", "passes", "passes", "detected"]], size=27, dy=0.85, width=12.6, colors={2: AMBER})
        tab.move_to([-6.3, 2.0, 0], aligned_edge=UP + LEFT)
        c = callout("Valid does not mean correct.", AMBER, 30)(12.6).move_to([0, -2.3, 0])
        self.show([tab.head, tab.r[0], tab.r[1]])
        t.at("necessarily the correct", c)
        t.at("The transpose", tab.r[2])

    # -- 5 elementary rotations ------------------------------------------------------------------------------
    def p_elem_1(self, t):
        g = VGroup()
        for i, x in enumerate((-4.4, 0.0, 4.4)):
            v = View(32, 24).at((x, -0.5), 1.75)
            ax = frame3(v, lambda: np.eye(3), NLAB_, [AXES[i] if j == i else GREYN for j in range(3)], 1.0, sw=SW, size=EQS, live=False)
            g.add(VGroup(ax, turn_arrow(v, np.eye(3)[i], 0.26, 0.72, color=AMBER, sw=4), MathTex(rf"R_{i + 1}(\alpha)", font_size=EQ, color=AXES[i]).move_to([x, 2.3, 0])))
        c = callout("Positive angle: right-hand rule, counterclockwise when the axis points towards the observer.")(13.0).move_to([0, -2.75, 0])
        self.show([])
        t.at("a single coordinate axis", g[0], g[1], g[2])
        t.at("right-hand rule", c)

    def _r3fig(self, c, k, a):
        P = lambda q: np.array([c[0] + k * np.cos(q), c[1] + k * np.sin(q), 0])                   # noqa: E731
        o = np.array([*c, 0.0])
        n = VGroup(*[VGroup(arrow2(o, P(q), GREYN, SW), MathTex(NLAB_[i], font_size=EQS, color=GREYN).next_to(P(q), DOWN if i == 0 else RIGHT, buff=0.12))
                     for i, q in enumerate((0, PI / 2))])
        b = [VGroup(arrow2(o, P(q), AXES[i], SW), MathTex(BLAB_[i], font_size=EQS, color=AXES[i]).next_to(P(q), RIGHT if i == 0 else UP, buff=0.1))
             for i, q in enumerate((a, a + PI / 2))]
        foot = lambda q: np.array([P(q)[0], c[1], 0])                                              # noqa: E731
        pr = [VGroup(DashedLine(P(q), foot(q), color=AXES[i], stroke_width=3, dash_length=0.1),
                     Line(o, foot(q), color=AXES[i], stroke_width=8).set_opacity(0.6)) for i, q in enumerate((a, a + PI / 2))]
        arcs = [VGroup(Arc(0.62, q, a, arc_center=o, color=INK, stroke_width=3), MathTex(r"\alpha", font_size=EQS, color=INK).move_to(
            o + 0.9 * np.array([np.cos(q + a / 2), np.sin(q + a / 2), 0]))) for q in (0, PI / 2)]
        return n, b, pr, arcs

    def p_elem_2(self, t):
        L, R = self.split(0.46)
        n, b, pr, arcs = self._r3fig((-3.75, -1.3), 2.75, 32 * D)
        led = self.ledger(R, eq(r"\mathbf b_1 = \cos\alpha\,\mathbf n_1 + \sin\alpha\,\mathbf n_2", color=C1), eq(r"\mathbf b_2 = -\sin\alpha\,\mathbf n_1 + \cos\alpha\,\mathbf n_2", color=C2),
                          eq(r"\mathbf b_3 = \mathbf n_3", color=C3), gap=0.4)
        self.show([n])
        t.at("After a rotation", b[0], b[1], arcs[0])
        t.at("the components cosine", pr[0], led[0])
        t.at("ninety degrees ahead", arcs[1], pr[1])
        t.at("minus sine alpha", led[1])
        t.at("The third axis is", led[2])
        self.led = led
        self.R3 = matrix([[r"\cos\alpha", r"\sin\alpha", "0"], [r"-\sin\alpha", r"\cos\alpha", "0"], ["0", "0", "1"]], EQS, name=r"R_3(\alpha)", dx=1.5, dy=0.72, colors=AXES)
        self.R3.next_to(led[2], DOWN, buff=0.5).align_to(led[2], LEFT)

    def p_elem_3(self, t):
        m = self.R3
        t.at("gives R three", m)
        s = SurroundingRectangle(m.g.e[0][1], color=AMBER, stroke_width=3, buff=0.1)
        t.at("the positive sine", s)
        c = callout("+sin above the diagonal: passive. Below: active.", AMBER, 25)(6.75).next_to(m, DOWN, buff=0.35).align_to(m, LEFT)
        t.at("An active rotation", c)

    def p_elem_4(self, t):
        T = [[["1", "0", "0"], ["0", r"\cos\alpha", r"\sin\alpha"], ["0", r"-\sin\alpha", r"\cos\alpha"]],
             [[r"\cos\alpha", "0", r"-\sin\alpha"], ["0", "1", "0"], [r"\sin\alpha", "0", r"\cos\alpha"]],
             [[r"\cos\alpha", r"\sin\alpha", "0"], [r"-\sin\alpha", r"\cos\alpha", "0"], ["0", "0", "1"]]]
        a0 = 0.7
        num = {r"\cos\alpha": np.cos(a0), r"\sin\alpha": np.sin(a0), r"-\sin\alpha": -np.sin(a0), "0": 0.0, "1": 1.0}
        for i, f in enumerate((R1, R2, R3)):
            assert np.allclose([[num[x] for x in r] for r in T[i]], f(a0))
        M = [matrix(x, 31, dx=1.18, dy=0.75).move_to([(-4.55, 0, 4.55)[i], 0.7, 0]) for i, x in enumerate(T)]
        H = [MathTex(rf"R_{i + 1}(\alpha)", font_size=EQ, color=INK).next_to(m, UP, buff=0.3) for i, m in enumerate(M)]
        tab = Table(["Rotation axis", "3", "1", "2"], [["Position of +sin (row, column)", "(1, 2)", "(2, 3)", "(3, 1)"]], size=27, dy=0.72, width=11.5)
        tab.move_to([-5.75, -1.6, 0], aligned_edge=UP + LEFT)
        box = lambda i, r, c: SurroundingRectangle(M[i].g.e[r][c], color=AMBER, stroke_width=3, buff=0.09)          # noqa: E731
        self.show([M[2], H[2]])
        t.at("R one and R two", M[0], H[0], M[1], H[1])
        t.at("the lower left corner", box(1, 2, 0))
        t.at("a cyclic rule", tab.head, tab.r[0])
        t.at("for the third axis", box(2, 0, 1))
        t.at("for the first axis", box(0, 1, 2))

    def p_elem_5(self, t):
        L, R = self.split(0.42)
        v, th = View(35, 24).at((-3.95, -0.4), 1.5), ValueTracker(0.01)
        n = self.axes_n(v, 1.55)
        e = frame3(v, lambda: R3(th.get_value()), [r"\mathbf e_1", r"\mathbf e_2", None], [CYAN] * 3, 1.25, sw=SW, size=EQS, loffs=[(0.62, -0.1, 0), (0, 0, 0), (0, 0, 0)])
        led = self.ledger(R, eq(r"\mathbf r_E = A_{EN}\,\mathbf r_N"), eq(r"A_{EN} = R_3(\theta_\mathrm{GMST})", color=AMBER, cap="Simplified model"),
                          callout("Precession, nutation and polar motion are treated in the orbit modules.", head="Precise model adds"), gap=0.55)
        self.show([globe(v, 0.85), n])
        t.at("Earth fixed frame", led[0], e)
        t.at("it is R three", led[1], th.animate.set_value(50 * D), rt=3)
        for m in e:
            m.clear_updaters()
        t.at("Precise work", led[2])

    def p_elem_6(self, t):
        we, re = 7.2921159e-5, 6378.137e3
        assert round(we / AS) == 15 and round(we * re) == 465
        dt = np.linspace(0, 5, 2)
        p = Plot((-6.75, 0.9, -3.2, 2.7), (0, 5), (0, 2500), "Clock error, s", "Displacement of a target on the equator, m", [0, 1, 2, 3, 4, 5], [0, 500, 1000, 1500, 2000, 2500])
        ln = p.line(dt, we * re * dt, AMBER, 5)
        d = VGroup(p.dots([1], [we * re], INK, 0.08), p.tag("465 m", 1.1, we * re - 60, INK, RIGHT, 0.12, 25))
        led = self.ledger((1.6, 6.75, -3, 2.5), eq(r"\omega_E = 15.04''\ \mathrm{per\ second}", size=EQS), eq(r"\Delta s = \omega_E\,R_E\,\Delta t"),
                          callout("The time tag belongs in the pointing error budget.", AMBER), gap=0.6)
        self.show([p])
        t.at("fifteen arc seconds", led[0])
        t.at("wrong by one second", led[1], Create(ln))
        t.at("four hundred and sixty-five", d)
        t.at("The time tag", led[2])

    def p_elem_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 1.6), callout("Derive once, from the direction cosines", CYAN, 30), callout("Implement once, in one module", CYAN, 30),
                        callout("Verify the sign of the sine with 90° about each axis", OKAY, 30), gap=0.45)
        self.show([])
        t.at("Derive them once", g[0])
        t.at("implement them", g[1])
        t.at("verify the sign", g[2])

    # -- 6 composition of rotations -------------------------------------------------------------------------
    def p_comp_1(self, t):
        xs = (-5.2, 0.0, 5.2)
        n, b, s = [node(k, 2.4, 1.2, at=(x, 1.5), size=28, sub=u) for k, x, u in zip("NBS", xs, ("inertial", "body", "star tracker"))]
        l1, l2 = link(n, b, r"$A_{BN}$", CYAN, size=27), link(b, s, r"$A_{SB}$", CYAN, size=27)
        l3 = link((-5.2, 0.9), (5.2, 0.9), r"$A_{SN}$", AMBER, via=[(-5.2, -0.1), (5.2, -0.1)], side=DOWN, size=27)
        led = self.ledger((-3.6, 6.75, -3.2, -1.1), eq(r"\mathbf r_S = A_{SB}\,(A_{BN}\,\mathbf r_N)"), eq(r"A_{SN} = A_{SB}\,A_{BN}", size=50, color=AMBER), gap=0.4)
        self.show([n, b, s])
        t.at("First A B N", l1)
        t.at("then A S B", l2, led[0])
        t.at("The product of both", l3, led[1])

    def p_comp_2(self, t):
        ok = MathTex(r"A_{S", r"B}", r"\,A_{", r"B", r"N}", r"\;\rightarrow\;", r"A_{SN}", font_size=54, color=INK).move_to([-3.6, 1.7, 0])
        for i in (1, 3):
            ok[i].set_color(OKAY)
        no = MathTex(r"A_{B", r"N}", r"\,A_{", r"S", r"B}", r"\;\rightarrow\;", r"?", font_size=54, color=INK).move_to([3.6, 1.7, 0])
        for i in (1, 3, 6):
            no[i].set_color(ERR)
        self.show([])
        t.at("the adjacent inner", ok)
        t.at("the outer ones", label("inner subscripts match", OKAY, 25).next_to(ok, DOWN, buff=0.35))
        c = code("A_SN = A_SB @ A_BN        # S<-B, B<-N   consistent\nA_xx = A_BN @ A_SB        # B<-N, S<-B   rejected in review", 24, hi=(0,))(13.0)
        c.move_to([0, -1.6, 0])
        t.at("the variable names", c)
        t.at("a wrong product", no, label("N and S do not match", ERR, 25).next_to(no, DOWN, buff=0.35))

    def p_comp_3(self, t):
        a = node("Star tracker output", 3.4, 1.1, sub="every sample", at=(-4.9, 1.8), size=25)
        m = node("Mounting matrix", 3.4, 1.1, sub="parameter", at=(-4.9, -0.4), size=25)
        x = node("$\\times$", 1.0, 1.0, CYAN, at=(0.2, 1.8), size=30)
        tr = node("$(\\cdot)^T$", 1.4, 0.95, at=(0.2, -0.4), size=26)
        o = node("Body attitude", 3.0, 1.1, OKAY, at=(4.9, 1.8), size=25)
        l1, l2, l3 = link(a, x, r"$A_{SN}$", INK, size=25), link(m, tr, r"$A_{SB}$", INK, size=25), link(tr, x, r"$A_{BS}$", INK, side=RIGHT, size=25)
        l4 = link(x, o, r"$A_{BN}$", OKAY, size=25)
        e = MathTex(r"A_{BN} = A_{SB}^{T}\,A_{SN} = A_{BS}\,A_{SN}", font_size=50, color=AMBER).move_to([0, -2.4, 0])
        self.show([a])
        t.at("the attitude of its own", x, l1)
        t.at("The mounting matrix", m)
        t.at("the transpose of", l2, tr, l3)
        t.at("the body attitude", l4, o)
        t.at("A B N equals", e)

    def p_comp_4(self, t):
        rng, n = np.random.default_rng(4), 240
        noise, bias = 0.03, 0.1
        y = bias + noise * rng.normal(size=n)
        k = np.arange(1, n + 1)
        mean = np.cumsum(y) / k
        p = Plot((-6.75, 1.4, -3.2, 2.7), (0, n), (0, 0.2), "Sample", "Attitude error about one axis, deg", [0, 60, 120, 180, 240], [0, 0.05, 0.1, 0.15, 0.2])
        d, ln = p.dots(k, y, GREYN, 0.025), p.line(k, mean, AMBER, 5)
        led = self.ledger((2.0, 6.75, -3, 2.5), eq(r"\delta\theta = 0.1^\circ"), eq(r"h\,\delta\theta = 960\ \mathrm m", color=AMBER, cap="Ground error at 550 km"),
                          callout("Averaging removes noise. It does not remove an alignment error.", ERR), gap=0.6)
        self.show([p])
        t.at("wrong by zero point one degrees", led[0], d)
        t.at("nine hundred and sixty metres", led[1])
        t.at("Averaging", Create(ln), rt=1.5)
        t.do(p.tag("running mean", 130, 0.178, AMBER, UP, 0.0, 23), led[2])

    def p_comp_5(self, t):
        one, two = R3(90 * D) @ R1(90 * D), R1(90 * D) @ R3(90 * D)
        d = one @ two.T
        assert np.isclose((np.trace(d) - 1) / 2, np.cos(120 * D))
        rows = [("Axis 1, then axis 3", (np.eye(3), R1(90 * D), one), 1.35), ("Axis 3, then axis 1", (np.eye(3), R3(90 * D), two), -1.55)]
        G = []
        for name, Rs, y in rows:
            g = VGroup()
            for i, R in enumerate(Rs):
                x = -2.5 + 3.2 * i
                g.add(VGroup(satellite(View(28, 22).at((x, y + 0.1), 0.8), lambda R=R: R, live=False),
                             label(("Start", "after 90°", "after 2 × 90°")[i], size=21).move_to([x, y - 1.38, 0])))
            G.append((label(name, INK, 25).move_to([CX0, y, 0], aligned_edge=LEFT), g))
        c = VGroup(MathTex(r"120^\circ", font_size=50, color=AMBER), label("apart", AMBER, 24)).arrange(DOWN, buff=0.12).move_to([5.95, -0.1, 0])
        self.show([])
        t.at("The first consists", G[0][0], G[0][1][0], G[0][1][1])
        t.at("followed by", G[0][1][2])
        t.at("The second uses", G[1][0], G[1][1][0], G[1][1][1])
        t.at("the opposite order", G[1][1][2])
        t.at("one hundred and twenty degrees", c)

    def p_comp_6(self, t):
        a = np.logspace(-2, np.log10(90), 60)
        gap = []
        for x in a * D:
            d = (R3(x) @ R1(x)) @ (R1(x) @ R3(x)).T
            s = np.linalg.norm([d[1, 2] - d[2, 1], d[2, 0] - d[0, 2], d[0, 1] - d[1, 0]]) / 2
            gap.append(np.arctan2(s, (np.trace(d) - 1) / 2) / AS)
        gap = np.array(gap)
        one = np.interp(0, np.log10(a), gap)
        g1 = float(np.exp(np.interp(0, np.log10(a), np.log(gap))))
        assert round(g1) == 63 and one > 0
        p = Plot((-6.75, 2.0, -3.2, 2.7), (-2, 2), (-3, 6), "Angle of each rotation, deg", "Difference between the two orders, arcsec", [-2, -1, 0, 1, 2],
                 [-3, 0, 3, 6], logx=True, logy=True)
        c = p.line(a, gap, AMBER, 5)
        q = VGroup(p.dots([1], [g1], INK, 0.08), p.tag("1°: 63 arcsec", 1, g1 * 0.8, INK, RIGHT, 0.2, 24))
        led = self.ledger((2.6, 6.75, -3, 2.5), eq(r"\delta \approx \alpha\,\beta", size=50, cap="Second order, in radians"),
                          callout("Small errors: the three axes can be treated separately.", OKAY), gap=0.7)
        self.show([p])
        t.at("With one degree", Create(c), rt=1.2)
        t.at("sixty-three arc seconds", q)
        t.at("second order", led[0])
        t.at("linearised attitude control", led[1])

    def p_comp_7(self, t):
        A0, e = R0, unit([0.2, 0.7, 0.4])
        assert np.allclose(A_ax(A0 @ e, 0.5) @ A0, A0 @ A_ax(e, 0.5))                # both forms give the same attitude
        rows = [[r"$\mathbf e_B \text{ (body components)}$", r"$A_{B'N} = A(\mathbf e_B,\varphi)\;A_{BN}$", "left"],
                [r"$\mathbf e_N \text{ (inertial components)}$", r"$A_{B'N} = A_{BN}\;A(\mathbf e_N,\varphi)$", "right"]]
        tab = Table(["Axis given in", "New attitude", "Factor on the"], rows, size=27, dy=1.05, width=13.2)
        tab.move_to([-6.6, 2.0, 0], aligned_edge=UP + LEFT)
        c = callout(MathTex(r"A_{BN}\,A(\mathbf e_N,\varphi)\,A_{BN}^T = A(A_{BN}\,\mathbf e_N,\varphi)", font_size=EQ, color=INK), CYAN,
                    head="Both forms are equivalent")(13.2).move_to([0, -2.2, 0])
        self.show([tab.head])
        t.at("a body axis", tab.r[0])
        t.at("known inertial components", tab.r[1])
        t.at("Mixing these", c)

    def p_comp_8(self, t):
        g = self.ledger((-5.8, 5.8, -2.8, 2.2), eq(r"A_{SN} = A_{SB}\,A_{BN}", size=56), callout("First rotation on the right", CYAN, 28),
                        callout("Adjacent subscripts match", OKAY, 28), callout("Order matters, except to first order in small angles", AMBER, 28), gap=0.42)
        self.show([])
        t.at("from right to left", g[0], g[1])
        t.at("adjacent subscripts", g[2])
        t.at("the order", g[3])

    # -- 7 Euler's theorem and the axis angle form --------------------------------------------------------------
    def p_euler_1(self, t):
        fig, R = self.split(0.46)
        v = View(28, 22).at((-3.9, -0.9), 2.2)
        A = A_ax([0.35, 0.55, 0.9], 65 * D)
        e = unit([0.35, 0.55, 0.9])
        n, b = self.axes_n(v, 1.05), self.axes_b(v, A, 1.05)
        ev = Vec3(v, lambda: 1.55 * e, AMBER, r"\mathbf e", size=EQ, sw=6, live=False)
        led = self.ledger(R, callout("Any rotation is equal to one rotation by an angle about a fixed axis.", CYAN, 28, head="Euler's theorem"),
                          eq(r"A = A(\mathbf e,\varphi)", size=50), Table(["", ""], [["Unit axis e", "2 parameters"], ["Angle φ", "1 parameter"]], size=27, dy=0.75, width=6.4), gap=0.55)
        self.show([n, b])
        t.at("Any rotation", led[0])
        t.at("a fixed axis", ev, turn_arrow(v, e, 0.3, 1.15, color=AMBER, sw=4), led[1])
        t.at("the unit vector", led[2].r[0], led[2].r[1])

    def p_euler_2(self, t):
        g = self.ledger((-5.8, 5.8, -3.0, 2.2), eq(r"A\,\mathbf e = 1\cdot\mathbf e", size=60, color=AMBER, cap="Eigenvalue one"),
                        eq(r"\det(\lambda I - A) = (\lambda - 1)\left[\lambda^2 + (1 - \operatorname{tr}A)\,\lambda + 1\right] = 0", cap="Characteristic equation of a rotation matrix"),
                        callout("The axis has the same components in both frames.", OKAY, 28), gap=0.6)
        self.show([])
        t.at("the eigenvalue one", g[1])
        t.at("The condition", g[0])
        t.at("the same components", g[2])

    def p_euler_3(self, t):
        fig, R = self.split(0.44)
        v = View(20, 24).at((-4.2, -2.1), 2.0)
        e, x, f = np.array([0, 0, 1.0]), np.array([0.31, 1.16, 1.35]), 110 * D
        par, per = (x @ e) * e, x - (x @ e) * e
        y = A_ax(e, f) @ x
        o = lambda a, b, c, w=5: arrow2(v.p(a), v.p(b), c, w)                                        # noqa: E731
        ax = Vec3(v, lambda: 2.15 * e, GREYN, r"\mathbf e", size=EQ, sw=SW, live=False)
        xv = VGroup(o([0, 0, 0], x, AMBER, 6), MathTex(r"\mathbf x", font_size=EQ, color=AMBER).next_to(v.p(x), RIGHT, buff=0.12))
        pv = VGroup(o([0, 0, 0], par, C3), MathTex(r"\mathbf x_\parallel", font_size=EQS, color=C3).next_to(v.p(0.5 * par), RIGHT, buff=0.12))
        qv = VGroup(o(par, par + per, C2), MathTex(r"\mathbf x_\perp", font_size=EQS, color=C2).next_to(v.p(par + 0.55 * per), UP, buff=0.1))
        cir = VMobject(color=FAINT, stroke_width=3).set_points_smoothly([v.p(par + np.linalg.norm(per) * np.array([np.cos(q), np.sin(q), 0])) for q in np.linspace(0, 2 * PI, 60)])
        yv = VGroup(o([0, 0, 0], y, CYAN, 6), MathTex(r"A\mathbf x", font_size=EQ, color=CYAN).next_to(v.p(y), UP, buff=0.12))
        led = self.ledger(R, eq(r"\mathbf x_\parallel = (\mathbf e\cdot\mathbf x)\,\mathbf e", color=C3, cap="Parallel to the axis"),
                          eq(r"\mathbf x_\perp = \mathbf x - \mathbf x_\parallel", color=C2, cap="Perpendicular to the axis"),
                          eq(r"A\,\mathbf x = \mathbf x_\parallel + \cos\varphi\;\mathbf x_\perp - \sin\varphi\;\mathbf e\times\mathbf x", cap="Rotated components"), gap=0.6)
        assert np.allclose(y, par + np.cos(f) * per - np.sin(f) * np.cross(e, x))
        self.show([ax])
        t.at("an arbitrary vector", xv)
        t.at("a part parallel", pv, led[0])
        t.at("a part perpendicular", qv, led[1], cir)
        t.at("the cosine of phi", yv, led[2])

    def p_euler_4(self, t):
        e = MathTex(r"A(\mathbf e,\varphi) =", r"\cos\varphi\, I", r"-\,\sin\varphi\,[\mathbf e\times]", r"+\,(1-\cos\varphi)\,\mathbf e\mathbf e^T", font_size=52, color=INK).move_to([0, 1.7, 0])
        sk = matrix([["0", "-e_3", "e_2"], ["e_3", "0", "-e_1"], ["-e_2", "e_1", "0"]], EQS, name=r"[\mathbf e\times]", dx=1.0, dy=0.65).move_to([-3.9, -1.2, 0])
        c = callout("Passive: minus sign. Active references: plus sign.", ERR, 27, head="Sign of the sine term")(6.7).move_to([3.35, -1.2, 0])
        self.show([])
        t.at("the matrix follows", e[0])
        t.at("the cosine of phi times", e[1])
        t.at("minus the sine", e[2], sk)
        t.at("plus one minus", e[3])
        t.at("The minus sign", c, e[2].animate.set_color(ERR))

    def p_euler_5(self, t):
        A = R1(25 * D) @ R3(60 * D)
        s = np.array([A[1, 2] - A[2, 1], A[2, 0] - A[0, 2], A[0, 1] - A[1, 0]]) / 2
        self.phi, e = np.degrees(np.arctan2(np.linalg.norm(s), (np.trace(A) - 1) / 2)), unit(s)
        assert round(self.phi, 1) == 64.5 and np.allclose(A @ e, e) and (np.abs(e) > 0.1).all()
        rows = [["Sequence", "60° about axis 3, 25° about axis 1", "85°"], ["Single rotation", f"about e = ({e[0]:.2f}, {e[1]:.2f}, {e[2]:.2f})", f"{self.phi:.1f}°"]]
        tab = Table(["Manoeuvre", "Definition", "Total angle"], rows, size=26, dy=0.85, width=13.2, colors={1: AMBER}).move_to([-6.6, 2.3, 0], aligned_edge=UP + LEFT)
        self.tab7 = tab
        v = View(28, 22)
        S = [VGroup(satellite(View(28, 22).at((x, -1.7), 0.95), lambda R=R: R, live=False), label(n, size=21).move_to([x, -3.05, 0]))
             for x, R, n in ((-4.8, np.eye(3), "Start"), (0.0, R3(60 * D), "after 60° about axis 3"), (4.8, A, "Target attitude"))]
        l1, l2 = link((-3.3, -1.7), (-1.5, -1.7), color=GREYN), link((1.5, -1.7), (3.3, -1.7), color=GREYN)
        self.show([tab.head, S[0]])
        t.at("sixty degrees about", l1, S[1])
        t.at("twenty-five degrees about", l2, S[2])
        t.at("Executed in sequence", tab.r[0])
        t.at("The equivalent single", tab.r[1])
        self.sats = [*S, l1, l2]

    def p_euler_6(self, t):
        self.phi = 64.55                                              # deg, from the slide before (asserted there)
        T1, T2 = 85 / 0.5, self.phi / 0.5
        assert round(T1) == 170 and round(T2) == 129
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 200), (0, 100), "Time, s", "Angle covered, deg  (rate 0.5 °/s)", [0, 50, 100, 150, 200], [0, 20, 40, 60, 80, 100])
        a, b = p.line([0, T1], [0, 85], GREYN, 5), p.line([0, T2], [0, self.phi], AMBER, 7)
        ta = VGroup(p.dots([T1], [85], GREYN, 0.08), p.tag("Sequence: 170 s", T1 - 10, 85, GREYN, LEFT, 0.25, 24))
        tb = VGroup(p.dots([T2], [self.phi], AMBER, 0.08), p.tag("Euler axis: 129 s", T2 + 4, self.phi - 8, AMBER, RIGHT, 0.0, 24))
        led = self.ledger((1.9, 6.75, -3, 2.4), label("Real slews also depend on", CYAN, 26, weight="BOLD"), bullet("Inertia of the spacecraft"),
                          bullet("Torque and momentum limits of the actuators"), bullet("Exclusion zones of sensors"), gap=0.5)
        self.show([p])
        t.at("one hundred and seventy", Create(a), ta)
        t.at("one hundred and twenty-nine", Create(b), tb)
        t.at("The inertia", led[0], led[1])
        t.at("the actuator limits", led[2])
        t.at("exclusion zones", led[3])

    def p_euler_7(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.0), eq(r"A \;\leftrightarrow\; (\mathbf e,\ \varphi)", size=60), callout("Geometric basis of the quaternion", CYAN, 28),
                        callout("Size of an attitude error = angle of the error rotation", AMBER, 28), gap=0.55)
        self.show([])
        t.at("one axis and one angle", g[0])
        t.at("the quaternion", g[1])
        t.at("the size of", g[2])

    # -- 8 attitude error and numerical accuracy -----------------------------------------------------------------
    def p_error_1(self, t):
        r = node("R", 1.7, 1.1, sub="commanded", at=(-4.6, 1.5), size=28)
        b = node("B", 1.7, 1.1, sub="actual", at=(4.6, 1.5), size=28)
        n = node("N", 1.7, 1.1, sub="inertial", at=(0, -0.7), size=28)
        l1, l2 = link(n, r, r"$A_{RN}$", GREYN, side=LEFT, size=26), link(n, b, r"$A_{BN}$", GREYN, side=RIGHT, size=26)
        l1.lab.shift([-0.35, -0.25, 0])
        l2.lab.shift([0.35, -0.25, 0])
        l3 = link(r, b, r"$A_{BR}$", AMBER, size=27)
        e = VGroup(MathTex(r"A_{BR} = A_{BN}\,A_{RN}^{T}", font_size=50, color=AMBER), MathTex(r"\text{perfect control: } A_{BR} = I", font_size=EQ, color=OKAY)
                   ).arrange(RIGHT, buff=1.2).move_to([0, -2.6, 0])
        self.show([n])
        t.at("the commanded frame", r, l1)
        t.at("the actual body frame", b, l2)
        t.at("The error matrix", l3, e[0])
        t.at("the control is perfect", e[1])

    def p_error_2(self, t):
        c = node("$A_{BR}$", 2.2, 1.1, at=(-5.3, 1.2), size=28)
        s = node("trace", 2.2, 1.1, at=(-1.7, 1.2), size=27)
        f = node("Exercise D1", 2.6, 1.1, AMBER, sub="function of φ", at=(1.9, 1.2), size=26)
        o = node("$\\varphi$", 1.6, 1.1, OKAY, at=(5.4, 1.2), size=30)
        g = self.ledger((-6.4, 6.4, -3.0, -0.4), bullet("The trace is independent of the axis", size=28), bullet("Derivation on paper from the axis angle form", AMBER, 28, AMBER),
                        bullet("Textbook evaluation: inverse cosine", size=28), gap=0.42)
        self.show([c])
        t.at("from the trace", link(c, s), s)
        t.at("the angle only", link(s, f), f, g[0])
        t.at("the paper exercise", g[1])
        t.at("the inverse cosine", link(f, o, "arccos", ERR), o, g[2])

    def p_error_3(self, t):
        p = Plot((-6.75, 0.7, -3.2, 2.7), (-3, 3), (0.99999, 1.0000005), "Angle, 10⁻³ rad", "cos φ", [-3, -2, -1, 0, 1, 2, 3], [], size=21)
        x = np.linspace(-3, 3, 121)
        c = p.line(x, np.cos(x * 1e-3), CYAN, 5)
        eps = float(np.arccos(1 - 2.0 ** -53))
        assert f"{eps:.1e}" == "1.5e-08"
        led = self.ledger((1.4, 6.75, -3, 2.5), eq(r"\cos\varphi \approx 1 - \tfrac12\varphi^2", cap="Near zero"),
                          eq(r"\varphi_\mathrm{min} = \arccos(1 - 2^{-53})", size=EQS, cap="Double precision"),
                          eq(r"\varphi_\mathrm{min} = 1.5\times 10^{-8}\ \mathrm{rad}", color=AMBER), gap=0.5)
        self.show([p])
        t.at("at small angles", Create(c))
        t.at("The cosine is flat", led[0], p.tag("change of 5 × 10⁻⁷ at 10⁻³ rad", -1.75, 0.9999935, INK, RIGHT, 0.1, 22))
        t.at("In double precision", led[1])
        t.at("one point five times", led[2])

    def p_error_4(self, t):
        e32 = float(np.arccos(1 - 2.0 ** -24))
        assert f"{e32:.1e}" == "3.5e-04" and round(e32 / AS) == 71
        a = np.linspace(0.5, 200, 1200)
        got = np.arccos(np.minimum(np.cos(a * AS).astype(np.float32), 1).astype(float)) / AS
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 200), (0, 200), "True error, arcsec", "Computed with arccos in single precision, arcsec", [0, 50, 100, 150, 200], [0, 50, 100, 150, 200])
        ideal, st = p.line([0, 200], [0, 200], GREYN, 3, dash=True), p.line(a, got, ERR, 5)
        req = VGroup(p.line([0, 200], [10, 10], OKAY, 4), p.tag("requirement: 10 arcsec", 105, 10, OKAY, UP, 0.1, 22))
        led = self.ledger((1.7, 6.75, -3, 2.5), eq(r"\varphi_\mathrm{min} = \arccos(1 - 2^{-24})", size=EQS, cap="Single precision"), eq(r"= 3.5\times 10^{-4}\ \mathrm{rad} = 71''", color=AMBER),
                          callout("The result is either 0 or a violation.", ERR), gap=0.55)
        self.show([p, ideal])
        t.at("the limit is much worse", led[0])
        t.at("three point five times", led[1], st)
        t.at("the requirement is", req)
        t.at("either zero or", led[2])

    def p_error_5(self, t):
        x = np.logspace(-10, np.log10(3.1), 160)
        acos = np.maximum(np.abs(np.arccos(np.cos(x)) - x) / x, 1e-17)
        at2 = np.maximum(np.abs(np.arctan2(np.sin(x), np.cos(x)) - x) / x, 1e-17)
        assert at2.max() < 1e-14 and acos.max() > 0.9
        p = Plot((-6.75, 1.0, -3.2, 2.7), (-10, 1), (-17, 1), "Angle, rad", "Relative error, double precision", [-10, -8, -6, -4, -2, 0], [-16, -12, -8, -4, 0], logx=True, logy=True)
        a, b = p.line(x, np.minimum(acos, 1), ERR, 4), p.line(x, at2, OKAY, 4)
        led = self.ledger((1.6, 6.75, -3, 2.5), eq(r"A_{BR} - A_{BR}^T = -2\sin\varphi\,[\mathbf e\times]", size=EQS, cap="Off diagonal differences"),
                          eq(r"\varphi = \operatorname{atan2}(\sin\varphi,\ \cos\varphi)", size=EQS, color=OKAY, cap="Two-argument arc tangent"),
                          callout("Full accuracy from 0° to 180°", OKAY), gap=0.6)
        self.show([p, a, p.tag("arccos", 1e-6, 1e-3, ERR, RIGHT, 0.3, 24)])
        t.at("The differences between", led[0])
        t.at("The two-argument", led[1], b, p.tag("atan2", 1e-9, 1e-15, OKAY, UP, 0.35, 24))
        t.at("the complete range", led[2])

    def p_error_6(self, t):
        x = np.linspace(0, 180, 181)
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 180), (0, 1.1), "Angle, deg", "sin φ  (size of the off diagonal differences)", [0, 45, 90, 135, 180], [0, 0.5, 1.0])
        c = p.line(x, np.sin(x * D), CYAN, 5)
        z = VGroup(p.dots([0], [0], AMBER, 0.1), p.tag("axis undefined", 4, 0.1, AMBER, RIGHT, 0.2, 23))
        o = VGroup(p.dots([180], [0], ERR, 0.1), p.tag("no information", 176, 0.1, ERR, LEFT, 0.2, 23))
        led = self.ledger((1.6, 6.75, -3, 2.5), callout("No rotation: return a defined default axis.", AMBER, head="At 0°"),
                          callout("Take the axis from another part of the matrix.", ERR, head="At 180°"), callout("Both cases are part of the implementation exercise.", CYAN), gap=0.45)
        self.show([p, c])
        t.at("At zero angle", z, led[0])
        t.at("the sine vanishes", o)
        t.at("the axis must be taken", led[1])
        t.at("The implementation exercise", led[2])

    def p_error_7(self, t):
        for deg, want in ((1, 31), (0.1, 0.31)):
            x = deg * D
            e = np.linalg.norm(A_ax([1, 2, -1], x) - (np.eye(3) - x * skew(unit([1, 2, -1]))), 2) / AS
            assert abs(e - want) < 0.5 * 10 ** (0 if deg == 1 else -2)
        m = matrix([["1", r"\varphi_3", r"-\varphi_2"], [r"-\varphi_3", "1", r"\varphi_1"], [r"\varphi_2", r"-\varphi_1", "1"]], EQ, dx=1.25, dy=0.8)
        k = MathTex(r"A_{BR} \approx I - [\boldsymbol\varphi\times] =", font_size=46, color=INK)
        g = VGroup(k, m).arrange(RIGHT, buff=0.25).move_to([-1.0, 1.2, 0])
        for i, j, c in ((1, 2, 0), (2, 1, 0), (2, 0, 1), (0, 2, 1), (0, 1, 2), (1, 0, 2)):
            m.g.e[i][j].set_color(AXES[c])
        cap = label("Errors about the three body axes", AMBER, 25).next_to(m, DOWN, buff=0.35)
        tab = Table(["Error angle", "Error of the approximation"], [["1°", "31 arcsec"], ["0.1°", "0.3 arcsec"]], size=26, dy=0.7, width=8.4)
        tab.move_to([-4.2, -1.4, 0], aligned_edge=UP + LEFT)
        self.show([])
        t.at("The error matrix is", g)
        t.at("The three components", cap)
        t.at("one degree", tab.head, tab.r[0])
        t.at("zero point one degrees", tab.r[1])

    def p_error_8(self, t):
        a = node("Attitude error φ", 3.6, 1.2, AMBER, sub="three components", at=(-4.4, 0.4), size=27)
        b = node("Attitude controller", 4.2, 1.2, sub="module 7", at=(3.9, 1.7), size=27)
        c = node("Kalman filter", 4.2, 1.2, sub="module 6", at=(3.9, -0.9), size=27)
        self.show([a])
        t.at("the attitude controller", link(a, b, via=[(0, 0.4), (0, 1.7)]), b)
        t.at("the Kalman filter", link(a, c, via=[(0, 0.4), (0, -0.9)]), c)

    # -- summary ---------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.sum = self.ledger((-6.75, 6.75, -3.1, 2.6), eq(r"\mathbf r_B = A_{BN}\,\mathbf r_N,\qquad [A_{BN}]_{ij} = \mathbf b_i\cdot\mathbf n_j,\qquad A_{NB} = A_{BN}^T", cap="Attitude matrix"),
                               eq(r"A_\mathrm{active} = A_\mathrm{passive}^T", cap="Convention: test with a known 90° rotation"),
                               eq(r"A_{SN} = A_{SB}\,A_{BN}", cap="Composition from right to left"),
                               eq(r"A(\mathbf e,\varphi) = \cos\varphi\, I - \sin\varphi\,[\mathbf e\times] + (1-\cos\varphi)\,\mathbf e\mathbf e^T", cap="Euler axis and angle"),
                               eq(r"\varphi = \operatorname{atan2}(\sin\varphi,\ \cos\varphi)", cap="Size of an attitude error"), gap=0.36)
        self.show([])
        t.at("The attitude matrix", self.sum[0])

    def p_recap_2(self, t):
        t.at("An active rotation", self.sum[1])

    def p_recap_3(self, t):
        t.at("Rotations are composed", self.sum[2])
        t.at("Every composed rotation", self.sum[3])
        t.at("computed from sine", self.sum[4])

    def p_recap_4(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.2), label("Work in the lesson", CYAN, 29, weight="BOLD"), bullet("Derivation D1 on paper: the trace of the attitude matrix", size=28),
                        bullet("Implementation of the seven functions of lesson 1", size=28), bullet("Automatic tests, including angles near 0° and 180°", size=28), gap=0.5)
        self.show([g[0]])
        t.at("implement these functions", g[2])
        t.at("automatic tests", g[3])
        t.at("Complete the derivation", g[1])

    def p_recap_5(self, t):
        g = self.ledger((-5.8, 5.8, -2.2, 1.8), label("Next lecture", CYAN, 27, weight="BOLD"), note("1.2  Euler angles and gimbal lock", size=38),
                        bullet("Three numbers that an operator can interpret", size=28), bullet("Singularities and their consequences on board", size=28), gap=0.5)
        self.show([g[0]])
        t.at("Euler angles", g[1])
        t.at("three numbers", g[2])
        t.at("the singularities", g[3])


def _drift(n=864000, parts=48):
    """Defect of orthogonality after repeated multiplication with a small rotation (one day, 10 updates per second)."""
    w, out = np.array([0.2, 0.5, -0.3]) * D, []                    # rad/s
    for kind in (np.float32, np.float64):
        A, dA, t, e = np.eye(3, dtype=kind), A_ax(w, np.linalg.norm(w) * 0.1).astype(kind), [], []
        for k in range(1, n + 1):
            A = dA @ A
            if k % (n // parts) == 0:
                B = A.astype(float)
                t.append(k / 36000)
                e.append(np.abs(B @ B.T - np.eye(3)).max())
        out += [np.array(t), np.array(e)]
    assert out[1][-1] > 0.02 and out[3].max() < 1e-10
    return out
