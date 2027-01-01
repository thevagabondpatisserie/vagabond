# -*- coding: utf-8 -*-
"""v1365 chạy THẬT: combo cho khách chọn vị trên thẻ Tạo đơn (anh Việt chọn 01/01/2027).

  1. Lên đơn có combo và món lẻ: tổng đơn đúng giá combo, món ngoài combo giữ nguyên giá, Vận đơn đúng bánh, đúng tiền thu.
  2. Combo hết hạn sau khi lên đơn: sửa đơn giữ số đã giảm; thêm bộ mới hay bớt bánh thì báo, không tự giảm.
  3. H10.5: hoá đơn nháp bằng đúng tổng đơn, từng dòng đúng đơn giá, không bút toán; ghi sổ thật thì sổ cái đúng tài khoản,
     đúng chiều, cân, và có đúng một lượt bán combo; hook không commit giữa lúc ghi sổ.
  4. Phiếu đặt ERP (Sales Order) của đơn có combo: giảm nằm ở dòng bánh trong combo, món lẻ và phí giao giữ giá.
Món, combo, ngày giao mười năm sau do ca tạo, không commit, không ra mạng (_canh)."""

import json
import traceback
from unittest.mock import patch

import frappe
from frappe.utils import flt, today

from vagabond import ban_hang, combo_don, khuyen_mai, the_pancake
from vagabond import cua_don as C
from vagabond import don_erp as E
from vagabond import hop_thu_don as D
from vagabond import sua_don as SD
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _ban_nhap, _khach, _lap, _mau_thue
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _keo, _len, _nhap, _p, _sua, _vd, nem


def _combo(a, b, **k):
	"""Combo chọn 2 trong 3 vị, mỗi vị 4 miếng, 900.000; mua lẻ 4 x 150.000 + 4 x 100.000 = 1.000.000. Gọi trong _canh (commit đã khoá)."""
	c = _banh(150000)
	return khuyen_mai.luu_combo(json.dumps(dict({"ten": "Combo Kiểm 1365 " + frappe.generate_hash(length=5), "bat": 1, "kieu": "Gia tron goi", "gia_combo": 900000,
		"nhom": [{"ten": "Vị bánh", "chon_toi_thieu": 2, "chon_toi_da": 2}],
		"dong": [{"item_code": a, "so_luong": 4, "gia_goc": 150000, "nhom": "Vị bánh"}, {"item_code": b, "so_luong": 4, "gia_goc": 100000, "nhom": "Vị bánh"},
			{"item_code": c, "so_luong": 4, "gia_goc": 150000, "nhom": "Vị bánh"}]}, **k)))["ma"]


def _chon(cb, a, b, so_bo=1):
	return [{"ma": cb, "so_bo": so_bo, "chon": [{"nhom": "Vị bánh", "item_code": a}, {"nhom": "Vị bánh", "item_code": b}]}]


