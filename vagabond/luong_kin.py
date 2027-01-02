# -*- coding: utf-8 -*-
"""Thông tin lương, thưởng, hoa hồng của từng người: ai được xem. MỘT nguồn cho mọi màn.

Anh Việt 02/01/2027: "Phần này đã chốt là sẽ vào ở trong phân hệ nhân sự và phải khóa lại để chỉ có mỗi kế toán và
giám đốc thôi. Đây là những thông tin lương rất là nhạy cảm."

Kế toán ở đây là kế toán trưởng (vai AP Kiểm soát (FIN)), KHÔNG tính Accounts Manager: vai đó kế toán giá thành cũng
có. Mua hàng (AP Officer, Purchase Manager) và Sales Manager không được xem.

- Phiếu thưởng (De Nghi Chi loại Thưởng nhân viên): chỉ người được xem, kể cả người lập. Nằm ở Biến động nhân sự,
  không hiện ở Thanh toán nội bộ với bất kỳ ai.
- Phiếu chi có khoản lương, thưởng do nhân viên lập: người được xem và chính người lập. Vẫn chi như thường.
- Phiếu KPI, hoa hồng: người được xem và chính chủ.

frappe.get_all bỏ qua quyền, nên hàm nào của app đọc ba thứ trên thì tự gọi ma_an() hoặc chan_xem(). Desk, /api/resource,
tệp đính kèm đi qua hook permission_query_conditions và has_permission cuối tệp này.
"""

import re

VAI_KE_TOAN_TRUONG = frozenset({"AP Kiểm soát (FIN)", "System Manager"})
VAI_GIAM_DOC = frozenset({"AP Giám đốc", "Giám đốc", "System Manager"})
VAI_XEM = VAI_KE_TOAN_TRUONG | VAI_GIAM_DOC

NV_THUONG = "Thưởng nhân viên"   # trùng de_nghi_chi.NV_THUONG, ca kiểm chốt
PL_LUONG = ("Tiền lương", "Ứng lương", "Tiền thưởng-phúc lợi nhân viên")
CAU_CHAN = "Thông tin lương, thưởng chỉ mở cho kế toán trưởng và giám đốc."
CAU_TIN = "Nội dung và số tiền chỉ xem trên app."

# Phiếu chọn phân loại khác nhưng tên nói rõ là lương, thưởng. Không bắt tên người (Lương), "quà thưởng", "số lượng".
_RE_TEN = re.compile(r"(?<!\w)(?:(?:tiền|chi phí|trả|ứng|bù)\s+lương(?!\w)|lương\s+(?:nhân|tháng|ca|cho|thưởng)(?!\w)"
	r"|(?:tiền\s+thưởng|thưởng\s+(?:nóng\s+)?(?:cho\s+)?(?:nhân|các bạn|tháng|lễ|tết))(?!\w))", re.I)


# ------------------------------------------------------------- thuần

def la_thuong(loai):
	"""THUẦN."""
	return (loai or "").strip() == NV_THUONG


def ten_la_luong(ten):
	"""THUẦN: tên khoản chi nói rõ đây là lương, thưởng. Chữ Lương viết hoa giữa câu là tên người."""
	ten = re.sub(r"(?<=\w )Lương(?!\w)", "", str(ten or ""))
	return bool(_RE_TEN.search(ten))


def la_kin(loai, ten, ds_phan_loai):
	"""THUẦN: phiếu này có thông tin lương, thưởng không."""
	return la_thuong(loai) or ten_la_luong(ten) or any((x or "").strip() in PL_LUONG for x in ds_phan_loai or [])


def duoc_mo(vai, loai, kin, la_cua_minh):
	"""THUẦN: người có các vai này mở được phiếu không."""
	if not kin or set(vai or ()) & VAI_XEM:
		return True
	return bool(la_cua_minh) and not la_thuong(loai)


def vai_buoc(vai, trang_thai):
	"""THUẦN: vai giữ từng bước của phiếu kín. Bước Mua hàng duyệt chuyển cho giám đốc, bước kế toán chỉ kế toán trưởng."""
	return {"Cho duyet": VAI_GIAM_DOC, "Cho giam doc": VAI_GIAM_DOC, "Cho ke toan": VAI_KE_TOAN_TRUONG}.get(trang_thai) or vai


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

DT = "Vagabond De Nghi Chi"
DT_DONG = "Vagabond De Nghi Chi Dong"
DT_KPI = "Vagabond KPI Phieu"
DT_KPI_DONG = "Vagabond KPI Dong"


