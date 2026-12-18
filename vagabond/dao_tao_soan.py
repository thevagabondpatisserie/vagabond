"""Pâtisserie University: quản lý nhập câu hỏi ngay trên app (v898, anh Việt 18/12/2026).

Màn ở Cài đặt nhân sự, nhóm Pâtisserie University (bep/94-nhan-su-them.js, scrPuSoan).
- Ai mở Cài đặt nhân sự (cham_cong.la_cai_dat_ns) thì xem, thêm, sửa, dán nhiều câu, bỏ câu.
- Câu do người KHÔNG có quyền duyệt lưu thì vào Chờ duyệt; sửa câu đang dùng cũng về Chờ duyệt.
- Kế toán, giám đốc (cham_cong.VAI_DUYET) bấm Lưu và cho dùng hoặc duyệt câu chờ.
Kiểm nội dung câu ở MỘT nơi: dao_tao.kiem_cau (doctype gọi lại lúc validate).
"""
import json

import frappe

DT = "Vagabond Cau Hoi Dao Tao"
TOI_DA_DAN = 200
COT = ("cau_hoi", "chu_de", "do_kho", "trang_thai", "lua_chon_a", "lua_chon_b", "lua_chon_c", "lua_chon_d",
	"dap_an", "giai_thich")


def trang_thai_luu(muon, co_duyet, cu=None):
	"""THUẦN: trạng thái thật sẽ ghi. Người không có quyền duyệt không đặt được Đang dùng: câu mới hay câu
	đang dùng bị sửa đều về Chờ duyệt. Bỏ câu thì ai mở được màn cũng làm được."""
	if muon not in ("cho_duyet", "dung", "bo"):
		muon = "cho_duyet"
	if muon == "dung" and not co_duyet:
		return "cho_duyet"
	return muon


def lam_sach(d):
	"""THUẦN: chỉ giữ các ô của câu hỏi, gọn khoảng trắng, đáp án chữ thường."""
	r = {}
	for k in COT:
		v = d.get(k)
		r[k] = " ".join(str(v).split()) if v is not None else ""
	r["dap_an"] = r["dap_an"].lower()
	if not r["trang_thai"]:
		r["trang_thai"] = "cho_duyet"
	return r


def dem(ds):
	"""THUẦN: đếm theo trạng thái cho ba chip."""
	r = {"cho_duyet": 0, "dung": 0, "bo": 0}
	for c in ds:
		if c.get("trang_thai") in r:
			r[c["trang_thai"]] += 1
	return r


def _quyen():
	from vagabond import cham_cong as cc
	vai = cc._vai()
	if not cc.la_cai_dat_ns(vai):
		frappe.throw("Chỉ Kế toán, giám đốc và người có vai Cài đặt nhân sự nhập được câu hỏi.", frappe.PermissionError)
	return bool(vai & cc.VAI_DUYET)


def _doc_ds():
	ds = frappe.get_all(DT, fields=["name as ma"] + list(COT), order_by="modified desc", limit_page_length=0)
	return [dict(c) for c in ds]


@frappe.whitelist()
def danh_sach():
	co_duyet = _quyen()
	ds = _doc_ds()
	return {"cau": ds, "dem": dem(ds), "co_duyet": 1 if co_duyet else 0}


def _ghi(ma, d, co_duyet):
	from vagabond import dao_tao
	c = lam_sach(d)
	if ma:
		doc = frappe.get_doc(DT, ma, for_update=True)
		cu = doc.trang_thai
	else:
		doc = frappe.new_doc(DT)
		cu = None
	c["trang_thai"] = trang_thai_luu(c.get("trang_thai"), co_duyet, cu)
	loi = dao_tao.kiem_cau(c)
	if loi:
		frappe.throw(loi)
	doc.update(c)
	if not ma:
		doc.nguon = "Nhập trên app"
	doc.save(ignore_permissions=True)
	return doc


@frappe.whitelist(methods=["POST"])
def luu(du_lieu):
	co_duyet = _quyen()
	d = json.loads(du_lieu) if isinstance(du_lieu, str) else (du_lieu or {})
	doc = _ghi((d.get("ma") or "").strip(), d, co_duyet)
	return {"ma": doc.name, "trang_thai": doc.trang_thai}


@frappe.whitelist(methods=["POST"])
def doi_trang_thai(ma, trang_thai):
	co_duyet = _quyen()
	doc = frappe.get_doc(DT, ma, for_update=True)
	moi = trang_thai_luu(trang_thai, co_duyet, doc.trang_thai)
	if moi != trang_thai:
		frappe.throw("Chỉ Kế toán hoặc giám đốc cho dùng được câu hỏi.", frappe.PermissionError)
	doc.trang_thai = moi
	doc.save(ignore_permissions=True)
	return {"ma": doc.name, "trang_thai": doc.trang_thai}


def kiem_loat(ds):
	"""THUẦN: kiểm cả loạt trước khi ghi; trả danh sách câu báo lỗi theo số thứ tự câu (đếm từ 1)."""
	from vagabond import dao_tao
	loi = []
	for i, d in enumerate(ds):
		e = dao_tao.kiem_cau(lam_sach(d))
		if e:
			loi.append("Câu %d: %s" % (i + 1, e))
	return loi


@frappe.whitelist(methods=["POST"])
def nhap_nhieu(cau, trang_thai="cho_duyet"):
	"""Dán nhiều câu: kiểm hết trước, có câu lỗi thì không ghi câu nào."""
	co_duyet = _quyen()
	ds = json.loads(cau) if isinstance(cau, str) else (cau or [])
	if not isinstance(ds, list) or not ds:
		frappe.throw("Chưa có câu nào để thêm.")
	if len(ds) > TOI_DA_DAN:
		frappe.throw("Mỗi lần dán tối đa %d câu. Chia làm nhiều lần." % TOI_DA_DAN)
	tt = trang_thai_luu(trang_thai, co_duyet)
	ds = [dict(d, trang_thai=tt) for d in ds if isinstance(d, dict)]
	loi = kiem_loat(ds)
	if loi:
		frappe.throw("Chưa thêm câu nào. " + " ".join(loi[:5]))
	for d in ds:
		_ghi("", d, co_duyet)
	return {"so": len(ds), "trang_thai": tt}
