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
Một hàm thuần `chon_kho_bao_bi`. Ý chính: **kho đang ghi trên dòng mà đủ hàng thì để nguyên, bất kể máy hay người đặt; chỉ khi không đủ mới đổi.** Nhờ vậy không cần dấu "ai đặt kho", và phiếu cũ không có dấu vẫn xử đúng (Codex vòng 1, câu 1).

"Kho máy được chọn" chỉ gồm kho nguyên liệu bếp của lệnh và kho nhận bánh.

| Trường hợp | Kho trừ |
|---|---|
| Kho trên dòng không phải một trong hai kho máy được chọn | Giữ nguyên, kể cả thiếu |
| Kho trên dòng đủ hàng | Giữ nguyên |
| Kho trên dòng không đủ, kho kia đủ | Đổi sang kho kia, báo rõ đã đổi mã nào từ đâu sang đâu |
| Không kho nào đủ | Kho có nhiều hơn. Bằng nhau, kể cả cùng bằng 0, thì kho nhận bánh. Câu báo thiếu nêu tồn cả hai kho, không tự tách |
| Dòng để trống kho | Kho bếp trước, rồi áp các dòng trên |
| Bánh nhập thẳng kho bếp, lệnh qua kho dở dang | Như hôm nay |
| Bánh con của hộp theo mùa | Như hôm nay |

- **Ca sinh ra luật.** Đế: lệnh mới ghi kho bếp, bếp đủ, giữ. Hộp, túi: lệnh mới ghi kho bếp, bếp bằng 0, đổi sang kho nhận bánh. Lệnh cũ mang đế ở kho nhận bánh, tồn 0, đổi về bếp. Người chọn lại Pastry thì Pastry đủ, giữ.
- **Hệ quả chấp nhận.** Người chọn tay một trong hai kho mà kho đó không đủ thì máy đổi sang kho đủ và báo. Giữ nguyên chỉ dẫn tới một phiếu không ghi sổ được.
- **Đủ hàng là gì.** Nhu cầu tính bằng đơn vị kho (`qty * conversion_factor`). Tồn là tồn DÙNG ĐƯỢC tại ngày giờ của phiếu, đọc bằng đúng hàm của `lo_hang`: mã theo lô bỏ lô tắt, lô quá hạn; mã không theo lô dùng `_ton_khong_lo`. Không chép phép tính tồn thứ hai.
- **Nhiều dòng cùng mã.** Dòng ở kho ngoài hai kho trên giữ riêng, không tính vào nhu cầu. Các dòng còn lại cộng nhu cầu theo kho đang ghi; dòng trước lấy trước, dòng sau xét trên phần còn.
- **Đã chọn lô hay gói lô.** Lô, gói thuộc kho đang ghi, nên dòng đó không đổi kho. Thiếu thì để hook lô báo như hôm nay.
- **Lúc quyết.** Lệnh chỉ là dự kiến; phiếu hoàn tất quyết lại theo tồn lúc đó, trước hook lô và mã thay thế.
- **Hai phiếu cùng lúc.** Chốt âm kho vẫn là ERPNext lúc ghi sổ. Không khoá thêm.
- **Mọi đường chung một hàm:** `lenh_dat_kho`, `phieu_dat_kho`, `doc_lenh`, `phieu_tu_lenh`, `may_ghi_sx._hoan_tat`, màn Desk (`san_xuat_desktop`), phiếu sao chép.
- **Thiếu dòng so với lệnh.** Phiếu hoàn tất bị xoá dòng bao bì thì nhắc ngay trên màn, không chặn, và hiện cho Kế toán. Nếu không, lần sau thiếu hàng người ta lại xoá dòng và giá vốn hụt mà không ai biết.

## 2. Mạng của điểm làm vừa đổi

### Nguyên nhân
- `bao_soat_diem` chỉ chạy 08:15, ca bếp vào từ 04:50.
- Tin `ns_diem_lech` không nhóm nào nhận.

