"""v699 Onboard nhân viên mới (nhân sự đợt 1a, #632): ca tích hợp THẬT trên ERPNext.

Tầng khung chốt máy trạng thái và quyền bằng phép thuần. Tầng này hỏi điều bản
giả không trả lời được: phiếu thật có lưu được qua validation của Frappe (ô duy
nhất, Link Department, bảng nhật ký), khoá dòng có giữ được bấm hai lần, Cài đặt
nhân sự ghi tabSingles có đọc lại đúng (trống là mặc định, 0 là 0), đường ghi Desk
có bị chặn, và Phòng Nhân sự duyệt có chuyển ứng viên sang Đã nhận việc.

Dữ liệu giả, mã thử ngẫu nhiên, điểm lưu của nen.py. Không gửi email ra ngoài: cờ
vagabond_kiem_that bật suốt lúc chạy nên onboard.gui bỏ qua frappe.sendmail. Ca chỉ
đọc, sửa phiếu và ứng viên do chính ca tạo; phép kiểm cuối chứng minh phiếu onboard
và ứng viên có sẵn trên site giữ nguyên.
"""

import json
import unittest.mock as um
import uuid

import frappe

from vagabond import onboard as ob
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la


def _bo_phan():
	"""Bộ phận RIÊNG của ca, không ai thuộc (Codex #864): từ v900 mời nhân viên đọc người cùng bộ
	phận để xếp gói, nên ca không được dùng bộ phận có sẵn trên site. Tên không khớp chữ nào của
	nguoi_dung.TU_KHOA_GOI, để mời trong ca không tự xếp gói (ca gói theo bộ phận dựng bộ phận riêng)."""
	goc = frappe.db.get_value("Department", {"is_group": 1}, "name") or "All Departments"
	d = frappe.get_doc({"doctype": "Department", "department_name": "KT699 Văn phòng " + uuid.uuid4().hex[:6],
		"parent_department": goc, "company": nen.cong_ty()})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Department", d.name))
	return d.name


def _ung_vien(bp):
	tag = uuid.uuid4().hex[:6]
	vt = frappe.get_doc({"doctype": ob.VT, "tieu_de": "KT699 Giao hàng " + tag, "bo_phan": bp, "hinh_thuc": "Toàn thời gian",
		"noi_lam": "Bếp thử", "dang_tuyen": 0})
	vt.insert(ignore_permissions=True)
	nen._DA_TAO.append((ob.VT, vt.name))
	uv = frappe.get_doc({"doctype": ob.UV, "ho_ten": "Nguyễn Văn Thử " + tag, "sdt": "0900000" + tag[:3].translate(str.maketrans("abcdef", "123456")),
		"email": "thu%s@example.com" % tag, "vi_tri": vt.name, "trang_thai": "Đề nghị nhận việc", "nguon": "Đến trực tiếp",
		"dong_y": 1})
	uv.insert(ignore_permissions=True)
	nen._DA_TAO.append((ob.UV, uv.name))
	return uv.name


def _du(bp, **k):
	d = {"ho_ten": "Nguyễn Văn Thử", "sdt": "0900000111", "email": "thu@example.com", "bo_phan": bp,
		"truong_bo_phan": "Người phụ trách thử", "ngay_bat_dau": "2026-12-01", "luong_chinh_thuc": 7000000,
		"ten_phu_cap": "Xe máy cá nhân", "phu_cap": 500000,
		# v728: nơi làm lấy đúng nơi làm của vị trí tuyển giả do _ung_vien tạo.
		"noi_lam": "Bếp thử", "hinh_thuc": "Toàn thời gian", "phan_loai": "Chính thức",
		# v824: thời hạn hợp đồng bắt buộc khi đề xuất.
		"thoi_han_hd": "12 tháng",
		# v888: chức danh bắt buộc khi đề xuất; lương tháng thêm giờ chuẩn và ngày nghỉ.
		"chuc_danh": "Nhân viên thử", "gio_chuan_tuan": 48, "ngay_nghi": "Nghỉ chủ nhật"}
	d.update(k)
	return json.dumps(d)


