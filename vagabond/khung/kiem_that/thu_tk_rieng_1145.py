"""v1145 ca TÍCH HỢP: mỗi đơn ERP một số tài khoản riêng (anh Việt 27/12/2026).

  1. Lấy mã QR thì đơn có số riêng, hai đơn hai số, lấy lại vẫn số cũ, hết số thì về tài khoản chung; số chỉ cấp lại khi
     đơn cũ xong hay bỏ quá hạn.
  2. Khách xoá nội dung: tiền vào đúng đơn theo số, một lần, kể cả khi hai đơn cùng số tiền; sai số tiền, tiền về trước
     lúc cấp, khoản đã có chủ, nội dung mang mã đơn khác thì không nối.
  3. Đơn trang bánh: cấp lúc đơn được nhận, biên nhận chỉ đọc.
  4. H10.5: nối theo số riêng rồi ghi sổ qua cửa cũ, sổ cân, phải thu đúng tổng đơn, tiền không tách ra tài khoản nào khác.

Dữ liệu giả, cách ly (H8 loại 15): danh sách số của ca, đơn và dòng sao kê của ca. Không đụng cấu hình thật. Không commit."""

from contextlib import ExitStack, contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, flt, now_datetime, today

from vagabond import cua_don as C
from vagabond import don_erp as E
from vagabond import hop_thu_don as D
from vagabond import noi_tien_don as N
from vagabond import tk_rieng as R
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _khach, _mau_thue
from vagabond.khung.kiem_that.thu_noi_tien_don_1124 import TK, _don, _don_web, _nen, _ve
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _sales_moi, _so_sach, nem

SO = ["VQRQKIEM1145A", "VQRQKIEM1145B"]


@contextmanager
def _nen_so(so=SO):
	with _nen() as ba, ExitStack() as st:
		st.enter_context(patch.object(R, "ds_so", lambda: list(so)))
		st.enter_context(patch("vagabond.thanh_toan.cfg", lambda: frappe._dict(pancake_shop_id="1145")))
		st.enter_context(patch("vagabond.thanh_toan.key", lambda *a: "THU"))
		yield ba


def _nd(stk, chu=""):
	return "%s  SEPAY00001 1  %s" % (stk[3:], chu)


def _so(ma):
	return frappe.db.get_value(C.DT, ma, "stk_rieng") or ""


def _cap(ma, phut=60):
	"""Cấp số rồi lùi giờ cấp, để khoản của ca (về 20 phút trước) nằm sau lúc cấp."""
	stk = khong_nem("cấp số", lambda: R.cap(ma))
	if stk:
		frappe.db.set_value(C.DT, ma, "stk_rieng_luc", add_to_date(now_datetime(), minutes=-phut), update_modified=False)
	return stk


def _quet(don, gd):
	return khong_nem("quét", lambda: N.quet_so_rieng(don, gd))


