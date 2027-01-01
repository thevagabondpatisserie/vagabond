# -*- coding: utf-8 -*-
"""Bench v1346: bán thành phẩm chỉ cân 3 lần, chạy THẬT trên Frappe. Ảnh đã đọc thành dòng Vagabond Lan Can, đủ 3 ngày thì mọi cửa in
phiếu cân đều thôi in món đó, cân lại thì in trở lại, không ai tự tạo dòng được, và không dòng nào đụng công thức, sổ kho, sổ cái.
Món, lượt ảnh, số cân đều do ca tạo; máy đọc ảnh là giả; chỉ đọc các lượt ảnh của ca."""

import json
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import add_days, getdate

from vagabond import can_ba_lan as C, giay_bep, giay_bep_zalo as Q
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cau_loi, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import vao_nhom_nl
from vagabond.khung.kiem_that.thu_giay_bep_929 import _btp, _ma_btp
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi


def nem_loi(nhan, ham, mong):
	"""Việc phải bị chặn, câu báo có chữ `mong`."""
	try:
		ham()
	except Exception as e:
		dung("%s: câu báo" % nhan, mong in cau_loi(e))
		return
	dung("%s: phải bị chặn" % nhan, False)


def _dm(ma, ten):
	from vagabond import giay_nop_thuan as N

	return N.danh_muc([{"ma": ma, "ten": ten}])


def _mon(ten, nl):
	ma = _btp(_ma_btp(), ten)
	b = frappe.get_doc({"doctype": "BOM", "item": ma, "company": cong_ty(), "quantity": 1000, "is_active": 1, "is_default": 1, "rm_cost_as_per": "Valuation Rate",
		"items": [{"item_code": nl, "qty": 1000, "uom": frappe.db.get_value("Item", nl, "stock_uom")}]})
	b.insert()
	_DA_TAO.append(("BOM", b.name))
	b.submit()
	return ma


def _luot(ngay, ma, ten):
	"""Một lượt ảnh giấy bếp đã nhận ra là phiếu cân của món."""
	g = frappe.new_doc(Q.DT)
	g.update({"luc": "%s 10:00:00" % ngay, "trang_thai": Q.XONG, "anh": json.dumps({"1": "khong-co"}),
		"kq": json.dumps([{"loai": "can_me", "ma_btp": ma, "ten": ten, "anh": 1, "viet": True}])})
	g.flags.vgb_giay_bep = True
	g.insert(ignore_permissions=True)
	_DA_TAO.append((Q.DT, g.name))
	return g.name


@ca("v1346 thật: cân đủ 3 ngày thì thôi in phiếu, cân lại thì in trở lại; không tự tạo được lần cân; công thức và sổ không đổi")
def _():
	tag = uuid.uuid4().hex[:4].upper()
	nl = _mon_thu("KT1343-NL-" + tag)
	frappe.db.set_value("Item", nl, {"item_name": "Đường thử " + tag, "valuation_rate": 1}, update_modified=False)
	vao_nhom_nl(nl)
	kem, kho = "Kem ba lần %s" % tag, "Xốt một lần %s" % tag
	ma, khac = _mon(kem, nl), _mon(kho, nl)
	try:
		_chay(ma, khac, kem)
	finally:
		frappe.set_user("Administrator")
		frappe.db.sql("delete from `tab%s` where ma in (%%s, %%s)" % C.DT, (ma, khac))