def _doi_chung(bp):
	"""Phiếu đối chứng GIẢ của ca (Codex #633: không chụp bản ghi thật). Ca khác không
	được đụng tới nó; cuối ca so lại để chứng minh đường ghi chỉ chạm đúng phiếu được gọi."""
	uv = _ung_vien(bp)
	r = ob.luu(uv, _du(bp), 0, 1)
	return uv, frappe.db.get_value(ob.DT, r["ma"], ["name", "trang_thai", "modified", "luong_chinh_thuc", "ban_luu"], as_dict=True), \
		frappe.db.get_value(ob.UV, uv, ["trang_thai", "modified"], as_dict=True)


@ca("v699 onboard trên ERPNext thật: đề xuất, duyệt, bấm duyệt hai lần, gửi hai lần, ghi nhận thay, ứng viên sang Đã nhận việc")
def _chuoi():
	bp = _bo_phan()
	# Giống site vừa migrate (trong điểm lưu): Frappe ghi sẵn 0 cho ô số của Single.
	frappe.db.sql("delete from `tabSingles` where doctype=%s", ob.DT_CD)
	for k in ob.SO_CAI_DAT:
		frappe.db.sql("insert into `tabSingles` (doctype, field, value) values (%s, %s, '0')", (ob.DT_CD, k))
	cd0 = ob._cai_dat()
	la("site vừa migrate: 0 tự ghi không phải lựa chọn, dùng mặc định", [cd0[k] for k in ob.SO_CAI_DAT], [85.0, 2, 1])
	dc_uv, dc_ob, dc_uv_tt = _doi_chung(bp)
	uv = _ung_vien(bp)
	# Cài đặt trong điểm lưu: email giả, tắt đồng gửi, thử việc 0 tháng để chốt 0 khác trống.
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com", "dong_gui_ke_toan": 0,
		"thang_thu_viec": 0, "ty_le_thu_viec": None}))
	cd = ob._cai_dat()
	la("0 tháng đọc lại là 0", cd["thang_thu_viec"], 0)
	la("tỷ lệ trống đọc lại là mặc định", cd["ty_le_thu_viec"], ob.MAC_DINH["ty_le_thu_viec"])
	la("tắt đồng gửi đọc lại là 0", cd["dong_gui_ke_toan"], 0)
	moi = ob.xem(ung_vien=uv)
	la("phiếu mới điền sẵn bộ phận từ vị trí", moi["phieu"]["bo_phan"], bp)
	la("phiếu mới lấy 0 tháng của Cài đặt", moi["phieu"]["thang_thu_viec"], 0)
	r = ob.luu(uv, _du(bp, thang_thu_viec=2), 0, 1)
	la("đề xuất xong Chờ duyệt", r["trang_thai"], ob.CHO_DUYET)
	ma = r["ma"]
	la("hết thử việc lưu đúng", str(frappe.db.get_value(ob.DT, ma, "het_thu_viec")), "2027-01-31")
	la("lưu tên bộ phận để in email", frappe.db.get_value(ob.DT, ma, "ten_bo_phan"), ob._ten_bp(bp))
	r2 = ob.luu(uv, _du(bp, thang_thu_viec=2), None, 1)
	la("đề xuất lần hai không tạo phiếu thứ hai", frappe.db.count(ob.DT, {"ung_vien": uv}), 1)
	r = ob.duyet(ma, r2["ban_luu"])
	la("duyệt", r["trang_thai"], ob.DA_DUYET)
	r_lai = ob.duyet(ma, r["ban_luu"])
	la("bấm duyệt lần hai: báo đã xử lý, không lỗi", r_lai.get("da_xu_ly"), 1)
	cu = ob.duyet(ma, 0)
	la("bản lưu cũ: báo xung đột, không ghi", cu.get("xung_dot"), 1)
	r = ob.gui(ma, r["ban_luu"])
	la("gửi", r["trang_thai"], ob.DA_GUI)
	r_lai = ob.gui(ma, r["ban_luu"])
	la("bấm gửi lần hai: báo đã xử lý", r_lai.get("da_xu_ly"), 1)
	la("chỉ một lượt gửi", frappe.db.get_value(ob.DT, ma, "gui_lan"), 1)
	la("ghi địa chỉ đã gửi", frappe.db.get_value(ob.DT, ma, "email_gui"), "nhansu-thu@example.com")
	try:
		ob.luu(uv, _du(bp, luong_chinh_thuc=8000000), r["ban_luu"], 1)
		dung("đang chờ Phòng Nhân sự thì không sửa được", False)
	except frappe.ValidationError:
		pass
	r = ob.pns_duyet(ma, r["ban_luu"])
	la("ghi nhận thay: Phòng Nhân sự đã duyệt", r["trang_thai"], ob.PNS_DUYET)
	la("đánh dấu ghi nhận thay", frappe.db.get_value(ob.DT, ma, "pns_ghi_nhan_thay"), 1)
	la("ứng viên sang Đã nhận việc", frappe.db.get_value(ob.UV, uv, "trang_thai"), "Đã nhận việc")
	# Sửa lương sau khi Phòng Nhân sự duyệt: phải đề xuất lại, gửi là bản cập nhật ghi rõ mục đổi.
	try:
		ob.luu(uv, _du(bp, luong_chinh_thuc=8000000, thang_thu_viec=2), r["ban_luu"], 0)
		dung("lưu nháp đổi lương sau duyệt phải bị chặn", False)
	except frappe.ValidationError:
		pass
	r = ob.luu(uv, _du(bp, luong_chinh_thuc=8000000, thang_thu_viec=2), r["ban_luu"], 1)
	la("đề xuất lại về Chờ duyệt", r["trang_thai"], ob.CHO_DUYET)
	r = ob.duyet(ma, r["ban_luu"])
	la("xem trước là bản cập nhật", r["xem_truoc"]["tieu_de"].startswith("[Cập nhật lần 1]"), True)
	dung("bản cập nhật nói đổi lương", "đổi lương chính thức" in r["xem_truoc"]["than"])
	r = ob.gui(ma, r["ban_luu"])
	la("gửi lần hai", frappe.db.get_value(ob.DT, ma, "gui_lan"), 2)
	viec = [x["viec"] for x in r["nhat_ky"]]
	# v701: Phòng Nhân sự duyệt (ghi nhận thay) là mốc tạo hồ sơ nhân sự người mới.
	la("nhật ký đủ bước", viec, ["Đề xuất onboard", "Đề xuất lại", "Duyệt đề xuất", "Gửi Phòng Nhân sự",
		"Ghi nhận Phòng Nhân sự đã duyệt", "Tạo hồ sơ nhân sự, mời người mới hoàn thiện", "Đề xuất lại", "Duyệt đề xuất",
		"Gửi bản cập nhật"])
	# Đường ghi Desk không qua app bị chặn.
	d = frappe.get_doc(ob.DT, ma)
	d.luong_chinh_thuc = 1
	try:
		d.save(ignore_permissions=True)
		dung("Desk sửa thẳng phiếu phải bị chặn", False)
	except frappe.ValidationError:
		pass
	la("lương giữ nguyên", float(frappe.db.get_value(ob.DT, ma, "luong_chinh_thuc")), 8000000.0)
	la("phiếu đối chứng giữ nguyên", frappe.db.get_value(ob.DT, dc_ob.name, ["name", "trang_thai", "modified", "luong_chinh_thuc", "ban_luu"], as_dict=True), dc_ob)
	la("ứng viên đối chứng giữ nguyên", frappe.db.get_value(ob.UV, dc_uv, ["trang_thai", "modified"], as_dict=True), dc_uv_tt)


