# B2b.2: cửa đọc 25 ô Bán hàng, Khách hàng, Giao hàng

Bảng quyền theo bộ phận chỉ có tác dụng với ô nằm trong `quyen_vao_thuan.O_THU_DUOC` và trong ảnh chụp đã áp dụng. Chưa áp dụng thì kết quả, lỗi và truy vấn nghiệp vụ như cũ. Người chỉ được thêm ô được đọc trong công ty của mình, không có nút ghi; liên hệ của khách bị ẩn ở máy chủ và màn ghi rõ ai xem được.

| Ô | Cửa sản phẩm và ranh giới |
|---|---|
| EVT, EVSAP | `don_event.danh_sach`, `chi_tiet` gác EVT; hậu tố `_evsap` gác EVSAP. Hai cửa dùng lõi chung. Thêm ô chỉ đọc sự kiện có hoá đơn cùng công ty và không có đầu nối tiền khác công ty. Liên hệ, ghi chú và lịch sử bị che. `bo_phan_bam`, `tra_sau`, `bep_duyet_doi`, `huy` gọi lõi. Bộ chọn nguyên liệu và Việc cần làm có cửa hẹp giữ vai cũ. |
| QLDT | `so_don.danh_sach` gọi lõi từng nguồn, không gọi cửa DDT/BSI. Người có vai đọc nguồn như cũ khi DDT/BSI bị thu. Người thêm ô chỉ thấy đơn có chứng từ cùng công ty, không kéo nguồn ngoài, không ghi bù, không có nút thao tác hoặc liên hệ. Đi chung một đường với vai cũ: ngày giao đã dời trên vận đơn, giờ, tiền quầy đã thu, tiền và trạng thái phiếu đặt của đơn chat đọc như nhau; ca kiểm so nguyên dòng của mọi đơn mẫu giữa hai loại người xem. Tìm xa và DTO thao tác vẫn đòi vai cũ. In cờ (`co_banh.lay`) bị thu cùng ô này; người chỉ xem không có nút In cờ, Tạo cờ nhanh và không ghi ai đã mở đơn. In từ Đơn hàng qua `van_don.phieu_in_qldt`, bỏ QR, ảnh, liên hệ và ghi chú ở nhánh thêm ô. Không cấp link theo dõi hay QR thanh toán. |
| DDT | `thiet_ke_rieng.ds_don`, `xem` gác DDT. Lõi nhận công ty cho QLDT; chi tiết phải nằm trong tập đơn của màn. Phiếu thu và hoá đơn liên kết cùng công ty; không tạo QR mới. |
| TQV | Danh sách đợt, phiếu, chi tiết, danh mục, xem trước gác TQV. Người thêm ô chỉ thấy phiếu có căn cứ hoá đơn cùng công ty, che liên hệ ở máy chủ; xem trước không lưu hoặc gửi. Cửa chuẩn bị tin Zalo còn yêu cầu vai cũ. Không gọi cập nhật đơn nền từ giao diện chỉ đọc. |
| DATBAN | `dat_ban.ds_dat_ban` gác DATBAN; che điện thoại, email, ghi chú liên hệ. Đặt bàn là dữ liệu vận hành dùng chung theo điểm, không có company. Không xác nhận, huỷ hay ghi khách đến bằng quyền thêm ô. |
| BTM | `bien_tap_menu.mo` gác BTM; đọc menu đang chạy và nháp, che tài khoản người sửa. Không tự lưu nháp, không xuất bản. `menu_dang_chay` và trang khách giữ nguyên. |
| KM | `ds_ctkm_km`, `ds_combo_km` là cửa quản lý riêng. Cửa đọc lô, chi tiết, báo cáo, danh mục và cấu hình đơn đầu gác KM. Không đếm ghi bù, không sinh mã, báo cáo có hoá đơn theo công ty. Lõi tính giá và cửa Quầy/web/Hộp thư giữ quyền cũ. |
| GMBQR | `diem_in_qr`, `to_qr` gác GMBQR. Thêm ô chỉ kết xuất lại bàn trong sơ đồ đang có, không sửa sơ đồ hay phát sinh bản ghi mã. Luồng QR khách đã in giữ nguyên. |
| BSI | Hai cửa danh sách và chi tiết gác BSI. Lõi Đơn hàng và trang đặt sỉ không gác ô; vai cũ giữ SQL và kết quả. Người thêm ô chỉ đọc đơn trong danh sách, thuộc công ty mặc định; phiếu thu và hoá đơn liên kết cũng giới hạn công ty. Số tiền tiếp tục che theo vai cũ. Không mở giao, kiểm tiền, ghi sổ hoặc huỷ. |
| BSIKH | Khách và đăng ký là danh mục dùng chung, không có cột công ty. Giá dùng chung với trang khách/lên đơn giữ lõi không whitelist; lịch sử hoá đơn của người thêm ô lọc công ty trước gợi ý. Khách phải thuộc danh sách sỉ hoặc đăng ký đã liên kết. Logo và ảnh món tải qua cửa hẹp kiểm khách và quan hệ File; giấy phép và hợp đồng giá chỉ báo đã có, không mở. Ô tìm không dò theo số điện thoại. Không sửa quyền File cũ. Các nút sửa lấy vai Sales cũ. |
| HDG | Đã thêm cửa đọc cho báo giá, thư viện, mẫu, hợp đồng, lịch sử, phiếu thu và PDF. Hợp đồng/báo giá không có cột công ty: hồ sơ chưa nối hoá đơn dùng chung; hồ sơ đã nối chỉ đọc khi mọi hoá đơn thuộc công ty mặc định và không phải đơn event. Tổng, hoá đơn con và phiếu thu theo cùng phạm vi. Người ký, điện thoại, email, địa chỉ được che cả trong lịch sử sửa và tờ in; bản khách đã ký chỉ báo đã có, không mở, không nhúng vào tờ in. Vai cũ giữ đường cũ. Bản PDF chỉ đọc không có tài khoản nhận tiền, không gửi thư hoặc ghi bù. |
| DSCK | Bill và số tiền SePay cùng công ty; mã tham chiếu và ghi chú ngân hàng được che cho người thêm ô. Dò/gắn/gỡ vẫn theo vai cũ. Không ghi trong hàm đọc. |
| DSCOD | Vận đơn không có company: phải có hoá đơn hoặc đơn sỉ làm căn cứ, và mọi đầu nối đều cùng công ty. Thiếu căn cứ hoặc trộn công ty thì người thêm ô không đọc. Không mở xác nhận đã nhận tiền. Vai cũ giữ tập dữ liệu và truy vấn cũ. |
| PHIAPP | Tổng, chi tiết tháng và Excel dùng cùng tập vận đơn có căn cứ cùng công ty như DSCOD. Không thay trạng thái đối soát. |
| CBTT | Cảnh báo chỉ đọc hoá đơn và vận đơn cùng công ty. Liên kết mở hoá đơn vẫn theo vai thao tác cũ. |
| PHHUY | Cửa `don_huy.ds_phieu` gác đúng PHHUY; bỏ `ds_phieu_ht` không có màn gọi. Lõi vẫn nhận phạm vi và cờ chỉ đọc; không ghi bù điểm bán cho người thêm ô. Danh sách và Excel che tài khoản, mã giao dịch, nội dung chuyển khoản. Ảnh bằng chứng đi qua `tai_tep` kiểm công ty và quan hệ hồ sơ trước nội dung; uỷ nhiệm chi trên phiếu chi chỉ báo số tệp, không mở (HT cũng vậy); màn không dùng URL riêng cho người chỉ xem. |
| KH | Danh sách dùng cửa KH; hồ sơ, hạng và sổ điểm có cửa KH riêng. Cửa dùng chung giữ vai cũ và chỉ chặn khi mọi ô sử dụng đều bị thu tường minh. Quầy, Hộp thư, CRM và trang thành viên vẫn dùng lõi cũ. Màn hồ sơ mang ngữ cảnh khi mở từ KH. Người thêm ô chỉ đọc hoá đơn cùng công ty, không tính doanh số chuyển hệ chưa có căn cứ công ty, không ghi bù số dư điểm, không thấy liên hệ. Không mở sửa hồ sơ, gán hạng hoặc cộng điểm. |
| KSK | Sự kiện và vé là danh mục web chung, không có công ty; người thêm ô chỉ xem khách của sự kiện trong danh sách đang bán hoặc mới qua 14 ngày, che liên hệ, không đánh dấu vào cửa. Đăng ký Guest và mã vé đã gửi giữ nguyên. |
| VD | Danh sách, bộ lọc, chi tiết, phiếu in và ảnh có cửa VD cố định. Người thêm ô đọc tập vận đơn khách có chứng từ cùng công ty; không gọi Pancake lấy món, không ghi món bù hoặc dấu in; số điện thoại, địa chỉ, ghi chú, toạ độ và link hãng được che. Ảnh đi qua cửa nhận mã vận đơn và trường ảnh cố định, kiểm quan hệ File. Vai cũ giữ URL và hành vi cũ. Đơn hàng, bộ chọn và QR đã in không bị gác riêng VD. |
| CPX | Chi phí chưa có cột công ty: đường thêm ô lọc qua nhân viên có một công ty rõ ràng; thiếu hoặc mâu thuẫn công ty thì loại. Danh sách, tổng và Excel cùng phạm vi. Ảnh kiểm mã khoản chi, người khai và File gắn đúng phiếu. Không mở tạo, duyệt hoặc hoàn ứng. |
| OTP | Cửa màn cố định OTP; người thêm ô nhận thông báo “Đang ẩn. Chỉ quản lý được cấp mã xem được.”, không gọi hàm sinh mã. Cửa Quầy xin phép giữ quyền cá nhân cũ và chỉ chặn chung khi OTP lẫn POS bị thu. Không sửa thuật toán hoặc quyền thao tác hoá đơn. |
| TDW | Cửa màn riêng, lõi nhận phạm vi công ty; cửa Vận đơn/Quầy vẫn dùng vai cũ. Đơn web phải có hoá đơn cùng công ty ở mọi đầu nối. Đơn nguồn khác chỉ đọc bản lưu ERP có chứng từ cùng công ty, không kéo mạng; màn nói rõ giới hạn này. Không trả mã bill thẻ, không hiện nút thu/gỡ, không mở ca hoặc phương thức thu cho người thêm ô. Đơn chưa có căn cứ công ty không được đọc thêm. |
| DGQ | Giữ bộ lọc điểm, kênh và chặng cũ; người thêm ô chỉ đọc đơn có phiếu tạm tính hoặc hoá đơn cùng công ty, không mở bill sang cửa thao tác và không thấy nút xác nhận, gọi xe, giao. Khách đặt web và lịch kiểm xe giữ nguyên. |
| KBM | Mùa, định mức và hạn mức sản xuất là kế hoạch dùng chung, không có công ty; người thêm ô đọc số lượng nhưng không mở hồ sơ khách. Tổng kết mua bao bì lọc phiếu mua, phiếu nhận và kho theo công ty trước khi cộng. Lõi sau thao tác và phép kiểm tồn web không gác ô. Giao diện chỉ xem không xin đồng bộ, không lập mùa, sửa số, ngưng ngày hoặc bật/tắt bán. |

