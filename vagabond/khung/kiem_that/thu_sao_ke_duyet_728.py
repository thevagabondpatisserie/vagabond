"""v728 trên ERPNext thật: duyệt một nút ở màn Sao kê chưa có chứng từ.

Cổng kế toán (H10.5). Ca đối chiếu chứng từ máy lập với dòng sao kê nguồn tới số tiền, chiều Nợ/Có
và đúng tài khoản:
  - tiền đối tác về: bút toán Nợ tài khoản ngân hàng của dòng / Có tài khoản chờ tiền về của đối
    tác, đúng số tiền dòng; dòng sao kê gắn đủ, rời màn; bấm lại không lập bút toán thứ hai;
  - duyệt cả loạt: khoản lỗi lùi riêng, không chạm sổ cái, khoản khác vẫn ghi;
  - tiền khách trả trước: phiếu thu (Payment Entry) Nợ tài khoản ngân hàng / Có phải thu khách,
    mang cờ nạp trả trước, có ảnh đính kèm, gắn dòng sao kê; phiếu thanh toán hợp đồng chuyển Đã thu.
Thao tác duyệt: chỉ người có quyền ghi sổ bút toán (but_toan.QUYEN_GHI) bấm được; ca chốt người
chỉ có quyền lập bị chặn và không chứng từ nào sinh ra.

Không đọc, không sửa bản ghi thật (luật bench #592): dùng tài khoản ngân hàng, tài khoản chờ tiền
về, khách, dòng sao kê, phiếu thanh toán hợp đồng GIẢ của riêng ca; nguồn toàn hệ (tài khoản
công ty, "dòng sao kê đã có chủ", tài khoản chờ tiền về của đối tác) thay bằng nguồn của ca qua
_DongBo của ca v718 và một bản vá tk_cho_doi_tac. Ca chốt đối chiếu của dòng sao kê ngoài ca giữ
nguyên. Dữ liệu là dữ liệu giả.
"""
import json
import unittest.mock as um

import frappe
from frappe.utils import flt, today

from vagabond import but_toan_sao_ke as bsk
from vagabond import sao_ke_cho
from vagabond import sao_ke_duyet as skd
from vagabond import thu_hop_dong as thd
from vagabond import tra_truoc_khach as tt
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cau_loi, dung, la
from vagabond.khung.kiem_that.thu_sao_ke_but_toan_718 import _DongBo, _doi_chieu_khac, _hai_tk, _sao_ke, _so_cai

