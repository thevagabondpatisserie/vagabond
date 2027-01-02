# Đề xuất: Ra ca một chạm, nhắc đúng người, hết thói quen "ra ca rồi vào lại"

Ngày 25/12/2026. Tài liệu để bàn, chưa code. Nối tiếp PR #996 (v1038, QT-33, QT-40).

## Anh Việt hỏi
Nhìn từ lịch sử chấm công và thói quen thao tác, còn chỗ nào làm cho thuận tiện hơn; có làm được khung nhắc Ra ca trên tai thỏ (Dynamic Island) để bấm một cái là ra ca luôn không.

## Hành vi thấy được (tháng 12, số gộp, không tên người)
Từ 01/01/2027 chấm công chính thức trên app, nên thói quen ở phần mềm cũ sẽ mang nguyên sang.

1. **Muốn làm tiếp sau giờ hết ca thì phải ra ca rồi vào lại ngay.** Ở phần mềm cũ khoảng một phần tư số ngày công có thêm một lượt vào trong vòng 45 phút sau lượt ra, chín phần mười trong số đó cách nhau không quá 2 phút. Tập trung ở bếp bánh. Bảng công cũ không phân biệt được đâu là làm thêm, đâu là ca thứ hai xếp sẵn liền kề, nhưng thao tác của người làm giống nhau.
2. **Bản v1038 chưa bỏ hết thói quen này.** Ngày đầu có 5 yêu cầu tăng ca gửi lúc Ra ca. 3 người bấm một lần lúc về, đúng ý. 2 người bấm Ra ca, chọn "Đúng, tôi làm thêm", rồi 1 tới 2 phút sau vào lại để làm tiếp thêm 2 tới 3 giờ. Họ hiểu câu đó là "tôi sắp làm thêm". Vì ca đã gửi tăng ca nên không mở lại (`ca_vua_ra`, `co_tc`), phần làm tiếp thành Ca phát sinh, nằm ngoài yêu cầu tăng ca.
3. **Quên Ra ca tập trung ở giao hàng.** Phần mềm cũ: gần chín phần mười lượt của giao hàng phải sửa giờ hoặc thiếu giờ ra. Trên app khoảng hai phần ba ca giao hàng thiếu giờ ra. Chấm bằng 4G mới bật nên chưa đủ số để kết luận.
4. **Tin nhắc quên chấm chưa tới được người quên.** Hiện `nhac_quen_cham` gửi vào nhóm Zalo, không gửi riêng. Trong các ca quên Ra ca trên app, không ca nào thuộc người đã bật thông báo trên điện thoại. Khoảng một phần ba nhân viên đã bật; chưa ai nối Zalo riêng.
5. **Khối văn phòng, kho, bếp bánh mì phần lớn không có lịch,** vào làm thành Ca phát sinh. Ca phát sinh không có giờ hết ca nên không nhắc được, không hỏi làm thêm được, không tính về trễ được.
6. **Mỗi lượt Ra ca vẫn phải chụp ảnh,** kể cả khi đúng Wifi tiệm và đúng điện thoại đã duyệt. Đây là lý do chưa thể một chạm.
7. Phần lớn lượt Ra ca nằm trong khoảng 5 phút trước tới 15 phút sau giờ hết ca. Mốc nhắc hiện nay (15 phút sau giờ hết ca) là hợp lý, có thể nhắc đúng giờ hết ca cho riêng người đó.
8. Khoảng hai phần ba điện thoại chấm công là iPhone, một phần ba Android.

