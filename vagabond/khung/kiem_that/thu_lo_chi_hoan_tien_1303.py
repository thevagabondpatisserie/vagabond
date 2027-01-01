"""v1303 Lô chi MB nhận phiếu hoàn tiền khách, trên ERPNext thật.

Cổng kế toán H10.5: không có đường ghi sổ mới. Kế toán bấm "Ghi nhận các dòng đã khớp"
thì phiếu hoàn đi đúng hai nút đang có trên phiếu (Khớp lệnh chi, Hoàn thành). Ca chứng
minh trên ERPNext thật:
  - lô trộn hồ sơ nhà cung cấp với hai phiếu hoàn của CÙNG một hoá đơn, MB trừ một dòng
    gộp: mỗi phiếu đúng một phiếu chi đúng số, Nợ 131 đúng khách, Có đúng tài khoản ngân
    hàng; tờ trả hàng chỉ có ở phiếu trả hàng; dòng gộp đối chiếu lõi đủ;
  - UNC về trước phiếu chi thì chuyển sang đúng phiếu chi, không lẫn ảnh bằng chứng;
  - thiếu UNC thì không ghi gì; bấm lại không ghi lần hai; đã chuyển lẻ thì lô chặn.

Cách ly: khách, hoá đơn, ngân hàng, sao kê, UNC GIẢ của ca. Mọi thứ lùi về điểm lưu.
"""
import contextlib

import frappe
from frappe.utils import flt, today
from unittest.mock import patch

from vagabond import hoan_tien as ht
from vagabond import lo_chi as lc
from vagabond import lo_chi_hoan_tien as lh
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cai_dat_rieng_cho_tep, dung, la
from vagabond.khung.kiem_that.thu_lo_chi_816 import _ghi, _tao_lo
from vagabond.khung.kiem_that.thu_lo_chi_848 import _dong_gop_gia, _ho_so_chung, _pdf_gia
from vagabond.khung.kiem_that.thu_sinh_lai_523 import _don_co_chiet_khau
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _luu, _ngan_hang_gia

PE, SI = "Payment Entry", "Sales Invoice"


@contextlib.contextmanager
def _tk(ba):
	"""Tài khoản chi hoàn tiền là Bank Account của ca, coi như đã nối SePay (bench chưa khai bản đồ SePay); không gửi tin cho nhóm nào."""
	with patch.object(ht, "tk_chi", lambda cong_ty=None: ba), patch.object(ht, "_bao_sales_da_hoan", lambda ho_so: None), \
			patch.object(lc, "_vet", lambda *a, **k: None), patch("vagabond.doi_soat_sepay.tai_khoan_duoc_khop", lambda: {ba}):
		yield


def _don():
	hd = _don_co_chiet_khau()
	if not ht.kho_huy(hd.company):
		ht.dung_kho_huy(hd.company)
	return hd


def _phieu(hd, tien, loai=None):
	from vagabond.ngan_hang import chuan_hoa_hoac_bao

	d = frappe.new_doc(ht.DT)
	d.update(dict(khach=hd.customer, hoa_don=hd.name, so_tien=tien, ly_do="Khac", dien_giai="Ca kiểm v1303", trang_thai="Cho chi",
		noi_dung_ck=ht.noi_dung_ck(hd.name), ten_tk="KHACH THU LO", so_tk="128" + "".join(str(ord(c) % 10) for c in frappe.generate_hash(length=9)),
		ngan_hang=chuan_hoa_hoac_bao("MB")))
	if loai:
		d.loai_hoan = loai
	d.flags.ignore_permissions = True
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	dung("mã phiếu đúng dạng vào được lô: %s" % d.name, lh.la_ma(d.name))
	return d


def _unc(ten, ma):
	dung("đính được UNC", lc._dinh_unc_mb(ten, "unc.pdf", _pdf_gia("UNC1303" + frappe.generate_hash(length=6)), "FT" + frappe.generate_hash(length=8), ma))


def _duyet(lo):
	return lc.gd_duyet(lo["ma"], lo["ban"])


def _cua_phieu(ds):
	"""Chứng từ các phiếu của ca vừa sinh là của ca, không phải bản ghi thật."""
	ra = {}
	for t in ds:
		pe = frappe.get_all(PE, filters={"vgb_hoan_tien": t}, pluck="name")
		_DA_TAO.extend((PE, x) for x in pe)
		tra = frappe.db.get_value(ht.DT, t, "hoa_don_tra")
		if tra:
			_DA_TAO.append((SI, tra))
		ra[t] = pe
	return ra


