"""Track drone movements by turn."""

from collections.abc import Iterator

from drone import Drone
from map import Map
from scheduler import Step


class Simulation:
    """Run the simulation one turn at a time."""

    def __init__(self, network: Map, plans: dict[int, list[Step]]) -> None:
        """Give each drone its plan and place it at the start hub."""
        self.network = network
        self.turn = 0
        self.drones: list[Drone] = []
        start_hub = network.hubs[network.start_hub]
        for drone_id in range(1, network.nb_drones + 1):
            self.drones.append(Drone(drone_id, start_hub, plans[drone_id]))

    def step(self) -> str | None:
        """Return the moves for one turn, or None when all drones finish."""
        if all(drone.delivered for drone in self.drones):
            return None
        self.turn += 1
        movements: list[str] = []
        for drone in self.drones:
            movement = drone.advance(self.turn, self.network)
            if movement is not None:
                movements.append(movement)
        return " ".join(movements)

    def run(self) -> Iterator[str]:
        """Yield one line of moves per turn."""
        while True:
            movement = self.step()
            if movement is None:
                break
            yield movement
