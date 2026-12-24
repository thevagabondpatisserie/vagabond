# -*- coding: utf-8 -*-
"""v1004 chạy THẬT: mỗi loại mã một quy tắc, máy cấp số.

Khung không trả lời được: before_naming có chạy TRƯỚC Item.autoname không, số gõ tay có thật
sự bị thay không, câu đọc hãng chạy được trên MariaDB không, bản vá tắt đúng một đoạn không.
Tên hàng ngẫu nhiên, hãng bịa, tự lùi về điểm lưu.
"""

import unittest.mock as um
import uuid

import frappe

from vagabond import danh_muc, ma_trung, quy_tac_ma
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ma_trung_992 import _loi, _mon, _nhom
from vagabond.patches import v1004_form_ma_hang as bv


def _chu():
	"""Chữ ngẫu nhiên không có số, để không bị coi là model."""
	return "".join(chr(97 + int(c, 16)) for c in uuid.uuid4().hex[:8])


def _tu_may_tinh(ham):
	# Cách nhận ra cửa nào (request, cmd) đã có ca khung; ở đây chỉ hỏi ERPNext làm gì tiếp.
	with um.patch.object(quy_tac_ma, "_cua_nguoi", lambda: True):
		return ham()


@ca("v1004 thật: lưu Item trên máy tính thì máy cấp số, chữ gõ ở ô Mã hàng không được dùng")
def _cap_so():
	nhom, tt = _nhom("Văn phòng phẩm"), "KQ" + _chu()[:4].upper()
	with um.patch.object(danh_muc, "_tien_to_khai", lambda n: tt):
		a = _tu_may_tinh(lambda: _mon("Bút " + _chu(), nhom, "GO-TAY"))
		b = _tu_may_tinh(lambda: _mon("Bút " + _chu(), nhom, "GO-TAY"))
		la("hai mã liên tiếp", [a.name, b.name], [tt + "00001", tt + "00002"])
		la("mã và tên bản ghi là một", a.item_code, a.name)
		dung("không có mã gõ tay", not frappe.db.exists("Item", "GO-TAY"))
		dung("chưa có tên thì báo", "Chưa có tên" in _tu_may_tinh(lambda: _loi(lambda: _mon("", nhom, "GO-TAY"))))
		ma = "KT1004-" + _chu()
		la("chức năng của app tự cấp số thì giữ nguyên", _mon("Bút " + _chu(), nhom, ma).name, ma)


@ca("v1004 thật: tên có hãng, model, cách đóng gói bị chặn; hãng đọc từ ô Thương hiệu; mã cũ vẫn lưu được")
def _ten():
	nhom, chu, hang = _nhom("Văn phòng phẩm"), _chu(), "Zu" + _chu()
	co_o = frappe.get_meta("Item").has_field("custom_thuong_hieu")
	a = _mon("Bút " + chu, nhom, **({"custom_thuong_hieu": "Khác; " + hang} if co_o else {}))
	if co_o:
		dung("hãng của mã khác", hang in _loi(lambda: _mon("Kẹp %s %s" % (hang, _chu()), nhom)))
	dung("model", "Quy cách" in _loi(lambda: _mon("Kẹp %s ZK-900F" % _chu(), nhom)))
	dung("đóng gói", "đóng gói" in _loi(lambda: _mon("Kẹp %s hộp 50 cái" % _chu(), nhom)))
	cau = _loi(lambda: _mon("Bút %s 5 cm" % chu, nhom))
	dung("cùng loại: " + cau, a.name in cau and "Vì sao cần mã riêng" in cau)
	_mon("Bút %s 5 cm" % chu, nhom, **{ma_trung.O_LY_DO: "Loại hàng khác hẳn"})

	frappe.db.set_value("Item", a.name, "item_name", "Bút %s, hộp 50 cái" % chu, update_modified=False)
	for o, v in (("description", "sửa mô tả"), ("disabled", 1), ("disabled", 0)):
		d = frappe.get_doc("Item", a.name)
		d.set(o, v)
		la("mã cũ sửa %s = %s" % (o, v), _loi(lambda: d.save(ignore_permissions=True)), "")
	d = frappe.get_doc("Item", a.name)
	d.item_name = "Bút %s, hộp 60 cái" % chu
	dung("đổi tên thành tên sai", "đóng gói" in _loi(lambda: d.save(ignore_permissions=True)))
	nl = _nhom("Nguyên vật liệu Thô")
	la("nguyên liệu không theo khuôn này", _loi(lambda: _mon("Kem %s, 12 hộp/thùng" % _chu(), nl)), "")


@ca("v1004 thật: bản vá chỉ tắt đúng đoạn cũ trên form Item, chạy lại không sao")
def _ban_va():
	def doan(ten):
		d = frappe.get_doc({"doctype": "Client Script", "name": ten, "dt": "Item", "view": "Form", "enabled": 1, "script": "// thử"})
		d.insert(ignore_permissions=True)
		nen._DA_TAO.append(("Client Script", d.name))
		return d.name
	cu, khac = doan("KT1004 cũ " + _chu()), doan("KT1004 khác " + _chu())
	with um.patch.object(bv, "DOAN_CU", cu):
		bv.execute()
		bv.execute()
	la("đoạn cũ tắt, đoạn khác giữ", [frappe.db.get_value("Client Script", x, "enabled") for x in (cu, khac)], [0, 1])
	with um.patch.object(bv, "DOAN_CU", "KT1004 không có " + _chu()):
		bv.execute()
