"""Track drone movement and advance the simulation in discrete turns."""

from collections.abc import Iterator

from map import Hub, Map
from scheduler import ScheduleStep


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
    """Execute reserved drone plans and generate movement output each turn."""

    def __init__(
        self, network: Map, plans: dict[int, list[ScheduleStep]]
    ) -> None:
        """Store the fleet's plans and place all drones at the start hub."""
        self.network = network
        self.plans = plans
        self.turn = 0
        self.drones: list[Drone] = []
        start_hub = self.network.hubs[self.network.start_hub]
        for d in range(1, self.network.nb_drones + 1):
            self.drones.append(Drone(d, start_hub))

    def advance_drone(self, drone: Drone) -> str | None:
        """Apply a drone's scheduled action and omit waits from the output."""
        if drone.delivered:
            return None

        action = self.plans[drone.id][drone.path_index]
        if action.source == action.destination:
            drone.path_index += 1
            return None

        if self.turn == action.arrival_turn:
            drone.hub = self.network.hubs[action.destination]
            drone.transit = None
            drone.path_index += 1
            position = action.destination
        else:
            drone.hub = None
            drone.transit = (action.source, action.destination)
            position = f"{action.source}-{action.destination}"

        if drone.hub is not None and drone.hub.name == self.network.end_hub:
            drone.delivered = True
        return f"D{drone.id}-{position}"

    def step(self) -> str | None:
        """Apply the actions for a turn, or return None if finished."""
        if all(drone.delivered for drone in self.drones):
            return None
        self.turn += 1
        movements: list[str] = []
        for drone in self.drones:
            movement = self.advance_drone(drone)
            if movement is not None:
                movements.append(movement)
        return " ".join(movements)

    def run(self) -> Iterator[str]:
        """Yield movement lines until all drones have reached the end hub."""
        while True:
            movement = self.step()
            if movement is None:
                break
            yield movement
