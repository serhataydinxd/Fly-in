"""Display the drone simulation using pygame."""

import pygame

from simulation import Simulation


class Visualizer:
    """Display a simulation one turn at a time."""

    def __init__(self, simulation: Simulation) -> None:
        """Open the window and set the map origin."""
        self.simulation = simulation
        pygame.init()
        self.screen = pygame.display.set_mode((1280, 720))
        self.font = pygame.font.Font(None, 20)
        self.network = simulation.network
        self.origin = pygame.Vector2(640, 360)
        self.zoom = 1.0
        self.positions: dict[str, tuple[int, int]] = {}

    def draw_hubs(self) -> None:
        """Draw the connections and named hubs at the current zoom."""
        scale = 100 * self.zoom
        for name, hub in self.network.hubs.items():
            x, y = hub.coords
            self.positions[name] = (
                round(self.origin.x + x * scale),
                round(self.origin.y - y * scale),
            )

        for connection in self.network.connections:
            if len(connection) == 2:
                a, b = connection
                pygame.draw.line(
                    self.screen,
                    "gray",
                    self.positions[a],
                    self.positions[b],
                    3,
                )

        for name, hub in self.network.hubs.items():
            x, y = self.positions[name]
            try:
                color = pygame.Color(hub.color or "gray")
            except ValueError:
                color = pygame.Color("gray")
            pygame.draw.circle(self.screen, color, (x, y), 24)
            pygame.draw.circle(self.screen, "black", (x, y), 24, 2)
            label = self.font.render(name, True, "black", "white")
            self.screen.blit(label, label.get_rect(midbottom=(x, y - 26)))

    def draw_drones(self) -> None:
        """Group drone IDs at their hubs or along connections."""
        groups: dict[tuple[int, int], list[str]] = {}
        for drone in self.simulation.drones:
            if drone.hub is not None:
                pos = self.positions[drone.hub.name]
            elif drone.transit is not None:
                a, b = drone.transit
                x1, y1 = self.positions[a]
                x2, y2 = self.positions[b]
                pos = ((x1 + x2) // 2, (y1 + y2) // 2)
            else:
                continue
            groups.setdefault(pos, []).append(f"D{drone.id}")

        for (x, y), ids in groups.items():
            for i in range(0, len(ids), 5):
                row = " ".join(ids[i : i + 5])
                label = self.font.render(row, True, "white", "black")
                rect = label.get_rect(center=(x, y + i // 5 * 16))
                self.screen.blit(label, rect)

    def run(self) -> None:
        """Scroll to zoom and press Space to advance."""
        while True:
            turn = self.simulation.turn
            pygame.display.set_caption(f"Fly-in - Turn {turn}")
            self.screen.fill("white")
            self.draw_hubs()
            self.draw_drones()
            pygame.display.flip()

            event = pygame.event.wait()
            if event.type == pygame.QUIT:
                break
            if event.type == pygame.MOUSEWHEEL:
                mouse = pygame.Vector2(pygame.mouse.get_pos())
                new_zoom = max(0.5, min(6.0, self.zoom * 1.2**event.y))
                ratio = new_zoom / self.zoom
                self.origin = mouse + (self.origin - mouse) * ratio
                self.zoom = new_zoom
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                movement = self.simulation.step()
                if movement is not None:
                    print(movement)

        pygame.quit()
