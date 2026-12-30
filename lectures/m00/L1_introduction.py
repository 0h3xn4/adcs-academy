"""m00.L1 Introduction to ADCS Academy: the pictures (script: L1_introduction.script.md).

A short video about the whole course, about four minutes. It is not a lecture: no derivation and no computed numbers.
"""

from pathlib import Path

from manim import Group, ImageMobject

from adcs_academy import content
from adcs_academy.lecture_hardware import quad3d
from adcs_academy.lecture_pro import *  # noqa: F403

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "docs" / "img" / "screenshots"
assert len(content.MODULES) == 10 and sum(len(m.lessons) for m in content.MODULES.values()) == 42

MODULES = ((1, "Attitude", CYAN), (2, "Rigid-body dynamics", CYAN), (3, "Orbits I", CYAN), (4, "Orbits II", CYAN),
           (5, "Estimation I", AMBER), (6, "Estimation II", AMBER), (7, "Control", OKAY), (8, "Flight dynamics", C3),
           (9, "Guidance", C3), (10, "Integration", ERR))


def picture(path, at, height):
    """An image with a thin frame."""
    im = ImageMobject(str(path)).set(height=height).move_to([*at, 0])
    return Group(im, Rectangle(width=im.width, height=im.height, stroke_color=DIM, stroke_width=2).move_to(im))


