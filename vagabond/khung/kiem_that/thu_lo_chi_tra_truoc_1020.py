"""v1026 Lô chi MB nhận phiếu trả trước nhà cung cấp, trên ERPNext thật.

Cổng kế toán H10.5: lô chi không có đường ghi sổ riêng cho khoản trả trước.
Giám đốc duyệt lô đi đúng nút "Duyệt chi" của workflow phiếu chi (chỉ ký); kế
toán bấm "Ghi nhận các dòng đã khớp" đi đúng thân của nút "Xác nhận đã chuyển
tiền". Ca chứng minh trên ERPNext và workflow thật của Frappe:
  - lô trộn phiếu trả trước với hồ sơ công nợ, MB trừ một dòng gộp: mỗi khoản
    đúng một bút toán đúng số; phiếu trả trước Nợ phải trả đúng nhà cung cấp,
    Có đúng tài khoản ngân hàng, gắn đúng đơn mua; dòng gộp đối chiếu lõi đủ;
  - một khoản không vào hai lô, bấm lại hay bấm lẻ ở phiếu không ghi lần hai;
  - tiền đã chuyển lẻ thì lô chặn, đơn mua đóng hay vượt giá trị thì chặn.

Cách ly: nhà cung cấp, đơn mua, ngân hàng, sao kê, UNC GIẢ của ca. Bench chưa
có workflow phiếu chi thì ca dựng trong điểm lưu và chỉ cho mã đang chạy ca
thấy (không ghi vào bộ nhớ đệm); site đã có thì dùng bản của site.
"""
import contextlib

import frappe
from frappe.utils import flt, today
from unittest.mock import patch

from vagabond import duyet_chi as dc
from vagabond import ho_so_tt as hs
from vagabond import lo_chi as lc
from vagabond import lo_chi_tra_truoc as tt
from vagabond import tra_tien_app
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la, dung, cong_ty
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _mon_dich_vu
from vagabond.khung.kiem_that.thu_lo_chi_816 import _ghi, _tao_lo
from vagabond.khung.kiem_that.thu_lo_chi_848 import _dong_gop_gia, _ho_so_chung, _pdf_gia
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _luu, _ncc_gia, _ngan_hang_gia

PE = "Payment Entry"


@contextlib.contextmanager
def _workflow():
	if frappe.db.exists("Workflow", dc.TEN_WORKFLOW):
		yield
		return
	states, trans = dc.khuon_workflow()
	for vai in sorted({s["allow_edit"] for s in states} | {t["allowed"] for t in trans}):
		if not frappe.db.exists("Role", vai):
			_luu(frappe.get_doc({"doctype": "Role", "role_name": vai, "desk_access": 1}))
	dc._dung_san_ten(states, trans)
	_luu(frappe.get_doc({"doctype": "Workflow", "workflow_name": dc.TEN_WORKFLOW, "document_type": PE, "is_active": 1,
		"send_email_alert": 0, "workflow_state_field": "workflow_state", "states": states,
		"transitions": [dict(t, allow_self_approval=1) for t in trans]}))
	ten = lambda dt: dc.TEN_WORKFLOW if dt == PE else None
	# Che đủ BA nơi giữ tên hàm. Thiếu workflow_action (hook on_update của "*") thì tên quy trình của ca bị ghi vào
	# Redis; ca lùi điểm lưu xong Redis vẫn giữ, mọi phiếu chi sau đó báo "Workflow not found" (bench #1192, 64 ca đỏ).
	try:
		with patch("frappe.model.workflow.get_workflow_name", ten), patch("frappe.model.meta.get_workflow_name", ten), \
			patch("frappe.workflow.doctype.workflow_action.workflow_action.get_workflow_name", ten):
			yield
		dung("quy trình của ca không lọt vào bộ nhớ đệm chung", not frappe.cache.hget("workflow", PE))
	finally:
		frappe.clear_document_cache("Workflow", dc.TEN_WORKFLOW)
		frappe.clear_cache(doctype=PE)


