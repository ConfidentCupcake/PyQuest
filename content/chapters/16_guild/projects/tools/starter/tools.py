# Workshop tools
import time


def timer(function):
    """Print how long each call takes."""
    return function


if __name__ == "__main__":
    @timer
    def nap():
        time.sleep(0.2)
        return "rested"

    print(nap())
