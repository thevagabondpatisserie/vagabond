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
| N7. Chọn Chuyển khoản mà tiền về tài khoản Shinhan, hoặc ngược lại (Codex góp ý) | Đổi đúng ngân hàng, cùng phép `pt_ck.soat_tk_ck` với cửa ghi sổ |
| N6. Đơn Tại chỗ, Mang về mà mã là của sàn (hoặc ngược lại, đơn sàn này mà mã của sàn kia) | Đổi nguồn đơn |

## Các cửa đã nối (v1307)
Tính tiền (`posLuuDon`, thêm dòng nhắc dưới ô mã), hoá đơn quầy (chốt, lưu đơn, lưu phương thức, lưu thay đổi), Chi tiết đơn Sales (lưu, ghi sổ), Nhập đơn tay, chia nhiều cách trả, số dư trả trước. Mạng lỗi hoặc quá 3 giây thì cho qua.

Tránh nhắc sai: dãy số trơn chỉ kết luận khi phương thức đang chọn có mẫu riêng (Payoo nhận mọi dãy số nên im); bill chia nhiều cách có phần chuyển khoản thì không nhắc; bill đã lưu giữ nguyên mã thì không hỏi lại.

## Chỗ máy không phân biệt được
- Payoo và Shinhan đều có mã 6 ký tự chữ và số: không đoán, để đối soát sáng hôm sau.
- Khách trả tiền mặt mà thu ngân bấm thẻ rồi gõ bừa một mã đúng dạng: chỉ báo cáo đối tác biết.

## Đợt hai, cùng v1307
Anh Việt 31/12/2026 16:35: "cả quầy, cả sales, còn những chỗ nào dễ nhầm nữa em làm luôn".

Đọc 45 ngày tới 31/12/2026 (chỉ đọc): khoảng 9.700 hoá đơn, 87 bill bị huỷ, 44 bill bị đổi cách trả sau khi lưu. Phần do nhầm:

| Nhầm | Số bill | Cách làm |
|---|---|---|
| Đơn app lưu hai lần, thường do hai ca khác nhau | khoảng 18 huỷ | Nhắc ngay lúc gõ mã; cùng số tiền thì nói rõ nhiều khả năng đã lưu |
| Đơn ShopeeFood ghi thành GrabFood | 6 huỷ | Mã GrabFood luôn 3 số, ShopeeFood 4 số (đúng cho toàn bộ đơn còn hiệu lực): lệch thì nhắc, nút đổi. Nhập đơn tay không chọn sẵn GrabFood |
| Đơn GrabFood ghi thành Tại chỗ, Tiền mặt | 3 huỷ | Không chọn sẵn Tiền mặt; bấm Thu tiền mà chưa chọn thì hỏi "Khách trả bằng gì?" |
| Khách trả thẻ mà bill ghi Tiền mặt | 19 đổi | Như trên |
| Khách đã có bill tạm tính mà lập bill mới | 3 huỷ | Dò bill tạm tính cùng điểm, cùng giỏ món, cùng số tiền |

Không chọn sẵn không làm thêm thao tác cho thẻ, chuyển khoản; tiền mặt thêm một chạm. Bill 0 đồng vẫn tự ghi Tiền mặt.

Thẻ Tạo đơn, đơn VGB, vận đơn: làm ở đợt chống nhầm đơn (PR #1344), không làm ở đây.
