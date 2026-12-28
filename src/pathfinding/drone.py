"""State of one drone in the simulation."""
from typing import Optional

from src.network.graph import Connection, Hub


class Drone():
    """A drone that travels from the start zone to the end zone.

    Attributes:
        id: Label used in the output, ``D<identifier>``.
        current_hub: Zone the drone is in. ``Output`` updates it while it
            replays the path.
        delivered: True once the drone reaches the end zone. ``Output``
            sets it while it replays the path.
        path: Planned steps as ``(turn, hub, connection)``. The first
            step is ``(0, start, None)``. ``hub`` is None while the drone
            is in transit towards a restricted zone. ``connection`` is set
            only on the turn the drone crosses it.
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
        self.path: list[tuple[int, Optional[Hub], Optional[Connection]]] = []
        self.nb_turns: int = 0
