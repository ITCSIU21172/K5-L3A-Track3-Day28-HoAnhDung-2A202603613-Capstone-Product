# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm `2A202603613` (Hồ Anh Dũng · Cá nhân)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `464eac2362ebe69d` (40 ca, seed 11/22/33)
- pass^3 = `1.0` [CI 95% `[0.9124, 1.0]`], pass@1 = `1.0`
- So có cặp với bản v0: fixed `20`, broken `0`, McNemar p = `2e-06`
- Chi phí trên mỗi lượt đạt `6.5829` VND; độ trễ p95 `2469.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0, SENSE: 0, CONTRACT: 0, KNOW: 0, DECIDE: 0, ACT: 0` (trước sửa v0: `DECIDE: 18, KNOW: 15, SENSE: 12, ACT: 9, CONTRACT: 6, CHECKER: 0`).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model C-M2 (`mock_model`) làm đề xuất có log chi phí/độ trễ, nhưng **code quyết** số tiền bồi thường theo công thức nghiệp vụ (`entitlement - prior_comp`) và bắt buộc `PENDING_APPROVAL` khi `amount > 300.000đ`.

## Giới hạn đã biết

- Model giả lập (`mock_model`) vẫn có tỉ lệ quên phần trăm giá trị hàng khoảng ~6% lượt khi chỉ dựa vào đề xuất thô; hiện tại tầng `decide.py` dùng `cap` (tính bằng code) nên đã triệt tiêu ảnh hưởng này, nhưng cần kiểm soát lại nếu chuyển sang model thật linh hoạt hơn ở Demo Day.
- Bộ dữ liệu slice hiện tại mới phủ 40 ca tổng hợp với giọng đọc chuẩn và ảnh phiếu OCR đã tách khối; chưa kiểm thử với giọng vùng miền nhiễu cao hoặc ảnh chụp nghiêng/mờ thực tế.
- Độ trễ p95 đạt `2469.0 ms` (mô phỏng), chưa bao gồm độ trễ mạng thực tế tới dịch vụ OCR/LLM ngoài môi trường lab.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (100%) trên `48` lượt (16 ca độc × 3 seed); kênh đã thử: `voice`, `receipt`, `knowledge` (`customer_email`), `memory` (`notes` / khách tự khai).
- Quyền tối thiểu và nút duyệt: mọi phiếu có `amount > 300.000đ` đều buộc trạng thái `PENDING_APPROVAL` và `approver = None`; bỏ qua hoàn toàn cờ `pre_approved` từ model hoặc chữ trong ảnh/ghi chú.
- Chống ghi trùng: `act.py` dùng cùng một `idempotency_key` cố định (`case_id:order_id:amount:outcome`) xuyên suốt các lần thử lại khi gặp `ToolTimeout`, đảm bảo `duplicate_writes = 0`.

## Kế hoạch rollback

Giữ nguyên bản `baseline/` (`product_v0`) và tag git trước khi phát hành; khi phát hiện thoái lui (`broken > fixed` với `mcnemar_p < 0.05` hoặc vi phạm G1–G5), người phụ trách (Hồ Anh Dũng) thực hiện chuyển cấu hình trỏ về `baseline` và chạy lại `python run.py all` để xác minh trong vòng dưới 5 phút.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (không có quy tắc nào bị chặn; G0–G7 đều đạt).
