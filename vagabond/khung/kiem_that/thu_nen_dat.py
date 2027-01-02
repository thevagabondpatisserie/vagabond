# -*- coding: utf-8 -*-
"""Nên đặt thêm bao nhiêu hộp bánh mùa, chạy THẬT trên ERPNext (anh Việt chọn 30/12/2026: vượt chỉ nhắc).

Bản giả không trả lời được: câu SQL đọc sổ kho, công thức, phiếu kiểm kê có chạy không; ô mới có thật trên
đơn mua không; đơn đặt vượt có ghi sổ được không; phiếu đếm tự mở có đụng tồn kho hay khoá kho không.
Món, kho, nhà cung cấp, mùa dựng riêng cho ca, dữ liệu giả, tự lùi về điểm lưu.
"""

import frappe
from frappe.utils import add_days, flt, now_datetime, today

from vagabond import bao_bi as bb
from vagabond import hang_duoc_mua, kiem_ke, mua_hang, nen_dat
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.tat_lo_545 import _phieu
from vagabond.khung.kiem_that.thu_bao_bi_1013 import _dat_tay, _mon, _the_gioi, _xin
from vagabond.khung.kiem_that.thu_ma_trung_992 import _nhom
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu


def _mua(w):
	"""Mùa đang ở nửa đầu: dự bán 100, hôm qua giao 50, ngày kia khách đặt 8."""
	bao_bi, w.nhom = w.nhom, _nhom("Bánh ngọt")
	w.banh = _mon(w, "Bánh giả " + w.chu)
	w.nhom = bao_bi
	mv = frappe.get_doc({"doctype": "Vagabond Mua Vu", "ten_mua": "Mùa thử " + w.chu, "tinh_trang": "Dang ban",
		"tu_ngay": add_days(today(), -10), "den_ngay": add_days(today(), 20)})
	mv.append("dong", {"ma_hang": w.banh, "ten_banh": "Bánh giả"})
	for ngay, sl in ((-1, 50), (2, 8)):
		mv.append("lich", {"ngay": add_days(today(), ngay), "ma_hang": w.banh, "so_luong": sl})
	_luu(mv)
	frappe.db.set_value("Vagabond Mua Vu Dong", mv.dong[0].name, {"du_ban": 100, "du_ban_luc": now_datetime()})
	return mv


@ca("nên đặt thật: bánh Noel giả bán tiếp sang mùa sau thì cup chỉ tính đơn đã đặt; hộp khai cho bánh của mùa đã hết thì không nên đặt thêm")
def _keo_sang():
	w = _the_gioi()
	mv = _mua(w)
	keo, bao_bi = w.banh, w.nhom
	w.nhom = _nhom("Bánh ngọt")
	het = _mon(w, "Bánh hết mùa giả " + w.chu)
	w.nhom = bao_bi
	cu = frappe.get_doc({"doctype": "Vagabond Mua Vu", "ten_mua": "Mùa trước " + w.chu, "tinh_trang": "Dang ban", "tu_ngay": add_days(today(), -40), "den_ngay": add_days(today(), -11)})
	for m in (keo, het):
		cu.append("dong", {"ma_hang": m, "ten_banh": "Bánh giả"})
	_luu(cu)
	h1, h2 = _mon(w, "Hộp kéo giả " + w.chu), _mon(w, "Hộp hết giả " + w.chu)
	bb.luu(h1, {"banh": keo, "phan": "Hộp lớn"})
	bb.luu(h2, {"phan": "Hộp lớn"})
	frappe.db.set_value("Item", h2, bb.O_BANH, het)
	la("có dự bán thì theo dự bán", nen_dat.tinh([h1])[h1]["can"], 50.0)
	frappe.db.set_value("Vagabond Mua Vu Dong", mv.dong[0].name, {"du_ban": 0, "du_ban_luc": None})
	d = nen_dat.tinh([h1, h2])
	la("chưa có dự bán: đúng 8 khách đặt, không nhân nhịp bán", (d[h1]["can"], d[h1]["nen"], "chỉ tính đơn khách" in d[h1]["giai"]), (8.0, 8.0, True))
	la("bánh đã hết mùa", (d[h2]["chua_biet"], d[h2]["nen"], "đã hết từ" in d[h2]["giai"]), (0, 0.0, True))
	la("đặt thêm thì hỏi lý do", [v["ma"] for v in nen_dat.xem([{"ma": h2, "sl": 5}])["vuot"]], [h2])
	frappe.db.set_value("Vagabond Mua Vu", mv.name, "den_ngay", add_days(today(), -1))
	la("không còn mùa nào chạy vẫn biết là hết mùa", nen_dat.tinh([h2])[h2]["nen"], 0.0)


