"""v806 (#761): cà thẻ tại quầy (POS) cho bill còn nợ, chạy trên ERPNext thật.

Dựng hoá đơn GIẢ đã ghi sổ 500.000 cho một khách giả, khách đã trả 200.000 (một
phiếu thu thật qua lõi `thu_tien.ghi_thu_tien`), còn nợ 300.000. Một quầy giả
KT806-... có ca mở thật (`ca_quay.mo_ca`). Gọi ĐÚNG cửa của màn quầy
`thu_no_quay.thu` rồi đọc lại:
- một Payment Entry ĐÃ GHI SỔ, hình thức thẻ, Nợ tài khoản thẻ, Có phải thu đúng
  khách, trỏ đúng hoá đơn, ngày thu hôm nay, khoá chống trùng mang mã chuẩn chi;
- hoá đơn hết nợ (sổ cái và số còn nợ của màn), tờ hoá đơn không đổi, không có
  hoá đơn, sổ kho hay bút toán nào khác; hoá đơn đối chứng giữ nguyên;
- bấm lại, kiểm lại sau mất phản hồi: không lập thêm, sổ cái không ghi thêm;
- cùng mã chuẩn chi cho hoá đơn khác bị chặn;
- ca quầy cộng đúng một lần vào dòng hình thức thẻ, không vào tiền mặt;
- đối soát thẻ thấy đúng một ứng viên của hoá đơn, theo ngày thu và mã chuẩn chi.
Các ca biên: chưa mở ca, sai máy thẻ (OnePay), quá số nợ, máy chưa báo thành công,
màn cũ, thu một phần rồi thu nốt, hai máy cùng thu một tờ, chưa khai tài khoản,
sai quyền, hoá đơn đang trong phiếu đòi nợ.

Cách ly (H8 loại 15): tài khoản tiền của hình thức thẻ được THAY trong ca bằng tài
khoản giả tạo trong điểm lưu (patch `thu_tien.tk_tien_thu`), không ghi vào Mode of
Payment thật; hình thức thẻ chỉ TẠO MỚI khi site chưa có. Quầy, khách, hoá đơn, mã
chuẩn chi đều là của ca. Mọi chứng từ nằm trong điểm lưu và lùi lại.
"""
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import flt, now_datetime, nowdate

from vagabond import ban_hang, ca_quay
from vagabond import thu_no_quay as q
from vagabond import thu_tien as tt
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen
from vagabond.khung.kiem_that.thu_gom_phap_nhan_576 import _hd, _khach, _phieu
from vagabond.khung.kiem_that.thu_tai_chinh_626 import _tk

SH = "Thẻ - ShinhanBank"
PT_GIA = [
	{"ten": "Tiền mặt", "quay": 1, "online": 1, "tien_ve": "ngay"},
	{"ten": SH, "quay": 1, "online": 1, "tien_ve": "ngay", "mau": r"^[A-Z0-9]{6}$", "loi": "Mã chuẩn chi 6 ký tự."},
	{"ten": "OnePay", "quay": 1, "online": 1, "tien_ve": "ngay"},
]
BANG = "vgb_thanh_toan_nhieu"


def _dong(si, ds):
	"""Dòng thanh toán của hoá đơn giả (đã thu bao nhiêu, nợ bao nhiêu), ghi thẳng
	như hook lưu đơn ghi: phép tính còn nợ của thu_tien đọc từ đây."""
	for i, (pt, so) in enumerate(ds):
		frappe.get_doc({"doctype": "Vagabond Dong Thanh Toan", "parent": si, "parenttype": "Sales Invoice",
			"parentfield": BANG, "idx": 50 + i, "pt": pt, "so_tien": so}).db_insert()


def _pe_cua(si):
	return frappe.get_all("Payment Entry Reference", filters={"reference_doctype": "Sales Invoice", "reference_name": si,
		"docstatus": ["<", 2]}, pluck="parent", limit_page_length=0)


