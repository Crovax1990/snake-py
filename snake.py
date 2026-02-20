"""Snake entity module for the Snake game - Optimized with deque for O(1) operations."""

from collections import deque
from enum import Enum
from typing import Deque, List, Tuple, Set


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

    The snake is represented as a deque of (x, y) tuples where the first
    element is the head and the last is the tail.

    Optimized: Uses deque for O(1) insertions and deletions at both ends.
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
        self._body: Deque[Tuple[int, int]] = deque()
        self._direction = Direction.RIGHT
        self._grow_pending: bool = False
        self._body_set: Set[Tuple[int, int]] = set()  # O(1) lookup cache

        # Build initial snake body extending left from the head
        for i in range(initial_length):
            segment = (start_x - i, start_y)
            self._body.append(segment)
            self._body_set.add(segment)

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
        """Return a list of the snake's body segments."""
        return list(self._body)

    @property
    def body_set(self) -> Set[Tuple[int, int]]:
        """Return the cached set of body positions for O(1) lookup."""
        return self._body_set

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
        Uses deque for O(1) operations.

        Returns:
            The new head position after moving
        """
        dx, dy = self._direction.value
        new_head = (self.head[0] + dx, self.head[1] + dy)

        # Add new head (O(1) with deque)
        self._body.appendleft(new_head)
        self._body_set.add(new_head)

        if not self._grow_pending:
            # Remove old tail (O(1) with deque)
            old_tail = self._body.pop()
            self._body_set.discard(old_tail)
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
        return list(self._body)[1:]

    def get_obstacles(self) -> Set[Tuple[int, int]]:
        """
        Return the snake's body excluding the head as a set.

        O(1) using the cached set minus the head.
        """
        if len(self._body) <= 1:
            return set()
        # Create a copy without the head
        obstacles = self._body_set.copy()
        obstacles.discard(self.head)
        return obstacles

    def is_position_in_body(
        self, pos: Tuple[int, int], exclude_head: bool = False
    ) -> bool:
        """
        Check if a position is in the snake's body.

        O(1) lookup using the cached set.

        Args:
            pos: Position to check
            exclude_head: If True, exclude the head from the check

        Returns:
            True if the position is in the body
        """
        if exclude_head and pos == self.head:
            return False
        return pos in self._body_set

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
        self._body_set.clear()
        self._direction = Direction.RIGHT
        self._grow_pending = False

        for i in range(initial_length):
            segment = (start_x - i, start_y)
            self._body.append(segment)
            self._body_set.add(segment)
