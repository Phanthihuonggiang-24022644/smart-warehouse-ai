# Import test for each method here
# Test for method calculate Manhattan
import unittest

from agent import manhattan


class ManhattanTests(unittest.TestCase):
    def test_same_position(self):
        self.assertEqual(manhattan((2, 3), (2, 3)), 0)

    def test_same_row(self):
        self.assertEqual(manhattan((2, 5), (2, 1)), 4)

    def test_same_column(self):
        self.assertEqual(manhattan((0, 3), (5, 3)), 5)

    def test_different_rows_and_columns(self):
        self.assertEqual(manhattan((4, 1), (1, 6)), 8)
        self.assertEqual(manhattan((1, 6), (4, 1)), 8)
