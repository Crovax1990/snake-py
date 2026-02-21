"""Hamiltonian Cycle generation for Snake game using Prim's MST algorithm.

This module provides functionality to generate Hamiltonian cycles on rectangular grids.
A Hamiltonian cycle visits every cell exactly once and returns to the starting position.

The algorithm works as follows:
1. Create a Minimum Spanning Tree (MST) using Prim's algorithm with random weights
2. The MST is at half the resolution of the target grid
3. Expand the MST to full grid by following the "walls" of the maze (right-hand rule)
4. This creates a cycle that covers every cell exactly once

References:
- https://github.com/CheranMahalingam/Snake_Hamiltonian_Cycle_Solver
- https://johnflux.com/2015/05/02/nokia-6110-part-3-algorithms/
"""

import random
from typing import List, Tuple, Dict, Set, Optional


def generate_hamiltonian_cycle(
    width: int, height: int, seed: Optional[int] = None
) -> List[Tuple[int, int]]:
    """
    Generate a Hamiltonian cycle for a grid of given dimensions.

    The cycle visits every cell exactly once and returns to the start.
    Uses Prim's algorithm to create a random MST, then expands it.

    Args:
        width: Grid width in cells (must be even)
        height: Grid height in cells (must be even)
        seed: Optional random seed for reproducible cycles

    Returns:
        List of (x, y) coordinates in cycle order, where cycle[0] is the start
        and the path from cycle[-1] leads back to cycle[0]

    Raises:
        ValueError: If width or height is not even
    """
    if width % 2 != 0 or height % 2 != 0:
        raise ValueError(f"Grid dimensions must be even, got {width}x{height}")

    if seed is not None:
        random.seed(seed)

    # Step 1: Generate MST at half resolution
    mst_width = width // 2
    mst_height = height // 2
    mst_edges = _generate_mst(mst_width, mst_height)

    # Step 2: Expand MST to Hamiltonian cycle
    cycle = _expand_mst_to_cycle(mst_edges, width, height)

    return cycle


def _generate_mst(
    width: int, height: int
) -> Set[Tuple[Tuple[int, int], Tuple[int, int]]]:
    """
    Generate a Minimum Spanning Tree using Prim's algorithm with random weights.

    The MST forms a "maze" structure that we'll later expand into a Hamiltonian cycle.

    Args:
        width: Grid width
        height: Grid height

    Returns:
        Set of edges, where each edge is ((x1, y1), (x2, y2))
    """
    if width <= 0 or height <= 0:
        return set()

    # Track which cells are in the MST
    in_mst: Set[Tuple[int, int]] = set()

    # Track edges of the MST
    mst_edges: Set[Tuple[Tuple[int, int], Tuple[int, int]]] = set()

    # Frontier: list of (weight, from_cell, to_cell)
    frontier: List[Tuple[float, Tuple[int, int], Tuple[int, int]]] = []

    # Start from a random cell (or (0,0) for determinism without seed)
    start = (random.randint(0, width - 1), random.randint(0, height - 1))
    in_mst.add(start)

    # Add initial frontier edges
    for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        nx, ny = start[0] + dx, start[1] + dy
        if 0 <= nx < width and 0 <= ny < height:
            weight = random.random()
            frontier.append((weight, start, (nx, ny)))

    # Build MST using Prim's algorithm
    while frontier:
        # Sort by weight and pick minimum
        frontier.sort(key=lambda x: x[0])
        weight, from_cell, to_cell = frontier.pop(0)

        # Skip if already in MST
        if to_cell in in_mst:
            continue

        # Add to MST
        in_mst.add(to_cell)
        mst_edges.add((from_cell, to_cell))
        mst_edges.add((to_cell, from_cell))  # Bidirectional

        # Add new frontier edges
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = to_cell[0] + dx, to_cell[1] + dy
            if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in in_mst:
                edge_weight = random.random()
                frontier.append((edge_weight, to_cell, (nx, ny)))

    return mst_edges


