"""Main entry point for the Snake game with AI Bot - Optimized with multiprocessing."""

import multiprocessing as mp
import os
import sys
import argparse
from dataclasses import dataclass
from typing import Optional, Tuple

import pygame

from game import Game, GameConfig, GameState
from bot import Bot, BotStrategy
from snake import Direction
from audit_logger import AuditLogger, BatchStatistics
from hamiltonian_bot import HamiltonianBot


# Number of physical CPU cores for parallel execution
NUM_WORKERS = 8


@dataclass
class WorkerConfig:
    """Configuration passed to worker processes."""

    screen_width: int
    screen_height: int
    tile_size: int
    strategy_name: str
    max_moves: int
    run_id: int


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Snake Game with AI Bot - Watch the bot play Snake!"
    )

    # Display settings
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run in headless mode (no display, for batch testing)",
    )

    # Batch execution
    parser.add_argument(
        "--runs",
        type=int,
        default=1,
        help="Number of games to run in batch mode (default: 1)",
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=NUM_WORKERS,
        help=f"Number of parallel workers for batch mode (default: {NUM_WORKERS})",
    )

    # Game settings
    parser.add_argument(
        "--speed",
        "-s",
        type=int,
        default=5,
        help="Game speed in tiles per second (default: 5)",
    )

    parser.add_argument(
        "--width", type=int, default=800, help="Screen width in pixels (default: 800)"
    )

    parser.add_argument(
        "--height", type=int, default=600, help="Screen height in pixels (default: 600)"
    )

    parser.add_argument(
        "--tile-size",
        type=int,
        default=20,
        help="Size of each tile in pixels (default: 20)",
    )

    # Strategy selection
    parser.add_argument(
        "--strategy",
        type=str,
        choices=["greedy", "bfs", "safe_bfs", "astar", "hamiltonian"],
        default="astar",
        help="Bot strategy: greedy, bfs, safe_bfs, astar, or hamiltonian (default: astar)",
    )

    parser.add_argument(
        "--astar", action="store_true", help="Shortcut for --strategy astar"
    )

    parser.add_argument(
        "--hamiltonian",
        action="store_true",
        help="Shortcut for --strategy hamiltonian (Hamiltonian cycle with shortcuts)",
    )

    parser.add_argument(
        "--manual",
        "-m",
        action="store_true",
        help="Enable manual control (use arrow keys)",
    )

    return parser.parse_args()


def get_strategy_from_string(strategy_name: str) -> BotStrategy:
    """Convert strategy name string to BotStrategy enum."""
    strategy_map = {
        "greedy": BotStrategy.GREEDY,
        "bfs": BotStrategy.BFS,
        "safe_bfs": BotStrategy.SAFE_BFS,
        "astar": BotStrategy.ASTAR,
        "hamiltonian": BotStrategy.HAMILTONIAN,
    }
    return strategy_map.get(strategy_name.lower(), BotStrategy.ASTAR)


def create_bot(strategy: BotStrategy, grid_width: int, grid_height: int):
    """
    Create a bot instance based on the strategy.

    For Hamiltonian strategy, creates a HamiltonianBot.
    For other strategies, creates a regular Bot.

    Args:
        strategy: The bot strategy to use
        grid_width: Grid width in cells
        grid_height: Grid height in cells

    Returns:
        Bot or HamiltonianBot instance
    """
    if strategy == BotStrategy.HAMILTONIAN:
        return HamiltonianBot(grid_width, grid_height, enable_shortcuts=True)
    else:
        return Bot(strategy)


