# Sổ tay theo từng bản phát hành

Tệp bắt đầu bằng dấu gạch dưới nên trợ lý và màn Sổ tay KHÔNG nạp. Đây là sổ
đối chiếu: mỗi bản deploy (APPVER) có một mục `## vNNN` liệt kê tên các mục sổ
tay đã thêm hoặc sửa cho bản đó, đúng từng chữ như dòng `## ` trong chương.

Anh Việt chốt 08/11/2026: mỗi lần deploy gì cũng phải kèm hướng dẫn trong sổ tay.
Ca kiểm `thu_so_tay_phien_ban_645` đọc APPVER trên nhánh và chặn bàn giao khi
bản đó chưa có mục ở đây, hay tên mục ghi ở đây không có trong sổ tay.

Bản chỉ sửa lỗi ngầm, nhân viên không thao tác gì khác, thì ghi đúng một dòng
`- Không đổi thao tác: <lý do>` thay cho tên mục.

## v1421
- Kiểm kê kho: tạo phiếu và đếm hàng
Mới: Phiếu Kho D1, Kho NVHTN tự đếm, lệch dưới 2 triệu thì chốt xong vào sổ kho luôn, không chờ duyệt. Lệch nhiều hơn vẫn chờ kế toán. | Kiểm kê kho: tạo phiếu và đếm hàng
Việc Sales / Quầy: Đếm trong ngày, xem lại đơn vị rồi bấm Chốt phiếu. Vào sổ rồi thì không sửa trên app được. | Kiểm kê kho: tạo phiếu và đếm hàng
Việc Kế toán / Thu mua: Chỉ còn phiếu cửa hàng lệch từ 2 triệu hoặc có món chưa có giá vốn nằm ở Việc cần làm để ghi sổ. | Kiểm kê kho: tạo phiếu và đếm hàng

## v1420
- Phiếu nào cần đếm, phiếu nào còn chờ hàng về
- Thu mua in sẵn phiếu nhập kho nháp từ đơn mua
- Giao dư nhiều: phần dư chờ Thu mua duyệt
- Xác nhận hàng chuyển về kho tôi
Mới: Màn Nhập kho tách hai khối Cần đếm và Chờ hàng về. Hoá đơn hay ảnh phiếu giao về thì app báo đúng người giữ kho, số điền sẵn. | Phiếu nào cần đếm, phiếu nào còn chờ hàng về
Mới: Phiếu chuyển về Kho D1, Kho NVHTN quá 48 giờ không ai báo thiếu thì máy tự đóng, vẫn khai lệch được sau đó. | Xác nhận hàng chuyển về kho tôi
Sửa: Nhắc đếm hàng chuyển tới, phiếu kiểm kê chờ duyệt chỉ báo trong app, không vào nhóm Zalo nữa. | Xác nhận hàng chuyển về kho tôi
Sửa: Thu mua xác nhận đơn phần giao dư ở nút nào thì hàng cũng vào kho luôn, không còn nằm nháp. | Giao dư nhiều: phần dư chờ Thu mua duyệt
Việc Bếp / Kho: Mở Nhập kho, chỉ lo khối Cần đếm: đếm, sửa số, bấm Xác nhận nhập kho. | Phiếu nào cần đếm, phiếu nào còn chờ hàng về
Việc Kế toán / Thu mua: Đơn quá hẹn báo trên app lúc 08:00. Mở Đơn mua hàng, hẹn lại ngày giao hoặc bấm Huỷ phần chưa giao. | Phiếu nào cần đếm, phiếu nào còn chờ hàng về

## v1418
- Phiếu thưởng: lập từ màn Biến động nhân sự
- Thưởng nhân viên cộng vào kỳ lương
- Khoá kỳ tự động và gửi tệp tính lương
- Xem KPI và hoa hồng của tôi
- Xem hoa hồng giới thiệu của nhân viên
Sửa: Phiếu thưởng chuyển hẳn sang Nhân sự, Biến động nhân sự. Chỉ kế toán trưởng và giám đốc thấy, không còn hiện ở Thanh toán nội bộ. | Phiếu thưởng: lập từ màn Biến động nhân sự
Sửa: Số tiền hoa hồng, tệp tính lương chỉ mở cho kế toán trưởng, giám đốc và chính người nhận. Quản lý vẫn chấm điểm, vẫn đổi người giới thiệu nhưng không thấy tiền. | Xem KPI và hoa hồng của tôi
Việc Kế toán / Thu mua: Phiếu chi có khoản lương, thưởng nay do giám đốc duyệt bước đầu, kế toán trưởng duyệt bước chi. Người lập vẫn theo dõi được phiếu của mình. | Thưởng nhân viên cộng vào kỳ lương

## v1414
- Không đổi thao tác: sửa kiểu ô "Còn thiếu lúc máy xuất hoá đơn" để cập nhật site không hỏng (bảng Hoá đơn bán hàng đã chạm trần độ rộng).

## v1413
- Đối soát đối tác: máy đọc thẳng Gmail của tiệm
- Đối soát đối tác: máy tự khớp, tự đọc lại, tự xác nhận
Mới: Máy đọc thẳng báo cáo Shinhan và đối tác khác từ Gmail gốc của tiệm, không còn sót khi bản chuyển tiếp bị từ chối. Chạy sau khi Giám đốc khai mật khẩu ứng dụng. | Đối soát đối tác: máy đọc thẳng Gmail của tiệm
Sửa: Kế toán đã chọn tay tiền GrabFood mà thiếu đúng một lượt voucher làm lại thì hệ thống tự hết báo lệch, không cần bấm Bỏ lựa chọn. | Đối soát đối tác: máy tự khớp, tự đọc lại, tự xác nhận
Sửa: Tệp Payoo cũ trước đây báo lỗi mọi dòng nay hệ thống đọc được, tự đọc lại, kể cả dòng cấn trừ phí tối thiểu. Bảng kê Xanh SM tháng 9 cũng hết báo lỗi chuyến. | Đối soát đối tác: máy tự khớp, tự đọc lại, tự xác nhận

## v1412
- Phòng Sales trên Hôm nay của giám đốc
Sửa: Khối Éclair Tôm Tươi vẽ lại: việc gấp nhất nằm đầu bằng số lớn cạnh hình Éclair, bánh mùa xem bằng ảnh, món hết gom một dòng. | Phòng Sales trên Hôm nay của giám đốc

## v1411
- Madeleine: khách điền form quảng cáo
Mới: Madeleine: khách điền form trong quảng cáo Facebook mà chưa nhắn tin tự vào Chưa trả lời, có sẵn số để Sales gọi hoặc nhắn Zalo. | Madeleine: khách điền form quảng cáo
Việc Sales / Quầy: Thấy khách có nhãn Form quảng cáo thì bấm Gọi điện hoặc Nhắn Zalo, xong bấm Đã liên hệ. Khách chưa nghe máy thì bấm Nhắc lại sau. | Madeleine: khách điền form quảng cáo

## v1410
- Phiếu mẻ lớn: giao công thức đã chốt cho bếp
- Món thử của R&D: ghi giấy rồi chụp
Mới: Món đang thử, món đã chốt Đạt có nút In phiếu mẻ lớn: số cần cân nhân sẵn từ mẻ thử, kèm cách làm và lưu ý của R&D. | Phiếu mẻ lớn: giao công thức đã chốt cho bếp
Sửa: Chữ chìm dưới nền mọi giấy bếp không còn sai phông ở chữ có dấu. | Món thử của R&D: ghi giấy rồi chụp
Việc Bếp / Kho: R&D đánh dấu Đạt trên tờ thử rồi chụp gửi nhóm Zalo. Mở Món đang thử, chọn món, bấm In phiếu mẻ lớn, giao bếp. Bếp ghi cột Cân thật, chụp gửi lại nhóm. | Phiếu mẻ lớn: giao công thức đã chốt cho bếp

## v1409
- Hộ chiếu bánh, tích hành tinh theo giá trị hoá đơn (Le Passeport Vagabond)
- Khách hỏi về hành tinh và quà của hộ chiếu bánh
Sửa: Khách tính tiền tại quầy xong là thấy hành tinh ngay trên trang Thành viên, mờ và ghi Chờ. Bill ghi sổ xong thì hành tinh sáng lên và được chọn quà. | Hộ chiếu bánh, tích hành tinh theo giá trị hoá đơn (Le Passeport Vagabond)
Việc Sales / Quầy: Gắn khách bằng số điện thoại trước khi tính tiền, rồi mời khách mở trang Thành viên xem hành tinh vừa có. | Khách hỏi về hành tinh và quà của hộ chiếu bánh

## v1408
- Nhận đơn khách gọi món tại bàn qua QR
- Chọn tiếng chuông báo đơn gọi món tại bàn
Mới: Khách gọi món hay xin tính tiền qua QR thì điện thoại thu ngân, quản lý đang trong ca báo ngay, ghi rõ bàn nào, cần gì. Quá 3 phút chưa ai nhận thì báo lại cho cả ca. | Nhận đơn khách gọi món tại bàn qua QR
Sửa: Nhóm Zalo không còn nhận tin khách gọi món, khách cần trợ giúp. Xem lại ở chuông trong app. | Nhận đơn khách gọi món tại bàn qua QR
Sửa: Tắt chuông máy quầy chỉ có hiệu lực trong ngày, sáng hôm sau chuông tự bật lại. | Chọn tiếng chuông báo đơn gọi món tại bàn
Việc Sales / Quầy: Bật thông báo của app trên điện thoại trước khi vào ca. Nghe báo thì bấm vào, màn Bán tại quầy mở ra để nhận đơn. | Nhận đơn khách gọi món tại bàn qua QR

## v1407
- Màn hình khách ở quầy: bill, mã QR và quảng cáo
Sửa: Màn hình khách ở quầy tự phủ kín, không còn thanh địa chỉ và thanh tác vụ, không phải chạm vào màn phụ. Tải lại app thì màn khách nhận bill mới ngay. | Màn hình khách ở quầy: bill, mã QR và quảng cáo
Sửa: Màn hình khách chỉ quảng cáo món quầy đang có, đúng giá của quầy. Món không bán hoặc đã hết thì tự gỡ. | Màn hình khách ở quầy: bill, mã QR và quảng cáo
Việc Sales / Quầy: Tải lại app ở máy quầy, mở Tính tiền, bấm Mở ở ô Màn hình khách rồi bấm tiếp một lần bất kỳ trên màn Tính tiền. | Màn hình khách ở quầy: bill, mã QR và quảng cáo

## v1406
- Tin Zalo của giám đốc: gọi Claude ngay khi có tin chờ
Mới: Nhân viên nhắn Zalo giám đốc mà máy chưa trả lời được thì hệ thống gọi Claude vào đọc ngay, không đợi tới đầu giờ. Giám đốc dán mã kết nối một lần thì mới chạy. | Tin Zalo của giám đốc: gọi Claude ngay khi có tin chờ

## v1405

- Không đổi thao tác: tin nhân viên gửi đi trong Madeleine đổi từ nền đen chữ trắng sang nền nhạt chữ đen cho dễ đọc.

## v1404
- Khách tự dùng điểm trên link của đơn chat
Sửa: Sales sửa nhầm phí giao hay món rồi sửa lại thì số điểm khách đã dùng về như cũ, đơn khách đã trả đủ không báo thiếu tiền nữa. | Khách tự dùng điểm trên link của đơn chat

## v1403
- Chọn hạn dùng, bảo quản, dị ứng của món
- Chuẩn chung bảo quản, hạn dùng của từng loại bánh
- Thẻ Bánh: dị ứng và bảo quản
Mới: Mỗi loại bánh có chuẩn chung về bảo quản, hạn dùng, dị ứng. Hệ thống đề xuất sẵn theo nhóm bánh, không ai sửa thì dùng luôn. | Chuẩn chung bảo quản, hạn dùng của từng loại bánh
Mới: Tem bánh có hạn dùng và dị ứng cho mọi bánh, chữ dài thì có tem phụ; trang đặt bánh báo rõ bánh có rượu. | Chuẩn chung bảo quản, hạn dùng của từng loại bánh
Việc Bếp / Kho: Croissant, chocolatine, bánh nướng có nhân giữ tủ đông tối đa 30 ngày, nướng lại thẳng từ tủ đông. Cần khác thì chọn lại ở Hướng dẫn chế biến. | Chuẩn chung bảo quản, hạn dùng của từng loại bánh

## v1402
- Xe GreenSM, Be: gọi tài xế, đơn tự sang Đã giao
Sửa: Xe gọi từ đơn thì tài xế gọi The Vagabond vào đúng số hotline của Sales. Trước đây app tài xế hiện số đăng nhập Ahamove, không phải hotline. | Xe GreenSM, Be: gọi tài xế, đơn tự sang Đã giao

## v1401
- Hết ngày hệ thống xuất hoá đơn dù còn thiếu thông tin
- Sót hoá đơn: xem và đánh dấu đã soát
- Đơn hôm trước máy tự ghi sổ
- Vì sao đơn còn treo, chưa ghi sổ được
Mới: Hết ngày hệ thống vẫn ghi sổ và xuất hoá đơn dù đơn còn thiếu thông tin. Chỉ chừa đơn tặng chưa duyệt, phiếu tạm tính, đơn 0 đồng. | Hết ngày hệ thống xuất hoá đơn dù còn thiếu thông tin
Mới: Mỗi đêm hệ thống soát từ đơn đặt và từ tiền đã về để tìm đơn chưa có hoá đơn. Xem ở Đơn còn treo, chip Xem, chọn Sót hoá đơn. | Sót hoá đơn: xem và đánh dấu đã soát
Mới: 21:35 mỗi tối hệ thống tự lập và xuất hoá đơn cho đơn đã giao và bill quầy còn sót, kể cả khi chưa thấy tiền. | Sót hoá đơn: xem và đánh dấu đã soát
Việc Kế toán / Thu mua: Mỗi sáng mở Đơn còn treo, phần Sót hoá đơn: bổ sung điều còn thiếu, lập hoá đơn còn sót, hoặc ghi lý do rồi bấm Đánh dấu đã soát. | Sót hoá đơn: xem và đánh dấu đã soát
Việc Sales / Quầy: Vẫn chọn đủ phương thức thanh toán ngay lúc bán. Giao xong nhớ bấm Đã giao, khách không lấy thì huỷ đơn, để đơn không nằm ở Sót hoá đơn. | Sót hoá đơn: xem và đánh dấu đã soát

## v1400
- Không đổi thao tác: chuẩn bị cho bản nền ERPNext mới. Món chưa khai kho riêng vẫn lấy đúng kho mặc định chung sau khi nâng nền.

## v1399
- Madeleine: dạy trợ lý cách nói với khách ngay trên app
Mới: Quản lý Sales sửa cách nói của trợ lý ngay trên app, lưu là dùng; tải Word, PDF lên thì máy rút ý chờ duyệt. | Madeleine: dạy trợ lý cách nói với khách ngay trên app
Sửa: Tiệm đã gửi món hay đang xin thông tin lên đơn thì trợ lý không soạn câu báo hết bánh nữa. | Madeleine: dạy trợ lý cách nói với khách ngay trên app
Sửa: Khách nhắn đã quá 30 phút thì trợ lý không tự gửi gì, chờ Sales xem. | Madeleine: dạy trợ lý cách nói với khách ngay trên app

## v1398
- Mỗi sáng máy tự ghi sổ khoản giám đốc đã duyệt chi
- Chuyển tiền trước, giám đốc duyệt sau: máy tự ghi nhận đã thanh toán
Mới: 07:50 mỗi sáng Financier Kiểm Kế tự ghi sổ hồ sơ thanh toán, phiếu trả trước và dòng lô chi giám đốc đã duyệt khi sao kê đã về đúng mã, đúng số tiền và có uỷ nhiệm chi. | Mỗi sáng máy tự ghi sổ khoản giám đốc đã duyệt chi
Mới: đầu màn Việc cần làm của kế toán có hình Financier Kiểm Kế. | Mỗi sáng máy tự ghi sổ khoản giám đốc đã duyệt chi
Việc Kế toán / Thu mua: Đính uỷ nhiệm chi đầy đủ, hồ sơ giám đốc đã duyệt không cần bấm Ghi nhận đã thanh toán nữa. Chỉ xem các khoản máy để lại. | Mỗi sáng máy tự ghi sổ khoản giám đốc đã duyệt chi

## v1397
- Tin Zalo buổi sáng của Kế toán: mỗi việc một tin
- Tin Zalo gộp theo giờ và nhật ký cuối ngày
Sửa: Tin 09:00 của Kế toán không còn dồn nhiều việc vào một dòng. Mỗi việc một tin ngắn, ghi rõ mấy khoản, bao nhiêu tiền, bấm nút nào, ký tên Financier Kiểm Kế. | Tin Zalo buổi sáng của Kế toán: mỗi việc một tin
Sửa: Thứ Bảy, Chủ nhật, ngày lễ không gửi việc cho Kế toán, việc dồn sang ngày làm việc kế tiếp. Khoản tiền đã nhắc không nhắc lại y nguyên mỗi sáng. | Tin Zalo buổi sáng của Kế toán: mỗi việc một tin
Việc Kế toán / Thu mua: Mở Việc cần làm để xem đủ việc, tin Zalo chỉ báo khoản mới và nhắc lại khoản cũ vào đầu tuần. | Tin Zalo buổi sáng của Kế toán: mỗi việc một tin

## v1396
- Sao kê chưa có chứng từ: khách trả hoá đơn còn nợ
- Sao kê chưa có chứng từ: máy làm giúp lô chi, hồ sơ APP, thẻ Visa, hoá đơn
Mới: Tiền khách chuyển khoản tự khớp vào đúng hoá đơn còn nợ theo số hoá đơn, tên công ty, mã số thuế, kể cả trả nhiều hoá đơn hay trả một phần. | Sao kê chưa có chứng từ: khách trả hoá đơn còn nợ
Mới: Máy chưa chắc thì bày sẵn các hoá đơn có dấu hiệu, Kế toán đánh dấu rồi bấm [[Lập phiếu thu nháp]]. | Sao kê chưa có chứng từ: khách trả hoá đơn còn nợ
Việc Kế toán / Thu mua: Mở Sao kê chưa có chứng từ, bấm khoản khách chuyển, bấm [[Khách trả hoá đơn còn nợ]], chọn hoá đơn, bấm [[Lập phiếu thu nháp]]. Đính ảnh và ghi sổ ở Công nợ phải thu. | Sao kê chưa có chứng từ: khách trả hoá đơn còn nợ

## v1395
- Công nợ phải thu theo công ty, mã số thuế (cho kế toán)
Mới: Công nợ phải thu, Theo công ty: công ty nào đã trả tiền mà sổ chưa trừ vào hoá đơn thì hiện số tiền đó ngay trên dòng và trong Excel. | Công nợ phải thu theo công ty, mã số thuế (cho kế toán)
Việc Kế toán / Thu mua: Mở Công nợ phải thu, bấm Theo công ty. Dòng nào ghi Đã trả, chưa trừ vào hoá đơn thì đối chiếu trước khi đòi. | Công nợ phải thu theo công ty, mã số thuế (cho kế toán)

## v1394
- Mẫu bill mới: tên Vagabond xếp bằng ký tự
Sửa: Hoá đơn, phiếu tạm tính và phiếu làm món in theo mẫu mới, số bàn và số tiền in to, giấy không dài hơn mẫu cũ. | Mẫu bill mới: tên Vagabond xếp bằng ký tự
Việc Sales / Quầy: Tải lại app ở máy quầy, vào Cài đặt, Mẫu in ấn, bấm In thử hoá đơn cho khách và In thử phiếu làm món để xem lề trước khi bán; nhập Tên wifi cho khách và Mật khẩu wifi của điểm bán. | Mẫu bill mới: tên Vagabond xếp bằng ký tự

## v1393
- Phòng Sales trên Hôm nay của giám đốc
Sửa: Trưởng phòng Sales ảo có tên Éclair Tôm Tươi. Khối Phòng Sales, người giao việc và thông báo giao việc, nhắc việc, báo cáo 21 giờ hiện tên này. | Phòng Sales trên Hôm nay của giám đốc

## v1392
- Không đổi thao tác: máy chép nốt ảnh bánh khổ lớn còn nằm trên máy chủ Pancake về ERP, chạy nền đúng một lần.

## v1391
- Không đổi thao tác: lượt tự ghi sản xuất mỗi đêm không còn thử ghi nửa cái bánh khi kho bếp thiếu nguyên liệu; ghi trọn số bánh đủ nguyên liệu, lý do nêu đúng món thiếu.

## v1390
- Gợi ý bài từ câu khách hỏi trong chat
Sửa: Bánh mùa chỉ còn dưới 5 cái, hay chỉ còn hũ sốt cùng tên, thì hệ thống không gợi ý viết bài nữa; bánh hết giữa tuần thì gợi ý đang hiện tự rút. | Gợi ý bài từ câu khách hỏi trong chat

## v1389
- Việc của Kế toán hiện trong Việc cần làm
Sửa: Đơn cũ thời Pancake có sao kê không ghi giờ thì máy tự nhận ra khoản cọc, không báo "Đơn cần soát tiền" từng đơn nữa. | Việc của Kế toán hiện trong Việc cần làm
Mới: Đơn còn nợ mà máy không phân biệt được khách trả thêm hay tiền cọc thì gom một dòng Đơn cần soát tiền cho Kế toán. | Việc của Kế toán hiện trong Việc cần làm

## v1388
- Bán thành phẩm chỉ cân 3 lần
Sửa: Hệ thống đọc phiếu cân chính xác hơn: ảnh giấy giữ nét, lấy đúng số mẻ bếp ghi, nhận cả số gram có ghi kèm số mâm, không còn nhầm ngày. | Bán thành phẩm chỉ cân 3 lần

## v1387
- Ghi sổ kiểm kê báo thiếu hàng, số đếm vào sổ lúc nào
- Ghi sổ phiếu kiểm kê và chọn lý do chênh lệch
- Vì sao bị chặn "Đang có phiếu kiểm kê mở trên những mặt hàng này"
Sửa: Phiếu kiểm kê ghi sổ muộn không còn bị báo âm kho vì giờ bấm nút. Máy lấy giờ chốt đếm, hoặc cuối ngày kiểm nếu chốt hôm sau. | Ghi sổ kiểm kê báo thiếu hàng, số đếm vào sổ lúc nào
Sửa: Ghi sổ kiểm kê không được thì máy kể đủ các món đang thiếu và việc cần làm, không còn câu "Đã xóa sản phẩm không có thay đổi". | Ghi sổ kiểm kê báo thiếu hàng, số đếm vào sổ lúc nào
Sửa: Phiếu kiểm kê trên 100 món chỉ hiện Đã ghi sổ khi tồn đã đổi thật. | Ghi sổ kiểm kê báo thiếu hàng, số đếm vào sổ lúc nào
Sửa: Phiếu kiểm kê đang chờ duyệt không còn khoá phiếu chuyển, phiếu nhập của hàng về sau giờ chốt đếm. | Vì sao bị chặn "Đang có phiếu kiểm kê mở trên những mặt hàng này"
Việc Kế toán / Thu mua: Phiếu kiểm kê chưa ghi được thì đọc danh sách món thiếu, lập đủ phiếu chuyển hàng về kho rồi ghi sổ lại, hoặc bấm Ghi sổ các món còn lại. | Ghi sổ kiểm kê báo thiếu hàng, số đếm vào sổ lúc nào

## v1386
- Không đổi thao tác: sửa nút In thử ở Cài đặt, Mẫu in ấn báo "Chưa đọc được cấu hình bán hàng" khi mở thẳng màn.

## v1385
- Madeleine: trợ lý đọc tư liệu mới, học câu mẫu Sales
- Bộ đề trợ lý: chấm 88 câu, so mô hình Muse Ember
Mới: Trợ lý Madeleine biết chọn giúp khách hai mẫu, nói lý do thật khi khách chê giá, kể đúng hãng chocolate, trái cây của bánh, không giục. | Madeleine: trợ lý đọc tư liệu mới, học câu mẫu Sales

## v1384
- Xem KPI và hoa hồng của tôi
- Hệ thống tự tính hoa hồng Sales, Marketing, Quản lý cửa hàng
Mới: Từ kỳ tháng 01/2027, hệ thống tự tính và lập phiếu hoa hồng cho Sales, Marketing, Quản lý cửa hàng vào sáng ngày 1. Không cần tự khai, không cần bảng kê. | Hệ thống tự tính hoa hồng Sales, Marketing, Quản lý cửa hàng
Mới: Mở KPI của tôi là thấy số đang chạy của tháng, từng khoản tính từ đâu. | Xem KPI và hoa hồng của tôi
Việc Kế toán / Thu mua: Từ ngày 6 mở KPI, soát phiếu máy lập. Phiếu Marketing thì xem tỷ lệ huỷ đơn và điểm đánh giá trên app giao hàng, không đạt thì bấm Bỏ khoản app. | Hệ thống tự tính hoa hồng Sales, Marketing, Quản lý cửa hàng

## v1383
- Đối soát đối tác: máy tự khớp, tự đọc lại, tự xác nhận
- Đối chiếu tiền về của đối tác giao đồ ăn
Mới: Báo cáo Shinhan POS, GrabFood tự khớp với tiền ngân hàng, kể cả Shinhan trả hai khoản và GrabFood thiếu tiền vì voucher làm lại. Đủ bước thì hệ thống tự xác nhận. | Đối soát đối tác: máy tự khớp, tự đọc lại, tự xác nhận
Mới: Tệp đối soát còn lỗi được tự đọc lại mỗi khi cách đọc được sửa, không cần bấm Đọc lại tệp từng nguồn. | Đối soát đối tác: máy tự khớp, tự đọc lại, tự xác nhận
Sửa: Bỏ tin thư đối soát chưa về lúc 12:30 và 18:30, bỏ tin lệch tiền gửi ngay. Việc thật sự quá hạn nằm trong tin buổi sáng của Kế toán, mỗi việc nhắc một lần. | Đối soát đối tác: máy tự khớp, tự đọc lại, tự xác nhận
Việc Kế toán / Thu mua: Mở Đối soát nhà cung cấp, chỉ xem các nguồn còn Lệch tiền về hoặc Cần xử lý. Nguồn đủ bước không cần bấm xác nhận nữa. | Đối soát đối tác: máy tự khớp, tự đọc lại, tự xác nhận

## v1382
- Tin Zalo gộp theo giờ và nhật ký cuối ngày
Sửa: Nhóm Zalo không còn nhận Nhật ký kho, kế toán, bếp, thu mua lúc 22:00. Cần xem phiếu đã ghi sổ thì mở chuông trong app. | Tin Zalo gộp theo giờ và nhật ký cuối ngày

## v1381
- Hôm nay của giám đốc: việc chờ anh, bộ phận, chi phí AI
Sửa: Khoản khai chi phí xe cần xem lại chỉ còn ở Việc cần làm của Kế toán, Thu mua, không hiện ở phần của giám đốc. Câu Nên làm của việc xe ghi đúng từng việc: nhớt, số km, bảo hiểm, kiểm định. | Hôm nay của giám đốc: việc chờ anh, bộ phận, chi phí AI

## v1380
- Đơn hàng: lịch sử thanh toán của đơn
Mới: khách đặt và quẹt thẻ trên web thì Lịch sử thanh toán có ngày giờ quẹt thẻ, trước đây ghi Chưa rõ ngày. | Đơn hàng: lịch sử thanh toán của đơn

## v1379
- Đếm bánh mùa cuối ngày
Mới: Đếm hộp bánh Tết ra 0 thì hệ thống nhắc đếm cả hộp chưa xếp bánh, và báo trước là web sẽ ngưng bán hộp. Vẫn lưu được. | Đếm bánh mùa cuối ngày
Việc Sales / Quầy: Đếm hộp Tết thì đếm cả hộp chưa xếp bánh, kể cả hộp để trong kho. | Đếm bánh mùa cuối ngày

## v1378
- Xem KPI và hoa hồng của tôi
- Xem hoa hồng giới thiệu của nhân viên

## v1377
- Công nợ phải thu theo công ty, mã số thuế (cho kế toán)
Mới: Công nợ phải thu có cách xem Theo công ty: gộp theo mã số thuế trên hoá đơn, khách lẻ một dòng, vẫn thấy người đặt từng tờ. Excel có hai trang: theo công ty và từng hoá đơn. | Công nợ phải thu theo công ty, mã số thuế (cho kế toán)
Việc Kế toán / Thu mua: Mở Công nợ phải thu, bấm Theo công ty. Cần bảng thì chọn ngày rồi bấm Xuất Excel. | Công nợ phải thu theo công ty, mã số thuế (cho kế toán)

## v1376
- Gợi ý bài từ câu khách hỏi trong chat
Sửa: Khối Khách đang hỏi trong chat đếm theo cuộc chat, chỉ tính đơn có đúng món khách hỏi, và ghi rõ số chat chỉ bấm nút có sẵn của quảng cáo. | Gợi ý bài từ câu khách hỏi trong chat

## v1375
- Madeleine: thẻ tự động của Facebook không tính là đã trả lời khách
- Madeleine: không để mất, không để sót tin khách
Mới: Máy tự đọc lại tin trên Facebook, Instagram, Zalo OA, kể cả trả lời story và tin nhắn chờ. Tin nào chưa vào Madeleine thì tự ghi bù, đúng giờ khách nhắn. | Madeleine: không để mất, không để sót tin khách
Mới: Đã mở đọc mà 30 phút chưa ai trả lời thì khách tự về lại Chưa trả lời, tối đa hai lần. Khách chỉ cảm ơn, nhắn ok thì không nhắc. | Madeleine: không để mất, không để sót tin khách
Mới: Chuông khách nhắn nhắc lại 30 phút một lần, từ 7 giờ tới 22 giờ, tới khi có người trả lời. | Madeleine: không để mất, không để sót tin khách
Sửa: Facebook, Zalo tự bật thẻ xin địa chỉ hay câu chào thì khách vẫn nằm ở Chưa trả lời, chuông vẫn nhắc. Trước đây khách biến mất khỏi danh sách chờ. | Madeleine: thẻ tự động của Facebook không tính là đã trả lời khách
Việc Sales / Quầy: Mở Madeleine, xem lọc Chưa trả lời và Hết giờ nhắn: có khách mấy ngày qua bị ẩn nay hiện lại. Hết giờ nhắn thì gọi điện. | Madeleine: thẻ tự động của Facebook không tính là đã trả lời khách

## v1374
- Hôm nay của giám đốc: việc chờ anh, bộ phận, chi phí AI
Sửa: Việc cần làm của giám đốc chỉ còn phiếu chờ giám đốc bấm. Duyệt xong phiếu chuyển sang Việc cần làm của Kế toán. | Hôm nay của giám đốc: việc chờ anh, bộ phận, chi phí AI
Sửa: Trên điện thoại, hàng chip lọc không còn nút mũi tên che chip. Vuốt ngang để xem chip phía sau. | Hôm nay của giám đốc: việc chờ anh, bộ phận, chi phí AI

## v1373
- Đơn hàng: lịch sử phân công của vận đơn
Mới: Chi tiết vận đơn và đơn mã VGB có dòng Lịch sử phân công: ai gắn người giao, xe, điểm lấy, lúc nào. Đơn bị sửa làm thẻ đổi theo thì ghi tên người sửa đơn. | Đơn hàng: lịch sử phân công của vận đơn

## v1372
- Ai được tính tiền ở quầy, đổi ca thì đăng nhập lại
Mới: Chấm Ra ca xong, màn Tính tiền tự đăng xuất trong khoảng nửa phút. Thu ngân ca sau đăng nhập tài khoản của mình, giỏ đang làm dở còn nguyên. | Ai được tính tiền ở quầy, đổi ca thì đăng nhập lại
Sửa: Chỉ thu ngân và quản lý cửa hàng tính tiền được ở quầy. Sales chỉ vào điểm bán online. | Ai được tính tiền ở quầy, đổi ca thì đăng nhập lại
Sửa: Máy tính tiền màn gần vuông hay màn thấp: hàng thẻ phía trên thu gọn, thấy nhiều món và nhiều dòng hoá đơn hơn. | Màn Tính tiền trên máy tính, iPad để ngang
Việc Sales / Quầy: Đổi ca thì người về chấm Ra ca, người vào đăng nhập bằng tài khoản của mình trên máy quầy. Không dùng chung tài khoản. | Ai được tính tiền ở quầy, đổi ca thì đăng nhập lại

## v1371
- Xe GreenSM, Be: gọi tài xế, đơn tự sang Đã giao
- Ghi cuốc xe đặt trên app của hãng
Mới: Dán link Be là tự có mã cuốc, cước, số tiền được giảm và nơi giao, không cần gõ hay chụp màn hình. Khách thấy xe Be trên bản đồ ngay trong trang đơn. | Ghi cuốc xe đặt trên app của hãng
Mới: Gọi xe GreenSM từ đơn hoặc dán link Be thì đơn hiện tên, biển số và nút gọi điện cho tài xế. | Xe GreenSM, Be: gọi tài xế, đơn tự sang Đã giao
Sửa: GreenSM báo giao xong thì đơn tự sang Đã giao. Trước đây đơn đứng ở Đang giao dù khách đã nhận bánh. | Xe GreenSM, Be: gọi tài xế, đơn tự sang Đã giao
Việc Sales / Quầy: Cần gặp tài xế GreenSM thì mở đơn, bấm Gọi tài xế. Xe gọi từ đơn không cần bấm Đã giao; xe đặt trên app của hãng thì thấy khung vàng Hãng báo đã giao là kiểm rồi bấm. | Xe GreenSM, Be: gọi tài xế, đơn tự sang Đã giao

## v1370
- Khách chuyển khoản ngay tại bàn, bill tự chốt
- Nhận đơn khách gọi món tại bàn qua QR
- Trang khách quét QR trên bàn để chọn món
Mới: Khách quét QR bấm Tính tiền là tự xem hoá đơn và trả ngay trên điện thoại, dùng luôn điểm và voucher. Gọi nhân viên là nút phụ. | Khách chuyển khoản ngay tại bàn, bill tự chốt
Mới: Khách tự nhập mã số thuế và email tại bàn, hệ thống tra tên công ty rồi ghi vào bill. | Khách chuyển khoản ngay tại bàn, bill tự chốt
Sửa: Chỗ báo bàn cần trợ giúp vẽ lại: mỗi việc một chip màu riêng, một bàn một thẻ, không còn tô đỏ cả thẻ. | Nhận đơn khách gọi món tại bàn qua QR
Việc Sales / Quầy: Khách hỏi tính tiền thì chỉ khách bấm Tính tiền trên trang quét QR. Khách muốn trả tiền mặt hoặc thẻ mới mang bill, máy thẻ ra bàn. | Khách chuyển khoản ngay tại bàn, bill tự chốt

## v1369
- Màn hình khách ở quầy: bill, mã QR và quảng cáo
- Đặt hình quảng cáo trên màn hình quầy
Mới: Màn hình phụ ở quầy hiện bill một bên, một bên chạy hộp bánh mùa, món mới, ưu đãi. Quầy trống khách thì quảng cáo chạy cả màn. | Màn hình khách ở quầy: bill, mã QR và quảng cáo
Sửa: Khách ăn tại bàn ra quầy trả tiền: mở hoá đơn của bàn là màn khách hiện bill, chọn Chuyển khoản là hiện mã QR. Trước đây màn khách trống. | Màn hình khách ở quầy: bill, mã QR và quảng cáo
Mới: Marketing thêm được hình tự thiết kế cho màn hình quầy ở thẻ Banner. | Đặt hình quảng cáo trên màn hình quầy
Việc Sales / Quầy: Mở màn hình khách một lần bằng nút Mở ở màn Tính tiền. Những hôm sau, cú chạm đầu tiên tự mở lại. | Màn hình khách ở quầy: bill, mã QR và quảng cáo
Việc Marketing: Muốn chạy hình riêng thì vào thẻ Banner, chọn chỗ đặt Màn hình quầy, tải ảnh vuông. | Đặt hình quảng cáo trên màn hình quầy

## v1368
- Đếm bánh mùa cuối ngày
Sửa: Sales lưu số đếm bánh mùa là vào số ngay, kể cả khi lệch. Bỏ nút Nhận số đếm này, không ai phải duyệt. | Đếm bánh mùa cuối ngày
Mới: Số đếm lệch hẳn so với hệ thống thì hỏi lại người đếm một câu trước khi lưu. | Đếm bánh mùa cuối ngày
Việc Sales / Quầy: Đếm bánh mùa ở Kiểm bánh, tab Sales, tấm Đếm bánh, lưu là xong. Hỏi lại thì nhìn tủ lần nữa rồi bấm OK, hoặc bấm Huỷ và gõ số đúng. | Đếm bánh mùa cuối ngày

## v1367
- Gợi ý bài từ câu khách hỏi trong chat
Mới: Mục Ý tưởng có thêm khối Khách đang hỏi trong chat: món nhiều khách hỏi mà ít người mua, câu hỏi lặp lại, kèm cách làm bài. | Gợi ý bài từ câu khách hỏi trong chat
Việc Marketing: Mở Kế hoạch marketing, mục Ý tưởng, xem khối Khách đang hỏi trong chat rồi bấm Viết bài ở ý muốn làm. | Gợi ý bài từ câu khách hỏi trong chat

## v1366
- Màn Tính tiền trên máy tính, iPad để ngang
Mới: Cột hoá đơn ở màn Tính tiền có nút Mở rộng màn: cột rộng hơn nửa màn, chữ và nút to hơn. Bấm Thu nhỏ màn để về cỡ cũ. | Màn Tính tiền trên máy tính, iPad để ngang
Sửa: Bảng chọn món ở quầy bỏ bánh sỉ, không bày vé lớp học, món chưa có giá; nhóm bán chạy đứng trước. | Màn Tính tiền trên máy tính, iPad để ngang
Việc Sales / Quầy: Cột hoá đơn nhỏ thì bấm Mở rộng màn. Không thấy món thì gõ tên vào ô tìm. | Màn Tính tiền trên máy tính, iPad để ngang

## v1365
- Lên đơn có combo ở thẻ Tạo đơn
- Bán theo set: mở mã một cái rồi khai combo
Mới: Thẻ Tạo đơn, Sửa đơn thêm được combo: chọn vị theo ý khách, đơn tự ra đúng bánh và đúng giá combo. | Lên đơn có combo ở thẻ Tạo đơn
Sửa: Bảng chọn món của combo có ảnh bánh ở thẻ Tạo đơn, chữ to hơn. | Lên đơn có combo ở thẻ Tạo đơn
Việc Sales / Quầy: Khách đặt combo thì bấm Thêm món, combo, chọn combo và vị. Đừng tự gõ tiền giảm. | Lên đơn có combo ở thẻ Tạo đơn

## v1364
- Ghi cuốc xe đặt trên app của hãng
Mới: Dán nhầm link chuyến xe của khách khác, máy báo đỏ xe giao cho ai và có nút chuyển sang đúng đơn. Link máy chưa đọc được thì hỏi lại tên khách trước khi lưu. | Ghi cuốc xe đặt trên app của hãng
Sửa: Dán link GreenSM chép thẳng từ app (có đoạn vnm-vi) là đọc được mã cuốc, cước và điểm giao. | Ghi cuốc xe đặt trên app của hãng
Việc Sales / Quầy: Dán link xe mà thấy khung đỏ Nhầm khách thì bấm Chuyển sang đơn đúng, không cần dán lại. Link Be, Grab thì đọc tên khách máy hỏi rồi mới bấm Đúng, lưu. | Ghi cuốc xe đặt trên app của hãng

## v1363
- Đăng ký ca
Mới: Một ngày đăng ký được nhiều ca, kể cả ca trùng giờ như ca sáng và ca chiều, để người phụ trách chọn một. | Đăng ký ca
Việc Sales / Quầy: Người phụ trách mở Xếp lịch, chỗ có dòng Chọn một ca thì bấm Nhận ca cần người; ca kia tự hết chờ. | Đăng ký ca

## v1362
- Bán theo set: mở mã một cái rồi khai combo
- Đề xuất món mới và Kế toán tạo mã
Mới: Không mở được mã kiểu "set 10 cái", "hộp 6 cái" ở mọi chỗ tạo mã. Câu báo chỉ mã một cái đang có và cách khai combo. | Bán theo set: mở mã một cái rồi khai combo
Mới: Combo cần mã để bán trên web, trang quét QR thì chọn Cấp mã mới khi lưu ngay trong combo. | Bán theo set: mở mã một cái rồi khai combo
Sửa: Chọn Mã hàng combo trong màn Khuyến mãi - combo lưu đúng mã đã chọn. | Bán theo set: mở mã một cái rồi khai combo
Việc Bếp / Kho: Đề xuất món bán theo set thì đề xuất mã cho một cái. Hộp bánh theo mùa vẫn đề xuất như cũ. | Đề xuất món mới và Kế toán tạo mã
Việc Sales / Quầy: Muốn bán nhiều cái với giá rẻ hơn thì quản lý mở Khuyến mãi - combo, chọn mã một cái và ghi số lượng. | Bán theo set: mở mã một cái rồi khai combo

## v1361
- Việc của Kế toán hiện trong Việc cần làm
Mới: Việc cần làm của Kế toán có thêm sao kê, hoá đơn mua, đơn bán, khoản 242, bút toán tháng đang chờ. Bấm dòng mở đúng chỗ, làm xong thì dòng tự mất. | Việc của Kế toán hiện trong Việc cần làm
Việc Kế toán / Thu mua: Mỗi sáng mở Việc cần làm, làm lần lượt từ trên xuống. Khoản chi không còn nhãn trễ hẹn, trả khoản nào trước do Kế toán sắp xếp. | Việc của Kế toán hiện trong Việc cần làm

## v1360
- Ghi cuốc xe đặt trên app của hãng
- Gọi xe GreenSM hoặc Ahamove cho vận đơn
- Đối soát Grab for Business, Xanh SM, Be, thẻ Shinhan tải tay hằng tháng
Mới: Đặt Be, Grab, Green trên app của hãng rồi chụp màn hình: hệ thống đọc mã cuốc, mã giảm giá, cước, tự chia cho từng đơn khi cuốc có nhiều điểm. | Ghi cuốc xe đặt trên app của hãng
Mới: Dán link chia sẻ chuyến xe vào đơn, trang đơn của khách hiện nút Theo dõi tài xế cả với Be, Grab. | Ghi cuốc xe đặt trên app của hãng
Mới: Dán link chuyến GreenSM là tự có mã cuốc, cước và các đơn đi chung, không cần chụp màn hình. Khách thấy xe GreenSM trên bản đồ ngay trong trang đơn. | Ghi cuốc xe đặt trên app của hãng
Mới: Chọn Grab, Lalamove thì có nút mở thẳng trang đặt xe của hãng, đặt xong quay lại dán link bằng một nút. | Ghi cuốc xe đặt trên app của hãng
Sửa: Màn Gọi xe hết bị cắt chữ, chọn được lấy hàng tại 307/1, 9TCV hay NVHTN. | Gọi xe GreenSM hoặc Ahamove cho vận đơn
Việc Sales / Quầy: Đặt xe trên app của hãng xong thì bấm Ghi cuốc xe, dán link chia sẻ chuyến, đưa ảnh chụp màn hình vào, xem lại rồi bấm Lưu cuốc xe. Cuốc nhiều đơn chỉ ghi một lần. | Ghi cuốc xe đặt trên app của hãng
Việc Kế toán / Thu mua: Mở Đối soát nhà cung cấp, xem ghi chú cạnh từng chuyến: chở đơn nào, lệch cước bao nhiêu. | Đối soát Grab for Business, Xanh SM, Be, thẻ Shinhan tải tay hằng tháng

## v1359
- Madeleine: tìm tin nhắn cũ, tìm theo mã đơn
Mới: Madeleine có Tìm trong cuộc chat: gõ chữ cần tìm, bấm kết quả là tới đúng tin đó, không phải đọc lại cả cuộc chat. | Madeleine: tìm tin nhắn cũ, tìm theo mã đơn
Sửa: Ô tìm của Madeleine gõ được mã đơn, và tìm trong mọi ngày. Trước đây chỉ tìm tên, số điện thoại trong khoảng ngày đang chọn. | Madeleine: tìm tin nhắn cũ, tìm theo mã đơn
Việc Sales / Quầy: Cần xem lại khách đã nhắn gì thì mở cuộc chat, bấm dấu ba chấm, chọn Tìm trong cuộc chat. Có mã đơn thì gõ mã vào ô tìm ở danh sách. | Madeleine: tìm tin nhắn cũ, tìm theo mã đơn

## v1358
- Tin Zalo của giám đốc: đọc, soạn sẵn, trả lời

## v1357
- Đơn hàng: lịch sử thanh toán của đơn
- Đơn hàng: khách đổi cửa hàng lấy bánh
Mới: Mở đơn mã VGB ở màn Đơn hàng, mục Thanh toán có Lịch sử thanh toán: từng khoản khách trả kèm ngày giờ, cách trả. | Đơn hàng: lịch sử thanh toán của đơn
Mới: Phân công khác nơi khách hẹn lấy thì hệ thống hỏi lại một lần, đơn và phân công lệch nhau thì thẻ đơn có dòng đỏ. | Đơn hàng: khách đổi cửa hàng lấy bánh
Sửa: Khách đặt web đổi cửa hàng lấy bánh thì thẻ đơn, bảng phân công và biên nhận của khách ghi cửa hàng mới. Trước đây vẫn ghi cửa hàng lúc đặt. | Đơn hàng: khách đổi cửa hàng lấy bánh
Việc Sales / Quầy: Thấy dòng đỏ Đơn ghi lấy tại nơi này, đang phân công ở nơi khác thì gọi khách hỏi lại, rồi bấm Phân công giao hàng chọn đúng điểm. | Đơn hàng: khách đổi cửa hàng lấy bánh

## v1356
- Máy tự nối phiếu nhập với hoá đơn mua
- Hàng về chưa có hoá đơn: xem ở đâu
Mới: Hoá đơn mua vừa về hoặc Kho vừa ghi sổ phiếu nhập thì hệ thống nối ngay nếu khớp đủ số lượng và tiền, không chờ nhịp mỗi giờ. Kế toán vẫn là người ghi sổ. | Máy tự nối phiếu nhập với hoá đơn mua
Mới: Gắn mã hàng một lần, hoá đơn khác có cùng tên hàng được điền mã theo nếu khớp phiếu nhập của đúng món đó. Không khớp thì để trống cho Thu mua chọn. | Máy tự nối phiếu nhập với hoá đơn mua
Sửa: Hệ thống chỉ nhớ món cho một tên hàng khi có người chọn. Ghi nhớ sai đã xoá thì không tự quay lại. | Máy tự nối phiếu nhập với hoá đơn mua
Sửa: Phiếu nhập cách hoá đơn quá 30 ngày chỉ được gợi ý, không tự nối. | Máy tự nối phiếu nhập với hoá đơn mua
Sửa: Tắt tin Zalo phiếu nhập quá 3 ngày chưa có hoá đơn. Phiếu đủ hoá đơn mà giá rẻ hơn không còn bị đếm là thiếu. | Hàng về chưa có hoá đơn: xem ở đâu
Việc Kế toán / Thu mua: Mở Đối chiếu mua, nhóm Chờ ghi sổ là các tờ hệ thống đã nối. Kế toán kiểm rồi ghi sổ. Tờ còn lại xem phiếu đã tích sẵn, đúng thì bấm nối. | Máy tự nối phiếu nhập với hoá đơn mua

## v1355
- Giấy bếp hôm nay: món nào phải ghi, món nào không
- Số từ giấy bếp: điền Bếp làm và BTP sẵn
Sửa: Bếp quét giấy thành tệp PDF gửi nhóm Zalo thì hệ thống cũng đọc được, không chỉ ảnh chụp. | Giấy bếp hôm nay: món nào phải ghi, món nào không
Sửa: Bếp ghi món khác danh sách, hoặc ghi phiếu cân mẻ thành phẩm, vẫn được tính vào số món phải ghi trong ngày. | Giấy bếp hôm nay: món nào phải ghi, món nào không
Việc Bếp / Kho: Hôm nay làm món nào thì ghi giấy món đó, chụp hoặc quét PDF gửi nhóm Zalo của bếp. | Giấy bếp hôm nay: món nào phải ghi, món nào không

## v1354
- Món mới tự lên web đúng ngày mở bán
- Món mới chưa có công thức thì chưa Ra ca
- Đề xuất món mới và Kế toán tạo mã
- Kế toán duyệt đề xuất món mới
- Việc mở bán món mới: từng bước và phiếu phải mở
- Món mới: thẻ món, ba câu hỏi và việc mở bán
- Pâtisserie University: học 3 câu mỗi ca
- Soạn thông báo, giao việc và nhắc người chưa làm
- Bảng thông báo ở phân hệ Nhân sự
Mới: Món mới có mã là tự lên Bảng thông báo của cả công ty, kèm hình, giá, thành phần. Mỗi người trả lời ba câu hỏi nhanh để thuộc món. | Món mới: thẻ món, ba câu hỏi và việc mở bán
Mới: Hệ thống chia việc mở bán cho từng bộ phận theo ngày mở bán, bấm nút là mở đúng phiếu điền sẵn, tự đánh dấu việc đã xong. | Việc mở bán món mới: từng bước và phiếu phải mở
Mới: Món mới đủ ảnh, giá, mô tả, dị ứng, hạn dùng, bảo quản thì tự hiện trên web đúng ngày mở bán. | Món mới tự lên web đúng ngày mở bán
Mới: Món mới tới hạn mà chưa gửi phiếu công thức thì người phụ trách chưa Ra ca được, có công tắc tắt. | Món mới chưa có công thức thì chưa Ra ca
Mới: Thông báo soạn được chữ màu, hình, nút mở màn, Việc cần làm và Hạn. Người đăng xem ai chưa đọc, chưa xong rồi nhắc riêng. | Soạn thông báo, giao việc và nhắc người chưa làm
Việc Bếp / Kho: Mở thẻ Món mới, bấm Xác nhận để chốt dị ứng, hạn dùng, bảo quản. Chụp phiếu công thức gửi Kế toán trước hạn. | Món mới chưa có công thức thì chưa Ra ca
Việc Marketing: Tải ảnh, sửa mô tả món mới ở trình biên tập web, không cần canh ngày để bật. | Món mới tự lên web đúng ngày mở bán
Việc Kế toán / Thu mua: Duyệt phiếu công thức món mới Bếp gửi từ hôm trước trước khi Ra ca. | Món mới chưa có công thức thì chưa Ra ca
Việc Sales / Quầy: Mở thẻ Món mới trên Bảng thông báo, trả lời 3 câu hỏi. Nếm thử, mở bán trên GrabFood và ShopeeFood rồi bấm Đã xong. | Món mới: thẻ món, ba câu hỏi và việc mở bán
Việc Bếp / Kho: Mở thẻ Món mới, trả lời 3 câu hỏi. Lập phiếu đề xuất thì chọn thêm Ngày mở bán. Nhập đủ công thức là hệ thống tự đánh dấu. | Món mới: thẻ món, ba câu hỏi và việc mở bán
Việc Marketing: Mở thẻ Món mới, trả lời 3 câu hỏi. Có ảnh, bật bánh trên web, lên bài đăng là hệ thống tự đánh dấu. | Món mới: thẻ món, ba câu hỏi và việc mở bán
Việc Kế toán / Thu mua: Thu mua mở thẻ Món mới, bấm Lập yêu cầu mua cho hộp, đế còn thiếu, hàng về thì bấm Đã xong. Kế toán duyệt mã như cũ, thẻ tự ghim. | Việc mở bán món mới: từng bước và phiếu phải mở
Việc Sales / Quầy: Thấy tờ ghim lắc thì bấm đọc. Có Việc cần làm thì làm rồi bấm Đã làm xong, chưa hiểu thì bấm Chưa rõ, hỏi lại. | Bảng thông báo ở phân hệ Nhân sự
Việc Bếp / Kho: Thấy tờ ghim lắc thì bấm đọc. Có Việc cần làm thì làm rồi bấm Đã làm xong, chưa hiểu thì bấm Chưa rõ, hỏi lại. | Bảng thông báo ở phân hệ Nhân sự
Việc Marketing: Thấy tờ ghim lắc thì bấm đọc. Có Việc cần làm thì làm rồi bấm Đã làm xong, chưa hiểu thì bấm Chưa rõ, hỏi lại. | Bảng thông báo ở phân hệ Nhân sự
Việc Kế toán / Thu mua: Thấy tờ ghim lắc thì bấm đọc. Có Việc cần làm thì làm rồi bấm Đã làm xong, chưa hiểu thì bấm Chưa rõ, hỏi lại. | Bảng thông báo ở phân hệ Nhân sự

## v1353
- Madeleine: link giao hàng và tin bánh sẵn sàng tự gửi
- Web đặt bánh: tin Zalo kèm link giao hàng cho khách
- Tin tự động: Zalo không gửi được thì gửi WhatsApp
Mới: Khách không dùng Zalo nhận tin mời thêm ngày sinh, nhắc sinh nhật, đặt sớm hộp Tết qua WhatsApp. | Tin tự động: Zalo không gửi được thì gửi WhatsApp
Mới: Đơn web hẹn tự lấy rồi đổi sang giao tận nơi, khách cũng tự nhận link theo dõi giao hàng. | Web đặt bánh: tin Zalo kèm link giao hàng cho khách
Sửa: Đơn nhân viên giao hàng của tiệm đi, ghi chú có giờ hẹn như 16h thì khách nhận tin đang giao lúc 15h, không nhận từ 13h. | Madeleine: link giao hàng và tin bánh sẵn sàng tự gửi

## v1352
- Tệp Excel bảng chấm công theo từng ngày
Mới: Xuất Excel ở Bảng chấm công ra từng ngày: mỗi nhân viên một dòng, mỗi ngày một cột, tải được khi chưa khoá kỳ. | Tệp Excel bảng chấm công theo từng ngày
Việc Kế toán / Thu mua: Mở Bảng chấm công, chọn Tháng, bấm Xuất Excel. Sửa giờ các ô đỏ dấu ? trước khi khoá kỳ. | Tệp Excel bảng chấm công theo từng ngày

## v1351
- Việc trên hệ thống: khoá, chỉ nhắc hay tắt từng việc
- Việc trên hệ thống trước khi Ra ca
- Công việc: theo dõi, chấm điểm, điểm tháng
- Đếm bánh cuối ngày ở quầy và tủ Sales
Mới: Việc nào ở Giao việc tự động cũng có ba nút Khoá Ra ca, Chỉ nhắc, Tắt, kể cả việc quản lý tự thêm. Bấm là có tác dụng ngay. | Việc trên hệ thống: khoá, chỉ nhắc hay tắt từng việc
Mới: Có thêm việc Gửi giấy bếp, hệ thống tự biết xong từ ảnh gửi nhóm Zalo bếp. Đang để Tắt. | Việc trên hệ thống: khoá, chỉ nhắc hay tắt từng việc
Việc Kế toán / Thu mua: Muốn thêm việc bắt buộc trước khi về thì bấm + Thêm việc mới, chọn Khoá Ra ca. | Công việc: theo dõi, chấm điểm, điểm tháng
Mới: Người về sau cùng ở quầy và ở Sales phải đếm hết bánh trong tủ mới Ra ca được. Bấm việc là mở thẳng tấm Đếm bánh. | Việc trên hệ thống trước khi Ra ca
Sửa: Bấm Chốt ngày khi còn món chưa đếm thì hệ thống báo còn bao nhiêu món. | Đếm bánh cuối ngày ở quầy và tủ Sales
Việc Sales / Quầy: Trước khi về, đếm hết bánh ở tấm Đếm bánh rồi mới bấm Chốt ngày và Ra ca. | Đếm bánh cuối ngày ở quầy và tủ Sales

## v1350
- Đơn lên từ Pancake đã chép về ERP
- Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn
- Lên đơn đặt bánh ngay trong ERP
Mới: Đơn hàng, danh mục món và ảnh món nằm hẳn trong ERP. Đơn cũ chưa giao tự chép về, giữ nguyên số, sửa, huỷ, gửi mã QR như đơn mới. | Đơn lên từ Pancake đã chép về ERP
Mới: Món tạo ở Danh mục là lên đơn được ngay, đưa ra web bằng nút Đưa lên web. Không còn nút Sang Pancake. | Đơn lên từ Pancake đã chép về ERP
Sửa: Ô và màn Đơn hàng đổi tên thành Đơn hàng Madeleine. Bấm vào tin báo đơn web là mở thẳng đúng đơn đó. | Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn
Việc Sales / Quầy: Không lên đơn bên Pancake nữa, bấm + Tạo đơn ở màn Đơn hàng hoặc thẻ Tạo đơn trong Madeleine. Thấy chuông báo đơn vừa lên bên Pancake thì mở đơn kiểm lại. | Đơn lên từ Pancake đã chép về ERP
Sửa: Đơn bấm Đã giao trễ hơn ngày giao vẫn có hoá đơn nháp, trước đây bị sót. Tin báo và màn hình về đơn không còn ghi Pancake. | Đơn lên từ Pancake đã chép về ERP
Việc Marketing: Đổi ảnh, mô tả bánh thì sửa ở thẻ Bánh hoặc hồ sơ món trong ERP, web tự theo. | Đơn lên từ Pancake đã chép về ERP

## v1349
- App ngưng đúng giờ vào ca
Mới: App ngưng đúng giờ vào ca thì hệ thống tự tính đúng giờ cho người bấm Vào ca trong 10 phút sau khi app chạy lại, không ai phải sửa giờ. | App ngưng đúng giờ vào ca
Việc Bếp / Kho: Tới ca mà app báo lỗi, không mở được thì đợi rồi mở lại, bấm Vào ca ngay. Màn báo "App ngưng ... không bị trễ" là giờ đã tính đúng. | App ngưng đúng giờ vào ca

## v1348
- Sao kê chưa có chứng từ: máy nhận phí ngân hàng, hoá đơn mua, bút toán có sẵn
- Đối soát chi phí quảng cáo Meta và bút toán tháng
Mới: Tiền ra chưa có chứng từ: máy soạn sẵn phí ngân hàng, khoản trả đúng một hoá đơn mua, và gắn giúp bút toán đã ghi tay. | Sao kê chưa có chứng từ: máy nhận phí ngân hàng, hoá đơn mua, bút toán có sẵn
Mới: Hết tháng, máy soạn sẵn bút toán nháp chi phí Meta. Phí thẻ Visa MB vào phải trả ngân hàng, không tính chi phí hai lần. | Đối soát chi phí quảng cáo Meta và bút toán tháng
Sửa: Nhập sao kê: sổ phụ MB không có cột Số dư mà khớp đủ với SePay thì báo đủ dòng và chốt được số dư. | Sổ phụ ngân hàng: xem app thiếu khoản nào, số dư lệch chỗ nào
Việc Kế toán / Thu mua: Mở Sao kê chưa có chứng từ, bấm Duyệt N khoản máy soạn sẵn. Đầu tháng mở Đối soát chi phí Meta, kiểm nháp tháng trước rồi bấm Ghi sổ bút toán. | Sao kê chưa có chứng từ: máy nhận phí ngân hàng, hoá đơn mua, bút toán có sẵn

## v1346
- Bán thành phẩm chỉ cân 3 lần
- In giấy cho bếp
- In thành bộ theo bánh
- Giấy bếp hôm nay: món nào phải ghi, món nào không
Mới: Mỗi bán thành phẩm chỉ cân 3 lần, ở 3 ngày khác nhau. Phiếu ghi sẵn Lần cân 1, 2 hay 3 trên 3. | Bán thành phẩm chỉ cân 3 lần
Mới: Món đã đủ 3 lần thì hệ thống tự thôi in phiếu cân và thôi đòi giấy. | Bán thành phẩm chỉ cân 3 lần
Mới: Màn In giấy cho bếp có nút Tiến độ cân 3 lần, xem món nào đủ, món nào còn thiếu, số trung bình một mẻ. | Bán thành phẩm chỉ cân 3 lần
Việc Bếp / Kho: Cân ngày nào thì ghi đủ ô ★ bằng gram. Bỏ trống ô này thì lần cân không được tính, phải cân lại. Món không còn phiếu nghĩa là đã đủ, cứ làm theo công thức. | Bán thành phẩm chỉ cân 3 lần

## v1345
- Chấm công: vào ca, ra ca
- Ghim app ra màn hình chính bị báo điện thoại mới
- Chấm công bằng 4G cho nhân viên giao hàng
Sửa: Nhân viên giao hàng Ra ca ở đâu cũng được ghi ngay, không chờ duyệt. Công tính theo giờ của ca, không hỏi tăng ca. | Chấm công bằng 4G cho nhân viên giao hàng
Sửa: Hệ thống báo thiết bị mới thì bấm Vào ca, Ra ca vẫn giữ giờ. Quản lý duyệt điện thoại xong, lượt đúng Wifi tự được tính, không phải bấm lại. | Chấm công: vào ca, ra ca

## v1344
- Khai chi phí xăng xe, sửa xe, phí book app
- Sổ xe giao hàng: nhớt, xăng, sửa xe, giấy tờ
Mới: Chụp hoá đơn xăng, chụp đồng hồ xe là app tự điền số tiền, số lít, số km. Chọn đúng xe thì khoản chi vào lịch sử của xe. | Khai chi phí xăng xe, sửa xe, phí book app
Mới: Mỗi xe giao hàng có lịch sử sửa, mức xăng, tiền mỗi km. Máy nhắc riêng người giữ xe khi tới hạn thay nhớt, bảo hiểm. | Sổ xe giao hàng: nhớt, xăng, sửa xe, giấy tờ
Việc Bếp / Kho: Thêm từng xe ở Thiết bị và bảo trì, nhóm Xe giao hàng, chụp xe, cà vẹt, bảo hiểm, ghi chỗ cất giấy, rồi Bàn giao cho người giữ xe. | Sổ xe giao hàng: nhớt, xăng, sửa xe, giấy tờ
Việc Kế toán / Thu mua: Khoản có dòng cảnh báo màu nâu thì xem ảnh hoá đơn, ảnh đồng hồ trước khi duyệt. Máy chỉ nhắc, không chặn. | Khai chi phí xăng xe, sửa xe, phí book app

## v1343
- Món thử của R&D: ghi giấy rồi chụp
- Xem các lần thử món và xuất kho hàng dùng thử
- In giấy cho bếp
Mới: Phân hệ R&D: bếp ghi tờ thử món rồi chụp gửi nhóm Zalo, hệ thống lưu từng lần thử và soạn sẵn phiếu xuất kho. | Món thử của R&D: ghi giấy rồi chụp
Việc Bếp / Kho: Thử món thì in Tờ thử món, ghi số ở cột Cân thật, đánh dấu Lấy ở, chụp gửi nhóm Zalo. | Món thử của R&D: ghi giấy rồi chụp
Việc Bếp / Kho: Quản lý kho mở R&D, Hàng dùng thử, so với hàng đã lấy rồi bấm Ghi sổ. | Xem các lần thử món và xuất kho hàng dùng thử
Việc Bếp / Kho: Giấy bếp in mới có chữ chìm lớn dưới nền để xếp nhanh từng loại. | In giấy cho bếp

## v1342
- Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Mới: Khách xin đổi thì ô đơn nhấp nháy đỏ, nhãn ghi rõ đổi giờ giao hay địa chỉ. Trang khách có ô riêng cho giờ và địa chỉ. Đầu màn Đơn hàng bấm Xem là lọc các đơn đó. | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Việc Sales / Quầy: Thấy ô đơn nhấp nháy thì mở đơn, sửa giờ hoặc địa chỉ, gọi hay nhắn khách rồi bấm Đã báo lại khách (trước là Đã sắp xếp). | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi

## v1341
- Trang từng bánh trên Google đủ ảnh, vị, ngày nhận
Mới: Trang bánh theo mùa mà Google dẫn khách tới có đủ bộ ảnh vuốt được, thẻ vị có hình, lịch nhận và mức miễn phí giao, giống trang đặt bánh. | Trang từng bánh trên Google đủ ảnh, vị, ngày nhận
Việc Marketing: Sửa ảnh, mô tả, thẻ vị ở Biên tập web, mục Bánh, một lần là đổi cả trang đặt bánh và trang từng bánh. | Trang từng bánh trên Google đủ ảnh, vị, ngày nhận

## v1340
- Không đổi thao tác: mở trang web, màn Công nợ phải thu nhẹ máy hơn; màn Đơn hàng để không thì ba phút mới đọc lại một lần. Để không chạm trần giờ máy mỗi ngày của Frappe Cloud.

## v1339
- Tin Zalo Bánh có sẵn hôm nay
Sửa: Ảnh trong tin Bánh có sẵn hôm nay hiện đủ. Trước đây nhiều bánh đã có ảnh mà tin vẫn ghi Chưa có ảnh. | Tin Zalo Bánh có sẵn hôm nay

## v1338
- Không đổi thao tác: link app, link ERP từng gửi trên Zalo đổi sang hình xem trước mới; màn quay ra khách, Biên tập website có hình khi dán link.

## v1337
- Không đổi thao tác: thư gửi khách, tin tuyển dụng và thông tin gửi Google lấy số hotline từ thẻ Liên hệ của Biên tập web, không ghi cứng số cũ nữa.

## v1336
- Không đổi thao tác: ảnh món trên trang khách quét QR trên bàn tải bản nhẹ, hệ thống tự làm từ ảnh gốc, hiện nhanh hơn trên điện thoại.

## v1335
- Madeleine: trợ lý báo vì sao chờ duyệt, hỏi anh hay chị, gửi thẻ món
- Madeleine: trợ lý đọc tư liệu mới, học câu mẫu Sales
- Bộ đề trợ lý: chấm 88 câu, so mô hình Muse Ember
Sửa: Câu gợi ý trong Madeleine ngắn như Sales nhắn, không còn câu "em kiểm rồi báo lại"; câu cũ của tin đã trả lời tự ẩn. | Madeleine: trợ lý báo vì sao chờ duyệt, hỏi anh hay chị, gửi thẻ món
Việc Sales / Quầy: Đọc câu Gợi ý trả lời dưới tin khách, đúng thì bấm Gửi, cần thêm thì bấm Sửa. Thấy "Cần tra" thì xem điều đó rồi trả lời khách. | Madeleine: trợ lý báo vì sao chờ duyệt, hỏi anh hay chị, gửi thẻ món

## v1334
- Duyệt menu bánh đặt trước của tháng

## v1333
- Nhập tệp sao kê ngân hàng
Sửa: Nhập sao kê chỉ còn tài khoản của công ty và tài khoản tạm ứng, không lẫn tài khoản nhà cung cấp, không chọn sẵn tài khoản nào. | Nhập tệp sao kê ngân hàng

## v1332
- Cài đặt phiếu phạt: thêm, sửa, tắt lỗi và mức gợi ý
- Phiếu phạt: quản lý ghi lỗi, Kế toán duyệt
Mới: Tự thêm, sửa, tắt lỗi trong phiếu phạt ở Cài đặt nhân sự, lưu xong là áp dụng ngay. | Cài đặt phiếu phạt: thêm, sửa, tắt lỗi và mức gợi ý
Sửa: Hệ thống chỉ gợi ý lập phiếu khi đi muộn trên 5 phút. Số phút đổi được trong Cài đặt nhân sự. | Cài đặt phiếu phạt: thêm, sửa, tắt lỗi và mức gợi ý
Việc Kế toán: Mở Cài đặt nhân sự, nhóm Phiếu phạt, xem lại danh sách lỗi cho đúng nội quy. | Cài đặt phiếu phạt: thêm, sửa, tắt lỗi và mức gợi ý

## v1331
- Huỷ đơn chưa ghi sổ bên Doanh thu Sales, kể cả khi khách đã chuyển tiền
Sửa: Hoá đơn đã huỷ không còn tự lập lại sau 30 phút. Phiếu thu nháp của đơn đặt trước đã huỷ không còn tính là tiền đã nhận. | Huỷ đơn chưa ghi sổ bên Doanh thu Sales, kể cả khi khách đã chuyển tiền
Việc Sales / Quầy: Huỷ một lần là đủ, không phải huỷ lại. Huỷ nhầm thì báo kế toán. | Huỷ đơn chưa ghi sổ bên Doanh thu Sales, kể cả khi khách đã chuyển tiền
Việc Kế toán / Thu mua: Doanh số, mở đơn đã huỷ nhầm, bấm Gỡ dấu huỷ. | Huỷ đơn chưa ghi sổ bên Doanh thu Sales, kể cả khi khách đã chuyển tiền
Việc Kế toán / Thu mua: Phiếu thu đơn đặt trước đã ghi sổ mà huỷ thì hệ thống không tự lập lại. Cần lập lại: mở phiếu trên máy tính, bấm Amend. | Huỷ đơn chưa ghi sổ bên Doanh thu Sales, kể cả khi khách đã chuyển tiền

## v1330
- Phòng Sales trên Hôm nay của giám đốc
Sửa: Việc Sales để quá giờ nay chuyển đúng quản lý phòng Sales theo Nhân sự, không vào người bộ phận khác có vai quản lý Sales trên app. | Phòng Sales trên Hôm nay của giám đốc

## v1329
- Tạo chữ ký của bạn để in trên phiếu
- Giấy tờ A4: bản để in và bản để gửi
- Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán
Mới: Ký trên màn hình hoặc chụp chữ ký một lần, app tự đặt chữ ký vào phiếu bạn lập và duyệt. | Tạo chữ ký của bạn để in trên phiếu
Sửa: Mọi giấy tờ A4 theo một mẫu mới, bản gửi có khối xanh, bản in nền trắng. | Giấy tờ A4: bản để in và bản để gửi
Sửa: Phiếu trả trước in ra Giấy đề nghị thanh toán cùng mẫu với mọi hồ sơ thanh toán khác, không còn mẫu Chứng từ thanh toán riêng. | Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán
Việc Kế toán: Vào Cài đặt, Tài khoản, tạo chữ ký của bạn. | Tạo chữ ký của bạn để in trên phiếu
Việc Sales / Quầy: Xem trước một báo giá và một hợp đồng trước khi gửi khách. | Giấy tờ A4: bản để in và bản để gửi
Việc Kế toán / Thu mua: Mở một đơn mua, xem lại địa chỉ giao trên bản in. | Giấy tờ A4: bản để in và bản để gửi
Việc Bếp / Kho: Quản lý vào Cài đặt, Tài khoản, tạo chữ ký của bạn. | Tạo chữ ký của bạn để in trên phiếu
Việc Kế toán: Mở phiếu trả trước, bấm Xem tờ đề nghị để in. | Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán

## v1328
- Số từ giấy bếp: món hiện chữ cam
Sửa: Tên hoặc cỡ viết trên Sổ lệnh khác với mã bánh hệ thống nhận ra thì món hiện chữ cam, không tích sẵn. | Số từ giấy bếp: món hiện chữ cam

## v1327
- Không đổi thao tác: bộ lọc Ca làm ở Bảng chấm công hiện đủ tên ca trong danh sách chọn, chip giữ phần phân biệt; trước đây tên dài bị cắt chỉ còn mẩu giờ.

## v1326
- Không đổi thao tác: đơn chưa xác nhận mà Sales đổi số điện thoại sang khách khác thì phiếu đặt trong ERP tự nhận khách mới, trước đây bị kẹt ở nội dung cũ.

## v1325
- Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường
Mới: Rà hồ sơ chờ duyệt ghi rõ "Thu mua đã duyệt lệch giá" kèm ngày khi chỗ lệch với phiếu nhập đã được duyệt lúc nối phiếu. Hồ sơ vẫn ở nhóm Cần xem. | Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường

## v1324
- Tin Zalo của giám đốc: máy tự trả lời nhân viên

## v1323
- Chụp đơn app, bill thẻ: hệ thống tự điền
Mới: Màn Tính tiền có nút Chụp đơn app: chụp đơn Grab, ShopeeFood là hệ thống điền nguồn, mã đơn, từng món. Xem lại rồi lưu. | Chụp đơn app, bill thẻ: hệ thống tự điền
Mới: Trả bằng thẻ thì bấm Chụp bill thẻ, hệ thống điền mã và so số tiền trên bill với số phải thu. | Chụp đơn app, bill thẻ: hệ thống tự điền
Sửa: Quầy không còn hiện Thẻ - Payoo đã tắt, Sales vẫn dùng. | Hệ thống nhắc khi chọn nhầm cách trả hoặc nguồn đơn
Sửa: Bill Tại chỗ gõ mã GrabFood thì nút Đổi sang đổi luôn cả nguồn đơn. | Hệ thống nhắc khi chọn nhầm cách trả hoặc nguồn đơn
Sửa: Đơn Tại chỗ, Mang về không còn nút GrabFood, BeFood, ShopeeFood, GreenSM ở phần cách trả. Đơn app thì chọn Nguồn đơn. | Hệ thống nhắc khi chọn nhầm cách trả hoặc nguồn đơn
Sửa: Đang lưu mà hoá đơn đổi nguồn, cách trả hay món thì hệ thống dừng lại để kiểm, không lưu khác với hộp xác nhận. | Hệ thống nhắc khi chọn nhầm cách trả hoặc nguồn đơn
Việc Sales / Quầy: Đơn app từ 2 món trở lên và bill cà thẻ thì bấm Chụp thay vì gõ. Điền xong so lại từng món, mã với đơn rồi mới lưu. | Chụp đơn app, bill thẻ: hệ thống tự điền

## v1322
- Bánh nổi bật và bánh theo mùa lên Google
Sửa: Hệ thống gửi Google đủ bộ ảnh của từng bánh (tối đa 5 ảnh), trước đây chỉ gửi một ảnh. | Bánh nổi bật và bánh theo mùa lên Google
Việc Marketing: Thẻ Bánh nào chưa đủ 5 ảnh nét thì thêm ảnh ở Biên tập web. | Bánh nổi bật và bánh theo mùa lên Google

## v1321
- Trang khách quét QR trên bàn để chọn món
Mới: Khách gọi món tại bàn chạm chọn ghi chú (Ít cà phê, Đậm trà, Đường riêng, Mang đi, Xin nước lọc), không phải gõ. Món nước trong khối gợi ý cũng cho chọn đá, đường. | Trang khách quét QR trên bàn để chọn món
Việc Sales / Quầy: Đọc ghi chú của từng ly trên phiếu làm món, cùng dòng với mức đá, mức đường, ví dụ Ít cà phê, Đường riêng. | Trang khách quét QR trên bàn để chọn món

## v1320
- Trang khách quét QR trên bàn để chọn món
Mới: Khách quét QR trên bàn thấy dòng wifi, chạm một cái là chép sẵn mật khẩu. Máy Android mở thẳng trang Wifi. | Trang khách quét QR trên bàn để chọn món
Việc Sales / Quầy: Nhập tên và mật khẩu wifi của từng điểm bán ở màn Mẫu in ấn. Chưa nhập thì khách chưa thấy dòng wifi. | Trang khách quét QR trên bàn để chọn món

## v1319
- Hướng dẫn máy có hình từng bước
Mới: Cân, tủ đông, tủ mát, lò, máy trộn bột, máy cán bột có bài hướng dẫn từng bước kèm hình. Người nhận xem ngay lúc Nhận tài sản. | Hướng dẫn máy có hình từng bước
Việc Bếp / Kho: Mở máy, xem khung Hướng dẫn máy. Chỗ khó lau thì chụp ảnh thật thay hình vẽ; máy nào chưa có bài cách dùng thì bấm Sửa hướng dẫn, Thêm bài mới. | Hướng dẫn máy có hình từng bước

## v1318
- Bàn giao tài sản cho nhân viên (máy ảnh, laptop)
Sửa: Bàn giao thiết bị chọn được người nhận. Trước đây danh sách người nhận trống nên không lập được phiếu. | Bàn giao tài sản cho nhân viên (máy ảnh, laptop)
Việc Bếp / Kho: Giao máy, cân, laptop cho ai thì mở máy, bấm Bàn giao, chọn người nhận. Người nhận mở Việc cần làm, bấm Nhận tài sản. | Bàn giao tài sản cho nhân viên (máy ảnh, laptop)

## v1317
- Hệ thống nhắc khi chọn nhầm cách trả hoặc nguồn đơn
Mới: Gõ mã của cách trả khác, tiền đã về mà chọn cách khác, đơn app lưu lần hai, khách đang có bill tạm tính: hệ thống nhắc, có nút đổi giúp, không chặn. | Hệ thống nhắc khi chọn nhầm cách trả hoặc nguồn đơn
Mới: Màn Tính tiền không chọn sẵn Tiền mặt, Nhập đơn tay không chọn sẵn GrabFood. Chưa chọn mà bấm lưu thì hệ thống hỏi. | Hệ thống nhắc khi chọn nhầm cách trả hoặc nguồn đơn
Việc Sales / Quầy: Mỗi bill bấm đúng cách khách trả. Thấy hộp Có chọn nhầm không, Có lưu trùng không thì đọc câu nhắc rồi bấm Đổi sang, đừng bấm Không nhầm theo thói quen. | Hệ thống nhắc khi chọn nhầm cách trả hoặc nguồn đơn

## v1316
- Chụp khay bánh, hệ thống điền số đếm
Mới: Đếm bánh cuối ngày bằng ảnh: chụp từng khay, hệ thống nhận ra món và điền số, người đếm xem lại rồi lưu. | Chụp khay bánh, hệ thống điền số đếm
Việc Sales / Quầy: Mở Đếm bánh, bấm Chụp khay bánh, chụp thẳng từ trên xuống, mỗi khay một ảnh. So lại từng số rồi bấm Lưu. | Chụp khay bánh, hệ thống điền số đếm

## v1314
- Nhận brief, nộp bản thiết kế
- Nhận brief quay video, ghi góc quay
- Góp ý và duyệt bản thiết kế
Sửa: Brief đã duyệt không còn khoá: người làm nộp thêm ảnh gốc, video gốc để đăng ngay trong brief, bản đã duyệt giữ nguyên. | Nhận brief, nộp bản thiết kế
Mới: Tạo bài đăng tự lấy ảnh gốc nếu brief đã có. | Góp ý và duyệt bản thiết kế
Việc Marketing: Duyệt mẫu xong, Designer mở lại đúng brief, bấm Chọn tệp ở khung Ảnh gốc để đăng, không gửi ảnh gốc qua Zalo. | Nhận brief, nộp bản thiết kế

## v1313
- Đổi cách trả của đơn đã lên
Mới: Lên nhầm cách trả thì mở đơn, khối Thanh toán, bấm Đổi. Không phải huỷ đơn lên lại, link gửi khách giữ nguyên. | Đổi cách trả của đơn đã lên
Việc Sales / Quầy: Khách đổi ý cách trả thì đổi trên đơn, không huỷ đơn. | Đổi cách trả của đơn đã lên

## v1312
- Đơn không giao được, hẹn giao lại; nhờ Sales kiểm lại tiền
- Hệ thống nhắc gì trước khi tạo đơn, đơn tính hoa hồng cho ai
- Tạo vận đơn và giao bánh cho khách
Mới: Đơn không giao được thì Sales trong ca nhận chuông, bấm Hẹn giao lại là đơn sang ngày mới. Nhân viên giao hàng thấy số phải thu chưa đúng thì bấm Nhờ Sales kiểm lại tiền. | Đơn không giao được, hẹn giao lại; nhờ Sales kiểm lại tiền
Mới: Trước khi tạo đơn, bảng nhắc thêm năm chỗ hay nhầm: quà chưa có người nhận, quà mà thu tiền khi giao, phí giao 0, khác ngày khách nhắn, khách nhiều công ty. | Hệ thống nhắc gì trước khi tạo đơn, đơn tính hoa hồng cho ai
Việc Sales / Quầy: Nhận chuông "không giao được" thì gọi khách rồi bấm Hẹn giao lại, không lên đơn mới. | Đơn không giao được, hẹn giao lại; nhờ Sales kiểm lại tiền

## v1311
- Kho story: tìm story đã đăng và Dùng lại
- Ghi món và hạn dùng cho story
- Đăng tay story để gắn sticker
- Soạn và duyệt bài đăng mạng xã hội
Mới: Story đã đăng nằm lại trong app, lọc theo món và hạn dùng, bấm Dùng lại là có bản nháp mới. | Kho story: tìm story đã đăng và Dùng lại
Mới: Story cần sticker link, nhạc thì bật Đăng tay; tới giờ có tin nhắc mở thẳng story, link chép sẵn. | Đăng tay story để gắn sticker
Việc Marketing: Từ nay đăng story qua màn Bài đăng để hình nằm lại. Mỗi story chạm Món và Hạn dùng lại một lần. | Ghi món và hạn dùng cho story

## v1310
- Hôm nay của giám đốc: việc chờ anh, bộ phận, chi phí AI
- Tin Zalo của giám đốc: đọc, soạn sẵn, trả lời
- Tin Zalo của giám đốc: máy tự trả lời nhân viên
Sửa: Khối Anh cần quyết chỉ còn việc tới lượt giám đốc bấm, hồ sơ duyệt được gom một dòng, mỗi việc và mỗi con số vàng, đỏ của bộ phận kèm câu Nên làm. | Hôm nay của giám đốc: việc chờ anh, bộ phận, chi phí AI
Sửa: Bỏ danh sách tin Zalo chờ duyệt và chuông gọi vào duyệt khỏi màn Hôm nay của giám đốc. Máy vẫn đọc tin, tự trả lời chat nhân viên đã chọn. | Tin Zalo của giám đốc: đọc, soạn sẵn, trả lời
Sửa: Máy tự trả lời nhân viên từ 7 giờ tới 19 giờ, chat chưa chọn thì không đưa AI đọc. | Tin Zalo của giám đốc: máy tự trả lời nhân viên

## v1309
- Công nợ phải thu: gom hoá đơn và gửi QR đòi tiền khách
- Đơn sỉ web: duyệt khách sỉ và giao đơn
- Đơn sỉ: tên trên hoá đơn khác tên quán
- Khách sỉ không dùng điểm, hạng, quà của khách lẻ
Mới: Hoá đơn khách trả ngay một phần, còn lại công nợ, giờ gom được vào phiếu yêu cầu thanh toán; phiếu và QR chỉ đòi phần còn nợ. | Công nợ phải thu: gom hoá đơn và gửi QR đòi tiền khách
Mới: Giao đơn sỉ không phải chọn kho, mỗi món tự trừ ở kho của nó. Hàng về kho nào thì món chờ ở kho đó tự trừ. | Đơn sỉ web: duyệt khách sỉ và giao đơn
Sửa: Hoá đơn của đơn sỉ tự xuất hoá đơn điện tử lúc 23:00 cùng đơn online, tờ sót thì có cảnh báo. | Đơn sỉ web: duyệt khách sỉ và giao đơn
Mới: Khai tên công ty hay hộ kinh doanh đứng tên hoá đơn riêng cho từng quán, tên quán giữ nguyên. | Đơn sỉ: tên trên hoá đơn khác tên quán
Việc Sales / Quầy: Mở Khách sỉ web, quán nào ghi Chưa khai ở dòng Hoá đơn đứng tên thì bấm vào khai mã số thuế. | Đơn sỉ: tên trên hoá đơn khác tên quán
Mới: Khách sỉ không tích điểm, không xét hạng, không nhận quà và voucher thành viên. Điểm đã có giữ nguyên trong sổ. Khách sỉ mới mang mã KS. | Khách sỉ không dùng điểm, hạng, quà của khách lẻ

## v1308
- Hàng bạn đặt đã nhập kho: app báo ngay
Mới: Kho ghi sổ phiếu nhập thì điện thoại người đặt hàng báo ngay: đủ hay thiếu, số nhận, phần còn thiếu. Chi tiết đơn mua có ảnh phiếu giao từng đợt. | Hàng bạn đặt đã nhập kho: app báo ngay
Việc Kế toán / Thu mua: Bấm vào thông báo để mở đúng đơn, xem số nhận và ảnh. Muốn điện thoại rung thì bật thông báo của app. | Hàng bạn đặt đã nhập kho: app báo ngay
Việc Bếp / Kho: Chụp phiếu giao lúc nhận hàng rồi ghi sổ như mọi ngày. Hàng nhập từ đơn mua thì không cần nhắn tay "đã nhận đủ" vào nhóm. | Hàng bạn đặt đã nhập kho: app báo ngay

## v1307
- Đề xuất món mới và Kế toán tạo mã
- Kế toán duyệt đề xuất món mới
Mới: Một đề xuất ghi được nhiều size, mỗi size một giá, duyệt ra mỗi size một mã. Size chọn bằng nút, hệ thống gợi ý nhóm, size, giá và thành phần từ các món tương tự đang bán. | Đề xuất món mới và Kế toán tạo mã
Việc Bếp / Kho: Món có nhiều size thì chạm đủ các size sẽ bán rồi ghi giá từng dòng, không lập nhiều đề xuất. | Đề xuất món mới và Kế toán tạo mã
Việc Marketing: Món có nhiều size thì chạm đủ các size sẽ bán rồi ghi giá từng dòng, không lập nhiều đề xuất. | Đề xuất món mới và Kế toán tạo mã
Việc Kế toán / Thu mua: Xem giá từng size cạnh giá gợi ý, bấm Duyệt và tạo mã một lần cho mọi size. Phiếu cũ ghi gộp nhiều size thì Trả lại. | Kế toán duyệt đề xuất món mới

## v1306
- Madeleine: phân biệt khách Vagabond, khách Sonneto
- Madeleine: trả lời khách Sonneto
Mới: Mỗi khách trong Madeleine có nhãn dọc cạnh trái ghi Vagabond hoặc Sonneto. Đầu hàng lọc có hai chip kèm số khách, bấm để xem riêng từng hiệu. | Madeleine: phân biệt khách Vagabond, khách Sonneto
Việc Sales / Quầy: Nhìn nhãn dọc trước khi trả lời. Muốn trả lời riêng khách Sonneto thì bấm chip Sonneto. | Madeleine: phân biệt khách Vagabond, khách Sonneto

## v1305
- Bảng chấm công, khoá kỳ, xuất gửi Phòng Nhân sự
- Ca phát sinh theo giờ tháng và nhật ký sửa giờ
Mới: Bảng chấm công xem được ngày, tuần bất kỳ; lọc theo bộ phận, ca làm, loại nhân viên, từng vấn đề và tìm tên; Xuất Excel theo đúng bộ lọc, có thêm tệp tuần. | Bảng chấm công, khoá kỳ, xuất gửi Phòng Nhân sự

## v1304
- Đặt in: hệ thống soát báo giá giúp Thu mua
- Đổi file, kích thước khi đang xin báo giá in
- Gửi nhà in và ghi báo giá in
- Đặt in: duyệt giá, in lại
- Đặt in: đơn mua, hàng in để tặng
Mới: Báo giá in chờ duyệt có sẵn điểm bất thường, giá các lần mua trước, mức nên đề nghị và lời nhắn thương lượng để gửi nhà in. | Đặt in: hệ thống soát báo giá giúp Thu mua
Mới: Mẫu in đã duyệt mà cần đổi file hay kích thước thì bấm Đổi file, kích thước, khỏi tạo lại brief; link đã gửi giữ nguyên, bấm Chia sẻ link để chọn Zalo. | Đổi file, kích thước khi đang xin báo giá in
Mới: Thu mua duyệt giá in xong thì đơn mua soạn sẵn hiện ngay, xem lại rồi bấm Xác nhận đơn mua là xong. | Đặt in: đơn mua, hàng in để tặng
Mới: Tờ rơi, decal, thiệp tặng kèm hộp bánh chọn In để tặng: ghi thẳng chi phí 6418, Kho không phải nhập kho. | Đặt in: đơn mua, hàng in để tặng
Mới: Đơn mua và hoá đơn mua của việc đặt in ghi rõ in cho ai, mục đích gì. | Đặt in: đơn mua, hàng in để tặng
Việc Kế toán: Đối chiếu hoá đơn nhà in thì đọc khung Đặt in trên cùng để biết in cho tiệm hay cho đơn khách nào. | Đặt in: đơn mua, hàng in để tặng
Việc Kế toán: Hoá đơn nhà in của đồ tặng kèm hộp bánh: gắn mã In ấn để tặng cho dòng hàng, tài khoản tự về 6418, kiểm rồi ghi sổ. | Đặt in: đơn mua, hàng in để tặng
Việc Thu mua: Mở báo giá in chờ duyệt, đọc các dòng nhắc, bấm So giá ở đúng mặt hàng đã từng mua nếu mẫu chưa có giá cũ. | Đặt in: hệ thống soát báo giá giúp Thu mua

## v1303
- Lô chi MB cho phiếu hoàn tiền khách
Mới: Phiếu hoàn tiền khách đi chung Lô chi MB với hồ sơ nhà cung cấp. Tiền ra thì hệ thống khớp, ghi sổ từng phiếu. | Lô chi MB cho phiếu hoàn tiền khách
Việc Kế toán: Lập lô chi mới, chọn Loại hồ sơ Hoàn tiền, tích phiếu, rồi duyệt và xuất tệp như lô thường. | Lô chi MB cho phiếu hoàn tiền khách

## v1302
- Số từ giấy bếp: món hiện chữ cam
Sửa: Phiếu cân mẻ thành phẩm chỉ ghi vỏ lấy ra nên không còn hiện để cộng vào BTP sẵn. Bếp ghi tên bánh vào cột Mã món thì dòng đó vẫn được đọc. | Số từ giấy bếp: món hiện chữ cam

## v1301
- Bảng thông báo ở phân hệ Nhân sự
Sửa: Ghim tin, chọn Một nhân viên nay có đủ tên người đang làm có tài khoản app. | Bảng thông báo ở phân hệ Nhân sự
Sửa: Nhân viên bếp đang trong ca nhận được lời nhắc giấy còn thiếu trên điện thoại. | Bảng thông báo ở phân hệ Nhân sự

## v1300
- Bảng chấm công, khoá kỳ, xuất gửi Phòng Nhân sự
Sửa: Bảng chấm công lọc được theo chi nhánh ở Hôm nay, Tuần, Tháng; Xuất Excel chỉ gồm ca ở chi nhánh đang chọn. | Bảng chấm công, khoá kỳ, xuất gửi Phòng Nhân sự

## v1299
- Đếm bánh cuối ngày ở quầy và tủ Sales
Sửa: Từ 20:00, món chưa đếm ở quầy không hiện số Còn. Đếm món nào hiện món đó. | Đếm bánh cuối ngày ở quầy và tủ Sales
Việc Sales / Quầy: Sau 20:00 đếm bánh trong tủ, gõ số từng món. Vẫn bán và chốt ngày bình thường. | Đếm bánh cuối ngày ở quầy và tủ Sales

## v1298
- Khách tới quầy lấy bánh: bấm Khách đã lấy ở thẻ Thu tại quầy
Mới: Thẻ Thu tại quầy có nút Khách đã lấy trên từng đơn khách tự lấy, bấm xong màn Đơn hàng của Sales thấy ngay. | Khách tới quầy lấy bánh: bấm Khách đã lấy ở thẻ Thu tại quầy
Việc Sales / Quầy: Khách tới lấy bánh đặt trước: mở Đơn giao của quầy, thẻ Thu tại quầy, chọn Nhận hôm nay, đối chiếu rồi bấm Khách đã lấy. Không cần sang màn Đơn hàng. | Khách tới quầy lấy bánh: bấm Khách đã lấy ở thẻ Thu tại quầy

## v1297
- Đơn đặt trước là hàng tặng: đánh dấu lúc tạo đơn
Mới: Đơn tặng đánh dấu Hàng tặng ngay lúc lên đơn: chọn loại, lý do, người nhận. Khách không nhận tin đòi tiền, nhân viên giao hàng không thu tiền, hoá đơn tự vào Hàng tặng chờ duyệt. | Đơn đặt trước là hàng tặng: đánh dấu lúc tạo đơn
Việc Sales / Quầy: Đơn The Vagabond tặng thì bấm Hàng tặng ở mục Thanh toán, không chọn tạm Tiền mặt nữa. | Đơn đặt trước là hàng tặng: đánh dấu lúc tạo đơn

## v1296
- Màn Tính tiền trên máy tính, iPad để ngang
- Trang khách quét QR trên bàn để chọn món
Mới: Màn Tính tiền trên máy tính, iPad để ngang có lưới món ảnh lớn bên trái, hoá đơn và nút Thu tiền luôn nằm bên phải. Điện thoại giữ như cũ. | Màn Tính tiền trên máy tính, iPad để ngang
Mới: Trang khách quét QR trên bàn dạng thẻ ảnh, có mục Được gọi nhiều, ô tìm món, chọn Đá hoặc Nóng ngay trong món. | Trang khách quét QR trên bàn để chọn món
Việc Marketing: Món nào chưa có ảnh thì thêm ảnh ở Biên tập menu. Món không có ảnh không vào được mục Được gọi nhiều. | Trang khách quét QR trên bàn để chọn món

## v1295
- Chấm công: vào ca, ra ca
- Bạn đồng hành trên màn Chấm công
Sửa: Mở Chấm công là thấy trọn nút Vào ca, Ra ca, không phải cuộn. Bạn đồng hành, lời chào, giờ ca phát sinh và thẻ nhắc nằm ngay dưới nút. | Chấm công: vào ca, ra ca

## v1294
- Tạo mã hàng mới ngay trên báo giá
- Máy mới về: chụp tem, và mua lại đúng máy cũ
Mới: Báo giá có món chưa có mã thì hệ thống soạn sẵn tên, quy cách, hãng. Thu mua xem rồi bấm Tạo mã này. | Tạo mã hàng mới ngay trên báo giá
Mới: Nhập kho máy từ 500.000 đồng thì máy tự có trong Thiết bị và bảo trì, kèm mã hàng, đơn mua, bảo hành. | Máy mới về: chụp tem, và mua lại đúng máy cũ
Việc Bếp / Kho: Mở chip Chờ chụp tem, chụp tem và chọn chỗ đặt cho máy mới về. | Máy mới về: chụp tem, và mua lại đúng máy cũ
Việc Kế toán / Thu mua: Mua máy mới thì soạn đơn từ báo giá, kiểm ô Bảo hành rồi mới lưu. | Tạo mã hàng mới ngay trên báo giá

## v1292
- Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Sửa: Đơn tặng mà ô người nhận đang để số người đặt, còn số người nhận gõ trong ô địa chỉ, thì vận đơn tự lấy đúng tên, số người nhận. Tin gửi khách không còn gọi khách bằng tên nhóm chat. | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
- Madeleine: ô còn thiếu, địa chỉ gợi ý và sổ địa chỉ tự có
Sửa: Tạo đơn: dán địa chỉ có kèm tên, số người nhận thì máy tự chuyển sang ô người nhận. Gắn thẻ Quà tặng thì ô người nhận tự mở. | Madeleine: ô còn thiếu, địa chỉ gợi ý và sổ địa chỉ tự có
Việc Sales / Quầy: Đơn tặng: xem lại tên, số ở ô người nhận trước khi bấm Tạo đơn. | Madeleine: ô còn thiếu, địa chỉ gợi ý và sổ địa chỉ tự có

## v1291
- Giao brief quay video, reel
- Nhận brief quay video, ghi góc quay
- Xem, góp ý và duyệt video
- Góp ý và duyệt bản thiết kế
Mới: Brief quay video có link tham khảo, nhạc, giọng đọc, nơi quay và từng cảnh. AI soạn sẵn cảnh quay để sửa lại. | Giao brief quay video, reel
Mới: Người quay ghi góc quay của mình, đánh dấu từng cảnh đã quay, chép lời đọc ngay trong brief. | Nhận brief quay video, ghi góc quay
Mới: Người quay nộp video tới 50 MB ngay trong brief. Người duyệt xem trên app, dừng ở giây nào góp ý đúng giây đó. | Xem, góp ý và duyệt video
Mới: Video tự xoá 7 ngày sau khi duyệt để app nhẹ. Người quay giữ bản gốc. | Xem, góp ý và duyệt video
Việc Marketing: Giao quay video, reel cho The Vagabond và Pastry Monk Ted bằng nút Quay video trong Brief thiết kế, không gửi link lẻ qua Zalo. | Giao brief quay video, reel

## v1290
- Đơn sỉ web: duyệt khách sỉ và giao đơn
Sửa: Bỏ màn Xuất bán sỉ trong phân hệ Xuất kho vì chưa ai dùng. Giao hàng cho khách sỉ làm ở Đơn sỉ web, link cũ tự mở sang đó. | Đơn sỉ web: duyệt khách sỉ và giao đơn

## v1289
- Tách riêng từng ly, từng cái cùng món
Mới: Dòng món từ 2 ly trở lên có nút Tách riêng 1 ly để chọn đá, đường, ghi chú riêng cho ly đó. Có ở màn Tính tiền và khi Sửa hoá đơn. | Tách riêng từng ly, từng cái cùng món
Sửa: Chọn lại món đã có đá, đường hay ghi chú riêng thì thành dòng mới, không còn cộng vào ly trước. | Tách riêng từng ly, từng cái cùng món
Sửa: Quà trong ví nằm dòng riêng, ghi rõ là quà. Xoá quà hay bỏ mã không làm mất món khách mua cùng loại. | Khách dùng quà trong ví tại quầy và trên đơn đặt
Việc Sales / Quầy: Khách gọi hai ly cùng món mà dặn khác nhau: bấm Tách riêng 1 ly, chọn cho ly vừa tách. Món trong combo chưa tách được, ghi vào ô ghi chú bill. | Tách riêng từng ly, từng cái cùng món


## v1288
- Không đổi thao tác: chỉ đổi hình, tiêu đề hiện ra khi dán link app hay link trang khách vào Zalo, Messenger.

## v1287
- Gửi khách link theo dõi giao hàng
Sửa: Trang, thư và tin gửi khách ghi The Vagabond, không còn ghi tiệm. Trang xuất hoá đơn gọi Quý khách. | Gửi khách link theo dõi giao hàng

## v1284
- Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Sửa: Danh sách 10 món của kho bếp đưa món có tồn trên máy cao vô lý lên trước, để phiếu điều chuyển máy soạn đúng món bếp cần. | Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Việc Bếp / Kho: Đếm như mọi ngày. Vài ngày đầu gặp nhiều nguyên liệu chính, cân thật rồi nhập đúng gram. | Bếp đếm 10 món mỗi sáng: Đếm hôm nay

## v1283
- Không đổi thao tác: bấm chuông bình luận khách, chuông đánh giá Google trên điện thoại thì mở đúng bình luận, đúng đánh giá thay vì mở màn danh sách. Tuần này nên đăng không gợi ý món vừa có bài nhắc tên riêng của món.

## v1282
- Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Sửa: Trang khách xác nhận hiện ngày giao, giờ giao thành hai chip, bánh chỉ còn tên và mã. Đơn không có khung giờ ghi Trong ngày, không còn hiện sai giờ. Zalo trục trặc thì tin gửi qua WhatsApp. | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Việc Sales / Quầy: Khách muốn đổi giờ: mở đơn, chọn chip khung giờ, bấm Lưu thay đổi, hệ thống hỏi lại khách theo giờ mới. Đơn nào thiếu khung giờ thì chọn khung trước ngày giao. | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi

## v1281
- Xem hoá đơn ngày khác và bỏ lọc ở danh sách hoá đơn
- Khách sau quét nhầm mã QR của hoá đơn trước
Sửa: Hoá đơn hôm nay và bảng Chốt ca của quầy chỉ tính hoá đơn bán hôm nay. Hoá đơn ngày cũ ghi sổ bù nằm ở danh sách của ngày bán. | Xem hoá đơn ngày khác và bỏ lọc ở danh sách hoá đơn
Mới: Nhận đủ tiền thì mã QR tự ẩn. Mã đã nhận tiền mà hoá đơn đổi số thì hệ thống nhắc lưu rồi mở hoá đơn mới. | Khách sau quét nhầm mã QR của hoá đơn trước
Sửa: Khoản chuyển khoản đã gắn tay cho hoá đơn nào thì chỉ tính cho hoá đơn đó. | Khách sau quét nhầm mã QR của hoá đơn trước

## v1280
- Đếm bánh mùa cuối ngày
- Bánh mùa còn bán: biết nên đăng món nào
- Phòng Sales trên Hôm nay của giám đốc
Sửa: Panettone, khúc cây còn bán sau Noel nay có trong tấm Đếm bánh, khối Bánh mùa của giám đốc và Marketing. Món chưa đếm ghi dấu ?, không ghi không thừa. | Đếm bánh mùa cuối ngày
Việc Sales / Quầy: Đếm Panettone, khúc cây một lần ở Kiểm bánh, tab Sales, tấm Đếm bánh. Quản lý Sales bấm Nhận số đếm này. | Đếm bánh mùa cuối ngày

## v1279
- Đặt thêm hộp, cup bánh mùa: hệ thống tính nên đặt bao nhiêu
Sửa: Bánh Giáng sinh bán tiếp sau mùa thì hộp, cup, túi chỉ tính theo đơn khách đã đặt, không nhân nhịp bán dịp lễ tới hết mùa Tết. | Đặt thêm hộp, cup bánh mùa: hệ thống tính nên đặt bao nhiêu

## v1278
- Phiếu làm món chỉ ra món mới
- In hoá đơn, in tạm tính, phiếu làm món và tem món
- Nhận đơn khách gọi món tại bàn qua QR
Sửa: Phiếu làm món chỉ in món chưa in. Khách gọi thêm hay tính tiền, món đã ra không in lại; muốn in lại thì bấm nút, tờ giấy ghi IN LẠI. | Phiếu làm món chỉ ra món mới
Mới: Màn bill quầy có chip Đã in phiếu làm món x1, x2 ngay dưới tên món nước. | Phiếu làm món chỉ ra món mới
Việc Sales / Quầy: Phiếu ghi GỌI THÊM chỉ có món mới, quầy bar pha đúng tờ đó. Phiếu ghi IN LẠI thì không pha thêm. | Phiếu làm món chỉ ra món mới

## v1277
- Mở app trên điện thoại
Mới: Từ nay tới hết Rằm tháng Giêng 20/02/2027, logo app là đầu dê trên hộp Tết. iPhone đã cài app vẫn giữ logo cũ, không cần xoá app cài lại. | Mở app trên điện thoại
- Số thông báo ở góc biểu tượng app
Mới: Biểu tượng app trên iPhone hiện số việc và tin đang chờ, cùng số với chuông trong app. Cần đã bật thông báo. | Số thông báo ở góc biểu tượng app

## v1276
- Giấy bếp hôm nay: món nào phải ghi, món nào không
- Thưởng bếp nộp đủ giấy
Mới: Bảng thông báo liệt kê món nào hôm nay phải ghi giấy, món nào không cần, tính từ Yêu cầu sản xuất. Mỗi món ghi một lần một tuần. | Giấy bếp hôm nay: món nào phải ghi, món nào không
Mới: Bếp ghi vào phiếu, sổ tay hay giấy trắng đều được, không chờ in. Chụp gửi nhóm Zalo bếp là hệ thống tự đánh dấu. | Giấy bếp hôm nay: món nào phải ghi, món nào không
Việc Bếp / Kho: Đầu ca mở Nhân sự, xem Bảng thông báo, ghi giấy các món ở phần Phải ghi rồi chụp gửi nhóm Zalo của bếp. | Giấy bếp hôm nay: món nào phải ghi, món nào không

## v1275
- Điểm sáng trong tuần trên Hôm nay của giám đốc
Mới: Mỗi thứ Sáu, Hôm nay của giám đốc có Điểm sáng trong tuần: tranh vẽ doanh thu bảy ngày, bánh tăng mạnh, lời khách khen, đơn đã giao, việc đội làm được. | Điểm sáng trong tuần trên Hôm nay của giám đốc
Mới: 08:00 thứ Sáu, nhóm Zalo Ban giám đốc nhận tin Điểm sáng trong tuần. | Điểm sáng trong tuần trên Hôm nay của giám đốc

## v1274
- Đơn bánh mùa trên bảng Kiểm bánh ngày
Mới: Kiểm bánh có khung Bánh mùa giao ngày này, liệt kê đơn bánh mùa của ngày đang xem. Khung chỉ để xem, không trừ vào Bán được. | Đơn bánh mùa trên bảng Kiểm bánh ngày
Sửa: Bánh hết BTP sẵn và không có đơn thì ô Web nhận hiện 0, không còn số âm lạ. | Đơn bánh mùa trên bảng Kiểm bánh ngày
Việc Bếp / Kho: Mở Kiểm bánh, xem khung Bánh mùa giao ngày này. Món nào phải làm thì bấm Thêm vào bảng để Sales ghi Bếp làm. | Đơn bánh mùa trên bảng Kiểm bánh ngày

## v1273
- Phiếu phạt: quản lý ghi lỗi, Kế toán duyệt
- Phiếu phạt: nhân viên xem và gửi ý kiến
- Phiếu thưởng: lập từ màn Biến động nhân sự
Mới: Biến động nhân sự có thêm Phiếu phạt và Phiếu thưởng. Phiếu phạt chỉ ghi lỗi để đánh giá và xét thưởng Tết, không trừ tiền, không trừ phép. | Phiếu phạt: quản lý ghi lỗi, Kế toán duyệt
Mới: Hệ thống liệt kê sẵn người đi muộn, về sớm, nghỉ không có đơn trong 14 ngày qua để quản lý bấm lập phiếu. | Phiếu phạt: quản lý ghi lỗi, Kế toán duyệt
Việc Kế toán: Mở Việc cần làm, dòng Phiếu phạt chờ duyệt, đọc sự việc rồi Duyệt hoặc Từ chối. | Phiếu phạt: quản lý ghi lỗi, Kế toán duyệt

## v1272
- Đơn hàng Madeleine: đọc nhanh bánh, lời chúc trên thẻ đơn
Sửa: Thẻ đơn hộp Tết không lặp tên hộp nữa. Nhiều hộp cùng chữ thì hiện một lần, nhãn Áp cho ghi mấy cái. | Đơn hàng Madeleine: đọc nhanh bánh, lời chúc trên thẻ đơn

## v1271
- Giấy bếp hôm nay: món nào phải ghi, món nào không
Sửa: Ngày bếp không có món nào phải ghi hiện gạch ngang, không còn dấu chéo như ngày thiếu giấy. | Giấy bếp hôm nay: món nào phải ghi, món nào không

## v1270
- Nhập tệp sao kê ngân hàng
- Số dư ngân hàng so với sổ cái
Mới: Thả sổ phụ ngân hàng vào Nhập sao kê, máy so số dư và từng giao dịch với SePay, sổ cái, chỉ đúng khoản thiếu hay lệch. | Nhập tệp sao kê ngân hàng
Việc Kế toán: Đầu tháng tải sổ phụ từng tài khoản, thả vào Nhập sao kê, ghi dòng còn thiếu rồi bấm Chốt số dư. | Nhập tệp sao kê ngân hàng

## v1269
- Không đổi thao tác: hai đơn cùng món ghi sổ cùng lúc thì đơn sau trừ đúng số bánh còn lại, không phải chờ lượt trừ bù của giờ sau.

## v1266
- Hoá đơn bán từ 01/01/2027: doanh thu và phải thu theo kênh
Mới: Hoá đơn bán ghi từ 01/01/2027 tự tách doanh thu 5112, 5113. Đơn trả qua Grab, Shopee, thẻ, OnePay ghi Nợ thẳng 1311 tới 1317. | Hoá đơn bán từ 01/01/2027: doanh thu và phải thu theo kênh
Việc Kế toán / Thu mua: Với hoá đơn từ 01/01/2027 không lập bút toán chuyển từ 131 sang tài khoản đối tác. Tiền đối tác về vẫn ghi Có 1311 tới 1317 như đang làm. | Hoá đơn bán từ 01/01/2027: doanh thu và phải thu theo kênh

## v1265
- Quà tặng kèm đơn trên hoá đơn và sổ kho
Sửa: Quà 0 đ kèm đơn mua, như khăn hộp Tết, ghi giá mua vào giá vốn 632. Đơn Hàng tặng không kèm mua vẫn vào chi phí biếu tặng. | Quà tặng kèm đơn trên hoá đơn và sổ kho
- Đơn Hàng tặng tự trừ kho từ 01/01/2027
Mới: Từ 01/01/2027 đơn Hàng tặng ghi sổ thì tự trừ kho điểm bán, giá mua vào 64181. Thiếu hàng vẫn ghi sổ, hàng về máy trừ bù. | Đơn Hàng tặng tự trừ kho từ 01/01/2027
Việc Kế toán / Thu mua: Từ 01/01/2027 không lập phiếu xuất tay cho đơn Hàng tặng. Đơn còn chờ hàng xem ở Hoá đơn chưa trừ kho. | Đơn Hàng tặng tự trừ kho từ 01/01/2027

## v1264
- Số từ giấy bếp: món hiện chữ cam
Sửa: Phiếu cân mẻ bếp sửa số rồi gửi lại thì hệ thống nhắc cả hai phiếu và không tích sẵn, để khỏi cộng BTP sẵn hai lần. | Số từ giấy bếp: món hiện chữ cam

## v1263
- Số nên đặt của từng món ở Gom yêu cầu mua
- Đặt thêm hộp, cup bánh mùa: hệ thống tính nên đặt bao nhiêu
- Đếm hộp, cup bánh mùa trước khi đặt thêm
- Kế hoạch mua hàng cho bánh theo mùa
Mới: Gom yêu cầu mua hiện số nên đặt cho mọi món, tính từ lượng kho xuất thật và hàng đang về. Đặt nhiều hơn vẫn được, hệ thống hỏi một lý do và ghi tên người đặt vào đơn. | Số nên đặt của từng món ở Gom yêu cầu mua
Mới: Hộp, cup bánh mùa tính theo số bánh còn phải bán tới hết mùa. | Đặt thêm hộp, cup bánh mùa: hệ thống tính nên đặt bao nhiêu
Mới: Có người xin mua hộp, cup bánh mùa thì kho đang giữ nhận sẵn phiếu đếm, chỉ đúng mấy mã đó. | Đếm hộp, cup bánh mùa trước khi đặt thêm
Sửa: Kế hoạch mua hàng trừ bao bì ở mọi kho, không đòi mua lại hộp đã chuyển sang quầy. | Kế hoạch mua hàng cho bánh theo mùa
Việc Kế toán / Thu mua: Mở Gom yêu cầu mua hoặc Danh mục sản phẩm, chọn bánh ở ô Dùng cho bánh cho từng hộp, túi bánh mùa đang dùng. Chưa chọn thì chưa có số nên đặt. | Đặt thêm hộp, cup bánh mùa: hệ thống tính nên đặt bao nhiêu

## v1262
- Bảng thông báo ở phân hệ Nhân sự
- Giấy bếp hôm nay: món nào phải ghi, món nào không
- Thưởng bếp nộp đủ giấy
Mới: Phân hệ Nhân sự có Bảng thông báo. Hệ thống tự ghim ca sắp tới, hồ sơ còn thiếu, đơn chờ duyệt, ngày lễ; giám đốc và quản lý ghim thêm tin. | Bảng thông báo ở phân hệ Nhân sự
Mới: Bếp thấy hôm nay đã nộp mấy tờ giấy, còn thiếu tờ nào, ai xong việc thì nhận giúp. | Giấy bếp hôm nay: món nào phải ghi, món nào không
Việc Bếp / Kho: Mở Nhân sự, xem tờ giấy bếp còn thiếu trên Bảng thông báo, bấm Xung phong nhận tờ này rồi ghi, chụp gửi nhóm Zalo của bếp. | Giấy bếp hôm nay: món nào phải ghi, món nào không

## v1261
- Phí giao của đơn sỉ dưới 3 triệu
Mới: Đơn sỉ dưới 3.000.000 đ tính phí giao theo quãng đường, từ 3.000.000 đ miễn phí. Quán thấy phí trước khi gửi, phí vào thẳng mã QR và hoá đơn. | Phí giao của đơn sỉ dưới 3 triệu
Việc Sales / Quầy: Đơn ghi Chưa có phí giao thì mở đơn, bấm Điền phí giao trước khi xuất hoá đơn. Lên đơn hộ quán ở thẻ Tạo đơn thì làm theo câu nhắc phí giao. | Phí giao của đơn sỉ dưới 3 triệu

## v1260
- Khách mở link của đơn: thanh toán và trạng thái đơn hàng
- Madeleine: gửi link trả thẻ cho đơn
- Khách trả công nợ hoặc phiếu đề nghị thanh toán bằng thẻ OnePay
Sửa: Link trả thẻ chỉ nhận thẻ. Khách chọn Thẻ quốc tế hoặc Thẻ ATM nội địa, trang OnePay không còn mã QR riêng nên tiền chuyển khoản luôn về thẳng tài khoản tiệm. | Khách mở link của đơn: thanh toán và trạng thái đơn hàng
Việc Sales / Quầy: Gửi khách link của đơn trong app, không tạo link trên trang quản lý OnePay. | Madeleine: gửi link trả thẻ cho đơn

## v1259
- Giá hợp đồng sỉ: Kế toán duyệt giá thấp hơn mức sàn
Mới: Giá hợp đồng sỉ chờ duyệt có sẵn giá vốn, phần còn lại, giá quán khác và đề xuất Nên duyệt, Cần xem hay Nên trả lại. | Giá hợp đồng sỉ: Kế toán duyệt giá thấp hơn mức sàn
Việc Kế toán: Mở Giá hợp đồng sỉ, đọc khung Hệ thống đề xuất trên từng giá rồi Duyệt hoặc Trả lại. Duyệt xong giá áp luôn, không cần giám đốc xác nhận. | Giá hợp đồng sỉ: Kế toán duyệt giá thấp hơn mức sàn

## v1258
- Ca phát sinh: khai người nghỉ một hay hai ngày một tuần
- Ca phát sinh: tháng này còn phải làm bao nhiêu tiếng
- Thông báo khi nhân viên vào ca, ra ca
Mới: Người chấm Ca phát sinh thấy ngay tháng này đã làm bao nhiêu, còn phải làm bao nhiêu tiếng: trên màn Chấm công, lúc bấm Vào ca, Ra ca, và trên điện thoại sau mỗi lần Ra ca. | Ca phát sinh: tháng này còn phải làm bao nhiêu tiếng
Mới: Chuẩn tháng của Ca phát sinh tính theo từng người nghỉ một hay hai ngày một tuần, đếm ngày công như bảng lương Adecco, từ tháng 1/2027. | Ca phát sinh: khai người nghỉ một hay hai ngày một tuần
Việc Kế toán: Bảng chấm công, chip Tháng: xem lại số ngày nghỉ mỗi tuần của người chấm Ca phát sinh trước khi khoá kỳ tháng 1. | Ca phát sinh: khai người nghỉ một hay hai ngày một tuần

## v1257
- Số từ giấy bếp: điền Bếp làm và BTP sẵn
- Số từ giấy bếp: món hiện chữ cam
- Tin Zalo của giám đốc: chọn nhóm bếp gửi giấy
Mới: Bếp gửi ảnh giấy trong nhóm Zalo như mọi ngày. Hệ thống đọc Sổ lệnh sản xuất và phiếu cân mẻ, để sẵn số ở Kiểm bánh, nút Số từ giấy bếp. Người xem lại rồi bấm Ghi. | Số từ giấy bếp: điền Bếp làm và BTP sẵn
Việc Bếp / Kho: Mỗi ngày ghi Số thành phẩm trên Sổ lệnh sản xuất và ô Ra được trên phiếu cân mẻ, chụp gửi nhóm Zalo của bếp ngay khi làm xong. Không phải gõ số vào app. | Số từ giấy bếp: điền Bếp làm và BTP sẵn
Việc Sales / Quầy: Ở Kiểm bánh, bấm Số từ giấy bếp, so số với ảnh giấy rồi bấm Ghi, thay vì gõ từng ô. | Số từ giấy bếp: điền Bếp làm và BTP sẵn

## v1255
- Đơn sỉ web: duyệt khách sỉ và giao đơn
- Hoá đơn chưa trừ kho và trừ bù
Sửa: Đơn sỉ giao rồi thì xuất được hoá đơn ngay cả khi kho chưa đủ bánh trên sổ: kho trừ phần đang có, phần thiếu máy tự trừ khi hàng về. | Đơn sỉ web: duyệt khách sỉ và giao đơn
Việc Sales / Quầy: Giao đơn sỉ xong bấm Giao hàng và xuất hoá đơn, không phải chờ Kho nhập đủ số. | Đơn sỉ web: duyệt khách sỉ và giao đơn
Việc Kế toán / Thu mua: Hoá đơn sỉ còn chờ hàng nằm ở Hoá đơn chưa trừ kho, điểm Sales; nút Trừ bù cả điểm này gồm cả đơn sỉ. | Hoá đơn chưa trừ kho và trừ bù

## v1254
- Phân công giao đơn event ở màn Đơn hàng Madeleine
Mới: Đơn event, tea break, bánh công ty nằm chung màn Đơn hàng: chip Event, đủ món, còn thu bao nhiêu, bấm Phân công giao hàng như đơn lẻ. | Phân công giao đơn event ở màn Đơn hàng Madeleine
Việc Sales / Quầy: Đơn event sắp giao thì mở Đơn hàng, lọc nguồn Event, bấm Phân công giao hàng. | Phân công giao đơn event ở màn Đơn hàng Madeleine

## v1253
- Đơn sỉ web: duyệt khách sỉ và giao đơn
- Đơn sỉ web: chốt ngày giao và nhóm Đơn sỉ trên Kiểm bánh
- Đơn sỉ web: ngày làm của Bếp
Sửa: Khách sỉ trả công nợ thì đơn đang chờ chuyển khoản tự đổi sang công nợ, trừ đơn đã có tiền về. | Đơn sỉ web: duyệt khách sỉ và giao đơn
Mới: Đơn sỉ nằm chung màn Đơn hàng, thẻ liệt kê đủ món, chốt ngày, phân công, xuất hoá đơn ngay trong đơn. | Đơn sỉ web: duyệt khách sỉ và giao đơn
Việc Sales / Quầy: Quán quen trả cuối kỳ mà đơn còn ghi Chờ chuyển khoản thì mở đơn, bấm Khách này trả công nợ. | Đơn sỉ web: duyệt khách sỉ và giao đơn

## v1252
- Giao brief thiết kế cho Designer
- Nhận brief, nộp bản thiết kế
- Góp ý và duyệt bản thiết kế
Mới: Giám đốc xem và duyệt hình ngay trong chat với trợ lý, brief trên app tự đổi trạng thái. | Góp ý và duyệt bản thiết kế
Sửa: Tin về brief thiết kế chỉ báo qua app, không gửi Zalo riêng nữa. | Nhận brief, nộp bản thiết kế
Việc Marketing: Designer nộp hình ở Brief thiết kế, không gửi qua Zalo. Mọi người bật thông báo của app trên điện thoại. | Nhận brief, nộp bản thiết kế

## v1251
- Không đổi thao tác: ảnh và câu xem trước khi dán link Cổng nhà cung cấp, báo giá in, Phòng Nhân sự, theo dõi giao hàng, đơn hàng vào Zalo.

## v1250
- Trả lời bình luận Facebook, Instagram, Threads
- Bài Threads viết riêng, gọn trong một bài
- Xem số của từng bài đăng, bài nào ra đơn
- Tuần này nên đăng gì
- Chân bài (CTA) theo chủ đề
Mới: Bình luận dưới bài Facebook, Instagram, Threads về Madeleine, có câu soạn sẵn, bấm là gửi. Giám đốc bật thì câu có đủ dữ liệu hệ thống tự trả lời. | Trả lời bình luận Facebook, Instagram, Threads
Mới: Mỗi bài đã đăng hiện lượt xem, tương tác và số đơn web đến từ đúng bài đó. | Xem số của từng bài đăng, bài nào ra đơn
Mới: Sáng thứ Hai hệ thống đề xuất tối đa ba bài cho tuần, bấm Viết bài là có bài nháp. | Tuần này nên đăng gì
Sửa: AI viết Threads riêng, một ý, gọn trong một bài, không còn cắt khúc bài Facebook. | Bài Threads viết riêng, gọn trong một bài
Việc Sales / Quầy: Mở Madeleine, bấm nút hình bong bóng, đọc câu soạn sẵn rồi gửi. | Trả lời bình luận Facebook, Instagram, Threads
Việc Marketing: Sáng thứ Hai mở Kế hoạch marketing, mục Ý tưởng, bấm Viết bài ở khối Tuần này nên đăng. | Tuần này nên đăng gì

## v1249
- Đếm một món bánh trên bảng Kiểm bánh
- Đếm bánh cuối ngày ở quầy và tủ Sales
Sửa: Bấm ô Kiểm tay của món nào thì chỉ hiện đúng món đó để gõ số, không sổ ra cả danh sách. Có nút Đếm tiếp sang món chưa đếm kế tiếp. | Đếm một món bánh trên bảng Kiểm bánh
Sửa: Danh sách đếm đứng yên khi món trên báo lệch; gõ số xong bấm nút lọc ăn ngay lần đầu. Bảng Kiểm bánh và Kiểm BTP không còn mất số đang gõ khi ô trước vừa lưu xong; bấm đổi ngày, đổi quầy hay nút khác ngay sau khi gõ thì số vẫn vào đúng chỗ. | Đếm bánh cuối ngày ở quầy và tủ Sales
Sửa: Trang Kiểm bánh và trang Bán thành phẩm bánh ổ theo giao diện mới của app: số Còn to kèm phép tính, nút Đếm bánh ở đầu, lọc nhóm và trạng thái bấm mới sổ. Cách tính giữ nguyên. | Đếm một món bánh trên bảng Kiểm bánh
Việc Sales / Quầy: Đếm lẻ một món thì bấm ô Kiểm tay của món đó. Đếm cả tủ thì bấm Đếm bánh như cũ. | Đếm một món bánh trên bảng Kiểm bánh

## v1248
- Trang Bánh sỉ: ngày nhận, phường giao, gửi đơn
Sửa: Trang Bánh sỉ trên máy tính dàn hết bề ngang như trang đặt bánh: phần giới thiệu và thẻ đăng ký nằm cạnh nhau, món xếp thẻ ảnh bốn cột, tài khoản chia hai cột. Điện thoại vẫn một cột. | Trang Bánh sỉ: ngày nhận, phường giao, gửi đơn

## v1247
- Web đặt bánh: tin Zalo kèm link giao hàng cho khách
- Đơn từ chat: link giao hàng tự gửi Zalo khi chat không gửi được
Mới: Khung chat không gửi được thì link theo dõi giao hàng tự gửi qua Zalo tới số người đặt. | Đơn từ chat: link giao hàng tự gửi Zalo khi chat không gửi được
Mới: Khách đặt web không dùng Zalo thì tin link theo dõi giao hàng tự gửi qua WhatsApp. Chạy sau khi Meta duyệt mẫu tin. | Web đặt bánh: tin Zalo kèm link giao hàng cho khách

## v1246
- Hệ thống soát sẵn phiếu hoàn tiền trước khi chi
- Khách quẹt thẻ hoặc trả tiền mặt dư, hệ thống tự nối chat
Mới: Mở phiếu hoàn tiền Chờ chi là thấy ngay Nên chi hay Cần xem, kèm đoạn chat khách xin hoàn. Hệ thống tự tìm chat, không chặn ai, Kế toán vẫn là người quyết. | Hệ thống soát sẵn phiếu hoàn tiền trước khi chi
Sửa: Khách quẹt thẻ hoặc trả tiền mặt dư thì nút Chuyển lại tiền dư đã thấy phần dư, không còn báo đã nhận 0 đ. | Khách quẹt thẻ hoặc trả tiền mặt dư, hệ thống tự nối chat
Việc Kế toán: Mở phiếu Chờ chi, đọc khung soát đầu phiếu. Báo chọn nhầm nút thì từ chối để Sales lập lại, đừng chi. | Hệ thống soát sẵn phiếu hoàn tiền trước khi chi
Việc Sales / Quầy: Khách trả dư mà vẫn nhận đủ bánh thì bấm Chuyển lại tiền dư, không bấm Hoàn tiền. | Khách quẹt thẻ hoặc trả tiền mặt dư, hệ thống tự nối chat

## v1245
- Lô chi MB: đang ghi nhận thì mất mạng, lỡ đóng màn
Mới: Bấm Ghi nhận các dòng đã khớp thì hệ thống ghi từng hồ sơ và hiện đang tới hồ sơ thứ mấy. Lỡ mất mạng giữa chừng thì bấm lại để làm tiếp, không ghi lần hai. | Lô chi MB: đang ghi nhận thì mất mạng, lỡ đóng màn

## v1244
- Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Sửa: Tin hỏi khách trước khi giao gửi trong ngày giao, trước khung giờ của từng đơn 1 tiếng rưỡi, sớm nhất 6h45. Không hỏi từ hôm trước nữa. | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi

## v1243
- Góc tĩnh: đổi tiếng gõ mõ
Mới: Màn Gõ mõ có nút Đổi tiếng: Mõ gỗ, Techno theo tay, Techno nhịp nền, Lofi, Handpan, Piano Satie. Điện thoại nhớ tiếng đã chọn. | Góc tĩnh: đổi tiếng gõ mõ

## v1242
- Hộ chiếu bánh, tích hành tinh theo giá trị hoá đơn (Le Passeport Vagabond)
Mới: Chương trình khuyến mãi có mục Hộ chiếu bánh: 100.000 đ hoá đơn là một hành tinh, đủ 10 thì khách tự chọn 1 món quà. | Hộ chiếu bánh, tích hành tinh theo giá trị hoá đơn (Le Passeport Vagabond)
Việc Marketing: Muốn chạy thì chọn Mô phỏng trước để xem bao nhiêu khách sẽ đủ hành tinh, giám đốc duyệt rồi mới bật Tự chạy. Mặc định đang Tắt. | Hộ chiếu bánh, tích hành tinh theo giá trị hoá đơn (Le Passeport Vagabond)
Việc Marketing: Khai từ 2 tới 6 món quà ở mục Ưu đãi để khách tự chọn 1, nhớ gắn ảnh cho từng món. | Hộ chiếu bánh, tích hành tinh theo giá trị hoá đơn (Le Passeport Vagabond)
Việc Marketing: Muốn thay bìa, nền trời, ngôi sao hay hành tinh thì đổi ở trình biên tập web, mục Ảnh trên trang. Để trống thì dùng hình có sẵn. | Hộ chiếu bánh, tích hành tinh theo giá trị hoá đơn (Le Passeport Vagabond)

## v1241
- Đếm bánh mùa cuối ngày
- Bánh mùa còn bán: biết nên đăng món nào
- Phòng Sales trên Hôm nay của giám đốc
- Việc hôm nay: xem nhận định và giao việc
Mới: Bánh mùa đếm chung tấm Đếm bánh cuối ngày. Số còn bán trên web đi theo lần đếm, lệch thì quản lý Sales nhận số. | Đếm bánh mùa cuối ngày
Mới: Xin bếp làm thêm bánh mùa mà số đếm đã cũ hoặc đang thừa thì hệ thống nhắc đếm lại trước, vẫn gửi được. | Đếm bánh mùa cuối ngày
Mới: Kế hoạch marketing có khối Bánh mùa còn bán: món nào nên đăng, món nào khoan đăng, bấm là có bài nháp. | Bánh mùa còn bán: biết nên đăng món nào
Mới: Hôm nay của giám đốc có khối Phòng Sales: bốn ô số, thanh bánh mùa đã bán và còn, bảng cột việc Sales, báo cáo lúc 21 giờ. | Phòng Sales trên Hôm nay của giám đốc
Mới: Việc giao nhầm người thì quản lý chuyển được sang người khác. | Việc hôm nay: xem nhận định và giao việc
Việc Sales / Quầy: Cuối mỗi ngày đếm bánh mùa ở Kiểm bánh, tab Sales, tấm Đếm bánh. Quản lý Sales xem món lệch rồi bấm Nhận số đếm này. | Đếm bánh mùa cuối ngày
Việc Marketing: Trước khi soạn bài bánh mùa, xem nhãn ở khối Bánh mùa còn bán trong Kế hoạch marketing. | Bánh mùa còn bán: biết nên đăng món nào

## v1240
- Chấm công: vào ca, ra ca
Sửa: Nút Vào ca, Ra ca vẽ thành cánh cửa. Cửa mở là chưa vào ca, chấm xong cửa đóng; Ra ca xong cửa mở lại. Có 10 mẫu, mỗi ngày tự đổi một mẫu. | Chấm công: vào ca, ra ca

## v1239
- Đơn hôm trước máy tự ghi sổ
- Vì sao đơn còn treo, chưa ghi sổ được
Mới: Bill tại quầy của hôm trước nay đã đủ điều kiện được máy tự chuyển sang ngày mới, ghi sổ và xuất hoá đơn, như đơn của Sales. | Đơn hôm trước máy tự ghi sổ
Mới: Tin đơn chưa ghi sổ lúc 23:55 chỉ nêu lỗi trong 24 giờ qua. Đơn 0 đồng có lý do riêng. Thứ Hai kèm số đơn nháp đã quá 14 ngày. | Vì sao đơn còn treo, chưa ghi sổ được
Mới: Bill chuyển khoản cũ đã gắn đúng khoản tiền không còn bị báo chưa thấy tiền sau 45 ngày. | Vì sao đơn còn treo, chưa ghi sổ được
Việc Kế toán: Không phải kéo tay bill quầy "Đã đủ điều kiện" nữa. Bill bán năm 2026 còn nháp khi sang 2027 vẫn để Kế toán xem thuế suất rồi xử. | Đơn hôm trước máy tự ghi sổ

## v1238
- Không đổi thao tác: dấu huyền, dấu sắc của phông chữ trên trang khách vẽ dốc hơn cho dễ đọc.

## v1237
- Nhắc sinh nhật sắp tới qua Zalo
Mới: Nhắc sinh nhật trước 14, 7, 3 ngày và đúng ngày, tự dừng khi khách đã đặt bánh. Đang tắt, có nút Mô phỏng để xem trước. | Nhắc sinh nhật sắp tới qua Zalo
Mới: Trang Thành viên có trợ lý nhắc tiệc: khách thấy những ngày đã đặt bánh, bấm Nhắc hoặc tự thêm ngày. | Nhắc sinh nhật sắp tới qua Zalo
Việc Marketing: Bấm Mô phỏng ở thẻ Nhắc sinh nhật sắp tới, vài ngày sau xem danh sách sẽ nhắc. | Nhắc sinh nhật sắp tới qua Zalo
Việc Marketing: Muốn thay hình bellboy trên trang Thành viên thì đổi ở trình biên tập web, mục Ảnh trên trang. | Nhắc sinh nhật sắp tới qua Zalo

## v1236
- Quà trên mã QR sau khi khách trả tiền (Le Petit Cadeau)
- Khách dùng quà trong ví tại quầy và trên đơn đặt
Mới: Chương trình khuyến mãi có mục Quà trên mã QR: hoá đơn quầy, trang đơn và biên nhận web tự có mã nhận quà khi đơn đủ tiền, hệ thống tự giữ ngân sách và không phát trùng. | Quà trên mã QR sau khi khách trả tiền (Le Petit Cadeau)
Mới: Khách bấm Dùng cho đơn kế tiếp trong Ví quà thì món quà tự có trên hoá đơn quầy hoặc đơn đặt, thu ngân không gõ mã. | Khách dùng quà trong ví tại quầy và trên đơn đặt
Việc Marketing: Muốn chạy thì chọn Mô phỏng trước để xem sẽ tốn bao nhiêu, giám đốc duyệt rồi mới bật Tự chạy. Mặc định đang Tắt. | Quà trên mã QR sau khi khách trả tiền (Le Petit Cadeau)

## v1235
- Máy tự chuyển nguyên liệu về kho quầy mỗi đêm
Mới: Lượt ghi đêm tự chuyển nguyên liệu món nước quầy District 1 đã dùng về kho quầy, rồi trừ kho cho hoá đơn đang chờ. Hàng Kho tổng đi nguyên hộp, nguyên chai. | Máy tự chuyển nguyên liệu về kho quầy mỗi đêm
Sửa: Bếp lấy hàng rồi Kho tổng, Lab mới kiểm kê thì phiếu máy chuyển cho bếp ghi trước lần đếm, kho xuất không bị trừ lần hai. | Máy tự ghi sản xuất bánh mỗi đêm
Việc Kho: Giao hàng cho quầy trong ngày thì lập phiếu điều chuyển ngay trong ngày. Phiếu có dấu "Máy tự ghi mỗi đêm" là hàng quầy đã nhận và dùng, không giao thêm, không lập phiếu lần nữa. | Máy tự chuyển nguyên liệu về kho quầy mỗi đêm
Việc Bếp: Lab làm xong túi sốt, trái cây thì hoàn tất lệnh trong ngày để máy có hàng chuyển cho quầy. | Máy tự chuyển nguyên liệu về kho quầy mỗi đêm

## v1234
- Đề xuất lịch: hệ thống soạn nháp cả tuần
- Đăng ký ca
- Số người mỗi ca của từng bộ phận
- Xếp lịch làm việc theo tuần
Mới: Xếp lịch có nút Đề xuất lịch: hệ thống soạn nháp cả tuần, chia đều ca sáng tối, tránh ngày nhân viên báo bận, kể ca còn thiếu và vì sao. | Đề xuất lịch: hệ thống soạn nháp cả tuần
Mới: Nhân viên báo ngày không làm được ở Đăng ký ca, trễ nhất hết Thứ Sáu tuần trước. | Đăng ký ca
Sửa: Bỏ phần lịch tuần trước tự lặp và tự gửi. Lịch chỉ tới nhân viên khi người phụ trách bấm Gửi lịch cả tuần. | Đề xuất lịch: hệ thống soạn nháp cả tuần
Việc Sales / Quầy: Trước tối Thứ Sáu, mở Đăng ký ca báo ngày bận tuần sau, rảnh cả tuần cũng bấm báo một lần. | Đăng ký ca

## v1233
- Không đổi thao tác: tin báo khách đã chuyển khoản cho quầy và Sales không còn phải chờ hai việc nền nặng chạy đầu mỗi giờ.

## v1232
- Tin việc Marketing báo qua app, không vào nhóm Zalo
Sửa: Tin bài đăng, bánh chờ ảnh, ưu đãi Zalo báo thẳng điện thoại từng người Marketing, không đổ vào nhóm Zalo Sales & Marketing nữa. | Tin việc Marketing báo qua app, không vào nhóm Zalo
Việc Marketing: Bật thông báo của app trên điện thoại. Lỡ tin thì bấm chuông ở trang chủ để xem lại. | Tin việc Marketing báo qua app, không vào nhóm Zalo

## v1231
- Xem lại tin Zalo trong Chuông thông báo
Sửa: Bộ phận Quản lý cửa hàng (thay cho Vận hành) thấy đủ tin Bán hàng, cửa hàng và Kho trong Chuông thông báo và Zalo riêng. | Xem lại tin Zalo trong Chuông thông báo

## v1230
- Sao kê chưa có chứng từ: máy làm giúp lô chi, hồ sơ APP, thẻ Visa, hoá đơn
Mới: Một nút Duyệt ở Sao kê chưa có chứng từ làm thêm được lô chi MB, hồ sơ APP, thẻ Visa, và lập phiếu thu nháp khi khách ghi số hoá đơn. | Sao kê chưa có chứng từ: máy làm giúp lô chi, hồ sơ APP, thẻ Visa, hoá đơn
Sửa: Tin 08:00 không còn bắt làm khoản chưa tới lúc: quảng cáo Meta trong tháng và tiền khách đặt trước trong 14 ngày. | Sao kê chưa có chứng từ: máy làm giúp lô chi, hồ sơ APP, thẻ Visa, hoá đơn
Việc Kế toán / Thu mua: Mở Sao kê chưa có chứng từ, bấm nút Duyệt khoản máy soạn sẵn, xem lại danh sách rồi duyệt một lần. Khoản chưa làm được có ghi lý do trên từng dòng. | Sao kê chưa có chứng từ: máy làm giúp lô chi, hồ sơ APP, thẻ Visa, hoá đơn

## v1229
- Sức khoẻ hệ thống trên Hôm nay của giám đốc
Sửa: Sức khoẻ hệ thống chỉ đưa lên việc cần người làm. Lỗi của bản cũ chưa lặp lại và lỗi kỹ thuật gom một dòng riêng, bấm mới mở. | Sức khoẻ hệ thống trên Hôm nay của giám đốc
Sửa: Bánh tươi tồn quá 7 ngày nêu rõ tên bánh, số cái ở từng kho. | Sức khoẻ hệ thống trên Hôm nay của giám đốc
Sửa: Tin Đơn web mới không còn rơi mất dòng địa chỉ khi khách ghi "12 Đ. ...". | Sức khoẻ hệ thống trên Hôm nay của giám đốc

## v1228
- In cờ cắm bánh, xếp sẵn trang A4
Sửa: Lá cờ in ra là một dải cong liền, một màu, hai đầu khoét đuôi én, không vẽ bóng hay nếp gấp sẵn. Hình trên màn giống hệt tờ in. | In cờ cắm bánh, xếp sẵn trang A4
Mới: Cờ tự ra 19 cm cho bánh 16, 18, 20 cm và 12 cm cho bánh 12 cm. Muốn khác thì chọn từ 10 tới 22 cm. | In cờ cắm bánh, xếp sẵn trang A4
Việc Sales / Quầy: Cắt theo mép cờ rồi bẻ hai đầu ra sau. Cỡ đã chọn là bề ngang trên giấy, trước khi bẻ. | In cờ cắm bánh, xếp sẵn trang A4

## v1227
- Bánh có sẵn hôm nay: tra nhanh ở Đơn hàng Madeleine và Madeleine
Mới: Khách hỏi hôm nay còn bánh gì, khung Gợi ý trong Madeleine hiện ngay nút Gửi bánh có sẵn, đã chọn sẵn theo Kiểm bánh. | Bánh có sẵn hôm nay: tra nhanh ở Đơn hàng Madeleine và Madeleine
Mới: Màn Đơn hàng có nút Bánh có sẵn hôm nay: còn mấy cái, giữ chỗ, mai nhận mấy cái. | Bánh có sẵn hôm nay: tra nhanh ở Đơn hàng Madeleine và Madeleine
Việc Sales / Quầy: Khách nhắn hỏi bánh có sẵn thì bấm Gửi bánh có sẵn trong khung Gợi ý, bỏ bớt bánh không hợp rồi Gửi. Khách gọi điện thì bấm Bánh có sẵn hôm nay ở màn Đơn hàng. | Bánh có sẵn hôm nay: tra nhanh ở Đơn hàng Madeleine và Madeleine

## v1222
- Tin Zalo của giám đốc: đọc, soạn sẵn, trả lời
- Tin Zalo của giám đốc: máy tự trả lời nhân viên
- Tin Zalo của giám đốc: tin soạn sẵn
Mới: Nhân viên nhắn Zalo giám đốc hỏi cách dùng app thì máy tự trả lời. Tiền, lương, nhân sự, xin duyệt vẫn chờ giám đốc. | Tin Zalo của giám đốc: máy tự trả lời nhân viên
Mới: Tin báo app có bản mới, tin bàn tính năng mới tự gửi từ Zalo của giám đốc tới các chat nhân viên đã chọn. | Tin Zalo của giám đốc: máy tự trả lời nhân viên
Sửa: Câu máy soạn trả lời trên Zalo giám đốc xưng đúng vai, không soạn trả lời tin do bot gửi trong nhóm. | Tin Zalo của giám đốc: đọc, soạn sẵn, trả lời

## v1221
- Không đổi thao tác: hoá đơn mua ghi đơn vị kiểu chữ khác bộ gõ (dấu tách rời) vẫn nhận ra đơn vị đã khai ở mặt hàng, không báo thiếu quy đổi nhầm.

## v1220
- Xem đơn nào chưa in cờ
- In cờ cắm bánh, xếp sẵn trang A4
- Tạo cờ nhanh không theo đơn, đổi màu cờ
- Đơn hàng Madeleine: đơn có thể quên giao
Mới: Màn Đơn hàng có hai nút lọc Chưa in cờ và Đã in cờ, mỗi đơn có nhãn cờ. In xong hệ thống tự ghi; lời chúc đổi sau khi in thì báo in lại. | Xem đơn nào chưa in cờ
Mới: Mỗi lá cờ ghi rõ bề ngang bao nhiêu cm và chọn được cỡ riêng từ 10 tới 20 cm. | In cờ cắm bánh, xếp sẵn trang A4
Mới: Tạo cờ nhanh chọn bánh, màu, cỡ, số cờ bằng nút, thấy lá cờ ngay khi gõ. | Tạo cờ nhanh không theo đơn, đổi màu cờ
Sửa: Nút In cờ chỉ lấy đơn chưa in, in được trên 60 đơn một lần. Lời chúc dài không còn sát hai mép lá cờ, nét chữ dày hơn cho dễ đọc. | In cờ cắm bánh, xếp sẵn trang A4
Sửa: Dòng báo đơn có thể quên giao gọn còn một dòng, số đơn nằm trong vòng đỏ, bấm Xem để ra đúng các đơn đó. | Đơn hàng Madeleine: đơn có thể quên giao
Việc Sales / Quầy: Trước khi đóng bánh, bấm Chưa in cờ ở màn Đơn hàng để thấy đơn còn thiếu. Cờ làm tay thì mở đơn, bấm Đánh dấu đã có cờ. | Xem đơn nào chưa in cờ

## v1219
- Madeleine: nhắn lại khách hỏi dở
Mới: Khách hỏi rồi im thì Madeleine soạn sẵn câu nhắn lại, Sales xem rồi bấm Gửi. Hệ thống không tự gửi. | Madeleine: nhắn lại khách hỏi dở
Việc Sales / Quầy: Quản lý Sales vào Madeleine, bánh răng, mục Nhắn lại khách hỏi dở để bật. Sales lọc chip Nên nhắn lại mỗi ngày, xem câu soạn rồi bấm Gửi. | Madeleine: nhắn lại khách hỏi dở

## v1218
- Hai phân hệ Đơn hàng và Sales, Thu ngân POS
Sửa: Ô Bán hàng trên trang chủ tách thành hai ô: Đơn hàng và Sales, Thu ngân POS. Màn bên trong, link và quyền không đổi. | Hai phân hệ Đơn hàng và Sales, Thu ngân POS
Việc Sales / Quầy: Quầy tính tiền, nộp tiền cuối ca ở ô Thu ngân POS. Sales nhận đơn, chat, bánh sỉ ở ô Đơn hàng và Sales. | Hai phân hệ Đơn hàng và Sales, Thu ngân POS

## v1217
- Xem và trả lời đánh giá Google
- Khách chê trên Google: mời nhắn Zalo rồi xử lý
Mới: Ảnh khách chụp hiện ngay trong danh sách đánh giá Google. | Xem và trả lời đánh giá Google
Mới: Câu soạn sẵn cho khách chấm 1 tới 3 sao mời khách nhắn Zalo The Vagabond để được hỗ trợ trực tiếp. | Khách chê trên Google: mời nhắn Zalo rồi xử lý
Việc Marketing: Đánh giá 1 tới 3 sao đang có câu soạn sẵn cũ thì mở ra, bấm Soạn lại để có lời mời nhắn Zalo rồi gửi. | Khách chê trên Google: mời nhắn Zalo rồi xử lý
Việc Sales / Quầy: Khách từ Google nhắn Zalo tới thì hỏi mã đơn hoặc bill, xử lý khiếu nại rồi nhờ quản lý cấp mã đền bù. Không xin khách sửa hay gỡ đánh giá. | Khách chê trên Google: mời nhắn Zalo rồi xử lý

## v1216
- Đơn hàng Madeleine: đọc nhanh bánh, lời chúc trên thẻ đơn
Sửa: Thẻ đơn không lặp tên bánh nữa. Mỗi bánh một hàng, cỡ và số lượng (2 cái) là ô nhỏ cạnh tên; đồ kèm mỗi món một dòng; Lời chúc, Thiệp, Bánh tặng, Dị ứng, Hoá đơn mỗi thứ một nhãn màu riêng. | Đơn hàng Madeleine: đọc nhanh bánh, lời chúc trên thẻ đơn
Việc Sales / Quầy: Đọc lời chúc ngay dưới đúng chiếc bánh. Thấy nhãn đỏ Ghi chú cỡ hoặc nhãn Cho bánh là ghi chú không khớp bánh trên đơn, hỏi lại khách trước khi làm. | Đơn hàng Madeleine: đọc nhanh bánh, lời chúc trên thẻ đơn

## v1215
- Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán
- Phiếu trả trước: máy tự ghi sổ và gửi thư báo nhà cung cấp
- Phiếu trả trước: ngày ghi sổ, tài khoản chi, việc chờ xác nhận
Sửa: Tệp đính vào phiếu chi mang đúng tên loại giấy, phiếu xuất kho không còn bị gọi là uỷ nhiệm chi. Tên cũ bị sai máy tự đặt lại. | Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán
Sửa: Phiếu trả trước ghi sổ theo ngày tiền ra trên sao kê, không theo ngày lập phiếu. | Phiếu trả trước: ngày ghi sổ, tài khoản chi, việc chờ xác nhận
Việc Kế toán: Giám đốc duyệt xong mà chưa ghi sổ thì phiếu nằm ở Việc cần làm, mở ra đính uỷ nhiệm chi hoặc bấm Xác nhận đã chuyển tiền. | Phiếu trả trước: ngày ghi sổ, tài khoản chi, việc chờ xác nhận

## v1214
- Hôm nay: khách đã muốn mua mà chưa xong
- Sức khoẻ hệ thống trên Hôm nay của giám đốc
- Hôm nay của giám đốc: việc chờ anh, bộ phận, chi phí AI
Sửa: Số Khách muốn mua chưa chốt chỉ còn khách nhắn lại được: hệ thống tự bỏ khách đã trả tiền, đã có đơn, quá giờ kênh chat cho nhắn. Dòng này chuyển từ Marketing sang Sales. | Hôm nay: khách đã muốn mua mà chưa xong
Sửa: Sức khoẻ hệ thống nêu tên từng loại tin chưa có nhóm Zalo, thôi giữ mục không ai phải làm gì. | Sức khoẻ hệ thống trên Hôm nay của giám đốc
Sửa: Máy tính Windows dùng trình duyệt Edge nhận được thông báo của app; bản tin cập nhật app vào lại nhóm Zalo. | Sức khoẻ hệ thống trên Hôm nay của giám đốc
Việc Sales / Quầy: Mỗi ngày mở Hôm nay, chip Cần xử lý, bấm Mở chat nhắn từng khách, rồi bấm Đã xử lý hoặc Bỏ qua. | Hôm nay: khách đã muốn mua mà chưa xong

## v1213
- Thư của giám đốc: tóm tắt mỗi sáng, tìm thư
Mới: Giám đốc nối hộp thư theo tên miền của tiệm ngay ở màn Hôm nay của giám đốc: mỗi sáng hệ thống đọc thư mới, cả Spam, tóm tắt thư cần xử lý; có ô tìm trong cả hộp thư. | Thư của giám đốc: tóm tắt mỗi sáng, tìm thư
Mới: Chỉ chủ hộp thư thấy phần này. Hệ thống chỉ đọc, không gửi, không xoá, không lưu thư. | Thư của giám đốc: tóm tắt mỗi sáng, tìm thư

## v1212
- Nối tin Facebook, Instagram của Sonneto vào Madeleine
- Madeleine: trả lời khách Sonneto
Mới: Tin khách nhắn Facebook, Instagram của Sonneto vào chung Madeleine, có nhãn Sonneto, trả lời ngay trong app. | Madeleine: trả lời khách Sonneto
Việc Sales / Quầy: Mở Madeleine thấy dòng khách có nhãn Sonneto thì tự trả lời tay, trợ lý không soạn câu cho khách này. | Madeleine: trả lời khách Sonneto

## v1211
- Việc trên hệ thống trước khi Ra ca
Mới: Nút Ra ca ghi rõ việc đang giữ, ví dụ "Còn: Chốt két". Phiếu nhập kho chỉ nhắc, không giữ Ra ca. | Việc trên hệ thống trước khi Ra ca
Mới: Có phiếu nhập mà hàng chưa tới thì chọn Hàng chưa về: không trừ điểm, Thu mua được báo. Điểm 0 oan của việc này được gỡ. | Việc trên hệ thống trước khi Ra ca

## v1210
- Quà tặng kèm đơn trên hoá đơn và sổ kho
Sửa: Đơn Pancake được tặng khăn: vận đơn có đủ số khăn, hoá đơn không trừ kho hai lần khi Sales đã tự thêm khăn vào đơn. | Quà tặng kèm đơn trên hoá đơn và sổ kho#

## v1209
- Link trang đặt bánh không còn chữ banh#
Sửa: Địa chỉ web đặt bánh bỏ hẳn /banh và /banh#. Link cũ, mã QR bàn cũ vẫn mở đúng chỗ và tự thành link gọn. | Link trang đặt bánh không còn chữ banh#
Việc Marketing: Phần giới thiệu trên Facebook, Instagram, Zalo OA, Google còn ghi /banh thì sửa thành thevagabondpatisserie.com. | Link trang đặt bánh không còn chữ banh#
Việc Sales / Quầy: Gửi khách link thevagabondpatisserie.com, không thêm /banh. Khách mua tại quầy gửi link có đuôi /in-store. | Link trang đặt bánh không còn chữ banh#

## v1208
- In cờ cắm bánh, xếp sẵn trang A4
- Tạo cờ nhanh không theo đơn, đổi màu cờ
Mới: Nút In cờ ở màn Đơn hàng: hệ thống đọc lời chúc, vẽ cờ đúng màu theo bánh và xếp sẵn trang A4, chỉ việc in rồi cắt, không cần Figma. | In cờ cắm bánh, xếp sẵn trang A4
Mới: Nút Tạo cờ nhanh: gõ hoặc dán lời chúc, mỗi dòng một cờ, không cần mở đơn. | Tạo cờ nhanh không theo đơn, đổi màu cờ
Việc Sales / Quầy: Mở Đơn hàng, lọc ngày cần làm, bấm In cờ, nhìn lại chữ và màu rồi in giấy A4 tỉ lệ 100%. Bánh chưa có màu riêng thì chọn màu một lần, hệ thống nhớ cho lần sau. | In cờ cắm bánh, xếp sẵn trang A4

## v1207
- Hạn duyệt đơn 24 giờ và nhắc duyệt
- Ghim app ra màn hình chính bị báo điện thoại mới
Mới: Đơn nhân sự nào cũng có hạn duyệt 24 giờ. Người phụ trách bộ phận được báo ngay, nhắc lại tới khi duyệt hoặc từ chối, duyệt được ngay trên hộp nhắc khi vào app. | Hạn duyệt đơn 24 giờ và nhắc duyệt
Sửa: Màn duyệt đơn mở ra thấy mọi đơn còn chờ, trước đây đơn tuần trước bị khuất. Việc cần làm ghi tên loại đơn bằng tiếng Việt. | Hạn duyệt đơn 24 giờ và nhắc duyệt
Sửa: Ghim app ra màn hình chính iPhone không còn bị báo điện thoại mới (iOS 17.2 trở lên, mở Chấm công một lần trước khi ghim). | Ghim app ra màn hình chính bị báo điện thoại mới
Việc các bộ phận: Người phụ trách bộ phận bật thông báo trên điện thoại, xử lý hết đơn đang chờ. | Hạn duyệt đơn 24 giờ và nhắc duyệt

## v1206
- Đếm bánh cuối ngày ở quầy và tủ Sales
- Bánh nhận tự vào đợt nhập ở Kiểm bánh của quầy
- Đơn hàng Madeleine: giao nhiều đơn cùng lúc
Mới: Kiểm bánh có nút Đếm bánh cho Sales và từng quầy: gõ số đếm xong hệ thống mới báo khớp hay lệch, chỉ sẵn đơn, bill nên xem. | Đếm bánh cuối ngày ở quầy và tủ Sales
Mới: In phiếu đếm A4 rồi chụp lại, hệ thống đọc và điền sẵn số để người đếm xem lại. | Đếm bánh cuối ngày ở quầy và tủ Sales
Mới: Bánh ghi ở màn Nhận bánh tự vào đợt nhập bên Kiểm bánh của quầy, không gõ hai lần. | Bánh nhận tự vào đợt nhập ở Kiểm bánh của quầy
Mới: Đơn hàng, nút Giao nhiều đơn có In danh sách món: cộng món của cả ngày hoặc các đơn đã chọn. | Đơn hàng Madeleine: giao nhiều đơn cùng lúc
Việc Sales / Quầy: Cuối ngày bấm Đếm bánh trước khi bấm Chốt ngày; món lệch thì chọn lý do. | Đếm bánh cuối ngày ở quầy và tủ Sales

## v1205
- Gửi nhà in và ghi báo giá in
- Đặt in: duyệt giá, in lại
- Giao brief thiết kế cho Designer
- Góp ý và duyệt bản thiết kế
Mới: Bao bì, In ấn duyệt mẫu xong thì ghi báo giá nhà in, Thu mua duyệt giá, đặt in ngay trên brief; file in, báo giá, giá lần trước nằm chung một chỗ. | Đặt in: duyệt giá, in lại
Mới: Nút Gửi nhà in tạo link để dán vào Zalo; nhà in xem file, chất liệu, quy cách và điền giá ngay trên link, giá vào thẳng brief. | Gửi nhà in và ghi báo giá in
Mới: In lại mẫu cũ một lần bấm, file đã duyệt có sẵn. | Đặt in: duyệt giá, in lại
Mới: Bao bì, In ấn có ô In cho ai và nút Đã có file in để khỏi qua bước thiết kế. | Giao brief thiết kế cho Designer
Việc Marketing: Mẫu in duyệt xong thì designer bấm Gửi nhà in, dán link vào Zalo cho nhà in; chờ Thu mua duyệt giá rồi mới đặt in. | Gửi nhà in và ghi báo giá in
Việc Kế toán / Thu mua: Thu mua duyệt giá in ở Brief thiết kế khi có tin; cần đơn mua thì bấm Soạn đơn mua. | Đặt in: duyệt giá, in lại

## v1204
- Madeleine: tiếng chuông khi khách nhắn
Mới: Khách nhắn tới thì máy đang mở app kêu tiếng chuông, chọn được ba kiểu hoặc tắt trên từng máy. | Madeleine: tiếng chuông khi khách nhắn

## v1203
- Bán tại quầy: điện thoại báo khi khách chuyển khoản
- Khách chuyển khoản ngay tại bàn, bill tự chốt
- Thu chuyển khoản bằng mã QR và dò tiền về
Mới: Khách chuyển khoản cho bill quầy thì điện thoại người đứng quầy trong ca nhận thông báo: mã bill, số tiền, đã đủ hay còn thiếu. | Bán tại quầy: điện thoại báo khi khách chuyển khoản
Mới: Khách ghi hai mã bill trong một lần chuyển thì hệ thống không tự chốt bill nào, thu ngân đối chiếu tổng các bill rồi chốt. | Khách chuyển khoản ngay tại bàn, bill tự chốt
Mới: Khách ghi hai mã bill trong một lần chuyển thì màn QR không báo ĐÃ NHẬN ĐỦ mà nhắc đối soát tay; danh sách hoá đơn, Đối soát chuyển khoản và Chốt ca ghi rõ CK ghi hai mã. | Thu chuyển khoản bằng mã QR và dò tiền về
Việc Sales / Quầy: Quản lý điểm khai đủ tên ở Cài đặt, Điểm bán, mục Nhân viên đứng điểm này; mỗi người bật Thông báo trên điện thoại một lần. | Bán tại quầy: điện thoại báo khi khách chuyển khoản

## v1202
- Hàng chưa có hoá đơn, hai nhãn hiệu trùng tên, quy cách bao bì
Mới: Hàng chưa có hoá đơn thì ghi nhãn hiệu, xuất xứ, quy cách ngay lúc đặt. Đơn sau chọn lại được, có hoá đơn thì hệ thống tự nhớ theo tên trên hoá đơn. | Hàng chưa có hoá đơn, hai nhãn hiệu trùng tên, quy cách bao bì
Mới: Hai nhãn hiệu trùng một tên trên hoá đơn thì mỗi nhãn hiệu là một dòng để chọn, đơn mua ghi thành hai dòng. | Hàng chưa có hoá đơn, hai nhãn hiệu trùng tên, quy cách bao bì
Mới: Quy cách bao bì sửa ngay ở nút Sửa giá, quy cách, lưu vào mã hàng. | Hàng chưa có hoá đơn, hai nhãn hiệu trùng tên, quy cách bao bì

## v1199
- Phiếu trả trước: máy tự ghi sổ và gửi thư báo nhà cung cấp
Mới: Giám đốc duyệt phiếu trả trước đã có uỷ nhiệm chi và sao kê đúng số tiền thì máy tự ghi sổ. | Phiếu trả trước: máy tự ghi sổ và gửi thư báo nhà cung cấp
Mới: Phiếu trả trước ghi sổ xong, máy gửi thư báo kèm uỷ nhiệm chi cho nhà cung cấp, bản sao cho kế toán. | Phiếu trả trước: máy tự ghi sổ và gửi thư báo nhà cung cấp
Việc Kế toán: Chuyển khoản trả trước ghi mã phiếu vào nội dung và đính uỷ nhiệm chi ngay để máy tự ghi sổ. | Phiếu trả trước: máy tự ghi sổ và gửi thư báo nhà cung cấp
Việc Thu mua: Bổ sung email cho nhà cung cấp hay trả trước để thư báo tự đi. | Phiếu trả trước: máy tự ghi sổ và gửi thư báo nhà cung cấp

## v1198
- Việc trên hệ thống trước khi Ra ca
Mới: Quên bấm Ra ca thì phiếu lập sau giờ hết ca không còn trừ điểm. Điểm 0 oan từ 28/12 được gỡ. | Việc trên hệ thống trước khi Ra ca
- Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Mới: Phiếu Đếm hôm nay ghi hàng thiếu vào Nợ 1381, hàng thừa vào Có 3381. Trước đây cả hai vào 3381. | Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Việc Kế toán / Thu mua: Theo dõi hàng thiếu của Đếm hôm nay ở 1381. Phiếu đã ghi trước bản này giữ nguyên ở 3381. | Bếp đếm 10 món mỗi sáng: Đếm hôm nay

## v1197
- Xem, gửi thử và tạo mẫu tin Zalo
Mới: Mẫu tin Zalo gắn được hình đầu tin thay logo, dùng cho tin ưu đãi dịp lễ, Tết mà Zalo đòi có hình. | Xem, gửi thử và tạo mẫu tin Zalo
Việc Sales / Quầy: Soạn mẫu có nút mở trang riêng của khách thì dán link ảnh demo, tin khuyến mãi thì dán link chương trình vào Ghi chú cho Zalo, thiếu link hệ thống chưa cho gửi. | Xem, gửi thử và tạo mẫu tin Zalo

## v1195
- Tin Zalo của giám đốc: đọc, soạn sẵn, trả lời
Mới: Giám đốc nối Zalo của mình qua Pancake, hệ thống đọc tin mỗi phút, soạn sẵn câu trả lời ở màn Hôm nay của giám đốc. Bấm Gửi thì tin mới đi. | Tin Zalo của giám đốc: đọc, soạn sẵn, trả lời
Mới: Chỉ chủ số Zalo thấy phần này, không vào Madeleine. Cuộc riêng tư thì bấm Không đọc cuộc này nữa. | Tin Zalo của giám đốc: đọc, soạn sẵn, trả lời

## v1194
- Trang Bánh sỉ: ngày nhận, phường giao, gửi đơn
Mới: Quán đặt sỉ chọn ngày nhận trên hàng ngày như màn Đặt bánh trước, chọn phường ở ô riêng như lúc thanh toán bánh lẻ; địa chỉ đã lưu giữ nguyên. | Trang Bánh sỉ: ngày nhận, phường giao, gửi đơn
Sửa: Trang Bánh sỉ, Bảng giá sỉ dùng cùng phông chữ, nút, ô nhập, chân trang với trang đặt bánh; chỗ nhận mã bỏ logo Zalo. Giá, công nợ, lịch giao không đổi. | Trang Bánh sỉ: ngày nhận, phường giao, gửi đơn

## v1193
- Giám đốc duyệt đơn hàng tặng
Mới: Màn duyệt đơn tặng có nút Duyệt ngay trên từng đơn, kèm lời đề xuất của hệ thống, chạm một lần là mở. | Giám đốc duyệt đơn hàng tặng

## v1192
- Xuất huỷ hàng hỏng, hết hạn
- Ghi sổ hoặc bỏ phiếu xuất đang chờ
Mới: Phiếu xuất huỷ lưu xong là trừ kho ngay, không còn chờ quản lý kho ghi sổ. | Xuất huỷ hàng hỏng, hết hạn
Mới: Bản tin tiền sáng thứ Hai của Ban giám đốc có thêm bảng hàng huỷ trong tuần: theo kho, lý do, món nhiều tiền nhất. | Xuất huỷ hàng hỏng, hết hạn
Việc Bếp / Kho: Kiểm lại kho và số lượng rồi mới bấm Lưu phiếu, trừ kho ngay. Lập nhầm thì báo quản lý kho huỷ phiếu. | Xuất huỷ hàng hỏng, hết hạn

## v1191
- Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán
Mới: Phiếu trả trước nhà cung cấp đính được uỷ nhiệm chi trước khi giám đốc duyệt, như các khoản thanh toán khác. | Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán
Mới: Phiếu trả trước chọn được tài khoản chi, tài khoản nhận và tạo nội dung chuyển khoản ngay trên phiếu. | Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán
Sửa: Phiếu trả trước và hồ sơ thanh toán dùng chung một màn, cùng thứ tự khối và nút. | Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán
Việc Kế toán / Thu mua: Chuyển khoản trả trước xong thì mở phiếu, bấm Đính kèm uỷ nhiệm chi ngay, không chờ giám đốc duyệt. | Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán

## v1190
- Xem đơn mua hàng, hàng về tới đâu
- Trả trước cho nhà cung cấp khi chưa có hoá đơn
Sửa: Đơn mua nhận ra hoá đơn đã nối qua phiếu nhập kho, không còn báo chưa có hoá đơn; hoá đơn chờ Kế toán ghi sổ được ghi riêng. | Xem đơn mua hàng, hàng về tới đâu
Sửa: Đơn mua đã đủ hoá đơn ghi sổ thì không lập trả trước được nữa, tránh trả hai lần; hoá đơn còn chờ ghi sổ thì chỉ nhắc. | Trả trước cho nhà cung cấp khi chưa có hoá đơn

## v1189
- Không đổi thao tác: ảnh tải lên trang Biên tập website được thu nhỏ ngay trên máy trước khi gửi nên lên nhanh hơn, cách chọn ảnh như cũ.

## v1188
- Đơn hàng Madeleine: điện thoại báo khi khách trả đủ tiền
Mới: Khách trả đủ tiền đơn đặt trước (mã VGB) thì điện thoại của Sales đang trong ca nhận thông báo, bấm vào mở đúng đơn. | Đơn hàng Madeleine: điện thoại báo khi khách trả đủ tiền
Việc Sales / Quầy: Bật Thông báo trên điện thoại ở Cài đặt để nhận tin đơn đã đủ tiền. | Đơn hàng Madeleine: điện thoại báo khi khách trả đủ tiền

## v1187
- Đơn hàng Madeleine: đơn mới đặt, để không sót đơn nào
- Đơn hàng Madeleine: đơn có thể quên giao
- Đơn hàng Madeleine: tìm đơn bằng mã khách đọc
- Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn
Mới: Nút Khách mới đặt ngay trên danh sách: đơn vừa đặt đứng đầu, đủ mọi ngày nhận, kể cả đơn giao ngày mai hay tuần sau. | Đơn hàng Madeleine: đơn mới đặt, để không sót đơn nào
Mới: Tab Phát sinh trong ngày: chỉ đơn khách đặt hôm nay và nhận hôm nay, kiểu đơn gấp, có số đơn còn phải làm. | Đơn hàng Madeleine: đơn mới đặt, để không sót đơn nào
Mới: Mỗi đơn ghi giờ khách đặt. Đơn chưa nhân viên bán hàng nào mở có nhãn Chưa xem màu xanh, mở ra thì nhãn tắt và đơn ghi tên người mở đầu tiên. | Đơn hàng Madeleine: đơn mới đặt, để không sót đơn nào
Mới: Dán nhiều mã một lúc vào ô tìm, cách nhau bằng dấu cách, là ra đủ các đơn. Mã nào không có thì màn nói rõ. | Đơn hàng Madeleine: tìm đơn bằng mã khách đọc
Sửa: Bỏ dòng báo đơn trễ giao từ ngày trước. Thay bằng dòng Có thể quên giao: chỉ báo đơn sắp hết khung giờ mà chưa ai nhận giao, phân công xong là mất. | Đơn hàng Madeleine: đơn có thể quên giao
Sửa: Cần chuẩn bị chỉ đếm bánh. Dĩa, nĩa, nến nằm riêng ở phần Đồ kèm theo đơn. | Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn
Việc Sales / Quầy: Mở Đơn hàng, bấm Khách mới đặt, mở từng đơn còn nhãn Chưa xem để không sót đơn nào. | Đơn hàng Madeleine: đơn mới đặt, để không sót đơn nào

## v1186
- Điền nhanh phiếu điều chuyển
- Xuất điều chuyển hàng sang kho khác
- Xin chuyển nguyên liệu từ kho tổng về bếp
Mới: Kho tổng lập phiếu chuyển cho bếp thì món bếp còn thiếu đã điền sẵn, số tròn chai, tròn bao. Kho sửa số rồi ghi sổ. | Điền nhanh phiếu điều chuyển
Sửa: Phiếu máy gửi hôm trước mới giao một phần thì sang ngày mới phần còn lại tính lại từ tồn thật của bếp, không cộng dồn số cũ. | Xin chuyển nguyên liệu từ kho tổng về bếp
Việc Bếp / Kho: Kho tổng mở Xuất điều chuyển, bấm +, chọn kho bếp nhận, sửa số món đã điền sẵn rồi ghi sổ. | Điền nhanh phiếu điều chuyển

## v1185
- Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Sửa: Đang đếm phiếu Đếm hôm nay thì ai cũng không thấy số tồn trên máy, kể cả người có quyền quản lý kho. Chốt xong mới thấy. | Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Mới: Phiếu Đếm hôm nay lệch so với máy thì điện thoại giám đốc báo món nào lệch bao nhiêu. | Bếp đếm 10 món mỗi sáng: Đếm hôm nay

## v1184
- Giám đốc duyệt đơn hàng tặng
- Bán hàng tặng: lập đơn và chọn lý do tặng
- Hộp, đế, túi trong công thức bánh trừ ở kho đang có hàng
- Mạng Wifi đổi, ghim điểm làm lệch
- Vì sao đơn còn treo, chưa ghi sổ được
- Tin báo kẹt ghi sổ cuối ngày và việc cần làm
- Tin Zalo máy tự gửi buổi tối và theo nhịp
Mới: Màn duyệt đơn tặng chia sẵn Đủ chứng cứ và Cần xem, chọn nhiều đơn duyệt một lần. | Giám đốc duyệt đơn hàng tặng
Mới: Đơn tặng luôn đủ giá bảng giá ngay lần lưu đầu, trả lại điểm và mã khách đã dùng. | Bán hàng tặng: lập đơn và chọn lý do tặng
Mới: Đơn chưa ghi sổ chỉ còn một tin mỗi tối, đơn tặng nhắc riêng người đang giữ việc. | Vì sao đơn còn treo, chưa ghi sổ được
Việc Bếp: Hoàn tất lệnh không xoá dòng đế, hộp, túi. Máy tự trừ ở kho đang có hàng. | Hộp, đế, túi trong công thức bánh trừ ở kho đang có hàng
Việc Sales / Quầy: Nhập đơn tay chọn Hàng tặng thì lưu xong máy mở đơn, chọn lý do rồi gửi quản lý duyệt. | Bán hàng tặng: lập đơn và chọn lý do tặng
Việc Kế toán: Mạng Wifi tiệm đổi thì tin tới trong vài phút. Mở Cài đặt chấm công, bấm Thêm mạng này. | Mạng Wifi đổi, ghim điểm làm lệch

## v1183
- Nhãn hiệu, xuất xứ, quy cách trên đơn mua
Mới: Đơn mua ghi riêng từng dòng Nhãn hiệu, Xuất xứ, Quy cách dưới tên món, thay tên dài trên hoá đơn nhà cung cấp. Bao bì ghi Quy cách, Chất liệu, In ấn. | Nhãn hiệu, xuất xứ, quy cách trên đơn mua
Mới: Số trên bản in đơn mua có dấu chấm hàng nghìn, cột SL in đúng số lẻ như 2,5 Kg. | Nhãn hiệu, xuất xứ, quy cách trên đơn mua
Việc Thu mua: Xuất xứ hệ thống không đoán. Bấm Sửa giá, nhãn hiệu ở Gom yêu cầu mua, ghi xuất xứ theo vỏ hộp một lần cho mỗi hàng. | Nhãn hiệu, xuất xứ, quy cách trên đơn mua
Việc Kho: Lúc nhận hàng so nhãn hiệu, quy cách dưới tên món với nhãn trên thùng. | Nhãn hiệu, xuất xứ, quy cách trên đơn mua

## v1182
- Hoá đơn mua đã bị nhà cung cấp thay thế hoặc huỷ
Mới: Nhà cung cấp xuất hoá đơn thay thế thì máy tự huỷ bản nháp của hoá đơn cũ, trên hoá đơn có nút mở hoá đơn mới. | Hoá đơn mua đã bị nhà cung cấp thay thế hoặc huỷ

## v1181
- Lô chi MB: chuyển làm nhiều đợt, tải nhầm bảng kết quả
- Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô
- Lô chi MB: MB trừ cả lô một dòng sao kê
- Lô chi MB: đính tệp zip UNC cả lô
Mới: Tiền đi từ tài khoản khác tài khoản khai trên hồ sơ (ví dụ thấu chi) thì hộp Ghi nhận nêu rõ, bấm đồng ý là hệ thống đổi theo sao kê rồi ghi sổ. | Lô chi MB: chuyển làm nhiều đợt, tải nhầm bảng kết quả
Mới: Lập lô chọn lẫn hồ sơ của hai tài khoản chi thì hệ thống tự tách mỗi tài khoản một lô. | Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô
Mới: Tải kết quả từ MB ngay ở danh sách Lô chi MB: chọn tệp zip UNC của lô nào cũng được, hệ thống tự xếp về đúng lô và đính vào từng hồ sơ. Không cần tải bảng kết quả nữa. | Lô chi MB: MB trừ cả lô một dòng sao kê
Mới: Lô đã ra tiền mà còn thiếu UNC thì hiện trong Việc cần làm của Kế toán, đủ thì tự mất. | Lô chi MB: MB trừ cả lô một dòng sao kê
Sửa: Lô chuyển nhiều đợt thì đợt nào đủ UNC ghi nhận được đợt đó, kể cả hai hồ sơ cùng số tiền. | Lô chi MB: chuyển làm nhiều đợt, tải nhầm bảng kết quả
Việc Kế toán / Thu mua: Chuyển xong trên MB, tải tệp zip UNC rồi bấm Tải kết quả từ MB ở danh sách Lô chi MB. | Lô chi MB: MB trừ cả lô một dòng sao kê

## v1180
- Hồ sơ thanh toán: chọn tài khoản chi, chi từ thấu chi
- Lô chi MB: chuyển làm nhiều đợt, tải nhầm bảng kết quả
Sửa: Tải kết quả từ MB mà có tệp của lô khác thì hệ thống cảnh báo đúng tệp nào nhầm, của lô nào; bảng đúng chọn cùng lúc vẫn được lưu. Tải bảng, zip UNC của đợt sau không làm mất của đợt trước. | Lô chi MB: chuyển làm nhiều đợt, tải nhầm bảng kết quả
Sửa: Lô chi đã chuyển làm hai đợt từ hai tài khoản thì đổi được tài khoản chi của từng hồ sơ ngay trong lô, hệ thống chỉ nhận đúng tài khoản có tiền ra trên sao kê. | Hồ sơ thanh toán: chọn tài khoản chi, chi từ thấu chi
Việc Kế toán / Thu mua: Hồ sơ trong lô đã chuyển từ thấu chi thì chọn tài khoản chi là thấu chi rồi mới ghi nhận. | Hồ sơ thanh toán: chọn tài khoản chi, chi từ thấu chi

## v1179
- Quà tặng máy tự thêm vào đơn đặt
Mới: Chương trình Tặng món và Mua X tặng Y ở màn Khuyến mãi có ô Tổng số món quà. Tặng đủ số món là máy tự ngừng, không cần ngày kết thúc. | Quà tặng máy tự thêm vào đơn đặt
Mới: Khăn hộp Tết tính theo hộp: mỗi hộp một khăn, 150 hộp đầu tiên. Đơn đã đặt trước được máy bù đủ khăn, tiền đơn không đổi. | Quà tặng máy tự thêm vào đơn đặt
Việc Sales / Quầy: Khách mua nhiều hộp Tết thì xem dòng khăn 0 đ trong đơn đã bằng số hộp chưa. Gần hết quà thì đơn cuối chỉ nhận phần còn lại. | Quà tặng máy tự thêm vào đơn đặt

## v1178
- Chụp phiếu giao hàng, máy điền sẵn số
Mới: Phiếu giao ghi đơn vị tiếng Anh như BAG, TIN, ROLL thì máy vẫn điền sẵn số cho món đặt theo Túi, Bao, Lon, Cuộn. | Chụp phiếu giao hàng, máy điền sẵn số

## v1176
- Tạo yêu cầu điều chuyển nội bộ (xin kho khác xuất hàng)
- Nhận hàng điều chuyển không được vì kho xuất chưa đủ hàng
- Xác nhận hàng chuyển về kho tôi
- Xuất điều chuyển hàng sang kho khác
- Tạo phiếu nhập kho khi nhà cung cấp giao hàng
- Xuất huỷ hàng hỏng, hết hạn
- Xuất trả hàng cho nhà cung cấp
Mới: Phiếu yêu cầu điều chuyển cho thấy từng món đã giao bao nhiêu, còn thiếu bao nhiêu, kho nào đang có. Bỏ nút Đã nhận hàng. | Tạo yêu cầu điều chuyển nội bộ (xin kho khác xuất hàng)
Mới: Phần còn thiếu thì xin từ kho đang có hàng bằng một nút, hoặc thu lại khi không cần nữa. | Nhận hàng điều chuyển không được vì kho xuất chưa đủ hàng
Mới: Bấm lưu hai lần hay mạng chập chờn thì vẫn chỉ ra một phiếu kho. | Xuất điều chuyển hàng sang kho khác
Mới: Hàng đã kiểm kê thì phiếu huỷ, phiếu nhập ghi sổ sau không trừ hay cộng lần nữa, máy hỏi trước khi ghi. | Tạo phiếu nhập kho khi nhà cung cấp giao hàng
Việc Kho: Phiếu xin giao một phần vẫn nằm trong Việc cần làm tới khi giao đủ. Hết hàng thì mở phiếu, bấm Không giao phần còn thiếu và ghi lý do. | Xuất điều chuyển hàng sang kho khác
Việc Bếp: Xin hàng theo cái, gram. Hàng tới không phải bấm Đã nhận hàng trên phiếu xin nữa. | Tạo yêu cầu điều chuyển nội bộ (xin kho khác xuất hàng)
Việc Sales / Quầy: Kho D1, Kho NVHTN đếm ở Hàng chuyển về kho tôi như cũ. Khai thiếu thì phần thiếu tự chờ giao tiếp. | Xác nhận hàng chuyển về kho tôi

## v1175
- Xác nhận hàng chuyển về kho tôi
- Xuất huỷ hàng hỏng, hết hạn
Mới: Kho giao nhiều hơn số xin thì màn đếm hiện một dòng với tổng số giao. Bấm nhận đủ là Đã nhận đủ, máy không còn lập phiếu trả nhầm. | Xác nhận hàng chuyển về kho tôi
Mới: Phiếu ghi theo ký mà kho tính gram thì phần nhận thiếu được trả đúng số gram, tin báo có ghi đơn vị. | Xác nhận hàng chuyển về kho tôi
Việc Sales / Quầy: Kho D1 và Kho NVHTN đếm theo món rồi bấm Xác nhận đã nhận như cũ. Một món chỉ còn một dòng để đếm. | Xác nhận hàng chuyển về kho tôi
Mới: Màn Xuất huỷ hiện đủ mọi phiếu đang chờ ghi sổ, kể cả phiếu lập từ lâu, không còn lẫn phiếu máy trừ kho cho hoá đơn bán. | Xuất huỷ hàng hỏng, hết hạn

## v1174
- Máy tự ghi sản xuất bánh mỗi đêm
Mới: Lượt ghi đêm tự chuyển nguyên liệu bếp còn thiếu từ Kho tổng, Lab hoặc bếp kia trước khi ghi. Hàng Kho tổng đi nguyên chai, nguyên bao. | Máy tự ghi sản xuất bánh mỗi đêm
Mới: Bếp đếm kho giữa ngày rồi đêm máy ghi sản xuất thì số đếm giữ nguyên, nguyên liệu không bị trừ thêm lần nữa. | Máy tự ghi sản xuất bánh mỗi đêm
Việc Kho: Thấy phiếu điều chuyển có dấu "Máy tự ghi mỗi đêm" mà hàng chưa rời kho thì soạn đưa bếp đúng phiếu đó, không lập phiếu mới. | Máy tự ghi sản xuất bánh mỗi đêm

## v1173
- Không đổi thao tác: chỉ sửa giao diện web đặt bánh của khách. Hộp Chọn cỡ bánh, nút, ô nhập và dấu đóng về một kiểu bo tròn; bỏ câu khuyên "ăn thay bữa"; khung giờ chỉ sáng khi khách đã chọn.

## v1172
- Tự trả lời đánh giá Google mới
Mới: Đánh giá Google có mục Tự trả lời đánh giá mới: chọn 4, 5 sao hoặc Mọi số sao thì AI trả lời thẳng trên Google, không cần người bấm. Mặc định đang tắt. | Tự trả lời đánh giá Google mới
Việc Sales / Quầy: Khi đã bật tự trả lời 4, 5 sao thì chỉ còn đọc và gửi câu trả lời cho đánh giá 1 tới 3 sao. | Tự trả lời đánh giá Google mới
Mới: Màn Chấm công có thẻ Khách gửi lời khen dưới Pháp ngữ hôm nay, mỗi ngày một câu khách khen trên Google. | Khách gửi lời khen trên màn Chấm công
Việc Marketing: Đánh giá Google 1 tới 3 sao chưa trả lời nằm ở Việc cần làm. Bấm vào mở đúng đánh giá, đọc, sửa câu soạn sẵn rồi gửi. | Xem và trả lời đánh giá Google

## v1171
- Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Mới: Khi hệ thống hỏi khách trước lúc giao, số không nhận được Zalo thì nhận tin qua WhatsApp. Quản lý Sales bật tin thì mới chạy. | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Việc Sales / Quầy: Đơn có chip "Khách đồng ý giao" trên danh sách món thì nhân viên giao hàng khỏi gọi trước. | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi

## v1170
- Lô chi MB: chuyển làm nhiều đợt, tải nhầm bảng kết quả
Mới: Lô chi chuyển trên MB làm nhiều đợt mà cộng đúng tổng thì hệ thống tự xếp hồ sơ vào đúng đợt, không còn báo Cần xem cho cả lô. | Lô chi MB: chuyển làm nhiều đợt, tải nhầm bảng kết quả
Sửa: Tải nhầm bảng kết quả MB của lô khác thì hệ thống từ chối, nói ngày của bảng. | Lô chi MB: chuyển làm nhiều đợt, tải nhầm bảng kết quả
Việc Kế toán / Thu mua: Lô nào đang lưu nhầm bảng kết quả của lô khác thì tải lại đúng bảng từ BIZ MBBank. | Lô chi MB: chuyển làm nhiều đợt, tải nhầm bảng kết quả

## v1169
- Chọn nhiều, loại trừ và lưu bộ lọc hay dùng
- Đơn hàng Madeleine và Chat: lọc theo nhân viên, khách cũ, ngày lên đơn, khách đợi lâu
Mới: Mọi màn lưu được bộ lọc hay dùng, có dấu X để bỏ riêng từng chip. Bộ lọc từ ba lựa chọn chọn được nhiều mục một lúc hoặc loại trừ. | Chọn nhiều, loại trừ và lưu bộ lọc hay dùng
Mới: Đơn hàng lọc được theo nhân viên lên đơn, khách cũ hay mới, ngày lên đơn. Chat tư vấn khách xếp được khách đợi lâu nhất lên đầu, lọc theo số điện thoại và nhân viên phụ trách. | Đơn hàng Madeleine và Chat: lọc theo nhân viên, khách cũ, ngày lên đơn, khách đợi lâu
Việc Sales / Quầy: Mở Đơn hàng, bấm chip Đã lưu để dùng bộ lọc có sẵn của điểm mình; lưu thêm bộ hay dùng. | Chọn nhiều, loại trừ và lưu bộ lọc hay dùng

## v1168
- Quyền theo bộ phận: soạn đề xuất và xem trước
Mới: Bảng quyền theo bộ phận quản được thêm 21 mục Kế toán, Tài chính. Người được thêm mục chỉ xem, số tài khoản được ẩn. Quyền chỉ đổi từ lần Giám đốc bấm Áp dụng kế tiếp. | Quyền theo bộ phận: soạn đề xuất và xem trước

## v1167
- Lọc danh sách bằng hàng chip gọn
Mới: Đang lọc gì thì đầu hàng bộ lọc có nút Bỏ lọc với dấu X: bấm một lần là tắt hết bộ lọc và chữ đang tìm. Ô tìm nào đang có chữ cũng có dấu X ở cuối ô để xoá nhanh. | Lọc danh sách bằng hàng chip gọn
Việc Sales / Quầy: Ở màn Đơn hàng, đang lọc theo người giao, điểm, khung giờ mà muốn xem lại đủ đơn thì bấm Bỏ lọc ở đầu hàng chip. | Lọc danh sách bằng hàng chip gọn

## v1166
- Quyền theo bộ phận: soạn đề xuất và xem trước
Mới: Bảng quyền theo bộ phận quản được thêm 27 mục Báo cáo, Danh mục, Thu mua, Kế toán. Quyền chỉ đổi từ lần Giám đốc bấm Áp dụng kế tiếp. | Quyền theo bộ phận: soạn đề xuất và xem trước

## v1165
- Quyền theo bộ phận: soạn đề xuất và xem trước
Mới: Giám đốc hoặc Chủ công ty xem lại rồi áp dụng từng đợt; quay lại và tắt trong Lịch sử. Chưa bấm thì chưa đổi quyền ai. | Quyền theo bộ phận: soạn đề xuất và xem trước

## v1164
- Một mã hàng mua nhiều hãng: chọn hãng khi gom đơn
- Sửa giá mua, tên hàng trước và sau khi chốt đơn
Mới: Gom yêu cầu mua không còn lấy tên và giá của hàng khác hạng cho món đang mua. Thu mua sửa được giá, bỏ được tên hàng trước khi chốt. | Sửa giá mua, tên hàng trước và sau khi chốt đơn
Mới: Đơn mua đã xác nhận mà hàng chưa về thì Thu mua sửa được giá, tên hàng ngay trên đơn. | Sửa giá mua, tên hàng trước và sau khi chốt đơn
Việc Kế toán / Thu mua: Thấy dòng cam nhắc hạng khác ở Gom yêu cầu mua thì kiểm tên hàng và giá trước khi bấm Chốt đơn. | Sửa giá mua, tên hàng trước và sau khi chốt đơn

## v1163
- Việc trên hệ thống trước khi Ra ca
- Việc trên hệ thống: khoá, chỉ nhắc hay tắt từng việc
Mới: Thẻ Việc của ca có thêm việc trên hệ thống, máy tự biết xong khi phiếu được xử lý. Chốt két, nhận hàng chuyển, kết thúc đơn đang giao phải xong mới Ra ca được. | Việc trên hệ thống trước khi Ra ca
Mới: Thông báo Ra ca của quản lý có dòng Còn sót. Mỗi việc chọn được Khoá Ra ca, Chỉ nhắc hay Tắt. | Việc trên hệ thống: khoá, chỉ nhắc hay tắt từng việc
Việc Bếp / Kho: Trước khi về, bấm vào các dòng còn số trong thẻ Việc của ca để đếm phiếu nhập, soạn hàng nơi khác yêu cầu, bấm Đã nhận với hàng chuyển tới. | Việc trên hệ thống trước khi Ra ca
Việc Sales / Quầy: Người về sau cùng ở quầy phải chốt két, nhân viên giao hàng phải kết thúc đơn đang giao thì mới Ra ca được. | Việc trên hệ thống trước khi Ra ca
Việc Kế toán / Thu mua: Thu mua xem dòng Đặt mua và theo đơn mua quá hẹn trước khi về. | Việc trên hệ thống trước khi Ra ca

## v1162
- Đơn hàng Madeleine: gợi ý sẵn người giao, hãng xe
- Đơn hàng Madeleine: nhắc gửi lại mã QR khi gần giờ giao
- Lên đơn đặt bánh ngay trong ERP
Mới: Đơn cần phân công có sẵn gợi ý người giao hoặc hãng xe kèm lý do, đứng đầu bảng Phân công giao hàng, Sales bấm là xong. | Đơn hàng Madeleine: gợi ý sẵn người giao, hãng xe
Mới: Còn 90 phút tới giờ giao mà khách chưa trả tiền thì điện thoại của Sales đang trong ca nhận thông báo để gửi lại mã QR. | Đơn hàng Madeleine: nhắc gửi lại mã QR khi gần giờ giao
Mới: Đơn đang giao mà khách mới trả tiền thì Sales vẫn mở đơn bấm Ghi đã trả hoặc Mã QR, link được. Đơn đã giao xong hoặc đã ghi sổ vẫn khoá. | Lên đơn đặt bánh ngay trong ERP
Việc Sales / Quầy: Nhân viên giao hàng nhớ chấm công vào ca thì mới có tên trong gợi ý. | Đơn hàng Madeleine: gợi ý sẵn người giao, hãng xe

## v1161
- Quà tặng máy tự thêm vào đơn đặt
- Quà tặng kèm đơn trên hoá đơn và sổ kho
- Hộp quà Tết trên web: tên hộp và lịch nhận
Mới: Chương trình Tặng món và Mua X tặng Y ở màn Khuyến mãi có nút Máy tự thêm vào đơn đặt. Đơn đủ điều kiện có quà 0 đ ngay lúc lưu, máy tự đếm lượt và tự ngừng. | Quà tặng máy tự thêm vào đơn đặt
Mới: Khăn bandana kèm hộp Tết là chương trình đầu tiên chạy cách này. | Quà tặng máy tự thêm vào đơn đặt
Việc Sales / Quầy: Lên đơn chỉ chọn món khách mua, không giảm giá tay. Lỡ thêm món quà thì máy đổi sang 0 đ, thêm lần nữa mới là khách mua thêm. | Quà tặng máy tự thêm vào đơn đặt
Việc Marketing: Muốn chạy quà tặng mới thì khai ở màn Khuyến mãi, bật Máy tự thêm vào đơn đặt, không chờ bản mới. | Quà tặng máy tự thêm vào đơn đặt
Việc Kế toán / Thu mua: Hoá đơn có dòng quà 0 đ thì giữ nguyên khi ghi sổ. | Quà tặng kèm đơn trên hoá đơn và sổ kho

## v1160
- Không đổi thao tác: màn Đơn hàng hiện đúng bánh và tổng đơn mới nhất khi khách đổi bánh sau khi đặt web hoặc chat; trước đây còn hiện bánh lúc khách đặt.

## v1159
- Đơn hàng Madeleine: sáu ô số nghĩa là gì
- Đơn hàng Madeleine: máy báo đơn sắp tới giờ chưa phân công
Mới: Ô Cần phân công gồm mọi đơn chưa có người giao, kể cả đơn khách chưa trả tiền và đơn khách hẹn tự lấy. Phân công trước rồi thì đơn chưa trả vẫn ở ô Chờ trả tiền tới khi tiền về. | Đơn hàng Madeleine: sáu ô số nghĩa là gì
Mới: Còn 60 phút tới giờ giao mà đơn chưa phân công thì điện thoại của Sales đang trong ca nhận thông báo, mỗi đơn một lần. | Đơn hàng Madeleine: máy báo đơn sắp tới giờ chưa phân công
Việc Sales / Quầy: Mỗi sáng chỉ cần mở ô Cần phân công là thấy đủ đơn phải xếp người giao trong ngày. | Đơn hàng Madeleine: sáu ô số nghĩa là gì

## v1158
- Hồ sơ thanh toán: chọn tài khoản chi, chi từ thấu chi
Mới: Hồ sơ thanh toán nhà cung cấp có mục Tiền đi từ, kế toán chọn được tài khoản chi, gồm tài khoản thấu chi. | Hồ sơ thanh toán: chọn tài khoản chi, chi từ thấu chi
Việc Kế toán / Thu mua: Khoản chi từ thấu chi thì mở hồ sơ, bấm Chọn tài khoản chi, chọn thấu chi rồi mới bấm Ghi nhận đã thanh toán. | Hồ sơ thanh toán: chọn tài khoản chi, chi từ thấu chi

## v1157
- Hai phiếu xin cùng một món
Mới: Hai bộ phận xin cùng một món về cùng một kho thì đơn mua ghi một dòng, phiếu nhập và hoá đơn cũng một dòng. | Hai phiếu xin cùng một món
Mới: Món được xin hai lần về cùng một kho thì máy nhắc, lúc xin và lúc gom. Thu mua bấm chọn, máy không tự bớt số. | Hai phiếu xin cùng một món
Việc Bếp / Kho: Thấy khung vàng Món này đã có người xin về kho này thì chỉ xin phần cần thêm. | Hai phiếu xin cùng một món
Việc Kế toán / Thu mua: Ở Gom yêu cầu mua, món có chip Xin hai lần thì bấm Lấy phiếu mới nhất hoặc Cần cả hai rồi chốt. | Hai phiếu xin cùng một món

## v1156
- Madeleine: huỷ đơn, báo khách và hoàn tiền
- Sửa, huỷ đơn đặt bánh trong ERP
- Hoàn tiền đơn đặt đã huỷ
Mới: Madeleine có nút Huỷ đơn ở từng đơn và ở thẻ Sửa đơn. Hệ thống chọn sẵn lý do theo tin khách, soạn sẵn tin báo khách, tự khoá mã QR, trả bánh, huỷ vận đơn, báo Bếp. | Madeleine: huỷ đơn, báo khách và hoàn tiền
Mới: Khách đã chuyển khoản thì huỷ xong hồ sơ hoàn tiền tự mở, điền sẵn tài khoản khách nhắn trong chat và ảnh khung chat. | Madeleine: huỷ đơn, báo khách và hoàn tiền
Sửa: Đơn trả bằng thẻ hoặc tiền mặt rồi huỷ nay nằm trong danh sách chờ hoàn, trước đây không hiện là còn phải hoàn. | Hoàn tiền đơn đặt đã huỷ
Việc Sales / Quầy: Khách xin huỷ thì bấm Huỷ đơn ngay trong chat, đọc lý do và tin báo khách rồi xác nhận. Không cần nhắn riêng cho Bếp. | Madeleine: huỷ đơn, báo khách và hoàn tiền
Việc Kế toán / Thu mua: Đơn trả thẻ, tiền mặt đã huỷ thì hoàn theo đúng cách khách trả, rồi mở đơn ở màn Đơn đã huỷ chờ hoàn, bấm Đã hoàn xong. | Hoàn tiền đơn đặt đã huỷ

## v1155
- Soát và duyệt đợt dự chi công nợ
Mới: Đợt dự chi chờ duyệt có thẻ Hệ thống rà trước khi duyệt: nhà cung cấp nào cần xem, vì sao, nhà nào quá hạn chưa chọn trả. Thẻ chỉ nhắc, không chặn. | Soát và duyệt đợt dự chi công nợ
Sửa: Số dư ngân hàng trên đợt dự chi không còn hiện 0 đ khi có tài khoản chưa chốt số dư đầu; hệ thống cộng các tài khoản đọc được và ghi tên tài khoản còn thiếu. | Soát và duyệt đợt dự chi công nợ
Việc Kế toán / Thu mua: Chốt số dư đầu của tài khoản thấu chi trong mục Tài chính để số dư ngân hàng đủ. | Soát và duyệt đợt dự chi công nợ

## v1154
- Không đổi thao tác: duyệt đợt dự chi, lập phiếu thu, dùng ưu đãi tại bàn xong thì người bấm không còn bị đẩy ra màn đăng nhập.

## v1153
- Câu mẫu trợ lý: duyệt, rút từ hội thoại cũ, mở chủ đề tự gửi
Mới: câu Sales sửa từ bong bóng Gợi ý cho Sales cũng thành câu mẫu chờ duyệt. | Câu mẫu trợ lý: duyệt, rút từ hội thoại cũ, mở chủ đề tự gửi

## v1152
- Madeleine: Zalo riêng, chỉ bạn xem được
- Madeleine: bật Zalo riêng cho một người
- Madeleine: tin nhắn Zalo cá nhân của tiệm
- Madeleine: bật kênh Zalo cá nhân của tiệm
Mới: Zalo riêng của một nhân viên vào Madeleine, chỉ đúng tài khoản của người đó xem được. Đơn và hồ sơ khách vẫn dùng chung. | Madeleine: Zalo riêng, chỉ bạn xem được
Việc Sales / Quầy: Ai được nối Zalo riêng thì bấm Không phải khách cho người nhà, bạn bè, nhóm riêng để tin riêng không vào app. | Madeleine: Zalo riêng, chỉ bạn xem được

## v1151
- Madeleine: gửi form đặt bánh để khách tự điền
Mới: Khách mở link form là vào trang đặt bánh như trên web, bánh Sales chọn sẵn. Khách gửi xong, Sales bấm Xác nhận đơn thì khách mới được mời thanh toán. | Madeleine: gửi form đặt bánh để khách tự điền
Việc Sales / Quầy: Chọn bánh ở thẻ Tạo đơn trước khi bấm Gửi form. Thấy đơn Tạm do khách gửi thì kiểm lại rồi bấm Xác nhận đơn. | Madeleine: gửi form đặt bánh để khách tự điền

## v1150
- Mỗi đơn một số tài khoản riêng: khách xoá nội dung vẫn khớp tiền
Mới: Đơn của Sales và đơn trang bánh trả chuyển khoản có số tài khoản riêng. Khách sửa hay xoá nội dung thì tiền vẫn tự vào đúng đơn, không ai phải dò. | Mỗi đơn một số tài khoản riêng: khách xoá nội dung vẫn khớp tiền

## v1149
- Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Mới: Hệ thống nhắn khách một link trước khi giao. Khách bấm nhận đúng giờ, xin đổi hoặc nhờ người khác nhận. Trang không hiện giá. Quản lý Sales bật tin thì mới chạy. | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Mới: Đơn hàng và Vận đơn ghi rõ khách đã xác nhận, chưa trả lời, xin đổi hay nhờ nhận hộ, và đơn nào thiếu số điện thoại. | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi
Việc Sales / Quầy: Mở chip Dấu hiệu, chọn Khách xin đổi để xử trước, rồi chọn Cần gọi khách. | Khách xác nhận trước khi giao, chỉ gọi đơn cần gọi

## v1148
- Mời khách thêm ngày sinh nhận quà qua Zalo
Mới: Khách từ hạng VOYAGER chưa có ngày sinh nhận một tin Zalo mời thêm ngày sinh để nhận quà sinh nhật. Đang tắt, bật ở màn Tin Zalo tự động. | Mời khách thêm ngày sinh nhận quà qua Zalo

## v1147
- Bếp đếm 10 món mỗi sáng: Đếm hôm nay
- Chưa đếm 10 món thì chưa Ra ca được
- Việc của ca: xong việc mới được Ra ca
Mới: Bếp Pastry, Baker, Lab và bộ phận Kho chưa đếm xong 10 món hôm nay thì chưa Ra ca được. Một người đếm là cả bộ phận xong. | Chưa đếm 10 món thì chưa Ra ca được
Mới: Phiếu Đếm hôm nay phải nhập đủ số mới chốt được, không bỏ bớt món. | Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Việc Bếp / Kho: Vào ca xong mở Chấm công, bấm việc Đếm 10 món trong thẻ Việc của ca, nhập đủ số rồi bấm Chốt phiếu. | Chưa đếm 10 món thì chưa Ra ca được

## v1146
- Không đổi thao tác: màn Hoá đơn chưa trừ kho và Bill chưa khớp đối tác mở nhanh hơn, cách bấm và số liệu như cũ; máy quét của Facebook thôi làm app chậm khi tiệm đăng link.

## v1145
- Đặt hàng Shopee từ đơn mua
Mới: Đơn mua của Shopee có sẵn khối đặt hàng: hệ thống nhớ link từng món, chia theo kho nhận, chép được địa chỉ giao và thông tin hoá đơn. | Đặt hàng Shopee từ đơn mua
Việc Kế toán / Thu mua: Lần đầu đặt mỗi món trên Shopee, bấm Dán link sản phẩm để lần sau hệ thống mở đúng sản phẩm. | Đặt hàng Shopee từ đơn mua

## v1144
- Đơn mua tách theo kho nhận
Sửa: Mở phiếu nhập trên máy tính của đơn có hàng về hai kho, mỗi dòng giữ đúng kho trên đơn mua, không còn bị đổi hết về kho của dòng đầu. | Đơn mua tách theo kho nhận
Sửa: Chốt đơn cho một nhà cung cấp mà hàng về nhiều kho thì hệ thống lập mỗi kho một đơn mua, bản gửi nhà cung cấp ghi đúng kho và địa chỉ giao. | Đơn mua tách theo kho nhận
Mới: Danh sách Đơn mua hàng ghi Giao về kho nào. Đơn cũ có hàng về nhiều kho thì bản in ghi kho nhận dưới từng món. | Đơn mua tách theo kho nhận
Việc Kế toán / Thu mua: Chốt đơn xong thấy nhiều đơn cùng nhà cung cấp thì gửi đủ từng đơn, mỗi đơn là một kho nhận. | Đơn mua tách theo kho nhận

## v1143
- Máy nhắc khi xin mua sai đơn vị
Mới: Xin mua hàng, máy tự chọn đơn vị thường mua (Chai, Hộp, Kg). Xin 3 ML món bán theo Chai thì máy nhắc và có nút đổi thành 3 Chai. | Máy nhắc khi xin mua sai đơn vị
Sửa: Đơn mua lập từ Gom ghi theo Chai, Gói, Kg thay vì ML, Gram khi ra số chẵn. | Máy nhắc khi xin mua sai đơn vị
Việc Bếp / Kho: Thấy khung vàng Kiểm lại đơn vị lúc xin mua thì bấm nút đổi. | Máy nhắc khi xin mua sai đơn vị
Việc Kế toán / Thu mua: Ở Gom yêu cầu mua, món có khung vàng thì bấm Tính theo đơn vị mua trước khi chốt. | Máy nhắc khi xin mua sai đơn vị

## v1142
- Madeleine là ô Chat tư vấn khách, tên mới
Mới: Ô Chat tư vấn khách có tên mới là Madeleine, dòng nhỏ bên dưới vẫn ghi Chat tư vấn khách. Cách dùng và link giữ nguyên. | Madeleine là ô Chat tư vấn khách, tên mới
Việc Sales / Quầy: Mở ô Madeleine ở phân hệ Bán hàng để trả lời khách. Gõ "chat tư vấn" ở ô tìm vẫn ra. Tên này chỉ gọi trong nội bộ, không ghi vào tin gửi khách. | Madeleine là ô Chat tư vấn khách, tên mới

## v1141
- Web đặt bánh: tin Zalo kèm link giao hàng cho khách
Mới: Đơn đặt trên web phân công giao xong thì người đặt tự nhận tin Zalo có nút Theo dõi đơn hàng. Chạy sau khi Zalo duyệt mẫu và mã mẫu được khai trong Cài đặt. | Web đặt bánh: tin Zalo kèm link giao hàng cho khách

## v1140
- Không đổi thao tác: link form đặt bánh Sales gửi khách (dạng ngắn /dat-banh/...) mở được, trước đây trang báo "Link đặt bánh này không đúng".

## v1139
- Madeleine: link giao hàng và tin bánh sẵn sàng tự gửi
Sửa: Đơn lên từ chat phân công xong là khách tự nhận link giao hàng, kể cả đơn đi BE, Grab, Lalamove. Không chờ nhân viên giao hàng bấm nút. | Madeleine: link giao hàng và tin bánh sẵn sàng tự gửi
Sửa: Đơn khách tự lấy đã gắn điểm lấy thì tới khung giờ nhận khách tự nhận tin Bánh sẵn sàng. | Madeleine: link giao hàng và tin bánh sẵn sàng tự gửi
Việc Sales / Quầy: Lên đơn từ Chat tư vấn khách thì khách mới nhận đủ tin. Bánh khách tự lấy bị trễ thì gỡ điểm lấy trước khung giờ nhận. | Madeleine: link giao hàng và tin bánh sẵn sàng tự gửi

## v1138
- Nhận bánh và in tem hộp bánh
- Khai máy in tem hộp bánh
Mới: Màn Nhận bánh: gõ số tem ngay trên dòng món, có dòng báo máy in tem đã sẵn sàng chưa. | Nhận bánh và in tem hộp bánh

## v1137
- Đơn hàng Madeleine: khách tự lấy, khách đổi sang giao hoặc đổi sang tự lấy
- Đơn hàng Madeleine: tìm đơn bằng mã khách đọc
- Đơn hàng Madeleine: sáu ô số nghĩa là gì
Mới: Đơn khách hẹn tự lấy vào ô Cần phân công, gắn điểm lấy ở bước phân công rồi mới sang ô Khách tự lấy. | Đơn hàng Madeleine: khách tự lấy, khách đổi sang giao hoặc đổi sang tự lấy
Mới: Khách đổi giữa tự lấy và giao tận nơi thì hệ thống tính sẵn tiền thu thêm hoặc trả lại, và nhắc tới khi có phiếu trả lại. | Đơn hàng Madeleine: khách tự lấy, khách đổi sang giao hoặc đổi sang tự lấy
Mới: Đơn nào cũng hiện mã khách biết (mã web DW, số Pancake, phiếu tặng). Ô tìm nhận mọi mã, kể cả đơn cũ ngoài khoảng ngày đang xem. | Đơn hàng Madeleine: tìm đơn bằng mã khách đọc
Sửa: Nút Phân công giao hàng không còn đè lên chữ ở điện thoại. Tên bánh và ảnh bánh đứng trước phụ thu, dĩa, nĩa. | Đơn hàng Madeleine: sáu ô số nghĩa là gì
Sửa: Đơn chưa xác nhận lập hôm trước, hôm sau đổi món, đổi ngày hay đổi tự lấy thì phiếu đặt trong ERP nhận số mới, không còn báo ERP chưa nhận đơn. | Đơn hàng Madeleine: khách tự lấy, khách đổi sang giao hoặc đổi sang tự lấy
Việc Sales / Quầy: Khách gọi về đơn thì hỏi mã đơn khách đang có, gõ thẳng vào ô tìm của màn Đơn hàng. | Đơn hàng Madeleine: tìm đơn bằng mã khách đọc
Việc Sales / Quầy: Mỗi sáng mở ô Cần phân công, đơn hẹn tự lấy bấm Phân công giao hàng rồi chọn điểm lấy. | Đơn hàng Madeleine: khách tự lấy, khách đổi sang giao hoặc đổi sang tự lấy
Việc Kế toán / Thu mua: Duyệt phiếu Chuyển lại tiền dư khi khách đổi sang tự lấy mà đã trả phí giao. | Đơn hàng Madeleine: khách tự lấy, khách đổi sang giao hoặc đổi sang tự lấy

## v1136
- Thẻ Bánh: thẻ vị bánh có hình cho hộp theo mùa
- Miễn phí giao theo số hộp của mùa
Mới: Trang hộp Tết hiện đủ ảnh, khách vuốt để xem, sáu vị bánh có hình. Marketing sửa chữ và hình của từng vị ở Biên tập web. | Thẻ Bánh: thẻ vị bánh có hình cho hộp theo mùa
Mới: Hộp Tết Eau de Mùi miễn phí giao từ 5 hộp trong bán kính 7 km. Bánh khác giữ mức 1.000.000 đ, tiền hộp không cộng vào mức này. | Miễn phí giao theo số hộp của mùa
Việc Marketing: Mở Biên tập web, thẻ Bánh, chọn hộp Tết, xem lại sáu thẻ vị và chỗ xuống dòng của ô Mô tả. | Thẻ Bánh: thẻ vị bánh có hình cho hộp theo mùa
Việc Sales / Quầy: Đơn web từ 5 hộp Tết có dòng MIỄN PHÍ GIAO trong ghi chú thì không thu phí giao của khách. | Miễn phí giao theo số hộp của mùa

## v1135
- Máy tự ghi sản xuất bánh mỗi đêm
- Dữ liệu hao hụt: tin thứ Hai và báo cáo đủ danh sách
Mới: Mỗi đêm hệ thống tự ghi lệnh sản xuất cho bánh đã bán, trừ nguyên liệu theo công thức và trừ kho cho hoá đơn. Chỉ chạy từ ngày Giám đốc đặt trong Cài đặt. | Máy tự ghi sản xuất bánh mỗi đêm
Sửa: Tin Dữ liệu hao hụt thôi nhắc món nước đã trừ nguyên liệu theo công thức. | Dữ liệu hao hụt: tin thứ Hai và báo cáo đủ danh sách
Việc Bếp: Khi đã bật, bếp không phải bấm Hoàn tất cho bánh bán lẻ. Thấy tồn bánh hay nguyên liệu lệch thì báo kế toán giá thành. | Máy tự ghi sản xuất bánh mỗi đêm
Việc Kế toán: Thứ Hai mở Dữ liệu hao hụt, xử lý các dòng "Máy chưa ghi đủ sản xuất". | Dữ liệu hao hụt: tin thứ Hai và báo cáo đủ danh sách

## v1134
- Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường
- Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô
Mới: Giám đốc mở từng hồ sơ thanh toán thấy ngay kết quả rà Nên duyệt, Cần xem hoặc Chưa nên duyệt kèm lý do. | Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường
Sửa: Hoá đơn đồ ăn, sửa chữa, in ấn, dịch vụ không còn bị nhắc thiếu phiếu nhập trong Lô chi. | Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô

## v1133
- Không đổi thao tác: kế hoạch sản xuất nửa đêm không còn hỏng cả phiếu khi phiếu yêu cầu cũ mang mã sỉ đã gộp (tự đổi sang mã bánh lẻ) hay mã đã ngừng (bỏ riêng dòng đó, ghi chú trên phiếu kế hoạch).

## v1132
- Đơn hôm trước máy tự ghi sổ
- Vì sao đơn còn treo, chưa ghi sổ được
Mới: Đơn của Sales nhận đủ tiền sau nửa đêm được máy tự chuyển sang ngày mới, ghi sổ và xuất hoá đơn. | Đơn hôm trước máy tự ghi sổ
Việc Kế toán: Không phải kéo tay đơn "Đã đủ điều kiện" nữa. Riêng đơn bán năm 2026 còn nháp khi sang 2027 thì máy để lại, Kế toán xem thuế suất rồi xử. | Đơn hôm trước máy tự ghi sổ

## v1131

- Không đổi thao tác: chuẩn bị cửa đọc Khách hàng và Marketing. Chưa ai đổi quyền, bảng vẫn là đề xuất.

## v1130
- Quyền theo bộ phận: soạn đề xuất và xem trước
Mới: Cài đặt nhân sự có dòng Quyền theo bộ phận: máy soạn bảng quyền đề xuất, xem trước từng người được thêm gì, bị bớt gì. Chưa ai bị đổi quyền. | Quyền theo bộ phận: soạn đề xuất và xem trước

## v1129
- Không đổi thao tác: sửa hình ô tích bị bẹp ở màn duyệt menu bánh đặt trước

## v1128
- Khách chuyển khoản không ghi mã đơn: máy tự nối tiền vào đơn VGB
Mới: Khách chuyển khoản mà không ghi mã đơn, máy tự nối tiền vào đơn mã VGB khi đúng số tiền và chỉ có một đơn đang chờ số đó. | Khách chuyển khoản không ghi mã đơn: máy tự nối tiền vào đơn VGB
Việc Sales / Quầy: Mở đơn thấy dòng "Máy đã nhận" mà không phải tiền của khách này thì bấm Gỡ. | Khách chuyển khoản không ghi mã đơn: máy tự nối tiền vào đơn VGB

## v1127
- Xem và trả lời đánh giá Google
Mới: Ô Đánh giá Google trong phân hệ Khách hàng: xem đánh giá của khách trên Google, có câu trả lời soạn sẵn, sửa rồi gửi ngay trong app. Bên Chat tư vấn khách có nút ngôi sao mở sang. | Xem và trả lời đánh giá Google
Mới: Khách chấm từ 1 tới 3 sao thì quản lý và giám đốc nhận chuông app. | Xem và trả lời đánh giá Google
Việc Sales / Quầy: Mỗi ngày mở Đánh giá Google, đọc câu soạn sẵn, sửa cho đúng rồi bấm Gửi lên Google. Đánh giá chỉ hiện sau khi quản trị hệ thống bấm Kết nối Google ở màn này. | Xem và trả lời đánh giá Google
Sửa: Kết nối Google không còn bị mất mỗi khi lưu Cài đặt. | Xem và trả lời đánh giá Google

## v1126
- Gọi khách theo Danh sách gọi của tôi
Mới: Sales, Quầy chỉ thấy phân hệ Khách hàng. Việc Marketing (chiến dịch, tin Zalo, bài đăng, quảng cáo) nằm ở phân hệ Marketing riêng. | Gọi khách theo Danh sách gọi của tôi
Việc Marketing: Mở phân hệ Marketing trên trang chủ thay cho Khách hàng & Marketing. | Gọi khách theo Danh sách gọi của tôi
Sửa: Khi mạng chậm chưa tải được quyền, các ô dùng chung trên trang chủ vẫn mở được và có nút Thử lại. Mỗi người vẫn thấy đúng các ô như trước. | Gọi khách theo Danh sách gọi của tôi

## v1125
- Bill tạm tính chưa thu trên màn Tính tiền
- Đổi điểm tích lũy trên bill Tạm tính
Mới: Màn Tính tiền hiện sẵn mọi bill tạm tính chưa thu, bill treo từ ngày trước nằm trên cùng. | Bill tạm tính chưa thu trên màn Tính tiền
Mới: Khách gọi món qua QR tự dùng điểm tích lũy ở Đơn của bàn, hoá đơn trừ ngay. | Đổi điểm tích lũy trên bill Tạm tính
Mới: Bill Tạm tính trên app có mục Đổi điểm tích lũy để quầy trừ điểm hộ khách bằng mã 6 số. | Đổi điểm tích lũy trên bill Tạm tính
Việc Sales / Quầy: Cuối ca nhìn thẻ bill tạm tính chưa thu ở màn Tính tiền, khách đã trả thì chốt, khách không lấy thì huỷ. | Bill tạm tính chưa thu trên màn Tính tiền
Việc Sales / Quầy: Khách muốn dùng điểm thì mời khách mở Đơn của bàn, đăng nhập, bấm Dùng ở dòng Điểm tích lũy. | Đổi điểm tích lũy trên bill Tạm tính

## v1123
- Không đổi thao tác: Cập nhật site giữ nguyên nguồn cung mùa vụ và các cài đặt đã chọn; không gieo lại dữ liệu đã bỏ.

## v1122
- Không đổi thao tác: máy tự ghi sổ và xuất hoá đơn điện tử cho đơn mã VGB như đơn Pancake trước đây, lấy đúng người mua trên đơn; đơn Sales trống cách trả nay báo là máy chưa nhận ra tiền.

## v1121
- Xuất hoá đơn cho cơ quan nhà nước, công đoàn, trường, hội, công ty nước ngoài (không có mã số thuế)
Mới: Khách không có mã số thuế (cơ quan nhà nước, trường, hội) vẫn xuất hoá đơn được: để trống ô mã số thuế, điền tên và địa chỉ. | Xuất hoá đơn cho cơ quan nhà nước, công đoàn, trường, hội, công ty nước ngoài (không có mã số thuế)
Sửa: Thông tin công ty Sales điền trên thẻ Tạo đơn tự sang hoá đơn điện tử, không phải gõ lại ở Doanh số. | Xuất hoá đơn cho cơ quan nhà nước, công đoàn, trường, hội, công ty nước ngoài (không có mã số thuế)
Việc Sales / Quầy: Khách không có mã số thuế thì để trống ô Mã số thuế, đừng gõ số 0 hay số bịa; hỏi đủ tên và địa chỉ như khách muốn ghi trên hoá đơn. | Xuất hoá đơn cho cơ quan nhà nước, công đoàn, trường, hội, công ty nước ngoài (không có mã số thuế)

## v1120
- Khách tự dùng điểm trên link của đơn chat
- Khách mở link của đơn: thanh toán và trạng thái đơn hàng
- Madeleine: gửi link trả thẻ cho đơn
Mới: Khách nhận link của đơn lên từ Chat tư vấn khách tự dùng điểm thành viên ngay trên link. Số tiền và mã QR đổi theo, Sales không phải trừ điểm. | Khách tự dùng điểm trên link của đơn chat
Mới: Đơn huỷ, đơn bớt món hoặc khách đã chuyển theo số cũ thì hệ thống tự trả lại điểm cho khách. | Khách tự dùng điểm trên link của đơn chat
Mới: Link của đơn thành trang thanh toán chung: khách chọn chuyển khoản hoặc trả thẻ qua OnePay. Đơn tự ghi đúng cách khách đã trả. | Khách mở link của đơn: thanh toán và trạng thái đơn hàng
Mới: Khách trả đơn hai lần bằng thẻ và chuyển khoản thì kế toán nhận tin cần hoàn tiền. | Madeleine: gửi link trả thẻ cho đơn
Việc Kế toán / Thu mua: Nhận tin "Khách trả hai lần cho đơn" thì hoàn số tiền ghi trong tin. | Madeleine: gửi link trả thẻ cho đơn
Việc Sales / Quầy: Khách đổi ý cách trả thì không phải gửi link khác, khách chọn trên link đang có. | Khách mở link của đơn: thanh toán và trạng thái đơn hàng
Việc Sales / Quầy: Khách hỏi dùng điểm cho đơn đặt qua chat thì mời khách mở link của đơn, bấm Đăng nhập ở thẻ Dùng điểm thành viên. | Khách tự dùng điểm trên link của đơn chat

## v1118
- In thành bộ theo bánh
Mới: Tờ ráp bánh trong bộ theo bánh chỉ in công thức cho 1 cái, giống Phiếu cân mẻ thành phẩm. Số bánh cần làm ghi ở đầu mục. | In thành bộ theo bánh
Mới: Góc mỗi tờ của bánh có ảnh món để nhận ra bánh khi đi cân, cả ở Phiếu cân mẻ thành phẩm. Món chưa có ảnh trong hồ sơ thì tờ in như cũ. | In thành bộ theo bánh
Việc Bếp / Kho: Ở tờ ráp bánh, cột Cân lấy ra thật ghi tổng cho cả số bánh làm lần này. | In thành bộ theo bánh

## v1116
- Madeleine: đọc xong là rời Chưa trả lời, đánh dấu chưa đọc
- Madeleine: khách chờ tiếp theo, gõ / ra câu mẫu
Mới: Mở đọc tin là khách rời lọc Chưa trả lời, không đợi tới lúc trả lời; khách nhắn tiếp thì hiện lại. | Madeleine: đọc xong là rời Chưa trả lời, đánh dấu chưa đọc
Mới: Nút Đánh dấu chưa đọc ở Việc khác đưa khách trở lại Chưa trả lời để trả lời sau. | Madeleine: đọc xong là rời Chưa trả lời, đánh dấu chưa đọc
Việc Sales / Quầy: Cuối ca chọn lọc Đã đọc, chưa trả lời, lướt một lượt xem còn khách nào cần trả lời không. | Madeleine: đọc xong là rời Chưa trả lời, đánh dấu chưa đọc

## v1112
- Madeleine: lên đơn và gửi QR thanh toán
- Khách mở link của đơn: thanh toán và trạng thái đơn hàng
- Madeleine: gửi ảnh, video, báo giá cho khách
Sửa: Nút Mã QR của đơn mã VGB ở màn Đơn hàng mở được mã QR và link để gửi khách, không còn báo lỗi. | Madeleine: lên đơn và gửi QR thanh toán
Sửa: Ảnh giao hàng trên trang đơn của khách phủ hết khung, không hở mép phải. | Khách mở link của đơn: thanh toán và trạng thái đơn hàng
Sửa: Chọn video hay tài liệu ở kênh TikTok thì app báo ngay TikTok chỉ nhận ảnh. | Madeleine: gửi ảnh, video, báo giá cho khách

## v1111
- Gõ số trong app: dấu ngăn cách hàng nghìn và số lẻ
Sửa: Máy bật bộ gõ tiếng Việt gõ số tiền, số lượng không còn nhảy ra một dãy số dài. Áp cho mọi ô điền số. | Gõ số trong app: dấu ngăn cách hàng nghìn và số lẻ

## v1110
- Khách sỉ web: thêm quán chưa đăng ký
- Khách sỉ: người đặt hàng và giấy phép kinh doanh
Mới: Nút Thêm quán ở màn Khách sỉ web: Sales điền hộ quán chưa đăng ký trên web rồi duyệt ngay. | Khách sỉ web: thêm quán chưa đăng ký
Mới: Một quán sỉ nhiều người đặt, mỗi người một số Zalo kèm tên; số nào cũng đăng nhập đặt được, đơn ghi tên người đặt. | Khách sỉ: người đặt hàng và giấy phép kinh doanh
Mới: Lưu giấy phép kinh doanh của quán sỉ, tên tệp tự đặt; không bắt buộc, quán trả cuối kỳ chưa có thì app nhắc. | Khách sỉ: người đặt hàng và giấy phép kinh doanh
Việc Sales / Quầy: Quán sỉ mới chưa tự đăng ký thì vào Bán hàng > Bánh sỉ > Khách sỉ web, bấm Thêm quán, điền số Zalo của quán, duyệt, chọn bảng giá; rồi báo quán vào trang Bánh sỉ đăng nhập đặt. | Khách sỉ web: thêm quán chưa đăng ký
Việc Sales / Quầy: Quán có nhiều người đặt thì mở quán ở Khách sỉ web, bấm dòng Người đặt hàng, thêm tên và số Zalo từng người. | Khách sỉ: người đặt hàng và giấy phép kinh doanh

## v1109
- Đơn sỉ web: duyệt khách sỉ và giao đơn
- Đơn sỉ web: chốt ngày giao và nhóm Đơn sỉ trên Kiểm bánh
- Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn
- Xác nhận hàng chuyển về kho tôi
- Xuất điều chuyển hàng sang kho khác
Mới: Đơn sỉ web đã chốt ngày giao và đủ điều kiện tiền tự vào màn Đơn hàng để Phân công giao hàng, Gọi xe, In phiếu như đơn lẻ. | Đơn sỉ web: duyệt khách sỉ và giao đơn
Mới: Trang Bánh sỉ hỏi địa chỉ giao, người nhận, số điện thoại. Quán điền một lần, đơn sau tự điền. | Đơn sỉ web: duyệt khách sỉ và giao đơn
Mới: Giao xong mà chưa xuất hoá đơn thì đơn nằm ở ô Cần xử lý, có nút Xuất hoá đơn. | Đơn sỉ web: duyệt khách sỉ và giao đơn
Sửa: Nút Phân công đổi tên thành Phân công giao hàng, bấm để chọn người giao đơn. | Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn
Sửa: Dời ngày giao hay huỷ đơn sỉ thì vận đơn tự đổi theo. Khách chưa đồng ý ngày mới thì vận đơn tạm dừng. | Đơn sỉ web: chốt ngày giao và nhóm Đơn sỉ trên Kiểm bánh
Sửa: Phiếu điều chuyển kho đi thẳng từ kho giao sang kho nhận: không sinh vận đơn, không còn trong màn Đơn hàng và Vận đơn của Sales. | Xuất điều chuyển hàng sang kho khác
Sửa: Chỉ Kho D1 và Kho NVHTN phải bấm nhận hàng và được nhắc. Kho khác chỉ khai khi đếm thấy lệch. | Xác nhận hàng chuyển về kho tôi
Việc Sales / Quầy: Quán đặt trước bản này chưa có địa chỉ. Mở đơn ở Đơn sỉ web, bấm Thêm địa chỉ. | Đơn sỉ web: duyệt khách sỉ và giao đơn

## v1103
- Không đổi thao tác: trang đặt bánh của khách không còn chờ hỏi lại ảnh món từ Pancake mỗi 30 phút; khách thấy ngay ảnh đang có, máy tự lấy ảnh mới ở phía sau. Đổi ảnh hay mô tả bên Pancake thì web vẫn đổi theo sau khoảng nửa tiếng, tính từ lượt khách xem kế tiếp.

## v1101
- Chấm công, đồng ý dữ liệu chấm công
- Bật thông báo trên điện thoại
- Hồ sơ giám đốc tự duyệt
Mới: Ai còn tắt mục đồng ý chấm công (vị trí và mạng, thiết bị, ảnh) thì mỗi lần vào app hiện hộp nhắc, bấm Đồng ý là xong. | Chấm công, đồng ý dữ liệu chấm công
Sửa: Chưa đồng ý đủ thì không Vào ca, không Ra ca được, thôi cho chấm rồi chờ quản lý duyệt. | Chấm công, đồng ý dữ liệu chấm công
Sửa: Hồ sơ của giám đốc không bắt buộc mục nào ngoài ngày sinh và không bị nhắc thiếu. | Hồ sơ giám đốc tự duyệt
Sửa: Màn Chấm công luôn có dòng Đồng ý dữ liệu chấm công để xem lại lựa chọn; thẻ nhắc lên đầu màn. | Chấm công, đồng ý dữ liệu chấm công
Việc mọi bộ phận: Mở app thấy hộp Đồng ý để chấm công thì đọc rồi bấm Đồng ý, điện thoại hỏi thì chọn Cho phép. Chưa đồng ý thì không Vào ca, Ra ca được. | Chấm công, đồng ý dữ liệu chấm công

## v1100
- Duyệt menu bánh đặt trước của tháng
- Web nhận bánh ổ đặt trước tới tháng sau: ngày cuối và số bánh mỗi ngày
Mới: Máy soạn sẵn menu bánh đặt trước của tháng từ các bánh bán đều. Duyệt xong khách đặt ngày xa thấy đủ menu, kể cả bánh hôm nay hết BTP. | Duyệt menu bánh đặt trước của tháng
Việc Sales / Quầy: Quản lý mở Kiểm bánh, bấm [[Đổi]], bấm [[Xem, duyệt]] ở menu tháng 1, bỏ bánh không làm, sửa số rồi bấm [[Duyệt menu]]. | Duyệt menu bánh đặt trước của tháng
Việc Bếp / Kho: Báo quản lý bánh nào tháng sau không làm để bỏ khỏi menu trước khi duyệt. | Duyệt menu bánh đặt trước của tháng

## v1098
- Tìm mã hàng trong ô chọn: gõ vài chữ đầu
Mới: Máy tự nhớ hãng của mọi món từng mua, gõ tên hãng là ra món mà không cần ai khai. | Tìm mã hàng trong ô chọn: gõ vài chữ đầu

## v1097
- Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn
- Đơn hàng Madeleine: sáu ô số nghĩa là gì
- Đơn hàng Madeleine: dấu nhắc để không nhầm đơn
- Đơn hàng Madeleine: giao nhiều đơn cùng lúc
- Tạo vận đơn và giao bánh cho khách
- Gọi xe GreenSM hoặc Ahamove cho vận đơn
Mới: Vận đơn và Quản lý đơn hàng đặt trước gộp thành một màn Đơn hàng. Mỗi đơn một dòng, có sẵn nút của việc kế tiếp: Phân công, Gọi xe, Khách đã lấy, Gửi lại mã QR. | Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn
Mới: Sáu ô số ở đầu màn cho biết còn mấy đơn cần xử lý, chờ trả tiền, cần phân công, khách tự lấy, đang giao, đã giao; bấm ô nào chỉ còn đơn đó. | Đơn hàng Madeleine: sáu ô số nghĩa là gì
Sửa: Gộp chuyến, Xếp tuyến, In phiếu, Đối soát COD nằm trong nút Giao nhiều đơn. | Đơn hàng Madeleine: giao nhiều đơn cùng lúc
Sửa: Gõ tên, số điện thoại hoặc mã ở ô tìm thì ra cả đơn ngày khác, ghi rõ ngày. Bảng phân công ghi đúng khách, giờ, địa chỉ của đơn đang chọn. Dòng đơn hiện đủ địa chỉ và ghi chú của khách. | Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn
Mới: Đơn tự nhắc khi sắp tới giờ mà chưa có người giao, khi khách đổi giờ, địa chỉ, món sau lúc phân công, khi hai khách trùng tên. Hai người cùng phân công một đơn thì màn hỏi lại. | Đơn hàng Madeleine: dấu nhắc để không nhầm đơn
Mới: Khách tới lấy thì màn hiện món, lời chúc, bốn số cuối để đối chiếu. Trước khi bánh rời tiệm có nút Kiểm hộp để tích từng món và chụp ảnh. | Đơn hàng Madeleine: dấu nhắc để không nhầm đơn
Việc Sales / Quầy: Đơn có dấu Đổi sau khi phân công thì báo người giao rồi bấm Đã báo người giao. Khách tới lấy bánh thì hỏi bốn số cuối trước khi trao. | Đơn hàng Madeleine: dấu nhắc để không nhầm đơn
Việc Sales / Quầy: Mở Bán hàng, ô Đơn hàng để phân công và theo dõi giao hàng, không cần mở Vận đơn nữa. Nhân viên giao hàng vẫn dùng màn Vận đơn như cũ. | Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn

## v1096
- Web nhận bánh ổ đặt trước tới tháng sau: ngày cuối và số bánh mỗi ngày
- Tab Đặt bánh trước: ngày mai theo phiếu, ngày kia theo Đủ decor
- Bảng Kiểm bánh: ba ô Web nhận, ngày kia theo BTP sẵn
- Bảng Kiểm bánh giao diện mới: Tại quầy, Web nhận, Tủ bán thành phẩm
Mới: Khách đặt bánh ổ trên web cho tháng 1 được rồi, tới hết 31/01/2027. Từ ngày thứ tư mỗi cỡ bánh tối đa 5 bánh một ngày. | Web nhận bánh ổ đặt trước tới tháng sau: ngày cuối và số bánh mỗi ngày
Mới: Màn Kiểm bánh có dòng [[Web nhận đặt trước tới]], bấm [[Đổi]] để sửa ngày cuối và số bánh mỗi ngày. | Web nhận bánh ổ đặt trước tới tháng sau: ngày cuối và số bánh mỗi ngày
Việc Bếp / Kho: Giữ ô BTP sẵn đúng số trong tủ. Bánh nào mọi cỡ đều 0 thì web không nhận ngày xa cho bánh đó. | Web nhận bánh ổ đặt trước tới tháng sau: ngày cuối và số bánh mỗi ngày
Việc Sales / Quầy: Ngày nào nhiều đơn quá thì nhờ quản lý hoặc bếp trưởng bấm [[Đổi]] để hạ số bánh mỗi ngày. | Web nhận bánh ổ đặt trước tới tháng sau: ngày cuối và số bánh mỗi ngày

## v1095
- In thành bộ theo bánh
Mới: In giấy cho bếp có chip [[Theo bánh]]: mỗi bánh một bộ, mọi size chung một bộ, bên trong có phần ráp bánh và công thức từng bán thành phẩm của bánh đó. | In thành bộ theo bánh
Mới: Bán thành phẩm từ 2 bánh cùng dùng nằm ở bộ Dùng chung, cân một lần. Bếp Pastry, Bếp Baker mỗi bếp một xấp riêng. | In thành bộ theo bánh
Việc Bếp / Kho: Tối in giấy cho ngày mai thì chọn [[Theo bánh]], chọn bếp, bấm [[Chọn tất cả]] rồi in, khỏi xếp lại từng tờ. | In thành bộ theo bánh

## v1094
- Tìm mã hàng trong ô chọn: gõ vài chữ đầu
- Gom mã theo hãng về một mã chung
Mới: Gõ tên hãng vào ô tìm món thì ra món, dù tên món không ghi hãng. Ví dụ gõ Pauls ra Whipping cream. | Tìm mã hàng trong ô chọn: gõ vài chữ đầu
Việc Kế toán / Thu mua: Mua thêm hãng mới cho một mã thì ghi hãng vào ô Thương hiệu, từ đó gõ tên hãng là tìm ra mã. | Tìm mã hàng trong ô chọn: gõ vài chữ đầu

## v1093
- Khách mở link của đơn: thanh toán và trạng thái đơn hàng
- Madeleine: lên đơn và gửi QR thanh toán
- Madeleine: gửi link trả thẻ cho đơn
- Madeleine: xem lại đơn đã đặt và tiền của đơn
- Madeleine: tin tự động gửi khách và mời đánh giá Google
- Madeleine: khách chờ tiếp theo, gõ / ra câu mẫu
- Madeleine: gửi ảnh, video, báo giá cho khách
- Madeleine: trợ lý báo vì sao chờ duyệt, hỏi anh hay chị, gửi thẻ món
Mới: Gửi ảnh, video, tài liệu (báo giá) cho khách ngay ở ô nhập tin. Ảnh tự nén, tự đổi tên, app xoá sau 30 ngày, khách vẫn xem được. | Madeleine: gửi ảnh, video, báo giá cho khách
Mới: Mỗi đơn một link. Chưa trả thì là mã QR đếm ngược 24 giờ, trả xong thành trang trạng thái, có nút theo dõi tài xế. | Khách mở link của đơn: thanh toán và trạng thái đơn hàng
Mới: Đơn mã VGB trả được Thẻ qua link. Khách trả xong đơn tự thành Đã trả tiền. | Madeleine: gửi link trả thẻ cho đơn
Mới: Khách bấm Trả lời một tin cũ thì app hiện khung ghi tin đó, có ảnh nhỏ, bấm là nhảy tới tin gốc. | Madeleine: khách chờ tiếp theo, gõ / ra câu mẫu
Mới: Trên máy tính khung chat ở giữa rộng ra theo màn hình, vùng tin nhắn nền giấy vàng cho dễ phân biệt và đỡ mỏi mắt. | Madeleine: trả lời tin Facebook, Instagram, Zalo, WhatsApp
Sửa: 13 tin máy gửi khách viết trang trọng hơn. | Madeleine: tin tự động gửi khách và mời đánh giá Google
Sửa: Bấm vào ảnh trong khung chat thì phóng to, bấm tiếp vào chỗ cần đọc thì to thêm. Hết chữ [Ảnh] thừa dưới ảnh. | Madeleine: gửi ảnh, video, báo giá cho khách
Sửa: Máy thôi tự hỏi khách là anh hay chị, tự gọi theo cách Sales đang gọi; chưa rõ thì ghi Quý khách. | Madeleine: trợ lý báo vì sao chờ duyệt, hỏi anh hay chị, gửi thẻ món
Sửa: Tin máy gửi cho khách hiện ngay trên khung chat, link trong tin bấm mở được. | Madeleine: xem lại đơn đã đặt và tiền của đơn

## v1092
- In giấy cho bếp
- Ảnh món trong app tự theo ảnh bìa trên web
Mới: In phiếu cân mẻ không còn tự kèm tờ trống. Chọn món nào in đúng món đó; cần tờ trống thì chọn số tờ ở cuối danh sách. | In giấy cho bếp
Mới: Danh sách món in phiếu cân mẻ có nút [[Chọn tất cả]] và [[Bỏ chọn tất cả]], đang tìm thì chỉ áp cho món tìm thấy. | In giấy cho bếp
Mới: Cuối danh sách chọn món hiện tên các món trên phiếu Yêu cầu sản xuất chưa có công thức. | In giấy cho bếp
Mới: Tờ Danh mục nguyên liệu mỗi nguyên liệu một dòng mã chung, không còn dòng riêng cho từng hãng (bơ lạt, whipping cream...). | In giấy cho bếp
Việc Bếp / Kho: In lại tờ Danh mục nguyên liệu dán ở bàn cân, bỏ tờ cũ còn mã theo hãng. | In giấy cho bếp
Việc Bếp / Kho: Món mới chưa có công thức mà cần giấy để ghi thì bấm chọn số tờ trống trước khi in, máy không tự kèm nữa. | In giấy cho bếp
Sửa: Đổi ảnh bìa ở thẻ Bánh là ảnh món trong app đổi theo cho mọi size, không còn cảnh web đúng mà app sai như bánh Hannari. | Ảnh món trong app tự theo ảnh bìa trên web
Việc Marketing: Muốn đổi ảnh bánh thì chỉ sửa ở thẻ Bánh của trình biên tập web, tấm đầu tiên là ảnh bìa. | Ảnh món trong app tự theo ảnh bìa trên web

## v1091
- Nhận bánh và in tem hộp bánh
- Nhận bánh: tồn đầu, sửa số đã nhận, chốt sổ
- Khai máy in tem hộp bánh
- In tem cho mẻ bánh
Mới: Đếm bánh xong bấm Đã nhận, in tem: máy vừa ghi sổ vừa in tem hộp có ngày đóng gói, nên dùng trước, mã vạch. | Nhận bánh và in tem hộp bánh

## v1089
- Mã bánh sỉ gộp về mã bánh lẻ
Sửa: Mã bánh sỉ mang tên quán gộp về mã bánh lẻ; giá cũ của từng quán thành giá hợp đồng trên mã lẻ. | Mã bánh sỉ gộp về mã bánh lẻ
Mới: Tạo đơn cho quán sỉ tự tính giá của quán, dòng món ghi Giá sỉ của quán. | Mã bánh sỉ gộp về mã bánh lẻ
Việc Sales / Quầy: Quán sỉ nhắn đặt thì lên đơn bằng món lẻ trong Tạo đơn, xem dòng món có chữ Giá sỉ của quán. | Mã bánh sỉ gộp về mã bánh lẻ
Việc Bếp / Kho: Bánh sỉ làm theo công thức bánh lẻ cùng tên; Kiểm bánh không còn dòng mã sỉ riêng. | Mã bánh sỉ gộp về mã bánh lẻ

## v1088
- Thông báo khi nhân viên vào ca, ra ca
Sửa: Thông báo vào ca, ra ca có tên nhân viên ở đầu, không còn bị cắt; giờ và bộ phận nằm dòng dưới. | Thông báo khi nhân viên vào ca, ra ca

## v1087
- Gõ số trong app: dấu ngăn cách hàng nghìn và số lẻ
Sửa: Mọi ô điền số tự có dấu ngăn cách khi gõ, 26500 hiện 26.500; số lẻ dùng dấu phẩy. | Gõ số trong app: dấu ngăn cách hàng nghìn và số lẻ

## v1086
- Điều chỉnh công thức đang dùng
Mới: Công thức có nguyên liệu đã ngừng dùng vẫn điều chỉnh được, máy đổi sang món thay đã khai. Ghi sổ xong, các bánh dùng công thức đó tự theo bản mới. | Điều chỉnh công thức đang dùng

## v1085
- Bếp đếm 10 món mỗi sáng: Đếm hôm nay
- Ghi sổ phiếu kiểm kê và chọn lý do chênh lệch
Mới: Kho tổng 307 cũng có phiếu Đếm hôm nay 10 món mỗi sáng, bộ phận Kho mở ở màn Kiểm kê. | Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Mới: Phiếu Đếm hôm nay bấm [[Chốt phiếu]] là vào sổ kho luôn, không chờ kế toán duyệt. | Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Việc Bếp / Kho: Đếm xong xem lại đơn vị (gram hay kg) rồi bấm Chốt phiếu, tồn trên máy đổi ngay lúc đó. | Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Việc Kế toán / Thu mua: Không phải duyệt phiếu Đếm hôm nay nữa. Chỉ xử phiếu máy báo chưa vào sổ được và phiếu kiểm kê lập tay. | Ghi sổ phiếu kiểm kê và chọn lý do chênh lệch

## v1084
- Web đặt bánh: dĩa, nĩa tặng kèm thành món trên đơn
Mới: Biên nhận của khách trên web hiện ảnh dĩa giấy, nĩa gỗ và phụ kiện mua thêm, mỗi món một dòng. Bảng xem đơn ở Quản lý đơn hàng đặt trước cũng hiện ảnh từng món. | Web đặt bánh: dĩa, nĩa tặng kèm thành món trên đơn

## v1082
- Madeleine: tên người đặt tự điền kèm cách xưng hô
- Madeleine: tin nhắn Zalo cá nhân của tiệm
- Madeleine: gửi menu bánh đang có hôm nay
- Madeleine: xem lại đơn đã đặt và tiền của đơn
- Madeleine: đơn Tạm giữ bánh cho khách
- Khách mở link của đơn: thanh toán và trạng thái đơn hàng
- Madeleine: lên đơn và gửi QR thanh toán
- Madeleine: tin tự động gửi khách và mời đánh giá Google
Mới: Khách chưa chốt thì bấm Giữ tạm để giữ bánh trên Kiểm bánh; khách chốt thì bấm Xác nhận đơn. | Madeleine: đơn Tạm giữ bánh cho khách
Mới: Đơn của khách nằm đầu tab Thông tin, có ảnh bánh, ngày nhận, nút Gửi xác nhận. | Madeleine: xem lại đơn đã đặt và tiền của đơn
Mới: Tin Xác nhận đơn kèm luôn link thanh toán ngắn, khách mở ra thấy món, mã QR, app ngân hàng. | Khách mở link của đơn: thanh toán và trạng thái đơn hàng
Sửa: Thẻ Tạo đơn tự điền tên người đặt kèm Anh, Chị. | Madeleine: tên người đặt tự điền kèm cách xưng hô
Sửa: Đơn chốt từ chat tự vào cột Đã đặt của Kiểm bánh, khỏi trừ tay. | Madeleine: đơn Tạm giữ bánh cho khách
Mới: Khách hỏi còn bánh gì thì bấm Gửi menu, máy soạn sẵn tên, cỡ, giá bánh đang có theo Kiểm bánh. | Madeleine: gửi menu bánh đang có hôm nay
Sửa: Gửi tin Facebook, Instagram nhanh hơn, tin khách mới hiện sau khoảng 3 giây, mở thông tin khách nhanh hơn. | Madeleine: xem lại đơn đã đặt và tiền của đơn
Mới: Nhóm chat trên Zalo của tiệm vào app, có tên từng người nhắn. | Madeleine: tin nhắn Zalo cá nhân của tiệm
Việc Sales / Quầy: Nhóm nội bộ hiện lên thì bấm Việc khác, Không phải khách một lần. | Madeleine: tin nhắn Zalo cá nhân của tiệm

## v1080
- Madeleine: tên, ảnh, giới tính, ngày sinh của khách
Sửa: Khách mới nhắn qua Facebook hiện lại tên và ảnh thật, không còn "Khách Facebook". Tên hiện sau khoảng một tới hai phút. | Madeleine: tên, ảnh, giới tính, ngày sinh của khách

## v1079
- Thông báo khi nhân viên vào ca, ra ca
Mới: Nhân viên bấm Vào ca, Ra ca là điện thoại giám đốc và người phụ trách bộ phận báo ngay: tên, giờ, bộ phận, ca, điểm chấm công. | Thông báo khi nhân viên vào ca, ra ca
Việc Sales / Quầy: Người phụ trách bộ phận, điểm làm mở app trên điện thoại, bấm Cho phép ở hộp Bật quyền để nhận thông báo. | Thông báo khi nhân viên vào ca, ra ca
Việc Bếp / Kho: Người phụ trách bộ phận, điểm làm mở app trên điện thoại, bấm Cho phép ở hộp Bật quyền để nhận thông báo. | Thông báo khi nhân viên vào ca, ra ca

## v1077
- Không đổi thao tác: bấm Thêm món ở Tính tiền là bảng món mở ngay, không còn đứng máy vài giây; cuộn xuống thì món hiện tiếp. Các màn danh sách dài khác cũng nhẹ hơn.

## v1076
- Không đổi thao tác: việc chạy nền thôi xoá bộ nhớ đệm của cả hệ thống 8 lần mỗi giờ, nên Kiểm bánh, trang khách và các màn khác ít phải tính lại từ đầu. Tên người vừa đổi hiện sau tối đa 10 phút.

## v1075
- Món trên Grab, ShopeeFood: tắt món hết, mở lại món có bánh
Mới: Màn Kiểm bánh có khối Món trên sàn: báo món còn 1 hoặc hết của từng cửa hàng để tắt trên Grab, ShopeeFood, có bánh lại thì nhắc mở. | Món trên Grab, ShopeeFood: tắt món hết, mở lại món có bánh
Việc Sales / Quầy: Thấy chuông Món trên sàn thì tắt món trong GrabMerchant, Shopee Partner, rồi về Kiểm bánh bấm Đã tắt. | Món trên Grab, ShopeeFood: tắt món hết, mở lại món có bánh

## v1074
- Công thức hộp bánh theo mùa
Mới: Công thức hộp bánh theo mùa ghi được bánh bên trong, bấm [[+ Thêm bánh trong hộp]] là máy điền sẵn theo Định mức. Giá vốn hộp tính đủ cả bánh. | Công thức hộp bánh theo mùa
Việc Bếp / Kho: Lập công thức cho từng bánh con trước, rồi lập công thức hộp Tết ở màn Công thức. | Công thức hộp bánh theo mùa

## v1073
- Xin bếp làm bánh để chụp hình, quay phim
- Bill bếp: Yêu cầu sản xuất tự in ra giấy
- Xuất dùng nội bộ: chụp ảnh, mẫu thử, mời khách, ăn ca
Mới: Phiếu yêu cầu sản xuất có ô Làm bánh để Chụp hình. Bill bếp ghi KHÔNG BÁN, bếp làm xong Marketing nhận tin, phiếu xuất dùng được soạn sẵn. | Xin bếp làm bánh để chụp hình, quay phim
Việc Marketing: Cần bánh chụp hình thì tự lập Phiếu yêu cầu sản xuất, chọn Chụp hình, không nhờ Sales lên đơn. | Xin bếp làm bánh để chụp hình, quay phim
Việc Bếp / Kho: Bill có dải KHÔNG BÁN thì để bánh lại kho thành phẩm cho Marketing. Quản lý kho ghi sổ phiếu đã soạn sẵn ở Xuất dùng nội bộ. | Xin bếp làm bánh để chụp hình, quay phim

## v1072
- Biết khách đã xem tin nhắn của tiệm
Mới: Dưới tin tiệm gửi có chữ "Khách đã xem" với khách nhắn Instagram, WhatsApp, Zalo OA. | Biết khách đã xem tin nhắn của tiệm
- Madeleine: trả lời tin Facebook, Instagram, Zalo, WhatsApp
Sửa: Gõ trả lời khách trên iPhone thì tên khách và hàng nút đầu màn đứng yên, ô trả lời nằm sát bàn phím; chat ít tin thì ô trả lời vẫn sát đáy màn. | Madeleine: trả lời tin Facebook, Instagram, Zalo, WhatsApp

## v1071
- Nhóm Zalo nội bộ bớt tin: tin nào còn báo nhóm
- Tin Zalo Bánh có sẵn hôm nay
- Tin Bánh có sẵn hôm nay gửi khi nào
- Tin Zalo gộp theo giờ và nhật ký cuối ngày
- Tin Zalo máy tự gửi buổi tối và theo nhịp
- Xem lại tin Zalo trong Chuông thông báo
Sửa: Nhóm Zalo nội bộ bớt tin máy: tin chỉ để biết chuyển sang chuông trong app, tin kho gom 10:00 và 16:00. Đơn web vẫn báo từng đơn. | Nhóm Zalo nội bộ bớt tin: tin nào còn báo nhóm
Việc Sales / Quầy: Tin Bánh có sẵn chỉ còn 2 lần mỗi ngày, muốn biết số ngay thì mở màn Kiểm bánh. Bàn đã chuyển khoản, đặt bàn đã xác nhận xem ở chuông. | Nhóm Zalo nội bộ bớt tin: tin nào còn báo nhóm
Việc Bếp / Kho: Nhóm chỉ báo ngay yêu cầu GẤP, yêu cầu khác xem ở chuông và tin tổng 20:30. Phiếu nhập chờ đếm báo gộp 10:00 và 16:00. | Nhóm Zalo nội bộ bớt tin: tin nào còn báo nhóm

## v1070
- Khách Instagram nhắn dở trên Pancake
Sửa: Khách đang nhắn dở trên Pancake mà nhắn tiếp Instagram thì tin vẫn vào Chat tư vấn khách. | Khách Instagram nhắn dở trên Pancake

## v1069
- Xin chuyển nguyên liệu từ kho tổng về bếp
- Tồn tối thiểu: hệ thống soạn sẵn hàng Kho tổng cần mua
Sửa: Phiếu xin chuyển nguyên liệu máy gửi 00:15 chỉ còn món Kho tổng 307 đang có hàng, ghi đúng mã kho đang giữ. Hết dòng xin 1 gram vô lý. | Xin chuyển nguyên liệu từ kho tổng về bếp
Mới: Món kế hoạch cần mà Kho tổng hết thì 06:00 tự vào Gom yêu cầu mua, chip đỏ Kế hoạch thiếu. | Tồn tối thiểu: hệ thống soạn sẵn hàng Kho tổng cần mua
Việc Bếp / Kho: Soạn và ghi sổ theo đúng phiếu máy gửi, món trên phiếu đều là món Kho tổng đang có. | Xin chuyển nguyên liệu từ kho tổng về bếp
Việc Kế toán / Thu mua: Mở Gom yêu cầu mua, chốt món có chip đỏ Kế hoạch thiếu trước. | Tồn tối thiểu: hệ thống soạn sẵn hàng Kho tổng cần mua

## v1067
- Tải bộ hồ sơ chứng từ của tháng để sao lưu
Mới: Báo cáo có Bộ hồ sơ chứng từ: chọn tháng rồi tải mọi hoá đơn, báo giá, uỷ nhiệm chi, đã đặt tên và xếp thư mục sẵn. | Tải bộ hồ sơ chứng từ của tháng để sao lưu
Việc Kế toán / Thu mua: Đầu mỗi tháng, kế toán trưởng vào Báo cáo, Bộ hồ sơ chứng từ, tải bộ của tháng trước rồi chép vào nơi sao lưu. | Tải bộ hồ sơ chứng từ của tháng để sao lưu

## v1066
- Madeleine: tin nhắn Zalo cá nhân của tiệm
Mới: Khách nhắn Zalo cá nhân của tiệm cũng vào Chat tư vấn khách, trả lời ngay trong app. Nhóm chat và nhân viên không đưa vào. | Madeleine: tin nhắn Zalo cá nhân của tiệm
Việc Sales / Quầy: Khách nhắn Zalo riêng của mình thì mời khách nhắn qua số Zalo của tiệm. Người không mua bánh thì bấm Việc khác, Không phải khách. | Madeleine: tin nhắn Zalo cá nhân của tiệm

## v1064
- Không đổi thao tác: email mã đăng nhập Cổng nhà cung cấp mang banner "Đăng nhập cổng nhà cung cấp", email trả lời đơn mua mang banner "Đơn mua hàng"; tổng hoá đơn chưa trả cộng đủ khi nhà cung cấp có trên 1.000 hoá đơn

## v1063
- Không đổi thao tác: Bốn số lãi được lưu bền, giám đốc mở màn thấy số ngay, không còn lúc phải chờ máy tính lại

## v1062
- Sức khoẻ hệ thống trên Hôm nay của giám đốc
Sửa: Sức khoẻ hệ thống nói rõ từng lỗi là chuyện gì, lần gần nhất lúc nào, ai cần làm gì; thôi đếm tin tiến độ là lỗi. | Sức khoẻ hệ thống trên Hôm nay của giám đốc
Sửa: Lưu bộ phận nhân viên không còn báo lỗi khi có người chưa nối hồ sơ nhân viên. | Sức khoẻ hệ thống trên Hôm nay của giám đốc

## v1061
- Nhà cung cấp nhận đơn, xin đổi ngày, báo thiếu món trên Cổng nhà cung cấp
- Đối chiếu công nợ với nhà cung cấp qua link
- Duyệt người nhận mã xác nhận công nợ của nhà cung cấp
- Quà 100.000 cho nhà cung cấp đăng nhập lần đầu
- Nhà cung cấp báo lệch công nợ: xem và trả lời
Mới: Nhà cung cấp xem đơn mua, nhận đơn, xin đổi ngày giao, báo thiếu món, xem tiền đã trả và báo lịch nghỉ trên Cổng nhà cung cấp. | Nhà cung cấp nhận đơn, xin đổi ngày, báo thiếu món trên Cổng nhà cung cấp
Mới: Cổng nhà cung cấp bắt buộc đăng nhập bằng email và mã 6 số, có link cũng không xem được số. | Đối chiếu công nợ với nhà cung cấp qua link
Mới: Nhà cung cấp đính kèm biên bản đối chiếu PDF ngay khi báo chênh lệch, và thấy sẵn nút xác nhận kèm ngày bấm được. | Nhà cung cấp báo lệch công nợ: xem và trả lời
Việc Kế toán / Thu mua: Đơn có nhãn Cần trả lời nhà cung cấp thì mở ra bấm Đồng ý hoặc Không đồng ý. | Nhà cung cấp nhận đơn, xin đổi ngày, báo thiếu món trên Cổng nhà cung cấp

## v1060
- Madeleine: khách nhắn nhiều kênh chung một khung chat
- Madeleine: khách chờ tiếp theo, gõ / ra câu mẫu
- Madeleine: lên đơn và gửi QR thanh toán
- Madeleine: tin tự động gửi khách và mời đánh giá Google

## v1059
- Bật thông báo trên điện thoại
- Madeleine: báo Sales khi khách nhắn, gửi lại tin hỏng, tự xếp loại
- Madeleine: công ty hay xuất hoá đơn của khách

## v1058
- Soạn đơn mua từ báo giá
- Thuế suất và dòng thuế trên đơn mua
- Hồ sơ của đơn hàng và tên tệp
Mới: Thả báo giá vào Đơn mua hàng, hệ thống soạn sẵn đơn nháp. | Soạn đơn mua từ báo giá
Mới: Đơn mua nào cũng có dòng thuế, chọn được Không chịu thuế (KCT) và mỗi món một mức. | Thuế suất và dòng thuế trên đơn mua
Mới: Tệp gắn vào chứng từ ở mọi màn được tự đặt tên theo mã chứng từ, loại giấy, đối tác. Đơn mua có khối Hồ sơ của đơn hàng. | Hồ sơ của đơn hàng và tên tệp
Việc Thu mua: Đơn nháp tô vàng ở dòng thuế thì bấm Đổi và chọn thuế suất trước khi xác nhận. | Thuế suất và dòng thuế trên đơn mua

## v1057
- Hết ca: hỏi về hay còn làm tiếp, điện thoại nhắc Ra ca
- Làm thêm, nghỉ giữa ca, quên bấm: màn Chấm công hỏi một câu
Mới: Từ lúc hết ca, bấm Ra ca thì màn hỏi "Bạn về bây giờ hay còn làm tiếp?". Chọn Còn làm tiếp thì không ghi gì, không phải ra ca rồi vào ca mới. | Hết ca: hỏi về hay còn làm tiếp, điện thoại nhắc Ra ca
Mới: Điện thoại đã bật thông báo thì hết ca tự nhắc, bấm vào là mở đúng câu hỏi Ra ca. | Hết ca: hỏi về hay còn làm tiếp, điện thoại nhắc Ra ca
Sửa: Link trong tin Zalo và thông báo của Nhân sự mở đúng màn, không còn báo Không tìm thấy trang. | Hết ca: hỏi về hay còn làm tiếp, điện thoại nhắc Ra ca
Sửa: Không còn chỗ chọn lại giờ đến, giờ về. Giờ công chỉ lấy từ lúc bấm Vào ca, Ra ca. | Làm thêm, nghỉ giữa ca, quên bấm: màn Chấm công hỏi một câu
Việc mọi bộ phận: Mở app trên điện thoại, bấm Cho phép ở hộp Bật quyền cho điện thoại này để được nhắc Ra ca. | Hết ca: hỏi về hay còn làm tiếp, điện thoại nhắc Ra ca

## v1056
- Giao dư nhiều: phần dư chờ Thu mua duyệt
- Nhà cung cấp giao dư hoặc báo không giao nữa
- Chụp phiếu giao hàng, máy điền sẵn số
- Duyệt phần nhà cung cấp giao dư
- Hoá đơn lệch hàng đã nhận: xem tin buổi sáng
- Máy tự nối phiếu nhập với hoá đơn mua
Mới: Nhà cung cấp giao dư thì Kho gõ đúng số đếm được, không bị chặn. Phần dư máy soạn sẵn đơn và phiếu nhập, Thu mua bấm một nút. | Duyệt phần nhà cung cấp giao dư
Mới: Chụp phiếu giao hàng, máy đọc và điền sẵn số từng món. | Chụp phiếu giao hàng, máy điền sẵn số
Mới: Hoá đơn mua khớp với phiếu nhập thì máy tự nối, Kế toán chỉ kiểm rồi ghi sổ. | Máy tự nối phiếu nhập với hoá đơn mua
Sửa: Phiếu nhập kho cũ hơn 60 ngày vẫn hiện để nối với hoá đơn. | Máy tự nối phiếu nhập với hoá đơn mua
Việc Bếp / Kho: Đếm được bao nhiêu gõ bấy nhiêu. Phần dư máy báo chờ duyệt thì để riêng, chưa dùng. | Giao dư nhiều: phần dư chờ Thu mua duyệt
Việc Kế toán / Thu mua: Thu mua mở tin "Nhà cung cấp giao dư, chờ duyệt", bấm Nhập kho phần dư hoặc Trả nhà cung cấp. | Duyệt phần nhà cung cấp giao dư

## v1055
- Làm báo giá cho khách doanh nghiệp
- Báo giá, hợp đồng: máy tự tính thuế 8% hay 10% theo ngày giao bánh
- Đổi thuế 8% sang 10% và ký hiệu hoá đơn sang năm mới
Mới: Báo giá có ô Ngày giao bánh, máy tự tính thuế 8% hay 10% theo ngày này. Lên hợp đồng, máy tính lại theo ngày sự kiện. | Báo giá, hợp đồng: máy tự tính thuế 8% hay 10% theo ngày giao bánh
Sửa: Khối nhập món trên báo giá xếp thẳng cột, nhãn sát ô, thành tiền có dòng riêng, nút ở đáy gọn còn hai hàng. | Làm báo giá cho khách doanh nghiệp
Việc Sales / Quầy: Lập báo giá thì chọn Ngày giao bánh. Không cần tự chọn 8% hay 10% nữa. | Báo giá, hợp đồng: máy tự tính thuế 8% hay 10% theo ngày giao bánh

## v1054
- Thuế trên đơn mua khi 8% đổi thành 10%
- Gom yêu cầu mua thành đơn mua
Mới: Đơn mua cần hàng từ 01/01/2027 hệ thống tự tính thuế 10%, cần hàng tới hết 31/12/2026 giữ 8%. Phiếu nhập kho, bản in Đơn đặt hàng và số tạm tính ở Gom yêu cầu mua đổi cùng cách. | Thuế trên đơn mua khi 8% đổi thành 10%
Việc Kế toán / Thu mua: Không sửa mẫu thuế của món, không tự sửa số thuế trên đơn. Hoá đơn mua vẫn ghi đúng số thuế trên hoá đơn của nhà cung cấp. | Thuế trên đơn mua khi 8% đổi thành 10%

## v1053
- Không đổi thao tác: mở trang chủ, số trên chuông và số ở ô Việc cần làm lấy chung một lượt nên máy chủ nhẹ hơn; tìm hoá đơn theo mã đơn và mã tham chiếu nhanh hơn

## v1052
- Không đổi thao tác: chuẩn bị cho đợt cập nhật bản nền Frappe, ERPNext, nhận hàng, hoàn tất lệnh và mẫu tin Zalo chạy như cũ trên cả hai bản.

## v1051
- Không đổi thao tác: gõ tiếng Việt (telex) ở ô tìm không còn đứt chữ, bàn phím điện thoại không còn giật khi danh sách đang tải.

## v1050
- In giấy cho bếp
Mới: Phiếu cân mẻ in sẵn có luôn số mẻ ra của công thức trong ô ★, nhìn là so được với số cân thật. | In giấy cho bếp
Việc Bếp / Kho: Vẫn chỉ ghi số cân thật vào ô ★ như trước, không ghi thêm gì. | In giấy cho bếp

## v1049
- In giấy cho bếp
Sửa: Giấy in cho bếp và màn Hướng dẫn chế biến ghi nguyên liệu đúng tên đang dùng trong danh mục, không còn in tên cũ của bán thành phẩm đã đổi tên. | In giấy cho bếp
Việc Bếp / Kho: In lại tờ Hướng dẫn chế biến và phiếu cân mẻ, bỏ các tờ in trước bản này. | In giấy cho bếp

## v1048
- Không đổi thao tác: bấm Thêm món ở Tính tiền là bảng Chọn món mở ngay, không còn chờ máy chủ; số còn lại và combo tự hiện thêm sau giây lát. Ảnh món trong bảng dùng bản nhỏ máy tự làm mỗi 30 phút, món vừa đổi ảnh thì tạm hiện ảnh gốc. Tab Kiểm bánh đang ẩn thì ngừng hỏi máy chủ, mở lại là tải số mới. Gán người giao, Giao xong, Lưu chữ ký không còn phải chờ lượt kéo đơn 5 phút

## v1047
- Nối sao kê cho khoản hoàn cọc khách
Mới: Kế toán chọn tài khoản cá nhân Giám đốc ngay trên Phiếu hoàn cọc, không cần vào Cài đặt. | Nối sao kê cho khoản hoàn cọc khách
Việc Kế toán / Thu mua: Mở Phiếu hoàn cọc, bấm Nối sao kê, lần đầu chọn tài khoản cá nhân Giám đốc rồi chọn các lệnh đã chuyển. | Nối sao kê cho khoản hoàn cọc khách

## v1046
- Bốn số lãi trên Hôm nay của giám đốc
- Chip trên Bốn số lãi nghĩa là gì
- Xem food cost, prime cost và tỉ lệ hao hụt
Mới: Hôm nay của giám đốc có Bốn số lãi: theo món, theo kênh, lương trên doanh thu, tiền đủ chi mấy tuần. Số chưa chắc ghi rõ thiếu gì. | Bốn số lãi trên Hôm nay của giám đốc
Mới: Prime cost đã gồm lương trả qua đơn vị thuê ngoài, tính vào đúng tháng lương. Trước đây chi phí nhân viên ra 0. | Xem food cost, prime cost và tỉ lệ hao hụt

## v1045
- Đơn cũ quá hẹn: Huỷ phần chưa giao hoặc Hẹn lại ngày giao
Mới: Huỷ phần chưa giao của đơn mua thì chọn luôn được Mua lại phần thiếu, món vào ngay Gom yêu cầu mua, khỏi lập phiếu xin mới. | Đơn cũ quá hẹn: Huỷ phần chưa giao hoặc Hẹn lại ngày giao
Việc Kế toán / Thu mua: Dọn đơn cũ, hoặc bộ phận đã xin lại rồi, thì chọn Huỷ, không mua lại để khỏi mua trùng. | Đơn cũ quá hẹn: Huỷ phần chưa giao hoặc Hẹn lại ngày giao

## v1043
- Hộp quà Tết trên web: tên hộp và lịch nhận
Mới: Máy tự đếm những đơn đặt hộp Tết đầu tiên và ghi Tặng khăn bandana vào ghi chú đơn. Đủ 150 đơn hoặc hết hạn thì web tự bỏ câu nhắc quà. | Hộp quà Tết trên web: tên hộp và lịch nhận
Sửa: Hộp Tết trên web tên là Hộp bánh dứa Tết 2027 "Eau de Mùi", dòng lịch nhận ghi đúng tên hộp, không còn ghi Panettone. | Hộp quà Tết trên web: tên hộp và lịch nhận
Sửa: Bánh mùa trước có đơn giao rơi vào mùa mới không còn tự hiện trên web. | Hộp quà Tết trên web: tên hộp và lịch nhận
Việc Sales / Quầy: Đơn có dòng Tặng khăn bandana thì bỏ khăn vào túi. Không gõ thêm dòng này bằng tay. | Hộp quà Tết trên web: tên hộp và lịch nhận

## v1042
- Không đổi thao tác: phiếu Thanh toán nội bộ chỉ đổi trạng thái bằng các nút Gửi duyệt, Duyệt, Trả lại, Huỷ như trước giờ; máy chặn việc tự đổi trạng thái hoặc số tiền sau khi gửi mà không qua các nút đó

## v1041
- Máy đọc bill và duyệt gộp phiếu thanh toán nội bộ
- Thưởng nhân viên cộng vào kỳ lương
- Khoá kỳ tự động và gửi tệp tính lương
Mới: Đính ảnh bill vào Đề nghị chi, máy đọc và điền sẵn nội dung, số tiền, phân loại, loại chứng từ vào ô còn trống. | Máy đọc bill và duyệt gộp phiếu thanh toán nội bộ
Mới: Phiếu máy soát đạt được duyệt một lần cho cả nhóm. Phiếu còn lại ghi rõ vì sao cần xem. | Máy đọc bill và duyệt gộp phiếu thanh toán nội bộ
Mới: Loại Thưởng nhân viên: một phiếu cho nhiều người, giám đốc duyệt một lần, tiền cộng vào kỳ lương. | Thưởng nhân viên cộng vào kỳ lương
Việc Kế toán / Thu mua: Bấm Duyệt gộp cho phiếu máy soát đạt, chỉ mở từng phiếu có chữ Cần xem. Thưởng sự kiện lập bằng loại Thưởng nhân viên, không lập nhiều phiếu 500.000 đ nữa. | Máy đọc bill và duyệt gộp phiếu thanh toán nội bộ

## v1040
- Nhiều phiếu thanh toán nội bộ dùng chung một ảnh chứng từ
Mới: Phiếu thanh toán nội bộ đính ảnh giống phiếu khác mở, duyệt, trả lại, huỷ được bình thường, không còn báo "Biên nhận không tồn tại hoặc thuộc chứng từ khác". | Nhiều phiếu thanh toán nội bộ dùng chung một ảnh chứng từ
Mới: Trong phiếu có mục Phiếu khác dùng cùng ảnh, bấm vào từng phiếu để so trước khi duyệt, tránh chi hai lần. | Nhiều phiếu thanh toán nội bộ dùng chung một ảnh chứng từ
Việc Kế toán / Thu mua: Phiếu có mục Phiếu khác dùng cùng ảnh thì so nội dung, số tiền rồi mới duyệt; phiếu lập trùng thì trả lại hoặc nhờ giám đốc huỷ. | Nhiều phiếu thanh toán nội bộ dùng chung một ảnh chứng từ


## v1038
- In giấy cho bếp
- In phiếu cân mẻ thành phẩm
Mới: Phiếu cân mẻ in sẵn công thức in được cả thành phẩm: bấm + Thành phẩm, chọn bánh. Tờ in mở sẵn ruột bánh, bánh khuôn ra tới nguyên liệu và bán thành phẩm cần cân. | In phiếu cân mẻ thành phẩm
Mới: Máy soạn từ Yêu cầu sản xuất có thêm chip Thành phẩm: bánh trên phiếu của ngày hiện sẵn, chạm bánh nào in tờ bánh đó. | In phiếu cân mẻ thành phẩm
Mới: Phiếu thành phẩm có dải đen THÀNH PHẨM và gờ đen bên trái, nhìn xa là phân biệt được với phiếu bán thành phẩm. | In phiếu cân mẻ thành phẩm
Mới: Máy soạn thêm Sổ lệnh sản xuất có sẵn mã, tên, số bánh trên phiếu Yêu cầu sản xuất, mỗi bếp một tờ. Có thêm Danh mục thành phẩm để chép mã. | In phiếu cân mẻ thành phẩm
Việc Bếp / Kho: Tờ thành phẩm chỉ ghi nguyên liệu cân thật và số cái làm lần đó. Số bánh làm ra vẫn ghi Sổ lệnh sản xuất như cũ. | In phiếu cân mẻ thành phẩm

## v1037
- Lên đơn bánh công ty làm từ món có sẵn (cắt nhỏ, đổi cỡ, in logo)
- Việc các bộ phận trên đơn event
- Thu tiền đơn event bằng mọi cách trả
- Ghi sổ tiền khách trả cho đơn event
- Lên đơn event, tea break có chi tiết gói
- Xem event sắp tới và khách đổi gì
Mới: Ô Đơn event đổi tên Đơn event, bánh công ty. Bánh sỉ cắt nhỏ, đổi cỡ lên bằng Làm từ món có sẵn: chọn bánh gốc, cỡ, hộp; máy tính giá vốn, nguyên liệu. | Lên đơn bánh công ty làm từ món có sẵn (cắt nhỏ, đổi cỡ, in logo)
Mới: Đơn event có khối Việc các bộ phận: Thu mua, Kế toán, Marketing, Bếp bấm xong phần mình ngay trên đơn, khách đổi phần nào thì mở lại phần đó. | Việc các bộ phận trên đơn event
Mới: Đơn event thu tiền được bằng QR, tiền mặt, quẹt thẻ; khối Thanh toán hiện đã ghi sổ, chờ kế toán, còn phải thu. | Thu tiền đơn event bằng mọi cách trả
Việc Sales / Quầy: Khách trả tiền đơn event thì bấm Ghi khách đã trả trên đơn, không nhắn nhóm Zalo. | Thu tiền đơn event bằng mọi cách trả
Việc Kế toán / Thu mua: Mở Việc cần làm, dòng Đơn event: Thu mua bấm Đủ hàng; Kế toán bấm Đã kiểm và Ghi sổ phiếu thu. | Việc các bộ phận trên đơn event
Việc Marketing: Đơn có in logo, thiệp thì bấm Giao brief thiết kế trên đơn. | Việc các bộ phận trên đơn event

## v1036
- Tồn tối thiểu: hệ thống soạn sẵn hàng Kho tổng cần mua
- Từ chối yêu cầu mua, trả lại món từ chối nhầm
- Gom yêu cầu mua thành đơn mua
- Tạo phiếu yêu cầu mua hàng
- Cài đặt tự động hoá: việc máy soạn sẵn
Mới: Nguyên liệu ở Kho tổng xuống dưới tồn tối thiểu thì mỗi sáng tự vào Gom yêu cầu mua, Thu mua chỉ xem số rồi Chốt đơn. | Tồn tối thiểu: hệ thống soạn sẵn hàng Kho tổng cần mua
Mới: Đầu màn Gom yêu cầu mua có giá trị nguyên liệu ở Kho tổng so với trần tiền. Vượt trần thì hoãn món chưa gấp. | Tồn tối thiểu: hệ thống soạn sẵn hàng Kho tổng cần mua
Mới: Màn Duyệt yêu cầu mua gộp vào Gom yêu cầu mua. Chốt đơn là duyệt, từ chối kèm lý do ngay tại món. | Từ chối yêu cầu mua, trả lại món từ chối nhầm
Mới: Xin mua món Kho tổng còn đủ thì hệ thống đề nghị xin chuyển kho, không phải chờ mua. | Tạo phiếu yêu cầu mua hàng
Việc Kế toán / Thu mua: Mỗi sáng mở Gom yêu cầu mua, chốt món có chip Dưới tồn tối thiểu. Không mua thì bấm Từ chối, chọn lý do. | Tồn tối thiểu: hệ thống soạn sẵn hàng Kho tổng cần mua
Việc Bếp / Kho: Món hay dùng không cần xin mua nữa. Chỉ xin món ít dùng hoặc cần nhiều hơn mọi khi. | Tạo phiếu yêu cầu mua hàng

## v1035
- Chuyển tiền trước, giám đốc duyệt sau: máy tự ghi nhận đã thanh toán
- Tin Zalo hồ sơ thanh toán tới đúng người
- Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường
- Đơn mua để giá 0 đ: hệ thống điền giá lần mua trước
Mới: Giám đốc đã duyệt mà còn thiếu uỷ nhiệm chi thì đính xong hệ thống tự ghi nhận Đã thanh toán khi sao kê khớp. | Chuyển tiền trước, giám đốc duyệt sau: máy tự ghi nhận đã thanh toán
Mới: Giám đốc nhận một tin Zalo lúc 17:00 mỗi ngày gộp mọi hồ sơ chờ duyệt, thay cho mỗi hồ sơ một tin. | Tin Zalo hồ sơ thanh toán tới đúng người
Mới: Dòng đơn mua để giá 0 đ được điền giá tạm theo lần mua trước. | Đơn mua để giá 0 đ: hệ thống điền giá lần mua trước
Việc Kế toán / Thu mua: Hồ sơ đã duyệt còn thiếu uỷ nhiệm chi thì chỉ cần đính, không phải bấm Ghi nhận đã thanh toán nếu hệ thống báo đã ghi nhận. | Chuyển tiền trước, giám đốc duyệt sau: máy tự ghi nhận đã thanh toán
Việc Kế toán / Thu mua: Lập đơn mua xong đọc hộp Giá trên đơn mua, nhà cung cấp báo giá khác thì sửa lại trên đơn. | Đơn mua để giá 0 đ: hệ thống điền giá lần mua trước

## v1034
- Tìm nhanh trong cài đặt Trợ lý trả lời khách
Mới: Màn Trợ lý trả lời khách (bánh răng ở Chat tư vấn khách) có ô tìm ở đầu màn. Gõ tên kênh hay việc cần chỉnh là chỉ còn đúng phần đó. | Tìm nhanh trong cài đặt Trợ lý trả lời khách
Mới: Bấm vào ô tìm ở mọi màn, vòng viền xanh ôm đúng khung bo tròn, không còn lệch. | Tìm nhanh trong cài đặt Trợ lý trả lời khách

## v1033
- Xin chuyển nguyên liệu từ kho tổng về bếp
Mới: Mỗi đêm 00:15 máy tự gửi phiếu xin Kho tổng 307 chuyển đúng phần nguyên liệu kho bếp còn thiếu cho kế hoạch hôm nay. Một món khai thiếu không còn chặn cả phiếu. | Xin chuyển nguyên liệu từ kho tổng về bếp
Việc Bếp / Kho: Kho mở Việc cần làm, soạn và ghi sổ theo đúng phiếu máy gửi, đừng lập phiếu chuyển riêng. Bếp nhận tin món để riêng thì sửa theo chỗ ghi trong tin. | Xin chuyển nguyên liệu từ kho tổng về bếp

## v1032
- Nối tin Facebook, Instagram, Zalo vào Madeleine
Mới: Lưu cài đặt lưu luôn công tắc Kết nối kênh; tin Pancake (liên kết, trả lời story) hiện đúng chữ kèm nút Mở; hết lặp "Bạn: Bạn:". | Nối tin Facebook, Instagram, Zalo vào Madeleine

## v1031
- Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường
- Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô
Mới: Rà hồ sơ chờ duyệt không còn báo cao hơn phiếu nhập khi phiếu nhập chưa ghi giá; món đó được so với giá lần mua trước. | Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường
Mới: Câu báo lệch với phiếu nhập nêu tên món chênh và số tiền chênh. | Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường
Mới: Lô chi so hoá đơn với phiếu nhập giống màn Rà hồ sơ: một phiếu nhập chia nhiều hoá đơn không còn bị báo lệch, hoá đơn thấp hơn phiếu nhập chỉ ghi chú. | Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô

## v1030
- Làm thêm, nghỉ giữa ca, quên bấm: màn Chấm công hỏi một câu
- Chấm công bằng 4G cho nhân viên giao hàng
- Tăng ca: gửi, duyệt và vào tệp tính lương
- Chấm công: vào ca, ra ca
Mới: Ở lại làm thêm thì cứ làm, lúc về bấm Ra ca một lần, chọn một dòng là gửi tăng ca. Không phải ra ca rồi vào lại. | Làm thêm, nghỉ giữa ca, quên bấm: màn Chấm công hỏi một câu
Mới: Bấm Ra ca khi chưa hết ca, hay quên bấm, thì màn Chấm công hỏi một câu để ghi đúng, không mất công. | Làm thêm, nghỉ giữa ca, quên bấm: màn Chấm công hỏi một câu
Mới: Nhân viên giao hàng Ra ca bằng 4G ngay sau đơn cuối, không phải về tiệm bắt Wifi. | Chấm công bằng 4G cho nhân viên giao hàng
Việc Kế toán / Thu mua: Bật Cho nhân viên gửi tăng ca, và bật Chấm công bằng 4G ở bộ phận Giao hàng. | Chấm công bằng 4G cho nhân viên giao hàng

## v1029
- Lô chi MB cho phiếu trả trước nhà cung cấp
Mới: Phiếu trả trước nhà cung cấp vào chung Lô chi MB với công nợ, TK công ty, hoàn ứng; giám đốc duyệt lô là duyệt luôn, kế toán ghi nhận một lần. | Lô chi MB cho phiếu trả trước nhà cung cấp
Mới: Phiếu trả trước đang nằm trong lô thì màn phiếu chi nhắc không chuyển lẻ, tránh chi hai lần. | Lô chi MB cho phiếu trả trước nhà cung cấp
Việc Kế toán / Thu mua: Lập lô chi thì lọc thêm chip Trả trước, gom phiếu trả trước vào cùng lô, không chuyển lẻ nữa. | Lô chi MB cho phiếu trả trước nhà cung cấp

## v1028
- Đổi thuế 8% sang 10% và ký hiệu hoá đơn sang năm mới
Mới: Đơn bán từ 01/01/2027 máy tự tính thuế 10% và dùng ký hiệu hoá đơn của năm 2027, khách vẫn trả đúng giá cũ. Đơn bán tới hết 31/12/2026 giữ 8% dù xuất hoá đơn trễ. | Đổi thuế 8% sang 10% và ký hiệu hoá đơn sang năm mới
Việc Kế toán / Thu mua: Trước 01/01, mở Cài đặt cuối ngày bấm Kiểm dải mới trên m-invoice. Dải năm 2027 chưa mở thì liên hệ m-invoice mở ngay. | Đổi thuế 8% sang 10% và ký hiệu hoá đơn sang năm mới
Việc Sales / Quầy: Báo giá, hợp đồng tính giá chưa thuế cho tiệc từ 01/01/2027 phải để thuế 10%, tổng tiền khách trả sẽ tăng. Báo khách trước khi ký. | Đổi thuế 8% sang 10% và ký hiệu hoá đơn sang năm mới

## v1027
- Hộp, đế, túi trong công thức bánh trừ ở kho đang có hàng
Mới: Bánh nhập thẳng kho Sales thì hộp, túi trong công thức trừ ở kho Sales lúc Bếp hoàn tất lệnh, Bếp không phải xoá tay dòng bao bì. | Hộp, đế, túi trong công thức bánh trừ ở kho đang có hàng
Việc Bếp / Kho: Kho chuyển hộp, túi từ Kho tổng 307 sang kho Sales trước ngày làm bánh; Bếp hoàn tất lệnh, không xoá dòng hộp, túi nữa. | Hộp, đế, túi trong công thức bánh trừ ở kho đang có hàng

## v1026
- Tìm mã hàng trong ô chọn: gõ vài chữ đầu
Mới: Ô chọn mã hàng trên Desk (công thức, phiếu kho, đơn mua, hoá đơn) tìm theo từng chữ, không cần liền nhau, không cần dấu; gõ "pitaschio s" vẫn ra Pistachio sponge. | Tìm mã hàng trong ô chọn: gõ vài chữ đầu

## v1025
- Madeleine: trả lời tin Facebook, Instagram, Zalo, WhatsApp
- Madeleine: loại chat, Gợi ý cho Sales và tự điền nháp đơn
Mới: Chat tư vấn khách xếp tin mới nhất luôn trên cùng; khiếu nại không còn đứng đầu, vẫn có nhãn đỏ. | Madeleine: trả lời tin Facebook, Instagram, Zalo, WhatsApp
Việc Sales / Quầy: Muốn xem hết khiếu nại chưa xong thì bấm Loại chat, chọn Khiếu nại. | Madeleine: loại chat, Gợi ý cho Sales và tự điền nháp đơn

## v1024
- Khách của Sales trả tiền tại quầy
- Đơn của Sales khách cà thẻ ở quầy: ai chọn phương thức
Mới: Chi tiết vận đơn của đơn khách tự lấy có khối Tiền của đơn: thấy ngay khách đã trả hay còn trả bao nhiêu, bấm Thu ngay tại đó. | Khách của Sales trả tiền tại quầy
Việc Sales / Quầy: Khách tới lấy bánh mà trả tiền tại quầy thì mở vận đơn, bấm Thu ... tại quầy, chọn cách trả, quẹt thẻ thì gõ mã chuẩn chi. Không cần chụp bill nhờ Sales cập nhật. | Khách của Sales trả tiền tại quầy

## v1023
- Nối sao kê cho khoản hoàn cọc khách
- Kế toán ghi sổ hoàn cọc khi TK cá nhân chưa nối sao kê
Mới: Phiếu hoàn cọc có nút Nối sao kê, chọn được nhiều lệnh. Lệnh đã nối không còn hiện ở Sao kê quỹ tạm ứng, không hoàn ứng nhầm lần hai. | Nối sao kê cho khoản hoàn cọc khách
Việc Kế toán / Thu mua: Mở phiếu hoàn cọc đã ghi sổ, bấm Nối sao kê, chọn các lệnh đã chuyển trả khách. Lần đầu chọn ô Tài khoản ngân hàng cá nhân Giám đốc trong Cài đặt. | Nối sao kê cho khoản hoàn cọc khách

## v1021
- Tạo phiếu yêu cầu mua hàng
- Một mã hàng mua nhiều hãng: chọn hãng khi gom đơn
- Gom mã theo hãng về một mã chung
- Nhận hàng đợt sau khi nhà cung cấp giao thiếu
Mới: Xin mua hàng mỗi loại chỉ còn hiện một mã chung, các mã tách theo hãng được ẩn. | Tạo phiếu yêu cầu mua hàng
Mới: Lúc tìm món để xin mua, dưới tên món hiện ngay Kho tổng còn bao nhiêu, hết thì ghi Kho tổng hết. | Tạo phiếu yêu cầu mua hàng
Mới: Gom yêu cầu mua, đơn mua và lúc nhận hàng hiện Hãng được mua, Tiêu chuẩn của từng món. Chọn hãng ngoài danh sách thì nhắc, vẫn chốt được. | Một mã hàng mua nhiều hãng: chọn hãng khi gom đơn
Mới: Hoá đơn ghi mã theo hãng vẫn nối được với phiếu nhập ghi mã chung. | Gom mã theo hãng về một mã chung
Việc Bếp / Kho: Xin mua chọn mã chung, cần đúng hãng nào thì ghi ở Ghi chú của món. Lúc nhận hàng so nhãn trên thùng với dòng Hãng được mua. | Tạo phiếu yêu cầu mua hàng
Việc Kế toán / Thu mua: Gom yêu cầu mua có dòng cam Chưa thấy ghi hãng được mua thì xem lại hãng trước khi chốt đơn. | Một mã hàng mua nhiều hãng: chọn hãng khi gom đơn

## v1018
- Lên đơn đặt bánh ngay trong ERP
Mới: Thẻ Tạo đơn có dòng Dĩa, nĩa tặng kèm, bấm một lần ra số bộ cho cả hai món; ô Thêm món tìm được cả màu bánh không tính tiền. | Lên đơn đặt bánh ngay trong ERP
Việc Sales / Quầy: Khách xin dĩa nĩa thì bấm số bộ trên thẻ Tạo đơn, đừng ghi vào ghi chú, bếp mới thấy số để chuẩn bị. | Lên đơn đặt bánh ngay trong ERP

## v1017
- Gửi link từng mục trên web đặt bánh
Mới: Mục Bánh ổ hôm nay có link riêng thevagabondpatisserie.com/banh-co-san-hom-nay; mở link mục nào trên web cũng vào thẳng mục đó, không còn dừng ở banner đầu trang. | Gửi link từng mục trên web đặt bánh
Việc Sales / Quầy: Khách hỏi hôm nay còn bánh gì thì gửi link thevagabondpatisserie.com/banh-co-san-hom-nay. | Gửi link từng mục trên web đặt bánh

## v1013
- Mua bao bì: đặt theo bộ, lời dặn nhà cung cấp, hạn đặt
- Báo hàng có vấn đề lúc nhận: móp, thiếu, đóng chung
- Tổng kết mùa vụ: hàng có vấn đề, về trễ, còn dư
Mới: Mã bao bì ghi là phần nào của bộ, ai giữ, nhà cung cấp đóng thùng ra sao, làm mất mấy ngày. Mã mùa mới chép sẵn từ mùa trước. | Mua bao bì: đặt theo bộ, lời dặn nhà cung cấp, hạn đặt
Mới: Gom yêu cầu mua đặt bao bì theo số bộ, nhắc hạn đặt, in lời dặn lên đơn gửi nhà cung cấp. | Mua bao bì: đặt theo bộ, lời dặn nhà cung cấp, hạn đặt
Việc Kế toán / Thu mua: Mở Danh mục sản phẩm, tìm các mã bao bì đang dùng, bấm Sửa thông tin mua để khai phần, bộ, ai giữ và cách đóng thùng. | Mua bao bì: đặt theo bộ, lời dặn nhà cung cấp, hạn đặt
Mới: Lúc nhập kho, Kho thấy hàng giao cho bộ phận nào và báo được hàng móp, thiếu, đóng chung. | Báo hàng có vấn đề lúc nhận: móp, thiếu, đóng chung
Việc Bếp / Kho: Hàng có vấn đề thì chạm loại vấn đề ở mục Hàng hoá có vấn đề gì không trước khi xác nhận nhập kho. | Báo hàng có vấn đề lúc nhận: móp, thiếu, đóng chung
Mới: Mùa vừa bán xong có thẻ Tổng kết ở Kiểm bánh theo mùa để họp rút kinh nghiệm. | Tổng kết mùa vụ: hàng có vấn đề, về trễ, còn dư

## v1012
- Hoá đơn gộp nhiều mã vào một dòng
- Vì sao không nối được phiếu nhập kho vào hoá đơn
Mới: Hoá đơn gộp nhiều mã vào một dòng (nến số 0, 1, 2 ghi chung) thì màn Đối chiếu mua có nút tách dòng theo phiếu nhập và nối luôn, tổng tiền giữ nguyên. | Hoá đơn gộp nhiều mã vào một dòng
Mới: Hoá đơn không có phí thì không còn tự sinh dòng Phí khác theo hoá đơn; tờ nháp đang dính thì lưu lại là hết. | Vì sao không nối được phiếu nhập kho vào hoá đơn
Việc Kế toán / Thu mua: Mở lại các tờ nháp đang có dòng Phí khác theo hoá đơn mà hoá đơn gốc không ghi phí, bấm nối phiếu lại là dòng đó tự hết. | Vì sao không nối được phiếu nhập kho vào hoá đơn

## v1011
- Tải lại màn đang xem
- Tải lại app khi có bản mới
Mới: Màn nào cũng có nút mũi tên tròn cạnh nút Trang chủ: bấm là lấy số mới cho đúng màn đang xem, không về trang chủ. | Tải lại màn đang xem
Mới: Nút báo có bản mới đổi sang hình lấp lánh để không lẫn với nút tải lại màn. | Tải lại app khi có bản mới

## v1010
- Đơn của Sales khách cà thẻ ở quầy: ai chọn phương thức
- Khách của Sales trả tiền tại quầy
- Đối soát tiền COD shipper nộp về
Sửa: Khách cọc trước một phần thì Vận đơn ghi đúng phần còn lại phải thu, không còn thu thiếu hay thu cả đơn. | Đối soát tiền COD shipper nộp về
Sửa: Khách đã trả online trên đơn web thì Vận đơn không ghi phải thu lần hai, kể cả khi Pancake chưa nhận khoản đó. | Đơn web khách trả thẻ OnePay ghi lên đơn
Mới: Thẻ Thu tại quầy nhận mọi đơn Pancake (Zalo, Instagram, Facebook), không chỉ đơn web. | Khách của Sales trả tiền tại quầy
Việc Sales / Quầy: Khách của Sales trả tiền tại quầy thì quầy mở Đơn giao của quầy, thẻ Thu tại quầy, bấm Thu ở đúng đơn. | Khách của Sales trả tiền tại quầy

## v1009
- Bếp phụ trách Quầy D1 và kho mặc định của thành phẩm
Mới: Ô Bếp phụ trách có lựa chọn Quầy D1 cho bán thành phẩm và đồ uống pha tại quầy; thành phẩm có kho mặc định theo nơi làm ra, nơi bán, không còn Kho tổng 307. | Bếp phụ trách Quầy D1 và kho mặc định của thành phẩm
Việc Bếp / Kho: Tạo thành phẩm mới thì chọn kho thành phẩm của bếp hoặc kho điểm bán, không chọn Kho tổng 307 (máy chặn). | Bếp phụ trách Quầy D1 và kho mặc định của thành phẩm

## v1008
- Nhân viên tự nhận ca, nhường ca
- Đề xuất lịch: hệ thống soạn nháp cả tuần
- Lịch làm việc và gửi yêu cầu
- Bật thông báo trên điện thoại
Mới: Nhân viên đủ 48 giờ trong tuần vẫn tự nhận thêm ca, miễn hôm đó chưa có ca. | Nhân viên tự nhận ca, nhường ca
Mới: Lịch tự chạy tự chuyển người từ ca dư sang ca trống, người phụ trách không phải dời tay. | Đề xuất lịch: hệ thống soạn nháp cả tuần
Mới: Có lịch tuần mới thì Việc cần làm của từng người hiện dòng Đã có lịch tuần, mở xem là hết. | Lịch làm việc và gửi yêu cầu
Mới: Mở app trên điện thoại còn thiếu quyền thông báo, vị trí thì hiện hộp hỏi, bấm Cho phép là xong. | Bật thông báo trên điện thoại
Mới: Mọi nhân viên có hồ sơ nhân sự đều bật thông báo được, không cần quyền bán hàng. | Bật thông báo trên điện thoại

## v1007
- Tạo mã hàng mới: khi nào dùng mã cũ, khi nào cần mã riêng
- Tên mã theo từng loại hàng: thiết bị, khuôn, dụng cụ, bao bì, văn phòng phẩm
Mới: Mỗi loại hàng có một khuôn tên, tên có hãng, model, số seri hay cách đóng gói thì hệ thống không cho lưu và chỉ ô cần ghi. | Tên mã theo từng loại hàng: thiết bị, khuôn, dụng cụ, bao bì, văn phòng phẩm
Mới: Số mã do máy cấp lúc lưu, kể cả khi tạo trên máy tính bàn. | Tạo mã hàng mới: khi nào dùng mã cũ, khi nào cần mã riêng
Việc Kế toán / Thu mua: Tạo mã mới thì ghi hãng ở ô Thương hiệu, model và cách đóng gói ở ô Quy cách. | Tên mã theo từng loại hàng: thiết bị, khuôn, dụng cụ, bao bì, văn phòng phẩm

## v1005
- Xem lại tin Zalo trong Chuông thông báo
Mới: Bot Zalo hết hạn mức tháng thì tin nhóm chuyển sang thông báo đẩy và chuông trong app; giám đốc được báo trước khi gần hết. | Xem lại tin Zalo trong Chuông thông báo

## v1002
- Tờ giấy Hướng dẫn chế biến
- Soạn hướng dẫn chế biến
- In giấy cho bếp
Mới: In giấy cho bếp có tờ Hướng dẫn chế biến in sẵn nguyên liệu, mỗi món ghi một lần theo mẻ lớn, ô nào chưa ghi thì bị trả lại. | Tờ giấy Hướng dẫn chế biến
Mới: Nạp từ công thức tự nhân theo Mẻ chuẩn và chỉ dòng lệch tỷ lệ công thức. | Soạn hướng dẫn chế biến
Việc Bếp / Kho: Bếp trưởng in tờ cho món chưa có hướng dẫn, cân mẻ lớn rồi ghi, ký, chụp đủ các mặt gửi quản lý; nhập xong thì đối chiếu trên app và bấm Đã soát, lưu. | Tờ giấy Hướng dẫn chế biến

## v1001
- Chức danh trong từng bộ phận
- Chức danh, giờ làm, bảo hiểm và thực tập trên phiếu onboard
- Mời người mới từ đề xuất onboard và cấp quản lý
- Biến động nhân sự: báo nghỉ việc, đổi lương, cấp quản lý
Mới: Mỗi bộ phận khai được các chức danh và chọn chức danh cho từng người (Marketing có Designer, Digital Marketer). | Chức danh trong từng bộ phận
Mới: Ô Chức vụ cũ (Nhân viên, Quản lý bộ phận...) nay tên là Cấp quản lý, cách dùng và quyền như cũ. | Biến động nhân sự: báo nghỉ việc, đổi lương, cấp quản lý
Việc Kế toán / Thu mua: Mở Nhân sự, Cài đặt chấm công, Bộ phận: bấm + Thêm chức danh, chọn chức danh cho từng người rồi Lưu bộ phận. | Chức danh trong từng bộ phận

## v1000
- Duyệt người nhận mã xác nhận công nợ của nhà cung cấp
Mới: Email có sẵn trên hồ sơ nhà cung cấp dùng luôn để đăng nhập Cổng nhà cung cấp và nhận mã, Kế toán chỉ duyệt nơi nhận khác hồ sơ. | Duyệt người nhận mã xác nhận công nợ của nhà cung cấp

## v998
- Bill bếp: Yêu cầu sản xuất tự in ra giấy
Mới: Có Yêu cầu sản xuất là máy in bill ở bếp tự in, đơn cần hôm nay ghi GẤP, phiếu huỷ in bill HUỶ; màn Bill bếp xem bill đã ra và in lại. | Bill bếp: Yêu cầu sản xuất tự in ra giấy
Việc Bếp / Kho: Sau khi lắp máy in, làm theo bill giấy; bill mất hay mờ thì vào Bill bếp bấm In lại. | Bill bếp: Yêu cầu sản xuất tự in ra giấy
Việc Sales / Quầy: Máy tính cài chương trình in phải mở trong giờ bếp làm; tắt máy thì bill nằm chờ. | Bill bếp: Yêu cầu sản xuất tự in ra giấy

## v997
- Xem, gửi thử và tạo mẫu tin Zalo
Mới: Soạn mẫu tin Zalo chỉ còn hai loại nút Zalo nhận là Mở web tiệm và Gọi điện, bỏ Xem chi tiết vì Zalo trả lỗi. | Xem, gửi thử và tạo mẫu tin Zalo

## v996
- Đối soát chi phí quảng cáo Meta và bút toán tháng
Mới: Đối soát chi phí Meta: sao kê thẻ Shinhan đủ tới hết tháng là lập được bút toán tháng đó, không chờ thêm sao kê tháng sau; giao dịch ngân hàng ghi trễ thì lập bút toán bổ sung. | Đối soát chi phí quảng cáo Meta và bút toán tháng
Việc Kế toán / Thu mua: Mở Đối soát chi phí Meta, tháng 11/2026, bấm Lập bút toán nháp, kiểm rồi ghi sổ. | Đối soát chi phí quảng cáo Meta và bút toán tháng

## v995
- Đặt tên bán thành phẩm và kho mặc định
- Sức khoẻ hệ thống trên Hôm nay của giám đốc
Mới: 376 mã bán thành phẩm giữ mã, đổi tên theo khuôn "Tên tiếng Anh, tên tiếng Việt", điền bếp phụ trách, kho mặc định về kho bếp thay Kho tổng 307; 38 mã không còn dùng được tắt. | Đặt tên bán thành phẩm và kho mặc định
Mới: Lưu mã bán thành phẩm trên Desk thì máy tự dọn tên và chặn tên sai khuôn. | Đặt tên bán thành phẩm và kho mặc định
Mới: Sức khoẻ hệ thống báo bánh tươi còn tồn quá 7 ngày không nhập xuất (tồn ảo). | Sức khoẻ hệ thống trên Hôm nay của giám đốc
Việc Kế toán / Thu mua: Tạo mã bán thành phẩm mới thì gõ tên theo khuôn và chọn Bếp phụ trách; tìm mã cũ theo tên mới. | Đặt tên bán thành phẩm và kho mặc định
Việc Bếp / Kho: Tên bán thành phẩm trên phiếu in và màn bếp đổi sang tên mới, mã giữ nguyên. | Đặt tên bán thành phẩm và kho mặc định

## v994
- Tạo mã hàng mới: khi nào dùng mã cũ, khi nào cần mã riêng
- Đề xuất món mới và Kế toán tạo mã
Mới: Tạo mã hàng trùng tên với mã đang dùng thì hệ thống không cho lưu, cả trên app lẫn máy tính bàn. | Tạo mã hàng mới: khi nào dùng mã cũ, khi nào cần mã riêng
Mới: Nguyên liệu đã có mã cùng loại thì phải chọn vì sao cần mã riêng. Chỉ khác hãng thì dùng mã cũ. | Tạo mã hàng mới: khi nào dùng mã cũ, khi nào cần mã riêng
Việc Kế toán / Thu mua: Mua hãng mới của món đã có thì không tạo mã, chọn hãng lúc gom đơn mua. | Tạo mã hàng mới: khi nào dùng mã cũ, khi nào cần mã riêng

## v993
- Món nước pha tại quầy trừ nguyên liệu theo công thức
Mới: Công thức món của điểm bán: máy tự đặt ô Không triển khai khi lưu (pha tại quầy để trống, Lab và Pastry chuyển sang thì tích), công thức đã duyệt được đặt lại một lần. | Món nước pha tại quầy trừ nguyên liệu theo công thức
Việc Kế toán / Thu mua: Không cần Sửa đổi công thức món nước để tích ô Không triển khai. | Món nước pha tại quầy trừ nguyên liệu theo công thức

## v991
- Một mã hàng mua nhiều hãng: chọn hãng khi gom đơn
- Nhận hàng đợt sau khi nhà cung cấp giao thiếu
- Tên hàng ghi cỡ khác đơn vị đang khai của món
- Gom yêu cầu mua thành đơn mua
Mới: Một mã hàng mua được nhiều hãng. Màn Gom yêu cầu mua ghi sẵn hãng của lần mua gần nhất, đổi hãng hoặc mua hai hãng cùng lúc ngay dưới món. | Một mã hàng mua nhiều hãng: chọn hãng khi gom đơn
Mới: Màn Nhập kho hiện tên hàng của nhà cung cấp dưới tên món để đếm đúng hãng đã đặt. | Nhận hàng đợt sau khi nhà cung cấp giao thiếu
Mới: Khi gắn món cho hoá đơn mà hộp khác cỡ hộp đang khai, máy hỏi đúng quy cách để không nhập kho dư. | Tên hàng ghi cỡ khác đơn vị đang khai của món
Mới: Ô số mua ở Gom yêu cầu mua và ô số ở Kế hoạch mua hàng tự thêm dấu chấm hàng nghìn khi gõ. | Gom yêu cầu mua thành đơn mua
Việc Kế toán / Thu mua: Khi chốt đơn, nhìn dòng tên hàng dưới món; đúng hãng thì chốt luôn, khác thì bấm Đổi. | Một mã hàng mua nhiều hãng: chọn hãng khi gom đơn
Việc Bếp / Kho: Đối chiếu tên hàng trên màn với nhãn trên thùng trước khi bấm nhận. | Nhận hàng đợt sau khi nhà cung cấp giao thiếu

## v989
- Khách mới tại quầy: gõ số là có hồ sơ
- Ưu đãi theo hạng thành viên tự áp vào hoá đơn
- Tra cứu khách hàng, hạng khách và điểm thành viên
Mới: Màn Tính tiền: gõ tên và số điện thoại của khách mới rồi lưu hoá đơn là có hồ sơ khách, lần sau nhập số là ra. Màn báo rõ số mới, số trùng hay số sai. | Khách mới tại quầy: gõ số là có hồ sơ
Việc Sales / Quầy: Khách chưa có hồ sơ thì gõ tên và số vào màn Tính tiền rồi lưu như bình thường, đọc lại số cho khách nghe trước khi lưu. | Khách mới tại quầy: gõ số là có hồ sơ

## v988
- Hoá đơn điện tử: khi nào xuất, xem trạng thái, ngày cũ chưa xuất
- Kiểm bánh theo mùa (Trung thu, Tết, panettone)
Mới: Bán quá số ở Kiểm bánh theo mùa vẫn ghi sổ và xuất hoá đơn bình thường. Số đó chỉ để tham chiếu và nhắc bếp. | Kiểm bánh theo mùa (Trung thu, Tết, panettone)
Mới: Hoá đơn của mọi nguồn đơn đều tự xuất hoá đơn điện tử, kể cả gọi món QR tại bàn và đơn web. Có nguồn mới thì hệ thống tự thêm. | Hoá đơn điện tử: khi nào xuất, xem trạng thái, ngày cũ chưa xuất
Mới: Đơn hết báo lệch tổng so với Pancake khi chỉ khác phần phí giao; khách ghi mã số thuế 12 số trên web và link hoá đơn đều nhận. | Hoá đơn điện tử: khi nào xuất, xem trạng thái, ngày cũ chưa xuất

## v986
- Khách tìm món toàn trang và chia sẻ đúng bánh
- Thanh Đang xem và bảng chọn mục trên trang đặt bánh
- Web không hiện số điện thoại, khách nhắn Zalo
Mới: Trang đặt bánh có kính lúp tìm món trên mọi mục, và nút Chia sẻ trên ảnh bánh; bấm chia sẻ của trình duyệt cũng ra đúng bánh đang mở. | Khách tìm món toàn trang và chia sẻ đúng bánh
Mới: Bỏ nút Zalo cạnh Thêm vào giỏ để khách đặt thẳng trên web. | Web không hiện số điện thoại, khách nhắn Zalo
Việc Sales / Quầy: Gửi bánh cho khách thì mở bánh đó trên web, bấm nút Chia sẻ trên ảnh rồi gửi link. | Khách tìm món toàn trang và chia sẻ đúng bánh
Việc Marketing: Ghi vị bánh (cherry, sô cô la, trà) vào mô tả bánh vì khách tìm được theo mô tả. | Khách tìm món toàn trang và chia sẻ đúng bánh

## v985
- Madeleine: tên, ảnh, giới tính, ngày sinh của khách
- Nhận tin Facebook, Instagram, TikTok qua Pancake
Mới: Chat tư vấn khách hiện tên và ảnh thật của khách thay cho "Khách Facebook", thêm giới tính, ngày sinh khi khách có khai. | Madeleine: tên, ảnh, giới tính, ngày sinh của khách
Mới: Tin khách nhắn TikTok về chung Chat tư vấn khách, trả lời trong 48 giờ. Quản trị hệ thống khai mã trang và bật ở Kết nối kênh. | Nhận tin Facebook, Instagram, TikTok qua Pancake
Mới: Tin khách nhắn Instagram đã vào Chat tư vấn khách, trước đó bị kẹt không ghi được. | Nhận tin Facebook, Instagram, TikTok qua Pancake
Việc Sales / Quầy: Mở Chat tư vấn khách, bấm tên khách để xem giới tính, ngày sinh; hỏi lại khách trước khi nhập ngày sinh vào hồ sơ. | Madeleine: tên, ảnh, giới tính, ngày sinh của khách

## v984
- Hỏi bot Zalo cách dùng app, gửi ảnh màn hình
- Bật bot Zalo và trả lời câu cần giám đốc quyết
Mới: Nhân viên đã nối Zalo nhắn riêng bot, gửi được ảnh màn hình, bot trả lời cách dùng app theo sổ tay. Mặc định tắt. | Hỏi bot Zalo cách dùng app, gửi ảnh màn hình
Mới: Câu xin duyệt, lương, giá, chính sách hay sổ tay chưa có thì bot nhắn riêng giám đốc, trả lời ngay trong Zalo. | Bật bot Zalo và trả lời câu cần giám đốc quyết
Việc Sales / Quầy: Nối Zalo với app nếu chưa nối. Có thông báo bật bot thì hỏi cách dùng app bằng bot thay vì tag giám đốc. | Hỏi bot Zalo cách dùng app, gửi ảnh màn hình
Việc Bếp / Kho: Nối Zalo với app nếu chưa nối. Có thông báo bật bot thì hỏi cách dùng app bằng bot thay vì tag giám đốc. | Hỏi bot Zalo cách dùng app, gửi ảnh màn hình
Việc Kế toán / Thu mua: Nối Zalo với app nếu chưa nối. Có thông báo bật bot thì hỏi cách dùng app bằng bot thay vì tag giám đốc. | Hỏi bot Zalo cách dùng app, gửi ảnh màn hình
Việc Marketing: Nối Zalo với app nếu chưa nối. Có thông báo bật bot thì hỏi cách dùng app bằng bot thay vì tag giám đốc. | Hỏi bot Zalo cách dùng app, gửi ảnh màn hình

## v983
- Lên đơn đặt bánh ngay trong ERP
- Sửa, huỷ đơn đặt bánh trong ERP
- Đơn lên từ Pancake đã chép về ERP
- Hệ thống nhắc gì trước khi tạo đơn, đơn tính hoa hồng cho ai
Mới: Thẻ Tạo đơn trong chat nay mở được ở Quản lý đơn hàng đặt trước cho khách gọi điện, tới tiệm; sửa được cả đơn web, đơn tặng. | Lên đơn đặt bánh ngay trong ERP
Mới: Một công tắc hẹn ngày đưa đơn web, chat, đơn tặng, đơn lên tay vào ERP, không gửi sang Pancake. Mặc định tắt. | Đơn lên từ Pancake đã chép về ERP
Mới: Bấm Tạo đơn thì hệ thống chặn ngày giờ đã qua, nhắc đơn trùng số cùng ngày, giao gấp dưới 3 giờ, thiếu bánh hôm nay. | Hệ thống nhắc gì trước khi tạo đơn, đơn tính hoa hồng cho ai
Mới: Sales chốt đơn trên thẻ tự sang ô Người bán của hoá đơn để tính hoa hồng, không phải gán tay. | Hệ thống nhắc gì trước khi tạo đơn, đơn tính hoa hồng cho ai
Việc Sales / Quầy: Khi công tắc bật, thôi lên đơn trên Pancake; bấm + Tạo đơn ở Quản lý đơn hàng đặt trước. | Lên đơn đặt bánh ngay trong ERP

## v982
- Điền giúp cả bài đăng
Mới: Nút Điền giúp cả bài tự hỏi lại AI khi AI trả lời hỏng, và chỉ tích thêm kênh, không bỏ kênh đang tích. | Điền giúp cả bài đăng

## v981
- Chấm công, đồng ý dữ liệu chấm công
- Lượt chấm chờ duyệt, hệ thống tự duyệt
- Chấm công: vào ca, ra ca
Mới: Chọn cách kiểm Chỉ Wifi công ty thì chấm bằng 4G phải chờ quản lý duyệt, dù đứng ở tiệm. Màn Chấm công nhắc nối Wifi trước khi ghi. | Chấm công: vào ca, ra ca
Mới: Đơn Xác nhận lượt chấm hiện bằng chứng: đúng Wifi tiệm chưa, cách điểm làm bao xa, đúng điện thoại không. Đơn đủ bằng chứng thì hệ thống tự duyệt. | Lượt chấm chờ duyệt, hệ thống tự duyệt
Mới: Ai lỡ chọn không đồng ý ghi vị trí, thiết bị thì đổi lại được ngay trên màn Chấm công, nút Xem lại lựa chọn. | Chấm công, đồng ý dữ liệu chấm công

## v980
- Lọc danh sách bằng hàng chip gọn
Mới: Chip lọc trên mọi màn danh sách gom một hàng: mỗi bộ lọc một chip, bấm mới sổ lựa chọn; đang lọc thì chip tô đậm và ghi giá trị. | Lọc danh sách bằng hàng chip gọn
Việc Sales / Quầy: Không thấy chip trạng thái quen thì bấm chip Trạng thái đầu danh sách, lựa chọn sổ ra ngay dưới. | Lọc danh sách bằng hàng chip gọn
Việc Bếp / Kho: Lọc bếp, kho, ngày bằng cách bấm chip của bộ lọc đó rồi chọn. | Lọc danh sách bằng hàng chip gọn
Việc Kế toán / Thu mua: Danh sách ít hơn bình thường thì nhìn chip tô đậm đầu hàng, đó là bộ lọc đang áp. | Lọc danh sách bằng hàng chip gọn

## v979
- Đối chiếu công nợ với nhà cung cấp qua link
- Duyệt người nhận mã xác nhận công nợ của nhà cung cấp
- Nhà cung cấp báo lệch công nợ: xem và trả lời
Mới: Máy lập biên bản đối chiếu công nợ từ sổ, gửi mỗi nhà cung cấp một link riêng để xem từng chứng từ, xác nhận bằng mã 6 số hoặc báo lệch. | Đối chiếu công nợ với nhà cung cấp qua link
Việc Kế toán / Thu mua: Vào Công nợ phải trả, thẻ Đối chiếu công nợ, xem lại số từng nhà cung cấp rồi mới bấm gửi; nhà nào báo lệch thì kiểm chứng từ và bấm Trả lời và gửi lại. | Đối chiếu công nợ với nhà cung cấp qua link
Việc Kế toán: Duyệt email, số Zalo nhận mã của từng nhà cung cấp; chưa duyệt thì họ chưa xác nhận được. | Duyệt người nhận mã xác nhận công nợ của nhà cung cấp

## v978
- Số người mỗi ca của từng bộ phận
Mới: Mỗi bộ phận ghi được số người cần và tối đa mỗi ca, chọn được ca mình đứng. Ca dùng chung nhiều bộ phận không còn báo thiếu người ảo. | Số người mỗi ca của từng bộ phận
Việc Kế toán / Thu mua: Trước khi bật Nhân viên tự lo lịch cho một bộ phận dùng chung ca với bộ phận khác, ghi Số người mỗi ca của bộ phận đó. | Số người mỗi ca của từng bộ phận

## v977
- Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường
Mới: Hệ thống rà mọi hồ sơ thanh toán chờ giám đốc duyệt, nêu điểm bất thường, xếp ba nhóm và có một nút duyệt cả nhóm Nên duyệt. | Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường
- Lô chi MB: MB trừ cả lô một dòng sao kê
Sửa: Hồ sơ nằm trong lô MB trừ gộp một dòng: nút Ghi nhận đã thanh toán và Dò SePay ngay trong hồ sơ nay nhận ra tiền của lô, không còn báo chưa thấy giao dịch. | Lô chi MB: MB trừ cả lô một dòng sao kê

## v976
- In giấy cho bếp
Mới: Giấy bếp in đen trắng vẫn rõ, ô bắt buộc viền đậm ★. Đơn vị in sẵn: gram, cái, ô đánh dấu gram hoặc cái; phiếu cân mẻ có ô số cái từng size 12 đến 20. | In giấy cho bếp
Việc Bếp / Kho: Bếp in lại phiếu cân mẻ mới; ô ★ chỉ ghi gram phần dùng được, số cái điền vào ô đúng size, phần bỏ đi không có ghi 0. | In giấy cho bếp

## v975
- Món nước pha tại quầy trừ nguyên liệu theo công thức
Mới: Bán món nước có Cheesefoam, kẹo dalgona, cà phê phin, trà sữa Lài pha tại quầy thì máy trừ thẳng nguyên liệu của các bán thành phẩm này, không trừ tồn bình. | Món nước pha tại quầy trừ nguyên liệu theo công thức
Việc Kế toán / Thu mua: Không nhập tồn, không lập lệnh sản xuất cho 4 bán thành phẩm pha tại D1. Công thức món chỉ cần ô Kho nguồn mặc định = Kho D1 - TV, các ô kho khác để trống. | Món nước pha tại quầy trừ nguyên liệu theo công thức
Việc Sales / Quầy: Pha bình như thường, không ghi lệnh sản xuất. Từ 01/01/2027 bấm Bill là máy tự trừ nguyên liệu. | Món nước pha tại quầy trừ nguyên liệu theo công thức
Việc Sales / Quầy: Khách đổi sang sữa yến mạch thì thêm dòng Thay Sữa Yến Mạch ngay sau ly đó, máy trừ sữa yến mạch Oatside thay sữa tươi Meiji. | Món nước pha tại quầy trừ nguyên liệu theo công thức

## v974
- Xem, gửi thử và tạo mẫu tin Zalo
Mới: Màn Mẫu tin Zalo: xem mẫu nào Zalo đã duyệt, gửi thử một tin, soạn mẫu mới và gửi duyệt ngay trong app, không phải đăng nhập trang Zalo. | Xem, gửi thử và tạo mẫu tin Zalo
Việc Sales / Quầy: Sales Manager cần mẫu tin mới thì soạn ở Mẫu tin Zalo rồi bấm Gửi Zalo duyệt; duyệt xong gửi thử trước khi gắn vào Tin Zalo tự động. | Xem, gửi thử và tạo mẫu tin Zalo

## v973
- Nhận tin Facebook, Instagram, TikTok qua Pancake
- Mọi đơn thành đơn đặt trước ERP, nối yêu cầu sản xuất
- Đơn đặt trước đã lên yêu cầu sản xuất chưa, đơn đổi sau khi gửi bếp
Mới: Facebook, Instagram chọn lấy tin từ Pancake hay từ Meta ở mục Kết nối kênh; chọn Pancake thì tin vào Chat tư vấn khách mỗi phút và trả lời đi qua Pancake. | Nhận tin Facebook, Instagram, TikTok qua Pancake
Mới: Một công tắc đưa mọi đơn (web, chat, tặng, Pancake) thành đơn đặt trước ERP, thấy đơn nào đã lên yêu cầu sản xuất. Mặc định tắt. | Mọi đơn thành đơn đặt trước ERP, nối yêu cầu sản xuất
Việc Sales / Quầy: Khi công tắc bật, lập YCSX bằng nút Gợi ý từ hệ thống để đơn tự đánh dấu Đã lên YCSX; đơn có chip Đổi sau YCSX thì báo bếp rồi bấm Đã báo bếp. | Đơn đặt trước đã lên yêu cầu sản xuất chưa, đơn đổi sau khi gửi bếp

## v972
- Đặt tiêu đề và chọn chủ đề gợi ý cho bài đăng
- Điền giúp cả bài đăng
Mới: Dán nội dung bài đăng, bấm Điền giúp cả bài một lần: hệ thống điền tiêu đề, chủ đề, thẻ, kênh, giờ đăng, chân bài và chữ từng kênh vào các ô còn trống. | Điền giúp cả bài đăng
Mới: Bài đăng có ô Tiêu đề riêng trên đầu nội dung như Evernote, để tìm lại bài; nút Gợi ý tiêu đề cho AI viết sẵn ba tiêu đề. | Đặt tiêu đề và chọn chủ đề gợi ý cho bài đăng
Mới: Bài chưa có chủ đề thì hệ thống đoán sẵn tối đa ba chủ đề ngay dưới nội dung, chạm một cái là chọn. | Đặt tiêu đề và chọn chủ đề gợi ý cho bài đăng
Việc Marketing: Bài mới thì dán nội dung, tải ảnh, bấm Điền giúp cả bài, đọc lại từng ô rồi gửi duyệt. | Điền giúp cả bài đăng

## v971
- Tăng ca: gửi, duyệt và vào tệp tính lương
Mới: Ra ca trễ từ 30 phút thì app hỏi có làm thêm không, bấm một nút là gửi. Tới 20 giờ một tháng người phụ trách duyệt, tới 40 giờ Kế toán duyệt. Mặc định tắt. | Tăng ca: gửi, duyệt và vào tệp tính lương
Việc Kế toán / Thu mua: Bật Cho nhân viên gửi tăng ca ở Cài đặt nhân sự, xem lại ngày lễ 2026, 2027 đã điền sẵn. | Tăng ca: gửi, duyệt và vào tệp tính lương
Việc Sales / Quầy: Ở lại làm thêm thì chỉ chấm Ra ca lúc về thật, rồi bấm Gửi tăng ca ngay trên màn Chấm công. | Tăng ca: gửi, duyệt và vào tệp tính lương

## v970
- Đề xuất lịch: hệ thống soạn nháp cả tuần
Mới: Bật Lịch tự chạy thì mỗi tuần lịch người toàn thời gian tự lặp, người chưa có ca được nhắc, tới giờ lịch tự gửi. Thiếu người mới báo người phụ trách. | Đề xuất lịch: hệ thống soạn nháp cả tuần
Việc Sales / Quầy: Khi bộ phận đã quen tự nhận ca, nhờ Kế toán bật Đề xuất lịch: hệ thống soạn nháp cả tuần và chọn ngày giờ gửi. | Đề xuất lịch: hệ thống soạn nháp cả tuần

## v969
- Email gửi đi có banner theo từng loại
- Quên mật khẩu, đặt lại mật khẩu
Mới: Mỗi loại email app gửi đi có banner chủ đề riêng ở đầu: đơn mua hàng, thanh toán công nợ, báo giá, đặt bàn, hồ sơ nhân sự. | Email gửi đi có banner theo từng loại
Mới: Thư đặt lại mật khẩu viết bằng tiếng Việt, có nút Đặt mật khẩu mới. | Quên mật khẩu, đặt lại mật khẩu

## v968
- Tìm ngày trống trên lịch marketing
- Lập kế hoạch marketing theo dịp
Mới: Lịch trong Kế hoạch marketing nhìn được cả tháng, cả quý: ngày nào đã có bài, ngày nào còn trống, còn bao nhiêu ngày trống. | Tìm ngày trống trên lịch marketing
Mới: Bấm vào ngày trống để soạn bài, giờ hẹn điền sẵn, hoặc thêm việc vào một kế hoạch đang mở. | Tìm ngày trống trên lịch marketing
Việc Marketing: Đầu tuần mở Kế hoạch marketing, bấm Lịch, xem các ngày viền đứt rồi soạn bài hoặc thêm việc vào. | Tìm ngày trống trên lịch marketing

## v967
- Giảm giá món trên GrabFood, ShopeeFood
Mới: Màn Giảm giá Food App ở Khách hàng & Marketing: hệ thống xem 28 ngày bán, gợi ý món nên giảm, giảm bao nhiêu và lãi còn lại mỗi phần. | Giảm giá món trên GrabFood, ShopeeFood
Mới: Đợt giảm nào cũng phải giám đốc duyệt rồi Marketing mới cài trên sàn; chạy xong thấy lãi hơn hay kém so với không giảm. | Giảm giá món trên GrabFood, ShopeeFood
Việc Marketing: Mở Giảm giá Food App, chọn món ở mục Nên giảm, bấm Lập đợt giảm rồi gửi giám đốc duyệt. Duyệt xong tự cài trên app của sàn và bấm Đã cài. | Giảm giá món trên GrabFood, ShopeeFood

## v966
- Theo dõi quán đang chào bánh sỉ
Mới: Màn Tìm khách sỉ ở Khách hàng & Marketing: ghi quán đang chào bánh, ai phụ trách, quán nói gì, tới ngày hẹn thì Zalo nhắc gọi lại. | Theo dõi quán đang chào bánh sỉ
Việc Marketing: Mở Tìm khách sỉ, nhập các quán đang chào bánh dở, mỗi quán một ngày hẹn gọi lại. | Theo dõi quán đang chào bánh sỉ
Việc Sales: Quán gọi hỏi mua sỉ mà chưa đăng ký thì ghi vào Tìm khách sỉ để không ai chào trùng. | Theo dõi quán đang chào bánh sỉ

## v965
- Lập kế hoạch marketing theo dịp
- Làm việc và ghi khoản chi trong kế hoạch marketing
- Lấy ý tưởng bài viết
- Giao brief thiết kế cho Designer
Mới: Viết brief chưa nghĩ ra chữ lên hình thì bấm Gợi ý chữ, AI viết sẵn ba bộ để chọn. | Giao brief thiết kế cho Designer
Mới: Ô Kế hoạch marketing ở Khách hàng & Marketing: lịch các dịp lễ dương, âm lịch và ngày đôi, chọn dịp là ra sẵn danh sách việc kèm ngày, ai làm việc nào, trễ mấy ngày. | Lập kế hoạch marketing theo dịp
Mới: Ngân sách của kế hoạch do giám đốc duyệt trong app, Marketing ghi khoản đã chi để biết còn bao nhiêu. | Làm việc và ghi khoản chi trong kế hoạch marketing
Việc Marketing: Mở Kế hoạch marketing, bấm Lịch, chọn Danh sách dịp, lập kế hoạch cho dịp gần nhất rồi đổi người làm từng việc. | Lập kế hoạch marketing theo dịp
Mới: Mục Ý tưởng trong Kế hoạch marketing: ý bài viết theo dịp sắp tới và quanh năm, lưu thêm ý của mình, bấm Viết bài là có bài nháp điền sẵn ý. | Lấy ý tưởng bài viết

## v964
- Giao brief thiết kế cho Designer
- Nhận brief, nộp bản thiết kế
- Góp ý và duyệt bản thiết kế
Mới: Ô Brief thiết kế ở Khách hàng & Marketing: giao việc bài đăng, bao bì, video, in ấn cho Designer trong app, xem brief đang ở đâu, bản nào mới nhất, quá hạn mấy ngày. | Giao brief thiết kế cho Designer
Mới: Chạm vào ảnh để ghim góp ý đúng chỗ; Designer nộp lại thì thấy góp ý nào đã sửa. | Góp ý và duyệt bản thiết kế
Việc Marketing: Việc thiết kế mới thì mở Brief thiết kế, bấm Brief mới, không nhắn lắt nhắt qua Zalo nữa. Designer nhận và nộp bản ngay trong brief đó. | Giao brief thiết kế cho Designer

## v963
- Trang nhân sự cho Phòng Nhân sự
- Sửa thông tin sau khi hồ sơ đã duyệt
- Phép năm cộng dần và số phép còn lại
- Khoá kỳ tự động và gửi tệp tính lương
Mới: Phòng Nhân sự có trang riêng để xem nhân sự, công, phép, lịch sử sửa; hồ sơ đổi là trang tự đổi, không ai phải báo ai. | Trang nhân sự cho Phòng Nhân sự
Mới: Nhân viên tự sửa email, nơi ở, mã số thuế ở Hồ sơ nhân sự; đổi tài khoản nhận lương thì Kế toán xác nhận. | Sửa thông tin sau khi hồ sơ đã duyệt
Mới: Phép năm cộng mỗi tháng một ngày, tính tiếp từ số còn lại của bảng lương. | Phép năm cộng dần và số phép còn lại
Việc Kế toán / Thu mua: Cấp người xem ở màn Trang nhân sự, xem chip Còn thiếu trước khi khoá kỳ. | Trang nhân sự cho Phòng Nhân sự

## v962
- Hỏi trợ lý hướng dẫn trong app
- Xem câu sổ tay còn thiếu để viết bổ sung
Mới: Trợ lý hiểu câu hỏi nói thường và tìm đúng mục sổ tay hơn. Sổ tay chưa có thì AI gợi ý nên mở màn nào, có nhãn vàng. | Hỏi trợ lý hướng dẫn trong app
Mới: Cài đặt, Trợ lý có thêm Câu sổ tay còn thiếu: câu nhân viên hỏi mà sổ tay chưa có, đánh dấu khi đã viết. | Xem câu sổ tay còn thiếu để viết bổ sung

## v961
- Không đổi thao tác: app bớt chậm lúc chọn món ở hai chi nhánh. Máy chủ giữ thêm một bản số tab In store của trang đặt bánh ngoài bộ nhớ đệm, nên khi bộ nhớ đệm bị xoá (khoảng 8 phút một lần) máy không còn tính lại 15-60 giây ngay lúc khách mở trang, chiếm chỗ làm các nút trên app phải chờ.

## v960
- Đổi gói chức vụ và phân quyền cho nhân viên
Mới: Chỉ Giám đốc, Chủ công ty cấp hoặc gỡ được quyền giám đốc; người quản lý người dùng không tự thêm quyền cho chính mình. | Đổi gói chức vụ và phân quyền cho nhân viên

## v959
- Duyệt hồ sơ chuyển từ iPOS
Mới: Hồ sơ chuyển từ iPOS lưu được Tài khoản nhận lương: tên ngân hàng cũ (TPBank, Vietcombank...) tự đổi về đúng tên trong danh mục. | Duyệt hồ sơ chuyển từ iPOS
Việc Kế toán / Thu mua: Nhân viên nào từng lưu Tài khoản nhận lương bị báo ngân hàng không có trong danh mục thì nhắc mở lại phần đó và bấm Lưu phần này. | Duyệt hồ sơ chuyển từ iPOS

## v958
- Bổ sung hồ sơ trong 30 ngày sau khi vào làm
- Thay tệp tải nhầm khi hồ sơ đã duyệt
- Cài đặt nhân sự: mục hồ sơ bắt buộc, ẩn và nén ảnh
Mới: Mục hồ sơ có thêm mức Bổ sung trong 30 ngày: thiếu vẫn gửi duyệt và đi làm được, màn Chấm công cảnh báo tới khi bổ sung đủ. | Bổ sung hồ sơ trong 30 ngày sau khi vào làm
Mới: Nhân viên quá hạn bổ sung hồ sơ hiện ở Việc cần làm của Kế toán, kèm tin Zalo 08:20. | Bổ sung hồ sơ trong 30 ngày sau khi vào làm
Mới: Hồ sơ đã duyệt thay được tệp tải nhầm: tự thay trong 24 giờ, sau đó Kế toán bấm Cho tải lại. | Thay tệp tải nhầm khi hồ sơ đã duyệt
Việc Kế toán / Thu mua: Mở Cài đặt nhân sự, nhóm Hồ sơ nhân sự, chọn Bổ sung trong 30 ngày cho từng mục cần, rồi bấm Lưu cài đặt. | Bổ sung hồ sơ trong 30 ngày sau khi vào làm

## v957
- Chưa chấm công được vì hồ sơ chưa xong
- Shipper chỉ thấy vận đơn của mình
Mới: Chấm công luôn chào đủ họ và tên, ghi đang đăng nhập tài khoản nào; hồ sơ nhân sự chưa xong thì có nút Điền hồ sơ, Sửa hồ sơ ngay trên màn. | Chưa chấm công được vì hồ sơ chưa xong
Mới: Shipper chỉ mở được vận đơn phân công cho mình, kể cả khi có link đơn của người khác. | Shipper chỉ thấy vận đơn của mình

## v956
- In giấy cho bếp
Mới: Máy soạn từ Yêu cầu sản xuất in Sổ kho có sẵn tồn bán thành phẩm ở phần Đếm kho buổi sáng; kế toán chọn đúng món đó rồi in phiếu cân mẻ, kèm số tờ trống. | In giấy cho bếp
Việc Bếp / Kho: Sáng cân tủ ghi Tồn ở phần 3 Sổ kho, đánh dấu Làm hôm nay, chụp gửi kế toán; chỉ nhận phiếu cân mẻ của món đã đánh dấu. | In giấy cho bếp

## v955
- Vagabond Atelier: App AI tự làm việc theo lời dặn
- App AI viết bài theo giọng Vagabond
Mới: App AI mở cho mọi nhân viên, máy tự chọn nguồn hợp việc: giọng văn Vagabond, món đang bán và ảnh, sổ tay, tồn kho, doanh số theo món. | Vagabond Atelier: App AI tự làm việc theo lời dặn
Mới: App AI viết content trả bài hoàn chỉnh có nút Chép; lời dặn thiếu thì máy hỏi lại trước khi chạy, không tốn tiền. | App AI viết bài theo giọng Vagabond
Việc Marketing: Tạo app bằng câu như Mỗi thứ Hai viết 3 caption cho món bán chạy tuần qua, mỗi lần chạy ghi món, kênh ở ô Lần này làm gì. | App AI viết bài theo giọng Vagabond
Việc Bếp / Kho: Tạo app Mỗi sáng liệt kê nguyên liệu sắp hết hàng để xem tồn kho mỗi sáng. | Vagabond Atelier: App AI tự làm việc theo lời dặn
Việc Sales / Quầy: Tạo app Mỗi sáng tóm tắt món bán chạy, món bán ít 7 ngày qua; Sales đọc được doanh số gộp theo món, không có tên khách. | Vagabond Atelier: App AI tự làm việc theo lời dặn

## v954
- Tin Zalo đề nghị chi, hoàn tiền và cảnh báo kế toán tới đúng người
Việc Kế toán / Thu mua: Giám đốc chọn người giữ mảng Tiền, Hoá đơn ở Cài đặt > Ai đã nhận tin Zalo; người lập đề nghị chi nối Zalo riêng. | Tin Zalo đề nghị chi, hoàn tiền và cảnh báo kế toán tới đúng người

## v953
- Nhân viên tự nhận ca, nhường ca
Mới: Bộ phận bật Nhân viên tự lo lịch thì nhân viên tự nhận ca còn thiếu người và tự nhường ca cho đồng nghiệp hôm đó chưa có ca, không ai phải duyệt. Mặc định tắt. | Nhân viên tự nhận ca, nhường ca
Việc Sales / Quầy: Chọn một bộ phận thử trước, nhờ Kế toán bật Nhân viên tự lo lịch ở Cài đặt nhân sự. Ca phải khai số người cần mới tự nhận được. | Nhân viên tự nhận ca, nhường ca

## v950
- Xếp lịch cả tuần trên một trang, xem từng giờ
Mới: Xếp lịch có cách xem Cả tuần: mỗi người một dòng, bảy ngày trên một trang, thấy tổng giờ từng người; chạm ngày để xem từng giờ có mấy người. | Xếp lịch cả tuần trên một trang, xem từng giờ
Việc Sales / Quầy: Người xếp lịch mở Xếp lịch, bấm Cả tuần để cân ca giữa mọi người rồi gửi một lần. Khai số người cần lúc 10h, 15h, 19h ở điểm làm thì giờ thiếu người mới tô đỏ. | Xếp lịch cả tuần trên một trang, xem từng giờ

## v948
- Xếp lịch làm việc theo tuần
Mới: Xếp lịch đang chọn Tất cả bộ phận vẫn Gửi lịch cả tuần, Chép tuần trước, Nhận hết được, không phải vào từng bộ phận. | Xếp lịch làm việc theo tuần
Việc Sales / Quầy: Người xếp lịch chọn Tất cả, xếp xong bấm Gửi lịch cả tuần một lần cho mọi bộ phận của điểm mình. | Xếp lịch làm việc theo tuần

## v940
- Lên đơn event, tea break có chi tiết gói
- Xem event sắp tới và khách đổi gì
Mới: Đơn event, khách công ty mới gõ Mã số thuế là máy tự tra Tên công ty và tạo hồ sơ khách khi lưu; cùng mã số thuế thì nối hồ sơ cũ. | Lên đơn event, tea break có chi tiết gói
Mới: Danh sách Phiếu yêu cầu sản xuất hiện luôn đơn event chưa qua, chip Event để lọc, bấm dòng mở đơn. | Xem event sắp tới và khách đổi gì
Việc Sales / Quầy: Khách công ty mới thì gõ Mã số thuế ở mục Khách, không cần tạo hồ sơ khách trước. | Lên đơn event, tea break có chi tiết gói
Việc Bếp / Kho: Mở Phiếu yêu cầu sản xuất là thấy cả đơn event, không cần mở thêm Event sắp tới. | Xem event sắp tới và khách đổi gì

## v939
- Chiến dịch theo danh sách số điện thoại và gọi khách chưa được hỏi

## v938
- Lên đơn event, tea break có chi tiết gói
- Xem event sắp tới và khách đổi gì
Mới: Ô Đơn event ở Bán hàng: lên event, tea break, bánh thiết kế riêng kèm từng món trong gói, món làm riêng không cần mã; mỗi lần khách sửa là Lưu bản mới, có lịch sử đổi. | Lên đơn event, tea break có chi tiết gói
Mới: Ô Event sắp tới ở Sản xuất: bếp thấy event 7 ngày tới, bản khách vừa đổi tô vàng, bấm Bếp đã xem bản N. | Xem event sắp tới và khách đổi gì
Việc Sales / Quầy: Đơn event mới lên ở ô Đơn event trên app, không lên mã gói trên Pancake nữa. Sửa sát giờ giao dưới 24 giờ cần bếp trưởng đồng ý. | Lên đơn event, tea break có chi tiết gói
Việc Bếp / Kho: Mở Event sắp tới mỗi ngày, bấm Bếp đã xem bản N sau khi đọc phần khách đổi; xuất nguyên liệu bằng nút Xuất cho event. | Xem event sắp tới và khách đổi gì

## v937
- Trần chi AI mỗi ngày

## v936
- In giấy cho bếp
Mới: Màn In giấy cho bếp: máy soạn phiếu cân mẻ theo Yêu cầu sản xuất của ngày chọn, cùng sổ lệnh, danh mục BTP, nguyên liệu, phiếu xuất event. | In giấy cho bếp
Việc Bếp / Kho: Mỗi mẻ BTP ghi một tờ phiếu cân, bánh ghi Sổ lệnh sản xuất, tên nguyên liệu chép theo Danh mục nguyên liệu. | In giấy cho bếp

## v935
- Chép hướng dẫn chế biến từ món khác
- Soạn hướng dẫn chế biến

## v934
- Đơn cũ quá hẹn: Huỷ phần chưa giao hoặc Hẹn lại ngày giao
- Món đã đặt mà nhà cung cấp chưa giao khi xin mua
Mới: lập đơn mới cho món còn đơn cũ quá hẹn chưa giao thì máy nhắc (không chặn), Thu mua chọn Huỷ phần chưa giao hoặc Hẹn lại ngày giao; đơn đặt trước 01/12 không nhắc. | Đơn cũ quá hẹn: Huỷ phần chưa giao hoặc Hẹn lại ngày giao
Mới: bộ phận xin mua thấy món đã đặt mà chưa về, có nút Nhắc Thu mua; 08:00 nhóm Bếp, cửa hàng nhận tin món mình xin trễ hẹn. | Món đã đặt mà nhà cung cấp chưa giao khi xin mua
Việc Kế toán / Thu mua: đơn đặt từ 01/12 trễ hẹn thì mở đơn, bấm Huỷ phần chưa giao hoặc Hẹn lại ngày giao để dọn đơn cũ. | Đơn cũ quá hẹn: Huỷ phần chưa giao hoặc Hẹn lại ngày giao

## v933
- Trái cây tươi đặt, nhận và nhận hoá đơn theo kí (Hàng cân)
Mới: Món tích Hàng cân (cam, táo, quýt, bưởi...) chỉ xin, đặt, nhận, nhận hoá đơn theo Kg; hoá đơn ghi Thùng không ghi sổ được. | Trái cây tươi đặt, nhận và nhận hoá đơn theo kí (Hàng cân)
Việc Bếp / Kho: Kho cân rồi gõ số kí ở ô Số kí cân thực nhận; ô không điền sẵn số đặt. Bếp xin trái cây theo kí. | Trái cây tươi đặt, nhận và nhận hoá đơn theo kí (Hàng cân)
Việc Kế toán / Thu mua: Dặn nhà cung cấp trái cây xuất hoá đơn theo kí; món trái cây mới thì tích Hàng cân trên danh mục Món. | Trái cây tươi đặt, nhận và nhận hoá đơn theo kí (Hàng cân)

## v932
- Gửi khách link theo dõi giao hàng
Mới: Mỗi đơn giao có link theo dõi riêng cho khách, delivery.thevagabondpatisserie.com. | Gửi khách link theo dõi giao hàng
Việc Sales / Quầy: Nhân viên giao hàng lấy bánh xong bấm Đã lấy bánh, bắt đầu giao. Đơn Pancake: Sales bấm Chép link theo dõi gửi khách rồi dán vào tin nhắn. | Gửi khách link theo dõi giao hàng

## v931
- Tin Zalo hồ sơ thanh toán tới đúng người
- Chọn người giữ việc theo mảng cho tin Zalo
Mới: Hồ sơ thanh toán báo Zalo riêng đúng người ở mọi bước (chờ kế toán, chờ giám đốc, đã duyệt, từ chối, đã chuyển tiền); link mở thẳng đúng hồ sơ. | Tin Zalo hồ sơ thanh toán tới đúng người
Mới: Chọn người giữ mảng Công nợ, Tiền và đối soát, Hoá đơn và giá sỉ; chưa chọn thì gửi cả phòng như trước. | Chọn người giữ việc theo mảng cho tin Zalo
Việc Kế toán / Thu mua: Giám đốc mở Cài đặt, Ai đã nhận tin Zalo, chọn người giữ mảng Công nợ nhà cung cấp. Ai chưa nối Zalo thì nối ở Cài đặt, Nhận tin việc qua Zalo. | Chọn người giữ việc theo mảng cho tin Zalo

## v930
- Soạn hướng dẫn chế biến
- Chọn hạn dùng, bảo quản, dị ứng của món
- In tem cho mẻ bánh

## v929
- Đề xuất công thức bánh mới
- Kế toán lên mã và ghi sổ phiếu đề xuất
- Ghi công thức cho mã bán thành phẩm đã có mã
- Kế toán chọn mã cấp 1, cấp 2 có sẵn và chỉnh gram từng size

## v928
- Mời đặt sớm hộp Tết Eau de Mùi qua Zalo

## v927
- Đề xuất công thức bánh mới
- Chụp trang sổ công thức thành phiếu
- Đề xuất điều chỉnh công thức đang dùng
Mới: Phiếu Đề xuất công thức bắt buộc ghi Một mẻ ra được (cân phần dùng được sau cắt rìa, bỏ phần); máy không tự cộng tổng nguyên liệu nữa. | Đề xuất công thức bánh mới
Mới: Đề xuất điều chỉnh sửa được Một mẻ ra được, bảng trước sau báo giá vốn mỗi đơn vị. | Đề xuất điều chỉnh công thức đang dùng
Việc Bếp / Kho: Nguyên liệu ghi số cân lúc lấy ra, Một mẻ ra được ghi số cân phần dùng được. Công thức cũ chưa trừ rìa cắt: bấm Đề xuất điều chỉnh, sửa mẻ ra. | Đề xuất điều chỉnh công thức đang dùng

## v926
- Duyệt hồ sơ trừ tiền Meta
- Hồ sơ từng lần Meta trừ tiền thẻ (thẻ Trừ thẻ)
- Sao kê chưa có chứng từ: ngân hàng tự trừ nợ thẻ tín dụng

## v925
- Xem mã máy, số seri, model, bảo hành của một máy

## v924
- Zalo OA báo đang xử lý ảnh: bài vẫn lên
- Đọc dòng Mua trong 7 ngày sau tin của báo cáo ưu đãi

## v923
- Không đổi thao tác: dấu tích trong vòng bước nằm giữa vòng (giao diện mới), thanh bước Nguồn đối soát tô xanh cả bước máy đã xong trước bước đang chờ duyệt.

## v922
- Mời nhân viên và tài khoản Phòng Nhân sự
- Mời người mới từ đề xuất onboard và cấp quản lý
- Gói quyền tự xếp khi mời nhân viên theo bộ phận
- Công việc ở tiệm trong hồ sơ người mời bằng số

## v921
- Vagabond Atelier: App AI tự làm việc theo lời dặn
- Vagabond Atelier: tạo app bằng lời từ nút trợ lý ở mọi màn

## v920
- Chụp trang sổ công thức thành phiếu
- Máy gợi ý nguyên liệu cho dòng sổ
- Ký hiệu viết tắt của Bếp

## v919
- Kế toán lên mã và ghi sổ phiếu đề xuất
- Đầu mã món NVLT, BTPB, BTPN, BAWC nghĩa là gì

## v918
- Hai phân hệ Đơn hàng và Sales, Thu ngân POS
- Đơn bánh thiết kế riêng: cọc, thẻ OnePay, giao bánh
- Thẻ hai màn ở đầu màn: Bánh mùa, Thu tại quầy, Bảng giá, QR tại bàn
- Thu tiền đơn web khách trả tại quầy
- Bảng giá sỉ: bảng cho quán mới và bảng của từng nhóm quán
- In mã QR bàn theo khu

## v917
- Tặng quà khách VIP: đợt Món mới, nhắn khách qua Zalo của tiệm
Mới: Đợt Món mới trong Tặng quà khách VIP: nút Nhắn Zalo soạn sẵn câu chào đúng xưng hô và ảnh món để Sales nhắn khách VIP qua Zalo của tiệm. | Tặng quà khách VIP: đợt Món mới, nhắn khách qua Zalo của tiệm
Việc Sales / Quầy: Có món mới thì mở Tặng quà khách VIP, bấm + lập đợt dịp Món mới, thêm khách VIP và món, rồi bấm Nhắn Zalo trên từng khách bằng điện thoại của tiệm. | Tặng quà khách VIP: đợt Món mới, nhắn khách qua Zalo của tiệm

## v916
- Đổi gói chức vụ và phân quyền cho nhân viên
- Ghi nhận hết thử việc của người chuyển từ iPOS

## v915
- Không đổi thao tác: màn nào hỏi máy chủ mà gặp lỗi (chưa có quyền, mạng chập, máy chủ chậm) thì hiện câu lỗi và nút Thử lại, không còn đứng mãi ở đồng hồ cát. Chấm công trên điện thoại mới: bấm chấm công là yêu cầu duyệt điện thoại thật sự tới quản lý ở Duyệt, nhóm Thiết bị, khuôn mặt (trước đây yêu cầu không lưu được nên quản lý không có gì để duyệt). Nhân viên tải lại app là xong.

## v914
- Nhận tin việc qua Zalo riêng

## v913
- Không đổi thao tác: tiếp v912, máy chủ giữ số tab In store lâu hơn nên lúc trang đặt bánh mở thưa (sáng sớm, giữa buổi) không còn lượt tính 10 giây chiếm chỗ của app; hai khách mở cùng lúc thì chỉ tính một lần.

## v912
- Không đổi thao tác: app nhanh hơn lúc đông khách. Máy chủ thôi tính tab In store của trang đặt bánh ngay trong lời gọi của khách (mỗi lượt 2-20 giây, chiếm chỗ làm các nút trên app phải chờ), nay tính bằng việc nền; bảng Chọn món ở Tính tiền bấm món chỉ vẽ lại dòng vừa bấm. Nhân viên tải lại app là xong.

## v911
- Không đổi thao tác: sửa màn Hồ sơ thanh toán và các màn nhiều dấu tích bị treo, trình duyệt báo Trang không phản hồi từ bản v898 (giao diện mới canh giữa dấu tích từng cái một). Nhân viên tải lại app là xong.

## v910
- Không đổi thao tác: máy ghi lỗi lặp thưa lại trên Error Log (hết số dư AI, tin Zalo chưa có nhóm nhận, chưa đọc được tên khách Facebook: 6 giờ một dòng), thôi gọi M-Invoice liên tục khi đường tải XML hoá đơn mua đang hỏng, màn Hôm nay của giám đốc không tính dòng "Session Stopped" lúc cập nhật và không báo sai "chưa thấy bản sao lưu" (Frappe Cloud cất bản ở kho ngoài).

## v909
- Vagabond Atelier: tạo app bằng lời từ nút trợ lý ở mọi màn
- Vagabond Atelier: ô App trên trang chủ và chia sẻ cho bộ phận
- Vagabond Atelier: mở lại, sửa, ghim và tắt app

## v908
- Vagabond Atelier: tìm nhà cung cấp sỉ trên mạng
- Vagabond Atelier: email xin báo giá nhà cung cấp

## v907
- Vagabond Atelier: nói thay gõ, chọn loại app, tìm mặt hàng

## v906
- Xem Có gì mới và việc của bộ phận sau mỗi bản
Mới: Sau mỗi lần deploy, nút tròn và bong bóng bản mới nhấp nháy tới khi bạn mở xem; lần đầu thấy cả đợt deploy. | Xem Có gì mới và việc của bộ phận sau mỗi bản
Mới: Bảng Bản mới có thêm Các bản trước ngay dưới, bấm một dòng để đọc bản đó. | Xem Có gì mới và việc của bộ phận sau mỗi bản
Mới: Đợt 16/12: Kế hoạch mua hàng cho bánh theo mùa, Quản lý đơn hàng đặt trước theo ngày nhận và điểm bán. | Kế hoạch mua hàng cho bánh theo mùa
Mới: Đợt 16/12: Thiết bị và bảo trì, Lô chi MB khai tài khoản ngay trên lô, gỡ hoá đơn nối nhầm vào phiếu chi. | Thiết bị và bảo trì: vệ sinh, báo hỏng, sửa tủ đông, tủ mát, máy lạnh
Mới: Đợt 16/12: Nhận tin việc qua Zalo riêng, ca phát sinh và nhật ký sửa giờ, Pháp ngữ hôm nay trên Chấm công. | Nhận tin việc qua Zalo riêng

## v905
- Đăng nhập bằng mã Zalo

## v904
- Nhận tin việc qua Zalo riêng
Mới: Nối Zalo nhận tin việc không cần chép mã: nhắn bot một chữ, bấm link bot gửi lại. | Nhận tin việc qua Zalo riêng

## v903
- Kế toán xem hoàn cọc khách tới đâu
- Hoàn cọc khách đã chuyển vào TK cá nhân Giám đốc

## v902
- Xác nhận, huỷ đặt bàn khách gửi từ web

## v901
- Gói quyền tự xếp khi mời nhân viên theo bộ phận

## v900
- Giá khách sỉ: bảng giá của quán và giá hợp đồng
- Nhận bảng giá sỉ tự động qua Zalo

## v899
- Nhập câu hỏi Pâtisserie University

## v898
- Máy gợi ý cấp cho thành phần
- Kế toán lên mã và ghi sổ phiếu đề xuất

## v897
- Pâtisserie University: học 3 câu mỗi ca

## v896
- Góc tĩnh: lần chuỗi tịnh tâm, gõ mõ tịnh khẩu

## v895
- Hồ sơ từng lần Meta trừ tiền thẻ (thẻ Trừ thẻ)
- Duyệt hồ sơ trừ tiền Meta

## v894
- Bảng giá sỉ: bảng cho quán mới và bảng của từng nhóm quán
- Giá khách sỉ: bảng giá của quán và giá hợp đồng
- Giá hợp đồng sỉ: Kế toán duyệt giá thấp hơn mức sàn
- Nhận bảng giá sỉ tự động qua Zalo
- Đơn sỉ web: duyệt khách sỉ và giao đơn

## v893
- Vagabond Atelier: tạo app so giá nhà cung cấp bằng một câu
- Vagabond Atelier: mở lại, sửa, ghim và tắt app
- Vagabond Atelier: số trên app lấy từ đâu, vì sao báo giá không xếp hạng

## v892
- Báo máy hỏng ngay trong Kiểm kê
- Thêm máy bằng ảnh tem, lọc theo nhóm máy, các bước vệ sinh
- Bàn giao tài sản cho nhân viên (máy ảnh, laptop)
- In tem QR 3 cỡ bằng máy in tem của bếp
- Tài sản đang giữ trong hồ sơ nhân sự và khi nghỉ việc

## v891
- Không đổi thao tác: nền máy chủ của Vagabond Atelier (app cá nhân của Thu mua: đọc câu tiếng Việt, so giá nhà cung cấp, theo dõi giá, quyền, hạn mức, nhật ký, cảnh báo). Màn hình và mục sổ tay đi cùng bản v890.

## v890
- Lô chi MB: đính tệp zip UNC cả lô

## v889
- Chức danh, giờ làm, bảo hiểm và thực tập trên phiếu onboard

## v888
- Nhắc sinh nhật sắp tới qua Zalo

## v887
- Chụp trang sổ công thức thành phiếu

## v886
- Lô chi MB: đính tệp zip UNC cả lô

## v884
- Khai bảng giá mua
- Một giá mua chung cho Bảng giá, Gom yêu cầu mua và Kế hoạch mua hàng
- Việc mua hàng chỉ tới người làm Thu mua

## v883
- Điền nhanh phiếu điều chuyển
- Nhận một chuyến hàng gồm nhiều phiếu nhập kho
- Xuất điều chuyển hàng sang kho khác

## v882
- Nhận tin việc qua Zalo riêng
- Xem ai đã nhận tin Zalo riêng

## v881
- Hao sơ chế của nguyên liệu trong kế hoạch mua hàng
- Kế hoạch mua hàng cho bánh theo mùa

## v880
- Chụp trang sổ công thức thành phiếu
- Đề xuất công thức bánh mới
- Kế toán lên mã và ghi sổ phiếu đề xuất

## v879
- Thông báo dạng thẻ ảnh bánh trên trang đặt bánh

## v878
- Đối soát thẻ tín dụng: dòng Meta tự nối với bút toán Chi phí Meta

## v877
- Món nước pha tại quầy trừ nguyên liệu theo công thức
- Xuất kho phục vụ bán hàng: chốt bao bì, nguyên liệu tại điểm bán

## v876
- Mạng Wifi đổi, ghim điểm làm lệch
- Duyệt yêu cầu nhân sự

## v875
- Bạn đồng hành trên màn Chấm công
- Tặng đậu tích phước cho đồng nghiệp
- Góc tĩnh: lần chuỗi tịnh tâm, gõ mõ tịnh khẩu

## v874
- Không đổi thao tác: máy gửi AI phần không đổi (luật, sổ tay trả lời khách, danh sách món) theo cách Anthropic đọc lại từ bộ nhớ đệm với giá thấp, để trợ lý trả lời khách, Gợi ý cho Sales và Điền từ chat tốn ít tiền hơn. Gợi ý cho Sales không đọc lại hội thoại khi khách chưa nhắn thêm. Chi phí AI tính đúng giá đọc, ghi bộ nhớ đệm.

## v873
- Pháp ngữ hôm nay và Thở 3 nhịp trên màn Chấm công

## v872
- Không đổi thao tác: tài khoản AI (Anthropic) hết số dư thì máy nghỉ gọi 15 phút mỗi lần, Chat tư vấn khách ghi "Tài khoản AI của tiệm hết số dư" trên hội thoại thay vì ghi lỗi mỗi phút; nạp xong tự chạy lại. Lịch kéo đơn Pancake 5 phút gặp lượt kéo đơn xa đang chạy thì bỏ lượt êm, nút Đồng bộ báo chờ 1 phút. Lượt đọc site qua GitHub ghi đúng tệp, dòng của lỗi.

## v871
- Đề nghị nạp tiền trước (Duyệt chi trước) và lưu làm mẫu

## v870
- Nhận tin việc qua Zalo riêng
- Xem ai đã nhận tin Zalo riêng

## v869
- Ca phát sinh theo giờ tháng và nhật ký sửa giờ
- Bảng chấm công, khoá kỳ, xuất gửi Phòng Nhân sự

## v868
- Hoàn cọc khách đã chuyển vào TK cá nhân Giám đốc
- Kế toán ghi sổ hoàn cọc khi TK cá nhân chưa nối sao kê

## v866
- Đối soát: dòng chưa có hoá đơn bán và đọc lại tệp tải tay bị lỗi
- Đối soát thẻ tín dụng: dòng Meta tự nối với bút toán Chi phí Meta
- Đối soát thẻ tín dụng: soạn chứng từ chi cho khoản không thuộc Meta

## v865
- Tải lại app khi có bản mới
- Xem Có gì mới và việc của bộ phận sau mỗi bản
Mới: Nút tải lại tròn trên đầu trang, bong bóng báo bản mới có gì và việc của bộ phận bạn. | Tải lại app khi có bản mới
Mới: Bảng Bản mới hiện một lần sau khi tải lại, chỉ mở sẵn việc của bộ phận mình. | Xem Có gì mới và việc của bộ phận sau mỗi bản
Mới: Màn Các bản đã lên để xem lại các bản trước. | Xem Có gì mới và việc của bộ phận sau mỗi bản
Việc Sales / Quầy: Máy quầy mở app cả ngày: thấy nút tròn chấm đỏ thì lưu xong việc rồi bấm Tải lại ngay. | Tải lại app khi có bản mới
Việc Bếp / Kho: Sau mỗi bản, đọc Việc của bạn trên bảng Bản mới rồi bấm Đã đọc. | Xem Có gì mới và việc của bộ phận sau mỗi bản
Việc Kế toán / Thu mua: Sau mỗi bản, đọc Việc của bạn trên bảng Bản mới rồi bấm Đã đọc. | Xem Có gì mới và việc của bộ phận sau mỗi bản
Việc Marketing: Sau mỗi bản, đọc Việc của bạn trên bảng Bản mới rồi bấm Đã đọc. | Xem Có gì mới và việc của bộ phận sau mỗi bản

## v864
- Đóng thư hoá đơn nhà cung cấp trên Việc cần làm
- Ai nhận việc nhắc người mới chưa gửi hồ sơ

## v863
- Thiết bị và bảo trì: vệ sinh, báo hỏng, sửa tủ đông, tủ mát, máy lạnh

## v862
- Gỡ hoá đơn đã nối nhầm vào phiếu chi
- Dự chi công nợ: đợt trả nhà cung cấp ngày 10 và 20

## v861
- Lô chi MB: tên ngân hàng có chi nhánh và khai tài khoản ngay trên lô
- Lô chi MB: MB trừ cả lô một dòng sao kê

## v860
- Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn

## v859
- Kế hoạch mua hàng cho bánh theo mùa
- Nhập dự bán cả mùa cho bánh theo mùa
- Xuất và nhập Excel kế hoạch mua hàng
- Nhập phiếu đề xuất công thức từ Excel

## v858
- Hồ sơ chi từ tài khoản công ty có hoá đơn đến sau

## v850
- Bán hàng tặng: lập đơn và chọn lý do tặng
- Quản lý duyệt hàng tặng tại quầy
- Giám đốc duyệt đơn hàng tặng

## v849
- Không đổi thao tác: sửa lượt đọc chi phí Meta hết giờ từ 15/12 (đọc ngày mới trước, đọc bù số tin nhắn và đơn từng 7 ngày). Màn Quảng cáo Meta tự có số sau lượt đọc kế tiếp.

## v848
- Tài khoản máy cho GitHub đọc site

## v847
- Không đổi thao tác: Kiểm bánh tab cao 44 px, nút xoá dòng gõ nhầm 44 x 44 có nhãn đủ dấu, hộp Thêm bánh và Bánh còn bán có nút Đóng, phím Esc đóng hộp (#793).

## v846
- Sức khoẻ hệ thống trên Hôm nay của giám đốc
- Hôm nay của giám đốc: việc chờ anh, bộ phận, chi phí AI

## v845
- Không đổi thao tác: bấm Trang chủ, lùi hay đổi lọc khi Hồ sơ thanh toán, Lô chi đang tải thì lời đáp cũ không còn vẽ đè màn mới (#793).

## v844
- Lãi và quảng cáo Food App: GrabFood, ShopeeFood

## v843
- Phương án quảng cáo GrabFood (nháp)

## v842
- Lãi và quảng cáo Food App: GrabFood, ShopeeFood

## v841
- Ghi chính thức hàng loạt người thử việc từ iPOS
- Ghi nhận hết thử việc của người chuyển từ iPOS

## v840
- Sửa đơn chat ngay ở màn Đơn hàng Madeleine
- Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn

## v839
- Xuất hoá đơn công ty (hoá đơn đỏ, VAT) cho khách
- Tặng quà khách VIP: nhắc đóng đợt đã hết hạn
- Sao kê chưa có chứng từ: tiền đơn web và chữ VAGABOND1

## v838
- Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán
- Gỡ hoá đơn đã nối nhầm vào phiếu chi

## v837
- Nhận đơn khách gọi món tại bàn qua QR
- Chọn tiếng chuông báo đơn gọi món tại bàn

## v835
- Báo cáo BC19: đơn web đến từ Google và các kênh khác

## v827
- Hôm nay của giám đốc: việc chờ anh, bộ phận, chi phí AI
- Trần chi AI mỗi ngày

## v826
- Thử việc và thời hạn hợp đồng trên phiếu onboard
- Cài đặt nhân sự: email Phòng Nhân sự và thử việc mặc định

## v825
- Nối hoá đơn về sau vào phiếu chi trả trước

## v824
- Ca phát sinh theo giờ tháng và nhật ký sửa giờ
- Bảng chấm công, khoá kỳ, xuất gửi Phòng Nhân sự

## v823
- Bánh mùa Giáng sinh trên web: sốt chấm và lịch nhận

## v822
- Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn

## v821
- Lời mời thêm ngày sinh nhận quà (banner Mời vào Club)
- Khách ghi ngày sinh ngay trong giỏ hàng web

## v820
- Chọn tin Zalo cho từng nhóm nhận tin
- Tin Zalo máy tự gửi buổi sáng
- Tin Zalo máy tự gửi buổi tối và theo nhịp
- Tin Zalo gộp theo giờ và nhật ký cuối ngày

## v819
- Hôm nay: khách đã muốn mua mà chưa xong

## v818
- Cà thẻ tại quầy cho bill còn nợ

## v817
- Lô chi MB cho hồ sơ TK công ty và hoàn ứng

## v816
- Madeleine: trợ lý đọc tư liệu mới, học câu mẫu Sales
- Câu mẫu trợ lý: duyệt, rút từ hội thoại cũ, mở chủ đề tự gửi
- Bộ đề trợ lý: chấm 88 câu, so mô hình Muse Ember

## v815
- Không đổi thao tác: thanh tiến độ trên trang xác nhận đơn web (Nhận đơn, Thanh toán, Nhận bánh) không còn gạch nối đâm vào vòng tròn đang chờ, gạch nằm đúng giữa chấm

## v814
- Xếp lịch làm việc theo tuần

## v813
- Xem lại việc Đã hoàn thành: ai làm, lúc nào

## v812
- Bản tin sáng Telegram cho giám đốc

## v811
- Tin cảm ơn báo điểm chỉ gửi người đặt

## v810
- Đặt bánh web cho khách tại quầy: Trả tại cửa hàng

## v809
- Madeleine: trợ lý báo vì sao chờ duyệt, hỏi anh hay chị, gửi thẻ món

## v808
- Cà thẻ tại quầy cho bill còn nợ

## v807
- Dữ liệu hao hụt: tin thứ Hai và báo cáo đủ danh sách
- Ghi số cân thật để tính được hao hụt

## v802
- Tin VIỆC CẦN LÀM trên Zalo và màn Việc được nhắc
- Xác nhận hàng chuyển về kho tôi

## v801
- Thu tiền đơn web khách trả tại quầy

## v800
- Mở Cài đặt nhân sự cho quản lý không phải Kế toán
- Cài đặt nhân sự: một ô, tìm nhanh theo nhóm

## v799
- Logo ngân hàng, thẻ, ví khi khách thanh toán

## v798
- Hồ sơ giám đốc tự duyệt

## v797
- Đối soát Grab for Business, Xanh SM, Be, thẻ Shinhan tải tay hằng tháng

## v796
- Khoá kỳ tự động và gửi tệp tính lương
- Biến động nhân sự: báo nghỉ việc, đổi lương, cấp quản lý
- Phép đã dùng từ iPOS
- Hồ sơ giám đốc tự duyệt
- Bảng chấm công, khoá kỳ, xuất gửi Phòng Nhân sự
- Hoàn thiện hồ sơ nhân sự của người mới

## v795
- Đơn sỉ web: ngày làm của Bếp

## v794
- Logo ngân hàng, thẻ, ví khi khách thanh toán

## v793
- Nhân viên: danh sách, thử việc sắp hết
- Nhập ngày chính thức, kỳ thử việc từ iPOS
- Đổi ảnh đại diện
- Duyệt hồ sơ chuyển từ iPOS

## v792
- Đề xuất onboard người mới và gửi Phòng Nhân sự
- Đánh giá thử việc và báo Phòng Nhân sự ký hợp đồng
- Ghi nhận hết thử việc của người chuyển từ iPOS
- Cài đặt nhân sự: email Phòng Nhân sự và thử việc mặc định
- Máy kiểm hồ sơ nhân sự
- Duyệt hồ sơ nhân sự người mới
- Hoàn thiện hồ sơ nhân sự của người mới

## v791
- Madeleine: Đổi món và gợi ý theo đúng ý khách

## v790
- Madeleine: form và Gửi món chỉ có món bán lẻ

## v789
- Madeleine: huỷ đơn, báo khách và hoàn tiền

## v788
- Không đổi thao tác: nút Chấm công lớn đầu phân hệ Nhân sự đổi sang nền xanh ngọc sáng, đồng hồ nằm đúng giữa vòng tròn

## v787
- Pháp ngữ hôm nay và Thở 3 nhịp trên màn Chấm công

## v786
- Đơn sỉ web: ngày làm của Bếp
- Đơn sỉ web: chốt ngày giao và nhóm Đơn sỉ trên Kiểm bánh

## v785
- Lô chi MB: gửi BGĐ, UNC cả lô và chia sẻ UNC
- Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô

## v784
- Trang từng bánh: nút Đặt bánh mở thẳng đúng bánh

## v783
- Không đổi thao tác: Chat tư vấn khách xếp chat khách mới nhắn (trợ lý chưa xếp loại) lên đầu danh sách như trước bản v782; Khiếu nại đang chờ trả lời vẫn trên cùng

## v782
- Madeleine: loại chat, Gợi ý cho Sales và tự điền nháp đơn

## v781
- Madeleine: sửa đơn đã lên, giữ mã đơn

## v780
- Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô

## v779
- Không đổi thao tác: đăng bài, WhatsApp, Chat tư vấn khách, gửi đơn thật và chi phí quảng cáo gọi Meta bằng Graph API v25.0 (v21.0 bị Meta tắt ngày 21/01/2027)

## v778
- Madeleine: lên đơn thẳng vào ERP, mã đơn VGB

## v777
- Chưa ưng chữ AI: Sửa bằng AI theo góp ý, đổi câu mở bài, sửa giọng văn
- AI học giọng viết từ Kho bản thảo

## v776
- Giám đốc sửa nội dung gốc bài đăng: chép xuống các kênh và báo người gửi

## v775
- Madeleine: nối hồ sơ khách và tự nối khi trùng số WhatsApp

## v774
- Tin tự động: Zalo không gửi được thì gửi WhatsApp

## v773
- In phiếu nhập kho đã có số thực nhận

## v772
- Hoá đơn chưa trừ kho và trừ bù

## v771
- Đơn sỉ web: chốt ngày giao và nhóm Đơn sỉ trên Kiểm bánh

## v770
- Trang Khách sỉ: quán mới đăng ký thử croissant Échiré

## v769
- Không đổi thao tác: sửa lỗi nút Gửi món báo "Chưa tải được món" và số đếm sổ tin Zalo tự động trên Frappe bản mới

## v768
- Chữ ký CQT trên hoá đơn mua và tải XML từ M-Invoice

## v767
- Khách chọn nhận mã qua Zalo hoặc WhatsApp
- Chỉ khách nhận quà chào mừng và dùng mã thành viên
- Ưu đãi đơn đầu tiên trên web: bật, tắt, mức giảm, mã Zalo

## v766
- Madeleine: gửi món dạng thẻ có ảnh

## v765
- Đối soát beFood: tải tay Báo cáo kinh doanh

## v764
- Ô Bếp làm trên Kiểm bánh chỉ bên Sales nhập
- BTP sẵn và Đủ decor trừ ngay khi bếp nhập Bếp làm

## v763
- Gửi đơn thật về Meta để quảng cáo học đúng
- Quảng cáo Meta: chiến dịch, khung giờ, gợi ý ngân sách
- Tạo mã truy cập Meta cho hệ thống

## v762
- Không đổi thao tác: nút Đặt bàn, Khách sỉ, Thành viên trên đầu trang web khách không còn hiện vòng viền thứ hai khi rê chuột hay chọn bằng bàn phím.

## v761
- Madeleine: gửi form đặt bánh để khách tự điền

## v760
- Madeleine: Điền từ chat

## v759
- Web đặt bánh: chọn ngày nhận trên lịch tháng

## v758
- Madeleine: xem lại đơn đã đặt và tiền của đơn

## v757
- Madeleine: tin tự động gửi khách và mời đánh giá Google

## v756
- Ảnh bài đăng bị mờ: cỡ ảnh tối thiểu

## v755
- Madeleine: Điền từ chat

## v754
- Việc của ca: xong việc mới được Ra ca
- Công việc: theo dõi, chấm điểm, điểm tháng

## v753
- Madeleine: ô còn thiếu, địa chỉ gợi ý và sổ địa chỉ tự có

## v752
- Madeleine: lên đơn thẳng vào ERP, mã đơn VGB

## v751
- Không đổi thao tác: ô tìm khách trên màn Tính tiền lại xổ danh sách khách ở giao diện mới (gõ tên, mã khách, MST hay số điện thoại), báo rõ khi máy chủ lỗi; nút Lưu và Lưu và thêm khách tiếp theo trên phiếu Thêm khách nhận quà bấm được lại; nút Hoá đơn mới, Chốt ca trên danh sách hoá đơn bấm trúng biểu tượng cũng chạy.

## v750
- Mời nhân viên và tài khoản Phòng Nhân sự
- Mời người mới từ đề xuất onboard và cấp quản lý
- Gói quyền tự xếp khi mời nhân viên theo bộ phận
- Chấm công: vào ca, ra ca

## v749
- Nối tin Facebook, Instagram, Zalo vào Madeleine

## v748
- Đơn hàng Madeleine: mọi đơn, giao hàng và thu tiền trên một màn

## v747
- Madeleine: lên đơn thẳng vào ERP, mã đơn VGB

## v746
- Cài đặt trợ lý (khoá, hạn mức lượt hỏi, mô hình AI)

## v745
- Không đổi thao tác: AI đọc hồ sơ ứng viên, trợ lý hướng dẫn, AI soạn chữ bài đăng và trợ lý soạn câu trả lời khách chuyển sang mô hình Claude Sonnet 5.5 vì Anthropic đã ngừng Sonnet 4.5 từ 30/11/2026. Hồ sơ đang báo lỗi mô hình thì bấm Chấm lại.

## v744
- Hoá đơn tách một món thành nhiều dòng

## v743
- Nối tin Facebook, Instagram, Zalo vào Madeleine

## v741
- Đề xuất onboard người mới và gửi Phòng Nhân sự
- Mời nhân viên và tài khoản Phòng Nhân sự

## v740
- Không đổi thao tác: Chuyển lại tiền dư và Đối soát nhận khoản OnePay khách trả thẻ ngay trên web (bảng kê mang mã đơn web), cùng nút, cùng màn.

## v739
- Nối tin Facebook, Instagram, Zalo vào Madeleine

## v738
- Trang Thành viên, Đặt bàn, Ứng tuyển: giao diện theo trang chủ
- Web đặt bánh: khách chọn màu bánh Candle

## v737
- Không đổi thao tác: sửa lỗi Biên tập web báo "Nhãn không có trong danh sách cho phép" khi lưu ở thẻ Trang và chữ.

## v736
- Trang từng bánh, từng ưu đãi, từng vị trí tuyển: Google đọc được, có tiêu đề riêng
- Blog: viết, xem thử và đăng bài trong Biên tập web

## v735
- Madeleine: trả lời tin Facebook, Instagram, Zalo, WhatsApp

## v734
- Madeleine: trả lời tin Facebook, Instagram, Zalo, WhatsApp
- Madeleine: lên đơn và gửi QR thanh toán
- Madeleine: bật kênh và chọn cách trợ lý trả lời

## v733
- Duyệt bút toán máy soạn cho tiền đối tác về
- Ghi tiền khách trả trước (cọc) từ sao kê
- Lập bút toán tay theo định khoản mẫu

## v732
- Đề xuất món mới và Kế toán tạo mã

## v731
- Web đặt bánh: khách chọn màu bánh Candle
- Trang thành viên: lịch sử đơn bánh đủ đơn online và mua tại cửa hàng

## v728
- Tài xế GreenSM huỷ đơn giao: tìm tài xế mới
- Khách xin xuất hoá đơn công ty khi đặt giao trên web
- Lướt hàng chip lọc trên máy tính
- Đề xuất onboard người mới và gửi Phòng Nhân sự
- Chuyển lại tiền dư khi khách trả OnePay ở đơn cũ

## v727
- Chuyển tiền trước, giám đốc duyệt sau: máy tự ghi nhận đã thanh toán

## v726
- Báo điểm Club cho khách nhiều điểm

## v725
- Không đổi thao tác: trang từng bánh (/mon) hiện câu mô tả soạn cho Google thay câu mẫu, có đường dẫn về trang mùa và danh sách bánh cùng mùa; trang /in-season có thêm danh sách bánh cho Google đọc.

## v724
- Không đổi thao tác: hàng chip lọc màn Vận đơn trên điện thoại dọc lướt ngang được trở lại, không bị cắt mép phải.

## v723
- Bảng Kiểm bánh giao diện mới: Tại quầy, Web nhận, Tủ bán thành phẩm
- Nhập mẻ refill và xem đơn đặt xa ngày
- Bảng Kiểm bánh: ba ô Web nhận, ngày kia theo BTP sẵn
- Tab Đặt bánh trước: ngày mai theo phiếu, ngày kia theo Đủ decor

## v722
- Thanh Đang xem và bảng chọn mục trên trang đặt bánh
- Web không hiện số điện thoại, khách nhắn Zalo
- Trang Khách sỉ: quán mới đăng ký thử croissant Échiré

## v721
- Tìm nhanh một mục trong màn Cài đặt

## v720
- Chấm công: vào ca, ra ca
- Lịch làm việc và gửi yêu cầu
- Xếp lịch làm việc theo tuần
- Cài đặt chấm công: điểm làm, ca, loại nghỉ, người phụ trách
- Web đặt bánh: thẻ bánh trừ đơn web đang giữ, đơn huỷ tự huỷ trên web

## v718
- Gắn sao kê ngân hàng cho bút toán
- Sao kê chưa có chứng từ: lập bút toán hoặc gắn bút toán có sẵn
- Lập bút toán tay theo định khoản mẫu
- Ghi sổ, đổi tài khoản, huỷ bút toán

## v717
- IndexNow: báo Bing ngay khi trang đổi nội dung

## v716
- Trang đặt bánh: in sẵn nội dung các trang còn lại cho Google, Bing và trợ lý AI
- Tiêu đề và mô tả trên Google của từng trang

## v715
- Tặng quà khách VIP: Lên đơn tặng và Sao chép đơn tặng
- Tặng quà khách VIP: Huỷ tặng, Đã nhận và hoá đơn Hàng tặng

## v714
- Trang bánh theo mùa: in sẵn nội dung cho Google, Bing và trợ lý AI

## v713
- Cài đặt nhân sự: một ô, tìm nhanh theo nhóm
- Báo cáo nhân sự tổng quan
- Mẫu lịch: lưu tuần đã xếp và xếp theo mẫu
- Xuất Excel ở các màn Nhân sự
- Nhắc quên chấm công qua Zalo
- Lịch làm việc và gửi yêu cầu
- Duyệt yêu cầu nhân sự
- Bảng chấm công, khoá kỳ, xuất gửi Phòng Nhân sự
- Quyền nhân sự: ai được dùng nút nào

## v712
- Không đổi thao tác: trang chủ, trang bánh theo mùa và trang đặt trước có thêm dòng tiêu đề chính (H1) in sẵn cho Bing và các máy tìm kiếm không chạy JavaScript; khách vào trang không thấy gì khác.

## v711
- Dự chi công nợ: soạn đợt theo ngày chi
- Dự chi công nợ: đợt trả nhà cung cấp ngày 10 và 20
- Dự chi công nợ: sau khi giám đốc duyệt đợt
- Đọc Lịch dự chi và lịch chi hằng tháng

## v710
- Tặng quà khách VIP: Lên đơn tặng và Sao chép đơn tặng
- Tặng quà khách VIP: lọc danh sách, ngân sách đợt, mẫu lời chúc

## v709
- Trang bánh theo mùa: tiêu đề và mô tả trên Google
- Biên tập web: tiêu đề, mô tả trên Google và đường link của từng bánh

## v708
- Chip, thanh nút và bàn phím trong giao diện mới
- Tạo vận đơn và giao bánh cho khách
- Lên danh sách tặng quà khách VIP

## v707
- Chip, thanh nút và bàn phím trong giao diện mới

## v706
- Chấm công: vào ca, ra ca
- Đăng ký ca
- Cài đặt chấm công: điểm làm, ca, loại nghỉ, người phụ trách
- Quyền nhân sự: ai được dùng nút nào

## v705
- Biên tập web: số dĩa, nĩa tặng của từng bánh
- Web đặt bánh: số dĩa, nĩa tặng tối đa theo cỡ bánh

## v704
- Quên mật khẩu, đặt lại mật khẩu
- Tải lại app khi có bản mới
- Chip, thanh nút và bàn phím trong giao diện mới

## v703
- Chuyển hồ sơ nhân viên đang làm từ iPOS HRM
- Chấm công: vào ca, ra ca
- Lịch làm việc và gửi yêu cầu
- Duyệt yêu cầu nhân sự
- Xếp lịch làm việc theo tuần
- Bảng chấm công, khoá kỳ, xuất gửi Phòng Nhân sự
- Cài đặt chấm công: điểm làm, ca, loại nghỉ, người phụ trách
- Nhân viên: danh sách, thử việc sắp hết
- Ghi nhận hết thử việc của người chuyển từ iPOS
- Biên tập web: kích thước và khẩu phần của từng bánh

## v702
- Đánh giá thử việc và báo Phòng Nhân sự ký hợp đồng
- Nhân viên: danh sách, thử việc sắp hết
- Cài đặt nhân sự: tiêu chí và nhắc đánh giá thử việc
- Đề xuất onboard người mới và gửi Phòng Nhân sự

## v701
- Hoàn thiện hồ sơ nhân sự của người mới
- Duyệt hồ sơ nhân sự người mới
- Cài đặt nhân sự: mục hồ sơ bắt buộc, ẩn và nén ảnh

## v700
- Quên mật khẩu, đặt lại mật khẩu
- Vì sao không đăng nhập được
- Chip, thanh nút và bàn phím trong giao diện mới

## v699
- Đề xuất onboard người mới và gửi Phòng Nhân sự
- Cài đặt nhân sự: email Phòng Nhân sự và thử việc mặc định

## v698
- Khuyến mãi trên bill gọi QR: voucher Grab và tặng bánh
- Chip, thanh nút và bàn phím trong giao diện mới

## v697
- Bánh mùa vụ trên web: trần mỗi ngày và ngưng nhận một ngày
- Thẻ Bánh: chọn đồ kèm theo mỗi bánh
- Ảnh bánh trên web tự thu nhỏ khi tải lên
- Nội dung và ảnh hộp, túi, thiệp của bánh mùa Giáng sinh

## v696
- Bánh mùa Giáng sinh trên web: gộp size, loại bánh và nhãn size
- Bánh mùa Giáng sinh trên web: sốt chấm và lịch nhận
- Nội dung và ảnh hộp, túi, thiệp của bánh mùa Giáng sinh

## v695
- Không đổi thao tác: trang đặt bánh của khách đổi cỡ chữ (không chữ nào dưới 13 px), chữ phụ sáng hơn, tab Tại quầy dùng phông Qualy, thẻ "Đã thêm vào giỏ" mới, nút Xem giỏ hiện đủ chữ.

## v694
- Hỏi lại khi còn dòng chưa đánh dấu Đã đếm lúc nhập kho

## v693
- Không đổi thao tác: trang đặt bánh đọc số Có sẵn hôm nay và Tại quầy qua bộ đệm của máy chủ (tính lại sau 30 giây, một lượt cho cả site), tab trình duyệt đang ẩn thì ngừng hỏi máy chủ, hiện lại thì đọc ngay; để site không chạm trần thời gian máy chủ của gói (sự cố 25/11/2026). Độ trễ số trên web so với màn Kiểm bánh, Kiểm kho: trước bản này tới khoảng 1 phút; từ bản này thường tới khoảng 1 phút 35 giây (chu kỳ đọc của trình duyệt 60 tới 65 giây, cộng bản đệm tới 30 giây), lâu nhất khoảng 1 phút 50 giây khi máy chủ đang tính lại chậm. Đặt đơn vẫn kiểm tồn và giá thật, không dùng bản đệm.

## v692
- Link trang đặt bánh không còn chữ banh#
- Web đặt bánh: số dĩa, nĩa tặng tối đa theo cỡ bánh

## v691
- Ô chọn không bị ép chữ trên điện thoại
- Biểu tượng thay emoji và nút đủ to trong giao diện mới
- Ô chọn, hàng nút và chữ nhỏ trong giao diện mới

## v690
- Con số trên ô Trang chủ

## v689
- Lập biên nhận nộp tiền mặt
- Xem hoá đơn mua vào và hoá đơn bán ra

## v688
- Hàng về chưa có hoá đơn: xem ở đâu
- Xem tiền hiện có từng tài khoản, từng két

## v687
- Không đổi thao tác: máy làm mới mã kết nối Zalo OA mỗi lần một lượt, Zalo từ chối mã thì nghỉ 10 phút thay vì gọi lại liên tục; dán Refresh token mới trong Cài đặt thì máy thử ngay; mỗi lần cập nhật app máy tự gỡ loại tin Zalo đã bỏ khỏi các nhóm nhận tin, để một tin cũ không chặn lưu trang Cài đặt

## v685
- Con số trên ô Trang chủ

## v684
- Web đặt bánh: ô Phường giao theo phường mới
- Web đặt bánh: biên nhận mới và nút Mở app ngân hàng
- Web đặt bánh: tin Zalo xác nhận đơn cho khách

## v683
- Không đổi thao tác: sửa hiển thị giao diện mới đang thử (màu vùng đồng hồ, số trên ô nhóm, thanh nút đáy, hộp chọn, nút đóng); trên máy tính có bàn phím, phím Esc đóng hộp đang mở

## v682
- Web đặt bánh: thẻ Thành viên dưới ô số điện thoại

## v681
- Web đặt bánh: lời chúc và thiệp chọn cho từng chiếc bánh
- Web đặt bánh: ghi chú chọn nhanh cho bếp và người giao
- Web đặt bánh: thẻ tóm tắt đơn và cách thanh toán
- Biên tập web: thay ảnh mẫu cờ, thiệp, phụ kiện và nến số
- Trang chọn bánh: dòng Mua thêm phụ kiện và chữ mới của trang Thông tin đơn hàng

## v680
- Hoá đơn in: mã voucher Grab, lề hai bên, mã QR nhỏ hơn
- Mã chứng từ từ 01/12/2026: tiền tố, năm tháng ngày, số thứ tự

## v679
- Bật giao diện mới Nghệ sĩ công nghệ cho một tài khoản (đang thử)

## v678
- Chuyển khoản - Shinhan tại quầy
- Khách chuyển khoản ngay tại bàn, bill tự chốt
- Khuyến mãi trên bill Tạm tính
- Voucher Grab Dine-Out: giảm đúng phần tiệm chịu
- Tin Zalo đối soát: tệp đọc lỗi gửi nhóm Hệ thống
- Web đặt bánh: ngày đã chọn hết bánh thì báo hết, không tự đổi ngày
- Web đặt bánh: dĩa, nĩa tặng kèm thành món trên đơn

## v677
- Bảng Kiểm bánh: ba ô Web nhận, ngày kia theo BTP sẵn
- Tab Đặt bánh trước: ngày mai theo phiếu, ngày kia theo Đủ decor
- Tích điểm cho bill gọi món tại bàn

## v676
- Món chỉ làm cho đợt cuối tuần không cần Đủ decor
- Tab Đặt bánh trước: ngày mai theo phiếu, ngày kia theo Đủ decor
- Đợt món cuối tuần (tab Đặc biệt tuần này)
- Nhập mẻ refill và xem đơn đặt xa ngày
- Đơn web: chỉ thanh toán trước, miễn phí giao trong bán kính 7 km
- Thẻ Bánh: dị ứng và bảo quản

## v675
- Dọn tin tiền vào, tiền ra chưa có chứng từ
- Đối soát chi phí quảng cáo Meta và bút toán tháng

## v674
- Đưa công cụ dụng cụ vào dùng: phân bổ một lần hay nhiều tháng
- Bảng kê chi phí trả trước 242
- Phân bổ chi phí trả trước hằng tháng
- Đối soát chi phí quảng cáo Meta và bút toán tháng
- Chi phí quảng cáo Meta theo ngày
- Tạo mã truy cập Meta cho hệ thống

## v673
- Chọn tiền về khi trùng số tiền
- Cấn trừ hoá đơn phí đối tác theo đối soát
- Cách hạch toán cấn trừ công nợ: chọn đúng đường theo trường hợp
- Đối chiếu tiền về của đối tác giao đồ ăn

## v672
- AI học giọng viết từ Kho bản thảo
- Bài Threads dài tự tách thành chuỗi bài nối tiếp
- Đăng bài kênh Sonneto trên cùng màn Bài đăng
- Đăng Google Posts: Cập nhật, Ưu đãi, Sự kiện
- Bánh nổi bật và bánh theo mùa lên Google

## v670
- Hệ thống tự đăng Facebook, Instagram, Threads, Zalo OA
- Đăng ngay bài đã hẹn giờ
- Đăng tay bài đã duyệt và ghi Đã đăng
- Sổ chủ đề, thẻ và gắn sao trong Kho bản thảo
- Chân bài (CTA) theo chủ đề
- Chữ đậm, nghiêng và biểu tượng trong chữ đăng
- AI soạn chữ theo giọng văn The Vagabond
- Gửi giám đốc duyệt bài đăng
- Dải chip trạng thái đầu màn Bài đăng
- Nhóm món và combo ở tab Tại quầy đặt giao
- Mã đơn WEBORDER và O2O

## v669
- Không đổi thao tác: bản gộp để deploy một lần v666 (#578), v667 (#579, #580), v668 (#581); hướng dẫn nằm ở các mục của từng bản bên dưới

## v668
- Gợi ý mua thêm trên trang đặt bánh
- Duyệt món đi kèm và mức giữ bánh khô tại bếp
- Cỡ ảnh bài Facebook

## v667
- Đợt món cuối tuần (tab Đặc biệt tuần này)
- Tab Tại quầy gọn hơn và dọn cuối trang đặt bánh
- Chuyển lại tiền dư khi khách trả OnePay ở đơn cũ

## v666
- Hoá đơn điều chỉnh giảm của nhà cung cấp
- Quy đổi đơn vị dòng hoá đơn theo phiếu nhập
- Vì sao không nối được phiếu nhập kho vào hoá đơn
- Nối phiếu nhập kho với hoá đơn mua

## v665
- Hệ thống tự đăng Facebook, Instagram, Threads, Zalo OA
- Kho bản thảo thay cho gửi ghi chú qua lại
- Soạn và duyệt bài đăng mạng xã hội
- Đăng tay bài đã duyệt và ghi Đã đăng

## v664
- Miễn phí giao đơn giao của quầy
- Gắn Google Analytics cho trang web khách
- Chọn tiếng chuông báo đơn gọi món tại bàn
- Âm báo tiền chuyển khoản về

## v663
- Gửi thử tin WhatsApp
- Kích hoạt WhatsApp và hộp thư hoá đơn
- Đơn giao của quầy: khách đặt trên web, quầy xác nhận và gọi xe
- Tick bán Tại bàn và Giao ở Biên tập menu
- Mã ưu đãi đơn giao của quầy
- Màu Robin egg và nút vệ tinh trên trang đặt bánh
- Miễn phí giao đơn giao của quầy

## v662
- Soạn và duyệt bài đăng mạng xã hội
- Đăng tay bài đã duyệt và ghi Đã đăng

## v661
- Bật tin Zalo tự động cho khách
- Xem và sửa mức giảm của tin Zalo ưu đãi

## v660
- Nhập mẻ refill và xem đơn đặt xa ngày
- Xem lại bảng Kiểm bánh ngày cũ và bánh bán sau giờ chốt

## v659
- Khách trả một đơn bằng nhiều phương thức
- Đơn web khách trả thẻ OnePay ghi lên đơn
- In bảng quà chào mừng để ở quầy
- Thanh Đang xem và bảng chọn mục trên trang đặt bánh

## v658
- Trang thành viên The Vagabond Club: hạng, điểm, hạn điểm
- Ảnh trang đăng nhập The Vagabond Club
- Tạo sự kiện bán vé trên web (Vé sự kiện)
- Thanh Đang xem và bảng chọn mục trên trang đặt bánh
- Khách sự kiện: danh sách khách và đánh dấu đã vào cửa

## v657
- Đề xuất công thức bánh mới
- Kế toán lên mã và ghi sổ phiếu đề xuất
- Đề xuất điều chỉnh công thức đang dùng
- Hoàn tất lệnh sản xuất
- Tải lại app khi có bản mới

## v656
- Đề xuất công thức bánh mới
- Kế toán lên mã và ghi sổ phiếu đề xuất
- Đề xuất điều chỉnh công thức đang dùng

## v655
- Xin chuyển nguyên liệu từ kho tổng về bếp
- Xuất điều chuyển hàng sang kho khác
- Hoàn tất lệnh sản xuất
- Vì sao không hoàn tất được lệnh sản xuất
- OnePay nối theo số đơn Pancake và tự đối chiếu lại mỗi giờ
- Nhận đơn khách gọi món tại bàn qua QR
- In hoá đơn, in tạm tính, phiếu làm món và tem món

## v654
- Tin Bánh có sẵn hôm nay gửi khi nào
- Tin Zalo Bánh có sẵn hôm nay
- Nhãn XML và PDF trên Hoá đơn mua vào
- Hoá đơn nhà cung cấp tự đính từ hộp thư hoadon@
- Thêm dự chi và xem tiền khả dụng theo ngày
- Đọc Lịch dự chi và lịch chi hằng tháng
- Dự chi công nợ: đợt trả nhà cung cấp ngày 10 và 20
- Soát và duyệt đợt dự chi công nợ

## v653
- Dự chi công nợ: đợt trả nhà cung cấp ngày 10 và 20
- Hoá đơn nhà cung cấp tự đính từ hộp thư hoadon@
- Soát và duyệt đợt dự chi công nợ
- Xem ai đổi BTP sẵn, Đủ decor, Bếp làm
- Tin Zalo Bánh có sẵn hôm nay
- Khách không có Zalo nhận mã xác thực qua WhatsApp
- Kích hoạt WhatsApp và hộp thư hoá đơn
## v652
- Biên tập menu theo điểm bán và ảnh món
- Khách dùng điểm thành viên khi đặt bánh trên web
- Chương trình nhân điểm (ví dụ thứ Năm trên web x2)
- Bật tin Zalo tự động cho khách

## v651
- Đối soát nhà cung cấp tự động qua hộp thư doisoat@

## v650
- Hoàn tất lệnh sản xuất
- Vì sao không hoàn tất được lệnh sản xuất
- Gom yêu cầu mua thành đơn mua

## v649
- Ra lệnh sản xuất từ kế hoạch
- BTP sẵn và Đủ decor trừ ngay khi bếp nhập Bếp làm
- Web đặt bánh: tab Có sẵn hôm nay và tab Đặt bánh trước
- Vì sao không hoàn tất được lệnh sản xuất
- Đối soát nhà cung cấp tự động qua hộp thư doisoat@

## v648
- Hoàn tất lệnh sản xuất
- Bill chưa khớp đối tác
- Chọn tin Zalo cho từng nhóm nhận tin
- Vì sao không hoàn tất được lệnh sản xuất

## v647
- Đặt banner ảnh trên trang đặt bánh
- Chỉ khách nhận quà chào mừng và dùng mã thành viên
- Đối chiếu tiền về của đối tác giao đồ ăn
- Bill chưa khớp đối tác
- In mã QR bàn theo khu
- Nhận đơn khách gọi món tại bàn qua QR

## v646
- Bếp đếm 10 món mỗi sáng: Đếm hôm nay
- Cài đặt tự động hoá: việc máy soạn sẵn
- Các việc máy soạn sẵn và giờ quá hạn
- Gom yêu cầu mua thành đơn mua
- Tồn tối thiểu: hệ thống soạn sẵn hàng Kho tổng cần mua
- Ra lệnh sản xuất từ kế hoạch
- Hoàn tất lệnh sản xuất
- Xem việc cần làm
- Xem tin Zalo đã gửi cho khách và vì sao tin không đi
- Nhập mẻ refill và xem đơn đặt xa ngày
- Đối soát bill trả chuyển khoản mọi điểm bán

## v645
- Cấp mã đền bù cho khách gặp sự cố
- Ưu đãi đơn đầu tiên trên web: bật, tắt, mức giảm, mã Zalo
- Đơn web khách trả thẻ OnePay ghi lên đơn
- Biên tập menu theo điểm bán và ảnh món
- Áp mã quà chỉ người nhận được dùng
- Bật tin Zalo tự động cho khách
- Các kịch bản ưu đãi tự động theo hành trình khách
- Đọc báo cáo ưu đãi Zalo thứ Hai
- Trang Ưu đãi trên web: ưu đãi nào hiện, sửa ở đâu
- Xem hoa hồng giới thiệu của nhân viên

## v644
- Đưa bánh lên web: ảnh, mô tả, ẩn hiện
- Đối soát nhà cung cấp tự động qua hộp thư doisoat@

## v643
- Nhận đơn khách gọi món tại bàn qua QR

## v642
- Đối soát nhà cung cấp tự động qua hộp thư doisoat@

## v641
- Đối soát nhà cung cấp tự động qua hộp thư doisoat@

## v640
- Biên tập menu theo điểm bán và ảnh món
- Nhận đơn khách gọi món tại bàn qua QR

## v639
- Nhận đơn khách gọi món tại bàn qua QR

## v638
- Nhận đơn khách gọi món tại bàn qua QR
- Xem hoa hồng giới thiệu của nhân viên
- Đơn web khách trả thẻ OnePay ghi lên đơn

## v637
- Đơn bánh thiết kế riêng: cọc, thẻ OnePay, giao bánh

## v636
- Đơn sỉ web: duyệt khách sỉ và giao đơn

## v635
- Không đổi thao tác: màn báo việc chưa làm chỉ đổi câu chữ, chỉ dẫn tới đúng màn người đọc mở được.

## v634
- Khách trả công nợ hoặc phiếu đề nghị thanh toán bằng thẻ OnePay

## v633
- Khách trả công nợ hoặc phiếu đề nghị thanh toán bằng thẻ OnePay

## v632
- Điểm bán tự nhận theo tài khoản và bảng giá riêng từng điểm

## v631
- Đơn bánh thiết kế riêng: cọc, thẻ OnePay, giao bánh
- Đơn sỉ web: duyệt khách sỉ và giao đơn
