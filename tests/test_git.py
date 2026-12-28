"""Tests for core MiniGit behavior."""

import unittest
from mini_git.git import MiniGit


class TestGitBasic(unittest.TestCase):
    def test_init_and_commit(self):
        git = MiniGit()

        git.init("Alice")
        git.commit("same")
        first = git.head

        git.commit("same")
        second = git.head

        self.assertEqual(git.commits[first].parents, [])
        self.assertEqual(git.commits[second].parents, [first])
        self.assertNotEqual(first, second)

        git.init("Bob")
        self.assertIn(first, git.commits)

    def test_invalid_inputs(self):
        git = MiniGit()

        with self.assertRaisesRegex(ValueError, "Repository not initialized"):
            git.commit("first")

        with self.assertRaisesRegex(ValueError, "user name cannot be empty"):
            git.init("   ")

        git.init("Alice")

        with self.assertRaisesRegex(ValueError, "commit message cannot be empty"):
            git.commit("   ")
