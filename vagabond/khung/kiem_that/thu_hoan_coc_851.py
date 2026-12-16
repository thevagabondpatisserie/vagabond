"""v851: hoàn cọc khách đã chuyển vào TK cá nhân Giám đốc, trên sổ cái thật.

Dựng hai phiếu nạp cọc THẬT nguồn "Tài khoản cá nhân Giám đốc" qua đúng cửa
app (`tao_phieu_nap`, `ghi_so_phieu_nap`), gửi yêu cầu hoàn qua `hoan_coc.tao`,
ghi sổ đơn trong lúc yêu cầu còn chờ (đơn không được cấn vào phần chờ hoàn),
rồi kế toán đính ảnh và ghi sổ hoàn (`hoan_coc.ghi_so`), để chính ERPNext chạy
`reconcile_against_document`. Đọc lại GL, Journal Entry Account, Payment Ledger
và số dư từng bước.

Cổng H10.5: bút toán hoàn Nợ 131 đúng khách / Có tài khoản phải thu Giám đốc
thu hộ đúng số tiền; dòng cọc bị cấn đúng phần hoàn; số dư khách khớp.
Chạy trong điểm lưu của nen.py, commit bị khoá, dữ liệu giả, không đụng bản
ghi thật (khách, ngân hàng, phiếu đều do ca tạo).
"""

import frappe
from frappe.utils import flt

from vagabond import hoan_coc as hc
from vagabond import tra_truoc_khach as tk
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_tra_truoc_khach_607 import ANH, _don, _nap, _nen


def _ngan_hang():
	ten = "Ngân hàng kiểm 851"
	if not frappe.db.exists("Bank", ten):
		b = frappe.get_doc({"doctype": "Bank", "bank_name": ten})
		b.insert(ignore_permissions=True)
		_DA_TAO.append((b.doctype, b.name))
	return ten


def _ma():
	return "kiem-851-" + frappe.generate_hash(length=20).lower()


def _tao(khach, so, nh):
	kq = hc.tao(khach, so, "tra_du", nh, "0123 456 789", "Nguyen Van Mau", ma_lan=_ma())
	_DA_TAO.append((hc.DT, kq["name"]))
	return kq["name"]


