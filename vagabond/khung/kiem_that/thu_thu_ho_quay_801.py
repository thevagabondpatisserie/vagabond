"""v801: quầy thu hộ tiền đơn web cho Sales, chạy trên ERPNext thật.

Dựng một đơn web giả (khách chọn thẻ ATM trên web nhưng trả tại quầy) bằng
`don_web.tao_ban_ghi`, một quầy giả KT801-... có ca mở thật (`ca_quay.mo_ca`).
Gọi ĐÚNG cửa của màn quầy `thu_ho_quay.thu` rồi đọc lại:
- Don Web có các ô thu hộ thật (Custom Field có cột), bấm lần hai bị chặn;
- ca quầy (`_doanh_thu_he_thong`) cộng khoản thu vào két đúng một lần;
- hoá đơn Sales của đơn mang phương thức Tiền mặt (qua `ban_hang._pt_don_web`),
  qua `_chuan_bi_ghi_so` và GHI SỔ thật, sổ cái cân, Nợ đúng tài khoản tiền mặt
  của Mode of Payment, đúng số tiền;
- ca Sales thấy hoá đơn đó ở dòng "Quầy thu hộ", ngoài két;
- quản lý gỡ khoản thu (ca còn mở, hoá đơn chưa ghi sổ) thì đơn về chưa thu.
Mọi bản ghi do ca tạo nằm trong điểm lưu. Ca KHÔNG đọc đơn web thật (Codex #756):
mọi câu đọc lọc theo quầy giả hoặc mã Pancake giả của ca; một đơn giả đối chứng
(quầy giả khác đã thu hộ) phải giữ nguyên và không lọt vào số của ca. Tin Zalo bị
cờ kiểm thật chặn.
"""
import json
from unittest.mock import patch

import frappe
from frappe.utils import flt, now_datetime

from vagabond import ban_hang, ca_quay, don_web
from vagabond import thu_ho_quay as thq
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon, _nen

PT_GIA = [
	{"ten": "Tiền mặt", "quay": 1, "online": 1, "tien_ve": "ngay"},
	{"ten": "Chuyển khoản", "quay": 1, "online": 1, "tien_ve": "ngay"},
	{"ten": "OnePay", "quay": 0, "online": 1, "tien_ve": "sau"},
]


def _don_web(tien, ma_pc):
	snap = {"mon": [], "nguoi_dat": {"ho_ten": "Khách kiểm 801", "dien_thoai": "0909800800"},
		"thanh_toan": "atm", "phi": {"trang_thai": "tu_lay", "phi_khach": 0}, "gioi_thieu_sdt": ""}
	b = don_web.tao_ban_ghi("KiemThat801" + frappe.generate_hash(length=16), {
		"ho_ten": "Khách kiểm 801", "dien_thoai": "0909800800", "ngay_nhan": now_datetime(), "tu_lay": 1,
		"thanh_toan": "atm", "tien_banh": tien, "phi_khach": 0, "phi_ahamove": 0, "tiem_chiu_phi": 0,
		"mien_phi_giao": 0, "trang_thai_phi": "tu_lay", "khoa_chong_trung": "kt801" + frappe.generate_hash(length=20),
		"snapshot": json.dumps(snap, ensure_ascii=False)})
	_DA_TAO.append((b.doctype, b.name))
	frappe.db.set_value(don_web.DOCTYPE, b.name, {"trang_thai": "Da nhan", "pancake_display_id": ma_pc}, update_modified=False)
	return b.name


def _doi_chung(ma_pc):
	"""Đơn web GIẢ đối chứng (Codex #756): một quầy giả khác đã thu hộ trước ca. Ca
	không đọc đơn thật nào; chứng minh các câu đọc của ca chỉ chạm đúng bản ghi
	của ca bằng cách đối chứng này phải giữ nguyên, và không lọt vào số của ca."""
	ten = _don_web(123000, ma_pc)
	frappe.db.set_value(thq.DT, ten, {thq.O_QUAY: "KTDC-" + frappe.generate_hash(length=6).upper(), thq.O_PT: "Tiền mặt",
		thq.O_SO: 123000, thq.O_LUC: now_datetime()}, update_modified=False)
	return ten