def _ghi_so(si, tong):
	"""Kế toán ghi sổ THẬT hoá đơn nháp, rồi đọc sổ cái đối chiếu: Nợ phải thu đúng khách, Có doanh thu và thuế, cân."""
	if not frappe.db.exists("Mode of Payment", the_pancake.PT_THE):
		frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": the_pancake.PT_THE, "type": "Bank"}).insert(ignore_permissions=True)
	frappe.db.set_value("Sales Invoice", si.name, {"vgb_pt_thanh_toan": the_pancake.PT_THE,
		"vgb_ma_tham_chieu": "Z" + frappe.generate_hash(length=4).upper() + "7"}, update_modified=False)
	si.reload()
	ban_hang._chuan_bi_ghi_so(si)
	si.flags.ignore_permissions = True
	commit = []
	with patch.object(frappe.db, "commit", lambda *a, **k: commit.append("".join(traceback.format_stack()))):
		khong_nem("ghi sổ hoá đơn", si.submit)
	la("hook combo không commit giữa lúc ghi sổ", [c for c in commit if "combo_don.py" in c], [])
	si.reload()
	la("đã ghi sổ", si.docstatus, 1)
	gl = frappe.get_all("GL Entry", filters={"voucher_type": "Sales Invoice", "voucher_no": si.name, "is_cancelled": 0},
		fields=["account", "debit", "credit", "party"])
	rong = lambda tk: round(sum(flt(r.credit) - flt(r.debit) for r in gl if r.account in tk))  # noqa: E731
	dt, thue = {i.income_account for i in si.items}, {t.account_head for t in si.taxes}
	la("Nợ phải thu đúng khách, đúng giá combo", [(r.account, r.party, flt(r.debit), flt(r.credit)) for r in gl if r.party], [(si.debit_to, si.customer, float(tong), 0.0)])
	la("Nợ bằng Có", round(sum(flt(r.debit) for r in gl), 2), round(sum(flt(r.credit) for r in gl), 2))
	la("doanh thu bên Có bằng tiền bánh trước thuế", rong(dt), round(sum(flt(i.base_net_amount) for i in si.items)))
	la("thuế bên Có bằng thuế trên hoá đơn", rong(thue), round(sum(flt(t.base_tax_amount_after_discount_amount) for t in si.taxes)))
	dung("có doanh thu và có thuế, cộng lại bằng số khách trả", rong(dt) > 0 and rong(thue) > 0 and abs(rong(dt) + rong(thue) - tong) <= 1)
	la("không tài khoản lạ", {frappe.db.get_value("Account", r.account, "root_type") for r in gl if r.account not in dt | thue | {si.debit_to} and abs(flt(r.debit) - flt(r.credit)) > 1}, set())


def _dong(ma_don):
	"""{mã: tiền thực thu} của đơn trong sổ."""
	ra = {}
	for m in C.doc(ma_don)["items"]:
		gia = flt((m.get("variation_info") or {}).get("retail_price") or m.get("retail_price")) - flt(m.get("discount_each_product"))
		ra[m["variation_id"]] = ra.get(m["variation_id"], 0) + gia * m["quantity"]
	return ra


@ca("v1365 lên đơn có combo chọn vị: ô Thêm món thấy combo, tổng đúng giá combo, món lẻ giữ giá, Vận đơn đúng bánh và tiền thu; thiếu bánh thì không lên đơn; không chứng từ kế toán")
def _len_don():
	a, b, le = _banh(150000), _banh(100000), _banh(70000)
	with _canh():
		cb = _combo(a, b)
		x = [c for c in D.tim_mon("Combo Kiểm 1365", 1) if c.get("combo") and c["name"] == cb]
		la("combo trong ô Thêm món, đủ vị để chọn", [(c["gia_combo"], len(c["nhom_ds"][0]["mon"]), {a, b} <= {m["item_code"] for m in c["nhom_ds"][0]["mon"]}) for c in x], [(900000, 3, True)])
		dung("màn đời cũ không nhận combo", not any(c.get("combo") for c in D.tim_mon("Combo Kiểm 1365")))
		mon = [{"ma": a, "sl": 4}, {"ma": b, "sl": 4}, {"ma": le, "sl": 1}]
		thieu = _nhap(_p(a, mon=[{"ma": a, "sl": 3}, {"ma": b, "sl": 4}], combo=_chon(cb, a, b)))
		nem("thiếu một miếng thì không lên đơn với giá combo", lambda: D.len_don(thieu))
		frappe.delete_doc(D.DT, thieu, force=1, ignore_permissions=True)
		p = _p(a, mon=mon, phi_giao=30000, giam=0, combo=_chon(cb, a, b))
		la("tổng trên thẻ", D.xem_tong(json.dumps(p))["tong"]["tong"], 1000000)
		la("số giảm màn hình tự ghi bị bỏ qua", D.xem_tong(json.dumps(dict(p, combo=[dict(p["combo"][0], giam=800000)])))["tong"]["tong"], 1000000)
		d = _len(p)
		if not d:
			return
		la("tổng đơn: 900.000 combo + 70.000 món lẻ + 30.000 giao", (d["tien"]["tong"], d["tien"]["con"]), (1000000, 1000000))
		la("giảm chỉ vào bánh trong combo", _dong(d["ma"]), {a: 540000, b: 360000, le: 70000})
		_keo()
		v = _vd(d["ma"])
		sl = {}
		for m in v.mon if v else []:
			sl[m.ma_hang] = sl.get(m.ma_hang, 0) + flt(m.so_luong)
		la("Vận đơn đủ bánh đơn vị, đúng tiền thu", (sl, flt(v.tien_thu_ho) if v else None), ({a: 4.0, b: 4.0, le: 1.0}, 1000000.0))
		la("không bút toán", frappe.db.count("GL Entry", {"remarks": ["like", "%" + d["ma"] + "%"]}), 0)


