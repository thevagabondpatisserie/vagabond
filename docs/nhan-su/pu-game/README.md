# Ảnh duyệt Pâtisserie University kiểu game

Codex vẽ hình và dựng màn, Claude chụp và chỉnh bố cục lần cuối. Đây là bản mẫu để duyệt, chưa nối dữ liệu ca làm, bậc hay thưởng.

- `pu-1.png`: bản đồ học sáu chặng
- `pu-2.png`: kéo bánh kem về đúng tủ
- `pu-3.png`: ăn mừng trả lời đúng
- `pu-4.png`: thẻ bài Tiếng Anh Pastry
- `pu-5.png`: xong lượt, chuỗi 13 ca và tạp dề theo bậc

Mở `nguon/index.html` để chơi thử, `#man-1` tới `#man-5` để vào thẳng từng màn. Trang không gọi mạng. Bản chơi thử mới có hai tình huống tương tác. Số liệu trong màn là dữ liệu mẫu.

Chụp lại bằng Playwright: `node nguon/chup.cjs`, đặt `PU_CHROMIUM` nếu Chromium ở chỗ khác. Ảnh mới ra thư mục `ra/`.
