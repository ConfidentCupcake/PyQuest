from collections import deque


def read_roads(path):
    roads = {}
    with open(path, encoding="utf-8") as file:
        for line in file:
            ...  # your code
    return roads


def stops(roads, start, goal):
    ...


def fastest(roads, start, goal):
    ...


if __name__ == "__main__":
    roads = read_roads("roads.txt")
    print(roads)
