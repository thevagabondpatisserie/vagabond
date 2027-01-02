# Giảm đà tăng cơ sở dữ liệu, giữ gói Frappe Cloud thấp nhất

Anh Việt 02/01/2027: "phần này là phần liên quan đến chi phí và cần phải tiết kiệm", bàn với Codex. Số đo ngày 02/01/2027, chỉ đọc trên site.

## 1. Tình hình

- Frappe Cloud báo 2,85 GB trên trần 2 GB của gói 50 USD. Gói kế: 75 USD (3 GB), 100 USD (4 GB), 150 USD (6 GB), 200 USD (8 GB).
- information_schema: 2.589 MB đang dùng, 460 MB chỗ trống nằm trong tệp bảng. Lần gọn tệp tay 21/12 đưa chỗ trống về 34 MB, 12 ngày sau lại thành 460 MB.
- Dữ liệu thật tăng khoảng 20 MB một ngày (ước từ số dòng mới của 12 bảng lớn nhất, tháng cao điểm).

| Chỗ | MB | Ghi chú |
|---|---|---|
| Lịch sử sửa (Version) | 366 | 252.000 dòng |
| Sổ cái | 312 | chứng từ, không đụng |
| Hoá đơn bán và dòng món | 441 | 40.261 trên 73.000 tờ là bản nháp tạo 22/07 tới 31/07/2026 cho ngày bán 01/01 tới 30/07/2026 |
| Hoá đơn m-invoice | 177 | không đụng |
| Sổ đơn | 142 | dữ liệu đơn, không đụng |
| Hàng đợi thư | 74 tới 95 | 84 thư hồ sơ thanh toán, tệp đính kèm nằm nguyên trong thư |

## 2. Bản này làm gì

1. Lịch sử sửa bỏ cặp dòng chụp lặp NGAY LÚC GHI, bảy loại (`LOAI_GON`). Phép gọn dựa trên v619, chặt hơn sau góp ý của Codex: chỉ bỏ cặp dòng thêm/bớt y hệt cả nội dung lẫn THỨ TỰ, và dòng thuế phải trỏ tới đúng dòng món tương ứng; ghi lại số cặp. Đo trên mẫu 120 dòng mỗi nhóm, tỉ lệ bớt được:

| Nhóm | Tổng MB | Bớt được |
|---|---|---|
| Hoá đơn bán, người lưu, trước 09/2026 | 129 | 74% |
| Hoá đơn bán, máy lưu, tháng 12 | 72 | 53% |
| Hoá đơn bán, người lưu, từ 09/2026 | 26 | 47% |
| Hoá đơn mua, lịch sử dưới 200 KB | 50 | 34% tới 35% |
| Hoá đơn mua, 46 lịch sử trên 200 KB | 52 | 15% |
| Workflow | 18 | 99% |
| Van Don, máy lưu | 19 | 35% |
| BOM | 25 | 23% |
| Đơn mua | 11 | 23% |

   Ước cộng lại khoảng 200 MB.
2. Lịch sử cũ được nhịp đêm 03:20 gọn dần một lượt, cả lần lưu của NGƯỜI. Khác quyết định 28/10/2026 ("lịch sử do người sửa không đụng tới"), nên phải anh Việt chọn lại trước khi merge.
3. Lịch sử màn Nội dung web giữ 7 ngày thay vì 30: 32 lần lưu chiếm 38 MB. Cũng đổi mốc anh đã chọn.
4. Thư đã gửi quá 7 ngày: bỏ ruột tệp đính kèm, giữ tên tệp, người nhận, mã thư, nội dung. Thư còn chờ hoặc lỗi giữ nguyên để gửi lại được. Ước 65 tới 70 MB. Frappe vẫn xoá cả thư sau 30 ngày như trước.
5. 03:50 Chủ nhật gọn tệp các bảng từ 60 MB trở xuống đang giữ từ 4 MB trống. Chờ khoá tối đa 5 giây, cả lượt tối đa 4 phút.

## 3. Cố ý không làm

- Không xoá dòng lịch sử nào của chứng từ, không đụng sổ cái, kho, hoá đơn, m-invoice.
- Không bật nén bảng (ROW_FORMAT=COMPRESSED): máy chủ dùng chung của Frappe Cloud, chưa biết có cho không.
- 40.261 hoá đơn bán nháp của nửa đầu 2026 cùng dòng con ước 290 MB. Đó là dữ liệu kinh doanh cũ, chưa ghi sổ. Chưa biết báo cáo, hồ sơ khách, điểm thành viên nào còn đọc. Chỉ nêu để bàn, không đề xuất xoá trong bản này.

## 4. Điều cần phản biện

1. Gọn lúc ghi có làm mất dấu vết kiểm toán nào không? Codex chỉ ra hai chỗ, đã sửa: đổi thứ tự dòng, và thuế chuyển từ món này sang món kia.
2. Nơi nào đọc `added`, `removed` của Version mà cần đủ cặp? Đã xem: `cong_thuc.dich_version`, `gia_si._lich_su` (loại ngoài danh sách), `hang_tang.nguoi_lap`, `van_don.lich_su_gan`. Còn nơi nào sót?
3. Bỏ ruột tệp trong thư đã gửi sau 7 ngày: có đường nào gửi lại hay đọc tệp từ thư trạng thái Sent không?
4. OPTIMIZE hằng tuần trên máy chủ dùng chung: ngưỡng 60 MB và 5 giây đã đủ an toàn chưa, có đụng nhịp nào lúc 03:50 Chủ nhật không?
5. Chỗ nào còn cắt được mà rẻ hơn, nhất là nguồn SINH dữ liệu mới?
