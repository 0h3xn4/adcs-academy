# Brief: write one lecture (standard of 28 December 2026)

This brief replaces the one of 25 December 2026. The lectures of that standard were long enough and had context, but
the owner found them **too childish**: comparisons with daily life, story titles, very short sentences, chatty remarks,
quiz questions, cartoon pictures with one large word. Do not go back to that style.

Reference lecture: `lectures/m01/L1_frames_and_dcms.*`. Read its script and look at its pictures before you write.

## The audience

- Engineers and software developers at a company that develops and builds satellites.
- Master's students and postgraduates of an aerospace programme.

They know linear algebra, calculus, basic dynamics and programming. They don't necessarily know spacecraft. They watch
to use the content at work: to design, to implement, to review or to test. So explain the subject fully, but don't
explain a dot product, and don't spell out arithmetic.

## What a lecture is

- **25 to 32 minutes**: 3,500 to 4,500 spoken words in 60 to 80 passages of 40 to 75 words, 6 to 9 sections.
- A viewer who knows the lectures before it can follow it from the first to the last sentence.
- The voice carries the content, and the picture is an engineering slide that is built up with it.

## The structure

1. **Introduction** (`open`, about 3 minutes), in this order: the topic in one sentence, where the problem occurs in a
   real system, what is at stake (with a number), what is assumed and what is not covered, the sections, the objectives
   (`key`). **Never open with an example, a scene or a question.** The passages before the sections and before the
   objectives end with `| pause`.
2. **Sections.** Definition and notation, derivation, worked example with realistic numbers, consequences for design,
   implementation or operation, limits and failure modes. Not every section needs all of them. The last passage
   states the result (`key`).
3. **Summary** (`recap | Summary`): the results, the work in the lesson, the next lecture.

What every lecture contains: at least one derivation, one numerical example that is computed in the lecture file, one plot
or table with units, one engineering consequence (budget, requirement, sizing, test, interface), and one failure mode with
the way to detect it.

## Titles

Lecture and section titles name the topic, as in a textbook or a paper: "Sigma points", "Cascaded control",
"Bias estimation". No questions, no metaphors, no jokes. The last section is always "Summary".

## The language

The script is spoken by a voice. Write as a senior engineer presents to colleagues: precise, neutral, complete.

- Sentences of 10 to 25 words, varied. Full sentences, no fragments, no exclamations.
- Technical terms are used with their proper names. Define a term once, in one sentence, when it first appears.
- **No comparisons with daily life** (spinning tops, bicycles, kitchen, traffic, sports, animals, children), no
  invented characters, no anecdotes. Compare with engineering systems, or not at all. Real missions with a source are welcome.
- No remarks to cheer the viewer up or to praise a result ("don't worry", "nice", "and there it is", "magic", "beautiful"), and no
  announcements without content ("let's see", "here comes").
- Questions only where an engineer would ask them in a review. None is required.
- "we" for the derivation, "you" for advice. Contractions are allowed and rare.
- No colons, semicolons, brackets, dashes or digits: numbers, units and symbols are words.
  Matrix names are single capitals ("A B N"), axes are "b one", vectors are "r in N".

## Sources (docs/sources-policy.md)

- Scientific correctness comes first. Every technical statement comes from a page you have opened for this lecture, with
  section, printed page and equation number in the script line. Read formulas from the page image, because the text layer drops
  minus signs.
- Books: M&C (Markley and Crassidis) for attitude, Vallado for orbits, and the open sources that the lesson cites. Paraphrase.
  Never copy text, figures or worked examples: own examples with own numbers.
- No source, no claim. Computed results need no citation: they are asserted in the lecture file.
- Conventions are those of the lesson. A difference between book and lesson is explained or reported.
- **Never show drill answers or derivation targets** (`adcs_academy/content/mNN.py`, spoiler file). Name the exercise instead.
- No commands of the course on the screen.

## The files

| file | content |
|---|---|
| `LN_<slug>.script.md` | the narration (format: `adcs_academy/lecture_script.py`) |
| `LN_<slug>.py` | the pictures: `class Lecture(ProLecture)`, one method `p_<section>_<n>(self, t)` per passage (`adcs_academy/lecture_pro.py`) |
| `LN_<slug>.sources.md` | claims table: passage, claim, source. Then the computed numbers |
| `LN_<slug>.verification.md` | what was checked, how, and the result |

A script that recomputes every number independently goes to `verification/mNN/` in the private repository
`gnclab-sources`, never into this one.

## The pictures

- A slide stays for one to four passages and grows with the narration: a figure on one side, formulas on the other
  (`split`, `ledger`), or a table, a plot (`Plot`: axes with names and units), a block diagram (`node`, `link`), program
  text (`code`). The viewer can compare what is new with what is there.
- Cues follow the voice: `t.at("words from the script", part)`. A part never appears before its sentence.
- Plots show computed data. Every number on the screen is computed in the file from the values that the voice says, and asserted.
- Quiet motion: parts fade in. Something moves only if the motion is the content.
- Captions name the thing ("Angle of incidence"), callouts state a consequence. Not whole sentences of the narration.
- Colours have one meaning (see `lecture_pro`): frame N grey, body axes red, green and blue, the quantity of interest amber,
  verified green, wrong red.
- Content area x −6.75 to 6.75, y −3.3 to 2.75. Text at least size 20, body text 25 or more, formulas at least 29.
- Nothing overlaps, touches or leaves the area.

## Steps

1. Read the lesson, the sources and the spoiler file. Write the script.
2. Check every cited page. Write the independent number check.
3. Draw the slides. `python lectures/pipeline/preview.py LECTURE.py OUT --only SECTION` shows a still of every passage and
   reports errors, layout findings and late cues. Preview the whole lecture once before the render.
4. `python -m pytest tests/test_lecture_scripts.py`
5. Narrate: `python lectures/pipeline/narrate.py SCRIPT.md`, then `lectures/pipeline/listen.py`, then
   `narrate.py --listened`. `MORE_WORDS` says how a term must sound. Reword a sentence that stays unclear;
   never use a trick spelling in the script.
6. Render, then `python -m adcs_academy.audio_audit` on the finished video.
7. Commit the four files. **Voice files and recordings never go into this repository.**
