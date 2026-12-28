"""Tests for command routing and token count validation."""

import unittest
from mini_git.commands import run_command
from mini_git.git import MiniGit


class TestCommands(unittest.TestCase):
    def setUp(self):
        self.git = MiniGit()

    def test_empty_tokens_returns_none(self):
        result = run_command(self.git, [])

        self.assertIsNone(result)

    def test_init_and_commit_flow(self):
        result = run_command(self.git, ["InIt", "Alice"])

        self.assertEqual(
            result,
            (
                "Initialized repository.\n"
                "Current branch: main\n"
                "Current user: Alice"
            ),
        )

        result = run_command(self.git, ["commit", "Initial commit"])

        self.assertEqual(result, f"[main {self.git.head[:6]}] Initial commit")

    def test_invalid_command_and_token_count(self):
        with self.assertRaisesRegex(ValueError, "Unknown command: nothing"):
            run_command(self.git, ["nothing"])

        with self.assertRaisesRegex(ValueError, "Invalid args: 'init' expects 2, got 1"):
            run_command(self.git, ["init"])

        with self.assertRaisesRegex(ValueError, "Invalid args: 'init' expects 2, got 3"):
            run_command(self.git, ["init", "Alice", "Bob"])
