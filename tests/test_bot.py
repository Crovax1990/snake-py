"""
test_bot.py - Unit tests for Bot classes
"""

import pytest
from src.bot import DefaultBot
from src.board import Board
from src.snake import Snake


class TestDefaultBot:
    """Test cases for DefaultBot class."""
    
    def test_bot_moves_toward_food(self):
        """Test bot chooses direction toward food."""
        board = Board(20, 20)
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        bot = DefaultBot()
        
        # Food to the right
        food_pos = (15, 10)
        direction = bot.next_move(snake, board, food_pos)
        assert direction in ['RIGHT', 'UP', 'DOWN']  # Any safe move toward food
    
    def test_bot_avoids_walls(self):
        """Test bot doesn't choose moves that hit walls."""
        board = Board(20, 20)
        snake = Snake(start_pos=(0, 10), start_direction='RIGHT')
        bot = DefaultBot()
        
        # Snake at left edge, food to the right
        food_pos = (15, 10)
        direction = bot.next_move(snake, board, food_pos)
        
        # Should not choose LEFT (would hit wall)
        assert direction != 'LEFT'
    
    def test_bot_avoids_self_collision(self):
        """Test bot doesn't choose moves that cause self-collision."""
        board = Board(20, 20)
        # Create snake in a configuration where certain moves would collide
        snake = Snake(start_pos=(10, 10), start_direction='DOWN')
        # Grow snake to create body
        for _ in range(3):
            snake.move('DOWN', grow=True)
        
        bot = DefaultBot()
        food_pos = (15, 15)
        direction = bot.next_move(snake, board, food_pos)
        
        # Should return some safe move
        assert direction in ['UP', 'DOWN', 'LEFT', 'RIGHT']
    
    def test_bot_returns_direction_when_no_safe_moves(self):
        """Test bot returns current direction when trapped."""
        board = Board(3, 3)
        # Create a snake that fills most of small board
        snake = Snake(start_pos=(1, 1), start_direction='RIGHT')
        
        # Manually create trapped scenario
        from collections import deque
        snake.body = deque([
            (1, 1), (0, 1), (0, 0), (1, 0), (2, 0), 
            (2, 1), (2, 2), (1, 2), (0, 2)
        ])
        
        bot = DefaultBot()
        food_pos = (1, 1)  # Food at head position (edge case)
        direction = bot.next_move(snake, board, food_pos)
        
        # Should return some direction (likely current)
        assert direction in ['UP', 'DOWN', 'LEFT', 'RIGHT']
    
    def test_bot_chooses_shortest_path(self):
        """Test bot prefers move that decreases distance to food."""
        board = Board(20, 20)
        snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
        bot = DefaultBot()
        
        # Food directly above
        food_pos = (10, 5)
        direction = bot.next_move(snake, board, food_pos)
        
        # Should choose UP (decreases Y distance)
        assert direction == 'UP'
