"""v1184 ca TÍCH HỢP: sao kê báo đủ tiền thì xếp việc báo Sales; tin đúng người, đúng đơn, đúng số, một lần; không chứng từ kế toán.

Dữ liệu giả, cách ly như thu_so_don_erp_965. Không gửi thông báo thật, không đọc tài khoản Sales thật."""

from unittest.mock import patch

import frappe

from vagabond import bao_du_tien as B, chuong_chat, cua_don as C, thong_bao
from vagabond.khung.kiem_that.nen import ca, khong_nem, la
from vagabond.khung.kiem_that.thu_can_phan_cong_1159 import tai_khoan
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _sao_ke
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _len, _p, _so_sach


@ca("v1184 thật: trả một phần chưa báo, trả đủ thì báo một lần, sao kê quét lại không báo nữa; huỷ thì thôi; không chứng từ kế toán")
def _bao():
	ma, ba = _banh(270000), tai_khoan()
	with _canh():
		don = _len(_p(ma, giam=0))
		if not don:
			return
		m, con = don["ma"], don["tien"]["con"]
		xep, tin = [], []

		def quet():
			with patch.object(frappe.db, "rollback", lambda *a, **k: None):
				khong_nem("sao kê báo tiền về", lambda: C.quet_tien([m]))

		def xong():
			frappe.cache.delete_value("vgb_bao_du_tien:%s:%d" % (m, con))

		with patch.object(B, "xep", xep.append), patch.object(chuong_chat, "_sales", lambda chi=None: ["sales@vi-du.test"]), \
			patch.object(chuong_chat, "_dang_lam", lambda *a: {"sales@vi-du.test"}), patch.object(thong_bao, "gui", lambda *a, **k: tin.append(a) or {"gui": 1}):
			_sao_ke(ba, con - 100000, m)
			quet()
			la("mới trả một phần: chưa xếp, có gọi cũng không báo", (xep, B.bao(m), tin), ([], 0, []))
			_sao_ke(ba, 100000, m)
			quet()
			quet()
			la("trả đủ: xếp đúng một lần", xep, [m])
			try:
				ngay = str(frappe.db.get_value(C.DT, m, "giao_luc"))[:10]
				la("báo, chạy lại thì thôi", (B.bao(m), B.bao(m), len(tin)), (1, 0, 1))
				la("đúng người, đúng đơn, đúng số tiền", tin[0], ("sales@vi-du.test",) + B.chu(m, con, ngay) + (B.link(m, ngay), "du-tien-" + m))
				xong()
				doc = C.doc(m)
				with patch.object(C, "doc", lambda x: dict(doc, status=C.t.DA_HUY[0])):
					la("đơn đã huỷ thì không báo", (B.bao(m), len(tin)), (0, 1))
			finally:
				xong()
		la("không bút toán, hoá đơn, phiếu thu", _so_sach(m), (0, 0, 0))
