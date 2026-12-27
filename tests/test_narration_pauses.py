"""The pauses of the narration: whole words, no clicks, no hiss."""
import sys

import numpy as np

from adcs_academy.paths import repo_root

sys.path.insert(0, str(repo_root() / "lectures" / "pipeline"))
import denoise  # noqa: E402
import pauses  # noqa: E402

SR = pauses.SR


def reading(*parts):
    """Sound from (seconds, dBFS) parts, and the start time of every part."""
    rng = np.random.default_rng(0)
    a = [(rng.standard_normal(int(s * SR)) * 10 ** (db / 20)).astype(np.float32) for s, db in parts]
    return np.concatenate(a), np.cumsum([0.0] + [s for s, _ in parts])


def test_a_click_at_the_edge_of_a_reading_is_no_sound():
    a, t = reading((.1, -75), (.015, -38), (.15, -75), (.5, -20), (.05, -50), (.3, -75), (.01, -38), (.1, -75))
    start, end = pauses.edges(a, [(t[3], t[4] + .04)])
    assert abs(start - t[3]) < .03 and t[5] - .02 < end < t[5] + .03            # with its soft end


def test_the_sounds_around_a_closed_mouth_stay():
    # "stop ... it": hiss, closure, vowel, closure, release
    a, t = reading((.2, -75), (.09, -38), (.05, -65), (.4, -18), (.07, -65), (.04, -40), (.4, -75))
    start, end = pauses.edges(a, [(t[3], t[4])])                                 # the ear named only the vowel
    assert abs(start - t[1]) < .03 and abs(end - t[6]) < .03


def test_a_word_that_the_ear_did_not_name_stays():
    a, t = reading((.2, -75), (.05, -28), (.12, -75), (.4, -18), (.2, -75), (.3, -20), (.3, -75))
    start, end = pauses.edges(a, [(t[3], t[4])])
    assert abs(start - t[1]) < .03 and abs(end - t[6]) < .03


def test_the_pause_inside_a_reading_stays_as_it_is():
    a, t = reading((.05, -75), (.5, -20), (.6, -75), (.5, -20), (.05, -75))
    m = int(.9 * SR)                                                              # any place in the pause
    x, y = (a[:m], t[1], t[2]), (a[m:], t[3] - .9, t[4] - .9)
    out, moved = pauses.join([x, y], [(True, .6)])
    same = a[int((t[1] - pauses.FADE_IN) * SR):][:len(out)]
    d = np.abs(out[int(.03 * SR):int(1.5 * SR)] - same[int(.03 * SR):int(1.5 * SR)])
    assert d.max() < 1e-3 and abs((moved[1] + y[1]) - (moved[0] + x[2]) - .6) < 1e-3
    for gap in (.3, .9):                                                          # shorter, longer
        out, moved = pauses.join([x, y], [(True, gap)])
        assert abs((moved[1] + y[1]) - (moved[0] + x[2]) - gap) < 2e-3
        assert abs(len(out) / SR - (1.0 + gap + pauses.FADE_IN + .05)) < .05


def test_sentences_of_two_readings_get_a_clean_pause():
    a, t = reading((.1, -75), (.01, -35), (.1, -75), (.5, -20), (.1, -75), (.01, -35), (.1, -75))
    part = (a, t[3], t[4])
    out, moved = pauses.join([part, part], [(False, .65)])
    assert abs((moved[1] - moved[0]) - (.5 + .65)) < 2e-3
    quiet = pauses.levels(out)[int((moved[0] + t[4] + .02) * 200):int((moved[1] + t[3] - .02) * 200)]
    assert quiet.max() < -60


def test_the_noise_removal_changes_nothing_by_itself():
    """With a network that wants no change, the sound comes back as it was, at the same time."""
    class Net:
        def run(self, _, x):
            n = x["feat_erb"].shape[2]
            taps = np.zeros((1, 5, n, denoise.LOW, 2), np.float32)
            taps[0, 2, ..., 0] = 1                                                # the frame itself
            return np.ones((1, 1, n, denoise.BANDS), np.float32), taps
    d = denoise.Denoiser.__new__(denoise.Denoiser)
    band = np.arange(denoise.BINS) * denoise.BANDS // denoise.BINS
    d.to_bins = np.eye(denoise.BANDS)[:, band]
    d.to_bands = d.to_bins.T / d.to_bins.sum(1)
    n = np.arange(denoise.FFT) + .5
    d.net, d.window = Net(), np.sin(np.pi / 2 * np.sin(np.pi * n / denoise.FFT) ** 2)
    a = .1 * np.sin(np.arange(30011) * .2).astype(np.float32)
    b = d(a)
    assert len(b) == len(a) and np.abs(a - b)[200:-200].max() < 1e-3


