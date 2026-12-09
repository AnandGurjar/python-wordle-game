import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import Mock, patch

from game import MAX_GUESSES
from wordle import main


class WordleEntryPointTests(unittest.TestCase):
    """Exercise the command-line game flow with controlled input and output."""

    def test_invalid_guess_does_not_consume_attempt(self) -> None:
        history = Mock()
        history.total_games = 1
        history.total_wins = 1
        history.win_percentage = 100.0
        history.current_streak = 1
        history.best_streak = 1
        output = StringIO()
        with (
            patch("wordle.load_words", return_value=["spine", "speed"]),
            patch("wordle.random.choice", return_value="spine"),
            patch("wordle.GameHistory", return_value=history),
            patch("builtins.input", side_effect=["crane", "spine"]),
            redirect_stdout(output),
        ):
            main()

        self.assertIn("not in the word list", output.getvalue())
        self.assertIn(f"Attempts remaining: {MAX_GUESSES - 1}", output.getvalue())
        history.record_game.assert_called_once_with(True, 1, "spine")
        self.assertIn("You got it in 1/", output.getvalue())
        self.assertIn("Your stats:", output.getvalue())

    def test_loss_prints_secret_and_records_completed_game(self) -> None:
        words = ["apple", "beach", "chair", "dream", "earth", "flame", "grape"]
        guesses = [word for word in words if word != "apple"][:MAX_GUESSES]
        history = Mock()
        history.total_games = 1
        history.total_wins = 0
        history.win_percentage = 0.0
        history.current_streak = 0
        history.best_streak = 0
        output = StringIO()
        with (
            patch("wordle.load_words", return_value=words),
            patch("wordle.random.choice", return_value="apple"),
            patch("wordle.GameHistory", return_value=history),
            patch("builtins.input", side_effect=guesses),
            redirect_stdout(output),
        ):
            main()

        self.assertIn("The word was APPLE", output.getvalue())
        history.record_game.assert_called_once_with(False, MAX_GUESSES, "apple")


if __name__ == "__main__":
    unittest.main()
