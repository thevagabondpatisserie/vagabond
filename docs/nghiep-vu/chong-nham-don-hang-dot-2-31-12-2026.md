# Từ lên đơn tới giao bánh: còn thiếu gì, dễ nhầm ở đâu (đợt 2, 31/12/2026)

Trạng thái: ĐỀ XUẤT, chờ anh Việt chọn. Nối tiếp [đợt 1](chong-nham-don-hang-27-12-2026.md) (tám việc đã làm).
Luật giữ: chỉ nhắc, không chặn; mở rộng màn đang có, không thêm màn; tin và trang cho người nhận không có giá; hàng tặng xuất nguyên giá, giám đốc duyệt mới ghi sổ.

| # | Đang thiếu | Bằng chứng trong mã | Cách làm |
|---|---|---|---|
| D1 | Đơn tặng vẫn báo nhân viên giao hàng thu tiền: màn Tạo đơn chưa có cách trả Hàng tặng, Sales chọn tạm Tiền mặt | `hop_thu_thuan.THANH_TOAN` có ba cách; `van_don._thu_khi_giao` chỉ về 0 khi hoá đơn đã mang Hàng tặng, mà hoá đơn thường lập sau lúc giao. Tháng 12: 13 trên 15 đơn tặng có vận đơn đã giao với số phải thu khác 0 | Thêm Hàng tặng vào mục cách trả; vận đơn, tin, trang khách coi là không thu |
| D2 | Đổi tên hay số người nhận sau khi phân công thì nhân viên giao hàng không được báo, có thể gọi số cũ | `chong_nham.chup` chụp ngày, giờ, địa chỉ, món, tiền thu, lời chúc; không có người nhận | Chụp thêm tên, số người nhận; dấu "Đơn đã đổi sau khi phân công" hiện cũ và mới |
| D3 | Báo Không giao được thì không ai được chuông, dù trang khách ghi The Vagabond sẽ liên hệ | `van_don.giao_loi` chỉ ghi trạng thái và lý do; `trang_don_thuan` hứa liên hệ. Tháng 12 có 5 đơn | Chuông cho Sales trong ca, bấm mở thẳng vận đơn; thêm nút Hẹn giao lại: đổi ngày, khung giờ ở ĐƠN (không chỉ ở vận đơn, vì nhịp đồng bộ lấy lịch từ đơn), đưa vận đơn về Chờ giao, bỏ người giao, chuyến, thứ tự cũ; kiểm qua một nhịp đồng bộ |
| D4 | Nhân viên giao hàng tới nơi, người nhận nói đã trả hoặc là quà: không có nút hỏi lại, phải gọi điện | Khối nút ở `scrVdView` chỉ có Đã giao, Không giao được, Book xe | Nút Kiểm lại tiền cạnh số phải thu: chuông cho Sales trong ca, Sales sửa thì số trên vận đơn đổi |
| D5 | Bảng Đọc lại trước khi tạo đơn mới có ba câu: đơn trùng, giao gấp, thiếu bánh | `hop_thu_thuan.nhac_don` | Thêm: thẻ Quà tặng mà người nhận vẫn là người đặt; ghi là quà hay tặng mà vẫn thu tiền khi giao; giao tận nơi mà phí giao 0 và chưa bật miễn phí; ngày nhận trên thẻ khác ngày khách nhắn; khách có nhiều công ty mà máy tự lấy công ty đầu danh sách khi bật Xuất hoá đơn VAT (`htkLayCongTy(p, d.cong_ty[0])`) thì đọc lại tên công ty, mã số thuế, email |
| D6 | Lên nhầm cách trả thì phải huỷ đơn, lên lại | `sua_don_thuan.doi_khong_duoc`. Màn Đơn hàng ghi thêm được tiền đã trả (`don_erp.ghi_da_tra`) nhưng không đổi được cách trả dự định | Cho đổi khi chưa có tiền về, chưa giao, hoá đơn còn nháp; link và số phải thu đổi theo. Trang thẻ khách đã mở vẫn trả được sau khi đổi (`tao_gd` chỉ xét đơn huỷ và số còn phải trả): tiền về muộn vẫn ghi vào đơn, số thu khi giao tự giảm và người giao được báo; giao dịch đang ở cổng thì chờ kết quả rồi mới cho đổi |
| D7 | Một khách tặng nhiều nơi: mỗi người nhận lên một đơn từ đầu | Đơn chỉ có một `shipping_address` | Nút Thêm người nhận khác sau khi lên đơn: chép món, người đặt, hoá đơn; chỉ điền người nhận, địa chỉ |

Codex đã rà ngày 31/12/2026 (PR #1344): bổ sung cách làm D3, D6 và câu nhắc công ty ở D5.

## Thứ tự đề nghị
1. D1, D2: sai tiền và sai người nhận, sửa gọn.
2. D3, D4, D5: thêm một nút hay một câu nhắc trên màn đang có.
3. D6, D7: chạm tiền và nhiều đơn, làm bản riêng.
