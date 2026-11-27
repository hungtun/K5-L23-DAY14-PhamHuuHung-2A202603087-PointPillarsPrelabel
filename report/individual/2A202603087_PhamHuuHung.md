# Báo cáo Day 14 — Phạm Hữu Hùng — 2A202603087

- Mã học viên dùng với `--student`: `087`
- `seed_tag` trong `frames_A.txt`: `82ac3100fd`

## 1. Dự đoán trước sweep (bước 5b)

Ghi **trước** khi chạy `scripts/pp_sweep.py`, rồi commit và push ngay (lịch sử commit là bằng chứng thời điểm viết). Không sửa phần này sau khi có kết quả.

- Tham số tôi nghĩ giảm công sửa nhiều nhất: score_thr (nên tăng từ 0.1 -> 0.5)
- Vì sao (nhìn ảnh BEV tập A: box thừa nhiều hay box sót nhiều?): box thừa rất nhiều, nhất là vùng ở xa và cuboid cả chính xe thu thập dữ liệu, tăng score_thr giúp giảm công xóa mà vẫn không lo về rủi ro làm mất cuboid thật

## 2. Tập A: sửa tay và tune

| Cấu hình | Xóa | Thêm | Sửa | Chi phí |
|---|---:|---:|---:|---:|
| Gốc | 58 | 5 | 1 | 22.9 |
| `best_config.json` | 11 | 11 | 1 | 14.8 |

- Tham số đã đổi trong `best_config.json`: `score_thr: 0.1 -> 0.5`, `min_points: 0 -> 10`
- Kết quả leave-one-out (dán các dòng `scripts/pp_sweep.py` in ra):
  ```text
  Leave-one-out (chọn trên các frame còn lại, chấm trên frame bỏ ra):
    s02f01: cấu hình chọn {'score_thr': '0.4', 'min_points': '10'} → 4.8 (tốt nhất có thể 2.7)
    s04f14: cấu hình chọn {'score_thr': '0.5', 'min_points': '10'} → 3.9 (tốt nhất có thể 3.3)
    s05f24: cấu hình chọn {'score_thr': '0.5', 'min_points': '10'} → 8.2 (tốt nhất có thể 7.0)
  ```
- Cấu hình có ổn định trên từng frame không? Vì sao tôi vẫn chọn (hoặc không chọn) nó: Chưa ổn định hoàn toàn vì chỉ có 3 frame: trên s04f14 và s05f24 LOO chọn score_thr=0.5, còn s02f01 lại chọn 0.4; ngoài ra s04f14 còn tăng nhẹ từ 3.3 → 3.9, dù vậy xu hướng chung vẫn nhất quán, và tổng chi phí trên Tập A vẫn giảm rõ.

## 3. Trước/sau (bước 8)

![so sánh](../../d14_087/compare/s02f01.jpg)

- `scripts/pp_compare.py` báo giảm 35% công sửa trên tập A (tổng chi phí giảm từ 22.9 xuống 14.8).
- Dự đoán ở mục 1 đúng hay sai? Giải thích bằng số box xóa/thêm/sửa: Đúng một phần: tăng score_thr từ 0.1 lên 0.5 giúp giảm box thừa từ 58 xuống 11, tiết kiệm 14.1 điểm chi phí xóa. Tuy nhiên, ngưỡng cao cũng làm tăng box bị sót từ 5 lên 11, phát sinh thêm 6 điểm chi phí. Tổng chi phí vẫn giảm 35% vì lợi ích xóa box thừa lớn hơn rủi ro bỏ sót.

## 4. Tập B

Số đo từ `scripts/pp_prelabel.py --frames d14_087/frames_B.txt --config d14_087/best_config.json --gt d14_087/ref_B.json`:

| Xóa | Thêm | Sửa | Chi phí |
|---:|---:|---:|---:|
| 48 | 19 | 13 | 39.9 |

- Loại box tốn công sửa nhất ở tập B: Vẽ thêm box bị sót là công việc tốn nhiều chi phí nhất với 19 box, chủ yếu ở Cyclist, Pedestrian, Truck và Bus. Tiếp theo là xóa box thừa với 48 box, chủ yếu ở Car và Cyclist.

## 5. Giới hạn

- Tập tune chỉ có 3 frame nên kết quả dễ bị overfit, thể hiện qua sự dao động giữa các lần đánh giá.
- Model chỉ được huấn luyện trên 3 lớp KITTI nên chưa nhận diện được Truck, Bus và còn bỏ sót nhiều Pedestrian, Cyclist.
- Công thức chi phí chỉ mang tính ước lượng, chưa phản ánh chính xác thời gian thực tế khi chỉnh sửa trên CVAT.

## 6. Phần Bonus (tùy chọn)

### 6.1 Hướng 1 — Đo thao tác sửa nhãn bằng Userscript

- Task ghi log: `D14-087-B-Bonus` (`task_id=62`, `job_id=55`, đủ 12 frame của `frames_B.txt`, tổng `142` cuboid sau khi sửa).
- File log gốc: [`d14-telemetry-job55-1795791632551.json`](../../d14_087/telemetry/d14-telemetry-job55-1795791632551.json) · Bảng tổng hợp: [`telemetry.csv`](../../d14_087/telemetry.csv).

