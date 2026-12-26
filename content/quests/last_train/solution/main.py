import bisect


def next_trains(trains, now, count=3):
    count = min(count, len(trains))
    place = bisect.bisect_left(trains, now)
    found = trains[place : place + count]
    return found + trains[: count - len(found)]
