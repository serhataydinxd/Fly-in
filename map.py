"""Data models for the drone network loaded from a map file."""

from enum import Enum

from pydantic import BaseModel, Field, model_validator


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


class Connection(BaseModel):
    """A bidirectional link and its simultaneous traversal limit."""

    endpoints: tuple[str, str]
    capacity: int = Field(default=1, gt=0)

    def key(self) -> frozenset[str]:
        """Identify this connection regardless of endpoint order."""
        return self.key_for(*self.endpoints)

    @staticmethod
    def key_for(source: str, destination: str) -> frozenset[str]:
        """Build the bidirectional lookup key for two hub names."""
        return frozenset((source, destination))


class Map(BaseModel):
    """Network definition produced by the parser."""

    nb_drones: int = Field(gt=0)
    hubs: dict[str, Hub]
    connections: list[Connection]
    start_hub: str
    end_hub: str

    @model_validator(mode="after")
    def check_network(self) -> "Map":
        """Check hub identities, endpoint references, and unique links."""
        starts: list[str] = []
        ends: list[str] = []
        for name, hub in self.hubs.items():
            if name != hub.name:
                raise ValueError(f"Hub key does not match its name: {name}")
            if hub.role == HubType.START:
                starts.append(name)
            if hub.role == HubType.END:
                ends.append(name)
        if starts != [self.start_hub]:
            raise ValueError("Expected exactly one matching start hub")
        if ends != [self.end_hub]:
            raise ValueError("Expected exactly one matching end hub")

        seen: set[frozenset[str]] = set()
        for connection in self.connections:
            for name in connection.endpoints:
                if name not in self.hubs:
                    raise ValueError(f"Undefined connection endpoint: {name}")
            key = connection.key()
            if key in seen:
                raise ValueError("Duplicate bidirectional connection")
            seen.add(key)
        return self
