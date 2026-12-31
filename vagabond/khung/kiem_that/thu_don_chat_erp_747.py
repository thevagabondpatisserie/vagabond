"""v747 ca TÍCH HỢP: đơn chat tư vấn lên thẳng ERP (phiếu đặt mã CHT).

Đi đúng cửa của app trên ERPNext thật:
  1. `don_chat_erp.lap_phieu_dat`: Sales Order đã ghi sổ, hai dòng món + dòng phí
     giao, giảm giá trên tổng, mẫu thuế đã gồm giá; tổng bằng tổng thẻ Tạo đơn
     (hop_thu_thuan.tinh_tong); chưa có bút toán; gọi lại cùng bản nháp trả đúng
     phiếu cũ (khoá duy nhất vgb_cht_nhap).
  2. `yeu_cau_qr`: xin tài khoản ảo SePay theo đơn (lời gọi SePay được thay bằng
     bản giả trong ca), yêu cầu thanh toán mang chuỗi VietQR đúng số tiền, đúng
     tài khoản ảo và mã CHT; gọi lại cùng số tiền dùng lại yêu cầu cũ, không xin
     SePay lần hai.
  3. Dòng sao kê THẬT: chuyển thiếu không lập phiếu; dòng tiền vào tài khoản ảo
     chỉ mang mã ở ô vgb_ma_sepay (nội dung khách gõ không có mã) thì
     `khop_don` lập MỘT phiếu thu NHÁP trỏ phiếu đặt, chiếm dòng sao kê; chạy lại
     không lập đôi; trang QR thành Đã thanh toán; hết phải thu thì không gửi QR nữa.
  4. Phiếu đặt Tiền mặt: `khop_don` không đụng sao kê.

Dữ liệu giả, cách ly (H8 loại 15): khách, món, mẫu thuế KHÔNG mặc định, tài
khoản nhận tiền giả đều của riêng ca; `quet` chỉ chạy trên phiếu của ca
(chi_phieu). Không sửa Accounts Settings hay mẫu thuế mặc định của site. Mọi
chứng từ nằm trong điểm lưu và lùi lại (nen.py), không gửi gì ra ngoài.
"""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import don_chat_erp as dce
from vagabond import hop_thu_thuan as t
from vagabond.hang_tang_so_cai import tai_khoan
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi

VA_GIA = "963NQD747"


def _sepay_gia(goi):
	"""Thay lời gọi SePay tạo tài khoản ảo: ghi lại mã đơn đã xin, trả đúng dạng
	phản hồi tài liệu API v2. Không gửi gì ra ngoài."""
	def tao(ba, ma_sepay, so_tien):
		goi.append((ba, ma_sepay, int(so_tien)))
		return 200, {"status": "success", "data": {"id": "kt747-%d" % len(goi), "order_code": ma_sepay,
			"va_number": VA_GIA + str(len(goi)), "va_holder_name": "CONG TY KIEM 747", "amount": int(so_tien),
			"status": "Pending", "bank_name": "Shinhan Bank", "expired_at": str(add_days(today(), 3)) + " 00:00:00"}}
	return tao


def _sao_ke(ba, tien, noi_dung, ma_sepay=""):
	"""Dòng sao kê của RIÊNG ca, trên tài khoản ngân hàng của ca. Không khai vào
	bản đồ SePay thật (Codex #683, loại 15): bộ khớp được cho phép tài khoản của ca
	bằng _cho_phep. ma_sepay: tiền vào tài khoản ảo, nội dung khách gõ KHÔNG mang
	mã, mã đơn nằm ở vgb_ma_sepay (webhook SePay ghi từ trường code)."""
	ref = "FTKT747" + frappe.generate_hash(length=10)
	g = _luu(frappe.get_doc({"doctype": "Bank Transaction", "date": today(), "bank_account": ba,
		"deposit": tien, "withdrawal": 0, "currency": "VND", "description": noi_dung,
		"reference_number": ref, "transaction_id": ref, "vgb_ma_sepay": ma_sepay}))
	g.submit()
	return g


def _cho_phep(ba):
	"""Bộ khớp chỉ được gắn tiền ở tài khoản của ca, không đọc hay sửa cấu hình SePay thật."""
	return patch("vagabond.doi_soat_sepay.tai_khoan_duoc_khop", lambda: {ba})


