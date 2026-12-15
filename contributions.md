# Đóng góp của thành viên — Smart Warehouse AI

Tài liệu ghi lại phần triển khai, tự kiểm thử, kiểm thử chéo và thực nghiệm của Quân, Giang và Tiến. Các mục ghi “Chờ cập nhật” sẽ được điền sau khi có kết quả thực tế.

## 1. Phân công triển khai
| Thành viên | Issue | Phần phụ trách | Minh chứng |
| --- | --- | --- | --- |
| Quân | [#1 — Sinh ô kề cho A*][issue-1] | Viết `get_neighbors(grid, position)` để trả về các cặp hành động và ô đến hợp lệ. Kiểm tra biên bản đồ và ô tường. | [Commit `9d4dc65`][quan-neighbors] |
| Tiến | [#2 — Tìm đường bằng A*][issue-2] | Viết `astar(grid, start, target)` với heuristic Manhattan và chi phí mỗi bước bằng 1. Trả về chuỗi hành động hoặc `None` khi đích không thể đến được. | [Commit hoàn thiện A* `d0b91dc`][tien-astar], [commit bổ sung test `eddeaf4`][tien-astar-test] |
| Giang | [#3 — Tích hợp A* vào Agent][issue-3] | Tích hợp A* vào `Agent.reset()` và `Agent.act()`. Đổi đích từ P sang G sau khi lấy hàng và tìm đường lại từ vị trí thực tế sau khi trượt. | [Commit tích hợp và 15 unit test `876ab51`][giang-astar], [commit lưu kết quả thực nghiệm A* `d9abbe2`][astar-results] |
| Giang | [#8 — MDP 04 · Mô hình chuyển trạng thái][issue-8] | Viết `build_mdp_model()` để tính xác suất, trạng thái tiếp theo, điểm thưởng và cờ kết thúc cho từng kết quả của một lệnh. | [Commit triển khai và 22 unit test `b7799e8`][giang-mdp], [PR #14][pr-14] |
| Quân | MDP 05 — Tính giá trị hành động | Viết `compute_action_value()` để tính giá trị kỳ vọng từ điểm thưởng tức thời và giá trị tương lai. Đặt giá trị tương lai bằng 0 ở nhánh đã giao hàng. | [Commit `31b001c`][quan-mdp] |
| Tiến | [#10 — MDP 06 · Tích hợp Value Iteration vào Agent][issue-10] | Tính bảng hành động theo vị trí, trạng thái mang hàng và số bước còn lại. Tích hợp bảng vào `Agent.reset()` và `Agent.act()` để chạy qua `evaluate.py`. | [Nhánh triển khai MDP 06][tien-mdp-branch] |

## 2. Tự kiểm thử

| Thành viên | Phần kiểm thử | Ca kiểm thử | Kết quả và minh chứng |
| --- | --- | --- | --- |
| Quân | `get_neighbors()` | Ô sát biên và ô cạnh tường trên bản đồ chữ nhật. | [Commit có unit test `9d4dc65`][quan-neighbors]. Kết quả chạy của nhóm chờ cập nhật. |
| Quân | `compute_action_value()` | So sánh kết quả của hàm với ca tính tay. Kiểm tra nhánh giao hàng có giá trị tương lai bằng 0. | [Commit có ca tính tay `31b001c`][quan-mdp]. Kết quả chạy của nhóm chờ cập nhật. |
| Giang | Tích hợp A* vào Agent | Agent chuyển đích từ P sang G sau khi lấy hàng và tìm đường từ vị trí quan sát được sau khi trượt. | [Commit có 15 unit test `876ab51`][giang-astar]. Kết quả chạy của nhóm chờ cập nhật. |
| Giang | `build_mdp_model()` | 22 ca kiểm thử, gồm slip bằng 0, phân bố 80/10/10, va chạm, lấy hàng, giao hàng và gộp xác suất. | [Commit có 22 unit test `b7799e8`][giang-mdp]. Kết quả chạy của nhóm chờ cập nhật. |
| Tiến | `astar()` | Đường vòng qua vật cản có độ dài khớp với đường ngắn nhất đã xác định trước. | [Commit bổ sung test `eddeaf4`][tien-astar-test]. Kết quả chạy của nhóm chờ cập nhật. |
| Tiến | Tích hợp MDP vào Agent | Agent tra bảng theo quan sát và số bước còn lại, trả về lệnh hợp lệ và chạy qua `evaluate.py`. | Chờ cập nhật kết quả và file test hoặc log. |

## 3. Kiểm thử chéo

Mỗi ca ghi riêng kết quả mong đợi, kết quả thực tế, đánh giá Đạt/Chưa đạt và minh chứng. Nếu phát hiện sai lệch, ghi kết quả lần đầu và kết quả chạy lại sau khi sửa.

### Giang kiểm thử `get_neighbors()` của Quân

[Issue kiểm thử chéo #16][issue-16]. Các ca dùng tọa độ `(hàng, cột)` từ 0. File kiểm thử là `tests/test_cross_giang.py`.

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
| Đánh giá A* baseline | Phan Thị Hương Giang | Chạy bản A* tại commit [`0c5301b`](https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/0c5301bae7f08c288c05319ccf505fde02e5ce83) trên `warehouse_a`, `warehouse_b`, `warehouse_c`, seed `0–9` mỗi bản đồ (30 lượt), slip `0.2`, tối đa 100 bước/lượt và reward mặc định. Kết quả đạt `success_rate = 100% (30/30)`, `mean_reward = 11.163`, `mean_steps = 18.37`, `mean_steps_successful = 18.37`. | [JSON](results/astar_baseline_issue22.json) · [Log](results/astar_baseline_issue22.log) |
| Đánh giá MDP | [Tên] | Commit và kết quả với cùng bản đồ, seed và slip như A* | [JSON hoặc log] |
| Thí nghiệm thay đổi điều kiện | [Tên] | Điều kiện hoặc tham số đã đổi và ảnh hưởng quan sát được | [JSON, bảng hoặc biểu đồ] |
| Phân tích lượt chạy cụ thể | [Tên] | Bản đồ, seed, slip, hành vi quan sát được và hướng cải thiện | [Log, replay hoặc mục trong slide báo cáo] |

[issue-1]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/1
[issue-2]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/2
[issue-3]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/3
[issue-8]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/8
[issue-10]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/10
[issue-16]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/16
[quan-neighbors]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/9d4dc65d7094d201d22181b502d0be888f97f218
[tien-astar]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/d0b91dc122ddd4d292a0a4f02ba856ccbdf548e4
[tien-astar-test]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/eddeaf48b9094698e8c2c86986ad454e4ae0da68
[giang-astar]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/876ab519899317cf5a697e1972772f6ac5fc4eff
[astar-results]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/d9abbe26be58c7bd4d75b06d510957050dcc55f8
[giang-mdp]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/b7799e8b262997e8095494323483231dcabb83f7
[pr-14]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/pull/14
[quan-mdp]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/31b001cff91b2a2c9dccdbc975991e1f9a621bd9
[tien-mdp-branch]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/tree/10-06-mdp-t%C3%ADch-h%E1%BB%A3p-value-iteration-v%C3%A0o-agent