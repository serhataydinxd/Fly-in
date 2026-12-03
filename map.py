from pydantic import ValidationError, Field, BaseModel
from enum import Enum


class HubType(Enum):
    NORMAL = "normal"
    START = "start"
    END = "end"


class Hub(BaseModel):
    name: str
    mode: HubType = HubType.NORMAL


class Map:
    start_hub
