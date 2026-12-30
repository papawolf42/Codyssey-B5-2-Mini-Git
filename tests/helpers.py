"""Helper functions for running and checking the MiniGit REPL."""

import subprocess
import sys

PROMPT = "mini-git> "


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


def assert_outputs(case, output, steps):
    """Assert that each prompt output matches its expected value in steps."""
    outputs = output.split(PROMPT)[1:]
    expected_list = list(steps.values())

    case.assertEqual(len(outputs), len(expected_list))

    for i in range(len(expected_list)):
        actual = outputs[i].strip()
        expected = expected_list[i]

        if expected == "":
            case.assertEqual(actual, "")
        else:
            case.assertIn(expected, actual)
