# -*- coding: utf-8 -*-
"""Một mã cho mỗi loại hàng: ẩn mã theo hãng khi xin mua, hiện hãng được mua cho Thu mua, Kho.

Anh Việt chốt 23-24/12/2026: bếp xin mua chỉ thấy mã chung ("Whipping cream"), không thấy mã
theo hãng; Thu mua phải thấy hãng và tiêu chuẩn đã chốt lúc đặt, Kho thấy lúc nhận. Chọn hãng
ngoài danh sách thì CHỈ NHẮC, vẫn cho đặt.

Mã theo hãng chưa ngừng được: còn tồn, còn đơn chờ nhận, còn phiếu nhập chờ hoá đơn. Bỏ tích
Cho phép mua cũng không được, vì ERPNext (buying_controller.validate_items) chặn luôn phiếu
nhập và hoá đơn của mã đó. Nên trên Món có ô "Đã gom vào mã": màn xin mua ẩn mã có ô này, mọi
chứng từ đang dở vẫn chạy.

Hệ quả phải xử ở đây: bảng ánh xạ tên hàng nhà cung cấp còn trỏ mã theo hãng, trong khi phiếu
nhập mới mang mã chung (và ngược lại với phiếu nhập cũ). Hoá đơn NHÁP chưa nối thì đổi mã dòng
theo phiếu nhập cùng nhóm (`doi_ma_theo_phieu`), vì ERPNext đòi hai bên trùng mã.

Ô Thương hiệu (nhiều hãng cách nhau dấu chấm phẩy) và ô Quy cách là ô có sẵn, QT-37.
"""

import re

import frappe
from frappe.utils import cint, flt

O_CHUNG = "vgb_ma_chung"

TRUONG_MOI = {
	"Item": [
		{"fieldname": O_CHUNG, "label": "Đã gom vào mã", "fieldtype": "Link", "options": "Item",
			"insert_after": "custom_quy_cach", "no_copy": 1,
			"description": "Mã theo hãng đã gom vào một mã chung: màn xin mua ẩn mã này và chỉ hiện mã chung. "
				"Tồn kho, đơn mua, hoá đơn cũ của mã vẫn chạy bình thường."},
	],
}


# ================================================================== THUẦN


def _chu(s):
	from vagabond.duong_app import khong_dau

	return " ".join(re.findall(r"\w+", khong_dau(str(s or "")).lower()))


def ten_goi(hang):
	"""Các cách viết của một hãng: "Ông Thọ (Vinamilk)" ra "ong tho" và "vinamilk". THUẦN."""
	s = str(hang or "")
	return [c for c in [_chu(re.sub(r"\([^)]*\)", " ", s))] + [_chu(x) for x in re.findall(r"\(([^)]*)\)", s)] if c]


def da_chot(ten_hang, thuong_hieu):
	"""Tên hàng của nhà cung cấp có ghi một hãng được mua không. THUẦN.

	None: món chưa khai hãng, không có gì để nhắc. So theo chữ không dấu, trọn từ; hãng từ 5
	chữ cái thì cho viết liền ("Microingredients"). Một mặt hàng, tên hoá đơn có thể không ghi
	hãng, nên False nghĩa là "chưa thấy hãng được mua trong tên", không phải "sai hãng"."""
	from vagabond.quy_tac_ma import tach_hang

	ds = [c for x in tach_hang(thuong_hieu) for c in ten_goi(x)]
	if not ds:
		return None
	ten = _chu(ten_hang)
	lien = ten.replace(" ", "")
	return any(" %s " % c in " %s " % ten or (len(c.replace(" ", "")) >= 5 and c.replace(" ", "") in lien) for c in ds)


def cau_ngoai(ten_mon, ten_hang, thuong_hieu):
	"""Câu nhắc khi tên hàng không ghi hãng được mua. THUẦN."""
	from vagabond.quy_tac_ma import tach_hang

	return "%s: \"%s\" chưa thấy ghi hãng được mua (%s)." % (ten_mon, ten_hang, ", ".join(tach_hang(thuong_hieu)))


