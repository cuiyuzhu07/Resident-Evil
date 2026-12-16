"""Load the simulation settings and check them (new in V2).

Priority, lowest to highest: defaults in config.py, a JSON file,
command-line options. The result is a plain object with upper-case
attributes (N, BETA, ...), which is what World expects.
"""
import json
import logging
from types import SimpleNamespace

from . import config

log = logging.getLogger(__name__)


def defaults():
    """Return the default settings from config.py as a dict."""
    return {k: v for k, v in vars(config).items() if k.isupper()}


def load_json(path):
    """Read a JSON settings file and reject unknown setting names."""
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    unknown = [key for key in data if key not in defaults()]
    if unknown:
        raise ValueError(f"unknown settings in {path}: {unknown}")
    log.info("loaded %d settings from %s", len(data), path)
    return data


def validate(values):
    """Raise ValueError if the settings cannot give a sensible simulation."""
    if values["N"] <= 0:
        raise ValueError("N must be positive")
    if not 0 < values["I0"] <= values["N"]:
        raise ValueError("I0 must be between 1 and N")
    if values["BETA"] < 0 or values["GAMMA"] < 0:
        raise ValueError("BETA and GAMMA must not be negative")
    if values["DAYS"] <= 0:
        raise ValueError("DAYS must be positive")


def build_settings(json_path=None, overrides=None):
    """Combine defaults, JSON file and overrides, then validate them."""
    values = defaults()
    if json_path:
        values.update(load_json(json_path))
    for key, value in (overrides or {}).items():
        if value is not None:
            values[key] = value
    validate(values)
    return SimpleNamespace(**values)