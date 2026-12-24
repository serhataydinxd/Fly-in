"""Describe a hub and its zone."""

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
