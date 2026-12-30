# -*- coding: utf-8 -*-
"""v1229 bench: bill QUẦY ngày cũ đã đủ điều kiện, máy chuyển sang hôm nay rồi ghi sổ THẬT.

Cổng kế toán H10.5: đối chiếu từ bill nháp tới sổ cái (số tiền, Nợ/Có, đúng tài khoản, đúng ngày) và
tiền mặt nộp quỹ vẫn thuộc ngày bán. Chính sách tự động: anh Việt đồng ý 30/12/2026. Quầy mã riêng
KT1229, chỉ chạm bill của ca qua chi_don, Cài đặt đi sang tên giả, không phát hành hoá đơn điện tử."""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt

from vagabond import ban_hang, hddt_cho_xuat, nop_quy
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la, singles_rieng
from vagabond.khung.kiem_that.thu_don_hom_truoc_1132 import NAY, QUA, _don, _lam
from vagabond.khung.kiem_that.thu_hang_tang_227 import _gl
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi

QUAY = "KT1229"


def _bill(pt="Tiền mặt", ma="", **kw):
	return _don(pt=pt, ma=ma, **{"custom_pancake_id": "", "custom_nguon": "Tại chỗ", "vgb_quay": QUAY, **kw})


# Lời báo của lượt vừa chạy. Error Log không lùi theo điểm lưu mà tên bill của ca thì dùng lại, nên không ghi vào bảng thật.
_LOI = {}


def _ly_do(ten):
	"""Dòng cuối của lời báo, là câu tin 23:55 đọc (_loi_ghi_so_gan_nhat, có ca khung riêng)."""
	return (_LOI.get("ban_hang tu ghi so: %s" % ten) or "").strip().split("\n")[-1]


def _chay(ds, quay=QUAY):
	xep = []
	_LOI.clear()
	with singles_rieng("Vagabond Settings"), patch.object(ban_hang, "nowdate", lambda: NAY), \
			patch.object(hddt_cho_xuat, "xuat_ngay_cu_truoc", lambda: True), \
			patch.object(ban_hang.loi_gian, "ghi", lambda tieu_de, noi_dung, **kw: _LOI.setdefault(tieu_de, str(noi_dung))), \
			patch.object(frappe, "enqueue", lambda ham, **kw: xep.append((ham, kw))):
		frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_bat", 1)
		frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_quay", quay)
		return ban_hang.tu_keo_don_hom_truoc(chi_don=[d.name for d in ds]), xep


def _tien_mat(ngay):
	with patch.object(ban_hang, "_loc_diem_ban", lambda diem: {"vgb_quay": QUAY}):
		return nop_quy.gom_tien_mat(nop_quy._bill_tien_mat(QUAY, ngay, ngay), "Tiền mặt")[1]


@ca("v1229 bench: bill quầy tiền mặt hôm trước tự sang hôm nay, sổ cái đúng tiền, Nợ/Có, tài khoản, ngày; tiền mặt vẫn thuộc ngày bán")
def _ghi_so_that():
	hd = _bill()
	tong = flt(hd.grand_total)
	la("trước: tiền mặt nằm ở ngày bán", (_tien_mat(QUA), _tien_mat(NAY)), (tong, 0))
	ket, xep = _chay([hd])
	la("chuyển và xếp đúng một bill", (ket["keo"], ket["da_xep"], ket["loi"], len(xep)), ([hd.name], 1, [], 1))
	hd.reload()
	la("còn nháp, mang ngày mới, giữ ngày bán và số tiền", (hd.docstatus, str(hd.posting_date), str(hd.vgb_ngay_ban), flt(hd.grand_total)),
		(0, str(NAY), str(QUA), tong))
	la("lượt riêng ghi sổ xong", _lam(xep[0]), (1, 0, ""))
	hd.reload()
	la("đã ghi sổ", hd.docstatus, 1)
	so = _gl(hd)
	theo = {}
	for d in so:
		theo[d.account] = round(theo.get(d.account, 0) + flt(d.debit) - flt(d.credit), 2)
	thue = round(sum(flt(t.base_tax_amount_after_discount_amount) for t in hd.taxes), 2)
	dt = round(sum(flt(i.base_net_amount) for i in hd.items), 2)
	mong = {hd.debit_to: round(flt(hd.base_rounded_total or hd.base_grand_total), 2),
		hd.items[0].income_account: -dt, hd.taxes[0].account_head: -thue}
	la("Nợ phải thu, Có doanh thu, Có thuế đúng tài khoản và số tiền", {k: theo.get(k) for k in mong}, mong)
	dung("có thuế thật", thue > 0)
	la("sổ cái cân", round(sum(theo.values()), 2), 0)
	la("sổ cái mang ngày mới", {str(x) for x in frappe.get_all("GL Entry", {"voucher_no": hd.name}, pluck="posting_date")}, {str(NAY)})
	la("sau: tiền mặt vẫn ở ngày bán, ngày ghi sổ không đòi thêm", (_tien_mat(QUA), _tien_mat(NAY)), (tong, 0))
	la("chạy lại: không còn gì để chuyển", _chay([hd]), (None, []))
	la("không thêm dòng sổ cái", len(_gl(hd)), len(so))


