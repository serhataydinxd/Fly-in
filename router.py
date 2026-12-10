"""Calculate travel costs and routes through the drone network."""

from map import Map, ZoneType


class RoutingError(Exception):
    """The network has no usable route from start to end."""


class Router:
    """Build neighbor lookups and find minimum-cost routes to the end hub."""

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

        self.distances: dict[str, int] = {}
        self.next_hop: dict[str, str] = {}
        self.build_distance_map()

    def find_path(self) -> list[str]:
        """Return the start-to-end route, or raise RoutingError if unreachable."""
        current = self.network.start_hub
        if current not in self.distances:
            raise RoutingError(
                "No usable route connects the start and end hubs"
            )

        path = [current]
        while current != self.network.end_hub:
            current = self.next_hop[current]
            path.append(current)
        return path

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
        """Rebuild minimum travel costs and next hops toward the end hub.

        Missing distance entries mean unreachable or blocked hubs. Reverse
        traversal charges the cost of entering the current hub in forward
        travel. Equal-cost routes prefer a priority hub as the next hop.
        """
        self.distances.clear()
        self.next_hop.clear()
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
            for neighbor in self.adjacency[current]:
                if neighbor in visited:
                    continue
                if self.network.hubs[neighbor].zone == ZoneType.BLOCKED:
                    continue
                candidate = distance + cost
                previous = self.distances.get(neighbor)
                if previous is None or candidate < previous:
                    self.distances[neighbor] = candidate
                    self.next_hop[neighbor] = current
                elif candidate == previous and zone == ZoneType.PRIORITY:
                    old_next = self.next_hop[neighbor]
                    if self.network.hubs[old_next].zone != ZoneType.PRIORITY:
                        self.next_hop[neighbor] = current
