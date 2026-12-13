import unittest
from copy import deepcopy
from unittest.mock import call, patch

import agent
from agent import Agent, astar, manhattan, reconstruct_path


requires_real_neighbors = unittest.skipUnless(
    hasattr(agent, "get_neighbors"),
    "Chờ tích hợp get_neighbors() thật",
)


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

        # Giả lập A* và tạo tạm get_neighbors nếu hàm chưa có trong agent.py.
        planner = patch("agent.astar")
        self.astar = planner.start()
        self.addCleanup(planner.stop)

        neighbors = patch("agent.get_neighbors", create=True)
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
    # Kiểm tra đường vòng 6 bước, từng lệnh đều hợp lệ và tới đúng đích.
    @requires_real_neighbors
    def test_shortest_path_around_wall(self):
        grid = ["S.#.G", ".....", "....."]
        position = (0, 0)
        target = (0, 4)
        path_actions = astar(grid, position, target)

        self.assertIsNotNone(path_actions)
        self.assertEqual(len(path_actions), 6)
        for action in path_actions:
            neighbors = dict(agent.get_neighbors(grid, position))
            self.assertIn(action, neighbors)
            position = neighbors[action]
        self.assertEqual(position, target)

    # Kiểm tra A* trả [] ngay khi điểm đầu trùng đích.
    def test_start_is_target(self):
        self.assertEqual(astar([".P."], [0, 1], (0, 1)), [])

    # Kiểm tra A* trả None khi đích bị tường cô lập.
    @requires_real_neighbors
    def test_unreachable_target(self):
        grid = ["S#G", "..#", "..."]
        self.assertIsNone(astar(grid, (0, 0), (0, 2)))

    # Kiểm tra A* thật dựng đúng thứ tự lệnh từ các ô kề giả lập.
    def test_astar_with_mocked_neighbors(self):
        grid = ["S.", ".P"]
        start = (0, 0)
        target = (1, 1)

        neighbors_by_position = {
            (0, 0): [("RIGHT", (0, 1))],
            (0, 1): [("DOWN", (1, 1))],
        }

        with patch("agent.get_neighbors", create=True) as mocked_neighbors:
            mocked_neighbors.side_effect = (
                lambda grid, position: neighbors_by_position[position]
            )
            path_actions = astar(grid, start, target)

        self.assertEqual(path_actions, ["RIGHT", "DOWN"])

    # Kiểm tra A* thật trả None khi ô xuất phát không có ô kề.
    def test_astar_without_available_neighbors(self):
        with patch("agent.get_neighbors", create=True, return_value=[]):
            path_actions = astar(["S#P"], (0, 0), (0, 2))

        self.assertIsNone(path_actions)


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


class ReconstructPathTests(unittest.TestCase):
    # Kiểm tra khi điểm xuất phát trùng với đích.
    def test_same_cell(self):
        self.assertEqual(reconstruct_path({}, (1, 2), (1, 2)), [])

    # Kiểm tra truy vết đường đi chỉ có một hành động.
    def test_one_step(self):
        came_from = {(1, 0): ((1, 1), "LEFT")}
        path_actions = reconstruct_path(came_from, (1, 1), (1, 0))

        self.assertEqual(path_actions, ["LEFT"])

    # Kiểm tra thứ tự hành động sau khi truy vết và đảo ngược danh sách.
    def test_action_order(self):
        came_from = {
            (0, 1): ((0, 0), "RIGHT"),
            (1, 1): ((0, 1), "DOWN"),
            (1, 0): ((1, 1), "LEFT"),
        }

        path_actions = reconstruct_path(came_from, (0, 0), (1, 0))

        self.assertEqual(path_actions, ["RIGHT", "DOWN", "LEFT"])

    # Kiểm tra chỉ truy vết các ô cha thuộc đường đi tới đích.
    def test_ignore_other_branch(self):
        came_from = {
            (1, 0): ((0, 0), "DOWN"),
            (0, 1): ((0, 0), "RIGHT"),
            (1, 1): ((1, 0), "RIGHT"),
        }

        path_actions = reconstruct_path(came_from, (0, 0), (1, 1))

        self.assertEqual(path_actions, ["DOWN", "RIGHT"])


