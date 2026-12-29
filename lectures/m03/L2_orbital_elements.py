"""m03.L2 Classical orbital elements: the pictures (script: L2_orbital_elements.script.md)."""

from functools import lru_cache

from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
MU, RE = 3.986004418e14, 6378137.0
r_, v_, h_, e_, n_ = r"\mathbf r", r"\mathbf v", r"\mathbf h", r"\mathbf e", r"\mathbf n"
CN, CI, CW, CV = C3, C1, AMBER, C2                                        # colours of node, inclination, periapsis, anomaly
EX = (26560e3, 0.72, 63.4 * D, 40 * D, 270 * D, 100 * D)                  # communication orbit for high latitudes
LEO = RE + 550e3


def state(a, e, i, raan, argp, nu):
    """Position and velocity by the geometry of the orbit: axes from h, not from a product of matrices."""
    w = np.array([np.sin(i) * np.sin(raan), -np.sin(i) * np.cos(raan), np.cos(i)])
    n = np.array([np.cos(raan), np.sin(raan), 0.0])
    m = np.cross(w, n)
    p, u = a * (1 - e * e), argp + nu
    r = p / (1 + e * np.cos(nu))
    er, et = np.cos(u) * n + np.sin(u) * m, -np.sin(u) * n + np.cos(u) * m
    return r * er, np.sqrt(MU / p) * (e * np.sin(nu) * er + (1 + e * np.cos(nu)) * et)


def angle(a, b):
    return np.arccos(a @ b / np.linalg.norm(a) / np.linalg.norm(b))


@lru_cache(None)
def example():
    r, v = state(*EX)
    h = np.cross(r, v)
    n, e = np.array([-h[1], h[0], 0]), np.cross(v, h) / MU - r / np.linalg.norm(r)
    eps = v @ v / 2 - MU / np.linalg.norm(r)
    return r, v, h, n, e, eps


r0, v0, h0, n0, e0, EPS = example()
assert round(EPS / 1e6, 1) == -7.5 and round(-MU / 2 / EPS / 1e3) == 26560 and np.isclose(np.linalg.norm(e0), 0.72)
RAW = np.degrees([angle(h0, np.array([0, 0, 1.0])), angle(n0, np.array([1.0, 0, 0])), angle(n0, e0), angle(e0, r0)])
assert np.allclose(RAW, [63.4, 40, 90, 100])                              # what the arc cosine alone returns
WRONG = np.linalg.norm(state(*EX[:4], 90 * D, EX[5])[0] - r0) / 1e3
assert round(WRONG, -3) == 29000