def _gl(pe_ds):
	if not pe_ds:
		return []
	return sorted((r.account, flt(r.debit), flt(r.credit), r.party or "") for r in frappe.get_all("GL Entry",
		filters={"voucher_type": "Payment Entry", "voucher_no": ["in", pe_ds], "is_cancelled": 0},
		fields=["account", "debit", "credit", "party"], limit_page_length=0))


def _anh_hd(si):
	return frappe.db.get_value("Sales Invoice", si, ["docstatus", "grand_total", "vgb_pt_thanh_toan", "customer",
		"posting_date", "is_return"], as_dict=True)


class _Nen(object):
	pass


def _dung_nen(tong=500000, da_tra=200000, tong_dc=400000):
	n = _Nen()
	n.cty, tk_thue, _mau = _nen()
	n.kh = _khach("Thu no 806")
	n.si = _hd(tk_thue, n.cty, tong, n.kh)
	n.dc = _hd(tk_thue, n.cty, tong_dc, n.kh)
	_dong(n.si.name, [("Chuyển khoản", da_tra), ("Công nợ", tong - da_tra)] if da_tra else [("Công nợ", tong)])
	_dong(n.dc.name, [("Công nợ", tong_dc)])
	n.tk_the = _tk(n.cty, "1314", "Asset")
	n.tk_ck = _tk(n.cty, "1388", "Asset")  # không để loại Bank: hook bắt UNC chặn phiếu qua TK ngân hàng
	if not frappe.db.exists("Mode of Payment", SH):
		d = frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": SH, "type": "Bank"})
		d.insert(ignore_permissions=True)
		_DA_TAO.append((d.doctype, d.name))
	n.diem = "KT806-" + frappe.generate_hash(length=6).upper()
	n.ma = "K8" + frappe.generate_hash(length=4).upper()
	n.ma = "".join(c for c in n.ma if c.isalnum())[:6].ljust(6, "0")
	return n


@contextmanager
def _canh(n, tk_the=True):
	"""Thay cấu hình thật bằng cấu hình của ca, trong điểm lưu."""
	goc_tk = tt.tk_tien_thu

	def tk(cty, pt):
		if cty != n.cty:
			return goc_tk(cty, pt)
		if pt == SH:
			return (n.tk_the, None) if tk_the else (None, None)
		return (n.tk_ck, None)
	with patch.object(tt, "tk_tien_thu", tk), patch.object(q, "_cac_quay", return_value={n.diem}), \
		patch.object(q, "_ds_pt", return_value=PT_GIA), patch.object(q, "_cong_ty", return_value=n.cty), \
		patch.object(ban_hang, "_loc_diem_ban", side_effect=lambda x: {"name": ["in", ["khong-co"]]}), \
		patch.object(ca_quay, "_co_quay", return_value=True):
		yield


def _da_tra_truoc(n, so=200000):
	"""Khách đã trả trước một phần bằng chuyển khoản: một phiếu thu thật của lõi."""
	ra = khong_nem("ghi phần khách đã trả", lambda: tt.ghi_thu_tien(n.si.name, [{"pt": "Chuyển khoản", "so_tien": so}],
		nguon="kt806-truoc"))
	for x in ra or []:
		_DA_TAO.append(("Payment Entry", x))
	return ra


def _thu(n, so, con_bao, ma=None, pt=SH, may_ok=1, si=None):
	return q.thu(si or n.si.name, n.diem, pt, so, con_bao, ma or n.ma, may_ok)


def _chan(nhan, ham, chu):
	try:
		ham()
	except frappe.ValidationError as e:
		dung("%s: câu chặn có \"%s\" (được: %s)" % (nhan, chu, str(e)[:160]), chu in str(e))
	else:
		dung("%s phải bị chặn" % nhan, False)


def _mo_ca(n):
	mo = ca_quay.mo_ca(n.diem, tien_le_dau_ca=0)
	_DA_TAO.append((ca_quay.CA, mo["ma"]))
	return frappe.db.get_value(ca_quay.CA, mo["ma"], "mo_luc")


