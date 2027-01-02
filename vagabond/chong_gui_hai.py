# -*- coding: utf-8 -*-
"""Bấm lưu một lần là MỘT phiếu kho, kể cả khi mạng rớt và người ta bấm lại.

Từ 01/09 tới 28/12/2026 có 8 cặp phiếu chuyển giống hệt nhau trong vòng năm phút: máy chủ đã
ghi sổ xong mà phản hồi không về tới máy, màn báo lỗi, người ta bấm lại. `lan_nhan` đã chữa
cho một cửa; tệp này là cách đó dùng chung cho mọi cửa lập phiếu kho.

App gửi kèm một MÃ LẦN GỬI. Mã nằm ở ô `vgb_ma_gui` có ràng buộc duy nhất ở cơ sở dữ liệu, nên
hai lần gửi tới cùng lúc cũng chỉ một phiếu được chèn. Lần sau nhận lại đúng phiếu đã lập. Gửi
lại mà nội dung đã khác thì máy báo tên phiếu lần trước, không trả lời như thể đã ghi nội dung mới.
"""

import functools
import hashlib
import inspect
import json
import re

import frappe
from frappe.utils import cint

O_MA, O_DAU = "vgb_ma_gui", "vgb_dau_gui"
MAU_MA = re.compile(r"^[A-Za-z0-9_-]{12,80}$")
LOAI = ("Stock Entry", "Purchase Receipt", "Delivery Note")

TRUONG_MOI = {dt: [
	{"fieldname": O_MA, "label": "Mã lần gửi trên app", "fieldtype": "Data", "insert_after": "remarks" if dt != "Delivery Note" else "instructions",
		"unique": 1, "read_only": 1, "no_copy": 1, "print_hide": 1, "hidden": 1,
		"description": "App sinh mã này cho mỗi lần bấm lưu. Bấm lại sau khi rớt mạng thì không lập thêm phiếu."},
	{"fieldname": O_DAU, "label": "Dấu nội dung lần gửi", "fieldtype": "Data", "insert_after": O_MA,
		"read_only": 1, "no_copy": 1, "print_hide": 1, "hidden": 1},
] for dt in LOAI}


def dau_noi_dung(o):
	"""Dấu của nội dung gửi lên, không phụ thuộc thứ tự ô. THUẦN."""
	sach = {k: v for k, v in (o or {}).items() if v not in (None, "")}
	return hashlib.sha256(json.dumps(sach, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:24]


def _da_co(dt, ma, khoa=False):
	return frappe.db.get_value(dt, {O_MA: ma}, ["name", "docstatus", "owner", O_DAU], as_dict=True, **({"for_update": True} if khoa else {}))


def _tra_cu(cu, dau):
	if cu.owner != frappe.session.user:
		frappe.throw("Mã lần gửi này thuộc người khác. Tải lại trang rồi lập phiếu.")
	if cint(cu.docstatus) == 2:
		frappe.throw("Lần bấm trước đã thành phiếu %s và phiếu đó đã huỷ. Bấm lưu lại để lập phiếu mới." % cu.name)
	if cu.get(O_DAU) != dau:
		frappe.throw("Lần bấm trước đã thành phiếu %s, màn chưa báo kịp vì rớt mạng. Mở phiếu đó xem trước; "
			"vẫn cần thêm phiếu đang soạn thì bấm lưu lại." % cu.name)
	return {"ok": 1, "name": cu.name, "phieu": cu.name, "da_co": 1,
		"trang_thai": "Đã ghi sổ" if cint(cu.docstatus) == 1 else "Chờ ghi sổ"}


def mot_lan(dt, bu=None, khac=None):
	"""Bọc một cửa lập phiếu: thêm tham số `ma_gui`. Đặt NGAY DƯỚI @frappe.whitelist().

	`bu(ten_phieu, tham_so)`: thêm các ô riêng mà màn của cửa đó cần khi nhận lại phiếu cũ.
	`khac(ma_gui, dau)`: cửa có lần gửi không thành phiếu `dt` mà thành bản ghi khác thì hàm này trả kết quả của
	lần đó, None nếu chưa có. Hai loại bản ghi không chung ràng buộc duy nhất nên cửa này khoá theo mã lần gửi.
	App bản cũ và mã gọi trong máy chủ không gửi `ma_gui` thì chạy y như trước."""
	def boc(ham):
		ky = inspect.signature(ham)

		@functools.wraps(ham)
		def chay(*a, ma_gui=None, **k):
			if not ma_gui:
				return ham(*a, **k)
			if not isinstance(ma_gui, str) or not MAU_MA.match(ma_gui):
				frappe.throw("Mã lần gửi sai dạng. Tải lại trang rồi lập phiếu.")
			vao = ky.bind_partial(*a, **k).arguments
			dau = dau_noi_dung(dict(vao, _cua=ham.__module__ + "." + ham.__name__))

			def cu_roi(cu):
				kq = _tra_cu(cu, dau)
				kq.update(bu(cu.name, vao) if bu else {})
				return kq

			def tim_cu():
				cu = _da_co(dt, ma_gui, bool(khac))
				return cu_roi(cu) if cu else khac(ma_gui, dau) if khac else None
			khoa = "vgb_gui_" + hashlib.sha256(ma_gui.encode()).hexdigest()[:40]
			if khac and not frappe.db.sql("select get_lock(%s, 15)", (khoa,))[0][0]:
				frappe.throw("Phiếu này đang được lưu. Chờ vài giây rồi bấm lại.")
			try:
				return tim_cu() or lam(a, k, ma_gui, dau, tim_cu)
			finally:
				if khac:
					frappe.db.sql("select release_lock(%s)", (khoa,))

		def lam(a, k, ma_gui, dau, tim_cu):
			frappe.flags.vgb_lan_gui = {"dt": dt, "ma": ma_gui, "dau": dau}
			so_tin = len(frappe.message_log)
			try:
				return ham(*a, **k)
			except Exception:
				# Lần gửi song song vừa ghi xong: lần này vướng mã trùng, hoặc hụt tồn, hoặc đơn đã
				# nhận đủ. Lùi hết rồi đọc lại, có phiếu của đúng mã này thì trả phiếu đó.
				frappe.db.rollback()
				cu = tim_cu()
				if not cu:
					raise
				del frappe.message_log[so_tin:]
				return cu
			finally:
				frappe.flags.vgb_lan_gui = None
		chay.__signature__ = ky.replace(parameters=list(ky.parameters.values()) + [
			inspect.Parameter("ma_gui", inspect.Parameter.KEYWORD_ONLY, default=None)])
		return chay
	return boc


def dong_dau(doc, method=None):
	"""Hook before_insert: phiếu ĐẦU TIÊN đúng loại lập trong lần gửi mang mã. Các phiếu phụ thì không."""
	lan = frappe.flags.get("vgb_lan_gui")
	if not lan or lan["dt"] != doc.doctype:
		return
	doc.set(O_MA, lan["ma"])
	doc.set(O_DAU, lan["dau"])
	frappe.flags.vgb_lan_gui = None
