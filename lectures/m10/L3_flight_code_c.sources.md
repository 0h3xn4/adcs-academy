# m10.L3 Flight code in C: claims table (v8)

Lecture: `L3_flight_code_c.py`, script: `L3_flight_code_c.script.md` (80 passages, 29 with a source).
v8 (December 2026) is a new lecture for engineers and master's students (see `lectures/pipeline/LECTURE_BRIEF.md`).

**Holzmann P10** = G. J. Holzmann, *The Power of Ten: Rules for Developing Safety Critical Code*, NASA/JPL Laboratory for Reliable Software (pages of the PDF).
**Bagnara et al. 2021** = R. Bagnara, A. Bagnara, P. M. Hill, *A Rationale-Based Classification of MISRA C Guidelines*, arXiv:2112.12823.
**Bagnara et al. 2021b** = R. Bagnara et al., *Correct Approximation of IEEE 754 Floating-Point Arithmetic for Program Verification*, arXiv:1903.06119.
**N1256** = ISO/IEC 9899:TC3, Committee Draft WG14/N1256, 2007.
**FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition v3.1.5, printed pages (chapter-page).
**Caparroz et al. 2026** = M. Caparroz et al., *Anti-Windup in PID Control: Review, Analysis, and New Tuning Directions*, arXiv:2606.01959.
**Benner & Liu 2026** = P. Benner, X. Liu, *Mixed-precision iterative refinement for low-rank Lyapunov equations*, arXiv:2510.02126v3.
**Gundy-Burlet 2013** = K. Gundy-Burlet, *Validation and Verification of LADEE Models and Software*, AIAA 2013, NTRS 20130011682.
**GAO/IMTEC-92-26** = U.S. General Accounting Office, *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia*, February 1992 (pages of the PDF).
**GCC manual** = Using the GNU Compiler Collection, section "Options That Control Optimization".