def _tone(seconds: float, level: float) -> np.ndarray:
    t = np.arange(int(seconds * SR)) / SR
    return (10 ** (level / 20) * 1.414 * np.sin(2 * np.pi * 400 * t)).astype(np.float32)


def _level(a: np.ndarray) -> float:
    return 10 * np.log10((a ** 2).mean() + 1e-12)


def test_the_click_at_the_start_of_a_reading_goes_and_the_word_stays():
    word = pauses.fade(_tone(0.4, -20), 0.01, 0.01)
    a = np.concatenate([_tone(0.012, -18), np.zeros(int(0.03 * SR), np.float32), word])
    out = pauses.unclick(a)
    assert not out[:int(0.012 * SR)].any()
    np.testing.assert_array_equal(out[-len(word):], word)


def test_a_short_first_word_after_the_click_stays():
    """"It has": click, a very short "it", closed mouth, "has"."""
    it = pauses.fade(_tone(0.02, -30), 0.004, 0.004)
    a = np.concatenate([_tone(0.012, -18), np.zeros(int(0.02 * SR), np.float32), it, np.zeros(int(0.03 * SR), np.float32), _tone(0.3, -20)])
    out = pauses.unclick(a)
    p = int(0.012 * SR) + int(0.02 * SR)
    assert not out[:int(0.012 * SR)].any() and _level(out[p:p + len(it)]) > _level(it) - 1


def test_a_reading_with_a_silent_start_is_not_changed():
    a = np.concatenate([np.zeros(int(0.1 * SR), np.float32), _tone(0.3, -20)])
    np.testing.assert_array_equal(pauses.unclick(a), a)


def _tick_then_word(gap: float = 0.03) -> np.ndarray:
    quiet = np.zeros(int(0.2 * SR), np.float32)
    return np.concatenate([quiet, _tone(0.01, -25), np.zeros(int(gap * SR), np.float32), _tone(0.4, -20), quiet])


def test_a_tick_before_a_vowel_goes_but_a_burst_stays():
    a = _tick_then_word()
    tick = slice(int(0.2 * SR), int(0.21 * SR))
    assert _level(pauses.soften(a, [(0.2, False), (0.6, False)])[tick]) < _level(a[tick]) - 20
    np.testing.assert_array_equal(pauses.soften(a, [(0.2, True), (0.6, False)])[tick], a[tick])
    assert _level(pauses.soften(a, [(0.2, False), (0.6, False)])[int(0.25 * SR):int(0.6 * SR)]) > -21


def test_a_word_that_is_only_a_tick_stays_and_is_named():
    a = _tick_then_word(0.04)
    starts = [(0.2, False), (0.25, False)]
    assert pauses.ticks(a, starts) == ([], [0])
    np.testing.assert_array_equal(pauses.soften(a, starts)[:int(0.5 * SR)], a[:int(0.5 * SR)])


def test_faint_noises_in_a_pause_go():
    quiet = np.zeros(int(0.2 * SR), np.float32)
    a = np.concatenate([_tone(0.3, -20), quiet, _tone(0.03, -50), quiet, _tone(0.3, -20)])
    out = pauses.soften(a, [(0.0, False), (0.7, False)])
    assert _level(out[int(0.5 * SR):int(0.53 * SR)]) < -75
    assert _level(out[-int(0.3 * SR):]) > -21


def test_a_first_word_that_sounds_like_a_tick_is_a_problem():
    a = _tick_then_word(0.04)[int(0.2 * SR):]
    a[:int(0.01 * SR)] *= 1.5
    assert not pauses.weak_start(a, [(0.0, False), (0.05, False)])               # as loud as speech
    a[:int(0.01 * SR)] *= 0.3
    assert pauses.weak_start(a, [(0.0, False), (0.05, False)])
    assert not pauses.weak_start(a, [(0.0, True), (0.05, False)])                # "to": a burst belongs to it
