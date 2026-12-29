"""m03.L4 Reference frames and time systems: the pictures (script: L4_frames_and_time.script.md)."""

from math import trunc

from adcs_academy.lecture_land import LAND_OUTLINES
from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
MU, RE, W = 3.986004418e14, 6378137.0, 7.292115e-5
F = 1 / 298.257223563                                                      # WGS-84
E2, RP = F * (2 - F), RE * (1 - F)
R = RE + 550e3                                                             # low orbit of the examples
V = np.sqrt(MU / R)
YEAR, LEAP, NUMBER = 367 * 2027, -trunc(7 * 2027 / 4 + 7 * trunc(15 / 12) / 4), trunc(275 * 6 / 9)
JD = YEAR + LEAP + NUMBER + 15 + 1721013.5 + (8 + 20 / 60) / 24            # 15 June 2027, 08:20
TC = (JD - 2451545) / 36525
SEC = 67310.54841 + (876600 * 3600 + 8640184.812866) * TC + 0.093104 * TC ** 2 - 6.2e-6 * TC ** 3
TH = (SEC % 86400) / 240 * D
PREC = 50 / 3600 * D * (JD - 2451545) / 365.25
assert round(JD, 3) == 2461571.847 and round(TC, 4) == 0.2745 and round(np.degrees(TH), 1) == 28.4
VE, GR, IN, EF = AMBER, OKAY, CYAN, OKAY                                   # vernal equinox, Greenwich, inertial, Earth-fixed


def polar(r, a, o=(0, 0)):
    return np.array([o[0] + r * np.cos(a), o[1] + r * np.sin(a), 0.0])


def geocentric(lat):
    return np.arctan((1 - E2) * np.tan(lat))


def meridian_radius(lat):
    return RE / np.sqrt(1 - E2 * np.sin(lat) ** 2)