PNG = ("data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk"
	"+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
ANH = json.dumps([{"ten": "unc-728.png", "noi_dung": PNG}])


def _tk_cho(goc):
	"""Tài khoản chờ tiền về giả của ca (không phải ngân hàng, tiền mặt, phải thu, phải trả)."""
	tk = frappe.copy_doc(frappe.get_doc("Account", goc))
	tk.account_name = "Chờ tiền về kiểm 728 " + frappe.generate_hash(length=8)
	tk.account_number = "1139" + frappe.generate_hash(length=6)
	tk.account_type = ""
	tk.insert(ignore_permissions=True)
	_DA_TAO.append((tk.doctype, tk.name))
	return tk.name


def _cho(tk):
	"""Bản vá nguồn tài khoản chờ tiền về: OnePay và thẻ Shinhan đã khai, Grab chưa khai."""
	ds = {"onepay": (tk, "Chờ tiền về OnePay kiểm", "OnePay"), "shinhan": (tk, "Chờ tiền về thẻ Shinhan kiểm", "Thẻ - ShinhanBank")}
	return um.patch.object(sao_ke_cho, "tk_cho_doi_tac", lambda cty: dict(ds))


def _nem(nhan, ham, co_chu):
	try:
		ham()
	except Exception as e:
		frappe.clear_messages()
		dung("%s: %s" % (nhan, cau_loi(e)), co_chu in cau_loi(e))
		return
	dung(nhan + ": phải bị chặn", False)


def _gan(g):
	g = frappe.get_doc("Bank Transaction", g.name)
	return flt(g.unallocated_amount), [(r.payment_document, r.payment_entry, flt(r.allocated_amount)) for r in g.payment_entries]


def _so_cai_pe(ma):
	return sorted((r.account, flt(r.debit), flt(r.credit), r.party or "") for r in frappe.get_all("GL Entry",
		filters={"voucher_type": "Payment Entry", "voucher_no": ma, "is_cancelled": 0}, fields=["account", "debit", "credit", "party"]))


@ca("v728 bench: tiền quẹt thẻ Shinhan về: màn bày bút toán máy soạn; Duyệt và ghi sổ lập đúng Nợ ngân hàng / Có chờ tiền về, gắn đủ dòng sao kê; bấm lại không lập thêm; người chỉ có quyền lập bị chặn")
def _doi_tac():
	a, b = _hai_tk()
	cho = _tk_cho(b.account)
	with _DongBo([a], [a, b]), _cho(cho):
		g = _sao_ke(a, vao=41000000, noi_dung="Shinhan thanh toan cho MID 00000000728 ngay 02/11/2026")
		khac = _doi_chieu_khac([g.name])
		r = [x for x in sao_ke_cho.danh_sach()["rows"] if x["name"] == g.name]
		la("màn: nhóm đối tác, máy soạn, hai dòng", [(x["nhom"], x["doi_tac"], x["may_soan"], [(y["tk"], y["no"], y["co"]) for y in x["soan"]]) for x in r],
			[("doi_tac", "shinhan", 1, [(a.account, 41000000, 0), (cho, 0, 41000000)])])

		with um.patch.object(frappe, "get_roles", lambda *x, **k: ["Accounts User"]):
			_nem("người chỉ có quyền lập", lambda: skd.duyet_doi_tac(g.name), "không có quyền")
		la("bị chặn: không bút toán nào", frappe.db.count("Journal Entry", {"cheque_no": g.name}), 0)

		kq = skd.duyet_doi_tac(g.name)
		_DA_TAO.append(("Journal Entry", kq["ma"]))
		je = frappe.get_doc("Journal Entry", kq["ma"])
		la("bút toán đã ghi sổ, ngày sao kê, số tham chiếu là dòng sao kê", (je.docstatus, str(je.posting_date), je.cheque_no), (1, str(g.date), g.name))
		la("sổ cái: Nợ ngân hàng, Có chờ tiền về, đúng số", _so_cai(je.name), sorted([(a.account, 41000000.0, 0.0), (cho, 0.0, 41000000.0)]))
		la("dòng sao kê gắn đủ vào đúng bút toán", _gan(g), (0.0, [("Journal Entry", je.name, 41000000.0)]))
		dung("dòng rời màn", g.name not in [x["ten"] for x in sao_ke_cho.tien_vao(0, {a.name})])
		dung("dấu vết kế toán duyệt trên bút toán", frappe.db.count("Comment", {"reference_doctype": "Journal Entry", "reference_name": je.name,
			"content": ["like", "%kế toán duyệt%"]}) == 1)

		lai = skd.duyet_doi_tac(g.name)
		la("bấm lại: trả đúng bút toán cũ", (lai.get("da_lam_roi"), lai["ma"]), (1, je.name))
		la("vẫn một bút toán ghi sổ cho dòng", frappe.db.count("Journal Entry", {"cheque_no": g.name, "docstatus": 1}), 1)

		# Codex #670: bỏ gắn sao kê rồi duyệt lại (một nút hay cả loạt) không được ghi sổ lần hai.
		bsk.bo_gan(je.name, g.name)
		la("bỏ gắn: dòng trả lại đủ tiền", _gan(g), (41000000.0, []))
		_nem("duyệt lại sau khi bỏ gắn", lambda: skd.duyet_doi_tac(g.name), je.name)
		kq2 = skd.duyet_loat(json.dumps([g.name]))
		dung("duyệt cả loạt sau khi bỏ gắn: báo bút toán cũ", not kq2["so_ok"] and je.name in kq2["rows"][0].get("loi", ""))
		la("bỏ gắn rồi duyệt lại: vẫn một bút toán, dòng chưa gắn", (frappe.db.count("Journal Entry", {"cheque_no": g.name, "docstatus": 1}), _gan(g)),
			(1, (41000000.0, [])))
		la("đối chiếu của dòng sao kê ngoài ca giữ nguyên", _doi_chieu_khac([g.name]), khac)


@ca("v764 bench (Codex #701): tiền beFood về: màn xếp nhóm đối tác beFood, máy soạn Nợ ngân hàng / Có tài khoản chờ của hình thức BeFood; Duyệt và ghi sổ đúng số, gắn đủ dòng sao kê; người chỉ có quyền lập bị chặn")
def _befood():
	a, b = _hai_tk()
	cho = _tk_cho(b.account)
	ds = {"befood": (cho, "Chờ tiền về beFood kiểm", "BeFood")}
	with _DongBo([a], [a, b]), um.patch.object(sao_ke_cho, "tk_cho_doi_tac", lambda cty: dict(ds)):
		g = _sao_ke(a, vao=3230000, noi_dung="1000764 beFood thanh toan ky 01122026 02122026 KIEM THAT")
		khac = _doi_chieu_khac([g.name])
		r = [x for x in sao_ke_cho.danh_sach()["rows"] if x["name"] == g.name]
		la("màn: nhóm đối tác, beFood, máy soạn, hai dòng", [(x["nhom"], x["doi_tac"], x["may_soan"], [(y["tk"], y["no"], y["co"]) for y in x["soan"]]) for x in r],
			[("doi_tac", "befood", 1, [(a.account, 3230000, 0), (cho, 0, 3230000)])])
		with um.patch.object(frappe, "get_roles", lambda *x, **k: ["Accounts User"]):
			_nem("người chỉ có quyền lập", lambda: skd.duyet_doi_tac(g.name), "không có quyền")
		la("bị chặn: không bút toán nào", frappe.db.count("Journal Entry", {"cheque_no": g.name}), 0)
		kq = skd.duyet_doi_tac(g.name)
		_DA_TAO.append(("Journal Entry", kq["ma"]))
		je = frappe.get_doc("Journal Entry", kq["ma"])
		la("bút toán đã ghi sổ, số tham chiếu là dòng sao kê", (je.docstatus, je.cheque_no), (1, g.name))
		la("sổ cái: Nợ ngân hàng, Có chờ tiền về BeFood, đúng số", _so_cai(je.name), sorted([(a.account, 3230000.0, 0.0), (cho, 0.0, 3230000.0)]))
		la("dòng sao kê gắn đủ vào đúng bút toán", _gan(g), (0.0, [("Journal Entry", je.name, 3230000.0)]))
		la("đối chiếu của dòng sao kê ngoài ca giữ nguyên", _doi_chieu_khac([g.name]), khac)


@ca("v728 bench: duyệt cả loạt: hai khoản OnePay ghi sổ; khoản Grab chưa khai tài khoản chờ và khoản đã có chủ báo lý do, không sinh chứng từ")
def _loat():
	a, b = _hai_tk()
	cho = _tk_cho(b.account)
	with _DongBo([a], [a, b]) as cl, _cho(cho):
		g1 = _sao_ke(a, vao=31250000, noi_dung="PVS0000728 OnePay tam ung VAGABOND VIETQR 0h 27 11 26 den 23h59 29 11 26 KIEM THAT")
		g2 = _sao_ke(a, vao=27500000, noi_dung="PVS0000729 OnePay tam ung VAGABOND VIETQR 0h 13 11 26 den 23h59 15 11 26 KIEM THAT")
		g3 = _sao_ke(a, vao=9000000, noi_dung="Grab TT 000000728 KIEM THAT")
		g4 = _sao_ke(a, vao=1000000, noi_dung="PVS0000730 OnePay tam ung VAGABOND KIEM THAT")
		cl.chu[g4.name] = "hồ sơ thanh toán APP-KIEM-THAT"
		khac = _doi_chieu_khac([g1.name, g2.name, g3.name, g4.name])
		kq = skd.duyet_loat(json.dumps([g4.name, g3.name, g2.name, g1.name, g1.name]))
		for x in kq["rows"]:
			if x.get("ma"):
				_DA_TAO.append(("Journal Entry", x["ma"]))
		ket = {x["name"]: x for x in kq["rows"]}
		la("bốn khoản, bỏ trùng", (len(kq["rows"]), kq["so_ok"], kq["so_loi"]), (4, 2, 2))
		dung("Grab: chưa khai tài khoản chờ tiền về", "chưa khai tài khoản chờ tiền về" in ket[g3.name].get("loi", ""))
		dung("khoản đã có chủ: nói ai giữ", "APP-KIEM-THAT" in ket[g4.name].get("loi", ""))
		for g, t in ((g1, 31250000.0), (g2, 27500000.0)):
			ma = ket[g.name]["ma"]
			la("OnePay %s: sổ cái đúng" % g.name, _so_cai(ma), sorted([(a.account, t, 0.0), (cho, 0.0, t)]))
			la("OnePay %s: gắn đủ" % g.name, _gan(g), (0.0, [("Journal Entry", ma, t)]))
		la("khoản lỗi không có bút toán, dòng còn nguyên", [(frappe.db.count("Journal Entry", {"cheque_no": g.name}), _gan(g)) for g in (g3, g4)],
			[(0, (9000000.0, [])), (0, (1000000.0, []))])
		la("đối chiếu của dòng sao kê ngoài ca giữ nguyên", _doi_chieu_khac([g1.name, g2.name, g3.name, g4.name]), khac)


def _khach():
	kh = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách trả trước 728 " + frappe.generate_hash(length=6),
		"customer_type": "Company", "customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})
	kh.insert(ignore_permissions=True)
	_DA_TAO.append((kh.doctype, kh.name))
	return kh.name


def _phieu_hd(khach, so_tien):
	# Hợp đồng giả của ca: phiếu thật luôn nối hợp đồng thật, lưu phiếu kiểm liên kết (bench #670 lượt 1).
	# Số hợp đồng là khoá duy nhất: mỗi lần gọi một số riêng (ca huỷ phiếu nạp dựng hai phiếu).
	so_hd = "HD-KIEM-728-" + frappe.generate_hash(length=5)
	hd = frappe.get_doc({"doctype": thd.DT_HD, "ten": "Hợp đồng kiểm 728", "so_hop_dong": so_hd, "khach_hang": khach})
	hd.flags.ignore_links = True
	hd.flags.ignore_mandatory = True
	hd.insert(ignore_permissions=True)
	_DA_TAO.append((hd.doctype, hd.name))
	p = frappe.get_doc({"doctype": thd.DT, "ma_phieu": "PTHD-KIEM-728-" + frappe.generate_hash(length=5), "hop_dong": hd.name,
		"so_hop_dong": so_hd, "khach_hang": khach, "ten_khach": "Khách kiểm 728", "so_tien": so_tien, "da_thu": 0,
		"trang_thai": thd.TT_CHO, "gia_tri_hd": so_tien * 2, "muc_pt": 50})
	p.name = p.ma_phieu
	p.flags.ignore_links = True
	p.flags.ignore_mandatory = True
	p.insert(ignore_permissions=True)
	_DA_TAO.append((p.doctype, p.name))
	return p.name


@ca("v728 bench: tiền cọc khách: thiếu ảnh, sai khách của phiếu hợp đồng, dòng đối tác thì chặn không sinh chứng từ; đủ thì phiếu nạp trả trước ghi sổ Nợ ngân hàng / Có phải thu khách, gắn sao kê, phiếu hợp đồng Đã thu; bấm lại không lập thêm")
def _tra_truoc():
	a, b = _hai_tk()
	with _DongBo([a], [a, b]):
		kh, kh2 = _khach(), _khach()
		ph = _phieu_hd(kh, 25000000)
		g = _sao_ke(a, vao=25000000, noi_dung="TT KIEM THAT 728 PAYMENT FOR 50 PERCENT DEPOSIT CAKES")
		gd = _sao_ke(a, vao=500000, noi_dung="PVS0000731 OnePay tam ung KIEM THAT")
		khac = _doi_chieu_khac([g.name, gd.name])
		dem = lambda: frappe.db.count("Payment Entry", {"party": ["in", [kh, kh2]]})
		_nem("thiếu ảnh", lambda: skd.ghi_tra_truoc(g.name, kh, "[]", ph), "Đính ảnh")
		_nem("phiếu hợp đồng của khách khác", lambda: skd.ghi_tra_truoc(g.name, kh2, ANH, ph), "khách khác")
		_nem("dòng đối tác", lambda: skd.ghi_tra_truoc(gd.name, kh, ANH, ""), "không ghi là tiền khách trả trước")
		with um.patch.object(frappe, "get_roles", lambda *x, **k: ["Accounts User"]):
			_nem("người chỉ có quyền lập", lambda: skd.ghi_tra_truoc(g.name, kh, ANH, ph), "không có quyền")
		la("bị chặn: không phiếu nào, dòng còn nguyên", (dem(), _gan(g)), (0, (25000000.0, [])))

		kq = skd.ghi_tra_truoc(g.name, kh, ANH, ph)
		_DA_TAO.append(("Payment Entry", kq["ma"]))
		pe = frappe.get_doc("Payment Entry", kq["ma"])
		la("phiếu thu đã ghi sổ, cờ nạp trả trước, nguồn chuyển khoản công ty", (pe.docstatus, pe.get(tt.CO), pe.get(tt.O_NGUON), pe.party, flt(pe.paid_amount), pe.paid_to),
			(1, 1, "ck_cty", kh, 25000000.0, a.account))
		tk_kh = pe.paid_from
		la("sổ cái: Nợ ngân hàng, Có phải thu khách", _so_cai_pe(pe.name), sorted([(a.account, 25000000.0, 0.0, ""), (tk_kh, 0.0, 25000000.0, kh)]))
		dung("phải thu là tài khoản phải thu", frappe.db.get_value("Account", tk_kh, "account_type") == "Receivable")
		la("ảnh đính kèm", frappe.db.count("File", {"attached_to_doctype": "Payment Entry", "attached_to_name": pe.name}), 1)
		la("dòng sao kê gắn đủ vào phiếu", _gan(g), (0.0, [("Payment Entry", pe.name, 25000000.0)]))
		dung("dòng rời màn", g.name not in [x["ten"] for x in sao_ke_cho.tien_vao(0, {a.name})])
		p = frappe.get_doc(thd.DT, ph)
		la("phiếu hợp đồng Đã thu đủ", (p.trang_thai, flt(p.da_thu), str(p.ngay_thu)), (thd.TT_DA_THU, 25000000.0, str(g.date)))
		dung("phiếu nạp nằm trong số dư trả trước của khách", pe.name in [x.get("name") for x in tt.cac_phieu_nap(kh, pe.company)])

		lai = skd.ghi_tra_truoc(g.name, kh, ANH, ph)
		la("bấm lại: trả đúng phiếu cũ", (lai.get("da_lam_roi"), lai["ma"]), (1, pe.name))
		la("vẫn một phiếu", dem(), 1)

		# Codex #670 (cùng loại với bút toán): bỏ gắn sao kê của phiếu nạp rồi ghi lại không lập phiếu thứ hai.
		bt = frappe.get_doc("Bank Transaction", g.name)
		for r in list(bt.payment_entries):
			if r.payment_entry == pe.name:
				bt.remove_payment_entry(r)
		bt.flags.ignore_permissions = True
		bt.save(ignore_permissions=True)
		la("bỏ gắn phiếu nạp: dòng trả lại đủ tiền", _gan(g), (25000000.0, []))
		_nem("ghi lại sau khi bỏ gắn", lambda: skd.ghi_tra_truoc(g.name, kh, ANH, ""), pe.name)
		_nem("ghi lại cho khách khác sau khi bỏ gắn", lambda: skd.ghi_tra_truoc(g.name, kh2, ANH, ""), pe.name)
		la("bỏ gắn rồi ghi lại: vẫn một phiếu", dem(), 1)
		la("đối chiếu của dòng sao kê ngoài ca giữ nguyên", _doi_chieu_khac([g.name, gd.name]), khac)
		la("ngày phiếu là ngày sao kê", str(pe.posting_date), str(today()))


@ca("v729 bench (chị Dung 07/12): Lập bút toán dòng 131 phải chọn khách có thật; mã khách không có thì chặn bằng câu tiếng Việt, không sinh bút toán; mã đúng thì Có 131 đúng khách")
def _ben_131():
	from vagabond import but_toan as bt

	a, b = _hai_tk()
	kh = _khach()
	tk131 = frappe.db.get_value("Account", {"company": frappe.db.get_value("Account", a.account, "company"),
		"account_type": "Receivable", "is_group": 0}, "name")
	dung("có tài khoản phải thu trên bench", bool(tk131))
	dong = lambda ben: json.dumps([{"tk": a.account, "no": 1500000, "co": 0, "ben": ""}, {"tk": tk131, "no": 0, "co": 1500000, "ben": ben}])
	truoc = frappe.db.count("Journal Entry")
	_nem("chưa chọn khách", lambda: bt.tao(dong(""), mau="", ghi_so=0), "phải chọn khách hàng")
	_nem("mã khách không có", lambda: bt.tao(dong("KH-KHONG-CO-729"), mau="", ghi_so=0), "Không thấy khách hàng")
	la("bị chặn: không bút toán nào", frappe.db.count("Journal Entry"), truoc)
	kq = bt.tao(dong(kh), mau="", ghi_so=0)
	_DA_TAO.append(("Journal Entry", kq["ma"]))
	je = frappe.get_doc("Journal Entry", kq["ma"])
	la("dòng 131 mang đúng khách", [(r.account, r.party_type, r.party, flt(r.credit_in_account_currency)) for r in je.accounts if r.account == tk131],
		[(tk131, "Customer", kh, 1500000.0)])


@ca("v729 bench (Codex #670 vòng 3): ghi tiền khách trả trước kèm phiếu hợp đồng, bỏ gắn, huỷ phiếu nạp thì phiếu hợp đồng về Chờ thu, đã thu 0; ghi lại đúng khách thì Đã thu lại; huỷ bản sửa (Amend) không trừ lần nữa; phiếu hợp đồng khác giữ nguyên")
def _huy_phieu_nap():
	a, b = _hai_tk()
	with _DongBo([a], [a, b]):
		kh = _khach()
		ph = _phieu_hd(kh, 18000000)
		ph_khac = _phieu_hd(kh, 7000000)
		g = _sao_ke(a, vao=18000000, noi_dung="TT KIEM THAT 729 DEPOSIT CAKES HUY PHIEU")
		kq = skd.ghi_tra_truoc(g.name, kh, ANH, ph)
		_DA_TAO.append(("Payment Entry", kq["ma"]))
		pe = frappe.get_doc("Payment Entry", kq["ma"])
		la("phiếu nạp nhớ phiếu hợp đồng", pe.get(skd.O_PHIEU_HD), ph)
		la("phiếu hợp đồng Đã thu", (frappe.db.get_value(thd.DT, ph, "trang_thai"), flt(frappe.db.get_value(thd.DT, ph, "da_thu"))), (thd.TT_DA_THU, 18000000.0))
		# Amend trên Desk chép cả ô no_copy: huỷ bản sửa không được trừ phiếu hợp đồng lần nữa.
		ban_sua = frappe.copy_doc(pe)
		ban_sua.amended_from = pe.name
		skd.khi_huy_phieu_nap(ban_sua)
		la("huỷ bản sửa (Amend) không trừ phiếu hợp đồng", (frappe.db.get_value(thd.DT, ph, "trang_thai"), flt(frappe.db.get_value(thd.DT, ph, "da_thu"))), (thd.TT_DA_THU, 18000000.0))

		bt = frappe.get_doc("Bank Transaction", g.name)
		for r in list(bt.payment_entries):
			if r.payment_entry == pe.name:
				bt.remove_payment_entry(r)
		bt.flags.ignore_permissions = True
		bt.save(ignore_permissions=True)
		pe.reload()
		pe.flags.ignore_permissions = True
		pe.cancel()
		p = frappe.get_doc(thd.DT, ph)
		la("huỷ phiếu nạp: phiếu hợp đồng về Chờ thu, đã thu 0, xoá mã giao dịch", (p.trang_thai, flt(p.da_thu), p.ma_giao_dich or "", p.ngay_thu), (thd.TT_CHO, 0.0, "", None))
		la("sổ cái phiếu nạp đã huỷ", _so_cai_pe(pe.name), [])
		la("phiếu hợp đồng khác giữ nguyên", (frappe.db.get_value(thd.DT, ph_khac, "trang_thai"), flt(frappe.db.get_value(thd.DT, ph_khac, "da_thu"))), (thd.TT_CHO, 0.0))

		lai = skd.ghi_tra_truoc(g.name, kh, ANH, ph)
		_DA_TAO.append(("Payment Entry", lai["ma"]))
		dung("ghi lại sau huỷ lập phiếu mới", lai["ma"] != pe.name and not lai.get("da_lam_roi"))
		p = frappe.get_doc(thd.DT, ph)
		la("ghi lại: phiếu hợp đồng Đã thu đúng một lần tiền", (p.trang_thai, flt(p.da_thu)), (thd.TT_DA_THU, 18000000.0))
		la("dòng sao kê gắn phiếu mới", _gan(g), (0.0, [("Payment Entry", lai["ma"], 18000000.0)]))
