# Quy ước triển khai MDP

Viết toàn bộ thuật toán MDP, gồm mô hình chuyển trạng thái, bộ giải và các hàm phụ trợ, trực tiếp trong [`agent.py`](agent.py). Đây là file mã nguồn được nộp theo [yêu cầu bài tập](REQUIREMENTS.md). Giữ giao diện `Agent()`, `reset(obs)` và `act(obs)` để bộ chạy có thể gọi agent. Dùng [`core/environment.py`](core/environment.py) làm chuẩn để đối chiếu luật mô phỏng.

## Biến dùng chung

| Tên | Kiểu dữ liệu | Ý nghĩa |
| --- | --- | --- |
| `obs` | `dict` | Quan sát do môi trường cung cấp. Dùng đúng tên khóa trong bảng này. |
| `grid` | `list[str]` | Bản đồ từ `obs["grid"]`. Đọc ô bằng `grid[row][col]`. Tính số hàng và cột từ bản đồ. Ô `#` là tường. |
| `position`, `pickup`, `goal` | `tuple[int, int]` | Lần lượt là vị trí robot, ô lấy hàng P và ô giao hàng G. Đọc từ khóa cùng tên trong `obs` rồi chuyển thành tuple `(row, col)` với chỉ số bắt đầu từ 0. |
| `carrying`, `next_carrying` | `bool` | Trạng thái mang hàng trước và sau bước đang xét. Trong quan sát hiện tại, lấy `carrying` từ `obs["carrying"]`. `True` nghĩa là robot đã lấy hàng. |
| `state`, `next_state` | `tuple[int, int, bool]` | Trạng thái trước và sau một bước. Cả hai dùng cùng thứ tự `(row, col, carrying)`. |
| `states` | `list[tuple[int, int, bool]]` | Danh sách trạng thái của các ô đi được, mỗi ô có hai giá trị `carrying`. |
| `terminal_state` | `tuple[int, int, bool]` | Trạng thái giao hàng xong, bằng `(*goal, True)`. |
| `ACTIONS`, `DELTAS` | `tuple[str, ...]`, `dict[str, tuple[int, int]]` | Dùng lại hai hằng có sẵn. Thứ tự `ACTIONS` là `UP`, `RIGHT`, `DOWN`, `LEFT`. `DELTAS` ánh xạ mỗi hướng sang `(d_row, d_col)`. |
| `action`, `direction` | `str` | `action` là lệnh agent chọn. `direction` là hướng robot thử đi trong một nhánh kết quả, có thể lệch do trượt. |
| `slip_probability`, `probability` | `float` | `slip_probability` lấy từ `obs["slip_probability"]`. `probability` là xác suất của một kết quả cụ thể. |
| `rewards`, `reward` | `dict[str, float]`, `float` | `rewards` lấy từ `obs["rewards"]` và có các khóa `step`, `collision`, `pickup`, `delivery`, `shaping_weight`. `reward` là tổng điểm của một kết quả. |
| `hit_wall`, `is_terminal` | `bool` | `hit_wall` báo hướng di chuyển bị chặn bởi tường hoặc biên. `is_terminal` báo `next_state == terminal_state`. |
| `transitions` | `dict` | Khóa là cặp `(state, action)`. Giá trị là danh sách các bộ `(probability, next_state, reward, is_terminal)`. |
| `steps_remaining` | `int` | Số bước còn lại từ `obs["steps_remaining"]`. Bộ chạy kết thúc lượt khi hết số bước dù robot chưa giao hàng. |

## Mô hình chuyển trạng thái và tính thưởng

