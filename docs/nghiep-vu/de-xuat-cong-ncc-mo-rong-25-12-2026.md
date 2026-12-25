# Đề xuất mở rộng Cổng nhà cung cấp (bàn với Codex, 25/12/2026)

Tài liệu bàn, không merge, chưa có mã. Anh Việt nêu ngày 25/12/2026: thêm mục Đơn mua hàng; nhà cung cấp tự cập nhật bảng giá khi tăng giá; tặng voucher 100.000 đ ăn uống cho lần đăng nhập đầu để khuyến khích dùng cổng; còn gì nữa thì bàn thêm.

## Đang có gì
| Việc | Chỗ đang có | Ghi chú |
|---|---|---|
| Đăng nhập bằng email trên hồ sơ và mã 6 số | `cong_ncc.py`, `xac_minh_ncc.py` | Dùng lại nguyên, không làm đăng nhập thứ hai |
| Đối chiếu công nợ, báo chênh lệch, gửi tệp | `cong_ncc.py`, thẻ Đối chiếu công nợ | Đã chạy |
| Đơn mua hàng, hàng về, thư gửi nhà cung cấp, hẹn lại ngày giao | màn Đơn mua hàng (/don-mua-hang), `don_mua_cho.py` | Phần nội bộ của mục Đơn mua hàng nằm ở đây |
| Giá mua, quy đổi đơn vị | màn Bảng giá (/bang-gia), `bang_gia.dat_gia`, `gia_mua.py` | Một nguồn giá; hoá đơn mua ghi sổ tự cập nhật bảng giá |
| Báo giá nhà cung cấp | Supplier Quotation; `atelier_thu_mua.py` đọc bản nháp là giá tham khảo, đã gửi là báo giá xác nhận | Nơi lưu tự nhiên của báo giá mới |
| Voucher dùng một lần | Vagabond CTKM, Vagabond Voucher, `khuyen_mai.py` | Quầy đã quét được, đếm được đã dùng |

Phần nội bộ chỉ mở rộng màn Đơn mua hàng và Bảng giá, không thêm màn mới. Phần nhà cung cấp là mục trong cổng đang có.

## 1. Đơn mua hàng
- Danh sách đơn đã duyệt của đúng nhà cung cấp và đúng công ty. Chip: Chờ xác nhận, Đang giao, Đã nhận đủ, Đã huỷ. Không hiện đơn nháp, ghi chú nội bộ, giá của bên khác.
- Mỗi đơn: món, số lượng, đơn vị, giá, thuế, nơi và ngày giao, bản PDF, số kho đã nhận từng món.
- Nhà cung cấp bấm một trong ba: Nhận đơn; Báo ngày giao khác; Báo thiếu hoặc hết món. Hai cái sau là đề nghị, đơn không tự đổi, Thu mua bấm đồng ý trên màn Đơn mua hàng.
- Thư đơn mua thêm một nút mở thẳng đơn trong cổng. Bên nào không dùng cổng thì vẫn nhận thư và PDF như cũ.
- Không trả lời thì chỉ nhắc Thu mua, không chặn đơn hay việc nhận hàng.

## 2. Nhà cung cấp tự cập nhật bảng giá
- Hiện các món đang mua của họ, giá đang áp dụng, đơn vị mua đang dùng. Họ nhập giá mới, ngày áp dụng, lý do, kèm bảng giá PDF hoặc Excel.
- Giá gửi lên là ĐỀ NGHỊ, không ghi thẳng vào Bảng giá. Đơn vị mua khoá theo quy đổi đang khai để tránh nhầm giá một túi thành giá một gram; muốn đổi quy cách thì gửi riêng.
- Hệ thống soạn sẵn cho người duyệt: tăng bao nhiêu phần trăm, mỗi tháng tốn thêm bao nhiêu theo lượng mua 3 tháng, món bánh nào bị ảnh hưởng giá vốn, bên khác đang báo giá bao nhiêu.
- Ai duyệt: giảm giá hoặc tăng nhỏ thì Thu mua; tăng từ ngưỡng (đề xuất 5%) thì Giám đốc. Không duyệt thì phải ghi lý do, nhà cung cấp thấy trong cổng.
- Giá mới chỉ áp cho đơn lập từ ngày áp dụng. Đơn đã gửi giữ giá cũ. Đề xuất báo trước tối thiểu 15 ngày, ngắn hơn thì vẫn nhận nhưng gắn nhãn Báo gấp.
- Báo giá món mới đi cùng đường này: tên món, quy cách, giá, ảnh, hạn báo giá. Không tự tạo mã hàng (luật mã 23/12).

## 3. Voucher 100.000 đ cho lần đăng nhập đầu
- Mỗi nhà cung cấp một voucher (theo mã số thuế, không theo email), cấp khi đăng nhập thành công bằng mã 6 số lần đầu. Mở link xem thì chưa tính.
- Ghi rõ tặng công ty, dùng một lần, có hạn 60 ngày, dùng tại quầy, không đổi tiền.
- KHÔNG gắn quà với việc xác nhận công nợ, để lời xác nhận không bị coi là đổi lấy quà.
- Loại hồ sơ không phải nhà cung cấp thật: hoàn ứng, nhân viên, bên nội bộ, bên đã ngừng.
- Có trần tổng và công tắc tắt. Đo: số bên đăng nhập, số voucher đã dùng, số bên quay lại lần hai.
- Lợi thêm: bên chưa có email trên hồ sơ có lý do cung cấp email cho Thu mua.
- Cách xuất hoá đơn, ghi chi phí và thuế của voucher tặng phải do Kế toán xác nhận trước khi bật.

