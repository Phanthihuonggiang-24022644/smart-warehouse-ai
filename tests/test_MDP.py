import unittest

from agent import Agent, build_mdp_model, compute_action_value
from core.environment import Config, Warehouse


class TestBuildMdpModel(unittest.TestCase):
    def setUp(self):
        self.grid = ["S....", ".#..P", "....G"]
        self.pickup = (1, 4)
        self.goal = (2, 4)
        self.rewards = {
            "step": -0.10,
            "collision": -0.50,
            "pickup": 2.0,
            "delivery": 10.0,
            "shaping_weight": 0.15,
        }

    def build_model(self, slip_probability):
        return build_mdp_model(
            self.grid, self.pickup, self.goal, slip_probability, self.rewards
        )

    def assert_outcomes(self, actual, expected):
        remaining = list(actual)
        self.assertEqual(len(remaining), len(expected))

        for probability, state, reward, is_terminal in expected:
            for index, (actual_p, actual_state, actual_reward, actual_terminal) in enumerate(
                remaining
            ):
                if (
                    actual_state == state
                    and actual_terminal is is_terminal
                    and abs(actual_reward - reward) < 1e-9
                    and abs(actual_p - probability) < 1e-9
                ):
                    remaining.pop(index)
                    break
            else:
                self.fail(
                    f"Thiếu kết quả {(probability, state, reward, is_terminal)} "
                    f"trong {actual}"
                )

    # Slip bằng 0 chỉ tạo nhánh đi theo lệnh đã chọn.
    def test_no_slip(self):
        _, transitions = self.build_model(0.0)
        self.assert_outcomes(
            transitions[((1, 2, False), "RIGHT")],
            [(1.0, (1, 3, False), 0.05, False)],
        )

    # Slip 0.2 chia thành 80% đi thẳng và 10% cho mỗi hướng vuông góc.
    def test_slip_distribution(self):
        _, transitions = self.build_model(0.2)
        self.assert_outcomes(
            transitions[((1, 2, False), "RIGHT")],
            [
                (0.8, (1, 3, False), 0.05, False),
                (0.1, (0, 2, False), -0.25, False),
                (0.1, (2, 2, False), -0.25, False),
            ],
        )

    # Trượt vào tường thì giữ nguyên vị trí và nhận điểm phạt.
    def test_slip_into_wall(self):
        _, transitions = self.build_model(0.2)
        self.assert_outcomes(
            transitions[((1, 2, False), "UP")],
            [
                (0.8, (0, 2, False), -0.25, False),
                (0.1, (1, 2, False), -0.60, False),
                (0.1, (1, 3, False), 0.05, False),
            ],
        )

    # Hai nhánh bị chặn cho cùng kết quả thì cộng xác suất.
    def test_merge_identical_collision_outcomes(self):
        _, transitions = self.build_model(0.2)
        self.assert_outcomes(
            transitions[((0, 1, False), "RIGHT")],
            [
                (0.8, (0, 2, False), 0.05, False),
                (0.2, (0, 1, False), -0.60, False),
            ],
        )

    # Đi vào P khi chưa có hàng thì lấy hàng và bỏ điểm khoảng cách.
    def test_pickup(self):
        _, transitions = self.build_model(0.0)
        self.assert_outcomes(
            transitions[((1, 3, False), "RIGHT")],
            [(1.0, (1, 4, True), 1.90, False)],
        )

    # Đi vào G khi đang mang hàng thì giao hàng và kết thúc.
    def test_delivery(self):
        _, transitions = self.build_model(0.0)
        self.assert_outcomes(
            transitions[((2, 3, True), "RIGHT")],
            [(1.0, (2, 4, True), 10.05, True)],
        )

    # Tới G khi chưa có hàng thì lượt vẫn tiếp tục.
    def test_goal_without_package(self):
        _, transitions = self.build_model(0.0)
        self.assert_outcomes(
            transitions[((2, 3, False), "RIGHT")],
            [(1.0, (2, 4, False), 0.05, False)],
        )

    # Sau khi đã giao hàng, mọi lệnh giữ nguyên trạng thái và cộng 0 điểm.
    def test_terminal_state(self):
        _, transitions = self.build_model(0.2)
        terminal_state = (2, 4, True)

        for action in ("UP", "RIGHT", "DOWN", "LEFT"):
            with self.subTest(action=action):
                self.assertEqual(
                    transitions[(terminal_state, action)],
                    [(1.0, terminal_state, 0.0, True)],
                )

    # Slip bằng 1 thì chỉ còn hai hướng vuông góc.
    def test_full_slip(self):
        _, transitions = self.build_model(1.0)
        self.assert_outcomes(
            transitions[((1, 2, False), "RIGHT")],
            [
                (0.5, (0, 2, False), -0.25, False),
                (0.5, (2, 2, False), -0.25, False),
            ],
        )

    # Bảng có đủ trạng thái, đủ bốn lệnh và tổng xác suất bằng 1.
    def test_table_is_complete(self):
        states, transitions = self.build_model(0.2)
        expected_states = {
            (row, col, carrying)
            for row, line in enumerate(self.grid)
            for col, cell in enumerate(line)
            if cell != "#"
            for carrying in (False, True)
        }

        self.assertCountEqual(states, expected_states)
        self.assertEqual(
            set(transitions),
            {
                (state, action)
                for state in expected_states
                for action in ("UP", "RIGHT", "DOWN", "LEFT")
            },
        )

        for key, outcomes in transitions.items():
            with self.subTest(key=key):
                self.assertAlmostEqual(sum(item[0] for item in outcomes), 1.0)
                for probability, next_state, _, _ in outcomes:
                    self.assertGreater(probability, 0.0)
                    self.assertIn(next_state, expected_states)

    # Đi ra ngoài biên thì đứng yên và nhận điểm phạt va chạm.
    def test_move_outside_grid(self):
        _, transitions = self.build_model(0.0)
        self.assert_outcomes(
            transitions[((0, 0, False), "UP")],
            [(1.0, (0, 0, False), -0.60, False)],
        )

    # Lệnh hướng vào tường vẫn có thể đưa robot sang ô khác do trượt.
    def test_wall_command_can_slip_to_open_cells(self):
        _, transitions = self.build_model(0.2)
        self.assert_outcomes(
            transitions[((0, 1, False), "DOWN")],
            [
                (0.8, (0, 1, False), -0.60, False),
                (0.1, (0, 2, False), 0.05, False),
                (0.1, (0, 0, False), -0.25, False),
            ],
        )

    # Khi chọn LEFT, UP và DOWN là hai hướng trượt.
    def test_left_slip_wraps_to_up(self):
        _, transitions = self.build_model(0.2)
        self.assert_outcomes(
            transitions[((1, 3, False), "LEFT")],
            [
                (0.8, (1, 2, False), -0.25, False),
                (0.1, (2, 3, False), -0.25, False),
                (0.1, (0, 3, False), -0.25, False),
            ],
        )

    # Khi chọn DOWN, RIGHT và LEFT là hai hướng trượt.
    def test_down_slips_horizontally(self):
        _, transitions = self.build_model(0.2)
        self.assert_outcomes(
            transitions[((1, 2, False), "DOWN")],
            [
                (0.8, (2, 2, False), -0.25, False),
                (0.1, (1, 3, False), 0.05, False),
                (0.1, (1, 2, False), -0.60, False),
            ],
        )

    # Trượt tới P vẫn lấy hàng, dù lệnh ban đầu hướng sang phải.
    def test_slip_into_pickup(self):
        _, transitions = self.build_model(0.2)
        self.assert_outcomes(
            transitions[((0, 4, False), "RIGHT")],
            [
                (0.9, (0, 4, False), -0.60, False),
                (0.1, (1, 4, True), 1.90, False),
            ],
        )

    # Trượt tới G khi có hàng vẫn nhận điểm giao và kết thúc.
    def test_slip_into_goal(self):
        _, transitions = self.build_model(0.2)
        self.assert_outcomes(
            transitions[((1, 4, True), "RIGHT")],
            [
                (0.8, (1, 4, True), -0.60, False),
                (0.1, (0, 4, True), -0.25, False),
                (0.1, (2, 4, True), 10.05, True),
            ],
        )

    # Quay lại P khi đã mang hàng thì không nhận lại điểm lấy hàng.
    def test_revisit_pickup_with_package(self):
        _, transitions = self.build_model(0.0)
        self.assert_outcomes(
            transitions[((1, 3, True), "RIGHT")],
            [(1.0, (1, 4, True), 0.05, False)],
        )

    # Rời P sau khi lấy hàng thì trạng thái mang hàng vẫn là True.
    def test_keep_package_after_leaving_pickup(self):
        _, transitions = self.build_model(0.0)
        self.assert_outcomes(
            transitions[((1, 4, True), "UP")],
            [(1.0, (0, 4, True), -0.25, False)],
        )

    # Reward dùng các mức điểm truyền vào, kể cả bước đi xa đích.
    def test_custom_rewards(self):
        self.rewards = {
            "step": -1.0,
            "collision": -2.0,
            "pickup": 5.0,
            "delivery": 20.0,
            "shaping_weight": 0.5,
        }
        _, transitions = self.build_model(0.0)
        cases = [
            ((1, 2, False), "RIGHT", (1, 3, False), -0.5, False),
            ((1, 2, False), "UP", (0, 2, False), -1.5, False),
            ((1, 2, False), "LEFT", (1, 2, False), -3.0, False),
            ((1, 3, False), "RIGHT", (1, 4, True), 4.0, False),
            ((2, 3, True), "RIGHT", (2, 4, True), 19.5, True),
        ]

        for state, action, next_state, reward, is_terminal in cases:
            with self.subTest(state=state, action=action):
                self.assert_outcomes(
                    transitions[(state, action)],
                    [(1.0, next_state, reward, is_terminal)],
                )

    # Nếu ô bị chặn ở mọi hướng thì ba nhánh gộp thành xác suất 1.
    def test_isolated_cell(self):
        self.grid = ["S#...", "##..P", "....G"]
        _, transitions = self.build_model(0.2)

        for action in ("UP", "RIGHT", "DOWN", "LEFT"):
            with self.subTest(action=action):
                self.assert_outcomes(
                    transitions[((0, 0, False), action)],
                    [(1.0, (0, 0, False), -0.60, False)],
                )

    # Tọa độ P, G dạng list từ obs vẫn được nhận diện trên lưới một hàng.
    def test_list_coordinates_on_single_row_grid(self):
        self.grid = ["SPG"]
        self.pickup = [0, 1]
        self.goal = [0, 2]
        _, transitions = self.build_model(0.0)

        self.assert_outcomes(
            transitions[((0, 0, False), "RIGHT")],
            [(1.0, (0, 1, True), 1.90, False)],
        )
        self.assert_outcomes(
            transitions[((0, 1, True), "RIGHT")],
            [(1.0, (0, 2, True), 10.05, True)],
        )

    # Slip 0.4 cho xác suất 60% đi thẳng và 20% cho mỗi hướng lệch.
    def test_slip_distribution_at_point_four(self):
        _, transitions = self.build_model(0.4)
        self.assert_outcomes(
            transitions[((1, 2, False), "RIGHT")],
            [
                (0.6, (1, 3, False), 0.05, False),
                (0.2, (0, 2, False), -0.25, False),
                (0.2, (2, 2, False), -0.25, False),
            ],
        )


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


class FiniteHorizonTests(unittest.TestCase):
    def test_same_position_and_cargo_can_require_different_actions(self):
        env = Warehouse(
            grid=["..#G", "S.#.", "P..."],
            config=Config(max_steps=20, slip_probability=0.2),
        )
        agent = Agent()
        initial_obs = env.reset()
        agent.reset(initial_obs)

        # With cargo, reaching the goal requires going around the wall.
        # A short deadline favors an action that reduces immediate collision risk.
        obs = dict(initial_obs, position=[1, 1], carrying=True)
        self.assertEqual(agent.act(dict(obs, steps_remaining=2)), "LEFT")
        self.assertEqual(agent.act(dict(obs, steps_remaining=20)), "DOWN")


if __name__ == "__main__":
    unittest.main()
