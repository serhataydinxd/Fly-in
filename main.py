"""Command-line entry point for Fly-in."""

import argparse
import os
import sys

from parser import ConfigError, Parser
from router import Router, RoutingError
from scheduler import Scheduler
from simulation import Simulation


def main() -> int:
    """Load the map and print the moves for each turn."""
    cli = argparse.ArgumentParser()
    cli.add_argument("map_file", help="Path to the map")
    cli.add_argument(
        "--visual", action="store_true", help="Open Pygame (Space advances)"
    )
    args = cli.parse_args()

    try:
        network = Parser().parse(args.map_file)
        router = Router(network)
        scheduler = Scheduler(router)
        plans = scheduler.plan_fleet()
        simulation = Simulation(network, plans)
    except (ConfigError, RoutingError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    if args.visual:
        os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
        from visual import Visualizer

        Visualizer(simulation).run()
    else:
        for movement in simulation.run():
            print(movement)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
