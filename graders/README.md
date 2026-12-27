# Graders

The automatic checks behind `adcs-academy check`.

**Spoiler warning.** These pytest files check your `workspace/` code. Some
checks compare against `scipy.spatial.transform`, which is an independent
reference. Reading the graders before you pass a lesson spoils the exercise.

Run them with `adcs-academy check m01.L1` (nicer output) or directly with
`python -m pytest graders/m01/test_l1_frames.py`.

`ADCS_ACADEMY_WS_M01=<python.module>` points the graders at another
implementation, for example a Basilisk-backed one.