def _chay(ma, khac, kem):
	so = lambda: (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"), frappe.db.get_value("BOM", {"item": ma, "is_default": 1}, ["name", "quantity", "modified"]))  # noqa: E731
	so0, nay = so(), getdate()
	tra = {}
	goi = []

	def ai(tep):
		goi.append(tep)
		return {"phieu": [dict(tra, ma=ma, ten=kem)]}

	def doc(ngay, **so_ghi):
		tra.clear()
		tra.update({"ngay": ngay.strftime("%d/%m"), "me": 1, "ra": 900, "dong": []}, **so_ghi)
		g = _luot(ngay, ma, kem)
		C.doc_giay([g])
		return g

	with patch.object(C, "_goi_ai", ai), patch.object(C, "_het_luot", lambda: False), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		g1 = doc(add_days(nay, -4))
		la("đọc xong một lượt", (frappe.db.get_value(Q.DT, g1, "can_doc"), C.so_lan([ma])), (1, {ma: 1}))
		la("đọc lại lượt cũ thì không gọi máy nữa", (C.doc_giay([g1]), len(goi)), (0, 1))
		doc(add_days(nay, -4), ra=920)
		la("hai tờ cùng ngày là một lần, lấy tờ sau", [(x["so"], x["tb"]) for x in C.da_can([ma]).values()], [(1, 920.0)])
		doc(add_days(nay, -3), ra=None)
		la("bỏ trống ô ★ thì không tính, có lý do", [(x["so"], x["chua"][0]["vi"]) for x in C.da_can([ma]).values()], [(1, C.T.THIEU_SAO)])
		doc(add_days(nay, -2), ra="2.200", me=2)
		r = giay_bep.tep_in("can_me_in_san", ma=json.dumps([ma]), so_to=3)
		la("đã 2 lần thì chỉ in 1 tờ, ghi lần 3", (r["so_to"], r["html"].count("Lần cân 3 trên 3")), (1, 1))
		doc(add_days(nay, -1), ra=980)
		can = C.da_can([ma])[ma]
		la("đủ 3 ngày, trung bình theo một mẻ", (can["so"], can["du"], can["tb"]), (3, 1, 1000.0))

		# CHẶN: món đủ rồi thì không cửa nào in phiếu cân nữa, món chưa đủ vẫn in.
		la("ô chọn không còn món đủ", [d["ma"] for d in giay_bep.danh_sach_btp()["ds"] if d["ma"] in (ma, khac)], [khac])
		nem_loi("in riêng món đủ", lambda: giay_bep.tep_in("can_me_in_san", ma=json.dumps([ma]), so_to=1), "đã đủ 3 lần")
		nem_loi("in món đã chọn", lambda: giay_bep.tep_can_me_chon(ma=json.dumps([ma])), "đã đủ 3 lần")
		r = giay_bep.tep_can_me_chon(ma=json.dumps([ma, khac]))
		la("in chung thì chỉ còn món chưa đủ", (r["so_to"], ma in r["html"], khac in r["html"]), (1, False, True))
		n = len(goi)
		g = doc(nay)
		la("món đủ rồi thì không tốn lượt đọc", (len(goi), frappe.db.get_value(Q.DT, g, "can_doc")), (n, 1))

		la("ngày mới không cộng vào món đã chốt", (C._ghi_phieu(frappe.get_doc(Q.DT, g), C.T.doc_tra_loi({"phieu": [dict(tra, ma=ma, ten=kem)]}), _dm(ma, kem)), C.da_can([ma])[ma]["tb"]), (0, 1000.0))
		nem_loi("ghi tay ngày mới khi đã đủ", lambda: C.ghi_tay(ma, str(nay), 900), "đã đủ 3 lần")

		d = frappe.new_doc(C.DT)
		d.update({"ma": khac, "ngay": nay, "mot_me": 1, "khoa": "tay-" + uuid.uuid4().hex})
		nem_loi("tự tạo lần cân", lambda: d.insert(ignore_permissions=True), "do hệ thống ghi")
		bep = _nguoi("bep1343", ["Employee", "Stock User"])
		frappe.set_user(bep)
		nem_loi("bếp bỏ số đã cân", lambda: C.can_lai(ma), "")
		nem_loi("bếp tự ghi số", lambda: C.ghi_tay(khac, str(nay), 900), "")
		frappe.set_user("Administrator")
		la("số vẫn nguyên", C.so_lan([ma, khac]), {ma: 3})

		x = [d for d in khong_nem("ghi tay", lambda: C.ghi_tay(khac, str(nay), "950"))["ds"] if d["ma"] == khac]
		la("ghi tay một lần", [(d["so"], d["tb"]) for d in x], [(1, 950.0)])
		nem_loi("ngày chưa tới", lambda: C.ghi_tay(khac, str(add_days(nay, 1)), 950), "ngày")
		khong_nem("cân lại", lambda: C.can_lai(ma))
		r = khong_nem("in trở lại", lambda: giay_bep.tep_in("can_me_in_san", ma=json.dumps([ma]), so_to=3))
		la("đếm lại từ đầu", (r["so_to"], C.so_lan([ma])), (3, {}))
		dung("dòng cũ vẫn còn", frappe.db.count(C.DT, {"ma": ma, "huy": 1}) >= 4)
	la("công thức, sổ kho, sổ cái không đổi", so(), so0)
