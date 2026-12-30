# Máy đề xuất lịch, quản lý sửa rồi tự gửi (bàn, 30/12/2026)

## Vì sao
Lịch tự chạy (v955) chép tuần trước sang tuần sau. Quản lý cửa hàng báo mỗi tuần mỗi khác, đã tắt ở cả hai bộ phận ngày 30/12/2026. Anh Việt gợi ý: chuyển thành máy đề xuất lịch.

## Số đo từ lịch thật (đã gộp, không nêu người)
Chỉ có hai tuần đủ lịch để so, nên đây là số tham khảo.

| | Thu ngân | Pha chế |
|---|---|---|
| Ca tuần này trùng đúng tuần trước | 7/18 | 4/27 |
| Ca lệch loại nhưng cùng ngày làm (tính cả ca trùng) | 15/18 | 17/27 |
| Người toàn thời gian | 6 ca một tuần, ngày nghỉ đổi theo tuần | như Thu ngân |

Bản thử ngoài repo xếp lại hai tuần cũ: đủ người mở và người đóng, sáng tối đều nhau, tránh ca tối rồi ca sáng hôm sau.

| Trung bình 12 lượt thử một tuần | Thu ngân | Pha chế (bỏ ca ngắn 5 giờ) |
|---|---|---|
| Trùng đúng ca quản lý đã xếp, không biết ngày nghỉ | 6,8 tới 7,0 trên 18 | 6,4 trên 23 tới 8,0 trên 20 |
| Trùng đúng ca, biết trước ngày nghỉ | 8,2 tới 8,5 trên 18 | 7,0 trên 20 tới 9,2 trên 23 |
| Ca sáng hoặc ca tối không ai đứng: lịch thật mỗi tuần | 2 | 1 |
| Như trên, bản thử tốt nhất | 0 tới 1 | 0 |

Kết luận: máy KHÔNG đoán trúng lịch quản lý xếp. Cái máy làm được là một bản nháp đủ người, chia đều, để sửa thay vì xếp từ ô trống. Muốn khớp hơn thì phải biết ngày nghỉ của từng người trước.

## Phương án
1. Dùng màn Xếp lịch đang có, thêm nút Đề xuất lịch cạnh Chép tuần trước. Không màn mới.
2. Bấm thì máy điền ca Nháp vào ô trống. Ca đã xếp tay, ca đăng ký đã nhận giữ nguyên. Không bao giờ tự gửi.
3. Đầu vào theo thứ tự: số người mỗi ca cần của bộ phận, nghỉ đã duyệt, ngày nhân viên báo không đi làm được, ca nhân viên đăng ký, giờ chuẩn tuần, ca xoay các tuần gần nhất.
4. Bắt buộc: không trùng giờ, không quá số người tối đa, không quá giờ chuẩn. Mềm: đủ người mở và đóng, sáng tối đều nhau, tránh tối rồi sáng hôm sau, ca cuối tuần chia đều qua các tuần.
5. Xong thì ghi: đã điền bao nhiêu ca, ô nào chưa có người và vì sao. Bấm Đề xuất lại chỉ thay ca Nháp do máy đề xuất mà chưa ai sửa.
6. Nhân viên báo ngày không làm được tuần sau ngay trong màn Đăng ký ca (chạm ngày, chọn Không làm được). Người bán thời gian chưa báo thì máy không xếp, chỉ gợi ý.
7. Bỏ bước lặp và bước tự gửi của Lịch tự chạy. Giữ nhân viên tự nhận ca trống.
8. Đo sau khi dùng: quản lý sửa bao nhiêu trên tổng số ca máy đề xuất. Hai tuần liền sửa quá nửa thì xem lại hoặc bỏ.

## Hỏi quản lý cửa hàng, vì lịch cũ không nói được
1. Nhân viên báo ngày nghỉ, ngày bận tuần sau bằng cách nào, chậm nhất thứ mấy?
2. Ngày chỉ có hai người, một người vào ca trưa 12:00: khi đó ai mở quầy, ai đóng quầy?
3. Làm tối rồi sáng hôm sau: chấp nhận được, hay chỉ khi thiếu người?

## Câu hỏi cho bên rà
1. Mục 2 và 5 có đường nào ghi đè hoặc xoá nhầm ca xếp tay không? Nên đánh dấu ca máy đề xuất bằng cột nào?
2. Hai người cùng bấm, hoặc nhân viên tự nhận ca trong lúc máy đang điền thì khoá ở đâu (`bo_phan_chung.khoa`, khoá dòng Employee)?
3. Với ba tới bảy người một bộ phận, nên dùng tìm kiếm vét có cắt nhánh cho kết quả cố định, hay phép tham lam rồi đổi chéo? Cần giải thích được vì sao ô trống.
4. Có dữ liệu nào sẵn trong hệ thống giúp biết ngày bận của người bán thời gian mà không bắt họ nhập thêm?
5. Cách đơn giản hơn mà vẫn đỡ việc cho quản lý là gì?
