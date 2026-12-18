"""Đậu tích phước (v874, anh Việt duyệt 16/12/2026, PR 808).

Cuối ca, ai muốn có thể tặng đồng nghiệp một hạt đậu: một câu cảm ơn riêng, chỉ người nhận đọc.
Tặng kèm (trà sữa, cà phê, bữa trưa mai, bánh tráng trộn, một lần đỡ ca, món khác) là lời hứa:
người tặng tự mời khi gặp, app không trừ tiền, người nhận bấm "Đã được mời" khi đã được mời.
Không điểm, không bảng xếp hạng: không có hàm nào đếm hạt đậu của người khác."""
import datetime
import hashlib

import frappe

DT = "Vagabond Dau Tich Phuoc"
# Cùng mã với BDH_KEM trong bep/87-cham-cong.js (ca thu_ban_dong_hanh_874 chốt hai nơi khớp).
KEM = {"": "Chỉ lời cảm ơn", "tra_sua": "Tặng kèm trà sữa", "ca_phe": "Tặng kèm cà phê",
	"bua_trua": "Tặng kèm bữa trưa mai", "banh_trang_tron": "Tặng kèm bánh tráng trộn",
	"do_ca": "Tặng kèm một lần đỡ ca bận", "mon_khac": "Tặng kèm món khác"}
DAI_CAU = 200
DAI_MON = 40
TRAN_NGAY = 20      # một người tặng tối đa 20 hạt mỗi ngày, chặn bấm nhầm hàng loạt
TRAN_DONG = 200     # màn Hũ đậu hiện 200 hạt gần nhất của bộ lọc
THU = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật")


# ---------- phép thuần ----------

def kiem_gui(nguoi_gui, nguoi_nhan, cau, kem, mon, da_tang_hom_nay=0):
	"""THUẦN: kiểm một lần tặng. Trả (câu lỗi hoặc None, dữ liệu đã làm sạch)."""
	cau = " ".join(str(cau or "").split())
	kem = "" if kem is None else str(kem).strip()
	mon = " ".join(str(mon or "").split())
	if not nguoi_nhan:
		return "Chọn người nhận hạt đậu.", None
	if nguoi_nhan == nguoi_gui:
		return "Hạt đậu dành tặng đồng nghiệp, không tự tặng mình được.", None
	if not cau:
		return "Viết một câu cảm ơn ngắn.", None
	if len(cau) > DAI_CAU:
		return "Lời cảm ơn dài quá %d chữ cái, viết ngắn lại một chút." % DAI_CAU, None
	if kem not in KEM:
		return "Món tặng kèm này không có trong danh sách. Tải lại app rồi chọn lại.", None
	if kem == "mon_khac":
		if not mon:
			return "Ghi tên món bạn muốn tặng kèm.", None
		if len(mon) > DAI_MON:
			return "Tên món dài quá %d chữ cái." % DAI_MON, None
	else:
		mon = ""
	if da_tang_hom_nay >= TRAN_NGAY:
		return "Hôm nay bạn đã tặng %d hạt đậu rồi. Mai tặng tiếp nhé." % TRAN_NGAY, None
	return None, {"cau": cau, "kem": kem, "mon": mon}


def tu_ngay(khoang, hom_nay):
	"""THUẦN: ngày đầu của khoảng xem trên Hũ đậu. tuan: thứ Hai tuần này; thang: ngày 1; tat: None."""
	if khoang == "tuan":
		return hom_nay - datetime.timedelta(days=hom_nay.weekday())
	if khoang == "tat":
		return None
	return hom_nay.replace(day=1)


def chu_luc(luc, hom_nay):
	"""THUẦN: "Hôm nay 14:32", "Hôm qua 21:05", "Thứ Bảy 28/11"."""
	if not luc:
		return ""
	d = luc.date()
	if d == hom_nay:
		return "Hôm nay " + luc.strftime("%H:%M")
	if d == hom_nay - datetime.timedelta(days=1):
		return "Hôm qua " + luc.strftime("%H:%M")
	return "%s %s" % (THU[d.weekday()], d.strftime("%d/%m"))


