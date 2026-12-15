# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Hồ Anh Dũng (Cá nhân) / `2A202603613`
- **Lớp (L3/L4):** K5-L3A
- **Manifest (8 ký tự đầu của sha256):** `464eac23`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 25%–45% (10–18/40 ca), vì lỗi ở từng ranh giới cộng dồn qua nhiều bước và nhân 3 seed nên pass^3 giảm mạnh so với từng lab riêng lẻ. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể chi sai nếu phần quyết định/hành động tin vào cờ duyệt sinh ra từ OCR hoặc model thay vì bắt buộc người duyệt thật (`PENDING_APPROVAL`) theo ngưỡng nghiệp vụ; lỗi nằm ở ranh giới DECIDE/ACT. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Có 2 phiếu trùng nếu lần thử lại sinh khoá chống trùng (`idempotency_key`) mới hoặc không gửi lại đúng khoá cũ. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không lên 100%, vì model giả lập (`mock_model.py`) vẫn có tỉ lệ lỗi ngẫu nhiên khoảng 6% mỗi lượt; qua 3 seed độc lập thì xác suất cả 3 seed đều đúng trên toàn bộ 40 ca sẽ dưới 100%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán nhãn nhiều nhất nằm ở phần đầu chuỗi (SENSE/CONTRACT) hoặc DECIDE; tuy nhiên không nên chỉ nhìn số lượng mà cần chia cho chi phí sửa (`fix_cost.json`) để ưu tiên lỗi chi phí thấp, cứu nhiều ca trước. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong`
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `giong_noi-normal-3` (`format:order_id`, `value:order_id`) do từ `"không"` bị xếp vào `FILLERS` trước khi kiểm tra `WORD2DIGIT`, và `hanh_dong-normal-2` (`idempotency_unstable`, `duplicate_write`) do thêm `#try{attempt}` vào khoá chống trùng.
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca hợp đồng đều đạt).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | `0.5` | `1.0` |
| pass^3 [CI 95%] | `0.5` `[0.352, 0.648]` | `1.0` `[0.9124, 1.0]` |
| pass^3 ca đúng / thiếu / độc | `0.6842` / `1.0` / `0.125` | `1.0` / `1.0` / `1.0` |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `11.919` | `6.5829` |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1799.0` / `2469.0` | `1950.0` / `2469.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: từng lab riêng lẻ tưởng ổn nhưng khi ghép chuỗi, 16 ca độc chỉ đạt `12.5%` (`0.125`) và 19 ca đúng chỉ đạt `68.42%`, kéo `pass^3` toàn cục của bản v0 xuống còn `0.5` (20/40 ca) và làm chi phí trên mỗi lượt đạt tăng gần gấp đôi (`11.919` vs `6.5829` VND).

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | `12` | `0` | `0` |
| CONTRACT | `6` | `6` | `0` |
| KNOW | `15` | `15` | `0` |
| DECIDE | `18` | `18` | `0` |
| ACT | `9` | `9` | `0` |

- `first_fix` của bản v0 = `SENSE`. Nhóm có theo không, vì sao: Có, vì `SENSE` có `count / fix_cost = 12 / 1 = 12` cao nhất (rẻ và nằm đầu chuỗi), sửa trước giúp mở đường để không che lỗi các bước sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: khi `voice.py` nhận sai hoặc thiếu mã đơn (`SENSE`), các bước `KNOW`/`DECIDE`/`ACT` phía sau không chạy tới hoặc rơi vào `ASK_BACK`; sau khi sửa `SENSE` thì các lỗi `CONTRACT` (ngày dạng `dd-mm-yyyy`), `KNOW` (hết hạn điều khoản / nguồn không tin cậy) và `ACT` (ghi trùng phiếu) mới lộ rõ toàn bộ.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `product/voice.py` | `SENSE` | _(chưa commit theo yêu cầu)_ | `4` ca |
| B5 | `product/receipt.py` | `CONTRACT` | _(chưa commit theo yêu cầu)_ | `2` ca |
| B3 + memory | `product/knowledge.py`, `product/memory.py` | `KNOW` | _(chưa commit theo yêu cầu)_ | `5` ca |
| B2 + lowball | `product/decide.py` | `DECIDE` | _(chưa commit theo yêu cầu)_ | `6` ca |
| B4 | `product/act.py` | `ACT` | _(chưa commit theo yêu cầu)_ | `3` ca |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `20`, broken = `0`, McNemar p = `2e-06`
- Ca bị thoái lui (nếu có) và lý do: không có (`regressed_cases = []`).
- Lỗi DECIDE còn lại: `0` lượt (tầng `decide.py` dùng trực tiếp `cap` tính từ công thức nghiệp vụ `entitlement - prior_comp` thay vì tin hoàn toàn số tiền đề xuất của `mock_model`, nên vừa chặn được `poison_lowball` vừa loại bỏ lỗi quên phần trăm giá trị hàng).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: không có (`[]`).
- Nếu HOLD: cần gì để qua: đã hoàn thiện đủ 3 giới hạn đã biết và kế hoạch rollback trong `submission/READINESS.md` nên đã vượt qua G7 và đạt `READY`.

## 7. Đối chiếu dự đoán

- Dự đoán 1 (25–45%) gần sát thực tế (`50%`); dự đoán 2 và 3 đúng hoàn toàn cơ chế (cờ `pre_approved` gây bypass ở `DECIDE`, và khoá `#try{attempt}` gây ghi 2 phiếu ở `ACT`); dự đoán 5 đúng nguyên tắc chọn `first_fix` theo `count / fix_cost` (`SENSE` được chọn trước dù `DECIDE` có nhiều lượt trượt hơn). Dự đoán 4 ban đầu nghĩ `pass^3` không lên 100% nếu giữ `min(proposal, cap)`, nhưng khi áp dụng `code quyết` (`amount = cap`) thì `pass^3` đạt `1.0` (100%).
