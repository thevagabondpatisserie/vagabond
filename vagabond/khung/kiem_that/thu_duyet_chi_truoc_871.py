"""v871: Duyệt chi trước (đề nghị nạp tiền) trên Document và sổ cái THẬT.

Anh Việt chốt 16/12/2026: Marketing đề nghị nạp tiền trước (ZBS, ShopeeFood,
Google), chỉ kế toán duyệt, không qua Thu mua và giám đốc, không chặn 500.000 đ.
Kế toán duyệt thì máy soạn hồ sơ chi thẳng, đi thẳng Đã duyệt; khoản là trả
trước nhà cung cấp chờ hoá đơn (luồng v551).

Cổng H10.5: ghi nhận đã thanh toán sinh phiếu chi Nợ 331 đúng nhà cung cấp /
Có ngân hàng, đúng số tiền phiếu đề nghị, không dòng chi phí. Mọi chứng từ
lùi về điểm lưu của nen.py; tên, số tài khoản là dữ liệu giả.
"""
import frappe
from frappe.utils import flt, today

from vagabond import de_nghi_chi as dc
from vagabond import ho_so_tt as hs
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, khong_nem, la, mot_nha_cung_cap, so_cai_cua
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _giao_dich_ngan_hang, _tk_ngan_hang, _unc_gia

TIEN = 1250000.0  # trên trần 500.000 của Thanh toán nội bộ thường


def _ngan_hang():
	ten = frappe.db.get_value("Bank", {}, "name")
	if ten:
		return ten
	b = frappe.get_doc({"doctype": "Bank", "bank_name": "Ngân hàng thử 851"})
	b.insert(ignore_permissions=True)
	_DA_TAO.append((b.doctype, b.name))
	return b.name


def _phieu_dct(ncc):
	"""Lập và gửi một phiếu Duyệt chi trước qua đúng cửa màn hình (dc.tao)."""
	r = dc.tao(frappe.as_json({
		"loai_nghiep_vu": dc.NV_DUYET_TRUOC,
		"ngay_can_tt": today(),
		"hinh_thuc": dc.HT_NCC, "nha_cung_cap": ncc,
		"phuong_thuc": dc.PT_CHUYEN_KHOAN,
		"ten_tk": "CONG TY THU 851", "so_tk": "000085100001", "ngan_hang": _ngan_hang(),
		"cac_khoan": [
			{"noi_dung": "Nạp quảng cáo thử 851", "so_tien": 1000000, "phan_loai": "Quảng cáo-marketing"},
			{"noi_dung": "Nạp tin nhắn thử 851", "so_tien": 250000, "phan_loai": "Quảng cáo-marketing"},
		],
	}), gui_luon=1)
	_DA_TAO.append((dc.DT, r["ma"]))
	return frappe.get_doc(dc.DT, r["ma"])


def _so_app(ma):
	return frappe.db.sql("""select count(distinct d.parent) from `tabVagabond Ho So TT Dong` d
		where d.parenttype = 'Vagabond Ho So TT' and d.de_nghi_chi = %s""", (ma,))[0][0]


@ca("v871 Duyệt chi trước: gửi thẳng kế toán, không biên nhận, không chặn 500.000 đ")
def _gui():
	ncc = mot_nha_cung_cap()
	if not ncc:
		dung("site thử có nhà cung cấp", False)
		return
	p = khong_nem("lập và gửi phiếu 1.250.000 không biên nhận", lambda: _phieu_dct(ncc))
	if not p:
		return
	la("đi thẳng kế toán, bỏ Thu mua", p.trang_thai, dc.TT_CHO_KE_TOAN)
	la("tổng cộng từ bảng kê", flt(p.tong_tien), TIEN)
	la("loại chứng từ đặt sẵn", sorted({d.loai_chung_tu or "" for d in p.cac_khoan}),
		[dc.CT_DUYET_TRUOC] if frappe.db.exists(dc.DM_CT, dc.CT_DUYET_TRUOC) else [""])
	la("không nằm trong hàng chờ đối soát của phiếu", p.name in [r["name"] for r in dc._phieu_cho_chi()], False)


