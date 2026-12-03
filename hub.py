from pydantic import ValidationError, Field, BaseModel
from enum import Enum


class HubType(Enum):
    NORMAL = "normal"
    START = "start"
    END = "end"


class ZoneType(Enum):
    NORMAL = "normal"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"
    PRIORITY = "priority"


class Hub(BaseModel):
    name: str
    coords: tuple[int, int]
    type: HubType = HubType.NORMAL
    zone: ZoneType = ZoneType.NORMAL
    color: str | None = None
    capacity: int = Field(default=1, gt=0)
