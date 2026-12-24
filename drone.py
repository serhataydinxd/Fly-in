"""Track a drone as it follows its plan."""

from map import Hub, HubType
from scheduler import Step


class Drone:
    """A drone, its position, and its plan."""

    def __init__(
        self, drone_id: int, start_hub: Hub, plan: list[Step]
    ) -> None:
        """Place a drone at its starting hub."""
        self.id = drone_id
        self.hub: Hub | None = start_hub
        self.transit: tuple[Hub, Hub] | None = None
        self.delivered = False
        self.plan = plan
        self.turn = 0

    def advance(self, turn: int) -> str | None:
        """Move the drone according to its plan."""
        if self.delivered:
            return None

        action = self.plan[self.turn]
        if action.source == action.destination:
            self.turn += 1
            return None

        if turn == action.arrival_turn:
            self.hub = action.destination
            self.transit = None
            self.turn += 1
            self.delivered = action.destination.role == HubType.END
            position = action.destination.name
        else:
            self.hub = None
            self.transit = (action.source, action.destination)
            position = f"{action.source.name}-{action.destination.name}"

        return f"D{self.id}-{position}"
