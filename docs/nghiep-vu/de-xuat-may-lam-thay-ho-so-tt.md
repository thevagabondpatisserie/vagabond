# Đề xuất: việc máy làm thay người trong luồng hồ sơ thanh toán

Bản nháp 24/12/2026, để Claude và Codex bàn trước khi trình anh Việt chọn. CHƯA duyệt, chưa code.
Số đếm lấy trên hệ thống thật trong 30 ngày (137 hồ sơ, chỉ đọc). Phần sửa báo lệch oan nằm ở PR #1003.

Nguyên tắc giữ nguyên: giám đốc là người ký duyệt; kế toán ký cấp một; dòng sao kê gộp cả lô thì kế toán bấm ghi
nhận (anh Việt chốt 10/12 và 23/12/2026).

## 1. Thử lại tự ghi nhận Đã thanh toán (khuyên làm trước)

**Hiện trạng.** `tu_ghi_nhan_app.thu_sau_duyet` chỉ chạy một lần, ngay sau khi giám đốc duyệt (`ho_so_tt.duyet`).
Được 35 lần. Không được 62 lần: 33 lần chưa đính uỷ nhiệm chi, 20 lần sao kê chưa về, 6 lần tiền nằm trong dòng gộp
của lô, 3 lần lý do khác. Sau đó kế toán phải mở lại từng hồ sơ để bấm.

**Đề xuất.** Thử lại đúng hàm `_xet` với đúng các điều kiện cũ ở hai thời điểm:
- (a) kế toán vừa đính uỷ nhiệm chi vào hồ sơ Đã duyệt: chạy dưới tài khoản kế toán đang thao tác;
- (b) dòng sao kê mang mã hồ sơ vừa về: không có người bấm, nên chỉ gửi kế toán một danh sách "đã đủ điều kiện, bấm
  ghi nhận N hồ sơ", không tự ghi sổ.

**Chốt chặn.** Khoá hồ sơ trước khi xét; đọc lại trạng thái sau khoá; UNC phải là tệp uỷ nhiệm chi chứ không phải tệp
chứng từ khác; không đổi điều kiện nào của `ly_do_chua_tu_ghi`; ca bench đối chiếu Nợ 331, Có ngân hàng, số tiền.

## 2. Giám đốc duyệt chậm (khuyên nhắc đúng lúc, không tự duyệt)

**Hiện trạng.** Kế toán ký mất 1,7 giờ (trung vị), giám đốc 24,7 giờ; 67 trên 134 hồ sơ chờ quá 24 giờ. 78 hồ sơ có ngày
chuyển tiền trước ngày duyệt, nên chữ ký giám đốc thường đến sau khi tiền đã đi.

**Đề xuất.** Mỗi ngày một tin gộp cho Ban giám đốc: bao nhiêu hồ sơ Nên duyệt, bao nhiêu Cần xem kèm lý do ngắn, link mở
thẳng màn Rà hồ sơ chờ duyệt. Tin này thay các tin lẻ từng hồ sơ (`bgd_hstt_cho_duyet`), không gửi thêm.

**Phương án khác, cần anh Việt chọn riêng.** Hệ thống tự duyệt hồ sơ Nên duyệt nhỏ hơn một ngưỡng, có trần tổng mỗi
ngày. Claude không khuyên: mất cấp ký thứ hai, và máy rà không thấy được mua có cần thiết hay không.

## 3. Email kế toán của nhà cung cấp

**Hiện trạng.** 42 trên 67 nhà cung cấp có hồ sơ chưa có email, nên thư báo đã thanh toán không gửi được.

**Đề xuất.** Đọc ô thư điện tử người bán trong tệp XML hoá đơn (`hoa_don_thu.doc_xml` hiện chưa đọc ô này), đưa thành gợi
ý trên hồ sơ nhà cung cấp cho kế toán bấm nhận. Không tự ghi, vì địa chỉ đó có thể là hộp thư phát hành hoá đơn. Phải kiểm
trước bao nhiêu XML thật sự có ô này.

## 4. Đơn mua lập với đơn giá 0 đ

**Hiện trạng.** 2 dòng trong 30 ngày, là gốc của ca báo oan. Phiếu nhập mang giá 0 theo, tồn kho mang giá trị 0 cho tới
khi hoá đơn về.

**Đề xuất.** Lúc Gom yêu cầu mua lập đơn (`gom_mua._lap_don`) mà không có giá thì điền giá lần mua gần nhất và ghi rõ
là giá tạm; món chưa từng mua thì hỏi Thu mua một câu: hàng tặng hay chưa biết giá. Làm ở luồng Thu mua, sau PR #997.

## 5. Phiếu trả trước nhà cung cấp trong màn Rà hồ sơ

**Hiện trạng.** Màn chỉ đọc Hồ sơ thanh toán; phiếu trả trước là Phiếu chi, duyệt ở chỗ khác.

**Đề xuất.** Sau PR #999, dùng lại `lo_chi_tra_truoc.doc` để đưa vào cùng màn, đi đúng cửa duyệt của phiếu chi. Mục rà riêng:
đơn mua còn hiệu lực, tổng trả trước không vượt giá trị đơn, đã trả trước cho đơn này lần nào chưa.

## Thứ tự Claude đề nghị

1a, 2 (tin gộp), 4, 5, 3, rồi 1b. Lý do: 1a bớt nhiều thao tác nhất mà vẫn có người bấm; mục 2 làm được ngay trên tin và
màn đã có.