@ca("v806 bill 500.000 đã thu 200.000: cà thẻ tại quầy 300.000 thì MỘT phiếu thu ghi sổ Nợ tài khoản thẻ Có phải thu đúng khách, hoá đơn hết nợ, tờ hoá đơn và hoá đơn khác không đổi, bấm lại không ghi thêm, ca quầy cộng vào dòng thẻ, đối soát thấy đúng một ứng viên")
def _vong_doi():
	n = _dung_nen()
	with _canh(n):
		_da_tra_truoc(n)
		n.si.reload()
		la("trước khi cà: sổ cái còn 300.000", flt(n.si.outstanding_amount), 300000.0)
		tom = tt.tom_tat_thu(n.si.name)
		la("trước khi cà: màn thấy tổng, đã thu, còn nợ", (tom["tong_don"], tom["da_thu"], tom["con_no"]),
			(500000.0, 200000.0, 300000.0))
		anh_truoc, dc_truoc = _anh_hd(n.si.name), _anh_hd(n.dc.name)
		dc_no_truoc = flt(frappe.db.get_value("Sales Invoice", n.dc.name, "outstanding_amount"))
		pe_truoc = _pe_cua(n.si.name)
		so_si_khach = frappe.db.count("Sales Invoice", {"customer": n.kh})
		gl_hd_truoc = frappe.db.count("GL Entry", {"voucher_no": n.si.name, "is_cancelled": 0})

		_chan("quầy chưa mở ca", lambda: _thu(n, 300000, 300000), "mở ca")
		mo_luc = _mo_ca(n)
		x = khong_nem("xem trước", lambda: q.xem_truoc(n.si.name, n.diem))
		la("xem trước: tổng, đã thu, còn nợ, được thu, máy thẻ", (x["tong"], x["da_thu"], x["con_no"], x["duoc_thu"],
			[p["ten"] for p in x["pt"]]), (500000.0, 200000.0, 300000.0, 1, [SH]))
		_chan("OnePay không phải máy thẻ quầy", lambda: _thu(n, 300000, 300000, pt="OnePay"), "máy thẻ")
		_chan("tiền mặt không phải máy thẻ quầy", lambda: _thu(n, 300000, 300000, pt="Tiền mặt"), "máy thẻ")
		_chan("thu quá số nợ", lambda: _thu(n, 300001, 300000), "lớn hơn số còn nợ")
		_chan("máy chưa báo thành công", lambda: _thu(n, 300000, 300000, may_ok=0), "THÀNH CÔNG")
		_chan("màn cũ", lambda: _thu(n, 300000, 250000), "đã cũ")
		_chan("mã sai dạng", lambda: _thu(n, 300000, 300000, ma="12345678"), "6 ký tự")
		la("các lần bị chặn không lập phiếu nào", _pe_cua(n.si.name), pe_truoc)

		ra = khong_nem("cà thẻ 300.000", lambda: _thu(n, 300000, 300000))
		if not ra:
			return
		_DA_TAO.append(("Payment Entry", ra["pe"]))
		la("trả phiếu mới, còn nợ 0", (ra["ok"], ra["da_co"], ra["so"], ra["con_no"]), (1, 0, 300000.0, 0.0))
		pe = frappe.get_doc("Payment Entry", ra["pe"])
		la("phiếu thu đã ghi sổ, đúng các ô", (pe.docstatus, pe.payment_type, pe.mode_of_payment, pe.paid_to,
			flt(pe.paid_amount), pe.party_type, pe.party, str(pe.posting_date), pe.reference_no),
			(1, "Receive", SH, n.tk_the, 300000.0, "Customer", n.kh, nowdate(), q.khoa(n.si.name, n.diem, SH, n.ma)))
		la("trỏ đúng hoá đơn, đúng số", [(r.reference_name, flt(r.allocated_amount)) for r in pe.references],
			[(n.si.name, 300000.0)])
		gl = _gl([pe.name])
		la("sổ cái: Nợ tài khoản thẻ, Có phải thu đúng khách, đúng số", gl,
			sorted([(n.tk_the, 300000.0, 0.0, ""), (n.si.debit_to, 0.0, 300000.0, n.kh)]))
		dung("không Nợ tài khoản tiền mặt nào", not [g for g in gl if g[0] != n.tk_the and g[1] > 0])
		n.si.reload()
		la("hoá đơn hết nợ trên sổ cái", flt(n.si.outstanding_amount), 0.0)
		tom = tt.tom_tat_thu(n.si.name)
		la("màn thấy hết nợ", (tom["con_no"], tom["trang_thai"]), (0.0, "Đã thanh toán"))
		la("tờ hoá đơn không đổi", _anh_hd(n.si.name), anh_truoc)
		la("hoá đơn đối chứng không đổi", (_anh_hd(n.dc.name), flt(frappe.db.get_value("Sales Invoice", n.dc.name,
			"outstanding_amount"))), (dc_truoc, dc_no_truoc))
		la("không lập hoá đơn mới cho khách", frappe.db.count("Sales Invoice", {"customer": n.kh}), so_si_khach)
		la("phiếu thu không đụng kho", frappe.db.count("Stock Ledger Entry", {"voucher_no": pe.name}), 0)
		la("bút toán của chính hoá đơn không đổi", frappe.db.count("GL Entry", {"voucher_no": n.si.name, "is_cancelled": 0}),
			gl_hd_truoc)

		lai = khong_nem("bấm lại cùng mã (mất phản hồi)", lambda: _thu(n, 300000, 300000))
		la("bấm lại: trả đúng phiếu cũ", (lai["ok"], lai["da_co"], lai["pe"]), (1, 1, pe.name))
		la("kiểm lại lần thu: đã ghi", q.kiem_lan_thu(n.si.name, n.diem, SH, n.ma), {"co": 1, "pe": pe.name, "so": 300000.0,
			"pt": SH, "da_ghi_so": 1})
		la("không lập thêm phiếu", sorted(_pe_cua(n.si.name)), sorted(pe_truoc + [pe.name]))
		la("sổ cái không ghi thêm", _gl([pe.name]), gl)
		_chan("mã khác cho tờ đã hết nợ", lambda: _thu(n, 1000, 0, ma="ZZ9999"), "không còn nợ")
		_chan("cùng mã chuẩn chi cho hoá đơn khác", lambda: _thu(n, 400000, 400000, si=n.dc.name), n.si.name)
		la("hoá đơn khác vẫn nợ nguyên", flt(frappe.db.get_value("Sales Invoice", n.dc.name, "outstanding_amount")), dc_no_truoc)

		pt_ca = ca_quay._doanh_thu_he_thong(n.diem, mo_luc, now_datetime())
		pt_ca = pt_ca[0] if isinstance(pt_ca, tuple) else pt_ca
		la("ca quầy: dòng thẻ cộng đúng một lần, không cộng tiền mặt", (flt(pt_ca.get(SH)), flt(pt_ca.get("Tiền mặt"))),
			(300000.0, 0.0))
		uv = [u for u in q.ung_vien_doi_soat([SH], nowdate(), nowdate(), n.cty) if u["name"] in (n.si.name, n.dc.name)]
		la("đối soát thẻ: một ứng viên đúng hoá đơn, ngày thu, số, mã", [(u["name"], u["ngay"], u["tien"], u["ma"]) for u in uv],
			[(n.si.name, nowdate(), 300000, [n.ma])])
		la("đối soát không lập chứng từ: phiếu thu vẫn như cũ", sorted(_pe_cua(n.si.name)), sorted(pe_truoc + [pe.name]))


