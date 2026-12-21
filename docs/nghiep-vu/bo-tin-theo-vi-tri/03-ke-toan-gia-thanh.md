# Bộ tin vận hành: Kế toán sản xuất, giá thành

Đề xuất 21/12/2026, đọc trên main ce9acad (v922). Chưa code. Luật chung: [00-luat-chung.md](00-luat-chung.md).

## Tóm tắt

- Vị trí này giữ: tạo mã món mới, lên mã và công thức từ phiếu Bếp, giá vốn, kiểm kê lệch, hao hụt. Hiện mọi tin này đi chung bộ phận "Hoá đơn, kế toán" nên Kế toán trưởng nhận cả, còn người giữ thật không được ưu tiên.
- Link đều mở màn chung (Công thức, Đề xuất món mới, Xuất huỷ, Kiểm kê, Sản xuất). Lệnh sản xuất quá ngày và dữ liệu hao hụt chỉ báo, không có danh sách đúng các dòng cần sửa.
- Anh đã định hướng 18/12 chuyển định lượng sang bếp trưởng: bộ này để bếp trưởng nhận các tin "Bếp phải làm", Kế toán giá thành chỉ nhận phần duyệt và số liệu.

## 1. Đang có

| Tin đang có | Link hiện tại | Vấn đề |
|---|---|---|
| Phiếu đề xuất công thức chờ lên mã | `/cong-thuc` (chung) | Không mở đúng phiếu |
| Đề xuất món mới chờ tạo mã | `/de-xuat-mon-moi` (chung) | Không mở đúng phiếu |
| Kế toán trả lại phiếu công thức (gửi Bếp) | `/cong-thuc` | Gửi cả bộ phận Bếp, không tới người lập phiếu |
| Xuất huỷ đã ghi sổ kèm giá vốn (22:00) | `/xuat-huy` | Dòng không bấm được vào đúng phiếu |
| Kiểm kê đã ghi sổ kèm chênh lệch (22:00) | Kiểm kê (chung) | Như trên |
| Dữ liệu tính hao hụt (thứ Hai) | Báo cáo BC18 đúng kỳ | Tốt; cần nút sửa từng dòng |
| Lệnh sản xuất quá ngày chưa ghi hoàn tất (gửi Bếp) | Sản xuất (chung) | Không mở đúng lệnh |
| Giá nhập lệch nhiều do sai quy đổi | Không có tin | Hở |
| Món bán ra chưa có công thức hoặc công thức chưa có giá | Không có tin | Hở |

## 2. Bộ tin đề xuất

| Mã | Tin | Khi nào | Gửi ai | Mở ra | Nút đầu màn |
|---|---|---|---|---|---|
| G1 | Đề xuất món mới chờ tạo mã | Nhân viên gửi | Người giữ mảng Mã món | Đúng phiếu | Tạo mã, Trả lại |
| G2 | Đề xuất công thức chờ lên mã | Bếp gửi | Người giữ mảng Mã món | Đúng phiếu, máy chọn sẵn Vào đâu | Tạo mã và công thức, Trả lại |
| G3 | Phiếu công thức hoặc món mới bị trả lại | Kế toán bấm Trả lại | Người lập phiếu (thay vì cả Bếp) | Đúng phiếu, lý do đầu màn | Sửa và gửi lại |
| G4 | Đã có mã | Kế toán bấm Tạo mã | Người lập phiếu | Đúng món | Không cần nút |
| G5 | Phiếu chờ quá hạn | Chờ quá 1 ngày, quá 3 ngày | Bậc nhắc | Danh sách đúng các phiếu | Duyệt từng dòng |
| G6 | Giá nhập lệch bất thường | Hoá đơn mua ghi giá lệch quá 30% so với 3 lần gần nhất | Người giữ mảng Giá vốn | Đúng dòng hoá đơn mua, giá cũ cạnh bên | Sửa quy đổi, Đúng giá mới |
| G7 | Món bán chưa có công thức, công thức chưa có giá | 08:00 hằng ngày, gộp | Người giữ mảng Mã món; món của bếp thì cả bếp trưởng | Danh sách đúng các món | Thêm công thức |
| G8 | Kiểm kê lệch lớn chờ xem | Kiểm kê ghi sổ lệch trên ngưỡng giá trị | Người giữ mảng Giá vốn | Đúng phiếu kiểm kê | Ghi chú lý do |
| G9 | Lệnh sản xuất quá ngày chưa hoàn tất | 08:00 | Bếp trưởng bếp đó; quá 3 ngày lên Kế toán giá thành | Danh sách đúng các lệnh | Ghi hoàn tất, Huỷ lệnh |
| G10 | Nhật ký giá vốn cuối ngày | 22:00 | Kế toán giá thành | Danh sách xuất huỷ, kiểm kê trong ngày | Bản tin |
| G11 | Dữ liệu hao hụt tuần | Thứ Hai 08:00 | Kế toán giá thành, bếp trưởng | BC18 đúng kỳ, mỗi dòng có nút sửa | Bản tin |

