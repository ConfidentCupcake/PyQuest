import time
from functools import wraps


class Timer:
    """Measures the time of a with block, even if it ends with an error."""

    def __enter__(self):
        self.seconds = 0.0
        self.start = time.perf_counter()
        return self

    def __exit__(self, kind, error, trace):
        self.seconds = time.perf_counter() - self.start
        return False


def timer(function):
    """Print how long each call takes."""
    @wraps(function)
    def wrapper(*args, **kwargs):
        with Timer() as watch:
            result = function(*args, **kwargs)
        print(f"{function.__name__} took {watch.seconds:.3f} s")
        return result
    return wrapper


def log_calls(function):
    """Print each call with its arguments and its result."""
    @wraps(function)
    def wrapper(*args, **kwargs):
        parts = [repr(a) for a in args] + [f"{name}={value!r}" for name, value in kwargs.items()]
        result = function(*args, **kwargs)
        print(f"{function.__name__}({', '.join(parts)}) -> {result!r}")
        return result
    return wrapper


def retry(times):
    """Call a function again after an error, at most this many times in total."""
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


if __name__ == "__main__":
    @timer
    @log_calls
    def add(a, b):
        return a + b

    print(add(2, b=3))
