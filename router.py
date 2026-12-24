"""Find the shortest travel times on the map."""

from hub import Hub, ZoneType
from map import Map


class RoutingError(Exception):
    """No route connects the start and end hubs."""


class Router:
    """Find the fewest turns needed to reach the end."""

    def __init__(self, network: Map) -> None:
        """Find travel times and raise RoutingError if no route exists."""
        self.network = network
        self.distances: dict[str, int] = {}
        self.build_distance_map()

        if network.start_hub.name not in self.distances:
            raise RoutingError(
                "No usable route connects the start and end hubs"
            )

    def min_distance(self, visited: set[str]) -> Hub | None:
        """Find the unvisited hub closest to the end."""
        nearest: Hub | None = None
        for name, hub in self.network.hubs.items():
            if name in visited or name not in self.distances:
                continue
            if (
                nearest is None
                or self.distances[name] < self.distances[nearest.name]
            ):
                nearest = hub
        return nearest

    def build_distance_map(self) -> None:
        """Find how many turns each hub is from the end."""
        self.distances.clear()
        end = self.network.end_hub
        if end.zone == ZoneType.BLOCKED:
            return

        self.distances[end.name] = 0
        visited: set[str] = set()
        for _ in self.network.hubs:
            current = self.min_distance(visited)
            if current is None:
                break
            visited.add(current.name)
            distance = self.distances[current.name]

            cost = 2 if current.zone == ZoneType.RESTRICTED else 1
            for neighbor in self.network.adjacency[current.name]:
                if neighbor.name in visited:
                    continue
                if neighbor.zone == ZoneType.BLOCKED:
                    continue
                candidate = distance + cost
                previous = self.distances.get(neighbor.name)
                if previous is None or candidate < previous:
                    self.distances[neighbor.name] = candidate
