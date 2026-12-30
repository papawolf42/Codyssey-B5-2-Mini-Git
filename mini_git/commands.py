"""MiniGit command dispatcher and output formatter."""

from mini_git.decorator import handle_error
from mini_git.git import MiniGit
from mini_git.hash import short_hash


def _cmd_init(git: MiniGit, tokens: list[str]):
    git.init(tokens[1])
    return (
        "Initialized repository.\n"
        f"Current branch: {git.branch}\n"
        f"Current user: {git.user}"
    )


def _cmd_commit(git: MiniGit, tokens: list[str]):
    git.commit(tokens[1])
    return f"[{git.branch} {short_hash(git.head)}] {tokens[1]}"


# (실행 함수, 예상 토큰 수). None이면 가변 길이로 핸들러가 직접 검사한다.
COMMANDS = {
    "init": (_cmd_init, 2),
    "commit": (_cmd_commit, 2),
}


@handle_error(ValueError)
def run_command(git: MiniGit, tokens: list[str]):
    """Resolve and run a command after checking token count; return None if empty."""
    if len(tokens) == 0:
        return None

    cmd_name = tokens[0].lower()
    if cmd_name not in COMMANDS:
        raise ValueError(f"Unknown command: {cmd_name}")

    cmd_func, expected_len = COMMANDS[cmd_name]
    if expected_len is not None and len(tokens) != expected_len:
        raise ValueError(f"Invalid args: '{cmd_name}' expects {expected_len}, got {len(tokens)}")

    return cmd_func(git, tokens)
