"""Track drone movement and advance the simulation in discrete turns."""

from collections.abc import Iterator

from map import ZoneType
from router import Router


class Drone:
    """Track a drone at a hub or in transit toward a restricted hub."""

    def __init__(self, drone_id: int, start_hub: str) -> None:
        """Place a drone at its starting hub."""
        self.id = drone_id
        self.hub: str | None = start_hub
        self.transit: tuple[str, str] | None = None
        self.delivered = False


class Simulation:
    """Move a drone along a route and generate turn-by-turn movement output."""

    def __init__(self, router: Router) -> None:
        """Prepare the route and initial drone state."""
        self.network = router.network
        self.path = router.find_path()
        self.drone = Drone(1, self.network.start_hub)
        self.turn = 0
        self.path_index = 0

    def step(self) -> str | None:
        """Advance one turn and return its movement, or None if finished."""
        if self.drone.delivered:
            return None

        self.turn += 1
        if self.drone.transit is not None:
            _, destination = self.drone.transit
            self.drone.transit = None
            self.drone.hub = destination
            self.path_index += 1
            position = destination
        else:
            source = self.path[self.path_index]
            destination = self.path[self.path_index + 1]
            if self.network.hubs[destination].zone == ZoneType.RESTRICTED:
                self.drone.hub = None
                self.drone.transit = (source, destination)
                position = f"{source}-{destination}"
            else:
                self.drone.hub = destination
                self.path_index += 1
                position = destination

        if self.drone.hub == self.network.end_hub:
            self.drone.delivered = True
        return f"D{self.drone.id}-{position}"

    def run(self) -> Iterator[str]:
        """Yield movement lines until the drone is delivered."""
        while not self.drone.delivered:
            movement = self.step()
            if movement is not None:
                yield movement
