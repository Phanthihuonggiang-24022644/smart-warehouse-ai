import unittest

from agent import build_mdp_model


class TestCrossTienMdpModel(unittest.TestCase):
    GRID = [
        "......",
        ".P....",
        "...S..",
        ".G....",
        "......",
    ]
    PICKUP = (1, 1)
    GOAL = (3, 1)
    REWARDS = {
        "step": -0.10,
        "collision": -0.50,
        "pickup": 2.00,
        "delivery": 10.00,
        "shaping_weight": 0.15,
    }

    def assert_outcomes(self, actual, expected):
        self.assertCountEqual(
            [outcome[1] for outcome in actual],
            [outcome[1] for outcome in expected],
        )
        actual_by_state = {outcome[1]: outcome for outcome in actual}
        for probability, state, reward, terminal in expected:
            with self.subTest(next_state=state):
                actual_probability, _, actual_reward, actual_terminal = actual_by_state[
                    state
                ]
                self.assertAlmostEqual(actual_probability, probability, places=9)
                self.assertAlmostEqual(actual_reward, reward, places=9)
                self.assertIs(actual_terminal, terminal)

    def test_slip_distribution_in_open_space(self):
        # Với lệnh UP, ô đi thẳng và ô bên trái gần P hơn một bước.
        # Ô bên phải xa P hơn một bước. Bỏ qua nhánh có xác suất 0.
        cases = (
            (0.0, [(1.00, (1, 3, False), 0.05, False)]),
            (
                0.2,
                [
                    (0.80, (1, 3, False), 0.05, False),
                    (0.10, (2, 2, False), 0.05, False),
                    (0.10, (2, 4, False), -0.25, False),
                ],
            ),
            (
                0.4,
                [
                    (0.60, (1, 3, False), 0.05, False),
                    (0.20, (2, 2, False), 0.05, False),
                    (0.20, (2, 4, False), -0.25, False),
                ],
            ),
            (
                1.0,
                [
                    (0.50, (2, 2, False), 0.05, False),
                    (0.50, (2, 4, False), -0.25, False),
                ],
            ),
        )
        for slip, expected in cases:
            with self.subTest(slip=slip):
                _, transitions = build_mdp_model(
                    self.GRID, self.PICKUP, self.GOAL, slip, self.REWARDS
                )
                self.assert_outcomes(transitions[((2, 3, False), "UP")], expected)

    def test_merges_both_blocked_slip_outcomes(self):
        grid = list(self.GRID)
        grid[2] = "..#S#."
        _, transitions = build_mdp_model(grid, self.PICKUP, self.GOAL, 0.2, self.REWARDS)

        self.assert_outcomes(
            transitions[((2, 3, False), "UP")],
            [
                (0.80, (1, 3, False), 0.05, False),
                (0.20, (2, 3, False), -0.60, False),
            ],
        )

    def test_first_pickup(self):
        _, transitions = build_mdp_model(
            self.GRID, self.PICKUP, self.GOAL, 0.0, self.REWARDS
        )

        self.assert_outcomes(
            transitions[((1, 2, False), "LEFT")],
            [(1.0, (1, 1, True), 1.90, False)],
        )

    def test_goal_with_package(self):
        _, transitions = build_mdp_model(
            self.GRID, self.PICKUP, self.GOAL, 0.0, self.REWARDS
        )

        self.assert_outcomes(
            transitions[((3, 2, True), "LEFT")],
            [(1.0, (3, 1, True), 10.05, True)],
        )

    def test_goal_without_package_moving_toward_pickup(self):
        _, transitions = build_mdp_model(
            self.GRID, self.PICKUP, self.GOAL, 0.0, self.REWARDS
        )

        self.assert_outcomes(
            transitions[((3, 2, False), "LEFT")],
            [(1.0, (3, 1, False), 0.05, False)],
        )

    def test_goal_without_package_moving_away_from_pickup(self):
        _, transitions = build_mdp_model(
            self.GRID, self.PICKUP, self.GOAL, 0.0, self.REWARDS
        )

        self.assert_outcomes(
            transitions[((2, 1, False), "DOWN")],
            [(1.0, (3, 1, False), -0.25, False)],
        )
