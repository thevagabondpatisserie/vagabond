# -*- coding: utf-8 -*-
"""v817: gom 138 loại tin Zalo nội bộ thành 34 loại (anh Việt 13/12/2026: "138 loại
tin nhiều quá lại còn trùng nhau. Lên kế hoạch gom lại đi em"; kế hoạch duyệt
14/12/2026, làm cả 4 đợt trong một PR).

THUẦN, không chạm Frappe. Hai tầng:
- kenh_zalo.TIN giữ nguyên các mã NGUỒN (mã tin ghi trên từng dòng Vagabond Tin Kenh,
  chuông trong app, chống trùng và kiểm lại trước khi gửi đều đọc mã này).
- TIN_GOP là danh mục người dùng TÍCH ở ô "Tin nhận" của nhóm Zalo: 34 loại tin, mỗi
  loại tách theo bộ phận để tin chỉ tới đúng bộ phận phải làm (luật "tới lượt ai,
  người đó nhận"). Một nhóm tích một dòng TIN_GOP là nhận mọi mã nguồn gộp vào dòng đó.

Mã gom: "<loại mới>_<bộ phận>", ví dụ v1_kt là "Phiếu chi, đề nghị chi tới lượt bạn"
cho kế toán. Loại mới theo kế hoạch: V1-V21 Việc cần làm, C1-C6 Cảnh báo khẩn, B1-B6
Bản tin, K1 Lỗi kỹ thuật. Bản JS VGB_ZALO_TIN_GOP trong cai_dat_loi_chung.js phải
trùng từng chữ (ca thu_gom_tin_zalo_817)."""

# Viết tắt bộ phận trong mã gom, cùng thứ tự kenh_zalo.BO_PHAN.
MA_BO_PHAN = {
	"Ban giám đốc": "bgd", "Hoá đơn, kế toán": "kt", "Bán hàng, cửa hàng": "bh", "Bếp": "bep",
	"Thu mua": "tm", "Kho": "kho", "Nhân sự": "ns", "Marketing": "mkt", "Hệ thống": "ht"}

# Loại mới -> (nhóm hiển thị, tên chung). Nhóm hiển thị là một trong 4 nhóm của kế hoạch.
LOAI_MOI = {
	"v1": ("Việc cần làm", "Phiếu chi, đề nghị chi tới lượt bạn"),
	"v2": ("Việc cần làm", "Hoàn tiền cho khách"),
	"v3": ("Việc cần làm", "Đề xuất món, công thức tới lượt bạn"),
	"v4": ("Việc cần làm", "Đơn thiết kế riêng tới lượt bạn"),
	"v5": ("Việc cần làm", "Đơn sỉ web tới lượt bạn"),
	"v6": ("Việc cần làm", "Đặt bàn, tiệc chờ xác nhận"),
	"v7": ("Việc cần làm", "Đơn giao cần xử lý tại quầy"),
	"v8": ("Việc cần làm", "Khách tại bàn cần quầy"),
	"v9": ("Việc cần làm", "Yêu cầu sản xuất cho bếp"),
	"v10": ("Việc cần làm", "Kế hoạch và ghi sản lượng của bếp"),
	"v11": ("Việc cần làm", "Việc kho đầu ngày (06:00)"),
	"v12": ("Việc cần làm", "Phiếu kho chờ đếm, ghi sổ, xác nhận"),
	"v13": ("Việc cần làm", "Kiểm kê chờ duyệt"),
	"v14": ("Việc cần làm", "Việc thu mua"),
	"v15": ("Việc cần làm", "Việc kế toán buổi sáng (09:00)"),
	"v16": ("Việc cần làm", "Việc kế toán trong ngày"),
	"v17": ("Việc cần làm", "Việc giám đốc chờ duyệt"),
	"v18": ("Việc cần làm", "Ứng viên chờ gọi"),
	"v19": ("Việc cần làm", "Chấm công, việc của ca"),
	"v20": ("Việc cần làm", "Kỳ công và lương"),
	"v21": ("Việc cần làm", "Marketing tới lượt bạn"),
	"c1": ("Cảnh báo khẩn", "Cuối ngày chưa chốt sổ, hoá đơn"),
	"c2": ("Cảnh báo khẩn", "Tiền mặt lệch"),
	"c3": ("Cảnh báo khẩn", "Thư giả danh đối tác, phí cao hơn hợp đồng"),
	"c4": ("Cảnh báo khẩn", "Sales cần kiểm đơn ngay"),
	"c5": ("Cảnh báo khẩn", "Hàng nhận thiếu, kho xuất thiếu"),
	"c6": ("Cảnh báo khẩn", "Kênh gửi cho khách, quảng cáo đang dừng"),
	# v838: sổ Thiết bị và bảo trì (bao_tri.py).
	"c7": ("Cảnh báo khẩn", "Máy hỏng, quá hạn vệ sinh"),
	"b1": ("Bản tin", "Bản tin tối cho giám đốc (23:50)"),
	"b2": ("Bản tin", "Nhật ký kho cuối ngày (22:00)"),
	"b3": ("Bản tin", "Bảng bánh trong ngày"),
	"b4": ("Bản tin", "Đơn web từng đơn"),
	"b5": ("Bản tin", "Bản tin tuần, tháng"),
	"b6": ("Bản tin", "Bản tin phát hành app"),
	"k1": ("Lỗi kỹ thuật", "Lỗi kỹ thuật"),
}

