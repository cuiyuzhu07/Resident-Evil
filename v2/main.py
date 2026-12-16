"""Entry point of V2: command line, settings file and logging.

Examples (from the project root):
    python -m v2.main
    python -m v2.main --n 300 --beta 0.6 --seed 1
    python -m v2.main --config v2/settings.json --no-plot --frames 200
"""
import argparse
import logging

from .model import simulate_sir, World
from .render import plot_sir, animate_world
from .settings import build_settings

log = logging.getLogger("v2")


def parse_args(argv=None):
    """Parse the command line."""
    parser = argparse.ArgumentParser(
        description="Zombie outbreak simulator (SIR + agents).")
    parser.add_argument("--config", help="JSON file with settings")
    parser.add_argument("--n", type=int, help="population size")
    parser.add_argument("--i0", type=int, help="initially infected")
    parser.add_argument("--beta", type=float, help="infection rate")
    parser.add_argument("--gamma", type=float, help="removal rate")
    parser.add_argument("--days", type=int, help="days for the SIR curve")
    parser.add_argument("--seed", type=int, help="random seed")
    parser.add_argument("--frames", type=int, default=300,
                        help="number of simulation steps")
    parser.add_argument("--no-plot", action="store_true",
                        help="run without windows and log the result")
    parser.add_argument("--log-level", default="INFO",
                        choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return parser.parse_args(argv)


def run(settings, frames, plot=True):
    """Run the SIR equations and the agent simulation, return the world."""
    S, I, R = simulate_sir(settings.N, settings.I0, settings.BETA,
                           settings.GAMMA, settings.DAYS)
    assert all(abs(s + i + r - settings.N) < 1e-6
               for s, i, r in zip(S, I, R))
    log.info("SIR conservation OK")
    world = World(settings)
    log.info("start: %s", world.get_counts())
    if plot:
        plot_sir(S, I, R)
        animate_world(world, frames=frames, interval=100)
    else:
        for step in range(frames):
            world.step()
            if step % 50 == 0:
                log.debug("step %d: %s", step, world.get_counts())
    log.info("end: %s", world.get_counts())
    log.info("sheltered: %d", world.get_sheltered_count())
    return world


def main(argv=None):
    """Parse options, build the settings and run."""
    args = parse_args(argv)
    logging.basicConfig(level=args.log_level,
                        format="%(asctime)s %(levelname)s %(message)s")
    overrides = {"N": args.n, "I0": args.i0, "BETA": args.beta,
                 "GAMMA": args.gamma, "DAYS": args.days, "SEED": args.seed}
    try:
        settings = build_settings(args.config, overrides)
    except ValueError as error:
        log.error("invalid settings: %s", error)
        return 2
    run(settings, args.frames, plot=not args.no_plot)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())