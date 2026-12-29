"""m02.L1 The inertia tensor: the pictures (script: L1_inertia.script.md)."""

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
W = r"\boldsymbol\omega"
H = r"\mathbf H"
RHO = r"\boldsymbol\rho"


def shift(m, r):
    r = np.array(r, float)
    return m * ((r @ r) * np.eye(3) - np.outer(r, r))


def composite(parts):
    """(centre of mass, inertia about it) of parts (mass, diagonal, position)."""
    M = sum(p[0] for p in parts)
    c = sum(p[0] * np.array(p[2], float) for p in parts) / M
    return c, sum(np.diag(p[1]) + shift(p[0], np.array(p[2]) - c) for p in parts)


BUS = (100, (40.0, 30.0, 35.0), (0, 0, 0))
PANEL_OUT = (20, (1.6, 0.2, 1.8), (0, 2.4, 0.6))
PANEL_IN = (20, (1.6, 1.8, 0.2), (0, 0.85, 0))                                       # folded: long side along axis 3
CM, INERTIA = composite([BUS, PANEL_OUT])
STOWED = composite([BUS, PANEL_IN])[1]
MOM, VEC = np.linalg.eigh(INERTIA)
assert np.allclose(CM, [0, 0.4, 0.1]) and np.allclose(INERTIA, [[143.6, 0, 0], [0, 36.2, -24], [0, -24, 132.8]])
assert round(STOWED.max()) == 54 and round(np.sqrt(STOWED.max() / INERTIA.max()), 2) == 0.61
assert np.allclose(MOM, [30.57, 138.43, 143.6], atol=0.006) and round(MOM[0] + MOM[1]) == 169
TILT = np.degrees(np.arctan2(VEC[2, 0], VEC[1, 0])) % 180
assert round(TILT, 1) == 13.2
TIPS = [(2.0, np.array([1, 0.5, 0])), (2.0, np.array([-1, -0.5, 0]))]                 # the boom with two masses
BOOM = sum(shift(m, r) for m, r in TIPS)
assert np.allclose(BOOM, [[1, -2, 0], [-2, 4, 0], [0, 0, 5]]) and round(np.degrees(np.arccos(BOOM[0, 0] / np.linalg.norm(BOOM[:, 0])))) == 63


