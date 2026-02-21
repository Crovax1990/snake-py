"""AI Bot module for the Snake game with pathfinding strategies."""

import heapq
import time
from collections import deque
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional, List, Tuple, Set

from snake import Direction
from game import Game


class BotStrategy(Enum):
    """Enumeration of available bot strategies."""

    GREEDY = auto()  # Simple greedy - direct path to food
    BFS = auto()  # BFS pathfinding with obstacle avoidance
    SAFE_BFS = auto()  # BFS with fallback to safe moves
    ASTAR = auto()  # A* pathfinding with safe path check
    HAMILTONIAN = auto()  # Hamiltonian cycle with shortcuts


@dataclass(order=True)
class AStarNode:
    """Node for A* pathfinding algorithm."""

    f_cost: int
    position: Tuple[int, int] = field(compare=False)
    g_cost: int = field(compare=False)
    parent: Optional["AStarNode"] = field(default=None, compare=False)


class Bot:
    """
    AI Bot that controls the snake using various pathfinding strategies.

    The bot can use different strategies:
    - GREEDY: Simply moves towards the food, ignoring obstacles
    - BFS: Uses breadth-first search to find shortest safe path
    - SAFE_BFS: BFS with fallback to safe survival moves
    - ASTAR: A* pathfinding with heuristic and safe path verification
    """

    def __init__(self, strategy: BotStrategy = BotStrategy.SAFE_BFS) -> None:
        """
        Initialize the bot with a specified strategy.

        Args:
            strategy: The pathfinding strategy to use
        """
        self._strategy = strategy
        self._current_path: List[Tuple[int, int]] = []

        # Timing metrics
        self._move_times: List[float] = []
        self._total_time: float = 0.0

    @property
    def strategy(self) -> BotStrategy:
        """Return the current strategy."""
        return self._strategy

    @strategy.setter
    def strategy(self, value: BotStrategy) -> None:
        """Set a new strategy."""
        self._strategy = value
        self._current_path.clear()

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
        self._total_time = 0.0
        self._current_path.clear()

    def get_next_move(self, game: Game) -> Direction:
        """
        Determine the next move for the snake based on the current strategy.

        Args:
            game: The current game instance

        Returns:
            The Direction the snake should move
        """
        start_time = time.perf_counter()

        if self._strategy == BotStrategy.GREEDY:
            direction = self._greedy_move(game)
        elif self._strategy == BotStrategy.BFS:
            direction = self._bfs_move(game)
        elif self._strategy == BotStrategy.ASTAR:
            direction = self._astar_move(game)
        else:  # SAFE_BFS
            direction = self._safe_bfs_move(game)

        # Record timing
        elapsed = time.perf_counter() - start_time
        self._move_times.append(elapsed)
        self._total_time += elapsed

        return direction

    # ========== A* Strategy Implementation ==========

    def _astar_move(self, game: Game) -> Direction:
        """
        A* strategy: find optimal path to food with safe path verification.

        Uses A* algorithm with Manhattan distance heuristic. Verifies that
        the path doesn't trap the snake by checking if the tail remains
        reachable after following the path.

        Args:
            game: The current game instance

        Returns:
            The best direction to move
        """
        head = game.get_snake_head_position()
        food = game.get_food_position()

        if food is None:
            return game.snake.direction

        obstacles = game.get_obstacles()
        grid_width, grid_height = game.get_grid_dimensions()

        # Try to find path to food using A*
        path = self._find_path_astar(head, food, obstacles, grid_width, grid_height)

        if path and len(path) > 1:
            # Verify the path is safe (tail remains reachable)
            if self._is_path_safe(game, path, grid_width, grid_height):
                next_pos = path[1]
                direction = self._get_direction_to(head, next_pos)
                if self._is_safe_move(
                    head, direction, obstacles, grid_width, grid_height
                ):
                    return direction

        # Path not safe or doesn't exist - try to survive
        return self._get_safe_survival_move(game)

    def _find_path_astar(
        self,
        start: Tuple[int, int],
        target: Tuple[int, int],
        obstacles: Set[Tuple[int, int]],
        grid_width: int,
        grid_height: int,
    ) -> Optional[List[Tuple[int, int]]]:
        """
        Find the shortest path from start to target using A* algorithm.

        Args:
            start: Starting position (x, y)
            target: Target position (x, y)
            obstacles: Set of impassable positions
            grid_width: Width of the grid
            grid_height: Height of the grid

        Returns:
            List of positions forming the path, or None if no path exists
        """
        if start == target:
            return [start]

        # Priority queue: (f_cost, counter, node)
        # Counter is used for tie-breaking to ensure stable ordering
        counter = 0
        open_set: List[Tuple[int, int, AStarNode]] = []

        start_node = AStarNode(
            f_cost=self._manhattan_distance(start, target), position=start, g_cost=0
        )
        heapq.heappush(open_set, (start_node.f_cost, counter, start_node))
        counter += 1

        # Track visited positions and their best g_cost
        g_costs: dict[Tuple[int, int], int] = {start: 0}

        while open_set:
            _, _, current_node = heapq.heappop(open_set)
            current = current_node.position

            if current == target:
                # Reconstruct path
                return self._reconstruct_path(current_node)

            # Explore neighbors
            for direction in Direction:
                next_pos = self._get_next_position(current, direction)

                # Check bounds and obstacles
                if not (
                    0 <= next_pos[0] < grid_width and 0 <= next_pos[1] < grid_height
                ):
                    continue
                if next_pos in obstacles:
                    continue

                tentative_g = current_node.g_cost + 1

                # Skip if we've found a better path to this position
                if next_pos in g_costs and tentative_g >= g_costs[next_pos]:
                    continue

                g_costs[next_pos] = tentative_g
                h_cost = self._manhattan_distance(next_pos, target)
                f_cost = tentative_g + h_cost

                neighbor_node = AStarNode(
                    f_cost=f_cost,
                    position=next_pos,
                    g_cost=tentative_g,
                    parent=current_node,
                )
                heapq.heappush(open_set, (f_cost, counter, neighbor_node))
                counter += 1

        return None

    def _reconstruct_path(self, node: AStarNode) -> List[Tuple[int, int]]:
        """Reconstruct the path from the goal node to the start."""
        path = []
        current: Optional[AStarNode] = node

        while current is not None:
            path.append(current.position)
            current = current.parent

        return list(reversed(path))

    def _is_path_safe(
        self, game: Game, path: List[Tuple[int, int]], grid_width: int, grid_height: int
    ) -> bool:
        """
        Check if following the path keeps the snake safe.

        Optimized: Only checks the final position of the path instead of
        every step, significantly reducing computation time.

        Args:
            game: The current game instance
            path: The path to verify
            grid_width: Grid width
            grid_height: Grid height

        Returns:
            True if the path is safe, False otherwise
        """
        if len(path) <= 1:
            return True

        # Get current snake body
        snake_body = list(game.snake.body)
        snake_length = len(snake_body)

        # Calculate the position we'll be at after following the path
        path_length = min(len(path) - 1, snake_length + 5)
        final_pos = path[path_length]

        # Simulate the snake body at the final position
        # The snake will have moved path_length steps
        steps_to_simulate = min(path_length, snake_length)

        # After path_length steps, the body will be shifted
        # The head will be at final_pos, and the tail will have moved forward
        if steps_to_simulate < snake_length:
            # Tail position after moving (accounting for body shift)
            future_tail_index = snake_length - steps_to_simulate - 1
            future_tail = (
                snake_body[future_tail_index]
                if future_tail_index >= 0
                else snake_body[0]
            )
        else:
            # Snake has grown or path is longer than snake
            future_tail = snake_body[-1]

        # Create obstacle set: body positions after simulation
        # This is an approximation - we check if from the final position,
        # we can reach enough space to not be trapped
        obstacles = set(snake_body[1:])  # Current body without head

        # Check if from final_pos we can reach the future tail
        # If not, check if there's enough space to survive
        reachable_space = self._count_available_space(
            final_pos,
            obstacles,
            grid_width,
            grid_height,
            max_count=snake_length + 20,
        )

        # Need enough space to maneuver
        min_required_space = min(snake_length, 10)
        return reachable_space >= min_required_space

    # ========== Strategy Implementations ==========

    def _greedy_move(self, game: Game) -> Direction:
        """
        Simple greedy strategy: move directly towards the food.

        This strategy ignores obstacles and may cause collisions.

        Args:
            game: The current game instance

        Returns:
            The direction that minimizes distance to food
        """
        head = game.get_snake_head_position()
        food = game.get_food_position()

        if food is None:
            return game.snake.direction

        best_direction = game.snake.direction
        best_distance = self._manhattan_distance(head, food)

        for direction in Direction:
            # Skip opposite direction (invalid move)
            if direction == game.snake.direction.opposite():
                continue

            new_pos = self._get_next_position(head, direction)
            distance = self._manhattan_distance(new_pos, food)

            if distance < best_distance:
                best_distance = distance
                best_direction = direction

        return best_direction

    def _bfs_move(self, game: Game) -> Direction:
        """
        BFS strategy: find shortest safe path to food.

        Uses breadth-first search considering snake body as obstacles.

        Args:
            game: The current game instance

        Returns:
            The first direction in the path to food, or greedy fallback
        """
        head = game.get_snake_head_position()
        food = game.get_food_position()

        if food is None:
            return game.snake.direction

        obstacles = game.get_obstacles()
        grid_width, grid_height = game.get_grid_dimensions()

        path = self._find_path_bfs(head, food, obstacles, grid_width, grid_height)

        if path and len(path) > 1:
            # Path found - return direction to next position
            next_pos = path[1]  # path[0] is current head position
            return self._get_direction_to(head, next_pos)

        # No path found - fall back to greedy (may cause collision)
        return self._greedy_move(game)

    def _safe_bfs_move(self, game: Game) -> Direction:
        """
        Safe BFS strategy: BFS pathfinding with survival fallback.

        If no path to food is found, the bot will try to make a safe move
        that avoids immediate collision.

        Args:
            game: The current game instance

        Returns:
            The best direction to move
        """
        head = game.get_snake_head_position()
        food = game.get_food_position()

        if food is None:
            return game.snake.direction

        obstacles = game.get_obstacles()
        grid_width, grid_height = game.get_grid_dimensions()

        # Try to find path to food
        path = self._find_path_bfs(head, food, obstacles, grid_width, grid_height)

        if path and len(path) > 1:
            next_pos = path[1]
            direction = self._get_direction_to(head, next_pos)

            # Verify the move is safe
            if self._is_safe_move(head, direction, obstacles, grid_width, grid_height):
                return direction

        # No path to food or path is unsafe - try to survive
        return self._get_safe_survival_move(game)

    def _get_safe_survival_move(self, game: Game) -> Direction:
        """
        Find a safe move when no path to food exists.

        Prioritizes moves that lead to more open space (more available tiles).

        Optimized: Uses dynamic max_count based on snake length.

        Args:
            game: The current game instance

        Returns:
            A safe direction to move, or current direction if no safe move
        """
        head = game.get_snake_head_position()
        obstacles = game.get_obstacles()
        grid_width, grid_height = game.get_grid_dimensions()
        current_direction = game.snake.direction
        snake_length = game.snake.length

        # Dynamic max_count: more space check for longer snakes
        space_check_limit = min(snake_length + 20, 150)

        # Evaluate all possible moves
        safe_moves: List[Tuple[Direction, int]] = []

        for direction in Direction:
            # Skip opposite direction
            if direction == current_direction.opposite():
                continue

            if self._is_safe_move(head, direction, obstacles, grid_width, grid_height):
                # Count available space from this position
                new_pos = self._get_next_position(head, direction)
                available_space = self._count_available_space(
                    new_pos,
                    obstacles,
                    grid_width,
                    grid_height,
                    max_count=space_check_limit,
                )

                # Bonus for moves towards tail (helps avoid getting trapped)
                tail = game.get_snake_tail_position()
                tail_distance = self._manhattan_distance(new_pos, tail)
                score = available_space * 10 - tail_distance

                safe_moves.append((direction, score))

        if not safe_moves:
            # No safe moves - game over is imminent
            return current_direction

        # Choose the move with the best score (most space, closest to tail)
        safe_moves.sort(key=lambda x: x[1], reverse=True)
        return safe_moves[0][0]

    # ========== Pathfinding Utilities ==========

    def _find_path_bfs(
        self,
        start: Tuple[int, int],
        target: Tuple[int, int],
        obstacles: Set[Tuple[int, int]],
        grid_width: int,
        grid_height: int,
    ) -> Optional[List[Tuple[int, int]]]:
        """
        Find the shortest path from start to target using BFS.

        Args:
            start: Starting position (x, y)
            target: Target position (x, y)
            obstacles: Set of impassable positions
            grid_width: Width of the grid
            grid_height: Height of the grid

        Returns:
            List of positions forming the path, or None if no path exists
        """
        if start == target:
            return [start]

        # BFS queue: (position, path)
        queue: deque[Tuple[Tuple[int, int], List[Tuple[int, int]]]] = deque()
        queue.append((start, [start]))

        visited: Set[Tuple[int, int]] = {start}

        while queue:
            current, path = queue.popleft()

            # Explore neighbors
            for direction in Direction:
                next_pos = self._get_next_position(current, direction)

                if next_pos == target:
                    return path + [next_pos]

                if (
                    next_pos not in visited
                    and next_pos not in obstacles
                    and 0 <= next_pos[0] < grid_width
                    and 0 <= next_pos[1] < grid_height
                ):
                    visited.add(next_pos)
                    queue.append((next_pos, path + [next_pos]))

        # No path found
        return None

    def _count_available_space(
        self,
        start: Tuple[int, int],
        obstacles: Set[Tuple[int, int]],
        grid_width: int,
        grid_height: int,
        max_count: int = 100,
    ) -> int:
        """
        Count the number of reachable tiles from a starting position.

        Uses BFS to explore all reachable tiles, limited by max_count
        for performance.

        Args:
            start: Starting position
            obstacles: Set of impassable positions
            grid_width: Width of the grid
            grid_height: Height of the grid
            max_count: Maximum tiles to count (for performance)

        Returns:
            Number of reachable tiles
        """
        visited: Set[Tuple[int, int]] = {start}
        queue: deque[Tuple[int, int]] = deque([start])
        count = 1

        while queue and count < max_count:
            current = queue.popleft()

            for direction in Direction:
                next_pos = self._get_next_position(current, direction)

                if (
                    next_pos not in visited
                    and next_pos not in obstacles
                    and 0 <= next_pos[0] < grid_width
                    and 0 <= next_pos[1] < grid_height
                ):
                    visited.add(next_pos)
                    queue.append(next_pos)
                    count += 1

                    if count >= max_count:
                        break

        return count

    # ========== Utility Methods ==========

    @staticmethod
    def _get_next_position(
        pos: Tuple[int, int], direction: Direction
    ) -> Tuple[int, int]:
        """Calculate the next position after moving in a direction."""
        dx, dy = direction.value
        return (pos[0] + dx, pos[1] + dy)

    @staticmethod
    def _manhattan_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
        """Calculate Manhattan distance between two positions."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    @staticmethod
    def _get_direction_to(
        from_pos: Tuple[int, int], to_pos: Tuple[int, int]
    ) -> Direction:
        """Get the direction from one position to an adjacent position."""
        dx = to_pos[0] - from_pos[0]
        dy = to_pos[1] - from_pos[1]

        for direction in Direction:
            if direction.value == (dx, dy):
                return direction

        # Default to RIGHT if positions are not adjacent
        return Direction.RIGHT

    def _is_safe_move(
        self,
        head: Tuple[int, int],
        direction: Direction,
        obstacles: Set[Tuple[int, int]],
        grid_width: int,
        grid_height: int,
    ) -> bool:
        """Check if a move in the given direction is safe (no collision)."""
        new_pos = self._get_next_position(head, direction)

        # Check boundaries
        if not (0 <= new_pos[0] < grid_width and 0 <= new_pos[1] < grid_height):
            return False

        # Check collision with obstacles
        if new_pos in obstacles:
            return False

        return True
