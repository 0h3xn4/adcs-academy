# Roadmap

This page shows the plan of the whole course and the reasons for its order.
You do not need it to begin: `adcs-academy next` always tells you the next step.
The lessons themselves are in the [list of all lessons](../lessons/README.md),
and abbreviations are in the [glossary](glossary.md).

**Goal:** a job in flight dynamics or GNC, including launchers and landers.
**Pace:** 5–10 h per week. **Total:** about 8 months of modules plus some
reserve, so 6 to 12 months.

Each module has 3–5 lessons (a video, a 10-minute text, code that is checked,
derivations and drills), one portfolio project, interview questions, and an
offline exam.

"Drone track" is optional. "Reference check" is what you compare your own code
with in the checks and the project. The course itself was compared with many more
tools: see the [validation report](validation.md).

| # | Module | Weeks | Main skills | Drone track | Reference check |
| --- | --- | --- | --- | --- | --- |
| 1 | Attitude representations and kinematics | 3 | DCM, Euler, quaternions, propagation | – | SciPy, Basilisk |
| 2 | Rigid-body dynamics and numerics | 3 | Euler's equations, torque-free motion, stability, integrators, energy checks | Order parts (see `hardware/drone.md`) | Closed-form solution, conservation laws; Basilisk (optional) |
| 3 | Orbital mechanics I | 3 | Two-body problem, elements, Kepler's equation, frames and time | Bring-up: read the IMU at fixed rate | Numerical integration (SciPy), worked examples from Vallado |
| 4 | Orbital mechanics II | 3 | Perturbations (J2, drag), propagation, ground tracks | Log IMU data, Allan variance | SGP4 |
| 5 | Estimation I | 3 | Least squares, Kalman filter, observability, consistency tests (NEES/NIS) | Gyro bias and noise model from your logs | Monte Carlo consistency tests, batch least squares |
| 6 | Estimation II | 4 | EKF, MEKF, UKF, sensor models | **Your MEKF runs on the drone** (gyro + accel + mag) | Monte Carlo consistency tests, logged data |
| 7 | Control | 4 | Linearisation, PID, loop shaping, state space, LQR, cascaded attitude/rate loops | **Attitude hold on a test stand** | python-control |
| 8 | Flight dynamics | 4 | Orbit determination, Lambert, manoeuvre planning, Δv budgets, Monte Carlo | – | Nonlinear propagation, Monte Carlo |
| 9 | Guidance | 3 | Ascent (gravity turn, linear tangent steering), powered descent (polynomial and convex guidance) | **Guided altitude hold and landing** | CVXPY |
| 10 | 6-DOF integration and V&V | 4 | 6-DOF sim, SIL/HIL, requirements, test campaigns, Monte Carlo dispersions | **Autonomous take-off, hover, land with your own estimator and controller**, or your filter on NASA's cFS without a drone | C code against Python; simulation against flight logs |

**Total:** 34 weeks of modules. At 7 h/week that is about 8 months, plus
slack for the drone and interviews.

## Why this order

- Attitude first: estimation, control and guidance all use it.
- Orbital mechanics before estimation: orbit determination is the classic
  estimation problem, and Module 8 needs both.
- The drone enters at Module 6, when there is something worth running on
  it. Before that it only needs small bring-up tasks that fit in spare time.
- Guidance comes late because it combines dynamics, estimation and control.

## Changes from the old 27-week course

The old course (`archive/course-v1/`) targeted a reaction-wheel ADCS job at
20 h/week. Kept: the build-it-yourself principle, cross-validation against
independent tools, the portfolio goal, the M&C textbook. Changed:
- 5–10 h/week instead of 20; short units with a first win in under an hour.
- Active learning with instant grading instead of reading plus solo tasks.
- Launcher/lander GNC added; reaction wheel and magnetorquer topics shortened.
- A quadcopter replaces the reaction-wheel testbed as the hardware platform.
- C comes in Module 10 and in the drone track instead of standalone weeks.
