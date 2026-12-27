# Đề xuất: giấy cân của bếp gọn hơn

Tài liệu để bàn, chưa sửa mã. Anh Việt hỏi ngày 27/12/2026: sáng nay in gần 150 tờ, còn gọn được nữa không.

## Đang có
- Mẫu cũ (`giay_bep_thuan.html_can_me_in_san`): mỗi bán thành phẩm, mỗi thành phẩm một tờ A4.
- Bộ theo bánh (`giay_bep_bo.html_bo`, v1095, PR #1091 bỏ cột nhân sẵn): mỗi bánh một bộ, bán thành phẩm một cột hết bề ngang tờ, mỗi size một bảng ráp.

## Số tờ trên phiếu thật
Ước theo chiều cao khối, đọc phiếu Yêu cầu sản xuất đã gửi. Số bộ là số bánh cộng bộ Dùng chung, tính riêng từng bếp.

| Cách in | 26/12 | 27/12 | 28/12 |
|---|---|---|---|
| Mẫu cũ, mỗi món một tờ | 153 | 162 | 69 |
| Bộ theo bánh hiện nay | 79 | 83 | 35 |
| A. Gộp size, tờ 1 mới có hướng dẫn, bán thành phẩm hai cột | 61 | 64 | 24 |
| B. A, thêm hai bánh nhỏ chung một tờ | 55 | 59 | 23 |
| C. B, thêm thứ cần rất ít chỉ in một dòng "lấy sẵn trong tủ" | 49 | 52 | 20 |
| Số bộ phải kẹp | 45 | 47 | 15 |

In hai mặt giấy thì số tờ giấy còn khoảng hai phần ba tới một nửa, tuỳ số bộ có một trang.

## Bố cục đề nghị
1. Bảng ráp: mọi size của bánh chung một bảng, mỗi size hai cột "Cho 1 cái" và "Cân lấy ra". Quá 2 size thì tách thành hai bảng.
2. Tờ 1 có ngày làm, người cân, bếp trưởng kiểm, cách điền. Các tờ sau chỉ có tên bánh, bếp, số tờ.
3. Bán thành phẩm nửa bề ngang tờ, hai cột: tên, công thức 1 mẻ, cân lấy ra thật; một dòng dấu + để ghi thêm; số mẻ, bỏ đi, phần dùng được.
4. Ô ghi số cái theo size chỉ giữ ở thứ đi thẳng vào bánh. Thứ chỉ dùng trong bán thành phẩm khác (gelatin ngâm nước) chỉ ghi gram.
5. Cột Ghi chú từng dòng đổi thành một dòng "Ghi chú, hàng thay" ở cuối mỗi mục.
6. Hai bánh, mỗi bánh chưa đầy nửa trang, in chung một tờ, có đường cắt giữa.
7. Thứ cần dưới ngưỡng `NGUONG_CHAC` của một mẻ thường lấy sẵn trong tủ: in một dòng. Bếp phải nấu mới thì chạm để in đủ mục.

## Ràng buộc đã chốt
- Mỗi bánh kẹp được thành một bộ, tách theo bếp, thứ dùng chung cân một lần.
- Ô nào cũng in sẵn đơn vị; số cái ghi vào ô đúng size; không cột nhân sẵn theo số bánh.
- Bếp hạn chế dùng điện thoại, giấy là chính. Số cân thật phải đủ để nhập kho.

## Câu hỏi cho người rà
1. Ý nào trong 7 ý làm bếp dễ ghi nhầm, hoặc mất số liệu cân thật? Nhất là ý 1 (hai cột cân cạnh nhau), ý 4, 5 và 7.
2. Còn cách nào giảm mạnh hơn mà vẫn đủ ràng buộc?
3. Chọn A, B hay C, vì sao?
