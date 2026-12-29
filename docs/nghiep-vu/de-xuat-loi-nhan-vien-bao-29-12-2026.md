# Sửa tận gốc năm lỗi nhân viên báo ngày 29/12/2026

Tài liệu bàn với Codex. Chưa có dòng mã nào. Dữ liệu trong tài liệu là số đếm, không có tên khách, mã giao dịch hay địa chỉ mạng thật.

## Tóm tắt nghiệp vụ

1. Đế bánh nằm ở Pastry nhưng máy bắt trừ ở Kho Sales. Bếp phải xoá dòng đế mới ghi được phiếu.
2. Wifi của Bếp Tổng đổi địa chỉ, cả ca sáng báo đỏ mà không ai được báo.
3. Tin "đơn chưa ghi sổ" gửi bốn lần một đêm, hai cách đếm ra hai con số.
4. Tin không nhóm Zalo nào nhận thì mất, chỉ còn trong nhật ký lỗi.
5. Đơn tặng tới tay Giám đốc mà thiếu lý do, sai giá, không có chứng cứ để quyết.

Ngoài phạm vi: hạn mức bot Zalo (anh Việt 29/12: "Bot zalo kệ nó qua tháng mới nó chạy lại"). Không sửa chứng từ đã ghi sổ.

## 1. Bao bì trừ ở kho nào

### Nguyên nhân (đọc mã trên main 117e6668)
- `bao_bi_sx.doi_dong` kéo mọi mã nhóm Bao bì về kho nhận bánh, không xem kho nào có hàng. Luật QT-41 viết từ ca hộp và túi; đế cũng thuộc nhóm Bao bì nhưng do bếp giữ.
- Hook phiếu chạy ở mỗi lần lưu với `chi_kho_bep=True`, nên người chọn lại kho Pastry thì lần lưu sau bị kéo đi tiếp.

### Luật đề nghị (thay QT-41)
Một hàm thuần `chon_kho_bao_bi`, xét theo MÃ, cộng mọi dòng cùng mã trên phiếu:

| Trường hợp | Kho trừ |
|---|---|
| Người chọn tay một kho khác kho máy điền | Giữ nguyên |
| Kho bếp đang có đủ (kể cả kho nhận bánh cũng đủ) | Kho bếp, vì bếp là nơi dùng |
| Kho bếp không đủ, kho nhận bánh đủ | Kho nhận bánh |
| Không kho nào đủ, chỉ một kho có hàng | Kho đang có hàng, câu báo thiếu nêu tồn cả hai kho |
| Không kho nào đủ, cả hai có hàng | Kho có nhiều hơn. Không tự tách một mã ra hai kho |
| Cả hai bằng 0 | Kho nhận bánh như hôm nay, để phiếu xin hàng về đúng nơi |
| Bánh nhập thẳng kho bếp, lệnh qua kho dở dang | Như hôm nay |
| Bánh con của hộp theo mùa | Như hôm nay |

- **Phân biệt người chọn tay.** Phiếu có lệnh: kho trên dòng khác kho của cùng mã trong lệnh và khác hai kho máy có thể chọn là chọn tay. Nếu người chọn đúng một trong hai kho máy có thể chọn thì cần dấu riêng. Đề nghị: ô ẩn trên dòng phiếu ghi kho máy vừa đặt; lần lưu sau kho khác dấu thì là người đổi, máy không đụng nữa. Dấu mang theo kho nên chép phiếu không bị hiểu nhầm.
- **Lúc quyết.** Lệnh chỉ là dự kiến. Phiếu hoàn tất quyết lại theo tồn lúc đó, trước hook lô và mã thay thế. Lệnh cũ đã nộp đang mang kho nhận bánh ở dòng đế cũng được xét lại, vì hôm nay hook chỉ đổi dòng đang ở kho bếp.
- **Phiếu lùi ngày.** Đọc tồn tại ngày giờ của phiếu, không chỉ `Bin`.
- **Hai phiếu cùng lúc.** Máy chọn kho theo tồn đọc được; chốt âm kho vẫn là ERPNext lúc ghi sổ. Không khoá thêm.
- **Mọi đường chung một hàm:** `lenh_dat_kho`, `phieu_dat_kho`, `doc_lenh`, `phieu_tu_lenh`, `may_ghi_sx._hoan_tat`, màn Desk (`san_xuat_desktop`).
- **Thiếu dòng so với lệnh.** Phiếu hoàn tất bị xoá dòng bao bì thì nhắc ngay trên màn, không chặn, và hiện cho Kế toán. Nếu không, lần sau thiếu hàng người ta lại xoá dòng và giá vốn hụt mà không ai biết.

## 2. Mạng của điểm làm vừa đổi

### Nguyên nhân
- `bao_soat_diem` chỉ chạy 08:15, ca bếp vào từ 04:50.
- Tin `ns_diem_lech` không nhóm nào nhận.

