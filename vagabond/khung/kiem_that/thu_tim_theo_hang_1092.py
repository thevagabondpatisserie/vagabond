# -*- coding: utf-8 -*-
"""v1092 chạy THẬT: gõ tên hãng ra món ở cửa tìm của app và ô chọn mã hàng của ERPNext.

Tầng khung không trả lời được: ô Thương hiệu có thật trên Item, hàm gốc ERPNext nhận cách
hỏi lại bằng mã, bộ lọc của ô chọn còn áp. Mã, hãng dựng riêng bằng chữ ngẫu nhiên.

Ô Thương hiệu tạo tay trên site, bench cài mới không có. Tạo ô trong ca là lệnh đổi bảng, làm mất
điểm lưu, nên khi thiếu thì ca đọc hãng ở một ô chữ có sẵn của ERPNext, cùng kiểu dữ liệu.
"""

import unittest.mock as um

import frappe

from vagabond import tim_kiem as K, tim_mon as T
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_tim_mon_1014 import BOM_Q, CHUNG_Q, _mon, _tim


def _mon_hang(ten, hang, **k):
	d = _mon(ten, **k)
	frappe.db.set_value("Item", d.name, K.O_HANG, hang, update_modified=False)
	return d


@ca("v1092 gõ tên hãng ra món ở app và ô chọn ERPNext, mã chung ra theo hãng của mã đã gom, bộ lọc vẫn áp")
def _tim_theo_hang_1092():
	o = K.O_HANG if frappe.db.has_column("Item", K.O_HANG) else "default_manufacturer_part_no"
	dung("ô ghi hãng có thật", frappe.db.has_column("Item", o))
	with um.patch.object(K, "O_HANG", o):
		_chay()


def _chay():
	x = "zq" + "".join(c for c in frappe.generate_hash(length=24) if c.isalpha())[:8]
	h1, h2 = "Hãng%sa" % x, "Hãng%sb" % x
	chung = _mon_hang("Kem %s béo" % x, hang=h1)
	con = _mon_hang("Kem %s béo hộp lớn" % x, hang=h2, vgb_ma_chung=chung.name)
	an = _mon_hang("Kem %s không dùng sản xuất" % x, hang=h1, include_item_in_manufacturing=0)
	frappe.local.vgb_hang_cua_mon = None
	T.gan_vao_erpnext()
	loc = {"include_item_in_manufacturing": 1, "is_fixed_asset": 0}

	def app(q):
		return sorted(r["name"] for r in K.tim("Item", q, cot='["name", "item_name"]', filters='{"disabled": 0}'))
	la("app: hãng", app(h1), sorted([chung.name, an.name]))
	la("app: hãng của mã đã gom", app(h2), sorted([chung.name, con.name]))
	la("app: tên kèm hãng", app("kem %s %s" % (x, h2)), sorted([chung.name, con.name]))
	la("công thức: bộ lọc vẫn áp", _tim(h1, BOM_Q, loc), [chung.name])
	la("chung: hãng của mã đã gom", _tim(h2, CHUNG_Q), sorted([chung.name, con.name]))
	la("chung: bộ lọc nhóm không có", _tim(h2, CHUNG_Q, {"item_group": "zz khong co"}), [])
	dung("bảng hãng cho app", h2 in K.hang_theo_ma().get(chung.name, ""))
	frappe.local.vgb_hang_cua_mon = None