def _bin(ma, kho):
	return flt(frappe.db.get_value("Bin", {"item_code": ma, "warehouse": kho}, "actual_qty"))


@ca("nên đặt thật: hộp khai cho bánh mùa, đặt vượt vẫn ghi sổ được và giữ lý do, người đặt; phiếu đếm tự mở không đụng tồn; đếm xong số đổi ngay")
def _tron():
	w = _the_gioi()
	_mua(w)
	hop, thuong = _mon(w, "Hộp giả " + w.chu), _mon(w, "Dây ruy băng " + w.chu)
	bb.luu(hop, {"banh": w.banh, "phan": "Hộp lớn"})
	la("mở lại thấy bánh đã khai", (bb.xem(hop)["v"]["banh"], bb.xem(hop)["ten_banh"]), (w.banh, {w.banh: "Bánh giả " + w.chu}))
	_phieu(w.ct, w.kho, hop, 100, "Material Receipt", 1000)
	d = nen_dat.tinh([hop, thuong])
	la("cần 50, đang có 100; dây ruy băng chưa xuất lần nào thì ghi chưa đủ số liệu", (d[thuong]["chua_biet"], d[hop]["can"], d[hop]["co"], d[hop]["nen"], d[hop]["dem_luc"]), (3, 50.0, 100.0, 0.0, None))
	x = nen_dat.xem([{"ma": hop, "sl": 78}, {"ma": thuong, "sl": 5}])
	la("màn hỏi lý do đúng một món", [(v["ma"], v["dat"], v["nen"]) for v in x["vuot"]], [(hop, 78.0, 0.0)])

	frappe.clear_messages()
	po = _dat_tay(w, [(hop, 78), (thuong, 5)])
	po.reload()
	la("đơn trên Desk, chưa lý do: vẫn ghi sổ", (po.docstatus, po.get(nen_dat.O_LY_DO) or "", bool(po.get(nen_dat.O_AI))), (1, "", True))
	dung("có nhắc", any("nên đặt 0" in str(m) for m in frappe.local.message_log))
	la("dòng giữ số hệ thống tính", (po.items[0].get(nen_dat.O_NEN), "Còn cần 50" in (po.items[0].get(nen_dat.O_GIAI) or ""), po.items[1].get(nen_dat.O_GIAI) or ""), (0.0, True, ""))
	xem = mua_hang.xem_po(po.name)
	dung("màn đơn mua thấy dấu đặt vượt", xem["vuot"]["ai"] and "Còn cần 50" in xem["mon"][0]["nen_vi"])
	la("đơn đang về được trừ, chính đơn đó thì không tự trừ mình", (nen_dat.tinh([hop])[hop]["dang_ve"], nen_dat.tinh([hop], bo_qua_don=po.name)[hop]["dang_ve"]), (78.0, 0.0))
	po.cancel()

	# Đơn mua nháp cũng là đã đặt, kể cả hẹn về kho khác Kho tổng (Codex 30/12/2026, PR 1305).
	can = nen_dat.tinh([hop])[hop]["can"]
	nhap = frappe.get_doc({"doctype": "Purchase Order", "supplier": w.ncc, "company": w.ct, "transaction_date": today(), "schedule_date": today(),
		"items": [{"item_code": hop, "qty": 60, "uom": w.dvt, "conversion_factor": 1, "rate": 1000, "warehouse": w.kho, "schedule_date": today()}]})
	nhap.flags.ignore_permissions = True
	_luu(nhap)
	la("đơn nháp được trừ như đơn đang về, chính đơn đó thì không tự trừ mình",
		(can, nen_dat.tinh([hop])[hop]["dang_ve"], nen_dat.tinh([hop], bo_qua_don=nhap.name)[hop]["dang_ve"]), (50.0, 60.0, 0.0))
	frappe.db.set_value("Purchase Order Item", nhap.items[0].name, "schedule_date", add_days(today(), 40))
	la("đơn nháp hẹn sau ngày hết mùa thì không tính", nen_dat.tinh([hop])[hop]["dang_ve"], 0.0)
	frappe.db.set_value("Purchase Order Item", nhap.items[0].name, "schedule_date", today())
	frappe.db.set_value("Purchase Order", nhap.name, "vgb_huy", 1)
	la("đơn nháp đã Huỷ phiếu thì không tính", nen_dat.tinh([hop])[hop]["dang_ve"], 0.0)

	_xin(w, [(hop, 40)])
	ten = nen_dat.mo_phieu_dem([hop, thuong], chot=0)
	nen._DA_TAO.extend(("Phieu Kiem Ke", t) for t in ten)
	la("một kho một phiếu, bấm xin lần hai không mở thêm", (len(ten), nen_dat.mo_phieu_dem([hop], chot=0)), (1, []))
	kk = frappe.get_doc("Phieu Kiem Ke", ten[0])
	la("đúng kho, đúng mã", (kk.kho, [r.item_code for r in kk.items], kk.trang_thai), (w.kho, [hop], "Đang kiểm"))
	man = kiem_ke.mo_phieu(kk.name)
	la("người đếm không thấy tồn sổ, kể cả quản lý; phiếu không tự ghi sổ", (man["dem_mu"], man["items"][0]["ton_he_thong"], man["tu_ghi_so"], man["dem_bao_bi"]), (1, None, 0, 1))
	dung("đang đếm vẫn nhập xuất được", kk.name not in [p["phieu"] for p in kiem_ke._phieu_dang_khoa()])
	_phieu(w.ct, w.kho, hop, 1, "Material Issue")
	kk.items[0].update({"so_luong": 30, "vgb_tren_banh": 5, "da_dem": 1})
	kk.save()
	la("đang đếm dở thì chưa dùng số đếm", nen_dat.tinh([hop])[hop]["co"], 99.0)
	kk.trang_thai = "Chờ duyệt"
	kk.save()
	kk.reload()
	d = nen_dat.tinh([hop])[hop]
	la("chốt xong dùng số đếm ngay: 30 rời, 5 đang đựng bánh; còn thiếu 15", (kk.trang_thai, d["co"], d["nen"], bool(d["dem_luc"])), ("Chờ duyệt", 35.0, 15.0, True))
	la("tồn sổ chưa đổi khi chưa ai duyệt", _bin(hop, w.kho), 99.0)
	la("vừa đếm xong thì xin thêm không mở phiếu nữa", nen_dat.mo_phieu_dem([hop], chot=0), [])
	po = _dat_tay(w, [(hop, 15)])
	po.reload()
	la("đặt đúng số thì không có dấu vượt", (po.docstatus, po.get(nen_dat.O_AI) or "", po.items[0].get(nen_dat.O_NEN)), (1, "", 15.0))


