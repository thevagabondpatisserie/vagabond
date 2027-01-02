# Đối soát tự động qua hộp thư doisoat@ (v641)

Anh Việt duyệt 06/11/2026 (8 ảnh mẫu và 10 tin Zalo, PR v641). Tài liệu này cho
kế toán, giám đốc và người làm kỹ thuật sau.

## Luồng

1. Đối tác gửi thư báo cáo tới hộp thư công ty.
2. Bộ lọc Roundcube gửi BẢN SAO nguyên vẹn sang `doisoat@thevagabondpatisserie.com`.
3. Máy chủ ERP đọc hộp doisoat@ mỗi 15 phút qua IMAP: chỉ đọc, không đánh dấu, không xoá. Thư gốc (.eml) lưu chỉ đọc.
4. Xác thực: thư phải có chữ ký số DKIM hợp lệ của đúng tên miền đối tác (bảng "Người gửi tin cậy" ở Cài đặt lõi). Sai thì chặn, giữ để tra, báo Zalo.
5. Đọc tệp đính kèm bằng các mẫu sẵn có (`doi_soat_mau`), qua đúng một lối với tải tay.
6. Khớp tiền với ngân hàng (SePay), nối chứng từ.
7. Đủ năm bước xanh thì máy tự xác nhận mỗi giờ (v1383, anh Việt 01/01/2027); kế toán vẫn bấm "Xác nhận đã đối soát" được khi cần ngay.

Sáu bước trên app: 1 Nhận thư, 2 Xác thực, 3 Đọc tệp, 4 Khớp tiền, 5 Nối chứng từ, 6 Xác nhận.

## Thư chuyển tiếp (v643, anh Việt 07/11/2026 "đồng ý luôn thư forward tự động")

- Bộ lọc của máy chủ thư (account@ sang doisoat@) gửi lại thư như thư nội bộ và
  GỠ ô Sender. Đối tác nào ký cả ô Sender (GreenSM qua Mailgun ký
  "Sender: no-reply@greensm.com") thì chữ ký hỏng dù thư thật. Máy thử thêm lại
  ô Sender bằng ĐÚNG địa chỉ From rồi kiểm chữ ký; khớp thì nhận và ghi rõ trong
  lý do. Sender gốc khác From thì vẫn chặn: khi đó nhờ đối tác gửi thẳng tới
  doisoat@, hoặc đổi bộ lọc sang "Chuyển tiếp" (forwarder) của máy chủ.
- Hạn chữ ký (x=, Mailgun ký 2 giờ) so với giờ máy chủ tiệm NHẬN thư (ô
  Received trên cùng), nên Kiểm lại thư sau đó vẫn đạt.
- Ô "Hộp thư nội bộ được chuyển tiếp" (Cài đặt, ngay dưới Người gửi tin cậy,
  gieo sẵn account@ và Gmail của tiệm): thư Fwd hay gửi kèm tệp từ các địa chỉ
  này được nhận ngay vào đường Từ thư, không chờ duyệt, khi thư đúng là của địa
  chỉ đó: chữ ký số của chính tên miền (Gmail ký gmail.com), hoặc gửi qua máy chủ
  thư của tiệm có đăng nhập (chặng SMTP đầu tiên của máy chủ tiệm ghi esmtpa hay
  esmtpsa, Return-Path đúng địa chỉ). Thư mạo danh các địa chỉ này bị chặn, báo
  Zalo. Tệp chuyển tiếp không còn chữ ký gốc của đối tác: chỗ dựa còn lại là đối
  chiếu tiền về ngân hàng như mọi nguồn.
- Thư Bị chặn có nút "Kiểm lại thư": chạy lại đúng đường thư mới theo Cài đặt
  hiện tại. Nguồn từ thư còn Cần xử lý có nút "Đọc lại thư gốc" (sau khi sửa
  mẫu đọc).
  Đọc lại thư đã xác thực mà nay chữ ký không kiểm lại được (đối tác đổi khoá)
  thì máy dừng, giữ kết quả cũ, không hạ thành Bị chặn.
- Gmail tự chuyển tiếp (đã xác nhận 07/11/2026 cho thevagabondbakery@gmail.com):
  nên chuyển tiếp bằng BỘ LỌC theo tên miền đối tác, không chuyển cả hộp, vì
  mọi thư về doisoat@ đều được cất bản gốc .eml trên ERP. Thư Gmail tự chuyển
  tiếp giữ nguyên chữ ký đối tác nên máy nhận như thư gửi thẳng.

Giới hạn còn lại: máy chủ thư của tiệm là máy dùng chung (Mắt Bão). "Có đăng
nhập" chứng minh thư do một tài khoản ĐÃ ĐĂNG NHẬP trên máy đó gửi, chưa chứng
minh là chính account@. Muốn chắc tuyệt đối thì bật DKIM cho tên miền của tiệm
trên Mắt Bão và để máy chỉ nhận thư account@ có chữ ký.

## Đọc thẳng Gmail của tiệm (v1413, anh Việt 02/01/2027 "Đọc luôn từ cái hộp thư gốc")

