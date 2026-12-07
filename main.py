"""Command-line entry point for Fly-in."""

import sys

from parser import ConfigError, Parser
from router import Router


def main() -> int:
    """Parse the supplied map, prepare routing, and print a summary."""
    if len(sys.argv) != 2:
        print("Usage: main.py <map_file>", file=sys.stderr)
        return 1

    try:
        network = Parser().parse(sys.argv[1])
    except ConfigError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    router = Router(network)

    print(
        f"Loaded map: {network.nb_drones} drones, "
        f"{len(router.adjacency)} hubs, "
        f"{len(network.connections)} connections"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
