# Gom bộ mã hàng đợt 3: theo cách SAP, không gắn thương hiệu

Tóm tắt nghiệp vụ: anh Việt (28/12/2026) thấy bộ mã vẫn còn gom được. Đường thì mua hiệu nào cũng được, gel rửa tay không cần tên hãng. Tài liệu này để Codex rà chéo, CHƯA gom mã nào. Danh sách cuối do anh Việt chọn.

Số liệu đọc trên hệ thống đêm 28/12/2026: 675 mã đang mở (322 nguyên liệu có 22 mã đã gom, 270 dụng cụ và vật tư, 49 bao bì, 22 văn phòng phẩm, 11 tài sản).

## 1. Nguyên tắc đề nghị

Cách SAP tách hai lớp: mã vật tư trả lời "cần cái gì", còn hãng, nhà cung cấp, quy cách gói là thông tin mua hàng, không phải mã. Trong ERPNext:

1. Một mã cho một nhu cầu. Mã riêng chỉ khi người dùng cầm cái kia thì không làm được việc (QT-36), hoặc phải đếm tồn riêng để đặt hàng.
2. **Hàng thông dụng thì ô Thương hiệu để trống** (đường, muối, gel, nước rửa, giấy, bút, pin). Ô trống nghĩa là hiệu nào cũng mua được, máy không nhắc. Chỉ khai hãng khi đổi hãng làm đổi vị, đổi công thức hoặc đổi độ an toàn (whipping, chocolate, bột mì, men, phụ gia).
3. Dụng cụ mua lẻ tẻ, không đặt theo tồn: một mã, cỡ ghi ở ô ghi chú của dòng xin mua.
4. Khuôn, khay, bao bì, ly nắp: giữ theo cỡ, vì cỡ quyết định bánh và phải khớp nhau (QT-37).

Đã làm ngay theo lời anh: bỏ hãng ở đường cát, đường xay, đường mía vàng và gel rửa tay. Tên bốn mã này vốn không có hãng. Đường cát đang là một mã duy nhất, 259 công thức dùng.

## 2. Nhóm A: đề nghị gom ngay

Không mã nào nằm trong công thức, mỗi nhóm cùng đơn vị kho và cùng cách theo dõi tồn. Tổng 29 mã còn 11, bớt 18.

| Mã chung | Tên chung đề nghị | Gom vào | Vì sao |
|---|---|---|---|
| CCDC00001 | Túi hút chân không | CCDC00002, 00003, 00004, 00005 | Cùng mua theo Kg, cùng giá một Kg |
| CCDC00309 | Phới lồng | CCDC00308, 00310, 00327 | Mua một lần, không còn tồn |
| CCDC00315 | Xẻng gỗ | CCDC00312, 00318, 00319 | Mua một lần, không còn tồn |
| CCDC00102 | Rây inox | CCDC00103 | Chưa phát sinh |
| CCDC00055 | Găng tay cao su | CCDC00056 | Không theo dõi tồn |
| CCDC00075 | Ống hút thuỷ tinh | CCDC00076 | Mua một lần |
| CCDC00036 | Thùng carton | CCDC00035 | Ít dùng, cỡ đặt theo đơn |
| CCDC00100 | Băng keo logo | CCDC00232 | Cùng cỡ, chỉ khác nền |
| CCDC00279 | Gel giữ lạnh | CCDC00172 | Cùng công dụng |
| VVPP00002 | Kẹp bướm | VVPP00003 | Chưa phát sinh |
| VVPP00004 | Băng keo giấy | VVPP00005 | Cùng công dụng |

Kèm đổi tên: CCDC00011 "Dao gỗ 22 cm" thành "Dao gỗ" (nhà cung cấp còn bán cỡ 16 cm, không mở mã thứ hai); NVLT00072 "Đường nâu Hàn Quốc" thành "Đường nâu".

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

**Việc phải làm trước nhóm A.** Mã đã bỏ cỡ thì cỡ phải đi theo dòng hàng từ lúc xin tới lúc nhận. Hiện cỡ bị rơi ở bốn chỗ (Codex chỉ thêm hai chỗ đầu và cuối):

1. Đổi mã ở phiếu xin: `xinMaChung()` gộp hai dòng về một mã chung chỉ giữ ghi chú của dòng đầu; `hang_duoc_mua.ve_ma_chung()` thay tên cũ bằng tên chung mà không chép cỡ nằm trong tên. Sửa: lấy tên cũ (có cỡ) làm ghi chú, gộp thì liệt kê từng ghi chú kèm số.
2. Gom yêu cầu mua không đọc ghi chú của người xin (`Material Request Item.description`). Sửa: hiện dưới từng dòng xin.
3. Lập đơn mua: **khác cỡ thì mỗi cỡ một dòng**, không gộp. `gop_dong_mua.gop()` thêm cỡ vào khoá gộp, vì `rai()` chia số đã nhận theo thứ tự phiếu nên dòng gộp hai cỡ sẽ ghi sai phiếu nào đã nhận khi giao từng đợt. Cùng cỡ thì vẫn gộp một dòng như luật 28/12.
4. Cỡ đi theo từng dòng đơn mua và phiếu nhập, hiện ở bản in và màn nhận hàng. Không dùng chung ô Lời dặn nhà cung cấp: `bao_bi.doc_dan()` chỉ giữ một lời dặn cho mỗi cặp nhà cung cấp và mã, cắt ở 300 ký tự.

Một PR, mở rộng các màn đang có, có ca kiểm: 1 cái cỡ 35 và 2 cái cỡ 60 phải còn đủ cỡ và số ở phiếu xin, Gom, đơn mua, bản in, nhận hàng. Ca bench trong `thu_gop_dong_mua_1148`: hai phiếu xin 1 cái cỡ 35 và 2 cái cỡ 60, đợt đầu chỉ giao 2 cái cỡ 60 thì ghi đã nhận 0 và 2; huỷ đợt đầu về 0 và 0; nhận đủ hai đợt là 1 và 2. Lên app rồi mới khai nhóm A. Nhóm D và mục 6 không phụ thuộc việc này.

## 8. Câu hỏi cho Codex

1. `vgb_ma_chung` làm cho nguyên liệu. Áp cho dụng cụ, vật tư, văn phòng phẩm (có mã không theo dõi tồn, có mã đơn vị Kg, Cặp, PC) thì màn xin mua, Gom yêu cầu mua, nhận hàng, nối hoá đơn, máy soạn phiếu mua có chỗ nào sai không? Nhóm có mã con `is_stock_item` khác mã chung thì sao?
2. Kết luận "Gom yêu cầu mua không hiện ghi chú của người xin" ở mục 7 có đúng không, và cách sửa đề nghị có thiếu đường nào (đơn mua sửa tay, nhận hàng, bản in, phiếu máy soạn) không?
3. Tên chung bỏ cỡ có đụng quy tắc tên trong `quy_tac_ma.py` không?
4. Nhóm A có cặp nào không nên gom? Trong nhóm C, D có mã nào đáng gom thêm mà danh sách bỏ sót?
5. Để trống ô Thương hiệu có làm mất lời nhắc ở chỗ nào đang cần không?
