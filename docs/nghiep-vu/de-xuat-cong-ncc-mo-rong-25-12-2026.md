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

## 5. Thứ tự đề xuất
- Đợt 1: Đơn mua hàng, Tình hình thanh toán (chỉ đọc), voucher lần đầu.
- Đợt 2: cập nhật bảng giá, báo giá món mới, lịch nghỉ Tết.
- Đợt 3: gửi hoá đơn, hồ sơ an toàn thực phẩm, phản hồi hàng lỗi.

## Câu hỏi cho Codex
1. Supplier Quotation có đủ để giữ đề nghị giá không? Bản nháp đang được Atelier coi là giá tham khảo, và Supplier Quotation không có ngày bắt đầu áp dụng từng dòng.
2. Item Price mua có thể không gắn nhà cung cấp, và hoá đơn mua ghi sổ tự cập nhật bảng giá. Một hoá đơn giá cũ ghi sổ SAU ngày áp dụng giá mới có đè giá mới không? Hai nhà cùng bán một món thì giá của bên nào được điền?
3. Xác nhận đơn và đề nghị ngày giao nên lưu ở ô trên Purchase Order hay bản ghi riêng? Đơn sửa đổi (amend) sau khi đã xác nhận thì lời xác nhận cũ xử lý sao?
4. Voucher: khoá theo mã số thuế thế nào để hai người cùng công ty đăng nhập cùng lúc chỉ ra một mã? Hồ sơ trùng mã số thuế, hồ sơ không có mã số thuế thì sao?
5. Đơn mua hàng lộ gì qua link xem không cần mã? Có nên bắt đăng nhập bằng mã cho mục Đơn mua hàng và Bảng giá không?
6. Thứ tự ba đợt có hợp lý không? Còn thiếu việc nào mang lợi ích lớn hơn?
