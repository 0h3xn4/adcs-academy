# h01.L7 Attitude control on a test stand: verification

Date: 2026-12-28. Video: `L7_attitude_test_stand.py` with `L7_attitude_test_stand.script.md` (version for engineers, 73 passages).

| check | how | result |
|---|---|---|
| sources | 55 of 73 passages cite a source. The script was written from the lab texts, the guides and the source texts themselves; the claims are listed in the claims table. How each source was read: [sources.md](sources.md), "Check". | 55 of 55 passages agree |
| numbers | `verification/h01/numbers_check.py` in the private `gnclab-sources` repository. It imports nothing from the video or from adcs_academy, and it repeats the simulations with another program. The numbers are also asserted in the scene file. | all checks passed |
| pictures | Stills of the slides were looked at next to the text. | no open finding |
| labs | No code, no register values and no answers to the review questions. The rule for the damping of the rate loop with motor lag and the mixer matrix aren't shown, because they are the learner's work. | none shown |

Limit of this check: the writer of the script also did this check. It was not done by a second person. No hardware was used.
