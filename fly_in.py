import sys
from src.parse.raw_parser import raw_parser
from src.map.network import Network
from src.pathfinding.simulation import run_simulation
from src.pathfinding.output import format_output


def fly_in() -> None:
    # Args check
    if len(sys.argv) < 2:
        print("Missing config file argument")
    elif len(sys.argv) > 2:
        print("Too many arguments")

    # Parser
    try:
        data = raw_parser(sys.argv[1])
    except (ValueError, KeyError, TypeError, FileNotFoundError) as error:
        print(f"\nParsing error(s) detected:\n{error}\n")
        sys.exit(1)

    # Structure parsed_data
    try:
        network = Network.sort_data(data)
    except ValueError as error:
        print(f"{error}")
        sys.exit(1)

    # Run simulation
    raw_output = run_simulation(network)

    # Output file
    formatted_output = format_output(raw_output)
    print("=== Simulation Output ===\n" + formatted_output + 
          "\n=== Simulation Output ===\n")

    # Display graphics


if __name__ == "__main__":
    fly_in()
