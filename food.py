"""Food entity module for the Snake game."""

import random
from typing import Set, Tuple, Optional


class Food:
    """
    Food entity that manages its position and spawning logic.

    Food spawns at random valid positions on the grid, avoiding
    positions occupied by the snake or other obstacles.
    """

    def __init__(self) -> None:
        """Initialize the food with no position set."""
        self._position: Optional[Tuple[int, int]] = None

    @property
    def position(self) -> Optional[Tuple[int, int]]:
        """Return the current position of the food."""
        return self._position

    def spawn(
        self, occupied_tiles: Set[Tuple[int, int]], grid_width: int, grid_height: int
    ) -> bool:
        """
        Spawn the food at a random valid position.

        Args:
            occupied_tiles: Set of (x, y) positions that are occupied
            grid_width: Width of the game grid in tiles
            grid_height: Height of the game grid in tiles

        Returns:
            True if food was spawned successfully, False if no valid position exists
        """
        valid_positions: list[Tuple[int, int]] = []

        # Find all valid (unoccupied) positions on the grid
        for x in range(grid_width):
            for y in range(grid_height):
                if (x, y) not in occupied_tiles:
                    valid_positions.append((x, y))

        if not valid_positions:
            # No valid positions available - snake occupies entire grid (WIN!)
            self._position = None
            return False

        # Choose a random valid position
        self._position = random.choice(valid_positions)
        return True

    def respawn(
        self, occupied_tiles: Set[Tuple[int, int]], grid_width: int, grid_height: int
    ) -> bool:
        """
        Alias for spawn method for semantic clarity.

        Args:
            occupied_tiles: Set of (x, y) positions that are occupied
            grid_width: Width of the game grid in tiles
            grid_height: Height of the game grid in tiles

        Returns:
            True if food was spawned successfully, False if no valid position exists
        """
        return self.spawn(occupied_tiles, grid_width, grid_height)

    def reset(self) -> None:
        """Reset the food position to None."""
        self._position = None
