"""v923 Phiếu Đề xuất công thức: ca tích hợp THẬT trên ERPNext (Linh báo 21/12/2026).

Tầng khung chốt phép thuần. Tầng này hỏi điều bản giả không trả lời được:
  - câu SQL tìm mã bán thành phẩm chưa có công thức (ma_chua_ct) chạy được trên cây
    nhóm thật; gợi ý mã và gia_ma trả cờ chua_ct;
  - Tạo mã gắn công thức vào ĐÚNG mã Kế toán đã tạo trước, không tạo mã mới, ghi sổ
    được trên ERPNext thật; mã đã có công thức thì Gửi và Tạo bị chặn;
  - mã cấp Kế toán chọn tay được dùng, phiếu mở ra báo trước mã cấp; mã ngoài nhóm
    bán thành phẩm bánh bị chặn;
  - Bếp ghi một size, lưu xong có đủ size, Tạo mã ra công thức đúng số máy tính.
Chỉ dùng mã thử ngẫu nhiên của ca (_the_gioi), không đọc hay sửa bản ghi thật.
Tin Zalo cho Kế toán thay bằng hàm rỗng. Điểm lưu của nen.py.
"""

import json
import unittest.mock as um

import frappe

from vagabond import de_xuat_cong_thuc as dx
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import _dong, _the_gioi


def _btp(ma, ten, dvt="Gram", ton=0):
	it = frappe.get_doc({"doctype": "Item", "item_code": ma, "item_name": ten, "item_group": dx.NHOM_THANH_PHAN,
		"stock_uom": dvt, "is_stock_item": ton, "include_item_in_manufacturing": 1})
	it.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item", it.name))
	return it.name


def _phieu_ct(w, ma_btp):
	d = json.loads(json.dumps(w["du_lieu"]))
	# Dòng Mousse (thành phần mới) thành dòng ghi công thức cho mã Kế toán đã tạo trước.
	d["dong"][1].update({"ma": ma_btp, "ct_cho_ma": 1})
	return d


@ca("v923 Kế toán tạo mã BTP trước: Bếp ghi công thức cho mã đó, Tạo mã gắn công thức vào đúng mã, không tạo mã trùng")
def _ct_cho_ma():
	w = _the_gioi()
	ma = _btp("KT923-BTP-" + w["tag"], "BTP Banana cremeux thử " + w["tag"])
	co_ct = _btp("KT923-CO-" + w["tag"], "BTP đã có công thức thử " + w["tag"])
	b = frappe.get_doc({"doctype": "BOM", "item": co_ct, "company": nen.cong_ty(), "quantity": 100, "uom": "Gram",
		"rm_cost_as_per": "Valuation Rate", "items": [{"item_code": w["duong"], "qty": 50}]})
	b.insert(ignore_permissions=True); nen._DA_TAO.append(("BOM", b.name)); b.submit()
	la("ma_chua_ct: mã chưa có công thức mới được ghi công thức; mã đã có, nguyên liệu thì không",
		dx.ma_chua_ct([ma, co_ct, w["bo"]]), {ma})
	la("gia_ma báo chua_ct", (dx.gia_ma(ma)["chua_ct"], dx.gia_ma(co_ct)["chua_ct"]), (1, 0))
	gy = {u["ma"]: u.get("chua_ct") for u in dx.goi_y_ma("Banana cremeux thử " + w["tag"])}
	la("gợi ý mã gần giống mang cờ chua_ct", gy.get(ma), 1)
	truoc = frappe.db.count("Item", {"item_group": dx.NHOM_THANH_PHAN})
	with um.patch.object(dx, "_bao_khai", lambda doc: None):
		r = dx.luu(None, "Bánh thử " + w["tag"], json.dumps(_phieu_ct(w, ma)), dx.LOAI_MOI)
		r = dx.gui(r["name"])
	r = dx.tao_nhap(r["name"], json.dumps(w["tp"]))
	kq = r["ket_qua"]
	la("phiếu ghi mã được gắn công thức", kq.get("ct_cho_ma"), [ma])
	la("không tạo mã thành phần mới (chỉ 4 mã cấp cho 2 size)", frappe.db.count("Item", {"item_group": dx.NHOM_THANH_PHAN}) - truoc, 4)
	theo_ma = {x["ma"]: x["bom"] for x in kq["bom"]}
	la("công thức của mã Kế toán tạo: 400 đường, mẻ 500", (_dong(theo_ma[ma]), frappe.db.get_value("BOM", theo_ma[ma], "quantity")),
		([(w["duong"], 400.0)], 500.0))
	c2 = kq["cap"]["16"][dx.CAP2]
	dung("cấp 2 size 16 dùng mã đó 200 g", (ma, 200.0) in _dong(theo_ma[c2]))
	r = dx.ghi_so_tat_ca(r["name"])
	la("ghi sổ xong, công thức của mã là bản đang dùng", (r["trang_thai"], frappe.db.get_value("BOM", theo_ma[ma], ["docstatus", "is_default"])),
		(dx.TT_XONG, (1, 1)))
	la("mã giờ đã có công thức", dx.ma_chua_ct([ma]), set())
	# Mã đã có công thức: Gửi bị chặn, không tạo bản thứ hai.
	with um.patch.object(dx, "_bao_khai", lambda doc: None):
		r2 = dx.luu(None, "Bánh thử 2 " + w["tag"], json.dumps(_phieu_ct(w, co_ct)), dx.LOAI_MOI)
		try:
			dx.gui(r2["name"])
			dung("Gửi bị chặn khi mã đã có công thức", False)
		except frappe.ValidationError as e:
			dung("Gửi bị chặn khi mã đã có công thức", co_ct + " đã có công thức" in str(e))


