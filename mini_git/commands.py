"""토큰을 해석해 알맞은 MiniGit 메서드에 연결하고 출력 문자열을 반환한다."""


def _cmd_init(git, tokens):
    git.init(tokens[1])
    return (
        "Initialized repository.\n"
        f"Current branch: {git.branch}\n"
        f"Current user: {git.user}"
    )


def _cmd_commit(git, tokens):
    git.commit(tokens[1])
    return f"[{git.branch} {git.head}] {tokens[1]}"


# (실행 함수, 예상 토큰 수). None이면 가변 길이로 핸들러가 직접 검사한다.
COMMANDS = {
    "init": (_cmd_init, 2),
    "commit": (_cmd_commit, 2),
}


def run_command(git, tokens):
    """첫 번째 토큰으로 명령어를 찾아 인자 수를 검사하고 실행한다."""
    if len(tokens) == 0:
        return None

    cmd_name = tokens[0].lower()
    if cmd_name not in COMMANDS:
        raise ValueError(f"Unknown command: {cmd_name}")

    cmd_func, expected_len = COMMANDS[cmd_name]
    if expected_len is not None and len(tokens) != expected_len:
        raise ValueError(f"Invalid args: '{cmd_name}' expects {expected_len}, got {len(tokens)}")

    return cmd_func(git, tokens)
