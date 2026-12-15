"""Track drone movement and advance the simulation in discrete turns."""

from collections.abc import Iterator

from map import Hub, ZoneType
from router import Router
import router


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
        move_list: list[Drone] = []
        drone_count: dict[str, int] = {}
        for drone in self.drones:
            if not drone.delivered and drone.hub is not None:
                drone_count[drone.hub.name] = (
                    drone_count.get(drone.hub.name, 0) + 1
                )
        for drone in self.drones:
            if not drone.delivered:
                move_list.append(drone)
        if len(move_list) != 0:
            self.turn += 1
            for drone in move_list:
                return self.advance_drone(drone)
        return None

    def run(self) -> Iterator[str]:
        """Yield movement lines until the drone is delivered."""
        while not all(drone.delivered for drone in self.drones):
            movement = self.step()
            if movement is not None:
                yield movement