@ca("v923 Tạo mã: mã đã có công thức sau khi gửi (phiếu khác vừa ghi sổ) thì Tạo bị chặn, không tạo bản thứ hai")
def _ct_cho_ma_tao_chan():
	w = _the_gioi()
	ma = _btp("KT923-BTP2-" + w["tag"], "BTP Rice cream thử " + w["tag"])
	with um.patch.object(dx, "_bao_khai", lambda doc: None):
		r = dx.luu(None, "Bánh thử " + w["tag"], json.dumps(_phieu_ct(w, ma)), dx.LOAI_MOI)
		r = dx.gui(r["name"])
	b = frappe.get_doc({"doctype": "BOM", "item": ma, "company": nen.cong_ty(), "quantity": 100, "uom": "Gram",
		"rm_cost_as_per": "Valuation Rate", "items": [{"item_code": w["duong"], "qty": 50}]})
	b.insert(ignore_permissions=True); nen._DA_TAO.append(("BOM", b.name)); b.submit()
	try:
		dx.tao_nhap(r["name"], json.dumps(w["tp"]))
		dung("Tạo bị chặn", False)
	except frappe.ValidationError as e:
		dung("Tạo bị chặn, nói rõ mã đã có công thức", ma + " đã có công thức" in str(e))
	la("chỉ một công thức cho mã", frappe.db.count("BOM", {"item": ma}), 1)
	la("phiếu vẫn Chờ Kế toán", frappe.db.get_value(dx.DT, r["name"], "trang_thai"), dx.TT_CHO)


