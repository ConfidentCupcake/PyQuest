# Hangman
import random

WORDS = ["python", "library", "function", "loop"]


def hidden(word, guessed):
    return word


def main():
    word = random.choice(WORDS)
    print(hidden(word, []))


if __name__ == "__main__":
    main()
