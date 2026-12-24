# -*- coding: utf-8 -*-
"""v994 Thống nhất tên và ô của mã bán thành phẩm (anh Việt chốt 23/12/2026).

Anh chọn GIỮ MÃ, chỉ chuẩn hoá tên, bếp phụ trách, kho mặc định. Khuôn tên:
"Tên tiếng Anh/Pháp, tên tiếng Việt (ghi chú)":
- đúng một dấu phẩy, ngay sau tên tiếng Anh;
- không ghi mã, ngày, chữ BAKER/PASTRY/LAB/NEW, chữ "BTP" ở đầu tên;
- mã lắp ráp theo size giữ kiểu "BTP CAP2 <Tên bánh> Size <số>".

Tệp này có hai phần:
- phép THUẦN (không chạm Frappe): chuan_ten, loi_ten, kho_mac_dinh;
- hook validate Item `khi_luu_mon`: chỉ chạy cho mã BTPB, BTPN, NBTP. Tên mới
  hoặc tên vừa sửa thì máy tự dọn (bỏ mã, ngày, chữ bếp, sửa chính tả quen sai),
  phần còn sai thì chặn kèm câu chỉ cách sửa. Kho mặc định đang trống hoặc là
  Kho tổng 307 thì máy đặt về kho nguyên liệu của bếp phụ trách.

Kho tổng 307 là kho hàng mua về (kho_san_xuat.KHO_GOC). BTP chưa từng được làm
ra hay cất ở đó, nhưng 224 mã BTP mang sẵn kho này từ lần nhập dữ liệu 07/2026
nên phiếu tạo tay trên Desk tự điền nhầm kho 307.
"""

import re

TIEN_TO_BTP = ("BTPB", "BTPN", "NBTP")
KHO_GOC = "Kho tổng 307 - TV"
KHO_LAB = "Kho Lab - TV"
# v1009: bán thành phẩm, đồ uống pha tại quầy D1 khai bếp "Quầy D1" (bep_phu_trach.py).
KHO_D1 = "Kho D1 - TV"
QUAY_D1 = "Quầy D1"

# Chính tả quen sai trên site (đọc 23/12/2026). Khoá viết thường, so cả từ.
SUA_CHU = {
	"pitaschio": "Pistachio", "creamux": "Cremeux", "crememux": "Cremeux",
	"daquoise": "Dacquoise", "bachamel": "Béchamel", "montee": "montée",
	"cracquelin": "Craquelin", "foccacia": "Focaccia", "tripple": "Triple",
	"cheescake": "cheesecake", "cardanom": "cardamom", "olong": "oolong",
	"bisscuit": "biscuit", "chantily": "chantilly", "compte": "compote",
	"madarine": "Mandarin", "feulletine": "Feuilletine",
}
# Chữ chỉ bếp hay đợt làm, viết HOA như cách gõ trên site; bếp đã có ô riêng.
CHU_BO = ("BAKER", "PASTRY", "LAB", "NEW", "VGB")


def la_ma_btp(ma):
	"""THUẦN: mã thuộc nhóm bán thành phẩm (BTPB, BTPN, NBTP)."""
	return str(ma or "").strip().upper().startswith(TIEN_TO_BTP)


def la_ten_cap(ten):
	"""THUẦN: tên mã lắp ráp theo size ("BTP CAP2 Roman Size 12", "BTP Cấp 2 ...")."""
	t = str(ten or "").strip()
	t = re.sub(r"^[A-Za-z]{4}\d{5}\s+", "", t)
	return bool(re.match(r"^n?btp\s+(cap\s*\d|cấp\s*\d)", t, flags=re.IGNORECASE))


def _sua_chu(t):
	def thay(m):
		w = m.group(0)
		moi = SUA_CHU.get(w.lower())
		if not moi:
			return w
		return moi[0].upper() + moi[1:] if w[0].isupper() else moi[0].lower() + moi[1:]
	return re.sub(r"[A-Za-zÀ-ỹ]+", thay, t)


def chuan_ten(ten):
	"""THUẦN: dọn tên BTP theo khuôn. Không đổi nghĩa, chỉ bỏ phần thừa:
	mã ở đầu, chữ "BTP" ở đầu (trừ mã CAP), ngày 6 số, chữ bếp viết hoa,
	cách thừa quanh dấu phẩy và ngoặc, lỗi chính tả quen."""
	t = " ".join(str(ten or "").split())
	if not t:
		return ""
	t = re.sub(r"^[A-Za-z]{4}\d{5}\s+", "", t)
	if la_ten_cap(t):
		t = re.sub(r"^n?btp\s+(?:cap|cấp)\s*(\d)\s+", lambda m: "BTP CAP%s " % m.group(1), t, flags=re.IGNORECASE)
		t = re.sub(r"^(BTP CAP\d )(?:bánh ổ |bánh )", r"\1", t, flags=re.IGNORECASE)
		t = re.sub(r",?\s*size\s*(\d+)\s*(?:cm)?\b", r" Size \1", t, flags=re.IGNORECASE)
		return " ".join(t.split())
	t = re.sub(r"^n?btp\s+", "", t, flags=re.IGNORECASE)
	t = re.sub(r"\b\d{6}\b", "", t)
	t = re.sub(r"\b(?:%s)\b" % "|".join(CHU_BO), "", t)
	t = _sua_chu(t)
	t = re.sub(r"\(\s*", "(", t)
	t = re.sub(r"\s*\)", ")", t)
	t = re.sub(r"\(\)", "", t)
	t = re.sub(r"\s*,\s*", ", ", t)
	t = " ".join(t.split()).strip(" ,")
	return t


