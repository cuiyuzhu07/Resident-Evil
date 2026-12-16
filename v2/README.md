# V2: Final version

Built on V1 by adding code. V1 is unchanged and still runs on its own.

## Run (from the project root)
    pip install -r requirements.txt
    python -m v2.main
    python -m v2.main --n 300 --beta 0.6 --seed 1
    python -m v2.main --config v2/settings.json --no-plot --frames 200
    python -m v2.compare --runs 20 --steps 150

Do not run `python v2/main.py` directly: the modules use relative imports.

## New in V2
- **Command line (`argparse`)**: population, rates, seed, frames, log level.
- **Settings file (JSON)**: `v2/settings.json`. Priority: command line,
  then the JSON file, then `config.py`.
- **Input checks**: impossible values are refused with a clear message,
  and unknown setting names are rejected.
- **Logging (`logging`)** instead of `print`.
- **Comparison with the SIR equations (task 4.1)**: `v2/compare.py` runs the
  agent model with many seeds, plots the mean and standard deviation next
  to the SIR curves, and logs the peak and final numbers.
- Tests for settings, command line and the comparison.

## What changed compared to V1
| File | Change |
|---|---|
| `settings.py`, `settings.json`, `compare.py` | new |
| `main.py` | replaced: command line, settings, logging |
| `__init__.py` | docstring only |
| all other files | unchanged |

## Tests
    python -m pytest tests/

## Limitations
- Incubation (SEIR) and zombie types are not implemented.
- The contact distance is 8.0 in V1 and V2 but 2.0 in V0, so the speed of
  the outbreak differs between V0 and later versions.
- `v2.compare` switches the V1 story features off to stay comparable with
  the SIR equations.