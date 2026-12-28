"""Turn-by-turn reservation table for zones and connections."""
from typing import Optional

from src.network.graph import Connection, Hub
from src.pathfinding.drone import Drone


class Occupancy():
    """Track which drones use each zone and connection on each turn.

    Drones are planned one at a time. Each plan reserves its steps here,
    so drones planned later don't go over any capacity. Checks only read
    the table. Entries are created only when a drone makes a reservation.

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
        """Check whether a drone can use a connection to arrive in a zone.

        Args:
            turn: Turn the drone arrives in ``hub``.
            conn_turn: Turn the drone crosses the connection: the turn
                after it leaves. For a 1-turn move it equals ``turn``. For
                a 2-turn move it is the turn in between.
            hub: Zone to check on ``turn``.
            conn: Connection to check on ``conn_turn``, or None to check
                the zone only.

        Returns:
            True if the zone and the connection both have room.
        """
        if not self.hub_is_available(turn, hub):
            return False
        if conn is not None and not self._conn_is_available(conn_turn, conn):
            return False
        return True

    def occupy(self, turn: int, hub: Optional[Hub],
               conn: Optional[Connection], drone: Drone) -> None:
        """Reserve a zone and a connection for a drone on one turn.

        Args:
            turn: Turn of the reservation.
            hub: Zone the drone is in on that turn, or None if it is in
                transit.
            conn: Connection the drone crosses on that turn, or None if
                it doesn't cross one.
            drone: Drone making the reservation.
        """
        if conn is not None:
            self.conn_occupancy.setdefault(conn, {}).\
                setdefault(turn, []).append(drone)
        if hub is not None:
            self.hub_occupancy.setdefault(hub, {}).setdefault(turn, [])\
                .append(drone)
