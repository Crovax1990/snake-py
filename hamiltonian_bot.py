"""Hamiltonian Bot for Snake game - follows Hamiltonian cycle with optional shortcuts.

This bot uses a Hamiltonian cycle to guarantee (with very high probability)
that the snake never collides with itself. It can optionally take shortcuts
to speed up gameplay while maintaining safety.

The algorithm works as follows:
1. Generate a Hamiltonian cycle that visits every cell once
2. Convert the 2D grid to a 1D ordering using the cycle
3. By default, follow the cycle strictly (100% safe but slow)
4. With shortcuts enabled, take detours that:
   - Bring the snake closer to food
   - Maintain the "ordered" property of the snake body
   - Stop when snake length > threshold (default 85% of grid)
"""

import time
from typing import Optional, Tuple, List, Set

from snake import Direction
from game import Game
from hamiltonian import HamiltonianCycle


class HamiltonianBot:
    """
    Bot that uses a Hamiltonian cycle to play Snake.

    The bot can operate in two modes:
    - Strict mode: Always follows the cycle (100% safe, slower)
    - Shortcut mode: Takes shortcuts when safe (95%+ safe, faster)

    The shortcut mode is enabled by default as it provides better gameplay
    while maintaining very high win rates.
    """

    # Stop taking shortcuts when snake is this percentage of grid
    DEFAULT_SHORTCUT_THRESHOLD = 0.85

    def __init__(
        self,
        grid_width: int,
        grid_height: int,
        enable_shortcuts: bool = True,
        shortcut_threshold: float = DEFAULT_SHORTCUT_THRESHOLD,
        seed: Optional[int] = None,
    ) -> None:
        """
        Initialize the Hamiltonian bot.

        Args:
            grid_width: Grid width in cells (must be even)
            grid_height: Grid height in cells (must be even)
            enable_shortcuts: Whether to take shortcuts (default True)
            shortcut_threshold: Stop shortcuts at this fill percentage (default 0.85)
            seed: Optional seed for reproducible cycle generation
        """
        self._hamiltonian = HamiltonianCycle(grid_width, grid_height, seed)
        self._enable_shortcuts = enable_shortcuts
        self._shortcut_threshold = shortcut_threshold
        self._total_cells = grid_width * grid_height

        # Timing metrics
        self._move_times: List[float] = []

    @property
    def average_move_time(self) -> float:
        """Return the average time per move in seconds."""
        if not self._move_times:
            return 0.0
        return sum(self._move_times) / len(self._move_times)

    @property
    def total_moves(self) -> int:
        """Return the total number of moves made."""
        return len(self._move_times)

    def reset_metrics(self) -> None:
        """Reset timing metrics."""
        self._move_times.clear()

    def get_next_move(self, game: Game) -> Direction:
        """
        Determine the next move for the snake.

        Args:
            game: The current game instance

        Returns:
            The Direction the snake should move
        """
        start_time = time.perf_counter()

        head = game.snake.head
        food = game.food.position
        snake_length = game.snake.length

        # If no food (shouldn't happen in normal gameplay), follow cycle
        if food is None:
            direction = self._follow_cycle(head)
            self._record_time(start_time)
            return direction

        # Determine if we should try shortcuts
        use_shortcuts = (
            self._enable_shortcuts
            and snake_length < self._shortcut_threshold * self._total_cells
        )

        if use_shortcuts:
            # Try to find a safe shortcut
            shortcut = self._find_safe_shortcut(head, food, game)
            if shortcut is not None:
                direction = self._get_direction_to(head, shortcut)
                self._record_time(start_time)
                return direction

        # Follow the Hamiltonian cycle
        direction = self._follow_cycle(head)
        self._record_time(start_time)
        return direction

    def _follow_cycle(self, head: Tuple[int, int]) -> Direction:
        """
        Get the direction to follow the Hamiltonian cycle.

        Args:
            head: Current head position

        Returns:
            Direction to move to follow the cycle
        """
        next_pos = self._hamiltonian.get_next(head)
        return self._get_direction_to(head, next_pos)

    def _find_safe_shortcut(
        self, head: Tuple[int, int], food: Tuple[int, int], game: Game
    ) -> Optional[Tuple[int, int]]:
        """
        Find a safe shortcut that brings the snake closer to food.

        A shortcut is safe if:
        1. It moves to a valid (non-colliding) position
        2. It reduces the cycle distance to the food
        3. The snake body remains "ordered" in the cycle

        Args:
            head: Current head position
            food: Food position
            game: Current game state

        Returns:
            Safe shortcut position, or None if no safe shortcut exists
        """
        current_distance = self._hamiltonian.distance_to(head, food)

        # Try all adjacent positions
        for direction in Direction:
            next_pos = self._get_next_pos(head, direction)

            # Check if move is valid (no collision)
            if not game.is_valid_position(*next_pos):
                continue

            # Check if it's actually a shortcut (reduces distance to food)
            new_distance = self._hamiltonian.distance_to(next_pos, food)
            if new_distance >= current_distance:
                continue

            # Check if the snake body remains ordered after this move
            if self._is_body_ordered_after_move(next_pos, game):
                return next_pos

        return None

    def _is_body_ordered_after_move(
        self, new_head: Tuple[int, int], game: Game
    ) -> bool:
        """
        Check if the snake body remains "ordered" after moving to new_head.

        The body is ordered if the tail's cycle index is greater than
        all body segment indices (considering wraparound), which is after
        the new head's index.

        This ensures the snake won't collide with itself when following
        the cycle.

        Args:
            new_head: The position the head will move to
            game: Current game state

        Returns:
            True if the body remains ordered after the move
        """
        body = game.snake.body
        ham = self._hamiltonian

        # Get cycle indices
        head_idx = ham.get_index(new_head)
        tail_idx = ham.get_index(body[-1])

        # For each body segment (excluding current head), check if it's
        # between the new head and tail in the cycle
        for segment in body[1:]:  # body[0] is current head, skip it
            seg_idx = ham.get_index(segment)

            # Check if segment is between head and tail
            # This means the snake would "catch up" to this segment
            if ham.is_between(segment, new_head, body[-1]):
                return False

        return True

    def _get_next_pos(
        self, pos: Tuple[int, int], direction: Direction
    ) -> Tuple[int, int]:
        """Get the next position after moving in a direction."""
        dx, dy = direction.value
        return (pos[0] + dx, pos[1] + dy)

    def _get_direction_to(
        self, from_pos: Tuple[int, int], to_pos: Tuple[int, int]
    ) -> Direction:
        """
        Get the direction from one position to an adjacent position.

        Args:
            from_pos: Starting position
            to_pos: Target position (must be adjacent)

        Returns:
            Direction to move from from_pos to to_pos
        """
        dx = to_pos[0] - from_pos[0]
        dy = to_pos[1] - from_pos[1]

        for direction in Direction:
            if direction.value == (dx, dy):
                return direction

        # Default to RIGHT if positions are not adjacent
        return Direction.RIGHT

    def _record_time(self, start_time: float) -> None:
        """Record the time taken for a move."""
        elapsed = time.perf_counter() - start_time
        self._move_times.append(elapsed)

    # ========== Diagnostic Methods ==========

    def get_cycle(self) -> List[Tuple[int, int]]:
        """Return the Hamiltonian cycle."""
        return self._hamiltonian.cycle

    def get_cycle_index(self, pos: Tuple[int, int]) -> int:
        """Get the cycle index for a position."""
        return self._hamiltonian.get_index(pos)

    def is_valid_cycle(self) -> bool:
        """Verify the Hamiltonian cycle is valid."""
        return self._hamiltonian.is_valid()

    def get_distance_to_food(self, head: Tuple[int, int], food: Tuple[int, int]) -> int:
        """Get the cycle distance from head to food."""
        return self._hamiltonian.distance_to(head, food)
