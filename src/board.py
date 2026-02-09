"""
board.py - Grid management and collision detection

This module provides the Board class for managing the game grid,
food placement, and collision detection.
"""

import random
from typing import Tuple, Set, List


class Board:
    """Represents the game board/grid."""
    
    def __init__(self, width: int, height: int):
        """Initialize board with given dimensions.
        
        Args:
            width: Grid width in cells
            height: Grid height in cells
        """
        self.width = width
        self.height = height
    
    def place_food(self, occupied_cells: Set[Tuple[int, int]]) -> Tuple[int, int]:
        """Place food at a random unoccupied cell.
        
        Args:
            occupied_cells: Set of (x, y) positions currently occupied
            
        Returns:
            Tuple (x, y) of food position
            
        Raises:
            ValueError: If no free cells available
        """
        all_cells = self.get_all_cells()
        free_cells = [cell for cell in all_cells if cell not in occupied_cells]
        
        if not free_cells:
            raise ValueError("No free cells available for food placement")
        
        return random.choice(free_cells)
    
    def is_cell_free(self, x: int, y: int, occupied_cells: Set[Tuple[int, int]]) -> bool:
        """Check if cell is within bounds and not occupied.
        
        Args:
            x: X coordinate
            y: Y coordinate
            occupied_cells: Set of occupied positions
            
        Returns:
            True if cell is free and within bounds
        """
        return (
            0 <= x < self.width and
            0 <= y < self.height and
            (x, y) not in occupied_cells
        )
    
    def is_wall_collision(self, x: int, y: int) -> bool:
        """Check if position is outside grid bounds.
        
        Args:
            x: X coordinate
            y: Y coordinate
            
        Returns:
            True if position collides with wall (outside bounds)
        """
        return x < 0 or x >= self.width or y < 0 or y >= self.height
    
    def get_all_cells(self) -> List[Tuple[int, int]]:
        """Return list of all valid grid coordinates.
        
        Returns:
            List of (x, y) tuples for all cells
        """
        return [(x, y) for x in range(self.width) for y in range(self.height)]