### Luật đề nghị
- **Lúc chạy.** Sau commit của mọi lượt đã ghi mà mạng chưa khai cho điểm nào, KHÔNG phụ thuộc lượt đó có chờ duyệt hay không: chế độ Wifi cộng Định vị nhận luôn người đứng đúng chỗ, mà đó là bằng chứng mạnh nhất. Việc nền gộp, tối đa một lượt mỗi 5 phút, không chạy trong khoá của người chấm.
- **Luật báo sớm** là tham số riêng của cùng hàm `soat_diem`: chỉ đọc lượt 3 giờ gần nhất, 3 người khác nhau cùng một mạng lạ, đứng trong bán kính điểm, không lượt nào ở mạng cũ kể từ lần đầu thấy mạng mới.
- **Lượt 08:15 giữ nguyên**: 7 ngày, ít nhất 2 người VÀ 3 lượt, bỏ gợi ý khi mạng cũ vẫn được dùng nhiều bằng hoặc hơn mạng mới.
- Loại 4G vẫn đọc đủ 7 ngày, nhưng chỉ với các mạng lạ đang xét, không đọc toàn bộ lượt.
- Mỗi cặp điểm và mạng báo một lần, cùng khoá với tin 08:15 để hai lượt không gửi hai tin.
- Tin tới người giữ Cài đặt chấm công, mở thẳng Điểm làm, có nút Thêm mạng này đang có. Thêm xong `tu_duyet_cham.chay` tự duyệt các lượt chờ như hiện nay.
- Máy KHÔNG tự thêm mạng (đã chốt 23/12).
- 5 giờ sáng chưa có Kế toán: giờ vào ca vẫn được ghi. Màn người chấm nói rõ "Đã ghi giờ vào. Wifi tiệm có thể vừa đổi, không cần chấm lại" khi mạng đó đã có nhiều đồng nghiệp cùng gặp.

| Trường hợp | Xử lý |
|---|---|
| Mạng 4G nhiều người dùng chung | Không báo: mạng từng gặp ngoài mọi điểm bị loại như hôm nay |
| Điểm có hai đường mạng, mạng cũ vẫn dùng | Không báo sớm. Lượt 08:15 có thể gợi ý khi mạng cũ được dùng ít hơn |
| Máy không lấy được định vị | Không tính là bằng chứng để báo, lượt vẫn chờ duyệt |
| Điểm chỉ có 2 người | Lượt 08:15 gợi ý khi đủ 3 lượt; mỗi người mới chấm một lượt thì chưa. Lượt vẫn nằm ở hàng chờ duyệt, quản lý thấy bằng chứng đồng nghiệp cùng mạng |
| Người bấm Thêm mạng này khi gợi ý báo sớm chưa đạt ngưỡng 7 ngày | `ap_goi_y_diem` tính lại bằng cả hai luật, luật nào còn đứng thì áp |
| Mạng đổi hai lần trong ngày | Mạng khác là khoá khác, báo lại |

## 3. Tin đơn chưa ghi sổ

### Nguyên nhân
`bao_dong_ghi_so` đếm một ngày, cả đơn Sales lẫn bill quầy. `canh_bao_don_treo` đếm 14 ngày tới HÔM QUA (`_loc_don_treo`), không có đơn hôm nay, không có bill quầy. Hai hàm, bốn lượt: 23:20, 23:45, 23:55, 07:30.

### Luật đề nghị
- **Một hàm đếm** cho cả tin, màn Đơn còn treo và ô ở Trang chủ, gồm đơn Sales và bill quầy đang bật tự ghi sổ.
- **Một tin mỗi tối, 23:55**, cho việc Sales và Kế toán làm được. Ghi rõ phần của hôm nay và phần còn từ ngày trước. Màn Đơn còn treo vẫn mặc định tới hôm qua; link trong tin mở đúng phạm vi tin đã đếm để hai con số khớp nhau.
- **23:20, 23:45 và 07:30 chỉ kêu khi MÁY kẹt**: còn đơn đủ điều kiện mà chưa ghi sổ. Bài học đêm 17/10 vẫn được giữ. Đơn chờ người thì ba mốc này im.
- **Chia theo TRẠNG THÁI, không theo phương thức Hàng tặng:**

