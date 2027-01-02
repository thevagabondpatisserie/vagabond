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

from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import doi_soat_sepay as dss
from vagabond import ho_so_tt
from vagabond import hoan_coc as hc
from vagabond import tra_truoc_khach as tk
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la, mot_nha_cung_cap, singles_rieng
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _giao_dich, _so_thu, _tai_khoan_ca_nhan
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


@contextmanager
def _tk_giam_doc():
	"""Bank Account cá nhân do ca tạo, làm TK cá nhân Giám đốc và TK SePay trong lúc chạy ca.
	Không đổi Cài đặt, không đọc bản đồ SePay thật."""
	b = _tai_khoan_ca_nhan(_so_thu(), mot_nha_cung_cap())
	chip = [{"ma": b.name, "nhan": "KT Giám đốc", "ten_day_du": "Ngân hàng kiểm thử"}]
	with patch.object(hc, "_tk_gd", lambda: {b.name}), \
			patch.object(dss, "nhan_tai_khoan", lambda: ({b.name: "KT Giám đốc"}, list(chip), [])):
		yield b


def _hien(b, cac):
	"""Những dòng của ca còn bày ở Sao kê quỹ tạm ứng, đọc qua đúng hàm của màn."""
	rows = ho_so_tt.sepay_ocb(tai_khoan=b.name)["rows"]
	return sorted(g.name for g in cac if g.reference_number in {r["ma_giao_dich"] for r in rows})


def _chan(nhan, ham, chu):
	"""Lời gọi phải bị chặn; lùi về điểm lưu như request thật bị lùi."""
	frappe.db.savepoint("chan_1023")
	try:
		ham()
	except frappe.ValidationError as e:
		dung("%s: %s" % (nhan, e), chu in str(e))
	else:
		dung("%s phải bị chặn" % nhan, False)
	frappe.db.rollback(save_point="chan_1023")
	frappe.clear_messages()


def _dong(*cac):
	return frappe.as_json([{"name": g.name, "phan_bo": flt(g.withdrawal)} for g in cac])


def _so_bt(ten):
	return frappe.db.count("Journal Entry", {"user_remark": ["like", "%" + ten + "%"], "docstatus": ["<", 2]})


def _hoan_ung(b, g, tien):
	kq = ho_so_tt.tao_hoan_ung(tk_hoan=b.name, gui_luon=0, dong=[{"ngay_hd": str(g.date),
		"noi_dung": "Kiểm hoàn ứng 1016", "so_tien": tien, "ma_giao_dich": g.reference_number}])
	_DA_TAO.append(("Vagabond Ho So TT", kq["ma"]))
	return kq["ma"]


