"""Colours for Python code. It also has to work while a line is only half typed, so it never fails."""

import builtins
import functools
import keyword
import re

COLORS = {
    "plain": (226, 226, 238),
    "keyword": (255, 140, 170),
    "string": (158, 220, 140),
    "number": (255, 190, 110),
    "comment": (142, 140, 170),
    "builtin": (120, 200, 255),
    "def": (255, 214, 120),
    "operator": (190, 180, 230),
    "decorator": (255, 170, 230),
    "error": (255, 122, 122),
}
BUILTINS = {name for name in dir(builtins) if not name.startswith("_") and name[0].islower()}
PATTERN = re.compile(
    r"""
    (?P<comment>\#[^\n]*)
  | (?P<string>(?i:[rbuf]{0,2})(?:\"\"\"[\s\S]*?(?:\"\"\"|\Z)|'''[\s\S]*?(?:'''|\Z)
        |"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?))
  | (?P<decorator>(?m:^\s*)@[\w.]+)
  | (?P<number>\b\d[\w.]*)
  | (?P<name>[^\W\d]\w*)
  | (?P<operator>[^\w\s])
  | (?P<space>\s+)
""",
    re.VERBOSE,
)
SOFT = {"match", "case"}


@functools.lru_cache(maxsize=256)
def highlight(code: str) -> tuple:
    """Every line of code as a tuple of (text, kind) pieces. Joined again they give exactly the code."""
    lines, previous = [[]], ""
    for match in PATTERN.finditer(code):
        kind, text = match.lastgroup, match.group()
        if kind == "name":
            start = code.rfind("\n", 0, match.start()) + 1
            first = not code[start : match.start()].strip()
            if keyword.iskeyword(text) or (
                text in SOFT and first and code[start:].split("\n")[0].rstrip().endswith(":")
            ):
                kind = "keyword"
            elif previous in ("def", "class"):
                kind = "def"
            else:
                kind = "builtin" if text in BUILTINS and previous != "." else "plain"
        elif kind == "space":
            kind = "plain"
        if text.strip():
            previous = text
        for number, piece in enumerate(text.split("\n")):
            if number:
                lines.append([])
            if piece:
                lines[-1].append((piece, kind))
    return tuple(tuple(line) for line in lines)