class Lecture(ProLecture):

    def setup(self):
        super().setup()
        old = self.chrome[1]                                          # the footer without a lecture number
        foot = Text("ADCS Academy   |   Introduction to the course", font_size=16, color=DIM)
        self.chrome.remove(old)
        self.chrome.add(foot.move_to([CX0, FOOT_Y, 0], aligned_edge=LEFT))

    # -- introduction --------------------------------------------------------------------------------
    def p_open_1(self, t):
        sat = satellite(View(-20, 20).at((3.9, -0.1), 1.95), lambda: R2(-28 * DEGREES) @ R1(22 * DEGREES), live=False)
        head = VGroup(label("Spacecraft attitude control and GNC", CYAN, 25), label("ADCS Academy", INK, 60, weight="BOLD"))
        head.arrange(DOWN, buff=0.34, aligned_edge=LEFT).move_to([CX0, 1.65, 0], aligned_edge=LEFT)
        rows = VGroup(*[bullet(s, size=28)(6.4) for s in ("What the course covers", "Why it exists", "How it works", "What it is based on")])
        for i, r in enumerate(rows):                                  # equal distances of the base lines
            r.align_to([CX0, 0, 0], LEFT).shift([0, 0.1 - 0.68 * i - r[0].get_center()[1], 0])
        voice = label("Narrator: AI voice", DIM, 20).move_to([CX0, -3.05, 0], aligned_edge=LEFT)
        self.show([head, sat, voice])
        for cue, r in zip(("what the course covers", "why it exists", "how it works", "which sources"), rows):
            t.at(cue, r)

    # -- 1 subject -----------------------------------------------------------------------------------
    def p_subject_1(self, t):
        c = np.array([-3.5, 0.75, 0])
        ground = Arc(9.0, PI / 2 - 0.36, 0.72, arc_center=[-3.5, -11.6, 0], color=C3, stroke_width=5)
        v = View(0, 0).at(c, 0.8)
        sat = satellite(v, lambda: np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1.0]]), live=False)
        g = lambda x: np.array([x, -11.6 + np.sqrt(81 - (x + 3.5) ** 2), 0])                                # noqa: E731
        cam = VGroup(arrow2(c + [0, -0.6, 0], g(-3.5) + [0, 0.06, 0], AMBER, 4, 0.18), label("Target", AMBER).next_to(g(-3.5), DOWN, buff=0.14))
        ant = VGroup(arrow2(c + [-0.35, -0.45, 0], g(-5.7) + [0, 0.06, 0], OKAY, 4, 0.18), label("Ground station", OKAY).next_to(g(-5.7), DOWN, buff=0.2).shift([0.35, 0, 0]))
        sun = VGroup(arrow2(c + [1.5, 0.35, 0], c + [2.75, 1.45, 0], INK, 4, 0.18), label("Sun", INK).move_to(c + [3.1, 1.7, 0]))
        a, b = self.ledger((1.2, 6.75, -2.2, 1.6), callout("Estimate the orientation from sensor data", CYAN, 27, head="Attitude determination"),
                           callout("Turn the spacecraft in the desired direction", AMBER, 27, head="Attitude control"), gap=0.7)
        self.show([sat, ground])
        t.at("A camera has", cam)
        t.at("an antenna", ant)
        t.at("the solar arrays", sun)
        t.at("Attitude determination", a)
        t.at("attitude control turns", b)

    def p_subject_2(self, t):
        x, y = (-4.3, 0.0, 4.3), 1.3
        n, g, c = [node(s, 3.4, 1.2, col, sub=u, at=(q, y, 0), size=26) for s, u, col, q in (
            ("Navigation", "state of motion", CYAN, x[0]), ("Guidance", "path to the target", AMBER, x[1]), ("Control", "follow the path", OKAY, x[2]))]
        s, v, a = [node(k, 3.4, 1.0, FAINT, at=(q, -1.6, 0), size=26) for k, q in (("Sensors", x[0]), ("Vehicle", x[1]), ("Actuators", x[2]))]
        self.show([])
        t.at("Navigation estimates", n)
        t.at("guidance calculates", link(n, g), g)
        t.at("control makes the", link(g, c), c)
        t.at("the sensors", s, link(s, n))
        t.at("the actuators", a, link(c, a))
        t.at("a closed loop", v, link(a, v), link(v, s))

    # -- 2 purpose and audience ----------------------------------------------------------------------
    def p_purpose_1(self, t):
        b = [node(s, 5.6, 0.95, c, at=(0, y, 0), size=25) for s, c, y in (
            ("Software module of Ariane 4", OKAY, 2.0), ("Higher horizontal velocity", AMBER, 0.6),
            ("Conversion fails", ERR, -0.8), ("Launcher lost after about 40 s", ERR, -2.2))]
        VGroup(*b).shift(LEFT * 3.7)
        c = callout("First flight of Ariane 5", CYAN, 27, head="4 June 1996")(6.0).move_to([3.6, 1.85, 0])
        self.show([c])
        t.at("a software module", b[0])
        t.at("The new trajectory", b[1], link(b[0], b[1]))
        t.at("a conversion failed", b[2], link(b[1], b[2]))
        t.at("the launcher was lost", b[3], link(b[2], b[3]))
        self.b, self.c = b, c

    def p_purpose_2(self, t):
        gap = callout("Between trajectory and software", ERR, 27, head="The fault")(6.0).move_to([3.6, 0.1, 0])
        one = callout("Dynamics, estimation, control and flight software", OKAY, 26, head="One subject, one set of conventions")(6.0)
        one.move_to([3.6, -1.85, 0])
        t.at("here between trajectory", gap)
        t.at("The course therefore", one)

    def p_purpose_3(self, t):
        L, R = self.split(0.5, 0.8)
        a = self.ledger((L[0], L[1], -2.7, 2.0), label("Audience", CYAN, 28, weight="BOLD"), bullet("Engineers and software developers who work on satellites", size=27),
                        bullet("Master's students in aerospace engineering", size=27), gap=0.45)
        b = self.ledger((R[0], R[1], -2.7, 2.0), label("Previous knowledge", CYAN, 28, weight="BOLD"), bullet("Engineering mathematics", size=27),
                        bullet("Basic Python", size=27), bullet("No spacecraft experience needed", size=27, mark=OKAY), gap=0.45)
        c = callout("Design, implement and test these functions yourself", AMBER, 28, head="Aim")(13.5).move_to([0, -2.0, 0])
        self.show([a[0]])
        t.at("engineers and software", a[1])
        t.at("master's students", a[2])
        t.at("The aim is", c)
        t.at("engineering mathematics", b[0], b[1])
        t.at("basic Python", b[2])
        t.at("no experience", b[3])

    # -- 3 content -------------------------------------------------------------------------------------
    def _modules(self):
        out = []
        for i, (k, s, c) in enumerate(MODULES):
            x, y = -5.4 + 2.7 * (i % 5), 0.95 - 2.5 * (i // 5)
            b = RoundedRectangle(width=2.5, height=1.75, corner_radius=0.07, stroke_color=c, stroke_width=2.5, fill_color=PANEL, fill_opacity=1)
            b.move_to([x, y, 0])
            n = label(str(k), c, 40, weight="BOLD").move_to([x, y + 0.36, 0])
            out.append(VGroup(b, n, para(s, 2.3, 21).move_to([x, y - 0.42, 0])))
        return out

    def p_content_1(self, t):
        self.mods = m = self._modules()
        self.show([label("Ten modules, 42 lessons", INK, 29, weight="BOLD").move_to([CX0, 2.4, 0], aligned_edge=LEFT)])
        t.at("attitude", m[0])
        t.at("rigid body", m[1])
        t.at("orbits", m[2], m[3])
        t.at("Modules five", m[4], m[5])
        t.at("module seven", m[6])

    def p_content_2(self, t):
        m = self.mods
        t.at("Module eight", m[7])
        t.at("module nine", m[8])
        t.at("Module ten", m[9])

    # -- 4 method --------------------------------------------------------------------------------------
    def p_method_1(self, t):
        shot = picture(SHOTS / "desktop-lectures.png", (-2.6, -0.3), 5.2)
        r = self.ledger((2.25, 6.75, -2.6, 2.2), label("Video lecture and text", CYAN, 28, weight="BOLD"), bullet("Theory", size=28),
                        bullet("Example with realistic numbers", size=28), bullet("Limits of the method", size=28), gap=0.5)
        self.show([shot])
        t.at("a video lecture", r[0])
        t.at("the theory", r[1])
        t.at("an example", r[2])
        t.at("the limits", r[3])

    def p_method_2(self, t):
        x = (-5.0, -1.65, 1.7, 5.05)
        b = [node(s, 2.75, 1.35, c, sub=u, at=(q, 1.2, 0), size=24) for s, u, c, q in (
            ("Lecture", "theory", FAINT, x[0]), ("Your code", "Python, later C", CYAN, x[1]), ("Automatic check", "of your code", OKAY, x[2]),
            ("Practice", "on paper", AMBER, x[3]))]
        against = label("Physical laws and independent references", OKAY, 23).move_to([1.7, 0.1, 0])
        end = callout("Project and exam", CYAN, 29, head="End of each module")(13.0).move_to([0, -1.7, 0])
        self.show([b[0], b[1], link(b[0], b[1])])
        t.at("Automatic checks", b[2], link(b[1], b[2]))
        t.at("physical laws", against)
        t.at("Derivations on paper", b[3], link(b[2], b[3]))
        t.at("each module ends", end)

    def p_method_3(self, t):
        y, h = 0.15, 3.9
        d = picture(SHOTS / "desktop-home.png", (-4.05, y + 0.25), 3.35)
        p = picture(SHOTS / "phone-learn.png", (0.05, y), h)
        k = picture(Path(__file__).with_name("textbook.jpg"), (2.55, y), h)
        q = quad3d(View(30, 28).at((5.35, y - 0.1), 1.0), scale=0.76)
        names = [label(s, INK, 23).move_to([a, -2.55, 0]) for s, a in (("Windows, Linux", -4.05), ("Android", 0.05), ("Textbook", 2.55), ("Drone project", 5.35))]
        self.show([d, names[0]])
        t.at("an app for Android", p, names[1])
        t.at("a printable textbook", k, names[2])
        t.at("optional hardware project", q, names[3])

    # -- 5 sources -------------------------------------------------------------------------------------
    def p_basis_1(self, t):
        rows = [["F. L. Markley, J. L. Crassidis", "Fundamentals of Spacecraft Attitude Determination and Control", "2014"],
                ["D. A. Vallado", "Fundamentals of Astrodynamics and Applications", "2013"],
                ["K. J. Åström, R. M. Murray", "Feedback Systems", "2020"],
                ["J. R. Carpenter, C. N. D'Souza", "Navigation Filter Best Practices (NASA)", "2018"]]
        tab = Table(["Authors", "Title", "Year"], rows, size=20, dy=0.82, width=13.4, gap=0.3)
        tab.move_to([CX0, 2.4, 0], aligned_edge=UP + LEFT)
        tip = callout("The source of a statement is at the top right of the screen", AMBER, 26)(10.6).move_to([CX0, -2.45, 0], aligned_edge=LEFT)
        up = arrow2([5.4, 3.12, 0], [5.4, 3.6, 0], AMBER, 4, 0.18)
        up.chrome = True                                              # points out of the content area on purpose
        self.show([tab.head])
        t.at("a NASA report", tab.r[3])
        t.at("Markley", tab.r[0])
        t.at("Vallado", tab.r[1])
        t.at("Åström", tab.r[2])
        t.at("The lectures show", tip, up)

    def p_basis_2(self, t):
        self.steps(t, (("", callout("Made with the help of AI, checked against the sources", CYAN, 28, head="Texts, pictures and code")),
                       ("The narrator", callout("AI voice", CYAN, 28, head="Narrator")),
                       ("Errors are", callout("For learning only, without warranty", AMBER, 28, head="Use")),
                       ("real hardware", dim("The authors and organisations named have not checked or endorsed the course.", 23))), gap=0.5)

    # -- summary ---------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("github.com/0h3xn4/adcs-academy", CYAN, 30, head="Course and code, free of charge")),
                       ("If the subject", callout("Module 1", AMBER, 28, head="Start")),
                       ("Its first lecture", callout("1.1  Frames and direction cosine matrices", OKAY, 28, head="Next lecture"))), gap=0.6)