def _phay_ngoai_ngoac(t):
	sau, n = 0, 0
	for ch in t:
		if ch == "(":
			sau += 1
		elif ch == ")":
			sau = max(0, sau - 1)
		elif ch == "," and not sau:
			n += 1
	return n


def loi_ten(ten):
	"""THUẦN: các lỗi còn lại SAU khi đã chuan_ten, mỗi lỗi một câu chỉ cách sửa.
	Rỗng là tên đạt khuôn."""
	t = str(ten or "").strip()
	if not t:
		return ["Chưa có tên."]
	if la_ten_cap(t):
		return []
	loi = []
	if re.search(r"\b[A-Z]{4}\d{5}\b", t):
		loi.append("Tên còn mã hàng (vd NVLT00041). Bỏ mã khỏi tên, ghi quy đổi vào ô Ghi chú.")
	if _phay_ngoai_ngoac(t) > 1:
		loi.append("Tên có nhiều hơn một dấu phẩy. Khuôn là \"Tên tiếng Anh, tên tiếng Việt (ghi chú)\": "
			"chỉ một dấu phẩy sau tên tiếng Anh, phần thêm đưa vào ngoặc ở cuối.")
	return loi


def kho_mac_dinh(bep):
	"""THUẦN: kho mặc định của BTP theo bếp phụ trách ("Bếp Pastry" ra
	"Pastry - Nguyên liệu - TV"). None khi chưa biết bếp."""
	if str(bep or "").strip().lower() == QUAY_D1.lower():
		return KHO_D1
	b = str(bep or "").strip().lower().replace("bếp ", "")
	if b == "lab":
		return KHO_LAB
	from vagabond import kho_san_xuat
	return kho_san_xuat.ten_kho_cua(b, kho_san_xuat.NGUYEN_LIEU)


def la_thanh_pham(ma):
	"""THUẦN: mã thành phẩm bếp làm ra để bán (bánh, bánh mì, món mặn, topping bán kèm).

	Một nguồn với kho_san_xuat.TIEN_TO_THANH_PHAM, thêm BATP (topping bán kèm, bếp làm).
	Không gồm BAPK: nến, thiệp, hộp quà là hàng MUA về để bán, nhận vào Kho tổng 307 là đúng.
	"""
	from vagabond.kho_san_xuat import TIEN_TO_THANH_PHAM
	return str(ma or "").strip().upper().startswith(tuple(TIEN_TO_THANH_PHAM) + ("BATP",))


def kho_goc_moi_dat(dong_moi, kho_cu):
	"""THUẦN (v1009): dòng kho mặc định nào VỪA được đặt thành Kho tổng 307.

	dong_moi: [(công ty, kho)] trên bản đang lưu; kho_cu: {công ty: kho} của bản trước khi lưu
	(None khi tạo mới). Dòng đã là 307 từ trước thì không tính: lưu việc khác (giá, tên) của
	mã cũ không bị chặn. Trả danh sách công ty vi phạm.
	"""
	cu = kho_cu or {}
	return [cty for cty, kho in (dong_moi or []) if kho == KHO_GOC and cu.get(cty) != KHO_GOC]


# ------------------------------------------------------------ phần chạm Frappe


def khi_luu_mon(doc, method=None):
	"""Hook validate Item, chỉ mã BTP. Chặn tên sai khuôn khi tạo mới hoặc sửa tên;
	mã cũ lưu lại vì việc khác (sửa giá, ô khác) không bị chặn vì tên cũ."""
	ma = doc.get("item_code") or doc.name
	if la_thanh_pham(ma):
		_chan_kho_goc_thanh_pham(doc)
		return
	if not la_ma_btp(ma):
		return
	import frappe
	moi = doc.is_new()
	if moi or doc.has_value_changed("item_name"):
		ten = chuan_ten(doc.item_name)
		loi = loi_ten(ten)
		if loi:
			frappe.throw("Tên bán thành phẩm chưa đúng khuôn:<br>" + "<br>".join(loi))
		doc.item_name = ten
	_dat_kho(doc)


def _dat_kho(doc):
	kho = kho_mac_dinh(doc.get("custom_bep_phu_trach"))
	if not kho:
		return
	import frappe
	if not frappe.db.exists("Warehouse", kho):
		return
	cty = frappe.db.get_value("Warehouse", kho, "company")
	dong = [d for d in (doc.get("item_defaults") or []) if d.company == cty]
	if not dong:
		doc.append("item_defaults", {"company": cty, "default_warehouse": kho})
		return
	for d in dong:
		if not d.default_warehouse or d.default_warehouse == KHO_GOC:
			d.default_warehouse = kho


def _chan_kho_goc_thanh_pham(doc):
	"""v1009 (anh Việt duyệt 24/12/2026): thành phẩm có theo dõi tồn không nhận Kho tổng 307
	làm kho mặc định. 307 là kho hàng mua về; bánh làm ra nằm ở kho thành phẩm của bếp hay
	kho điểm bán. Chỉ chặn khi VỪA đặt 307 (tạo mới hoặc đổi sang 307), không chặn lưu việc
	khác của mã cũ còn mang 307."""
	if not int(doc.get("is_stock_item") or 0):
		return
	moi = [(d.company, d.default_warehouse) for d in (doc.get("item_defaults") or [])]
	truoc = None if doc.is_new() else doc.get_doc_before_save()
	cu = None if truoc is None else {d.company: d.default_warehouse for d in (truoc.get("item_defaults") or [])}
	if kho_goc_moi_dat(moi, cu):
		import frappe
		frappe.throw("Thành phẩm không đặt kho mặc định là %s: đó là kho hàng mua về. Chọn kho thành phẩm "
			"của bếp làm ra (Pastry - Thành phẩm, Baker - Thành phẩm) hoặc kho điểm bán đang bán món này, "
			"chưa rõ thì để trống." % KHO_GOC)
