# Đề xuất gom mã bao bì và tách dòng nhãn hiệu trên đơn mua (29/12/2026)

Tài liệu để bàn với Codex, chưa đổi mã nào trên hệ thống. Anh Việt yêu cầu 29/12/2026: gom mã bao bì cho gọn trước, rồi mới yêu cầu nhà cung cấp xuất hoá đơn theo mã của tiệm; dòng dưới tên món trên đơn mua phải tách thành "Nhãn hiệu: ...", "Xuất xứ: ...", "Quy cách: ...".

## 1. Hiện trạng (đọc hệ thống 29/12/2026)

- Nhóm Bao bì có 54 mã, 49 mã đang mở.
- Tên mã đã rút ngắn từ 26/12 (QT-37), kích thước và chất liệu đã sang ô Quy cách. Còn 5 mã chưa rút tên.
- Chỗ người dùng còn thấy tên dài là: đơn mua lập trước 26/12, và dòng "tên hàng nhà cung cấp" (`vgb_hang_mua`) in đậm dưới tên món, lấy nguyên văn từ hoá đơn cũ.
- Vì vậy phần lớn việc "cho gọn" nằm ở cách in đơn mua (mục 4), không nằm ở số mã.

## 2. Nguyên tắc cho bao bì

1. Khác cỡ, khác chất liệu tới mức không dùng thay nhau thì là hai mã. Người xin phải chỉ đúng cỡ (cùng kết luận nhóm A2 của đợt 3).
2. Cùng cỡ, cùng công dụng thì một mã, kể cả khác màu giấy, khác nhà in, khác câu chữ ghi trên hoá đơn.
3. Bao bì dùng quanh năm không ghi năm. Bao bì in theo mùa thì mỗi mùa một mã, có năm ở cuối tên, và mã mùa cũ ngừng khi hết tồn.
4. Tên: loại bao bì, dùng cho món nào, cỡ lớn nhỏ. Số đo, giấy, in ấn ở ô Quy cách.

## 3. Danh sách

### 3.1. Gom về mã chung (2 mã)

| Mã chung | Tên | Gom vào | Vì sao |
|---|---|---|---|
| BPKG00051 | Hộp panettone nhỏ | BPKG00026 | cùng 140 x 140 x 140 mm, cùng món |
| BPKG00052 | Túi panettone nhỏ | BPKG00027 | cùng 155 x 180 x 155 mm, cùng món |

Hai mã gom vào còn tồn ít, không mã nào trong công thức. Dùng ô "Đã gom vào mã"; tồn cũ dùng hết rồi ngừng.

### 3.2. Ngừng ngay (4 mã, tồn 0)

BPKG00033, BPKG00034, BPKG00035 (Tết 2026, phải gỡ dòng nối tên hàng nhà cung cấp trước), BPKG00037 (thẻ hướng dẫn bảo quản, hết tồn từ tháng 10).

### 3.3. Ngừng khi hết tồn (11 mã mùa cũ)

BPKG00019, BPKG00022, BPKG00024, BPKG00032, BPKG00036, BPKG00039, BPKG00040, BPKG00042, BPKG00043, BPKG00044, BPKG00045.

Trên sổ còn nhiều hộp con và hộp, túi trung thu. Phải đếm thật trước: hàng bán rồi mà sổ chưa trừ thì là việc kiểm kê do Kế toán xử, không phải việc gom mã.

BPKG00038 chờ xử xong hoá đơn nháp.

### 3.4. Giữ riêng (31 mã)

Toàn bộ túi 1, 2, 4 bánh, túi croissant, hộp và đế entremet, hộp và đế bánh kem hai cỡ, túi vải hai cỡ, ly hai cỡ, cup panettone, bộ Noel 2026, Tết 2027 và các mã còn lại. Khác cỡ hoặc khác công dụng.

Riêng BPKG00001 không đổi gì cho tới khi hoá đơn nháp đang dùng mã này xong.

### 3.5. Kết quả

49 mã đang mở, ngừng ngay còn 45, gom xong ẩn thêm 2 còn 43 mã người xin mua nhìn thấy, hết tồn mùa cũ còn 32 (gồm BPKG00038).

### 3.6. Để riêng, không làm trong đợt này

- Bao bì đang nằm ở nhóm Công cụ Dụng cụ (nắp ly, khay giấy, hũ sốt, hộp mica, ruy băng, hộp diêm): chuyển nhóm có thể đổi tài khoản hạch toán, Kế toán quyết.
- Mã bán BAPK (hộp, túi tính tiền khách) là món bán, không phải mã mua.
- BPKG00054 là khăn tặng kèm, không phải bao bì.

