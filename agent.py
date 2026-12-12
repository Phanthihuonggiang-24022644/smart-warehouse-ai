"""SMART WAREHOUSE AI CHALLENGE — STUDENT SUBMISSION

Submit this file only. You may use ANY AI algorithm or combination of algorithms.
Do not change the public class and method names below.

Interface:
    agent = Agent()
    agent.reset(obs)          # called at the beginning of EVERY evaluation episode
    action = agent.act(obs)   # called each turn; must return one of ACTIONS

Actions: 'UP', 'RIGHT', 'DOWN', 'LEFT'. Standard library is sufficient.
Do not alter core/ or use unknown future random outcomes or evaluation seeds.

Observation keys (documented by core/environment.py):
  grid, position, carrying, pickup, goal, step, steps_remaining,
  slip_probability, rewards, actions, map_name

IMPORTANT: Evaluation creates a NEW Agent for each episode. If you need training,
perform it inside your agent (e.g. in __init__/reset) using permitted information,
without inspecting future random draws or altering evaluation environments.
"""

ACTIONS = ('UP', 'RIGHT', 'DOWN', 'LEFT')


def manhattan(position, target):
    """Tính khoảng cách Manhattan giữa hai ô.

    position, target: tuple/list dạng (row, col), chỉ số bắt đầu từ 0.
    Trả về |row1 - row2| + |col1 - col2| — dùng làm h_score cho A*.
    Heuristic này admissible trên lưới 4 hướng, chi phí mỗi bước = 1.
    """
    row1, col1 = position
    row2, col2 = target
    return abs(row1 - row2) + abs(col1 - col2)


class Agent:
    """Replace the placeholder logic with your team's chosen AI solution."""

    def __init__(self):
        """Khởi tạo các thuộc tính của agent."""

        self.grid = None
        self.pickup = None
        self.goal = None

    def reset(self, obs):
        """Nhận thông tin môi trường khi bắt đầu lượt chơi."""
        
        self.grid = obs["grid"] #lưu bản đồ hiện tại
        self.pickup = tuple(obs["pickup"]) #tọa độ điểm lấy hàng P
        self.goal = tuple(obs["goal"]) #tọa độ điểm giao hàng G

    def act(self, obs):
        """Choose the next action based on the CURRENT observation.

        Return exactly one of: UP, RIGHT, DOWN, LEFT.
        The environment will apply the slip probability automatically.
        """

        grid = self.grid
        pickup = self.pickup
        goal = self.goal

        position = tuple(obs["position"]) #lấy vị trí thực tế của robot
        carrying = obs["carrying"] #kiểm tra xem nó đã mang hàng hay chưa?

        target = goal if carrying else pickup #nếu đã mang thì đích là G còn chưa thì đích là P

        path_actions = astar(grid, position, target) #gọi A* tìm đường đi đến đích từ vị trí hiện tại

        if path_actions is None: #không thể tìm ra đường đi
            neighbors = get_neighbors(grid, position) #lấy danh sách các ô kề có thể đi
            if neighbors:
                return neighbors[0][0] # trả lệnh đi tới ô đầu tiên trong danh sách
            return ACTIONS[0] #trả lệnh dự phòng UP nếu không có ô kề đi được

        if path_actions == []: #nếu robot đã đến đích -> đường đi rỗng
            return ACTIONS[0] #trả lệnh dự phòng UP nếu act() vẫn được gọi

        action = path_actions[0] #hành động thực hiện sẽ là hành động đầu tiên trên đường đi
        return action