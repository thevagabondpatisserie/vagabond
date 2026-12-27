"""v1096 bench: web nhận bánh ổ đặt trước từ ngày thứ tư, trần mỗi mã một ngày, chạy trên SQL thật.

Không đụng bản ghi thật (luật bench #592): Cài đặt đi sang tên giả (singles_rieng), đơn web của ca
nhận bánh năm 2098 và "hôm nay" của ca cũng là năm 2098, mã bánh là mã giả. Bảng BTP Banh O do
khung lùi lại sau ca (như thu_tru_vo_btp_649). Hai khách cùng lấy chiếc cuối được chốt ở đây bằng
câu đọc CÓ KHOÁ trên cơ sở dữ liệu thật và đơn thứ hai thấy đơn thứ nhất; thứ tự khoá trước, đọc
sau ở ca khung thu_dat_xa_web_1096.
"""
from datetime import date
from unittest.mock import patch

import frappe

from vagabond import dat_xa_web as x
from vagabond import giu_ton_web as g
from vagabond import ton_don_web as ton
from vagabond.khung.kiem_that.nen import ca, dung, la, singles_rieng
from vagabond.khung.kiem_that.thu_the_banh_tru_giu_719 import _don_web

NAY = date(2098, 1, 10)
NHO, LON, CU = "KT1096-12", "KT1096-16", "KT1096-CU"


def _bang_btp():
	kho = frappe.get_single("BTP Banh O")
	kho.set("dong", [])
	for ma, ten, so in ((NHO, "Bánh KT1096, size 12cm", 0), (LON, "Bánh KT1096, size 16cm", 2), (CU, "Bánh KT1096 cũ, size 16cm", 0)):
		kho.append("dong", {"ma_hang": ma, "ten_banh": ten, "so_btp": so, "so_decor": 0})
	kho.save(ignore_permissions=True)


def _dat(ma, so, ngay):
	return g.kiem_va_giu([{"variation_id": ma, "quantity": so}], ngay)


@ca("v1096 bench: lưu ngày cuối và trần ở Kiểm bánh rồi đặt cho ngày xa: đủ trần thì đơn sau bị từ chối, đơn huỷ trả chỗ, ngày vào ba ngày tới thì trừ BTP sẵn")
def _():
	with singles_rieng("Vagabond Settings"), patch.object(g, "hom_nay", lambda: NAY), patch.object(ton, "hom_nay", lambda: NAY):
		# Hàng cấu hình mà cửa giữ hàng khoá, giá trị giả.
		frappe.db.set_single_value("Vagabond Settings", "pancake_shop_id", "0")
		_bang_btp()
		vet = {"reference_doctype": "BTP Banh O", "comment_type": "Info", "content": ["like", "Web nhận đặt trước xa ngày:%"]}
		truoc = frappe.db.count("Comment", vet)
		x.luu("2098-02-05", 3, NAY)
		ch = x.cau_hinh()
		la("đọc lại đúng số vừa lưu", (ch["den"], ch["tran"]), (date(2098, 2, 5), 3))
		la("có một vết ai đổi", frappe.db.count("Comment", vet) - truoc, 1)

		la("cửa ngoài nhận 3 chiếc", ton.kiem([{"variation_id": NHO, "quantity": 3}], "2098-01-20"), [])
		nhac, giu = _dat(NHO, 2, "2098-01-20")
		la("khách một giữ 2", (nhac, giu), ([], {"dong": {NHO: 2}, "da_dem": False}))
		d1 = _don_web("2098-01-20", {NHO: 2}, "KT1096-P1")
		dung("khách hai đặt 2: còn 1", "còn 1 cái" in "".join(_dat(NHO, 2, "2098-01-20")[0]))
		la("khách hai đặt 1: nhận", _dat(NHO, 1, "2098-01-20")[0], [])
		_don_web("2098-01-20", {NHO: 1}, "KT1096-P2", da_dem=True)
		dung("đủ 3 (kể cả đơn nhịp Kiểm bánh đã đếm): hết", "còn 0 cái" in "".join(_dat(NHO, 1, "2098-01-20")[0]))
		la("ngày khác và cỡ khác còn đủ", (_dat(NHO, 3, "2098-01-21")[0], _dat(LON, 3, "2098-01-20")[0]), ([], []))
		w = x.cho_web(frappe.get_single("BTP Banh O").dong, NAY)
		la("thẻ web cùng số với cửa giữ hàng; bánh hết vỏ mọi cỡ không nhận xa", w["ma"], {NHO: {"2098-01-20": 0}, LON: {}})

		frappe.db.set_value("Vagabond Don Web", d1, "trang_thai", "Da huy", update_modified=False)
		la("đơn huỷ trả chỗ", _dat(NHO, 2, "2098-01-20")[0], [])
		dung("sau ngày cuối: không nhận", "05/02/2098" in "".join(ton.kiem([{"variation_id": NHO, "quantity": 1}], "2098-02-06")))

		_don_web("2098-01-25", {LON: 2}, "KT1096-P3")
	# Tới ngày 23/01, đơn nhận 25/01 đã nằm trong ba ngày tới: đơn này trừ vào BTP sẵn (2).
	sau = date(2098, 1, 23)
	la("chỗ giữ của đơn xa vào cửa sổ ba ngày tới", g.chua_dem(sau), {"2098-01-25": {LON: 2}})
