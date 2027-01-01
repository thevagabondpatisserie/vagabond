# -*- coding: utf-8 -*-
"""Cửa của màn Tính tiền (v1369).

Anh Việt 01/01/2027:
1. Chỉ thu ngân và quản lý được tính tiền ở quầy, chặn cả ở máy chủ.
2. Người đã chấm Ra ca thì màn Tính tiền tự đăng xuất; thu ngân ca sau đăng nhập
   bằng tài khoản của mình, để bill không mang tên người đã về.

Cửa này đứng SAU ban_hang._kiem_quyen_ban, chỉ siết thêm phần quầy:
- Điểm không có quầy (Sales Online) giữ cửa cũ: Sales lập, thu đơn online ở đó.
- Kế toán xem hoá đơn, đối soát tiền và xử lý bill NGÀY TRƯỚC của quầy, không lập
  hay thu bill trong ngày.
- Ra ca xét theo PHIÊN đăng nhập, không khoá tài khoản: phiên mở trước lượt Ra ca
  thì hết quyền, đăng nhập lại là dùng được. Người quên chấm Vào ca, người không
  chấm công đều không bị khoá.
"""

import frappe
from frappe.utils import get_datetime, getdate, nowdate

from vagabond.bo_phan_nguoi import ten_ngan_bo_phan
from vagabond.vai_cua_hang import VAI_QLCH

DT_LUOT = "Vagabond Luot Cham"
RA_CA = "Ra ca"
VAI_DUOC = frozenset(("System Manager", "Giám đốc", VAI_QLCH))
VAI_KE_TOAN = frozenset(("Accounts User", "Accounts Manager"))
BO_PHAN_DUOC = ("Thu ngân", "Quản lý cửa hàng")

CAU_QUYEN = (
	"Chỉ thu ngân và quản lý cửa hàng được tính tiền ở quầy. Ca không có thu ngân thì báo quản lý cửa hàng đứng quầy."
)
CAU_HET_CA = "Bạn đã chấm Ra ca nên lượt đăng nhập này hết quyền tính tiền. Người đứng quầy đăng nhập bằng tài khoản của mình."


# ------------------------------------------------------------ phép thuần


def duoc_tinh_tien(vai, bo_phan):
	"""THUẦN: thu ngân (theo bộ phận), quản lý (theo vai hoặc bộ phận)."""
	return bool(VAI_DUOC & set(vai or ())) or ten_ngan_bo_phan(bo_phan) in BO_PHAN_DUOC


def phien_het_ca(loai, luc, mo_phien):
	"""THUẦN: lượt chấm mới nhất là Ra ca và phiên mở trước (hoặc đúng) lúc đó.
	Phiên cũ không ghi giờ mở thì coi là mở trước."""
	if loai != RA_CA or not luc:
		return False
	return not mo_phien or mo_phien <= luc


def xet(quay, vai, bo_phan, het_ca, ke_toan_duoc=False):
	"""THUẦN: câu từ chối, rỗng là qua. `quay` rỗng là điểm không có quầy.
	Kế toán không đứng quầy nên không xét Ra ca."""
	if not quay:
		return ""
	if ke_toan_duoc and VAI_KE_TOAN & set(vai or ()):
		return ""
	if not duoc_tinh_tien(vai, bo_phan):
		return CAU_QUYEN
	return CAU_HET_CA if het_ca else ""


# ------------------------------------------------------------ chạm hệ


def _bo_phan(user):
	from vagabond import nguoi_dung

	return nguoi_dung._bo_phan_cua(user)


def _mo_phien():
	"""Giờ mở phiên đăng nhập đang gọi, None nếu phiên không ghi."""
	du = getattr(getattr(frappe, "session", None), "data", None) or {}
	v = du.get("creation")
	return get_datetime(v) if v else None


def _het_ca(user):
	r = frappe.get_all(DT_LUOT, filters={"nguoi_dung": user}, fields=["loai", "luc"],
		order_by="luc desc, creation desc", limit_page_length=1)
	if not r:
		return False
	return phien_het_ca(r[0].get("loai"), get_datetime(r[0].get("luc")) if r[0].get("luc") else None, _mo_phien())


def la_nguoi_tinh_tien():
	return duoc_tinh_tien(frappe.get_roles(), _bo_phan(frappe.session.user))


def ma_quay(diem):
	"""Mã điểm bán về mã quầy. Điểm không có quầy là rỗng. Mã lạ giữ nguyên để cửa
	vẫn xét: chỉ điểm đã khai là không có quầy mới được bỏ qua."""
	from vagabond import diem_ban

	ma = str(diem or "").strip().upper()
	d = diem_ban.theo_ma(ma) if ma else None
	return (d.get("quay") or "") if d else ma


def _cau(quay, ke_toan_duoc):
	if not quay:
		return ""
	user = frappe.session.user
	return xet(quay, frappe.get_roles(), _bo_phan(user), _het_ca(user), ke_toan_duoc)


def kiem(quay, ngay=None, doi_soat=False):
	"""Cửa của thao tác quầy. `ngay` là ngày của bill: kế toán qua được với bill ngày
	trước. `doi_soat`: việc xem và đối soát, kế toán qua được mọi ngày."""
	ke_toan = bool(doi_soat) or bool(ngay and getdate(ngay) < getdate(nowdate()))
	cau = _cau(str(quay or "").strip(), ke_toan)
	if cau:
		frappe.throw(cau, frappe.PermissionError, title="Màn Tính tiền")


def kiem_bill(si, doi_soat=False):
	# Bill ngày cũ ghi sổ bù mang ngày hoá đơn hôm nay: lấy ngày bán thật.
	kiem(si.get("vgb_quay"), si.get("vgb_ngay_ban") or si.get("posting_date"), doi_soat)


@frappe.whitelist()
def hoi(diem=None):
	"""Màn Tính tiền hỏi lúc mở và mỗi nửa phút: còn được đứng quầy này không.
	het_ca=1 thì màn cất giỏ, đăng xuất. xem=1 là kế toán, chỉ mở Hoá đơn."""
	from vagabond import ban_hang

	ban_hang._kiem_quyen_ban()
	user = frappe.session.user
	vai = frappe.get_roles()
	quay = ma_quay(diem)
	if not quay:
		return {"duoc": 1, "xem": 1, "het_ca": 0, "cau": ""}
	if not duoc_tinh_tien(vai, _bo_phan(user)):
		return {"duoc": 0, "xem": 1 if VAI_KE_TOAN & set(vai) else 0, "het_ca": 0, "cau": CAU_QUYEN}
	het = _het_ca(user)
	return {"duoc": 0 if het else 1, "xem": 0 if het else 1, "het_ca": 1 if het else 0, "cau": CAU_HET_CA if het else ""}
