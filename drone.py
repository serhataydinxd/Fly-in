"""Track a drone as it follows its scheduled movements."""

from map import Hub, Map
from scheduler import ScheduleStep


class Drone:
    """Track a drone at a hub or in transit toward a restricted hub."""

    def __init__(
        self, drone_id: int, start_hub: Hub, plan: list[ScheduleStep]
    ) -> None:
        """Place a drone at its starting hub."""
        self.id = drone_id
        self.hub: Hub | None = start_hub
        self.transit: tuple[str, str] | None = None
        self.delivered = False
        self.plan = plan
        self.path_index = 0

    def advance(self, turn: int, network: Map) -> str | None:
        """Apply a drone's scheduled action and omit waits from the output."""
        if self.delivered:
            return None

        action = self.plan[self.path_index]
        if action.source == action.destination:
            self.path_index += 1
            return None

        if turn == action.arrival_turn:
            self.hub = network.hubs[action.destination]
            self.transit = None
            self.path_index += 1
            self.delivered = action.destination == network.end_hub
            position = action.destination
        else:
            self.hub = None
            self.transit = (action.source, action.destination)
            position = f"{action.source}-{action.destination}"

        return f"D{self.id}-{position}"
