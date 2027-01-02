# Vẽ lại màn Kiểm bánh và tấm Đếm bánh

Anh Việt 02/01/2027: "hay là do cái màn kiểm bánh quá rối khiến cho người ta ghi nhầm", "Bàn với codex để vẽ lại đi. Khổ quá".

## Chuyện đã xảy ra

Tối 02/01 lúc 19:23, tủ Sales có 9 món mùa và hơn chục món khác cùng được ghi 0 trong một phút, trong đó có hộp Tết. Số đếm vào thẳng nên web đóng bán hộp Tết dù còn gần 400 hộp. Nhiều khả năng do bấm nút "Các món còn lại đã hết, ghi 0", chưa chứng minh được. PR 1515 đã bỏ hộp quà khỏi tấm đếm; tài liệu này lo phần màn rối.

## Đo màn đang chạy (390x844, 12 bánh giả)

![Màn cũ: đầu màn, một thẻ bánh, tấm đếm](kiem-banh-ve-lai/man-cu-390.jpg)

| Đo | Kết quả |
|---|---|
| Phải cuộn bao nhiêu mới thấy cái bánh đầu tiên | 991 điểm, hơn một màn hình |
| Một thẻ bánh cao | 844 điểm, đúng một màn hình |
| Cả bảng 12 bánh | 11.860 điểm, 14 màn hình |
| Số trên một thẻ | 13 tới 16 con số, đa số là 0 |
| Nút ngang hàng ở đầu màn | 6, chưa kể 3 hàng chọn nơi, ngày, mùa |
| Tấm đếm: phần đầu chiếm | 375 trên 844 điểm, còn chỗ cho 5 món |

## Ai làm gì ở đây

1. Sales ban ngày: bánh này còn bán mấy cái. Cần một số.
2. Sales tối hôm trước: ghi Bếp làm cho ngày mai, nhiều món liền nhau. Cần một ô mỗi món.
3. Bếp: xem và sửa BTP sẵn. Cần một ô mỗi món.
4. Người về sau cùng: đếm tủ. Cần tên bánh, ảnh và một ô.
5. Quản lý truy vì sao ra số đó. Cần đủ 16 số, nhưng chỉ của một bánh.

Màn cũ bày việc 5 cho cả bốn việc đầu.

## Đề xuất

### Bảng Kiểm bánh: mỗi bánh một dòng, mỗi lần một con số
- Ba chế độ xem trên một thanh: Còn bán, Bếp làm, BTP sẵn. Mỗi dòng chỉ có ảnh, tên, cỡ và đúng một số của chế độ đó. Bếp làm và BTP sẵn bấm vào số là gõ luôn tại dòng.
- Dưới tên chỉ hiện điều khác thường: Khách chờ 2, Nhận lố 1, Huỷ 1, Tắt web. Bình thường thì để trống.
- Bấm vào dòng thì mở đủ thẻ cũ (mọi ô, mọi nút, không mất gì).
- Đầu màn còn một nút chính Đếm bánh và một nút Việc khác. Trong đó là Thêm mã, Bánh còn bán, Số từ giấy bếp, Đồng bộ, Chốt ngày, mỗi việc một dòng giải thích. Có giấy bếp chờ ghi thì nhắc ngay ngoài màn.

### Tấm Đếm bánh: nhìn tủ, gõ số, sang món kế
- Thanh tiến độ "Đã đếm 5/15". Lời dặn còn một câu.
- Hai nhóm tách hẳn: Bánh trong tủ; Bánh mùa, đếm cả ở kho và bếp.
- Mỗi món có nút Hết cạnh ô gõ. Hết là một lần chạm cho đúng món đó.
- Nút ghi 0 hàng loạt: không bao giờ gồm bánh mùa, chỉ hiện sau khi đã đếm ít nhất một món, và hộp hỏi kê tên từng món sẽ ghi 0.
- Lệch thì hiện một dòng ngắn "Thiếu 2"; bấm Chọn lý do mới sổ các nút lý do.
- Chụp khay, chụp phiếu, in phiếu gom vào nút Cách đếm khác.
- Bỏ mã nội bộ dưới tên. "Còn bán -1" đổi thành "đơn đã nhận nhiều hơn số đếm 1 cái".

### Giữ nguyên
Cách tính, quyền, đếm kín (không lộ số hệ thống trước khi đếm), đường lưu từng món, dữ liệu. Không màn mới, không hàm máy chủ mới.

## Bản đã dựng

![Màn mới: đầu màn, mở một bánh, Việc khác, đang đếm](kiem-banh-ve-lai/man-moi-390.jpg)
![Tấm đếm: lúc mở, chọn lý do, nhóm bánh mùa](kiem-banh-ve-lai/dem-moi-390.jpg)

| Đo, cùng 12 bánh giả | Cũ | Mới |
|---|---|---|
| Bánh đầu tiên nằm ở | 991 | 673 |
| Mỗi bánh cao | 844 | 70 |
| Cả trang | 11.860 | 1.879 |
| Phần đầu tấm đếm | 375 | 253 |

## Xin Codex góp ý

1. Người đếm vội còn ghi nhầm được ở chỗ nào của tấm mới?
2. Nút Hết cạnh ô gõ: có nguy cơ chạm nhầm không, nên để bên nào, có cần hoàn tác không?
3. Nên giữ nút ghi 0 hàng loạt với điều kiện ở trên, hay bỏ hẳn vì đã có nút Hết từng món?
4. Ba chế độ Còn bán, Bếp làm, BTP sẵn đã đủ cho bốn việc đầu chưa, có việc hằng ngày nào bị đẩy xa hơn không?
5. Có ca kiểm hay luồng nào đang dựa vào thẻ mở sẵn mà bản vẽ này làm gãy?
