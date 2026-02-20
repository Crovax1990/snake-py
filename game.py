"""Game logic and rendering module for the Snake game."""

import os
from dataclasses import dataclass
from enum import Enum, auto
from typing import Set, Tuple, Optional, List

import pygame

from snake import Snake, Direction
from food import Food


class GameState(Enum):
    """Enumeration of possible game states."""

    RUNNING = auto()
    GAME_OVER = auto()
    WIN = auto()


@dataclass
class GameConfig:
    """Configuration settings for the game."""

    screen_width: int = 800
    screen_height: int = 600
    tile_size: int = 20
    game_speed: int = 5  # Tiles per second (frames per second)

    @property
    def grid_width(self) -> int:
        """Calculate grid width in tiles."""
        return self.screen_width // self.tile_size

    @property
    def grid_height(self) -> int:
        """Calculate grid height in tiles."""
        return self.screen_height // self.tile_size

    @property
    def max_score(self) -> int:
        """Calculate maximum possible score (entire grid filled)."""
        return self.grid_width * self.grid_height


# Color definitions
class Colors:
    """Color constants for the game."""

    BACKGROUND = (20, 20, 30)
    GRID_LINE = (40, 40, 50)
    SNAKE_HEAD = (0, 200, 100)
    SNAKE_BODY = (0, 160, 80)
    SNAKE_TAIL = (0, 120, 60)
    FOOD = (255, 80, 80)
    TEXT = (255, 255, 255)
    GAME_OVER = (255, 100, 100)
    WIN = (100, 255, 100)
    BORDER = (60, 60, 80)