### Luật đề nghị
- Sau mỗi lượt Vào ca, Ra ca phải chờ duyệt vì Wifi lạ, việc nền chạy lại đúng `soat_diem`. Ngưỡng báo sớm: 3 người khác nhau cùng một mạng lạ trong 3 giờ, đứng trong bán kính điểm, mạng cũ đã im. Không chép luật thứ hai.
- Mỗi cặp điểm và mạng báo một lần, cùng khoá với tin 08:15 để hai lượt không gửi hai tin.
- Tin tới người giữ Cài đặt chấm công, mở thẳng Điểm làm, có nút Thêm mạng này đang có. Thêm xong `tu_duyet_cham.chay` tự duyệt các lượt chờ như hiện nay.
- Máy KHÔNG tự thêm mạng (đã chốt 23/12).
- 5 giờ sáng chưa có Kế toán: giờ vào ca vẫn được ghi. Màn người chấm nói rõ "Đã ghi giờ vào. Wifi tiệm có thể vừa đổi, không cần chấm lại" khi mạng đó đã có nhiều đồng nghiệp cùng gặp.

| Trường hợp | Xử lý |
|---|---|
| Mạng 4G nhiều người dùng chung | Không báo: mạng từng gặp ngoài mọi điểm bị loại như hôm nay |
| Điểm có hai đường mạng, mạng cũ vẫn dùng | Không báo sớm, để lượt 08:15 xét |
| Máy không lấy được định vị | Không tính là bằng chứng để báo, lượt vẫn chờ duyệt |
| Điểm ít người, chưa đủ 3 | Lượt 08:15 với ngưỡng 2 người như hôm nay |
| Mạng đổi hai lần trong ngày | Mạng khác là khoá khác, báo lại |

## 3. Tin đơn chưa ghi sổ

### Nguyên nhân
`bao_dong_ghi_so` đếm một ngày, cả đơn Sales lẫn bill quầy. `canh_bao_don_treo` đếm 14 ngày tới HÔM QUA (`_loc_don_treo`), không có đơn hôm nay, không có bill quầy. Hai hàm, bốn lượt: 23:20, 23:45, 23:55, 07:30.

### Luật đề nghị
- **Một hàm đếm** cho cả tin, màn Đơn còn treo và ô ở Trang chủ, gồm đơn Sales và bill quầy đang bật tự ghi sổ.
- **Một tin mỗi tối, 23:55**, cho việc Sales và Kế toán làm được. Ghi rõ phần của hôm nay và phần còn từ ngày trước. Màn Đơn còn treo vẫn mặc định tới hôm qua; link trong tin mở đúng phạm vi tin đã đếm để hai con số khớp nhau.
- **23:20, 23:45 và 07:30 chỉ kêu khi MÁY kẹt**: còn đơn đủ điều kiện mà chưa ghi sổ. Bài học đêm 17/10 vẫn được giữ. Đơn chờ người thì ba mốc này im.
- **Đơn tặng tách khỏi tin này.** Chờ Giám đốc: chỉ báo Giám đốc, một lần mỗi ngày. Chưa khai xong: báo người lập. Chờ quản lý: báo đúng quản lý được chọn.
- Đơn đang được lượt ghi sổ khác xử lý (chuỗi chưa xong lúc 23:55) ghi là "máy đang ghi", không ghi là lỗi.

## 4. Tin không có nơi nhận

### Nguyên nhân
- `can_dong_trong_app` chỉ cho bốn mã trong `VAN_VAO_CHUONG` vào chuông khi không nhóm nào nhận. Mã khác chỉ thành một dòng Error Log.
- `chuong.BO_PHAN_TIN` không giao nhóm tin "Nhân sự" cho bộ phận nào ngoài Ban Giám đốc. Chỉ mở chuông cho mọi mã thì tin mạng đổi vẫn không tới Kế toán.

### Luật đề nghị
- Mọi mã tin có trong `kenh_zalo.TIN` mà không nhóm và không người nhận riêng nào nhận thì vào chuông của đúng bộ phận. Bỏ danh sách ngoại lệ, còn một luật.
- Tin nhóm Nhân sự: Kế toán xem được phần Cài đặt chấm công. Tin nói về một nhân viên cụ thể chỉ tới người có quyền duyệt của bộ phận đó, không mở cho cả phòng.
- Có dòng chuông thì không ghi Error Log "chưa có nhóm nhận". Mã không có trong `TIN`, hoặc bộ phận không có ai, thì vẫn ghi.
- Ca kiểm quét toàn bộ `TIN`: mã nào cũng phải có ít nhất một bộ phận đọc được. Mã mới quên khai thì đỏ.
- Giá trị trả về của `bao()` giữ nguyên nghĩa "có gửi Zalo", vì nơi khác đang dựa vào nó.

## 5. Đơn tặng

