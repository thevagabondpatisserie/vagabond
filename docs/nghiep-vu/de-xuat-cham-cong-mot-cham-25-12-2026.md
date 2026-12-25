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

## Đề xuất

### Đợt 1, trước 01/01/2027 (mở rộng màn Chấm công, không màn mới)
A. **Câu hỏi lúc hết ca thêm lựa chọn đứng đầu "Chưa về, tôi còn làm tiếp".** Không ghi gì, vẫn trong ca, hiện "Đang làm thêm, khi nào về thì bấm Ra ca một lần". Câu cũ đổi thành "Tôi về bây giờ, vừa làm thêm X". Hỏi từ phút đầu sau giờ hết ca, không đợi 30 phút, vì người quen tay bấm ngay giờ hết ca.
B. **Ra ca và đã gửi tăng ca mà bấm lại trong 15 phút:** nối tiếp ca cũ. Yêu cầu tăng ca đang chờ được thay bằng số giờ lúc về thật. Yêu cầu đã duyệt thì giữ, không tự sửa.
C. **Nhắc Ra ca riêng từng người,** đúng giờ hết ca, qua thông báo trên điện thoại. Android có hai nút "Ra ca" và "Còn làm tiếp". iPhone chạm là mở thẳng màn Chấm công có sẵn nút Ra ca. Chọn "Còn làm tiếp" thì nhắc lại sau 60 phút, tối đa 3 lần. Nhóm Zalo chỉ còn nhận người vẫn chưa bấm sau 30 phút.
D. **Ra ca không cần chụp ảnh** khi đúng Wifi tiệm và đúng điện thoại đã duyệt. Vào ca vẫn chụp. Thiếu một trong hai thì vẫn chụp như cũ. Riêng giao hàng ra ca bằng 4G vẫn chụp. Cần anh Việt chọn vì đổi luật chống chấm hộ.
E. **Mời bật thông báo ngay sau lượt Vào ca,** vì đó là lúc người dùng đang cầm điện thoại. Hộp hỏi quyền ở trang chủ (v1008) đã có, dùng lại.
F. **Giao hàng: bấm Giao xong đơn cuối sau giờ hết ca thì hiện nút Ra ca ngay tại đó.** Quên thì vẫn có thẻ hỏi giờ của v1038.

### Việc cài đặt, không cần code
G. Khối văn phòng, kho, bếp bánh mì: khai lịch tuần rồi để lịch tự lặp (đã có từ v955), để có giờ hết ca.

### Đợt 2, chỉ làm nếu đợt 1 chưa đủ
H. App iPhone bọc quanh trang hiện nay, có khung trên tai thỏ và màn hình khoá, nút Ra ca gọi thẳng máy chủ. Cần tài khoản lập trình viên Apple trả phí hằng năm, Apple xét duyệt, và phải nuôi thêm một app. Đo sau hai tuần của đợt 1: nếu lượt quên Ra ca của người đã bật thông báo vẫn trên 5 phần trăm thì mới làm.

## Xin Codex phản biện
1. Mục A: hỏi ngay từ phút đầu sau giờ hết ca có làm phiền người về đúng giờ không? Có nên chỉ hỏi khi bộ phận đó hay ở lại, hoặc khi người đó từng làm thêm trong 14 ngày?
2. Mục B: nối tiếp ca và thay yêu cầu đang chờ thì có hở chỗ nào về khoá, trạng thái, mức tăng ca tháng, người duyệt đang mở màn duyệt không? Thay yêu cầu cũ hay huỷ rồi gửi mới?
3. Mục C: nút trên thông báo Android gọi Ra ca từ service worker thì kiểm phiên đăng nhập, đúng thiết bị, đúng Wifi, bấm hai lần, thông báo cũ của ca hôm trước như thế nào? Có nên bắt buộc mở app thay vì ghi ngầm?
4. Mục D: bỏ ảnh lúc Ra ca khi đúng Wifi và đúng thiết bị thì cửa chấm hộ nào còn hở, và phép bù rẻ nhất là gì?
5. Có thói quen nào suy ra được từ mục "Hành vi" mà đề xuất chưa xử lý? Có mục nào thừa, hay trùng với mã đang có?
6. Mục H: có cách nào nhẹ hơn để iPhone Ra ca một chạm (Phím tắt, nút Action, thẻ NFC ở cửa) mà vẫn giữ kiểm Wifi và thiết bị không?
7. Nếu chỉ được làm ba mục trước 01/01/2027, chọn ba mục nào?
