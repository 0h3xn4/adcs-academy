"""Drill numbers describe things that can exist, and print cleanly (textbook review 2026-12-29)."""

from __future__ import annotations

import re

import numpy as np
import pytest

from adcs_academy import content
from adcs_academy.stubs.m03_orbits import R_EARTH

SEEDS = range(25)

GENERATORS = [pytest.param(g, id=f"{m.id}.{g.__name__}")
              for m in content.MODULES.values() for c in m.concepts.values() for g in c.generators]


@pytest.fixture(scope="module")
def problems():
    cache: dict = {}

    def of(generator):
        if generator not in cache:
            cache[generator] = [generator(np.random.default_rng(s)) for s in SEEDS]
        return cache[generator]
    return of


@pytest.mark.parametrize("generator", GENERATORS)
def test_numbers_print_cleanly(generator, problems):
    """No "-0.00" and no "+ -3"."""
    for p in problems(generator):
        for text in (p.prompt, p.why):
            assert not re.search(r"(?<![\d.\w])-0(\.0+)?(?![\d.e])", text), text
            assert not re.search(r"\+ -\d", text), text
        assert np.all(p.atol + p.rtol * np.abs(np.atleast_1d(p.answer)) > 0), p.prompt


@pytest.mark.parametrize("generator", GENERATORS)
def test_principal_moments_belong_to_a_real_body(generator, problems):
    """The largest principal moment is at most the sum of the other two."""
    for p in problems(generator):
        for diag in re.findall(r"diag\(?\[([^\]]*)\]", p.prompt):
            values = sorted(float(x) for x in diag.split(","))
            if len(values) == 3 and re.search(r"\b[IJ]\w*\s*=\s*diag", p.prompt):
                assert values[0] + values[1] >= values[2] - 1e-9, p.prompt


def test_printed_orbits_do_not_hit_the_earth(problems):
    """Drills that print a semi-major axis (km) and an eccentricity: perigee above the surface."""
    seen = 0
    for param in GENERATORS:
        for p in problems(param.values[0]):
            a = re.search(r"\ba\s*=\s*([\d.]+)\s*km\b", p.prompt)
            e = re.search(r"\be\s*=\s*(0\.\d+)", p.prompt)
            if a and e:
                seen += 1
                assert float(a[1]) * (1 - float(e[1])) > R_EARTH / 1e3 + 100, p.prompt
    assert seen >= len(SEEDS)


def test_filter_bias_problem_stays_at_small_angles():
    """VAL-01: the reference answer is a small-angle formula. The real filter follows it within
    the tolerance of the problem only up to about 6 deg."""
    for s in range(400):
        p = content.m10.g_cf_bias(np.random.default_rng(s))
        assert p.answer <= 5.0 + 1e-9, p.prompt
