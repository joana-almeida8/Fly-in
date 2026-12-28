"""Pydantic models that check one line of a map file."""
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from src.enums import Zone


class HubMetas(BaseModel):
    """Checked zone metadata (``[color=... zone=... max_drones=...]``).

    Attributes:
        color: Colour name in upper case, used for display. None if not
            given.
        zone: Zone type. Defaults to ``Zone.NORMAL``.
        max_drones: Number of drones the zone can hold at the same time.
            Must be greater than 0.
    """

    color: Optional[str] = Field(default=None)
    zone: Optional[Zone] = Field(default=Zone.NORMAL)
    max_drones: Optional[int] = Field(default=1, gt=0)

    @model_validator(mode="before")
    @classmethod
    def metahub_to_dict(cls, metadata_str: Any) -> dict[str, Any]:
        """Turn the raw zone metadata string into a dict.

        This runs before the fields are checked, so Pydantic gets a dict
        it can check one field at a time.

        Args:
            metadata_str: Raw metadata, brackets included, or an empty
                value if the line has no metadata.

        Returns:
            Each allowed metadata key mapped to its raw string value.

        Raises:
            ValueError: If the string is badly formatted, or a key is
                unknown or repeated.
        """
        allowed_keys = ["color", "zone", "max_drones"]
        return _metadata_validation(metadata_str, allowed_keys)

    @field_validator('color', mode="before")
    @classmethod
    def colour_validation(cls, color: Optional[str]) -> Optional[str]:
        """Turn the colour to upper case so it matches ``ColourMap`` names.

        This runs before the field is validated, so ``Red`` and ``red``
        give the same value. Any single word is accepted here: the
        renderer decides how to show it.

        Args:
            color: Raw colour value from the metadata, or None.

        Returns:
            The colour in upper case, or the value unchanged if it isn't a
            string.
        """
        if isinstance(color, str):
            return color.upper()
        return color


class ConnMetas(BaseModel):
    """Checked connection metadata (``[max_link_capacity=...]``).

    Attributes:
        max_link_capacity: Number of drones that can use the connection
            at the same time. Must be greater than 0.
    """

    max_link_capacity: Optional[int] = Field(default=1, gt=0)

    @model_validator(mode="before")
    @classmethod
    def metahub_to_dict(cls, metadata_str: Any) -> dict[str, Any]:
        """Turn the raw connection metadata string into a dict.

        Args:
            metadata_str: Raw metadata, brackets included, or an empty
                value if the line has no metadata.

        Returns:
            Each allowed metadata key mapped to its raw string value.

        Raises:
            ValueError: If the string is badly formatted, or a key is
                unknown or repeated.
        """
        allowed_keys = ["max_link_capacity"]
        return _metadata_validation(metadata_str, allowed_keys)


