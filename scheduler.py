"""Plan drone routes one drone at a time."""

from map import ZoneType
from router import Router, RoutingError


class Step:
    """A single move or wait."""

    def __init__(
        self,
        source: str,
        destination: str,
        departure_turn: int,
        arrival_turn: int,
    ) -> None:
        """Store the hubs and turns for this step."""
        self.source = source
        self.destination = destination
        self.departure_turn = departure_turn
        self.arrival_turn = arrival_turn


class Scheduler:
    """Plan the movements of all drones."""

    def __init__(self, router: Router) -> None:
        """Set up the moves each drone can try at each hub."""
        self.distances = router.distances
        self.network = router.network
        self.options: dict[str, list[str]] = {}
        for source in self.network.hubs:
            self.options[source] = self.sorted_neighbors(source)
            self.options[source].append(source)  # Try waiting last.

        self.hub_reservations: dict[tuple[int, str], int] = {}
        self.link_reservations: dict[tuple[int, frozenset[str]], int] = {}
        self.last_arrival = 0

    def hub_available(self, name: str, turn: int) -> bool:
        """Check if the hub has room at the end of the turn."""
        if name in (self.network.start_hub, self.network.end_hub):
            return True
        occupied = self.hub_reservations.get((turn, name), 0)
        return occupied < self.network.hubs[name].capacity

    def link_available(self, source: str, destination: str, turn: int) -> bool:
        """Check if a drone can start crossing the link this turn."""
        key = frozenset((source, destination))
        occupied = self.link_reservations.get((turn, key), 0)
        return occupied < self.network.connections[key]

    def sorted_neighbors(self, source: str) -> list[str]:
        """Sort neighbors by priority and distance."""
        names = []
        for name in self.network.adjacency[source]:
            if name != source and name in self.distances:
                names.append(name)
        names.sort(
            key=lambda name: (
                self.network.hubs[name].zone != ZoneType.PRIORITY,
                self.distances[name],
            )
        )
        return names

    def try_step(
        self, source: str, destination: str, turn: int
    ) -> Step | None:
        """Return a step if the drone can move or wait."""
        departure = turn + 1
        arrival = departure
        if source != destination:
            if not self.link_available(source, destination, departure):
                return None
            if self.network.hubs[destination].zone == ZoneType.RESTRICTED:
                arrival += 1

        if not self.hub_available(destination, arrival):
            return None
        return Step(source, destination, departure, arrival)

    def find_plan(self) -> list[Step]:
        """Find a plan with the earliest arrival at the end hub."""
        start = self.network.start_hub
        end = self.network.end_hub

        max_turn = self.last_arrival + self.distances[start]
        pending: list[list[str]] = [[] for _ in range(max_turn + 1)]
        pending[0].append(start)
        parents: dict[tuple[str, int], Step] = {}

        for turn in range(max_turn + 1):
            for source in pending[turn]:
                if source == end:
                    return self.reconstruct_plan(parents, turn)

                for destination in self.options[source]:
                    step = self.try_step(source, destination, turn)
                    if step is None:
                        continue

                    state = (destination, step.arrival_turn)
                    if state in parents:
                        continue
                    remaining = self.distances[destination]
                    if step.arrival_turn + remaining > max_turn:
                        continue

                    parents[state] = step
                    pending[step.arrival_turn].append(destination)

        raise RoutingError("No route fits the available reservation slots")

    def reconstruct_plan(
        self,
        parents: dict[tuple[str, int], Step],
        turn: int,
    ) -> list[Step]:
        """Follow previous steps to build the drone's plan."""
        name = self.network.end_hub
        steps = []
        while turn > 0:
            step = parents[name, turn]
            steps.append(step)
            name = step.source
            turn = step.departure_turn - 1
        steps.reverse()
        return steps

    def reserve_plan(self, steps: list[Step]) -> None:
        """Reserve the hubs and links used by a drone."""
        for step in steps:
            hub = (step.arrival_turn, step.destination)
            count = self.hub_reservations.get(hub, 0)
            self.hub_reservations[hub] = count + 1
            if step.source != step.destination:
                key = frozenset((step.source, step.destination))
                link = (step.departure_turn, key)
                count = self.link_reservations.get(link, 0)
                self.link_reservations[link] = count + 1
        if steps:
            self.last_arrival = max(self.last_arrival, steps[-1].arrival_turn)

    def plan_fleet(self) -> dict[int, list[Step]]:
        """Clear old reservations and make a plan for each drone."""
        self.hub_reservations.clear()
        self.link_reservations.clear()
        plans: dict[int, list[Step]] = {}
        self.last_arrival = 0
        for drone_id in range(1, self.network.nb_drones + 1):
            steps = self.find_plan()
            self.reserve_plan(steps)
            plans[drone_id] = steps
        return plans
