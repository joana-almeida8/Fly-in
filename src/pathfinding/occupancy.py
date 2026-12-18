"""Turn-by-turn reservation table for zones and connections."""
from typing import Optional

from src.network.graph import Connection, Hub
from src.pathfinding.drone import Drone


class Occupancy():
    """Track which drones use each zone and connection on each turn.

    Drones are planned one at a time. Each plan reserves its steps here,
    so drones planned later don't go over any capacity. Checking a zone
    or connection creates an empty entry for it if it has none yet.

    Attributes:
        hub_occupancy: For each hub, the drones in it on each turn.
        conn_occupancy: For each connection, the drones using it on each
            turn.
    """

    def __init__(self) -> None:
        """Start with no reservations."""
        self.hub_occupancy: dict[Hub, dict[int, list[Drone]]] = {}
        self.conn_occupancy: dict[Connection, dict[int, list[Drone]]] = {}

    def hub_is_available(self, turn: int, hub: Hub) -> bool:
        """Check whether a zone has room on a given turn.

        Args:
            turn: Turn to check.
            hub: Zone to check.

        Returns:
            True if the zone holds fewer than ``hub.max_drones`` drones.
        """
        if len(self.hub_occupancy.get(hub, {}).
               get(turn, [])) < hub.max_drones:
            return True
        return False

    def _conn_is_available(self, turn: int, conn: Connection) -> bool:
        """Check whether a connection has room on a given turn.

        Args:
            turn: Turn to check.
            conn: Connection to check.

        Returns:
            True if fewer than ``conn.max_link`` drones are using it.
        """
        if conn.max_link == len(self.conn_occupancy.get(conn, {}).
                                get(turn, [])):
            return False
        return True

    def check_occupancy(self, turn: int, conn_turn: int, hub: Hub,
                        conn: Optional[Connection]) -> bool:
        """Check whether a zone and connection are available on given turns.

        Args:
            turn: Turn to check.
            conn_turn: Turn the connection is used.
            hub: Zone to check.
            conn: Connection to check.

        Returns:
            True if the zone and connection are available.
        """
        if not self.hub_is_available(turn, hub):
            return False
        if conn is not None and not self._conn_is_available(conn_turn, conn):
            return False
        return True

    def occupy(self, turn: int, conn_turn: int, hub: Hub, 
               conn: Optional[Connection], drone: Drone) -> None:
        """Reserve a zone, and the connection used to reach it, for a drone.

        Args:
            turn: Turn of the reservation.
            hub: Zone the drone is in on that turn.
            conn_turn: Turn the drone uses the connection to reach ``hub``.
            conn: Connection used to reach ``hub``, or None if the drone
                didn't move.
            drone: Drone making the reservation.
        """
        if conn is not None:
            self.conn_occupancy.setdefault(conn, {}).\
                setdefault(conn_turn, []).append(drone)
        self.hub_occupancy.setdefault(hub, {}).setdefault(turn, [])\
            .append(drone)
