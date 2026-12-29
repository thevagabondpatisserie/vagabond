# Gom bộ mã hàng đợt 3: theo cách SAP, không gắn thương hiệu

Tóm tắt nghiệp vụ: anh Việt (28/12/2026) thấy bộ mã vẫn còn gom được. Đường thì mua hiệu nào cũng được, gel rửa tay không cần tên hãng. Tài liệu này để Codex rà chéo, CHƯA gom mã nào. Danh sách cuối do anh Việt chọn.

Số liệu đọc trên hệ thống đêm 28/12/2026: 675 mã đang mở (322 nguyên liệu có 22 mã đã gom, 270 dụng cụ và vật tư, 49 bao bì, 22 văn phòng phẩm, 11 tài sản).

## 1. Nguyên tắc đề nghị

Cách SAP tách hai lớp: mã vật tư trả lời "cần cái gì", còn hãng, nhà cung cấp, quy cách gói là thông tin mua hàng, không phải mã. Trong ERPNext:

1. Một mã cho một nhu cầu. Mã riêng chỉ khi người dùng cầm cái kia thì không làm được việc (QT-36), hoặc phải đếm tồn riêng để đặt hàng.
2. **Hàng thông dụng thì ô Thương hiệu để trống** (đường, muối, gel, nước rửa, giấy, bút, pin). Ô trống nghĩa là hiệu nào cũng mua được, máy không nhắc. Chỉ khai hãng khi đổi hãng làm đổi vị, đổi công thức hoặc đổi độ an toàn (whipping, chocolate, bột mì, men, phụ gia).
3. Người xin phải chỉ đúng cỡ thì giữ mã theo cỡ (khuôn, khay, bao bì, túi hút chân không, phới, găng tay). Cỡ nào cũng dùng được thì một mã.

Đã làm ngay theo lời anh: bỏ hãng ở đường cát, đường xay, đường mía vàng và gel rửa tay. Tên bốn mã này vốn không có hãng. Đường cát đang là một mã duy nhất, 259 công thức dùng.

## 2. Nhóm A: đề nghị gom ngay

Người xin không cần chỉ cỡ, cầm loại nào cũng làm được việc. Không mã nào nằm trong công thức. 10 mã còn 5.

| Mã chung | Tên chung đề nghị | Gom vào |
|---|---|---|
| CCDC00100 | Băng keo logo | CCDC00232 |
| CCDC00279 | Gel giữ lạnh | CCDC00172 |
| CCDC00075 | Ống hút thuỷ tinh | CCDC00076 |
| VVPP00002 | Kẹp bướm | VVPP00003 |
| VVPP00004 | Băng keo giấy | VVPP00005 |

Kèm đổi tên: CCDC00011 "Dao gỗ 22 cm" thành "Dao gỗ" (nhà cung cấp còn bán cỡ 16 cm, không mở mã thứ hai); NVLT00072 "Đường nâu Hàn Quốc" thành "Đường nâu".

### Nhóm A2: đã xét, đề nghị giữ mã theo cỡ

Túi hút chân không (CCDC00001 tới 00005), phới lồng (CCDC00308, 00309, 00310, 00327), xẻng gỗ (CCDC00312, 00315, 00318, 00319), găng tay cao su (CCDC00055, 00056), rây inox (CCDC00102, 00103), thùng carton (CCDC00035, 00036).

Bản đầu đề nghị gom 19 mã này. Ba lượt rà cho thấy cỡ là thứ người xin phải chỉ đúng, mà mọi bước mua hàng đang tính theo mã: phiếu xin, Gom, chốt mua một phần, chia nhà cung cấp, đơn mua, nhận từng đợt. Gom mã thì phải thêm cỡ vào từng bước, tức là dựng lại một mã thứ hai nằm trong mã, trong khi chỉ bớt 13 mã ít dùng. Theo chính nguyên tắc 1, đổi cỡ mà không làm được việc thì là hai mã.

## 3. Nhóm B: gom được nếu anh Việt đồng ý cách dùng

