"""Shared helpers: project paths, terminal clearing and the error screen.

The error screen shows a banana peel ASCII art above the error message.
"""
import subprocess
from pathlib import Path

YELLOW = "\033[93m"
BROWN = "\033[38;5;94m"
RESET = "\033[0m"

ROOT = Path(__file__).parent.parent
MAPS = ROOT / "maps"


def clear_terminal() -> None:
    """Clear the terminal."""
    try:
        subprocess.run(['clear'], check=False)
    except OSError:
        pass


def print_error(message: str) -> None:
    """Print the banana art and an error message.

    Args:
        message: Error text shown under the art.
    """

    banana_peel_art = fr"""{BROWN}
                  #####
                    ####
                      #{YELLOW}
                    ## ####
                  ##  ##  ##
                  #    #   #
                  #    ##  ##
                  #     #   ##
                  #      #    #
                  #           #
                  #           #
                  #       #   ##
    ## ########  #        #   #
      ##       ####        #   ##
        #         #        ##   ##
        ##      #        ###   ###
          ######        # ##     ####
                #       ##  ###      ##############
              ##       #     ####                 ##
            ###       ## ###     ###################
          ###        ##
      #####         ##
####            ###
####      ######
      ##
{RESET}"""

    clear_terminal()
    print(banana_peel_art)
    print(message)