class Game:
    """
    Main game class that manages game state, rendering, and logic.

    This class integrates the Snake and Food entities, handles collisions,
    rendering, and provides an API for the bot to query game state.
    """

    def __init__(
        self, config: Optional[GameConfig] = None, headless: bool = False
    ) -> None:
        """
        Initialize the game with optional configuration.

        Args:
            config: Game configuration settings. Uses defaults if not provided.
            headless: If True, disables display rendering for batch execution.
        """
        self._config = config or GameConfig()
        self._headless = headless
        self._screen: Optional[pygame.Surface] = None
        self._font: Optional[pygame.font.Font] = None
        self._collision_type: str = ""  # Track collision type for audit

        # Game entities
        start_x = self._config.grid_width // 4
        start_y = self._config.grid_height // 2
        self._snake = Snake(start_x, start_y)
        self._food = Food()

        # Game state
        self._state = GameState.RUNNING
        self._score = 0
        self._moves = 0  # Track number of moves for audit

        # Initialize food position
        self._food.spawn(
            self.get_occupied_tiles(), self._config.grid_width, self._config.grid_height
        )

    @property
    def config(self) -> GameConfig:
        """Return the game configuration."""
        return self._config

    @property
    def state(self) -> GameState:
        """Return the current game state."""
        return self._state

    @property
    def score(self) -> int:
        """Return the current score."""
        return self._score

    @property
    def is_running(self) -> bool:
        """Check if the game is still running."""
        return self._state == GameState.RUNNING

    @property
    def is_game_over(self) -> bool:
        """Check if the game has ended (win or lose)."""
        return self._state in (GameState.GAME_OVER, GameState.WIN)

    @property
    def snake(self) -> Snake:
        """Return the snake entity."""
        return self._snake

    @property
    def food(self) -> Food:
        """Return the food entity."""
        return self._food

    @property
    def moves(self) -> int:
        """Return the number of moves made."""
        return self._moves

    @property
    def collision_type(self) -> str:
        """Return the collision type for audit logging."""
        return self._collision_type

    # ========== Bot API Methods ==========

    def get_snake_head_position(self) -> Tuple[int, int]:
        """Return the current position of the snake's head."""
        return self._snake.head

    def get_food_position(self) -> Optional[Tuple[int, int]]:
        """Return the current position of the food."""
        return self._food.position

    def get_snake_tail_position(self) -> Tuple[int, int]:
        """Return the current position of the snake's tail."""
        return self._snake.tail

    def get_occupied_tiles(self, include_food: bool = False) -> Set[Tuple[int, int]]:
        """
        Return a set of all occupied tile positions.

        This includes the snake's body and implicitly the borders
        (since valid positions are within grid bounds).

        Optimized: Uses cached body_set for O(1) copy operation.

        Args:
            include_food: Whether to include the food position as occupied

        Returns:
            Set of (x, y) tuples representing occupied positions
        """
        # O(n) copy but using the cached set is still faster than list->set conversion
        occupied = self._snake.body_set.copy()
        if include_food and self._food.position:
            occupied.add(self._food.position)
        return occupied

    def get_obstacles(self) -> Set[Tuple[int, int]]:
        """
        Return a set of obstacle positions (snake body without head).

        For pathfinding, the head is not an obstacle since it's the start point.

        Optimized: Uses snake's get_obstacles() for O(1) operation.

        Returns:
            Set of (x, y) tuples representing obstacle positions
        """
        return self._snake.get_obstacles()

    def is_valid_position(self, x: int, y: int) -> bool:
        """
        Check if a position is valid (within grid and not occupied by snake body).

        Optimized: O(1) using body_set lookup.

        Args:
            x: X-coordinate to check
            y: Y-coordinate to check

        Returns:
            True if the position is valid, False otherwise
        """
        # Check grid boundaries
        if not (0 <= x < self._config.grid_width and 0 <= y < self._config.grid_height):
            return False

        # O(1) check using body_set, excluding head
        if self._snake.is_position_in_body((x, y), exclude_head=True):
            return False

        return True

    def get_grid_dimensions(self) -> Tuple[int, int]:
        """Return the grid dimensions as (width, height) in tiles."""
        return (self._config.grid_width, self._config.grid_height)

    # ========== Game Logic Methods ==========

    def change_snake_direction(self, direction: Direction) -> bool:
        """
        Attempt to change the snake's direction.

        Args:
            direction: The new direction to set

        Returns:
            True if direction was changed, False if invalid (180-degree turn)
        """
        return self._snake.change_direction(direction)

    def update(self) -> None:
        """
        Update the game state for one frame.

        Moves the snake, checks for collisions, handles food consumption,
        and updates game state accordingly.

        Collision detection happens BEFORE the move to correctly handle
        the case where the head moves to where the tail was (which is not
        a collision since the tail moves away).
        """
        if not self.is_running:
            return

        # Calculate next head position BEFORE moving
        next_head = self._snake.get_next_head_position()
        self._moves += 1

        # Check for wall collision BEFORE moving
        if not (
            0 <= next_head[0] < self._config.grid_width
            and 0 <= next_head[1] < self._config.grid_height
        ):
            self._state = GameState.GAME_OVER
            self._collision_type = "COLLISION_WALL"
            return

        # Check for self-collision BEFORE moving
        if self._snake.would_collide(next_head):
            self._state = GameState.GAME_OVER
            self._collision_type = "COLLISION_SELF"
            return

        # Now move the snake (collision checks passed)
        new_head = self._snake.move()

        # Check for food consumption
        if new_head == self._food.position:
            self._score += 1
            self._snake.grow()

            # Spawn new food
            if not self._food.spawn(
                self.get_occupied_tiles(),
                self._config.grid_width,
                self._config.grid_height,
            ):
                # No valid positions - snake fills entire grid - WIN!
                self._state = GameState.WIN
                self._collision_type = "WIN"

    def reset(self) -> None:
        """Reset the game to its initial state."""
        start_x = self._config.grid_width // 4
        start_y = self._config.grid_height // 2
        self._snake.reset(start_x, start_y)
        self._food.reset()
        self._state = GameState.RUNNING
        self._score = 0
        self._moves = 0
        self._collision_type = ""

        # Initialize food position
        self._food.spawn(
            self.get_occupied_tiles(), self._config.grid_width, self._config.grid_height
        )

    # ========== Rendering Methods ==========

    def init_display(self) -> Optional[pygame.Surface]:
        """
        Initialize the Pygame display.

        Returns:
            The initialized screen surface, or None if headless
        """
        if self._headless:
            # Set dummy video driver for headless mode
            os.environ["SDL_VIDEODRIVER"] = "dummy"

        pygame.init()

        if self._headless:
            # Create a minimal surface for headless mode
            self._screen = pygame.display.set_mode((1, 1))
            return self._screen

        self._screen = pygame.display.set_mode(
            (self._config.screen_width, self._config.screen_height)
        )
        pygame.display.set_caption("Snake AI - Bot Edition")
        self._font = pygame.font.Font(None, 36)
        return self._screen

    def draw(self, screen: Optional[pygame.Surface] = None) -> None:
        """
        Draw the current game state to the screen.

        Args:
            screen: The screen surface to draw on. Uses internal screen if not provided.
        """
        # Skip rendering in headless mode
        if self._headless:
            return

        screen = screen or self._screen
        if screen is None:
            return

        # Clear screen
        screen.fill(Colors.BACKGROUND)

        # Draw grid lines (subtle)
        self._draw_grid(screen)

        # Draw food
        if self._food.position:
            self._draw_tile(
                screen, self._food.position[0], self._food.position[1], Colors.FOOD
            )

        # Draw snake
        self._draw_snake(screen)

        # Draw border
        self._draw_border(screen)

        # Draw score
        self._draw_score(screen)

        # Draw game over or win message
        if self._state == GameState.GAME_OVER:
            self._draw_message(screen, "GAME OVER", Colors.GAME_OVER)
        elif self._state == GameState.WIN:
            self._draw_message(screen, "YOU WIN!", Colors.WIN)

        # Update display
        pygame.display.flip()

    def _draw_grid(self, screen: pygame.Surface) -> None:
        """Draw subtle grid lines."""
        tile_size = self._config.tile_size

        for x in range(0, self._config.screen_width, tile_size):
            pygame.draw.line(
                screen, Colors.GRID_LINE, (x, 0), (x, self._config.screen_height)
            )
        for y in range(0, self._config.screen_height, tile_size):
            pygame.draw.line(
                screen, Colors.GRID_LINE, (0, y), (self._config.screen_width, y)
            )

    def _draw_tile(
        self,
        screen: pygame.Surface,
        x: int,
        y: int,
        color: Tuple[int, int, int],
        padding: int = 1,
    ) -> None:
        """Draw a single tile at the specified grid position."""
        tile_size = self._config.tile_size
        rect = pygame.Rect(
            x * tile_size + padding,
            y * tile_size + padding,
            tile_size - 2 * padding,
            tile_size - 2 * padding,
        )
        pygame.draw.rect(screen, color, rect, border_radius=4)

    def _draw_snake(self, screen: pygame.Surface) -> None:
        """Draw the snake with gradient coloring."""
        body = self._snake.body

        for i, (x, y) in enumerate(body):
            if i == 0:
                # Head
                color = Colors.SNAKE_HEAD
            elif i == len(body) - 1:
                # Tail
                color = Colors.SNAKE_TAIL
            else:
                # Body - interpolate color
                ratio = i / len(body)
                color = self._interpolate_color(
                    Colors.SNAKE_BODY, Colors.SNAKE_TAIL, ratio
                )

            self._draw_tile(screen, x, y, color)

    def _interpolate_color(
        self, color1: Tuple[int, int, int], color2: Tuple[int, int, int], ratio: float
    ) -> Tuple[int, int, int]:
        """Interpolate between two colors."""
        r = int(color1[0] + (color2[0] - color1[0]) * ratio)
        g = int(color1[1] + (color2[1] - color1[1]) * ratio)
        b = int(color1[2] + (color2[2] - color1[2]) * ratio)
        return (r, g, b)

    def _draw_border(self, screen: pygame.Surface) -> None:
        """Draw a border around the game area."""
        pygame.draw.rect(
            screen,
            Colors.BORDER,
            (0, 0, self._config.screen_width, self._config.screen_height),
            3,
        )

    def _draw_score(self, screen: pygame.Surface) -> None:
        """Draw the current score."""
        if self._font is None:
            return
        score_text = f"Score: {self._score} / {self._config.max_score}"
        text_surface = self._font.render(score_text, True, Colors.TEXT)
        screen.blit(text_surface, (10, 10))

    def _draw_message(
        self, screen: pygame.Surface, message: str, color: Tuple[int, int, int]
    ) -> None:
        """Draw a centered message on the screen."""
        if self._font is None:
            return

        # Create semi-transparent overlay
        overlay = pygame.Surface(
            (self._config.screen_width, self._config.screen_height)
        )
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        # Draw message
        text_surface = self._font.render(message, True, color)
        text_rect = text_surface.get_rect(
            center=(self._config.screen_width // 2, self._config.screen_height // 2)
        )
        screen.blit(text_surface, text_rect)

        # Draw restart instruction
        restart_text = "Press R to Restart or ESC to Quit"
        restart_surface = self._font.render(restart_text, True, Colors.TEXT)
        restart_rect = restart_surface.get_rect(
            center=(
                self._config.screen_width // 2,
                self._config.screen_height // 2 + 40,
            )
        )
        screen.blit(restart_surface, restart_rect)
