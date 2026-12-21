"""v925 trên ERPNext thật: ngân hàng tự trừ nợ thẻ tín dụng (anh Việt chọn 21/12/2026, bỏ hồ sơ thanh toán).

Cổng kế toán (H10.5). Ca đối chiếu bút toán máy lập với dòng sao kê nguồn tới số tiền, chiều Nợ/Có
và đúng tài khoản: khoản tiền ra đúng số Đến hạn thanh toán của kỳ sao kê thẻ thành bút toán Nợ
phải trả thẻ / Có tài khoản ngân hàng của dòng, đúng số, dòng sao kê gắn đủ; bấm lại không lập thêm;
dòng thứ hai cùng số cùng kỳ không trả nợ lần hai; khoản khác số không soạn.
Thao tác duyệt: chỉ người có quyền ghi sổ bút toán (but_toan.QUYEN_GHI) bấm được; người chỉ có quyền
lập bị chặn và không chứng từ nào sinh ra.

Không đọc, không sửa bản ghi thật (luật bench #592): tài khoản ngân hàng, tài khoản phải trả thẻ,
dòng sao kê là đồ GIẢ của riêng ca; kỳ sao kê thẻ thay bằng kỳ giả qua bản vá ky_sao_ke_the,
tài khoản phải trả thẻ qua bản vá tk_phai_tra_the; nguồn toàn hệ thay qua _DongBo của ca v718.
Ca chốt đối chiếu của dòng sao kê ngoài ca giữ nguyên. Dữ liệu là dữ liệu giả.
"""
import json
import unittest.mock as um

import frappe
from frappe.utils import add_days, today

from vagabond import sao_ke_cho
from vagabond import sao_ke_duyet as skd
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_sao_ke_but_toan_718 import _DongBo, _doi_chieu_khac, _hai_tk, _nem, _sao_ke, _so_cai
from vagabond.khung.kiem_that.thu_sao_ke_duyet_728 import _gan


def _tk_the(goc):
	"""Tài khoản phải trả thẻ giả của ca (không phải ngân hàng, tiền mặt, phải thu, phải trả)."""
	tk = frappe.copy_doc(frappe.get_doc("Account", goc))
	tk.account_name = "Phải trả thẻ kiểm 925 " + frappe.generate_hash(length=8)
	tk.account_number = "3419" + frappe.generate_hash(length=6)
	tk.account_type = ""
	tk.insert(ignore_permissions=True)
	_DA_TAO.append((tk.doctype, tk.name))
	return tk.name


def _ky(den_han):
	return [{"ma": "DSN-KIEM-925", "den_han": den_han, "tu": add_days(today(), -10), "den": add_days(today(), 5),
		"nhan": "Sao kê thẻ kiểm 925"}]


def _vaa(tk, den_han):
	return (um.patch.object(sao_ke_cho, "ky_sao_ke_the", lambda cty: _ky(den_han)),
		um.patch.object(sao_ke_cho, "tk_phai_tra_the", lambda cty: tk))


@ca("v925 bench: ngân hàng tự trừ nợ thẻ đúng số Đến hạn: màn bày Nợ phải trả thẻ / Có ngân hàng; Duyệt và ghi sổ đúng số, gắn đủ dòng sao kê; bấm lại không lập thêm; dòng thứ hai cùng số không trả nợ lần hai; người chỉ có quyền lập bị chặn")
def _tra_no():
	a, b = _hai_tk()
	the = _tk_the(b.account)
	p1, p2 = _vaa(the, 38384995)
	with _DongBo([a], [a, b]), p1, p2:
		g = _sao_ke(a, ra=38384995, noi_dung="TRICH NO TU DONG THE TIN DUNG KIEM THAT 925")
		g2 = _sao_ke(a, ra=38384995, noi_dung="CHUYEN TIEN TRA THE KIEM THAT 925")
		lech = _sao_ke(a, ra=1000000, noi_dung="TRICH NO KHAC KIEM THAT 925")
		khac = _doi_chieu_khac([g.name, g2.name, lech.name])
		r = {x["name"]: x for x in sao_ke_cho.danh_sach()["rows"] if x["name"] in (g.name, lech.name)}
		la("màn: nhóm trả nợ thẻ, máy soạn Nợ phải trả thẻ / Có ngân hàng", (r[g.name]["nhom"], r[g.name]["may_soan"],
			[(y["tk"], y["no"], y["co"]) for y in r[g.name]["soan"]]), ("tra_no_the", 1, [(the, 38384995, 0), (a.account, 0, 38384995)]))
		la("khoản khác số không soạn", (r[lech.name]["nhom"] != "tra_no_the", r[lech.name]["may_soan"]), (True, 0))

		with um.patch.object(frappe, "get_roles", lambda *x, **k: ["Accounts User"]):
			_nem("người chỉ có quyền lập", lambda: skd.duyet_doi_tac(g.name), "không có quyền")
		la("bị chặn: không bút toán nào", frappe.db.count("Journal Entry", {"cheque_no": g.name}), 0)

		kq = skd.duyet_doi_tac(g.name)
		_DA_TAO.append(("Journal Entry", kq["ma"]))
		je = frappe.get_doc("Journal Entry", kq["ma"])
		la("bút toán đã ghi sổ, ngày sao kê, số tham chiếu là dòng sao kê", (je.docstatus, str(je.posting_date), je.cheque_no), (1, str(g.date), g.name))
		la("sổ cái: Nợ phải trả thẻ, Có ngân hàng, đúng số", _so_cai(je.name), sorted([(the, 38384995.0, 0.0), (a.account, 0.0, 38384995.0)]))
		la("dòng sao kê gắn đủ vào đúng bút toán", _gan(g), (0.0, [("Journal Entry", je.name, 38384995.0)]))
		dung("dấu vết kế toán duyệt", frappe.db.count("Comment", {"reference_doctype": "Journal Entry", "reference_name": je.name,
			"content": ["like", "%kế toán duyệt%"]}) == 1)

		lai = skd.duyet_doi_tac(g.name)
		la("bấm lại: trả đúng bút toán cũ", (lai.get("da_lam_roi"), lai["ma"]), (1, je.name))

		# Dòng thứ hai cùng số của cùng kỳ: đã có bút toán trả nợ nên chỉ nhắc gắn sao kê, không ghi sổ lần hai.
		r2 = [x for x in sao_ke_cho.danh_sach()["rows"] if x["name"] == g2.name][0]
		la("dòng thứ hai: không soạn, chỉ ra bút toán cũ", (r2["may_soan"], r2.get("but_toan_co_san")), (0, je.name))
		_nem("duyệt dòng thứ hai", lambda: skd.duyet_doi_tac(g2.name), je.name)
		kq2 = skd.duyet_loat(json.dumps([g2.name, lech.name]))
		la("duyệt cả loạt dòng hai và khoản khác số: không ghi gì", kq2["so_ok"], 0)
		la("vẫn một bút toán Nợ phải trả thẻ", frappe.db.sql("select count(distinct parent) from `tabJournal Entry Account` a join `tabJournal Entry` j on j.name=a.parent "
			"where j.docstatus=1 and a.account=%s and a.debit_in_account_currency>0", (the,))[0][0], 1)
		la("dòng hai và khoản khác số còn nguyên", [_gan(x) for x in (g2, lech)], [(38384995.0, []), (1000000.0, [])])
		la("đối chiếu của dòng sao kê ngoài ca giữ nguyên", _doi_chieu_khac([g.name, g2.name, lech.name]), khac)
