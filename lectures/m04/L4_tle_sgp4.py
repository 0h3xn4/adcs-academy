"""m04.L4 TLEs, SGP4 and ground tracks: the pictures (script: L4_tle_sgp4.script.md).

The element set is the one of the ISS in the documentation of the sgp4 package (2.27, "Usage"). Not shown, because they are exercises
of the course: the sum of a checksum, a semi-major axis from the mean motion, a longitude from a right ascension and the sidereal
angle, the elevation and the coverage for a spherical Earth, and how the difference between a J2 propagator and SGP4 develops."""

from datetime import datetime, timedelta

from sgp4.api import WGS72, WGS84, Satrec
from sgp4.io import compute_checksum

from adcs_academy.lecture_land import LAND_OUTLINES
from adcs_academy.lecture_pro import *  # noqa: F403

D = DEGREES
RE, WE, DAY = 6378.137, 7.292115e-5, 86400.0                              # km, rad/s, s
F = 1 / 298.257223563
E2 = F * (2 - F)
L1 = "1 25544U 98067A   19343.69339541  .00001764  00000-0  38792-4 0  9991"
L2 = "2 25544  51.6439 211.2001 0007417  17.6667  85.6398 15.50103472202482"
assert len(L1) == len(L2) == 69 and all(compute_checksum(q) == int(q[68]) for q in (L1, L2))
SAT = Satrec.twoline2rv(L1, L2, WGS72)
JD0 = SAT.jdsatepoch + SAT.jdsatepochF
EPOCH = datetime(2019, 1, 1) + timedelta(days=343.69339541 - 1)
assert EPOCH.strftime("%d %b %Y %H:%M:%S") == "09 Dec 2019 16:38:29" and round(1440 / 15.50103472) == 93


def rv(t, s=SAT):
    """Position and velocity (TEME, km and km/s) t seconds after the epoch."""
    e, r, v = s.sgp4(SAT.jdsatepoch, SAT.jdsatepochF + t / DAY)
    assert e == 0
    return np.array(r), np.array(v)


R0, V0 = rv(0)
V = np.linalg.norm(V0)
assert round(V, 2) == 7.66 and round(1e-4 * D * np.linalg.norm(R0) * 1e3) == 12


def other(bstar):
    """The same elements with another drag parameter."""
    s = Satrec()
    s.sgp4init(WGS72, "i", SAT.satnum, JD0 - 2433281.5, bstar, SAT.ndot, SAT.nddot, SAT.ecco, SAT.argpo, SAT.inclo, SAT.mo, SAT.no_kozai, SAT.nodeo)
    return s


def apart(s, days):
    return np.linalg.norm(rv(days * DAY, s)[0] - rv(days * DAY)[0])


def kepler_state():
    """The mean elements in the formulas of the two-body problem (mu of WGS-72)."""
    mu, e, E = 398600.8, SAT.ecco, SAT.mo
    a = (mu / (SAT.no_kozai / 60) ** 2) ** (1 / 3)
    for _ in range(30):
        E = SAT.mo + e * np.sin(E)
    r = np.array([a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E), 0])
    return R3(SAT.nodeo).T @ R1(SAT.inclo).T @ R3(SAT.argpo).T @ r


def osc():
    """Osculating semi-major axis (km) over three revolutions, difference from its average."""
    t = np.arange(0, 3 * 5570.0, 60)
    a = np.array([1 / (2 / np.linalg.norm(r) - v @ v / 398600.8) for r, v in map(rv, t)])
    return t / 5570, a - a.mean()


def gmst(jd):
    T = (jd - 2451545) / 36525
    return (67310.54841 + (876600 * 3600 + 8640184.812866) * T + .093104 * T ** 2 - 6.2e-6 * T ** 3) % DAY / 240 * D


def precession(jd):
    """From J2000 to the mean equator and equinox of the date (IAU 1976)."""
    T, s = (jd - 2451545) / 36525, PI / 648000
    z, th, zz = (2306.2181 * T + .30188 * T * T) * s, (2004.3109 * T - .42665 * T * T) * s, (2306.2181 * T + 1.09468 * T * T) * s
    return R3(-zz) @ R2(th) @ R3(-z)


def ecef(t, sign=1):
    return R3(gmst(JD0) + sign * (gmst(JD0 + t / DAY) - gmst(JD0))) @ rv(t)[0]


def geo(r):
    """Geodetic latitude, longitude (deg), height (km)."""
    p = np.hypot(r[0], r[1])
    q = np.arctan2(r[2], p)
    for _ in range(8):
        N = RE / np.sqrt(1 - E2 * np.sin(q) ** 2)
        q = np.arctan2(r[2] + N * E2 * np.sin(q), p)
    return q / D, np.arctan2(r[1], r[0]) / D, p / np.cos(q) - N


def site(lat, lon, h):
    la, lo = lat * D, lon * D
    N = RE / np.sqrt(1 - E2 * np.sin(la) ** 2)
    up = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    return up * np.array([N + h, N + h, N * (1 - E2) + h]), up


POS, UPV = site(48, 11, .5)


def look(t, late=0.0):
    """Elevation (deg), distance (km), direction from the station. late: error of the position along the track, in seconds."""
    d = R3(gmst(JD0 + t / DAY)) @ rv(t + late)[0] - POS
    n = np.linalg.norm(d)
    return np.arcsin(d @ UPV / n) / D, n, d / n