@ca("v1145 lấy mã QR: mỗi đơn một số riêng, lấy lại vẫn số cũ, hết số thì về tài khoản chung; đơn xong nghỉ 24 giờ, đơn bỏ 72 giờ mới cấp lại; không chứng từ")
def _cap_so():
	ma = _banh(114501)
	with _nen_so():
		a, b, c = _don(ma), _don(ma), _don(ma)

		def qr(d):
			khong_nem("mã QR", lambda: E.lay_qr(d))
			y = frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": d, "tinh_trang": "Cho thanh toan"}, fields=["stk_ao", "qr_text", "noi_dung_ck", "so_tien"], limit_page_length=1)[0]
			return y.stk_ao, y.stk_ao in y.qr_text, y.noi_dung_ck, flt(y.so_tien)
		la("hai đơn hai số", (qr(a), qr(b)), ((SO[0], True, a, 114501.0), (SO[1], True, b, 114501.0)))
		la("lấy lại vẫn số cũ", (qr(a)[0], R.cap(a), R.cua(a)), (SO[0],) * 3)
		la("hết số: tài khoản chung, đơn không bị chặn", (qr(c)[0], _so(c)), (TK["stk"], ""))
		frappe.db.set_value(C.DT, a, "stk_rieng_luc", add_to_date(now_datetime(), hours=-30), update_modified=False)
		la("đơn chưa trả, 30 giờ: giữ", R.cap(c), "")
		frappe.db.set_value(C.DT, a, "da_tra", 114501, update_modified=False)
		la("đơn vừa trả đủ: nghỉ", R.cap(c), "")
		frappe.db.set_value(C.DT, a, "modified", add_to_date(now_datetime(), hours=-25), update_modified=False)
		la("đơn trả đủ 25 giờ: cấp lại", R.cap(c), SO[0])
		la("đơn cũ thôi cầm số, đơn mới cầm", (R.cua(a), R.cua(c)), ("", SO[0]))
		frappe.db.set_value(C.DT, b, "stk_rieng_luc", add_to_date(now_datetime(), hours=-100), update_modified=False)
		la("đơn cũ xin lại: không nhận số khác dù còn số trống, mã QR cũ của khách vẫn chỉ về một số", (R.cap(a), _so(a)), ("", SO[0]))
		luc = {x: frappe.db.get_value(C.DT, x, "stk_rieng_luc") for x in (a, c)}
		for x, gio in ((a, 200), (c, 100)):
			frappe.db.set_value(C.DT, x, "stk_rieng_luc", add_to_date(now_datetime(), hours=-gio), update_modified=False)
		cu = frappe.db.get_value(C.DT, a, "stk_rieng_luc")
		la("đơn giữ số sau cũng hết hạn: đơn cũ vẫn không lấy lại, mốc cấp không đổi", (R.cap(a), frappe.db.get_value(C.DT, a, "stk_rieng_luc")), ("", cu))
		for x, l in luc.items():
			frappe.db.set_value(C.DT, x, "stk_rieng_luc", l, update_modified=False)
		with patch.object(R, "ds_so", lambda: [SO[1]]):
			la("bỏ số khỏi danh sách thì thôi dùng", R.cua(c), "")
		# Hai lượt lấy QR của cùng đơn: lượt sau đọc "chưa có số" trước khi lượt đầu ghi, rồi mới vào khoá.
		with patch.object(R, "cua", lambda m: ""):
			la("lượt sau giữ số lượt đầu vừa cấp", (R.cap(c), _so(c)), (SO[0], SO[0]))
		la("không chứng từ", [_so_sach(x) for x in (a, b, c)], [(0, 0, 0)] * 3)


@ca("v1145 khách xoá nội dung: tiền vào đúng đơn theo số dù hai đơn cùng số tiền, một lần, có vết, trang QR đóng; gỡ thì không nối lại")
def _noi():
	ma = _banh(114503)
	with _nen_so() as ba:
		a, b = _don(ma), _don(ma)
		_cap(a), _cap(b)
		yc = frappe.get_doc({"doctype": "Vagabond Yeu Cau TT", "ma_don": b, "ma_bam": frappe.generate_hash(length=16), "so_tien": 114503, "tinh_trang": "Cho thanh toan"}).insert(ignore_permissions=True)
		g = _ve(ba, 114503, _nd(SO[1]), phut=1)
		la("nối ngay, quét lại không nối nữa", (khong_nem("quét", lambda: N.quet([a, b], [g])), _quet([a, b], [g])), (1, 0))
		khong_nem("dò theo mã chạy sau", lambda: C.quet_tien([a, b]))
		la("đúng đơn b", (C.doc(a)["prepaid"], C.doc(b)["prepaid"], frappe.db.get_value(N.BT, g, N.O)), (0, 114503, b))
		la("trang QR", frappe.db.get_value("Vagabond Yeu Cau TT", yc.name, "tinh_trang"), "Da thanh toan")
		dung("có vết", "số tài khoản riêng" in " ".join(frappe.get_all("Comment", filters={"reference_doctype": C.DT, "reference_name": b}, pluck="content")))
		khong_nem("gỡ", lambda: N.go(b, g))
		la("gỡ rồi không nối lại", (_quet([a, b], [g]), C.doc(b)["prepaid"]), (0, 0))
		la("khoản khác vẫn nối được", (_quet([a, b], [_ve(ba, 114503, _nd(SO[1], a[:9]))]), C.doc(b)["prepaid"]), (1, 114503))
		la("không chứng từ", (_so_sach(a), _so_sach(b)), ((0, 0, 0), (0, 0, 0)))


