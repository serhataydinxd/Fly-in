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


class Map(BaseModel):
    """Network definition produced by the parser."""

    nb_drones: int = Field(gt=0)
    hubs: dict[str, Hub]
    connections: dict[frozenset[str], int]
    start_hub: str
    end_hub: str
    adjacency: dict[str, list[str]] = Field(default_factory=dict)

    def model_post_init(self, context: object) -> None:
        """Build adjacency lists after Pydantic has loaded the network."""
        self.adjacency = {name: [] for name in self.hubs}
        for connection in self.connections:
            if len(connection) == 1:
                # A self-connection has only one distinct endpoint.
                (name,) = connection
                self.adjacency[name].append(name)
                continue
            first, second = connection
            self.adjacency[first].append(second)
            self.adjacency[second].append(first)
