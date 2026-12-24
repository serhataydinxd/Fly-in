"""Describe a single step in a drone plan."""

from hub import Hub


class Step:
    """A single move or wait."""

    def __init__(
        self,
        source: Hub,
        destination: Hub,
        departure_turn: int,
        arrival_turn: int,
    ) -> None:
        """Store the hubs and turns for this step."""
        self.source = source
        self.destination = destination
        self.departure_turn = departure_turn
        self.arrival_turn = arrival_turn