@ca("v806 thu một phần đúng luật rồi thu nốt bằng mã khác; màn cũ sau lần đầu bị chặn; ca cộng đủ hai lần cà")
def _mot_phan():
	n = _dung_nen()
	with _canh(n):
		_da_tra_truoc(n)
		mo_luc = _mo_ca(n)
		a = khong_nem("cà 100.000", lambda: _thu(n, 100000, 300000))
		if not a:
			return
		_DA_TAO.append(("Payment Entry", a["pe"]))
		la("còn nợ 200.000", (a["con_no"], flt(frappe.db.get_value("Sales Invoice", n.si.name, "outstanding_amount"))),
			(200000.0, 200000.0))
		_chan("màn còn ghi 300.000", lambda: _thu(n, 200000, 300000, ma="B80602"), "đã cũ")
		b = khong_nem("cà nốt 200.000", lambda: _thu(n, 200000, 200000, ma="B80602"))
		if not b:
			return
		_DA_TAO.append(("Payment Entry", b["pe"]))
		la("hết nợ", flt(frappe.db.get_value("Sales Invoice", n.si.name, "outstanding_amount")), 0.0)
		pt_ca = ca_quay._doanh_thu_he_thong(n.diem, mo_luc, now_datetime())
		pt_ca = pt_ca[0] if isinstance(pt_ca, tuple) else pt_ca
		la("ca cộng đủ hai lần cà", flt(pt_ca.get(SH)), 300000.0)