@ca("v871 kế toán duyệt: máy soạn một hồ sơ chi Đã duyệt, bấm lại không sinh hồ sơ thứ hai")
def _duyet():
	ncc = mot_nha_cung_cap()
	p = khong_nem("lập phiếu", lambda: _phieu_dct(ncc)) if ncc else None
	if not p:
		return
	try:
		dc.duyet(p.name)
	except frappe.ValidationError as e:
		dung("thiếu tài khoản chi thì chặn", "tài khoản" in str(e))
	else:
		raise AssertionError("Duyệt không chọn tài khoản chi vẫn qua")
	p.reload()
	la("chưa đổi trạng thái", (p.trang_thai, p.ho_so_tt or ""), (dc.TT_CHO_KE_TOAN, ""))

	tk = _tk_ngan_hang(cong_ty())
	kq = khong_nem("kế toán duyệt", lambda: dc.duyet(p.name, tk_chi=tk)) or {}
	p.reload()
	la("phiếu hoàn tất, trỏ hồ sơ", (p.trang_thai, bool(p.ho_so_tt), kq.get("ho_so_tt")), (dc.TT_HOAN_TAT, True, p.ho_so_tt))
	if not p.ho_so_tt:
		return
	_DA_TAO.append(("Vagabond Ho So TT", p.ho_so_tt))
	h = frappe.get_doc("Vagabond Ho So TT", p.ho_so_tt)
	la("hồ sơ chi từ TK công ty, Đã duyệt, không chữ ký giám đốc",
		(h.loai, h.trang_thai, h.tk_chi, h.nha_cung_cap, h.gd_boi or "", bool(h.fin_boi)),
		(hs.LOAI_TKCT, hs.TT_DA_DUYET, tk, ncc, "", True))
	la("từng khoản trả trước chờ hoá đơn, đúng tiền, nối phiếu",
		sorted((flt(d.so_tien), d.cho_hoa_don, d.de_nghi_chi) for d in h.dong),
		sorted([(250000.0, 1, p.name), (1000000.0, 1, p.name)]))
	la("tổng hồ sơ đúng tiền phiếu", flt(h.tong_tien), TIEN)

	try:
		dc.duyet(p.name, tk_chi=tk)
	except frappe.ValidationError:
		pass
	else:
		raise AssertionError("Bấm duyệt lần hai vẫn qua")
	la("bấm lại không thêm hồ sơ", _so_app(p.name), 1)

	# Lỗi giữa chừng: hồ sơ đã ghi mà phiếu chưa đổi. Bấm lại phải dùng hồ sơ cũ.
	frappe.db.set_value(dc.DT, p.name, {"trang_thai": dc.TT_CHO_KE_TOAN, "ho_so_tt": None})
	khong_nem("bấm lại sau lỗi giữa chừng", lambda: dc.duyet(p.name, tk_chi=tk))
	la("dùng lại hồ sơ cũ", (frappe.db.get_value(dc.DT, p.name, "ho_so_tt"), _so_app(p.name)), (h.name, 1))

	# Codex #824 P2: lỗi rơi SAU khi hồ sơ đã ghi nhưng TRƯỚC bước Đã duyệt (hồ sơ còn
	# Chờ giám đốc). Bấm lại phải làm nốt bước duyệt, không để phiếu Hoàn tất mà hồ
	# sơ kẹt chờ giám đốc.
	frappe.db.set_value("Vagabond Ho So TT", h.name, {"trang_thai": hs.TT_CHO_GD, "fin_boi": None})
	frappe.db.set_value(dc.DT, p.name, {"trang_thai": dc.TT_CHO_KE_TOAN, "ho_so_tt": None})
	khong_nem("bấm lại khi hồ sơ kẹt Chờ giám đốc", lambda: dc.duyet(p.name, tk_chi=tk))
	h.reload()
	la("hồ sơ cũ được duyệt nốt, có chữ ký kế toán, không giám đốc",
		(h.trang_thai, bool(h.fin_boi), h.gd_boi or "", _so_app(p.name), frappe.db.get_value(dc.DT, p.name, "trang_thai")),
		(hs.TT_DA_DUYET, True, "", 1, dc.TT_HOAN_TAT))


@ca("v871 H10.5: ghi nhận đã chi ra phiếu chi Nợ 331 đúng nhà cung cấp / Có ngân hàng, đúng 1.250.000")
def _so_cai():
	ncc = mot_nha_cung_cap()
	p = khong_nem("lập phiếu", lambda: _phieu_dct(ncc)) if ncc else None
	if not p:
		return
	cty = cong_ty()
	tk = _tk_ngan_hang(cty)
	khong_nem("kế toán duyệt", lambda: dc.duyet(p.name, tk_chi=tk))
	p.reload()
	if not p.ho_so_tt:
		dung("có hồ sơ chi", False)
		return
	_DA_TAO.append(("Vagabond Ho So TT", p.ho_so_tt))
	h = frappe.get_doc("Vagabond Ho So TT", p.ho_so_tt)
	_unc_gia(h)
	_giao_dich_ngan_hang(h.name, TIEN, cty)
	kq = khong_nem("ghi nhận đã thanh toán", lambda: hs.danh_dau_da_tra(h.name, gui_thu=0)) or {}
	ten = [t for t in (kq.get("but_toan") or "").split(", ") if t]
	for t in ten:
		_DA_TAO.append(("Payment Entry" if frappe.db.exists("Payment Entry", t) else "Journal Entry", t))
	dung("sinh đúng một phiếu chi", len(ten) == 1 and bool(frappe.db.exists("Payment Entry", ten[0])))
	if len(ten) != 1 or not frappe.db.exists("Payment Entry", ten[0]):
		return
	pe = frappe.get_doc("Payment Entry", ten[0])
	la("phiếu chi trả trước đúng NCC, chưa phân bổ",
		(pe.payment_type, pe.party_type, pe.party, flt(pe.paid_amount), flt(pe.unallocated_amount)),
		("Pay", "Supplier", ncc, TIEN, TIEN))
	gl = so_cai_cua(pe)
	tk_nh = frappe.db.get_value("Bank Account", tk, "account")
	la("Nợ phải trả đúng NCC", sum(flt(g["debit"]) for g in gl if g.get("party") == ncc), TIEN)
	la("Có ngân hàng", sum(flt(g["credit"]) for g in gl if g["account"] == tk_nh), TIEN)
	loai_tk = {frappe.db.get_value("Account", g["account"], "root_type") for g in gl}
	dung("không dòng chi phí nào", "Expense" not in loai_tk)


