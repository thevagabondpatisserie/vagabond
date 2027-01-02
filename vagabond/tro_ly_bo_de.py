# -*- coding: utf-8 -*-
"""v811 (#774 mục 7.3): bộ đề 88 câu hỏi giả cho Trợ lý trả lời khách, so mô hình.

Chạy trên đúng luật và tư liệu như câu gửi khách thật (hop_thu_tro_ly.luat, tro_ly_tu_lieu.dung),
với một hội thoại giả không có hồ sơ khách. KHÔNG gửi tin cho khách nào, không ghi tin nhắn.
Mỗi lượt ghi một bản Vagabond Lan Cham Tro Ly: mô hình, điểm theo nhóm câu hỏi, lỗi từng câu.

Muse Ember (Meta) chỉ chạy được ở đây (anh Việt 14/12: thêm để so, câu gửi khách giữ mô hình
đang chọn tới khi anh đổi).
"""

import json
import os

import frappe
from frappe.utils import cint, now_datetime

from vagabond import hop_thu_khach as hop_thu
from vagabond import hop_thu_thuan as t
from vagabond import tro_ly_tu_lieu_thuan as T

DT = "Vagabond Lan Cham Tro Ly"
TEP = os.path.join(os.path.dirname(__file__), "tro_ly_bo_de.json")


def doc_de():
	with open(TEP, encoding="utf-8") as f:
		return json.load(f)


def _kiem():
	if not hop_thu._co(hop_thu.VAI_CAI):
		frappe.throw("Chỉ quản lý Sales hoặc Giám đốc được chạy bộ đề.", frappe.PermissionError)


@frappe.whitelist(methods=["POST"])
def chay(mo_hinh=None, bo_muc_d=0):
	"""Nút "Chạy bộ đề": xếp việc nền cho một mô hình (để trống là mô hình đang chọn).
	bo_muc_d=1: chấm skill không có mục D, để so cùng đề, cùng thang với bản đang dùng (gọi tay, không có nút)."""
	_kiem()
	from vagabond import mo_hinh_ai
	from vagabond.lib import cfg

	m = str(mo_hinh or "").strip() or mo_hinh_ai.chon_mo_hinh(cfg().get("tro_ly_mo_hinh"))
	if len(m) > 80:
		frappe.throw("Tên mô hình quá dài.")
	if frappe.db.exists(DT, {"trang_thai": "Đang chạy", "creation": [">=", frappe.utils.add_to_date(now_datetime(), hours=-1)]}):
		frappe.throw("Đang có một lượt chạy bộ đề. Chờ lượt đó xong.")
	d = frappe.get_doc({"doctype": DT, "mo_hinh": m, "trang_thai": "Đang chạy", "tong": len(doc_de()),
		"nguoi": frappe.session.user})
	d.insert(ignore_permissions=True)
	frappe.db.commit()
	frappe.enqueue("vagabond.tro_ly_bo_de.cham", queue="long", timeout=3600, lan=d.name, bo_muc_d=cint(bo_muc_d), enqueue_after_commit=True)
	return {"ok": 1, "lan": d.name}


def _hoi_thoai_gia(de, bay_gio):
	tin = [frappe._dict({"name": "de-%d" % i, "chieu": c, "noi_dung": n, "luc": bay_gio}) for i, (c, n) in enumerate(de.get("truoc") or [])]
	tin.append(frappe._dict({"name": "de-hoi", "chieu": "Vào", "noi_dung": de["hoi"], "luc": bay_gio}))
	return tin


