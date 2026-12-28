"""v1159 ca TÍCH HỢP: đơn chưa trả tiền nằm ở cả Chờ trả tiền và Cần phân công; máy báo đơn sắp tới giờ một lần.

Dữ liệu giả, cách ly như thu_so_don_erp_965. Không gửi thông báo thật, không đọc tài khoản Sales thật."""

from unittest.mock import patch

import frappe

from vagabond import chong_nham, chuong_chat, cua_don as C, nhac_phan_cong as N, thong_bao, van_don as vd
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _sao_ke
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_khach_tu_lay_1134 import _dong
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _keo, _len, _p, _so_sach, _vd
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi


def tien_ve(ba, *don):
	"""Khách chuyển khoản đủ, sao kê báo về: đường tiền vào thật của đơn đã phân công (ghi tay bị khoá khi đơn đang giao)."""
	for x in don:
		_sao_ke(ba, x["tien"]["con"], x["ma"])
	with patch.object(frappe.db, "rollback", lambda *a, **k: None):
		khong_nem("sao kê báo tiền về", lambda: C.quet_tien([x["ma"] for x in don]))


def tai_khoan():
	return _tai_khoan_cong_ty_moi(_tk_ngan_hang(nen.cong_ty())).name


@ca("v1159 thật: đơn chưa trả ở cả hai ô; phân công trước thì vẫn ở Chờ trả tiền; trả xong thì rời; tự lấy cũng vậy; không chứng từ kế toán")
def _hai_o():
	ma, ba = _banh(270000), tai_khoan()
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
		tien_ve(ba, giao, lay)
		la("tiền về đúng đơn, đúng số", [(C.doc(x["ma"])["prepaid"], C.doc(x["ma"])["con_thu"]) for x in (giao, lay)], [(x["tien"]["con"], 0) for x in (giao, lay)])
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
		tin, may = [], [1]
		with patch.object(chuong_chat, "_sales", lambda chi=None: ["sales@vi-du.test"]), patch.object(chuong_chat, "_dang_lam", lambda *a: set()), \
			patch.object(thong_bao, "gui", lambda *a, **k: tin.append(a + (k,)) or {"gui": may[0]}):
			la("báo lần đầu, lần sau thôi", (N.nhac([r]), N.nhac([r]), len(tin)), (1, 0, 1))
			la("đúng người, đúng màn", (tin[0][0], tin[0][1], tin[0][3], tin[0][-1]), ("sales@vi-du.test", "1 đơn chưa phân công", N.DUONG, {"giu_phut": 45}))
			la("bản chụp in phiếu còn nguyên", chong_nham.doc_chup(frappe.db.get_value("Van Don", ten, "ban_chup")).get("in"), {"anh": {"gio": "x"}})
			doi = dict(r, gio="23h - 23h30")
			la("dời giờ thì báo lại", N.nhac([doi]), 1)
			khong_nem("phân công", lambda: vd.gan_shipper(ten, shipper=frappe.session.user))
			la("dòng cũ còn trên tay nhưng đơn đã có người nhận: không báo", (N.nhac([dict(r, gio="1h - 2h")]), len(tin)), (0, 2))


@ca("v1159 thật: gửi hỏng hết thì lượt sau báo lại; đang gửi mà lượt khác quét thì không báo đôi; gửi được một lần là thôi")
def _gui_hong():
	ma = _banh(270000)
	with _canh():
		don = _len(_p(ma, giam=0))
		if not don:
			return
		_keo()
		r = dict(_dong(don["ma"]), con_phut=5)
		ten = _vd(don["ma"]).name
		frappe.db.set_value("Van Don", ten, "ban_chup", chong_nham.ghi_chup("", "in", {"gio": "x"}), update_modified=False)
		tin, may, chen = [], [0], []

		def gui(*a, **k):
			tin.append(k)
			if not chen:
				chen.append(1)
				chen.append(N.nhac([r]))
			return {"gui": may[0]}

		with patch.object(chuong_chat, "_sales", lambda chi=None: ["sales@vi-du.test"]), patch.object(chuong_chat, "_dang_lam", lambda *a: set()), \
			patch.object(thong_bao, "gui", gui):
			la("lượt đầu hỏng, lượt chen giữa không gửi thêm", (N.nhac([r]), chen, len(tin)), (0, [1, 0], 1))
			la("bỏ dấu nhắc, giữ bản chụp in", chong_nham.doc_chup(frappe.db.get_value("Van Don", ten, "ban_chup")), {"in": {"anh": {"gio": "x"}}})
			may[0] = 1
			la("lượt sau gửi được, lượt nữa thì thôi", (N.nhac([r]), N.nhac([r]), len(tin)), (1, 0, 2))
			la("giữ tin ít nhất 15 phút", tin[1], {"giu_phut": 15})
		with patch.object(chuong_chat, "_sales", lambda chi=None: []), patch.object(chuong_chat, "_dang_lam", lambda *a: set()):
			doi = dict(r, gio="23h - 23h30")
			la("không ai để báo thì không ghi dấu", (N.nhac([doi]), chong_nham.can_nhac(frappe.db.get_value("Van Don", ten, "ban_chup"), N.hen(doi))), (0, True))
