import unittest
from copy import deepcopy
from unittest.mock import call, patch

from agent import Agent, astar, get_neighbors, manhattan


class TestAgentIntegration(unittest.TestCase):
    def setUp(self):
        self.obs = {
            "grid": ["S.P", "...", "..G"],
            "position": [0, 0],
            "pickup": [0, 2],
            "goal": [2, 2],
            "carrying": False,
        }
        self.agent = Agent()
        self.agent.reset(self.obs)

        # Giả lập hai hàm của Issue #1 và #2 trong từng test.
        planner = patch("agent.astar")
        self.astar = planner.start()
        self.addCleanup(planner.stop)

        neighbors = patch("agent.get_neighbors")
        self.get_neighbors = neighbors.start()
        self.addCleanup(neighbors.stop)

    # Kiểm tra Agent mới chưa lưu bản đồ và tọa độ P, G.
    def test_initial_state(self):
        agent = Agent()
        self.assertIsNone(agent.grid)
        self.assertIsNone(agent.pickup)
        self.assertIsNone(agent.goal)

    # Kiểm tra reset lưu bản đồ và chuyển tọa độ P, G thành tuple.
    def test_reset_loads_map(self):
        self.assertEqual(self.agent.grid, self.obs["grid"])
        self.assertEqual(self.agent.pickup, (0, 2))
        self.assertEqual(self.agent.goal, (2, 2))

    # Kiểm tra reset lần hai cập nhật bản đồ và hai đích cho lượt chơi mới.
    def test_reset_new_episode(self):
        obs = dict(
            self.obs,
            grid=["GP.S"],
            position=[0, 3],
            pickup=[0, 1],
            goal=[0, 0],
        )

        self.agent.reset(obs)
        self.astar.return_value = ["LEFT", "LEFT"]

        self.assertEqual(self.agent.act(obs), "LEFT")
        self.astar.assert_called_once_with(obs["grid"], (0, 3), (0, 1))
        self.assertEqual(self.agent.goal, (0, 0))

    # Kiểm tra Agent chọn P khi robot chưa mang hàng.
    def test_target_pickup(self):
        self.astar.return_value = ["RIGHT", "RIGHT"]

        self.assertEqual(self.agent.act(self.obs), "RIGHT")
        self.astar.assert_called_once_with(self.obs["grid"], (0, 0), (0, 2))

    # Kiểm tra Agent chọn G khi robot đang mang hàng.
    def test_target_goal(self):
        obs = dict(self.obs, position=[1, 2], carrying=True)
        self.astar.return_value = ["DOWN"]

        self.assertEqual(self.agent.act(obs), "DOWN")
        self.astar.assert_called_once_with(obs["grid"], (1, 2), (2, 2))

    # Kiểm tra cùng một Agent chuyển mục tiêu từ P sang G sau khi lấy hàng.
    def test_switch_after_pickup(self):
        before = dict(self.obs, position=[0, 1])
        after = dict(self.obs, position=[0, 2], carrying=True)
        self.astar.side_effect = [["RIGHT"], ["DOWN", "DOWN"]]

        self.assertEqual(self.agent.act(before), "RIGHT")
        self.assertEqual(self.agent.act(after), "DOWN")

        grid = self.obs["grid"]
        self.assertEqual(
            self.astar.call_args_list,
            [call(grid, (0, 1), (0, 2)), call(grid, (0, 2), (2, 2))],
        )

    # Kiểm tra robot đứng ở G khi chưa có hàng vẫn chọn P làm đích.
    def test_at_goal_without_package(self):
        obs = dict(self.obs, position=[2, 2])
        self.astar.return_value = ["UP", "UP"]

        self.assertEqual(self.agent.act(obs), "UP")
        self.astar.assert_called_once_with(obs["grid"], (2, 2), (0, 2))

    # Giả lập robot trượt xuống và kiểm tra Agent tìm lại đường đến P từ ô mới.
    def test_slip_before_pickup(self):
        after = dict(self.obs, position=[1, 0])
        self.astar.side_effect = [
            ["RIGHT", "RIGHT"],
            ["UP", "RIGHT", "RIGHT"],
        ]

        self.assertEqual(self.agent.act(self.obs), "RIGHT")
        self.assertEqual(self.agent.act(after), "UP")

        grid = self.obs["grid"]
        self.assertEqual(
            self.astar.call_args_list,
            [call(grid, (0, 0), (0, 2)), call(grid, (1, 0), (0, 2))],
        )

    # Giả lập robot trượt sang trái khi đang mang hàng và kiểm tra đích vẫn là G.
    def test_slip_after_pickup(self):
        before = dict(self.obs, position=[0, 2], carrying=True)
        after = dict(before, position=[0, 1])
        self.astar.side_effect = [
            ["DOWN", "DOWN"],
            ["RIGHT", "DOWN", "DOWN"],
        ]

        self.assertEqual(self.agent.act(before), "DOWN")
        self.assertEqual(self.agent.act(after), "RIGHT")

        grid = self.obs["grid"]
        self.assertEqual(
            self.astar.call_args_list,
            [call(grid, (0, 2), (2, 2)), call(grid, (0, 1), (2, 2))],
        )

    # Giả lập robot đứng nguyên sau va chạm và kiểm tra Agent dùng lại vị trí đó.
    def test_collision_same_position(self):
        self.astar.return_value = ["RIGHT", "RIGHT"]

        self.assertEqual(self.agent.act(self.obs), "RIGHT")
        self.assertEqual(self.agent.act(self.obs), "RIGHT")

        expected = call(self.obs["grid"], (0, 0), (0, 2))
        self.assertEqual(self.astar.call_args_list, [expected, expected])

    # Kiểm tra act chỉ trả về lệnh đầu tiên khi đường đi có nhiều bước.
    def test_first_action_only(self):
        obs = dict(self.obs, position=[1, 1])
        self.astar.return_value = ["RIGHT", "UP"]

        self.assertEqual(self.agent.act(obs), "RIGHT")
        self.get_neighbors.assert_not_called()

    # Kiểm tra act trả UP nếu được gọi ở G và A* trả đường đi rỗng.
    def test_empty_path(self):
        obs = dict(self.obs, position=[2, 2], carrying=True)
        self.astar.return_value = []

        self.assertEqual(self.agent.act(obs), "UP")
        self.astar.assert_called_once_with(obs["grid"], (2, 2), (2, 2))
        self.get_neighbors.assert_not_called()

    # Kiểm tra act trả lệnh của ô kề đầu tiên khi A* trả None và có ô kề hợp lệ.
    def test_no_path_with_neighbors(self):
        obs = dict(self.obs, grid=["S#P", "..#", "..G"], position=[1, 0])
        self.agent.reset(obs)
        self.astar.return_value = None
        self.get_neighbors.return_value = [
            ("RIGHT", (1, 1)),
            ("DOWN", (2, 0)),
        ]

        self.assertEqual(self.agent.act(obs), "RIGHT")
        self.get_neighbors.assert_called_once_with(obs["grid"], (1, 0))

    # Kiểm tra act trả UP khi A* trả None và robot không có ô kề đi được.
    def test_no_path_no_neighbors(self):
        obs = dict(self.obs, grid=["S#P", "#..", "..G"])
        self.agent.reset(obs)
        self.astar.return_value = None
        self.get_neighbors.return_value = []

        self.assertEqual(self.agent.act(obs), "UP")
        self.get_neighbors.assert_called_once_with(obs["grid"], (0, 0))

    # Kiểm tra reset và act không sửa dữ liệu obs do môi trường gửi vào.
    def test_observation_unchanged(self):
        original = deepcopy(self.obs)
        self.astar.return_value = ["RIGHT", "RIGHT"]

        self.agent.reset(self.obs)
        self.agent.act(self.obs)

        self.assertEqual(self.obs, original)


class AstarTests(unittest.TestCase):
    def test_shortest_path_around_wall(self):
        grid = ["S.#.G", ".....", "....."]
        position = (0, 0)
        target = (0, 4)
        path_actions = astar(grid, position, target)

        self.assertIsNotNone(path_actions)
        self.assertEqual(len(path_actions), 6)
        for action in path_actions:
            neighbors = dict(get_neighbors(grid, position))
            self.assertIn(action, neighbors)
            position = neighbors[action]
        self.assertEqual(position, target)

    def test_start_is_target(self):
        self.assertEqual(astar([".P."], [0, 1], (0, 1)), [])

    def test_unreachable_target(self):
        grid = ["S#G", "..#", "..."]
        self.assertIsNone(astar(grid, (0, 0), (0, 2)))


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
