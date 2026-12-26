from collections import deque
from heapq import heappop, heappush


def read_roads(path):
    roads = {}
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            first, second, minutes = [part.strip() for part in line.split(",")]
            roads.setdefault(first, {})[second] = int(minutes)
            roads.setdefault(second, {})[first] = int(minutes)
    return roads


def stops(roads, start, goal):
    todo, seen = deque([[start]]), {start}
    while todo:
        way = todo.popleft()
        if way[-1] == goal:
            return way
        for other in roads.get(way[-1], {}):
            if other not in seen:
                seen.add(other)
                todo.append([*way, other])
    return None


def spread(roads, start):
    """Every place with its time and way, the nearest first."""
    todo, done = [(0, [start])], set()
    while todo:
        minutes, way = heappop(todo)
        place = way[-1]
        if place in done:
            continue
        done.add(place)
        yield minutes, way
        for other, more in roads.get(place, {}).items():
            heappush(todo, (minutes + more, [*way, other]))


def fastest(roads, start, goal):
    return next(((minutes, way) for minutes, way in spread(roads, start) if way[-1] == goal), None)


def reachable(roads, start, minutes):
    return sorted(way[-1] for time, way in spread(roads, start) if time <= minutes and len(way) > 1)


if __name__ == "__main__":
    roads = read_roads("roads.txt")
    found = fastest(roads, input("Start: "), input("Goal: "))
    if found:
        minutes, way = found
        print(f"{minutes} minutes: {' -> '.join(way)}")
    else:
        print("No way")