## 4. Dòng dưới tên món trên đơn mua

Bản in đơn mua, màn Đơn mua hàng và Nhận hàng hiện:

- Hàng có hãng: Nhãn hiệu, Xuất xứ, Quy cách.
- Bao bì đặt in riêng: Quy cách, Chất liệu, In ấn (không có nhãn hiệu).
- Ô nào trống thì không in dòng đó. Trống cả, hoặc ba dòng chưa mang đủ hạng, phần trăm của tên gốc, thì in thêm tên hàng nhà cung cấp như cũ.

Cách lưu đề nghị:

1. Một mã có nhiều hãng nên xuất xứ và quy cách KHÔNG đặt trên Món. Đặt trên `MInvoice NCC Map`, theo từng tên hàng nhà cung cấp.
2. Điền sẵn: nhãn hiệu bằng cách dò các hãng ở ô Thương hiệu trong tên hàng (`hang_duoc_mua.ten_goi`); quy cách từ `quy_cach_trong_ten` và đơn vị đã đối chiếu; xuất xứ không đoán, Thu mua ghi một lần cho mỗi hãng, các tên khác cùng hãng của cùng món tự theo.
3. Khi lưu đơn mua, ba giá trị chép xuống dòng đơn, để đơn đã gửi không đổi khi sửa danh mục.
4. Bao bì: tách ô Quy cách đã khai thành số đo, giấy và in ấn; không tách chắc được thì để cả câu ở dòng Quy cách.
5. `vgb_hang_mua` giữ nguyên để khớp hoá đơn, chỉ thôi in ra khi ba dòng mới cộng tên món đã mang đủ thông tin phân biệt: có nhãn hiệu hoặc quy cách, VÀ mọi hạng, số hiệu, phần trăm mà `dau_hang(tên hàng)` đọc được đều có mặt trên tên món hoặc các dòng mới. Còn thiếu (ví dụ 35% béo, hạng MK4) thì tự thêm vào dòng Quy cách; không thêm được thì vẫn in tên gốc.
6. Sửa ở chỗ đang có (nút Đổi tên hàng ở Gom yêu cầu mua, nút Sửa ở Đơn mua hàng), không thêm màn.
7. Số tiền trên bản in dùng dấu chấm hàng nghìn.

## 5. Yêu cầu nhà cung cấp ghi mã của tiệm

Làm sau mục 3 và 4. Chỉ yêu cầu nhà làm bao bì riêng cho tiệm; nhà bán hàng có hãng giữ tên của họ, hệ thống tự nối.

Câu yêu cầu: ghi mã của tiệm ở ô Mã hàng hoá trên hoá đơn điện tử, không được thì ghi mã ở đầu tên hàng. Đơn mua đã in sẵn cột Mã hàng nên họ chép theo. Mã ghi trên hoá đơn chỉ là gợi ý, không thắng ánh xạ đã đối chiếu:

- mã trùng với món dò theo tên: nối như hiện nay;
- tên chưa có ánh xạ, mã đang mở, đơn vị đúng: chỉ điền sẵn khi mã đó có trên đơn mua hoặc phiếu nhập chưa có hoá đơn của đúng nhà cung cấp; không có thì để người chọn;
- mã khác món dò theo tên: để dòng trống mã, ghi cả hai món làm gợi ý, người đối chiếu chọn. Tổng tiền khớp không đủ để kết luận đúng món.

## 6. Kết quả bàn với Codex

- Danh sách mã ở mục 3: không có góp ý.
- Mục 4: phải giữ hạng và phần trăm béo khi thôi in tên gốc. Đã thêm ở ý 5, kèm ca kiểm: tên có 35% phải còn 35% trên bản in và màn Nhận hàng.
- Mục 5: mã nhà cung cấp chép có thể nhầm. Đã đổi thành gợi ý, mâu thuẫn thì người xác nhận.

## Kết quả ngày 29/12/2026

Anh Việt duyệt, đã làm trên hệ thống: gom 7 mã, ngừng 14 mã, bỏ hãng ở 53 mã. Năm mã trong danh sách ngừng được giữ lại vì kiểm lại còn dùng dở: NVLT00103, NVLT00135, NVLT00171 (hoá đơn nháp), NVLT00218 và BPKG00037 (phiếu xin mua còn mở).
