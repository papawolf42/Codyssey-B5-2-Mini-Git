"""Tests for _TruncIndex prefix lookup."""

import unittest
from mini_git.hash import _TruncIndex


class TestHash(unittest.TestCase):
    def test_resolve(self):
        index = _TruncIndex()
        index.add("gist")
        index.add("list")
        index.add("dist")
        index.add("disk")

        result = index.resolve("dist")
        self.assertEqual(result, "dist")

        result = index.resolve("GI")
        self.assertEqual(result, "gist")

        result = index.resolve("li")
        self.assertEqual(result, "list")

        result = index.resolve("disk")
        self.assertEqual(result, "disk")

    def test_errors(self):
        index = _TruncIndex()
        index.add("gist")
        index.add("list")
        index.add("dist")
        index.add("disk")

        with self.assertRaisesRegex(ValueError, "Unknown commit: nothing"):
            index.resolve("nothing")

        with self.assertRaisesRegex(ValueError, "Unknown commit: disz"):
            index.resolve("disz")

        with self.assertRaisesRegex(ValueError, "Unknown commit: gift"):
            index.resolve("gift")

        with self.assertRaisesRegex(ValueError, "Ambiguous commit: dis"):
            index.resolve("dis")
