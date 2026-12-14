import unittest

# Nhập từ điển hướng đi DELTAS (Issue 01) và hàm tìm đường astar của Tiến (Issue 02) từ agent.py
from agent import DELTAS, astar


class TestCrossAstarQuan(unittest.TestCase):
    def test_q1_detour_around_blocked_direct_path(self):
        """Ca Q1 — Tìm đường vòng trên bản đồ ["S#G", "..."] từ (0, 0) đến (0, 2).

        Mô tả bản đồ 2x3:
            Hàng 0:  S  #  G    -> (0,0) là S, (0,1) là tường '#', (0,2) là đích G
            Hàng 1:  .  .  .    -> hành lang trống bên dưới để đi vòng

        Tính tay trước:
        - Đi thẳng sang phải từ (0, 0) bị tường '#' ở (0, 1) chặn.
        - Đường vòng ngắn nhất gồm đúng 4 bước:
          1. DOWN  : (0, 0) -> (1, 0)
          2. RIGHT : (1, 0) -> (1, 1)
          3. RIGHT : (1, 1) -> (1, 2)
          4. UP    : (1, 2) -> (0, 2) (tới đích G)
        """
        grid = ["S#G", "..."]
        start = (0, 0)
        target = (0, 2)
        expected_actions = ["DOWN", "RIGHT", "RIGHT", "UP"]

        # Gọi hàm astar của Tiến để lấy chuỗi hành động
        actions = astar(grid, start, target)

        # 1. Xác nhận tìm được đường đi (không phải None) và đúng 4 bước như tính tay
        self.assertIsNotNone(actions, "Phải tìm được đường vòng thay vì trả về None.")
        self.assertEqual(
            len(actions),
            4,
            f"Đường vòng ngắn nhất phải dài 4 bước, thực tế nhận {len(actions)} bước: {actions}",
        )
        self.assertEqual(actions, expected_actions)

        # 2. Lần theo từng hành động từ start để kiểm tra robot không vượt biên hay đâm tường
        rows = len(grid)
        cols = len(grid[0])
        current_row, current_col = start

        for step_idx, action in enumerate(actions, start=1):
            # Kiểm tra tên hành động có nằm trong 4 hướng hợp lệ ("UP", "DOWN", "LEFT", "RIGHT")
            self.assertIn(action, DELTAS, f"Bước {step_idx}: hành động '{action}' không hợp lệ.")

            # Cập nhật tọa độ mới của robot sau bước di chuyển
            d_row, d_col = DELTAS[action]
            current_row += d_row
            current_col += d_col

            # Kiểm tra robot vẫn nằm trong phạm vi bản đồ
            self.assertTrue(
                0 <= current_row < rows and 0 <= current_col < cols,
                f"Bước {step_idx} ({action}): robot vượt biên tới ({current_row}, {current_col}).",
            )

            # Kiểm tra ô mới không phải tường '#'
            self.assertNotEqual(
                grid[current_row][current_col],
                "#",
                f"Bước {step_idx} ({action}): robot đâm vào tường '#' tại ({current_row}, {current_col}).",
            )

        # 3. Xác nhận sau 4 bước robot dừng đúng tại tọa độ đích (0, 2)
        self.assertEqual((current_row, current_col), target)

    def test_q2_blocked_target_returns_none(self):
        """Ca Q2 — Đích bị ngăn cách hoàn toàn trên bản đồ ["S#G", ".#."].

        Cột 1 toàn là tường '#' ở cả (0, 1) và (1, 1), cắt đôi bản đồ nên không có lối từ (0, 0) sang (0, 2).
        Kỳ vọng astar trả về None.
        """
        grid = ["S#G", ".#."]
        start = (0, 0)
        target = (0, 2)

        # Gọi hàm astar và kiểm tra kết quả trả về phải là None
        result = astar(grid, start, target)
        self.assertIsNone(result)

    def test_q3_same_start_and_target_returns_empty_list(self):
        """Ca Q3 — Điểm đầu trùng điểm đích (0, 0) trên bản đồ ["S#G", "..."].

        Robot đã đứng sẵn tại đích nên không cần bước di chuyển nào.
        Kỳ vọng astar trả về danh sách rỗng [].
        """
        grid = ["S#G", "..."]
        start = (0, 0)
        target = (0, 0)

        # Gọi hàm astar và kiểm tra kết quả trả về phải là list rỗng []
        result = astar(grid, start, target)
        self.assertEqual(result, [])


if __name__ == "__main__":
    # Cho phép chạy trực tiếp file kiểm thử này
    unittest.main()