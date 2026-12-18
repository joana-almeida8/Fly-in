"""Helpers for the interactive map menu."""
import os
from pathlib import Path

from src.exceptions import MenuError
from src.utils import MAPS, ROOT, clear_terminal


def validate_num(chosen: str, min_num: int, max_num: int) -> bool:
    """Check that a user entry is a whole number within a range.

    Args:
        chosen: Text typed by the user.
        min_num: Lowest accepted value.
        max_num: Highest accepted value.

    Returns:
        True if ``chosen`` is a whole number from ``min_num`` to
        ``max_num``, inclusive.
    """
    try:
        num = int(chosen)
        if num >= min_num and num <= max_num:
            return True

    except ValueError:
        return False
    return False


def menu_choice(objects: list[Path], min_num: int, max_num: int,
                folder: Path) -> str:
    """Print a folder's numbered options and read the user's choice.

    In subfolders of the maps folder, a ``0) Go back`` option is shown
    too.

    Args:
        objects: Files and folders to list. They're sorted in place.
        min_num: Lowest valid option.
        max_num: Highest valid option.
        folder: Folder being listed.

    Returns:
        The text typed by the user. If the input is closed (Ctrl-D) or
        interrupted (Ctrl-C), the program exits instead.
    """

    if folder != MAPS and folder != ROOT:
        min_num = 0
        print("0) Go back")

    # Enumerate all objects
    objects.sort()
    for count, path in enumerate(objects, start=1):
        if path.is_dir():
            print(f"{count}) {path.name}/")
        else:
            print(f"{count}) {path.name}")

    try:
        chosen = input(f"\nChoice ({min_num}-{max_num}): ")
    except (EOFError, KeyboardInterrupt) as error:
        raise MenuError("Choice Menu interrupted.")

    print("\n=======================\n")

    return chosen


def enumerate_objects(objects: list[Path], folder: Path) -> Path:
    """Ask the user to pick one entry. They get up to three attempts.

    Args:
        objects: Files and folders to choose from. Must not be empty.
        folder: Folder that holds ``objects``.

    Returns:
        The chosen path, or the parent of ``folder`` if the user picks
        ``0`` to go back.

    Raises:
        MenuError: If there's still no valid option after three
            attempts.
    """

    min_num = 1
    if objects[0].parent != MAPS:
        min_num = 0
    max_num = len(objects)

    # Select option
    tries = 3
    for attempt in range(tries):
        chosen = menu_choice(objects, min_num, max_num, folder)
        if validate_num(chosen, min_num, max_num):
            break
        if attempt < 2:
            start_menu()
            print(f"Please enter a valid number\n"
                  f"(Remaining attempts: {tries - attempt - 1}/3)\n")

    else:
        raise MenuError("No valid option selected.")

    if chosen == '0':
        selected = folder.parent
    else:
        selected = objects[int(chosen) - 1]

    return selected


def validate_choice(chosen: Path) -> bool:
    """Check that the chosen path can be read.

    Args:
        chosen: Path the user selected.

    Returns:
        True if the path can be read.

    Raises:
        PermissionError: If the path can't be read.
    """
    if not os.access(chosen, os.R_OK):
        raise PermissionError(f"Cannot access: {chosen}")
    return True


def start_menu() -> None:
    """Clear the terminal and print the menu title."""

    clear_terminal()
    print("\n=== Choose your map ===\n")
