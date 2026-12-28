# h01.L5 The forger: claims table

Script: `L5_the_forger.script.md` (74 passages, 30 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.4 | A gyro error model from the learner's own logs | labs, Module 5, "Why this lab" |
| open.5 | No new hardware; the logs and the function of the Module 4 lab | labs, Module 5, "Safety" and "Data" |
| open.6 | Wrong values make the Module 6 filter overconfident or pessimistic | labs, Module 5, "Why this lab" |
| open.7 | The acceptance list | labs, Module 5, "Acceptance criteria" |
| why.5 | Effect of a process noise that is too small or too large | Chen et al. 2018, §II.B, p. 3 |
| bricks.2 | Measured rate = true rate + bias + white noise | M&C §4.7.1, p. 143, Eq. (4.31a) |
| bricks.3 | White noise η_v, independent from sample to sample | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32) |
| bricks.4 | Bias driven by white noise: random walk | M&C §4.7.1, p. 143, Eq. (4.31b) |
| bricks.6 | Optional third term for a flat minimum | labs, Module 5, "Model"; Hu et al. 2026, §3, pp. 5–6, Eqs. (16)–(17) |
| bricks.7 | First-order Gauss–Markov process | Hu et al. 2026, §3, pp. 5–6, Eqs. (17)–(20) |
| bricks.10 | Summary | labs, Module 5, "Model" |
| dice.6 | The two scaling rules are in the lab text; the video leaves the reason to the learner | labs, Module 5, task 5 |
| dice.7 | Most mistakes in this lab are unit mistakes | labs, Module 5, "Rules" |
| dice.9 | The strength per sample depends on N, K and Δt | labs, Module 5, "Rules" and task 5 |
| twenty.4 | 20 independent realisations | labs, Module 5, tasks 5 and 6 |
| twenty.6 | Median and 5–95 % envelope | labs, Module 5, task 6 |
| twenty.7 | Same code, same length and rate | labs, Module 5, task 6 |
| twenty.9 | Summary | labs, Module 5, tasks 5 and 6 |
| judge.6 | Left open: the learner relates short τ to the filter setting | labs, Module 5, task 4 |
| judge.8 | Inside the envelope, or the write-up names the cause | labs, Module 5, "Acceptance criteria" |
| judge.10 | Same criterion | labs, Module 5, "Acceptance criteria" |
| limits.5 | A constant turn-on bias cancels in the Allan variance | labs, Module 5, "Model" |
| limits.6 | Question of task 3 | labs, Module 5, task 3 |
| limits.7 | Comparison with the datasheet | labs, Module 5, task 3 |
| filter.2 | Single-axis model with angle and bias | M&C §6.3, pp. 263–264; labs, Module 5, task 7 |
| filter.5 | Q_d from the learner's own function at the filter rate | labs, Module 5, task 7 |
| filter.6 | Q_d by hand as well, relative error at most 1e-12 | labs, Module 5, task 7 and "Acceptance criteria" |
| filter.9 | Config file for Module 6 | labs, Module 5, task 7 |
| filter.10 | Summary | labs, Module 5, task 7 |
| recap.4 | 4–6 h | labs, Module 5 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| dice.4, dice.8 | √10 = 3.2; 0.0028 · √60 = 0.022° | closed form and simulation |
| twenty.5, judge.5 | 20 realisations with N = 0.0028 °/s/√Hz and K = 2·10⁻⁵ °/s^(3/2), 3 h: spread below 3 % at 1 s, more than a factor of 2 at 18 min; with N twice as large, about 90 % of the points are outside the band | simulation. K is an example, not a value of the sensor |
