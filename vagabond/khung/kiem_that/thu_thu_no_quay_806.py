"""v808 (#761): cà thẻ tại quầy (POS) cho bill còn nợ, chạy trên ERPNext thật.

Dựng hoá đơn GIẢ đã ghi sổ 500.000 cho một khách giả, khách đã trả 200.000 (một
phiếu thu thật qua lõi `thu_tien.ghi_thu_tien`), còn nợ 300.000. Một quầy giả
KT806-... có ca mở thật (`ca_quay.mo_ca`). Gọi ĐÚNG hai cửa của màn quầy
(`thu_no_quay.bat_dau` giữ lượt, `thu_no_quay.thu` ghi lượt) rồi đọc lại:
- một Payment Entry ĐÃ GHI SỔ, hình thức thẻ, Nợ tài khoản thẻ, Có phải thu đúng
  khách, trỏ đúng hoá đơn, ngày thu hôm nay, khoá chống trùng mang mã chuẩn chi;
- hoá đơn hết nợ (sổ cái và số còn nợ của màn), tờ hoá đơn không đổi, không có
  hoá đơn, sổ kho hay bút toán nào khác; hoá đơn đối chứng giữ nguyên;
- bấm lại, kiểm lại sau mất phản hồi: không lập thêm, sổ cái không ghi thêm;
- cùng mã chuẩn chi cho hoá đơn khác bị chặn;
- ca quầy cộng đúng một lần vào dòng hình thức thẻ, không vào tiền mặt;
- đối soát thẻ thấy mỗi lần cà một ứng viên (khoá phiếu thu), chỉ đọc phiếu của ca.
Các ca biên: chưa mở ca, sai máy thẻ (OnePay), quá số nợ, máy chưa báo thành công,
màn cũ, thu một phần rồi thu nốt, hai máy xin giữ lượt cùng một tờ, mất phản hồi
rồi mở lại, máy báo không thành công (bỏ lượt), tờ được thu ở đường khác khi
đang cà, chưa khai tài khoản, sai quyền, hoá đơn đang trong phiếu đòi nợ.

Giới hạn: khung nen.py bỏ qua commit, nên "hai máy" ở đây là hai lời gọi nối
tiếp trên một kết nối (khoá hàng + ô lượt), chưa phải hai kết nối song song.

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


def _bat(n, so, con_bao, pt=SH, si=None):
	return q.bat_dau(si or n.si.name, n.diem, pt, so, con_bao)


def _thu(n, so, con_bao, ma=None, pt=SH, may_ok=1, si=None):
	"""Chuỗi của thu ngân: giữ lượt, cà, ghi. Ghi bị chặn thì ca tự bỏ lượt (thu
	ngân thật sẽ bấm Máy báo không thành công) để lần thử sau bắt đầu lại được."""
	si = si or n.si.name
	r = _bat(n, so, con_bao, pt, si)
	if not r.get("ok"):
		frappe.throw("Tờ đang có lượt cà khác.")
	try:
		return q.thu(si, r["cho"]["phien"], ma or n.ma, may_ok)
	except frappe.ValidationError:
		q.bo_cho(si, r["cho"]["phien"], "da_huy")
		raise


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


@ca("v808 bill 500.000 đã thu 200.000: cà thẻ tại quầy 300.000 thì MỘT phiếu thu ghi sổ Nợ tài khoản thẻ Có phải thu đúng khách, hoá đơn hết nợ, tờ hoá đơn và hoá đơn khác không đổi, bấm lại không ghi thêm, ca quầy cộng vào dòng thẻ, đối soát thấy đúng một ứng viên")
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

		bd = khong_nem("giữ lượt", lambda: _bat(n, 300000, 300000))
		if not bd:
			return
		la("giữ được lượt, đúng máy, số, quầy", (bd["ok"], bd["cho"]["pt"], bd["cho"]["so"], bd["cho"]["quay"]),
			(1, SH, 300000.0, n.diem))
		la("màn xem trước thấy lượt, không cho bắt đầu lượt khác", (q.xem_truoc(n.si.name, n.diem)["cho"]["phien"],
			q.xem_truoc(n.si.name, n.diem)["duoc_thu"]), (bd["cho"]["phien"], 0))
		ra_phien = bd["cho"]["phien"]
		ra = khong_nem("cà thẻ 300.000", lambda: q.thu(n.si.name, ra_phien, n.ma, 1))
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

		lai = khong_nem("bấm lại cùng mã (mất phản hồi)", lambda: q.thu(n.si.name, ra_phien, n.ma, 1))
		la("bấm lại: trả đúng phiếu cũ", (lai["ok"], lai["da_co"], lai["pe"]), (1, 1, pe.name))
		la("kiểm lại lần thu: đã ghi", q.kiem_lan_thu(n.si.name, n.ma), {"co": 1, "pe": pe.name, "so": 300000.0,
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
		la("ghi xong thì hết lượt", q.xem_truoc(n.si.name, n.diem)["cho"], None)
		uv = q.ung_vien_doi_soat([SH], nowdate(), nowdate(), n.cty, chi_phieu=[pe.name])
		la("đối soát thẻ (chỉ phiếu của ca): một ứng viên đúng hoá đơn, phiếu, ngày thu, số, mã",
			[(u["name"], u["pe"], u["ngay"], u["tien"], u["ma"]) for u in uv], [(n.si.name, pe.name, nowdate(), 300000, [n.ma])])
		la("đối soát không lập chứng từ: phiếu thu vẫn như cũ", sorted(_pe_cua(n.si.name)), sorted(pe_truoc + [pe.name]))


@ca("v808 thu một phần đúng luật rồi thu nốt bằng mã khác; màn cũ sau lần đầu bị chặn; ca cộng đủ hai lần cà")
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
		# Codex #768: lượt mới 200.000 mà gõ nhầm mã của lần cà 100.000: chặn, giữ lượt, không trả phiếu cũ.
		l2 = khong_nem("giữ lượt 200.000", lambda: _bat(n, 200000, 200000))
		if not l2 or not l2.get("ok"):
			return
		_chan("gõ mã của lần cà trước", lambda: q.thu(n.si.name, l2["cho"]["phien"], n.ma, 1), "lần cà khác")
		la("lượt 200.000 vẫn giữ, vẫn một phiếu POS", (q._doc_cho(n.si.name)["phien"], len(q._da_thu_pos(n.si.name))),
			(l2["cho"]["phien"], 1))
		la("kiểm lại lượt mới với mã cũ: chưa ghi, mã thuộc phiếu khác",
			(lambda k: (k["co"], k.get("ma_khac")))(q.kiem_lan_thu(n.si.name, n.ma, l2["cho"]["phien"])), (0, a["pe"]))
		khong_nem("bỏ lượt để ca đi tiếp", lambda: q.bo_cho(n.si.name, l2["cho"]["phien"], "da_huy"))
		b = khong_nem("cà nốt 200.000", lambda: _thu(n, 200000, 200000, ma="B80602"))
		if not b:
			return
		_DA_TAO.append(("Payment Entry", b["pe"]))
		la("hết nợ", flt(frappe.db.get_value("Sales Invoice", n.si.name, "outstanding_amount")), 0.0)
		pt_ca = ca_quay._doanh_thu_he_thong(n.diem, mo_luc, now_datetime())
		pt_ca = pt_ca[0] if isinstance(pt_ca, tuple) else pt_ca
		la("ca cộng đủ hai lần cà", flt(pt_ca.get(SH)), 300000.0)
		uv = q.ung_vien_doi_soat([SH], nowdate(), nowdate(), n.cty, chi_phieu=[a["pe"], b["pe"]])
		la("đối soát: hai lần cà là hai ứng viên của cùng hoá đơn, khoá theo phiếu thu",
			sorted((u["name"], u["pe"], u["tien"], u["ma"][0]) for u in uv),
			sorted([(n.si.name, a["pe"], 100000, n.ma), (n.si.name, b["pe"], 200000, "B80602")]))
		la("không truyền phiếu của ca thì không đọc gì", q.ung_vien_doi_soat([SH], nowdate(), nowdate(), n.cty, chi_phieu=[]), [])


@ca("v808 hai máy cùng xin giữ lượt một tờ: chỉ máy đầu được giữ (được bảo cà), máy sau thấy đúng lượt đó; ghi một phiếu, hoá đơn không âm nợ")
def _hai_may():
	n = _dung_nen()
	with _canh(n):
		_da_tra_truoc(n)
		_mo_ca(n)
		a = khong_nem("máy 1 xin giữ", lambda: _bat(n, 300000, 300000))
		b = khong_nem("máy 2 xin giữ", lambda: _bat(n, 300000, 300000))
		if not a or not b:
			return
		la("chỉ máy 1 được giữ, máy 2 thấy lượt máy 1", (a["ok"], b["ok"], b["cho"]["phien"]), (1, 0, a["cho"]["phien"]))
		_chan("máy 2 tự đặt phiên khác", lambda: q.thu(n.si.name, "PHIEN-GIA", "A80602", 1), "đã cũ")
		r = khong_nem("máy 2 ghi tiếp đúng lượt (đổi máy)", lambda: q.thu(n.si.name, a["cho"]["phien"], "A80601", 1))
		if r:
			_DA_TAO.append(("Payment Entry", r["pe"]))
		_chan("lượt đã ghi, máy 1 gửi mã khác", lambda: q.thu(n.si.name, a["cho"]["phien"], "A80603", 1), "không có lượt")
		la("một phiếu thẻ, hoá đơn 0 không âm", (len([p for p in _pe_cua(n.si.name)
			if frappe.db.get_value("Payment Entry", p, "mode_of_payment") == SH]),
			flt(frappe.db.get_value("Sales Invoice", n.si.name, "outstanding_amount"))), (1, 0.0))


@ca("v808 mất phản hồi khi ghi rồi mở lại: lượt đã hết, kiểm lại thấy phiếu, gửi lại cùng mã trả phiếu cũ; máy báo không thành công thì bỏ lượt, không ghi; tờ thu ở đường khác khi đang cà thì không ghi, lượt vẫn giữ")
def _mat_phan_hoi():
	n = _dung_nen()
	with _canh(n):
		_da_tra_truoc(n)
		_mo_ca(n)
		bd = khong_nem("giữ lượt", lambda: _bat(n, 300000, 300000))
		if not bd:
			return
		phien = bd["cho"]["phien"]
		_chan("bỏ lượt không lý do", lambda: q.bo_cho(n.si.name, phien, ""), "lý do")
		khong_nem("máy báo không thành công: bỏ lượt", lambda: q.bo_cho(n.si.name, phien, "khong_thanh_cong"))
		x = q.xem_truoc(n.si.name, n.diem)
		la("bỏ lượt: không phiếu, tờ thu lại được", (x["cho"], x["duoc_thu"], len(_pe_cua(n.si.name))), (None, 1, 1))
		bd = khong_nem("giữ lượt mới", lambda: _bat(n, 300000, 300000))
		if not bd:
			return
		ra = khong_nem("ghi (màn mất phản hồi)", lambda: q.thu(n.si.name, bd["cho"]["phien"], n.ma, 1))
		if not ra:
			return
		_DA_TAO.append(("Payment Entry", ra["pe"]))
		x = q.xem_truoc(n.si.name, n.diem)
		la("mở lại: hết lượt, không cho thu, thấy lần cà", (x["cho"], x["duoc_thu"], [p["pe"] for p in x["da_thu_pos"]]),
			(None, 0, [ra["pe"]]))
		la("kiểm lại theo mã", q.kiem_lan_thu(n.si.name, n.ma)["pe"], ra["pe"])
		lai = khong_nem("gửi lại cùng mã", lambda: q.thu(n.si.name, bd["cho"]["phien"], n.ma, 1))
		la("trả phiếu cũ, không lập thêm", (lai["da_co"], lai["pe"], len(_pe_cua(n.si.name))), (1, ra["pe"], 2))

	m = _dung_nen()
	with _canh(m):
		_da_tra_truoc(m)
		_mo_ca(m)
		bd = khong_nem("giữ lượt", lambda: _bat(m, 300000, 300000))
		if not bd:
			return
		khac = khong_nem("tờ được thu bằng chuyển khoản ở đường khác", lambda: tt.ghi_thu_tien(m.si.name,
			[{"pt": "Chuyển khoản", "so_tien": 300000}], nguon="kt806-khac"))
		for x in khac or []:
			_DA_TAO.append(("Payment Entry", x))
		truoc = _pe_cua(m.si.name)
		_chan("ghi lượt khi tờ đã hết nợ", lambda: q.thu(m.si.name, bd["cho"]["phien"], m.ma, 1), "không còn nợ")
		la("không lập phiếu thẻ, lượt vẫn giữ để quản lý xử lý", (_pe_cua(m.si.name), q.xem_truoc(m.si.name, m.diem)["cho"]["phien"]),
			(truoc, bd["cho"]["phien"]))


@ca("v808 chưa khai tài khoản cho máy thẻ: màn báo, cửa thu chặn bằng câu của lõi, không lập phiếu")
def _chua_khai():
	n = _dung_nen()
	with _canh(n, tk_the=False):
		_da_tra_truoc(n)
		_mo_ca(n)
		x = q.xem_truoc(n.si.name, n.diem)
		la("màn đánh dấu máy chưa khai, không cho bắt đầu, nói lý do", ([(p["ten"], p["chua_khai_tk"]) for p in x["pt"]],
			x["duoc_thu"], "chưa khai tài khoản" in x["chan"]), ([(SH, 1)], 0, True))
		truoc = _pe_cua(n.si.name)
		_chan("chưa khai tài khoản", lambda: _thu(n, 300000, 300000), "chưa khai tài khoản")
		la("không lập phiếu", _pe_cua(n.si.name), truoc)


@ca("v808 sai quyền: tài khoản không có vai bán hàng thì không xem, không thu được")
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


@ca("v816 hoá đơn trong phiếu đòi nợ chưa thu xong: cà thẻ được (anh Việt 14/12), phiếu thu lõi ghi đúng số, phiếu đòi nợ trừ đúng số đã cà, báo kế toán; trả đủ thì phiếu Đã thu đủ, thư báo xếp SAU commit; phiếu không thu lại tờ đã trả")
def _trong_phieu():
	from vagabond import cong_no, kenh_zalo

	n = _dung_nen()
	tin, sau_commit = [], []

	def hen_cua_tnq(truoc):
		# CallbackManager không cho thay hàm add: đọc hàng việc hẹn sau commit
		# (nen.py trả lại hàng cũ sau ca), chỉ lấy việc mới của thu_no_quay.
		return [f for f in list(frappe.db.after_commit._functions) if f not in truoc
			and getattr(getattr(f, "__code__", None), "co_filename", "").endswith("thu_no_quay.py")]
	with _canh(n), patch.object(kenh_zalo, "bao", lambda *a, **k: tin.append((a, k))), \
			patch.object(tt, "xep_gui_thu", lambda ds: sau_commit.append(list(ds))):
		_da_tra_truoc(n)
		_mo_ca(n)
		p = khong_nem("lập phiếu đòi nợ", lambda: _phieu([n.si], n.kh))
		if not p:
			return
		tong = flt(p.tong_tien)
		con_truoc = cong_no.con_phai_thu_phieu(p.name)
		x = q.xem_truoc(n.si.name, n.diem)
		la("màn báo phiếu mà vẫn cho cà", (x["phieu_doi"], x["duoc_thu"], x["chan"], x["phieu_con"]), (p.ma_phieu, 1, "", con_truoc))
		truoc = _pe_cua(n.si.name)
		r = khong_nem("cà thẻ tờ trong phiếu", lambda: _thu(n, 300000, 300000))
		if not r:
			return
		moi = [x for x in _pe_cua(n.si.name) if x not in truoc]
		la("đúng một phiếu thu mới, đúng phiếu màn nhận", moi, [r["pe"]])
		la("sổ: Nợ TK thẻ / Có phải thu khách, đúng 300.000", [(a, d, c) for a, d, c, _ in _gl(moi)],
			sorted([(n.tk_the, 300000.0, 0.0), (frappe.db.get_value("Sales Invoice", n.si.name, "debit_to"), 0.0, 300000.0)]))
		la("tờ hết nợ", flt(frappe.db.get_value("Sales Invoice", n.si.name, "outstanding_amount")), 0.0)
		d = frappe.get_doc("Vagabond Cong No", p.name)
		k = q.tinh_tru_phieu(tong, 0, 300000)
		la("phiếu trừ đúng số đã cà", (flt(d.da_thu), d.trang_thai), (k["da_thu"], k["trang_thai"]))
		la("phiếu còn phải thu giảm đúng số đã cà", cong_no.con_phai_thu_phieu(p.name), max(0.0, con_truoc - 300000))
		dung("màn nhận câu đã trừ vào phiếu", p.ma_phieu in (r.get("bao_phieu") or "") and "Đã trừ" in r["bao_phieu"])
		dung("vết trên phiếu ghi quầy, mã chuẩn chi, phiếu thu", bool(frappe.get_all("Comment", filters={
			"reference_doctype": "Vagabond Cong No", "reference_name": p.name, "content": ["like", "%%%s%%%s%%" % (n.ma, r["pe"])]})))
		la("một tin kế toán đúng mã, khoá theo phiếu thu", [(t[1].get("ma_tin"), t[1].get("khoa")) for t in tin],
			[("kt_tnq_phieu", "tnq:%s" % r["pe"])])
		# Khách chuyển nốt theo phiếu: phiếu không lập thêm phiếu thu cho tờ đã trả ở quầy.
		_chan("phiếu không thu lại tờ đã trả: khớp tay từ chối, không lập phiếu thu",
			lambda: cong_no.ghi_thu_cho_phieu(d, "Chuyển khoản", "ca 816", so_tien=200000, khoa="kt816", chat=True),
			"không còn phần nợ nào")
		la("không thêm phiếu thu cho tờ", sorted(_pe_cua(n.si.name)), sorted(truoc + moi))

		# Tờ thứ hai trả đủ cả phiếu ngay tại quầy.
		p2 = khong_nem("lập phiếu đòi nợ thứ hai", lambda: _phieu([n.dc], n.kh))
		if not p2:
			return
		truoc_hen = list(frappe.db.after_commit._functions)
		r2 = khong_nem("cà đủ tờ thứ hai", lambda: _thu(n, 400000, 400000, ma="D81602", si=n.dc.name))
		if not r2:
			return
		d2 = frappe.get_doc("Vagabond Cong No", p2.name)
		la("phiếu trả đủ thành Đã thu đủ", (flt(d2.da_thu), d2.trang_thai), (flt(d2.tong_tien), "Da thu du"))
		dung("phiếu đã thu đủ không còn giữ tờ", q._phieu_doi_mo(n.dc.name) is None)
		la("chưa xếp thư trước commit", sau_commit, [])
		hen = hen_cua_tnq(truoc_hen)
		la("tờ trả đủ hẹn đúng một việc sau commit", len(hen), 1)
		for f in hen:
			f()
		la("việc hẹn xếp thư báo nhận tiền đúng tờ", sau_commit, [[n.dc.name]])


@ca("Codex #780: phiếu đòi nợ đã nhận chuyển khoản một phần (SePay theo mã phiếu chưa khớp): không cho cà quá số phiếu còn phải thu; cà đúng số đó thì phiếu báo còn 0 theo cùng phép màn phiếu")
def _trong_phieu_da_chuyen():
	from vagabond import cong_no, kenh_zalo

	n = _dung_nen()
	tin = []
	with _canh(n), patch.object(kenh_zalo, "bao", lambda *a, **k: tin.append(k)), \
			patch.object(tt, "xep_gui_thu", lambda ds: None):
		_da_tra_truoc(n)
		_mo_ca(n)
		p = khong_nem("lập phiếu đòi nợ", lambda: _phieu([n.si], n.kh))
		if not p:
			return
		# SePay giả lập: một giao dịch mang mã phiếu đã về, chưa khớp (không đọc sao kê thật).
		with patch.object(cong_no, "_gd_chua_ghi", lambda ma_gd, gd: {"BT-GIA-816": 300000.0}), \
				patch.object(cong_no, "_sepay_cn", lambda ma: {"gd": ["BT-GIA-816"]}):
			con = cong_no.con_phai_thu_phieu(p.name)
			la("phiếu còn phải thu đã trừ chuyển khoản", con, flt(p.tong_tien) - 300000)
			x = q.xem_truoc(n.si.name, n.diem)
			la("màn: tối đa theo phiếu", (x["duoc_thu"], x["toi_da"], x["phieu_con"]), (1, min(300000.0, con), con))
			truoc = _pe_cua(n.si.name)
			_chan("cà quá số phiếu còn: không giữ lượt", lambda: _bat(n, 300000, 300000), "chỉ còn được cà")
			la("không lập phiếu thu", _pe_cua(n.si.name), truoc)
			r = khong_nem("cà đúng số phiếu còn", lambda: _thu(n, con, 300000))
			if not r:
				return
			la("một phiếu thu đúng số", [x for x in _pe_cua(n.si.name) if x not in truoc], [r["pe"]])
			dung("câu báo cùng phép màn phiếu: còn 0 đ", "còn phải thu 0 đ" in (r.get("bao_phieu") or ""))
			la("phiếu cộng dồn tiền quầy, chuyển khoản vẫn để khớp sau", flt(frappe.db.get_value("Vagabond Cong No", p.name, "da_thu")), con)
			la("một tin kế toán", [k.get("ma_tin") for k in tin], ["kt_tnq_phieu"])



@ca("Codex #780 vòng 3: hai bill cùng phiếu đòi nợ xin lượt nối nhau trên ERPNext thật: bill sau không được cà quá số phiếu còn sau lượt bill trước; bỏ lượt bill trước thì bill sau cà được")
def _hai_bill_mot_phieu():
	from vagabond import cong_no, kenh_zalo

	n = _dung_nen()
	with _canh(n), patch.object(kenh_zalo, "bao", lambda *a, **k: None), patch.object(tt, "xep_gui_thu", lambda ds: None):
		_da_tra_truoc(n)
		_mo_ca(n)
		p = khong_nem("lập phiếu hai bill", lambda: _phieu([n.si, n.dc], n.kh))
		if not p:
			return
		# SePay giả lập: phiếu đã nhận chuyển khoản, còn phải thu đúng 300.000.
		da_ve = flt(p.tong_tien) - 300000
		with patch.object(cong_no, "_gd_chua_ghi", lambda ma_gd, gd: {"BT-GIA-8162": da_ve}), \
				patch.object(cong_no, "_sepay_cn", lambda ma: {"gd": ["BT-GIA-8162"]}):
			la("phiếu còn phải thu 300.000", cong_no.con_phai_thu_phieu(p.name), 300000.0)
			a = khong_nem("bill thứ nhất giữ lượt 300.000", lambda: _bat(n, 300000, 300000))
			if not a or not a.get("ok"):
				return
			x = q.xem_truoc(n.dc.name, n.diem)
			la("màn bill thứ hai thấy hết chỗ cà", (x["duoc_thu"], x["toi_da"]), (0, 0.0))
			truoc = _pe_cua(n.dc.name)
			_chan("bill thứ hai cùng phiếu: không giữ lượt", lambda: _bat(n, 300000, 400000, si=n.dc.name), "đang giữ lượt cà")
			la("bill thứ hai không có lượt, không phiếu thu", (q.doc_cho(q._doc_o(n.dc.name)), _pe_cua(n.dc.name)), (None, truoc))
			q.bo_cho(n.si.name, a["cho"]["phien"], "da_huy")
			b = khong_nem("bỏ lượt bill thứ nhất rồi bill thứ hai giữ lượt", lambda: _bat(n, 300000, 400000, si=n.dc.name))
			la("bill thứ hai giữ được", (b or {}).get("ok"), 1)
