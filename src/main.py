"""
main.py - Game bootstrap and main loop

This module provides the main game loop, rendering, event handling,
and game initialization.
"""

import sys
import pygame
from config import Config
from board import Board
from snake import Snake
from bot import DefaultBot, AStarBot


def draw_cell(screen: pygame.Surface, pos: tuple, color: tuple, config: Config) -> None:
    """Draw a single grid cell.
    
    Args:
        screen: Pygame surface to draw on
        pos: Cell position as (x, y) tuple
        color: RGB color tuple
        config: Config instance
    """
    rect = pygame.Rect(
        pos[0] * config.CELL_SIZE,
        pos[1] * config.CELL_SIZE,
        config.CELL_SIZE,
        config.CELL_SIZE
    )
    pygame.draw.rect(screen, color, rect)


def display_message(screen: pygame.Surface, text: str, config: Config) -> None:
    """Display centered text message on screen.
    
    Args:
        screen: Pygame surface to draw on
        text: Message to display
        config: Config instance
    """
    font = pygame.font.Font(None, 48)
    text_surface = font.render(text, True, config.COLOR_TEXT)
    text_rect = text_surface.get_rect(
        center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2)
    )
    
    # Draw semi-transparent background
    background = pygame.Surface((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
    background.set_alpha(128)
    background.fill((0, 0, 0))
    screen.blit(background, (0, 0))
    
    # Draw text
    screen.blit(text_surface, text_rect)


def render_game(screen: pygame.Surface, board: Board, snake: Snake, 
                food_pos: tuple, game_over: bool, won: bool, config: Config) -> None:
    """Render the complete game state.
    
    Args:
        screen: Pygame surface to draw on
        board: Board instance
        snake: Snake instance
        food_pos: Food position as (x, y)
        game_over: Whether game is over
        won: Whether player won
        config: Config instance
    """
    # Clear screen
    screen.fill(config.COLOR_BACKGROUND)
    
    # Draw grid lines
    for x in range(0, config.WINDOW_WIDTH, config.CELL_SIZE):
        pygame.draw.line(
            screen, config.COLOR_GRID_LINE,
            (x, 0), (x, config.WINDOW_HEIGHT)
        )
    for y in range(0, config.WINDOW_HEIGHT, config.CELL_SIZE):
        pygame.draw.line(
            screen, config.COLOR_GRID_LINE,
            (0, y), (config.WINDOW_WIDTH, y)
        )
    
    # Draw food
    draw_cell(screen, food_pos, config.COLOR_FOOD, config)
    
    # Draw snake
    for i, segment in enumerate(snake.get_body()):
        color = config.COLOR_SNAKE_HEAD if i == 0 else config.COLOR_SNAKE_BODY
        draw_cell(screen, segment, color, config)
    
    # Draw game over / win text
    if game_over:
        message = "YOU WIN!" if won else "GAME OVER"
        display_message(screen, message, config)


def run_game(use_bot: bool = True) -> None:
    """Main game loop with optional bot control.
    
    Args:
        use_bot: If True, use bot AI; if False, use keyboard controls
    """
    # Initialize pygame
    pygame.init()
    config = Config()
    screen = pygame.display.set_mode((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
    pygame.display.set_caption("Snake Game")
    clock = pygame.time.Clock()
    
    # Initialize game objects
    board = Board(config.GRID_WIDTH, config.GRID_HEIGHT)
    snake = Snake(start_pos=(10, 10), start_direction='RIGHT')
    food_pos = board.place_food(snake.get_occupied_cells())
    bot = AStarBot() if use_bot else None
    
    # Game state
    running = True
    paused = False
    game_over = False
    won = False
    player_direction = 'RIGHT'
    
    # Main loop
    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_p:
                    paused = not paused
                
                # Manual controls (when not using bot)
                if not use_bot:
                    if event.key == pygame.K_UP:
                        player_direction = 'UP'
                    elif event.key == pygame.K_DOWN:
                        player_direction = 'DOWN'
                    elif event.key == pygame.K_LEFT:
                        player_direction = 'LEFT'
                    elif event.key == pygame.K_RIGHT:
                        player_direction = 'RIGHT'
        
        # Game logic
        if not paused and not game_over:
            # Determine next direction
            if use_bot:
                direction = bot.next_move(snake, board, food_pos)
            else:
                direction = player_direction
            
            # Check if will eat food
            head = snake.get_head()
            dx, dy = config.DIRECTIONS[direction]
            next_head = (head[0] + dx, head[1] + dy)
            will_eat_food = (next_head == food_pos)
            
            # Move snake
            snake.move(direction, grow=will_eat_food)
            
            # Check collisions
            new_head = snake.get_head()
            if board.is_wall_collision(*new_head) or snake.check_self_collision():
                game_over = True
            elif will_eat_food:
                # Handle food consumption
                occupied = snake.get_occupied_cells()
                if len(occupied) == config.GRID_WIDTH * config.GRID_HEIGHT:
                    won = True
                    game_over = True
                else:
                    food_pos = board.place_food(occupied)
        
        # Rendering
        render_game(screen, board, snake, food_pos, game_over, won, config)
        
        # Update display
        pygame.display.flip()
        clock.tick(config.FPS)
    
    pygame.quit()


def main():
    """Entry point for the game."""
    # Default: run with bot
    # Change to use_bot=False for manual controls
    run_game(use_bot=True)


if __name__ == '__main__':
    main()
