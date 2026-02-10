"""
bot.py - Bot interface and AI strategies

This module provides the Bot base class and various AI implementations
for automated snake gameplay.
"""

from abc import ABC, abstractmethod
import heapq
from typing import Tuple, List, Dict, Optional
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


class AStarBot(Bot):
    """More advanced bot using A* pathfinding to reach food."""
    
    def next_move(self, snake, board, food_pos: Tuple[int, int]) -> str:
        """Find the shortest safe path to food using A*.
        
        Args:
            snake: Snake instance
            board: Board instance
            food_pos: Current food position as (x, y)
            
        Returns:
            Direction of the first step in the optimal path
        """
        start = snake.get_head()
        path = self._astar(start, food_pos, snake, board)
        
        if path and len(path) > 1:
            next_pos = path[1]
            return self._get_direction(start, next_pos)
        
        # Fallback to greedy if no path found
        return DefaultBot().next_move(snake, board, food_pos)

    def _astar(self, start: Tuple[int, int], goal: Tuple[int, int], snake, board) -> Optional[List[Tuple[int, int]]]:
        """A* search implementation."""
        frontend = [(0, start)]
        came_from = {start: None}
        cost_so_far = {start: 0}
        
        occupied = snake.get_occupied_cells()
        config = Config()
        
        while frontend:
            _, current = heapq.heappop(frontend)
            
            if current == goal:
                # Reconstruct path
                path = []
                while current:
                    path.append(current)
                    current = came_from[current]
                return path[::-1]
            
            for direction in ['UP', 'DOWN', 'LEFT', 'RIGHT']:
                dx, dy = config.DIRECTIONS[direction]
                neighbor = (current[0] + dx, current[1] + dy)
                
                # Check bounds and collisions
                # Note: We consider all snake body parts as static obstacles for A*
                # In more advanced bots, we might predict tails moving away.
                if neighbor != goal and (board.is_wall_collision(*neighbor) or neighbor in occupied):
                    continue
                
                new_cost = cost_so_far[current] + 1
                if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                    cost_so_far[neighbor] = new_cost
                    priority = new_cost + manhattan_distance(neighbor, goal)
                    heapq.heappush(frontend, (priority, neighbor))
                    came_from[neighbor] = current
                    
        return None

    def _get_direction(self, start: Tuple[int, int], next_pos: Tuple[int, int]) -> str:
        """Convert two adjacent positions back into a direction string."""
        dx = next_pos[0] - start[0]
        dy = next_pos[1] - start[1]
        
        config = Config()
        for direction, vector in config.DIRECTIONS.items():
            if vector == (dx, dy):
                return direction
        return 'UP'  # Should not happen if positions are adjacent
