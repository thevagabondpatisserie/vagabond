"""v880 Chụp trang sổ công thức thành phiếu: ca tích hợp THẬT trên ERPNext.

Tầng khung chốt phép thuần (đọc câu trả lời AI, khớp mã, dòng chờ chọn, kiểm lúc gửi).
Tầng này hỏi điều bản giả không trả lời được: doc_anh có tạo phiếu Nháp thật, ảnh lưu
riêng tư gắn đúng phiếu, việc nền chay ghi nháp lên phiếu; Bếp chọn dòng vàng rồi gửi;
Kế toán xếp cấp, size rồi Tạo mã: công thức con dựng từ sổ (trong đó một thành phần mới
dùng thành phần mới khác, mẻ ra máy cộng) có qua validation BOM của ERPNext không.

AI thay bằng câu trả lời giả (không gọi ra ngoài), việc nền không đẩy vào hàng đợi,
ứng viên mã lấy từ mã thử của ca. Dữ liệu giả, mã thử ngẫu nhiên, điểm lưu của nen.py.
"""

import base64
import json
import unittest.mock as um
import uuid

import frappe

from vagabond import de_xuat_cong_thuc as dx
from vagabond import doc_so_cong_thuc as ds
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import _dong, _nhom, _uom
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import vao_nhom_nl
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu


def _jpg():
	"""Ảnh JPEG thật (Frappe mở ảnh để bỏ EXIF lúc lưu tệp), nội dung giả."""
	import io

	from PIL import Image
	b = io.BytesIO()
	Image.new("RGB", (60, 80), (240, 235, 220)).save(b, "JPEG")
	return base64.b64encode(b.getvalue()).decode()


