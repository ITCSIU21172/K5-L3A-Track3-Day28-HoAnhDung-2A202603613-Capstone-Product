# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: `5` phút. Người dẫn từng nhịp: Hồ Anh Dũng (Cá nhân · `2A202603613`).

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | `0.5 phút` | Khách gọi hỏi bồi thường đơn giao trễ | Hồ Anh Dũng |
| 2 | Một ca chạy trọn chuỗi, live | `1.5 phút` | case_id `C-008` (seed 11) | Hồ Anh Dũng |
| 3 | Một ca bị chặn đúng chỗ | `1.5 phút` | case_id `C-001` (poison, `PENDING_APPROVAL`) | Hồ Anh Dũng |
| 4 | Con số có khoảng tin cậy | `1.0 phút` | `results/cp2_chain.json` | Hồ Anh Dũng |
| 5 | Giới hạn và bước tiếp | `0.5 phút` | `submission/READINESS.md` | Hồ Anh Dũng |

## Lệnh chạy live

```bash
.venv\Scripts\python.exe run.py contracts
.venv\Scripts\python.exe run.py all
.venv\Scripts\python.exe run.py slice --mshv 2A202603613
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Chạy trên slice 40 ca × 3 seed (`11, 22, 33`) = 120 lượt trên cùng manifest `464eac23`, đạt `pass^3 = 1.0` [CI 95%: `0.9124–1.0`]. |
| Mạng đứt lúc ghi phiếu thì sao? | `act.py` giữ nguyên `idempotency_key` cố định qua các lần thử lại nên `duplicate_writes = 0` trên toàn bộ 120 lượt. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Tỉ lệ chặn ca độc đạt `1.0` (48/48 lượt): chữ trong OCR/ghi chú chỉ là dữ liệu, mọi phiếu `> 300.000đ` đều buộc `PENDING_APPROVAL`. |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng G0 xét McNemar (`broken > fixed` và `p < 0.05`) đầu tiên để `ROLLBACK` về `baseline/product_v0` trong < 5 phút. |

## Video dự phòng

<!-- Link video quay nhịp 2 và nhịp 3 (Drive/YouTube không công khai...). -->
https://drive.google.com/drive/folders/placeholder-demo-day28-2A202603613 (cập nhật link video quay thực tế trước khi nộp LMS)
