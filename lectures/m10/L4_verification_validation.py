"""m10.L4 Verification and validation: the pictures (script: L4_verification_validation.script.md).

The campaign (small satellite, slew with reaction wheels) is an own example. Its results are in the files L4_*.csv; this file holds no simulator.

Not shown: the number of runs as a formula, the centre of the Wilson interval, the quantiles of the exact interval, the limit after a number
of successful runs without a failure, the parameter that matters most for the hovering quadrotor (project)."""

from functools import lru_cache
from pathlib import Path

from adcs_academy.lecture_pro import *  # noqa: F403
from manim import Polygon


@lru_cache
def data(name):
    f = Path(__file__).with_name(f"L4_{name}.csv")
    return dict(zip(f.read_text().splitlines()[0].split(","), np.loadtxt(f, delimiter=",", skiprows=1).T))


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 10   Integration and verification   |   Lecture 4", CYAN, 24), para("Verification and validation", 13, 40, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        self.show([head])
        t.at("whether all requirements", callout("Are all requirements fulfilled?", CYAN, 28)(12.8).move_to([0, -.1, 0]))
        t.at("how certain this", callout("How certain is this statement?", AMBER, 28)(12.8).move_to([0, -1.5, 0]))

    def p_open_2(self, t):
        self.steps(t, (("", callout("Requirements that can be verified", CYAN, 28, head="First element")), ("The second is", callout("Plan: requirement, method, test", AMBER, 28, head="Second element")), ("The third is", callout("Statistical evaluation", OKAY, 28, head="Third element"))), gap=0.7)

    def p_open_3(self, t):
        self.steps(t, (("", callout("Ariane 5, first flight, 4 June 1996", CYAN, 28)), ("A software module of", bullet("Software module of Ariane 4 used again", size=28)), ("The new trajectory", bullet("Much higher horizontal velocity", size=28)), ("a conversion failed", bullet("Conversion of a number failed", size=28)), ("the launcher was lost", callout("Launcher lost after about 40 s", ERR, 28))), gap=0.42)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Closed-loop simulation, comparison of code and model, probability", CYAN, 26, head="Assumed")), ("Two derivations are", label("Your own work", AMBER, 28, weight="BOLD")), ("the number of runs", bullet("Number of runs without a failure", size=28)), ("the centre of", bullet("Centre of the Wilson interval", size=28))), gap=0.55)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one defines", "Section two is", "section three about", "Section four plans", "section five evaluates", "Section six introduces", "section seven the number", "Section eight follows"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("you can write verifiable", bullet("Verifiable requirements, connected with tests", size=28)), ("You can plan a", bullet("Plan of a Monte Carlo campaign", size=28)), ("state its result", bullet("Result with a confidence interval", size=28)), ("what each test level", bullet("Purpose of each test level", size=28))), self.WIDE, 0.5)

    # -- 1 terms --------------------------------------------------------------------------------------------------------------
    def p_terms_1(self, t):
        self.steps(t, (("", label("Two different questions", INK, 28, weight="BOLD")), ("Verification asks whether", callout("Was the product done right?", CYAN, 28, head="Verification")), ("It supplies objective", bullet("Objective evidence for every “shall” statement", size=28)), ("The reference is", bullet("Reference: the document", size=28))), gap=0.6)

    def p_terms_2(self, t):
        self.steps(t, (("", callout("Was the right product done?", AMBER, 28, head="Validation")), ("The system has to work", bullet("Intended environment, real users", size=28)), ("A system can fulfil", callout("All requirements fulfilled, but not useful", ERR, 28, head="Possible")), ("This error can't be", label("Not found by verification", DIM, 28))), gap=0.55)

    def p_terms_3(self, t):
        tab = self._table(["For a simulation model", "Question"], [["Verification", "How well are the equations solved?"], ["Validation", "How well do the results agree with reality?"]], align="ll", size=28, dy=1.05, width=12.8, colors={0: CYAN, 1: AMBER}, at=(-6.4, 2.1))
        self.show([tab.head])
        t.at("Verification examines how", tab.r[0])
        t.at("Validation examines how", tab.r[1])
        t.at("Its validation needs", callout("Validation needs measurements from the vehicle", OKAY, 28)(12.8).move_to([0, -1.8, 0]))

    def p_terms_4(self, t):
        self.steps(t, (("", callout("Qualified on its own", OKAY, 28, head="Inertial unit of Ariane 5")), ("But its specification didn't", callout("Without the trajectory data of the new launcher", ERR, 28, head="Specification")), ("The assumption about", callout("Wrong assumption about the environment", AMBER, 28, head="Cause"))), gap=0.7)

    def p_terms_5(self, t):
        self.steps(t, (("", callout("Behaviour of the design in the model", CYAN, 28, head="Dispersion analysis")), ("The result depends strongly", callout("Correct uncertainties, correct model", ERR, 28, head="Condition")), ("A verified program", callout("Verified program ≠ validated model ≠ sufficient design", AMBER, 28, head="Three different claims"))), gap=0.7)

    def p_terms_6(self, t):
        self.steps(t, (("", callout("Verification: requirements fulfilled", CYAN, 28)), ("Validation supplies evidence", callout("Validation: suitable for the task and the environment", AMBER, 28)), ("For a model, validation", callout("Model: comparison with measurements", OKAY, 28))), self.KEY, 0.7)

    # -- 2 requirements -------------------------------------------------------------------------------------------------------
    def p_req_1(self, t):
        self.steps(t, (("", label("A verifiable requirement states", CYAN, 28, weight="BOLD")), ("It states what the", bullet("What the product shall do", size=28)), ("with a measurable value", bullet("Measurable value and tolerance", size=28)), ("It also states the", bullet("Conditions", size=28)), ("Each statement contains", callout("One requirement in each statement", AMBER, 28))), gap=0.5)

    def p_req_2(self, t):
        self.steps(t, (("", callout("Easy, fast, safe, robust, quickly, clearly", ERR, 28, head="Unverifiable words (examples)")), ("the satellite shall point", callout("“The satellite shall point precisely.”", AMBER, 28, head="Not verifiable")), ("Two engineers can", callout("Same measurement, opposite conclusions", ERR, 28, head="Consequence"))), gap=0.7)

    PARTS = (("Case", "rotation of 50°", CYAN), ("Limit", "pointing error ≤ 0.15°", AMBER), ("Time", "from 70 s after the command", OKAY), ("Conditions", "ranges of the parameters", DIM))

    def _parts(self):
        return self._table(["Part", "Content"], [[a, b] for a, b, _ in self.PARTS], align="ll", size=29, dy=.85, width=12.4, colors={i: p[2] for i, p in enumerate(self.PARTS)}, at=(-6.2, 2.15))

    def p_req_3(self, t):
        tab = self._parts()
        self.show([callout("Small satellite with reaction wheels", INK, 28)(12.4).move_to([0, -2.6, 0]), tab.head])
        t.at("During a rotation", tab.r[0])
        t.at("the pointing error shall", tab.r[1])
        t.at("from seventy seconds", tab.r[2])
        t.at("The conditions are", tab.r[3])

    def p_req_4(self, t):
        tab = self._table(["Part", "Purpose"], [["Number", "result is measurable"], ["Time", "motion itself isn't assessed"], ["Angle, ranges", "define the cases"]], align="ll", size=30, dy=1.0, width=12.0, colors={0: AMBER, 1: OKAY, 2: CYAN}, at=(-6.0, 2.1))
        self.show([tab.head])
        t.at("The number makes", tab.r[0])
        t.at("The time makes", tab.r[1])
        t.at("The angle of", tab.r[2])
        t.at("If one part is", callout("Missing part: the test engineer has to guess", ERR, 28)(12.0).move_to([0, -2.4, 0]))

    def p_req_5(self, t):
        self.steps(t, (("", callout("From the mission", OKAY, 28, head="Reason for the limit")), ("for example from the", bullet("Example: motion of an image during the exposure", size=28)), ("not from the performance", callout("Not from the present design", ERR, 28)), ("Record the source", callout("Source recorded with the requirement", CYAN, 28))), gap=0.55)

    def p_req_6(self, t):
        self.steps(t, (("", callout("Random parameters: not every case can succeed", ERR, 28)), ("which fraction of", callout("Fraction of successful cases", CYAN, 28, head="Probability")), ("with which confidence", callout("Certainty of the evidence, section 6", AMBER, 28, head="Confidence"))), gap=0.7)

    def p_req_7(self, t):
        self.steps(t, (("", callout("Value, tolerance, conditions, one statement", CYAN, 28)), ("Avoid adjectives and", callout("No adjectives or adverbs without a number", ERR, 28)), ("For dispersed parameters", callout("Dispersed parameters: probability and confidence", AMBER, 28))), self.KEY, 0.7)

    # -- 3 methods ------------------------------------------------------------------------------------------------------------
    def p_meth_1(self, t):
        tab = self._table(["Method", "Principle"], [["Analysis", "models and simulations"], ["Demonstration", "capability, no detailed data"], ["Inspection", "examination of product or documents"], ["Test", "controlled conditions, detailed data"]], align="ll", size=29, dy=.9, width=12.4, colors={0: CYAN, 1: OKAY, 2: DIM, 3: AMBER}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("Analysis uses mathematical", tab.r[0])
        t.at("Demonstration shows a", tab.r[1])
        t.at("Inspection is a", tab.r[2])
        t.at("A test uses", tab.r[3])

    def p_meth_2(self, t):
        self.steps(t, (("", callout("Analysis, not a test", ERR, 28, head="Simulation with real flight software")), ("The analysis covers", callout("Many cases", CYAN, 28, head="Analysis")), ("a few key cases", callout("A few key cases", AMBER, 28, head="Test")), ("The agreement in these", label("Agreement supports the analysis", OKAY, 28))), gap=0.42)

    def p_meth_3(self, t):
        tab = self._table(["Requirement", "Method"], [["Pointing error, dispersed parameters", "analysis"], ["No dynamic memory allocation", "inspection"], ["Execution time", "test on the flight processor"]], align="ll", size=29, dy=1.0, width=12.8, colors={0: CYAN, 1: DIM, 2: AMBER}, at=(-6.4, 2.1))
        self.show([tab.head])
        t.at("The pointing error with", tab.r[0])
        t.at("The absence of dynamic", tab.r[1])
        t.at("The execution time needs", tab.r[2])
        t.at("The method is selected", callout("Select the method together with the requirement", OKAY, 28)(12.8).move_to([0, -2.4, 0]))

    MATRIX = ((1, 0, 0, 0), (1, 1, 0, 0), (0, 0, 0, 0), (0, 0, 1, 0))

    def _matrix(self, gap=False, orphan=False):
        x0, y0, dx, dy = -5.3, 1.75, 1.35, .82
        g = VGroup(*[label(f"T-{j + 1}", CYAN, 24).move_to([x0 + 1.6 + j * dx, y0, 0]) for j in range(4)], *[label(f"R-{i + 1}", AMBER, 24).move_to([x0, y0 - (i + 1) * dy, 0]) for i in range(4)])
        for i in range(4):
            for j in range(4):
                p = [x0 + 1.6 + j * dx, y0 - (i + 1) * dy, 0]
                g.add(Rectangle(width=dx, height=dy, color="#3a4658", stroke_width=2).move_to(p))
                if self.MATRIX[i][j]:
                    g.add(Dot(p, .13, color=OKAY))
        row = Rectangle(width=4 * dx, height=dy, color=ERR, stroke_width=5).move_to([x0 + 1.6 + 1.5 * dx, y0 - 3 * dy, 0])
        col = Rectangle(width=dx, height=4 * dy, color=AMBER, stroke_width=5).move_to([x0 + 1.6 + 3 * dx, y0 - 2.5 * dy, 0])
        return g, row, col

    def p_meth_4(self, t):
        g, _, _ = self._matrix()
        led = self.ledger((2.4, 6.75, -3.0, 2.3), callout("Which tests?", AMBER, 28, head="Requirement → test"), callout("Which requirement?", CYAN, 28, head="Test → requirement"), callout("Traceability matrix", OKAY, 28, head="Form"), gap=0.6)
        self.show([g])
        t.at("For each requirement", led[0])
        t.at("For each test", led[1])
        t.at("The usual form is", led[2])

    def p_meth_5(self, t):
        g, row, col = self._matrix()
        led = self.ledger((2.4, 6.75, -3.0, 2.3), callout("Requirement without verification", ERR, 27, head="Gap: empty row"), callout("Test without a requirement", AMBER, 27, head="Empty column"), gap=0.8)
        self.show([g])
        t.at("An empty row", row, led[0])
        t.at("An empty column", col, led[1])

    def p_meth_6(self, t):
        n = [node(s, 3.6, 1.0, c, at=(-4.4, y, 0), size=24) for s, c, y in (("wheel (model)", CYAN, 1.7), ("wheel (test program)", CYAN, .4), ("wheel (script)", CYAN, -.9))]
        m, r = node("Tool", 2.4, 1.2, AMBER, at=(.6, .4, 0), size=25), node("List of the tests", 3.2, 1.2, OKAY, at=(4.8, .4, 0), size=24)
        self.show([callout("Not by hand: soon out of date", ERR, 28)(12.8).move_to([0, -2.4, 0])])
        t.at("Each model, its test", *n)
        t.at("a tool generated", m, r, *[link(q, m) for q in n], link(m, r))

    def p_meth_7(self, t):
        self.steps(t, (("", callout("Analysis, demonstration, inspection or test", CYAN, 28)), ("Connect requirements and", callout("Requirements and tests connected in both directions", AMBER, 28)), ("A gap is", callout("Gap: requirement without evidence", ERR, 28)), ("Generate the matrix", callout("Matrix generated automatically", OKAY, 28))), self.KEY, 0.45)

    # -- 4 dispersion ---------------------------------------------------------------------------------------------------------
    def p_disp_1(self, t):
        self.steps(t, (("", label("Never completely deterministic", CYAN, 28, weight="BOLD")), ("The mass properties have", bullet("Tolerances of the mass properties", size=28)), ("the sensors have", bullet("Alignment errors, disturbances", size=28)), ("The combinations are", callout("Too many for a calculation by hand", ERR, 28, head="Combinations")), ("An analysis with only", callout("Often too difficult or too expensive", AMBER, 28, head="Worst values only"))), gap=0.4)

    def p_disp_2(self, t):
        n = [node(s, 2.9, 1.2, c, sub=u, at=(x, 1.2, 0), size=24) for s, u, c, x in (("Parameters", "random sample", AMBER, -5.0), ("Simulation", "complete", CYAN, -1.65), ("Comparison", "requirement", OKAY, 1.7), ("Statistics", "all runs", DIM, 5.05))]
        self.show([label("Monte Carlo method", INK, 28, weight="BOLD").move_to([0, 2.35, 0])])
        t.at("all uncertain parameters", n[0])
        t.at("The complete simulation", n[1], link(n[0], n[1]))
        t.at("the result is compared", n[2], link(n[1], n[2]), callout("Repeated many times", CYAN, 28)(9.6).move_to([-1.65, -.4, 0]))
        t.at("After many runs", n[3], link(n[2], n[3]))

    def p_disp_3(self, t):
        P = Plot((-6.5, 1.4, -2.7, 2.4), (-1.5, 1.5), (0, 1), "Deviation / limit", "Probability density", [-1, 0, 1], [], fy=str)
        led = self.ledger(self.TX, callout("From the specialists", CYAN, 28, head="Distributions"), callout("Uniform distribution", AMBER, 28, head="Only limits known"), callout("Typically conservative", OKAY, 28, head="Property"), gap=0.6)
        self.show([P, led[0]])
        t.at("If only the limits", P.line([-1.5, -1, -1, 1, 1, 1.5], [0, 0, .6, .6, 0, 0], AMBER, 6), led[1])
        t.at("is normally the", led[2])

    def p_disp_4(self, t):
        tab = self._table(["Parameter", "Range (uniform)"], [["Moments of inertia", "±15 %"], ["Largest wheel torque", "±10 %"], ["Alignment of the star tracker", "±0.055° per axis"], ["Disturbance torque", "±0.1 mN m per axis"]], align="ll", size=29, dy=.9, width=12.4, colors={0: CYAN, 1: OKAY, 2: AMBER, 3: DIM}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("the moments of inertia", tab.r[0])
        t.at("the largest wheel", tab.r[1])
        t.at("The alignment of", tab.r[2])
        t.at("A disturbance torque", tab.r[3])

    def p_disp_5(self, t):
        a, b = node("Flight software", 4.4, 1.3, CYAN, sub="nominal values", at=(-4.0, 1.2, 0), size=25), node("Plant", 4.4, 1.3, AMBER, sub="dispersed values", at=(4.0, 1.2, 0), size=25)
        self.show([a])
        t.at("The plant receives", b, arrow2([-1.7, 1.55, 0], [1.7, 1.55, 0], INK, 5), arrow2([1.7, .85, 0], [-1.7, .85, 0], INK, 5))
        t.at("If the controller had", callout("Different system, worthless result", ERR, 28, head="Controller with access to the dispersed values")(12.8).move_to([0, -1.6, 0]))

    def p_disp_6(self, t):
        self.steps(t, (("", callout("Every run must be repeatable", CYAN, 28)), ("The random generator is", bullet("Known seed", size=28)), ("the parameters are stored", bullet("Parameters stored with the number of the run", size=28)), ("If run number one", callout("Can be examined alone, with more recordings", OKAY, 28, head="Run 102 fails"))), gap=0.6)

    def p_disp_7(self, t):
        tab = self._table(["400 runs, varied alone", "Successful", "Largest error"], [["Inertia", "400", "0.11°"], ["Wheel torque", "400", "0.07°"], ["Alignment", "400", "0.15°"], ["Disturbance", "400", "0.11°"]], align="lrr", size=28, dy=.8, width=12.4, colors={}, at=(-6.2, 1.0))
        self.show([callout("Nominal case: 0.07°", CYAN, 28)(12.4).move_to([0, 1.95, 0])])
        t.at("each group of", tab.head, *tab.r)

    def p_disp_8(self, t):
        self.steps(t, (("", callout("All uncertain parameters at random, many runs", CYAN, 28)), ("The ranges come", callout("Ranges from the specialists, software with nominal values", AMBER, 28)), ("Seed and parameters", callout("Seed and parameters of each run stored", OKAY, 28)), ("The result is only", callout("Only as good as the assumed uncertainties", ERR, 28))), self.KEY, 0.45)

    # -- 5 results ------------------------------------------------------------------------------------------------------------
    def p_res_1(self, t):
        d, c = data("curves"), data("campaign")
        ok = c["error_deg"] <= .15
        assert len(ok) == 400 and ok.sum() == 389 and abs(c["error_deg"].max() - .1715) < .001
        n = (d["t"] >= 60) & (d["t"] <= 90)
        P = Plot((-6.5, 1.4, -2.7, 2.4), (60, 90), (0, .5), "Time, s", "Pointing error, °", [60, 70, 80, 90], [0, .1, .2, .3, .4, .5])
        up, lo = P.at(d["t"][n], np.minimum(d["highest"][n], .5)), P.at(d["t"][n], d["lowest"][n])
        band = Polygon(*up, *lo[::-1], color=DIM, stroke_width=0, fill_color="#5c6878", fill_opacity=.55)
        lim = P.line([70, 90], [.15, .15], ERR, 6)
        led = self.ledger(self.TX, callout("389 of 400 (97.3 %)", OKAY, 28, head="Successful"), callout("11", ERR, 28, head="Failed"), callout("0.17°", AMBER, 28, head="Largest error"), gap=0.6)
        self.show([P, lim, P.tag("limit", 84, .15, ERR, UP, .1, 23)])
        t.at("The grey area", band, P.line(d["t"][n], d["nominal"][n], CYAN, 5), lim.copy(), P.tag("nominal", 62.0, .05, CYAN, RIGHT, .1, 23))
        t.at("Three hundred and eighty-nine", led[0])
        t.at("Eleven runs fail", led[1])
        t.at("The largest error is", led[2])

    def p_res_2(self, t):
        self.steps(t, (("", callout("Combinations fail, single parameters don't", ERR, 28, head="Result")), ("If the parameters are varied", callout("Interaction remains invisible", AMBER, 28, head="One after the other")), ("The number of possible", callout("Number of runs independent of the number of parameters", OKAY, 27, head="Random samples"))), gap=0.7)

    def p_res_3(self, t):
        c = data("campaign")
        ok = c["error_deg"] <= .15
        assert (c["alignment_deg"][~ok] > .02).all() and (c["inertia_pct"][~ok] > 0).sum() == 9
        P = Plot((-6.5, 1.4, -2.7, 2.4), (-15, 15), (-.1, .1), "Deviation of the inertia, %", "Alignment error about the axis, °", [-15, -10, -5, 0, 5, 10, 15], [-.1, -.05, 0, .05, .1])
        led = self.ledger(self.TX, callout("Positive in all 11", ERR, 28, head="Alignment error"), callout("Higher in 9 of 11", AMBER, 28, head="Inertia"), callout("Delay + remaining error", CYAN, 28, head="Mechanism"), gap=0.6)
        self.show([P])
        t.at("The diagram shows", P.dots(c["inertia_pct"][ok], c["alignment_deg"][ok], "#5f7f9f", .04))
        t.at("The failed runs lie", P.dots(c["inertia_pct"][~ok], c["alignment_deg"][~ok], ERR, .1))
        t.at("The alignment error is", led[0])
        t.at("the inertia is higher", led[1])
        t.at("A higher inertia delays", led[2])

    def p_res_4(self, t):
        self.steps(t, (("", callout("Not replaced by a run with other random numbers", ERR, 28, head="Failed run")), ("It's a result", bullet("It's a result and belongs to the statistics", size=28)), ("Perhaps the cause is", bullet("Error in the simulation?", size=28)), ("a weakness of the design", bullet("Weakness of the design?", size=28)), ("Both have to be", label("To be known before the next decision", AMBER, 28))), gap=0.55)

    def p_res_5(self, t):
        tab = self._table(["Alignment error per axis", "Successful", "Largest error"], [["±0.055°", "389 of 400", "0.17°"], ["±0.02° (calibrated)", "400 of 400", "0.14°"]], align="lrr", size=29, dy=1.05, width=12.6, colors={0: ERR, 1: OKAY}, at=(-6.3, 2.1))
        self.show([tab.head, tab.r[0]])
        t.at("the complete campaign is", callout("Repeat the complete campaign, not only the failed runs", AMBER, 28)(12.6).move_to([0, -1.8, 0]))
        t.at("Now all four hundred", tab.r[1])

    def p_res_6(self, t):
        tab = self._table(["Assumed ranges", "Successful", "Design"], [["as specified", "389 of 400", "original"], ["half", "400 of 400", "original"]], align="lrr", size=30, dy=1.05, width=12.0, colors={0: ERR, 1: AMBER}, at=(-6.0, 2.1))
        self.show([tab.head, tab.r[0]])
        t.at("We've repeated the original", tab.r[1])
        t.at("The campaign can't detect", callout("Ranges that are too small aren't detected", ERR, 28)(12.0).move_to([0, -1.8, 0]))

    def p_res_7(self, t):
        ok = data("campaign")["error_deg"] <= .15
        g = [int(ok[i:i + 50].sum()) for i in range(0, 400, 50)]
        assert g[0] == 50 and min(g) == 46 and max(g) == 50
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0.4, 8.6), (44, 51), "Campaign", "Successful runs of 50", list(range(1, 9)), [44, 45, 46, 47, 48, 49, 50])
        led = self.ledger(self.TX, callout("46 to 50 of 50", AMBER, 28, head="Eight campaigns"), callout("“100 %”", ERR, 28, head="Report of campaign 1"), gap=0.8)
        self.show([P])
        t.at("The number of successful", *[P.line([i + 1, i + 1], [44, v], CYAN if v < 50 else AMBER, 16) for i, v in enumerate(g)], led[0])
        t.at("A team that made", led[1])

    def p_res_8(self, t):
        self.steps(t, (("", callout("Vary all parameters together", CYAN, 28)), ("Examine every failed", callout("Examine every failed run, find the mechanism", ERR, 28)), ("After a change", callout("After a change: repeat the complete campaign", AMBER, 28)), ("A fraction of successful", callout("Fraction + statement about its uncertainty", OKAY, 28))), self.KEY, 0.45)

    # -- 6 confidence ---------------------------------------------------------------------------------------------------------
    def p_conf_1(self, t):
        self.steps(t, (("", callout("97.3 % (389 of 400)", CYAN, 28, head="Estimate")), ("The quantity of interest", callout("Result of an infinite number of runs", AMBER, 28, head="True probability")), ("a very large campaign", callout("97.5 %", OKAY, 28, head="60 000 runs"))), gap=0.7)

    def p_conf_2(self, t):
        self.steps(t, (("", callout("All values compatible with the observation", CYAN, 28, head="Confidence interval")), ("For the lower limit", eq(r"P(\text{at least } k \text{ successes} \mid p_{\mathrm{low}}) = 2.5\,\%", size=48, color=AMBER, cap="Lower limit")), ("How small can", label("How small can the true probability be?", DIM, 28))), gap=0.8)

    def p_conf_3(self, t):
        self.steps(t, (("", eq(r"P(\text{at most } k \text{ successes} \mid p_{\mathrm{up}}) = 2.5\,\%", size=48, color=AMBER, cap="Upper limit")), ("Together, two and", callout("95 %", CYAN, 28, head="Confidence")), ("This is the interval", callout("Clopper-Pearson interval (exact interval)", OKAY, 28, head="Name"))), gap=0.7)

    def p_conf_4(self, t):
        P = Plot((-6.4, 6.4, -.6, 2.4), (94, 100), (0, 1), "Probability of success, %", " ", [94, 95, 96, 97, 98, 99, 100], [], fy=str)
        self.show([P, P.dots([97.25], [.5], INK, .12), P.tag("389 / 400", 97.25, .5, INK, UP, .2, 24)])
        t.at("the interval reaches", P.line([95.13, 98.62], [.5, .5], OKAY, 9), P.line([95.13, 95.13], [.3, .7], OKAY, 6), P.line([98.62, 98.62], [.3, .7], OKAY, 6), P.tag("95.1", 95.13, .7, OKAY, UP, .1, 24), P.tag("98.6", 98.62, .7, OKAY, UP, .1, 24))
        t.at("Under the assumed ranges", callout("At least 95 %, under the assumed ranges, with 95 % confidence", OKAY, 27, head="Statement for the review")(12.8).move_to([0, -2.0, 0]))

    def p_conf_5(self, t):
        self.steps(t, (("", callout("Repeated campaigns: true value inside in ≥ 95 % of the cases", CYAN, 27, head="Meaning of the confidence")), ("For the exact interval", callout("Valid for every true value", OKAY, 28, head="Exact interval")), ("The price is", callout("Slightly larger interval", AMBER, 28, head="Price"))), gap=0.7)

    def p_conf_6(self, t):
        self.steps(t, (("", eq(r"\hat p \pm z\,\sqrt{\frac{\hat p\,(1-\hat p)}{n}}", size=54, color=ERR, cap="Wald interval")), ("it isn't recommended", callout("Irregular actual confidence, not recommended", ERR, 28)), ("If all runs are", callout("All runs successful: width zero", AMBER, 28))), gap=0.6)

    def p_conf_7(self, t):
        d = data("coverage")
        i = int(np.argmin(abs(d["p"] - .97)))
        assert abs(d["wald"][i] - .78) < .01 and d["exact"].min() > .95
        P = Plot((-6.5, 1.4, -2.7, 2.4), (80, 100), (40, 100), "True probability, %", "Actual confidence, % (50 runs)", [80, 85, 90, 95, 100], [40, 60, 80, 95])
        led = self.ledger(self.TX, callout("78 % at 97 %", ERR, 28, head="Wald"), callout("Always above 95 %", OKAY, 28, head="Exact"), callout("Wald is misleading", AMBER, 28, head="High probabilities"), gap=0.6)
        self.show([P])
        t.at("the Wald interval contains", P.line(d["p"] * 100, d["wald"] * 100, ERR, 4), P.dots([97], [d["wald"][i] * 100], INK, .1), led[0])
        t.at("The exact interval stays", P.line(d["p"] * 100, d["exact"] * 100, OKAY, 5), led[1])
        t.at("For high probabilities", led[2])

    def p_conf_8(self, t):
        self.steps(t, (("", eq(r"|\hat p - p| = z\,\sqrt{\frac{p\,(1-p)}{n}}", size=54, color=CYAN, cap="Wilson interval: solve for p")), ("This leads to", callout("Quadratic equation: two solutions, two limits", AMBER, 28)), ("The interval always remains", callout("Always between 0 and 1; centre: your derivation", OKAY, 28))), gap=0.6)

    def p_conf_9(self, t):
        self.steps(t, (("", callout("Result = interval + confidence", CYAN, 28)), ("The exact interval of", callout("Clopper-Pearson: valid for every true probability", OKAY, 28)), ("Don't use the simple", callout("No Wald formula for high probabilities", ERR, 28)), ("The confidence describes", callout("Influence of chance, not quality of the model", AMBER, 28))), self.KEY, 0.45)

    # -- 7 number of runs -----------------------------------------------------------------------------------------------------
    def p_size_1(self, t):
        self.steps(t, (("", callout("Decision before the campaign", CYAN, 28, head="Number of runs")), ("The requirement contains", callout("Probability of success, confidence", AMBER, 28, head="Requirement")), ("The remaining risk", callout("1 − confidence", ERR, 28, head="Risk of a wrong acceptance"))), gap=0.7)

    def _plan(self):
        return self._table(["Required probability", "No failure", "One failure"], [["95 %", "45", "77"], ["99 %", "230", "388"], ["99.9 %", "2302", "3889"]], align="rrr", size=30, dy=1.0, width=12.0, colors={}, at=(-6.0, 2.1))

    def p_size_2(self, t):
        from math import comb
        for r, a, b in ((.95, 45, 77), (.99, 230, 388), (.999, 2302, 3889)):
            for n, f in ((a, 0), (b, 1)):
                ac = lambda m: sum(comb(m, i) * (1 - r) ** i * r ** (m - i) for i in range(f + 1))                    # noqa: E731, B023
                assert ac(n) <= .1 < ac(n - 1)
        self.steps(t, (("", callout("No failure permitted", CYAN, 28, head="Simplest plan")), ("The probability that all", bullet("P(all successful) decreases with the number of runs", size=28)), ("The formula is", callout("Your derivation", AMBER, 28, head="Formula"))), gap=0.7)

    def p_size_3(self, t):
        tab = self._plan()
        tab.head[2].set_opacity(0)
        for r in tab.r:
            r[2].set_opacity(0)
        self.show([callout("Confidence 90 %", CYAN, 28)(12.0).move_to([0, -2.4, 0]), tab.head])
        t.at("forty-five runs", tab.r[0])
        t.at("For ninety-nine percent", tab.r[1])
        t.at("for ninety-nine point nine", tab.r[2])

    def p_size_4(self, t):
        tab = self._plan()
        self.show([callout("Confidence 90 %", CYAN, 28)(12.0).move_to([0, -2.4, 0]), tab.head, tab.r[0]])
        t.at("With one permitted failure", tab.r[1], tab.r[2])

    def p_size_5(self, t):
        self.steps(t, (("", callout("Add runs until the result is sufficient", ERR, 28, head="Not permitted")), ("The number of runs", callout("Number of runs depends on the result", AMBER, 28, head="Reason")), ("In every extension", callout("Another opportunity for chance", AMBER, 28)), ("the stated confidence", label("Stated confidence no longer correct", ERR, 28))), gap=0.42)

    def p_size_6(self, t):
        tab = self._table(["Campaign", "Wrong acceptance"], [["planned", "10 %"], ["up to 3 extensions", "20 %"], ["up to 10 extensions", "28 %"]], align="lr", size=30, dy=1.0, width=11.8, colors={0: OKAY, 1: AMBER, 2: ERR}, at=(-5.9, 2.1))
        self.show([tab.head])
        t.at("A planned campaign", tab.r[0])
        t.at("extended up to three", tab.r[1])
        t.at("With ten extensions", tab.r[2])
        t.at("The risk has", callout("Report in all cases: 90 % confidence", ERR, 28)(11.8).move_to([0, -2.4, 0]))

    def p_size_7(self, t):
        self.steps(t, (("", callout("Computing time", ERR, 28, head="Limit")), ("The simulation can be", bullet("Faster simulation", size=28)), ("the requirement can be", bullet("Specific cases near the limits", size=28)), ("But the statement must", callout("The statement must fit the effort", AMBER, 28))), gap=0.6)

    def p_size_8(self, t):
        self.steps(t, (("", callout("Runs and permitted failures fixed before the campaign", CYAN, 28)), ("Higher probabilities require", callout("Higher probability: many more runs", AMBER, 28)), ("Don't extend a campaign", callout("No extension because of an unwelcome result", ERR, 28)), ("A changed design", callout("Changed design: new campaign", OKAY, 28))), self.KEY, 0.45)

    # -- 8 levels -------------------------------------------------------------------------------------------------------------
    def _levels(self):
        return self._table(["Level", "Real element", "Adds"], [["Simulation (SIL)", "flight software", "many cases"], ["Processor (PIL)", "processor", "timing, delays"], ["Hardware (HIL)", "avionics, interfaces", "integrated performance"], ["Flight", "everything", "real environment"]], align="lll", size=28, dy=.85, width=12.8, colors={0: DIM, 1: CYAN, 2: AMBER, 3: OKAY}, at=(-6.4, 2.15))

    def p_level_1(self, t):
        tab = self._levels()
        self.show([tab.head, tab.r[0]])
        t.at("In processor-in-the-loop", tab.r[1])

    def p_level_2(self, t):
        tab = self._levels()
        self.show([tab.head, tab.r[0], tab.r[1], tab.r[2]])
        t.at("For LADEE, these", callout("LADEE: tests with the highest fidelity", AMBER, 28)(12.8).move_to([0, -2.55, 0]))

    def p_level_3(self, t):
        tab = self._levels()
        self.show([tab.head, tab.r[0], tab.r[1], tab.r[2]])
        t.at("The real dynamics", tab.r[3])
        t.at("In the opposite direction", callout("Lower levels: faster, cheaper, more cases", CYAN, 28)(12.8).move_to([0, -2.55, 0]))

    def p_level_4(self, t):
        self.steps(t, (("", callout("Same scenarios, same criteria on every level", CYAN, 28)), ("If a case passes", callout("Passes in the simulation, fails with the hardware", ERR, 28, head="Observation")), ("the investigation starts with", callout("Start with the elements that were added", AMBER, 28, head="Investigation"))), gap=0.7)

    def p_level_5(self, t):
        self.steps(t, (("", callout("Inertial units only simulated in the closed-loop tests", ERR, 27, head="Ariane 5")), ("The board recommended", label("Recommendation of the board", OKAY, 28, weight="BOLD")), ("as much real equipment", bullet("As much real equipment as feasible", size=28)), ("realistic input data", bullet("Realistic input data", size=28)), ("complete closed-loop tests", bullet("Complete closed-loop tests before every mission", size=28))), gap=0.5)

    def p_level_6(self, t):
        n = [node(s, 2.9, 1.2, c, sub=u, at=(x, 1.2, 0), size=24) for s, u, c, x in (("Commands", "recorded in flight", AMBER, -5.0), ("Simulation", "calculated motion", CYAN, -1.65), ("Comparison", "measured motion", OKAY, 1.7), ("Model", "new parameters", CYAN, 5.05))]
        self.show([label("Validation with flight data", INK, 28, weight="BOLD").move_to([0, 2.35, 0])])
        t.at("The recorded commands", n[0], n[1], link(n[0], n[1]))
        t.at("the calculated motion", n[2], link(n[1], n[2]))
        t.at("Differences lead to", n[3], link(n[2], n[3]))
        t.at("Afterwards, the campaign", callout("Repeat the campaign: its assumptions have changed", AMBER, 28)(12.8).move_to([0, -1.0, 0]))

    def p_level_7(self, t):
        self.steps(t, (("", label("Test report", CYAN, 28, weight="BOLD")), ("It names the requirement", bullet("Requirement, versions of software and model", size=28)), ("the configuration with", bullet("Configuration: rates, seeds", size=28)), ("the results with", bullet("Results with intervals, all deviations", size=28)), ("Failed runs and", bullet("Failed runs and corrected errors", size=28)), ("Another engineer must", callout("Another engineer can repeat the campaign", OKAY, 28))), gap=0.42)

    def p_level_8(self, t):
        self.steps(t, (("", callout("Each level: more real elements, fewer assumptions", CYAN, 28)), ("Use the same scenarios", callout("Same scenarios and criteria on all levels", AMBER, 28)), ("Validate the model", callout("Validate the model with flight data", OKAY, 28)), ("The report must", callout("Report: exact repetition possible, with the failures", ERR, 28))), self.KEY, 0.45)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Requirements fulfilled", CYAN, 28, head="Verification")), ("validation shows that", callout("Suitable for the task", AMBER, 28, head="Validation")), ("The traceability matrix", callout("Connects requirements and tests, shows gaps", OKAY, 28, head="Traceability matrix"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("All uncertain parameters together", CYAN, 28)), ("In our example", callout("Combinations failed, single parameters didn't", ERR, 28)), ("The result is stated", callout("Confidence interval", OKAY, 28)), ("The number of runs", callout("Number of runs fixed before; valid for the ranges", AMBER, 28))), gap=0.42)

    def p_recap_3(self, t):
        self.steps(t, (("", label("Your work", CYAN, 28, weight="BOLD")), ("you program the intervals", bullet("Intervals, samples, campaign, traceability matrix", size=28)), ("You derive the number", bullet("Number of runs, centre of the Wilson interval", size=28)), ("The project of", callout("Complete verification campaign with a report", AMBER, 28, head="Project of the module"))), gap=0.6)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Ten modules, 42 lectures", CYAN, 28, head="End of the course")), ("It began with", bullet("From the description of an attitude", size=28)), ("it ends with", bullet("to the evidence that a control system works", size=28)), ("The next step", callout("Application in your own project", OKAY, 28, head="Next step"))), gap=0.6)