def _kiem_so_cai(ten_pe, tk_nh, khach, tien):
	gl = frappe.get_all("GL Entry", filters={"voucher_type": PE, "voucher_no": ten_pe, "is_cancelled": 0},
		fields=["account", "debit", "credit", "party_type", "party"])
	no = [r for r in gl if flt(r.debit) > 0]
	la("Nợ đúng khách, đúng số", [(r.party_type, r.party) for r in no] and (no[0].party_type, no[0].party, sum(flt(r.debit) for r in no)),
		("Customer", khach, float(tien)))
	la("Nợ vào tài khoản phải thu", {frappe.db.get_value("Account", r.account, "account_type") for r in no}, {"Receivable"})
	la("Có đúng tài khoản ngân hàng, đúng số", [(r.account, flt(r.credit)) for r in gl if flt(r.credit) > 0], [(tk_nh, float(tien))])


@ca("v1303 lô chi: hai phiếu hoàn cùng hoá đơn đi chung lô với hồ sơ nhà cung cấp, MB trừ một dòng gộp; thiếu UNC không ghi; đủ thì đúng Nợ/Có từng phiếu, bấm lại không ghi lần hai")
def _tron_lo():
	truoc = _dem_that()
	hd = _don()
	tk_ba = _ngan_hang_gia(hd.company)
	_hd, h = _ho_so_chung(tk_ba, 1320000)
	with _tk(tk_ba[1]):
		a, b = _phieu(hd, 90000), _phieu(hd, 50000, ht.LOAI_TIEN_DU)
		hai = [a.name, b.name]
		uv = {x["ho_so"]: x for x in lc.ung_vien()["rows"] if x["ho_so"] in hai}
		la("màn lập lô thấy hai phiếu", {t: (x["so_tien"], x["nhom"], x["tk_chi"]) for t, x in uv.items()},
			{a.name: (90000.0, "ht", tk_ba[1]), b.name: (50000.0, "ht", tk_ba[1])})
		lo = _tao_lo([h.name] + hai)
		la("chung một lô, không dòng nào bị chặn", [(x["ho_so"], x["ket_qua"] == lc.CHAN) for x in lo["dong"]],
			[(h.name, False), (a.name, False), (b.name, False)])
		for x in lo["dong"][1:]:
			dung("nội dung giữ cú pháp cũ và mang đúng mã phiếu: %s" % x["noi_dung"], "HOAN TIEN" in x["noi_dung"] and lc.ma_hoan(x["noi_dung"]) == {x["ho_so"]})
		la("loại chứng từ lưu trên lô", {x.ho_so: x.loai_ct for x in frappe.get_doc(lc.DT, lo["ma"]).dong},
			{h.name: lc.DT_HS, a.name: lc.DT_HT, b.name: lc.DT_HT})
		la("mở phiếu hoàn thấy đang ở lô", (ht._doc_chi_tiet(a.name) or {}).get("lo_chi"), lo["ma"])
		try:
			_tao_lo([a.name])
			loi = ""
		except frappe.ValidationError as e:
			loi = str(e)
		dung("một phiếu không vào hai lô: %s" % loi, lo["ma"] in loi)
		_duyet(lo)
		la("giám đốc duyệt lô không ghi sổ phiếu hoàn", _cua_phieu(hai), {a.name: [], b.name: []})

		g = _dong_gop_gia(tk_ba[1], lo["ma"], 1320000 + 90000 + 50000, 3)
		_unc(b.name, lo["ma"])
		kq = {x["ho_so"]: x for x in _ghi(lo)["ket_qua"]}
		pc = _cua_phieu(hai)
		la("có UNC mới ghi: %s" % kq, (kq[h.name]["ok"], kq[a.name]["ok"], kq[b.name]["ok"]), (1, 0, 1))
		la("thiếu UNC thì phiếu đứng yên", (pc[a.name], frappe.db.get_value(ht.DT, a.name, ["trang_thai", "da_doi_soat"])), ([], ("Cho chi", 0)))
		_unc(a.name, lo["ma"])
		la("UNC nằm tạm ở phiếu hoàn, không hiện là ảnh bằng chứng", (len(lh.unc_tho(a.name)), (ht._doc_chi_tiet(a.name) or {}).get("anh") or []), (1, []))
		kq = _ghi(lo)
		la("lần hai ghi nốt: %s" % kq["ket_qua"], sorted(x["ok"] for x in kq["ket_qua"]), [1, 1, 1])
		pc = _cua_phieu(hai)
		la("mỗi phiếu đúng một phiếu chi", [len(pc[t]) for t in hai], [1, 1])
		for t, tien in ((a.name, 90000), (b.name, 50000)):
			la("phiếu hoàn thành, phiếu chi đã ghi sổ", (frappe.db.get_value(ht.DT, t, ["trang_thai", "da_doi_soat", "phieu_chi"]), frappe.db.get_value(PE, pc[t][0], "docstatus")),
				(("Hoan thanh", 1, pc[t][0]), 1))
			_kiem_so_cai(pc[t][0], tk_ba[0], hd.customer, tien)
			la("UNC đã sang phiếu chi", frappe.db.count("File", {"attached_to_doctype": PE, "attached_to_name": pc[t][0]}), 1)
			la("không còn tờ nào ở phiếu hoàn", frappe.db.count("File", {"attached_to_doctype": ht.DT, "attached_to_name": t}), 0)
		tra = frappe.get_all(SI, filters={"return_against": hd.name, "docstatus": 1}, fields=["name", "grand_total"])
		la("chỉ phiếu trả hàng có tờ trả hàng, đúng 90.000", [(x.name, abs(flt(x.grand_total))) for x in tra], [(frappe.db.get_value(ht.DT, a.name, "hoa_don_tra"), 90000.0)])
		from vagabond import ho_so_tt as hs

		_DA_TAO.extend((x["doctype"], x["name"]) for x in hs._but_toan_cua_ho_so(h.name))
		g.reload()
		la("dòng gộp chia đúng từng khoản", sorted(flt(r.allocated_amount) for r in g.payment_entries), [50000.0, 90000.0, 1320000.0])
		la("dòng gộp đối chiếu lõi đủ", g.status, "Reconciled")
		la("lô đóng", frappe.db.get_value(lc.DT, lo["ma"], "trang_thai"), lc.TT_XONG)
		la("bấm lại", [x["ok"] for x in _ghi(lo)["ket_qua"]], [1, 1, 1])
		la("không thêm phiếu chi", _cua_phieu(hai), pc)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1303 lô chi: phiếu hoàn đã chuyển lẻ (theo mã hoá đơn, cú pháp cũ) thì lô chặn chuyển lần hai, vẫn ghi nhận theo dòng lẻ; phiếu bị từ chối thì lô chặn")
