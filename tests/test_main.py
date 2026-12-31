"""Tests for the MiniGit REPL entry point."""

import unittest
from tests.helpers import assert_outputs, run_repl


class TestMain(unittest.TestCase):
    def test_repl_flow(self):
        steps = {
            'init "Alice"': (
                "Initialized repository.\n"
                "Current branch: main\n"
                "Current user: Alice"
            ),
            "log": "No commits yet",
            'commit "Initial commit"': "[main {hash}] Initial commit",

            "branch feature": "Created branch: feature",
            "BRANCH feature": "Branch already exists: feature",
            "switch feature": "Switched to branch: feature",
            'commit "Feature commit"': "[feature {hash}] Feature commit",

            "search feature": (
                "Found 1 commit(s):\n"
                "\n"
                "- {hash}: Feature commit"
            ),
            "search commit": (
                "Found 2 commit(s):\n"
                "\n"
                "- {hash}: Initial commit\n"
                "- {hash}: Feature commit"
            ),
            'search "FEATURE commit"': (
                "Found 1 commit(s):\n"
                "\n"
                "- {hash}: Feature commit"
            ),
            'search "initial feature"': "No commits found.",
            'search "  "': "Invalid args: keyword cannot be empty",
            "search --author=ALICE": (
                "Found 2 commit(s):\n"
                "\n"
                "- {hash}: Initial commit\n"
                "- {hash}: Feature commit"
            ),
            "search missing": "No commits found.",
            "search --author=": "Invalid args: author cannot be empty",

            "switch main": "Switched to branch: main",
            'commit "Main commit"': "[main {hash}] Main commit",
            "LOG": (
                "commit {hash} (Alice, {time})\n"
                "Initial commit\n"
                "commit {hash} (Alice, {time})\n"
                "Feature commit\n"
                "commit {hash} (Alice, {time})\n"
                "Main commit"
            ),
            "log --sort-by=date": (
                "commit {hash} (Alice, {time})\n"
                "Initial commit\n"
                "commit {hash} (Alice, {time})\n"
                "Feature commit\n"
                "commit {hash} (Alice, {time})\n"
                "Main commit"
            ),
            "log --sort-by=name": "Invalid args: sort key must be date or author",
            "log extra": "Invalid args: log accepts only --sort-by=date|author",

            "merge feature": "[main {hash}] Merge branch 'feature'",

            "switch nothing": "Unknown branch: nothing",
            'COMMIT "unclosed': "Invalid args: unclosed quote",
            "nothing": "Unknown command: nothing",
            "quit": "",
        }

        output = run_repl(steps)

        assert_outputs(self, output, steps)
