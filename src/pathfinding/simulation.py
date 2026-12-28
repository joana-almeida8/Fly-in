"""Pathfinding engine that plans a route for each drone."""
import heapq
from typing import Optional

from src.exceptions import SimulationError
from src.enums import Zone
from src.network.graph import Connection, Hub, Network
from src.pathfinding.drone import Drone
from src.pathfinding.occupancy import Occupancy

ZONE_COST = {Zone.PRIORITY: 1, Zone.NORMAL: 1, Zone.RESTRICTED: 2}
ZONE_PRIORITY = {Zone.PRIORITY: 0, Zone.NORMAL: 1, Zone.RESTRICTED: 2}


class Engine():
    """Plan a route through the network for every drone.

    Drones are planned one at a time. Each route avoids the zones and
    connections that earlier drones already reserved in ``occupancy``.

    Attributes:
        drones: Drones of the simulation, in planning order.
        net: Network the drones travel through.
        occupancy: Reservations made by the drones planned so far.
    """

    def __init__(self, network: Network) -> None:
        """Create an engine with no drones and no reservations.

        Args:
            network: Network the drones travel through.
        """
        self.drones: list[Drone] = []
        self.net = network
        self.occupancy = Occupancy()

    def _dijkstra(self, drone: Drone) -> list[tuple[int, Optional[Hub],
                                              Optional[Connection]]]:
        """Find the earliest free route for one drone.

        This is Dijkstra over ``(hub, turn)`` states, so the same hub can
        be reached again on a later turn. From each state the drone can
        move to a neighbour (1 turn, or 2 for a restricted zone) or wait
        one turn where it is. A move is allowed only if the destination
        has room on the arrival turn and the connection has room on the
        turn after the drone leaves. States are ranked by turn, then by
        priority cost (priority zones first, restricted zones last).

        States at or after a search limit are not expanded. The limit is
        the last turn already reserved by an earlier drone, plus
        ``2 * len(hubs) + 1``: after that turn the network is empty, and
        a path through every hub and into the end zone takes at most
        ``2 * (len(hubs) + 1)`` turns.

        Args:
            drone: Drone to route. If a route is found, its ``nb_turns``
                is set to the turn it reaches the end zone.

        Returns:
            Steps from the start zone to the end zone, as
            ``(turn, hub, connection)``, starting with
            ``(0, start, None)``. A step uses a connection only on the
            turn the drone crosses it:

            - ``(t, hub, conn)``: 1-turn move into ``hub``.
            - ``(t, None, conn)``: in transit towards a restricted zone.
            - ``(t, hub, None)``: arrival after a transit, or a wait.

            Empty if the search runs out of states.
        """
        assert self.net.start is not None
        assert self.net.end is not None
        start = self.net.start
        end = self.net.end

        # (turn, priority cost, counter, hub)
        heap: list[tuple[int, int, int, Hub]] = [(0, 0, 0, start)]

        # Best priority cost for each (hub, turn)
        costs: dict[tuple[Hub, int], int] = {(start, 0): 0}

        # Previous state and action used to reach each state.
        # (previous hub, previous turn, connection)
        previous: dict[tuple[Hub, int], tuple[tuple[Hub, int],
                       Optional[Connection]]] = {}
        visited: set[tuple[Hub, int]] = set()
        counter: int = 0
        max_turns = (len(self.net.hubs) * 2) + 1

        # Set the search limit based on existing occupations.
        for occupied in self.occupancy.hub_occupancy.values():
            if occupied:
                max_turns = max(max_turns,
                                max(occupied) + len(self.net.hubs) * 2 + 1)

        for occupied in self.occupancy.conn_occupancy.values():
            if occupied:
                max_turns = max(max_turns,
                                max(occupied) + len(self.net.hubs) * 2 + 1)

        while heap:
            turns, priority_cost, _, current_hub = heapq.heappop(heap)
            current_state = (current_hub, turns)

            # Ignore outdated heap entries
            if current_state in visited:
                continue
            visited.add(current_state)

        ##################################

            # Is the drone at the end_hub?
            if current_hub is end:
                path: list[tuple[int, Optional[Hub],
                                 Optional[Connection]]] = []
                while current_state != (start, 0):
                    hub, turn = current_state[0], current_state[1]
                    prev_state, conn = previous[current_state]
                    prev_turn = prev_state[1]
                    if prev_turn + 2 == turn:
                        path.append((turn - 1, None, conn))
                        conn = None
                    path.append((turn, hub, conn))
                    current_state = prev_state
                path.append((0, start, None))
                path.reverse()
                drone.nb_turns = turns
                return path

        ##################################

            # Stop searching if the drone has already taken too many turns.
            if turns >= max_turns:
                continue

            # Try moving to a neighbouring hub.
            for neighbour, conn in current_hub.neighbours:

                # Check neighbour and connection availability.
                arrival_turn = turns + ZONE_COST[neighbour.zone]
                conn_turn = turns + 1
                if not self.occupancy.check_occupancy(arrival_turn, conn_turn,
                                                      neighbour, conn):
                    continue

                # Update the cost and previous state if this is a better path.
                neighbour_state = (neighbour, arrival_turn)
                new_priority = priority_cost + ZONE_PRIORITY[neighbour.zone]
                if new_priority < costs.get(neighbour_state, float("inf")):
                    costs[neighbour_state] = new_priority
                    previous[neighbour_state] = (current_state, conn)
                    counter += 1
                    heapq.heappush(heap,
                                   (arrival_turn, new_priority,
                                    counter, neighbour))

            # Try waiting at the current hub for one turn.
            arrival_turn = turns + 1
            current_state_next = (current_hub, arrival_turn)
            if self.occupancy.hub_is_available(arrival_turn, current_hub):
                if priority_cost < costs.get(current_state_next, float("inf")):
                    costs[current_state_next] = priority_cost
                    previous[current_state_next] = (current_state, None)
                    counter += 1
                    heapq.heappush(heap,
                                   (arrival_turn, priority_cost,
                                    counter, current_hub))

        return []

    @classmethod
    def run_simulation(cls, network: Network) -> 'Engine':
        """Create the drones and plan a route for each one.

        Each route is reserved in ``occupancy`` before the next drone is
        planned. Every step reserves its zone and its connection, if it
        has them, on the step's turn.

        Args:
            network: Network the drones travel through.

        Returns:
            Engine holding the routed drones.

        Raises:
            SimulationError: If one or more drones have no valid route.
        """
        # Initiate and number each Drone
        engine = Engine(network)
        assert engine.net.nb_drones is not None
        assert engine.net.start is not None
        engine.drones = [Drone(i+1, engine.net.start)
                         for i in range(engine.net.nb_drones)]

        # Find paths
        invalid_paths = list()
        for drone in engine.drones:
            drone.path = engine._dijkstra(drone)
            if not drone.path:
                invalid_paths.append(drone.id)
                continue

            # Reserve conn and destination hub on arrival.
            for turn, hub, conn in drone.path:
                engine.occupancy.occupy(turn, hub, conn, drone)

        if invalid_paths:
            raise SimulationError(f"Drones {', '.join(invalid_paths)} "
                                  "have no valid path.\n")

        return engine
