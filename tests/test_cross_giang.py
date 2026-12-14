import unittest

from agent import get_neighbors


class TestCrossGiang(unittest.TestCase):
        # G1: Robot ở góc trên trái, bên phải có tường
    def test_g1_top_left_corner(self):
        grid = [
            "S#P",
            "..G"
        ]
        position = (0, 0)

        # Kết quả mong đợi
        expected = [("DOWN", (1, 0))]

        # Kết quả thực tế từ hàm của Quân
        actual = get_neighbors(grid, position)

        # In kết quả để lưu minh chứng
        print("\nG1 - Robot ở góc trên trái, bên phải có tường")
        print("Kết quả mong đợi:", expected)
        print("Kết quả thực tế:", actual)

        # So sánh kết quả thực tế với kết quả mong đợi
        self.assertEqual(actual, expected)
    
    def test_g2_surrounded_by_walls(self):
        grid = [".#.", "#S#", ".#."]
        position = (1, 1)
        expected = []

        actual = get_neighbors(grid, position)

        print("\nG2 - Robot bị tường chặn cả bốn hướng")
        print("Kết quả mong đợi:", expected)
        print("Kết quả thực tế:", actual)

        self.assertEqual(actual, expected)

    def test_g3_open_space(self):
        grid = ["...", ".S.", "..."]
        position = (1, 1)
        expected = [
            ("UP", (0, 1)),
            ("RIGHT", (1, 2)),
            ("DOWN", (2, 1)),
            ("LEFT", (1, 0)),
        ]

        actual = get_neighbors(grid, position)

        print("\nG3 - Robot ở giữa vùng trống")
        print("Kết quả mong đợi:", expected)
        print("Kết quả thực tế:", actual)

        self.assertCountEqual(actual, expected)

if __name__ == "__main__":
    unittest.main()