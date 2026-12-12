# Quy ước tên hàm và tên biến cho A*

Cả nhóm dùng các tên dưới đây khi triển khai issue 01–03 trong [`agent.py`](agent.py). Vị trí dùng tuple `(row, col)`, với chỉ số bắt đầu từ 0. Đọc kích thước từ `grid` để dùng được trên các bản đồ khác nhau.

## Giao diện giữa các phần

| Issue | Hàm | Đầu vào và kết quả |
| --- | --- | --- |
| 01 · Bản đồ và ô kề | `get_neighbors(grid, position)` | Trả về danh sách cặp `(action, next_position)`. Mỗi vị trí phải nằm trong bản đồ và đi được. |
| 02 · Tìm đường | `astar(grid, start, target)` | Trả về `path_actions`, danh sách hành động theo thứ tự để tới đích. Trả `[]` nếu `start == target`, hoặc `None` nếu không tìm được đường. |
| 03 · Tích hợp agent | `Agent.reset(self, obs)` | Chuẩn bị dữ liệu cho lượt mới từ quan sát ban đầu. Bộ chạy gọi `Agent()` rồi `reset(obs)`. |
| 03 · Tích hợp agent | `Agent.act(self, obs)` | Chọn đích từ quan sát mới nhất, gọi A* và trả về một lệnh trong `ACTIONS`. Xử lý riêng kết quả `[]` và `None` trước khi lấy lệnh đầu tiên. |

## Biến dùng chung

| Tên | Ý nghĩa |
| --- | --- |
| `obs` | Quan sát do môi trường gửi. Giữ nguyên tên các khóa khi đọc dữ liệu. |
| `grid` | Bản đồ từ `obs["grid"]`. Đọc một ô bằng `grid[row][col]`. |
| `position` | Vị trí thực tế của robot từ `obs["position"]`, chuyển sang tuple. |
| `pickup` | Tọa độ ô lấy hàng **P** từ `obs["pickup"]`, chuyển sang tuple. |
| `goal` | Tọa độ ô giao hàng **G** từ `obs["goal"]`, chuyển sang tuple. |
| `carrying` | Trạng thái mang hàng từ `obs["carrying"]`. |
| `target` | Đích cần đến trong lần tìm đường hiện tại. Dùng `goal if carrying else pickup`. |
| `action` | Một trong bốn lệnh `UP`, `RIGHT`, `DOWN`, `LEFT` trong hằng `ACTIONS` có sẵn. |
| `next_position` | Tọa độ ô kề ứng với `action` khi xét bước đi theo hướng đó. |

## Biến bên trong A*

| Tên | Ý nghĩa |
| --- | --- |
| `start` | Điểm bắt đầu của lần tìm đường. `act` truyền `position` hiện tại vào đây. |
| `current_position` | Ô đang được A* xét. |
| `g_score` | Bảng lưu số bước ít nhất đã tìm được từ `start` đến từng ô. |
| `tentative_g` | Số bước đến `next_position` nếu đi qua `current_position`, bằng `g_score[current_position] + 1`. |
| `h_score` | Khoảng cách Manhattan từ ô đang tính điểm đến `target`. |
| `f_score` | Tổng chi phí đường đi đến ô đang tính và `h_score`, dùng để xếp ưu tiên. |
| `open_heap` | Hàng đợi ưu tiên các ô chờ xét. |
| `came_from` | Bảng truy vết. Lưu `came_from[next_position] = (current_position, action)` khi tìm được đường tốt hơn. |
| `path_actions` | Danh sách hành động dựng lại từ `came_from`, theo thứ tự từ `start` đến `target`. |

Trong `act(obs)`, gọi `astar(grid, position, target)`. Hàm `astar` dùng `get_neighbors(grid, current_position)` khi xét một ô và dựng lại `path_actions` khi tìm được đích. Ở bước sau, đọc lại `position` và `carrying` từ `obs` để tìm đường từ vị trí sau khi trượt và đổi đích khi đã lấy hàng.