def worker_run_game(config: WorkerConfig) -> dict:
    """
    Worker function to run a single game in headless mode.

    This function is designed to be run in a separate process.
    It avoids pygame initialization overhead for maximum speed.

    Args:
        config: Worker configuration

    Returns:
        Dictionary with game results
    """
    # Set environment before any pygame import in the worker
    os.environ["SDL_VIDEODRIVER"] = "dummy"

    # Import inside worker to avoid pygame initialization in main process
    from game import Game, GameConfig
    from bot import Bot, BotStrategy
    from hamiltonian_bot import HamiltonianBot

    # Create game configuration
    game_config = GameConfig(
        screen_width=config.screen_width,
        screen_height=config.screen_height,
        tile_size=config.tile_size,
        game_speed=5,  # Not used in headless
    )

    strategy = get_strategy_from_string(config.strategy_name)

    # Create game and bot
    game = Game(game_config, headless=True)

    # Use create_bot equivalent for Hamiltonian support
    if strategy == BotStrategy.HAMILTONIAN:
        bot = HamiltonianBot(
            game_config.grid_width, game_config.grid_height, enable_shortcuts=True
        )
    else:
        bot = Bot(strategy)

    # Minimal pygame initialization for headless
    pygame.init()
    pygame.display.set_mode((1, 1))

    # Run game loop
    while game.is_running and game.moves < config.max_moves:
        direction = bot.get_next_move(game)
        game.change_snake_direction(direction)
        game.update()

    pygame.quit()

    # Compile results
    return {
        "strategy": strategy.name,
        "moves": game.moves,
        "score": game.score,
        "max_tiles": game_config.max_score,
        "avg_time_per_move": bot.average_move_time,
        "result": game.collision_type if game.collision_type else "UNKNOWN",
        "grid_size": f"{game_config.grid_width}x{game_config.grid_height}",
        "run_id": config.run_id,
    }


def run_single_game(
    config: GameConfig,
    strategy: BotStrategy,
    headless: bool,
    manual_mode: bool,
    max_moves: int = 10000,
) -> dict:
    """
    Run a single game and return the results.

    Args:
        config: Game configuration
        strategy: Bot strategy to use
        headless: Whether to run in headless mode
        manual_mode: Whether to enable manual control
        max_moves: Maximum number of moves before forcing game end (safety limit)

    Returns:
        Dictionary with game results
    """
    # Create game and bot
    game = Game(config, headless=headless)
    bot = create_bot(strategy, config.grid_width, config.grid_height)

    # Initialize display
    screen = game.init_display()
    clock = pygame.time.Clock() if not headless else None

    # Game state
    paused = False
    running = True
    move_count = 0

    while running:
        # Event handling (minimal in headless mode)
        if not headless:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

                    elif event.key == pygame.K_SPACE:
                        paused = not paused

                    elif event.key == pygame.K_r:
                        game.reset()
                        bot.reset_metrics()

                    # Strategy switching (only for standard Bot, not HamiltonianBot)
                    elif event.key == pygame.K_g and isinstance(bot, Bot):
                        bot.strategy = BotStrategy.GREEDY

                    elif event.key == pygame.K_b and isinstance(bot, Bot):
                        bot.strategy = BotStrategy.BFS

                    elif event.key == pygame.K_n and isinstance(bot, Bot):
                        bot.strategy = BotStrategy.SAFE_BFS

                    elif event.key == pygame.K_a and isinstance(bot, Bot):
                        bot.strategy = BotStrategy.ASTAR

                    # Manual control
                    elif manual_mode and game.is_running:
                        if event.key == pygame.K_UP:
                            game.change_snake_direction(Direction.UP)
                        elif event.key == pygame.K_DOWN:
                            game.change_snake_direction(Direction.DOWN)
                        elif event.key == pygame.K_LEFT:
                            game.change_snake_direction(Direction.LEFT)
                        elif event.key == pygame.K_RIGHT:
                            game.change_snake_direction(Direction.RIGHT)

        # Game update
        if not paused and game.is_running:
            # Bot makes a move
            if not manual_mode:
                next_direction = bot.get_next_move(game)
                game.change_snake_direction(next_direction)

            # Update game state
            game.update()
            move_count += 1

        # In headless mode, exit loop when game is over or max moves reached
        if headless:
            if not game.is_running:
                running = False
            elif move_count >= max_moves:
                running = False

        # Render
        if not headless:
            game.draw(screen)
            clock.tick(config.game_speed)  # type: ignore

    # Compile results
    result = {
        "strategy": strategy.name,
        "moves": game.moves,
        "score": game.score,
        "max_tiles": config.max_score,
        "avg_time_per_move": bot.average_move_time,
        "result": game.collision_type if game.collision_type else "UNKNOWN",
        "grid_size": f"{config.grid_width}x{config.grid_height}",
    }

    if not headless:
        pygame.quit()

    return result


