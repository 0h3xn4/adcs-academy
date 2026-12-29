# h01.L8 Altitude control and landing: verification

Date: 2026-12-28. Video: `L8_altitude_and_landing.py` with `L8_altitude_and_landing.script.md` (version for engineers, 73 passages).

| check | how | result |
|---|---|---|
| sources | 52 of 73 passages cite a source. The script was written from the lab texts, the guides and the source texts themselves; the claims are listed in the claims table. How each source was read: [sources.md](sources.md), "Check". | 52 of 52 passages agree |
| numbers | `verification/h01/numbers_check.py` in the private `gnclab-sources` repository. It imports nothing from the video or from adcs_academy, and it repeats the simulations with another program. The numbers are also asserted in the scene file. | all checks passed; one sentence changed |
| pictures | Stills of the slides were looked at next to the text. | no open finding |
| labs | No code, no register values and no answers to the review questions. The guidance law, the gains and the filter equations aren't shown, because they are the learner's work. | none shown |

Limit of this check: the writer of the script also did this check. It was not done by a second person. No hardware was used. The second program showed that the first statement about the touchdown speeds in sil.5 was true only for one set of random numbers. The sentence now gives a range that holds more than 90 % of the landings.
