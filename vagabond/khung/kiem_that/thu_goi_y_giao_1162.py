"""v1162 ca TÍCH HỢP: màn Đơn hàng mang gợi ý người giao, không ghi gì lên vận đơn; nhắc khách chưa trả một lần, trả rồi thì thôi.

Dữ liệu giả, cách ly như thu_so_don_erp_965. Không gửi thông báo thật, không đọc ca làm hay tài khoản nhân viên thật."""

from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import chong_nham, chuong_chat, don_erp as E, goi_y_giao as G, nhac_phan_cong as N, thong_bao, van_don as vd
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_khach_tu_lay_1134 import _dong
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _keo, _len, _p, _so_sach, _vd, nem
from vagabond.khung.kiem_that.thu_can_phan_cong_1159 import tai_khoan, tien_ve
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _nguoi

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
		finally:
			frappe.cache.delete_value(khoa)


@ca("v1162 thật: danh sách nhân viên giao hàng đọc đúng vai, đúng tài khoản đang mở; chỉ hỏi về tài khoản giả của ca")
def _doc_vai():
	co, tat = _nguoi("Shipper"), _nguoi("Shipper")
	frappe.db.set_value("User", tat, "enabled", 0, update_modified=False)
	la("có vai, đang mở", G._nguoi_giao([co, tat, "Administrator"]), {co: frappe.db.get_value("User", co, "full_name")})
	la("không hỏi ai", G._nguoi_giao([]), {})


@ca("v1162 thật: nhắc gửi lại mã QR đúng một lần, kể cả đơn đã phân công, dấu riêng với nhắc phân công; khách trả xong thì hết nhắc")
def _nhac_tra():
	ma, ba = _banh(270000), tai_khoan()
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
			doc_truoc = r()
			tien_ve(ba, don)
			la("danh sách đọc trước lúc tiền về, dời giờ: không nhắc đơn vừa trả", N.nhac([dict(doc_truoc, gio="3h - 4h")], viec="tra"), 0)
			la("sao kê báo tiền về lúc đang giao: chưa chờ đồng bộ đã hết phải thu", flt(frappe.db.get_value("Van Don", ten, "tien_thu_ho")), 0.0)
			_keo()
			la("trả xong thì hết diện nhắc", phut(), None)


@ca("v1162 thật: nhịp đồng bộ đã đọc đơn, khách trả xen giữa rồi nhịp mới ghi tiếp: số phải thu cũ không quay lại, bấm Đã giao cũng vậy")
def _dong_bo_doc_truoc():
	ma = _banh(270000)
	with _canh():
		don = _len(_p(ma, giam=0))
		if not don:
			return
		_keo()
		ten, con = _vd(don["ma"]).name, don["tien"]["con"]
		khong_nem("phân công", lambda: vd.gan_shipper(ten, shipper=frappe.session.user))
		that, da_xen = vd._bo_sung_don_da_co, []

		def xen(*a, **k):
			ds = that(*a, **k)
			if not da_xen:
				da_xen.append([flt(vd._thu_khi_giao(o, None, None)) for o in ds if o.get("id") == don["ma"]])
				khong_nem("ghi đủ", lambda: E.ghi_da_tra(don["ma"], "tien_mat", con))
			return ds

		with patch.object(vd, "_bo_sung_don_da_co", xen):
			_keo()
		la("nhịp đã đọc bản chưa trả", da_xen, [[flt(con)]])
		la("số phải thu không quay lại", flt(frappe.db.get_value("Van Don", ten, "tien_thu_ho")), 0.0)
		frappe.db.set_value("Van Don", ten, "trang_thai", "Đã giao", update_modified=False)
		_keo()
		la("đã giao vẫn là 0", flt(frappe.db.get_value("Van Don", ten, "tien_thu_ho")), 0.0)


@ca("v1162 thật: đơn đang giao thì ghi tay đã trả được, nhân viên giao hàng hết phải thu, không chứng từ kế toán; đã giao thì khoá; sửa nội dung vẫn khoá")
def _ghi_khi_giao():
	ma = _banh(270000)
	with _canh():
		don = _len(_p(ma, giam=0))
		if not don:
			return
		_keo()
		ten, con = _vd(don["ma"]).name, don["tien"]["con"]
		khong_nem("phân công", lambda: vd.gan_shipper(ten, shipper=frappe.session.user))
		thu = lambda: flt(frappe.db.get_value("Van Don", ten, "tien_thu_ho"))
		la("đang giao, còn phải thu đủ", (frappe.db.get_value("Van Don", ten, "trang_thai"), thu()), ("Đang giao", flt(con)))
		x = khong_nem("ghi một phần", lambda: E.ghi_da_tra(don["ma"], "tien_mat", 100000)) or {}
		la("tiền trên đơn", ((x.get("tien") or {}).get("da_tra"), (x.get("tien") or {}).get("con")), (100000, con - 100000))
		la("nội dung vẫn khoá, ghi tiền thì mở", (bool(x.get("khoa")), x.get("khoa_tra")), (True, ""))
		la("chưa chờ đồng bộ, nhân viên giao hàng đã thấy phần còn lại", thu(), flt(con - 100000))
		_keo()
		la("đồng bộ xong vẫn đúng", thu(), flt(con - 100000))
		cu = frappe.get_doc("Van Don", ten)
		khong_nem("ghi đủ", lambda: E.ghi_da_tra(don["ma"], "tien_mat", con))
		la("hết phải thu ngay", thu(), 0.0)
		nem("bản vận đơn cũ còn trên tay thì không ghi đè số mới", lambda: cu.save(ignore_permissions=True), frappe.TimestampMismatchError)
		frappe.db.set_value("Van Don", ten, "trang_thai", "Đã giao", update_modified=False)
		nem("đã giao thì khoá", lambda: E.ghi_da_tra(don["ma"], "tien_mat", 0))
		_keo()
		la("bấm Đã giao trước nhịp đồng bộ: số phải thu vẫn là 0", thu(), 0.0)
		la("số đã trả giữ nguyên", E.mo(don["ma"])["don"]["tien"]["da_tra"], con)
		la("không bút toán, hoá đơn, phiếu thu", _so_sach(don["ma"]), (0, 0, 0))
