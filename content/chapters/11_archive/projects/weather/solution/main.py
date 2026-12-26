import csv
import json
from datetime import date


def load(path):
    """Read all good days and count the broken rows."""
    days = []
    skipped = 0
    with open(path, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            try:
                days.append((date.fromisoformat(row["date"]), float(row["temperature"])))
            except ValueError:
                skipped += 1
    return days, skipped


def warmest(days):
    """The day with the highest temperature."""
    best = days[0]
    for day in days:
        if day[1] > best[1]:
            best = day
    return best


def monthly_average(days):
    """Month number -> average temperature."""
    months = {}
    for day, temperature in days:
        if day.month not in months:
            months[day.month] = []
        months[day.month].append(temperature)
    averages = {}
    for month, values in months.items():
        averages[month] = sum(values) / len(values)
    return averages


def days_above(days, limit):
    """How many days were warmer than the limit."""
    return len([day for day in days if day[1] > limit])


def save_summary(days, skipped, path):
    """Write the most important results to a JSON file."""
    summary = {
        "skipped": skipped,
        "warmest": str(warmest(days)[0]),
        "hot_days": days_above(days, 25),
        "months": monthly_average(days),
    }
    with open(path, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)


def coldest_week(days):
    """The first date of the seven days with the lowest average."""
    best_start, best_total = None, None
    for start in range(len(days) - 6):
        total = 0
        for _, temperature in days[start:start + 7]:
            total += temperature
        if best_total is None or total < best_total:
            best_start, best_total = days[start][0], total
    return best_start


def main():
    days, skipped = load("weather.csv")
    print(len(days), "days,", skipped, "rows skipped")
    day, temperature = warmest(days)
    print("Warmest:", day, temperature)
    for month, average in monthly_average(days).items():
        print(f"{month:>2} {average:>6.1f} °C")
    save_summary(days, skipped, "summary.json")


if __name__ == "__main__":
    main()
