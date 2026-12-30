"""Helper functions for running and checking the MiniGit REPL."""

import subprocess
import sys

PROMPT = "mini-git> "
HEX_CHARS = "0123456789abcdef"


def run_repl(steps):
    """Run main.py with the given command keys and return stdout."""
    commands = "\n".join(steps.keys()) + "\n"
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "main.py"],
        input=commands,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=True,
    )
    return result.stdout


def _is_short_hash(token):
    """Return True if token is a 6-character lowercase hex string."""
    if len(token) != 6:
        return False

    for ch in token:
        if ch not in HEX_CHARS:
            return False

    return True


def _mask_hash(text):
    """Replace 6-char hex commit hashes in known output slots with {hash}."""
    lines = []

    for line in text.splitlines():
        if line.startswith("[") and "] " in line:
            head, message = line.split("] ", 1)
            parts = head.split(" ", 1)
            if len(parts) == 2 and _is_short_hash(parts[1]):
                line = f"{parts[0]} {{hash}}] {message}"
        elif line.startswith("- ") and ": " in line:
            prefix, message = line.split(": ", 1)
            token = prefix[2:]
            if _is_short_hash(token):
                line = f"- {{hash}}: {message}"

        lines.append(line)

    return "\n".join(lines)


def assert_outputs(case, output, steps):
    """Assert that each prompt output exactly matches its expected value in steps."""
    outputs = output.split(PROMPT)[1:]
    expected_list = list(steps.values())

    case.assertEqual(len(outputs), len(expected_list))

    for i in range(len(expected_list)):
        actual = _mask_hash(outputs[i].strip())
        case.assertEqual(actual, expected_list[i])