def _buoc_nhat_ky(ma):
	"""Bước của phiếu và số dòng nhật ký (bảng con, không phải cột)."""
	return (frappe.db.get_value(ob.DT, ma, "trang_thai"),
		frappe.db.count("Vagabond Onboard Nhat Ky", {"parent": ma, "parenttype": ob.DT}))


@ca("v699 onboard quyền trên ERPNext thật: người không quyền không xem; có tài khoản Phòng Nhân sự thì Kế toán không bấm thay; bộ phận lạ bị chặn")
def _quyen():
	bp = _bo_phan()
	uv = _ung_vien(bp)
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com"}))
	with um.patch.object(ob, "_vai", lambda: {"Stock User"}), um.patch.object(ob, "_co_tuyen_dung", lambda: False):
		try:
			ob.xem(ung_vien=uv)
			dung("kho không xem được phiếu có lương", False)
		except frappe.PermissionError:
			pass
	r0 = ob.luu(uv, _du(bp), 0, 0)
	with um.patch.object(ob, "_vai", lambda: {"Stock User"}), um.patch.object(ob, "_co_tuyen_dung", lambda: False):
		for ten, goi in (("luu lệch bản lưu", lambda: ob.luu(uv, _du(bp), 99, 0)), ("duyet lệch bản lưu", lambda: ob.duyet(r0["ma"], 99))):
			try:
				goi()
				dung("người không quyền gọi %s không nhận được màn có lương" % ten, False)
			except frappe.PermissionError:
				pass
	frappe.db.delete(ob.DT, {"name": r0["ma"]})
	try:
		ob.luu(uv, _du("Không có bộ phận này"), 0, 1)
		dung("bộ phận lạ phải bị chặn", False)
	except frappe.ValidationError:
		pass
	la("bộ phận lạ không tạo phiếu", frappe.db.count(ob.DT, {"ung_vien": uv}), 0)
	r = ob.luu(uv, _du(bp), 0, 1)
	r = ob.duyet(r["ma"], r["ban_luu"])
	r = ob.gui(r["ma"], r["ban_luu"])
	tk = "pns-thu-%s@example.com" % uuid.uuid4().hex[:6]
	u = frappe.get_doc({"doctype": "User", "email": tk, "first_name": "Phòng Nhân sự thử", "send_welcome_email": 0,
		"roles": [{"role": ob.VAI_PNS}]})
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", u.name))
	# v787 (kế hoạch #731 phần 5): giữ tài khoản Phòng Nhân sự nhưng công tắc duyệt trên app TẮT
	# (mặc định): việc chờ về Kế toán, Phòng Nhân sự chỉ xem; phiếu giữ nguyên bước và nhật ký.
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com", "tai_khoan_phong_nhan_su": tk, "pns_thao_tac": 0}))
	la("tài khoản vẫn lưu, công tắc tắt", (ob._cai_dat()["tai_khoan_phong_nhan_su"], ob.pns_lam_tren_app()), (tk, False))
	nk_truoc = _buoc_nhat_ky(r["ma"])
	with um.patch.object(ob, "_vai", lambda: {ob.VAI_PNS}), um.patch.object(ob, "_co_tuyen_dung", lambda: False):
		dung("tắt: Phòng Nhân sự không có việc chờ", not any(v["ma"] == r["ma"] for v in ob.viec({ob.VAI_PNS}, chi_ma=[r["ma"]])))
		try:
			ob.pns_duyet(r["ma"], r["ban_luu"])
			dung("tắt: Phòng Nhân sự không bấm được", False)
		except frappe.ValidationError:
			pass
	with um.patch.object(ob, "_vai", lambda: {"Accounts Manager"}), um.patch.object(ob, "_co_tuyen_dung", lambda: False):
		dung("tắt: Kế toán thấy việc ghi nhận", any(v["ma"] == r["ma"] and v["tt"] == "cho_pns" for v in ob.viec({"Accounts Manager"}, chi_ma=[r["ma"]])))
	la("đổi cài đặt không đổi bước, nhật ký của phiếu", _buoc_nhat_ky(r["ma"]), nk_truoc)
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com", "tai_khoan_phong_nhan_su": tk, "pns_thao_tac": 1}))
	with um.patch.object(ob, "_vai", lambda: {"Accounts Manager"}), um.patch.object(ob, "_co_tuyen_dung", lambda: False):
		try:
			ob.pns_duyet(r["ma"], r["ban_luu"])
			dung("có tài khoản Phòng Nhân sự thì Kế toán không bấm thay", False)
		except frappe.ValidationError:
			pass
	with um.patch.object(ob, "_vai", lambda: {ob.VAI_PNS}), um.patch.object(ob, "_co_tuyen_dung", lambda: False):
		viec = ob.viec({ob.VAI_PNS}, chi_ma=[r["ma"]])
		dung("Phòng Nhân sự thấy việc chờ duyệt", any(v["ma"] == r["ma"] and v["tt"] == "cho_pns" for v in viec))
		r2 = ob.pns_tra_lai(r["ma"], "Thiếu số tài khoản", r["ban_luu"])
	la("Phòng Nhân sự trả lại về quản lý", r2["trang_thai"], ob.TRA_LAI)
	la("ghi ai trả lại", frappe.db.get_value(ob.DT, r["ma"], "tra_lai_boi"), "Phòng Nhân sự")
	try:
		ob.cai_dat_luu(json.dumps({"tai_khoan_phong_nhan_su": "Guest"}))
		dung("tài khoản không mang vai Phòng Nhân sự phải bị chặn", False)
	except frappe.ValidationError:
		pass
	ob.cai_dat_luu(json.dumps({"tai_khoan_phong_nhan_su": None, "pns_thao_tac": 0}))