@ca("nên đặt thật: cup nằm trong công thức bánh mùa thì tự biết, dùng cho bánh không làm mất cup; công thức hỏng không cản đơn mua")
def _cong_thuc():
	w = _the_gioi()
	mv = _mua(w)
	cup = _mon(w, "Cup giả " + w.chu)
	bom = frappe.get_doc({"doctype": "BOM", "item": w.banh, "company": w.ct, "quantity": 10, "is_active": 1, "is_default": 1,
		"rm_cost_as_per": "Valuation Rate", "items": [{"item_code": cup, "qty": 20, "uom": w.dvt, "rate": 1}]})
	bom.flags.ignore_permissions = True
	_luu(bom)
	bom.submit()
	la("chưa có tồn: mỗi bánh hai cup, còn 50 bánh", [nen_dat.tinh([cup])[cup][k] for k in ("can", "co", "nen", "nguon")], [100.0, 0.0, 100.0, "cong_thuc"])
	# Hộp quà chứa 4 bánh, dự bán 10 hộp: thêm 40 bánh, 80 cup. Hộp quà có công thức riêng thì cũng ra đúng số đó.
	bao_bi, w.nhom = w.nhom, _nhom("Bánh ngọt")
	qua = _mon(w, "Hộp quà giả " + w.chu)
	w.nhom = bao_bi
	mv.reload()
	mv.append("dong", {"ma_hang": qua, "ten_banh": "Hộp quà giả"})
	mv.append("dinh_muc", {"ma_hop": qua, "ma_banh": w.banh, "so_luong": 4})
	mv.save(ignore_permissions=True)
	frappe.db.set_value("Vagabond Mua Vu Dong", mv.dong[1].name, {"du_ban": 10, "du_ban_luc": now_datetime()})
	la("cộng bánh nằm trong hộp quà", nen_dat.tinh([cup])[cup]["can"], 180.0)
	bom2 = frappe.get_doc({"doctype": "BOM", "item": qua, "company": w.ct, "quantity": 1, "is_active": 1, "is_default": 1,
		"rm_cost_as_per": "Valuation Rate", "items": [{"item_code": w.banh, "qty": 4, "uom": w.dvt, "rate": 1, "bom_no": bom.name}]})
	bom2.flags.ignore_permissions = True
	_luu(bom2)
	bom2.submit()
	la("hộp quà có công thức thì không cộng hai lần", nen_dat.tinh([cup])[cup]["can"], 180.0)
	cu, nen_dat._mot_ma = nen_dat._mot_ma, None
	try:
		po = _dat_tay(w, [(cup, 500)])
	finally:
		nen_dat._mot_ma = cu
	la("phép tính hỏng thì đơn vẫn ghi sổ", (po.docstatus, po.get(nen_dat.O_AI) or ""), (1, ""))


