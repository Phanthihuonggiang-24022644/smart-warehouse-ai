# Đóng góp của thành viên — Smart Warehouse AI

Tài liệu ghi lại phần triển khai, tự kiểm thử, kiểm thử chéo và thực nghiệm của Quân, Giang và Tiến. Các mục ghi “Chờ cập nhật” sẽ được điền sau khi có kết quả thực tế.

## 1. Phân công triển khai

| Thành viên | Issue | Phần phụ trách | Minh chứng |
| --- | --- | --- | --- |
| Quân | #1 — A* | Viết `get_neighbors(grid, position)` để trả về các cặp hành động và ô đến hợp lệ. Kiểm tra biên bản đồ và ô tường. | [Commit hoặc PR] |
| Tiến | #2 — A* | Viết `astar(grid, start, target)` với heuristic Manhattan và chi phí mỗi bước bằng 1. Trả về chuỗi hành động hoặc `None` khi đích không thể đến được. | [Commit hoặc PR] |
| Giang | #3 — A* | Tích hợp A* vào `Agent.reset()` và `Agent.act()`. Đổi đích từ P sang G sau khi lấy hàng và tìm đường lại từ vị trí thực tế sau khi trượt. | [Commit hoặc PR; commit baseline A*] |
| Giang | #4 — MDP | Viết `build_mdp_model()` để tính xác suất, trạng thái tiếp theo, điểm thưởng và cờ kết thúc cho từng kết quả của một lệnh. | [Commit hoặc PR] |
| Quân | #5 — MDP | Tính giá trị kỳ vọng của hành động từ điểm thưởng tức thời và giá trị tương lai. Đặt giá trị tương lai bằng 0 ở nhánh đã giao hàng. | [Commit hoặc PR] |
| Tiến | #6 — MDP | Tính bảng hành động theo vị trí, trạng thái mang hàng và số bước còn lại. Tích hợp bảng vào `Agent.reset()` và `Agent.act()` để chạy qua `evaluate.py`. | [Commit hoặc PR] |

## 2. Tự kiểm thử

| Thành viên | Phần kiểm thử | Ca kiểm thử | Kết quả và minh chứng |
| --- | --- | --- | --- |
| Quân | `get_neighbors()` | Ô sát biên và ô cạnh tường trên bản đồ chữ nhật. | [Kết quả; file test hoặc commit] |
| Quân | Giá trị kỳ vọng của hành động | So sánh kết quả của hàm với ca tính tay. Kiểm tra nhánh giao hàng có giá trị tương lai bằng 0. | [Kết quả; file test hoặc commit] |
| Giang | Tích hợp A* vào Agent | Agent chuyển đích từ P sang G sau khi lấy hàng và tìm đường từ vị trí quan sát được sau khi trượt. | [Kết quả; file test hoặc commit] |
| Giang | `build_mdp_model()` | 22 ca trong `tests/test_mdp_model.py`, gồm slip bằng 0, phân bố 80/10/10, va chạm, lấy hàng, giao hàng và gộp xác suất. | [Kết quả chạy; commit hoặc log] |
| Tiến | `astar()` | Đường vòng qua vật cản có độ dài khớp với đường ngắn nhất đã xác định trước. | [Kết quả; file test hoặc commit] |
| Tiến | Tích hợp MDP vào Agent | Agent tra bảng theo quan sát và số bước còn lại, trả về lệnh hợp lệ và chạy qua `evaluate.py`. | [Kết quả; file test hoặc log] |

## 3. Kiểm thử chéo

Mỗi ca ghi riêng kết quả mong đợi, kết quả thực tế, đánh giá Đạt/Chưa đạt và minh chứng. Nếu phát hiện sai lệch, ghi kết quả lần đầu và kết quả chạy lại sau khi sửa.

### Giang kiểm thử `get_neighbors()` của Quân

Issue kiểm thử chéo #16. Các ca dùng tọa độ `(hàng, cột)` từ 0. File kiểm thử là `tests/test_cross_giang.py`.