@ca("v728 onboard trên ERPNext thật: theo giờ lưu lương giờ và bỏ trống lương tháng; nơi làm ngoài danh sách bị chặn ở cửa lưu; Thực tập ở ô hình thức cũ thành phân loại")
def _v728():
	bp = _bo_phan()
	uv = _ung_vien(bp)
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com"}))
	try:
		ob.luu(uv, _du(bp, noi_lam="Nơi không có thật KT728"), 0, 0)
		dung("nơi làm lạ phải bị chặn", False)
	except frappe.ValidationError:
		pass
	la("nơi làm lạ không tạo phiếu", frappe.db.count(ob.DT, {"ung_vien": uv}), 0)
	r = ob.luu(uv, _du(bp, cach_tinh_luong="Theo giờ", luong_gio=30000, hinh_thuc="Thực tập", phan_loai=""), 0, 0)
	g = frappe.db.get_value(ob.DT, r["ma"], ["cach_tinh_luong", "luong_gio", "luong_chinh_thuc", "hinh_thuc", "phan_loai", "noi_lam"], as_dict=True)
	la("lưu đúng cách tính, lương giờ, lương tháng trống, phân loại", (g.cach_tinh_luong, float(g.luong_gio), float(g.luong_chinh_thuc or 0), g.hinh_thuc, g.phan_loai, g.noi_lam),
		("Theo giờ", 30000.0, 0.0, "", "Thực tập", "Bếp thử"))
	dung("email xem trước ghi lương giờ", "30.000 đ/giờ" in r["xem_truoc"]["than"])
	la("chip nơi làm có nơi của vị trí", "Bếp thử" in r["lua_chon"]["noi_lam"], True)


