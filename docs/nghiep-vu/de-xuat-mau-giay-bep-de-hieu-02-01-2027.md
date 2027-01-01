# Đề xuất: mọi mẫu giấy bếp đọc là hiểu, bếp ghi ít ô nhất (02/01/2027)

Tài liệu bàn, chưa sửa mã. Tên món và số trong các ví dụ là giả.

## Chuyện gì xảy ra
Bếp nộp Sổ lệnh sản xuất nhưng ghi như một tờ giao hàng: chia hai tờ theo nơi nhận. Ba loại sai lặp lại:
1. Số thành phẩm ít hơn Định làm 1 cái, ô Hỏng ghi 0, không có lý do.
2. Cột Mã món bỏ trống hết.
3. Vài món có trong Yêu cầu sản xuất mà không có dòng nào trên giấy.

Trên các phiếu cân mẻ thành phẩm cùng ngày, ô "Làm bao nhiêu" cũng bỏ trống.

## Vì sao (đã đối chiếu mã trên main 743265cabb)
| Mẫu | Chỗ gây hiểu lầm | Ở đâu |
|---|---|---|
| Sổ lệnh, tờ trống và tờ in sẵn | Cột "Nhập kho nào" có ví dụ "Thành phẩm D1" làm bếp nghĩ tới nơi giao. Ô Ghi chú không nhắc ghi lý do khi thiếu | `MAU_SO_LENH`, `html_so_lenh_ycsx` |
| Sổ lệnh | Bếp dùng tờ trống dù đã có tờ in sẵn mã, tên, số từ Yêu cầu sản xuất | màn In giấy cho bếp |
| Phiếu cân mẻ bán thành phẩm | Cũng có ô "Nhập kho nào", bếp phải nghĩ tên kho | `MAU_CAN_ME`, `_trang_in_san` |
| Phiếu cân mẻ thành phẩm | Đầu tờ nói "chỉ ghi nguyên liệu lấy ra" nhưng lại đòi "★ Làm bao nhiêu", không in số được yêu cầu | `_trang_thanh_pham` |
| Sổ kho bếp, phần lấy thêm | Cột "Lấy từ kho" để bếp tự nghĩ tên kho | `MAU_SO_KHO` |

Yêu cầu sản xuất đã có kho nhận trên từng dòng, nên máy biết món nào cho nơi nào. `_ycsx` đang cộng gộp và bỏ mất phần này.

## Bốn luật chung cho mọi mẫu
1. **Dòng đầu nói tờ này để làm gì, và không dùng để làm gì.** Một câu.
2. **Máy biết thì máy in sẵn.** Mã, tên, size, số yêu cầu, nơi nhận, bếp, ngày cần bánh. Ngày làm thật là ô riêng, bếp ghi, vì bánh hay làm trước ngày cần. Bếp chỉ ghi số đếm và số cân.
3. **Một ô một nghĩa.** Bỏ mọi ô hỏi tên kho.
4. **Lệch thì tích lý do, không phải viết câu.** Để trống nghĩa là chưa ghi, không bao giờ coi là 0.

## Áp vào từng mẫu
**Sổ lệnh sản xuất.** Đầu tờ: "Ghi số bánh LÀM XONG hôm nay. Không phải sổ giao hàng."

| Mã, tên món (in sẵn) | Yêu cầu cho ngày dd/mm (in sẵn) | ★ Làm xong, dùng được | Hỏng | Thiếu vì (tích một ô) | Ghi chú: thay nguyên liệu, làm khác công thức |
|---|---|---|---|---|---|
| BAEN00000 Bánh Mẫu A. Cho: D1 15, Sales 5 | 20 cái | ___ cái | ___ cái | ☐ Hỏng ☐ Thiếu nguyên liệu ☐ Dời ngày ☐ Khác | |

- Nơi nhận in chữ nhỏ dưới tên món, chỉ để xem. Mỗi món một dòng dù giao hai nơi.
- Cuối tờ giữ vài dòng trống cho món làm thêm. Tờ trống chỉ dùng khi không có Yêu cầu sản xuất.
- **Không thêm** các cột Giao D1, Giao Sales, Còn trong tủ. Ba cột đó là việc chuyển kho, thêm vào thì bếp ghi năm số một món và tờ lại thành tờ giao hàng. Bánh đi kho khác vẫn theo Phiếu chuyển kho trên app.

**Phiếu cân mẻ bán thành phẩm, cả tờ trống, tờ in sẵn và bộ theo bánh.** Bỏ ô "Nhập kho nào". Kho lấy theo bếp đã in hoặc đã tích. Vị trí và cỡ ô ★ giữ nguyên.

**Phiếu cân mẻ thành phẩm.** Ô "Làm bao nhiêu" đổi thành "★ Cân cho mấy bánh", in kèm "Yêu cầu cho ngày dd/mm: 5 cái" khi có Yêu cầu sản xuất. Thiếu ô này thì máy không quy số cân về một bánh được.

**Sổ kho bếp.** "Lấy từ kho" thành ô tích các kho bếp hay lấy. Phần lý do huỷ đánh số giữ nguyên.

**Giấy lấy nguyên liệu cho event, tờ thử món, danh mục để tra.** Chỉ thêm câu đầu tờ nói dùng làm gì.

## Phía máy đọc
- Đọc được cả mẫu cũ và mẫu mới. Cột "Thiếu vì" thêm vào kết quả, tờ cũ thì để rỗng.
- Hai phép so tách riêng:
  - Làm xong ít hơn Yêu cầu là **thiếu bánh giao**: luôn báo, kể cả khi bánh hỏng giải thích được.
  - Làm xong + Hỏng là **tổng đã làm**, dùng cho bán thành phẩm đã hao như hiện nay.
- Hỏng bằng hoặc hơn số thiếu thì coi là đã có lý do, không đòi tích. Còn lại mà chưa tích thì liệt kê cho quản lý bếp một lần. Không chặn, không tự điền Hỏng.
- Dòng in sẵn để trống: báo "chưa ghi", không coi là 0.
- Việc ghi sổ không đổi: người có quyền vẫn bấm Ghi như hiện nay.

## Thứ tự làm
Một PR, một lần deploy. Trước đó in thử một tờ của một bếp, cho bếp ghi một ngày rồi mới đổi hết.

## Câu hỏi cho bên rà
1. Bỏ "Nhập kho nào" có làm hỏng chỗ nào đang đọc hay dùng ô đó không?
2. Không thêm cột Giao D1, Giao Sales, Còn trong tủ có đúng không, hay thiếu thông tin gì mà Phiếu chuyển kho không thay được?
3. Mẫu nào còn ô hai nghĩa mà bảng trên sót?
4. Tờ in sẵn từ Yêu cầu sản xuất: phiếu gửi thêm sau khi đã in thì xử thế nào để không ghi sót hay ghi trùng?
