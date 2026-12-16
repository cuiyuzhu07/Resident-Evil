"""Compare the agent-based model with the SIR equations (task 4.1, new in V2).

The agent simulation is run with many random seeds. The mean and the
standard deviation of the number of infected are plotted next to two SIR
curves: one with the BETA from the settings, and one with an *effective*
beta that accounts for the fact that agents only meet people within
the contact distance. The V1 story features are switched off, so the
agent model and the equations describe the same epidemic.

Examples (from the project root):
    python -m v2.compare
    python -m v2.compare --runs 30 --steps 150 --out figures/compare.png
"""
import argparse
import logging
import math
import statistics
from types import SimpleNamespace

import matplotlib.pyplot as plt

from .infection import contact_dis
from .model import simulate_sir, World
from .settings import build_settings

log = logging.getLogger("v2.compare")

# Switch off every V1 feature, leaving plain SIR-like agents.
PLAIN = {"SHELTERS": [], "FLEE_RADIUS": 0, "QUARANTINE_ZONES": [],
         "VACCINE_DAY": None, "SUPPLY_COUNT": 0}


def with_values(settings, **changes):
    """Return a copy of `settings` with some values replaced."""
    values = dict(vars(settings))
    values.update(changes)
    return SimpleNamespace(**values)


def effective_beta(settings):
    """Estimate the beta the SIR equations need to mimic the agents.

    An infected agent meets, on average, N/SIZE^2 * pi * d^2 people per
    step (d = contact distance), and infects each with probability BETA.
    That is a growth *per step*; the SIR equations grow continuously, so
    the rate is converted with log(1 + growth).
    """
    density = settings.N / settings.SIZE ** 2
    per_step = settings.BETA * density * math.pi * contact_dis ** 2
    return math.log(1 + per_step)


def effective_gamma(settings):
    """Convert the per-step removal probability into a continuous rate."""
    return -math.log(1 - settings.GAMMA)


def run_once(settings, steps):
    """Run one simulation and return the infected count after each step."""
    world = World(settings)
    infected = []
    for _ in range(steps):
        world.step()
        infected.append(world.get_counts()["I"])
    return infected, world.get_counts()


def run_many(settings, runs, steps):
    """Run `runs` simulations with seeds 0, 1, 2, ... and collect results."""
    curves, finals = [], []
    for seed in range(runs):
        infected, final = run_once(with_values(settings, SEED=seed), steps)
        curves.append(infected)
        finals.append(final)
        log.debug("seed %d: final %s", seed, final)
    return curves, finals


def mean_and_std(curves):
    """Return the mean and the standard deviation at each time step."""
    columns = list(zip(*curves))
    return ([statistics.fmean(c) for c in columns],
            [statistics.pstdev(c) for c in columns])


def make_figure(settings, curves, steps):
    """Draw the agent mean +/- std next to the two SIR curves."""
    mean, std = mean_and_std(curves)
    days = range(1, steps + 1)
    beta_eff = effective_beta(settings)
    _, sir, _ = simulate_sir(settings.N, settings.I0, settings.BETA,
                             settings.GAMMA, steps)
    _, sir_eff, _ = simulate_sir(settings.N, settings.I0, beta_eff,
                                 effective_gamma(settings), steps)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(days, mean, color="red", label=f"agents, mean of {len(curves)} runs")
    ax.fill_between(days, [m - s for m, s in zip(mean, std)],
                    [m + s for m, s in zip(mean, std)],
                    color="red", alpha=0.2, label="agents, ± 1 std")
    ax.plot(days, sir, "--", color="blue",
            label=f"SIR, beta = {settings.BETA:.2f}")
    ax.plot(days, sir_eff, "--", color="green",
            label=f"SIR, effective beta = {beta_eff:.2f}")
    ax.set_xlabel("Time (steps / days)")
    ax.set_ylabel("Infected")
    ax.set_title("Agent-based model compared with the SIR equations")
    ax.grid(True)
    ax.legend()
    return fig


def parse_args(argv=None):
    """Parse the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--config", help="JSON file with settings")
    parser.add_argument("--runs", type=int, default=20, help="number of seeds")
    parser.add_argument("--steps", type=int, default=150, help="steps per run")
    parser.add_argument("--out", default="figures/compare.png",
                        help="where to save the figure")
    parser.add_argument("--show", action="store_true", help="open a window")
    parser.add_argument("--log-level", default="INFO",
                        choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return parser.parse_args(argv)


def main(argv=None):
    """Run the comparison, save the figure and log the main numbers."""
    args = parse_args(argv)
    logging.basicConfig(level=args.log_level,
                        format="%(asctime)s %(levelname)s %(message)s")
    settings = with_values(build_settings(args.config), **PLAIN)
    curves, finals = run_many(settings, args.runs, args.steps)
    peaks = [max(curve) for curve in curves]
    removed = [final["R"] for final in finals]
    log.info("effective beta = %.3f (BETA = %.2f)",
             effective_beta(settings), settings.BETA)
    log.info("peak infected: mean %.1f, std %.1f",
             statistics.fmean(peaks), statistics.pstdev(peaks))
    log.info("final removed: mean %.1f, std %.1f",
             statistics.fmean(removed), statistics.pstdev(removed))
    fig = make_figure(settings, curves, args.steps)
    if args.out:
        import os
        folder = os.path.dirname(args.out)
        if folder:
            os.makedirs(folder, exist_ok=True)
        fig.savefig(args.out, dpi=150)
        log.info("figure saved to %s", args.out)
    if args.show:
        plt.show()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