class Lecture(ProLecture):

    O = (-3.35, -0.35)
    TX = (1.4, 6.75, -3.0, 2.3)

    # -- helpers ----------------------------------------------------------------------------------------------------
    def _earth(self, rad=1.5, turn=0.0, o=None):
        """The Earth seen from the north, with the land masses of the northern hemisphere."""
        o = o or self.O
        g = VGroup(Circle(radius=rad, stroke_color="#3d6f9e", stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to([*o, 0]))
        for P in LAND_OUTLINES:
            P = np.array(P, float)
            if P[:, 1].max() < 5:
                continue
            lon, lat = np.unwrap(np.radians(P[:, 0])), np.radians(np.clip(P[:, 1], 0, 90))
            t = np.linspace(0, len(P) - 1, 4 * len(P))
            lon, lat = np.interp(t, np.arange(len(P)), lon), np.interp(t, np.arange(len(P)), lat)
            m = Polygon(*[polar(rad * np.cos(b), a + turn, o) for a, b in zip(lon, lat)], stroke_width=0, fill_color="#2f6f8f", fill_opacity=0.8)
            m.audit_ok = True
            g.add(m)
        return g

    def _ray(self, a, r, color, name=None, r0=0.0, o=None, sw=5, size=34, out=0.35):
        o = o or self.O
        g = VGroup(arrow2(polar(r0, a, o), polar(r, a, o), color, sw))
        if name:
            g.add((MathTex(name, font_size=size, color=color) if "\\" in name or len(name) < 3 else label(name, color, 22)).move_to(polar(r + out, a, o)))
        return g

    def _arc(self, a0, a1, r, color, name=None, o=None, size=36, out=0.3):
        o = o or self.O
        g = VGroup(Arc(radius=r, start_angle=a0, angle=a1 - a0, arc_center=[*o, 0], color=color, stroke_width=5))
        if name:
            g.add(MathTex(name, font_size=size, color=color).move_to(polar(r + out, (a0 + a1) / 2, o)))
        return g

    def _ellipse(self, lat=45 * D, f=0.35, a=2.7, o=(-6.1, -2.7), h=0.0):
        """A quarter of the ellipsoid, far too flat. .P point on the surface, .n normal, .K foot of the normal on the z axis."""
        e2 = f * (2 - f)
        g = VGroup()
        g.o, g.a, g.b = np.array([*o, 0.0]), a, a * (1 - f)
        q = np.linspace(0, PI / 2, 90)
        g.cur = VMobject(color="#3d6f9e", stroke_width=5).set_points_as_corners([g.o + np.array([a * np.cos(x), g.b * np.sin(x), 0]) for x in q])
        g.ax = VGroup(arrow2(g.o, g.o + (a + 0.6) * RIGHT, DIM, 3), arrow2(g.o, g.o + (g.b + 1.2) * UP, DIM, 3), MathTex(r"\hat{\mathbf z}", font_size=32, color=DIM).move_to(g.o + (g.b + 1.2) * UP + 0.3 * RIGHT), label("equator", DIM, 21).move_to(g.o + (a + 0.2) * RIGHT + 0.3 * DOWN))
        N = a / np.sqrt(1 - e2 * np.sin(lat) ** 2)
        g.n = np.array([np.cos(lat), np.sin(lat), 0])
        g.P = g.o + np.array([N * np.cos(lat), N * (1 - e2) * np.sin(lat), 0])
        g.E = g.P - g.n * N * (1 - e2)                                     # crossing of the normal with the equatorial plane
        g.K = g.P - g.n * N
        return g

    # -- introduction ---------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 3   Orbital mechanics   |   Lecture 4", CYAN, 25), para("Reference frames and time systems", 6.6, 42, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.6, 0], aligned_edge=LEFT)
        q = eq(r"\mathbf r_{E} = R_3(\theta)\,\mathbf r_{I}", size=54, color=AMBER)(6).move_to([CX0, -1.2, 0], aligned_edge=LEFT)
        o = (3.7, -0.4)
        self.show([head, self._earth(1.55, TH, o), self._ray(0, 2.4, VE, r"\hat{\mathbf x}_I", 0, o), self._ray(PI / 2, 2.4, VE, r"\hat{\mathbf y}_I", 0, o)])
        t.at("the time systems", self._ray(TH, 2.4, GR, r"\hat{\mathbf x}_E", 0, o), self._ray(TH + PI / 2, 2.4, GR, r"\hat{\mathbf y}_E", 0, o), self._arc(0, TH, 1.9, INK, None, o))
        t.at("only together with", q)

    def p_open_2(self, t):
        tab = Table(["User", "Frame"], [["Orbit propagator", "Inertial"], ["Receiver, ground station, map", "Fixed to the Earth"], ["Attitude control", "Moves with the satellite"]], align="ll", size=29, dy=1.0, width=12.0, colors={0: IN, 1: EF, 2: AMBER}).move_to([-6.0, 1.9, 0], aligned_edge=UP + LEFT)
        self.show([tab.head, tab.r[0]])
        t.at("A navigation receiver", tab.r[1])
        t.at("The attitude control uses", tab.r[2])

    def p_open_3(self, t):
        assert round(18 * V / 1e3) == 137
        self.steps(t, (("", callout("Correct orbit, correct magnitude, wrong place", ERR, 30, head="Typical integration error")), ("A mistake of eighteen seconds", eq(r"18\ \mathrm s \cdot 7.6\ \mathrm{km/s} = 137\ \mathrm{km}", size=58, color=AMBER, cap="Error of 18 seconds, low orbit"))), gap=0.9)

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("In this lecture", CYAN, 27, weight="BOLD"), bullet("Rotation about one axis"), bullet("Size of the neglected terms"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Described, not derived", CYAN, 27, weight="BOLD"), bullet("Precession"), bullet("Nutation"), bullet("Polar motion"))
        self.show([a[0]])
        t.at("It is a rotation", a[1])
        t.at("The complete transformation", *b)
        t.at("One section gives", a[2])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        t.at("the time scales and", rows[0], rows[1])
        t.at("Then we define", rows[2])
        t.at("rotate positions", rows[3], rows[4])
        t.at("A section on the limits", rows[5])
        t.at("geodetic coordinates", rows[6])
        t.at("local orbital frames", rows[7])

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("compute the Julian date", bullet("Compute the Julian date and the rotation angle of the Earth", size=28)), ("transform a state", bullet("Transform a state into the Earth-fixed frame", size=28)), ("convert a position", bullet("Convert a position into latitude, longitude, height", size=28)), ("build the local", bullet("Build the local orbital frames", size=28)), ("estimate the error", bullet("Estimate the error of the simplified model", size=28))), self.WIDE, 0.42)

    # -- 1 time scales --------------------------------------------------------------------------------------------------------
    def p_time_1(self, t):
        self.steps(t, (("", label("Atomic time", CYAN, 28, weight="BOLD")), ("The S I second", eq(r"1\ \mathrm s = 9\,192\,631\,770\ \text{periods (caesium-133)}", size=46, cap="SI second")), ("International Atomic Time", callout("Count of SI seconds", CYAN, 29, head="TAI, International Atomic Time")), ("It is uniform", callout("Uniform, independent of the Earth", OKAY, 29))), gap=0.6)

    def p_time_2(self, t):
        o = (-3.4, -0.3)
        led = self.ledger(self.TX, callout("Observed rotation of the Earth", AMBER, head="UT1"), callout("Not uniform", ERR, head="Rate"), callout("An angle in the unit of time", CYAN, head="Meaning"), gap=0.6)
        self.show([self._earth(1.9, 0.4, o), self._arc(0.3, 1.5, 2.3, AMBER, None, o), arrow2(polar(2.3, 1.45, o), polar(2.3, 1.6, o), AMBER, 5)])
        t.at("The time scale U T one", led[0])
        t.at("The rotation isn't", led[1])
        t.at("It is an angle", led[2])

    def p_time_3(self, t):
        x = np.linspace(0, 10, 201)
        y = np.where(x < 3.7, 0.45 - 0.24 * x, np.where(x < 7.8, 0.45 - 0.24 * (x - 3.7) + 0.02, 0.45 - 0.24 * (x - 7.8)))
        jumps = [0, 75, 157, 201]
        p = Plot(self.FIG, (0, 10), (-1.2, 1.2), "Time", "UT1 − UTC, s", [], [-0.9, 0, 0.9])
        led = self.ledger(self.TXT, callout("Atomic seconds", CYAN, head="Unit"), callout("Leap seconds keep UTC within 0.9 s of UT1", AMBER, head="Correction"), callout("Civil time, ground systems", INK, head="Use"), gap=0.55)
        self.show([p, label("Principle", DIM, 22).move_to([-2.9, 2.0, 0])])
        t.at("It has atomic seconds", led[0])
        t.at("leap seconds are inserted", *[p.line(x[a:b], y[a:b], AMBER, 5) for a, b in zip(jumps, jumps[1:])], led[1])
        t.at("Civil time and", led[2])

    def p_time_4(self, t):
        self.steps(t, (("", eq(r"\mathrm{TAI} - \mathrm{UTC} = \text{whole number of seconds}", size=48)), ("it is thirty-seven", eq(r"\mathrm{TAI} - \mathrm{UTC} = 37\ \mathrm s", size=64, color=AMBER, cap="End of 2026")), ("It has to be taken", callout("Table of leap seconds: configuration item of the software", CYAN, 28))), gap=0.9)

    def _scales(self):
        """The four time scales as parallel lines: the same instant has another reading on each."""
        g = VGroup()
        x = lambda s: -3.2 + s * 0.123                                                            # noqa: E731
        g.rows = []
        for y, name, s, c in ((1.7, "UTC", 0, INK), (0.6, "GPS time", 18, AMBER), (-0.5, "TAI", 37, CYAN), (-1.6, "TT", 69.184, C2)):
            r = VGroup(label(name, c, 27, weight="BOLD").move_to([-6.2, y, 0], aligned_edge=LEFT), Line([-3.4, y, 0], [6.4, y, 0], color=FAINT, stroke_width=3), Dot([x(s), y, 0], 0.11, color=c))
            r.x, r.y = x(s), y
            g.rows.append(r)
        return g.rows

    def _gap(self, a, b, s, y, color):
        m = VGroup(DashedLine([a.x, a.y, 0], [a.x, y, 0], color=color, stroke_width=2), arrow2(np.array([a.x, y, 0]), np.array([b.x, y, 0]), color, 4), DashedLine([b.x, y, 0], [b.x, b.y, 0], color=color, stroke_width=2))
        return VGroup(m, label(s, color, 24).move_to([(a.x + b.x) / 2, y + 0.27, 0]))

    def p_time_5(self, t):
        assert 37 - 19 == 18
        self.sc = r = self._scales()
        self.show([r[0], r[1], r[2]])
        t.at("Its difference to atomic", self._gap(r[1], r[2], "19 s, constant", 0.05, OKAY))
        t.at("it is eighteen seconds", self._gap(r[0], r[1], "18 s, now", 1.05, AMBER))

    def p_time_6(self, t):
        r = self.sc
        t.at("Terrestrial Time", r[3])
        t.at("It is ahead of", self._gap(r[2], r[3], "32.184 s", -1.05, C2))
        t.at("The epoch J two", callout("Epoch J2000 is defined in TT", C2, 26)(9.0).move_to([0, -2.65, 0]))

    def p_time_7(self, t):
        assert round(W * RE) == 465 and 400 < 0.9 * W * RE < 425
        self.steps(t, (("", eq(r"\mathrm{UT1} \approx \mathrm{UTC}", size=60, color=AMBER, cap="Assumption of the course")), ("The surface of the", eq(r"\omega\,R = 465\ \mathrm{m/s}", size=52, cap="Speed of the surface at the equator")), ("so the position", eq(r"0.9\ \mathrm s \cdot 465\ \mathrm{m/s} \approx 420\ \mathrm m", size=52, color=ERR, cap="Largest error on the ground"))), gap=0.65)

    def p_time_8(self, t):
        c = node("Flight software\nGPS time", 3.6, 1.5, AMBER, at=(0, 0.6, 0), size=26)
        a = node("Operators\nUTC", 2.9, 1.5, CYAN, at=(-5.0, 0.6, 0), size=26)
        b = node("Frame transformation\nUT1", 3.6, 1.5, GR, at=(4.9, 0.6, 0), size=26)
        self.show([c])
        t.at("The conversion to U T C", link(c, a), a)
        t.at("the conversion to U T one", link(c, b), b)
        t.at("A leap second then", callout("A leap second doesn't disturb filters and controllers", OKAY, 28)(11.6).move_to([0, -2.0, 0]))

    def p_time_9(self, t):
        self.steps(t, (("", callout("Uniform", CYAN, 29, head="TAI")), ("U T one is the", callout("Rotation of the Earth", AMBER, 29, head="UT1")), ("U T C connects", callout("Atomic seconds with leap seconds", INK, 29, head="UTC")), ("Every time stamp", note("Every time stamp needs the name of its time scale.", INK, 27))), self.KEY, 0.4)

    # -- 2 Julian date -----------------------------------------------------------------------------------------------------------
    def p_jd_1(self, t):
        self.steps(t, (("", callout("Different months, leap years", ERR, 29, head="Calendar date")), ("The Julian date solves", callout("Days since 1 January 4713 BC, 12:00", OKAY, 29, head="Julian date (JD)")), ("A time interval is", eq(r"\Delta t = \mathrm{JD}_2 - \mathrm{JD}_1", size=56, color=AMBER))), gap=0.7)

    def p_jd_2(self, t):
        q = [eq(s, size=44)(13) for s in (r"\mathrm{JD} = 367\,Y - \mathrm{INT}\left\{\tfrac74\left[Y + \mathrm{INT}\left(\tfrac{M + 9}{12}\right)\right]\right\}", r"+\ \mathrm{INT}\left(\tfrac{275\,M}{9}\right) + D + 1\,721\,013.5", r"+\ \frac{h + m/60 + s/3600}{24}")]
        for m, x, y in zip(q, (-6.0, -4.75, -4.75), (1.6, 0.45, -0.75)):
            m.move_to([x, y, 0], aligned_edge=LEFT)
        c = [callout(s, k, 25)(w).move_to([x, -2.35, 0]) for s, k, w, x in (("Years with leap days", CYAN, 3.9, -4.6), ("Months and days", OKAY, 3.9, 0), ("Fraction of the day", AMBER, 3.9, 4.6))]
        self.show(q)
        t.at("The first two terms", q[0].animate.set_color(CYAN), c[0])
        t.at("The third term counts", q[1].animate.set_color(OKAY), c[1])
        t.at("The last term is", q[2].animate.set_color(AMBER), c[2])

    def p_jd_3(self, t):
        assert (YEAR, LEAP, NUMBER) == (743909, -3549, 183)
        tab = Table(["15 June 2027, 08:20", "Days"], [["Years", "743 909"], ["Leap days", "−3 549"], ["Months", "183"], ["Day and constant", "1 721 028.5"], ["Fraction of the day", "0.347"], ["Julian date", "2 461 571.847"]], align="lr", size=28, dy=0.72, width=10.4, colors={5: AMBER}).move_to([-5.2, 2.4, 0], aligned_edge=UP + LEFT)
        assert round(YEAR + LEAP + NUMBER + 1721028.5 + 0.347, 3) == 2461571.847
        self.show([tab.head])
        t.at("The year terms are", tab.r[0])
        t.at("minus three thousand", tab.r[1])
        t.at("The month term is", tab.r[2], tab.r[3], tab.r[4])
        t.at("The result is", tab.r[5])

    def p_jd_4(self, t):
        y = 0.6
        x = [-5.5, -1.8, 1.9, 5.6]
        g = VGroup(Line([-6.4, y, 0], [6.4, y, 0], color=INK, stroke_width=4), *[Line([a, y - 0.15, 0], [a, y + 0.15, 0], color=INK, stroke_width=4) for a in x])
        nm = VGroup(*[label(s, DIM, 24).move_to([a, y - 0.45, 0]) for a, s in zip(x, ("00:00", "12:00", "00:00", "12:00"))])
        up = VGroup(*[label(s, c, 25).move_to([a, y + 0.55, 0]) for a, s, c in zip(x, ("…570.5", "…571.0", "…571.5", "…572.0"), (ERR, CYAN, ERR, CYAN))])
        self.show([g, nm, label("Julian date", DIM, 23).move_to([-5.5, y + 1.15, 0]), up[1], up[3]])
        t.at("A date at midnight", up[0], up[2])
        t.at("The Modified Julian Date", eq(r"\mathrm{MJD} = \mathrm{JD} - 2\,400\,000.5", size=52, color=AMBER, cap="Modified Julian Date: starts at midnight")(9).move_to([0, -1.8, 0]))

    def p_jd_5(self, t):
        self.steps(t, (("", eq(r"\mathrm{J2000.0} = 2\,451\,545.0", size=56, cap="1 January 2000, 12:00 TT")), ("The models for the", eq(r"T = \frac{\mathrm{JD} - 2\,451\,545.0}{36\,525}", size=62, color=AMBER, cap="Julian centuries since J2000"))), gap=0.9)

    def p_jd_6(self, t):
        d, s = np.spacing(JD) * 86400, float(np.spacing(np.float32(JD)))
        assert round(d * 1e6) == 40 and s == 0.25 and round(d * V, 1) == 0.3
        tab = Table(["Number format", "Spacing", "Motion in low orbit"], [["Double precision", "40 µs", "0.3 m"], ["Single precision", "0.25 days", "—"]], align="lrr", size=29, dy=1.1, width=12.4, colors={0: OKAY, 1: ERR}).move_to([-6.2, 1.6, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("A double-precision number", tab.r[0][0], tab.r[0][1])
        t.at("A satellite in low", tab.r[0][2], *tab.r[0][3:])
        t.at("With single precision", tab.r[1])

    def p_jd_7(self, t):
        self.steps(t, (("", callout("Whole day + fraction of the day", CYAN, 30, head="Date in two parts")), ("Another solution is", callout("Seconds since the mission epoch", CYAN, 30, head="Counter")), ("Flight software normally", callout("Integers: constant resolution during the mission", OKAY, 30, head="Flight software"))), gap=0.6)

    def p_jd_8(self, t):
        self.steps(t, (("", callout("Continuous count of days, starts at noon", CYAN, 30, head="Julian date")), ("The time argument", eq(r"T = \frac{\mathrm{JD} - 2\,451\,545.0}{36\,525}", size=58, color=AMBER))), self.KEY, 0.8)

    # -- 3 sidereal time -----------------------------------------------------------------------------------------------------------
    def _days(self):
        """The Earth on two consecutive days, far too large an angle along the orbit."""
        o, a = (-5.6, -0.3), 32 * D
        sun = VGroup(Circle(radius=0.42, color=AMBER, fill_color=AMBER, fill_opacity=0.9, stroke_width=0).move_to([*o, 0]), label("Sun", AMBER, 22).move_to([o[0], o[1] - 0.75, 0]))
        orb = Arc(radius=4.6, start_angle=-28 * D, angle=70 * D, arc_center=[*o, 0], color=DIM, stroke_width=3)
        p = [polar(4.6, x, o)[:2] for x in (-14 * D, -14 * D + a)]
        return o, a, sun, orb, p

    def p_sid_1(self, t):
        o, a, sun, orb, p = self._days()
        led = self.ledger((2.4, 6.75, -3.0, 2.3), callout("Angle to the inertial frame, not to the Sun", CYAN, head="Required"), callout("Angle along the orbit exaggerated", DIM, 24), gap=0.8)
        k = [PI - 14 * D, PI - 14 * D + a]                                  # towards the Sun
        e = [Circle(radius=0.62, stroke_color="#3d6f9e", stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to([*q, 0]) for q in p]
        self.show([sun, orb, e[0], led[0]])
        t.at("because the Earth moves", e[1], led[1])
        t.at("From one noon to", arrow2(polar(0, 0, p[0]), polar(1.05, k[0], p[0]), OKAY, 5), arrow2(polar(0, 0, p[1]), polar(1.05, k[1], p[1]), OKAY, 5))
        t.at("a little more than", DashedLine(polar(0, 0, p[1]), polar(1.05, k[0], p[1]), color=ERR, stroke_width=4), self._arc(k[0], k[1], 0.85, ERR, None, tuple(p[1])))

    def p_sid_2(self, t):
        assert round(360 * (86400 / 86164.0905 - 1)) == 1
        tab = Table(["Day", "Reference", "Length"], [["Sidereal day", "Stars", "23 h 56 min 4 s"], ["Solar day", "Sun", "24 h"]], align="llr", size=30, dy=1.1, width=11.6, colors={0: CYAN, 1: AMBER}).move_to([-5.8, 1.9, 0], aligned_edge=UP + LEFT)
        self.show([tab.head, tab.r[0]])
        t.at("The solar day of", tab.r[1])
        t.at("A simulation that", callout("One revolution in 24 h: 1° error after one day", ERR, 28)(11.6).move_to([0, -2.1, 0]))

    def p_sid_3(self, t):
        led = self.ledger(self.TX, callout("Mean vernal equinox", VE, head="Start: inertial x axis"), callout("Greenwich meridian", GR, head="End"), callout("Positive towards the east", INK, head="Greenwich Mean Sidereal Time"), gap=0.6)
        a = 50 * D
        self.show([self._earth(1.75, a), label("View from the north", DIM, 21).move_to([-3.35, -3.0, 0])])
        t.at("It starts at the", self._ray(0, 2.6, VE, r"\hat{\mathbf x}_I"), led[0])
        t.at("ends at the Greenwich", self._ray(a, 2.6, GR, r"\hat{\mathbf x}_E"), led[1])
        t.at("It is called", self._arc(0, a, 2.15, INK, r"\theta"), led[2])

    def p_sid_4(self, t):
        self.steps(t, (("", eq(r"\theta = 67\,310.548\,41 + (876\,600 \cdot 3600 + 8\,640\,184.812\,866)\,T", size=42, cap="IAU 1982 model, result in seconds")), ("", eq(r"\qquad +\ 0.093\,104\,T^2 - 6.2 \cdot 10^{-6}\,T^3", size=42)), ("The argument is", callout("Julian centuries since J2000, UT1", CYAN, 28, head="Argument T")), ("The large linear term", callout("Daily rotation: linear term. Corrections: higher terms", AMBER, 28))), gap=0.55)

    def p_sid_5(self, t):
        self.steps(t, (("", eq(r"\theta \bmod 86\,400\ \mathrm s", size=56, cap="Reduction to one day")), ("A complete revolution", eq(r"86\,400\ \mathrm s \;\widehat=\; 360^\circ", size=56)), ("so one second of", eq(r"1\ \mathrm s \;\widehat=\; \tfrac{1}{240}^{\,\circ}", size=56, color=AMBER, cap="Conversion"))), gap=0.7)

    def p_sid_6(self, t):
        assert round(SEC / 1e6) == 869 and int(SEC // 86400) == 10055 and round(SEC % 86400) == 6815
        tab = Table(["15 June 2027, 08:20 UT1", ""], [["Argument T", "0.2745"], ["Polynomial", "868 758 815 s"], ["Complete revolutions", "10 055"], ["Remainder", "6 815 s"], ["Sidereal angle", "28.4°"]], align="lr", size=29, dy=0.85, width=10.4, colors={4: AMBER}).move_to([-5.2, 2.3, 0], aligned_edge=UP + LEFT)
        assert round(SEC) == 868758815
        self.show([tab.head, tab.r[0]])
        t.at("The polynomial gives", tab.r[1])
        t.at("This is ten thousand", tab.r[2])
        t.at("a remainder of", tab.r[3])
        t.at("The angle is", tab.r[4])

    def p_sid_7(self, t):
        s, g = 85 * D, 30 * D
        led = self.ledger(self.TX, callout("85° in the middle of June", AMBER, head="Right ascension of the Sun"), callout("3 h 40 min · 15°/h = 55°", CYAN, head="08:20 instead of 12:00"), callout("30°  (computed: 28.4°)", OKAY, head="Estimate"), gap=0.6)
        self.show([self._earth(1.75, g), self._ray(0, 2.6, VE, r"\hat{\mathbf x}_I")])
        t.at("the right ascension of", self._ray(s, 2.55, AMBER, None, 1.8), label("Sun", AMBER, 23).move_to(polar(2.8, s, self.O)), led[0])
        t.at("At eight twenty", self._ray(g, 2.6, GR, r"\hat{\mathbf x}_E"), self._arc(s, g, 2.2, CYAN, r"55^\circ", out=0.42), led[1])
        t.at("The estimate is", led[2])

    def p_sid_8(self, t):
        self.steps(t, (("", callout("Time zone, half day, unit", CYAN, 30, head="The estimate detects errors of")), ("The exact test", callout("Published reference value (Vallado, Example 3-5)", CYAN, 30, head="Exact test")), ("The deviation has to", eq(r"|\Delta\theta| \approx 10^{-6}\ {}^\circ", size=56, color=OKAY, cap="Expected deviation"))), gap=0.6)

    def p_sid_9(self, t):
        self.steps(t, (("", callout("Angle from the vernal equinox to the Greenwich meridian", AMBER, 29, head="Greenwich Mean Sidereal Time")), ("It is a polynomial", eq(r"\theta = \theta(T_{\mathrm{UT1}})", size=60))), self.KEY, 0.9)

    # -- 4 position -----------------------------------------------------------------------------------------------------------------
    def p_rot_1(self, t):
        v = View(-20, 24).at((-3.5, -0.8), 1.5)
        led = self.ledger(self.TX, callout("Doesn't rotate", IN, head="ECI: inertial"), callout("Fixed to the crust, x axis through Greenwich", EF, head="ECEF: Earth-fixed"), gap=0.8)
        ang = 40 * D
        R3e = np.array([[np.cos(ang), np.sin(ang), 0], [-np.sin(ang), np.cos(ang), 0], [0, 0, 1]])
        self.show([globe(v, 1.0, lambda: R3e), Vec3(v, lambda: np.array([0, 0, 1.75]), INK, r"\hat{\mathbf z}", size=36, live=False)])
        A = [Vec3(v, lambda x=x: 1.75 * np.array(x, float), IN, n, size=34, live=False) for x, n in (((1, 0, 0), r"\hat{\mathbf x}_I"), ((0, 1, 0), r"\hat{\mathbf y}_I"))]
        B = [Vec3(v, lambda x=x: 1.75 * x, EF, n, size=34, live=False) for x, n in ((R3e[0], r"\hat{\mathbf x}_E"), (R3e[1], r"\hat{\mathbf y}_E"))]
        t.at("The Earth-Centred Inertial", *A, led[0])
        t.at("The axes of the Earth-Centred", *B, led[1])

    def p_rot_2(self, t):
        q = eq(r"\mathbf r_E = R_3(\theta)\,\mathbf r_I", size=60, color=AMBER)(6).move_to([-6.0, 1.3, 0], aligned_edge=LEFT)
        m = MathTex(r"R_3(\theta) = \begin{bmatrix} \cos\theta & \sin\theta & 0 \\ -\sin\theta & \cos\theta & 0 \\ 0 & 0 & 1 \end{bmatrix}", font_size=46).move_to([3.3, 1.3, 0])
        self.show([q])
        t.at("It uses the elementary", m)
        t.at("The vector itself doesn't", callout("Same vector, other components (passive rotation)", CYAN, 29)(12.0).move_to([0, -1.6, 0]))

    SAT = 75 * D

    def p_rot_3(self, t):
        assert round(75 - np.degrees(TH), 1) == 46.6 and round(75 + np.degrees(TH), 1) == 103.4
        led = self.ledger(self.TX, callout("75°", IN, 30, head="Direction in the inertial frame"), callout("28.4°", GR, 30, head="Greenwich meridian"), callout("46.6° east", AMBER, 30, head="Longitude"), gap=0.6)
        self.show([self._earth(1.6, TH), self._ray(0, 2.6, VE, r"\hat{\mathbf x}_I")])
        t.at("its inertial position", self._ray(self.SAT, 2.0, IN, None), Dot(polar(2.05, self.SAT, self.O), 0.11, color=INK), led[0])
        t.at("The Greenwich meridian is", self._ray(TH, 2.6, GR, r"\hat{\mathbf x}_E"), led[1])
        t.at("The longitude of the", self._arc(TH, self.SAT, 1.15, AMBER, r"\lambda", size=40), led[2])

    def p_rot_4(self, t):
        led = self.ledger(self.TX, callout("46.6° east", OKAY, 29, head="Correct matrix"), callout("103.4° east", ERR, 29, head="Transposed matrix"), callout("Norm and latitude are correct in both cases", DIM, head="Not detected by"), gap=0.6)
        self.show([self._earth(1.6, 0.0), self._ray(0, 2.6, GR, r"\hat{\mathbf x}_E"), self._ray(75 * D - TH, 2.05, OKAY), Dot(polar(2.1, 75 * D - TH, self.O), 0.1, color=OKAY), led[0], label("Earth-fixed frame", DIM, 21).move_to([-3.35, -2.5, 0])])
        t.at("With the transposed matrix", self._ray(75 * D + TH, 2.05, ERR), Dot(polar(2.1, 75 * D + TH, self.O), 0.1, color=ERR), led[1])
        t.at("The norm of the", led[2])

    def p_rot_5(self, t):
        o = self.O
        s, r = polar(1.6, 70 * D, o), polar(2.95, 38 * D, o)
        led = self.ledger(self.TX, eq(r"\mathbf r_I = R_3(\theta)^{\mathsf T}\,\mathbf r_E", size=52, color=AMBER, cap="Inverse transformation"), callout("Constant coordinates in ECEF", GR, head="Ground station"), eq(r"\mathbf r_{\text{sat}} - \mathbf r_{\text{station}}", size=46, cap="Direction of the antenna"), gap=0.6)
        self.show([self._earth(1.6, TH), led[0]])
        t.at("A station has constant", Dot(s, 0.12, color=GR), arrow2(np.array([*o, 0]), s, GR, 4), led[1])
        t.at("For the pointing of", Dot(r, 0.12, color=INK), arrow2(np.array([*o, 0]), r, IN, 4), arrow2(s, r, AMBER, 5), led[2])

    def p_rot_6(self, t):
        a = node("Position\nin ECI", 2.7, 1.4, IN, at=(-5.3, 0.7, 0), size=26)
        b = node("Position\nin ECEF", 2.7, 1.4, EF, at=(-1.77, 0.7, 0), size=26)
        c = node("Gravity\nmodel", 2.7, 1.4, EF, at=(1.77, 0.7, 0), size=26)
        d = node("Acceleration\nin ECI", 2.7, 1.4, IN, at=(5.3, 0.7, 0), size=26)
        self.show([a])
        t.at("transforms the position", link(a, b), b)
        t.at("evaluates the acceleration", link(b, c), c)
        t.at("transforms the result", link(c, d), d)
        t.at("The frame transformation is", callout("Evaluated at each integration step", AMBER, 28)(10.0).move_to([0, -1.9, 0]))

    def p_rot_7(self, t):
        i, n = 97.6 * D, V / R
        s = np.linspace(0, 3 * 2 * np.pi / n, 900)
        u = n * s
        x = np.stack([np.cos(u), np.sin(u) * np.cos(i), np.sin(u) * np.sin(i)])
        lat, lon = np.degrees(np.arcsin(x[2])), (np.degrees(np.arctan2(x[1], x[0]) - W * s) + 40 + 180) % 360 - 180
        box = (-6.75, 2.4, -2.9, 2.3)
        p = Plot(box, (-180, 180), (-90, 90), "Longitude, deg", "Latitude, deg", [-180, -90, 0, 90, 180], [-90, -45, 0, 45, 90])
        land = VGroup()
        for P in LAND_OUTLINES:
            m = Polygon(*[p.at(np.clip(a, -180, 180), b) for a, b in P], stroke_width=0, fill_color="#2f6f8f", fill_opacity=0.45)
            m.audit_ok = True
            if max(a for a, _ in P) - min(a for a, _ in P) < 200:
                land.add(m)
        cut = np.flatnonzero(np.abs(np.diff(lon)) > 180) + 1
        tr = VGroup(*[p.line(a, b, AMBER, 4) for a, b in zip(np.split(lon, cut), np.split(lat, cut)) if len(a) > 2])
        led = self.ledger((3.1, 6.75, -3.0, 2.3), callout("Closed ellipse", IN, head="Inertial frame"), callout("Open curve", EF, head="Earth-fixed frame"), callout("Projection onto the surface", AMBER, head="Ground track"), gap=0.6)
        self.show([p, land])
        t.at("In the inertial frame", led[0])
        t.at("In the Earth-fixed frame", tr, led[1])
        t.at("Its projection onto", led[2])

    def p_rot_8(self, t):
        self.steps(t, (("", eq(r"\mathbf r_E = R_3(\theta)\,\mathbf r_I", size=74, color=AMBER)), ("A sign error remains", callout("Sign error: invisible in the norm and in the latitude", ERR, 29))), self.KEY, 0.9)

    # -- 5 velocity --------------------------------------------------------------------------------------------------------------------
    def p_vel_1(self, t):
        self.steps(t, (("", callout("At rest on the Earth: velocity in the inertial frame", CYAN, 29)), ("The transport theorem", eq(r"\left.\frac{d\mathbf r}{dt}\right|_I = \left.\frac{d\mathbf r}{dt}\right|_E + \boldsymbol\omega \times \mathbf r", size=62, color=AMBER, cap="Transport theorem")), ("The difference is", note("Second term: velocity due to the rotation of the frame", DIM, 26))), gap=0.75)

    def p_vel_2(self, t):
        assert round(W * R) == 505
        self.steps(t, (("", eq(r"\omega = 7.292 \cdot 10^{-5}\ \mathrm{rad/s}", size=54, cap="Angular velocity of the Earth")), ("It is parallel to", eq(r"\boldsymbol\omega = \omega\,\hat{\mathbf z}", size=54)), ("At the altitude of", eq(r"|\boldsymbol\omega \times \mathbf r| \le 505\ \mathrm{m/s}", size=58, color=AMBER, cap="Altitude 550 km"))), gap=0.65)

    def p_vel_3(self, t):
        assert round(V / 1e3, 2) == 7.59 and round(W * R / V * 100) == 7
        self.steps(t, (("", eq(r"v_I = 7.59\ \mathrm{km/s}", size=54, color=IN, cap="Inertial velocity")), ("If only the rotation", callout("Error up to 7 % relative to the ground", ERR, 29, head="Rotation without the second term")), ("Two receivers with", callout("Convention of the velocity in the interface document", CYAN, 29, head="Navigation receivers"))), gap=0.7)

    def _yaw(self):
        o = np.array([-3.4, -2.3, 0])
        s, i = 4.0, 97.6 * D
        k = 3.2                                                             # the rotation is drawn larger
        vi = s * np.array([np.cos(i), np.sin(i), 0])
        ve = k * W * R / V * s * RIGHT
        return o, vi, ve

    def p_vel_4(self, t):
        self.vo = o, vi, ve = self._yaw()
        self.vl = led = self.ledger(self.TX, callout("Inclination 97.6°", CYAN, head="Sun-synchronous orbit"), callout("Moves to the east", GR, head="Ground at the equator"), callout("3.7° at the equator", AMBER, 30, head="Yaw angle"), gap=0.6)
        eqt = VGroup(Line([-6.6, o[1], 0], [0.6, o[1], 0], color=DIM, stroke_width=3), label("equator", DIM, 21).move_to([-6.1, o[1] - 0.3, 0]))
        self.show([eqt, Dot(o, 0.1, color=INK)])
        t.at("Consider a sun-synchronous", arrow2(o, o + vi, IN, 6), MathTex(r"\mathbf v_I", font_size=38, color=IN).move_to(o + vi + np.array([-0.45, 0, 0])), led[0])
        t.at("the ground below it", arrow2(o, o + ve, GR, 6), MathTex(r"\boldsymbol\omega\times\mathbf r", font_size=34, color=GR).move_to(o + ve + np.array([0.6, 0.36, 0])), led[1], label("Rotation of the Earth drawn too large", DIM, 21).move_to([-3.6, -3.05, 0]))

    def p_vel_5(self, t):
        i = 97.6 * D
        a = np.degrees(np.arctan2(W * R * np.sin(i), V - W * R * np.cos(i)))
        assert round(a, 1) == 3.7
        o, vi, ve = self.vo
        x = vi - ve
        a0, a1 = np.arctan2(vi[1], vi[0]), np.arctan2(x[1], x[0])
        t.at("The velocity relative to", arrow2(o, o + x, AMBER, 6), MathTex(r"\mathbf v_E", font_size=38, color=AMBER).move_to(o + x + np.array([-0.45, 0, 0])), Arc(radius=2.2, start_angle=a0, angle=a1 - a0, arc_center=o, color=INK, stroke_width=5), self.vl[2])
        n = np.array([-x[1], x[0], 0]) / np.linalg.norm(x)
        t.at("A line camera needs", *[Line(o + f * x - 0.75 * n, o + f * x + 0.75 * n, color=C2, stroke_width=4) for f in (0.62, 0.68, 0.74)])

    def p_vel_6(self, t):
        self.steps(t, (("", callout("One equation: all components in the same frame", AMBER, 30, head="Rule")), ("The cross product may", callout("Position from one frame, velocity from the other", ERR, 30, head="Not allowed")), ("In the lesson you", callout("Function in Earth-fixed components", DIM, 30, head="Task of the lesson"))), gap=0.6)

    def p_vel_7(self, t):
        self.steps(t, (("", label("Numerical test", CYAN, 28, weight="BOLD")), ("the difference quotient", eq(r"\frac{\mathbf r_E(t + \delta) - \mathbf r_E(t - \delta)}{2\,\delta} \approx \mathbf v_E(t)", size=58, color=AMBER)), ("This test needs no", callout("Wrong sign, missing cross product", OKAY, 29, head="Detects"))), gap=0.8)

    def p_vel_8(self, t):
        self.steps(t, (("", eq(r"\mathbf v_I = \mathbf v_E + \boldsymbol\omega \times \mathbf r", size=74, color=AMBER)), ("The second term is", callout("About 0.5 km/s in a low orbit", CYAN, 30))), self.KEY, 0.9)

    # -- 6 limits -------------------------------------------------------------------------------------------------------------------------
    def p_lim_1(self, t):
        q = MathTex(r"\mathbf r_{\mathrm{GCRF}}", "=", "P", "N", "R", "W", r"\mathbf r_{\mathrm{ITRF}}", font_size=70).arrange(RIGHT, buff=0.32).move_to([0, 1.3, 0])
        n = [callout(s, c, 25)(w).move_to([x, -1.2, 0]) for s, c, w, x in (("Precession, nutation: axis in space", CYAN, 4.2, -4.4), ("Sidereal rotation: used here", OKAY, 4.2, 0), ("Polar motion: axis in the crust", AMBER, 4.2, 4.4))]
        self.show([q])
        t.at("Precession and nutation", q[2].animate.set_color(CYAN), q[3].animate.set_color(CYAN), n[0])
        t.at("The sidereal rotation follows", q[4].animate.set_color(OKAY), n[1])
        t.at("The last matrix describes", q[5].animate.set_color(AMBER), n[2])

    def p_lim_2(self, t):
        v = View(-20, 14).at((-3.5, -1.1), 1.0)
        a = 23.5 * D
        ax = lambda f, r: r * np.array([np.sin(a) * np.cos(f), np.sin(a) * np.sin(f), np.cos(a)])           # noqa: E731
        ring = VMobject(color=AMBER, stroke_width=4).set_points_as_corners([v.p(ax(f, 3.1)) for f in np.linspace(0, 2 * np.pi, 90)])
        z = ax(-60 * D, 1)
        x = unit(np.cross([0, 1, 0], z))
        A = np.array([x, np.cross(z, x), z])
        led = self.ledger(self.TX, callout("Sun and Moon on the equatorial bulge", CYAN, head="Torque"), callout("Half angle 23.5°, 26 000 years", AMBER, head="Cone of the axis"), callout("About 50″ per year", ERR, 29, head="Vernal equinox"), gap=0.6)
        self.show([globe(v, 1.0, lambda: A), led[0]])
        t.at("The rotation axis therefore", DashedLine(v.p([0, 0, 1.0]), v.p([0, 0, 3.3]), color=DIM, stroke_width=3), arrow2(v.p(ax(-60 * D, 1.0)), v.p(ax(-60 * D, 3.1)), INK, 5), ring, led[1])
        t.at("The vernal equinox moves", led[2])

    def p_lim_3(self, t):
        assert round(np.degrees(PREC), 2) == 0.38 and round(PREC * R / 1e3) == 46
        y = np.linspace(2000, 2030, 31)
        k = 50 / 3600 * D * R / 1e3
        p = Plot(self.FIG, (2000, 2030), (0, 60), "Year", "Position error at 550 km, km", [2000, 2010, 2020, 2030], [0, 15, 30, 45, 60])
        led = self.ledger(self.TXT, callout("0.38°", AMBER, 31, head="J2000 to June 2027"), callout("46 km", ERR, 31, head="Low orbit"), callout("Largest neglected term", CYAN, 28), gap=0.7)
        self.show([p, Create(p.line(y, k * (y - 2000), AMBER, 5))])
        t.at("From the epoch J two", p.dots([2027.45], [k * 27.45], INK, 0.1), led[0])
        t.at("At the radius of", led[1])
        t.at("Precession is by far", led[2])

    def p_lim_4(self, t):
        assert 550 < 17 / 3600 * D * R < 600
        self.steps(t, (("", callout("Periodic, up to 17″ in longitude", CYAN, 30, head="Nutation")), ("In a low orbit", callout("Up to 600 m", AMBER, 30, head="Position error, low orbit")), ("The sidereal angle has", callout("Apparent minus mean sidereal time", CYAN, 30, head="Correction of the sidereal angle"))), gap=0.6)

    def p_lim_5(self, t):
        self.steps(t, (("", callout("Up to 9 m on the surface", CYAN, 30, head="Polar motion")), ("the values are published", callout("Pole coordinates, UT1 − UTC", AMBER, 30, head="Earth orientation parameters")), ("These quantities are", bullet("Observed values, not predictable over a long time", size=28))), gap=0.7)

    def p_lim_6(self, t):
        self.steps(t, (("", label("Which inertial frame?", CYAN, 28, weight="BOLD")), ("the frame is defined", callout("Equator and equinox of the current date", AMBER, 29, head="Simple rotation: frame of date")), ("not by those of", callout("Equator and equinox of 1 January 2000", CYAN, 29, head="J2000")), ("A star catalogue", bullet("Star catalogue: close to J2000", size=28))), gap=0.5)

    def p_lim_7(self, t):
        o = (-4.6, -1.9)
        g, d = 40 * D, 11 * D
        led = self.ledger(self.TX, callout("Attitude relative to the catalogue", CYAN, head="Star tracker"), callout("Frame of date", AMBER, head="Orbit data"), callout("About 0.4°", ERR, 31, head="Pointing error"), gap=0.6)
        self.show([self._ray(g, 4.2, CYAN, None, 0, o), self._ray(g + PI / 2, 2.6, CYAN, None, 0, o)])
        t.at("A star tracker measures", label("J2000", CYAN, 25).move_to(polar(4.75, g - 3 * D, o)), led[0])
        t.at("If the orbit is", self._ray(g + d, 4.2, AMBER, None, 0, o), self._ray(g + d + PI / 2, 2.6, AMBER, None, 0, o), label("date", AMBER, 25).move_to(polar(4.55, g + d + 2 * D, o)), led[1])
        t.at("the pointing error is", self._arc(g, g + d, 3.0, ERR, None, o), led[2], label("Angle drawn too large", DIM, 21).move_to([-3.3, -2.9, 0]))

    def p_lim_8(self, t):
        self.steps(t, (("", callout("Ground tracks, contact times, studies", OKAY, 29, head="Simple rotation, one common frame")), ("An operational system", callout("Tested library, complete model, current Earth orientation parameters", AMBER, 29, head="Operational system")), ("Its name and version", callout("Name and version of the library", CYAN, 29, head="Interface document"))), gap=0.6)

    def p_lim_9(self, t):
        self.steps(t, (("", callout("Precession, nutation, polar motion", CYAN, 30, head="Neglected")), ("Between J two thousand", callout("Almost 0.4° in 2027", ERR, 30, head="J2000 and frame of date"))), self.KEY, 0.9)

    # -- 7 geodetic -------------------------------------------------------------------------------------------------------------------------
    def p_geo_1(self, t):
        assert round((RE - RP) / 1e3, 1) == 21.4
        g = self._ellipse(a=4.2)
        led = self.ledger(self.TX, callout("Ellipsoid of revolution, WGS-84", CYAN, head="Reference surface"), eq(r"a = 6378.137\ \mathrm{km}", size=46, cap="Equatorial radius"), eq(r"a - b = 21.4\ \mathrm{km}", size=46, color=AMBER, cap="Difference of the radii"), gap=0.6)
        self.show([g.ax, label("Flattening drawn too large", DIM, 21).move_to([-3.3, 2.4, 0])])
        t.at("The reference surface", g.cur, led[0])
        t.at("has an equatorial radius", Line(g.o, g.o + g.a * RIGHT, color=INK, stroke_width=6), led[1])
        t.at("the polar radius is", Line(g.o, g.o + g.b * UP, color=AMBER, stroke_width=6), led[2])

    def p_geo_2(self, t):
        g = self._ellipse(a=4.2)
        c = np.arctan2(*(g.P - g.o)[[1, 0]])
        led = self.ledger((2.2, 6.75, -3.0, 2.3), callout("Angle of the position vector", CYAN, head="Geocentric latitude"), callout("Angle of the normal", AMBER, head="Geodetic latitude"), callout("Geodetic", OKAY, head="Maps, navigation receivers"), gap=0.6)
        self.show([g.ax, g.cur, Dot(g.P, 0.1, color=INK)])
        t.at("The geocentric latitude belongs", Line(g.o, g.P, color=CYAN, stroke_width=5), Arc(radius=1.0, start_angle=0, angle=c, arc_center=g.o, color=CYAN, stroke_width=5), led[0])
        t.at("The geodetic latitude belongs", Line(g.E, g.P, color=AMBER, stroke_width=5), arrow2(g.P, g.P + 1.1 * g.n, AMBER, 5), Arc(radius=0.75, start_angle=0, angle=45 * D, arc_center=g.E, color=AMBER, stroke_width=5), MathTex(r"\varphi", font_size=38, color=AMBER).move_to(g.E + np.array([1.05, 0.4, 0])), led[1])
        t.at("Maps and navigation", led[2])

    def p_geo_3(self, t):
        x = np.linspace(0, 89.99, 181)
        d = x - np.degrees(geocentric(x * D))
        k = d.argmax()
        assert round(d[k], 2) == 0.19 and abs(x[k] - 45) < 0.6 and round(d[k] * D * RE / 1e3) == 21
        p = Plot(self.FIG, (0, 90), (0, 0.25), "Geodetic latitude, deg", "Difference of the latitudes, deg", [0, 15, 30, 45, 60, 75, 90], [0, 0.05, 0.1, 0.15, 0.2, 0.25])
        led = self.ledger(self.TXT, callout("Equator and poles", OKAY, 28, head="No difference"), callout("0.19° near 45°", AMBER, 28, head="Largest difference"), callout("21 km", ERR, 31, head="On the ground"), gap=0.6)
        self.show([p, Create(p.line(x, d, CYAN, 5)), led[0]])
        t.at("The difference is largest", p.dots([x[k]], [d[k]], INK, 0.1), led[1])
        t.at("On the ground this", led[2])

    def p_geo_4(self, t):
        g = self._ellipse(a=3.6, o=(-6.0, -1.7), f=0.3)
        led = self.ledger((1.0, 6.75, -3.2, 2.3), eq(r"N = \frac{a}{\sqrt{1 - e^2 \sin^2\varphi}}", size=46, color=AMBER), eq(r"x = (N + h)\cos\varphi\cos\lambda", size=44), eq(r"y = (N + h)\cos\varphi\sin\lambda", size=44), callout("z coordinate: derivation D8", DIM, 25), gap=0.5)
        P2 = g.P + 0.95 * g.n
        self.show([g.ax, g.cur])
        t.at("the distance N", Line(g.K, g.P, color=AMBER, stroke_width=5), MathTex("N", font_size=38, color=AMBER).move_to((g.K + g.P) / 2 + np.array([-0.3, 0.3, 0])), led[0])
        t.at("The horizontal coordinates", Line(g.P, P2, color=CYAN, stroke_width=6), MathTex("h", font_size=38, color=CYAN).move_to((g.P + P2) / 2 + np.array([-0.25, 0.25, 0])), Dot(P2, 0.1, color=INK), led[1], led[2])
        t.at("You derive the z", led[3])

    def p_geo_5(self, t):
        n = meridian_radius(60 * D)
        q = (n + 50) * np.cos(60 * D)
        assert round(n / 1e3) == 6394 and round(q * np.cos(20 * D) / 1e3) == 3004 and round(q * np.sin(20 * D) / 1e3) == 1093
        tab = Table(["Ground station: 60° N, 20° E, 50 m", ""], [["Distance N", "6 394 km"], ["x coordinate", "3 004 km"], ["y coordinate", "1 093 km"]], align="lr", size=30, dy=1.05, width=11.0, colors={0: AMBER}).move_to([-5.5, 1.9, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("The distance N is", tab.r[0])
        t.at("The x coordinate is", tab.r[1])
        t.at("the y coordinate is", tab.r[2])

    def p_geo_6(self, t):
        la, h = 60 * D, 50.0
        n = meridian_radius(la)
        rho, z = (n + h) * np.cos(la), (n * (1 - E2) + h) * np.sin(la)
        x, err = np.arctan2(z, rho), []
        for _ in range(3):
            x = np.arctan2(z + meridian_radius(x) * E2 * np.sin(x), rho)
            err.append(abs(x - la) * RE)
        assert round(err[0]) == 31 and round(err[1], 2) == 0.05 and err[2] < 1e-4
        tab = Table(["Step of the iteration", "Error of the latitude"], [["1", "31 m"], ["2", "5 cm"], ["3", "below 0.1 mm"]], align="lr", size=30, dy=1.0, width=11.0, colors={2: OKAY}).move_to([-5.5, 2.1, 0], aligned_edge=UP + LEFT)
        self.show([tab.head])
        t.at("thirty-one metres", tab.r[0])
        t.at("five centimetres", tab.r[1])
        t.at("below a tenth of", tab.r[2])
        t.at("Closed solutions exist", callout("Closed solutions exist as well", CYAN, 28)(11.0).move_to([0, -2.3, 0]))

    def p_geo_7(self, t):
        self.steps(t, (("", label("Cases for the test", CYAN, 28, weight="BOLD")), ("On the polar axis", callout("Longitude undefined", ERR, 29, head="Polar axis")), ("a height formula that", callout(MathTex(r"\text{division by } \cos\varphi", font_size=44, color=INK), ERR, head="Height")), ("The function must also", callout("From the surface to the orbit", CYAN, 29, head="Range of heights"))), gap=0.45)

    def p_geo_8(self, t):
        x = np.linspace(0, 90, 901) * D
        n, h = meridian_radius(x), 550e3
        d = np.degrees(x - np.arctan2((n * (1 - E2) + h) * np.sin(x), (n + h) * np.cos(x))).max()
        assert round(d, 2) == 0.18 and round(d * D * h / 1e3, 1) == 1.7
        self.steps(t, (("", callout("To the centre of the Earth", CYAN, 29, head="Geocentric nadir")), ("the geodetic nadir along", callout("Along the normal of the ellipsoid", AMBER, 29, head="Geodetic nadir")), ("At five hundred and", callout("Up to 0.18°, 1.7 km on the ground", ERR, 30, head="Difference at 550 km")), ("A nadir mode has", bullet("Definition of nadir in the mode description", size=28))), gap=0.42)

    def p_geo_9(self, t):
        self.steps(t, (("", callout("Normal of the ellipsoid", AMBER, 30, head="Geodetic latitude")), ("An exchange with", callout("Error up to 21 km", ERR, 30, head="Exchange with the geocentric latitude"))), self.KEY, 0.9)

    # -- 8 local frames -----------------------------------------------------------------------------------------------------------------------
    def p_loc_1(self, t):
        self.steps(t, (("", label("Frames that move with the satellite", CYAN, 28, weight="BOLD")), ("They are used for", bullet("Relative positions, orbit errors, Earth-pointing attitude", size=28)), ("They are computed from", eq(r"(\mathbf r,\ \mathbf v)\ \text{inertial} \;\to\; \text{three unit vectors}", size=48, color=AMBER)), ("they are the reference", callout("Reference for most control modes", OKAY, 29))), gap=0.7)

    def _orbit(self, e=0.0, a=2.2, nu=50 * D, o=(-3.4, -0.4)):
        """An orbit in its plane, the satellite and its directions."""
        c = np.array([o[0] - a * e, o[1], 0])
        g = VGroup()
        s = np.linspace(0, 2 * np.pi, 181)
        g.path = VMobject(color=DIM, stroke_width=3).set_points_as_corners([c + np.array([a * np.cos(x), a * np.sqrt(1 - e * e) * np.sin(x), 0]) for x in s])
        g.f = np.array([*o, 0.0])
        r = a * (1 - e * e) / (1 + e * np.cos(nu))
        g.R = np.array([np.cos(nu), np.sin(nu), 0])
        g.I = np.array([-np.sin(nu), np.cos(nu), 0])
        g.s = g.f + r * g.R
        g.v = unit(e * np.sin(nu) * g.R + (1 + e * np.cos(nu)) * g.I)
        g.earth = Circle(radius=0.32, stroke_color=C3, stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(g.f)
        return g

    def _axis(self, p, u, color, name, L=1.45, out=0.32):
        return VGroup(arrow2(p, p + L * u, color, 6), MathTex(name, font_size=36, color=color).move_to(p + (L + out) * u))

    def _out(self, p, color, name, into=False, off=(-0.35, -0.25, 0)):
        c = Circle(radius=0.17, color=color, stroke_width=4).move_to(p)
        k = VGroup(Line(p + 0.12 * (UP + LEFT), p + 0.12 * (DOWN + RIGHT), color=color, stroke_width=4), Line(p + 0.12 * (UP + RIGHT), p + 0.12 * (DOWN + LEFT), color=color, stroke_width=4)) if into else Dot(p, 0.06, color=color)
        return VGroup(c, k, MathTex(name, font_size=36, color=color).move_to(p + np.array(off)))

    def p_loc_2(self, t):
        g = self._orbit()
        led = self.ledger(self.TX, eq(r"\hat{\mathbf R} = \mathbf r / r", size=48, color=C1, cap="Radial"), eq(r"\hat{\mathbf C} = \mathbf h / h", size=48, color=C3, cap="Cross-track, out of the screen"), eq(r"\hat{\mathbf I} = \hat{\mathbf C} \times \hat{\mathbf R}", size=48, color=C2, cap="In-track"), gap=0.6)
        self.show([g.path, g.earth, Dot(g.s, 0.1, color=INK), Line(g.f, g.s, color=DIM, stroke_width=3)])
        t.at("The radial axis is", self._axis(g.s, g.R, C1, r"\hat{\mathbf R}", 1.15, 0.25), led[0])
        t.at("The cross-track axis is", self._out(g.s, C3, r"\hat{\mathbf C}", off=(0.45, -0.15, 0)), led[1])
        t.at("The in-track axis completes", self._axis(g.s, g.I, C2, r"\hat{\mathbf I}"), led[2])

    def p_loc_3(self, t):
        a = np.degrees(np.arctan(0.72))
        assert round(a) == 36
        g = self._orbit(0.72, 2.9, PI / 2, (-1.5, -0.7))
        led = self.ledger(self.TX, callout("Perpendicular to the position", C2, head="In-track axis"), callout("Same direction", OKAY, head="Circular orbit"), callout("36°", ERR, 31, head="e = 0.72, ν = 90°"), gap=0.6)
        assert np.isclose(np.degrees(np.arccos(g.v @ g.I)), a)
        self.show([g.path, g.earth, Line(g.f, g.s, color=DIM, stroke_width=3), Dot(g.s, 0.1, color=INK), self._axis(g.s, g.I, C2, r"\hat{\mathbf I}", 1.9), led[0]])
        t.at("The two directions agree", led[1])
        t.at("they differ by thirty-six", self._axis(g.s, g.v, AMBER, r"\mathbf v", 1.9), Arc(radius=1.0, start_angle=np.arctan2(g.v[1], g.v[0]), angle=a * D, arc_center=g.s, color=ERR, stroke_width=5), led[2])

    def p_loc_4(self, t):
        a0, x = R, np.linspace(0, 10, 400)
        da = 20.0
        k = -3 * np.pi * da * x                                             # drift along the track per revolution, m
        p = Plot(self.FIG, (0, 10), (-2000, 500), "Revolutions", "Error, m", [0, 2, 4, 6, 8, 10], [-2000, -1500, -1000, -500, 0, 500])
        assert a0 > da and k.min() > -2000
        led = self.ledger(self.TXT, callout("Accumulates", ERR, 29, head="In-track"), callout("Bounded", OKAY, 29, head="Radial, cross-track"), callout("Semi-major axis wrong by 20 m, 550 km", DIM, 23, head="Example of the plot"), gap=0.6)
        self.show([p, led[2]])
        t.at("An error in the", p.line(x, k, ERR, 5), led[0])
        t.at("The radial and the", p.line(x, 0 * x + da, OKAY, 5), led[1])

    def p_loc_5(self, t):
        g = self._orbit()
        led = self.ledger(self.TX, callout("To the centre of the Earth", C3, head="z axis"), callout("Opposite to the orbit normal, into the screen", C2, head="y axis"), callout("Completes the right-handed set", C1, head="x axis"), gap=0.6)
        self.show([g.path, g.earth, Dot(g.s, 0.1, color=INK)])
        t.at("The z axis points", self._axis(g.s, -g.R, C3, r"\hat{\mathbf z}", 1.25, 0.28), led[0])
        t.at("The y axis is", self._out(g.s, C2, r"\hat{\mathbf y}", True, (0.42, 0.2, 0)), led[1])
        t.at("the x axis completes", self._axis(g.s, g.I, C1, r"\hat{\mathbf x}"), led[2])

    def p_loc_6(self, t):
        self.steps(t, (("", callout("Angles between body frame and LVLH frame", CYAN, 29, head="Roll, pitch, yaw")), ("The matrix from the", eq(r"A_{OI} = \begin{bmatrix} \hat{\mathbf x}^{\mathsf T} \\ \hat{\mathbf y}^{\mathsf T} \\ \hat{\mathbf z}^{\mathsf T} \end{bmatrix}", size=54, color=AMBER, cap="Inertial frame to orbital frame"))), gap=0.8)

    def p_loc_7(self, t):
        w = np.degrees(V / R)
        assert round(w, 3) == 0.063
        self.steps(t, (("", eq(r"\omega_o = \frac{v}{r} = 0.063\ {}^\circ/\mathrm s", size=62, color=AMBER, cap="Orbital rate at 550 km")), ("about the negative y", eq(r"\boldsymbol\omega_{OI} = -\omega_o\,\hat{\mathbf y}", size=54)), ("A satellite that is", callout("At rest in the LVLH frame: gyroscopes measure this rate", CYAN, 29))), gap=0.75)

    def p_loc_8(self, t):
        self.steps(t, (("", callout("Not standardized", ERR, 30, head="Names of the frames")), ("Such a difference corresponds", callout("90° or 180°", ERR, 30, head="Attitude error")), ("An interface document therefore", callout("Definition of each axis in words", OKAY, 30, head="Interface document"))), gap=0.6)

    def p_loc_9(self, t):
        self.steps(t, (("", callout("Position and velocity", CYAN, 29, head="Construction")), ("The in-track axis is", callout("Parallel to the velocity only in special cases", AMBER, 29, head="In-track axis")), ("the name L V L H", callout("Several definitions", ERR, 29, head="LVLH"))), self.KEY, 0.55)

    # -- summary ------------------------------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("TAI uniform, UT1 rotation of the Earth", CYAN, 29, head="Time scales")), ("The Julian date makes", callout("Continuous count of days", CYAN, 29, head="Julian date")), ("From it follows", callout("Angle between ECI and ECEF", AMBER, 29, head="Greenwich Mean Sidereal Time"))), gap=0.6)

    def p_recap_2(self, t):
        self.steps(t, (("", eq(r"\mathbf r_E = R_3(\theta)\,\mathbf r_I", size=56, color=AMBER)), ("The velocity needs", eq(r"\mathbf v_I = \mathbf v_E + \boldsymbol\omega \times \mathbf r", size=56, color=AMBER)), ("The simple model neglects", callout("One common frame for all vectors", ERR, 29, head="Condition"))), gap=0.75)

    def p_recap_3(self, t):
        self.steps(t, (("", label("In the lesson", CYAN, 27, weight="BOLD")), ("you implement the Julian", bullet("Julian date and sidereal time", size=28)), ("both transformations", bullet("Position and velocity in ECEF", size=28)), ("the geodetic conversion", bullet("Geodetic coordinates, local frames", size=28)), ("You derive the z", bullet("D8: z coordinate of a point on the ellipsoid", size=28))), self.KEY, 0.5)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Constant size, shape and orientation", GREYN, 29, head="Orbit in module 3")), ("A real orbit changes", callout("Perturbations and manoeuvres", AMBER, 29, head="Real orbit")), ("The next module treats", note("Module 4  Perturbations and special orbits", size=36))), self.KEY, 0.7)
