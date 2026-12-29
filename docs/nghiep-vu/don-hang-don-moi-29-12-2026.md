# Màn Đơn hàng: đơn mới không bị sót, màn không dễ nhầm (29/12/2026)

Trạng thái: anh Việt giao ngày 29/12/2026, làm ở v1186. Tài liệu này để người rà góp ý CÁCH LÀM, không chỉ rà mã.

Không có màn mới. Mọi thứ nằm trong màn Đơn hàng (`scrSoDonDatTruoc`).

## Vấn đề, đo trên hệ thống ngày 29/12
- Màn mở sẵn đơn GIAO hôm nay, xếp theo giờ giao. Nhưng khoảng ba phần tư đơn vừa đặt là giao ngày khác, nên đơn mới vào mà Sales không thấy.
- Trên đơn không có giờ đặt, không biết đơn nào chưa ai xem.
- Ô tìm chỉ nhận một mã. Pancake cho dán nhiều mã.
- Nút Cần chuẩn bị cộng cả dĩa, nĩa vào số bánh: phần lớn con số là đồ kèm.

## Đã chọn gì, vì sao
| Việc | Chọn | Cách khác đã cân nhắc |
|---|---|---|
| Sắp xếp | Hai nút ngay trên danh sách: Theo ngày giao, Mới đặt trước. Mặc định vẫn Theo ngày giao, máy nhớ cách đã chọn | Đổi mặc định sang Mới đặt trước: quầy và người phân công cần đơn hôm nay trước |
| Phạm vi của Mới đặt trước | Mọi ngày nhận từ hôm nay. Người dùng đã tự chọn ngày khác thì giữ ngày đó | Giữ bộ lọc Hôm nay: vẫn sót |
| Tránh nhầm ngày khi xếp theo lúc đặt | Cột giờ ghi thêm ngày nhận, danh sách gom theo ngày đặt | Chỉ xếp lại: dễ tưởng đơn đầu danh sách là giao hôm nay |
| Thế nào là Mới | Chưa Sales nào mở đơn hay bấm việc trên đơn | Tính theo giờ (mới vào trong 30 phút): đơn sót lâu lại mất nhãn, đúng lúc cần thấy nhất |
| Ai mở thì tắt nhãn | Sales. Giám đốc, Kế toán mở xem không tính, vì không phải người kiểm bánh | Ai mở cũng tính: giám đốc xem một lượt là mất hết nhãn |
| Tắt cho ai | Tắt cho mọi người, trong đơn ghi ai mở đầu tiên, lúc nào | Mỗi người một nhãn riêng: hai Sales cùng kiểm một đơn |
| Đơn Sales tự lên | Không gắn Mới | Gắn hết: nhãn đầy màn, thành vô nghĩa |
| Đơn cũ lúc cập nhật | Bản vá ghi mốc một lần, đơn lên trước mốc không gắn nhãn; nhãn giữ tối đa 7 ngày | Không có mốc: ngày đầu mọi đơn đều Mới |
| Nơi ghi đã mở | View Log sẵn có của Frappe, theo chứng từ gốc | Thêm ô vào bốn loại chứng từ: mở đơn làm đổi giờ sửa, vỡ phép so phiên bản khi sửa đơn |
| Nhiều mã | Dấu cách, dấu phẩy, xuống dòng; tối đa 20; bỏ qua bộ lọc; mã thiếu thì hỏi máy chủ một lần; ghi rõ mã nào không thấy | Coi là chữ tìm thường: không ra đơn nào |
| Số bánh | Bánh và đồ kèm đếm riêng, theo danh sách mã bếp làm của Kiểm bánh | Lọc theo tên "dĩa", "nĩa": sai khi đổi tên mã |

## Giữ nguyên
- Chỉ nhắc, không chặn. Không nhắn khách, không đổi đơn, không ghi sổ.
- Đang chọn nhiều đơn để gộp chuyến hay in thì luôn xếp theo ngày giao, để khỏi gộp nhầm ngày.

## Câu hỏi cho người rà
1. Có tình huống nào nhãn Mới tắt mà chưa Sales nào thật sự xem đơn không?
2. Có đơn nào khách tự đặt mà không bao giờ có nhãn Mới không?
3. Xếp Mới đặt trước còn chỗ nào dễ đọc nhầm ngày giao không?
