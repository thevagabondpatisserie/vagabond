# -*- coding: utf-8 -*-
"""Ghi Error Log giãn: cùng tiêu đề tối đa một dòng trong N giờ (v904, 18/12/2026).

Màn Hôm nay của giám đốc đếm 141 dòng "mo_hinh_ai: het so du Anthropic" trong 24 giờ dù
mã chỉ định ghi 6 giờ một lần: cờ giãn để trong bộ nhớ đệm (cache) không giữ được giữa
các tiến trình. Ở đây đọc chính bảng Error Log, như don_web._bao_cau_hinh_thieu: dòng cùng
tiêu đề đã có trong N giờ qua thì thôi ghi, nên giãn đúng cả khi máy khởi động lại.

Chỉ dùng cho lời báo CẤU HÌNH hay TÌNH TRẠNG chung (hết số dư, chưa có nhóm nhận tin,
M-Invoice từ chối). Lỗi của TỪNG chứng từ (một đơn không đẩy được) vẫn ghi riêng từng dòng.
"""

GIO_MAC_DINH = 6
# Ô method của Error Log là Data 140 ký tự: so và ghi cùng một chuỗi đã cắt.
DAI_TIEU_DE = 140


def cat_tieu_de(tieu_de):
	"""THUẦN: tiêu đề đúng như sẽ nằm trong ô method."""
	return str(tieu_de or "").strip()[:DAI_TIEU_DE] or "Error"


def ghi(tieu_de, noi_dung, gio=GIO_MAC_DINH, fr=None):
	"""Ghi một dòng Error Log nếu trong `gio` giờ qua chưa có dòng cùng tiêu đề.
	Trả True khi đã ghi. Không bao giờ ném lỗi ra người gọi.

	fr: mô-đun frappe của nơi gọi (để ca kiểm thay frappe của mô-đun đó thì lời báo vẫn
	đi đúng chỗ). Bỏ trống thì dùng frappe thật."""
	if fr is None:
		import frappe as fr

	td = cat_tieu_de(tieu_de)
	try:
		from frappe.utils import add_to_date, now_datetime

		if fr.db.exists("Error Log", {"method": td, "creation": [">=", add_to_date(now_datetime(), hours=-gio)]}):
			return False
	except Exception:
		# Không đọc được bảng: thà ghi thừa một dòng còn hơn mất lời báo.
		pass
	try:
		fr.log_error(title=td, message=noi_dung)
		return True
	except Exception:
		return False
