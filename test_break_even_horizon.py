"""Boundary tests for buying a replacement inside the comparison window."""

import unittest

from costperdecade import break_even_year, purchases_over


class BreakEvenHorizonTest(unittest.TestCase):
    def test_replacement_at_year_twelve(self):
        # The seventh cheap item brings spending to 280, tying the durable item.
        for horizon, purchases, expected in [(12, 6, None), (12.5, 7, 12), (13, 7, 12)]:
            with self.subTest(horizon=horizon):
                self.assertEqual(purchases_over(horizon, 2), purchases)
                self.assertEqual(break_even_year(280, 20, 40, 2, horizon), expected)
