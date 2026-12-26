"""Code Golf without any drawing: how long a program is, and which medal that gives."""

import io
import tokenize

from pyquest import settings
from pyquest.content import read_toml

TASKS = read_toml(settings.CONTENT_DIR / "golf.toml")["task"]
MEDALS = ("", "bronze", "silver", "gold")


def shortened(code: str) -> str:
    """The part that counts: no comments, no empty lines and no spaces at the ends of lines."""
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(code).readline))
    except (tokenize.TokenError, SyntaxError):
        tokens = []
    lines = code.split("\n")
    for token in tokens:
        if token.type == tokenize.COMMENT:
            row, column = token.start
            lines[row - 1] = lines[row - 1][:column]
    return "\n".join(line.rstrip() for line in lines if line.strip())


def size(code: str) -> int:
    return len(shortened(code))


def limits(task: dict) -> tuple[int, int]:
    """So many characters are allowed for gold and for silver. Every solution that works gets bronze."""
    short, clear = size(task["short"]), size(task["clear"])
    gold = short + max(2, short // 10)
    return gold, max(gold + 5, (short + clear) // 2)


def medal(task: dict, characters: int) -> int:
    """3 is gold, 2 is silver, 1 is bronze."""
    gold, silver = limits(task)
    return 3 if characters <= gold else 2 if characters <= silver else 1


def same(printed: str, wanted: str) -> bool:
    """Spaces at the ends of lines and empty lines at the end do not matter."""
    return [x.rstrip() for x in printed.rstrip().split("\n")] == wanted.split("\n")