@ca("v824 onboard trên ERPNext thật: thiếu thời hạn hợp đồng không đề xuất được; không thử việc lưu 100% dù gửi 85; thời hạn lưu và vào email; đổi thời hạn phải duyệt lại")
def _v824():
	# Codex #790: không ghi Cài đặt nhân sự thật (tabSingles). Ca cấp khối cài đặt giả cho mọi chỗ
	# onboard đọc cài đặt, rồi chứng minh tabSingles của Cài đặt nhân sự giữ nguyên.
	that_truoc = frappe.db.sql("select field, value from `tabSingles` where doctype=%s order by field", ob.DT_CD)
	gia = ob.doc_cai_dat([("email_phong_nhan_su", "nhansu-thu@example.com")])
	bp = _bo_phan()
	uv = _ung_vien(bp)
	with um.patch.object(ob, "_cai_dat_tho", lambda: dict(gia)):
		_v824_than(bp, uv)
	la("Cài đặt nhân sự thật giữ nguyên", frappe.db.sql("select field, value from `tabSingles` where doctype=%s order by field", ob.DT_CD), that_truoc)


def _v824_than(bp, uv):
	try:
		ob.luu(uv, _du(bp, thoi_han_hd=""), 0, 1)
		dung("thiếu thời hạn hợp đồng phải bị chặn", False)
	except frappe.ValidationError:
		pass
	la("bị chặn thì không tạo phiếu", frappe.db.count(ob.DT, {"ung_vien": uv}), 0)
	r = ob.luu(uv, _du(bp, ngay_bat_dau="2026-12-16", thang_thu_viec=0, ty_le_thu_viec=85, thoi_han_hd="6 tháng"), 0, 1)
	g = frappe.db.get_value(ob.DT, r["ma"], ["thang_thu_viec", "ty_le_thu_viec", "thoi_han_hd", "het_thu_viec"], as_dict=True)
	la("đọc lại từ ERPNext", (g.thang_thu_viec, float(g.ty_le_thu_viec), g.thoi_han_hd, g.het_thu_viec), (0, 100.0, "6 tháng", None))
	r = ob.duyet(r["ma"], r["ban_luu"])
	than = r["xem_truoc"]["than"]
	dung("email: không thử việc 100%", "10. Thử việc: không thử việc, hưởng 100% lương chính thức từ ngày bắt đầu" in than)
	dung("email: thời hạn có ngày", "11. Thời hạn hợp đồng: 6 tháng, hợp đồng lao động từ 16/12/2026 tới 15/06/2027" in than)
	dung("email không còn 85%", "85%" not in than)
	try:
		ob.luu(uv, _du(bp, ngay_bat_dau="2026-12-16", thang_thu_viec=0, thoi_han_hd="12 tháng"), r["ban_luu"], 0)
		dung("đổi thời hạn sau duyệt mà chỉ lưu nháp phải bị chặn", False)
	except frappe.ValidationError:
		pass
	r = ob.luu(uv, _du(bp, ngay_bat_dau="2026-12-16", thang_thu_viec=0, thoi_han_hd="12 tháng"), r["ban_luu"], 1)
	la("đổi thời hạn: về Chờ duyệt", r["trang_thai"], ob.CHO_DUYET)


