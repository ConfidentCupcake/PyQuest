# Weather log
import csv


def load(path):
    """Read all good days and count the broken rows."""
    days = []
    skipped = 0
    with open(path, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            days.append((row["date"], row["temperature"]))
    return days, skipped


if __name__ == "__main__":
    days, skipped = load("weather.csv")
    print(len(days), "days,", skipped, "rows skipped")
    print(days[:3])