@ca("v1023 phiếu đã ghi sổ bằng ảnh: nối hai lệnh chuyển trả thì hết hiện ở Sao kê quỹ tạm ứng, không hoàn ứng được, sổ cái không đổi")
def _noi_sau_ghi_so():
	cty, tien, mon, khach = _nen()
	nh = _ngan_hang()
	if not khong_nem("nạp cọc GĐ 5.000.000", lambda: _nap(khach, 5000000, "gd_thu_ho")):
		return
	ten = khong_nem("gửi yêu cầu 5.000.000", lambda: _tao(khach, 5000000, nh))
	if not ten or khong_nem("ghi sổ bằng ảnh", lambda: hc.ghi_so(ten, anh=ANH)) is None:
		return
	je = frappe.db.get_value(hc.DT, ten, "phieu_ghi_so")
	with _tk_giam_doc() as b:
		a = _giao_dich(b.name, 3000000, "HOAN TIEN KIEM 1016")
		c = _giao_dich(b.name, 2000000, "HOAN TIEN KIEM 1016")
		k = _giao_dich(b.name, 1000000, "MUA HANG KIEM 1016")
		la("trước khi nối cả ba còn bày", _hien(b, (a, c, k)), sorted([a.name, c.name, k.name]))
		dung("màn hoàn ứng nhắc phiếu chưa nối",
			ten in [x["name"] for x in ho_so_tt.sepay_ocb(tai_khoan=b.name)["hoan_coc_cho"]["phieu"]])
		uv = hc.ung_vien_sao_ke(ten)
		la("màn chọn nhiều dòng, đúng số cần", (uv["chon_bo"], uv["so_tien"]), (1, 5000000.0))
		la("dòng của ca chọn được", sorted(r["name"] for r in uv["rows"] if r["dung_duoc"]), sorted([a.name, c.name, k.name]))
		_chan("thiếu tiền", lambda: hc.noi_sao_ke(ten, _dong(a)), "không khớp")
		_chan("thừa tiền", lambda: hc.noi_sao_ke(ten, _dong(a, c, k)), "không khớp")
		_chan("lấy một phần dòng", lambda: hc.noi_sao_ke(ten, frappe.as_json([
			{"name": a.name, "phan_bo": 3000000}, {"name": c.name, "phan_bo": 1500000}, {"name": k.name, "phan_bo": 500000}])),
			"lớn hơn số tiền hoàn cọc")
		kq = khong_nem("nối hai lệnh", lambda: hc.noi_sao_ke(ten, _dong(a, c)))
		la("nối xong, phiếu vẫn Đã ghi sổ", kq, {"ok": 1, "trung": 0, "loi": "", "trang_thai": hc.TT_GHI_SO})
		la("chỉ còn lệnh không liên quan", _hien(b, (a, c, k)), [k.name])
		dung("nối rồi thì hết nhắc",
			ten not in [x["name"] for x in ho_so_tt.sepay_ocb(tai_khoan=b.name)["hoan_coc_cho"]["phieu"]])
		la("màn tìm giao dịch cũng cất hai lệnh", sorted(r["ten_ban_ghi"] for r in ho_so_tt.tim_giao_dich(
			tai_khoan=b.name, chi_chua_gom=1)["rows"] if r["ten_ban_ghi"] in (a.name, c.name, k.name)), [k.name])
		la("không lập thêm bút toán", (_so_bt(ten), frappe.db.get_value(hc.DT, ten, "phieu_ghi_so")), (1, je))
		la("phiếu liệt kê đủ hai lệnh", sorted((g["name"], g["tien"]) for g in hc.chi_tiet(ten)["sao_ke"]),
			sorted([(a.name, 3000000.0), (c.name, 2000000.0)]))
		la("bấm lại thì trả trùng", hc.noi_sao_ke(ten, _dong(c, a)).get("trung"), 1)
		for g in (a, c):
			_chan("hoàn ứng lệnh %s" % int(g.withdrawal), lambda g=g: _hoan_ung(b, g, g.withdrawal), ten)
		khong_nem("lệnh không liên quan vẫn hoàn ứng được", lambda: _hoan_ung(b, k, 1000000))
		d = frappe.get_doc(hc.DT, ten)
		d.vgb_bo_sao_ke = None
		d.save(ignore_permissions=True)
		la("lưu lại phiếu không làm mất phần đã giữ", len(hc.chi_tiet(ten)["sao_ke"]), 2)
		khong_nem("bỏ nối", lambda: hc.bo_noi_sao_ke(ten))
		la("bỏ nối thì hai lệnh hiện lại", _hien(b, (a, c)), sorted([a.name, c.name]))
		la("bút toán giữ nguyên", (frappe.db.get_value(hc.DT, ten, "trang_thai"), frappe.db.get_value("Journal Entry", je, "docstatus")),
			(hc.TT_GHI_SO, 1))
		m1 = _giao_dich(b.name, 1000000, hc.noi_dung_ck(ten))
		la("lệnh mang mã mới có một phần thì máy chưa nối", hc.noi_sau_ghi_so(ten, {b.name}), False)
		m2 = _giao_dich(b.name, 4000000, hc.noi_dung_ck(ten))
		la("đủ các lệnh mang mã thì máy tự nối", hc.noi_sau_ghi_so(ten, {b.name}), True)
		la("đúng hai lệnh mang mã, không thêm bút toán", (sorted(g["name"] for g in hc.chi_tiet(ten)["sao_ke"]), _so_bt(ten)),
			(sorted([m1.name, m2.name]), 1))


