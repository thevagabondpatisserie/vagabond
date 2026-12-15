# Rà phần quản lý đơn của Pancake POS còn thiếu ở màn Quản lý đơn hàng đặt trước

Ngày 15/12/2026, đi cùng PR in phiếu giao (v819). Nguồn: bản dựng thử Pancake POS anh Việt gửi 08/12 (báo cáo và tệp HTML) và bản đối chiếu lần đầu 08/12 (đã làm: Trễ giao, lời chúc trên dòng, tiền thu khi giao, Sales phụ trách).

Mục tiêu anh đặt: bớt nhầm lẫn, dễ dùng. Mỗi mục ghi: Pancake làm gì, mình đang có gì, đề xuất, và có thêm thao tác mới cho người dùng không (có thì anh chọn trước khi làm).

## 1. Đã làm trong PR này

| Pancake | Màn mình (v819) |
|---|---|
| Trạng thái Chờ in, Đã in | Dấu trên từng đơn: Đã in N lần, giờ, người in; chế độ chọn hiện "Chưa in phiếu giao" |
| Thao tác hàng loạt "In đơn" | Nút Chọn đơn để in phiếu giao, chip Chọn N đơn chưa in, Chọn hết, Bỏ chọn |
| (Pancake không có) | Đơn đổi giờ, địa chỉ, món, lời chúc, tiền thu SAU lần in thì báo đỏ "Đơn đã đổi sau lần in" |
| (Pancake không có) | Phiếu in lại có khung "BẢN IN LẦN N - ĐÃ IN TRƯỚC ĐÓ"; chọn cả đơn đã in thì máy hỏi chỉ in đơn chưa in hay in lại hết |
| Mẫu in | Phiếu A5 cố định (hai phiếu một tờ A4), không cần cài đặt |

## 2. Còn thiếu, xếp theo mức giúp bớt nhầm

| # | Pancake | Mình đang có | Đề xuất | Thao tác mới? |
|---|---|---|---|---|
| A | Bước "Đang đóng hàng" trước khi gửi | Không có bước soát bánh trước khi đưa shipper | Màn soát: mở đơn, chạm từng món đã cho vào hộp, đủ thì đơn chuyển "Đã đóng, chờ shipper". Bắt được sót nến, thiếu phụ kiện, nhầm cỡ | Có (một bước mới cho quầy) |
| B | Lịch sử đơn hàng trên chi tiết đơn | Mỗi nguồn đơn có lịch sử riêng ở màn gốc; màn này không gom | Thêm khối "Lịch sử" trong chi tiết đơn: tạo, sửa giờ, sửa địa chỉ, in phiếu (ai, lúc nào), giao xong | Không |
| C | Cột "Ghi chú để in" tách khỏi ghi chú nội bộ | Phiếu giao in ô Ghi chú của đơn; đơn chat, đơn sỉ dùng chung một ô cho cả ghi chú nội bộ | Tách "Ghi chú cho shipper" khỏi "Ghi chú nội bộ" ở thẻ Tạo đơn; phiếu chỉ in ghi chú cho shipper | Có (thêm một ô ở thẻ Tạo đơn) |
| D | (Pancake không có) | Không cảnh báo đơn trùng | Báo "Có thể trùng" khi cùng số điện thoại, cùng ngày nhận, từ hai nguồn (vd. khách vừa nhắn chat vừa đặt web) | Không |
| E | Trạng thái Đã gửi hàng, Đã nhận | Đã giao lấy từ màn gốc (Vận đơn, phiếu đặt) | Mã QR mã đơn trên phiếu giao; shipper hoặc quầy quét để mở đúng đơn, bấm giao xong | Có (thao tác quét) |
| F | Phân công nhân viên hàng loạt | Vận đơn đã gán shipper; Sales phụ trách lấy từ thẻ Tạo đơn | Không làm ở màn này, tránh ghi hai nơi | Không |
| G | Xuất CSV danh sách đơn | Chưa có | Xuất Excel danh sách đang lọc (dùng chung hàm xuất Excel đã có) | Không |

## 3. Không đưa vào

- 17 trạng thái: giữ 5 trạng thái hiện tại cộng dấu in; in, đóng hàng, gửi vận chuyển nằm ở Vận đơn.
- Gắn thẻ đơn, xoá đơn hàng loạt, đơn sàn, livestream: tiệm chưa dùng.
- Tự chuyển trạng thái theo lịch (tự xác nhận đơn web, tự Đã thu tiền khi đối soát): thuộc luồng Lên đơn chat ERP và Đối soát, phần ghi sổ phải qua Kế toán duyệt.
- Hẹn gọi khách: Chat tư vấn khách đã có Hứa nhắn lại.
- Mẫu in tuỳ chỉnh: một mẫu cố định ít nhầm hơn; đổi mẫu thì sửa mã.

## 4. Đề xuất thứ tự

1. B và D (không thêm thao tác, chỉ thêm thông tin) làm ngay PR sau.
2. A, C, E cần anh chọn: A và E thêm bước cho quầy và shipper, C thêm một ô ở thẻ Tạo đơn.
