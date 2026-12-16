"""Tests for the agent-vs-SIR comparison (task 4.1)."""
import math

from v2.compare import (PLAIN, effective_beta, effective_gamma, mean_and_std,
                        run_many, with_values)
from v2.settings import build_settings


def test_mean_and_std():
    """Mean and standard deviation are computed per time step."""
    mean, std = mean_and_std([[1, 2], [3, 2]])
    assert mean == [2, 2] and std == [1, 0]


def test_effective_rates_are_positive_and_consistent():
    """The effective rates are positive, and zero beta gives zero."""
    settings = build_settings()
    assert effective_beta(settings) > 0
    assert math.isclose(effective_gamma(settings),
                        -math.log(1 - settings.GAMMA))
    assert effective_beta(with_values(settings, BETA=0.0)) == 0


def test_run_many_shapes_and_reproducible():
    """Each run has one value per step, and the same seed gives the same run."""
    settings = with_values(build_settings(overrides={"N": 60}), **PLAIN)
    curves, finals = run_many(settings, runs=3, steps=10)
    assert len(curves) == 3 and all(len(c) == 10 for c in curves)
    assert all(sum(f.values()) == 60 for f in finals)
    again, _ = run_many(settings, runs=3, steps=10)
    assert curves == again
