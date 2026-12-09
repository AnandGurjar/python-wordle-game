import random

from game import MAX_GUESSES, Game, load_words
from history import GameHistory


def main() -> None:
    words = load_words()
    secret_word = random.choice(words)
    game = Game(secret_word, words)
    history = GameHistory()

    while True:
        print(game)
        if game.is_over:
            break

        guess = input("Enter your guess: ").strip()
        try:
            game.make_guess(guess)
        except ValueError as error:
            print(error)

    if game.is_won:
        print(f"You got it in {len(game.guesses)}/{MAX_GUESSES}!")
    else:
        print(f"The word was {game.secret_word.upper()}")

    history.record_game(
        game.is_won,
        len(game.guesses),
        game.secret_word,
    )

    print("\nYour stats:")
    print(f"Games played: {history.total_games}")
    print(f"Wins: {history.total_wins}")
    print(f"Win percentage: {history.win_percentage:.1f}%")
    print(f"Current streak: {history.current_streak}")
    print(f"Best streak: {history.best_streak}")


if __name__ == "__main__":
    main()