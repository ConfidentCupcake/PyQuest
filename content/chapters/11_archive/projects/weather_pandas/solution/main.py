import pandas as pd


def load(path):
    """Read the table and keep only good rows."""
    table = pd.read_csv(path)
    table["date"] = pd.to_datetime(table["date"], errors="coerce")
    table["temperature"] = pd.to_numeric(table["temperature"], errors="coerce")
    return table.dropna()


def warmest(table):
    """The highest temperature."""
    return float(table["temperature"].max())


def monthly_average(table):
    """Month number -> average temperature."""
    averages = {}
    for month, value in table.groupby(table["date"].dt.month)["temperature"].mean().items():
        averages[int(month)] = float(value)
    return averages


def days_above(table, limit):
    """How many days were warmer than the limit."""
    return int((table["temperature"] > limit).sum())


def chart(table, path):
    """Save the monthly averages as a line chart."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    averages = monthly_average(table)
    figure, axes = plt.subplots()
    axes.plot(list(averages), list(averages.values()), marker="o")
    axes.set_title("Average temperature 2025")
    axes.set_xlabel("Month")
    axes.set_ylabel("Temperature in °C")
    figure.savefig(path)
    plt.close(figure)


if __name__ == "__main__":
    table = load("weather.csv")
    print("Warmest:", warmest(table))
    print(monthly_average(table))