# Mã nguồn (kenh_zalo.TIN) -> loại mới. Bộ phận lấy theo bộ phận của mã nguồn.
LOAI_CUA_MA = {
	# Việc cần làm
	"bgd_app_cho_duyet": "v1", "kt_de_nghi_chi": "v1", "kt_app_da_duyet": "v1", "kt_app_tra_lai": "v1",
	"kt_app_da_chi": "v1", "kt_de_nghi_chi_da_chi": "v1",
	# v930: hồ sơ thanh toán trên app (tin_ho_so_tt.py).
	"kt_hstt_cho_kiem": "v1", "kt_hstt_da_duyet": "v1", "bgd_hstt_cho_duyet": "v1", "tm_hstt_tra_lai": "v14",
	"tm_hstt_thu_loi": "v14", "tm_ncc_doi_chieu": "v14", "tm_ncc_don_mua": "v14", "tm_hstt_da_chi": "b2",
	"kt_hoan_tien": "v2", "bh_hoan_tien_xong": "v2", "kt_hoan_coc_xong": "v2",
	"kt_cong_thuc_cho": "v3", "kt_mon_moi_cho": "v3", "bh_mon_moi": "v3", "bep_cong_thuc_tra_lai": "v3",
	"bep_mon_moi": "v3", "mkt_mon_moi": "v3",
	"bh_tkr_moi": "v4", "bh_tkr_da_coc": "v4", "bh_tkr_tu_van": "v4", "bep_tkr_da_coc": "v4", "bep_event": "v4",
	"bh_si_dang_ky": "v5", "bh_si_don_moi": "v5", "bh_si_da_tt": "v5", "bep_si_don": "v5",
	"bh_si_gia_hd": "v5", "bh_si_hd_het_han": "v5",
	"bh_dat_ban": "v6", "bh_dat_ban_xac_nhan": "v6", "bh_dat_ban_huy": "v6", "bh_dat_ban_sap_toi": "v6", "bh_tiec": "v6",
	"bh_ahamove_huy": "v7", "bh_weborder_moi": "v7", "bh_weborder_tx_huy": "v7",
	"bh_goi_mon_tai_ban": "v8", "bh_ban_da_chuyen_khoan": "v8", "bh_khach_can_tro_giup": "v8", "bh_tang_cho_ql": "v8", "bh_tang_can_khai": "v8",
	"bh_banh_thieu_ngay_mai": "v9", "bh_menu_dat_truoc": "v9", "bep_ycsx_moi": "v9", "bep_ycsx_huy": "v9", "bep_ycsx_ngay_mai": "v9",
	"bep_thieu_nvl_ngay_mai": "v9",
	"bep_ke_hoach_sx": "v10", "bep_lenh_chua_xong": "v10", "bep_chua_chot_ke_hoach": "v10", "bep_chua_ghi_nhan": "v10",
	"bep_kiem_ke_sang": "v11", "kho_ycdc_treo": "v11", "kho_chuyen_nvl_may_soan": "v11", "kho_chuyen_nvl_chua_soan": "v11",
	"kho_bao_tri_sang": "v11", "kho_xe_giao": "v11", "kho_lo_sap_het_han": "v11", "kho_ton_duoi_muc": "v11", "kho_ton_am": "v11",
	"kho_kiem_ke_sang": "v11",
	"kho_nhap_cho_kiem": "v12", "kho_chuyen_chua_nhan": "v12", "kho_ycdc_moi": "v12", "kho_huy_cho_ghi_so": "v12",
	"bgd_kiem_ke_qua_han": "v13", "kho_kiem_ke_cho_duyet": "v13", "kho_kiem_ke_qua_han": "v13",
	"tm_yeu_cau_mua": "v14", "tm_gia_in": "v14", "tm_don_mua_tre_hen": "v14", "tm_gom_mua": "v14",
	"tm_du_chi": "v14",
	# v1053: giao dư, hoá đơn lệch hàng đã nhận.
	"tm_hang_da_nhap": "v14", "tm_hang_giao_du": "v14", "tm_lech_phieu_giao": "v14", "kho_tra_hang_du": "v12",
	# v1182: hoá đơn mua đã ghi sổ mà hết hiệu lực.
	"kt_hd_mua_thay_the": "v15",
	# v930: hàng đã đặt chưa về (don_mua_cho.py).
	"tm_bo_phan_hoi_hang": "v14", "bep_hang_cho_ve": "v14", "bh_hang_cho_ve": "v14",
	"hd_dau_vao": "v15", "kt_diem_het_han": "v15", "kt_tien_chua_gan": "v15", "kt_tien_ra_chua_gan": "v15",
	"kt_nop_nh_chua_khop": "v15", "kt_ds_thieu_thu": "v15", "kt_ds_lech_tien": "v15", "kt_ds_chua_thay_tien": "v15", "kt_ds_don_thieu_erp": "v15", "kt_ds_bill_lech": "v15",
	"kt_tra_truoc_erp": "v16", "kt_tra_truoc_kiem": "v16", "kt_hop_dong_dc": "v16", "kt_the_onepay": "v16",
	"bh_don_web_treo": "v16",
	# #780 (gộp đợt #782): quầy cà thẻ cho hoá đơn trong phiếu đòi nợ, cùng loại với kt_the_onepay.
	"kt_tnq_phieu": "v16",
	# v1183: phiếu sản xuất thiếu dòng hộp, đế, túi (bao_bi_sx.py).
	"kt_sx_thieu_bao_bi": "v16",
	# v890: giá hợp đồng sỉ thấp hơn mức sàn chờ Kế toán duyệt.
	"kt_gia_hd_si_cho": "v16",
	"bgd_lo_chi": "v17", "bgd_kiem_quy_lech": "v17", "bgd_ds_tai_tay": "v17", "bgd_tang_cho_duyet": "v17",
	"ns_ung_vien_moi": "v18", "ns_ung_vien_qua_han": "v18", "bgd_ung_vien_qua_han": "v18",
	"ns_quen_cham": "v19", "ns_viec_nhac": "v19", "ns_viec_khong": "v19", "ns_viec_danh_gia": "v19", "ns_diem_lech": "v19", "ns_don_cho_duyet": "v20",
	"ns_khoa_ky": "v20", "ns_gui_luong": "v20", "ns_bien_dong": "v20", "ns_ho_so_qua_han": "v20",
	"mkt_banh_cho_anh": "v21", "mkt_bai_cho_duyet": "v21", "mkt_bai_dang_den_gio": "v21", "mkt_bai_gd_duyet": "v21",
	# v949: brief thiết kế (brief_thiet_ke.py).
	"mkt_banh_chup_xong": "v21",
	"mkt_brief": "v21", "bgd_brief_cho_duyet": "v17",
	# v954: kế hoạch marketing (ke_hoach_marketing.py).
	"mkt_ke_hoach": "v21", "bgd_ke_hoach_cho_duyet": "v17",
	# v956: quán sỉ tới hẹn (tim_khach_si.py).
	"mkt_khach_si_hen": "v21",
	# v958: giảm giá Food App (giam_gia_app.py).
	"mkt_giam_gia_app": "v21", "bgd_giam_gia_app": "v17",
	# Cảnh báo khẩn
	"hd_ket_ghi_so": "c1", "hd_don_chua_ghi_so": "c1", "hd_hddt_sot": "c1", "hd_giu_ngay_cu": "c1", "hd_trung": "c1",
	"bgd_ket_lech": "c2",
	"kt_ds_thu_gia_danh": "c3", "kt_ds_phi_cao": "c3",
	"bh_ton_web_loi": "c4", "bh_thong_tin_hd_sai": "c4", "bh_pancake_lech_tong": "c4", "bh_ahamove_phi": "c4",
	"bep_hang_tra_thieu": "c5", "kho_nhan_thieu_ton": "c5",
	"mkt_zalo_mau_loi": "c6", "mkt_meta_loi": "c6",
	"kho_bao_tri": "c7", "bh_bao_tri": "c7", "bep_bao_tri": "c7", "bgd_bao_tri_qua_han": "c7",
	# Bản tin
	"bgd_bao_cao_ngay": "b1", "bgd_tien_cuoi_ngay": "b1",
	"kt_don_hom_truoc": "b2",
	"kt_xuat_huy_gia_von": "b2", "kt_kiem_ke_lech": "b2", "bep_lenh_sx_xuat_nvl": "b2", "tm_don_mua_moi": "b2",
	"kho_da_nhap": "b2", "kho_da_chuyen": "b2", "kho_da_nhan_chuyen": "b2", "kho_da_huy": "b2", "kho_xuat_noi_bo": "b2",
	"kho_giao_si": "b2", "kho_kiem_ke_da_ghi_so": "b2",
	"bh_banh_co_san": "b3", "bep_san_luong_ngay": "b3", "kho_ton_quay_cuoi_ngay": "b3",
	"bh_don_web_da_tra": "b4", "bh_don_web_moi": "b4",
	"bgd_tien_tuan": "b5", "bgd_diem_sang_tuan": "b5", "bgd_lai_lo_thang": "b5", "kt_du_lieu_hao_hut": "b5", "bep_du_lieu_hao_hut": "b5",
	"kho_hang_nam_im": "b5", "mkt_bao_cao_uu_dai": "b5", "mkt_meta_goi_y": "b5",
	"ht_phat_hanh": "b6",
	# Lỗi kỹ thuật
	"ht_email_loi": "k1", "ht_ds_hop_thu_loi": "k1", "ht_ds_tep_loi": "k1",
}

