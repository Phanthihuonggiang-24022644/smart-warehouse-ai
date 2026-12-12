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


# Khai báo các hướng di chuyển
DELTAS = {
    "UP": (-1, 0),
    "RIGHT": (0, 1),
    "DOWN": (1, 0),
    "LEFT": (0, -1)
}

ACTIONS = tuple(DELTAS)


# 1. Tìm các ô liền kề hợp lệ
def neighbors(grid, position):
    """Liệt kê các hướng đi được và tọa độ tương ứng."""

    row, col = position
    result = []

    for action, (dr, dc) in DELTAS.items():
        r, c = row + dr, col + dc

        # Kiểm tra giới hạn bản đồ và vật cản
        if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] != "#":
            result.append((action, (r, c)))

    return result


# 2. Tính khoảng cách Manhattan
def manhattan(position, target):
    """Ước lượng số bước còn lại đến mục tiêu."""

    return abs(position[0] - target[0]) + abs(position[1] - target[1])


# 3. Truy vết đường đi
def reconstruct_path(parent, start, target):
    """Lần ngược từ đích về điểm đầu, rồi đảo thứ tự lệnh."""

    path = []
    current = target

    while current != start:
        current, action = parent[current]
        path.append(action)

    return path[::-1]


# 4. Thuật toán A*
def astar(grid, start, target):
    """Tìm đường đi ngắn nhất từ start đến target."""

    # Khởi tạo bộ đếm để xử lý trường hợp bằng f
    order = count()

    # Khởi tạo tập mở OPEN
    open_heap = [
        (manhattan(start, target), next(order), start)
    ]

    # Khởi tạo tập đóng CLOSED
    closed = set()

    # Chi phí từ điểm bắt đầu
    g = {start: 0}

    # Lưu thông tin nút cha và hành động
    parent = {}

    # Lặp khi tập mở còn phần tử
    while open_heap:

        # Lấy nút có f nhỏ nhất
        _, _, current = heappop(open_heap)

        # Bỏ qua nút đã mở rộng
        if current in closed:
            continue

        # Nếu đến đích thì truy vết đường đi
        if current == target:
            return reconstruct_path(parent, start, target)

        # Đưa nút hiện tại vào tập đóng
        closed.add(current)

        # Xét các ô liền kề
        for action, neighbor in neighbors(grid, current):

            # Tính chi phí mới
            new_g = g[current] + 1

            # Bỏ qua nút đã đóng hoặc đường đi không tốt hơn
            if neighbor in closed or new_g >= g.get(neighbor, float("inf")):
                continue

            # Cập nhật chi phí và nút cha
            g[neighbor] = new_g
            parent[neighbor] = (current, action)

            # Tính hàm đánh giá f = g + h
            f = new_g + manhattan(neighbor, target)

            # Đưa vào tập mở
            heappush(open_heap, (f, next(order), neighbor))

    # Không tìm được đường đi
    return None


# 5. Tác tử điều khiển robot
class Agent:

    def __init__(self):
        """Khởi tạo các thuộc tính của agent."""

        self.grid = None
        self.pickup = None
        self.goal = None

    def reset(self, obs):
        """Nhận thông tin môi trường khi bắt đầu lượt chơi."""

        self.grid = obs["grid"]
        self.pickup = tuple(obs["pickup"])
        self.goal = tuple(obs["goal"])

    def act(self, obs):
        """Lựa chọn hành động dựa trên trạng thái hiện tại."""

        # Lấy vị trí thực tế của robot
        position = tuple(obs["position"])

        # Xác định mục tiêu theo trạng thái mang hàng
        target = self.goal if obs["carrying"] else self.pickup

        # Tìm đường bằng A* từ vị trí hiện tại
        path = astar(self.grid, position, target)

        # Thực hiện hành động đầu tiên
        if path:
            return path[0]

        # Xử lý dự phòng khi không tìm được đường
        options = neighbors(self.grid, position)

        return options[0][0] if options else "UP"