# Validation report

Can you trust what this course teaches? This page shows how it was checked:
each formula, number, picture and check of the course was compared with
established programs and published values that other people made and that the
space industry, universities and agencies use.

**Result (January 2027):** 376 checks with more than 11,000 single comparisons
agree. No equation of the course was found to be wrong. The validation found
[seven small flaws](#what-the-validation-found); all of them are fixed.

This page names no answers. You can read it while you learn.

| | |
| --- | --- |
| [What was compared](#what-was-compared) | the overview |
| [The tools and their versions](#the-tools-and-their-versions) | who made them |
| [Teaching methods](#teaching-methods) | the published research behind them |
| [What is not validated](#what-is-not-validated) | the limits: please read them |
| [All results](validation-results.md) | each single check with its allowed difference |

## The method

1. **The other program never uses the formula of the course.** For a practice
   problem, the check reads the printed text as you do, and computes the answer
   with the other program.
2. **Many cases, not one.** Each problem type is checked with 6 to 400 sets of
   numbers.
3. **The allowed difference is set for each check.** For most quantities it is
   one part in a million. It is larger only where the text prints rounded
   numbers, or where the formula is an approximation by design.
4. **Agreement with two different kinds of tool where possible.** Many
   quantities are computed by one tool (for example NASA's SPICE) and also flown
   in a simulator (for example Basilisk).

## What was compared

| Part of the course | What was done | Result |
| --- | --- | --- |
| Practice problems | all 218 problem types | all agree |
| Derivations | the reference result of all 75, at random values | all agree |
| Figures and explorers | the curves and printed numbers of 39 figures | all agree |
| Constants, tables, SGP4 | against Orekit, SPICE, ERFA, the U.S. Standard Atmosphere and D. Vallado's published SGP4 test output | all agree |
| Worked examples | 241 numbers, step by step | all agree |
| Lesson texts | 48 calculated numbers in the texts | all agree |
| Lectures | 1607 numbers in the 42 lectures, calculated again with other methods; a sample with Orekit and SPICE | all agree |
| Checks for your code (graders), in both directions | see [below](#the-checks-for-your-code) | all 42 lessons pass |
| Exam | score, draw of the questions, chance to pass by guessing | as designed |
| Answers that you type | 23 ways to write a number, 1602 cases at the edge of the accepted error, 1151 decisions on formulas | all agree |
| Review dates | against the memory model FSRS and the Leitner rules | expected recall 94 % or more at each review |
| Phone app | the released app against a computer: 4320 problems, 75 derivations, 100 exams | the same |
| Drone labs | messages between the C code and the computer, against two other CRC programs and with GCC's memory checks | 904 cases agree |
| Use without a mouse or with a screen reader | both apps with axe-core, rules of WCAG 2.2 AA | no faults left |
| Sound and subtitles | 52 videos against EBU R 128 and WebVTT | see [videos](#videos) |

### The checks for your code

A grader can be wrong in two ways: it can reject good code, or accept bad code.
Both were tested.

- **Good code passes.** All functions that you write in the 42 lessons, 214 of
  them, were replaced by calls to established tools: Basilisk, SPICE, Orekit,
  MuJoCo, FilterPy, python-control, CasADi and others (nine of them by a second
  program, see [below](#what-is-not-validated)). The graders accepted
  them in all 42 lessons. So correct code passes, also when
  it was not written by the authors of the course.
- **Bad code fails.** Each of the 214 functions was then changed in two ways:
  the result 1 % too large, and the result with the wrong sign (428 faults). The
  graders noticed 416. The other 12 were looked at one by one. In eleven cases
  the change is allowed: q and −q are the same attitude, some tolerances are
  wider than 1 % on purpose, and one task leaves a common factor open. One was a gap in a grader. It is closed now
  (VAL-04 below).
- The reference functions inside the graders were compared with the tools too.

## The tools and their versions

| Tool | Made by | Version | Used for |
| --- | --- | --- | --- |
| [Basilisk](https://avslab.github.io/basilisk/) | AVS Laboratory, University of Colorado Boulder | 2.13.0 | attitude, spacecraft simulation |
| [SPICE](https://naif.jpl.nasa.gov/naif/) (with SpiceyPy 8.5.0) | NASA, Navigation and Ancillary Information Facility | N0067 | orbits, rotations, geometry |
| [Orekit](https://www.orekit.org/) | CS GROUP and contributors | 13.1.9 | orbits, perturbations, orbit determination |
| [ERFA](https://github.com/liberfa/erfa), [Astropy](https://www.astropy.org/) | IAU SOFA routines; the Astropy project | 2.0.1, 8.0.3 | time scales, Earth rotation, constants |
| [PROJ](https://proj.org/) (pyproj) | OSGeo | 3.8.0 | latitude, longitude, height |
| [sgp4](https://pypi.org/project/sgp4/) | B. Rhodes, from D. Vallado's code | 2.27 | two-line elements |
| [MuJoCo](https://mujoco.org/) | Google DeepMind | 4.2.0 | rigid bodies, drone dynamics |
| [SUNDIALS](https://computing.llnl.gov/projects/sundials) (scikit-sundae 1.2.0) | Lawrence Livermore National Laboratory | CVODE | differential equations |
| [python-control](https://python-control.org/), [SLICOT](https://www.slicot.org/) | the projects | 0.10.2, slycot 0.7.1 | control |
| [CasADi](https://web.casadi.org/) with IPOPT | KU Leuven; COIN-OR | 3.8.2 | derivatives, optimal control |
| [CVXPY](https://www.cvxpy.org/) with Clarabel, ECOS | the projects | 1.10.0 | convex optimisation |
| [FilterPy](https://filterpy.readthedocs.io/), [Stone Soup](https://stonesoup.readthedocs.io/) | R. Labbe; Dstl and partners | 2.0.0, 1.9.1 | estimation |
| [AllanTools](https://allantools.readthedocs.io/) | the project | 2024.6 | sensor noise |
| [lamberthub](https://github.com/jorgepiloto/lamberthub) | J. Martínez Garrido | 1.0.0 | Lambert's problem |
| [R](https://www.r-project.org/), [statsmodels](https://www.statsmodels.org/) | R Core Team; the project | 4.3.3, 0.15.0 | statistics |
| [SciPy](https://scipy.org/), [mpmath](https://mpmath.org/), [SymEngine](https://symengine.org/), uncertainties, numdifftools | the projects | 1.18.1, 1.3.0, 0.16.0, 3.3.0, 0.11.2 | numbers with many digits, formulas |
| [FSRS](https://github.com/open-spaced-repetition) | Open Spaced Repetition | 6.3.5 | memory model for review dates |
| [axe-core](https://github.com/dequelabs/axe-core) | Deque Systems | 4.14.1 | accessibility |

None of these organisations has checked or endorsed this course.

## Teaching methods

A computer program cannot prove that a teaching method works. Here the
comparison is with published studies, mostly with reviews of many experiments.
The numbers are effect sizes: 0.5 means that the average learner with the
method does better than about 69 % of the learners without it.

| In the course | What the research found |
| --- | --- |
| Reviews after 1, 3, 7, 16, 35 and 80 days | Practice with gaps is better than practice in one block: review of 317 experiments ([Cepeda 2006](https://pubmed.ncbi.nlm.nih.gov/16719566/)). The best gap grows with the time that you want to remember ([Cepeda 2008](https://pubmed.ncbi.nlm.nih.gov/19076480/)). Long gaps matter; it is not proven that *growing* gaps are better than equal ones ([Karpicke 2011](https://learninglab.psych.purdue.edu/downloads/2011/2011_Karpicke_Bauernschmidt_JEPLMC.pdf)). |
| Problems, recall and "Check yourself" instead of reading again | To recall is better than to read again: 0.50, from 61 studies ([Rowland 2014](https://pubmed.ncbi.nlm.nih.gov/25150680/)). Practice tests and spaced practice got the highest grade of ten methods ([Dunlosky 2013](https://www.pubmed.gov/26173288/)). |
| Reviews that mix the lessons | In a controlled study with 787 pupils, mixed mathematics practice gave 62 % right answers in a later test, and practice in blocks 38 % ([Rohrer 2020](https://ies.ed.gov/ncee/wwc/Study/88770)). |
| Worked examples before your own problems | 0.48 in mathematics, from 55 studies ([Barbieri 2023](https://link.springer.com/content/pdf/10.1007/s10648-023-09745-1.pdf)). |
| A question before the lesson | 0.54 for the topic of the question, but nothing (0.04) for the rest of the lesson ([St. Hilaire 2023](https://doi.org/10.3758/s13423-023-02353-8)). |
| To explain in your own words (derivations, interview questions) | 0.55, from 64 reports ([Bisra 2018](https://doi.org/10.1007/s10648-018-9434-x)). |
| A pass mark before the next module | 0.52 in tests, from 103 studies. Weaker learners gain most; in courses at your own pace more people stop early ([Kulik 1990](https://doi.org/10.3102/00346543060002265)). |
| To write and test your own code instead of only watching | 0.47 in science and engineering courses, from 158 studies ([Freeman 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4060654/)). |

Most of these studies were made with pupils and students, and many with simpler
material than spacecraft control. They support the methods. They do not
prove the effect of this course.

## Videos

- **Loudness**: all 52 videos are at −23.0 or −23.1 LUFS. The target of
  [EBU R 128](https://tech.ebu.ch/docs/r/r128v4_0.pdf) is −23.0. The highest
  peak should stay under −1 dBTP (measured ± 0.3 dB). One video (drone lab 2)
  has a peak of −0.5 dBFS.
- **Subtitles**: each of the 19,115 subtitles follows the one before, and none
  is longer than its video. They repeat the spoken words, so some are fast:
  15 % have more than the 20 characters per second that
  [Netflix](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-USA-Timed-Text-Style-Guide)
  allows, and their lines can be longer than its 42 characters. You can slow
  the video down in the player.

## What the validation found

| No. | Severity | What was wrong | Now |
| --- | --- | --- | --- |
| VAL-01 | low | M10, one filter problem: in 1 of 800 draws the angle was so large that the accepted answer was slightly outside the accepted error for an exact calculation. | Only small angles are drawn. |
| VAL-02 | low | M2 and M10 graders: some random test bodies had moments of inertia that no real body can have. | All test bodies can exist. |
| VAL-03 | low | M10 L4: the inertia was varied so much in the example that a few of the bodies were impossible. | The range is smaller, and the lesson says why. |
| VAL-04 | low | M1 L3: one grader accepted a quaternion whose length was not 1. | It checks the length. |
| VAL-05 | low | Desktop app: a screen reader could not read the width of the course list. | It reads the width. |
| VAL-06 | low | Phone app: with a keyboard you could not scroll wide formulas and tables. | Fixed; it comes with the next version of the phone app. |
| VAL-07 | low | Videos: 1476 of 19,115 subtitles overlapped the next one by less than 0.13 s. | No overlap. |

## What is not validated

- **The effect on learners.** No study was made with users of this course.
- **Real hardware.** The drone labs were not flown for this report, and the
  phone app was tested in an emulator and a browser engine, not on real phones.
  The accessibility check covers only what a program can test; no person with a
  screen reader took part.
- **Text that is not a number**: explanations, interview questions, key points
  and the statements in the exam. They were checked against the books and papers
  in the [list of sources](sources.md), by the makers of the course and not by
  an independent reviewer.
- **Parts without an established tool.** For these, a second program was written
  from the description: the drone's rate controller and attitude filter with
  their C code, the gyro model, the error estimate from two step sizes, one
  steering law (pitch), the dispersions and the trace matrix of the test
  campaign, and the rules of the review dates.
- **The atmosphere table.** The course uses the table from Vallado's book. It
  differs by up to 28 % from the U.S. Standard Atmosphere 1976. Both are
  averages; the real density at these heights changes by a factor of ten with
  the Sun.
- **Independence.** The comparison was made by the project itself, with the
  help of AI. The tools are independent, but the people who used them are not.
  That is why everything except the next point can be repeated.
- **Two parts that you cannot repeat.** The functions that call the tools in
  place of your code would be solutions of the exercises, so they are not
  published. The calculation of all 1607 lecture numbers is in the private
  working files of the videos.

Agreement with these tools means that the course calculates what it says. It
is no qualification for flight. The [disclaimer](disclaimer.md) applies.

## Repeat it yourself

Everything else is in the folder
[`validation/`](https://github.com/0h3xn4/adcs-academy/tree/main/validation).
**The scripts there contain answers**, so finish the course first. A check on
GitHub repeats the comparison each week and with each change of the course:
[latest runs](https://github.com/0h3xn4/adcs-academy/actions/workflows/validation.yml).

```bash
pip install -e ".[test]" -c constraints.txt
pip install -r validation/requirements.txt    # also needed: Java 17, R, gcc
python -m validation.run -j 4
```

Did you find a difference to another tool?
[Please tell us](https://github.com/0h3xn4/adcs-academy/issues/new/choose).