1. Với `p = slip_probability`, hướng yêu cầu có xác suất `1 - p`. Hai hướng vuông góc trái và phải có xác suất `p / 2` mỗi hướng. Bỏ nhánh có xác suất 0. Xét đủ bốn lệnh trong `ACTIONS`, kể cả lệnh hướng vào tường, vì robot có thể trượt sang hướng khác.
2. Nếu hướng thực tế đụng tường hoặc biên, robot giữ nguyên tọa độ và `hit_wall = True`. Khi tọa độ sau bước là `pickup`, đặt `next_carrying = True`. Sau khi lấy hàng, `next_carrying` luôn là `True`.
3. Bắt đầu từ `rewards["step"]`. Cộng `rewards["collision"]` nếu bị chặn, `rewards["pickup"]` nếu vừa chuyển từ chưa mang sang mang hàng, và `rewards["delivery"]` nếu `is_terminal` là `True`.
4. Khi `carrying == next_carrying`, cộng `rewards["shaping_weight"] * (distance_before - distance_after)`. Hai khoảng cách Manhattan được đo đến cùng một đích, `goal` nếu đang mang hàng, hoặc `pickup` nếu chưa mang hàng. Bước vừa lấy hàng bỏ qua phần này. Dùng lại hàm `manhattan(position, target)` trong `agent.py`.
5. Cộng dồn xác suất của các nhánh có cùng `(next_state, reward, is_terminal)`. Tổng xác suất của mỗi cặp `(state, action)` phải bằng 1 trong sai số số thực. Tại `terminal_state`, mọi lệnh trả về duy nhất `(1.0, terminal_state, 0.0, True)`.

## Giao diện ghép các phần trong `agent.py`

Các chữ ký dưới đây là quy ước đề xuất cho bản MDP dùng Value Iteration với chiết khấu.

| Phần | Hàm | Kết quả và cách dùng |
| --- | --- | --- |
| Dựng mô hình | `build_mdp_model(grid, pickup, goal, slip_probability, rewards)` | Trả về `(states, transitions)`. Tính phân phối của mọi kết quả từ dữ liệu quan sát. |
| Giải MDP | `value_iteration(states, transitions, terminal_state, gamma, theta, max_iterations)` | Trả về `(values, policy)`. Hai bảng đều dùng `state` làm khóa. |
| Tích hợp khi bắt đầu lượt | `Agent.reset(self, obs)` | Đọc cấu hình từ `obs`, dựng mô hình, giải MDP và lưu `self.policy` cho lượt hiện tại. |
| Tích hợp khi chọn lệnh | `Agent.act(self, obs)` | Dựng `state = (*obs["position"], obs["carrying"])` từ quan sát mới nhất. Tra `self.policy[state]` và trả một chuỗi trong `ACTIONS`. Môi trường tự áp dụng trượt. |

## Biến dùng trong Value Iteration

| Tên | Kiểu dữ liệu | Ý nghĩa |
| --- | --- | --- |
| `values`, `next_values` | `dict[tuple[int, int, bool], float]` | Bảng giá trị ở đầu vòng và sau khi cập nhật cả vòng. Khởi tạo `values` bằng 0 và giữ giá trị tại `terminal_state` bằng 0. |
| `policy` | `dict[tuple[int, int, bool], str]` | Lệnh tốt nhất cho mỗi trạng thái chưa kết thúc. |
| `action_value` | `float` | Tổng kỳ vọng của `probability * (reward + gamma * continuation_value)` trên các kết quả của một cặp `(state, action)`. |
| `continuation_value` | `float` | Bằng 0 khi `is_terminal` là `True`, còn lại lấy `values[next_state]`. |
| `best_action` | `str` | Lệnh có `action_value` cao nhất. Khi bằng điểm, chọn lệnh xuất hiện trước trong `ACTIONS`. |
| `gamma` | `float` | Hệ số chiết khấu cho giá trị tương lai, trong khoảng `0 <= gamma < 1`. |
| `theta` | `float` | Ngưỡng sai số hội tụ, lớn hơn 0. |
| `max_iterations` | `int` | Số vòng cập nhật tối đa, lớn hơn 0. |
| `delta` | `float` | Chênh lệch tuyệt đối lớn nhất giữa `values[state]` và `next_values[state]` trong vòng hiện tại. |

Sau mỗi vòng, thay `values` bằng `next_values`. Dừng khi `delta <= theta` hoặc đã chạy đủ `max_iterations`, rồi dùng bảng `values` cuối cùng để chọn `best_action` cho từng trạng thái chưa kết thúc. Policy này dùng chung ở mọi bước còn lại của lượt. Nếu nhóm triển khai MDP hữu hạn theo thời gian, dùng khóa `(steps_remaining, state)` cho cả bảng giá trị và policy, với giá trị bằng 0 khi `steps_remaining == 0`.
