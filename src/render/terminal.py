"""Terminal output of the simulation."""
from src.network.graph import Hub
from src.pathfinding.simulation import Engine
from src.utils import clear_terminal
from src.enums import ColourMap


class Output():
    """Build and print the turn-by-turn movement log.

    Attributes:
        movements: One line per turn, listing that turn's moves separated
            by spaces.
        rainbow_colours: ``ColourMap`` names used, in order, for each
            letter of a zone whose colour is ``rainbow``.
    """

    def __init__(self) -> None:
        """Start with an empty movement log."""
        self.movements: list[str] = []
        self.rainbow_colours: list[str] = [
            "RED", "ORANGE", "YELLOW", "LIME", "GREEN", "CYAN",
            "BLUE", "PURPLE", "MAGENTA"
        ]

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

    def _colour_movements(self, id: str, hub: Hub) -> str:
        """Format one move as ``D<id>-<zone>``, with the zone name coloured.

        The zone's colour is turned into its 24-bit ANSI code through
        ``ColourMap``. The colour ``rainbow`` gives each letter the next
        colour in ``rainbow_colours``. Zones with no colour, or with a
        colour that isn't a ``ColourMap`` name, are printed plainly.

        Args:
            id: Drone label, such as ``D1``.
            hub: Zone the drone moves into.

        Returns:
            The formatted move.
        """
        if hub.color:
            reset = "\033[0m"
            if hub.color == "RAINBOW":
                c = 0
                rainbow_coloured = ""
                for character in hub.name:
                    rgb = ColourMap[self.rainbow_colours[c]].value
                    ansi_colour = f"\033[38;2;{';'.join(map(str, rgb))}m"
                    c = (c + 1) % len(self.rainbow_colours)
                    rainbow_coloured += f"{ansi_colour}{character}"
                coloured = f"{id}-{rainbow_coloured}{reset}"
            elif hub.color not in ColourMap.__members__:
                coloured = f"{id}-{hub.name}"
            else:
                rgb = ColourMap[hub.color].value
                ansi_colour = f"\033[38;2;{';'.join(map(str, rgb))}m"
                coloured = f"{id}-{ansi_colour}{hub.name}{reset}"
        else:
            coloured = f"{id}-{hub.name}"
        return coloured

    @classmethod
    def movements_output(cls, simulation: Engine) -> 'Output':
        """Replay the planned routes, then print one line per turn.

        Moves are written as ``D<id>-<zone>``. On the first turn of a move
        into a restricted zone, the move is ``D<id>-<connection>``, and
        the zone is written on the next turn. Drones that don't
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
                if conn is not None and next_hub is None:
                    moves.append(f"{drone.id}-{conn.name}")

                if drone.current_hub != next_hub:
                    if next_hub is not None:
                        drone.current_hub = next_hub
                        coloured = output._colour_movements(drone.id, next_hub)
                        moves.append(coloured)

                    if drone.current_hub is net.end:
                        drone.delivered = True
                        delivered += 1

            movements.append(' '.join(moves))

        output._print_movements(current_turn, delivered)

        return output
