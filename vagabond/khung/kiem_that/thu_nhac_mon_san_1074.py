# -*- coding: utf-8 -*-
"""Bench v1074: nhắc món hết trên Grab, ShopeeFood, chạy THẬT trên MariaDB. Mã hàng, hoá đơn đều giả và riêng của ca; hoá đơn
ghi thẳng dòng nháp bằng db_insert nên không ghi sổ, không chạm kho. Truy vấn chỉ hỏi hoá đơn của ca, phiếu Kiểm bánh của ca. Không gọi quet(), không bắn chuông."""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, nowdate

from vagabond import nhac_mon_san as g
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la


def _mon():
	d = frappe.get_doc({"doctype": "Item", "item_code": "KT1074-" + frappe.generate_hash(length=8), "item_name": "Bánh Kiểm 1074",
		"item_group": frappe.db.get_value("Item Group", {"is_group": 0}, "name"), "stock_uom": frappe.db.get_value("UOM", {}, "name"), "is_stock_item": 0})
	d.flags.ignore_validate = d.flags.ignore_mandatory = True
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d.name


def _hoa_don(nguon, quay, ma, lui=1, **o):
	d = frappe.get_doc(dict({"doctype": "Sales Invoice", "custom_nguon": nguon, "vgb_quay": quay, "posting_date": add_days(nowdate(), -lui), "docstatus": 0}, **o))
	d.name = "KT1074-" + frappe.generate_hash(length=10)
	d.db_insert()
	_DA_TAO.append((d.doctype, d.name))
	r = frappe.get_doc({"doctype": "Sales Invoice Item", "item_code": ma, "qty": 1, "parent": d.name, "parenttype": "Sales Invoice", "parentfield": "items"})
	r.name = frappe.generate_hash(length=10)
	r.db_insert()
	_DA_TAO.append((r.doctype, r.name))
	return d.name


@ca("1074 món trên sàn: suy từ hoá đơn thật theo từng sàn, từng điểm; tên nguồn cũ vẫn tính; bill huỷ, quá 60 ngày, kênh khác thì không")
def _suy_mon():
	a, b, c, huy, cu, khac = [_mon() for _ in range(6)]
	hd = [_hoa_don("GrabFood", "TCV", a), _hoa_don("Grab", "", b), _hoa_don("ShopeeFood", "", c), _hoa_don("GrabFood", "TCV", huy, vgb_huy=1),
		_hoa_don("GrabFood", "TCV", cu, lui=g.SO_NGAY + 1), _hoa_don("BeFood", "", khac)]
	co = {(k, d, m) for k, ds in g._doc_mon_san(hd).items() for d, x in ds.items() for m in x}
	la("đúng sàn, đúng điểm", co, {("grab", "TCV", a), ("grab", "SALES", b), ("shopee", "SALES", c)})


@ca("1074 đánh dấu đã tắt: hai sàn và hai điểm tách nhau, bấm lại giữ người và giờ bấm đầu, mở lại rồi tắt lại được, hôm qua không tính")
def _danh_dau():
	ma = _mon()
	diem = [({"ma": "KTA", "quay": "KTA", "ten_ngan": "Điểm A"}, ["grab", "shopee"]), ({"ma": "KTB", "quay": "KTB", "ten_ngan": "Điểm B"}, ["grab"])]
	con = {ma: 1}
	with patch.object(g, "cua_hang", lambda: diem), patch.object(g, "_con", lambda d, n: con), \
			patch.object(g, "_mon_san", lambda: {"grab": {"KTA": [ma], "KTB": [ma]}, "shopee": {"KTA": [ma]}}), patch.object(g, "_duoc", lambda: True):
		def nhom(d, k):
			x = next(x for x in g.bang(d)["kenh"] if x["k"] == k)
			return [o for o in ("tat", "mo", "da_tat") if x[o]]
		la("đầu ca", [nhom("KTA", "grab"), nhom("KTA", "shopee"), nhom("KTB", "grab")], [["tat"]] * 3)
		g.danh_dau("KTA", "grab", frappe.as_json([ma]), 1)
		ten = "grab-KTA-%s-%s" % (nowdate(), ma)
		_DA_TAO.append((g.DT, ten))
		la("chỉ sàn, điểm vừa bấm", [nhom("KTA", "grab"), nhom("KTA", "shopee"), nhom("KTB", "grab")], [["da_tat"], ["tat"], ["tat"]])
		frappe.db.set_value(g.DT, ten, "luc", "2026-12-26 08:01:02")
		from vagabond import kiem_kho
		with patch.object(kiem_kho, "ma_an_con", lambda d, n: {ma} if d == "KTA" else set()):
			la("v1299 quầy đang giấu số: vẫn nhắc, không in số còn", [[(y["ma"], y["con"]) for y in g.bang(d)["kenh"][-1]["tat"]] for d in ("KTA", "KTB")], [[(ma, None)], [(ma, 1)]])
		g.danh_dau("KTA", "grab", [ma], 1)
		la("bấm lại giữ giờ đầu", str(frappe.db.get_value(g.DT, ten, "luc")), "2026-12-26 08:01:02")
		la("một dòng", frappe.db.count(g.DT, {"ma_hang": ma}), 1)
		con[ma] = 3
		la("có bánh lại", nhom("KTA", "grab"), ["mo"])
		g.danh_dau("KTA", "grab", [ma], 0)
		la("đã mở", nhom("KTA", "grab"), [])
		con[ma] = 0
		la("hết lại thì nhắc lại", nhom("KTA", "grab"), ["tat"])
		g.danh_dau("KTA", "grab", [ma], 1)
		la("tắt lại", nhom("KTA", "grab"), ["da_tat"])
		frappe.db.set_value(g.DT, ten, "ngay", add_days(nowdate(), -1))
		la("dấu hôm qua hết hiệu lực", nhom("KTA", "grab"), ["tat"])
		dung("mở món chưa từng tắt không tạo dòng", g.danh_dau("KTB", "grab", [ma], 0) and not frappe.db.exists(g.DT, {"diem": "KTB", "ma_hang": ma}))


@ca("1074 số còn của Sales Online đúng cột Bán được của phiếu Kiểm bánh, chỉ đọc phiếu của ngày hỏi")
def _doc_so():
	d, ngay = {"ma": "SALES", "quay": "", "ten_ngan": "Sales Online"}, "2099-11-04"
	a, b = _mon(), _mon()
	la("ngày xa của ca còn trống", g._con(d, ngay), {})
	p = frappe.get_doc({"doctype": "Kiem Banh Ngay", "ngay": ngay, "dong": [
		{"ma_hang": a, "ten_banh": "Bánh kiểm 1074 A", "ton_d1": 3, "huy": 1},
		{"ma_hang": b, "ten_banh": "Bánh kiểm 1074 B", "ton_d1": 1, "huy": 1}]}).insert(ignore_permissions=True)
	_DA_TAO.append((p.doctype, p.name))
	la("đúng số từng mã", g._con(d, ngay), {a: 2, b: 0})
	la("ngày khác không dính", g._con(d, "2099-11-05"), {})
