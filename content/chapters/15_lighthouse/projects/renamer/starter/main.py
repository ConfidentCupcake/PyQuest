import io
import tokenize


def rename(code, old, new):
    """The code with another name for a variable."""
    return code.replace(old, new)
