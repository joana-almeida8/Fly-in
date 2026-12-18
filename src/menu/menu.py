"""Interactive menu for choosing the map to simulate."""
from pathlib import Path
from typing import Optional

from src.menu.menu_utils import enumerate_objects, start_menu, validate_choice
from src.exceptions import MenuError
from src.utils import MAPS, ROOT


def search_dir(folder: Path) -> Optional[Path]:
    """Browse a folder until the user picks a ``.txt`` map.

    Only folders and ``.txt`` files are listed. Picking a folder opens it.

    Args:
        folder: Folder to list.

    Returns:
        Path of the chosen map, or None if the chosen path is neither a
        folder nor a ``.txt`` file.

    Raises:
        MenuError: If the folder has no maps and no subfolders, or the
            user doesn't give a valid option.
        PermissionError: If the chosen path can't be read.
    """

    all_paths = list(folder.iterdir())
    valid_paths = [p for p in all_paths if
                   p.is_dir() or (p.is_file() and p.suffix == ".txt")]
    if not valid_paths:
        raise MenuError("There are no maps available")

    chosen_path = enumerate_objects(valid_paths, folder)
    validate_choice(chosen_path)

    if chosen_path.is_file() and chosen_path.suffix == ".txt":
        return chosen_path

    elif chosen_path.is_dir():
        start_menu()
        return search_dir(chosen_path)


def select_map() -> Path:
    """Let the user choose a map file.

    Maps are browsed from the ``maps`` folder. If that folder doesn't
    exist, every ``.txt`` file under the project root is offered instead.
    If only one is found, the user just confirms it with ``y``, or exits
    the program with ``n``. Closing the input (Ctrl-D or Ctrl-C) also
    exits the program.

    Returns:
        Path of the chosen map.

    Raises:
        MenuError: If the ``maps`` folder is empty, no map is chosen, or
            the user doesn't give a valid answer.
        PermissionError: If the chosen path can't be read.
    """
    if not MAPS.is_dir():

        # There is one txt file on the program
        txt_files = [path for path in ROOT.rglob("*.txt")
                     if ".*" not in path.parts]
        if len(txt_files) == 1:
            found = txt_files[0]
            print(f"Possible map found: {found}")
            try:
                allowed_map = input("Use it as map (y) or exit (n)?")
                if allowed_map == "y":
                    validate_choice(found)
                    return found
                elif allowed_map == "n":
                    raise MenuError("No map selected.")
                else:
                    raise MenuError("No valid input.")
            except (EOFError, KeyboardInterrupt):
                raise MenuError("\nChoice Menu interrupted.")

        # There are multiple txt files on program
        else:
            start_menu()
            chosen = enumerate_objects(txt_files, ROOT)
            validate_choice(chosen)

    else:
        available_objects = list(MAPS.iterdir())
        if not available_objects:
            raise MenuError("There are no maps available.")

        start_menu()
        chosen = search_dir(MAPS)

        if not chosen:
            raise MenuError("No map selected.")

    return chosen
