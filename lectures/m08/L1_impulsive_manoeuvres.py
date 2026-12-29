"""m08.L1 Impulsive manoeuvres and delta-v budgets: the pictures (script: L1_impulsive_manoeuvres.script.md).

Not shown, because they are exercises of the course: the first burn of the Hohmann transfer as a formula, the rocket equation solved for the
propellant mass, the cross product that gives the direction of a circular velocity, and the case of the lesson (400 km to the geostationary
orbit with 28.5 degrees)."""

from functools import lru_cache

from manim import DashedVMobject, DoubleArrow
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from adcs_academy.lecture_pro import *  # noqa: F403

MU, RE, G0, DEG = 3.986004418e14, 6378137.0, 9.80665, np.pi / 180
GEO = 42164e3


def alt(h):
    return RE + 1e3 * h


def speed(r, a):
    return np.sqrt(MU * (2 / r - 1 / a))


def period(a):
    return 2 * np.pi * np.sqrt(a ** 3 / MU)


def chain(*radii):
    """Burns and time (s) from the first to the last circular orbit over the given apsides."""
    a = [(p + q) / 2 for p, q in zip(radii[:-1], radii[1:])]
    a = [radii[0], *a, radii[-1]]
    return [speed(r, y) - speed(r, x) for r, x, y in zip(radii, a[:-1], a[1:])], sum(period(x) for x in a[1:-1]) / 2


def third(a, b, angle):
    """Third side of a triangle with two sides and the angle between them, from the vectors."""
    return np.linalg.norm(np.array([a, 0]) - b * np.array([np.cos(angle * DEG), np.sin(angle * DEG)]))


def fuel(dv, isp, dry):
    """Propellant mass, solved numerically from the rocket equation."""
    return brentq(lambda m: isp * G0 * np.log((dry + m) / dry) - dv, 0, 1e3 * dry)


LOW, WORK = alt(500), alt(560)
PERI = alt(250)
HALF = (PERI + GEO) / 2
APO, CIRC = speed(GEO, HALF), speed(GEO, GEO)
BOTH = third(APO, CIRC, 6)


@lru_cache
def finite(n, thrust=400.0, isp=320.0, dry=1800.0):
    """Burn at the apogee in n equal parts with constant direction; difference of the perigee to the geostationary radius (km)."""
    free = lambda t, y: np.r_[y[3:], -MU * y[:3] / np.linalg.norm(y[:3]) ** 3]                                                  # noqa: E731
    go = lambda f, T, y, **k: solve_ivp(f, (0, T), y, rtol=1e-9, atol=1e-2, **k)                                                 # noqa: E731
    y = np.array([-GEO, 0, 0, 0, -APO * np.cos(6 * DEG), -APO * np.sin(6 * DEG)])
    m, ve = dry + fuel(BOTH, isp, dry), isp * G0
    top = lambda t, x: x[:3] @ x[3:]                                                                                            # noqa: E731
    top.direction, top.terminal, hours = -1, True, []
    for k in range(n):
        r = y[:3]
        want = np.cross([0, 0, 1.0], r) / np.linalg.norm(r) * np.sqrt(MU / np.linalg.norm(r)) - y[3:]
        dv, u = np.linalg.norm(want) / (n - k), want / np.linalg.norm(want)
        T = m * (1 - np.exp(-dv / ve)) * ve / thrust
        m0 = m
        y = go(free, -T / 2, y).y[:, -1]
        y = go(lambda t, x: free(t, x) + np.r_[np.zeros(3), thrust / (m0 - thrust / ve * t) * u], T, y).y[:, -1]
        m, hours = m - thrust / ve * T, [*hours, T / 3600]
        if k < n - 1:
            y = go(free, 600, y).y[:, -1]
            y = go(free, 2e5, y, events=top).y[:, -1]
    r, v = y[:3], y[3:]
    a = -MU / (v @ v - 2 * MU / np.linalg.norm(r))
    e = np.linalg.norm(np.cross(v, np.cross(r, v)) / MU - r / np.linalg.norm(r))
    return (a * (1 - e) - GEO) / 1e3, hours


