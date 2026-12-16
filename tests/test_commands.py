"""tokenize 동작 테스트"""

import unittest
from mini_git.commands import tokenize

class TestCommands(unittest.TestCase):
    def test_command(self):

        self.assertEqual(
            tokenize('INIT gunkim'), 
            ['INIT', 'gunkim']
            )
        
        self.assertEqual(
            tokenize('COMMIT "Initial commit"'), 
            ['COMMIT', 'Initial commit']
            )

        self.assertEqual(
            tokenize('SEARCH --author="Gunwoo Kim"'),
            ['SEARCH', '--author=Gunwoo Kim']
            )

        with self.assertRaises(ValueError):
            tokenize('COMMIT "abc')

        self.assertEqual(
            tokenize("    LOG    --sort-by=date   "),
            ['LOG', '--sort-by=date']
        )

        self.assertEqual(
            tokenize(""),
            []
        )
