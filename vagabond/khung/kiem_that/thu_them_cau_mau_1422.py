# -*- coding: utf-8 -*-
"""Bench v1422: nút Thêm câu mẫu và bản vá nạp câu, chạy THẬT trên Frappe (quyền, lọc chữ khi lưu, thứ tự đọc). Dữ liệu giả riêng của ca."""

from unittest.mock import patch

import frappe

from vagabond import tro_ly_hoc as H
from vagabond import tro_ly_tu_lieu as TL
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cau_mau_tro_ly_816 import _nguoi


@ca("1422 thêm câu mẫu trên Frappe thật: quản lý Sales thêm là trợ lý đọc ngay, Sales thêm thì chờ duyệt, ngoặc vuông còn nguyên, bỏ rồi thêm lại được")
def _():
	sales, ql = _nguoi("Sales User"), _nguoi("Sales Manager")
	dau = "Kiểm " + frappe.generate_hash(length=8).translate(str.maketrans("0123456789", "ghijkmnpqr"))
	cu = frappe.session.user

	def dang_dung():
		return [(x.khi_nao, x.cau) for x in TL.cau_tu_them() if dau in x.cau]
	try:
		with patch.object(frappe.db, "commit", lambda *a, **k: None):
			frappe.set_user(ql)
			r = H.them_cau_mau("%s một <ngày> nha\n%s hai ạ" % (dau, dau), "khách <dịp>")
			la("quản lý thêm hai câu", (r["them"], r["da_co"], r["duyet"]), (2, 0, 1))
			la("trợ lý đọc ngay, đúng thứ tự, ngoặc còn nguyên", sorted(dang_dung()), sorted([("khách [dịp]", dau + " một [ngày] nha"), ("khách [dịp]", dau + " hai ạ")]))
			la("thêm lại câu đang dùng", (lambda x: (x["them"], x["da_co"]))(H.them_cau_mau(dau + " hai ạ")), (0, 1))
			dung("không lẫn vào 8 câu Sales", not [x for x in TL.cau_mau_da_duyet(1000) if dau in x.cau])
			ten = frappe.db.get_value(H.DT, {"cau": dau + " hai ạ"})
			H.duyet_cau_mau(ten, "Bỏ")
			la("bỏ thì trợ lý thôi dùng", len(dang_dung()), 1)
			la("thêm lại câu đã bỏ", H.them_cau_mau(dau + " hai ạ")["them"], 1)
			frappe.set_user(sales)
			la("Sales thêm", H.them_cau_mau(dau + " ba ạ")["duyet"], 0)
			la("chờ duyệt, trợ lý chưa đọc", (frappe.db.get_value(H.DT, {"cau": dau + " ba ạ"}, "trang_thai"), len(dang_dung())), ("Chờ duyệt", 2))
	finally:
		frappe.set_user(cu)


@ca("1422 bản vá nạp câu: ghi Đã duyệt, chạy lại không nạp lần hai, không dựng dậy câu người đã bỏ hay sửa")
def _():
	from vagabond.patches import v1422_cau_mau_da_duyet as vp

	dau = "Kiểm " + frappe.generate_hash(length=8).translate(str.maketrans("0123456789", "ghijkmnpqr"))
	gia = [("hoi_gia", dau + " lúc một", dau + " câu một [giá] ạ"), ("khac", dau + " lúc hai", dau + " câu hai ạ")]
	with patch.object(vp, "CAU_GIAM_DOC_DUYET", gia), patch.object(frappe.db, "commit", lambda *a, **k: None):
		la("nạp", vp.execute(), 2)
		ds = frappe.get_all(H.DT, filters={"khi_nao": ["like", dau + "%"]}, fields=["name", "cau", "trang_thai", "nguon"], order_by="cau asc")
		la("đã duyệt", [(x.cau, x.trang_thai, x.nguon) for x in ds], [(gia[1][2], "Đã duyệt", "Tự thêm"), (gia[0][2], "Đã duyệt", "Tự thêm")])
		H.duyet_cau_mau(ds[0].name, "Bỏ")
		H.duyet_cau_mau(ds[1].name, "Đã duyệt", dau + " câu một người sửa ạ")
		la("chạy lại", vp.execute(), 0)
