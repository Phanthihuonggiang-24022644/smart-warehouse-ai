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

from heapq import heappop, heappush
from itertools import count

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
    """Truy vết từ đích về điểm xuất phát để dựng lại đường đi."""

    path_actions = []  # Khởi tạo danh sách các hành động trên đường đi
    current_position = target  # Bắt đầu truy vết từ ô đích

    while current_position != start:
        previous_position, action = came_from[current_position]  # Lấy ô cha và hành động đi từ ô cha tới ô hiện tại
        path_actions.append(action)  # Thêm hành động vào danh sách
        current_position = previous_position  # Quay về ô cha để tiếp tục truy vết

    path_actions.reverse() 

    return path_actions

def astar(grid, start, target):
    """Tìm đường đi ngắn nhất từ start đến target bằng thuật toán A*."""

    start = tuple(start)
    target = tuple(target)  

    if start == target:  # Nếu robot đã đứng tại đích
        return []  # Không cần thực hiện thêm bước di chuyển nào

    g_score = {start: 0}  # Chi phí từ điểm xuất phát
    came_from = {}  # Lưu ô cha và hành động để truy vết đường đi
    open_heap = []  # Khởi tạo tập mở dưới dạng hàng đợi ưu tiên
    insertion_order = count()  # Bộ đếm thứ tự đưa các ô vào tập mở

    h_score = manhattan(start, target)  # Ước lượng chi phí từ điểm xuất phát đến đích bằng khoảng cách Manhattan
    f_score = g_score[start] + h_score  

    heappush(open_heap, (f_score, next(insertion_order), 0, start))  # Đưa điểm xuất phát vào tập mở

    while open_heap:  

        _, _, current_g, current_position = heappop(open_heap)  # Lấy ô có f_score nhỏ nhất ra khỏi tập mở

        if current_g != g_score[current_position]:  # Nếu đã tìm được đường ngắn hơn đến ô này
            continue  # Bỏ qua thông tin đường đi cũ

        if current_position == target:  # Nếu ô đang xét là đích
            path_actions = reconstruct_path(came_from, start, target)  # Truy vết đường đi
            return path_actions  # Trả về danh sách hành động từ start đến target

        # Duyệt các ô kề hợp lệ của ô đang xét
        for action, next_position in get_neighbors(grid, current_position):

            tentative_g = g_score[current_position] + 1  # Chi phí đến ô kề nếu đi qua ô hiện tại

            if tentative_g >= g_score.get(next_position, float("inf")):  # Nếu đường đi mới không ngắn hơn đường đã biết
                continue  # Bỏ qua ô kề này

            g_score[next_position] = tentative_g  # Cập nhật chi phí tốt nhất đến ô kề
            came_from[next_position] = (current_position, action)  # Lưu ô cha và hành động để truy vết

            h_score = manhattan(next_position, target)  # Tính khoảng cách Manhattan từ ô kề đến đích
            f_score = tentative_g + h_score  # Tính f = g + h cho ô kề

            heappush(
                open_heap,
                (f_score, next(insertion_order), tentative_g, next_position)
            )  # Đưa ô kề vào tập mở để tiếp tục xét

    return None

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