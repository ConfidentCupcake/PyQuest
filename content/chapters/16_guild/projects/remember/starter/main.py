from functools import wraps


def remember(function):
    """Call the function only once for the same arguments."""
    return function


def retry(times):
    """Try a function several times."""
