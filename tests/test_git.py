"""Tests for core MiniGit behavior."""

import unittest
from datetime import datetime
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

    def test_log_sorts_by_date_and_author(self):
        git = MiniGit()

        git.init("alice")
        git.commit("first")

        git.init("Bob")
        git.commit("second")

        git.init("alice")
        git.commit("third")

        # 만든 순서와 날짜순이 달라지도록 시각을 직접 정한다.
        first, second, third = git.commits.values()
        first.timestamp = datetime(2026, 1, 2)
        second.timestamp = datetime(2026, 1, 3)
        third.timestamp = datetime(2026, 1, 1)

        by_date = git.log("date").splitlines()[1::2]
        by_author = git.log("author").splitlines()[1::2]

        self.assertEqual(by_date, ["third", "first", "second"])
        self.assertEqual(by_author, ["second", "first", "third"])

        with self.assertRaisesRegex(ValueError, "Invalid args"):
            git.log("name")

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

        # 명령으로는 끊어진 커밋을 만들 수 없으므로, 부모를 직접 지운다.
        git.commits[login].parents = []
        self.assertEqual(git.path(login, payment), "No path")

    def test_merge_two_branches(self):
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

        git.switch("main")
        git.merge("feature")
        merged = git.head

        self.assertEqual(git.commits[merged].parents, [payment, login])
        self.assertEqual(git.branches, {"main": merged, "feature": login})

        # 길이가 같은 두 길 중 hash가 작은 쪽을 골라야 한다.
        smaller = min(payment, login)
        self.assertEqual(
            git.path(first, merged),
            f"Path: {first[:6]} -> {smaller[:6]} -> {merged[:6]}",
        )

        self.assertEqual(git.merge("feature"), "Already up to date.")
        self.assertEqual(git.head, merged)

        with self.assertRaisesRegex(ValueError, "into itself"):
            git.merge("main")

        with self.assertRaisesRegex(ValueError, "Unknown branch: nope"):
            git.merge("nope")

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
