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

from heapq import heappop, heappush
from itertools import count
from math import fsum


ACTIONS = ('UP', 'RIGHT', 'DOWN', 'LEFT')

# Bảng ánh xạ từ mỗi hành động sang độ thay đổi tọa độ (d_row, d_col) trên bản đồ lưới
DELTAS = {
    'UP': (-1, 0),     # Lên trên: giảm chỉ số hàng đi 1
    'RIGHT': (0, 1),   # Sang phải: tăng chỉ số cột lên 1
    'DOWN': (1, 0),    # Xuống dưới: tăng chỉ số hàng lên 1
    'LEFT': (0, -1),   # Sang trái: giảm chỉ số cột đi 1
}


def get_neighbors(grid, position):
    """Trả về danh sách các cặp (action, next_position) hợp lệ từ position.

    Tham số:
        grid: Bản đồ lưới hình chữ nhật dạng list các chuỗi ('#' là tường, các ký tự khác đi được).
        position: Tọa độ hiện tại dạng (row, col) hoặc [row, col], chỉ số bắt đầu từ 0.

    Trả về:
        Danh sách các cặp (action, (next_row, next_col)) nằm trong biên bản đồ và không va tường.
    """
    # Kiểm tra bản đồ rỗng để tránh lỗi khi đọc kích thước
    if not grid or not grid[0]:
        return []

    # Đọc kích thước động từ grid để tương thích với mọi bản đồ hình chữ nhật
    rows = len(grid)
    cols = len(grid[0])
    row, col = position  # Giải nén tọa độ hiện tại (hỗ trợ cả tuple và list)

    # Nếu vị trí hiện tại nằm ngoài bản đồ hoặc đứng trên tường thì không có ô kề hợp lệ
    if not (0 <= row < rows and 0 <= col < cols) or grid[row][col] == '#':
        return []

    neighbors = []
    # Duyệt lần lượt 4 hướng theo đúng thứ tự chuẩn trong ACTIONS
    for action in ACTIONS:
        d_row, d_col = DELTAS[action]
        next_row = row + d_row
        next_col = col + d_col

        # Kiểm tra ô mới phải nằm trong ranh giới bản đồ trước rồi mới kiểm tra không phải tường '#'
        if 0 <= next_row < rows and 0 <= next_col < cols and grid[next_row][next_col] != '#':
            # Lưu tọa độ dạng tuple để A* dùng làm khóa cho g_score và came_from
            neighbors.append((action, (next_row, next_col)))

    return neighbors


def manhattan(position, target):
    """Tính khoảng cách Manhattan giữa hai ô.

    position, target: tuple/list dạng (row, col), chỉ số bắt đầu từ 0.
    Trả về |row1 - row2| + |col1 - col2| — dùng làm h_score cho A*.
    Heuristic này admissible trên lưới 4 hướng, chi phí mỗi bước = 1.
    """
    row1, col1 = position
    row2, col2 = target
    return abs(row1 - row2) + abs(col1 - col2)


def reconstruct_path(came_from, start, target):
    """Lần ngược từ đích rồi đảo thứ tự để lấy các lệnh từ start đến target."""
    path_actions = []
    current_position = target
    while current_position != start:
        current_position, action = came_from[current_position]
        path_actions.append(action)
    path_actions.reverse()
    return path_actions


def astar(grid, start, target):
    """Tìm các lệnh đi ngắn nhất trên lưới 4 hướng có chi phí mỗi bước là 1.

    Trả về [] khi đã ở đích và None khi không có đường đi.
    """
    start = tuple(start)
    target = tuple(target)
    order = count()
    open_heap = [(manhattan(start, target), next(order), start)]
    g_score = {start: 0}
    came_from = {}
    closed = set()

    while open_heap:
        _, _, current_position = heappop(open_heap)
        if current_position in closed:
            continue
        if current_position == target:
            return reconstruct_path(came_from, start, target)

        closed.add(current_position)
        tentative_g = g_score[current_position] + 1
        for action, next_position in get_neighbors(grid, current_position):
            if next_position in closed or tentative_g >= g_score.get(next_position, float("inf")):
                continue
            g_score[next_position] = tentative_g
            came_from[next_position] = (current_position, action)
            f_score = tentative_g + manhattan(next_position, target)
            heappush(open_heap, (f_score, next(order), next_position))

    return None


