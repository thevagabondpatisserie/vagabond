# -*- coding: utf-8 -*-
"""Bench v771 (Codex #710): câu dò hồ sơ khách theo số chạy THẬT trên MariaDB.

Bỏ ký tự trang trí ở cả hai phía, loại khách gộp trong câu, và tự nối chỉ khi
đúng một hồ sơ. Ca chỉ tạo hồ sơ giả với một số ngẫu nhiên riêng của ca, câu
dò lọc theo đúng số đó nên không đọc hồ sơ thật. Điểm lưu lùi hết sau ca.
"""

import random

import frappe

from vagabond import hop_thu_khach
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la


def _khach(ten, so):
	d = frappe.get_doc({"doctype": "Customer", "customer_name": ten + " " + frappe.generate_hash(length=6),
		"customer_type": "Individual", "customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	# mobile_no ghi thẳng để giữ đúng cách viết (có dấu cách, chấm) như người gõ tay.
	frappe.db.set_value("Customer", d.name, "mobile_no", so, update_modified=False)
	return d.name


@ca("771 dò hồ sơ theo số trên MariaDB: viết khác vẫn khớp, hai hồ sơ thì không tự nối, một hồ sơ thì nối")
def _():
	chin = "39" + "".join(random.choice("0123456789") for _ in range(7))
	so84 = "84" + chin
	k1 = _khach("Khách kiểm 771 A", "0" + chin[:3] + " " + chin[3:6] + " " + chin[6:])
	ds = [x.name for x in hop_thu_khach.khach_trung_sdt(so84)]
	la("một hồ sơ viết có dấu cách: tìm thấy", ds, [k1])
	k2 = _khach("Khách kiểm 771 B", "+84." + chin[:3] + "." + chin[3:6] + "." + chin[6:])
	ds = sorted(x.name for x in hop_thu_khach.khach_trung_sdt(so84))
	la("hai cách viết: tìm đủ hai", ds, sorted([k1, k2]))
	ht = frappe.get_doc({"doctype": hop_thu_khach.DT_HT, "kenh": "whatsapp", "khoa": "kiem771-" + frappe.generate_hash(length=10),
		"sdt": "0" + chin, "ten_hien": "Khách Kiểm", "giai_doan": "Tư vấn"})
	ht.insert(ignore_permissions=True)
	_DA_TAO.append((ht.doctype, ht.name))
	la("hai hồ sơ: không tự nối", hop_thu_khach.tu_noi_theo_sdt(ht.name, so84), "")
	frappe.db.set_value("Customer", k2, "disabled", 1, update_modified=False)
	la("còn một hồ sơ đang dùng: tự nối", hop_thu_khach.tu_noi_theo_sdt(ht.name, so84), k1)
	la("hội thoại mang đúng hồ sơ", frappe.db.get_value(hop_thu_khach.DT_HT, ht.name, "khach"), k1)
	frappe.db.set_value(hop_thu_khach.DT_HT, ht.name, {"khach": None, "khong_tu_noi": 1})
	la("Sales đã bỏ nối: không tự nối lại", hop_thu_khach.tu_noi_theo_sdt(ht.name, so84), "")
