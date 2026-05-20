from ..map.network import Network, Hub
from ..map.drone import Drone
import heapq


ZONE_COST = {"priority": 1, "normal": 1, "restricted": 2}
ZONE_PRIORITY = {"priority": 0, "normal": 1, "restricted": 2}

def dijkstra(net: Network, drone: Drone) -> list[Hub]:
    '''Dijkstra Algorithm to return each Drone's best path'''
    assert net.start is not None
    # Heap: (turns, priority_penalty, counter, current_turn, hub)
    heap = [(0, net.start)]       # priority queue (?) / neighbours list?
    visited: set[Hub] = set()     # closed list
    path: list[Hub] = [net.start] # open list to return

    while heap:
        cost, hub = heapq.heappop(heap)
        if ZONE_PRIORITY(hub.zone) == 0:
            ...
        if cost > ZONE_COST(hub.zone):
            continue


def get_path(visited: set) -> set[Hub]:
    ...


def print_statistic() -> None:
    '''Print statistics for efficiency tracking'''
    ...
