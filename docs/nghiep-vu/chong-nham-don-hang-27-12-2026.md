# Màn Đơn hàng: chống nhầm đơn (27/12/2026)

Trạng thái: anh Việt CHỌN LÀM CẢ 8 VIỆC ngày 27/12/2026 12:09, làm trong PR #1068 (v1097). Bàn ở issue #1076, đề xuất đã sửa theo bốn góp ý của Codex.
Luật giữ: chỉ nhắc, không chặn người đang làm; không thêm màn mới; không bắt nhân viên gõ thêm.

## Tám việc
| # | Nhầm gì | Cách chống |
|---|---|---|
| T1 | Hai Sales cùng mở màn, người sau phân công đè người trước, không ai biết. `gan_shipper` ghi thẳng, không so với thứ người bấm đang thấy | Đơn vừa có người khác phân công thì hỏi lại, ghi rõ ai, cho ai |
| T2 | Màn Sales không tự làm mới (chỉ khi rời app quá 20 giây) | Tự làm mới nền, giữ chỗ cuộn, đang chọn hay sửa dở thì để yên |
| T3 | Khách trùng tên, hoặc một khách nhiều đơn cùng ngày | Dấu "2 đơn cùng khách", kèm 4 số cuối điện thoại |
| T4 | Đơn đổi giờ, địa chỉ, món sau khi đã phân công hoặc in phiếu | Dấu "Đổi sau phân công", ghi cũ và mới, Sales bấm Đã báo |
| T5 | Phân công, gọi xe đơn chưa trả tiền mà cũng không thu hộ | Nhắc một câu, không chặn |
| T6 | Đơn sắp tới giờ chưa có người giao chìm trong danh sách. Hiện "trễ" chỉ tính khi đã qua ngày | Lên đầu, ghi "Còn 40 phút, chưa có người giao" |
| T7 | Quầy trao nhầm hộp cho khách trùng tên | Khi bấm Khách đã lấy, hiện món, lời chúc, 4 số cuối để hỏi khách |
| T8 | Đưa nhầm hộp cho người giao | Kiểm hộp trước khi rời tiệm: đúng món, đúng lời chúc, chụp một ảnh |

## Cách làm
- **T1.** Cửa phân công nhận thêm bộ giá trị người bấm đang thấy (người giao, hãng xe, điểm lấy, trạng thái, mã chuyến). Máy chủ khoá dòng vận đơn rồi mới đọc và so; khác thì trả về ai đang giữ đơn, chưa ghi gì. Màn hỏi lại, người bấm chọn vẫn đổi thì gửi lần hai với giá trị mới. Không so `modified`, vì đồng bộ Pancake ghi lại vận đơn thường xuyên. Mã chuyến phải có trong phép so: hai Sales gộp cho cùng một người giao nhưng khác chuyến thì bốn giá trị kia y nhau. Một hàm chung cho phân công một đơn, gộp chuyến, gọi xe và nhân viên giao hàng tự nhận.
- **T2.** Đọc lại danh sách 60 giây một lần khi màn đang mở. Đang mở bảng, đang chọn nhiều đơn, đang gõ hay sửa dở thì bỏ lượt đó.
- **T3.** Hai dấu riêng, tính ở máy chủ, cùng ngày nhận. "2 đơn cùng số": trùng số điện thoại đã chuẩn hoá, là một khách đặt nhiều đơn. "Trùng tên khách": trùng tên bỏ dấu nhưng khác số, hoặc thiếu số; kèm 4 số cuối để phân biệt, không gọi là cùng một khách.
- **T4.** Lúc phân công hoặc in phiếu thì lưu bản chụp ngày, giờ, địa chỉ, món, tiền thu hộ. Dấu hiện khi giá trị đang có khác bản chụp; bấm Đã báo thì chụp lại. So giá trị chứ không so giờ sửa, nên đồng bộ ghi lại cùng giá trị không báo nhầm.
- **T6.** Chỉ xét đơn hôm nay, lấy giờ bắt đầu khung nhận trừ giờ hiện tại. "Chưa có người giao" chỉ dành cho đơn giao tận nơi ở nhóm Cần phân công chưa có người, chưa có chuyến xe. Nhóm Khách tự lấy không dùng câu này: đơn đã có người chở ra quầy, hoặc bánh đã ở quầy, đều nằm trong nhóm đó. Bánh cần chở từ bếp ra điểm lấy mà chưa có người chở thì hiện chưa có dữ liệu phân biệt chắc chắn với bánh đã ở quầy, nên chưa nhắc.
- **T7.** Áp cho cả hai đường hoàn tất đơn khách tự lấy: nút Khách đã lấy trên dòng, và nút trong Chi tiết vận đơn sau khi quầy thu tiền (đường này đang không có hộp hỏi lại). Cùng một khối đối chiếu: món, lời chúc, 4 số cuối.

- **T5.** Đơn ở Chờ trả tiền mà không có tiền thu hộ: hỏi một câu khi phân công người chở, gộp chuyến, gọi xe từ màn Đơn hàng. Ra điểm cho khách lấy thì không hỏi.
- **T8.** Tích từng món và lời chúc rồi chụp ảnh, lưu `anh_kiem_hop`, `kiem_hop_luc`, `kiem_hop_boi`. Món hoặc lời chúc đổi sau đó thì đòi kiểm lại. Nhân viên giao hàng bấm Bắt đầu giao mà chưa kiểm thì hiện bảng kiểm, có nút Bỏ qua. Ảnh dọn cùng lịch với ảnh giao hàng.

## Trong mã
- Phép thuần: `vagabond/chong_nham.py`. Bản chụp nằm ở ô ẩn `ban_chup` của Vận đơn, ba phần: `gan` (phân công), `in` (in phiếu), `hop` (kiểm hộp).
- Màn: `vdGoiThay` (T1), `sddTaiNen` (T2), `sddDauNham` (dấu trên dòng), `vdHoiTrao` (T7), `vdKiemHop` (T8).
- Đơn phân công trước bản này chưa có bản chụp nên không có dấu đổi.
