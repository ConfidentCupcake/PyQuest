from functools import wraps


def remember(function):
    """Call the function only once for the same arguments."""
    known = {}

    @wraps(function)
    def wrapper(*args):
        if args not in known:
            known[args] = function(*args)
        return known[args]

    return wrapper


def retry(times):
    """Try a function several times."""

    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return function(*args, **kwargs)
                except Exception:
                    if attempt == times:
                        raise

        return wrapper

    return decorator
