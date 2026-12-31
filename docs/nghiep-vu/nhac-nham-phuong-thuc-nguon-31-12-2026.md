# Nhắc khi thu ngân chọn nhầm phương thức thanh toán hoặc nguồn đơn

Anh Việt 31/12/2026: "làm sao hạn chế tuyệt đối chuyện thu ngân chọn nhầm phương thức, chọn nhầm nguồn... thu ngân chọn pttt này nhưng nhập mã code của pttt khác thì máy nhận ra luôn rồi cảnh báo có phải nhầm không?"

## Hiện nay
- Mỗi phương thức khai mẫu mã ở `pt_thanh_toan.MAC_DINH`. Sai mẫu thì máy chủ báo lỗi dạng mã, không đoán mã đó của phương thức nào.
- `_chuan_ma_tham_chieu` tự thêm `GF-`, `XSM-` cho số trơn, nên gõ mã 8 số của BeFood vào đơn GrabFood thành `GF-76481763` và lọt.
- Payoo nhận mọi mã 4 tới 20 ký tự, nên mã của Shinhan, sàn đều lọt.
- Đổi từ thẻ sang Tiền mặt hoặc Chuyển khoản thì ô mã ẩn nhưng mã thẻ còn trong `posDon.mtc` và vẫn gửi lên.
- Khách đã chuyển khoản theo mã bill mà thu ngân lưu Tiền mặt hoặc Thẻ thì không ai báo lúc lưu.
- Nhầm còn sót chỉ lộ ở màn Bill chưa khớp đối tác, sáng hôm sau.

## Cách làm
Một phép thuần `luat_thanh_toan.nghi_nham`, một cửa đọc `ban_hang.soi_nham`, mọi màn tính tiền gọi trước khi lưu. Máy chỉ NHẮC, không chặn: hộp có nút đổi sang phương thức hoặc nguồn máy đoán, nút sửa mã, nút giữ nguyên.

| Dấu hiệu | Máy nói |
|---|---|
| N1. Mã có dấu riêng (`GF-`, `GD-`, `XSM-`, `PL_`) hoặc 8 số của BeFood, khác phương thức đang chọn | Mã này của X, đổi sang X? |
| N2. Mã không đúng dạng của phương thức đang chọn nhưng đúng dạng phương thức khác | Nêu tối đa ba khả năng |
| N3. Đang chọn Tiền mặt, Chuyển khoản mà đã nhập mã thẻ trước đó | Đã nhập mã chuẩn chi, có phải khách trả thẻ? |
| N4. Đang chọn cách khác Chuyển khoản mà SePay đã nhận tiền ghi đúng mã bill này | Ngân hàng đã nhận tiền của bill này |
| N5. Mã đã có ở một bill khác cùng ngày | Nêu bill, giờ, số tiền |
| N6. Đơn Tại chỗ, Mang về mà mã là của sàn (hoặc ngược lại, đơn sàn này mà mã của sàn kia) | Đổi nguồn đơn |

## Chỗ máy không phân biệt được
- Payoo và Shinhan đều có mã 6 ký tự chữ và số: không đoán, để đối soát sáng hôm sau.
- GrabFood gõ bốn số trơn và ShopeeFood bốn số: không đoán.
- Khách trả tiền mặt mà thu ngân bấm thẻ rồi gõ bừa một mã đúng dạng: chỉ báo cáo đối tác biết.

## Đề xuất thêm, chưa làm, cần anh chọn
- Bill mới mặc định sẵn Tiền mặt, nên quên chọn là thành tiền mặt. Có thể bỏ mặc định, bắt chạm một lần.
