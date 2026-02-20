# Snake AI - Bot Edition

A Python Snake game with AI bot capabilities using `pygame-ce`. Watch the bot play Snake using various pathfinding strategies!

## Features

- **Multiple Bot Strategies**: GREEDY, BFS, SAFE_BFS, and A* with safe path verification
- **Parallel Execution**: Run batch tests using multiprocessing with 8 workers
- **Headless Mode**: Run batch tests without display for benchmarking
- **Audit Logging**: All game results are logged to `logs/audit.jsonl` in JSONL format
- **Performance Metrics**: Track average time per move, scores, and win rates
- **Configurable**: Customize grid size, game speed, and strategy via command line
- **Optimized Data Structures**: O(1) operations using deque and cached sets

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

### Headless / Batch Mode (Parallel Execution)

```bash
# Run 100 games in parallel (8 workers by default)
python main.py --headless --runs 100

# Run with custom number of workers
python main.py --headless --runs 100 --workers 4

# Benchmark different strategies
python main.py --headless --runs 50 --strategy astar
python main.py --headless --runs 50 --strategy safe_bfs
```

### Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--headless` | Run without display (for batch testing) | False |
| `--runs N` | Number of games to run | 1 |
| `--workers N` | Number of parallel workers | 8 |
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

## Performance

### Optimizations Implemented

1. **O(1) Snake Movement**: Uses `collections.deque` for constant-time head/tail operations
2. **O(1) Collision Detection**: Cached body set for instant position lookups
3. **Hybrid Food Spawn**: Random sampling with exhaustive fallback
4. **Optimized Path Safety**: Single-position verification instead of per-step checks
5. **Parallel Execution**: Multiprocessing with 8 workers for batch runs
6. **Buffered I/O**: Batch writing to audit log

### Performance Comparison (20x15 grid, 50 runs)

| Metric | Before Optimization | After Optimization | Improvement |
|--------|---------------------|-------------------|-------------|
| Avg Time/Move | 1.200 ms | 0.367 ms | **3.3x faster** |
| Avg Score | 63.0 | 78.9 | **25% higher** |
| Max Score | 71 | 121 | **70% higher** |

### Strategy Performance (Optimized)

| Strategy | Avg Score | Max Score | Avg Time/Move |
|----------|-----------|-----------|---------------|
| SAFE_BFS | 58.8 | 73 | 0.245 ms |
| **ASTAR** | **78.9** | **121** | 0.367 ms |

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
├── main.py           # Entry point with CLI and multiprocessing
├── game.py           # Game logic and rendering (optimized)
├── snake.py          # Snake entity (deque-based)
├── food.py           # Food entity (hybrid spawn)
├── bot.py            # AI bot with pathfinding strategies
├── audit_logger.py   # Audit logging system (buffered I/O)
├── requirements.txt  # Dependencies
├── .opencode/
│   └── plans/        # Implementation plans
└── logs/
    └── audit.jsonl   # Game results log
```

## Requirements

- Python 3.10+
- pygame-ce >= 2.2.0

## License

MIT License