# Tên riêng của dòng gom khi tên chung không đúng với bộ phận đó (mã gom -> tên).
TEN_RIENG = {
	"v1_bgd": "Phiếu chi chờ giám đốc duyệt",
	"v2_bh": "Đã hoàn tiền cho khách",
	"v3_bh": "Đề xuất món của Sales: đã có mã hoặc bị trả lại",
	"v3_bep": "Đề xuất món, công thức của Bếp: đã có mã hoặc bị trả lại",
	"v3_mkt": "Đề xuất món của Marketing: đã có mã hoặc bị trả lại",
	"v4_bep": "Đơn thiết kế riêng đã cọc, đơn event cho bếp",
	"v5_bep": "Đơn sỉ web cần làm",
	"v9_bh": "Bánh khách đặt: ngày mai còn thiếu, menu đặt trước chờ duyệt",
	"v11_bep": "Kiểm kê sáng của bếp",
	"v13_bgd": "Kiểm kê chờ duyệt quá 3 ngày, lên giám đốc",
	"c7_bgd": "Máy quá hạn vệ sinh quá 3 ngày, lên giám đốc",
	"c7_bh": "Máy ở cửa hàng hỏng hoặc quá hạn vệ sinh",
	"c7_bep": "Máy ở bếp hỏng hoặc quá hạn vệ sinh",
	# v930: hàng bộ phận đã xin, Thu mua đã đặt mà trễ hẹn (don_mua_cho.py).
	"v14_bep": "Hàng bếp xin đã đặt mà trễ hẹn",
	"v14_bh": "Hàng cửa hàng xin đã đặt mà trễ hẹn",
	"v18_bgd": "Ứng viên quá 3 ngày chưa ai gọi, lên giám đốc",
	"v16_bh": "Đơn web treo chưa vào Đơn hàng Madeleine",
	"b2_kt": "Nhật ký kho cuối ngày, kèm giá vốn và chênh lệch (22:00)",
	"b2_bep": "Nhật ký bếp cuối ngày: lệnh đã xuất nguyên liệu (22:00)",
	"b2_tm": "Nhật ký thu mua cuối ngày: đơn mua vừa đặt, hồ sơ đã chuyển tiền (22:00)",
	"b3_bh": "Bánh có sẵn hôm nay",
	"b3_bep": "Sản lượng cuối ngày từng bếp (21:00)",
	"b3_kho": "Tồn bánh cuối ngày từng chi nhánh (23:00)",
	"b5_bgd": "Bản tin tiền tuần, điểm sáng tuần, lãi lỗ tháng",
	"b5_kt": "Dữ liệu tính hao hụt (Thứ Hai)",
	"b5_bep": "Dữ liệu sản xuất cần ghi đủ (Thứ Hai)",
	"b5_kho": "Hàng nằm im 30 ngày (Thứ Hai)",
	"b5_mkt": "Báo cáo ưu đãi Zalo, gợi ý quảng cáo Meta (Thứ Hai)",
}


