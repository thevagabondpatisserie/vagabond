"""v1310 ca TÍCH HỢP: đổi cách trả của đơn đã lên, không phải huỷ đơn lên lại.

Đơn GIẢ trong sổ đơn ERP mười năm sau, khoá OnePay giả. Không ra mạng, không commit."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import cua_don as C
from vagabond import don_erp as E
from vagabond import hop_thu_don as D
from vagabond import onepay as op
from vagabond import thanh_toan
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_the_751 import _cau_hinh_gia
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_onepay_633 import _goi_ipn, _ket_qua, _pt_onepay
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _bi_chan, _la_nguoi, _nguoi
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _keo, _len, _p, _so_sach, _vd, nem
from vagabond.khung.kiem_that.thu_the_so_don_1085 import _co_qr, _khach_tao_gd


def _tt(ma):
	return json.loads(frappe.db.get_value(D.DT, {"don_pancake": ma}, "du_lieu")).get("thanh_toan")


@ca("v1310 đổi cách trả khi đang giao: link giữ nguyên và mở đúng cách mới; số người giao thu không đổi, qua đồng bộ vẫn đúng; tiền thẻ về muộn vẫn ghi vào đơn; có tiền hay đã giao thì khoá; không bút toán")
def _doi():
	ma, ct = _banh(108000), nen.cong_ty()
	acc = frappe.db.get_value("Bank Account", _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name, "account")
	giao, sales = _nguoi("Shipper"), _nguoi("Sales User")
	with nen.singles_rieng("Vagabond Settings"), _canh(), _co_qr(), patch.object(op, "cau_hinh", _cau_hinh_gia), patch("vagabond.kenh_zalo.bao", lambda *a, **k: None):
		_pt_onepay(ct, acc)
		d = (_len(_p(ma, phi_giao=0, giam=16000, thanh_toan="the")) or {}).get("ma")
		link = (khong_nem("link", lambda: E.lay_qr(d)) or {}).get("link")
		_keo()
		v = _vd(d).name
		frappe.db.set_value("Van Don", v, {"trang_thai": "Đang giao", "shipper": giao}, update_modified=False)
		x = E.mo(d)["don"]["cach"]
		la("màn: cách đang chọn, đổi sang được cách nào", (x["ma"], x["khoa"], [y["k"] for y in x["ds"]]), ("the", "", ["chuyen_khoan", "the", "tien_mat"]))
		_bi_chan("người giao không đổi được", lambda: _la_nguoi(giao, lambda: E.doi_cach(d, "tien_mat")))
		for la_cach in ("hang_tang", "vi_la", None):
			nem("không nhận cách %s" % la_cach, lambda c=la_cach: E.doi_cach(d, c))
		la("chưa đổi gì", _tt(d), "the")

		x = _la_nguoi(sales, lambda: khong_nem("thẻ sang chuyển khoản", lambda: E.doi_cach(d, "chuyen_khoan"))) or {}
		la("đổi rồi", (_tt(d), (x.get("cach") or {}).get("ma"), (x.get("tien") or {}).get("con")), ("chuyen_khoan", "chuyen_khoan", 200000))
		la("link không đổi", (khong_nem("lấy lại link", lambda: E.lay_qr(d)) or {}).get("link"), link)
		la("trang mở ở cách mới, vẫn đủ hai cách", (lambda t: (t["cach"], t["so_tien"], bool(t["hanh"].get("tra_the"))))(thanh_toan.xem(link.rsplit("/", 1)[1])), ("chuyen_khoan", 200000, True))
		vet = frappe.get_all("Comment", filters={"reference_doctype": C.DT, "reference_name": d, "content": ["like", "Đổi cách trả%"]}, pluck="owner")
		la("vết ghi đúng người đổi", vet, [sales])
		la("bấm lại cách đang chọn thì không ghi thêm", (khong_nem("bấm lại", lambda: E.doi_cach(d, "chuyen_khoan")) or {}).get("loi_nhan"), "Đơn đang chọn sẵn Chuyển khoản QR.")

		_khach_tao_gd(d)
		nem("khách đang ở cổng thẻ thì chờ", lambda: E.doi_cach(d, "tien_mat"))
		nk = op.doc_nhat_ky(frappe.db.get_value(C.DT, d, "onepay_gd"))
		nk[0]["tao_luc"] = "2020-01-01 00:00:00"
		frappe.db.set_value(C.DT, d, "onepay_gd", json.dumps(nk), update_modified=False)
		khong_nem("khách bỏ dở quá giờ thì đổi được", lambda: E.doi_cach(d, "tien_mat"))
		_keo()
		la("người giao vẫn thu đủ", (_tt(d), flt(_vd(d).tien_thu_ho), _vd(d).trang_thai), ("tien_mat", 200000.0, "Đang giao"))
		la("tiền thẻ về muộn", _goi_ipn(_ket_qua(d + "-1", 200000)), op.DAP_IPN_OK)
		la("vẫn vào đơn, người giao hết phải thu", (C.doc(d)["con_thu"], flt(_vd(d).tien_thu_ho)), (0, 0.0))
		nem("khách trả rồi thì không đổi", lambda: E.doi_cach(d, "chuyen_khoan"))
		la("giữ cách đang chọn", _tt(d), "tien_mat")
		la("không hoá đơn, bút toán, phiếu thu", _so_sach(d), (0, 0, 0))

		d2 = (_len(_p(ma, thanh_toan="tien_mat")) or {}).get("ma")
		_keo()
		frappe.db.set_value("Van Don", _vd(d2).name, "trang_thai", "Đã giao", update_modified=False)
		nem("đã giao thì khoá", lambda: E.doi_cach(d2, "chuyen_khoan"))
		dung("màn cũng nói lý do", bool(E.mo(d2)["don"]["cach"]["khoa"]))