@lru_cache(None)
def shift(e, dv=0.01):
    """Largest change of the argument of periapsis and of the argument of latitude for 1 cm/s in the plane, deg."""
    r, v = state(LEO, e, 97.6 * D, 30 * D, 40 * D, 130 * D)
    er, et = r / np.linalg.norm(r), v / np.linalg.norm(v)

    def two(v):
        h = np.cross(r, v)
        n, ev = np.array([-h[1], h[0], 0]), np.cross(v, h) / MU - er
        w = h / np.linalg.norm(h)
        at = lambda x: np.degrees(np.arctan2(np.cross(n, x) @ w, n @ x))                # noqa: E731
        return at(ev), at(r)
    a = two(v)
    out = [0.0, 0.0]
    for k in range(0, 360, 2):
        b = two(v + dv * (np.cos(k * D) * er + np.sin(k * D) * et))
        out = [max(o, abs((x - y + 180) % 360 - 180)) for o, x, y in zip(out, b, a)]
    return out


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _view(self, i=50, raan=50, argp=60, e=0.0, s=2.5, a=1.0, az=20, el=22, c=(-3.1, -0.55)):
        return OrbitView(View(az, el).at(c, s), a, e, i * D, raan * D, argp * D)

    def _base(self, o, axes=True, r=1.0):
        return [o.equator(r), *([o.axes(1.2 * r)] if axes else []), globe(o.v, 0.2), o.path(AMBER, 5, 0.2)]

    # -- introduction -------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 3   Orbital mechanics   |   Lecture 2", CYAN, 25), label("Classical orbital elements", INK, 42, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 2.0, 0], aligned_edge=LEFT)
        q = eq(r"\left(\mathbf r,\ \mathbf v\right)", size=54)(5).move_to([CX0, -0.6, 0], aligned_edge=LEFT)
        z = eq(r"\left(a,\ e,\ i,\ \Omega,\ \omega,\ \nu\right)", size=54, color=AMBER)(6).move_to([CX0, -1.9, 0], aligned_edge=LEFT)
        o = self._view(c=(3.9, -0.5), s=2.1)
        self.show([head, *self._base(o)])
        t.at("They are six numbers", z)
        t.at("a position and", q)

    def p_open_2(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.8, 2.0), label("Position and velocity", CYAN, 28, weight="BOLD"), bullet("Numerical integration"), bullet("Navigation receiver"), bullet("Orbit determination"), gap=0.5)
        b = self.ledger((R_[0], R_[1], -2.8, 2.0), label("Orbital elements", AMBER, 28, weight="BOLD"), bullet("Mission analysis"), bullet("Launch contract"), bullet("Operations plan"), gap=0.5)
        self.show([a[0], b[0]])
        t.at("The integrator, the", *a[1:])
        t.at("The mission analysis", *b[1:])

    def p_open_3(self, t):
        self.steps(t, (("", callout("One missing case distinction", CYAN, 29, head="Cause")), ("places a communication", callout("29 000 km", ERR, 32, head="Position error in the example")), ("The program doesn't", callout("No error message, the result is a valid orbit", AMBER, 29, head="Detection"))), gap=0.7)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Spherical Earth, no perturbations", CYAN, 29, head="Assumption: two-body motion")), ("The effect of", callout("Module 4", DIM, 29, head="Effect of perturbations on the elements")), ("The precise definition", callout("Lecture 3.4", DIM, 29, head="Inertial frame and reference epoch"))), gap=0.7)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        t.at("The first three", *rows[:3])
        t.at("The next two", *rows[3:5])
        t.at("Then we convert", rows[5])
        t.at("the singular cases", rows[6])
        t.at("the difference between", rows[7])

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("explain the six", bullet("Explain the six elements, convert in both directions", size=28)), ("avoid the typical", bullet("Avoid the typical errors of the conversion", size=28)), ("handle circular and", bullet("Handle circular and equatorial orbits", size=28)), ("decide when orbital", bullet("Decide when elements are not suitable", size=28))), self.KEY, 0.5)

    # -- 1 set ------------------------------------------------------------------------------------------------------
    def p_set_1(self, t):
        self.steps(t, (("", callout("Six independent quantities", AMBER, 30, head="State of a satellite")), ("The equation of motion", eq(r"3\ \text{dimensions} \times 2\text{nd order} = 6\ \text{constants of integration}", size=44)), ("Three components of", eq(r"\mathbf r = (x,\ y,\ z),\qquad \mathbf v = (v_x,\ v_y,\ v_z)", size=50, cap="One possible choice"))), gap=0.8)

    def p_set_2(self, t):
        f = lambda x, k: r"\begin{bmatrix}" + r"\\ ".join(fnum(y / 1e3, k) for y in x) + r"\end{bmatrix}"      # noqa: E731
        led = self.ledger((-6.0, -0.2, -2.9, 2.3), eq(r"\mathbf r_N = " + f(r0, 1) + r"\ \mathrm{km}", size=46), eq(r"\mathbf v_N = " + f(v0, 3) + r"\ \mathrm{km/s}", size=46), gap=0.8)
        q = self.ledger((0.8, 6.4, -2.9, 2.0), label("Not visible in the numbers", ERR, 27, weight="BOLD"), bullet("Shape of the orbit", size=28), bullet("Lowest altitude", size=28), bullet("Ground stations in view", size=28), gap=0.5)
        self.show([*led])
        t.at("nobody can see", q[0])
        t.at("whether the orbit", q[1])
        t.at("how low the satellite", q[2])
        t.at("whether it passes", q[3])

    def p_set_3(self, t):
        self.st = tab = Table(["Element", "Symbol", "Meaning", "Time dependence"], [["Semi-major axis", "$a$", "size", "constant"], ["Eccentricity", "$e$", "shape", "constant"], ["Inclination", "$i$", "orbital plane", "constant"], ["Right ascension of the node", r"$\Omega$", "orbital plane", "constant"], ["Argument of periapsis", r"$\omega$", "ellipse in the plane", "constant"], ["True anomaly", r"$\nu$", "satellite", "variable"]], size=24, dy=0.72, width=13.2, colors={5: AMBER}).move_to([-6.6, 2.4, 0], aligned_edge=UP + LEFT)
        part = lambda i: VGroup(*tab.r[i][:3], tab.r[i][-1])                               # noqa: E731
        self.show([VGroup(*tab.head[:3], tab.head[-1])])
        t.at("The semi-major axis a", part(0))
        t.at("the eccentricity e", part(1))
        t.at("The inclination and", part(2), part(3))
        t.at("The argument of periapsis", part(4))
        t.at("the true anomaly", part(5))

    def p_set_4(self, t):
        tab = self.st
        t.at("five of the six", tab.head[3], *[tab.r[i][3] for i in range(5)])
        t.at("only the true anomaly", tab.r[5][3])
        t.at("With perturbations the", callout("Slow variables: five elements.  Fast variable: position", CYAN, 27)(13.2).move_to([0, -2.85, 0]))

    def p_set_5(self, t):
        tab = Table(["Requirement of an Earth observation mission", "Element"], [["Image resolution", "$a,\\ e$"], ["Observed latitudes", "$i$"], ["Local time of the observation", r"$\Omega$"]], size=29, dy=1.0, width=11.8).move_to([-5.9, 1.9, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("The altitude and", tab.r[0])
        t.at("The inclination determines", tab.r[1])
        t.at("The right ascension", tab.r[2])

    def p_set_6(self, t):
        self.steps(t, (("", eq(r"(\mathbf r,\ \mathbf v)\ \Longleftrightarrow\ (a,\ e,\ i,\ \Omega,\ \omega,\ \nu)", size=60, color=AMBER)), ("The classical elements", callout("Size, shape, plane, orientation in the plane, position", CYAN, 28)), ("Without perturbations", callout("Only the true anomaly changes.", OKAY, 28, head="Two-body motion"))), self.KEY, 0.65)

    # -- 2 plane ----------------------------------------------------------------------------------------------------------
    def p_plane_1(self, t):
        o = self._view()
        led = self.ledger(self.TX, label("ECI frame", CYAN, 27, weight="BOLD"), callout("North Pole", GREYN, head="z axis"), callout("Vernal equinox", GREYN, head="x axis"), callout("No rotation with the Earth", OKAY), gap=0.5)
        ax = o.axes(1.2)
        self.show([globe(o.v, 0.2), led[0]])
        t.at("the equator", o.equator(), label("equator", GREYN, 22).move_to(o.v.p([1.0, 0.75, 0]) + np.array([0.45, -0.25, 0])))
        t.at("The z axis", ax[2], led[1])
        t.at("the x axis", ax[0], ax[1], led[2])
        t.at("The frame doesn't", led[3])

    def p_plane_2(self, t):
        self.o = o = self._view()
        self.show(self._base(o))
        self.pl = led = self.ledger(self.TX, eq(r"\cos i = \frac{h_z}{h}", size=54, color=C1, cap="Inclination"), callout("0° to 180°", C1, 30, head="Range"), callout("i < 90°: prograde", OKAY), callout("i > 90°: retrograde", ERR), gap=0.45)
        k = np.array([0, 0, 1.0])
        w = unit(o.W - (o.W @ k) * k)
        t.at("the angular momentum vector", o.arrow(0.95 * o.W, INK, h_, 40))
        t.at("It is equal to", o.arc(k, w, 0, o.i, 0.6, C1, "i", 40, out=-0.17))
        t.at("Its range is", led[1])
        t.at("Its cosine is", led[0])

    def p_plane_3(self, t):
        t.at("Below ninety degrees", self.pl[2])
        t.at("Above ninety degrees", self.pl[3])

    def p_plane_4(self, t):
        u = np.linspace(0, 360, 361)
        lat = lambda i: np.degrees(np.arcsin(np.sin(i * D) * np.sin(u * D)))                # noqa: E731
        assert lat(51.6).max() < 59.3 and np.isclose(lat(97.6).max(), 82.4)
        p = Plot(self.FIG, (0, 360), (-90, 90), "Angle from the ascending node, deg", "Latitude, deg", [0, 90, 180, 270, 360], [-90, -60, -30, 0, 30, 60, 90])
        led = self.ledger(self.TXT, eq(r"|\varphi| \le i \ \ \text{or}\ \ 180^\circ - i", size=EQ, color=C1, cap="Highest latitude"), callout("up to 51.6°", AMBER, 28, head="i = 51.6°"), callout("Stockholm, Oslo", ERR, head="No direct pass"), gap=0.65)
        self.show([p])
        t.at("The satellite never", Create(p.line(u, lat(51.6), AMBER, 5)), led[0])
        t.at("A satellite with", led[1])
        t.at("never passes directly", p.line([0, 360], [59.3, 59.3], ERR, 4, dash=True), p.tag("Stockholm 59.3°", 235, 59.3, ERR, UP, 0.12, 22), led[2])

    def p_plane_5(self, t):
        v = 2 * np.sqrt(MU / LEO) * np.sin(0.5 * D)
        assert round(v) == 132
        self.steps(t, (("", eq(r"\cos i = \cos\varphi\,\sin\beta \quad\Rightarrow\quad i \ge \varphi", size=54, color=C1, cap="Launch site latitude φ, launch azimuth β")), ("A smaller inclination", callout("Change of the orbital plane", ERR, 28, head="Inclination smaller than the latitude of the site")), ("In low orbit", callout("132 m/s for one degree", ERR, 31, head="Cost at 550 km"))), gap=0.65)

    def p_plane_6(self, t):
        self.o = o = self._view()
        self.nl = led = self.ledger(self.TX, callout("South to north", CN, head="Ascending node"), callout("North to south", DIM, head="Descending node"), eq(r"\mathbf n = \hat{\mathbf z} \times \mathbf h", size=48, color=CN, cap="Node vector"), eq(r"\cos\Omega = \frac{n_x}{n}", size=48, color=CN), gap=0.4)
        self.show(self._base(o))
        t.at("The orbital plane intersects", Line(o.v.p(-1.2 * o.N), o.v.p(1.2 * o.N), color=CN, stroke_width=4))
        t.at("at the ascending node", Dot(o.v.p(o.N), 0.12, color=CN), led[0])
        t.at("at the descending node", Dot(o.v.p(-o.N), 0.1, color=DIM), led[1])

    def p_plane_7(self, t):
        o = self.o
        t.at("The node vector n", o.arrow(1.0 * o.N, CN, n_, 40, off=(0.1, -0.2, 0)))
        t.at("It is the cross", self.nl[2])
        t.at("The angle from", o.arc(np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), 0, o.raan, 0.7, CN, r"\Omega", 40, out=0.55), self.nl[3])

    def p_plane_8(self, t):
        self.steps(t, (("", callout("Angle in inertial space, constant in the two-body problem", CN, 28, head="Right ascension of the ascending node")), ("The longitude of", callout("Changes with every revolution, because the Earth rotates", AMBER, 28, head="Geographic longitude of the equator crossing"))), gap=0.8)

    def p_plane_9(self, t):
        self.steps(t, (("", eq(r"\cos i = \frac{h_z}{h},\qquad \cos\Omega = \frac{n_x}{n}", size=62, color=AMBER, cap="Orbital plane")), ("Both follow from", callout("Direction of the angular momentum vector", CYAN, 29))), self.KEY, 0.9)

    # -- 3 in the plane -----------------------------------------------------------------------------------------------------------
    def _all(self, s=2.5, c=(-3.2, -0.5), e=0.3, nu=65):
        o = self._view(argp=55, e=e, s=s, c=c)
        o.nu = nu * D
        ex, ey = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
        o.raan_arc = o.arc(ex, ey, 0, o.raan, 0.7, CN, r"\Omega", 38, out=0.55)
        o.w_arc = o.arc(o.N, o.M, 0, o.argp, 0.45, CW, r"\omega", 38, out=0.14)
        o.nu_arc = o.arc(o.P, o.Q, 0, o.nu, 0.5, CV, r"\nu", 38, out=0.13)
        o.node = o.arrow(0.95 * o.N, CN, n_, 38, off=(0.1, -0.15, 0))
        o.ecc = o.arrow(o.pt(0), CW, e_, 38)
        o.sat = VGroup(o.arrow(o.pt(o.nu), CV, r_, 38), Dot(o.v.p(o.pt(o.nu)), 0.1, color=INK))
        return o

    def p_arg_1(self, t):
        self.o = o = self._all()
        self.al = led = self.ledger(self.TX, eq(r"\cos\omega = \frac{\mathbf n \cdot \mathbf e}{n\,e}", size=48, color=CW, cap="Argument of periapsis"), eq(r"\cos\nu = \frac{\mathbf e \cdot \mathbf r}{e\,r}", size=48, color=CV, cap="True anomaly"), eq(r"u = \omega + \nu", size=48, cap="Argument of latitude"), gap=0.55)
        self.show(self._base(o))
        t.at("The argument of periapsis", o.node, o.ecc)
        t.at("is measured from", o.w_arc)
        t.at("It is the angle", led[0])

    def _molniya(self):
        o = OrbitView(View(-50, 8).at((-3.5, -1.55), 1.0), 1.0, 0.72, 63.4 * D, 0.0, 270 * D)
        o.v.s = 2.45
        return o

    def p_arg_2(self, t):
        o = self._molniya()
        self.ml = led = self.ledger(self.TX, eq(r"a = 26\,560\ \mathrm{km},\quad e = 0.72", size=38), eq(r"i = 63.4^\circ,\quad \omega = 270^\circ", size=38), callout("Southernmost point", C2, head="Periapsis"), callout("39 000 km, visible from the north", AMBER, head="Highest point"), gap=0.5)
        self.mo = o
        self.show([o.equator(0.8), o.path(AMBER, 5, RE / 26560e3), globe(o.v, RE / 26560e3)])
        t.at("The semi-major axis is", led[0])
        t.at("the inclination is", led[1])
        t.at("the periapsis is at", Dot(o.v.p(o.pt(0)), 0.1, color=C2), led[2])

    def p_arg_3(self, t):
        ra = EX[0] * (1 + EX[1]) - RE
        assert 39e6 < ra < 40e6
        o = self.mo
        t.at("The highest point", Dot(o.v.p(o.pt(PI)), 0.1, color=AMBER), self.ml[3])
        M = np.radians(np.arange(0, 360, 15))
        E = M.copy()
        for _ in range(60):
            E = E - (E - 0.72 * np.sin(E) - M) / (1 - 0.72 * np.cos(E))
        nu = 2 * np.arctan2(np.sqrt(1.72) * np.sin(E / 2), np.sqrt(0.28) * np.cos(E / 2))
        t.at("The satellite moves slowly", *[Dot(o.v.p(o.pt(x)), 0.055, color=INK) for x in nu], label("Dots: equal time steps", DIM, 22).move_to([-5.0, -2.95, 0]))
        t.at("Russian communication satellites", label("Molniya orbit", AMBER, 24, weight="BOLD").move_to([-5.0, -2.5, 0]))

    def p_arg_4(self, t):
        self.o = o = self._all()
        self.show([*self._base(o), o.node, o.ecc, o.w_arc])
        self.al = led = self.ledger(self.TX, eq(r"\cos\omega = \frac{\mathbf n \cdot \mathbf e}{n\,e}", size=48, color=CW, cap="Argument of periapsis"), eq(r"\cos\nu = \frac{\mathbf e \cdot \mathbf r}{e\,r}", size=48, color=CV, cap="True anomaly"), eq(r"u = \omega + \nu", size=48, cap="Argument of latitude"), gap=0.55)
        self.add(led[0])
        t.at("the angle from the periapsis", o.sat, o.nu_arc)
        t.at("It was defined", led[1])

    def p_arg_5(self, t):
        o = self.o
        t.at("the argument of latitude", o.arc(o.N, o.M, 0, o.argp + o.nu, 0.85, INK, "u", 38, out=0.16), self.al[2])

    def p_arg_6(self, t):
        o = self._all()
        led = self.ledger(self.TX, callout(MathTex(r"\Omega,\ i", font_size=44, color=CN), CN, head="Rotation of the plane"), callout(MathTex(r"\omega", font_size=44, color=CW), CW, head="Rotation of the ellipse"), callout(MathTex(r"\nu", font_size=44, color=CV), CV, head="Position of the satellite"), gap=0.55)
        k = np.array([0, 0, 1.0])
        self.show([*self._base(o), o.node, o.ecc, o.sat, o.raan_arc, o.w_arc, o.nu_arc, o.arrow(0.8 * o.W, INK, h_, 38), o.arc(k, unit(o.W - o.W[2] * k), 0, o.i, 0.5, C1, "i", 38, out=0.14)])
        t.at("Two angles rotate", led[0])
        t.at("one angle rotates", led[1])
        t.at("one angle moves", led[2])

    def p_arg_7(self, t):
        self.steps(t, (("", callout("From the ascending node to the periapsis", CW, 29, head="Argument of periapsis ω")), ("the true anomaly from", callout("From the periapsis to the satellite", CV, 29, head="True anomaly ν")), ("Both are measured", callout("In the orbital plane, in the direction of the motion", CYAN, 29))), self.KEY, 0.6)

    # -- 4 rv2coe --------------------------------------------------------------------------------------------------------------------
    def p_rv_1(self, t):
        a = node("Navigation receiver: Earth-fixed state", 4.2, 1.4, C3, at=(-4.5, 0.8, 0), size=26)
        b = node("Inertial state", 3.0, 1.4, AMBER, at=(0.9, 0.8, 0), size=27)
        c = node("Elements", 2.6, 1.4, OKAY, at=(5.2, 0.8, 0), size=27)
        w = callout("Velocity relative to the rotating Earth: wrong elements", ERR, 28)(12.6).move_to([0, -1.9, 0])
        self.show([b])
        t.at("A velocity relative", w)
        t.at("Navigation receivers usually", a, link(a, b, "first step"), link(b, c), c)

    def p_rv_2(self, t):
        self.steps(t, (("", label("Three vectors", CYAN, 27, weight="BOLD")), ("The angular momentum h", eq(r"\mathbf h = \mathbf r \times \mathbf v", size=54)), ("The node vector n", eq(r"\mathbf n = \hat{\mathbf z} \times \mathbf h", size=54, color=CN)), ("The eccentricity vector e", eq(r"\mathbf e = \frac{\mathbf v \times \mathbf h}{\mu} - \frac{\mathbf r}{r}", size=54, color=CW))), gap=0.6)

    def p_rv_3(self, t):
        self.steps(t, (("The specific energy", eq(r"\varepsilon = \frac{v^2}{2} - \frac{\mu}{r},\qquad a = -\frac{\mu}{2\varepsilon}", size=52, color=AMBER)), ("the magnitude of e", eq(r"e = \|\mathbf e\| = 0.72", size=52, color=AMBER)), ("For our example", eq(r"\varepsilon = -7.5\ \mathrm{MJ/kg} \ \Rightarrow\ a = 26\,560\ \mathrm{km}", size=48, cap="Example"))), gap=0.7)

    def p_rv_4(self, t):
        g = lambda s, c: eq(s, size=56, color=c)(5.6)                                       # noqa: E731
        m = [g(r"\cos i = \frac{h_z}{h}", C1), g(r"\cos\Omega = \frac{n_x}{n}", CN), g(r"\cos\omega = \frac{\mathbf n \cdot \mathbf e}{n\,e}", CW), g(r"\cos\nu = \frac{\mathbf e \cdot \mathbf r}{e\,r}", CV)]
        for x, p in zip(m, ((-5.4, 1.2), (1.2, 1.2), (-5.4, -1.3), (1.2, -1.3))):
            x.move_to([*p, 0], aligned_edge=LEFT)
        self.show([])
        t.at("The cosine of the inclination", m[0])
        t.at("the cosine of the node", m[1])
        t.at("The cosine of the argument", m[2])
        t.at("The cosine of the true", m[3])

    def p_rv_5(self, t):
        self.rt = tab = Table(["Element", "Original", "Arc cosine"], [["Inclination", "63.4°", "63.4°"], ["Node", "40°", "40°"], ["Argument of periapsis", "270°", "90°"], ["True anomaly", "100°", "100°"]], align="lrr", size=29, dy=0.9, width=11.6, colors={2: ERR}).move_to([-5.8, 2.2, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("an inclination of", tab.r[0])
        t.at("a node of", tab.r[1])
        t.at("an argument of periapsis of", tab.r[2])
        t.at("a true anomaly of", tab.r[3])
        t.at("The argument of periapsis doesn't", callout("The orbit is different from the original.", ERR, 28)(11.6).move_to([0, -2.6, 0]))

    def p_rv_6(self, t):
        o = self._molniya()
        o.v.o = np.array([-3.5, -0.2, 0])
        o.v.s = 1.55
        b = OrbitView(o.v, 1.0, 0.72, 63.4 * D, 0.0, 90 * D)
        led = self.ledger(self.TX, callout("29 000 km", ERR, 32, head="Position error"), label("Correct in spite of the error", CYAN, 25, weight="BOLD"), bullet("a, e, i, Ω, energy"), gap=0.6)
        self.show([o.equator(0.8), o.path(OKAY, 5, 0.24), globe(o.v, 0.24), label("270°, correct", OKAY, 23).move_to(o.v.p(o.pt(PI)) + np.array([1.5, 0.1, 0]))])
        t.at("With ninety degrees", b.path(ERR, 5, 0.24), label("90°, wrong", ERR, 23).move_to(o.v.p(b.pt(PI)) + np.array([1.4, -0.1, 0])))
        t.at("the computed position", led[0])
        t.at("Semi-major axis, eccentricity", led[1], led[2])

    def p_rv_7(self, t):
        self.steps(t, (("", eq(r"\mathbf h,\qquad \mathbf n,\qquad \mathbf e", size=66, color=AMBER, cap="Vectors")), ("The energy gives", eq(r"a = -\frac{\mu}{2\varepsilon},\qquad e = \|\mathbf e\|", size=54)), ("dot products give", callout("Cosines of the four angles", CYAN, 29))), self.KEY, 0.65)

    # -- 5 accuracy -----------------------------------------------------------------------------------------------------------------------
    def p_acc_1(self, t):
        x = np.linspace(0, 360, 361)
        p = Plot(self.FIG, (0, 360), (-1.1, 1.1), "Angle, deg", "Cosine", [0, 90, 180, 270, 360], [-1, -0.5, 0, 0.5, 1])
        led = self.ledger(self.TXT, eq(r"\cos\alpha = \cos(360^\circ - \alpha)", size=38), callout("0° to 180° only", ERR, 28, head="Result of the arc cosine"), callout("Sufficient for i, not for Ω, ω, ν", AMBER), gap=0.65)
        self.show([p, p.line(x, np.cos(x * D), CYAN, 5)])
        y = np.cos(70 * D)
        t.at("The cosine has", p.line([70, 290], [y, y], DIM, 4, dash=True), p.dots([70, 290], [y, y], AMBER, 0.12), led[0])
        t.at("The function returns", p.line(x[:181], np.cos(x[:181] * D), OKAY, 9), led[1])
        t.at("This range is", led[2])

    def p_acc_2(self, t):
        self.steps(t, (("", callout("Selection of the correct half of the circle", AMBER, 29, head="Condition for Ω, ω and ν")), ("One option is", bullet("Sign test of a vector component", size=29)), ("The other option", bullet("atan2 with a sine and a cosine term", size=29)), ("The lesson asks", callout("The three conditions", DIM, 28, head="Exercise of the lesson"))), gap=0.6)

    def p_acc_3(self, t):
        self.steps(t, (("", callout("All four quadrants for each angle", OKAY, 29, head="Required test cases")), ("A test with", callout("One orbit, or only angles below 180°", ERR, 29, head="Insufficient test, passes with the error")), ("In our example", callout("Three of four angles correct by chance", AMBER, 29, head="Example"))), gap=0.6)

    def p_acc_4(self, t):
        self.steps(t, (("For small angles", eq(r"\cos i \approx 1 - \tfrac12\,i^2", size=56, cap="Small angle")), ("For an inclination of", eq(r"i = 10^{-6} \ \Rightarrow\ \cos i = 1 - 5 \cdot 10^{-13}", size=52, color=AMBER)), ("A double-precision number", callout("16 decimals − 12 decimals = 4 digits of the angle", ERR, 28, head="Double precision"))), gap=0.75)

    def p_acc_5(self, t):
        x = 10.0 ** np.linspace(-8, -2, 241)
        y = np.abs(np.arccos(np.cos(x)) - x) / x
        assert np.arccos(np.cos(1e-8)) == 0 and 1e-4 < abs(np.arccos(np.cos(1e-7)) / 1e-7 - 1) < 1e-3 and abs(np.arccos(np.cos(1e-3)) / 1e-3 - 1) < 1e-10
        env = np.array([y[max(0, k - 6):k + 7].max() for k in range(len(y))])
        p = Plot(self.FIG, (-8, -2), (-14, 1), "Angle, rad", "Relative error of the angle", [-8, -7, -6, -5, -4, -3, -2], [-12, -8, -4, 0], logx=True, logy=True)
        led = self.ledger(self.TXT, callout("negligible", OKAY, head="Angle 10⁻³ rad"), callout("several 10⁻⁴", AMBER, head="Angle 10⁻⁷ rad"), callout("Result zero", ERR, head="Angle 10⁻⁸ rad"), gap=0.6)
        self.show([p, Create(p.line(x, np.maximum(env, 1e-14), INK, 4))])
        t.at("At ten to the minus three", p.dots([1e-3], [env[np.argmin(abs(x - 1e-3))]], OKAY, 0.11), led[0])
        t.at("At ten to the minus seven", p.dots([1e-7], [env[np.argmin(abs(x - 1e-7))]], AMBER, 0.11), led[1])
        t.at("at ten to the minus eight", p.dots([1e-8], [1.0], ERR, 0.11), led[2])

    def p_acc_6(self, t):
        self.steps(t, (("", callout("Orbits close to the equatorial plane", CYAN, 29, head="Geostationary satellites")), ("A program that", callout("Not from the cosine alone", AMBER, 29, head="Precise small inclination")), ("The lesson contains", callout("Another formula, test cell in the lesson", DIM, 28, head="Exercise"))), gap=0.65)

    def p_acc_7(self, t):
        self.steps(t, (("", eq(r"\hat{\mathbf a} \cdot \hat{\mathbf b} = 1 + 2 \cdot 10^{-16} \ \Rightarrow\ \arccos \to \text{NaN}", size=48, color=ERR, cap="Rounding error")), ("The argument must", eq(r"\alpha = \arccos\left(\min(1,\ \max(-1,\ \hat{\mathbf a} \cdot \hat{\mathbf b}))\right)", size=48, color=OKAY, cap="Limited argument"))), gap=1.0)

    def p_acc_8(self, t):
        self.steps(t, (("", callout("Half of the circle, low precision near 0° and 180°", ERR, 29, head="Arc cosine")), ("The node, the", callout("Quadrant check", OKAY, 30, head="Node, argument of periapsis, true anomaly"))), self.KEY, 0.9)

    # -- 6 coe2rv ---------------------------------------------------------------------------------------------------------------------------
    def _pqw(self, nu=1.1):
        c, a, e = np.array([-3.3, -0.2, 0]), 2.9, 0.5
        f = c + a * e * RIGHT

        def pt(x):
            return f + a * (1 - e * e) / (1 + e * np.cos(x)) * np.array([np.cos(x), np.sin(x), 0])
        path = VMobject(color=AMBER, stroke_width=4).set_points_as_corners([pt(x) for x in np.linspace(0, 2 * np.pi, 181)])
        ball = Circle(radius=0.38, stroke_color=C3, stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(f)
        return f, pt, path, ball, nu

    def p_coe_1(self, t):
        f, pt, path, ball, nu = self._pqw()
        led = self.ledger(self.TX, callout("Direction of the periapsis", C1, head="Axis P"), callout("Completes the right-handed frame", C2, head="Axis Q"), callout("Direction of h", C3, head="Axis W"), gap=0.6)
        self.show([path, ball])
        t.at("its first axis P", arrow2(f, f + 2.1 * RIGHT, C1, 6), MathTex(r"\hat{\mathbf p}", font_size=38, color=C1).move_to(f + np.array([2.3, -0.3, 0])), led[0])
        t.at("its third axis W", Dot(f, 0.1, color=C3), Circle(radius=0.2, color=C3, stroke_width=4).move_to(f), MathTex(r"\hat{\mathbf w}", font_size=38, color=C3).move_to(f + np.array([-0.6, -0.4, 0])), led[2])
        t.at("The second axis Q", arrow2(f, f + 2.1 * UP, C2, 6), MathTex(r"\hat{\mathbf q}", font_size=38, color=C2).move_to(f + np.array([-0.3, 2.0, 0])), led[1])

    def p_coe_2(self, t):
        self.steps(t, (("", eq(r"r = \frac{p}{1 + e\cos\nu},\qquad p = a\,(1 - e^2)", size=52)), ("The components of", eq(r"\mathbf r_P = \frac{p}{1 + e\cos\nu}\begin{bmatrix}\cos\nu\\ \sin\nu\\ 0\end{bmatrix}", size=56, color=AMBER, cap="Position in the perifocal frame"))), gap=0.9)

    def p_coe_3(self, t):
        self.steps(t, (("", eq(r"\mathbf v_P = \sqrt{\frac{\mu}{p}}\begin{bmatrix}-\sin\nu\\ e + \cos\nu\\ 0\end{bmatrix}", size=56, color=AMBER, cap="Velocity in the perifocal frame")), ("Both formulas are", callout("Ellipse, parabola and hyperbola, with p instead of a", CYAN, 28, head="Validity"))), gap=0.9)

    def p_coe_4(self, t):
        tab = Table(["Rotation", "Axis", "Angle"], [["Node", "third", r"$\Omega$"], ["Inclination", "first", "$i$"], ["Argument of periapsis", "third", r"$\omega$"]], size=30, dy=1.0, width=11.2).move_to([-5.6, 1.9, 0], aligned_edge=UP + LEFT)
        g = callout("3-1-3 sequence, as in lecture 1.2", CYAN, 28)(11.2).move_to([0, -2.4, 0])
        self.show([tab.head])
        t.at("One rotation about", tab.r[0])
        t.at("one about a first", tab.r[1])
        t.at("one about a third", tab.r[2])
        t.at("In the terms of", g)

    def p_coe_5(self, t):
        self.steps(t, (("", callout("Order of the three matrices", DIM, 29, head="Exercise of the lesson")), ("The matrix from", eq(r"A_{PN}:\ \ \text{ECI} \to \text{PQW}", size=52)), ("its transpose transforms", eq(r"\mathbf r_N = A_{PN}^T\,\mathbf r_P,\qquad \mathbf v_N = A_{PN}^T\,\mathbf v_P", size=52, color=AMBER))), gap=0.8)

    def p_coe_6(self, t):
        a = node("State", 2.5, 1.2, AMBER, at=(-5.2, 1.0, 0), size=28)
        b = node("Elements", 2.5, 1.2, CYAN, at=(0.0, 1.0, 0), size=28)
        c = node("State", 2.5, 1.2, AMBER, at=(5.2, 1.0, 0), size=28)
        g = callout("Compare states, not elements.", OKAY, 28, head="Round trip")(12.8).move_to([0, -1.9, 0])
        self.show([a])
        t.at("A state is converted", link(a, b), b)
        t.at("the result must", link(b, c), c)
        t.at("The test compares", g)

    def p_coe_7(self, t):
        self.steps(t, (("", callout("Two equal errors cancel.", ERR, 29, head="Limit of the round trip")), ("An independent reference", callout("State that can be written down by hand", OKAY, 29, head="Independent reference")), ("such as a polar", bullet("Polar orbit at its ascending node", size=28))), gap=0.7)

    def p_coe_8(self, t):
        self.steps(t, (("", eq(r"(a,\ e,\ \nu) \ \to\ \mathbf r_P,\ \mathbf v_P", size=58, color=AMBER)), ("A three one", eq(r"(\Omega,\ i,\ \omega) \ \to\ A_{PN},\qquad \mathbf r_N = A_{PN}^T\,\mathbf r_P", size=52, color=AMBER))), self.KEY, 1.0)

    # -- 7 singular cases ----------------------------------------------------------------------------------------------------------------------
    def p_sing_1(self, t):
        self.gt = tab = Table(["Orbit", "Undefined", "Defined"], [["Circular", r"$\omega,\ \nu$", r"$u = \omega + \nu$"], ["Equatorial", r"$\Omega,\ \omega$", "longitude of the periapsis"], ["Circular and equatorial", r"$\Omega,\ \omega,\ \nu$", "true longitude"]], size=29, dy=1.05, width=12.8).move_to([-6.4, 2.0, 0], aligned_edge=UP + LEFT)
        part = lambda i: VGroup(*tab.r[i][:2], tab.r[i][-1])                                # noqa: E731
        self.show([VGroup(*tab.head[:2], tab.head[-1])])
        t.at("A circular orbit has", part(0))
        t.at("An equatorial orbit has", part(1))
        t.at("The orbit itself", callout("Property of the description, not of the orbit", CYAN, 28)(12.8).move_to([0, -2.7, 0]))

    def p_sing_2(self, t):
        tab = self.gt
        t.at("the argument of latitude", tab.head[2], tab.r[0][2])
        t.at("the true longitude of the periapsis", tab.r[1][2])
        t.at("If the orbit is", VGroup(*tab.r[2][:2], tab.r[2][-1]))
        t.at("only the true longitude", tab.r[2][2])

    def p_sing_3(self, t):
        tab = Table(["Case", r"$\Omega$", r"$\omega$", r"$\nu$"], [["Circular, inclined", r"$\Omega$", "$0$", "$u$"], ["Equatorial, elliptic", "$0$", "long. of periapsis", r"$\nu$"], ["Circular, equatorial", "$0$", "$0$", "true longitude"]], size=28, dy=0.95, width=12.8).move_to([-6.4, 2.1, 0], aligned_edge=UP + LEFT)
        g = callout("No case distinction, a rotation by zero has no effect", OKAY, 27, head="Inverse function")(12.8).move_to([0, -2.5, 0])
        self.show([tab.head])
        t.at("the undefined angles are", *tab.r)
        t.at("The inverse function", g)

    def p_sing_4(self, t):
        o = OrbitView(View(-90, 90).at((-3.4, -0.2), 2.5), 1.0, 0.0)
        P = [o.v.p([1.0, 0, 0]), o.v.p([np.cos(1.0), np.sin(1.0), 0])]
        led = self.ledger(self.TX, callout("Never exactly circular", CYAN, head="Real orbits"), callout("Regular result", OKAY, head="Formulas"), callout("Very sensitive", ERR, head="Direction of the periapsis"), gap=0.6)
        self.show([Circle(radius=2.5, color=AMBER, stroke_width=5).move_to([-3.4, -0.2, 0]), globe(o.v, 0.9), led[0]])
        t.at("The formulas still work", led[1])
        t.at("the direction of the periapsis", *[Dot(x, 0.1, color=ERR) for x in P], CurvedArrow(P[0] + 0.3 * RIGHT, P[1] + 0.35 * unit(P[1] - np.array([-3.4, -0.2, 0])), angle=0.9, color=ERR, stroke_width=4), led[2])

    def p_sing_5(self, t):
        es = (1e-2, 1e-3, 1e-4, 1e-5)
        w = [shift(e)[0] for e in es]
        assert round(w[0], 2) == 0.01 and 1 < w[2] < 1.5 and round(w[3]) == 14
        self.gp = p = Plot(self.FIG, (-5, -2), (-3, 2), "Eccentricity", "Change for 1 cm/s, deg", [-5, -4, -3, -2], [-3, -2, -1, 0, 1, 2], logx=True, logy=True)
        self.gl = led = self.ledger(self.TXT, callout("0.01°", OKAY, 28, head="e = 0.01"), callout("more than 1°", AMBER, 28, head="e = 0.0001"), callout("14°", ERR, 28, head="e = 0.00001"), callout("no change", CYAN, 28, head="Argument of latitude"), gap=0.3)
        self.show([p])
        t.at("With an eccentricity", p.dots([es[0]], [w[0]], OKAY, 0.11), led[0])
        t.at("With zero point zero zero zero one", Create(p.line(es[:3], w[:3], AMBER, 4)), p.dots(es[1:3], w[1:3], AMBER, 0.11), led[1])
        t.at("with ten to the minus five", p.line(es[2:], w[2:], AMBER, 4), p.dots([es[3]], [w[3]], ERR, 0.11), led[2])

    def p_sing_6(self, t):
        assert max(shift(e)[1] for e in (1e-2, 1e-3, 1e-4, 1e-5)) < 1e-9
        t.at("The argument of latitude", self.gl[3])

    def p_sing_7(self, t):
        self.steps(t, (("", callout("Variation of ω in the telemetry of a nearly circular orbit", ERR, 28, head="Consequence")), ("Equinoctial elements avoid", callout("No singularity at e = 0 and i = 0", OKAY, 28, head="Equinoctial elements")), ("For numerical work", callout("Defined for every orbit", OKAY, 28, head="Position and velocity"))), gap=0.6)

    def p_sing_8(self, t):
        self.steps(t, (("", callout("Argument of periapsis and node undefined, or very sensitive", ERR, 29, head="Circular and equatorial orbits")), ("Combined angles", callout("Combined angles, equinoctial elements, state vector", OKAY, 29, head="Solutions"))), self.KEY, 0.8)

    # -- 8 mean elements ----------------------------------------------------------------------------------------------------------------------------
    def p_mean_1(self, t):
        x = np.linspace(0, 6, 400)
        self.mp = p = Plot(self.FIG, (0, 6), (0, 4), "Time", "Element (schematic)", [], [])
        self.mf = lambda x: 1.0 + 0.3 * x                                                    # noqa: E731
        self.mll = led = self.ledger(self.TXT, callout("Two-body orbit of the current state", AMBER, head="Osculating elements"), callout("Average over an interval", CYAN, head="Mean elements"), callout("Each theory has its own definition.", ERR), gap=0.6)
        self.show([p])
        t.at("They are called osculating", Create(p.line(x, self.mf(x) + 0.5 * np.sin(2 * PI * x), AMBER, 4)), led[0], rt=1.5)

    def p_mean_2(self, t):
        x = np.linspace(0, 6, 50)
        t.at("The short-periodic variations", Create(self.mp.line(x, self.mf(x), CYAN, 6)), self.mll[1])
        t.at("Several definitions of", self.mll[2])

    def p_mean_3(self, t):
        tab = Table(["Two-line element set", "Content"], [["Mean motion, eccentricity", "size and shape"], ["Three angles, mean anomaly", "orientation and position"], ["Epoch, drag parameter", "time and drag model"]], size=28, dy=0.9, width=12.0).move_to([-6.0, 2.2, 0], aligned_edge=UP + LEFT)
        g = callout("Mean elements, error of 1 km or more", AMBER, 28)(12.0).move_to([0, -2.4, 0])
        self.show([tab.head])
        t.at("the mean motion", tab.r[0])
        t.at("three angles", tab.r[1])
        t.at("an epoch and", tab.r[2])
        t.at("All values are", g)

    def p_mean_4(self, t):
        a = node("Two-line element set", 3.4, 1.2, CYAN, at=(-4.9, 0.0, 0), size=26)
        b = node("SGP4", 2.8, 1.1, OKAY, at=(0.6, 1.5, 0), size=28)
        c = node("Conversion formulas of this lecture", 3.8, 1.3, ERR, at=(0.6, -1.5, 0), size=25)
        d = node("Correct state", 2.7, 1.1, OKAY, at=(5.2, 1.5, 0), size=26)
        e = node("Error of several km", 2.9, 1.3, ERR, at=(5.2, -1.5, 0), size=26)
        self.show([a])
        t.at("the use of these", link(a, c), c, link(c, e), e)
        t.at("A two-line element", link(a, b), b, link(b, d), d)

    def p_mean_5(self, t):
        self.steps(t, (("", label("Interface document for orbital elements", CYAN, 28, weight="BOLD")), ("the type of", bullet("Type of the elements, theory", size=28)), ("the epoch and", bullet("Epoch and time scale", size=28)), ("the reference frame", bullet("Reference frame, units", size=28)), ("Without this information", callout("Undetected error of several kilometres", ERR, 28))), gap=0.5)

    def p_mean_6(self, t):
        self.steps(t, (("", callout("Current state, two-body formulas", AMBER, 29, head="Osculating elements")), ("Mean elements are", callout("Averages, only with the associated theory", CYAN, 29, head="Mean elements"))), self.KEY, 0.9)

    # -- summary --------------------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", eq(r"a,\ e", size=56, color=AMBER, cap="Size, shape")), ("the inclination, the", eq(r"i,\ \Omega", size=56, color=CN, cap="Orbital plane")), ("the argument of periapsis", eq(r"\omega,\ \nu", size=56, color=CV, cap="Orientation and position in the plane"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Vectors h, n, e and quadrant checks", AMBER, 29, head="State to elements")), ("The conversion back", callout("Perifocal frame and 3-1-3 rotation", AMBER, 29, head="Elements to state")), ("Circular and equatorial", callout("Combined angles", CYAN, 29, head="Circular and equatorial orbits"))), gap=0.6)

    def p_recap_3(self, t):
        self.steps(t, (("", label("In the lesson", CYAN, 27, weight="BOLD")), ("the rotation matrix", bullet("Rotation matrix, both conversions, special cases", size=28)), ("the radial velocity", bullet("D3: radial velocity", size=28)), ("the flight-path angle", bullet("D4: flight-path angle", size=28)), ("The drills train", bullet("Drills: angles and quadrants", size=28))), self.KEY, 0.5)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Where, but not when", AMBER, 29, head="Orbital elements")), ("The next lecture", note("3.3  Kepler's equation and propagation", size=36)), ("which connects the", bullet("Connection of time and position", size=28))), self.KEY, 0.8)
