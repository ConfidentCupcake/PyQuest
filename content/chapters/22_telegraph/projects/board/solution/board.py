import json
import time
from urllib.error import HTTPError
from urllib.request import urlopen

KEYS = {"time", "to", "gate", "delay"}


class BoardError(Exception):
    """The departures could not be loaded."""


def fetch(url, timeout=1):
    """Load the list of departures. Every problem becomes a BoardError."""
    try:
        with urlopen(url, timeout=timeout) as response:
            data = json.load(response)
    except HTTPError as error:
        raise BoardError(f"The server answered with status {error.code}.") from error
    except TimeoutError as error:
        raise BoardError("The server takes too long.") from error
    except OSError as error:
        raise BoardError("There is no connection to the server.") from error
    except ValueError as error:
        raise BoardError("The answer is not readable.") from error
    if not isinstance(data, list) or not all(isinstance(d, dict) and KEYS <= d.keys() for d in data):
        raise BoardError("The answer is incomplete.")
    return data


def fetch_with_retry(url, tries=3, wait=0.1):
    """Like fetch, but try again after a problem and wait longer every time."""
    for attempt in range(tries):
        try:
            return fetch(url)
        except BoardError:
            if attempt == tries - 1:
                raise
            time.sleep(wait * 2 ** attempt)


def table(departures):
    """One line per ferry, sorted by time."""
    lines = []
    for ferry in sorted(departures, key=lambda d: d["time"]):
        delay = f"+{ferry['delay']}" if ferry["delay"] else ""
        lines.append(f"{ferry['time']}  {ferry['to']:<20}{ferry['gate']:>3}  {delay}".rstrip())
    return "\n".join(lines)


def board(url):
    """The table, or a message for the people on the pier."""
    try:
        return table(fetch(url))
    except BoardError as error:
        return f"No departures at the moment. {error}"


if __name__ == "__main__":
    import ferry_server

    address = ferry_server.start()
    for page in ("/departures", "/error", "/broken"):
        print(board(address + page), end="\n\n")
