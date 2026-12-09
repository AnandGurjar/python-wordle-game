import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from history import GameHistory


class GameHistoryTests(unittest.TestCase):
    """Check history file creation, persistence, and calculated statistics."""

    def test_creates_history_file_and_reports_empty_stats(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "history.json"

            history = GameHistory(path)

            self.assertTrue(path.exists())
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), [])
            self.assertEqual(history.total_games, 0)
            self.assertEqual(history.total_wins, 0)
            self.assertEqual(history.win_percentage, 0.0)
            self.assertEqual(history.current_streak, 0)
            self.assertEqual(history.best_streak, 0)

    def test_records_games_persists_and_calculates_statistics(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "history.json"
            history = GameHistory(path)
            results = [
                (True, 3, "apple"),
                (True, 2, "beach"),
                (False, 6, "chair"),
                (True, 4, "dream"),
                (True, 1, "earth"),
                (True, 5, "flame"),
                (False, 6, "grape"),
            ]

            for result in results:
                history.record_game(*result)

            self.assertEqual(history.total_games, 7)
            self.assertEqual(history.total_wins, 5)
            self.assertAlmostEqual(history.win_percentage, 5 / 7 * 100)
            self.assertEqual(history.current_streak, 0)
            self.assertEqual(history.best_streak, 3)

            history.record_game(True, 2, "green")
            reloaded = GameHistory(path)

            self.assertEqual(reloaded.total_games, 8)
            self.assertEqual(reloaded.total_wins, 6)
            self.assertEqual(reloaded.current_streak, 1)
            self.assertEqual(reloaded.best_streak, 3)
            self.assertEqual(
                json.loads(path.read_text(encoding="utf-8"))[-1],
                {"won": True, "attempts": 2, "word": "green"},
            )


if __name__ == "__main__":
    unittest.main()
