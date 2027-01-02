/* Phần dùng CHUNG cho trang Cài đặt Vagabond trên Desk và màn "Cài đặt lõi và API"
 * trên app (v570).
 *
 * Anh Việt 04/10/2026: *"Mỗi lần em thêm gì trong trang này thì phải thêm cả
 * trên bản desk và bản app."* Nên mọi phép quyết định nội dung (chip tình trạng
 * kết nối, chip đầu mục, thẻ tóm tắt dữ liệu app tự ghi, ô tìm cài đặt, nhãn và
 * giải thích loại tin Zalo, tìm ngân hàng) nằm ở MỘT tệp này. Desk nạp nó trong
 * vagabond_settings.js, app nạp nó trong bep/51-cai-dat-loi.js. Sửa một chỗ là
 * cả hai nơi đổi theo.
 *
 * Tệp được nạp bằng thẻ script có thể hai lần trong một trang, nên chỉ dùng var
 * và không ghi đè khi đã có.
 */
// v596: điều kiện nạp lại dựa trên tongHop, hàm mới nhất; trang còn giữ bản cũ
// trong bộ nhớ (chưa tải lại sau deploy) vẫn nạp được bản mới.
// v604: thêm Tin nhận; điều kiện nạp lại đổi sang hàm mới nhất (tinTheoBoPhan).
// v648: ô tìm tin; hàm mới nhất là locTin.
// v817: Tin nhận tích theo danh mục gom; hàm mới nhất là maGom.
if (typeof VGB_CD === 'undefined' || !VGB_CD || !VGB_CD.tachTinNhan) {
// v562 Codex #417, #423: Loại tin và Chủ đề chỉ chọn từ danh mục (hai ô này
// read_only, không gõ tay được); máy chủ vẫn kiểm lại lúc lưu.
var VGB_ZALO_DANH_MUC = {
	loai_tin: ['thong_bao', 'viec', 'canh_bao', 'ban_tin', 'phat_hanh'],
	chu_de: ['kho', 'san_xuat', 'cong_no', 'ban_hang', 'hoa_don', 'don_web', 'dat_ban', 'tuyen_dung', 'phat_hanh', 'he_thong'],
};
// v568: anh Việt 04/10/2026, kèm ảnh hộp Chọn loại tin chỉ có mã ban_tin,
// canh_bao...: *"không có subtext để biết tin đó là tin gì"*. Mã vẫn là giá trị
// lưu (máy chủ kiểm theo mã); người dùng thấy tên, biểu tượng và một dòng giải
// thích. Tên và biểu tượng loại tin phải trùng kenh_zalo.LOAI (ca kiểm chốt).
var VGB_ZALO_NHAN = {
	loai_tin: {
		thong_bao: ['ℹ️', 'Thông báo', 'Tin cho biết, không cần làm gì: chứng từ đã ghi sổ, đơn đã giao.'],
		viec: ['✅', 'Việc cần làm', 'Có việc chờ người trong nhóm xử lý, ví dụ khoản trả trước chờ duyệt. Việc xong trước giờ gửi thì máy bỏ, không nhắc nữa.'],
		canh_bao: ['🚨', 'Cảnh báo', 'Sự cố cần xử lý ngay. Đây là loại DUY NHẤT vẫn gửi trong giờ im của nhóm.'],
		ban_tin: ['📊', 'Bản tin', 'Báo cáo định kỳ, ví dụ số liệu cuối ngày. Tin gom sau giờ im vẫn tới đủ, không phụ thuộc lựa chọn này.'],
		phat_hanh: ['🚀', 'Phát hành', 'App có bản mới: thêm gì, bộ phận cần làm gì.'],
	},
	chu_de: {
		kho: ['📦', 'Kho', 'Nhập, xuất, điều chuyển, kiểm kê, ngưỡng tồn.'],
		san_xuat: ['🧑‍🍳', 'Sản xuất', 'Phiếu yêu cầu, lệnh sản xuất, bảng bếp.'],
		cong_no: ['💳', 'Công nợ', 'Phải thu, phải trả, khoản chờ duyệt chi.'],
		ban_hang: ['🎂', 'Bán hàng', 'Đơn bán, chốt ca quầy.'],
		// v602: tách khỏi Bán hàng để chuông kẹt hoá đơn vào đúng nhóm kế toán.
		hoa_don: ['🧾', 'Hoá đơn', 'Đơn chưa ghi sổ được, hoá đơn điện tử chưa xuất. Nên chọn kèm loại Cảnh báo.'],
		don_web: ['🌐', 'Đơn web', 'Đơn đặt bánh trên trang web.'],
		dat_ban: ['🪑', 'Đặt bàn', 'Khách đặt bàn tại cửa hàng.'],
		// v622: hồ sơ ứng tuyển từ web, mã QR, quản lý thêm tay.
		tuyen_dung: ['🧑‍💼', 'Tuyển dụng', 'Hồ sơ ứng tuyển mới, hồ sơ quá 24 giờ chưa ai gọi.'],
		phat_hanh: ['🚀', 'Phát hành app', 'Tin bản mới của app.'],
		// v597: còi báo động thư hỏng đi Zalo thay webhook Lark nhóm quản trị.
		he_thong: ['🛠️', 'Hệ thống', 'Sự cố máy chủ, ví dụ thư không gửi được. Nên chọn kèm loại Cảnh báo.'],
	},
};
// v604: anh Việt 18/10/2026 bỏ thư cảnh báo nội bộ, mọi tin đi nhóm Zalo; mỗi nhóm
// tích đúng những tin cần nhận. Bản sao của kenh_zalo.TIN (mã -> [bộ phận, tên,
// giải thích]); ca thu_tin_zalo_604 so từng chữ với bản Python, sửa một bên phải
// sửa bên kia. Mã chỉ là giá trị lưu, người dùng chỉ thấy tên và giải thích.
var VGB_ZALO_BO_PHAN = ['Ban giám đốc', 'Hoá đơn, kế toán', 'Bán hàng, cửa hàng', 'Bếp', 'Thu mua', 'Kho', 'Nhân sự', 'Marketing', 'Hệ thống'];
// v817 (anh Việt 13/12/2026: "138 loại tin nhiều quá lại còn trùng nhau"): ô Tin nhận
// tích theo danh mục GOM, 35 loại tách theo bộ phận (v838 thêm C7 máy hỏng, quá hạn vệ sinh). Bản sao của kenh_zalo.TIN_GOP (mã gom ->
// [bộ phận, tên, giải thích, nhóm hiển thị, [mã nguồn]]); ca thu_gom_tin_zalo_817 so từng chữ.
var VGB_ZALO_TIN_GOP = {
	v1_bgd: ['Ban giám đốc', 'Phiếu chi chờ giám đốc duyệt', 'Gồm: Phiếu chi chờ giám đốc duyệt; Hồ sơ thanh toán chờ giám đốc duyệt.', 'Việc cần làm', ['bgd_app_cho_duyet', 'bgd_hstt_cho_duyet']],
	v13_bgd: ['Ban giám đốc', 'Kiểm kê chờ duyệt quá 3 ngày, lên giám đốc', 'Gồm: Phiếu kiểm kê chờ duyệt quá lâu (bậc 2).', 'Việc cần làm', ['bgd_kiem_ke_qua_han']],
	v17_bgd: ['Ban giám đốc', 'Việc giám đốc chờ duyệt', 'Gồm: Thiết kế chờ giám đốc duyệt; Giảm giá Food App chờ giám đốc duyệt; Ngân sách marketing chờ giám đốc duyệt; Lô chi chờ duyệt lệnh trên MB; Kiểm quỹ lệch quá 2 triệu, chờ giám đốc duyệt; Tệp đối soát tải tay chờ giám đốc duyệt; Đơn tặng chờ Giám đốc duyệt.', 'Việc cần làm', ['bgd_brief_cho_duyet', 'bgd_giam_gia_app', 'bgd_ke_hoach_cho_duyet', 'bgd_lo_chi', 'bgd_kiem_quy_lech', 'bgd_ds_tai_tay', 'bgd_tang_cho_duyet']],
	v18_bgd: ['Ban giám đốc', 'Ứng viên quá 3 ngày chưa ai gọi, lên giám đốc', 'Gồm: Hồ sơ ứng tuyển quá 3 ngày chưa ai gọi (lên giám đốc).', 'Việc cần làm', ['bgd_ung_vien_qua_han']],
	c2_bgd: ['Ban giám đốc', 'Tiền mặt lệch', 'Gồm: Két lệch tiền mặt khi chốt ca.', 'Cảnh báo khẩn', ['bgd_ket_lech']],
	c7_bgd: ['Ban giám đốc', 'Máy quá hạn vệ sinh quá 3 ngày, lên giám đốc', 'Gồm: Máy quá hạn vệ sinh quá lâu (bậc 2).', 'Cảnh báo khẩn', ['bgd_bao_tri_qua_han']],
	b1_bgd: ['Ban giám đốc', 'Bản tin tối cho giám đốc (23:50)', 'Gồm: Báo cáo cuối ngày (23:30); Tiền cuối ngày (23:35).', 'Bản tin', ['bgd_bao_cao_ngay', 'bgd_tien_cuoi_ngay']],
	b5_bgd: ['Ban giám đốc', 'Bản tin tiền tuần, điểm sáng tuần, lãi lỗ tháng', 'Gồm: Bản tin tiền tuần (thứ Hai 08:00); Điểm sáng trong tuần (thứ Sáu 08:00); Lãi lỗ tháng (ngày 05, 08:00).', 'Bản tin', ['bgd_tien_tuan', 'bgd_diem_sang_tuan', 'bgd_lai_lo_thang']],
	v1_kt: ['Hoá đơn, kế toán', 'Phiếu chi, đề nghị chi tới lượt bạn', 'Gồm: Đề nghị chi chờ duyệt hoặc bị trả lại; Hồ sơ thanh toán chờ kế toán kiểm; Hồ sơ thanh toán giám đốc đã duyệt, chờ chuyển tiền; Phiếu chi giám đốc đã duyệt, chờ chuyển tiền; Phiếu chi bị trả lại; Phiếu chi đã chuyển tiền và ghi sổ; Đề nghị chi đã chi xong.', 'Việc cần làm', ['kt_de_nghi_chi', 'kt_hstt_cho_kiem', 'kt_hstt_da_duyet', 'kt_app_da_duyet', 'kt_app_tra_lai', 'kt_app_da_chi', 'kt_de_nghi_chi_da_chi']],
	v2_kt: ['Hoá đơn, kế toán', 'Hoàn tiền cho khách', 'Gồm: Yêu cầu hoàn tiền chờ chi; Đã hoàn cọc cho khách, đã ghi sổ.', 'Việc cần làm', ['kt_hoan_tien', 'kt_hoan_coc_xong']],
	v3_kt: ['Hoá đơn, kế toán', 'Đề xuất món, công thức tới lượt bạn', 'Gồm: Phiếu đề xuất công thức chờ lên mã; Đề xuất món mới chờ tạo mã.', 'Việc cần làm', ['kt_cong_thuc_cho', 'kt_mon_moi_cho']],
	v15_kt: ['Hoá đơn, kế toán', 'Việc kế toán buổi sáng (09:00)', 'Gồm: Hoá đơn đầu vào m-invoice tắc nhịp hoặc trùng; Điểm khách hết hạn: máy tự dừng vì chạm trần; Hoá đơn mua đã ghi sổ mà hết hiệu lực; Tiền vào tài khoản công ty chưa gắn chứng từ (08:00); Tiền ra khỏi tài khoản công ty chưa có chứng từ (08:00); Tiền mặt đã nộp ngân hàng chưa thấy về (08:10); Báo cáo đối tác quá hạn chưa về (08:30); Tiền về lệch số đối tác báo chuyển (08:30); Chưa thấy tiền đối tác chuyển về (08:30); Giao dịch đối tác đã thu mà ERP chưa có đơn (08:30); Bill thẻ, sàn không khớp báo cáo đối tác (08:30).', 'Việc cần làm', ['hd_dau_vao', 'kt_diem_het_han', 'kt_hd_mua_thay_the', 'kt_tien_chua_gan', 'kt_tien_ra_chua_gan', 'kt_nop_nh_chua_khop', 'kt_ds_thieu_thu', 'kt_ds_lech_tien', 'kt_ds_chua_thay_tien', 'kt_ds_don_thieu_erp', 'kt_ds_bill_lech']],
	v16_kt: ['Hoá đơn, kế toán', 'Việc kế toán trong ngày', 'Gồm: Khoản trả trước chờ duyệt; Giá hợp đồng sỉ chờ duyệt; Phiếu trả trước chờ kiểm; Hợp đồng vừa điều chỉnh; Phiếu sản xuất thiếu bao bì so với công thức; Khách trả thẻ OnePay cho phiếu đề nghị thanh toán; Quầy cà thẻ cho hoá đơn trong phiếu đòi nợ.', 'Việc cần làm', ['kt_tra_truoc_erp', 'kt_gia_hd_si_cho', 'kt_tra_truoc_kiem', 'kt_hop_dong_dc', 'kt_sx_thieu_bao_bi', 'kt_the_onepay', 'kt_tnq_phieu']],
	c1_kt: ['Hoá đơn, kế toán', 'Cuối ngày chưa chốt sổ, hoá đơn', 'Gồm: Kẹt ghi sổ, kẹt hoá đơn cuối ngày; Đơn chưa ghi sổ còn sót lúc 23:55; Đã ghi sổ mà chưa xuất hoá đơn điện tử; Hoá đơn ngày cũ bị giữ lại, không phát hành; Đơn có hoá đơn trùng (doanh thu tính đôi).', 'Cảnh báo khẩn', ['hd_ket_ghi_so', 'hd_don_chua_ghi_so', 'hd_hddt_sot', 'hd_giu_ngay_cu', 'hd_trung']],
	c3_kt: ['Hoá đơn, kế toán', 'Thư giả danh đối tác, phí cao hơn hợp đồng', 'Gồm: Thư đối soát giả danh đối tác bị chặn; Đối tác thu phí cao hơn biểu phí hợp đồng.', 'Cảnh báo khẩn', ['kt_ds_thu_gia_danh', 'kt_ds_phi_cao']],
	b2_kt: ['Hoá đơn, kế toán', 'Nhật ký kho cuối ngày, kèm giá vốn và chênh lệch (22:00)', 'Gồm: Đơn hôm trước máy đã tự chuyển sang hôm nay để ghi sổ; Xuất huỷ đã ghi sổ, kèm giá vốn; Kiểm kê đã ghi sổ, kèm giá trị chênh lệch.', 'Bản tin', ['kt_don_hom_truoc', 'kt_xuat_huy_gia_von', 'kt_kiem_ke_lech']],
	b5_kt: ['Hoá đơn, kế toán', 'Dữ liệu tính hao hụt (Thứ Hai)', 'Gồm: Dữ liệu để tính hao hụt (thứ Hai 08:00).', 'Bản tin', ['kt_du_lieu_hao_hut']],
	v2_bh: ['Bán hàng, cửa hàng', 'Đã hoàn tiền cho khách', 'Gồm: Đã hoàn tiền cho khách.', 'Việc cần làm', ['bh_hoan_tien_xong']],
	v3_bh: ['Bán hàng, cửa hàng', 'Đề xuất món của Sales: đã có mã hoặc bị trả lại', 'Gồm: Đề xuất món mới: đã có mã hoặc bị trả lại.', 'Việc cần làm', ['bh_mon_moi']],
	v4_bh: ['Bán hàng, cửa hàng', 'Đơn thiết kế riêng tới lượt bạn', 'Gồm: Đơn thiết kế riêng mới, chờ cọc; Đơn thiết kế riêng đã nhận cọc; Khách nhờ tư vấn bánh thiết kế riêng.', 'Việc cần làm', ['bh_tkr_moi', 'bh_tkr_da_coc', 'bh_tkr_tu_van']],
	v5_bh: ['Bán hàng, cửa hàng', 'Đơn sỉ web tới lượt bạn', 'Gồm: Quán đăng ký đặt bánh sỉ; Đơn sỉ web mới; Đơn sỉ web đã nhận tiền; Giá hợp đồng sỉ đã duyệt hoặc bị trả lại; Giá hợp đồng sỉ sắp hết hạn.', 'Việc cần làm', ['bh_si_dang_ky', 'bh_si_don_moi', 'bh_si_da_tt', 'bh_si_gia_hd', 'bh_si_hd_het_han']],
	v6_bh: ['Bán hàng, cửa hàng', 'Đặt bàn, tiệc chờ xác nhận', 'Gồm: Đặt bàn mới; Đặt bàn đã xác nhận; Đặt bàn đã huỷ; Đặt bàn còn 3 giờ mà chưa xác nhận; Đăng ký tiệc mới.', 'Việc cần làm', ['bh_dat_ban', 'bh_dat_ban_xac_nhan', 'bh_dat_ban_huy', 'bh_dat_ban_sap_toi', 'bh_tiec']],
	v7_bh: ['Bán hàng, cửa hàng', 'Đơn giao cần xử lý tại quầy', 'Gồm: Tài xế Ahamove huỷ hoặc giao thất bại; Đơn giao của quầy đã trả tiền, chờ xác nhận; Tài xế GreenSM huỷ đơn giao của quầy.', 'Việc cần làm', ['bh_ahamove_huy', 'bh_weborder_moi', 'bh_weborder_tx_huy']],
	v8_bh: ['Bán hàng, cửa hàng', 'Khách tại bàn cần quầy', 'Gồm: Khách gọi món tại bàn qua QR; Bàn đã chuyển khoản, bill tự chốt; Khách cần trợ giúp tại bàn; Hàng tặng chờ quản lý duyệt tại quầy; Đơn tặng chưa khai xong hoặc bị từ chối.', 'Việc cần làm', ['bh_goi_mon_tai_ban', 'bh_ban_da_chuyen_khoan', 'bh_khach_can_tro_giup', 'bh_tang_cho_ql', 'bh_tang_can_khai']],
	v9_bh: ['Bán hàng, cửa hàng', 'Bánh khách đặt: ngày mai còn thiếu, menu đặt trước chờ duyệt', 'Gồm: Bánh khách đặt ngày mai còn thiếu; Menu đặt trước trên web chờ duyệt.', 'Việc cần làm', ['bh_banh_thieu_ngay_mai', 'bh_menu_dat_truoc']],
	v14_bh: ['Bán hàng, cửa hàng', 'Hàng cửa hàng xin đã đặt mà trễ hẹn', 'Gồm: Hàng cửa hàng xin đã đặt mà trễ hẹn (08:00).', 'Việc cần làm', ['bh_hang_cho_ve']],
	v16_bh: ['Bán hàng, cửa hàng', 'Đơn web treo chưa vào Đơn hàng Madeleine', 'Gồm: Đơn web treo quá 30 phút chưa vào Đơn hàng Madeleine.', 'Việc cần làm', ['bh_don_web_treo']],
	c4_bh: ['Bán hàng, cửa hàng', 'Sales cần kiểm đơn ngay', 'Gồm: Lỗi kiểm tồn khi khách đặt web; Thông tin xuất hoá đơn sai, đơn chưa ghi sổ; Đơn web lệch tổng tiền trong sổ đơn; Không lấy được phí giao Ahamove.', 'Cảnh báo khẩn', ['bh_ton_web_loi', 'bh_thong_tin_hd_sai', 'bh_pancake_lech_tong', 'bh_ahamove_phi']],
	c7_bh: ['Bán hàng, cửa hàng', 'Máy ở cửa hàng hỏng hoặc quá hạn vệ sinh', 'Gồm: Máy ở cửa hàng hỏng hoặc quá hạn vệ sinh.', 'Cảnh báo khẩn', ['bh_bao_tri']],
	b3_bh: ['Bán hàng, cửa hàng', 'Bánh có sẵn hôm nay', 'Gồm: Bánh có sẵn hôm nay, kèm ảnh bánh.', 'Bản tin', ['bh_banh_co_san']],
	b4_bh: ['Bán hàng, cửa hàng', 'Đơn web từng đơn', 'Gồm: Đơn web khách đã thanh toán online; Đơn web mới đã vào Đơn hàng Madeleine.', 'Bản tin', ['bh_don_web_da_tra', 'bh_don_web_moi']],
	v3_bep: ['Bếp', 'Đề xuất món, công thức của Bếp: đã có mã hoặc bị trả lại', 'Gồm: Kế toán trả lại phiếu đề xuất công thức; Đề xuất món mới: đã có mã hoặc bị trả lại.', 'Việc cần làm', ['bep_cong_thuc_tra_lai', 'bep_mon_moi']],
	v4_bep: ['Bếp', 'Đơn thiết kế riêng đã cọc, đơn event cho bếp', 'Gồm: Đơn thiết kế riêng đã cọc, lên lịch bếp; Đơn event mới, đổi món, huỷ; đơn đặt trước huỷ.', 'Việc cần làm', ['bep_tkr_da_coc', 'bep_event']],
	v5_bep: ['Bếp', 'Đơn sỉ web cần làm', 'Gồm: Đơn sỉ web cần làm.', 'Việc cần làm', ['bep_si_don']],
	v9_bep: ['Bếp', 'Yêu cầu sản xuất cho bếp', 'Gồm: Yêu cầu sản xuất mới; Yêu cầu sản xuất bị huỷ; Tổng yêu cầu sản xuất cho ngày mai (20:30); Thiếu nguyên liệu cho yêu cầu ngày mai (20:45).', 'Việc cần làm', ['bep_ycsx_moi', 'bep_ycsx_huy', 'bep_ycsx_ngay_mai', 'bep_thieu_nvl_ngay_mai']],
	v10_bep: ['Bếp', 'Kế hoạch và ghi sản lượng của bếp', 'Gồm: Kế hoạch sản xuất hôm nay (05:00); Lệnh sản xuất quá ngày chưa ghi hoàn tất (08:00); Kế hoạch sản xuất quá giờ chưa chốt; Lệnh hôm nay chưa ghi nhận sản lượng.', 'Việc cần làm', ['bep_ke_hoach_sx', 'bep_lenh_chua_xong', 'bep_chua_chot_ke_hoach', 'bep_chua_ghi_nhan']],
	v11_bep: ['Bếp', 'Kiểm kê sáng của bếp', 'Gồm: Kiểm kê sáng: 10 món cần đếm (07:30).', 'Việc cần làm', ['bep_kiem_ke_sang']],
	v14_bep: ['Bếp', 'Hàng bếp xin đã đặt mà trễ hẹn', 'Gồm: Hàng bếp xin đã đặt mà trễ hẹn (08:00).', 'Việc cần làm', ['bep_hang_cho_ve']],
	c5_bep: ['Bếp', 'Hàng nhận thiếu, kho xuất thiếu', 'Gồm: Hàng chuyển đi bị nhận thiếu, đã trả lại kho bếp.', 'Cảnh báo khẩn', ['bep_hang_tra_thieu']],
	c7_bep: ['Bếp', 'Máy ở bếp hỏng hoặc quá hạn vệ sinh', 'Gồm: Máy ở bếp hỏng hoặc quá hạn vệ sinh.', 'Cảnh báo khẩn', ['bep_bao_tri']],
	b2_bep: ['Bếp', 'Nhật ký bếp cuối ngày: lệnh đã xuất nguyên liệu (22:00)', 'Gồm: Lệnh sản xuất đã xuất nguyên liệu.', 'Bản tin', ['bep_lenh_sx_xuat_nvl']],
	b3_bep: ['Bếp', 'Sản lượng cuối ngày từng bếp (21:00)', 'Gồm: Sản lượng cuối ngày từng bếp, kèm ảnh bảng (21:00).', 'Bản tin', ['bep_san_luong_ngay']],
	b5_bep: ['Bếp', 'Dữ liệu sản xuất cần ghi đủ (Thứ Hai)', 'Gồm: Dữ liệu sản xuất cần ghi đủ (thứ Hai 08:00).', 'Bản tin', ['bep_du_lieu_hao_hut']],
	v14_tm: ['Thu mua', 'Việc thu mua', 'Gồm: Yêu cầu mua hàng mới; Đơn mua trễ hẹn chưa về đủ (08:00); Báo giá in chờ duyệt; Yêu cầu mua chờ gom thành đơn mua; Hồ sơ thanh toán của bạn bị từ chối; Hồ sơ đã chuyển tiền nhưng thư báo chưa gửi; Nhà cung cấp trả lời đối chiếu công nợ; Nhà cung cấp trả lời đơn mua, báo lịch nghỉ; Bộ phận hỏi hàng đã đặt chưa về; Dự chi công nợ đợt 10 và 20 đã soạn; Nhà cung cấp giao dư, chờ duyệt; Hàng bạn đặt đã nhập kho; Hoá đơn mua lệch hàng đã nhận (08:50).', 'Việc cần làm', ['tm_yeu_cau_mua', 'tm_don_mua_tre_hen', 'tm_gia_in', 'tm_gom_mua', 'tm_hstt_tra_lai', 'tm_hstt_thu_loi', 'tm_ncc_doi_chieu', 'tm_ncc_don_mua', 'tm_bo_phan_hoi_hang', 'tm_du_chi', 'tm_hang_giao_du', 'tm_hang_da_nhap', 'tm_lech_phieu_giao']],
	b2_tm: ['Thu mua', 'Nhật ký thu mua cuối ngày: đơn mua vừa đặt, hồ sơ đã chuyển tiền (22:00)', 'Gồm: Đơn mua hàng vừa đặt; Hồ sơ thanh toán của bạn đã chuyển tiền.', 'Bản tin', ['tm_don_mua_moi', 'tm_hstt_da_chi']],
	v11_kho: ['Kho', 'Việc kho đầu ngày (06:00)', 'Gồm: Yêu cầu điều chuyển treo quá 2 ngày (08:00); Phiếu chuyển nguyên liệu máy soạn cho kế hoạch; Phiếu chuyển nguyên liệu quá giờ chưa soạn; Lô sắp hết hạn trong 3 ngày (07:00); Tồn kho dưới mức tối thiểu (07:00); Tồn âm trên máy (08:00); Kiểm kê sáng Kho tổng: 10 món cần đếm (07:30); Máy cần vệ sinh, sửa hôm nay (06:00); Xe giao hàng tới hạn thay nhớt, kiểm tra, giấy tờ (07:40).', 'Việc cần làm', ['kho_ycdc_treo', 'kho_chuyen_nvl_may_soan', 'kho_chuyen_nvl_chua_soan', 'kho_lo_sap_het_han', 'kho_ton_duoi_muc', 'kho_ton_am', 'kho_kiem_ke_sang', 'kho_bao_tri_sang', 'kho_xe_giao']],
	v12_kho: ['Kho', 'Phiếu kho chờ đếm, ghi sổ, xác nhận', 'Gồm: Phiếu nhập chờ kho đếm và ghi sổ; Hàng chuyển tới quá 2 giờ chưa xác nhận; Yêu cầu điều chuyển mới; Phiếu xuất huỷ chờ ghi sổ; Trả nhà cung cấp phần giao dư.', 'Việc cần làm', ['kho_nhap_cho_kiem', 'kho_chuyen_chua_nhan', 'kho_ycdc_moi', 'kho_huy_cho_ghi_so', 'kho_tra_hang_du']],
	v13_kho: ['Kho', 'Kiểm kê chờ duyệt', 'Gồm: Phiếu kiểm kê chờ duyệt; Phiếu kiểm kê chờ duyệt quá hạn.', 'Việc cần làm', ['kho_kiem_ke_cho_duyet', 'kho_kiem_ke_qua_han']],
	c5_kho: ['Kho', 'Hàng nhận thiếu, kho xuất thiếu', 'Gồm: Nhận hàng không được vì kho xuất chưa đủ hàng.', 'Cảnh báo khẩn', ['kho_nhan_thieu_ton']],
	c7_kho: ['Kho', 'Máy hỏng, quá hạn vệ sinh', 'Gồm: Máy báo hỏng, máy của kho quá hạn vệ sinh.', 'Cảnh báo khẩn', ['kho_bao_tri']],
	b2_kho: ['Kho', 'Nhật ký kho cuối ngày (22:00)', 'Gồm: Đã nhập hàng vào kho; Đã chuyển hàng giữa kho; Kho nhận đã xác nhận hàng điều chuyển; Đã xuất huỷ; Đã xuất dùng nội bộ; Đã xuất giao khách sỉ; Kiểm kê đã ghi sổ.', 'Bản tin', ['kho_da_nhap', 'kho_da_chuyen', 'kho_da_nhan_chuyen', 'kho_da_huy', 'kho_xuat_noi_bo', 'kho_giao_si', 'kho_kiem_ke_da_ghi_so']],
	b3_kho: ['Kho', 'Tồn bánh cuối ngày từng chi nhánh (23:00)', 'Gồm: Tồn bánh cuối ngày từng chi nhánh, kèm ảnh bảng (23:00).', 'Bản tin', ['kho_ton_quay_cuoi_ngay']],
	b5_kho: ['Kho', 'Hàng nằm im 30 ngày (Thứ Hai)', 'Gồm: Hàng nằm im 30 ngày (Thứ Hai 08:05).', 'Bản tin', ['kho_hang_nam_im']],
	v18_ns: ['Nhân sự', 'Ứng viên chờ gọi', 'Gồm: Hồ sơ ứng tuyển mới; Hồ sơ quá 24 giờ chưa ai gọi.', 'Việc cần làm', ['ns_ung_vien_moi', 'ns_ung_vien_qua_han']],
	v19_ns: ['Nhân sự', 'Chấm công, việc của ca', 'Gồm: Nhắc quên chấm công; Nhắc việc của ca sắp hết hạn; Việc của ca không làm được; Điểm hoàn thành việc dưới mức; Điểm làm cần sửa mạng hoặc vị trí (08:15).', 'Việc cần làm', ['ns_quen_cham', 'ns_viec_nhac', 'ns_viec_khong', 'ns_viec_danh_gia', 'ns_diem_lech']],
	v20_ns: ['Nhân sự', 'Kỳ công và lương', 'Gồm: Kỳ công chưa tự khoá được; Gửi tệp tính lương cho Phòng Nhân sự; Phiếu biến động nhân sự chờ duyệt; Đơn nhân sự chờ bạn duyệt; Nhân viên quá hạn bổ sung hồ sơ (08:20).', 'Việc cần làm', ['ns_khoa_ky', 'ns_gui_luong', 'ns_bien_dong', 'ns_don_cho_duyet', 'ns_ho_so_qua_han']],
	v3_mkt: ['Marketing', 'Đề xuất món của Marketing: đã có mã hoặc bị trả lại', 'Gồm: Đề xuất món mới: đã có mã hoặc bị trả lại.', 'Việc cần làm', ['mkt_mon_moi']],
	v21_mkt: ['Marketing', 'Marketing tới lượt bạn', 'Gồm: Bánh mới chờ ảnh trên web; Bài đăng chờ Marketing duyệt; Đến giờ đăng tay bài đăng; Giám đốc duyệt hoặc trả lại bài đăng; Brief thiết kế tới lượt bạn; Bánh chụp hình đã xong; Việc kế hoạch marketing của bạn; Giảm giá Food App tới lượt bạn; Quán sỉ tới hẹn liên hệ.', 'Việc cần làm', ['mkt_banh_cho_anh', 'mkt_bai_cho_duyet', 'mkt_bai_dang_den_gio', 'mkt_bai_gd_duyet', 'mkt_brief', 'mkt_banh_chup_xong', 'mkt_ke_hoach', 'mkt_giam_gia_app', 'mkt_khach_si_hen']],
	c6_mkt: ['Marketing', 'Kênh gửi cho khách, quảng cáo đang dừng', 'Gồm: Tin Zalo cho khách đang dừng vì lệch mẫu; Đọc chi phí quảng cáo Meta bị dừng.', 'Cảnh báo khẩn', ['mkt_zalo_mau_loi', 'mkt_meta_loi']],
	b5_mkt: ['Marketing', 'Báo cáo ưu đãi Zalo, gợi ý quảng cáo Meta (Thứ Hai)', 'Gồm: Báo cáo ưu đãi Zalo (Thứ Hai 09:07); Gợi ý quảng cáo Meta (Thứ Hai 08:17).', 'Bản tin', ['mkt_bao_cao_uu_dai', 'mkt_meta_goi_y']],
	b6_ht: ['Hệ thống', 'Bản tin phát hành app', 'Gồm: Bản tin cập nhật app sau mỗi deploy.', 'Bản tin', ['ht_phat_hanh']],
	k1_ht: ['Hệ thống', 'Lỗi kỹ thuật', 'Gồm: Email của tiệm không gửi được; Không đọc được hộp thư đối soát doisoat@; Tệp đối soát đọc lỗi, cần sửa mẫu đọc.', 'Lỗi kỹ thuật', ['ht_email_loi', 'ht_ds_hop_thu_loi', 'ht_ds_tep_loi']],
};
var VGB_ZALO_TIN = {
	bgd_bao_cao_ngay: ['Ban giám đốc', 'Báo cáo cuối ngày (23:30)', '23:30 mỗi tối: doanh thu, giảm giá, sửa huỷ, điểm cần để ý. Nhóm nhận đừng đặt giờ im lúc 23:30.'],
	bgd_app_cho_duyet: ['Ban giám đốc', 'Phiếu chi chờ giám đốc duyệt', 'Kế toán đã kiểm phiếu chi trả nhà cung cấp, chờ giám đốc duyệt.'],
	bgd_hstt_cho_duyet: ['Ban giám đốc', 'Hồ sơ thanh toán chờ giám đốc duyệt', 'Mỗi ngày 17:00 một tin gộp hồ sơ chờ duyệt. Hồ sơ đã duyệt mà đổi tài khoản nhận thì báo ngay.'],
	bgd_brief_cho_duyet: ['Ban giám đốc', 'Thiết kế chờ giám đốc duyệt', 'Marketing đã duyệt bản thiết kế bao bì hoặc video, chờ giám đốc duyệt cuối.'],
	bgd_giam_gia_app: ['Ban giám đốc', 'Giảm giá Food App chờ giám đốc duyệt', 'Marketing gửi đợt giảm giá trên GrabFood, ShopeeFood: món, mức giảm, lãi còn lại.'],
	bgd_ke_hoach_cho_duyet: ['Ban giám đốc', 'Ngân sách marketing chờ giám đốc duyệt', 'Marketing lập kế hoạch có ngân sách, hoặc tăng ngân sách đã duyệt.'],
	bgd_lo_chi: ['Ban giám đốc', 'Lô chi chờ duyệt lệnh trên MB', 'Kế toán bấm Gửi BGĐ trên lô chi đã duyệt: tổng tiền theo nhóm nhà cung cấp, chờ giám đốc duyệt lệnh trên MB.'],
	bgd_tien_cuoi_ngay: ['Ban giám đốc', 'Tiền cuối ngày (23:35)', '23:35 mỗi tối: số dư từng tài khoản, từng két, tiền vào ra trong ngày, khoản chi lớn nhất.'],
	bgd_ket_lech: ['Ban giám đốc', 'Két lệch tiền mặt khi chốt ca', 'Ngay khi chốt ca: tiền mặt lệch từ 50.000 đ, hoặc ca mở quá 24 giờ mới chốt.'],
	bgd_kiem_quy_lech: ['Ban giám đốc', 'Kiểm quỹ lệch quá 2 triệu, chờ giám đốc duyệt', 'Ngay khi kế toán kiểm quỹ tiền mặt công ty mà lệch quá 2.000.000 đ: số máy, số đếm, lý do.'],
	bgd_tien_tuan: ['Ban giám đốc', 'Bản tin tiền tuần (thứ Hai 08:00)', 'Thứ Hai 08:00: dòng tiền tuần trước, hàng huỷ, công nợ, phiếu chi chờ, tiền khách gửi trước, dự báo 30 ngày.'],
	bgd_diem_sang_tuan: ['Ban giám đốc', 'Điểm sáng trong tuần (thứ Sáu 08:00)', 'Doanh thu bảy ngày, bánh tăng mạnh, lời khách khen, đơn đã giao, việc đội làm được.'],
	bgd_lai_lo_thang: ['Ban giám đốc', 'Lãi lỗ tháng (ngày 05, 08:00)', 'Ngày 05 hằng tháng: doanh thu, giá vốn, chi phí, lãi ròng tháng trước, so với tháng liền trước.'],
	bgd_ds_tai_tay: ['Ban giám đốc', 'Tệp đối soát tải tay chờ giám đốc duyệt', 'Ngay khi có người tải tay tệp đối soát, hoặc thư đối tác không chữ ký số đang chờ duyệt.'],
	bgd_tang_cho_duyet: ['Ban giám đốc', 'Đơn tặng chờ Giám đốc duyệt', '23:55 mỗi ngày một tin: đơn hàng tặng đã khai đủ mà chưa duyệt nên chưa ghi sổ, xuất hoá đơn được.'],
	bgd_kiem_ke_qua_han: ['Ban giám đốc', 'Phiếu kiểm kê chờ duyệt quá lâu (bậc 2)', 'Phiếu kiểm kê Chờ duyệt quá bậc hai (mặc định 72 giờ, tức 3 ngày) mà quản lý kho chưa ghi sổ.'],
	bgd_ung_vien_qua_han: ['Ban giám đốc', 'Hồ sơ ứng tuyển quá 3 ngày chưa ai gọi (lên giám đốc)', 'Mỗi giờ: hồ sơ còn Mới nhận đã nộp quá 3 ngày mà chưa ai liên hệ, mỗi hồ sơ báo một lần.'],
	bgd_bao_tri_qua_han: ['Ban giám đốc', 'Máy quá hạn vệ sinh quá lâu (bậc 2)', 'Tủ, máy lạnh quá hạn vệ sinh quá 72 giờ (sửa được), mỗi máy mỗi hạn báo một lần.'],
	hd_ket_ghi_so: ['Hoá đơn, kế toán', 'Kẹt ghi sổ, kẹt hoá đơn cuối ngày', '20 và 45 phút sau giờ chạy cuối ngày, và 07:30 sáng hôm sau, còn đơn đủ điều kiện mà máy chưa ghi sổ xong.'],
	hd_don_chua_ghi_so: ['Hoá đơn, kế toán', 'Đơn chưa ghi sổ còn sót lúc 23:55', '23:55 mỗi ngày một tin: đơn chưa ghi sổ được của hôm nay và ngày trước, theo từng lý do.'],
	hd_hddt_sot: ['Hoá đơn, kế toán', 'Đã ghi sổ mà chưa xuất hoá đơn điện tử', '23:55 mỗi ngày, còn tờ đã ghi sổ mà chưa có hoá đơn điện tử.'],
	hd_giu_ngay_cu: ['Hoá đơn, kế toán', 'Hoá đơn ngày cũ bị giữ lại, không phát hành', 'Khi chuỗi cuối ngày giữ hoá đơn lại vì còn nợ ngày cũ chưa đối soát.'],
	hd_trung: ['Hoá đơn, kế toán', 'Đơn có hoá đơn trùng (doanh thu tính đôi)', '02:00 mỗi đêm, có đơn mang từ hai hoá đơn bán hàng trở lên.'],
	hd_dau_vao: ['Hoá đơn, kế toán', 'Hoá đơn đầu vào m-invoice tắc nhịp hoặc trùng', '08:25 mỗi sáng, hoá đơn mua vào chưa dựng được chứng từ hoặc có chứng từ trùng.'],
	kt_tra_truoc_erp: ['Hoá đơn, kế toán', 'Khoản trả trước chờ duyệt', 'Thu mua gửi một khoản đã trả trước khi lên ERP, chờ kế toán duyệt.'],
	kt_cong_thuc_cho: ['Hoá đơn, kế toán', 'Phiếu đề xuất công thức chờ lên mã', 'Bếp gửi phiếu đề xuất công thức (bánh mới hoặc điều chỉnh), chờ Kế toán tạo mã và công thức.'],
	kt_mon_moi_cho: ['Hoá đơn, kế toán', 'Đề xuất món mới chờ tạo mã', 'Một nhân viên gửi đề xuất món mới (tên, nhóm, giá, thành phần), chờ Kế toán duyệt và tạo mã.'],
	kt_gia_hd_si_cho: ['Hoá đơn, kế toán', 'Giá hợp đồng sỉ chờ duyệt', 'Sales gửi giá hợp đồng thấp hơn bảng mức sàn cho một quán sỉ, chờ Kế toán duyệt hoặc trả lại.'],
	kt_hoan_tien: ['Hoá đơn, kế toán', 'Yêu cầu hoàn tiền chờ chi', 'Sales gửi yêu cầu hoàn tiền cho khách, chờ kế toán chuyển khoản.'],
	kt_hoan_coc_xong: ['Hoá đơn, kế toán', 'Đã hoàn cọc cho khách, đã ghi sổ', 'Giám đốc đã chuyển trả cọc từ TK cá nhân, máy hoặc kế toán đã ghi sổ phiếu hoàn cọc.'],
	kt_de_nghi_chi: ['Hoá đơn, kế toán', 'Đề nghị chi chờ duyệt hoặc bị trả lại', 'Đề nghị chi chuyển sang bước duyệt kế tiếp, hoặc bị trả về người lập.'],
	kt_tra_truoc_kiem: ['Hoá đơn, kế toán', 'Phiếu trả trước chờ kiểm', 'Có phiếu trả trước nhà cung cấp chờ kế toán kiểm tra.'],
	kt_diem_het_han: ['Hoá đơn, kế toán', 'Điểm khách hết hạn: máy tự dừng vì chạm trần', '05:00 sáng, số khách tới hạn đốt điểm vượt mức an toàn nên máy chưa đốt.'],
	kt_hop_dong_dc: ['Hoá đơn, kế toán', 'Hợp đồng vừa điều chỉnh', 'Sales vừa chốt một lần điều chỉnh hợp đồng so với bản gốc.'],
	kt_don_hom_truoc: ['Hoá đơn, kế toán', 'Đơn hôm trước máy đã tự chuyển sang hôm nay để ghi sổ', 'Đơn Sales, bill quầy hôm trước nay đã đủ điều kiện: máy tự ghi sổ và xuất hoá đơn ngày mới. Chỉ để biết.'],
	kt_xuat_huy_gia_von: ['Hoá đơn, kế toán', 'Xuất huỷ đã ghi sổ, kèm giá vốn', 'Phiếu xuất huỷ vừa ghi sổ: kho, lý do, tên hàng và giá vốn đã trừ.'],
	kt_sx_thieu_bao_bi: ['Hoá đơn, kế toán', 'Phiếu sản xuất thiếu bao bì so với công thức', 'Phiếu hoàn tất đã ghi sổ mà không có dòng hộp, đế, túi công thức cần. Vào chuông của Kế toán kho.'],
	kt_kiem_ke_lech: ['Hoá đơn, kế toán', 'Kiểm kê đã ghi sổ, kèm giá trị chênh lệch', 'Kiểm kê vừa điều chỉnh tồn: tên hàng lệch và giá trị chênh lệch đã vào sổ.'],
	kt_hd_mua_thay_the: ['Hoá đơn, kế toán', 'Hoá đơn mua đã ghi sổ mà hết hiệu lực', 'Hoá đơn nhà cung cấp đã thay hoặc huỷ, bên mình đã ghi sổ hay dùng chi tiền.'],
	kt_tien_chua_gan: ['Hoá đơn, kế toán', 'Tiền vào tài khoản công ty chưa gắn chứng từ (08:00)', '08:00 mỗi sáng: khoản tiền vào tài khoản chính công ty quá 24 giờ mà chưa thuộc đơn hay phiếu nào.'],
	kt_tien_ra_chua_gan: ['Hoá đơn, kế toán', 'Tiền ra khỏi tài khoản công ty chưa có chứng từ (08:00)', '08:00 mỗi sáng: khoản tiền ra khỏi tài khoản chính công ty quá 24 giờ mà chưa thuộc phiếu chi, bút toán nào.'],
	kt_nop_nh_chua_khop: ['Hoá đơn, kế toán', 'Tiền mặt đã nộp ngân hàng chưa thấy về (08:10)', '08:10 mỗi sáng: phiếu nộp tiền mặt vào ngân hàng quá 2 ngày mà SePay chưa báo tiền về tài khoản.'],
	kt_hstt_cho_kiem: ['Hoá đơn, kế toán', 'Hồ sơ thanh toán chờ kế toán kiểm', 'Thu mua gửi hồ sơ thanh toán, gửi người giữ mảng Công nợ (trống thì cả phòng).'],
	kt_hstt_da_duyet: ['Hoá đơn, kế toán', 'Hồ sơ thanh toán giám đốc đã duyệt, chờ chuyển tiền', 'Giám đốc duyệt hồ sơ, gửi đúng kế toán đã kiểm hồ sơ đó.'],
	kt_app_da_duyet: ['Hoá đơn, kế toán', 'Phiếu chi giám đốc đã duyệt, chờ chuyển tiền', 'Giám đốc vừa duyệt phiếu chi; kế toán chuyển khoản rồi xác nhận đã chuyển.'],
	kt_app_tra_lai: ['Hoá đơn, kế toán', 'Phiếu chi bị trả lại', 'Phiếu chi bị trả về người lập, kèm người trả và lý do.'],
	kt_app_da_chi: ['Hoá đơn, kế toán', 'Phiếu chi đã chuyển tiền và ghi sổ', 'Kế toán xác nhận đã chuyển tiền, phiếu chi đã ghi sổ.'],
	kt_de_nghi_chi_da_chi: ['Hoá đơn, kế toán', 'Đề nghị chi đã chi xong', 'Khoản chi của đề nghị chi đã khớp sao kê ngân hàng, người lập biết tiền đã đi.'],
	kt_du_lieu_hao_hut: ['Hoá đơn, kế toán', 'Dữ liệu để tính hao hụt (thứ Hai 08:00)', 'Thứ Hai 08:00: lệnh thiếu, tiêu hao chưa xác minh, dấu hiệu số cân, kiểm kê, giá lệch.'],
	kt_the_onepay: ['Hoá đơn, kế toán', 'Khách trả thẻ OnePay cho phiếu đề nghị thanh toán', 'Khách quét mã trên phiếu và trả thẻ thành công; máy đã ghi sổ phiếu thu. Trả dư thì tin ghi số cần hoàn.'],
	kt_tnq_phieu: ['Hoá đơn, kế toán', 'Quầy cà thẻ cho hoá đơn trong phiếu đòi nợ', 'Quầy cà thẻ POS cho hoá đơn đang nằm trong phiếu đòi nợ; máy đã trừ số đã cà vào phiếu.'],
	kt_ds_thu_gia_danh: ['Hoá đơn, kế toán', 'Thư đối soát giả danh đối tác bị chặn', 'Ngay khi hộp thư doisoat@ nhận thư tự xưng đối tác mà không có chữ ký số đúng tên miền: không nhận số liệu.'],
	kt_ds_thieu_thu: ['Hoá đơn, kế toán', 'Báo cáo đối tác quá hạn chưa về (08:30)', '08:30 mỗi sáng: báo cáo quá 2 tới 3 ngày làm việc chưa về. Mỗi báo cáo nhắc một lần.'],
	kt_ds_lech_tien: ['Hoá đơn, kế toán', 'Tiền về lệch số đối tác báo chuyển (08:30)', '08:30 mỗi sáng: tiền về lệch từ ngưỡng trong Cài đặt mà máy không tìm ra lý do. Mỗi đợt nhắc một lần.'],
	kt_ds_chua_thay_tien: ['Hoá đơn, kế toán', 'Chưa thấy tiền đối tác chuyển về (08:30)', '08:30 mỗi sáng: đối tác báo đã chuyển quá 2 ngày làm việc mà chưa thấy tiền. Mỗi đợt nhắc một lần.'],
	kt_ds_phi_cao: ['Hoá đơn, kế toán', 'Đối tác thu phí cao hơn biểu phí hợp đồng', 'Ngay khi báo cáo Shinhan POS có giao dịch bị thu phí cao hơn biểu phí khai trong Cài đặt.'],
	kt_ds_don_thieu_erp: ['Hoá đơn, kế toán', 'Giao dịch đối tác đã thu mà ERP chưa có đơn (08:30)', '08:30 mỗi sáng: giao dịch bán trong báo cáo đối tác ngày hôm qua chưa nối được với đơn hay bill nào.'],
	kt_ds_bill_lech: ['Hoá đơn, kế toán', 'Bill thẻ, sàn không khớp báo cáo đối tác (08:30)', '08:30 mỗi sáng: bill chọn thẻ, sàn mà báo cáo đối tác không có, sai mã chuẩn chi hoặc lệch tiền.'],
	bh_don_web_treo: ['Bán hàng, cửa hàng', 'Đơn web treo quá 30 phút chưa vào Đơn hàng Madeleine', 'Đơn đặt bánh trên web quá 30 phút mà chưa tạo được trong sổ đơn.'],
	bh_don_web_da_tra: ['Bán hàng, cửa hàng', 'Đơn web khách đã thanh toán online', 'Khách trả web xong (chuyển khoản hoặc thẻ): mã đơn, cách trả, COD trong sổ đơn đã giảm chưa.'],
	bh_ton_web_loi: ['Bán hàng, cửa hàng', 'Lỗi kiểm tồn khi khách đặt web', 'Phép kiểm tồn bánh lỗi lúc khách đặt; Sales kiểm lại tồn trước khi xác nhận.'],
	bh_ahamove_huy: ['Bán hàng, cửa hàng', 'Tài xế Ahamove huỷ hoặc giao thất bại', 'Tài xế huỷ hoặc giao không được, vận đơn về Chờ giao để phân công lại.'],
	bh_goi_mon_tai_ban: ['Bán hàng, cửa hàng', 'Khách gọi món tại bàn qua QR', 'Chỉ báo điện thoại người trong ca và chuông trong app, không vào nhóm Zalo dù có tích.'],
	bh_weborder_moi: ['Bán hàng, cửa hàng', 'Đơn giao của quầy đã trả tiền, chờ xác nhận', 'Khách đặt qua tab Tại quầy trên web và đã trả online; quầy xác nhận ở màn Đơn giao của quầy.'],
	bh_weborder_tx_huy: ['Bán hàng, cửa hàng', 'Tài xế GreenSM huỷ đơn giao của quầy', 'Tài xế huỷ chuyến sau khi nhận; đơn về Đã xác nhận, quầy bấm Tìm tài xế mới ở màn Đơn giao của quầy.'],
	bh_ban_da_chuyen_khoan: ['Bán hàng, cửa hàng', 'Bàn đã chuyển khoản, bill tự chốt', 'Khách chuyển khoản đủ tiền bill tạm tính (tại bàn hoặc quầy); hệ thống tự chốt bill, quầy không thu nữa.'],
	bh_khach_can_tro_giup: ['Bán hàng, cửa hàng', 'Khách cần trợ giúp tại bàn', 'Chỉ báo điện thoại người trong ca và chuông trong app, không vào nhóm Zalo dù có tích.'],
	bh_tang_cho_ql: ['Bán hàng, cửa hàng', 'Hàng tặng chờ quản lý duyệt tại quầy', 'Quầy chọn Hàng tặng và xin một quản lý duyệt; quản lý mở link, xem món, tiền, lý do rồi bấm Duyệt cho giao.'],
	bh_tang_can_khai: ['Bán hàng, cửa hàng', 'Đơn tặng chưa khai xong hoặc bị từ chối', '23:55: nhắc riêng người lập đơn tặng còn thiếu hoặc bị từ chối; qua một ngày thêm quản lý cửa hàng.'],
	bh_dat_ban: ['Bán hàng, cửa hàng', 'Đặt bàn mới', 'Khách vừa gửi yêu cầu đặt bàn, chờ cửa hàng xác nhận.'],
	bh_dat_ban_xac_nhan: ['Bán hàng, cửa hàng', 'Đặt bàn đã xác nhận', 'Quản lý vừa xác nhận một đặt bàn: ngày giờ, tên, số điện thoại, số khách.'],
	bh_dat_ban_huy: ['Bán hàng, cửa hàng', 'Đặt bàn đã huỷ', 'Quản lý vừa huỷ một đặt bàn, kèm lý do đã báo khách.'],
	bh_dat_ban_sap_toi: ['Bán hàng, cửa hàng', 'Đặt bàn còn 3 giờ mà chưa xác nhận', 'Mỗi 15 phút: yêu cầu đặt bàn còn chờ xác nhận khi chỉ còn 3 giờ tới giờ khách đến.'],
	bh_thong_tin_hd_sai: ['Bán hàng, cửa hàng', 'Thông tin xuất hoá đơn sai, đơn chưa ghi sổ', 'm-invoice từ chối thông tin người mua (email, mã số thuế, tên): đơn nào, sai chỗ nào để Sales sửa.'],
	bh_tiec: ['Bán hàng, cửa hàng', 'Đăng ký tiệc mới', 'Khách vừa đăng ký vé tiệc, chờ cửa hàng xác nhận.'],
	bh_tkr_moi: ['Bán hàng, cửa hàng', 'Đơn thiết kế riêng mới, chờ cọc', 'Khách vừa đặt bánh thiết kế riêng trên web: mã đơn, tác phẩm, size, ngày cần, khách.'],
	bh_tkr_da_coc: ['Bán hàng, cửa hàng', 'Đơn thiết kế riêng đã nhận cọc', 'Tiền cọc đã về tài khoản, máy lập phiếu thu chờ kế toán ghi sổ; Sales gọi xác nhận với khách.'],
	bh_tkr_tu_van: ['Bán hàng, cửa hàng', 'Khách nhờ tư vấn bánh thiết kế riêng', 'Khách để lại tên, số điện thoại và tác phẩm quan tâm, chờ Sales gọi tư vấn.'],
	bh_si_dang_ky: ['Bán hàng, cửa hàng', 'Quán đăng ký đặt bánh sỉ', 'Quán cà phê, khách sạn, nhà hàng đăng ký trên trang Bánh sỉ: tên, loại hình, lượng mỗi tuần, số Zalo.'],
	bh_si_don_moi: ['Bán hàng, cửa hàng', 'Đơn sỉ web mới', 'Khách sỉ vừa đặt trên web: mã đơn, ngày giao, món và số lượng; trả cuối kỳ hay chờ chuyển khoản.'],
	bh_si_da_tt: ['Bán hàng, cửa hàng', 'Đơn sỉ web đã nhận tiền', 'Tiền đơn sỉ trả trước đã về, máy lập phiếu thu chờ kế toán ghi sổ; Sales xác nhận ngày giao.'],
	bh_si_gia_hd: ['Bán hàng, cửa hàng', 'Giá hợp đồng sỉ đã duyệt hoặc bị trả lại', 'Kế toán đã duyệt hoặc trả lại giá hợp đồng Sales gửi cho một quán sỉ.'],
	bh_si_hd_het_han: ['Bán hàng, cửa hàng', 'Giá hợp đồng sỉ sắp hết hạn', '15 ngày trước khi giá hợp đồng của quán hết hạn; hết hạn thì quán trả giá bảng được gán.'],
	bh_pancake_lech_tong: ['Bán hàng, cửa hàng', 'Đơn web lệch tổng tiền trong sổ đơn', 'Tổng tiền trong sổ đơn khác số máy chủ chốt; Sales kiểm trước khi gửi mã QR.'],
	bh_ahamove_phi: ['Bán hàng, cửa hàng', 'Không lấy được phí giao Ahamove', 'Trang đặt bánh không tính được phí giao vì Ahamove không trả lời.'],
	bh_don_web_moi: ['Bán hàng, cửa hàng', 'Đơn web mới đã vào Đơn hàng Madeleine', 'Khách vừa đặt trên web: giờ nhận, món, tổng tiền, miễn phí giao hay không.'],
	bh_hoan_tien_xong: ['Bán hàng, cửa hàng', 'Đã hoàn tiền cho khách', 'Kế toán đã chuyển xong tiền hoàn, Sales báo khách.'],
	bh_banh_thieu_ngay_mai: ['Bán hàng, cửa hàng', 'Bánh khách đặt ngày mai còn thiếu', '17:00 và 21:00 (sửa được): món khách đặt ngày mai mà tồn và bếp đã lên chưa đủ.'],
	bh_mon_moi: ['Bán hàng, cửa hàng', 'Đề xuất món mới: đã có mã hoặc bị trả lại', 'Kế toán tạo mã cho món mới, hoặc trả lại đề xuất kèm lý do: tên món, mã, người đề xuất. Giá bán xem trên app.'],
	bh_menu_dat_truoc: ['Bán hàng, cửa hàng', 'Menu đặt trước trên web chờ duyệt', '08:40, trước mỗi nửa tháng 7 ngày, 3 ngày một lần: menu bánh khách đặt trước của nửa tháng tới chưa duyệt.'],
	bh_banh_co_san: ['Bán hàng, cửa hàng', 'Bánh có sẵn hôm nay, kèm ảnh bánh', 'Nhiều nhất 2 tin mỗi ngày, từ 09:00 và từ 15:00, khi số bán được đổi: ảnh từng bánh, số còn.'],
	bh_bao_tri: ['Bán hàng, cửa hàng', 'Máy ở cửa hàng hỏng hoặc quá hạn vệ sinh', 'Ngay khi có người báo hỏng tủ, máy lạnh của cửa hàng; hoặc máy quá hạn vệ sinh quá 24 giờ (sửa được).'],
	bh_hang_cho_ve: ['Bán hàng, cửa hàng', 'Hàng cửa hàng xin đã đặt mà trễ hẹn (08:00)', '08:00 mỗi sáng: món cửa hàng đã xin, Thu mua đã đặt nhà cung cấp mà quá ngày hẹn chưa về.'],
	bep_cong_thuc_tra_lai: ['Bếp', 'Kế toán trả lại phiếu đề xuất công thức', 'Kế toán trả phiếu đề xuất công thức về bếp kèm câu hỏi: tên bánh, câu kế toán hỏi.'],
	bep_mon_moi: ['Bếp', 'Đề xuất món mới: đã có mã hoặc bị trả lại', 'Kế toán tạo mã cho món Bếp đề xuất, hoặc trả lại kèm lý do: tên món, mã, người đề xuất.'],
	bep_ke_hoach_sx: ['Bếp', 'Kế hoạch sản xuất hôm nay (05:00)', '05:00 sáng, kế hoạch sản xuất trong ngày đã sẵn, bếp đọc rồi chốt.'],
	bep_tkr_da_coc: ['Bếp', 'Đơn thiết kế riêng đã cọc, lên lịch bếp', 'Khách đã cọc bánh thiết kế riêng: tác phẩm, size, trang trí, ngày giờ cần bánh, ghi chú cho bếp.'],
	bep_event: ['Bếp', 'Đơn event mới, đổi món, huỷ; đơn đặt trước huỷ', 'Đơn event mới, khách đổi món, huỷ. Đơn đặt trước huỷ khi đã vào yêu cầu sản xuất: món, ngày giao, lý do.'],
	bep_si_don: ['Bếp', 'Đơn sỉ web cần làm', 'Đơn sỉ đã chắc chắn làm (khách trả cuối kỳ, hoặc trả trước đã xong): mã đơn, ngày giao, món và số lượng.'],
	bep_lenh_sx_xuat_nvl: ['Bếp', 'Lệnh sản xuất đã xuất nguyên liệu', 'Phiếu sản xuất vừa ghi sổ: thành phẩm và nguyên liệu đã trừ kho.'],
	bep_hang_tra_thieu: ['Bếp', 'Hàng chuyển đi bị nhận thiếu, đã trả lại kho bếp', 'Cửa hàng khai nhận thiếu, máy đã lập phiếu trả phần thiếu về kho bếp; bếp kiểm lại, hỏng thì lập phiếu huỷ.'],
	bep_ycsx_moi: ['Bếp', 'Yêu cầu sản xuất mới', 'Nhóm nhận ngay yêu cầu GẤP (cần hôm nay) hoặc gửi sau 20:30; yêu cầu khác xem ở chuông app và tin tổng 20:30.'],
	bep_ycsx_huy: ['Bếp', 'Yêu cầu sản xuất bị huỷ', 'Yêu cầu sản xuất đã gửi bếp vừa bị huỷ, bếp bỏ khỏi kế hoạch.'],
	bep_ycsx_ngay_mai: ['Bếp', 'Tổng yêu cầu sản xuất cho ngày mai (20:30)', '20:30 mỗi tối, một tin mỗi bếp: cộng món và số lượng của các yêu cầu cần ngày mai.'],
	bep_thieu_nvl_ngay_mai: ['Bếp', 'Thiếu nguyên liệu cho yêu cầu ngày mai (20:45)', '20:45 mỗi tối, một tin mỗi bếp: nguyên liệu trong kho bếp không đủ làm theo công thức.'],
	bep_san_luong_ngay: ['Bếp', 'Sản lượng cuối ngày từng bếp, kèm ảnh bảng (21:00)', '21:00 mỗi tối, một ảnh mỗi bếp: yêu cầu hôm nay, số đã làm, món còn thiếu.'],
	bep_lenh_chua_xong: ['Bếp', 'Lệnh sản xuất quá ngày chưa ghi hoàn tất (08:00)', '08:00 mỗi sáng: lệnh sản xuất từ hôm qua trở về trước chưa ghi làm xong, kho chưa có hàng.'],
	bep_du_lieu_hao_hut: ['Bếp', 'Dữ liệu sản xuất cần ghi đủ (thứ Hai 08:00)', 'Thứ Hai 08:00, từng bếp: bánh bán chưa có lệnh, lệnh không ghi số cân thật, kho bếp lâu chưa kiểm kê.'],
	bep_kiem_ke_sang: ['Bếp', 'Kiểm kê sáng: 10 món cần đếm (07:30)', '07:30 mỗi sáng, một tin mỗi kho bếp: tên các món máy chia đếm hôm nay, hạn 11:00.'],
	bep_chua_chot_ke_hoach: ['Bếp', 'Kế hoạch sản xuất quá giờ chưa chốt', 'Quá 07:00 (sửa được) mà kế hoạch hôm nay chưa ra lệnh nào.'],
	bep_chua_ghi_nhan: ['Bếp', 'Lệnh hôm nay chưa ghi nhận sản lượng', 'Quá 22:00 (sửa được) còn lệnh hôm nay chưa ghi số làm ra, một tin mỗi bếp.'],
	bep_bao_tri: ['Bếp', 'Máy ở bếp hỏng hoặc quá hạn vệ sinh', 'Ngay khi có người báo hỏng tủ, máy lạnh của bếp; hoặc máy quá hạn vệ sinh quá 24 giờ (sửa được).'],
	bep_hang_cho_ve: ['Bếp', 'Hàng bếp xin đã đặt mà trễ hẹn (08:00)', '08:00 mỗi sáng: món bếp đã xin, Thu mua đã đặt nhà cung cấp mà quá ngày hẹn chưa về.'],
	tm_yeu_cau_mua: ['Thu mua', 'Yêu cầu mua hàng mới', 'Bộ phận vừa lập yêu cầu mua: tên hàng, số lượng, ngày cần.'],
	tm_don_mua_moi: ['Thu mua', 'Đơn mua hàng vừa đặt', 'Đơn mua vừa ghi sổ: nhà cung cấp, ngày hẹn về, tên hàng, tổng tiền.'],
	tm_don_mua_tre_hen: ['Thu mua', 'Đơn mua trễ hẹn chưa về đủ (08:00)', '08:00 mỗi sáng, chỉ báo trên app: đơn mua đã qua ngày hẹn mà hàng chưa về đủ.'],
	tm_gia_in: ['Thu mua', 'Báo giá in chờ duyệt', 'Có báo giá của nhà in cho bao bì, ấn phẩm: gửi riêng Thu mua để duyệt giá.'],
	tm_gom_mua: ['Thu mua', 'Yêu cầu mua chờ gom thành đơn mua', '09:00 và 15:00 (sửa được): còn yêu cầu mua các bộ phận đã gửi mà thu mua chưa gom.'],
	tm_hstt_tra_lai: ['Thu mua', 'Hồ sơ thanh toán của bạn bị từ chối', 'Kế toán hoặc giám đốc từ chối hồ sơ thanh toán, gửi đúng người lập kèm lý do.'],
	tm_hstt_thu_loi: ['Thu mua', 'Hồ sơ đã chuyển tiền nhưng thư báo chưa gửi', 'Máy chưa gửi được thư báo thanh toán cho nhà cung cấp, người lập gửi lại thư.'],
	tm_ncc_doi_chieu: ['Thu mua', 'Nhà cung cấp trả lời đối chiếu công nợ', 'Nhà cung cấp xác nhận, báo lệch hoặc gửi tệp trên trang đối chiếu, gửi đúng người đã gửi thư.'],
	tm_ncc_don_mua: ['Thu mua', 'Nhà cung cấp trả lời đơn mua, báo lịch nghỉ', 'Nhà cung cấp xin đổi ngày giao, báo thiếu món, báo lịch nghỉ.'],
	tm_hstt_da_chi: ['Thu mua', 'Hồ sơ thanh toán của bạn đã chuyển tiền', 'Hồ sơ người lập đã chuyển tiền xong, vào nhật ký cuối ngày 22:00.'],
	tm_bo_phan_hoi_hang: ['Thu mua', 'Bộ phận hỏi hàng đã đặt chưa về', 'Ngay khi bộ phận bấm Nhắc Thu mua trên phiếu xin mua: món, đơn đã đặt, nhà cung cấp, ngày hẹn.'],
	tm_du_chi: ['Thu mua', 'Dự chi công nợ đợt 10 và 20 đã soạn', 'Ngày 7 và 17 (giờ sửa được): máy soạn sẵn đợt trả nhà cung cấp, thu mua thương lượng rồi gửi duyệt.'],
	tm_hang_giao_du: ['Thu mua', 'Nhà cung cấp giao dư, chờ duyệt', 'Kho nhận hàng dư quá mức cho phép: món, số dư. Chọn nhập kho phần dư hoặc trả lại.'],
	tm_hang_da_nhap: ['Thu mua', 'Hàng bạn đặt đã nhập kho', 'Ngay khi Kho ghi sổ phiếu nhập, báo riêng người đặt trong app: số nhận, phần còn thiếu, ảnh phiếu giao.'],
	tm_lech_phieu_giao: ['Thu mua', 'Hoá đơn mua lệch hàng đã nhận (08:50)', '08:50 mỗi sáng, chỉ món lệch: phiếu giao, kho nhận, hoá đơn. Mỗi hoá đơn báo một lần.'],
	kho_nhap_cho_kiem: ['Kho', 'Phiếu nhập chờ kho đếm và ghi sổ', 'Hàng của phiếu nhập đã về, chờ kho đếm rồi ghi sổ. Có hoá đơn thì báo riêng người giữ kho trên app.'],
	kho_da_nhap: ['Kho', 'Đã nhập hàng vào kho', 'Phiếu nhập vừa ghi sổ: tên hàng, số lượng, lệch so với đơn mua, hạn lô.'],
	kho_da_chuyen: ['Kho', 'Đã chuyển hàng giữa kho', 'Phiếu điều chuyển vừa ghi sổ: kho đi, kho đến, tên hàng, số lượng.'],
	kho_da_nhan_chuyen: ['Kho', 'Kho nhận đã xác nhận hàng điều chuyển', 'Kho nhận vừa xác nhận số thực nhận; nhận thiếu thì báo kèm dòng lệch.'],
	kho_chuyen_chua_nhan: ['Kho', 'Hàng chuyển tới quá 2 giờ chưa xác nhận', 'Phiếu ghi sổ quá 2 giờ kho nhận chưa xác nhận: báo trong app cho người giữ kho, không gửi nhóm Zalo, mỗi phiếu một lần.'],
	kho_ycdc_moi: ['Kho', 'Yêu cầu điều chuyển mới', 'Bộ phận vừa gửi yêu cầu chuyển hàng giữa kho: kho đi, kho đến, tên hàng, ngày cần.'],
	kho_ycdc_treo: ['Kho', 'Yêu cầu điều chuyển treo quá 2 ngày (08:00)', '08:00 mỗi sáng: yêu cầu điều chuyển đã gửi quá 2 ngày mà chưa chuyển xong.'],
	kho_nhan_thieu_ton: ['Kho', 'Nhận hàng không được vì kho xuất chưa đủ hàng', 'Kho nhận bấm xác nhận mà kho xuất chưa đủ hàng trên máy: tên hàng, kho, số lượng còn thiếu.'],
	kho_huy_cho_ghi_so: ['Kho', 'Phiếu xuất huỷ chờ ghi sổ', 'Có phiếu xuất huỷ còn nháp chờ người có quyền ghi sổ.'],
	kho_tra_hang_du: ['Kho', 'Trả nhà cung cấp phần giao dư', 'Thu mua không giữ phần giao dư: món, số lượng, lý do, Kho để riêng chờ giao trả.'],
	kho_da_huy: ['Kho', 'Đã xuất huỷ', 'Phiếu xuất huỷ vừa ghi sổ: kho, lý do, tên hàng, số lượng.'],
	kho_xuat_noi_bo: ['Kho', 'Đã xuất dùng nội bộ', 'Phiếu xuất nội bộ vừa ghi sổ: mục đích, tên hàng, số lượng.'],
	kho_giao_si: ['Kho', 'Đã xuất giao khách sỉ', 'Phiếu giao hàng sỉ vừa ghi sổ: khách, kho, tên hàng, số lượng.'],
	kho_kiem_ke_cho_duyet: ['Kho', 'Phiếu kiểm kê chờ duyệt', 'Phiếu kiểm kê vừa chuyển sang Chờ duyệt, kèm các dòng lệch. Chỉ báo trong app, không gửi nhóm Zalo.'],
	kho_kiem_ke_da_ghi_so: ['Kho', 'Kiểm kê đã ghi sổ', 'Phiếu kiểm kê đã ghi sổ điều chỉnh tồn, kèm các dòng lệch.'],
	kho_kiem_ke_qua_han: ['Kho', 'Phiếu kiểm kê chờ duyệt quá hạn', 'Phiếu kiểm kê Chờ duyệt quá 24 giờ (sửa được), nhắc quản lý kho ghi sổ. Chỉ báo trong app, không gửi nhóm Zalo.'],
	kho_chuyen_nvl_may_soan: ['Kho', 'Phiếu chuyển nguyên liệu máy soạn cho kế hoạch', '00:15 (sửa được): máy gửi phiếu chuyển nguyên liệu từ Kho tổng 307 sang kho bếp.'],
	kho_chuyen_nvl_chua_soan: ['Kho', 'Phiếu chuyển nguyên liệu quá giờ chưa soạn', 'Quá 05:00 (sửa được) phiếu chuyển nguyên liệu máy gửi hôm nay chưa chuyển hàng.'],
	kho_lo_sap_het_han: ['Kho', 'Lô sắp hết hạn trong 3 ngày (07:00)', '07:00 mỗi sáng, một tin mỗi kho: lô còn tồn mà hết hạn trong 3 ngày.'],
	kho_ton_duoi_muc: ['Kho', 'Tồn kho dưới mức tối thiểu (07:00)', '07:00 mỗi sáng, một tin mỗi kho: món có tồn thấp hơn mức tối thiểu đã khai.'],
	kho_ton_quay_cuoi_ngay: ['Kho', 'Tồn bánh cuối ngày từng chi nhánh, kèm ảnh bảng (23:00)', '23:00 mỗi tối, một ảnh mỗi chi nhánh: đầu ngày, nhập, bán, hỏng, còn lại của từng bánh.'],
	kho_ton_am: ['Kho', 'Tồn âm trên máy (08:00)', '08:00 mỗi sáng: món đang âm kho, tức còn phiếu nhập hay sản xuất chưa ghi.'],
	kho_kiem_ke_sang: ['Kho', 'Kiểm kê sáng Kho tổng: 10 món cần đếm (07:30)', '07:30 mỗi sáng: tên các món máy chia cho Kho tổng 307 đếm hôm nay, hạn 11:00.'],
	kho_hang_nam_im: ['Kho', 'Hàng nằm im 30 ngày (Thứ Hai 08:05)', 'Thứ Hai hằng tuần: nguyên liệu, bao bì còn tồn mà 30 ngày không xuất lần nào.'],
	kho_bao_tri_sang: ['Kho', 'Máy cần vệ sinh, sửa hôm nay (06:00)', '06:00 (sửa được) khi việc bảo trì máy đang bật: máy hỏng, quá hạn, còn 7 ngày tới hạn.'],
	kho_bao_tri: ['Kho', 'Máy báo hỏng, máy của kho quá hạn vệ sinh', 'Ngay khi có người báo hỏng bất kỳ tủ, máy lạnh nào; hoặc máy của kho quá hạn vệ sinh quá 24 giờ (sửa được).'],
	kho_xe_giao: ['Kho', 'Xe giao hàng tới hạn thay nhớt, kiểm tra, giấy tờ (07:40)', '07:40 mỗi sáng, nhắn riêng người đang giữ xe: sắp tới hạn nhắc một lần, trễ thì mỗi tuần một lần.'],
	ns_ung_vien_moi: ['Nhân sự', 'Hồ sơ ứng tuyển mới', 'Có người vừa nộp hồ sơ (web, mã QR hoặc quản lý thêm tay): tên, số điện thoại, vị trí, ca rảnh.'],
	ns_ung_vien_qua_han: ['Nhân sự', 'Hồ sơ quá 24 giờ chưa ai gọi', 'Mỗi giờ: hồ sơ còn Mới nhận đã nộp quá 24 giờ, mỗi hồ sơ nhắc một lần.'],
	ns_quen_cham: ['Nhân sự', 'Nhắc quên chấm công', 'Tới giờ ca mà chưa chấm vào, hoặc hết ca chưa chấm ra: tên người và ca, mỗi ca nhắc một lần cho mỗi đầu.'],
	ns_viec_nhac: ['Nhân sự', 'Nhắc việc của ca sắp hết hạn', 'Trước hạn 15 hoặc 30 phút: việc còn Chưa làm, ai làm, ở đâu, trước mấy giờ, link mở đúng việc.'],
	ns_viec_khong: ['Nhân sự', 'Việc của ca không làm được', 'Nhân viên bấm Không làm được kèm lý do: tên việc, người báo, ca, lý do để quản lý xét.'],
	ns_viec_danh_gia: ['Nhân sự', 'Điểm hoàn thành việc dưới mức', 'Quản lý bấm Đưa vào đánh giá trên màn Điểm hoàn thành việc: danh sách người dưới mức điểm tháng.'],
	ns_diem_lech: ['Nhân sự', 'Điểm làm cần sửa mạng hoặc vị trí (08:15)', '08:15 mỗi sáng: Wifi điểm làm đổi địa chỉ, hoặc ghim vị trí lệch chỗ nhân viên chấm. Mỗi vấn đề báo một lần.'],
	ns_khoa_ky: ['Nhân sự', 'Kỳ công chưa tự khoá được', 'Tới ngày tự khoá mà còn dòng Cần sửa, yêu cầu chờ duyệt: tên người, mỗi ngày một tin tới khi khoá.'],
	ns_gui_luong: ['Nhân sự', 'Gửi tệp tính lương cho Phòng Nhân sự', 'Khoá kỳ xong: đã gửi tệp tính lương (người nhận, số người), hoặc lỗi kèm lý do để Kế toán bấm Gửi lại.'],
	ns_bien_dong: ['Nhân sự', 'Phiếu biến động nhân sự chờ duyệt', 'Quản lý đề xuất nghỉ việc, đổi lương, phụ cấp, cấp quản lý của một người: chờ Kế toán hoặc giám đốc duyệt.'],
	ns_don_cho_duyet: ['Nhân sự', 'Đơn nhân sự chờ bạn duyệt', 'Zalo riêng cho người duyệt chưa bật thông báo trên app: ai gửi, loại đơn, hạn 24 giờ.'],
	ns_ho_so_qua_han: ['Nhân sự', 'Nhân viên quá hạn bổ sung hồ sơ (08:20)', 'Nhân viên quá hạn 30 ngày mà hồ sơ còn thiếu, nhắc lại mỗi 7 ngày: tên người, link mở đúng hồ sơ.'],
	mkt_banh_cho_anh: ['Marketing', 'Bánh mới chờ ảnh trên web', 'Ngay khi có người bấm Đưa lên web, và 08:41 mỗi sáng còn bánh chưa có ảnh: khách chưa thấy các bánh này.'],
	mkt_mon_moi: ['Marketing', 'Đề xuất món mới: đã có mã hoặc bị trả lại', 'Kế toán tạo mã cho món mới, hoặc trả lại đề xuất của Marketing kèm lý do: tên món, mã, người đề xuất.'],
	mkt_bao_cao_uu_dai: ['Marketing', 'Báo cáo ưu đãi Zalo (Thứ Hai 09:07)', 'Thứ Hai hằng tuần: tin đã gửi khách, mã đã phát và đã dùng, doanh thu từ mã, hiệu quả so với nhóm đối chứng.'],
	mkt_zalo_mau_loi: ['Marketing', 'Tin Zalo cho khách đang dừng vì lệch mẫu', 'Zalo từ chối tin của một kịch bản vì dữ liệu lệch mẫu đã duyệt; tin để chờ, báo một lần mỗi ngày.'],
	mkt_bai_cho_duyet: ['Marketing', 'Bài đăng chờ Marketing duyệt', 'Người soạn không có quyền duyệt vừa gửi một bài đăng mạng xã hội cho Marketing duyệt.'],
	mkt_bai_dang_den_gio: ['Marketing', 'Đến giờ đăng tay bài đăng', 'Bài đã duyệt và hẹn giờ tới giờ đăng: các kênh chưa tự đăng được chờ Marketing đăng tay.'],
	mkt_bai_gd_duyet: ['Marketing', 'Giám đốc duyệt hoặc trả lại bài đăng', 'Giám đốc vừa duyệt, đồng ý nội dung hoặc trả lại kèm góp ý một bài đăng gửi giám đốc duyệt.'],
	mkt_brief: ['Marketing', 'Brief thiết kế tới lượt bạn', 'Brief mới, đổi yêu cầu, chờ duyệt, cần sửa, đã duyệt, tới hạn (08:20), giá in: gửi riêng đúng người giữ.'],
	mkt_banh_chup_xong: ['Marketing', 'Bánh chụp hình đã xong', 'Bếp vừa làm xong bánh xin để chụp hình, quay phim: gửi riêng người xin, kèm phiếu xuất dùng đã soạn sẵn.'],
	mkt_ke_hoach: ['Marketing', 'Việc kế hoạch marketing của bạn', 'Việc mới giao, việc tới hạn (08:20, gom một tin), ngân sách duyệt hay trả lại: gửi riêng đúng người.'],
	mkt_giam_gia_app: ['Marketing', 'Giảm giá Food App tới lượt bạn', 'Đợt giảm giá được duyệt (cần cài trên sàn) hay bị trả lại: gửi riêng đúng người lập.'],
	mkt_khach_si_hen: ['Marketing', 'Quán sỉ tới hẹn liên hệ', 'Quán mới giao cho bạn theo, quán tới ngày hẹn gọi lại (08:20, gom một tin): gửi riêng đúng người phụ trách.'],
	mkt_meta_loi: ['Marketing', 'Đọc chi phí quảng cáo Meta bị dừng', 'Mã Meta hết hạn, thiếu quyền hoặc bị từ chối: số chi quảng cáo ngừng cập nhật. Mỗi lỗi báo một lần mỗi ngày.'],
	mkt_meta_goi_y: ['Marketing', 'Gợi ý quảng cáo Meta (Thứ Hai 08:17)', 'Thứ Hai: tối đa 3 gợi ý từ số 14 ngày (ngân sách chiến dịch, khung giờ tốn tiền, khung giờ tốt).'],
	ht_email_loi: ['Hệ thống', 'Email của tiệm không gửi được', 'Trong một giờ có từ 5 thư lỗi; báo lại sau 3 giờ nếu còn lỗi.'],
	ht_phat_hanh: ['Hệ thống', 'Bản tin cập nhật app sau mỗi deploy', 'App vừa lên bản mới: thêm gì, bộ phận cần làm gì.'],
	ht_ds_hop_thu_loi: ['Hệ thống', 'Không đọc được hộp thư đối soát doisoat@', 'Đọc hộp thư đối soát lỗi 2 lần liên tiếp (sai mật khẩu, hộp thư đầy, mất kết nối).'],
	ht_ds_tep_loi: ['Hệ thống', 'Tệp đối soát đọc lỗi, cần sửa mẫu đọc', 'Ngay khi tệp trong thư đối tác đọc lỗi hoặc thư báo cáo không có tệp đọc được.'],
};
// ====================================================================
// v568: quy hoạch lại trang Cài đặt Vagabond.
//
// Anh Việt 04/10/2026, kèm hai ảnh trang Cài đặt: *"những phần mã code ở đầu
// này có ẩn đi hay thu gọn lại được không? Chữ hướng dẫn thì không có dấu
// tiếng Việt. Quy hoạch lại thành các field, các ô, chip lọc, chip chọn, chip
// trạng thái... sao cho khoa học nhất, logic nhất"*.
//
// Phần dưới chỉ đổi CÁCH HIỂN THỊ. Không ô nào đổi tên, không giá trị nào đổi
// cách lưu: công tắc vẫn lưu 0/1, chip chọn vẫn lưu đúng giá trị cũ của ô Chọn
// (ví dụ "Cuon chieu"), chip ngân hàng vẫn ghi mã BIN vào ô cũ.
//
// Phép THUẦN gom trong VGB_CD để kiểm thử bằng node không cần Frappe
// (khung/kiem_thu/hanh_vi/cai_dat_568.js). Phần chạm form nằm cuối tệp.
// ====================================================================
var VGB_CD = (function () {
	var ZALO_DANH_MUC = VGB_ZALO_DANH_MUC, ZALO_NHAN = VGB_ZALO_NHAN, ZALO_TIN = VGB_ZALO_TIN, ZALO_BO_PHAN = VGB_ZALO_BO_PHAN;
	var ZALO_TIN_GOP = VGB_ZALO_TIN_GOP, ZALO_GOP = {};
	Object.keys(ZALO_TIN_GOP).forEach(function (g) { ZALO_TIN_GOP[g][4].forEach(function (m) { ZALO_GOP[m] = g; }); });
	// v817: mã gom của một mã nguồn (kenh_zalo.GOP); mã gom thì trả chính nó.
	// Bản sao kenh_zalo.CHI_KHI_TICH (ca thu_gom_tin_zalo_817 chốt hai bên trùng).
	var ZALO_CHI_KHI_TICH = { bgd_ung_vien_qua_han: 1, tm_hstt_da_chi: 1, kt_don_hom_truoc: 1, kt_xuat_huy_gia_von: 1, kt_kiem_ke_lech: 1, bep_lenh_sx_xuat_nvl: 1, tm_don_mua_moi: 1, kho_da_nhap: 1, kho_da_chuyen: 1, kho_da_nhan_chuyen: 1, kho_da_huy: 1, kho_xuat_noi_bo: 1, kho_giao_si: 1, kho_kiem_ke_da_ghi_so: 1 };
	function maGom(ma) { return ZALO_TIN_GOP[ma] ? ma : (ZALO_GOP[ma] || null); }
	function boDau(s) {
		return String(s == null ? '' : s).toLowerCase()
			.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd');
	}
	function co(v) { return v !== undefined && v !== null && String(v).trim() !== ''; }
	function bat(v) { return parseInt(v, 10) === 1; }
	function docJson(s) {
		if (!co(s)) return null;
		try { return JSON.parse(s); } catch (e) { return undefined; }
	}

	// Ô Chọn lưu giá trị không dấu từ trước; chip chỉ hiện nhãn có dấu.
	var NHAN_CHON = {
		diem_chu_ky: [['Tat', 'Không hết hạn'], ['Cuon chieu', 'Cuốn chiếu N tháng'], ['Cuoi nam', 'Chốt cuối năm'], ['Ngay ky niem', 'Ngày kỷ niệm']],
	};
	// Codex #433: danh mục ngân hàng lấy từ MỘT nguồn là tai_khoan.NGAN_HANG
	// (gọi vagabond.tai_khoan.danh_sach), không giữ danh sách thứ hai ở đây.
	function nganHangTheoBin(ds, bin) {
		bin = String(bin || '').trim();
		return (ds || []).filter(function (n) { return n.bin === bin; })[0] || null;
	}
	// Cùng luật với máy chủ tai_khoan.kiem_cap_ngan_hang (ca kiểm chốt hai bên khớp).
	function kiemCapNganHang(bin, ten) {
		bin = String(bin || '').trim(); ten = String(ten || '').trim();
		if (!bin) return ten ? 'Có Tên ngân hàng thì phải có Mã BIN (để trống cả hai là dùng MB mặc định).' : null;
		if (!/^\d{6}$/.test(bin)) return 'Mã BIN ngân hàng phải đúng 6 chữ số.';
		if (!ten) return 'Có Mã BIN thì phải có Tên ngân hàng hiện cho khách.';
		return null;
	}
	function timNganHang(tu, ds) {
		var cac = boDau(tu).split(/\s+/).filter(Boolean);
		if (!cac.length) return [];
		return (ds || []).filter(function (n) {
			var s = boDau(n.ten + ' ' + n.ma + ' ' + n.bin);
			return cac.every(function (c) { return s.indexOf(c) >= 0; });
		}).slice(0, 8);
	}

	// v591: Zalo không gửi tên nhóm. App và Desk phải gọi cùng một chat_id bằng
	// cùng mã ngắn, nếu không quản trị viên không thể đối chiếu mã bot vừa trả lời.
	function maNhomZalo(chatId) {
		var ma = String(chatId || '').trim();
		if (/^zgr-/i.test(ma)) ma = ma.slice(4);
		return ma.slice(-4).toUpperCase();
	}
	function nhanNhomZalo(x) {
		x = x || {};
		var nhan = 'Nhóm Zalo mã ' + maNhomZalo(x.chat_id);
		if (x.dang_luu) nhan += ' (đang lưu' + (x.ten ? ': ' + x.ten : '') + ')';
		else if ((x.dang_gan || []).length) nhan += ' (đang dùng)';
		return nhan;
	}

	// Mỗi kết nối: đủ các ô "can" (hoặc đủ một nhóm trong "canMot") là đã khai;
	// có ô "bat" mà đang tắt thì vàng. "toi" là ô để nhảy tới khi bấm chip.
	var KET_NOI = [
		{ hau: 'Không xuất được hoá đơn điện tử.', ten: 'Hoá đơn điện tử m-invoice', can: ['minvoice_host', 'minvoice_username', 'minvoice_password'], toi: 'minvoice_host', muc: 'sec_minvoice' },
		// Codex #433: đủ mọi khe khoá mà sepay._cac_khoa() chấp nhận; webhook chạy được
		// chỉ với khe thứ hai hay thứ ba thì vẫn là đã khai.
		{ hau: 'Tiền chuyển khoản không tự về app, phải đối chiếu tay.', ten: 'SePay ngân hàng', canMot: [['sepay_khoa'], ['sepay_khoa_2'], ['sepay_hmac'], ['sepay_hmac_2'], ['sepay_hmac_3']], bat: 'sepay_bat', toi: 'sepay_bat', muc: 'sec_sepay' },
		// v633 onepay.dung_duoc: bật và đủ cổng, Merchant ID, Access Code, Hash code.
		{ hau: 'Phiếu đề nghị thanh toán chưa có mã trả bằng thẻ.', ten: 'Thẻ OnePay', can: ['onepay_cong', 'onepay_merchant', 'onepay_access_code', 'onepay_hash_code'], bat: 'onepay_bat', toi: 'onepay_bat', muc: 'sec_onepay' },
		{ hau: 'Không kéo được đơn về doanh số.', ten: 'Sổ đơn cũ', can: ['pancake_api_key', 'pancake_shop_id'], toi: 'pancake_api_key', muc: 'sec_pancake' },
		// Codex #433 vòng 3: "đã khai" phải đủ MỌI ô máy chủ đòi, không thì chip xanh
		// cho một cấu hình chắc chắn hỏng. Mỗi dòng ghi chỗ máy chủ kiểm.
		// van_don.py: key(ahamove_api_key) and ahamove_base and ahamove_mobile
		{ hau: 'Không báo phí giao và không đặt xe Ahamove từ app được.', ten: 'Ahamove', can: ['ahamove_api_key', 'ahamove_mobile', 'ahamove_base'], toi: 'ahamove_api_key', muc: 'sec_aha' },
		{ hau: 'Không gợi ý địa chỉ và không tính được khoảng cách giao.', ten: 'Goong bản đồ', can: ['goong_api_key'], toi: 'goong_api_key', muc: 'sec_goong' },
		// greensm.co_khoa (v612): client_id, client_secret và token_url. be_token
		// không có dòng Python nào đọc, nên không làm chip xanh được.
		{ hau: 'Không đặt xe GreenSM từ app được.', ten: 'GreenSM', can: ['greensm_client_id', 'greensm_client_secret', 'greensm_token_url'], toi: 'greensm_client_id', muc: 'sec_gsm' },
		// Codex #435 vòng 7: kenh_zalo.chon_nhom bỏ dòng tắt hoặc thiếu mã chat; không
		// còn nhóm nào nhận thì mọi tin tự động bị bỏ âm thầm, nên phải có ít nhất
		// một nhóm đang bật và có mã chat mới là đã khai.
		{ hau: 'Các nhóm Zalo không nhận tin tự động.', ten: 'Zalo bắn tin nhóm', can: ['zalo_bot_token'], canNhom: 'zalo_nhom', bat: 'zalo_bot_bat', toi: 'zalo_bot_bat', muc: 'sec_zalo_bot' },
		// zalo.py: làm mới token cần App ID, App Secret và Refresh Token.
		// Codex #435: zalo.gui_tin từ chối khi không có mã mẫu ZNS, nên phải có ít
		// nhất một mẫu (OTP đăng nhập, đòi tiền, trừ điểm) mới là đã khai.
		{ hau: 'Không gửi được mã OTP, tin đòi tiền, tin trừ điểm cho khách.', ten: 'Zalo ZNS gửi khách', can: ['zalo_app_id', 'zalo_app_secret', 'zalo_refresh_token'],
			canMot: [['zns_template_otp'], ['zns_template_thanh_toan'], ['zns_template_diem']], toi: 'zalo_app_id', muc: 'sec_zalo' },
		// v617 zalo_oa.py: gửi tin cần token OA (ba ô trên) và công tắc bật; điểm nhận
		// sự kiện cần khoá bí mật OA; mã QR mời quan tâm cần mã OA.
		{ hau: 'Không mời khách quan tâm OA và không gửi tin Zalo OA theo chiến dịch.', ten: 'Zalo OA tin Truyền thông',
			can: ['zalo_app_id', 'zalo_app_secret', 'zalo_refresh_token', 'zalo_oa_id', 'zalo_oa_khoa_webhook'], bat: 'zalo_oa_bat', toi: 'zalo_oa_bat', muc: 'sec_zalo_oa' },
		// whatsapp.gui_mau từ chối khi không có tên mẫu. v653: WhatsApp là đường phụ cho mã
		// xác thực và ưu đãi (kenh_khach.wa_san_sang cần mã số, token và một mẫu).
		{ hau: 'Khách không có Zalo không nhận được mã xác thực, ưu đãi và yêu cầu thanh toán qua WhatsApp.', ten: 'WhatsApp', can: ['wa_phone_id', 'wa_token'],
			canMot: [['wa_template_otp'], ['wa_template_uu_dai'], ['wa_template_thanh_toan']], toi: 'wa_phone_id', muc: 'sec_wa' },
		// v664 mxh.dang: Facebook, Instagram cần token người dùng hệ thống; Threads cần token Threads.
		{ hau: 'Bài đã duyệt không tự lên Facebook, Instagram; Marketing phải đăng tay.', ten: 'Đăng bài Facebook, Instagram', can: ['mxh_token'], toi: 'mxh_token', muc: 'sec_mxh' },
		{ hau: 'Bài đã duyệt không tự lên Threads; Marketing phải đăng tay.', ten: 'Đăng bài Threads', can: ['th_token'], toi: 'th_token', muc: 'sec_mxh' },
		// v672 mxh.nguon_fb: Sonneto dùng token riêng, hoặc mượn token The Vagabond kèm Mã Trang Sonneto.
		{ hau: 'Bài Sonneto đã duyệt không tự lên Facebook, Instagram của Sonneto; Marketing phải đăng tay.', ten: 'Đăng bài Sonneto Facebook, Instagram',
			canMot: [['so_mxh_token'], ['so_page_id', 'mxh_token']], toi: 'so_page_id', muc: 'sec_mxh_so' },
		{ hau: 'Bài Sonneto đã duyệt không tự lên Threads của Sonneto; Marketing phải đăng tay.', ten: 'Đăng bài Threads Sonneto', can: ['so_th_token'], toi: 'so_th_token', muc: 'sec_mxh_so' },
		// v672 mxh.dang_gg: Mã, Khoá ứng dụng Google dán tay; Mã kết nối hệ thống ghi khi bấm Kết nối Google.
		{ hau: 'Bài đã duyệt không tự lên Google Business Profile; Marketing phải đăng tay.', ten: 'Đăng bài Google Posts',
			can: ['gg_client_id', 'gg_client_secret', 'gg_refresh_token'], toi: 'gg_client_id', muc: 'sec_gg' },
		// thong_bao.py gửi bằng khoá riêng VAPID; thiếu là "chua co khoa VAPID".
		{ hau: 'Điện thoại nhân viên không nhận thông báo đẩy.', ten: 'Thông báo đẩy', can: ['push_khoa_cong_khai', 'push_khoa_rieng'], toi: 'push_khoa_cong_khai', muc: 'sec_push' },
		{ hau: 'Quảng cáo Meta không đo được đơn từ web.', ten: 'Meta Pixel', can: ['meta_pixel_id'], toi: 'meta_pixel_id', muc: 'sec_meta_pixel' },
		{ hau: 'Quầy không in ngầm được, mỗi lần in phải bấm hộp in.', ten: 'Máy in QZ Tray', can: ['qz_chung_thu', 'qz_khoa_rieng'], toi: 'qz_chung_thu', muc: 'sec_qz' },
		{ hau: 'Nút trợ lý trong app không trả lời được.', ten: 'Trợ lý hướng dẫn', can: ['tro_ly_khoa'], bat: 'tro_ly_bat', toi: 'tro_ly_bat', muc: 'sec_tro_ly' },
		{ hau: 'Không tự dịch nội dung web sang tiếng Anh được.', ten: 'Dịch Gemini', can: ['gemini_api_key'], toi: 'gemini_api_key', muc: 'sec_ai' },
	];

	function duKhai(doc, k) {
		if (k.can && !k.can.every(function (f) { return co(doc[f]); })) return false;
		if (k.canMot && !k.canMot.some(function (nh) { return nh.every(function (f) { return co(doc[f]); }); })) return false;
		// Cùng luật với kenh_zalo.chon_nhom: dòng phải đang bật và có mã chat.
		if (k.canNhom && !(doc[k.canNhom] || []).some(function (r) { return r && bat(r.bat) && co(r.chat_id); })) return false;
		return true;
	}

	// v596: ô đầu tiên còn thiếu của một kết nối, theo đúng thứ tự máy chủ đòi.
	function oThieu(doc, k) {
		var i;
		for (i = 0; k.can && i < k.can.length; i++) if (!co(doc[k.can[i]])) return k.can[i];
		if (k.canMot && !k.canMot.some(function (nh) { return nh.every(function (f) { return co(doc[f]); }); })) return k.canMot[0][0];
		if (k.canNhom) return k.canNhom;
		return '';
	}

	// v596: lỗi cụ thể của TỪNG Ô, để màn tô đỏ đúng ô và nói cách sửa. Nguồn duy
	// nhất: chip đỏ của kết nối cũng đọc từ đây (không tự dò lại chỗ khác).
	// Codex 3d0b446: máy chủ thật của Ahamove cho đối tác là partner-api.ahamove.com
	// (tài liệu môi trường của Ahamove, khớp mô tả ô trên doctype). api.ahamove.com
	// là sai chỗ. v608 (Codex 4337249728): máy chủ đã chịu đuôi /v3 (lib.aha_url bỏ
	// đuôi đó trước khi nối), nên ô này cũng phải nhận, cùng một luật chuẩn hoá.
	var AHAMOVE_THAT = 'https://partner-api.ahamove.com';
	function chuanBaseAhamove(base) {
		var b = String(base || '').trim().replace(/\/+$/, '').toLowerCase();
		while (/\/v3$/.test(b)) b = b.replace(/\/v3$/, '').replace(/\/+$/, '');
		return b;
	}
	function loiAhamove(base) {
		var b = chuanBaseAhamove(base);
		if (!b) return null;
		if (/apistg/.test(b)) {
			return { ghi: 'đang trỏ máy chủ chạy thử, phí giao thật sẽ lỗi',
				cau: 'Đây là máy chủ chạy thử. Đổi thành ' + AHAMOVE_THAT + ' để báo phí giao thật.' };
		}
		if (b !== AHAMOVE_THAT) {
			return { ghi: 'địa chỉ API chưa đúng, phí giao sẽ lỗi',
				cau: 'Không phải máy chủ thật của Ahamove. Chạy thật dùng ' + AHAMOVE_THAT + '.' };
		}
		return null;
	}
	function loiTruong(doc) {
		doc = doc || {};
		var ra = {};
		var aha = loiAhamove(doc.ahamove_base);
		if (aha) ra.ahamove_base = aha.cau;
		return ra;
	}

	// Trạng thái: ok xanh, no xám (chưa khai), off vàng (khai rồi nhưng tắt), err đỏ.
	// v597: THUẦN, bản JS của kenh_zalo.chon_nhom: có nhóm bật, có mã chat, nhận (loại, chủ đề) không.
	// v604: cùng luật Tin nhận với kenh_zalo.chon_nhom: nhóm đã tích tin thì chỉ nhận
	// đúng tin đã tích (bỏ qua loại, chủ đề); tin không mã không tới nhóm đó.
	function coNhomZalo(doc, loai, chuDe, maTin) {
		var tach = function (s) { return String(s || '').split(/[,;]/).map(function (x) { return x.trim(); }).filter(Boolean); };
		return ((doc || {}).zalo_nhom || []).some(function (r) {
			if (!r || !bat(r.bat) || !co(r.chat_id)) return false;
			var tn = tach(r.tin_nhan);
			// v817: nhóm tích mã gom thì nhận mọi mã nguồn gộp vào đó (cùng luật kenh_zalo.chon_nhom).
			if (tn.length) return !!maTin && (tn.indexOf(maTin) >= 0 || (!!ZALO_GOP[maTin] && tn.indexOf(ZALO_GOP[maTin]) >= 0));
			// Rà #779: tin chỉ tới nhóm đã tích rõ (kenh_zalo.CHI_KHI_TICH), nhóm để trống không nhận.
			if (ZALO_CHI_KHI_TICH[maTin]) return false;
			var lt = tach(r.loai_tin), cd = tach(r.chu_de);
			return (!lt.length || lt.indexOf(loai) >= 0) && (!cd.length || !chuDe || cd.indexOf(chuDe) >= 0);
		});
	}

	function tinhTrang(doc, bayGio) {
		doc = doc || {};
		var ra = KET_NOI.map(function (k) {
			var tr = !duKhai(doc, k) ? 'no' : (k.bat && !bat(doc[k.bat]) ? 'off' : 'ok');
			var ghi = tr === 'no' ? 'chưa khai' : (tr === 'off' ? 'đã khai, đang tắt' : 'đã khai');
			// v596: bấm "Khai" phải tới đúng ô còn thiếu, không phải ô đầu của mục.
			var toi = tr === 'no' ? (oThieu(doc, k) || k.toi) : (tr === 'off' ? k.bat : k.toi);
			var aha = k.ten === 'Ahamove' ? loiAhamove(doc.ahamove_base) : null;
			if (aha) { tr = 'err'; ghi = aha.ghi; toi = 'ahamove_base'; }
			return { ten: k.ten, trang: tr, ghi: ghi, toi: toi, muc: k.muc, hau: k.hau || '' };
		});
		// Còi báo động: hú trong 24 giờ qua là đỏ, kể cả khi đã khai đủ.
		var luc = co(doc.email_bao_dong_lan_cuoi) ? Date.parse(String(doc.email_bao_dong_lan_cuoi).replace(' ', 'T')) : NaN;
		var gio = isNaN(luc) ? null : Math.floor(((bayGio || Date.now()) - luc) / 3600000);
		// v597: đường báo là một nhóm Zalo nhận Cảnh báo chủ đề Hệ thống.
		// v604: anh Việt 18/10/2026 bỏ thư dự phòng (ô Email nhận thư cảnh báo không
		// còn là đường báo); đường duy nhất là nhóm Zalo nhận tin thư hỏng.
		var coDuong = coNhomZalo(doc, 'canh_bao', 'he_thong', 'ht_email_loi');
		// Codex #490: máy chủ (kenh_zalo.bao) không gửi gì khi công tắc Zalo Bot tắt, mà
		// thư dự phòng đã bỏ, nên có nhóm mà bot tắt thì chưa có đường báo thật: vàng.
		var botBat = bat(doc.zalo_bot_bat);
		var thu = { ten: 'Thư cảnh báo', toi: 'zalo_bot_bat', muc: 'sec_zalo_bot', hau: 'Email của tiệm hỏng mà không nhóm Zalo nào được báo.' };
		if (gio !== null && gio >= 0 && gio < 24) {
			thu.trang = 'err'; thu.ghi = 'hú còi ' + (gio === 0 ? 'chưa tới 1 giờ' : gio + ' giờ') + ' trước';
		} else if (coDuong && botBat) {
			thu.trang = 'ok'; thu.ghi = 'đã khai';
		} else if (coDuong) {
			thu.trang = 'off'; thu.ghi = 'đã khai, Zalo Bot đang tắt';
		} else {
			thu.trang = 'no'; thu.ghi = 'chưa khai';
		}
		ra.push(thu);
		return ra;
	}

	// Thứ tự HIỆN chip trên thanh: việc cần để ý lên trước (đỏ, vàng, xám rồi mới
	// xanh), giữ nguyên thứ tự gốc trong cùng một màu. Thanh chỉ hiện hai dòng
	// (Codex #435), nên chip cần xử lý phải nằm trong hai dòng đó.
	var THU_TU_MAU = { err: 0, off: 1, no: 2, ok: 3 };
	function xepTinhTrang(ds) {
		return (ds || []).map(function (t, i) { return { t: t, i: i }; }).sort(function (a, b) {
			return (THU_TU_MAU[a.t.trang] - THU_TU_MAU[b.t.trang]) || (a.i - b.i);
		}).map(function (x) { return x.t; });
	}

	// v596: tóm tắt cho đầu màn Cài đặt (app và Desk dùng chung). Trả số theo màu,
	// một câu tiếng Việt chỉ nêu phần khác 0, và danh sách việc cần xử lý xếp đỏ,
	// vàng, xám. Chỉ đếm kết nối thật, không đoán "ổn" cho phần không có kết nối.
	var CHU_MAU = { ok: 'ổn', no: 'chưa khai', off: 'đang tắt', err: 'đang lỗi' };
	function tongHop(ds) {
		ds = ds || [];
		var dem = { ok: 0, no: 0, off: 0, err: 0 };
		ds.forEach(function (t) { if (dem[t.trang] !== undefined) dem[t.trang]++; });
		var phan = ['ok', 'no', 'off', 'err'].filter(function (k) { return dem[k]; })
			.map(function (k) { return dem[k] + ' ' + CHU_MAU[k]; });
		return {
			dem: dem, tong: ds.length,
			cau: ds.length + ' kết nối' + (phan.length ? ': ' + phan.join(', ') : ''),
			can: xepTinhTrang(ds).filter(function (t) { return t.trang !== 'ok'; }),
		};
	}

	// Chip trên đầu từng mục: kết nối của mục đó, hoặc số công tắc đang bật.
	var CONG_TAC_MUC = { sec_vgb_tu_dong: ['tu_xuat_hddt', 'tu_ghi_so_bat', 'hang_tang_xuat_kho_that'] };
	function tinhTrangMuc(doc, bayGio) {
		var ra = {};
		tinhTrang(doc, bayGio).forEach(function (t) { ra[t.muc] = { trang: t.trang, ghi: t.ghi }; });
		Object.keys(CONG_TAC_MUC).forEach(function (m) {
			var ds = CONG_TAC_MUC[m];
			var n = ds.filter(function (f) { return bat((doc || {})[f]); }).length;
			ra[m] = { trang: n ? 'ok' : 'no', ghi: 'Đang bật ' + n + '/' + ds.length };
		});
		return ra;
	}

	// Codex #433 (AGENTS.md điều 17): khối chỉ đọc không kéo dài vô hạn. Hiện vài
	// dòng đầu, phần còn lại thành một dòng "và N nữa".
	var TOI_DA_DONG = 3;
	function catDong(the) {
		if (the.dong && the.dong.length > TOI_DA_DONG) {
			the.con = the.dong.length - TOI_DA_DONG;
			the.dong = the.dong.slice(0, TOI_DA_DONG);
		}
		return the;
	}

	function duoiSo(s) {
		s = String(s || '').trim();
		return s.length > 4 ? '…' + s.slice(-4) : s;
	}

	// Dữ liệu app tự ghi: mỗi ô thành một thẻ hoặc một dòng tóm tắt, kèm
	// đường mở đúng màn sửa trong app. Ô hỏng định dạng thì báo đỏ, không nổ.
	function tomTat(doc) {
		doc = doc || {};
		var diem = docJson(doc.vgb_diem_ban);
		var tenDiem = {};
		(Array.isArray(diem) ? diem : []).forEach(function (d) { if (d && d.ma) tenDiem[d.ma] = d.ten || d.ma; });
		function tenNguon(n) {
			n = String(n || '');
			if (n.indexOf('@diem:') === 0) return tenDiem[n.slice(6)] || ('Điểm ' + n.slice(6));
			if (n === '@phieu_cong_no') return 'Phiếu đòi nợ khách sỉ';
			return n;
		}
		var the = [];
		var dong = [];

		var tk = docJson(doc.vgb_tai_khoan_nhan);
		var tkThe = { ten: 'Tài khoản nhận chuyển khoản', duong: '/tai-khoan-ke-toan', dong: [] };
		if (tk === undefined) { tkThe.phu = 'Dữ liệu hỏng định dạng, mở app để khai lại'; tkThe.loi = 1; }
		else if (!tk) { tkThe.phu = 'Chưa khai, mọi điểm bán dùng tài khoản mặc định của máy'; }
		else {
			var md = tk.mac_dinh || {};
			tkThe.phu = 'Mặc định: ' + (md.bank || '?') + ' ' + duoiSo(md.stk);
			(tk.theo_nguon || []).forEach(function (x) {
				tkThe.dong.push({ trai: tenNguon(x.nguon), giua: (x.bank || '') + ' ' + duoiSo(x.stk),
					trang: (x.dung === undefined || bat(x.dung)) ? 'ok' : 'no',
					nhan: (x.dung === undefined || bat(x.dung)) ? 'Dùng' : 'Tắt' });
			});
		}
		the.push(catDong(tkThe));

		var dbThe = { ten: 'Điểm bán', duong: '/diem-ban', dong: [] };
		if (diem === undefined) { dbThe.phu = 'Dữ liệu hỏng định dạng'; dbThe.loi = 1; }
		else if (!diem || !diem.length) { dbThe.phu = 'Chưa khai'; }
		else {
			var coQuay = diem.filter(function (d) { return bat(d.co_quay); }).length;
			dbThe.phu = diem.length + ' điểm, ' + coQuay + ' điểm có quầy';
			diem.forEach(function (d) {
				dbThe.dong.push({ trai: d.ten || d.ma, giua: d.ma || '', trang: bat(d.co_quay) ? 'ok' : 'no', nhan: bat(d.co_quay) ? 'Có quầy' : 'Không quầy' });
			});
		}
		the.push(catDong(dbThe));

		var pt = docJson(doc.vgb_pt_thanh_toan_ds);
		var ptThe = { ten: 'Phương thức thanh toán', duong: '/phuong-thuc-thanh-toan', chip: [] };
		if (pt === undefined) { ptThe.phu = 'Dữ liệu hỏng định dạng'; ptThe.loi = 1; }
		else if (!pt || !pt.length) { ptThe.phu = 'Chưa khai'; }
		else {
			var dangBat = pt.filter(function (x) { return x && (x.bat === undefined || bat(x.bat)); });
			ptThe.phu = pt.length + ' phương thức, ' + dangBat.length + ' đang bật';
			dangBat.slice(0, 6).forEach(function (x) { ptThe.chip.push(x.nhan || x.ten || ''); });
			if (dangBat.length > 6) ptThe.chip.push('+' + (dangBat.length - 6));
		}
		the.push(ptThe);

		function demDs(o, ten, donVi, duong) {
			var v = docJson(doc[o]);
			var r = { ten: ten, duong: duong || '/phan-he-cai-dat', o: o };
			if (v === undefined) {
				// Có ô từ trước lưu dạng chữ thường (ví dụ danh sách mã điểm), không phải mã hỏng.
				r.ghi = String(doc[o]).slice(0, 60);
			} else if (v === null || (Array.isArray(v) && !v.length) || (typeof v === 'object' && !Object.keys(v).length)) {
				r.ghi = 'Chưa khai'; r.trong = 1;
			} else if (Array.isArray(v)) {
				r.ghi = v.length + ' ' + donVi;
			} else {
				r.ghi = 'Đã khai';
			}
			return r;
		}
		dong.push(demDs('vgb_may_in', 'Danh sách máy in', 'máy', '/may-in'));
		dong.push(demDs('vgb_mau_in_quay', 'Mẫu in của quầy', 'mẫu', '/mau-in'));
		dong.push(demDs('vgb_can_tem', 'Cân in tem', 'cân'));
		var nhip = docJson(doc.vgb_pancake_nhip);
		var nhipDong = { ten: 'Nhịp kéo đơn', duong: '/phan-he-cai-dat', o: 'vgb_pancake_nhip' };
		if (nhip && typeof nhip === 'object') {
			nhipDong.ghi = co(nhip.loi) ? 'Lần gần nhất báo lỗi' : ('Kéo được lần cuối ' + (nhip.ok_luc_nao || '?'));
			if (co(nhip.loi)) nhipDong.loi = 1;
		} else { nhipDong.ghi = 'Chưa chạy'; nhipDong.trong = 1; }
		dong.push(nhipDong);
		dong.push(demDs('vgb_hddt_quay', 'Điểm bán tự xuất hoá đơn điện tử', 'điểm'));
		dong.push(demDs('vgb_kpi_cau_hinh', 'Cấu hình KPI', 'mục', '/kpi-bang-chi-tieu'));
		dong.push(demDs('vgb_kho_sap', 'Ngưỡng kho', 'mục'));
		dong.push(demDs('vgb_nhap_khach_tien_do', 'Tiến độ nhập danh sách khách', 'đợt'));
		var qbm = { gioi_han: 'Giới hạn theo quyền', tat_ca: 'Ai cũng bỏ được', khong: 'Không ai bỏ được' };
		dong.push({ ten: 'Quyền bỏ món khỏi bill', duong: '/quyen-quay', o: 'vgb_quyen_bo_mon',
			ghi: co(doc.vgb_quyen_bo_mon) ? (qbm[doc.vgb_quyen_bo_mon] || doc.vgb_quyen_bo_mon) : 'Chưa khai', trong: co(doc.vgb_quyen_bo_mon) ? 0 : 1 });
		return { the: the, dong: dong };
	}

	// v579: anh Việt 06/10/2026, kèm ảnh bảng Nhóm nhận tin trên Desk chật nửa
	// cột, chỉ thấy "ERP ...", "zgr-d...", "thong...": *"Lỗi hiển thị, quá khó để
	// nhập liệu"*. Mỗi nhóm thành một thẻ đọc được, không hiện mã. Một nguồn cho
	// cả Desk và app.
	function tachMa(s) { return String(s || '').split(/[,;]/).map(function (x) { return x.trim(); }).filter(Boolean); }
	function tenMaZalo(cot, ma) { return ((ZALO_NHAN[cot] || {})[ma] || ['', ma])[1]; }
	var GHI_CHU_TIN = 'Tích tin nào thì nhóm nhận tin đó. Không tích tin nào thì nhóm nhận theo Loại tin và Chủ đề như cũ.';
	// v604: tên tin theo mã; mã lạ (đã bỏ khỏi danh mục) hiện câu chung, không lộ mã.
	// v817: mã gom trước, mã nguồn cũ (nhóm chưa qua bản vá) vẫn ra tên.
	function tenTin(ma) { return (ZALO_TIN_GOP[ma] || ZALO_TIN[ma] || [null, 'Tin không còn trong danh mục'])[1]; }
	// Danh mục tin gom theo bộ phận, đúng thứ tự BO_PHAN rồi thứ tự trong bảng.
	function tinTheoBoPhan() {
		return ZALO_BO_PHAN.map(function (bp) {
			// v817: hộp chọn liệt kê danh mục gom (34 loại tách theo bộ phận), không còn 138 mã nguồn.
			return { bo_phan: bp, tin: Object.keys(ZALO_TIN_GOP).filter(function (m) { return ZALO_TIN_GOP[m][0] === bp; })
				.map(function (m) { return { ma: m, ten: ZALO_TIN_GOP[m][1], giai_thich: ZALO_TIN_GOP[m][2], nhom: ZALO_TIN_GOP[m][3] }; }) };
		}).filter(function (x) { return x.tin.length; });
	}
	// v648 (anh Việt 11/11/2026: "ma trận tin báo làm anh nhức đầu mỗi lần tìm
	// rồi cài"): ô tìm trong hộp Chọn tin nhận. Gõ không dấu cũng được, mọi chữ
	// gõ phải có trong tên tin, dòng giải thích hoặc tên bộ phận. chiDaTich chỉ
	// giữ tin đã tích. Bộ phận không còn tin nào thì bỏ cả mục. MỘT nguồn cho app
	// và hai hộp trên Desk.
	// Chữ tìm ẩn theo từng phần của mã tin (không hiện ra màn): người tìm "đối soát"
	// phải ra cả tin "Bill thẻ, sàn không khớp báo cáo đối tác" dù tên không có chữ đó.
	var TU_KHOA_MA = { ds: 'đối soát', hddt: 'hoá đơn điện tử', ycsx: 'yêu cầu sản xuất', ycmh: 'yêu cầu mua hàng',
		ycdc: 'yêu cầu điều chuyển', app: 'phiếu chi', tkr: 'thiết kế riêng', mkt: 'marketing', ns: 'nhân sự tuyển dụng',
		tm: 'thu mua', bgd: 'giám đốc', ht: 'hệ thống', bep: 'bếp sản xuất', bh: 'bán hàng', kt: 'kế toán', si: 'bánh sỉ' };
	function chuTimTin(t, boPhan) {
		var them = String(t.ma || '').split('_').map(function (p) { return TU_KHOA_MA[p] || ''; }).join(' ');
		return boDau([t.ten, t.giai_thich, boPhan, them].join(' '));
	}
	function khopTim(chu, tu) {
		var cac = boDau(tu).split(/\s+/).filter(Boolean);
		return cac.every(function (c) { return chu.indexOf(c) >= 0; });
	}
	function locTin(bpDs, tu, chiDaTich, dang) {
		dang = dang || [];
		return (bpDs || []).map(function (bp) {
			return { bo_phan: bp.bo_phan, tin: bp.tin.filter(function (t) {
				return (!chiDaTich || dang.indexOf(t.ma) >= 0) && khopTim(chuTimTin(t, bp.bo_phan), tu);
			}) };
		}).filter(function (bp) { return bp.tin.length; });
	}
	// v817, rà #779: tách danh sách mã đang tích thành {dang: [mã gom đã tích đủ cả loại],
	// motPhan: {mã gom: [mã nguồn đang nhận]}} cho loại chỉ nhận một phần. Cùng luật
	// tin_gop.doi_tin_nhan: tích đủ mã nguồn của một loại mới coi là tích cả loại, KHÔNG
	// tự mở rộng. Mã lạ bỏ (máy chủ chặn mã lạ).
	function tachTinNhan(ds) {
		var dang = {}, mp = {};
		(ds || []).forEach(function (m) {
			if (ZALO_TIN_GOP[m]) { dang[m] = 1; return; }
			var g = ZALO_GOP[m];
			if (g) { mp[g] = mp[g] || []; if (mp[g].indexOf(m) < 0) mp[g].push(m); }
		});
		var motPhan = {};
		Object.keys(mp).forEach(function (g) {
			if (dang[g]) return;
			var du = ZALO_TIN_GOP[g][4].every(function (m) { return mp[g].indexOf(m) >= 0; });
			if (du) dang[g] = 1; else motPhan[g] = ZALO_TIN_GOP[g][4].filter(function (m) { return mp[g].indexOf(m) >= 0; });
		});
		return { dang: Object.keys(ZALO_TIN_GOP).filter(function (g) { return dang[g]; }), motPhan: motPhan };
	}
	// Ghép lại để lưu: loại đã tích lưu mã gom; loại còn nhận một phần (chưa bấm) lưu đúng
	// các mã nguồn cũ. Thứ tự theo danh mục gom.
	function ghepTinNhan(dang, motPhan) {
		motPhan = motPhan || {};
		var ra = [];
		Object.keys(ZALO_TIN_GOP).forEach(function (g) {
			if ((dang || []).indexOf(g) >= 0) ra.push(g);
			else if (motPhan[g]) ra = ra.concat(motPhan[g]);
		});
		return ra;
	}
	function chuanTinNhan(ds) { var t = tachTinNhan(ds); return ghepTinNhan(t.dang, t.motPhan); }
	// Câu cho loại đang nhận một phần: tên các tin con đang nhận.
	// Rà #779: nói rõ các tin sẽ nhận THÊM trước khi người quản trị tích cả loại.
	function chuMotPhan(g, ds) {
		ds = ds || [];
		var ten = function (m) { return (ZALO_TIN[m] || [null, m])[1]; };
		var them = ((ZALO_TIN_GOP[g] || [])[4] || []).filter(function (m) { return ds.indexOf(m) < 0; });
		return 'Đang nhận một phần: ' + ds.map(ten).join('; ') + '.' +
			(them.length ? ' Tích thì nhận thêm: ' + them.map(ten).join('; ') + '.' : '');
	}
	// Tóm tắt Tin nhận cho thẻ nhóm: tối đa 3 tên rồi "và N tin nữa" (điều 17).
	function tomTatTin(s) {
		var ds = tachMa(s);
		if (!ds.length) return '';
		var ten = ds.slice(0, 3).map(tenTin);
		return ds.length + ' tin: ' + ten.join(', ') + (ds.length > 3 ? ' và ' + (ds.length - 3) + ' tin nữa' : '');
	}
	function theNhomZalo(r) {
		r = r || {};
		var lt = tachMa(r.loai_tin).map(function (x) { return tenMaZalo('loai_tin', x); });
		var cd = tachMa(r.chu_de).map(function (x) { return tenMaZalo('chu_de', x); });
		var coNhom = co(r.chat_id), bat = parseInt(r.bat, 10) === 1;
		var tin = tomTatTin(r.tin_nhan);
		return {
			ten: co(r.ten_nhom) ? String(r.ten_nhom).trim() : 'Nhóm chưa đặt tên',
			// v604: nhóm đã tích Tin nhận thì thẻ nói tin, không nói loại, chủ đề (không dùng nữa).
			tin: tin,
			loai: tin ? 'Không dùng, nhóm nhận theo Tin nhận' : (lt.length ? lt.join(', ') : 'Mọi loại tin'),
			chu_de: tin ? 'Không dùng, nhóm nhận theo Tin nhận' : (cd.length ? cd.join(', ') : 'Mọi chủ đề'),
			im: co(r.im_tu) && co(r.im_den) ? 'Từ ' + r.im_tu + ' đến ' + r.im_den + ' chỉ gửi Cảnh báo, tin khác gom gửi sau' : 'Không đặt giờ im',
			trang: !coNhom ? 'no' : (bat ? 'ok' : 'off'),
			ghi: !coNhom ? 'Chưa chọn nhóm Zalo' : (bat ? 'Đang nhận tin' : 'Đang tắt'),
			guiThu: coNhom,
		};
	}

	// Nhảy tới một ô: mở đúng tab chứa ô, mở mục đang thu gọn, rồi mới cuộn.
	// Codex #433 vòng 3. Frappe 16.36 tự làm hai bước đầu trong scroll_to_field,
	// nhưng tự làm ở đây thì không phụ thuộc phiên bản Frappe, và có ca kiểm chạy được.
	function moToi(frm, fn) {
		var f = frm.get_field ? frm.get_field(fn) : (frm.fields_dict || {})[fn];
		if (!f) return false;
		if (f.tab && f.tab.is_active && !f.tab.is_active()) f.tab.set_active();
		if (f.section && f.section.is_collapsed && f.section.is_collapsed()) f.section.collapse(false);
		frm.scroll_to_field(fn);
		return true;
	}

	// Ô tìm: khớp mọi từ (bỏ dấu) trong nhãn, mô tả, tên tab, tên mục.
	function timTruong(tu, ds) {
		var cac = boDau(tu).split(/\s+/).filter(Boolean);
		if (!cac.length) return [];
		return (ds || []).map(function (x) {
			var nhan = boDau(x.nhan), toan = nhan + ' ' + boDau(x.mo) + ' ' + boDau(x.tab) + ' ' + boDau(x.muc);
			if (!cac.every(function (c) { return toan.indexOf(c) >= 0; })) return null;
			var diem = 0;
			cac.forEach(function (c) { if (nhan.indexOf(c) >= 0) diem += 10; });
			if (nhan.indexOf(cac[0]) === 0) diem += 5;
			return { x: x, diem: diem };
		}).filter(Boolean).sort(function (a, b) { return b.diem - a.diem; }).slice(0, 8).map(function (r) { return r.x; });
	}

	return { boDau: boDau, tinhTrang: tinhTrang, tinhTrangMuc: tinhTrangMuc, tomTat: tomTat, timTruong: timTruong,
		tongHop: tongHop, loiTruong: loiTruong, oThieu: oThieu,
		NHAN_CHON: NHAN_CHON, KET_NOI: KET_NOI, docJson: docJson, nganHangTheoBin: nganHangTheoBin, timNganHang: timNganHang, moToi: moToi, xepTinhTrang: xepTinhTrang, kiemCapNganHang: kiemCapNganHang,
		ZALO_NHAN: ZALO_NHAN, ZALO_DANH_MUC: ZALO_DANH_MUC, theNhomZalo: theNhomZalo, tachMa: tachMa,
		maNhomZalo: maNhomZalo, nhanNhomZalo: nhanNhomZalo,
		ZALO_TIN_GOP: ZALO_TIN_GOP, maGom: maGom, chuanTinNhan: chuanTinNhan,
		tachTinNhan: tachTinNhan, ghepTinNhan: ghepTinNhan, chuMotPhan: chuMotPhan, ZALO_CHI_KHI_TICH: ZALO_CHI_KHI_TICH,
		ZALO_TIN: ZALO_TIN, ZALO_BO_PHAN: ZALO_BO_PHAN, coNhomZalo: coNhomZalo, tenTin: tenTin, tinTheoBoPhan: tinTheoBoPhan,
		tomTatTin: tomTatTin, GHI_CHU_TIN: GHI_CHU_TIN, locTin: locTin, khopTim: khopTim, chuTimTin: chuTimTin };
})();

if (typeof window !== 'undefined') window.VGB_CD = VGB_CD;
}
if (typeof module !== 'undefined' && module.exports) module.exports = VGB_CD;
