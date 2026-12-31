# -*- coding: utf-8 -*-
"""v1271 bench: bill quầy ngày cũ ghi sổ bù không vào Hoá đơn hôm nay, Chốt ca; bill giữ dư một khoản chuyển khoản
nhả đúng khoản quản lý đã gắn cho bill kia, rồi bill kia ghi sổ THẬT.

Cổng kế toán H10.5: thao tác duyệt là nút ghi sổ của kế toán và chuỗi cuối ngày đang có, không có đường ghi sổ mới;
đối chiếu sổ cái bill được ghi và chứng minh sổ cái bill cũ giữ nguyên. Quầy mã riêng, mọi bản ghi của ca."""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt

from vagabond import ban_hang
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_bill_quay_cu_1229 import QUAY, _bill, _sao_ke, _tien_mat
from vagabond.khung.kiem_that.thu_don_hom_truoc_1132 import NAY, QUA
from vagabond.khung.kiem_that.thu_hang_tang_227 import _gl
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi

SI = "Sales Invoice"


def _so(hd):
	return sorted((d.account, flt(d.debit), flt(d.credit), d.is_cancelled) for d in _gl(hd))


def _xem(ngay):
	"""(tên bill trong danh sách, số bill Chốt ca, tổng Chốt ca) của quầy ca, chạy thật hai màn."""
	doc = frappe.get_all

	def get_all(dt, *x, **k):
		# Vài cột vgb_ chỉ khai trên site, bench cài mới không có: bỏ đúng cột đang thiếu.
		if dt == SI and isinstance(k.get("fields"), list):
			k["fields"] = [f for f in k["fields"] if not f.startswith("vgb_") or frappe.db.has_column(SI, f)]
		return doc(dt, *x, **k)
	with patch.object(ban_hang, "_loc_diem_ban", lambda q: {"vgb_quay": QUAY}), patch.object(frappe, "get_all", get_all):
		ds, chot = ban_hang.pos_ds_bill(QUAY, ngay)["bill"], ban_hang.pos_chot_ca(QUAY, ngay)
	return sorted(r["name"] for r in ds), chot["tong_bill"], flt(chot["tong_tien"])


def _doi_ngay(ten, ngay=NAY):
	si = frappe.get_doc(SI, ten)
	ban_hang._doi_ngay_ban_nhap(si, ngay, "ca kiểm 1271", "ca kiểm")
	return si


@ca("v1271 bench: bill hôm trước ghi sổ bù hôm nay chỉ nằm ở danh sách và Chốt ca của ngày bán, không vào Hôm nay")
def _hom_nay():
	truoc_nay, truoc_qua = _xem(NAY), _xem(QUA)
	hd = _bill()
	la("trước khi đổi ngày", _xem(QUA)[0], sorted(truoc_qua[0] + [hd.name]))
	_doi_ngay(hd.name)
	hd.reload()
	hd.flags.ignore_permissions = True
	hd.submit()
	la("ngày hoá đơn là hôm nay", (hd.docstatus, str(hd.posting_date), str(hd.vgb_ngay_ban)), (1, str(NAY), str(QUA)))
	la("Hôm nay không đổi", _xem(NAY), truoc_nay)
	la("ngày bán có đủ bill và tiền", _xem(QUA), (sorted(truoc_qua[0] + [hd.name]), truoc_qua[1] + 1, truoc_qua[2] + flt(hd.grand_total)))


@ca("v1271 bench: kế toán đổi lùi ngày hoá đơn thì bill vẫn ở danh sách, Chốt ca, nộp quỹ của ngày bán (Codex #1321)")
def _lui():
	hd = _bill(pt="Tiền mặt")
	ngay_ban = str(hd.posting_date)
	truoc, quy = _xem(ngay_ban), _tien_mat(ngay_ban)
	_doi_ngay(hd.name, add_days(ngay_ban, -1))
	la("đã lùi ngày", str(frappe.db.get_value(SI, hd.name, "posting_date")), str(add_days(ngay_ban, -1)))
	la("ngày bán giữ nguyên", (_xem(ngay_ban), _tien_mat(ngay_ban)), (truoc, quy))
	dung("bill có trong danh sách", hd.name in truoc[0])


