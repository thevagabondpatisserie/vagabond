# Đề xuất: một mã cho nguyên liệu cùng tính chất, nhiều hãng

Ngày 23/12/2026. Tài liệu bàn hướng, chưa phải luật và chưa có mã. Số trong tài liệu là ví dụ.

## 1. Vấn đề
- Cùng một loại nguyên liệu (whipping cream, bơ lạt, cream cheese, puree cùng loại quả) đang có một mã cho mỗi hãng. Người lập công thức không biết chọn mã nào.
- Bếp có lúc trộn hai hãng (50-50), có lúc hết hãng A thì dùng toàn hãng B. Công thức ghi một mã hãng nên hệ thống trừ sai hãng: hãng ít dùng bị trừ hết, hãng dùng nhiều phình tồn ảo.
- Thu mua vẫn phải nói đúng hãng với nhà cung cấp, kể cả khi một nhà bán hai hãng.

## 2. Đã chốt (anh Việt 23/12/2026)
Hàng cùng tính chất thì MỘT mã cho cả mua, kho và công thức. Giá chạy bình quân theo lượng. Khác tính chất (phần trăm cacao, độ béo, độ ngọt) thì vẫn là mã khác.

Chưa chốt: cách ghi hãng lúc mua, và ai xác nhận một hãng mới là cùng tính chất.

## 3. Hai cách ghi hãng

### Cách 1: danh sách hãng khai riêng
- Gom yêu cầu mua: dưới món có khối "Mua hãng nào", ghi số cho từng hãng, chưa có hãng thì không chốt đơn.
- Thu mua đề xuất hãng mới, bếp trưởng xác nhận.
- Nhược điểm: thêm một danh mục phải nuôi, thêm một bước duyệt, thêm ô phải nhìn ở mỗi đơn.

### Cách 2: dùng chính tên hàng của nhà cung cấp (đang nghiêng về cách này)
Hệ đã có `Anh Xa Mat Hang NCC` (nhà cung cấp + tên hàng họ ghi trên hoá đơn, trỏ về mã của tiệm). Tên đó thường đã có hãng và quy cách. Vậy hãng không cần danh mục mới:
- Mỗi dòng đơn mua mang thêm "tên hàng nhà cung cấp". Máy điền sẵn tên của lần mua gần nhất ở nhà đó.
- Chỉ khi muốn mua hai loại trong một đơn thì thu mua mới bấm tách dòng.
- Đơn gửi đi và màn Nhận hàng hiện tên này. Kho không nhập gì thêm.
- Hoá đơn về mang tên mới chưa ánh xạ: bước Gắn mã hàng đang có chính là chỗ xác nhận cùng tính chất, không thêm màn.

## 4. Số thao tác thêm cho từng bên
| Bên | Cách 1 | Cách 2 |
|---|---|---|
| Bộ phận xin hàng | 0 | 0 |
| Thu mua, mua như lần trước | nhìn và ghi theo hãng | 0 |
| Thu mua, mua hai hãng một đơn | ghi hai số | bấm tách dòng, ghi hai số |
| Kho nhận | 0, đọc tên hãng | 0, đọc tên hãng |
| Bếp Hoàn tất lệnh | 0 | 0 |
| Kế toán nối hoá đơn | như cũ | như cũ |
| Hãng mới | đề xuất rồi duyệt | một lần, ở bước Gắn mã hàng |

## 5. Chỗ trong mã đang ngầm hiểu "một mã là một loại hàng"
Đã đọc trên main `16fe7914`:
1. `gom_mua.doc_dong_chot` trả `{ma: số mua}` và `GM.sua` khoá theo mã: hai dòng cùng mã thì dòng sau đè dòng trước.
2. `gom_mua._lap_don` lấy MỘT giá cho mỗi mã. `gia_mua.ghi_gia` giữ một dòng giá chung theo (mã, bảng giá, đơn vị): hoá đơn hãng B về là đè giá hãng A, đơn sau điền sai giá.
3. `doi_chieu_mua._noi` nối hoá đơn với phiếu nhập theo mã hàng rồi lấy dòng đủ lượng ĐẦU TIÊN. Phiếu có hai dòng cùng mã khác giá thì dòng hoá đơn hãng A có thể nối vào dòng nhập hãng B, ra chênh giá giả.
4. `gom_mua._ncc_cua` chọn một nhà cung cấp cho một mã. Hai hãng ở hai nhà khác nhau thì hiện không tách được.
5. `lo_hang._cac_ma_thay_the` (mặt hàng thay thế) chỉ còn cần cho hàng thật sự khác mã; cặp thay thế giữa các hãng phải ngừng sau khi gom.

## 6. Chuyển từ nhiều mã sang một mã
Không gộp mã bằng đổi tên (rename merge) vì sẽ viết lại sổ kho đã ghi. Hướng dự kiến:
1. Bếp và kho kiểm kê thật các mã hãng.
2. Kế toán duyệt một phiếu chuyển tồn từ mã hãng sang mã chung, giữ nguyên tổng giá trị.
3. Ánh xạ tên hàng nhà cung cấp trỏ sang mã chung; công thức chuyển qua luồng phiên bản mới đang có.
4. Đơn mua còn mở của mã cũ nhận cho hết rồi mới ngừng mã hãng.

Mã chung phải đặt cách tính giá bình quân di động, cùng đơn vị kho với các mã hãng.

## 7. Câu hỏi cho bên rà
1. Có cách nào triệt để hơn cách 2 không, tức là vẫn một mã mà ít thao tác hơn nữa?
2. Dùng tên hàng nhà cung cấp làm "hãng" có đủ tin không: hoá đơn đổi cách ghi tên, tên chung chung không có hãng, một tên nhiều quy cách?
3. Nối hoá đơn với phiếu nhập khi có hai dòng cùng mã khác giá: nên dựa vào tên hàng nhà cung cấp, vào giá, hay dòng đơn mua?
4. Giá điền sẵn: giữ một giá theo mã, hay theo (mã, nhà cung cấp, tên hàng)? Chỗ nào đọc giá cần đổi theo?
5. Ai xác nhận cùng tính chất, có cần bước duyệt không, hay bước Gắn mã hàng kèm một câu cảnh báo là đủ?
6. Thứ tự chuyển ở mục 6 còn sót đường ghi nào: phiếu xin, đơn mua mở, lệnh sản xuất mở, kiểm kê nháp, công thức nháp, trừ nguyên liệu theo bill?
7. Mục 5 còn thiếu chỗ nào trong mã?
