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
