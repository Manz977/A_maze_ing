"""
Maze generation logic. 2 algorithms are supported:
Randomized Prim's and a depth-first carving approach
(recursive backtracker style).
The configuration key used by :mod:`a_maze_ing` is ``ALGORITHM``
and accepts the case-insensitive values ``prim`` (the default) or ``dfc``.
"""

import random
from typing import List, Tuple, Set, Optional
import os

from .models import Cell


class MazeGenerator:
    """Maze builder that can generate labyrinths with 2 algorithms."""

    def __init__(
        self,
        w: int,
        h: int,
        seed: int = -1,
        perfect: bool = True,
        algorithm: Optional[str] = None,
    ) -> None:
        self.w = w
        self.h = h
        self.perfect = perfect

        # Load algorithm from config.txt if not provided
        if algorithm is None:
            config_path = os.path.join(os.path.dirname(__file__), '..',
                                       'config.txt')
            algorithm = "prim"  # Default fallback
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    for line in f:
                        if line.strip().startswith('ALGORITHM='):
                            algorithm = line.strip().split('=', 1)[1].strip()
                            break

        # store algorithm choice so carve_passages can dispatch
        self.algorithm = algorithm.lower()
        if self.algorithm not in ("prim", "dfc"):
            raise ValueError(f"unsupported algorithm '{algorithm}'")
        if seed != -1:
            random.seed(seed)

        self.grid: List[List[Cell]] = [
            [Cell(x, y) for x in range(w)] for y in range(h)
        ]

    def _is_in_bounds(self, x: int, y: int) -> bool:
        """Check if coordinates are within the maze bounds."""
        return 0 <= x < self.w and 0 <= y < self.h

    def _get_neighbors(self, cell: Cell) -> List[Cell]:
        """Returns adjacent cells (up to 4) that are within bounds."""
        neighbors = []
        cx, cy = cell.x, cell.y
        offsets = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        for dx, dy in offsets:
            nx, ny = cx + dx, cy + dy
            if self._is_in_bounds(nx, ny):
                neighbors.append(self.grid[ny][nx])
        return neighbors

    def add_42_pattern(self) -> Set[Tuple[int, int]]:
        """Block out cells for the '42' pattern."""
        blocked: Set[Tuple[int, int]] = set()
        if self.w < 7 or self.h < 7:
            print("Warning: Maze too small to include '42' pattern.")
            # Silently return if it can't fit
            return blocked

        # Hardcode the bit matrix for "4 2"
        pattern = [
            [1, 0, 0, 1, 0, 1, 1, 1, 1],
            [1, 0, 0, 1, 0, 0, 0, 0, 1],
            [1, 1, 1, 1, 0, 1, 1, 1, 1],
            [0, 0, 0, 1, 0, 1, 0, 0, 0],
            [0, 0, 0, 1, 0, 1, 1, 1, 1],
        ]

        ph = len(pattern)
        pw = len(pattern[0])

        # Center the pattern
        offset_x = (self.w - pw) // 2
        offset_y = (self.h - ph) // 2

        for r in range(ph):
            for c in range(pw):
                if pattern[r][c] == 1:
                    bx, by = offset_x + c, offset_y + r
                    if self._is_in_bounds(bx, by):
                        blocked.add((bx, by))
                        # Prevent traversal and wall breaking
                        self.grid[by][bx].visited = True
                        self.grid[by][bx].blocked = True

        return blocked

    def carve_passages(self) -> None:
        """Generate the maze using the selected algorithm.

        The original behaviour (Prim's algorithm) lives in ``_carve_prim``.
        When ``self.algorithm`` is ``"dfc"`` the depth-first carve is executed
        instead.  In either case the 42 pattern is applied first and, if the
        maze is not required to be perfect, random loops are added afterwards.
        """
        self.add_42_pattern()

        if self.algorithm == "dfc":
            self._carve_dfc()
        else:
            # default/prim behaviour
            self._carve_prim()

        if not self.perfect:
            self._add_loops()

    def _carve_prim(self) -> None:
        """Original Randomized Prim's algorithm extracted from
        ``carve_passages``."""
        # pick a random starting cell that isn't already marked visited/blocked
        start_x, start_y = 0, 0
        while self.grid[start_y][start_x].visited:
            start_x = random.randint(0, self.w - 1)
            start_y = random.randint(0, self.h - 1)

        start_cell = self.grid[start_y][start_x]
        start_cell.visited = True

        # frontier list tracks potential next cells to expand to
        frontier: List[Tuple[Cell, Cell]] = []
        for n in self._get_neighbors(start_cell):
            if not n.visited:
                frontier.append((start_cell, n))

        while frontier:
            # pick a random edge from the frontier
            idx = random.randint(0, len(frontier) - 1)
            in_maze, out_maze = frontier.pop(idx)

            if not out_maze.visited:
                # carve the wall
                in_maze.break_wall_between(out_maze)
                out_maze.visited = True

                # add out_maze's neighbors to frontier
                for n in self._get_neighbors(out_maze):
                    if not n.visited:
                        frontier.append((out_maze, n))

    def _carve_dfc(self) -> None:
        """Depth-first carving (recursive backtracker) style maze generation.

        This algorithm starts at a random cell and repeatedly walks to a
        random unvisited neighbour, backtracking when a dead-end is reached.
        The result is still a perfect maze when ``self.perfect`` is True.
        """
        # pick a random starting cell that isn't already marked visited/blocked
        start_x, start_y = 0, 0
        while self.grid[start_y][start_x].visited:
            start_x = random.randint(0, self.w - 1)
            start_y = random.randint(0, self.h - 1)

        start_cell = self.grid[start_y][start_x]
        start_cell.visited = True

        stack = [start_cell]
        while stack:
            current = stack[-1]
            # find unvisited neighbours that are not
            # part of the blocked pattern
            neighbours = [
                n
                for n in self._get_neighbors(current)
                if not n.visited and not n.blocked
            ]
            if neighbours:
                next_cell = random.choice(neighbours)
                current.break_wall_between(next_cell)
                next_cell.visited = True
                stack.append(next_cell)
            else:
                stack.pop()

    def _add_loops(self) -> None:
        """Break some random walls to make maze non-perfect."""
        for _ in range((self.w * self.h) // 10):
            x = random.randint(0, self.w - 2)
            y = random.randint(0, self.h - 2)

            cell = self.grid[y][x]
            neighbor = self.grid[y][x + 1]

            if cell.wall_east and neighbor.wall_west:
                cell.break_wall_between(neighbor)

    def to_hex_string(self) -> str:
        """Dumps the grid out using bitmask logic for the final file."""
        lines = []
        for row in self.grid:
            lines.append("".join(c.get_hex_char() for c in row))
        return "\n".join(lines)