@ca("v806 hai máy cùng thu một tờ (hai mã khác nhau, cùng số trên màn): chỉ lần đầu ghi, lần sau bị chặn, hoá đơn không âm nợ")
def _hai_may():
	n = _dung_nen()
	with _canh(n):
		_da_tra_truoc(n)
		_mo_ca(n)
		a = khong_nem("máy 1", lambda: _thu(n, 300000, 300000, ma="A80601"))
		if a:
			_DA_TAO.append(("Payment Entry", a["pe"]))
		_chan("máy 2 cùng số trên màn", lambda: _thu(n, 300000, 300000, ma="A80602"), "không còn nợ")
		la("một phiếu thẻ, hoá đơn 0 không âm", (len([p for p in _pe_cua(n.si.name)
			if frappe.db.get_value("Payment Entry", p, "mode_of_payment") == SH]),
			flt(frappe.db.get_value("Sales Invoice", n.si.name, "outstanding_amount"))), (1, 0.0))


@ca("v806 chưa khai tài khoản cho máy thẻ: màn báo, cửa thu chặn bằng câu của lõi, không lập phiếu")
def _chua_khai():
	n = _dung_nen()
	with _canh(n, tk_the=False):
		_da_tra_truoc(n)
		_mo_ca(n)
		x = q.xem_truoc(n.si.name, n.diem)
		la("màn đánh dấu máy chưa khai", [(p["ten"], p["chua_khai_tk"]) for p in x["pt"]], [(SH, 1)])
		truoc = _pe_cua(n.si.name)
		_chan("chưa khai tài khoản", lambda: _thu(n, 300000, 300000), "chưa khai tài khoản")
		la("không lập phiếu", _pe_cua(n.si.name), truoc)


@ca("v806 sai quyền: tài khoản không có vai bán hàng thì không xem, không thu được")
def _sai_quyen():
	n = _dung_nen()
	with _canh(n):
		_da_tra_truoc(n)
		_mo_ca(n)
		truoc = _pe_cua(n.si.name)
		nguoi = frappe.session.user
		try:
			frappe.set_user("Guest")
			_chan("khách vãng lai xem", lambda: q.xem_truoc(n.si.name, n.diem), "quyền bán hàng")
			_chan("khách vãng lai thu", lambda: _thu(n, 300000, 300000), "quyền bán hàng")
		finally:
			frappe.set_user(nguoi)
		la("không lập phiếu", _pe_cua(n.si.name), truoc)


@ca("v806 hoá đơn đang nằm trong phiếu đòi nợ chưa thu xong: chặn cà thẻ, báo gỡ khỏi phiếu trước")
def _trong_phieu():
	n = _dung_nen()
	with _canh(n):
		_da_tra_truoc(n)
		_mo_ca(n)
		p = khong_nem("lập phiếu đòi nợ", lambda: _phieu([n.si], n.kh))
		if not p:
			return
		la("màn báo phiếu", q.xem_truoc(n.si.name, n.diem)["phieu_doi"], p.ma_phieu)
		truoc = _pe_cua(n.si.name)
		_chan("đang trong phiếu đòi nợ", lambda: _thu(n, 300000, 300000), "phiếu đòi nợ")
		la("không lập phiếu", _pe_cua(n.si.name), truoc)
