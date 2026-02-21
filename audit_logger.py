"""Audit Logger module for recording game execution results in JSONL format."""

import json
import os
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, List


@dataclass
class GameResult:
    """Data class representing a single game execution result."""

    timestamp: str
    strategy: str
    moves: int
    score: int
    max_tiles: int
    avg_time_per_move: float
    result: str  # WIN, COLLISION_WALL, COLLISION_SELF
    grid_size: str
    run_id: int = 0

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


class AuditLogger:
    """
    Audit logger that writes game results to a JSONL file.

    JSONL (JSON Lines) format allows for easy appending and line-by-line parsing.

    Supports buffered writing for improved I/O performance in batch mode.
    """

    DEFAULT_LOG_DIR = "logs"
    DEFAULT_LOG_FILE = "audit.jsonl"

    def __init__(
        self,
        log_dir: Optional[str] = None,
        log_file: Optional[str] = None,
        buffered: bool = False,
    ) -> None:
        """
        Initialize the audit logger.

        Args:
            log_dir: Directory for log files. Defaults to 'logs/'
            log_file: Log file name. Defaults to 'audit.jsonl'
            buffered: If True, buffer results in memory and write on flush()
        """
        self._log_dir = Path(log_dir or self.DEFAULT_LOG_DIR)
        self._log_file = log_file or self.DEFAULT_LOG_FILE
        self._log_path = self._log_dir / self._log_file
        self._buffered = buffered
        self._buffer: List[GameResult] = []

        # Ensure log directory exists
        self._ensure_log_directory()

    @property
    def log_path(self) -> Path:
        """Return the full path to the log file."""
        return self._log_path

    def _ensure_log_directory(self) -> None:
        """Create the log directory if it doesn't exist."""
        self._log_dir.mkdir(parents=True, exist_ok=True)

    def log_result(
        self,
        strategy: str,
        moves: int,
        score: int,
        max_tiles: int,
        avg_time_per_move: float,
        result: str,
        grid_width: int,
        grid_height: int,
        run_id: int = 0,
    ) -> None:
        """
        Log a game result to the JSONL file.

        Args:
            strategy: The bot strategy used
            moves: Total number of moves made
            score: Final score (snake length)
            max_tiles: Maximum possible tiles on grid
            avg_time_per_move: Average time per move in seconds
            result: Game result (WIN, COLLISION_WALL, COLLISION_SELF)
            grid_width: Grid width in tiles
            grid_height: Grid height in tiles
            run_id: Run identifier for batch executions
        """
        game_result = GameResult(
            timestamp=datetime.now(timezone.utc).isoformat(),
            strategy=strategy,
            moves=moves,
            score=score,
            max_tiles=max_tiles,
            avg_time_per_move=avg_time_per_move,
            result=result,
            grid_size=f"{grid_width}x{grid_height}",
            run_id=run_id,
        )

        if self._buffered:
            self._buffer.append(game_result)
        else:
            self._append_to_log(game_result)

    def flush(self) -> None:
        """
        Flush buffered results to the log file.

        This method should be called at the end of a batch execution
        to ensure all buffered results are written to disk.
        """
        if not self._buffer:
            return

        with open(self._log_path, "a", encoding="utf-8") as f:
            for result in self._buffer:
                f.write(json.dumps(result.to_dict()) + "\n")

        self._buffer.clear()

    def _append_to_log(self, result: GameResult) -> None:
        """Append a game result to the JSONL file."""
        with open(self._log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(result.to_dict()) + "\n")

    def read_all_results(self) -> List[dict]:
        """
        Read all results from the JSONL file.

        Returns:
            List of dictionaries representing all logged results
        """
        if not self._log_path.exists():
            return []

        results = []
        with open(self._log_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        results.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue

        return results

    def get_results_by_strategy(self, strategy: str) -> List[dict]:
        """
        Get all results for a specific strategy.

        Args:
            strategy: The strategy name to filter by

        Returns:
            List of results for the specified strategy
        """
        return [r for r in self.read_all_results() if r.get("strategy") == strategy]

    def get_statistics(self) -> dict:
        """
        Calculate aggregate statistics from all logged results.

        Returns:
            Dictionary containing aggregate statistics
        """
        results = self.read_all_results()

        if not results:
            return {"total_games": 0, "strategies": {}}

        stats = {"total_games": len(results), "strategies": {}}

        # Group by strategy
        strategy_results: dict[str, List[dict]] = {}
        for r in results:
            strat = r.get("strategy", "UNKNOWN")
            if strat not in strategy_results:
                strategy_results[strat] = []
            strategy_results[strat].append(r)

        # Calculate per-strategy stats
        for strat, games in strategy_results.items():
            wins = sum(1 for g in games if g.get("result") == "WIN")
            scores = [g.get("score", 0) for g in games]
            times = [g.get("avg_time_per_move", 0) for g in games]

            stats["strategies"][strat] = {
                "games": len(games),
                "wins": wins,
                "win_rate": (wins / len(games) * 100) if games else 0,
                "avg_score": sum(scores) / len(scores) if scores else 0,
                "max_score": max(scores) if scores else 0,
                "min_score": min(scores) if scores else 0,
                "avg_time_per_move": sum(times) / len(times) if times else 0,
            }

        return stats

    def clear_log(self) -> None:
        """Clear the log file by deleting it."""
        if self._log_path.exists():
            self._log_path.unlink()


class BatchStatistics:
    """
    Helper class for collecting and displaying batch execution statistics.
    """

    def __init__(self) -> None:
        """Initialize batch statistics collector."""
        self._results: List[dict] = []

    def add_result(
        self,
        strategy: str,
        moves: int,
        score: int,
        max_tiles: int,
        avg_time_per_move: float,
        result: str,
        grid_size: str,
    ) -> None:
        """Add a game result to the batch statistics."""
        self._results.append(
            {
                "strategy": strategy,
                "moves": moves,
                "score": score,
                "max_tiles": max_tiles,
                "avg_time_per_move": avg_time_per_move,
                "result": result,
                "grid_size": grid_size,
            }
        )

    @property
    def total_games(self) -> int:
        """Return total number of games in the batch."""
        return len(self._results)

    @property
    def wins(self) -> int:
        """Return number of wins."""
        return sum(1 for r in self._results if r["result"] == "WIN")

    @property
    def win_rate(self) -> float:
        """Return win rate as percentage."""
        if not self._results:
            return 0.0
        return (self.wins / self.total_games) * 100

    @property
    def average_score(self) -> float:
        """Return the average score of completed games."""
        if not self._results:
            return 0.0
        scores = [r["score"] for r in self._results]
        return sum(scores) / len(scores)

    @property
    def max_score(self) -> int:
        """Return the maximum score in the batch."""
        if not self._results:
            return 0
        return max(r["score"] for r in self._results)

    def get_summary(self) -> str:
        """
        Generate a summary string of the batch statistics.

        Returns:
            Formatted summary string
        """
        if not self._results:
            return "No games in batch."

        scores = [r["score"] for r in self._results]
        moves = [r["moves"] for r in self._results]
        times = [r["avg_time_per_move"] for r in self._results]

        summary_lines = [
            "\n" + "=" * 50,
            "           BATCH EXECUTION SUMMARY",
            "=" * 50,
            f"  Total Games:      {self.total_games}",
            f"  Wins:             {self.wins}",
            f"  Win Rate:         {self.win_rate:.2f}%",
            "-" * 50,
            f"  Average Score:    {sum(scores) / len(scores):.1f}",
            f"  Max Score:        {max(scores)}",
            f"  Min Score:        {min(scores)}",
            "-" * 50,
            f"  Average Moves:    {sum(moves) / len(moves):.1f}",
            f"  Avg Time/Move:    {sum(times) / len(times) * 1000:.3f} ms",
            "=" * 50 + "\n",
        ]

        return "\n".join(summary_lines)

    def print_summary(self) -> None:
        """Print the batch summary to console."""
        print(self.get_summary())