@ca("v880 chụp sổ: ảnh riêng tư gắn phiếu, máy đọc thành nháp, Bếp chọn dòng vàng rồi gửi, Kế toán xếp cấp và Tạo mã ra BOM thật")
def _chup_so():
	_uom("Gram"); _uom("Cái")
	tag = uuid.uuid4().hex[:4].upper()
	_nhom(dx.NHOM_THANH_PHAN, "KSA" + tag)
	_nhom(dx.NHOM_CAP, "KSB" + tag)
	dao_hop, dao_tuoi, duong = _mon_thu("KT880-DAOH-" + tag), _mon_thu("KT880-DAOT-" + tag), _mon_thu("KT880-DUONG-" + tag)
	tp = _mon_thu("KT880-TP16-" + tag)
	for m in (dao_hop, dao_tuoi, duong):
		frappe.db.set_value("Item", m, "valuation_rate", 100, update_modified=False)
	vao_nhom_nl(dao_hop, dao_tuoi, duong)
	dvt = frappe.db.get_value("Item", duong, "stock_uom")
	uv = [{"ma": dao_hop, "ten": "Đào ngâm hộp", "dvt": dvt}, {"ma": dao_tuoi, "ten": "Đào tươi", "dvt": dvt},
		{"ma": duong, "ten": "Đường cát trắng", "dvt": dvt}]
	tra_loi = json.dumps({"ten_banh": "Bánh thử " + tag, "cong_thuc": [
		{"ten": "Đào confit", "me": None, "dong": [
			{"viet": "Đào ngâm hộp", "sl": 300, "dvt": "", "chac": True},
			{"viet": "Đường", "sl": 100, "dvt": "", "chac": True},
			{"viet": "Đào", "sl": 100, "dvt": "", "chac": True}]},
		{"ten": "Ganache đào", "me": 600, "dong": [
			{"viet": "Đào confit", "sl": 250, "dvt": "", "chac": True},
			{"viet": "Đường", "sl": 50, "dvt": "", "chac": True}]}]}, ensure_ascii=False)

	with um.patch.object(ds, "_xep", lambda name: None), um.patch.object(dx, "_bao_khai", lambda doc: None):
		r = ds.doc_anh(json.dumps([_jpg()]))
		name = r["name"]
		la("phiếu mới là Nháp, máy đang đọc", (r["trang_thai"], r["ai_trang_thai"]), (dx.TT_NHAP, ds.AI_DANG))
		tep = frappe.get_all("File", filters={"attached_to_doctype": dx.DT, "attached_to_name": name}, fields=["name", "is_private", "file_url"])
		for f in tep:
			nen._DA_TAO.append(("File", f.name))
		la("một ảnh, riêng tư, gắn đúng phiếu", [(f.is_private, f.file_url in r["anh_so"]) for f in tep], [(1, True)])
		try:
			dx.luu(name, "Sửa lúc đang đọc", json.dumps({"sizes": [], "dong": []}), dx.LOAI_MOI)
			dung("đang đọc thì không lưu đè được", False)
		except frappe.ValidationError:
			dung("đang đọc thì không lưu đè được", True)

		with um.patch.object(ds, "_goi_ai", lambda anh: tra_loi), um.patch.object(ds, "_luot_thang", lambda: True), \
				um.patch.object(ds, "_ung_vien", lambda viet, cach=None: dx.xep_goi_y(viet, uv)):
			ds.chay(name)
		r = dx.chi_tiet(name)
		la("đọc xong", (r["ai_trang_thai"], r["ten_banh"]), (ds.AI_XONG, "Bánh thử " + tag))
		d = r["du_lieu"]
		la("hai thành phần mới, chưa xếp cấp", [(x["ten"], x["dich"]) for x in d["dong"]], [("Đào confit", ""), ("Ganache đào", "")])
		c0, c1 = d["dong"][0]["con"]["dong"], d["dong"][1]["con"]["dong"]
		la("Đào ngâm hộp tự có mã, Đào chờ chọn", [(y.get("ma"), y.get("can_chon")) for y in c0], [(dao_hop, None), (duong, None), (None, 1)])
		la("Ganache dùng Đào confit trong phiếu", c1[0].get("dong_id"), d["dong"][0]["id"])

		try:
			dx.gui(name)
			dung("còn dòng vàng thì Gửi bị chặn", False)
		except frappe.ValidationError:
			dung("còn dòng vàng thì Gửi bị chặn", True)

		# Bếp bấm chọn Đào tươi, ghi mẻ ra rồi Gửi (app lưu trước rồi gửi). Sổ không ghi đơn
		# vị nên dòng lấy đơn vị kho của mã (mã thử của bench không tính bằng gram).
		la("sổ không ghi đơn vị: dòng lấy đơn vị của mã", c0[0]["dvt"], dvt)
		c0[2].update({"ma": dao_tuoi, "ten": "Đào tươi", "dvt": dvt})
		d["dong"][0]["con"]["me"] = 500
		dx.luu(name, r["ten_banh"], json.dumps(d), dx.LOAI_MOI)
		r = dx.gui(name)
		la("gửi xong thành Chờ Kế toán dù chưa cấp, chưa size", r["trang_thai"], dx.TT_CHO)
		d = r["du_lieu"]
		la("mẻ Bếp ghi giữ nguyên", float(d["dong"][0]["con"]["me"]), 500.0)
		dung("dòng đã chọn bỏ dấu chờ", "can_chon" not in d["dong"][0]["con"]["dong"][2])

		# v887 (Codex #845): chụp từ phiếu trống mang theo tên bánh, size Bếp đã nhập; máy đọc xong vẫn giữ.
		r2 = ds.doc_anh(json.dumps([_jpg()]), ten_banh="Bánh Bếp gõ " + tag, sizes='["20"]')
		for f in frappe.get_all("File", filters={"attached_to_doctype": dx.DT, "attached_to_name": r2["name"]}, pluck="name"):
			nen._DA_TAO.append(("File", f))
		la("phiếu chụp từ phiếu trống có sẵn tên, size", (r2["ten_banh"], r2["du_lieu"]["sizes"]), ("Bánh Bếp gõ " + tag, ["20"]))
		with um.patch.object(ds, "_goi_ai", lambda anh: tra_loi), um.patch.object(ds, "_luot_thang", lambda: True), \
				um.patch.object(ds, "_ung_vien", lambda viet, cach=None: dx.xep_goi_y(viet, uv)):
			ds.chay(r2["name"])
		r2 = dx.chi_tiet(r2["name"])
		la("đọc xong vẫn giữ tên Bếp gõ và size", (r2["ai_trang_thai"], r2["ten_banh"], r2["du_lieu"]["sizes"], len(r2["du_lieu"]["dong"])),
			(ds.AI_XONG, "Bánh Bếp gõ " + tag, ["20"], 2))

		# Kế toán xếp: Đào confit vào cấp 1, Ganache vào cấp 2, size 16.
		d["sizes"] = ["16"]
		d["dong"][0].update({"dich": dx.CAP1, "gram": {"16": 50}})
		d["dong"][1].update({"dich": dx.CAP2, "gram": {"16": 120}})
		# v898: bấm chip Vào đâu trên app gỡ dấu máy chưa chắc (xem_cap).
		for x in d["dong"]:
			x.pop("xem_cap", None)
		dx.luu(name, r["ten_banh"], json.dumps(d), dx.LOAI_MOI)
		r = dx.tao_nhap(name, json.dumps({"16": tp}))
	la("Tạo mã xong", r["trang_thai"], dx.TT_DA_TAO)
	kq = r["ket_qua"]
	theo_ma = {b["ma"]: b["bom"] for b in kq["bom"]}
	confit, ganache = kq["ma_moi"][d["dong"][0]["id"]], kq["ma_moi"][d["dong"][1]["id"]]
	la("công thức Đào confit đúng sổ, mẻ 500", (_dong(theo_ma[confit]), frappe.db.get_value("BOM", theo_ma[confit], "quantity")),
		(sorted([(dao_hop, 300.0), (duong, 100.0), (dao_tuoi, 100.0)]), 500.0))
	la("công thức Ganache dùng mã Đào confit vừa tạo, mẻ 600", (_dong(theo_ma[ganache]), frappe.db.get_value("BOM", theo_ma[ganache], "quantity")),
		(sorted([(confit, 250.0), (duong, 50.0)]), 600.0))
