"""Terminal output of the simulation."""
from src.network.graph import Hub, Zone
from src.output.colours import ColourMap
from src.pathfinding.simulation import Engine
from src.utils import clear_terminal


class Output():
    """Build and print the turn-by-turn movement log.

    Attributes:
        movements: One line per turn, listing that turn's moves separated
            by spaces.
    """

    def __init__(self):
        """Start with an empty movement log."""
        self.movements: list[str] = []

    def _print_movements(self, turn: int, delivered: int) -> None:
        """Clear the terminal, then print the movement log and totals.

        Args:
            turn: Number of turns the simulation took.
            delivered: Number of drones that reached the end zone.
        """

        clear_terminal()
        print("=== Let them fly! ===\n")
        print('\n'.join(self.movements))
        print(f"\nTotal turns: {turn}\n"
              f"All {delivered} drones delivered\n")

    @staticmethod
    def _colour_movements(id: str, hub: Hub) -> str:
        """Format one move as ``D<id>-<zone>``, with the zone name coloured.

        The zone's colour is turned into its 24-bit ANSI code through
        ``ColourMap``. Zones with no colour are printed plainly.

        Args:
            id: Drone label, such as ``D1``.
            hub: Zone the drone moves into.

        Returns:
            The formatted move.
        """
        if hub.color:
            reset = "\033[0m"
            rgb = ColourMap[hub.color.name].value
            ansi_colour = f"\033[38;2;{';'.join(map(str, rgb))}m"
            coloured = f"{id}-{ansi_colour}{hub.name}{reset}"
        else:
            coloured = f"{id}-{hub.name}"
        return coloured

    @classmethod
    def movements_output(cls, simulation: Engine) -> 'Output':
        """Replay the planned routes, then print one line per turn.

        Moves are written as ``D<id>-<zone>``, or as ``D<id>-<connection>``
        when the drone is heading to a restricted zone. Drones that don't
        move on a turn are left out of that line. While replaying, this
        updates each drone's ``current_hub`` and ``delivered``.

        Args:
            simulation: Engine in which every drone has a route.

        Returns:
            The ``Output`` holding the movement log.
        """
        output = Output()
        movements = output.movements
        drones = simulation.drones
        net = simulation.net

        current_turn = 0
        delivered: int = 0

        while not all(drone.delivered for drone in drones):
            moves = []
            current_turn += 1
            for drone in drones:
                drone_turn = next(filter(lambda t: t[0] == current_turn,
                                         drone.path), None)
                if drone_turn is None:
                    continue

                (_, next_hub, conn) = drone_turn
                if drone.current_hub != next_hub:
                    drone.current_hub = next_hub
                    if next_hub.zone == Zone.RESTRICTED:
                        assert conn is not None
                        moves.append(f"{drone.id}-{conn.name}")
                    else:
                        coloured = output._colour_movements(drone.id, next_hub)
                        moves.append(coloured)

                    if drone.current_hub is net.end:
                        drone.delivered = True
                        delivered += 1

            movements.append(' '.join(moves))

        output._print_movements(current_turn, delivered)

        return output
