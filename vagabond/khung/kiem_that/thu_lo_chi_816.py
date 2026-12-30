"""v816 Lô chi MB nhận hồ sơ chi từ TK công ty và hoàn ứng, trên ERPNext thật.

Cổng kế toán H10.5: lô chi không lập bút toán riêng. "Ghi nhận các dòng đã
khớp" đi đúng điều kiện v727 (`tu_ghi_nhan_app._xet`) và đúng thân ghi nhận
`ho_so_tt._ghi_nhan_da_tra` mà kế toán đang bấm tay cho hai loại hồ sơ này.
Ca chứng minh trên ERPNext thật:
  - hồ sơ Chi từ TK công ty có hoá đơn: Nợ 331 đúng hoá đơn, Có đúng tài khoản
    ngân hàng của dòng sao kê, đủ tiền, sao kê đối chiếu lõi;
  - hồ sơ Hoàn ứng có HĐ: phiếu chi mang ĐÚNG nhà cung cấp của hoá đơn (không
    mang người ứng), Nợ 331 đúng hoá đơn, Có đúng ngân hàng, đủ tiền;
  - lập lô đọc đúng cột thật (tk_chi, Bank Account.bank): tài khoản chi là MB
    của ca nên không bị chặn vì ngân hàng; hai hồ sơ chi từ hai tài khoản khác
    nhau thì máy tách hai lô (v1181), lô cũ lẫn hai tài khoản thì dòng lệch bị chặn;
  - hồ sơ hoàn ứng soát tài khoản nhận với Bank Account của chính người ứng.

Cách ly: dựng nhà cung cấp, người ứng, ngân hàng, sao kê GIẢ của ca theo đúng
cách ca v727; thư báo nhà cung cấp và dòng thời gian lô bị chặn trong ca; phép
kiểm cuối chứng minh bản ghi thật giữ nguyên.
"""
import frappe
from frappe.utils import today
from unittest.mock import patch

from vagabond import ho_so_tt as hs
from vagabond import lo_chi as lc
from vagabond.khung.kiem_that.nen import ca, la, dung, _DA_TAO, cong_ty
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua, _unc_gia
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _luu, _ncc_gia, _ngan_hang_gia

DT = "Vagabond Ho So TT"


def _ho_so(loai, tien, tk_nhan_cua=None):
	"""Hồ sơ Đã duyệt của ca, có UNC và một dòng sao kê riêng mang mã hồ sơ.

	loai "TK cong ty": tiền trả thẳng nhà cung cấp của hoá đơn.
	loai "Hoan ung HD": người ứng (Supplier giả riêng) nhận tiền, hoá đơn là
	của nhà cung cấp giả khác. tk_nhan_cua: khai Bank Account nhận cho ai."""
	cty = cong_ty()
	tk, ba = _ngan_hang_gia(cty)
	hd = _hoa_don_mua(tien, ncc=_ncc_gia())
	h = frappe.new_doc(DT)
	h.ma = hs._sinh_ma()
	h.loai, h.ngay, h.tk_chi = loai, today(), ba
	if loai == "Hoan ung HD":
		ung = _ncc_gia()
		h.nha_cung_cap = h.nguoi_ung = ung
		h.ten_ncc = h.ten_nguoi_ung = frappe.db.get_value("Supplier", ung, "supplier_name")
	else:
		h.nha_cung_cap, h.ten_ncc = hd.supplier, hd.supplier_name
		h.loai_cp_thue = "Chi phi hop le"
	h.trang_thai, h.da_tam_ung = hs.TT_DA_DUYET, 0
	h.append("dong", {"hoa_don": hd.name, "so_hd_ncc": hd.bill_no, "tong_hd": hd.grand_total,
		"con_no": hd.outstanding_amount, "so_tien": hd.outstanding_amount})
	if tk_nhan_cua:
		so = "811" + frappe.generate_hash(length=9)
		from vagabond.ngan_hang import chuan_hoa_hoac_bao
		_luu(frappe.get_doc({"doctype": "Bank Account", "account_name": "Nhận 811 " + frappe.generate_hash(length=8),
			"bank": chuan_hoa_hoac_bao("MB"), "party_type": "Supplier", "party": tk_nhan_cua(h, hd),
			"bank_account_no": so}))
		h.stk_nhan, h.ngan_hang_nhan, h.ten_nhan = so, "MB", h.ten_ncc
	_luu(h)
	frappe.db.set_value(DT, h.name, {"nguoi_tao": "lap-thu@example.com", "fin_boi": "ketoan-thu@example.com",
		"gd_boi": "gd-thu@example.com"}, update_modified=False)
	_unc_gia(h)
	g = frappe.new_doc("Bank Transaction")
	g.date, g.bank_account, g.deposit, g.withdrawal = today(), ba, 0, tien
	g.description = "CK %s KIEM 811" % h.name.replace(".", "")
	g.reference_number = "FT-KIEM811-%s" % frappe.generate_hash(length=5)
	_luu(g)
	g.submit()
	return hd, h, g, ba


