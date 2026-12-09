from pathlib import Path

import pytest

from game import (
    MAX_GUESSES,
    WORD_LENGTH,
    WORDS,
    Game,
    evaluate_guess,
    load_words,
)


def test_evaluate_guess_fully_correct() -> None:
    result = evaluate_guess("SPINE", "spine")

    assert result.statuses == ["correct"] * WORD_LENGTH
    assert str(result) == "S  P  I  N  E\n✓  ✓  ✓  ✓  ✓"


def test_evaluate_guess_mixes_correct_present_and_absent() -> None:
    result = evaluate_guess("CRANE", "CIRAL")

    assert result.statuses == [
        "correct",
        "absent",
        "present",
        "present",
        "absent",
    ]


def test_evaluate_guess_handles_duplicate_letters() -> None:
    result = evaluate_guess("SPINE", "SPEED")

    assert result.statuses == [
        "correct",
        "correct",
        "present",
        "absent",
        "absent",
    ]
    assert str(result) == "S  P  E  E  D\n✓  ✓  ~  ✗  ✗"


def test_evaluate_guess_rejects_wrong_length() -> None:
    with pytest.raises(ValueError, match=f"exactly {WORD_LENGTH}"):
        evaluate_guess("WORD", "GUESS")


def test_load_words_reads_and_validates_file(tmp_path: Path) -> None:
    word_file = tmp_path / "words.txt"
    word_file.write_text("apple\nbeach\n", encoding="utf-8")

    assert load_words(word_file) == ["apple", "beach"]

    word_file.write_text("apple\nfour\n", encoding="utf-8")
    with pytest.raises(
        ValueError, match=rf"line 2.*exactly {WORD_LENGTH} letters"
    ):
        load_words(word_file)


def test_word_list_has_at_least_fifty_lowercase_five_letter_words() -> None:
    assert len(WORDS) >= 50
    assert all(len(word) == WORD_LENGTH and word.islower() for word in WORDS)


def test_make_guess_returns_result_and_tracks_guess() -> None:
    game = Game("spine", ["spine", "speed"])

    result = game.make_guess("speed")

    assert result is game.guesses[0]
    assert not game.is_won
    assert not game.is_over
    assert str(game).endswith(f"Attempts remaining: {MAX_GUESSES - 1}")


def test_make_guess_rejects_word_not_in_word_list() -> None:
    game = Game("spine", ["spine"])

    with pytest.raises(ValueError, match="not in the word list"):
        game.make_guess("crane")

    assert game.guesses == []


def test_is_won_after_correct_guess() -> None:
    game = Game("spine", ["spine"])

    game.make_guess("SPINE")

    assert game.is_won
    assert game.is_over


def test_is_over_after_six_failed_guesses() -> None:
    secret = WORDS[0]
    game = Game(secret, WORDS)
    failed_guesses = [word for word in WORDS if word != secret][:MAX_GUESSES]

    for guess in failed_guesses:
        game.make_guess(guess)

    assert len(failed_guesses) == MAX_GUESSES
    assert not game.is_won
    assert game.is_over
    assert str(game).endswith("Attempts remaining: 0")
