# Issue 758: Kiểm bánh khi lịch giao sỉ chốt muộn

- Nguồn: #758, thuộc #704; riêng với ca trả tiền muộn đã xử lý ở #743.
- Owner: Codex (Dot). Nhánh `codex/si-kiem-banh-chot-lich-tre`.
- Nền `889f4a86a43fd31690c16fc3efa58c6d03a3ec7c`. Bằng chứng theo HEAD của PR.

## Kết quả có bằng chứng

- Khi lịch được chốt, ghi ngày thao tác, không phải ngày giao hẹn. Kiểm bánh lấy mốc muộn hơn giữa lúc lịch hiện tại chốt và khi đủ tiền. Cùng lịch đã chốt thì lưu lại không thay mốc. Đơn cũ chưa có mốc đọc như trước; không sửa dữ liệu cũ.
- Ca giả: tiền đủ thứ Tư, dự kiến làm thứ Năm, khách đồng ý giao thứ Sáu vào chính thứ Sáu. Tờ hôm nay hiện Cần xử lý, không cộng vào số làm. Đổi ngày làm sang thứ Sáu thì có đúng 30 bánh một lần, ngày giao và mã đơn giữ nguyên. Không đổi phép giữ chỗ, giá, ghi tiền hoặc quyền.
- Mở HTML/CSS và JS thật của Kiểm bánh trên Chromium với API giả: 390 px Bếp đổi ngày, thấy 30 bánh một lần; 1280 px vai chỉ xem không có nút đổi. Kiểm hồi quy khung và ca Bench có kiểm cột ngày chốt trên phiếu giả; xem kết quả CI đúng HEAD trên PR.

## Còn lại

- Chưa nghiệm thu trên site thật. Không đưa thông tin khách, đơn hay thanh toán thật vào kiểm thử.
- Không sửa ca Sales đổi đi rồi quay về ngày từng được khách đồng ý, hoặc phiếu thu được nhập với ngày ghi lùi. Không đóng #704 và không tự chốt cho Bếp đã làm bánh.
- Code, CI, review, merge, migrate và nghiệm thu là những mốc riêng. Chờ rà độc lập và duyệt riêng trước merge/deploy.
