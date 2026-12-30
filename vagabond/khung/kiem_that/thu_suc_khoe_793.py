"""#793 bench: Sức khoẻ hệ thống trên doctype thật, nguồn đọc trên bảng thật của Frappe, quyền với vai thật.

Tầng khung đã kiểm vòng đời sự cố trên bảng giả. Tầng này hỏi điều tầng khung không trả lời được:
doctype Vagabond Su Co He Thong có thật, ô Int/Datetime/Check lưu và đọc lại đúng, khoá get_lock và
"for update" chạy trên MariaDB thật, các câu đọc Scheduled Job Type/Log và Error Log có đúng cột,
người không ghi tay được sự cố, và vai thật bị từ chối ở nút Đã xem.

Dữ liệu giả, riêng của ca: phạm vi "ca793-..." (không sự cố thật nào mang), tự đóng và màn chỉ xét
các bản ghi của ca (chi_ten); nguồn chỉ đọc tác vụ, nhật ký, Error Log của ca (chi_ten, tien_to,
thu_muc) (Codex #798), không gọi quet() vì hàm đó ghi giờ quét thật lên site, không gọi da_xem dưới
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
	k = S.cho_man(_p(91), chi_ten=ten)
	dung("màn đọc được sự cố của ca", any(d["pham_vi"] == "ca793.viec_gia" for d in k["su_co"]))
	dung("màn không xanh khi còn nguồn chưa nối", k["tong"] != "g")
	la("sự cố thật (ngoài ca) giữ nguyên", _that(), truoc)


def _that():
	return sorted(frappe.db.sql("select name, trang_thai, can_xem, modified from `tab%s` where pham_vi not like 'ca793%%'" % S.DT))


def _chen(dt, **o):
	"""Chèn một dòng giả của ca thẳng vào bảng (không chạy validate của Frappe, không hàng đợi). Dòng
	chỉ sống trong điểm lưu của ca: lùi điểm lưu là mất, bộ hẹn giờ thật không bao giờ thấy."""
	bay_gio = frappe.utils.now_datetime()
	d = frappe.get_doc(dict(o, doctype=dt))
	d.name = o.get("name") or "ca793-" + frappe.generate_hash(length=10)
	d.creation = o.get("creation") or bay_gio
	d.modified = bay_gio
	d.owner = d.modified_by = "Administrator"
	d.db_insert()
	nen._DA_TAO.append((dt, d.name))
	return d.name


@ca("#793 nguồn đọc trên bảng thật của MariaDB nhưng CHỈ dòng của ca: Scheduled Job Type/Log, Error Log (chỉ đọc), thư mục sao lưu giả; khoá quét")
def _nguon_cua_ca():
	"""Codex #798: ca không đọc tác vụ, nhật ký tác vụ, Error Log thật. Câu đọc thật chạy với bộ lọc của
	ca (chi_ten, tien_to, thu_muc) để vẫn kiểm đúng cột trên MariaDB."""
	import os
	import tempfile
	bay_gio = frappe.utils.now_datetime()
	ten = _chen("Scheduled Job Type", name="ca793_nguon.viec_gia", method="vagabond.ca793_nguon.viec_gia",
		frequency="Cron", cron_format="*/15 * * * *", stopped=1, last_execution=bay_gio - timedelta(minutes=5))
	_chen("Scheduled Job Log", scheduled_job_type=ten, status="Complete", creation=bay_gio - timedelta(minutes=20))
	_chen("Scheduled Job Log", scheduled_job_type=ten, status="Failed", creation=bay_gio - timedelta(minutes=5))

	la("bảng tác vụ: chỉ đúng tác vụ của ca", [v["name"] for v in S._doc_viec([ten])], [ten])
	la("danh sách rỗng: không đọc tác vụ thật nào", S._doc_viec([]), [])
	nk = S._doc_nhat_ky(bay_gio, [ten])
	la("nhật ký: chỉ tác vụ của ca, đủ hai trạng thái", (list(nk), sorted(nk.get(ten, {}))), ([ten], ["Complete", "Failed"]))
	la("danh sách rỗng: không đọc nhật ký thật nào", S._doc_nhat_ky(bay_gio, []), {})
	viec = [dict(v, stopped=0) for v in S._doc_viec([ten])]
	qs = S._nguon_tac_vu(bay_gio, viec, nk)
	la("hỏng sau lần xong: Đang lỗi đúng phạm vi", [(q["pham_vi"], q["tt"]) for q in qs if q["tt"] != T.ON], [("ca793_nguon.viec_gia", T.LOI)])
	la("đọc qua đường thật: tác vụ đang dừng không mở sự cố, nguồn đọc được", [q["tt"] for q in S._nguon_tac_vu(bay_gio, chi_ten=[ten])], [T.ON])

	# Error Log KHÔNG lùi theo điểm lưu (bench 60a87e4: 5 dòng giả còn sót sau ca), nên ca không chèn
	# vào Error Log. Câu đọc thật chạy với tiền tố riêng của ca (không dòng nào khớp, không đọc dòng
	# thật); phép gom lỗi lặp kiểm trên dòng giả truyền thẳng.
	la("Error Log: câu đọc thật đúng cột, chỉ dòng mang tiền tố của ca", list(S._doc_loi(bay_gio, "ca793_nguon_" + frappe.generate_hash(length=8))), [])
	la("không có dòng của ca: lỗi lặp bình thường", [q["tt"] for q in S._nguon_loi_lap(bay_gio, tien_to="ca793_nguon_khong_co")], [T.ON])
	gia = [("ca793_nguon: hỏng giả %d" % i, bay_gio - timedelta(minutes=i)) for i in range(5)]
	qs = S._nguon_loi_lap(bay_gio, gia)
	la("năm lần cùng mô-đun: một sự cố lỗi lặp", [(q["pham_vi"], q["tt"], q["so"]) for q in qs], [("ca793_nguon", T.KY_THUAT, 5)])

	# v1229: lỗi của bản cũ vào nhóm theo dõi, lưu và đọc lại đúng trên doctype thật.
	qs = S._nguon_loi_lap(bay_gio, gia, moc_ban=bay_gio + timedelta(minutes=1))
	kq = S.ap_luot(qs, bay_gio, chi_ten=[])
	nen._DA_TAO.extend((S.DT, t) for t in kq["ten"])
	k = S.cho_man(bay_gio, chi_ten=kq["ten"])
	# Site bench tắt bộ hẹn giờ thì màn tự thêm dòng "hẹn giờ tắt" (phạm vi rỗng), không phải sự cố của ca.
	la("lỗi bản cũ: không vào danh sách việc phải làm, không nhãn Mới", ([d["pham_vi"] for d in k["su_co"] if d["pham_vi"]], [(d["pham_vi"], d["tt"], d["moi"]) for d in k["ky_thuat"]]),
		([], [("ca793_nguon", T.THEO_DOI, 0)]))
	moc = S._moc_ban()
	dung("mốc cập nhật app đọc được trên bảng thật (chỉ đọc), hoặc chưa có", moc is None or isinstance(moc, datetime))
	tm = tempfile.mkdtemp(prefix="ca793-")
	try:
		open(os.path.join(tm, "ca793-gia.sql.gz"), "wb").close()
		la("sao lưu: thư mục giả của ca", [q["tt"] for q in S._nguon_sao_luu(bay_gio, thu_muc=tm)], [T.ON, T.THIEU_NGUON])
	finally:
		os.remove(os.path.join(tm, "ca793-gia.sql.gz"))
		os.rmdir(tm)
	dung("hẹn giờ trả trạng thái hợp lệ", all(q["tt"] in T.CHU_TT for q in S._nguon_hen_gio(bay_gio)))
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
	email = "kiem-793-sales@example.test"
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
