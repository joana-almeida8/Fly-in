"""Interactive menu for choosing the map to simulate."""
from pathlib import Path
from typing import Optional

from src.menu.menu_utils import MenuUtils
from src.exceptions import MenuError
from src.utils import MAPS, ROOT


class Menu():
    """Interactive menu for choosing the map to simulate."""

    def __init__(self) -> None:
        """Initialize the Menu class."""
        self.maps = MAPS
        self.root = ROOT
        self.utils = MenuUtils()

    def _search_dir(self, folder: Path) -> Optional[Path]:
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

        chosen_path = self.utils.enumerate_objects(valid_paths, folder)
        self.utils.validate_choice(chosen_path)

        if chosen_path.is_file() and chosen_path.suffix == ".txt":
            return chosen_path

        elif chosen_path.is_dir():
            self.utils.start_menu()
            return self._search_dir(chosen_path)

        return None

    def select_map(self) -> Path:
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
        if not self.maps.is_dir():

            # There is one txt file on the program
            txt_files = [path for path in self.root.rglob("*.txt")
                         if ".*" not in path.parts]
            if len(txt_files) == 1:
                found = txt_files[0]
                print(f"Possible map found: {found}")
                try:
                    allowed_map = input("Use it as map (y) or exit (n)?")
                    if allowed_map == "y":
                        self.utils.validate_choice(found)
                        return found
                    elif allowed_map == "n":
                        raise MenuError("No map selected.")
                    else:
                        raise MenuError("No valid input.")
                except (EOFError, KeyboardInterrupt):
                    raise MenuError("\nChoice Menu interrupted.")

            # There are multiple txt files on program
            else:
                self.utils.start_menu()
                chosen = self.utils.enumerate_objects(txt_files, self.root)
                self.utils.validate_choice(chosen)
                return chosen

        else:
            available_objects = list(self.maps.iterdir())
            if not available_objects:
                raise MenuError("There are no maps available.")

            self.utils.start_menu()
            choice = self._search_dir(self.maps)
            if not choice:
                raise MenuError("No map selected.")

        return choice