## Giới hạn

- Đơn, vận đơn, sự kiện, phiếu tặng chưa có chứng từ làm căn cứ công ty thì không hiện với người chỉ được thêm ô. Vai đọc cũ không bị thu hẹp.
- Chi phí xe chưa lưu công ty trên phiếu: phạm vi lấy từ hồ sơ nhân viên hiện tại, chỉ nhận người có đúng một công ty.
- Danh mục khách, sự kiện, đặt bàn, menu, khuyến mãi và kế hoạch mùa là dữ liệu dùng chung, không có công ty.
- Dòng xác nhận trước khi giao của Vận đơn: người chỉ được thêm ô chỉ thấy dấu trạng thái, không thấy người nhận hộ, số người đặt hay lời khách.

- Che liên hệ dùng một chỗ `che_lien_he.py`: ô có chữ thành "Đang ẩn", ô trống giữ trống, ghi chú gõ tay bỏ hẳn vì hay chép số điện thoại.
- Ảnh bằng chứng người lập phiếu đính, ảnh giao hàng vẫn xem được; máy không đọc được chữ nằm trong ảnh.

## Kiểm

- [Kiểm kê cửa](../../vagabond/khung/kiem_thu/cua_doc_b2b2.json): bộ quét đọc thân hàm thật; màn đã công bố gọi API mới mà chưa khai là đỏ.
- Ca khung `thu_quyen_b2b2_1.py`, `_2.py`, `_3.py`, `thu_che_lien_he.py`; ca giao diện `hanh_vi/quyen_b2b2*.cjs`; [ca bench](../../vagabond/khung/kiem_that/thu_quyen_b2b2.py) dùng chứng từ giả, đếm chứng từ và GL.
- Làm hỏng thử: `PYTHONPATH=/tmp/chanreq:. python3 -B cong_cu/dot_bien_b2b2.py`.
