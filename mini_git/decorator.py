"""Decorator for handling EOFError and KeyboardInterrupt in the REPL."""

import functools


def handle_repl_error(func):
    """Return a wrapper that prints a notice and returns None on EOFError or KeyboardInterrupt."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (EOFError, KeyboardInterrupt) as exc:
            print(f"\n{type(exc).__name__}: 장비를 정지합니다.")
            return

    return wrapper
