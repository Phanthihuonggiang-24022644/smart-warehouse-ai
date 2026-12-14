import unittest

from agent import Agent
from core.environment import Config, Warehouse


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
class TestGetNeighbors(unittest.TestCase):
    def setUp(self):
        # Bản đồ chữ nhật ngang (3 hàng x 5 cột)
        self.wide_grid = [
            "S.#..",
            "..#P.",
            ".#..G",
        ]
        # Bản đồ chữ nhật dọc (5 hàng x 2 cột) để kiểm tra không nhầm rows và cols
        self.tall_grid = [
            "S.",
            ".#",
            "..",
            "#P",
            ".G",
        ]

    def test_top_left_corner(self):
        # Ô góc trên-trái (0, 0): sát biên trên và biên trái
        self.assertEqual(
            get_neighbors(self.wide_grid, (0, 0)),
            [("RIGHT", (0, 1)), ("DOWN", (1, 0))],
        )

    def test_bottom_right_corner(self):
        # Ô góc dưới-phải (2, 4) là G: sát biên dưới và biên phải
        self.assertEqual(
            get_neighbors(self.wide_grid, (2, 4)),
            [("UP", (1, 4)), ("LEFT", (2, 3))],
        )

    def test_top_edge_next_to_wall(self):
        # Ô (0, 1): sát biên trên, bên phải là tường '#', bên trái là 'S'
        self.assertEqual(
            get_neighbors(self.wide_grid, (0, 1)),
            [("DOWN", (1, 1)), ("LEFT", (0, 0))],
        )

    def test_inner_cell_adjacent_to_walls(self):
        # Ô (1, 1): cạnh tường bên phải (1, 2) và bên dưới (2, 1)
        self.assertEqual(
            get_neighbors(self.wide_grid, (1, 1)),
            [("UP", (0, 1)), ("LEFT", (1, 0))],
        )

    def test_pickup_cell_next_to_wall(self):
        # Ô (1, 3) là P: cạnh tường bên trái (1, 2), 3 hướng còn lại đi được
        self.assertEqual(
            get_neighbors(self.wide_grid, (1, 3)),
            [("UP", (0, 3)), ("RIGHT", (1, 4)), ("DOWN", (2, 3))],
        )

    def test_bottom_left_dead_end(self):
        # Ô (2, 0): sát biên dưới, biên trái và tường bên phải -> chỉ đi UP
        self.assertEqual(
            get_neighbors(self.wide_grid, (2, 0)),
            [("UP", (1, 0))],
        )

    def test_completely_blocked_cell(self):
        # Ô bị chặn hoàn toàn bởi biên và tường
        blocked_grid = [
            "S#P",
            "##G",
        ]
        self.assertEqual(get_neighbors(blocked_grid, (0, 0)), [])

    def test_tall_rectangular_grid(self):
        # Kiểm tra bản đồ 5x2 tại góc dưới-trái (4, 0) và ô (3, 1) là P
        self.assertEqual(
            get_neighbors(self.tall_grid, (4, 0)),
            [("RIGHT", (4, 1))],
        )
        self.assertEqual(
            get_neighbors(self.tall_grid, (3, 1)),
            [("UP", (2, 1)), ("DOWN", (4, 1))],
        )

    def test_accepts_list_and_returns_tuples(self):
        # Nhận list [r, c] nhưng vẫn trả về tọa độ dạng tuple (nr, nc)
        self.assertEqual(
            get_neighbors(self.wide_grid, [0, 1]),
            [("DOWN", (1, 1)), ("LEFT", (0, 0))],
        )


if __name__ == "__main__":
    unittest.main()