## 4. Việc nên có thêm, xếp theo lợi ích
1. **Tình hình thanh toán:** từng hoá đơn đã nhận, chờ đối chiếu, đã lên đợt chi, đã trả ngày nào. Đây là lý do mạnh nhất để kế toán bên bán tự quay lại, và bớt điện thoại hỏi tiền.
2. **Gửi hoá đơn theo đơn mua:** tải XML và PDF vào đúng đơn, hệ thống báo ngay sai mã số thuế, sai tổng tiền.
3. **Lịch nghỉ và ngày chốt đơn cuối:** nhà cung cấp khai lịch nghỉ Tết, Thu mua thấy khi lập đơn. Cần trước Tết.
4. **Hồ sơ an toàn thực phẩm:** giấy chứng nhận, phiếu kiểm nghiệm, có ngày hết hạn, nhắc trước.
5. **Phản hồi hàng lỗi, hàng thiếu:** kho báo có ảnh, nhà cung cấp trả lời đổi hàng hay trừ tiền.
6. **Thông tin công ty, người liên hệ:** tự đề nghị sửa. Riêng số tài khoản nhận tiền KHÔNG cho đổi qua cổng ở đợt đầu, vì đây là đường lừa chuyển tiền phổ biến.

## 5. Nền phải làm trước (bản 2, theo góp ý của Codex, đã kiểm trên mã)
- **Phiên đăng nhập thật.** `cong_ncc.vao()` hiện chỉ trả link lâu dài, ai được chuyển tiếp link cũng xem được. Mục Đơn mua hàng, Bảng giá, Thanh toán và Voucher bắt buộc có phiên đăng nhập có hạn, gắn đúng nhà cung cấp và công ty, máy chủ kiểm ở mọi đường đọc, PDF và tệp. Link đối chiếu đã gửi giữ quyền như hiện tại, không mở thêm được mục mới.
- **Vào cổng không cần có kỳ đối chiếu.** `cac_cong_cua()` đang bỏ bên chưa có kỳ đã gửi. Đổi điều kiện: email trên hồ sơ (hoặc email nhận mã đã duyệt) và có đơn mua đã duyệt hoặc kỳ đã gửi.

## 6. Luật giữ số đúng
- **Giá thoả thuận tách khỏi giá quan sát.** Đề nghị giá là bản ghi riêng: nhà cung cấp, công ty, món, đơn vị, giá trước thuế, ngày áp dụng, trạng thái (chờ duyệt, đã duyệt, từ chối, đã thay). Chưa duyệt thì không tạo Supplier Quotation, để Atelier không xếp hạng giá chưa duyệt. Duyệt rồi mới tạo báo giá đã gửi; mỗi phiên bản giá có ngày bắt đầu và ngày kết thúc. Giá cũ còn dùng tới hết ngày trước khi giá mới áp dụng, không bị loại ngay lúc duyệt. Atelier và bộ chọn giá đơn mua cùng gọi một hàm chọn phiên bản theo ngày cần tính giá.
- **Thứ tự điền giá vào đơn mua:** giá thoả thuận đã duyệt còn hiệu lực của đúng nhà cung cấp, rồi mới tới giá lần mua trước (`gia_don_mua`), rồi bảng giá chung. Hoá đơn ghi sổ sau vẫn cập nhật giá chung như cũ nhưng không chạm giá thoả thuận, nên không đè được.
- **Giá hiện cho nhà cung cấp** chỉ lấy từ giá thoả thuận hoặc hoá đơn của CHÍNH họ. Không lấy từ `bang_gia` hay `gia_mua.gia_kho` vì đó là giá chung, có thể là giá của bên khác. Mức tăng phần trăm cũng tính trên giá của chính họ.
- **Đơn nháp** lập trước ngày áp dụng thì nhắc người lập có giá mới; **đơn đã gửi** giữ nguyên giá.
- **Trả lời đơn mua** là bản ghi riêng, có người gửi, thời điểm và dấu phiên bản đơn. Đơn sửa đổi thì phải xác nhận lại. Thu mua đồng ý ngày giao mới thì đi qua `don_mua_cho.hen_lai()`, không mở đường thứ hai.
- **Voucher:** bản ghi quyền nhận quà, khoá duy nhất theo chương trình và mã số thuế đã chuẩn hoá, dùng chung cho mọi hồ sơ và mọi email. Tạo quyền, kiểm trần tổng và cấp mã trong cùng một giao dịch; gọi lại trả đúng mã cũ. Không có mã số thuế thì chờ Thu mua xác minh.

## 7. Thứ tự đề xuất (bản 2)
- Đợt 1: phiên đăng nhập, Đơn mua hàng, Tình hình thanh toán (chỉ đọc), voucher lần đầu, lịch nghỉ Tết.
- Đợt 2: cập nhật bảng giá, báo giá món mới.
- Đợt 3: gửi hoá đơn theo đơn, hồ sơ an toàn thực phẩm, phản hồi hàng lỗi.
