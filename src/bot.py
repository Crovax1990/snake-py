"""
bot.py - Bot interface and AI strategies

This module provides the Bot base class and various AI implementations
for automated snake gameplay.
"""

from abc import ABC, abstractmethod
from typing import Tuple
import random
from utils import manhattan_distance, get_safe_moves, direction_to_vector
from config import Config


class Bot(ABC):
    """Abstract base class for snake AI bots."""
    
    @abstractmethod
    def next_move(self, snake, board, food_pos: Tuple[int, int]) -> str:
        """Determine next move direction based on game state.
        
        Args:
            snake: Snake instance
            board: Board instance
            food_pos: Current food position as (x, y)
            
        Returns:
            Direction string ('UP', 'DOWN', 'LEFT', 'RIGHT')
        """
        pass


class DefaultBot(Bot):
    """Simple greedy bot that moves toward food."""
    
    def next_move(self, snake, board, food_pos: Tuple[int, int]) -> str:
        """Simple greedy strategy moving toward food.
        
        Args:
            snake: Snake instance
            board: Board instance
            food_pos: Current food position as (x, y)
            
        Returns:
            Direction that decreases distance to food, or any safe move
        """
        head = snake.get_head()
        safe_moves = get_safe_moves(snake, board)
        
        # If no safe moves, continue current direction (will die)
        if not safe_moves:
            return snake.direction
        
        # Find move that gets closest to food
        best_move = None
        best_distance = float('inf')
        
        config = Config()
        for direction in safe_moves:
            dx, dy = config.DIRECTIONS[direction]
            new_pos = (head[0] + dx, head[1] + dy)
            dist = manhattan_distance(new_pos, food_pos)
            
            if dist < best_distance:
                best_distance = dist
                best_move = direction
        
        return best_move if best_move else safe_moves[0]
