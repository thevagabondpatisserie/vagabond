# Kịch bản nút bấm cho khách nhắn tin (đề xuất 02/01/2027, chưa viết mã)

Giám đốc nhắn thử Messenger: trợ lý chào "tìm bánh hay kiểm tra đơn", chọn Tìm bánh thì im, vì câu kế tiếp thuộc chủ đề Tư vấn chọn bánh đang chờ Sales duyệt (`hop_thu_thuan.CHU_DE_MO_DUOC`). Yêu cầu: kịch bản nút bấm cho Messenger, Instagram và Zalo OA, có nhánh khách không thích, khách cũ khác khách mới. Giám đốc xem bản vẽ rồi mới viết mã.

## Nguyên tắc
- Sửa, thêm được trên app (Giám đốc chốt 02/01/2027 23:07 "Sau này chỉ việc thêm vào"): lời nhắn, tên nút, bánh đưa ra và nhánh mới nằm trong Cài đặt trợ lý, không nằm trong mã; lưu là chạy, có bản cũ để quay lại. Mã chỉ giữ các việc nút được làm (hỏi, đưa bánh, mở trang bánh, mở đơn, chuyển Sales), cổng an toàn và giới hạn kênh. Lời còn ngoặc vuông chưa điền thì không gửi.
- Máy gửi đúng lời đã lưu, không gọi AI, không chờ duyệt. Bánh, giá, ảnh, lớp vị đọc từ nguồn web đang dùng; chỉ đưa bánh nhận được đúng ngày khách chọn.
- Chữ gửi khách theo giọng Nam, không dùng chữ "chiếc" (Giám đốc chốt 02/01/2027): nói bánh, mẫu, ổ.
- Giọng (Giám đốc chốt 02/01/2027, sau bản vẽ 1): luôn xưng em. Biết tên thì "Dạ em chào chị Lan", chưa rõ thì hỏi anh hay chị. Trong chat không gọi "Quý khách" (Giám đốc chốt 02/01/2027 20:28): khách chưa đáp thì nói không kèm cách gọi. Không "Kính chào", không "Mời Quý khách chọn một mục", không "nhắn điều Quý khách cần". Mọi câu theo mục D của `vagabond/skill_tra_loi_khach.md`: bắt đầu từ dịp của khách, chọn giúp và nói nghiêng về mẫu nào, tả bằng lớp vị thật của bánh, nghĩ trước một bước. Mỗi tin một câu hỏi.
- Nói PHỐI VỊ của bánh, không nói "câu chuyện" (Giám đốc chốt 02/01/2027 20:34). Câu chữ lấy từ [bộ câu mẫu](bo-cau-mau-noi-voi-khach-02-01-2027.md), Giám đốc duyệt 02/01/2027 23:07.
- Thẻ bánh mang một câu phối vị lấy từ các lớp bánh trên web, không ghi giá, không ghi số còn. Giá ở trang bánh; khách hỏi thì trả lời thẳng. Rượu, chất gây dị ứng phải nói rõ ở tin chọn bánh.
- Máy im khi Sales đã trả lời trong cuộc chat. Khách phàn nàn thì chuyển Sales, không hiện nút bán bánh. Khách gõ chữ tự do thì trợ lý và Sales trả lời như hiện nay.
- Không có lời mời sang kênh nhắn tin khác trong luồng đặt bánh.

## Một lượt bấm, một bộ trả lời
- Mỗi nút mang mã riêng của kịch bản. Tin vào có mã đó do kịch bản trả lời, không hẹn và không xếp việc cho trợ lý; lượt trợ lý đang chờ của cuộc chat bị bỏ. Cùng một mã tin vào chỉ trả lời một lần.
- Cuộc chat có ba trạng thái: kịch bản, chờ Sales, Sales đang trả lời. Nhờ tư vấn riêng, Nhắn em đặt giúp, Dời giờ, đổi địa chỉ, Thêm lời chúc, phàn nàn: chuyển sang chờ Sales ngay lúc bấm, trước khi Sales kịp trả lời. Từ đó kịch bản và trợ lý đều không tự gửi, chỉ soạn gợi ý cho Sales.
- Khách nói dị ứng, kiêng rượu hay sức khoẻ ở BẤT KỲ tin nào (kể cả tin trước): chuyển sang chờ Sales ngay từ tin đó, cùng một phép với trợ lý (`skill_tra_loi.phai_sales_xem`), không viết luật riêng cho nút. Khách bấm lại nút bánh cũ thì vẫn chờ Sales, máy không gửi gợi ý bánh. Chưa biết kiêng gì thì soạn sẵn cho Sales câu hỏi, biết rồi thì không hỏi lại. Ca nghiệm thu: "Bé dị ứng hạt" rồi bấm lại nút bánh trước khi Sales trả lời; và khách chỉ nói "bé bị dị ứng".
- Khách gõ chữ trùng tên nút thì tính như bấm nút; chữ khác thì về trợ lý và Sales.
- Bấm lại nút của tin cũ: ngày đã qua hoặc bánh đã hết thì hỏi lại ngày, không đưa bánh cũ.

