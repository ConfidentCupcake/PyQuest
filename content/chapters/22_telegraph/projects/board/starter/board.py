# Departure board
import json
from urllib.request import urlopen


class BoardError(Exception):
    """The departures could not be loaded."""


def fetch(url, timeout=1):
    """Load the list of departures."""
    with urlopen(url, timeout=timeout) as response:
        return json.load(response)


if __name__ == "__main__":
    import ferry_server

    address = ferry_server.start()
    print(fetch(address + "/departures"))
