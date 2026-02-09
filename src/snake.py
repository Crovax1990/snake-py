"""
snake.py - Snake state and movement logic

This module provides the Snake class for managing snake state, movement,
growth, and collision detection.
"""

from collections import deque
from typing import Tuple, Set, Deque
from config import Config


class Snake:
    """Represents the snake entity."""
    
    def __init__(self, start_pos: Tuple[int, int], start_direction: str):
        """Initialize snake with starting position and direction.
        
        Args:
            start_pos: Starting position as (x, y) tuple
            start_direction: Initial direction ('UP', 'DOWN', 'LEFT', 'RIGHT')
        """
        self.direction = start_direction
        self.body: Deque[Tuple[int, int]] = deque([start_pos])
        
        # Add initial body segments behind the head
        config = Config()
        dx, dy = config.DIRECTIONS[start_direction]
        # Add 2 more segments going backwards
        for i in range(1, 3):
            prev_segment = self.body[-1]
            new_segment = (prev_segment[0] - dx, prev_segment[1] - dy)
            self.body.append(new_segment)
    
    def move(self, direction: str, grow: bool = False) -> None:
        """Move snake in given direction, optionally grow.
        
        Args:
            direction: Direction to move ('UP', 'DOWN', 'LEFT', 'RIGHT')
            grow: If True, snake grows (doesn't remove tail)
        """
        # Prevent 180° turns
        config = Config()
        if config.OPPOSITES.get(self.direction) == direction:
            direction = self.direction
        
        self.direction = direction
        
        # Calculate new head position
        head = self.get_head()
        dx, dy = config.DIRECTIONS[direction]
        new_head = (head[0] + dx, head[1] + dy)
        
        # Add new head
        self.body.appendleft(new_head)
        
        # Remove tail unless growing
        if not grow:
            self.body.pop()
    
    def get_head(self) -> Tuple[int, int]:
        """Return current head position.
        
        Returns:
            Head position as (x, y) tuple
        """
        return self.body[0]
    
    def get_body(self) -> Deque[Tuple[int, int]]:
        """Return snake body as deque.
        
        Returns:
            Deque of (x, y) positions
        """
        return self.body
    
    def check_self_collision(self) -> bool:
        """Check if head collides with body.
        
        Returns:
            True if head position exists in body segments
        """
        head = self.get_head()
        # Check if head is in any body segment (excluding head itself)
        return head in list(self.body)[1:]
    
    def get_occupied_cells(self) -> Set[Tuple[int, int]]:
        """Return set of all cells occupied by snake.
        
        Returns:
            Set of (x, y) positions
        """
        return set(self.body)
    
    @property
    def length(self) -> int:
        """Return current snake length.
        
        Returns:
            Number of body segments
        """
        return len(self.body)
