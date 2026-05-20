from ..map.network import Network
from ..map.drone import Drone
from .dijkstra import dijkstra
from .scheduler import scheduler


def run_simulation(network: Network, drone: Drone) -> None:
    '''Manage drone movements with dijkstra and scheduler'''
    assert network.nb_drones is not None
    assert network.start is not None
    drones = [Drone(i+1, network.start) for i in range(network.nb_drones)]

    for drone in drones:
        drone.path = dijkstra(network, drone)

    return scheduler(network, drone)
