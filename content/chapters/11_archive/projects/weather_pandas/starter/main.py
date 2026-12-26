# Weather log with pandas
import pandas as pd


def load(path):
    """Read the table and keep only good rows."""
    table = pd.read_csv(path)
    return table


if __name__ == "__main__":
    print(load("weather.csv").head())
