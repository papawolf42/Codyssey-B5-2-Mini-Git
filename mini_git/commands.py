"""MiniGit command dispatcher."""

from mini_git.decorator import handle_error
from mini_git.git import MiniGit


def _cmd_init(git: MiniGit, tokens: list[str]):
    return git.init(tokens[1])


def _cmd_commit(git: MiniGit, tokens: list[str]):
    return git.commit(tokens[1])


def _cmd_branch(git: MiniGit, tokens: list[str]):
    return git.create_branch(tokens[1])


def _cmd_switch(git: MiniGit, tokens: list[str]):
    return git.switch(tokens[1])


def _cmd_merge(git: MiniGit, tokens: list[str]):
    return git.merge(tokens[1])


def _cmd_log(git: MiniGit, tokens: list[str]):
    if len(tokens) == 1:
        return git.log()

    option = tokens[1]
    if len(tokens) != 2 or not option.startswith("--sort-by="):
        raise ValueError("Invalid args: log accepts only --sort-by=date|author")

    return git.log(option.removeprefix("--sort-by="))


def _cmd_path(git: MiniGit, tokens: list[str]):
    return git.path(tokens[1], tokens[2])


def _cmd_ancestors(git: MiniGit, tokens: list[str]):
    return git.ancestors(tokens[1])


def _cmd_search(git: MiniGit, tokens: list[str]):
    arg = tokens[1]
    if arg.startswith("--author="):
        return git.search_author(arg.removeprefix("--author="))

    keywords = arg.split()
    return git.search_keyword(keywords)


# (실행 함수, 예상 토큰 수). None이면 가변 길이로 핸들러가 직접 검사한다.
COMMANDS = {
    "init": (_cmd_init, 2),
    "commit": (_cmd_commit, 2),
    "branch": (_cmd_branch, 2),
    "switch": (_cmd_switch, 2),
    "merge": (_cmd_merge, 2),
    "log": (_cmd_log, None),
    "path": (_cmd_path, 3),
    "ancestors": (_cmd_ancestors, 2),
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