def _phieu(tk_ba, tien, tong=None, ncc=None):
	"""Phiếu trả trước của ca, đi đủ hai bước tới Chờ giám đốc duyệt."""
	from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
	from frappe.model.workflow import apply_workflow

	from vagabond.ngan_hang import chuan_hoa_hoac_bao

	tk, ba = tk_ba
	mon, ncc = _mon_dich_vu(), ncc or _ncc_gia()
	po = _luu(frappe.get_doc({"doctype": "Purchase Order", "supplier": ncc, "company": cong_ty(), "transaction_date": today(),
		"schedule_date": today(), "currency": "VND", "conversion_rate": 1, "items": [{"item_code": mon, "qty": 1,
			"rate": tong or tien * 2, "schedule_date": today(), "uom": frappe.db.get_value("Item", mon, "stock_uom")}]}))
	po.submit()
	nhan = _luu(frappe.get_doc({"doctype": "Bank Account", "account_name": "Nhận 1020 " + frappe.generate_hash(length=8),
		"bank": chuan_hoa_hoac_bao("MB"), "party_type": "Supplier", "party": ncc, "bank_account_no": "102" + frappe.generate_hash(length=9)}))
	pe = get_payment_entry("Purchase Order", po.name, party_amount=tien, bank_account=tk)
	pe.bank_account, pe.party_bank_account = ba, nhan.name
	pe.reference_no, pe.reference_date = "KIEM-1020", today()
	_luu(pe)
	for nut in ("Gửi kiểm tra", "Xác nhận hợp lệ"):
		apply_workflow(frappe.get_doc(PE, pe.name).as_json(), nut)
	la("phiếu chờ giám đốc", frappe.db.get_value(PE, pe.name, ["workflow_state", "docstatus"]), (dc.TT_CHO_GD, 0))
	return po, pe


def _unc(ten, ma):
	dung("đính được UNC", lc._dinh_unc_mb(ten, "unc.pdf", _pdf_gia("UNC1020" + frappe.generate_hash(length=6)), "FT" + frappe.generate_hash(length=8), ma))


def _duyet(lo):
	with patch.object(lc, "_vet", lambda *a, **k: None):
		return lc.gd_duyet(lo["ma"], lo["ban"])


def _so_cai(ten):
	return frappe.get_all("GL Entry", filters={"voucher_type": PE, "voucher_no": ten, "is_cancelled": 0},
		fields=["account", "debit", "credit", "party", "against_voucher"])


def _kiem_so_cai(po, pe, tk, tien):
	gl = _so_cai(pe.name)
	la("Nợ đúng tài khoản phải trả, đúng nhà cung cấp, đúng số", [(r.account, flt(r.debit), r.party) for r in gl if flt(r.debit) > 0],
		[(pe.paid_to, float(tien), po.supplier)])
	la("Có đúng tài khoản ngân hàng, đúng số của phiếu", [(r.account, flt(r.credit)) for r in gl if flt(r.credit) > 0], [(tk, float(tien))])
	la("đơn mua ghi nhận đã trả trước", flt(frappe.db.get_value("Purchase Order", po.name, "advance_paid")), float(tien))