def loi_gom(ma, dich, ngung, cha):
	"""Mã gom có hợp lệ không, trả câu lỗi hoặc rỗng. THUẦN.

	dich: {disabled, vgb_ma_chung} của mã chung hoặc None; ngung: món đang lưu bị ngừng;
	cha: các mã đang gom vào món đang lưu."""
	if ngung and cha:
		return "Mã %s đang là mã chung của %s. Gỡ ô Đã gom vào mã trên các mã đó trước khi ngừng." % (ma, ", ".join(cha[:5]))
	if dich == "":
		return ""
	if dich is None:
		return "Không tìm thấy mã chung đã chọn ở ô Đã gom vào mã."
	if dich.get("name") == ma:
		return "Ô Đã gom vào mã không thể trỏ về chính mã %s." % ma
	if cint(dich.get("disabled")):
		return "Mã chung %s đang ngừng dùng, chọn mã khác ở ô Đã gom vào mã." % dich.get("name")
	if dich.get(O_CHUNG):
		return "Mã %s cũng đã gom vào mã %s. Chọn thẳng mã %s." % (dich.get("name"), dich[O_CHUNG], dich[O_CHUNG])
	if cha:
		return "Mã %s đang là mã chung của %s, không gom tiếp vào mã khác được." % (ma, ", ".join(cha[:5]))
	return ""


def ghep_ma_phieu(dong, phieu, nhom):
	"""Dòng hoá đơn nào phải đổi sang mã của phiếu nhập cùng nhóm. THUẦN.

	dong: dòng hoá đơn; phieu: dòng phiếu nhập được chọn; nhom: {mã: mã chung}, mã không gom thì
	là chính nó. Trả [(dòng, dòng phiếu)]. Chỉ xét dòng CHƯA nối, có mã, mà mã đó không nằm trên
	phiếu nào đang chọn: đúng mã thì không đụng. Phiếu có vài mã cùng nhóm thì lấy dòng đúng tên
	hàng, không có thì dòng có giá theo đơn vị kho gần nhất."""
	co_ma = {r.get("item_code") for r in phieu}
	ra = []
	for d in dong:
		ma = str(d.get("item_code") or "").strip()
		if not ma or ma in co_ma or str(d.get("purchase_receipt") or "").strip():
			continue
		uv = [r for r in phieu if nhom.get(r.get("item_code"), r.get("item_code")) == nhom.get(ma, ma)]
		if not uv:
			continue
		ten = _chu(d.get("ten_hang_ncc"))
		gia = flt(d.get("rate")) / (flt(d.get("conversion_factor")) or 1.0)
		ra.append((d, min(uv, key=lambda r: (0 if ten and _chu(r.get("vgb_hang_mua")) == ten else 1,
			abs(flt(r.get("rate")) / (flt(r.get("conversion_factor")) or 1.0) - gia)))))
	return ra


# ============================================================ PHẦN CHẠM HỆ


def ma_chung_cua(cac_ma):
	"""{mã: mã chung} cho các mã đã gom trong danh sách hỏi."""
	cac_ma = sorted({m for m in cac_ma or [] if m})
	if not cac_ma or not frappe.db.has_column("Item", O_CHUNG):
		return {}
	return {r.name: r.get(O_CHUNG) for r in frappe.get_all("Item", filters={"name": ["in", cac_ma], O_CHUNG: ["!=", ""]},
		fields=["name", O_CHUNG], limit_page_length=0)}


def ma_con_cua(cac_ma):
	"""{mã theo hãng: mã chung} cho các mã đã gom VÀO danh sách hỏi."""
	cac_ma = sorted({m for m in cac_ma or [] if m})
	if not cac_ma or not frappe.db.has_column("Item", O_CHUNG):
		return {}
	return {r.name: r.get(O_CHUNG) for r in frappe.get_all("Item", filters={O_CHUNG: ["in", cac_ma]},
		fields=["name", O_CHUNG], limit_page_length=0)}


def doc(cac_ma):
	"""{mã: {thuong_hieu, quy_cach}}. Mã theo hãng mà chưa khai thì đọc của mã chung."""
	cac_ma = sorted({m for m in cac_ma or [] if m})
	co = [o for o in ("custom_thuong_hieu", "custom_quy_cach") if cac_ma and frappe.db.has_column("Item", o)]
	if not co:
		return {}
	chung = ma_chung_cua(cac_ma)
	bang = {r.name: r for r in frappe.get_all("Item", filters={"name": ["in", sorted(set(cac_ma) | set(chung.values()))]},
		fields=["name"] + co, limit_page_length=0)}

	def _lay(ma):
		r = bang.get(ma) or {}
		return {"thuong_hieu": str(r.get("custom_thuong_hieu") or "").strip(), "quy_cach": str(r.get("custom_quy_cach") or "").strip()}

	ra = {}
	for ma in cac_ma:
		x = _lay(ma)
		ra[ma] = x if x["thuong_hieu"] or x["quy_cach"] or ma not in chung else _lay(chung[ma])
	return ra


