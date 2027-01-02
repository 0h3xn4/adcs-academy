# Lecture pipeline

The tools that make the videos. How they work together is in
[lectures/README.md](../README.md); the standard for a lecture is in the
[brief](LECTURE_BRIEF.md).

## In use

| File | What it is for |
| --- | --- |
| [LECTURE_BRIEF.md](LECTURE_BRIEF.md) | the standard: audience, structure, language, sources, pictures, steps |
| [WRITER_PROMPT.md](WRITER_PROMPT.md), [VERIFIER_PROMPT.md](VERIFIER_PROMPT.md), [ENV_NOTE.md](ENV_NOTE.md), `mkprompt.py` | the task texts for a writer and a verifier; `mkprompt.py writer 02 2` fills one in and adds the note about the container |
| `preview.py` | silent preview: a still of each passage, layout errors, late cues |
| `narrate.py`, `voice_model.py`, `narrator-models.sh`, `phones.py`, `denoise.py`, `pauses.py` | the narration pack: voice, sounds, hiss, pauses |
| `listen.py` | second listening: are the words of the script understood? |
| `recorder/` | the page on which the narrator records a voice sample |
| `add_video.py` | puts a finished video into `videos/` |
| `shipcheck.sh`, `safemerge.sh` | the checks before a push and before a merge |
| `source-tools/` | search in the private books (they are not in this repository) |
| `constraints-lectures.txt` | package versions of the renders; do not change them |

## Old

For lectures without a script file, and for the voice "Phonon" (before
25 December 2026). No present video uses them.

| File | What it was for |
| --- | --- |
| `setup_container.sh`, `constraints-phonon.txt`, `phonon-model.sha256`, `vcollect.py`, `clipchk.py`, `respell_test.py`, `renderslot.sh` | the tool set of the first lectures. Steps 1, 2 and 5 of `setup_container.sh` (LaTeX, Python, book search) are still useful |
| [CHILD_SESSION.md](CHILD_SESSION.md), [CONTINUE_NOTE.md](CONTINUE_NOTE.md) | how several sessions worked at the same time |
| [BATCH_STATUS.md](BATCH_STATUS.md), [status/](status), [HANDOFF-2026-12-08.md](HANDOFF-2026-12-08.md) | the log of the first 42 lectures (8 to 11 minutes each). All of them were replaced in December 2026 |
