import io
import tokenize


def rename(code, old, new):
    """The code with another name for a variable."""
    lines = code.split("\n")
    tokens = tokenize.generate_tokens(io.StringIO(code).readline)
    places = [t.start for t in tokens if t.type == tokenize.NAME and t.string == old]
    for row, column in reversed(places):
        line = lines[row - 1]
        lines[row - 1] = line[:column] + new + line[column + len(old) :]
    return "\n".join(lines)
