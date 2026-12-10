"""Command-line entry point for Fly-in."""

import sys

from parser import ConfigError, Parser
from router import Router, RoutingError
from simulation import Simulation


def main() -> int:
    """Load a map, run the simulation, and print movements for each turn."""
    if len(sys.argv) != 2:
        print("Usage: main.py <map_file>", file=sys.stderr)
        return 1

    try:
        network = Parser().parse(sys.argv[1])
        router = Router(network)
        simulation = Simulation(router)
    except (ConfigError, RoutingError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    for movement in simulation.run():
        print(movement)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
