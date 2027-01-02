# Tài chính

## Xem tổng quan tài chính
Từ khoá: tài chính, tổng quan, tiền công ty, bao nhiêu tiền, lãi lỗ, công nợ, chờ chi, dashboard, finance

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, người Giám đốc chọn | Tổng quan tài chính (/tong-quan-tai-chinh) | ô từng thẻ |

Một màn trả lời: công ty đang có bao nhiêu tiền, tuần này tiền vào ra thế nào, tháng này lãi lỗ ra sao, ai nợ mình, mình nợ ai.

**Các bước**
1. Trang chủ, phân hệ Tài chính, bấm Tổng quan tài chính.
2. Đọc thẻ đầu: tổng tiền, chia ngân hàng và tiền mặt.
3. Bấm một thẻ để mở màn chi tiết: Tiền hiện có, Dòng tiền, Lãi lỗ tháng, Khách nợ mình, Mình nợ nhà cung cấp, Chờ chi.

**Lưu ý**
- Dòng vàng "Còn N tài khoản, két chưa chốt số dư đầu" nghĩa là tổng chưa đủ: vào Cài đặt tài chính để chốt.
- Thẻ nào ghi "Chưa đọc được" là phần đó lỗi, các thẻ khác vẫn đúng. Báo kỹ thuật.
- Dòng đỏ "Có N tài khoản, két chưa tính được" khác với dòng vàng "chưa chốt": máy không đọc được số lúc này, tổng đang thiếu phần đó. Mở lại sau ít phút; vẫn vậy thì báo kỹ thuật.
- Tiền khách gửi trước là tiền của khách, chưa phải của mình.
- Màn Tổng quan và Tiền hiện có tự cập nhật mỗi phút khi đang mở: tiền ngân hàng đổi ngay khi SePay báo giao dịch về app, số dư Shinhan lấy thẳng từ SePay (mới tối đa 1 phút).
- Thẻ Khách nợ mình gồm cả hoá đơn đã nằm trong phiếu đòi nợ chờ thu, nên có thể lớn hơn số trên màn Công nợ (màn đó chỉ cộng hoá đơn chưa gom phiếu).

## Xem tiền hiện có từng tài khoản, từng két
Từ khoá: tiền mặt, tiền ngân hàng, số dư, két, quỹ, SePay, khớp, lệch, tạm ứng, OCB, ACB, MB, Shinhan, cash, bank balance

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, người Giám đốc chọn | Tiền hiện có (/tien-hien-co) | [[Chốt số dư ở Cài đặt tài chính]] |

Số dư = số đã chốt cuối một ngày, cộng tiền vào, trừ tiền ra từ hôm sau.

Chốt số dư: nhập số dư CUỐI NGÀY của ngày chốt (ví dụ số dư cuối ngày 31/10, chọn ngày 31/10). Giao dịch trong chính ngày chốt đã nằm trong số đó nên app chỉ cộng trừ từ ngày hôm sau. Shinhan không cần chốt vì SePay báo thẳng số dư.

**Các bước**
1. Mở Tiền hiện có. Ba nhóm: Ngân hàng công ty, Tài khoản tạm ứng, Tiền mặt.
2. Mỗi dòng ghi mốc chốt, tiền vào, tiền ra và số dư.
3. Đọc chip: Khớp SePay (xanh), Lệch SePay kèm số (vàng), Chưa chốt.

**Lưu ý**
- Ngân hàng tính theo giao dịch SePay. MB, OCB, ACB: SePay không báo số dư nên không có chip khớp. Shinhan: lấy luôn số SePay báo, kể cả khi chưa chốt số dư đầu (từ v688, ghi "Số dư SePay báo, chưa chốt số dư đầu"); bản tin Tiền cuối ngày cộng số này.
- Két: cộng tiền mặt vào két đúng như màn Chốt ca, trừ phiếu nộp quỹ đã giao. Dòng Chốt ca ghi số thu ngân đếm lần gần nhất để so.
- Quỹ công ty: cộng phiếu nộp quỹ đã ký nhận, cộng trừ thu chi tiền mặt kế toán đã ghi sổ. Tiền khách nạp hoặc đặt cọc tại quầy đã tính ở két nên không cộng lần nữa vào quỹ.
- Chi tiền mặt không qua app thì app không thấy. Đếm lại rồi chốt lại số dư.

