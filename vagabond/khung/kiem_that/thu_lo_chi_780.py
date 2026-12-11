"""v780 Lô chi MB trên ERPNext thật.

Cổng kế toán H10.5: lô chi không lập bút toán riêng. Nút "Ghi nhận các dòng đã
khớp" gọi đúng điều kiện v727 và đúng thân ghi nhận của kế toán; ca này chứng
minh trên ERPNext thật:
  - hồ sơ Đã duyệt có UNC, đúng một dòng sao kê: Nợ 331 đúng hoá đơn, Có đúng
    tài khoản ngân hàng của dòng sao kê, đủ tiền, sao kê đối chiếu lõi;
  - hồ sơ còn Chờ giám đốc (tiền đã đi trước) thì KHÔNG ghi sổ;
  - lập lô và kiểm đọc đúng cột thật của Purchase Invoice Item, Bank Account,
    Bank Transaction (sổ mẫu lỗi loại 10), hồ sơ thiếu tài khoản bị chặn;
  - lô sang bản mới khi sửa tài khoản nhận, kế toán duyệt bản cũ bị từ chối.

Cách ly: dựng hồ sơ, nhà cung cấp, ngân hàng, sao kê GIẢ của ca theo đúng cách
ca v727; thư báo nhà cung cấp và dòng thời gian lô bị chặn trong ca.
"""
import frappe
from unittest.mock import patch

from vagabond import ho_so_tt as hs
from vagabond import lo_chi as lc
from vagabond.khung.kiem_that.nen import ca, la, dung, _DA_TAO
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _cho_giam_doc, _dem_that

DT = "Vagabond Ho So TT"


def _tao_lo(ds):
	with patch.object(lc, "_vet", lambda *a, **k: None):
		lo = lc.tao(frappe.as_json(ds))
	_DA_TAO.append((lc.DT, lo["ma"]))
	return lo


@ca("v780 lô chi: Ghi nhận các dòng đã khớp ghi sổ đúng hồ sơ đã duyệt (Nợ 331 đúng hoá đơn, Có đúng ngân hàng, sao kê đối chiếu lõi); hồ sơ chờ giám đốc không ghi")
def _ghi_nhan_khop():
	tien = 3170000
	truoc = _dem_that()
	hd, h, g = _cho_giam_doc(tien)
	frappe.db.set_value(DT, h.name, {"trang_thai": hs.TT_DA_DUYET, "gd_boi": "gd-thu@example.com"}, update_modified=False)
	hd2, h2, g2 = _cho_giam_doc(1850000)
	lo = _tao_lo([h.name, h2.name])
	la("lô hai dòng", lo["so_dong"], 2)
	dong = {d["ho_so"]: d for d in lo["dong"]}
	la("hồ sơ chưa khai tài khoản nhận của nhà cung cấp thì Bị chặn", dong[h.name]["ket_qua"], lc.CHAN)
	dung("lý do nói tài khoản nhận", any("tài khoản" in x["cau"] for x in dong[h.name]["ly_do"] if x["muc"] == lc.CHAN))
	la("đã thấy tiền ra đúng số, hồ sơ đã duyệt: khớp", dong[h.name]["sau_chi"], "khop")
	la("tiền đã ra, hồ sơ chờ giám đốc", dong[h2.name]["sau_chi"], "cho_gd")
	with patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"}), \
			patch.object(lc, "_vet", lambda *a, **k: None):
		kq = lc.ghi_nhan_khop(lo["ma"])
	bo = hs._but_toan_cua_ho_so(h.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
	bo2 = hs._but_toan_cua_ho_so(h2.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo2)
	la("kết quả từng dòng", sorted((x["ho_so"], x["ok"]) for x in kq["ket_qua"]), sorted([(h.name, 1), (h2.name, 0)]))
	la("hồ sơ đã duyệt thành Đã thanh toán", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_TRA)
	la("hồ sơ chờ giám đốc giữ nguyên", frappe.db.get_value(DT, h2.name, "trang_thai"), hs.TT_CHO_GD)
	la("hồ sơ chờ giám đốc không có bút toán", bo2, [])
	la("một bút toán", len(bo), 1)
	pe = frappe.get_doc(bo[0]["doctype"], bo[0]["name"])
	tk_nh = frappe.db.get_value("Bank Account", g.bank_account, "account")
	gl = frappe.get_all("GL Entry", filters={"voucher_type": pe.doctype, "voucher_no": pe.name, "is_cancelled": 0},
		fields=["account", "debit", "credit", "party"])
	la("Nợ đúng tài khoản phải trả của hoá đơn", [(r.account, float(r.debit), r.party) for r in gl if float(r.debit) > 0],
		[(hd.credit_to, float(tien), hd.supplier)])
	la("Có đúng tài khoản ngân hàng của dòng sao kê", [(r.account, float(r.credit)) for r in gl if float(r.credit) > 0], [(tk_nh, float(tien))])
	la("trả vào đúng hoá đơn", [(r.reference_name, float(r.allocated_amount)) for r in pe.references], [(hd.name, float(tien))])
	g.reload()
	la("sao kê đã đối chiếu lõi", g.status, "Reconciled")
	g2.reload()
	dung("sao kê của hồ sơ chờ giám đốc chưa đối chiếu", g2.status != "Reconciled")
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v780 lô chi: sửa tài khoản nhận trên hồ sơ thì lô sang bản mới, kế toán duyệt bản cũ bị từ chối")
def _ban_moi():
	hd, h, g = _cho_giam_doc(2210000)
	hd2, h2, g2 = _cho_giam_doc(1430000)
	lo = _tao_lo([h.name, h2.name])
	la("bản đầu", lo["ban"], 1)
	frappe.db.set_value(DT, h.name, "stk_nhan", "0007770001", update_modified=False)
	loi = ""
	with patch.object(lc, "_vet", lambda *a, **k: None):
		try:
			lc.ke_toan_duyet(lo["ma"], 1)
		except Exception as e:
			loi = str(e)
	dung("từ chối bản cũ, nhận '%s'" % loi, "bản 2" in loi)
	la("lô đã sang bản 2", frappe.db.get_value(lc.DT, lo["ma"], "ban"), 2)
	la("chưa có lần duyệt kế toán", frappe.db.get_value(lc.DT, lo["ma"], "ke_toan_ban") or 0, 0)
