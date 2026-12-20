"""Command-line entry point for Fly-in."""

import sys
import argparse

from parser import ConfigError, Parser
from router import Router, RoutingError
from scheduler import Scheduler
from simulation import Simulation


def main() -> int:
    """Load the map and print the moves for each turn."""
    cli = argparse.ArgumentParser()
    cli.add_argument("map_file", help="Path to the map")
    cli.add_argument(
        "--visual", action="store_true", help="Activate pygame window"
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

    for movement in simulation.run():
        print(movement)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