### Nguyên nhân
- **Cửa hở.** `ban_hang.tao_don_tay` nhận phương thức Hàng tặng mà không qua `_chan_tang_thieu`. Màn quầy (09) đưa sang bill khai tiếp, còn màn Nhập đơn tay của Sales (08, `dsTayLuu`) chỉ báo "Đã lưu đơn nháp" rồi về danh sách. Sales gõ lý do vào ô Mã tham chiếu, ô chữ duy nhất nhìn thấy.
- **Sai giá.** `hang_tang.truoc_khi_luu` xoá giảm giá ở hook `validate`, chạy SAU khi ERPNext đã cộng tổng. Tờ lưu ra có giảm giá 0 mà tổng vẫn là số đã giảm; tới lần lưu sau tổng mới về đủ giá, dấu vân đổi, đơn vừa duyệt có thể rơi về Chờ duyệt. Sẽ có ca bench chứng minh trước khi sửa.
- **Duyệt mù.** Màn duyệt không cho biết đơn có thật là đơn tặng không. Anh Việt 29/12: "anh cũng duyệt mù mờ ấy mà, bản thân anh cũng không biết đó có phải đơn tặng hay không".

### Luật đề nghị
**a. Một đường khai.** Nhập đơn tay chọn Hàng tặng thì ẩn ô Mã tham chiếu, lưu xong mở thẳng khối Hàng tặng đang có (`54-ly-do-tang.js`), như màn quầy. Không vẽ màn mới, không chặn lưu nháp. Đơn chưa khai xong mang chip "Chưa khai xong", KHÔNG vào hàng chờ của Giám đốc và không tính vào số chờ duyệt.

**b. Đủ giá ngay lần lưu đầu.** Xoá giảm giá ở `before_validate`; `tao_don_tay` không tính khuyến mãi, hạng khách và không trừ lượt voucher cho đơn tặng. Đơn đổi từ bán sang tặng thì trả lại lượt và điểm đã giữ. Đổi từ tặng về bán thì người lập chọn lại ưu đãi.

**c. Máy kiểm chứng cứ.** Một hàm thuần trả từng mục đạt, chưa đạt hoặc chưa đọc được:

| Mục | Đạt khi |
|---|---|
| Lý do và người nhận | Đã chọn lý do có sẵn và điền phần kèm theo |
| Người xin, quản lý | Quản lý khác người xin đã duyệt, đơn không đổi sau đó |
| Không có tiền khách trả | Không dòng tiền nào khớp mã đơn, không phiếu thu, không cọc, không số dư đã trừ |
| Chứng cứ theo loại | Đền bù: ảnh và đơn gốc của đúng khách. Giveaway: tên chương trình. Đối tác, KOL: tên người nhận |
| Tần suất | Người nhận và người xin không vượt mức trong 90 ngày |
| Giá trị | Không vượt mức của một đơn |

"Chưa đọc được" (sao kê lỗi, thiếu số điện thoại) không bao giờ được coi là đạt.

**d. Màn duyệt chia hai nhóm:** Đủ chứng cứ, và Cần xem kèm đúng lý do cần xem. Trong nhóm đầu có Chọn tất cả rồi Duyệt.

**e. Tự duyệt là công tắc riêng, mặc định TẮT.** Bật thì chỉ duyệt đơn đủ mọi mục và dưới mức tiền. Đây là đường tự ghi sổ (H10.5) nên chỉ anh Việt bật, sau khi thấy mục d chạy thật và chốt mức tiền. Lời anh ngày 29/12 là cho phép duyệt tám đơn đang chờ, KHÔNG được hiểu là đồng ý cho máy tự duyệt mãi. Dấu vết ghi "Máy duyệt theo chính sách", không ghi tên Giám đốc.

Đơn cũ đã ghi sổ giữ nguyên. Đơn nháp cũ được xét bằng luật mới khi mở, không có bản vá sửa hàng loạt.

## 6. Cách làm

Một PR mã, tách từ main sau đợt gộp tối 29/12 vì đợt đó đang chạm cùng các tệp. Không màn mới. Ca bench cho mục 1 và 5: tồn, giá vốn, Nợ và Có của đơn tặng đối chiếu tới chứng từ nguồn. Ca khẳng định việc không được xảy ra: đơn thiếu chứng cứ không tự ghi sổ, máy không tự thêm mạng, kho chọn tay không bị đổi.

## 7. Câu hỏi cho Codex

1. Dấu "kho máy vừa đặt" trên dòng phiếu có phải cách chắc nhất để nhận ra người chọn tay không, kể cả phiếu dựng từ `make_stock_entry` và từ Desk?
2. Cả hai kho đều đủ thì chọn bếp. Có ca nào làm hộp, túi bị trừ sai không?
3. Đẩy lượt soát mạng vào sau lượt chấm: có nguy cơ làm chậm hay khoá giờ cao điểm không, nên gộp việc nền thế nào?
4. Ba mốc 23:20, 23:45, 07:30 chỉ kêu khi máy kẹt: còn đơn nào rơi giữa hai tin mà không ai thấy không?
5. Chuông mở cho mọi mã: mã nào lộ tiền hoặc chuyện nhân sự cho người không được xem?
6. Kiểm chứng cứ đơn tặng còn thiếu đường gian lận nào? Đơn tặng đi từ Pancake, Tạo đơn trong chat, bill tạm tính đổi phương thức có lọt cửa nào không?
7. Còn trường hợp nào năm mục trên chưa nói tới?
