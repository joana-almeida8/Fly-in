"""Fly-in: route a fleet of drones from a start zone to an end zone.

Run it with ``make run`` (or ``python fly_in.py``) and pick a map from the
menu.
"""
import sys

from src.exceptions import (
    FlyInError,
    MenuError,
    NetworkError,
    OutputError,
    ParseError,
    SimulationError,
)
from src.menu.menu import select_map
from src.network.graph import Network
from src.output.terminal import Output
from src.parse.raw_parser import raw_parser
from src.pathfinding.simulation import Engine
from src.utils import print_error


def fly_in() -> None:
    """Run the program: choose a map, parse it, plan routes, print them.

    Each stage raises its own ``FlyInError`` subclass. All of them are
    caught here: the matching message is printed under the banana art and
    the program exits with status 1. If the user closes the menu input
    (Ctrl-D or Ctrl-C), a short message is printed instead.
    """

    try:
        chosen_map = select_map()  # Input Choice Menu
        data = raw_parser(chosen_map)  # Parser
        network = Network.sort_data(data)  # Structure parsed_data
        simulation = Engine.run_simulation(network)  # Run simulation
        Output.movements_output(simulation)  # Display Output

    except (MenuError, PermissionError) as error:
        print(f"\n\n>>> Could not load map: {error}\n"
              "Exiting the program.\n")
        sys.exit(1)

    except (ParseError, FileNotFoundError) as error:
        print_error(f">>> Ups! Parsing error(s) detected:\n - {error}\n"
                    "\nExiting the program.\n")
        sys.exit(1)

    except NetworkError as error:
        print_error(f">>> {error}")
        sys.exit(1)

    except SimulationError as error:
        print_error(f">>> Uhm, oh! The drones are not flying:\n - {error}\n"
                    "\nExiting the program.\n")
        sys.exit(1)

    except OutputError as error:
        print_error(">>> Something's not right with the output:\n"
                    "\nExiting the program.\n")
        sys.exit(1)

    except FlyInError as error:
        print_error(f">>> Something went wrong:\n - {error}\n"
                    "\nExiting the program.\n")
        sys.exit(1)


if __name__ == "__main__":
    fly_in()