def _mop_ck():
	"""Phương thức Chuyển khoản: chỉ TẠO MỚI khi site chưa có, không sửa bản ghi thật."""
	if not frappe.db.exists("Mode of Payment", dce.PT_CK):
		_luu(frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": dce.PT_CK, "type": "Bank"}))


def _cau_hinh_that():
	"""Ảnh chụp cấu hình thanh toán thật mà ca không được đổi."""
	mop = frappe.db.sql("""select parent, company, default_account from `tabMode of Payment Account`
		order by parent, company, default_account""")
	sp = frappe.db.sql("""select field, value from `tabSingles` where doctype='SePay Settings' order by field""")
	return (mop, sp)


def _luu(d):
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append((d.doctype, d.name))
	return d


def _khach():
	return _luu(frappe.get_doc({"doctype": "Customer", "customer_name": "Khách kiểm 747 " + frappe.generate_hash(length=6),
		"customer_type": "Individual", "customer_group": frappe.db.get_value("Customer Group", {"is_group": 0, "name": ["not like", "%sỉ%"]}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})).name


def _mau_thue(ct):
	"""Mẫu thuế riêng của ca, không mặc định: thay cho nap_mau_thue (đọc mẫu mặc định của site)."""
	tk = tai_khoan(ct, "33311", "Liability")
	mau = _luu(frappe.get_doc(dict(doctype="Sales Taxes and Charges Template", title="KIEM747-" + frappe.generate_hash(length=8),
		company=ct, is_default=0, taxes=[dict(charge_type="On Net Total", account_head=tk, description="VAT đã gồm giá",
		rate=8, included_in_print_rate=1)])))

	def nap(doc):
		doc.taxes_and_charges = mau.name
		doc.set("taxes", [])
		doc.append("taxes", dict(charge_type="On Net Total", account_head=tk, description="VAT đã gồm giá", rate=8,
			included_in_print_rate=1))
	return nap


def _ban_nhap(ma, tt="chuyen_khoan"):
	return {"ten": "Khách Kiểm", "sdt": "0900000747", "nguoi_nhan_la_nguoi_dat": 1, "tai_quay": 0,
		"dia_chi": "12 Đường Thử, Phường Kiểm", "cua_hang": "KT747", "ngay": str(add_days(today(), 3)), "khung_gio": "13h - 15h",
		"thanh_toan": tt, "sales": "Administrator", "mon": [{"ma": ma, "sl": 2, "gia": 27000}], "phi_giao": 30000,
		"mien_phi": 0, "giam": 4000, "ly_do_giam": "Khách quen", "the": [],
		"loi_chuc": "Chúc mừng sinh nhật kiểm 747"}


def _ma_ca():
	"""Không gian mã RIÊNG của ca (Codex #683 vòng 2, loại 15): tháng 00 không bao giờ
	là mã thật, nên ca không đọc, không khoá phiếu đặt CHT thật, và dò sao kê theo
	mã của ca không chạm dòng sao kê thật. Thay cho don_chat_erp._ma_moi."""
	import secrets

	for _ in range(50):
		ma = "CHT0000D%04d" % secrets.randbelow(10000)
		if not frappe.db.exists("Sales Order", {"vgb_cht_ma": ma}):
			return ma
	raise AssertionError("không sinh được mã riêng của ca")


def _lap(ma_nhap, p, khach, nap, phi):
	"""Lập phiếu đặt qua đúng cửa của app; mã đơn và món phí giao là của riêng ca."""
	with patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", nap), patch.object(dce, "_ma_moi", _ma_ca), \
			patch("vagabond.ban_hang._item_phi_giao", lambda: phi):
		so = khong_nem("lập phiếu đặt", lambda: dce.lap_phieu_dat(ma_nhap, p, khach, "Sales Kiểm", "Facebook", {"nhan": "Điểm kiểm"}))
	if so:
		nen._DA_TAO.append(("Sales Order", so.name))
		so.reload()
	return so


@ca("v747 đơn chat lên thẳng ERP: phiếu đặt CHT đúng tổng thẻ Tạo đơn, chưa bút toán, một nháp một phiếu; QR mã CHT đúng số; sao kê đủ thì một phiếu thu nháp, chạy lại không lập đôi; tiền mặt không khớp sao kê")
def _vong_doi():
	truoc = _cau_hinh_that()
	ct = nen.cong_ty()
	_mop_ck()
	ma = _mon(None)
	phi = _mon(None)
	nap = _mau_thue(ct)
	khach = _khach()
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name
	nhap = "KT747-" + frappe.generate_hash(length=12)
	p = _ban_nhap(ma)
	so = _lap(nhap, p, khach, nap, phi)
	if not so:
		return
	mong = t.tinh_tong(p["mon"], p["phi_giao"], p["mien_phi"], p["giam"], 0)["tong"]
	la("tổng phiếu đặt = tổng thẻ Tạo đơn", (so.docstatus, flt(so.rounded_total) or flt(so.grand_total)), (1, float(mong)))
	dung("mã CHT đúng dạng, trong không gian mã riêng của ca", bool(dce.RE_MA.fullmatch(so.vgb_cht_ma or ""))
		and so.vgb_cht_ma.startswith("CHT0000D"))
	la("dòng phí giao là món của ca", [d.item_code for d in so.items][-1], phi)
	la("ô phiếu đặt", (so.vgb_cht_tt, so.vgb_cht_diem, so.vgb_cht_khung, so.customer, str(so.delivery_date), so.vgb_cht_loi_chuc),
		(dce.PT_CK, "KT747", "13h - 15h", khach, p["ngay"], "Chúc mừng sinh nhật kiểm 747"))
	la("dòng: hai món + phí giao", [(d.item_code, flt(d.qty), flt(d.rate)) for d in so.items][-1][2], 30000.0)
	la("chưa có bút toán", frappe.db.count("GL Entry", {"voucher_no": so.name}), 0)
	lai = _lap(nhap, p, khach, nap, phi)
	la("cùng bản nháp trả đúng phiếu cũ", (lai.name if lai else None, frappe.db.count("Sales Order", {"vgb_cht_nhap": nhap})),
		(so.name, 1))

	goi = []
	with patch.object(dce, "_tk_va", lambda: "ba-kiem-747"), patch.object(dce, "_tao_don_sepay", _sepay_gia(goi)):
		yc = khong_nem("yêu cầu QR", lambda: dce.yeu_cau_qr(so.name, p["sdt"], p["ten"]))
		yc2 = khong_nem("yêu cầu QR lần hai", lambda: dce.yeu_cau_qr(so.name, p["sdt"], p["ten"]))
	if not yc:
		return
	nen._DA_TAO.append((yc.doctype, yc.name))
	la("QR tài khoản ảo đúng số tiền, nội dung mã CHT, dùng lại yêu cầu cũ, chỉ xin SePay một lần",
		(int(flt(yc.so_tien)), yc.noi_dung_ck, ("54%02d%d" % (len(str(mong)), mong)) in yc.qr_text, so.vgb_cht_ma in yc.qr_text,
		yc.stk_ao in yc.qr_text, yc.vgb_sepay_don, yc2.name if yc2 else None, goi),
		(mong, so.vgb_cht_ma, True, True, True, so.vgb_cht_ma, yc.name, [("ba-kiem-747", so.vgb_cht_ma, mong)]))

	_sao_ke(ba, mong - 10000, "MBVCB.%s chuyen thieu" % so.vgb_cht_ma)
	with _cho_phep(ba):
		la("chuyển thiếu không lập phiếu", khong_nem("khớp thiếu", lambda: dce.khop_don(so.name)), 0)
	# Tiền vào tài khoản ảo: nội dung khách gõ đã sửa mất mã, mã nằm ở vgb_ma_sepay.
	g = _sao_ke(ba, mong, "MBVCB.chuyen tien banh sinh nhat", so.vgb_cht_ma)
	with _cho_phep(ba):
		khong_nem("nhịp quét chỉ phiếu của ca", lambda: dce.quet(chi_phieu=[so.name]))
		la("chạy lại không lập đôi", khong_nem("khớp lại", lambda: dce.khop_don(so.name)), 0)
	pe = frappe.get_all("Payment Entry", filters={"vgb_phieu_dat": so.name, "docstatus": ["<", 2]},
		fields=["name", "docstatus", "paid_amount", "vgb_gd_tkr", "mode_of_payment"])
	for x in pe:
		nen._DA_TAO.append(("Payment Entry", x.name))
	la("một phiếu thu NHÁP chiếm đúng dòng sao kê", [(x.docstatus, flt(x.paid_amount), x.vgb_gd_tkr, x.mode_of_payment) for x in pe],
		[(0, float(mong), g.name, dce.PT_CK)])
	from vagabond import doi_soat_sepay as dss
	dung("dòng sao kê có chủ trong sổ chung", g.name in dss.chu_cua_giao_dich([g.name]))
	la("trang QR đã thanh toán", frappe.db.get_value(dce.YC, yc.name, "tinh_trang"), "Da thanh toan")
	tt = dce.tom_tat(so.name)
	la("tiền của đơn", (tt["da_chuyen"], tt["da_ghi_so"], tt["phieu_nhap"], tt["con_lai"]), (mong, 0, 1, 0.0))
	try:
		with patch.object(dce, "_tk_va", lambda: "ba-kiem-747"), patch.object(dce, "_tao_don_sepay", _sepay_gia(goi)):
			dce.yeu_cau_qr(so.name, p["sdt"], p["ten"])
	except frappe.ValidationError as e:
		dung("đủ tiền thì không gửi QR nữa", "đủ tiền" in str(e))
	else:
		dung("phải chặn gửi QR khi đã đủ tiền", False)

	p2 = _ban_nhap(ma, "tien_mat")
	so2 = _lap("KT747-" + frappe.generate_hash(length=12), p2, khach, nap, phi)
	if so2:
		_sao_ke(ba, mong, "MBVCB.%s tien mat" % so2.vgb_cht_ma)
		with _cho_phep(ba):
			la("phiếu Tiền mặt không khớp sao kê", (so2.vgb_cht_tt, khong_nem("khớp tiền mặt", lambda: dce.khop_don(so2.name))), (dce.PT_TM, 0))
	la("cấu hình thanh toán thật và SePay Settings giữ nguyên", _cau_hinh_that(), truoc)