@ca("v1229 bench: bill quầy chuyển khoản chưa thấy tiền dù đã có mã, tạm tính, huỷ, quá 14 ngày, quầy không bật thì đứng yên")
def _dung_yen():
	ck = _bill(pt="Chuyển khoản", ma="KT1229" + frappe.generate_hash(length=8).upper())
	tam, huy, cu = _bill(vgb_tam_tinh=1), _bill(), _bill()
	frappe.db.set_value("Sales Invoice", huy.name, "vgb_huy", 1)
	frappe.db.set_value("Sales Invoice", cu.name, "vgb_ngay_ban", add_days(NAY, -20))
	ds = [ck, tam, huy, cu]
	la("không chuyển, không xếp", _chay(ds), (None, []))
	khac = _bill()
	la("quầy không bật tự ghi sổ", _chay([khac], quay="KT1229X"), (None, []))
	ten = [d.name for d in ds] + [khac.name]
	la("ngày hoá đơn giữ nguyên", {str(frappe.db.get_value("Sales Invoice", t, "posting_date")) for t in ten}, {str(QUA)})
	la("không có sổ cái", frappe.db.count("GL Entry", {"voucher_no": ["in", ten]}), 0)
	du = _bill(pt="Chuyển khoản", ma=ck.vgb_ma_tham_chieu)
	with patch.object(ban_hang, "_sepay_cho_bill", lambda r: {"nhan": flt(r.grand_total), "gd": []}):
		ket, xep = _chay([du])
	la("tiền về đủ thì chuyển", (ket["keo"], len(xep)), ([du.name], 1))


def _sao_ke(ba, ref, tien, mo_ta="tien kiem 1229"):
	gd = frappe.get_doc({"doctype": "Bank Transaction", "date": QUA, "bank_account": ba, "deposit": flt(tien), "withdrawal": 0,
		"currency": "VND", "description": mo_ta, "reference_number": ref, "transaction_id": ref})
	gd.insert(ignore_permissions=True)
	_DA_TAO.append((gd.doctype, gd.name))
	return gd.name


@ca("Codex #1256 bench: tiền đủ mà về sai ngân hàng, hai bill một khoản tiền, thiếu số dư trả trước thì không đổi ngày, có lý do cho tin tối")
def _cua_che():
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(cong_ty())).name
	ref = ["FTKT1229" + frappe.generate_hash(length=8).upper() for _ in range(2)]
	sai = _bill(pt="Chuyển khoản - Shinhan", ma=ref[0])
	_sao_ke(ba, ref[0], sai.grand_total)
	dau, sau = _bill(pt="Chuyển khoản", ma=ref[1]), _bill(pt="Chuyển khoản", ma=ref[1])
	gd = _sao_ke(ba, ref[1], dau.grand_total)
	la("bill sai ngân hàng: tiền đã đủ", flt(ban_hang._sepay_cho_bill(sai).get("nhan")), flt(sai.grand_total))
	het = _bill()
	if not frappe.db.exists("Mode of Payment", "Số dư trả trước"):
		frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": "Số dư trả trước", "type": "General"}).insert(ignore_permissions=True)
	frappe.db.set_value("Sales Invoice", het.name, "vgb_pt_thanh_toan", "Số dư trả trước")
	ds = [sai, dau, sau, het]
	ket, xep = _chay(ds)
	giu = min(dau.name, sau.name)
	la("chỉ một bill được chuyển", (ket["keo"], len(xep)), ([giu], 1))
	dung_yen = [d.name for d in ds if d.name != giu]
	la("ngày hoá đơn giữ nguyên", {str(frappe.db.get_value("Sales Invoice", t, "posting_date")) for t in dung_yen}, {str(QUA)})
	la("hỏi cửa không để lại dấu giữ tiền", {frappe.db.get_value("Sales Invoice", t, "vgb_gd_sepay") or "" for t in dung_yen}, {""})
	dung("sai ngân hàng: chỉ cách sửa", "đổi phương thức" in _ly_do(sai.name))
	dung("trùng khoản tiền: nêu khoản và bill đang giữ", gd in _ly_do(max(dau.name, sau.name)) and giu in _ly_do(max(dau.name, sau.name)))
	dung("thiếu số dư: có lý do", "trả trước" in _ly_do(het.name))