def run_batch_games_parallel(
    config: GameConfig,
    strategy: BotStrategy,
    num_runs: int,
    num_workers: int,
    audit_logger: Optional[AuditLogger] = None,
) -> BatchStatistics:
    """
    Run multiple games in parallel using multiprocessing.

    Args:
        config: Game configuration
        strategy: Bot strategy to use
        num_runs: Number of games to run
        num_workers: Number of parallel workers
        audit_logger: Optional audit logger for recording results

    Returns:
        BatchStatistics object with aggregated results
    """
    batch_stats = BatchStatistics()

    print(f"\n{'=' * 50}")
    print(f"  PARALLEL BATCH EXECUTION: {num_runs} runs")
    print(f"  Strategy: {strategy.name}")
    print(f"  Grid: {config.grid_width}x{config.grid_height}")
    print(f"  Workers: {num_workers}")
    print(f"{'=' * 50}\n")

    # Calculate max moves based on grid size
    # Hamiltonian strategy needs much more moves (cycle can be very long)
    # Use formula: grid_cells * 300 as a safe upper bound for larger grids
    max_moves = config.grid_width * config.grid_height * 300

    # Create worker configurations
    worker_configs = [
        WorkerConfig(
            screen_width=config.screen_width,
            screen_height=config.screen_height,
            tile_size=config.tile_size,
            strategy_name=strategy.name,
            max_moves=max_moves,
            run_id=i,
        )
        for i in range(num_runs)
    ]

    # Run games in parallel
    completed = 0

    with mp.Pool(processes=num_workers) as pool:
        # Use imap_unordered for faster results as they complete
        for result in pool.imap_unordered(worker_run_game, worker_configs):
            completed += 1

            # Add to batch statistics
            batch_stats.add_result(
                strategy=result["strategy"],
                moves=result["moves"],
                score=result["score"],
                max_tiles=result["max_tiles"],
                avg_time_per_move=result["avg_time_per_move"],
                result=result["result"],
                grid_size=result["grid_size"],
            )

            # Log to audit file
            if audit_logger:
                audit_logger.log_result(
                    strategy=result["strategy"],
                    moves=result["moves"],
                    score=result["score"],
                    max_tiles=result["max_tiles"],
                    avg_time_per_move=result["avg_time_per_move"],
                    result=result["result"],
                    grid_width=config.grid_width,
                    grid_height=config.grid_height,
                    run_id=result["run_id"],
                )

            # Update progress bar with average score
            progress = completed / num_runs * 100
            bar_length = 30
            filled = int(bar_length * completed / num_runs)
            bar = "#" * filled + "-" * (bar_length - filled)
            print(
                f"\r  Progress: [{bar}] {progress:.1f}% ({completed}/{num_runs}) - Avg Score: {batch_stats.average_score:.1f}",
                end="",
            )

    print()  # New line after progress bar

    return batch_stats


def run_batch_games_sequential(
    config: GameConfig,
    strategy: BotStrategy,
    num_runs: int,
    audit_logger: Optional[AuditLogger] = None,
) -> BatchStatistics:
    """
    Run multiple games sequentially (fallback for single run or debugging).

    Args:
        config: Game configuration
        strategy: Bot strategy to use
        num_runs: Number of games to run
        audit_logger: Optional audit logger for recording results

    Returns:
        BatchStatistics object with aggregated results
    """
    batch_stats = BatchStatistics()

    print(f"\n{'=' * 50}")
    print(f"  BATCH EXECUTION: {num_runs} runs")
    print(f"  Strategy: {strategy.name}")
    print(f"  Grid: {config.grid_width}x{config.grid_height}")
    print(f"{'=' * 50}\n")

    for run_id in range(num_runs):
        # Run a single game
        result = run_single_game(
            config=config, strategy=strategy, headless=True, manual_mode=False
        )

        # Add to batch statistics
        batch_stats.add_result(**result)

        # Log to audit file
        if audit_logger:
            audit_logger.log_result(
                strategy=result["strategy"],
                moves=result["moves"],
                score=result["score"],
                max_tiles=result["max_tiles"],
                avg_time_per_move=result["avg_time_per_move"],
                result=result["result"],
                grid_width=config.grid_width,
                grid_height=config.grid_height,
                run_id=run_id,
            )

        # Progress indicator with average score
        progress = (run_id + 1) / num_runs * 100
        bar_length = 30
        filled = int(bar_length * (run_id + 1) / num_runs)
        bar = "#" * filled + "-" * (bar_length - filled)
        print(
            f"\r  Progress: [{bar}] {progress:.1f}% ({run_id + 1}/{num_runs}) - Avg Score: {batch_stats.average_score:.1f}",
            end="",
        )

    print()  # New line after progress bar

    return batch_stats


