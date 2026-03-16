"""Object Representation of Maze elements."""

from typing import Tuple


class Cell:
    """An object-oriented cell inside the labyrinth.
    Each cell is an object representing one part of the maze."""
    def __init__(self, x: int, y: int) -> None:
        self.x: int = x
        self.y: int = y
        self.wall_north: bool = True
        self.wall_east: bool = True
        self.wall_south: bool = True
        self.wall_west: bool = True
        self.visited: bool = False
        self.blocked: bool = False

    @property
    def coordinates(self) -> Tuple[int, int]:
        """Returns the (x, y) coordinates of the cell."""
        return self.x, self.y

    def get_hex_value(self) -> int:
        """
        Calculates the requested bitmask:
        Bit 0 (1) = North
        Bit 1 (2) = East
        Bit 2 (4) = South
        Bit 3 (8) = West
        """
        val: int = 0
        if self.wall_north:
            val += 1
        if self.wall_east:
            val += 2
        if self.wall_south:
            val += 4
        if self.wall_west:
            val += 8
        return val

    def get_hex_char(self) -> str:
        """Returns the hex representation (e.g., 'A', 'F', '3')."""
        return hex(self.get_hex_value())[2:].upper()

    def break_wall(self, direction: str) -> None:
        """Remove a specific wall."""
        if direction == "N":
            self.wall_north = False
        elif direction == "E":
            self.wall_east = False
        elif direction == "S":
            self.wall_south = False
        elif direction == "W":
            self.wall_west = False

    def break_wall_between(self, other: 'Cell') -> None:
        """Destroys the wall separating this cell and an adjacent cell."""

        if self.blocked or other.blocked:
            return
        if self.x == other.x and self.y > other.y:
            self.break_wall("N")
            other.break_wall("S")
        elif self.x == other.x and self.y < other.y:
            self.break_wall("S")
            other.break_wall("N")
        elif self.y == other.y and self.x > other.x:
            self.break_wall("W")
            other.break_wall("E")
        elif self.y == other.y and self.x < other.x:
            self.break_wall("E")
            other.break_wall("W")
