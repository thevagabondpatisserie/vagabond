# Đề xuất: máy duyệt đơn nhân sự là chính (30/12/2026)

Anh Việt 30/12/2026: "bàn với codex luôn đi để làm sao hạn chế đơn người duyệt. Máy duyệt là chính. Như kiểu đi làm phải đủ 8
tiếng,... còn điều kiện gì nữa thì em học từ mớ đơn và hành vi của nhân sự để nêu lên".

Trạng thái: ĐỀ XUẤT, bản 2, đã sửa theo năm góp ý của Codex. Quên Ra ca anh Việt đã chốt; tăng ca theo điều kiện bản 2 anh đã đồng ý ngày
30/12/2026; đi muộn, đổi điện thoại viết theo ngưỡng đề nghị. Mã làm ở PR riêng.

## 1. Số liệu đọc trên site (03/12 tới sáng 30/12/2026, chỉ số gộp)

- 207 đơn. Người duyệt chỉ từ chối 1 đơn, là đơn thử. Bước người duyệt gần như không lọc được gì, chỉ làm đơn chờ lâu.
- Xác nhận lượt chấm 85 đơn: 21 đơn do tắt mục đồng ý (từ v1101 không còn phát sinh); phần lớn còn lại là Wifi chưa khai hoặc
  không có định vị. Máy đã tự duyệt 19 đơn (`tu_duyet_cham.py`). 3 đơn đang chờ đều có định vị ở ngoài điểm làm.
- Bổ sung công 24 đơn, hầu hết vì quên Ra ca. Một nhân viên giao hàng gửi 15 đơn trong 16 ngày và chưa bấm Ra ca lần nào.
  Từ 15 tới 29/12 có 68 ca thiếu giờ ra: Giao hàng 31 ca, Bếp Pastry 20 ca, các bộ phận khác 17 ca.
- Tăng ca 19 đơn: 14 đơn chờ. Có 4 đơn xin nhiều hơn hẳn phần thật sự làm quá 8 tiếng, vì hệ thống chỉ đo từ giờ hết ca,
  không trừ phần vào trễ. Ví dụ: vào trễ hơn 4 tiếng rồi ở lại 5 tiếng, xin 300 phút, cả ngày làm 8 tiếng 37 phút.
- Thiết bị mới 13 đơn, duyệt hết. 4 đơn là đổi máy lần hai trong vòng một tuần.

## 2. Nguyên tắc

1. Máy trả lời ngay khi đủ bằng chứng: duyệt, hoặc trả lại kèm lý do. Người chỉ nhận đơn máy không đủ căn cứ.
2. Bằng chứng là thứ hệ thống tự ghi (lượt bấm, mạng, định vị, điện thoại, ảnh, lịch), không phải lời khai.
3. Máy không bao giờ cho nhiều hơn số thật đo được. Đơn xin dư thì duyệt phần đúng và nói rõ vì sao.
4. Đơn máy trả lại thì nhân viên gửi được cho quản lý xem lại một lần.
5. Mỗi đơn máy duyệt có câu lý do trong nhật ký; quản lý nhận một bản gộp mỗi ngày và đảo lại được khi kỳ công chưa khoá.
6. Tháng đã khoá kỳ công thì máy không chạm.

## 3. Điều kiện đề xuất

### Tăng ca
- T1. Có Vào ca và Ra ca thật, cả hai lượt đều đã đạt (không còn chờ xác nhận).
- T2. Làm đủ 8 tiếng thật trong ngày (từ vào tới ra, trừ nghỉ giữa ca và khoảng vắng), cộng mọi ca của ngày.
  Phút tăng ca = số nhỏ hơn giữa phần ở lại sau giờ hết ca và phần quá 8 tiếng, tròn xuống 15 phút.
  Phần quá 8 tiếng là MỘT quỹ chung của cả ngày, chia lần lượt cho các ca theo giờ hết ca, dùng rồi thì ca sau không được dùng lại.
  Ví dụ giả: ca 06:00-09:00 chấm tới 10:00, ca 11:00-15:00 chấm tới 16:00, làm 9 tiếng thì cả ngày được 60 phút, không phải 120.
  Ca qua nửa đêm tính trọn cho ngày bắt đầu ca. Khoảng nghỉ và khoảng vắng trừ bằng một hàm `cham_cong.nghi_tru()`, không trừ lặp.
- T3. Tối đa 2 tiếng một ngày, tổng ngày không quá 12 tiếng, tháng không quá 20 tiếng: máy duyệt.
- T4. Quá một trong các mức ở T3: về quản lý (trên 20 tiếng một tháng về Kế toán như luật cũ).
- T5. Lịch trong ngày từ 8 tiếng mà làm thật không đủ 8 tiếng: máy trả lại.
- T6. Lịch trong ngày dưới 8 tiếng (bán thời gian) hoặc có ca phát sinh: về quản lý, máy không tự đặt ra chính sách.

Thử bản 1 trên 19 đơn thật: máy duyệt 12, trả lại 1, người xem 6. Bản 2 thêm quỹ chung của ngày và T6, sẽ thử lại khi viết mã.

