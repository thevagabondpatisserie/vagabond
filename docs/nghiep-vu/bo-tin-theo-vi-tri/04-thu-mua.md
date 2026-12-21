# Bộ tin vận hành: Thu mua

Đề xuất 21/12/2026, đọc trên main ce9acad (v922). Chưa code. Luật chung: [00-luat-chung.md](00-luat-chung.md).

## Tóm tắt

- Thu mua đang nhận: yêu cầu mua mới (gộp 09:00, 15:00), yêu cầu chờ gom, đơn mua trễ hẹn, hàng về quá 3 ngày chưa có hoá đơn, dự chi đã soạn, nhật ký đơn mua 22:00.
- Hở lớn: Thu mua lập Hồ sơ thanh toán nhưng **không được báo** khi hồ sơ bị trả lại, bị từ chối hay đã chuyển tiền (máy tự gửi thư báo nhà cung cấp; thư lỗi thì Thu mua phải gửi lại mà không biết). Kho nhận thiếu so với đơn mua thì Thu mua không được báo để đòi nhà cung cấp.
- Mọi link đều đổi từ Desk sang màn chung (Đơn mua hàng, Nhập kho, Duyệt yêu cầu), không mở đúng phiếu.

## 1. Đang có

| Tin đang có | Link hiện tại | Vấn đề |
|---|---|---|
| Yêu cầu mua mới (gộp 09:00, 15:00) | Desk, đổi sang Duyệt yêu cầu chung | Dòng không mở đúng yêu cầu |
| Yêu cầu chờ gom thành đơn mua | Duyệt yêu cầu chung | Như trên |
| Đơn mua trễ hẹn chưa về đủ (08:00) | Đơn mua hàng chung | Không mở đúng đơn, không có nút gọi nhà cung cấp |
| Hàng về quá 3 ngày chưa có hoá đơn (08:25) | Nhập kho chung | Như trên |
| Dự chi đợt 10, 20 đã soạn | Dự chi công nợ | Tới Thu mua theo mã `tm_du_chi` (chủ đề `kho` chỉ ảnh hưởng nhóm cũ lọc theo chủ đề); chưa mở đúng đợt |
| Hồ sơ thanh toán bị trả lại, đã chuyển tiền | Không có tin | Hở |
| Kho nhận thiếu, sai hàng so với đơn mua | Không có tin cho Thu mua | Hở |
| Thư hoá đơn nhà cung cấp trong hộp thư chưa nối | Việc cần làm (màn) | Chưa có tin |

## 2. Bộ tin đề xuất

| Mã | Tin | Khi nào | Gửi ai | Mở ra | Nút đầu màn |
|---|---|---|---|---|---|
| M1 | Yêu cầu mua mới (gộp) | 09:00, 15:00 | Người giữ mảng theo nhóm hàng (mặc định cả Thu mua) | Danh sách đúng các yêu cầu | Gom thành đơn mua, Trả lại |
| M2 | Yêu cầu mua gấp | Người lập tích Gấp | Người giữ mảng | Đúng yêu cầu | Gom thành đơn mua |
| M3 | Yêu cầu mua bị bỏ, đã có đơn mua | Thu mua bấm | Người lập yêu cầu (Bếp, Kho) | Đúng yêu cầu | Không cần nút |
| M4 | Đơn mua trễ hẹn | 08:00 | Người đặt đơn | Đúng đơn, số chưa về | Gọi nhà cung cấp, Dời ngày hẹn |
| M5 | Kho nhận thiếu, sai hàng | Kho ghi phiếu nhập lệch đơn mua | Người đặt đơn | Đúng phiếu nhập, dòng thiếu tô đỏ | Đòi giao bù, Ghi trả hàng |
| M6 | Hàng về chưa có hoá đơn | 08:25 | Người đặt đơn | Danh sách đúng các phiếu nhập | Nối hoá đơn, Gửi thư xin hoá đơn |
| M7 | Hồ sơ thanh toán bị trả lại, từ chối | Kế toán hoặc GĐ bấm | Người lập hồ sơ | Đúng hồ sơ, lý do đầu màn | Sửa và gửi lại |
| M8 | Hồ sơ đã chuyển tiền (cùng tin A5) | Máy khớp sao kê | Người lập hồ sơ | Đúng hồ sơ | Bản tin khi máy đã tự gửi thư báo; Việc cần làm kèm Gửi lại thư chỉ khi thư chưa gửi hoặc lỗi |
| M9 | Phiếu trả trước bị trả lại, đã chi | Kế toán, GĐ bấm | Người lập phiếu | Đúng phiếu | Sửa và gửi lại |
| M10 | Đợt dự chi đến hạn soạn | Ngày 07 và 17 | Người giữ mảng Dự chi | Đợt dự chi mới | Soạn đợt |
| M11 | Đợt dự chi bị trả lại, đã duyệt | Kế toán, GĐ bấm | Người lập đợt | Đúng đợt | Sửa, hoặc không cần nút |
| M12 | Thư hoá đơn nhà cung cấp chưa nối quá 3 ngày | 09:00 gộp | Người giữ mảng | Danh sách đúng các thư | Nối hoá đơn, Đóng thư |
| M13 | Nhật ký thu mua cuối ngày | 22:00 | Thu mua | Đơn mua vừa đặt | Bản tin |

