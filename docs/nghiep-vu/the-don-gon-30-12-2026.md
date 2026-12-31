# Màn Đơn hàng: thẻ đơn gọn, đọc một lượt là đủ (30/12/2026)

Trạng thái: anh Việt giao ngày 30/12/2026, làm ở v1216. Tài liệu này để người rà góp ý CÁCH LÀM, không chỉ rà mã. Không có màn mới, mọi thứ nằm trong màn Đơn hàng (`scrSoDonDatTruoc`).

## Vấn đề
- Web ghi cả tên bánh, cỡ vào ô ghi chú để in. Thẻ đơn hiện dòng món rồi hiện nguyên ô đó, nên tên bánh có hai lần.
- Lời chúc, chữ trên thiệp, giờ nhận, thông tin hoá đơn chung một khối chữ tím.
- Đơn nhiều bánh: tên các bánh nối bằng dấu phẩy, không biết lời chúc nào của bánh nào. Khối chữ cắt ở 200 ký tự nên chữ của bánh sau bị mất.
- Đọc 195 ghi chú trong khoảng 26/12 tới 05/01: hơn nửa đúng mẫu web, còn lại Sales gõ tự do.

## Đã chọn gì, vì sao
| Việc | Chọn | Cách khác đã cân nhắc |
|---|---|---|
| Tên bánh | Mỗi bánh một hàng: ảnh, tên đậm, chip cỡ, chip số lượng (tô đậm từ hai chiếc), chip màu | Cả tên cũng là chip: tên dài thành khối viền to, khó đọc hơn chữ đậm |
| Số lượng | Ghi chữ "2 cái" (hàm `vdSl`), mọi chỗ của màn Đơn hàng. Anh Việt 30/12: "Cái x2 x1 khó hiểu" | x2 như trên hoá đơn: người đọc không hiểu |
| Đồ kèm | Mỗi món một dòng (hàm `vdGcKem`), quá năm món thì thẻ hiện bốn, đếm phần còn lại. Anh Việt 30/12: "Đồ kèm cũng chia dòng ra chứ đừng gộp" | Nối bằng dấu phẩy: dễ sót món |
| Lời chúc, thiệp | Nhãn màu đứng thẳng cột bên trái, chữ bên phải, nằm ngay dưới đúng bánh | Gom hết xuống cuối thẻ: phải tự nối lời chúc với bánh |
| Ghi chú không khớp bánh trên đơn | Vẫn hiện, ghi rõ "Cho bánh ..." hoặc "Ghi chú cỡ ...". Chỉ nhắc, không chặn | Bỏ đi: mất chữ của khách |
| Tên web khác tên mã hàng (hộp Tết) | v1272: khớp theo tên riêng trong ngoặc kép, mọi con số phải khớp | So gần giống theo số từ trùng: hai vị khác nhau của cùng một dòng hộp sẽ bị nhận nhầm |
| Nhiều chiếc cùng chữ | v1272: hiện một lần, nhãn "Áp cho 5 cái giống nhau"; chiếc có đồ kèm để riêng | Hiện từng chiếc: 15 hộp là 15 lần cùng một chữ |
| Phần không nhận ra | Để nguyên ở nhãn Ghi chú | Đoán: sai lời chúc còn tệ hơn |
| Tách ở đâu | Máy chủ, một phép `ghi_chu_don.tach`, dùng chung phép đọc lời chúc với In cờ | Tách ở màn: mỗi màn một kiểu |
| Dòng "Chọn bánh màu ..." | Thành chip Màu của bánh | Để là một món: đếm nhầm thành hai bánh |
| Nguồn, giờ đặt, mã web | Chung một hàng | Hai hàng như cũ: thẻ cao thêm |
| Gọi trước, Gửi ảnh trước | Chip cùng hàng với nút việc | Một hàng riêng: thẻ cao thêm |

## Hỏi người rà
1. Còn kiểu ghi nào làm `tach` xếp nhầm chỗ (lời chúc thành ghi chú, hoặc ngược lại) mà ca kiểm chưa có?
2. Thẻ đơn còn thông tin nào thừa hoặc nên đổi thứ tự để Sales đọc nhanh, ít nhầm hơn?
3. Có nơi nào khác đang bày nguyên ô ghi chú và nên dùng cùng phép này ở lượt sau? Đã biết: chi tiết vận đơn, phiếu giao in ra, danh sách của nhân viên giao hàng.
