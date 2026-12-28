"""MiniGit prompt loop (currently echoes input)."""

from mini_git.decorator import handle_repl_error
from mini_git.parser import tokenize


@handle_repl_error
def main():
    """Echo input at the mini-git> prompt until exit or quit is entered."""
    while True:
        line = input("mini-git> ").strip()

        if not line:
            continue

        tokens = tokenize(line)

        if tokens[0].lower() in ("exit", "quit"):
            print("장비를 정지합니다.")
            return

        print(line)