def ma_gom(ma_nguon, tin):
	"""THUẦN: mã gom của một mã nguồn theo bộ phận của nó trong `tin` (kenh_zalo.TIN); None nếu chưa khai."""
	loai, v = LOAI_CUA_MA.get(ma_nguon), (tin or {}).get(ma_nguon)
	if not loai or not v or v[0] not in MA_BO_PHAN:
		return None
	return "%s_%s" % (loai, MA_BO_PHAN[v[0]])


def _so_loai(k):
	return ("vcbk".index(k[0]), int(k[1:]))


def dung_danh_muc(tin, bo_phan):
	"""THUẦN: (TIN_GOP, GOP) từ kenh_zalo.TIN.

	TIN_GOP: mã gom -> (bộ phận, tên, giải thích, nhóm hiển thị, [mã nguồn]), xếp theo
	bộ phận rồi theo loại mới (V trước C, B, K). Giải thích liệt kê các tin cũ đã gộp,
	để người tích biết nhận những gì. GOP: mã nguồn -> mã gom."""
	gop, gom = {}, {}
	for ma in tin:
		g = ma_gom(ma, tin)
		if g:
			gop[ma] = g
			gom.setdefault(g, []).append(ma)
	thu_tu = sorted(gom, key=lambda g: (list(bo_phan).index(tin[gom[g][0]][0]), _so_loai(g.split("_")[0])))
	ra = {}
	for g in thu_tu:
		loai = g.split("_")[0]
		nhom, ten = LOAI_MOI[loai]
		cu = [tin[m][1] for m in gom[g]]
		giai = "Gồm: " + "; ".join(cu) + "."
		ra[g] = (tin[gom[g][0]][0], TEN_RIENG.get(g, ten), giai, nhom, list(gom[g]))
	return ra, gop


