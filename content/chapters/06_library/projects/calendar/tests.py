from pq import eq, get


def test_leap():
    "is_leap() | is_leap()"
    is_leap = get("main", "is_leap")
    for year, want in ((2024, True), (2023, False), (1900, False), (2000, True)):
        eq(bool(is_leap(year)), want, f"is_leap({year})")


def test_days():
    "days() | days()"
    days = get("main", "days")
    for month, year, want in ((1, 2023, 31), (4, 2023, 30), (2, 2023, 28), (2, 2024, 29), (12, 2023, 31)):
        eq(days(month, year), want, f"days({month}, {year})")
