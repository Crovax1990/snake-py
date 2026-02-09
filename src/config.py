"""
config.py - Game configuration and constants

This module provides the Config dataclass containing all game constants
including grid dimensions, display settings, colors, and direction vectors.
"""

from dataclasses import dataclass, field


@dataclass
class Config:
    """Game configuration constants."""
    
    # Grid settings
    GRID_WIDTH: int = 20
    GRID_HEIGHT: int = 20
    CELL_SIZE: int = 20
    
    # Display settings
    WINDOW_WIDTH: int = GRID_WIDTH * CELL_SIZE
    WINDOW_HEIGHT: int = GRID_HEIGHT * CELL_SIZE
    FPS: int = 10
    
    # Colors (RGB tuples)
    COLOR_BACKGROUND: tuple = (0, 0, 0)
    COLOR_GRID_LINE: tuple = (40, 40, 40)
    COLOR_SNAKE_HEAD: tuple = (0, 100, 0)
    COLOR_SNAKE_BODY: tuple = (0, 200, 0)
    COLOR_FOOD: tuple = (255, 0, 0)
    COLOR_TEXT: tuple = (255, 255, 255)
    
    # Directions
    DIRECTIONS: dict = field(default_factory=lambda: {
        'UP': (0, -1),
        'DOWN': (0, 1),
        'LEFT': (-1, 0),
        'RIGHT': (1, 0)
    })
    
    # Opposite directions (for preventing 180° turns)
    OPPOSITES: dict = field(default_factory=lambda: {
        'UP': 'DOWN',
        'DOWN': 'UP',
        'LEFT': 'RIGHT',
        'RIGHT': 'LEFT'
    })