| Ca | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá | Minh chứng |
| --- | --- | --- | --- | --- | --- |
| G1 — Góc trên trái, bên phải có tường | `["S#P", "..G"]`, vị trí `(0, 0)` | `[("DOWN", (1, 0))]` | Chờ cập nhật | Chờ chạy | [Log, ảnh terminal hoặc commit] |
| G2 — Bốn phía đều là tường | `[".#.", "#S#", ".#."]`, vị trí `(1, 1)` | `[]` | Chờ cập nhật | Chờ chạy | [Log, ảnh terminal hoặc commit] |
| G3 — Giữa vùng trống | `["...", ".S.", "..."]`, vị trí `(1, 1)` | `UP` tới `(0, 1)`, `RIGHT` tới `(1, 2)`, `DOWN` tới `(2, 1)`, `LEFT` tới `(1, 0)` | Chờ cập nhật | Chờ chạy | [Log, ảnh terminal hoặc commit] |

### Quân kiểm thử `astar()` của Tiến

| Ca | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá | Minh chứng |
| --- | --- | --- | --- | --- | --- |
| Q1 — Tìm đường vòng | `["S#G", "..."]`, từ `(0, 0)` đến `(0, 2)` | Đường ngắn nhất gồm 4 bước `DOWN`, `RIGHT`, `RIGHT`, `UP` | Chờ cập nhật | Chờ chạy | [File test, log hoặc commit] |
| Q2 — Đích bị ngăn cách | `["S#G", ".#."]`, từ `(0, 0)` đến `(0, 2)` | `None` | Chờ cập nhật | Chờ chạy | [File test, log hoặc commit] |
| Q3 — Đã ở đích | `["S#G", "..."]`, điểm đầu và đích đều là `(0, 0)` | `[]` | Chờ cập nhật | Chờ chạy | [File test, log hoặc commit] |

### Tiến kiểm thử `build_mdp_model()` của Giang

Dùng bản đồ `["S.P", "..G"]`, P ở `(0, 2)`, G ở `(1, 2)` và reward mặc định. Mỗi kết quả có dạng `(xác suất, trạng thái tiếp theo, điểm thưởng, đã giao hàng xong)`.

| Ca | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá | Minh chứng |
| --- | --- | --- | --- | --- | --- |
| T1 — Lấy hàng khi không trượt | Trạng thái `(0, 1, False)`, lệnh `RIGHT`, slip `0` | Một kết quả `(1.0, (0, 2, True), 1.90, False)` | Chờ cập nhật | Chờ chạy | [File test, log hoặc commit] |
| T2 — Ba nhánh khi có trượt | Trạng thái `(0, 1, False)`, lệnh `RIGHT`, slip `0.2` | Đi đúng `(0.8, (0, 2, True), 1.90, False)`, lệch lên `(0.1, (0, 1, False), -0.60, False)`, lệch xuống `(0.1, (1, 1, False), -0.25, False)` | Chờ cập nhật | Chờ chạy | [File test, log hoặc commit] |
| T3 — Giao hàng | Trạng thái `(0, 2, True)`, lệnh `DOWN`, slip `0` | Một kết quả `(1.0, (1, 2, True), 10.05, True)` | Chờ cập nhật | Chờ chạy | [File test, log hoặc commit] |

## 4. Thực nghiệm và phân tích

Ghi người trực tiếp thực hiện, phiên bản code đã chạy, cấu hình và đường dẫn tới kết quả. Các chỉ số cần lưu gồm tỷ lệ thành công, reward trung bình, số bước trung bình trên mọi lượt và số bước trung bình trên các lượt thành công.

| Công việc | Người thực hiện | Nội dung cần ghi | Minh chứng |
| --- | --- | --- | --- |
| Đánh giá A* baseline | [Tên] | Commit, bản đồ, seed, slip và bốn chỉ số | [JSON hoặc log] |
| Đánh giá MDP | [Tên] | Commit và kết quả với cùng bản đồ, seed và slip như A* | [JSON hoặc log] |
| Thí nghiệm thay đổi điều kiện | [Tên] | Điều kiện hoặc tham số đã đổi và ảnh hưởng quan sát được | [JSON, bảng hoặc biểu đồ] |
| Phân tích lượt chạy cụ thể | [Tên] | Bản đồ, seed, slip, hành vi quan sát được và hướng cải thiện | [Log, replay hoặc mục trong slide báo cáo] |