def doi_tin_nhan(tin_nhan, gop, tin_gop):
	"""THUẦN: chuỗi Tin nhận mới khi đổi mã nguồn sang mã gom; None nếu không đổi.

	Rà độc lập #779 (15/12/2026): bản vá KHÔNG được mở rộng phạm vi nhận tin của nhóm.
	Nhóm đã tích ĐỦ mọi mã nguồn của một mã gom thì đổi sang mã gom (nhận đúng như cũ).
	Nhóm chỉ tích một phần thì GIỮ nguyên các mã nguồn đó (chon_nhom vẫn nhận mã nguồn);
	muốn nhận cả loại thì người quản trị tự tích trong hộp Chọn tin nhận. Nhóm để trống
	giữ nguyên. Mã đã là mã gom giữ nguyên. Mã lạ giữ nguyên để kiem_bo_loc báo ra.
	Thứ tự theo TIN_GOP, mã nguồn giữ lại đứng ở chỗ mã gom của nó."""
	cu = [m.strip() for m in str(tin_nhan or "").replace(";", ",").split(",") if m.strip()]
	if not cu:
		return None
	co, nguon, la = set(), {}, []
	for m in cu:
		if m in tin_gop:
			co.add(m)
		elif m in gop:
			nguon.setdefault(gop[m], [])
			if m not in nguon[gop[m]]:
				nguon[gop[m]].append(m)
		elif m not in la:
			la.append(m)
	ra = []
	for g in tin_gop:
		if g in co or (g in nguon and set(nguon[g]) == set(tin_gop[g][4])):
			ra.append(g)
		elif g in nguon:
			ra += [m for m in tin_gop[g][4] if m in nguon[g]]
	moi = ", ".join(ra + la)
	return None if moi == ", ".join(cu) else moi


def them_khi_tich_ca_loai(tin_nhan, gop, tin_gop):
	"""THUẦN: {mã gom: [mã nguồn sẽ nhận thêm]} nếu nhóm tích cả loại cho các loại đang
	nhận một phần. Dùng để xem trước, không đổi gì."""
	cu = {m.strip() for m in str(tin_nhan or "").replace(";", ",").split(",") if m.strip()}
	ra = {}
	for g, v in tin_gop.items():
		co = [m for m in v[4] if m in cu]
		if co and g not in cu and len(co) < len(v[4]):
			ra[g] = [m for m in v[4] if m not in cu]
	return ra


