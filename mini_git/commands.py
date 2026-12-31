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


def _cmd_branch(git: MiniGit, tokens: list[str]):
    git.create_branch(tokens[1])
    return f"Created branch: {tokens[1]}"


def _cmd_switch(git: MiniGit, tokens: list[str]):
    git.switch(tokens[1])
    return f"Switched to branch: {git.branch}"


def _cmd_log(git: MiniGit, tokens: list[str]):
    commits = git.log()

    if len(commits) == 0:
        return "No commits yet"

    lines = [
        f"commit {short_hash(c.hash)} ({c.author}, {c.timestamp:%Y-%m-%d %H:%M:%S})\n{c.message}"
        for c in commits
    ]
    return "\n".join(lines)


def _cmd_search(git: MiniGit, tokens: list[str]):
    arg = tokens[1]
    if arg.startswith("--author="):
        commits = git.search_author(arg.removeprefix("--author="))
    else:
        commits = git.search_keyword(arg)

    if len(commits) == 0:
        return "No commits found."

    lines = [f"- {short_hash(c.hash)}: {c.message}" for c in commits]
    return f"Found {len(commits)} commit(s):\n\n" + "\n".join(lines)


# (실행 함수, 예상 토큰 수). None이면 가변 길이로 핸들러가 직접 검사한다.
COMMANDS = {
    "init": (_cmd_init, 2),
    "commit": (_cmd_commit, 2),
    "branch": (_cmd_branch, 2),
    "switch": (_cmd_switch, 2),
    "log": (_cmd_log, 1),
    "search": (_cmd_search, 2),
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