def _anh(ten):
	return frappe.db.get_value(thq.DT, ten, list(thq.O_THU) + [thq.O_NK], as_dict=True)


@ca("v801 quầy thu hộ đơn web: ghi Don Web một lần, ca quầy cộng vào két, hoá đơn Sales mang Tiền mặt và GHI SỔ đúng tài khoản, ca Sales dời ra ngoài két, quản lý gỡ được")
def _vong_doi():
	cty, tk, _mau = _nen()
	diem = "KT801-" + frappe.generate_hash(length=6).upper()
	tien = 704000
	ma_pc = "KT801" + frappe.generate_hash(length=8).upper()
	ten = _don_web(tien, ma_pc)
	dc = _doi_chung("KT801DC" + frappe.generate_hash(length=6).upper())
	dc_truoc = _anh(dc)
	with patch.object(thq, "_cac_diem", return_value=[{"ma": diem, "ten": "Quầy kiểm 801"}]), \
		patch.object(thq, "_ds_pt", return_value=PT_GIA), \
		patch.object(ban_hang, "_loc_diem_ban", side_effect=lambda q: {"name": ["in", ["khong-co"]]}), \
		patch.object(ca_quay, "_co_quay", return_value=True):
		try:
			thq.thu(ten, diem, "Tiền mặt", tien)
		except frappe.ValidationError as e:
			dung("quầy chưa mở ca thì chặn, nhắc mở ca", "mở ca" in str(e))
		else:
			dung("quầy chưa mở ca phải bị chặn", False)
		mo = ca_quay.mo_ca(diem, tien_le_dau_ca=0)
		_DA_TAO.append((ca_quay.CA, mo["ma"]))
		mo_luc = frappe.db.get_value(ca_quay.CA, mo["ma"], "mo_luc")
		ra = khong_nem("quầy thu tiền mặt", lambda: thq.thu(ten, diem, "Tiền mặt", tien))
		la("trả đúng số đã thu", (ra or {}).get("so"), float(tien))
		d = frappe.db.get_value(thq.DT, ten, list(thq.O_THU), as_dict=True)
		la("Don Web ghi quầy, cách, số", (d[thq.O_QUAY], d[thq.O_PT], flt(d[thq.O_SO])), (diem, "Tiền mặt", float(tien)))
		dung("có giờ thu và người thu", bool(d[thq.O_LUC]) and bool(d[thq.O_BOI]))
		try:
			thq.thu(ten, diem, "Tiền mặt", tien)
		except frappe.ValidationError:
			pass
		else:
			dung("bấm lần hai phải bị chặn", False)
		la("bấm lần hai không cộng thêm", flt(frappe.db.get_value(thq.DT, ten, thq.O_SO)), float(tien))

		pt_ca = ca_quay._doanh_thu_he_thong(diem, mo_luc, now_datetime())
		pt_ca = pt_ca[0] if isinstance(pt_ca, tuple) else pt_ca
		la("ca quầy cộng khoản thu hộ vào Tiền mặt đúng một lần", flt((pt_ca or {}).get("Tiền mặt")), float(tien))

	pt, ma_tc = ban_hang._pt_don_web("", ma_pc)
	la("hoá đơn Sales lấy phương thức quầy thu", pt, "Tiền mặt")
	from vagabond import diem_ban
	cac_diem = diem_ban.diem_cua_nguon("GrabFood")
	quay_hd = next((m for m in cac_diem if not diem_ban.theo_ma(m)["quay"]), cac_diem[0])
	with patch.object(ban_hang, "_cong_ty", return_value=cty):
		hd = khong_nem("lập hoá đơn Sales nháp", lambda: ban_hang.tao_don_tay(nguon="GrabFood", quay=quay_hd, ma_don="KT801-" + frappe.generate_hash(length=8),
			items=[dict(item_code=_mon(tk), qty=1, rate=tien)], tam_tinh=1))
	if not hd:
		return
	_DA_TAO.append(("Sales Invoice", hd["name"]))
	si = frappe.get_doc("Sales Invoice", hd["name"])
	si.vgb_tam_tinh = 0
	si.custom_nguon = "Pancake"
	si.vgb_quay = ""
	si.custom_pancake_display_id = ma_pc
	si.vgb_pt_thanh_toan = pt
	si.vgb_ma_tham_chieu = ma_tc
	si.save(ignore_permissions=True)
	si.reload()
	tach = {"Tiền mặt": flt(si.grand_total)}
	ra_sales = thq.cua_hoa_don([{"name": si.name, "custom_pancake_display_id": ma_pc}])
	la("ca Sales nhận ra hoá đơn đã được quầy thu hộ", ra_sales.get(si.name), ("Tiền mặt", float(tien)))
	pq, sq = ra_sales[si.name]
	moi = dict(tach)
	thq.chuyen_khoi_ket(moi, dict(tach), pq, sq)
	la("ca Sales dời khoản đó ra dòng Quầy thu hộ, ngoài két", (flt(moi.get("Tiền mặt")), flt(moi.get(thq.PT_NGOAI_KET))),
		(round(flt(si.grand_total) - tien), float(tien)))
	dung("Quầy thu hộ nằm trong nhóm ngoài két", thq.PT_NGOAI_KET in ca_quay._ngoai_ket())

	khong_nem("chuẩn bị ghi sổ", lambda: ban_hang._chuan_bi_ghi_so(si))
	khong_nem("ghi sổ hoá đơn", lambda: si.submit())
	si.reload()
	la("hoá đơn đã ghi sổ, phương thức Tiền mặt", (si.docstatus, si.vgb_pt_thanh_toan), (1, "Tiền mặt"))
	la("màn thu và cửa thu nhận ra hoá đơn đã ghi sổ theo số hoá đơn", thq._don_da_ghi_so({"a": {"sales_invoice": si.name}, "b": {"sales_invoice": "KHONG-CO"}, "c": {}}), {"a"})
	gl = frappe.get_all("GL Entry", filters={"voucher_type": "Sales Invoice", "voucher_no": si.name, "is_cancelled": 0},
		fields=["account", "debit", "credit"], limit_page_length=0)
	dung("có sổ cái", len(gl) >= 2)
	la("sổ cái cân", round(sum(flt(r.debit) for r in gl) - sum(flt(r.credit) for r in gl)), 0)
	tk_tm = frappe.db.get_value("Mode of Payment Account", {"parent": "Tiền mặt", "company": cty}, "default_account")
	if tk_tm:
		la("Nợ tài khoản tiền mặt đúng số khách trả", round(sum(flt(r.debit) for r in gl if r.account == tk_tm)), round(flt(si.grand_total)))

	frappe.db.set_value(thq.DT, ten, "sales_invoice", "", update_modified=False)
	with patch.object(thq, "_hd_da_ghi_so", return_value=True):
		try:
			thq.huy(ten, "bấm nhầm đơn")
		except frappe.ValidationError as e:
			dung("hoá đơn đã ghi sổ thì không gỡ, báo kế toán", "kế toán" in str(e))
		else:
			dung("hoá đơn đã ghi sổ phải chặn gỡ", False)
	with patch.object(thq, "_hd_da_ghi_so", return_value=False):
		khong_nem("quản lý gỡ khoản thu bấm nhầm", lambda: thq.huy(ten, "bấm nhầm đơn"))
	r = frappe.db.get_value(thq.DT, ten, thq.F_DOC, as_dict=True)
	la("đơn về chưa thu", (thq.trang_thai(r), flt(r.get(thq.O_SO))), (thq.TT_CHUA, 0.0))
	nk = thq.doc_nhat_ky(r.get(thq.O_NK))
	la("nhật ký giữ cả lần thu và lần gỡ", [x.get("viec") for x in nk], ["thu", "huy"])
	la("đơn đối chứng (quầy khác) giữ nguyên", _anh(dc), dc_truoc)
