# Bộ tin vận hành: Giám đốc

Đề xuất 21/12/2026, đọc trên main ce9acad (v922). Chưa code. Luật chung: [00-luat-chung.md](00-luat-chung.md).

## Tóm tắt

- Giám đốc là bước duyệt cuối của nhiều hồ sơ, nên tin của giám đốc phải là "một danh sách việc chờ mình bấm", ít và đúng.
- Hở lớn: Hồ sơ thanh toán trên app chờ giám đốc **không có tin**. Hoàn cọc cần giám đốc chuyển trả từ tài khoản cá nhân nhưng tin lại gửi Kế toán. Phiếu biến động nhân sự vẫn gửi Nhân sự dù đã bỏ Phòng Nhân sự (16/12).
- Tin đang có mở màn chung hoặc đổi từ Desk sang màn chung.
- Tiệm đã có gói Giám đốc vận hành (20/12): cần chọn tin nào cho Giám đốc vận hành, tin nào chỉ cho anh.

## 1. Đang có

| Tin đang có | Link hiện tại | Vấn đề |
|---|---|---|
| Phiếu chi APP chờ giám đốc (đường Desk) | Thanh toán chung | Không mở đúng phiếu |
| Hồ sơ thanh toán chờ giám đốc (app) | Không có tin | Hở |
| Lô chi chờ duyệt lệnh trên MB | Lô chi | Chưa mở đúng lô |
| Kiểm quỹ lệch quá 2 triệu | Quỹ tiền mặt chung | Không mở đúng phiếu |
| Tệp đối soát tải tay chờ duyệt | Đối soát chung | Như trên |
| Két lệch khi chốt ca | Tiền hiện có | Không mở đúng ca |
| Kiểm kê, ứng viên, máy quá hạn (bậc 2) | Màn chung | Không mở đúng phiếu |
| Hoàn cọc cần giám đốc chuyển trả | Gửi Kế toán, link `/bep` | Người phải chuyển là giám đốc |
| Phiếu biến động nhân sự chờ duyệt | Gửi Nhân sự | Không còn Phòng Nhân sự |
| Bài đăng chờ giám đốc duyệt | Gửi Marketing | Giám đốc chỉ thấy khi mở app |
| Bản tin tối 23:50, tiền tuần, lãi lỗ tháng | Màn tổng quan | Giữ |

## 2. Bộ tin đề xuất

| Mã | Tin | Khi nào | Gửi ai | Mở ra | Nút đầu màn |
|---|---|---|---|---|---|
| D1 | Hồ sơ thanh toán, phiếu chi chờ duyệt | Kế toán xác nhận hợp lệ | Giám đốc duyệt chi | Đúng hồ sơ | Duyệt, Từ chối |
| D2 | Lô chi chờ duyệt lệnh MB | Kế toán bấm Gửi BGĐ | Giám đốc duyệt chi | Đúng lô | Đã duyệt trên MB |
| D3 | Đợt dự chi chờ duyệt | Kế toán soát xong | Giám đốc duyệt chi | Đúng đợt | Duyệt cả đợt, Trả lại |
| D4 | Hoàn cọc cần chuyển trả (chỉ cọc nằm ở tài khoản cá nhân giám đốc; kế toán không nhận việc chi, chỉ nhận B4b ghi sổ sau đó) | Sales, kế toán gửi | Giám đốc giữ tài khoản cá nhân nhận cọc | Đúng phiếu hoàn cọc | Đã chuyển trả, đính ảnh |
| D5 | Kiểm quỹ lệch, tệp đối soát tải tay | Ngay | Giám đốc | Đúng phiếu | Duyệt, Yêu cầu kiểm lại |
| D6 | Phiếu biến động nhân sự, hồ sơ nhân sự chờ duyệt | Người lập gửi | Giám đốc (thay Phòng Nhân sự) | Đúng phiếu | Duyệt, Trả lại |
| D7 | Bài đăng chờ giám đốc duyệt | Marketing gửi | Giám đốc | Đúng bài | Duyệt, Trả lại |
| D8 | Việc quá 3 ngày lên giám đốc (gộp) | 09:00 | Giám đốc | Danh sách đúng các việc, nhóm theo bộ phận | Giao lại, Nhắc người giữ |
| D9 | Két lệch khi chốt ca | Ngay | Giám đốc vận hành | Đúng ca | Ghi lý do |
| D10 | Bản tin tối, tiền tuần, lãi lỗ tháng | Như nay | Giám đốc | Màn tổng quan | Bản tin |