# Luật gom 3 "cùng giờ, cùng người thì một tin" và luật 4 "chỉ để biết thì vào bản tin"
# (anh Việt chốt 14/12/2026: kho 06:00, kế toán 09:00, nhật ký kho 22:00). Mã nguồn ở
# đây không gửi ngay: tin được giữ ("Hoãn gom") rồi tới giờ gom thì mỗi nhóm Zalo nhận
# MỘT tin cho mỗi dòng gom, mỗi việc một dòng kèm đường mở. Cảnh báo khẩn không nằm ở đây.
# Mã nguồn -> các giờ gom trong ngày (HH:MM). Nơi phát của tin sáng phải chạy TRƯỚC giờ gom
# (hooks.py đã dời), tin tới sau giờ gom cuối thì vào lượt gom hôm sau.
GIO_GOM = {}
for _ma in ("kho_lo_sap_het_han", "kho_ton_duoi_muc", "kho_ton_am", "kho_ycdc_treo", "bep_kiem_ke_sang", "kho_kiem_ke_sang"):
	GIO_GOM[_ma] = ("06:00",)
for _ma in ("kt_tien_chua_gan", "kt_tien_ra_chua_gan", "kt_nop_nh_chua_khop", "kt_ds_thieu_thu", "kt_ds_lech_tien", "kt_ds_chua_thay_tien",
		"kt_ds_don_thieu_erp", "kt_ds_bill_lech", "hd_dau_vao", "kt_diem_het_han", "kt_hd_mua_thay_the"):
	GIO_GOM[_ma] = ("09:00",)
# v1071 (anh Việt 26/12/2026): phiếu nhập chờ đếm và hàng chuyển tới chưa nhận chung một tin, 2 lần mỗi ngày.
for _ma in ("kho_nhap_cho_kiem", "kho_chuyen_chua_nhan"):
	GIO_GOM[_ma] = ("10:00", "16:00")
# V14: yêu cầu mua lẻ không báo từng phiếu, gom 09:00 và 15:00.
GIO_GOM["tm_yeu_cau_mua"] = ("09:00", "15:00")
# B2: nhật ký kho cuối ngày thay các tin "đã xong" từng phiếu.
for _ma in ("kho_da_nhap", "kho_da_chuyen", "kho_da_nhan_chuyen", "kho_da_huy", "kho_xuat_noi_bo", "kho_giao_si",
		"kho_kiem_ke_da_ghi_so", "kt_xuat_huy_gia_von", "kt_kiem_ke_lech", "bep_lenh_sx_xuat_nvl", "tm_don_mua_moi",
		"tm_hstt_da_chi", "kt_don_hom_truoc"):
	GIO_GOM[_ma] = ("22:00",)
# Luật 2 "tới lượt ai, người đó nhận": bước cuối "đã chi" của phiếu chi, đề nghị chi không
# còn việc cho ai, nên vào nhật ký cuối ngày của kế toán thay vì một tin mỗi phiếu.
for _ma in ("kt_app_da_chi", "kt_de_nghi_chi_da_chi"):
	GIO_GOM[_ma] = ("22:00",)
# B1: báo cáo cuối ngày (23:30) và tiền cuối ngày (đã dời về 23:30) thành một tin 23:50.
for _ma in ("bgd_bao_cao_ngay", "bgd_tien_cuoi_ngay"):
	GIO_GOM[_ma] = ("23:50",)
del _ma

# Tiêu đề riêng của tin gộp cho mã nguồn mà tên dòng gom không hợp (tin "đã xong" nằm
# trong dòng gom việc cần làm): mã nguồn -> tiêu đề. Tách thành tin gộp riêng.
TIEU_DE_GOM = {
	"kt_don_hom_truoc": "Đơn hôm trước máy đã tự ghi sổ (22:00)",
	"kt_app_da_chi": "Phiếu chi, đề nghị chi đã chi trong ngày (22:00)",
	"kt_de_nghi_chi_da_chi": "Phiếu chi, đề nghị chi đã chi trong ngày (22:00)",
	"tm_hstt_da_chi": "Hồ sơ thanh toán của bạn đã chuyển tiền trong ngày (22:00)",
}

