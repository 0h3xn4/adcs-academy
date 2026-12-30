"""m10.L3 Flight code in C: the pictures (script: L3_flight_code_c.script.md).

The limiter for a torque command is an own example and isn't part of the exercise. The curves come from L3_windup.csv.

Not shown: functions of the exercise, the approximation for the normalisation, the discrete transfer function of the integral part, a general
rule for the distance of two floating-point numbers, a reason for the treatment of the state after an invalid input."""

from functools import lru_cache
from pathlib import Path

from adcs_academy.lecture_pro import *  # noqa: F403

CODE_BG, KEYW = "#0e1b2a", "#9ab8ff"


@lru_cache
def windup():
    return np.loadtxt(Path(__file__).with_name("L3_windup.csv"), delimiter=",", skiprows=1).T


class Lecture(ProLecture):

    TX = (1.7, 6.75, -3.0, 2.3)

    def _table(self, *a, at=(-6.3, 1.8), **k):
        return Table(*a, **k).move_to([*at, 0], aligned_edge=UP + LEFT)

    def _code(self, lines, at=(-6.4, 2.2), size=25, dy=.56, width=12.8):
        """Lines of C in a panel. A line is a text or (text, colour); leading spaces give the indentation."""
        x, y = at
        g = VGroup()
        for i, s in enumerate(lines):
            s, c = s if isinstance(s, tuple) else (s, INK)
            n = len(s) - len(s.lstrip())
            m = Text(s.strip() or " ", font=MONO, font_size=size, color=c)
            g.add(m.move_to([x + .35 + n * size * .0084, y - .5 - i * dy, 0], aligned_edge=LEFT))
        h = dy * len(lines) + .45
        return VGroup(Rectangle(width=width, height=h, color=DIM, stroke_width=2, fill_color=CODE_BG, fill_opacity=1).move_to([x, y, 0], aligned_edge=UP + LEFT), g)

    # -- introduction ---------------------------------------------------------------------------------------------------------
    def p_open_1(self, t):
        head = VGroup(label("Module 10   Integration and verification   |   Lecture 3", CYAN, 24), para("Flight code in C", 13, 40, weight="BOLD")).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([CX0, 1.9, 0], aligned_edge=LEFT)
        a, b = node("Design model", 4.4, 1.2, CYAN, sub="design and analysis", at=(-4.3, -.5, 0)), node("Flight code", 4.4, 1.2, OKAY, sub="compiled program", at=(4.3, -.5, 0))
        self.show([head])
        t.at("The control loop of", a)
        t.at("The flight computer needs", b, link(a, b))
        t.at("including the behaviour", callout("Defined behaviour for every input", AMBER, 28)(12.8).move_to([0, -2.3, 0]))

    def p_open_2(self, t):
        self.steps(t, (("", callout("Common in safety-critical systems", CYAN, 28, head="C")), ("There are many mature", bullet("Mature compilers and analysis tools", size=28)), ("most coding guidelines", bullet("Most coding guidelines", size=28)), ("The price is", callout("Permits many errors", ERR, 28, head="Price"))), gap=0.6)

    def p_open_3(self, t):
        self.steps(t, (("", callout("Equivalence of two programs", CYAN, 28, head="Central question")), ("two correct programs usually", bullet("Correct programs differ in the last digits", size=28)), ("two different programs can", bullet("Different programs can agree for normal inputs", size=28))), gap=0.7)

    def p_open_4(self, t):
        self.steps(t, (("", callout("Filter and rate controller, basic elements of C", CYAN, 28, head="Assumed")), ("Two derivations are", label("Your own work", AMBER, 28, weight="BOLD")), ("The first is an", bullet("Normalisation without a square root (approximation)", size=28)), ("The second is the", bullet("Discrete transfer function of the integral part", size=28))), gap=0.55)

    def p_open_5(self, t):
        rows = self.agenda()
        self.show([])
        for s, r in zip(("Section one compares", "Section two presents", "section three the interface", "Section four treats", "section five the limitation", "Section six is", "section seven about", "section eight about"), rows):
            t.at(s, r)

    def p_open_6(self, t):
        self.steps(t, (("", label("Objectives", CYAN, 28, weight="BOLD")), ("you can write flight", bullet("Flight functions with fixed memory and status codes", size=28)), ("You can explain integrator", bullet("Integrator windup and one remedy", size=28)), ("you can plan a comparison", bullet("Comparison of code and model", size=28)), ("with suitable inputs", bullet("Suitable inputs, justified tolerance", size=28))), self.WIDE, 0.5)

    # -- 1 model and code -----------------------------------------------------------------------------------------------------
    def p_code_1(self, t):
        tab = self._table(["Design model", "Flight code"], [["easy to change", "bounded execution time"], ["easy to plot", "bounded memory"], ["for the engineer", "defined reaction to every input"]], align="ll", size=30, dy=1.0, width=12.4, colors={}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("The design model must", *[r[0] for r in tab.r])
        t.at("The flight code must", *[r[1:] for r in tab.r])
        t.at("Both contain the", callout("Same algorithm", OKAY, 28)(12.4).move_to([0, -2.4, 0]))

    def p_code_2(self, t):
        self.steps(t, (("", callout("Code generated from the model", CYAN, 28, head="First way")), ("The control software of", bullet("Example: lunar spacecraft LADEE", size=28)), ("The other way is", callout("Programming by hand", AMBER, 28, head="Second way")), ("because it shows", bullet("Used here: every decision is visible", size=28))), gap=0.5)

    def p_code_3(self, t):
        self.steps(t, (("", callout("Not automatically correct", ERR, 28, head="Generated code")), ("The LADEE team tested", callout("Similar processors; engineering models of the avionics", CYAN, 28, head="Tests in the LADEE project")), ("The design model supplies", callout("Reference values from the design model", OKAY, 28))), gap=0.7)

    def p_code_4(self, t):
        n = [node("Header file", 4.2, 1.3, AMBER, sub="contract", at=(0, 1.5, 0), size=25), node("Program", 3.8, 1.2, CYAN, at=(-4, -.6, 0), size=25), node("Tests", 3.8, 1.2, OKAY, at=(4, -.6, 0), size=25)]
        self.show([n[0]])
        t.at("It contains the data types", callout("Data types, signatures, return codes, exact algorithm", AMBER, 28)(12.8).move_to([0, -2.3, 0]))
        t.at("The program and the tests", n[1], n[2], link(n[0], n[1]), link(n[0], n[2]))

    def p_code_5(self, t):
        self.steps(t, (("", callout("“The controller has an integral part”", ERR, 28, head="Not sufficient")), ("whether the integrator is", bullet("Update before or after the use?", size=28)), ("when it's limited", bullet("When is it limited? What happens at the limit?", size=28)), ("Each open point", callout("Each open point permits two different programs", AMBER, 28))), gap=0.6)

    def p_code_6(self, t):
        self.steps(t, (("", label("Your exercise", CYAN, 28, weight="BOLD")), ("the product and the", bullet("Quaternion product and normalisation", size=28)), ("one step of the complementary", bullet("One step of the complementary filter", size=28)), ("one step of the rate", bullet("One step of the rate controller", size=28)), ("It's a function that", callout("Limiter for the change of a torque command", AMBER, 28, head="Example of this lecture"))), gap=0.42)

    def p_code_7(self, t):
        x = np.linspace(0, 10, 101)
        c = np.where(x < 1, 0, np.where(x < 6, 40, 10))
        y = [0.0]
        for a in c[1:]:
            y.append(y[-1] + np.clip(a - y[-1], -1.0, 1.0))
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 10), (0, 50), "Time (steps)", "Torque, mN m", [0, 2, 4, 6, 8, 10], [0, 10, 20, 30, 40, 50], fx=lambda v: f"{10 * v:g}")
        led = self.ledger(self.TX, callout("Desired torque, largest change", CYAN, 27, head="Inputs"), callout("Follows the command, limited change", AMBER, 27, head="Output"), callout("Last output", OKAY, 28, head="Internal value"), gap=0.6)
        self.show([P])
        t.at("It receives the desired", P.line(x, c, CYAN, 4, dash=True), led[0])
        t.at("The output moves towards", P.line(x, y, AMBER, 6), led[1])
        t.at("The function has one", led[2])

    def p_code_8(self, t):
        self.steps(t, (("", callout("Same algorithm, bounded resources, defined reaction", CYAN, 28)), ("The header file is", callout("The header file is the contract", AMBER, 28)), ("Code and tests are", callout("Code and tests are derived from the contract", OKAY, 28))), self.KEY, 0.7)

    # -- 2 rules --------------------------------------------------------------------------------------------------------------
    def p_rules_1(self, t):
        self.steps(t, (("", callout("More than 100 rules", DIM, 28, head="Most guidelines")), ("Gerard Holzmann of", callout("10 rules (Holzmann, Jet Propulsion Laboratory)", CYAN, 28, head="The Power of Ten")), ("with the argument that", callout("A small, clear set is followed, and tools can check it", OKAY, 28, head="Argument"))), gap=0.7)

    def p_rules_2(self, t):
        self.steps(t, (("", callout("No dynamic allocation after the initialisation", CYAN, 28, head="Rule: memory")), ("The functions for memory", bullet("Unpredictable behaviour", size=28)), ("a whole class of errors", bullet("Never released, or used after the release", size=28))), gap=0.7)

    def p_rules_3(self, t):
        c = [CYAN] * 7
        w = [1.6, 1.1, 1.3, .9, 1.5, 1.2, 1.4]
        g, x = VGroup(), -6.2
        for a, b in zip(c, w):
            g.add(Rectangle(width=b, height=.9, color=a, fill_color=a, fill_opacity=.35, stroke_width=2).move_to([x + b / 2, 1.2, 0]))
            x += b + .55
        need = Rectangle(width=2.4, height=.9, color=ERR, stroke_width=4).move_to([-5.0, -.35, 0])
        self.show([label("Free gaps between used blocks", DIM, 24).move_to([-6.2, 2.05, 0], aligned_edge=LEFT), g])
        t.at("A request may then", need, label("Request: larger than every gap, smaller than their sum", ERR, 25).next_to(need, RIGHT, .3))
        t.at("For these reasons", callout("Arrays with a fixed size", OKAY, 28, head="MISRA C, directive 4.12")(12.8).move_to([0, -2.1, 0]))

    def p_rules_4(self, t):
        self.steps(t, (("", callout("Functions mustn't call themselves, directly or indirectly", CYAN, 27, head="Rule: no recursion")), ("Without recursion", callout("Largest stack size can be calculated", AMBER, 28, head="Consequence")), ("this proves that", callout("Program remains within its memory", OKAY, 28, head="With the memory rule"))), gap=0.7)

    def p_rules_5(self, t):
        self.show([self._code([("while (error > 1e-9) { ... }", ERR)], at=(-6.4, 2.2), dy=.6)])
        t.at("An iteration that runs", callout("Can become infinite with an unexpected input", ERR, 28)(12.8).move_to([0, .55, 0]))
        t.at("The remedy is", self._code([("for (int i = 0; i < 10; i++) { ... }", OKAY), ("return ERR_NO_CONVERGENCE;", OKAY)], at=(-6.4, -.3), dy=.6), callout("Fixed upper limit and an error code", OKAY, 28)(12.8).move_to([0, -2.5, 0]))

    def p_rules_6(self, t):
        self.steps(t, (("", callout("Checks its parameters", CYAN, 28, head="Each function")), ("each caller checks", callout("Checks the return value", CYAN, 28, head="Each caller")), ("According to the author", callout("Probably violated most frequently (Holzmann)", ERR, 28))), gap=0.7)

    def p_rules_7(self, t):
        tab = self._table(["Rule", "Property for all inputs"], [["fixed memory, no recursion", "memory demand known"], ["bounded loops", "upper limit of the execution time"]], align="ll", size=29, dy=1.05, width=12.8, colors={}, at=(-6.4, 2.1))
        self.show([tab.head])
        t.at("Without dynamic memory", tab.r[0])
        t.at("With bounded loops", tab.r[1])
        t.at("A test shows", callout("A test covers some inputs, these properties cover all", AMBER, 28)(12.8).move_to([0, -1.8, 0]))

    def p_rules_8(self, t):
        self.steps(t, (("", callout("No dynamic memory after the start, no recursion", CYAN, 28)), ("only loops with", callout("Loops with a fixed upper limit", CYAN, 28)), ("Check parameters and", callout("Check parameters and return values", AMBER, 28)), ("The purpose of", callout("Bounded memory and execution time, verified by tools", OKAY, 28))), self.KEY, 0.45)

    # -- 3 interface ----------------------------------------------------------------------------------------------------------
    def _iface(self):
        return self._code(["typedef struct { double last; } slew_state_t;", "", "int slew_step(", "    slew_state_t *state,   /* last output, N m    */", "    double command,        /* desired torque, N m */", "    double max_change,     /* per step, N m       */", "    double *output);       /* limited torque, N m */"], size=24, dy=.52)

    def p_iface_1(self, t):
        c = self._iface()
        box, g = c
        self.show([box, g[2]])
        t.at("The first parameter is", g[0], g[3])
        t.at("Then follow the command", g[4], g[5])
        t.at("The last parameter is", g[6])
        t.at("The return value", callout("int: status", AMBER, 28)(12.8).move_to([0, -2.6, 0]))

    def p_iface_2(self, t):
        tab = self._table(["Status", "Meaning", "Output"], [["0", "inputs valid", "regular result"], ["negative", "invalid input", "fallback value"]], align="lll", size=30, dy=1.05, width=12.4, colors={0: OKAY, 1: ERR}, at=(-6.2, 2.1))
        self.show([tab.head])
        t.at("Zero means that", tab.r[0])
        t.at("A negative number means", tab.r[1])
        t.at("both outputs look", callout("Both outputs look like normal numbers", AMBER, 28)(12.4).move_to([0, -1.8, 0]))

    def p_iface_3(self, t):
        self.show([self._code(["int slew_step(double command, ...)", "{", ("    static double last = 0.0;", ERR), "    ...", "}"], dy=.5)])
        t.at("It keeps its value", callout("Keeps its value between two calls", CYAN, 28)(12.8).move_to([0, -1.55, 0]))
        t.at("The problem appears", callout("Second use of the function", ERR, 28, head="Problem")(12.8).move_to([0, -2.65, 0]))

    def p_iface_4(self, t):
        a, b = node("Actuator 1", 3.4, 1.0, CYAN, at=(-4.5, 1.6, 0), size=24), node("Actuator 2", 3.4, 1.0, AMBER, at=(-4.5, .1, 0), size=24)
        m = node("last", 3.4, 1.4, ERR, sub="static: one memory", at=(.9, .85, 0), size=25)
        self.show([a, b])
        t.at("all of them share", m, link(a, m), link(b, m))
        t.at("In our test", callout("Outputs wrong by up to 20 mN m, as large as the signal", ERR, 28, head="Two channels")(12.8).move_to([0, -1.2, 0]))
        t.at("Each channel alone", callout("Each channel alone passes every test", AMBER, 28)(12.8).move_to([0, -2.5, 0]))

    def p_iface_5(self, t):
        a, b = node("Actuator 1", 3.4, 1.0, CYAN, at=(-4.5, 1.6, 0), size=24), node("Actuator 2", 3.4, 1.0, AMBER, at=(-4.5, .1, 0), size=24)
        c, d = node("state 1", 3.4, 1.0, CYAN, at=(.9, 1.6, 0), size=24), node("state 2", 3.4, 1.0, AMBER, at=(.9, .1, 0), size=24)
        self.show([a, b, c, d, link(a, c), link(b, d)])
        t.at("Each instance has", callout("Belongs to the caller, one for each instance", CYAN, 28, head="State structure")(12.8).move_to([0, -1.2, 0]))
        t.at("The same state and", callout("Same state + same inputs = same output", OKAY, 28)(12.8).move_to([0, -2.5, 0]))

    def p_iface_6(self, t):
        self.steps(t, (("", callout("Smallest possible scope for all data", CYAN, 28, head="General rule")), ("If a variable isn't", callout("Can't be changed by another part of the program", OKAY, 28, head="Not visible")), ("If a wrong value", callout("Only a few statements can be the cause", AMBER, 28, head="Wrong value"))), gap=0.7)

    def p_iface_7(self, t):
        self.show([self._code(["void quarter_turn(const double a[2], double b[2])", "{", "    b[0] = -a[1];", ("    b[1] =  a[0];   /* a[0] is already lost, if b == a */", ERR), "}"], dy=.5)])
        t.at("Consider the rotation", callout("Same array for input and output", AMBER, 28, head="Aliasing")(12.8).move_to([0, -1.6, 0]))
        t.at("The vector one", callout("(1, 0) becomes (0, 0) instead of (0, 1)", ERR, 28)(12.8).move_to([0, -2.75, 0]))

    def p_iface_8(self, t):
        self.show([self._code(["{", ("    const double x = -a[1];", OKAY), ("    const double y =  a[0];", OKAY), "    b[0] = x;  b[1] = y;", "}"], dy=.5)])
        t.at("The contract should state", callout("State whether the same array is permitted", CYAN, 28, head="Contract")(12.8).move_to([0, -1.6, 0]))
        t.at("a test must cover", callout("If permitted: a test for this case", AMBER, 28)(12.8).move_to([0, -2.75, 0]))

    def p_iface_9(self, t):
        self.steps(t, (("", callout("No hidden memory", CYAN, 28)), ("The state is", callout("State of the caller, status as return value", AMBER, 28)), ("the results are", callout("Results written at the end", CYAN, 28)), ("This makes the function", callout("Repeatable, several instances, simple to test", OKAY, 28))), self.KEY, 0.45)

    # -- 4 invalid inputs -----------------------------------------------------------------------------------------------------
    def p_guard_1(self, t):
        self.steps(t, (("", callout("Bus error: invalid number", ERR, 28, head="Sensors and interfaces fail")), ("an error in the time", bullet("Error in the time measurement: interval of zero", size=28)), ("A function in the control", bullet("Can't stop with an error message", size=28)), ("It must supply", callout("Usable output in every cycle", OKAY, 28))), gap=0.6)

    def p_guard_2(self, t):
        tab = self._table(["Comparison", "Result"], [["NaN > limit", "false"], ["NaN < limit", "false"], ["NaN == NaN", "false"]], align="ll", size=30, dy=.95, width=11.4, colors={}, at=(-5.7, .95))
        self.show([callout("Infinity (∞) and not a number (NaN)", CYAN, 28, head="Special values")(11.4).move_to([0, 2.0, 0])])
        t.at("This value has an", tab.head)
        t.at("It's neither greater", tab.r[0])
        t.at("nor smaller", tab.r[1])
        t.at("nor equal", tab.r[2])

    def p_guard_3(self, t):
        self.show([self._code([("if (d >  max_change) d =  max_change;   /* false */", ERR), ("if (d < -max_change) d = -max_change;   /* false */", ERR), "state->last += d;"])])
        t.at("so the value passes", callout("NaN passes both limits", ERR, 28)(12.8).move_to([0, -.55, 0]))
        t.at("One invalid command", callout("All later outputs invalid: 1500 of 2000", ERR, 28, head="One invalid command")(12.8).move_to([0, -2.0, 0]))

    def p_guard_4(self, t):
        self.show([self._code([("if (!isfinite(command)) { ... }", OKAY)])])
        tab = self._table(["Value", "isfinite"], [["ordinary numbers, zero", "true"], ["infinite, NaN", "false"]], align="ll", size=30, dy=.95, width=11.4, colors={0: OKAY, 1: ERR}, at=(-5.7, .75))
        t.at("It's called isfinite", tab.head, tab.r[0])
        t.at("It's false for", tab.r[1])
        t.at("One check at", callout("At the beginning, before the state changes", CYAN, 28)(11.4).move_to([0, -2.6, 0]))

    def p_guard_5(self, t):
        self.steps(t, (("", label("Finite, but invalid", ERR, 28, weight="BOLD")), ("A permitted change", bullet("Permitted change of zero or less", size=28)), ("The normalisation of", bullet("Quaternion with zero length", size=28)), ("a sampling interval of", bullet("Sampling interval of zero", size=28)), ("The contract lists", callout("Each case with status and fallback value", OKAY, 28, head="Contract"))), gap=0.5)

    def p_guard_6(self, t):
        tab = self._table(["Function", "Fallback value"], [["Limiter", "last valid output"], ["Torque controller", "zero, for example"]], align="ll", size=30, dy=1.05, width=11.8, colors={0: CYAN, 1: AMBER}, at=(-5.9, 2.1))
        self.show([tab.head])
        t.at("For the limiter", tab.r[0])
        t.at("For a torque controller", tab.r[1])
        t.at("The decision belongs", callout("Decision of the design, stated in the contract", OKAY, 28)(11.8).move_to([0, -1.8, 0]))

    def p_guard_7(self, t):
        self.steps(t, (("", callout("Accelerometer sample outside the gate", CYAN, 28, head="Normal event")), ("It's then simply not", bullet("Sample not used, prediction with the gyro", size=28)), ("The status remains", bullet("Status: 0", size=28)), ("If normal events are", callout("Too many reports: the real errors are ignored", ERR, 28))), gap=0.6)

    def p_guard_8(self, t):
        self.steps(t, (("", callout("Little effect", OKAY, 28, head="One invalid sample")), ("If the sensor fails", callout("Output frozen: flight without control", ERR, 28, head="Permanent failure")), ("The caller has to", callout("Counts the errors, changes the sensor or the mode", CYAN, 28, head="Caller"))), gap=0.7)

    def p_guard_9(self, t):
        self.steps(t, (("", callout("Check inputs before a calculation and before the state", CYAN, 28)), ("Comparisons with limits", callout("Comparisons don't detect NaN", ERR, 28)), ("the contract states", callout("Contract: status, fallback value, treatment of the state", AMBER, 28)), ("The caller reacts", callout("The caller reacts to the status", OKAY, 28))), self.KEY, 0.45)

    # -- 5 windup -------------------------------------------------------------------------------------------------------------
    def p_wind_1(self, t):
        x = np.linspace(-2, 2, 81)
        P = Plot((-6.5, 1.4, -2.7, 2.4), (-2, 2), (-1.4, 1.4), "Controller output / limit", "Torque / limit", [-2, -1, 0, 1, 2], [-1, 0, 1])
        led = self.ledger(self.TX, callout("Open control loop", ERR, 28, head="Saturated"), callout("Not aware of the limit", AMBER, 28, head="Controller"), gap=0.8)
        self.show([P, P.line(x, np.clip(x, -1, 1), CYAN, 6)])
        t.at("The control loop is", led[0])
        t.at("The controller doesn't", led[1])

    def p_wind_2(self, t):
        self.steps(t, (("", callout("Error remains large, integral grows", CYAN, 28, head="During the saturation")), ("When the error finally", callout("Output stays at the limit", ERR, 28, head="After the change of sign")), ("This effect is called", callout("Integrator windup", AMBER, 28, head="Name"))), gap=0.7)

    def _rate(self):
        d = windup()
        P = Plot((-6.5, 1.4, -2.7, 2.4), (0, 3), (0, 5), "Time, s", "Angular velocity, rad/s", [0, .5, 1, 1.5, 2, 2.5, 3], [0, 1, 2, 3, 4, 5])
        return d, P, P.line(d[0], d[1], DIM, 3, dash=True)

    def p_wind_3(self, t):
        d, P, c = self._rate()
        assert abs(d[2].max() / 3 - 1.46) < .01 and abs(d[0][abs(d[2] - 3) > .15].max() - .1 - 1.96) < .03 and abs(d[4].max() - 80) < 1e-6
        led = self.ledger(self.TX, callout("80 mN m", CYAN, 28, head="Limit of the torque"), callout("46 %", ERR, 28, head="Overshoot"), callout("2.0 s (to 5 %)", AMBER, 28, head="Settling time"), gap=0.6)
        self.show([P, c])
        t.at("the torque is limited", led[0])
        t.at("With the simple integral", P.line(d[0], d[2], ERR, 6), led[1])
        t.at("It takes almost", led[2])

    def p_wind_4(self, t):
        self.steps(t, (("", callout("Integration switched off under a condition", CYAN, 28, head="Conditional integration (clamping)")), ("The output is saturated", bullet("The output is saturated, and", size=28)), ("the error would drive", bullet("the error drives it further into the saturation", size=28)), ("Then the integral keeps", callout("Integral keeps its value", OKAY, 28))), gap=0.6)

    def p_wind_5(self, t):
        d, P, c = self._rate()
        assert d[3].max() / 3 < 1.01 and abs(d[0][abs(d[3] - 3) > .15].max() - .1 - .57) < .03
        led = self.ledger(self.TX, callout("Integration continues", CYAN, 28, head="Opposite sign"), callout("Below 1 %", OKAY, 28, head="Overshoot"), callout("0.6 s (to 5 %)", OKAY, 28, head="Settling time"), gap=0.6)
        self.show([P, c, P.line(d[0], d[2], ERR, 4), led[0]])
        t.at("With this method", P.line(d[0], d[3], OKAY, 6), led[1])
        t.at("the rate settles", led[2])

    def p_wind_6(self, t):
        tab = self._table(["Method", "Principle", "Parameters"], [["Back-calculation", "feedback of the excess", "one more"], ["Conditional integration", "integration switched off", "none"]], align="lll", size=28, dy=1.05, width=12.8, colors={0: AMBER, 1: CYAN}, at=(-6.4, 2.1))
        self.show([tab.head])
        t.at("In the method called", tab.r[0])
        t.at("Conditional integration needs", tab.r[1])
        t.at("For a comparison", callout("Same method in the model and in the code", OKAY, 28)(12.8).move_to([0, -1.8, 0]))

    def p_wind_7(self, t):
        self.steps(t, (("", callout("Jump of the command: large peak of the output", ERR, 28, head="Derivative of the control error")), ("The usual solution", callout("No peak", OKAY, 28, head="Derivative of the measured value")), ("While the command is", label("Same result while the command is constant", DIM, 28)), ("In the literature", callout("Setpoint weighting", CYAN, 28, head="Name"))), gap=0.42)

    def p_wind_8(self, t):
        kp = .016 * 25
        assert abs(kp * .1 - .04) < 1e-9 and abs(kp * .01 * .1 / .004 - .1) < 1e-9
        tab = self._table(["Jump of 0.1 rad/s in 4 ms", "Torque"], [["Proportional part", "40 mN m"], ["Derivative part of the error", "100 mN m"], ["Limit of the actuator", "80 mN m"]], align="lr", size=30, dy=1.0, width=12.0, colors={0: CYAN, 1: ERR, 2: DIM}, at=(-6.0, 2.1))
        self.show([tab.head])
        t.at("a jump of only", tab.r[0])
        t.at("The derivative part of", tab.r[1])
        t.at("That's more than", tab.r[2])

    def p_wind_9(self, t):
        self.steps(t, (("", callout("Saturation opens the loop, the integral winds up", ERR, 28)), ("Conditional integration stops", callout("Conditional integration stops the integral", OKAY, 28)), ("The derivative acts", callout("Derivative of the measurement", CYAN, 28)), ("All of these details", callout("All details are part of the contract", AMBER, 28))), self.KEY, 0.45)

    # -- 6 floating point -----------------------------------------------------------------------------------------------------
    def p_float_1(self, t):
        assert round(24 * np.log10(2)) == 7 and round(53 * np.log10(2)) == 16
        tab = self._table(["Type", "Significand", "Decimal digits"], [["float", "24 bits", "about 7"], ["double", "53 bits", "about 16"]], align="lrr", size=31, dy=1.05, width=11.4, colors={0: AMBER, 1: CYAN}, at=(-5.7, 2.1))
        self.show([tab.head])
        t.at("The type float has", tab.r[0])
        t.at("The type double has", tab.r[1])
        t.at("Some flight processors", callout("Some processors calculate quickly only with float", DIM, 28)(11.4).move_to([0, -1.8, 0]))

    def p_float_2(self, t):
        assert repr((.1 + .2) + .3) == "0.6000000000000001" and repr(.1 + (.2 + .3)) == "0.6"
        self.steps(t, (("", callout("0.1 has no exact binary form", ERR, 28)), ("The sum of one", eq(r"(0.1 + 0.2) + 0.3 = 0.60000000000000009", size=46, color=AMBER, cap="Type double")), ("depends on the order", eq(r"0.1 + (0.2 + 0.3) = 0.59999999999999998", size=46, color=CYAN, cap="Other order"))), gap=0.7)

    def p_float_3(self, t):
        f = np.float32(0)
        for _ in range(225000 // 15):                                                 # one minute: the clock is still correct to 0.1 s
            f = np.float32(f + np.float32(.004))
        assert abs(float(f) - 60) < .1
        tab = self._table(["Operating time", "Error of the clock"], [["1 h", "−26 s"], ["10 h", "−13 min"]], align="rr", size=31, dy=1.05, width=11.4, colors={0: AMBER, 1: ERR}, at=(-5.7, .7))
        self.show([callout("t = t + 0.004f, every 4 ms", CYAN, 28, head="Clock with the type float")(11.4).move_to([0, 1.8, 0])])
        t.at("the clock is", tab.head, tab.r[0])
        t.at("After ten hours", tab.r[1])

    def p_float_4(self, t):
        a = np.float32(131072)
        assert np.float32(a + np.float32(.004)) == a and float(np.nextafter(a, np.float32(1e9)) - a) == .015625
        self.steps(t, (("", callout("After 28 h: t = 131 072 s", ERR, 28, head="The clock stops")), ("The sum is then so", eq(r"131072 + 0.004 = 131072", size=54, color=AMBER, cap="Distance to the next number: 0.016")), ("This effect is called", callout("Absorption, without any error message", CYAN, 28))), gap=0.6)

    def p_float_5(self, t):
        d = 360000 * 10 * (0.1 - int(.1 * 2 ** 23) / 2 ** 23) / 10 * 10
        assert abs(d - .3433) < .0005
        self.steps(t, (("", callout("Air defence system Patriot, 1991", CYAN, 28)), ("counted the time in", bullet("Time in tenths of a second, as an integer", size=28)), ("it was multiplied by", bullet("Multiplied by 0.1, stored with 24 bits", size=28)), ("After one hundred hours", callout("0.34 s", ERR, 28, head="Error after 100 h"))), gap=0.6)

    def p_float_6(self, t):
        self.steps(t, (("", callout("687 m", ERR, 28, head="Error of the position")), ("the system therefore searched", callout("Missile not found, 28 soldiers died", ERR, 28, head="25 February 1991")), ("The error had been", callout("Corrected software arrived one day later", AMBER, 28)), ("the warning contained", label("Warning without a number for the operating time", DIM, 27))), gap=0.42)

    def p_float_7(self, t):
        assert round(2 ** 32 / 1000 / 86400, 1) == 49.7
        tab = self._table(["Counter, 1 ms", "Overflow"], [["32 bits", "after 50 days"], ["64 bits", "never in a mission"]], align="ll", size=30, dy=1.05, width=11.4, colors={0: AMBER, 1: OKAY}, at=(-5.7, .7))
        self.show([callout("Count the cycles, convert differences only", OKAY, 28, head="Clock with an integer")(11.4).move_to([0, 1.8, 0])])
        t.at("A counter with sixty-four", tab.head, tab.r[1])
        t.at("A counter with thirty-two", tab.r[0])

    def p_float_8(self, t):
        self.steps(t, (("", callout("Type double for all real numbers", CYAN, 28, head="Contract of this module")), ("If the target processor", callout("Change of the algorithm", ERR, 28, head="Change to float")), ("The tolerances, the filter", callout("Tolerances, small increments, accumulated quantities", AMBER, 28, head="Examine again"))), gap=0.7)

    def p_float_9(self, t):
        self.steps(t, (("", callout("Relative accuracy, each operation rounds", CYAN, 28)), ("Accumulated quantities are", callout("Large sum + small increment: absorption", ERR, 28)), ("Use integers for", callout("Integers for the time", OKAY, 28)), ("Test a program for", callout("Test as long as the longest operation", AMBER, 28))), self.KEY, 0.45)

    # -- 7 back to back -------------------------------------------------------------------------------------------------------
    def p_btb_1(self, t):
        i = node("Inputs", 2.8, 1.1, DIM, at=(-5.1, .6, 0), size=25)
        a, b = node("Design model", 3.4, 1.1, CYAN, at=(-1.0, 1.55, 0), size=25), node("C code", 3.4, 1.1, AMBER, at=(-1.0, -.35, 0), size=25)
        c = node("Difference", 3.4, 1.1, OKAY, sub="every step", at=(4.0, .6, 0), size=25)
        self.show([i])
        t.at("the same inputs to", a, b, link(i, a), link(i, b))
        t.at("compares the outputs", c, link(a, c), link(b, c))
        t.at("The C code is", callout("C code compiled as a library, loaded by the test program", AMBER, 28)(12.8).move_to([0, -2.2, 0]))

    def p_btb_2(self, t):
        self.steps(t, (("", label("Reasons for differences in the last digits", CYAN, 28, weight="BOLD")), ("The order of the", bullet("Order of the operations, compiler", size=28)), ("mathematical libraries give", bullet("Mathematical libraries", size=28)), ("The test therefore needs", callout("Model and code: tolerance", AMBER, 28)), ("For the same program", callout("Same program, same computer: every bit", OKAY, 28))), gap=0.42)

    def p_btb_3(self, t):
        self.steps(t, (("", callout("Accumulated rounding errors", CYAN, 28, head="Lower limit of the tolerance")), ("smaller than the effect", callout("Effect of any real error", ERR, 28, head="Upper limit of the tolerance")), ("Our limiter works", callout("Limiter, double, 2000 steps: difference 0", OKAY, 28))), gap=0.7)

    def p_btb_4(self, t):
        tab = self._table(["Tolerance", "Error of the float version, 5 · 10⁻⁹ N m"], [["10⁻¹² N m", "found"], ["10⁻⁶ N m", "not found"]], align="ll", size=29, dy=1.05, width=12.8, colors={0: OKAY, 1: ERR}, at=(-6.4, 2.1))
        self.show([tab.head])
        t.at("With a tolerance of ten to the minus twelve", tab.r[0])
        t.at("With a tolerance of ten to the minus six", tab.r[1])
        t.at("Never choose the tolerance", callout("Choose the tolerance before the test", AMBER, 28)(12.8).move_to([0, -1.8, 0]))

    def p_btb_5(self, t):
        self.steps(t, (("", label("Four groups of inputs", CYAN, 28, weight="BOLD")), ("Normal signals", bullet("Normal signals", size=28)), ("signals that reach", bullet("Signals that reach the limits", size=28)), ("invalid values", bullet("Invalid values", size=28)), ("several instances at", bullet("Several instances at the same time", size=28)), ("For functions with pointers", callout("Same array for input and output", AMBER, 28, head="Functions with pointers"))), gap=0.36)

    ERRORS = (("float variable", "found", "found", "found", "found"), ("Wrong sign, lower limit", "–", "found", "–", "–"), ("No input check", "–", "–", "found", "–"), ("Static variable", "–", "–", "–", "found"))

    def _errors(self):
        return self._table(["Inserted error", "Normal", "Limits", "Invalid", "Two instances"], [list(r) for r in self.ERRORS], align="lcccc", size=28, dy=.85, width=12.8, colors={}, at=(-6.4, 2.15))

    def p_btb_6(self, t):
        self.steps(t, (("", label("Inserted errors", ERR, 28, weight="BOLD")), ("a variable with the type", bullet("Variable with the type float", size=28)), ("a wrong sign at", bullet("Wrong sign at the lower limit", size=28)), ("a missing check of", bullet("No check of the inputs", size=28)), ("a static variable instead", bullet("Static variable instead of the state", size=28)), ("Each version compiles", callout("No warning from the compiler", AMBER, 28))), gap=0.42)

    def p_btb_7(self, t):
        tab = self._errors()
        self.show([tab.head])
        t.at("The normal signals find", tab.r[0])
        t.at("The wrong sign appears", tab.r[1])
        t.at("the missing check only", tab.r[2])
        t.at("the static variable only", tab.r[3])
        t.at("A test with a million", callout("Normal inputs accept three of the four errors", ERR, 28)(12.8).move_to([0, -2.55, 0]))

    def p_btb_8(self, t):
        self.steps(t, (("", label("Checks without the model", CYAN, 28, weight="BOLD")), ("The first is", callout("Two runs agree in every bit", CYAN, 28, head="Repeatability")), ("The second is", callout("No writable global data, no forbidden calls", AMBER, 28, head="Inspection of the compiled file"))), gap=0.7)

    def p_btb_9(self, t):
        self.steps(t, (("", callout("Error in the model → same error in the code", ERR, 28, head="Limit of the method")), ("The back-to-back test shows", callout("Equivalence, not correctness", AMBER, 28, head="Statement of the test")), ("The correctness of", callout("Shown separately, lectures 1 and 2", OKAY, 28, head="Correctness of the model"))), gap=0.7)

    def p_btb_10(self, t):
        self.steps(t, (("", callout("Step by step, tolerance justified before the test", CYAN, 28)), ("Use normal, saturated", callout("Normal, saturated, invalid inputs; several instances", AMBER, 28)), ("Verify the test", callout("Verify the test with inserted errors", ERR, 28)), ("The result is", callout("Statement about equivalence", OKAY, 28))), self.KEY, 0.45)

    # -- 8 build --------------------------------------------------------------------------------------------------------------
    def p_build_1(self, t):
        self.steps(t, (("", callout("The first test tool", CYAN, 28, head="Compiler")), ("All warnings should", bullet("All warnings on from the first day, none left", size=28)), ("If a warning seems", bullet("Warning seems wrong: write the code more clearly", size=28)), ("a static analysis tool", callout("Every day", AMBER, 28, head="Static analysis"))), gap=0.6)

    def p_build_2(self, t):
        self.steps(t, (("", callout("Part of the program", CYAN, 28, head="Compiler options")), ("An optimisation may change", callout("Order of operations, and the result", ERR, 28, head="Optimisation")), ("The tested options must", callout("Tested options = options of the flight version", OKAY, 28))), gap=0.7)

    def p_build_3(self, t):
        self.steps(t, (("", callout("-ffast-math", AMBER, 28, head="Option of the compiler GCC")), ("It permits the compiler", callout("No value is infinite or NaN", CYAN, 28, head="Assumption")), ("The compiler can then", callout("Checks can be removed", ERR, 28, head="Consequence"))), gap=0.7)

    def p_build_4(self, t):
        tab = self._table(["Options", "isfinite(NaN)"], [["-O2", "false"], ["-O2 -ffast-math", "true"]], align="ll", size=31, dy=1.05, width=11.4, colors={0: OKAY, 1: ERR}, at=(-5.7, 2.1))
        self.show([tab.head])
        t.at("With the normal optimisation", tab.r[0])
        t.at("With fast math, the", tab.r[1])
        t.at("The source code is", callout("Same source code, no warning, no protection", ERR, 28)(11.4).move_to([0, -1.8, 0]))

    def p_build_5(self, t):
        self.steps(t, (("", callout("Unit tests kept permanently (LADEE)", CYAN, 28, head="Regression suite")), ("After every change", bullet("All tests after every change, automatically", size=28)), ("An error that has", bullet("One test for each corrected error", size=28))), gap=0.7)

    def p_build_6(self, t):
        tab = self._table(["Level", "Hardware", "Shows"], [["Software in the loop", "workstation", "algorithms"], ["Processor in the loop", "similar processor", "timing, delays"], ["Hardware in the loop", "engineering models", "integrated behaviour"]], align="lll", size=28, dy=1.05, width=12.8, colors={0: DIM, 1: CYAN, 2: AMBER}, at=(-6.4, 2.0))
        self.show([tab.head, tab.r[0]])
        t.at("In processor-in-the-loop", tab.r[1])
        t.at("Hardware-in-the-loop tests", tab.r[2])

    def p_build_7(self, t):
        self.steps(t, (("", callout("Same inputs and reference values on all levels", CYAN, 28)), ("If a function passes", callout("Passes on the workstation, fails on the target", ERR, 28, head="Observation")), ("the cause must be", callout("Compiler, processor or libraries", AMBER, 28, head="Cause"))), gap=0.7)

    def p_build_8(self, t):
        self.steps(t, (("", callout("No warnings, options of the flight version", CYAN, 28)), ("Avoid options that", callout("No options that change the arithmetic", ERR, 28)), ("Keep all tests", callout("Regression suite", AMBER, 28)), ("repeat them on", callout("Same reference values on the target", OKAY, 28))), self.KEY, 0.45)

    # -- summary --------------------------------------------------------------------------------------------------------------
    def p_recap_1(self, t):
        self.steps(t, (("", callout("Bounded memory and execution time, defined reaction", CYAN, 28, head="Flight code")), ("Arrays of fixed size", callout("Fixed arrays, bounded loops, no recursion", AMBER, 28, head="Rules")), ("The state belongs", callout("State of the caller, status checked", OKAY, 28, head="Interface"))), gap=0.7)

    def p_recap_2(self, t):
        self.steps(t, (("", callout("Invalid numbers stopped before the state", ERR, 28)), ("the integral part must", callout("No growth of the integral in saturation", AMBER, 28)), ("Real numbers have", callout("Time counted with integers", CYAN, 28)), ("The back-to-back test", callout("Back-to-back test: strength from the inputs", OKAY, 28))), gap=0.42)

    def p_recap_3(self, t):
        self.steps(t, (("", label("Your work", CYAN, 28, weight="BOLD")), ("you implement the functions", bullet("Functions of the header file in C", size=28)), ("You derive the approximation", bullet("Approximation for the normalisation", size=28)), ("the transfer function", bullet("Transfer function of the integral part", size=28)), ("write your own test", callout("Own test vectors for all four groups", AMBER, 28, head="Before the automatic check"))), gap=0.42)

    def p_recap_4(self, t):
        self.steps(t, (("", callout("Verification and validation", CYAN, 28, head="Next lecture")), ("It connects requirements", bullet("Requirements and tests", size=28)), ("how many simulation runs", bullet("Number of simulation runs for a statement", size=28)), ("about the probability", bullet("Probability of success", size=28))), gap=0.55)
