*This project has been created as part of the 42 curriculum by jreis-de.*

# Fly-in
Fly-in is a drone delivery network simulation. It reads a map of zones (hubs) and connections, plans a route for every drone from the start zone to the end zone, and prints the drones' movements turn by turn. The goal is to deliver every drone in as few turns as possible while respecting zone types, zone capacities and connection capacities.

## Description
The program runs as a pipeline. Each stage has its own package and its own exception type:

| Stage | Package | Job | Error |
|---|---|---|---|
| Menu | `src/menu` | Let the user pick a map from `maps/` | `MenuError` |
| Parser | `src/parse` | Turn the map file into checked data | `ParseError` |
| Network | `src/network` | Build the graph of hubs and connections | `NetworkError` |
| Engine | `src/pathfinding` | Plan a route for every drone | `SimulationError` |
| Output | `src/output` | Print the movements, turn by turn | `OutputError` |

Every exception derives from `FlyInError`. `fly_in.py` catches them and prints a clear message instead of a traceback.

### The Parser Engine
The parser doesn't stop at the first mistake. It reads the whole file, collects every error, and reports them together, sorted by line number.

The checks run in two tiers:
- **Tier 1 (Format)**: each line is checked on its own with Pydantic. Examples: missing colons, wrong value types, unknown keys or metadata, metadata outside `[...]`, invalid zone types, and capacities that aren't positive integers. `nb_drones` must be the first instruction.
- **Tier 2 (Logic)**: the file is checked as a whole. Examples: duplicate names or coordinates, connections to unknown hubs, duplicate connections (`a-b` and `b-a` are the same), and start or end hubs with no connection.

If any check fails, the parser raises a `ParseError` that lists every issue.

### Network
The parsed data becomes a `Network` of `Hub` and `Connection` objects. Each hub keeps its list of neighbours. A blocked zone is never added as a neighbour, so pathfinding never has to check for it. Before the simulation starts, a depth-first search confirms that the end zone can be reached from the start zone.

## Algorithm
The engine uses **prioritized planning over time**:

1. Drones are planned one at a time, in ID order.
2. Each drone's route comes from a Dijkstra search over **(hub, turn)** states. The same hub can be visited at different turns, which is what allows a drone to wait. From each state, a drone can:
   - move to a neighbour: 1 turn for a normal or priority zone, 2 turns for a restricted zone;
   - wait one turn where it is.
3. States are ranked by turn first, then by a priority cost: priority zones cost 0, normal zones 1, and restricted zones 2. Between two routes that arrive on the same turn, the one through priority zones wins.
4. Once a drone's route is found, it is written into a **reservation table** (`Occupancy`) that records which drones are in each hub and on each connection, turn by turn. Later drones only use space that is still free, so no two drones can conflict.

Because the start zone has no capacity limit, a drone can always wait there until the drones ahead of it clear the way.

## Instructions
Requirements: Python 3.10 or later.

```sh
make install   # create venv/ and install pydantic, pygame-ce, flake8 and mypy
make run       # start the program
make debug     # run it under pdb
make lint      # flake8 + mypy with the subject's flags
make clean     # remove __pycache__ and .mypy_cache
```

`make run` opens a menu that lists the folders and `.txt` maps in `maps/`. Enter a number to open a folder or choose a map, or `0` to go back. To test your own map, put it in `maps/` (or a subfolder).

### Map format
```
nb_drones: 2
start_hub: start 0 0 [color=green]
hub: waypoint1 1 0 [color=blue]
end_hub: goal 3 0 [color=red]
connection: start-waypoint1
connection: waypoint1-goal [max_link_capacity=2]
```
Zone metadata: `zone=normal|blocked|restricted|priority`, `color=<word>`, `max_drones=<n>`. Connection metadata: `max_link_capacity=<n>`. Lines that start with `#` are comments.

## Example
Input (`maps/easy/01_linear_path.txt`):
```
nb_drones: 2

start_hub: start 0 0 [color=green]
hub: waypoint1 1 0 [color=blue]
hub: waypoint2 2 0 [color=blue]
end_hub: goal 3 0 [color=red]

connection: start-waypoint1
connection: waypoint1-waypoint2
connection: waypoint2-goal
```

Output:
```
=== Let them fly! ===

D1-waypoint1
D1-waypoint2 D2-waypoint1
D1-goal D2-waypoint2
D2-goal

Total turns: 4
All 2 drones delivered
```
Each line is one turn. A move is written `D<id>-<zone>`, or `D<id>-<connection>` while a drone is flying toward a restricted zone. Drones that don't move on a turn aren't listed.

## Visual representation
- **Coloured moves**: each zone name in the output is printed in the colour set in the map (`color=...`), so you can follow drones across the network at a glance.
- **Error screen**: when something goes wrong, the program clears the terminal and shows the error under a banana peel drawing, separate from the normal output.
- A graphical view with pygame is in progress.

## Resources
The following resources were used for this project:
- **Grokking Algorithms**, by Aditya Y. Bhargava
- **[Pydantic docs](https://pydantic.dev/docs/validation/latest/concepts/models/)**
- **[Python os Module vs. pathlib](https://www.datacamp.com/tutorial/comprehensive-tutorial-on-using-pathlib-in-python-for-file-system-manipulation)**, by DataCamp
- **[Python Tutorial: UV - A Faster, All-in-One Package Manager to Replace Pip and Venv](https://www.youtube.com/watch?v=AMdG7IjgSPM)**, by Corey Schafer

### Use of AI
Claude (Anthropic) was used to:
- review the project structure and point out bugs and mismatches with the subject;
- write and update the docstrings and this README.

All program code was written by the author.
