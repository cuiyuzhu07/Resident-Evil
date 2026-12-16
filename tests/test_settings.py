"""Tests for V2 settings and command line."""
import json

import pytest

from v2.main import main
from v2.settings import build_settings, defaults


def test_defaults_are_valid():
    """Default settings pass the checks."""
    settings = build_settings()
    assert settings.N == defaults()["N"]


def test_overrides_win_over_json(tmp_path):
    """Command-line values beat the JSON file, which beats config.py."""
    path = tmp_path / "s.json"
    path.write_text(json.dumps({"N": 50, "BETA": 0.1}))
    settings = build_settings(str(path), {"N": 80, "BETA": None})
    assert settings.N == 80 and settings.BETA == 0.1


def test_unknown_key_rejected(tmp_path):
    """A misspelled setting name is an error, not silently ignored."""
    path = tmp_path / "s.json"
    path.write_text(json.dumps({"BTEA": 0.5}))
    with pytest.raises(ValueError):
        build_settings(str(path))


def test_invalid_values_rejected():
    """Impossible values are refused."""
    with pytest.raises(ValueError):
        build_settings(overrides={"I0": 0})
    with pytest.raises(ValueError):
        build_settings(overrides={"N": 10, "I0": 11})


def test_headless_run_and_bad_option():
    """A headless run succeeds; invalid settings return exit code 2."""
    assert main(["--no-plot", "--frames", "20", "--n", "60"]) == 0
    assert main(["--no-plot", "--i0", "0"]) == 2