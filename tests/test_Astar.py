# Import test for each method here
# Test for method calculate Manhattan
import unittest

from agent import manhattan


class ManhattanTests(unittest.TestCase):
    def test_same_position(self):
        self.assertEqual(manhattan((2, 3), (2, 3)), 0)

    def test_origin(self):
        self.assertEqual(manhattan((0, 0), (0, 0)), 0)
        self.assertEqual(manhattan((0, 0), (3, 4)), 7)

    def test_same_row(self):
        self.assertEqual(manhattan((2, 5), (2, 1)), 4)

    def test_same_column(self):
        self.assertEqual(manhattan((0, 3), (5, 3)), 5)

    def test_adjacent_cells(self):
        # Ô kề theo 4 hướng luôn cách đúng 1 bước
        center = (3, 3)
        for neighbor in [(2, 3), (4, 3), (3, 2), (3, 4)]:
            self.assertEqual(manhattan(center, neighbor), 1)

    def test_diagonal_is_two(self):
        # Không đi chéo được nên ô chéo cách 2 bước
        self.assertEqual(manhattan((3, 3), (4, 4)), 2)
        self.assertEqual(manhattan((3, 3), (2, 2)), 2)

    def test_different_rows_and_columns(self):
        self.assertEqual(manhattan((4, 1), (1, 6)), 8)
        self.assertEqual(manhattan((1, 6), (4, 1)), 8)

    def test_symmetric(self):
        pairs = [((0, 0), (5, 7)), ((9, 2), (3, 8)), ((1, 1), (1, 10))]
        for a, b in pairs:
            self.assertEqual(manhattan(a, b), manhattan(b, a))

    def test_non_negative(self):
        pairs = [((0, 0), (5, 7)), ((9, 2), (3, 8)), ((6, 6), (0, 0))]
        for a, b in pairs:
            self.assertGreaterEqual(manhattan(a, b), 0)

    def test_triangle_inequality(self):
        a, b, c = (0, 0), (4, 2), (7, 9)
        self.assertLessEqual(manhattan(a, c), manhattan(a, b) + manhattan(b, c))

    def test_accepts_lists(self):
        # obs["position"] có thể là list, hàm vẫn phải tính đúng
        self.assertEqual(manhattan([1, 2], [4, 6]), 7)
        self.assertEqual(manhattan([1, 2], (4, 6)), 7)

    def test_returns_int(self):
        self.assertIsInstance(manhattan((1, 2), (3, 4)), int)


if __name__ == "__main__":
    unittest.main()
