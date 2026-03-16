import heapq
from typing import List, Tuple, Dict, Optional

from .models import Cell


class AStarSolver:
    """An A* Search pathfinder to solve the maze."""

    def __init__(
        self,
        grid: List[List[Cell]],
        start: Tuple[int, int],
        end: Tuple[int, int],
    ) -> None:
        self.grid = grid
        self.start = start
        self.end = end

    def _heuristic(self, a: Tuple[int, int], b: Tuple[int, int]) -> int:
        """Manhattan distance."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def get_valid_moves(self, cell: Cell) -> List[Tuple[int, int]]:
        """Look at the cell's explicit walls to determine traversability."""
        moves = []
        cx, cy = cell.x, cell.y
        if not cell.wall_north:
            moves.append((cx, cy - 1))
        if not cell.wall_south:
            moves.append((cx, cy + 1))
        if not cell.wall_east:
            moves.append((cx + 1, cy))
        if not cell.wall_west:
            moves.append((cx - 1, cy))
        return moves

    def solve(self) -> List[Tuple[int, int]]:
        """Returns coordinate path using A* search."""
        sx, sy = self.start
        ex, ey = self.end

        # Priority Queue stores (f_score, (x,y))
        open_set: List[Tuple[float, Tuple[int, int]]] = []
        heapq.heappush(open_set, (0, (sx, sy)))

        came_from: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {}
        # Cost from start to current node
        g_score: Dict[Tuple[int, int], float] = {(sx, sy): 0.0}

        while open_set:
            _, current_pos = heapq.heappop(open_set)

            if current_pos == (ex, ey):
                # Reconstruct path
                path = []
                curr: Optional[Tuple[int, int]] = current_pos
                while curr is not None:
                    path.append(curr)
                    curr = came_from.get(curr)
                return path[::-1]  # Reverse to start -> end

            cx, cy = current_pos
            current_cell = self.grid[cy][cx]

            for nx, ny in self.get_valid_moves(current_cell):
                neighbor_pos = (nx, ny)
                tentative_g = g_score[current_pos] + 1

                if (
                    neighbor_pos not in g_score
                    or tentative_g < g_score[neighbor_pos]
                ):
                    came_from[neighbor_pos] = current_pos
                    g_score[neighbor_pos] = tentative_g
                    f_score = tentative_g + self._heuristic(
                        neighbor_pos, self.end
                    )
                    heapq.heappush(open_set, (f_score, neighbor_pos))

        return []


def coords_to_cardinal_path(path: List[Tuple[int, int]]) -> str:
    """Converts a coordinate walk sequence
    to directional text (e.g. S, S, E)"""
    res = []
    for i in range(len(path) - 1):
        x1, y1 = path[i]
        x2, y2 = path[i + 1]
        if x2 > x1:
            res.append("E")
        elif x2 < x1:
            res.append("W")
        elif y2 > y1:
            res.append("S")
        elif y2 < y1:
            res.append("N")

    return "".join(res)
