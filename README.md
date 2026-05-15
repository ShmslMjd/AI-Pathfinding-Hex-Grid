# AI Pathfinding — Hex Grid A* Example
====================================

Overview
--------
This small Python project demonstrates A* pathfinding on a hexagonal grid. The example builds a hex grid (6 rows × 10 columns), places different tile types (obstacles, traps, rewards, treasures, and an entry point), and uses NetworkX and a custom A* implementation to find paths between nodes. It also simulates a simple agent energy system while collecting treasures.

What this repository contains
----------------------------
- `AStarV3.py` — Main script. Builds the grid, constructs the graph, implements A* search, simulates treasure collection with an energy/step system, and plots the grid + found path with Matplotlib.

Key concepts implemented
------------------------
- Hex grid representation: each cell is a node in an undirected graph, with spatial positions set so hexes can be drawn with Matplotlib patches.
- Tile types and penalties: tiles include `empty`, `obstacle`, `trap1..4`, `reward1..2`, and `treasure`. Each non-obstacle tile has an associated penalty or benefit which is used as the traversal cost when adding edges to the graph.
- A* search: a custom A* algorithm is implemented in `AStarV3.py`, using Euclidean distance between node positions as the heuristic.
- Treasure collection simulation: the agent starts at the `entry` node with a finite energy budget. It repeatedly finds the nearest remaining treasure (by heuristic), follows the A* path to it, and updates energy/step multipliers based on rewards/traps encountered. Some traps cause special effects (teleportation or immediate end of run).

Dependencies
------------
This repository requires the following Python packages:
- matplotlib
- numpy
- networkx

You can install them with pip. It’s recommended to use a virtual environment.

Quick start (Windows PowerShell)
--------------------------------
# create and activate a virtual environment
python -m venv .venv; .\.venv\Scripts\Activate.ps1

# install dependencies
python -m pip install --upgrade pip; python -m pip install matplotlib numpy networkx

# run the demo
python .\AStarV3.py

What to expect when you run it
------------------------------
- The script prints the path of nodes visited (as grid coordinates), the remaining energy, and total steps taken while collecting treasures.
- A Matplotlib window opens displaying the hex grid. Different tile types are color-coded (legend on the figure). The computed path (the sequence the agent followed) is highlighted in orange.

File: `AStarV3.py` — important behavior notes
-------------------------------------------
- Grid size and layout are defined near the top of the file (`rows`, `cols`, and `grid_elements`).
- Hex drawing uses a fixed radius and positions; the layout math is tuned for visual spacing but can be adjusted.
- Movement: neighbors are chosen to reflect a common axial-offset layout for hex grids (neighbors depend on column parity).
- Obstacles are not added as graph nodes for traversal (they are skipped when adding edges).
- Penalties are used as edge weights. `obstacle` uses infinite weight so traversal is blocked.
- The energy/step modifiers are simplistic: visiting `reward1` halves future energy drains, `reward2` halves steps, `trap1`/`trap2` double modifiers, `trap3` attempts a forced jump, and `trap4` causes an immediate end condition in the current implementation.

Limitations and known issues
----------------------------
- The treasure collection strategy is greedy: it always targets the heuristic-nearest remaining treasure. This is not the optimal multi-goal TSP-like strategy.
- Trap behaviors are currently implemented inline in the simulation and may be buggy or counter-intuitive (e.g., `trap3` and `trap4` effects). They should be refactored if you want precise game-like behavior.
- The A* implementation uses a simple PriorityQueue; nodes may be pushed multiple times (no closed-set boolean used). This is fine for the small example but can be optimized.
- The current plotting code draws the entire graph with edges suppressed and overlays the path; for large grids this may be slow.

Suggested improvements / next steps
----------------------------------
- Replace the greedy treasure order with a small dynamic-programming or heuristic TSP solver to improve total path/energy usage.
- Cleanly implement and unit-test trap/reward effects (separate game-state logic from pathfinding).
- Use a proper A* open/closed set pattern to avoid reprocessing nodes and to improve correctness/efficiency.
- Add CLI arguments to configure grid size, energy, or different maps.