### Quên Ra ca (anh Việt CHỐT 30/12/2026: "Không tha, máy trả lại hết")
- B1. Ca có Vào ca mà không có lượt Ra ca nào: ca đó không có công. Đơn bổ sung giờ ra bị trả lại ngay, không ai phải duyệt. Anh nhắc
  lại lúc 09:55 cùng ngày: "Không tha nhé". Không có mức 2 lần một tháng, không chuyển quản lý xác nhận.
- B2. Đã Ra ca rồi Vào lại làm thêm (hoặc bấm nghỉ giữa ca) mà quên Ra ca lần cuối: giữ công tới lần bấm đã có bằng chứng, phần giờ quên
  chấm không được khai bổ sung. Lời anh: "giữ công đã có bằng chứng, không công nhận phần giờ quên chấm". `tinh_ca()` đang tính đúng
  như vậy bằng `ra_du_phong()`; số công như nhau dù có gửi đơn bị trả hay không.
- B3. Với ca ở B1, màn Chấm công hỏi chính người đó: "Trừ ngày phép hay nghỉ không lương?" (lời anh 09:39). Chọn xong là đơn nghỉ đã
  duyệt gắn ca đó, không cần quản lý. Hết phép hoặc đang thử việc thì chỉ còn nghỉ không lương. Chưa chọn thì ca vẫn 0 công và còn hỏi.
- B4. Một ngày chỉ trừ một lần. Ngày còn ca khác có công thì không trừ cả ngày, chỉ mất công của ca quên.
- B5. Quên Vào ca mà có Ra ca: vẫn về người phụ trách như cũ. Quản lý vẫn sửa được giờ khi app hay mạng hỏng thật.
- B6. Áp cho ca từ ngày bản này lên app; ca cũ, đơn cũ và kỳ đã khoá giữ nguyên. B1 không gửi lại cho quản lý (ngoại lệ của mục 2 điều 4).

### Lượt chấm chờ xác nhận
- X1. Giữ luật đang chạy: đúng Wifi tiệm, đúng điện thoại, có ảnh.
- X2. Mạng chưa khai: máy KHÔNG tự duyệt, kể cả khi có đồng nghiệp dùng cùng mạng, vì định vị giả được và nhà mạng dùng chung địa
  chỉ. Máy chỉ gợi ý cho người duyệt: "2 đồng nghiệp ở tiệm dùng cùng mạng này trong 30 phút, có thể Wifi tiệm vừa đổi".
  Cách giảm đơn thật là khai mạng mới một lần, các lượt sau máy tự duyệt theo X1.
- X3. Định vị ở ngoài điểm làm, không có định vị mà mạng lạ, hoặc điện thoại chấm cho hai người: về quản lý.

### Thiết bị mới
- M1. Điện thoại CŨ đã duyệt xác nhận: máy cũ nhận thông báo "Bạn đang đổi sang điện thoại mới?", bấm Đúng thì máy duyệt máy mới và
  ngưng máy cũ. Mã app chỉ nhận ra trình duyệt, ảnh không được so khuôn mặt, nên không dùng làm căn cứ một mình.
- M1b. Cùng điện thoại, chỉ ghim app ra màn hình chính: nhận lại bằng cookie máy đã duyệt (đang chạy), không sinh đơn.
- M2. Máy cũ mất, hỏng, không xác nhận trong 30 phút; đổi lần hai trong 90 ngày; hoặc máy từng dùng cho người khác: về quản lý,
  không tự từ chối.

### Đi muộn, về sớm
- S1. Gửi trước giờ vào ca, tối đa 30 phút, tối đa 2 lần một tháng: máy duyệt. Công vẫn tính theo giờ thật.
- Chưa có đơn thật nào để thử ngưỡng này.

### Người vẫn xem
Xin nghỉ, đổi ca, làm thay (ảnh hưởng đủ người trong ca) và ảnh khuôn mặt đăng ký lần đầu (mỗi người một lần).

## 4. Một nguồn cho số phút, kể cả sau khi duyệt

- Quỹ tăng ca của ngày tính trên đường `cham_cong.tinh_nhieu()`. Lúc gửi, lúc duyệt, cộng hạn mức tháng và xuất bảng công đều đọc
  cùng kết quả đó, không đọc số phút lưu trong đơn.
- Vì tính lại lúc đọc nên giờ một ca bị sửa, lượt bị từ chối hay lịch đổi thì số tăng ca của cả ngày tự đúng theo.
- `tinh_nhieu()` phải nạp đủ mọi ca của người đó trong ngày, kể cả khi màn chỉ hỏi một ca.
- Kỳ công đã khoá thì giữ số đã chốt, không ghi lại.
- Đơn tăng ca đi qua `tang_ca._gui()`, các đơn khác qua `yeu_cau_ns._gui()`, đơn thiết bị sinh trong `cham_cong._cham()` trước khi
  có ảnh: phải gọi phép quyết định ở cả ba đường, và đơn thiết bị chỉ xét khi máy cũ trả lời.

## 5. Chỗ sẽ sửa khi anh Việt chốt

Mở rộng `tu_duyet_cham.py` và `tang_ca.py`, gọi chung một phép quyết định thuần; gọi ở ba đường nêu trong mục 4. Ngưỡng nằm trong Cài đặt chấm công, có công tắc tắt. Không làm màn mới.
