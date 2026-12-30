# Bánh có sẵn từ Kiểm bánh: đưa vào Đơn hàng và Madeleine (v1227)

## Vấn đề
Khách hỏi "hôm nay bánh nào có sẵn" rất nhiều. Gửi món (chip Đang có) và Gửi menu đã đọc Kiểm bánh, nhưng Gợi ý cho Sales và câu trợ lý soạn chỉ được đưa mã, tên, giá món, không có số bánh còn. Màn Đơn hàng không có chỗ tra, Sales phải rời màn sang Kiểm bánh.

## Đã chọn (anh Việt 30/12/2026)
Tra bánh ngay trong hai màn. Không đưa cả màn Kiểm bánh vào Đơn hàng, vì đó là nơi Bếp và quầy nhập số. Thu ngân giữ nguyên: Tính tiền đã hiện số còn của quầy.

## Cách làm
1. Máy nhận câu hỏi chung bằng luật chữ (`goi_y_sales_thuan.hoi_co_san`), không chờ AI: chỉ xét tin trong ngày mà Sales chưa trả lời; hỏi ngày khác, hỏi đích danh "bánh này", hội thoại khiếu nại thì thôi.
2. Việc `co_san` đứng đầu Gợi ý, mở Gửi món tick sẵn tối đa 10 món, mỗi loại một cỡ trước, đúng cỡ khách hỏi. Sales xem rồi mới gửi.
3. Trợ lý nhận danh sách bánh có sẵn ở phần đổi theo lượt (không phá phần đọc cache). Câu soạn nói một bánh đang có, còn thì chờ duyệt.
4. Đơn hàng có nút Bánh có sẵn hôm nay: bảng chỉ xem, còn, giữ chỗ, mai nhận, chép tin.

## Câu hỏi cho người rà (Codex)
1. Luật chữ có mẫu câu nào hay gặp mà bỏ sót, hoặc nhận nhầm làm phiền Sales không?
2. Mốc "Sales đã trả lời": tin từ trang trong 15 giây sau tin khách coi là câu chào tự động. Có cách phân biệt chắc hơn từ dữ liệu đang có không?
3. `khang_dinh_con` chặn tự gửi khi khách hỏi còn hàng, khi câu trả lời nói đang có, còn, có sẵn, hoặc khi tên bánh có trong câu hỏi hay câu trả lời kèm chữ có, còn, sẵn; câu chỉ tả vị, báo giá vẫn tự gửi. Có kẽ hở nào không?
4. Có chỗ nào đọc số còn mà chưa đi qua `con_tung_dong` không?
