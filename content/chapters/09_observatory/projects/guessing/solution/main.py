import random

EASY_TRIES = 10
HARD_TRIES = 5


def tries_for(level):
    """How often the player may guess."""
    return HARD_TRIES if level == "hard" else EASY_TRIES


def judge(guess, secret):
    """Compare a guess with the secret number."""
    if guess > secret:
        return "too high"
    if guess < secret:
        return "too low"
    return "correct"


def play(secret, tries):
    """Ask until the number is found. Returns True when the player wins."""
    for left in range(tries, 0, -1):
        guess = int(input(f"Your guess ({left} left)? "))
        answer = judge(guess, secret)
        print(answer)
        if answer == "correct":
            return True
    return False


def main():
    level = input("easy or hard? ")
    secret = random.randint(1, 100)
    if play(secret, tries_for(level)):
        print("You win!")
    else:
        print("You lose! It was", secret)


if __name__ == "__main__":
    main()