def _bo_phan_rieng():
	"""v888: bộ phận riêng của ca, để "phiếu gần nhất của bộ phận" chỉ là phiếu của ca."""
	goc = frappe.db.get_value("Department", {"is_group": 1}, "name") or "All Departments"
	d = frappe.get_doc({"doctype": "Department", "department_name": "KT888 Văn phòng " + uuid.uuid4().hex[:6],
		"parent_department": goc, "company": nen.cong_ty()})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Department", d.name))
	return d.name


@ca("v888 onboard trên ERPNext thật: chức danh bắt buộc; giờ chuẩn và ngày nghỉ lưu đúng kiểu, phiếu mới cùng bộ phận điền sẵn; email có giờ làm và bảo hiểm xã hội; thực tập ghi thoả thuận thực tập")
def _v888():
	that_truoc = frappe.db.sql("select field, value from `tabSingles` where doctype=%s order by field", ob.DT_CD)
	gia = ob.doc_cai_dat([("email_phong_nhan_su", "nhansu-thu@example.com")])
	bp = _bo_phan_rieng()
	uv, uv2, uv3, uv4 = _ung_vien(bp), _ung_vien(bp), _ung_vien(bp), _ung_vien(bp)
	with um.patch.object(ob, "_cai_dat_tho", lambda: dict(gia)):
		try:
			ob.luu(uv, _du(bp, chuc_danh=""), 0, 1)
			dung("thiếu chức danh phải bị chặn", False)
		except frappe.ValidationError:
			pass
		la("bị chặn thì không tạo phiếu", frappe.db.count(ob.DT, {"ung_vien": uv}), 0)
		r = ob.luu(uv, _du(bp, ngay_bat_dau="2026-12-16", thang_thu_viec=0, gio_chuan_tuan=44, ngay_nghi="Nghỉ thứ 7 và CN"), 0, 1)
		g = frappe.db.get_value(ob.DT, r["ma"], ["chuc_danh", "gio_chuan_tuan", "ngay_nghi"], as_dict=True)
		la("đọc lại từ ERPNext", (g.chuc_danh, float(g.gio_chuan_tuan), g.ngay_nghi), ("Nhân viên thử", 44.0, "Nghỉ thứ 7 và CN"))
		# Codex #852: phiếu chưa duyệt không làm mẫu giờ cho phiếu sau.
		moi = ob.xem(ung_vien=uv2)
		la("phiếu chờ duyệt chưa làm mẫu", (moi["phieu"]["gio_chuan_tuan"], moi["phieu"]["ngay_nghi"], moi["lich_bo_phan"].get(bp)), (None, "", None))
		r = ob.duyet(r["ma"], r["ban_luu"])
		moi = ob.xem(ung_vien=uv2)
		la("phiếu mới cùng bộ phận điền sẵn giờ và ngày nghỉ", (moi["phieu"]["gio_chuan_tuan"], moi["phieu"]["ngay_nghi"]), (44.0, "Nghỉ thứ 7 và CN"))
		la("màn nhận giờ của bộ phận", moi["lich_bo_phan"].get(bp), {"gio_chuan_tuan": 44.0, "ngay_nghi": "Nghỉ thứ 7 và CN"})
		than = r["xem_truoc"]["than"]
		dung("email: chức danh cùng dòng bộ phận", ", chức danh: Nhân viên thử, trưởng bộ phận" in than)
		dung("email: giờ làm", "12. Thời giờ làm việc: 44 giờ một tuần, nghỉ thứ 7 và chủ nhật" in than)
		dung("email: BHXH tháng đầu hợp đồng", "13. Bảo hiểm xã hội: đóng từ tháng 12/2026, tháng đầu của hợp đồng lao động" in than)
		# Codex #852 vòng 2: lương giờ không ghi giờ chuẩn; ERPNext lưu ô Float trống thành 0. Mở lại
		# phiếu rồi gửi đúng số màn trả về thì không bị chặn.
		r4 = ob.luu(uv4, _du(bp, cach_tinh_luong="Theo giờ", luong_gio=30000, luong_chinh_thuc=None, gio_chuan_tuan=None, ngay_nghi=""), 0, 0)
		la("ERPNext lưu Float trống thành 0", float(frappe.db.get_value(ob.DT, r4["ma"], "gio_chuan_tuan") or 0), 0.0)
		mo = ob.xem(ma=r4["ma"])
		la("màn trả giờ trống, không phải 0", mo["phieu"]["gio_chuan_tuan"], None)
		r4 = ob.luu(uv4, json.dumps(dict(mo["phieu"], luong_gio=30000)), mo["ban_luu"], 1)
		la("đề xuất lại bằng số màn trả về được", r4["trang_thai"], ob.CHO_DUYET)
		r3 = ob.luu(uv3, _du(bp, phan_loai="Thực tập", ngay_bat_dau="2026-12-16", thang_thu_viec=0, thoi_han_hd="3 tháng"), 0, 1)
		r3 = ob.duyet(r3["ma"], r3["ban_luu"])
		than3 = r3["xem_truoc"]["than"]
		dung("thực tập: thời hạn thực tập", "11. Thời hạn thực tập: 3 tháng, thoả thuận thực tập từ 16/12/2026 tới 15/03/2027" in than3)
		dung("thực tập: không đóng BHXH", "13. Bảo hiểm xã hội: không đóng, thực tập sinh ký thoả thuận thực tập" in than3)
	la("Cài đặt nhân sự thật giữ nguyên", frappe.db.sql("select field, value from `tabSingles` where doctype=%s order by field", ob.DT_CD), that_truoc)


