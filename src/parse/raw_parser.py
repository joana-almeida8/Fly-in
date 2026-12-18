"""Parser entry point: reads a map file into a checked dict."""
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from src.exceptions import ParseError

from .post_validations import post_validation
from .pydantics import LineParser


def raw_parser(config_file: Path) -> dict[str, Any]:
    """Parse a map file into a dict of checked settings.

    The checks run in two tiers:

    1. Format: comments and blank lines are skipped, ``nb_drones`` must
       come first, every key must be known, and each zone or connection
       line is checked by ``LineParser``. Errors are collected so they can
       be reported together.
    2. Logic: once every line is valid, ``post_validation`` checks the
       file as a whole.

    Args:
        config_file: Path to the map file.

    Returns:
        Dict with ``nb_drones`` (int), ``start_hub`` and ``end_hub`` (one
        dict each), and ``hub`` and ``connection`` (lists of dicts;
        ``hub`` is absent if the map has no regular zones). Zone dicts
        hold ``name``, ``coordinates``, ``color``, ``zone``,
        ``max_drones`` and ``line``. Connection dicts hold ``name``,
        ``max_link_capacity`` and ``line``.

    Raises:
        FileNotFoundError: If ``config_file`` doesn't exist.
        ParseError: With every error found, as one
            ``" - Line N: message"`` entry per error, sorted by line.
    """

    # Get raw_data from the input file
    parsed_data = {}
    invalid_keys = []
    pydantic_errors = []
    nb_drones_msg = False
    with open(config_file, 'r') as file:
        line_count = 0
        for line in file:
            # Count line for error reference
            line_count += 1

            # Ignore empty or comment lines
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if "#" in line:
                line = line.split("#")[0]

            # Split keys and values by ':'
            if ':' not in line:
                pydantic_errors.append((line_count, "Invalid format, "
                                       "missing ':'"))
                continue

            key, val = line.split(':', 1)
            key = key.lower()

            # nb_drones must be added first
            if "nb_drones" not in parsed_data.keys():
                if key != "nb_drones" and not nb_drones_msg:
                    pydantic_errors.append((line_count, "Input file must "
                                           "start with 'nb_drones'"))
                    nb_drones_msg = True
                if key == "nb_drones":
                    try:
                        value = int(val.strip())
                        if value <= 0:
                            pydantic_errors.append((line_count, f"'{key}' "
                                                    "value must be bigger "
                                                    "than 0"))
                        else:
                            parsed_data[key] = value
                    except ValueError:
                        pydantic_errors.append((line_count, f"'{key}' value "
                                               "must be a positive integer"))
                    continue

            # There can only be one start and end hub
            if key in ["start_hub", "end_hub", "nb_drones"]\
                    and key in parsed_data:
                invalid_keys.append((line_count, " -  There can only be one "
                                     f"'{key}'"))
                continue

            # Append all invalid keys
            valid_keys = ["start_hub", "end_hub", "hub", "connection"]
            if key not in valid_keys:
                invalid_keys.append((line_count, f" - Unknown key: '{key}'"))
                continue

            try:
                # Send lines with valid keys to pydantic validation
                data = LineParser.model_validate(line)

                # Add existing metadata to metadata dict
                metadata = {}
                if data.metadata_hub:
                    metadata = data.metadata_hub.model_dump()
                elif data.metadata_conn:
                    metadata = data.metadata_conn.model_dump()

                # Max drones in start and end hubs must be >= nb_drones
                if key == "start_hub" or key == "end_hub":
                    metadata['max_drones'] = parsed_data["nb_drones"]

                    # Add start and end hubs to parsed_data
                    parsed_data[key] = {
                        'name': data.name,
                        'coordinates': (data.x, data.y),
                        **metadata,
                        'line': line_count
                    }

                else:
                    # Add hub and connection structure to parsed data
                    parsed_data.setdefault(key, [])

                    # Append hub info
                    if key == "hub":
                        parsed_data[key].append(
                            {
                                'name': data.name,
                                'coordinates': (data.x, data.y),
                                **metadata,
                                'line': line_count
                            }
                        )
                    # Append connection info
                    elif key == "connection":
                        parsed_data[key].append(
                            {
                                'name': data.name,
                                **metadata,
                                'line': line_count
                            }
                        )

            # Append all errors from pydantic validation to a list
            except ValidationError as e:
                for error in e.errors():
                    if "error, " in error['msg']:
                        error['msg'] = error['msg'].split(", ")[1]
                    pydantic_errors.append((line_count, error['msg']))

    # Raise any errors from pydantic validation
    all_errors = sorted(pydantic_errors + invalid_keys)
    if all_errors:
        formatted_errors = '\n'.join(f" - Line {line}: {msg}"
                                     for line, msg in all_errors)
        raise ParseError(formatted_errors)

    post_validation(parsed_data)

    return parsed_data
