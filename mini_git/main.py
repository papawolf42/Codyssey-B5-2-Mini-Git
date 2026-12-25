"""Mini Git REPL 입력 루프를 실행한다."""

from mini_git.decorator import handle_repl_error
from mini_git.parser import tokenize


@handle_repl_error
def main():
    """mini-git> 프롬프트를 띄우고 종료 명령까지 입력을 반복한다."""
    while True:
        line = input("mini-git> ").strip()

        if not line:
            continue

        tokens = tokenize(line)

        if tokens[0].lower() in ("exit", "quit"):
            print("장비를 정지합니다.")
            return

        print(line)
