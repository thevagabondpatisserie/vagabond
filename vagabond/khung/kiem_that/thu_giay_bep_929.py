"""v929 In giấy cho bếp: ca tích hợp THẬT trên ERPNext (chỉ đọc, không ghi sổ, không ghi kho).

Tầng khung chốt phép dựng HTML. Tầng này hỏi điều bản giả không trả lời được: câu SQL đọc
danh mục nguyên liệu (Item Group lft/rgt, BOM Item, Purchase Invoice/Receipt) và đọc BOM
thật có chạy trên ERPNext không; mã BTP thử có công thức mặc định thì lên danh mục, phiếu
in sẵn mang đúng dòng, tên đủ khi trùng tên gọn và ghi chú dòng (custom_note).
Mã, tên là dữ liệu GIẢ của ca; mọi bản ghi ca tạo được dọn qua nen._DA_TAO.
"""

import json
import random
import uuid

import frappe

from vagabond import giay_bep
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import _uom, vao_nhom_nl
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu, _nhom_hang


def _ma_btp():
	"""Mã BTPB 5 số chưa có trên site thử (dạng đúng luật la_btp_can)."""
	for _ in range(50):
		ma = "BTPB%05d" % random.randint(90000, 99999)
		if not frappe.db.exists("Item", ma):
			return ma
	raise AssertionError("không tìm được mã BTPB trống cho ca")


def _btp(ma, ten):
	it = frappe.new_doc("Item")
	it.item_code = ma
	it.item_name = ten
	it.item_group = _nhom_hang()
	it.stock_uom = _uom("Gram")
	it.is_stock_item = 1
	it.include_item_in_manufacturing = 1
	it.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item", it.name))
	return it.name


@ca("v929 In giấy cho bếp trên ERPNext thật: danh mục BTP, danh mục nguyên liệu, phiếu cân mẻ in sẵn đọc đúng BOM")
def _in_giay():
	tag = uuid.uuid4().hex[:4].upper()
	nvl = [_mon_thu("KT929-BOT1-" + tag), _mon_thu("KT929-BOT2-" + tag), _mon_thu("KT929-TRUNG-" + tag)]
	ten = ["Bột thử %s, Bao 25 kg, Hãng X" % tag, "Bột thử %s, Bao 1 kg, Hãng Y" % tag, "Trứng thử %s" % tag]
	for m, t in zip(nvl, ten):
		frappe.db.set_value("Item", m, {"item_name": t, "valuation_rate": 100}, update_modified=False)
	vao_nhom_nl(*nvl)
	ma = _btp(_ma_btp(), "BTP Cốt thử " + tag)
	co_note = frappe.get_meta("BOM Item").has_field("custom_note")
	dong = [{"item_code": m, "qty": q, "uom": frappe.db.get_value("Item", m, "stock_uom")} for m, q in zip(nvl, (300, 100, 2))]
	if co_note:
		dong[2]["custom_note"] = "chỉ lấy lòng trắng"
	b = frappe.get_doc({"doctype": "BOM", "item": ma, "company": cong_ty(), "quantity": 400, "is_active": 1,
		"is_default": 1, "rm_cost_as_per": "Valuation Rate", "items": dong})
	b.insert(); nen._DA_TAO.append(("BOM", b.name)); b.submit()

	ds = giay_bep.danh_sach_btp()["ds"]
	dung("BTP thử có trong ô chọn", any(d["ma"] == ma and d["ten"] == "Cốt thử " + tag for d in ds))
	h = giay_bep.tep_in("danh_muc")["html"]
	dung("danh mục BTP có mã thử", ">%s<" % ma in h)
	h = giay_bep.tep_in("danh_muc_nvl")["html"]
	dung("danh mục nguyên liệu có nguyên liệu trong công thức mặc định", all(">%s<" % m in h for m in nvl))
	r = giay_bep.tep_in("can_me_in_san", ma=json.dumps([ma]), so_to=2)
	la("2 tờ", (r["so_to"], r["html"].count('<div class="trang">')), (2, 2))
	dung("hai bột trùng tên gọn in tên đủ", ">%s<" % ten[0] in r["html"] and ">%s<" % ten[1] in r["html"])
	# Mã thử theo đơn vị kho của bench (không phải Gram) thì số in kèm đơn vị: "300 cái".
	dung("số công thức đúng", '<td class="cu">300' in r["html"] and '<td class="cu">100' in r["html"])
	if co_note:
		dung("ghi chú dòng công thức in sẵn", "chỉ lấy lòng trắng" in r["html"])
	for loai in ("so_lenh", "so_kho", "xuat_event", "can_me"):
		dung(loai + " trả HTML có lệnh in", "window.print()" in giay_bep.tep_in(loai)["html"])
	for sai, kw in (("loai_la", {}), ("can_me_in_san", {"ma": "[]"}), ("can_me_in_san", {"ma": json.dumps([ma]), "so_to": 8}),
			("can_me_in_san", {"ma": json.dumps(["BTPB00000X"])})):
		try:
			giay_bep.tep_in(sai, **kw)
			dung("%s %s phải bị chặn" % (sai, kw), False)
		except frappe.ValidationError:
			pass
