"""Tests for core MiniGit behavior."""

import unittest
from mini_git.git import MiniGit


class TestGitBasic(unittest.TestCase):
    def test_init_creates_main_branch(self):
        git = MiniGit()

        git.init("Alice")

        self.assertEqual(git.branch, "main")
        self.assertEqual(git.branches, {"main": None})

        git.switch("main")
        with self.assertRaisesRegex(ValueError, "before first commit"):
            git.create_branch("feature")

        git.commit("first")

        self.assertEqual(git.branches, {"main": git.head})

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

    def test_log_puts_parents_before_children(self):
        git = MiniGit()

        git.init("Alice")
        git.commit("first")
        git.commit("second")
        git.commit("third")

        # 명령으로는 늘 부모가 먼저 저장되므로, 저장 순서를 일부러 뒤집는다.
        git.commits = dict(reversed(git.commits.items()))

        messages = git.log().splitlines()[1::2]

        self.assertEqual(messages, ["first", "second", "third"])

    def test_path_between_commits(self):
        git = MiniGit()

        git.init("Alice")
        git.commit("first")
        first = git.head

        git.create_branch("feature")
        git.commit("payment")
        payment = git.head

        git.switch("feature")
        git.commit("login")
        login = git.head

        self.assertEqual(
            git.path(first, payment),
            f"Path: {first[:6]} -> {payment[:6]}",
        )
        self.assertEqual(
            git.path(login, payment),
            f"Path: {login[:6]} -> {first[:6]} -> {payment[:6]}",
        )

        with self.assertRaisesRegex(ValueError, "Unknown commit: zzz"):
            git.path(first, "zzz")

    def test_ancestors_of_commit(self):
        git = MiniGit()

        git.init("Alice")
        git.commit("first")
        first = git.head

        git.create_branch("feature")
        git.commit("payment")

        git.switch("feature")
        git.commit("login")
        login = git.head

        git.commit("fix")
        fix = git.head

        self.assertEqual(
            git.ancestors(fix),
            f"- {login[:6]}: login\n- {first[:6]}: first",
        )
        self.assertEqual(git.ancestors(first), "No ancestors")

        with self.assertRaisesRegex(ValueError, "Unknown commit: zzz"):
            git.ancestors("zzz")

    def test_invalid_inputs(self):
        git = MiniGit()

        with self.assertRaisesRegex(ValueError, "Repository not initialized"):
            git.commit("first")

        with self.assertRaisesRegex(ValueError, "user name cannot be empty"):
            git.init("   ")

        git.init("Alice")

        with self.assertRaisesRegex(ValueError, "commit message cannot be empty"):
            git.commit("   ")