A passage without a row explains, recommends or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.2 | Safety-critical code at JPL is written in C: long history, extensive tool support, mature compilers, target of the majority of coding guidelines. | Holzmann P10, pp. 1–2 |
| code.2 | C code automatically generated from models in a graphical dynamics modeling package. | Gundy-Burlet 2013, p. 1 |
| code.3 | PIL with flight-like processors, HIL with engineering development units of the avionics; unit tests kept. | Gundy-Burlet 2013, §§V–VI, pp. 4–5 |
| rules.1 | Most guidelines have well over a hundred rules; a small, clear set that can be checked mechanically. | Holzmann P10, p. 1 |
| rules.2 | Rule 3: no dynamic memory allocation after initialization; unpredictable behaviour, class of errors. | Holzmann P10, p. 2, Rule 3 |
| rules.3 | Dir 4.12; fragmentation in long-running systems (weeks), varying allocation time. | Bagnara et al. 2021, pp. 7–8 |
| rules.4 | Rule 1: no direct or indirect recursion. Rule 3: without recursion an upper bound of the stack can be derived statically. | Holzmann P10, pp. 2–3, Rules 1 and 3 |
| rules.5 | Rule 2: fixed upper bound that a tool can prove; when it is exceeded, the function returns an error. | Holzmann P10, p. 2, Rule 2 |
| rules.6 | Rule 7: the caller checks the return value, the function checks its parameters; possibly the most frequently violated rule. | Holzmann P10, p. 4, Rule 7 |
| iface.6 | Rule 6: smallest possible scope; fewer statements where the value could have been assigned. | Holzmann P10, p. 4, Rule 6 |
| guard.2 | Comparisons with a NaN are unordered; the relational operators and == give false. | N1256 §7.12.14, p. 240 |
| guard.4 | isfinite is true for zero, subnormal and normal values, false for infinite and NaN. | N1256 §7.12.3.2, p. 216 |
| wind.1 | Actuator at its limit: the feedback loop is broken, the system runs in open loop. | FBS §11.4, p. 11-15 |
| wind.2 | The integral term builds up; the output remains saturated even when the error changes: integrator windup. | FBS §11.4, p. 11-15 |
| wind.4 | Conditional integration, also known as integrator clamping: switched off when a certain condition is met. | Caparroz et al. 2026, §3, p. 8 |
| wind.6 | Back-calculation with the tracking time constant T_t; conditional integration. | Caparroz et al. 2026, §3, pp. 7–8 |
| wind.7 | Large initial peak caused by the derivative of the reference; γ = 0 avoids it; name setpoint weighting. | FBS §11.5, p. 11-20 |
| wind.9 | Repeats wind.1 and wind.2. | FBS §11.4, p. 11-15 |
| float.1 | binary32: 24 bits, binary64: 53 bits of significand. Digits = bits · log₁₀2. | Benner & Liu 2026, Table 1.1, p. 3 |
| float.4 | Absorption (Definition 1): the result is equal to one of the operands. The numbers are computed. | Bagnara et al. 2021b, §1.3, p. 6 |
| float.5 | Integer count in tenths of a second, multiplied by 1/10 in 24 bits (chopped); table on p. 15: 0.3433 s after 100 h. | GAO/IMTEC-92-26, pp. 5–6, 15 |
| float.6 | 687 m after 100 h (p. 15); 25 February 1991, 28 soldiers (p. 1); modified software one day later, warning of 'very long run times' without a number (p. 9). | GAO/IMTEC-92-26, pp. 1, 9, 15 |
| btb.2 | Compilers may rearrange floating-point computations; mathematical libraries with few guarantees. | Bagnara et al. 2021b, §1, p. 2 |
| build.1 | Rule 10: all warnings, most pedantic setting, from the first day; rewrite confusing code; static analysis daily. | Holzmann P10, p. 5, Rule 10 |
| build.2 | Some compilers provide options to refrain from rearranging floating-point computations. | Bagnara et al. 2021b, §1, p. 2 |
| build.3 | -ffast-math sets -ffinite-math-only: the compiler may assume that arguments and results are not NaNs or ±Infs. | GCC manual, Optimize Options |
| build.5 | Unit tests permanently captured as a regression test suite. | Gundy-Burlet 2013, §VI, p. 5 |
| build.6 | PIL: integration, timing, communication, effect of the delay on control. HIL: engineering development units, integrated performance. | Gundy-Burlet 2013, §V, pp. 4–5 |
| recap.1 | Repeats Rules 1, 2, 3 and 7. | Holzmann P10, pp. 2–4 |

## Computed numbers

- Limiter (own example, not part of the exercise), 2000 steps, limit 1 mN m per step: difference of the double version 0; float version up to 4.7e-9 N m; one shared static memory with two channels 20.0 mN m; one NaN at step 500 makes 1500 outputs invalid. gcc 13.3 -Wall -Wextra -pedantic gives no warning for any version.
- Table of btb.7 from own runs with the tolerance 1e-12 N m.
- One pitch axis (J = 0.016 kg m², limit 80 mN m, step 3 rad/s, 4 ms): overshoot 45.7 % and settling (5 %) after 1.96 s; conditional integration 0.35 % and 0.57 s. Jump of 0.1 rad/s: 40 mN m proportional, 100 mN m derivative (derivative time 10 ms).
- Float clock, 4 ms: −26.06 s after 1 h, −785 s after 10 h, stops at 131072 s after 27.9 h.
- 1/10 cut after 23 binary places: 0.3433 s in 100 h. Counter of 32 bits with 1 ms: 49.7 days.
- isfinite(NaN): 0 with -O2, 1 with -O2 -ffast-math (gcc 13.3, no warning).
- NOT in the lecture: functions of the exercise, the polynomial for the normalisation (D5), the transfer function (D6), a general rule for the distance of two floats, why the state stays unchanged after invalid input, the answers to the questions of the section "Check yourself".

The lecture file asserts these numbers when it is loaded or drawn. An independent script checks them again, see
`L3_flight_code_c.verification.md`.