# v1071 (anh Việt chọn 26/12/2026 "Rút 6 loại, giữ đơn web"). Tin không còn báo nhóm Zalo nào:
RUT_KHOI_NHOM = ("bh_ban_da_chuyen_khoan", "bh_dat_ban_xac_nhan", "bh_dat_ban_huy")
# Tin chỉ nhóm Kế toán nhận (nhóm đang nhận cả loại c1_kt):
CHI_KE_TOAN = ("hd_ket_ghi_so", "hd_don_chua_ghi_so")
# Không nhóm nào nhận thì tin vẫn vào chuông trong app cho đúng bộ phận:
CHUONG_RIENG = "Chuông riêng"     # v1183: dòng chuông chỉ của một người (ô nguoi_giu)
# v1382 (anh Việt 01/01/2027 "tắt hết mấy cái tin này đi chứ nó nhiều tin rối quá"): nhật ký cuối ngày
# 22:00 (loại b2) thôi gửi nhóm Zalo, chỉ còn ở chuông. Nhóm nào muốn nhận lại thì tự tích.
NHAT_KY = tuple(m for m, loai in LOAI_CUA_MA.items() if loai == "b2")
# tm_hstt_da_chi gửi đích danh người lập hồ sơ (chuông riêng của họ), không đưa lên chuông cả bộ phận.
VAN_VAO_CHUONG = frozenset(RUT_KHOI_NHOM + ("bep_ycsx_moi",) + tuple(m for m in NHAT_KY if m != "tm_hstt_da_chi"))


def can_dong_trong_app(ma_tin, nhan):
	"""THUẦN: tin này cần một dòng sổ chỉ cho chuông không (không nhóm Zalo nào nhận)."""
	return ma_tin in VAN_VAO_CHUONG and not any(not n.get("rieng") for n in nhan or [])


def bo_tin(tin_nhan, bo, tin_gop):
	"""THUẦN: chuỗi Tin nhận mới sau khi bỏ các mã nguồn `bo`; None nếu không đổi.

	Mã gom có chứa mã bị bỏ được tách thành các mã nguồn còn lại. Bỏ xong mà trống thì KHÔNG
	đổi: chon_nhom coi ô trống là nhận tất cả."""
	cu = [m.strip() for m in str(tin_nhan or "").replace(";", ",").split(",") if m.strip()]
	ra = []
	for m in cu:
		con = tin_gop[m][4] if m in tin_gop and set(tin_gop[m][4]) & set(bo) else [m]
		ra += [x for x in con if x not in bo and x not in ra]
	return ", ".join(ra) if ra and ra != cu else None


def rut_khoi_cac_nhom(rows, tin_gop):
	"""THUẦN: {tên dòng: Tin nhận mới} cho các nhóm phải đổi.

	Kẹt ghi sổ chỉ rút khi còn ít nhất một nhóm Kế toán ĐANG BẬT, có mã chat, nhận cả loại
	c1_kt; không thì để nguyên, không để cảnh báo tiền rơi mất."""
	co_kt = lambda r: "c1_kt" in [m.strip() for m in str(r.get("tin_nhan") or "").replace(";", ",").split(",")]
	con_kt = any(co_kt(r) and int(r.get("bat") or 0) and str(r.get("chat_id") or "").strip() for r in rows or [])
	ra = {}
	for r in rows or []:
		bo = RUT_KHOI_NHOM + (CHI_KE_TOAN if con_kt and not co_kt(r) else ())
		moi = bo_tin(r.get("tin_nhan"), bo, tin_gop)
		if moi:
			ra[r["name"]] = moi
	return ra


def rut_nhat_ky(rows, tin_gop):
	"""THUẦN, v1382: {tên dòng: {ô: giá trị}} cho các nhóm đang tích nhật ký cuối ngày.

	Nhóm còn tin khác thì bỏ tích phần nhật ký. Nhóm CHỈ nhận nhật ký thì tắt nhóm, không để trống
	ô Tin nhận (trống là nhận tất cả). Nhóm để trống sẵn không đổi: kenh_zalo.CHI_KHI_TICH đã chặn."""
	ra = {}
	for r in rows or []:
		co = [m.strip() for m in str(r.get("tin_nhan") or "").replace(";", ",").split(",") if m.strip()]
		if not any(set(tin_gop[m][4] if m in tin_gop else [m]) & set(NHAT_KY) for m in co):
			continue
		moi = bo_tin(r.get("tin_nhan"), NHAT_KY, tin_gop)
		if moi:
			ra[r["name"]] = {"tin_nhan": moi}
		elif int(r.get("bat") or 0):
			ra[r["name"]] = {"bat": 0}
	return ra