def _nhan_but_toan(h):
	"""Bút toán hồ sơ đi chung lô là chứng từ của ca, không phải bản ghi thật."""
	bo = hs._but_toan_cua_ho_so(h.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
	la("hồ sơ công nợ đi chung lô có đúng một bút toán", len(bo), 1)


def _cau(d):
	return " | ".join(x["cau"] for x in d["ly_do"])


def _tu_choi(ham):
	try:
		ham()
	except frappe.ValidationError as e:
		return str(e)
	return ""


@ca("v1026 lô chi: phiếu trả trước đi chung lô với hồ sơ, giám đốc duyệt lô chỉ ký, MB trừ một dòng gộp, ghi nhận đúng Nợ/Có từng khoản, bấm lại không ghi lần hai")
def _tron_lo():
	truoc = _dem_that()
	with _workflow():
		tk_ba = _ngan_hang_gia(cong_ty())
		hd, h = _ho_so_chung(tk_ba, 1320000)
		po, pe = _phieu(tk_ba, 2475000)
		uv = [x for x in tt.ung_vien() if x["ho_so"] == pe.name]
		la("màn lập lô thấy phiếu", [(x["so_tien"], x["trang_thai"], x["don_mua"], x["co_tk"]) for x in uv], [(2475000.0, lc.HS_CHO_GD, [po.name], True)])
		lo = _tao_lo([h.name, pe.name])
		d = next(x for x in lo["dong"] if x["ho_so"] == pe.name)
		la("dòng tệp đúng số, là phiếu chi", (flt(d["so_tien"]), d["la_phieu_chi"]), (2475000.0, 1))
		dung("nội dung mang mã phiếu, ghi TRA TRUOC: %s" % d["noi_dung"], "TRA TRUOC" in d["noi_dung"])
		la("không dòng nào bị chặn: %s" % _cau(d), [x["ho_so"] for x in lo["dong"] if x["ket_qua"] == lc.CHAN], [])
		la("loại chứng từ lưu trên lô", {x.ho_so: x.loai_ct for x in frappe.get_doc(lc.DT, lo["ma"]).dong}, {h.name: lc.DT_HS, pe.name: PE})
		dung("đang ở lô thì không lập lô thứ hai", lo["ma"] in _tu_choi(lambda: _tao_lo([pe.name])))
		dung("màn lập lô không còn chào phiếu", pe.name not in [x["ho_so"] for x in lc.ung_vien()["rows"]])
		la("màn phiếu chi biết đang ở lô nào", dc.chuoi_duyet(pe.name)["lo"], lo["ma"])

		_duyet(lo)
		la("giám đốc duyệt lô: phiếu sang bước chờ chuyển tiền, chưa ghi sổ", frappe.db.get_value(PE, pe.name, ["workflow_state", "docstatus"]),
			(dc.TT_DA_DUYET_CHI, 0))
		la("chưa có bút toán", len(_so_cai(pe.name)), 0)
		kq = {x["ho_so"]: x for x in _ghi(lo)["ket_qua"]}
		la("chưa thấy tiền, chưa có UNC thì chưa ghi", kq[pe.name]["ok"], 0)

		g = _dong_gop_gia(tk_ba[1], lo["ma"], 1320000 + 2475000, 2)
		_unc(pe.name, lo["ma"])
		la("UNC nằm đúng ô của phiếu", len(tt.unc_tho(pe.name)), 1)
		la("Chia sẻ UNC đọc được", len(tra_tien_app.ds_unc(pe.name)["tep"]), 1)
		kq = _ghi(lo)
		la("ghi nhận đủ hai khoản: %s" % kq["ket_qua"], sorted(x["ok"] for x in kq["ket_qua"]), [1, 1])
		pe.reload()
		la("phiếu đã ghi sổ, giữ mã dòng gộp", (pe.docstatus, pe.workflow_state, pe.vgb_chi_ma_gd), (1, dc.TT_DA_GHI_SO, g.name))
		_kiem_so_cai(po, pe, tk_ba[0], 2475000)
		g.reload()
		la("dòng gộp tách đúng số từng khoản", sorted(flt(r.allocated_amount) for r in g.payment_entries), [1320000.0, 2475000.0])
		la("dòng gộp đối chiếu lõi đủ", g.status, "Reconciled")
		la("lô đóng", frappe.db.get_value(lc.DT, lo["ma"], "trang_thai"), lc.TT_XONG)
		so = len(_so_cai(pe.name))
		la("bấm lại ở lô", [x["ok"] for x in _ghi(lo)["ket_qua"]], [1, 1])
		la("bấm lẻ ở phiếu", dc.xac_nhan_da_chuyen(pe.name).get("da_lam_roi"), 1)
		la("không thêm bút toán", len(_so_cai(pe.name)), so)
		_nhan_but_toan(h)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1026 lô chi: tiền ra bằng dòng gộp, kế toán xác nhận NGAY TRONG phiếu trả trước: lấy đúng dòng gộp, đúng số; hồ sơ còn lại vẫn ghi nhận được sau đó")
def _xac_nhan_le():
	truoc = _dem_that()
	with _workflow():
		tk_ba = _ngan_hang_gia(cong_ty())
		hd, h = _ho_so_chung(tk_ba, 1110000)
		po, pe = _phieu(tk_ba, 990000)
		lo = _tao_lo([h.name, pe.name])
		_duyet(lo)
		g = _dong_gop_gia(tk_ba[1], lo["ma"], 2100000, 2)
		_unc(pe.name, lo["ma"])
		th = dc.tinh_hinh(pe.name)
		la("tình hình: đủ tiền theo lô", (th["du_tien"], th["lo"], th["lo_gop"], th["ghi_so_duoc"]), (1, lo["ma"], lo["ma"], 1))
		la("lấy dòng gộp, không theo số gõ tay", dc.xac_nhan_da_chuyen(pe.name, ma_giao_dich="GO-TAY")["ma_gd"], g.name)
		pe.reload()
		_kiem_so_cai(po, pe, tk_ba[0], 990000)
		g.reload()
		la("chỉ lấy phần của phiếu", (flt(g.payment_entries[0].allocated_amount), flt(g.unallocated_amount)), (990000.0, 1110000.0))
		dung("lô chưa đóng vì còn hồ sơ", frappe.db.get_value(lc.DT, lo["ma"], "trang_thai") != lc.TT_XONG)
		kq = _ghi(lo)
		la("hồ sơ còn lại ghi nhận được: %s" % kq["ket_qua"], [x["ok"] for x in kq["ket_qua"]], [1, 1])
		_nhan_but_toan(h)
		g.reload()
		la("dòng gộp hết tiền", g.status, "Reconciled")
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1026 lô chi: khoản đã chuyển lẻ thì lô chặn chuyển lần hai, vẫn ghi nhận theo dòng lẻ; đơn mua đóng hay vượt giá trị thì chặn")
def _chan():
	truoc = _dem_that()
	with _workflow():
		tk_ba = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 870000)
		lo = _tao_lo([pe.name])
		dung("chưa chuyển thì không chặn: %s" % _cau(lo["dong"][0]), lo["dong"][0]["ket_qua"] != lc.CHAN)
		_duyet(lo)
		g = _luu(frappe.get_doc({"doctype": "Bank Transaction", "date": today(), "bank_account": tk_ba[1], "deposit": 0, "withdrawal": 870000,
			"description": "APP CK %s KIEM 1020" % pe.name, "reference_number": "FT-KIEM1020-" + frappe.generate_hash(length=5)}))
		g.submit()
		with patch.object(lc, "_vet", lambda *a, **k: None):
			lo2 = lc.kiem_lai(lo["ma"])
		la("đã chuyển lẻ thì lô chặn: %s" % _cau(lo2["dong"][0]), lo2["dong"][0]["ket_qua"], lc.CHAN)
		_unc(pe.name, lo["ma"])
		la("ghi nhận theo dòng lẻ", [x["ok"] for x in _ghi(lo)["ket_qua"]], [1])
		pe.reload()
		_kiem_so_cai(po, pe, tk_ba[0], 870000)

		po2, pe2 = _phieu(tk_ba, 640000, tong=1000000)
		po3, pe3 = _phieu(tk_ba, 650000)
		frappe.db.set_value("Purchase Order", po2.name, "advance_paid", 500000, update_modified=False)
		frappe.db.set_value("Purchase Order", po3.name, "status", "Closed", update_modified=False)
		d = {x["ho_so"]: x for x in _tao_lo([pe2.name, pe3.name])["dong"]}
		dung("vượt giá trị đơn: %s" % _cau(d[pe2.name]), d[pe2.name]["ket_qua"] == lc.CHAN and "vượt giá trị" in _cau(d[pe2.name]))
		dung("đơn đã đóng: %s" % _cau(d[pe3.name]), d[pe3.name]["ket_qua"] == lc.CHAN and "đã đóng" in _cau(d[pe3.name]))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)
