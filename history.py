import json
from pathlib import Path
from typing import Any


class GameHistory:
    """Persist completed games and calculate the player's historical statistics."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path(__file__).with_name("history.json")
        if self.path.exists():
            self._games = self._load()
        else:
            self._games: list[dict[str, Any]] = []
            self._save()

    def _load(self) -> list[dict[str, Any]]:
        with self.path.open(encoding="utf-8") as history_file:
            games = json.load(history_file)

        if not isinstance(games, list):
            raise TypeError(f"{self.path} must contain a JSON list of games")

        for index, game in enumerate(games, start=1):
            if (
                not isinstance(game, dict)
                or type(game.get("won")) is not bool
                or not isinstance(game.get("attempts"), int)
                or isinstance(game.get("attempts"), bool)
                or not isinstance(game.get("word"), str)
            ):
                raise ValueError(
                    f"{self.path}: game record {index} must contain "
                    "'won' (bool), 'attempts' (int), and 'word' (str)"
                )

        return games

    def _save(self) -> None:
        with self.path.open("w", encoding="utf-8") as history_file:
            json.dump(self._games, history_file, indent=2)
            history_file.write("\n")

    def record_game(self, won: bool, attempts: int, word: str) -> None:
        if type(won) is not bool:
            raise TypeError("won must be a bool")
        if not isinstance(attempts, int) or isinstance(attempts, bool):
            raise TypeError("attempts must be an int")
        if not isinstance(word, str):
            raise TypeError("word must be a str")

        self._games.append({"won": won, "attempts": attempts, "word": word})
        self._save()

    @property
    def total_games(self) -> int:
        return len(self._games)

    @property
    def total_wins(self) -> int:
        return sum(game["won"] for game in self._games)

    @property
    def win_percentage(self) -> float:
        if not self._games:
            return 0.0
        return self.total_wins / self.total_games * 100

    @property
    def current_streak(self) -> int:
        streak = 0
        for game in reversed(self._games):
            if not game["won"]:
                break
            streak += 1
        return streak

    @property
    def best_streak(self) -> int:
        best = current = 0
        for game in self._games:
            if game["won"]:
                current += 1
                best = max(best, current)
            else:
                current = 0
        return best