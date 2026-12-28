"""Parser entry point: reads a map file into a checked dict."""
from pathlib import Path
from itertools import chain
from typing import Any

from pydantic import ValidationError
from src.exceptions import ParseError
from .pydantics import LineParser


class Parser():
    """Read a map file into a checked dict.

    Use one ``Parser`` per file: the error lists and the line count
    belong to the file being parsed.

    Attributes:
        line_count: Number of the line being read.
        nb_drones_msg: True once the "must start with 'nb_drones'" error
            has been recorded, so it is reported only once.
        invalid_keys: ``(line, message)`` for unknown or repeated keys.
        pydantic_errors: ``(line, message)`` for lines that fail format
            checks.
        post_errors: ``(line, message)`` for errors found by
            ``_post_validation``.
    """

    def __init__(self) -> None:
        """Initialize lists to collect errors during parsing."""
        self._parsed_data: dict[str, Any] = {}
        self.line_count: int = 0
        self.nb_drones_msg: bool = False
        self.invalid_keys: list[tuple[int, str]] = []
        self.pydantic_errors: list[tuple[int, str]] = []
        self.post_errors: list[tuple[int, str]] = []

    def _post_validation(self, parsed_data: dict[str, Any]) -> None:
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
            parsed_data: Dict built by ``parse_data``. Each zone and
                connection entry includes its ``line`` number.

        Raises:
            ParseError: Right away if a required key is missing. Otherwise,
                with one ``" - Line N: message"`` line per failed check.
        """

        # All required keys must have been parsed through
        required_keys = ("nb_drones", "start_hub", "end_hub", "connection")
        missing = set(required_keys) - set(parsed_data.keys())
        if missing:
            raise ParseError(" - Missing required configs: "
                             f"'{', '.join(missing)}'")

        # List every dict instruction in parsed_data together for
        # post-validations
        connection_items = parsed_data.get('connection', [])
        hub_items = list(chain(
            [parsed_data[item] for item in ["start_hub", "end_hub"]
             if item in parsed_data],
            parsed_data.get("hub", [])
        ))

        # Coordinates cannot be repeated
        checked_coords: dict[tuple[int, int], int] = {}
        for item in hub_items:
            coord = item['coordinates']
            line = item['line']
            if coord in checked_coords:
                self.post_errors.append((line, f"Coordinates '{coord}' "
                                         "already defined at Line "
                                         f"{checked_coords[coord]}"))
            else:
                checked_coords[coord] = line

        # Names cannot be repeated
        checked_names: dict[str, int] = {}
        for item in chain(hub_items, connection_items):
            name = item['name']
            line = item['line']
            if name in checked_names:
                self.post_errors.append((line, f"Name '{name}' already "
                                         "defined at Line "
                                         f"{checked_names[name]}"))
            else:
                checked_names[name] = line

        # Connection names must have known hub names
        sorted_connections: dict[tuple[str, str], int] = {}
        required_connections: set[str] = set()
        hub_names: set[str] = {*[n['name'] for n in hub_items]}

        for item in connection_items:
            name = item['name']
            line = item['line']
            parts = name.split("-")
            for p in parts:
                if p not in hub_names:
                    self.post_errors.append((line, f"Connection '{name}' "
                                             f"references unknown hub '{p}'"))
                if p == parsed_data['start_hub']['name']:
                    required_connections.add("start")
                if p == parsed_data['end_hub']['name']:
                    required_connections.add("end")

            # Connections cannot be repeated
            pair = tuple(sorted(parts))
            if pair in sorted_connections:
                self.post_errors.append((line, f"Connection '{name}' is a "
                                         "duplicate of the one at Line "
                                         f"{sorted_connections[pair]}"))
            else:
                sorted_connections[pair] = line

        # Start and end hubs must be connected
        if "start" not in required_connections:
            name = parsed_data['start_hub']['name']
            line = parsed_data['start_hub']['line']
            self.post_errors.append((line, f"Start hub '{name}' must be "
                                     "connected"))
        if "end" not in required_connections:
            name = parsed_data['end_hub']['name']
            line = parsed_data['end_hub']['line']
            self.post_errors.append((line, f"End hub '{name}' must be "
                                     "connected"))

        # Raise post pydantic errors
        if self.post_errors:
            self.post_errors.sort()
            post_error_msgs = [f" - Line {l_count}: {msg}"
                               for l_count, msg in self.post_errors]
            formatted_post_errors = '\n'.join(post_error_msgs)
            raise ParseError(f"{formatted_post_errors}")

    def parse_data(self, config_file: Path) -> dict[str, Any]:
        """Parse a map file into a dict of checked settings.

        The checks run in two tiers:

        1. Format: blank lines and lines starting with ``#`` are skipped,
        ``nb_drones`` must come first, every key must be known, and each
        zone or connection line is checked by ``LineParser``. Errors are
        collected so they can be reported together.
        2. Logic: once every line is valid, ``_post_validation`` checks the
        file as a whole.

        A ``#`` later in a line is not a comment, because zone names may
        contain it.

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
                ``" - Line N: message"`` line per error, sorted by line.
                Also raised right away if the file isn't valid UTF-8.
        """

        # Get raw_data from the input file
        try:
            with open(config_file, 'r') as file:
                for line in file:
                    # Count line for error reference
                    self.line_count += 1

                    # Ignore empty or comment lines
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    # if "#" in line:
                    #     line = line.split("#")[0]

                    # Split keys and values by ':'
                    if ':' not in line:
                        self.pydantic_errors.append((self.line_count, "Invalid"
                                                    " format, missing ':'"))
                        continue

                    key, val = line.split(':', 1)
                    key = key.lower()

                    # nb_drones must be added first
                    if "nb_drones" not in self._parsed_data.keys():
                        if key != "nb_drones" and not self.nb_drones_msg:
                            self.pydantic_errors.append((
                                self.line_count,
                                "Input file must start with 'nb_drones'"))
                            self.nb_drones_msg = True
                        if key == "nb_drones":
                            try:
                                value = int(val.strip())
                                if value <= 0:
                                    self.pydantic_errors.append((
                                        self.line_count,
                                        f"'{key}' value must be bigger "
                                        "than 0"))
                                self._parsed_data[key] = value
                            except ValueError:
                                self.pydantic_errors.append((
                                    self.line_count,
                                    f"'{key}' value must be a "
                                    "positive integer"))
                                self.nb_drones_msg = True
                            continue

                    # There can only be one start and end hub
                    if key in ["start_hub", "end_hub", "nb_drones"]\
                            and key in self._parsed_data:
                        self.invalid_keys.append((self.line_count,
                                                  "There can only be one "
                                                  f"'{key}'"))
                        continue

                    # Append all invalid keys
                    valid_keys = ["start_hub", "end_hub", "hub", "connection"]
                    if key not in valid_keys:
                        self.invalid_keys.append((self.line_count,
                                                  f"Unknown key: '{key}'"))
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
                            if "nb_drones" in self._parsed_data:
                                metadata['max_drones'] = \
                                    self._parsed_data["nb_drones"]
                            else:
                                continue

                            # Add start and end hubs to parsed_data
                            self._parsed_data[key] = {
                                'name': data.name,
                                'coordinates': (data.x, data.y),
                                **metadata,
                                'line': self.line_count
                            }

                        else:
                            # Add hub and connection structure to parsed data
                            self._parsed_data.setdefault(key, [])

                            # Append hub info
                            if key == "hub":
                                self._parsed_data[key].append(
                                    {
                                        'name': data.name,
                                        'coordinates': (data.x, data.y),
                                        **metadata,
                                        'line': self.line_count
                                    }
                                )
                            # Append connection info
                            elif key == "connection":
                                self._parsed_data[key].append(
                                    {
                                        'name': data.name,
                                        **metadata,
                                        'line': self.line_count
                                    }
                                )

                    # Append all errors from pydantic validation to a list
                    except ValidationError as e:
                        for error in e.errors():
                            if "error, " in error['msg']:
                                error['msg'] = error['msg'].split(", ")[1]
                            self.pydantic_errors.append((self.line_count,
                                                        error['msg']))

        except UnicodeDecodeError:
            raise ParseError(f" - {config_file} is not a valid UTF-8 "
                             "text file")

        # Raise any errors from pydantic validation
        all_errors = sorted(self.pydantic_errors + self.invalid_keys)
        if all_errors:
            formatted_errors = '\n'.join(f" - Line {line}: {msg}"
                                         for line, msg in all_errors)
            raise ParseError(formatted_errors)

        self._post_validation(self._parsed_data)

        return self._parsed_data