D8 gom mọi tin bậc 2 (kiểm kê, ứng viên, máy, hồ sơ chờ quá hạn) thành một tin buổi sáng thay vì từng tin.

## 3. Tin mẫu (dữ liệu giả)

**D1**
```
✅ VIỆC CẦN LÀM: Hồ sơ APP-261221-000031 chờ giám đốc duyệt
- Nhà cung cấp Mẫu A, 12.450.000 đ, 3 hoá đơn
- Kế toán đã kiểm hợp lệ lúc 11:02
Mở hồ sơ: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?mo=APP-261221-000031
```

**D2**
```
✅ VIỆC CẦN LÀM: Lô chi LC-26-12-0004 chờ duyệt lệnh trên MB
- 9 hồ sơ, tổng 84.300.000 đ
- Kế toán gửi lúc 16:30
Mở lô: https://app.thevagabondpatisserie.com/lo-chi?mo=LC-26-12-0004
```

**D3**
```
✅ VIỆC CẦN LÀM: Đợt dự chi 20/12 chờ giám đốc duyệt
- 14 nhà cung cấp, 186.400.000 đ, kế toán đã soát
Mở đợt: https://app.thevagabondpatisserie.com/du-chi-cong-no?mo=DC-26-12-02
```

**D4**
```
✅ VIỆC CẦN LÀM: Chuyển trả cọc cho khách HC-26-12-0006
- 1.500.000 đ, khách đã chuyển cọc vào tài khoản cá nhân giám đốc
- Đơn VGB2612T0012 huỷ, Sales gửi lúc 14:10
Mở phiếu: https://app.thevagabondpatisserie.com/hoan-coc?mo=HC-26-12-0006
```

**D5**
```
✅ VIỆC CẦN LÀM: Kiểm quỹ lệch 2.300.000 đ chờ duyệt
- Máy 18.500.000 đ, đếm 16.200.000 đ, lý do: tạm ứng chưa nhập
Mở phiếu: https://app.thevagabondpatisserie.com/quy-tien-mat-cong-ty?mo=KQ-26-12-0007
```

**D6**
```
✅ VIỆC CẦN LÀM: Phiếu biến động nhân sự BDNS-26-12-0011 chờ duyệt
- Nhân viên Mẫu P: lên chính thức từ 01/01/2027
Mở phiếu: https://app.thevagabondpatisserie.com/bien-dong-nhan-su?mo=BDNS-26-12-0011
```

**D7**
```
✅ VIỆC CẦN LÀM: Bài đăng "Bánh Mẫu H ra mắt" chờ giám đốc duyệt
- Facebook, Instagram, hẹn đăng 18:00 hôm nay
Mở bài: https://app.thevagabondpatisserie.com/bai-dang?mo=BD-26-12-0090
```

**D8**
```
🚨 CẢNH BÁO: 4 việc quá 3 ngày chưa ai xử lý (09:00)
- Kho: kiểm kê KK-26-12-0040 chờ duyệt từ 17/12
- Kế toán: 2 hồ sơ thanh toán chờ kiểm từ 17/12
- Nhân sự: 1 hồ sơ ứng tuyển chưa ai gọi từ 16/12
Mở: https://app.thevagabondpatisserie.com/viec-duoc-nhac?ds=qua-han-2026-12-21
```

**D9**
```
🚨 CẢNH BÁO: Két lệch 120.000 đ khi chốt ca tối
- Cửa hàng Mẫu, ca 14:00 - 22:00
Mở ca: https://app.thevagabondpatisserie.com/tien-hien-co?mo=CA-26-12-0510
```

**D10**: giữ mẫu bản tin tối, tiền tuần, lãi lỗ tháng đang chạy, đổi link về màn tổng quan đúng kỳ.

## 4. Cần làm thêm

`?mo=` cho Hồ sơ thanh toán, Lô chi, Dự chi, Hoàn cọc, Quỹ tiền mặt, Biến động nhân sự, Bài đăng, Tiền hiện có. Đổi người nhận D4, D6, D7. Gom bậc 2 vào D8.

## Anh cần chọn

1. Giám đốc vận hành nhận nhóm nào: đề xuất D5 kiểm quỹ, D8 phần vận hành, D9 két lệch; anh giữ D1-D4 tiền và D6 nhân sự.
2. D8 gộp một tin 09:00 (đề xuất) hay giữ từng tin bậc 2 như nay.
