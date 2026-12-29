# m10.L4 Verification and validation: claims table (v8)

Lecture: `L4_verification_validation.py`, script: `L4_verification_validation.script.md` (71 passages, 33 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Ariane 501 report** = J. L. Lions et al., *Ariane 5 Flight 501 Failure, Report by the Inquiry Board*, Paris, 19 July 1996 (sections, the copy has no page numbers).
**NASA SE Handbook** = *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, NTRS 20170001761.
**Hanson & Beard 2010** = J. M. Hanson, B. B. Beard, *Applying Monte Carlo Simulation to Launch Vehicle Design and Requirements Analysis*, NASA/TP-2010-216447.
**Thulin 2013** = M. Thulin, *The cost of using exact confidence intervals for a binomial proportion*, arXiv:1303.1288.
**O'Neill 2021** = B. O'Neill, *Mathematical properties and finite-population correction for the Wilson score interval*, arXiv:2109.12464.
**Gundy-Burlet 2013** = K. Gundy-Burlet, *Validation and Verification of LADEE Models and Software*, AIAA 2013, NTRS 20130011682.
Pages are printed page numbers.

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.3 | Software of the inertial reference system taken over from Ariane 4; Ariane 5 has much higher horizontal velocities; conversion of a 64-bit float to a 16-bit integer failed; failure at 36.7 s, launcher lost shortly afterwards. 4 June 1996. | Ariane 501 report, §§2.1–2.3 |
| terms.1 | Verification: the product was done right; evidence that every 'shall' statement is met. | NASA SE Handbook, §5.4, p. 116 |
| terms.2 | Validation: the right product was done; works as expected in its intended environment. | NASA SE Handbook, §5.4, p. 116 |
| terms.3 | For a simulation model: how well it solves the equations; how well it reflects reality. | Gundy-Burlet 2013, §III, p. 3 |
| terms.4 | The unit was qualified alone; the specification did not contain the trajectory data of Ariane 5 as a requirement. | Ariane 501 report, §§2.1–2.3 |
| terms.5 | The results depend heavily on correct uncertainties and a correct model. | Hanson & Beard 2010, §1.2, p. 5 |
| terms.6 | Repeats terms.1 and terms.2. | NASA SE Handbook, §5.4, p. 116 |
| req.1 | Tolerances (App. C.2, p. 236); one thought per statement (App. C.4, p. 237); under what conditions; criteria for the verification can be stated (p. 239). | NASA SE Handbook, App. C, pp. 236–239 |
| req.2 | List of unverifiable terms: easy, fast, safe, robust, quickly, easily, clearly, other 'ly' words. | NASA SE Handbook, App. C.4, p. 239 |
| req.7 | Repeats req.1 and req.2. | NASA SE Handbook, App. C, pp. 236–239 |
| meth.1 | Four methods: analysis (mathematical modelling), demonstration (without detailed data), inspection (visual examination), test (detailed data). | NASA SE Handbook, §5.3, p. 108 |
| meth.2 | Analysis includes modelling and simulation (p. 108). A Monte Carlo simulation (analysis) and real tests on a few key cases (p. 142). | NASA SE Handbook, §5.3, p. 108; §6.1, p. 142 |
| meth.4 | Bidirectional traceability between requirements and test plans and procedures. | NASA SE Handbook, §6.2.1.2.2, p. 152 |
| meth.6 | LADEE: a system of naming conventions; a manifest of all expected test artifacts was generated from it. The name 'wheel' is our example. | Gundy-Burlet 2013, §VI, p. 5 |
| disp.1 | Inputs and processes are never completely deterministic. The sentence about worst values only is a reason for the use of Monte Carlo simulation. | Hanson & Beard 2010, §1.2, p. 5 |
| disp.2 | Fig. 1: vary each uncertainty, end-to-end simulation, loop many times, statistics. | Hanson & Beard 2010, §1.1, p. 4, Fig. 1 |
| disp.3 | Distributions from the experts of the subsystem (§2.3.3 and §2.4); if they are not known, a uniform distribution is typically a conservative choice. | Hanson & Beard 2010, §2.4, p. 14 |
| disp.6 | The entire sequence can be regenerated if the seed is reused. | Hanson & Beard 2010, §4.5, p. 29 |
| disp.8 | Repeats terms.5 and disp.1. | Hanson & Beard 2010, §1.2, p. 5 |
| res.6 | Underestimated input variations usually lead to underestimated output variations. | Hanson & Beard 2010, §1.5, p. 8 |
| conf.2 | Lower end: the p at which k or more successes have the probability α/2, Eq. (1). | Thulin 2013, §2.1, p. 3 |
| conf.3 | Upper end: k or fewer successes have the probability α/2, Eq. (2). | Thulin 2013, §2.1, p. 3 |
| conf.5 | The exact interval covers the true value with at least 1 − α for all p; it is wider by construction. | Thulin 2013, abstract and §1, pp. 1–2 |
| conf.6 | The Wald interval has erratic coverage and is not recommended. Its zero width for p̂ = 1 is computed. | Thulin 2013, §2.3, p. 6 |
| conf.8 | The Wilson interval comes from a quadratic equation, with the standard deviation of the assumed p. | Thulin 2013, §2.3, p. 6; O'Neill 2021, §1 |
| size.1 | Consumer risk: the risk that a design that does not meet the requirement is accepted. | Hanson & Beard 2010, §1.6, p. 8 |
| size.4 | Table 2: numbers of runs for permitted failures; a typical practice is 2,000 samples. The numbers on screen are own calculations with the same method. | Hanson & Beard 2010, §4.1, p. 24, Table 2 |
| size.5 | It is not acceptable to keep increasing the number of runs, and to stop as soon as the required level is met. | Hanson & Beard 2010, §4.1, p. 25 |
| level.1 | PIL: flight-like processors, for integration, timing, communication, and the effect of the delay on the control. | Gundy-Burlet 2013, §V, pp. 4–5 |
| level.2 | HIL: flight avionics engineering units, highest fidelity, definitive answers on the integrated performance and resources. | Gundy-Burlet 2013, §V, p. 5 |
| level.5 | Closed-loop tests with simulated inertial units; recommendation R2: a test facility with as much real equipment as feasible, realistic input data, complete closed-loop tests before any mission. | Ariane 501 report, §2.3; §4, R2 |
| level.6 | In the end, the simulation should be validated with flight data. | Hanson & Beard 2010, §3, p. 19 |
| recap.1 | Repeats terms.1 and terms.2. | NASA SE Handbook, §5.4, p. 116 |

## Computed numbers

- Campaign (own example, not part of the exercise or the project): inertia 9, 11, 7 kg m², reaction wheels 50 mN m per axis, slew of 50° about the axis (1, 1, 1), rate limit 1.4 °/s, control step 0.25 s, sensor noise 0.002°. Controller with nominal values: 0.16 rad/s, damping 0.8. Uniform ranges: inertia ±15 %, torque ±10 %, alignment ±0.055°, disturbance ±0.1 mN m, each per axis. Requirement: error at most 0.15° from 70 s on.
- Nominal 0.066°. 400 runs: 389 successful (97.25 %), largest error 0.171°; groups of 50: 50, 50, 47, 48, 49, 46, 49, 50. Run 102 is the first failure (counted from 0). Each group of parameters alone: 400 of 400, largest errors 0.109°, 0.067°, 0.145°, 0.107°.
- Alignment ±0.02°: 400 of 400, 0.142°. All ranges halved: 400 of 400, 0.120°. Three times 20,000 runs: 97.4 to 97.6 %.
- 389 of 400, 95 %: exact 95.13 to 98.62 %. Coverage for 50 runs at p = 0.97: Wald 78 %, exact 98 %; exact at least 95.1 % for p from 0.8 to 0.99.
- Runs for 90 % confidence: 45/77, 230/388, 2302/3889. Extension of a campaign at p = 0.99: 9.9 %, 20.0 %, 28.3 %.
- NOT in the lecture: the number of runs as a formula (D7), the centre of the Wilson interval (D8), the parameters of the beta quantiles, the limit after a number of runs without a failure, the parameter that drives the error of the quadrotor (project), the answers to the questions of the section "Check yourself".

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L4_verification_validation.verification.md`.
