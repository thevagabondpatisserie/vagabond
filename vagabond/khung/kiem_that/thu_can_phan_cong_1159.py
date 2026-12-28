"""v1159 ca TÍCH HỢP: đơn chưa trả tiền nằm ở cả Chờ trả tiền và Cần phân công; máy báo đơn sắp tới giờ một lần.

Dữ liệu giả, cách ly như thu_so_don_erp_965. Không gửi thông báo thật, không đọc tài khoản Sales thật."""

from unittest.mock import patch

import frappe

from vagabond import chong_nham, chuong_chat, don_erp as E, nhac_phan_cong as N, thong_bao, van_don as vd
from vagabond.khung.kiem_that.nen import ca, khong_nem, la
from vagabond.khung.kiem_that.thu_khach_tu_lay_1134 import _dong
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _keo, _len, _p, _so_sach, _vd


@ca("v1159 thật: đơn chưa trả ở cả hai ô; phân công trước thì vẫn ở Chờ trả tiền; trả xong thì rời; tự lấy cũng vậy; không chứng từ kế toán")
def _hai_o():
	ma = _banh(270000)
	with _canh():
		giao = _len(_p(ma, giam=0))
		lay = _len(_p(ma, sdt="0900000966", tai_quay=1, dia_chi="", phi_giao=0, giam=0))
		if not giao or not lay:
			return
		_keo()
		la("chưa trả, chưa phân công", [_dong(x["ma"]).get("o") for x in (giao, lay)], [["tra", "gan"]] * 2)
		khong_nem("phân công người giao trước khi có tiền", lambda: vd.gan_shipper(_vd(giao["ma"]).name, shipper=frappe.session.user))
		khong_nem("gắn điểm lấy trước khi có tiền", lambda: vd.gan_shipper(_vd(lay["ma"]).name, diem="KT965"))
		la("đã phân công: rời Cần phân công, tiền chưa về nên vẫn ở Chờ trả tiền", [_dong(x["ma"]).get("o") for x in (giao, lay)], [["tra", "dang"], ["tra"]])
		for x in (giao, lay):
			khong_nem("khách trả đủ", lambda x=x: E.ghi_da_tra(x["ma"], "chuyen_khoan", x["tien"]["con"]))
		_keo()
		la("trả đủ", [_dong(x["ma"]).get("o") for x in (giao, lay)], [["dang"], ["lay"]])
		la("không bút toán, hoá đơn, phiếu thu", (_so_sach(giao["ma"]), _so_sach(lay["ma"])), ((0, 0, 0), (0, 0, 0)))


@ca("v1159 thật: máy báo đơn sắp tới giờ đúng một lần, dời giờ báo lại, vừa có người nhận thì thôi, không mất bản chụp chống nhầm")
def _bao():
	ma = _banh(270000)
	with _canh():
		don = _len(_p(ma, giam=0))
		if not don:
			return
		_keo()
		r = dict(_dong(don["ma"]), con_phut=45)
		ten = _vd(don["ma"]).name
		frappe.db.set_value("Van Don", ten, "ban_chup", chong_nham.ghi_chup("", "in", {"gio": "x"}), update_modified=False)
		tin = []
		with patch.object(chuong_chat, "_sales", lambda chi=None: ["sales@vi-du.test"]), patch.object(chuong_chat, "_dang_lam", lambda *a: set()), \
			patch.object(thong_bao, "gui", lambda *a, **k: tin.append(a)):
			la("báo lần đầu, lần sau thôi", (N.nhac([r]), N.nhac([r]), len(tin)), (1, 0, 1))
			la("đúng người, đúng màn", (tin[0][0], tin[0][1], tin[0][3]), ("sales@vi-du.test", "1 đơn chưa phân công", N.DUONG))
			la("bản chụp in phiếu còn nguyên", chong_nham.doc_chup(frappe.db.get_value("Van Don", ten, "ban_chup")).get("in"), {"anh": {"gio": "x"}})
			doi = dict(r, gio="23h - 23h30")
			la("dời giờ thì báo lại", N.nhac([doi]), 1)
			khong_nem("phân công", lambda: vd.gan_shipper(ten, shipper=frappe.session.user))
			la("dòng cũ còn trên tay nhưng đơn đã có người nhận: không báo", (N.nhac([dict(r, gio="1h - 2h")]), len(tin)), (0, 2))
