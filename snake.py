"""Snake entity module for the Snake game."""

from enum import Enum
from typing import List, Tuple


class Direction(Enum):
    """Enumeration of possible movement directions."""

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def opposite(self) -> "Direction":
        """Return the opposite direction."""
        opposites = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }
        return opposites[self]


class Snake:
    """
    Snake entity that manages its body segments, movement, and growth.

    The snake is represented as a list of (x, y) tuples where the first
    element is the head and the last is the tail.
    """

    def __init__(
        self, start_x: int = 5, start_y: int = 5, initial_length: int = 3
    ) -> None:
        """
        Initialize the snake with a starting position and length.

        Args:
            start_x: Initial x-coordinate of the snake's head
            start_y: Initial y-coordinate of the snake's head
            initial_length: Number of segments the snake starts with
        """
        self._body: List[Tuple[int, int]] = []
        self._direction = Direction.RIGHT
        self._grow_pending: bool = False

        # Build initial snake body extending left from the head
        for i in range(initial_length):
            self._body.append((start_x - i, start_y))

    @property
    def head(self) -> Tuple[int, int]:
        """Return the position of the snake's head."""
        return self._body[0]

    @property
    def tail(self) -> Tuple[int, int]:
        """Return the position of the snake's tail."""
        return self._body[-1]

    @property
    def body(self) -> List[Tuple[int, int]]:
        """Return a copy of the snake's body segments."""
        return self._body.copy()

    @property
    def direction(self) -> Direction:
        """Return the current direction of movement."""
        return self._direction

    @property
    def length(self) -> int:
        """Return the current length of the snake."""
        return len(self._body)

    def change_direction(self, new_direction: Direction) -> bool:
        """
        Attempt to change the snake's direction of movement.

        The snake cannot make a 180-degree turn (reverse direction).

        Args:
            new_direction: The desired new direction

        Returns:
            True if the direction was changed, False otherwise
        """
        if new_direction.opposite() != self._direction:
            self._direction = new_direction
            return True
        return False

    def move(self) -> Tuple[int, int]:
        """
        Move the snake one step in the current direction.

        If grow_pending is True, the snake grows by not removing the tail.

        Returns:
            The new head position after moving
        """
        dx, dy = self._direction.value
        new_head = (self.head[0] + dx, self.head[1] + dy)

        self._body.insert(0, new_head)

        if not self._grow_pending:
            self._body.pop()
        else:
            self._grow_pending = False

        return new_head

    def grow(self) -> None:
        """Signal the snake to grow on the next move."""
        self._grow_pending = True

    def get_body_without_head(self) -> List[Tuple[int, int]]:
        """
        Return the snake's body excluding the head.

        Useful for collision detection.
        """
        return self._body[1:]

    def reset(
        self, start_x: int = 5, start_y: int = 5, initial_length: int = 3
    ) -> None:
        """
        Reset the snake to its initial state.

        Args:
            start_x: Initial x-coordinate of the snake's head
            start_y: Initial y-coordinate of the snake's head
            initial_length: Number of segments the snake starts with
        """
        self._body.clear()
        self._direction = Direction.RIGHT
        self._grow_pending = False

        for i in range(initial_length):
            self._body.append((start_x - i, start_y))
