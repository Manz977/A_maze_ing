import os
import sys
from mazegen.builder import MazeGenerator
from mazegen.solver import AStarSolver, coords_to_cardinal_path
from mazegen.animator import Animator


def read_configuration(path: str) -> dict:
    if not os.path.exists(path):
        print(f"Error: {path} not found.")
        sys.exit(1)

    cfg = {}
    with open(path, "r") as f:
        for line in f:
            line_line = line.strip()
            if not line_line or line_line.startswith("#"):
                continue
            if "=" in line_line:
                k, v = line_line.split("=", 1)
                cfg[k.strip()] = v.strip()
    return cfg


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        sys.exit(1)
    # configuration may include an ALGORITHM key (prim or dfc) to choose the
    # maze carving strategy used by :class:`LabyrinthBuilder`.

    config: dict = read_configuration(sys.argv[1])
    try:
        w = int(config["WIDTH"])
        h = int(config["HEIGHT"])
        entry = tuple(map(int, config["ENTRY"].split(",")))
        exit_p = tuple(map(int, config["EXIT"].split(",")))
        if not (0 <= entry[0] < w and 0 <= entry[1] < h):
            print("Error: ENTRY is outside maze bounds.")
            sys.exit(1)

        if not (0 <= exit_p[0] < w and 0 <= exit_p[1] < h):
            print("Error: EXIT is outside maze bounds.")
            sys.exit(1)

        if entry == exit_p:
            print("Error: ENTRY and EXIT must be different.")
            sys.exit(1)
        out_file = config["OUTPUT_FILE"]
        seed = int(config.get("SEED", "-1"))
        perfect = config.get("PERFECT", "True").lower() == "true"
        # algorithm may be "prim" (default) or "dfc"
        algorithm = config.get("ALGORITHM", "prim").lower()
        if algorithm not in ("prim", "dfc"):
            raise ValueError(f"Unknown ALGORITHM '{algorithm}'")
    except Exception as e:
        print(f"Error parsing config: {e}")
        sys.exit(1)

# 1. Generate Maze via Randomized Prim's Configuration
    builder = MazeGenerator(w, h, seed, perfect, algorithm=algorithm)
    builder.carve_passages()

# 2. Extract Valid Shortest Path via A* Selection
    maze_start = (entry[0], entry[1])
    maze_end = (exit_p[0], exit_p[1])
    solver = AStarSolver(builder.grid, maze_start, maze_end)
    path = solver.solve()

    if not path:
        print("Error: Could not find valid path from start to end.")
        sys.exit(1)

    cardinal_str = coords_to_cardinal_path(path)

    # 3. Write structured representation to Output File requirements
    hex_output = builder.to_hex_string()
    with open(out_file, "w") as f:
        f.write(hex_output)
        f.write("\n\n")
        f.write(f"{entry[0]},{entry[1]}\n")
        f.write(f"{exit_p[0]},{exit_p[1]}\n")
        f.write(f"{cardinal_str}\n")
    print(f"Data saved to {out_file}.")

    # 4. Enter Curses Environment for animated S->E traversal rendering
    print("Beginning animated path sequence...")
    anim = Animator(builder, path, speed=0.04, seed=seed)
    anim.animate()


if __name__ == "__main__":
    main()