def craft(c, k, folded=False, cm=False):
    """Side view of the satellite: axis 2 to the right, axis 3 up. c is the place of the bus centre, k the scale."""
    c = np.array([*c, 0.0])
    P = lambda y, z: c + k * np.array([y, z, 0])                                            # noqa: E731
    bus = Rectangle(width=1.64 * k, height=1.44 * k, stroke_color=DIM, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to(c)
    y, z = PANEL_IN[2][1:] if folded else PANEL_OUT[2][1:]
    pan = Rectangle(width=(0.07 if folded else 0.98) * k, height=(0.98 if folded else 0.07) * k, stroke_width=0, fill_color=C3, fill_opacity=1).move_to(P(y, z))
    g = VGroup(bus, pan)
    if not folded:
        g.add(Line(P(0.82, 0.6), P(1.91, 0.6), color=DIM, stroke_width=5))
    if cm:
        g.add(mark(P(*CM[1:])))
    g.P = P
    return g


def mark(p, color=AMBER, r=0.13):
    """The sign for a centre of mass."""
    return VGroup(Circle(radius=r, color=color, stroke_width=3), Line(LEFT * r * 1.5, RIGHT * r * 1.5, color=color, stroke_width=3),
                  Line(DOWN * r * 1.5, UP * r * 1.5, color=color, stroke_width=3)).move_to(p)


def axes23(p, s=0.75):
    p = np.array([*p, 0.0])
    return VGroup(arrow2(p, p + s * RIGHT, C2, 5), arrow2(p, p + s * UP, C3, 5), MathTex(r"\mathbf b_2", font_size=32, color=C2).next_to(p + s * RIGHT, RIGHT, buff=0.1),
                  MathTex(r"\mathbf b_3", font_size=32, color=C3).next_to(p + s * UP, UP, buff=0.1))


def mrows(M, d=1):
    return [[f"{x:.{d}f}".replace("-0.0", "0.0") for x in r] for r in M]


class Lecture(ProLecture):

    # -- introduction ---------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 2   Attitude dynamics   |   Lecture 1", CYAN, 25), para("The inertia tensor", 7.2, 46, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.7, 0], aligned_edge=LEFT)
        e = MathTex(H + " = I\\," + W, font_size=76, color=AMBER).move_to([CX0, 0.1, 0], aligned_edge=LEFT)
        rows = [bullet(s)(6.4) for s in ("Distribution of the mass", "Motion under the action of torques")]
        VGroup(*rows).arrange(DOWN, buff=0.26, aligned_edge=LEFT).move_to([CX0, -1.7, 0], aligned_edge=LEFT)
        sat = satellite(View(-30, 20).at((3.8, -0.2), 1.8), lambda: R3(0.5) @ R1(0.2), live=False)
        self.show([head, sat])
        t.at("relates the angular velocity", e)
        t.at("how the mass", rows[0])
        t.at("the motion under", rows[1])

    def p_open_2(self, t):
        c = node("Inertia tensor", 3.2, 1.1, AMBER, at=(-4.6, 0, 0), size=26)
        names = ("Equation of motion", "Rotational energy", "Controller gains", "Feedforward torque", "Gravity gradient torque")
        n = [node(s, 4.6, 0.8, at=(3.6, 2.05 - 1.05 * i, 0), size=25) for i, s in enumerate(names)]
        self.show([c])
        for s, x in zip(("The equation of motion", "the rotational energy", "The controller gains", "the feedforward torque", "the gravity gradient"), n):
            t.at(s, link(c, x), x)

    def p_open_3(self, t):
        a, b = craft((-5.2, 0.1), 1.1, folded=True), craft((-1.9, 0.1), 1.1)
        la = VGroup(label("Launch configuration", DIM, 23), MathTex(r"I_{\max} = 54\ \mathrm{kg\,m^2}", font_size=EQS, color=INK)).arrange(DOWN, buff=0.15).move_to([-5.0, -1.6, 0])
        lb = VGroup(label("Panel deployed", DIM, 23), MathTex(r"I_{\max} = 144\ \mathrm{kg\,m^2}", font_size=EQS, color=AMBER)).arrange(DOWN, buff=0.15).move_to([-0.9, -1.6, 0])
        led = self.ledger((3.0, 6.75, -3, 1.9), eq(r"\omega_n \propto \frac{1}{\sqrt I}", size=48, cap="Attitude loop, fixed gains"), callout("Natural frequency 39 % lower", ERR), gap=0.7)
        self.show([a, axes23((-6.5, 1.5), 0.6)])
        t.at("on a boom", b)
        t.at("fifty-four", la)
        t.at("one hundred and forty-four", lb)
        t.at("the natural frequency", *led)

    def p_open_4(self, t):
        L, R = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("From module 1", CYAN, 27, weight="BOLD"), bullet("Attitude matrix"), bullet("Cross product matrix"))
        b = self.ledger((R[0], R[1], -2.6, 1.9), label("Not covered", CYAN, 27, weight="BOLD"), bullet("Flexible appendages, moving liquids"), bullet("Equation of motion (lecture 2.2)"))
        self.show([a[0], a[1]])
        t.at("the cross product matrix", a[2])
        t.at("Flexible appendages", b[0], b[1])
        t.at("the equation of motion", b[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("We derive", "we state the data", "The parallel axis", "a composite spacecraft", "the change of frame", "the principal axes", "their numerical", "The last section"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        g = self.ledger((-5.8, 5.8, -2.7, 2.2), label("Objectives", CYAN, 28, weight="BOLD"), bullet("Compute the inertia tensor of a spacecraft from its components", size=28), bullet("Transform it between frames", size=28),
                        bullet("Determine a principal axis frame", size=28), bullet("Review mass property data", size=28), gap=0.5)
        self.show([g[0]])
        t.at("compute the inertia", g[1])
        t.at("transform it", g[2])
        t.at("determine a principal", g[3])
        t.at("review mass property", g[4])

    # -- 1 angular momentum -------------------------------------------------------------------------------------------
    def _body(self):
        c = np.array([-3.9, -0.5, 0])
        blob = Polygon(*[c + np.array([x, y, 0]) for x, y in ((-2.3, -1.4), (0.6, -1.8), (2.3, -0.7), (2.0, 1.2), (0.1, 1.9), (-1.9, 1.1))], color=DIM, stroke_width=3, fill_color=PANEL, fill_opacity=1).round_corners(0.35)
        p = c + np.array([1.2, 0.8, 0])
        el = Rectangle(width=0.24, height=0.24, color=AMBER, stroke_width=0, fill_color=AMBER, fill_opacity=1).move_to(p)
        r = VGroup(arrow2(c, p - 0.13 * unit(p - c), INK, 5), MathTex(RHO + "_i", font_size=EQS, color=INK).move_to(c + np.array([0.45, 0.75, 0])))
        v = VGroup(arrow2(p, p + np.array([-0.5, 0.7, 0]), OKAY, 5), MathTex(r"\mathbf v_i", font_size=EQS, color=OKAY).next_to(p + np.array([-0.5, 0.7, 0]), LEFT, buff=0.12))
        return blob, VGroup(el, MathTex("m_i", font_size=EQS, color=AMBER).next_to(el, RIGHT, buff=0.12)), r, v, VGroup(mark(c), label("centre of mass", AMBER, 22).next_to(c, DOWN, buff=0.28))

    def p_mom_1(self, t):
        blob, el, r, v, cm = self._body()
        led = self.ledger((0.0, 6.75, -3, 1.8), eq(H + r" = \sum_i " + RHO + r"_i \times m_i\,\mathbf v_i", size=52), note("Positions and velocities relative to the centre of mass"), gap=0.6)
        self.show([blob, cm])
        t.at("many mass elements", el)
        t.at("the sum over all", led[0], r, v)
        t.at("The positions are", led[1])

    def p_mom_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.6, 2.0), eq(r"\mathbf v_i = " + W + r" \times " + RHO + "_i", size=64, color=AMBER, cap="Rigid body, relative to the centre of mass"), callout("One vector describes the motion of all elements.", CYAN, 28), gap=0.8)
        self.show([])
        t.at("The velocity of each", g[0])
        t.at("by a single vector", g[1])

    def p_mom_3(self, t):
        g = self.ledger((-6.2, 6.4, -3.0, 2.3), eq(H + r" = \sum_i m_i\, " + RHO + r"_i \times (" + W + r" \times " + RHO + "_i)", size=48),
                        eq(H + r" = -\sum_i m_i\, [" + RHO + r"_i\times]\,[" + RHO + r"_i\times]\; " + W, size=48), eq(r"I = -\sum_i m_i\,[" + RHO + r"_i\times]^2", size=56, color=AMBER, cap="Inertia tensor"), gap=0.55)
        r, w = np.array([0.3, -0.7, 1.1]), np.array([0.2, 0.5, -0.4])
        K = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
        assert np.allclose(np.cross(r, np.cross(w, r)), -K @ K @ w) and np.allclose(-K @ K, shift(1, r))
        self.show([g[0]])
        t.at("omega can be taken", g[1])
        t.at("What remains", g[2])

    def p_mom_4(self, t):
        tab = Table(["", "Translation", "Rotation"], [["Momentum", r"$\mathbf p = m\,\mathbf v$", "$" + H + " = I\\," + W + "$"], ["Factor", "scalar", "3 × 3 matrix"], ["Directions", "always parallel", "in general different"]], size=29, dy=1.05, width=12.4, colors={}).move_to([-6.2, 1.8, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("The angular momentum is the inertia", tab.r[0][0], tab.r[0][2])
        t.at("For translation", tab.r[0][1])
        t.at("a scalar", tab.r[1][0], tab.r[1][1])
        t.at("always parallel", tab.r[2][0], tab.r[2][1])
        t.at("the factor is a matrix", tab.r[1][2])
        t.at("different directions", tab.r[2][2], *[x for x in tab.r[2][3:]])

    def _tips(self):
        c, k = np.array([-3.8, 0.0, 0]), 2.1
        P = lambda x, y: c + k * np.array([x, y, 0])                                                  # noqa: E731
        rod = Line(P(-1, -0.5), P(1, 0.5), color=DIM, stroke_width=6)
        m = [Circle(radius=0.2, stroke_width=0, fill_color=GREYN, fill_opacity=1).move_to(P(x, y)) for x, y in ((1, 0.5), (-1, -0.5))]
        lab = [label("2 kg", INK, 23).next_to(m[0], UP, buff=0.12), label("2 kg", INK, 23).next_to(m[1], DOWN, buff=0.12)]
        ax = VGroup(DashedLine(P(-1.35, 0), P(1.35, 0), color=C1, stroke_width=2), DashedLine(P(0, -1.2), P(0, 1.2), color=C2, stroke_width=2), MathTex(r"\mathbf b_1", font_size=32, color=C1).move_to(P(1.32, -0.13)), MathTex(r"\mathbf b_2", font_size=32, color=C2).move_to(P(0.13, 1.18)))
        return P, VGroup(ax, rod, *m, *lab)

    def p_mom_5(self, t):
        P, g = self._tips()
        w = VGroup(arrow2(P(0, 0), P(0.75, 0), AMBER, 7), MathTex(W, font_size=EQ, color=AMBER).move_to(P(0.6, -0.17)))
        dims = VGroup(DashedLine(P(1, 0.5), P(1, 0), color=DIM, stroke_width=2), label("0.5 m", DIM, 22).next_to(P(1, 0.25), RIGHT, buff=0.12), label("1 m", DIM, 22).next_to(P(0.98, 0), DOWN, buff=0.12))
        led = self.ledger((0.6, 6.75, -3, 2.2), label("Boom with two masses", CYAN, 27, weight="BOLD"), eq(RHO + r"_{1,2} = \pm(1,\ 0.5,\ 0)\ \mathrm m", size=EQ), eq(W + r" = (1,\ 0,\ 0)\ \mathrm{rad/s}", size=EQ, color=AMBER), gap=0.6)
        self.show([g, led[0]])
        t.at("one metre from the centre", dims, led[1])
        t.at("The structure rotates", w, led[2])
        self.tips = (P, w)

    def p_mom_6(self, t):
        P, g = self._tips()
        w = VGroup(arrow2(P(0, 0), P(0.75, 0), AMBER, 7), MathTex(W, font_size=EQ, color=AMBER).move_to(P(0.6, -0.17)))
        h = BOOM[:, 0] / np.linalg.norm(BOOM[:, 0]) * 1.05
        hv = VGroup(arrow2(P(0, 0), P(h[0], h[1]), OKAY, 7), MathTex(H, font_size=EQ, color=OKAY).next_to(P(h[0], h[1]), RIGHT, buff=0.12))
        out = VGroup(Circle(radius=0.2, color=INK, stroke_width=4), Dot(radius=0.06, color=INK)).move_to(P(1, 0.5))
        inn = VGroup(Circle(radius=0.2, color=INK, stroke_width=4), Line([-0.13, -0.13, 0], [0.13, 0.13, 0], color=INK, stroke_width=4), Line([-0.13, 0.13, 0], [0.13, -0.13, 0], color=INK, stroke_width=4)).move_to(P(-1, -0.5))
        arc = Arc(radius=0.95, start_angle=0, angle=-63.43 * D, arc_center=P(0, 0), color=INK, stroke_width=3)
        led = self.ledger((0.9, 6.75, -3, 2.2), note("Upper mass: towards the viewer"), note("Lower mass: away from the viewer"), eq(H + r" \perp \text{boom}", color=OKAY, size=46), eq(r"\angle(" + H + ",\\," + W + r") = 63^\circ", size=46, color=AMBER), gap=0.5)
        self.show([g, w, out, led[0]])
        t.at("the lower mass", inn, led[1])
        t.at("The total angular", hv, led[2])
        t.at("the angle between", arc, led[3])

    def p_mom_7(self, t):
        m = matrix(mrows(BOOM, 0), size=54, name="I", colors=[AMBER, C2, C3], by="col", dx=1.5, dy=0.95).move_to([-3.4, 0.1, 0])
        u = label("kg m²", DIM, 23).next_to(m, DOWN, buff=0.25)
        led = self.ledger((1.6, 6.75, -3, 2.2), callout("H for 1 rad/s about axis 1", AMBER, head="Column 1"), callout("H for 1 rad/s about axis 2", C2, head="Column 2"), callout("H for 1 rad/s about axis 3: parallel to ω", C3, head="Column 3"), gap=0.45)
        self.show([m, u])
        t.at("The first column", led[0])
        t.at("The second column", led[1])
        t.at("the third column", led[2])

    def p_mom_8(self, t):
        e = MathTex(H + " = I\\," + W, font_size=88, color=AMBER).move_to([0, 0.9, 0])
        c = callout("In general not parallel", CYAN, 28)(7.0).move_to([0, -1.2, 0])
        self.show([e])
        t.at("In general", c)

    # -- 2 elements and conventions ----------------------------------------------------------------------------------------
    def p_def_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"I = \sum_i m_i \left( \|" + RHO + r"_i\|^2\,\mathbf 1 - " + RHO + "_i\\," + RHO + r"_i^T \right)", size=56, color=AMBER, cap="Mass elements"),
                        eq(r"I = \int \left( \|" + RHO + r"\|^2\,\mathbf 1 - " + RHO + "\\," + RHO + r"^T \right) dm", size=52, cap="Continuous body"), gap=0.8)
        self.show([])
        t.at("For every mass element", g[0])
        t.at("For a continuous", g[1])

    def p_def_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"I_{11} = \sum_i m_i\left(\rho_2^2 + \rho_3^2\right)", size=50, color=AMBER), eq(r"I_{22} = \sum_i m_i\left(\rho_3^2 + \rho_1^2\right),\qquad I_{33} = \sum_i m_i\left(\rho_1^2 + \rho_2^2\right)", size=EQ),
                        callout("Mass times squared distance from the axis", CYAN, 28, head="Moments of inertia"), gap=0.6)
        self.show([])
        t.at("The first one", g[0], g[1])
        t.at("the squared distance", g[2])

    def p_def_3(self, t):
        m = matrix([["I_{11}", "I_{12}", "I_{13}"], ["I_{12}", "I_{22}", "I_{23}"], ["I_{13}", "I_{23}", "I_{33}"]], size=50, dx=1.4, dy=0.95).move_to([-4.0, 0.0, 0])
        for i in range(3):
            m.g.e[i][i].set_color(AMBER)
        led = self.ledger((0.2, 6.75, -3, 2.3), eq(r"I_{12} = -\sum_i m_i\,\rho_1\,\rho_2", size=50, cap="Products of two coordinates"), note("Zero for a symmetric distribution of the mass"), callout("Symmetric matrix: 6 independent elements", CYAN), gap=0.6)
        self.show([led[0], m])
        t.at("They vanish if", led[1])
        t.at("The tensor is symmetric", led[2])

    def _conv(self):
        return Table(["Statement", "Typical alternatives", "Effect of an error"], [["Reference point", "Centre of mass, separation plane", "All moments"], ["Frame", "Structure, AOCS, payload", "All elements"], ["Sign convention", "Elements, or their negatives", "Principal axes"], ["Unit", "kg m², kg mm²", "Factor 1,000,000"]],
                     size=27, dy=0.8, width=13.2).move_to([-6.6, 2.3, 0], aligned_edge=UP + LEFT)

    def p_def_4(self, t):
        ring = np.array([0, 0, -0.9])
        r = CM - ring
        I0 = INERTIA + shift(120, r)
        assert round(I0[1, 1]) == 156 and round(INERTIA[1, 1]) == 36
        self.conv = self._conv()
        c = callout("Moment about axis 2: 36 kg m² in the centre of mass, 156 kg m² one metre below", CYAN, 25)(13.2).move_to([0, -2.7, 0])
        assert np.isclose(r[2], 1.0)
        self.show([self.conv.head])
        t.at("The first is", self.conv.r[0])
        t.at("Attitude dynamics needs", c)

    def p_def_5(self, t):
        t.do(self.conv.r[1])

    def p_def_6(self, t):
        t.do(self.conv.r[2])

    def p_def_7(self, t):
        J = INERTIA.copy()
        J[1, 2] = J[2, 1] = -J[1, 2]
        w, V = np.linalg.eigh(J)
        off = np.degrees(np.arccos(abs(V[:, 0] @ VEC[:, 0])))
        assert np.allclose(w, MOM) and round(off) == 26
        a = matrix(mrows(INERTIA), size=40, name="I", dx=1.6, dy=0.75).move_to([-3.6, 1.2, 0])
        b = matrix(mrows(J), size=40, name="I'", dx=1.6, dy=0.75).move_to([3.4, 1.2, 0])
        for m, c in ((a, OKAY), (b, ERR)):
            for i, j in ((1, 2), (2, 1)):
                m.g.e[i][j].set_color(c)
        tab = Table(["", "Correct sign", "Wrong sign"], [["Principal moments, kg m²", "30.6,  138.4,  143.6", "30.6,  138.4,  143.6"], ["Direction of the minor axis", f"{TILT:.0f}°", f"−{TILT:.0f}°"]], size=26, dy=0.75, width=12.6, colors={1: AMBER}).move_to([-6.3, -0.7, 0], aligned_edge=UP + LEFT)
        assert np.isclose(np.degrees(np.arctan2(V[2, 0], V[1, 0])) % 180, 180 - TILT)
        self.show([a])
        t.at("a wrong sign", b)
        t.at("leaves the diagonal", tab.head, tab.r[0])
        t.at("Only the principal axes", tab.r[1])

    def p_def_8(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"1\ \mathrm{kg\,m^2} = 10^6\ \mathrm{kg\,mm^2}", size=60, color=AMBER), eq(r"I \approx \tfrac{1}{12}\,m\,(b^2 + c^2)", size=50, cap="Estimate for a homogeneous box"), gap=0.9)
        self.show([])
        t.at("An inertia in", g[0])
        t.at("An order of magnitude", g[1])

    def p_def_9(self, t):
        tab = self._conv()
        self.show([tab.head])
        t.at("its reference point", tab.r[0])
        t.at("its frame", tab.r[1])
        t.at("its sign convention", tab.r[2])
        t.at("its unit", tab.r[3])

    # -- 3 parallel axes ----------------------------------------------------------------------------------------------------------
    def p_shift_1(self, t):
        o, c = np.array([-6.0, -2.4, 0]), np.array([-2.8, 0.6, 0])
        body = RoundedRectangle(width=2.6, height=1.7, corner_radius=0.2, color=DIM, stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to(c).rotate(0.2)
        r = VGroup(arrow2(o, c, AMBER, 5), MathTex(r"\mathbf r", font_size=EQ, color=AMBER).move_to((o + c) / 2 + np.array([-0.3, 0.25, 0])))
        ax = [VGroup(arrow2(p, p + 0.9 * RIGHT, GREYN, 3), arrow2(p, p + 0.9 * UP, GREYN, 3)) for p in (o, c)]
        O = VGroup(Dot(o, 0.09, color=INK), MathTex("O", font_size=EQS, color=INK).next_to(o, LEFT, buff=0.15))                                    # noqa: E741
        self.fig = VGroup(body, ax[1], mark(c), label("centre of mass", DIM, 22).next_to(body, UP, buff=0.12))
        led = self.ledger((0.2, 6.75, -3, 2.2), eq(H + r"_O = " + H + r"_{cm} + \mathbf r \times m\,\dot{\mathbf r}", size=50), note("Rotation about its centre of mass"), note("Motion of the total mass", AMBER), gap=0.55)
        self.show([self.fig])
        t.at("The angular momentum about", O, ax[0], r, led[0])
        t.at("One is the angular", led[1])
        t.at("the other is", led[2])

    def p_shift_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"I_O = I_{cm} + m\left( \|\mathbf r\|^2\,\mathbf 1 - \mathbf r\,\mathbf r^T \right)", size=60, color=AMBER, cap="Parallel axis theorem"), bullet("r: vector between O and the centre of mass", size=28), bullet("Axes of both frames parallel", size=28), gap=0.7)
        self.show([])
        t.at("The inertia about a point", g[0])
        t.at("the vector r", g[1])
        t.at("The axes of both", g[2])

    def p_shift_3(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"m\left( \|\mathbf r\|^2\,\mathbf 1 - \mathbf r\,\mathbf r^T \right)", size=60, color=AMBER, cap="Inertia of one mass element m at r"), eq(r"\sum_i m_i\," + RHO + r"_i = 0", size=52, cap="Property used in the proof (exercise)"), gap=0.9)
        self.show([g[0]])
        t.at("the first moment of mass", g[1])

    def p_shift_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), callout(MathTex(r"I_{O,11} = I_{cm,11} + m\,d^2", font_size=EQ, color=INK), DIM, head="One axis"), callout(MathTex(r"I_{O,23} = I_{cm,23} - m\,r_2\,r_3", font_size=EQ, color=INK), AMBER, head="Matrix form, in addition"), callout("The scalar form alone loses the products of inertia.", ERR, 28), gap=0.55)
        self.show([])
        t.at("for one axis only", g[0])
        t.at("It also changes", g[1])
        t.at("An implementation with", g[2])

    def p_shift_5(self, t):
        s = craft((-5.2, -0.6), 1.7)
        P = s.P
        dim = VGroup(DashedLine(P(0, 0), P(2.4, 0), color=DIM, stroke_width=2), DashedLine(P(2.4, 0), P(2.4, 0.6), color=DIM, stroke_width=2), label("2.4 m", INK, 23).next_to(P(1.5, 0), DOWN, buff=0.12), label("0.6 m", INK, 23).next_to(P(2.4, 0.3), RIGHT, buff=0.12))
        led = self.ledger((1.4, 6.75, -3, 2.2), eq(r"m = 20\ \mathrm{kg}", size=EQ), eq(r"I_{11,cm} = 1.6\ \mathrm{kg\,m^2}", size=EQ), eq(r"\mathbf r = (0,\ 2.4,\ 0.6)\ \mathrm m", size=EQ, color=AMBER), gap=0.6)
        self.show([s, axes23((-6.4, 1.5), 0.6)])
        t.at("Its mass is", led[0])
        t.at("its own moment", led[1])
        t.at("In the deployed", led[2], dim)

    def p_shift_6(self, t):
        d2 = 2.4 ** 2 + 0.6 ** 2
        assert round(d2, 2) == 6.12 and round(20 * d2) == 122 and round(20 * d2 + 1.6) == 124 and round(1.6 / 124 * 100) == 1
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"d^2 = 2.4^2 + 0.6^2 = 6.12\ \mathrm{m^2}", size=48), eq(r"I_{11} = 1.6 + 20 \cdot 6.12 = 124\ \mathrm{kg\,m^2}", size=54, color=AMBER), callout("Own inertia 1 %, mounting position 99 %", CYAN, 28), gap=0.8)
        self.show([g[0]])
        t.at("Multiplied by the mass", g[1])
        t.at("The panel's own inertia", g[2])

    def p_shift_7(self, t):
        d = np.linspace(-2, 2, 200)
        p = Plot((-6.75, 0.6, -3.2, 2.7), (-2, 2), (0, 700), "Distance of the axis from the centre of mass, m", "Moment of inertia, kg m²", [-2, -1, 0, 1, 2], [0, 200, 400, 600])
        led = self.ledger((1.5, 6.75, -3, 2.3), eq(r"m\left(\|\mathbf r\|^2 - r_k^2\right) \ge 0", size=EQ, cap="Diagonal of the additional term"), callout("Minimum for the axis through the centre of mass", OKAY), callout("A smaller value about another point: error in the report", ERR), gap=0.6)
        self.show([led[0], p])
        t.at("the axis through the", Create(p.line(d, 143.6 + 120 * d ** 2, AMBER, 5)), p.dots([0], [143.6], OKAY, 0.1), led[1])
        t.at("If a report gives", led[2])

    def p_shift_8(self, t):
        a, b, c = node("Separation plane", 3.2, 1.1, at=(-5.0, 1.3, 0), size=25), node("Centre of mass", 3.2, 1.1, AMBER, at=(0, 1.3, 0), size=25), node("Payload", 3.2, 1.1, at=(5.0, 1.3, 0), size=25)
        l1, l2 = link(a, b, "$-$", ERR, size=34), link(b, c, "$+$", OKAY, size=34)
        x = CurvedArrow(a.get_bottom() + 0.1 * DOWN, c.get_bottom() + 0.1 * DOWN, angle=0.7, color=ERR, stroke_width=4)
        no = label("not permitted in one step", ERR, 25).move_to([0, -1.75, 0])
        self.show([b])
        t.at("To convert an inertia", a, c, x, no)
        t.at("First we subtract", l1)
        t.at("then we add", l2)

    def p_shift_9(self, t):
        e = MathTex(r"I_O = I_{cm} + m\left( \|\mathbf r\|^2\,\mathbf 1 - \mathbf r\,\mathbf r^T \right)", font_size=64, color=AMBER).move_to([0, 0.8, 0])
        c = callout("One of the two points is the centre of mass.", CYAN, 28)(10.0).move_to([0, -1.3, 0])
        self.show([e])
        t.at("One of the two", c)

    # -- 4 composite spacecraft ------------------------------------------------------------------------------------------------------
    def p_comp_1(self, t):
        tab = Table(["Component", "Mass", "Position", "Own inertia"], [["Structure", "$m_1$", r"$\mathbf r_1$", "$I_1$"], ["Electronics boxes", "$m_2$", r"$\mathbf r_2$", "$I_2$"], ["Reaction wheels", "$m_3$", r"$\mathbf r_3$", "$I_3$"], ["Sensors", "$m_4$", r"$\mathbf r_4$", "$I_4$"], ["Tanks", "$m_5$", r"$\mathbf r_5$", "$I_5$"]],
                    size=27, dy=0.78, width=12.4).move_to([-6.2, 2.1, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        for s, r in zip(("structure", "electronics boxes", "reaction wheels", "sensors", "tanks"), tab.r):
            t.at(s, r)

    def _parts(self, dy=0.0):
        s = craft((-5.2, -0.8), 1.7)
        return s, axes23((-6.4, 1.4), 0.6)

    def p_comp_2(self, t):
        s, ax = self._parts()
        led = self.ledger((1.3, 6.75, -3, 2.3), callout(MathTex(r"100\ \mathrm{kg},\ \ (40,\ 30,\ 35)", font_size=EQS, color=INK), DIM, head="Bus"), callout(MathTex(r"20\ \mathrm{kg},\ \ (1.6,\ 0.2,\ 1.8)", font_size=EQS, color=INK), C3, head="Panel"), note("Moments about the axes 1, 2 and 3 in kg m²", DIM, 24), gap=0.55)
        self.show([s, ax])
        t.at("which is called the bus", led[0])
        t.at("The panel has", led[1], led[2])

    def p_comp_3(self, t):
        s, ax = self._parts()
        P = s.P
        c = VGroup(mark(P(*CM[1:])), label("centre of mass", AMBER, 22).move_to(P(0.03, -0.28)))
        led = self.ledger((1.0, 6.75, -3, 2.3), label("Step 1: centre of mass", CYAN, 27, weight="BOLD"), eq(r"\mathbf r_{cm} = \frac{\sum_k m_k\,\mathbf r_k}{\sum_k m_k}", size=48), eq(r"\mathbf r_{cm} = \tfrac{20}{120}\,(0,\ 2.4,\ 0.6)", size=EQS), eq(r"= (0,\ 0.4,\ 0.1)\ \mathrm m", size=EQ, color=AMBER), gap=0.5)
        self.show([s, ax, led[0]])
        t.at("the mean of", led[1])
        t.at("one sixth of the total", led[2])
        t.at("The centre of mass therefore", c, led[3])

    def p_comp_4(self, t):
        s, ax = self._parts()
        P = s.P
        c = P(*CM[1:])
        a1 = arrow2(c, P(2.4, 0.57), C3, 5)
        a2 = arrow2(c, P(0, 0), ERR, 5)
        led = self.ledger((1.0, 6.75, -3, 2.3), label("Step 2: shift of the components", CYAN, 26, weight="BOLD"), callout(MathTex(r"\mathbf r_k - \mathbf r_{cm} = (0,\ 2,\ 0.5)\ \mathrm m", font_size=EQS, color=INK), C3, head="Panel"),
                          callout(MathTex(r"\mathbf r_k - \mathbf r_{cm} = (0,\ -0.4,\ -0.1)\ \mathrm m", font_size=EQS, color=INK), ERR, head="Bus, often forgotten"), gap=0.6)
        self.show([s, ax, mark(c), led[0]])
        t.at("The panel is now", a1, led[1])
        t.at("The bus is shifted", a2, led[2])

    def p_comp_5(self, t):
        v = [40, 100 * 0.17, 1.6, 20 * 4.25]
        assert np.allclose([v[1], v[3], sum(v)], [17, 85, 143.6]) and round((v[2] + v[3]) / sum(v) * 100) == 60
        tab = Table(["Step 3: sum for axis 1", "Own inertia", "Shift", "Sum, kg m²"], [["Bus, 100 kg", "40", "17", "57"], ["Panel, 20 kg", "1.6", "85", "86.6"], ["Satellite, 120 kg", "41.6", "102", "143.6"]], size=28, dy=0.95, width=12.4, colors={2: AMBER}).move_to([-6.2, 2.0, 0], aligned_edge=UP + LEFT)
        c = callout("Panel: 17 % of the mass, 60 % of the moment of inertia", CYAN, 28)(12.4).move_to([0, -2.4, 0])
        self.show([tab.head])
        t.at("forty from the bus", tab.r[0])
        t.at("one point six from the panel", tab.r[1])
        t.at("The total is", tab.r[2])
        t.at("sixty percent", c)

    def p_comp_6(self, t):
        m = matrix(mrows(INERTIA), size=50, name="I", dx=1.9, dy=0.95).move_to([-2.9, 0.4, 0])
        for i, j in ((1, 2), (2, 1)):
            m.g.e[i][j].set_color(AMBER)
        u = label("kg m²", DIM, 23).next_to(m, DOWN, buff=0.25)
        led = self.ledger((2.4, 6.75, -3, 2.3), eq(r"I_{23} = -\sum_k m_k\,d_2\,d_3", size=EQ), eq(r"-20 \cdot 2 \cdot 0.5 = -20", size=EQS, cap="Panel"), eq(r"-100 \cdot 0.4 \cdot 0.1 = -4", size=EQS, cap="Bus"), eq(r"I_{23} = -24", size=EQ, color=AMBER), gap=0.4)
        self.show([m, u])
        t.at("It results from", *led)

    def p_comp_7(self, t):
        T = INERTIA @ [0, 0.02 * D, 0] * 1e3
        assert np.allclose(T, [0, 12.6, -8.4], atol=0.05) and round(-T[2] / T[1], 2) == 0.66
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"\mathbf T = I\,\dot{" + W + r"}", size=54, cap="From rest"), eq(r"\dot{" + W + r"} = (0,\ 0.02,\ 0)\ ^\circ/\mathrm s^2", size=EQ), eq(r"\mathbf T = (0,\ 12.6,\ -8.4)\ \mathrm{mN\,m}", size=54, color=AMBER, cap="Required torque"), gap=0.6)
        self.show([g[0]])
        t.at("We want to accelerate", g[1])
        t.at("This requires a torque", g[2])

    def p_comp_8(self, t):
        a = np.linalg.solve(INERTIA, [0, 36.2 * 0.02, 0])
        assert a[2] > 0.003 and a[1] > 0.02
        p = Plot((-6.75, 1.2, -3.2, 2.7), (0, 60), (0, 1.5), "Time, s", "Body rate, deg/s", [0, 15, 30, 45, 60], [0, 0.5, 1, 1.5])
        x = np.array([0, 60])
        led = self.ledger((2.0, 6.75, -3, 2.3), eq(r"T = 12.6\ \mathrm{mN\,m}", size=EQ, cap="Torque about axis 2 only"), callout("Axis 2", C2), callout("Axis 3: not commanded", C3), callout("Torque capacity for both components", AMBER), gap=0.5)
        self.show([led[0], p])
        t.at("The satellite then", Create(p.line(x, a[1] * x, C2, 5)), Create(p.line(x, a[2] * x, C3, 5)), led[1], led[2])
        t.at("The torque capacity", led[3])

    def p_comp_9(self, t):
        x = np.linspace(54, 144, 100)
        p = Plot((-6.75, 1.2, -3.2, 2.7), (40, 160), (0, 1.2), "Moment of inertia, kg m²", "Relative natural frequency", [40, 70, 100, 130, 160], [0, 0.25, 0.5, 0.75, 1])
        led = self.ledger((2.0, 6.75, -3, 2.3), eq(r"\omega_n = \sqrt{k / I}", size=48, cap="Attitude loop with gain k"), callout("61 % after deployment", ERR, head="Fixed gains"), callout("Gain update with the configuration", OKAY), gap=0.6)
        self.show([p, p.dots([STOWED.max()], [1], INK, 0.1), p.tag("folded", 54, 1, INK, RIGHT, 0.2, 22)])
        t.at("The natural frequency", Create(p.line(x, np.sqrt(STOWED.max() / x), AMBER, 5)), led[0])
        t.at("It falls to", p.dots([143.6], [np.sqrt(STOWED.max() / 143.6)], ERR, 0.1), led[1])
        t.at("the gains should", led[2])

    def p_comp_10(self, t):
        g = self.ledger((-5.8, 5.8, -2.8, 2.0), bullet("Common axes", size=29), bullet("Common centre of mass", size=29), bullet("Shift of every component", size=29), bullet("Sum", size=29), callout("For every configuration of the mission", CYAN, 28), gap=0.45)
        self.show([g[0]])
        t.at("compute the common", g[1])
        t.at("shift every", g[2])
        t.at("and add", g[3])
        t.at("Repeat this", g[4])

    # -- 5 change of frame --------------------------------------------------------------------------------------------------------------
    def p_frame_1(self, t):
        g = self.ledger((-6.0, 6.2, -3.0, 1.7), eq(r"\mathbf v_B = A_{BN}\,\mathbf v_N", size=54, cap="Vector: one factor"), eq(r"I_B = A_{BN}\,I_N\,A_{BN}^T", size=60, color=AMBER, cap="Tensor: two factors"), gap=0.9)
        self.show([label("Components in their own frames", CYAN, 27, weight="BOLD").move_to([-5.95, 2.4, 0], aligned_edge=LEFT)])
        t.at("The transformation of a vector", g[0])
        t.at("the transformation of a tensor", g[1])

    def p_frame_2(self, t):
        self.g = self.ledger((-6.0, 6.2, -3.0, 2.3), eq(H + r"_N = I_N\," + W + r"_N", size=46), eq(H + r"_B = A_{BN}\," + H + r"_N,\qquad " + W + r"_N = A_{BN}^T\," + W + r"_B", size=46), eq(H + r"_B = A_{BN}\,I_N\,A_{BN}^T\," + W + r"_B", size=50), eq(r"I_B = A_{BN}\,I_N\,A_{BN}^T", size=60, color=AMBER), gap=0.6)
        self.show([])
        t.at("In frame N", self.g[0])
        t.at("We express H", self.g[1])

    def p_frame_3(self, t):
        t.at("The matrix between", self.g[2])
        t.at("It is the attitude", self.g[3])

    def p_frame_4(self, t):
        A = R1(30 * D)
        B = A @ np.diag([10.0, 20, 30]) @ A.T
        assert np.allclose(np.diag(B), [10, 22.5, 27.5]) and round(abs(B[1, 2]), 1) == 4.3 and B[1, 2] > 0
        a = matrix([["10", "0", "0"], ["0", "20", "0"], ["0", "0", "30"]], size=46, name="I_N", dx=1.4, dy=0.85).move_to([-3.6, 0.9, 0])
        b = matrix([["10", "0", "0"], ["0", "22.5", "4.3"], ["0", "4.3", "27.5"]], size=46, name="I_B", dx=1.6, dy=0.85).move_to([3.2, 0.9, 0])
        for i, j in ((1, 1), (1, 2), (2, 1), (2, 2)):
            b.g.e[i][j].set_color(AMBER)
        c = callout("Rotation by 30° about axis 1. The body is unchanged.", CYAN, 27)(12.4).move_to([0, -2.0, 0])
        self.show([a])
        t.at("a frame that is rotated", c)
        t.at("The first moment", b)

    def p_frame_5(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.3), eq(r"\operatorname{tr} I_B = \operatorname{tr} I_N:\qquad 10 + 22.5 + 27.5 = 60", size=EQ, cap="Trace"), eq(r"\lambda(I_B) = \lambda(I_N) = \{10,\ 20,\ 30\}", size=EQ, cap="Eigenvalues"), eq(r"I_B = I_B^T", size=EQ, cap="Symmetry"), gap=0.7)
        self.show([])
        t.at("The trace", g[0])
        t.at("The eigenvalues", g[1])
        t.at("The third test", g[2])

    def p_frame_6(self, t):
        X = R1(30 * D) @ np.diag([10.0, 20, 30])
        assert np.allclose([X[1, 2], X[2, 1]], [15, -10])
        m = matrix(mrows(X), size=46, name=r"A_{BN}\,I_N", dx=1.7, dy=0.85).move_to([-2.7, 0.6, 0])
        for i, j in ((1, 2), (2, 1)):
            m.g.e[i][j].set_color(ERR)
        led = self.ledger((2.6, 6.75, -3, 2.3), callout("Second factor missing: not symmetric", ERR), callout("A and its transpose exchanged: symmetric, but wrong", ERR), note("Comparison with a known case"), gap=0.6)
        self.show([led[0], m])
        t.at("It doesn't detect", led[1])
        t.at("a comparison with", led[2])

    def p_frame_7(self, t):
        e = MathTex(r"I_B = A_{BN}\,I_N\,A_{BN}^T", font_size=80, color=AMBER).move_to([0, 0.8, 0])
        c = callout("Symmetry, trace and eigenvalues are preserved.", CYAN, 28)(10.4).move_to([0, -1.3, 0])
        self.show([e])
        t.at("Symmetry, trace", c)

    # -- 6 principal axes ------------------------------------------------------------------------------------------------------------------
    def p_axes_1(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), eq(r"I_P = \operatorname{diag}(I_1,\ I_2,\ I_3)", size=50, cap="Required form"), eq(H + r" \parallel " + W, size=50, cap="Condition"), eq(r"I\,\mathbf e = \lambda\,\mathbf e", size=66, color=AMBER, cap="Eigenvalue problem"), gap=0.6)
        self.show([])
        t.at("a frame exists", g[0])
        t.at("We look for", g[1])
        t.at("The inertia tensor times", g[2])

    def p_axes_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.9, 2.3), callout("Three real eigenvalues, three orthogonal eigenvectors", CYAN, 28, head="Real and symmetric matrix"), bullet("Eigenvectors: principal axes", size=29), bullet("Eigenvalues: principal moments of inertia", size=29), bullet("Valid for every rigid body", size=29), gap=0.55)
        self.show([])
        t.at("Linear algebra", g[0])
        t.at("The eigenvectors are", g[1])
        t.at("the eigenvalues are", g[2])
        t.at("This holds", g[3])

    def _dirplot(self):
        a = np.linspace(0, 180, 361)
        h = INERTIA[1:, 1:] @ np.array([np.cos(a * D), np.sin(a * D)])
        b = np.degrees(np.unwrap(np.arctan2(h[1], h[0])))
        assert round(b[0]) == -34
        p = Plot((-6.75, 0.6, -3.2, 2.7), (0, 180), (-45, 180), "Direction of ω in the plane 2-3, deg", "Direction of H, deg", [0, 45, 90, 135, 180], [-45, 0, 45, 90, 135, 180])
        return p, p.line(a, b, OKAY, 5), VGroup(p.line([0, 180], [0, 180], FAINT, 3, dash=True), p.tag("parallel", 150, 165, DIM, LEFT, 0.1, 21))

    def p_axes_3(self, t):
        p, cu, eqd = self._dirplot()
        led = self.ledger((1.5, 6.75, -3, 2.3), eq(H + r" = I\," + W, size=46), callout("ω along axis 2: H at −34°", OKAY), gap=0.7)
        self.show([p, led[0]])
        t.at("The plot shows", Create(cu), eqd)
        t.at("If omega points", p.dots([0], [-33.5], INK, 0.1), led[1])
        self.pl = (p, led)

    def p_axes_4(self, t):
        p, led = self.pl
        x = np.array([TILT, TILT + 90])
        g = self.ledger((1.5, 6.75, -3, 0.1), eq(r"13.2^\circ:\quad I_1 = 30.6", size=EQS, color=AMBER), eq(r"103.2^\circ:\quad I_2 = 138", size=EQS, color=AMBER), eq(r"\text{axis 1:}\quad I_3 = 144\ \mathrm{kg\,m^2}", size=EQS, color=AMBER), gap=0.45)
        t.at("The two directions agree", p.dots(x, x, AMBER, 0.11))
        t.at("The principal moments", g[0], g[1])
        t.at("The third principal", g[2])

    def p_axes_5(self, t):
        A = VEC.T
        assert np.allclose(A @ INERTIA @ A.T, np.diag(MOM))
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"I_P = A_{PB}\,I_B\,A_{PB}^T = \operatorname{diag}(I_1,\ I_2,\ I_3)", size=52, color=AMBER, cap="Principal axis frame P"), eq(r"A_{PB} = \begin{bmatrix} \rule{0pt}{2.9ex}\mathbf e_1^T\\[5pt] \mathbf e_2^T\\[5pt] \mathbf e_3^T\rule[-1.4ex]{0pt}{0pt} \end{bmatrix}", size=50, cap="Principal axes as rows"), note("Rows of an attitude matrix: axes of the target frame", DIM, 25), gap=0.55)
        self.show([g[0]])
        t.at("The attitude matrix", g[1])
        t.at("the rows of an attitude", g[2])

    def p_axes_6(self, t):
        s = craft((-4.9, -0.5), 1.6, cm=True)
        P = s.P
        c = P(*CM[1:])
        u = np.array([np.cos(TILT * D), np.sin(TILT * D), 0])
        n = np.array([-u[1], u[0], 0])
        a1 = VGroup(Line(c - 1.6 * u, c, color=C1, stroke_width=4), arrow2(c, c + 3.9 * u, C1, 5))
        a2 = VGroup(Line(c - 1.6 * n, c, color=C2, stroke_width=4), arrow2(c, c + 2.1 * n, C2, 5))
        led = self.ledger((1.5, 6.75, -3, 2.3), eq(r"I_1 \le I_2 \le I_3", size=50), callout("30.6, near the boom", C1, head="Minor axis"), callout("138, in the plane", C2, head="Intermediate axis"), callout("144, out of the plane", C3, head="Major axis"), gap=0.4)
        self.show([s, led[0]])
        t.at("The axis with the smallest", a1, led[1])
        t.at("the axis with the largest", led[3])
        t.at("between them", a2, led[2])

    def p_axes_7(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), callout("Steady without torque", OKAY, 28, head="Rotation about a principal axis"), callout("The pointing axis moves around a cone at the spin rate.", ERR, 28, head="Principal axis and pointing axis not aligned"), note("Balance masses on the ground", INK, 28), gap=0.6)
        self.show([])
        t.at("A rotation about", g[0])
        t.at("If this principal axis", g[1])
        t.at("Spinning spacecraft are", g[2])

    def p_axes_8(self, t):
        tab = Table(["", "Body frame", "Principal frame"], [["Inertia", "full matrix", "diagonal matrix"], ["Sensors, actuators", "as in the drawings", "to be transformed"], ["Use", "simulation, flight software", "analysis"]], size=28, dy=1.0, width=12.6).move_to([-6.3, 1.9, 0], aligned_edge=UP + LEFT)
        self.show([tab.head, tab.r[0]])
        t.at("The principal frame is", tab.r[2])
        t.at("the sensor and actuator", tab.r[1])

    def p_axes_9(self, t):
        e = MathTex(r"I\,\mathbf e_k = I_k\,\mathbf e_k,\qquad k = 1, 2, 3", font_size=70, color=AMBER).move_to([0, 0.8, 0])
        c = callout("Three orthogonal axes", CYAN, 28)(7.0).move_to([0, -1.3, 0])
        self.show([e])
        t.at("three orthogonal", c)

    # -- 7 numerical computation ----------------------------------------------------------------------------------------------------------------
    def p_num_1(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.1), callout(MathTex(r"I\,V = V\,\operatorname{diag}(\lambda_1,\ \lambda_2,\ \lambda_3)", font_size=EQ, color=INK), CYAN, head="Library function for symmetric matrices"), bullet("Arrangement of the vectors", size=28), bullet("Sign of the vectors", size=28), bullet("Equal moments", size=28), gap=0.5)
        self.show([g[0]])
        t.at("three properties", *g[1:])

    def p_num_2(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"V = \begin{bmatrix} \mathbf e_1 & \mathbf e_2 & \mathbf e_3 \end{bmatrix} = A_{BP}", size=54, cap="Result of the function: axes as columns"), eq(r"A_{PB} = V^T", size=64, color=AMBER, cap="Attitude matrix: axes as rows"), gap=0.9)
        self.show([])
        t.at("The function returns", g[0])
        t.at("The attitude matrix", g[1])

    def p_num_3(self, t):
        assert np.isclose(np.linalg.det(VEC), -1)
        m = matrix(mrows(VEC, 3), size=44, name="V", dx=1.9, dy=0.85).move_to([-3.3, 0.5, 0])
        led = self.ledger((1.5, 6.75, -3, 2.3), eq(r"I\,(-\mathbf e) = \lambda\,(-\mathbf e)", size=EQ, cap="Sign not determined"), eq(r"\det V = -1", size=52, color=ERR, cap="Our satellite"), callout("Left-handed frame", ERR), gap=0.6)
        self.show([led[0]])
        t.at("The three vectors", led[2])
        t.at("For our satellite", m, led[1])

    def p_num_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\det A = +1", size=56, color=OKAY, cap="Rotation"), eq(r"\det A = -1", size=56, color=ERR, cap="Contains a reflection"), callout("Conversion to a quaternion: wrong attitude, often no error message", ERR, 28), gap=0.6)
        self.show([g[1]])
        t.at("isn't a rotation", g[0])
        t.at("A conversion to", g[2])

    def p_num_5(self, t):
        v = View(-35, 25).at((-3.8, -0.4), 1.7)
        z0, z1, n = -0.9, 0.9, 60
        ring = lambda z: [v.p(np.array([0.62 * np.cos(s), 0.62 * np.sin(s), z])) for s in np.linspace(0, 2 * np.pi, n + 1)]          # noqa: E731
        az = -35 * D
        side = np.array([-np.sin(az), np.cos(az), 0]) * 0.62
        cyl = VGroup(Polygon(*ring(z0), color=DIM, stroke_width=3, fill_color=PANEL, fill_opacity=1), Polygon(*[v.p(x) for x in (side + [0, 0, z0], side + [0, 0, z1], -side + [0, 0, z1], -side + [0, 0, z0])], stroke_width=0, fill_color=PANEL, fill_opacity=1),
                     Line(v.p(side + [0, 0, z0]), v.p(side + [0, 0, z1]), color=DIM, stroke_width=3), Line(v.p(-side + [0, 0, z0]), v.p(-side + [0, 0, z1]), color=DIM, stroke_width=3), Polygon(*ring(z1), color=DIM, stroke_width=3, fill_color="#1b2a41", fill_opacity=1))
        ax = Vec3(v, lambda: np.array([0, 0, 1.6]), C3, r"\mathbf e_3", size=EQS, sw=6, live=False)
        th = ValueTracker(0)
        cr = always_redraw(lambda: VGroup(*[arrow2(v.p(np.zeros(3)), v.p(1.35 * np.array([np.cos(th.get_value() + a), np.sin(th.get_value() + a), 0])), c, 5) for a, c in ((0, C1), (np.pi / 2, C2))]))
        led = self.ledger((0.8, 6.75, -3, 2.3), callout("Principal axis", C3, head="Symmetry axis"), eq(r"I_1 = I_2", size=50, cap="Moments across it"), callout("Every orthogonal pair in this plane is valid.", AMBER), gap=0.6)
        self.show([cyl])
        t.at("the symmetry axis", ax, led[0])
        t.at("The two moments", led[1])
        self.add(cr)
        t.at("every pair of", th.animate.set_value(1.2), led[2], rt=3)
        cr.clear_updaters()

    def p_num_6(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"\sin\angle(\mathbf e,\ \mathbf e') \ \lesssim\ \frac{\|\Delta I\|}{\text{difference of the moments}}", size=50, color=AMBER, cap="Order of magnitude of the bound"), callout("Small difference: sensitive to errors in the mass data", ERR, 28), gap=0.9)
        self.show([])
        t.at("The rotation of the eigenvectors", g[0])
        t.at("If the difference", g[1])

    def p_num_7(self, t):
        def turn(a, b, c, d):
            f = lambda x: 0.5 * np.degrees(np.arctan2(2 * x, a - b))                                               # noqa: E731
            return abs((f(c + d) - f(c) + 90) % 180 - 90)
        x = np.linspace(0, 0.5, 100)
        near, far = turn(100, 101, 0, x), turn(36.2, 132.8, -24, x)
        assert np.isclose(near[-1], 22.5) and round(far[-1], 2) == 0.24
        p = Plot((-6.75, 1.0, -3.2, 2.7), (0, 0.5), (0, 25), "Error of the product of inertia, kg m²", "Rotation of the axes, deg", [0, 0.1, 0.2, 0.3, 0.4, 0.5], [0, 5, 10, 15, 20, 25])
        led = self.ledger((1.8, 6.75, -3, 2.3), callout("22.5°", ERR, head="Moments 100 and 101"), callout("0.24°", OKAY, head="Moments 36 and 133"), gap=0.7)
        self.show([p])
        t.at("If the first moment", Create(p.line(x, near, ERR, 5)), led[0])
        t.at("In our satellite", Create(p.line(x, far, OKAY, 5)), led[1])

    def p_num_8(self, t):
        g = self.ledger((-5.8, 5.8, -2.6, 2.0), label("Checks", CYAN, 28, weight="BOLD"), bullet("Axes as rows or as columns", size=29), bullet("Determinant plus one", size=29), bullet("Moments clearly different", size=29), gap=0.55)
        self.show([g[0]])
        t.at("the arrangement", g[1])
        t.at("the determinant", g[2])
        t.at("the separation", g[3])

    # -- 8 validity -------------------------------------------------------------------------------------------------------------------------------
    def p_valid_1(self, t):
        n = [node(s, 2.9, 1.0, c, at=(x, 1.4, 0), size=24) for s, x, c in (("Design model", -5.2, FAINT), ("Mass property report", -0.9, FAINT), ("Check", 2.4, AMBER), ("AOCS", 5.3, FAINT))]
        n[2] = node("Check", 1.7, 1.0, AMBER, at=(2.5, 1.4, 0), size=24)
        n[3] = node("AOCS", 1.9, 1.0, at=(5.5, 1.4, 0), size=24)
        rows = self.ledger((-6.6, 6.2, -3.0, 0.2), bullet("Symmetry", size=28), bullet("Positive principal moments", size=28), bullet("Third condition: from the definition", AMBER, 28, AMBER), gap=0.4)
        self.show([n[0], link(n[0], n[1]), n[1], link(n[1], n[3]), n[3]])
        t.at("A plausibility check", n[2])
        t.at("Symmetry and positive", rows[0], rows[1])
        t.at("A third condition", rows[2])

    def p_valid_2(self, t):
        self.g = self.ledger((-6.2, 6.4, -3.0, 2.4), eq(r"I_1 = \sum m\,(\rho_2^2 + \rho_3^2),\qquad I_2 = \sum m\,(\rho_3^2 + \rho_1^2)", size=EQ), eq(r"I_3 = \sum m\,(\rho_1^2 + \rho_2^2)", size=EQ), eq(r"I_1 + I_2 - I_3 = 2\sum m\,\rho_3^2 \ \ge\ 0", size=52, color=AMBER), eq(r"I_3 \le I_1 + I_2", size=56, color=AMBER, cap="Triangle inequality"), gap=0.5)
        self.show([])
        t.at("Moment one contains", self.g[0])
        t.at("moment three contains", self.g[1])

    def p_valid_3(self, t):
        t.do(self.g[2])
        t.at("Moment three is therefore", self.g[3])

    def p_valid_4(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"(I_1,\ I_2,\ I_3) = (2,\ 3,\ 6)\ \mathrm{kg\,m^2}", size=50, cap="Report"), eq(r"2 + 3 = 5 < 6", size=60, color=ERR), callout("Not a rigid body. Check unit, transcription and reference.", ERR, 28), gap=0.7)
        self.show([])
        t.at("two, three and six", g[0])
        t.at("two plus three", g[1])
        t.at("No rigid body", g[2])

    def p_valid_5(self, t):
        g = self.ledger((-6.0, 6.2, -2.6, 2.0), eq(r"143.6 \le 30.6 + 138.4 = 169.0", size=56, color=OKAY, cap="Deployed satellite, kg m²"), callout("Test with the principal moments. The reason is a question of the lesson.", CYAN, 28), gap=0.9)
        self.show([])
        t.at("the largest moment", g[0])
        t.at("The lesson asks", g[1])

    def p_valid_6(self, t):
        g = self.ledger((-6.0, 6.2, -2.8, 2.2), eq(r"I_3 = I_1 + I_2 \iff \rho_3 = 0 \text{ for all mass}", size=48, color=AMBER, cap="Limit: all mass in one plane"), bullet("Large solar array: close to the limit", size=28), bullet("Compact satellite body: far from the limit", size=28), gap=0.7)
        self.show([])
        t.at("The two sides", g[0])
        t.at("A large deployed", g[1])
        t.at("but not for", g[2])

    def p_valid_7(self, t):
        x = np.linspace(-20, 20, 100)
        assert round((1 - 1 / np.sqrt(1.1)) * 100) == 5 and round((1 / np.sqrt(0.9) - 1) * 100) == 5
        p = Plot((-6.75, 1.0, -3.2, 2.7), (-20, 20), (-15, 15), "Error of the inertia, %", "Change of the natural frequency, %", [-20, -10, 0, 10, 20], [-15, -10, -5, 0, 5, 10, 15])
        led = self.ledger((1.8, 6.75, -3, 2.3), bullet("Measured or computed"), bullet("Changed by propellant use and deployment"), callout("Verify the controller for a range of inertias.", AMBER), gap=0.55)
        self.show([p])
        t.at("They can be measured", led[0])
        t.at("propellant consumption", led[1])
        t.at("A controller should", led[2])
        t.at("an error of ten", Create(p.line(x, (1 / np.sqrt(1 + x / 100) - 1) * 100, AMBER, 5)), p.dots([-10, 10], [5.41, -4.65], ERR, 0.09))

    def p_valid_8(self, t):
        g = self.ledger((-5.8, 5.8, -2.8, 2.0), bullet("Symmetry", size=29), bullet("Positive principal moments", size=29), bullet("Triangle inequality", size=29), callout("State the uncertainty and the mission phase.", CYAN, 28), gap=0.5)
        self.show([])
        t.at("for symmetry", g[0])
        t.at("positive principal", g[1])
        t.at("the triangle inequality", g[2])
        t.at("state its uncertainty", g[3])

    # -- summary -----------------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.sum = self.ledger((-6.75, 6.75, -3.2, 2.5), eq(H + r" = I\," + W + r",\qquad I = \sum_i m_i \left( \|" + RHO + r"_i\|^2\,\mathbf 1 - " + RHO + "_i\\," + RHO + r"_i^T \right)", size=36, cap="Definition"),
                               eq(r"I_O = I_{cm} + m\left( \|\mathbf r\|^2\,\mathbf 1 - \mathbf r\,\mathbf r^T \right),\qquad I_B = A_{BN}\,I_N\,A_{BN}^T", size=36, color=AMBER, cap="Shift and change of frame"),
                               eq(r"I\,\mathbf e_k = I_k\,\mathbf e_k,\qquad I_3 \le I_1 + I_2", size=36, cap="Principal axes and validity"), note("Reference point, frame, sign convention and unit belong to every inertia matrix.", INK, 25), gap=0.5)
        self.show([])
        t.at("The inertia tensor", self.sum[0])
        t.at("its elements depend", self.sum[3])

    def p_recap_2(self, t):
        t.do(self.sum[1])

    def p_recap_3(self, t):
        t.do(self.sum[2])

    def p_recap_4(self, t):
        g = self.ledger((-5.8, 6.2, -2.7, 2.2), label("Work in the lesson", CYAN, 29, weight="BOLD"), bullet("Shift, composition, transformation, principal axes", size=28), bullet("Automatic test with a cloud of point masses", size=28), bullet("Notebook: panel on a boom", size=28), bullet("Derivations D1 and D2: cylinder, two by two block", size=28), gap=0.5)
        self.show([g[0]])
        t.at("functions for shift", g[1])
        t.at("the automatic test", g[2])
        t.at("In the notebook", g[3])
        t.at("Two derivations", g[4])

    def p_recap_5(self, t):
        g = self.ledger((-5.8, 5.8, -2.3, 1.9), label("Next lecture", CYAN, 27, weight="BOLD"), note("2.2  Euler's equations", size=36), bullet("Torque and angular momentum in a rotating frame", size=28), bullet("Stability of a rotation about a principal axis", size=28), gap=0.55)
        self.show([g[0], g[1]])
        t.at("It relates", g[2])
        t.at("for which principal", g[3])
