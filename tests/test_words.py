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

    def test_large(self):
        from custom_components.clabel_ble.words import cross9, LINES9

        for i in range(366):
            day = date(2027, 1, 1) + timedelta(days=i)
            words = cross9(day)
            self.assertEqual(len(set(words)), 7)
            a, b, c, d, e, lft, right = words
            self.assertEqual(a[2] + b[2] + c[0], lft[::2])
            self.assertEqual(c[4] + d[2] + e[2], right[::2])
            cells, words, paths = search(day, 9)
            self.assertEqual(len(cells), 81)
            self.assertEqual(len(set(words)), 6)
            lines = ["".join(cells[p] for p in line) for line in LINES9]
            for w, path in zip(words, paths):
                self.assertEqual(w, "".join(cells[p] for p in path))
                self.assertEqual(lines.count(w) + lines.count(w[::-1]), 1)
