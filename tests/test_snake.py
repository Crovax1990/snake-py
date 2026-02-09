"""
test_snake.py - Unit tests for Snake class
"""

import pytest
from collections import deque
from src.snake import Snake


class TestSnake:
    """Test cases for Snake class."""
    
    def test_snake_initialization(self):
        """Test snake initializes with correct properties."""
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        
        assert snake.get_head() == (10, 10)
        assert snake.length == 3
        assert snake.direction == 'RIGHT'
    
    def test_move_without_growth(self):
        """Test snake moves without changing length."""
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        initial_length = snake.length
        
        snake.move('RIGHT', grow=False)
        
        assert snake.length == initial_length
        assert snake.get_head() == (11, 10)
    
    def test_move_with_growth(self):
        """Test snake grows when eating food."""
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        initial_length = snake.length
        
        snake.move('RIGHT', grow=True)
        
        assert snake.length == initial_length + 1
        assert snake.get_head() == (11, 10)
    
    def test_move_direction_changes(self):
        """Test snake can change direction."""
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        
        snake.move('UP', grow=False)
        assert snake.get_head() == (10, 9)
        
        snake.move('LEFT', grow=False)
        assert snake.get_head() == (9, 9)
    
    def test_prevents_180_degree_turn(self):
        """Test snake cannot reverse 180 degrees."""
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        
        # Try to move LEFT (opposite of RIGHT)
        snake.move('LEFT', grow=False)
        
        # Should continue RIGHT instead
        assert snake.get_head() == (11, 10)
    
    def test_self_collision_detected(self):
        """Test self-collision detection works."""
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        
        # Initially no collision
        assert snake.check_self_collision() == False
        
        # Manually create collision scenario
        snake.body = deque([(10, 10), (9, 10), (8, 10), (8, 9), (9, 9), (10, 9)])
        # Head at (10, 10), body includes (10, 10) at end - but we need head in body[1:]
        
        # Actually create real collision
        snake.body = deque([(10, 10), (11, 10), (12, 10), (12, 11), (11, 11), (10, 11), (10, 10)])
        assert snake.check_self_collision() == True
    
    def test_no_self_collision(self):
        """Test normal movement doesn't trigger collision."""
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        
        for _ in range(5):
            snake.move('RIGHT', grow=False)
            assert snake.check_self_collision() == False
    
    def test_get_occupied_cells(self):
        """Test getting all occupied cells returns correct set."""
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        occupied = snake.get_occupied_cells()
        
        assert len(occupied) == 3
        assert isinstance(occupied, set)
        assert (10, 10) in occupied
    
    def test_body_is_deque(self):
        """Test body uses deque for efficiency."""
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        assert isinstance(snake.get_body(), deque)