@ca("v1365 combo hết hạn, đổi giá sau khi lên đơn: sửa địa chỉ giữ số đã giảm; thêm bộ hay bớt bánh thì báo, không lưu; bỏ combo thì về giá lẻ")
def _sua_don():
	a, b = _banh(150000), _banh(100000)
	with _canh():
		cb = _combo(a, b)
		d = _len(_p(a, mon=[{"ma": a, "sl": 4}, {"ma": b, "sl": 4}], phi_giao=0, giam=0, combo=_chon(cb, a, b)))
		if not d:
			return
		frappe.db.set_value("Vagabond Combo", cb, {"bat": 0, "gia_combo": 990000}, update_modified=False)
		frappe.clear_document_cache("Vagabond Combo", cb)
		k = khong_nem("mở Sửa đơn", lambda: SD.mo_sua_don(d["ma"]))
		la("thẻ còn combo", [(c["so_bo"], c["giam"], c["loi"]) for c in k["p"]["combo"]], [(1, 100000, "")])
		moi = dict(k["p"], dia_chi="2 Đường Mới, Phường Mẫu")
		la("đổi địa chỉ, tổng giữ", _sua(d["ma"], moi, k["sua"]["phien_ban"])["tong"], 900000)
		bot = dict(moi, mon=[dict(moi["mon"][0], sl=3), moi["mon"][1]])
		dung("bớt bánh thì báo", "thiếu" in " ".join(SD.xem_sua(d["ma"], json.dumps(bot))["loi"]))
		nem("bớt bánh thì không lưu", lambda: SD.cap_nhat_don(d["ma"], json.dumps(bot)))
		them = dict(moi, mon=[dict(m, sl=8) for m in moi["mon"]], combo=_chon(cb, a, b, 2))
		dung("combo đã tắt thì không thêm bộ", bool(SD.xem_sua(d["ma"], json.dumps(them))["loi"]))
		la("đơn chưa đổi", E.mo(d["ma"])["don"]["tien"]["tong"], 900000)
		x = khong_nem("xem bỏ combo", lambda: SD.xem_sua(d["ma"], json.dumps(dict(moi, combo=[]))))
		la("bỏ combo về giá lẻ, nói rõ", (x["tong_moi"], any("combo" in c.lower() for c in x["thay_doi"])), (1000000, True))