def gan(mon, khoa_ma="ma"):
	"""Gắn `hang_duoc_mua`, `tieu_chuan` vào từng dòng của màn đơn mua, nhận hàng. Đọc hỏng thì
	màn vẫn mở như cũ."""
	try:
		bang = doc([m.get(khoa_ma) for m in mon])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_duoc_mua: đọc hãng được mua")
		return mon
	for m in mon:
		x = bang.get(m.get(khoa_ma)) or {}
		m["hang_duoc_mua"], m["tieu_chuan"] = x.get("thuong_hieu") or "", x.get("quy_cach") or ""
	return mon


def kiem_mon(doc_, method=None):
	"""Hook validate của Item."""
	dich = str(doc_.get(O_CHUNG) or "").strip()
	ngung = cint(doc_.get("disabled"))
	if doc_.is_new() and not dich:
		return
	if not dich and not ngung:
		return
	cha = frappe.get_all("Item", filters={O_CHUNG: doc_.name}, pluck="name", limit_page_length=0)
	loi = loi_gom(doc_.name, frappe.db.get_value("Item", dich, ["name", "disabled", O_CHUNG], as_dict=True) if dich else "", ngung, cha)
	if loi:
		frappe.throw(loi, title="Mã đã gom")


def nhac_don_mua(doc_, method=None):
	"""Hook Purchase Order before_submit, mọi đường lập đơn: CHỈ nhắc, không chặn (anh Việt 24/12)."""
	from vagabond.ten_hang_ncc import O_HANG

	try:
		dong = [r for r in doc_.get("items") or [] if r.get("item_code") and str(r.get(O_HANG) or "").strip()]
		bang = doc([r.item_code for r in dong]) if dong else {}
		cau = [cau_ngoai(r.item_name or r.item_code, r.get(O_HANG), bang[r.item_code]["thuong_hieu"])
			for r in dong if r.item_code in bang and da_chot(r.get(O_HANG), bang[r.item_code]["thuong_hieu"]) is False]
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_duoc_mua: nhắc đơn mua")
		return
	if cau:
		frappe.msgprint("<br>".join(frappe.utils.escape_html(c) for c in dict.fromkeys(cau))
			+ "<br>Đơn vẫn được lập. Kiểm lại hãng với nhà cung cấp trước khi nhận hàng.",
			title="Hãng ngoài danh sách được mua", indicator="orange")


def doi_ma_theo_phieu(cac_dong, dong_phieu):
	"""Đổi mã dòng hoá đơn chưa nối sang mã của phiếu nhập cùng nhóm, ngay trên dòng truyền vào.

	Dùng chung cho màn so sánh (dict, không lưu) và bước nối (dòng của tờ nháp). Đơn vị kho hai
	mã khác nhau thì phải có hệ số của mã đích mới đổi. Trả số dòng đã đổi."""
	dong_phieu = list(dong_phieu)
	if not dong_phieu:
		return 0
	con = [d for d in cac_dong if d.get("item_code") and not str(d.get("purchase_receipt") or "").strip()]
	co_ma = {r.get("item_code") for r in dong_phieu}
	if all(d.get("item_code") in co_ma for d in con):
		return 0
	nhom = ma_chung_cua({d.get("item_code") for d in con} | co_ma)
	if not nhom:
		return 0
	from vagabond.dung_lai_hddt import ten_ncc_cua_dong

	n = 0
	for d, r in ghep_ma_phieu(con, dong_phieu, nhom):
		dat = d.set if hasattr(d, "set") else d.__setitem__
		if (d.get("stock_uom") or r.get("stock_uom")) != r.get("stock_uom"):
			hs = flt(frappe.db.get_value("UOM Conversion Detail",
				{"parent": r["item_code"], "parenttype": "Item", "uom": d.get("uom")}, "conversion_factor"))
			if not hs:
				continue
			dat("conversion_factor", hs)
			dat("stock_qty", flt(d.get("qty")) * hs)
		if not str(d.get("ten_hang_ncc") or "").strip():
			# Tên nhà cung cấp ghi là khoá để dựng lại tờ theo hoá đơn điện tử, giữ trước khi đổi tên món.
			dat("ten_hang_ncc", str(ten_ncc_cua_dong(d) or "")[:140])
		dat("item_code", r["item_code"])
		dat("item_name", r.get("item_name") or r["item_code"])
		dat("stock_uom", r.get("stock_uom"))
		n += 1
	return n
