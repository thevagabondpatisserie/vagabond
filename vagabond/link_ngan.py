"""v1082 (anh Việt 26/12/2026: "Mấy cái link này cũng xấu thế nhỉ. Nhìn lằng ngoằng quá"):
link gửi khách trong chat phải ngắn, đọc được, địa chỉ là chữ có nghĩa.

  https://thevagabondpatisserie.com/thanh-toan-don/101450-k7m2xq9p   thông tin thanh toán của đơn 101450
  https://thevagabondpatisserie.com/dat-banh/k7m2xq9p                form đặt bánh Sales gửi

Tám ký tự ngẫu nhiên (bỏ 0, 1, i, l, o dễ đọc nhầm) là hơn 850 tỷ khả năng; hai cửa đọc
(thanh_toan.xem, form_khach.mo_form) giới hạn lượt gọi theo địa chỉ mạng nên không dò được.
Link dạng cũ (/tt?m=..., /banh?f=...) khách đã nhận vẫn mở được.
"""

import re
import secrets

BANG_CHU = "23456789abcdefghjkmnpqrstuvwxyz"
DO_DAI = 8
DUONG_TT = "/thanh-toan-don"
DUONG_FORM = "/dat-banh"


def ma_ngau():
	return "".join(secrets.choice(BANG_CHU) for _ in range(DO_DAI))


def ma_thanh_toan(ma_don):
	"""Mã trong link của một yêu cầu thanh toán: mã đơn khách đọc được, gạch, tám ký tự ngẫu nhiên."""
	dau = re.sub(r"[^0-9A-Za-z]", "", str(ma_don or ""))[:20]
	return (dau + "-" if dau else "") + ma_ngau()


def duong_form(duong, chuoi_hoi=""):
	"""THUẦN: /dat-banh/<mã> mở trang đặt bánh với form của mã đó. "" là đường khác."""
	m = re.match(r"^" + DUONG_FORM + r"/([A-Za-z0-9_-]{8,64})/?$", str(duong or ""))
	if not m:
		return ""
	hoi = str(chuoi_hoi or "").lstrip("?")
	return "/banh?f=" + m.group(1) + ("&" + hoi if hoi else "")
