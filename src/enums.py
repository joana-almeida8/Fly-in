"""Enums shared by the parser, the graph and the output."""
from enum import Enum


class Zone(Enum):
    """Zone types a hub can have. The type sets the cost of moving in.

    Attributes:
        NORMAL: Default type. Moving in costs 1 turn.
        BLOCKED: Can't be entered or passed through.
        RESTRICTED: Moving in costs 2 turns.
        PRIORITY: Moving in costs 1 turn, and pathfinding prefers it.
    """

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Colour(Enum):
    """Colour names accepted in zone metadata.

    Each name has a matching ``ColourMap`` member that holds its RGB and
    ANSI values.
    """

    BLACK = "black"
    WHITE = "white"
    RED = "red"
    GREEN = "green"
    BLUE = "blue"
    YELLOW = "yellow"
    MAROON = "maroon"
    ORANGE = "orange"
    PURPLE = "purple"
    GRAY = "gray"
    CYAN = "cyan"
    BROWN = "brown"
    LIME = "lime"
    MAGENTA = "magenta"
    GOLD = "gold"
    DARKRED = "darkred"
    CRIMSON = "crimson"
    VIOLET = "violet"
    SILVER = "silver"
    GAINSBORO = "gainsboro"
    TOMATO = "tomato"
    GOLDENROD = "goldenrod"
    ROYALBLUE = "royalblue"
