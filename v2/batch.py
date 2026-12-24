
"""Batch experiments and parameter sweeps for Task 4.2."""

import csv
import os
import statistics
from types import SimpleNamespace

from .model import World
from .settings import build_settings


# --------------------------------------------------
# 1. EXPERIMENTAL STRATEGIES
# --------------------------------------------------

STRATEGIES = {
    "baseline": {
        "VACCINE_DAY": None,
        "QUARANTINE_ZONES": [],
        "SUPPLY_COUNT": 0
    },

    "vaccination": {
        "VACCINE_DAY": 5,
        "QUARANTINE_ZONES": [],
        "SUPPLY_COUNT": 0
    },

    "quarantine": {
        "VACCINE_DAY": None,
        "QUARANTINE_ZONES": [(55, 10, 90, 45)],
        "SUPPLY_COUNT": 0
    }
}


# --------------------------------------------------
# 2. UPDATE SETTINGS WITHOUT MODIFYING ORIGINAL
# --------------------------------------------------

def with_values(settings, **changes):
    """Return a copy of settings with updated values."""

    values = dict(vars(settings))
    values.update(changes)

    return SimpleNamespace(**values)


# --------------------------------------------------
# 3. RUN ONE SIMULATION
# --------------------------------------------------

def run_once(settings, steps):
    """Run one simulation and collect daily results."""

    world = World(settings)

    results = {
        "day": [],
        "S": [],
        "I": [],
        "R": [],
        "total_infected": []
    }

    for _ in range(steps):

        world.step()

        counts = world.get_counts()

        results["day"].append(world.day)
        results["S"].append(counts["S"])
        results["I"].append(counts["I"])
        results["R"].append(counts["R"])
        results["total_infected"].append(
            world.get_total_infected()
        )

    return results


# --------------------------------------------------
# 4. RUN MULTIPLE RANDOM SEEDS
# --------------------------------------------------

def run_many(settings, runs, steps, overrides=None):
    """Run multiple simulations with different random seeds."""

    all_runs = {}

    for seed in range(runs):

        changes = dict(overrides or {})
        changes["SEED"] = seed

        run_settings = with_values(settings, **changes)

        all_runs[seed] = run_once(run_settings, steps)

    return all_runs


# --------------------------------------------------
# 5. RUN ALL STRATEGIES
# --------------------------------------------------

def run_strategies(settings, runs=20, steps=150):
    """Compare all predefined strategies."""

    results = {}

    for name, changes in STRATEGIES.items():

        print(f"Running strategy: {name}")

        results[name] = run_many(
            settings,
            runs,
            steps,
            changes
        )

    return results


# --------------------------------------------------
# 6. PARAMETER SWEEP
# --------------------------------------------------

def run_parameter_sweep(settings, parameter, values,
                        runs=20, steps=150):
    """Compare different values of one simulation parameter."""

    results = {}

    for value in values:

        name = f"{parameter}={value}"

        print(f"Testing {name}")

        results[name] = run_many(
            settings,
            runs,
            steps,
            {parameter: value}
        )

    return results


# --------------------------------------------------
# 7. CALCULATE STATISTICS
# --------------------------------------------------

def calculate_statistics(values):
    """Calculate mean and standard deviation."""

    return {
        "mean": statistics.mean(values),
        "std": statistics.stdev(values) if len(values) > 1 else 0
    }


def summarize_results(results):
    """Summarize peak and final infections for each strategy."""

    summary = {}

    for strategy, runs in results.items():

        peak_values = [
            max(run["I"]) for run in runs.values()
        ]

        final_values = [
            run["total_infected"][-1] for run in runs.values()
        ]

        summary[strategy] = {
            "peak_infections": calculate_statistics(peak_values),
            "final_infections": calculate_statistics(final_values)
        }

    return summary


# --------------------------------------------------
# 8. EXPORT RESULTS TO CSV
# --------------------------------------------------

def save_results(results, path="results/batch_results.csv"):
    """Save results in the format expected by charts.py."""

    folder = os.path.dirname(path)

    if folder:
        os.makedirs(folder, exist_ok=True)

    columns = [
        "strategy", "seed", "day",
        "S", "I", "R", "total_infected"
    ]

    with open(path, "w", newline="") as file:

        writer = csv.writer(file)
        writer.writerow(columns)

        for strategy, runs in results.items():

            for seed, run in runs.items():

                for k, day in enumerate(run["day"]):

                    writer.writerow([
                        strategy,
                        seed,
                        day,
                        run["S"][k],
                        run["I"][k],
                        run["R"][k],
                        run["total_infected"][k]
                    ])

    print(f"Results saved to {path}")


# --------------------------------------------------
# 9. MAIN EXECUTION
# --------------------------------------------------

def main():

    settings = build_settings()

    runs = 20
    steps = 150

    # Compare outbreak-control strategies
    strategy_results = run_strategies(
        settings, runs, steps
    )

    # Compare different infection rates
    sweep_results = run_parameter_sweep(
        settings,
        parameter="BETA",
        values=[0.4, 0.6, 0.8, 1.0],
        runs=runs,
        steps=steps
    )

    # Combine all experimental results
    all_results = {
        **strategy_results,
        **sweep_results
    }

    # Calculate statistical summaries
    summary = summarize_results(all_results)

    for name, metrics in summary.items():

        print(f"\nStrategy: {name}")

        print("Peak infections:", metrics["peak_infections"])

        print("Final infections:", metrics["final_infections"])

    # Export results for Member C
    save_results(all_results)


if __name__ == "__main__":
    main()
