"""Pauses of the narration: where the sound of a sentence begins and ends.

narrate.py takes the sentences of a passage from different readings. A sentence must keep the soft
end of its last sound and the soft start of its first one, but not the clicks that the voice model
leaves at both ends of a reading. So a sentence is cut where the reading itself is quiet, never at a
fixed level or time.
"""

from __future__ import annotations

import numpy as np

SR = 24000
HOP = SR // 200                   # 5 ms
QUIET = -58.0                     # dBFS: below this level a sound has ended (speech is at -21)
BURST = -46.0                     # "t" and "k" end, and "st" begins, with a closed mouth between two sounds: a louder
RELEASE, HISS = 4, 8              # sound next to it belongs to the word, if it lasts so many frames (a click is shorter)
CLEAR, SOUND = -36.0, 5           # only speech is louder than this for so many frames, no breath and no click
FADE_OUT, FADE_IN = 0.09, 0.02    # s
LOOK = 0.32                       # s; a sound begins or ends within this time from its middle


def levels(a: np.ndarray) -> np.ndarray:
    """Level in dBFS every 5 ms (window: 10 ms)."""
    n = len(a) // HOP
    e = (a[:n * HOP].reshape(n, HOP) ** 2).mean(1) if n else np.zeros(0)
    return 10 * np.log10((e + np.append(e[1:], e[-1:])) / 2 + 1e-12)


def _quiet_from(db: np.ndarray, i: int, stop: int, step: int, least: int) -> int | None:
    """The first of ``least`` quiet frames in a row, from frame i on in the direction of step."""
    n = 0
    while i != stop:
        n = n + 1 if db[i] < QUIET else 0
        if n == least:
            return i - step * (least - 1)
        i += step
    return None


def _burst(db: np.ndarray, least: int, level: float = BURST) -> tuple[int, int] | None:
    """First and last frame of the louder sounds that last at least ``least`` frames."""
    edge = np.diff(np.concatenate([[0], (db > level).astype(int), [0]]))
    runs = [(p, q - 1) for p, q in zip(np.flatnonzero(edge == 1), np.flatnonzero(edge == -1)) if q - p >= least]
    return (int(runs[0][0]), int(runs[-1][1])) if runs else None


def sound_end(db: np.ndarray, last: float, limit: float) -> float:
    """Where the sound that is heard at ``last`` (s) has faded away, at the latest at ``limit``."""
    i, top = int(last * 200), min(len(db), int(limit * 200))
    i = max(0, min(i, top - 1))
    loud = _burst(db[i:top], SOUND, CLEAR)                # a last word that the ear did not name
    if loud:
        i += loud[1]
    while True:
        far = min(top, i + int(LOOK * 200))
        e = _quiet_from(db, i, far, 1, 6)
        if e is None:                                    # it runs into a breath: the quietest place
            p = min(i + 8, far - 1)
            return (p + int(np.argmin(db[p:far]))) / 200 if far > p else far / 200
        burst = _burst(db[e:min(top, e + 28)], RELEASE)
        if burst is None:
            return e / 200
        i = e + burst[1]


def sound_start(db: np.ndarray, first: float, limit: float) -> float:
    """Where the sound that is heard at ``first`` (s) begins, at the earliest at ``limit``."""
    low = max(0, int(np.ceil(limit * 200)))
    i = max(low, min(int(first * 200), len(db) - 1))
    loud = _burst(db[low:i], SOUND, CLEAR)                # a first word that the ear did not name
    if loud:
        i = low + loud[0]
    near = max(low, i - int(LOOK * 200))
    while i > near and (s := _quiet_from(db, i, near - 1, -1, 5)) is not None:
        far = max(near, s - 24)
        burst = _burst(db[far:s], HISS)
        if burst is None:
            return (s + 1) / 200
        i = far + burst[0]
    p = max(near + 1, i - 6)
    return (near + int(np.argmin(db[near:p]))) / 200


def edges(a: np.ndarray, words: list[tuple[float, float]], before: float = 0.0, after: float | None = None) -> tuple[float, float]:
    """Start and end (s) of the sound of one sentence in the reading ``a``.

    words: when the words of the sentence are heard in the reading (narrate.word_times). The sentence
    before it ends at ``before``, the next one begins at ``after`` (s)."""
    db = levels(a)
    return (sound_start(db, words[0][0] + 0.04, before),
            sound_end(db, words[-1][1] - 0.08, len(a) / SR if after is None else after))


def fade(a: np.ndarray, first: float, last: float) -> np.ndarray:
    """The sound with a soft edge of ``first`` seconds at the start and ``last`` seconds at the end."""
    a = a.copy()
    p, q = min(int(first * SR), len(a)), min(int(last * SR), len(a))
    if p:
        a[:p] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(p, dtype=np.float32) / p)
    if q:
        a[-q:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(q, dtype=np.float32) / q)
    return a


def join(parts: list[tuple[np.ndarray, float, float]], gaps: list[tuple[bool, float]]) -> tuple[np.ndarray, list[float]]:
    """The sentences of a passage as one sound, and the time by which every part has moved.

    parts: (sound, start, end): a sentence with the pauses around it, and the edges() of its sound.
    gaps: (are both sentences from the same reading, seconds between their sounds). Inside a reading
    the pause stays as the narrator made it; only the quiet middle gets longer or shorter."""
    out, moved, t = [], [], 0.0
    for k, (a, start, end) in enumerate(parts):
        left = right = None                              # length of the pause that stays at each side
        if k and gaps[k - 1][0]:
            left = min(start, max(gaps[k - 1][1] / 2, gaps[k - 1][1] - (len(parts[k - 1][0]) / SR - parts[k - 1][2])))
        if k < len(gaps) and gaps[k][0]:
            right = min(len(a) / SR - end, max(gaps[k][1] / 2, gaps[k][1] - parts[k + 1][1]))
        p = max(0, int((start - (FADE_IN if left is None else left)) * SR))
        q = min(len(a), int((end + (FADE_OUT if right is None else right)) * SR))
        x = fade(a[p:q], FADE_IN if left is None else 0.005, FADE_OUT if right is None else 0.005)
        if k:                                            # what is missing of the pause is silent
            rest = gaps[k - 1][1] - (t - sounded) - (start - p / SR)
            out.append(np.zeros(max(0, int(rest * SR)), np.float32))
            t += len(out[-1]) / SR
        moved.append(t - p / SR)
        out.append(x)
        t += len(x) / SR
        sounded = moved[-1] + end
    return np.concatenate(out), moved