@ca("v923 Kế toán chọn tay mã cấp: phiếu báo trước mã cấp, Tạo mã dùng mã đã chọn; mã ngoài nhóm bị chặn")
def _chon_ma_cap():
	w = _the_gioi()
	ten = "Bánh thử " + w["tag"]
	cung_ten = _btp("KT923-C2-16-" + w["tag"], "BTP CAP2 %s Size 16" % ten, "Cái", 1)
	chon = _btp("KT923-C2-20-" + w["tag"], "BTP CAP2 %s Size 18" % ten, "Cái", 1)
	with um.patch.object(dx, "_bao_khai", lambda doc: None):
		r = dx.luu(None, ten, json.dumps(w["du_lieu"]), dx.LOAI_MOI)
		r = dx.gui(r["name"])
	r = dx.chi_tiet(r["name"])
	la("phiếu báo trước: size 16 cấp 2 máy tìm theo tên", [m["ma"] for m in r["ma_cap"]["16"][dx.CAP2]["may"]], [cung_ten])
	la("size 20 cấp 2 chưa có mã", r["ma_cap"]["20"][dx.CAP2]["may"], [])
	try:
		dx.tao_nhap(r["name"], json.dumps(w["tp"]), json.dumps({"20": {dx.CAP2: w["bo"]}}))
		dung("mã nguyên liệu làm mã cấp bị chặn", False)
	except frappe.ValidationError as e:
		dung("mã nguyên liệu làm mã cấp bị chặn", "không phải mã bán thành phẩm bánh" in str(e) or "thành phần của phiếu" in str(e))
	# Codex #900 vòng 2: chọn cho size 20 đúng mã máy tự tìm cho size 16 thì chặn, không tạo hai công thức trên một mã.
	bom_truoc = frappe.db.count("BOM", {"item": cung_ten})
	try:
		dx.tao_nhap(r["name"], json.dumps(w["tp"]), json.dumps({"20": {dx.CAP2: cung_ten}}))
		dung("mã tự tìm size 16 chọn lại cho size 20 bị chặn", False)
	except frappe.ValidationError as e:
		dung("mã tự tìm size 16 chọn lại cho size 20 bị chặn", "đã dùng cho" in str(e) and cung_ten in str(e))
	la("không công thức nào được tạo cho mã đó", frappe.db.count("BOM", {"item": cung_ten}), bom_truoc)
	r = dx.luu(r["name"], None, json.dumps(w["du_lieu"]), dx.LOAI_MOI, ma_cap=json.dumps({"20": {dx.CAP2: chon}}))
	la("lưu xong phiếu báo mã đã chọn", r["ma_cap"]["20"][dx.CAP2]["chon"], chon)
	truoc = frappe.db.count("Item", {"item_group": dx.NHOM_THANH_PHAN})
	r = dx.tao_nhap(r["name"], json.dumps(w["tp"]), json.dumps({"20": {dx.CAP2: chon}}))
	kq = r["ket_qua"]
	la("cấp 2 hai size: mã cùng tên và mã Kế toán chọn", (kq["cap"]["16"][dx.CAP2], kq["cap"]["20"][dx.CAP2]), (cung_ten, chon))
	# Mới: thành phần Mousse + cấp 1 hai size = 3 mã.
	la("không tạo mã cấp 2 nào", frappe.db.count("Item", {"item_group": dx.NHOM_THANH_PHAN}) - truoc, 3)
	theo_ma = {x["ma"]: x["bom"] for x in kq["bom"]}
	la("thành phẩm size 20 gồm một cái mã đã chọn", [q for m, q in _dong(theo_ma[w["tp"]["20"]]) if m == chon], [1.0])


@ca("v923 Bếp ghi một size: lưu xong đủ size theo diện tích khuôn, Tạo mã ra công thức đúng số máy tính")
def _mot_size():
	w = _the_gioi()
	d = json.loads(json.dumps(w["du_lieu"]))
	for x in d["dong"]:
		x["gram"] = {"16": x["gram"]["16"]}
	with um.patch.object(dx, "_bao_khai", lambda doc: None):
		r = dx.luu(None, "Bánh thử " + w["tag"], json.dumps(d), dx.LOAI_MOI)
		la("lưu xong có size 20 máy tính", [(x["gram"].get("20"), x.get("gram_may")) for x in r["du_lieu"]["dong"]],
			[(156, ["20"]), (312, ["20"]), (3.0, ["20"])])
		r = dx.gui(r["name"])
	r = dx.tao_nhap(r["name"], json.dumps(w["tp"]))
	kq = r["ket_qua"]
	theo_ma = {x["ma"]: x["bom"] for x in kq["bom"]}
	la("cấp 1 size 20: 156 bơ", _dong(theo_ma[kq["cap"]["20"][dx.CAP1]]), [(w["bo"], 156.0)])
	la("thành phẩm size 20: hoa giữ 3", [q for m, q in _dong(theo_ma[w["tp"]["20"]]) if m == w["hoa"]], [3.0])