def duoc_xem(vai=None, user=None):
	return bool(set(frappe.get_roles(user) if vai is None else vai) & VAI_XEM)


def chan_neu_khong_xem(vai=None):
	if not duoc_xem(vai):
		frappe.throw(CAU_CHAN, frappe.PermissionError)


def phieu_kin():
	"""Mọi phiếu chi có thông tin lương, thưởng: [{name, loai, nguoi_tao}]. Đọc gộp, không giới hạn số dòng."""
	ds = frappe.db.sql("""select p.name, p.loai_nghiep_vu as loai, p.nguoi_tao, p.ten_khoan_chi as ten, p.phan_loai,
			exists(select 1 from `tab%s` k where k.parent=p.name and k.parenttype=%%(dt)s and k.phan_loai in %%(pl)s) as co
		from `tab%s` p where p.loai_nghiep_vu=%%(nv)s or p.phan_loai in %%(pl)s or p.ten_khoan_chi like '%%%%lương%%%%'
			or p.ten_khoan_chi like '%%%%thưởng%%%%'
			or exists(select 1 from `tab%s` k where k.parent=p.name and k.parenttype=%%(dt)s and k.phan_loai in %%(pl)s)"""
		% (DT_DONG, DT, DT_DONG), {"dt": DT, "pl": PL_LUONG, "nv": NV_THUONG}, as_dict=True)
	return [r for r in ds if r.co or la_kin(r.loai, r.ten, [r.phan_loai])]


def ma_an(user=None, man_chi=False, ca_cua_minh=False):
	"""Mã các phiếu chi phải giấu với người này. man_chi: màn Thanh toán nội bộ, phiếu thưởng không hiện với ai cả.
	ca_cua_minh: giấu luôn phiếu chính người đó lập (danh sách việc chờ duyệt)."""
	user = user or frappe.session.user
	xem = duoc_xem(user=user)
	if xem and not man_chi:
		return []
	return [r.name for r in phieu_kin() if (la_thuong(r.loai) if xem else la_thuong(r.loai) or ca_cua_minh or r.nguoi_tao != user)]


def bo_kin(loc, **kw):
	"""Thêm điều kiện giấu vào bộ lọc dạng dict của get_all. Dict đã có khoá name thì giữ nguyên, người gọi tự lọc."""
	an = ma_an(**kw)
	return dict(loc, name=["not in", an]) if an else dict(loc)


def phieu_la_kin(doc):
	return la_kin(doc.get("loai_nghiep_vu"), doc.get("ten_khoan_chi"),
		[doc.get("phan_loai")] + [d.get("phan_loai") for d in doc.get("cac_khoan") or []])


def chan_xem(doc):
	"""Chặn mở, duyệt, huỷ, chép một phiếu kín khi không được xem."""
	if not duoc_mo(frappe.get_roles(), doc.get("loai_nghiep_vu"), phieu_la_kin(doc), doc.get("nguoi_tao") == frappe.session.user):
		frappe.throw(CAU_CHAN, frappe.PermissionError)


# Hook quyền: trả chuỗi điều kiện, hoặc True/False. True không cấp thêm quyền vai.

def _khong_trong(cot, ds):
	return "%s not in (%s)" % (cot, ", ".join(frappe.db.escape(x) for x in ds)) if ds else ""


def dieu_kien_phieu(user=None):
	return _khong_trong("`tab%s`.name" % DT, ma_an(user))


def dieu_kien_dong(user=None):
	return _khong_trong("`tab%s`.parent" % DT_DONG, ma_an(user))


def co_quyen_phieu(doc, ptype=None, user=None):
	user = user or frappe.session.user
	return duoc_mo(frappe.get_roles(user), doc.get("loai_nghiep_vu"), phieu_la_kin(doc), (doc.get("nguoi_tao") or user) == user)


def dieu_kien_kpi(user=None):
	user = user or frappe.session.user
	return "" if duoc_xem(user=user) else "`tab%s`.nguoi = %s" % (DT_KPI, frappe.db.escape(user))


def dieu_kien_kpi_dong(user=None):
	user = user or frappe.session.user
	return "" if duoc_xem(user=user) else "`tab%s`.parent in (select name from `tab%s` where nguoi = %s)" % (
		DT_KPI_DONG, DT_KPI, frappe.db.escape(user))


def co_quyen_kpi(doc, ptype=None, user=None):
	user = user or frappe.session.user
	return duoc_xem(user=user) or doc.get("nguoi") == user
