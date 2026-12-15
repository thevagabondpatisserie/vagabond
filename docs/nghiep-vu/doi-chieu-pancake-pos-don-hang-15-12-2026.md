# Rà phần quản lý đơn của Pancake POS còn thiếu ở màn Quản lý đơn hàng đặt trước

Ngày 15/12/2026, đi cùng PR vẽ lại danh sách đơn (v821). Nguồn: bản dựng thử Pancake POS anh Việt gửi 08/12 (báo cáo và tệp HTML) và bản đối chiếu lần đầu 08/12 (đã làm: Trễ giao, lời chúc trên dòng, tiền thu khi giao, Sales phụ trách).

Mục tiêu anh đặt: bớt nhầm lẫn, dễ dùng. Mỗi mục ghi: Pancake làm gì, mình đang có gì, đề xuất, và có thêm thao tác mới cho người dùng không (có thì anh chọn trước khi làm).

## 1. Đã làm trong PR này, và phần anh bỏ

| Pancake | Màn mình (v821) |
|---|---|
| Dòng đơn có giờ dự kiến nhận | Thẻ đơn kiểu A: cột giờ bên trái tô màu trạng thái, đơn xếp theo giờ bắt đầu thật |
| Thanh lọc gọn | Mỗi nhóm chip là một hàng cuộn ngang, chip Chọn ngày nằm trong hàng ngày |
| Trạng thái Chờ in, Đã in, in hàng loạt | Anh Việt bỏ 15/12/2026: shipper nhận đơn trên điện thoại qua màn Vận đơn, không in phiếu |

## 2. Còn thiếu, xếp theo mức giúp bớt nhầm

| # | Pancake | Mình đang có | Đề xuất | Thao tác mới? |
|---|---|---|---|---|
| A | Bước "Đang đóng hàng" trước khi gửi | Không có bước soát bánh trước khi đưa shipper | Màn soát: mở đơn, chạm từng món đã cho vào hộp, đủ thì đơn chuyển "Đã đóng, chờ shipper". Bắt được sót nến, thiếu phụ kiện, nhầm cỡ | Có (một bước mới cho quầy) |
| B | Lịch sử đơn hàng trên chi tiết đơn | Mỗi nguồn đơn có lịch sử riêng ở màn gốc; màn này không gom | Thêm khối "Lịch sử" trong chi tiết đơn: tạo, sửa giờ, sửa địa chỉ, in phiếu (ai, lúc nào), giao xong | Không |
| C | Cột "Ghi chú để in" tách khỏi ghi chú nội bộ | Đơn chat, đơn sỉ dùng chung một ô cho ghi chú nội bộ và ghi chú cho shipper; Vận đơn hiện cả ô đó cho shipper | Tách "Ghi chú cho shipper" khỏi "Ghi chú nội bộ" ở thẻ Tạo đơn | Có (thêm một ô ở thẻ Tạo đơn) |
| D | (Pancake không có) | Không cảnh báo đơn trùng | Báo "Có thể trùng" khi cùng số điện thoại, cùng ngày nhận, từ hai nguồn (vd. khách vừa nhắn chat vừa đặt web) | Không |
| F | Phân công nhân viên hàng loạt | Vận đơn đã gán shipper; Sales phụ trách lấy từ thẻ Tạo đơn | Không làm ở màn này, tránh ghi hai nơi | Không |
| G | Xuất CSV danh sách đơn | Chưa có | Xuất Excel danh sách đang lọc (dùng chung hàm xuất Excel đã có) | Không |

## 3. Không đưa vào

- 17 trạng thái: giữ 5 trạng thái hiện tại; in, đóng hàng, gửi vận chuyển nằm ở Vận đơn.
- Gắn thẻ đơn, xoá đơn hàng loạt, đơn sàn, livestream: tiệm chưa dùng.
- Tự chuyển trạng thái theo lịch (tự xác nhận đơn web, tự Đã thu tiền khi đối soát): thuộc luồng Lên đơn chat ERP và Đối soát, phần ghi sổ phải qua Kế toán duyệt.
- Hẹn gọi khách: Chat tư vấn khách đã có Hứa nhắn lại.
- Mẫu in, in phiếu giao: không dùng, shipper xem đơn trên Vận đơn.

## 4. Đề xuất thứ tự

1. B và D (không thêm thao tác, chỉ thêm thông tin) làm ngay PR sau.
2. A, C cần anh chọn: A thêm bước soát bánh cho quầy, C thêm một ô ở thẻ Tạo đơn.