def _chuyen_le():
	truoc = _dem_that()
	hd, hd2 = _don(), _don()
	tk_ba = _ngan_hang_gia(hd.company)
	with _tk(tk_ba[1]):
		a, b = _phieu(hd, 70000, ht.LOAI_TIEN_DU), _phieu(hd2, 60000, ht.LOAI_TIEN_DU)
		lo = _tao_lo([a.name, b.name])
		la("chưa chuyển thì không chặn", [x["ket_qua"] == lc.CHAN for x in lo["dong"]], [False, False])
		_duyet(lo)
		g = _luu(frappe.get_doc({"doctype": "Bank Transaction", "date": today(), "bank_account": tk_ba[1], "deposit": 0, "withdrawal": 70000,
			"description": ht.noi_dung_ck(hd.name), "reference_number": "FT-KIEM1303-" + frappe.generate_hash(length=5)}))
		g.submit()
		tc = ht.tu_choi(b.name, "Khách đổi ý, ca kiểm v1303")
		la("từ chối thì nhắc lô", (tc.get("lo_chi"), lo["ma"] in str(tc)), (lo["ma"], True))
		d = {x["ho_so"]: x for x in lc.kiem_lai(lo["ma"])["dong"]}
		la("cả hai bị chặn: %s" % [x["ly_do"] for x in d.values()], [d[t]["ket_qua"] for t in (a.name, b.name)], [lc.CHAN, lc.CHAN])
		_unc(a.name, lo["ma"])
		kq = {x["ho_so"]: x["ok"] for x in _ghi(lo)["ket_qua"]}
		pc = _cua_phieu([a.name, b.name])
		la("ghi nhận theo dòng lẻ, phiếu từ chối không ghi", (kq, pc[b.name]), ({a.name: 1, b.name: 0}, []))
		_kiem_so_cai(pc[a.name][0], tk_ba[0], hd.customer, 70000)
		g.reload()
		la("dòng lẻ nối đúng phiếu chi", [(r.payment_entry, flt(r.allocated_amount)) for r in g.payment_entries], [(pc[a.name][0], 70000.0)])
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


# _don() dựng hoá đơn qua _nen() của ca v243, nơi ghi Accounts Settings: cả hai ca dùng bản riêng, không chạm Cài đặt thật (Codex #1338).
cai_dat_rieng_cho_tep(__name__, "Accounts Settings")
