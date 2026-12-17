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

[Issue kiểm thử chéo #16][issue-16]. Các ca dùng tọa độ `(hàng, cột)` từ 0. Cả ba ca trong [file kiểm thử](tests/test_cross_giang.py) đều đạt. Log ghi kết quả mong đợi và thực tế của từng ca, với tổng kết `Ran 3 tests` và `OK`.

| Ca | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá | Minh chứng |
| --- | --- | --- | --- | --- | --- |
| G1 — Góc trên trái, bên phải có tường | `["S#P", "..G"]`, vị trí `(0, 0)` | `[("DOWN", (1, 0))]` | `[("DOWN", (1, 0))]` | Đạt | [Log kiểm thử][giang-cross-log] |
| G2 — Bốn phía đều là tường | `[".#.", "#S#", ".#."]`, vị trí `(1, 1)` | `[]` | `[]` | Đạt | [Log kiểm thử][giang-cross-log] |
| G3 — Giữa vùng trống | `["...", ".S.", "..."]`, vị trí `(1, 1)` | `UP` tới `(0, 1)`, `RIGHT` tới `(1, 2)`, `DOWN` tới `(2, 1)`, `LEFT` tới `(1, 0)` | `[("UP", (0, 1)), ("RIGHT", (1, 2)), ("DOWN", (2, 1)), ("LEFT", (1, 0))]` | Đạt | [Log kiểm thử][giang-cross-log] |

### Quân kiểm thử `astar()` của Tiến

[Issue kiểm thử chéo #17][issue-17]. Các ca dùng tọa độ `(hàng, cột)` từ 0. Xem [file kiểm thử](tests/test_cross_quan.py) và [log chạy lại][quan-cross-log].

| Ca | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá | Minh chứng |
| --- | --- | --- | --- | --- | --- |
| Q1 — Tìm đường vòng | `["S#G", "..."]`, từ `(0, 0)` đến `(0, 2)` | Đường ngắn nhất gồm 4 bước `DOWN`, `RIGHT`, `RIGHT`, `UP` | Trả về `['DOWN', 'RIGHT', 'RIGHT', 'UP']` (4 bước hợp lệ, tới đúng `(0, 2)`) | Đạt | `tests/test_cross_quan.py` (`test_q1_detour_around_blocked_direct_path`) |
| Q2 — Đích bị ngăn cách | `["S#G", ".#."]`, từ `(0, 0)` đến `(0, 2)` | `None` | `None` | Đạt | `tests/test_cross_quan.py` (`test_q2_blocked_target_returns_none`) |
| Q3 — Đã ở đích | `["S#G", "..."]`, điểm đầu và đích đều là `(0, 0)` | `[]` | `[]` | Đạt | `tests/test_cross_quan.py` (`test_q3_same_start_and_target_returns_empty_list`) |

### Tiến kiểm thử `build_mdp_model()` của Giang

[Issue kiểm thử chéo #18][issue-18] kiểm tra phần triển khai [#8][issue-8]. Dùng bản đồ tự dựng `["......", ".P....", "...S..", ".G....", "......"]`, P ở `(1, 1)`, G ở `(3, 1)` và điểm thưởng mặc định. Tọa độ `(hàng, cột)` bắt đầu từ 0. Xem [file kiểm thử](tests/test_cross_tien.py) và [log chạy test][tien-cross-log].

Trong T1–T4, lệnh `UP` từ `(2, 3, False)` có thể đi thẳng tới `(1, 3, False)`, lệch trái tới `(2, 2, False)` hoặc lệch phải tới `(2, 4, False)`. Đi thẳng và lệch trái đưa robot gần P hơn một ô (`+0.05`), còn lệch phải đưa robot xa P hơn một ô (`-0.25`). Cả ba hướng đều chưa kết thúc. Bảng ghi xác suất theo thứ tự thẳng/trái/phải và số nhánh thực sự xuất hiện.

Trong T5–T9, mỗi kết quả được ghi theo dạng `(xác suất, trạng thái tiếp theo, điểm thưởng, đã giao hàng xong)`. Hai hướng bị chặn ở T5 có xác suất `0.10` mỗi hướng và cùng chịu phạt `-0.10 - 0.50 = -0.60`. Bước lấy hàng ở T6 được `-0.10 + 2.00 = 1.90`. Bước giao hàng ở T7 được `-0.10 + 10.00 + 0.15 = 10.05`. Khi chưa có hàng, ô G được tính điểm theo khoảng cách đến P. T8 tiến gần P một ô và T9 đi xa P một ô.

| Ca | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá | Minh chứng |
| --- | --- | --- | --- | --- | --- |
| T1 — Ô trống | `(2, 3, False)`, `UP`, slip `0` | `100% / 0% / 0%`, 1 nhánh | `100% / 0% / 0%`, 1 nhánh | Đạt | [Log][tien-cross-log] |
| T2 — Ô trống | `(2, 3, False)`, `UP`, slip `0.2` | `80% / 10% / 10%`, 3 nhánh | `80% / 10% / 10%`, 3 nhánh | Đạt | [Log][tien-cross-log] |
| T3 — Ô trống | `(2, 3, False)`, `UP`, slip `0.4` | `60% / 20% / 20%`, 3 nhánh | `60% / 20% / 20%`, 3 nhánh | Đạt | [Log][tien-cross-log] |
| T4 — Ô trống | `(2, 3, False)`, `UP`, slip `1` | `0% / 50% / 50%`, 2 nhánh | `0% / 50% / 50%`, 2 nhánh | Đạt | [Log][tien-cross-log] |
| T5 — Gộp va chạm | `(2, 3, False)`, `UP`, slip `0.2`, hàng chứa S đổi thành `..#S#.` | Đúng 2 nhánh `(0.80, (1, 3, False), 0.05, False)` và `(0.20, (2, 3, False), -0.60, False)` | Đúng 2 nhánh `(0.80, (1, 3, False), 0.05, False)` và `(0.20, (2, 3, False), -0.60, False)` | Đạt | [Log][tien-cross-log] |
| T6 — Lấy hàng lần đầu | `(1, 2, False)`, `LEFT`, slip `0` | `(1.0, (1, 1, True), 1.90, False)` | `(1.0, (1, 1, True), 1.90, False)` | Đạt | [Log][tien-cross-log] |
| T7 — Giao hàng | `(3, 2, True)`, `LEFT`, slip `0` | `(1.0, (3, 1, True), 10.05, True)` | `(1.0, (3, 1, True), 10.05, True)` | Đạt | [Log][tien-cross-log] |
| T8 — Vào G khi chưa có hàng, gần P hơn | `(3, 2, False)`, `LEFT`, slip `0` | `(1.0, (3, 1, False), 0.05, False)` | `(1.0, (3, 1, False), 0.05, False)` | Đạt | [Log][tien-cross-log] |
| T9 — Vào G khi chưa có hàng, xa P hơn | `(2, 1, False)`, `DOWN`, slip `0` | `(1.0, (3, 1, False), -0.25, False)` | `(1.0, (3, 1, False), -0.25, False)` | Đạt | [Log][tien-cross-log] |

## 4. Thực nghiệm và phân tích

Ghi người trực tiếp thực hiện, phiên bản code đã chạy, cấu hình và đường dẫn tới kết quả. Các chỉ số cần lưu gồm tỷ lệ thành công, reward trung bình, số bước trung bình trên mọi lượt và số bước trung bình trên các lượt thành công.

| Công việc | Người thực hiện | Nội dung cần ghi | Minh chứng |
| --- | --- | --- | --- |
| Đánh giá A* baseline | Phan Thị Hương Giang | Chạy bản A* tại commit [`0c5301b`](https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/0c5301bae7f08c288c05319ccf505fde02e5ce83) trên `warehouse_a`, `warehouse_b`, `warehouse_c`, seed `0–9` mỗi bản đồ (30 lượt), slip `0.2`, tối đa 100 bước/lượt và reward mặc định. Kết quả đạt `success_rate = 100% (30/30)`, `mean_reward = 11.163`, `mean_steps = 18.37`, `mean_steps_successful = 18.37`. | [JSON](results/astar_baseline_issue22.json) · [Log](results/astar_baseline_issue22.log) |
| [Đánh giá MDP][issue-23] | Đặng Trần Tiến (phụ trách), Codex (chạy) | Chạy commit [`4b29e8e`](https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/4b29e8eddb3ea8f488efc8caf112cf1dd4bb98ed) trên cùng 3 bản đồ và seed `0–9` của A* (30 lượt), slip `0.2`, tối đa 100 bước mỗi lượt và reward mặc định. | [JSON](results/mdp_issue23.json) · [Log và lệnh chạy](results/mdp_issue23.log) |
| Thí nghiệm thay đổi điều kiện (#24) | Trần Lê Quân | Đánh giá A* (commit [`0c5301b`](https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/0c5301bae7f08c288c05319ccf505fde02e5ce83)) và MDP (commit [`4b29e8e`](https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/4b29e8eddb3ea8f488efc8caf112cf1dd4bb98ed)) trên `warehouse_a`, `warehouse_b`, `warehouse_c`, seed `0–9` (30 lượt/mức), tối đa 100 bước, reward mặc định với `slip` ở 3 mức `0`, `0.2` (tái sử dụng từ #22, #23) và `0.4`. Khi `slip` tăng từ `0` lên `0.4`, `success_rate` giữ `100%` nhưng `mean_steps` tăng hơn gấp đôi (`14.00 → 28.43` với A*, `14.00 → 29.17` với MDP) và `mean_reward` giảm mạnh (`12.550 → 8.057` với A*, `12.550 → 7.950` với MDP). | [A* slip 0](results/astar_slip0_issue24.json) · [A* slip 0.2](results/astar_baseline_issue22.json) · [A* slip 0.4](results/astar_slip04_issue24.json) · [MDP slip 0](results/mdp_slip0_issue24.json) · [MDP slip 0.2](results/mdp_issue23.json) · [MDP slip 0.4](results/mdp_slip04_issue24.json) |
| Phân tích lượt chạy cụ thể (#25) | Phan Thị Hương Giang | Tái hiện A* tại commit [`0c5301b`](https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/0c5301bae7f08c288c05319ccf505fde02e5ce83) trên `warehouse_b`, seed `4`, slip `0.2`, tối đa 100 bước và reward mặc định. Giao hàng thành công sau 23 bước, tổng reward 9.8. Ở bước 18–19, robot chọn `DOWN` nhưng đứng nguyên tại `(6, 7)` và nhận `−0.60` mỗi bước. Đề xuất dùng MDP để xét xác suất trượt và điểm phạt va chạm khi chọn hành động. | [Replay JSON](results/astar_replay_warehouse_b_seed4.json) · [Ảnh bước 19](results/astar_b_seed4_step19.png) · [Ảnh kết quả cuối](results/astar_b_seed4_final.png) |

### So sánh A* và MDP ở slip 0.2

| Chỉ số | A* baseline | MDP |
| --- | ---: | ---: |
| Tỷ lệ thành công | 100% (30/30) | 100% (30/30) |
| Reward trung bình | 11.163 | 11.317 |
| Số bước trung bình trên mọi lượt | 18.37 | 18.33 |
| Số bước trung bình trên các lượt thành công | 18.37 | 18.33 |

Cả hai giao hàng thành công ở cả 30 lượt. MDP có reward trung bình cao hơn 0.154 và dùng tổng cộng 550 bước so với 551 của A*. Số bước thay đổi theo bản đồ. MDP dùng thêm 2 bước trên `warehouse_a` và giảm lần lượt 1 và 2 bước trên `warehouse_b` và `warehouse_c`. Các kết quả áp dụng cho bộ bản đồ và seed ở slip 0.2.

### Ảnh hưởng của xác suất trượt (`slip`) đến A* và MDP (#24)

| Mức `slip` | Thuật toán | Tỷ lệ thành công (`success_rate`) | Reward trung bình (`mean_reward`) | Số bước TB mọi lượt (`mean_steps`) | Số bước TB lượt thành công (`mean_steps_successful`) |
| :---: | --- | ---: | ---: | ---: | ---: |
| 0.0 | A* (`0c5301b`) | 100.0% (30/30) | 12.550 | 14.00 | 14.00 |
| 0.0 | MDP (`4b29e8e`) | 100.0% (30/30) | 12.550 | 14.00 | 14.00 |
| 0.2 | A* (`0c5301b`) | 100.0% (30/30) | 11.163 | 18.37 | 18.37 |
| 0.2 | MDP (`4b29e8e`) | 100.0% (30/30) | 11.317 | 18.33 | 18.33 |
| 0.4 | A* (`0c5301b`) | 100.0% (30/30) | 8.057 | 28.43 | 28.43 |
| 0.4 | MDP (`4b29e8e`) | 100.0% (30/30) | 7.950 | 29.17 | 29.17 |

Khi `slip` tăng từ `0` lên `0.4`, cả hai thuật toán đều giữ tỷ lệ thành công 100% nhưng `mean_steps` tăng hơn gấp đôi và `mean_reward` giảm gần 4.6 điểm do robot bị lệch hướng nhiều lần. Ở `slip = 0`, hai thuật toán đạt kết quả bằng nhau (`12.550` reward, `14.00` bước). Ở `slip = 0.2`, MDP nhỉnh hơn A* (`11.317` so với `11.163`) nhờ tránh hành lang hẹp dễ va chạm tường. Ở `slip = 0.4`, đường đi vòng an toàn của MDP dài hơn khiến robot chịu thêm nhiều lần trượt trên đường đi, làm `mean_steps` cao hơn A* `0.74` bước (`29.17` so với `28.43`) và `mean_reward` thấp hơn `0.107`.

[issue-1]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/1
[issue-2]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/2
[issue-3]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/3
[issue-8]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/8
[issue-10]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/10
[issue-16]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/16
[issue-17]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/17
[issue-18]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/18
[issue-23]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/23
[issue-24]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/issues/24
[tien-cross-log]: results/issue-18-cross-tien.txt
[quan-neighbors]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/9d4dc65d7094d201d22181b502d0be888f97f218
[tien-astar]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/d0b91dc122ddd4d292a0a4f02ba856ccbdf548e4
[tien-astar-test]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/eddeaf48b9094698e8c2c86986ad454e4ae0da68
[giang-astar]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/876ab519899317cf5a697e1972772f6ac5fc4eff
[astar-results]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/d9abbe26be58c7bd4d75b06d510957050dcc55f8
[giang-mdp]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/b7799e8b262997e8095494323483231dcabb83f7
[pr-14]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/pull/14
[quan-mdp]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/commit/31b001cff91b2a2c9dccdbc975991e1f9a621bd9
[tien-mdp-branch]: https://github.com/Phanthihuonggiang-24022644/smart-warehouse-ai/tree/10-06-mdp-t%C3%ADch-h%E1%BB%A3p-value-iteration-v%C3%A0o-agent
[giang-cross-log]: results/cross_giang.txt
[quan-cross-log]: results/cross_quan.txt