def _expand_mst_to_cycle(
    mst_edges: Set[Tuple[Tuple[int, int], Tuple[int, int]]], width: int, height: int
) -> List[Tuple[int, int]]:
    """
    Expand the MST to a Hamiltonian cycle by following the "right-hand rule".

    The MST creates walls. By following these walls with the right hand,
    we traverse every cell in the expanded (full resolution) grid.

    Args:
        mst_edges: Edges from the MST (bidirectional)
        width: Full grid width
        height: Full grid height

    Returns:
        List of (x, y) coordinates forming the Hamiltonian cycle
    """
    # Create a set of "walls" between MST cells
    # A wall exists between adjacent MST cells that are NOT connected in the MST
    mst_width = width // 2
    mst_height = height // 2

    walls: Set[Tuple[Tuple[int, int], Tuple[int, int]]] = set()

    for x in range(mst_width):
        for y in range(mst_height):
            # Check right neighbor
            if x < mst_width - 1:
                if ((x, y), (x + 1, y)) not in mst_edges:
                    walls.add(((x, y), (x + 1, y)))
                    walls.add(((x + 1, y), (x, y)))
            # Check bottom neighbor
            if y < mst_height - 1:
                if ((x, y), (x, y + 1)) not in mst_edges:
                    walls.add(((x, y), (x, y + 1)))
                    walls.add(((x, y + 1), (x, y)))

    # Now follow the right-hand rule through the expanded grid
    # Each MST cell becomes a 2x2 block in the full grid
    cycle: List[Tuple[int, int]] = []
    visited: Set[Tuple[int, int]] = set()

    # Start at (0, 0), heading right
    x, y = 0, 0
    direction = 0  # 0=right, 1=down, 2=left, 3=up
    directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]

    while True:
        if (x, y) in visited:
            # We've completed the cycle
            break

        cycle.append((x, y))
        visited.add((x, y))

        # Try to turn right, then go straight, then turn left, then go back
        for turn in [1, 0, -1, 2]:  # right, straight, left, back
            new_dir = (direction + turn) % 4
            dx, dy = directions[new_dir]
            nx, ny = x + dx, y + dy

            # Check if we can move in this direction
            if not (0 <= nx < width and 0 <= ny < height):
                continue

            # Check if there's a wall blocking this move
            if _is_wall_between(x, y, nx, ny, walls, mst_width, mst_height):
                continue

            # Valid move
            x, y = nx, ny
            direction = new_dir
            break
        else:
            # No valid move found - shouldn't happen with valid MST
            break

    return cycle


def _is_wall_between(
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    walls: Set[Tuple[Tuple[int, int], Tuple[int, int]]],
    mst_width: int,
    mst_height: int,
) -> bool:
    """
    Check if there's a wall between two adjacent cells in the full grid.

    A wall exists if the two cells belong to different MST cells that
    are not connected in the MST.

    Args:
        x1, y1: First cell coordinates
        x2, y2: Second cell coordinates (must be adjacent)
        walls: Set of walls between MST cells
        mst_width: Width of MST grid
        mst_height: Height of MST grid

    Returns:
        True if there's a wall between the cells
    """
    # Convert full grid coordinates to MST coordinates
    mst_x1, mst_y1 = x1 // 2, y1 // 2
    mst_x2, mst_y2 = x2 // 2, y2 // 2

    # If same MST cell, no wall
    if mst_x1 == mst_x2 and mst_y1 == mst_y2:
        return False

    # Check if there's a wall between the MST cells
    return ((mst_x1, mst_y1), (mst_x2, mst_y2)) in walls


def build_cycle_index(cycle: List[Tuple[int, int]]) -> Dict[Tuple[int, int], int]:
    """
    Build a map from position to cycle index for O(1) lookup.

    Args:
        cycle: List of (x, y) coordinates in cycle order

    Returns:
        Dictionary mapping (x, y) -> index in cycle
    """
    return {pos: idx for idx, pos in enumerate(cycle)}


def get_next_in_cycle(
    pos: Tuple[int, int],
    cycle_index: Dict[Tuple[int, int], int],
    cycle: List[Tuple[int, int]],
) -> Tuple[int, int]:
    """
    Get the next position in the Hamiltonian cycle.

    Args:
        pos: Current position
        cycle_index: Position to index mapping
        cycle: List of positions in cycle order

    Returns:
        Next position in the cycle
    """
    idx = cycle_index[pos]
    next_idx = (idx + 1) % len(cycle)
    return cycle[next_idx]