| Đơn tặng đang | Ai nhận |
|---|---|
| Chưa khai xong, hoặc bị từ chối | Người lập; quá một ngày thì thêm quản lý cửa hàng |
| Chờ quản lý | Đúng quản lý được chọn |
| Chờ Giám đốc | Giám đốc, một lần mỗi ngày |
| Đã duyệt mà chưa ghi sổ được | Kế toán, nằm trong nhóm máy kẹt như đơn thường, kèm lý do ghi sổ hỏng |

- Ca chốt: mọi đơn nháp không huỷ, không tạm tính phải rơi vào đúng một dòng người nhận.
- Đơn đang được lượt ghi sổ khác xử lý (chuỗi chưa xong lúc 23:55) ghi là "máy đang ghi", không ghi là lỗi.

## 4. Tin không có nơi nhận

### Nguyên nhân
- `can_dong_trong_app` chỉ cho bốn mã trong `VAN_VAO_CHUONG` vào chuông khi không nhóm nào nhận. Tin gửi đích danh người giữ việc đã có chuông riêng (`nguoi_giu.bao_chuong`) và giữ nguyên. Các tin còn lại chỉ thành một dòng Error Log.
- `chuong.BO_PHAN_TIN` không giao nhóm tin "Nhân sự" cho bộ phận nào ngoài Ban Giám đốc. Chỉ mở chuông cho mọi mã thì tin mạng đổi vẫn không tới Kế toán.
- Chuông chỉ lọc theo nhóm mã và phòng ban, không kiểm quyền trên từng chứng từ. Nên không thể mở cả nhóm Nhân sự cho một phòng.

### Luật đề nghị
- Mọi mã tin có trong `kenh_zalo.TIN` mà không nhóm và không người nhận riêng nào nhận thì vào chuông của đúng bộ phận. Bỏ danh sách ngoại lệ, còn một luật.
- Tin đã có người giữ việc nhận chuông riêng thì không thêm dòng chuông chung.
- Tin Nhân sự phân tuyến theo TỪNG MÃ, dùng đúng hàm quyền của màn nguồn:

| Mã | Ai đọc trong chuông |
|---|---|
| `ns_diem_lech` | Người mở được Cài đặt chấm công (`la_cai_dat_ns`) |
| `ns_khoa_ky`, `ns_gui_luong`, `ns_bien_dong`, `ns_ho_so_qua_han` | Kế toán, Giám đốc (`la_ke_toan_gd`) |
| `ns_quen_cham`, `ns_viec_nhac`, `ns_viec_khong` | Chính người đó và quản lý xếp lịch của bộ phận người đó, gửi chuông riêng |
| `ns_viec_danh_gia` | Người có quyền xem điểm của đúng bộ phận, gửi chuông riêng |
| `ns_ung_vien_moi`, `ns_ung_vien_qua_han` | Người mở được màn Tuyển dụng |

- Có dòng chuông thì không ghi Error Log "chưa có nhóm nhận". Mã không có trong `TIN`, hoặc bộ phận không có ai, thì vẫn ghi.
- Ca kiểm quét toàn bộ `TIN`: mã nào cũng có tuyến. Với mỗi mã Nhân sự và mã có tiền, thêm ca người ĐƯỢC xem và người KHÔNG được xem. Mã mới quên khai thì đỏ.
- Giá trị trả về của `bao()` giữ nguyên nghĩa "có gửi Zalo", vì nơi khác đang dựa vào nó.

## 5. Đơn tặng