@requires_real_neighbors
class AstarExtraTests(unittest.TestCase):
    # Kiểm tra tìm đường trên bản đồ chỉ có một hàng.
    def test_single_row(self):
        grid = ["P..S"]
        path_actions = astar(grid, (0, 3), (0, 0))

        self.assertEqual(path_actions, ["LEFT", "LEFT", "LEFT"])

    # Kiểm tra tìm đường trên bản đồ chỉ có một cột.
    def test_single_column(self):
        grid = ["G", ".", "P"]
        path_actions = astar(grid, (2, 0), (0, 0))

        self.assertEqual(path_actions, ["UP", "UP"])

    # Kiểm tra A* nhận tọa độ điểm đầu và đích dưới dạng list.
    def test_list_coordinates(self):
        path_actions = astar(["SP"], [0, 0], [0, 1])

        self.assertEqual(path_actions, ["RIGHT"])

    # Kiểm tra robot phải đi xa đích trước để thoát khỏi ngõ cụt.
    def test_move_away_first(self):
        grid = [
            "..S#P",
            ".###.",
            ".....",
        ]
        path_actions = astar(grid, (0, 2), (0, 4))

        expected = [
            "LEFT", "LEFT",
            "DOWN", "DOWN",
            "RIGHT", "RIGHT", "RIGHT", "RIGHT",
            "UP", "UP",
        ]

        self.assertEqual(path_actions, expected)

    # Kiểm tra A* chọn đường 6 bước khi có hai đường vòng dài 6 và 8 bước.
    def test_shorter_detour(self):
        grid = [
            ".....",
            "S.#.P",
            "..#..",
            ".....",
        ]
        path_actions = astar(grid, (1, 0), (1, 4))

        self.assertIsNotNone(path_actions)
        self.assertEqual(len(path_actions), 6)

    # Kiểm tra khi tồn tại nhiều đường đi ngắn nhất có cùng chi phí.
    def test_equal_paths(self):
        grid = ["S.", ".P"]
        path_actions = astar(grid, (0, 0), (1, 1))

        self.assertIn(
            path_actions,
            [
                ["RIGHT", "DOWN"],
                ["DOWN", "RIGHT"],
            ],
        )

    # Kiểm tra robot không thể đi chéo khi cả hai hướng đều bị tường chặn.
    def test_no_diagonal(self):
        grid = ["S#", "#P"]
        path_actions = astar(grid, (0, 0), (1, 1))

        self.assertIsNone(path_actions)

    # Kiểm tra A* tìm đường liên tiếp cho hai chặng S đến P và P đến G.
    def test_two_stages(self):
        grid = [
            "S.P",
            "##.",
            "G..",
        ]
        start = (0, 0)
        pickup = (0, 2)
        goal = (2, 0)

        path_to_pickup = astar(grid, start, pickup)
        path_to_goal = astar(grid, pickup, goal)

        self.assertEqual(path_to_pickup, ["RIGHT", "RIGHT"])
        self.assertEqual(path_to_goal, ["DOWN", "DOWN", "LEFT", "LEFT"])


@requires_real_neighbors
class AgentWithRealAstarTests(unittest.TestCase):
    # Kiểm tra Agent sử dụng A* thật để chuyển đích sau khi lấy hàng.
    def test_pickup_switch(self):
        obs = {
            "grid": ["SP", "#G"],
            "position": (0, 0),
            "pickup": (0, 1),
            "goal": (1, 1),
            "carrying": False,
        }

        robot_agent = Agent()
        robot_agent.reset(obs)

        # Robot chưa có hàng nên đi sang phải để tới P.
        self.assertEqual(robot_agent.act(obs), "RIGHT")

        # Sau khi lấy hàng, robot đi xuống để tới G.
        after = dict(obs, position=(0, 1), carrying=True)
        self.assertEqual(robot_agent.act(after), "DOWN")

    # Kiểm tra Agent sử dụng A* thật để tìm lại đường sau khi trượt.
    def test_replan_after_slip(self):
        obs = {
            "grid": ["S.P", ".#G"],
            "position": (0, 0),
            "pickup": (0, 2),
            "goal": (1, 2),
            "carrying": False,
        }

        robot_agent = Agent()
        robot_agent.reset(obs)

        # Theo đường đi ban đầu, robot cần đi sang phải.
        self.assertEqual(robot_agent.act(obs), "RIGHT")

        # Sau khi trượt xuống (1, 0), robot phải tìm lại đường và đi lên.
        after = dict(obs, position=(1, 0))
        self.assertEqual(robot_agent.act(after), "UP")


if __name__ == "__main__":
    unittest.main()