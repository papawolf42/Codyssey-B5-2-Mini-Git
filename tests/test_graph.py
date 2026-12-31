"""Tests for commit graph algorithms."""

import unittest
from types import SimpleNamespace
from mini_git.graph import find_ancestors, shortest_path, topological_sort


def _make_commits(parents_by_hash):
    """Return fake commits that only have parents."""
    commits = {}
    for commit_hash, parents in parents_by_hash.items():
        commits[commit_hash] = SimpleNamespace(parents=parents)

    return commits


class TestGraph(unittest.TestCase):
    def setUp(self):
        # a1에서 갈라진 d4와 b2를 e5가 병합한다.
        self.commits = _make_commits({
            "e5": ["d4", "b2"],
            "d4": ["a1"],
            "b2": ["a1"],
            "a1": [],
        })

    def test_topological_sort(self):
        # g7은 a1의 자식이지만, 또 다른 부모 e5까지 나온 뒤에 나와야 한다.
        self.commits["g7"] = SimpleNamespace(parents=["a1", "e5"])

        order = topological_sort(self.commits)

        self.assertEqual(len(order), 5)
        for commit_hash, commit in self.commits.items():
            for parent in commit.parents:
                self.assertLess(order.index(parent), order.index(commit_hash))

        cycle = _make_commits({"a1": ["b2"], "b2": ["a1"]})
        with self.assertRaisesRegex(ValueError, "Cycle detected"):
            topological_sort(cycle)

    def test_shortest_path(self):
        # d4와 b2 어느 쪽으로 가도 길이가 같으므로, 작은 b2를 골라야 한다.
        self.assertEqual(shortest_path(self.commits, "a1", "e5"), ["a1", "b2", "e5"])
        self.assertEqual(shortest_path(self.commits, "e5", "a1"), ["e5", "b2", "a1"])

    def test_find_ancestors(self):
        self.assertEqual(find_ancestors(self.commits, "e5"), ["d4", "b2", "a1"])
        self.assertEqual(find_ancestors(self.commits, "a1"), [])
