"""v1190 ca TÍCH HỢP: một lần chuyển ghi hai mã bill thì không bill nào tự chốt; một mã, đủ tiền thì vẫn tự chốt.

Bill, sao kê, tài khoản ngân hàng đều của riêng ca và lùi lại; không gửi tin thật."""

from unittest.mock import patch

import frappe

from vagabond import tu_chot_ck as T
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_can_phan_cong_1159 import tai_khoan
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _sao_ke
from vagabond.khung.kiem_that.thu_hang_tang_227 import _hoa_don


def _bill():
	while True:
		m = "TCV" + "".join("ACDEFGHJKLMNPQRSTUVWXY3456789"[ord(c) % 29] for c in frappe.generate_hash(length=5))
		if not frappe.db.exists(T.SI, {"custom_pancake_display_id": m}):
			break
	hd = _hoa_don(False)
	frappe.db.set_value(T.SI, hd.name, {"custom_pancake_display_id": m, "vgb_quay": "TCV", "custom_nguon": "Tại chỗ", "vgb_tam_tinh": 1,
		"vgb_pt_thanh_toan": ""}, update_modified=False)
	return hd.name, m


def _xem(ten):
	return frappe.db.get_value(T.SI, ten, ["docstatus", "vgb_tam_tinh", "vgb_pt_thanh_toan", "vgb_ma_tham_chieu", "modified"])


@ca("v1190 thật: tiền một bill mà ghi hai mã thì cả hai bill còn tạm tính, không đổi gì; bill một mã đủ tiền vẫn tự chốt; không bút toán")
def _hai_ma():
	ba, (a, ma_a), (b, ma_b), (c, ma_c) = tai_khoan(), _bill(), _bill(), _bill()
	tong = frappe.db.get_value(T.SI, a, "grand_total")
	truoc = [_xem(a), _xem(b)]
	with patch.object(T, "_bao_quay", lambda *x: None), patch.object(frappe.db, "commit", lambda *x, **k: None):
		_sao_ke(ba, tong, "QR %s %s" % (ma_a, ma_b))
		la("không tự chốt", [T.thu_chot(x).get("ly_do") for x in (a, b)], ["nhieu_ma", "nhieu_ma"])
		la("hai bill còn nguyên", [_xem(a), _xem(b)], truoc)
		_sao_ke(ba, tong, "QR %s %s" % (ma_c, ma_c))
		r = T.thu_chot(c)
	la("một mã vẫn tự chốt", (r.get("ok"), r.get("ly_do")), (1, None))
	la("đã bỏ tạm tính, mang mã bill", (_xem(c)[1], _xem(c)[3]), (0, ma_c))
	dung("không bút toán", not frappe.db.count("GL Entry", {"voucher_no": ["in", [a, b, c]]}))
