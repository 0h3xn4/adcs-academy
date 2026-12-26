# h01.L4 Three quiet hours: claims table

Script: `L4_three_quiet_hours.script.md` (84 passages, 50 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Balloon-borne astronomical payloads as a cheaper way than satellites | Nirmal et al. 2016, §1, p. 1 |
| open.2 | MEMS attitude sensor for the pointing; the flights last 3–4 h | Nirmal et al. 2016, §1, p. 1 |
| open.4 | Static data and the Allan variance | Nirmal et al. 2016, §§3.2 and 3.4, pp. 3–5 |
| open.5 | 1–3 h static logs | labs, Module 4, "Why this lab" |
| open.6 | The filter needs the white noise and the bias drift per axis | labs, Module 4, "Why this lab" |
| open.7 | The acceptance list | labs, Module 4, "Acceptance criteria" |
| allan.1 | The Allan variance comes from David Allan's work on frequency standards (1966) | Malkin 2016, abstract and §1, pp. 1–2 |
| allan.3 | Averages of consecutive windows | labs, Module 4, "Background"; Malkin 2016, Eq. (6) |
| allan.4 | Half the mean squared difference of neighbours | labs, Module 4, "Background"; Malkin 2016, Eq. (6) |
| allan.8 | A constant turn-on bias cancels | labs, Module 5, "Model" |
| valley.3 | Rate noise density 0.0028 °/s/√Hz | ICM-42688-P datasheet, DS-000347, §3.1, Table 1 |
| valley.6 | Minimum, then the drift dominates | Wheeler et al. 2022, §II, pp. 3–4, Fig. 3 |
| valley.7 | Slope +1/2 for a rate random walk | Wheeler et al. 2022, §II, pp. 3–4, Fig. 3 |
| valley.8 | Flat minimum: bias instability | labs, Module 4, "Background"; Hu et al. 2026, §3, p. 5, Eq. (16) |
| valley.11 | Slope table | labs, Module 4, "Background" |
| read.1 | N: angle random walk | labs, Module 4, "Background" |
| read.2 | Line of slope exactly −1/2, read at 1 s | labs, Module 4, "Background" and task 7 |
| read.3 | Line of slope +1/2, read at 3 s | labs, Module 4, "Background" and task 7 |
| read.4 | Question of the review | labs, Module 4, "Review" |
| read.5 | Left open: the learner has to explain it | labs, Module 4, "Background" and "Review" |
| read.6 | The line is read, not the curve | labs, Module 4, "Background"; Hu et al. 2026, §3, p. 5, Eq. (16) |
| read.7 | B = minimum / 0.664 | labs, Module 4, "Background"; Hu et al. 2026, §3, p. 5, Eq. (16) |
| read.8 | Units: SI and datasheet units | labs, Module 4, "Rules" and "Background" |
| read.9 | The datasheet value for the conversion | ICM-42688-P datasheet, DS-000347, §3.1, Table 1 |
| read.11 | Summary | labs, Module 4, "Background" |
| first.1 | Own function, tested first | labs, Module 4, task 1 |
| first.3 | White noise and a random walk with known N and K | labs, Module 4, task 1 |
| first.5 | 5 % for N and K; same length and rate as the real log | labs, Module 4, "Acceptance criteria" |
| first.6 | A library only as a cross-check | labs, Module 4, "Rules" |
| first.7 | Overlapping clusters start at every sample | labs, Module 4, "Background"; Wheeler et al. 2022, §II, Eq. (4) |
| first.8 | Summary | labs, Module 4, task 1 |
| setup.1 | Still surface, away from fans, doors and foot traffic | labs, Module 4, task 2 |
| setup.2 | No battery for an unattended log; surface that does not burn | labs, Module 4, task 2 and "Safety" |
| setup.3 | Warm-up of at least 15 min | labs, Module 4, task 3 |
| setup.5 | Zero-rate offset against temperature about ±0.005 °/s per °C | ICM-42688-P datasheet, DS-000347, comparison table |
| setup.7 | Log the IMU temperature; on-chip temperature sensor | labs, Module 4, tasks 2 and 3; ICM-42688-P datasheet, DS-000347, §3.3.2, Table 4 |
| setup.8 | 3 h; lost samples are checked before the analysis | labs, Module 4, tasks 4 and 5 |
| setup.9 | Summary | labs, Module 4, tasks 2 to 5 |
| fool.1 | The paper on how a σ(τ) plot can mislead | Greenhall 1987, §II.B, p. 203 |
| fool.2 | A single jump | Greenhall 1987, §II.B, p. 203, item (iv) |
| fool.3 | It looks like white noise, slope −1/2 | Greenhall 1987, §II.B, p. 203, item (iv) |
| fool.5 | Look at the raw residuals first | Greenhall 1987, §II.C, p. 203 |
| fool.6 | A linear drift gives slope +1 | labs, Module 4, task 5; Greenhall 1987, §II.B, p. 203, item (ii) |
| fool.8 | The on-chip low-pass filter shapes the curve at very short τ | labs, Module 4, "Acceptance criteria" |
| sure.1 | Long τ, few clusters | labs, Module 4, task 6 |
| sure.4 | 1/√(2(n−1)), "naive", not for n < 4 | labs, Module 4, task 6; Greenhall 1987, §II.A, p. 202, Eq. (5) |
| sure.5 | Longest τ = one tenth of the log | labs, Module 4, task 6; Nirmal et al. 2016, §3.2, p. 4 |
| sure.6 | If the +1/2 slope is not visible, give an upper bound | labs, Module 4, task 7 |
| sure.7 | Summary | labs, Module 4, tasks 6 and 7 |
| recap.4 | 5–8 h, mostly unattended | labs, Module 4 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| valley.3 | 0.0028 / √100 = 0.00028 °/s | closed form and simulation |
| read.9 | 0.0028 · 60 = 0.168 °/√h | closed form |
| setup.5, setup.6 | 0.005 °/s/°C × 10 °C = 0.05 °/s, more than 100 times the minimum of the example curve (0.0003 °/s) | closed form; the curve uses K = 2·10⁻⁵ °/s^(3/2), an example |
| setup.8 | 3 h × 1 kHz = 10.8 million samples | closed form |
| sure.4 | n = 10: 23.6 %; n = 3: 50 % | closed form |
| sure.5 | 3 h / 10 = 18 min | closed form |