## Chốt số dư đầu cho tài khoản, két, quỹ
Từ khoá: chốt số dư, số dư đầu, số dư ban đầu, chốt lại, đếm két, mốc chốt, opening balance

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, người Giám đốc chọn | Cài đặt tài chính (/cai-dat-tai-chinh) | [[Chốt số dư]], [[Lưu mốc chốt]] |

**Các bước**
1. Mở Cài đặt tài chính.
2. Ở tài khoản hoặc két cần chốt, bấm [[Chốt số dư]] (đã có mốc thì nút là [[Chốt lại]]).
3. Chọn ngày ở ô Số dư cuối ngày, gõ Số dư (gõ 1.628.400.000 hay 1628400000 đều được), ghi chú nếu cần.
4. Bấm [[Lưu mốc chốt]]. Không chốt nữa thì bấm [[Thôi]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Ngày chốt không được sau hôm nay. | Chọn hôm nay hoặc ngày trước |
| Gõ số dư bằng số, ví dụ 1.628.400.000. | Gõ lại bằng số |

**Lưu ý**
- Ngân hàng: lấy số dư cuối ngày trên sao kê của chính ngày chốt.
- Chốt lại là thêm mốc mới, mốc cũ vẫn giữ ở mục Các mốc trước.

## Xem quỹ tiền mặt công ty
Từ khoá: quỹ tiền mặt, quỹ công ty, tiền trong quỹ, lịch sử quỹ, két công ty, cash fund, petty cash

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc, người Giám đốc chọn | Quỹ tiền mặt công ty (/quy-tien-mat-cong-ty) | [[Kiểm quỹ]], [[Nộp vào ngân hàng]] |

Quỹ cộng biên nhận nộp tiền mặt đã ký nhận, cộng trừ phiếu thu chi và bút toán tiền mặt. Không có ô nào gõ tay số dư.

**Các bước**
1. Trang chủ, khối Kế toán, ô Quỹ tiền mặt công ty. Hoặc màn Tiền hiện có, bấm dòng Quỹ công ty.
2. Đọc số tiền đang có và chip lần kiểm quỹ gần nhất.
3. Mục Gần đây: từng khoản vào, ra kèm người, giờ; khoản nộp ngân hàng có chip Chờ tiền về hoặc Đã khớp SePay.

**Lưu ý**
- Quỹ chưa chốt số dư đầu thì chốt ở Cài đặt tài chính trước.
- Ba tài khoản hạch toán (quỹ 111x, tiền thiếu chờ xử lý, tiền thừa chờ giải quyết) chọn một lần ở mục Tài khoản hạch toán quỹ cuối màn; để trống thì máy dùng 1111, 1381, 3381.

## Kiểm quỹ tiền mặt công ty
Từ khoá: kiểm quỹ, đếm quỹ, sửa số quỹ, lệch quỹ, thiếu quỹ, thừa quỹ, bảng kê mệnh giá, chênh lệch quỹ, cash count

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc | Quỹ tiền mặt công ty (/quy-tien-mat-cong-ty) | [[Kiểm quỹ]], [[Lưu kiểm quỹ]] |

Muốn sửa số quỹ thì đếm tiền thật. Lệch thì máy ghi bút toán chênh lệch, kèm người, giờ, lý do.

**Các bước**
1. Bấm [[Kiểm quỹ]], gõ số tờ từng mệnh giá.
2. Đọc Máy tính quỹ đang có, Đếm được, Thiếu hoặc Thừa.
3. Lệch thì chọn lý do: [[Chi chưa nhập app]], [[Thu chưa nhập app]], [[Lần trước đếm sai]] hoặc [[Chưa rõ]]; ghi thêm, đính ảnh nếu có.
4. Bấm [[Lưu kiểm quỹ]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Quỹ lệch ...: chọn lý do lệch. | Chọn một lý do |
| Lý do Chưa rõ: ghi thêm vài chữ để Giám đốc biết đã kiểm những gì. | Ghi thêm |
| Hôm nay vừa chốt số dư quỹ, số chốt đã là số đếm. Kiểm quỹ từ ngày mai. | Kiểm quỹ ngày mai |
| Chưa chọn tài khoản thiếu chờ xử lý. / thừa chờ giải quyết. | Chọn ở mục Tài khoản hạch toán quỹ |

**Lưu ý**
- Lệch từ 2.000.000 đ trở xuống: máy ghi ngay, Ban giám đốc thấy trong tin Tiền cuối ngày.
- Lệch quá 2.000.000 đ: chờ Giám đốc duyệt, quỹ giữ số cũ tới khi duyệt. Giám đốc bấm [[Duyệt, ghi nhận chênh lệch]] hoặc [[Trả lại, nhờ đếm lại]]. Người kiểm không tự duyệt.
- Ghi xong không sửa, không xoá. Ngưỡng duyệt: việc này do giám đốc quyết.

## Nộp tiền mặt vào ngân hàng
Từ khoá: nộp tiền mặt vào ngân hàng, nộp tiền vào tài khoản, gửi tiền ngân hàng, giấy nộp tiền, chuyển quỹ vào tài khoản, cash deposit

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc | Quỹ tiền mặt công ty (/quy-tien-mat-cong-ty) | [[Nộp vào ngân hàng]], [[Lưu và trừ quỹ]] |

Quỹ trừ ngay lúc lưu. Tiền về tài khoản thì máy tự ghép giao dịch SePay cùng số tiền.

**Các bước**
1. Bấm [[Nộp vào ngân hàng]].
2. Gõ Số tiền, chọn tài khoản nhận, chọn Ngày nộp.
3. Chụp ảnh giấy nộp tiền của ngân hàng (bắt buộc), ghi người mang đi nộp nếu không phải mình.
4. Bấm [[Lưu và trừ quỹ]], đọc lại hộp hỏi rồi đồng ý.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Quỹ chỉ còn ..., không nộp được .... Kiểm quỹ trước nếu tiền thật nhiều hơn. | Sửa số tiền hoặc kiểm quỹ |
| Đính ảnh giấy nộp tiền của ngân hàng. | Chụp ảnh |
| Ngày nộp ... không sau mốc chốt quỹ .... | Chọn ngày sau mốc |

**Lưu ý**
- Máy ghép khoản cùng tài khoản, cùng số tiền, trong 3 ngày kể từ ngày nộp. Khoản đã ghép không bị báo là tiền chưa gắn chứng từ.
- Quá 2 ngày chưa thấy tiền về thì nhóm Zalo Kế toán nhận tin lúc 08:10.
- Ghi nhầm số tiền hoặc tài khoản nhận: ở mục Gần đây bấm [[Huỷ phiếu]] trên dòng phiếu đó, ghi lý do, rồi lập lại phiếu đúng. Phiếu kiểm quỹ đã ghi thì chỉ Giám đốc huỷ.

## Xem dòng tiền vào ra từng ngày
Từ khoá: dòng tiền, tiền vào, tiền ra, thu chi, chuyển nội bộ, khoản lớn nhất, cash flow

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, người Giám đốc chọn | Dòng tiền (/dong-tien) | [[7 ngày]], [[30 ngày]] |

**Các bước**
1. Mở Dòng tiền, chọn [[7 ngày]] hoặc [[30 ngày]].
2. Đọc ba số: Tiền vào, Tiền ra, Còn lại. Cột xanh là vào, đỏ là ra.
3. Kéo xuống xem Từng ngày và các khoản vào, ra lớn nhất.

**Lưu ý**
- Chuyển tiền giữa các tài khoản của mình (MB công ty sang OCB tạm ứng) bị bỏ ra, không tính là vào hay ra. Máy chỉ coi là chuyển nội bộ khi hai bên cùng mã giao dịch hoặc cùng nội dung chuyển; khách chuyển vào và mình trả nhà cung cấp trùng số tiền vẫn tính là vào và ra.
- Ghi nội dung chuyển nội bộ rõ ràng (ví dụ "VAGABOND NAP QUY TAM UNG T10") để máy nhận ra.
- Tiền vào gồm ngân hàng, tiền mặt vào két và tiền mặt kế toán thu vào quỹ; tiền ra gồm ngân hàng và chi tiền mặt từ quỹ.
- Rút tiền ngân hàng về quỹ, hoặc nộp tiền quỹ vào ngân hàng, hiện ở cả tiền vào và tiền ra nên Còn lại không đổi.

## Xem dự báo tiền 30 ngày tới
Từ khoá: dự báo, 30 ngày, đủ tiền trả, nợ đến hạn, tuần tới, forecast

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, người Giám đốc chọn | Dự báo 30 ngày (/du-bao-30-ngay) | không có |

Tiền đang có, cộng nợ khách, trừ nợ nhà cung cấp đến hạn từng tuần và hồ sơ thanh toán đã duyệt, đang chờ duyệt.

**Lưu ý**
- Có hai số cuối: nếu khách trả hết nợ, và nếu khách chưa trả.
- Dòng vàng "Chưa đọc được: ..." nghĩa là phần đó lỗi lúc đọc: máy không đoán bằng 0 và không ra số cuối kỳ. Mở lại sau ít phút, vẫn vậy thì báo kỹ thuật.
- Nợ nhà cung cấp đã nằm trong hồ sơ thanh toán chỉ trừ một lần.
- Chưa tính tiền bán hàng mới và lương sắp trả.

## Xem lãi lỗ tháng
Từ khoá: lãi lỗ, lợi nhuận, doanh thu, giá vốn, chi phí, lãi gộp, lãi ròng, profit and loss, P&L

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, người Giám đốc chọn | Lãi lỗ tháng (/lai-lo-thang) | ‹ › đổi tháng |

**Các bước**
1. Mở Lãi lỗ tháng. Cột đầu là tháng đang xem, cột xám là tháng trước.
2. Bấm ‹ để xem tháng trước.

**Lưu ý**
- Số lấy từ sổ cái: khoản kế toán chưa ghi sổ thì chưa có.
- Tháng đang chạy có dòng vàng nhắc số còn thay đổi.

## Xem food cost, prime cost và tỉ lệ hao hụt
Từ khoá: food cost, prime cost, giá vốn trên doanh thu, hao hụt, hao hụt kiểm kê, xuất huỷ, chi phí huỷ, tiền huỷ tháng, huỷ bán thành phẩm, bất thường, tỉ lệ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, người Giám đốc chọn | Tỉ lệ giá vốn và hao hụt (/ti-le-gia-von-va-hao-hut) | [[Mở Dữ liệu hao hụt]] |

**Bốn ô**
| Ô | Cách tính |
|---|---|
| Food cost | Giá vốn chia doanh thu thuần |
| Prime cost | Giá vốn cộng chi phí nhân viên, chia doanh thu thuần. Gồm cả lương trả qua đơn vị thuê ngoài, tính vào đúng tháng lương ghi trên hoá đơn |
| Xuất huỷ | Giá trị xuất huỷ chia doanh thu thuần |
| Hao hụt kiểm kê | Hàng thiếu khi kiểm kê chia nguyên liệu đã dùng |

**Khối Chi phí huỷ**
- Tổng tiền hàng huỷ trong tháng, chia theo nơi huỷ, theo món, theo lý do. Tính theo giá vốn nguyên liệu.
- Bán thành phẩm bị huỷ hiện đúng tên và số gram của nó, dù kho trừ bằng nguyên liệu.
- Chưa nằm trong số trên: nguyên liệu của mẻ huỷ đã tính vào lần kiểm kê, hoặc kho không đủ để trừ. Số này tạm tính, không cộng vào tổng.
- Khối chỉ có số khi bếp, kho lập phiếu Xuất huỷ.

**Lưu ý**
- Prime cost ghi chưa có: tháng đó chưa có hoá đơn lương. Hoá đơn thường về đầu tháng sau.
- Kho có chip Bất thường: tỉ lệ quá cao, thường là lần đếm đầu sau khi dựng kho. Kiểm lại phiếu kiểm kê.
- Số còn tạm tính tới khi bếp ghi đủ lệnh, cân thật, kiểm kê đều. Bấm [[Mở Dữ liệu hao hụt]] xem còn thiếu gì.

## Chọn ai được xem phân hệ Tài chính
Từ khoá: quyền tài chính, ai xem được, kế toán trưởng, người được xem, phân quyền

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc | Cài đặt tài chính (/cai-dat-tai-chinh) | [[Lưu người được xem]] |

**Các bước**
1. Mở Cài đặt tài chính, kéo xuống mục Ai được xem Tài chính.
2. Tích người cần cho xem (ví dụ kế toán trưởng).
3. Bấm [[Lưu người được xem]].

**Lưu ý**
- Giám đốc luôn xem được. Không tích ai thì chỉ Giám đốc xem.
- Người được chọn cũng chốt được số dư, nhưng không chọn thêm người khác được.
- Ai được xem: việc này do giám đốc quyết.

## Tin Zalo của phân hệ Tài chính
Từ khoá: tin tài chính, tiền cuối ngày, két lệch, tiền ra chưa có chứng từ, bản tin tuần, lãi lỗ tháng, zalo bot

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, kế toán | Nhóm Zalo; chọn nhóm nhận ở Cài đặt lõi, mục Thông báo | Tin nhận |

| Tin | Lúc gửi | Nhóm nhận |
|---|---|---|
| Tiền cuối ngày | 23:35 mỗi tối | Ban giám đốc |
| Tiền ra khỏi tài khoản công ty chưa có chứng từ | 08:00 mỗi sáng | Kế toán, Ban giám đốc |
| Két lệch tiền mặt khi chốt ca | Ngay khi chốt ca | Ban giám đốc, Kế toán |
| Bản tin tiền tuần | Thứ Hai 08:00 | Ban giám đốc |
| Lãi lỗ tháng | Ngày 05, 08:00 | Ban giám đốc |
| Kiểm quỹ lệch quá 2 triệu, chờ giám đốc duyệt | Ngay khi kế toán kiểm quỹ | Ban giám đốc |
| Tiền mặt đã nộp ngân hàng chưa thấy về | 08:10 mỗi sáng | Kế toán |

**Lưu ý**
- Két lệch: báo khi tiền mặt lệch từ 50.000 đ (dư hay thiếu), hoặc ca mở quá 24 giờ mới chốt.
- Tiền ra chưa có chứng từ: khoản đã đi qua phiếu chi, bút toán trên app thì không báo. Từ bản 675 tin chỉ nhắc khoản từ 01/11/2026 và gom theo nhóm việc, xem mục Dọn tin tiền vào, tiền ra chưa có chứng từ.
- Nhóm nào nhận tin nào: Cài đặt lõi, mục Thông báo, tích ở phần Tin nhận.
- Nhóm cửa hàng không nhận tin có số tiền.

## Dọn tin tiền vào, tiền ra chưa có chứng từ
Từ khoá: tiền vào chưa gắn chứng từ, tiền ra chưa có chứng từ, dọn tin kế toán, khoản cũ, tiền đối tác, chuyển nội bộ, thẻ Visa, nộp thuế

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Nhóm Zalo kế toán; Đối chiếu ngân hàng trên Desk | [[Đối chiếu]] |

Hai tin 08:00 chỉ nhắc khoản từ 01/11/2026. Khoản cũ hơn không nhắc nữa, cần thì xem ở Đối chiếu ngân hàng. Tin gom theo nhóm việc, nhóm nhiều tiền đứng trước, mỗi nhóm ghi sẵn việc cần làm. Nhóm Chưa rõ nguồn, Chưa rõ nội dung đứng cuối, kể 5 khoản lớn nhất.

**Các nhóm**
- Tiền vào: Chuyển nội bộ giữa tài khoản công ty; Tiền đối tác về (Grab, ShopeeFood, OnePay, Xanh SM, beFood, Payoo, thẻ Shinhan); Khách chuyển cho đơn chưa có hoá đơn; Chưa rõ nguồn.
- Tiền ra: Trả nhà cung cấp chưa nối phiếu chi; Trừ thẻ Visa (Meta, phần mềm, phí ngoại tệ); Nộp thuế, phí nhà nước; Chưa rõ nội dung.

**Lưu ý**
- Tin tiền vào chỉ tính tài khoản chính. Tiền vào quỹ tạm ứng đi luồng hoàn ứng riêng.
- Phiếu chi trả nhà cung cấp đã xác nhận đã chuyển, đã chọn đúng dòng sao kê thì máy tự nối vào Đối chiếu ngân hàng (lúc xác nhận và lúc 07:40). Máy chỉ đối chiếu, không đổi bút toán.
- Máy không nối khi dòng sao kê khác tài khoản chi, ít tiền hơn phiếu, hoặc đã thuộc chứng từ khác. Lý do ghi một lần trên dòng thời gian của phiếu chi; kế toán nối tay ở Đối chiếu ngân hàng.

