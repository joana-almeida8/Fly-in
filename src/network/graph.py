"""Graph model of the map: zones (hubs), connections and network."""
from itertools import chain
from typing import Any, Optional

from src.enums import Zone
from src.exceptions import NetworkError


class Connection():
    """A two-way link between two zones.

    Attributes:
        name: Connection name as written in the file,
            ``<zone1>-<zone2>``.
        max_link: Number of drones that can use the connection at the
            same time.
    """

    def __init__(self, raw_con: dict[str, Any]):
        """Build a connection from its parsed entry.

        Args:
            raw_con: Connection dict produced by ``Parser.parse_data``.
        """
        self.name: str = raw_con['name']
        self.max_link: int = raw_con['max_link_capacity']


class Hub():
    """A zone of the map. The start and end zones are hubs too.

    Hubs are compared and hashed by identity, so they can be used as dict
    keys.

    Attributes:
        name: Unique zone name.
        coords: ``(x, y)`` position, used for display.
        zone: Zone type. It sets the cost of moving in and whether the
            zone can be entered.
        color: Display colour from the map, in upper case, or None if
            none is given.
        max_drones: Number of drones the zone can hold at the same time.
            For the start and end zones it equals ``nb_drones``.
        neighbours: ``(hub, connection)`` pairs reachable from this zone.
            Blocked zones are never listed.
    """

    def __init__(self, raw_hub: dict[str, Any]):
        """Build a zone from its parsed entry, with no neighbours yet.

        Args:
            raw_hub: Zone dict produced by ``Parser.parse_data``.
        """
        self.name: str = raw_hub['name']
        self.coords: tuple[int, int] = raw_hub['coordinates']
        self.zone: Zone = raw_hub['zone']
        self.color: str = raw_hub['color']
        self.max_drones: int = raw_hub['max_drones']
        self.neighbours: list[tuple[Hub, Connection]] = []


class Network():
    """The full map graph that the simulation uses.

    Build it with ``Network.sort_data`` rather than the constructor.

    Attributes:
        nb_drones: Number of drones to deliver.
        start: Zone where every drone starts.
        end: Zone every drone must reach.
        hubs: Regular zones. The start and end zones aren't included.
        connections: Every connection in the map.
    """

    def __init__(self) -> None:
        """Create an empty network. ``sort_data`` fills it."""
        self.nb_drones: Optional[int] = None
        self.start: Optional[Hub] = None
        self.end: Optional[Hub] = None
        self.hubs: list[Hub] = []
        self.connections: list[Connection] = []

    @classmethod
    def sort_data(cls, parsed_data: dict[str, Any]) -> 'Network':
        """Build a connected network from parsed map data.

        Args:
            parsed_data: Dict returned by ``Parser.parse_data``.

        Returns:
            Network with each hub's neighbours filled in.

        Raises:
            NetworkError: If no path joins the start zone to the end zone
                without going through a blocked zone.
        """
        network = cls()

        # Add workable data to the network
        network.nb_drones = parsed_data['nb_drones']
        network.start = Hub(parsed_data['start_hub'])
        network.end = Hub(parsed_data['end_hub'])
        for hub in parsed_data.get('hub', []):
            network.hubs.append(Hub(hub))
        for connection in parsed_data.get('connection', []):
            network.connections.append(Connection(connection))

        # Fill neighbours lists for each hub
        network._get_neighbours()

        # Valid path check
        if not network._is_viable():
            raise NetworkError("No viable path from start to end")

        return network

    def _get_neighbours(self) -> None:
        """Fill each hub's neighbour list from the connections.

        Connections work both ways, so each one is added to both of its
        zones. The exception is a blocked zone: it's never added as a
        neighbour, because it can't be entered.
        """
        assert self.start is not None
        assert self.end is not None

        all_hubs: list[Hub] = list(chain(self.hubs, [self.start], [self.end]))
        for con in self.connections:
            parts = con.name.split("-")
            hub_a: Hub = next(filter(lambda n: n.name == parts[0], all_hubs))
            hub_b: Hub = next(filter(lambda n: n.name == parts[1], all_hubs))
            if hub_b.zone != Zone.BLOCKED:
                hub_a.neighbours.append((hub_b, con))
            if hub_a.zone != Zone.BLOCKED:
                hub_b.neighbours.append((hub_a, con))

    def _is_viable(self) -> bool:
        """Check with a depth-first search that the end zone can be reached.

        Returns:
            True if a path from the start zone to the end zone exists.
        """
        assert self.start is not None
        assert self.end is not None

        visited: set[Hub] = set()
        queue: list[Hub] = [self.start]
        while queue:
            current = queue.pop()
            if current is self.end:
                return True
            if current in visited:
                continue
            visited.add(current)
            queue.extend([hub for hub, _ in current.neighbours])
        return False