ITEMS = (("Launcher errors", 16), ("Orbit raising", 33), ("Maintenance, 5 years", 45), ("Collision avoidance", 5), ("Disposal", 87))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    @staticmethod
    def _ell(o, rp, ra, c, sw=4, a0=0, a1=360, dash=False, turn=0.0):
        """Ellipse with the focus o, perigee rp to the right, apogee ra to the left; true anomaly from a0 to a1 (degrees)."""
        e, p = (ra - rp) / (ra + rp), 2 * ra * rp / (ra + rp)
        n = np.radians(np.linspace(a0, a1, 200))
        r = p / (1 + e * np.cos(n))
        q = [np.array([o[0] + x * np.cos(v + turn), o[1] + x * np.sin(v + turn), 0]) for x, v in zip(r, n)]
        m = VMobject(color=c, stroke_width=sw).set_points_as_corners(q)
        return DashedVMobject(m, num_dashes=60) if dash else m

    @staticmethod
    def _earth(o, r):
        return Circle(radius=r, color="#3d6f9e", fill_opacity=.55, stroke_width=2).move_to([*o, 0])

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 8   Flight dynamics   |   Lecture 1", CYAN, 24), para("Impulsive manoeuvres and delta-v budgets", 13, 37, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 2.9, 1.2, c, at=(x, -.9, 0), size=24) for s, c, x in (("Correct", CYAN, -5.1), ("Raise", CYAN, -1.7), ("Maintain", OKAY, 1.7), ("Dispose", ERR, 5.1))]
        self.show([head])
        t.at("to correct its orbit", b[0])
        t.at("to reach the operational", link(b[0], b[1]), b[1])
        t.at("to maintain it", link(b[1], b[2]), b[2])
        t.at("and to leave it", link(b[2], b[3]), b[3])

    def p_open_2(self, t):
        self.steps(t, (("", callout("Delta-v, Δv, in metres per second", CYAN, 28, head="Velocity change")), ("because it depends only", callout("Depends on the orbits, not on mass or thruster", OKAY, 28, head="Use in planning")), ("The propulsion system enters", callout("Converts the sum into propellant mass", AMBER, 28, head="Propulsion system"))), gap=0.7)

    def p_open_3(self, t):
        self.steps(t, (("", label("The budget determines", CYAN, 28, weight="BOLD")), ("It decides between chemical", bullet("Chemical or electric propulsion", size=28)), ("it defines the size", bullet("Size of the tank, lifetime", size=28)), ("An error in this", callout("Propellant can't be refilled on almost any satellite", ERR, 28, head="Error"))), gap=0.65)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Orbital elements, orbit energy, Kepler's third law", CYAN, 28, head="Assumed (module 3)")), ("One result is your", label("Your own work", AMBER, 28, weight="BOLD")), ("You derive the velocity", bullet("First burn of a Hohmann transfer as a formula", size=28))), gap=0.6)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one explains", "section two the", "Section three describes", "Section four treats", "section five transfers", "Section six is", "section seven about", "section eight about"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("calculate transfers between circular", bullet("Calculate transfers and plane changes", size=28)), ("You can describe a", bullet("Describe a burn as a vector", size=28)), ("You can set up", bullet("Set up a budget and judge the impulsive model", size=28))), self.WIDE, 0.55)

    # -- 1 impulsive model ----------------------------------------------------------------------------------------------------
    def p_imp_1(self, t):
        o, r = np.array([-3.9, -3.0]), 3.4
        p = np.array([o[0] + r * np.cos(60 * DEG), o[1] + r * np.sin(60 * DEG), 0])
        d = np.array([-np.sin(60 * DEG), np.cos(60 * DEG), 0])
        w = np.array([-.35, .95, 0])
        w = w / np.linalg.norm(w)
        a, b = p + 1.9 * d, p + 2.35 * (.75 * d + .5 * w)
        led = self.ledger(self.TXT, callout("Changes in an instant", AMBER, 28, head="Velocity"), callout("Remains the same", OKAY, 28, head="Position"), callout("One point, three components", CYAN, 28, head="Description"), gap=0.6)
        self.show([self._ell(o, r, r, DIM, 3, 20, 125), Dot(p, .12, color=INK), arrow2(p, a, CYAN, 5), label("before", CYAN, 24).move_to(a + LEFT * .75)])
        t.at("the velocity changes in", arrow2(p, b, OKAY, 5), label("after", OKAY, 24).move_to(b + np.array([.1, .28, 0])), arrow2(a, b, AMBER, 5), led[0])
        t.at("the position remains", led[1])
        t.at("The complete burn is", led[2])

    def p_imp_2(self, t):
        self.steps(t, (("", callout("Needs time, often several minutes", CYAN, 28, head="Real burn")), ("The error of the model", callout("Only a short arc of the orbit during the burn", OKAY, 28, head="Condition of the model")), ("The final planning of", callout("Numerical integration with the real thrust", AMBER, 28, head="Final planning"))), gap=0.7)

    def p_imp_3(self, t):
        T = 200 * 16.5 / 10
        assert T == 330 and round(100 * T / period(LOW)) == 6
        tab = self._table(["Earth observation satellite", "Value"], [["Mass", "200 kg"], ["Thrust", "10 N"], ["Velocity change", "16.5 m/s"], ["Duration of the burn", "5.5 min = 6 % of the period"]], align="ll", size=29, dy=.9, width=12.4, colors={1: CYAN, 2: AMBER, 3: OKAY}, at=(-6.2, 2.2))
        self.show([tab.head, tab.r[0], tab.r[1]])
        t.at("A velocity change of", tab.r[2])
        t.at("needs five and a", tab.r[3])
        t.at("so the impulsive model", callout("Impulsive model is suitable", OKAY, 28)(12.4).move_to([0, -2.7, 0]))

    def p_imp_4(self, t):
        assert round(200 * 33 / .015 / 3600) == 122
        self.steps(t, (("", callout("15 mN", CYAN, 28, head="Electric thruster")), ("For thirty-three metres per", callout("122 hours of operation", AMBER, 28, head="33 m/s for 200 kg")), ("The satellite slowly follows", callout("Spiral, model with continuous thrust", ERR, 28, head="Transfer"))), gap=0.7)

    def p_imp_5(self, t):
        miss, h = finite(1)
        assert round(miss / 10) * 10 == -1450 and round(h[0], 1) == 2.4 and round((1800 + fuel(BOTH, 320, 1800)) / 1e3, 1) == 2.9, (miss, h)
        s = 1.75 / GEO
        o = np.array([-2.6, -.35])
        led = self.ledger(self.TXT, callout("2.9 t, 400 N", CYAN, 28, head="Satellite"), callout("2.4 h", AMBER, 28, head="Burn at the apogee"), callout("Perigee 1450 km too low", ERR, 28, head="Planned as an impulse"), gap=0.6)
        self.show([self._earth(o, RE * s), self._ell(o, GEO * s, GEO * s, FAINT, 3), self._ell(o, PERI * s, GEO * s, CYAN, 4), led[0]])
        e = (GEO - PERI) / (GEO + PERI)
        E = brentq(lambda x: (x - e * np.sin(x)) / (2 * np.pi) * period(HALF) - (period(HALF) / 2 - h[0] * 1800), 0, np.pi)
        half = 180 - np.degrees(2 * np.arctan(np.sqrt((1 + e) / (1 - e)) * np.tan(E / 2)))
        t.at("needs two point four", self._ell(o, PERI * s, GEO * s, AMBER, 10, 180 - half, 180 + half), led[1])
        t.at("the lowest point of", led[2])

    def p_imp_6(self, t):
        a, b = finite(1)[0], finite(3)[0]
        assert round(b) == -42, b
        tab = self._table(["Burn at the apogee", "Error of the perigee"], [["One burn", "1450 km"], ["Three burns", "42 km"]], align="lr", size=30, dy=1.0, width=12.4, colors={0: ERR, 1: OKAY}, at=(-6.2, 2.1))
        self.show([tab.head, tab.r[0]])
        t.at("With three shorter burns", tab.r[1])
        t.at("Between the burns", callout("Orbit determination, correction of the next burn", CYAN, 28, head="Between the burns")(12.4).move_to([0, -1.9, 0]))
        assert a < -1400

    def p_imp_7(self, t):
        self.steps(t, (("", callout("Velocity changes instantly, position remains", CYAN, 29)), ("The model is valid", callout("Valid if the burn is short", OKAY, 29)), ("Always calculate the burn", callout("Calculate the burn duration first", AMBER, 29))), self.KEY, 0.7)

    # -- 2 rocket equation ----------------------------------------------------------------------------------------------------
    def p_rocket_1(self, t):
        self.steps(t, (("", eq(r"\Delta v = v_e\,\ln\frac{m_0}{m_f}", size=66, color=AMBER, cap="Rocket equation")), ("The mass ratio is", bullet("Above the line: mass before the burn", size=28)), ("divided by the mass", bullet("Below the line: mass after the burn", size=28)), ("The equation is ideal", callout("Ideal, contains no losses", CYAN, 28))), gap=0.6)

    def p_rocket_2(self, t):
        v = [round(x * G0 / 1e3, 1) for x in (220, 320, 1500)]
        assert v == [2.2, 3.1, 14.7]
        tab = self._table(["Thruster (assumed values)", "Specific impulse", "Exhaust velocity"], [["Simple chemical", "220 s", "2.2 km/s"], ["Large chemical engine", "320 s", "3.1 km/s"], ["Electric", "1500 s", "14.7 km/s"]], align="lrr", size=28, dy=.95, width=12.6, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-6.3, 1.0))
        e = eq(r"v_e = I_{sp}\,g_0", size=54, color=AMBER)(6).move_to([-6.2, 1.95, 0], aligned_edge=LEFT)
        self.show([e])
        t.at("For our examples we", tab.head, tab.r[0])
        t.at("three hundred and twenty", tab.r[1])
        t.at("one thousand five hundred", tab.r[2])

    def p_rocket_3(self, t):
        v = [fuel(1e3 * x, 320, 1000) for x in (1, 2, 4)]
        assert [round(x) for x in v] == [375, 891, 2577], v
        x = np.linspace(0, 4.4, 60)
        P = Plot(self.FIG, (0, 4.5), (0, 3), "Velocity change, km/s", "Propellant, t", [0, 1, 2, 3, 4], [0, 1, 2, 3])
        led = self.ledger(self.TXT, callout("375 kg", CYAN, 28, head="1 km/s"), callout("891 kg", AMBER, 28, head="2 km/s"), callout("2.6 t", ERR, 28, head="4 km/s"), gap=0.6)
        self.show([P, P.line(x[1:], [fuel(1e3 * y, 320, 1000) / 1e3 for y in x[1:]], CYAN, 5)])
        t.at("One kilometre per second", P.dots([1], [v[0] / 1e3], CYAN, .13), led[0])
        t.at("Two kilometres per second", P.dots([2], [v[1] / 1e3], AMBER, .13), led[1])
        t.at("and four more than", P.dots([4], [v[2] / 1e3], ERR, .13), led[2])

    def p_rocket_4(self, t):
        self.steps(t, (("", callout("Earlier burns accelerate the propellant of later burns", CYAN, 28, head="Reason")), ("Every additional kilogram", bullet("More dry mass: more propellant", size=28)), ("and this propellant needs", bullet("More propellant: larger tank", size=28)), ("A mass increase late", callout("Late mass increase is felt several times", ERR, 28))), gap=0.6)

    def p_rocket_5(self, t):
        self.steps(t, (("", callout("Less propellant, but low thrust", CYAN, 28, head="High exhaust velocity")), ("The selection is therefore", callout("Compromise between mass, time and power", AMBER, 28, head="Selection")), ("A small satellite that", callout("Transfer of some weeks saves most of the propellant", OKAY, 28, head="Small satellites"))), gap=0.7)

    def p_rocket_6(self, t):
        b = [node(s, 3.5, 1.3, c, sub=u, at=(x, .9, 0), size=24) for s, u, c, x in (("1  Add", "all velocity changes", CYAN, -4.7), ("2  Convert once", "start with the dry mass", AMBER, 0), ("3  Propellant", "size of the tank", OKAY, 4.7))]
        self.show([label("Order of the calculation", CYAN, 28, weight="BOLD").move_to([-6.45, 2.3, 0], aligned_edge=LEFT)])
        t.at("First add the velocity", b[0])
        t.at("Then convert the sum", link(b[0], b[1]), b[1], link(b[1], b[2]), b[2])
        t.at("Different thrusters are treated", callout("From the last burn to the first", CYAN, 28, head="Different thrusters")(12.9).move_to([0, -1.6, 0]))

    def p_rocket_7(self, t):
        self.steps(t, (("", callout("Velocity change to mass ratio", CYAN, 29)), ("Because of the logarithm", callout("Propellant mass increases exponentially", ERR, 29)), ("A higher specific impulse", callout("Higher specific impulse: less propellant, more time", OKAY, 29))), self.KEY, 0.7)

    # -- 3 speed --------------------------------------------------------------------------------------------------------------
    def p_speed_1(self, t):
        self.steps(t, (("", eq(r"v^2 = \mu\left(\frac{2}{r} - \frac{1}{a}\right)", size=66, color=AMBER, cap="Vis-viva equation")), ("It gives the speed", bullet("r: present distance", size=28)), ("and the semi-major axis", bullet("a: semi-major axis", size=28)), ("No other orbital element", callout("No other orbital element necessary", CYAN, 28))), gap=0.55)

    def p_speed_2(self, t):
        v = [speed(r, r) / 1e3 for r in (WORK, GEO)]
        assert [round(x, 2) for x in v] == [7.58, 3.07]
        r = np.linspace(alt(200), 46e6, 150)
        P = Plot(self.FIG, (6, 46), (0, 8.5), "Radius, 1000 km", "Circular speed, km/s", [10, 20, 30, 40], [0, 2, 4, 6, 8])
        led = self.ledger(self.TXT, eq(r"v = \sqrt{\mu/r}", size=48, color=CYAN, cap="Circular orbit"), callout("7.58 km/s", AMBER, 28, head="560 km"), callout("3.07 km/s", OKAY, 28, head="Geostationary"), gap=0.6)
        self.show([P, P.line(r / 1e6, np.sqrt(MU / r) / 1e3, CYAN, 5), led[0]])
        t.at("At an altitude of", P.dots([WORK / 1e6], [v[0]], AMBER, .13), led[1])
        t.at("in the geostationary orbit", P.dots([GEO / 1e6], [v[1]], OKAY, .13), led[2])

    def p_speed_3(self, t):
        o = np.array([-3.2, -.35])
        led = self.ledger(self.TXT, callout("More energy, same point", CYAN, 28, head="After the burn"), callout("Passes the point again", OKAY, 28, head="Each revolution"), callout("On the opposite side", AMBER, 28, head="Largest change"), gap=0.6)
        p = np.array([o[0] + 1.55, o[1], 0])
        self.show([self._earth(o, .85), self._ell(o, 1.55, 1.55, DIM, 3), Dot(p, .12, color=INK), arrow2(p, p + UP * 1.3, AMBER, 5), label("burn", AMBER, 24).move_to(p + np.array([.55, .7, 0]))])
        t.at("but its energy has", self._ell(o, 1.55, 2.45, CYAN, 5), led[0])
        t.at("The orbit passes through", led[1])
        t.at("The largest change of", DoubleArrow(np.array([o[0] - 2.45, o[1], 0]), np.array([o[0] - 1.55, o[1], 0]), color=AMBER, stroke_width=4, buff=0, tip_length=.18), led[2])

    def p_speed_4(self, t):
        a = 1 / (2 / WORK - (speed(WORK, WORK) + 1) ** 2 / MU)
        assert round((2 * a - 2 * WORK) / 1e3, 1) == 3.7 and round((a - WORK) / 1e3, 1) == 1.8
        tab = self._table(["1 m/s along the velocity, 560 km", "Change"], [["Altitude, opposite side", "+3.7 km"], ["Semi-major axis", "+1.8 km"]], align="lr", size=30, dy=1.0, width=12.4, colors={0: AMBER, 1: CYAN}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("one metre per second", tab.r[0])
        t.at("The semi-major axis increases", tab.r[1])
        t.at("The same burn against", callout("Same values, opposite sign", OKAY, 28, head="Against the velocity")(12.4).move_to([0, -1.9, 0]))

    def p_speed_5(self, t):
        a = 1 / (2 / WORK - (speed(WORK, WORK) + 1) ** 2 / MU)
        d = period(a) - period(WORK)
        x = 86400 / period(WORK) * d * speed(WORK, WORK) / 1e3
        assert round(d, 1) == 2.3 and round(x / 10) * 10 == 260, (d, x)
        self.steps(t, (("", callout("+2.3 s", CYAN, 28, head="Period after 1 m/s")), ("After one day", callout("260 km behind the old position", AMBER, 28, head="Along the orbit, after one day")), ("Operators use this effect", callout("Distribution of the satellites of a constellation", OKAY, 28, head="Use"))), gap=0.7)

    def p_speed_6(self, t):
        tab = self._table(["Direction of the burn", "Effect"], [["Along the velocity", "energy, altitude, period"], ["Perpendicular to the plane", "rotates the plane"], ["Radial", "shape, hardly the energy"]], align="ll", size=29, dy=1.0, width=12.4, colors={0: OKAY, 1: AMBER, 2: CYAN}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("A burn perpendicular to", tab.r[1])
        t.at("A radial burn changes", tab.r[2])
        t.at("For a change of", tab.r[0])

    def p_speed_7(self, t):
        self.steps(t, (("", callout("Speed from distance and semi-major axis", CYAN, 29)), ("A burn along the", callout("Burn along the velocity moves the opposite side", OKAY, 29)), ("A small burn also", callout("Changed period: effect along the orbit grows", AMBER, 29))), self.KEY, 0.7)

    # -- 4 Hohmann ------------------------------------------------------------------------------------------------------------
    O, R1, R2 = np.array([-3.4, -.35]), .95, 2.35

    def _two(self):
        return VGroup(self._earth(self.O, .5), self._ell(self.O, self.R1, self.R1, CYAN, 4), self._ell(self.O, self.R2, self.R2, OKAY, 4))

    def p_hoh_1(self, t):
        led = self.ledger(self.TXT, callout("Circular, same plane", CYAN, 28, head="Orbits"), callout("Ellipse, touches both", AMBER, 28, head="Transfer"), callout("Tangential", OKAY, 28, head="Both burns"), gap=0.6)
        self.show([self._two(), led[0]])
        t.at("The satellite leaves the", self._ell(self.O, self.R1, self.R2, AMBER, 5, 0, 180), led[1])
        t.at("Both burns are tangential", led[2])

    def p_hoh_2(self, t):
        o = self.O
        a, b, c = (np.array([o[0] + x, o[1], 0]) for x in (self.R1, 0, -self.R2))
        led = self.ledger(self.TXT, callout("On the inner circle", CYAN, 28, head="Lowest point"), callout("On the outer circle", OKAY, 28, head="Highest point"), eq(r"a_t = \frac{r_1 + r_2}{2}", size=48, color=AMBER, cap="Semi-major axis"), gap=0.5)
        self.show([self._two(), self._ell(o, self.R1, self.R2, AMBER, 5, 0, 180)])
        t.at("Its lowest point lies", Line(b, a, color=CYAN, stroke_width=4), Dot(a, .1, color=CYAN), led[0])
        t.at("its highest point on", Line(b, c, color=OKAY, stroke_width=4), Dot(c, .1, color=OKAY), led[1])
        t.at("The semi-major axis is", led[2])

    def p_hoh_3(self, t):
        o = self.O
        a, c = (np.array([o[0] + x, o[1], 0]) for x in (self.R1, -self.R2))
        led = self.ledger(self.TXT, callout("From the circle to the ellipse", AMBER, 28, head="First burn"), callout("Slower than on the circle", CYAN, 28, head="Highest point"), callout("From the ellipse to the circle", OKAY, 28, head="Second burn"), gap=0.5)
        self.show([self._two(), self._ell(o, self.R1, self.R2, AMBER, 4, 0, 180), arrow2(a, a + UP * 1.3, AMBER, 6), led[0]])
        t.at("At the highest point", led[1])
        t.at("A second burn", arrow2(c, c + DOWN * .9, OKAY, 6), led[2])

    def p_hoh_4(self, t):
        self.steps(t, (("", eq(r"t = \pi\sqrt{\frac{a_t^3}{\mu}}", size=60, color=AMBER, cap="Half the period of the ellipse")), ("It can't be selected", callout("Can't be selected freely", ERR, 28, head="Transfer time")), ("If the satellite has", callout("Wait for the right moment to start", OKAY, 28, head="Arrival at a certain point"))), gap=0.6)

    def p_hoh_5(self, t):
        d, T = chain(LOW, WORK)
        assert [round(x, 1) for x in d] == [16.5, 16.5] and round(sum(d)) == 33 and round(T / 60) == 48
        tab = self._table(["500 km to 560 km", "Value"], [["First burn", "16.5 m/s"], ["Second burn", "16.5 m/s"], ["Sum", "33 m/s"], ["Transfer time", "48 min"]], align="lr", size=30, dy=.95, width=11.6, colors={0: AMBER, 1: OKAY, 2: CYAN}, at=(-5.8, 2.2))
        self.show([tab.head])
        t.at("Each burn requires", tab.r[0], tab.r[1])
        t.at("together thirty-three", tab.r[2])
        t.at("The transfer takes", tab.r[3])

    def p_hoh_6(self, t):
        a = (LOW + WORK) / 2
        v = [speed(LOW, LOW), speed(LOW, a), speed(WORK, a), speed(WORK, WORK)]
        assert [round(x) for x in v] == [7613, 7629, 7563, 7580] and round(v[0] - v[3]) == 33
        P = Plot(self.FIG, (0, 5), (7550, 7640), "Phase of the transfer", "Speed, m/s", [], [7560, 7580, 7600, 7620])
        led = self.ledger(self.TXT, callout("Accelerate the satellite", AMBER, 28, head="Both burns"), callout("33 m/s lower", ERR, 28, head="Final speed"), callout("Higher", OKAY, 28, head="Energy of the orbit"), gap=0.6)
        n = np.linspace(0, np.pi, 80)
        e = (WORK - LOW) / (WORK + LOW)
        s = [speed(a * (1 - e * e) / (1 + e * np.cos(y)), a) for y in n]
        self.show([P, P.line([.2, 1], [v[0], v[0]], CYAN, 5)])
        t.at("Both burns accelerate", P.line([1, 1], [v[0], v[1]], AMBER, 6), P.line([4, 4], [v[2], v[3]], AMBER, 6), P.line(1 + 3 * n / np.pi, s, DIM, 4), led[0])
        t.at("but its final speed", P.line([4, 4.8], [v[3], v[3]], ERR, 5), led[1])
        t.at("The energy of the", led[2])

    def p_hoh_7(self, t):
        d, T = chain(alt(300), 29.6e6)
        assert [round(x / 1e3, 2) for x in d] == [2.14, 1.44] and round(T / 3600, 1) == 3.4
        s = 2.35 / 29.6e6
        led = self.ledger(self.TXT, callout("2.14 km/s", AMBER, 28, head="First burn"), callout("1.44 km/s", OKAY, 28, head="Second burn"), callout("3.4 hours", CYAN, 28, head="Transfer time"), gap=0.6)
        o = self.O
        self.show([self._earth(o, RE * s), self._ell(o, alt(300) * s, alt(300) * s, CYAN, 3)])
        t.at("goes to a radius", self._ell(o, 2.35, 2.35, OKAY, 4), self._ell(o, alt(300) * s, 2.35, AMBER, 5, 0, 180))
        t.at("The burns are two", led[0], led[1])
        t.at("The transfer takes", led[2])

    def p_hoh_8(self, t):
        self.steps(t, (("", callout("Smallest velocity change of all transfers with two burns", OKAY, 28, head="Hohmann transfer")), ("The way down has", callout("Same cost, burns against the velocity", CYAN, 28, head="Way down")), ("Faster transfers are possible", callout("More propellant, next lecture", AMBER, 28, head="Faster transfers"))), gap=0.7)

    def p_hoh_9(self, t):
        self.steps(t, (("", callout("Half an ellipse that touches both orbits", CYAN, 29)), ("It has two tangential", callout("Two tangential burns, cheapest with two burns", OKAY, 29)), ("The transfer time is", callout("Fixed transfer time: plan the start", AMBER, 29))), self.KEY, 0.7)

    # -- 5 three burns --------------------------------------------------------------------------------------------------------
    def p_three_1(self, t):
        o = np.array([-1.6, -.35])
        r1, r2, rb = .45, 1.25, 4.3
        led = self.ledger((3.1, 6.75, -3.0, 2.3), callout("To the far point", AMBER, 27, head="First burn"), callout("Raises the low point", CYAN, 27, head="Second burn"), callout("Slows down", ERR, 27, head="Third burn"), gap=0.6)
        self.show([self._earth(o, .25), self._ell(o, r1, r1, DIM, 3), self._ell(o, r2, r2, OKAY, 4)])
        t.at("The first burn leads", self._ell(o, r1, rb, AMBER, 5, 0, 180), Dot([o[0] - rb, o[1], 0], .1, color=INK), led[0])
        t.at("the second burn raises", self._ell(o, r2, rb, CYAN, 5, 180, 360), led[1])
        t.at("The third burn slows", Dot([o[0] + r2, o[1], 0], .1, color=ERR), led[2])

    def p_three_2(self, t):
        self.steps(t, (("", callout("Satellite is slow far away from the Earth", CYAN, 28, head="Second burn")), ("and a small velocity", callout("Small burn moves the opposite side by a large distance", OKAY, 28, head="Effect")), ("This saving must be", callout("Must exceed the additional cost of burns 1 and 3", AMBER, 28, head="Saving"))), gap=0.7)

    @staticmethod
    def _hoh(R):
        return sum(abs(x) for x in chain(LOW, R * LOW)[0]) / speed(LOW, LOW)

    @staticmethod
    def _far(R, far=1e6):
        return sum(abs(x) for x in chain(LOW, far * LOW, R * LOW)[0]) / speed(LOW, LOW)

    def p_three_3(self, t):
        c = brentq(lambda R: self._hoh(R) - self._far(R), 6, 14)
        x = np.linspace(2, 40, 400)
        top = x[np.argmax([self._hoh(v) for v in x])]
        assert round(c, 2) == 11.94 and abs(top - 15.58) < .1, (c, top)
        P = Plot(self.FIG, (0, 42), (.4, .58), "Final radius / initial radius", "Velocity change / initial speed", [0, 10, 20, 30, 40], [.4, .45, .5, .55])
        led = self.ledger(self.TXT, callout("Hohmann is better", CYAN, 28, head="Below 11.94"), callout("Three burns can be better", AMBER, 28, head="Above 15.58"), callout("Detailed comparison", DIM, 28, head="Between"), gap=0.6)
        y = x[x > 3.6]
        self.show([P, P.line(y, [self._hoh(v) for v in y], CYAN, 5)])
        t.at("Below eleven point nine", P.line([c, c], [.4, .58], DIM, 2, dash=True), led[0])
        t.at("Above fifteen point five", P.line(y, [self._far(v) for v in y], AMBER, 5), P.line([15.58, 15.58], [.4, .58], DIM, 2, dash=True), led[1])
        t.at("Between these values", led[2])

    def p_three_4(self, t):
        (a, ta), (b, tb) = chain(LOW, 20 * LOW), chain(LOW, 60 * LOW, 20 * LOW)
        a, b = (sum(abs(x) for x in v) / 1e3 for v in (a, b))
        assert (round(a, 2), round(b, 2), round(ta / 86400, 1), round(tb / 86400, 1)) == (4.07, 3.96, 1.1, 13.8), (a, b, ta, tb)
        tab = self._table(["Ratio 20, from 500 km", "Velocity change", "Time"], [["Hohmann", "4.07 km/s", "1.1 days"], ["Three burns, far point 60", "3.96 km/s", "13.8 days"]], align="lrr", size=29, dy=1.0, width=12.6, colors={0: CYAN, 1: AMBER}, at=(-6.3, 2.1))
        self.show([tab.head])
        t.at("The Hohmann transfer needs", tab.r[0])
        t.at("With three burns", tab.r[1])
        t.at("but nearly fourteen", callout("Saving of 3 %, more than ten times the time", ERR, 28)(12.6).move_to([0, -1.9, 0]))
        assert round(100 * (1 - b / a)) == 3 and tb / ta > 10

    def p_three_5(self, t):
        assert round(GEO / alt(300), 1) == 6.3
        s = [min(third(speed(alt(300), alt(300)), speed(alt(300), (alt(300) + GEO) / 2), x * i) + third(speed(GEO, (alt(300) + GEO) / 2), CIRC, (1 - x) * i) for x in np.linspace(0, .2, 81)) for i in (6, 60)]
        far, a, b = 120e6, (alt(300) + 120e6) / 2, (120e6 + GEO) / 2
        w = [speed(alt(300), a) - speed(alt(300), alt(300)) + third(speed(far, a), speed(far, b), i) + speed(GEO, b) - CIRC for i in (6, 60)]
        assert w[0] > s[0] and w[1] < s[1], (s, w)
        self.steps(t, (("", callout("Three burns aren't useful", CYAN, 28, head="Usual orbits around the Earth, same plane")), ("The ratio from a", callout("Ratio only 6.3", OKAY, 28, head="Low orbit to geostationary orbit")), ("The situation is different", callout("Far point can be useful", AMBER, 28, head="Large change of the plane"))), gap=0.7)

    def p_three_6(self, t):
        self.steps(t, (("", callout("Uses the low speed at a distant point", CYAN, 29)), ("For two orbits in", callout("Same plane: only above a ratio of about 12", AMBER, 29)), ("The saving is small", callout("Small saving, much longer transfer", ERR, 29))), self.KEY, 0.7)

    # -- 6 plane --------------------------------------------------------------------------------------------------------------
    def _tri(self, v1, v2, ang, o, s, names=("before", "after"), tilt=0.0):
        a = np.array([np.cos(tilt), np.sin(tilt), 0]) * v1 * s + o
        b = np.array([np.cos(tilt + ang * DEG), np.sin(tilt + ang * DEG), 0]) * v2 * s + o
        return a, b

    def p_plane_1(self, t):
        o = np.array([-6.0, -1.7, 0])
        a, b = self._tri(1, 1, 32, o, 5.4)
        led = self.ledger(self.TX, callout("Same length", CYAN, 28, head="Before and after"), callout("Two equal sides", AMBER, 28, head="Triangle"), callout("Angle of the plane change", OKAY, 28, head="Between the vectors"), gap=0.6)
        self.show([arrow2(o, a, CYAN, 6), label("before", CYAN, 25).move_to((o + a) / 2 + DOWN * .35), arrow2(o, b, OKAY, 6), label("after", OKAY, 25).move_to((o + b) / 2 + np.array([-.3, .4, 0])), led[0]])
        t.at("Both vectors and", arrow2(a, b, AMBER, 6), MathTex(r"\Delta\mathbf v", color=AMBER, font_size=44).move_to((a + b) / 2 + np.array([.5, .15, 0])), led[1])
        t.at("The angle between them", self._ell(o[:2], 1.5, 1.5, OKAY, 4, 0, 32), MathTex(r"\Delta i", color=OKAY, font_size=40).move_to(o + np.array([2.0, .55, 0])), led[2])

    def p_plane_2(self, t):
        self.steps(t, (("", eq(r"\Delta v = 2\,v\,\sin\frac{\Delta i}{2}", size=66, color=AMBER, cap="Circular orbit, same speed")), ("For an angle of", callout("Velocity change equals the orbital speed", ERR, 28, head="60°")), ("Even small changes are", callout("Expensive in a low orbit", CYAN, 28, head="Small changes"))), gap=0.7)

    def p_plane_3(self, t):
        v = speed(WORK, WORK)
        a, b = third(v, v, 1), third(v, v, .1)
        assert round(a) == 132 and round(b) == 13 and round(a / 33) == 4
        tab = self._table(["Orbit at 560 km", "Velocity change"], [["Altitude +60 km", "33 m/s"], ["Inclination 1°", "132 m/s"], ["Inclination 0.1°", "13 m/s"]], align="lr", size=30, dy=1.0, width=11.6, colors={0: OKAY, 1: ERR, 2: AMBER}, at=(-5.8, 2.2))
        self.show([tab.head])
        t.at("one degree of inclination", tab.r[1])
        t.at("This is four times", tab.r[0])
        t.at("An error of only", tab.r[2])

    def p_plane_4(self, t):
        a, b = (third(speed(r, HALF), speed(r, HALF), 6) for r in (PERI, GEO))
        assert round(a) == 1067 and round(b) == 168
        s = 3.6 / GEO
        o = np.array([-2.1, -.35])
        led = self.ledger(self.TXT, callout("1067 m/s", ERR, 28, head="Lowest point, 10.2 km/s"), callout("168 m/s", OKAY, 28, head="Highest point, 1.6 km/s"), callout("Change of 6°", CYAN, 28, head="Transfer orbit"), gap=0.6)
        assert round(speed(PERI, HALF) / 1e3, 1) == 10.2 and round(APO / 1e3, 1) == 1.6
        self.show([self._earth(o, RE * s), self._ell(o, PERI * s, GEO * s, CYAN, 5), led[2]])
        t.at("costs more than one", Dot([o[0] + PERI * s, o[1], 0], .13, color=ERR), led[0])
        t.at("but only one hundred", Dot([o[0] - GEO * s, o[1], 0], .13, color=OKAY), led[1])

    def p_plane_5(self, t):
        o = np.array([-3.4, -.35, 0])
        led = self.ledger(self.TXT, callout("Same point before and after", CYAN, 28, head="Position"), callout("Must lie on both orbits", AMBER, 28, head="Point of the burn"), callout("At a node", OKAY, 28, head="Only inclination"), gap=0.6)

        def ring(i, c):
            n = np.linspace(0, 2 * np.pi, 161)
            x = np.array([np.cos(n), np.sin(n) * np.cos(i * DEG), np.sin(n) * np.sin(i * DEG)]) * 2.35
            z = np.array([x[0], .32 * x[1] + .95 * x[2]])
            return VMobject(color=c, stroke_width=4).set_points_as_corners([o + np.array([p, q, 0]) for p, q in z.T])
        self.show([self._earth(o[:2], .8), ring(0, FAINT), label("equator", DIM, 22).move_to(o + np.array([0, -1.15, 0])), ring(25, CYAN), ring(45, OKAY), led[0]])
        t.at("so this point must", led[1])
        t.at("the old and the", Dot(o + RIGHT * 2.35, .14, color=AMBER), Dot(o + LEFT * 2.35, .14, color=AMBER), label("node", AMBER, 24).move_to(o + np.array([2.95, 0, 0])), led[2])

    def p_plane_6(self, t):
        self.steps(t, (("", label("Ways to avoid the burn", CYAN, 28, weight="BOLD")), ("The launcher can deliver", callout("Direct delivery into the correct plane", OKAY, 28, head="Launcher")), ("The satellite waits at", callout("Different altitude, flattening of the Earth rotates the orbit", AMBER, 28, head="Ascending node (module 4)"))), gap=0.7)

    def p_plane_7(self, t):
        self.steps(t, (("", callout("Rotation of the velocity vector", CYAN, 29)), ("Its cost is proportional", callout("Cost proportional to the speed and to small angles", AMBER, 29)), ("Change the plane at", callout("Slowest point, natural drift, no large changes low", OKAY, 29))), self.KEY, 0.7)

    # -- 7 combined -----------------------------------------------------------------------------------------------------------
    def p_comb_1(self, t):
        self.steps(t, (("", callout("New altitude and new plane", CYAN, 28, head="Mission")), ("the satellite must be", bullet("Accelerate to the circular speed", size=28)), ("and its velocity must", bullet("Rotate the velocity", size=28)), ("Both can be done", callout("Always less than two separate burns", OKAY, 28, head="One combined burn"))), gap=0.6)

    def p_comb_2(self, t):
        o = np.array([-6.2, -1.6, 0])
        a, b = self._tri(APO / CIRC, 1, 22, o, 5.9)
        led = self.ledger(self.TX, callout("Different lengths", CYAN, 28, head="Present and required"), callout("Law of cosines", AMBER, 28, head="Third side"), callout("Shorter than any detour", OKAY, 28, head="Combined burn"), gap=0.6)
        self.show([arrow2(o, a, CYAN, 6), label("present", CYAN, 25).move_to((o + a) / 2 + DOWN * .35), arrow2(o, b, OKAY, 6), label("required", OKAY, 25).move_to((o + b) / 2 + np.array([-.4, .45, 0])), led[0]])
        t.at("The law of cosines", arrow2(a, b, AMBER, 6), MathTex(r"\Delta\mathbf v", color=AMBER, font_size=44).move_to((a + b) / 2 + np.array([.45, -.2, 0])), led[1])
        t.at("This side is shorter", eq(r"\Delta v^2 = v_1^2 + v_2^2 - 2\,v_1 v_2\cos\Delta i", size=40, color=AMBER)(7.5).move_to([-6.2, -2.65, 0], aligned_edge=LEFT), led[2])

    def p_comb_3(self, t):
        c, p = CIRC - APO, third(APO, APO, 6)
        assert [round(x) for x in (c, p, c + p, BOTH)] == [1472, 168, 1640, 1490], (c, p, BOTH)
        tab = self._table(["Highest point, inclination 6°", "Velocity change"], [["Circular orbit", "1472 m/s"], ["Plane change", "168 m/s"], ["Sum of two burns", "1640 m/s"], ["One combined burn", "1490 m/s"]], align="lr", size=30, dy=.95, width=12.4, colors={0: CYAN, 1: AMBER, 2: ERR, 3: OKAY}, at=(-6.2, 2.2))
        self.show([tab.head])
        t.at("Making the orbit circular", tab.r[0])
        t.at("and the separate plane", tab.r[1], tab.r[2])
        t.at("The combined burn requires", tab.r[3])

    def p_comb_4(self, t):
        a, b = fuel(CIRC - APO + third(APO, APO, 6), 320, 1800), fuel(BOTH, 320, 1800)
        x = 320 * G0 * np.log(1 + (a - b) / 1800)
        assert round(BOTH - CIRC + APO) == 18 and round(a - b) == 141 and round(x) == 237, (a, b, x)
        self.steps(t, (("", callout("Only 18 m/s in addition", OKAY, 28, head="Cost of the plane change")), ("the combined burn saves", callout("141 kg for a dry mass of 1800 kg", AMBER, 28, head="Saved propellant")), ("the same propellant gives", callout("237 m/s for station keeping", CYAN, 28, head="In the geostationary orbit"))), gap=0.7)

    def p_comb_5(self, t):
        self.steps(t, (("", label("Plane change in the first burn", CYAN, 28, weight="BOLD")), ("The optimum places about", callout("5 to 10 % of the angle in the first burn", AMBER, 28, head="Optimum")), ("In the examples of", callout("5 to 62 m/s", OKAY, 28, head="Saving in the examples of Vallado")), ("For large angles", callout("Transfer with a far point can be cheaper", CYAN, 28, head="Large angles"))), gap=0.36)

    def p_comb_6(self, t):
        self.steps(t, (("", eq(r"\Delta\mathbf v = \mathbf v_{\mathrm{required}} - \mathbf v_{\mathrm{present}}", size=58, color=AMBER, cap="Burn as a vector")), ("First determine the velocity", bullet("1  Required velocity at the same position", size=28)), ("Then subtract the present", bullet("2  Subtract the present velocity", size=28)), ("This rule is valid", callout("Valid for every manoeuvre", OKAY, 28))), gap=0.6)

    def p_comb_7(self, t):
        d = CIRC * np.array([np.cos(6 * DEG), np.sin(6 * DEG)]) - np.array([APO, 0])
        assert round(np.degrees(np.arctan2(d[1], d[0]))) == 12
        self.steps(t, (("", callout("12° away from the velocity", AMBER, 28, head="Direction of the thrust in the example")), ("The satellite must turn", bullet("Turn the engine before the burn", size=28)), ("and the coordinate system", bullet("Agree the coordinate system with the attitude control", size=28)), ("A wrong sign or", callout("Wrong sign or frame: loss of the mission", ERR, 28))), gap=0.6)

    def p_comb_8(self, t):
        self.steps(t, (("", callout("Combine plane and speed whenever possible", CYAN, 29)), ("The velocity change is", callout("Required minus present velocity vector", AMBER, 29)), ("Its magnitude determines", callout("Magnitude: propellant. Direction: attitude", OKAY, 29))), self.KEY, 0.7)

    # -- 8 budget -------------------------------------------------------------------------------------------------------------
    def p_budget_1(self, t):
        self.steps(t, (("", callout("All velocity changes of a mission in one table", CYAN, 28, head="Budget")), ("It starts with the", callout("Separation from the launcher to disposal", OKAY, 28, head="Period")), ("For each manoeuvre", callout("Nominal value, assumption, margin", AMBER, 28, head="Entries"))), gap=0.7)

    def p_budget_2(self, t):
        v = speed(WORK, WORK)
        near = sum(chain(alt(555), WORK)[0]) + third(v, v, .1)
        down = v - speed(WORK, (WORK + PERI) / 2)
        assert round(near) == 16 and round(down) == 87 and sum(x for _, x in ITEMS) == 186, (near, down)
        tab = self._table(["Earth observation satellite", "m/s"], [*[[a, str(b)] for a, b in ITEMS], ["Sum", "186"]], align="lr", size=28, dy=.68, width=11.0, colors={0: CYAN, 1: CYAN, 2: AMBER, 3: AMBER, 4: ERR, 5: OKAY}, at=(-5.5, 2.35))
        self.show([tab.head])
        t.at("The correction of the", tab.r[0])
        t.at("and raising the orbit", tab.r[1])
        t.at("We assume forty-five", tab.r[2])
        t.at("and five for collision", tab.r[3])
        t.at("Lowering the orbit at", tab.r[4])
        t.at("The sum is", tab.r[5])

    def p_budget_3(self, t):
        self.steps(t, (("", callout("87 m/s, perigee at 250 km", ERR, 28, head="Largest entry: disposal")), ("This propellant must be", callout("Reserved until the end of the mission", AMBER, 28, head="Propellant")), ("An operator who uses", callout("Longer mission: disposal isn't possible any more", CYAN, 28))), gap=0.7)

    def p_budget_4(self, t):
        a, b = (fuel(186 * 1.1, x, 180) for x in (220, 1500))
        assert round(186 * 1.1) == 205 and round(a, 1) == 17.9 and round(b, 1) == 2.5 and round(181 * 186 * 1.1 / .015 / 86400) in (28, 29)
        tab = self._table(["205 m/s, dry mass 180 kg", "Propellant", "Operation"], [["Chemical, 220 s, 10 N", "17.9 kg", "1 hour"], ["Electric, 1500 s, 15 mN", "2.5 kg", "28 days"]], align="lrr", size=29, dy=1.0, width=12.6, colors={0: CYAN, 1: OKAY}, at=(-6.3, 1.3))
        assert round(189 * 204.6 / 10 / 3600, 1) == 1.1
        self.show([callout("186 m/s + 10 % = 205 m/s", AMBER, 28)(12.6).move_to([0, 2.0, 0])])
        t.at("For a dry mass", tab.head)
        t.at("this requires about eighteen", tab.r[0])
        t.at("The electric thruster needs", tab.r[1])

    def p_budget_5(self, t):
        v = speed(WORK, WORK)
        down = v - speed(WORK, (WORK + PERI) / 2)
        low = 2 / (2 / WORK - (v - .99 * down) ** 2 / MU) - WORK
        assert round((low - PERI) / 1e3) == 3 and round(down * np.sin(DEG), 1) == 1.5 and down * (1 - np.cos(DEG)) < .02
        tab = self._table(["Error of the disposal burn", "Effect"], [["1 % too small", "perigee 3 km too high"], ["Direction wrong by 1°", "1.5 m/s sideways"]], align="ll", size=30, dy=1.0, width=12.4, colors={0: AMBER, 1: CYAN}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("If the disposal burn", tab.r[0])
        t.at("If its direction is", tab.r[1])
        t.at("quantifies such errors", callout("Monte Carlo analysis", OKAY, 28, head="Lecture 8.5")(12.4).move_to([0, -1.9, 0]))

    def p_budget_6(self, t):
        self.steps(t, (("", label("Easily forgotten", ERR, 28, weight="BOLD")), ("The attitude control needs", bullet("Attitude control with thrusters", size=28)), ("A small amount remains", bullet("Residuals in the tank and in the pipes", size=28)), ("Leakage and the uncertainty", bullet("Leakage, uncertainty of the remaining propellant", size=28)), ("They are usually given", callout("Given as masses, not as velocity changes", CYAN, 28))), gap=0.45)

    def p_budget_7(self, t):
        b = [node(s, 2.95, 1.2, c, at=(x, .9, 0), size=23) for s, c, x in (("Manoeuvre", CYAN, -5.1), ("Orbit determination", AMBER, -1.7), ("Thruster model", AMBER, 1.7), ("Budget", OKAY, 5.1))]
        z = [np.array(p) for p in ((5.1, .25, 0), (5.1, -.7, 0), (-5.1, -.7, 0), (-5.1, .27, 0))]
        self.show([b[0]])
        t.at("the orbit determination shows", link(b[0], b[1]), b[1])
        t.at("The thruster model is", link(b[1], b[2]), b[2])
        t.at("and the budget is", link(b[2], b[3]), b[3])
        t.at("The remaining lifetime is", VMobject(color=OKAY, stroke_width=3).set_points_as_corners(z[:3]), arrow2(z[2], z[3], OKAY, 3), callout("Remaining lifetime follows from this process", CYAN, 28)(12.9).move_to([0, -1.9, 0]))

    def p_budget_8(self, t):
        self.steps(t, (("", label("Numerical simulation", CYAN, 28, weight="BOLD")), ("It uses the real", bullet("Real thrust and mass, flattening of the Earth, atmosphere", size=28)), ("Compare the orbit after", bullet("Compare with the impulsive solution", size=28)), ("Differences must be explained", callout("Explain differences: burn duration or disturbance", AMBER, 28))), gap=0.65)

    def p_budget_9(self, t):
        self.steps(t, (("", callout("Each manoeuvre with assumption and margin", CYAN, 29)), ("Include the disposal from", callout("Include the disposal from the beginning", ERR, 29)), ("Convert the sum into", callout("Mass, burn durations, update after each manoeuvre", OKAY, 29))), self.KEY, 0.7)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Instant change of the velocity vector", CYAN, 28, head="Impulsive model")), ("It is valid for", callout("Short burns", OKAY, 28, head="Valid for")), ("The rocket equation converts", callout("Propellant mass grows exponentially", AMBER, 28, head="Rocket equation"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Two circular orbits in one plane", CYAN, 28, head="Transfer")), ("the Hohmann transfer is", callout("Cheapest solution with two burns", OKAY, 28, head="Hohmann transfer")), ("Three burns are only", callout("Very large ratios of the radii, large plane changes", AMBER, 28, head="Three burns"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", callout("Where the satellite is slow, combined with the speed", CYAN, 28, head="Plane change")), ("The burn vector is", callout("Required minus present velocity", AMBER, 28, head="Burn vector")), ("It also defines the", callout("Defines the attitude", OKAY, 28))), gap=0.7)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Transfers, plane change, burn vectors", CYAN, 28, head="Lesson")), ("and you compare two", bullet("Two ways to the geostationary orbit", size=28)), ("The next lecture treats", callout("Transfer between two positions in a given time", OKAY, 28, head="Lecture 8.2: Lambert's problem"))), gap=0.7)