- Shinhan gửi báo cáo vào Gmail của tiệm; chuyển tiếp sang doisoat@ có ngày bị từ chối.
- Sau mỗi lượt đọc doisoat@, máy đọc thư mục Tất cả thư của Gmail (cờ `\\All`), 45 ngày gần nhất,
  chỉ tìm FROM các tên miền ở Người gửi tin cậy. Câu tìm khớp cả tên hiển thị nên (v1423) máy
  lấy riêng dòng From trước; địa chỉ không thuộc đối tác thì không tải thân, không cất. Thư đối tác không có tệp
  hay bảng sao kê thì không cất.
- Mốc đọc riêng (`vgb_ds_gmail`). Kiểm chữ ký, ARC, đọc tệp đi chung đường với doisoat@.
- Cùng Message-ID, giờ gửi, tên miền mà bản kia đã xác thực xong thì bỏ qua.
- Thư bị chặn từ Gmail chỉ ghi sổ, không nhắn nhóm.
- Cần mật khẩu ứng dụng Google (Giám đốc tự dán ở Cài đặt lõi). Để trống là không đọc.

## Tải tay

Vẫn giữ, nhưng "có duyệt": người tải ghi lý do, nguồn mang nhãn "Chờ duyệt" và
vào Việc cần làm của giám đốc. Người tải không tự duyệt được. Từ chối thì các
dòng thôi tính (giữ để tra). Khi thư thật của đối tác về với cùng tệp, nguồn
tải tay tự chuyển thành "Từ thư".

Nguồn tải tay trước v641 giữ nguyên, hiện là "Trước khi có thư". Không xoá, không sửa.

## Cài đặt (Cài đặt lõi, tab Hoá đơn và kế toán, mục Hộp thư đối soát)

- Địa chỉ, mật khẩu hộp thư (anh tự dán), máy chủ IMAP (để trống là dùng máy chủ của hộp erp@), cổng, thư mục.
- Mật khẩu mở PDF sao kê thẻ Shinhan, mật khẩu ZIP Shinhan POS.
- Bảng Người gửi tin cậy: đối tác, tên miền, bắt buộc chữ ký (tắt là vẫn nhận nhưng giám đốc duyệt từng thư).
- Ô Hộp thư nội bộ được chuyển tiếp (v643): mỗi dòng một địa chỉ của tiệm; để trống là không nhận thư chuyển tiếp.
- Bảng Lịch thư dự kiến: nguồn, hằng ngày hay hằng tháng, hạn giờ, hạn ngày, chỉ ngày làm việc.
- Biểu phí thẻ Shinhan POS theo hợp đồng (nội địa mặc định 1,44%), ngưỡng báo phí, ngưỡng báo lệch tiền.

Bật "Bật đọc hộp thư đối soát" sau khi khai đủ, rồi bấm "Thử kết nối hộp thư" trên màn Đối soát nhà cung cấp.

## Tin Zalo (tích nhóm nhận ở Cài đặt, mục Zalo)

| Mã | Tin | Khi nào |
|---|---|---|
| kt_ds_thu_gia_danh | Thư đối soát giả danh bị chặn | Ngay khi đọc thư |
| kt_ds_thieu_thu | Báo cáo đối tác quá hạn chưa về | 08:30, quá 2 tới 3 ngày làm việc, mỗi báo cáo một lần (v1383) |
| ht_ds_hop_thu_loi | Không đọc được hộp thư | Lỗi 2 lần liên tiếp |
| kt_ds_tep_loi | Tệp từ thư không đọc được | Ngay khi đọc |
| kt_ds_lech_tien | Tiền về khác số đối tác báo, máy không tìm ra lý do | 08:30, mỗi đợt một lần (v1383) |
| kt_ds_chua_thay_tien | Chưa thấy tiền về | 08:30, quá 2 ngày làm việc, mỗi đợt một lần (v1383) |
| kt_ds_phi_cao | Phí cao hơn biểu phí hợp đồng | Ngay khi đọc báo cáo Shinhan POS |
| kt_ds_don_thieu_erp | Giao dịch đối tác đã thu mà ERP chưa có đơn | 08:30 |
| bgd_ds_tai_tay | Tệp tải tay chờ giám đốc duyệt | Ngay khi tải |

Tin "lần quẹt thẻ thiếu chứng từ" (ảnh 7) chưa làm ở v641: cần màn nối chứng từ
cho từng lần quẹt thẻ trước, nếu không tin nhắc mà không có chỗ làm.

## Kỹ thuật

- `vagabond/doi_soat_thu.py`: đọc IMAP, quyết định nhận thư, sáu bước, thư chưa về, biểu phí, tin Zalo.
- `vagabond/doi_soat_dkim.py`: kiểm chữ ký DKIM tự viết (rsa-sha256, simple/relaxed), không phụ thuộc thư viện.
- Doctype mới: `Vagabond Doi Soat Thu` (sổ thư), hai bảng con của Cài đặt.
- Ca kiểm: `thu_doi_soat_thu_641.py` (thư mẫu dkimpy ký thật trong `mau_doi_soat/dkim/`), `hanh_vi/doi_soat_hop_thu_641.js`.
- v643: `thu_doi_soat_643.py` (GreenSM qua bộ lọc, thư nội bộ, ShopeeFood ghi đồng), bench `kiem_that/thu_doi_soat_643.py`.
