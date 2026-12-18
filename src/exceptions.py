"""Exception types for each stage of the program.

All of them derive from ``FlyInError``, so ``fly_in`` can catch any
expected failure in one place and show a clean message instead of a
traceback.
"""


class FlyInError(Exception):
    """Base class for every expected Fly-in error.

    Attributes:
        message: Text shown to the user.
    """
    def __init__(self, message: str) -> None:
        """Store the message shown to the user.

        Args:
            message: Description of what went wrong.
        """
        super().__init__(message)
        self.message = message


class MenuError(FlyInError):
    """Raised when no valid map can be chosen from the menu."""
    pass


class ParseError(FlyInError):
    """Raised when the map file breaks a format or logic rule."""
    pass


class NetworkError(FlyInError):
    """Raised when the graph can't be used, e.g. the end is unreachable."""
    pass


class SimulationError(FlyInError):
    """Raised when a drone can't be given a valid route."""
    pass


class OutputError(FlyInError):
    """Raised when the simulation result can't be displayed."""
    pass