# Loại gom gửi NGUYÊN VĂN từng tin nối nhau (bản tin dài có sẵn mẫu riêng); loại khác
# gửi mỗi tin một dòng (dòng đầu và đường mở).
GOM_NGUYEN_VAN = {"b1"}
# v1393 (anh Việt 02/01/2027, ảnh tin 09:00 của Kế toán: "rối như canh hẹ, lùng ca lùng cùng chẳng hiểu gì cả"):
# loại này mỗi việc MỘT tin riêng, không nối nhiều việc vào một dòng. Nhiều việc quá thì TOI_DA_TIN_RIENG
# tin đầu đi riêng, phần còn lại chung một tin chỉ ghi tên việc và đường mở (bot có hạn mức tin mỗi tháng).
GOM_TUNG_VIEC = {"v15"}
TOI_DA_TIN_RIENG = 3
# Tên kế toán AI, anh Việt chọn 02/01/2027. Ký cuối mỗi tin việc kế toán buổi sáng.
KE_TOAN_AI = "Financier Kiểm Kế"
# Việc của văn phòng: thứ Bảy, Chủ nhật, ngày lễ không gửi, dồn sang giờ gom ngày làm việc kế tiếp.
NGHI_CUOI_TUAN = {"v15"}


def _phut(hhmm):
	h, m = str(hhmm).split(":")
	return int(h) * 60 + int(m)


def han_gom(tao, cac_gio):
	"""THUẦN: lúc gửi của một tin giữ tạo lúc `tao` (datetime): giờ gom đầu tiên từ `tao`
	trở đi, hôm nay hoặc hôm sau. Tin tạo đúng giờ gom thì đi ngay lượt đó."""
	import datetime as _dt

	goc = tao.replace(second=0, microsecond=0)
	pt = tao.hour * 60 + tao.minute + (1 if (tao.second or tao.microsecond) else 0)
	cac = sorted(_phut(g) for g in cac_gio)
	for p in cac:
		if p >= pt:
			return goc.replace(hour=0, minute=0) + _dt.timedelta(minutes=p)
	return goc.replace(hour=0, minute=0) + _dt.timedelta(days=1, minutes=cac[0])


def den_luot_gom(ma_tin, tao, bay_gio, la_nghi=None):
	"""THUẦN: tin giữ của mã `ma_tin` tạo lúc `tao` đã tới lượt gửi chưa. la_nghi(ngày): văn phòng nghỉ
	ngày đó; việc của văn phòng (NGHI_CUOI_TUAN) rơi vào ngày nghỉ thì lùi tới giờ gom ngày làm việc kế."""
	import datetime as _dt

	gio = GIO_GOM.get(ma_tin)
	if not gio:
		return False
	han = han_gom(tao, gio)
	if la_nghi and LOAI_CUA_MA.get(ma_tin) in NGHI_CUOI_TUAN:
		if la_nghi(bay_gio.date()):
			return False
		for _i in range(30):
			if not la_nghi(han.date()):
				break
			han += _dt.timedelta(days=1)
	return bay_gio >= han


def chia_theo_dong_gom(ds, gop):
	"""THUẦN: [((mã gom, tiêu đề riêng), [chỉ số])] từ các tin giữ ds=[{"ma_tin"}], giữ thứ tự
	xuất hiện. Tin mã lạ (không có mã gom) đứng riêng dưới khoá chính mã đó; mã có tiêu đề
	riêng (TIEU_DE_GOM) tách thành tin gộp riêng."""
	ra, vi_tri = [], {}
	for i, r in enumerate(ds):
		m = r.get("ma_tin")
		g = (gop.get(m) or (m or ""), TIEU_DE_GOM.get(m) or "")
		if g not in vi_tri:
			vi_tri[g] = len(ra)
			ra.append((g, []))
		ra[vi_tri[g]][1].append(i)
	return ra


def noi_nguyen_van(cac_tin, toi_da):
	"""THUẦN: nối nguyên văn các tin thành ít tin nhất, mỗi tin <= toi_da, không cắt giữa
	một tin. Trả [(nội dung, [chỉ số])]. Tin lẻ dài quá thì đi riêng (đã cắt lúc ghi)."""
	ra, cur, dai = [], [], 0
	for i, t in enumerate(cac_tin):
		t = str(t or "").strip()
		them = len(t) + (2 if cur else 0)
		if cur and dai + them > toi_da:
			ra.append(cur)
			cur, dai, them = [], 0, len(t)
		cur.append(i)
		dai += them
	if cur:
		ra.append(cur)
	return [("\n\n".join(str(cac_tin[i] or "").strip() for i in idx)[:toi_da], idx) for idx in ra]