@ca("v1023 phiếu chờ chuyển: kế toán nối sao kê là ghi sổ Nợ 131 / Có phải thu GĐ đúng số; lệnh đã ở hồ sơ hoàn ứng thì không nối")
def _noi_roi_ghi_so():
	cty, tien, mon, khach = _nen()
	nh = _ngan_hang()
	if not khong_nem("nạp cọc GĐ 5.000.000", lambda: _nap(khach, 5000000, "gd_thu_ho")):
		return
	ten = khong_nem("gửi yêu cầu 5.000.000", lambda: _tao(khach, 5000000, nh))
	if not ten:
		return
	with _tk_giam_doc() as b, _tk_khac() as khac:
		a = _giao_dich(b.name, 3000000, "HOAN TIEN KIEM 1016")
		c = _giao_dich(b.name, 2000000, "HOAN TIEN KIEM 1016")
		e = _giao_dich(b.name, 2000000, "MUA HANG KIEM 1016")
		x = _giao_dich(khac.name, 5000000, "HOAN TIEN KIEM 1016")
		_giao_dich(b.name, 500000, hc.noi_dung_ck(ten))
		_chan("huỷ khi đã trả khách một phần", lambda: hc.huy(ten, "khách đổi ý"), "500.000")
		hs = khong_nem("lệnh mua hàng đã lập hoàn ứng", lambda: _hoan_ung(b, e, 2000000))
		_chan("lệnh đã ở hồ sơ hoàn ứng", lambda: hc.noi_sao_ke(ten, _dong(a, e)), str(hs))
		_chan("tiền ra từ tài khoản khác", lambda: hc.noi_sao_ke(ten, _dong(x)), "TK cá nhân Giám đốc")
		la("bị chặn thì phiếu còn nguyên", (frappe.db.get_value(hc.DT, ten, "trang_thai"), _so_bt(ten)), (hc.TT_CHO, 0))
		kq = khong_nem("nối và ghi sổ", lambda: hc.noi_sao_ke(ten, _dong(a, c)))
		la("đã ghi sổ", kq, {"ok": 1, "trung": 0, "loi": "", "trang_thai": hc.TT_GHI_SO})
		kq = khong_nem("gửi lại cùng yêu cầu", lambda: hc.noi_sao_ke(ten, _dong(a, c)))
		la("gửi lại: không thêm bút toán", (kq, _so_bt(ten)), ({"ok": 1, "trung": 1, "loi": "", "trang_thai": hc.TT_GHI_SO}, 1))
	je = frappe.db.get_value(hc.DT, ten, "phieu_ghi_so")
	gl = frappe.get_all("GL Entry", filters={"voucher_type": "Journal Entry", "voucher_no": je, "is_cancelled": 0},
		fields=["account", "party_type", "party", "debit", "credit"])
	la("Nợ 131 đúng khách", sum(flt(g.debit) for g in gl if g.party_type == "Customer" and g.party == khach), 5000000.0)
	la("Có phải thu Giám đốc", sum(flt(g.credit) for g in gl if g.account == tien and not g.party), 5000000.0)
	la("một bút toán", _so_bt(ten), 1)
	la("số dư khách về 0", tk.so_du_khach(khach)["con_chua_can"], 0.0)


@contextmanager
def _tk_khac():
	yield _tai_khoan_ca_nhan(_so_thu(), mot_nha_cung_cap())


@ca("v1045 kế toán (không có quyền Cài đặt) chọn TK cá nhân Giám đốc trên phiếu: lưu được, đọc lại đúng; TK công ty, Sales bị chặn")
def _ke_toan_chon_tk():
	b, khac = _tai_khoan_ca_nhan(_so_thu(), mot_nha_cung_cap()), _tai_khoan_ca_nhan(_so_thu(), mot_nha_cung_cap())
	chip = [{"ma": b.name, "nhan": "KT Giám đốc", "ten_day_du": "Ngân hàng kiểm thử"}]
	goc = frappe.session.user

	def nguoi(vai):
		u = frappe.get_doc({"doctype": "User", "email": "kiem-1045-%s@example.invalid" % frappe.generate_hash(length=8).lower(),
			"first_name": "Kiểm 1045", "send_welcome_email": 0, "roles": [{"role": vai}]}).insert(ignore_permissions=True)
		_DA_TAO.append((u.doctype, u.name))
		return u.name
	kt, sales = nguoi("Accounts User"), nguoi("Sales User")
	with singles_rieng("Vagabond Settings"), patch.object(dss, "nhan_tai_khoan", lambda: ({}, list(chip), [])):
		try:
			# Cài đặt riêng của ca khởi đầu trống; điền toạ độ bếp giả để validate thật của Cài đặt cho lưu.
			for o, v in (("kitchen_lat", 10), ("kitchen_lng", 106)):
				frappe.db.set_single_value("Vagabond Settings", o, v)
			frappe.clear_document_cache("Vagabond Settings", "Vagabond Settings")
			frappe.set_user(kt)
			dung("kế toán không có quyền ghi Cài đặt", not frappe.has_permission("Vagabond Settings", "write"))
			la("danh sách chỉ có TK cá nhân đã nối SePay", [t["ma"] for t in hc.cac_tk_gd()], [b.name])
			khong_nem("kế toán lưu", lambda: hc.luu_tk_gd(b.name))
			la("đọc lại đúng TK", (hc._tk_gd(), (hc._tk_gd_hien() or {}).get("ma")), ({b.name}, b.name))
			_chan("TK chưa nối SePay", lambda: hc.luu_tk_gd(khac.name), "đã nối SePay")
			frappe.set_user(sales)
			_chan("Sales", lambda: hc.luu_tk_gd(b.name), "Chỉ kế toán")
			la("bị chặn thì ô giữ nguyên", hc._tk_gd(), {b.name})
			la("chỉ đổi đúng một ô, toạ độ bếp giữ nguyên",
				[flt(frappe.db.get_single_value("Vagabond Settings", o)) for o in ("kitchen_lat", "kitchen_lng")], [10.0, 106.0])
		finally:
			frappe.set_user(goc)