def main() -> int:
    """Main function to run the Snake game."""
    # Fix multiprocessing on Windows
    mp.freeze_support()

    args = parse_arguments()

    # Handle --astar and --hamiltonian shortcuts
    if args.astar:
        strategy_name = "astar"
    elif args.hamiltonian:
        strategy_name = "hamiltonian"
    else:
        strategy_name = args.strategy

    # Create game configuration
    config = GameConfig(
        screen_width=args.width,
        screen_height=args.height,
        tile_size=args.tile_size,
        game_speed=args.speed,
    )

    # Validate configuration
    if config.screen_width % config.tile_size != 0:
        print(
            f"Warning: Screen width ({config.screen_width}) is not a multiple of tile size ({config.tile_size})"
        )
    if config.screen_height % config.tile_size != 0:
        print(
            f"Warning: Screen height ({config.screen_height}) is not a multiple of tile size ({config.tile_size})"
        )

    # Get strategy
    strategy = get_strategy_from_string(strategy_name)

    # Initialize audit logger with buffered writing for batch mode
    is_batch_mode = args.runs > 1 or args.headless
    audit_logger = AuditLogger(buffered=is_batch_mode)

    if is_batch_mode:
        # Use parallel execution for multiple runs, sequential for single run
        if args.runs > 1:
            batch_stats = run_batch_games_parallel(
                config=config,
                strategy=strategy,
                num_runs=args.runs,
                num_workers=args.workers,
                audit_logger=audit_logger,
            )
        else:
            batch_stats = run_batch_games_sequential(
                config=config,
                strategy=strategy,
                num_runs=args.runs,
                audit_logger=audit_logger,
            )

        # Flush audit log buffer
        audit_logger.flush()

        # Print summary
        batch_stats.print_summary()

        print(f"Results logged to: {audit_logger.log_path}")
        print()

    else:
        # Interactive mode - single game with display
        print("\n=== Snake AI - Bot Edition ===")
        print(f"Strategy: {strategy_name.upper()}")
        print(f"Grid: {config.grid_width}x{config.grid_height} tiles")
        print(f"Speed: {config.game_speed} tiles/second")
        print(f"Mode: {'Manual' if args.manual else 'Automatic (Bot)'}")
        print("\nControls:")
        print("  Arrow Keys - Move snake (in manual mode)")
        print("  SPACE - Toggle pause")
        print("  R - Restart game")
        print("  G - Switch to GREEDY strategy")
        print("  B - Switch to BFS strategy")
        print("  N - Switch to SAFE_BFS strategy")
        print("  A - Switch to ASTAR strategy")
        print("  ESC - Quit")
        print("=" * 30 + "\n")

        # Run single game
        result = run_single_game(
            config=config, strategy=strategy, headless=False, manual_mode=args.manual
        )

        # Log result
        audit_logger.log_result(
            strategy=result["strategy"],
            moves=result["moves"],
            score=result["score"],
            max_tiles=result["max_tiles"],
            avg_time_per_move=result["avg_time_per_move"],
            result=result["result"],
            grid_width=config.grid_width,
            grid_height=config.grid_height,
        )
        audit_logger.flush()

        # Print final stats
        print(f"\n{'=' * 30}")
        print(f"  Game Over!")
        print(f"  Result: {result['result']}")
        print(f"  Score: {result['score']} / {result['max_tiles']}")
        print(f"  Moves: {result['moves']}")
        print(f"  Avg Time/Move: {result['avg_time_per_move'] * 1000:.3f} ms")
        print(f"{'=' * 30}\n")

    print("Thanks for playing!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
