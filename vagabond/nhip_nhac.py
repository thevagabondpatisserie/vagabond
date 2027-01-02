# -*- coding: utf-8 -*-
"""Nhịp nhắc việc văn phòng (anh Việt 02/01/2027: tin Kế toán 09:00 "rối như canh hẹ";
"Thứ Bảy, Chủ nhật Kho và văn phòng nghỉ: không giao việc cho họ").

Hai luật dùng chung cho các tin việc kế toán buổi sáng:
- Ngày nghỉ (thứ Bảy, Chủ nhật, ngày lễ trong lịch Chấm công) không nhắc, việc dồn sang ngày làm việc kế tiếp.
- Khoản đã nhắc thì không nhắc lại y nguyên mỗi sáng: chỉ gửi khi có khoản MỚI, còn khoản cũ nhắc lại
  một lần vào ngày làm việc đầu tuần. Việc vẫn nằm ở Việc cần làm trên app suốt thời gian đó.
"""

import hashlib
import json
from datetime import timedelta

KHOA = "vgb_nhac_khoan_"


# ------------------------------------------------------------ THUẦN

def ngay_lam_truoc(hom, la_nghi):
	"""THUẦN. Ngày làm việc gần nhất TRƯỚC hom. Quá 30 ngày nghỉ liền (lịch lễ khai nhầm) thì dừng."""
	d = hom - timedelta(days=1)
	for _i in range(30):
		if not la_nghi(d):
			return d
		d -= timedelta(days=1)
	return hom - timedelta(days=1)


def dau_tuan(hom, la_nghi):
	"""THUẦN. hom có phải ngày làm việc đầu tiên của tuần không."""
	return ngay_lam_truoc(hom, la_nghi).isocalendar()[:2] != hom.isocalendar()[:2]


def can_nhac(ten, da, nhac_lai):
	"""THUẦN. (có gửi tin không, số khoản mới). ten: mã các khoản đang mở; da: mã đã nhắc lần trước."""
	moi = len(set(ten) - set(da or []))
	return bool(ten) and (moi > 0 or bool(nhac_lai)), moi


def dau_cua(hom, ten):
	return hashlib.sha256(("%s\n%s" % (hom, "\n".join(sorted(ten)))).encode("utf-8")).hexdigest()[:20]


# ------------------------------------------------------------ chạm hệ

def ham_nghi():
	"""Hàm "ngày này văn phòng nghỉ". Lịch lễ đọc không được thì vẫn biết thứ Bảy, Chủ nhật."""
	import frappe

	from vagabond import doi_soat_thu

	try:
		le = doi_soat_thu.la_le()
		le(frappe.utils.getdate())
	except Exception as e:
		from vagabond import kenh_zalo

		if kenh_zalo.chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "nhip_nhac: doc lich le loi")
		le = None
	return lambda d: doi_soat_thu.nghi(d, le)


def hom_nay_nghi():
	from frappe.utils import getdate

	return ham_nghi()(getdate())


def xet(loai, ten):
	"""(có gửi không, số khoản mới, dấu của tin). loai: "vao", "ra"."""
	import frappe
	from frappe.utils import getdate

	hom, da = getdate(), []
	try:
		da = json.loads(frappe.db.get_default(KHOA + loai) or "[]")
	except ValueError:
		pass
	gui, moi = can_nhac(ten, da if isinstance(da, list) else [], dau_tuan(hom, ham_nghi()))
	return gui, moi, dau_cua(hom, ten)


def nho(loai, ten, ma_tin, dau):
	"""Nhớ các khoản vừa nhắc. Chỉ nhớ khi tin THẬT SỰ nằm trong sổ: kenh_zalo.bao không ném lỗi khi ghi hỏng.
	Khoản đã có chứng từ tự rơi khỏi danh sách, nên danh sách không phình."""
	import frappe

	from vagabond import ghi_moc

	if frappe.db.exists("Vagabond Tin Kenh", {"ma_tin": ma_tin, "dau": dau}):
		ghi_moc.ghi(KHOA + loai, json.dumps(sorted(ten)), ghi_moc.MAC_DINH)
