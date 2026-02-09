"""
utils.py - Helper functions and utilities

This module provides utility functions for pathfinding, direction handling,
and common game operations.
"""

from typing import List, Tuple, Set
from config import Config


def manhattan_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
    """Calculate Manhattan distance between two positions.
    
    Args:
        pos1: First position as (x, y) tuple
        pos2: Second position as (x, y) tuple
        
    Returns:
        Manhattan distance as integer
    """
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def is_opposite_direction(dir1: str, dir2: str) -> bool:
    """Check if two directions are opposite (180°).
    
    Args:
        dir1: First direction ('UP', 'DOWN', 'LEFT', 'RIGHT')
        dir2: Second direction
        
    Returns:
        True if directions are opposite
    """
    config = Config()
    return config.OPPOSITES.get(dir1) == dir2


def direction_to_vector(direction: str) -> Tuple[int, int]:
    """Convert direction string to (dx, dy) vector.
    
    Args:
        direction: Direction as string ('UP', 'DOWN', 'LEFT', 'RIGHT')
        
    Returns:
        Direction vector as (dx, dy) tuple
    """
    config = Config()
    return config.DIRECTIONS.get(direction, (0, 0))


def get_safe_moves(snake, board) -> List[str]:
    """Return list of directions that don't cause immediate collision.
    
    Args:
        snake: Snake instance
        board: Board instance
        
    Returns:
        List of safe direction strings
    """
    head = snake.get_head()
    occupied = snake.get_occupied_cells()
    safe = []
    
    config = Config()
    for direction in ['UP', 'DOWN', 'LEFT', 'RIGHT']:
        dx, dy = config.DIRECTIONS[direction]
        new_pos = (head[0] + dx, head[1] + dy)
        
        # Check if move is safe (not wall, not self)
        if not board.is_wall_collision(*new_pos) and new_pos not in occupied:
            safe.append(direction)
    
    return safe