| Metric | Giá trị | Ghi chú |
|---|---:|---|
| `canvas_clicks` | 324 | 170 click trên `cvat-canvas3d-fullsize`, 154 click trên `cvat-canvas-container` (chuột trái 247, phải 76, giữa 1) |
| `shortcut_keys` | 6 | `Meta+z`×2, `Ctrl+s`×1, `Ctrl+Meta+z`×1, `Meta+Shift+j`×1, `Meta+Alt+∆`×1 |
| `median_click_gap_ms` | 2600 ms | Khoảng tứ phân vị `[1183, 5260]` ms |
| `mean_click_dist_px` | 196 px | Trung vị `134` px, tối đa `717` px |
| `keyboard_ratio` | 0.02 | Thao tác phụ thuộc chủ yếu vào chuột |
| `active_span_s` | 2203 s | ~36,7 phút tổng phiên; loại bỏ 4 khoảng nghỉ > 60 s (`240.8 s`, `143.4 s`, `62.5 s`, `307.9 s`) còn `1376.0 s` (~22,9 phút thao tác liên tục) |

- **Đối chiếu với số xóa / thêm / sửa:** So sánh trực tiếp bản sửa trên `job 55` với `d14_087/pred_B.json` cho kết quả `50` xóa, `19` thêm, `50` sửa (tổng `119` thao tác box, chi phí `59.0`; cao hơn mức `48` xóa, `19` thêm, `13` sửa của `ref_B.json` do phiên này chỉnh kỹ lại các góc/kích thước). Tính trung bình theo phiên thực tế thu được ~`2.72` canvas click và ~`11.6 s` thao tác liên tục cho mỗi thao tác box (tỉ lệ `keyboard_ratio = 0.02` cho thấy gần như mọi thao tác xoay/kéo cạnh cuboid 3D đều làm bằng chuột).
- **Nhận xét trọng số `0.3 / 1.0 / 0.5`:** Thứ tự `xóa < sửa < thêm` phù hợp với cảm nhận thực tế (xóa chỉ cần chọn và xóa, còn thêm mới phải vẽ và căn lại cả 3 chiều trên các view chiếu). Tuy vậy hệ số `0.5` cho `sửa` có thể hơi nhẹ khi phải chỉnh cả vị trí lẫn kích thước/yaw nhiều lần.
- **Giới hạn dữ liệu:** Dữ liệu chỉ thu thập từ 1 người trên 1 phiên gộp chung cả 12 frame (chưa tách log riêng cho từng frame), có lẫn các khoảng nghỉ > 60 s, và log click/phím tắt không gắn trực tiếp với từng thao tác xóa/thêm/sửa cụ thể nên chưa thể dùng để kết luận tiết kiệm giờ công.

### 6.2 Hướng 2 — Chạy PointPillars bên trong CVAT bằng Nuclio

- Thư mục function: [`bonus/nuclio_pp_087/`](../../bonus/nuclio_pp_087/) (`function.yaml`, `main.py`, `vf_pp/`) · Script so khớp: [`bonus/compare_nuclio.py`](../../bonus/compare_nuclio.py).
- Video kiểm chứng trên CVAT 3D (`task 60`, `job 53`): [`bonus_nuclio_demo.mp4`](../../d14_087/bonus_nuclio_demo.mp4).
- **Triển khai & xử lý lỗi:** Bật CVAT kèm `components/serverless/docker-compose.serverless.yml` (Nuclio `1.16.3`) và cài `nuctl-1.16.3-darwin-arm64`. Đã xử lý 3 vấn đề thực tế để function chạy thông trên CVAT 2.81 / Apple Silicon: (1) thêm `pip download msgpack` trong `preCopy` do base image thiếu wheel `msgpack` cho `aarch64`; (2) bổ sung `spec.description` để tránh lỗi `KeyError: 'description'` ở `lambda_manager`; (3) ánh xạ `box["label"]` từ ID số (`1..5`) sang tên chuỗi qua `VF_NAMES` để CVAT không lọc bỏ kết quả. Gọi API `POST /api/lambda/requests` trên `task 60` (`threshold: 0.1`, `cleanup: true`) hoàn tất sau ~14 s và sinh `84` cuboid 3D trên `job 53`.

| Frame | Box CVAT | Box offline (`pred_A.json`) | Trùng tâm ≤ 0,5 m | Ghi chú |
|---|---:|---:|---:|---|
| `s02f01` | 28 | 30 | 27 | Lệch nhỏ do khôi phục intensity xấp xỉ từ `rgb` nén log |
| `s04f14` | 24 | 24 | 24 | Khớp hoàn toàn trong bán kính 0,5 m |
| `s05f24` | 32 | 34 | 32 | 32/32 box CVAT khớp offline |
| **Tổng** | **84** | **88** | **83** | Khớp **83/84** box CVAT (**94,3%** so với 88 box offline) |

- **Lưu ý:** Kết quả giữa CVAT Nuclio và offline không giống hệt 100% (`84` vs `88` box, `83` box trùng tâm ≤ 0,5 m) vì file PCD mà CVAT gửi sang hàm chỉ lưu mức xám nén log trong kênh `rgb`, nên khi giải mã ngược chỉ thu được giá trị intensity xấp xỉ so với file `.bin` gốc.