class LineParser(BaseModel):
    """Checked content of one zone line or connection line.

    A line has the form ``<key>: <name> [<x> <y>] [metadata]``. Zone lines
    (``start_hub``, ``end_hub``, ``hub``) set ``x``, ``y`` and
    ``metadata_hub``. Connection lines set only ``metadata_conn``.

    Attributes:
        key: Line keyword, in lowercase.
        name: Zone name, or ``<zone1>-<zone2>`` for a connection.
        x: X coordinate (zones only).
        y: Y coordinate (zones only).
        metadata_hub: Zone metadata, if the line is a zone.
        metadata_conn: Connection metadata, if the line is a connection.
    """

    key: str
    name: str
    x: Optional[int] = Field(default=None)
    y: Optional[int] = Field(default=None)
    metadata_hub: Optional[HubMetas] = None
    metadata_conn: Optional[ConnMetas] = None

    @model_validator(mode="before")
    @classmethod
    def parse_to_dict(cls, line: Any) -> Any:
        """Split a raw line into the fields the model expects.

        This runs before the fields are checked. Values that aren't
        strings are returned unchanged, so the model can still be built
        from a dict.

        Args:
            line: Line from the map file, with comments removed.

        Returns:
            Dict with ``key`` and ``name``, plus ``x``, ``y`` and the raw
            metadata string for zones, or the raw metadata string alone
            for connections.

        Raises:
            ValueError: If the line has no ``:`` or no value, has
                metadata with nothing before it, has metadata outside
                brackets, or has the wrong number of fields for its key.
                Pydantic collects it into a ``ValidationError``.
        """

        if not isinstance(line, str):
            return line

        # Split keys and values by ':'
        if ':' not in line:
            raise ValueError(f"Formatting error on line '{line}'")

        l_key, l_val = line.split(':', 1)
        l_key = l_key.lower().strip()
        l_val = l_val.strip()

        # Raise error if val is missing
        if not l_val:
            raise ValueError(f"{l_key} has missing values")

        # If metadata exists, remove it and add it to metadata_str
        metadata_str = ""
        if "[" in l_val:
            fields, metas_str = l_val.split('[', 1)
            if not fields.strip():
                raise ValueError(f"{l_key} has missing coordinates")
            metadata_str = "[" + metas_str
            parts = fields.split()
        else:
            parts = l_val.split()

        if "=" in parts[-1]:
            raise ValueError("Metadata must be wrapped in '[]' brackets")

        # Split values of key 'connection'
        if l_key == "connection":
            if not parts:
                raise ValueError("Connection has missing name")
            elif len(parts) > 1:
                raise ValueError("Unidentified values after connection name")
            if len(parts) == 1 and parts[0].count("-") != 1:
                raise ValueError("Connection name must have one '-' "
                                 "separating hub names")
            return {
                "key": l_key,
                "name": parts[0],
                "metadata_conn": metadata_str
            }

        # Return hubs values
        if len(parts) < 3:
            raise ValueError("Hubs require name and two coordinates")
        elif len(parts) > 3:
            raise ValueError("Unidentified values after coordinates")
        return {
            "key": l_key,
            "name": parts[0],
            "x": parts[1],
            "y": parts[2],
            "metadata_hub": metadata_str
        }

    @model_validator(mode="after")
    def post_validator(self) -> 'LineParser':
        """Check the name rules that depend on the line's key.

        Zone names can't contain dashes. Connection names need a dash to
        separate the two zone names.

        Returns:
            The checked model.

        Raises:
            ValueError: With every name error found on the line.
        """
        errors = []

        # Hubs name syntax
        if self.key in ["start_hub", "end_hub", "hub"]:
            if "-" in self.name:
                errors.append("Hub names cannot have dashes")

        # Connection syntax forbids dashes; <name>-<name>
        elif self.key == "connection":
            if "-" not in self.name:
                errors.append("Connection names must have '-' "
                              "separating hub names")

        if errors:
            raise ValueError("\n".join(errors))

        return self


def _metadata_validation(metadata_str: str,
                         allowed_keys: list[str]) -> dict[str, str]:
    """Check a metadata string in brackets and turn it into a dict.

    Args:
        metadata_str: Raw metadata such as ``"[zone=normal color=red]"``.
            An empty or non-string value gives an empty dict.
        allowed_keys: Keys this kind of line accepts.

    Returns:
        Each metadata key mapped to its raw string value.

    Raises:
        ValueError: If the brackets are missing, a tag isn't in
            ``key=value`` form, a key is repeated, or a key isn't allowed.
    """
    if not metadata_str or not isinstance(metadata_str, str):
        return {}

    # Validate format and remove []
    if metadata_str:
        if not (metadata_str.startswith('[') and
                metadata_str.endswith(']')):
            raise ValueError("Metadata must be inside '[]' brackets")
        metadata_str = metadata_str.strip('[]')

    metadict = {}
    invalid_keys = []
    for m in metadata_str.split():
        if "=" not in m:
            raise ValueError(f"Invalid metadata format in '{m}'")
        key, val = m.split("=", 1)
        if key not in allowed_keys:
            invalid_keys.append(key)
            continue
        if key in metadict:
            raise ValueError("Metadata cannot have duplicate instructions")
        metadict[key] = val

    if invalid_keys:
        raise ValueError("Unknown metadata detected: "
                         f"'{', '.join(invalid_keys)}'")

    return metadict
