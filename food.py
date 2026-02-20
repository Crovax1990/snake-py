"""Food entity module for the Snake game - Optimized with hybrid spawn algorithm."""

import random
from typing import Set, Tuple, Optional


class Food:
    """
    Food entity that manages its position and spawning logic.

    Food spawns at random valid positions on the grid, avoiding
    positions occupied by the snake or other obstacles.

    Optimized: Uses hybrid spawn algorithm (random attempts + fallback).
    """

    # Number of random attempts before falling back to exhaustive search
    RANDOM_ATTEMPTS = 20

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

        Uses hybrid algorithm:
        1. Fast: Try random positions (O(1) per attempt)
        2. Safe: Exhaustive search only when grid is mostly full

        Args:
            occupied_tiles: Set of (x, y) positions that are occupied
            grid_width: Width of the game grid in tiles
            grid_height: Height of the game grid in tiles

        Returns:
            True if food was spawned successfully, False if no valid position exists
        """
        total_tiles = grid_width * grid_height
        empty_tiles = total_tiles - len(occupied_tiles)

        # If no empty tiles, return False (WIN condition)
        if empty_tiles == 0:
            self._position = None
            return False

        # Phase 1: Fast random attempts (O(1) per attempt)
        # Use more attempts when grid is less full for better distribution
        attempts = min(self.RANDOM_ATTEMPTS, empty_tiles)

        for _ in range(attempts):
            x = random.randint(0, grid_width - 1)
            y = random.randint(0, grid_height - 1)
            pos = (x, y)

            if pos not in occupied_tiles:
                self._position = pos
                return True

        # Phase 2: Exhaustive search (fallback for nearly full grids)
        # Only iterate if random attempts failed (grid is likely >80% full)
        if empty_tiles < total_tiles * 0.2:  # Less than 20% empty
            for x in range(grid_width):
                for y in range(grid_height):
                    pos = (x, y)
                    if pos not in occupied_tiles:
                        self._position = pos
                        return True

        # Should not reach here if empty_tiles > 0, but safety check
        self._position = None
        return False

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
