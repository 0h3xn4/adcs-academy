# h01.L4 IMU logging and Allan deviation: verification

Date: 2026-12-28. Video: `L4_allan_deviation.py` with `L4_allan_deviation.script.md` (version for engineers, 75 passages).

| check | how | result |
|---|---|---|
| sources | 47 of 75 passages cite a source. The script was written from the lab texts, the guides and the source texts themselves; the claims are listed in the claims table. How each source was read: [sources.md](sources.md), "Check". | 47 of 47 passages agree |
| numbers | `verification/h01/numbers_check.py` in the private `gnclab-sources` repository. It imports nothing from the video or from adcs_academy, and it repeats the simulations with another program. The numbers are also asserted in the scene file. | all checks passed |
| pictures | Stills of the slides were looked at next to the text. | no open finding |
| labs | No code, no register values and no answers to the review questions. The curves of the Allan deviation are simulations with the noise density of the data sheet and an example value of the bias random walk. | none shown |

Limit of this check: the writer of the script also did this check. It was not done by a second person. No hardware was used.