@ca("v1145 KHÔNG được nối: sai số tiền, tiền về trước lúc cấp số, nội dung mang mã chứng từ khác, khoản đã có chủ, đơn đã huỷ, số không thuộc đơn nào; đã trả một phần thì nhận đúng phần còn thiếu")
def _khong():
	ma = _banh(114507)
	with _nen_so() as ba:
		a = _don(ma)
		_cap(a, phut=60)
		la("sai số tiền", _quet([a], [_ve(ba, 100000, _nd(SO[0]))]), 0)
		la("về trước lúc cấp số", _quet([a], [_ve(ba, 114507, _nd(SO[0]), phut=90)]), 0)
		la("mang mã bill", _quet([a], [_ve(ba, 114507, _nd(SO[0], "VGBAC345"))]), 0)
		la("số khác", _quet([a], [_ve(ba, 114507, _nd(SO[1]))]), 0)
		g = _ve(ba, 114507, _nd(SO[0]))
		with patch("vagabond.ung_truoc_don.chu_trong_khoa", lambda *k: {g: "phiếu khác"}):
			la("đã có chủ", _quet([a], [g]), 0)
		tt = frappe.db.get_value(C.DT, a, "trang_thai")
		frappe.db.set_value(C.DT, a, "trang_thai", sorted(C.t.DA_HUY)[0], update_modified=False)
		la("đơn đã huỷ", _quet([a], [g]), 0)
		frappe.db.set_value(C.DT, a, "trang_thai", tt, update_modified=False)
		la("đơn còn nguyên", C.doc(a)["prepaid"], 0)
		x = N._khoan_troi([g], so=SO)[0]
		frappe.db.set_value(C.DT, a, "da_tra", 14507, update_modified=False)
		la("số còn thiếu đổi giữa lúc chọn và lúc ghi", N._noi_so_rieng(a, x, [a]), 0)
		frappe.db.set_value(C.DT, a, "da_tra", 0, update_modified=False)
		la("hết vướng thì nối", (_quet([a], [g]), C.doc(a)["prepaid"]), (1, 114507))


@ca("v1145 số đã sang đơn khác: đơn cũ quá 10 ngày, đơn đã huỷ hay đã trả mà cùng số tiền thì máy không đoán; khác số tiền thì tiền trễ vẫn về đúng đơn cũ")
def _tra_tre():
	ma, m2 = _banh(114513), _banh(114517)
	with _nen_so(SO[:1]) as ba:
		a = _don(ma)
		_cap(a, phut=60 * 24 * 12)
		frappe.db.set_value(C.DT, a, "creation", add_to_date(now_datetime(), days=-12), update_modified=False)
		b = _don(ma)
		la("số sang đơn b", _cap(b), SO[0])
		g = _ve(ba, 114513, _nd(SO[0]))
		la("đơn cũ còn chờ cùng số tiền", _quet([a, b], [g]), 0)
		tt = frappe.db.get_value(C.DT, a, "trang_thai")
		frappe.db.set_value(C.DT, a, "trang_thai", sorted(C.t.DA_HUY)[0], update_modified=False)
		la("đơn cũ đã huỷ cùng số tiền", _quet([a, b], [g]), 0)
		frappe.db.set_value(C.DT, a, {"trang_thai": tt, "da_tra": 114513}, update_modified=False)
		la("đơn cũ đã trả đúng số tiền này", _quet([a, b], [g]), 0)
		# Đơn cũ đổi món còn số khác, nhưng mã QR đã gửi khách ghi đúng số tiền này.
		frappe.db.set_value(C.DT, a, {"da_tra": 0, "phai_tra": 100000}, update_modified=False)
		yc = frappe.get_doc({"doctype": "Vagabond Yeu Cau TT", "ma_don": a, "ma_bam": frappe.generate_hash(length=16), "so_tien": 114513, "tinh_trang": "Da huy"}).insert(ignore_permissions=True)
		la("mã QR cũ của đơn cũ mang đúng số tiền này", _quet([a, b], [g]), 0)
		frappe.db.set_value(yc.doctype, yc.name, "ma_don", "KT1145")
		w = _don_web(114513)
		frappe.db.set_value("Vagabond Don Web", w, "pancake_id", a)
		la("biên nhận trang bánh của đơn cũ ghi đúng số tiền này", _quet([a, b], [g]), 0)
		frappe.db.set_value("Vagabond Don Web", w, "pancake_id", "KT1145")
		la("cả hai còn nguyên", (frappe.db.get_value(N.BT, g, N.O) or "", C.doc(b)["prepaid"]), ("", 0))
		c = _don(m2)
		frappe.db.set_value(C.DT, c, {"stk_rieng": SO[0], "stk_rieng_luc": add_to_date(now_datetime(), days=-11),
			"creation": add_to_date(now_datetime(), days=-12)}, update_modified=False)
		la("khác số tiền: về đúng đơn cũ", (_quet([a, b, c], [_ve(ba, 114517, _nd(SO[0]))]), C.doc(c)["prepaid"], C.doc(b)["prepaid"]), (1, 114517, 0))
		la("hết vướng thì khoản đầu về đơn đang cầm số", (_quet([a, b, c], [g]), C.doc(b)["prepaid"]), (1, 114513))