@ca("v699 xoá theo hạn lưu trên ERPNext thật: phiếu chưa được Phòng Nhân sự duyệt xoá lương và thông tin cá nhân")
def _xoa():
	bp = _bo_phan()
	uv = _ung_vien(bp)
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com"}))
	r = ob.luu(uv, _du(bp), 0, 1)
	ob.luu(uv, _du(bp, sdt="0900000222", luong_chinh_thuc=7200000), r["ban_luu"], 1)
	la("sửa phiếu có sinh lịch sử Version", frappe.db.count("Version", {"ref_doctype": ob.DT, "docname": r["ma"]}) > 0, True)
	q = frappe.get_doc({"doctype": "Email Queue", "status": "Sent", "reference_doctype": ob.DT, "reference_name": r["ma"],
		"message": "Lương chính thức 7.200.000", "sender": "thu@example.com",
		"recipients": [{"recipient": "nhansu-thu@example.com", "status": "Sent"}]})
	q.insert(ignore_permissions=True)
	ob.xoa_theo_ung_vien(uv)
	la("xoá lịch sử Version của phiếu", frappe.db.count("Version", {"ref_doctype": ob.DT, "docname": r["ma"]}), 0)
	la("xoá thư onboard trong hàng đợi", frappe.db.count("Email Queue", {"reference_doctype": ob.DT, "reference_name": r["ma"]}), 0)
	la("xoá người nhận của thư", frappe.db.count("Email Queue Recipient", {"parent": q.name}), 0)
	d = frappe.db.get_value(ob.DT, r["ma"], ["ho_ten", "sdt", "email", "luong_chinh_thuc", "phu_cap", "da_an_danh"], as_dict=True)
	la("đã xoá", (d.sdt, d.email, float(d.luong_chinh_thuc or 0), float(d.phu_cap or 0), d.da_an_danh), ("", "", 0.0, 0.0, 1))
	try:
		ob.duyet(r["ma"], None)
		dung("phiếu đã xoá thông tin không duyệt được", False)
	except frappe.ValidationError:
		pass


# #793 P0 (loại 15): mọi ca của tệp này đọc, ghi Cài đặt nhân sự RIÊNG của ca, không chạm dòng thật.
nen.cai_dat_rieng_cho_tep(__name__, ob.DT_CD)
