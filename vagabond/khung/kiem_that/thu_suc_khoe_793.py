"""#793 bench: Sức khoẻ hệ thống trên doctype thật, nguồn đọc trên bảng thật của Frappe, quyền với vai thật.

Tầng khung đã kiểm vòng đời sự cố trên bảng giả. Tầng này hỏi điều tầng khung không trả lời được:
doctype Vagabond Su Co He Thong có thật, ô Int/Datetime/Check lưu và đọc lại đúng, khoá get_lock và
"for update" chạy trên MariaDB thật, các câu đọc Scheduled Job Type/Log và Error Log có đúng cột,
người không ghi tay được sự cố, và vai thật bị từ chối ở nút Đã xem.

Dữ liệu giả, riêng của ca: phạm vi "ca793-..." (không sự cố thật nào mang), tự đóng chỉ xét các bản
ghi của ca (chi_ten), không gọi quet() vì hàm đó ghi giờ quét thật lên site, không gọi da_xem dưới
vai giám đốc vì hàm đó bỏ nhãn Mới của sự cố thật."""
from datetime import datetime, timedelta

import frappe

from vagabond import suc_khoe as S
from vagabond import suc_khoe_thuan as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la

LUC = datetime(2099, 3, 1, 10, 0, 0)
TEN_VIEC = "vagabond.ca793.viec_gia"


def _p(n):
	return LUC + timedelta(minutes=n)


def _gia(phut_cuoi):
	viec = [{"name": TEN_VIEC, "method": TEN_VIEC, "frequency": "Cron", "cron_format": "*/15 * * * *", "stopped": 0,
		"last_execution": _p(phut_cuoi), "creation": _p(-5000)}]
	return {"hen_gio": [T.quan_sat("hen_gio", T.ON)], "tac_vu": viec, "loi": [], "ai": {"bat": 0}, "sao_luu": [_p(-60)]}


def _luot(phut_cuoi, phut, cac_ten):
	kq = S.ap_luot(S.doc_nguon(_p(phut), _gia(phut_cuoi)), _p(phut), chi_ten=cac_ten)
	for t in kq["ten"]:
		if t and t not in cac_ten:
			cac_ten.append(t)
			nen._DA_TAO.append((S.DT, t))
	return kq


@ca("#793 sự cố trên doctype thật: mở, quét lại không nhân đôi, tự hết khi chạy lại, tái phát trên cùng bản ghi, lịch sử giữ")
def _vong_doi():
	dung("doctype có thật", bool(frappe.db.exists("DocType", S.DT)))
	truoc = _that()
	ten = []
	kq = _luot(-60, 0, ten)
	la("mở một, gắn Mới", (kq["mo"], kq["moi"], len(ten)), (1, 1, 1))
	r = frappe.db.get_value(S.DT, ten[0], ["nguon", "pham_vi", "trang_thai", "tt", "muc", "can_xem", "so", "lan_dau"], as_dict=True)
	la("ô lưu đúng kiểu", (r.nguon, r.pham_vi, r.trang_thai, r.tt, r.muc, r.can_xem, r.so, r.lan_dau),
		("tac_vu_nen", "ca793.viec_gia", T.MO, T.CU, T.VUA, 1, 1, _p(0)))
	kq = _luot(-60, 15, ten)
	la("quét lại: giữ, không thêm bản ghi", (kq["giu"], kq["mo"], len(ten)), (1, 0, 1))
	kq = _luot(28, 30, ten)
	la("chạy lại được: tự hết", (kq["het"], frappe.db.get_value(S.DT, ten[0], "trang_thai")), (1, T.HET))
	kq = _luot(43, 90, ten)
	r = frappe.db.get_value(S.DT, ten[0], ["trang_thai", "so_lan_tai_phat", "can_xem", "lich_su"], as_dict=True)
	la("tái phát trên cùng bản ghi", (kq["tai_phat"], len(ten), r.trang_thai, r.so_lan_tai_phat, r.can_xem), (1, 1, T.MO, 1, 1))
	la("lịch sử", [x["viec"] for x in frappe.parse_json(r.lich_su)], ["mo", "het", "tai_phat"])
	k = S.cho_man(_p(91))
	dung("màn đọc được sự cố của ca", any(d["pham_vi"] == "ca793.viec_gia" for d in k["su_co"]))
	dung("màn không xanh khi còn nguồn chưa nối", k["tong"] != "g")
	la("sự cố thật (ngoài ca) giữ nguyên", _that(), truoc)


def _that():
	return sorted(frappe.db.sql("select name, trang_thai, can_xem, modified from `tab%s` where pham_vi not like 'ca793%%'" % S.DT))


@ca("#793 nguồn thật chỉ đọc: Scheduled Job Type/Log, Error Log, thư mục sao lưu đọc không lỗi cột, khoá quét MariaDB")
def _nguon_that():
	bay_gio = frappe.utils.now_datetime()
	for ten, ham in (("tác vụ nền", S._nguon_tac_vu), ("lỗi lặp", S._nguon_loi_lap), ("sao lưu", S._nguon_sao_luu), ("hẹn giờ", S._nguon_hen_gio)):
		qs = ham(bay_gio)
		dung("%s trả quan sát" % ten, bool(qs) and all(q["tt"] in T.CHU_TT for q in qs))
		dung("%s đọc được bảng (không rơi về thiếu nguồn vì sai cột)" % ten,
			ten in ("sao lưu", "hẹn giờ") or all(q["tt"] != T.THIEU_NGUON for q in qs))
	dung("lấy được khoá quét", frappe.db.sql("select get_lock(%s, 0)", S.KHOA_QUET)[0][0] == 1)
	frappe.db.sql("select release_lock(%s)", S.KHOA_QUET)


@ca("#793 không ghi tay sự cố, kể cả quản trị; vai Sales bị từ chối nút Đã xem")
def _quyen():
	d = frappe.get_doc({"doctype": S.DT, "khoa": "ca793-ghi-tay", "nguon": "ca793", "trang_thai": T.MO})
	try:
		d.insert(ignore_permissions=True)
		nen._DA_TAO.append((S.DT, d.name))
		dung("phải bị chặn", False)
	except frappe.PermissionError:
		dung("ghi tay bị chặn", True)
	cu = frappe.session.user
	email = "kiem-793-sales@example.invalid"
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 793", "send_welcome_email": 0,
			"user_type": "System User", "roles": [{"role": "Sales User"}] if frappe.db.exists("Role", "Sales User") else []})
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	try:
		frappe.set_user(email)
		try:
			S.da_xem()
			dung("Sales bị từ chối Đã xem", False)
		except frappe.PermissionError:
			dung("Sales bị từ chối Đã xem", True)
	finally:
		frappe.set_user(cu)
