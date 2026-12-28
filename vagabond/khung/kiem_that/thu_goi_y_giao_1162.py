"""v1162 ca TÍCH HỢP: màn Đơn hàng mang gợi ý người giao, không ghi gì lên vận đơn; nhắc khách chưa trả một lần, trả rồi thì thôi.

Dữ liệu giả, cách ly như thu_so_don_erp_965. Không gửi thông báo thật, không đọc ca làm hay tài khoản nhân viên thật."""

from unittest.mock import patch

import frappe

from vagabond import chong_nham, chuong_chat, don_erp as E, goi_y_giao as G, nhac_phan_cong as N, thong_bao, van_don as vd
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_khach_tu_lay_1134 import _dong
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _keo, _len, _p, _vd

GIAO = "giao-1162@vi-du.test"


def _hoi(r, trong_ca):
	"""Gợi ý cho đúng dòng của ca, coi như đơn hôm nay."""
	r = dict(r, ngay=frappe.utils.nowdate(), gio="10h - 12h")
	mh = G.mo_hinh([("2026-01-%02d" % (i % 28 + 1), "Phường Giả", 19, "BE") for i in range(30)] + [("2026-01-%02d" % (i % 28 + 1), "Phường Giả", 9, GIAO) for i in range(60)])
	with patch.object(G, "_nguoi_giao", lambda: {GIAO: "Người Giao Giả"}), patch.object(G, "_hoc", lambda ngay: mh), patch.object(chuong_chat, "_dang_lam", lambda *a: set(trong_ca)):
		G.gan([r], frappe.utils.nowdate(), 9 * 60)
	return r.get("gy")


@ca("v1162 thật: học từ vận đơn cũ chạy được trên cơ sở dữ liệu; gợi ý người trong ca; phân công rồi thì hết gợi ý; không đổi vận đơn")
def _goi_y():
	ma = _banh(270000)
	with _canh():
		don = _len(_p(ma, giam=0))
		if not don:
			return
		_keo()
		ten = _vd(don["ma"]).name
		truoc = frappe.db.get_value("Van Don", ten, "modified")
		gy = _hoi(_dong(don["ma"]), {GIAO})
		la("người trong ca đứng đầu", ((gy or [{}])[0].get("v"), (gy or [{}])[0].get("ten")), (GIAO, "Người Giao Giả"))
		dung("ngoài ca thì không gợi ý", not any(x["v"] == GIAO for x in _hoi(_dong(don["ma"]), set()) or []))
		la("chỉ đọc", frappe.db.get_value("Van Don", ten, "modified"), truoc)
		khong_nem("phân công", lambda: vd.gan_shipper(ten, shipper=frappe.session.user))
		la("đã có người thì thôi", _hoi(_dong(don["ma"]), {GIAO}), None)
		# Ngày rất xa để không đụng bộ nhớ đệm của hôm nay; chỉ cần câu đọc chạy đúng cột thật.
		khoa = "vgb_goi_y_giao:2001-03-01"
		try:
			la("đọc lịch sử thật, khoảng rỗng", khong_nem("đọc", lambda: G._hoc("2001-03-01")) and frappe.cache.get_value(khoa)["n"], 0)
			khong_nem("đọc vai", G._nguoi_giao)
		finally:
			frappe.cache.delete_value(khoa)


@ca("v1162 thật: nhắc gửi lại mã QR đúng một lần, kể cả đơn đã phân công, dấu riêng với nhắc phân công; khách trả xong thì hết nhắc")
def _nhac_tra():
	ma = _banh(270000)
	with _canh():
		don = _len(_p(ma, giam=0))
		if not don:
			return
		_keo()
		ten = _vd(don["ma"]).name
		nay = str(_dong(don["ma"])["ngay"])[:10]
		r = lambda: dict(_dong(don["ma"]), con_phut=45, con_phut_tra=45)
		phut = lambda: chong_nham.con_phut_tra(dict(_dong(don["ma"]), gio="10h - 12h"), nay, 9 * 60)
		tin = []
		with patch.object(chuong_chat, "_sales", lambda chi=None: ["sales@vi-du.test"]), patch.object(chuong_chat, "_dang_lam", lambda *a: set()), \
			patch.object(thong_bao, "gui", lambda *a, **k: tin.append(a) or {"gui": 1}):
			la("chưa trả thì thuộc diện nhắc", phut(), 60)
			la("hai việc báo riêng, mỗi việc một lần", (N.nhac([r()]), N.nhac([r()], viec="tra"), N.nhac([r()]), N.nhac([r()], viec="tra")), (1, 1, 0, 0))
			la("đúng tin", [(t[1], t[4]) for t in tin], [("1 đơn chưa phân công", N.TAG), ("1 đơn chưa trả tiền", N.TAG_TRA)])
			khong_nem("phân công", lambda: vd.gan_shipper(ten, shipper=frappe.session.user))
			la("đã phân công, dời giờ: vẫn nhắc trả tiền", N.nhac([dict(r(), gio="1h - 2h")], viec="tra"), 1)
			khong_nem("khách trả đủ", lambda: E.ghi_da_tra(don["ma"], "chuyen_khoan", don["tien"]["con"]))
			_keo()
			la("trả xong thì hết diện nhắc", phut(), None)
