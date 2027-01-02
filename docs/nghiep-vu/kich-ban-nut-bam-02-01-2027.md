# Kịch bản nút bấm cho khách nhắn tin (đề xuất 02/01/2027, chưa viết mã)

Giám đốc nhắn thử Messenger: trợ lý chào "tìm bánh hay kiểm tra đơn", chọn Tìm bánh thì im, vì câu kế tiếp thuộc chủ đề Tư vấn chọn bánh đang chờ Sales duyệt (`hop_thu_thuan.CHU_DE_MO_DUOC`). Yêu cầu: kịch bản nút bấm cho Messenger, Instagram và Zalo OA, có nhánh khách không thích, khách cũ khác khách mới. Giám đốc xem bản vẽ rồi mới viết mã.

## Nguyên tắc
- Câu chữ cố định, không gọi AI, không chờ duyệt. Bánh, giá, ảnh, lớp vị đọc từ nguồn web đang dùng; chỉ đưa bánh nhận được đúng ngày khách chọn.
- Giọng trang trọng, gọi Quý khách khi chưa rõ. Không phủ định khách, luôn để khách chọn.
- Máy im khi Sales đã trả lời trong cuộc chat. Khách phàn nàn thì chuyển Sales, không hiện nút bán bánh. Khách gõ chữ tự do thì trợ lý và Sales trả lời như hiện nay.
- Không có lời mời sang kênh nhắn tin khác trong luồng đặt bánh.

## Một lượt bấm, một bộ trả lời
- Mỗi nút mang mã riêng của kịch bản. Tin vào có mã đó do kịch bản trả lời, không hẹn và không xếp việc cho trợ lý; lượt trợ lý đang chờ của cuộc chat bị bỏ. Cùng một mã tin vào chỉ trả lời một lần.
- Cuộc chat có ba trạng thái: kịch bản, chờ Sales, Sales đang trả lời. Gặp nhân viên, Đặt qua tin nhắn, Đổi giờ hoặc địa chỉ, phàn nàn: chuyển sang chờ Sales ngay lúc bấm, trước khi Sales kịp trả lời. Từ đó kịch bản và trợ lý đều không tự gửi, chỉ soạn gợi ý cho Sales.
- Khách gõ chữ trùng tên nút thì tính như bấm nút; chữ khác thì về trợ lý và Sales.
- Bấm lại nút của tin cũ: ngày đã qua hoặc bánh đã hết thì hỏi lại ngày, không đưa bánh cũ.

## Khách mới
1. Chào, bốn nút: Chọn bánh, Đơn đã đặt, Bánh hộp Tết, Gặp nhân viên. Khách đến từ quảng cáo hộp Tết thấy hộp Tết trước.
2. Chọn bánh: hỏi ngày. Nút ghi ngày cụ thể: Hôm nay, hai ngày kế tiếp (ví dụ Chủ nhật 03/01), Ngày khác. Ngày khác mở tiếp bảy ngày sau đó; xa hơn thì khách gõ ngày. Ngày gõ không đọc được, đã qua hoặc ngoài lịch web thì hỏi lại một lần kèm nút ngày gần nhất, lần nữa thì chuyển Sales. Chưa có ngày cụ thể thì chưa đưa bánh.
   Nguồn bánh: hôm nay dùng `kiem_banh.co_the_ban_hom_nay`, ngày sau dùng lịch web qua `tro_ly_tu_lieu.con_nhan`. Kết quả chưa rõ thì không đưa bánh đó; không còn bánh nào chắc chắn thì chuyển Sales.
3. Ba mẫu bánh khác hẳn nhau về vị, mỗi thẻ có Xem bánh và Chọn bánh này. Dưới thẻ: Xem thêm mẫu, Chọn theo vị, Gặp nhân viên.
4. Chọn bánh này: nút mở trang bánh trên web. Phụ: Đặt qua tin nhắn (Sales), Chọn bánh khác.

## Chưa ưng
- Lần 1: Chọn theo vị (Trái cây; Trà, thảo mộc; Chocolate, cà phê; Hương vị Việt), đưa mẫu chưa xem.
- Lần 2: Xem cả tủ bánh, hoặc Nhân viên chọn giúp. Máy dừng. Sales nhận tóm tắt: ngày nhận, vị, số mẫu đã xem.
- Hết bánh ngày đó: đưa ngày gần nhất có bánh.
- Ngoài 8 giờ tới 21 giờ: báo Sales phản hồi từ 8 giờ sáng, khách vẫn xem bánh được.

## Khách cũ (chỉ khi cuộc chat đã nối đúng hồ sơ)
- Đang có đơn: báo giờ nhận, nút Xem đơn, Đổi giờ hoặc địa chỉ (Sales làm), Đặt thêm bánh, Gặp nhân viên.
- Đã từng mua: nhắc bánh lần trước, nút Đặt lại bánh này, Vị gần giống (so lớp vị), Bánh khác, Việc khác.
- Chưa nối hồ sơ: bấm Đơn đã đặt thì để lại số, Sales đối chiếu. Máy không đọc đơn ra chat vì số có thể là của người khác.

## Theo kênh
- Messenger, Instagram: nút trả lời nhanh (tối đa 13 nút, 20 ký tự) và băng thẻ ảnh. Instagram trên máy tính không hiện nút trả lời nhanh: khách gõ chữ, máy khớp chữ với tên nút.
- Zalo OA: tối đa 5 nút một tin, không có băng thẻ. Ghép ba bánh vào một ảnh, rồi một tin đúng năm nút: ba nút tên bánh, Xem hướng khác, Gặp nhân viên. Bấm tên bánh mới sang tin riêng của bánh đó: Đặt bánh này (mở trang bánh trên web, cũng là chỗ xem chi tiết), Đặt qua tin nhắn, Chọn bánh khác. Xem hướng khác mở tin bốn vị và Gặp nhân viên. Cần khuôn riêng, không dùng nguyên `goi_the_mon`.
- Nền có sẵn để mở rộng: `hop_thu_thuan.doc_meta` (postback), `goi_the_mon`, `kiem_banh.co_the_ban_hom_nay`, `tro_ly_tu_lieu.con_nhan`. Không vẽ màn mới.
