"""v1100 bench: duyệt menu đặt trước một tháng rồi khách đặt theo menu, chạy trên SQL thật.

Không đụng bản ghi thật (luật bench #592): Cài đặt đi sang tên giả (singles_rieng), "hôm nay" và đơn
web của ca ở năm 2098, mã bánh là mã giả; bảng BTP Banh O do khung lùi lại sau ca.
"""
import json
from datetime import date
from unittest.mock import patch

import frappe

from vagabond import btp
from vagabond import dat_xa_web as x
from vagabond import giu_ton_web as g
from vagabond import menu_dat_truoc as m
from vagabond import ton_don_web as ton
from vagabond.khung.kiem_that.nen import ca, dung, la, singles_rieng
from vagabond.khung.kiem_that.thu_the_banh_tru_giu_719 import _don_web

NAY = date(2098, 1, 25)
HET, CON = "KT1100-HET", "KT1100-CON"


def _item(ma, ten):
	if not frappe.db.exists("Item", ma):
		frappe.get_doc({"doctype": "Item", "item_code": ma, "item_name": ten, "is_stock_item": 0,
			"item_group": frappe.db.get_value("Item Group", {"is_group": 0}), "stock_uom": frappe.db.get_value("UOM", {})}).insert(ignore_permissions=True, ignore_mandatory=True)


@ca("v1100 bench: xem menu máy soạn, duyệt, web nhận đúng theo menu kể cả bánh hết vỏ, bản cũ không đè bản mới; câu đếm bán chạy trên SQL thật")
def _():
	with singles_rieng("Vagabond Settings"), patch.object(g, "hom_nay", lambda: NAY), patch.object(ton, "hom_nay", lambda: NAY), \
			patch.object(frappe.db, "commit", lambda: None), patch.object(btp, "bang_btp", lambda: "bang"):
		frappe.db.set_single_value("Vagabond Settings", "pancake_shop_id", "0")
		_item(HET, "Bánh KT1100 Hết, size 12cm")
		_item(CON, "Bánh KT1100 Còn, size 12cm")
		kho = frappe.get_single("BTP Banh O")
		kho.set("dong", [])
		for ma, so in ((HET, 0), (CON, 4)):
			kho.append("dong", {"ma_hang": ma, "ten_banh": ma, "so_btp": so, "so_decor": 0})
		kho.save(ignore_permissions=True)
		x.luu("2098-02-05", 5, NAY)

		la("chưa bán ngày nào", m._ban([HET, CON], NAY), {})
		r = m.xem("2098-02-01")
		la("có cả bánh hết vỏ, chưa duyệt", (r["duyet"], sorted(z["ma"] for b in r["banh"] for z in b["sizes"])), (0, [CON, HET]))
		dung("chưa duyệt: bánh hết vỏ chưa nhận", "còn 0 cái" in "".join(g.kiem_va_giu([{"variation_id": HET, "quantity": 1}], "2098-02-10")[0]))

		m.duyet("2098-02-01", json.dumps({HET: 2, CON: 0}), "")
		ch = x.cau_hinh()
		la("ngày cuối tới giữa tháng 2", ch["den"], date(2098, 2, 15))
		la("đọc lại menu", ch["menu"]["2098-02"]["ma"], {HET: 2})
		la("hai cửa nhận 2 bánh hết vỏ", (ton.kiem([{"variation_id": HET, "quantity": 2}], "2098-02-10"),
			g.kiem_va_giu([{"variation_id": HET, "quantity": 2}], "2098-02-10")), ([], ([], {"dong": {HET: 2}, "da_dem": False})))
		_don_web("2098-02-10", {HET: 2}, "KT1100-P1")
		dung("đủ 2 thì hết", "còn 0 cái" in "".join(g.kiem_va_giu([{"variation_id": HET, "quantity": 1}], "2098-02-10")[0]))
		dung("bánh còn vỏ mà không chọn: không nhận tháng 2", "còn 0 cái" in "".join(g.kiem_va_giu([{"variation_id": CON, "quantity": 1}], "2098-02-10")[0]))
		la("tháng 1 chưa có menu: theo trần chung", g.kiem_va_giu([{"variation_id": CON, "quantity": 5}], "2098-01-30")[0], [])
		try:
			m.duyet("2098-02-01", json.dumps({CON: 9}), "")
			dung("màn cũ duyệt đè phải bị từ chối", False)
		except frappe.ValidationError:
			pass
		la("menu giữ nguyên", x.cau_hinh()["menu"]["2098-02"]["ma"], {HET: 2})

		# v1334: nửa sau chưa mở thì cửa giữ hàng không nhận, duyệt tiếp mới nhận.
		dung("ngày 20/02 chưa mở", bool(g.kiem_va_giu([{"variation_id": HET, "quantity": 1}], "2098-02-20")[0]))
		with patch.object(ton, "hom_nay", lambda: date(2098, 2, 10)), patch.object(g, "hom_nay", lambda: date(2098, 2, 10)):
			r = m.xem("2098-02-16")
			la("nửa sau: chờ duyệt, giữ menu nửa đầu", (r["duyet"], r["co_menu"], r["lan"], {z["ma"]: z["so"] for b in r["banh"] for z in b["sizes"]}), (0, 1, 1, {HET: 2, CON: 0}))
			m.duyet("2098-02-16", json.dumps({HET: 3}), 1)
			la("ngày cuối tới hết tháng 2", x.cau_hinh()["den"], date(2098, 2, 28))
			la("20/02 nhận theo menu", g.kiem_va_giu([{"variation_id": HET, "quantity": 3}], "2098-02-20")[0], [])
			la("nửa sau đã duyệt", m.da_duyet(x.cau_hinh(), "2098-02-16"), True)
