"""Describe the hubs and links on a map."""

from enum import Enum

from pydantic import BaseModel, Field


class HubType(Enum):
    """Whether a hub is the start, the end, or a regular hub."""

    NORMAL = "normal"
    START = "start"
    END = "end"


class ZoneType(Enum):
    """The type of zone that sets the rules for entering a hub."""

    NORMAL = "normal"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"
    PRIORITY = "priority"


class Hub(BaseModel):
    """A hub with a name, location, and drone limit.

    The simulation ignores capacity for start and end hubs.
    """

    name: str
    coords: tuple[int, int]
    role: HubType = HubType.NORMAL
    zone: ZoneType = ZoneType.NORMAL
    color: str | None = None
    capacity: int = Field(default=1, gt=0)


class Map(BaseModel):
    """The hubs, links, and drone count for a simulation."""

    nb_drones: int = Field(gt=0)
    hubs: dict[str, Hub]
    connections: dict[frozenset[str], int]
    start_hub: Hub
    end_hub: Hub
    adjacency: dict[str, list[Hub]] = Field(default_factory=dict)

    def model_post_init(self, context: object) -> None:
        """Find the neighbors of each hub."""
        self.adjacency = {name: [] for name in self.hubs}
        for connection in self.connections:
            if len(connection) == 1:
                # A self-connection has only one distinct endpoint.
                (name,) = connection
                self.adjacency[name].append(self.hubs[name])
                continue
            first, second = connection
            self.adjacency[first].append(self.hubs[second])
            self.adjacency[second].append(self.hubs[first])
