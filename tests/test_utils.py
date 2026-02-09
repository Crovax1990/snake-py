"""
test_utils.py - Unit tests for utility functions
"""

import pytest
from src.utils import (
    manhattan_distance,
    is_opposite_direction,
    direction_to_vector,
    get_safe_moves
)
from src.board import Board
from src.snake import Snake


class TestUtils:
    """Test cases for utility functions."""
    
    def test_manhattan_distance(self):
        """Test Manhattan distance calculation."""
        assert manhattan_distance((0, 0), (3, 4)) == 7
        assert manhattan_distance((5, 5), (5, 5)) == 0
        assert manhattan_distance((10, 10), (7, 8)) == 5
        assert manhattan_distance((0, 0), (-3, -4)) == 7
    
    def test_is_opposite_direction(self):
        """Test opposite direction detection."""
        assert is_opposite_direction('UP', 'DOWN') == True
        assert is_opposite_direction('DOWN', 'UP') == True
        assert is_opposite_direction('LEFT', 'RIGHT') == True
        assert is_opposite_direction('RIGHT', 'LEFT') == True
        
        assert is_opposite_direction('UP', 'LEFT') == False
        assert is_opposite_direction('DOWN', 'RIGHT') == False
        assert is_opposite_direction('UP', 'UP') == False
    
    def test_direction_to_vector(self):
        """Test direction to vector conversion."""
        assert direction_to_vector('UP') == (0, -1)
        assert direction_to_vector('DOWN') == (0, 1)
        assert direction_to_vector('LEFT') == (-1, 0)
        assert direction_to_vector('RIGHT') == (1, 0)
        assert direction_to_vector('INVALID') == (0, 0)
    
    def test_get_safe_moves_all_safe(self):
        """Test safe moves when most directions are safe."""
        board = Board(20, 20)
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        
        safe = get_safe_moves(snake, board)
        
        # Snake has 3 segments going LEFT from (10,10), so LEFT is blocked
        # Only UP, DOWN, RIGHT should be safe
        assert len(safe) == 3
        assert 'UP' in safe
        assert 'DOWN' in safe
        assert 'RIGHT' in safe
    
    def test_get_safe_moves_near_wall(self):
        """Test safe moves when near wall."""
        board = Board(20, 20)
        snake = Snake(start_pos=(0, 10), start_direction='RIGHT')
        
        safe = get_safe_moves(snake, board)
        
        # LEFT should not be safe (wall)
        assert 'LEFT' not in safe
        assert len(safe) == 3
    
    def test_get_safe_moves_with_body(self):
        """Test safe moves avoids snake body."""
        board = Board(20, 20)
        snake = Snake(start_pos=(10, 10), start_direction='DOWN')
        
        # Grow snake to create body behind
        for _ in range(5):
            snake.move('DOWN', grow=True)
        
        safe = get_safe_moves(snake, board)
        
        # Should have some safe moves
        assert len(safe) > 0
        # Each safe move should not collide
        for direction in safe:
            dx, dy = direction_to_vector(direction)
            head = snake.get_head()
            new_pos = (head[0] + dx, head[1] + dy)
            assert new_pos not in snake.get_occupied_cells()