def _tao_lo(ds):
	with patch.object(lc, "_vet", lambda *a, **k: None):
		lo = lc.tao(frappe.as_json(ds))
	_DA_TAO.extend((lc.DT, ma) for ma in ([x["ma"] for x in lo["tach"]] if lo.get("tach") else [lo["ma"]]))
	return lo


def _ghi(lo, doi_tk=None, ho_so=None):
	with patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"}), \
			patch.object(lc, "_vet", lambda *a, **k: None):
		return lc.ghi_nhan_khop(lo["ma"], doi_tk, ho_so)


def _so_cai(h, g, hd, tien, ten):
	bo = hs._but_toan_cua_ho_so(h.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
	la("%s: một bút toán" % ten, len(bo), 1)
	pe = frappe.get_doc(bo[0]["doctype"], bo[0]["name"])
	la("%s: là phiếu chi" % ten, pe.doctype, "Payment Entry")
	tk_nh = frappe.db.get_value("Bank Account", g.bank_account, "account")
	gl = frappe.get_all("GL Entry", filters={"voucher_type": pe.doctype, "voucher_no": pe.name, "is_cancelled": 0},
		fields=["account", "debit", "credit", "party"])
	la("%s: Nợ đúng tài khoản phải trả, đúng nhà cung cấp của hoá đơn" % ten,
		[(r.account, float(r.debit), r.party) for r in gl if float(r.debit) > 0], [(hd.credit_to, float(tien), hd.supplier)])
	la("%s: Có đúng tài khoản ngân hàng của dòng sao kê" % ten,
		[(r.account, float(r.credit)) for r in gl if float(r.credit) > 0], [(tk_nh, float(tien))])
	la("%s: trả vào đúng hoá đơn" % ten, [(r.reference_name, float(r.allocated_amount)) for r in pe.references], [(hd.name, float(tien))])
	g.reload()
	la("%s: sao kê đã đối chiếu lõi" % ten, g.status, "Reconciled")


@ca("v816 lô chi: hồ sơ Chi từ TK công ty qua Ghi nhận các dòng đã khớp: Nợ 331 đúng hoá đơn, Có đúng ngân hàng, đủ tiền, sao kê đối chiếu lõi")
def _tkct():
	tien = 2730000
	truoc = _dem_that()
	hd, h, g, ba = _ho_so("TK cong ty", tien)
	lo = _tao_lo([h.name])
	d = lo["dong"][0]
	dung("tài khoản chi MB của ca không bị chặn vì ngân hàng",
		not any("không phải tài khoản MB" in x["cau"] for x in d["ly_do"]))
	dung("tài khoản chi của ca không bị coi là chưa rõ", not any("Chưa xác định được tài khoản chi" in x["cau"] for x in d["ly_do"]))
	kq = _ghi(lo)
	la("ghi nhận được", [(x["ho_so"], x["ok"]) for x in kq["ket_qua"]], [(h.name, 1)])
	la("hồ sơ thành Đã thanh toán", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_TRA)
	_so_cai(h, g, hd, tien, "TK công ty")
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v816 lô chi: hồ sơ Hoàn ứng có HĐ qua Ghi nhận các dòng đã khớp: phiếu chi mang đúng nhà cung cấp của hoá đơn, Nợ 331, Có đúng ngân hàng, đủ tiền")
def _hoan_ung():
	tien = 1460000
	truoc = _dem_that()
	hd, h, g, ba = _ho_so("Hoan ung HD", tien, tk_nhan_cua=lambda h, hd: h.nguoi_ung)
	lo = _tao_lo([h.name])
	d = lo["dong"][0]
	dung("tài khoản khai cho chính người ứng thì không bị chặn vì tài khoản nhận",
		not any("danh sách tài khoản" in x["cau"] for x in d["ly_do"]))
	kq = _ghi(lo)
	la("ghi nhận được", [(x["ho_so"], x["ok"]) for x in kq["ket_qua"]], [(h.name, 1)])
	_so_cai(h, g, hd, tien, "Hoàn ứng có HĐ")
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v816 lô chi: hoàn ứng mà tài khoản nhận là của nhà cung cấp (không phải người ứng) thì Bị chặn, câu gọi người ứng")
def _hoan_ung_sai_tk():
	truoc = _dem_that()
	hd, h, g, ba = _ho_so("Hoan ung HD", 1310000, tk_nhan_cua=lambda h, hd: hd.supplier)
	lo = _tao_lo([h.name])
	d = lo["dong"][0]
	la("bị chặn", d["ket_qua"], lc.CHAN)
	dung("lý do nói tài khoản của người ứng", any("người ứng" in x["cau"] for x in d["ly_do"] if x["muc"] == lc.CHAN))
	la("bản ghi thật giữ nguyên (Codex #776)", _dem_that(), truoc)


@ca("v1181 lô chi: chọn lẫn hồ sơ của hai tài khoản chi thì máy tách hai lô, mỗi lô một tài khoản, không dòng nào bị chặn vì tài khoản chung (đọc cột tk_chi, Bank Account thật)")
def _hai_nguon():
	truoc = _dem_that()
	hd, h, g, ba = _ho_so("TK cong ty", 1120000)
	hd2, h2, g2, ba2 = _ho_so("TK cong ty", 1240000)
	lo = _tao_lo([h.name, h2.name])
	la("hai lô, mỗi lô một lệnh đúng số tiền", [(x["so_dong"], x["tong"]) for x in lo["tach"]], [(1, 1120000.0), (1, 1240000.0)])
	la("mã lô khác nhau", len({x["ma"] for x in lo["tach"]}), 2)
	for x, ho in zip(lo["tach"], (h, h2)):
		man = lc._cho_man(frappe.get_doc(lc.DT, x["ma"]))
		so = frappe.db.get_value("Bank Account", ba if ho is h else ba2, "bank_account_no")
		la("%s nói đúng tài khoản chi" % x["ma"], man["chi_tu"][-4:], so[-4:])
		la("%s giữ đúng hồ sơ" % x["ma"], [d["ho_so"] for d in man["dong"]], [ho.name])
		dung("%s không bị chặn vì tài khoản chung" % x["ma"], not any("tài khoản chi chung của lô" in y["cau"] for y in man["dong"][0]["ly_do"]))
	la("bản ghi thật giữ nguyên (Codex #776)", _dem_that(), truoc)


@ca("v816 lô chi (Codex #776): hai Bank Account MB cùng MỘT tài khoản sổ cái vẫn là hai tài khoản chi, hồ sơ chọn tài khoản kia bị chặn")
def _cung_so_cai():
	from vagabond.ngan_hang import chuan_hoa_hoac_bao
	truoc = _dem_that()
	hd, h, g, ba = _ho_so("TK cong ty", 1150000)
	hd2, h2, g2, ba2 = _ho_so("TK cong ty", 1260000)
	so_cai = frappe.db.get_value("Bank Account", ba, "account")
	# ERPNext v16 chặn Bank Account công ty thứ hai trên cùng sổ cái (bench 49327366931:
	# "account is already used by"). Bản ghi cũ trước luật đó hay ghi thẳng vẫn có thể có,
	# nên ca dựng đúng dạng dữ liệu cũ bằng ignore_validate, máy vẫn phải không gộp nhầm.
	moi = frappe.get_doc({"doctype": "Bank Account", "account_name": "Kiểm 811 " + frappe.generate_hash(length=8),
		"bank": chuan_hoa_hoac_bao("MB"), "company": cong_ty(), "is_company_account": 1,
		"account": so_cai, "bank_account_no": "811" + frappe.generate_hash(length=10)})
	moi.flags.ignore_validate = True
	ba_moi = _luu(moi).name
	dung("dữ liệu cũ dựng đúng: hai Bank Account cùng sổ cái", frappe.db.count("Bank Account", {"account": so_cai}) >= 2)
	# Lô lập trước v1181: lúc lập cùng tài khoản, sau đó hồ sơ đổi sang tài khoản kia.
	frappe.db.set_value(DT, h2.name, "tk_chi", ba, update_modified=False)
	lo = _tao_lo([h.name, h2.name])
	la("cùng tài khoản: một lô", lo.get("tach"), None)
	frappe.db.set_value(DT, h2.name, "tk_chi", ba_moi, update_modified=False)
	with patch.object(lc, "_vet", lambda *a, **k: None):
		lo = lc.kiem_lai(lo["ma"])
	dong = {d["ho_so"]: d for d in lo["dong"]}
	la("hồ sơ chọn Bank Account khác trên cùng sổ cái bị chặn", dong[h2.name]["ket_qua"], lc.CHAN)
	dung("lý do nói tài khoản chi chung, gọi đúng Bank Account", any(
		"tài khoản chi chung của lô" in x["cau"] and ba_moi in x["cau"] for x in dong[h2.name]["ly_do"]))
	dung("hồ sơ đầu không bị chặn vì nguồn", not any("tài khoản chi" in x["cau"] and x["muc"] == lc.CHAN for x in dong[h.name]["ly_do"]))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v816 lô chi (Codex #776): hoàn ứng không HĐ còn chờ giám đốc (chưa có hoá đơn, dòng chưa có tài khoản) vẫn xác định được tài khoản chi")
def _hoan_ung_cho_gd():
	truoc = _dem_that()
	cty = cong_ty()
	tk, ba = _ngan_hang_gia(cty)
	ung = _ncc_gia()
	h = frappe.new_doc(DT)
	h.ma = hs._sinh_ma()
	h.loai, h.ngay, h.tk_chi = "Hoan ung", today(), ba
	h.nha_cung_cap = h.nguoi_ung = ung
	h.ten_ncc = h.ten_nguoi_ung = frappe.db.get_value("Supplier", ung, "supplier_name")
	h.trang_thai, h.da_tam_ung = hs.TT_CHO_GD, 0
	# Đúng dạng tao_hoan_ung để lại: dòng gõ tay, chưa có hoá đơn, tk_no, tk_co.
	h.append("dong", {"noi_dung": "Mua lẻ kiểm 811", "so_tien": 640000, "ma_giao_dich": "GD-KIEM811-" + frappe.generate_hash(length=5)})
	_luu(h)
	lo = _tao_lo([h.name])
	d = lo["dong"][0]
	dung("không kẹt Chưa xác định tài khoản chi", not any("Chưa xác định được tài khoản chi" in x["cau"] for x in d["ly_do"]))
	dung("không bị chặn vì ngân hàng (tài khoản chi MB của ca)", not any("không phải tài khoản MB" in x["cau"] for x in d["ly_do"]))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)
