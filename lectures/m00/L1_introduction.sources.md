# m00.L1 Introduction to ADCS Academy: claims and sources

**M&C** = F. L. Markley and J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer, 2014. Printed page numbers.
**Hanson et al. 1995** = J. M. Hanson, M. W. Shrader, C. A. Cruzen, *Ascent Guidance Comparisons*, Journal of the Astronautical Sciences 43(3), 1995.
**Ariane 501 report** = J. L. Lions et al., *Ariane 5 Flight 501 Failure, Report by the Inquiry Board*, Paris, 19 July 1996 (sections, the copy has no page numbers).
**Vallado**, **FBS** (Åström and Murray), **NFBP** (Carpenter and D'Souza): named as main sources of the course, no claim is taken from them here.

| passage | claim | source |
|---|---|---|
| subject.1 | Attitude determination: determine the orientation of a spacecraft. Control: point the spacecraft in a desired direction. The three examples are general knowledge. | M&C Ch. 1, p. 1 |
| subject.2 | Guidance generates the profile that the vehicle is to follow. The chain navigation, guidance, control is general knowledge. | Hanson et al. 1995, p. 308 |
| purpose.1 | Software of the inertial reference system taken over from Ariane 4; Ariane 5 has much higher horizontal velocities; the conversion of a 64-bit float to a 16-bit integer failed; failure at 36.7 s, launcher lost shortly afterwards. 4 June 1996. | Ariane 501 report, §§2.1–2.3 |
| basis.1 | Authors, titles and years of the four main sources. | M&C; Vallado; FBS; NFBP |

## Statements about the course

| passage | statement | checked against |
|---|---|---|
| open.1, recap.1 | free, open source | README.md, LICENSE, videos/LICENSE.md |
| purpose.3 | audience, previous knowledge | README.md, "Who it is for" and "What you should know before" |
| content.1, content.2 | ten modules and their topics | lessons/README.md, `adcs_academy.content.MODULES` (asserted in the lecture file) |
| method.1 to method.3 | 42 lessons, steps of a lesson, project, exam, apps, textbook, drone project | README.md, docs/how-it-works.md, docs/getting-started.md |
| basis.2 | AI help, AI voice, for learning only | docs/disclaimer.md |
