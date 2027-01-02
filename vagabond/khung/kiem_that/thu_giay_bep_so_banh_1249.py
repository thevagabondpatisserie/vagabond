# -*- coding: utf-8 -*-
"""v1251 trên ERPNext thật: ghi số từ giấy bếp. Câu tầng khung không trả lời được: khoá dòng và lưu Kiem Banh Ngay chạy
thật không, nhật ký có nhận lý do mới không, người không có quyền có bị chặn trọn không. Mã, ngày, người dựng riêng."""

import contextlib
import json
from unittest.mock import patch

import frappe
from frappe.utils import getdate

from vagabond import btp, giay_bep_so_banh as G
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cau_loi, dung, la
from vagabond.khung.kiem_that.thu_kiem_banh_document import _bang_moi
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _chen_dong_btp, _dong_btp_that, _nguoi, _singles_btp

K1, K2 = "giay:" + "1" * 16, "giay:" + "2" * 16


def _btp(ma):
	return int(frappe.db.sql("select so_btp from `tabBTP Banh O Dong` where parent = 'BTP Banh O' and ma_hang = %s", ma)[0][0])


@contextlib.contextmanager
def btp_rieng(ma):
	"""Một dòng BTP riêng của ca, như ca 764: không đọc rồi lưu lại bảng thật, chặn lời ghi mốc của bảng, so dòng thật trước và sau."""
	that, moc, goc = _dong_btp_that(ma), _singles_btp(), frappe.db.set_single_value
	_chen_dong_btp(ma)
	frappe.db.sql("update `tabBTP Banh O Dong` set ten_banh = %s where parent = 'BTP Banh O' and ma_hang = %s", ("Bánh Ổ Hoa Trà, size 12cm", ma))
	with patch.object(frappe.db, "set_single_value", lambda dt, *a, **k: None if dt == "BTP Banh O" else goc(dt, *a, **k)):
		yield
	la("dòng BTP thật và mốc bảng giữ nguyên", (_dong_btp_that(ma), _singles_btp()), (that, moc))


def chi_btp(ma, ham):
	"""Chạy đường đọc với bảng BTP chỉ có dòng của ca: dòng khác trên site không được đọc."""
	that, hoi = frappe.get_single, []

	def mot(dt, *a, **k):
		if dt != "BTP Banh O":
			return that(dt, *a, **k)
		hoi.append(dt)
		return frappe._dict(dong=frappe.get_all("BTP Banh O Dong", filters={"parent": dt, "parenttype": dt, "ma_hang": ma}, fields=["*"], limit_page_length=0))

	with patch.object(frappe, "get_single", mot):
		ra = ham()
	dung("đường đọc có hỏi bảng BTP và chỉ nhận dòng của ca", hoi)
	return ra


def _la(nguoi, ham):
	cu = frappe.session.user
	try:
		frappe.set_user(nguoi)
		return ham()
	except (frappe.ValidationError, frappe.PermissionError) as e:
		return "CHẶN " + (cau_loi(e) or type(e).__name__)
	finally:
		frappe.set_user(cu)


@ca("v1249 thật: Sales ghi Bếp làm, Bếp cộng BTP sẵn một lần, sai quyền bị chặn trọn, đọc không ghi gì, không sinh dòng sổ")
def _():
	b, goc = _bang_moi()
	ma = goc + "-V1249"
	with btp_rieng(ma):
		_chay(b, goc, ma)


