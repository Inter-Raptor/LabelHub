"""Printed word games and answer links."""

import unittest
from datetime import date, timedelta
from custom_components.clabel_ble.words import LINES, WORDS, crossword, search


class WordGames(unittest.TestCase):
    def test_dictionary(self):
        for text, clue in WORDS.items():
            self.assertEqual(len(text), 5)
            self.assertTrue(
                text.isascii() and text.isalpha() and text.isupper() and clue
            )

    def test_crosswords(self):
        for i in range(366):
            column, words = crossword(date(2027, 1, 1) + timedelta(days=i))
            self.assertEqual(len(set(words)), 4)
            self.assertEqual("".join(w[column] for w in words[:3]), words[-1][::2])

    def test_wordsearch(self):
        for i in range(366):
            day = date(2027, 1, 1) + timedelta(days=i)
            cells, words, paths = search(day)
            self.assertEqual(len(cells), 49)
            self.assertEqual(len(set(words)), 4)
            lines = ["".join(cells[p] for p in line) for line in LINES]
            for w, path in zip(words, paths):
                self.assertEqual(w, "".join(cells[p] for p in path))
                self.assertEqual(lines.count(w) + lines.count(w[::-1]), 1)