| Mã | Đề nghị | Điều phải đánh đổi |
|---|---|---|
| NVLT00384 dầu bắp, NVLT00175 dầu hướng dương pha hạt cải | Gom về 00175, tên "Dầu ăn trung tính" | 2 công thức đang ghi dầu bắp; dầu bắp giá cao gần ba lần |
| NVLT00067, NVLT00332 màu vàng chanh | Gom về 00332 | 00067 không công thức nào dùng, chỉ còn tồn đầu kỳ |
| NVLT00146, NVLT00139 trà bá tước | Gom về 00139 | 1 công thức đang ghi loại rẻ hơn, giá vốn món đó tăng |
| CCDC00018, 00019, 00020 túi rác 50, 70, 7 lít | Giữ theo cỡ | Cùng giá một Kg, nhưng gom thì máy không thấy một cỡ sắp hết |
| CCDC00023, 00024 túi zip | Giữ theo cỡ | Giá một Kg khác nhau |

## 4. Nhóm C: giữ riêng, có bằng chứng

- Trà lài hai loại NVLT00141, NVLT00145: một công thức đang phối cả hai trong cùng một túi trà.
- Đường cát, đường xay, đường mía vàng, đường nâu, dextrose, trehalose, isomalt, mạch nha, đường nghịch đảo: khác độ mịn, độ ngọt hoặc cách giữ ẩm.
- Dâu Hana size M và S: giá gần gấp đôi.
- Nến số 0 tới 9: khách chọn đúng số, phải đếm riêng.
- Các món đã chốt 25/08: bột mì, muối, tinh bột, compound, hạnh nhân, bột trà, phụ gia, cà phê, nước cốt tắc.

## 5. Nhóm D: mã chết, nên ngừng

15 mã nguyên liệu không tồn, không công thức, không mua: NVLT00103, 00117, 00122, 00135, 00144, 00171, 00187, 00195, 00204, 00211, 00218, 00226, 00253, 00271, 00310. Còn mở vì bảng nối tên hàng nhà cung cấp trỏ tới. Gỡ dòng nối rồi ngừng, cần lại thì bật.

## 6. Bỏ hãng ở hàng thông dụng

Đề nghị để trống ô Thương hiệu:
- Nguyên liệu: NVLT00072, 00073, 00201, 00333, 00049, 00335, 00306, 00133, 00136, 00269, 00316, 00338.
- Vật tư: CCDC00027, 00028, 00029, 00030, 00037, 00039, 00040, 00043, 00048, 00049, 00050, 00051, 00055, 00057, 00058, 00060, 00061, 00063, 00064, 00066, 00068, 00070, 00071, 00072, 00073, 00074, 00082, 00100, 00254, 00255, 00256, 00257.
- Văn phòng phẩm: VVPP00009 tới 00014, 00016, 00017, 00019.

Tìm theo hãng vẫn ra món, vì máy nhớ hãng từ lịch sử mua (v1098).

## 7. Cách làm và cách lùi

Khai ô Đã gom vào mã (`vgb_ma_chung`) trên mã con, sửa tên mã chung, chuyển cỡ sang ô Quy cách. Mã còn tồn thì vẫn mở, dùng hết mới ngừng. Không gộp mã kiểu đổi tên, không đụng chứng từ cũ, không chuyển tồn. Lùi bằng cách xoá ô Đã gom vào mã. Mã trong công thức (nhóm B) cần thêm cặp thay thế hai chiều.

Nhóm A không cần sửa phần mềm vì cỡ không quan trọng. Nếu sau này muốn gom cả nhóm A2 thì cỡ phải là một phần của khoá ở mọi bước: `xinMaChung()`, `ve_ma_chung()`, `gom_mua.chia_so()` và `chot()`, `gop_dong_mua.gop()` và `rai()`, bản in, nhận hàng.

## 8. Kết quả bàn với Codex

- Nhóm khác cỡ: các góp ý đều đúng, nên bỏ khỏi danh sách gom thay vì vá thêm phần mềm (nhóm A2).
- Nhóm A, B, C, D và mục 6: không có góp ý.

## Kết quả ngày 29/12/2026

Anh Việt duyệt, đã làm trên hệ thống: gom 7 mã, ngừng 14 mã, bỏ hãng ở 53 mã. Năm mã trong danh sách ngừng được giữ lại vì kiểm lại còn dùng dở: NVLT00103, NVLT00135, NVLT00171 (hoá đơn nháp), NVLT00218 và BPKG00037 (phiếu xin mua còn mở).