## Tai thỏ: làm được tới đâu
- **Khung trên tai thỏ (Live Activity) chỉ dành cho app cài đặt thật trên iPhone.** App hiện nay là trang web thêm ra màn hình chính nên không dùng được. Nguồn: [tài liệu ActivityKit của Apple](https://developer.apple.com/documentation/activitykit/displaying-live-data-with-live-activities). Mã giao diện phải nằm trong widget extension của app. Khung sống tối đa 8 giờ, trong khi ca 8 tiếng rưỡi tới 9 tiếng, nên phải bật khung gần giờ hết ca (đẩy từ máy chủ) chứ không bật từ lúc vào.
- **Thông báo có nút bấm:** Android làm được ngay trên app web hiện nay. iPhone chưa: Safari iOS không hỗ trợ `actions` trong thông báo web (dữ liệu tương thích của MDN, bản 17/12/2026). Trên iPhone chạm vào thông báo thì mở app.
- **Lỗi có sẵn cần sửa cùng:** `vagabond/www/sw.js`, `notificationclick`: app đang mở sẵn thì chỉ đưa app lên, không mở đúng màn (`duong_dan` bị bỏ qua). Ai để app mở nền bấm thông báo sẽ rơi vào màn cũ.

## Đề xuất (bản 2, sau vòng phản biện của Codex)

### Đợt 1, trước 01/01/2027 (mở rộng màn Chấm công, không màn mới)
A. **Bấm Ra ca từ đúng giờ hết ca trở đi thì hỏi "Bạn về bây giờ hay còn làm tiếp?".**
   - "Còn làm tiếp": không ghi gì, vẫn trong ca.
   - "Về bây giờ": ghi Ra ca. Dưới 30 phút (`tang_ca.TRE_TU`) chỉ có hai lựa chọn này, không hứa tăng ca.
   - Từ 30 phút: tách "Về bây giờ, có làm thêm X" và "Về bây giờ, không làm thêm". Vẫn giữ "Tôi về từ trước, quên bấm".
   - Hỏi theo lượt bấm thật, không lọc theo bộ phận hay lịch sử. Dùng lại `ccCauHoi`, `ccLoiNut`, `ccDangThem`, không dựng lại.

C. **Nhắc Ra ca riêng từng người lúc hết ca,** qua thông báo trên điện thoại, chỉ ca Đã gửi.
   - Thông báo không tự ghi giờ ngầm. Mọi đường đều đi qua app để giữ nguyên phiên đăng nhập, mã điện thoại, Wifi, vị trí và việc của ca.
   - iPhone: chạm thông báo thì mở thẳng màn Chấm công. Android: thêm nút "Ra ca" và "Còn làm tiếp".
   - Nút "Ra ca" mở app kèm mã ca. Máy chủ chỉ nhận đúng việc Ra ca của đúng ca đó: ca đã đóng, thông báo cũ hay bấm hai lần thì báo lại, không bao giờ đổi thành Vào lại hay Ca phát sinh. Vì vậy `cham` phải nhận thêm mã ca và việc cố định.
   - Sửa `sw.js` để app đang mở vẫn chuyển đúng màn.
   - Người chưa bật thông báo vẫn được nhắc qua nhóm Zalo như hiện nay. Mời bật thông báo (E) dùng lại hộp hỏi quyền có sẵn, đặt ngay sau lượt Vào ca.

G. **Có lịch để có giờ hết ca** cho khối văn phòng, kho, bếp bánh mì. Phải làm đủ, thiếu một bước là không nhắc được:
   1. bật cả hai công tắc Tự lo lịch và Lịch tự chạy của bộ phận;
   2. có một tuần mẫu đúng, chỉ người Toàn thời gian mới được lặp;
   3. tuần hiện tại đã lỡ giờ gửi thì gửi tay;
   4. kiểm từng người đã thấy ca ở trạng thái Đã gửi.

D. **Ra ca không cần chụp ảnh** khi máy chủ xác nhận địa chỉ mạng khớp điểm làm và điện thoại đã duyệt. **Anh Việt chọn.**
   - Rủi ro còn lại: đồng nghiệp ở tiệm cầm điện thoại đã mở khoá của người khác vẫn Ra ca hộ được. Hai điều kiện trên không thay được ảnh trong việc chứng minh đúng người.
   - Nếu chọn bỏ ảnh: ghi rõ trên lượt chấm là được miễn ảnh, giữ nhật ký mạng và điện thoại. Vào ca vẫn chụp. 4G, mạng lạ, điện thoại chưa duyệt, chưa đồng ý dữ liệu thì giữ nguyên luồng cũ.

### Đợt sau
B. **Đã gửi tăng ca rồi quay lại làm tiếp.** Chỉ mở lại ca khi yêu cầu còn chờ duyệt: huỷ yêu cầu cũ trong cùng giao dịch, lúc về thật gửi yêu cầu mới qua đủ các phép kiểm mức tăng ca. Không thay số phút trên yêu cầu cũ, vì người duyệt đang mở thẻ có thể duyệt số chưa xem. Yêu cầu đã duyệt thì không mở lại, màn nói rõ phải làm gì. Dùng cửa sổ sẵn có `VAO_LAI_PHUT` (120 phút). Có A thì ca này sẽ hiếm.

F. **Giao hàng:** bấm Giao xong đơn cuối sau giờ hết ca thì mời Ra ca ngay tại đó.

H. **App iPhone có khung trên tai thỏ.** Chỉ làm khi đo sau hai tuần mà người đã bật thông báo vẫn quên trên 5 phần trăm. Phím tắt, nút Action hay thẻ NFC chỉ mở nhanh app, không ghi thay app.

## Codex đã phản biện gì (25/12/2026)
| Câu | Codex | Kết luận |
|---|---|---|
| 1 | Hỏi sớm thì phải tách khỏi ngưỡng 30 phút của tăng ca | Nhận, sửa A |
| 2 | Thay số phút trên yêu cầu đang chờ là hở; đã duyệt thì không cộng thêm được | Nhận, viết lại B, dời sang đợt sau |
| 3 | Không cho thông báo gọi thẳng `cham`, vì hàm tự chọn lại việc | Nhận, C đi qua app và gắn mã ca |
| 4 | Wifi và điện thoại không chứng minh đúng người | Nhận, ghi rõ rủi ro ở D để anh Việt chọn |
| 5 | Lịch không tự lặp nếu thiếu công tắc; vài phần đã có sẵn | Nhận, viết đủ bước ở G, dùng lại phần có sẵn |
| 6 | Phím tắt, NFC chỉ là lối mở nhanh | Nhận |
| 7 | Ưu tiên A, C, G | Đồng ý |