def cham(lan, bo_muc_d=0):
	"""Việc nền: chấm cả bộ đề cho một lượt. Câu lỗi gọi mô hình tính là không đạt, ghi lỗi."""
	from vagabond import hop_thu_tro_ly as TLY
	from vagabond import tro_ly_tu_lieu as TL
	from vagabond.lib import cfg

	d = frappe.get_doc(DT, lan)
	c = _bat_tu_lieu(hop_thu.cd())
	c["bo_muc_d"] = cint(bo_muc_d)
	c_goc = cfg()
	ket = []
	try:
		for de in doc_de():
			bay_gio = now_datetime()
			h = {"name": "__bo_de__", "kenh": "zalo", "khach": None}
			he_thong = TLY.luat(c, t.TEN_KENH["zalo"], TLY.cach_goi(de.get("xung") or "anh/chị"))
			tu_lieu = TL.dung(c, h, _hoi_thoai_gia(de, bay_gio), de.get("xung") or "anh/chị", None, bay_gio)[0]
			hoi = tu_lieu + "\nHỘI THOẠI (cũ trước, mới sau; đầu dòng là lúc gửi tin):\n" + t.hoi_thoai_theo_luot(
				_hoi_thoai_gia(de, bay_gio))
			try:
				kq = t.doc_tra_loi_tro_ly(TLY._goi(c_goc, he_thong, hoi, mo_hinh=d.mo_hinh, viec="bo_de"))
				r = T.cham(de, kq)
			except Exception as e:
				kq, r = {}, {"dat": False, "loi": ["Lỗi gọi mô hình: %s" % str(e)[:200]]}
			ket.append({"ma": de["ma"], "nhom": de["nhom"], "hoi": de["hoi"], "dat": r["dat"], "loi": r["loi"],
				"tra_loi": (kq.get("tra_loi") or "")[:600], "chu_de": kq.get("chu_de") or ""})
		th = T.tong_hop(ket)
		d.update({"trang_thai": "Xong", "dat": th["_tong"]["dat"], "tong": th["_tong"]["tong"],
			"ket_qua": json.dumps({"tong_hop": th, "cau": ket, "bo_muc_d": cint(bo_muc_d)}, ensure_ascii=False)})
	except Exception:
		frappe.log_error(title="Trợ lý trả lời khách: chạy bộ đề lỗi", message=frappe.get_traceback())
		d.update({"trang_thai": "Lỗi", "loi": "Chạy bộ đề lỗi, quản trị xem Error Log",
			"ket_qua": json.dumps({"cau": ket}, ensure_ascii=False)})
	d.save(ignore_permissions=True)
	frappe.db.commit()
	return d.name


def _bat_tu_lieu(c):
	"""Cài đặt hộp thư với tư liệu mới bật: bộ đề luôn chấm đúng bản mới."""
	o = dict(c.as_dict() if hasattr(c, "as_dict") else c)
	o["tl_tu_lieu_moi"] = 1
	return o


VAI_KHOA = ("System Manager", "Giám đốc")


@frappe.whitelist(methods=["POST"])
def luu_khoa_meta(khoa=None):
	"""Ô Khoá Meta Model API (Giám đốc, quản trị). Gõ "xoá" để xoá khoá."""
	if not hop_thu._co(VAI_KHOA):
		frappe.throw("Chỉ Giám đốc hoặc quản trị hệ thống được lưu khoá.", frappe.PermissionError)
	k = str(khoa or "").strip()
	if not k:
		frappe.throw("Dán khoá vào ô trước khi lưu.")
	d = frappe.get_doc("Vagabond Settings")
	d.meta_model_khoa = "" if k.lower() in ("xoa", "xoá") else k
	d.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "co_khoa": 0 if k.lower() in ("xoa", "xoá") else 1}


@frappe.whitelist()
def ket_qua(lan=None):
	"""Danh sách lượt chạy gần đây (điểm theo nhóm), hoặc chi tiết một lượt."""
	hop_thu._kiem()
	if lan:
		x = frappe.get_doc(DT, str(lan))
		return {"lan": x.name, "mo_hinh": x.mo_hinh, "trang_thai": x.trang_thai, "dat": x.dat, "tong": x.tong,
			"loi": x.loi or "", "ket_qua": json.loads(x.ket_qua or "{}"), "luc": str(x.creation)}
	ds = frappe.get_all(DT, fields=["name", "mo_hinh", "trang_thai", "dat", "tong", "creation", "loi"], order_by="creation desc",
		limit_page_length=20)
	for x in ds:
		x["creation"] = str(x.creation)
	from vagabond import mo_hinh_ai
	from vagabond.lib import cfg, key

	return {"ds": ds, "co_khoa_meta": 1 if key(cfg(), "meta_model_khoa") else 0, "mo_hinh_meta": list(mo_hinh_ai.MO_HINH_META),
		"duoc_chay": 1 if hop_thu._co(hop_thu.VAI_CAI) else 0}