@ca("v1271 bench: một mã QR nhận tiền hai khách; bill trước giữ dư thì nhả khoản quản lý đã gắn, bill sau ghi sổ đúng tiền, sổ bill trước giữ nguyên")
def _nha():
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(cong_ty())).name
	ref = ["FTKT1271" + frappe.generate_hash(length=8).upper() for _ in range(2)]
	truoc = _bill(pt="Chuyển khoản", ma=ref[0])
	gd = [_sao_ke(ba, r, truoc.grand_total) for r in ref]
	truoc.reload()
	truoc.flags.ignore_permissions = True
	truoc.submit()
	# Đúng cảnh trên site: bill trước đã ghi sổ và giữ cả hai khoản.
	frappe.db.set_value(SI, truoc.name, "vgb_gd_sepay", "\n".join(gd), update_modified=False)
	so_cu = _so(truoc)
	sau = _bill(pt="Chuyển khoản", ma=ref[1])
	with patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(ban_hang, "_kiem_quyen_ghi_so", lambda: None):
		ban_hang.pos_ghi_so(sau.name)
	sau.reload()
	la("bill sau đã ghi sổ, giữ khoản của mình", (sau.docstatus, sau.vgb_gd_sepay), (1, gd[1]))
	la("bill trước còn đúng khoản đủ tiền", frappe.db.get_value(SI, truoc.name, "vgb_gd_sepay"), gd[0])
	dung("bill trước có vết", any(sau.name in (c or "") for c in frappe.get_all("Comment", filters={"reference_doctype": SI, "reference_name": truoc.name}, pluck="content")))
	la("sổ cái bill trước giữ nguyên", _so(truoc), so_cu)
	dong = frappe.get_all("GL Entry", filters={"voucher_no": sau.name, "is_cancelled": 0}, fields=["account", "debit", "credit"], limit_page_length=0)
	la("sổ cái bill sau cân", flt(sum(d.debit for d in dong) - sum(d.credit for d in dong), 2), 0)
	la("Nợ phải thu đúng tiền bill", flt(sum(d.debit for d in dong if d.account == sau.debit_to)), flt(sau.grand_total))


@ca("v1271 bench: bill cần đủ cả hai khoản thì không nhả; khoản đã gắn tay cho bill khác thì bill trùng không ghi sổ được, nói rõ bill nào")
def _khong_nha():
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(cong_ty())).name
	ref = ["FTKT1271" + frappe.generate_hash(length=8).upper() for _ in range(3)]
	truoc = _bill(pt="Chuyển khoản", ma=ref[0])
	nua = flt(truoc.grand_total) / 2
	gd = [_sao_ke(ba, r, nua) for r in ref[:2]]
	frappe.db.set_value(SI, truoc.name, "vgb_gd_sepay", "\n".join(gd), update_modified=False)
	sau = _bill(pt="Chuyển khoản", ma=ref[1])
	sau.reload()
	dung("không nhả", not ban_hang._nha_khoan_du(gd[1], sau))
	la("bill trước giữ nguyên hai khoản", frappe.db.get_value(SI, truoc.name, "vgb_gd_sepay"), "\n".join(gd))
	ma = "TCV" + "".join("ACDEFGHJKLMNPQRSTUVWXY3456789"[ord(c) % 29] for c in frappe.generate_hash(length=5))
	dung("mã riêng của ca", not frappe.db.exists(SI, {"vgb_ma_tham_chieu": ma}))
	trung, that = _bill(pt="Chuyển khoản", ma=ma), _bill(pt="Chuyển khoản", ma=ref[2])
	_sao_ke(ba, ref[2], trung.grand_total, "QR " + ma)
	trung.reload()
	la("theo mã QR thì thấy đủ tiền", flt(ban_hang._sepay_cho_bill(trung).get("nhan")), flt(trung.grand_total))
	try:
		ban_hang._chuan_bi_ghi_so(trung)
		dung("phải báo", False)
	except frappe.ValidationError as e:
		dung("nói rõ bill đang giữ khoản", that.name in str(e))
	that.reload()
	ban_hang._chuan_bi_ghi_so(that)
	dung("bill được gắn thì qua cửa", that.vgb_gd_sepay)
