import unittest
from copy import deepcopy
from unittest.mock import call, patch

from agent import Agent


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
        planner = patch("agent.astar", create=True)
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