def cycle_distance(
    pos1: Tuple[int, int],
    pos2: Tuple[int, int],
    cycle_index: Dict[Tuple[int, int], int],
    total_cells: int,
) -> int:
    """
    Calculate the forward distance from pos1 to pos2 in the cycle.

    This is the number of steps needed to reach pos2 from pos1
    by following the cycle forward.

    Args:
        pos1: Starting position
        pos2: Target position
        cycle_index: Position to index mapping
        total_cells: Total number of cells (len(cycle))

    Returns:
        Number of steps from pos1 to pos2 (0 to total_cells-1)
    """
    idx1 = cycle_index[pos1]
    idx2 = cycle_index[pos2]

    if idx2 >= idx1:
        return idx2 - idx1
    else:
        return total_cells - idx1 + idx2


def is_valid_hamiltonian_cycle(
    cycle: List[Tuple[int, int]], width: int, height: int
) -> bool:
    """
    Verify that a cycle is a valid Hamiltonian cycle.

    Checks:
    1. Cycle has exactly width * height cells
    2. Each cell appears exactly once
    3. Adjacent cells in cycle are neighbors on the grid
    4. First and last cells are neighbors (forms a cycle)

    Args:
        cycle: List of (x, y) coordinates
        width: Grid width
        height: Grid height

    Returns:
        True if the cycle is valid
    """
    expected_length = width * height

    # Check length
    if len(cycle) != expected_length:
        return False

    # Check all cells are unique
    if len(set(cycle)) != expected_length:
        return False

    # Check all cells are within bounds
    for x, y in cycle:
        if not (0 <= x < width and 0 <= y < height):
            return False

    # Check adjacent cells are neighbors
    for i in range(len(cycle)):
        x1, y1 = cycle[i]
        x2, y2 = cycle[(i + 1) % len(cycle)]

        dx = abs(x2 - x1)
        dy = abs(y2 - y1)

        if not ((dx == 1 and dy == 0) or (dx == 0 and dy == 1)):
            return False

    return True


class HamiltonianCycle:
    """
    Class to manage a Hamiltonian cycle for the Snake game.

    Provides efficient methods for cycle navigation and distance calculation.
    """

    def __init__(self, width: int, height: int, seed: Optional[int] = None) -> None:
        """
        Initialize a Hamiltonian cycle for the given grid dimensions.

        Args:
            width: Grid width (must be even)
            height: Grid height (must be even)
            seed: Optional random seed for reproducibility
        """
        self._width = width
        self._height = height
        self._cycle = generate_hamiltonian_cycle(width, height, seed)
        self._cycle_index = build_cycle_index(self._cycle)
        self._total_cells = len(self._cycle)

    @property
    def cycle(self) -> List[Tuple[int, int]]:
        """Return the cycle as a list of positions."""
        return self._cycle

    @property
    def cycle_index(self) -> Dict[Tuple[int, int], int]:
        """Return the position-to-index mapping."""
        return self._cycle_index

    @property
    def total_cells(self) -> int:
        """Return the total number of cells in the grid."""
        return self._total_cells

    def get_index(self, pos: Tuple[int, int]) -> int:
        """Get the cycle index for a position."""
        return self._cycle_index[pos]

    def get_position(self, index: int) -> Tuple[int, int]:
        """Get the position at a given cycle index."""
        return self._cycle[index % self._total_cells]

    def get_next(self, pos: Tuple[int, int]) -> Tuple[int, int]:
        """Get the next position in the cycle."""
        return get_next_in_cycle(pos, self._cycle_index, self._cycle)

    def get_previous(self, pos: Tuple[int, int]) -> Tuple[int, int]:
        """Get the previous position in the cycle."""
        idx = self._cycle_index[pos]
        prev_idx = (idx - 1) % self._total_cells
        return self._cycle[prev_idx]

    def distance_to(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int]) -> int:
        """Calculate forward distance from from_pos to to_pos."""
        return cycle_distance(from_pos, to_pos, self._cycle_index, self._total_cells)

    def is_between(
        self, pos: Tuple[int, int], start: Tuple[int, int], end: Tuple[int, int]
    ) -> bool:
        """
        Check if pos is on the path from start to end (forward in cycle).

        Args:
            pos: Position to check
            start: Start position
            end: End position

        Returns:
            True if pos is between start and end (exclusive)
        """
        pos_idx = self._cycle_index[pos]
        start_idx = self._cycle_index[start]
        end_idx = self._cycle_index[end]

        if start_idx <= end_idx:
            return start_idx < pos_idx < end_idx
        else:
            # Wraps around
            return pos_idx > start_idx or pos_idx < end_idx

    def is_valid(self) -> bool:
        """Verify that this is a valid Hamiltonian cycle."""
        return is_valid_hamiltonian_cycle(self._cycle, self._width, self._height)
