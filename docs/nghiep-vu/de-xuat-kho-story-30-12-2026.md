# Đề xuất: kho story dùng lại được, máy gợi ý từ kho

Tài liệu để bàn, không có mã, không merge. Ngày 30/12/2026.

## 1. Tóm tắt nghiệp vụ

- **Anh Việt hỏi:** story làm xong chuyển đi đăng bằng cách nào; có nên lập một kho ảnh story để sau này xào lại; máy tự gợi ý từ kho; cách này đã tối ưu nhất chưa.
- **Trả lời ngắn:** nên có kho, nhưng không dựng kho mới. Màn Bài đăng mạng xã hội đã giữ được story. Chỗ thiếu là ba điều: tìm lại story đã đăng, bấm một lần ra bản nháp mới, và biết story đó nói về món nào, dùng được tới ngày nào.
- **Điều kho ảnh đơn thuần không giải quyết:** story cũ có chữ in sẵn (ngày nhận, quà tặng, giá). Dùng lại nguyên hình thì dễ đăng nhầm ưu đãi đã hết. Vì vậy máy phải biết hạn dùng trước khi gợi ý.

## 2. Hiện có gì

| Chỗ | Đang làm được | Còn thiếu |
|---|---|---|
| Bài đăng mạng xã hội, Kiểu bài Story | Tải hình 9:16, hẹn giờ, duyệt, tự lên Facebook và Instagram khi kênh đang nối. Kênh chưa nối thì có nút "Chép và mở app" trên điện thoại | Không gắn được sticker, link, nhạc khi tự đăng. Kênh đã nối thì chưa có cách chọn đăng tay riêng cho một story |
| Phân đoạn Bản thảo, sổ chủ đề, gắn sao | Có sẵn chủ đề "Content cho Story", thẻ, gắn sao "bản hay dùng lại" | Chỉ hiện bài Nháp, Chờ duyệt chưa hẹn giờ (`_ban_thao`). Story đăng xong là biến khỏi kho |
| OneDrive, thư mục story thành phẩm | Khoảng 50 story designer đã làm, tên tệp theo món và dịp | Không biết đã đăng lúc nào, còn hợp không, món còn bán không |
| Kế hoạch marketing, khối Bánh mùa còn bán (PR #1253, chưa merge) | Nhãn món nào nên đăng, khoan đăng, nút Soạn bài nháp | Chỉ có bánh mùa, chưa nối với story đã làm |

## 3. Bốn cách đã cân nhắc

| Cách | Được | Mất |
|---|---|---|
| A. Chỉ dùng thư mục OneDrive | Không viết mã | Người phải nhớ món nào còn, story nào đã đăng, ưu đãi nào hết. Máy không gợi ý được |
| B. Màn kho story mới | Đẹp, riêng | Trùng việc với Bài đăng, thêm một màn phải nhớ |
| **C. Mở rộng Bài đăng (khuyên chọn)** | Một chỗ từ lúc soạn, đăng tới dùng lại. Lịch sử đăng có sẵn | Phải thêm vài ô và một nút |
| D. App tự vẽ story theo khuôn | Ra hình nhanh | Tốn công nhất, hình dễ giống nhau, chữ dễ đè bánh. Để sau, khi kho đã có người dùng thật |

## 4. Hướng đề nghị (cách C)

Màn mới: không. Mọi thứ nằm trong Bài đăng mạng xã hội và Kế hoạch marketing.

### 4.1 Kho là chính các bài Kiểu Story
- Trong phân đoạn Bản thảo, khi đang mở chủ đề "Content cho Story" thì có thêm lựa chọn "Đã đăng", hiện story đã lên kênh, mới nhất trước.
- OneDrive vẫn giữ hình gốc và tệp designer. Story cũ còn hợp thì đưa vào app một lần, máy điền trước món theo tên tệp, Marketing soát.

### 4.2 Hai ô thêm vào bài Story
- **Món trong hình:** chọn từ danh mục, có tìm, chọn được nhiều món. Không gõ tay. Story không về món nào (hậu trường, không gian) thì để trống và chọn "Không gắn món".
- **Hạn dùng lại:** ba trạng thái tách rời, mặc định là "Chưa kiểm". Marketing nhìn hình rồi chọn "Dùng tới ngày" (kèm ngày) hoặc "Dùng quanh năm". Story chưa kiểm vẫn soạn, duyệt, đăng bình thường, chỉ không được máy gợi ý. Lý do: ngày và ưu đãi thường chỉ nằm trên hình, Nội dung gốc của Story hay để trống, nên máy không đoán hạn từ chữ (góp ý của Codex).

### 4.3 Nút Dùng lại
- Bấm trên story đã đăng thì ra một bài nháp mới: chép hình, món, chủ đề, hạn dùng. Không chép giờ hẹn, người duyệt, trạng thái kênh. Hình được chép thành tệp riêng của bài mới, để xoá bài cũ không làm mất hình bài mới.
- Bài nháp ghi nguồn từ story nào, để đếm story đã dùng mấy lần và cách lần trước bao lâu.
- Vẫn phải duyệt như thường. Máy không tự đăng.

### 4.4 Máy gợi ý
Đặt ngay trong khối "Bánh mùa còn bán" của Kế hoạch marketing: món nào có story dùng được thì hiện thêm nút "Dùng story đã có" cạnh "Soạn bài nháp". Tối đa ba gợi ý một ngày.

Loại trước, rồi mới xếp hạng. Tính bằng luật cố định, không dùng AI:
1. Loại: hạn dùng lại chưa kiểm, quá ngày dùng, chưa khai món mà cũng chưa chọn "Không gắn món", món ngưng bán, món đang tắt trên web, món có nhãn khoan đăng, story đã lên trong 21 ngày gần nhất. Hình có nhiều món thì chỉ cần một món bị loại là loại cả story.
2. Cộng điểm: món đang thừa so với nhịp bán; món thuộc dịp sắp tới trong Kế hoạch marketing; lâu chưa đăng.
3. Trừ điểm: trùng kiểu vẽ hoặc trùng món với hai story gần nhất.
4. Mỗi gợi ý ghi một câu vì sao, ví dụ "Còn nhiều, 26 ngày chưa đăng".
5. Không có story nào qua vòng loại thì nói rõ là chưa có, và mời giao brief thiết kế cho Designer. Không lấy tạm story không hợp.

### 4.5 Story cần sticker, link, nhạc
- Thêm công tắc "Đăng tay để gắn sticker" trên bài Story. Bật thì hệ thống không tự đăng dù kênh đang nối (hiện nay kênh đã nối là tự đăng, không có đường chọn khác); tới giờ báo đúng người phụ trách, mở thẳng bài, có nút "Chép và mở app".
- Chế độ đăng tay phải được kiểm ở đủ bốn chỗ (góp ý của Codex, đã soát trên mã): lúc duyệt (`duyet` đặt `tu_dong`), nút cho hệ thống đăng trên màn (`bdViecDangTay`), máy chủ (`thu_lai`, đang đặt lại `tu_dong = 1` rồi xếp hàng đăng) và lượt đăng nền. Đổi công tắc chỉ khi bài còn Nháp hoặc sau khi Trả về nháp; không đổi khi kênh Đang đăng. Đợt làm mã phải có ca kiểm khẳng định story đăng tay không bao giờ được hệ thống đăng.
- Kèm ô "Link cần gắn" để người đăng chép một chạm. Máy điền sẵn link trang món nếu có.

## 5. Mười kiểu vẽ

Chữ nấp sau bánh, khung tranh bảo tàng, bảng thực đơn, cận cảnh tràn khung, ngày lớn, ngoài và trong, chọn một trong hai, hậu trường chữ dọc, sơ đồ từng lớp, hoạ tiết lặp. Hình do Claude hoặc designer dựng ngoài app rồi tải lên. Tên kiểu ghi bằng thẻ có sẵn (ví dụ #kieu-ngay-lon), không thêm danh mục mới.

## 6. Làm theo đợt

- **Đợt 0, không viết mã:** từ nay story nào cũng vào Bài đăng, chủ đề Content cho Story. Đưa 10 tới 15 story cũ còn hợp vào dạng bản thảo gắn sao. Story cần sticker thì chưa duyệt trong app ở đợt này, vì kênh đang nối sẽ tự đăng. Hai tuần đầu đếm có ai dùng thật.
- **Đợt 1:** 4.1, 4.2, 4.3, 4.5.
- **Đợt 2:** 4.4, sau khi #1253 đã lên site và số bánh mùa đã được đếm.
- **Đợt 3, chỉ khi có số chứng minh:** app tự vẽ theo khuôn.

Đo sau một tháng: số story đăng mỗi tuần, tỉ lệ dùng lại, số lần đăng món đã hết (phải bằng 0).

## 7. Câu hỏi cho Codex

1. Có chỗ nào trong mã đã làm được 4.1 tới 4.5 mà tài liệu này ghi là thiếu không?
2. Dùng lại story: nên tạo bản ghi File mới trỏ cùng tệp hay chép tệp? `them_anh` đang đòi tệp gắn với đúng bài. Xoá bài cũ có làm mất hình bài mới không?
3. "Lần đăng gần nhất" nên lấy từ đâu để đúng cả bài đăng tay, bài đăng một kênh, bài đã xoá khỏi kênh?
4. Luật loại ở 4.4 (đã trả lời một phần: hạn chưa kiểm) còn lọt trường hợp nào khiến máy gợi ý món đã hết hoặc ưu đãi hết hạn?
5. Công tắc đăng tay ở 4.5 chạm luồng xếp hàng tự đăng ở đâu, có nguy cơ vừa tự đăng vừa đăng tay không?
6. Có cách nhỏ hơn mà vẫn đạt mục tiêu không? Nếu chỉ được làm một việc thì là việc nào?
