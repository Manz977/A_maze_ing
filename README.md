# A-Maze-ing 🌀

*This project has been created as part of the 42 curriculum by [spostica](https://profile-v3.intra.42.fr/users/spostica) & [mamonzer](https://profile-v3.intra.42.fr/users/mamonzer).*

*This project has been created as part of the 42 curriculum by [Your Name/Login].*

## Description
The **A-Maze-ing** project is a comprehensive maze generation and solving application. Its primary goal is to produce "perfect" mazes—labyrinths where exactly one path exists between any two cells and no loops are present—and solve them using efficient pathfinding logic. The project features a modular library (`mazegen`) for core logic and a command-line interface that provides a time-delayed, animated visualization of the solving process using the Curses library.

## Instructions

### Installation
The project requires **Python 3.10** or newer. We recommend using `uv` for modern package management to ensure all dependencies (such as `build`, `flake8`, and `mypy`) are correctly handled.

1.  **Clone the repository** to your local machine.
2.  **Install dependencies**:
    ```bash
    uv sync
    ```
    *(Alternatively, use `make install` if using standard pip).*

### Execution
To generate a maze and start the animator:
```bash
make run
```
Or run manually with a specific configuration:
```
python3 a_maze_ing.py config.txt
```

to remove build artifacts, __pycache__, and temporary distribution files:
make clean

## Configuration File Structure
The configuration file uses a `KEY=VALUE` format. All keys are required unless otherwise noted:

| Key | Description | Example |
| :--- | :--- | :--- |
| `WIDTH` | Maze width in cells. | `WIDTH=20` |
| `HEIGHT` | Maze height in cells. | `HEIGHT=15` |
| `ENTRY` | Entry coordinates (x,y). | `ENTRY=0,0` |
| `EXIT` | Exit coordinates (x,y). | `EXIT=19,14` |
| `OUTPUT_FILE` | Destination for the hex maze and path. | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | Boolean (True/False) for loop-free mazes. | `PERFECT=True` |
| `SEED` | (Optional) Integer for reproducible generation. | `SEED=42` |
| `ALGORITHM` | Choice of generator: `prim` or `dfc`. | `ALGORITHM=prim` |

---

## Maze Generation Algorithms

### Implementation
I implemented two distinct generation algorithms within the `LabyrinthBuilder` class:
* **Randomized Prim's Algorithm**: Grows the maze from a random starting point by maintaining a "frontier" of potential cells to expand into the maze.
* **Depth-First Carving (DFC)**: Also known as a Recursive Backtracker, it uses a stack to explore paths as deeply as possible before backtracking when a dead-end is reached.

### Why these algorithms?
* **Prim's Algorithm** was chosen for its "spongy" aesthetic. It creates many short dead-ends and branching paths, making the maze look uniform and complex.
* **DFC (Recursive Backtracker)** was chosen as an advanced feature because it produces long, winding corridors and fewer junctions, offering a completely different visual and solving experience compared to Prim's.

---

## Technical Choices & Reusability

### A* Pathfinding
Instead of standard BFS, I used the **A* Search Algorithm** with a Manhattan distance heuristic. This choice was made because A* is significantly more efficient at "aiming" toward the exit, making it faster than blind BFS spreading.

### Reusable Code
The `mazegen` package is designed to be fully independent. The following components can be reused in other grid-based projects without needing the CLI or Animator:
* **LabyrinthBuilder**: Core generation logic.
* **AStarSolver**: Pathfinding logic.
* **Cell models**: Data representation logic.

### Hex Representation
Each cell is stored as a single hexadecimal character based on a 4-bit encoding:
* **Bit 0**: North (Value: 1)
* **Bit 1**: East (Value: 2)
* **Bit 2**: South (Value: 4)
* **Bit 3**: West (Value: 8)

A set bit means the wall is closed.

---

## Advanced Features
* **Multiple Algorithms**: Users can switch between `prim` and `dfc` via the `ALGORITHM` key in the config file.
* **Interactive Animator**:
  * **Manual Movement**: Use **Arrow Keys** to move the player character (█) manually through the maze.
  * **Real-time Interaction**: Press `1` to re-generate the maze or `2` to toggle path visibility.
  * **Color Themes**: Rotate wall, path, and logo colors using keys `3`, `4`, and `5`.

---

## Team and Project Management
* **Role**: Solo Developer. I was responsible for the core architecture, the implementation of generation and solving algorithms, and the Curses UI.
* **Planning**:
  * **Initial Phase**: Focused on the `Cell` model, Prim's algorithm, and config parsing.
  * **Mid Phase**: Implemented the A* solver and the hexadecimal bitmask output logic.
  * **Final Phase**: Added the DFC algorithm and the interactive Curses menu for bonus functionality.
* **Review**:
  * **What worked**: The A* solver provides high efficiency even on larger grids.
  * **Improvements**: The "42" pattern logic could be made more flexible regarding placement offsets.
* **Tools**: Used `uv` for environment management, `Makefile` for automation, and `flake8/mypy` for linting.

---

## Resources

### Documentation & Articles
* Official Python documentation for `random`, `heapq`, and `curses`.
https://www.youtube.com/watch?app=desktop&v=U3meEXvYFsc
https://www.youtube.com/watch?v=ioUl1M77hww
https://www.youtube.com/watch?v=JtiK0DOeI4A
### AI Use
**Gemini** was used for the following tasks:
* Refactoring the `MazeGenerator` class to align with subject expectations.
* Debugging name conflict errors with the `random` module in the animator.
* Drafting technical descriptions for the Prim and DFC algorithms.