## 3. Tin mẫu (dữ liệu giả)

**M1**
```
✅ VIỆC CẦN LÀM: 4 yêu cầu mua mới chờ gom (09:00)
- YCMH-26-12-0101 (Bếp Pastry): Bơ Mẫu 20 kg, cần 23/12
- YCMH-26-12-0102 (Kho): Hộp bánh Mẫu 500 cái, cần 24/12
- 2 yêu cầu khác
Mở: https://app.thevagabondpatisserie.com/duyet-yeu-cau?ds=YCMH-26-12-0101,YCMH-26-12-0102,YCMH-26-12-0103,YCMH-26-12-0104
```

**M2**
```
🚨 CẢNH BÁO: Yêu cầu mua gấp YCMH-26-12-0105
- Bếp Baker: Men Mẫu 5 kg, cần sáng mai 22/12
Mở: https://app.thevagabondpatisserie.com/duyet-yeu-cau?mo=YCMH-26-12-0105
```

**M3** (gửi người lập yêu cầu)
```
📊 BẢN TIN: Yêu cầu YCMH-26-12-0101 đã có đơn mua PO-26-12-0120
- Nhà cung cấp Mẫu A, hẹn giao 23/12
Mở: https://app.thevagabondpatisserie.com/duyet-yeu-cau?mo=YCMH-26-12-0101
```

**M4**
```
✅ VIỆC CẦN LÀM: Đơn mua PO-26-12-0098 trễ hẹn 2 ngày
- Nhà cung cấp Mẫu B, hẹn 19/12, còn thiếu 2/5 mặt hàng
Mở đơn: https://app.thevagabondpatisserie.com/don-mua-hang?mo=PO-26-12-0098
```

**M5**
```
🚨 CẢNH BÁO: Kho nhận thiếu hàng của đơn PO-26-12-0110
- Phiếu nhập PNK-26-12-0230: Kem Mẫu đặt 24 hộp, nhận 20 hộp
- Kho ghi lúc 10:40
Mở phiếu: https://app.thevagabondpatisserie.com/nhap-kho?mo=PNK-26-12-0230
```

**M6**
```
✅ VIỆC CẦN LÀM: 2 phiếu nhập quá 3 ngày chưa có hoá đơn
- PNK-26-12-0201, nhà cung cấp Mẫu C, nhập 17/12
- PNK-26-12-0205, nhà cung cấp Mẫu D, nhập 18/12
Mở: https://app.thevagabondpatisserie.com/nhap-kho?ds=PNK-26-12-0201,PNK-26-12-0205
```

**M7**
```
✅ VIỆC CẦN LÀM: Hồ sơ APP-261221-000031 bị trả lại
- Kế toán ghi: hoá đơn 0001234 thiếu chữ ký cơ quan thuế
Mở hồ sơ: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?mo=APP-261221-000031
```

**M8** (thư báo tự gửi bị lỗi)
```
✅ VIỆC CẦN LÀM: Hồ sơ APP-261221-000031 đã chuyển tiền, thư báo chưa gửi được
- 12.450.000 đ cho nhà cung cấp Mẫu A, sao kê khớp 15:05
- Lý do: nhà cung cấp chưa có email trên hồ sơ
Mở hồ sơ: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?mo=APP-261221-000031
```
(Nút: Gửi lại thư. Thư đã tự gửi thành công thì tin là 📊 BẢN TIN, không có việc.)

**M9**
```
✅ VIỆC CẦN LÀM: Phiếu trả trước APP-261221-000033 bị trả lại
- Kế toán ghi: thiếu báo giá đính kèm
Mở phiếu: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?mo=APP-261221-000033
```

**M10**
```
✅ VIỆC CẦN LÀM: Soạn đợt dự chi ngày 20/12
- 18 nhà cung cấp có hoá đơn đến hạn trước 20/12
Hạn: 17:00 ngày 17/12
Mở: https://app.thevagabondpatisserie.com/du-chi-cong-no
```

**M11**
```
📊 BẢN TIN: Đợt dự chi 20/12 giám đốc đã duyệt
- Máy đã lập 14 hồ sơ thanh toán theo số đã chọn
Mở đợt: https://app.thevagabondpatisserie.com/du-chi-cong-no?mo=DC-26-12-02
```

**M12**
```
✅ VIỆC CẦN LÀM: 3 thư hoá đơn nhà cung cấp chưa nối quá 3 ngày
- Nhà cung cấp Mẫu E, thư 17/12
- 2 thư khác
Mở: https://app.thevagabondpatisserie.com/viec-can-lam?ds=thu-hd-2026-12-21
```

**M13**
```
📊 BẢN TIN: Thu mua ngày 21/12
- 5 đơn mua vừa đặt, 2 đơn đã về đủ
Mở: https://app.thevagabondpatisserie.com/don-mua-hang?ds=nhat-ky-2026-12-21
```

## 4. Cần làm thêm

`?mo=` cho Duyệt yêu cầu, Đơn mua hàng, Nhập kho, Hồ sơ thanh toán, Dự chi. M2, M3, M5, M7-M12 là tin mới hoặc đổi người nhận.

## Anh cần chọn

1. Chia người giữ theo nhóm hàng (nguyên liệu, bao bì, công cụ) hay cả Thu mua cùng nhận.
2. Có cần M2 "yêu cầu gấp" (người lập tự tích) không.
