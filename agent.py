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
    """Xây dựng mô hình chuyển trạng thái của MDP.

    Với mỗi trạng thái và hành động, xét các hướng robot có thể
    di chuyển do trượt, xác định trạng thái tiếp theo và tính điểm
    thưởng tương ứng. Các kết quả giống nhau được gộp xác suất.

    Trả về danh sách trạng thái states và bảng chuyển transitions.
    """
    pickup = tuple(pickup)
    goal = tuple(goal)
    terminal_state = (*goal, True) #trạng thái giao hàng thành công (đích, đã mang hàng)

    states = [] #danh sách trạng thai hợp lệ (row, col, carrying)
    transitions = {}  # (state, action) -> danh sách (probability, next_state, reward, is_terminal)

    #1.tạo danh sách trạng thái hợp lệ từ bản đồ grid
    for row, line in enumerate(grid):
        for col, cell in enumerate(line):
            if cell != "#":
                for carrying in (False, True):
                    states.append((row, col, carrying))

    p = slip_probability

    for state in states:
        row, col, carrying = state
        position = (row, col)
        target = goal if carrying else pickup
        distance_before = manhattan(position, target)

        # 2.xét tất cả các hành động có thể thực hiện từ trạng thái hiện tại
        for i, action in enumerate(ACTIONS):

            # Nếu trạng thái hiện tại là trạng thái kết thúc, chỉ có một kết quả duy nhất: vẫn ở trạng thái kết thúc với xác suất 1.0 và điểm thưởng 0.0.
            if state == terminal_state:
                transitions[(state, action)] = [
                    (1.0, terminal_state, 0.0, True)
                ]
                continue

            outcomes = {} # key = (next_state, reward, is_terminal), value = xác suất
            # Hướng robot có thể đi và xác suất đi theo hướng đó
            directions = [
                (action, 1 - p),
                (ACTIONS[i - 1], p / 2),
                (ACTIONS[(i + 1) % 4], p / 2),
            ]

            # Xét từng hướng và xác suất tương ứng để tính trạng thái tiếp theo, điểm thưởng và trạng thái kết thúc
            for direction, probability in directions:
                if probability == 0:
                    continue

                d_row, d_col = DELTAS[direction] # lấy độ thay đổi tọa độ theo hướng di chuyển
                # tính tọa độ tiếp theo dựa trên hướng di chuyển
                next_row = row + d_row
                next_col = col + d_col

                # Kiểm tra xem robot có va vào tường hay đi ra ngoài bản đồ không
                hit_wall = (
                    not (
                        0 <= next_row < len(grid)
                        and 0 <= next_col < len(grid[next_row])
                    )
                    or grid[next_row][next_col] == "#"
                )

                if hit_wall:
                    next_position = position
                else:
                    next_position = (next_row, next_col)

                next_carrying = carrying or next_position == pickup
                next_state = (*next_position, next_carrying)
                is_terminal = (next_state == terminal_state)

                reward = rewards["step"] # điểm thưởng mặc định cho mỗi bước đi

                if hit_wall:
                    reward += rewards["collision"]

                if not carrying and next_carrying:
                    reward += rewards["pickup"]

                if is_terminal:
                    reward += rewards["delivery"]

                if carrying == next_carrying:
                    distance_after = manhattan(next_position, target)
                    reward += rewards["shaping_weight"] * (
                        distance_before - distance_after
                    )

                key = (next_state, reward, is_terminal) # tạo khóa để gộp các kết quả giống nhau
                outcomes[key] = outcomes.get(key, 0.0) + probability # cộng xác suất nếu đã có kết quả giống nhau

            results = []

            for key, probability in outcomes.items():
                next_state, reward, is_terminal = key
                results.append((probability, next_state, reward, is_terminal))

            transitions[(state, action)] = results

    return states, transitions


def finite_horizon_policy(states, transitions, terminal_state, horizon):
    """Tính hành động tối đa hóa tổng thưởng kỳ vọng theo số bước còn lại."""
    policy = {}
    values = dict.fromkeys(states, 0.0)

    for steps_remaining in range(1, horizon + 1):
        next_values = {terminal_state: 0.0}
        for state in states:
            if state == terminal_state:
                continue

            best_action, best_value = ACTIONS[0], float('-inf')
            for action in ACTIONS:
                action_value = compute_action_value(transitions[state, action], values, gamma=1.0)
                if action_value > best_value:
                    best_action, best_value = action, action_value

            next_values[state] = best_value
            policy[steps_remaining, state] = best_action
        values = next_values

    return policy


class Agent:
    """Chọn hành động bằng policy MDP hữu hạn với quan sát đầy đủ."""

    def __init__(self):
        """Khởi tạo các thuộc tính của agent."""

        self.grid = None
        self.pickup = None
        self.goal = None
        self.policy = None

    def reset(self, obs):
        """Chuẩn bị policy theo cấu hình và thời hạn của lượt chơi."""
        self.grid = obs["grid"] #lưu bản đồ hiện tại
        self.pickup = tuple(obs["pickup"]) #tọa độ điểm lấy hàng P
        self.goal = tuple(obs["goal"]) #tọa độ điểm giao hàng G
        self.policy = None
        if "steps_remaining" in obs:
            states, transitions = build_mdp_model(
                self.grid, self.pickup, self.goal, obs["slip_probability"], obs["rewards"]
            )
            self.policy = finite_horizon_policy(
                states, transitions, (*self.goal, True), obs["steps_remaining"]
            )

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
        if self.policy is not None:
            state = (*position, carrying)
            return self.policy.get((obs["steps_remaining"], state), ACTIONS[0])

        # Quan sát của các bên gọi A* cũ không có thời hạn của lượt chơi.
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


def compute_action_value(outcomes, values, gamma):
    """Tính giá trị kỳ vọng Q(s, a) của một hành động tại một trạng thái.

    Công thức Bellman:
        Q(s, a) = sum( P(s'|s,a) * [ R(s,a,s') + gamma * V_tuong_lai(s') ] )
    """
    # Khởi tạo biến tích lũy tổng giá trị kỳ vọng của hành động bằng 0.0
    action_value = 0.0

    # Duyệt qua từng nhánh kết quả có thể xảy ra (đi đúng hướng, trượt trái, trượt phải...)
    # Mỗi phần tử gồm: xác suất, trạng thái kế tiếp, điểm thưởng tức thời, cờ kết thúc
    for probability, next_state, reward, is_terminal in outcomes:
        # Nếu trạng thái kế tiếp là đích giao hàng xong (is_terminal=True),
        # lượt chơi kết thúc nên giá trị tương lai bắt buộc bằng 0.0.
        # Ngược lại, lấy giá trị ước lượng hiện tại của trạng thái kế tiếp từ bảng values.
        continuation_value = 0.0 if is_terminal else values[next_state]

        # Tính giá trị của nhánh = thưởng tức thời + (hệ số chiết khấu * giá trị tương lai),
        # sau đó nhân với xác suất xảy ra của nhánh đó rồi cộng dồn vào action_value.
        action_value += probability * (reward + gamma * continuation_value)

    # Trả về tổng giá trị kỳ vọng cuối cùng của hành động
    return action_value
