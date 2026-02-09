# Snake Game - Python + Pygame

Classic Snake game with modular AI bot system built using Python and Pygame.

## Features

- **20×20 Grid Gameplay**: Classic grid-based snake movement
- **Collision Detection**: Wall and self-collision detection
- **Modular Bot AI**: Extensible bot interface (DefaultBot included)
- **Win Condition**: Fill entire board with snake
- **Dual Control Modes**: Bot-controlled and manual keyboard controls
- **Comprehensive Tests**: Full pytest test suite

## Installation

### 1. Create Virtual Environment

```bash
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Run with Bot (Default)

```bash
python src/main.py
```

The bot will automatically play the game using a greedy pathfinding strategy.

### Run Manual Mode

Edit `src/main.py` and change the last line:

```python
# Change this line
run_game(use_bot=True)

# To this
run_game(use_bot=False)
```

Then run:
```bash
python src/main.py
```

### Controls (Manual Mode)

- **Arrow Keys**: Change snake direction (↑ ↓ ← →)
- **P**: Pause/Resume game
- **ESC**: Quit game

## Project Structure

```
snake-py/
├── src/
│   ├── __init__.py
│   ├── main.py          # Game loop and rendering
│   ├── config.py        # Game constants
│   ├── board.py         # Grid and collision logic
│   ├── snake.py         # Snake state and movement
│   ├── bot.py           # AI interface and implementations
│   └── utils.py         # Helper functions
├── tests/
│   ├── __init__.py
│   ├── test_board.py    # Board tests
│   ├── test_snake.py    # Snake tests
│   ├── test_bot.py      # Bot tests
│   └── test_utils.py    # Utility tests
├── requirements.txt
├── .gitignore
└── README.md
```

## Running Tests

Run the full test suite:

```bash
pytest tests/ -v
```

Run specific test file:

```bash
pytest tests/test_snake.py -v
```

Run with coverage:

```bash
pytest tests/ -v --cov=src --cov-report=html
```

## Extending the Bot

Create custom bots by inheriting from the `Bot` base class:

```python
from src.bot import Bot
from src.utils import manhattan_distance

class MyAdvancedBot(Bot):
    def next_move(self, snake, board, food_pos):
        """Implement your custom strategy here."""
        # Your algorithm here
        return 'UP'  # or 'DOWN', 'LEFT', 'RIGHT'
```

Update `src/main.py` to use your bot:

```python
from src.my_bot import MyAdvancedBot

# In run_game():
bot = MyAdvancedBot() if use_bot else None
```

## Game Configuration

Modify `src/config.py` to customize:

- **Grid Size**: Change `GRID_WIDTH` and `GRID_HEIGHT`
- **Cell Size**: Adjust `CELL_SIZE` (pixels per cell)
- **Game Speed**: Modify `FPS` (frames per second)
- **Colors**: Update `COLOR_*` RGB tuples

Example - Make game faster:
```python
FPS: int = 15  # Default is 10
```

## Module Overview

| Module | Description |
|--------|-------------|
| `main.py` | Game initialization, main loop, rendering, event handling |
| `config.py` | Configuration dataclass with all game constants |
| `board.py` | Grid management, food placement, collision detection |
| `snake.py` | Snake state using `collections.deque`, movement logic |
| `bot.py` | Bot interface (ABC) and DefaultBot greedy algorithm |
| `utils.py` | Helper functions for pathfinding and direction handling |

## Algorithm Details

### DefaultBot Strategy

The included `DefaultBot` uses a greedy best-first approach:

1. Get all safe moves (no wall/self collision)
2. Calculate Manhattan distance to food for each move
3. Choose move that minimizes distance to food
4. Fallback to any safe move if no progress possible

**Limitations**: May trap itself in corners or create unreachable regions.

### Future Bot Ideas

- **A\* Bot**: Optimal pathfinding with collision avoidance
- **Hamiltonian Cycle Bot**: Guaranteed win by following fixed path
- **Hybrid Bot**: A\* with Hamiltonian fallback for safety

## Development

### Code Style

Format code with Black:
```bash
pip install black
black src/ tests/
```

### Linting

Run pylint:
```bash
pip install pylint
pylint src/
```

### Type Checking

Run mypy:
```bash
pip install mypy
mypy src/
```

## Requirements

- **Python**: 3.8 or higher (3.11+ recommended)
- **Pygame**: 2.5.2
- **Pytest**: 7.4.3

## License

MIT License - Free to use, modify, and distribute.

## Troubleshooting

### "ModuleNotFoundError: No module named 'pygame'"

Make sure you've activated the virtual environment and installed dependencies:
```bash
venv\Scripts\activate
pip install -r requirements.txt
```

### Game Too Fast/Slow

Adjust `FPS` in `src/config.py`:
- Lower value = slower game
- Higher value = faster game
- Default: 10 FPS

### Tests Failing

Ensure you're in the project root directory and have installed test dependencies:
```bash
cd snake-py
pip install pytest
pytest tests/ -v
```

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure all tests pass
5. Submit pull request with description

## Credits

- Built with [Pygame](https://www.pygame.org/)
- Inspired by classic Snake (Nokia, 1997)
- Testing with [Pytest](https://pytest.org/)

## Contact

For issues or questions, please create an issue in the repository.

---

**Enjoy playing Snake! 🐍**
