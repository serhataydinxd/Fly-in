"""Describe the hubs and links on a map."""

from pydantic import BaseModel, Field

from hub import Hub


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
                (name,) = connection
                self.adjacency[name].append(self.hubs[name])
                continue
            first, second = connection
            self.adjacency[first].append(self.hubs[second])
            self.adjacency[second].append(self.hubs[first])
