"""Track drone movement and advance the simulation in discrete turns."""

from collections.abc import Iterator

from map import Connection, Hub, ZoneType
from router import Router


class Drone:
    """Track a drone at a hub or in transit toward a restricted hub."""

    def __init__(self, drone_id: int, start_hub: Hub) -> None:
        """Place a drone at its starting hub."""
        self.id = drone_id
        self.hub: Hub | None = start_hub
        self.transit: tuple[str, str] | None = None
        self.delivered = False
        self.path_index = 0


class Simulation:
    """Move a drone along a route and generate turn-by-turn movement output."""

    def __init__(self, router: Router) -> None:
        """Prepare the route and initial drone state."""
        self.network = router.network
        self.path = router.find_path()
        self.link_capacity = {
            connection.key(): connection.capacity
            for connection in self.network.connections
        }
        self.turn = 0
        self.drones: list[Drone] = []
        start_hub = self.network.hubs[self.network.start_hub]
        for d in range(1, self.network.nb_drones + 1):
            self.drones.append(Drone(d, start_hub))

    def advance_drone(self, drone: Drone) -> str:
        if drone.transit is not None:
            _, destination = drone.transit
            drone.transit = None
            drone.hub = self.network.hubs[destination]
            drone.path_index += 1
            position = destination
        else:
            source = self.path[drone.path_index]
            destination = self.path[drone.path_index + 1]
            destination_hub = self.network.hubs[destination]
            if destination_hub.zone == ZoneType.RESTRICTED:
                drone.hub = None
                drone.transit = (source, destination)
                position = f"{source}-{destination}"
            else:
                drone.hub = destination_hub
                drone.path_index += 1
                position = destination

        if drone.hub is not None and drone.hub.name == self.network.end_hub:
            drone.delivered = True
        return f"D{drone.id}-{position}"

    def step(self) -> str | None:
        """Advance one turn and return its movement, or None if finished."""
        move_list = [drone for drone in self.drones if not drone.delivered]
        if not move_list:
            return None

        drone_count: dict[str, int] = {}
        link_count: dict[frozenset[str], int] = {}
        reserved_arrivals: dict[str, int] = {}
        this_turn: list[Drone] = []
        for drone in move_list:
            if drone.transit is not None:
                _, destination = drone.transit
                drone_count[destination] = drone_count.get(destination, 0) + 1
                this_turn.append(drone)
            elif drone.hub is not None:
                source = drone.hub.name
                drone_count[source] = drone_count.get(source, 0) + 1

        move_list.sort(key=lambda drone: (-drone.path_index, drone.id))
        for drone in move_list:
            if drone.hub is None:
                continue

            source = drone.hub.name
            destination = self.path[drone.path_index + 1]
            hub = self.network.hubs[destination]
            occupancy = drone_count.get(destination, 0)
            reservations = reserved_arrivals.get(destination, 0)
            if (
                destination
                not in (self.network.start_hub, self.network.end_hub)
                and occupancy + reservations >= hub.capacity
            ):
                continue

            link = Connection.key_for(source, destination)
            crossings = link_count.get(link, 0)
            if crossings >= self.link_capacity[link]:
                continue

            this_turn.append(drone)
            link_count[link] = crossings + 1
            drone_count[source] -= 1
            if hub.zone == ZoneType.RESTRICTED:
                reserved_arrivals[destination] = reservations + 1
            else:
                drone_count[destination] = occupancy + 1

        self.turn += 1
        return " ".join(self.advance_drone(drone) for drone in this_turn)

    def run(self) -> Iterator[str]:
        """Yield movement lines until the drone is delivered."""
        while not all(drone.delivered for drone in self.drones):
            movement = self.step()
            if movement is not None:
                yield movement
