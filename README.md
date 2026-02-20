# Snake AI - Bot Edition

A Python Snake game with AI bot capabilities using `pygame-ce`. Watch the bot play Snake using various pathfinding strategies!

## Features

- **Multiple Bot Strategies**: GREEDY, BFS, SAFE_BFS, and A* with safe path verification
- **Headless Mode**: Run batch tests without display for benchmarking
- **Audit Logging**: All game results are logged to `logs/audit.jsonl` in JSONL format
- **Performance Metrics**: Track average time per move, scores, and win rates
- **Configurable**: Customize grid size, game speed, and strategy via command line

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Interactive Mode

```bash
# Run with A* strategy (default)
python main.py

# Run with specific strategy
python main.py --strategy bfs

# Manual control mode
python main.py --manual

# Custom grid size and speed
python main.py --width 600 --height 400 --speed 10
```

### Headless / Batch Mode

```bash
# Run 100 games in headless mode
python main.py --headless --runs 100

# Benchmark different strategies
python main.py --headless --runs 50 --strategy astar
python main.py --headless --runs 50 --strategy safe_bfs
```

### Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--headless` | Run without display (for batch testing) | False |
| `--runs N` | Number of games to run | 1 |
| `--strategy S` | Bot strategy: greedy, bfs, safe_bfs, astar | astar |
| `--astar` | Shortcut for --strategy astar | - |
| `--speed N` | Game speed (tiles/second) | 5 |
| `--width N` | Screen width in pixels | 800 |
| `--height N` | Screen height in pixels | 600 |
| `--tile-size N` | Tile size in pixels | 20 |
| `--manual`, `-m` | Enable manual control | False |

### Interactive Controls

| Key | Action |
|-----|--------|
| Arrow Keys | Move snake (manual mode) |
| SPACE | Pause/Resume |
| R | Restart game |
| G | Switch to GREEDY strategy |
| B | Switch to BFS strategy |
| N | Switch to SAFE_BFS strategy |
| A | Switch to ASTAR strategy |
| ESC | Quit |

## Bot Strategies

### GREEDY
Simple strategy that moves directly towards the food. Fast but often causes collisions.

### BFS (Breadth-First Search)
Finds the shortest path to food while avoiding the snake's body. Better than GREEDY but can still get trapped.

### SAFE_BFS
BFS with survival fallback. When no path to food exists, moves to maximize available space. Good balance of speed and intelligence.

### A* with Safe Path Check
Uses A* algorithm with Manhattan distance heuristic. Verifies that paths don't trap the snake by checking if the tail remains reachable.

**Performance Comparison** (on 20x15 grid, 5 runs each):

| Strategy | Avg Score | Max Score | Avg Time/Move |
|----------|-----------|-----------|---------------|
| SAFE_BFS | 58.8 | 73 | 0.245 ms |
| ASTAR | 63.0 | 71 | 1.200 ms |

## Audit Logging

All game results are logged to `logs/audit.jsonl` in JSONL format:

```json
{
  "timestamp": "2026-02-20T17:40:50.628137+00:00",
  "strategy": "ASTAR",
  "moves": 1102,
  "score": 71,
  "max_tiles": 300,
  "avg_time_per_move": 0.00123324600674703,
  "result": "COLLISION_WALL",
  "grid_size": "20x15",
  "run_id": 2
}
```

### Result Types
- `WIN` - Snake filled the entire grid
- `COLLISION_WALL` - Snake hit the wall
- `COLLISION_SELF` - Snake hit its own body
- `UNKNOWN` - Game ended for unknown reason

## Project Structure

```
snake-py/
├── main.py           # Entry point with CLI
├── game.py           # Game logic and rendering
├── snake.py          # Snake entity
├── food.py           # Food entity
├── bot.py            # AI bot with pathfinding strategies
├── audit_logger.py   # Audit logging system
├── requirements.txt  # Dependencies
└── logs/
    └── audit.jsonl   # Game results log
```

## Requirements

- Python 3.10+
- pygame-ce >= 2.2.0

## License

MIT License
