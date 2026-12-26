import re
from collections import Counter

PATTERN = re.compile(r"(\d\d:\d\d) ([A-Z]+) (\w+): (.+)")


def parse(line):
    """(time, level, machine, message) or None."""
    match = PATTERN.fullmatch(line.strip())
    return match.groups() if match else None


def errors(lines):
    """Yield the parsed lines with the level ERROR."""
    for line in lines:
        entry = parse(line)
        if entry and entry[1] == "ERROR":
            yield entry


def worst(lines):
    """The machine with the most errors."""
    found = Counter(entry[2] for entry in errors(lines)).most_common(1)
    return found[0][0] if found else None
