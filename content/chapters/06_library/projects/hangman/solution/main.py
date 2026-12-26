import random

WORDS = ["python", "library", "function", "loop", "variable", "letter"]
PARTS = ["  +---+", "  |   |", "  |   O", "  |  /|\\", "  |  / \\", "==+====="]


def hidden(word, guessed):
    """The word with _ for every letter that is still unknown."""
    text = ""
    for letter in word:
        text += letter if letter in guessed else "_"
    return text


def is_solved(word, guessed):
    """True when no letter is hidden any more."""
    return "_" not in hidden(word, guessed)


def gallows(lives):
    """One more line of the picture for every lost life."""
    return "\n".join(PARTS[:6 - lives])


def ask_letter(guessed):
    """Ask until the answer is a single new letter."""
    while True:
        letter = input("Letter? ").lower()
        if len(letter) == 1 and letter not in guessed:
            return letter
        print("Please type one new letter.")


def main():
    """Play one round."""
    word = random.choice(WORDS)
    guessed = []
    lives = 6
    while lives > 0 and not is_solved(word, guessed):
        print(hidden(word, guessed), f"({lives} lives)")
        letter = ask_letter(guessed)
        guessed.append(letter)
        if letter not in word:
            lives -= 1
            print(gallows(lives))
    print("You win!" if lives > 0 else "You lose!", "The word was", word)


if __name__ == "__main__":
    main()
