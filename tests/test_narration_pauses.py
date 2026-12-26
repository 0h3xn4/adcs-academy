"""The pauses of the narration: whole words, no clicks and no breath."""
import sys

import numpy as np

from gnclab.paths import repo_root

sys.path.insert(0, str(repo_root() / "lectures" / "pipeline"))
import pauses  # noqa: E402

SR = pauses.SR
RNG = np.random.default_rng(0)


def noise(seconds, db):
    return (RNG.standard_normal(int(seconds * SR)) * 10 ** (db / 20)).astype(np.float32)


def reading(*parts):
    """Sound from (seconds, dBFS) parts, and the start time of every part."""
    return np.concatenate([noise(*p) for p in parts]), np.cumsum([0.0] + [s for s, _ in parts])


def db(a, start, end):
    return 20 * np.log10(np.sqrt((a[int(start * SR):int(end * SR)] ** 2).mean()) + 1e-9)


def test_a_click_and_a_breath_go_and_the_word_stays():
    a, t = reading((.1, -75), (.015, -38), (.15, -75), (.5, -20), (.05, -50), (.3, -75), (.2, -49), (.2, -75), (.01, -38), (.1, -75))
    out, start, end = pauses.clean(a, [(t[3], t[4] + .04)])
    assert abs(start - t[3]) < .03 and 0 < end - t[4] < .12
    assert np.allclose(out[int(t[3] * SR):int(t[5] * SR)], a[int(t[3] * SR):int(t[5] * SR)])       # with its soft end
    assert not out[:int(t[2] * SR)].any() and not out[int(t[6] * SR):].any()


def test_the_sounds_around_a_closed_mouth_stay():
    # "stop ... it": hiss, closure, vowel, closure, release
    a, t = reading((.2, -75), (.09, -38), (.05, -65), (.4, -18), (.07, -65), (.04, -40), (.4, -75))
    out, start, end = pauses.clean(a, [(t[3], t[4])])          # the ear named only the vowel
    assert abs(start - t[1]) < .03 and end >= t[6] - .01
    assert db(out, t[1], t[2]) > -39 and db(out, t[5], t[6]) > -41


def test_a_breath_inside_a_sentence_goes():
    a, t = reading((.1, -75), (.4, -20), (.15, -75), (.15, -50), (.1, -75), (.4, -20), (.2, -75))
    out, _, _ = pauses.clean(a, [(t[1], t[2] + .04), (t[5], t[6] + .04)])
    assert db(out, t[3], t[4]) < -100
    assert abs(db(out, t[1], t[2]) + 20) < .5 and abs(db(out, t[5], t[6]) + 20) < .5
