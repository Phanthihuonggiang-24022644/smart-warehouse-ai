import unittest

# Nhập hàm compute_action_value từ file agent.py để kiểm thử
from agent import compute_action_value


class TestComputeActionValue(unittest.TestCase):
    def test_hand_calculated_stochastic_outcomes(self):
        """Ca tính tay 1: 3 nhánh xác suất đều chưa kết thúc, gamma = 0.9 -> 7.04."""
        # Giả lập kết quả từ Issue 04: (xác suất, trạng thái kế, reward tức thời, đã kết thúc chưa)
        outcomes = [
            (0.8, (1, 2, False), -0.5, False),  # 80% đi đúng hướng: 0.8 * (-0.5 + 0.9 * 10.0) = 6.80
            (0.1, (0, 1, False), -2.0, False),  # 10% trượt trái:    0.1 * (-2.0 + 0.9 *  4.0) = 0.16
            (0.1, (2, 1, False), -1.0, False),  # 10% trượt phải:    0.1 * (-1.0 + 0.9 *  2.0) = 0.08
        ]
        # Bảng giá trị V(s') giả định của các trạng thái kế tiếp
        values = {
            (1, 2, False): 10.0,
            (0, 1, False): 4.0,
            (2, 1, False): 2.0,
        }
        # Gọi hàm tính Q(s, a) với hệ số chiết khấu gamma = 0.9
        result = compute_action_value(outcomes, values, gamma=0.9)
        # Đối chiếu kết quả hàm với đáp án tính tay (6.80 + 0.16 + 0.08 = 7.04), sai số 6 chữ số thập phân
        self.assertAlmostEqual(result, 7.04, places=6)

    def test_hand_calculated_delivery_sets_future_value_to_zero(self):
        """Ca tính tay 2: nhánh giao hàng (is_terminal=True) có giá trị tương lai = 0 -> 87.8."""
        # Trạng thái kết thúc sau khi giao hàng thành công tại ô (0, 2)
        terminal_state = (0, 2, True)
        outcomes = [
            (0.8, terminal_state, 100.0, True),  # 80% giao hàng xong: 0.8 * (100.0 + 0.9 * 0.0) = 80.0
            (0.1, (0, 1, True), -2.0, False),    # 10% trượt đụng tường: 0.1 * (-2.0 + 0.9 * 50.0) = 4.3
            (0.1, (1, 1, True), -1.0, False),    # 10% trượt xuống dưới: 0.1 * (-1.0 + 0.9 * 40.0) = 3.5
        ]
        # Cố tình gán values[terminal_state] = 999.0 để chứng minh hàm không cộng giá trị tương lai khi is_terminal=True
        values = {
            terminal_state: 999.0,
            (0, 1, True): 50.0,
            (1, 1, True): 40.0,
        }
        # Tính Q(s, a) với gamma = 0.9
        result = compute_action_value(outcomes, values, gamma=0.9)
        # Tổng tính tay = 80.0 + 4.3 + 3.5 = 87.8
        self.assertAlmostEqual(result, 87.8, places=6)

    def test_future_value_outweighs_higher_immediate_reward(self):
        """Hành động thưởng ngay cao (+5) nhưng vào ô bất lợi (V=-10) vẫn kém hơn hành động dẫn tới ô tốt (V=20)."""
        values = {
            (0, 1, False): -10.0,  # Trạng thái bất lợi (ví dụ ngõ cụt hoặc xa đích)
            (1, 0, False): 20.0,   # Trạng thái thuận lợi (gần đích)
        }
        # Hành động 1: thưởng ngay +5.0 nhưng rơi vào ô bất lợi (-10.0) -> Q = 5.0 + 0.9*(-10.0) = -4.0
        high_immediate_bad_future = [(1.0, (0, 1, False), 5.0, False)]
        # Hành động 2: thưởng ngay -1.0 nhưng tới ô thuận lợi (+20.0) -> Q = -1.0 + 0.9*(20.0) = 17.0
        low_immediate_good_future = [(1.0, (1, 0, False), -1.0, False)]

        q_bad = compute_action_value(high_immediate_bad_future, values, gamma=0.9)
        q_good = compute_action_value(low_immediate_good_future, values, gamma=0.9)

        # Xác nhận giá trị kỳ vọng của hành động nhìn xa (q_good) cao hơn hành động tham lam trước mắt (q_bad)
        self.assertAlmostEqual(q_bad, -4.0, places=6)
        self.assertAlmostEqual(q_good, 17.0, places=6)
        self.assertGreater(q_good, q_bad)

    def test_gamma_zero_uses_only_immediate_reward(self):
        """Khi gamma = 0 (không quan tâm tương lai), Q(s, a) chỉ bằng trung bình reward tức thời."""
        outcomes = [
            (0.8, (1, 2, False), -0.5, False),
            (0.1, (0, 1, False), -2.0, False),
            (0.1, (2, 1, False), -1.0, False),
        ]
        values = {
            (1, 2, False): 100.0,
            (0, 1, False): 50.0,
            (2, 1, False): 20.0,
        }
        # Với gamma = 0: 0.8*(-0.5) + 0.1*(-2.0) + 0.1*(-1.0) = -0.4 - 0.2 - 0.1 = -0.7
        result = compute_action_value(outcomes, values, gamma=0.0)
        self.assertAlmostEqual(result, -0.7, places=6)

    def test_terminal_state_self_loop_is_zero(self):
        """Tại chính terminal_state, mọi hành động đều giữ nguyên trạng thái với reward = 0 -> Q = 0."""
        terminal_state = (2, 2, True)
        outcomes = [(1.0, terminal_state, 0.0, True)]
        values = {terminal_state: 0.0}
        result = compute_action_value(outcomes, values, gamma=0.9)
        self.assertAlmostEqual(result, 0.0, places=6)


if __name__ == "__main__":
    # Cho phép chạy trực tiếp file này bằng lệnh: python tests/test_action_value.py
    unittest.main()
