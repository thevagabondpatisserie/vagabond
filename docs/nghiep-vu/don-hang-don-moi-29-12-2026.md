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
| Sắp xếp | Hai nút ngay trên danh sách: Theo ngày giao, Khách mới đặt. Mặc định vẫn Theo ngày giao, máy nhớ cách đã chọn | Đổi mặc định sang Khách mới đặt: quầy và người phân công cần đơn hôm nay trước |
| Phạm vi của Khách mới đặt | Mọi ngày nhận từ hôm nay. Người dùng đã tự chọn ngày khác thì giữ ngày đó | Giữ bộ lọc Hôm nay: vẫn sót |
| Đơn gấp | Tab Phát sinh trong ngày (anh Việt 29/12/2026): ngày đặt trùng ngày nhận, xếp theo giờ giao, số đỏ là đơn hôm nay còn phải làm. Mở lại app thì về Theo ngày giao để khỏi tưởng thiếu đơn | Thêm vào bộ lọc Dấu hiệu: phải bấm hai lần, không thấy số |
| Tránh nhầm ngày khi xếp theo lúc đặt | Cột giờ ghi thêm ngày nhận, danh sách gom theo ngày đặt | Chỉ xếp lại: dễ tưởng đơn đầu danh sách là giao hôm nay |
| Thế nào là Chưa xem | Chưa Sales nào mở đơn hay bấm việc trên đơn | Tính theo giờ (mới vào trong 30 phút): đơn sót lâu lại mất nhãn, đúng lúc cần thấy nhất |
| Ai mở thì tắt nhãn | Sales. Giám đốc, Kế toán mở xem không tính, vì không phải người nhận đơn | Ai mở cũng tính: giám đốc xem một lượt là mất hết nhãn |
| Tắt cho ai | Tắt cho mọi người, trong đơn ghi ai mở đầu tiên, lúc nào | Mỗi người một nhãn riêng: hai Sales cùng kiểm một đơn |
| Đơn Sales tự lên | Không gắn Chưa xem | Gắn hết: nhãn đầy màn, thành vô nghĩa |
| Đơn cũ lúc cập nhật | Bản vá ghi mốc một lần, đơn lên trước mốc không gắn nhãn; nhãn giữ tối đa 7 ngày | Không có mốc: ngày đầu mọi đơn đều Chưa xem |
| Nơi ghi đã mở | View Log sẵn có của Frappe, theo chứng từ gốc | Thêm ô vào bốn loại chứng từ: mở đơn làm đổi giờ sửa, vỡ phép so phiên bản khi sửa đơn |
| Nhiều mã | Dấu cách, dấu phẩy, xuống dòng; tối đa 20; bỏ qua bộ lọc; mã thiếu thì hỏi máy chủ một lần; ghi rõ mã nào không thấy | Coi là chữ tìm thường: không ra đơn nào |
| Số bánh | Bánh và đồ kèm đếm riêng, theo danh sách mã bếp làm của Kiểm bánh | Lọc theo tên "dĩa", "nĩa": sai khi đổi tên mã |
| Cảnh báo giao trễ | Bỏ dòng "đơn trễ giao từ ngày trước". Thay bằng "có thể quên giao": sắp hết khung giờ mà chưa ai nhận giao | Báo mọi đơn quá giờ chưa bấm Đã giao: đa số đã giao rồi, chỉ bấm muộn |

## Cảnh báo có thể quên giao (anh Việt 29/12/2026)
Nguyên văn: "không giao thì mới cảnh báo chứ vì có khả năng là quên giao. Bỏ cái dòng cảnh báo đó đi em ạ. Hoặc là nghĩ ra những cảnh báo khác thông minh hơn."

Dòng cũ đếm 12 đơn: 5 không giao được (đã ghi lý do), 2 đang giao quên bấm xong, 1 chờ khách lấy, 4 chưa ai nhận giao. Chỉ 4 đơn cuối mới đáng hỏi lại.

Chọn mốc báo bằng số đo tuần 22 tới 28/12, 486 đơn giao tận nơi, số đơn chưa ghi ai nhận tại từng mốc:

| Mốc | Đơn bị báo trong tuần |
|---|---|
| Đầu khung giờ | 96 |
| Sau 60 phút | 46 |
| Sau 90 phút (còn 30 phút là hết khung) | 22 |
| Sau 120 phút (hết khung) | 14 |
| Sang hôm sau | 4 |

- Đơn nhân viên của tiệm chở thì gần như luôn được phân công trước giờ. Đơn BE thường ghi sau khi xe đã chạy, nên báo ở đầu khung là báo nhầm hàng loạt. Mốc còn 30 phút vẫn kịp cứu đơn.
- Trước đó đã có nhắc ở từng đơn (dòng Sắp tới giờ) và thông báo điện thoại trước 60 phút.
- Đơn hôm qua chưa trả tiền không báo; đơn cũ hơn hôm qua không báo, xem ở chip Đơn cũ chưa xong.
- Phân công xong, chọn hãng xe xong là dòng tự mất. Chỉ nhắc, không chặn.

## Giữ nguyên
- Chỉ nhắc, không chặn. Không nhắn khách, không đổi đơn, không ghi sổ.
- Đang chọn nhiều đơn để gộp chuyến hay in thì luôn xếp theo ngày giao, để khỏi gộp nhầm ngày.

## Câu hỏi cho người rà
1. Có tình huống nào nhãn Chưa xem tắt mà chưa Sales nào thật sự xem đơn không?
2. Có đơn nào khách tự đặt mà không bao giờ có nhãn Chưa xem không?
3. Xếp Khách mới đặt còn chỗ nào dễ đọc nhầm ngày giao không?
4. Có đơn nào thật sự bị quên giao mà dòng Có thể quên giao không báo, hay báo nhầm đơn đã có người lo không?