def build_mdp_model(grid, pickup, goal, slip_probability, rewards):
    """Dựng các kết quả có thể xảy ra khi thực hiện từng lệnh."""
    states = [
        (row, col, carrying)
        for row, cells in enumerate(grid)
        for col, cell in enumerate(cells)
        if cell != '#'
        for carrying in (False, True)
    ]
    terminal_state = (*goal, True)
    side_slip = slip_probability / 2
    transitions = {}

    for state in states:
        if state == terminal_state:
            for action in ACTIONS:
                transitions[state, action] = [(1.0, state, 0.0, True)]
            continue

        row, col, carrying = state
        position = (row, col)
        neighbors = dict(get_neighbors(grid, position))
        target = goal if carrying else pickup
        distance_before = manhattan(position, target)
        outcomes_by_direction = {}
        for direction in ACTIONS:
            next_position = neighbors.get(direction, position)
            next_carrying = carrying or next_position == pickup
            next_state = (*next_position, next_carrying)
            is_terminal = next_state == terminal_state
            reward = rewards['step']
            if direction not in neighbors:
                reward += rewards['collision']
            if next_carrying and not carrying:
                reward += rewards['pickup']
            if is_terminal:
                reward += rewards['delivery']
            if carrying == next_carrying:
                distance_after = manhattan(next_position, target)
                reward += rewards['shaping_weight'] * (distance_before - distance_after)
            outcomes_by_direction[direction] = (next_state, reward, is_terminal)

        for index, action in enumerate(ACTIONS):
            merged = {}
            for direction, probability in (
                (action, 1 - slip_probability),
                (ACTIONS[index - 1], side_slip),
                (ACTIONS[(index + 1) % len(ACTIONS)], side_slip),
            ):
                if probability:
                    outcome = outcomes_by_direction[direction]
                    merged[outcome] = merged.get(outcome, 0.0) + probability
            transitions[state, action] = [
                (probability, *outcome) for outcome, probability in merged.items()
            ]

    return states, transitions


def finite_horizon_policy(states, transitions, terminal_state, horizon):
    """Tối đa hóa tổng thưởng kỳ vọng từ mỗi trạng thái và số bước còn lại."""
    policy = {}
    # Bắt đầu với giá trị bằng 0 khi hết bước, rồi tăng thời hạn từng bước.
    values = dict.fromkeys(states, 0.0)
    for steps_remaining in range(1, horizon + 1):
        next_values = {terminal_state: 0.0}
        for state in states:
            if state == terminal_state:
                continue

            best_action, best_value = ACTIONS[0], float('-inf')
            for action in ACTIONS:
                action_value = fsum(
                    probability * (reward + (0.0 if is_terminal else values[next_state]))
                    for probability, next_state, reward, is_terminal in transitions[state, action]
                )
                if action_value > best_value:
                    best_action, best_value = action, action_value

            next_values[state] = best_value
            policy[steps_remaining, state] = best_action
        values = next_values

    return policy


class Agent:
    """Lập bảng hành động cho lượt chơi với số bước hữu hạn."""

    def __init__(self):
        self.grid = None
        self.pickup = None
        self.goal = None
        self.policy = None

    def reset(self, obs):
        """Tính bảng hành động từ cấu hình và thời hạn của lượt chơi."""
        self.grid = obs["grid"]
        self.pickup = tuple(obs["pickup"])
        self.goal = tuple(obs["goal"])
        self.policy = None
        if "steps_remaining" in obs:
            states, transitions = build_mdp_model(
                self.grid, self.pickup, self.goal, obs["slip_probability"], obs["rewards"]
            )
            self.policy = finite_horizon_policy(
                states, transitions, (*self.goal, True), obs["steps_remaining"]
            )

    def act(self, obs):
        """Chọn một lệnh từ vị trí, trạng thái mang hàng và số bước hiện tại."""
        position = tuple(obs["position"])
        carrying = obs["carrying"]
        if self.policy is not None:
            state = (*position, carrying)
            return self.policy.get((obs["steps_remaining"], state), ACTIONS[0])

        # Các quan sát A* cũ chỉ có bản đồ, vị trí và trạng thái mang hàng.
        target = self.goal if carrying else self.pickup
        path_actions = astar(self.grid, position, target)
        if path_actions:
            return path_actions[0]
        if path_actions is None:
            neighbors = get_neighbors(self.grid, position)
            if neighbors:
                return neighbors[0][0]
        return ACTIONS[0]