@ca("v1365 H10.5 hoá đơn nháp của đơn có combo: đúng bánh, đúng số lượng, tổng bằng tổng đơn, đồng bộ lại không đôi, không bút toán; hoá đơn ghi sổ thì có đúng một lượt bán combo đúng tiền giảm")
def _hoa_don():
	a, b, le, ct = _banh(150000), _banh(100000), _banh(70000), nen.cong_ty()
	with _canh():
		cb = _combo(a, b)
		d = _len(_p(a, mon=[{"ma": a, "sl": 4}, {"ma": b, "sl": 4}, {"ma": le, "sl": 1}], phi_giao=0, giam=0, combo=_chon(cb, a, b)))
		if not d:
			return
		d = d["ma"]
		khong_nem("khách chốt", lambda: E.doi_trang_thai(d, 1))
		khach = _khach()
		with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
				patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
			khong_nem("lập nháp", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
			khong_nem("đồng bộ lại", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
		ds = frappe.get_all("Sales Invoice", filters={"custom_pancake_id": d}, pluck="name")
		la("một hoá đơn", len(ds), 1)
		si = frappe.get_doc("Sales Invoice", ds[0])
		sl, tien = {}, {}
		for i in si.items:
			sl[i.item_code] = sl.get(i.item_code, 0) + flt(i.qty)
			tien[i.item_code] = tien.get(i.item_code, 0) + flt(i.amount)
		la("bánh đơn vị, không có mã combo", sl, {a: 4.0, b: 4.0, le: 1.0})
		la("tiền từng món khớp đơn", {k: round(v) for k, v in tien.items()}, {a: 540000, b: 360000, le: 70000})
		la("khách trả đúng tổng đơn, còn nháp", (flt(si.rounded_total) or flt(si.grand_total), si.docstatus), (970000.0, 0))
		la("không bút toán", frappe.db.count("GL Entry", {"voucher_no": si.name}), 0)
		dung("nối vào lúc ghi sổ hoá đơn", "vagabond.combo_don.khi_ghi_so_hoa_don" in str(frappe.get_hooks("doc_events").get("Sales Invoice", {}).get("on_submit")))
		loc = {"hoa_don": si.name, "loai": "Combo"}
		la("còn nháp thì chưa tính lượt", frappe.db.count("Vagabond CTKM Su Dung", loc), 0)
		_ghi_so(si, 970000)
		la("ghi sổ xong có ngay một lượt", frappe.db.count("Vagabond CTKM Su Dung", loc), 1)
		combo_don.khi_ghi_so_hoa_don(si)
		la("một lượt, đúng combo, đúng tiền", [(x.combo, flt(x.tien_giam), x.quay) for x in frappe.get_all("Vagabond CTKM Su Dung", filters=loc, fields=["combo", "tien_giam", "quay"])], [(cb, 100000.0, "SALES")])


@ca("v1365 H10.5 phiếu đặt ERP của đơn có combo: giảm nằm đúng dòng bánh trong combo, món lẻ và phí giao giữ giá, tổng bằng thẻ Tạo đơn, không bút toán")
def _phieu_dat():
	a, b, le, phi, ct = _banh(150000), _banh(100000), _banh(70000), _banh(30000), nen.cong_ty()
	with _canh():
		cb = _combo(a, b, gia_combo=899999)
		mon = [{"ma": a, "sl": 4, "gia": 150000}, {"ma": b, "sl": 4, "gia": 100000}, {"ma": le, "sl": 1, "gia": 70000}]
		p = combo_don.gan(dict(_ban_nhap(a), mon=mon, giam=0, combo=_chon(cb, a, b)))
		la("combo tính đúng, không chia hết", [(c["giam"], c["loi"]) for c in p["combo"]], [(100001, "")])
		so = _lap("KT1365-" + frappe.generate_hash(length=12), p, _khach(), _mau_thue(ct), phi)
		if not so:
			return
		tien = {}
		for i in so.items:
			tien[i.item_code] = tien.get(i.item_code, 0) + flt(i.amount)
		la("tiền từng dòng đúng tới đồng", tien, {a: 539999.0, b: 360000.0, le: 70000.0, phi: 30000.0})
		la("không còn giảm chung rải sang món lẻ", flt(so.discount_amount), 0.0)
		la("tổng phiếu, đã ghi", (flt(so.rounded_total) or flt(so.grand_total), so.docstatus), (999999.0, 1))
		la("không bút toán", frappe.db.count("GL Entry", {"voucher_no": so.name}), 0)