### Nguyên nhân
- **Cửa hở.** `ban_hang.tao_don_tay` nhận phương thức Hàng tặng mà không qua `_chan_tang_thieu`. Màn quầy (09) đưa sang bill khai tiếp, còn màn Nhập đơn tay của Sales (08, `dsTayLuu`) chỉ báo "Đã lưu đơn nháp" rồi về danh sách. Sales gõ lý do vào ô Mã tham chiếu, ô chữ duy nhất nhìn thấy.
- **Sai giá.** `hang_tang.truoc_khi_luu` xoá giảm giá ở hook `validate`, chạy SAU khi ERPNext đã cộng tổng. Tờ lưu ra có giảm giá 0 mà tổng vẫn là số đã giảm; tới lần lưu sau tổng mới về đủ giá, dấu vân đổi, đơn vừa duyệt có thể rơi về Chờ duyệt. Sẽ có ca bench chứng minh trước khi sửa.
- **Duyệt mù.** Màn duyệt không cho biết đơn có thật là đơn tặng không. Anh Việt 29/12: "anh cũng duyệt mù mờ ấy mà, bản thân anh cũng không biết đó có phải đơn tặng hay không".

### Luật đề nghị
**a. Một đường khai.** Nhập đơn tay chọn Hàng tặng thì ẩn ô Mã tham chiếu, lưu xong mở thẳng khối Hàng tặng đang có (`54-ly-do-tang.js`), như màn quầy. Không vẽ màn mới, không chặn lưu nháp. Đơn chưa khai xong mang chip "Chưa khai xong", KHÔNG vào hàng chờ của Giám đốc và không tính vào số chờ duyệt.

**b. Đủ giá ngay lần lưu đầu.** Hai việc tách nhau:
- Giảm giá: xoá ở `before_validate`; `tao_don_tay` không tính khuyến mãi, hạng khách và không trừ lượt voucher cho đơn tặng. Đơn đổi từ bán sang tặng thì trả lại lượt và điểm đã giữ. Đổi từ tặng về bán thì người lập chọn lại ưu đãi.
- Giá từng món: máy chủ đang nhận thẳng giá từ màn Nhập đơn tay. Đơn tặng lấy giá bán theo bảng giá của điểm rồi giá chung, dùng lại `diem_ban.ap_gia_diem` và `ap_gia_chung`, cả khi tạo mới lẫn khi đổi từ bán sang tặng. Món chưa có giá, giá riêng của khách sỉ, combo không xác minh được thì đơn vẫn lưu, mang mục "Giá chưa xác minh" và vào nhóm Cần xem.
- Đơn tặng đã ghi sổ không đụng.

**c. Máy kiểm chứng cứ.** Một hàm thuần trả từng mục đạt, chưa đạt hoặc chưa đọc được:

| Mục | Đạt khi |
|---|---|
| Lý do và người nhận | Đã chọn lý do có sẵn và điền phần kèm theo |
| Người xin, quản lý | Quản lý khác người xin đã duyệt, đơn không đổi sau đó |
| Không có tiền khách trả | Không dòng tiền nào khớp mã đơn, không phiếu thu, không cọc, không số dư đã trừ |
| Chứng cứ theo loại | Đền bù: ảnh và đơn gốc của đúng khách. Giveaway: tên chương trình. Đối tác, KOL: tên người nhận |
| Giá từng món | Khớp bảng giá máy chủ |
| Tần suất | Người nhận và người xin không vượt mức trong 90 ngày |
| Giá trị | Không vượt mức của một đơn |

**Chứng cứ còn hiệu lực lúc ghi sổ.** Dấu vân hiện chỉ gồm tổng tiền, mã món và số lượng. Thêm một dấu chứng cứ riêng: khách, người nhận, loại, mã và câu lý do, đơn gốc, ảnh, quản lý duyệt, giá từng món. Đổi bất kỳ mục nào sau khi duyệt thì đơn về Chờ duyệt. Dấu riêng để đơn ĐÃ duyệt bằng dấu cũ không bị bắt duyệt lại. Tiền khách trả và tần suất thay đổi ngoài tờ đơn nên phải đọc lại ngay trước khi ghi sổ.