@ca("v1145 đơn trang bánh: cấp số khi đơn được nhận và trả chuyển khoản; biên nhận chỉ đọc số, chưa có thì tài khoản chung; đơn trả thẻ không tốn số")
def _web():
	from vagabond import thanh_toan_web as tw

	ma = _banh(114511)
	with _nen_so() as ba:
		a, b = _don(ma), _don(ma)
		w = _don_web(114511)
		frappe.db.set_value("Vagabond Don Web", w, {"pancake_id": a, "trang_thai": "Da nhan"})
		with patch.object(tw, "_tk", lambda: dict(TK)):
			def ck():
				return khong_nem("biên nhận", lambda: tw.khoi_thanh_toan(tw._doc(w))).get("ck", {}).get("stk")
			la("chưa cấp: tài khoản chung, đọc không tự cấp", (ck(), _so(a)), (TK["stk"], ""))
			with patch.object(frappe.db, "commit", lambda *k, **m: None):
				R.cap_don_web({"trang_thai": "Da nhan", "thanh_toan": "card", "pancake_id": b})
				R.cap_don_web({"trang_thai": "Cho doi soat", "thanh_toan": "bank", "pancake_id": b})
				R.cap_don_web(frappe.get_doc("Vagabond Don Web", w))
			la("chỉ đơn chuyển khoản đã nhận có số", (_so(a), _so(b), ck()), (SO[0], "", SO[0]))
		frappe.db.set_value(C.DT, a, "stk_rieng_luc", add_to_date(now_datetime(), minutes=-60), update_modified=False)
		with patch.object(tw, "sau_thu"):
			la("nối", (_quet([a], [_ve(ba, 114511, _nd(SO[0]))]), C.doc(a)["prepaid"]), (1, 114511))
		la("biên nhận đã trả", tw._doc(w).vgb_tt_trang_thai, "Da thu")


@ca("v1145 H10.5 ghi sổ: chưa có tiền thì chặn; nối theo số riêng rồi ghi sổ qua cửa cũ, sổ cân, phải thu và doanh thu cộng thuế bằng tổng đơn")
def _ghi_so():
	from vagabond import ban_hang

	ma, ct, sales, khach = _banh(108000), nen.cong_ty(), _sales_moi(), _khach()

	def dong_bo(d):
		with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
				patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
			khong_nem("đồng bộ nháp", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
		return frappe.get_doc("Sales Invoice", frappe.db.get_value("Sales Invoice", {"custom_pancake_id": d}))
	with _nen_so() as ba, patch.object(D, "_sales_hop_le", lambda: {sales}):
		d = _don(ma, sales=sales)
		_cap(d)
		khong_nem("khách chốt", lambda: E.doi_trang_thai(d, 1))
		si = dong_bo(d)
		si.vgb_pt_thanh_toan = "Chuyển khoản"
		nem("chưa thấy tiền", lambda: ban_hang._soat_sepay(si))
		la("nối", _quet([d], [_ve(ba, 108000, _nd(SO[0]))]), 1)
		si = dong_bo(d)
		with patch.object(ban_hang, "_tu_xuat_hddt", side_effect=AssertionError("Ca kiểm không phát hành")):
			la("ghi sổ qua cửa cũ", ban_hang._ghi_so_mot_don(si, cho_xuat=False), (1, 0, ""))
		gl = frappe.get_all("GL Entry", filters={"voucher_no": si.name, "is_cancelled": 0}, fields=["account", "debit", "credit", "party_type"])
		la("sổ cân", round(sum(flt(x.debit) - flt(x.credit) for x in gl), 2), 0)
		la("phải thu khách", sum(flt(x.debit) for x in gl if x.party_type == "Customer"), 108000.0)
		la("doanh thu và thuế", sum(flt(x.credit) for x in gl if frappe.db.get_value("Account", x.account, "account_type") == "Tax"
			or frappe.db.get_value("Account", x.account, "root_type") == "Income"), 108000.0)