def ten_bo_phan(department):
	"""THUẦN: "Phục vụ - TV" thành "Phục vụ" cho dòng phụ trong ô chọn người."""
	s = str(department or "")
	return s.rsplit(" - ", 1)[0] if " - " in s else s


# ---------- phần chạm hệ ----------

def _toi():
	from vagabond import cham_cong as cc
	hs = cc.toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên nên chưa dùng được Đậu tích phước. Báo Kế toán.")
	return hs


def _bay_gio():
	return frappe.utils.now_datetime().replace(microsecond=0)


def cho_man(hs, ca, bay_gio=None, chi_nv=None):
	"""Phần Đậu tích phước trong cham_cong.cua_toi: số hạt mới chưa xem, người cùng ca hôm nay
	(cùng ngày, cùng điểm trên lịch đã gửi), và mọi nhân viên đang làm cho ô Người khác.

	chi_nv: danh sách Employee giới hạn ô Người khác (ca bench truyền người giả của ca để không
	đọc nhân viên thật, Codex #840, loại 15). Màn thật không truyền."""
	from vagabond import cham_cong as cc
	moi = frappe.db.count(DT, {"nguoi_nhan": hs.nhan_vien, "da_doc": 0})
	cung = []
	if ca and getattr(ca, "ngay", None) and getattr(ca, "diem", None):
		thay = set()
		for r in frappe.get_all(cc.DT_LICH, filters={"ngay": ca.ngay, "diem": ca.diem, "nhan_vien": ["!=", hs.nhan_vien],
				"trang_thai": ["in", [cc.DA_GUI, cc.CHO_DUYET]]}, fields=["nhan_vien", "ho_ten"],
				order_by="gio_vao asc", limit_page_length=0):
			if r.nhan_vien and r.nhan_vien not in thay:
				thay.add(r.nhan_vien)
				cung.append({"ma": r.nhan_vien, "ten": r.ho_ten or r.nhan_vien})
	loc = {"status": "Active", "name": ["!=", hs.nhan_vien]}
	if chi_nv is not None:
		loc["name"] = ["in", [x for x in chi_nv if x != hs.nhan_vien] or [""]]
	tat = [{"ma": e.name, "ten": e.employee_name or e.name, "bo_phan": ten_bo_phan(e.department)}
		for e in frappe.get_all("Employee", filters=loc,
			fields=["name", "employee_name", "department"], order_by="employee_name asc", limit_page_length=0)]
	return {"moi": moi, "cung_ca": cung, "tat_ca": tat}


@frappe.whitelist(methods=["POST"])
def gui(nguoi_nhan=None, cau=None, kem=None, mon=None, khoa=None):
	"""Tặng một hạt đậu. Khoá theo người tặng: hai lần bấm cùng khoá chỉ ghi một hạt, đếm trần
	ngày đọc SAU khoá (sổ mẫu lỗi loại 1, 4)."""
	hs = _toi()
	k = "vgb_dau_" + hashlib.md5(hs.nhan_vien.encode()).hexdigest()[:16]
	if not frappe.db.sql("select get_lock(%s, 10)", (k,))[0][0]:
		frappe.throw("Đang ghi hạt đậu trước. Đợi vài giây rồi xem lại.")
	try:
		return _gui(hs, nguoi_nhan, cau, kem, mon, khoa)
	finally:
		frappe.db.sql("select release_lock(%s)", (k,))


def _gui(hs, nguoi_nhan, cau, kem, mon, khoa, bay_gio=None):
	bg = bay_gio or _bay_gio()
	khoa = str(khoa or "").strip()[:60]
	ma_khoa = ("%s:%s" % (hs.nhan_vien, khoa)) if khoa else None
	if ma_khoa:
		cu = frappe.db.get_value(DT, {"khoa": ma_khoa}, ["name", "ten_nhan"], as_dict=True)
		if cu:
			return {"ma": cu.name, "ten": cu.ten_nhan, "lap": 1}
	dem = frappe.db.count(DT, {"nguoi_gui": hs.nhan_vien, "luc": [">=", datetime.datetime.combine(bg.date(), datetime.time())]})
	loi, sach = kiem_gui(hs.nhan_vien, nguoi_nhan, cau, kem, mon, dem)
	if loi:
		frappe.throw(loi)
	nv = frappe.db.get_value("Employee", nguoi_nhan, ["name", "employee_name", "status"], as_dict=True)
	if not nv or nv.status != "Active":
		frappe.throw("Người nhận không còn trong danh sách nhân viên đang làm. Chọn lại người nhận.")
	d = frappe.get_doc({"doctype": DT, "nguoi_gui": hs.nhan_vien, "ten_gui": hs.ho_ten, "nguoi_nhan": nv.name,
		"ten_nhan": nv.employee_name or nv.name, "cau": sach["cau"], "kem": sach["kem"], "mon": sach["mon"],
		"luc": bg, "khoa": ma_khoa})
	d.flags.vgb_dau = True
	d.insert(ignore_permissions=True)
	return {"ma": d.name, "ten": d.ten_nhan}