@ca("Codex #1256 vòng 2 bench: khoản chuyển ghi hai mã bill thì không bill nào tự đổi ngày; gắn tay số ngân hàng thì đi")
def _hai_ma():
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(cong_ty())).name
	ma_a, ma_b = ("TCV" + "".join("ACDEFGHJKLMNPQRSTUVWXY3456789"[ord(c) % 29] for c in frappe.generate_hash(length=5)) for _ in range(2))
	dung("hai mã riêng, chưa bill thật nào dùng", ma_a != ma_b and not frappe.db.exists("Sales Invoice", {"vgb_ma_tham_chieu": ["in", [ma_a, ma_b]]}))
	a, b = _bill(pt="Chuyển khoản", ma=ma_a), _bill(pt="Chuyển khoản", ma=ma_b)
	ref = "FTKT1229" + frappe.generate_hash(length=8).upper()
	gd = _sao_ke(ba, ref, a.grand_total, "QR %s %s" % (ma_a, ma_b))
	la("cửa ghi sổ vẫn thấy đủ tiền", (flt(ban_hang._sepay_cho_bill(a).get("nhan")), ban_hang._sepay_cho_bill(a).get("gd")), (flt(a.grand_total), [gd]))
	la("không chuyển bill nào", _chay([a, b]), (None, []))
	la("ngày giữ nguyên", {str(frappe.db.get_value("Sales Invoice", d.name, "posting_date")) for d in (a, b)}, {str(QUA)})
	_sao_ke(ba, ref + "R", a.grand_total, "QR " + ma_a)
	la("thêm khoản riêng đủ tiền mà khoản hai mã còn đó: vẫn để người đối chiếu, không gạch dòng nào", (_chay([a, b]),
		{frappe.db.get_value("Sales Invoice", d.name, "vgb_gd_sepay") or "" for d in (a, b)}), ((None, []), {""}))
	dung("tin tối nói rõ", "nhiều mã" in _ly_do(a.name))
	frappe.db.set_value("Sales Invoice", a.name, "vgb_ma_tham_chieu", ref)
	la("đã đối chiếu, gắn số ngân hàng thì chuyển đúng bill đó", _chay([a, b])[0]["keo"], [a.name])


@ca("v1229 bench: đơn nháp quá 14 ngày được đếm đúng khoảng, đơn mới, tạm tính và đơn ngoài ca không lẫn vào")
def _qua_lau():
	cu, moi, tam, ngoai = _bill(), _bill(), _bill(vgb_tam_tinh=1), _bill()
	for t, lui in ((cu, 15), (moi, 14), (tam, 20), (ngoai, 20)):
		frappe.db.set_value("Sales Invoice", t.name, "posting_date", add_days(NAY, -lui))
	with singles_rieng("Vagabond Settings"), patch.object(ban_hang, "nowdate", lambda: NAY):
		frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_quay", QUAY)
		so = ban_hang._nhap_qua_lau([cu.name, moi.name, tam.name])
	la("đúng một đơn, đúng tiền", (so[0], flt(so[1])), (1, flt(cu.grand_total)))
	la("câu hỏi lỗi 24 giờ chạy được trên bảng thật", ban_hang._loi_ghi_so_gan_nhat([cu.name]), {})


@ca("v1229 bench: bill chuyển khoản 60 ngày trước đã gắn số tham chiếu vẫn thấy tiền, chuyển sang hôm nay ghi sổ được, sổ cái cân")
def _tien_cu():
	ngay = add_days(NAY, -60)
	ref = "FTKT1229" + frappe.generate_hash(length=8).upper()
	hd = _bill(pt="Chuyển khoản", ma=ref, ngay=ngay)
	la("chưa có sao kê thì chưa thấy tiền", flt(ban_hang._sepay_cho_bill(hd).get("nhan")), 0)
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(cong_ty())).name
	gd = frappe.get_doc({"doctype": "Bank Transaction", "date": ngay, "bank_account": ba, "deposit": flt(hd.grand_total), "withdrawal": 0,
		"currency": "VND", "description": "tien kiem 1229", "reference_number": ref, "transaction_id": ref})
	gd.insert(ignore_permissions=True)
	_DA_TAO.append((gd.doctype, gd.name))
	kq = ban_hang._sepay_cho_bill(hd)
	la("thấy đúng khoản tiền 60 ngày trước", (flt(kq.get("nhan")), kq.get("gd")), (flt(hd.grand_total), [gd.name]))
	xep = []
	with patch.object(ban_hang, "nowdate", lambda: NAY), patch.object(hddt_cho_xuat, "xuat_ngay_cu_truoc", lambda: True), \
			patch.object(frappe, "enqueue", lambda ham, **kw: xep.append((ham, kw))):
		ket = ban_hang._keo_va_xep([hd.name], "ca kiểm", "ca kiểm", "keo")
	la("chuyển được", (ket["keo"], ket["loi"]), ([hd.name], []))
	la("sau khi đổi ngày cửa ghi sổ vẫn thấy tiền", _lam(xep[0]), (1, 0, ""))
	hd.reload()
	la("đã ghi sổ hôm nay, giữ ngày bán", (hd.docstatus, str(hd.posting_date), str(hd.vgb_ngay_ban)), (1, str(NAY), str(ngay)))
	so = _gl(hd)
	la("sổ cái cân", round(sum(flt(d.debit) - flt(d.credit) for d in so), 2), 0)
	la("Nợ phải thu đúng số tiền", round(sum(flt(d.debit) for d in so if d.account == hd.debit_to), 2), flt(hd.base_rounded_total or hd.base_grand_total))
