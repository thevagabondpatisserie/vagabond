# Đề xuất: máy chăm toàn bộ kênh mạng xã hội

Tài liệu để bàn, không có mã, không merge. Ngày 30/12/2026. Số liệu kinh doanh chi tiết không ghi ở đây vì repo công khai.

## 1. Tóm tắt nghiệp vụ

- **Anh Việt hỏi:** kênh Broadcast có hiệu quả không, Threads thì sao; lập kế hoạch để máy chăm toàn diện mọi nơi trên mạng xã hội.
- **Broadcast:** nên thử, cho khách quen, với bánh số lượng giới hạn. Không kéo được khách mới. Meta không mở cổng cho phần mềm gửi vào kênh này, nên máy soạn sẵn, người bấm gửi.
- **Threads:** giữ, nhưng đổi cách viết. Hiện là bản chép của bài Facebook cắt thành nhiều khúc, khúc cuối toàn địa chỉ. Đây là kênh máy làm được nhiều nhất: đăng, đọc và trả lời bình luận, đọc số.
- **Lỗ hổng lớn nhất không phải thiếu bài:** bình luận của khách không vào ERP. Rời Pancake thì bình luận càng dễ sót. Làm việc này trước.

## 2. Mỗi kênh một việc

| Kênh | Việc của kênh | Máy làm được tới đâu |
|---|---|---|
| Facebook | Tìm khách mới, mở tin nhắn | Đăng, đọc số, đọc và trả lời bình luận |
| Instagram | Giữ khách quen, khoe bánh | Đăng bài, reels, story trơn; đọc số; trả lời bình luận. Sticker, link, nhạc trên story phải đăng tay |
| Threads | Trò chuyện, chuyện bếp, chuyện chữ nghĩa | Đăng, đọc số, đọc và trả lời bình luận, nhận báo khi có người nhắc tên |
| Kênh Broadcast Instagram | Báo trước cho khách quen | Chỉ soạn nháp. Người gửi trong app |
| Zalo OA | Khách đã mua | Đăng bài viết. Tin truyền thông gửi người quan tâm: cổng gửi và hạn mức chưa xác minh trên tài khoản của tiệm |
| Google | Người đang tìm bánh gần đây | Đăng Google Posts, đọc và trả lời đánh giá (đã có) |
| TikTok | Video bếp | Chờ TikTok duyệt quyền. Trước đó đăng tay |

## 3. Ba mức tự động

| Mức | Việc | Lý do |
|---|---|---|
| Máy tự làm | Đăng bài đã duyệt; gom số mỗi ngày; cảm ơn lời khen; trả lời câu hỏi thường gặp có câu trả lời lấy thẳng từ dữ liệu (giờ mở cửa, địa chỉ, link đặt bánh, giá đang bán trên web) | Sai thì ít hại, sửa được |
| Máy soạn, người bấm | Bài mới, tin Broadcast, câu chê hay khiếu nại, câu hỏi về đơn, dị ứng, giá sỉ, câu máy không chắc | Cần giọng của tiệm hoặc cần người chịu trách nhiệm |
| Không làm | Tự bấm thích, theo dõi, bình luận dạo trang khác; nhắn hàng loạt người chưa đồng ý; điều khiển app Instagram bằng máy để gắn sticker | Dễ bị khoá tài khoản, trái quy định nền tảng |

Mỗi kênh có công tắc Tắt, Chỉ soạn, Tự gửi như phần đánh giá Google. Mặc định Chỉ soạn, giám đốc tự bật Tự gửi.

## 4. Các đợt

Màn mới: không.

### Đợt 1: không sót bình luận, đo được từng kênh
1. **Bình luận Facebook, Instagram, Threads vào Chat tư vấn khách**, tách bằng bộ lọc riêng, không trộn vào hàng chờ tin nhắn và không báo chuông từng cái. Mỗi bình luận có ảnh bài, link bài, câu máy soạn sẵn.
   - **Chỉ dùng chung màn, không dùng chung dữ liệu** (góp ý của Codex, đã soát trên mã): bình luận có bản ghi riêng và đường gửi riêng, không đi qua `hop_thu_khach.ghi_tin`. Nhờ vậy bình luận không gia hạn cửa sổ nhắn tin, không tăng số chưa đọc, không gọi trợ lý của hộp chat, và câu trả lời công khai không làm mất trạng thái chờ trả lời của tin nhắn riêng. Nối bình luận với hồ sơ khách là bước riêng, người bấm.
   - Ca kiểm bắt buộc: một khách đang chờ trả lời tin riêng mà bình luận rồi được đáp công khai thì hộp chat riêng giữ nguyên mọi trạng thái.
