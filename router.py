"""Calculate travel costs through the drone network."""

from map import Map, ZoneType


class RoutingError(Exception):
    """The network has no usable route from start to end."""


class Router:
    """Calculate minimum travel costs to the end hub."""

    def __init__(self, network: Map) -> None:
        """Calculate distances for this network."""
        self.network = network
        self.distances: dict[str, int] = {}
        self.build_distance_map()

    def min_distance(self, visited: set[str]) -> str | None:
        """Find the nearest reachable hub that has not been processed."""
        nearest: str | None = None
        for name in self.network.hubs:
            if name in visited or name not in self.distances:
                continue
            if (
                nearest is None
                or self.distances[name] < self.distances[nearest]
            ):
                nearest = name
        return nearest

    def build_distance_map(self) -> None:
        """Rebuild minimum travel costs toward the end hub.

        Missing distance entries mean unreachable or blocked hubs. Reverse
        traversal charges the cost of entering the current hub in forward
        travel.
        """
        self.distances.clear()
        end = self.network.end_hub
        if self.network.hubs[end].zone == ZoneType.BLOCKED:
            return

        self.distances[end] = 0
        visited: set[str] = set()
        for _ in self.network.hubs:
            current = self.min_distance(visited)
            if current is None:
                break
            visited.add(current)
            distance = self.distances[current]

            zone = self.network.hubs[current].zone
            cost = 2 if zone == ZoneType.RESTRICTED else 1
            for neighbor in self.network.adjacency[current]:
                if neighbor in visited:
                    continue
                if self.network.hubs[neighbor].zone == ZoneType.BLOCKED:
                    continue
                candidate = distance + cost
                previous = self.distances.get(neighbor)
                if previous is None or candidate < previous:
                    self.distances[neighbor] = candidate
