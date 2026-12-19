"""Data models for the drone network loaded from a map file."""

from enum import Enum

from pydantic import BaseModel, Field


class HubType(Enum):
    """Role of a hub in the network."""

    NORMAL = "normal"
    START = "start"
    END = "end"


class ZoneType(Enum):
    """Movement category of a hub."""

    NORMAL = "normal"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"
    PRIORITY = "priority"


class Hub(BaseModel):
    """A named zone with its location and occupancy limit.

    The simulation ignores capacity for start and end hubs.
    """

    name: str
    coords: tuple[int, int]
    role: HubType = HubType.NORMAL
    zone: ZoneType = ZoneType.NORMAL
    color: str | None = None
    capacity: int = Field(default=1, gt=0)


class Link(BaseModel):
    """A bidirectional connection with a shared capacity."""

    endpoints: tuple[str, str]
    capacity: int = Field(default=1, gt=0)

    @staticmethod
    def key(first: str, second: str) -> tuple[str, str]:
        """Use the same key for both directions."""
        if first > second:
            return second, first
        return first, second

    def get_link(self) -> tuple[str, str]:
        """Return the lookup key for this link."""
        return self.key(*self.endpoints)


class Map(BaseModel):
    """Network definition produced by the parser."""

    nb_drones: int = Field(gt=0)
    hubs: dict[str, Hub]
    connections: list[Link]
    start_hub: str
    end_hub: str
