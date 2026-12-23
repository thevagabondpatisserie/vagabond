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
	b = str(bep or "").strip().lower().replace("bếp ", "")
	if b == "lab":
		return KHO_LAB
	from vagabond import kho_san_xuat
	return kho_san_xuat.ten_kho_cua(b, kho_san_xuat.NGUYEN_LIEU)


# ------------------------------------------------------------ phần chạm Frappe


def khi_luu_mon(doc, method=None):
	"""Hook validate Item, chỉ mã BTP. Chặn tên sai khuôn khi tạo mới hoặc sửa tên;
	mã cũ lưu lại vì việc khác (sửa giá, ô khác) không bị chặn vì tên cũ."""
	if not la_ma_btp(doc.get("item_code") or doc.name):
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