PT = np.arange(-160, 510, 1.0)                                                      # first pass
PE, PD = np.array([look(t)[:2] for t in PT]).T
ON = PT[PE > 0]
assert round((ON[-1] - ON[0]) / 60, 1) == 10.8 and round(PE.max()) == 52 and round(PD.min(), -1) == 520 and round(PD[PE > 0][0], -2) == 2400
assert round((PT[PE.argmax()] - ON[0]) / 60, 1) == 5.4 and 6.45 < np.count_nonzero(PE > 10) / 60 < 6.6
DT = np.arange(-600, DAY - 600, 10.0)                                               # one day
DE = np.array([look(t)[0] for t in DT])
_on = DE > 0
PASS = [(DT[i], DT[j], DE[i:j + 1].max()) for i, j in zip(np.flatnonzero(_on[1:] & ~_on[:-1]), np.flatnonzero(~_on[1:] & _on[:-1]))]
assert len(PASS) == 7 and sum(p[2] > 40 for p in PASS) == 5 and sum(p[2] < 10 for p in PASS) == 2 and round((PASS[2][0] - PASS[1][1]) / 3600) == 15
MIN0, MIN10 = np.count_nonzero(DE > 0) / 6, np.count_nonzero(DE > 10) / 6
assert round(MIN0) == 70 and round(MIN10) == 33 and round(32.6 * 60 * 2 / 1000, 1) == 3.9


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    def _tle(self, marks=(), y=(1.9, 1.25), lines=(L1, L2)):
        """The two lines over the full width. marks: (line, first column, last column, colour)."""
        g, box = VGroup(), []
        for k, s in enumerate(lines):
            m = Text(s, font=MONO, font_size=24, color=INK, disable_ligatures=True).scale_to_fit_width(12.9 * len(s) / 69)
            dx = (m[-1].get_x() - m[0].get_x()) / (len(s) - 1)
            m.shift([-34 * dx - m[0].get_x(), y[k] - m[0].get_y(), 0])
            if len(m) != len(s):
                raise ValueError("one glyph for each column expected")
            for q in marks:
                if q[0] == k + 1:
                    m[q[1] - 1:q[2]].set_color(q[3])
                    box.append(Line(*[[m[0].get_x() + (c - 1) * dx, y[k] - .26, 0] for c in (q[1] - .4, q[2] + .4)], color=q[3], stroke_width=5))
            g.add(m)
        return VGroup(g, *box)

    def _fields(self, t, line, rows, note_=None):
        """The lines with marked fields, and below a table that explains them one after another: (cue, first, last, name, colour)."""
        tab = self._table(["Columns", "Field", "In the example"], [[f"{a}–{b}" if b > a else str(a), n, (L1, L2)[line - 1][a - 1:b].strip()] for _, a, b, n, _ in rows], align="lll", size=23, dy=.56, width=12.4, colors={i: r[4] for i, r in enumerate(rows)}, at=(-6.2, .55))
        self.show([self._tle(), tab.head])
        for r, x in zip(tab.r, rows):
            t.at(x[0], r, self._tle([(line, x[1], x[2], x[4])])[1])

    def _map(self, box=(-6.6, 6.6, -2.9, 2.6)):
        """A flat map. Returns the picture and the function (lon, lat) -> point."""
        w = box[1] - box[0]
        h = min(box[3] - box[2], w * 150 / 360)
        o = np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0])
        P = lambda x, y: o + np.array([w * x / 360, h * y / 150, 0])                              # noqa: E731
        g = VGroup(Rectangle(width=w, height=h, stroke_color=DIM, stroke_width=2, fill_color="#0f2136", fill_opacity=1).move_to(o))
        for Q in LAND_OUTLINES:
            Q = np.array(Q, float)
            if Q[:, 1].max() > -60:
                g.add(Polygon(*[P(x, np.clip(y, -75, 75)) for x, y in Q], stroke_width=0, fill_color="#2b4560", fill_opacity=1))
        for x in range(-120, 180, 60):
            g.add(Line(P(x, -75), P(x, 75), color=FAINT, stroke_width=2))
        for y in (-60, -30, 0, 30, 60):
            g.add(Line(P(-180, y), P(180, y), color=DIM if y == 0 else FAINT, stroke_width=2))
        g.audit_ok = True
        for m in g.get_family():
            m.audit_ok = True
        return g, P

    def _track(self, P, t0, t1, color=AMBER, sign=1):
        q = [geo(ecef(x, sign))[1::-1] for x in np.linspace(t0, t1, max(8, int((t1 - t0) / 40)))]
        runs = [[q[0]]]
        for a, b in zip(q, q[1:]):
            if abs(b[0] - a[0]) > 180:
                e = 180 if a[0] > 0 else -180
                y = a[1] + (b[1] - a[1]) * (e - a[0]) / (b[0] - a[0] + 2 * e)
                runs[-1].append((e, y))
                runs.append([(-e, y)])
            runs[-1].append(b)
        return VGroup(*[VMobject(color=color, stroke_width=5).set_points_as_corners([P(*x) for x in r]) for r in runs if len(r) > 1])

    def _nodes(self):
        """Crossings of the equator to the north: (time, longitude)."""
        t = np.arange(0, DAY, 30.0)
        g = np.array([geo(ecef(x)) for x in t])
        out = []
        for k in np.flatnonzero((g[:-1, 0] < 0) & (g[1:, 0] >= 0)):
            q = -g[k, 0] / (g[k + 1, 0] - g[k, 0])
            out.append((t[k] + 30 * q, g[k, 1] + q * ((g[k + 1, 1] - g[k, 1] + 180) % 360 - 180)))
        assert round(np.abs(g[:, 0]).max(), 1) == 51.8
        return out

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 4   Perturbations and special orbits   |   Lecture 4", CYAN, 24), para("TLEs, SGP4 and ground tracks", 12, 44, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        b = [node(s, 2.75, 1.15, c, at=(x, -1.9, 0), size=25) for s, c, x in (("Two-line element set", AMBER, -5.3), ("SGP4", CYAN, -1.75), ("Earth-fixed position", FAINT, 1.8), ("Pass over a station", OKAY, 5.3))]
        self.show([head])
        t.at("The abbreviation is", self._tle(y=(.45, -.2)))
        t.at("It is the input", b[0], link(b[0], b[1]), b[1])
        t.at("the way from its", link(b[1], b[2]), b[2], link(b[2], b[3]), b[3])

    def p_open_2(self, t):
        self.steps(t, (("", label("Applications", CYAN, 28, weight="BOLD")), ("A ground station points", callout("Predicted direction and time", AMBER, 28, head="Antenna pointing")), ("A team checks its", callout("Comparison with an independent orbit", OKAY, 28, head="Orbit determination")), ("a mission control screens", callout("First filter against the catalogue, for example ERS-2 and Envisat", ERR, 28, head="Conjunction screening"))), gap=0.45)

    def p_open_3(self, t):
        off = np.linalg.norm(kepler_state() - R0)
        j = np.linalg.norm(precession(JD0).T @ R0 - R0)
        q = np.linspace(0, 1.57, 2000)
        assert round(off, 1) == 7.6 and round(j) == 17 and round((q - np.arctan((1 - E2) * np.tan(q))).max() * RE) == 21
        tab = self._table(["Error of interpretation", "Error of the position"], [["Mean elements used as osculating elements", "7.6 km"], ["TEME coordinates used as J2000", "17 km"], ["Geocentric instead of geodetic latitude", "up to 21 km"]], align="lr", size=28, dy=1.0, width=12.4, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("elements that are used", tab.r[0])
        t.at("Coordinates in the wrong", tab.r[1])
        t.at("the wrong definition of", tab.r[2])
        t.at("The software reports none", callout("No error message: every number looks plausible", ERR, 28)(12.4).move_to([0, -2.4, 0]))

    def p_open_4(self, t):
        L, R_ = self.split(0.5, 0.7)
        a = self.ledger((L[0], L[1], -2.6, 1.9), label("Assumed", CYAN, 27, weight="BOLD"), bullet("Kepler elements"), bullet("Secular effects of J2"), bullet("Sidereal angle"))
        b = self.ledger((R_[0], R_[1], -2.6, 1.9), label("Your tasks in the lesson", CYAN, 27, weight="BOLD"), bullet("Elevation above a spherical Earth"), bullet("Parser with checksum"), bullet("Comparison with your propagator"))
        self.show([a[0], a[1]])
        t.at("the secular effects of", a[2])
        t.at("the sidereal angle", a[3])
        t.at("The elevation above", b[0], b[1])
        t.at("the parser with", b[2])
        t.at("the comparison with your", b[3])

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("The first three describe", "the fields and", "the meaning of mean", "Then we treat", "its accuracy", "The last three sections", "calculate the ground track", "the passes over a"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("validate an element set", bullet("Validate an element set and state what its fields mean", size=28)), ("run the propagator", bullet("Run the propagator with the correct constants and units", size=28)), ("estimate the error", bullet("Estimate the error from the age of the set", size=28)), ("transform the position", bullet("Transform the position into geodetic coordinates", size=28)), ("calculate the passes", bullet("Calculate the passes over a station", size=28))), self.WIDE, 0.42)

    # -- 1 format -------------------------------------------------------------------------------------------------------------
    def p_tle_1(self, t):
        tab = self._table(["Element set of this lecture", ""], [["Object", "International Space Station"], ["Epoch", "9 December 2019"], ["Source", "Documentation of the sgp4 library"]], align="ll", size=26, dy=.85, width=12.4, at=(-6.2, 0.2))
        self.show([self._tle(), tab.head])
        for s, r in zip(("It belongs to the", "the ninth of December", "The documentation of the"), tab.r):
            t.at(s, r)

    def p_tle_2(self, t):
        led = self.ledger((-6.0, 6.2, -3.1, 0.6), callout("Fields defined only by column numbers", CYAN, 27, head="Format from punched cards"), callout("Line 2, columns 9 to 16", AMBER, 27, head="Inclination"), note("Never split a line at the blanks.", ERR, 27), gap=0.4)
        self.show([self._tle()])
        t.at("A field is defined", led[0])
        t.at("The inclination, for example", self._tle([(2, 9, 16, AMBER)])[1], led[1])
        t.at("A blank is therefore", led[2])

    def p_tle_3(self, t):
        self._fields(t, 1, (("the catalogue number", 3, 7, "Catalogue number", CYAN), ("the international designator", 10, 17, "International designator", OKAY), ("the epoch", 19, 32, "Epoch: year, day of the year", AMBER), ("two derivatives of", 34, 52, "Derivatives of the mean motion", GREYN), ("the drag parameter B", 54, 61, "Drag parameter B*", ERR)))

    def p_tle_4(self, t):
        tab = self._table(["Columns", "Field", "Columns", "Field"], [["9–16", "Inclination", "35–42", "Argument of perigee"], ["18–25", "Right ascension of the node", "44–51", "Mean anomaly"], ["27–33", "Eccentricity", "53–63", "Mean motion"]], align="llll", size=25, dy=.8, width=12.6, at=(-6.3, .3))
        k = VGroup(*tab.head[:2], tab.head[-1])
        self.show([self._tle(), k])
        cell = lambda i, a: VGroup(*tab.r[i][a:a + 2])                                             # noqa: E731
        for s, i, a, c0, c1, c in (("come the inclination", 0, 0, 9, 16, C1), ("the right ascension of", 1, 0, 18, 25, OKAY), ("the eccentricity", 2, 0, 27, 33, C3), ("the argument of perigee", 0, 2, 35, 42, AMBER), ("the mean anomaly", 1, 2, 44, 51, CYAN), ("the mean motion", 2, 2, 53, 63, GREYN)):
            x = cell(i, a).set_color(c)
            t.at(s, x, self._tle([(2, c0, c1, c)])[1], *([tab.r[i][-1]] if a == 0 else []), *([VGroup(*tab.head[2:4])] if c0 == 35 else []))

    def p_tle_5(self, t):
        assert [sum(int(c) if c.isdigit() else c == "-" for c in q[:68]) % 10 for q in (L1, L2)] == [int(L1[68]), int(L2[68])]
        led = [callout(a, c, 27, head=h)(w).move_to([x, y, 0]) for a, c, h, w, x, y in (("Digits in columns 1 to 68, modulo 10; a minus sign counts as 1", CYAN, "Sum", 12.4, 0, -.3), ("One wrong digit", OKAY, "Always detected", 6.0, -3.2, -2.1), ("Two digits in the wrong order", ERR, "Not detected", 6.0, 3.2, -2.1))]
        self.show([self._tle([(1, 69, 69, AMBER), (2, 69, 69, AMBER)])])
        t.at("It is the sum", led[0])
        t.at("One wrong digit always", led[1])
        t.at("Two digits in the", led[2])

    def p_tle_6(self, t):
        bad = L2[:16] + L2[17:]
        assert bad[17:25] == "11.2001 " and len(bad) == 68 and L2[17:25] == "211.2001"
        a = self._tle([(2, 18, 25, OKAY)], y=(9, 1.7))
        b = self._tle([(2, 18, 25, ERR)], y=(9, -.4), lines=(L1, bad))
        self.show([label("Correct line, columns 18 to 25", DIM, 23).move_to([-6.3, 2.3, 0], aligned_edge=LEFT), a[0][1], a[1]])
        t.at("In our example one", label("One blank less in column 17", ERR, 23).move_to([-6.3, .2, 0], aligned_edge=LEFT), b[0][1])
        t.at("makes eleven degrees out", b[1], label("211.2001°", OKAY, 26).move_to([-2.45, 1.02, 0]), label("11.2001°", ERR, 26).move_to([-2.45, -1.08, 0]))
        t.at("The sum of the digits", callout("Unchanged", ERR, 27, head="Sum of the digits")(5.9).move_to([-3.2, -2.35, 0]))
        t.at("The length of the line", callout("68 characters instead of 69", OKAY, 27, head="Length")(5.9).move_to([3.2, -2.35, 0]))

    def p_tle_7(self, t):
        self.steps(t, (("", label("Checks of a reader", CYAN, 28, weight="BOLD")), ("Both lines have", bullet("Length: 69 characters", size=28)), ("They begin with", bullet("Line numbers: 1 and 2", size=28)), ("Both contain the same", bullet("The same catalogue number in both lines", size=28)), ("Both checksums are", bullet("Both checksums", size=28)), ("all values are in", bullet("Physical range of all values", size=28)), ("A set that fails", callout("Reject the set with a message, never repair it automatically", ERR, 27))), self.WIDE, 0.34)

    def p_tle_8(self, t):
        self.steps(t, (("", callout("Five digits in the format, 100,000 and more since July 2026", ERR, 28, head="Catalogue number")), ("One extension of the", callout("First digit replaced by a letter, E8493 = 148493", AMBER, 28, head="Alpha-5")), ("The long-term replacement", callout("Orbit Mean Elements Message: named fields; CSV, JSON or XML", CYAN, 28, head="OMM")), ("It contains the same", note("The same mean elements in all formats", OKAY, 27))), gap=0.45)

    def p_tle_9(self, t):
        self.steps(t, (("", callout("Fixed columns, weak checksum", CYAN, 28, head="Two-line element set")), ("Read it by columns", callout("Length, line and catalogue numbers, checksums, ranges", AMBER, 28, head="Checks")), ("reject a set", callout("Reject, don't repair", ERR, 28, head="Defective set"))), self.KEY, 0.5)

    # -- 2 fields -------------------------------------------------------------------------------------------------------------
    def p_fld_1(self, t):
        assert SAT.ecco == 0.0007417
        led = self.ledger((-6.0, 6.2, -3.1, 0.6), callout("Degrees, 4 decimals: 0.0001° corresponds to 12 m", CYAN, 28, head="Angles"), callout(MathTex(r"0007417\ \rightarrow\ e = 0.0007417", font_size=42, color=INK), AMBER, head="Eccentricity: implied decimal point"), note("Without the point: e = 7417, outside of the range 0 ≤ e < 1", ERR, 25), gap=0.4)
        self.show([self._tle([(2, 9, 16, CYAN), (2, 18, 25, CYAN)])])
        t.at("One unit of the", led[0])
        t.at("The eccentricity has", self._tle([(2, 27, 33, AMBER)])[1], led[1])
        t.at("A reader that forgets", led[2])

    def p_fld_2(self, t):
        led = self.ledger((-6.0, 6.2, -2.9, 0.3), callout("15.5 revolutions per day, 93 min per revolution", AMBER, 28, head="Mean motion"), callout("Published value: Kozai. Equations of SGP4: Brouwer", CYAN, 28, head="Definition of the mean value"), note("The propagator converts it internally.", DIM, 26), gap=0.45)
        self.show([self._tle([(2, 53, 63, AMBER)])])
        t.at("The station makes about", led[0])
        t.at("The published value is", led[1])
        t.at("The propagator converts", led[2])

    def p_fld_3(self, t):
        tab = self._table(["Part", "Text", "Meaning"], [["Year", "19", "57–99: 19xx,  00–56: 20xx"], ["Day of the year", "343", "9 December,  1 = 1 January"], ["Fraction", ".69339541", "16:38:29 UTC"]], align="lll", size=27, dy=.85, width=12.4, colors={0: CYAN, 1: AMBER, 2: OKAY}, at=(-6.2, .3))
        self.show([self._tle([(1, 19, 32, AMBER)]), tab.head])
        t.at("The first two digits", tab.r[0])
        t.at("Then follows the day", tab.r[1])
        t.at("In our example day", tab.r[2])

    def p_fld_4(self, t):
        a, b = R0, rv(DAY)[0]
        g = np.degrees(np.arccos(a @ b / np.linalg.norm(a) / np.linalg.norm(b)))
        assert 170 < g <= 180
        o = np.array([-3.4, -.35, 0])
        R = 2.1
        p, q = (o + R * np.array([np.cos(x), np.sin(x), 0]) for x in (40 * D, (40 + g) * D))
        led = self.ledger(self.TX, callout("1 January counted as 0", ERR, 28, head="Defect"), callout("One day, 15.5 revolutions", AMBER, 28, head="Error of the time"), callout("Almost on the opposite side", CYAN, 28, head="Error of the position"), gap=0.6)
        self.show([Circle(radius=1.7, stroke_color="#3d6f9e", stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(o), Circle(radius=R, color=DIM, stroke_width=3).move_to(o), Dot(p, radius=.12, color=OKAY), label("correct", OKAY, 23).move_to(o + 2.85 * unit(p - o) + .2 * RIGHT)])
        t.at("If the first of", led[0])
        t.at("fifteen and a half", led[1])
        t.at("The calculated position is", Dot(q, radius=.12, color=ERR), label("calculated", ERR, 23).move_to(o + 2.85 * unit(q - o) + .25 * LEFT), led[2])

    def p_fld_5(self, t):
        assert abs(SAT.bstar - .38792e-4) < 1e-12
        led = self.ledger((-6.0, 6.2, -3.15, 0.75), eq(r"B^* \sim \frac{C_D\,A}{m}", size=44, color=AMBER), callout("Large value: strong drag. The inverse of B in this course", CYAN, 27), callout(MathTex(r"38792\text{-}4\ \rightarrow\ 0.38792 \cdot 10^{-4}\ \text{per Earth radius}", font_size=38, color=INK), OKAY, head="Format"), gap=0.35)
        self.show([self._tle([(1, 54, 61, AMBER)])])
        t.at("It is proportional to", led[0])
        t.at("So a large value", led[1])
        t.at("The unit is one", led[2])

    def p_fld_6(self, t):
        self.steps(t, (("", callout("Free parameter of the orbit determination", CYAN, 29, head="B*")), ("Manoeuvres, solar radiation", callout("Manoeuvres, solar radiation pressure, gravity model", AMBER, 29, head="Absorbs errors")), ("It can even be", callout("Can be negative", ERR, 29, head="Sign")), ("Don't derive the mass", note("Don't derive the mass or the area from it.", ERR, 28))), gap=0.45)

    def p_fld_7(self, t):
        s, d = other(0.0), np.linspace(0, 14, 57)
        y = [apart(s, x) for x in d]
        q = [apart(s, x) for x in (1, 3, 7, 14)]
        assert [round(x) for x in q] == [1, 9, 47, 186] and 3.6 < q[3] / q[2] < 4.4
        p = Plot(self.FIG, (0, 14), (0, 200), "Time after the epoch, days", "Difference of the positions with B* = 0, km", [0, 2, 4, 6, 8, 10, 12, 14], [0, 50, 100, 150, 200])
        led = self.ledger(self.TXT, callout("9 km", CYAN, 29, head="3 days"), callout("47 km", AMBER, 29, head="7 days"), callout("186 km", ERR, 29, head="14 days"), gap=0.5)
        self.show([p, p.line(d, y, AMBER, 5)])
        t.at("after three days nine", p.dots([3], q[1:2], CYAN, .1), led[0])
        t.at("after seven days", p.dots([7], q[2:3], AMBER, .1), led[1])
        t.at("After two weeks", p.dots([14], q[3:], ERR, .1), led[2])

    def p_fld_8(self, t):
        self.steps(t, (("", callout("Angles in degrees, mean motion in revolutions per day", CYAN, 30, head="Units")), ("the epoch in", callout("UTC, 1 = 1 January", AMBER, 30, head="Epoch")), ("B star is a", callout("Parameter of the fit, not a property of the satellite", ERR, 30, head="B*"))), self.KEY, 0.6)

    # -- 3 mean elements ------------------------------------------------------------------------------------------------------
    def p_mean_1(self, t):
        L, R_ = self.split(0.5, 0.7, (-6.3, 6.3, -3, 2.2))
        a = self.ledger((L[0], L[1], -1.0, 1.9), callout("Follow from position and velocity at one moment", CYAN, 27, head="Osculating elements"))
        b = self.ledger((R_[0], R_[1], -1.0, 1.9), callout("Mean values, constants of an analytical theory", AMBER, 27, head="Elements of the set"))
        self.show([a[0]])
        t.at("The elements in the set", b[0])
        t.at("This difference is", callout("Use the set only with its own propagator", ERR, 30, head="Rule")(12.6).move_to([0, -1.5, 0]))

    def p_mean_2(self, t):
        x, y = osc()
        assert round(np.ptp(y)) == 12 and np.count_nonzero((y[1:-1] > y[:-2]) & (y[1:-1] > y[2:])) == 6
        p = Plot(self.FIG, (0, 3), (-8, 8), "Revolutions", "Osculating semi-major axis, deviation from its average, km", [0, 1, 2, 3], [-8, -4, 0, 4, 8])
        led = self.ledger(self.TXT, callout("Osculating values from the states of SGP4", CYAN, head="Curve"), callout("Two periods per revolution", AMBER, head="Flattening of the Earth"), callout("12 km", ERR, 30, head="Highest to lowest value"), gap=0.6)
        self.show([p])
        t.at("The plot shows", Create(p.line(x, y, AMBER, 5)), led[0], rt=1.5)
        t.at("The flattening of", led[1])
        t.at("The distance between", led[2])

    def p_mean_3(self, t):
        x = np.linspace(0, 10, 400)
        p = Plot(self.FIG, (0, 10), (0, 6), "Time", "Element, principle", [], [])
        sec, lp = 1.2 + .28 * x, .7 * np.sin(.75 * x)
        led = self.ledger(self.TXT, callout("Grows with time", GREYN, head="Secular"), callout("Rotation of the perigee", CYAN, head="Long-periodic"), callout("Revolution or a fraction", AMBER, head="Short-periodic"), note("Mean element: without the periodic terms", INK, 24), gap=0.4)
        self.show([p])
        t.at("The secular part", p.line(x, sec, GREYN, 5), led[0])
        t.at("The long-periodic part", p.line(x, sec + lp, CYAN, 4), led[1])
        t.at("The short-periodic part", p.line(x, sec + lp + .4 * np.sin(9 * x), AMBER, 3), led[2])
        t.at("A mean element contains", led[3])

    def p_mean_4(self, t):
        self.steps(t, (("", callout("Definition depends on the theory", CYAN, 29, head="Mean element")), ("The definitions of Kozai", callout("Different numbers for the same orbit", AMBER, 29, head="Kozai and Brouwer")), ("Mean elements of different", callout("Can't be exchanged between theories", ERR, 29, head="Consequence")), ("It is a constant", note("A constant of a particular set of equations, not an average of data", DIM, 26))), gap=0.45)

    def p_mean_5(self, t):
        d, h = kepler_state() - R0, unit(np.cross(R0, V0))
        c = [abs(d @ unit(R0)), abs(d @ np.cross(h, unit(R0))), abs(d @ h)]
        assert [round(x, 1) for x in (*c, np.linalg.norm(d))] == [6.8, 2.5, 2.3, 7.6]
        tab = self._table(["Difference at the epoch", ""], [["Radial", "6.8 km"], ["Along the track", "2.5 km"], ["Across the track", "2.3 km"], ["Total", "7.6 km"]], align="lr", size=29, dy=.84, width=10.4, colors={0: ERR, 3: AMBER}, at=(-5.2, 2.2))
        self.show([tab.head])
        t.at("The difference is", tab.r[3])
        t.at("Almost seven of them", tab.r[0], tab.r[1], tab.r[2])
        t.at("This is the error", callout("Error at the time zero, before any propagation", ERR, 28)(10.4).move_to([0, -2.65, 0]))

    def p_mean_6(self, t):
        b = [node(s, w, 1.2, c, at=(x, 1.2, 0), size=24) for s, c, x, w in (("Element set", AMBER, -5.4, 2.4), ("SGP4 at the epoch", CYAN, -1.9, 2.6), ("Position, velocity", FAINT, 1.8, 2.6), ("Numerical propagator", OKAY, 5.4, 2.6))]
        led = self.ledger((-6.0, 6.2, -3.1, 0.0), callout("TEME: transform it first (section 6)", AMBER, 27, head="Frame of the state"), callout("Not better than the set itself", ERR, 27, head="Accuracy"), gap=0.4)
        self.show([b[0]])
        t.at("run S G P", link(b[0], b[1]), b[1])
        t.at("use its position", link(b[1], b[2]), b[2], link(b[2], b[3]), b[3])
        t.at("It is given in", led[0])
        t.at("The accuracy is still", led[1])

    def p_mean_7(self, t):
        b = [node(s, 2.8, 1.2, c, at=(x, 1.35, 0), size=24) for s, c, x in (("Mean elements, B*", AMBER, -5.2), ("SGP4", CYAN, -1.2), ("Difference", ERR, 2.8))]
        o = node("Observations", 2.8, 1.0, OKAY, at=(2.8, -.6, 0), size=24)
        self.show([callout("No simple formula from a state to a set", ERR, 27)(12.4).move_to([0, -2.6, 0])])
        t.at("A new set is", *b, link(b[0], b[1]), link(b[1], b[2]))
        t.at("The mean elements and", o, link(o, b[2]), link(b[2], b[0], "correction, least squares", via=[(2.8, 2.45), (-5.2, 2.45)], side=DOWN, size=22))
        t.at("For low orbits", label("about 10 days in low orbits", DIM, 22).move_to([-1.0, -.6, 0]))

    def p_mean_8(self, t):
        self.steps(t, (("", callout("Mean elements of a particular theory", CYAN, 30, head="Element set")), ("Used as osculating", callout("Kilometres already at the epoch", ERR, 30, head="Used as osculating elements")), ("Convert them only", callout("Run the propagator that belongs to them", OKAY, 30, head="Conversion"))), self.KEY, 0.6)

    # -- 4 SGP4 ---------------------------------------------------------------------------------------------------------------
    def p_sgp_1(self, t):
        tab = self._table(["Year", "Step"], [["1960s", "Development of the simplified general perturbations models"], ["1980", "Spacetrack Report No. 3: equations and source code"], ["2006", "Corrected code with test cases (Vallado et al.)"], ["Today", "Basis of the common libraries"]], align="ll", size=27, dy=1.0, width=12.6, colors={3: AMBER}, at=(-6.3, 2.0))
        self.show([tab.head, tab.r[0]])
        for s, r in zip(("In nineteen eighty", "In two thousand and", "The common libraries"), tab.r[1:]):
            t.at(s, r)

    def p_sgp_2(self, t):
        b = [node(s, 2.35, 1.35, c, at=(x, .7, 0), size=22) for s, c, x in (("Mean elements at the epoch", AMBER, -5.5), ("Secular rates: gravity, drag", FAINT, -2.75), ("Long-periodic terms", FAINT, 0), ("Short-periodic terms", FAINT, 2.75), ("Position, velocity", OKAY, 5.5))]
        self.show([b[0]])
        t.at("The mean elements are", link(b[0], b[1]), b[1])
        t.at("Then the long-periodic", link(b[1], b[2]), b[2])
        t.at("the short-periodic terms", link(b[2], b[3]), b[3])
        t.at("The last step", link(b[3], b[4]), b[4])
        t.at("There is no integration", callout("No integration: the calculation time doesn't depend on the prediction interval", CYAN, 27)(12.4).move_to([0, -1.6, 0]))

    def p_sgp_3(self, t):
        tab = self._table(["Force", "Model in SGP4"], [["Gravity of the Earth", "a few zonal terms"], ["Drag", "static density, exponential decrease"], ["Sun, Moon, resonances", "partly included"], ["Present solar activity", "no input"]], align="ll", size=28, dy=1.0, width=12.4, colors={3: ERR}, at=(-6.2, 2.0))
        self.show([tab.head])
        for s, r in zip(("The gravity field has", "The density of the", "The attraction of the", "The present solar activity"), tab.r):
            t.at(s, r)

    def p_sgp_4(self, t):
        a = (398600.8 * (225 * 60 / (2 * PI)) ** 2) ** (1 / 3)
        assert round(a - RE, -2) == 5900
        o, k = np.array([-3.4, -.3, 0]), 1.15 / RE
        led = self.ledger(self.TX, callout("Period below 225 min", OKAY, 28, head="SGP4"), callout("225 min and longer: Sun, Moon, resonances", AMBER, 28, head="Deep space, SDP4"), callout("Sets from both branches", CYAN, 28, head="Test"), gap=0.6)
        self.show([Circle(radius=RE * k, stroke_color="#3d6f9e", stroke_width=3, fill_color="#12304d", fill_opacity=1).move_to(o), led[0]])
        t.at("a second branch of", led[1])
        t.at("The limit corresponds", Circle(radius=a * k, color=AMBER, stroke_width=5).move_to(o), label("225 min, 5900 km", AMBER, 23).move_to(o + (a * k + .3) * DOWN))
        t.at("A complete test therefore", led[2])

    def p_sgp_5(self, t):
        g = Satrec.twoline2rv(L1, L2, WGS84)
        q = [apart(g, x) for x in (0, 14)]
        assert round(q[0] * 1e3) == 15 and round(q[1], 1) == .5
        self.steps(t, (("", callout("Constants of 1972 (WGS-72)", OKAY, 29, head="Default of the library")), ("because the published", note("The published sets are most likely produced with them.", DIM, 26)), ("More modern constants make", callout("Less accurate results with these sets", ERR, 29, head="WGS-84")), ("In our example the", callout("15 m at the epoch, 0.5 km after 14 days", AMBER, 29, head="Difference in the example"))), gap=0.45)

    def p_sgp_6(self, t):
        tab = self._table(["Interface", "Property", "What to do"], [["Time", "Julian date in two numbers", "keep both parts"], ["Output", "km and km/s", "convert to m and m/s"], ["Error code", "0 = valid", "check before use"]], align="lll", size=28, dy=1.05, width=12.6, colors={0: CYAN, 1: AMBER, 2: ERR}, at=(-6.3, 2.2))
        self.show([tab.head])
        t.at("The time is a", tab.r[0])
        t.at("The output is in", tab.r[1])
        t.at("the function returns an", tab.r[2])
        t.at("If it isn't zero", callout("Code not zero: don't use the position", ERR, 28)(12.6).move_to([0, -2.5, 0]))

    def p_sgp_7(self, t):
        e, r, _ = SAT.sgp4(2458826.5, 0.8625)
        assert e == 0 and [round(x, 2) for x in r] == [-6088.92, -936.14, -2866.44]
        self.steps(t, (("", eq(r"\mathbf r = [-6088.92\ \ -936.14\ \ -2866.44]^T\ \text{km}", size=46, color=AMBER, cap="Example on 9 December 2019, 20:42:00 UTC, TEME")), ("Different implementations of", callout("Agree within 0.1 mm", OKAY, 29, head="Implementations")), ("A deviation of metres", callout("Other constants, other time or other version", ERR, 29, head="Deviation of metres"))), gap=0.65)

    def p_sgp_8(self, t):
        self.steps(t, (("", callout("Closed formulas, simplified force model", CYAN, 30, head="SGP4")), ("Use it with the", callout("Constants of 1972, units, error code", AMBER, 30, head="Integration")), ("verify the integration", callout("Published test cases", OKAY, 30, head="Verification"))), self.KEY, 0.6)

    # -- 5 accuracy -----------------------------------------------------------------------------------------------------------
    def p_acc_1(self, t):
        self.steps(t, (("", callout("No covariance, no quality flag", ERR, 29, head="Element set")), ("The user has to", note("The user has to assume the error.", DIM, 27)), ("For theories of this", callout("At best about 1 km", AMBER, 31, head="Total position error at the epoch")), ("This is a property", note("A property of the model, not of the computer", DIM, 27))), gap=0.55)

    def p_acc_2(self, t):
        x = np.array([0, 14.0])
        p = Plot(self.FIG, (0, 14), (0, 45), "Time after the epoch, days", "Error of the position, km", [0, 2, 4, 6, 8, 10, 12, 14], [0, 10, 20, 30, 40])
        P = [*p.at(x, x), *p.at(x[::-1], 3 * x[::-1])]
        led = self.ledger(self.TXT, callout("1 to 3 km per day", CYAN, 28, head="Documentation"), callout("1.5 km per day", AMBER, 28, head="Four satellites, laser data"), callout("No manoeuvres", OKAY, 28, head="Valid for"), gap=0.6)
        self.show([p])
        t.at("The documentation of", Polygon(*P, stroke_width=0, fill_color=CYAN, fill_opacity=.25), led[0])
        t.at("A study with four", p.line(x, 1.5 * x, AMBER, 5), led[1])
        t.at("The spherical satellites", led[2])

    def p_acc_3(self, t):
        rows = [[f"{d} day" + "s" * (d > 1), f"{d}–{3 * d} km", f"{d / V:.1f}–{3 * d / V:.1f} s"] for d in (1, 3, 7, 14)]
        assert rows[2] == ["7 days", "7–21 km", "0.9–2.7 s"]
        tab = self._table(["Age", "Position", "Time along the track"], rows, align="lrr", size=29, dy=.84, width=11.6, colors={2: AMBER}, at=(-5.8, 2.1))
        self.show([tab.head])
        t.at("After three days", tab.r[0], tab.r[1])
        t.at("after seven days", tab.r[2], tab.r[3])
        t.at("If the whole error", callout(f"Orbital velocity {V:.2f} km/s", CYAN, 27)(11.6).move_to([0, -2.6, 0]))

    def p_acc_4(self, t):
        b = [node(s, 2.8, 1.25, c, at=(x, 1.1, 0), size=24) for s, c, x in (("Error of the density", ERR, -4.8), ("Error of the period", AMBER, 0), ("Growing error along the track", CYAN, 4.8))]
        self.show([label("Low orbits: drag", CYAN, 27, weight="BOLD").move_to([-6.6, 2.35, 0], aligned_edge=LEFT)])
        t.at("An error of the", b[0], link(b[0], b[1]), b[1])
        t.at("the position along the", link(b[1], b[2]), b[2])
        t.at("During a geomagnetic storm", callout("The error grows faster than in the table", ERR, 28, head="Geomagnetic storm")(12.4).move_to([0, -.9, 0]))
        t.at("After such an event", callout("Use a new set as soon as one is available", OKAY, 28)(12.4).move_to([0, -2.45, 0]))

    def p_acc_5(self, t):
        a = np.linalg.norm(R0)
        v = np.sqrt(398600.8 / a)
        a2 = 1 / (2 / a - (v + 1e-3) ** 2 / 398600.8)
        s = (1 - (a / a2) ** 1.5) * v * DAY
        assert round(s, -1) == 260
        self.steps(t, (("", callout("No input for thrust: the set becomes invalid", ERR, 29, head="Manoeuvre")), ("A change of only", callout("260 km along the track after one day", AMBER, 31, head="1 m/s in the direction of flight")), ("Your own planned manoeuvres", callout("Mark manoeuvres in the processing; no old set after them", OKAY, 29, head="Operation"))), gap=0.7)

    def p_acc_6(self, t):
        b = [node(s, 3.4, 1.3, c, at=(x, .9, 0), size=24) for s, c, x in (("All catalogued objects", FAINT, -4.7), ("Filter with element sets", AMBER, 0), ("Orbits with covariance", OKAY, 4.7))]
        self.show([callout("Far too many possible collisions, each with a small probability", ERR, 28, head="Decision with element sets alone")(12.8).move_to([0, -1.6, 0])])
        t.at("They are suitable as", b[0], link(b[0], b[1]), b[1])
        t.at("which selects the objects", link(b[1], b[2]), b[2])

    def p_acc_7(self, t):
        o = np.array([-5.8, 1.1, 0])
        x = lambda d: o + d * 1.55 * RIGHT                                                        # noqa: E731
        dot = lambda d, c, s: VGroup(Dot(x(d), radius=.12, color=c), label(s, c, 23).next_to(x(d), UP, buff=.25))      # noqa: E731
        self.show([arrow2(o + .3 * LEFT, x(7.9), DIM, 3), label("time", DIM, 22).move_to(x(7.7) + .35 * DOWN)])
        t.at("When a new set", dot(1, CYAN, "previous epoch"), dot(5, AMBER, "new epoch"))
        t.at("propagate the previous one", arrow2(x(1.1) + .28 * DOWN, x(4.9) + .28 * DOWN, CYAN, 5), label("propagate and compare", CYAN, 23).move_to(x(3) + .62 * DOWN))
        t.at("A sudden increase of", callout("Manoeuvre, storm or wrong assignment", ERR, 28, head="Sudden increase of the difference")(12.4).move_to([0, -.9, 0]))
        t.at("As a rule", callout("About two weeks before and after the epoch", AMBER, 28, head="Useful interval")(12.4).move_to([0, -2.45, 0]))

    def p_acc_8(self, t):
        self.steps(t, (("", callout("About 1 km at the epoch, plus 1 to 3 km per day", AMBER, 30, head="Error of the position")), ("Record the age", callout("Record it with every result", CYAN, 30, head="Age of the set")), ("compare consecutive sets", callout("Compare consecutive sets", OKAY, 30, head="Quality in operation"))), self.KEY, 0.6)

    # -- 6 TEME ---------------------------------------------------------------------------------------------------------------
    def _teme(self):
        v = View(-60, 24)
        v.s, v.o = 2.3, np.array([-3.4, -.6, 0])
        g = globe(v, .55)
        f = frame3(v, lambda: np.eye(3), (r"\hat{\mathbf x}", r"\hat{\mathbf y}", r"\hat{\mathbf z}"), [GREYN] * 3, length=1.25, live=False, size=34, sw=5)
        th = np.linspace(0, 2 * PI, 120)
        e = VMobject(color=GREYN, stroke_width=2).set_points_as_corners([v.p([1.1 * np.cos(x), 1.1 * np.sin(x), 0]) for x in th])
        return v, VGroup(e, g, f)

    def p_teme_1(self, t):
        _, g = self._teme()
        led = self.ledger(self.TX, callout("True axis of the Earth at the date", CYAN, 27, head="z axis"), callout("In the true equator, but no standard axis", ERR, 27, head="x axis"), callout("Centre of the Earth, not rotating", OKAY, 27, head="Origin"), gap=0.6)
        self.show([g, label("TEME", AMBER, 28, weight="BOLD").move_to([-6.5, 2.3, 0], aligned_edge=LEFT)])
        t.at("Its z axis", led[0])
        t.at("Its x axis", led[1])
        t.at("The frame has", led[2])

    def p_teme_2(self, t):
        M = precession(JD0)
        g = np.arccos((np.trace(M) - 1) / 2)
        assert round(g / D, 2) == .28 and round(np.linalg.norm(M.T @ R0 - R0)) == 17 and round(2 * np.sin(g / 2) * np.linalg.norm(R0)) == 33
        self.steps(t, (("", callout("Precession of the axis of the Earth", CYAN, 29, head="Cause")), ("in twenty nineteen the", eq(r"\text{rotation between the frames: } 0.28^\circ", size=46, color=AMBER, cap="December 2019")), ("If we interpret the", callout("17 km at the epoch", ERR, 30, head="TEME vector used as J2000")), ("For another point of", note("Up to 33 km in the same orbit", DIM, 27))), gap=0.5)

    def p_teme_3(self, t):
        y = np.arange(2000, 2031)
        q = [2 * np.sin(np.arccos(min(1, (np.trace(precession(2451545 + 365.25 * (x - 2000))) - 1) / 2)) / 2) * np.linalg.norm(R0) for x in y]
        assert 1.6 < q[-1] - q[-2] < 1.7
        p = Plot(self.FIG, (2000, 2030), (0, 60), "Year", "Largest error in this orbit, km", [2000, 2010, 2020, 2030], [0, 20, 40, 60])
        led = self.ledger(self.TXT, callout("1.6 km per year", AMBER, 28, head="Growth"), callout("Magnitudes, energy, period", OKAY, 28, head="Still correct"), callout("Frame name in every message", ERR, 28, head="Interface"), gap=0.6)
        self.show([p, p.line(y, q, AMBER, 5), led[0]])
        t.at("The magnitudes of", led[1])
        t.at("a message with a", led[2])

    def p_teme_4(self, t):
        self.steps(t, (("", eq(r"\mathbf r_{\text{PEF}} = \mathbf R_3(\theta_{\text{GMST}})\ \mathbf r_{\text{TEME}}", size=62, color=AMBER, cap="From TEME to the Earth-fixed frame")), ("The angle is the", callout("Greenwich mean sidereal time of 1982", CYAN, 29, head="Angle")), ("It has to be", callout("Mean angle, not the apparent one", ERR, 29, head="Equinox"))), gap=0.7)

    def p_teme_5(self, t):
        assert round(gmst(JD0) / D, 1) == 327.8 and round(.9 * WE * RE * 1e3) == 419
        T = r"\theta = 67310.54841 + (876600 \cdot 3600 + 8640184.812866)\,T + 0.093104\,T^2 - 6.2 \cdot 10^{-6}\,T^3"
        self.steps(t, (("", eq(T, size=33, cap="Sidereal time in seconds; T: Julian centuries of UT1 since 2000")), ("At the epoch of", eq(r"\theta = 327.8^\circ", size=56, color=AMBER, cap="Epoch of the example")), ("The argument is", callout("UTC instead of UT1: below 0.9 s, below 420 m on the ground", ERR, 28, head="Time scale"))), (-6.3, 6.5, -2.9, 2.2), gap=0.65)

    def p_teme_6(self, t):
        d = np.linalg.norm(np.subtract([-1033.47938300, 7901.29527540, 6380.35659580], [-1033.47503130, 7901.30558560, 6380.34453270])) * 1e3
        assert round(d) == 16
        tab = self._table(["Simplification", "Effect"], [["Motion of the pole neglected", "16 m (example of the textbook)"], ["UTC used as UT1", "below 420 m"], ["For comparison: element set", "1 km and more"]], align="ll", size=28, dy=1.0, width=12.4, colors={2: AMBER}, at=(-6.2, 2.0))
        self.show([tab.head])
        t.at("In the example of", tab.r[0])
        t.at("Compared with the error", tab.r[1], tab.r[2])
        t.at("For a precise orbit", callout("Precise orbit from GPS: complete transformation", ERR, 28)(12.4).move_to([0, -2.4, 0]))

    def p_teme_7(self, t):
        b = [node(s, w, 1.25, c, at=(x, .9, 0), size=24) for s, c, x, w in (("TEME", AMBER, -4.7, 2.8), ("Pseudo Earth-fixed", CYAN, 0, 3.0), ("Standard frame", OKAY, 4.7, 3.0))]
        n = [callout(s, c, 28)(12.4).move_to([0, y, 0]) for s, c, y in (("No official definition of TEME exists", ERR, -1.2), ("Use an astronomy library, not your own approximation", OKAY, -2.4))]
        self.show([b[0]])
        t.at("first rotate into", link(b[0], b[1], r"$\theta_{\text{GMST}}$"), b[1])
        t.at("From there use", link(b[1], b[2]), b[2])
        t.at("because no official definition", n[0])
        t.at("Astronomy libraries offer", n[1])

    def p_teme_8(self, t):
        self.steps(t, (("", eq(r"\mathbf r_{\text{PEF}} = \mathbf R_3(\theta_{\text{GMST}})\ \mathbf r_{\text{TEME}}", size=66, color=AMBER)), ("A direct use as", callout("Wrong by many kilometres", ERR, 30, head="TEME used as J2000"))), self.KEY, 0.9)

    # -- 7 ground track -------------------------------------------------------------------------------------------------------
    def p_trk_1(self, t):
        o, a, b = np.array([-6.1, -2.6, 0]), 5.3, 3.7                                       # exaggerated flattening
        q = 50 * D
        n = a / np.sqrt(np.cos(q) ** 2 + (b / a) ** 2 * np.sin(q) ** 2)
        P = o + np.array([n * np.cos(q), (b / a) ** 2 * n * np.sin(q), 0])
        c = P - (P[1] - o[1]) / np.sin(q) * np.array([np.cos(q), np.sin(q), 0])
        x = np.linspace(0, PI / 2, 60)
        led = self.ledger(self.TX, callout("Angle at the centre of the Earth", CYAN, 27, head="Geocentric latitude"), callout("Angle of the normal of the ellipsoid", AMBER, 27, head="Geodetic latitude"), callout("Maps, station coordinates", OKAY, 27, head="Use of the geodetic latitude"), gap=0.6)
        gc = np.arctan2(P[1] - o[1], P[0] - o[0])
        self.show([VMobject(color=C3, stroke_width=5).set_points_as_corners([o + np.array([a * np.cos(s), b * np.sin(s), 0]) for s in x]), Line(o, o + 6.2 * RIGHT, color=GREYN, stroke_width=3), Line(o, o + 4.3 * UP, color=GREYN, stroke_width=3), label("flattening exaggerated", DIM, 20).move_to(o + np.array([5.2, -.35, 0]))])
        t.at("The geocentric latitude is", Line(o, P, color=CYAN, stroke_width=5), Arc(1.3, 0, gc, arc_center=o, color=CYAN, stroke_width=4), led[0])
        t.at("The geodetic latitude uses", Line(c, P + .9 * unit(P - c), color=AMBER, stroke_width=5), Arc(.8, 0, q, arc_center=c, color=AMBER, stroke_width=4), led[1])
        t.at("Maps and the coordinates", led[2])

    def p_trk_2(self, t):
        x = np.linspace(0, 90, 181)
        y = x - np.degrees(np.arctan((1 - E2) * np.tan(np.minimum(x, 89.9999) * D)))
        y[-1] = 0
        g = geo(ecef(0))
        assert round(y.max(), 2) == .19 and abs(x[y.argmax()] - 45) < 1 and round(g[2]) == 422 and round(np.linalg.norm(R0) - RE) == 409
        p = Plot(self.FIG, (0, 90), (0, .2), "Geodetic latitude, deg", "Geodetic minus geocentric latitude, deg", [0, 15, 30, 45, 60, 75, 90], [0, .05, .1, .15, .2])
        led = self.ledger(self.TXT, callout("0.19°, 21 km on the ground", ERR, 27, head="Largest difference"), callout("422 km", OKAY, 29, head="Height above the ellipsoid"), callout("409 km", AMBER, 29, head="r − R"), gap=0.6)
        self.show([p, p.line(x, y, AMBER, 5)])
        t.at("The largest difference is", p.dots([45], [y.max()], ERR, .1), led[0])
        t.at("the height above", led[1])
        t.at("The radius minus the", led[2])

    def p_trk_3(self, t):
        for la in (-89.9, -45, 0.0, 30, 89.9):
            q = geo(site(la, 20, 400)[0])
            assert abs(q[0] - la) < 1e-9 and abs(q[2] - 400) < 1e-3
        self.steps(t, (("", eq(r"N = R\,/\sqrt{1 - e^2 \sin^2 \varphi}", size=42, color=AMBER, cap="Radius of curvature")), ("The inverse direction", callout("Iteration for the latitude", CYAN, 25, head="Cartesian to geodetic")), ("Close to the poles", callout("Special case for the height", ERR, 25, head="Poles")), ("A test converts points", callout("Forward and back, also at the poles", OKAY, 25, head="Test"))), (-6.0, 6.2, -3.15, 2.5), 0.3)

    def p_trk_4(self, t):
        m, P = self._map()
        n = self._nodes()
        t0, t1 = n[0][0], n[1][0]
        q = [geo(ecef(x)) for x in np.linspace(t0, t1, 400)]
        i = int(np.argmax([x[0] for x in q]))
        self.show([m])
        t.at("The map shows the", Create(self._track(P, t0, t1)), rt=2.0)
        t.at("Here it is", DashedVMobject(Line(P(-180, 51.8), P(180, 51.8), color=ERR, stroke_width=3), num_dashes=60), Dot(P(q[i][1], q[i][0]), radius=.1, color=ERR), label("51.8°", ERR, 25, weight="BOLD").move_to(P(150, 58)))

    def p_trk_5(self, t):
        m, P = self._map((-6.6, 6.6, -1.5, 2.6))
        n = self._nodes()
        T = n[1][0] - n[0][0]
        s = n[0][1] - n[1][1]
        assert round(s, 1) == 23.6 and round(T * WE / D, 1) == 23.3 and round(T / 60, 1) == 92.8
        self.show([m, self._track(P, n[0][0], n[1][0]), Dot(P(n[0][1], 0), radius=.09, color=AMBER)])
        t.at("further to the west", self._track(P, n[1][0], n[2][0], CYAN), Dot(P(n[1][1], 0), radius=.09, color=CYAN))
        box = [callout(a, c, 25, head=h)(4.15).move_to([x, -2.5, 0]) for a, c, h, x in (("23.3°", GREYN, "Rotation of the Earth", -4.4), ("23.6°", AMBER, "Calculated shift", 0), ("0.3°", ERR, "Regression of the node", 4.4))]
        t.at("The Earth turns by", box[0])
        t.at("The calculated shift is", box[1])
        t.at("The additional zero", box[2])

    def p_trk_6(self, t):
        n = self._nodes()
        assert len(n) == 15 and round((n[0][1] - n[1][1]) * D * RE, -2) == 2600
        m, P = self._map((-6.6, 6.6, -2.3, 2.6))
        dots = VGroup(*[Dot(P(x[1], 0), radius=.08, color=AMBER) for x in n])
        foot = [label(x, c, 25).move_to([k, -2.8, 0], aligned_edge=LEFT) for x, c, k in (("2600 km between two crossings", AMBER, -6.6), ("one day, 15 crossings to the north", INK, .8))]
        self.show([m, dots[:2], arrow2(P(n[0][1], -6), P(n[1][1], -6), AMBER, 4), foot[0]])
        t.at("The station crosses the", Create(self._track(P, 0, DAY).set_stroke(width=3)), dots[2:], foot[1], rt=2.5)

    def p_trk_7(self, t):
        m, P = self._map((-6.75, 1.45, -2.0, 2.2))
        n = self._nodes()
        led = self.ledger((1.9, 6.75, -3.0, 2.3), callout("Equal to the inclination", CYAN, 26, head="1  Highest latitude"), callout("Rotation of the Earth in one revolution", AMBER, 26, head="2  Size of the shift"), callout("To the west", OKAY, 26, head="3  Direction"), gap=0.5)
        g = [geo(ecef(x, -1))[1] for x in (n[0][0], n[1][0])]
        assert 20 < (g[1] - g[0]) % 360 < 26
        self.show([m, self._track(P, n[0][0], n[1][0])])
        t.at("The highest latitude must", led[0])
        t.at("The shift must agree", self._track(P, n[1][0], n[2][0], CYAN), led[1])
        t.at("it must be directed", led[2])
        t.at("If the rotation is", label("wrong sign: shift to the east", ERR, 24).move_to([-6.7, -2.5, 0], aligned_edge=LEFT))

    def p_trk_8(self, t):
        self.steps(t, (("", callout("Geodetic for maps and stations", CYAN, 30, head="Latitude")), ("The ground track of", callout("To the west with every revolution", AMBER, 30, head="Shift")), ("Its highest latitude and", callout("Highest latitude and shift", OKAY, 30, head="Checks of the whole chain"))), self.KEY, 0.6)

    # -- 8 passes -------------------------------------------------------------------------------------------------------------
    def p_vis_1(self, t):
        s, up = np.array([-4.6, -1.6, 0]), 78 * D
        n, e = np.array([np.cos(up), np.sin(up), 0]), np.array([np.sin(up), -np.cos(up), 0])
        k = s + 4.1 * (np.cos(38 * D) * e + np.sin(38 * D) * n)
        led = self.ledger(self.TX, eq(r"\mathbf d = \mathbf r_{\text{sat}} - \mathbf r_{\text{station}}", size=42, color=AMBER, cap="Both vectors Earth-fixed"), eq(r"\sin(\mathrm{el}) = \frac{\hat{\mathbf u} \cdot \mathbf d}{|\mathbf d|}", size=46, color=OKAY, cap="Elevation"), callout("Normal of the ellipsoid", CYAN, 27, head="Local vertical u"), gap=0.6)
        self.show([Line(s - 1.7 * e, s + 4.7 * e, color=GREYN, stroke_width=4), label("local horizon", GREYN, 22).move_to(s + 3.6 * e + .38 * DOWN), Dot(s, radius=.12, color=INK), label("station", INK, 23).move_to(s + np.array([-.3, -.5, 0]))])
        t.at("The result is the", arrow2(s, k, AMBER, 6), MathTex(r"\mathbf d", font_size=44, color=AMBER).move_to((s + k) / 2 + np.array([-.25, .35, 0])), Dot(k, radius=.12, color=AMBER), label("satellite", AMBER, 23).next_to(k, UP, buff=.15), led[0])
        t.at("Its component along", arrow2(s, s + 2.6 * n, CYAN, 6), MathTex(r"\hat{\mathbf u}", font_size=44, color=CYAN).move_to(s + 2.75 * n + .3 * LEFT), Arc(1.2, up - PI / 2, 38 * D, arc_center=s, color=OKAY, stroke_width=5), label("el", OKAY, 25).move_to(s + 1.6 * (np.cos(18 * D) * e + np.sin(18 * D) * n)), led[1])
        t.at("The vertical is", led[2])

    def p_vis_2(self, t):
        x = (PT - ON[0]) / 60
        p = Plot(self.FIG, (0, 12), (0, 60), "Time after the rise, min", "Elevation, deg", [0, 2, 4, 6, 8, 10, 12], [0, 10, 20, 30, 40, 50, 60])
        led = self.ledger(self.TXT, callout("In the west, distance 2400 km", CYAN, 27, head="Rise"), callout("52°, distance 520 km", AMBER, 27, head="After 5.4 min"), callout("After 10.8 min", OKAY, 27, head="Set"), gap=0.6)
        self.pass_plot, self.pass_x = p, x
        self.show([p, label("station 48° N, 11° E", DIM, 22).move_to(p.at(9.6, 57))])
        t.at("The satellite rises", Create(p.line(x, PE, AMBER, 5)), led[0], rt=1.5)
        t.at("After five point four", p.dots([5.4], [PE.max()], AMBER, .11), led[1])
        t.at("After ten point eight", p.dots([10.8], [0], OKAY, .11), led[2])

    def p_vis_3(self, t):
        x = (PT - ON[0]) / 60
        p = Plot(self.FIG, (0, 12), (0, 60), "Time after the rise, min", "Elevation, deg", [0, 2, 4, 6, 8, 10, 12], [0, 10, 20, 30, 40, 50, 60])
        k = PE > 10
        led = self.ledger(self.TXT, callout("Terrain, buildings, more atmosphere", CYAN, 27, head="Close to the horizon"), callout("Lowest elevation that is used", AMBER, 27, head="Elevation mask"), callout("6.5 of 10.8 min", ERR, 29, head="Mask 10°"), gap=0.6)
        self.show([p, p.line(x, PE, AMBER, 5)])
        t.at("terrain and buildings", led[0])
        t.at("An elevation mask defines", p.line([0, 12], [10, 10], ERR, 4, dash=True), led[1])
        t.at("With a mask of", p.line(x[k], PE[k], OKAY, 8), led[2])

    def p_vis_4(self, t):
        p = Plot((-6.75, 6.75, -1.6, 2.7), (0, 24), (0, 90), "Hours after 16:28 UTC", "Elevation, deg", [0, 4, 8, 12, 16, 20, 24], [0, 30, 60, 90])
        assert (EPOCH + timedelta(seconds=DT[0])).strftime("%H:%M") == "16:28"
        h = (DT - DT[0]) / 3600
        L = lambda i: p.line(h[(DT >= PASS[i][0] + 10) & (DT <= PASS[i][1])], DE[(DT >= PASS[i][0] + 10) & (DT <= PASS[i][1])], AMBER if PASS[i][2] > 10 else ERR, 5)      # noqa: E731
        box = [callout(a, c, 25, head=hd)(4.1).move_to([x, -2.6, 0]) for a, c, hd, x in (("5 of 7 passes", AMBER, "Above 40°", -4.55), ("2 of 7 passes", ERR, "Below 10°", 0), ("15 hours", CYAN, "Longest gap", 4.55))]
        self.show([p, *[L(i) for i in range(7)]])
        t.at("Five of them reach", box[0])
        t.at("The other two stay", box[1], p.line([0, 24], [10, 10], ERR, 3, dash=True))
        a, b = (PASS[1][1] - DT[0]) / 3600, (PASS[2][0] - DT[0]) / 3600
        t.at("there are fifteen hours", VGroup(arrow2(p.at((a + b) / 2, 45), p.at(b, 45), CYAN, 4), arrow2(p.at((a + b) / 2, 45), p.at(a, 45), CYAN, 4)), label("no contact", CYAN, 23).move_to(p.at((a + b) / 2, 55)), box[2])

    def p_vis_5(self, t):
        tab = self._table(["Budget for one day", ""], [["Contact above the horizon", "70 min"], ["Contact above 10°", "33 min"], ["Data rate", "2 Mbit/s"], ["Data volume", "3.9 Gbit"]], align="lr", size=29, dy=.84, width=10.4, colors={3: AMBER}, at=(-5.2, 2.2))
        self.show([tab.head, tab.r[0]])
        t.at("With the mask of", tab.r[1])
        t.at("A link with", tab.r[2])
        t.at("then transfer about", tab.r[3])
        t.at("The budget for the", callout("Repeat the calculation over several weeks", CYAN, 27)(10.4).move_to([0, -2.65, 0]))

    def p_vis_6(self, t):
        x = (PT - ON[0]) / 60
        rr = np.gradient(PD, 1.0)
        f = -rr / 299792.458 * 2.2e6
        k = PE > 0
        assert round(np.abs(rr[k]).max(), 1) == 6.9 and round(np.abs(f[k]).max()) == 50
        p = Plot(self.FIG, (0, 12), (-60, 60), "Time after the rise, min", "Shift of the frequency at 2.2 GHz, kHz", [0, 2, 4, 6, 8, 10, 12], [-60, -40, -20, 0, 20, 40, 60])
        led = self.ledger(self.TXT, callout("±6.9 km/s", CYAN, 29, head="Range rate"), callout("±50 kHz", AMBER, 29, head="Shift at 2.2 GHz"), callout("Compensate with the prediction", OKAY, 27, head="Receiver"), gap=0.6)
        self.show([p])
        t.at("During the first pass", led[0])
        t.at("the received frequency", Create(p.line(x[k], f[k], AMBER, 5)), led[1])
        t.at("The receiver compensates", led[2])

    def p_vis_7(self, t):
        x = (PT - ON[0]) / 60
        g = np.array([np.degrees(np.arccos(min(1, look(s)[2] @ look(s, 10 / V)[2]))) for s in PT])
        k = PE > 0
        assert round(10 / V, 1) == 1.3 and round(g[k].max(), 1) == 1.1 and g[k][0] < .1
        p = Plot(self.FIG, (0, 12), (0, 1.2), "Time after the rise, min", "Error of the direction, deg", [0, 2, 4, 6, 8, 10, 12], [0, .2, .4, .6, .8, 1, 1.2])
        led = self.ledger(self.TXT, callout("10 km, 1.3 s", CYAN, 28, head="Error along the track"), callout("1.1° at the highest elevation", ERR, 28, head="Error of the direction"), callout("Limits the age of the set", AMBER, 28, head="Narrow beam"), gap=0.6)
        self.show([p])
        t.at("An error of ten", led[0])
        t.at("At the horizon this", Create(p.line(x[k], g[k], AMBER, 5)))
        t.at("the direction is wrong", p.dots([x[k][g[k].argmax()]], [g[k].max()], ERR, .1), led[1])
        t.at("If the antenna has", led[2])

    def p_vis_8(self, t):
        s = 500 * np.tan(1 * D)
        assert round(s) == 9 and round((s - 1) / 3, 1) == 2.6
        b = [node(a, 3.0, 1.35, c, sub=u, at=(x, 1.0, 0), size=23) for a, u, c, x in (("Pointing error", "1°", CYAN, -5.1), ("Smallest distance", "500 km", FAINT, -1.7), ("Position error", "9 km", AMBER, 1.7), ("Age of the set", "2.5 days", ERR, 5.1))]
        self.show([label("Derivation of the requirement", CYAN, 27, weight="BOLD").move_to([-6.6, 2.35, 0], aligned_edge=LEFT)])
        t.at("The width of the", b[0])
        t.at("The smallest distance converts", link(b[0], b[1]), b[1], link(b[1], b[2]), b[2])
        t.at("The growth of the", link(b[2], b[3]), b[3])
        t.at("With the largest growth", callout("1 km at the epoch and 3 km per day", ERR, 28, head="Worst case")(12.8).move_to([0, -1.5, 0]))

    def p_vis_9(self, t):
        self.steps(t, (("", eq(r"\sin(\mathrm{el}) = \frac{\hat{\mathbf u} \cdot \mathbf d}{|\mathbf d|}", size=58, color=AMBER)), ("Contact time and data", callout("Contact time, data volume", CYAN, 29, head="Depend on the mask")), ("the pointing requirement", callout("Limited by the pointing requirement", ERR, 29, head="Age of the element set"))), self.KEY, 0.6)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Mean elements, fixed columns", CYAN, 29, head="Two-line element set")), ("It is valid only", callout("Only with SGP4", ERR, 29, head="Use")), ("The reader has to", callout("Format, length, checksum, ranges", AMBER, 29, head="Checks")), ("B star is", note("B*: a parameter of the fit", DIM, 27))), gap=0.45)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("1 km at the epoch, plus 1 to 3 km per day", AMBER, 29, head="Error of the position")), ("The result is given", eq(r"\text{TEME}\ \xrightarrow{\ \theta_{\text{GMST}}\ }\ \text{Earth-fixed}", size=52)), ("the ellipsoid gives", callout("Geodetic latitude, longitude, height", CYAN, 29, head="Ellipsoid"))), gap=0.7)

    def p_recap_3(self, t):
        self.steps(t, (("", label("In the lesson", CYAN, 28, weight="BOLD")), ("the parser with", bullet("Parser with its checks", size=28)), ("the transformation into", bullet("Transformation into the Earth-fixed frame", size=28)), ("the geodetic conversion", bullet("Geodetic conversion and elevation", size=28)), ("You compare your own", bullet("Comparison of your propagator with SGP4", size=28)), ("On paper you derive", bullet("On paper: elevation above a spherical Earth", size=28))), self.WIDE, 0.42)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Perturbations and special orbits: complete", OKAY, 29, head="Module 4")), ("The next module begins", callout("Random vectors and least squares", CYAN, 29, head="Module 5, lecture 1"))), gap=0.7)
