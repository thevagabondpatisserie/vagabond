# Bộ tin vận hành: Kho

Đề xuất 21/12/2026, đọc trên main ce9acad (v922). Chưa code. Luật chung: [00-luat-chung.md](00-luat-chung.md).

## Tóm tắt

- Kho đang có nhiều tin nhất (khoảng 20 mã nguồn), đã gộp 06:00 và nhật ký 22:00 từ v817. Phần thiếu là **đúng người** và **đúng phiếu**: mọi người bộ phận Kho, Vận hành nhận hết, kể cả việc của kho chi nhánh khác.
- Gần như mọi link đổi từ Desk sang màn chung (Nhập kho, Kiểm kê, Tồn kho, Xuất điều chuyển); riêng phiếu điều chuyển đã mở đúng phiếu (`?mo=`).
- Thiếu: lịch hàng nhà cung cấp về hôm nay, hàng chuyển đi bị kho nhận từ chối, phiếu kiểm kê bị trả lại.

## 1. Đang có

| Tin đang có | Link hiện tại | Vấn đề |
|---|---|---|
| Phiếu nhập chờ đếm, ghi sổ | Nhập kho chung | Không mở đúng phiếu |
| Hàng chuyển tới quá 2 giờ chưa nhận | Đúng phiếu (`?mo=`) | Tốt; gửi cả bộ phận |
| Yêu cầu điều chuyển mới, treo 2 ngày | Xuất điều chuyển chung | Không mở đúng yêu cầu |
| Nhận không được vì kho xuất thiếu | Duyệt yêu cầu chung | Như trên |
| Xuất huỷ chờ ghi sổ | Xuất huỷ chung | Như trên |
| Kiểm kê chờ duyệt, quá hạn | Kiểm kê chung | Như trên |
| Chuyển nguyên liệu máy soạn, quá giờ chưa soạn | Xuất điều chuyển chung | Như trên |
| Yêu cầu mua máy soạn cho hàng sắp hết | Duyệt yêu cầu chung | Như trên |
| Lô sắp hết hạn, tồn dưới mức, tồn âm (06:00) | Tồn kho chung, có tin mở "tạo yêu cầu mới" | Dòng không mở đúng mặt hàng |
| Hàng nằm im 30 ngày | Tồn kho chung | Giữ bản tin |
| Máy hỏng, quá hạn vệ sinh | Đúng máy (`?mo=`) | Tốt |
| Hàng nhà cung cấp về hôm nay | Không có tin | Hở |
| Kho nhận từ chối hoặc nhận thiếu hàng mình chuyển | Chỉ báo Bếp (hàng trả thiếu) | Hở cho Kho |

## 2. Bộ tin đề xuất

Người giữ: thủ kho của từng kho (ô người phụ trách trên kho, khai một lần). Kho chưa khai thì cả bộ phận Kho.

| Mã | Tin | Khi nào | Gửi ai | Mở ra | Nút đầu màn |
|---|---|---|---|---|---|
| K1 | Việc kho đầu ngày (gộp) | 06:00 | Thủ kho từng kho, chỉ việc của kho mình | Danh sách đúng các việc | Nút riêng từng dòng |
| K2 | Hàng nhà cung cấp về hôm nay | 06:00, trong K1 | Thủ kho nhận | Danh sách đơn mua hẹn giao hôm nay | Nhận hàng |
| K3 | Phiếu nhập chờ đếm, ghi sổ | Thu mua tạo phiếu nhập | Thủ kho nhận | Đúng phiếu | Đếm và ghi sổ |
| K4 | Yêu cầu điều chuyển mới | Bếp, cửa hàng gửi | Thủ kho xuất | Đúng yêu cầu | Soạn hàng, Báo thiếu |
| K5 | Hàng chuyển tới chưa nhận | Quá 2 giờ | Thủ kho nhận | Đúng phiếu | Xác nhận đã nhận, Báo thiếu |
| K6 | Kho nhận báo thiếu, từ chối hàng mình chuyển | Kho nhận bấm | Thủ kho xuất | Đúng phiếu, dòng thiếu tô đỏ | Gửi bù, Ghi lý do |
| K7 | Chuyển nguyên liệu cho kế hoạch quá giờ chưa soạn | Quá giờ soạn | Thủ kho Kho tổng | Đúng phiếu | Soạn hàng |
| K8 | Xuất huỷ chờ ghi sổ | Người lập gửi | Quản lý kho | Đúng phiếu | Ghi sổ, Trả lại |
| K9 | Kiểm kê chờ duyệt | Người đếm gửi | Quản lý kho | Đúng phiếu, dòng lệch lớn lên đầu | Ghi sổ, Đếm lại |
| K10 | Kiểm kê bị trả đếm lại | Quản lý bấm Đếm lại | Người đếm | Đúng phiếu, dòng cần đếm lại | Đếm lại |
| K11 | Tồn âm, lô sắp hết hạn, tồn dưới mức | 06:00, trong K1 | Thủ kho đúng kho | Đúng mặt hàng trên Tồn kho | Tạo yêu cầu mua, Xuất huỷ |
| K12 | Máy hỏng, quá hạn vệ sinh | Như nay | Người giữ máy | Đúng máy | Như nay |
| K13 | Nhật ký kho cuối ngày | 22:00 | Quản lý kho | Danh sách phiếu trong ngày | Bản tin |

