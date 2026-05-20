from ..map.network import Network, Hub


class Drone():
    '''Instatiate each drone'''
    def __init__(self, identifier: int, start: Hub):
        '''Initiate each data element of Drone'''
        self.id: str = f"D{identifier}"
        self.current_hub: Hub = start
        self.path: list[Hub] = []
        self.in_transit: bool = False
        self.transit_connection: bool = False
        self.nb_turns: int = 0
