"""REPL 실행 중 발생하는 종료 예외를 처리하는 데코레이터."""

import functools


def handle_repl_error(func):
    """REPL에서 발생하는 종료 예외를 잡아 깔끔하게 끝내는 데코레이터."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (EOFError, KeyboardInterrupt) as exc:
            print(f"\n{type(exc).__name__}: 장비를 정지합니다.")
            return

    return wrapper