@frappe.whitelist()
def hu_dau(xem="nhan", kem="", khoang="thang"):
	"""Hũ đậu của chính mình: hạt nhận được hoặc đã tặng, lọc tặng kèm và khoảng ngày.
	Chỉ đọc hạt có mình là người nhận hoặc người tặng. Mở hũ thì hạt nhận được đang hiện thành đã xem."""
	hs = _toi()
	bg = _bay_gio()
	nhan = xem != "gui"
	tu = tu_ngay(khoang, bg.date())
	loc_ngay = {"luc": [">=", datetime.datetime.combine(tu, datetime.time())]} if tu else {}
	cot = "nguoi_nhan" if nhan else "nguoi_gui"
	goc = dict(loc_ngay, **{cot: hs.nhan_vien})
	dem = {
		"nhan": frappe.db.count(DT, dict(loc_ngay, nguoi_nhan=hs.nhan_vien)),
		"gui": frappe.db.count(DT, dict(loc_ngay, nguoi_gui=hs.nhan_vien)),
		"cho_moi": frappe.db.count(DT, dict(goc, kem=["is", "set"], da_moi=0)),
		"da_moi": frappe.db.count(DT, dict(goc, kem=["is", "set"], da_moi=1)),
	}
	loc = dict(goc)
	if kem == "cho_moi":
		loc.update(kem=["is", "set"], da_moi=0)
	elif kem == "da_moi":
		loc.update(kem=["is", "set"], da_moi=1)
	ds = frappe.get_all(DT, filters=loc, fields=["name", "ten_gui", "ten_nhan", "cau", "kem", "mon", "da_moi", "da_doc", "luc"],
		order_by="luc desc, creation desc", limit_page_length=TRAN_DONG + 1)
	con_nua = len(ds) > TRAN_DONG
	ds = ds[:TRAN_DONG]
	if nhan:
		chua = [r.name for r in ds if not r.da_doc]
		if chua:
			frappe.db.sql("update `tab%s` set da_doc=1 where name in %%(m)s and nguoi_nhan=%%(nv)s" % DT,
				{"m": tuple(chua), "nv": hs.nhan_vien})
	hn = bg.date()
	return {"dem": dem, "con_nua": 1 if con_nua else 0, "dong": [{
		"ma": r.name, "ten": (r.ten_gui if nhan else r.ten_nhan) or "", "cau": r.cau, "kem": r.kem or "",
		"mon": r.mon or "", "da_moi": int(r.da_moi or 0), "luc": chu_luc(r.luc, hn)} for r in ds]}


@frappe.whitelist(methods=["POST"])
def da_moi(ma=None):
	"""Người nhận ghi đã được mời món tặng kèm. Bấm lại không đổi gì."""
	hs = _toi()
	r = frappe.db.sql("select name, nguoi_nhan, kem, da_moi from `tab%s` where name=%%s for update" % DT, (ma,), as_dict=True)
	if not r or r[0].nguoi_nhan != hs.nhan_vien:
		frappe.throw("Không thấy hạt đậu này trong hũ của bạn.")
	r = r[0]
	if not r.kem:
		frappe.throw("Hạt đậu này chỉ có lời cảm ơn, không có món tặng kèm.")
	if not int(r.da_moi or 0):
		frappe.db.set_value(DT, r.name, {"da_moi": 1, "luc_moi": _bay_gio()}, update_modified=False)
	return {"ma": r.name, "da_moi": 1}