## Khách mới
1. "Dạ em đang nói chuyện với anh hay chị Thu Hà ạ?", nút Anh, Chị. Tên lấy từ kênh; tên không đọc được thì bỏ tên. Kênh đã báo giới tính, Sales đã chọn cách gọi hoặc khách tự xưng thì bỏ qua bước này (một nguồn `tin_tu_dong_thuan.xung_ho`; tên chỉ dùng khi có chữ đệm Văn, Thị). Khách nhắc "tặng chị gái", "chị ơi" không phải tự xưng. Câu trả lời ghi vào cách gọi của cuộc chat. Khách không bấm mà hỏi việc khác thì trả lời việc đó, không kèm cách gọi. Luật này đi theo cuộc chat khi giao lại cho trợ lý: `hop_thu_tro_ly.cach_goi` và `skill_tra_loi_khach.md` đổi cùng luật (nhánh claude/form-loc-truoc), phải lên site trước hoặc cùng kịch bản. Ca nghiệm thu: khách bỏ qua Anh, Chị rồi hỏi giá thì câu trả lời không có "Quý khách" và không tự chọn anh hay chị.
   Rồi "Dạ em chào chị Hà. Bánh này chị đặt cho dịp gì ạ?" Năm nút: Sinh nhật, Quà Tết, Gặp mặt, Đơn đã đặt, Nhờ tư vấn riêng. Khách đến từ quảng cáo hộp Tết vào thẳng Quà Tết. Dịp quyết định câu hỏi ngày và câu nói nghiêng, được ghi vào tóm tắt cho Sales.
2. Hỏi ngày theo dịp ("Dạ sinh nhật ngày nào vậy chị?"). Nút ghi ngày cụ thể: Hôm nay, hai ngày kế tiếp (ví dụ Chủ nhật 03/01), Ngày khác. Ngày khác mở tiếp bảy ngày sau đó; xa hơn thì khách gõ ngày. Ngày gõ không đọc được, đã qua hoặc ngoài lịch web thì hỏi lại một lần kèm nút ngày gần nhất, lần nữa thì chuyển Sales. Chưa có ngày cụ thể thì chưa đưa bánh.
   Nguồn bánh: hôm nay dùng `kiem_banh.co_the_ban_hom_nay`, ngày sau dùng lịch web qua `tro_ly_tu_lieu.con_nhan`. Kết quả chưa rõ thì không đưa bánh đó; không còn bánh nào chắc chắn thì chuyển Sales.
3. Sinh nhật, Gặp mặt: hỏi "Dạ tiệc có bé nhỏ hay người lớn tuổi không chị, để em chọn vị dễ ăn ạ.", nút Có bé nhỏ; Có ba mẹ, ông bà; Người lớn thôi. Có bé nhỏ thì chỉ đưa bánh không có rượu.
   Ba mẫu khác hẳn nhau về vị, mỗi thẻ có Xem bánh và Chọn bánh này. Dưới thẻ một câu nói mẫu nào dễ hợp và vì sao, chỉ về mẫu đang hiện, theo đúng điều khách vừa bấm; rồi Xem thêm, Chọn theo vị, Nhờ tư vấn riêng.
4. Chọn bánh này: một câu dặn cách dùng, nói rõ rượu hoặc chất gây dị ứng nếu có; nút Chọn giờ nhận và lời chúc mở trang bánh trên web. Phụ: Nhắn em đặt giúp (Sales), Xem mẫu khác.

## Chưa ưng
- Lần 1: Chọn theo vị (Trái cây; Trà và lá thơm; Chocolate, cà phê; Vị Việt), đưa mẫu chưa xem.
- Lần 2: Xem hết các mẫu, hoặc Nói em nghe về người nhận bánh. Máy hỏi đúng một câu rồi dừng, Sales trả lời tiếp cùng giọng em. Sales nhận tóm tắt: dịp, ngày dùng, vị, số mẫu đã xem.
- Hết bánh ngày đó: đưa ngày gần nhất có bánh.
- Ngoài 8 giờ tới 21 giờ: báo Sales phản hồi từ 8 giờ sáng, khách vẫn xem bánh được.

## Khách cũ (chỉ khi cuộc chat đã nối đúng hồ sơ)
- Đang có đơn: chào đúng tên, nói ngay giờ nhận. Nút Xem đơn; Dời giờ, đổi địa chỉ (Sales làm); Thêm lời chúc (Sales làm); Đặt thêm bánh. Không nói bếp đang làm tới đâu.
- Đã từng mua: hỏi bánh lần trước vị có vừa ý không. Nút Vừa ý, đặt lại; Thử vị khác (máy so lớp vị, đưa một mẫu gần nhất và nói vì sao); Chưa vừa ý (chuyển Sales hỏi thăm, không hiện bánh để bán); Việc khác.
- Chưa nối hồ sơ: bấm Đơn đã đặt thì để lại số, Sales đối chiếu. Máy không đọc đơn ra chat vì số có thể là của người khác.

## Theo kênh
- Messenger, Instagram: nút trả lời nhanh (tối đa 13 nút, 20 ký tự) và băng thẻ ảnh. Instagram trên máy tính không hiện nút trả lời nhanh: khách gõ chữ, máy khớp chữ với tên nút.
- Zalo OA: tối đa 5 nút một tin, không có băng thẻ. Ghép ba bánh vào một ảnh, rồi một tin đúng năm nút: ba nút tên bánh, Xem mẫu khác, Nhờ tư vấn riêng. Bấm tên bánh mới sang tin riêng của bánh đó: Chọn giờ nhận và lời chúc (mở trang bánh trên web, cũng là chỗ xem chi tiết), Nhắn em đặt giúp, Xem mẫu khác. Xem mẫu khác mở tin bốn vị và Nhờ tư vấn riêng. Cần khuôn riêng, không dùng nguyên `goi_the_mon`.
- Nền có sẵn để mở rộng: `hop_thu_thuan.doc_meta` (postback), `goi_the_mon`, `kiem_banh.co_the_ban_hom_nay`, `tro_ly_tu_lieu.con_nhan`. Không vẽ màn mới.
