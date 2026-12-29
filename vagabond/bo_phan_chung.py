# -*- coding: utf-8 -*-
"""Một nguồn danh sách bộ phận (phòng ban) cho mọi màn (anh Việt chốt 17/12/2026, PR #846).

Vì sao có tệp này
-----------------
17/12 anh Việt mở màn Thêm máy (Thiết bị và bảo trì) thấy "Bộ phận dùng máy" chỉ có 3 chip
cứng Cửa hàng, Bếp, Kho: "em phải lấy bộ phận theo những bộ phận đã khai trong phân hệ nhân
sự. Đây là cái phải ghi vào memory lõi bởi vì sẽ dùng rất nhiều nơi."

Luật (docs/nghiep-vu/quy-tac-da-chot.md): bộ phận luôn là Department của Nhân sự (khai ở
Cài đặt chấm công > Bộ phận, bo_phan_ns.py), đọc qua tệp này. Không hard-code danh sách bộ
phận trong mã. Các chỗ cũ còn tự đọc Department được liệt kê trong ca kiểm
thu_bo_phan_chung_889 (CHO_CHUYEN) và chuyển dần; chỗ MỚI phải gọi tệp này.

Nhóm Zalo nhận tin của một bộ phận (Bếp, Bán hàng, Kho): ô "Nhóm Zalo nhận tin" trên
Department (Desk). Để trống thì chọn theo tên (nhom_tin_goi_y). Bộ phận mới tạo ở màn Bộ phận
chưa có ô thì cũng chọn theo tên, không rơi mất tin.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import re
import unicodedata

from vagabond.bo_phan_nguoi import ten_ngan_bo_phan

# ------------------------------------------------------------ phần thuần

NHOM_BEP = "Bếp"
NHOM_BAN_HANG = "Bán hàng"
NHOM_KHO = "Kho"
NHOM_TIN = (NHOM_BEP, NHOM_BAN_HANG, NHOM_KHO)
O_NHOM_TIN = "vgb_nhom_tin"
# Đích của ô Link trỏ tới bộ phận: tệp khai ô tự thêm lấy tên ở đây, không tự viết.
DT_BO_PHAN = "Department"

# Chữ (không dấu, thường) trong tên bộ phận -> nhóm Zalo, khi ô trên Department để trống.
_GOI_Y = (
	(NHOM_BEP, ("bep", "lab", "san xuat")),
	(NHOM_BAN_HANG, ("pha che", "quay", "thu ngan", "phuc vu", "sales", "ban hang", "ban si", "cua hang", "giao hang", "marketing")),
)


def _khong_dau(s):
	s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
	s = "".join(c for c in s if unicodedata.category(c) != "Mn")
	return re.sub(r"\s+", " ", s).strip().lower()


def nhom_tin_goi_y(ten):
	"""Nhóm Zalo đoán theo tên bộ phận. Không khớp thì Kho (Kho luôn nhận tin máy). THUẦN."""
	t = _khong_dau(ten_ngan_bo_phan(ten))
	for nhom, chu in _GOI_Y:
		if any(c in t for c in chu):
			return nhom
	return NHOM_KHO


def chon_nhom_tin(gia_tri_o, ten):
	"""Ô trên Department có giá trị hợp lệ thì dùng ô (người đã chọn), không thì đoán theo tên. THUẦN."""
	v = str(gia_tri_o or "").strip()
	return v if v in NHOM_TIN else nhom_tin_goi_y(ten)


def dong_bo_phan(ma, ten_day_du, nhom_o=None, ngung=0):
	"""Một dòng bộ phận cho màn. THUẦN."""
	return {"ma": ma, "ten": ten_ngan_bo_phan(ten_day_du or ma), "nhom_tin": chon_nhom_tin(nhom_o, ten_day_du or ma),
		"ngung": 1 if ngung else 0}


# ------------------------------------------------------------ phần chạm hệ

TRUONG_MOI = {
	"Department": [
		{"fieldname": O_NHOM_TIN, "label": "Nhóm Zalo nhận tin", "fieldtype": "Select",
			"options": "\n" + "\n".join(NHOM_TIN), "insert_after": "department_name",
			"description": "Nhóm Zalo nhận tin máy hỏng, quá hạn của bộ phận này. Để trống thì app chọn theo tên bộ phận."},
	],
}


def _co_o():
	import frappe
	try:
		return bool(frappe.get_meta("Department").has_field(O_NHOM_TIN))
	except Exception:
		return False


def ds_bo_phan(ca_ngung=False):
	"""Mọi bộ phận chọn được (Department không phải nhóm; mặc định bỏ bộ phận đã tắt), xếp theo tên.
	Trả [{ma, ten, nhom_tin, ngung}]. Không LIMIT: vài chục dòng."""
	import frappe
	loc = {"is_group": 0}
	if not ca_ngung:
		loc["disabled"] = 0
	cot = ["name", "department_name", "disabled"] + ([O_NHOM_TIN] if _co_o() else [])
	rows = frappe.get_all("Department", filters=loc, fields=cot, order_by="name asc", limit_page_length=0)
	ra = [dong_bo_phan(r.get("name"), r.get("name"), r.get(O_NHOM_TIN), r.get("disabled")) for r in rows]
	return sorted(ra, key=lambda x: _khong_dau(x["ten"]))


def ma_hop_le():
	"""{mã: dòng} của bộ phận đang dùng, để đường ghi kiểm mã người chọn (luật 12)."""
	return {x["ma"]: x for x in ds_bo_phan()}


def nhom_tin(ma):
	"""Nhóm Zalo của một bộ phận; mã không có thật thì None."""
	import frappe
	if not ma:
		return None
	cot = ["name"] + ([O_NHOM_TIN] if _co_o() else [])
	r = frappe.db.get_value("Department", ma, cot, as_dict=True)
	if not r:
		return None
	return chon_nhom_tin(r.get(O_NHOM_TIN), r.get("name"))


def khoa(ma):
	"""Khoá một bộ phận tới hết giao dịch, để hai người cùng bộ phận không ghi chồng nhau (nhận ca, nhường ca)."""
	import frappe
	frappe.db.sql("select name from `tabDepartment` where name=%s for update", ma)


def ma_cong_ty(cong_ty, chi_dang_dung=False):
	"""Mã bộ phận của công ty cho DTO chỉ đọc; không trả nhóm tin hay người phụ trách."""
	import frappe
	loc = {"company": cong_ty}
	if chi_dang_dung:
		loc.update(disabled=0, is_group=0)
	return frappe.get_all("Department", filters=loc, pluck="name", order_by="name asc", limit_page_length=0)
