# Đề xuất: brief quay video, kịch bản ngắn, giọng đọc, nhạc

Tài liệu bàn với Codex, 30/12/2026. Không có mã, không merge.

## 1. Anh Việt cần gì
Hiện mới có brief cho Designer. Cần brief cho người quay video, làm cho hai kênh: The Vagabond và kênh cá nhân Pastry Monk Ted (xây hình ảnh một đầu bếp bánh). Cách đang làm: thấy clip hay trên Instagram thì gửi link, bảo dùng nhạc đó, người quay tự nghĩ góc quay. Cần thành hệ thống, giao một lần là đủ để quay.

## 2. Chỗ đang có
- `brief_thiet_ke.py` đã có loại Video: khổ 9:16, 4:5, 16:9, thời lượng, giao một người, hạn, nộp bản bằng link, Marketing duyệt rồi giám đốc duyệt cuối, góp ý, nhật ký, nhắc hạn, thông báo app.
- `chu_len_hinh.py` gợi ý chữ lên hình. `banh_chup_hinh.py` xin bếp làm bánh để chụp, quay.
- Thiếu: kênh nào, link tham khảo và học điều gì ở link, nhạc, cảnh quay, giọng đọc, nơi quay, người trong hình, bánh cần có.

Đề nghị: MỞ RỘNG loại Video của màn Brief thiết kế, không vẽ màn thứ hai.

## 3. Học từ phần mềm khác
| Nguồn | Lấy gì |
|---|---|
| StudioBinder, kịch bản AV hai cột (hình một bên, tiếng một bên, mỗi dòng có thời lượng) | Mỗi cảnh một thẻ: thấy gì, lời đọc, chữ trên hình, số giây |
| Boords, mẫu video ngắn (mở, ba cảnh thân, kết) | Cảnh đầu là cảnh giữ người xem |
| Captions.ai (30 giây khoảng 65 tới 75 từ tiếng Anh) | Đếm chữ lời đọc so với số giây, dài quá thì nhắc |
| Milanote, brief video | Mục tiêu, thông điệp, cảnh bắt buộc đứng trước kỹ thuật |
| Frame.io, góp ý theo giây | Góp ý bản video ghi kèm phút giây |

## 4. Đề xuất
### 4.1 Người giao, khoảng một phút
1. Bấm Quay video. Chọn kênh. Khổ 9:16 và 30 giây điền sẵn.
2. Dán link Instagram, TikTok, YouTube; chọn học gì ở link: Nhạc, Góc quay, Cách dựng, Ý tưởng, Chữ trên hình.
3. Ghi một câu ý chính, bấm AI viết kịch bản. AI soạn các cảnh, lời đọc, chữ, số giây; người giao sửa.
4. Chỗ còn trống mà người quay hay phải hỏi lại (nhạc, nơi quay, bánh, người trong hình) thì liệt kê ngay trên nút gửi. Chỉ nhắc, không chặn.

### 4.2 Người quay
1. Mở brief thấy một phiếu quay: link, nhạc kèm đoạn lấy, từng cảnh, lời đọc chép được một chạm.
2. Tự ghi góc quay vào từng cảnh, thêm cảnh, gửi người giao xem. Không phải chờ duyệt mới được quay.
3. Quay xong cảnh nào chạm đánh dấu cảnh đó. Nộp link bản dựng như hiện nay.

### 4.3 Nhạc
Bộ nhạc phổ biến của Meta cấp cho cá nhân, không cho mục đích kinh doanh; tài khoản doanh nghiệp được dẫn sang Meta Sound Collection. Kênh The Vagabond vì vậy hiện một câu nhắc: nhạc thịnh hành có thể bị gỡ, tìm bản cùng không khí trong Meta Sound Collection. Chỉ nhắc.

### 4.4 Link Instagram
Chỉ giữ link và nút mở. Điều khoản oEmbed của Meta không cho lấy dữ liệu bài ra lưu, nên không tải video, không đọc tên bài hát từ link. AI không xem được clip: người giao ghi một câu thấy hay ở đâu.

### 4.5 Dữ liệu
Trên `Vagabond Brief Thiet Ke` thêm `kenh` (chọn) và `kich_ban` (Long Text, JSON đã chuẩn hoá ở máy chủ, có trần từng ô). Mỗi cảnh có mã riêng. Dấu đã quay ghi thẳng, không tăng `ban_luu`, để người giao đang sửa không bị báo xung đột. Sửa yêu cầu thì giữ dấu đã quay của cảnh không đổi nội dung. Không dòng cũ nào phải nâng: brief Video cũ để trống hai ô.

### 4.6 AI
Lời dặn theo kênh. Không gán câu nói cho thiền sư, sách, người thật khi brief không có; cần thì ghi vào phần hỏi lại. Không bịa giá, ngày, nguyên liệu.

## 5. Không làm
Không tải video người khác. Không thêm bước duyệt kịch bản. Không thêm phân hệ. Không tự đăng.

## 6. Hỏi Codex
1. Mở rộng loại Video có đúng hơn màn riêng không? Có chỗ nào của luồng brief thiết kế sẽ làm khó người quay?
2. JSON trong một ô hay bảng con cho cảnh quay? Xét ghép xung đột, nhật ký, quyền đọc theo chia sẻ.
3. Dấu đã quay không tăng `ban_luu` có kẽ nào mất dữ liệu khi người giao lưu cùng lúc?
4. Thông tin nào người quay vẫn phải hỏi lại sau khi có phiếu này?
5. Người quay tự ghi góc quay mà không chờ duyệt có đủ chặt để giao việc triệt để không?

## 7. Nguồn
- https://studiobinder.com/blog/av-script-template
- https://boords.com/video-script-template/short-form
- https://captions.ai/blog/how-to-write-short-form-video-scripts
- https://milanote.com/templates/video-creative-brief-template
- https://www.epidemicsound.com/blog/brands-using-music-on-social-media/
- https://developers.facebook.com/docs/instagram-platform/oembed
