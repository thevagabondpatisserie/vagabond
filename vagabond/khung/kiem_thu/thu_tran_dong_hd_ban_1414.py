# -*- coding: utf-8 -*-
"""v1414: bảng Hoá đơn bán hàng đã chạm trần độ rộng một dòng của MariaDB.

Sự cố 02/01/2027 22:36: lượt cập nhật site bản 1413 hỏng ở bước migrate vì
ALTER TABLE `tabSales Invoice` ADD COLUMN `vgb_thieu_khi_ghi` varchar(140)
không chạy được. Trên site bảng có 113 cột varchar(140) cùng các cột số, ngày:
cộng theo luật InnoDB khoảng 65.185 byte, trần là 65.535. Một varchar(140) nữa
(560 byte với utf8mb4) vượt trần. Frappe Cloud tự khôi phục về bản 1383.

Ô chữ dài (Small Text, Text, Long Text) nằm ngoài dòng nên không ăn trần. Vì
vậy ô mới trên Hoá đơn bán hàng khai trong mã phải là ô chữ dài, ô số hoặc ô
tích. Ca này đọc MỌI khai báo ô của "Sales Invoice" trong mã nguồn (cây cú pháp,
không dò chuỗi) và chốt danh sách ô varchar đang có: thêm ô varchar mới thì đỏ.
"""

import ast
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]

# Kiểu ô Frappe dựng thành cột varchar.
VARCHAR = {"Data", "Select", "Link", "Dynamic Link", "Phone", "Password", "Read Only",
	"Autocomplete", "Color", "Barcode", "Rating", "Duration", "Icon"}

# Ô varchar trên Hoá đơn bán hàng đã có cột trên site trước 02/01/2027.
# KHÔNG thêm tên vào đây: ô mới dùng Small Text, Int, Float, Currency, Check.
DA_CO = {
	"custom_hddt_thay_the", "custom_hddt_thay_the_phieu", "vgb_but_toan_qua",
	"vgb_ma_khach_ke_toan", "vgb_phieu_qua", "vgb_so_tren_don",
}


def quet(goc):
	"""Mọi ô khai trong mã cho "Sales Invoice": {fieldname: (fieldtype, tệp)}."""
	ra = {}
	for p in sorted((goc / "vagabond").rglob("*.py")):
		if "kiem_thu" in p.parts or "kiem_that" in p.parts:
			continue
		try:
			cay = ast.parse(p.read_text(encoding="utf-8"))
		except (SyntaxError, UnicodeDecodeError):
			continue
		for n in ast.walk(cay):
			if not isinstance(n, ast.Dict):
				continue
			for k, v in zip(n.keys, n.values):
				if not (isinstance(k, ast.Constant) and k.value == "Sales Invoice"
						and isinstance(v, (ast.List, ast.Tuple))):
					continue
				for e in v.elts:
					if not isinstance(e, ast.Dict):
						continue
					d = {kk.value: vv.value for kk, vv in zip(e.keys, e.values)
						if isinstance(kk, ast.Constant) and isinstance(vv, ast.Constant)}
					if "fieldname" in d:
						ra[d["fieldname"]] = (d.get("fieldtype"), str(p.relative_to(goc)))
	return ra


def o_varchar(ra):
	return {k for k, (t, _) in ra.items() if t in VARCHAR}


@ca("v1414 Hoá đơn bán hàng: không thêm ô varchar mới (bảng đã chạm trần 65.535 byte)")
def _khong_them_varchar():
	ra = quet(GOC)
	dung("đọc được các khai báo ô của Hoá đơn bán hàng", len(ra) >= 20)
	moi = sorted(o_varchar(ra) - DA_CO)
	la("không có ô varchar mới ngoài danh sách đã có", moi, [])


@ca("v1414 ô Còn thiếu lúc máy xuất hoá đơn là ô chữ dài")
def _o_thieu():
	ra = quet(GOC)
	la("kiểu ô vgb_thieu_khi_ghi", ra["vgb_thieu_khi_ghi"][0], "Small Text")


@ca("v1414 cổng bắt được đúng lỗi 02/01: ô Data mới trên Hoá đơn bán hàng thì đỏ")
def _bat_duoc():
	ra = {"vgb_thieu_khi_ghi": ("Data", "ban_hang.py")}
	ra.update({k: ("Data", "x") for k in DA_CO})
	la("ô Data cũ của bản 1413 bị bắt", sorted(o_varchar(ra) - DA_CO), ["vgb_thieu_khi_ghi"])