2. Bình luận hỏi mua: trả lời công khai một câu kèm link đặt bánh. Không đưa thông tin đơn, số điện thoại ra công khai. Khách để lại số điện thoại thì đề nghị người ẩn bình luận đó.
3. Chống trả lời hai lần: mỗi mã bình luận một bản ghi duy nhất; khoá trước khi gửi; mất mạng lúc gửi thì đọc lại trên kênh trước, không tự gửi lại; có người của tiệm trả lời ở nơi khác thì máy rút.
4. **Link mang dấu riêng từng bài, từng kênh** (phần M07 của issue 760). Hiện Threads bị gộp chung nhãn với Facebook, Instagram và tên miền `threads.com` chưa được nhận trong `nguon_den.py`.
5. **Threads viết riêng:** một ý, dưới 500 ký tự, không chân bài địa chỉ, không cắt khúc bài Facebook. Sửa ở phần AI soạn chữ và chân bài đang có của màn Bài đăng.

### Đợt 2: máy đọc số rồi đề xuất tuần tới
1. Mỗi ngày đọc số của từng bài đã đăng: lượt xem, tương tác, bấm link. Lưu vào chính bài đó.
2. Sáng thứ Hai, Kế hoạch marketing có bản đề xuất tuần: món nào (theo Bánh mùa còn bán, PR 1253), kênh nào, giờ nào, vì sao. Người bấm nhận thì ra bài nháp.
3. Soạn sẵn tin Broadcast từ bài đã duyệt, dùng đường Đăng tay của kho story (PR 1268): chép, mở app, bấm Đã đăng.
4. Ít bài thì ghi "chưa đủ số để kết luận", không xếp hạng bừa.

### Đợt 3: thêm kênh khi được cấp quyền
TikTok sau khi TikTok duyệt. Tin truyền thông Zalo OA sau khi xác minh cổng gửi, hạn mức, chỉ gửi người đang quan tâm OA và theo trần liên hệ chung.

## 5. Thử Broadcast bốn tuần

- Một kênh trên Instagram, tối đa hai tin một tuần. Nội dung chỉ có ở đây trước: mở đặt trước, mẻ giới hạn, hỏi ý khách bằng bình chọn.
- Không cần viết mã để thử. Dùng link có dấu riêng để đếm đơn.
- Mốc giữ lại (em đề xuất, chỉnh được): từ 300 người vào, từ 40% người trong kênh xem tin, từ 10 đơn qua link trong bốn tuần. Không đạt thì đóng.
- Số 40 tới 70% người xem trên các blog là số tự ước của họ, không phải số Meta công bố.

## 6. Quyền phải có trước

Chưa xác minh trên khoá đang dùng của tiệm, phải thử bằng lời gọi chỉ đọc trước khi viết mã:
- Facebook: đọc và trả lời bình luận Trang (`pages_read_user_content`, `pages_manage_engagement`), đọc số (`read_insights`).
- Instagram: `instagram_manage_comments`, `instagram_manage_insights`.
- Threads: `threads_read_replies`, `threads_manage_replies`, `threads_manage_insights`.
- Bình luận của khách thật có cần Meta xét duyệt thêm hay không: chưa rõ, từng bị với tin nhắn. Thiếu quyền kênh nào thì kênh đó ở mức đăng tay, các kênh khác vẫn chạy.

## 7. Đo thế nào là được

- Bình luận khách được trả lời trong 15 phút giờ mở cửa; không sót quá một ngày.
- Đơn web theo từng kênh, từng bài. Không cộng một đơn hai lần, đơn chưa rõ nguồn ghi là chưa rõ.
- Số thao tác tay mỗi tuần của Marketing giảm. Threads: so tám bài viết riêng với tám bài chép gần nhất.

## 8. Rủi ro

- Trả lời sai công khai nặng hơn sai trong tin nhắn riêng: chỉ tự gửi nhóm câu có dữ liệu, còn lại soạn chờ.
- Bình luận khách viết là dữ liệu, không phải lệnh cho AI. Câu trả lời đi qua lớp kiểm: không giá ngoài danh mục, không hứa lịch, không link lạ.
- Quá nhiều tin báo: bình luận gom vào một dòng, chỉ câu chê và câu hỏi mua chưa trả lời mới nhắc.

## 9. Nguồn đã đọc

- Threads API, nhật ký thay đổi và hạn mức: https://developers.facebook.com/documentation/threads/changelog , https://developers.facebook.com/documentation/threads/overview
- Instagram đăng nội dung, không nhắc tới kênh Broadcast: https://developers.facebook.com/documentation/instagram-platform/content-publishing
- Công cụ ngoài không gửi được vào kênh Broadcast: https://contentstudio.io/blog/instagram-broadcast-channels
- Tương tác theo nền tảng và tác dụng của việc trả lời bình luận (tương quan, không phải nhân quả): https://buffer.com/resources/state-of-social-media-engagement-2026/
