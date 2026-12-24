*This project has been created as part of the 42 curriculum by seraydin.*

# Fly-in

## Description

Fly-in routes a fleet of drones through a network of hubs. The goal is to
get the last drone to the destination in as few turns as possible while
respecting zone rules and capacity limits on hubs and connections.

## Instructions

With Python 3.10+ and Make installed, run `make install` to create a virtual
environment and install Pydantic and Pygame.

Save this map as `example.txt` in the project root.

```text
nb_drones: 2
start_hub: base 0 0 [color=green]
hub: bridge 1 0 [color=blue]
end_hub: goal 2 0 [color=red]
connection: base-bridge
connection: bridge-goal
```

Run `make run MAP=example.txt`. The simulation prints one line per turn.

```text
D1-bridge
D1-goal D2-bridge
D2-goal
```

The bridge holds one drone. D2 waits at the base on turn one, then enters
the bridge on the same turn that D1 leaves.

To watch the simulation, run `.venv/bin/python main.py example.txt --visual`.
Press **Space** to advance one turn and scroll to zoom around the cursor.
The Pygame window shows drone IDs at colored hubs or midway along a connection,
so you can see which drones are waiting and which are in transit.

## Algorithm and implementation

### Calculate travel times once

`Map` stores the network as an adjacency list. Entering a restricted hub
takes two turns, while entering a normal or priority hub takes one. A route
with fewer connections can therefore take longer to fly.

`Router` uses Dijkstra’s algorithm to minimize travel time. All drones share
a goal, so one backward search gives every drone the minimum remaining time
from each reachable hub. When working backward from B to A, the router adds
the cost of entering B, since the drone will fly from A to B. It skips
blocked hubs and reports an error if the start cannot reach the goal.

### Search by hub and turn

`Scheduler` plans one drone at a time. It tracks each `(hub, turn)` pair
separately because a hub that's full on one turn may be free on the next.
In the example above, D2 can reach the bridge on turn two by waiting at
the base on turn one.

The scheduler groups states by arrival turn and processes the earliest
turn first. At each hub it tries priority neighbors first, sorts each group
by remaining travel time and considers waiting last. This ordering breaks
ties while preserving the earliest feasible arrival for the current drone.

To bound the search, the drone could always wait at the start until all
previous drones arrive, then take the fastest route through an empty network.
The scheduler skips any state where the current turn plus the minimum
remaining travel time exceeds that fallback arrival turn.

### Reserve capacity and replay the plans

The scheduler checks connection capacity on departure and hub capacity on
arrival. Both directions share a connection limit. Waiting uses a hub slot
for another turn, and the start and goal have unlimited space.

Each state stores the step that reached it. When the search reaches the goal,
the scheduler follows those steps backward, reverses the route and reserves
its slots for each turn. Once every drone has a plan, `Simulation` advances
them together. Keeping earlier plans fixed avoids searching every combination
of drone moves, but it can miss the fastest schedule for the whole fleet.

## Resources

- [Dijkstra’s algorithm](https://cp-algorithms.com/graph/dijkstra.html)
- [Pygame documentation](https://www.pygame.org/docs/)

AI helped review the subject and source code, draft this README and verify
the example output.
