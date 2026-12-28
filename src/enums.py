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


class ColourMap(Enum):
    """Display colours the terminal output can show.

    Each value is an ``(r, g, b)`` tuple, turned into a 24-bit ANSI colour
    code by the renderer. A map colour is matched by member name: the
    parser stores colours in upper case, so ``color=red`` matches ``RED``.
    """

    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    RED = (255, 0, 0)
    GREEN = (0, 128, 0)
    BLUE = (0, 0, 255)
    YELLOW = (255, 255, 0)
    MAROON = (128, 0, 0)
    ORANGE = (255, 165, 0)
    PURPLE = (128, 0, 128)
    GRAY = (128, 128, 128)
    CYAN = (0, 255, 255)
    BROWN = (165, 42, 42)
    LIME = (0, 255, 0)
    MAGENTA = (255, 0, 255)
    GOLD = (255, 215, 0)
    DARKRED = (139, 0, 0)
    CRIMSON = (220, 20, 60)
    VIOLET = (238, 130, 238)
    SILVER = (192, 192, 192)
    GAINSBORO = (220, 220, 220)
    TOMATO = (255, 99, 71)
    GOLDENROD = (218, 165, 32)
    ROYALBLUE = (65, 105, 225)
