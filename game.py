from collections import Counter
from pathlib import Path

MAX_GUESSES = 6
WORD_LENGTH = 5


def load_words(path: Path | None = None) -> list[str]:
    """Load five-letter words from a file, rejecting malformed entries."""
    words_path = path or Path(__file__).with_name("words.txt")
    words = []

    with words_path.open(encoding="utf-8") as word_file:
        for line_number, line in enumerate(word_file, start=1):
            word = line.strip()
            if len(word) != WORD_LENGTH:
                raise ValueError(
                    f"{words_path}: line {line_number} must contain exactly "
                    f"{WORD_LENGTH} letters, got {word!r}"
                )
            words.append(word)

    return words


WORDS = load_words()


class GuessResult:
    """Store and render the letter-by-letter result of one guess."""

    def __init__(self, guess: str, statuses: list[str]) -> None:
        if len(guess) != WORD_LENGTH or len(statuses) != WORD_LENGTH:
            raise ValueError(
                f"A guess result must contain exactly {WORD_LENGTH} letters"
            )
        if any(status not in {"correct", "present", "absent"} for status in statuses):
            raise ValueError("Statuses must be 'correct', 'present', or 'absent'")

        self.guess = guess.upper()
        self.statuses = statuses

    def __str__(self) -> str:
        symbols = {"correct": "✓", "present": "~", "absent": "✗"}
        letters_line = "  ".join(self.guess)
        statuses_line = "  ".join(symbols[status] for status in self.statuses)
        return f"{letters_line}\n{statuses_line}"


def evaluate_guess(secret: str, guess: str) -> GuessResult:
    """Classify each guessed letter against the secret, accounting for duplicates."""
    if len(secret) != WORD_LENGTH or len(guess) != WORD_LENGTH:
        raise ValueError(
            f"Secret and guess must each contain exactly {WORD_LENGTH} letters"
        )

    secret = secret.upper()
    guess = guess.upper()
    statuses = ["absent"] * WORD_LENGTH
    remaining = Counter()

    for index, (secret_letter, guessed_letter) in enumerate(zip(secret, guess)):
        if guessed_letter == secret_letter:
            statuses[index] = "correct"
        else:
            remaining[secret_letter] += 1

    for index, guessed_letter in enumerate(guess):
        if statuses[index] == "correct":
            continue
        if remaining[guessed_letter] > 0:
            statuses[index] = "present"
            remaining[guessed_letter] -= 1

    return GuessResult(guess, statuses)


class Game:
    """Manage guesses, win state, and the rendered board for one Wordle game."""

    def __init__(self, secret_word: str, word_list: list[str]) -> None:
        if len(secret_word) != WORD_LENGTH:
            raise ValueError(
                f"Secret word must contain exactly {WORD_LENGTH} letters"
            )

        self.secret_word = secret_word.lower()
        self.word_list = {word.lower() for word in word_list}
        if self.secret_word not in self.word_list:
            raise ValueError("Secret word must be in the word list")
        self.guesses: list[GuessResult] = []

    def make_guess(self, word: str) -> GuessResult:
        if self.is_over:
            raise ValueError("The game is already over")
        if len(word) != WORD_LENGTH:
            raise ValueError(
                f"Guess must contain exactly {WORD_LENGTH} letters"
            )

        normalized_word = word.lower()
        if normalized_word not in self.word_list:
            raise ValueError(f"{word!r} is not in the word list")

        result = evaluate_guess(self.secret_word, normalized_word)
        self.guesses.append(result)
        return result

    @property
    def is_won(self) -> bool:
        return bool(
            self.guesses
            and all(status == "correct" for status in self.guesses[-1].statuses)
        )

    @property
    def is_over(self) -> bool:
        return self.is_won or len(self.guesses) >= MAX_GUESSES

    def __str__(self) -> str:
        board = "\n\n".join(str(result) for result in self.guesses)
        remaining_attempts = MAX_GUESSES - len(self.guesses)
        attempts_line = f"Attempts remaining: {remaining_attempts}"
        return f"{board}\n\n{attempts_line}" if board else attempts_line
