"""Whole-file (logic) checks that run after each line is parsed."""
from itertools import chain

from src.exceptions import ParseError


def post_validation(parsed_data: dict) -> None:
    """Check the parsed map as a whole.

    Per-line checks can't catch these errors because they compare entries
    with each other. Every error is collected first, then all of them are
    reported together, sorted by line number.

    Checks:
        - ``nb_drones``, ``start_hub``, ``end_hub`` and at least one
          ``connection`` are present.
        - No two zones share the same coordinates.
        - No two zones or connections share the same name.
        - Every connection references zones that are defined.
        - No connection is declared twice (``a-b`` and ``b-a`` count as
          the same connection).
        - The start and end zones are each part of a connection.

    Args:
        parsed_data: Dict built by ``raw_parser``. Each zone and
            connection entry includes its ``line`` number.

    Raises:
        ParseError: Right away if a required key is missing. Otherwise,
            with one ``" - Line N: message"`` entry per failed check.
    """

    # All required keys must have been parsed through
    required_keys = ("nb_drones", "start_hub", "end_hub", "connection")
    missing = set(required_keys) - set(parsed_data.keys())
    if missing:
        raise ParseError("[ERROR] Missing required configs: "
                         f"'{', '.join(missing)}'")

    # List every dict instruction in parsed_data together for post-validations
    post_errors = []
    connection_items = parsed_data.get('connection', [])
    hub_items = list(chain(
        [parsed_data[item] for item in ["start_hub", "end_hub"]
         if item in parsed_data],
        parsed_data.get("hub", [])
    ))

    # Coordinates cannot be repeated
    checked_coords = {}
    for item in hub_items:
        coord = item['coordinates']
        line = item['line']
        if coord in checked_coords:
            post_errors.append((line, f"Coordinates '{coord}' already defined "
                               f"at Line {checked_coords[coord]}"))
        else:
            checked_coords[coord] = line

    # Names cannot be repeated
    checked_names = {}
    for item in chain(hub_items, connection_items):
        name = item['name']
        line = item['line']
        if name in checked_names:
            post_errors.append((line, f"Name '{name}' already defined at "
                               f"Line {checked_names[name]}"))
        else:
            checked_names[name] = line

    # Connection names must have known hub names
    sorted_connections = {}
    required_connections = set()
    hub_names = {*[n['name'] for n in hub_items]}

    for item in connection_items:
        name = item['name']
        line = item['line']
        parts = name.split("-")
        for p in parts:
            if p not in hub_names:
                post_errors.append((line, f"Connection '{name}' "
                                   f"references unknown hub '{p}'"))
            if p == parsed_data['start_hub']['name']:
                required_connections.add("start")
            if p == parsed_data['end_hub']['name']:
                required_connections.add("end")

        # Connections cannot be repeated
        pair = tuple(sorted(parts))
        if pair in sorted_connections:
            post_errors.append((line, f"Connection '{name}' is a duplicate of "
                               f"the one at Line {sorted_connections[pair]}"))
        else:
            sorted_connections[pair] = line

    # Start and end hubs must be connected
    if "start" not in required_connections:
        name = parsed_data['start_hub']['name']
        line = parsed_data['start_hub']['line']
        post_errors.append((line, f"Start hub '{name}' must be connected"))
    if "end" not in required_connections:
        name = parsed_data['end_hub']['name']
        line = parsed_data['end_hub']['line']
        post_errors.append((line, f"End hub '{name}' must be connected"))

    # Raise post pydantic errors
    if post_errors:
        post_errors.sort()
        post_error_msgs = [f" - Line {l_count}: {msg}"
                           for l_count, msg in post_errors]
        formatted_post_errors = '\n'.join(post_error_msgs)
        raise ParseError(f"{formatted_post_errors}")
