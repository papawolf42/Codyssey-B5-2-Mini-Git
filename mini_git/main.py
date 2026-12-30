"""MiniGit REPL command loop."""

from mini_git.commands import run_command
from mini_git.decorator import handle_error
from mini_git.git import MiniGit
from mini_git.parser import tokenize


@handle_error((EOFError, KeyboardInterrupt))
def main():
    """Run commands at the mini-git> prompt until exit or quit is entered."""
    git = MiniGit()

    while True:
        line = input("mini-git> ").strip()

        if not line:
            continue

        if line.lower() in ("exit", "quit"):
            return

        tokens = tokenize(line)
        if tokens is None:
            continue

        result = run_command(git, tokens)
        if result is not None:
            print(result)
