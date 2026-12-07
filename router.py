"""Prepare the drone network for pathfinding."""

from map import Map


class Router:
    """Keep the map and its bidirectional neighbor lookup."""

    def __init__(self, network: Map) -> None:
        """Build adjacency lists while retaining the original map data."""
        self.network = network
        self.adjacency: dict[str, list[str]] = {}
        for name in network.hubs:
            self.adjacency[name] = []

        for connection in network.connections:
            first, second = connection.endpoints
            self.adjacency[first].append(second)
            if first != second:
                self.adjacency[second].append(first)