## 3. Tin mẫu (dữ liệu giả)

**G1**
```
✅ VIỆC CẦN LÀM: Đề xuất món mới DXM-26-12-0015 chờ tạo mã
- Bánh Mẫu H, nhóm Bánh mùa, giá đề xuất 85.000 đ
- Marketing gửi lúc 10:00
Mở phiếu: https://app.thevagabondpatisserie.com/de-xuat-mon-moi?mo=DXM-26-12-0015
```

**G2**
```
✅ VIỆC CẦN LÀM: Đề xuất công thức DXCT-26-12-0009 chờ lên mã
- Bánh Mẫu H, bếp Pastry, 7 nguyên liệu, 1 bán thành phẩm mới
- Máy đã chọn sẵn nơi gắn cho 6/7 dòng
Mở phiếu: https://app.thevagabondpatisserie.com/cong-thuc?mo=DXCT-26-12-0009
```

**G3** (gửi người lập)
```
✅ VIỆC CẦN LÀM: Phiếu công thức DXCT-26-12-0009 bị trả lại
- Lý do: dòng bơ chưa ghi định lượng theo gram
Mở phiếu: https://app.thevagabondpatisserie.com/cong-thuc?mo=DXCT-26-12-0009
```

**G4** (gửi người lập)
```
📊 BẢN TIN: Bánh Mẫu H đã có mã TPB00412
- Công thức đã ghi sổ, Sales tạo đơn được từ hôm nay
Mở món: https://app.thevagabondpatisserie.com/mon?mo=TPB00412
```

**G5**
```
🚨 CẢNH BÁO: 2 phiếu chờ tạo mã quá 1 ngày
- DXM-26-12-0013, chờ từ 19/12
- DXCT-26-12-0007, chờ từ 19/12
Mở: https://app.thevagabondpatisserie.com/cong-thuc?ds=DXM-26-12-0013,DXCT-26-12-0007
```

**G6**
```
🚨 CẢNH BÁO: Giá nhập Bơ Mẫu lệch 900% so với 3 lần gần nhất
- Hoá đơn mua HDM-26-12-0231: 2.150.000 đ/kg, trước đây 215.000 đ/kg
- Có thể sai quy đổi (kg và hộp 10 kg)
Mở dòng: https://app.thevagabondpatisserie.com/hoa-don-mua?mo=HDM-26-12-0231
```
(Nút: Sửa quy đổi, Đúng giá mới.)

**G7**
```
✅ VIỆC CẦN LÀM: 3 món đang bán chưa có công thức có giá
- Bánh Mẫu I (bếp Baker): chưa có công thức
- Bánh Mẫu K: công thức thiếu giá 2 nguyên liệu
- Đồ uống Mẫu L: chưa có công thức
Mở: https://app.thevagabondpatisserie.com/cong-thuc?ds=thieu-gia-2026-12-21
```

**G8**
```
✅ VIỆC CẦN LÀM: Kiểm kê KK-26-12-0044 lệch 3.400.000 đ
- Kho Mẫu A, 4 mặt hàng lệch, lớn nhất Bột Mẫu (-12 kg)
Mở phiếu: https://app.thevagabondpatisserie.com/kiem-ke?mo=KK-26-12-0044
```

**G9** (gửi bếp trưởng)
```
✅ VIỆC CẦN LÀM: 2 lệnh sản xuất quá ngày chưa ghi hoàn tất
- LSX-26-12-0310, bánh Mẫu M, ngày 19/12
- LSX-26-12-0315, bánh Mẫu N, ngày 20/12
Mở: https://app.thevagabondpatisserie.com/san-xuat?ds=LSX-26-12-0310,LSX-26-12-0315
```

**G10**
```
📊 BẢN TIN: Giá vốn trong ngày 21/12
- 3 phiếu xuất huỷ, tổng giá vốn 1.240.000 đ
- 1 kiểm kê ghi sổ, chênh lệch -320.000 đ
Mở: https://app.thevagabondpatisserie.com/xuat-huy?ds=nhat-ky-2026-12-21
```

**G11**
```
📊 BẢN TIN: Dữ liệu hao hụt tuần 14-20/12
- 4 lệnh thiếu sản lượng, 2 tiêu hao chưa xác minh
Mở: https://app.thevagabondpatisserie.com/du-lieu-hao-hut?tu=2026-12-14&den=2026-12-20
```

## 4. Cần làm thêm

`?mo=` cho Đề xuất món mới, Công thức, Kiểm kê, Sản xuất, Hoá đơn mua, Món. Ô người giữ mảng Mã món và Giá vốn. G6, G7 là tin mới.

## Anh cần chọn

1. Ngưỡng G6 (đề xuất lệch quá 30%) và G8 (đề xuất từ 1.000.000 đ).
2. G9 gửi bếp trưởng trước (đề xuất) hay gửi Kế toán giá thành như nay.
