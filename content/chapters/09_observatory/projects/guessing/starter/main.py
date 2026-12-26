# Number guessing game
import random

EASY_TRIES = 10
HARD_TRIES = 5


def main():
    secret = random.randint(1, 100)
    level = input("easy or hard? ")
    guess = int(input("Your guess? "))
    print(guess == secret, level)


if __name__ == "__main__":
    main()
