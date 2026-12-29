# h01.L5 Gyro noise model: verification

Date: 2026-12-28. Video: `L5_gyro_noise_model.py` with `L5_gyro_noise_model.script.md` (version for engineers, 70 passages).

| check | how | result |
|---|---|---|
| sources | 31 of 70 passages cite a source. The script was written from the lab texts, the guides and the source texts themselves; the claims are listed in the claims table. How each source was read: [sources.md](sources.md), "Check". | 31 of 31 passages agree |
| numbers | `verification/h01/numbers_check.py` in the private `gnclab-sources` repository. It imports nothing from the video or from adcs_academy, and it repeats the simulations with another program. The numbers are also asserted in the scene file. | all checks passed |
| pictures | Stills of the slides were looked at next to the text. | no open finding |
| labs | No code, no register values and no answers to the review questions. The closed form of the discrete process noise isn't shown, because the learner derives it in the lab. | none shown |

Limit of this check: the writer of the script also did this check. It was not done by a second person. No hardware was used.
