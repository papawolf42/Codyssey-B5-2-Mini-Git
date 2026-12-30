"""Decorator for handling expected REPL exceptions."""

import functools


def handle_error(exceptions):
    """Return a decorator that prints matching exceptions and returns None."""

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except exceptions as exc:
                print(exc)
                return

        return wrapper

    return decorator
