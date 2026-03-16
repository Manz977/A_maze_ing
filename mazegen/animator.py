import curses
import random
import time
from typing import Any, List, Tuple


class Animator:
    """Animates the A* generated path from Start to End in terminal."""

    COLORS = [
        ("WHITE", curses.COLOR_WHITE),
        ("RED", curses.COLOR_RED),
        ("GREEN", curses.COLOR_GREEN),
        ("YELLOW", curses.COLOR_YELLOW),
        ("BLUE", curses.COLOR_BLUE),
        ("MAGENTA", curses.COLOR_MAGENTA),
        ("CYAN", curses.COLOR_CYAN),
    ]

    def __init__(
        self, builder: Any, path: List[Tuple[int, int]], speed: float = 0.05,
        seed: int = -1
    ):
        self.builder = builder
        self.path = path
        self.speed = speed
        self.stdscr = None
        self.player_pos: Tuple[int, int] = (0, 0)
        self.seed = seed

        self.COLOR_WALL = 1
        self.COLOR_PATH = 2
        self.COLOR_TEXT = 3
        self.COLOR_POINTS = 4
        self.COLOR_LOGO = 5
        self.COLOR_MENU = 6

        self.wall_color_idx = 0
        self.path_color_idx = 2
        self.logo_color_idx = 0

        # State flags
        self.show_path = True

    def animate(self) -> None:
        """Starts the curses visualizer loop."""
        curses.wrapper(self._run)

    def _safe_draw(self, y: int, x: int, char: str, color_pair: int) -> None:
        """Draw a character at (y, x) with the given color,
        safely within bounds."""
        if self.stdscr is None:
            return

        target_y = int(y)
        target_x = int(x)

        max_y, max_x = self.stdscr.getmaxyx()
        if 0 <= target_y < max_y - 1 and 0 <= target_x < max_x - 1:
            try:
                self.stdscr.addstr(
                    target_y, target_x, char, curses.color_pair(color_pair)
                )
            except curses.error:
                pass

    def _init_colors(self) -> None:
        """Initialize color pairs based on current color indices."""
        wall_color = self.COLORS[self.wall_color_idx][1]
        path_color = self.COLORS[self.path_color_idx][1]
        logo_color = self.COLORS[self.logo_color_idx][1]
        curses.init_pair(self.COLOR_WALL, wall_color, -1)
        curses.init_pair(self.COLOR_PATH, path_color, curses.COLOR_BLACK)
        curses.init_pair(self.COLOR_TEXT, curses.COLOR_WHITE, -1)
        curses.init_pair(self.COLOR_POINTS, curses.COLOR_RED, -1)
        curses.init_pair(self.COLOR_LOGO, logo_color, -1)
        curses.init_pair(self.COLOR_MENU, curses.COLOR_CYAN, -1)

    def _run(self, stdscr: Any) -> None:
        """Main loop for curses animation."""
        self.stdscr = stdscr
        assert self.stdscr is not None
        curses.curs_set(0)
        curses.start_color()
        curses.use_default_colors()

        self._init_colors()

        while True:
            self.stdscr.clear()
            restart = self._draw_and_animate()
            if not restart:
                break
            if self.seed != -1:
                random.seed(self.seed)
            # Regenerate Maze logic
            from .solver import AStarSolver

            self.builder.grid = [
                [
                    type(self.builder.grid[0][0])(x, y)
                    for x in range(self.builder.w)
                ]
                for y in range(self.builder.h)
            ]
            self.builder.carve_passages()

            # Use original endpoints
            start_pos = self.path[0] if self.path else (0, 0)
            end_pos = (
                self.path[-1]
                if self.path
                else (self.builder.w - 1, self.builder.h - 1)
            )

            solver = AStarSolver(self.builder.grid, start_pos, end_pos)
            self.path = solver.solve()
            # If pathing fails natively (due to random 42 block), retry
            while not self.path:
                self.builder.grid = [
                    [
                        type(self.builder.grid[0][0])(x, y)
                        for x in range(self.builder.w)
                    ]
                    for y in range(self.builder.h)
                ]
                self.builder.carve_passages()
                solver = AStarSolver(self.builder.grid, start_pos, end_pos)
                self.path = solver.solve()

    def _draw_and_animate(self) -> bool:
        """Draw the maze and animate the A* traversal."""
        assert self.stdscr is not None

        gh = self.builder.h
        gw = self.builder.w
        grid = self.builder.grid

        # Calculate dimensions
        term_h, term_w = self.stdscr.getmaxyx()
        req_h = gh * 2 + 1
        info_y = min(req_h, term_h - 2)

        # 1) Draw the static maze environment first
        for y in range(gh):
            for x in range(gw):
                cell = grid[y][x]
                screen_y = y * 2 + 1
                screen_x = x * 2 + 1

                # Draw Cell Center
                if cell.blocked:
                    # 42 block pattern
                    self._safe_draw(screen_y, screen_x, "█", self.COLOR_LOGO)
                else:
                    self._safe_draw(screen_y, screen_x, " ", self.COLOR_WALL)

                # Draw physical walls boundaries
                if cell.wall_north:
                    self._safe_draw(
                        screen_y - 1, screen_x, "─", self.COLOR_WALL
                    )
                if cell.wall_south:
                    self._safe_draw(
                        screen_y + 1, screen_x, "─", self.COLOR_WALL
                    )
                if cell.wall_west:
                    self._safe_draw(
                        screen_y, screen_x - 1, "│", self.COLOR_WALL
                    )
                if cell.wall_east:
                    self._safe_draw(
                        screen_y, screen_x + 1, "│", self.COLOR_WALL
                    )

                # Draw corner vertices
                self._safe_draw(
                    screen_y - 1, screen_x - 1, "+", self.COLOR_WALL
                )
                self._safe_draw(
                    screen_y - 1, screen_x + 1, "+", self.COLOR_WALL
                )
                self._safe_draw(
                    screen_y + 1, screen_x - 1, "+", self.COLOR_WALL
                )
                self._safe_draw(
                    screen_y + 1, screen_x + 1, "+", self.COLOR_WALL
                )

        # Mark Start and End points explicitly
        if self.path:
            start_pos = self.path[0]
            end_pos = self.path[-1]
            self._safe_draw(
                start_pos[1] * 2 + 1,
                start_pos[0] * 2 + 1,
                "S",
                self.COLOR_POINTS,
            )
            self._safe_draw(
                end_pos[1] * 2 + 1, end_pos[0] * 2 + 1, "E", self.COLOR_POINTS
            )

        info_str = (
            f"A* Path length: {len(self.path)} steps | "
            f"Rendering animation..."
        )
        self._safe_draw(info_y, 0, info_str, self.COLOR_TEXT)
        self.stdscr.refresh()

        # Give a small pause before racing the snake
        time.sleep(0.5)

        # 2) Animate the A* traversal path!
        # Skip the exact start position so we don't erase 'S'
        if len(self.path) > 1:
            for step_idx in range(1, len(self.path)):
                cx, cy = self.path[step_idx]
                px, py = self.path[step_idx - 1]

                cur_screen_y = cy * 2 + 1
                cur_screen_x = cx * 2 + 1

                # Draw the path bridge covering the gap between cells
                bridge_y = py * 2 + 1 + (cy - py)
                bridge_x = px * 2 + 1 + (cx - px)

                self._safe_draw(bridge_y, bridge_x, "▒", self.COLOR_PATH)
                self.stdscr.refresh()
                time.sleep(self.speed / 2.0)

                # Draw the destination block unless it's the exit 'E'
                if step_idx < len(self.path) - 1:
                    self._safe_draw(
                        cur_screen_y, cur_screen_x, "▓", self.COLOR_PATH
                    )
                    self.stdscr.refresh()
                    time.sleep(self.speed / 2.0)

        # Clear previous info line
        self._safe_draw(info_y, 0, " " * len(info_str), self.COLOR_TEXT)
        self.stdscr.refresh()

        return self._show_menu_and_wait(info_y)

    def _draw_player(self, pos: Tuple[int, int]) -> None:
        """Draw the player character at the given maze coordinates."""
        assert self.stdscr is not None
        px, py = pos
        self._safe_draw(py * 2 + 1, px * 2 + 1, "█", self.COLOR_POINTS)
        self.stdscr.refresh()

    def _draw_menu(self, start_y: int) -> None:
        """Draw the interactive menu below the maze."""
        menu_items = [
            "=== A-Maze-ing ===",
            "1. Re-generate a new maze",
            "2. Show/hide path from entry to exit",
            "3. Rotate maze color",
            "4. Change logo color",
            "5. Change path color",
            "6. Quit the program",
            "",
            f"Current: Wall={self.COLORS[self.wall_color_idx][0]}, "
            f"Logo={self.COLORS[self.logo_color_idx][0]}, "
            f"Path={self.COLORS[self.path_color_idx][0]}",
            "Use arrow keys to move player | Path: "
            + ("VISIBLE" if self.show_path else "HIDDEN"),
        ]

        for i, item in enumerate(menu_items):
            if i == 0:  # Title
                self._safe_draw(start_y + i, 0, item, self.COLOR_MENU)
            else:
                self._safe_draw(start_y + i, 0, item, self.COLOR_TEXT)

    def _redraw_maze(self) -> None:
        """Redraw the entire maze with current color settings."""
        gh = self.builder.h
        gw = self.builder.w
        grid = self.builder.grid

        for y in range(gh):
            for x in range(gw):
                cell = grid[y][x]
                screen_y = y * 2 + 1
                screen_x = x * 2 + 1

                # Draw Cell Center
                if cell.blocked:
                    self._safe_draw(screen_y, screen_x, "█", self.COLOR_LOGO)
                else:
                    self._safe_draw(screen_y, screen_x, " ", self.COLOR_WALL)

                # Draw physical walls boundaries
                cw = self.COLOR_WALL
                if cell.wall_north:
                    self._safe_draw(screen_y - 1, screen_x, "─", cw)
                if cell.wall_south:
                    self._safe_draw(screen_y + 1, screen_x, "─", cw)
                if cell.wall_west:
                    self._safe_draw(screen_y, screen_x - 1, "│", cw)
                if cell.wall_east:
                    self._safe_draw(screen_y, screen_x + 1, "│", cw)

                # Draw corner vertices
                self._safe_draw(screen_y - 1, screen_x - 1, "+", cw)
                self._safe_draw(screen_y - 1, screen_x + 1, "+", cw)
                self._safe_draw(screen_y + 1, screen_x - 1, "+", cw)
                self._safe_draw(screen_y + 1, screen_x + 1, "+", cw)

        # Redraw path if visible, or clear bridges if hidden
        if len(self.path) > 1:
            for step_idx in range(1, len(self.path)):
                cx, cy = self.path[step_idx]
                px, py = self.path[step_idx - 1]

                # Calculate the path bridge position
                bridge_y = py * 2 + 1 + (cy - py)
                bridge_x = px * 2 + 1 + (cx - px)

                if self.show_path:
                    cp = self.COLOR_PATH
                    self._safe_draw(bridge_y, bridge_x, "▒", cp)
                    if step_idx < len(self.path) - 1:
                        self._safe_draw(cy * 2 + 1, cx * 2 + 1, "▓", cp)
                else:
                    self._safe_draw(bridge_y, bridge_x, " ", self.COLOR_WALL)

        if self.path:
            start_pos = self.path[0]
            end_pos = self.path[-1]
            self._safe_draw(
                start_pos[1] * 2 + 1,
                start_pos[0] * 2 + 1,
                "S",
                self.COLOR_POINTS,
            )
            self._safe_draw(
                end_pos[1] * 2 + 1, end_pos[0] * 2 + 1, "E", self.COLOR_POINTS
            )

    def _clear_menu_area(self, start_y: int) -> None:
        """Clear the menu area."""
        assert self.stdscr is not None
        term_h, term_w = self.stdscr.getmaxyx()
        for i in range(12):
            if start_y + i < term_h:
                blank = " " * (term_w - 1)
                self._safe_draw(start_y + i, 0, blank, self.COLOR_TEXT)

    def _show_menu_and_wait(self, menu_y: int) -> bool:
        """Display menu and handle user input.

        Returns True if user wants to regenerate maze, False to quit.
        """
        assert self.stdscr is not None
        self.stdscr.nodelay(False)
        self.player_pos = self.path[0] if self.path else (0, 0)
        self._draw_player(self.player_pos)
        self._draw_menu(menu_y)
        self.stdscr.refresh()

        while True:
            try:
                key = self.stdscr.getch()

                if key == ord("1"):
                    return True

                elif key == ord("2"):
                    self.show_path = not self.show_path
                    self._redraw_maze()
                    self._draw_player(self.player_pos)
                    self._clear_menu_area(menu_y)
                    self._draw_menu(menu_y)
                    self.stdscr.refresh()

                elif key == ord("3"):
                    n = len(self.COLORS)
                    self.wall_color_idx = (self.wall_color_idx + 1) % n
                    self._init_colors()
                    self._redraw_maze()
                    self._draw_player(self.player_pos)
                    self._clear_menu_area(menu_y)
                    self._draw_menu(menu_y)
                    self.stdscr.refresh()

                elif key == ord("4"):
                    n = len(self.COLORS)
                    self.logo_color_idx = (self.logo_color_idx + 1) % n
                    self._init_colors()
                    self._redraw_maze()
                    self._draw_player(self.player_pos)
                    self._clear_menu_area(menu_y)
                    self._draw_menu(menu_y)
                    self.stdscr.refresh()

                elif key == ord("5"):
                    n = len(self.COLORS)
                    self.path_color_idx = (self.path_color_idx + 1) % n
                    self._init_colors()
                    self._redraw_maze()
                    self._draw_player(self.player_pos)
                    self._clear_menu_area(menu_y)
                    self._draw_menu(menu_y)
                    self.stdscr.refresh()

                elif key == ord("6") or key in (ord("q"), ord("Q")):
                    return False

                elif key == curses.KEY_UP:
                    self._move_player(0, -1)

                elif key == curses.KEY_DOWN:
                    self._move_player(0, 1)

                elif key == curses.KEY_LEFT:
                    self._move_player(-1, 0)

                elif key == curses.KEY_RIGHT:
                    self._move_player(1, 0)

            except curses.error:
                continue

    def _redraw_cell(self, pos: Tuple[int, int]) -> None:
        """Redraw a single cell at the given maze coordinates."""
        px, py = pos
        if self.show_path and pos in self.path:
            char = "▓"
            color = self.COLOR_PATH
            if pos == self.path[0]:
                char, color = "S", self.COLOR_POINTS
            elif pos == self.path[-1]:
                char, color = "E", self.COLOR_POINTS
        else:
            cell = self.builder.grid[py][px]
            if cell.blocked:
                char, color = "█", self.COLOR_LOGO
            else:
                char, color = " ", self.COLOR_WALL
        self._safe_draw(py * 2 + 1, px * 2 + 1, char, color)

    def _move_player(self, dx: int, dy: int) -> None:
        """Attempt to move the player by (dx, dy) if no wall blocks the way."""
        px, py = self.player_pos
        nx, ny = px + dx, py + dy
        if not (0 <= nx < self.builder.w and 0 <= ny < self.builder.h):
            return
        cell = self.builder.grid[py][px]
        if dx == 1 and cell.wall_east:
            return
        if dx == -1 and cell.wall_west:
            return
        if dy == 1 and cell.wall_south:
            return
        if dy == -1 and cell.wall_north:
            return

        self._redraw_cell(self.player_pos)
        self.player_pos = (nx, ny)
        self._draw_player(self.player_pos)