@ca("v851 hoàn cọc: khoá phần chờ hoàn, đơn không cấn vào, ghi sổ Nợ 131 / Có phải thu GĐ, cấn đúng dòng cọc")
def _hoan_coc():
	cty, tien, mon, khach = _nen()
	nh = _ngan_hang()
	je1 = khong_nem("nạp cọc GĐ 600.000", lambda: _nap(khach, 600000, "gd_thu_ho"))
	je2 = khong_nem("nạp cọc GĐ 400.000", lambda: _nap(khach, 400000, "gd_thu_ho"))
	if not (je1 and je2):
		return
	toi_da, con, _s = hc._toi_da(khach)
	la("cọc GĐ hoàn được tối đa", (toi_da, con), (1000000.0, 1000000.0))

	# Yêu cầu hoàn 700.000: khả dụng còn 300.000, đơn 400.000 bị chặn.
	ten = khong_nem("Sales gửi yêu cầu hoàn 700.000", lambda: _tao(khach, 700000, nh))
	if not ten:
		return
	d = frappe.get_doc(hc.DT, ten)
	la("phiếu chờ chuyển, nội dung có mã", (d.trang_thai, d.noi_dung_ck), (hc.TT_CHO, hc.noi_dung_ck(ten)))
	s = tk.so_du_khach(khach)
	la("khả dụng trừ phần chờ hoàn", (s["kha_dung"], s["hoan_cho"]), (300000.0, 700000.0))
	try:
		_don(cty, mon, khach, 400000)
	except frappe.ValidationError as e:
		dung("đơn vượt phần còn lại bị chặn", "chỉ còn" in str(e))
	else:
		dung("đơn 400.000 phải bị chặn khi 700.000 đang chờ hoàn", False)
	try:
		_tao(khach, 400000, nh)
	except frappe.ValidationError as e:
		dung("yêu cầu thứ hai vượt phần còn lại bị chặn", "tối đa" in str(e))
	else:
		dung("yêu cầu thứ hai 400.000 phải bị chặn", False)

	# Đơn 300.000 ghi sổ trong lúc yêu cầu còn chờ: không cấn vào phần chờ hoàn.
	hd = khong_nem("lưu đơn 300.000 trả bằng số dư", lambda: _don(cty, mon, khach, 300000))
	if not hd:
		return
	if khong_nem("ghi sổ đơn 300.000", lambda: hd.submit()) is None and hd.docstatus != 1:
		return
	hd.reload()
	la("đơn cấn đủ", flt(hd.total_advance), 300000.0)
	la("cọc còn đủ cho yêu cầu", sum(r["con"] for r in hc.dong_coc(khach)), 700000.0)

	# Chưa có ảnh thì kế toán không ghi sổ được khi còn Chờ chuyển.
	try:
		hc.ghi_so(ten)
	except frappe.ValidationError as e:
		dung("thiếu ảnh bị chặn", "Đính ảnh" in str(e))
	else:
		dung("ghi sổ thiếu ảnh phải bị chặn", False)
	if khong_nem("kế toán đính ảnh, ghi sổ hoàn", lambda: hc.ghi_so(ten, anh=ANH)) is None:
		return
	d.reload()
	la("phiếu đã ghi sổ", d.trang_thai, hc.TT_GHI_SO)
	dung("có ảnh chuyển khoản", frappe.db.count("File", {"attached_to_doctype": hc.DT, "attached_to_name": ten}) >= 1)
	je = frappe.get_doc("Journal Entry", d.phieu_ghi_so)
	la("bút toán đã ghi sổ", je.docstatus, 1)
	gl = frappe.get_all("GL Entry", filters={"voucher_type": "Journal Entry", "voucher_no": je.name, "is_cancelled": 0},
		fields=["account", "party_type", "party", "debit", "credit"])
	la("Nợ 131 đúng khách 700.000",
		sum(flt(g.debit) for g in gl if g.party_type == "Customer" and g.party == khach), 700000.0)
	la("Có phải thu GĐ 700.000", sum(flt(g.credit) for g in gl if g.account == tien and not g.party), 700000.0)
	la("không dòng nào khác", round(sum(flt(g.debit) - flt(g.credit) for g in gl)), 0)
	ref = frappe.get_all("Journal Entry Account",
		filters={"parent": ["in", [je1.name, je2.name]], "reference_name": je.name},
		fields=["credit_in_account_currency"])
	la("dòng cọc mang tham chiếu bút toán hoàn đúng 700.000", sum(flt(r.credit_in_account_currency) for r in ref), 700000.0)
	ple = frappe.get_all("Payment Ledger Entry", filters={"against_voucher_no": je.name, "delinked": 0},
		fields=["amount"])
	la("sổ công nợ bút toán hoàn về 0", round(sum(flt(p.amount) for p in ple)), 0)
	s = tk.so_du_khach(khach)
	la("số dư sau hoàn", (s["con_chua_can"], s["da_hoan"], s["da_tru"], s["hoan_cho"]), (0.0, 700000.0, 300000.0, 0.0))
	la("không còn gì để hoàn", hc._toi_da(khach)[0], 0.0)
	la("ghi sổ lại thì trả trùng, không lập thêm", hc.ghi_so(ten), {"ok": 1, "trung": 1})
	la("một bút toán hoàn", frappe.db.count("Journal Entry", {"user_remark": ["like", "%" + ten + "%"], "docstatus": 1}), 1)


@ca("v851 huỷ yêu cầu hoàn cọc: phần tiền trở lại số dư, phiếu đã huỷ không ghi sổ được")
def _huy():
	cty, tien, mon, khach = _nen()
	nh = _ngan_hang()
	if not khong_nem("nạp cọc GĐ 500.000", lambda: _nap(khach, 500000, "gd_thu_ho")):
		return
	ten = khong_nem("gửi yêu cầu 500.000", lambda: _tao(khach, 500000, nh))
	if not ten:
		return
	la("khả dụng 0 khi chờ", tk.so_du_khach(khach)["kha_dung"], 0.0)
	khong_nem("huỷ yêu cầu", lambda: hc.huy(ten, "khách đổi ý giữ cọc"))
	la("số dư trở lại", tk.so_du_khach(khach)["kha_dung"], 500000.0)
	try:
		hc.ghi_so(ten, anh=ANH)
	except frappe.ValidationError as e:
		dung("phiếu huỷ không ghi sổ", "đã huỷ" in str(e))
	else:
		dung("phiếu huỷ phải bị chặn ghi sổ", False)
