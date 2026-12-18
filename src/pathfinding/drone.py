"""State of one drone in the simulation."""
from typing import Optional

from src.network.graph import Connection, Hub


class Drone():
    """A drone that travels from the start zone to the end zone.

    Attributes:
        id: Label used in the output, ``D<identifier>``.
        current_hub: Zone the drone is in.
        delivered: True once the drone reaches the end zone.
        path: Planned steps as ``(turn, hub, connection)``. The first
            step is ``(0, start, None)``. Any later step with no
            connection is a turn spent waiting in ``hub``.
        nb_turns: Turn on which the drone reaches the end zone.
    """

    def __init__(self, identifier: int, start: Hub):
        """Put a new drone in the start zone, with no path yet.

        Args:
            identifier: Drone number, starting at 1.
            start: Start zone of the network.
        """
        self.id: str = f"D{identifier}"
        self.current_hub: Hub = start
        self.delivered: bool = False
        self.path: list[tuple[int, Hub, Optional[Connection]]] = []
        self.nb_turns: int = 0
