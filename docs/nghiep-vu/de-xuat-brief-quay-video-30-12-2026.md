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

## Bổ sung 31/12/2026: nộp và duyệt video ngay trong brief

**Giám đốc hỏi:** người quay nộp thẳng video tối đa khoảng 50 MB để duyệt trong app được không, xoá nhanh cho nhẹ; hay tải lên OneDrive rồi xem từ app.

**Điều đã kiểm:**
- Frappe v16 nhận tệp theo khúc (`frappe/handler.py`, `chunk_index`), mặc định cả tệp tối đa 25 MB (`get_max_file_size`). App nay chưa nhận video ở màn brief.
- Tệp riêng tư được máy chủ web phát thẳng qua `X-Accel-Redirect`, có `Accept-Ranges`, nên xem video không nạp cả tệp qua Python.
- Tệp nằm ở ổ đĩa, trần riêng với cơ sở dữ liệu. Sao lưu hằng ngày của Frappe Cloud có gồm tệp riêng tư.
- Kết nối OneDrive hiện có là tài khoản cá nhân, muốn máy chủ đọc phải giữ đăng nhập uỷ quyền của một người. Microsoft báo bắt đầu bỏ link tải ký sẵn của SharePoint, OneDrive từ 01/04/2027 (chưa rõ có áp cho tài khoản cá nhân).

**Đề xuất:** tải thẳng vào app theo từng khúc, không qua OneDrive.
1. Chỉ brief loại Video, MP4 hoặc MOV, tối đa 50 MB một video, 3 video một lần nộp. Khúc 2 MB, rớt mạng thì gửi lại đúng khúc đó. Nặng hơn thì xuất lại 1080p hoặc dán link như cũ.
2. Máy chủ ghi nối khúc vào tệp tạm theo người và mã lượt, kiểm đúng vị trí, kiểm ruột tệp, đủ byte mới tạo File riêng tư. Quyền xem theo brief.
3. Xem ngay trong brief bằng trình phát của máy. Nút Góp ý ở giây đang dừng ghi sẵn phút giây; bấm góp ý thì video nhảy tới đúng chỗ.
4. Việc nền mỗi đêm xoá: video của bản cũ khi mọi góp ý của bản đó đã sửa ở một bản đã nộp và đã có bản sau nữa (mới đánh dấu mà chưa nộp thì vẫn giữ, vì dấu còn bỏ được), luôn chừa bản mới nhất và bản ngay trước (sửa theo góp ý của Codex); video của brief bỏ dở quá 30 ngày; video của brief đã duyệt hoặc đã huỷ quá 7 ngày; video tải lên mà quá 1 ngày không nộp; khúc tạm bỏ dở. Bản đang chờ duyệt không bao giờ tự xoá. Dòng bản nộp và góp ý giữ nguyên, ghi video đã xoá.
5. Người quay tự giữ bản gốc; màn nộp nói rõ số ngày.

**Xin Codex phản biện:** luật xoá ở mục 4 có làm mất video còn cần không; ghi nối khúc còn đường tranh chấp hay lộ tệp nào; có cách nào nhẹ hơn mà không cần thêm dịch vụ ngoài.

**Đã chốt trong #1311 cho ba góp ý trước của Codex:**
- Ghép dấu: đánh dấu đã quay chỉ sửa cảnh đích dưới khoá; sửa yêu cầu thì ghép dấu từ bản mới nhất ở máy chủ, không tin dấu trong form.
- Quyền quay: cửa ghi riêng cho người quay, chỉ khi brief ở Chờ nhận, Đang làm, Cần sửa; không mở quyền sửa yêu cầu.
- Giám đốc duyệt thẳng ở Chờ duyệt vẫn giữ. Marketing duyệt trước là đường thường, không phải bước bắt buộc.