def _chay(b, goc, ma):
	b.append("dong", {"ma_hang": goc, "ten_banh": "Bánh thử"})
	b.insert(ignore_permissions=True)
	_DA_TAO.append((b.doctype, b.name))
	# Bánh V1249 không có Item: dòng dựng thẳng để ca không đụng mã thật.
	frappe.db.set_value("Kiem Banh Dong", b.dong[0].name, {"ma_hang": ma}, update_modified=False)
	ngay, so = str(b.ngay), lambda: (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"))
	truoc = so()
	sales, bep = _nguoi("sales1249", ["Sales User"]), _nguoi("bep1249", ["Bếp phó", "Stock User"])
	sx = {"o": "sx", "ma": ma, "so": 4, "hong": 1, "hien": 0}
	me = {"o": "btp", "ma": ma, "so": 19, "khoa": K1}
	dong = lambda: frappe.db.get_value("Kiem Banh Dong", b.dong[0].name, ["sx", "huy"])
	for ten, ai, ds in (("Bếp gửi Bếp làm", bep, [me, sx]), ("Sales gửi BTP", sales, [sx, me])):
		dung(ten + " bị chặn", str(_la(ai, lambda: G.ghi(ngay, json.dumps(ds)))).startswith("CHẶN"))
	la("chặn thì không số nào vào", (dong(), _btp(ma)), ((0, 0), 10))

	# Danh sách đưa cho máy đọc chỉ có bánh của ca nên số thứ tự là 1.
	stt, gui_ai = 1, []
	tra = {"to": [{"loai": "so_lenh", "can_cho": getdate(ngay).strftime("%d/%m"), "anh": 1, "dong": [{"stt": stt, "ma": ma, "ten": "Hoa Trà", "so": 4, "hong": 1}]},
		{"loai": "can_me", "ngay": None, "ten": "Hoa Trà Mousse", "anh": 1, "dong": [{"stt": stt, "ma": ma, "ten": "size 12", "so": 19}]}]}
	with patch.object(G, "_anh", lambda ds: [(b"", "image/jpeg", K1)]), patch.object(G, "_goi_ai", lambda anh, banh: gui_ai.append([x["ma"] for x in banh]) or tra):
		r = _la(sales, lambda: chi_btp(ma, lambda: G.doc(ngay, "[]")))
	la("máy đọc không nhận mã ngoài ca", gui_ai, [[ma]])
	la("đọc ra hai món, đúng quyền từng ô", [(x["o"], x["ma"], x["so"], x["duoc"]) for x in r["dong"]], [("sx", ma, 4, 1), ("btp", ma, 19, 0)])
	la("đọc không ghi gì", (dong(), _btp(ma)), ((0, 0), 10))

	la("Sales ghi", _la(sales, lambda: G.ghi(ngay, json.dumps([sx]))), {"xong": 1, "bo": []})
	la("Bếp làm 5, Huỷ 1, vỏ còn 5", (dong(), _btp(ma)), ((5, 1), 5))
	la("Bếp cộng", _la(bep, lambda: G.ghi(ngay, json.dumps([me]))), {"xong": 1, "bo": []})
	la("cộng lại cùng phiếu thì bỏ", _la(bep, lambda: G.ghi(ngay, json.dumps([me])))["xong"], 0)
	la("BTP 5 cộng 19", _btp(ma), 24)
	la("nhật ký", frappe.get_all("Nhat Ky BTP", filters={"ma_hang": ma, "ly_do": "giay_bep"}, fields=["truoc", "sau", "nguon", "nguoi"], limit_page_length=0),
		[{"truoc": "5", "sau": "24", "nguon": K1, "nguoi": bep}])
	# Bếp đếm lại tủ giữa lúc xem và lúc ghi: giữ số đếm, chụp lại (mốc mới) thì cộng được. Bếp làm sửa về 0 được.
	dung("Bếp đếm lại", not str(_la(bep, lambda: btp.luu_btp(ma, 30))).startswith("CHẶN"))
	la("mốc đếm cũ thì bỏ", (_la(bep, lambda: G.ghi(ngay, json.dumps([dict(me, khoa=K2, so=4)])))["xong"], _btp(ma)), (0, 30))
	with patch.object(G, "_anh", lambda ds: [(b"", "image/jpeg", K2)]), patch.object(G, "_goi_ai", lambda anh, banh: {"to": tra["to"][1:]}):
		moi = _la(bep, lambda: chi_btp(ma, lambda: G.doc(ngay, "[]")))["dong"][0]
	la("mốc mới thì cộng", (_la(bep, lambda: G.ghi(ngay, json.dumps([dict(moi, so=4)])))["xong"], _btp(ma)), (1, 34))
	la("Bếp làm 5 về 0, vỏ trả lại", (_la(sales, lambda: G.ghi(ngay, json.dumps([dict(sx, so=0, hong=0, hien=5)])))["xong"], dong()[0], _btp(ma)), (1, 0, 39))
	# Ghi lại sau khi về 0: Huỷ giữ 1, không thành 2; bán được 4.
	r = _la(sales, lambda: G.ghi(ngay, json.dumps([sx])))
	la("ghi lần ba", (r["xong"], len(r["bo"]), dong(), frappe.db.get_value("Kiem Banh Dong", b.dong[0].name, "co_the_ban"), _btp(ma)), (1, 1, (5, 1), 4, 34))
	la("không sinh dòng sổ cái, sổ kho", so(), truoc)
