"""Find the shortest travel times on the map."""

from map import Map, ZoneType


class RoutingError(Exception):
    """No route connects the start and end hubs."""


class Router:
    """Find the fewest turns needed to reach the end."""

    def __init__(self, network: Map) -> None:
        """Find travel times and raise RoutingError if no route exists."""
        self.network = network
        self.distances: dict[str, int] = {}
        self.build_distance_map()

        if network.start_hub not in self.distances:
            raise RoutingError(
                "No usable route connects the start and end hubs"
            )

    def min_distance(self, visited: set[str]) -> str | None:
        """Find the unvisited hub closest to the end."""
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
        """Find how many turns each hub is from the end."""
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
