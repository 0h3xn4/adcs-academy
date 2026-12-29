# h01.L4 IMU logging and Allan deviation: claims table

Script: `L4_allan_deviation.script.md` (75 passages, 47 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Static logs of 1 to 3 h; Allan deviation of the own gyro | labs, Module 4, "Why this lab" |
| open.2 | The Module 6 filter needs the white noise and the bias drift per axis | labs, Module 4, "Why this lab" |
| open.3 | Balloon-borne astronomical payload with an IMU-based attitude sensor; flights of 3–4 h; stationary data on an optical table; noise type from the slope of the Allan deviation | Nirmal et al. 2016, §§1 and 3.2, pp. 1–4 |
| open.6 | The acceptance list | labs, Module 4, "Acceptance criteria" |
| def.3 | The Allan variance goes back to David Allan's work on frequency standards (1966) | Malkin 2016, abstract and §1, pp. 1–2 |
| def.4 | Half the mean squared difference of consecutive cluster averages | labs, Module 4, "Background"; Malkin 2016, Eq. (6) |
| def.6 | A constant turn-on bias cancels | labs, Module 5, "Model" |
| def.8 | Definition as above | labs, Module 4, "Background"; Malkin 2016, Eq. (6) |
| proc.1 | Slope table | labs, Module 4, "Background" |
| proc.2 | White rate noise: N/√τ, slope −1/2 | labs, Module 4, "Background"; Wheeler et al. 2022, §II, pp. 3–4, Fig. 3 |
| proc.4 | Rate noise spectral density 0.0028 °/s/√Hz | ICM-42688-P datasheet, DS-000347, §3.1, Table 1 |
| proc.6 | Rate random walk: K√(τ/3), slope +1/2 | labs, Module 4, "Background"; Wheeler et al. 2022, §II, pp. 3–4, Fig. 3 |
| proc.7 | Flat minimum: bias instability, flicker (1/f) noise | labs, Module 4, "Background"; Hu et al. 2026, §3, p. 5, Eq. (16); Greenhall 1987, Table 2 |
| proc.11 | Slope table | labs, Module 4, "Background" |
| read.1 | N: line of slope exactly −1/2, read at 1 s | labs, Module 4, "Background" and task 7 |
| read.2 | K: line of slope +1/2, read at 3 s | labs, Module 4, "Background" and task 7 |
| read.3 | Left open: the learner has to explain it | labs, Module 4, "Background" and "Review" |
| read.5 | B = minimum / 0.664 | labs, Module 4, "Background"; Hu et al. 2026, §3, p. 5, Eq. (16) |
| read.6 | SI and datasheet units | labs, Module 4, "Rules" and "Background" |
| read.7 | Datasheet value for the conversion | ICM-42688-P datasheet, DS-000347, §3.1, Table 1 |
| read.10 | Summary | labs, Module 4, "Background" |
| val.1 | Own function, validated first on synthetic data | labs, Module 4, task 1 |
| val.2 | White noise and a random walk with known N and K; same length and rate as the real log | labs, Module 4, task 1 |
| val.3 | Slopes within ±0.05, parameters within 5 % | labs, Module 4, "Acceptance criteria" |
| val.5 | A library only as a cross-check | labs, Module 4, "Rules" |
| val.6 | Overlapping clusters; their benefit stays open because the learner has to explain it | labs, Module 4, "Background"; Wheeler et al. 2022, §II, Eq. (4) |
| val.8 | Summary | labs, Module 4, task 1 and "Acceptance criteria" |
| setup.1 | Heavy, still surface, away from fans, doors and foot traffic | labs, Module 4, task 2 |
| setup.2 | No battery for an unattended log; surface that doesn't burn | labs, Module 4, task 2 and "Safety" |
| setup.3 | Warm-up of at least 15 min | labs, Module 4, task 3 |
| setup.4 | Zero-rate offset against temperature about ±0.005 °/s per °C | ICM-42688-P datasheet, DS-000347, comparison table |
| setup.5 | Log the IMU temperature; on-chip temperature sensor | labs, Module 4, tasks 2 and 3; ICM-42688-P datasheet, DS-000347, §3.3.2, Table 4 |
| setup.6 | At least one log of 1 h, 3 h is better | labs, Module 4, task 4 |
| setup.8 | Lost samples at most 0.1 %, every gap listed, no silent interpolation | labs, Module 4, task 5 and "Acceptance criteria" |
| setup.10 | Summary | labs, Module 4, tasks 2 to 5 |
| art.1 | The paper lists cases in which a σ(τ) plot misleads | Greenhall 1987, §II.B, p. 203 |
| art.2 | A single spike in the rate mimics white noise, slope −1/2 | Greenhall 1987, §II.B, p. 203, item (iv); labs, Module 4, task 5 |
| art.4 | Look at the raw data (residuals) first | Greenhall 1987, §II.C, p. 203 |
| art.5 | A linear drift gives slope +1 | Greenhall 1987, §II.B, p. 203, item (ii); labs, Module 4, task 5 |
| art.7 | The on-chip low-pass filter shapes the curve at very short τ | labs, Module 4, "Acceptance criteria" |
| art.9 | Summary | labs, Module 4, task 5 and "Acceptance criteria" |
| conf.1 | Long τ, few clusters | labs, Module 4, task 6 |
| conf.2 | 1/√(2(n−1)), "naive", not for n < 4 | labs, Module 4, task 6; Greenhall 1987, §II.A, p. 202, Eq. (5) |
| conf.4 | Longest τ = one tenth of the record | labs, Module 4, task 6; Nirmal et al. 2016, §3.2, p. 4 |
| conf.6 | If the +1/2 slope isn't visible, give an upper bound | labs, Module 4, task 7 |
| conf.8 | Summary | labs, Module 4, tasks 6 and 7 |
| recap.4 | 5–8 h, mostly unattended | labs, Module 4 |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| proc.4 | 0.0028 / √100 = 0.00028 °/s | closed form |
| proc.10 | minimum 0.0003 °/s at about 4 min | simulation with N = 0.0028 °/s/√Hz and K = 2·10⁻⁵ °/s^(3/2); K is an example, not a value of the sensor |
| read.4 | (1000 s / 3 s)^0.05 = 1.34 | closed form |
| read.7, read.8 | 0.0028 · 60 = 0.168 °/√h; 0.0028 · √600 = 0.069° after 10 min | closed form |
| read.9 | 0.069° = 4.1 arcmin | closed form, white noise only |
| val.7 | 3 h × 1 kHz = 10.8 million samples | closed form |
| setup.4 | 0.005 °/s/K × 10 K = 0.05 °/s, more than 100 times the minimum of the example curve | closed form and the simulation above |
| art.3 | one spike in a quiet gyro: fitted slope −0.5 within 0.03 | simulation |
| art.8 | first-order low pass at 42 Hz on white noise: the curve is within 10 % of the line from 0.1 s on | simulation |
| conf.3 | n = 10: 23.6 %; n = 3: 50 % | closed form |
| conf.4 | 3 h / 10 = 18 min | closed form |
| conf.5 | 12 records of 3 h with the same N and K | simulation |
| proc.9 | minimum of N²/τ + K²τ/3 at √3 N/K = 242 s, 0.00025 °/s | closed form |
| setup.7 | ratio of the variances (τ/τ_min)² = 9; 3 · 4 min = 12 min; ten times 12 min = 2 h | closed form |