## 3. Tin mẫu (dữ liệu giả)

**K1**
```
✅ VIỆC CẦN LÀM: Việc đầu ngày Kho tổng 22/12 (5 việc)
- 2 đơn mua nhà cung cấp hẹn giao hôm nay
- 1 yêu cầu điều chuyển treo quá 2 ngày: YCDC-26-12-0090
- 1 lô sắp hết hạn: Kem Mẫu, lô L-1203, hết hạn 24/12
- 1 mặt hàng tồn âm: Đường Mẫu (-3 kg)
Mở: https://app.thevagabondpatisserie.com/viec-duoc-nhac?ds=kho-tong-2026-12-22
```

**K2** (một dòng trong K1, mở ra)
```
- PO-26-12-0110, nhà cung cấp Mẫu A, 5 mặt hàng, hẹn 9h - 11h
Mở: https://app.thevagabondpatisserie.com/don-mua-hang?ds=hen-giao-2026-12-22
```

**K3**
```
✅ VIỆC CẦN LÀM: Phiếu nhập PNK-26-12-0230 chờ đếm và ghi sổ
- Nhà cung cấp Mẫu A, 5 mặt hàng, đơn PO-26-12-0110
Mở phiếu: https://app.thevagabondpatisserie.com/nhap-kho?mo=PNK-26-12-0230
```

**K4**
```
✅ VIỆC CẦN LÀM: Yêu cầu điều chuyển YCDC-26-12-0095 từ Cửa hàng Mẫu
- 6 mặt hàng, cần trước 14:00 hôm nay
Mở yêu cầu: https://app.thevagabondpatisserie.com/xuat-dieu-chuyen?mo=YCDC-26-12-0095
```

**K5**
```
✅ VIỆC CẦN LÀM: Hàng chuyển tới PDC-2026-00602 quá 2 giờ chưa nhận
- Từ Kho tổng, 4 mặt hàng, xuất lúc 08:15
Mở phiếu: https://app.thevagabondpatisserie.com/hang-chuyen-ve-kho-toi?mo=PDC-2026-00602
```

**K6**
```
🚨 CẢNH BÁO: Cửa hàng Mẫu báo nhận thiếu phiếu PDC-2026-00602
- Bánh Mẫu: chuyển 20, nhận 18
Mở phiếu: https://app.thevagabondpatisserie.com/hang-chuyen-ve-kho-toi?mo=PDC-2026-00602
```

**K7**
```
✅ VIỆC CẦN LÀM: Phiếu chuyển nguyên liệu cho kế hoạch ngày 22/12 chưa soạn
- Bếp Pastry, 12 mặt hàng, quá giờ soạn 20:00
Mở phiếu: https://app.thevagabondpatisserie.com/xuat-dieu-chuyen?mo=YCDC-26-12-0098
```

**K8**
```
✅ VIỆC CẦN LÀM: Phiếu xuất huỷ PXH-26-12-0045 chờ ghi sổ
- Cửa hàng Mẫu, 3 mặt hàng hết hạn
Mở phiếu: https://app.thevagabondpatisserie.com/xuat-huy?mo=PXH-26-12-0045
```

**K9**
```
✅ VIỆC CẦN LÀM: Kiểm kê KK-26-12-0044 chờ duyệt
- Kho tổng, 4 mặt hàng lệch, lớn nhất Bột Mẫu (-12 kg)
Mở phiếu: https://app.thevagabondpatisserie.com/kiem-ke?mo=KK-26-12-0044
```

**K10**
```
✅ VIỆC CẦN LÀM: Kiểm kê KK-26-12-0044 cần đếm lại 2 mặt hàng
- Quản lý kho ghi: Bột Mẫu lệch lớn, đếm lại cả hàng trên kệ trên
Mở phiếu: https://app.thevagabondpatisserie.com/kiem-ke?mo=KK-26-12-0044
```

**K11** (dòng trong K1, mở ra đúng mặt hàng)
```
- Đường Mẫu tồn -3 kg ở Kho tổng
Mở: https://app.thevagabondpatisserie.com/ton-kho?mo=NVL00123&kho=kho-tong
```

**K12**: giữ tin đang chạy (đã mở đúng máy).

**K13**
```
📊 BẢN TIN: Kho ngày 21/12
- 4 phiếu nhập, 6 phiếu chuyển, 1 xuất huỷ, 1 kiểm kê
Mở: https://app.thevagabondpatisserie.com/viec-duoc-nhac?ds=nhat-ky-kho-2026-12-21
```

## 4. Cần làm thêm

Ô người phụ trách trên từng kho (kiểm xem đã có ô nào dùng được trước khi thêm). `?mo=` cho Nhập kho, Xuất điều chuyển, Xuất huỷ, Kiểm kê, Tồn kho. K2, K6, K10 là tin mới.

## Anh cần chọn

1. Gửi theo thủ kho từng kho (đề xuất) hay cả bộ phận Kho như nay.
2. K2 hàng về hôm nay nằm trong tin 06:00 (đề xuất) hay tin riêng.