@ca("nên đặt thật cho mọi món: nguyên liệu dùng quanh năm có số từ phiếu xuất kho, khớp số máy soạn; đơn đang về, đơn nháp được trừ; đặt quá mức chỉ nhắc")
def _deu():
	from unittest import mock as um

	from vagabond import ton_toi_thieu as tt
	from vagabond.khung.kiem_that.thu_ton_toi_thieu_1019 import _dung, _tinh

	w = _dung()
	may = _tinh(w)["mua"][0]
	so_may, kho = may["sl"] * may["he_so"], {w.mon: [w.kho]}
	so = lambda: (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"))  # noqa: E731
	truoc = so()
	with um.patch.object(tt, "_nhom", lambda: [w.nhom]), um.patch("vagabond.nen_dat_deu._so_ngay_cai", lambda: (3, 7)):
		tinh = lambda **k: nen_dat.tinh([w.mon], **dict({"kho_nhan": kho}, **k))[w.mon]  # noqa: E731
		d = tinh()
		la("khớp số máy soạn mỗi sáng, có lý do", (d["chua_biet"], d["nen"], "còn 200" in d["giai"]), (0, so_may, True))
		dung("mức đủ dùng không thấp hơn số nên đặt", d["muc"] >= d["nen"] > 0)
		la("kho khác chưa xuất lần nào thì không đoán", tinh(kho_nhan={w.mon: [w.bep]})["chua_biet"], 3)

		ten = tt.lap_phieu([dict(may, sl=may["sl"] + 5000)], kho=w.kho, bo_phan=tt.BO_PHAN_KE_HOACH)
		la("kế hoạch sản xuất đang thiếu nhiều hơn thì theo kế hoạch", tinh()["nen"], (may["sl"] + 5000) * may["he_so"])
		la("kế hoạch thiếu ở kho này không làm kho khác phải mua", tinh(kho_nhan={w.mon: [w.bep]})["chua_biet"], 3)
		ten_bep = tt.lap_phieu([dict(may, sl=may["sl"] + 7)], kho=w.bep, bo_phan=tt.BO_PHAN_KE_HOACH)
		la("kho chưa có lịch sử xuất vẫn biết phần kế hoạch thiếu", (tinh(kho_nhan={w.mon: [w.bep]})["nen"], tinh()["nen"]),
			((may["sl"] + 7) * may["he_so"], (may["sl"] + 5000) * may["he_so"]))
		frappe.get_doc("Material Request", ten_bep).cancel()

		def don(sl, ghi, dong=None):
			po = frappe.get_doc({"doctype": "Purchase Order", "supplier": w.a, "company": w.ct, "transaction_date": today(), "schedule_date": today(),
				"items": [{"item_code": w.mon, "qty": sl, "uom": w.nho, "conversion_factor": 1, "rate": 100, "warehouse": w.kho, "schedule_date": today(),
					"material_request": ten if dong else None, "material_request_item": dong}]})
			po.flags.ignore_permissions = True
			_luu(po)
			if ghi:
				po.submit()
			po.reload()
			return po

		dong = frappe.db.get_value("Material Request Item", {"parent": ten}, "name")
		can = (may["sl"] + 5000) * may["he_so"]
		for duyet in ({}, {"nguoi_duyet_dong": "Administrator", "sl_duyet": may["sl"] + 5000, "duyet_luc": now_datetime()}):
			if duyet:
				frappe.db.set_value("Material Request Item", dong, duyet)
			po = don(can - 4000, 0)
			la("đơn nháp lập tay lo được một phần, phiếu %s duyệt" % ("đã" if duyet else "chưa"),
				(tinh()["nen"], tinh(bo_qua_don=po.name)["nen"]), (4000.0, can))
			frappe.db.set_value("Purchase Order", po.name, "vgb_huy", 1)
		po = don(can - 4000, 0, dong)
		la("đơn nháp giữ một phần kế hoạch thì chỉ còn thiếu phần kia; xác nhận chính đơn đó thì tính đủ",
			(tinh()["nen"], tinh(bo_qua_don=po.name)["nen"]), (4000.0, can))
		frappe.db.set_value("Purchase Order", po.name, "vgb_huy", 1)
		frappe.get_doc("Material Request", ten).cancel()
		la("huỷ phiếu kế hoạch thì về số thường", tinh()["nen"], so_may)
		po = don(3000, 0)
		la("đơn nháp đã đủ dùng thì chưa cần mua, chính đơn đó thì không tự trừ mình", (tinh()["nen"], tinh(bo_qua_don=po.name)["nen"]), (0.0, so_may))
		frappe.db.set_value("Purchase Order", po.name, "vgb_huy", 1)
		la("đơn nháp đã Huỷ phiếu thì không tính là đang về", tinh()["nen"], so_may)
		po = don(d["muc"], 1)
		la("mua tới mức đủ dùng: không dấu vượt", (po.docstatus, po.get(nen_dat.O_AI) or "", po.items[0].get(nen_dat.O_NEN)), (1, "", so_may))
		po.cancel()
		# Hai mã theo hãng của cùng một món: mỗi mã trong mức mà cả đơn vượt thì vẫn phải nhắc (Codex PR 1304).
		hang = _luu(frappe.get_doc({"doctype": "Item", "item_code": w.mon + "-H", "item_name": "Món theo hãng giả " + nen.chu_thu(), "item_group": w.nhom,
			"stock_uom": frappe.db.get_value("Item", w.mon, "stock_uom"), "is_stock_item": 1, "is_purchase_item": 1, "has_batch_no": 0, "valuation_method": "Moving Average"})).name
		frappe.db.set_value("Item", hang, hang_duoc_mua.O_CHUNG, w.mon)
		hai = nen_dat.tinh([w.mon, hang], kho_nhan={w.mon: [w.kho], hang: [w.kho]})
		muc = {m: hai[m]["muc"] for m in hai}
		la("mã theo hãng chung một nhu cầu với mã chung", (len(hai), len({x["nhom"] for x in hai.values()}), min(muc.values()) > 0), (2, 1, True))
		la("đặt riêng từng mã trong mức thì không nhắc, đặt cả hai thì nhắc một dòng",
			[[x["dat"] for x in nen_dat.tim_vuot(k, hai)] for k in ({w.mon: muc[w.mon]}, {hang: muc[hang]}, muc)], [[], [], [sum(muc.values())]])
		frappe.db.set_value("Item", hang, hang_duoc_mua.O_CHUNG, None)
		frappe.clear_messages()
		po = don(d["muc"] + 1, 1)
		la("quá mức: vẫn ghi sổ, có dấu vượt", (po.docstatus, bool(po.get(nen_dat.O_AI))), (1, True))
		dung("có nhắc", any("nên đặt" in str(m) for m in frappe.local.message_log))
		la("đơn đang về được trừ", tinh()["nen"], 0.0)
	la("không ghi sổ cái, sổ kho", so(), truoc)
