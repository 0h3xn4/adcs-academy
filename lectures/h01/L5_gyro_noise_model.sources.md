# h01.L5 Gyro noise model: claims table

Script: `L5_gyro_noise_model.script.md` (70 passages, 31 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | A gyro error model from the learner's own logs, checked against the measured Allan deviation | labs, Module 5, "Why this lab" |
| open.2 | The Module 6 filter needs the same parameters | labs, Module 5, "Why this lab" |
| open.3 | No new hardware; the logs and the function of the Module 4 lab | labs, Module 5, "Safety" and "Data" |
| open.5 | The acceptance list | labs, Module 5, "Acceptance criteria" |
| why.4 | Effect of a process noise that is too small or too large | Chen et al. 2018, §II.B, p. 3 |
| mod.1 | Measured rate = true rate + bias + white noise | M&C §4.7.1, p. 143, Eq. (4.31a) |
| mod.2 | White noise with spectral density σ_v² (= N²) | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32) |
| mod.3 | Bias driven by white noise: random walk | M&C §4.7.1, p. 143, Eq. (4.31b) |
| mod.5 | Optional third term for a flat minimum | labs, Module 5, "Model"; Hu et al. 2026, §3, pp. 5–6, Eqs. (16)–(17) |
| mod.7 | First-order Gauss–Markov process as the approximation | Hu et al. 2026, §3, pp. 5–6, Eqs. (17)–(20) |
| mod.8 | ADIS16465-1: B = 3 °/h and correlation time 105.8 s for the X and Y gyro axes; tuning of S_B is necessary | Hu et al. 2026, §3, p. 6 |
| mod.10 | Summary | labs, Module 5, "Model" |
| disc.4 | The two scaling rules are in the lab text; the video states only their direction | labs, Module 5, task 5 |
| disc.5 | Left open: how N turns into the discrete noise is a review question | labs, Module 5, "Review" |
| disc.6 | Units rad/√s and rad/s^(3/2) | labs, Module 5, "Rules" and task 3 |
| disc.9 | The strength per sample depends on N, K and Δt | labs, Module 5, "Rules" and task 5 |
| mc.3 | 20 independent realisations, same length and rate as the log | labs, Module 5, tasks 5 and 6 |
| mc.5 | 5–95 % envelope | labs, Module 5, task 6 |
| mc.7 | Same code for the measurement and the simulation | labs, Module 5, task 6 |
| mc.8 | Summary | labs, Module 5, tasks 5 and 6 |
| diag.5 | Left open: the learner relates short τ to the filter setting | labs, Module 5, task 4 |
| diag.6 | Inside the envelope, or the write-up names the cause | labs, Module 5, "Acceptance criteria" |
| diag.9 | Same criterion | labs, Module 5, "Acceptance criteria" |
| lim.5 | A constant turn-on bias cancels in the Allan variance | labs, Module 5, "Model" |
| lim.6 | Comparison with the datasheet | labs, Module 5, task 3 |
| qd.1 | Single-axis model with angle and bias | M&C §6.3, pp. 263–264; labs, Module 5, task 7 |
| qd.4 | Q_d from the learner's own function at the filter rate | labs, Module 5, task 7 |
| qd.5 | Q_d by hand as well, relative error at most 1e-12 | labs, Module 5, task 7 and "Acceptance criteria" |
| qd.7 | Config file for Module 6 | labs, Module 5, task 7 |
| qd.8 | Summary | labs, Module 5, task 7 |
| recap.5 | 4–6 h | labs, Module 5 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| mod.4 | 2·10⁻⁵ · √3600 = 0.0012 °/s; × 3600 s = 4.3° | closed form with the example value of K |
| lim.3 | 0.005 · 90° = 0.45°; 0.0028 · √60 = 0.022° | closed form; the scale factor error is an example |
| disc.3 | √(1000 / 100) = 3.2 | closed form |
| disc.7 | 0.0028 · π/180 = 4.9·10⁻⁵ rad/√s | closed form, datasheet value of the ICM-42688-P (DS-000347, Table 1) |
| disc.8 | 0.0028 · √60 = 0.022° | closed form |
| mc.1 | realisations 10 and 11 of the 20: factor 2.5 at 18 min | simulation as below |
| mc.4, diag.3, diag.4 | 20 realisations with N = 0.0028 °/s/√Hz and K = 2·10⁻⁵ °/s^(3/2), 3 h: spread below 3 % at 1 s, more than a factor of 2 at 18 min; without K more than 2 times lower at 18 min; with N twice as large, about 90 % of the points are outside the envelope | simulation. K is an example, not a value of the sensor |
| mc.6 | (n − 1)/(n + 1) = 19/21 = 90.5 % | order statistics of independent values |
| lim.5 | initial zero-rate offset ±0.5 °/s | ICM-42688-P datasheet, DS-000347, Table 1 (cited in h01.L3) |
| why.5, why.6 | single-axis filter, angle measurement 0.01° (1σ) every second, N and K as above: reported and actual 1σ of the angle 0.0050° and 0.0050° (correct), 0.0026° and 0.0077° (N ten times too small); of the bias with K ten times too small 7.5·10⁻⁵ and 5.3·10⁻⁴ °/s | covariance analysis of the filter with the wrong gain, verification/h01 in the private sources repository |
| mod.6 | minimum at √3 N/K | closed form (derived in h01.L4) |
