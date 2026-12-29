"""v1197 ca TÍCH HỢP: một lần chuyển ghi hai mã bill thì không bill nào tự chốt; một mã, đủ tiền thì vẫn tự chốt.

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


@ca("v1197 thật: tiền một bill mà ghi hai mã thì cả hai bill còn tạm tính, không đổi gì; bill một mã đủ tiền vẫn tự chốt; không bút toán")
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
	with patch.object(T, "_bao_quay", lambda *x: None), patch.object(frappe.db, "commit", lambda *x, **k: None):
		_sao_ke(ba, tong - 1000, "QR " + ma_a)
		la("khoản rõ còn thiếu thì khoản hai mã không bù, gọi lại theo thứ tự nào cũng vậy", [T.thu_chot(x).get("ly_do") for x in (b, a, b, a)], ["nhieu_ma"] * 4)
		la("hai bill còn nguyên", [_xem(a), _xem(b)], truoc)
		_sao_ke(ba, 1000, "QR " + ma_a)
		la("khoản rõ về đủ thì chốt đúng bill đó", ([T.thu_chot(x).get("ok") for x in (a, b)], _xem(b)), ([1, 0], truoc[1]))
	dung("không bút toán", not frappe.db.count("GL Entry", {"voucher_no": ["in", [a, b, c]]}))


@ca("v1197 thật: tiền hai bill chuyển một lần thì màn QR, danh sách hoá đơn, Đối soát chuyển khoản, Chốt ca, khối tiền thừa đều không báo đủ, chỉ báo ghi hai mã; bill một mã vẫn báo đủ")
def _man_bao_du():
	from vagabond import ban_hang as bh, doi_soat_ck as ds

	ba, a, b, c = tai_khoan(), _bill(), _bill(), _bill()
	tong = frappe.db.get_value(T.SI, a[0], "grand_total")
	# Bill b còn tạm tính: danh sách chuyển khoản trong ngày chỉ hỏi mã của a và c, đúng chỗ trước đây báo đủ nhầm.
	for ten, ma in (a, c):
		frappe.db.set_value(T.SI, ten, {"vgb_tam_tinh": 0, "vgb_pt_thanh_toan": "Chuyển khoản", "vgb_ma_tham_chieu": ma}, update_modified=False)
	_sao_ke(ba, 2 * tong, "QR %s %s" % (a[1], b[1]))
	_sao_ke(ba, tong, "QR " + c[1])
	ngay = frappe.db.get_value(T.SI, a[0], "posting_date")

	def dong(ds_bill, ten):
		return next(x for x in ds_bill if x["name"] == ten)
	qr = [bh.pos_kiem_sepay(x[1], tong) for x in (a, b, c)]
	la("màn QR", [(r["du"], r.get("nhieu_ma", 0), r.get("nhan_chung", 0)) for r in qr], [(0, 1, 2 * tong)] * 2 + [(1, 0, 0)])
	# Vài cột vgb_ của hoá đơn chỉ khai trên site (vgb_ghi_chu, vgb_lan_sua...), bench cài mới không có: bỏ đúng cột đang thiếu, còn lại chạy thật.
	doc = frappe.get_all

	def get_all(dt, *x, **k):
		if dt == T.SI and isinstance(k.get("fields"), list):
			k["fields"] = [f for f in k["fields"] if not f.startswith("vgb_") or frappe.db.has_column(T.SI, f)]
		return doc(dt, *x, **k)
	# Site thật có mã shop Pancake nên còn đường dò theo số đơn, mà bill quầy mang mã bill ở cả ô đó. Bench cài mới bỏ trống: chạy cả hai.
	c_dat = bh.cfg()
	for shop in ("", "118800"):
		with patch.object(frappe, "get_all", get_all), patch.object(bh, "cfg", lambda: frappe._dict(c_dat.as_dict(), pancake_shop_id=shop)):
			quay = bh.pos_ds_bill("TCV", ngay)["bill"]
			bang, ca_nay = ds.ds_bill_ck(str(ngay))["rows"], bh.pos_chot_ca("TCV", ngay)
			thua = [(bh.pos_tien_bill(x[0])["thua"], bh.pos_tien_bill(x[0])["nhieu_ma"]) for x in (a, c)]
		la(shop + " danh sách hoá đơn", [(dong(quay, x[0])["sepay_du"], dong(quay, x[0])["sepay_nhieu_ma"]) for x in (a, c)], [(0, 1), (1, 0)])
		la(shop + " Đối soát chuyển khoản", [(dong(bang, x[0])["tt"] == ds.TT_DU, dong(bang, x[0])["nhieu_ma"]) for x in (a, c)], [(False, 1), (True, 0)])
		thieu = {x["bill"]: (x["thieu"], x["nhieu_ma"]) for x in ca_nay["ck_thieu"] if x["bill"] in (a[1], c[1])}
		la(shop + " Chốt ca", thieu, {a[1]: (tong, 1)})
		la(shop + " không báo khách trả thừa", thua, [(0, 1), (0, 0)])
	# Thu ngân đã gắn tay số ngân hàng vào bill là đã đối soát: ba màn nói cùng một điều, thôi nhắc; vẫn không báo khách trả thừa.
	so = frappe.db.get_value("Bank Transaction", {"description": ["like", "%" + b[1] + "%"]}, "reference_number")
	frappe.db.set_value(T.SI, a[0], "vgb_ma_tham_chieu", so, update_modified=False)
	with patch.object(frappe, "get_all", get_all), patch.object(bh, "cfg", lambda: frappe._dict(c_dat.as_dict(), pancake_shop_id="118800")):
		x, y, ca_nay = dong(bh.pos_ds_bill("TCV", ngay)["bill"], a[0]), dong(ds.ds_bill_ck(str(ngay))["rows"], a[0]), bh.pos_chot_ca("TCV", ngay)
		la("gắn tay rồi", (x["sepay_du"], x["sepay_nhieu_ma"], y["tt"], y["nhieu_ma"], [z for z in ca_nay["ck_thieu"] if z["bill"] == so]), (1, 0, ds.TT_DU, 0, []))
		la("gắn tay rồi vẫn không báo thừa", (bh.pos_tien_bill(a[0])["thua"], bh.pos_tien_bill(a[0])["nhieu_ma"]), (0, 1))