"Chưa đọc được" (sao kê lỗi, thiếu số điện thoại) không bao giờ được coi là đạt.

**d. Màn duyệt chia hai nhóm:** Đủ chứng cứ, và Cần xem kèm đúng lý do cần xem. Trong nhóm đầu có Chọn tất cả rồi Duyệt.

**e. Tự duyệt là công tắc riêng, làm sau, mặc định TẮT.** Khi bật thì chỉ duyệt đơn đủ mọi mục và dưới mức tiền. Đây là đường tự ghi sổ (H10.5) nên chỉ anh Việt bật, sau khi thấy mục d chạy thật và chốt mức tiền. Lời anh ngày 29/12 là cho phép duyệt tám đơn đang chờ, KHÔNG được hiểu là đồng ý cho máy tự duyệt mãi. Dấu vết ghi "Máy duyệt theo chính sách", không ghi tên Giám đốc. Điều kiện trước khi bật, thiếu một là không bật được:
- Chính sách ghi thành văn bản, anh Việt duyệt đúng phạm vi: loại tặng nào, mức tiền một đơn, mức cộng dồn mỗi người nhận và mỗi ngày.
- Kiểm lại toàn bộ chứng cứ và mức cộng dồn dưới khoá, ngay trong giao dịch ghi sổ. Hai đơn của cùng người chạy cùng lúc thì đơn sau thấy đơn trước.
- Bench đối chiếu số tiền, đúng tài khoản Nợ và Có, thuế; đường ghi sổ hỏng và đường phát hành hoá đơn gửi lại không ghi hai lần.

PR mã lần này KHÔNG chứa đường tự duyệt, chỉ làm mục a tới d.

Đơn cũ đã ghi sổ giữ nguyên. Đơn nháp cũ được xét bằng luật mới khi mở, không có bản vá sửa hàng loạt.

## 6. Cách làm

Một PR mã, tách từ main sau đợt gộp tối 29/12 vì đợt đó đang chạm cùng các tệp. Không màn mới. Ca bench cho mục 1 và 5: tồn, giá vốn, Nợ và Có của đơn tặng đối chiếu tới chứng từ nguồn. Ca khẳng định việc không được xảy ra: đơn thiếu chứng cứ không tự ghi sổ, máy không tự thêm mạng, kho đang đủ hàng và kho ngoài hai kho máy được chọn không bị đổi.

## 7. Kết quả bàn với Codex

Vòng 1, SHA b49bc7f9: 8 góp ý, kiểm trên mã thấy đều đúng, đã đưa vào các mục trên.

| Góp ý | Sửa |
|---|---|
| Dấu kho không đủ cho phiếu cũ | Bỏ dấu, thay bằng luật kho đang ghi đủ thì giữ |
| Đủ hàng phải theo đơn vị kho và lô dùng được | Dùng hàm tồn của `lo_hang`, chốt ca bằng nhau và nhiều dòng |
| Soát mạng cả lượt không chờ duyệt | Chạy sau mọi lượt có mạng chưa khai, việc nền gộp |
| Mô tả sai ngưỡng 08:15 | Sửa đúng 2 người và 3 lượt, thêm ca |
| Đơn tặng đã duyệt mà ghi sổ hỏng bị rơi | Chia theo trạng thái, có ca chốt không sót |
| Tin nhân sự lộ chuyện riêng | Bảng phân tuyến theo từng mã |
| Giá món nhận từ màn hình | Lấy giá bảng giá ở máy chủ |
| Chứng cứ đổi sau khi duyệt | Dấu chứng cứ riêng, đọc lại trước khi ghi sổ |
| Mặc định tắt chưa phải đã qua cổng kế toán | Tách tự duyệt ra khỏi PR mã, ghi điều kiện bật |

Câu 6: bill tạm tính đổi phương thức đã có `_chan_tang_thieu`; Tạo đơn trong chat chỉ nhận ba cách trả, không có Hàng tặng. Cửa hở là `tao_don_tay`.
