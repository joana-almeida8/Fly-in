from ..map.network import Network
from ..map.drone import Drone
from .dijkstra import dijkstra
from .scheduler import scheduler


def run_simulation(network: Network, drone: Drone) -> None:
    '''Manage drone movements with dijkstra and scheduler'''
    # Initiate and number each Drone
    assert network.nb_drones is not None
    assert network.start is not None
    drones = [Drone(i+1, network.start) for i in range(network.nb_drones)]

    # Calculate each drone's path
    occupancy: dict = {'hubs': {}, 'connections': {}}
    # occupancy = {
    # 'hubs': {hub: {turn: count}},
    # 'connections': {connection: {turn: count}}
    # }
    turns = find_paths(network, drones, occupancy)
    print(turns)

    scheduler(network, drone)

    return occupancy #raw_output


def find_paths(network: Network, drones: list[Drone], occupancy: dict) -> int:
    '''Call Dijkstra for each drone and return total nb of simulation turns'''
    for drone in drones:
        drone.path = dijkstra(network, drone)
