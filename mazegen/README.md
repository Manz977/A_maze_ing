# mazegen: Standalone Maze Generation Library

The `mazegen` module provides a reusable, object-oriented `MazeGenerator` class. It is designed to be completely independent of any specific rendering engine or user interface, allowing you to easily import and integrate it into future Python projects.

## 🚀 How to Instantiate and Use the Generator

To use the generator, import the `MazeGenerator` class from the `mazegen` module, initialize it with your desired dimensions, and call the carving method.

### Basic Example

```python
from mazegen.builder import MazeGenerator
from mazegen.solver import AStarSolver

# 1. Instantiate the generator (20 cells wide by 15 cells high)
maze = MazeGenerator(w=20, h=15)

# 2. Generate the physical maze structure
maze.carve_passages()

# 3. Solve the maze (e.g., from top-left to bottom-right)
solver = AStarSolver(maze.grid, start=(0, 0), end=(19, 14))
solution_path = solver.solve()

print(f"Maze generated! The shortest path requires {len(solution_path)} steps.")-

## Public API

The library exposes the following primary components to manage the maze lifecycle:

* **MazeGenerator**: The high-level controller that manages configuration parsing, grid initialization, and the coordination of generation and solving tasks.
* **AStarSolver**: A specialized pathfinder that calculates the shortest distance between entry and exit points.
* **Animator**: A terminal-based visualization engine using the Curses library.

---

## Class Descriptions

### MazeGenerator
The central manager (located in `mazegen/__init__.py`) that interacts with the main program.
* **Grid Management**: Initializes a grid of `Cell` objects and handles bitwise wall representation.
* **Constraint Handling**: Manages the "42" blocked-cell pattern, ensuring it is only embedded if the maze dimensions are $11 \times 10$ or larger.
* **File I/O**: Fills the output file with a hexadecimal representation of the grid and the cardinal solution path.
The concrete generator that implements the shared maze-carving logic. It provides two distinct algorithms:
* **Randomized Prim's**: An algorithm that grows the maze from a central point, creating a "spongy" texture with many short dead-ends.
* **Depth-First Carving (DFC)**: A recursive backtracker style that produces long, winding corridors.

### Animator
The rendering class that handles interactive visualization:
* **Real-time Animation**: Visualizes the A* search path sequence.
* **Interactive Menu**: Allows users to regenerate mazes, toggle path visibility, and rotate color palettes.
* **Manual Traversal**: Supports manual player movement using arrow keys.

### Cell
An object-oriented representation of a single maze element:
* **Bitmask Encoding**: Stores walls using a 4-bit system (North=1, East=2, South=4, West=8).
* **Status Flags**: Tracks `visited` status for generation and `blocked` status for fixed patterns.

---

## Supported Algorithms

Generators are selected via the `ALGORITHM` key in the configuration file:

| Algorithm | Method Name | Style |
| :--- | :--- | :--- |
| **Prim** | `_carve_prim` | Randomized Prim's (Spongy/Branching) |
| **DFC** | `_carve_dfc` | Depth-First Carving (Long/Winding) |

---

## Path Solving

Solving is implemented using **A* Search**, which guarantees the shortest valid path.
* **Heuristic**: Uses Manhattan distance to optimize the search.
* **Output**: The solution is returned as a cardinal string (e.g., `NNEES`) and stored in the `solution_path`.

---

## Maze Representation

The grid is exported as a hexadecimal string. Each character represents the 4-bit wall configuration of a cell:
* **Bit 0 (1)**: North Wall
* **Bit 1 (2)**: East Wall
* **Bit 2 (4)**: South Wall
* **Bit 3 (8)**: West Wall