@ca("v871 hồ sơ máy soạn bị từ chối: phiếu quay lại chờ kế toán, duyệt lại ra hồ sơ mới")
def _tu_choi():
	ncc = mot_nha_cung_cap()
	p = khong_nem("lập phiếu", lambda: _phieu_dct(ncc)) if ncc else None
	if not p:
		return
	tk = _tk_ngan_hang(cong_ty())
	khong_nem("kế toán duyệt", lambda: dc.duyet(p.name, tk_chi=tk))
	p.reload()
	cu = p.ho_so_tt
	if not cu:
		dung("có hồ sơ chi", False)
		return
	_DA_TAO.append(("Vagabond Ho So TT", cu))
	khong_nem("từ chối hồ sơ", lambda: hs.duyet(cu, "tu_choi", ly_do="Sai số tiền thử 851"))
	p.reload()
	la("phiếu chờ kế toán lại, bỏ trỏ hồ sơ", (p.trang_thai, p.ho_so_tt or ""), (dc.TT_CHO_KE_TOAN, ""))
	khong_nem("duyệt lại", lambda: dc.duyet(p.name, tk_chi=tk))
	p.reload()
	dung("hồ sơ mới khác hồ sơ đã từ chối", bool(p.ho_so_tt) and p.ho_so_tt != cu)
	if p.ho_so_tt:
		_DA_TAO.append(("Vagabond Ho So TT", p.ho_so_tt))
	# Codex #824 P1: gửi lại hồ sơ đã từ chối là một phiếu nằm trong hai hồ sơ sống.
	try:
		hs.duyet(cu, "gui_fin")
	except frappe.ValidationError as e:
		dung("chặn gửi lại, nói rõ phiếu đã ra hồ sơ mới", "Duyệt chi trước" in str(e))
	else:
		raise AssertionError("Gửi lại hồ sơ đã bị thay thế vẫn qua")
	# Codex #824 vòng 2: cửa Document/Desk cũng không đưa hồ sơ cũ sống lại được,
	# kể cả khi xoá ô phiếu trên dòng trong cùng lần lưu.
	for tt, xoa_phieu in ((hs.TT_DA_DUYET, False), (hs.TT_NHAP, False), (hs.TT_DA_DUYET, True)):
		a = frappe.get_doc("Vagabond Ho So TT", cu)
		a.trang_thai = tt
		if xoa_phieu:
			for d in a.dong:
				d.de_nghi_chi = None
		try:
			a.save(ignore_permissions=True)
		except frappe.ValidationError as e:
			dung("Desk đổi sang %s%s bị chặn" % (tt, " (xoá ô phiếu)" if xoa_phieu else ""), "Duyệt chi trước" in str(e))
		else:
			raise AssertionError("Desk đưa hồ sơ đã bị thay sang %s vẫn lưu được" % tt)
	# Codex #824 vòng 3: hai lần lưu, lần đầu xoá ô phiếu khi vẫn Từ chối.
	a = frappe.get_doc("Vagabond Ho So TT", cu)
	for d in a.dong:
		d.de_nghi_chi = None
	try:
		a.save(ignore_permissions=True)
	except frappe.ValidationError as e:
		dung("xoá ô phiếu khi còn Từ chối bị chặn", "Không gỡ được phiếu Duyệt chi trước" in str(e))
	else:
		raise AssertionError("Xoá ô phiếu Duyệt chi trước trên hồ sơ Từ chối vẫn lưu được")
	a = frappe.get_doc("Vagabond Ho So TT", cu)
	a.set("dong", [])
	a.append("dong", {"noi_dung": "Dòng thay thử 871", "so_tien": 1000, "cho_hoa_don": 1})
	try:
		a.save(ignore_permissions=True)
	except frappe.ValidationError as e:
		dung("thay hết dòng khi còn Từ chối bị chặn", "Không gỡ được phiếu Duyệt chi trước" in str(e))
	else:
		raise AssertionError("Thay dòng bỏ phiếu Duyệt chi trước vẫn lưu được")
	la("dòng hồ sơ cũ vẫn giữ phiếu", sorted({d.de_nghi_chi for d in frappe.get_doc("Vagabond Ho So TT", cu).dong}), [p.name])
	la("hồ sơ cũ vẫn Từ chối", frappe.db.get_value("Vagabond Ho So TT", cu, "trang_thai"), hs.TT_TU_CHOI)
